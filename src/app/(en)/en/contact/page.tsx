import type { Metadata } from 'next'
import { Logo } from '@/components/Logo'
import Upit from '@/components/UpitKratki'
import { VrhSam } from '@/components/VrhSam'
import { tekst } from '@/data/tekst'
export const metadata: Metadata = { title: 'Start a project | HOS' }
const { sobe, kontakt, meni, zatvori, nav, drugi, klasican, kuca } = tekst.en, t = { sobe, kontakt, meni, zatvori, nav, drugi, klasican, kuca }
export default function P() { return <main className="obicna"><a className="logo" href="/en"><Logo opis="HOS" /></a><VrhSam t={t} soba={5} dom={tekst.en.put} /><h1>Start a project</h1><Upit t={tekst.en.upit} sam /></main> }
