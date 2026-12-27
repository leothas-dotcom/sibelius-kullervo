# Kohtaus 2.  aja.sh "A B C" luonnos : raakaversio (KOHTAUS=2 LAHDE=r kohtaus1/kokoa.py)      aja.sh "A B C" : renderöi ja maalaa, RINNAN kerrallaan
export R=build/osa2/ruudut2 T=${2:-karkea}
yksi() {
  if [ $T = luonnos ]; then LUONNOS=1 BMAX=4 ./elokuva/aja.sh ../osa2/kohtaus2/kuvaus.py $R/r$1 1200 $1 .5 6 0:999:4 | tail -1; return; fi
  BMAX=4 ./elokuva/aja.sh ../osa2/kohtaus2/kuvaus.py $R/k$1 3600 $1 1 16 | tail -1; N=5 .venv/Scripts/python.exe osa2/kohtaus2/maalaus.py $1 $R/k$1 $R/m$1 kaikki | tail -1; }
export -f yksi; printf '%s\n' $1 | xargs -P ${RINNAN:-2} -I{} bash -c 'yksi {}'
