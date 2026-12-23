"""Käden ote kahvasta laskettuna ihon pinnasta: jokainen sormi taipuu, kunnes iho koskettaa sylinteriä. Ajetaan venv:ssä: ote.py -> build/elokuva/keho/ote.npz
Tulos: käden asento kahvaan nähden (R, p) ja nivelten kiertovektorit lepoasennon akseleissa. Tarkistus koko käden ihosta: uppoama ja rako mm."""
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation as Rot

sys.path.insert(0, str(Path(__file__).resolve().parent))
import keho as K  # noqa: E402

SADE = .0165                                                     # kahvan säde, m
k = K.lue_keho("aikuinen")
v = k["v"].astype(float)
L, painot = K.lue_luusto(v)
J = lambda n: np.array(L[n]["paa"])
T = lambda n: np.array(L[n]["loppu"]) if not isinstance(L[n]["loppu"], str) else None
W = {}
for n, w in painot.items():
    if n.endswith(".L") and (n.startswith(("finger", "metacarpal", "wrist"))):
        for i, x in w:
            if i < K.VARTALO_N:
                W.setdefault(i, {})[n] = x
idx = np.array(sorted(i for i, d in W.items() if sum(d.values()) > .85))
luut = ["wrist.L"] + [f"metacarpal{i}.L" for i in range(1, 5)] + [f"finger{s}-{o}.L" for s in range(1, 6) for o in range(1, 4)]
Wm = np.array([[W[i].get(n, 0) for n in luut] for i in idx])
Wm /= Wm.sum(1, keepdims=True)
V = v[idx]


def iho(kul):
    """Ihon pisteet, kun sormien kiertovektorit ovat kul {luu: rv}. Käsi muuten lepoasennossa."""
    Rm, Pm = {}, {}
    for n in luut:
        q = L[n]["vanh"]
        if n == "wrist.L" or q not in Rm:
            Rm[n], Pm[n] = np.eye(3), J(n)
        else:
            Rm[n] = Rm[q]
            Pm[n] = Pm[q] + Rm[q] @ (J(n) - J(q))
        if n in kul:
            Rm[n] = Rm[n] @ Rot.from_rotvec(kul[n]).as_matrix()
    out = np.zeros_like(V)
    for j, n in enumerate(luut):
        out += Wm[:, j:j + 1] * ((V - J(n)) @ Rm[n].T + Pm[n])
    return out


sivu = J("finger2-1.L") - J("finger5-1.L")
sivu /= np.linalg.norm(sivu)
eteen = J("finger3-1.L") - J("wrist.L")
eteen -= sivu * (eteen @ sivu)
eteen /= np.linalg.norm(eteen)
kammen = np.cross(eteen, sivu)
sormet_alas = (J("finger3-3.L") - J("finger3-1.L"))
kammen *= np.sign(sormet_alas @ kammen)
ryhma = np.array(luut)[Wm.argmax(1)]


def etaisyys(P, c, a):
    d = P - c
    return np.linalg.norm(d - np.outer(d @ a, a), axis=1) - SADE


def tangon_paikka(x):
    """Kahvan akseli kämmenen poikki: x = (eteen, kämmenen puolelle, vinous rad)."""
    c = J("finger3-1.L") + eteen * x[0] + kammen * x[1]
    a = Rot.from_rotvec(kammen * x[2]).apply(sivu)
    return c, a


# 1. kämmen kahvaa vasten: siirretään kahvaa kämmentä kohti, kunnes iho koskettaa
XE, VINO = float(sys.argv[1]) if len(sys.argv) > 1 else -.012, float(sys.argv[2]) if len(sys.argv) > 2 else .12


def kammen_rako(y, xe=XE, vino=VINO):
    c, a = tangon_paikka((xe, y, vino))
    P = V[np.isin(ryhma, luut[:5])]
    return np.percentile(etaisyys(P, c, a), 1.0)


ys = np.linspace(.0, .06, 121)
y0 = next(y for y in ys if kammen_rako(y) > -.0012)
c, a = tangon_paikka((XE, y0, VINO))
print("kahva kämmenestä %.1f mm nivellinjasta" % (y0 * 1000))

# 2. jokainen sormi: kolme taivutuskulmaa ja pieni sivukulma niin, että iho koskettaa mutta ei uppoa
kul, edel = {}, None
for s in (3, 2, 4, 5):
    nn = [f"finger{s}-{o}.L" for o in (1, 2, 3)]
    M = [np.isin(ryhma, [n]) for n in nn]

    def pisteet(x):
        ku = {nn[o]: -sivu * x[o] + (kammen * x[3] if o == 0 else 0) for o in range(3)}
        return iho(ku), ku

    def hinta(x):
        P, _ = pisteet(x)
        h = 0
        for o in range(3):
            d = etaisyys(P[M[o]], c, a) * 1000
            h += (1.0 if o else .15) * np.percentile(d, 4) ** 2 + 6 * np.mean(np.minimum(d + .4, 0) ** 2)
        raja = 400 * sum(max(0, lo - y) ** 2 + max(0, y - hi) ** 2 for y, lo, hi in zip(x[:3], (-.6, .1, .05), (1.35, 1.6, 1.1)))
        samat = 0 if edel is None else 40 * np.sum((x[:3] - edel[:3]) ** 2)              # vierekkäiset sormet taipuvat samaan tapaan
        return h + 60 * x[3] ** 2 + raja + samat
    b = min((minimize(hinta, x0, method="Nelder-Mead", options=dict(maxiter=600, xatol=1e-3, fatol=1e-3)) for x0 in (([.2, .9, .5, 0], [-.2, 1.2, .6, 0], [.5, .8, .4, 0]) if edel is None else (edel, edel + [-.2, .2, 0, 0], edel + [.2, -.2, 0, 0]))), key=lambda r: r.fun)
    P, ku = pisteet(b.x)
    edel = b.x.copy()
    kul.update(ku)
    d = [etaisyys(P[m], c, a) * 1000 for m in M]
    print(f"sormi {s}: kulmat {np.round(np.degrees(b.x)).astype(int).tolist()} iho lähimmillään mm {[round(float(q.min()), 1) for q in d]}")

# 3. peukalo kahvan alle vastakkaiselta puolelta
nn = [f"finger1-{o}.L" for o in (1, 2, 3)]
M = [ryhma == n for n in nn]


def peuk(x):
    return {nn[o]: x[3 * o:3 * o + 3] for o in range(3)}


PS = iho(kul)
muut = PS[np.isin(ryhma, ["finger2-2.L", "finger2-3.L", "finger2-1.L"])]


def hp(x):
    P = iho(peuk(x))
    h = 0
    for o in (1, 2):
        d = etaisyys(P[M[o]], c, a) * 1000
        h += np.percentile(d, 4) ** 2 * .6 + 6 * np.mean(np.minimum(d + .4, 0) ** 2)
    q = P[M[2]]
    # kärki kahvan toiselle puolelle (eteen- ja alaspäin), etusormen viereen mutta ei sen läpi
    ke = q.mean(0) - c
    h += 9e3 * max(0, .013 - ke @ eteen) ** 2 * 10
    e = np.linalg.norm(q[::6, None] - muut[None, ::4], axis=2).min() * 1000
    h += 3 * max(0, 3.0 - e) ** 2
    return h + 2.2 * np.sum(x[:3] ** 2) + 1.5 * np.sum(x[3:] ** 2) + 6 * np.sum(np.cross(x[3:6], x[6:9]) ** 2)


b = min((minimize(hp, np.random.default_rng(i).normal(0, .35, 9), method="Powell", options=dict(maxiter=12, ftol=1e-3)) for i in range(3)), key=lambda r: r.fun)
kul.update(peuk(b.x))
P = iho(kul)
d = etaisyys(P, c, a) * 1000
al = (P - c) @ a
pit = np.abs(al) < .075
print("peukalo kulmat", [round(float(np.degrees(np.linalg.norm(b.x[3 * o:3 * o + 3])))) for o in range(3)], "lähin mm", [round(float((etaisyys(P[m], c, a) * 1000).min()), 1) for m in M])
print("koko käsi: syvin uppoama %.1f mm, uponneita kärkiä %d / %d, kosketuksessa (|d| < 1,5 mm) %d" % (min(0, d[pit].min()), (d[pit] < -1.0).sum(), pit.sum(), (np.abs(d[pit]) < 1.5).sum()))
if len(sys.argv) <= 1:
    np.savez(K.KEHO / "ote.npz", keski=c, akseli=a, ranne=J("wrist.L"), eteen=eteen, kammen=kammen, nimet=np.array(list(kul)), rv=np.array([np.asarray(q, float) for q in kul.values()]), sade=SADE, iho=P.astype(np.float32))
