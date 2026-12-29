#!/bin/bash
# r.sh <kadar> <izlaz.png> w h spp
cd "$(dirname "$0")"; "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P soba.py -- "$@" 2>&1 | grep -E "SLIKA|Error|line [0-9]"
