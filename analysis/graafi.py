"""Tietograafi: projektin muisti (docs/tietograafi.md) haettavana verkkona.

  graafi.py ydin              aina ensin: tehtävä, vaatimukset, kiellot, musiikin runko
  graafi.py hae sana sana     solmut, joissa kaikki sanat esiintyvät (sananalku riittää), ja niiden naapurit
  graafi.py solmu ID          solmu, suhteet molempiin suuntiin ja lähteen teksti (Nikon sanat lokista)
  graafi.py aika m:ss         mitä soi, mikä kohtaus on menossa ja mitatut cuet lähellä
  graafi.py speksit           kattavatko rakentajien speksit jokaisen käsikirjoituksen rivin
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
    sys.path.insert(0, str(JUURI / "analysis"))
    import opas
    p, a, b, ennen, seur = opas.kohta(t)
    print(f"KUUNTELUOPAS: {p['nimi']} ({mmss(a)}–{mmss(b) if b < 1e8 else mmss(KESTO)})")
    print("\n".join("   " + r.replace("**", "") for r in p["rivit"]))
    for x in ennen:
        print(f"   {mmss(x['t'])}  {x['id']}: {x['mita']} ({x['kuka']})")
    if seur:
        print(f"   seuraavaksi {mmss(seur['t'])}  {seur['id']}: {seur['mita']}")
    print("Cuet ±5 s:")
    ohita = ("aksentti_B", "taso_askel", "fraasi_alku", "melodia_huippu", "korkea_", "matala_", "tempo_", "tremolo_")
    for c, cid in cuet():
        if abs(c - t) <= 5 and not cid.startswith(ohita):
            print(f"   {c:6.1f}  {cid}")


LYH = {"A": "aksentti_A", "B": "aksentti_B", "sf": "subito_f", "sp": "subito_p", "fer": "fermaatti", "FF": "tasanne_ff", "fr": "fraasi_alku",
       "kr": "cresc_aalto", "dim": "dim_aalto", "ka": "cresc_kaari", "rit": "ritardando", "acc": "accelerando", "pud": "pudotus", "tau": "tauko",
       "hil": "hiljaisuus", "pz": "pizz_ehdokas", "taso": "taso_askel", "ryt": "pintarytmi_tiheys"}


def tapahtumat():
    """Lyhenne -> aika: cuet, lautaset, pyyhkäisyt ja triangelijaksot."""
    ajat = {i: t for t, i in cuet()}
    t = json.loads((JUURI / "annotations/tapahtumat_kullervo1.json").read_text(encoding="utf-8"))
    for lyh, lista in (("lau", t["lautaset"]), ("py", t["pyyhkaisyt"]), ("tri", [x for x in t["triangeli"] if x["laji"] == "jakso"])):
        for n, x in enumerate(lista, 1):
            ajat[f"{lyh}{n}"] = x.get("t", x.get("alku"))
    ajat |= {i: x["t"] for i, x in json.loads((JUURI / "annotations/ajat_kullervo1.json").read_text(encoding="utf-8"))["ajat"].items()}  # oppaan ankkurit
    return ajat


def cueaika(ajat, lyh):
    m = re.fullmatch(r"([A-Za-z]+)(\d+)", lyh)
    return ajat.get(lyh) if not m else ajat.get(lyh, ajat.get(f"{LYH.get(m[1])}_{int(m[2]):03d}"))


def kohtaukset(teksti):
    """Otsikko **N · Nimi (m:ss,s–m:ss,s)** ja taulukon rivit | aika / aika | cue / cue | kuvassa |. Lihavoitu rivi = tapahtuma."""
    tulos, nyt = [], None
    for r in teksti.splitlines():
        m = re.match(r"\*\*(\d+) · (.+?) \((\d+:[\d,]+)–(\d+:[\d,]+)\)", r)
        if m:
            nyt = dict(nro=int(m[1]), nimi=m[2], alku=sek(m[3]), loppu=sek(m[4]), rivit=[])
            tulos.append(nyt)
        elif r.startswith("## "):
            nyt = None
        elif nyt and re.match(r"\| \d+:", r):
            k = [x.strip() for x in r[1:-1].split("|")]
            nyt["rivit"].append(([sek(x) for x in k[0].split(" / ")], k[1].split(" / "), k[2]))
    return tulos


def portti(solmut, args):
    teksti = (JUURI / args[0] if args else DOCS / "kasikirjoitus.md").read_text(encoding="utf-8")
    kk, ajat, kaytetyt = kohtaukset(teksti), tapahtumat(), set(re.findall(r"\b(?:A|sf|pud|FF|lau|tau)\d+\b", teksti))
    if not kk:
        sys.exit("Käsikirjoituksesta ei löytynyt kohtauksia.")
    vikoja, ed = [], 0.0
    kestot = {i: x["loppu"] for i, x in json.loads((JUURI / "annotations/ajat_kullervo1.json").read_text(encoding="utf-8"))["ajat"].items() if x.get("loppu")}
    print("KOHTAUKSET: kesto · tapahtumia · sekuntia tapahtumaa kohti · pisin väli rivien välillä")
    for k in kk:
        kesto, h = k["loppu"] - k["alku"], []
        if abs(k["alku"] - ed) > 0.15:
            h.append("aikajanassa aukko")
        ed = k["loppu"]
        n = sum("**" in kuva for _, _, kuva in k["rivit"])
        kaikki = [k["alku"]] + sorted(t for r in k["rivit"] for t in r[0]) + [k["loppu"]]
        vali = max(b - a for a, b in zip(kaikki, kaikki[1:]))
        for rt, rc, kuva in k["rivit"]:
            if len(rt) != len(rc):
                h.append(f"{mmss(rt[0])}: {len(rt)} aikaa, {len(rc)} cueta")
            for t, c in zip(rt, rc):
                for lyh in c.split(", "):
                    oikea = cueaika(ajat, lyh.replace(" ", ""))
                    if oikea is not None and abs(oikea - t) > 0.35 and not oikea <= t <= kestot.get(lyh, 0) + 0.35:  # kestava ankkuri: mika tahansa hetki sen aikana
                        h.append(f"{lyh} on {mmss(oikea)}, ei {mmss(t)}")
                    elif oikea is None and re.fullmatch(r"[A-Za-z]+\d+", lyh):
                        h.append(f"cueta {lyh} ei ole")
                if not k["alku"] - 0.2 <= t <= k["loppu"] + 0.2:
                    h.append(f"{mmss(t)} on kohtauksen ulkopuolella")
        if n and kesto / n < MIN_S_PER_TAPAHTUMA:
            h.append("LIIAN TIHEÄ")
        if n and kesto / n > 20:
            h.append("LIIAN TYHJÄ")
        vikoja += h
        if k["rivit"]:
            print(f"  {k['nro']:>2} {k['nimi']:<22}{kesto:5.1f} s · {n} · {kesto / n if n else 0:4.1f} · {vali:4.1f}  {' · '.join(h)}")
    if abs(ed - KESTO) > 0.15:
        vikoja.append("loppu puuttuu")
    puuttuu = []
    riviajat = [t for k in kk for r in k["rivit"] for t in r[0]]  # oppaan ankkurin rivi kattaa samalla hetkella olevan cuen
    for lyh, nimi in (("A", "aksentti_A"), ("sf", "subito_f"), ("pud", "pudotus"), ("FF", "tasanne_ff"), ("lau", "lau")):
        for cid, t in ajat.items():
            if (m := re.fullmatch(rf"{nimi}_?(\d+)", cid)) and f"{lyh}{int(m[1])}" not in kaytetyt:
                samaan = [x for x in kaytetyt if (o := cueaika(ajat, x)) is not None and abs(o - t) <= 0.6]
                if not samaan and not any(abs(x - t) <= 0.6 for x in riviajat):
                    puuttuu.append(f"{lyh}{int(m[1])} ({mmss(t)})")
    print(f"ISOT CUET ILMAN KUVAA: {', '.join(puuttuu) or 'ei yhtään'}")
    runko = teksti.split("## 4.")[1].split("## 5.")[0] if "## 4." in teksti else teksti
    sanaviat = [f"{s['id']}: {l}" for s in solmut.values() for r, w in s["suhteet"] if r == "sanat"
                if (l := [x for x in w.split("/") if re.search(rf"\b{re.escape(x)}", runko, re.I)])]
    print(f"KIELLETYT SANAT: {', '.join(sanaviat) or 'ei yhtään'}")
    print(f"KONEEN LÖYDÖT: {len(vikoja) + len(puuttuu) + len(sanaviat)}\n\nVASTAA NÄIHIN ITSE ENNEN KUIN NÄYTÄT NIKOLLE")
    for s in solmut.values():
        if s["tila"] == "ydin" and s["osio"].startswith(("Tehtävä", "Vaatimukset", "Kiellot")):
            print("  [ ] " + rivi(s))


def speksit(solmut, _):
    """Kattaako docs/speksit.md jokaisen käsikirjoituksen rivin: kuvat peräkkäin ilman aukkoja, joka rivin aika jonkin kuvan sisällä."""
    s = lambda x: int(x.split(':')[0]) * 60 + float(x.split(':')[1].replace(',', '.'))
    kasi, spek, nyt, viat = {}, {}, None, 0
    for r in open('docs/kasikirjoitus.md', encoding='utf-8').read().split('\n'):
        m = re.match(r'\*\*(\d+) · .*\((\S+?)–(\S+?)\)\*\*', r)
        if m: nyt = int(m[1]); kasi[nyt] = [s(m[2]), s(m[3]), []]; continue
        if r.startswith('## 5'): nyt = None
        m = re.match(r'\| (\d+:\d\d,\d)', r)
        if m and nyt: kasi[nyt][2] += [s(x) for x in re.findall(r'\d+:\d\d,\d', r.split('|')[1])]
    for r in open('docs/speksit.md', encoding='utf-8').read().split('\n'):
        m = re.match(r'### K(\d+) ', r)
        if m: nyt = int(m[1]); spek[nyt] = []; continue
        m = re.match(r'\| ([A-Z]) \| (\d+:\d\d,\d)–(\d+:\d\d,\d) \|', r)
        if m: spek[nyt].append((m[1], s(m[2]), s(m[3])))
    for n, (a, b, rivit) in kasi.items():
        k = spek.get(n, []); v = []
        if not k: v.append('ei speksiä')
        else:
            if abs(k[0][1] - a) > 0.05 or abs(k[-1][2] - b) > 0.05: v.append(f'rajat eivät täsmää ({mmss(k[0][1])}–{mmss(k[-1][2])}, käsikirjoitus {mmss(a)}–{mmss(b)})')
            v += [f'aukko tai päällekkäisyys kuvien {x[0]} ja {y[0]} välissä' for x, y in zip(k, k[1:]) if abs(x[2] - y[1]) > 0.05]
            v += [f'rivi {mmss(x)} ei ole missään kuvassa' for x in rivit if not any(q[1] - 0.05 <= x < q[2] + 0.05 for q in k)]
        viat += len(v); print(f'K{n:<2} {len(rivit):3} riviä, {len(k)} kuvaa', '· ' + ' · '.join(v) if v else '· kunnossa')
    print('VIKOJA', viat)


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
    komennot = dict(ydin=ydin, hae=hae, solmu=solmu, aika=aika, portti=portti, tarkista=tarkista, speksit=speksit)
    a = sys.argv[1:] or ["ydin"]
    if a[0] not in komennot or (a[0] in ("hae", "solmu", "aika") and len(a) < 2):
        sys.exit(__doc__)
    sys.exit(komennot[a[0]](lue(), a[1:]) or 0)
