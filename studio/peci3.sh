cd "$(dirname "$0")"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
"$B" -b --factory-startup -P kuca.py -- build 2>&1 | grep -E "Error,|Traceback"; "$B" -b pek/pek_v1.blend -P novo.py 2>&1 | grep -E "POKR|Error|Traceback"
"$B" -b kuca.blend -P kuca.py -- render u_stolica ../.snimci/r1.png 700 875 48 "exec=s.camera.data.lens=130; s.camera.data.shift_y=-.60; s.camera.data.shift_x=-.02" 2>&1 | grep -E "Error|Traceback"
