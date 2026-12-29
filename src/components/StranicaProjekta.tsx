import '@/app/projekat.css'
import '@/app/spil.css'
import Link from 'next/link'
import { OZNAKE, RUCKA, SPIL } from '@/data/oznake'
import { tekst, type Jezik } from '@/data/tekst'
import { PROJEKTI, putProjekta } from '@/lib/projekti'
import { Dugme } from './Dugme'
import { Logo } from './Logo'
import { Pola } from './Pola'
import { SlikaProjekta } from './Projekat'
import { Prozor } from './Prozor'
import { Spil } from './Spil'
import { VrhSam } from './VrhSam'

/** Stranica projekta (izbor 28. 12. 2026.): pola crtez, pola prostor. Kao prozor stoji preko kuce (kamera je usla u platno); otvorena direktno je obicna strana. Prethodna verzija: Projekat.tsx. */
export function StranicaProjekta({ j, slug, prozor }: { j: Jezik; slug: string; prozor?: boolean }) {
  const i = PROJEKTI.findIndex(p => p.slug === slug), t = tekst[j], x = t.radovi[i], dom = t.put + (prozor ? '' : '#projekti'), o = OZNAKE[i], n = `/projekti/${slug}-linije`, sizes = 'max(100vw, 146vh)', sirina = '(max-aspect-ratio: 85/100) 100vw, 62vw'
  const nazad = <><svg viewBox="0 0 30 14" aria-hidden="true"><path d="M30 13H10Q1 13 1 1" /></svg><span>{t.nazad}</span></>
  const oznake = (s: 'l' | 'd') => o.L.filter(q => q[4] === s).map(q => <li key={q[0]} className={q[5] ? 'nisko' : undefined} style={{ '--u': q[2], '--v': q[3] } as React.CSSProperties}><span>{q[j === 'sr' ? 0 : 1]}</span></li>)
  // najvise cetiri podatka u redu; pet ide 3 + 2
  const redova = x.podaci.length > 4 ? [x.podaci.slice(0, 3), x.podaci.slice(3)] : [x.podaci]
  const sadrzaj = <>
    <Pola natpis={RUCKA[j][0]} jedinica={RUCKA[j][1]}>
      <div className="po-slika"><SlikaProjekta i={i} opis={`${x.ime}. ${t.privremena}`} sizes={sizes} prva />
        <div className="po-crtez"><img src={`${n}-2100.webp`} srcSet={`${n}-1050.webp 1050w, ${n}-2100.webp 2100w`} sizes={sizes} width={2100} height={1440} alt="" loading="lazy" /></div></div>
      <h1 className="po-ime" tabIndex={-1}>{x.red.map(r => <span key={r}>{r} </span>)}</h1>
      <div className="po-lev"><p className="po-opis" style={{ '--u': o.opis[0], '--v': o.opis[1] } as React.CSSProperties}>{x.opis}</p><ul className="po-ozn">{oznake('l')}</ul></div>
      <div className="po-des"><ul className="po-ozn">{oznake('d')}</ul>
        <div className="po-kote">{redova.map((R, q) => <dl key={q} className={R.length > 3 ? 'dug' : undefined}>{R.map(([a, b]) => <div key={a}><dt>{a}</dt><dd>{b.startsWith('@') ? <a href={`https://www.instagram.com/${b.slice(1)}/`}>{b}</a> : b}</dd></div>)}</dl>)}</div></div>
      <div className="pr-vrh">{prozor ? <Link className="nazad" href={dom} scroll={false}>{nazad}</Link> : <a className="nazad" href={dom}>{nazad}</a>}</div>
      <p className="oznaka">{t.privremena}</p>
    </Pola>
    <Spil tu={i} prozor={prozor} t={{ ...SPIL[j], udjite: t.udjite, spisak: t.spisakProjekata }} karte={PROJEKTI.map((_, q) => { const k = (i + 1 + q) % PROJEKTI.length, m = `/projekti/${PROJEKTI[k].slug}-linije`; return { i: k, ime: t.radovi[k].ime, red: t.radovi[k].red, cinjenica: t.radovi[k].cinjenica, put: putProjekta(j, k), boja: PROJEKTI[k].boja, slika: <SlikaProjekta i={k} opis="" sizes={sirina} />, crtez: <img src={`${m}-1050.webp`} srcSet={`${m}-1050.webp 1050w, ${m}-2100.webp 2100w`} sizes={sirina} width={2100} height={1440} alt="" loading="lazy" /> } })} />
  </>, boja = { '--pb': PROJEKTI[i].boja } as React.CSSProperties
  if (prozor) return <Prozor slug={slug} ime={x.ime} dom={dom} boja={PROJEKTI[i].boja}>{sadrzaj}</Prozor>
  return <div className="projekat sam" style={boja}><header><a className="logo" href={t.put} aria-label="HOS"><Logo opis={t.logo} /></a></header><VrhSam t={{ sobe: t.sobe, kontakt: t.kontakt, meni: t.meni, zatvori: t.zatvori, nav: t.nav, drugi: t.drugi, klasican: t.klasican, kuca: t.kuca }} soba={1} dom={t.put} /><main>{sadrzaj}</main><div className="akcija"><Dugme href={j === 'sr' ? '/kontakt' : '/en/contact'}>{t.akcija}</Dugme></div></div>
}
