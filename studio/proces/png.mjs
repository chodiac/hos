import sharp from 'sharp'
for (const r of ['s','t']) for (const n of [1,2]) await sharp(`crtez_${r}_${n}.svg`,{limitInputPixels:false}).png().toFile(`crtez_${r}_${n}.png`)
