#!/bin/bash
# Korjatut otokset pääajon perään: korjaa.sh pääkansio korjauskansio LxK näytteet "lista1" "lista2" "lista3"
# Jono k lähtee, kun pääajosta on valmistunut k Blenderiä: näytönohjaimessa on aina enintään kolme. Lopuksi ruudut siirtyvät pääkansioon.
A=$1; B=$2; L=$3; N=$4; shift 4; mkdir -p $B; k=0
for l in "$@"; do k=$((k+1)); ( until [ $(cat $A/loki_*.txt 2>/dev/null | grep -c -E "^VALMIS|^VIRHE osassa") -ge $k ]; do sleep 3; done; ./elokuva/ajaD.sh $B $k "$l" $L $N 1 ) & done; wait
grep -h -E "OTOSVIRHE|Error|^VIRHE" $B/loki_*.txt && exit 1
for l in "$@"; do for o in ${l//,/ }; do mkdir -p $A/$o; cp $B/$o/*.jpg $A/$o/; done; done; echo "KORJATTU: $*"
