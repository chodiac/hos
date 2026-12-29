cd "$(dirname "$0")"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
r(){ "$B" -b pek/pek.blend -P pek.py -- bake "$@" 2>&1 | grep -E "^PEK|Error|Traceback"; }
r stolica alb 2048 16; r podsv dan 2048 64; r stolica dan 2048 96; r podsv led 2048 64; r stolica led 2048 64; r pod2sv dan 2048 48; r pod2sv led 2048 48; echo KRAJ
