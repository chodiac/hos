cd "$(dirname "$0")"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
r(){ "$B" -b pek/pek.blend -P pek.py -- bake "$@" 2>&1 | grep -E "^PEK|Error|Traceback"; }
r stolica dan 2048 128; r stolica led 2048 48
"$B" -b --factory-startup -P obradi.py -- stolica 2>&1 | grep -E "OBR|Error|line"; cd ..; node tools/assets.mjs geo tex stolica 2>&1 | grep KB; echo KRAJ
