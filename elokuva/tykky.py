"""Tykkykuuset: lumen peittämä kuusi kasataan oksille painuneista lumipaakuista ja sulatetaan yhdeksi pinnaksi. Lumen alla on tuuhea, kapea kuusi, joka jää näkyviin, kun lumi putoaa.
Ajo kerran: ./elokuva/aja.sh tykky.py build/elokuva/puut 300 [tykky2.npz]      (tiedostonimi, oletus tykky.npz; metsa.py lukee sen muuttujasta TYKKY)"""
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
MALLEJA, KORKEUS = 6, 9.0


def oksat(r, lev):
    """Kuusen oksakiehkurat maasta latvaan: [(z, suunta, pituus, painuma)]."""
    out, z = [], .18
    while z < KORKEUS - .30:
        u = z / KORKEUS
        L = lev * (1 - u) ** .80 * r.uniform(.84, 1.10) + .12
        n = max(5, int(round(5 + 7 * (1 - u))))
        a0 = r.uniform(0, 6.28)
        for k in range(n):
            out.append((z + r.normal(0, .04), a0 + 2 * math.pi * k / n + r.normal(0, .14), L * r.uniform(.70, 1.12), r.uniform(.42, .72) * (1 - .30 * u)))
        z += (.24 + .10 * (1 - u)) * r.uniform(.88, 1.12)
    return out


def oksan_piste(z, a, l, pai, q, keski):
    d = l * q
    c = keski(z)
    return np.array([c[0] + math.cos(a) * d, c[1] + math.sin(a) * d, z + .10 * d - pai * d * (.25 + q * .75)])


def kaari(p, d, l, q, painu, nousu):
    """Oksan tai varvun pisteet: p + matka suuntaan d, painuu alas ja kääntyy kärjestä ylös. Palauttaa pisteet (n, m, 3), kun q on (n, m)."""
    x = p[:, None] + d[:, None] * (l[:, None] * q)[..., None]
    x[..., 2] += l[:, None] * (nousu[:, None] * q ** 3 - painu[:, None] * q)
    return x


def tupsut(r, x, t, pit, w):
    """Havutupsut: viuhkakolmio, jonka kanta on varvun suuntainen ja kärki viistosti ulospäin, vuoroin varvun eri puolilla."""
    n = len(x)
    s = np.cross(t, [0, 0, 1.0])
    s /= np.linalg.norm(s, axis=1)[:, None] + 1e-9
    y = np.cross(s, t)
    k = np.arange(n) * 2.4 + r.normal(0, .35, n)                                            # kultainen kulma: harja on täysi joka suunnasta
    d = t * r.uniform(.9, 1.7, (n, 1)) + s * np.cos(k)[:, None] + y * (np.sin(k) * .7)[:, None]
    d /= np.linalg.norm(d, axis=1)[:, None]
    pit = pit * r.uniform(.7, 1.25, n)
    return np.stack([x - t * w, x + t * w, x + d * pit[:, None]], 1)


def havut(siemen, ok, keski):
    """Lumeton kuusi: runko, tyvestä kärkeen havujen peittämät oksat ja niistä roikkuvat varvut. Palauttaa kolmiot ja aineen arvon K: 1 puuta, 0 havua, alle 0 lunta."""
    r = np.random.default_rng(500 + siemen)
    H, K = [], []

    def lisaa(h, k):
        H.append(h); K.append(np.broadcast_to(np.asarray(k, float), len(h)))
    # runko: kahdeksankulmainen kartio
    zz, ku = np.linspace(-.10, KORKEUS - .30, 12), np.arange(8) * math.pi / 4
    R = np.array([[[*(keski(max(z, 0)) + (.012 + .115 * (1 - max(z, 0) / KORKEUS)) * np.array([math.cos(a), math.sin(a)])), z] for a in ku] for z in zz])
    a, b, c, d = R[:-1], np.roll(R, -1, 1)[:-1], np.roll(R, -1, 1)[1:], R[1:]
    lisaa(np.concatenate([np.stack(q, 2).reshape(-1, 3, 3) for q in ((a, b, c), (a, c, d))]), 1.0)
    # oksat: lumen kantajat ja niiden välissä lyhyempiä; kapeampi kuin lumipuu
    O = np.array(ok)
    V = O[r.random(len(O)) < .75] + [.15, .30, 0, 0]
    V[:, 2] *= r.uniform(.55, .95, len(V))
    O = np.concatenate([O, V[V[:, 0] < KORKEUS - .30]])
    z, su = O[:, 0], O[:, 1]
    n, l = len(O), O[:, 2] * .94 + .16 * np.clip(z / KORKEUS * 2 - .6, 0, 1) * np.clip((KORKEUS - z) / 1.2, .2, 1)      # latvapuoli täyteläisempi, kärki terävä
    p = np.column_stack([np.array([keski(q) for q in z]), z])
    d = np.column_stack([np.cos(su), np.sin(su), np.zeros(n)])
    painu, nousu = (O[:, 3] + .14) * r.uniform(.85, 1.15, n), r.uniform(.22, .36, n)
    lumi = r.random(n) < .60                                                                 # osalle oksista jää ohut lumi
    q = np.linspace(0, 1, 7)[None].repeat(n, 0)
    x = kaari(p, d, l, q, painu, nousu)
    si = np.column_stack([-d[:, 1], d[:, 0], np.zeros(n)])
    for e in (si, np.array([[0, 0, 1.0]]).repeat(n, 0)):
        w = (.012 * (1 - q[..., None] * .8)) * e[:, None]
        lisaa(np.stack([x[:, :-1] - w[:, :-1], x[:, :-1] + w[:, :-1], x[:, 1:]], 2).reshape(-1, 3, 3), 1.0)
    # varvut: parittain oksan sivuilla, tyvellä pisimmät, roikkuvat
    m = np.maximum(5, (l / .062).astype(int))
    i = np.repeat(np.arange(n), 2 * m)
    j = np.concatenate([np.arange(2 * k) for k in m])
    qv = np.clip((j // 2 + r.uniform(.1, .9, len(i))) / m[i], .04, 1.0)
    pv = kaari(p[i], d[i], l[i], qv[:, None], painu[i], nousu[i])[:, 0]
    sg = np.where(j % 2, 1.0, -1.0) * r.uniform(.45, 1.0, len(i))
    dv = d[i] * r.uniform(.45, .95, (len(i), 1)) + si[i] * sg[:, None]
    dv[:, 2] = r.uniform(-.55, -.05, len(i))
    dv /= np.linalg.norm(dv, axis=1)[:, None]
    lv = (.10 + .30 * l[i] * (1.12 - qv)) * r.uniform(.65, 1.2, len(i))
    # tupsut varpuihin ja oksan varteen
    for pp, dd, ll, pn, no, lm, vali in ((pv, dv, lv, r.uniform(.25, .75, len(i)), r.uniform(.0, .2, len(i)), lumi[i], .0155), (p, d, l, painu, nousu, lumi, .015)):
        k = np.maximum(4, (ll / vali).astype(int))
        e = np.repeat(np.arange(len(ll)), k)
        o = (np.concatenate([np.arange(a) for a in k]) + r.uniform(0, 1, len(e))) / k[e]
        x = kaari(pp[e], dd[e], ll[e], o[:, None], pn[e], no[e])[:, 0]
        t = dd[e].copy()
        t[:, 2] += 3 * no[e] * o ** 2 - pn[e]
        t /= np.linalg.norm(t, axis=1)[:, None]
        h = tupsut(r, x, t, .066 - .020 * o, .0092)
        ylos = h[:, 2, 2] - h[:, 0, 2] > -.006                                               # lumi jää vain tupsuihin, jotka osoittavat ylös
        lisaa(h, np.where(lm[e] & ylos & (r.random(len(e)) < .80), -r.uniform(.4, 1.0, len(e)), 0.0))
    # latva: pystyssä oleva kasvain
    zz = np.linspace(KORKEUS - .70, KORKEUS - .02, 90)
    lisaa(tupsut(r, np.column_stack([np.array([keski(q) for q in zz]), zz]), np.array([[0, 0, 1.0]]).repeat(90, 0), np.full(90, .075), .0110), 0.0)
    H, K = np.concatenate(H), np.concatenate(K)
    nakyy = H[..., 2].max(1) > -.25                                                          # hangen alle jäävät pois
    return H[nakyy].astype(np.float32), np.repeat(K[nakyy], 3).astype(np.float32)


def malli(siemen):
    """Yksi kuusi: lumipaakut (keski, säteet, suunta) ja havut (kolmiot). Metreinä, puu 9 m."""
    r = np.random.default_rng(100 + siemen)
    lev, taipuu, ta = r.uniform(1.30, 1.75), r.uniform(.1, .7), r.uniform(0, 6.28)
    keski = lambda z: np.array([math.cos(ta), math.sin(ta)]) * taipuu * (z / KORKEUS) ** 4
    P, S, A = [], [], []
    ok = oksat(r, lev)
    for z, a, l, pai in ok:
        u = z / KORKEUS
        si = np.array([-math.sin(a), math.cos(a), 0])
        if r.random() < .10:                                                                # joka kymmenes oksa on jo pudottanut lumensa
            continue
        m = max(4, int(l / .115))
        for j in range(m):
            q = (j + .5) / m * .97
            p = oksan_piste(z, a, l, pai, q, keski)
            w = (.095 + .100 * (1 - u)) * (1.20 - .62 * q) * r.uniform(.78, 1.20)
            P.append(p + si * r.normal(0, .030 + .10 * q * l * .5) + [0, 0, .050 + .25 * w]); S.append([w * r.uniform(1.1, 1.5), w * r.uniform(.9, 1.3), w * r.uniform(.50, .74)]); A.append(a + r.normal(0, .25))
    tyynyja = len(P)                                                                        # vain oksien tyynyt putoavat paakkuina
    for q in np.linspace(.02, .97, 90):                                                     # sisus: lumi on pakkautunut runkoa vasten, joten puun läpi ei näe
        z = q * KORKEUS
        L = lev * (1 - q) ** .80 + .10
        for a in r.uniform(0, 6.28) + np.arange(6) * 1.047:
            c = keski(z)
            d = L * .36
            P.append([c[0] + math.cos(a) * d, c[1] + math.sin(a) * d, z - .12 * L]); S.append([L * .30 + .03, L * .30 + .03, .17]); A.append(a)
    for q in np.linspace(0, 1, 12):                                                         # latva: kapea, vähän kumartunut lumikynttilä
        zz = KORKEUS - .95 + .95 * q
        c = keski(zz)
        w = .13 * (1 - q) ** .6 + .045
        P.append([c[0], c[1], zz]); S.append([w, w, w * 1.4]); A.append(0.0)
    for k in range(14):                                                                     # juurella kinos
        a = 2 * math.pi * k / 14
        d = lev * r.uniform(.55, .95)
        P.append([d * math.cos(a), d * math.sin(a), -.05]); S.append([.62, .50, .24]); A.append(a)
    return (np.array(P), np.array(S), np.array(A)), *havut(siemen, ok, keski), tyynyja


def sulata(P, S, A, vokseli=.040):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
    b = bpy.context.object
    V0 = np.array([v.co for v in b.data.vertices])
    F0 = np.array([list(p.vertices) for p in b.data.polygons])
    c, s = np.cos(A), np.sin(A)
    V = V0[None] * S[:, None]
    V = np.stack([V[..., 0] * c[:, None] - V[..., 1] * s[:, None], V[..., 0] * s[:, None] + V[..., 1] * c[:, None], V[..., 2]], -1) + P[:, None]
    F = F0[None] + (np.arange(len(P)) * len(V0))[:, None, None]
    me = bpy.data.meshes.new("k")
    me.from_pydata(V.reshape(-1, 3).tolist(), [], F.reshape(-1, 3).tolist())
    ob = bpy.data.objects.new("k", me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    m = ob.modifiers.new("r", "REMESH"); m.mode, m.voxel_size, m.use_smooth_shade = "VOXEL", vokseli, True
    m = ob.modifiers.new("s", "SMOOTH"); m.factor, m.iterations = .5, 3
    for koko, voima, d in ((.40, .05, 2), (.14, .050, 2), (.055, .024, 1)):
        t = bpy.data.textures.new("t", "CLOUDS"); t.noise_scale, t.noise_depth = koko, d
        m = ob.modifiers.new("d", "DISPLACE"); m.texture, m.strength, m.mid_level, m.texture_coords = t, voima, .5, "LOCAL"
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    V = np.empty(len(e.vertices) * 3, np.float32); e.vertices.foreach_get("co", V)
    e.calc_loop_triangles()
    T = np.empty(len(e.loop_triangles) * 3, np.int32); e.loop_triangles.foreach_get("vertices", T)
    return V.reshape(-1, 3), T.reshape(-1, 3)


if __name__ == "__main__":
    arg = sys.argv[sys.argv.index("--") + 1:]
    ulos, nimi = Path(arg[0]), arg[1] if len(arg) > 1 else "tykky.npz"
    loki = open(ulos / "loki.txt", "w", buffering=1)
    try:
        d = {}
        for k in range(MALLEJA):
            t = time.time()
            (P, S, A), H, K, m = malli(k)
            V, F = sulata(P, S, A)
            d.update({f"V{k}": V, f"F{k}": F, f"H{k}": H, f"K{k}": K})
            d.update({f"P{k}": P[:m].astype(np.float32), f"S{k}": S[:m].astype(np.float32), f"A{k}": A[:m].astype(np.float32)})
            print(k, "paakkuja", len(P), "pisteitä", len(V), "lumen kolmioita", len(F), "havujen kolmioita", len(H), "%.1f s" % (time.time() - t), file=loki)
        np.savez(ulos / nimi, **d)
        print("VALMIS", file=loki)
    except Exception as e:
        import traceback
        print("VIRHE", traceback.format_exc(), file=loki)
