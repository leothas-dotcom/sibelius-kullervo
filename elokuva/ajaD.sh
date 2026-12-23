#!/bin/bash
# yksi Blender: kirjoittaa ruudut kansioon D/<otos>/ ja lokin D/loki_g.txt; odottaa valmistumista
D=$1; g=$2; S=$(cygpath -w "$PWD/elokuva/kuvaa.py"); rm -f $D/loki_$g.txt
LOKI=loki_$g.txt "$LOCALAPPDATA/Microsoft/WindowsApps/blender-launcher.exe" -b --factory-startup --python "$S" -- "$(cygpath -w "$(realpath $D)")" "$3" $4 $5 $6 >/dev/null 2>&1 &
for i in $(seq 1 ${W:-28800}); do sleep 1; grep -q -E "^VALMIS|^VIRHE osassa" $D/loki_$g.txt 2>/dev/null && exit 0; done; echo "AIKA LOPPUI, Blender jatkaa yhä: $3"; exit 1
