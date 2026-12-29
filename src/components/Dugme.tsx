/** Glavno dugme: linija iz slova H nosi tekst. U miru je samo linija; na prelaz misem, fokus i pritisak preko nje se iscrta celo H (.celo). */
export function Dugme({ href, children }: { href: string; children: string }) {
  return <a className="dugme" href={href}><svg viewBox="0 0 212 74" preserveAspectRatio="none" aria-hidden="true"><path className="lin" d="M3 0V32Q3 48 19 48H193Q209 48 209 64V74" /><g className="celo"><path d="M3 0V32Q3 48 19 48H193Q209 48 209 64V74" /><path d="M209 28V0" /><path d="M3 62V74" /></g></svg><span>{children}</span></a>
}
