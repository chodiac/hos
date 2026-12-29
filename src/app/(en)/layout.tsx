import type { Metadata, Viewport } from 'next'
import { Okvir } from '@/components/Okvir'
import { meta } from '@/lib/sajt'
export const metadata: Metadata = meta('en')
export const viewport: Viewport = { themeColor: '#1E140D' }
export default function L({ children, prozor }: { children: React.ReactNode; prozor: React.ReactNode }) { return <Okvir lang="en">{children}{prozor}</Okvir> }
