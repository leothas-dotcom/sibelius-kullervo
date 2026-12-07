r"""Yksi elokuva: monologit I ja II peräkkäin, välissä hiljainen taite. Rakentaa paketin build/kiusaukset/.

  .venv\Scripts\python.exe -I analysis\yhdista.py [--tauko 4.0] [--haivytys 2.0]

  build/kiusaukset/soundtrack.wav   mono1 (oma loppunsa; jos levytys katkeaa kesken soiton, lyhyt häivytys) + hiljaisuus
                                    + mono2; 48 kHz stereo 24 bit
  build/kiusaukset/ohjaus.f32/json  kanavat peräkkäin; taitteen ruudut hiljaisuutta (tasot 0; f0- ja tempokanavat pitävät
                                    edellisen arvon); kumpikin osa säilyttää oman normalisointinsa
  annotations/tapahtumat_kiusaukset.json, ankkurit_kiusaukset.json, orkestraatio_kiusaukset.json
                                    mono2:n ajat + siirto_s; id:t (m1_*, m2_*) ennallaan; osat-lista (osa1, taite, osa2)
Siirto on kokonainen määrä ruutuja (1/30 s), joten osan 2 ruudut osuvat samaan ruudukkoon. Mitään aikaa ei kirjoiteta käsin:
siirto = ceil((mono1:n kesto + tauko) * 30) / 30. Paketit mono1 ja mono2 eivät muutu.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
ANN = ROOT / "annotations"
AIKAKENTAT = ("t", "alku", "loppu", "huippu", "alku_s", "loppu_s")
PIDA = {"laulu_f0", "basso_f0", "tempo"}      # taitteessa edellinen arvo (ei hyppyä nollaan)


def siirra(x, d):
    """Siirtää kaikki aikakentät (myös sisäkkäiset listat ja pelkät aikalistat) d sekuntia."""
    if isinstance(x, list):
        if x and all(isinstance(v, (int, float)) for v in x):
            return [round(v + d, 3) for v in x]
        return [siirra(v, d) for v in x]
    if isinstance(x, dict):
        return {k: (round(v + d, 3) if k in AIKAKENTAT and isinstance(v, (int, float)) else siirra(v, d)) for k, v in x.items()}
    return x


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--tauko", type=float, default=4.0, help="hiljainen taite monologien välissä (s)")
    ap.add_argument("--haivytys", type=float, default=2.0, help="mono1:n loppuhäivytys, jos levytys katkeaa kesken soiton (s)")
    a = ap.parse_args()
    b1, b2, out = ROOT / "build" / "mono1", ROOT / "build" / "mono2", ROOT / "build" / "kiusaukset"
    out.mkdir(parents=True, exist_ok=True)

    # ---------------------------------------------------------------- ääni
    x1, sr = sf.read(b1 / "soundtrack.wav", dtype="float32", always_2d=True)
    x2, sr2 = sf.read(b2 / "soundtrack.wav", dtype="float32", always_2d=True)
    assert sr == sr2, "näytetaajuudet eroavat"
    m1 = json.loads((b1 / "ohjaus.json").read_text(encoding="utf-8"))
    m2 = json.loads((b2 / "ohjaus.json").read_text(encoding="utf-8"))
    fps = m1["fps"]
    dur1 = len(x1) / sr
    # katkeaako mono1 kesken soiton? viimeisen sekunnin taso vs hiljaisimman 10 %:n taso (0,1 s:n RMS)
    rms = np.sqrt(np.mean(x1[: len(x1) // (sr // 10) * (sr // 10)].reshape(-1, sr // 10, x1.shape[1]) ** 2, axis=(1, 2)))
    lopussa = 20 * np.log10(max(float(rms[-10:].mean()), 1e-9))
    hiljainen = 20 * np.log10(max(float(np.percentile(rms, 10)), 1e-9))
    katkeaa = lopussa > hiljainen + 10
    if katkeaa and a.haivytys > 0:
        n = int(a.haivytys * sr)
        x1 = x1.copy()
        x1[-n:] *= (np.cos(np.linspace(0, np.pi / 2, n)) ** 2)[:, None]
    siirto = math.ceil(round((dur1 + a.tauko) * fps, 6)) / fps
    gap = int(round(siirto * sr)) - len(x1)
    y = np.concatenate([x1, np.zeros((gap, x1.shape[1]), np.float32), x2])
    sf.write(out / "soundtrack.wav", y, sr, subtype="PCM_24")
    kesto = len(y) / sr

    # ---------------------------------------------------------------- kanavat
    names1 = [k["nimi"] for k in m1["kanavat"]]
    names2 = [k["nimi"] for k in m2["kanavat"]]
    assert names1 == names2, "kanavat eroavat: aja putki.py --cuet molemmille"
    F1 = np.fromfile(b1 / "ohjaus.f32", dtype="<f4").reshape(m1["frames"], m1["kanavia"])
    F2 = np.fromfile(b2 / "ohjaus.f32", dtype="<f4").reshape(m2["frames"], m2["kanavia"])
    i2 = int(round(siirto * fps))
    if F1.shape[0] > i2:
        F1 = F1[:i2]
    G = np.zeros((i2 - F1.shape[0], F1.shape[1]), np.float32)
    for c, nm in enumerate(names1):
        if nm in PIDA:
            G[:, c] = F1[-1, c]
    F = np.concatenate([F1, G, F2]).astype("<f4")
    F.tofile(out / "ohjaus.f32")
    osat = [{"id": "osa1", "paketti": "mono1", "alku": 0.0, "loppu": round(dur1, 4)},
            {"id": "taite", "alku": round(dur1, 4), "loppu": round(siirto, 4)},
            {"id": "osa2", "paketti": "mono2", "alku": round(siirto, 4), "loppu": round(kesto, 4)}]
    meta = {"fps": fps, "frames": int(F.shape[0]), "kesto_s": round(kesto, 4), "kanavia": len(names1),
            "asettelu": m1["asettelu"], "kanavat": m1["kanavat"], "osat": osat, "siirto_s": round(siirto, 4),
            "tauko_s": a.tauko, "mono1_haivytys_s": a.haivytys if katkeaa else 0.0,
            "normalisointi": {"osa1": m1.get("normalisointi"), "osa2": m2.get("normalisointi"),
                              "huom": "kumpikin osa normalisoitu oman levytyksensä yli; tasot vertailukelpoisia vain osan sisällä"},
            "lahde": {"osa1": m1.get("lahde"), "osa2": m2.get("lahde")}}
    (out / "ohjaus.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")

    # ---------------------------------------------------------------- tapahtumat, ankkurit, orkestraatio
    def yhdista_json(nimi, tyhja_ok=False):
        p1, p2 = ANN / f"{nimi}_mono1.json", ANN / f"{nimi}_mono2.json"
        if not (p1.exists() and p2.exists()):
            if tyhja_ok:
                return None
            raise SystemExit(f"puuttuu {p1.name} tai {p2.name}")
        d1 = json.loads(p1.read_text(encoding="utf-8"))
        d2 = siirra(json.loads(p2.read_text(encoding="utf-8")), siirto)
        d = {"_ohje": f"GENEROITU (analysis/yhdista.py): {nimi}_mono1 + {nimi}_mono2 (ajat + siirto_s). Älä muokkaa käsin.",
             "paketti": "kiusaukset", "kesto_s": round(kesto, 3), "siirto_s": round(siirto, 4), "osat": osat}
        for k in list(dict.fromkeys(list(d1) + list(d2))):
            if k in ("_ohje", "paketti", "kesto_s"):
                continue
            v1, v2 = d1.get(k), d2.get(k)
            if isinstance(v1, list) or isinstance(v2, list):
                l1 = [({**e, "osa": "osa1"} if isinstance(e, dict) else e) for e in (v1 or [])]
                l2 = [({**e, "osa": "osa2"} if isinstance(e, dict) else e) for e in (v2 or [])]
                d[k] = l1 + l2
            elif isinstance(v1, dict) or isinstance(v2, dict):
                d[k] = {"osa1": v1, "osa2": v2}
            else:
                d[k] = {"osa1": v1, "osa2": v2} if v1 != v2 else v1
        (ANN / f"{nimi}_kiusaukset.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        return d

    ev = yhdista_json("tapahtumat")
    ank = yhdista_json("ankkurit")
    ork = yhdista_json("orkestraatio", tyhja_ok=True)
    print(f"build/kiusaukset: {kesto:.2f} s (mono1 {dur1:.2f} s{' + häivytys ' + str(a.haivytys) + ' s' if katkeaa else ''}, "
          f"taite {siirto - dur1:.2f} s, mono2 alkaa {siirto:.4f} s), {F.shape[0]} ruutua x {len(names1)} kanavaa; "
          f"aksentit {len(ev['aksentit'])}, ankkurit {len(ank['ankkurit'])}, avainhetket {len(ank['avainhetket'])}"
          + (f", orkestraatiorivit {len(ork['rivit'])}" if ork else ""))


if __name__ == "__main__":
    main()
