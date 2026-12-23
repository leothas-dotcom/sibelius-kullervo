#!/bin/bash
# Koekuvia rinnakkain: kokeile.sh ulos.jpg LxK näytteet osuudet otos otos ...   (4 Blenderiä kerrallaan)
U=$1; K=$2; N=$3; Q=$4; shift 4; D=build/elokuva/koe_$$; mkdir -p $D
A=("$@"); G=4; for ((g=0; g<G; g++)); do L=""; for ((i=g; i<${#A[@]}; i+=G)); do L="$L${L:+,}${A[$i]}"; done; [ -n "$L" ] && (./elokuva/aja.sh kuvaa.py $D/$g ${W:-105} $L $K $N 1 $Q | grep -v "^[0-9]" | tail -${R:-6}) & sleep .7; done; wait
mkdir -p $D/k; cp $D/?/*.jpg $D/k/ 2>/dev/null; .venv/Scripts/python.exe elokuva/arkki.py $D/k $U ${S:-4} ${P:-640}; echo "kuvia $(ls $D/k | wc -l) -> $U"; rm -rf $D
