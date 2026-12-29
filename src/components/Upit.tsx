'use client'
import { useEffect, useRef, useState, type CSSProperties, type PointerEvent as Pe } from 'react'
import { citajPaletu, imePalete, soba, type Izbor } from '@/lib/materijali'
import { citajUpit, ispravnaVeza, izPuta, NAJMANJE, NAJVISE, odgovoreno, pamtiUpit, POCETAK, PRAZNO, redovi, upit, uPut, type Odgovori } from '@/lib/upit'
import { veza } from '@/lib/veza'
import type { tekst } from '@/data/tekst'

type T = (typeof tekst)['sr' | 'en']
const PUT = 'M3 0V32Q3 48 19 48H193Q209 48 209 64V74', INSTAGRAM = 'https://www.instagram.com/hosinteriors/'
/** Pet pitanja i pregled. U kuci se smenjuju na skrol pored sobe koja prati odgovore (Kuca.tsx, radnisto.ts), na strani /kontakt stoje jedno ispod drugog. */
export default function Upit({ t, nazivi, sam }: { t: T['upit']; nazivi: T['mat']['nazivi']; sam?: boolean }) {
  const [o, setO] = useState<Odgovori>(PRAZNO), [m2, setM2] = useState(''), [izbor, setIzbor] = useState<Izbor>([0, 0, 0]), [ziv, setZiv] = useState(false), [poruka, setPoruka] = useState(''), [greska, setGreska] = useState(false), [fali, setFali] = useState(-1), koren = useRef<HTMLFormElement>(null), vuce = useRef<{ x: number; t: number; w: number } | null>(null)
  useEffect(() => { const p = citajUpit(); setO(p); setM2(p.povrsina ? String(p.povrsina) : ''); upit.faza = p.faza; setIzbor(citajPaletu() ?? [0, 0, 0]); setZiv(true); veza.budi(); const f = () => setIzbor([...soba.izbor]); addEventListener('hos-paleta', f); return () => removeEventListener('hos-paleta', f) }, [])
  const stavi = (d: Partial<Odgovori>) => { const n = { ...o, ...d }; setO(n); pamtiUpit(n); setPoruka(''); setFali(-1); upit.faza = n.faza; veza.budi() }
  const povrsina = (v: number | null, pisi = true) => { stavi({ povrsina: v }); if (pisi) setM2(v ? String(v) : '') }
  const da = odgovoreno(o), koliko = da.filter(Boolean).length, paleta = imePalete(nazivi, izbor), R = redovi(t, o, paleta), sad = o.povrsina ?? POCETAK, puta = Math.min(1, Math.max(0, uPut(sad)))
  const idi = (i: number) => { const d = koren.current!.querySelectorAll<HTMLElement>('.pit')[i], f = () => d.querySelector<HTMLElement>('h3')?.focus({ preventScroll: !sam }); if (sam) { d.scrollIntoView({ block: 'start' }); f() } else dispatchEvent(new CustomEvent('hos-pitanje', { detail: { i, f } })) }
  const posalji = () => { const n = da.indexOf(false); if (n >= 0) { setGreska(n === 4); setFali(n); setPoruka(`${t.fali} ${t.koraci[n][0]}.`); idi(n) } else if (!sam && upit.korak !== 5) { setPoruka(''); idi(5) } else setPoruka(t.iskljuceno) }
  const kopiraj = async () => { const s = `${t.zaglavlje}\n${R.filter(r => r[1]).map(r => r.join(': ')).join('\n')}`
    try { await navigator.clipboard.writeText(s); setPoruka(t.kopirano) } catch { const p = document.createElement('textarea'); p.value = s; p.style.cssText = 'position:fixed;top:0;opacity:0'; document.body.append(p); p.select(); const ok = document.execCommand('copy'); p.remove(); setPoruka(ok ? t.kopirano : t.nijeKopirano) } }
  // zid: vuce se misem ili prstom, a strelicama sa tastature
  const dole = (e: Pe<HTMLElement>) => { if (e.button) return; e.currentTarget.setPointerCapture(e.pointerId); vuce.current = { x: e.clientX, t: puta, w: parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--so-r')) || 140 } }
  const vuci = (e: Pe<HTMLElement>) => { const v = vuce.current; if (v) povrsina(izPuta(v.t + (e.clientX - v.x) / v.w)) }, pusti = () => { vuce.current = null }
  const tipka = (e: React.KeyboardEvent) => { const k = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1, PageUp: 10, PageDown: -10 }[e.key], v = e.key === 'Home' ? NAJMANJE : e.key === 'End' ? NAJVISE : k ? Math.min(NAJVISE, Math.max(NAJMANJE, sad + k)) : 0; if (v) { e.preventDefault(); e.stopPropagation(); povrsina(v) } }
  const Izb = ({ ime, L, vise, uzet, na }: { ime: string; L: readonly string[]; vise?: boolean; uzet: (i: number) => boolean; na: (i: number) => void }) => <ul className="izbori">{L.map((x, i) => <li key={x}><label><input type={vise ? 'checkbox' : 'radio'} name={ime} value={x} checked={uzet(i)} onChange={() => na(i)} /><span>{x}</span></label></li>)}</ul>
  const pit = (i: number, dete: React.ReactNode) => <div key={i} className={i ? 'pit' : 'pit sad'} role="group" aria-labelledby={`pit-${i}`}><h3 id={`pit-${i}`} tabIndex={-1}>{t.koraci[i][1]}</h3><p>{sam && i === 1 ? t.bezZida : t.koraci[i][2]}</p>{sam && fali === i && i < 4 ? <p className="uput">{t.fali} {t.koraci[i][0]}.</p> : null}{dete}</div>
  return <form className="upit" ref={koren} noValidate onSubmit={e => { e.preventDefault(); posalji() }} data-ziv={ziv ? '1' : undefined} style={{ '--ko': koliko, '--zx': puta.toFixed(4) } as CSSProperties}>
    <div className="pitanja">
      {pit(0, Izb({ ime: 'prostor', L: t.prostori, uzet: i => o.prostor === i, na: i => stavi({ prostor: i }) }))}
      {pit(1, <div className="mera"><button type="button" aria-label={t.manje} onClick={() => povrsina(Math.max(NAJMANJE, o.povrsina == null ? POCETAK : o.povrsina - 5))}>−</button>
        <label><svg viewBox="0 0 150 78" aria-hidden="true"><path d="M3 0V36Q3 52 19 52H131Q147 52 147 68V78" /></svg><span className="sr">{t.koraci[1][0]}</span><input type="text" inputMode="numeric" autoComplete="off" maxLength={4} placeholder={String(POCETAK)} value={m2} onFocus={e => e.target.select()} style={{ width: `${Math.max(2, m2.length) * .62 + .08}em` }} onChange={e => { const s = e.target.value.replace(/\D/g, ''); setM2(s); povrsina(+s || null, false) }} /><i>m²</i></label>
        <button type="button" aria-label={t.vise} onClick={() => povrsina(Math.min(9999, o.povrsina == null ? POCETAK : o.povrsina + 5))}>+</button></div>)}
      {pit(2, Izb({ ime: 'faza', L: t.faze, uzet: i => o.faza === i, na: i => stavi({ faza: i }) }))}
      {pit(3, <>{Izb({ ime: 'osecaj', L: t.osecaji, vise: true, uzet: i => o.osecaj.includes(i), na: i => stavi({ osecaj: o.osecaj.includes(i) ? o.osecaj.filter(x => x !== i) : [...o.osecaj, i] }) })}
        <p className="pal"><b>{t.paleta}</b>{paleta}</p><p className="veze"><a href={sam ? `${t.put}#materijali` : '#materijali'}>{t.promeni}</a></p></>)}
      {pit(4, <div className="polja"><label>{t.ime}<input type="text" name="ime" autoComplete="name" maxLength={80} value={o.ime} onChange={e => stavi({ ime: e.target.value })} /></label>
        <label>{t.veza}<input type="text" name="veza" autoComplete="email" autoCapitalize="none" spellCheck={false} maxLength={120} value={o.veza} aria-invalid={greska && !ispravnaVeza(o.veza) || undefined} aria-describedby="veza-uput" onChange={e => { setGreska(false); stavi({ veza: e.target.value }) }} onBlur={() => setGreska(!!o.veza.trim() && !ispravnaVeza(o.veza))} /></label>
        <p id="veza-uput" className="uput">{greska && !ispravnaVeza(o.veza) ? t.vezaUput : ''}</p>{sam ? null : <p className="veze"><button type="button" onClick={() => idi(5)}>{t.pregledajte}</button></p>}</div>)}
      <div className="pit pregled" role="group" aria-labelledby="pit-5"><h3 id="pit-5" tabIndex={-1}>{t.pregled}</h3>
        <dl>{R.map(([a, b]) => <div key={a}><dt>{a}</dt><dd className={b ? undefined : 'nema'}>{b || t.nema}</dd></div>)}</dl>
        <p className="nap">{t.napomena}</p><p className="veze">{ziv ? <button type="button" onClick={kopiraj}>{t.kopirajte}</button> : null}<a href={INSTAGRAM}>@hosinteriors</a></p></div>
    </div>
    {sam ? null : <>
      <ol className="popis" aria-label={t.spisak}>{t.koraci.map(([ime], i) => <li key={ime}><button type="button" data-pitanje={i} aria-current={i ? undefined : 'true'}><span>{ime}{da[i] ? <em className="sr">, {t.uneto}</em> : null}</span></button></li>)}</ol>
      <svg className="sirenje" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><path d="M0 0H100M0 100H100M0 92.4H100M0 12L100 0M0 81.6L100 92.4" /></svg>
      <div className="zidic" role="slider" tabIndex={0} aria-label={t.zid} aria-valuemin={NAJMANJE} aria-valuemax={NAJVISE} aria-valuenow={Math.min(NAJVISE, Math.max(NAJMANJE, sad))} aria-valuetext={o.povrsina ? `${o.povrsina} m²` : t.nema} onPointerDown={dole} onPointerMove={vuci} onPointerUp={pusti} onPointerCancel={pusti} onKeyDown={tipka}><svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="22" /><path d="M18 17l-7 7 7 7M30 17l7 7-7 7" /></svg></div>
      <div className="kota" aria-hidden="true"><b>{o.povrsina ? `${o.povrsina} m²` : ''}</b></div>
      <div className="oznake" aria-hidden="true">{([2, 1, 0] as const).map(g => <i key={g} className={`oz${g}`}><b>{imePalete(nazivi, izbor).split(', ')[g]}</b></i>)}</div>
      <p className="domaci" aria-hidden="true">{t.dom}</p></>}
    <div className="salji akcija"><button type={ziv ? 'submit' : 'button'} className="dugme"><svg viewBox="0 0 212 74" preserveAspectRatio="none" aria-hidden="true"><path className="trag" d={PUT} /><path className="lin" pathLength={5} d={PUT} /><g className="celo"><path d={PUT} /><path d="M209 28V0" /><path d="M3 62V74" /></g></svg><span>{t.posaljite}</span></button><p className="poruka" role="status">{poruka}</p></div>
  </form>
}
