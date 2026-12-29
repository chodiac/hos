// fps kroz ceo prolazak, tezina, LCP, CLS. node tools/mera.mjs '<json [{w,h,dpr,mobile,cpu}]>'
import puppeteer from 'puppeteer-core'
const base = process.env.BASE ?? 'http://localhost:5342'
for (const j of JSON.parse(process.argv[2])) {
  const b = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: false, args: ['--use-angle=d3d11', '--ignore-gpu-blocklist', '--window-position=0,0', `--window-size=${j.w + 16},${j.h + 140}`] })
  const p = (await b.pages())[0]; await p.setViewport({ width: j.w, height: j.h, deviceScaleFactor: j.dpr ?? 1, isMobile: !!j.mobile, hasTouch: !!j.mobile })
  const cdp = await p.createCDPSession(); await cdp.send('Network.enable'); if (j.cpu) await cdp.send('Emulation.setCPUThrottlingRate', { rate: j.cpu })
  let bajt = 0, prvo = 0; const f = []; cdp.on('Network.loadingFinished', e => { bajt += e.encodedDataLength })
  await p.evaluateOnNewDocument(() => { window.__m = { lcp: 0, el: '', cls: 0 }; new PerformanceObserver(l => l.getEntries().forEach(e => { __m.lcp = e.startTime; __m.el = e.element?.tagName + ' ' + (e.url || '') })).observe({ type: 'largest-contentful-paint', buffered: true }); new PerformanceObserver(l => l.getEntries().forEach(e => { if (!e.hadRecentInput) __m.cls += e.value })).observe({ type: 'layout-shift', buffered: true }) })
  await p.goto(base + '/', { waitUntil: 'domcontentloaded' }); const g = await p.evaluate(() => { const c = document.createElement('canvas').getContext('webgl2'), x = c.getExtension('WEBGL_debug_renderer_info'); return c.getParameter(x.UNMASKED_RENDERER_WEBGL) })
  await p.waitForFunction('document.documentElement.dataset.uvod!=="ucitava"', { timeout: 60000 }); prvo = bajt; const ulaz = await p.evaluate(() => performance.now())
  const fps = (ms, skrol) => p.evaluate((ms, skrol) => new Promise(r => { const t0 = performance.now(), d = []; let q = t0; const H = document.documentElement.scrollHeight - innerHeight; const k = t => { d.push(t - q); q = t; const u = (t - t0) / ms; if (skrol) scrollTo({ top: H * Math.min(1, u), behavior: 'instant' }); u < 1 ? requestAnimationFrame(k) : (d.shift(), d.sort((a, b) => a - b), r({ fps: +(1000 * d.length / d.reduce((a, b) => a + b)).toFixed(1), p95ms: +d[Math.floor(d.length * .95)].toFixed(1) })) }; requestAnimationFrame(k) }), ms, skrol)
  const uvod = await fps(3500, false); await p.waitForFunction('document.documentElement.dataset.uvod==="gotov"', { timeout: 30000 }); await new Promise(r => setTimeout(r, 1200))
  const hod = await fps(7000, true), hod2 = await fps(7000, true)
  console.log(JSON.stringify({ ...j, gpu: g.slice(0, 60), 'uvod pocinje ms': Math.round(ulaz), 'do uvoda MB': +(prvo / 1048576).toFixed(2), 'ukupno MB': +(bajt / 1048576).toFixed(2), uvod, hod, hod2, k: await p.evaluate('window.__k'), m: await p.evaluate('window.__m') })); await b.close()
}
