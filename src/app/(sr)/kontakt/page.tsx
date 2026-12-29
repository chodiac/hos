import type { Metadata } from 'next'
import { Logo } from '@/components/Logo'
import Upit from '@/components/UpitKratki'
import { VrhSam } from '@/components/VrhSam'
import { tekst } from '@/data/tekst'
export const metadata: Metadata = { title: 'Započnite projekat | HOS' }
const { sobe, kontakt, meni, zatvori, nav, drugi, klasican, kuca } = tekst.sr, t = { sobe, kontakt, meni, zatvori, nav, drugi, klasican, kuca }
export default function P() { return <main className="obicna"><a className="logo" href="/"><Logo opis="HOS" /></a><VrhSam t={t} soba={5} dom={tekst.sr.put} /><h1>Započnite projekat</h1><Upit t={tekst.sr.upit} sam /></main> }
