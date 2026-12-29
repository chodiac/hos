import { tekst, type Jezik } from '@/data/tekst'
import { Dugme } from './Dugme'
import Kuca from './Kuca'
import Materijali from './Materijali'
import Proces from './Proces'
import { Logo } from './Logo'
import { Pisani } from './Pisani'
import Upit from './UpitKratki'
import { putProjekta } from '@/lib/projekti'
import { podaci } from '@/lib/sajt'
import { SlikaProjekta } from './Projekat'
const Slika = ({ n, opis, prva }: { n: string; opis: string; prva?: boolean }) => <picture><source type="image/avif" srcSet={`/slike/${n}-960.avif 960w, /slike/${n}-1920.avif 1920w`} sizes="100vw" /><img src={`/slike/${n}-1920.webp`} srcSet={`/slike/${n}-960.webp 960w, /slike/${n}-1920.webp 1920w`} sizes="100vw" width={1920} height={1080} alt={opis} loading={prva ? 'eager' : 'lazy'} fetchPriority={prva ? 'high' : 'auto'} /></picture>
export function Strana({ j }: { j: Jezik }) {
  const t = tekst[j]
  return <>
    <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: podaci(j) }} />
    <a className="naSadrzaj" href="#sadrzaj">{t.naSadrzaj}</a>
    <header><a className="logo" href={t.put} aria-label="HOS"><Logo opis={t.logo} /></a></header>
    <main id="sadrzaj">
      <section id="ulaz" className="kadar"><Slika n="ulaz" opis={t.slika1} prva />
        <div className="uvodni"><h1><span className="sr">{t.naslov.join(' ')}</span><Pisani j={j} /></h1><p>{t.uvod}</p></div></section>
      <div className="hod" aria-hidden="true" />
      <section id="projekti" className="kadar"><Slika n="dnevni" opis={t.slika2} />
        <h2>{t.projekti}</h2>
        <div className="radovi">{t.radovi.map((x, i) => <article key={x.ime} className={i ? undefined : 'sad'}>
          <figure><SlikaProjekta i={i} opis="" sizes="(max-aspect-ratio: 85/100) 92vw, 60vw" /><figcaption>{t.privremena}</figcaption></figure>
          <div className="rad"><h3>{x.red.map(r => <span key={r}>{r} </span>)}</h3><p>{x.cinjenica}</p><a className="udji" href={putProjekta(j, i)} aria-label={`${t.udjite}: ${x.ime}`}>{t.udjite}</a></div></article>)}</div>
        <ol className="popis" aria-label={t.spisakProjekata}>{t.radovi.map((x, i) => <li key={x.ime}><button data-skok={i} aria-current={i ? undefined : 'true'}><span>{x.ime}</span></button></li>)}</ol></section>
      <section id="materijali" className="kadar"><Slika n="biblioteka" opis={t.mat.slika} />
        <div className="pitanje"><h2>{t.mat.naslov}</h2><p><span className="u3d">{t.mat.uputstvo}</span><span className="uTel">{t.mat.uputstvoTel}</span><span className="uKl">{t.mat.uputstvoKl}</span></p></div>
        <Materijali t={t.mat} /></section>
      <Proces t={t.proces} nazivi={t.mat.nazivi} />
      <section id="kontakt" aria-label={t.sobe[5][1]}><Upit t={t.upit} /></section>
    </main>
    <div className="akcija"><Dugme href={j === 'sr' ? '/kontakt' : '/en/contact'}>{t.akcija}</Dugme></div>
    <Kuca t={t} />
  </>
}
