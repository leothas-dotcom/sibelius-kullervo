r"""Orkestraatio fraaseittain: mitkä soitinryhmät soivat, paksuus, rekisteri, tekstuuri, dynamiikka/tempo, luonne ja
laulun suhde orkesteriin. Lukee putki.py:n tuotokset (ohjaus.f32/json, tapahtumat, stemmit) ja kirjoittaa
annotations/orkestraatio_<p>.json sekä kuunteluoppaan taulukkorivit runs/cuet/orkestraatio_<p>.md (liitetään
docs/kuunteluopas.md:hen käsin tarkistettuna).

  .venv\Scripts\python.exe -I analysis\orkestraatio.py mono1 mono2

Näyttö jokaisessa väitteessä: M = mitattu (mikä piirre), K = Kuokkala 1992 (tahdit; aika tahtikartasta, joka
ankkuroidaan avainhetkiin, ei käsin kirjoitettuihin sekunteihin), arvio = päätelmä. Soitinkohtainen mittaus on heikko:
Demucs ei erottele orkesterin soittimia, PANNs (AudioSet) tunnistaa soitinryhmiä orkesterimiksistä epävarmasti
(ks. docs/tyokalut.md, Opit 7). Luonne on aina tulkinta.
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
MODELS = ROOT / "models"
SR = 44100

# Kuokkalan (1992) partituurikuvaukset tahteina (docs/tutkimus.md §2.1-2.2, kuunteluopas v1). Ei aikoja: aika lasketaan
# tahtikartasta, jonka kiintopisteet ovat avainhetkiä (id -> tahti).
KARTTA = {
    "mono1": [("m1_kh_01_aani_sisaan", 1373), ("m1_kh_09_aisakello_huippu", 1434), ("m1_17_jalkisoitto", 1490)],
    "mono2": [("m2_kh_00_aani_sisaan", 311), ("m2_kh_03_verkko", 320), ("m2_kh_11_toinen_aalto", 355)],
}
KUOKKALA = {
    "mono1": [
        (1365, 1372, ["jouset", "puupuhaltimet"], "kirveenheiton purkauksen hiipuva seestymisvaihe (s. 168-171)"),
        (1373, 1385, [], "koko- ja puoliaskelaiheet (taulukko 17)"),
        (1386, 1402, ["fagotit + kontrafagotti", "sellot", "kontrabassot"], "kahdeksasosasyke (s. 216)"),
        (1389, 1399, ["huilu", "1. viulut"], "kuudestoistaosa-tuulikuviot cresc-dim"),
        (1403, 1410, ["1. viulut", "2. viulut"], "soutuaihe: nopeasti toistuvat crescendot ilman loppuvetoa"),
        (1403, 1416, ["sellot", "kontrabassot"], "kahdeksasosaliike (juoksu)"),
        (1424, 1489, ["jouset"], "sekstoli- ja kvintolikuviot, jousten sävelkentät, hevosen laukka"),
        (1428, 1431, ["vasket"], "vaskia dramaattisena sävynä"),
        (1466, 1468, ["harppu"], "harpun kahden oktaavin aaltoliike (tuuli)"),
        (1490, 1503, ["jouset"], "interludi VI: jousten liikkuva sävelkenttä"),
        (1504, 1511, ["trumpetit", "jouset"], "Moderato: trumpettien kylän naisten rytmiaihe, jousten duurivariantti"),
    ],
    "mono2": [
        (309, 311, [], "johdanto: kvartti- ja septimiaiheet, puoliaskel"),
        (320, 354, ["2. viulut"], "1. aalto: p-aaltokuvio (nuottiesimerkki 148, tahti 321)"),
        (338, 340, [], "triolikuviot = vavistus"),
        (355, 380, [], "2. aalto: hiljaisempi, intiimimpi"),
    ],
}
YLEINEN_K = {"mono1": "monologi enimmäkseen puupuhaltimin ja jousin, lyyrinen (Kuokkala s. 223)",
             "mono2": "dynamiikka pp-mf, Moderato -> Adagio (Kuokkala)"}
PANNS = {"jouset": ["Bowed string instrument", "String section", "Violin, fiddle", "Cello", "Double bass"],
         "pizzicato": ["Pizzicato"], "huilu": ["Flute"], "klarinetti": ["Clarinet"],
         "puupuhaltimet": ["Wind instrument, woodwind instrument"],
         "vasket": ["Brass instrument", "French horn", "Trumpet", "Trombone"], "harppu": ["Harp"],
         "patarummut": ["Timpani"], "isorumpu": ["Bass drum"], "tamtam/gongi": ["Gong"], "kellot": ["Tubular bells", "Glockenspiel", "Bell"]}


def lataa(p):
    ev = json.loads((ROOT / "annotations" / f"tapahtumat_{p}.json").read_text(encoding="utf-8"))
    ank = json.loads((ROOT / "annotations" / f"ankkurit_{p}.json").read_text(encoding="utf-8"))
    meta = json.loads((ROOT / "build" / p / "ohjaus.json").read_text(encoding="utf-8"))
    F = np.fromfile(ROOT / "build" / p / "ohjaus.f32", dtype="<f4").reshape(meta["frames"], meta["kanavia"])
    idx = {k["nimi"]: i for i, k in enumerate(meta["kanavat"])}
    return ev, ank, meta, F, idx


def tahtikartta(p, ank):
    """Tahti -> aika paloittain lineaarisesti avainhetkien kautta (ensimmäisen ja viimeisen välin kulmakerroin jatkuu)."""
    t = {h["id"]: h["t"] for h in ank["avainhetket"]}
    t.update({a["id"]: a["alku_s"] for a in ank["ankkurit"]})
    pts = sorted((tahti, t[i]) for i, tahti in KARTTA[p] if i in t)
    xs, ys = np.array([a for a, _ in pts], float), np.array([b for _, b in pts], float)

    def aika(tahti):
        if tahti <= xs[0]:
            k = (ys[1] - ys[0]) / (xs[1] - xs[0])
            return float(ys[0] + (tahti - xs[0]) * k)
        if tahti >= xs[-1]:
            k = (ys[-1] - ys[-2]) / (xs[-1] - xs[-2])
            return float(ys[-1] + (tahti - xs[-1]) * k)
        return float(np.interp(tahti, xs, ys))
    return aika


def panns_orkesteri(orch):
    """PANNs CNN14 SED orkesteristemmistä, 100 Hz, valitut luokat (ryhmän maksimi)."""
    import librosa
    labels = Path.home() / "panns_data" / "class_labels_indices.csv"
    if not labels.exists():
        labels.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(MODELS / "panns" / "class_labels_indices.csv", labels)
    from panns_inference import SoundEventDetection
    from panns_inference import labels as audioset
    import torch
    audio = librosa.resample(orch.astype(np.float32), orig_sr=SR, target_sr=32000)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    sed = SoundEventDetection(checkpoint_path=str(MODELS / "panns" / "Cnn14_DecisionLevelMax_mAP=0.385.pth"), device=dev)
    chunk, ctx = 32000 * 20, 32000
    parts = []
    for s in range(0, len(audio), chunk):
        a, b = max(0, s - ctx), min(len(audio), s + chunk + ctx)
        fw = sed.inference(audio[None, a:b])[0]
        lo = (s - a) // 320
        parts.append(fw[lo:lo + (min(s + chunk, len(audio)) - s) // 320])
    del sed
    if dev == "cuda":
        torch.cuda.empty_cache()
    P = np.concatenate(parts)
    return {k: P[:, [audioset.index(c) for c in v]].max(1) for k, v in PANNS.items()}


def rekisteriosuudet(orch):
    """Orkesterin energian osuus rekistereittäin (CQT C1-C9, ~10 Hz): matala < C3, keski C3-C5, korkea >= C5."""
    import librosa
    C = np.abs(librosa.cqt(orch.astype(np.float32), sr=SR, hop_length=4352, fmin=librosa.note_to_hz("C1"),
                           n_bins=8 * 12, bins_per_octave=12)) ** 2
    rate = SR / 4352
    low, mid, high = C[:24].sum(0), C[24:48].sum(0), C[48:].sum(0)
    tot = low + mid + high + 1e-12
    return np.arange(C.shape[1]) / rate, np.stack([low / tot, mid / tot, high / tot]), 10 * np.log10(tot)


def jaksot(ev, ank, kesto, max_s=8.0, min_s=2.5):
    """Rivit: osioiden rajat + laulufraasien alut ja loput; yli max_s jaksot jaetaan tasan, alle min_s yhdistetään."""
    rajat = {0.0, float(kesto)}
    rajat |= {round(a["alku_s"], 2) for a in ank["ankkurit"]}
    for f in ev["laulu_fraasit"]:
        rajat |= {round(f["alku"], 2), round(f["loppu"], 2)}
    r = sorted(x for x in rajat if 0 <= x < kesto - 0.5) + [float(kesto)]
    # yhdistä lyhyet (paitsi osion rajat säilyvät, jos mahdollista)
    osio = {round(a["alku_s"], 2) for a in ank["ankkurit"]}
    ok = True
    while ok:
        ok = False
        for i in range(1, len(r) - 1):
            if r[i] - r[i - 1] < min_s or r[i + 1] - r[i] < min_s:
                if r[i] in osio and r[i] - r[i - 1] >= 1.0 and r[i + 1] - r[i] >= 1.0:
                    continue
                del r[i]
                ok = True
                break
    out = []
    for a, b in zip(r, r[1:]):
        n = int(np.ceil((b - a) / max_s))
        for k in range(n):
            out.append((a + (b - a) * k / n, a + (b - a) * (k + 1) / n))
    return out


def osio_id(ank, t):
    o = [a["id"] for a in ank["ankkurit"] if a["alku_s"] <= t < a["loppu_s"]]
    return o[0] if o else ank["ankkurit"][-1]["id"]


def analysoi(p, panns=True):
    ev, ank, meta, F, idx = lataa(p)
    fps, kesto = meta["fps"], meta["kesto_s"]
    tf = np.arange(meta["frames"]) / fps
    st = {k: sf.read(ROOT / "build" / p / "stems" / f"{k}.wav", dtype="float32")[0] for k in ("other", "bass", "drums")}
    orch = st["other"] + st["bass"] + st["drums"]
    P = panns_orkesteri(orch) if panns else {}
    tP = np.arange(len(next(iter(P.values())))) / 100.0 if P else None
    # suhteellinen PANNs-näyttö: ryhmän arvo / sen p95 koko teoksessa (musiikin ajalta)
    soi = np.interp(tP, tf, F[:, idx["orkesteri_aanekkyys"]]) > 0.15 if P else None
    P95 = {k: max(float(np.percentile(v[soi], 95)), 1e-6) for k, v in P.items()} if P else {}
    tR, R, Lr = rekisteriosuudet(orch)
    aika = tahtikartta(p, ank)
    Kt = [(aika(a), aika(b + 1), soitt, kuvaus, a, b) for a, b, soitt, kuvaus in KUOKKALA[p]]
    ch = lambda n: F[:, idx[n]]
    # laulun peitto: asetukset.laulun_peitto[p] = [{alku: avainhetki-id}] -> sen jälkeen laulustemmin ääni ei ole laulua
    peitto = None
    try:
        aset = json.loads((ROOT / "visual" / "asetukset.json").read_text(encoding="utf-8"))
        ht = {h["id"]: h["t"] for h in ank["avainhetket"]}
        alut = [ht[q["alku"]] for q in aset.get("laulun_peitto", {}).get(p, []) if q.get("alku") in ht]
        peitto = min(alut) if alut else None
    except (OSError, ValueError, KeyError):
        peitto = None
    oa_kaikki = ch("orkesteri_aanekkyys")
    soiva = oa_kaikki[oa_kaikki > 0.12]
    med = {n: float(np.median(ch(n))) for n in ("paksuus", "tiheys", "artikulaatio", "leveys", "orkesteri_aanekkyys")}
    rivit = []
    for a, b in jaksot(ev, ank, kesto):
        m = (tf >= a) & (tf < b)
        if not m.any():
            continue
        ork = float(ch("orkesteri_aanekkyys")[m].mean())
        sija = float(np.mean(soiva <= ork)) if ork > 0.12 else 0.0     # tason sijoitus tämän levytyksen soivassa osassa
        lau = float(ch("laulu_aanekkyys")[m].mean())
        soi_l = float(ch("laulu_soi")[m].mean())
        if peitto is not None and a >= peitto:
            soi_l, lau = 0.0, 0.0
        paks = float(ch("paksuus")[m].mean())
        lev = float(ch("leveys")[m].mean())
        art = float(ch("artikulaatio")[m].mean())
        tih = float(ch("tiheys")[m].mean())
        pul = float(ch("pulssi")[m].mean())
        bpm = float(np.median(ch("tempo")[m]))
        mr = (tR >= a) & (tR < b)
        reg = R[:, mr].mean(1) if mr.any() else np.array([1 / 3] * 3)
        hits = [h for h in ev["aksentit"] if a <= h["t"] < b and h.get("selva", True)]   # vain selvät iskut (aksentit sisältää myös heikot)
        ohits = [h for h in hits if h["lahde"] != "laulu"]
        dur = b - a
        laji = {k: sum(1 for h in ohits if h["laji"] == k) for k in ("isku", "sointu", "pizz/harppu", "rumpu")}
        kaist = {k: sum(1 for h in ohits if h["kaista"] == k) for k in ("matala", "keski_matala", "keski", "korkea", "kirkas")}
        pit = [x for x in ev.get("pitkat", []) if x["alku"] < b and x["loppu"] > a]
        aal = [x for x in ev.get("aallot", []) if a <= x["huippu"] < b and x["lahde"] == "orkesteri"]
        pai = [x for x in ev.get("paisutukset", []) if x["alku"] < b and x["huippu"] > a]
        hii = [x for x in ev.get("hiipumiset", []) if x["alku"] < b and x["loppu"] > a]
        oa = ch("orkesteri_aanekkyys")
        # äkkipudotus kuvaan vain, jos orkesteri itse putoaa (pelkkä laulun fraasin loppu ei ole orkesterin subito)
        pud = [x for x in ev.get("pudotukset", []) if a <= x["t"] < b and
               oa[(tf >= x["t"] - 0.5) & (tf < x["t"])].mean() - oa[(tf >= x["t"] + 0.2) & (tf < x["t"] + 0.8)].mean() >= 0.12]
        kii = [x for x in ev.get("kiihdytykset", []) if x["alku"] < b and x["loppu"] > a]
        hid = [x for x in ev.get("hidastukset", []) if x["alku"] < b and x["loppu"] > a]
        pyy = [x for x in ev.get("pyyhkaisyt", []) if x["alku"] < b and x["loppu"] > a]

        # ---------- soittimet
        soitt = []

        def lisaa(nimi, varmuus, peruste):
            for s in soitt:
                if s["nimi"] == nimi:
                    if varmuus.startswith("M") and not s["varmuus"].startswith("M"):
                        s["varmuus"] = varmuus
                    s["peruste"] += "; " + peruste
                    return
            soitt.append({"nimi": nimi, "varmuus": varmuus, "peruste": peruste})

        if P:
            mp = (tP >= a) & (tP < b)
            rel = {k: float(np.mean(v[mp]) / P95[k]) if mp.any() else 0.0 for k, v in P.items()}
        else:
            rel = {}
        if ork < 0.12:
            pass
        else:
            if rel.get("jouset", 0) >= 0.45:
                osa = "ylä" if reg[2] >= 0.35 else ("ala" if reg[0] >= 0.35 else "keski")
                lisaa(f"jouset ({osa}rekisteri)", "M", f"PANNs jouset {rel['jouset']:.2f} x p95, rekisteri")
            if reg[0] >= 0.3 and kaist["matala"] / dur >= 0.6 and pul >= 0.5:
                lisaa("sellot/kontrabassot (tai fagotit): sykkivä matala linja", "M", f"matalan kaistan iskuja {kaist['matala'] / dur:.1f}/s, pulssi {pul:.2f}")
            if rel.get("puupuhaltimet", 0) >= 0.5 or rel.get("huilu", 0) >= 0.5 or rel.get("klarinetti", 0) >= 0.5:
                mitka = [k for k in ("huilu", "klarinetti") if rel.get(k, 0) >= 0.5]
                lisaa("puupuhaltimet" + (f" ({', '.join(mitka)}?)" if mitka else ""), "M-heikko",
                      "PANNs puupuhallin {:.2f}, huilu {:.2f}, klarinetti {:.2f} x p95".format(rel.get("puupuhaltimet", 0), rel.get("huilu", 0), rel.get("klarinetti", 0)))
            if rel.get("vasket", 0) >= 0.6:
                lisaa("vasket", "M-heikko", f"PANNs vasket {rel['vasket']:.2f} x p95")
            if (laji["pizz/harppu"] / dur >= 0.6 and art >= 0.35) or rel.get("harppu", 0) >= 0.7 or rel.get("pizzicato", 0) >= 0.7:
                lisaa("harppu/pizzicato (näppäilty)", "M-heikko", f"nopeasti vaimenevia iskuja {laji['pizz/harppu']} ({laji['pizz/harppu'] / dur:.1f}/s), PANNs harppu {rel.get('harppu', 0):.2f}, pizz {rel.get('pizzicato', 0):.2f}")
            if laji["rumpu"] >= 1 or rel.get("patarummut", 0) >= 0.7:
                lisaa("patarummut", "M-heikko", f"matalia lyömäsoitiniskuja {laji['rumpu']}, PANNs timpani {rel.get('patarummut', 0):.2f}")
            if rel.get("tamtam/gongi", 0) >= 0.8:
                lisaa("tamtam/gongi?", "M-heikko", f"PANNs gong {rel['tamtam/gongi']:.2f}")
        for t0, t1, sl, kuvaus, ba, bb in Kt:
            if t0 < b and t1 > a:
                for s_ in sl:
                    lisaa(s_, "K", f"Kuokkala t. {ba}-{bb}: {kuvaus}")
        if not soitt and ork >= 0.12:
            lisaa("jouset ja puupuhaltimet", "arvio", YLEINEN_K[p])

        # ---------- paksuus, rekisteri
        pk = "tutti" if (paks >= 0.62 and sija >= 0.8) else ("paksu" if paks >= 0.55 else ("keskipaksu" if paks >= 0.42 else ("ohut" if ork >= 0.2 else "lähes vaiti")))
        if ork < 0.12:
            pk = "vaiti"
        regs = [n for n, v in zip(("matala", "keski", "korkea"), reg) if v >= 0.25]
        rekisteri = "+".join(regs) if regs else "keski"

        # ---------- tekstuuri ja artikulaatio
        tekst = []
        if ork < 0.12:
            tekst.append("hiljaisuus")
        else:
            if len(pit) >= 2 and tih < 2.0:
                tekst.append("pitkä sävelkenttä (pidetyt äänet)")
            if pul >= 0.6 and kaist["matala"] + kaist["keski_matala"] >= 1.2 * dur:
                tekst.append("sykkivä kahdeksasosaliike")
            if tih >= 3.5:
                tekst.append("tiheä kuviointi/juoksut")
            if laji["sointu"] >= 1:
                tekst.append("sointuiskut")
            if len(aal) / dur >= 0.6:
                k_ = sum(1 for x in aal if x.get("katkeaa"))
                tekst.append(f"toistuvat aallot (cresc-dim){', katkeavat' if k_ >= len(aal) / 2 else ''}")
            if pyy:
                tekst.append("pyyhkäisy/arpeggio")
            if not tekst:
                tekst.append("liikkuva legato")
        artik = "staccato/näppäilty" if art >= 0.45 else ("aksentoitu" if art >= 0.3 else "legato")

        # ---------- dynamiikka ja tempo
        dyn = []
        for x in pai:
            dyn.append(f"paisuu {x['alku']:.1f}-{x['huippu']:.1f} ({x['muutos_db']:+.0f} dB)")
        for x in hii:
            dyn.append(f"hiipuu {x['alku']:.1f}-{x['loppu']:.1f} ({x['muutos_db']:+.0f} dB)")
        for x in pud:
            dyn.append(f"äkkipudotus {x['t']:.1f} (-{x['pudotus_db']:.0f} dB)")
        if len(aal) >= 2:
            dyn.append(f"{len(aal)} lyhyttä aaltoa")
        taso_s = ("hiljaisin neljännes" if sija < 0.25 else ("keskitaso" if sija < 0.75 else
                  ("voimakkain neljännes" if sija < 0.95 else "huippu (ylin 5 %)"))) if ork > 0.12 else "vaiti"
        tempo = (f"~{bpm:.0f} bpm" if pul >= 0.4 else "vapaa/ei selvää pulssia")
        for x in kii:
            tempo += f", kiihtyy {x['bpm0']:.0f}->{x['bpm1']:.0f} ({x['alku']:.0f}-{x['loppu']:.0f} s)"
        for x in hid:
            tempo += f", hidastuu {x['bpm0']:.0f}->{x['bpm1']:.0f} ({x['alku']:.0f}-{x['loppu']:.0f} s)"

        # ---------- luonne (tulkinta): enintään kaksi sanaa tärkeysjärjestyksessä, ei ristiriitaisia pareja
        ehd = []
        if ork < 0.12 and soi_l < 0.2:
            ehd += [("autio", 3), ("pysähtynyt", 3)]
        if pud:
            ehd.append(("äkillinen pysähdys", 3))
        if sija >= 0.7 and (tih >= 3 or kii):
            ehd.append(("kiihkeä", 3))
        if pai and max(x["muutos_db"] for x in pai) >= 10 and sija >= 0.5:
            ehd += [("kasvava", 2), ("uhkaava" if reg[0] >= 0.3 else "juhlava", 1)]
        if hii and not pai and sija < 0.6:
            ehd.append(("hiipuva", 2))
        if sija < 0.35 and reg[0] >= 0.35:
            ehd += [("tumma", 2), ("vakava", 1)]
        elif sija < 0.35 and reg[2] >= 0.35 and paks < 0.45:
            ehd += [("hauras", 2), ("tyyni", 1)]
        if pul >= 0.6 and tih >= 2 and 0.3 <= sija < 0.7:
            ehd.append(("levoton, liikkuva", 2))
        if len(aal) / dur >= 0.6 and sija >= 0.25:
            ehd.append(("aaltoileva", 1))
        if art >= 0.45 and reg[2] >= 0.3 and 0.2 <= sija < 0.7 and tih >= 2.5:
            ehd.append(("keveä (leikkisä?)", 1))
        if not ehd:
            ehd = [("hillitty" if sija < 0.35 else ("vakava" if reg[0] >= 0.3 else "tyyni"), 0)]
        lu = []
        for w, _ in sorted(ehd, key=lambda x: -x[1]):
            if w not in lu and len(lu) < 2:
                lu.append(w)
        var = "keski" if max(k for _, k in ehd) >= 3 else "heikko"

        # ---------- laulu ja orkesteri
        if peitto is not None and a >= peitto:
            suhde = "orkesteri yksin (laulustemmin ääni on soolosoitin, ei laulua)"
        elif soi_l < 0.15:
            suhde = "orkesteri yksin (laulu vaiti)"
        else:
            vaiti = np.interp([h["t"] for h in ohits], tf, ch("laulu_soi")) < 0.3 if ohits else np.array([])
            r = np.corrcoef(ch("orkesteri_aanekkyys")[m], ch("laulu_aanekkyys")[m])[0, 1] if m.sum() > 10 else 0.0
            if len(vaiti) >= 2 and vaiti.mean() >= 0.5:
                suhde = "vastaa (orkesterin iskut laulun tauoissa)"
            elif lau - ork >= 0.12:
                suhde = "säestää (orkesteri laulun alla)"
            elif ork - lau >= 0.08:
                suhde = "orkesteri peittää / kilpailee"
            elif r >= 0.6:
                suhde = "kulkee mukana (yhteinen paisunta)"
            else:
                suhde = "säestää"
        rivit.append({
            "alku": round(a, 2), "loppu": round(b, 2), "osio": osio_id(ank, a),
            "soittimet": soitt, "paksuus": round(paks, 3), "paksuus_luokka": pk, "rekisteri": rekisteri,
            "tekstuuri": tekst, "artikulaatio": artik, "artikulaatio_arvo": round(art, 3),
            "dynamiikka": {"taso": taso_s, "muutokset": dyn}, "tempo": tempo,
            "luonne": lu, "luonne_varmuus": var, "laulu_suhde": suhde,
            "mitattu": {"orkesteri_aanekkyys": round(ork, 3), "tason_sijoitus": round(sija, 2), "laulu_aanekkyys": round(lau, 3), "laulu_soi": round(soi_l, 2),
                        "rekisteri_osuus": [round(float(x), 2) for x in reg], "tiheys": round(tih, 2), "pulssi": round(pul, 2),
                        "leveys": round(lev, 3), "orkesteri_iskut": len(ohits), "iskulajit": laji,
                        "panns_suht": {k: round(v, 2) for k, v in rel.items()}},
        })
    return rivit


def md_rivit(rivit):
    out = ["| Aika | Osio | Soittimet (varmuus) | Paksuus, rekisteri | Tekstuuri, artikulaatio | Dynamiikka, tempo | Luonne (tulkinta) | Laulu ja orkesteri |",
           "|---|---|---|---|---|---|---|---|"]
    for r in rivit:
        def mm(t):
            return f"{int(t // 60)}:{t % 60:04.1f}"
        so = "; ".join(f"{s['nimi']} [{s['varmuus']}]" for s in r["soittimet"]) or "-"
        dy = r["dynamiikka"]["taso"] + ("; " + "; ".join(r["dynamiikka"]["muutokset"]) if r["dynamiikka"]["muutokset"] else "")
        out.append(f"| {mm(r['alku'])}-{mm(r['loppu'])} | {r['osio'][:5]} | {so} | {r['paksuus_luokka']}, {r['rekisteri']} | "
                   f"{', '.join(r['tekstuuri'])}; {r['artikulaatio']} | {dy}; {r['tempo']} | {', '.join(r['luonne'])} ({r['luonne_varmuus']}) | {r['laulu_suhde']} |")
    return "\n".join(out)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    pak = [a for a in sys.argv[1:] if not a.startswith("--")] or ["mono1", "mono2"]
    for p in pak:
        rivit = analysoi(p, panns="--ei-panns" not in sys.argv)
        d = {"_ohje": "GENEROITU (analysis/orkestraatio.py). Rivi = fraasi tai välisoiton osa (<= 8 s). varmuus: M mitattu "
                      "(peruste kertoo piirteen), M-heikko (PANNs-tunnistus orkesterimiksistä, epävarma), K Kuokkala 1992 "
                      "(tahdit, aika tahtikartasta), arvio. Luonne on tulkinta. paksuus 0..1 = ohjaus-kanavan keskiarvo.",
             "paketti": p, "rivit": rivit}
        (ROOT / "annotations" / f"orkestraatio_{p}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        (ROOT / "runs" / "cuet").mkdir(parents=True, exist_ok=True)
        (ROOT / "runs" / "cuet" / f"orkestraatio_{p}.md").write_text(md_rivit(rivit) + "\n", encoding="utf-8")
        print(f"{p}: {len(rivit)} riviä -> annotations/orkestraatio_{p}.json, runs/cuet/orkestraatio_{p}.md")


if __name__ == "__main__":
    main()
