"""MediaPipen 478 pistettä oikealle iholle: säde kameran läpi lähimpään etupintaan. -> vastaavuus.npz (kolmio, painot, lähin kärki). vastaavuus.py kuva.jpg [muoto]"""
import sys, pathlib, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import mittaa as M
J = M.J; sys.path[:0] = [str(J / "elokuva"), str(J / "osa2/kohtaus1")]; import keho as K, poika8_muoto
r = M.tunnista(sys.argv[1]); im = r[3]; H, W = im.shape[:2]; P = r[0][:, :2]; k = K.lue_keho("poika8"); v = k["v"]; F = k["tahot"][k["ryhma"] == "body"]; F = F[F.min(1) >= 0]; T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); T = T[v[T].mean(1)[:, 1] > 1.13]
c = np.array([0, 1.271855 - .012, .11844 - .055]); f = 215 / 36 * W; po = np.load(J / 'build/osa2/mocap/lihakset.npz')['pohja']; pk = np.load(pathlib.Path(sys.argv[1]).with_name(pathlib.Path(sys.argv[1]).stem + '_p.npy'))
for _ in range(6): cam = c + [0, 0, 1.6]; q = v[po] - cam; c = c + np.array([np.median((q[:, 0] - (pk[:, 0] - W / 2) * pk[:, 2] / f)), np.median(q[:, 1] - (H / 2 - pk[:, 1]) * pk[:, 2] / f), np.median(-q[:, 2] * -1 + pk[:, 2])])
print('kameran korjaus', c); q = v - cam; X = np.stack([W / 2 + f * q[:, 0] / -q[:, 2], H / 2 - f * q[:, 1] / -q[:, 2]], 1); A, B, C = X[T[:, 0]], X[T[:, 1]], X[T[:, 2]]; den = (B[:, 1] - C[:, 1]) * (A[:, 0] - C[:, 0]) + (C[:, 0] - B[:, 0]) * (A[:, 1] - C[:, 1]); den[np.abs(den) < 1e-9] = 1e-9; tri, bar, pt = [], [], []
for p in P:
    a = ((B[:, 1] - C[:, 1]) * (p[0] - C[:, 0]) + (C[:, 0] - B[:, 0]) * (p[1] - C[:, 1])) / den; b = ((C[:, 1] - A[:, 1]) * (p[0] - C[:, 0]) + (A[:, 0] - C[:, 0]) * (p[1] - C[:, 1])) / den; g = 1 - a - b; ok = (a >= -.02) & (b >= -.02) & (g >= -.02); z = np.where(ok, a * v[T[:, 0], 2] + b * v[T[:, 1], 2] + g * v[T[:, 2], 2], -9); i = int(np.argmax(z)); tri.append(T[i]); bar.append([a[i], b[i], g[i]]); pt.append(np.array([a[i], b[i], g[i]]) @ v[T[i]] if z[i] > -8 else [np.nan] * 3)
tri, bar, pt = np.array(tri), np.array(bar), np.array(pt); lah = tri[np.arange(478), bar.argmax(1)]; vi = np.unique(T); XV = X[vi] / f * 1530; Z = v[vi, 2] * 1000
for i, p in enumerate(P):                                                                  # luomien raossa ja suun raossa säde menee aukosta sisään: silloin lähin etupinnan kärki
    e = np.hypot(*(XV - p / f * 1530).T); et = Z[e < 3.5].max(initial=-9e9)
    if np.isnan(pt[i, 0]) or pt[i, 2] * 1000 < et - 4 and abs(pt[i, 0]) < .055: j = vi[np.argmin(e + 2.0 * np.maximum(et - Z - .8, 0))]; lah[i], tri[i], bar[i], pt[i] = j, j, [1, 0, 0], v[j]
np.savez(pathlib.Path(__file__).parents[1] / "vastaavuus.npz", kamera=c, tri=tri, bar=bar, piste=pt, karki=lah)
vanha = np.load(J / "build/osa2/mocap/lihakset.npz")["pohja"]; e = 1000 * np.linalg.norm(v[vanha] - pt[:468], axis=1); import kasvosiirto as S
for n, i in (("kulmat", S.KULMAT), ("luomet", S.LUOMET), ("suu", S.SUU), ("muut", S.MUUT), ("kaikki", range(468))): x = e[list(i)]; print(n, "vanhan vastaavuuden virhe mm: mediaani %.1f, suurin %.1f, yli 5 mm: %d / %d" % (np.nanmedian(x), np.nanmax(x), np.nansum(x > 5), len(x)))
d = lambda a, b: 1000 * np.linalg.norm(pt[a] - pt[b]); print("mm: ex-en %.1f en-en %.1f ex-ex %.1f aukko %.1f iiris %.1f suu %.1f al-al %.1f 234-454 %.1f kulma sisä-silmä %.1f huippu-yläluomi %.1f" % ((d(33, 133) + d(362, 263)) / 2, d(133, 362), d(33, 263), (abs(pt[159] - pt[145])[1] + abs(pt[386] - pt[374])[1]) * 500, np.ptp(P[[469, 471], 0]) / f * 1.53 * 1000, d(61, 291), d(129, 358), d(234, 454), 1000 * (pt[107][1] - pt[[33, 133], 1].mean()), 1000 * (pt[105][1] - pt[159][1])))
