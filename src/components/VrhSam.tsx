'use client'
import { useEffect, useState } from 'react'
import { Vrh, type VrhTekst } from './Vrh'
/** Ista gornja navigacija na stranama van kuce (projekat sa direktne adrese, /kontakt): vodi na pocetnu, pravo u sekciju. Bez skripte su to obicne veze. */
export function VrhSam({ t, soba, dom }: { t: VrhTekst; soba: number; dom: string }) {
  const [klas, setKlas] = useState(false); useEffect(() => setKlas(document.documentElement.dataset.prikaz !== '3d'), [])
  const promeni = () => { try { localStorage.setItem('hos-prikaz', klas ? '3d' : 'klasican') } catch {} location.reload() }
  return <Vrh t={t} soba={soba} prikaz={klas ? t.kuca : t.klasican} promeni={promeni} dom={dom} />
}
