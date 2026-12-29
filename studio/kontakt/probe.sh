#!/bin/bash
# probe.sh kadar[:ivice] ...  brze probe, po dve uporedo
cd "$(dirname "$0")"; printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'f={}; k=${f%%:*}; case $k in *T*) w=234 h=507;; *) w=576 h=324;; esac; bash r.sh $k p_$k.png $w $h ${SPP:-20} $( [[ $f == *:* ]] && echo ivice )'
