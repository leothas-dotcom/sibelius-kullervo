#!/bin/bash
# Yöjono: jono.sh [tekijöitä]   Ottaa rivejä tiedostosta build/elokuva/jono.txt (moduuli kansio otos LxK näytteet väli [osa, esim. 2/3]) ylhäältä alkaen, yksi tuore Blender otosta kohti.
# Joka työllä on oma loki: edellisen lokin VALMIS ei saa kuitata uutta. Rivejä voi lisätä ja järjestää kesken ajon. Uusi työ alkaa vasta, kun keskusmuistia on vapaana 8 Gt ja näytönohjaimen muistia käytössä alle 8 Gt. Rivi LOPPU lopettaa. ODOTUS = kuinka monta sekuntia yhtä otosta odotetaan (4K: 86400). Valmiit ruudut ohitetaan, joten jono jatkuu katkoksen jälkeen samalla tiedostolla.
Q=${JONO:-build/elokuva/jono.txt}; T=${JONO:+${JONO%.txt}_tila}; T=${T:-build/elokuva/jono}; mkdir -p $T; touch $Q; G=${1:-2}
ota() { while ! mkdir $T/lukko 2>/dev/null; do sleep .3; done; r=$(head -1 $Q); [ -n "$r" ] && [ "$r" != LOPPU ] && sed -i 1d $Q; rmdir $T/lukko; echo "$r"; }
tilaa() { v=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits); m=$(powershell -NoProfile -Command "[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB)" | tr -d '\r'); [ "$v" -lt ${VMAX:-8000} ] && [ "$m" -ge ${RMIN:-8} ]; }
for ((g=1; g<=G; g++)); do ( sleep $((g*45-40)); while true; do
  until tilaa; do sleep 9; done
  r=$(ota); [ "$r" = LOPPU ] && break; [ -z "$r" ] && { sleep 10; continue; }
  set -- $r; s=$(date +%s); L=j${g}_$s; mkdir -p build/elokuva/$2; echo "$(date +%H:%M) alkaa $1 $3" >> $T/loki.txt
  W=${ODOTUS:-9000} OSA=${7:-1/1} ELOKUVA=$1 ./elokuva/ajaD.sh build/elokuva/$2 "$L" "$3" $4 $5 ${6:-1} || echo "$r" >> $Q      # kesken jäänyt palaa jonon perälle
  grep -h -E "OTOSVIRHE|Error" build/elokuva/$2/loki_$L.txt | sed "s/^/$3 /" >> $T/virheet.txt
  echo "$(date +%H:%M) valmis $1 $3 $(ls build/elokuva/$2/$3 2>/dev/null | wc -l) ruutua $(( $(date +%s)-s )) s" >> $T/loki.txt; sleep 4
done ) & done; wait; echo JONO TYHJÄ
