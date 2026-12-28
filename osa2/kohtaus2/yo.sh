# Koko kohtaus yhdellä Blenderillä (osa2/yksi.sh = II osan yhteinen vuoro): yo.sh "P L T K V O C U". Maalaus kulkee renderöinnin perässä omana työnään; valmiit ruudut ohitetaan, joten katkenneen ajon voi vain käynnistää uudestaan.
R=build/osa2/ruudut2
for o in $1; do
  s=$(date +%s); bash osa2/yksi.sh ../osa2/kohtaus2/kuvaus.py $R/k$o 2300 $o 1 16 2>&1 | tail -1 | sed "s/^/$o /"; echo "$o vuoroineen $(( $(date +%s)-s )) s, ruutuja $(ls $R/k$o/*_valo.npz | wc -l)"
  wait; (N=${N:-4} .venv/Scripts/python.exe osa2/kohtaus2/maalaus.py $o $R/k$o $R/m$o kaikki 2>&1 | tail -1) &
done; wait
