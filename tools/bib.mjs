// node tools/bib.mjs <ime> <w> <h> [tel] [put] : biblioteka materijala: miran kadar, prva promena, dodir usred talasa, zadrzan prst, izabrani uzorci -> .snimci/<ime>_*.png
import puppeteer from 'puppeteer-core'
const [ime, w, h, tel, put = '/'] = process.argv.slice(2), base = process.env.BASE ?? 'http://localhost:5340', T = tel === 'tel'
const b = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--hide-scrollbars'] }), p = await b.newPage(), log = new Set()
p.on('console', m => { if (['error', 'warn'].includes(m.type())) log.add(m.text().slice(0, 400)) }); p.on('pageerror', e => log.add('PAGEERROR ' + e.message.slice(0, 300))); p.on('response', r => { if (r.status() >= 400) log.add(r.status() + ' ' + r.url()) })
await p.setViewport({ width: +w, height: +h, deviceScaleFactor: T ? 2 : 1, isMobile: T, hasTouch: T }); await p.goto(base + put + '#materijali', { waitUntil: 'domcontentloaded' })
const cek = (u, t = 40000) => p.waitForFunction(u, { timeout: t, polling: 100 }).catch(() => log.add('NIJE STIGLO ' + u)), sp = ms => new Promise(r => setTimeout(r, ms)), snimi = n => p.screenshot({ path: `.snimci/${ime}_${n}.png` })
const na = x => p.evaluate(x => { void scrollTo({ top: document.getElementById('materijali').offsetTop + innerHeight * x, behavior: 'instant' }) }, x), t0 = Date.now()
await cek("document.documentElement.dataset.uvod==='gotov'"); await na(.62); await cek("document.documentElement.dataset.bib==='sve'"); log.add('biblioteka ' + (Date.now() - t0) + ' ms'); await cek("document.documentElement.dataset.mesto==='biblioteka'&&__k.miran"); await sp(900); await snimi(0)
await na(1.1); await cek("document.querySelector('[data-uz=\"0-2\"]').getAttribute('aria-pressed')==='true'", 4000); await sp(900); await snimi(1); await sp(1800)
const X = +w * (T ? .22 : .165), Y = +h * .41; await p.mouse.move(X, Y); await p.mouse.down(); await sp(90); await p.mouse.up(); await sp(T ? 420 : 850); await snimi(2); await sp(1800)
await p.mouse.move(X * 1.2, Y); await p.mouse.down(); await sp(1500); await snimi(3); await p.mouse.up(); await sp(1900)
for (const u of ['0-1', '1-2', '2-2']) await p.evaluate(u => document.querySelector(`[data-uz="${u}"]`).click(), u); await sp(2600); await snimi(4)
log.add(JSON.stringify(await p.evaluate(() => ({ paleta: localStorage.getItem('hos-paleta'), tekst: document.querySelector('.paleta p').textContent, k: window.__k })))); console.log(ime, [...log].join('\n  ')); await b.close()
