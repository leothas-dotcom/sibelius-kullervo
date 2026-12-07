"""Kokoaa annotations/taulut_<paketti>.json kuvakäsikirjoituksen taulujaosta ja ankkureista.

Ajat tulevat vain tiedostosta annotations/ankkurit_<paketti>.json. Tässä on pelkkä jako:
mikä taulu kattaa mitkä ankkurit (docs/kuvakasikirjoitus_mono1.md ja _mono2.md, luku E). Kohtaus lukee
tuloksen renderihetkellä.

Paketti `kiusaukset` (yksi elokuva, analysis/yhdista.py) = mono1:n taulut + mono2:n taulut. Taite (osien
välinen hiljaisuus, ankkuritiedoston `osat`-listan "taite") kuuluu saranatauluun m1_valisoitto: sen loppu
venytetään osan 2 alkuun ja tauluun kirjataan `taite` {alku_s, loppu_s}. Osan 2 ensimmäinen taulu saa
elokuvassa oman sauman (SARANA_SAUMA_S), joka alkaa taitteen lopusta eli osan 2 ensimmäisestä äänestä
(`sauma_alku_s`), ei hiljaisuudessa (kuvakäsikirjoitus mono1, T14 ja luku E).

Käyttö: python analysis/taulut.py mono1 mono2 kiusaukset
"""
import json
import sys
from pathlib import Path

JUURI = Path(__file__).resolve().parent.parent

# taulu, ensimmäinen ankkuri, viimeinen ankkuri, tunne, siirtymän pituus sisään (s)
JAKO = {
    "mono1": [
        ("m1_ovi", "m1_01", "m1_02", "ahdistus", 0.0),
        ("m1_riitta", "m1_03", "m1_03", "syyllisyys", 4.0),
        ("m1_tuulen_koira", "m1_04", "m1_04", "häpeä", 3.0),
        ("m1_hakuveneet", "m1_05", "m1_05", "pelko", 4.0),
        ("m1_juoksu", "m1_06", "m1_06", "uupumus", 4.0),
        ("m1_aisakello", "m1_07", "m1_07", "kiihko", 5.0),
        ("m1_pysahdys", "m1_08", "m1_08", "järkytys", 2.0),
        ("m1_puomi", "m1_09", "m1_09", "uhma", 3.0),
        ("m1_tupa", "m1_10", "m1_11", "tyhjyys", 5.0),
        ("m1_ikkuna", "m1_12", "m1_12", "avuttomuus", 3.0),
        ("m1_saunan_lampo", "m1_13", "m1_13", "menetys", 2.0),
        ("m1_siintavat", "m1_14", "m1_14", "kaipuu", 3.0),
        ("m1_missa_olet", "m1_15", "m1_16", "yksinäisyys", 4.0),
        ("m1_valisoitto", "m1_17", "m1_17", "odotus", 5.0),
    ],
    "mono2": [
        ("m2_maassa", "m2_01", "m2_03", "kutsumus", 0.0),
        ("m2_verkko", "m2_04", "m2_05", "into", 4.0),
        ("m2_uupuneet", "m2_06", "m2_07", "myötätunto", 4.0),
        ("m2_sanan_tuli", "m2_08", "m2_08", "palo", 4.0),
        ("m2_viimeista_kertaa", "m2_09", "m2_09", "haikeus", 3.0),
        ("m2_veto", "m2_10", "m2_10", "toivo", 4.0),
        ("m2_hiljaa", "m2_11", "m2_11", "nöyryys", 4.0),
        ("m2_murhe", "m2_12", "m2_13", "murhe", 3.0),
        ("m2_kotiranta", "m2_14", "m2_14", "hellyys", 5.0),
        ("m2_paastan", "m2_15", "m2_15", "luopuminen", 3.0),
        ("m2_selin", "m2_16", "m2_17", "yksinäisyys", 4.0),
    ],
}

# Yksi elokuva: osa I + osa II. Taite (hiljaisuus osien välissä) kuuluu saranatauluun; osan II ensimmäinen
# taulu syntyy saranasta muodonmuutoksella, joka kestää SARANA_SAUMA_S ja alkaa osan II ensimmäisestä äänestä.
SARANA = "m1_valisoitto"
SARANA_SAUMA_S = 6.0
JAKO["kiusaukset"] = JAKO["mono1"] + [
    (t, a, b, tunne, SARANA_SAUMA_S if t == "m2_maassa" else s) for t, a, b, tunne, s in JAKO["mono2"]
]


def taite_kiinni(taulut: list, ank: dict) -> None:
    """Liittää osien välisen taitteen saranatauluun (vain paketeissa, joiden ankkureissa on osat + taite)."""
    taite = next((o for o in ank.get("osat", []) if o.get("id") == "taite"), None)
    if taite is None:
        return
    i = next(k for k, e in enumerate(taulut) if e["id"] == SARANA)
    e, s = taulut[i], taulut[i + 1]
    if not (e["loppu_s"] - 0.05 <= taite["alku"] and abs(taite["loppu"] - s["alku_s"]) < 0.05):
        raise SystemExit(f"taite {taite['alku']}–{taite['loppu']} ei osu taulujen {e['id']} ja {s['id']} väliin")
    e["loppu_s"] = s["alku_s"]
    e["taite"] = {"alku_s": taite["alku"], "loppu_s": taite["loppu"]}
    s["sauma_alku_s"] = taite["loppu"]


def kokoa(paketti: str) -> None:
    ank = json.loads((JUURI / "annotations" / f"ankkurit_{paketti}.json").read_text(encoding="utf-8"))
    lista = ank["ankkurit"]

    def hae(alku: str) -> dict:
        osumat = [a for a in lista if a["id"].startswith(alku + "_")]
        if len(osumat) != 1:
            raise SystemExit(f"{paketti}: ankkuri {alku} löytyi {len(osumat)} kertaa")
        return osumat[0]

    taulut = []
    for tid, eka, vika, tunne, siirtyma in JAKO[paketti]:
        a, b = hae(eka), hae(vika)
        sisalla = [x for x in lista if a["alku_s"] <= x["alku_s"] < b["loppu_s"]]
        taulut.append({
            "id": tid,
            "alku_s": a["alku_s"],
            "loppu_s": b["loppu_s"],
            "siirtyma_s": siirtyma,
            "tunne": tunne,
            "ankkurit": [{"id": x["id"], "alku_s": x["alku_s"], "loppu_s": x["loppu_s"],
                          "tapahtumat": x.get("tapahtumat", [])} for x in sisalla],
        })
    taite_kiinni(taulut, ank)
    for e, s in zip(taulut, taulut[1:]):
        if abs(e["loppu_s"] - s["alku_s"]) > 1e-6:
            raise SystemExit(f"{paketti}: aukko taulujen {e['id']} ja {s['id']} välissä")
    ulos = {
        "paketti": paketti,
        "levytys": ank.get("levytys"),
        "taulut": taulut,
        "avainhetket": [{"id": h["id"], "t": h["t"], "mika": h.get("mika", "")} for h in ank["avainhetket"]],
    }
    if "osat" in ank:
        ulos["osat"] = ank["osat"]
        ulos["siirto_s"] = ank.get("siirto_s")
    polku = JUURI / "annotations" / f"taulut_{paketti}.json"
    polku.write_text(json.dumps(ulos, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{polku.name}: {len(taulut)} taulua, {len(ulos['avainhetket'])} avainhetkeä, "
          f"{taulut[0]['alku_s']:.1f}–{taulut[-1]['loppu_s']:.1f} s")


if __name__ == "__main__":
    for p in sys.argv[1:] or ["mono1", "mono2"]:
        kokoa(p)
