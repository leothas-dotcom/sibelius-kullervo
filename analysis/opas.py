r"""Kuunteluoppaan työkalu: kuvat ja tiedot pieninä paloina, ankkurien ajat ja oppaan tarkistus.

  opas.py kuvat [--alku S --loppu S]   runs/opas/kuvat/NNN.png + NNN.txt: 12 s palat (sävelet, kirkas kaista, iskut, äänekkyys + mitatut tapahtumat)
  opas.py lue [levytys]                opas ajoilla: docs/kuunteluopas.md + annotations/ajat_<levytys>.json -> runs/opas/kuunteluopas_<levytys>.md
  opas.py hakemisto                    päivittää oppaan luvun 5 (ankkurit lajeittain)
  opas.py tarkista [levytys]           jokaisella oppaan ankkurilla on aika, järjestys on oikea, oppaassa ei ole sekunteja eikä käsikirjoituksen asioita
"""
import argparse
import functools
import json
import re
import sys
from pathlib import Path

import numpy as np

JUURI = Path(__file__).resolve().parent.parent
sys.stdout.reconfigure(encoding="utf-8")
NIMET = ["C", "Cis", "D", "Dis", "E", "F", "Fis", "G", "Gis", "A", "Ais", "H"]
PALA, LIMITYS = 12.0, 1.0


def nimi(m):
    m = int(round(m))
    return f"{NIMET[m % 12]}{m // 12 - 1}"


def mmss(t):
    return f"{int(t // 60)}:{t % 60:04.1f}".replace(".", ",")


@functools.lru_cache(maxsize=None)
def lue_kanavat(p, tiedosto):
    j = json.loads((JUURI / f"build/{p}/{tiedosto}.json").read_text(encoding="utf-8"))
    n = [k if isinstance(k, str) else k["nimi"] for k in j["kanavat"]]
    a = np.fromfile(JUURI / f"build/{p}/{tiedosto}.f32", dtype="<f4").reshape(-1, len(n))
    return n, a, j.get("fps", 30)


@functools.lru_cache(maxsize=None)
def piirteet(p):
    """Koko teoksen piirteet välimuistiin: CQT (36/oktaavi), kirkas STFT, neljän kaistan iskut, äänekkyys."""
    import librosa
    import soundfile as sf
    valimuisti = JUURI / f"runs/opas/{p}_piirteet.npz"
    if valimuisti.exists():
        return dict(np.load(valimuisti))
    y, sr = sf.read(JUURI / f"build/{p}/soundtrack.wav", always_2d=True)
    y = y.mean(1).astype("f4")
    y22 = librosa.resample(y, orig_sr=sr, target_sr=22050)
    C = np.abs(librosa.cqt(y22, sr=22050, hop_length=512, fmin=librosa.note_to_hz("C1"), n_bins=36 * 7 + 1, bins_per_octave=36))
    C = librosa.amplitude_to_db(C, ref=np.max).astype("f2")
    H = 480  # 10 ms
    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=H)) ** 2
    f = librosa.fft_frequencies(sr=sr, n_fft=2048)
    k = (f >= 3000) & (f <= 16000)
    kirkas = (10 * np.log10(S[k] + 1e-9)).astype("f2")
    iskut = []
    for lo, hi in ((40, 150), (150, 500), (500, 2000), (2000, 8000)):
        e = 10 * np.log10(S[(f >= lo) & (f < hi)].sum(0) + 1e-9)
        d = np.maximum(0, e[3:] - e[:-3])
        iskut.append(np.concatenate([[0, 0, 0], d]))
    rms = 10 * np.log10(np.convolve(y ** 2, np.ones(2400) / 2400, "same")[::H] + 1e-9)
    d = dict(cqt=C, cqt_dt=512 / 22050, kirkas=kirkas, kirkas_f=f[k], dt=0.01, iskut=np.array(iskut, "f2"), db=rms.astype("f2"))
    np.savez_compressed(valimuisti, **d)
    return d


@functools.lru_cache(maxsize=None)
def tapahtumat(p):
    t = json.loads((JUURI / f"annotations/tapahtumat_{p}.json").read_text(encoding="utf-8"))
    c = json.loads((JUURI / f"annotations/cuet_{p}.json").read_text(encoding="utf-8"))["cuet"]
    return t, c


def savelet(p, a, b, kanava="melodia_f0", luot="melodia_luotettavuus", raja=0.25):
    n, A, fps = lue_kanavat(p, "melodia")
    f, l = A[:, n.index(kanava)], A[:, n.index(luot)]
    out, i, loppu = [], int(a * fps), min(int(b * fps), len(f))
    while i < loppu:
        m = round(float(f[i]))
        j = i
        while j < loppu and round(float(f[j])) == m:
            j += 1
        if m > 20 and (j - i) / fps >= 0.13 and l[i:j].mean() > raja:
            out.append((i / fps, (j - i) / fps, m))
        i = max(j, i + 1)
    return out


def tiedot(p, a, b):
    """Palan mitatut tapahtumat tekstinä."""
    t, c = tapahtumat(p)
    r = [f"PALA {mmss(a)}–{mmss(b)} ({a:.0f}–{b:.0f} s)"]
    merk = {"aksentti_A": "ISKU", "aksentti_B": "pieni isku", "subito_f": "äkkiä voimakas", "subito_p": "äkkiä hiljainen", "fermaatti": "pito/fermaatti",
            "tauko": "tauko", "hiljaisuus": "hiljaisuus", "pudotus": "pudotus", "harmonia_vaihto": "sointu vaihtuu", "ritardando": "hidastuu", "accelerando": "kiihtyy",
            "cresc_aalto": "paisuu", "dim_aalto": "hiljenee", "cresc_kaari": "pitkä paisutus", "dim_kaari": "pitkä hiljennys", "sisaantulo": "kaista tulee sisään",
            "korkea_sisaan": "korkeat tulevat", "korkea_pois": "korkeat pois", "matala_sisaan": "matalat tulevat", "matala_pois": "matalat pois", "tasanne_ff": "ff-tasanne"}
    for x in sorted(c, key=lambda x: x.get("alku", x.get("t")) or 0):
        s = x.get("alku", x.get("t"))
        if s is None or not a <= s < b or x["laji"] not in merk:
            continue
        lis = f" -> {x['loppu']:.1f}" if x.get("loppu") and x["laji"] not in ("aksentti_A", "aksentti_B") else ""
        db = f" {x['muutos_db']:+.0f} dB" if x.get("muutos_db") else ""
        d = f" {x.get('merkki0')}→{x.get('merkki1')}" if x.get("merkki0") else ""
        r.append(f"  {s:7.2f}{lis}  {merk[x['laji']]}{db}{d}  voima {x.get('voima01', 0):.2f}  [{x['id']}]")
    for lista, n in (("lautaset", "LAUTANEN"), ("triangeli", "triangeli?"), ("pyyhkaisyt", "nopea juoksu"), ("triolit", "triolirykelmä"), ("pizz_vuoro", "pizz-näppäys?")):
        for x in t[lista]:
            s = x.get("t", x.get("alku"))
            if a <= s < b:
                r.append(f"  {s:7.2f}  {n} {x.get('suunta', '')} varmuus {x.get('varmuus', '')}")
    r.append("MELODIA (vahvin linja; ei aina oikein): " + " ".join(f"{s:.1f}:{nimi(m)}({d:.1f})" for s, d, m in savelet(p, a, b)))
    r.append("BASSO: " + " ".join(f"{s:.1f}:{nimi(m)}({d:.1f})" for s, d, m in savelet(p, a, b, "basso_f0", "basso_luotettavuus", 0.2)))
    P = piirteet(p)
    I = P["iskut"][:, int(a / 0.01):int(b / 0.01)]
    for q, kn in enumerate(("matala", "keski-matala", "keski", "korkea")):
        from scipy.signal import find_peaks
        pk, _ = find_peaks(I[q].astype("f4"), height=4, distance=6)
        v = np.diff(pk) * 0.01
        r.append(f"ISKUTIHEYS {kn}: {len(pk) / (b - a):.1f}/s, tavallisin väli {np.median(v):.2f} s" if len(v) > 3 else f"ISKUTIHEYS {kn}: {len(pk) / (b - a):.1f}/s")
    so = json.loads((JUURI / f"annotations/soitinryhmat_{p}.json").read_text(encoding="utf-8"))
    for x in so["rytmin_vaihdot"]:
        if a <= x["aika"] < b:
            r.append(f"  {x['aika']:7.2f}  RYTMI VAIHTUU (kone): {x['mista']} -> {x['mihin']}  voima {x['voima']}")
    te = json.loads((JUURI / f"annotations/teemat_{p}.json").read_text(encoding="utf-8"))
    for x in te["teemat"]:
        for e in x["esiintymat"]:
            if a <= e["alku"] < b:
                r.append(f"  {e['alku']:7.2f}-{e['loppu']:.1f}  TEEMA (kone): {x['nimi']}  samankaltaisuus {e.get('samankaltaisuus')}")
    for x in te["savellajit"]:
        if x["alku"] < b and x["loppu"] > a:
            r.append(f"  sävellaji {x['alku']:.0f}–{x['loppu']:.0f}: {x['savellaji']} (varmuus {x['varmuus']})")
    return "\n".join(r)


def kuvat(p, alku, loppu):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    P = piirteet(p)
    t, c = tapahtumat(p)
    kesto = len(P["db"]) * 0.01
    ulos = JUURI / "runs/opas/kuvat"
    ulos.mkdir(parents=True, exist_ok=True)
    n = 0
    for a in np.arange(0, kesto - 1, PALA):
        b = min(a + PALA + LIMITYS, kesto)
        n += 1
        if b < alku or a > loppu:
            continue
        fig, ax = plt.subplots(4, 1, figsize=(15.5, 10.6), dpi=100, sharex=True, gridspec_kw=dict(height_ratios=[1.1, 1.8, 6.2, 1.9], hspace=0.05))
        x = np.arange(int(a / 0.01), int(b / 0.01)) * 0.01
        ax[0].plot(x, P["db"][int(a / 0.01):int(a / 0.01) + len(x)], color="k", lw=1)
        ax[0].set_ylim(-60, -5); ax[0].set_ylabel("dB")
        k = P["kirkas"][:, int(a / 0.01):int(b / 0.01)].astype("f4")
        ax[1].imshow(k, origin="lower", aspect="auto", extent=[a, b, 3, 16], cmap="magma", vmin=-45, vmax=20); ax[1].set_ylabel("kHz")
        dt = float(P["cqt_dt"])
        C = P["cqt"][:, int(a / dt):int(b / dt)].astype("f4")
        ax[2].imshow(C, origin="lower", aspect="auto", extent=[a, b, 24 - 1 / 6, 24 + 84 + 1 / 6], cmap="viridis", vmin=-62, vmax=-6)
        yt = [m for m in range(24, 109) if m % 12 in (0, 4, 7, 11)]
        ax[2].set_yticks(yt); ax[2].set_yticklabels([nimi(m) for m in yt], fontsize=7); ax[2].set_ylim(26, 104)
        for m in range(24, 109, 12):
            ax[2].axhline(m - 0.5, color="w", lw=0.4, alpha=0.5)
        for q, (v, kn) in enumerate(zip(("#d62728", "#ff7f0e", "#2ca02c", "#1f77b4"), ("matala", "k-mat", "keski", "korkea"))):
            s = np.clip(P["iskut"][q, int(a / 0.01):int(b / 0.01)].astype("f4"), 0, 16) / 16
            ax[3].fill_between(x, q, q + s, color=v, lw=0)
        ax[3].set_yticks([0.5, 1.5, 2.5, 3.5]); ax[3].set_yticklabels(["matala", "k-mat", "keski", "korkea"], fontsize=8); ax[3].set_ylim(0, 4)
        for s in t["iskut"]:
            if a <= s < b:
                ax[3].axvline(s, color="0.6", lw=0.5)
        for q in range(4):
            for s in np.arange(np.ceil(a), b):
                ax[q].axvline(s, color="w" if q in (1, 2) else "0.8", lw=0.5, alpha=0.55)
        for x_ in c:
            s = x_.get("alku", x_.get("t"))
            if s is not None and a <= s < b and x_["laji"] == "aksentti_A":
                ax[0].axvline(s, color="r", lw=1.2); ax[3].axvline(s, color="r", lw=1)
        for x_ in t["lautaset"]:
            if a <= x_["t"] < b:
                ax[1].text(x_["t"], 14.4, "LAUTANEN", color="cyan", fontsize=9)
        ax[3].set_xticks(np.arange(np.ceil(a), b)); ax[3].set_xticklabels([mmss(s).split(",")[0] for s in np.arange(np.ceil(a), b)], fontsize=9)
        ax[0].set_title(f"{p}  pala {n:03d}   {mmss(a)}–{mmss(b)}   (punainen = suuri isku, harmaa = koneen tahtiisku)", fontsize=10)
        ax[3].set_xlim(a, b)
        fig.savefig(ulos / f"{n:03d}.png", bbox_inches="tight"); plt.close(fig)
        (ulos / f"{n:03d}.txt").write_text(tiedot(p, a, b), encoding="utf-8")
    print(f"{n} palaa -> {ulos}")


OPAS = JUURI / "docs/kuunteluopas.md"
LAJIT = ["teema", "soitin", "rytmi", "isku", "paisutus", "hiljennys", "tauko", "juoksu", "tremolo", "pizzicato", "lautanen", "triangeli", "patarumpu", "urkupiste", "sävy"]
# oppaassa saa olla vain se, mitä kuuluu
KIELLETYT = r"käsikirjoit|\bkuvassa\b|\bkamera|kohtau|\bkatsoja|\bvideo|\banimaa|\b\d{1,2}:\d\d\b|\b\d+,\d+ s\b|\bcue"


def lue_opas(levytys="kullervo1"):
    """Opas paloina: [(numero, otsikko, rivit, ankkurit)], ankkuri = dict(id, tahti, laji, mita, kuka, tieto, t, loppu)."""
    ajat = json.loads((JUURI / f"annotations/ajat_{levytys}.json").read_text(encoding="utf-8"))["ajat"]
    palat, nyt = [], None
    for r in OPAS.read_text(encoding="utf-8").splitlines():
        if m := re.match(r"#### (\d+)\. (.+)", r):
            nyt = dict(nro=int(m[1]), nimi=m[2], rivit=[], ankkurit=[])
            palat.append(nyt)
        elif r.startswith(("### ", "## ")):
            nyt = None
        elif nyt is not None and (m := re.match(r"\| `(\w+)` \|", r)):
            k = [x.strip() for x in r.strip("|").split("|")]
            nyt["ankkurit"].append(dict(id=m[1], tahti=k[1], laji=k[2], mita=k[3], kuka=k[4], tieto=k[5]) | ajat.get(m[1], {}))
        elif nyt is not None and r.startswith("**"):
            nyt["rivit"].append(r.strip())
    return palat


def palan_aika(palat, i, kesto):
    a = min(x["t"] for x in palat[i]["ankkurit"])
    return a, (min(x["t"] for x in palat[i + 1]["ankkurit"]) if i + 1 < len(palat) else kesto)


def kohta(t, levytys="kullervo1"):
    """Mikä pala soi hetkellä t: (pala, alku, loppu, menneet ankkurit, seuraava ankkuri)."""
    palat = lue_opas(levytys)
    i = max((k for k in range(len(palat)) if min(x["t"] for x in palat[k]["ankkurit"]) <= t + 0.05), default=0)
    a, b = palan_aika(palat, i, 1e9)
    kaikki = sorted((x for p in palat for x in p["ankkurit"]), key=lambda x: x["t"])
    return palat[i], a, b, [x for x in kaikki if x["t"] <= t + 0.05][-3:], next((x for x in kaikki if x["t"] > t + 0.05), None)


def hakemisto(_):
    s = OPAS.read_text(encoding="utf-8")
    laji = {}
    for p in lue_opas():
        for x in p["ankkurit"]:
            laji.setdefault(x["laji"], []).append(f"`{x['id']}`")
    t = "\n".join(f"- **{k}** ({len(laji[k])}): {' · '.join(laji[k])}" for k in LAJIT if k in laji)
    s = re.sub(r"<!-- hakemisto -->.*<!-- /hakemisto -->", lambda _: f"<!-- hakemisto -->\n{t}\n<!-- /hakemisto -->", s, flags=re.S)
    OPAS.write_text(s, encoding="utf-8", newline="\n")
    print("Hakemisto päivitetty:", ", ".join(f"{k} {len(v)}" for k, v in laji.items()))


def lue(levytys):
    """Kuunneltava versio: sama opas, jokaisella kohdalla aika ja palan voima (▁ = pp, █ = ff)."""
    db = piirteet(levytys)["db"].astype("f4")
    palat, kesto, u = lue_opas(levytys), len(db) * 0.01, []
    lo, hi = np.percentile(db, 3), np.percentile(db, 99)
    for i, p in enumerate(palat):
        a, b = palan_aika(palat, i, kesto)
        osat = [10 * np.log10(np.mean(10 ** (x / 10))) for x in np.array_split(db[int(a * 100):int(b * 100)], 12)]
        voima = "".join("▁▂▃▄▅▆▇█"[int(np.clip((x - lo) / (hi - lo) * 8, 0, 7))] for x in osat)
        u += [f"## {mmss(a)}–{mmss(b)} · {p['nimi']}", f"voima `{voima}`", "", *[r + "  " for r in p["rivit"]], ""]
        for x in p["ankkurit"]:
            u.append(f"- **{mmss(x['t'])}**" + (f"–{mmss(x['loppu'])}" if x.get("loppu") else "") + f" {x['mita']} *{x['kuka']}* · `{x['id']}`")
        u.append("")
    ulos = JUURI / f"runs/opas/kuunteluopas_{levytys}.md"
    otsikko = f"# Kuunteluopas ajoilla: {levytys}\n\nTehty oppaasta `docs/kuunteluopas.md` ja ajoista `annotations/ajat_{levytys}.json`. Älä muokkaa tätä: aja `opas.py lue`.\n\n"
    ulos.write_text(otsikko + "\n".join(u), encoding="utf-8", newline="\n")
    print(ulos)


def tarkista(levytys):
    data = json.loads((JUURI / f"annotations/ajat_{levytys}.json").read_text(encoding="utf-8"))
    palat, ajat, tahdit, v = lue_opas(levytys), data["ajat"], {int(k): x for k, x in data["tahdit"].items()}, []
    kaikki = [x for p in palat for x in p["ankkurit"]]
    idt = [x["id"] for x in kaikki]
    v += [f"sama ankkuri kahdesti: {i}" for i in set(idt) if idt.count(i) > 1]
    v += [f"ankkurilta puuttuu aika: {i}" for i in idt if i not in ajat] + [f"aika ilman ankkuria: {i}" for i in ajat if i not in idt]
    if v:
        sys.exit("\n".join(v))
    v += [f"pala {p['nro']}: puuttuu Kuuluu, Rytmi tai Tunne" for p in palat if len(p["rivit"]) != 3]
    v += [f"{x['id']}: outo laji {x['laji']}" for x in kaikki if x["laji"] not in LAJIT]
    alut = [min(x["t"] for x in p["ankkurit"]) for p in palat]
    v += [f"palat väärässä järjestyksessä: {palat[i]['nro']} ja {palat[i + 1]['nro']}" for i in range(len(alut) - 1) if alut[i + 1] < alut[i]]
    for x in kaikki:
        if x.get("loppu") and x["loppu"] <= x["t"]:
            v.append(f"{x['id']}: loppu ennen alkua")
        if m := re.match(r"(\d+)(½)?", x["tahti"]):  # tahtinumero ja aika täsmäävät tahtikarttaan
            n = int(m[1])
            if n in tahdit and n + 1 in tahdit:
                odotus = tahdit[n] + (0.5 if m[2] else 0) * (tahdit[n + 1] - tahdit[n])
                if abs(odotus - x["t"]) > 1.0:
                    v.append(f"{x['id']}: tahti {x['tahti']} on {mmss(odotus)}, aika {mmss(x['t'])}")
    teksti = OPAS.read_text(encoding="utf-8")
    v += [f"tuntematon ankkuri tekstissä: {i}" for i in sorted(set(re.findall(r"`(\w+)`", teksti)) - set(idt)) if not i[0].isdigit()]
    runko = teksti.split("## 4.")[1].split("## 5.")[0]
    v += [f"ei kuulu oppaaseen: '{m[0]}' … {runko[max(0, m.start() - 30):m.end() + 20]!r}" for m in re.finditer(KIELLETYT, runko, re.I)]
    t = sorted(x["t"] for x in kaikki)
    print(f"{len(palat)} palaa, {len(kaikki)} ankkuria · palan keskipituus {np.mean(np.diff(alut)):.1f} s · ankkuri keskimäärin {np.mean(np.diff(t)):.1f} s välein")
    print("Pitkät välit ilman ankkuria:", ", ".join(f"{mmss(a)} ({b - a:.0f} s)" for a, b in zip(t, t[1:]) if b - a > 8) or "ei yhtään")
    print("\n".join(v) or "Eheä.")
    return not v


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("komento", choices=["kuvat", "lue", "tarkista", "hakemisto"])
    ap.add_argument("levytys", nargs="?", default="kullervo1")
    ap.add_argument("--alku", type=float, default=0)
    ap.add_argument("--loppu", type=float, default=1e9)
    a = ap.parse_args()
    if a.komento == "kuvat":
        kuvat(a.levytys, a.alku, a.loppu)
    elif a.komento == "tarkista":
        sys.exit(0 if tarkista(a.levytys) else 1)
    else:
        dict(lue=lue, hakemisto=hakemisto)[a.komento](a.levytys)


if __name__ == "__main__":
    main()
