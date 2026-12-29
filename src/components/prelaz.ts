import * as THREE from 'three'
import type { Skok } from '@/lib/skok'

const V = /* glsl */`varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`
// 1/z je na ravnoj povrsini linearna funkcija ekrana, pa joj je drugi izvod nula; sve ostalo su ivice
const LINIJE = /* glsl */`varying vec2 vUv; uniform sampler2D tZ,tC; uniform vec2 uP; uniform float uF,uC;
float z(vec2 o){ return uF-texture2D(tZ,vUv+o*uP).r; } float c(vec2 o){ vec3 k=texture2D(tC,vUv+o*uP).rgb; return dot(k,vec3(.3,.59,.11)); }
void main(){ float a=z(vec2(0)), x=abs(z(vec2(1,0))+z(vec2(-1,0))-2.*a), y=abs(z(vec2(0,1))+z(vec2(0,-1))-2.*a), e=max(x,y)/max(a,1e-6);
  float gx=c(vec2(1,0))-c(vec2(-1,0)), gy=c(vec2(0,1))-c(vec2(0,-1)), g=length(vec2(gx,gy));
  gl_FragColor=vec4(vec3(max(smoothstep(.0022,.0075,e),smoothstep(.15,.36,g)*uC)),1.); }`
const SPOJ = /* glsl */`varying vec2 vUv; uniform sampler2D tA,tB,tL; uniform vec2 uP; uniform float uA,uPap,uT,uPraz;
const vec3 ESP=vec3(.1176,.0784,.0510), KREM=vec3(.976,.957,.945);
float h(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float n2(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y); }
void main(){ vec2 q=vec2(vUv.x*uA,vUv.y)*1.767/length(vec2(uA,1.)); float d=distance(q,vec2(.06,.04))+(n2(q*7.)-.5)*.13+(n2(q*34.)-.5)*.04;
  float f0=mix(-.12,1.95,uPap), f1=mix(-.12,1.95,smoothstep(0.,.62,uT)), f2=mix(-.12,1.95,smoothstep(.36,1.,uT));
  float pap=max(uPraz,smoothstep(d-.006,d+.02,f0)), lin=smoothstep(d-.006,d+.10,f1), m=smoothstep(d-.01,d+.13,f2);
  float l=max(texture2D(tL,vUv).r,.5*(texture2D(tL,vUv+uP*vec2(.7,.7)).r+texture2D(tL,vUv-uP*vec2(.7,.7)).r));
  vec3 crt=ESP*1.1+(KREM-ESP)*l*.72*lin; crt+=KREM*pap*(1.-uPraz)*(1.-smoothstep(0.,.10,f0-d))*.20;
  vec3 o=mix(texture2D(tA,vUv).rgb,crt,pap); o=mix(o,texture2D(tB,vUv).rgb,m); float iv=smoothstep(0.,.05,m)*(1.-smoothstep(.05,.45,m)); o+=vec3(1.,.85,.68)*iv*.24;
  gl_FragColor=vec4(o,1.); }`

/** Slika starog kadra, crtez odredista i talas preko celog platna. Postoji samo dok traje skok. */
export class Prelaz {
  private a: THREE.FramebufferTexture; private b: THREE.FramebufferTexture; private dub: THREE.WebGLRenderTarget; private lin: THREE.WebGLRenderTarget; private sc = new THREE.Scene(); private kam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); private mr: THREE.Mesh; private mL: THREE.ShaderMaterial; private mS: THREE.ShaderMaterial; private nacrtan = false; readonly w: number; readonly h: number
  constructor(private gl: THREE.WebGLRenderer) {
    const v = gl.getDrawingBufferSize(new THREE.Vector2()); this.w = v.x; this.h = v.y
    const t = () => { const x = new THREE.FramebufferTexture(v.x, v.y); x.format = THREE.RGBFormat; x.internalFormat = 'RGB8'; x.minFilter = x.magFilter = THREE.LinearFilter; x.colorSpace = THREE.NoColorSpace; return x }; this.a = t(); this.b = t()
    const dt = new THREE.DepthTexture(v.x, v.y, THREE.FloatType); this.dub = new THREE.WebGLRenderTarget(v.x, v.y, { depthTexture: dt }); this.lin = new THREE.WebGLRenderTarget(v.x, v.y, { depthBuffer: false })
    const m = (f: string, u: Record<string, THREE.IUniform>) => new THREE.ShaderMaterial({ vertexShader: V, fragmentShader: f, uniforms: u, depthTest: false, depthWrite: false, toneMapped: false }), P = { value: new THREE.Vector2(1 / v.x, 1 / v.y).multiplyScalar(Math.max(1, gl.getPixelRatio() * .8)) }
    this.mL = m(LINIJE, { tZ: { value: dt }, tC: { value: this.b }, uP: P, uF: { value: 1 }, uC: { value: 1 } }); this.mS = m(SPOJ, { tA: { value: this.a }, tB: { value: this.b }, tL: { value: this.lin.texture }, uP: P, uA: { value: v.x / v.y }, uPap: { value: 0 }, uT: { value: 0 }, uPraz: { value: 0 } })
    this.mr = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.mS); this.mr.frustumCulled = false; this.sc.add(this.mr)
  }
  private slikaj(m: THREE.ShaderMaterial, cilj: THREE.WebGLRenderTarget | null) { this.mr.material = m; this.gl.setRenderTarget(cilj); this.gl.render(this.sc, this.kam); this.gl.setRenderTarget(null) }
  /** kadar koji je upravo nacrtan na platnu */
  stari() { this.gl.copyFramebufferToTexture(this.a) }
  /** odrediste: svaki put boja, a crtez samo jednom (kamera za to vreme miruje) */
  novi(sc: THREE.Scene, kam: THREE.PerspectiveCamera, boja: number) { this.gl.copyFramebufferToTexture(this.b); if (this.nacrtan) return; this.nacrtan = true
    this.gl.setRenderTarget(this.dub); this.gl.clear(); this.gl.render(sc, kam); this.gl.setRenderTarget(null); const e = kam.projectionMatrix.elements; this.mL.uniforms.uF.value = (1 - e[10]) / 2; this.mL.uniforms.uC.value = boja; this.slikaj(this.mL, this.lin) }
  crtaj(s: Skok) { const u = this.mS.uniforms; u.uPap.value = s.p * s.p * (3 - 2 * s.p); u.uT.value = s.t; u.uPraz.value = s.prazno ? 1 : 0; this.slikaj(this.mS, null) }
  unisti() { this.a.dispose(); this.b.dispose(); this.dub.depthTexture?.dispose(); this.dub.dispose(); this.lin.dispose(); this.mL.dispose(); this.mS.dispose(); this.mr.geometry.dispose() }
}
