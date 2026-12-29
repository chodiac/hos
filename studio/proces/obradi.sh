#!/bin/bash
# pek/*.npy + sto_*.npz -> pek/web -> public/3d/sto.glb i mape; pod ovde ima svoju boju (PODALB)
cd "$(dirname "$0")"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
PODALB=1 NIJANSA=1 PEKOUT="$(pwd -W)/pek" "$B" -b --factory-startup -P ../obradi.py -- "$@" 2>&1 | grep -E "^OBR|rror" | grep -v CUEW
python slozi.py
cd ../..; node tools/assets.mjs sto
