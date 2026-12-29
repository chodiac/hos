import '@/app/stil.css'
// Pre prvog crtanja: da li posetilac dobija kucu ili klasican prikaz.
const izbor = `(function(){var d=document.documentElement,q=new URLSearchParams(location.search).get('prikaz'),v=q;try{v=v||localStorage.getItem('hos-prikaz')}catch(e){}var ok=false;try{ok=!!document.createElement('canvas').getContext('webgl2')}catch(e){}var m=matchMedia('(prefers-reduced-motion: reduce)').matches;d.dataset.prikaz=(ok&&v!=='klasican'&&(!m||v==='3d'))?'3d':'klasican';if(d.dataset.prikaz==='3d'){d.dataset.uvod='ucitava';history.scrollRestoration='manual'}})()`
export function Okvir({ lang, children, skripta = true }: { lang: string; children: React.ReactNode; skripta?: boolean }) {
  return <html lang={lang} suppressHydrationWarning><head><link rel="preload" as="font" type="font/woff" href="/fontovi/marcellus.woff" crossOrigin="" /><link rel="preconnect" href="https://cdn.fontshare.com" crossOrigin="" /><link rel="stylesheet" href="https://api.fontshare.com/v2/css?f[]=melodrama@400&display=swap" precedence="default" />{skripta ? <script dangerouslySetInnerHTML={{ __html: izbor }} /> : null}</head><body>{children}</body></html>
}
