# Yksi ajo koko II osalle (molemmat kohtaukset): osa2/aja.sh "c d e A B" [luonnos]. Pienet kirjaimet = kohtaus 1, isot = kohtaus 2.
# luonnos = karkea versio ilman maalausta (LAHDE=r kokoa.py). JONOT = montako Blenderiä rinnakkain (oletus 2; täysi koko vie noin 2,5 Gt näytönohjaimen muistia kukin). Valmiit ruudut ohitetaan, joten katkenneen ajon voi käynnistää uudestaan.
# Muuttunut otos: poista ensin sen kansiot build/osa2/ruudut*/k<otos> ja m<otos>.
export T=${2:-lopullinen}
otos() { o=$1; case $o in [a-z]) k=1 R=build/osa2/ruudut;; *) k=2 R=build/osa2/ruudut2;; esac; s=$(date +%s)
  if [ $T = luonnos ]; then LUONNOS=1 BMAX=4 ./elokuva/aja.sh ../osa2/kohtaus$k/kuvaus.py $R/r$o 1500 $o .5 6 0:999:2 2>&1 | tail -1 | cut -c1-160 | sed "s/^/$o /"; return; fi
  BMAX=4 ./elokuva/aja.sh ../osa2/kohtaus$k/kuvaus.py $R/k$o 3000 $o 1 16 2>&1 | tail -1 | cut -c1-160 | sed "s/^/$o /"
  N=${N:-4} .venv/Scripts/python.exe osa2/kohtaus$k/maalaus.py $o $R/k$o $R/m$o kaikki 2>&1 | tail -1; echo "$o valmis $(( $(date +%s)-s )) s, maalattu $(ls $R/m$o/*.jpg | wc -l)"; }
export -f otos; printf '%s\n' $1 | xargs -P ${JONOT:-2} -I{} bash -c 'otos {}'
