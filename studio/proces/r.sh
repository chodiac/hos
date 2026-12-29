#!/bin/bash
cd "$(dirname "$0")"; "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P sto.py -- "$@" 2>&1 | grep -E "SLIKA|Error:|line [0-9]"
