#!/bin/bash
# pek/*.npy -> pek/web -> public/3d/skoljka.glb, public/3d/{hd,sd}/kontakt, src/data/svetlokontakt.json
cd "$(dirname "$0")"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; mkdir -p pek/web
for f in pek/*_led.npy; do n=$(basename $f _led.npy); [ -f pek/${n}_alb.npy ] || cp ../proces/pek/${n}_alb.npy pek/; done
cp pek/skolj_alb0.npy pek/skoljnula_alb.npy; cp pek/skolj_alb.npy pek/skoljtel_alb.npy; python rubtel.py
L=${@:-$(ls pek/*_led.npy | xargs -n1 basename | sed 's/_led.npy//')}
PODALB=1 NIJANSA=1 PEKOUT="$(pwd -W)/pek" "$B" -b --factory-startup -P ../obradi.py -- $L skoljnula 2>&1 | grep -E "^OBR|rror" | grep -v CUEW
python slozi.py; cd ../..; node tools/assets.mjs kontakt
