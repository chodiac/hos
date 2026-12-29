'use client'
import dynamic from 'next/dynamic'
import { usePathname, useRouter } from 'next/navigation'
import { useCallback, useEffect, useRef, useState } from 'react'
import gsap from 'gsap'
import Lenis from 'lenis'
import { okvirBiblioteke, okvirPlatna, okvirSobe, okvirStola, rasporedUpita } from '@/lib/kadar'
import { izPutanje, PROJEKTI } from '@/lib/projekti'
import { H_PUT, STUB_PUT } from '@/lib/linija'
import { skoci, skok as prelaz, type Treba } from '@/lib/skok'
import { upit } from '@/lib/upit'
import { veza } from '@/lib/veza'
import { D_STUB, O, Sl } from './Logo'
import { Vrh } from './Vrh'
import type { tekst } from '@/data/tekst'

const Scena = dynamic(() => import('./Scena'), { ssr: false })
type T = (typeof tekst)['sr' | 'en']
const K = 'hos-prikaz', DUZ = 745
/** sekcije redom kojim kamera prolazi kroz kucu, i sta mora da bude ucitano da bi se u njih skocilo */
const SEKCIJE = ['#ulaz', '#projekti', '#materijali', '#proces', '#kontakt'], TREBA: Treba[] = ['kuca', 'platno', 'biblioteka', 'sto', 'soba']

/** Loader, Potpis 1 i veza scrolla sa kamerom. Sadrzaj strane stize kao obican HTML, ovo ga samo ozivi. */
export default function Kuca({ t }: { t: T }) {
  const [rez, setRez] = useState<'cekaj' | '3d' | 'klasican'>('cekaj'), [soba, setSoba] = useState(0), [stanje, setStanje] = useState<'ucitava' | 'uvod' | 'gotovo'>('ucitava')
  const lin = useRef<SVGPathElement>(null), svg = useRef<SVGSVGElement>(null), okvir = useRef<HTMLDivElement>(null), proc = useRef<HTMLSpanElement>(null), tl = useRef<gsap.core.Timeline | null>(null), nap = useRef({ v: 0, cilj: 0 }), istekao = useRef(false), krenuo = useRef(false), stigla = useRef(false)
  const ruter = useRouter(), put = usePathname(), idiNa = useRef<(i: number, odmah?: boolean) => void>(() => {}), ulazi = useRef(false), izProjekta = useRef(false)

  useEffect(() => { setRez(document.documentElement.dataset.prikaz === '3d' ? '3d' : 'klasican'); return () => { tl.current?.kill() } }, [])

  const otkrij = useCallback(() => { document.documentElement.dataset.uvod = 'gotov'; veza.uvod = false; setStanje('gotovo'); veza.budi() }, [])
  const kraj = useCallback(() => { const x = tl.current; if (x && x.progress() < 1) x.progress(1) }, [])

  // linija prati stvaran napredak
  useEffect(() => { if (rez !== '3d') return
    let id = 0; const n = nap.current; const f = () => { n.v += (n.cilj - n.v) * .12; if (lin.current) lin.current.style.strokeDashoffset = String(DUZ * (1 - n.v)); id = requestAnimationFrame(f) }; id = requestAnimationFrame(f)
    const cas = setTimeout(() => { if (krenuo.current) return; istekao.current = true; document.documentElement.dataset.uvod = 'slika'; setStanje('gotovo') }, 6000 - Math.min(5000, performance.now()))
    return () => { cancelAnimationFrame(id); clearTimeout(cas) } }, [rez])

  const napredak = useCallback((p: number) => { nap.current.cilj = p; if (proc.current && (p === 1 || Math.round(p * 100) % 25 === 0)) proc.current.textContent = `${Math.round(p * 100)}%` }, [])
  const spremno = useCallback(() => {
    if (krenuo.current) return; krenuo.current = true; stigla.current = true; const de = document.documentElement
    if (istekao.current || scrollY > 40) { // posetilac je vec unutra: scena tiho zameni sliku
      Object.assign(veza, { lin: 30, talas: 30, led: 1, linija: 0, pretop: 1, uvod: false }); de.dataset.uvod = 'gotov'; setStanje('gotovo'); veza.budi(); return }
    let bio = false; try { bio = sessionStorage.getItem('hos-uvod') === '1'; sessionStorage.setItem('hos-uvod', '1') } catch {}
    const r = svg.current!.getBoundingClientRect(); veza.h = { x: r.left, y: r.top, k: r.width / 936 }; veza.uvod = true; setStanje('uvod')
    const x = gsap.timeline({ onUpdate: () => veza.budi(), onComplete: otkrij }); tl.current = x; (window as unknown as { __uvod: unknown }).__uvod = x
    x.to(nap.current, { v: 1, duration: .35, ease: 'power2.out' })
      .to('.uc-ostalo', { opacity: 0, duration: .55, stagger: .07, ease: 'power2.in' }, .35)
      .set(veza, { linija: 1 }, .9).set(okvir.current, { autoAlpha: 0 }, .95).call(() => { de.dataset.uvod = 'crta' }, [], .95)
      .to(veza, { pretop: 1, duration: 1.25, ease: 'expo.inOut' }, .95)
      .to(veza, { lin: 15, duration: 1.9, ease: 'power2.in' }, 1.95)
      .to(veza, { talas: 15, duration: 2, ease: 'power2.in' }, 2.85)
      .to(veza, { linija: 0, duration: .35 }, 2.95)
      .to(veza, { led: 1, duration: 1, ease: 'none' }, 4.35)
      .call(() => { de.dataset.uvod = 'naslov' }, [], 4.25)
    // naslov: pomocne linije, pa slova linijom dok se crta soba; kad talas stigne do zida srafura i popuna idu sleva nadesno, a pomocne linije ostaju
    const sl = gsap.utils.toArray<SVGPathElement>('.pis .sl'), vo = '.pis .vodja', R = sl.map(e => +e.dataset.r!), r0 = Math.min(...R), r1 = Math.max(...R)
    x.set(sl, { fillOpacity: 0, strokeDashoffset: (i: number) => +sl[i].dataset.l! }, 0).set(vo, { strokeDashoffset: 1 }, 0).set('.pis .kraj', { attr: { 'stop-opacity': 1 } }, 0)
      .to(vo, { strokeDashoffset: 0, duration: .9, stagger: .06, ease: 'power2.inOut' }, 1)
      .to(sl, { strokeDashoffset: 0, duration: .62, stagger: { amount: 1.6 }, ease: 'power1.inOut' }, 1.45)
      .to('.pis .kraj', { attr: { 'stop-opacity': 0 }, duration: .6, ease: 'power1.in' }, 4.25)
    sl.forEach((e, i) => x.to(e, { fillOpacity: 1, duration: .5, ease: 'power1.out' }, 3.7 + .75 * (R[i] - r0) / (r1 - r0)))
    if (bio) x.timeScale(3.2)
  }, [otkrij])

  // scroll -> kamera, pa pred platnom scroll -> projekat
  useEffect(() => { if (rez !== '3d') return
    const d = document.documentElement, sek = document.getElementById('projekti')!, mat = document.getElementById('materijali')!, art = [...sek.querySelectorAll('article')], dug = [...sek.querySelectorAll<HTMLElement>('[data-skok]')], n = art.length, pro = document.getElementById('proces')!, kor = [...pro.querySelectorAll('article')], kd = [...pro.querySelectorAll<HTMLElement>('[data-korak]')]
    const len = new Lenis({ lerp: .11 }); let id = 0, posl = -1, akt = 0, skok = -1; const raf = (m: number) => { len.raf(m); id = requestAnimationFrame(raf) }; id = requestAnimationFrame(raf)
    // put do platna = sve do pocetka sekcije; ostatak sekcije je podeljen na jednake korake, po jedan za projekat
    let W = 1, korak = 1, M0 = 1, H = 1, S0 = 1, KO = 1, aktK = 0, U0 = 1, KU = 1, bezSobe = 0, povratak = 0; const kon = document.getElementById('kontakt')!, pit = [...kon.querySelectorAll<HTMLElement>('.pit')], pd = [...kon.querySelectorAll<HTMLElement>('[data-pitanje]')]; const ULAZ = PROJEKTI.length // M0 = kraj projekata: platno postaje ulaz u biblioteku
    const meri = () => { W = Math.max(1, sek.offsetTop); korak = Math.max(1, (sek.offsetHeight - innerHeight) / n); H = innerHeight; upit.ceo = !!rasporedUpita(innerWidth, H); if (upit.ceo) d.dataset.upit = 'ceo'; else delete d.dataset.upit; M0 = mat.offsetTop - H; S0 = pro.offsetTop + .15 * H; KO = Math.max(1, (pro.offsetHeight - 1.15 * H) / kor.length); const dole = veza.koCilj === 1; U0 = kon.offsetHeight ? kon.offsetTop - H : 1e9; KU = Math.max(1, (kon.offsetHeight - 1.6 * H) / pit.length); if (dole) len.resize(), len.scrollTo(yPit(upit.korak), { immediate: true, force: true }) // soba ostaje soba i kad se prozor promeni
      const pl = document.querySelector('.platno'); if (pl) { const o = okvirPlatna(pl.clientWidth, pl.clientHeight); for (const k of ['l', 'g', 'd', 'o', 'n'] as const) d.style.setProperty(`--pl-${k}`, o[k].toFixed(1) + 'px'); const b = okvirBiblioteke(pl.clientWidth, pl.clientHeight); for (const k in b) d.style.setProperty('--' + k, b[k].toFixed(1) + 'px'); const c = okvirStola(pl.clientWidth, pl.clientHeight); for (const k of ['pr-l', 'pr-o'] as const) d.style.setProperty('--' + k, c[k].toFixed(1) + 'px'); const e = okvirSobe(pl.clientWidth, pl.clientHeight); for (const k in e) d.style.setProperty('--' + k, e[k as keyof typeof e].toFixed(1) + 'px') } s() }
    // posle spustanja: kad su sva pitanja na ekranu (upit.ceo) skrol ih ne menja; inace svako ima svoj deo skrola
    const yPit = (i: number) => U0 + 1.6 * H + ((upit.ceo ? 1 : i) + .5) * KU, pise = () => { const a = document.activeElement; return a instanceof HTMLInputElement && a.type === 'text' && kon.contains(a) && matchMedia('(pointer: coarse)').matches }
    const pitanje = (i: number) => { if (i === upit.korak) return; upit.korak = i; pit.forEach((e, q) => e.classList.toggle('sad', q === i)); pd.forEach((e, q) => q === i ? e.setAttribute('aria-current', 'true') : e.removeAttribute('aria-current')); d.dataset.pitanje = String(i) }
    const prikazi = (i: number) => { if (i === akt) return; akt = i; art.forEach((e, k) => e.classList.toggle('sad', k === i)); dug.forEach((e, k) => k === i ? e.setAttribute('aria-current', 'true') : e.removeAttribute('aria-current')) }
    const s = () => { const p = Math.min(1, Math.max(0, scrollY / W)); veza.cilj = p; const c = Math.min(1, Math.max(0, (scrollY - M0 - .12 * H) / (1.3 * H))); veza.bibCilj = c; const od = Math.min(1, Math.max(0, (scrollY - S0 + 1.1 * H) / (1.05 * H))); veza.stoCilj = od
      // svaki korak se dovrsi u prve dve trecine svog dela, ostatak miruje
      const x = Math.min(kor.length - .001, Math.max(0, (scrollY - S0) / KO)), ki = Math.floor(x); veza.kCilj = scrollY < S0 ? 0 : ki + Math.min(1, (x - ki) / .66)
      if (ki !== aktK) { aktK = ki; kor.forEach((e, q) => e.classList.toggle('sad', q === ki)); kd.forEach((e, q) => q === ki ? e.setAttribute('aria-current', 'true') : e.removeAttribute('aria-current')) }
      // kamera se sa stola spusti u sobu; ostatak sekcije miruje
      const ko = Math.min(1, Math.max(0, (scrollY - U0 - .06 * H) / (1.5 * H))); veza.koCilj = ko; if (upit.ceo) { if (ko < 1) pitanje(0) } else if (!pise()) pitanje(Math.min(pit.length - 1, Math.max(0, Math.floor((scrollY - U0 - 1.6 * H) / KU)))) // dok se na telefonu kuca, tastatura pomera stranu
      const b = ko > .6 ? 5 : od > .5 ? 3 : c > .55 ? 2 : p > .5 ? 1 : 0; if (b !== posl) { posl = b; setSoba(b) }
      const i = skok >= 0 ? skok : Math.min(n - 1, Math.max(0, Math.floor((scrollY - W) / korak + .001))); if (scrollY > M0 + .03 * H && skok < 0) { veza.pr = ULAZ; prikazi(n - 1) } else if (p > .9) { veza.pr = i; prikazi(i) } else { veza.pr = -1; if (skok < 0) prikazi(0) }
      d.style.setProperty('--p', Math.min(1, p * 1.25).toFixed(4)); if (ko <= .9) { clearTimeout(bezSobe); bezSobe = 0; if (d.dataset.usobi === '2') delete d.dataset.usobi } else if (!bezSobe) bezSobe = window.setTimeout(() => { d.dataset.usobi ??= '2' }, 9000) // soba nije stigla: pitanja se ipak vide
      d.dataset.mesto = ko > .9 ? 'kontakt' : ko > .03 ? 'spust' : od > .8 ? 'proces' : od > .04 ? 'izlaz' : c > .93 ? 'biblioteka' : scrollY > M0 + .03 * H ? 'prolaz' : p > .95 ? 'dnevni' : p > .1 ? 'put' : 'ulaz'; if (p > .01) kraj(); veza.budi() }
    const y = (i: number) => W + (i + .4) * korak, stani = () => { skok = -1 }
    const uBib = (odmah?: boolean) => { stani(); len.scrollTo(M0 + 1.62 * H, odmah ? { immediate: true, force: true } : { duration: scrollY < W * .9 ? 4.2 : 2.6 }); if (odmah) s() }
    const uSto = (i = 0, odmah?: boolean) => { stani(); len.scrollTo(S0 + (i + .82) * KO, odmah ? { immediate: true, force: true } : { duration: scrollY < S0 - H ? 3.4 : 1.2 }); if (odmah) s() }
    const uKon = (odmah?: boolean) => { stani(); len.scrollTo(yPit(povratak), odmah ? { immediate: true, force: true } : { duration: scrollY < S0 ? 4.2 : 3 }); povratak = 0; if (odmah) s() }
    const naPitanje = (i: number, f?: () => void) => { stani(); if (upit.ceo && veza.koCilj === 1) { pitanje(i); veza.budi(); f?.(); return } (document.activeElement as HTMLElement | null)?.matches?.('#kontakt input') && (document.activeElement as HTMLElement).blur(); len.scrollTo(yPit(i), { duration: .9, onComplete: () => { s(); f?.() } }) }
    const uPitanju = (e: Event) => { const i = pit.findIndex(q => q.contains(e.target as Node)); if (upit.ceo && veza.koCilj === 1 && i >= 0) { pitanje(i); veza.budi() } }; kon.addEventListener('focusin', uPitanju); kon.addEventListener('click', uPitanju) // pitanje koje se popunjava
    const izUpita = (e: Event) => { const { i, f } = (e as CustomEvent<{ i: number; f?: () => void }>).detail; naPitanje(i, f) }, posleUnosa = () => setTimeout(() => { if (veza.koCilj === 1 && !pise() && matchMedia('(pointer: coarse)').matches && (upit.ceo ? Math.abs(scrollY - yPit(0)) > 2 : Math.floor((scrollY - U0 - 1.6 * H) / KU) !== upit.korak)) len.scrollTo(yPit(upit.korak), { immediate: true, force: true }) }, 0); addEventListener('hos-pitanje', izUpita); kon.addEventListener('focusout', posleUnosa)
    idiNa.current = (i, odmah) => { skok = i; if (odmah) { len.scrollTo(y(i), { immediate: true, force: true }); s(); skok = -1 } else len.scrollTo(y(i), { duration: scrollY < W * .9 ? 2.8 : 1.1, onComplete: () => { stani(); s() } }) }
    const m = (e: PointerEvent) => { if (e.pointerType !== 'mouse') return; veza.mx = e.clientX / innerWidth * 2 - 1; veza.my = 1 - e.clientY / innerHeight * 2; if (!veza.uvod) veza.budi() }
    const k = (e: KeyboardEvent) => { skok = -1; if (['Escape', 'Enter', ' ', 'ArrowDown', 'PageDown', 'Tab'].includes(e.key)) kraj() }
    addEventListener('scroll', s, { passive: true }); addEventListener('resize', meri); addEventListener('pointermove', m, { passive: true }); addEventListener('keydown', k); addEventListener('wheel', stani, { passive: true }); addEventListener('touchstart', stani, { passive: true })
    const odmahU = (i: number) => { if (i === 1) idiNa.current(0, true); else if (i === 2) uBib(true); else if (i === 3) uSto(0, true); else if (i === 4) uKon(true); else { stani(); len.scrollTo(0, { immediate: true, force: true }); s() } }
    // susedna sekcija: kamera prodje tamo; preko sekcije: odrediste se nacrta pa postane prostor (skok.ts, prelaz.ts)
    const nemoj = (e: TouchEvent) => e.preventDefault(), slobodno = () => { delete d.dataset.preskok; delete d.dataset.ceka; len.start(); removeEventListener('touchmove', nemoj) }
    const preskoci = (i: number, prazno = false) => { d.dataset.preskok = '1'; len.stop(); addEventListener('touchmove', nemoj, { passive: false }); skoci({ treba: TREBA[i], prazno, primeni: () => { len.start(); odmahU(i); len.stop() }, natpisi: () => { if (!prelaz.sledeci) delete d.dataset.preskok }, kraj: slobodno }); veza.budi() }
    const idi = (i: number) => { const sad = Math.max(0, SEKCIJE.indexOf(['#ulaz', '#projekti', '#materijali', '#proces', '', '#kontakt'][posl])), uProjektu = !!d.dataset.prozor
      if (d.dataset.uvod !== 'gotov') { odmahU(i); return }
      if (uProjektu && i === 1) { ruter.push(t.put + '#projekti', { scroll: false }); return } // kamera izadje iz platna
      if (uProjektu) { if (izProjekta.current) return; izProjekta.current = true; gsap.killTweensOf(veza, 'ulaz'); d.dataset.odlazi = '1'; preskoci(i); setTimeout(() => ruter.push(t.put + SEKCIJE[i], { scroll: false }), 480); return }
      if (prelaz.sad || Math.abs(i - sad) > 1) { preskoci(i); return }
      if (i === 0) { stani(); len.scrollTo(0, { duration: 2.6 }) } else if (i === 1) idiNa.current(0); else if (i === 2) uBib(); else if (i === 3) uSto(); else uKon() }
    meri(); const i0 = izPutanje(location.pathname), h0 = SEKCIJE.indexOf(location.hash); if (i0 >= 0) idiNa.current(i0, true); else if (h0 > 0) { odmahU(h0); preskoci(h0, true) }
    const vel = new ResizeObserver(() => { if ((U0 < 1e9) !== kon.offsetHeight > 0) meri() }); vel.observe(kon)
    const klik = (e: MouseEvent) => { const c = e.target as HTMLElement, b = c.closest<HTMLElement>('[data-skok]'); if (b) { idiNa.current(+b.dataset.skok!); return }
      const kb = c.closest<HTMLElement>('[data-korak]'); if (kb) { uSto(+kb.dataset.korak!); return }
      const pb = c.closest<HTMLElement>('[data-pitanje]'); if (pb && pb !== d) { naPitanje(+pb.dataset.pitanje!); return }
      const a = c.closest<HTMLAnchorElement>('a'); if (!a || e.ctrlKey || e.metaKey || e.shiftKey || e.button) return
      const cilj = a.getAttribute('href') ?? '', sidro = cilj === t.kontakt && a.closest('.glavna,.osnova,.akcija') && d.dataset.uvod !== 'slika' ? '#kontakt' : cilj.startsWith('#') ? cilj : '' // <a> u SVG-u nema hash
      if (sidro === '#ulaz' || sidro === '#projekti' || sidro === '#materijali' || sidro === '#proces' || sidro === '#kontakt') { if (a.closest('.projekat')) return; e.preventDefault(); kraj(); if (sidro === '#materijali') povratak = a.closest('.pit') ? 3 : 0 /* iz upita po paletu, pa nazad na isto pitanje */; const izP = !!d.dataset.prozor; idi(SEKCIJE.indexOf(sidro)); if (!izP) history.replaceState(history.state, '', sidro) }
      // ulazak u projekat: kamera udje u platno, pa se preko iste slike otvori strana
      else if (a.classList.contains('udji')) { e.preventDefault(); if (ulazi.current) return; ulazi.current = true; const href = a.getAttribute('href')!; d.dataset.ulazi = '1'
        const im = new Image(), izv = a.closest('article')!.querySelector('source')!; im.sizes = 'max(100vw, 146vh)'; im.srcset = izv.srcset; const spremna = Promise.race([im.decode().catch(() => {}), new Promise(r => setTimeout(r, 2500))])
        gsap.to(veza, { ulaz: 1, duration: 1.35, ease: 'power2.inOut', onUpdate: () => veza.budi(), onComplete: () => { void spremna.then(() => ruter.push(href, { scroll: false })) } }) } }
    document.addEventListener('click', klik)
    const pre = setTimeout(() => sek.querySelectorAll<HTMLAnchorElement>('a.udji').forEach(a => ruter.prefetch(a.getAttribute('href')!)), 6000)
    return () => { slobodno(); prelaz.sad = prelaz.sledeci = null; clearTimeout(pre); clearTimeout(bezSobe); vel.disconnect(); cancelAnimationFrame(id); len.destroy(); removeEventListener('scroll', s); removeEventListener('resize', meri); removeEventListener('pointermove', m); removeEventListener('keydown', k); removeEventListener('wheel', stani); removeEventListener('touchstart', stani); document.removeEventListener('click', klik); removeEventListener('hos-pitanje', izUpita); kon.removeEventListener('focusin', uPitanju); kon.removeEventListener('click', uPitanju); delete d.dataset.upit; kon.removeEventListener('focusout', posleUnosa) } }, [rez, kraj, ruter, t.kontakt])

  // klasican prikaz: navigacija stoji i dok se skroluje, pa oznacava sekciju koja je na ekranu
  useEffect(() => { if (rez !== 'klasican') return
    const e = ['ulaz', 'projekti', 'materijali', 'proces'].map(x => document.getElementById(x)!), s = () => { let b = 0; e.forEach((x, i) => { if (x.getBoundingClientRect().top < innerHeight * .45) b = i }); setSoba(b) }
    s(); addEventListener('scroll', s, { passive: true }); return () => removeEventListener('scroll', s) }, [rez])

  // otvoren projekat: platno ispod pokazuje isti projekat; pri povratku kamera izadje iz platna
  useEffect(() => { if (rez !== '3d') return
    const i = izPutanje(put), d = document.documentElement
    if (izProjekta.current) { izProjekta.current = false; ulazi.current = false; delete d.dataset.ulazi; delete d.dataset.odlazi; return } // iz projekta pravo u drugu sekciju
    if (i >= 0) { gsap.killTweensOf(veza, 'ulaz'); veza.ulaz = 1; idiNa.current(i, true); veza.budi() }
    else if (veza.ulaz > 0) { ulazi.current = false; gsap.to(veza, { ulaz: 0, duration: 1.25, ease: 'power2.inOut', onUpdate: () => veza.budi(), onComplete: () => { delete d.dataset.ulazi; document.querySelector<HTMLElement>('.radovi .sad .udji')?.focus({ preventScroll: true }) } }) } }, [put, rez])

  const promeni = () => { const n = rez === '3d' ? 'klasican' : '3d'; try { localStorage.setItem(K, n) } catch {} location.reload() }
  return <>
    {rez === '3d' ? <div className="platno"><Scena napredak={napredak} spremno={spremno} /></div> : null}
    <div className="ucitavac" ref={okvir}>
      <svg ref={svg} viewBox="66 166 936 422" aria-hidden="true"><defs><clipPath id="hc"><path d={H_PUT} /></clipPath></defs>
        <path className="uc-senka" d={H_PUT} /><g clipPath="url(#hc)"><path ref={lin} className="uc-lin" d="M94 160V346Q94 373 121 373H293Q321 373 321 400V590" /></g>
        <path d={STUB_PUT} /><g className="uc-ostalo"><path d={D_STUB} /></g><g className="uc-ostalo"><path fillRule="evenodd" d={O} /></g><g className="uc-ostalo"><path d={Sl} /></g></svg>
      <p className="sr" role="status">{t.ucitavanje} <span ref={proc} /></p>
    </div>
    {rez === '3d' ? <p className="ceka" role="status"><span>{t.ucitavanje}</span></p> : null}
    {rez === '3d' && stanje === 'uvod' ? <button className="preskoci" onClick={kraj}>{t.preskoci}</button> : null}
    <Vrh t={t} soba={soba} prikaz={rez === 'klasican' ? t.kuca : t.klasican} promeni={promeni} />
    <Osnova t={t} soba={soba} />
  </>
}

const SOBE: [string, number, number][] = [['M46 92h34v36H46z', 63, 111], ['M40 50h62v42H40z', 71, 71], ['M8 6h56v44H8z', 36, 28], ['M8 50h32v42H8z', 24, 71], ['M64 6h78v44H64z', 103, 28], ['M102 82h40v46h-40z', 122, 105]]
function Osnova({ t, soba }: { t: T; soba: number }) {
  return <nav className="osnova" aria-label={t.plan}>
    <svg viewBox="6 4 138 126" role="group">
      {SOBE.map(([d], i) => i !== 4 ? <a key={i} href={['#ulaz', '#projekti', '#materijali', '#proces', '', t.kontakt][i]} aria-label={`${t.sobe[i][0]}, ${t.sobe[i][1]}`} aria-current={soba === i ? 'location' : undefined}><path className="soba" d={d} /></a> : <path key={i} className="soba nema" d={d}><title>{`${t.sobe[i][1]}, ${t.uIzradi}`}</title></path>)}
      <path className="zid" d="M46 98v30h34V92M46 92h20M40 50v42h6M40 50h62v14M102 74v18H76M102 50h40v32h-40M102 82v46h40V82M8 50h32M8 50v42h32M8 50V6h56v44M64 6h78v44" />
      <circle className="tacka" r="4" style={{ transform: `translate(${SOBE[soba][1]}px,${SOBE[soba][2]}px)` }} /></svg>
    <p>{t.sobe[soba][0]}<small>{t.sobe[soba][1]}</small></p>
  </nav>
}
