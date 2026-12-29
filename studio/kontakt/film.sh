#!/bin/bash
# film.sh <folder> w h spp ukupno "a,b,c" "d,e"...  svaki spisak u svom procesu
cd "$(dirname "$0")"; mkdir -p film/$1; f=$1 w=$2 h=$3 s=$4 n=$5; shift 5
for a in "$@"; do "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P film.py -- film/$f $w $h $s $n $a 2>&1 | grep -E "SLIKA|Error|line [0-9]" | grep -v CUEW & done; wait
