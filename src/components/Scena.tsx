'use client'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { useEffect, useMemo, useRef } from 'react'
import * as THREE from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { KTX2Loader } from 'three/examples/jsm/loaders/KTX2Loader.js'
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js'
import ivice from '@/data/ivice.json'
import svetlo from '@/data/svetlo.json'
import { kadar, PLATNO, pomakStuba, uspravno } from '@/lib/kadar'
import { H_LINIJA, H_STUB, NOGA, S_LINIJA, S_STUB, stolica } from '@/lib/linija'
import { soba } from '@/lib/materijali'
import { PROJEKTI } from '@/lib/projekti'
import { stanjeSobe } from '@/lib/upit'
import * as S from '@/lib/sejderi'
import { NAJDUZE, skok, TRAJE } from '@/lib/skok'
import { veza } from '@/lib/veza'
import { Biblioteka } from './biblioteka'
import { Prelaz } from './prelaz'
import { RadniSto } from './radnisto'

// R3F 9 jos koristi THREE.Clock; samo ta jedna poruka se ne ispisuje, sve ostalo ide u konzolu
THREE.setConsoleFunction((vrsta, poruka, ...ostalo) => { if (!String(poruka).includes('Clock: This module has been deprecated')) console[vrsta](poruka, ...ostalo) })

// platno pise boje direktno, pa je i pozadina zadata bez pretvaranja
const ESPRESO = new THREE.Color().setRGB(30 / 255, 20 / 255, 13 / 255)
type U = Record<string, THREE.IUniform>
const M = svetlo as unknown as Record<string, { dan: number; led: number }>
const PRVO = ['stolica', 'u_zid', 'u_orah', 'u_ljuska', 'u_stvari'], POSLE = ['d_ljuska', 'd_orah', 'sofa', 'd_stvari', 'fotelja', 'zavese', 'tepih']
const BOJA: Record<string, [number, number, number]> = { d_ljuska: [.30, .23, .17], d_orah: [.2, .14, .09], sofa: [.16, .08, .035], d_stvari: [.15, .11, .08], fotelja: [.12, .09, .07], zavese: [.6, .56, .5], tepih: [.52, .43, .34] }

// deo poda koji pokriva mapa svetla: x0, y0, x1, y1 u metrima (isto u studio/novo.py)
const POD: Record<string, [number, number, number, number]> = { podsv: [-2.1, -.2, 2.1, 4.4], pod2sv: [-3.4, 4.4, 3.6, 10.6] }
// svetlo sobe dok se gledaju radovi: prigusena tamnoplava, ista za svih pet i do ulaska u biblioteku; slika sa platna ne boji sobu. a = soba pre radova, b = dok se gledaju
const SVETLO = { a: { dan: [1, 1, 1], nise: [1, 1, 1], noc: 0 }, b: { dan: [.115, .12, .135], nise: [.12, .12, .125], noc: 1 } }
// posle poslednjeg projekta platno postaje otvor u biblioteku
const ULAZ = PROJEKTI.length
function tacka(b: [number, number, number]) { const c = b.map(v => Math.round((v <= .0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - .055) * 255)); const t = new THREE.DataTexture(new Uint8Array([...c, 255]), 1, 1); t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t }

function Kuca({ napredak, spremno, slabo }: { napredak: (n: number) => void; spremno: () => void; slabo: boolean }) {
  const { gl, scene, camera, invalidate, size } = useThree(), cam = camera as THREE.PerspectiveCamera
  const st = useRef({ radi: false, odsjaj: true, spor: 0, n: 0, dpr: 0, q: 0, a: -1, b: -1, t: 1, bibUcitaj: false, stoUcitaj: false, uz: null as HTMLElement | null })
  const Z = useMemo(() => {
    const z: U = { lut: { value: null }, uDan: { value: new THREE.Vector3(1, 1, 1) }, uNise: { value: new THREE.Vector3(1, 1, 1) }, uNoc: { value: 0 }, uLed: { value: 0 }, uTalas: { value: 0 }, uLin: { value: 0 }, uLinearno: { value: 0 }, uNoga: { value: new THREE.Vector3(...NOGA) }, uEkran: { value: new THREE.Vector2(1, 1) }, uDeb: { value: 1.6 }, tO: { value: null }, uOdsjaj: { value: 1 }, uLod: { value: 2.4 }, uRupa: { value: 0 }, tDet: { value: null }, uDet: { value: 0 }, uPom: { value: new THREE.Vector2() } }
    const rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, depthBuffer: true }); z.tO.value = rt.texture
    return { z, rt, kuca: new THREE.Group(), ravni: new THREE.Group(), pl: { u: { pA: { value: null }, pB: { value: null }, lB: { value: null }, uA: { value: 0 }, uB: { value: 0 }, uT: { value: 0 }, uOtvor: { value: 0 } } as U, sl: [] as (THREE.Texture | null)[], li: [] as (THREE.Texture | null)[], m: null as THREE.Mesh | null }, bib: null as Biblioteka | null, sto: null as RadniSto | null, pre: null as Prelaz | null }
  }, [])

  useEffect(() => {
    veza.budi = soba.budi = invalidate
    const d = slabo ? 'sd' : 'hd', man = new THREE.LoadingManager(), tl = new THREE.TextureLoader(man), ktx = new KTX2Loader(man).setTranscoderPath('/3d/lib/').detectSupport(gl); let ziv = true
    const ani = Math.min(slabo ? 4 : 8, gl.capabilities.getMaxAnisotropy())
    const T = async (n: string, w: string, q = d) => { const t = await tl.loadAsync(`/3d/${q}/${n}_${w}.webp`); t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; return t }
    const A = async (n: string, d = slabo ? 'sd' : 'hd') => { const t = /^(u_zid|u_ljuska|d_ljuska|stolica|fotelja|u_stvari|d_stvari|u_orah|d_orah)$/.test(n) ? await tl.loadAsync(`/3d/${d}/${n}_alb.webp`) : await ktx.loadAsync(`/3d/${d}/${n}_alb.ktx2`); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = ani; return t }
    // napredak = stvarno pristigli fajlovi, sa tezinama
    let ima = 0; const ukupno = 3 + PRVO.length * 4 + POSLE.length * 1 + 5, broj = <X,>(p: Promise<X>, w = 1) => p.then(x => { ima += w; if (ziv) napredak(ima / ukupno); return x })
    const mats: Record<string, THREE.ShaderMaterial> = {}
    const lut = tl.loadAsync('/3d/lut.webp').then(t => { const c = document.createElement('canvas'); c.width = 1024; c.height = 32; const g = c.getContext('2d', { willReadFrequently: true })!; g.drawImage(t.image as CanvasImageSource, 0, 0); const p = g.getImageData(0, 0, 1024, 32).data, o = new Uint8Array(32 ** 3 * 4)
      for (let b = 0; b < 32; b++) for (let y = 0; y < 32; y++) for (let r = 0; r < 32; r++) { const i = ((31 - y) * 1024 + b * 32 + r) * 4, k = (b * 1024 + y * 32 + r) * 4; o.set(p.subarray(i, i + 4), k) }
      const x = new THREE.Data3DTexture(o, 32, 32, 32); x.minFilter = x.magFilter = THREE.LinearFilter; x.wrapS = x.wrapT = x.wrapR = THREE.ClampToEdgeWrapping; x.unpackAlignment = 1; x.needsUpdate = true; Z.z.lut.value = x })
    // sitan reljef zidova i tkanina: cetiri sloja jedan ispod drugog u jednoj slici
    const detalj = async (q: string) => { const b = await createImageBitmap(await (await fetch(`/3d/${q}/detalj.webp`)).blob(), { colorSpaceConversion: 'none' }), n = b.width, c = document.createElement('canvas'); c.width = n; c.height = n * 4; const g = c.getContext('2d', { willReadFrequently: true })!; g.drawImage(b, 0, 0); b.close(); const o = new Uint8Array(n * n * 4)
      for (let i = 0; i < 4; i++) { const p = g.getImageData(0, i * n, n, n).data; for (let k = 0; k < n * n; k++) o[i * n * n + k] = p[k * 4]; await new Promise(r => setTimeout(r, 0)) }
      const x = new THREE.DataArrayTexture(o, n, n, 4); x.format = THREE.RedFormat; x.wrapS = x.wrapT = THREE.RepeatWrapping; x.magFilter = THREE.LinearFilter; x.minFilter = THREE.LinearMipmapLinearFilter; x.generateMipmaps = true; x.anisotropy = ani; x.unpackAlignment = 1; x.needsUpdate = true; if (!ziv) return
      gl.initTexture(x); (Z.z.tDet.value as THREE.Texture | null)?.dispose(); Z.z.tDet.value = x; Z.z.uDet.value = 1; invalidate() }
    const geo = new GLTFLoader(man).setMeshoptDecoder(MeshoptDecoder).loadAsync('/3d/kuca.glb')
    const mat = (n: string, frag: string, u: U = {}, x: THREE.ShaderMaterialParameters = {}) => new THREE.ShaderMaterial({ name: n, vertexShader: S.VERT, fragmentShader: frag, uniforms: { ...Z.z, ...u }, toneMapped: false, ...x })
    const tex = (n: string) => ({ tA: { value: BOJA[n] ? tacka(BOJA[n]) : null }, tD: { value: null as THREE.Texture | null }, tL: { value: null as THREE.Texture | null }, mD: { value: M[n]?.dan ?? 1 }, mL: { value: M[n]?.led ?? 1 }, uRub: { value: /stvari|stolica|sofa|fotelja/.test(n) ? 1 : 0 }, uVrsta: { value: /ljuska|u_zid/.test(n) ? 1 : n === 'sofa' ? 2 : n === 'fotelja' ? 3 : 0 } })
    const svet = async () => {
      const g = (await broj(geo, 2)).scene; await Promise.all([broj(lut), detalj('sd').catch(e => console.warn('Reljef nije ucitan', e))])
      g.updateMatrixWorld(true)
      g.traverse(o => { const m = o as THREE.Mesh; if (!m.isMesh) return; const n = (m.name || m.parent!.name).replace(/\.?\d+$/, '')
        if (n === 'svetla') m.material = mat(n, S.SVETLA)
        else if (n === 'staklo') { const u = { tP: { value: null as THREE.Texture | null }, mP: { value: M.proba?.dan ?? 1 } }; m.material = mat(n, S.STAKLO, u, { transparent: true, depthWrite: false }); m.visible = false; tl.loadAsync('/3d/hd/proba.webp').then(t => { t.flipY = false; t.wrapS = THREE.RepeatWrapping; u.tP.value = t; m.visible = true; invalidate() }) }
        else if (n === 'pod') { const k = (m.name || m.parent!.name).includes('pod2') ? 'pod2sv' : 'podsv'; m.material = mats[k] = mat(k, S.POD, { ...tex(k), uOkvir: { value: new THREE.Vector4(...POD[k]) } }); m.userData.pod = true }
        else if (n === 'tepih') { const slojeva = slabo ? 9 : 16, gg = new THREE.InstancedBufferGeometry(); gg.index = m.geometry.index; for (const k of ['position', 'normal', 'uv']) gg.setAttribute(k, m.geometry.getAttribute(k)); gg.instanceCount = slojeva; gg.setAttribute('sloj', new THREE.InstancedBufferAttribute(new Float32Array(Array.from({ length: slojeva }, (_, i) => i / (slojeva - 1))), 1)); m.geometry = gg; m.frustumCulled = false; m.material = mats[n] = mat(n, S.TEPIH, tex(n), { vertexShader: S.TEPIH_V }); m.userData.bezOdsjaja = true }
        else m.material = mats[n] = mat(n, S.POVRS, tex(n), n === 'zavese' || n === 'd_stvari' || n === 'fotelja' ? { side: THREE.DoubleSide } : {}) })
      Z.kuca.add(g)
      // tamna letvica u prorezu ispod zidova; produzena je ispod poda jer u odsjaju (kuca naopako) tu zaklanja susednu sobu
      for (const [x0, x1, z] of [[-3.5, 1.085, -4.225], [1.96, 3.7, -4.225], [-3.5, 1.28, -10.425]]) { const l = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, 1.5), mat('letvica', S.LETVICA)); l.position.set((x0 + x1) / 2, .012 - .75, z); Z.kuca.add(l) }
      const nebo = new THREE.Mesh(new THREE.PlaneGeometry(26, 9), mat('nebo', S.NEBO)); nebo.position.set(-7, 2.5, -8); nebo.rotation.y = Math.PI / 2; nebo.userData.bezOdsjaja = true; Z.kuca.add(nebo)
      const P = PLATNO, pl = new THREE.Mesh(new THREE.PlaneGeometry(P.x1 - P.x0, P.z1 - P.z0), mat('platno', S.PLATNO, Z.pl.u)); pl.position.set((P.x0 + P.x1) / 2, (P.z0 + P.z1) / 2, -P.y + .002); pl.visible = false; pl.userData.bezOdsjaja = true; Z.pl.m = pl; Z.kuca.add(pl); scene.add(Z.kuca)
    }
    const puni = async (n: string, sve: boolean, q = d) => { const k = async (w: 'dan' | 'led') => { const t = await broj(T(n, w, q)); await kuca; mats[n].uniforms[w === 'dan' ? 'tD' : 'tL'].value = t }
      const a = async () => { const t = await (sve ? broj(A(n, q), 2) : A(n)); await kuca; if (mats[n]) mats[n].uniforms.tA.value = t }
      if (sve) await Promise.all([k('dan'), k('led'), a()]); else return { k, a } }
    const kuca = svet()
    const kamen = async (q: string) => { const b = await new THREE.ImageBitmapLoader(man).setOptions({ premultiplyAlpha: 'none', colorSpaceConversion: 'none' }).loadAsync(`/3d/${q}/kamen.webp`); const t = new THREE.Texture(b as unknown as HTMLImageElement); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.MirroredRepeatWrapping; t.anisotropy = gl.capabilities.getMaxAnisotropy(); t.needsUpdate = true; return t }
    const pod = async () => { const [t] = await Promise.all([broj(kamen('sd'), 2), ...(['podsv', 'pod2sv'] as const).map(async n => { const q = n === 'pod2sv' ? 'sd' : d, [x, y] = await Promise.all([T(n, 'dan', q), T(n, 'led', q)]); ima++; await kuca; mats[n].uniforms.tD.value = x; mats[n].uniforms.tL.value = y })]); await kuca; mats.podsv.uniforms.tA.value = mats.pod2sv.uniforms.tA.value = t; ima++; if (ziv) napredak(ima / ukupno) }
    ;(async () => {
      // soba iza prolaza prvo dobija svetlo i prosecnu boju, pune teksture stizu posle ulaska
      const T2 = async (n: string) => { const [x, y] = await Promise.all([T(n, 'dan', 'sd'), T(n, 'led', 'sd')]); ima++; if (ziv) napredak(ima / ukupno); await kuca; mats[n].uniforms.tD.value = x; mats[n].uniforms.tL.value = y }
      await Promise.all([kuca, pod(), ...PRVO.map(n => puni(n, true, n === 'stolica' ? 'sd' : d)), ...POSLE.map(T2)]); if (!ziv) return
      linije(); kadar(cam, veza.s, size.width, size.height); const r = st.current
      performance.mark('hos-ulaz')
      // materijali i teksture idu na karticu dok linija jos crta slovo, da uvod krene bez zastoja
      const predah = () => new Promise<void>(k => setTimeout(k, 0)); await gl.compileAsync(scene, cam)
      for (const m of Object.values(mats)) { for (const k of ['tA', 'tD', 'tL']) { const t = m.uniforms[k]?.value as THREE.Texture | null; if (t) gl.initTexture(t) } await predah() }
      if (!ziv) return
      { const proba = new THREE.WebGLRenderTarget(8, 8); Z.kuca.traverse(o => { o.frustumCulled = false }); gl.setRenderTarget(proba); gl.render(scene, cam); gl.setRenderTarget(null); proba.dispose(); Z.kuca.traverse(o => { o.frustumCulled = !o.userData.bezOdsjaja }) }
      r.radi = true; invalidate(); requestAnimationFrame(() => requestAnimationFrame(() => ziv && spremno()))
      await new Promise<void>(r => { const c = () => document.documentElement.dataset.uvod === 'gotov' ? r() : void setTimeout(c, 200); c() })
      // prvo ono sto treba platnu: slika prvog projekta
      const slika = async (i: number) => { const v = slabo ? 1050 : 2100, u = async (f: string, crtez: boolean) => { const b = await new THREE.ImageBitmapLoader(man).setOptions({ premultiplyAlpha: 'none', colorSpaceConversion: 'none', imageOrientation: 'flipY' }).loadAsync(f), t = new THREE.Texture(b as unknown as HTMLImageElement); t.flipY = false; t.colorSpace = THREE.NoColorSpace; if (crtez) t.format = THREE.RedFormat; t.unpackAlignment = 1; t.anisotropy = 4; t.needsUpdate = true; return t }
        const [x, l] = await Promise.all([u(`/projekti/${PROJEKTI[i].slug}-${v}.webp`, false), u(`/projekti/${PROJEKTI[i].slug}-linije-${v}.webp`, true)]); if (!ziv) return; gl.initTexture(x); await predah(); gl.initTexture(l); Z.pl.sl[i] = x; Z.pl.li[i] = l; invalidate() }
      await slika(0); if (!ziv) return
      // biblioteka materijala: krece posle prvog projekta, a crtez za platno odmah
      { const teks = async (f: string, boja: boolean) => { const t = await (f.endsWith('ktx2') ? ktx : tl).loadAsync(f); t.flipY = false; t.colorSpace = boja ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = boja ? ani : 4; return t as THREE.Texture }
        const b = Z.bib = new Biblioteka(Z.z, mats.podsv.uniforms.tA, { gl, gltf: new GLTFLoader(man).setMeshoptDecoder(MeshoptDecoder), tekstura: teks, slabo, budi: invalidate }); scene.add(b.grupa); Z.sto = new RadniSto(Z.z.lut, { gl, gltf: new GLTFLoader(man).setMeshoptDecoder(MeshoptDecoder), tekstura: teks, slabo, budi: invalidate }); soba.pokazi = (k, i, p) => b.pokazi(k, i, p); }
      const ostale = (async () => { for (let i = 1; i < PROJEKTI.length; i++) await slika(i).catch(() => {}); if (ziv) st.current.bibUcitaj = true; invalidate() })()
      if (d === 'hd') void detalj('hd').catch(() => {})
      if (d === 'hd') { // ono sto se gleda izbliza prvo dobija punu ostrinu: kamen 4K, pa stolica
        const zameni = (m: string[], k: string, t: THREE.Texture) => { gl.initTexture(t); const s = mats[m[0]].uniforms[k].value as THREE.Texture; for (const n of m) mats[n].uniforms[k].value = t; s?.dispose(); invalidate() }
        const [a, x, y, t] = await Promise.all([A('stolica'), T('stolica', 'dan'), T('stolica', 'led'), kamen('hd')]); if (!ziv) return
        zameni(['stolica'], 'tA', a); zameni(['stolica'], 'tD', x); zameni(['stolica'], 'tL', y); for (;;) { await predah(); if (!ziv) return; if (Math.abs(veza.cilj - veza.s) < .0005) break; await new Promise(k => setTimeout(k, 150)) } // 4K kamen samo dok kamera miruje
        zameni(['podsv', 'pod2sv'], 'tA', t); document.documentElement.dataset.ostro = '1' }
      for (const n of POSLE) { const t = await A(n); if (!ziv) return; const s = mats[n].uniforms.tA.value as THREE.Texture; mats[n].uniforms.tA.value = t; gl.initTexture(t); s?.dispose(); invalidate()
        if (d === 'hd') { const [x, y] = await Promise.all([T(n, 'dan'), T(n, 'led')]); if (!ziv) return; const u = mats[n].uniforms; for (const [k, v] of [['tD', x], ['tL', y]] as const) { gl.initTexture(v); (u[k].value as THREE.Texture).dispose(); u[k].value = v } invalidate() } }
      await ostale; document.documentElement.dataset.sve = '1'
      for (;;) { if (!ziv) return; if (document.documentElement.dataset.bib === 'sve') break; await new Promise(k => setTimeout(k, 400)) } st.current.stoUcitaj = true; invalidate()
    })().catch(e => { console.error('Scena', e); document.documentElement.dataset.prikaz = 'klasican' })

    function linije() {
      const L = (ivice as number[]).slice(), dod = (p: [number, number][], y: number) => p.forEach((q, i) => { const r = p[(i + 1) % p.length]; L.push(...stolica(q[0], y, q[1]), ...stolica(r[0], y, r[1])) })
      for (const y of [-.24, .24]) dod(S_LINIJA, y); for (const y of [-.24, -.17, .17, .24]) dod(S_STUB, y)
      const n = L.length / 6, f = new Float32Array(L), ib = new THREE.InstancedInterleavedBuffer(f, 6), g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([0, -1, 0, 1, -1, 0, 1, 1, 0, 0, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('a1', new THREE.InterleavedBufferAttribute(ib, 3, 0)); g.setAttribute('b1', new THREE.InterleavedBufferAttribute(ib, 3, 3)); g.instanceCount = n
      const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ vertexShader: S.LINIJE_V, fragmentShader: S.LINIJE, uniforms: Z.z, transparent: true, depthWrite: false, side: THREE.DoubleSide })); m.frustumCulled = false; m.name = 'linije'; Z.ravni.add(m)
      for (const [h, s, y] of [[H_LINIJA, S_LINIJA, -.242], [H_STUB, S_STUB, -.242]] as const) {
        const tri = THREE.ShapeUtils.triangulateShape(s.map(p => new THREE.Vector2(p[0], p[1])), []), pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(s.length * 3), 3)); pg.setIndex(tri.flat())
        const pm = new THREE.Mesh(pg, new THREE.MeshBasicMaterial({ color: new THREE.Color(224 / 255, 205 / 255, 195 / 255), side: THREE.DoubleSide, transparent: true, depthTest: false, toneMapped: false })); pm.frustumCulled = false; pm.renderOrder = 9; pm.userData = { h, k: s.map(p => new THREE.Vector3(...stolica(p[0], y, p[1]))) }; Z.ravni.add(pm)
      }
      scene.add(Z.ravni)
    }
    return () => { ziv = false; scene.remove(Z.kuca, Z.ravni); Z.bib?.unisti(); if (Z.bib) scene.remove(Z.bib.grupa); Z.bib = null; Z.sto?.unisti(); Z.sto = null; Z.pre?.unisti(); Z.pre = null; skok.sad = skok.sledeci = null; soba.pokazi = () => {}; ktx.dispose(); veza.budi = soba.budi = () => {} }
  }, []) // eslint-disable-line

  const tmp = useMemo(() => ({ a: new THREE.Vector3(), b: new THREE.Vector3(), v: new THREE.Vector2() }), [])
  useFrame((_, dt0) => {
    const r = st.current; if (!r.radi) return
    const dt = Math.min(dt0, .05), z = Z.z, e = 1 - Math.exp(-dt * 5.5), w = size.width, h = size.height
    // preskakanje sekcija: papir prekrije stari kadar, a kad je odrediste ucitano kamera je odmah tamo
    const sk = skok.sad
    if (sk && sk.f !== 'crta') {
      const T = sk.treba, uB = T !== 'kuca' && T !== 'platno', uS = T === 'sto' || T === 'soba'; if (uB) r.bibUcitaj = true; if (uS) r.stoUcitaj = true
      const ima = T === 'kuca' || (T === 'platno' ? !!Z.pl.li[0] : !!Z.bib?.spremna && !!Z.pl.li[ULAZ] && (!uS || (!!Z.sto?.spremna && (T === 'sto' || Z.sto.soba))))
      if (sk.f === 'papir') { if (!ima) sk.ceka += dt0; if (ima || sk.ceka > NAJDUZE) { delete document.documentElement.dataset.ceka; veza.ulaz = 0; sk.primeni(); if (ima) { // sve sto inace stize polako sada stane na svoje mesto
        const na = veza.koCilj > 0; veza.s = veza.cilj; veza.bib = veza.bibCilj; veza.sto = na ? 1 : veza.stoCilj; veza.k = na ? 5 : veza.stoCilj > .9 ? veza.kCilj : 0; veza.ko = veza.koCilj; Z.sto?.smesta(); r.a = r.b = veza.pr >= 0 && (veza.pr === ULAZ || Z.pl.li[veza.pr]) ? veza.pr : -1; r.t = 1; document.documentElement.dataset.platno = String(r.a) }
        sk.f = 'crta' } else if (sk.ceka > .7) document.documentElement.dataset.ceka = '1' }
    }
    const miruje = !!sk && sk.f === 'crta'
    veza.s += (veza.cilj - veza.s) * e; if (!miruje) { veza.cmx += (veza.mx - veza.cmx) * e * .6; veza.cmy += (veza.my - veza.cmy) * e * .6 }
    // radni sto: talas otkrije papir sa crtezom biblioteke, pa kamera krene. k stize za skrolom, ali ne brze nego sto olovka moze da crta
    const sto = Z.sto, imaSto = !!sto?.spremna; if (sto && (r.stoUcitaj || (veza.stoCilj > 0 && Z.bib?.spremna))) { const ras = uspravno(w, h) ? 't' : 's'; if (sto.ras !== ras) void sto.ucitaj(ras).catch(e => { console.warn('Radni sto nije ucitan', e); sto.unisti(); Z.sto = null }) }
    // spustanje u sobu krece tek kad je peti korak gotov, a na putu nazad sto saceka da se kamera podigne
    const dole = veza.ko > 0, oc = imaSto && veza.bib > .97 ? (dole ? 1 : veza.stoCilj) : 0, kc = veza.sto > .9 ? (dole ? 5 : veza.kCilj) : 0, uc = imaSto && sto!.soba && veza.k > 4.98 ? (veza.koCilj < 1 && veza.ko === 1 && !sto!.uPolasku ? 1 : veza.koCilj) : 0 // kamera ode iz sobe tek kad se soba vrati u stanje u kome ju je zatekla
    if (veza.ko !== uc) { const x = (uc - veza.ko) * (1 - Math.exp(-dt * 6)), m = dt * .36 * (uc < veza.ko ? 1.7 : 1); veza.ko += Math.max(-m, Math.min(m, x)); if (Math.abs(uc - veza.ko) < .0008) veza.ko = uc }
    if (veza.sto !== oc) { const x = (oc - veza.sto) * (1 - Math.exp(-dt * 5)); veza.sto += Math.max(-dt * .9, Math.min(dt * .6, x)); if (Math.abs(oc - veza.sto) < .0008) veza.sto = oc }
    if (veza.k !== kc) { const x = (kc - veza.k) * (1 - Math.exp(-dt * 6)), m = dt * (veza.k < 1 && kc >= veza.k ? .5 : .75) * Math.max(1, Math.abs(kc - veza.k) * 1.2) * (kc < veza.k ? 1.8 : 1); veza.k += Math.max(-m, Math.min(m, x)); if (Math.abs(kc - veza.k) < .0008) veza.k = kc }
    const naStolu = imaSto && veza.sto >= .42
    const mirno = veza.uvod ? 0 : 1 - Math.min(1, veza.sto * 12); kadar(cam, veza.s, w, h, veza.cmx * mirno, veza.cmy * mirno, veza.ulaz, veza.bib)
    // biblioteka se ucita kad stigne sve pred njom, ili odmah ako je posetilac vec krenuo ka njoj
    const bib = Z.bib, spremna = !!bib?.spremna && !!Z.pl.li[ULAZ]
    if (bib && (r.bibUcitaj || veza.pr >= ULAZ - 1)) { const ras = uspravno(w, h) ? 't' : 's'; if (bib.ras !== ras) { Z.pl.li[ULAZ]?.dispose(); Z.pl.li[ULAZ] = null; soba.sprema = false; const nije = () => { if (bib.ras === ras) bib.unisti(); r.bibUcitaj = false }
      void Promise.all([bib.ucitaj(ras), new THREE.TextureLoader().loadAsync(`/projekti/biblioteka-${ras}-linije-${slabo ? 1050 : 2100}.webp`)]).then(([, l]) => { if (bib.ras !== ras) return; l.colorSpace = THREE.NoColorSpace; l.anisotropy = 4; gl.initTexture(l); Z.pl.li[ULAZ] = l; soba.sprema = true; document.documentElement.dataset.bib ??= '1'; invalidate() }, nije) } }
    // kamera ceka pred platnom dok se ono ne otvori
    const otvoreno = spremna && ((r.a === ULAZ && r.t === 1) || (r.b === ULAZ && r.t > .72)), bc = otvoreno ? veza.bibCilj : Math.min(veza.bibCilj, spremna ? .22 : 0)
    if (veza.bib !== bc) { veza.bib += (bc - veza.bib) * (1 - Math.exp(-dt * 4)); if (Math.abs(bc - veza.bib) < .0002) veza.bib = bc }
    if (veza.bib > .99) { r.uz ??= document.querySelector<HTMLElement>('.uzorci'); const [x, y] = pomakStuba(cam, w, h); r.uz?.style.setProperty('--par-x', x.toFixed(1) + 'px'); r.uz?.style.setProperty('--par-y', y.toFixed(1) + 'px') }
    const uBib = veza.bib > .12, talasa = bib?.korak(dt) ?? false; if (bib) bib.grupa.visible = spremna && (r.a === ULAZ || r.b === ULAZ) && veza.talas > 0
    z.uLin.value = veza.lin; z.uTalas.value = veza.talas; z.uLed.value = veza.led; gl.getDrawingBufferSize(tmp.v); z.uEkran.value.copy(tmp.v); z.uDeb.value = Math.max(1, .85 * gl.getPixelRatio()) * 1.15
    // platno: jedan prelaz po projektu; ako posetilac za to vreme ode dalje, tekuci se ubrza pa ide pravo na poslednji
    const P = Z.pl, ima = (i: number) => i < 0 || (i === ULAZ ? spremna : !!P.li[i])
    if (P.m) {
      if (r.t < 1) { r.t = Math.min(1, r.t + dt / (veza.pr === r.b ? 1.9 : .8)); if (r.t === 1) r.a = r.b }
      if (r.t === 1 && veza.pr !== r.a && ima(veza.pr)) { r.b = veza.pr; r.t = 0; if (r.b === ULAZ && r.a < 0 && P.sl[ULAZ - 1]) r.a = ULAZ - 1; if (r.a === ULAZ && r.b < 0) r.b = ULAZ - 1; document.documentElement.dataset.platno = String(r.b) }
      const g = r.t === 1 ? r.a : r.b, u = P.u; P.m.visible = (r.a >= 0 || r.b >= 0) && !(r.t === 1 && r.a === ULAZ); z.uRupa.value = r.a === ULAZ || g === ULAZ ? 1 : 0; u.uOtvor.value = g === ULAZ ? 1 : 0
      u.pA.value = P.sl[r.a] ?? null; u.uA.value = r.a >= 0 && r.a !== ULAZ ? 1 : 0; u.pB.value = P.sl[g] ?? null; u.lB.value = P.li[g] ?? null; u.uB.value = g >= 0 ? 1 : 0; u.uT.value = r.t
      const A = r.a < 0 ? SVETLO.a : SVETLO.b, B = g < 0 ? SVETLO.a : SVETLO.b, k0 = Math.max(0, Math.min(1, (r.t - .12) / .8)), k = k0 * k0 * (3 - 2 * k0), boji = (u: THREE.IUniform, a: number[], b: number[]) => (u.value as THREE.Vector3).set(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k)
      boji(z.uDan, A.dan, B.dan); boji(z.uNise, A.nise, B.nise); z.uNoc.value = A.noc + (B.noc - A.noc) * k
    }
    // H na ekranu -> stolica u prostoru
    const t = veza.pretop
    Z.ravni.children.forEach(o => { const m = o as THREE.Mesh; if (!m.userData.h) { m.visible = veza.lin > 0 && veza.talas < 13; return }
      const mt = m.material as THREE.MeshBasicMaterial; mt.opacity = veza.linija; m.visible = veza.linija > .001; if (!m.visible) return
      const p = m.geometry.getAttribute('position') as THREE.BufferAttribute, H = m.userData.h as [number, number][], K = m.userData.k as THREE.Vector3[]
      H.forEach((q, i) => { tmp.a.set((veza.h.x + (q[0] - 66) * veza.h.k) / w * 2 - 1, 1 - (veza.h.y + (q[1] - 166) * veza.h.k) / h * 2, .5).unproject(cam).sub(cam.position).normalize(); tmp.a.multiplyScalar(4.4 / Math.abs(tmp.a.z)).add(cam.position); tmp.b.copy(tmp.a).lerp(K[i], t); tmp.b.x += Math.sin(t * Math.PI) * (tmp.b.y - .5) * .12; p.setXYZ(i, tmp.b.x, tmp.b.y, tmp.b.z) }); p.needsUpdate = true })
    // odsjaj: ista kuca naopako, pola rezolucije
    const od = r.odsjaj && veza.talas > 0 && !naStolu; z.uOdsjaj.value = od ? 1 : 0; if (!od) bib?.odsjaj(false, 0); const dom = (veza.lin > 0 || veza.talas > 0) && -cam.position.z < PLATNO.y - .01; Z.kuca.visible = dom
    if (od) { if (!r.q) r.q = slabo ? .3 : .5; const q = r.q; z.uLod.value = 2.4 + Math.log2(q / .5); const rw = Math.max(4, Math.round(tmp.v.x * q)), rh = Math.max(4, Math.round(tmp.v.y * q)); if (Z.rt.width !== rw || Z.rt.height !== rh) Z.rt.setSize(rw, rh)
      // u biblioteci se ogleda samo ona, oko ravni svog poda
      const G = uBib && bib ? bib.grupa : Z.kuca, vidi = bib?.grupa.visible ?? false
      bib?.odsjaj(uBib, z.uLod.value)
      const sk: THREE.Object3D[] = []; G.traverse(o => { if ((o.userData.pod || o.userData.bezOdsjaja || o.name === 'staklo') && o.visible) { o.visible = false; sk.push(o) } }); Z.ravni.visible = false; z.uLinearno.value = 1; z.tO.value = null; if (uBib) Z.kuca.visible = false; else if (bib) bib.grupa.visible = false; G.scale.y = -1; G.updateMatrixWorld(true)
      gl.setRenderTarget(Z.rt); gl.setClearColor(0, 1); gl.clear(); gl.render(scene, cam); gl.setRenderTarget(null); gl.setClearColor(ESPRESO, 1); G.scale.y = 1; G.updateMatrixWorld(true); z.uLinearno.value = 0; z.tO.value = Z.rt.texture; Z.ravni.visible = true; Z.kuca.visible = dom; if (bib) bib.grupa.visible = vidi; sk.forEach(o => { o.visible = true }) }
    let soba5 = false; if (!naStolu) gl.render(scene, cam)
    if (imaSto && veza.sto > 0) { sto!.namesti(veza.k, veza.sto, w, h, veza.cmx, veza.cmy, veza.ko); soba5 = veza.ko === 1 && sto!.stanje(veza.koCilj < 1 ? 0 : stanjeSobe(), dt, veza.koCilj < 1, w, h); { const de = document.documentElement, u = veza.ko > .985; if (u !== (de.dataset.usobi === '1')) { if (u) de.dataset.usobi = '1'; else delete de.dataset.usobi } } if (naStolu) gl.render(sto!.scena, sto!.cam); else { gl.autoClear = false; gl.clearDepth(); gl.render(sto!.scena, sto!.cam); gl.autoClear = true } }
    if (sk) { let p = Z.pre; if (p && (p.w !== tmp.v.x || p.h !== tmp.v.y)) { p.unisti(); p = Z.pre = null; if (sk.f !== 'crta') sk.prazno = true } p ??= Z.pre = new Prelaz(gl)
      if (sk.f === 'pocetak') { if (!sk.prazno) p.stari(); else sk.p = 1; sk.f = 'papir' }
      else { sk.p = Math.min(1, sk.p + dt / .8); if (sk.f === 'crta') { p.novi(naStolu ? sto!.scena : scene, naStolu ? sto!.cam : cam, naStolu && veza.ko < .5 ? 1 : .8); sk.t = Math.min(1, sk.t + dt / TRAJE) } }
      p.crtaj(sk); if (sk.t > .7 && !sk.vraceni) { sk.vraceni = true; sk.natpisi() }
      if (sk.t === 1) { p.unisti(); Z.pre = null; skok.sad = skok.sledeci; skok.sledeci = null; if (!skok.sad) sk.kraj() } }
    const zivo = !!skok.sad || talasa || soba5 || (veza.ko === 1 && veza.koCilj < 1) || veza.sto !== oc || veza.ko !== (imaSto && sto!.soba && veza.k > 4.98 ? veza.koCilj : 0) || veza.k !== (veza.sto > .9 ? (veza.ko > 0 ? 5 : veza.kCilj) : 0) || veza.bib !== bc || veza.uvod || r.t < 1 || (veza.pr !== r.a && ima(veza.pr)) || Math.abs(veza.cilj - veza.s) > .00005 || Math.abs(veza.mx - veza.cmx) + Math.abs(veza.my - veza.cmy) > .002
    // cuvar brzine: prvo gustina piksela, pa odsjaj u manjoj rezoluciji, i tek na kraju bez odsjaja
    if (zivo && !sk && !document.hidden) { r.n++; r.spor += dt0 > .024 ? 1 : 0; if (r.n >= 50) { if (r.spor > 32) { if (gl.getPixelRatio() > 1.3) gl.setPixelRatio(Math.max(1.25, gl.getPixelRatio() - .5)); else if (r.odsjaj && r.q > .22) r.q = .22; else if (gl.getPixelRatio() > 1) gl.setPixelRatio(1); else if (r.odsjaj && dt0 > .055) r.odsjaj = false } r.n = r.spor = 0 } } else r.n = r.spor = 0
    ;(window as unknown as { __k: unknown }).__k = { miran: !zivo, calls: gl.info.render.calls, tri: gl.info.render.triangles, dpr: gl.getPixelRatio(), odsjaj: r.odsjaj && r.q, tex: gl.info.memory.textures }
    if (zivo) invalidate()
  }, 1)
  // dodir povrsine menja materijal
  useEffect(() => {
    const el = gl.domElement.closest<HTMLElement>('.platno') ?? gl.domElement, d = document.documentElement; let dole: { x: number; y: number; k: number; p: [number, number, number] } | null = null
    const gde = (e: PointerEvent) => veza.bib > .9 && !veza.sto ? Z.bib?.pogodi(e.clientX / size.width * 2 - 1, 1 - e.clientY / size.height * 2, cam) ?? null : null
    const pusti = () => { dole = null; delete d.dataset.prst }
    const dn = (e: PointerEvent) => { if (e.button || !e.isPrimary) return; const h = gde(e); if (!h) return
      dole = { x: e.clientX, y: e.clientY, ...h }; d.style.setProperty('--prst-x', e.clientX + 'px'); d.style.setProperty('--prst-y', e.clientY + 'px'); d.dataset.prst = '1' }
    const mv = (e: PointerEvent) => { if (dole) { if (Math.hypot(e.clientX - dole.x, e.clientY - dole.y) > 10) pusti(); return } if (e.pointerType === 'mouse') el.style.cursor = gde(e) ? 'pointer' : '' }
    const up = () => { const x = dole; pusti(); if (x) soba.dodir(x.k, x.p) }
    el.addEventListener('pointerdown', dn); el.addEventListener('pointermove', mv); addEventListener('pointerup', up); addEventListener('pointercancel', pusti); addEventListener('blur', pusti); addEventListener('scroll', pusti, { passive: true })
    return () => { pusti(); el.removeEventListener('pointerdown', dn); el.removeEventListener('pointermove', mv); removeEventListener('pointerup', up); removeEventListener('pointercancel', pusti); removeEventListener('blur', pusti); removeEventListener('scroll', pusti) }
  }, [size.width, size.height]) // eslint-disable-line
  return null
}

export default function Scena(p: { napredak: (n: number) => void; spremno: () => void }) {
  const slabo = typeof window !== 'undefined' && (matchMedia('(max-width: 820px)').matches || ((navigator as { deviceMemory?: number }).deviceMemory ?? 8) <= 4)
  return <Canvas frameloop="demand" flat linear dpr={[1, 2]} gl={{ antialias: true, powerPreference: 'high-performance', alpha: false }} camera={{ manual: true } as never} onCreated={({ gl }) => { gl.setClearColor(ESPRESO, 1); gl.info.autoReset = true }} aria-hidden="true"><Kuca {...p} slabo={slabo} /></Canvas>
}
