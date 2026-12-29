#!/bin/bash
# vr.sh <folder> <delilac> spp kadar...   tri uporedo
cd "$(dirname "$0")"; mkdir -p $1; export f=$1 q=$2 s=$3; shift 3; printf '%s\n' "$@" | xargs -P 3 -I{} bash -c 'case {} in T*) w=750 h=900;; *) w=1440 h=810;; esac; p=$s; e=; m=1; case {} in *i) e=ivice; p=4; w=$((w*2)); h=$((h*2));; esac; [ -f $f/{}.png ] && exit; bash r.sh {} $f/{}.png $((w/q)) $((h/q)) $p $e'
