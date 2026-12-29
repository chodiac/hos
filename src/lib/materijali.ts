/** Povrsine biblioteke i njihovi materijali. Redosled je isti u src/data/tekst.ts (mat). */
export const POVRSINE = ['zid', 'kamen', 'tekstil'] as const
export const MATERIJALI = [['orah', 'malter', 'hrast'], ['travertin', 'braon', 'mermer'], ['plis', 'bukle', 'lan']] as const
export type Izbor = [number, number, number]
const K = 'hos-paleta'
/** Paleta se pamti samo u pregledacu posetioca, kao "orah,travertin,plis". */
export function citajPaletu(): Izbor | null { try { const s = localStorage.getItem(K)?.split(','); if (!s) return null; const i = MATERIJALI.map((m, g) => (m as readonly string[]).indexOf(s[g])); return i.every(x => x >= 0) ? i as Izbor : null } catch { return null } }
export function pamtiPaletu(i: Izbor) { try { localStorage.setItem(K, i.map((x, g) => MATERIJALI[g][x]).join()) } catch {} }
export const imePalete = (nazivi: readonly (readonly string[])[], i: Izbor) => i.map((x, g) => { const s = nazivi[g][x]; return s[0].toLowerCase() + s.slice(1) }).join(', ')
/** Dogovor izmedju natpisa i 3D sobe. */
export const soba = {
  izbor: [0, 0, 0] as Izbor, sprema: false,
  /** 3D: pokazi materijal; tacka = mesto dodira u prostoru, bez nje talas krece iz sredine vidljivog dela */
  pokazi: (() => {}) as (g: number, i: number, tacka?: [number, number, number]) => void,
  /** 3D: uzorak pod misem ili fokusom malo izadje iz stuba (redni broj 0..8, -1 = nijedan) */
  nad: -1, budi: () => {},
  /** natpisi: posetilac je dotakao povrsinu u sobi */
  dodir: (() => {}) as (g: number, tacka: [number, number, number]) => void,
}
