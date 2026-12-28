r"""Tapahtuman sisäiset lyönnit dataan: .venv\Scripts\python.exe osa2\musiikki\lyonnit.py   (viisikot, askeleet, keinu ja tapahtumien omat kuvaukset -> tapahtumat.json: lyonnit). Ajetaan, kun jokin niistä muuttuu."""
import json
import re
from pathlib import Path
import levy

D = Path(__file__).resolve().parent; f = levy.mitta("tapahtumat"); Q = json.load(open(f, encoding="utf8")); L = Q["tapahtumat"]; by = {x["id"]: x for x in L}; [x.pop("lyonnit", None) for x in L]
lue = lambda p: json.load(open(p, encoding="utf8")); k = lue(levy.mitta("keinu")); V = lue(levy.polku("viisikot"))["viisikot"]
lahin = lambda t, sana: min((x for x in L if sana in x["mita"].lower() or sana in x["laji"]), key=lambda x: abs(x["t"] - t))      # tapahtuma haetaan ajasta ja kuvauksesta, ei tunnuksesta
for t0, sana, z in ((lue(levy.mitta("askeleet"))["nappaykset"][0]["t"], "", [q["t"] for q in lue(levy.mitta("askeleet"))["nappaykset"]]), (k["tritonus"][0], "keinuu tritonusta", sorted(k["tritonus"] + k["g1"])), (k["valissa"][0], "limittyy", k["valissa"]), (k["kello"][0], "kuin kello", k["kello"]), (k["tahdit"][0], "matala aalto velloo", k["tahdit"])): lahin(t0, sana)["lyonnit"] = z
n = 0
for v in (v for v in V if v["lyonnit"]):                                                      # viisikko sille tapahtumalle, joka alkaa sen ensimmäisestä lyönnistä tai sisältää sen
    c = [x for x in L if "lyonnit" not in x and abs(x["t"] - v["lyonnit"][0]) < .13] or [x for x in L if "lyonnit" not in x and abs(x["t"] - v["pitka"]) < .2 and x["loppu"] >= v["lyonnit"][-1] - .3]
    if c: max(c, key=lambda x: ("viisi" in x["mita"].lower() or "toisto" in x["mita"].lower(), x["paino"]))["lyonnit"] = [round(z, 3) for z in v["lyonnit"]]; n += 1
m = 0
for x in L:                                                                                # muut kuvauksessa mainitut hetket (naksut, työnnöt, kumahdukset, neljä pitkää säveltä)
    if "lyonnit" in x: continue
    q = sorted({float(z.replace(",", ".")) for z in re.findall(r"(?<![\d:])\d{1,3}[.,]\d{1,2}(?![\d:])", x["mita"])}); q = [z for z in q if x["t"] - .1 <= z <= x["loppu"] + .1]
    if q: x["lyonnit"] = q; m += 1
Q["huom"] = Q["huom"].split(" lyonnit = ")[0] + " lyonnit = tapahtuman sisällä erikseen kuuluvat hetket järjestyksessä (lyonnit.py)."
json.dump(Q, open(f, "w", encoding="utf8", newline="\n"), ensure_ascii=False, indent=1); print("viisikoita", n, "/", len(V), "muita", m)
