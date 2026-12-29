#!/bin/bash
# privremene slike za platno, 2100x1440, i crtezi. Preskace gotovo.
cd "$(dirname "$0")"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; mkdir -p platno
until grep -q KRAJ peci.log; do sleep 3; done
for k in alter boys porodicni stan spavaca; do
 [ -f platno/${k}_slika.png ] || "$B" -b --factory-startup -P privremeno.py -- $k slika platno/${k}_slika.png 2100 1440 ${SPP:-96} 2>&1 | grep -E "SLIKA|Error"
 [ -f platno/${k}_ivice.png ] || "$B" -b --factory-startup -P privremeno.py -- $k ivice platno/${k}_ivice.png 2100 1440 12 2>&1 | grep -E "SLIKA|Error"
done
python crtez.py; echo KRAJ
