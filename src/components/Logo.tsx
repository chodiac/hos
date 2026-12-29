import { H_PUT, STUB_PUT } from '@/lib/linija'
// PRIVREMENO: precrtano sa profilne slike. Zameniti vektorom studija.
export const D_STUB = 'M295 168H320Q347 168 347 196V319H322Q295 319 295 292Z'
export const O = 'M541 168C640 168 720 256 720 374S640 580 541 580 362 492 362 374 442 168 541 168ZM541 188C470 188 415 270 415 374S470 561 541 561 667 478 667 374 612 188 541 188Z'
export const Sl = 'M998 262C965 205 930 168 862 168 780 168 727 212 727 268 727 330 775 360 840 395 905 430 945 462 945 515 945 550 910 566 865 566 815 566 775 535 752 488L727 490C750 550 800 586 865 586 945 586 1000 540 1000 478 1000 420 955 390 890 355 820 318 783 295 783 250 783 210 815 187 862 187 905 187 940 215 972 265Z'
export function Logo({ opis }: { opis: string }) {
  return <svg viewBox="66 166 936 422" fill="currentColor" role="img" aria-label={opis}><path d={H_PUT} /><path d={STUB_PUT} /><path d={D_STUB} /><path fillRule="evenodd" d={O} /><path d={Sl} /></svg>
}
