#!/bin/bash
# Koko jakso karkeana ja äänen kanssa: luonnos.sh ulos.mp4 LxK näytteet väli [otokset]   (G Blenderiä rinnakkain, oletus 3: neljä täyttää näytönohjaimen muistin ja hidastaa; jatkaa keskeytyneestä)
U=$1; K=$2; N=$3; V=$4; D=build/elokuva/${5:-luonnos}; mkdir -p $D
A=(${6:-01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27})
G=${G:-3}; for ((g=0; g<G; g++)); do L=""; for ((i=g; i<${#A[@]}; i+=G)); do L="$L${L:+,}${A[$i]}"; done; [ -n "$L" ] && (mkdir -p $D/loki$g; S=$(cygpath -w "$PWD/elokuva/kuvaa.py"); rm -f $D/loki$g.txt
 ./elokuva/ajaD.sh "$D" $g "$L" $K $N $V) & sleep .7; done; wait
grep -h -E "OTOSVIRHE|Error" $D/loki_*.txt; .venv/Scripts/python.exe elokuva/kokoa.py $D $U $V
