#!/bin/bash
# r.sh w h spp f...  po dva uporedo -> R_<f>.png
cd "$(dirname "$0")"; w=$1 h=$2 n=$3; shift 3
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c '"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P soba.py -- {} R_{}.png '"$w $h $n"' 2>&1 | grep -E "SLIKA|PLOCICA|Error|line [0-9]"'
