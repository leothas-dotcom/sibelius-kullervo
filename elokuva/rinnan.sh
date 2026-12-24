#!/bin/bash
# koekuvat.sh lista(rivit "a@.. b@..") ulos.jpg [sar] [lev] [LxK] [nayte]: jokainen sana oma Blender-jono, 3 rinnakkain
D=${KK:-build/elokuva/cue}/kk; rm -rf $D; mkdir -p $D; n=0
for L in $1; do n=$((n+1)); ELOKUVA=${E:-metsa} ./elokuva/aja.sh kuvaa.py $D/$n ${W:-230} "$L" ${5:-640x360} ${6:-10} 1 0.5 > $D/$n.log 2>&1 & sleep .7; done; wait
grep -h -E "VIRHE|Error|error" $D/*.log | head -20; grep -h -B3 "Error" $D/*.log | grep "File" | tail -8
mkdir -p $D/k; cp $D/*/*.jpg $D/k/; .venv/Scripts/python.exe elokuva/arkki.py $D/k $2 ${3:-3} ${4:-600}; ls $D/k | wc -l
