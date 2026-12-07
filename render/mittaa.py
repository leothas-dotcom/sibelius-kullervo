"""Kuvan mittarit (Kekäle): valoisuus, välke ja kekäleen sävelseuranta.

  python -I render/mittaa.py valoisuus <png ...>            keskikirkkaus (sRGB-luma %), kirkkain lämmin piste
  python -I render/mittaa.py valke <video.mp4> [--data build/mono1 --alku S]
        ruutujen välinen keskimääräinen |dL| (8-bit), huiput ja osuvatko ne vahvoihin aksentteihin (+-1 ruutu)
  python -I render/mittaa.py kekale <video.mp4> <tila.json>
        säikeen pään mitattu korkeus kuvasta vs laskettu ja vs laulu_f0:n hypyt (tila.json: render/tila.mjs)
  python -I render/mittaa.py saie <video.mp4> <tila.json> [--alku S | --ss S] [--taulu id,id]
        (--alku = klipin ensimmäisen ruudun aika, --ss = kelaa koko videossa kohtaan S)
        kit v3: säikeen pää kuvasta projisoituna reitin normaalille (tila.json: viiva + normaali) vs laulettu nuotti,
        tauluittain: r viiveillä -2..+2 ruutua, kulmakerroin (1 = yhteinen asteikko), r f0:aan, mediaanivirhe
  python -I render/mittaa.py lampo <png|mp4 ...>      lämpimien pikselien % (B26 lämpökatot)
  python -I render/mittaa.py huurre <png ...>          huurteen pinta-ala %, kuvat renderöity --page "visual/index.html?mittari=huurre"
  python -I render/mittaa.py nyki <liike.json ...> [--data build/kiusaukset --raja 2 --kova 8]
        kit4: kaikkien liikkuvien kiihtyvyyspiikit (px/ruutu^2), jotka eivät osu selvään aksenttiin (+-2 ruutua) tai
        ylittävät kovan rajan; tauluittain ja pahimmat jaksot (liike.json: render/tila.mjs --liike 1)
  python -I render/mittaa.py jalat <liike.json ...>    kit4: tukijalan liukuma px/ruutu tauluittain
"""
import json, subprocess, sys
import numpy as np

def lue_video(polku, w=480, h=270):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', polku, '-vf', f'scale={w}:{h}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                       capture_output=True, check=True)
    a = np.frombuffer(p.stdout, np.uint8)
    return a.reshape(-1, h, w, 3)

def luma(rgb):
    rgb = rgb.astype(np.float32)
    return 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]

def lammin_piste(rgb):
    f = rgb.astype(np.float32)
    w = np.clip(f[..., 0] - f[..., 2], 0, None) * (f[..., 0] / 255.0)   # lämmin ja kirkas
    i = np.unravel_index(np.argmax(w), w.shape)
    return i, w[i]

def valoisuus(polut):
    from PIL import Image
    for p in polut:
        a = np.asarray(Image.open(p).convert('RGB'))
        L = luma(a)
        (y, x), wv = lammin_piste(a)
        kirkkain = np.unravel_index(np.argmax(L), L.shape)
        print(f'{p}: keski {L.mean() / 2.55:5.1f} %  p99 {np.percentile(L, 99) / 2.55:5.1f} %  lämmin piste ({x},{y}) R-B {wv:5.1f}'
              f'  kirkkain ({kirkkain[1]},{kirkkain[0]}) {L.max() / 2.55:5.1f} %  RGB {tuple(int(v) for v in a[kirkkain])}')

def valke(polku, data='build/mono1', alku=0.0):
    v = lue_video(polku)
    L = luma(v).mean(axis=(1, 2))
    d = np.abs(np.diff(L))
    ev = json.load(open(f'annotations/tapahtumat_{data.split("/")[-1]}.json', encoding='utf-8'))
    ak = np.array([a['t'] for a in ev['aksentit'] if a['voima'] >= np.percentile([b['voima'] for b in ev['aksentit']], 90)])
    print(f'ruutuja {len(L)}  keskikirkkaus {L.mean() / 2.55:.1f} %  |dL| keski {d.mean():.3f}  p99 {np.percentile(d, 99):.3f}  max {d.max():.3f} (8-bit)')
    huiput = np.argsort(d)[::-1][:8]
    for i in sorted(huiput):
        t = alku + (i + 1) / 30
        lahin = ak[np.argmin(np.abs(ak - t))] if len(ak) else None
        osuu = lahin is not None and abs(lahin - t) <= 1.5 / 30
        print(f'  ruutu {i + 1:5d} t {t:7.2f}  |dL| {d[i]:.3f}  vahva aksentti {lahin:7.2f} {"OSUU" if osuu else "-"}')

def kekale(polku, tila):
    """Säikeen pää kuvasta: kirkkauden^4-painotettu keskipiste 60 px ikkunassa laskettua päätä ympäröiden (rinnan
    kekäleen ympäristö r 45 px peitetty). Vertaa laskettuun päähän (tila.json) ja laulu_f0:n hyppyihin viiveillä."""
    v = lue_video(polku, 1920, 1080)
    T = json.load(open(tila, encoding='utf-8'))
    ym, yl, f0, fr = [], [], [], []
    R = 60
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
    for k, kuva in enumerate(v[:len(T)]):
        s = T[k]
        if s['kekale']['fraasi'] is None or s['kekale']['kuuma'] < 0.5:
            ym.append(np.nan); yl.append(np.nan); f0.append(np.nan); fr.append(-1); continue
        ex, ey = int(round(s['kekale']['x'] * 1920)), int(round((1 - s['kekale']['y']) * 1080))
        x0, y0 = max(0, ex - R), max(0, ey - R)
        f = kuva[y0:ey + R + 1, x0:ex + R + 1].astype(np.float32)
        gy, gx = yy[:f.shape[0], :f.shape[1]] + (y0 - (ey - R)), xx[:f.shape[0], :f.shape[1]] + (x0 - (ex - R))
        w = (np.clip(f[..., 0] - f[..., 2], 0, None) / 255.0) ** 4
        r = s.get('rinta') or {'w': 0}
        if r['w'] > 0.01:
            cx, cy = r['x'] * 1920 - (ex - R) - (x0 - (ex - R)), (1 - r['y']) * 1080 - (ey - R) - (y0 - (ey - R))
            w[(np.arange(f.shape[1])[None, :] - cx) ** 2 + (np.arange(f.shape[0])[:, None] - cy) ** 2 < 45 ** 2] = 0
        if w.sum() < 1e-6:
            ym.append(np.nan); yl.append(np.nan); f0.append(np.nan); fr.append(-1); continue
        py = (w * (np.arange(f.shape[0])[:, None] + y0)).sum() / w.sum()
        ym.append(1 - py / 1080); yl.append(s['kekale']['y']); f0.append(s['f0_raaka'] if s['soi'] > 0.5 else np.nan); fr.append(s['kekale']['fraasi']['i'])
    ym, yl, f0, fr = map(np.array, (ym, yl, f0, fr))
    ok = ~np.isnan(ym)
    print(f'fraasiruutuja (pää kuuma) {ok.sum()} / {len(ym)}')
    e = np.abs(ym - yl)[ok] * 1080
    print(f'mitattu pää vs laskettu pää: mediaani {np.median(e):.1f} px, p95 {np.percentile(e, 95):.1f} px')
    for nimi, y in (('laskettu', yl), ('mitattu', ym)):
        rivi = []
        for viive in (-2, -1, 0, 1, 2):
            dy = y[1:] - y[:-1]; df = f0[1:] - f0[:-1]; sama = fr[1:] == fr[:-1]
            if viive > 0: dy, df, sama = dy[viive:], df[:-viive], sama[viive:]
            elif viive < 0: dy, df, sama = dy[:viive], df[-viive:], sama[:viive]
            m = sama & ~np.isnan(dy) & ~np.isnan(df) & (np.abs(df) > 0.6)
            rivi.append(f'{viive:+d}: {np.corrcoef(dy[m], df[m])[0, 1]:.2f}')
        print(f'  {nimi} dy vs d(laulu_f0) (|df0| > 0,6 st), viive ruutuina  ' + '  '.join(rivi))
    for i in range(0, len(ym), 75):
        if ok[i]:
            print(f'    ruutu {i:4d}: laulu_f0 {f0[i]:5.1f}  laskettu y {yl[i]:.3f}  mitattu y {ym[i]:.3f}')

def virta(polku, w, h, alku=None, loppu=None):
    """Ruudut yksi kerrallaan (ei koko videota muistiin)."""
    cmd = ['ffmpeg', '-v', 'error']
    if alku is not None: cmd += ['-ss', f'{alku:.4f}']
    cmd += ['-i', polku]
    if loppu is not None: cmd += ['-t', f'{loppu - (alku or 0):.4f}']
    cmd += ['-vf', f'scale={w}:{h}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = w * h * 3
    try:
        while True:
            b = p.stdout.read(n)
            if len(b) < n: break
            yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
    finally:
        p.stdout.close(); p.wait()

def saie(polku, tila, alku=0.0, savel=1 / 90, valinta=None, ss=None):
    """Säikeen pää vs laulettu nuotti taulu kerrallaan (kit v3). Pää mitataan kuvasta (kuumin ja kirkkain lämmin piste
    ikkunassa lasketun pään ympärillä, rinnan kekäle peitetty) ja projisoidaan tilan (render/tila.mjs) reitin viivan
    normaalille: s_mitattu = ((pää - viiva) . normaali) / savelAskel puoliaskelina E3:sta. Verrataan nuottiin (nuotti - 52)
    ja soivaan f0:aan. Tulostaa tauluittain r viiveillä -2..2, kulmakertoimen (1 = oikea asteikko) ja mediaanivirheen.
    video = render.mjs:n mp4 (alkaa hetkestä --alku), tila = saman ajan tila.json (kit v3 -kentät viiva/normaali)."""
    T = json.load(open(tila, encoding='utf-8'))
    ruutu0 = int(round((ss if ss is not None else alku) * 30))
    tilat = {int(round(s['t'] * 30)): s for s in T}
    W, Hh = 960, 540
    ASP = 16 / 9
    R = 22
    rivit = []   # (taulu, ruutu, fraasi, s_mit, s_laskettu, nuotti, f0, paino)
    viim = max(tilat) if tilat else -1
    lahde = ((ruutu0 + k, kuva) for k, kuva in enumerate(virta(polku, W, Hh, ss, None))) if polku != '-' else ((i, None) for i in sorted(tilat))      # '-' = vain tila (laskettu pää, ei kuvaa)
    for i, kuva in lahde:
        s = tilat.get(i)
        if s is None:
            if i > viim: break
            continue
        E = s['kekale']
        if E.get('fraasi') is None or E['kuuma'] < 0.5 or E.get('piilo') or E.get('viiva') is None or E.get('nuotti') is None:
            continue
        taulu = max(s['taulut'], key=lambda q: q['w'])['id']
        if valinta and taulu not in valinta: continue
        lx, ly = E['viiva']; nx, ny = E.get('normaaliG') or E['normaali']
        s_las = ((E['x'] - lx) * ASP * nx + (E['y'] - ly) * ny) / savel
        f0 = s['f0_raaka'] if s['soi'] > 0.5 else np.nan
        f0 = (f0 - 52) if f0 == f0 and f0 > 20 else np.nan
        if kuva is None:
            rivit.append((taulu, i, E['fraasi']['i'], s_las, s_las, E['nuotti'] - 52, f0, E.get('paino', 1))); continue
        ex, ey = E['x'] * W, (1 - E['y']) * Hh
        x0, y0 = int(max(0, ex - R)), int(max(0, ey - R))
        x1, y1 = int(min(W, ex + R + 1)), int(min(Hh, ey + R + 1))
        if x1 - x0 < 4 or y1 - y0 < 4: continue
        f = kuva[y0:y1, x0:x1].astype(np.float32)
        Rr, B = f[..., 0], f[..., 2]
        G = f[..., 1]
        w = np.clip((G - 120.0) / 135.0, 0, 1) ** 4 * (Rr > 170) * np.clip((Rr - B - 25) / 60.0, 0, 1)   # kuuma ydin: kirkas, kellertävä, lämmin
        r = s.get('rinta') or {'w': 0}
        if r['w'] > 0.01:
            cx, cy = r['x'] * W - x0, (1 - r['y']) * Hh - y0
            yy, xx = np.mgrid[0:f.shape[0], 0:f.shape[1]]
            w[(xx - cx) ** 2 + (yy - cy) ** 2 < 22 ** 2] = 0
        yy, xx = np.mgrid[0:f.shape[0], 0:f.shape[1]]
        # tuore vana pään takana (edellisten ruutujen sävelet) peitetään: vain pää ja sen etupuoli
        sp = tilat.get(i - 1)
        if sp is not None:
            dx, dy = ex - sp['kekale']['x'] * W, ey - (1 - sp['kekale']['y']) * Hh
            dl = (dx * dx + dy * dy) ** 0.5
            if dl > 0.4:
                w = w * (((xx + x0 + 0.5 - ex) * dx + (yy + y0 + 0.5 - ey) * dy) / dl > -1.5)
        if w.sum() < 1e-4: continue
        mx = (w * (xx + x0 + 0.5)).sum() / w.sum() / W
        my = 1 - (w * (yy + y0 + 0.5)).sum() / w.sum() / Hh
        s_mit = ((mx - lx) * ASP * nx + (my - ly) * ny) / savel
        rivit.append((taulu, i, E['fraasi']['i'], s_mit, s_las, E['nuotti'] - 52, f0, E.get('paino', 1)))
    if not rivit:
        print('ei mitattavia ruutuja'); return
    taulut = list(dict.fromkeys(r[0] for r in rivit))
    print(f'{"taulu":18s} {"ruutuja":>7s}  r(viive -2 -1 0 +1 +2) vs nuotti     kk    r0(f0)  |e| med  laskettu r0')
    for tn in taulut:
        a = [r for r in rivit if r[0] == tn]
        I = np.array([r[1] for r in a]); Fr = np.array([r[2] for r in a])
        sm, sl, nu, f0 = (np.array([r[q] for r in a], float) for q in (3, 4, 5, 6))
        # viiveet: mitattu ruudussa i vs nuotti ruudussa i - v (sama fraasi, peräkkäiset ruudut)
        pos = {int(i): q for q, i in enumerate(I)}
        rr = []
        for v in (-2, -1, 0, 1, 2):
            xs, ys = [], []
            for q, i in enumerate(I):
                j = pos.get(int(i) - v)
                if j is not None and Fr[j] == Fr[q]: xs.append(sm[q]); ys.append(nu[j])
            rr.append(np.corrcoef(xs, ys)[0, 1] if len(xs) > 5 and np.std(ys) > 0 else np.nan)
        ok = ~np.isnan(sm)
        kk = np.polyfit(nu[ok], sm[ok], 1)[0] if np.std(nu[ok]) > 0 else np.nan
        mf = ok & ~np.isnan(f0)
        rf = np.corrcoef(sm[mf], f0[mf])[0, 1] if mf.sum() > 5 and np.std(f0[mf]) > 0 else np.nan
        e = np.median(np.abs(sm - nu)[ok])
        rl = np.corrcoef(sl, nu)[0, 1] if np.std(nu) > 0 else np.nan
        print(f'{tn:18s} {len(a):7d}  ' + ' '.join(f'{x:5.2f}' for x in rr) + f'   {kk:5.2f}  {rf:6.2f}  {e:6.2f} st  {rl:6.3f}')

def lampo(polut):
    """Lämpimien pikselien osuus (kuvakäsikirjoitus v2 D, B26 lämpökatot): sävy hiillos/ihmisvalo-alueella
    (R >= G > B, R - B > 40) ja kirkkaus yli kohinan (R > 60). Tulostaa kuvittain ja keskiarvon. Video: joka 15. ruutu."""
    from PIL import Image
    arvot = []
    for p in polut:
        kuvat = lue_video(p, 960, 540)[::15] if p.endswith('.mp4') else [np.asarray(Image.open(p).convert('RGB'))]
        for a in kuvat:
            f = a.astype(np.int32); R, G, B = f[..., 0], f[..., 1], f[..., 2]
            m = (R > 60) & (R - B > 40) & (R >= G) & (G > B)
            arvot.append(100.0 * m.mean())
        print(f'{p}: lämmin {np.mean(arvot[-len(kuvat):]):.2f} %  (max {np.max(arvot[-len(kuvat):]):.2f} %)')
    print(f'keskiarvo {np.mean(arvot):.2f} %, max {np.max(arvot):.2f} %')

def huurre(polut):
    """Huurteen pinta-ala: kuvat renderöity ?mittari=huurre -tilassa (valkoinen = huurre)."""
    from PIL import Image
    for p in polut:
        a = np.asarray(Image.open(p).convert('L'))
        print(f'{p}: huurre {100.0 * (a > 128).mean():.2f} %')

def _sarjat(dump):
    """liike-dump (render/tila.mjs --liike 1) -> {nimi: (N x 2) px, NaN puuttuva}, ruudut, ajat."""
    R = dump['ruudut'] if isinstance(dump, dict) else dump
    N = len(R)
    nimet = sorted({k for r in R for k in r.get('pisteet', {})})
    S = {n: np.full((N, 2), np.nan) for n in nimet}
    for i, r in enumerate(R):
        for k, p in r.get('pisteet', {}).items():
            S[k][i] = (p[0] * 1920.0, p[1] * 1080.0)
    return S, R, np.array([r['t'] for r in R])

def nyki(polut, data='build/mono1', a_pehmea=2.0, a_kova=8.0, lista=40):
    """Nykiminen: jokaisen rekisteröidyn liikkuvan asian (Paavon nivelet, kamera, säikeen pää, kerrokset, taulun omat)
    kiihtyvyys |d2x| px/ruutu^2 ja nykäys |d3x|; piikit, jotka eivät ole +-2 ruudun päässä selvästä aksentista (selva) ja
    > a_pehmea, sekä kaikki > a_kova. Säikeen pään nuotinvaihdot (sävelsynkroni, tarkoituksellinen porras) ja kahden
    taulun saumassa olevat ruudut erikseen. Tulostaa tauluittain ja pahimmat jaksot."""
    ev = json.load(open(f'annotations/tapahtumat_{data.split("/")[-1]}.json', encoding='utf-8'))
    selvat = np.array(sorted(a['t'] for a in ev['aksentit'] if a.get('selva', a.get('voima', 0) >= 1.0)))
    for polku in polut:
        dump = json.load(open(polku, encoding='utf-8'))
        S, R, T = _sarjat(dump)
        askel = dump.get('askel', 1) if isinstance(dump, dict) else 1
        N = len(R)
        nuotti = [r.get('nuotti') for r in R]
        lahella = np.zeros(N, bool)
        if len(selvat):
            j = np.searchsorted(selvat, T)
            for d in (-1, 0):
                k = np.clip(j + d, 0, len(selvat) - 1)
                lahella |= np.abs(selvat[k] - T) <= 2.05 / 30 * askel
        rivit = []        # (taulu, sarja, i, |a|, |j|, lahella)
        yht = {}
        for n, X in S.items():
            a = np.full(N, np.nan); jj = np.full(N, np.nan)
            ok = ~np.isnan(X[:, 0])
            d2 = X[2:] - 2 * X[1:-1] + X[:-2]
            o2 = ok[2:] & ok[1:-1] & ok[:-2]
            a[1:-1] = np.where(o2, np.hypot(d2[:, 0], d2[:, 1]), np.nan)
            d3 = X[3:] - 3 * X[2:-1] + 3 * X[1:-2] - X[:-3]
            o3 = ok[3:] & ok[2:-1] & ok[1:-2] & ok[:-3]
            jj[1:-2] = np.where(o3, np.hypot(d3[:, 0], d3[:, 1]), np.nan)
            if n == 'saie.paa':          # nuotinvaihto: tarkoituksellinen porras (sävel samassa ruudussa)
                for i in range(1, N - 1):
                    if nuotti[i] != nuotti[i - 1] or nuotti[i + 1] != nuotti[i]: a[i] = np.nan
            a /= askel * askel
            for i in np.where(~np.isnan(a))[0]:
                tn = R[i].get('taulu', '?')
                y = yht.setdefault((tn, n.split('.', 1)[-1] if n.count('.') >= 2 else n), [0, 0, 0, 0.0])
                y[0] += 1; y[3] = max(y[3], a[i])
                pehmea = a[i] > a_pehmea and not lahella[i]
                kova = a[i] > a_kova
                if pehmea: y[1] += 1
                if kova: y[2] += 1
                if pehmea or kova: rivit.append((tn, n, i, a[i], jj[i] if not np.isnan(jj[i]) else 0.0, bool(lahella[i]), R[i].get('saumassa', False)))
        print(f'{polku}: {N} ruutua (askel {askel}), raja {a_pehmea} px/r^2 (ei aksentissa) ja {a_kova} px/r^2 (aina)')
        tau = {}
        for (tn, n), y in yht.items():
            z = tau.setdefault(tn, [0, 0, 0, 0.0, ''])
            z[0] += y[0]; z[1] += y[1]; z[2] += y[2]
            if y[3] > z[3]: z[3] = y[3]; z[4] = n
        print(f'  {"taulu":22s} {"näytteitä":>9s} {"piikit":>7s} {"kovat":>6s}  max |a| (sarja)')
        for tn, z in sorted(tau.items(), key=lambda kv: -kv[1][1] - 10 * kv[1][2]):
            print(f'  {tn:22s} {z[0]:9d} {z[1]:7d} {z[2]:6d}  {z[3]:6.2f} ({z[4]})')
        # jaksot: peräkkäiset piikit samassa sarjassa yhdeksi
        rivit.sort(key=lambda r: (r[1], r[2]))
        jaksot = []
        for r in rivit:
            if jaksot and jaksot[-1][1] == r[1] and r[2] - jaksot[-1][3] <= 3:
                j = jaksot[-1]; j[3] = r[2]; j[4] = max(j[4], r[3]); j[5] = max(j[5], r[4]); j[6] |= r[6]
            else: jaksot.append([r[0], r[1], r[2], r[2], r[3], r[4], r[6]])
        jaksot.sort(key=lambda j: -j[4])
        print(f'  pahimmat jaksot ({len(jaksot)}):')
        for j in jaksot[:lista]:
            print(f'    {j[0]:20s} {j[1]:34s} t {T[j[2]]:7.2f}-{T[j[3]]:7.2f}  |a| {j[4]:6.2f}  |j| {j[5]:6.2f}{"  sauma" if j[6] else ""}')

def jalat(polut):
    """Tukijalan liukuma px/ruutu: kit4-dumpissa (liike) jalka on tuella (tuki), ja sen kuvapaikkaa verrataan maailman
    pisteen (tukipiste, sama projektio) liikkeeseen: liukuma = |d(jalka) - d(tukipiste)|. Vanhassa (ei tuki-tietoa):
    alempi jalka, jos se on <= 4 px alimmasta, ja maa oletetaan kuvassa paikallaan (kamera 0): liukuma = |d(jalka)|."""
    for polku in polut:
        dump = json.load(open(polku, encoding='utf-8'))
        S, R, T = _sarjat(dump)
        askel = dump.get('askel', 1) if isinstance(dump, dict) else 1
        tulos = {}
        ids = sorted({n.split('.paavo.')[0] for n in S if '.paavo.jalka' in n})
        for idn in ids:
            JN, JF = S.get(idn + '.paavo.jalkaN'), S.get(idn + '.paavo.jalkaF')
            TN, TF = S.get(idn + '.paavo.tukiN'), S.get(idn + '.paavo.tukiF')
            if JN is None or JF is None: continue
            for i in range(1, len(R)):
                tn = R[i].get('taulu', idn)
                if np.isnan(JN[i, 0]) or np.isnan(JN[i - 1, 0]) or np.isnan(JF[i, 0]) or np.isnan(JF[i - 1, 0]): continue
                for J, TP in ((JN, TN), (JF, TF)):
                    if TP is not None:
                        if np.isnan(TP[i, 0]) or np.isnan(TP[i - 1, 0]): continue      # ei tuella
                        d = (J[i] - J[i - 1]) - (TP[i] - TP[i - 1])
                    else:
                        alin = min(JN[i, 1], JF[i, 1]); alin0 = min(JN[i - 1, 1], JF[i - 1, 1])
                        if J[i, 1] > alin + 4 or J[i - 1, 1] > alin0 + 4: continue
                        d = J[i] - J[i - 1]
                    tulos.setdefault(idn if idn != '' else tn, []).append(float(np.hypot(*d)) / askel)
        print(f'{polku}: tukijalan liukuma px/ruutu (1080p)')
        for k, v in sorted(tulos.items()):
            v = np.array(v)
            print(f'  {k:22s} n {len(v):6d}  mediaani {np.median(v):6.2f}  p95 {np.percentile(v, 95):6.2f}  max {v.max():6.2f}')

if __name__ == '__main__':
    k = sys.argv[1]
    if k == 'nyki':
        a = sys.argv[2:]
        data = a[a.index('--data') + 1] if '--data' in a else 'build/mono1'
        ap = float(a[a.index('--raja') + 1]) if '--raja' in a else 2.0
        ak = float(a[a.index('--kova') + 1]) if '--kova' in a else 8.0
        nyki([x for x in a if x.endswith('.json')], data, ap, ak)
        sys.exit(0)
    if k == 'jalat':
        jalat(sys.argv[2:]); sys.exit(0)
    if k == 'valoisuus':
        valoisuus(sys.argv[2:])
    elif k == 'lampo':
        lampo(sys.argv[2:])
    elif k == 'huurre':
        huurre(sys.argv[2:])
    elif k == 'valke':
        a = sys.argv[2:]
        data = a[a.index('--data') + 1] if '--data' in a else 'build/mono1'
        alku = float(a[a.index('--alku') + 1]) if '--alku' in a else 0.0
        valke(a[0], data, alku)
    elif k == 'kekale':
        kekale(sys.argv[2], sys.argv[3])
    elif k == 'saie':
        a = sys.argv[2:]
        alku = float(a[a.index('--alku') + 1]) if '--alku' in a else 0.0
        ss = float(a[a.index('--ss') + 1]) if '--ss' in a else None
        val = a[a.index('--taulu') + 1].split(',') if '--taulu' in a else None
        sa = 1 / 90
        try: sa = json.load(open('visual/asetukset.json', encoding='utf-8')).get('savelAskel', sa)
        except Exception: pass
        saie(a[0], a[1], alku, sa, val, ss)
