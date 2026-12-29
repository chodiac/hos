#!/bin/bash
# preskace gotovo, moze da se prekine i nastavi: bash pecifaze.sh a|b|c|proba   (NITI = broj niti po procesu)
cd "$(dirname "$0")"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
r(){ "$B" -b pek/pek.blend -t ${NITI:-5} -P faze.py -- "$@" 2>&1 | grep -E "^PEK|^  sk|rror|line [0-9]" | grep -v CUEW; }
case $1 in
a) r bake skolj albgol 1024 8 ';' skolj gol 1024 64 ';' zadnji albgol 1024 8 ';' zadnji gol 1024 64 ';' pod gol 1024 64; r bake skolj sun 1024 64; r bake pod sun 1024 64;; # sun uvek u novom pokretanju: 'gol' zameni zidove i sakrije namestaj
b) r atlas cigla blok; for m in orah malter hrast; do r bake zid:$m sun 1024 64; done; r bake stvari sun 1024 64;;
c) for m in plis bukle lan; do r bake fotelje:$m sun 1024 64; done; for m in travertin braon mermer; do r bake klupa_a:$m sun 512 64 ';' klupa_b:$m sun 512 64; done;;
proba) r atlas cigla blok; r bake skolj albgol 256 2 ';' skolj gol 256 4 ';' zadnji gol 256 4 ';' pod sun 256 2 ';' fotelje:plis sun 256 2 ';' zid:orah sun 256 4;;
esac; echo KRAJ $1
