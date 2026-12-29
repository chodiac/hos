#!/bin/bash
# puna rezolucija; preskace gotovo. Grupa alb-rez svetlo-rez
cd "$(dirname "$0")"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; rm -f pek/stolica_* pek/u_zid_* pek/zavese_*; S=${SPP:-48}
r(){ [ -f pek/$2_$3.npy ] || "$B" -b pek/pek.blend -P pek.py -- "$@" 2>&1 | grep -E "^PEK|Error|Traceback"; }
while read g a l; do r bake $g alb $a 8; r bake $g dan $l $S; r bake $g led $l $S; done <<X
stolica 1024 1024
u_zid 2048 2048
u_orah 2048 1024
u_ljuska 2048 1024
u_stvari 1024 1024
pod 4096 2048
d_ljuska 4096 2048
d_orah 2048 1024
sofa 2048 1024
d_stvari 2048 1024
fotelja 1024 1024
zavese 512 1024
tepih 512 512
X
"$B" -b pek/pek.blend -P pek.py -- proba 2>&1 | grep -E "Error|Saved"; echo KRAJ
