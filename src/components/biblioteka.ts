import * as THREE from 'three'
import type { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import svetlo from '@/data/svetlobib.json'
import { BIB, STUB, vrhUzorka } from '@/lib/kadar'
import { MATERIJALI, POVRSINE, soba, type Izbor } from '@/lib/materijali'
import * as S from '@/lib/sejderi'

type U = Record<string, THREE.IUniform>
type Ras = 's' | 't'
/** Sitan reljef po materijalu (sejderi.ts, detalj): malter, plis, lan, bukle; ostali ga nemaju. */
const RELJEF: Record<string, number> = { zid_malter: 0, tekstil_plis: 1, tekstil_lan: 2, tekstil_bukle: 3 }
type Tex = { a: THREE.Texture; d: THREE.Texture; m: number }
const M = svetlo as unknown as Record<string, { dan: number }>
// svetlo je peceno za ekspoziciju 1.15, a tablica boja kuce je za 1.45
const JACINA = 2 ** (1.15 - 1.45)
/** Dokle talas mora da stigne i koliko traje, po povrsini. */
const DOMET = [6.2, 6.2, 2.1], TRAJE = [1.7, 1.7, 1.2]
const SREDINA: Record<Ras, [number, number, number][]> = { s: [[-1.9, 9.58, 1.6], [2.8, 9.58, 1.5], [-.35, 7.95, .5]], t: [[.75, 9.58, 1.7], [2.35, 9.04, .34], [.95, 8.08, .5]] }

export class Biblioteka {
  grupa = new THREE.Group(); ras: Ras | null = null; spremna = false
  private z: U; private mats: THREE.ShaderMaterial[] = []; private mreze: THREE.Mesh[] = []; private tex = new Map<string, Promise<Tex>>()
  private sad: Izbor = [0, 0, 0]; private talas = [-1, -1, -1]; private ceka: ({ i: number; p: THREE.Vector3 } | null)[] = [null, null, null]
  private zrak = new THREE.Raycaster(); private broj = 0; private ist = new Array<number>(9).fill(0)
  constructor(z: U, private kamen: THREE.IUniform, private o: { gl: THREE.WebGLRenderer; gltf: GLTFLoader; tekstura: (put: string, boja: boolean) => Promise<THREE.Texture>; slabo: boolean; budi: () => void }) {
    // biblioteka ima svoje stalno svetlo; projekat na platnu ga ne menja
    this.z = { ...z, uDan: { value: new THREE.Vector3(JACINA, JACINA, JACINA) }, uNise: { value: new THREE.Vector3(1, 1, 1) }, uNoc: { value: 0 }, uTalas: { value: 99 }, uLin: { value: 99 }, uRupa: { value: 0 }, uRub: { value: 0 }, uOdsjaj: { value: 0 }, uLod: { value: 4 } }
    this.grupa.visible = false
  }
  private put = (n: string, w: string) => { const r = w === 'alb' && n.startsWith('zid') ? 's' : this.ras, q = this.o.slabo ? 'sd' : 'hd'; return `/3d/${q}/bib/${r}_${n}_${w}.${w === 'alb' && !/malter|ljuska|orah|uzorci|tekstil|stvari/.test(n) ? 'ktx2' : 'webp'}` }
  private par(n: string) { let p = this.tex.get(n); if (!p) { p = Promise.all([this.o.tekstura(this.put(n, 'alb'), true), this.o.tekstura(this.put(n, 'dan'), false)]).then(([a, d]) => ({ a, d, m: M[`${this.ras}_${n}`].dan })); p.catch(() => this.tex.delete(n)); this.tex.set(n, p) } return p }
  private ime = (g: number, i: number) => `${POVRSINE[g]}_${MATERIJALI[g][i]}`

  /** Ucita raspored za ovaj oblik ekrana. Prvo ono sto se vidi, ostali materijali tiho posle. */
  async ucitaj(ras: Ras) {
    if (this.ras === ras) return; const broj = ++this.broj; this.isprazni(); this.ras = ras
    const crna = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); crna.needsUpdate = true
    this.sad = [...soba.izbor]; const zivo = () => broj === this.broj
    const [g, pod, lj, st, uz, ...pov] = await Promise.all([this.o.gltf.loadAsync(`/3d/bib_${ras}.glb`), this.o.tekstura(this.put('podsv', 'dan'), false), this.par('ljuska'), this.par('stvari'), this.par('uzorci'), ...this.sad.map((i, k) => this.par(this.ime(k, i)))]); if (!zivo()) return
    const B = BIB[ras], [dx, dy, dz] = B.d, L = { tL: { value: crna }, mL: { value: 1 } }
    const mat = (n: string, f: string, u: U, x: THREE.ShaderMaterialParameters = {}) => { const m = new THREE.ShaderMaterial({ name: 'bib-' + n, vertexShader: S.VERT, fragmentShader: f, uniforms: { ...this.z, ...u }, toneMapped: false, ...x }); this.mats.push(m); return m }
    g.scene.updateMatrixWorld(true)
    g.scene.traverse(o => { const m = o as THREE.Mesh; if (!m.isMesh) return; const n = (m.name || m.parent!.name).replace(/[._]?\d+$/, ''), k = (POVRSINE as readonly string[]).indexOf(n)
      if (k >= 0) { const t = pov[k]; m.material = mat(n, S.B_MAT, { tA: { value: t.a }, tD: { value: t.d }, mD: { value: t.m }, tA2: { value: t.a }, tD2: { value: t.d }, mD2: { value: t.m }, uDt: { value: RELJEF[this.ime(k, this.sad[k])] ?? -1 }, uDt2: { value: -1 }, uR: { value: 0 }, uPog: { value: new THREE.Vector3() } }); this.mreze[k] = m }
      else if (n === 'pod') { m.material = mat(n, S.B_POD, { ...L, tA: this.kamen, tD: { value: pod }, mD: { value: M[`${ras}_podsv`].dan }, uPom: { value: new THREE.Vector2(dx, dy) }, uOkvir: { value: new THREE.Vector4(-3.4, 4.4, 3.6, 10.6) } }); m.userData.pod = true }
      else if (n === 'uzorci') m.material = mat(n, S.B_UZORCI, { tA: { value: uz.a }, tD: { value: uz.d }, mD: { value: uz.m }, uIst: { value: this.ist }, uVrh: { value: Array.from({ length: 9 }, (_, i) => vrhUzorka(i)) }, uH: { value: STUB.h }, uBaza: { value: dz }, uPut: { value: STUB.izvucen } }, { vertexShader: S.B_UZORCI_V })
      else if (n === 'svetla') m.material = mat(n, S.B_SVETLA, {})
      else { const t = n === 'ljuska' ? lj : st; m.material = mat(n, S.B_POVRS, { ...L, tA: { value: t.a }, tD: { value: t.d }, mD: { value: t.m } }, n === 'stvari' ? { side: THREE.DoubleSide } : {}) } })
    this.grupa.position.set(dx, dz, -dy); this.grupa.add(g.scene); this.grupa.updateMatrixWorld(true)
    for (const t of [pod, lj.a, lj.d, st.a, st.d, uz.a, uz.d, ...pov.flatMap(p => [p.a, p.d])]) { this.o.gl.initTexture(t); await new Promise(r => setTimeout(r, 0)); if (!zivo()) return }
    this.spremna = true; soba.izbor.forEach((i, k) => { if (i !== this.sad[k]) this.pokazi(k, i) }); this.o.budi()
    void this.ostali(zivo)
  }
  private async ostali(zivo: () => boolean) {
    for (let k = 0; k < 3; k++) for (let i = 0; i < 3; i++) { if (!zivo()) return; try { const t = await this.par(this.ime(k, i)); if (zivo()) { this.o.gl.initTexture(t.a); this.o.gl.initTexture(t.d) } } catch {} }
    if (zivo()) document.documentElement.dataset.bib = 'sve'
  }
  /** Novi materijal na povrsini k, talas krece od tacke p (svet) ili od sredine onog sto se vidi. */
  pokazi(k: number, i: number, p?: [number, number, number]) {
    if (!this.spremna || !this.ras) return; const B = BIB[this.ras], c = SREDINA[this.ras][k]
    this.ceka[k] = { i, p: p ? new THREE.Vector3(...p) : new THREE.Vector3(c[0] + B.d[0], c[2] + B.d[2], -(c[1] + B.d[1])) }; const moj = this.ceka[k]
    void this.par(this.ime(k, i)).then(t => { if (this.ceka[k] !== moj || !this.mreze[k]) return; this.ceka[k] = null
      const u = (this.mreze[k].material as THREE.ShaderMaterial).uniforms; if (this.talas[k] >= 0) this.zavrsi(k)
      if (i === this.sad[k]) return
      u.tA2.value = t.a; u.tD2.value = t.d; u.mD2.value = t.m; u.uDt2.value = RELJEF[this.ime(k, i)] ?? -1; u.uPog.value.copy(moj!.p); this.sad[k] = i; this.talas[k] = matchMedia('(prefers-reduced-motion: reduce)').matches ? .999 : 0; this.o.budi() }).catch(() => {})
  }
  private zavrsi(k: number) { const u = (this.mreze[k].material as THREE.ShaderMaterial).uniforms; u.tA.value = u.tA2.value; u.tD.value = u.tD2.value; u.mD.value = u.mD2.value; u.uDt.value = u.uDt2.value; u.uR.value = 0; this.talas[k] = -1 }
  /** Kamen biblioteke je mat: odsjaj je mekši i slabiji nego u dnevnom boravku. */
  odsjaj(ima: boolean, lod: number) { this.z.uOdsjaj.value = ima ? .55 : 0; this.z.uLod.value = lod + 1.7 }
  /** @returns da li se nesto jos krece */
  korak(dt: number) { let zivo = false
    if (this.spremna) for (let i = 0; i < 9; i++) { const c = soba.izbor[Math.floor(i / 3)] === i % 3 ? 1 : soba.nad === i ? .4 : 0, r = c - this.ist[i]; if (!r) continue; zivo = true; this.ist[i] = Math.abs(r) < .004 ? c : this.ist[i] + r * (1 - Math.exp(-dt * 7)) }
    for (let k = 0; k < 3; k++) { if (this.talas[k] < 0) continue; zivo = true; const t = this.talas[k] = Math.min(1, this.talas[k] + dt / TRAJE[k]); if (t === 1) { this.zavrsi(k); continue }
      (this.mreze[k].material as THREE.ShaderMaterial).uniforms.uR.value = .02 + DOMET[k] * (this.ras === 't' && k === 0 ? .58 : 1) * (t * .45 + t * t * .55) }
    return zivo }
  /** Koja povrsina je pod prstom (x, y od -1 do 1). Stvari ispred povrsine je zaklanjaju. */
  pogodi(x: number, y: number, cam: THREE.Camera) {
    if (!this.spremna) return null; this.zrak.setFromCamera(new THREE.Vector2(x, y), cam); const h = this.zrak.intersectObjects(this.grupa.children, true)[0]; if (!h) return null
    const k = this.mreze.indexOf(h.object as THREE.Mesh); return k < 0 ? null : { k, p: h.point.toArray() as [number, number, number] } }
  private isprazni() { this.spremna = false; this.grupa.clear(); for (const m of this.mats) m.dispose(); this.mats = []; this.mreze = []; this.talas = [-1, -1, -1]; this.ceka = [null, null, null]; for (const p of this.tex.values()) void p.then(t => { t.a.dispose(); t.d.dispose() }, () => {}); this.tex.clear() }
  unisti() { this.broj++; this.isprazni(); this.ras = null }
}
