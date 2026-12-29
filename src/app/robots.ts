import type { MetadataRoute } from 'next'
import { URL_SAJTA, javno } from '@/lib/sajt'
export default function robots(): MetadataRoute.Robots { return { rules: { userAgent: '*', ...(javno ? { allow: '/' } : { disallow: '/' }) }, sitemap: `${URL_SAJTA}/sitemap.xml` } }
