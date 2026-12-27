# Koko kohtaus yhdellä Blenderillä: yo.sh "B A C H G F E D". Maalaus kulkee renderöinnin perässä omana työnään.
R=build/osa2/ruudut2
for o in $1; do
  BMAX=4 ./elokuva/aja.sh ../osa2/kohtaus2/kuvaus.py $R/k$o 7200 $o 1 16 | tail -1 | sed "s/^/$o /"
  (N=${N:-4} .venv/Scripts/python.exe osa2/kohtaus2/maalaus.py $o $R/k$o $R/m$o 0:999:1) &
done; wait
