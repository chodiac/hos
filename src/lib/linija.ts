// Neprekinuta linija slova H i profil stolice: isti broj temena, pa jedno prelazi u drugo.
type T = [number, number, number]
export function rpoly(p: T[], n = 12): [number, number][] {
  const out: [number, number][] = []
  p.forEach(([x, y, r], i) => {
    const A = p[(i + p.length - 1) % p.length], B = p[(i + 1) % p.length]; let ax = A[0] - x, ay = A[1] - y, bx = B[0] - x, by = B[1] - y
    const la = Math.hypot(ax, ay), lb = Math.hypot(bx, by); ax /= la; ay /= la; bx /= lb; by /= lb
    const g = Math.acos(ax * bx + ay * by), d = r / Math.tan(g / 2), k = r / Math.sin(g / 2), m = Math.hypot(ax + bx, ay + by)
    const cx = x + (ax + bx) / m * k, cy = y + (ay + by) / m * k, a0 = Math.atan2(y + ay * d - cy, x + ax * d - cx), a1 = Math.atan2(y + by * d - cy, x + bx * d - cx)
    let da = (a1 - a0) % (2 * Math.PI); if (da > Math.PI) da -= 2 * Math.PI; if (da < -Math.PI) da += 2 * Math.PI
    for (let j = 0; j <= n; j++) out.push([cx + r * Math.cos(a0 + da * j / n), cy + r * Math.sin(a0 + da * j / n)])
  })
  return out
}
// logo, jedinice privremenog SVG-a (viewBox 66 166 936 422)
export const H_LINIJA = rpoly([[67, 386, 27], [295, 386, 34], [295, 580, 3], [347, 580, 27], [347, 360, 29], [121, 360, 33], [121, 168, 3], [67, 168, 27]])
export const H_STUB = rpoly([[67, 580, 27], [121, 580, 3], [121, 428, 28], [67, 428, 3]])
const D = .62, t = .072, s = .044, zs = .45, V = .92, nag = (p: [number, number][]) => p.map(([x, z]) => [x - Math.max(0, z - zs) * .1, z] as [number, number])
export const S_LINIJA = nag(rpoly([[0, zs - s, .058], [D - t, zs - s, .04], [D - t, 0, .004], [D, 0, .022], [D, zs, .058], [t, zs, .05], [t, V, .006], [0, V, .03]]))
export const S_STUB = rpoly([[0, .006, .016], [t, .006, .004], [t, zs - s - .055, .026], [0, zs - s - .055, .004]])
const R = 5 * Math.PI / 180, X = -.5, Y = 3.38
/** lokalne koordinate stolice (dubina, sirina, visina) -> three */
export const stolica = (x: number, y: number, z: number): [number, number, number] => { const u = x - D / 2; return [X + u * Math.cos(R) - y * Math.sin(R), z, -(Y + u * Math.sin(R) + y * Math.cos(R))] }
export const NOGA: [number, number, number] = [X, 0, -Y]
const put = (p: [number, number][]) => 'M' + p.map(q => q.map(v => +v.toFixed(1)).join(' ')).join('L') + 'Z'
export const H_PUT = put(H_LINIJA), STUB_PUT = put(H_STUB)
