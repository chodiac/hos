'use client'
import Link from 'next/link'
import { useRouter } from 'next/navigation'
import { useEffect, useMemo, useRef, type MouseEvent as Me } from 'react'
import { Podloga, type Stanje } from './Podloga'

export type Karta = { i: number; ime: string; red: readonly string[]; cinjenica: string; put: string; boja: string; slika: React.ReactNode; crtez: React.ReactNode }
type T = { naslov: string; napomena: string; udjite: string; vrh: string; spisak: string }
/** udeo koraka u kome kartica miruje; KORAK = skrol po kartici u visinama ekrana (isto u spil.css); posle IZLAZ dela pokreta kartica je van ekrana i vraca se na dno spila kao crtez */
const MIR = .34, KORAK = .75, IZLAZ = .74, SMANJI = .955, steg = (x: number) => Math.min(1, Math.max(0, x))
/** koji deo sirine slike ostaje na uskoj kartici, po projektu */
const ISECAK = ['88%', '52%', '46%', '78%', '50%']

/** Svi projekti kao spil (izbor 28. 12. 2026., „Spil koji se crta“): kartice iza su crtezi; na skrol prednja sklizne dole, a talas sledecu pretvori u sliku.
    Prvi je sledeci projekat, poslednji onaj na cijoj smo stranici (tu). U klasicnom prikazu i bez skripte sve je obican spisak kartica (spil.css). */
export function Spil({ karte, tu, t, prozor }: { karte: Karta[]; tu: number; t: T; prozor?: boolean }) {
  const r = useRef<HTMLElement>(null), idi = useRef((_: number) => {}), ruter = useRouter(), red = [...karte].sort((a, b) => a.i - b.i), st = useRef<Stanje>({ F: 0, z: karte[0].i, budi() {} }), poz = useMemo(() => karte.map(k => ({ i: k.i, boja: k.boja, slug: k.put.split('/').pop()! })), [karte])
  useEffect(() => {
    const e = r.current!, d = document.documentElement, okvir = e.closest<HTMLElement>('.prozor'), izvor: HTMLElement | Window = okvir ?? window
    if (d.dataset.prikaz !== '3d') return
    const art = [...e.querySelectorAll<HTMLElement>('article')], N = art.length, L = art.map(a => a.querySelector<HTMLElement>('.sp-list')!), C = art.map(a => a.querySelector<HTMLElement>('.sp-crt')!), R = art.map(a => a.querySelector<HTMLElement>('.sp-rub')!), dug = [...e.querySelectorAll<HTMLElement>('.sp-spisak button')]
    let id = 0, F = -1, W = 0, dy = 0, dx = 0, dole = 0, sada = -1
    const meri = () => { const s = getComputedStyle(e), h = L[0].offsetHeight; dy = +s.getPropertyValue('--dy') / +s.getPropertyValue('--ok') * 100; dx = +s.getPropertyValue('--dx') * 100; dole = (innerHeight - e.querySelector<HTMLElement>('.sp-snop')!.offsetTop) / h * 100 + 16; budi() }
    // ivica talasa: ista kriva, putuje sleva nadesno
    const ivica = (w: number, dx = 0) => Array.from({ length: 41 }, (_, k) => { const y = k / 40, x = w * 1.3 - .15 + .062 * Math.sin(y * 5.2 + 1.1 + w * 2.4) + .03 * Math.sin(y * 11 - w * 5); return `${((x + dx) * 100).toFixed(2)}% ${(y * 100).toFixed(1)}%` })
    const talas = (k: number, w: number) => { const c = C[k].style, b = R[k].style; c.visibility = w >= 1 ? 'hidden' : 'visible'; b.visibility = w > 0 && w < 1 ? 'visible' : 'hidden'
      if (w <= 0) c.clipPath = 'none'; else if (w < 1) { const v = ivica(w); c.clipPath = `polygon(${v.join()},100% 100%,100% 0)`; b.clipPath = `polygon(${v.join()},${ivica(w, .0036).reverse().join()})` } }
    const korak = () => { id = 0; const v = innerHeight, vrh = e.getBoundingClientRect().top, s = Math.max(0, -vrh) / (v * KORAK), m = Math.min(N - 1, Math.floor(s)), q = m === N - 1 ? 0 : steg((s - m - MIR) / (1 - MIR)), cF = m + q * q * (3 - 2 * q), cW = steg(1.15 - vrh / (v * .62))
      d.dataset.spil = vrh < v * .03 ? '1' : '0'
      if (F < 0) { F = cF; W = cW } F = Math.abs(cF - F) < .0006 ? cF : F + (cF - F) * .17; W = Math.abs(cW - W) < .002 ? cW : W + (cW - W) * .12
      const n = Math.floor(F), p = F - n
      L.forEach((l, k) => { const st = l.style; let x = k - F; st.opacity = '1'
        if (x < 0 && x > -1 && p < IZLAZ) { const a = p / IZLAZ, g = a * a * (1.6 - .6 * a); st.transform = `translate(${-7 * g}%,${dole * g}%) rotate(${-7 * steg(a * 1.5)}deg)`; st.zIndex = '20'; talas(k, 1); return }
        if (x < 0) { x += N; if (k === n) st.opacity = String(steg((p - IZLAZ) / (1 - IZLAZ))) }
        st.transform = `translate(${x * dx}%,${-x * dy}%) scale(${SMANJI ** x})`; st.zIndex = String(12 - Math.round(x * 2)); talas(k, k === n ? (n ? 1 : W) : k === n + 1 ? steg((p - .16) / .84) : 0) })
      art.forEach((a, k) => a.classList.toggle('sad', Math.abs(F - k) < .3))
      const z = karte[Math.round(F)].i; if (z !== sada) { sada = z; dug.forEach((b, k) => k === z ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current')) }
      if (st.current.F !== F || st.current.z !== z) { st.current.F = F; st.current.z = z; st.current.budi() }
      if (F !== cF || W !== cW) budi() }
    const budi = () => { id ||= requestAnimationFrame(korak) }
    idi.current = i => { const k = karte.findIndex(x => x.i === i), y0 = (okvir ? okvir.scrollTop : scrollY) + e.getBoundingClientRect().top; izvor.scrollTo({ top: y0 + k * innerHeight * KORAK + 2, behavior: 'smooth' }) }
    meri(); document.fonts.ready.then(meri); izvor.addEventListener('scroll', budi, { passive: true }); addEventListener('resize', meri)
    // povratak na stranu koju je pregledac zadrzao u memoriji: kartica nije vise preko ekrana
    const opet = (q: PageTransitionEvent) => { if (q.persisted) { L.forEach(l => { l.getAnimations({ subtree: true }).forEach(a => a.cancel()); delete l.dataset.ide }); budi() } }; addEventListener('pageshow', opet)
    return () => { removeEventListener('pageshow', opet); cancelAnimationFrame(id); izvor.removeEventListener('scroll', budi); removeEventListener('resize', meri); delete d.dataset.spil }
  }, [karte])
  const naVrh = (e: Me) => { e.preventDefault(); (r.current!.closest('.prozor') ?? window).scrollTo({ top: 0, behavior: document.documentElement.dataset.prikaz === '3d' ? 'smooth' : 'instant' }) }
  // ulazak: kartica naraste preko celog ekrana, kao kad u kuci kamera udje u platno, pa se otvori stranica
  const udji = (e: Me<HTMLAnchorElement>, put: string) => { if (document.documentElement.dataset.prikaz !== '3d' || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button) return
    const l = e.currentTarget.closest('article')!.querySelector<HTMLElement>('.sp-list')!, q = l.getBoundingClientRect(), o = l.offsetParent!.getBoundingClientRect(), g = { duration: 750, easing: 'cubic-bezier(.6,0,.2,1)', fill: 'forwards' } as const; e.preventDefault(); if (l.dataset.ide) return; l.dataset.ide = '1'; l.style.zIndex = '40'
    // menja se okvir, ne razmera: iseceni deo slike se usput otkrije
    l.querySelectorAll('img').forEach(i => i.animate([{}, { objectPosition: '50% 50%' }], g))
    const a = l.animate([{ left: `${q.x - o.x}px`, top: `${q.y - o.y}px`, width: `${q.width}px`, height: `${q.height}px`, transform: 'none' }, { left: `${-o.x}px`, top: `${-o.y}px`, width: `${innerWidth}px`, height: `${innerHeight}px`, transform: 'none', borderRadius: '0' }], g)
    a.onfinish = () => { if (prozor) ruter.push(put, { scroll: false }); else location.assign(put) } }
  // sa direktne adrese obicna veza: Link bi projekat otvorio kao prozor preko ove strane
  const veza = (x: Karta) => ({ className: 'sp-udji', href: x.put, 'aria-label': `${t.udjite}: ${x.ime}`, onClick: (e: Me<HTMLAnchorElement>) => udji(e, x.put) })
  return <section ref={r} className="spil" aria-labelledby="svi-projekti"><div className="sp-kadar"><Podloga v="crtez" st={st} karte={poz} />
    <h2 id="svi-projekti">{t.naslov}</h2><p className="sp-nap">{t.napomena}</p>
    <ol className="sp-spisak" aria-label={t.spisak}>{red.map(x => <li key={x.i}><button type="button" onClick={() => idi.current(x.i)}><span>{x.ime}</span></button></li>)}</ol>
    <div className="sp-snop">{karte.map(x => <article key={x.i} className={x.ime.length > 17 ? 'dugo' : undefined} style={{ '--bk': x.boja, '--ox': ISECAK[x.i] } as React.CSSProperties}>
      <div className="sp-list">{x.slika}<div className="sp-crt">{x.crtez}</div><i className="sp-rub" /></div>
      <div className="sp-tekst"><div><h3>{x.red.map(q => <span key={q}>{q} </span>)}</h3><p>{x.cinjenica}</p></div>
        {x.i === tu ? <a className="sp-udji" href="#" onClick={naVrh}>{t.vrh}</a> : prozor ? <Link {...veza(x)} scroll={false}>{t.udjite}</Link> : <a {...veza(x)}>{t.udjite}</a>}</div></article>)}</div>
  </div></section>
}
