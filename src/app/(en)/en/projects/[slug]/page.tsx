import type { Metadata } from 'next'
import { notFound } from 'next/navigation'
import { StranicaProjekta } from '@/components/StranicaProjekta'
import { PROJEKTI } from '@/lib/projekti'
import { metaProjekta } from '@/lib/sajt'
type P = { params: Promise<{ slug: string }> }
export const generateStaticParams = () => PROJEKTI.map(({ slug }) => ({ slug }))
export const generateMetadata = async ({ params }: P): Promise<Metadata> => metaProjekta('en', (await params).slug)
export default async function S({ params }: P) { const { slug } = await params; if (!PROJEKTI.some(p => p.slug === slug)) notFound(); return <StranicaProjekta j="en" slug={slug} /> }
