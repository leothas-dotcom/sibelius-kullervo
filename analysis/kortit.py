"""Cue-kortit: yksi markdown-kortti per kohtaus datasta (ei tulkintaa).

Ajo:       .venv\\Scripts\\python.exe -I analysis\\kortit.py
Tarkistus: .venv\\Scripts\\python.exe -I analysis\\kortit.py --tarkista
Kortit: runs/kortit/K01.md ... K21.md + yhteenveto.md. Viimeinen sarake (KUVAN VASTINE) jaetaan ohjaajalle.
"""
import json, sys, re
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
ANN = ROOT / "annotations"
OUT = ROOT / "runs" / "kortit"

# Kohtausrajat (alku, loppu) sekunteina. Raja kuuluu alkavalle kohtaukselle. MUOKKAA TÄSTÄ.
RAJAT = [
    ("K01", 0.0, 7.1), ("K02", 7.1, 29.6), ("K03", 29.6, 72.0), ("K04", 72.0, 88.94),
    ("K05", 88.94, 115.4), ("K06", 115.4, 162.0), ("K07", 162.0, 188.91), ("K08", 188.91, 224.87),
    ("K09", 224.87, 267.98), ("K10", 267.98, 302.24), ("K11", 302.24, 328.92), ("K12", 328.92, 388.02),
    ("K13", 388.02, 415.11), ("K14", 415.11, 437.8), ("K15", 437.8, 484.0), ("K16", 484.0, 536.5),
    ("K17", 536.5, 614.87), ("K18", 614.87, 672.72), ("K19", 672.72, 711.0), ("K20", 711.0, 721.89),
    ("K21", 721.89, 774.2),
]
VASTINE_OTSIKKO = "KUVAN VASTINE"


def mss(t):
    m = int(t // 60)
    return f"{m}:{t - 60 * m:04.1f}".replace(".", ",")


def lataa(nimi):
    return json.load(open(ANN / nimi, encoding="utf-8"))


def cue_aika(c):
    return c["t"] if "t" in c else c["alku"]


def cue_kesto(c):
    if "alku" in c and "loppu" in c:
        return f"{c['loppu'] - c['alku']:.2f} s"
    return "–"


def kuvaus(c):
    o = []
    if c.get("kaista"):
        o.append(f"kaista {c['kaista']}")
    if c.get("suunta"):
        o.append(f"suunta {c['suunta']}")
    if c.get("tyyppi"):
        o.append(str(c["tyyppi"]))
    if "taso0" in c and "taso1" in c:
        o.append(f"taso {c['taso0']:.2f}→{c['taso1']:.2f}")
    elif "taso" in c:
        o.append(f"taso {c['taso']:.2f}")
    if c.get("merkki0") or c.get("merkki1"):
        o.append(f"{c.get('merkki0','?')}→{c.get('merkki1','?')}")
    elif c.get("merkki"):
        o.append(str(c["merkki"]))
    if "muutos_db" in c:
        o.append(f"{c['muutos_db']:+.1f} dB")
    elif "nousu_db" in c:
        o.append(f"nousu {c['nousu_db']:+.1f} dB")
    if "bpm0" in c:
        o.append(f"{c['bpm0']:.0f}→{c['bpm1']:.0f} bpm")
    if "pituus_s" in c:
        o.append(f"pituus {c['pituus_s']} s")
    if c.get("varmuus"):
        o.append(str(c["varmuus"]))
    return "; ".join(o).replace("|", "/")


def osuu(a, b, k0, k1):
    """Väli [a,b] leikkaa kohtauksen [k0,k1)."""
    return a < k1 and b > k0


def kohtaus_cuet(cuet):
    """Jokainen cue täsmälleen yhteen kohtaukseen (raja kuuluu alkavalle)."""
    res = {k: [] for k, _, _ in RAJAT}
    ulos = []
    for c in cuet:
        t = cue_aika(c)
        for k, a, b in RAJAT:
            if a <= t < b:
                res[k].append(c)
                break
        else:
            ulos.append(c)
    for v in res.values():
        v.sort(key=cue_aika)
    return res, ulos


def luo():
    cd = lataa("cuet_kullervo1.json")
    cuet = cd["cuet"]
    teemat = lataa("teemat_kullervo1.json")["teemat"]
    jaksot = lataa("ankkurit_kullervo1.json")["jaksot"]
    ryhmat = lataa("soitinryhmat_kullervo1.json")["jaksot"]
    ilman_id = [c for c in cuet if not c.get("id")]
    res, ulos = kohtaus_cuet(cuet)
    OUT.mkdir(parents=True, exist_ok=True)
    matriisi = {}
    for k, a, b in RAJAT:
        L = [f"# {k}  {a:g}–{b:g} s  ({mss(a)}–{mss(b)}), kesto {b - a:.2f} s", ""]
        L += ["## Jaksot (ankkurit)", "",
              "| id | väli | sävellaji (mitattu, r) | taso_ka | luonne |", "|---|---|---|---|---|"]
        for j in jaksot:
            if osuu(j["alku_s"], j["loppu_s"], a, b):
                L.append(f"| {j['id']} | {mss(j['alku_s'])}–{mss(j['loppu_s'])} | {j.get('savellaji_mitattu','')} "
                         f"| {j.get('taso_ka','')} | {j.get('luonne','')} |".replace("\n", " "))
        L += ["", "## Teemaesiintymät", "",
              "| id | teema | alku–loppu | varmuus |", "|---|---|---|---|"]
        rivit = []
        for tm in teemat:
            for e in tm.get("esiintymat", []):
                if osuu(e["alku"], e["loppu"], a, b):
                    rivit.append((e["alku"], f"| {e.get('id','(ei id)')} | {tm['id']} | "
                                  f"{mss(e['alku'])}–{mss(e['loppu'])} ({e['alku']:.2f}–{e['loppu']:.2f} s) | "
                                  f"{e.get('varmuus','')} |".replace("\n", " ")))
        L += [r for _, r in sorted(rivit)]
        L += ["", "## Soitinryhmät", "",
              "| alku–loppu | kantaja | tausta | varmuus |", "|---|---|---|---|"]
        for r in ryhmat:
            if osuu(r["alku"], r["loppu"], a, b):
                L.append(f"| {mss(r['alku'])}–{mss(r['loppu'])} | {r.get('kantaja')} | {r.get('tausta')} | {r.get('varmuus')} |")
        L += ["", "## Cue-taulukko", "",
              f"| # | aika m:ss,s | id | laji | kesto | voima01 | data | {VASTINE_OTSIKKO} |",
              "|---|---|---|---|---|---|---|---|"]
        laskuri = Counter()
        for i, c in enumerate(res[k], 1):
            laskuri[c["laji"]] += 1
            L.append(f"| {i} | {mss(cue_aika(c))} | {c.get('id','(EI ID)')} | {c['laji']} | {cue_kesto(c)} "
                     f"| {c.get('voima01','')} | {kuvaus(c)} |  |")
        L += ["", f"## Laskuri: {len(res[k])} cueta", ""]
        for laji, n in sorted(laskuri.items()):
            L.append(f"- {laji}: {n}")
        (OUT / f"{k}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
        matriisi[k] = laskuri
    lajit = sorted({c["laji"] for c in cuet})
    Y = ["# Yhteenveto: kohtaus × cue-laji", "",
         "| kohtaus | " + " | ".join(lajit) + " | yht |", "|---|" + "---|" * (len(lajit) + 1)]
    kok = 0
    for k, _, _ in RAJAT:
        s = sum(matriisi[k].values())
        kok += s
        Y.append(f"| {k} | " + " | ".join(str(matriisi[k].get(l, 0) or "") for l in lajit) + f" | {s} |")
    Y.append("| **yht** | " + " | ".join(str(sum(matriisi[k].get(l, 0) for k, _, _ in RAJAT)) for l in lajit) + f" | **{kok}** |")
    Y += ["", f"Kortit yhteensä: {kok}. Cuet-tiedosto: {len(cuet)}. "
          + ("TÄSMÄÄ." if kok == len(cuet) and not ulos else "EI TÄSMÄÄ."),
          f"Kohtausrajojen ulkopuolella: {len(ulos)}. Cuet ilman id:tä: {len(ilman_id)}."]
    if ulos:
        Y.append("Ulkopuolella (id, t): " + ", ".join(f"{c.get('id')}@{cue_aika(c)}" for c in ulos))
    (OUT / "yhteenveto.md").write_text("\n".join(Y) + "\n", encoding="utf-8")
    print(f"kortit {kok}/{len(cuet)}, ulkona {len(ulos)}, ilman id {len(ilman_id)}")


def tarkista():
    yht = [0, 0]
    for k, _, _ in RAJAT:
        p = OUT / f"{k}.md"
        if not p.exists():
            print(f"{k}: kortti puuttuu")
            continue
        tyhja = kaikki = 0
        osio = False
        for rivi in p.read_text(encoding="utf-8").splitlines():
            if rivi.startswith("## "):
                osio = rivi.startswith("## Cue-taulukko")
                continue
            if osio and rivi.startswith("|") and not rivi.startswith("| #") and not rivi.startswith("|---"):
                solut = rivi.strip().split("|")[1:-1]
                kaikki += 1
                if not solut[-1].strip():
                    tyhja += 1
        yht[0] += tyhja
        yht[1] += kaikki
        print(f"{k}: tyhjiä {tyhja} / {kaikki}")
    print(f"YHT: tyhjiä {yht[0]} / {yht[1]}")


if __name__ == "__main__":
    tarkista() if "--tarkista" in sys.argv else luo()
