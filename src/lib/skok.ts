/** Preskakanje sekcija iz navigacije (zahtev 28. 12. 2026.): kamera ne prolazi kroz kucu, nego se odrediste nacrta linijom na tamnom papiru, pa ga talas pretvori u prostor.
    Isti postupak kao slika na platnu (PLATNO u sejderi.ts), samo preko celog ekrana. Crtez se ne ucitava: nastaje od ivica iz dubine scene, pa se na svakom ekranu poklapa sa prostorom. */
export type Treba = 'kuca' | 'platno' | 'biblioteka' | 'sto' | 'soba'
export type Skok = { treba: Treba; /** premesti skrol i ciljeve kamere na odrediste, odmah */ primeni: () => void; /** dogadjaji za stranu: natpisi se vrate pre kraja talasa */ natpisi: () => void; kraj: () => void; /** nema starog kadra, krece se od praznog papira */ prazno?: boolean
  /** koliko je papir prekrio stari kadar 0..1; koliko je nacrtano i popunjeno 0..1; cekaj = odrediste jos nije ucitano */ p: number; t: number; f: 'pocetak' | 'papir' | 'crta'; ceka: number; vraceni?: boolean }
export const skok = { sad: null as Skok | null, sledeci: null as Skok | null }
/** tajno = traje dok se ne nacrta i popuni, u sekundama */
export const TRAJE = 2.1, NAJDUZE = 15
export function skoci(x: Pick<Skok, 'treba' | 'primeni' | 'natpisi' | 'kraj' | 'prazno'>) {
  const n: Skok = { ...x, p: 0, t: 0, f: 'pocetak', ceka: 0 }, s = skok.sad
  if (!s) skok.sad = n; else if (s.f === 'crta') skok.sledeci = n; else Object.assign(s, { treba: x.treba, primeni: x.primeni, ceka: 0 }) // dok papir jos ceka, odrediste moze da se promeni
}
