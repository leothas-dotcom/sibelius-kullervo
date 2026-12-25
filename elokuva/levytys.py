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
