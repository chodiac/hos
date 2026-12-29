'use client'
import { useEffect, useState } from 'react'
import { citajPaletu, imePalete, soba, type Izbor } from '@/lib/materijali'
import type { tekst } from '@/data/tekst'
type T = (typeof tekst)['sr' | 'en']
/** Pet koraka na papiru. U 3D-u se smenjuju na skrol (Kuca.tsx), bez njega je svaki korak slika sa tekstom. Treci korak nosi paletu posetioca. */
export default function Proces({ t, nazivi }: { t: T['proces']; nazivi: T['mat']['nazivi'] }) {
  const [izbor, setIzbor] = useState<Izbor>([0, 0, 0])
  useEffect(() => { setIzbor(citajPaletu() ?? [0, 0, 0]); const f = () => setIzbor([...soba.izbor]); addEventListener('hos-paleta', f); return () => removeEventListener('hos-paleta', f) }, [])
  return <section id="proces" className="kadar"><h2>{t.naslov}</h2>
    <div className="koraci">{t.koraci.map(([ime, red], i) => <article key={ime} className={i ? undefined : 'sad'}>
      <figure><img src={`/slike/proces-${i + 1}-1600.webp`} srcSet={`/slike/proces-${i + 1}-800.webp 800w, /slike/proces-${i + 1}-1600.webp 1600w`} sizes="(max-aspect-ratio: 85/100) 92vw, 60vw" width={1600} height={900} alt={t.slike[i]} loading="lazy" /></figure>
      <div className="kor"><h3>{ime}</h3><p>{red}{i === 2 ? ` ${imePalete(nazivi, izbor)}.` : null}</p></div></article>)}</div>
    <ol className="popis" aria-label={t.spisak}>{t.koraci.map(([ime], i) => <li key={ime}><button data-korak={i} aria-current={i ? undefined : 'true'}><span>{ime}</span></button></li>)}</ol></section>
}
