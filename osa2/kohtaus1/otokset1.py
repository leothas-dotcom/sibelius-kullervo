"""Kohtaus 1 (0:00-0:53, kehto 1): otokset ja jokainen soitettu tapahtuma. Ajat luetaan mitatusta datasta (viisikot_berglund1970_osa2.json, teemat.json), ei keksitä."""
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
LENTO = .35                                                                                 # kivi irtoaa näin paljon ennen ensimmäistä hyppyä
HEITOT = [dict(irti=l[0] - LENTO, lyonnit=l) for _, l in VIISIKOT]
OTOKSET = dict(A=(2.5, LAULU[0]), B=(LAULU[0], 38.2), C=(38.2, 48.5), D=(48.5, LOITSU))


def pomput(k, KA=None, viides=None):
    """Heiton k viisi hyppypistettä vedessä [(t, x, y)]. Viimeisen heiton viides hyppy osuu poikasen viereen (viides)."""
    import paikat1 as P
    px, py = P.POIKA; kx, ky = P.HEITTO
    if viides is not None and k == len(HEITOT) - 1:
        kx, ky = viides; m = math.hypot(kx - px, ky - py); d = [m - 5.2, m - 3.5, m - 2.0, m - .85, m]
    else:
        d = [x * (1 + .03 * ((k * 7) % 3 - 1)) for x in P.POMPUT]
    s = math.hypot(kx - px, ky - py); u = ((kx - px) / s, (ky - py) / s)
    return [(t, px + u[0] * r, py + u[1] * r) for t, r in zip(HEITOT[k]["lyonnit"], d)]
