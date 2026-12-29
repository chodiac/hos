// natpisi preko rendera, u pravom okviru sajta; pokretati iz D:/CLAUDE/HOS
import puppeteer from 'puppeteer-core'; import { readFile } from 'node:fs/promises'
const D = 'studio/materijali/', b64 = async f => 'data:image/png;base64,' + (await readFile(D + f)).toString('base64')
const U = { zid: [['orah', 'Orah'], ['malter', 'Krečni malter'], ['hrast', 'Tamni hrast']], kamen: [['travertin', 'Travertin'], ['braon', 'Braon kamen'], ['mermer', 'Tamni mermer']], tek: [['plis', 'Konjak pliš'], ['bukle', 'Krem bukle'], ['lan', 'Maslinasti lan']] }
const ur = {}; for (const g of Object.values(U)) for (const [k] of g) ur[k] = await b64(`u_${k}.png`)
const K = [
  { f: 'A', out: '1-miran-kadar', i: [0, 0, 0], pal: 'A' }, { f: 'AB', out: '2-dodir-zida', i: [2, 0, 0], pal: 'B', prst: [264, 360] }, { f: 'C', out: '3-druga-paleta', i: [1, 2, 2], pal: 'C' }, { f: 'D', out: '4-izbliza', blizu: 1 },
  { f: 'T', out: '5-telefon', tel: 1, i: [0, 0, 0], pal: 'A' }, { f: 'TT', out: '6-telefon-dodir', tel: 1, i: [1, 0, 0], pal: 'E', prst: [86, 338] } ].filter(k => !process.argv[2] || process.argv[2].split(',').includes(k.f))
const b = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--hide-scrollbars'] })
await Promise.all(K.map(async k => {
  const p = await b.newPage(), w = k.tel ? 390 : 1600, h = k.tel ? 844 : 900; await p.setViewport({ width: w, height: h, deviceScaleFactor: k.tel ? 2 : 1 }); await p.goto('http://localhost:5340/?prikaz=klasican', { waitUntil: 'networkidle2' })
  await p.evaluate(({ k, U, ur, poz, pal }) => {
    const mala = s => s[0].toLowerCase() + s.slice(1), ime = k.i && [U.zid[k.i[0]][1], U.kamen[k.i[1]][1], U.tek[k.i[2]][1]].map(mala).join(', ')
    const traka = (g, i, cls) => `<div class="traka ${cls}"><ul>${U[g].map(([n], j) => `<li class="${j === i ? 'sad' : ''}" style="background-image:url(${ur[n]})"></li>`).join('')}</ul><span>${U[g][i][1]}</span></div>`
    document.querySelector('main').innerHTML = `<div class="poz"></div>` + (k.blizu ? `<div class="bl"><h2>Orah</h2><p>Zidna obloga</p></div><p class="pusti">Pustite i soba se vraća</p>` : `<div class="tren"><h2>Kako prepoznati ono što autentično odražava Vas?</h2><p>${k.tel ? 'Dodirnite zid, kamen ili fotelju.' : 'Dodirnite zid, kamen ili fotelju. Zadržite da priđete.'}</p></div>
      ${traka('zid', k.i[0], 'zi')}${k.tel ? '' : traka('kamen', k.i[1], 'ka') + traka('tek', k.i[2], 'te')}<div class="paleta"><img src="${pal}"><p><b>Vaša paleta</b>${ime}</p></div>${k.prst ? `<i class="prst" style="left:${k.prst[0]}px;top:${k.prst[1]}px"></i>` : ''}`)
    const s = document.createElement('style'); s.textContent = `
    body{overflow:hidden}.dugme span{--o:1!important}.poz{position:fixed;inset:0;background:url(${poz}) center/100% 100%}
    .tren,.traka span,.paleta p,.vrh,.osnova p,.pusti,.bl{text-shadow:0 0 2px var(--esp),0 0 4px var(--esp),0 0 8px var(--esp),0 0 14px var(--esp)}
    .tren{position:fixed;left:640px;top:104px;width:452px}.tren h2{font-size:45px;line-height:1.04;text-wrap:balance}.tren p{margin-top:16px;font-size:17px;line-height:1.4}
    .traka{position:fixed}.traka ul{display:grid;gap:12px;width:46px}.traka li{width:46px;height:46px;background-size:cover;border-radius:0 0 11px 0;position:relative;opacity:.94}.traka .sad::after{content:"";position:absolute;inset:-5px;border:2px solid var(--krem2);border-radius:0 0 15px 0;clip-path:polygon(0 0,100% 0,100% 100%,38% 100%,38% 90%,22% 90%,22% 100%,0 100%)}
    .traka span{position:absolute;font-size:16px;line-height:46px;white-space:nowrap}
    .zi{left:1110px;top:300px}.zi span{right:62px;top:${(k.i?.[0] ?? 0) * 58}px}.ka{left:1364px;top:300px}.ka span{left:62px;top:${(k.i?.[1] ?? 0) * 58}px}.te{left:762px;top:560px}.te span{left:62px;top:${(k.i?.[2] ?? 0) * 58}px}
    .paleta{position:fixed;left:44px;top:526px}.paleta img{width:236px;display:block;margin-left:-14px}.paleta p{font-size:16px;line-height:1.35;margin-top:-2px;padding-left:8px;width:330px}.paleta b{display:block;font-weight:400}
    .prst{position:fixed;width:46px;height:46px;margin:-23px;border:2px solid var(--krem);border-radius:50%}.prst::after{content:"";position:absolute;inset:9px;border-radius:50%;background:#F9F4F1b0}
    .bl{position:fixed;left:51px;top:640px}.bl h2{font-size:64px;line-height:1}.bl p,.pusti{font-size:17px;margin-top:6px}.pusti{position:fixed;right:51px;bottom:46px;margin:0}
    ${k.blizu ? '.osnova,.vrh{display:none}' : ''}
    ${k.tel ? `.poz::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,#1E140Dcc 0,#1E140D00 14%),linear-gradient(0deg,#1E140Dfa 0,#1E140Df0 21%,#1E140D00 36%)}.tren{left:20px;top:122px;width:246px}.tren h2{font-size:29px}.tren p{font-size:16px;margin-top:10px}.traka.zi{left:20px;top:658px}.traka ul{display:flex;gap:13px;width:auto}.traka li{width:52px;height:52px}.zi span{top:-44px;left:0;right:auto;font-size:17px}.paleta{left:auto;right:12px;top:628px}.paleta img{width:148px;margin:0}.paleta p{display:none}` : ''}`
    document.head.append(s); const o = document.querySelector('.osnova'); o.querySelectorAll('a').forEach(a => a.removeAttribute('aria-current')); o.querySelectorAll('.soba')[2].style.fill = '#6B4F39'; o.querySelector('.tacka').style.transform = 'translate(36px,28px)'; o.querySelector('p').innerHTML = 'Biblioteka materijala<small>Materijali</small>'; document.querySelector('.vrh button').textContent = 'Klasičan prikaz'
  }, { k, U, ur, poz: await b64(k.f + '.png'), pal: k.pal && await b64(`paleta_${k.pal}.png`) })
  await p.evaluate(() => document.fonts.ready); await new Promise(q => setTimeout(q, 900)); await p.screenshot({ path: `docs/materijali/${k.out}.png` }); console.log(k.out)
})); await b.close()
