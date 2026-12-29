// node studio/predlozi/sobe.mjs <w> <h> [tel] : cista soba iz Kontakta (bez natpisa) u stanjima 0,1,2a,2b,2c,3,5 -> studio/predlozi/ulaz/soba_<w>_<stanje>.png
import puppeteer from 'puppeteer-core'
const [w, h, tel, kor = '0,2a,2b,2c,3'] = process.argv.slice(2), base = 'http://localhost:5340', T = tel === 'tel'
const b = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--hide-scrollbars'] }), p = await b.newPage()
await p.setViewport({ width: +w, height: +h, deviceScaleFactor: 2, isMobile: T, hasTouch: T })
const cek = u => p.waitForFunction(u, { timeout: 90000, polling: 60 }).catch(() => console.log('NIJE STIGLO', u)), sp = ms => new Promise(r => setTimeout(r, ms))
await p.goto(base + '/#kontakt', { waitUntil: 'domcontentloaded' }); await cek("document.documentElement.dataset.uvod==='gotov'"); await cek('document.documentElement.dataset.stanja'); await cek('document.documentElement.dataset.usobi'); await cek("document.documentElement.dataset.sve==='1'")
const klik = s => p.evaluate(s => document.querySelector(s).click(), s)
for (const k of kor.split(',')) { const i = +k[0], f = 'abc'.indexOf(k[1]); await klik(`#kontakt [data-pitanje="${Math.min(4, i)}"]`); await sp(1200); if (f >= 0) await klik(`#kontakt li:nth-child(${f + 1}) input[name=faza]`); await sp(2500); await cek('__k.miran')
  const g = await p.evaluate(() => { const s = getComputedStyle(document.documentElement); return Object.fromEntries(['l', 'g', 'd', 'o', 'm', 'a', 'r', 'y'].map(x => [x, +parseFloat(s.getPropertyValue('--so-' + x)).toFixed(1)])) }); console.log(k, JSON.stringify(g))
  const st = await p.addStyleTag({ content: process.env.OKVIR ? '#kontakt *,main~.akcija{visibility:hidden!important}nextjs-portal{display:none}' : 'header,.vrh,.osnova,.akcija,#kontakt *,main,.dugme{visibility:hidden!important}' }); await sp(300); await p.screenshot({ path: `studio/predlozi/ulaz/${process.env.OKVIR ? 'okvir' : 'soba'}_${w}_${k}.png` }); await st.evaluate(e => e.remove()) }
await b.close()
