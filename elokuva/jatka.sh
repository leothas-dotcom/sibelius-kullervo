#!/bin/bash
# Jatkaa jakson siitä, mihin se jäi (myös koneen uudelleenkäynnistyksen jälkeen): jatka.sh moduuli kansio [LxK] [näytteet]
# Renderöi vain puuttuvat ruudut, kehittää ne kansioon <kansio>_filmi ja kertoo, jos jotain jäi vajaaksi. Esim. jatka.sh metsa aalto2_hd
M=$1; A=build/elokuva/$2; K=${3:-1600x800}; N=${4:-18}; G=${G:-3}; F=${FILMI:-${A%_hd}_filmi}; P=.venv/Scripts/python.exe; g=0; mkdir -p $A
[ -f $A/otokset.json ] || ELOKUVA=$M ./elokuva/aja.sh kuvaa.py $A 60 ei_mitaan $K $N 1 > /dev/null
while read l; do [ -n "$l" ] && { g=$((g+1)); ELOKUVA=$M ./elokuva/ajaD.sh $A $g "$l" $K $N 1 & sleep .7; }; done < <($P elokuva/puuttuu.py $A $G | tr -d '\r'); wait
grep -h -E "OTOSVIRHE|Error" $A/loki_*.txt
$P elokuva/puuttuu.py $A 1 > $A/kesken.txt; [ -s <(tr -d '[:space:]' < $A/kesken.txt) ] && echo "VAJAA: $(cat $A/kesken.txt)"
$P elokuva/filmi.py $A $F
