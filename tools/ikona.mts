import { writeFile } from 'node:fs/promises'
import { H_PUT, STUB_PUT } from '../src/lib/linija.ts'
await writeFile('src/app/icon.svg', `<svg xmlns="http://www.w3.org/2000/svg" viewBox="-30 143 474 474"><rect x="-30" y="143" width="474" height="474" fill="#1E140D"/><g fill="#E0CDC3"><path d="${H_PUT}"/><path d="${STUB_PUT}"/><path d="M295 168H320Q347 168 347 196V319H322Q295 319 295 292Z"/></g></svg>`)
