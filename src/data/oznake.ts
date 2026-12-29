/**
 * Oznake na crtezu projekta: [sr, en, u, v, strana]. u, v = tacka na slici projekta (0..1), strana = ka kojoj ivici ekrana ide linija (l = crtez, d = gotov prostor), n = stoji nisko, na vrlo sirokom ekranu se sklanja.
 * Nazivi su iz docs/PROMPT.md, studio treba da ih potvrdi. opis = gornji levi ugao recenice, na praznom delu crteza.
 */
type Oznaka = [string, string, number, number, 'l' | 'd', 'n'?]
export const OZNAKE: { opis: [number, number]; L: Oznaka[] }[] = [
  { opis: [.24, .365], L: [['Svetleći okviri', 'Light frames', .287, .3, 'l', 'n'], ['Visoka ogledala', 'Tall mirrors', .868, .42, 'd'], ['Crna koža', 'Black leather', .876, .58, 'd']] },
  { opis: [.2, .06], L: [['Skriveno svetlo', 'Hidden light', .421, .4, 'l'], ['Krevet na sprat', 'Bunk bed', .163, .48, 'l'], ['Rebrasti panel', 'Ribbed panel', .405, .57, 'l']] },
  { opis: [.2, .1], L: [['Kuhinja i trpezarija', 'Kitchen and dining', .456, .44, 'l'], ['Krem sofa', 'Cream sofa', .182, .608, 'l', 'n']] },
  { opis: [.2, .1], L: [['Topao kamen', 'Warm stone', .2, .4, 'l'], ['Osvetljene niše', 'Lit niches', .664, .36, 'd'], ['Orah', 'Walnut', .85, .48, 'd'], ['Pleteni naslon', 'Woven backrest', .81, .66, 'd', 'n']] },
  { opis: [.294, .27], L: [['Mermerna polica', 'Marble shelf', .163, .429, 'l'], ['Ćilibarno staklo', 'Amber glass', .276, .5, 'l'], ['Tapacirani paneli', 'Upholstered panels', .241, .575, 'l'], ['Hrast', 'Oak', .856, .58, 'd']] },
]
export const RUCKA = { sr: ['Granica između crteža i gotovog prostora', 'crteža'], en: ['Border between the drawing and the finished room', 'drawing'] } as const
/** Svi projekti kao spil kartica, ispod stranice projekta (Spil.tsx) */
export const SPIL = {
  sr: { naslov: 'Projekti', napomena: 'Slike su privremene, nisu fotografije projekata', vrh: 'Vratite se na vrh' },
  en: { naslov: 'Projects', napomena: 'Images are temporary, not project photographs', vrh: 'Back to top' },
}
