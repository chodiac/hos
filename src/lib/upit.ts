import type { tekst } from '@/data/tekst'
type T = (typeof tekst)['sr' | 'en']['upit']
/** Odgovori na pet pitanja. -1 i null znace da jos nema odgovora. */
export type Odgovori = { prostor: number; povrsina: number | null; faza: number; osecaj: number[]; ime: string; veza: string }
export const PRAZNO: Odgovori = { prostor: -1, povrsina: null, faza: -1, osecaj: [], ime: '', veza: '' }
export const NAJMANJE = 15, NAJVISE = 400, POCETAK = 60
/** Dogovor izmedju pitanja i 3D sobe: koje je pitanje na redu (0 prostor, 1 faza, 2 kontakt) i izabrana faza. */
export const upit = { korak: 0, faza: -1, /** sva tri pitanja su na ekranu odjednom (rasporedUpita u kadar.ts) */ ceo: false }
/** Koje stanje sobe odgovara pitanju (radnisto.ts): 0 kako je kamera stigla, 1 dan, 2 vece, 3 ideja, 4 gradnja, 5 renoviranje. */
export const stanjeSobe = () => upit.korak === 0 && !(upit.ceo && upit.faza >= 0) ? 0 : upit.korak < 2 ? (upit.faza < 0 ? 0 : 3 + upit.faza) : 2
/** Isto za prethodni upit sa pet pitanja (Upit.tsx). */
export const stanjeSobePet = () => upit.korak < 2 ? 0 : upit.korak === 2 ? (upit.faza < 0 ? 0 : 3 + upit.faza) : upit.korak === 3 ? 1 : 2
export const ispravnaVeza = (s: string) => /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(s.trim()) || /^[+\d][\d\s/().-]*$/.test(s.trim()) && s.replace(/\D/g, '').length >= 6
export const odgovoreno = (o: Odgovori) => [o.prostor >= 0, o.povrsina != null, o.faza >= 0, o.osecaj.length > 0, !!o.ime.trim() && ispravnaVeza(o.veza)]
/** Povrsina -> 0..1 duz puta zida: manji prostori imaju finiji korak. */
export const uPut = (m: number) => Math.log(m / NAJMANJE) / Math.log(NAJVISE / NAJMANJE)
export const izPuta = (t: number) => { const m = NAJMANJE * (NAJVISE / NAJMANJE) ** Math.min(1, Math.max(0, t)), k = m < 100 ? 1 : 5; return Math.round(m / k) * k }
const K = 'hos-upit'
/** Ime i kontakt se ne pamte, ostalo samo dok je kartica otvorena. */
export function citajUpit(): Odgovori { try { const o = JSON.parse(sessionStorage.getItem(K) ?? '{}'), br = (x: unknown, n: number) => Number.isInteger(x) && (x as number) >= 0 && (x as number) < n ? x as number : -1; return { ...PRAZNO, prostor: br(o.prostor, 4), faza: br(o.faza, 3), povrsina: o.povrsina >= 1 && o.povrsina <= 9999 ? Math.round(o.povrsina) : null, osecaj: Array.isArray(o.osecaj) ? o.osecaj.filter((x: unknown) => br(x, 4) >= 0) : [] } } catch { return PRAZNO } }
export function pamtiUpit({ prostor, povrsina, faza, osecaj }: Odgovori) { try { sessionStorage.setItem(K, JSON.stringify({ prostor, povrsina, faza, osecaj })) } catch {} }
/** Redovi pregleda; prazno = nije odgovoreno. */
export function redovi(t: T, o: Odgovori, paleta: string): [string, string][] {
  const L = [...o.osecaj].sort().map(i => t.osecaji[i]), os = L.length > 1 ? `${L.slice(0, -1).join(', ')} ${t.i} ${L[L.length - 1]}` : L[0] ?? '', veliko = (s: string) => s && s[0].toUpperCase() + s.slice(1).toLowerCase()
  return [[t.koraci[0][0], t.prostoriPregled[o.prostor] ?? ''], [t.koraci[1][0], o.povrsina ? `${o.povrsina} m²` : ''], [t.koraci[2][0], t.faze[o.faza] ?? ''], [t.koraci[3][1], veliko(os)], [t.materijali, veliko(paleta)], [t.koraci[4][0], [o.ime.trim(), o.veza.trim()].filter(Boolean).join(', ')]]
}
