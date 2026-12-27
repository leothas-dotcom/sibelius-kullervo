"""Kohtaus 1 (0:00-0:53, kehto 1): soitetut tapahtumat. Ajat luetaan mitatusta datasta (viisikot_berglund1970_osa2.json, teemat.json), ei keksitä."""
import json
import math
import pathlib

J = pathlib.Path(__file__).resolve().parents[2]
_v = json.load(open(J / "annotations/viisikot_berglund1970_osa2.json", encoding="utf8"))["viisikot"]
_t = {t["nimi"]: [(e["alku"], e["loppu"]) for e in t["esiintymat"]] for t in json.load(open(J / "osa2/musiikki/teemat.json", encoding="utf8"))["teemat"]}


def _viisikko(alku):
    """Lähin mitattu viisikko; jos lyöntejä ei ole mitattu, ne ovat 0,96 s pitkän äänen jälkeen 0,15 s välein (niin kuin mitatut)."""
    q = min(_v, key=lambda x: abs(x["pitka"] - alku))
    return (q["pitka"], q["lyonnit"]) if abs(q["pitka"] - alku) < .3 else (alku, [alku + .97 + .15 * k for k in range(5)])


VIISIKOT = [_viisikko(a) for a, _ in _t["Viisikko"] if a < 43]                             # kuusi heittoa: 2,6 5,6 14,4 17,4 38,4 41,3
VASTAUKSET = [q for q in _t["Laskeva vastaus"] if q[0] < 50]                               # 8,5 20,5 44,3
LAULU = _t["Laskeva laulu"][0]                                                              # 26,3-38,2
AALLOT = [28.6, 31.3, 34.2, 37.1]                                                           # basson H kerran tahdissa (teemat.json, Kehdon keinu)
LOITSU = _t["Loitsu"][0][0]                                                                 # 53,4: tähän kohtaus loppuu
