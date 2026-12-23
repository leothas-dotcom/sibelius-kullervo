#!/bin/bash
# Koekuvat kehitettyinä: arkki_filmi.sh "otokset..." ulos.jpg sar lev LxK näytteet ilme      (E = moduuli)
./elokuva/rinnan.sh "$1" build/elokuva/cue/raaka.jpg 4 300 ${5:-640x320} ${6:-16}; rm -rf build/elokuva/cue/kf; mkdir -p build/elokuva/cue/kf
.venv/Scripts/python.exe - "$7" <<'P'
import sys; sys.path.insert(0, 'elokuva')
from pathlib import Path
import filmi as F
for f in Path('build/elokuva/cue/kk/k').glob('*.jpg'):
    F.kirjoita(Path('build/elokuva/cue/kf') / f.name, F.kehita(F.lue(f), F.ILMEET[sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] else F.ilme(f.stem.split('_')[0])], [1])[0])
P
.venv/Scripts/python.exe elokuva/arkki.py build/elokuva/cue/kf $2 ${3:-4} ${4:-480}
