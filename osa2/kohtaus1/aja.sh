# Kohtaus 1 karkeana. aja.sh "3 5 1 7 4 6 2" : renderöi ja maalaa otokset neljä rinnakkain (paidat lasketaan ensimmäisellä kerralla kansioon build/osa2/poika)
export R=build/osa2/ruudut
yksi() { declare -A N=([1]=202 [2]=78 [3]=372 [4]=118 [7]=166 [5]=284 [6]=106); BMAX=4 ./elokuva/aja.sh ../osa2/kohtaus1/kuvaus.py $R/k$1 1500 $1 960x640 16 0:${N[$1]}:2 | tail -1; N=5 .venv/Scripts/python.exe osa2/kohtaus1/maalaus.py $1 $R/k$1 $R/m$1 0:${N[$1]}:2 | tail -1; }
export -f yksi; printf '%s\n' $1 | xargs -P 4 -I{} bash -c 'yksi {}'
