"""Johdetut avainhetket: kuvakäsikirjoituksen säännöt koodina tapahtumadatan päällä.

mono2: laskee m2_j_* -hetket (docs/kuvakasikirjoitus_mono2.md, B.0 'Johdetut hetket') ja kirjoittaa ne
       annotations/ankkurit_mono2.json:n avainhetkiin (vanhat m2_j_* korvataan).
mono1: tarkistaa käsikirjoittajan mittaamat avainhetket datasta ja napsauttaa ne (<= 0,3 s) fraasin/nuotin
       alkuun tai vahvaan aksenttiin/huippuun. Ehdollinen: m1_00-ankkuri (taulu 0) vain jos olemassa.

Fraasit tunnistetaan audio/libretto/mono2.txt:n rivijärjestyksestä (rivin aika-ikkuna -> laulu_fraasit),
muut ikkunat ankkureista ja m2_kh_*-hetkistä. Aksenttien valinta `voima`-kentällä.
Aksenttilähde: oletuksena `aksentit_v1` (vanha koko miksin onset-lista, jolle säännöt on mitoitettu: hetket pysyvät
ennallaan, kun putki.py:n cue-vaihe parantaa `aksentit`-listaa). `--uudet` käyttää uutta monikaistaista `aksentit`-listaa
(muuttaa hetkiä; ks. docs/tyokalut.md §4b).
Käyttö: python analysis/johdetut.py [mono1] [mono2] [--uudet] [--kuiva] [--vertaa]   (oletus: molemmat)
  --kuiva: ei kirjoita; --vertaa: laskee molemmilla listoilla, ei kirjoita, tulostaa erot (+-1 ruutu = sama)
"""
import json
import sys
from pathlib import Path

JUURI = Path(__file__).resolve().parent.parent
ANN = JUURI / "annotations"
VARMUUS = "johdettu säännöllä"

# Vain tulostettavaa vertailua varten (kuvakäsikirjoituksen lukijalle-sarake); ei käytetä laskennassa.
ODOTETTU = {
    "m2_j_vastaus": 17.86, "m2_j_nousuaskeleet_1": 20.88, "m2_j_nousuaskeleet_2": 21.20, "m2_j_rengas": 23.99,
    "m2_j_syttyy": 45.83, "m2_j_loytyy": 60.74, "m2_j_nosto": 69.4, "m2_j_toivo": 75.5, "m2_j_kosketus": 103.15,
    "m2_j_trioli_1": 104.1, "m2_j_kulmio": 112.85, "m2_j_murtuu": 113.92, "m2_j_koputus": 123.99,
    "m2_j_luoto_1": 135.64, "m2_j_luoto_2": 136.25, "m2_j_luoto_3": 136.63, "m2_j_repeaa": 154.94,
    "m2_j_irti": 157.59, "m2_j_kaantyy": 164.5, "m2_j_solmut_1": 232.11, "m2_j_solmut_6": 235.25,
    "m2_j_laskisin": 247.1, "m2_j_turvaan": 252.6, "m2_j_lasku": 262.6, "m2_j_viimeinen": 256.13,
}


UUDET = "--uudet" in sys.argv
KUIVA = "--kuiva" in sys.argv          # laske ja tulosta, älä kirjoita (vertailu ennen siirtymää)
TULOS = {}                              # id -> t (viimeisin laskenta), vertailua varten


def lataa(nimi):
    d = json.loads((ANN / nimi).read_text(encoding="utf-8"))
    if nimi.startswith("tapahtumat_"):
        if UUDET and "kaista" in (d.get("aksentit") or [{}])[0]:
            # uusi lista: vain selvät iskut (selva = p_isku >= P_SELVA); orkesteri = lahde != laulu (myös 'molemmat');
            # voima on samalla mittakaavalla (1 = selvien p95), joten kynnykset (0,5 / 0,6 / 1,3) pätevät
            d["aksentit"] = uusi_lista(d["aksentit"], d.get("aksentit_v1", []))
        elif "aksentit_v1" in d:
            d["aksentit"] = d["aksentit_v1"]
    return d


VARIANTTI = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--variantti=")), "v1_valinta")


def uusi_lista(aks, v1):
    """Uusi aksenttilista johdettujen sääntöjen syötteeksi (--uudet). Variantit (--variantti=...):
    v1_valinta (oletus --uudet): vanhan listan valinnat, aika uuden listan saman iskun alusta (+-50 ms);
    v1_voima: kaikki uudet iskut, joilla on vanha vastine +-50 ms; aika ja lahde uudesta listasta (nousun alku,
      laulu = lahde == laulu), järjestys vanhasta voimasta (säännöt on mitoitettu sille);
    kaikki_voima: kaikki iskut, laulu = lahde == laulu, voima uusi;
    selva_voima: vain selvät; kaikki_p: kaikki, voima := p_isku-järjestys (skaalattu)."""
    if VARIANTTI == "v1_voima":
        import numpy as np
        vt = np.array([x["t"] for x in v1]) if v1 else np.zeros(0)
        out = []
        for h in aks:
            if not len(vt):
                break
            j = int(np.argmin(np.abs(vt - h["t"])))
            if abs(vt[j] - h["t"]) <= 0.05:
                out.append({**h, "laulu": h["lahde"] == "laulu", "voima": v1[j]["voima"]})
        return out
    if VARIANTTI == "v1_valinta":
        # vanhan listan valinnat (voima ja laulu-lippu) säilyvät; aika tarkennetaan uuden listan saman iskun alkuun
        # (+-50 ms), muuten vanha aika
        import numpy as np
        nt = np.array([h["t"] for h in aks]) if aks else np.zeros(0)
        out = []
        for x in v1:
            j = int(np.argmin(np.abs(nt - x["t"]))) if len(nt) else -1
            t = aks[j]["t"] if j >= 0 and abs(nt[j] - x["t"]) <= 0.05 else x["t"]
            out.append({**x, "t": round(float(t), 3), "t_v1": x["t"]})
        return sorted(out, key=lambda e: e["t"])
    if VARIANTTI == "selva_voima":
        return [{**h, "laulu": h["lahde"] == "laulu"} for h in aks if h.get("selva")]
    if VARIANTTI == "kaikki_p":
        return [{**h, "laulu": h["lahde"] == "laulu", "voima": round(1.5 * min(1.0, h.get("p_isku", 0) / 0.2), 3)} for h in aks]
    if VARIANTTI == "kaikki_laululippu":
        return list(aks)
    return [{**h, "laulu": h["lahde"] == "laulu"} for h in aks]


def tallenna(nimi, d):
    if nimi.startswith("ankkurit_"):
        TULOS.update({h["id"]: h["t"] for h in d.get("avainhetket", [])})
    if KUIVA:
        return
    (ANN / nimi).write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- mono2
def libretto_rivit(paketti):
    rivit = []
    for rivi in (JUURI / "audio" / "libretto" / f"{paketti}.txt").read_text(encoding="utf-8").splitlines():
        if not rivi or rivi.startswith("#"):
            continue
        osat = rivi.split("\t")
        if len(osat) >= 3:
            rivit.append({"alku": float(osat[0]), "loppu": float(osat[1]), "teksti": osat[2]})
    return rivit


def mono2():
    ank = lataa("ankkurit_mono2.json")
    ev = lataa("tapahtumat_mono2.json")
    kh = {h["id"][:8]: h["t"] for h in ank["avainhetket"] if h["id"].startswith("m2_kh_")}  # 'm2_kh_04' -> t
    ankkuri = {a["id"][:5]: a for a in ank["ankkurit"]}  # 'm2_05' -> ankkuri
    rivit = libretto_rivit("mono2")
    fraasit = ev["laulu_fraasit"]
    for r in rivit:  # rivi -> laulu_fraasit-indeksit (varmistus rivijärjestyksestä)
        r["fraasit"] = [i for i, f in enumerate(fraasit) if f["alku"] < r["loppu"] + 0.05 and f["loppu"] > r["alku"] - 0.05]
        if not r["fraasit"]:
            print(f"VAROITUS: libretto-rivi {r['alku']} ei osu mihinkään laulu_fraasiin")

    def rivi(alku):
        o = [r for r in rivit if r["teksti"].lower().startswith(alku.lower())]
        if len(o) != 1:
            raise SystemExit(f"libretto: '{alku}' löytyi {len(o)} kertaa")
        return o[0]

    def fraasi_kohdassa(t):
        return [f for f in fraasit if f["alku"] <= t <= f["loppu"]][0]

    ak = [a for a in ev["aksentit"] if not a["laulu"]]  # orkesteriaksentit
    nuotit = ev["laulu_nuotit"]

    def maks(lista, n, a, b):
        """n vahvinta (voima) aikavälillä [a,b], aikajärjestyksessä."""
        j = sorted((x for x in lista if a <= x["t"] <= b), key=lambda x: -x["voima"])[:n]
        return sorted(x["t"] for x in j)

    def askeleet(a, b, suunta, raja=5):
        """Nuottien alut välillä [a,b], joissa midi muuttuu >= raja edelliseen (suunta +1 nousu, -1 lasku)."""
        n = [x for x in nuotit if a <= x["alku"] <= b]
        return [y["alku"] for x, y in zip(n, n[1:]) if suunta * (y["midi"] - x["midi"]) >= raja]

    tul = {}  # id -> (t, mika)

    def aseta(id_, ts, mika):
        if not isinstance(ts, list):
            ts = [ts]
        if not ts or any(t is None for t in ts):
            print(f"EI TULOSTA: {id_}")
            return
        if len(ts) == 1 and id_ != "m2_j_paino":
            tul[id_] = (ts[0], mika)
        else:
            for i, t in enumerate(ts, 1):
                tul[f"{id_}_{i}"] = (t, mika)

    onko, onp, kutsuttu = rivi("Onko minun"), rivi("On puhuttava"), rivi("onhan minut")
    aseta("m2_j_vastaus", maks(ak, 1, onko["loppu"], onp["alku"]),
          "vahvin orkesteriaksentti fraasien 'Onko minun puhuttava?' ja 'On puhuttava' välissä")
    aseta("m2_j_nousuaskeleet", maks(ak, 2, onp["loppu"], kutsuttu["alku"]),
          "kaksi vahvinta orkesteriaksenttia tauossa ennen 'onhan minut kutsuttu'")
    aseta("m2_j_rengas", maks(ak, 1, kutsuttu["alku"], kh["m2_kh_02"] - 0.01),
          "vahvin orkesteriaksentti 'kutsuttu'-fraasissa ennen m2_kh_02:ta")
    a5 = ankkuri["m2_05"]
    r5 = [r for r in rivit if a5["alku_s"] <= r["alku"] < a5["loppu_s"]]
    aseta("m2_j_paino", [t for t in ev["iskut"] if any(r["alku"] <= t <= r["loppu"] for r in r5)],
          "isku m2_05:n laulufraasien aikana (tahdistus)")
    tulis = rivi("tulisen verkon")
    aseta("m2_j_syttyy", maks(ak, 1, tulis["alku"] - 0.3, tulis["alku"] + 0.3),
          "vahvin orkesteriaksentti ±0,3 s 'tulisen verkon' -fraasin alusta")
    synt = rivi("syntisparkoja")
    aseta("m2_j_loytyy", maks(ak, 1, synt["alku"], synt["loppu"]), "vahvin orkesteriaksentti 'syntisparkoja'-fraasissa")
    pitka, a6 = rivi("pyydän kohottaa"), ankkuri["m2_06"]
    nost = askeleet(pitka["alku"], a6["loppu_s"], +1)
    aseta("m2_j_nosto", nost[0] if nost else None, "m2_06:n pitkän fraasin ensimmäinen nuotti, midi >= edellinen + 5")
    toivo = askeleet(kh["m2_kh_04"], fraasi_kohdassa(kh["m2_kh_04"])["loppu"], -1)
    aseta("m2_j_toivo", toivo[0] if toivo else None,
          "ensimmäinen >= 5 puolisävelen pudotus m2_kh_04:n jälkeen samassa fraasissa")
    jospa, kosk = rivi("Jospa vielä"), rivi("koskettaisi")
    aseta("m2_j_kosketus", maks(ak, 1, jospa["loppu"], kosk["alku"]),
          "vahvin orkesteriaksentti fraasien 'Jospa vielä' ja 'koskettaisi' välissä")
    # m2_08:n toinen fraasi: 'koskettaisi'-rivin laulu_fraasi(t) (rivi + jatko 'ja sydämen täyttäisi')
    ff = [fraasit[i] for i in kosk["fraasit"]]
    a_, b_ = min(f["alku"] for f in ff), max(f["loppu"] for f in ff)
    aseta("m2_j_trioli", [x["t"] for x in ev["aksentit"] if a_ <= x["t"] <= b_ and x["voima"] >= 1.3],
          "aksentti voima >= 1,3 m2_08:n toisen fraasin sisällä (triolikuviot)")
    aseta("m2_j_kulmio", maks(ak, 1, kh["m2_kh_07"] - 1.5, kh["m2_kh_07"] + 1.5),
          "vahvin orkesteriaksentti 1,5 s sisällä m2_kh_07:stä")
    ih = rivi("ihastus")
    m = [x["t"] for x in ak if x["t"] > ih["loppu"] and x["voima"] >= 0.6]
    aseta("m2_j_murtuu", m[0] if m else None, "ensimmäinen orkesteriaksentti (voima >= 0,6) 'ihastus'-fraasin lopun jälkeen")
    aseta("m2_j_koputus", maks(ak, 1, kh["m2_kh_08"], kh["m2_kh_08"] + 1.0),
          "vahvin orkesteriaksentti m2_kh_08:n fraasin ensimmäisen sekunnin sisällä")
    vk, pk = rivi("jotka nähdään"), rivi("Jospa tulisi")
    aseta("m2_j_luoto", maks(ak, 3, vk["loppu"], pk["alku"]),
          "kolme vahvinta orkesteriaksenttia tauossa m2_09 -> m2_10, aikajärjestyksessä")
    luo = rivi("pois oudolta")
    p2 = sorted((x for x in ak if luo["alku"] <= x["t"] <= luo["loppu"]), key=lambda x: -x["voima"])[:2]
    if len(p2) == 2:
        tul["m2_j_repeaa"] = (p2[0]["t"], "vahvin orkesteriaksentti 'pois oudolta luodolta' -fraasissa")
        tul["m2_j_irti"] = (p2[1]["t"], "toiseksi vahvin orkesteriaksentti 'pois oudolta luodolta' -fraasissa")
    # kaantyy: orkesteri_taso nousee m2_kh_10 -> m2_kh_11 -tauon viimeisten 2 s aikana; t = nousun alku
    t11 = kh["m2_kh_11"]
    try:
        import numpy as np
        oh = json.loads((JUURI / "build" / "mono2" / "ohjaus.json").read_text(encoding="utf-8"))
        fps, nk = oh["fps"], oh["kanavia"]
        ci = [k["nimi"] for k in oh["kanavat"]].index("orkesteri_taso")
        f32 = np.fromfile(JUURI / "build" / "mono2" / "ohjaus.f32", dtype="<f4").reshape(-1, nk)[:, ci]
        i0, i1 = int((t11 - 2.0) * fps), int(t11 * fps)
        seg = f32[i0:i1 + 1]
        ipk = int(np.argmax(seg))
        imin = int(np.argmin(seg[:ipk + 1])) if ipk > 0 else 0
        aseta("m2_j_kaantyy", round((i0 + imin) / fps, 2),
              f"orkesteri_taso nousee m2_kh_10-tauon viimeisten 2 s aikana ({seg[imin]:.2f} -> {seg[ipk]:.2f}); t = nousun alku")
    except Exception as e:  # noqa
        print("kaantyy: ei laskettu:", e)
    pst = rivi("Päästelisin")
    aseta("m2_j_solmut", maks(ak, 6, pst["alku"], pst["loppu"] + 0.6),
          "kuusi vahvinta orkesteriaksenttia 'Päästelisin sitten' -fraasissa + 0,6 s, aikajärjestyksessä")
    ln = askeleet(kh["m2_kh_15"] + 0.01, fraasi_kohdassa(kh["m2_kh_16"])["loppu"], +1)
    aseta("m2_j_laskisin", ln[0] if ln else None, "ensimmäinen nuotti midi >= edellinen + 5 m2_kh_15:n jälkeen")
    fr16 = fraasi_kohdassa(kh["m2_kh_16"])
    pud = askeleet(kh["m2_kh_16"], fr16["loppu"], -1)
    if pud:
        tul["m2_j_turvaan"] = (pud[0], "ensimmäinen >= 5 puolisävelen pudotus m2_kh_16:n jälkeen")
        tul["m2_j_lasku"] = (pud[-1], "viimeinen >= 5 puolisävelen pudotus m2_kh_16:n jälkeen")
    aseta("m2_j_viimeinen", maks(ak, 1, kh["m2_kh_16"], fr16["loppu"]),
          "vahvin orkesteriaksentti m2_kh_16:n jälkeen samassa fraasissa")

    pidettavat = [h for h in ank["avainhetket"] if not h["id"].startswith("m2_j_")]
    uudet = [{"id": i, "t": round(t, 2), "mika": m, "varmuus": VARMUUS} for i, (t, m) in tul.items()]
    ank["avainhetket"] = sorted(pidettavat + uudet, key=lambda h: h["t"])
    tallenna("ankkurit_mono2.json", ank)

    print(f"{'id':26}{'laskettu':>10}{'odotettu':>10}{'ero':>8}")
    for i, (t, _) in sorted(tul.items(), key=lambda kv: kv[1][0]):
        o = ODOTETTU.get(i)
        print(f"{i:26}{t:10.2f}" + (f"{o:10.2f}{t - o:+8.2f}" if o is not None else f"{'':>10}{'':>8}"))
    print(f"mono2: {len(uudet)} johdettua hetkeä, avainhetkiä yhteensä {len(ank['avainhetket'])}")


# ---------------------------------------------------------------- mono1
KOVAT = ("pudotus", "harja", "vasket_loppu", "nosto", "valo", "lakipiste", "isku", "huipennus_alku", "soolo")


def mono1(raja=0.3):
    ank = lataa("ankkurit_mono1.json")
    ev = lataa("tapahtumat_mono1.json")
    if not any(a["id"].startswith("m1_00") for a in ank["ankkurit"]):
        pass  # taulu 0 on valinnainen: ei m1_00-ankkuria, ei tehtävää sen osalta
    alut = [(f["alku"], "fraasin alku") for f in ev["laulu_fraasit"]] + \
           [(n["alku"], "nuotin alku") for n in ev["laulu_nuotit"]]
    kovat = [(x["t"], f"aksentti voima {x['voima']:.2f}") for x in ev["aksentit"] if x["voima"] >= 0.5] + \
            [(x["t"], f"huippu taso {x['taso']:.2f}") for x in ev["huiput"]]
    ei = []
    print(f"{'id':28}{'vanha':>9}{'uusi':>9}  napsahti")
    for h in ank["avainhetket"]:
        if not h.get("varmuus", "").startswith("käsikirjoittajan mittaus"):
            continue
        kova = any(k in h["id"] for k in KOVAT)
        ehd = kovat if kova else alut
        if not kova:  # fraasin alku ensisijainen nuotin alkuun nähden
            ehd = [e for e in alut if e[1] == "fraasin alku" and abs(e[0] - h["t"]) <= raja] or alut
        osumat = [e for e in ehd if abs(e[0] - h["t"]) <= raja]
        if not osumat:
            ei.append(h["id"])
            print(f"{h['id']:28}{h['t']:9.2f}{'-':>9}  EI OSUMAA (<= {raja} s), {'osuma' if kova else 'fraasi'}-luokka")
            continue
        t, mika = min(osumat, key=lambda e: abs(e[0] - h["t"]))
        print(f"{h['id']:28}{h['t']:9.2f}{t:9.2f}  {mika}")
        h["t"] = round(t, 2)
    ank["avainhetket"].sort(key=lambda h: h["t"])
    tallenna("ankkurit_mono1.json", ank)
    print("mono1: ei osumaa:", ei or "ei yhtään")


def vertaa(kohde):
    """Siirtymän valmistelu: samat säännöt vanhalla (aksentit_v1) ja uudella (selvät aksentit) listalla, ei kirjoiteta.
    Tulostaa hetket, jotka eroavat yli yhden ruudun (1/30 s)."""
    global UUDET, KUIVA
    KUIVA = True
    import contextlib
    import io
    tul = {}
    for uusi in (False, True):
        UUDET = uusi
        TULOS.clear()
        with contextlib.redirect_stdout(io.StringIO()):
            if "mono2" in kohde:
                mono2()
            if "mono1" in kohde:
                mono1()
        tul[uusi] = dict(TULOS)
    kaikki = sorted(set(tul[False]) | set(tul[True]), key=lambda k: tul[False].get(k, tul[True].get(k, 0)))
    rivit = [(i, tul[False].get(i), tul[True].get(i)) for i in kaikki
             if tul[False].get(i) is None or tul[True].get(i) is None or abs(tul[False][i] - tul[True][i]) > 1 / 30 + 1e-6]
    print(f"{'id':30}{'v1':>9}{'uusi':>9}{'ero s':>8}")
    for i, a_, b_ in rivit:
        print(f"{i:30}{a_ if a_ is not None else '-':>9}{b_ if b_ is not None else '-':>9}"
              + (f"{b_ - a_:+8.2f}" if a_ is not None and b_ is not None else ""))
    print(f"{len(kaikki) - len(rivit)}/{len(kaikki)} hetkeä +-1 ruudun sisällä")
    return rivit


if __name__ == "__main__":
    kohde = [a for a in sys.argv[1:] if not a.startswith("--")] or ["mono1", "mono2"]
    if "--vertaa" in sys.argv:
        vertaa(kohde)
        sys.exit(0)
    if "mono2" in kohde:
        mono2()
    if "mono1" in kohde:
        mono1()
