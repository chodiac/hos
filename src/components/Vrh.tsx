'use client'
import { useEffect, useRef, useState } from 'react'
import { usePathname } from 'next/navigation'
import type { tekst } from '@/data/tekst'
export type VrhTekst = Pick<(typeof tekst)['sr' | 'en'], 'sobe' | 'kontakt' | 'meni' | 'zatvori' | 'nav' | 'drugi' | 'klasican' | 'kuca'>
/** ista strana na drugom jeziku */
const drugiPut = (p: string | null, dom: string) => { const m = p?.match(/^\/(en\/projects|projekti)\/(.+)$/); return m ? (m[1] === 'projekti' ? '/en/projects/' : '/projekti/') + m[2] : p === '/kontakt' ? '/en/contact' : p === '/en/contact' ? '/kontakt' : dom }

/** Gornja navigacija: izabrana sekcija nosi malu Liniju H, a na prelaz misem i fokus iscrta se celo H, kao na glavnom dugmetu.
    Na telefonu i uzem ekranu isti spisak je ceo ekran koji otvara dugme Meni. */
/** dom = adresa pocetne kad navigacija stoji na strani van kuce */
export function Vrh({ t, soba, prikaz, promeni, dom = '' }: { t: VrhTekst; soba: number; prikaz: string; promeni: () => void; dom?: string }) {
  const put = usePathname()

  const spisak = useRef<HTMLUListElement>(null), dugme = useRef<HTMLButtonElement>(null), [sir, setSir] = useState<number[]>([]), [otvoren, setOtvoren] = useState(false)
  // linija prati stvarnu sirinu natpisa
  useEffect(() => { const u = spisak.current!, nav = u.parentElement!, vrh = nav.parentElement!
    // --nav-d = desna ivica navigacije na ekranu; u biblioteci se po njoj skloni levo od stuba uzoraka (stil.css)
    const meri = () => { setSir([...u.querySelectorAll('a')].map(a => a.offsetWidth)); const r = vrh.getBoundingClientRect(); document.documentElement.style.setProperty('--nav-d', (r.left + (nav.offsetLeft + nav.offsetWidth) * r.width / vrh.offsetWidth).toFixed(1) + 'px'); document.documentElement.style.setProperty('--nav-l', r.left.toFixed(1) + 'px'); document.documentElement.style.setProperty('--nav-o', r.bottom.toFixed(1) + 'px') }
    const o = new ResizeObserver(meri); u.querySelectorAll('a').forEach(a => o.observe(a)); addEventListener('resize', meri); return () => { o.disconnect(); removeEventListener('resize', meri) } }, [])
  useEffect(() => { if (!otvoren) return
    const d = document.documentElement, iza = [...document.querySelectorAll<HTMLElement>('#sadrzaj,.osnova,.naSadrzaj,.projekat.prozor,.sam main,.sam .akcija,.obicna>:not(.vrh)')], uzak = matchMedia('(max-aspect-ratio:85/100),(max-width:899px)')
    d.dataset.meni = '1'; iza.forEach(e => { e.inert = true })
    const k = (e: KeyboardEvent) => { if (e.key === 'Escape') { setOtvoren(false); dugme.current?.focus() } }, s = () => { if (!uzak.matches) setOtvoren(false) }
    addEventListener('keydown', k); uzak.addEventListener('change', s)
    return () => { delete d.dataset.meni; iza.forEach(e => { e.inert = false }); removeEventListener('keydown', k); uzak.removeEventListener('change', s) } }, [otvoren])
  const veze: [string, string][] = [[dom || '#ulaz', t.sobe[0][1]], [dom + '#projekti', t.sobe[1][1]], [dom + '#materijali', t.sobe[2][1]], [dom + '#proces', t.sobe[3][1]], [t.kontakt, t.sobe[5][1]]]
  return <div className="vrh">
    <button ref={dugme} className="meni" aria-expanded={otvoren} aria-controls="glavna" onClick={() => setOtvoren(!otvoren)}>{otvoren ? t.zatvori : t.meni}</button>
    <nav id="glavna" className="glavna" aria-label={t.nav} data-lenis-prevent><ul ref={spisak}>{veze.map(([h, ime], i) => { const w = sir[i] ? sir[i] - 5 : 0, crta = `M5 9V25Q5 36 16 36H${w - 11}Q${w} 36 ${w} 47V49`
      return <li key={h} style={{ '--i': i } as React.CSSProperties}><a href={h} aria-current={soba === (i === 4 ? 5 : i) ? 'location' : undefined} onClick={() => setOtvoren(false)}>
        {w ? <svg aria-hidden="true"><path className="lin" pathLength={1} d={crta} /><g className="celo"><path pathLength={1} d={crta} /><path pathLength={1} d={`M${w} 21V9`} /><path pathLength={1} d="M5 43V49" /></g></svg> : null}<span>{ime}</span></a></li> })}</ul></nav>
    <button className="prikaz" onClick={promeni}>{prikaz}</button>
    <a className="jezik" href={drugiPut(put, t.drugi.put)} hrefLang={t.drugi.ime.toLowerCase()} aria-label={t.drugi.opis}>{t.drugi.ime}</a>
  </div>
}
