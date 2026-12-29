import { tekst, type Jezik } from '@/data/tekst'
/**
 * Pet projekata istim redom kao tekst.*.radovi. Slike su PRIVREMENE (render, studio/projekti), dok ne stignu fotografije.
 * boja: stranica projekta. Svetlo sobe je isto za sve projekte (Scena.tsx, SVETLO).
 */
export const PROJEKTI: { slug: string; boja: string }[] = [
  { slug: 'alter-ego', boja: '#1A2129' },
  { slug: 'boys-room', boja: '#34505F' },
  { slug: 'porodicni-stan', boja: '#4A3A2B' },
  { slug: 'stan-beograd', boja: '#361804' },
  { slug: 'spavaca-soba', boja: '#3A2415' },
]
export const putProjekta = (j: Jezik, i: number) => (j === 'sr' ? '/projekti/' : '/en/projects/') + PROJEKTI[i].slug
/** redni broj projekta iz adrese, ili -1 */
export const izPutanje = (p: string | null) => { const m = p?.match(/^\/(?:projekti|en\/projects)\/([^/]+)/); return m ? PROJEKTI.findIndex(x => x.slug === m[1]) : -1 }
export const imeProjekta = (j: Jezik, i: number) => tekst[j].radovi[i].ime
