'use client'
import { useEffect, useState, type CSSProperties } from 'react'
import { MATERIJALI, POVRSINE, citajPaletu, imePalete, pamtiPaletu, soba, type Izbor } from '@/lib/materijali'
import type { tekst } from '@/data/tekst'

type T = (typeof tekst)['sr' | 'en']['mat']
/** Potpis 2: devet uzoraka naslaganih u stub na mestu police (u 3D-u su to prave ploce, dugmad stoje preko njih); dodir same povrsine u sobi uzima sledeci materijal. */
export default function Materijali({ t }: { t: T }) {
  const [izbor, setIzbor] = useState<Izbor>([0, 0, 0])
  useEffect(() => {
    let sad: Izbor = citajPaletu() ?? [0, 0, 0], dirao = !!citajPaletu(); soba.izbor = sad; setIzbor(sad)
    const uzmi = (g: number, i: number, p?: [number, number, number], sam?: boolean) => { sad = sad.map((x, k) => k === g ? i : x) as Izbor; soba.izbor = sad; setIzbor(sad); dispatchEvent(new Event('hos-paleta')); soba.pokazi(g, i, p); if (!sam) { dirao = true; pamtiPaletu(sad) } }
    soba.dodir = (g, p) => uzmi(g, (sad[g] + 1) % 3, p)
    const klik = (e: Event) => { const b = (e.target as HTMLElement).closest<HTMLElement>('[data-uz]'); if (!b) return; const [g, i] = b.dataset.uz!.split('-').map(Number)
      if (sad[g] !== i) uzmi(g, i) }
    // prvi put zid sam promeni materijal, da se vidi da je soba ziva
    const s = () => { const sek = document.getElementById('materijali')!, d = document.documentElement; if (dirao || d.dataset.mesto !== 'biblioteka' || !d.dataset.bib) return; if (scrollY > sek.offsetTop + innerHeight * 1.0) { dirao = true; uzmi(0, 2, undefined, true) } }
    const nad = (e: Event) => { const b = e.type === 'pointerout' || e.type === 'focusout' ? null : (e.target as HTMLElement).closest?.<HTMLElement>('[data-uz]'), [g, i] = b ? b.dataset.uz!.split('-').map(Number) : [0, -1], n = i < 0 ? -1 : g * 3 + i; if (n !== soba.nad) { soba.nad = n; soba.budi() } }, NAD = ['pointerover', 'pointerout', 'focusin', 'focusout']; NAD.forEach(x => document.addEventListener(x, nad))
    document.addEventListener('click', klik); addEventListener('scroll', s, { passive: true })
    return () => { soba.dodir = () => {}; NAD.forEach(x => document.removeEventListener(x, nad)); document.removeEventListener('click', klik); removeEventListener('scroll', s) }
  }, [])
  return <>
    <div className="uzorci">{POVRSINE.map((p, g) => <div key={p} className={`traka ${p}`} style={{ '--g': g } as CSSProperties} role="group" aria-label={t.povrsine[g]}>
      <svg className="strela" viewBox="0 0 40 100" preserveAspectRatio="none" aria-hidden="true"><path d="M39 1L3 45Q0 50 3 55L39 99" /></svg>
      <strong>{t.povrsine[g]}</strong>
      <ul>{MATERIJALI[g].map((m, i) => <li key={m} className={m} style={{ '--i': g * 3 + i } as CSSProperties}><button data-uz={`${g}-${i}`} aria-pressed={izbor[g] === i} aria-label={t.nazivi[g][i]}><img src={`/materijali/${m}.webp`} width={120} height={120} alt="" loading="lazy" /></button><span aria-hidden="true">{t.nazivi[g][i]}</span></li>)}</ul></div>)}</div>
    <div className="paleta"><div className="slojevi" aria-hidden="true">{([1, 0, 2] as const).map(g => <img key={g + MATERIJALI[g][izbor[g]]} src={`/materijali/sl-${MATERIJALI[g][izbor[g]]}.webp`} width={480} height={330} alt="" loading="lazy" />)}</div>
      <p role="status"><b>{t.paleta}</b> {imePalete(t.nazivi, izbor)}</p></div>
    <i className="prst" aria-hidden="true" />
  </>
}
