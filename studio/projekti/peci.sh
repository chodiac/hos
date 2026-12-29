#!/bin/bash
# preskace gotovo, pa moze da se prekine i nastavi
cd "$(dirname "$0")"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
r(){ [ -f ../pek/$1_$2.npy ] || "$B" -b ../pek/pek.blend -P pecenje.py -- bake "$@" 2>&1 | grep -E "^PEK|Error|Traceback"; }
r sofa alb 4096 6; r sofa dan 2048 48; r sofa led 1024 48; r sofa pla 1024 64
r d_ljuska pla 1024 64; r pod2sv pla 512 64; r d_orah pla 1024 64; r d_stvari pla 1024 64; r fotelja pla 512 64; r tepih pla 512 64; r zavese pla 512 64
echo KRAJ
