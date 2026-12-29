#!/bin/bash
# st.sh <folder> <delilac> spp stanje...  po tri uporedo; T* telefon 750x900, ostalo 1440x810; *i crtez u duploj meri
cd "$(dirname "$0")"; mkdir -p $1; export f=$1 q=$2 s=$3; shift 3; printf '%s\n' "$@" | xargs -P 3 -I{} bash -c 'case {} in T*) w=750 h=900;; *) w=1440 h=810;; esac; p=$s; case {} in *i) p=4; w=$((w*2)); h=$((h*2));; esac; "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P film.py -- $f $((w/q)) $((h/q)) $p 96 {} 2>&1 | grep -E "SLIKA|Error|line [0-9]" | grep -v CUEW'
