import Link from 'next/link'
import { tekst, type Jezik } from '@/data/tekst'
import { PROJEKTI, putProjekta } from '@/lib/projekti'
import { Dugme } from './Dugme'
import { Logo } from './Logo'
import { Prozor } from './Prozor'

export const SlikaProjekta = ({ i, opis, sizes, prva }: { i: number; opis: string; sizes: string; prva?: boolean }) => { const n = `/projekti/${PROJEKTI[i].slug}`, s = (f: string) => [1050, 2100].map(w => `${n}-${w}.${f} ${w}w`).join(', ')
  return <picture><source type="image/avif" srcSet={s('avif')} sizes={sizes} /><img src={`${n}-2100.webp`} srcSet={s('webp')} sizes={sizes} width={2100} height={1440} alt={opis} loading={prva ? 'eager' : 'lazy'} fetchPriority={prva ? 'high' : 'auto'} /></picture> }

/** Stranica projekta. Kao prozor stoji preko kuce (kamera je usla u platno); otvorena direktno je obicna strana. */
export function Projekat({ j, slug, prozor }: { j: Jezik; slug: string; prozor?: boolean }) {
  const i = PROJEKTI.findIndex(p => p.slug === slug), t = tekst[j], x = t.radovi[i], d = (i + 1) % PROJEKTI.length, dom = t.put + (prozor ? '' : '#projekti')
  const nazad = <><svg viewBox="0 0 30 14" aria-hidden="true"><path d="M30 13H10Q1 13 1 1" /></svg><span>{t.nazad}</span></>
  const veza = prozor ? <Link className="nazad" href={dom} scroll={false}>{nazad}</Link> : <a className="nazad" href={dom}>{nazad}</a>
  const sadrzaj = <>
    <div className="pr-vrh">{veza}</div>
    <div className="pr-slika"><SlikaProjekta i={i} opis={`${x.ime}. ${t.privremena}`} sizes="max(100vw, 146vh)" prva /><p className="oznaka">{t.privremena}</p></div>
    <div className="pr-naslov"><h1 tabIndex={-1}>{x.red.map(r => <span key={r}>{r} </span>)}</h1></div>
    <div className="pr-tekst"><p className="pr-opis">{x.opis}</p>
      <dl>{x.podaci.map(([a, b]) => <div key={a}><dt>{a}</dt><dd>{b.startsWith('@') ? <a href={`https://www.instagram.com/${b.slice(1)}/`}>{b}</a> : b}</dd></div>)}</dl>
      <p className="pr-uskoro">{t.uskoro}</p>{veza}</div>
    <Link className="pr-sledeci" href={putProjekta(j, d)} scroll={!prozor} style={{ background: PROJEKTI[d].boja }}><span className="pr-isecak"><SlikaProjekta i={d} opis="" sizes="60vw" /></span><span><small>{t.sledeci}</small><b>{t.radovi[d].ime}</b></span></Link>
  </>, boja = { '--pb': PROJEKTI[i].boja } as React.CSSProperties
  if (prozor) return <Prozor slug={slug} ime={x.ime} dom={dom} boja={PROJEKTI[i].boja}>{sadrzaj}</Prozor>
  return <div className="projekat sam" style={boja}><header><a className="logo" href={t.put} aria-label="HOS"><Logo opis={t.logo} /></a></header><main>{sadrzaj}</main><div className="akcija"><Dugme href={j === 'sr' ? '/kontakt' : '/en/contact'}>{t.akcija}</Dugme></div></div>
}
