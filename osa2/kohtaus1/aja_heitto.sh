R=build/osa2/ruudut
BMAX=4 ./elokuva/aja.sh ../osa2/kohtaus1/heitto.py $R/heitto 420 960x640 32 0:0:2 paita | tail -1
[ -f build/osa2/poika/paita_heitto.npy ] || { echo "ei paitaa"; exit 1; }
for v in "a 0:66:2" "b 66:132:2"; do set -- $v; (BMAX=4 ./elokuva/aja.sh ../osa2/kohtaus1/heitto.py $R/heitto_$1 560 960x640 32 $2 | tail -1) & sleep 4; done; wait
mkdir -p $R/h; mv $R/heitto_a/0*.* $R/heitto_b/0*.* $R/h/; cp $R/heitto_a/kohdat.npz $R/heitto_a/kamera.npz $R/h/; N=10 .venv/Scripts/python.exe osa2/kohtaus1/heitto_maalaus.py $R/h $R/hm 0:132:2 | tail -1; ls $R/hm | wc -l
