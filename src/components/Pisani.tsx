import { pisani } from '@/data/pisani'
import type { Jezik } from '@/data/tekst'
/** Naslov „Skica postaje naslov“ (izbor 29. 12. 2026.): prve reci su samo crtez sa pomocnim linijama, poslednja rec prvog reda je srafirana,
    a drugi red se puni sleva nadesno dok ne postane gotova. Bez skripte je ceo u zavrsnom stanju; u uvodu ga Kuca.tsx iscrta, pa popuni. */
export function Pisani({ j }: { j: Jezik }) {
  const { okvir: o, slova, xh, vv, red, krug: [kx, ky, kr], prvi } = pisani[j], d = o[2], n1 = slova.filter(s => s.y < red * .4).length
  return <svg className="pis" viewBox={o.join(' ')} style={{ width: `calc(var(--f)*${o[2] / 1000})` }} aria-hidden="true">
    <defs>
      <linearGradient id="pis-puna" gradientUnits="userSpaceOnUse" x1="0" x2={d}><stop offset="0" stopOpacity=".16" /><stop offset=".34" stopOpacity=".42" /><stop offset=".62" /></linearGradient>
      <linearGradient id="pis-rub" gradientUnits="userSpaceOnUse" x1="0" x2={d}><stop offset=".45" /><stop className="kraj" offset=".66" stopOpacity="0" /></linearGradient>
      <linearGradient id="pis-vod" gradientUnits="userSpaceOnUse" x1="0" x2={d * 1.04}><stop offset="0" stopOpacity=".62" /><stop offset=".6" stopOpacity=".42" /><stop offset="1" stopOpacity="0" /></linearGradient>
      <pattern id="pis-sraf" patternUnits="userSpaceOnUse" width="52" height="52" patternTransform="rotate(38)"><rect width="21" height="52" /></pattern>
    </defs>
    {[0, -xh, -vv, red, red - xh].map(y => <path key={y} className="vodja" pathLength={1} d={`M-900 ${y}H${Math.round(d * 1.04)}`} />)}
    <circle className="vodja sestar" pathLength={1} cx={kx} cy={ky} r={kr} />
    {[kx - kr * .96, kx + kr * .96].map(x => <path key={x} className="vodja sestar" pathLength={1} d={`M${Math.round(x)} ${Math.round(ky - kr * 1.42)}V${Math.round(ky + kr * 1.42)}`} />)}
    {slova.map((s, i) => <path key={i} className={i < prvi ? 'sl crtez' : i < n1 ? 'sl sraf' : 'sl puna'} d={s.d} data-l={s.l} data-r={s.x + (i < n1 ? 0 : 500)} strokeDasharray={s.l} />)}
  </svg>
}
