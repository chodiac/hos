#!/bin/bash
# preskace gotovo, pa moze da se prekine i nastavi: bash peci.sh s|t
cd "$(dirname "$0")"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
r(){ "$B" -b pek/$1/pek.blend -P pecenje.py -- bake "$@" 2>&1 | grep -E "^PEK|Error|rror:" | grep -v CUEW; }
# STUB=1: samo ono sto se promenilo kad je polica postala stub uzoraka (ostalo je isto kao u pek_v1)
if [ -n "$STUB" ]; then
if [ "$1" = s ]; then r s uzorci alb 2048 12 ';' uzorci dan 1024 96 ';' stvari alb 2048 12 ';' stvari dan 2048 32 ';' ljuska dan 1024 48 ';' podsv dan 1024 64; r s kamen:travertin dan 2048 32 ';' kamen:braon dan 2048 32 ';' kamen:mermer dan 2048 32
else r t uzorci alb 2048 12 ';' uzorci dan 1024 96 ';' stvari alb 2048 12 ';' stvari dan 1024 64 ';' ljuska dan 1024 48 ';' podsv dan 1024 64; r t kamen:travertin dan 1024 48 ';' kamen:braon dan 1024 48 ';' kamen:mermer dan 1024 64; fi
echo KRAJ $1; exit; fi
if [ "$1" = s ]; then
r s zid:orah alb 4096 6 ';' zid:orah dan 2048 32 ';' kamen:travertin alb 3072 8 ';' kamen:travertin dan 2048 32 ';' tekstil:plis alb 3072 8 ';' tekstil:plis dan 2048 32
r s ljuska alb 2048 8 ';' ljuska dan 1024 48 ';' stvari alb 2048 12 ';' stvari dan 2048 32 ';' podsv dan 1024 64
r s zid:hrast alb 4096 6 ';' zid:hrast dan 2048 32 ';' zid:malter alb 2048 8 ';' zid:malter dan 2048 32
r s kamen:braon alb 3072 8 ';' kamen:braon dan 2048 32 ';' kamen:mermer alb 3072 8 ';' kamen:mermer dan 2048 32
r s tekstil:bukle alb 3072 8 ';' tekstil:bukle dan 2048 32 ';' tekstil:lan alb 3072 8 ';' tekstil:lan dan 2048 32
else
r t zid:orah dan 2048 24 ';' zid:malter dan 2048 24 ';' zid:hrast dan 2048 24 ';' ljuska alb 1024 8 ';' ljuska dan 1024 48 ';' podsv dan 1024 64
r t kamen:travertin alb 2048 8 ';' kamen:travertin dan 1024 48 ';' kamen:braon alb 2048 8 ';' kamen:braon dan 1024 48 ';' kamen:mermer alb 2048 8 ';' kamen:mermer dan 1024 64
r t tekstil:plis alb 2048 8 ';' tekstil:plis dan 2048 24 ';' tekstil:bukle alb 2048 8 ';' tekstil:bukle dan 2048 24 ';' tekstil:lan alb 2048 8 ';' tekstil:lan dan 2048 24 ';' stvari alb 2048 12 ';' stvari dan 1024 64
fi
echo KRAJ $1
