cd "$(dirname "$0")"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
r(){ "$B" -b ../kuca.blend -P soba.py -- "$@" 2>&1 | grep -E "SLOJ|Error|line"; }
r sirok dan s_sirok_dan.exr 1600 900 64; r sirok led s_sirok_led.exr 1600 900 64
r sirok alter_slika.png s_sirok_alter.exr 1600 900 48; r sirok boys_talas.png s_sirok_boys.exr 1600 900 48
r telefon dan s_telefon_dan.exr 585 1266 64; r telefon led s_telefon_led.exr 585 1266 64; r telefon alter_slika.png s_telefon_alter.exr 585 1266 48
"$B" -b --factory-startup -P npy.py -- s_*.exr 2>&1 | grep -E "Error|line"; echo KRAJ
