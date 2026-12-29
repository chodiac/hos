import type { Metadata } from 'next'
import { tekst, type Jezik } from '@/data/tekst'
import { PROJEKTI, putProjekta } from './projekti'
/** Domen jos nije potvrdjen. Dok SITE_URL nije zadat, pretrazivaci ne indeksiraju sajt. */
export const URL_SAJTA = process.env.SITE_URL ?? 'http://localhost:5340'
export const javno = !!process.env.SITE_URL
export const meta = (j: Jezik): Metadata => { const t = tekst[j]; return { metadataBase: new URL(URL_SAJTA), title: t.meta.title, description: t.meta.opis, robots: { index: javno, follow: javno }, alternates: { canonical: t.put, languages: { 'sr-Latn': '/', en: '/en' } }, openGraph: { type: 'website', siteName: 'HOS | House of Sophistication', title: t.meta.title, description: t.meta.opis, url: t.put, locale: j === 'sr' ? 'sr_RS' : 'en', images: [{ url: '/slike/og.jpg', width: 1200, height: 630, alt: t.slika1 }] } } }
/** Samo potvrdjeni podaci: ime, opis, drzava, Instagram. */
export const podaci = (j: Jezik) => JSON.stringify({ '@context': 'https://schema.org', '@type': 'Organization', name: 'HOS | House of Sophistication', description: tekst[j].meta.opis, url: URL_SAJTA + tekst[j].put, address: { '@type': 'PostalAddress', addressCountry: 'RS' }, sameAs: ['https://www.instagram.com/hosinteriors/'] })
/** Dok su slike privremene, stranice projekata se ne indeksiraju ni kad sajt postane javan. */
export const metaProjekta = (j: Jezik, slug: string): Metadata => { const i = PROJEKTI.findIndex(p => p.slug === slug); if (i < 0) return {}; const x = tekst[j].radovi[i]; return { title: `${x.ime} | HOS`, description: `${x.cinjenica}. ${x.opis}`, robots: { index: false, follow: javno }, alternates: { canonical: putProjekta(j, i), languages: { 'sr-Latn': putProjekta('sr', i), en: putProjekta('en', i) } } } }
