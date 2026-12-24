#!/bin/bash
# yksi Blender: kirjoittaa ruudut kansioon D/<otos>/ ja lokin D/loki_g.txt; odottaa valmistumista (tai huomaa, että Blender on kuollut: silloin palautus 2)
D=$1; g=$2; O=$3; S=$(cygpath -w "$PWD/elokuva/kuvaa.py"); rm -f $D/loki_$g.txt; W_=$(cygpath -w "$(realpath $D)")
LOKI=loki_$g.txt "$LOCALAPPDATA/Microsoft/WindowsApps/blender-launcher.exe" -b --factory-startup --python "$S" -- "$W_" "$3" $4 $5 $6 >/dev/null 2>&1 &
elossa() { powershell -NoProfile -Command "@(Get-CimInstance Win32_Process -Filter \"Name='blender.exe'\" | ? { \$_.CommandLine.Contains('$W_ $O ') }).Count" | tr -d '\r'; }
poissa=0; for i in $(seq 1 ${W:-28800}); do sleep 1; grep -q -E "^VALMIS|^VIRHE osassa" $D/loki_$g.txt 2>/dev/null && exit 0
  if [ $((i % 60)) = 0 ]; then [ "$(elossa)" = 0 ] && poissa=$((poissa+1)) || poissa=0; [ $poissa -ge 2 ] && { echo "BLENDER KUOLI: $3"; exit 2; }; fi; done; echo "AIKA LOPPUI, Blender jatkaa yhä: $3"; exit 1
