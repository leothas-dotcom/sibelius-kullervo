#!/bin/bash
# Ajaa Blender-skriptin käynnistimen kautta ja odottaa lokin riviä VALMIS tai VIRHE.  aja.sh skripti.py uloskansio [odotus_s] [lisäarvot...]
S=$(cygpath -w "$PWD/elokuva/$1"); O=$2; W=${3:-90}; mkdir -p "$O"; rm -f "$O/loki.txt"
"$LOCALAPPDATA/Microsoft/WindowsApps/blender-launcher.exe" -b --factory-startup --python "$S" -- "$(cygpath -w "$(realpath "$O")")" "${@:4}" >/dev/null 2>&1 &
for i in $(seq 1 $((W*2))); do sleep .5; grep -q -E "VALMIS|VIRHE" "$O/loki.txt" 2>/dev/null && break; done
cat "$O/loki.txt"
