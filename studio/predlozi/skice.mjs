// node studio/predlozi/skice.mjs P|K|U [kadrovi] : skice preko stranica sa dev servera 5340 -> docs/predlozi/kadrovi/<grupa><ime>.png
import puppeteer from 'puppeteer-core'
import { mkdirSync } from 'fs'
const [g, sam] = process.argv.slice(2), base = 'http://localhost:5340'; mkdirSync('docs/predlozi/kadrovi', { recursive: true })
const M = g === 'U' ? (await import('./kontakt.mjs')).U : (await import('./projekat.mjs'))[g], L = sam ? sam.split(',') : Object.keys(M)
const b = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--hide-scrollbars'] })
await Promise.all(L.map(async n => { const f = M[n], T = !!f.tel, c = await b.createBrowserContext(), p = await c.newPage(); await p.setViewport({ width: T ? 375 : 1759, height: T ? 812 : 1310, deviceScaleFactor: T ? 2 : 1, isMobile: T, hasTouch: T })
  if (f.slike) { await p.setRequestInterception(true); const { readFileSync } = await import('fs'); p.on('request', r => { const m = r.url().match(/__ulaz\/(.+)$/); m ? r.respond({ body: readFileSync('studio/predlozi/ulaz/' + m[1]), contentType: 'image/png' }) : r.continue() }) }
  await p.goto(base + (f.url ?? '/projekti/spavaca-soba'), { waitUntil: 'networkidle2', timeout: 60000 })
  await p.waitForFunction(() => { const m = document.querySelector('main'); return m && Object.keys(m).some(k => k.startsWith('__reactFiber')) }, { timeout: 20000 }).catch(() => 0); await new Promise(r => setTimeout(r, 500))
  await p.evaluate(async (h, css, koren) => { document.head.insertAdjacentHTML('beforeend', `<style>${css}</style>`); document.querySelector(koren).innerHTML = h; await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode().catch(() => 0))) }, f.html, f.css, f.koren ?? 'main')
  await new Promise(r => setTimeout(r, 900)); await p.screenshot({ path: `docs/predlozi/kadrovi/${g}${n}.png` }); await c.close() }))
await b.close()
