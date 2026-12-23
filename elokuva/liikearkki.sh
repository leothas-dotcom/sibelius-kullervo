#!/bin/bash
# Yhden otoksen liike nopeasti: liikearkki.sh moduuli otos alku loppu ruutuja ulos.jpg [LxK] [sar]   (kolme Blenderiä, ei vaadi valmista videota)
D=build/elokuva/cue/la_$2; rm -rf $D; mkdir -p $D/k; Q=($(awk -v a=$3 -v b=$4 -v n=$5 'BEGIN{for(i=0;i<n;i++)printf "%.3f ",a+(b-a)*i/(n-1)}'))
for g in 0 1 2; do L=""; for ((i=g;i<$5;i+=3)); do L="$L${L:+:}${Q[$i]}"; done; ELOKUVA=$1 ./elokuva/aja.sh kuvaa.py $D/$g 110 "$2@$L" ${7:-384x216} 8 1 0.5 > $D/$g.log 2>&1 & sleep .7; done; wait
grep -h -E "VIRHE|Error" $D/*.log | head; cp $D/?/*.jpg $D/k/; .venv/Scripts/python.exe elokuva/arkki.py $D/k $6 ${8:-6} 320
