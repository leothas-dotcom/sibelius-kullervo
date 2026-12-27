"""Mikä levytys soi: annotations/levytys.txt (tai muuttuja LEVYTYS). Kaikki kuva ja kokoaminen lukee ajat ja äänen tämän kautta, mitään levytyksen nimeä ei kirjoiteta muualle."""
import json
import os
from pathlib import Path

JUURI = Path(__file__).resolve().parent.parent
LEV = os.environ.get("LEVYTYS") or (JUURI / "annotations" / "levytys.txt").read_text(encoding="utf8").strip()


def data(nimi):
    """annotations/<nimi>_<levytys>.json"""
    return json.load(open(JUURI / "annotations" / f"{nimi}_{LEV}.json", encoding="utf8"))


def koonti(nimi):
    """build/<levytys>/<nimi>: ääni, kanavat ja spektri"""
    return JUURI / "build" / LEV / nimi


def aani():
    """Levyn ääni. Jos sitä ei vielä ole, koeversiossa soi vanha levytys venytettynä samoihin aikoihin (koeaani.wav)."""
    a = koonti("soundtrack.wav")
    return a if a.exists() else koonti("koeaani.wav")


LEIMA = JUURI / "build" / "elokuva" / "tarkistettu.txt"


def _riippuu(jakso):
    """Tiedostot, joista jakso (alku, metsa, harju, paluu, koti) syntyy: sen oma otoslista ja kaikki, mitä se tuo, tuontien tuonnit mukaan lukien."""
    import re
    F = {p.stem: p for p in (JUURI / "elokuva").glob("*.py")}
    S, J = set(), [jakso]
    while J:
        q = J.pop()
        if q not in S:
            S.add(q)
            for m in re.finditer(r"^\s*(?:import\s+(.+)|from\s+(\w+)\s+import)", F[q].read_text(encoding="utf-8"), re.M):
                J += [n for n in (x.strip().split(" ")[0] for x in (m.group(1) or m.group(2)).split("#")[0].split(",")) if n in F]
    return S


def jalki(jakso=None):
    """Koodin ja musiikin datan sormenjälki: tarkistus.py kirjoittaa sen, kun koko elokuva meni läpi, ja koko.py vertaa siihen ennen kuin video saa puhtaan nimen. jakso: vain ne tiedostot, joista jakso riippuu, joten kesän muutos ei vanhenna metsän mittausta."""
    import hashlib
    h, S = hashlib.sha1(), _riippuu(jakso) if jakso else None
    for f in sorted([*(JUURI / "elokuva").glob("*.py"), *(JUURI / "annotations").glob(f"*_{LEV}.json")]):
        if S is not None and f.suffix == ".py" and f.stem not in S:
            continue
        if f.name not in ("tarkistus.py", "mittaa.py", "lapaisy.py", "koko.py", "arkit.py", "ajoitus.py", "listaa.py", "sovitus.py", "valke.py", "kadet.py", "hartiat.py", "tallennehaku.py"): h.update(f.name.encode() + f.read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()[:12]
