// Pisani naslov kao linije: node tools/pisani.mjs -> src/data/pisani.ts
// Razmake slova meri Chrome (kerning iz fonta), konture vadi fontTools. Font Melodrama se cita sa istog mesta kao na sajtu (Fontshare, ITF FFL), nista se ne cuva
import puppeteer from 'puppeteer-core'
import { readFileSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
const izvor = readFileSync('src/data/tekst.ts', 'utf8'), redovi = [...izvor.matchAll(/naslov: \['(.+?)', '(.+?)'\]/g)].map(m => [m[1], m[2]])
const b = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true }), p = await b.newPage()
const css = await (await fetch('https://api.fontshare.com/v2/css?f[]=melodrama@400&display=swap')).text(), font = Buffer.from(await (await fetch('https:' + css.match(/url\('([^']+\.ttf)'\)/)[1])).arrayBuffer()).toString('base64')
await p.setContent(`<style>@font-face{font-family:W;src:url(data:font/ttf;base64,${font})}div{font:1000px W;white-space:pre;width:max-content;font-variant-ligatures:none}</style>`)
const mere = await p.evaluate(async R => { await document.fonts.load('1000px W'); return R.map(j => j.map(t => { const d = document.createElement('div'); d.textContent = t; document.body.append(d); const l = d.getBoundingClientRect().left, x = [...t].map((c, i) => { const r = document.createRange(); r.setStart(d.firstChild, i); r.setEnd(d.firstChild, i + 1); return [c, Math.round(r.getBoundingClientRect().left - l)] }); d.remove(); return x })) }, redovi)
await b.close()
console.log(execFileSync('python', ['tools/pisani.py'], { input: JSON.stringify({ mere, font }), maxBuffer: 1e8 }).toString())
