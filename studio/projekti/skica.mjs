// natpisi preko pozadina, u pravom okviru sajta
import puppeteer from 'puppeteer-core'; import { readFile } from 'node:fs/promises'
const b = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--hide-scrollbars'] })
const P = ['Alter Ego Barber Studio', 'Boys’ Room', 'Porodični stan', 'Stan', 'Spavaća soba']
const K = [
  { f: 'k_alter', out: '1-miran-kadar', w: 1600, h: 900, i: 0, r: [354, 152, 937, 552], o: 'Realizovana berbernica, Kragujevac', prel: 0 },
  { f: 'k_boys', out: '2-prelaz-iz-crteza', w: 1600, h: 900, i: 1, r: [354, 152, 937, 552], o: 'Soba za dva dečaka, 16 m², Kragujevac', prel: 1 },
  { f: 'k_tel', out: '3-telefon', w: 390, h: 844, dpr: 1.5, i: 0, r: [0, 0, 0, 0], o: 'Realizovana berbernica, Kragujevac', tel: 1 } ]
const R = JSON.parse(await readFile('studio/projekti/pravougaonici.json', 'utf8'))
for (const k of K) {
  const p = await b.newPage(); await p.setViewport({ width: k.w, height: k.h, deviceScaleFactor: k.dpr ?? 1 }); await p.goto('http://localhost:5340/?prikaz=klasican', { waitUntil: 'networkidle2' })
  const slika = 'data:image/png;base64,' + (await readFile(`studio/projekti/${k.f}.png`)).toString('base64'), r = R[k.f].map(v => v / (k.dpr ?? 1))
  await p.evaluate(({ k, P, slika, r }) => {
    document.querySelector('main').innerHTML = `<div class="poz"></div><div class="tren"><h2>${P[k.i]}</h2><p>${k.o}</p><a class="udji">Uđite u projekat</a><ol>${P.map((n, i) => `<li class="${i === k.i ? 'sad' : ''}">${n}</li>`).join('')}</ol></div><small class="priv">Privremena slika, nije fotografija projekta</small>`
    const s = document.createElement('style'); s.textContent = `
    body{overflow:hidden}.dugme span{--o:1!important}.poz{position:fixed;inset:0;background:url(${slika}) center/100% 100%}
    .tren{position:fixed;left:${r[2] + 26}px;top:${r[1] - 5}px;width:${k.w * .193}px;height:${r[3] - r[1] + 12}px;display:flex;flex-direction:column}
    .tren h2{font-size:42px;line-height:1.0;text-wrap:balance}.tren p{margin-top:12px;font-size:17px;line-height:1.4;color:var(--krem);text-wrap:balance}
    .udji{align-self:flex-start;margin-top:12px;padding:6px 0 7px;font-size:17px;border-bottom:1.5px solid var(--krem2)}
    .tren ol{list-style:none;padding:0;margin-top:auto;font-size:15.5px;line-height:1;color:var(--krem2)}.tren li{padding:6px 0;position:relative}.tren .sad{color:var(--krem);padding-left:30px}.tren .sad::before{content:"";position:absolute;left:0;top:50%;width:21px;height:1.5px;background:var(--krem2)}
    .priv{position:fixed;left:${r[0] + 10}px;top:${r[3] - 34}px;background:var(--esp);color:var(--krem);font-size:13.5px;line-height:1;padding:6px 9px}
    ${k.tel ? `.poz::after{content:"";position:absolute;inset:0;background:linear-gradient(0deg,#1E140Df5 0,#1E140Deb 40%,#1E140Dc0 53%,#1E140D00 60%)}.tren{left:20px;top:${r[3] + 22}px;width:350px;height:auto}.tren h2{font-size:38px}.tren ol{margin-top:34px;display:flex;gap:9px}.tren li{font-size:0;padding:0;width:26px;height:2px;background:#E0CDC366}.tren .sad{padding:0;width:52px;background:var(--krem)}.tren .sad::before{display:none}.priv{font-size:12.5px;left:${r[0] + 7}px;top:${r[3] - 31}px}` : ''}`
    document.head.append(s); const o = document.querySelector('.osnova'); o.querySelectorAll('a').forEach((a, i) => i === 1 ? a.setAttribute('aria-current', 'location') : a.removeAttribute('aria-current')); o.querySelector('.tacka').style.transform = 'translate(71px,71px)'; o.querySelector('p').innerHTML = 'Dnevni boravak<small>Projekti</small>'
    document.querySelector('.vrh button').textContent = 'Klasičan prikaz'
  }, { k, P, slika, r })
  await p.evaluate(() => document.fonts.ready); await new Promise(q => setTimeout(q, 1200)); await p.screenshot({ path: `docs/projekti/${k.out}.png` }); await p.close(); console.log(k.out)
}
await b.close()
