// sličice faza za plocice upita: isecak sobe iz snimaka studio/predlozi/ulaz (2x) -> public/kontakt/faza-*.webp
import sharp from 'sharp'
for (const [k, n] of [['2a', 'ideja'], ['2b', 'gradnja'], ['2c', 'renoviranje']]) { const i = await sharp(`studio/predlozi/ulaz/soba_1759_${k}.png`).extract({ left: 1250, top: 740, width: 1738, height: 628 }).resize(1080).webp({ quality: 82 }).toFile(`public/kontakt/faza-${n}.webp`); console.log(n, i.width, i.height, i.size) }
