// node tools/spust.mjs <ime> <w> <h> [tel] [0,.2,.5,1] [put] [paleta orah,travertin,plis] : snimci spustanja sa stola u sobu -> .snimci/<ime>_u*.png. Bez puta "/" ide srpski; NAZAD=1 snima i povratak
import puppeteer from 'puppeteer-core'
const [ime, w, h, tel, kor = '0,.01,.3,.45,.6,.8,1', put = '/', pal] = process.argv.slice(2), base = process.env.BASE ?? 'http://localhost:5340', T = tel === 'tel', log = new Set()
const b = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--hide-scrollbars'] }), p = await b.newPage()
p.on('console', m => { if (['error', 'warn'].includes(m.type())) log.add(m.text().slice(0, 900)) }); p.on('pageerror', e => log.add('PAGEERROR ' + e.message.slice(0, 400))); p.on('response', r => { if (r.status() >= 400) log.add(r.status() + ' ' + r.url()) })
await p.setViewport({ width: +w, height: +h, deviceScaleFactor: T ? 2 : 1, isMobile: T, hasTouch: T }); if (pal) await p.evaluateOnNewDocument(x => localStorage.setItem('hos-paleta', x), pal)
const cek = (u, t = 60000) => p.waitForFunction(u, { timeout: t, polling: 60 }).catch(() => log.add('NIJE STIGLO ' + u)), sp = ms => new Promise(r => setTimeout(r, ms)), t0 = Date.now()
await p.goto(base + put + '#proces', { waitUntil: 'domcontentloaded' }); await cek("document.documentElement.dataset.uvod==='gotov'"); await cek("document.documentElement.dataset.soba"); log.add('soba spremna ' + (Date.now() - t0) + ' ms')
const na = u => p.evaluate(u => { const e = document.getElementById('kontakt'), H = innerHeight; void scrollTo({ top: e.offsetTop - H + .06 * H + 1.5 * H * u + (u >= 1 ? .2 * H : 0), behavior: 'instant' }) }, u)
const niz = kor.split(',').map(Number); if (process.env.NAZAD) niz.push(...niz.slice(0, -1).reverse()); let i = 0
for (const u of niz) { await na(u); await sp(500); await cek('__k.miran', 25000); await sp(700); await p.screenshot({ path: `.snimci/${ime}_u${String(u).replace('.', '')}${i++ >= kor.split(',').length ? 'n' : ''}.png` }) }
log.add(JSON.stringify(await p.evaluate(() => ({ ...window.__k, mesto: document.documentElement.dataset.mesto })))); console.log(ime, [...log].join('\n  ')); await b.close()
