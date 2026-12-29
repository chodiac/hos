#!/bin/bash
# prob.sh <oznaka> <w> <h> <spp> kamera...   (gradi scenu pa renderuje kamere paralelno)
cd "$(dirname "$0")"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; t=$1;w=$2;h=$3;s=$4; shift 4
[ -z "$NOBUILD" ] && { "$B" -b --factory-startup -P kuca.py -- build > render/build.log 2>&1; grep -E "Error|Traceback|GOTOVO" -A3 render/build.log; }
for c in "$@"; do "$B" -b kuca.blend -P kuca.py -- render $c render/${t}_$c.png $w $h $s $EXTRA > render/${t}_$c.log 2>&1 & done; wait
grep -hE "Error|Traceback" render/${t}_*.log; ls render/${t}_*.png
