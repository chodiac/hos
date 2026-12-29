// node tools/proces.mjs <ime> <w> <h> [tel] [koraci npr. 0.3,1,1.5,5 | prelaz] [put] [paleta orah,travertin,plis] : snimci radnog stola -> .snimci/<ime>_*.png
import puppeteer from 'puppeteer-core'
const [ime, w, h, tel, kor = '1,2,3,4,5', put = '/', pal] = process.argv.slice(2), base = process.env.BASE ?? 'http://localhost:5340', T = tel === 'tel', log = new Set()
const b = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--hide-scrollbars'] }), p = await b.newPage()
p.on('console', m => { if (['error', 'warn'].includes(m.type())) log.add(m.text().slice(0, 900)) }); p.on('pageerror', e => log.add('PAGEERROR ' + e.message.slice(0, 400))); p.on('response', r => { if (r.status() >= 400) log.add(r.status() + ' ' + r.url()) })
await p.setViewport({ width: +w, height: +h, deviceScaleFactor: T ? 2 : 1, isMobile: T, hasTouch: T }); if (pal) await p.evaluateOnNewDocument(x => localStorage.setItem('hos-paleta', x), pal)
const cek = (u, t = 45000) => p.waitForFunction(u, { timeout: t, polling: 60 }).catch(() => log.add('NIJE STIGLO ' + u)), sp = ms => new Promise(r => setTimeout(r, ms)), t0 = Date.now()
await p.goto(base + put + '#proces', { waitUntil: 'domcontentloaded' }); await cek("document.documentElement.dataset.uvod==='gotov'"); await cek("document.documentElement.dataset.sto"); log.add('sto spreman ' + (Date.now() - t0) + ' ms')
const na = y => p.evaluate(y => { const e = document.getElementById('proces'), H = innerHeight, S0 = e.offsetTop + .15 * H, KO = (e.offsetHeight - 1.15 * H) / 5, i = Math.floor(y); void scrollTo({ top: y < 0 ? S0 + H * y : S0 + (y >= 5 ? 4.9 : i + (y % 1 ? (y - i) * .66 : 0)) * KO, behavior: 'instant' }) }, y)
// prelaz: skrol od biblioteke ka stolu, pa isecci usput
if (kor === 'prelaz') { for (const y of [-1.2, -.95, -.8, -.68, -.5, -.3, -.1]) { await na(y); await sp(500); await cek('__k.miran', 12000); await sp(250); await p.screenshot({ path: `.snimci/${ime}_p${-y}.png` }) } }
else for (const y of kor.split(',').map(Number)) { await na(Number.isInteger(y) ? y - .001 : y); await sp(500); await cek('__k.miran', 20000); await sp(900); await p.screenshot({ path: `.snimci/${ime}_${y}.png` }) }
log.add(JSON.stringify(await p.evaluate(() => window.__k))); console.log(ime, [...log].join('\n  ')); await b.close()
