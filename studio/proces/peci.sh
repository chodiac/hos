#!/bin/bash
# preskace gotovo, pa moze da se prekine i nastavi: bash peci.sh a|b|c|sto
cd "$(dirname "$0")"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
r(){ "$B" -b pek/pek.blend -t ${NITI:-7} -P pecenje.py -- "$@" 2>&1 | grep -E "^PEK|^STO|^\[|Error|rror:|line [0-9]" | grep -v CUEW; }
case $1 in
a) r bake ljuska alb 1024 8 ';' ljuska dan 1024 64 ';' ljuska led 1024 64 ';' pod alb 2048 6 ';' pod dan 1024 64 ';' pod led 1024 96 ';' stvari alb 1024 16 ';' stvari led 1024 96 ';' olovka alb 512 8 ';' olovka dan 512 48;;
b) for m in orah malter hrast; do r bake zid:$m alb 2048 6 ';' zid:$m dan 1024 48 ';' zid:$m led 1024 64; done; for m in plis bukle lan; do r bake fotelje:$m alb 1024 12 ';' fotelje:$m led 1024 64; done;;
c) for m in travertin braon mermer; do r bake klupa_a:$m alb 1024 8 ';' klupa_a:$m dan 512 96 ';' klupa_a:$m led 512 96 ';' klupa_b:$m alb 1024 8 ';' klupa_b:$m dan 512 96 ';' klupa_b:$m led 512 96 ';' uz1:$m alb 512 8 ';' uz1:$m dan 512 64 ';' uz1:$m led 512 64; done; for m in orah malter hrast; do r bake uz0:$m alb 512 8 ';' uz0:$m dan 512 64 ';' uz0:$m led 512 64; done; for m in plis bukle lan; do r bake uz2:$m alb 512 8 ';' uz2:$m dan 512 64 ';' uz2:$m led 512 64; done;;
sto) for q in ${2:-s t}; do W=3072; [ $q = t ] && W=2048; r sto $q K $W 4; for s in A B C; do r sto $q $s $((W/2)) 64; done; done;; # K = samo boja, puna ostrina
esac; echo KRAJ $1
