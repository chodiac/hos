import { StranicaProjekta } from '@/components/StranicaProjekta'
import { PROJEKTI } from '@/lib/projekti'
export const generateStaticParams = () => PROJEKTI.map(({ slug }) => ({ slug }))
export default async function S({ params }: { params: Promise<{ slug: string }> }) { return <StranicaProjekta j="sr" slug={(await params).slug} prozor /> }
