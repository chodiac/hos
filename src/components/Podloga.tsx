'use client'
import { useEffect, useRef, type RefObject } from 'react'
import { CRTEZ, PLAN, TEME, TRAG } from './podloge'

/** sta spil javlja pozadini: F = koja je kartica napred, z = redni broj projekta; budi = nacrtaj ponovo */
export type Stanje = { F: number; z: number; budi: () => void }
export type Podatak = { i: number; boja: string; slug: string }
const steg = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x))
// kad mis jos nije na sceni (i na telefonu) svetlo ide za karticama: mesta po redu, 0..1
const PUT = [[.17, .56], [.30, .80], [.13, .30], [.33, .47], [.20, .88]], PUTT = [[.75, .24], [.22, .5], [.8, .72], [.3, .86], [.6, .55]]

/** Pozadina koja reaguje na mis i prst (izbor 28. 12. 2026.): „crtez“ iza spila kartica, „osnova“ pod lampom za Kontakt. */
export function Podloga({ v, st, karte }: { v: 'crtez' | 'osnova'; st: RefObject<Stanje>; karte: Podatak[] }) {
  const c = useRef<HTMLDivElement>(null)
  useEffect(() => {
    const dom = c.current; if (!dom || document.documentElement.dataset.prikaz !== '3d') return
    const e = document.createElement('canvas'); dom.append(e) // svaki put novo platno: otpusten WebGL kontekst se ne vraca
    const gl = e.getContext('webgl2', { alpha: v === 'osnova', antialias: false, powerPreference: 'high-performance' }); if (!gl) return
    const s = st.current!, spil = e.closest<HTMLElement>(v === 'osnova' ? '#kontakt,.obicna' : '.spil')!, koren = document.documentElement.style, uSobi = v === 'osnova' && !!e.closest('#kontakt'), px = (n: string) => parseFloat(koren.getPropertyValue(n)) || 0
    const prog = (f: string) => { const p = gl.createProgram()!; for (const [t, x] of [[gl.VERTEX_SHADER, TEME], [gl.FRAGMENT_SHADER, f]] as const) { const q = gl.createShader(t)!; gl.shaderSource(q, x); gl.compileShader(q); if (!gl.getShaderParameter(q, gl.COMPILE_STATUS)) console.error('Podloga', gl.getShaderInfoLog(q)); gl.attachShader(p, q) } gl.bindAttribLocation(p, 0, 'a'); gl.linkProgram(p); const m = new Map<string, WebGLUniformLocation | null>(); return { p, u: (n: string) => { if (!m.has(n)) m.set(n, gl.getUniformLocation(p, n)); return m.get(n)! } } }
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0)
    const teks = (f = gl.LINEAR) => { const t = gl.createTexture()!; gl.bindTexture(gl.TEXTURE_2D, t); for (const [k, x] of [[gl.TEXTURE_MIN_FILTER, f], [gl.TEXTURE_MAG_FILTER, f], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, x); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([0, 0, 0, 255])); return t }
    let ziv = true
    const slika = (url: string, mip?: boolean) => { const t = teks(); const im = new Image(); im.src = url; const g = im.decode().then(() => createImageBitmap(im, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' })).then(b => { if (!ziv) return; gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, b); b.close(); if (mip) { gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR) } budi() }).catch(() => {}); return { t, g } }
    const stavi = (p: ReturnType<typeof prog>, n: string, t: WebGLTexture, k: number) => { gl.activeTexture(gl.TEXTURE0 + k); gl.bindTexture(gl.TEXTURE_2D, t); gl.uniform1i(p.u(n), k) }
    const rgb = (h: string) => [1, 3, 5].map(k => (parseInt(h.slice(k, k + 2), 16) / 255) ** 2.2), boje = karte.map(k => rgb(k.boja))
    // stanje: mis (cilj i ublazen), boja, vidljivost
    let id = 0, w = 1, h = 1, W = 1, H = 1, A = 1, pre = 0, vidi = false, V = 0, spremno = false, mis = false, poslednji = -9e9
    const m = { x: PUT[0][0], y: PUT[0][1], cx: PUT[0][0], cy: PUT[0][1], px: 0, py: 0 }, B = [...boje[0]]
    const gustina = v === 'crtez' ? 2.6e6 : 1.8e6
    const meri = () => { w = e.clientWidth; h = e.clientHeight; const k = Math.min(devicePixelRatio, 2, Math.sqrt(gustina / (w * h))); W = e.width = Math.max(1, Math.round(w * k)); H = e.height = Math.max(1, Math.round(h * k)); A = w / h; budi() }

    const plan = v === 'osnova' ? { p: prog(PLAN), T: slika('/3d/spil/osnova_polje.webp'), P: slika('/3d/spil/osnova_pod.webp', true) } : null; plan && Promise.all([plan.T.g, plan.P.g]).then(() => { spremno = true; budi() })
    // crtez: trag u dve male teksture
    const plovi = v === 'crtez' && !!gl.getExtension('EXT_color_buffer_float'), tw = 640, th = 360
    const meta = () => { const t = teks(); gl.texImage2D(gl.TEXTURE_2D, 0, plovi ? gl.RGBA16F : gl.RGBA8, tw, th, 0, gl.RGBA, plovi ? gl.HALF_FLOAT : gl.UNSIGNED_BYTE, null); const f = gl.createFramebuffer()!; gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return { t, f } }
    const crt = v === 'crtez' ? { p: prog(CRTEZ), q: prog(TRAG), a: meta(), b: meta(), sl: new Map<number, { l: WebGLTexture; s: WebGLTexture; g: Promise<unknown>; ok: boolean }>(), z: -1, z1: -1, X: 1 } : null
    const uzmi = (z: number) => { let q = crt!.sl.get(z); if (!q) { const u = `/projekti/${karte.find(k => k.i === z)!.slug}`, l = slika(`${u}-linije-2100.webp`), s = slika(`${u}-1050.webp`); q = { l: l.t, s: s.t, ok: false, g: Promise.all([l.g, s.g]) }; crt!.sl.set(z, q); q.g.then(() => { q!.ok = true; spremno = true; budi() }) } return q }

    const korak = (t: number) => {
      id = 0; if (!vidi) return
      const dt = steg((t - pre) / 1000, .001, .05); pre = t; let jos = false; const uspr = A < .85
      if (!mis) { const L = uspr ? PUTT : PUT, F = steg(s.F, 0, L.length - 1), i = Math.min(L.length - 2, Math.floor(F)), f = F - i; m.cx = L[i][0] + (L[i + 1][0] - L[i][0]) * f; m.cy = L[i][1] + (L[i + 1][1] - L[i][1]) * f }
      m.px = m.x; m.py = m.y; const g = 1 - Math.exp(-dt * (v === 'osnova' ? 7 : 14)); m.x += (m.cx - m.x) * g; m.y += (m.cy - m.y) * g; if (Math.hypot(m.cx - m.x, m.cy - m.y) > .0004) jos = true
      const cb = boje[karte.findIndex(k => k.i === s.z)] ?? boje[0]; let rb = 0; for (let k = 0; k < 3; k++) { const r = cb[k] - B[k]; rb += Math.abs(r); B[k] += r * (1 - Math.exp(-dt * 4)) } if (rb > .002) jos = true
      if (spremno && V < 1) { V = Math.min(1, V + dt * 1.4); jos = true }
      const zaj = (p: ReturnType<typeof prog>, x = W, y = H) => { gl.useProgram(p.p); gl.viewport(0, 0, x, y); gl.uniform2f(p.u('R'), x, y); gl.uniform2f(p.u('M'), m.x, m.y); gl.uniform3f(p.u('B'), B[0], B[1], B[2]); gl.uniform1f(p.u('V'), V * V * (3 - 2 * V)); gl.uniform1f(p.u('A'), A) }
      if (plan) { zaj(plan.p); const Z = Math.min(20 / W, 12.5 / H) * (uspr ? .82 : 1), x = uspr ? 5.4 : 10; stavi(plan.p, 'T', plan.T.t, 0); stavi(plan.p, 'P', plan.P.t, 1); gl.uniform1f(plan.p.u('Z'), Z); gl.uniform2f(plan.p.u('K'), x, 6.25); const g = W / w, B4 = !uSobi ? [-9e5, -9e5, -8e5, -8e5] : uspr ? [-9e5, -9e5, 9e5, px('--so-o') * g] : [px('--so-l') * g, px('--so-g') * g, px('--so-d') * g, px('--so-o') * g]; gl.uniform4f(plan.p.u('O'), B4[0], B4[1], B4[2], B4[3]); gl.uniform1f(plan.p.u('F'), (uspr ? 46 : 90) * g); gl.drawArrays(gl.TRIANGLES, 0, 3) }
      if (crt) { const sad = uzmi(s.z); if (crt.z !== s.z && sad.ok) { crt.z1 = crt.z < 0 ? s.z : crt.z; crt.z = s.z; crt.X = 0 } if (crt.X < 1) { crt.X = Math.min(1, crt.X + dt * 1.6); jos = true }
        const kr = Math.hypot((m.x - m.px) * A, m.y - m.py); if (kr > .0004) poslednji = t; const { a, b, q } = crt
        zaj(q, tw, th); gl.bindFramebuffer(gl.FRAMEBUFFER, b.f); stavi(q, 'Q', a.t, 0); gl.uniform2f(q.u('M0'), m.px, m.py); gl.uniform1f(q.u('U'), dt / 4.5); gl.uniform1f(q.u('J'), kr > .0004 ? 1 : 0); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.bindFramebuffer(gl.FRAMEBUFFER, null); crt.a = b; crt.b = a; if (t - poslednji < 5200) jos = true
        if (crt.z >= 0) { const n = uzmi(crt.z), o = uzmi(crt.z1), p = crt.p; zaj(p); stavi(p, 'Q', crt.a.t, 0); stavi(p, 'T', n.l, 1); stavi(p, 'T1', o.l, 2); stavi(p, 'P', n.s, 3); stavi(p, 'P1', o.s, 4); gl.uniform1f(p.u('X'), crt.X); gl.drawArrays(gl.TRIANGLES, 0, 3) } }
      e.style.opacity = spremno ? '1' : '0'
      if (jos) budi()
    }
    const budi = () => { if (!id && vidi) { id = requestAnimationFrame(korak) } }; s.budi = budi
    const kret = (x: number, y: number) => { const r = e.getBoundingClientRect(); if (y < r.top || y > r.bottom) return; const nx = (x - r.left) / r.width, ny = (y - r.top) / r.height; if (!mis) { mis = true; if (v === 'crtez') { m.x = nx; m.y = ny } } m.cx = nx; m.cy = ny; budi() }
    const pm = (q: PointerEvent) => { if (q.pointerType !== 'touch') kret(q.clientX, q.clientY) }, tm = (q: TouchEvent) => { const t = q.touches[0]; if (t) kret(t.clientX, t.clientY) }, tk = () => { mis = false; budi() }
    addEventListener('pointermove', pm, { passive: true }); addEventListener('touchmove', tm, { passive: true }); addEventListener('touchstart', tm, { passive: true }); addEventListener('touchend', tk, { passive: true }); addEventListener('resize', meri)
    const io = new IntersectionObserver(x => { vidi = x[x.length - 1].isIntersecting; if (vidi) { pre = performance.now(); budi() } }); io.observe(spil)
    const pad = (q: Event) => { q.preventDefault(); ziv = false; vidi = false; e.style.opacity = '0' }; e.addEventListener('webglcontextlost', pad)
    meri()
    return () => { ziv = false; vidi = false; cancelAnimationFrame(id); io.disconnect(); s.budi = () => {}; removeEventListener('pointermove', pm); removeEventListener('touchmove', tm); removeEventListener('touchstart', tm); removeEventListener('touchend', tk); removeEventListener('resize', meri); e.removeEventListener('webglcontextlost', pad); gl.getExtension('WEBGL_lose_context')?.loseContext(); e.remove() }
  }, [v, karte, st])
  return <div ref={c} className="sp-podloga" aria-hidden="true" />
}
