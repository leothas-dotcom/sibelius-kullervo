#!/bin/bash
# Koekuvat kehitettyinä: arkki_filmi.sh "otokset..." ulos.jpg sar lev LxK näytteet ilme      (E = moduuli, KK = oma työkansio, jos ajoja on yhtä aikaa monta)
export KK=${KK:-build/elokuva/cue}; mkdir -p "$KK"; ./elokuva/rinnan.sh "$1" "$KK/raaka.jpg" 4 300 ${5:-640x320} ${6:-16}
.venv/Scripts/python.exe - "$7" "$KK" <<'P'
import shutil, sys; sys.path.insert(0, 'elokuva')
from pathlib import Path
import filmi as F
K = Path(sys.argv[2])
shutil.rmtree(K / 'kf', ignore_errors=True); (K / 'kf').mkdir(parents=True)
for f in (K / 'kk/k').glob('*.jpg'):
    F.kirjoita(K / 'kf' / f.name, F.kehita(F.lue(f), F.ILMEET[sys.argv[1] or F.ilme(f.stem.split('_')[0])], [1])[0])
P
.venv/Scripts/python.exe elokuva/arkki.py $KK/kf $2 ${3:-4} ${4:-480}
