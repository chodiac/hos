import type { MetadataRoute } from 'next'
import { URL_SAJTA } from '@/lib/sajt'
export default function sitemap(): MetadataRoute.Sitemap { return [['/', '/en'], ['/kontakt', '/en/contact']].flatMap(([sr, en]) => [sr, en].map(p => ({ url: URL_SAJTA + p, alternates: { languages: { 'sr-Latn': URL_SAJTA + sr, en: URL_SAJTA + en } } }))) }
