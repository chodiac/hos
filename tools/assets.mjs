// studio/pek -> public/3d : geometrija (meshopt), albedo (KTX2 ETC1S), svetlo (WebP, kubni koren), LUT, ivice, posteri
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'
import { dedup, prune, weld, meshopt } from '@gltf-transform/functions'; import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer'
import sharp from 'sharp'; import { encodeToKTX2 } from 'ktx2-encoder'
import { readFile, writeFile, readdir, stat, copyFile, mkdir } from 'node:fs/promises'
const P = 'studio/pek/', W = process.env.WEB ?? P + 'web/', O = 'public/3d/', want = process.argv.slice(2), on = n => !want.length || want.includes(n)
for (const d of ['lib', 'hd', 'sd']) await mkdir(O + d, { recursive: true })
const kb = async f => Math.round((await stat(f)).size / 1024)
if (on('geo')) {
  await MeshoptEncoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder })
  const d = await io.read(P + 'kuca.glb'); await d.transform(dedup(), prune({ keepAttributes: true }), weld(), meshopt({ encoder: MeshoptEncoder, level: 'high', quantizePosition: 14, quantizeTexcoord: 13, quantizeNormal: 8 })); await io.write(O + 'kuca.glb', d); console.log('geo', await kb(O + 'kuca.glb'), 'KB')
  for (const f of ['basis_transcoder.js', 'basis_transcoder.wasm']) await copyFile('node_modules/three/examples/jsm/libs/basis/' + f, O + 'lib/' + f)
}
if (on('ivice')) {
  // ivice kutija za skicu, u three koordinatama (x, z, -y)
  const K = JSON.parse(await readFile(P + 'kutije.json')), use = /^(t|P1|L2|Rz|obloga_ulaz|nu_shelf|nu_side|nu_dole|nu_top|dovr|dovrD|dovrG|plafon_u|plafon_d|Zad|nd_shelf|nd_side|obloga_db|klupa|kamen|slika|sina_u|prek|W1|W2)$/, seen = new Set(), out = []
  for (const [n, a, b] of K) {
    if (!use.test(n)) continue
    const c = i => [i & 1 ? b[0] : a[0], i & 2 ? b[1] : a[1], i & 4 ? b[2] : a[2]]
    for (const [i, j] of [[0,1],[2,3],[4,5],[6,7],[0,2],[1,3],[4,6],[5,7],[0,4],[1,5],[2,6],[3,7]]) {
      if (n === 't' && !((i === 4 && j === 5) || (i === 4 && j === 6))) continue
      if (/plafon|^L|^Rz|^W/.test(n) && a[2] < 2.6 && b[2] < 2.6) continue
      const p = c(i), q = c(j); if (p[1] < -1.6 && q[1] < -1.6) continue
      const s = [p[0], p[2], -p[1], q[0], q[2], -q[1]].map(v => +v.toFixed(3)), k = s.map(v => Math.round(v * 100)).join(); if (seen.has(k)) continue; seen.add(k); out.push(...s)
    }
  }
  await writeFile('src/data/ivice.json', JSON.stringify(out)); console.log('ivice', out.length / 6)
}
// orah bez ljubicastih godova (studio/detalji/godovi.py); posle koraka 'tex' uvek i ovo
if (on('godovi') || on('tex')) for (const n of ['u_orah', 'd_orah']) for (const [q, k] of [['hd', 1], ['sd', 2]]) { const f = `studio/detalji/${n}_alb.png`, { width: w } = await sharp(f).metadata(); await sharp(f).resize(w / k).webp({ quality: 93, smartSubsample: true }).toFile(`${O}${q}/${n}_alb.webp`) }
// sitan reljef (studio/detalji/detalji.py)
if (on('detalj')) for (const [q, w, k] of [['hd', 1024, 88], ['sd', 512, 86]]) { await sharp('studio/detalji/detalj.png').resize(w, w * 4).webp({ quality: k }).toFile(`${O}${q}/detalj.webp`); console.log('detalj', q, await kb(`${O}${q}/detalj.webp`), 'KB') }
const pisi = console.log; console.log = (...a) => { if (!/slice|Slice|ETC1S|basis_/.test(String(a[0]))) pisi(...a) }
const imageDecoder = async b => { const { data, info } = await sharp(b).ensureAlpha().raw().toBuffer({ resolveWithObject: true }); return { data: new Uint8Array(data), width: info.width, height: info.height } }
if (on('lut')) await sharp(P + 'lut.png').webp({ lossless: true }).toFile(O + 'lut.webp')
// ETC1S od glatkih i sitno saranih povrsina pravi obojene mrlje, pa ove idu kao WebP
const WEBP = /^(u_zid|u_ljuska|d_ljuska|stolica|fotelja|u_stvari|d_stvari|u_orah|d_orah)_alb$/
if (on('tex')) {
  const F = (await readdir(W)).filter(f => f.endsWith('.png')), only = want.filter(w => !['geo','ivice','lut','tex','slike','kamen','projekti'].includes(w))
  await Promise.all(F.filter(f => !only.length || only.some(o => f.startsWith(o) || f.endsWith(o + '.png'))).map(async f => {
    const n = f.slice(0, -4), { width: w0, height: h0 } = await sharp(W + f).metadata(), v = n => n === 'pod_alb' ? 2560 : 3072, w = Math.min(w0, v(f.slice(0, -4))), h = Math.min(h0, v(f.slice(0, -4))) // granica enkodera je 12 Mpix
    for (const [d, k] of [['hd', 1], ['sd', 2]]) {
      // glatki malter: ETC1S pravi obojene mrlje, pa ide WebP; na telefonu i pod (u pola rezolucije je memorija mala)
      if (WEBP.test(n)) await sharp(W + f).resize(w / k, h / k).webp({ quality: 90, smartSubsample: true }).toFile(`${O}${d}/${n}.webp`)
      else if (n.endsWith('_alb')) {
        const png = await sharp(W + f).resize(w / k, h / k, { kernel: 'lanczos3' }).removeAlpha().png().toBuffer()
        await writeFile(`${O}${d}/${n}.ktx2`, await encodeToKTX2(new Uint8Array(png), { isUASTC: false, qualityLevel: 255, compressionLevel: 2, generateMipmap: true, isPerceptual: true, isSetKTX2SRGBTransferFunc: true, isYFlip: false, imageDecoder }))
      } else await sharp(W + f).resize(Math.round(w / k), Math.round(h / k), { fit: 'fill' }).webp({ quality: 91, smartSubsample: true }).toFile(`${O}${d}/${n}.webp`)
    }
    console.log(n, await kb(`${O}hd/${n}.${/_alb$/.test(n) && !WEBP.test(n) ? 'ktx2' : 'webp'}`), 'KB')
  }))
  await writeFile('src/data/svetlo.json', JSON.stringify({ ...JSON.parse(await readFile('src/data/svetlo.json')), ...JSON.parse(await readFile(W + 'svetlo.json')) }))
}
// biblioteka materijala: studio/materijali/pek/{s,t}/web -> public/3d/{sd,hd}/bib, uzorci i paleta -> public/materijali
if (on('bib')) { const Q = 'studio/materijali/', ss = JSON.parse(await readFile('src/data/svetlobib.json')); await MeshoptEncoder.ready; for (const d of ['3d/sd/bib', '3d/hd/bib', 'materijali']) await mkdir('public/' + d, { recursive: true })
  for (const r of ['s', 't']) { const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder }), d = await io.read(`${Q}pek/${r}/soba.glb`)
    await d.transform(dedup(), prune({ keepAttributes: true }), weld(), meshopt({ encoder: MeshoptEncoder, level: 'high', quantizePosition: 14, quantizeTexcoord: 13, quantizeNormal: 8 })); await io.write(`${O}bib_${r}.glb`, d); console.log('bib_' + r, await kb(`${O}bib_${r}.glb`), 'KB')
    const D = `${Q}pek/${r}/${process.env.PROBA ?? "."}/web/`, F = (await readdir(D).catch(() => [])).filter(f => f.endsWith('.png') && (!process.env.SAMO || new RegExp(process.env.SAMO).test(r + '_' + f)) && !(r === 't' && /^zid.*alb/.test(f))); if (F.length) for (const [k, v] of Object.entries(JSON.parse(await readFile(D + 'svetlo.json')))) ss[`${r}_${k}`] = { dan: v.dan }
    for (const f of F) { const n = f.slice(0, -4), w0 = (await sharp(D + f).metadata()).width, zid = /^zid/.test(n)
      for (const [q, k] of [['hd', 1], ['sd', 2]]) { const w = w0 / k, h = zid ? Math.round(w * .5625 / 4) * 4 : w, w1 = /^tekstil.*alb/.test(n) ? Math.min(w, 2048 / k) : w, s = () => sharp(D + f).resize(w1, w1 === w ? h : w1, { fit: 'fill', kernel: 'lanczos3' }).removeAlpha(), o = `${O}${q}/bib/${r}_${n}`; if (await stat(o + (/_alb$/.test(n) && !/malter|ljuska|orah|uzorci|tekstil|stvari/.test(n) ? '.ktx2' : '.webp')).then(x => x.mtimeMs > 0 && !process.env.SVE, () => false)) continue
        if (/_alb$/.test(n) && !/malter|ljuska|orah|uzorci|tekstil|stvari/.test(n)) await writeFile(o + '.ktx2', await encodeToKTX2(new Uint8Array(await s().png().toBuffer()), { isUASTC: false, qualityLevel: 255, compressionLevel: 2, generateMipmap: true, isPerceptual: true, isSetKTX2SRGBTransferFunc: true, isYFlip: false, imageDecoder }))
        else await s().webp({ quality: 91, smartSubsample: true }).toFile(o + '.webp') } console.log(r, n) } }
  await writeFile('src/data/svetlobib.json', JSON.stringify(ss))
  for (const m of ['orah', 'malter', 'hrast', 'travertin', 'braon', 'mermer', 'plis', 'bukle', 'lan']) { await sharp(`${Q}u_${m}.png`).resize(120).webp({ quality: 86 }).toFile(`public/materijali/${m}.webp`); const meko = Buffer.from('<svg width="480" height="330"><defs><filter id="f"><feGaussianBlur stdDeviation="9"/></filter></defs><rect x="20" y="20" width="440" height="290" filter="url(#f)"/></svg>'); await sharp(`${Q}sl_${m}.png`).resize(480, 330).composite([{ input: meko, blend: 'dest-in' }]).webp({ quality: 86 }).toFile(`public/materijali/sl-${m}.webp`) }
  for (const w of [960, 1920]) { await sharp(Q + 'A.png').resize(w).avif({ quality: 58 }).toFile(`public/slike/biblioteka-${w}.avif`); await sharp(Q + 'A.png').resize(w).webp({ quality: 80 }).toFile(`public/slike/biblioteka-${w}.webp`) } }
// tabla kamena: 2K za ulazak, 4K odmah posle
if (on('kamen')) { await sharp(P + 'kamen.png').resize(2048).webp({ quality: 86, smartSubsample: true }).toFile(O + 'sd/kamen.webp'); await sharp(P + 'kamen.png').webp({ quality: 92, smartSubsample: true }).toFile(O + 'hd/kamen.webp'); console.log('kamen', await kb(O + 'sd/kamen.webp'), await kb(O + 'hd/kamen.webp'), 'KB') }
if (on('slike')) for (const [n, s] of [['ulaz', 'docs/pravac/ulaz-render.png'], ['dnevni', 'docs/pravac/dnevni-render.png']]) for (const w of [960, 1920]) { await sharp(s).resize(w).avif({ quality: 58 }).toFile(`public/slike/${n}-${w}.avif`); await sharp(s).resize(w).webp({ quality: 80 }).toFile(`public/slike/${n}-${w}.webp`) }
// projekti: privremene slike i crtezi za platno (studio/projekti/platno) -> public/projekti
if (on('projekti')) { await mkdir('public/projekti', { recursive: true }); const Q = 'studio/projekti/platno/'
  await Promise.all(Object.entries({ alter: 'alter-ego', boys: 'boys-room', porodicni: 'porodicni-stan', stan: 'stan-beograd', spavaca: 'spavaca-soba' }).flatMap(([a, b]) => [1050, 2100].map(async w => { const o = `public/projekti/${b}`
    await sharp(`${Q}${a}_slika.png`).resize(w).webp({ quality: 84, smartSubsample: true }).toFile(`${o}-${w}.webp`); await sharp(`${Q}${a}_slika.png`).resize(w).avif({ quality: 60 }).toFile(`${o}-${w}.avif`)
    await sharp(`${Q}${a}_linije.png`).resize(w).webp({ quality: 80 }).toFile(`${o}-linije-${w}.webp`); console.log(b, w, await kb(`${o}-${w}.webp`), await kb(`${o}-linije-${w}.webp`), 'KB') }))) }
// radni sto (Proces): studio/proces/pek -> public/3d/sto.glb i public/3d/{hd,sd}/sto. SVE=1 pravi sve ispocetka, SAMO=<regex> samo deo
if (on('sto')) { const Q = 'studio/proces/pek/', D = Q + 'web/'; await MeshoptEncoder.ready; for (const d of ['sd', 'hd']) await mkdir(`${O}${d}/sto`, { recursive: true })
  const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder }), d = await io.read(Q + 'soba.glb')
  await d.transform(prune({ keepAttributes: true }), weld(), meshopt({ encoder: MeshoptEncoder, level: 'high', quantizePosition: 14, quantizeTexcoord: 13, quantizeNormal: 8 })); await io.write(O + 'sto.glb', d)
  const F = (await readdir(D)).filter(f => f.endsWith('.png') && (!process.env.SAMO || new RegExp(process.env.SAMO).test(f)))
  await Promise.all(F.map(async f => { const n = f.slice(0, -4), { width: w0, height: h0 } = await sharp(D + f).metadata(), zid = /^zid_/.test(n)
    for (const [q, k] of [['hd', 1], ['sd', 2]]) { const o = `${O}${q}/sto/${n}.webp`; if (!process.env.SVE && await stat(o).then(() => true, () => false)) continue
      const w = Math.round(w0 / k), h = zid ? Math.round(w * .42) : Math.round(h0 / k); await sharp(D + f).resize(w, h, { fit: 'fill', kernel: 'lanczos3' }).removeAlpha().webp({ quality: /^[st]_alb$/.test(n) ? 97 : /_alb$/.test(n) ? 88 : 91, smartSubsample: true }).toFile(o) } }))
  const j = async f => JSON.parse(await readFile(D + f).catch(() => '{}')); await writeFile('src/data/svetlosto.json', JSON.stringify({ ...await j('svetlo.json'), ...await j('sto.json') })); console.log('sto', await kb(O + 'sto.glb'), 'KB,', F.length, 'mapa') }
// soba Kontakta: studio/kontakt/pek -> public/3d/skoljka.glb i public/3d/{hd,sd}/kontakt (boje namestaja su vec u sto/)
if (on('kontakt')) { const Q = 'studio/kontakt/pek/', D = Q + 'web/'; await MeshoptEncoder.ready; for (const d of ['sd', 'hd']) await mkdir(`${O}${d}/kontakt`, { recursive: true })
  const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder }), d = await io.read(Q + 'skoljka.glb')
  await d.transform(prune({ keepAttributes: true }), weld(), meshopt({ encoder: MeshoptEncoder, level: 'high', quantizePosition: 14, quantizeTexcoord: 13, quantizeNormal: 8 })); await io.write(O + 'skoljka.glb', d)
  const F = (await readdir(D)).filter(f => /^(.*_led|skolj_dan|skolj_alb|skoljnula_alb|[st]_D|sir)\.png$/.test(f) && (!process.env.SAMO || new RegExp(process.env.SAMO).test(f)))
  await Promise.all(F.map(async f => { const n = f.slice(0, -4), { width: w0, height: h0 } = await sharp(D + f).metadata()
    for (const [q, k] of [['hd', 1], ['sd', 2]]) { const w = Math.round(w0 / k), h = /^zid_/.test(n) ? Math.round(w * .42) : Math.round(h0 / k); await sharp(D + f).resize(w, h, { fit: 'fill', kernel: 'lanczos3' }).removeAlpha().webp({ quality: /_alb$/.test(n) ? 88 : 91, smartSubsample: true }).toFile(`${O}${q}/kontakt/${n}.webp`) } }))
  const j = async f => JSON.parse(await readFile(D + f).catch(() => '{}')), S = JSON.parse(await readFile('src/data/svetlokontakt.json').catch(() => '{}')); for (const [n, v] of Object.entries(await j('svetlo.json'))) S[n] = { ...S[n], ...v }; S.sto = await j('sto.json'); await writeFile('src/data/svetlokontakt.json', JSON.stringify(S)); console.log('kontakt', await kb(O + 'skoljka.glb'), 'KB,', F.length, 'mapa') }
// stanja sobe za pet pitanja: studio/kontakt/pek_faze/web -> public/3d/{hd,sd}/kontakt (dan i gola soba *_sun, zidovi od opeke i bloka, crtez linijom)
if (on('faze')) { const D = 'studio/kontakt/pek_faze/web/', S = JSON.parse(await readFile('src/data/svetlokontakt.json')), M = JSON.parse(await readFile(D + 'svetlo.json')); let uk = 0
  await Promise.all((await readdir(D)).filter(f => /^(.*_led|zid_cigla|zid_blok|linije_[st])\.png$/.test(f)).map(async f => { const n = f.slice(0, -4), { width: w0, height: h0 } = await sharp(D + f).metadata(), slika = /^(zid_cigla|zid_blok)$/.test(n), crt = /^linije/.test(n), o = n.replace(/_led$/, '_sun')
    for (const [q, k] of [['hd', 1], ['sd', 2]]) { const w = Math.round(w0 / k), h = /^zid_.*_led$/.test(n) ? Math.round(w * .42) : Math.round(h0 / k), i = crt ? sharp(D + f) : sharp(D + f).resize(w, h, { fit: 'fill', kernel: 'lanczos3' }), g = `${O}${q}/kontakt/${o}.webp`; await i.removeAlpha().webp(crt ? { nearLossless: true, quality: 40 } : { quality: slika ? 86 : 91, smartSubsample: true }).toFile(g); const kg = (await stat(g)).size; if (q === 'hd') uk += kg } }))
  for (const [n, v] of Object.entries(M)) S[n] = { ...S[n], sun: v.led }; S.linije = JSON.parse(await readFile(D + 'linije.json')); await writeFile('src/data/svetlokontakt.json', JSON.stringify(S)); console.log('faze', Math.round(uk / 1024), 'KB') }
