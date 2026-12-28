"""Mikä II osan levytys soi: annotations/levytys_osa2.txt (tai muuttuja LEVYTYS_OSA2). Mikään muu tiedosto ei tiedä levytyksen nimeä.
Uusi levytys: ääni kansioon build/<nimi>/soundtrack.wav, tahdit.py ja viisikko.py mittaavat sen, ja tapahtumat, askeleet, keinu ja teemat mitataan tiedostoihin <mitta>_<nimi>.json samoilla tunnuksilla. Käsis, cuet ja otokset seuraavat itsestään."""
import json
import os
from pathlib import Path

D = Path(__file__).resolve().parent; JUURI = D.parents[1]
LEV = os.environ.get("LEVYTYS_OSA2") or (JUURI / "annotations/levytys_osa2.txt").read_text(encoding="utf8").strip()


def polku(nimi): return JUURI / "annotations" / f"{nimi}_{LEV}.json"                       # ajat, viisikot
def koonti(nimi): return JUURI / "build" / LEV / nimi                                      # ääni ja siitä lasketut piirteet
def aani(): return koonti("soundtrack.wav")


def mitta(nimi):
    """Kuultu ja mitattu data: osa2/musiikki/<nimi>_<levytys>.json, tai ilman nimeä se, joka mitattiin ensimmäisestä levytyksestä."""
    f = D / f"{nimi}_{LEV}.json"; return f if f.exists() else D / f"{nimi}.json"


def lue(f): return json.load(open(f, encoding="utf8"))
