'use client'
import { useRouter } from 'next/navigation'
import { useEffect, useRef } from 'react'
/** Projekat preko kuce: kuca ispod miruje, fokus prelazi na naslov, Escape vraca u dnevni boravak. */
export function Prozor({ slug, ime, dom, boja, children }: { slug: string; ime: string; dom: string; boja: string; children: React.ReactNode }) {
  const r = useRef<HTMLDivElement>(null), ruter = useRouter()
  useEffect(() => {
    const d = document.documentElement, iza = [...document.querySelectorAll<HTMLElement>('#sadrzaj,.osnova,.naSadrzaj')]
    d.dataset.prozor = slug; iza.forEach(e => { e.inert = true }); r.current!.scrollTop = 0; r.current!.querySelector<HTMLElement>('h1')?.focus({ preventScroll: true })
    const k = (e: KeyboardEvent) => { if (e.key === 'Escape' && !('meni' in d.dataset)) ruter.push(dom, { scroll: false }) }; addEventListener('keydown', k)
    // logo stoji preko slike, a sklanja se kad naidje tekst
    const e = r.current!, s = () => { if (e.scrollTop > innerHeight * .45) d.dataset.skrol = '1'; else delete d.dataset.skrol }; e.addEventListener('scroll', s, { passive: true })
    return () => { e.removeEventListener('scroll', s); delete d.dataset.skrol; delete d.dataset.prozor; iza.forEach(e => { e.inert = false }); removeEventListener('keydown', k) }
  }, [slug, dom, ruter])
  return <div ref={r} className="projekat prozor" role="dialog" aria-label={ime} data-lenis-prevent style={{ '--pb': boja } as React.CSSProperties}>{children}</div>
}
