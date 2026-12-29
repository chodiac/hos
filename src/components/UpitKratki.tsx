'use client'
import '@/app/upit.css'
import { useEffect, useRef, useState, type CSSProperties } from 'react'
import { citajUpit, ispravnaVeza, pamtiUpit, PRAZNO, upit, type Odgovori } from '@/lib/upit'
import { veza } from '@/lib/veza'
import type { tekst } from '@/data/tekst'
import { Podloga, type Stanje } from './Podloga'

type T = (typeof tekst)['sr' | 'en']
const PUT = 'M3 0V32Q3 48 19 48H193Q209 48 209 64V74', INSTAGRAM = 'https://www.instagram.com/hosinteriors/', FAZE = ['ideja', 'gradnja', 'renoviranje'], KARTE = [{ i: 0, boja: '#1E140D', slug: '' }]
/** crtezi na plocicama: osnova stana, kuca, izlog, potez olovke */
const CRTEZI = ['M20 14H180V104H20ZM84 14V52M84 72V104M84 64H132M152 64H180M20 58H52', 'M30 104V52L100 10L170 52V104ZM84 104V70H116V104M52 62H70V80H52ZM130 62H148V80H130ZM140 34V16H154V42', 'M22 104V36H178V104ZM22 36L34 12H166L178 36M22 36Q35 52 48 36Q61 52 74 36Q87 52 100 36Q113 52 126 36Q139 52 152 36Q165 52 178 36M36 104V60H112V104M128 104V60H162V104M154 82V86', 'M40 104Q30 60 66 44T112 78T152 22M144 22H158V36']
/** Kratak upit (28. 12. 2026.): dva dodira i jedno polje. Zamenjuje Upit.tsx (pet pitanja i pregled), koji je sacuvan.
    U kuci na sirokom ekranu stoje sva tri uz uspravnu kotu, levo od sobe (rasporedUpita u kadar.ts); na telefonu i u niskom prozoru se smenjuju na skrol. Na strani /kontakt su jedno ispod drugog. Obavezan je samo email ili telefon. */
export default function UpitKratki({ t, sam }: { t: T['upit']; sam?: boolean }) {
  const k = t.kratko, [o, setO] = useState<Odgovori>(PRAZNO), [ziv, setZiv] = useState(false), [greska, setGreska] = useState(false), [poslato, setPoslato] = useState(false), [poruka, setPoruka] = useState(''), [blizu, setBlizu] = useState(false)
  const koren = useRef<HTMLFormElement>(null), dalje = useRef(0), st = useRef<Stanje>({ F: 0, z: 0, budi: () => {} })
  useEffect(() => {
    const p = citajUpit(); setO(p); upit.faza = p.faza; setZiv(true); veza.budi()
    const stani = () => clearTimeout(dalje.current), dog = ['wheel', 'touchstart', 'pointerdown', 'keydown'] as const; dog.forEach(d => addEventListener(d, stani, { passive: true }))
    // pozadina se ucitava tek kad se kontakt priblizi; lampa u njoj predje u drugu prostoriju sa svakim korakom
    const io = new IntersectionObserver(x => { if (x.some(q => q.isIntersecting)) { setBlizu(true); io.disconnect() } }, { rootMargin: '100% 0px' }); io.observe(koren.current!.parentElement!)
    const mo = new MutationObserver(() => { st.current.F = 2 * +(document.documentElement.dataset.pitanje ?? 0); st.current.budi() }); if (!sam) mo.observe(document.documentElement, { attributes: true, attributeFilter: ['data-pitanje'] })
    return () => { stani(); io.disconnect(); mo.disconnect(); dog.forEach(d => removeEventListener(d, stani)) } }, [sam])
  const stavi = (d: Partial<Odgovori>) => { const n = { ...o, ...d }; setO(n); pamtiUpit(n); setPoslato(false); setPoruka(''); upit.faza = n.faza; veza.budi() }
  const ima = ispravnaVeza(o.veza), odg = [t.prostoriPregled[o.prostor] ?? '', t.faze[o.faza] ?? '', ima ? o.veza.trim() : ''], koliko = odg.filter(Boolean).length
  const idi = (i: number, polje?: boolean) => { const p = koren.current!.querySelectorAll<HTMLElement>('.pit')[i], f = () => p.querySelector<HTMLElement>(polje ? '[name=veza]' : 'h3')?.focus({ preventScroll: !sam }); if (sam) { p.scrollIntoView({ block: 'center' }); f() } else if (upit.korak === i) f(); else dispatchEvent(new CustomEvent('hos-pitanje', { detail: { i, f } })) }
  // dodir ili klik na plocicu vodi dalje cim se vidi sta se u sobi promenilo; sa tastature se ne pomera samo
  const sledi = (e: React.MouseEvent, i: number) => { if (sam || upit.ceo || !e.detail) return; clearTimeout(dalje.current); dalje.current = window.setTimeout(() => idi(i + 1), i ? 1900 : 750) }
  const posalji = () => { clearTimeout(dalje.current); setGreska(!ima); setPoslato(ima); idi(2, !ima) }
  const kopiraj = async () => { const s = [t.zaglavlje, ...[[k.koraci[0][0], odg[0]], [k.koraci[1][0], odg[1]], [t.ime, o.ime.trim()], [k.koraci[2][0], odg[2]]].filter(r => r[1]).map(r => r.join(': '))].join('\n')
    try { await navigator.clipboard.writeText(s); setPoruka(t.kopirano) } catch { const p = document.createElement('textarea'); p.value = s; p.style.cssText = 'position:fixed;top:0;opacity:0'; document.body.append(p); p.select(); const ok = document.execCommand('copy'); p.remove(); setPoruka(ok ? t.kopirano : t.nijeKopirano) } }
  const okvir = <svg className="okv" aria-hidden="true"><rect pathLength={100} /></svg>
  const ploca = (ime: 'prostor' | 'faza', i: number, x: string, dete: React.ReactNode) => <li key={x}><label><input type="radio" name={ime} value={x} checked={o[ime] === i} onChange={() => stavi({ [ime]: i })} onClick={e => sledi(e, ime === 'faza' ? 1 : 0)} />{dete}{okvir}<span>{x}</span></label></li>
  const pit = (i: number, dete: React.ReactNode) => <div key={i} className={i ? 'pit' : 'pit sad'} role="group" aria-labelledby={`pit-${i}`}><h3 id={`pit-${i}`} tabIndex={-1}>{k.koraci[i][1]}</h3>{dete}</div>
  const nap = <><p>{t.napomena}</p><p className="veze">{ziv ? <button type="button" onClick={kopiraj}>{t.kopirajte}</button> : null}<a href={INSTAGRAM}>@hosinteriors</a></p></>
  return <form className="upit kratak" ref={koren} noValidate onSubmit={e => { e.preventDefault(); posalji() }} data-ziv={ziv ? '1' : undefined} data-gotov={ima ? '1' : undefined} style={{ '--ko': koliko } as CSSProperties}>
    <div className="lampa">{blizu ? <Podloga v="osnova" st={st} karte={KARTE} /> : null}</div>
    <div className="pitanja">
      {pit(0, <ul className="ploce">{t.prostori.map((x, i) => ploca('prostor', i, x, <svg className="crt" viewBox="0 0 200 116" aria-hidden="true"><path pathLength={1} d={CRTEZI[i]} /></svg>))}</ul>)}
      {pit(1, <ul className="ploce siroke">{t.faze.map((x, i) => ploca('faza', i, x, <img src={`/kontakt/faza-${FAZE[i]}.webp`} alt="" width={1080} height={390} loading="lazy" decoding="async" />))}</ul>)}
      {pit(2, <><div className="polja"><label>{t.ime}<input type="text" name="ime" autoComplete="name" maxLength={80} value={o.ime} onChange={e => stavi({ ime: e.target.value })} /></label>
        <label>{t.veza}<input type="text" name="veza" required autoComplete="email" autoCapitalize="none" spellCheck={false} maxLength={120} value={o.veza} aria-invalid={greska && !ima || undefined} aria-describedby="veza-uput" onChange={e => { setGreska(false); stavi({ veza: e.target.value }) }} onBlur={() => setGreska(!!o.veza.trim() && !ima)} /></label>
        <p id="veza-uput" className="uput" role="status">{greska && !ima ? t.vezaUput : ''}</p></div>
        <div className="nap" role="status">{poslato ? <>{nap}<p className="uput">{poruka}</p></> : null}</div><noscript>{nap}</noscript></>)}
    </div>
    {sam ? null : <><ol className="put" aria-label={t.spisak}>{k.koraci.map(([ime], i) => <li key={ime}><button type="button" data-pitanje={i} aria-current={i ? undefined : 'true'}><span>{ime}</span><b>{i < 2 ? odg[i] : ''}</b></button></li>)}</ol>
      <p className="domaci" aria-hidden="true">{t.dom}</p></>}
    <div className="salji akcija"><button type={ziv ? 'submit' : 'button'} className="dugme"><svg viewBox="0 0 212 74" preserveAspectRatio="none" aria-hidden="true"><path className="trag" d={PUT} /><path className="lin" pathLength={3} d={PUT} /><g className="celo"><path d={PUT} /><path d="M209 28V0" /><path d="M3 62V74" /></g></svg><span>{t.posaljite}</span></button></div>
  </form>
}
