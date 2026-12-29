r"""Juonen hetket musiikista: jokaisella käsiksen hetkellä on nimi ja tapahtuma, josta sen aika tulee.
cuet.json: nimi, kohtaus, kasis (aika niin kuin se lukee käsiksessä), tapahtuma (tunnus tapahtumat.json:ssa), kohta ("alku", "loppu" tai sekunteja alusta), teko.
Koodissa: from cuet import cue; cue("puukko_jarven_pohjaan") -> sekunti. Aikoja ei kirjoiteta koodiin: kun levytys vaihtuu, tapahtumat.json mitataan uudestaan ja kaikki seuraa.
Tarkistus: .venv\Scripts\python.exe osa2\musiikki\cuet.py   (käsis <-> cuet <-> tapahtumat <-> ääni <-> otokset)"""
import bisect
import json
import re
import sys
from pathlib import Path
import levy

D = Path(__file__).resolve().parent; OSA2 = D.parent
E = {x["id"]: x for x in json.load(open(levy.mitta("tapahtumat"), encoding="utf8"))["tapahtumat"]}
CUET = json.load(open(D / "cuet.json", encoding="utf8"))["cuet"] if (D / "cuet.json").exists() else []; _n = {c["nimi"]: c for c in CUET}
aika = lambda t: f"{int(t) // 60}:{int(t) % 60:02d}"


def hetki(x):
    """Tapahtuman tarkka hetki: mitattu aluke, kun se on selvä ja lähellä kuultua; muuten kuultu aika."""
    m = x.get("mitattu"); return m["t"] if m and m["vahvuus"] >= 4 and abs(m["t"] - x["t"]) <= .22 else float(x["t"])


def aika_cuelle(c):
    x = E[c["tapahtuma"]]; k = c.get("kohta", "alku"); return round(hetki(x) if k == "alku" else float(x["loppu"]) if k == "loppu" else hetki(x) + float(k), 3)


def cue(nimi, siirto=0.0, n=None):
    """Hetki musiikista sekunteina: cue("puukko_jarven_pohjaan") = juonen hetki, cue("2.21a") = tapahtuma tunnuksella, n = monesko lyönti sen sisällä (1, 2, ...), siirto = liikkeen oma kesto siitä eteenpäin (s)."""
    c = _n.get(nimi); x = E[c["tapahtuma"] if c else nimi]; t = float(x["lyonnit"][n - 1]) if n else aika_cuelle(c) if c else hetki(x); return round(t + siirto, 3)


def puolinuotti(t):
    """Monesko puolinuotti soi hetkellä t (0 = osan ensimmäinen, murto-osa = kuinka pitkällä se on), tahtikartasta: basson keinu ja muu sykkivä kulkee tästä, ei vakiotempolla."""
    if not _P: _P.extend(q[0] for q in json.load(open(levy.polku("ajat"), encoding="utf8"))["puolinuotit"])
    i = max(0, min(len(_P) - 2, bisect.bisect_right(_P, t) - 1)); return i + (t - _P[i]) / (_P[i + 1] - _P[i])


_P = []


def ruutu(alku, hetki, loppu=False):
    """Hetken ruutunumero (24/s) otoksen alusta, parilliseen pyöristettynä: maalattu kuva vaihtuu joka toisella ruudulla. loppu=True: väli päättyy vasta tämän jälkeen."""
    return 2 * round((hetki - alku) * 12) + bool(loppu)


def otoslista():
    """Otoslista (otoslista.json: vain vuorossa olevat kohtaukset), hetket sekunteina musiikista: lisää kentät t0 ja t1."""
    L = json.load(open(OSA2 / "otoslista.json", encoding="utf8"))["otokset"]; h = lambda v: cue(v["cue"], v.get("siirto", 0.0), v.get("n")); [o.update(t0=h(o["alku"]), t1=h(o["loppu"])) for o in L]; return L


def kasiksen_ajat():
    """(kohtaus, aika tekstinä, teksti sen perässä) järjestyksessä. Viittaukset toiseen kohtaan ("kuin 1:27") eivät ole hetkiä."""
    s = (OSA2 / "KASIKIRJOITUS.md").read_text(encoding="utf8").split("\n---\n")[0]; koh, R = 0, []
    for par in s.split("\n"):
        k = re.match(r"## (\d+)\.", par)
        if k: koh = int(k[1]); continue
        if par.startswith("#"): continue
        for m in re.finditer(r"\b(\d{1,2}):(\d\d)\b", par):
            if re.search(r"kuin \**$", par[:m.start()]): continue
            R.append((koh, f"{int(m[1])}:{m[2]}", par[m.end():m.end() + 70].strip(" *,:.")))
    return R


def tarkista():
    V = []; K = kasiksen_ajat(); on = {}
    for c in CUET:
        if c["tapahtuma"] not in E: V.append(f"{c['nimi']}: tapahtumaa {c['tapahtuma']} ei ole"); continue
        t = aika_cuelle(c); on.setdefault((c["kohtaus"], c["kasis"]), []).append(c)
        if aika(t) != c["kasis"] and abs(t - sum(int(q) * 60 ** i for i, q in enumerate(reversed(c["kasis"].split(":"))))) > .06: V.append(f"{c['nimi']}: käsis {c['kasis']}, musiikki {aika(t)} ({t:.2f} s)")
        if E[c["tapahtuma"]]["varmuus"] == "epävarma": V.append(f"{c['nimi']}: tapahtuma {c['tapahtuma']} on epävarma")
    for koh, a, txt in K:
        if (koh, a) not in on: V.append(f"kohtaus {koh}, {a}: ei cueta ({txt})")
    for q in on: 
        if q not in {(k, a) for k, a, _ in K}: V.append(f"cue {on[q][0]['nimi']}: hetkeä {q[1]} ei ole käsiksen kohtauksessa {q[0]}")
    if len(_n) != len(CUET): V.append("kahdella cuella on sama nimi")
    for p in sorted(OSA2.rglob("*.py")):                                                    # nimi, jota ei enää ole: käsis muuttui, mutta koodi jäi vanhaan
        if "vanhat" in p.parts: continue
        V += [f"{p.name}: tuntematon cue {n}" for n in sorted({m for l in p.read_text(encoding="utf8").split("\n") if '"""' not in l and "Koodissa:" not in l for m in re.findall(r'\bcue\("([^"]+)"', l)}) if n not in _n and n not in E and n != "nimi" and "{" not in n]
    print(f"käsiksessä {len(K)} hetkeä, cueita {len(CUET)}, tapahtumia {len(E)}"); [print(" -", v) for v in V]; print("KAIKKI OSUU" if not V else f"{len(V)} korjattavaa"); return not V


def paivita_teot():
    """Cuen teko kirjoitetaan aina nykyisestä käsiksestä: teksti ajan perässä seuraavaan aikaan asti."""
    s = (OSA2 / "KASIKIRJOITUS.md").read_text(encoding="utf8").split("\n---\n")[0]; koh, X = 0, {}
    for par in s.split("\n"):
        k = re.match(r"## (\d+)\.", par)
        if k: koh = int(k[1]); continue
        A = [m for m in re.finditer(r"\b(\d{1,2}:\d\d)\b", par) if not re.search(r"kuin \**$", par[:m.start()])]
        for m, n in zip(A, A[1:] + [None]): X.setdefault((koh, m[1]), re.sub(r"\s+", " ", par[m.end():n.start() if n else len(par)].replace("**", "")).strip(" ,:"))
    f = D / "cuet.json"; q = json.load(open(f, encoding="utf8"))
    for c in q["cuet"]: c["teko"] = X.get((c["kohtaus"], c["kasis"]), c["teko"])
    json.dump(q, open(f, "w", encoding="utf8", newline="\n"), ensure_ascii=False, indent=1); return len(X)


def leikkaukset(raja=.08):
    """Osuuko jokainen leikkaus mitattuun tapahtumaan: otokset (kohtaukset 1-5) ja otoslista. Palauttaa myös sattuman osuuden: kuinka suuri osa ajasta on rajan sisällä jostakin tapahtumasta. Jos se on lähellä sataa, testi ei kerro mitään."""
    import importlib.util
    A = {float(x["t"]) for x in E.values()} | {x["mitattu"]["t"] for x in E.values() if x.get("mitattu")} | {float(x["loppu"]) for x in E.values() if x["paino"] >= 2} | {q["t"] for q in json.load(open(levy.mitta("askeleet"), encoding="utf8"))["nappaykset"]}
    k = json.load(open(levy.mitta("keinu"), encoding="utf8")); A |= {t for n in ("tritonus", "g1", "valissa", "kello", "tahdit") for t in k[n]}
    for x in E.values(): A |= {q for q in (float(z.replace(",", ".")) for z in re.findall(r"(?<![\d:])\d{1,3}[.,]\d{1,2}(?![\d:])", x["mita"])) if x["t"] - .1 <= q <= x["loppu"] + .1}      # tapahtuman sisällä mainitut lyönnit
    for v in json.load(open(levy.polku("viisikot"), encoding="utf8"))["viisikot"]: A |= set(v["lyonnit"])
    L = []
    for nimi in ("kohtaus1", "kohtaus2"):
        sys.path.insert(0, str(OSA2 / nimi)); q = importlib.util.spec_from_file_location("o_" + nimi, OSA2 / nimi / "otokset.py"); m = importlib.util.module_from_spec(q); q.loader.exec_module(m); L += [(n, m.OTOKSET[n].get("nakyy", m.OTOKSET[n]["t"][0])) for n in list(m.JARJESTYS) + list(getattr(m, "JARJESTYS5", []))]
    L += [(f"kohtaus {o['kohtaus']}", o["t0"]) for o in otoslista()]
    B = sorted(A); peitto = sum(min(b + raja, c - raja if c - raja > b + raja else (b + c) / 2) - b + min(raja, (c - b) / 2) for b, c in zip(B, B[1:])) / (B[-1] - B[0])
    return len(L), peitto, [(n, t, round(min((a - t for a in A), key=abs), 2)) for n, t in L if t > .1 and min(abs(a - t) for a in A) > raja]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["teot"]: print("tekoja", paivita_teot()); sys.exit()
    import kovakoodi; sys.path.insert(0, str(OSA2)); import hakemisto
    ok = tarkista(); n, pe, V = leikkaukset(); O = otoslista(); auk = [(a["kohtaus"], a["t1"], b["t0"]) for a, b in zip(O, O[1:]) if abs(a["t1"] - b["t0"]) > .001]; KO = kovakoodi.etsi()
    print(f"leikkauksia {n}, irti musiikista {len(V)} (sattumalta osuisi {100 * pe:.0f} %)" + "".join(f"\n - {a} {aika(t)} ({t:.2f} s), lähin tapahtuma {e:+.2f} s" for a, t, e in V)); print(f"otoslistan aukkoja {len(auk)}", auk[:5] or "")
    [print(f" - {f.name}:{x.lineno} | {r}") for f, x, _, r in KO[:20]]; print(f"kovakoodattuja aikoja {len(KO)}"); hakemisto.tarkista(); sys.exit(0 if ok and not KO and not auk else 1)
