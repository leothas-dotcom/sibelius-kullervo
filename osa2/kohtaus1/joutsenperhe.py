"""Kohtauksen 1 joutsenperhe: emo, harmaa poikanen ja isä uivat musiikin kellossa. Kaikki lasketaan absoluuttisesta ajasta, joten mikä tahansa otos 0-54 s antaa saman liikkeen.

    import joutsenperhe as JP
    j1, poikanen, j2 = JP.perhe(o, KR)            # Joutsen-oliot; .osat[0] luuranko, .osat[1:] verkot, pass_index 12, 14, 12
    x, y = JP.viides()                            # viidennen hypyn kohta vedessä 42,9 s

Liike syntyy vauhdista ja suunnasta, ei pisteistä: rungon suunta on aina kulkusuunta ja massa näkyy tasaisena kiihtymisenä.
Kolme jaksoa, joiden välissä on leikkaus (26,3 ja 38,2). Tuleminen ja lähtö tapahtuvat hongan rungon takana: lintu on kuvassa vasta, kun se on kokonaan piilossa rungon takana ollut."""
import math

import numpy as np

import paikat1 as P1

LEIKKAUKSET, OSUMA, KOKO, NIMET = (26.3, 38.2), 42.9, (1.25, .80, 1.25), ("Emo", "Poikanen", "Isa")
DT, PASS = 1 / 96, (12, 14, 12)
RUNKO_PX = (30, 111)                                                                    # hongan runko KAMERA_A:n kuvassa vesirajan korkeudella (960 px leveä)
P_ = math.pi / 2

# jakso -> lintu -> (kiinnityshetki, x, y, vauhti [(t, m/s)], suunta [(t, rad)]); suunta 0 = +y, pi/2 = -x, -pi/2 = +x
_V1 = [(0, .85), (13.6, .85), (15.6, .56), (17.2, .52), (18.8, .34), (20.4, .34), (21.6, .55), (23.0, .84), (25.0, .82), (26.3, .62), (27, .55)]
_S1 = [(0, -P_), (11, -P_), (13.5, -1.92), (20.35, -1.92)]


def _k(V, k, d=0.0):
    return [(t + d, v * k) for t, v in V]


LIIKE = (
    ((8.5, -10.45, 16.6, _k(_V1, 1.05), _S1[:2] + [(13.5, -1.86), (20.35, -1.86)] + [(21.9, -2.82), (27, -2.78)]),
     (8.5, -11.20, 15.5, _k(_V1, 1.00, .12), _S1 + [(22.2, -2.70), (27, -2.66)]),
     (8.5, -12.05, 17.7, _k(_V1[:-4], .97, .1) + [(22.8, .90), (25.2, .88), (26.3, .66), (27, .6)], _S1[:2] + [(13.0, -2.02), (20.35, -2.02)] + [(22.1, -2.62), (27, -2.60)])),
    ((26.3, 1.65, 7.70, [(26, .47), (32, .49), (39, .48)], [(26, P_ + .03), (30, P_ - .06), (34, P_ + .05), (39, P_ - .05)]),
     (26.3, 3.20, 7.95, [(26, .48), (33, .47), (39, .49)], [(26, P_ - .05), (29, P_ + .06), (33, P_ - .06), (39, P_ + .06)]),
     (26.3, 4.80, 7.68, [(26, .49), (31, .47), (39, .48)], [(26, P_ - .03), (31, P_ + .05), (36, P_ - .04), (39, P_)])),
    ((38.2, -2.35, 10.35, [(38, .78), (42.95, .78), (43.6, .74), (44.6, .80), (46, .84), (55, .86)], [(38, 1.03), (43.0, 1.03), (44.0, .40), (45.0, .42), (46.6, P_), (55, P_)]),
     (38.2, -1.05, 9.60, [(38, .78), (42.93, .78), (43.3, 1.25), (43.6, 1.05), (44.2, .46), (45.0, .52), (46.4, .84), (55, .88)], [(38, 1.03), (42.95, 1.03), (43.45, .55), (44.2, .75), (45.8, P_), (55, P_)]),
     (38.2, .25, 8.85, [(38, .78), (43.0, .78), (43.6, .62), (44.6, .86), (55, .88)], [(38, 1.03), (43.2, 1.03), (44.4, 1.15), (46.0, P_), (55, P_)])))

KIVI, POJU = (2.6, 12.0), P1.POIKA
# katse: lintu -> [(alku, loppu, kohde, määrä)]; kohde piste, "viides", "poikanen"
KATSE = ([(14.9, 16.7, KIVI, .8), (17.9, 19.6, KIVI, .9), (20.2, 26.2, POJU, 1), (27.6, 30.6, POJU, .75), (33.5, 35.5, POJU, .5), (39.4, 40.6, POJU, .5), (43.05, 44.4, "viides", 1), (44.6, 46.4, "poikanen", .9)],
         [(15.0, 17.0, KIVI, 1), (17.8, 19.8, KIVI, 1), (20.4, 26.2, POJU, 1), (28.8, 33.6, POJU, .95), (39.8, 41.6, POJU, .7), (42.95, 43.9, "viides", 1), (44.5, 45.8, POJU, .5)],
         [(15.2, 16.5, KIVI, .7), (18.0, 19.9, KIVI, .8), (20.3, 26.2, POJU, 1), (30.5, 34.4, POJU, .8), (41.0, 42.4, POJU, .5), (43.0, 44.2, "viides", 1), (44.4, 46.6, POJU, .9)])
# kaulan venytys metreinä levosta (ennen kokoa): valpas ylös, rauhassa hieman koossa
KAULA = ([(0, -.05), (14.7, -.05), (15.2, .02), (17.0, -.02), (18.0, .03), (20.4, .01), (26, -.02), (27, -.05), (42.9, -.05), (43.25, .055), (45.2, .045), (47, -.02), (55, -.04)],
         [(0, -.19), (14.8, -.19), (15.3, -.13), (20.4, -.14), (26, -.16), (42.9, -.19), (43.15, -.08), (44.4, -.10), (46, -.18), (55, -.19)],
         [(0, -.05), (14.9, -.05), (15.5, .01), (17.2, -.03), (18.2, .02), (20.5, .0), (26, -.03), (27, -.05), (42.95, -.05), (43.35, .06), (45.6, .05), (47.4, -.02), (55, -.04)])


def _sileaksi(x, s):
    n = int(3 * s / DT) + 1
    k = np.exp(-.5 * (np.arange(-n, n + 1) * DT / s) ** 2)
    return np.convolve(np.pad(x, n, mode="edge"), k / k.sum(), "valid")


def _arvo(T, avaimet, s):
    a = np.array(avaimet, float)
    return _sileaksi(np.interp(T, a[:, 0], a[:, 1]), s)


def _laske():
    """Radat valmiiksi: _S[jakso] = (ajat, [lintu: x, y, suunta, vauhti, pään kierto, nyökkäys, kaula])."""
    ulos, rajat = [], (0.0, *LEIKKAUKSET, 54.5)
    for j, L in enumerate(LIIKE):
        T = np.arange(rajat[j] - .5, rajat[j + 1] + .5, DT)
        R = []
        for i, (tk, x0, y0, V, S) in enumerate(L):
            nopea = _arvo(T, V, .10 if i == 1 and j == 2 else .22)
            suunta = _arvo(T, S, .14 if i == 1 and j == 2 else .28) + .030 * np.sin(T * (.83 + .09 * i) + 2.1 * i + j)
            x, y = np.cumsum(-np.sin(suunta) * nopea) * DT, np.cumsum(np.cos(suunta) * nopea) * DT
            R.append(np.stack([x + x0 - np.interp(tk, T, x), y + y0 - np.interp(tk, T, y), suunta, nopea]))
        ulos.append((T, R))
    v = _viides(ulos)
    for j, (T, R) in enumerate(ulos):
        poika = R[1][:2]
        for i, r in enumerate(R):
            k, paino = np.zeros(len(T)), np.zeros(len(T))
            for a, b, kohde, w in KATSE[i]:
                p = {"viides": v[:, None], "poikanen": poika}[kohde] if isinstance(kohde, str) else np.array(kohde)[:, None]
                e = p - r[:2]
                kulma = (np.arctan2(-e[0], e[1]) - r[2] + math.pi) % (2 * math.pi) - math.pi
                m = (T >= a) & (T < b)
                k[m], paino[m] = np.clip(kulma, -1.25, 1.25)[m] * w, 1
            lepo = .20 * np.sin(T * .61 + 1.9 * i) * np.sin(T * .27 + i)                     # rauhassa pää elää vähän
            r_ = _sileaksi(np.where(paino > 0, k, lepo), .09 if i == 1 and j == 2 else .16)
            kaula = _arvo(T, KAULA[i], .08)
            R[i] = np.vstack([r, r_, .03 * np.sin(T * .8 + i) - 1.1 * np.clip(kaula + (.14 if i == 1 else .0), 0, .06), kaula])
    return ulos


def _viides(S):
    """0,5 m poikasen vasemmalla kyljellä eli rannan puolella: kivi tulee sieltä ja poikanen väistää oikealle."""
    T, R = S[2]
    x, y, s = (np.interp(OSUMA, T, R[1][k]) for k in range(3))
    return np.array([x - .5 * math.cos(s), y - .5 * math.sin(s)])


_S = _laske()


def viides():
    """Kiven viidennen hypyn paikka (x, y) vedenpinnassa hetkellä 42,9 s."""
    return tuple(float(q) for q in _viides(_S))


def _jakso(t, t0=None, t1=None):
    """Leikkauksen kohdalla ratkaisee otos: sen viimeinen ruutu kuuluu vielä edelliseen jaksoon."""
    j = 0
    for c in LEIKKAUKSET:
        j += t >= c - 1e-6 if t0 is None or t0 < c - .06 < c + .06 < t1 else t0 >= c - .06
    return j


def tila(i, t, t0=None, t1=None):
    """Linnun i (0 emo, 1 poikanen, 2 isä) tila hetkellä t: x, y, suunta, vauhti, pään kierto, nyökkäys, kaula."""
    T, R = _S[_jakso(t, t0, t1)]
    return [float(np.interp(t, T, q)) for q in R[i]]


def kuvassa_px(x, y, z=0.0):
    """Piste KAMERA_A:n kuvassa 960x640."""
    (p, k, f), v = P1.KAMERA_A, np.array([x, y, z], float)
    e = np.array(k) - p; e /= np.linalg.norm(e)
    o = np.cross(e, [0, 0, 1]); o /= np.linalg.norm(o); d = v - p; s = d @ e
    return 480 + d @ o / s * f / 36 * 960, 320 - d @ np.cross(o, e) / s * f / 36 * 960, s


def _paat(i, t):
    """Linnun vasen ja oikea reuna kuvassa."""
    x, y, s = tila(i, t)[:3]
    u = [kuvassa_px(x - math.sin(s) * d * KOKO[i], y + math.cos(s) * d * KOKO[i])[0] for d in (-.62, .50)]
    return min(u), max(u)


def nakyy(i):
    """(ensimmäinen, viimeinen) hetki, jolloin lintu piirretään: molemmilla se on kokonaan hongan rungon takana."""
    takana = lambda t: _paat(i, t)[0] > RUNKO_PX[0] and _paat(i, t)[1] < RUNKO_PX[1]
    A, B = np.arange(5, 14, DT), np.arange(46, 53, DT)
    a, b = [t for t in A if takana(t)], [t for t in B if takana(t)]
    return (a[-1] if a else 8.4), (b[0] if b else 49.6)


def m_harmaa():
    """Poikasen untuva: tuhkanharmaa, vatsa vaaleampi; nokka himmeä vaaleanpunertavan harmaa, kärki tumma."""
    from joutsen import PAA
    from solmut import uusi
    m, s, ul = uusi("Joutsenpoikanen")
    x = s.n("ShaderNodeSeparateXYZ", {0: s.attr("lepo")})
    Y, Z = s.m("SUBTRACT", x.outputs[1], PAA[1]), s.m("SUBTRACT", x.outputs[2], PAA[2])
    nokka = s.m("MULTIPLY", s.ala(Y, .058, .064), s.m("GREATER_THAN", Z, -.06))
    untuva = s.vari(s.kohina(s.attr("lepo"), 16, 4), (.250, .240, .232), (.345, .330, .312))
    untuva = s.vari(s.ala(x.outputs[2], .02, .20), (.43, .41, .385), untuva)                     # kyljen alaosa vaaleampi
    vari = s.vari(nokka, untuva, s.vari(s.ala(Y, .122, .140), (.42, .285, .275), (.030, .026, .028)))
    s.kiinni(ul.inputs[0], s.n("ShaderNodeBsdfPrincipled", {"Base Color": vari, "Roughness": s.ala(nokka, 0, 1, .92, .5), "Specular IOR Level": .2}))
    return m


def _kayra(kohde, polku, i, ruudut, X, suora=True):
    q = kohde.animation_data.action.fcurves.new(polku, index=i)
    q.keyframe_points.add(len(X))
    q.keyframe_points.foreach_set("co", np.stack([ruudut, X], 1).ravel())
    q.keyframe_points.foreach_set("interpolation", np.full(len(X), 1 if suora else 0))
    q.update()


def perhe(o, KR=None):
    """Kolme Joutsen-oliota järjestyksessä emo, poikanen, isä. KR (kesäranta) otetaan vastaan yhtenäisyyden vuoksi; vedenpinta on z = 0."""
    import bpy
    import joutsen as JO
    ulos = []
    for i, nimi in enumerate(NIMET):
        X = np.array([tila(i, t, o.t0, o.t1) for t in o.t])
        hae = {float(t): x for t, x in zip(o.t, X)}
        j = JO.Joutsen(o, lambda t: hae[float(t)][:3], nimi, KOKO[i], 11 + i, lambda t: hae[float(t)][4:6])
        luu = j.osat[0]
        for n, w in (("Kaula2", .2), ("Kaula3", .27), ("Kaula4", .30), ("Paa", .23)):          # kaula venyy nikamien väleistä
            _kayra(luu, f'pose.bones["{n}"].location', 1, o.ruudut, X[:, 6] * w)
        if i == 1:
            luu.pose.bones["Paa"].scale = (1.18,) * 3                                          # poikasella iso pää ja lyhyt kaula
            m = bpy.data.materials.get("Joutsenpoikanen") or m_harmaa()
            for ob in j.osat[1:3]:
                ob.data.materials[0] = m
        a, b = nakyy(i)
        piilo = ((o.t < a) | (o.t > b)).astype(float)
        for ob in j.osat[1:]:
            ob.pass_index = PASS[i]
            ob.animation_data_create()
            A = ob.animation_data.action = bpy.data.actions.new(f"{ob.name}_piilo")
            _kayra(ob, "hide_render", 0, o.ruudut, piilo, False)
            if len(A.slots):
                ob.animation_data.action_slot = A.slots[0]
        ulos.append(j)
    return ulos
