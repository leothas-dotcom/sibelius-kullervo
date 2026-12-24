#!/bin/bash
# Koko elokuvan puuttuvat jaksot pysäytyskuvina: luonnoskuvat.sh jonot.txt [LxK] [näytteet]   (rivi: moduuli lista). Kolme Blenderiä rinnakkain; ajettavaksi uudestaan, jos keskeytyy (ks. luonnoskuvat.py).
export K=${2:-1600x800} N=${3:-12}
yksi() { n=$1; m=$2; l=$3; D=build/elokuva/kuvat/$m/osa$n; mkdir -p $D; S=$(cygpath -w "$PWD/elokuva/kuvaa.py"); rm -f $D/loki_$n.txt
 JATKA=1 ELOKUVA=$m LOKI=loki_$n.txt "$LOCALAPPDATA/Microsoft/WindowsApps/blender-launcher.exe" -b --factory-startup --python "$S" -- "$(cygpath -w "$(realpath $D)")" "$l" $K $N 1 0.5 >/dev/null 2>&1 &
 for i in $(seq 1 3600); do sleep 1; grep -q -E "^VALMIS|^VIRHE osassa" $D/loki_$n.txt 2>/dev/null && exit 0; done; }
export -f yksi
nl -w1 -s' ' "$1" | grep -E "^(${RIVIT:-.*}) " | xargs -P ${G:-3} -L 1 bash -c 'yksi "$0" "$1" "$2"'
grep -h -E "OTOSVIRHE|Error" build/elokuva/kuvat/*/osa*/loki_*.txt; echo KUVAT VALMIIT
