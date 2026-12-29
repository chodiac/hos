#!/bin/bash
# preskace gotovo, pa moze da se prekine i nastavi: bash peci.sh a|b|c|sto   (NITI = broj niti po procesu)
cd "$(dirname "$0")"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
r(){ "$B" -b pek/pek.blend -t ${NITI:-5} -P pecenje.py -- "$@" 2>&1 | grep -E "^PEK|^STO|^  sk|rror:|line [0-9]" | grep -v CUEW; }
case $1 in
a) r bake skolj alb 1024 8 ';' skolj alb0 1024 8 ';' skolj dan 1024 64 ';' skolj led 1024 96 ';' skolj tel 1024 64 ';' pod led 1024 96;;
b) for m in orah malter hrast; do r bake zid:$m led 1024 64; done; r bake stvari led 1024 96;;
c) for m in plis bukle lan; do r bake fotelje:$m led 1024 64; done; for m in travertin braon mermer; do r bake klupa_a:$m led 512 96 ';' klupa_b:$m led 512 96; done;;
sto) r sir 2048 48; for q in s t; do W=1536; [ $q = t ] && W=1024; r sto $q D $W 64; done;;
skolj) r bake skolj dan 1024 64 ';' skolj led 1024 96 ';' skolj tel 1024 64;;
pod) r bake pod led 1024 96;;
proba) r bake skolj alb 256 2 ';' skolj alb0 256 2 ';' skolj dan 256 4 ';' skolj led 256 4 ';' skolj tel 256 4 ';' pod led 256 2 ';' fotelje:plis led 256 2 ';' zid:orah led 256 2;;
esac; echo KRAJ $1
