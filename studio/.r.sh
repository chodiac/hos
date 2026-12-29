cd /d/CLAUDE/HOS/studio; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; "$B" -b --factory-startup -P kuca.py -- build 2>&1 | grep -E "Error|line"
"$B" -b kuca.blend -P kuca.py -- render u_stolica ../.snimci/r1.png 800 1000 64 "exec=s.camera.data.lens=130; s.camera.data.shift_y=-.52; s.camera.data.shift_x=-.02" 2>&1 | grep -E "Error|line"
