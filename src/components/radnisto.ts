import * as THREE from 'three'
import type { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import svetloSobe from '@/data/svetlokontakt.json'
import svetlo from '@/data/svetlosto.json'
import { kadarSobe, kadarSpusta, kadarStola, meko, STO, uspravno } from '@/lib/kadar'
import { MATERIJALI, soba, type Izbor } from '@/lib/materijali'
import * as S from '@/lib/sejderiSto'

type U = Record<string, THREE.IUniform>
type Ras = 's' | 't'
type Potez = [number, number, number, number, number[]]
type Nacrt = { skica: Potez[]; osnova_s: Potez[]; osnova_t: Potez[]; zidovi: number[][]; put: [number, number, number][] }
const M = svetlo as unknown as Record<string, { dan?: number; led?: number }>
const MK = svetloSobe as unknown as Record<string, { dan?: number; led: number; sun: number }> & { sto: Record<string, number>; linije: Record<Ras, [number, number, number, number]> }
/** Delovi skoljke sobe (studio/kontakt/pecenje.py), redom kao uDeo u sejderu. */
const DELOVI = ['sk_st', 'sk_le', 'sk_de', 'sk_pl', 'sk_gr', 'sk_dn', 'sk_do'], NAMESTAJ = ['pod', 'zid', 'klupa_a', 'klupa_b', 'fotelje', 'stvari']
const VRSTA: Record<string, number> = { ljuska: 0, klupa_a: 1, pod: 2, zid: 3, klupa_b: 4, fotelje: 4, stvari: 4, uz0: 5, uz1: 5, uz2: 5, olovka: 5 }
/** Koji materijal iz palete nosi koji komad: 0 zid, 1 kamen, 2 tekstil. */
const PALETA: Record<string, number> = { zid: 0, uz0: 0, klupa_a: 1, klupa_b: 1, uz1: 1, fotelje: 2, uz2: 2 }
/** Uzorci na papiru: x, y, z, ugao, pola sirine, pola visine, debljina (UZ u studio/proces/pecenje.py), pa gde odu kad soba krene da raste. */
const UZ = [{ p: [1.75, 2.95, 0], r: 12, d: [.75, 1.1, .13], u: [1.1, 3.8, 1.3] }, { p: [3.15, 2.55, 0], r: -8, d: [1, .75, .16], u: [2.6, 3.75, .55] }, { p: [4.45, 3, .12], r: 18, d: [.6, .6, .16], u: [4.45, 1.75, .1] }]
const MIR: Record<Ras, [number, number, number, number]> = { s: [-5.4, 6.75, .08, 4], t: [.5, 8.35, .08, 3] }
const od01 = (x: number, a = 0, b = 1) => Math.min(1, Math.max(0, (x - a) / (b - a))), mek = (t: number) => t * t * (3 - 2 * t), RAD = Math.PI / 180, V3 = new THREE.Vector3()

/** Papir na radnom stolu: olovka nacrta sobu, crtez se ispravi, padnu uzorci, pa soba izraste iz papira. Svoja scena, crta se umesto biblioteke. */
export class RadniSto {
  scena = new THREE.Scene(); cam = new THREE.PerspectiveCamera(); ras: Ras | null = null; spremna = false; /** ucitana je i soba za Kontakt, kamera moze da se spusti */ soba = false; /** ucitana su i ostala stanja sobe (dan, gradnja, renoviranje, crtez) */ stanja = false; private st = { a: 0, b: 0, t: 1, ve: 0, x: 1, z: .15 }; private pn = new Map<string, Promise<THREE.Texture>>()
  private z: U; private mats: THREE.ShaderMaterial[] = []; private po: Record<string, THREE.ShaderMaterial> = {}; private drz: Record<string, THREE.Group> = {}; private tex: THREE.Texture[] = []; private pal = new Map<string, Promise<THREE.Texture[]>>(); private kljuc = ''; private broj = 0; private put: Nacrt['put'] = []; private uT1: THREE.IUniform = { value: 0 }; private uT2: THREE.IUniform = { value: 0 }; private uB1: THREE.IUniform = { value: 1 }; private uB2: THREE.IUniform = { value: 1 }
  private deo: Record<string, THREE.Mesh> = {}; private deoS: Record<string, THREE.Mesh> = {}; private pk = new Map<string, Promise<THREE.Texture>>()
  constructor(lut: THREE.IUniform, private o: { gl: THREE.WebGLRenderer; gltf: GLTFLoader; tekstura: (put: string, boja: boolean) => Promise<THREE.Texture>; slabo: boolean; budi: () => void }) {
    this.z = { uTc: { value: new THREE.Vector3(0, 0, 1) }, uTr: { value: 0 }, uStA: { value: 0 }, uStB: { value: 0 }, uVe: { value: 0 }, uTel: { value: 0 }, lut, uVece: { value: 0 }, uSoba: { value: 0 }, uG: { value: 0 }, uG2: { value: 0 }, uEkran: { value: new THREE.Vector2(1, 1) }, uTan: { value: .2 }, uObl: { value: new THREE.Vector4() }, uM: { value: new THREE.Vector3(1, 1, 1) }, uSpust: { value: 0 }, uZid: { value: 0 }, uKraj: { value: 0 }, uK: { value: 0 }, uDiz: { value: 0 }, uPlaf: { value: 0 }, uMal: { value: 0 }, uM4: { value: 1 }, tS4: { value: null }, tA: { value: null }, tS1: { value: null }, tS2: { value: null }, tS3: { value: null }, uOl1: { value: new THREE.Vector3(0, 99, 0) }, uOl2: { value: new THREE.Vector3(1, 99, 0) }, uUz: { value: UZ.map(() => new THREE.Vector4()) }, uUd: { value: UZ.map(() => new THREE.Vector4()) } }
  }
  private t = async (n: string, boja: boolean) => { const t = await this.o.tekstura(`/3d/${this.o.slabo ? 'sd' : 'hd'}/${n}.webp`, boja); return t }
  private ime = (n: string, i: Izbor) => n in PALETA ? `${n}_${MATERIJALI[PALETA[n]][i[PALETA[n]]]}` : n
  /** boja, dnevno i vecernje svetlo jednog komada; ko nema jedno od dva svetla koristi drugo */
  private par(f: string) { let p = this.pal.get(f); if (!p) { const m = M[f]; p = Promise.all([this.t(`sto/${f}_alb`, true), ...(['dan', 'led'] as const).filter(w => m[w]).map(w => this.t(`sto/${f}_${w}`, false))]); p.catch(() => this.pal.delete(f)); this.pal.set(f, p) } return p }
  private stavi(n: string, f: string, [a, x, y]: THREE.Texture[]) { const u = this.po[n].uniforms, m = M[f]; u.tB.value = a; u.tD.value = x; u.tL.value = y ?? x; u.mD.value = m.dan ?? m.led; u.mL.value = m.led ?? m.dan }
  /** svetlo istog komada u zatvorenoj sobi; na telefonu je soba bez plafona, pa ostaje svetlo sa stola */
  private uSobi(f: string) { let p = this.pk.get(f); if (!p) { p = this.t(`kontakt/${f}_led`, false); p.catch(() => this.pk.delete(f)); this.pk.set(f, p) } return p }
  private staviSobu(n: string, f: string, t: THREE.Texture) { const u = this.po[n].uniforms; u.tK.value = t; u.mK.value = MK[f].led }

  /** dnevno svetlo istog komada u sobi (cetvrto pitanje) */
  private uDanu(f: string) { let p = this.pn.get(f); if (!p) { p = this.t(`kontakt/${f}_sun`, false); p.catch(() => this.pn.delete(f)); this.pn.set(f, p) } return p }
  private staviDan(n: string, f: string, t: THREE.Texture) { const u = this.po[n].uniforms; u.tN.value = t; u.mN.value = MK[f].sun }

  async ucitaj(ras: Ras) {
    if (this.ras === ras) return; const broj = ++this.broj; this.isprazni(); this.ras = ras; const zivo = () => broj === this.broj, izb = [...soba.izbor] as Izbor
    const imena = Object.keys(VRSTA)
    const [g, nac, dekor, alb, s1, s2, s3, ...pov] = await Promise.all([this.o.gltf.loadAsync('/3d/sto.glb'), fetch('/3d/nacrt.json').then(r => { if (!r.ok) throw new Error('nacrt'); return r.json() as Promise<Nacrt> }), this.t(`bib/${ras}_crtez`, false), this.t(`sto/${ras}_alb`, true), ...(['A', 'B', 'C'] as const).map(w => this.t(`sto/${ras}_${w}`, false)), ...imena.map(n => this.par(this.ime(n, izb)))] as const) as unknown as [{ scene: THREE.Group }, Nacrt, THREE.Texture, THREE.Texture, THREE.Texture, THREE.Texture, THREE.Texture, ...THREE.Texture[][]]
    if (!zivo()) return
    const z = this.z, D = STO[ras], [x0, y0, x1, y1] = D.obl, m = M['sto_' + ras] as unknown as { A: number; B: number; C: number }; this.tex = [dekor, alb, s1, s2, s3]
    z.tA.value = alb; z.tS1.value = s1; z.tS2.value = s2; z.tS3.value = s3; z.uM.value.set(m.A, m.B, m.C); z.uObl.value.set(x0, y0, x1, y1)
    const mat = (n: string, v: string, f: string, u: U = {}, x: THREE.ShaderMaterialParameters = {}) => { const q = new THREE.ShaderMaterial({ name: 'sto-' + n, vertexShader: v, fragmentShader: f, uniforms: { ...this.z, ...u }, toneMapped: false, ...x }); this.mats.push(q); return q }
    const [tx, t0, t1] = D.tg, I = STO.iznad, ploca = new THREE.Mesh(new THREE.PlaneGeometry(60, 60).rotateX(-Math.PI / 2), mat('papir', S.STO_V, S.STO_F, { tDek: { value: dekor }, uDek: { value: new THREE.Vector4(D.dek[0], D.dek[1] + (t0 + t1) / 2 * I, 2 * tx * I, (t1 - t0) * I) }, uDekJ: { value: 1 }, uPrelaz: { value: 0 }, tSir: { value: null }, uMs: { value: 1 } })); ploca.frustumCulled = false; this.po.papir = ploca.material; this.scena.add(ploca)
    for (const [n, L, uT, uB] of [['skica', nac.skica, this.uT1, this.uB1], ['osnova', nac[`osnova_${ras}`], this.uT2, this.uB2]] as const) { const q = new THREE.Mesh(trake(L), mat(n, S.POTEZ_V, S.POTEZ_F, { uT, uBled: uB }, { transparent: true, depthWrite: false, side: THREE.DoubleSide })); q.frustumCulled = false; q.renderOrder = 2; this.scena.add(q) }
    { const tri: number[] = [], poz: number[] = []; for (const p of nac.zidovi) { const P = p.reduce<THREE.Vector2[]>((a, v, i) => (i % 2 ? a : [...a, new THREE.Vector2(v / 1000, p[i + 1] / 1000)]), []), b = poz.length / 3; for (const q of P) poz.push(q.x, .003, -q.y); for (const f of THREE.ShapeUtils.triangulateShape(P, [])) tri.push(...f.map(i => i + b)) }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(poz, 3)); g.setIndex(tri); const q = new THREE.Mesh(g, mat('ispuna', S.STO_V.replace('vUv=uv;', 'vUv=vec2(0.);'), S.ISPUNA_F, { uT: this.uT2, uBled: this.uB2 }, { transparent: true, depthWrite: false, side: THREE.DoubleSide })); q.frustumCulled = false; q.renderOrder = 1; this.scena.add(q) }
    const cvor: THREE.Mesh[] = []; g.scene.updateMatrixWorld(true); g.scene.traverse(o => { if ((o as THREE.Mesh).isMesh) cvor.push(o as THREE.Mesh) })
    for (const q of cvor) { const n = [q.name, q.parent?.name ?? ''].find(x => x in VRSTA)!, h = this.drz[n] = new THREE.Group(); this.po[n] = q.material = mat(n, S.SOBA_V, S.SOBA_F, { uVrsta: { value: VRSTA[n] }, tB: { value: null }, tD: { value: null }, tL: { value: null }, tK: { value: null }, mK: { value: 1 }, tN: { value: null }, mN: { value: 1 }, tG: { value: null }, mG: { value: 1 }, mD: { value: 1 }, mL: { value: 1 }, uX: { value: 9 }, uJ: { value: 1 }, uTon: { value: 1 }, uSam: { value: 1 } }, /stvari|fotelje|ljuska/.test(n) ? { side: THREE.DoubleSide } : {}); q.matrixAutoUpdate = false; q.matrix.copy(q.matrixWorld); h.add(q); q.frustumCulled = false; this.scena.add(h) }
    imena.forEach((n, i) => this.stavi(n, this.ime(n, izb), pov[i])); this.kljuc = izb.join(); this.put = nac.put
    for (const t of [...this.tex, ...pov.flat()]) { this.o.gl.initTexture(t); await new Promise(r => setTimeout(r, 0)); if (!zivo()) return }
    this.namesti(0, 1, 1, 1); await this.o.gl.compileAsync(this.scena, this.cam); if (!zivo()) return
    this.spremna = true; document.documentElement.dataset.sto = '1'; this.o.budi()
    void this.ucitajSobu(ras, zivo).catch(e => console.warn('Soba za Kontakt nije ucitana', e))
  }
  /** Druga polovina istog prostora: zidovi, plafon i svetlo zatvorene sobe. Stize tek kad je sto spreman. */
  private async ucitajSobu(ras: Ras, zivo: () => boolean) {
    const s = ras === 's', K = s ? 'skolj' : 'skoljtel', izb = [...soba.izbor] as Izbor, z = this.z
    const [g, alb, nula, dan, led, papir, sir, ...nam] = await Promise.all([this.o.gltf.loadAsync('/3d/skoljka.glb'), this.t('kontakt/skolj_alb', true), this.t('kontakt/skoljnula_alb', true), this.t('kontakt/skolj_dan', false), this.t(`kontakt/${K}_led`, false), this.t(`kontakt/${ras}_D`, false), this.t('kontakt/sir', false), ...(s ? NAMESTAJ.map(n => this.uSobi(this.ime(n, izb))) : [])] as const) as unknown as [{ scene: THREE.Group }, ...THREE.Texture[]]
    const T = [alb, nula, dan, led, papir, sir]; if (!zivo()) { T.forEach(t => t.dispose()); return } this.tex.push(...T)
    z.tS4.value = papir; z.uM4.value = MK.sto[ras + '_D']; this.po.papir.uniforms.tSir.value = sir; this.po.papir.uniforms.uMs.value = MK.sto.sir
    const u = { tB: { value: alb }, tB0: { value: nula }, tD: { value: dan }, tK: { value: led }, mD: { value: MK.skolj.dan ?? 1 }, mK: { value: MK[K].led }, tN: { value: null }, mN: { value: 1 }, tG: { value: null }, mG: { value: 1 }, tO: { value: null }, tR: { value: null } }, cvor: THREE.Mesh[] = []
    g.scene.updateMatrixWorld(true); g.scene.traverse(o => { if ((o as THREE.Mesh).isMesh) cvor.push(o as THREE.Mesh) })
    for (const q of cvor) { const n = [q.name, q.parent?.name ?? ''].find(x => DELOVI.includes(x))!, i = DELOVI.indexOf(n), dno = i === 5, m = new THREE.ShaderMaterial({ name: n, vertexShader: S.SKOLJ_V, fragmentShader: S.SKOLJ_F, uniforms: { ...z, ...u, uDeo: { value: i } }, toneMapped: false, side: THREE.DoubleSide, ...(dno ? { transparent: true, depthTest: false } : {}) })
      this.mats.push(m); q.material = m; q.matrixAutoUpdate = false; q.matrix.copy(q.matrixWorld); q.frustumCulled = false; q.renderOrder = dno ? 5 : 0; q.visible = false; this.deo[n] = q; this.scena.add(q) }
    if (s) NAMESTAJ.forEach((n, i) => this.staviSobu(n, this.ime(n, izb), nam[i]))
    for (const t of [...T, ...nam]) { this.o.gl.initTexture(t); await new Promise(r => setTimeout(r, 0)); if (!zivo()) return }
    await this.o.gl.compileAsync(this.scena, this.cam); if (!zivo()) return
    this.soba = true; if (soba.izbor.join() !== izb.join()) this.kljuc = ''; document.documentElement.dataset.soba = '1'; this.o.budi()
    void this.ucitajStanja(ras, zivo, u).catch(e => console.warn('Stanja sobe nisu ucitana', e))
  }
  /** Dan, gola soba od opeke i bloka i crtez linijom, za pet pitanja. Stize poslednje. */
  private async ucitajStanja(ras: Ras, zivo: () => boolean, u: U) {
    const izb = [...soba.izbor] as Izbor, L = await Promise.all([this.t('kontakt/skolj_sun', false), this.t('kontakt/skoljgol_sun', false), this.t('kontakt/podgol_sun', false), this.t('kontakt/zadnjigol_sun', false), this.t('kontakt/zid_blok', true), this.t('kontakt/zid_cigla', true), this.t(`kontakt/linije_${ras}`, false), ...NAMESTAJ.map(n => this.uDanu(this.ime(n, izb)))]), [dan, gol, pod, zad, blok, cigla, crt, ...nam] = L, T = [dan, gol, pod, zad, blok, cigla, crt]
    if (!zivo()) { T.forEach(t => t.dispose()); return } this.tex.push(...T)
    u.tN.value = dan; u.mN.value = MK.skolj.sun; u.tG.value = gol; u.mG.value = MK.skoljgol.sun; u.tO.value = blok; u.tR.value = cigla; this.po.pod.uniforms.tG.value = pod; this.po.pod.uniforms.mG.value = MK.podgol.sun; NAMESTAJ.forEach((n, i) => this.staviDan(n, this.ime(n, izb), nam[i]))
    const nova = (n: string, f: string, poz: number[], uv: number[], q: U, x: THREE.ShaderMaterialParameters = {}) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(poz, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex([0, 1, 2, 0, 2, 3]); const m = new THREE.ShaderMaterial({ name: n, vertexShader: S.STO_V, fragmentShader: f, uniforms: { ...this.z, ...q }, toneMapped: false, side: THREE.DoubleSide, ...x }), o = new THREE.Mesh(g, m); this.mats.push(m); o.frustumCulled = false; o.visible = false; this.deoS[n] = o; this.scena.add(o); return o }
    nova('zadnji', S.ZADNJI_F, [0, 0, -4.4, 6, 0, -4.4, 6, 2.45, -4.4, 0, 2.45, -4.4], [0, 1, 1, 1, 1, 0, 0, 0], { tG: { value: zad }, mG: { value: MK.zadnjigol.sun }, tO: u.tO, tR: u.tR })
    // crtez je snimljen iz mesta na kome kamera stoji; ravan je na dubini fotelja
    { const usp = ras === 't', K = kadarSobe(usp ? 1 : 2, usp ? 2 : 1), e = K.el * RAD, D = usp ? 15.2 : 12.8, [x0, y0, x1, y1] = MK.linije[ras], p = (tx: number, ty: number) => { const y = K.C[1] - Math.cos(e) * K.d + D * (Math.cos(e) + ty * Math.sin(e)), z = K.C[2] + Math.sin(e) * K.d + D * (-Math.sin(e) + ty * Math.cos(e)); return [K.C[0] + tx * D, z, -y] }
      nova('crtez', S.CRTEZ_F, [...p(x0, y0), ...p(x1, y0), ...p(x1, y1), ...p(x0, y1)], [0, 1, 1, 1, 1, 0, 0, 0], { tC: { value: crt } }, { transparent: true, depthTest: false, depthWrite: false }).renderOrder = 8 }
    for (const t of [...T, ...nam]) { this.o.gl.initTexture(t); await new Promise(r => setTimeout(r, 0)); if (!zivo()) return }
    await this.o.gl.compileAsync(this.scena, this.cam); if (!zivo()) return
    this.stanja = true; if (soba.izbor.join() !== izb.join()) this.kljuc = ''; document.documentElement.dataset.stanja = '1'; this.o.budi()
  }
  /** Soba prati odgovore. cilj: 0 kako je kamera stigla, 1 dan, 2 vece, 3 ideja, 4 gradnja, 5 renoviranje. Vraca true dok se nesto menja; miruje = kamera sme da ode. */
  stanje(cilj: number, dt: number, zuri: boolean, w: number, h: number) {
    const s = this.st, z = this.z, ve = cilj === 2 ? 1 : 0, c = cilj === 2 ? 1 : cilj; if (!this.stanja) return false
    if (s.t < 1) { s.t = Math.min(1, s.t + dt / (zuri ? .7 : c === s.b ? 2.3 : .8)); if (s.t === 1) s.a = s.b }
    if (s.t === 1 && c !== s.a) { s.b = c; s.t = 0; if (c === 1) s.ve = ve }
    else if (c === 1 && s.b === 1 && s.ve !== ve) { const m = dt / 1.9; s.ve = Math.abs(ve - s.ve) <= m ? ve : s.ve + Math.sign(ve - s.ve) * m }
    const radi = s.t < 1, K = kadarSobe(w, h), pr = z.uEkran.value.y / h, d = uspravno(w, h) ? 16 : 11, m = h / 2 / (K.tan * d), t = s.t, e = t * t * (3 - 2 * t) * .55 + t * t * .45
    z.uStA.value = s.a; z.uStB.value = radi ? s.b : s.a; z.uVe.value = mek(s.ve); z.uTel.value = this.ras === 't' ? 1 : 0
    V3.set(s.x, s.z + .6, .2).project(this.cam); (z.uTc.value as THREE.Vector3).set((V3.x + 1) / 2 * w * pr, (V3.y + 1) / 2 * h * pr, m * pr); z.uTr.value = radi ? Math.max(.001, e * 6.6) : 0
    this.deoS.zadnji.visible = Math.max(s.a, s.b) >= 4; this.deoS.crtez.visible = Math.max(s.a, s.b) >= 3
    return radi || c !== s.a || (c === 1 && s.ve !== ve)
  }
  /** Preskakanje sekcija: soba je odmah u stanju 0, bez talasa. */
  smesta() { this.st = { ...this.st, a: 0, b: 0, t: 1, ve: 0 }; const z = this.z; z.uStA.value = z.uStB.value = z.uTr.value = z.uVe.value = 0; for (const n of ['zadnji', 'crtez']) if (this.deoS[n]) this.deoS[n].visible = false }
  get uPolasku() { return this.st.a === 0 && this.st.t === 1 }
  /** Posetilac je promenio paletu: komadi dobiju nove materijale, tiho. */
  private paleta() { const k = soba.izbor.join(); if (k === this.kljuc) return; this.kljuc = k; const izb = [...soba.izbor] as Izbor, L = Object.keys(PALETA), N = this.soba && this.ras === 's' ? L.filter(n => NAMESTAJ.includes(n)) : [], J = this.stanja ? L.filter(n => NAMESTAJ.includes(n)) : []
    void Promise.all([Promise.all(L.map(n => this.par(this.ime(n, izb)))), Promise.all(N.map(n => this.uSobi(this.ime(n, izb)))), Promise.all(J.map(n => this.uDanu(this.ime(n, izb))))]).then(([T, TK, TN]) => { if (this.kljuc !== k || !this.po.papir) return; TN.forEach((t, i) => { this.o.gl.initTexture(t); this.staviDan(J[i], this.ime(J[i], izb), t) }); if (J.length) { const u = new Set(J.map(n => this.ime(n, izb))); for (const [f, p] of this.pn) if (!u.has(f) && J.some(n => f.startsWith(n + '_'))) { this.pn.delete(f); void p.then(t => t.dispose()) } } TK.forEach((t, i) => { this.o.gl.initTexture(t); this.staviSobu(N[i], this.ime(N[i], izb), t) }); if (N.length) { const u = new Set(N.map(n => this.ime(n, izb))); for (const [f, p] of this.pk) if (!u.has(f) && N.some(n => f.startsWith(n + '_'))) { this.pk.delete(f); void p.then(t => t.dispose()) } } T.flat().forEach(t => this.o.gl.initTexture(t)); L.forEach((n, i) => this.stavi(n, this.ime(n, izb), T[i])); const u = new Set(L.map(n => this.ime(n, izb))); for (const [f, p] of this.pal) if (!u.has(f) && Object.keys(PALETA).some(n => f.startsWith(n + '_'))) { this.pal.delete(f); void p.then(t => t.forEach(x => x.dispose())) } this.o.budi() }).catch(() => { this.kljuc = '' }) }

  /** k = 0..5 zavrseni koraci, od = 0..1 prelazak iz biblioteke, sp = 0..1 spustanje u sobu */
  namesti(k: number, od: number, w: number, h: number, mx = 0, my = 0, sp = 0) {
    if (!this.po.papir || !this.ras) return; this.paleta(); const z = this.z, kam = od01(od, .4, 1); if (sp > 0) kadarSpusta(this.cam, sp, w, h, mx, my); else kadarStola(this.cam, k, kam, w, h, mx, my); this.spust(sp); z.uTan.value = Math.tan(this.cam.fov * RAD / 2); this.o.gl.getDrawingBufferSize(z.uEkran.value)
    this.po.papir.uniforms.uPrelaz.value = od01(od, 0, .42); this.po.papir.uniforms.uDekJ.value = 1 - mek(od01(od, .5, .95))
    this.uT1.value = od01(k, .06, .97); this.uT2.value = od01(k, 1.08, 1.92); this.uB1.value = 1 - mek(od01(k, 1.3, 1.85))
    const g = od01(k, 3.1, 4), g2 = od01(k, 4.12, 5); z.uG.value = g; z.uG2.value = g2; z.uSoba.value = mek(od01(g, .05, .6)); z.uVece.value = mek(od01(k, 4, 4.6))
    this.po.zid.uniforms.uX.value = g2 > 0 ? 3.273 + 2.9 * mek(od01(g2, .02, .6)) : 3.273 * mek(od01(g, .42, 1)); this.drz.zid.visible = g > .42
    for (const n of ['ljuska', 'klupa_a', 'pod']) this.drz[n].visible = g > 0; for (const n of ['klupa_b', 'fotelje', 'stvari']) this.drz[n].visible = g2 > .3
    // uzorci: spuste se na papir jedan za drugim, a kad soba krene odu svaki na svoje mesto
    UZ.forEach((u, i) => { const t = od01(k, 2.05 + i * .2, 2.52 + i * .2), a = 1 - (1 - t) ** 3, b = mek(od01(k, 3.02 + i * .07, 3.5 + i * .1)), H = this.drz['uz' + i], v = t > 0 && b < 1; H.visible = v; const s = 1 - b * .92, zz = u.p[2] + (1 - a) * 8 + Math.sin(b * Math.PI) * 1.1 + (u.u[2] - u.p[2]) * b, x = u.p[0] + (u.u[0] - u.p[0]) * b - (1 - a) * 1.6, y = u.p[1] + (u.u[1] - u.p[1]) * b - (1 - a) * 2.4, r = (u.r * (1 - b) + (1 - a) * (i - 1.2) * 38) * RAD
      this.po['uz' + i].uniforms.uSam.value = 1 - mek(od01(k, 2.6, 2.9)) * (1 - mek(od01(k, 3.02, 3.14))); /* svetlo: sam, pa u gomili, pa opet sam */ H.position.set(x, zz, -y); H.rotation.set((1 - a) * .5 + (i === 0 ? b * 1.4 : 0), r, (1 - a) * (i - 1) * .4); H.scale.setScalar(s); (z.uUz.value as THREE.Vector4[])[i].set(x, y, Math.max(0, zz - (i === 2 ? .12 : 0)), r); (z.uUd.value as THREE.Vector4[])[i].set(v ? u.d[0] * s : 0, u.d[1] * s, u.d[2] * s, 0) })
    this.olovka(k)
  }
  /** Vremena su iz odobrenog filma (studio/kontakt/film.py): zid .26-.60, plafon .44-.80, kote .40-.62, sto se ugasi .80-1. */
  private spust(u: number) {
    const z = this.z, s = this.ras === 's', on = u > 0 && this.soba, diz = meko(u, .26, .6), pl = s ? meko(u, .44, .8) : 0, kr = mek(od01(u, .8, 1))
    z.uSpust.value = on ? 1 : 0; z.uDiz.value = diz; z.uPlaf.value = pl; z.uZid.value = on ? diz : 0; z.uKraj.value = on ? kr : 0; z.uK.value = on && s ? meko(u, .3, .8) : 0; z.uMal.value = meko(u, 0, .4); this.uB2.value = on ? 1 - meko(u, .4, .62) : 1
    for (const n in this.deo) this.deo[n].visible = on && (n === 'sk_de' ? diz > 0 : n === 'sk_pl' || n === 'sk_gr' ? pl > 0 : n === 'sk_dn' ? kr > 0 : n === 'sk_do' ? s : true)
    if (this.deo.sk_st) this.drz.ljuska.scale.setScalar(on ? 0 : 1); this.drz.olovka.visible = kr < 1
  }
  private olovka(k: number) {
    const P = this.put, m = MIR[this.ras!], T = this.uT1.value * 1000; let i = 1; while (i < P.length - 1 && P[i][0] < T) i++
    const a = P[i - 1], b = P[i], f = od01(T, a[0], b[0]), X = (a[1] + (b[1] - a[1]) * f) / 1000, Y = (a[2] + (b[2] - a[2]) * f) / 1000
    // 0 = lezi na mestu, 1 = u ruci
    const u = k < 1 ? mek(od01(k, 0, .06)) : 1 - mek(od01(k, 1.0, 1.32)), L = (p: number, q: number) => p + (q - p) * u, luk = Math.sin(u * Math.PI) * 1.3, x = L(m[0], X), y = L(m[1], Y), zz = L(m[2], .03) + luk, rz = L(m[3], -38 + (X - 3) * 2.2 + (Y - 2) * 1.8 * (k < .97 ? 1 : 0)) * RAD, ry = L(0, 24) * RAD
    const H = this.drz.olovka; H.rotation.order = 'YZX'; H.position.set(x, zz, -y); H.rotation.set(0, rz, ry); (this.z.uOl1.value as THREE.Vector3).set(x, y, zz); (this.z.uOl2.value as THREE.Vector3).set(x + Math.cos(rz) * Math.cos(ry) * 3.16, y + Math.sin(rz) * Math.cos(ry) * 3.16, zz + Math.sin(ry) * 3.16); this.po.olovka.uniforms.uTon.value = 1 - .62 * this.z.uVece.value
  }
  private isprazni() { this.spremna = this.soba = this.stanja = false; this.st = { ...this.st, a: 0, b: 0, t: 1, ve: 0 }; this.z.uStA.value = this.z.uStB.value = this.z.uTr.value = this.z.uVe.value = 0; delete document.documentElement.dataset.stanja; for (const p of this.pn.values()) void p.then(t => t.dispose(), () => {}); this.pn.clear(); this.deoS = {}; delete document.documentElement.dataset.sto; delete document.documentElement.dataset.soba; for (const p of this.pk.values()) void p.then(t => t.dispose(), () => {}); this.pk.clear(); this.deo = {}; this.scena.traverse(o => (o as THREE.Mesh).geometry?.dispose()); this.scena.clear(); for (const m of this.mats) m.dispose(); for (const t of this.tex) t.dispose(); for (const p of this.pal.values()) void p.then(t => t.forEach(x => x.dispose()), () => {}); this.pal.clear(); this.mats = []; this.tex = []; this.po = {}; this.drz = {}; this.kljuc = '' }
  unisti() { this.broj++; this.isprazni(); this.ras = null }
}
/** Od poteza (tacke u mm) napravi jednu mrezu traka: pod = debljina, vreme, strana, providnost. */
function trake(L: Potez[]) {
  const poz: number[] = [], nor: number[] = [], pod: number[] = [], idx: number[] = []
  for (const [w, o, t0, t1, c] of L) { const P: [number, number][] = []; for (let i = 0; i < c.length; i += 2) P.push([c[i] / 1000, c[i + 1] / 1000]); const D = [0]; for (let i = 1; i < P.length; i++) D.push(D[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); const uk = D[D.length - 1] || 1
    const nn = (i: number) => { const a = P[i], b = P[i + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [-(b[1] - a[1]) / l, (b[0] - a[0]) / l] }
    P.forEach((p, i) => { const a = nn(Math.max(0, i - 1)), b = nn(Math.min(P.length - 2, i)); let x = a[0] + b[0], y = a[1] + b[1]; const l = Math.hypot(x, y) || 1; x /= l; y /= l; const q = 1 / Math.max(.5, x * a[0] + y * a[1]), v = poz.length / 3, t = (t0 + (t1 - t0) * D[i] / uk) / 1000
      for (const s of [-1, 1]) { poz.push(p[0], p[1], 0); nor.push(x * q, y * q); pod.push(w / 1000, t, s, o / 100) } if (i) idx.push(v - 2, v - 1, v, v, v - 1, v + 1) }) }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(poz, 3)); g.setAttribute('nor', new THREE.Float32BufferAttribute(nor, 2)); g.setAttribute('pod', new THREE.Float32BufferAttribute(pod, 4)); g.setIndex(idx); return g
}
