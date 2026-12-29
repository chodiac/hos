import type { NextConfig } from 'next'
// razvoj i produkcija ne dele folder, pa mogu da rade istovremeno; DIST=.next-provera pravi jos jedan build pored servera koji vec radi; Vercel trazi build u .next
const config: NextConfig = {
  poweredByHeader: false, devIndicators: false, distDir: process.env.DIST ?? (process.env.NODE_ENV === 'development' || process.env.VERCEL ? '.next' : '.next-prod'),
  headers: async () => [{ source: '/fontovi/:path*', headers: [{ key: 'Cache-Control', value: 'public, max-age=31536000, immutable' }] }, { source: '/3d/:path*', headers: [{ key: 'Cache-Control', value: 'public, max-age=31536000, stale-while-revalidate=86400' }] }],
}
export default config
