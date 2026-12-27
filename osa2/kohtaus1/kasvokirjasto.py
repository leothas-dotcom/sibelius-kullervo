"""Oikeat kasvotallenteet Kullervon lihaksiksi (27.12.2026). Lähteet ja lisenssit: osa2/kohtaus1/kasvolahteet.md.
.venv/Scripts/python.exe osa2/kohtaus1/kasvokirjasto.py  -> build/osa2/mocap/lihakset.npz (samat kentät kuin kasvosiirto.py: <nimi>_t, _w, _kul, _kat)
Kaksi muotoa: MediaPipe-pisteet videosta (ratkaistaan kasvosiirto.py:llä) ja FACS-lihasarvot ajassa (UpStory, BRED: OpenFace-csv), jotka vastaavat suoraan pojan lihaksia."""
import csv
import sys
from pathlib import Path

import numpy as np

import kasvosiirto as S

J = Path(__file__).resolve().parents[2]; H = J / "build/osa2/kasvohaku"
VIDEOT = {"hymy_hidas": ("7495057", .15, (0, 12.7)), "katse_alas": ("6952529", 9.0, (0, 12.9)), "hymy_ujo": ("8471504", .1, (0, 11.0))}
AU = {"haikeus_poika": ("haikeus1_up_P317r1_lapsi31", 5.2), "haikeus_hidas": ("haikeus2_up_P265r2_lapsi6", 3.9), "hymy_pieni": ("hymy2_up_P242r2_lapsi33", 5.0), "suru": ("suru1_bred_15", 2.8), "viha": ("viha1_bred_5", 2.9)}
# FACS-yksikkö -> pojan lihas ja kerroin (OpenFace 0-5)
VASTAA = {"AU12_r": ("suupielet", .36), "AU06_r": ("siristys", .16), "AU01_r": ("kulma_sisa", .30), "AU04_r": ("kulma_alas", .30), "AU15_r": ("suu_alas", .55), "AU45_r": ("luomi_kiinni", .30)}


def au(nimi, loppu):
    r = list(csv.reader(open(H / f"arkistot/parhaat/{nimi}.csv"))); k = {n: i for i, n in enumerate(r[0])}; X = np.array([[float(q or 0) for q in x] for x in r[1:]]); t = X[:, k["t"]]; ok = t <= loppu; X, t = X[ok], t[ok]; W = np.zeros((len(t), len(S.YKSIKOT))); ni = list(S.YKSIKOT)
    for a, (l, c) in VASTAA.items():
        if a not in k: continue
        x = X[:, k[a]]; x = np.convolve(np.pad(x, 4, mode="edge"), np.hanning(9) / np.hanning(9).sum(), "valid"); lepo = 0 if a in ("AU12_r", "AU15_r", "AU06_r") else np.percentile(x, 8); W[:, ni.index(l)] = np.clip((x - lepo) * c, 0, 1)
    f = lambda n, c: np.degrees(X[:, k[n]] - np.median(X[:, k[n]])) * c if n in k else np.zeros(len(t))                      # lapset katsovat pelilautaa: pään ja katseen suunta muualta, vain pieni eläminen tästä
    g = lambda x: np.convolve(np.pad(x, 6, mode="edge"), np.hanning(13) / np.hanning(13).sum(), "valid"); return t, W, np.stack([g(f("pose_Rx", .35)), g(f("pose_Ry", .35)), g(f("pose_Rz", .35))], 1), np.stack([g(f("gaze_angle_x", .25)), g(f("gaze_angle_y", .25))], 1)


if __name__ == "__main__":
    for n, (f, _, _) in VIDEOT.items(): d = np.load(H / f"pelit_ja_videot/arvot/{f}.npz"); np.savez(S.MO / f"{n}.npz", t=d["t"], L=d["pisteet"] / np.array([640, 480, 640]))
    pois = (*S.EI["hymy"], "kulma_alas");                              # kulmien painuminen tekee hymystä ovelan
    S.EI = {n: pois for n in VIDEOT}; S.PATKAT = {n: (t0, vali) for n, (_, t0, vali) in VIDEOT.items()}; S.laske(); d = dict(np.load(S.MO / "lihakset.npz"))
    for n, (f, loppu) in AU.items(): t, W, kul, kat = au(f, loppu); d.update({f"{n}_t": t, f"{n}_w": W.astype(np.float32), f"{n}_kul": kul.astype(np.float32), f"{n}_kat": kat.astype(np.float32)}); print(n, len(t), {list(S.YKSIKOT)[i]: W[::max(1, len(W) // 8), i].round(2).tolist() for i in np.argsort(-W.max(0))[:4]})
    np.savez_compressed(S.MO / "lihakset.npz", **d)
