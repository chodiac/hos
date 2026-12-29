#!/bin/bash
# skice.sh A1 B1 ...  svaka skica u svom pregledacu, po tri uporedo
cd "$(dirname "$0")/../.."; printf '%s\n' "$@" | xargs -P 3 -I{} bash -c 'timeout 50 node studio/kontakt/skica.mjs {} > studio/kontakt/sk_{}.log 2>&1; grep -v "ERROR\|Reason" studio/kontakt/sk_{}.log'
