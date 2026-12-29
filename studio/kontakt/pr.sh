#!/bin/bash
# pr.sh w h spp f...  po dva uporedo
cd "$(dirname "$0")"; w=$1 h=$2 n=$3; shift 3; printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'if [ {} = B0 ]; then bash r.sh B0 B0.png '"$w $h $n"'; else "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P prelaz.py -- {} P{}.png '"$w $h $n"' 2>&1 | grep -E "SLIKA|Error|line [0-9]"; fi'
