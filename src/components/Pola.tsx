'use client'
import { useEffect, useRef, type KeyboardEvent as Ke, type PointerEvent as Pe } from 'react'

/** Stranica projekta: topla linija deli ekran na crtez i gotov prostor (--x, 0..1). Pomera je skrol, a posetilac moze i da je vuce misem, prstom ili strelicama.
    Bez skripte, u klasicnom prikazu i uz smanjen pokret linija stoji na KRAJ (projekat.css) i samo se vuce. */
export function Pola({ natpis, jedinica, children }: { natpis: string; jedinica: string; children: React.ReactNode }) {
  const r = useRef<HTMLElement>(null), k = useRef<HTMLDivElement>(null), s = useRef({ x: 0, rucno: 0, vuce: 0, drzi: false, budi: () => {} })
  useEffect(() => {
    const e = r.current!, d = document.documentElement, prozor = e.closest<HTMLElement>('.prozor'), izvor: HTMLElement | Window = prozor ?? window, S = s.current
    const st = getComputedStyle(e), poc = +st.getPropertyValue('--pocetak'), kraj = +st.getPropertyValue('--kraj'), skrol = d.dataset.prikaz === '3d'
    let id = 0, pre = -1, ispis = -1
    const put = () => { const u = e.offsetHeight - innerHeight, y = prozor ? prozor.scrollTop : scrollY, p = u > 1 ? Math.min(1, Math.max(0, y / (u * .82))) : 0; return { y, p } }
    const cilj = () => { const { y, p } = put(), m = p * p * (3 - 2 * p), v = innerHeight
      if (pre >= 0 && y !== pre && !S.drzi) S.rucno *= Math.exp(-Math.abs(y - pre) / v * 5) // skrol polako preuzima liniju posle rucnog pomeranja
      pre = y; d.dataset.pola = y < e.offsetHeight - v * .55 ? '1' : '0'
      return (skrol ? poc + (kraj - poc) * m : kraj) }
    const korak = () => { id = 0; if (!k.current) return /* strana se upravo zatvara */; const osn = cilj(), c = Math.min(.985, Math.max(.015, osn + S.rucno)); S.rucno = c - osn
      S.x = S.drzi || Math.abs(c - S.x) < .0004 ? c : S.x + (c - S.x) * .16; e.style.setProperty('--x', S.x.toFixed(4))
      const pr = Math.round(S.x * 100); if (pr !== ispis) { ispis = pr; k.current!.setAttribute('aria-valuenow', String(pr)); k.current!.setAttribute('aria-valuetext', `${pr}% ${jedinica}`) }
      if (S.x !== c) budi() }
    const budi = () => { id ||= requestAnimationFrame(korak) }
    S.budi = budi; S.rucno = 0; S.x = skrol ? poc : kraj; budi()
    // --ty = gde pocinje naslov; na telefonu se po njemu zavrsavaju slika i linija
    const ime = e.querySelector<HTMLElement>('.po-ime')!, meri = () => { e.style.setProperty('--ty', ime.offsetTop + 'px'); budi() }; meri(); document.fonts.ready.then(meri)
    izvor.addEventListener('scroll', budi, { passive: true }); addEventListener('resize', meri)
    return () => { cancelAnimationFrame(id); izvor.removeEventListener('scroll', budi); removeEventListener('resize', meri); delete d.dataset.pola }
  }, [jedinica])
  const dole = (e: Pe<HTMLDivElement>) => { if (e.button) return; e.currentTarget.setPointerCapture(e.pointerId); const S = s.current; S.drzi = true; S.vuce = e.clientX }
  const vuci = (e: Pe) => { const S = s.current; if (!S.drzi) return; S.rucno += (e.clientX - S.vuce) / r.current!.offsetWidth; S.vuce = e.clientX; S.budi() }
  const pusti = () => { s.current.drzi = false }
  const tipka = (e: Ke) => { const d = ({ ArrowRight: .04, ArrowUp: .04, ArrowLeft: -.04, ArrowDown: -.04, PageUp: .2, PageDown: -.2, Home: -1, End: 1 } as Record<string, number>)[e.key]; if (d) { e.preventDefault(); s.current.rucno += d; s.current.budi() } }
  return <section ref={r} className="pola"><div className="po-kadar">{children}
    <div ref={k} className="po-rucka" role="slider" tabIndex={0} aria-label={natpis} aria-valuemin={0} aria-valuemax={100} aria-valuenow={50} onPointerDown={dole} onPointerMove={vuci} onPointerUp={pusti} onPointerCancel={pusti} onKeyDown={tipka}>
      <svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="22" /><path d="M18 17l-7 7 7 7M30 17l7 7-7 7" /></svg></div>
  </div></section>
}
