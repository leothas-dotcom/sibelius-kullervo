"""Tietograafi: projektin muisti (docs/tietograafi.md) haettavana verkkona.

  graafi.py ydin              aina ensin: tehtävä, vaatimukset, kiellot, musiikin runko
  graafi.py hae sana sana     solmut, joissa kaikki sanat esiintyvät (sananalku riittää), ja niiden naapurit
  graafi.py solmu ID          solmu, suhteet molempiin suuntiin ja lähteen teksti (Nikon sanat lokista)
  graafi.py aika m:ss         mitä soi, mikä kohtaus on menossa ja mitatut cuet lähellä
  graafi.py portti [tiedosto] käsikirjoituksen tarkistus: ajat, tiheys, cuet, kielletyt sanat, muistilista
  graafi.py tarkista          graafin eheys: suhteet, lähteet ja aikajanan aukot
"""
import json
import re
import sys
from pathlib import Path

JUURI = Path(__file__).resolve().parent.parent
DOCS = JUURI / "docs"
SUHTEET = {"kumoaa", "johtuu", "koskee", "soi", "nayttaa", "lunastaa", "sanat"}
TILAT = {"ydin", "voimassa", "avoin", "kumottu", "hylätty"}
KESTO = 774.2
MIN_S_PER_TAPAHTUMA = 5.0  # alle tämän katsoja ei ehdi lukea kuvaa
sys.stdout.reconfigure(encoding="utf-8")


def lue():
    solmut, osio = {}, ""
    for rivi in (DOCS / "tietograafi.md").read_text(encoding="utf-8").splitlines():
        if rivi.startswith("## "):
            osio = rivi[3:].strip()
        if not rivi.startswith("| ") or rivi.startswith(("| id", "|---")):
            continue
        k = [x.strip() for x in rivi.strip()[1:-1].split("|")]
        if len(k) != 5:
            sys.exit(f"Rivillä on {len(k)} saraketta, pitää olla 5: {rivi[:90]}")
        sid, tila, tieto, suhteet, lahde = k
        if sid in solmut:
            sys.exit(f"Sama id kahdesti: {sid}")
        s = [tuple(x.strip().split(":", 1)) for x in suhteet.split(",") if x.strip()]
        solmut[sid] = dict(id=sid, osio=osio, tila=tila, tieto=tieto, suhteet=s, lahde=lahde)
    return solmut


def sek(m):
    a, b = m.replace(",", ".").split(":")
    return int(a) * 60 + float(b)


def mmss(t):
    return f"{int(t // 60)}:{t % 60:04.1f}".replace(".", ",")


def rivi(s):
    return f"{s['id']:<4}[{s['tila']}] {s['tieto']}"


def naapurit(solmut, sid):
    ulos = [(r, solmut[k]) for r, k in solmut[sid]["suhteet"] if r != "sanat" and k in solmut]
    sisaan = [(r, s) for s in solmut.values() for r, k in s["suhteet"] if r != "sanat" and k == sid]
    return ulos, sisaan


def lahdeteksti(lahde, max_merkit=2600):
    tiedosto, _, haku = lahde.partition("#")
    polku = DOCS / tiedosto
    if not polku.exists():
        return None
    rivit = polku.read_text(encoding="utf-8").splitlines()
    osuma = next((i for i, r in enumerate(rivit) if haku.lower() in r.lower()), None)
    if osuma is None:
        return None
    r = rivit[osuma]
    if len(r) > max_merkit:  # pitkä sanelu: näytä kohta hakusanan ympäriltä
        p = r.lower().index(haku.lower())
        a, b = max(0, p - max_merkit // 2), p + max_merkit // 2
        r = ("…" if a else "") + r[a:b] + "…"
    otsikko = next((rivit[i] for i in range(osuma, -1, -1) if rivit[i].startswith("#")), "")
    teksti = r
    i = osuma + 1
    while i < len(rivit) and len(teksti) < 900 and not rivit[i].startswith("#") and rivit[i].strip():
        teksti += "\n" + rivit[i][: max_merkit - len(teksti)]
        i += 1
    return f"docs/{tiedosto}:{osuma + 1}  {otsikko}\n{teksti}"


def cuet():
    d = json.loads((JUURI / "annotations/cuet_kullervo1.json").read_text(encoding="utf-8"))
    d = d if isinstance(d, list) else d["cuet"]
    return sorted(((x.get("alku", x.get("t")), x["id"]) for x in d if x.get("alku", x.get("t")) is not None))


def ajalla(solmut, t):
    for s in solmut.values():
        m = re.match(r"\[(\d+:[\d,]+)–(\d+:[\d,]+)\]", s["tieto"])
        if m and sek(m[1]) <= t < sek(m[2]):
            yield s


def ydin(solmut, _):
    osio = None
    for s in solmut.values():
        if s["tila"] != "ydin" and not (s["tila"] == "avoin"):
            continue
        if s["osio"] != osio:
            osio = s["osio"]
            print(f"\n{osio.upper()}")
        print(rivi(s))
    kaatuneet = [s for s in solmut.values() if s["tila"] in ("hylätty", "kumottu")]
    print("\nEI SAA KÄYTTÄÄ: " + " · ".join(f"{s['id']} {re.split(r'[:(]', s['tieto'])[0].strip('* ')}" for s in kaatuneet))


def hae(solmut, sanat):
    sanat = [x.lower() for x in sanat]
    osumat = [s for s in solmut.values() if all(w in f"{s['id']} {s['tieto']} {s['lahde']} {s['osio']}".lower() for w in sanat)]
    if not osumat:
        print("Ei osumia graafissa. Etsi lokista: Grep docs/tuotanto.md. Jos tieto on tärkeä, lisää se solmuksi.")
    for s in osumat:
        print(rivi(s))
        ulos, sis = naapurit(solmut, s["id"])
        for nuoli, lista in (("→", ulos), ("←", sis)):
            for r, n in lista:
                print(f"      {nuoli} {r} {n['id']} [{n['tila']}] {n['tieto'][:110]}")


def solmu(solmut, args):
    for sid in args:
        s = solmut.get(sid) or sys.exit(f"Ei solmua {sid}")
        print(f"{rivi(s)}\n   osio: {s['osio']}")
        ulos, sis = naapurit(solmut, sid)
        for r, n in ulos:
            print(f"   → {r} {rivi(n)}")
        for r, n in sis:
            print(f"   ← {r} {rivi(n)}")
        print("\n" + (lahdeteksti(s["lahde"]) or f"LÄHDETTÄ EI LÖYDY: {s['lahde']}") + "\n")


def aika(solmut, args):
    t = sek(args[0]) if ":" in args[0] else float(args[0].replace(",", "."))
    print(f"{mmss(t)} = {t:.1f} s")
    for s in ajalla(solmut, t):
        print(rivi(s))
        for r, n in naapurit(solmut, s["id"])[0]:
            print(f"      → {r} {rivi(n)}")
    print("Cuet ±5 s:")
    ohita = ("aksentti_B", "taso_askel", "fraasi_alku", "melodia_huippu", "korkea_", "matala_", "tempo_", "tremolo_")
    for c, cid in cuet():
        if abs(c - t) <= 5 and not cid.startswith(ohita):
            print(f"   {c:6.1f}  {cid}")


def kohtaukset(teksti):
    """Kohtausten otsikot muodossa **N · Nimi (alku–loppu).** ja luetelmakohtien alussa olevat ajat."""
    tulos, nyt = [], None
    for r in teksti.splitlines():
        m = re.match(r"\*\*(\d+) · (.+?) \(([\d,]+)–([\d,]+)\)", r)
        if m:
            nyt = dict(nro=int(m[1]), nimi=m[2], alku=float(m[3].replace(",", ".")), loppu=float(m[4].replace(",", ".")), ajat=[])
            tulos.append(nyt)
            continue
        if r.startswith("## "):
            nyt = None
        if nyt and r.startswith("- ") and not r.startswith("- **Seuraus"):
            for a in re.findall(r"(?<![\d:,])(\d{1,3}(?:,\d)?)(?=(?:–\d{1,3}(?:,\d)?)?(?: / |:| \([^)]*\):))", r):
                nyt["ajat"].append(float(a.replace(",", ".")))
    return tulos


def portti(solmut, args):
    teksti = (JUURI / args[0] if args else DOCS / "kasikirjoitus.md").read_text(encoding="utf-8")
    kk, vikoja = kohtaukset(teksti), 0
    if not kk:
        sys.exit("Käsikirjoituksesta ei löytynyt kohtauksia.")
    c = [t for t, _ in cuet()]
    print("KOHTAUKSET (kesto, ajoitettuja tapahtumia, sekuntia tapahtumaa kohti)")
    ed = 7.1
    for k in kk:
        kesto = k["loppu"] - k["alku"]
        n = len(k["ajat"]) or 1
        h = []
        if abs(k["alku"] - ed) > 0.15:
            h.append(f"aikajanassa aukko: edellinen loppui {ed}")
        if kesto / n < MIN_S_PER_TAPAHTUMA:
            h.append("LIIAN TIHEÄ")
        irti = [a for a in k["ajat"] if min(abs(a - x) for x in c) > 0.6]
        if irti:
            h.append(f"ei cueta lähellä: {irti}")
        ulkona = [a for a in k["ajat"] if not k["alku"] - 0.6 <= a <= k["loppu"] + 0.6]
        if ulkona:
            h.append(f"aika kohtauksen ulkopuolella: {ulkona}")
        vikoja += len(h)
        print(f"  {k['nro']:>2} {k['nimi']:<30} {kesto:5.1f} s  {n:>2}  {kesto / n:4.1f}  {' · '.join(h)}")
        ed = k["loppu"]
    if abs(ed - KESTO) > 0.15:
        vikoja += 1
        print(f"  Loppu puuttuu: {ed} / {KESTO}")
    runko = teksti.split("## 4.")[1].split("## 5.")[0] if "## 4." in teksti else teksti
    print("KIELLETYT SANAT KOHTAUKSISSA")
    for s in solmut.values():
        for r, w in s["suhteet"]:
            if r == "sanat":
                loydot = [x for x in w.split("/") if re.search(rf"\b{re.escape(x)}", runko, re.I)]
                if loydot:
                    vikoja += 1
                    print(f"  {s['id']}: {loydot} – {s['tieto']}")
    print(f"KONEEN LÖYDÖT: {vikoja}\n\nVASTAA NÄIHIN ITSE ENNEN KUIN NÄYTÄT NIKOLLE")
    for s in solmut.values():
        if s["tila"] == "ydin" and s["osio"].startswith(("Tehtävä", "Vaatimukset", "Kiellot")):
            print("  [ ] " + rivi(s))


def tarkista(solmut, _):
    v = []
    for s in solmut.values():
        if s["tila"] not in TILAT:
            v.append(f"{s['id']}: tuntematon tila {s['tila']}")
        for x in s["suhteet"]:
            if len(x) != 2 or x[0] not in SUHTEET:
                v.append(f"{s['id']}: tuntematon suhde {x}")
            elif x[0] != "sanat" and x[1] not in solmut:
                v.append(f"{s['id']}: suhde puuttuvaan solmuun {x[1]}")
        if lahdeteksti(s["lahde"]) is None:
            v.append(f"{s['id']}: lähdettä ei löydy: {s['lahde']}")
    irralliset = [s["id"] for s in solmut.values() if not any(naapurit(solmut, s["id"]))]
    for alku, nimi in (("M", "musiikki"), ("S", "kohtaukset")):
        vali = sorted((sek(m[1]), sek(m[2])) for s in solmut.values() if s["id"].startswith(alku)
                      and (m := re.match(r"\[(\d+:[\d,]+)–(\d+:[\d,]+)\]", s["tieto"])))
        for (a, b), (c_, d) in zip(vali, vali[1:]):
            if abs(b - c_) > 1:
                v.append(f"{nimi}: aukko {mmss(b)}–{mmss(c_)}")
        if vali and (vali[0][0] > 0 or vali[-1][1] < 774):
            v.append(f"{nimi}: ei kata koko aikaa 0:00–12:54")
    print(f"{len(solmut)} solmua, {sum(len(s['suhteet']) for s in solmut.values())} suhdetta, ilman suhteita {len(irralliset)}")
    print("\n".join(v) if v else "Eheä: kaikki suhteet ja lähteet löytyvät.")
    return 1 if v else 0


if __name__ == "__main__":
    komennot = dict(ydin=ydin, hae=hae, solmu=solmu, aika=aika, portti=portti, tarkista=tarkista)
    a = sys.argv[1:] or ["ydin"]
    if a[0] not in komennot or (a[0] in ("hae", "solmu", "aika") and len(a) < 2):
        sys.exit(__doc__)
    sys.exit(komennot[a[0]](lue(), a[1:]) or 0)
