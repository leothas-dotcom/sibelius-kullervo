# Kohtaus 1.  aja.sh "a b c" luonnos : raakaversio ilman maalausta (kansiot k*, sitten LAHDE=k kokoa.py)
#             aja.sh "a b c"         : renderöi ja maalaa otokset kaksi rinnakkain (RINNAN) (paidat lasketaan kerran kansioon build/osa2/poika)
export R=build/osa2/ruudut T=${2:-karkea}
yksi() {
  if [ $T = luonnos ]; then LUONNOS=1 BMAX=4 ./elokuva/aja.sh ../osa2/kohtaus1/kuvaus.py $R/k$1 600 $1 .5 6 0:999:4 | tail -1; return; fi
  BMAX=4 ./elokuva/aja.sh ../osa2/kohtaus1/kuvaus.py $R/k$1 1800 $1 1 16 | tail -1; N=5 .venv/Scripts/python.exe osa2/kohtaus1/maalaus.py $1 $R/k$1 $R/m$1 kaikki | tail -1; }
export -f yksi; printf '%s\n' $1 | xargs -P ${RINNAN:-2} -I{} bash -c 'yksi {}'
