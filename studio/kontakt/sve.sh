#!/bin/bash
# sve.sh kadar...  konacni renderi; preskace gotove, pa se prekid nastavlja istom komandom
cd "$(dirname "$0")"; for f in "$@"; do [ -f $f.png ] && continue; k=${f%i}; case $k in *T*) w=562 h=1218;; *) w=1440 h=810;; esac
 if [ $f != $k ]; then bash r.sh $f _$f.png $w $h 24 ivice; else bash r.sh $k _$f.png $w $h ${SPP:-90}; fi; mv _$f.png $f.png; done
