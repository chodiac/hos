// node studio/predlozi/naslov.mjs [A,B,C] [1759,1440,375] : skice naslova preko cistog kadra pocetne (docs/naslov/kadrovi/cist_<w>.png) -> docs/naslov/kadrovi/<skica>_<w>.png ; kod sajta se ne menja
import puppeteer from 'puppeteer-core'
import { readFileSync } from 'node:fs'
const [koje = 'A,B,C', sir = '1759,1440,375'] = process.argv.slice(2), maska = !!process.env.MASKA
// mere iz kadra (px): zid = levo, vrh, desno; sunce = vrh mrlje; spoj = tamna bronza na nozi stolice
const M = { 1759: { h: 1310, rub: 56, logo: 110, zid: [125, 104, 1051], sunce: 478, spoj: [489, 1024], p: 27 }, 1440: { h: 810, rub: 46, logo: 90, zid: [254, 65, 826], sunce: 298, spoj: [481, 633], p: 21.6 }, 375: { h: 812, rub: 20, logo: 54, zid: [0, 212, 246], sunce: 334, spoj: [62.5, 512], p: 19, tel: 1 } }
const marc = readFileSync('public/fontovi/marcellus.woff').toString('base64')
const b = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true })
await Promise.all(sir.split(',').flatMap(w => koje.split(',').map(async s => {
  const m = M[w], p = await b.newPage(); p.on('pageerror', e => console.log(s, w, 'GRESKA', e.message)); p.on('console', e => console.log(s, w, e.text()))
  await p.setViewport({ width: +w, height: m.h, deviceScaleFactor: 2 })
  const slika = readFileSync(`docs/naslov/kadrovi/${s === 'B' && !maska ? 'svetlo' : 'cist'}_${w}.png`).toString('base64')
  await p.setContent(`<link rel="stylesheet" href="https://api.fontshare.com/v2/css?f[]=melodrama@400&display=swap"><style>@font-face{font-family:Marcellus;src:url(data:font/woff;base64,${marc})}*{margin:0}body{background:url(data:image/png;base64,${slika}) 0 0/100% 100%;height:100vh;overflow:hidden;color:#F9F4F1}svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}.p{position:absolute;font:400 ${m.p}px/1.38 Marcellus;white-space:nowrap}</style><svg id="s"></svg>`, { waitUntil: 'load' })
  await p.evaluate(async (s, m, W, maska) => {
    await Promise.all([document.fonts.load('100px Melodrama', 'Od'), document.fonts.load('100px Marcellus', 'Od')])
    const S = document.getElementById('s'), NS = 'http://www.w3.org/2000/svg', KREM = '#F9F4F1', KREM2 = '#E0CDC3'
    const el = (n, a, u = S, t) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); if (t) e.textContent = t; u.append(e); return e }
    const tx = (t, x, y, f, a = {}, u = S) => el('text', { x, y, 'font-size': f, 'font-family': a.ff ?? 'Melodrama', 'letter-spacing': a.ls ?? 0, fill: KREM, style: 'white-space:pre', ...a }, u, t)
    const sirina = (t, f, a = {}) => { const e = tx(t, 0, 0, f, a), r = e.getComputedTextLength(); e.remove(); return r }
    const uklopi = (t, w, a = {}) => 100 * w / sirina(t, 100, a)
    const podnaslov = (x, y, r = ['Kreiramo prostore gde', 'estetika prati funkcionalnost.']) => { const d = document.createElement('div'); d.className = 'p'; d.innerHTML = r.join('<br>'); d.style.left = x + 'px'; d.style.top = y + 'px'; document.body.append(d) }
    const L = m.rub, tel = m.tel, R1 = 'Od prve skice', R2 = 'do poslednjeg detalja', db = tel ? .55 : Math.max(1, W / 1350)
    if (s === 'A') { // crtez prelazi u gotova slova
      const f = tel ? uklopi(R2, W - 2 * L) : Math.min(uklopi(R2, m.zid[2] - 34 - L), (m.sunce - m.logo) / 2.42), red = f * 1.06, y2 = tel ? 178 : Math.min(m.sunce - f * .3, m.logo + 260 + red), y1 = y2 - red, w1 = sirina(R1, f), w2 = sirina(R2, f)
      const D = el('defs', {}); D.innerHTML = `<linearGradient id="g2" gradientUnits="userSpaceOnUse" x1="${L}" x2="${L + w2}"><stop offset="0" stop-color="#fff" stop-opacity=".16"/><stop offset=".34" stop-color="#fff" stop-opacity=".42"/><stop offset=".62" stop-color="#fff" stop-opacity="1"/></linearGradient><mask id="m2" maskUnits="userSpaceOnUse" x="0" y="0" width="${W}" height="${m.h}"><rect width="${W}" height="${m.h}" fill="url(#g2)"/></mask><linearGradient id="g3" gradientUnits="userSpaceOnUse" x1="${L}" x2="${L + w2}"><stop offset=".45" stop-color="#fff"/><stop offset=".66" stop-color="#fff" stop-opacity="0"/></linearGradient><mask id="m3" maskUnits="userSpaceOnUse" x="0" y="0" width="${W}" height="${m.h}"><rect width="${W}" height="${m.h}" fill="url(#g3)"/></mask>
        <linearGradient id="v" gradientUnits="userSpaceOnUse" x1="0" x2="${L + w2 * 1.04}"><stop offset="0" stop-color="${KREM2}" stop-opacity=".62"/><stop offset=".6" stop-color="${KREM2}" stop-opacity=".42"/><stop offset="1" stop-color="${KREM2}" stop-opacity="0"/></linearGradient>
        <pattern id="h" patternUnits="userSpaceOnUse" width="${f * .052}" height="${f * .052}" patternTransform="rotate(38)"><rect width="${f * .021}" height="${f * .052}" fill="${KREM}"/></pattern>`
      const xh = f * .455, vis = f * .69 // pomocne linije: osnova, visina malih slova, visina velikih
      for (const [y, d] of [[y1, 0], [y1 - xh, 0], [y1 - vis, 1], [y2, 0], [y2 - xh, 0]]) el('rect', { x: 0, y: y - .5, width: L + w2 * 1.04, height: 1, fill: 'url(#v)', opacity: d ? .7 : 1 })
      const wO = sirina('O', f); el('circle', { cx: L + wO * .5, cy: y1 - vis * .5, r: vis * .535, fill: 'none', stroke: KREM2, 'stroke-opacity': .5, 'stroke-width': 1 })
      for (const x of [L + wO * .06, L + wO * .94]) el('path', { d: `M${x} ${y1 - vis * 1.22}V${y1 + vis * .2}`, stroke: KREM2, 'stroke-opacity': .42, 'stroke-width': 1 })
      const lin = { fill: 'none', stroke: KREM, 'stroke-width': db, 'stroke-linejoin': 'round' }, xs = L + sirina('Od prve ', f)
      tx('Od prve', L, y1, f, lin); tx('skice', xs, y1, f, { fill: 'url(#h)' }); tx('skice', xs, y1, f, lin)
      tx(R2, L, y2, f, { ...lin, mask: 'url(#m3)' }); tx(R2, L, y2, f, { mask: 'url(#m2)' }); podnaslov(L, tel ? 214 : Math.max(y2 + f * .62, m.sunce + (W === 1440 ? 40 : 20)), tel ? ['Kreiramo prostore gde', 'estetika prati funkcionalnost.'] : undefined)
      console.log(`font ${f.toFixed(0)} y ${y1.toFixed(0)} ${y2.toFixed(0)} do ${(L + w2).toFixed(0)}`)
    }
    if (s === 'B') { // slova pricvrscena na zid, svetlo iza njih
      const x = tel ? L : m.zid[0] + (W === 1440 ? 24 : 54), sr = tel ? W - 2 * L : m.zid[2] - (W === 1440 ? 24 : 54) - x, R = tel ? ['OD PRVE SKICE', 'DO POSLEDNJEG', 'DETALJA'] : ['OD PRVE SKICE', 'DO POSLEDNJEG DETALJA'], a = { ff: 'Marcellus', ls: '.035em' }
      const f = uklopi(tel ? R[1] : R[1], sr, a), y0 = tel ? 122 : W === 1440 ? 168 : 296, red = f * (tel ? 1.12 : 1.36), sve = (at, u, dx = 0, dy = 0) => R.forEach((t, i) => tx(t, x + dx, y0 + i * red + dy, f, { ...a, ...at }, u))
      if (maska) { document.body.style.background = '#000'; sve({ fill: '#fff' }, S); return } // B se radi u dva koraka: maska slova -> naslov_svetlo.py (svetlo na malteru) -> lice slova
      el('defs', {}).innerHTML = `<linearGradient id="lice" x1="0" y1="0" x2="0" y2="1"><stop offset=".2" stop-color="#FBF3EA"/><stop offset="1" stop-color="#E9D9CA"/></linearGradient>`
      sve({ fill: 'url(#lice)' }, S)
      podnaslov(x, y0 + (R.length - 1) * red + (tel ? 24 : W === 1440 ? 34 : 56)); console.log(`f ${f.toFixed(0)}`)
    }
    if (s === 'C') { // linija iz logoa vodi od prve skice do spoja na stolici
      const [sx, sy] = m.spoj, f = tel ? uklopi(R1, W - 2 * L) : Math.min(uklopi(R1, m.zid[2] - 40 - L), W === 1440 ? 114 : 999), y1 = tel ? 132 : W === 1440 ? 203 : 300, w1 = sirina(R1, f), l = y1 + f * .33, r = tel ? 14 : 18, k = tel ? 6.5 : W === 1440 ? 10 : 13, x = L + 1.5
      const stl = { fill: 'none', stroke: KREM2, 'stroke-width': 2.2 }
      tx(R1, L - f * .03, y1, f); 
      el('path', { d: `M${L + w1} ${l - r}V${l - r * .2}Q${L + w1} ${l} ${L + w1 - r} ${l}`.replace(/^.*$/, `M${L + w1 * .985} ${l}H${x + r}Q${x} ${l} ${x} ${l + r}V${sy - r}Q${x} ${sy} ${x + r} ${sy}H${sx - k}`), ...stl })
      el('circle', { cx: sx, cy: sy, r: k, fill: 'none', stroke: '#FFD9AE', 'stroke-width': 2.2 })
      const u = L + (tel ? 16 : W === 1440 ? 26 : 32); podnaslov(u, l + (tel ? 18 : W === 1440 ? 26 : 40))
      if (tel) { tx(R2, L, 590, uklopi(R2, W - 2 * L)); el('path', { d: `M${x} ${sy - r}V554`, ...stl }) }
      else { const g = uklopi('do poslednjeg', sx - (W === 1440 ? 40 : 52) - u); tx('do poslednjeg', u, sy - g * 1.42, g); tx('detalja', u, sy - g * .46, g); console.log('mali', g.toFixed(0)) }
    }
  }, s, m, +w, maska)
  await p.screenshot({ path: `docs/naslov/kadrovi/${maska ? 'maska' : s}_${w}.png` }); await p.close()
})))
await b.close()
