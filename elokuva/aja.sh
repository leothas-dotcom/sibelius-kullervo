#!/bin/bash
# Ajaa Blender-skriptin käynnistimen kautta ja odottaa lokin riviä VALMIS tai VIRHE.  aja.sh skripti.py uloskansio [odotus_s] [lisäarvot...]
# Koko koneella pyörii enintään BMAX (oletus 4) Blenderiä yhtä aikaa: muut odottavat vuoroaan. Liian monta kerralla täytti muistin ja kaatoi työt 24.12.
S=$(cygpath -w "$PWD/elokuva/$1"); O=$2; W=${3:-90}; mkdir -p "$O"; rm -f "$O/loki.txt"
V=build/elokuva/vuoro; mkdir -p build/elokuva
for i in $(seq 1 600); do
  if mkdir $V 2>/dev/null; then
    [ "$(tasklist //FI "IMAGENAME eq blender.exe" 2>/dev/null | grep -c blender.exe)" -lt "${BMAX:-4}" ] && break
    rmdir $V 2>/dev/null
  else
    [ -n "$(find $V -maxdepth 0 -mmin +1 2>/dev/null)" ] && rmdir $V 2>/dev/null
  fi
  sleep 1.$((RANDOM % 9))
done
"$LOCALAPPDATA/Microsoft/WindowsApps/blender-launcher.exe" -b --factory-startup --python "$S" -- "$(cygpath -w "$(realpath "$O")")" "${@:4}" >/dev/null 2>&1 &
sleep 1.5; rmdir $V 2>/dev/null
for i in $(seq 1 $((W*2))); do sleep .5; grep -q -E "VALMIS|VIRHE" "$O/loki.txt" 2>/dev/null && break; done
cat "$O/loki.txt"
