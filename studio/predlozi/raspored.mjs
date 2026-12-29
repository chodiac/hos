// node studio/predlozi/raspored.mjs <w> <h> [A,B,C|T] : skice rasporeda Kontakta preko zivog sajta (dev 5340) -> docs/kontakt/raspored/<raspored>_<w>_<korak>.png ; kod sajta se ne menja
import puppeteer from 'puppeteer-core'
const [w, h, koji = 'A,B,C'] = process.argv.slice(2), W = +w, H = +h, tel = koji === 'T', st = m => new Promise(r => setTimeout(r, m)), log = new Set()
const b = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--hide-scrollbars'] }), p = await b.newPage()
p.on('pageerror', e => log.add('GRESKA ' + e.message.slice(0, 300)))
await p.setViewport({ width: W, height: H, deviceScaleFactor: tel ? 2 : 1, isMobile: tel, hasTouch: tel })
await p.goto((process.env.BASE ?? 'http://localhost:5340') + '/#kontakt', { waitUntil: 'domcontentloaded' })
await p.waitForFunction('document.documentElement.dataset.usobi==="1"&&document.documentElement.dataset.stanja&&!document.documentElement.dataset.preskok&&__k.miran', { timeout: 50000 }).catch(() => log.add('NIJE STIGLO'))
const mir = async () => { await st(500); await p.waitForFunction('__k.miran', { timeout: 15000 }).catch(() => log.add('nemirno')); await st(900) }
// pitanje postaje naslov: naziv dela ostaje samo na koti
await p.evaluate(() => { document.querySelectorAll('#kontakt .pit').forEach(e => { const q = e.querySelector(':scope>p'); e.querySelector('h3').textContent = q.textContent; q.style.display = 'none' }); const s = document.createElement('style'); s.id = 'skica'; document.head.append(s)
  const d = document.documentElement, c = getComputedStyle(d); window.__so = Object.fromEntries(['l', 'g', 'd', 'o'].map(k => [k, parseFloat(c.getPropertyValue('--so-' + k))])) })
const so = await p.evaluate(() => __so), odnos = (so.o - so.g) / (so.d - so.l), P = '[data-prikaz="3d"][data-mesto="kontakt"] #kontakt .kratak.kratak.kratak'
const u = (a, z) => a + (z - a) * Math.min(1, Math.max(0, (H - 810) / 500)), rub = Math.round(W * .032), desno = W - rub
const N = {
  A: () => { const sw = Math.round(W * .597), l = desno - sw, g = Math.round(u(166, 370)), sh = sw * odnos, kol = l - rub - Math.round(W * .05), dno = g + sh + 104, hh = Math.min(kol / 6.1, 78)
    return { soba: [l, g, sw], css: `${P} .pit{left:${rub}px;top:${g - 8}px;width:${kol}px}${P} .pit h3{font-size:${hh}px;line-height:1.04;text-wrap:balance}${P} .ploce{margin-top:${u(24, 34)}px;--pv:${u(116, 158)}px;gap:12px}${P} .siroke{--pv:${u(77, 104)}px;gap:10px}${P} .polja{margin-top:${u(18, 34)}px;gap:${u(12, 26)}px}
      ${P} .salji{left:${rub}px;bottom:auto;top:${dno - 74}px}${P} .put li:last-child b{visibility:hidden}${P} .domaci{right:auto;left:${l}px;bottom:auto;top:${g + sh + u(134, 160)}px}` } },
  B: () => { const kraj = Math.round(desno - W * .118), sir = kraj - rub, g = Math.round(u(112, 176)), sw = Math.round(u(W * .478, W * .56)), l = Math.round(rub + (sir - sw) / 2), sh = sw * odnos, k = Math.round(g + sh + u(20, 40)), raz = Math.round(W * .026), kol = (sir - 2 * raz) / 3, y = k + 26, pv = u(84, 132)
    return { soba: [l, g, sw], sve: 1, css: `${[0, 1, 2].map(i => `${P} .pit:nth-child(${i + 1}){left:${rub + i * (kol + raz)}px;top:${y}px;width:${kol}px}`).join('')}${P} .pit h3{font-size:${Math.min(kol / 11.4, 50)}px;line-height:1.15;white-space:nowrap}
      ${P} .ploce{margin-top:${u(12, 22)}px;--pv:${pv}px;gap:10px}${P} .siroke{--pv:${(pv * 2 - 10) / 3}px}${P} .siroke label{border-radius:18px}${P} .siroke rect{rx:17px}${P} .ploce span{font-size:${u(16.5, 20)}px;bottom:6px}${P} .crt{height:58%;left:auto;right:16px;translate:none;top:12%}
      ${P} .polja{margin-top:${u(8, 22)}px;gap:${u(6, 18)}px}${P} .put{left:${rub}px;top:${k}px;width:${sir}px;gap:${raz}px}${P} .put button{min-height:16px;padding:0;height:16px}${P} .put :is(span,b){display:none}${P} .put li:not(:last-child) button::before{border-right-width:1.6px}
      ${P} .salji{left:${rub + 2 * (kol + raz)}px;bottom:auto;top:${Math.round(y + u(212, 330))}px}${P} .domaci{display:none}` } },
  C: () => { const g = Math.round(u(122, 210)), sir = Math.round(W * .45), sw = Math.round(desno - rub - sir - W * .042), l = desno - sw, x = rub + Math.round(W * .027), kol = rub + sir - x, red = u(180, 270), f = Math.min(W * .0245, 46), pv = u(108, 168)
    return { soba: [l, Math.round(g + f * 1.15 + u(12, 20)), sw], sve: 1, css: `${[0, 1, 2].map(i => `${P} .pit:nth-child(${i + 1}){left:${x}px;top:${g + i * red}px;width:${kol}px}`).join('')}${P} .pit h3{font-size:${f}px;line-height:1.15;white-space:nowrap}
      ${P} .ploce{margin-top:${u(12, 20)}px;grid-template-columns:repeat(4,1fr);--pv:${pv}px;gap:12px;--od:29;--pr:8}${P} .siroke{grid-template-columns:repeat(3,1fr)}${P} .crt{height:54%;top:11%}${P} .siroke img{object-position:78% 60%;-webkit-mask:linear-gradient(0deg,#0000 16%,#000 62%);mask:linear-gradient(0deg,#0000 16%,#000 62%)}
      ${P} .polja{margin-top:${u(6, 18)}px;grid-template-columns:1fr 1fr;gap:0 24px}${P} .polja .uput{grid-column:1/3}
      ${P} .put{left:${rub}px;top:${g + 4}px;width:16px;height:${red * 3 - 24}px;grid-template-columns:none;grid-template-rows:repeat(3,1fr)}${P} .put button{min-height:0;height:100%;padding:0}${P} .put :is(span,b){display:none}
      ${P} .put button::before,${P} .put button::after{right:auto;bottom:0;height:auto;width:16px;border:solid var(--krem2);border-width:1.6px 0 0;background:linear-gradient(var(--krem2),var(--krem2)) 50% 0/1.6px 100% no-repeat}${P} .put li:last-child button::before{border-bottom-width:1.6px;border-right:0}${P} .put button::after{border-color:#FFD9AE;border-top-width:3.2px;background:linear-gradient(#FFD9AE,#FFD9AE) 50% 0/3.2px 100% no-repeat}
      ${P} .salji{left:${x}px;bottom:auto;top:${Math.round(g + 2 * red + f * 1.15 + u(112, 150))}px}${P} .domaci{right:auto;left:${l}px;bottom:auto;top:${Math.round(g + f * 1.15 + sw * odnos + u(44, 60))}px}` } },
  T: () => ({ css: `${P} .pit h3{font-size:32px;line-height:1.1;text-wrap:balance}${P} .ploce{margin-top:16px;--pv:88px}${P} .siroke{--pv:56px}${P} .polja{margin-top:14px;gap:14px}${P} .put{display:grid!important}` }),
}
for (const r of koji.split(',')) for (const k of ['1', '2']) {
  const n = N[r]()
  await p.evaluate((n, so) => { document.getElementById('skica').textContent = 'nextjs-portal,.pal{display:none!important}' + n.css; document.querySelectorAll('#kontakt .pit').forEach(e => { e.style.visibility = n.sve ? 'visible' : ''; e.style.opacity = n.sve ? '1' : '' })
    if (!n.soba) return; const [l, g, sw] = n.soba, s = sw / (so.d - so.l), pl = document.querySelector('.platno'), d = document.documentElement.style; Object.assign(pl.style, { right: 'auto', bottom: 'auto', left: l - so.l * s + 'px', top: g - so.g * s + 'px', width: innerWidth * s + 'px', height: innerHeight * s + 'px' })
    for (const [q, v] of [['l', l], ['g', g], ['d', l + sw], ['o', g + (so.o - so.g) * s]]) d.setProperty('--so-' + q, v + 'px') }, n, so)
  await p.evaluate(k => { document.querySelector(`#kontakt [data-pitanje="${k}"]`).click() }, k); await st(1200)
  await p.evaluate(k => { document.querySelectorAll('#kontakt input[name=prostor]')[0].click(); document.querySelectorAll('#kontakt input[name=faza]')[1].click(); const e = document.querySelector('#kontakt [name=veza]'), v = k === '2' ? 'ana@example.com' : ''; const f = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set; for (const [q, t] of [[e, v], [document.querySelector('#kontakt [name=ime]'), v && 'Ana']]) { f.call(q, t); q.dispatchEvent(new Event('input', { bubbles: true })) } document.activeElement.blur() }, k)
  await mir(); await p.screenshot({ path: `docs/kontakt/raspored/${r}_${w}_${k}.png` })
}
console.log(w, 'gotovo', [...log].join(' | ')); await b.close()
