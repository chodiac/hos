#!/bin/bash
# posle pecifaze.sh: pek_faze/*.npy -> pek_faze/web -> public/3d/{hd,sd}/kontakt/{*_sun,zid_cigla,zid_blok,linije_*}.webp i src/data/svetlokontakt.json
cd "$(dirname "$0")"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; python slozifaze.py; python linije.py
L=${@:-$(ls pek_faze/*_led.npy | xargs -n1 basename | sed 's/_led.npy//')}
o(){ PODALB=1 NIJANSA=1 PEKOUT="$(pwd -W)/pek_faze" "$B" -b --factory-startup -P ../obradi.py -- "$@" 2>&1 | grep -E "^OBR|rror" | grep -v CUEW; }
o $L; cd ../..; node tools/assets.mjs faze
