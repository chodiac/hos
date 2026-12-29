// Putanja kamere. Koordinate su iz Blendera (x, y napred, z gore) da se slazu sa renderom.
import { CatmullRomCurve3, PerspectiveCamera, Vector3 } from 'three'
type K = { p: [number, number, number]; yaw: number; mm: number; shift: number }
// sirok ekran: 16:9 kadar rendera; uspravan: svoj put i sire vidno polje po visini
const SIROK: K[] = [
  { p: [.12, -1.25, 1.45], yaw: 0, mm: 30, shift: -.045 }, { p: [.62, .9, 1.46], yaw: -9, mm: 29, shift: -.048 }, { p: [1.42, 2.9, 1.45], yaw: -3, mm: 27, shift: -.052 },
  { p: [1.46, 4.55, 1.44], yaw: 8, mm: 25, shift: -.058 }, { p: [.72, 5.0, 1.41], yaw: 6, mm: 24, shift: -.065 }, { p: [-.95, 6.25, 1.46], yaw: 0, mm: 27, shift: -.015 } ] // poslednja stanica je tacno u osi platna i sofe (x = -.95)
const USPRAVAN: K[] = [
  { p: [.10, -1.55, 1.42], yaw: 0, mm: 24, shift: -.05 }, { p: [.8, 1.1, 1.44], yaw: -8, mm: 24, shift: -.05 }, { p: [1.48, 3.1, 1.44], yaw: 2, mm: 23, shift: -.05 },
  { p: [1.5, 4.5, 1.42], yaw: 18, mm: 22, shift: -.06 }, { p: [1.25, 4.9, 1.4], yaw: 23, mm: 21, shift: -.07 }, { p: [-.95, 5.35, 1.45], yaw: 0, mm: 28.8, shift: -.1364 } ]
const kriva = (k: K[]) => new CatmullRomCurve3(k.map(v => new Vector3(v.p[0], v.p[2], -v.p[1])), false, 'centripetal')
const C = [kriva(SIROK), kriva(USPRAVAN)], v = new Vector3()
const mek = (t: number) => t * t * (3 - 2 * t)
/** Platno na zidu dnevnog boravka, u metrima: x0, x1, z0, z1 i ravan y. */
export const PLATNO = { x0: -1.938, x1: .038, z0: 1.032, z1: 2.388, y: 10.362 }
const Pcx = (PLATNO.x0 + PLATNO.x1) / 2, Pcz = (PLATNO.z0 + PLATNO.z1) / 2
/** Biblioteka stoji iza platna: d = gde je njena nula u kuci (Blender x, y, z), p = stanica u njenim koordinatama. s = sirok, t = uspravan raspored. */
export const BIB = { s: { d: [-1.55, 6, .5], p: [0, 4.75, 1.42], mm: 27, shift: -.052 }, t: { d: [-2.07, 6, .5], p: [1.12, 5.15, 1.42], mm: 36, shift: -.085 } }
export const uspravno = (w: number, h: number) => w / h < .85
// na uzem ekranu vidno polje se siri dok ne stane i kamen desno od nise. Na sirokom je objektiv siri (.41) i vrh stuba (.2513 = tangens iz kamere) staje na visinu V, ispod gornje navigacije.
// Mesto kamere se ne menja: crtez biblioteke na papiru (studio/proces/bibcrtez.py) je nacrtan tacno odatle
function optikaBib(usp: boolean, asp: number): [number, number] { const b = usp ? BIB.t : BIB.s, hf = 18 / b.mm; if (usp) return [hf, 2 * b.shift]; const tan = asp > 16 / 9 ? Math.max(.729 / asp, .335) : Math.max(.41, .655 / asp), V = .745 - .055 * Math.min(1, Math.max(0, (asp - 1.9) / .45)); return [tan, Math.max(2 * b.shift * hf / tan, .2513 / tan - V)] }
// objektiv kljucnog kadra: pola vidnog polja po visini i pomeraj slike. 16:9 kadar kao object-fit: cover; uspravno: sirina senzora je visina
function optika(k: K, usp: boolean, asp: number, stanica: boolean): [number, number] {
  const hf = 18 / k.mm
  // pred platnom na telefonu platno uvek zauzima istu sirinu i pocinje na istoj visini ekrana
  if (stanica && usp) { const d = PLATNO.y - k.p[1], tan = .2315 * 5.012 / d / asp; return [tan, -(.675 - (PLATNO.z1 - k.p[2]) / d / tan)] }
  const tan = usp ? hf * .80 : asp > 16 / 9 ? hf / asp : hf * 9 / 16
  if (stanica && !usp) { const t2 = Math.max(tan, .475 / asp); return [t2, 2 * k.shift * hf / t2] }
  return [tan, 2 * k.shift * (usp ? 1.1 : hf / tan)]
}
/** s = put 0..1, ulaz = 0..1 ulazak kamere u platno (na kraju platno pokriva ceo ekran) */
export function kadar(cam: PerspectiveCamera, s: number, w: number, h: number, mx = 0, my = 0, ulaz = 0, bib = 0) {
  const usp = w / h < .85, k = usp ? USPRAVAN : SIROK, n = k.length - 1, t = Math.min(.99999, Math.max(0, s)), i = Math.floor(t * n), f = mek(t * n - i), a = k[i], b = k[i + 1], L = (x: number, y: number) => x + (y - x) * f
  C[usp ? 1 : 0].getPoint(t, v); let yaw = L(a.yaw, b.yaw) * Math.PI / 180; const asp = w / h
  let tan: number, sh: number
  if (i === n - 1) { const A = optika(a, usp, asp, false), B = optika(b, usp, asp, true); tan = L(A[0], B[0]); sh = L(A[1], B[1]); mx *= 1 - .7 * f; my *= 1 - .7 * f }
  else { const hf = 18 / L(a.mm, b.mm); tan = usp ? hf * .80 : asp > 16 / 9 ? hf / asp : hf * 9 / 16; sh = 2 * L(a.shift, b.shift) * (usp ? 1.1 : hf / tan) }
  if (ulaz > 0) { const d = .97 * Math.min((PLATNO.z1 - PLATNO.z0) / 2 / tan, (PLATNO.x1 - PLATNO.x0) / 2 / (tan * asp)), u = 1 - ulaz; mx *= u; my *= u; sh *= u; yaw *= u; v.set(v.x + (Pcx - v.x) * ulaz, v.y + (Pcz - v.y) * ulaz, v.z + (-(PLATNO.y - d) - v.z) * ulaz) }
  if (bib > 0) { const f = mek(bib), B = usp ? BIB.t : BIB.s, o = optikaBib(usp, asp), m = (x: number, y: number) => x + (y - x) * f; tan = m(tan, o[0]); sh = m(sh, o[1]); yaw *= 1 - f
    v.set(m(v.x, B.p[0] + B.d[0]), m(v.y, B.p[2] + B.d[2]), m(v.z, -(B.p[1] + B.d[1]))) }
  cam.position.set(v.x + mx * .05 * Math.cos(yaw), v.y + my * .02, v.z - mx * .05 * Math.sin(yaw)); cam.rotation.set(0, yaw - mx * .012, 0)
  cam.fov = 2 * Math.atan(tan) * 180 / Math.PI; cam.aspect = asp; cam.near = .05; cam.far = 60; cam.updateProjectionMatrix()
  cam.projectionMatrix.elements[9] = sh; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); cam.updateMatrixWorld(true)
}
const proba = new PerspectiveCamera(), q = new Vector3()
/** Gde je platno na ekranu kad kamera stane ispred njega (pikseli); po tome se namesta tekst pored slike. */
export function okvirPlatna(w: number, h: number) {
  kadar(proba, 1, w, h); const X = (x: number, z: number) => { q.set(x, z, -PLATNO.y).project(proba); return [(q.x + 1) / 2 * w, (1 - q.y) / 2 * h] }
  const [l, g] = X(PLATNO.x0, PLATNO.z1), [d, o] = X(PLATNO.x1, PLATNO.z0), [n] = X(1.24, 1.5); return { l, g, d, o, n }
}
/** Stub od devet uzoraka (Blender metri u biblioteci; isto je UZ u studio/materijali/soba.py). izvucen = koliko izabrani izadje iz stuba. */
export const STUB = { x0: 1.545, x1: 2.155, x1t: 2.095, vrh: 2.636, h: .21, korak: .232, grupa: .053, y: 9.588, izvucen: .05 }
/** Vrh i-tog uzorka, odozgo nadole. */
export const vrhUzorka = (i: number) => STUB.vrh - i * STUB.korak - Math.floor(i / 3) * STUB.grupa
/** Koliko je stub pomeren na ekranu jer kamera blago prati misa (pikseli); za toliko se pomere i dugmad. */
export function pomakStuba(cam: PerspectiveCamera, w: number, h: number) {
  const B = uspravno(w, h) ? BIB.t : BIB.s, t = (c: PerspectiveCamera) => { q.set(1.85 + B.d[0], 1.55 + B.d[2], -(STUB.y + B.d[1])).project(c); return [q.x * w / 2, -q.y * h / 2] }
  const a = t(cam); kadar(proba, 1, w, h, 0, 0, 0, 1); const b = t(proba); return [a[0] - b[0], a[1] - b[1]]
}
/** Gde su na ekranu ivica nise i stub uzoraka (pikseli); po tome stoje naslov i dugmad preko uzoraka. st = u stubu, sp = izvucen uzorak: l levo, w sirina, g vrh prvog, h visina, k korak, r razmak izmedju grupa. */
export function okvirBiblioteke(w: number, h: number) {
  const usp = uspravno(w, h), B = usp ? BIB.t : BIB.s; kadar(proba, 1, w, h, 0, 0, 0, 1)
  const X = (x: number, y: number, z: number) => { q.set(x + B.d[0], z + B.d[2], -(y + B.d[1])).project(proba); return [(q.x + 1) / 2 * w, (1 - q.y) / 2 * h] }
  const [nl, vr] = X(1.52, 9.6, 2.66), [nd] = X(2.18, 9.6, 2.24), o: Record<string, number> = { 'bi-nl': nl, 'bi-nd': nd, 'bi-vr': vr }
  for (const [ime, y] of [['st', STUB.y], ['sp', STUB.y - STUB.izvucen]] as const) { const [l, g] = X(STUB.x0, y, STUB.vrh), [d, dno] = X(usp ? STUB.x1t : STUB.x1, y, STUB.vrh - STUB.h), m = (dno - g) / STUB.h; Object.assign(o, { [ime + '-l']: l, [ime + '-w']: d - l, [ime + '-g']: g, [ime + '-h']: dno - g, [ime + '-k']: m * STUB.korak, [ime + '-r']: m * STUB.grupa }) }
  return o
}

/** Radni sto (Proces). Papir je u ravni z = 0, soba na njemu je 6 x 4,4 m. Kamera prvo stoji tacno iznad papira i vidi crtez biblioteke, pa se odmakne i nagne. obl = deo stola pokriven teksturom (OBL u studio/proces/pecenje.py), dek = sredina i velicina crteza biblioteke. */
type St = { x: number; y: number; d: number; el: number }
export const STO = {
  s: { obl: [-14, -7, 15, 15], hf: .36, dek: [-.1, 1.9], tg: [.8, -.62, .46], st: [{ x: -.1, y: 1.45, d: 22.8, el: 57 }, { x: .35, y: 1.75, d: 22.6, el: 50 }, { x: .45, y: 1.85, d: 21.8, el: 46 }] as St[] },
  t: { obl: [-7, -12, 13, 19], hf: .2118, dek: [3.05, 1.5], tg: [.44, -.62, .46], st: [{ x: 3.05, y: -.6, d: 20.5, el: 62 }, { x: 3.05, y: -.9, d: 20, el: 54 }, { x: 3.05, y: -.9, d: 20, el: 50 }] as St[] },
  /** odstojanje kamere od papira u trenutku prelaza */ iznad: 6 }
/** k = 0..5 koliko je koraka procesa zavrseno, od = 0 kamera iznad papira .. 1 na mestu */
export function kadarStola(cam: PerspectiveCamera, k: number, od: number, w: number, h: number, mx = 0, my = 0) {
  const usp = uspravno(w, h), S = usp ? STO.t : STO.s, asp = w / h, f = mek(Math.min(1, Math.max(0, od))), g = mek(Math.min(1, Math.max(0, k - 3))), e = mek(Math.min(1, Math.max(0, k - 4))), [A, B, C] = S.st, c = (n: keyof St) => { const x = A[n] + (B[n] - A[n]) * g; return x + (C[n] - x) * e }, L = (a: number, b: number) => a + (b - a) * f
  const [t0, s0] = optikaBib(usp, asp), tan = L(t0, usp ? S.hf / asp : Math.max(S.hf * 9 / 16, S.hf / asp)), sh = L(s0, 0), x = L(S.dek[0], c('x')), y = L(S.dek[1], c('y')), d = STO.iznad * (c('d') / STO.iznad) ** f, el = L(90, c('el')) * Math.PI / 180
  cam.position.set(x + mx * .3 * f, Math.sin(el) * d + my * .16 * f, -(y - Math.cos(el) * d)); cam.rotation.set(-el, 0, 0)
  if (f > .98) { v.set(x, 0, -y); cam.lookAt(v) }
  cam.fov = 2 * Math.atan(tan) * 180 / Math.PI; cam.aspect = asp; cam.near = 1; cam.far = 90; cam.updateProjectionMatrix(); cam.projectionMatrix.elements[9] = sh; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); cam.updateMatrixWorld(true)
}
/** Meko 0..1 izmedju a i b (isto kao f u studio/kontakt/film.py). */
export const meko = (u: number, a: number, b: number) => { const x = Math.min(1, Math.max(0, (u - a) / (b - a))); return x * x * x * (x * (6 * x - 15) + 10) }
/** Kontakt na sirokom ekranu (izbor 28. 12. 2026., „Uspravna kota“): sva tri pitanja jedno ispod drugog levo, soba desno od njih. g = vrh prvog pitanja, r = visina jednog reda, f = slovo pitanja, s = sirina leve strane sa kotom, l = leva ivica sobe, m = piksela u metru.
    null = uspravan, uzak ili nizak prozor: pitanja se smenjuju jedno po jedno. CSS iste mere cita kao --up-* (okvirSobe), a rezim kao data-upit="ceo". */
export function rasporedUpita(w: number, h: number) {
  if (uspravno(w, h) || w < 1200 || h < 600) return null
  const rub = Math.max(20, .032 * w), r = Math.min(.222 * h, .155 * w), f = Math.max(22, Math.min(.0245 * w, .2 * r)), s = .45 * w, l = rub + s + .042 * w
  return { g: Math.max(.15 * h, .5 * h - 1.6 * r), r, f, s, l, m: (w - rub - l) / 6.4 }
}
/** Kontakt: ista soba posle spustanja. Sirok: kamera pravo ispred preseka, 11 m od njega; telefon: odozgo pod 33 stepena, soba preko cele sirine. C = tacka u koju gleda, X i Y = gde je ona na ekranu. */
export function kadarSobe(w: number, h: number) {
  if (uspravno(w, h)) return { C: [3, 1.9, .9], d: 16, el: 33, tan: .245 * h / w, X: .5 * w, Y: Math.min(.557 * w, .42 * h) }
  const R = rasporedUpita(w, h); if (R) return { C: [3, 2, 1.2], d: 13.2, el: 0, tan: h / 2 / (R.m * 11), X: R.l + 3.2 * R.m, Y: R.g + 1.15 * R.f + .07 * R.r + 1.262 * R.m } // gornja ivica sobe = vrh prvih plocica
  const m = Math.min(.53125 * w, .944 * h) / 6.4; return { C: [3, 2, 1.2], d: 13.2, el: 0, tan: h / 2 / (m * 11), X: .602 * w, Y: .395 * h }
}
/** Kamera se spusti sa stola u sobu (Davidova odluka: "Kamera se spusti", soba ne menja velicinu). u = 0..1 */
export function kadarSpusta(cam: PerspectiveCamera, u: number, w: number, h: number, mx = 0, my = 0) {
  const S = uspravno(w, h) ? STO.t : STO.s, A = S.st[2], B = kadarSobe(w, h), asp = w / h, z = Math.min(1, u / .84), f = .5 * meko(u, 0, .84) + .5 * mek(z), L = (a: number, b: number) => a + (b - a) * f
  const t0 = S === STO.t ? S.hf / asp : Math.max(S.hf * 9 / 16, S.hf / asp), tan = 1 / L(1 / t0, 1 / B.tan), el = L(A.el, B.el) * Math.PI / 180, d = L(A.d, B.d)
  cam.position.set(L(A.x, B.C[0]) + mx * .3 * (1 - .5 * f), L(0, B.C[2]) + Math.sin(el) * d + my * .16 * (1 - .5 * f), -(L(A.y, B.C[1]) - Math.cos(el) * d)); v.set(L(A.x, B.C[0]), L(0, B.C[2]), -L(A.y, B.C[1])); cam.lookAt(v)
  cam.fov = 2 * Math.atan(tan) * 180 / Math.PI; cam.aspect = asp; cam.near = 1; cam.far = 90; cam.updateProjectionMatrix()
  cam.projectionMatrix.elements[8] = -f * (2 * B.X / w - 1); cam.projectionMatrix.elements[9] = f * (2 * B.Y / h - 1); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); cam.updateMatrixWorld(true)
}
/** Gde je soba na ekranu kad se kamera spusti (pikseli): leva, gornja, desna i donja ivica preseka i koliko je piksela metar; ru = odakle i dokle se vuce zid i na kojoj visini. */
export function okvirSobe(w: number, h: number) {
  const usp = uspravno(w, h); kadarSpusta(proba, 1, w, h); const X = (x: number, y: number, z: number) => { q.set(x, z, -y).project(proba); return [(q.x + 1) / 2 * w, (1 - q.y) / 2 * h] }
  const [l, g] = X(-.2, -.212, 2.462), [d] = X(6.2, -.212, 2.462), [, o] = X(6.2, -.212, -.2), m = (d - l) / 6.4, [, y] = X(3, -.212, usp ? .75 : 1.13), rub = Math.max(20, .032 * w), R = rasporedUpita(w, h)
  return { 'up-g': R?.g ?? 0, 'up-r': R?.r ?? 0, 'up-f': R?.f ?? 0, 'up-s': R?.s ?? 0, 'so-l': l, 'so-g': g, 'so-d': d, 'so-o': o, 'so-m': m, 'so-a': usp ? .5 * w : d + .03 * m, 'so-r': usp ? .42 * w : Math.min(w - rub - 24 - d, 2.4 * m), 'so-y': y }
}
/** Gde je crtez sobe na ekranu (pikseli): leva ivica i dno sa kotama; po tome stoji tekst. */
export function okvirStola(w: number, h: number) {
  const o = { 'pr-l': w, 'pr-o': 0 }
  for (const k of [3, 4, 5]) { kadarStola(proba, k, 1, w, h); for (const [x, y] of [[-.35, -1.25], [6.3, -1.25], [-.35, 4.6]]) { q.set(x, 0, -y).project(proba); o['pr-l'] = Math.min(o['pr-l'], (q.x + 1) / 2 * w); o['pr-o'] = Math.max(o['pr-o'], (1 - q.y) / 2 * h) } }
  return o
}
