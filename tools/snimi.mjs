// node tools/snimi.mjs '<json [{url,w,h,dpr,mobile,out,koraci:[{t,s,js,cekaj}]}]>' : snimci kroz pravi Chrome. t = ms posle dolaska, s = scroll 0..1, cekaj = uslov pre snimka (npr. __k.miran)
import puppeteer from 'puppeteer-core'
const J = JSON.parse(process.argv[2]), base = process.env.BASE ?? 'http://localhost:5340'
const b = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--hide-scrollbars'] })
for (const j of J) {
  const c = await b.createBrowserContext(), p = await c.newPage(), log = []
  p.on('console', m => { if (['error', 'warn'].includes(m.type())) log.push(m.text().slice(0, 900)) }); p.on('pageerror', e => log.push('PAGEERROR ' + e.message.slice(0, 500))); p.on('response', r => { if (r.status() >= 400) log.push(r.status() + ' ' + r.url()) })
  await p.setViewport({ width: j.w ?? 1440, height: j.h ?? 810, deviceScaleFactor: j.dpr ?? 1, isMobile: !!j.mobile, hasTouch: !!j.mobile })
  await p.goto(base + (j.url ?? '/'), { waitUntil: 'domcontentloaded' }); const t0 = Date.now()
  if (j.cekaj) { await p.waitForFunction(j.cekaj, { timeout: 60000 }).catch(() => log.push('NIJE STIGLO ' + j.cekaj)); log.push('cekao ' + (Date.now() - t0) + ' ms') }
  let t1 = Date.now(), i = 0
  for (const k of j.koraci ?? [{ t: 500 }]) {
    if (k.s !== undefined) await p.evaluate(s => scrollTo({ top: s * (document.documentElement.scrollHeight - innerHeight), behavior: 'instant' }), k.s)
    if (k.js) { const r = await p.evaluate(k.js).catch(e => 'JS ' + e.message); if (r !== undefined) log.push(JSON.stringify(r)) }
    if (k.cekaj) await p.waitForFunction(k.cekaj, { timeout: 25000, polling: 100 }).catch(() => log.push('NIJE STIGLO ' + k.cekaj))
    const cek = k.t - (k.s !== undefined ? 0 : Date.now() - t1); if (cek > 0) await new Promise(r => setTimeout(r, cek))
    if (!k.bez) await p.screenshot({ path: `${j.out}_${i++}.png` })
  }
  console.log(j.out, [...new Set(log)].join('\n   ')); await c.close()
}
await b.close()
