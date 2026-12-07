"""Kullervo I: teemat, melodia, ostinato, harmonia (kierros 3). Ajo: teemat.py cqt | crepe | melodia | valmis [wav].
Ketju: cqt, crepe, melodia (valimuistit), sitten `valmis wav` (sis. lisaykset()). cqt/crepe/melodia tuottavat valimuistit (cqt+mel: runs/analyysi, crepe: runs/analyysi/teemat_crepe_cache.npz, GPU-ajo; valimuisti kiinnittaa tuloksen); valmis = haut + JSON + melodia.f32 + kartta (+ wav). Deterministinen valimuistista."""
import sys, json, numpy as np, librosa, soundfile as sf, scipy.signal as sg, scipy.ndimage as nd
from pathlib import Path
R = Path(__file__).resolve().parents[1]; B = R/'build/kullervo1'; O = R/'runs/analyysi'
CA = O  # välimuistit (cqt.npz, mel.npz) runs/analyysi/
FPS = 30; SR = 22050; HOP = 256; BPO = 36
NAMES = ['C','Cis','D','Es','E','F','Fis','G','As','A','B','H']; NAMES[10] = 'B'; NAMES[11] = 'H'
# suomalaiset nimet: engl. Bb -> B, engl. B -> H
def nimi(m, oct=True):
    m = int(round(m)); n = ['C','Cis','D','Es','E','F','Fis','G','As','A','B','H'][m % 12]
    return n + (str(m//12-1) if oct else '')
def mmss(t): return f'{int(t//60)}:{t%60:04.1f}'

def load_mono(p, sr=SR):
    y, s = sf.read(p, dtype='float32', always_2d=True); y = y.mean(1)
    return librosa.resample(y, orig_sr=s, target_sr=sr, res_type='soxr_hq')

def cqt_stage():
    # melodialle: other+bass-stemmi ylempi osa; bassolle: bass-stemmi
    yo = load_mono(B/'stems/other.wav'); yb = load_mono(B/'stems/bass.wav'); ym = load_mono(B/'soundtrack.wav')
    out = {}
    for nm, y, f0, nb in [('o', yo, 'C2', 7*BPO), ('b', yb, 'C1', 7*BPO), ('m', ym, 'C1', 7*BPO)]:
        C = np.abs(librosa.cqt(y, sr=SR, hop_length=HOP, fmin=librosa.note_to_hz(f0), n_bins=nb, bins_per_octave=BPO, filter_scale=1.0))
        out[nm] = C.astype(np.float32); print(nm, C.shape)
    np.savez(CA/'cqt.npz', **out)



# ---------------- MELODIA ----------------
def load_cqt():
    z = np.load(CA/'cqt.npz'); return z['o'], z['b'], z['m']
def to30(X, n=None):
    """86,13 fps -> 30 fps: keskiarvo ruudun ikkunassa"""
    fr = SR/HOP; T = X.shape[-1]; n = n or int(T/fr*FPS)
    t = np.arange(n)/FPS; a = np.clip(((t-0.5/FPS)*fr).astype(int), 0, T-1); b = np.clip(((t+0.5/FPS)*fr).astype(int)+1, 1, T)
    cs = np.concatenate([np.zeros(X.shape[:-1]+(1,)), np.cumsum(X, -1)], -1)
    return (cs[..., b]-cs[..., a])/(b-a)
def whiten(C):
    L = np.log1p(C/(np.percentile(C, 90)*0.05+1e-9))
    return np.maximum(L-nd.uniform_filter1d(L, size=BPO*2+1, axis=0, mode='nearest'), 0)
def hsum(W, lo, hi, nh=8, decay=0.85):
    K = hi-lo; S = np.zeros((K, W.shape[1]), np.float32); Wp = np.pad(W, ((1, BPO*4), (0, 0)))
    for h in range(1, nh+1):
        off = int(round(BPO*np.log2(h))); w = decay**(h-1)
        c = Wp[lo+off+1:hi+off+1]; S += w*np.maximum(c, 0.8*np.maximum(Wp[lo+off:hi+off], Wp[lo+off+2:hi+off+2]))
    return S
def crepe_stage():
    import torch, torchcrepe
    out = {}
    for nm, fmin, fmax in [('other', 80., 1100.), ('bass', 32.7, 330.)]:
        y = load_mono(B/f'stems/{nm}.wav', 16000)
        f0, per = torchcrepe.predict(torch.from_numpy(y)[None], 16000, 160, fmin, fmax, 'full', batch_size=512, device='cuda', return_periodicity=True, decoder=torchcrepe.decode.viterbi)
        out[nm+'_f0'] = f0[0].cpu().numpy(); out[nm+'_per'] = per[0].cpu().numpy()
    np.savez(O/'teemat_crepe_cache.npz', **out)
def crepe30(nm, n):
    z = np.load(O/'teemat_crepe_cache.npz'); f0, per = z[nm+'_f0'], z[nm+'_per']
    idx = np.minimum((np.arange(n)/FPS*100).astype(int), len(f0)-1)
    return 69+12*np.log2(np.maximum(f0[idx], 1)/440), per[idx]
def viterbi_track(S, lam=2.5, kappa=7.0, unv=0.30, prior_mu=None, prior_sd=None, big=-7.0):
    K, T = S.shape; Sn = S/(S.max(0, keepdims=True)+1e-9)
    amp = S.max(0)/(np.percentile(S.max(0), 95)+1e-9)
    E = kappa*Sn
    if prior_mu is not None:
        E = E+(-0.5*((np.arange(K)-prior_mu)/prior_sd)**2)[:, None]*0.8
    E = np.vstack([E, kappa*unv+12*np.clip(0.25-amp, 0, 1)[None, :]])
    d = np.abs(np.arange(K)[:, None]-np.arange(K)[None, :]).astype(float)
    full = np.full((K+1, K+1), -3.0); full[:K, :K] = np.maximum(-d/lam, big); full[K, K] = -0.1
    P = np.exp(full); P /= P.sum(1, keepdims=True)
    return librosa.sequence.viterbi(np.exp(E-E.max(0, keepdims=True)), P)
def spur(S, cm, per, lo_midi, bpo3=3.0, w=0.7):
    """lisaa crepe-estimaatti salienssiin (kun periodisuus korkea)"""
    K, T = S.shape; k = (cm-lo_midi)*bpo3; kk = np.arange(K)[:, None]
    bonus = np.exp(-0.5*((kk-k[None, :])/1.5)**2)*np.clip((per-0.35)/0.5, 0, 1)[None, :]
    return S+w*S.max(0, keepdims=True)*bonus
def track(S, cm, per, lo_midi, mu, sd):
    n = S.shape[1]; S2 = spur(S, cm, per, lo_midi)
    k = viterbi_track(S2, prior_mu=(mu-lo_midi)*3.0, prior_sd=sd*3.0); K = S.shape[0]
    voiced = k < K; kk = np.minimum(k, K-1); midi = np.where(voiced, lo_midi+kk/3.0, np.nan)
    pk = S[kk, np.arange(n)]; med = np.median(S, 0); cont = (pk-med)/(pk+med+1e-9)
    cr = np.nan_to_num(per)*np.exp(-0.5*((np.nan_to_num(midi, nan=-99)-cm)/1.5)**2)
    contr = nd.uniform_filter1d(cont, 5); contr = np.clip((contr-np.percentile(contr, 10))/(np.percentile(contr, 90)-np.percentile(contr, 10)+1e-9), 0, 1)
    conf = np.where(voiced, 0.4*contr+0.6*nd.uniform_filter1d(cr, 5), 0.0)
    return midi, conf
def melodia_stage():
    Co, Cb, Cm = load_cqt(); n = int(Co.shape[1]/(SR/HOP)*FPS)
    S = to30(hsum(whiten(Co), 36, 36+4*BPO+1), n)          # C3..C7
    cm, per = crepe30('other', n)
    midi, conf = track(S, cm, per, 48, 64, 12)
    Sb = to30(hsum(whiten(Cb), 12, 12+(60-28)*3+1, nh=6, decay=0.8), n)   # E1..C4 (Cb: C1 = bin 0)
    cb, pb = crepe30('bass', n)
    bmidi, bconf = track(Sb, cb, pb, 28, 40, 8)
    np.savez(CA/'mel.npz', S=S, midi=midi, conf=conf, cm=cm, per=per, bmidi=bmidi, bconf=bconf, Sb=Sb)
    print('voiced', np.mean(~np.isnan(midi)), 'conf mean', conf.mean())
def notes_from(midi, t0, t1, conf=None, minlen=0.10):
    f0, f1 = int(t0*FPS), int(t1*FPS); m = midi[f0:f1]; out = []; i = 0
    while i < len(m):
        if np.isnan(m[i]): i += 1; continue
        j = i
        while j+1 < len(m) and not np.isnan(m[j+1]) and abs(m[j+1]-np.nanmedian(m[i:j+1])) < 0.8: j += 1
        if (j-i+1)/FPS >= minlen:
            md = np.nanmedian(m[i:j+1]); out.append((mmss(t0+i/FPS), round((j-i+1)/FPS, 2), nimi(md), round(float(md), 1), round(float(conf[f0+i:f0+j+1].mean()), 2) if conf is not None else ''))
        i = j+1
    return out
if __name__ == '__main__':
    st = sys.argv[1]
    if st == 'cqt': cqt_stage()
    if st == 'crepe': crepe_stage()
    if st == 'melodia': melodia_stage()
    if st == 'noodit':
        z = np.load(CA/'mel.npz'); k = 'bmidi' if len(sys.argv) > 4 else 'midi'; kc = 'bconf' if len(sys.argv) > 4 else 'conf'
        for x in notes_from(z[k], float(sys.argv[2]), float(sys.argv[3]), z[kc], minlen=0.2): print(*x)

# ---------------- TEEMAHAKU ----------------
DT = 0.25
def chroma_feat(C, lo_bin=36, hi_bin=36+4*BPO):
    W = whiten(C)[lo_bin:hi_bin+1]; nb = W.shape[0]
    semi = np.zeros((12, W.shape[1]), np.float32)
    for b in range(nb):
        s = (b+lo_bin)//3 if (b+lo_bin) % 3 != 2 else (b+lo_bin)//3+1  # bin 3s-1..3s+1 -> semitoni s
        pc = ((b+lo_bin+1)//3) % 12
        semi[pc] += W[b]
    return semi
def frames4(X, T=None):
    fr = SR/HOP; T = X.shape[-1]; n = int(T/fr/DT)
    idx = (np.arange(n+1)*DT*fr).astype(int); cs = np.concatenate([np.zeros(X.shape[:-1]+(1,)), np.cumsum(X, -1)], -1)
    return (cs[..., idx[1:]]-cs[..., idx[:-1]])/np.maximum(idx[1:]-idx[:-1], 1)
def melpc4(midi, conf, n):
    out = np.zeros((12, n)); per = int(round(DT*FPS))
    for i in range(n):
        sl = slice(i*per, (i+1)*per)
        for m, c in zip(midi[sl], conf[sl]):
            if not np.isnan(m): out[int(round(m)) % 12, i] += max(c, 0.05)
    return out
def features():
    Co, Cb, Cm = load_cqt(); z = np.load(CA/'mel.npz')
    ch = frames4(chroma_feat(Co)); n = ch.shape[1]
    ch = np.sqrt(ch); ch /= np.linalg.norm(ch, axis=0, keepdims=True)+1e-9
    mp = melpc4(z['midi'], z['conf'], n); mp /= np.linalg.norm(mp, axis=0, keepdims=True)+1e-9
    # basso-chroma (bass-stemmi)
    return ch.T, mp.T
def comb(ch, mp, wm=0.8):
    F = np.hstack([ch, wm*mp]); return F/(np.linalg.norm(F, axis=1, keepdims=True)+1e-9)
def shifted(F, k):
    return np.hstack([np.roll(F[:, :12], k, 1), np.roll(F[:, 12:], k, 1)])
STEPS = np.array([[1, 1], [1, 2], [2, 1]]); WMUL = np.array([1.0, 1.3, 1.3])
def dtw_curves(F, Q, shifts=range(12)):
    """kysely Q (ruutuja x piirre) vs F: kustannus[k, j] = normalisoitu DTW-hinta, kun osuma paattyy ruutuun j; steps[k]"""
    cost = np.zeros((len(list(shifts)), F.shape[0])); st = []
    for ki, k in enumerate(shifts):
        C = 1.0-shifted(Q, k)@F.T
        D, steps = librosa.sequence.dtw(C=C, subseq=True, step_sizes_sigma=STEPS, weights_mul=WMUL, backtrack=False, return_steps=True)
        cost[ki] = D[-1]/Q.shape[0]; st.append(steps)
    return cost, st
def find_matches(F, a, b, sep=6.0, nmax=14, shifts=range(12), thr_z=3.0):
    Q = F[int(a/DT):int(b/DT)]; cost, st = dtw_curves(F, Q, shifts); sh = list(shifts)
    best = cost.min(0); bk = cost.argmin(0)
    mu = np.median(cost); mad = np.median(np.abs(cost-mu))*1.4826+1e-9
    pk, _ = sg.find_peaks(-best, distance=int(sep/DT))
    pk = sorted(pk, key=lambda j: best[j])[:nmax*2]; out = []
    for j in pk:
        z = (mu-best[j])/mad
        if z < thr_z: continue
        ki = int(bk[j]); wp = librosa.sequence.dtw_backtracking(st[ki], subseq=True, start=j, step_sizes_sigma=STEPS)
        j0 = int(wp[-1][1])
        out.append(dict(alku=j0*DT, loppu=(j+1)*DT, transpositio=int(sh[ki]), kustannus=float(best[j]), samankaltaisuus=float(1-best[j]/mu), z=float(z), pituus_suhde=float((j+1-j0)/Q.shape[0])))
    out = [d for d in out if 0.6 <= d['pituus_suhde'] <= 1.7]
    out.sort(key=lambda d: d['kustannus']); keep = []
    for d in out:
        if all(min(d['loppu'], e['loppu'])-max(d['alku'], e['alku']) < 0.4*min(d['loppu']-d['alku'], e['loppu']-e['alku']) for e in keep): keep.append(d)
    keep.sort(key=lambda d: d['alku']); return keep
from numpy.lib.stride_tricks import sliding_window_view
SCALES = np.geomspace(0.50, 2.0, 13)
def resample_q(Q, s):
    L = Q.shape[0]; Lq = max(int(round(L*s)), 3); x = np.linspace(0, L-1, Lq)
    return np.stack([np.interp(x, np.arange(L), Q[:, c]) for c in range(Q.shape[1])], 1)
def scan(F, a, b, wm=None, scales=SCALES, shifts=range(12)):
    """tempoinvariantti (aika-skaalaus 0,70-1,45) ja transponointi-invariantti kuviohaku: R[skaala, siirto, alkuruutu]"""
    Q0 = F[int(a/DT):int(b/DT)]; n = F.shape[0]; R = np.full((len(scales), 12, n), np.nan, np.float32)
    for si, s in enumerate(scales):
        Qs = resample_q(Q0, s); L = Qs.shape[0]
        if L >= n: continue
        Wn = sliding_window_view(F, L, axis=0).transpose(0, 2, 1).reshape(n-L+1, -1)   # (pos, L*24)
        Wn = Wn-Wn.mean(1, keepdims=True); Wn /= np.linalg.norm(Wn, axis=1, keepdims=True)+1e-9
        for k in shifts:
            q = shifted(Qs, k).ravel(); q = q-q.mean(); q /= np.linalg.norm(q)+1e-9
            R[si, k, :n-L+1] = Wn@q
    return R
def pick(R, a, b, sep=5.0, nmax=20, zthr=4.0, smin=0.0):
    Rb = np.nanmax(np.nan_to_num(R, nan=-9), axis=(0, 1)); Rb = np.where(Rb < -8, np.nan, Rb); idx = np.nanargmax(np.nan_to_num(R, nan=-9).reshape(-1, R.shape[2]), 0)
    si, ki = idx//12, idx % 12; mu = np.nanmedian(Rb); sd = np.nanmedian(np.abs(Rb-mu))*1.4826
    pk, _ = sg.find_peaks(np.nan_to_num(Rb, nan=-9), distance=max(int(sep/DT), 1))
    out = []; L0 = (b-a)
    for j in sorted(pk, key=lambda j: -Rb[j])[:nmax*3]:
        z = (Rb[j]-mu)/sd
        if z < zthr or Rb[j] < smin: continue
        s = SCALES[si[j]]; out.append(dict(alku=j*DT, loppu=j*DT+L0*s, transpositio=int(ki[j]), samankaltaisuus=float(Rb[j]), z=float(z), tempo=float(1/s)))
    keep = []
    for d in out:
        if all(min(d['loppu'], e['loppu'])-max(d['alku'], e['alku']) < 0.4*min(d['loppu']-d['alku'], e['loppu']-e['alku']) for e in keep): keep.append(d)
    keep = keep[:nmax]; keep.sort(key=lambda d: d['alku']); return keep

# ---------------- TEEMAT: esiintymat ----------------
def rekisteri(midi, conf, a, b):
    m = midi[int(a*FPS):int(b*FPS)]; c = conf[int(a*FPS):int(b*FPS)]; ok = ~np.isnan(m) & (c > 0.3)
    if ok.sum() < 5: ok = ~np.isnan(m)
    if ok.sum() == 0: return 'tuntematon', None
    md = float(np.median(m[ok])); return ('matala' if md < 57 else 'keski' if md < 72 else 'korkea'), md
def tier(z, r, dur, melodia_vahvistus=False):
    if melodia_vahvistus or (z >= 4.5 and dur >= 6) or (r >= 0.80 and z >= 3.5 and dur >= 5): return 'varma'
    if z >= 3.5 and dur >= 4: return 'todennäköinen'
    return 'ehdokas'
def note_list(midi, conf, minlen=0.12):
    N = notes_from(midi, 0, len(midi)/FPS, conf, minlen=minlen)
    out = []
    for (ts, d, nm, md, c) in N:
        m, sec = ts.split(':'); out.append((int(m)*60+float(sec), d, md, c))
    return out
def interval_search(notes, q, tol_mean=1.0, tol_max=2.1, maxspan=8.0, minconf=0.1):
    """melodiaintervallihaku: q = sävelkorkeusjono (MIDI); transponointi-invariantti; palauttaa osumat (t, siirto, ero)"""
    ns = [(t, d, md, c) for (t, d, md, c) in notes if c >= minconf]; m = len(q); out = []
    qi = np.array(q, float)-q[0]
    for i in range(len(ns)-m+1):
        w = ns[i:i+m]
        if w[-1][0]-w[0][0] > maxspan: continue
        pi = np.array([x[2] for x in w])-w[0][2]; d = np.abs(pi-qi)
        if d.mean() <= tol_mean and d.max() <= tol_max: out.append((w[0][0], w[-1][0]+w[-1][1], int(round(w[0][2]-q[0])) % 12, float(d.mean())))
    return out
THEMES = {
 # id: (nimi, kuvaus, kyselyikkuna a..b)
 'paateema': ('Pääteema (e-molli)', 'Koko teema: laskeva alkuaihe + hyppäävä aihe + pitkä E4', (31.9, 58.0)),
 'paateema_alkuaihe': ('Pääteeman alkuaihe (laskeva)', 'E4-D4-C4-H3-G3 laskeva viiva', (31.9, 35.8)),
 'paateema_hyppy': ('Pääteeman hyppäävä motiivi', 'A3-H3-E4 (kvartti ylös) -Fis4-A4-Fis4-D4-E4', (35.8, 40.3)),
 'paateema_jatko': ('Pääteeman jatko (toistoikkuna)', 'teeman toinen lause 40-58 s (sekvenssi?)', (40.3, 58.0)),
 'sivuteema': ('Sivuteema (hiljainen suvanto, kirjallisuuden mukaan käyrätorvi)', 'koko suvanto 1:29-1:56', (88.9, 116.0)),
 'sivuteema_a': ('Sivuteeman ensimmäinen puolisko', 'lause 1:29-1:42', (88.9, 102.0)),
 'sivuteema_b': ('Sivuteeman toinen puolisko / toisto', 'lause 1:42-1:56', (102.0, 116.0)),
}
def theme_matches(F, melody, key, zmin=3.0, nmax=14):
    nm, kv, (a, b) = THEMES[key]; R = scan(F, a, b); res = []
    for d in pick(R, a, b, zthr=zmin, nmax=nmax):
        reg, md = rekisteri(melody[0], melody[1], d['alku'], d['loppu'])
        res.append(dict(alku=round(d['alku'], 2), loppu=round(d['loppu'], 2), transpositio=d['transpositio'], rekisteri=reg, samankaltaisuus=round(d['samankaltaisuus'], 3), z=round(d['z'], 2), tempo_suhde=round(d['tempo'], 2),
                        oma_ikkuna=bool(abs(d['alku']-a) < 1.5 and abs(d['transpositio']) == 0)))
    return res
if __name__ == '__main__' and sys.argv[1] == 'haku':
    ch, mp = features(); F = comb(ch, mp, 0.3); z = np.load(CA/'mel.npz')
    for key in THEMES:
        print(key)
        for m in theme_matches(F, (z['midi'], z['conf']), key): print('  ', mmss(m['alku']), mmss(m['loppu']), 's', m['transpositio'], m['rekisteri'], 'r', m['samankaltaisuus'], 'z', m['z'], 't', m['tempo_suhde'], '*' if m['oma_ikkuna'] else '')
if __name__ == '__main__' and sys.argv[1] == 'intervalli':
    z = np.load(CA/'mel.npz'); N = note_list(z['midi'], z['conf'])
    for nm, q in [('hyppy', [57, 59, 64, 66, 69, 66, 62, 64]), ('hyppy_ydin', [59, 64, 66, 69]), ('alku', [64, 62, 60, 59, 55]), ('alku+hyppy', [64, 62, 60, 59, 55, 57, 59, 64, 66, 69])]:
        print(nm, [(mmss(a), mmss(b), s, round(e, 2)) for a, b, s, e in interval_search(N, q)], '|relaxed', [(mmss(a), mmss(b), s, round(e, 2)) for a, b, s, e in interval_search(N, q, 1.4, 3.1)] if len(q) > 6 else '')


# ---------------- TOISTUVAT JAKSOT (itsesamankaltaisuus, ohjaamaton) ----------------
def repeat_segments(F, L=24, hop=4, thr=0.78, zmin=3.5, minsep=40):
    n = F.shape[0]; starts = np.arange(0, n-L, hop); nw = len(starts)
    def wins(k):
        W = np.stack([(shifted(F[i:i+L], k)).ravel() for i in starts]); W = W-W.mean(1, keepdims=True); return W/(np.linalg.norm(W, axis=1, keepdims=True)+1e-9)
    W0 = wins(0); Sk = np.zeros((12, nw, nw), np.float32)
    for k in range(12): Sk[k] = W0@wins(k).T
    # staattiset ikkunat pois: ruudusta ruutuun muutos
    dch = 1-np.sum(F[1:, :12]*F[:-1, :12], 1); var = np.array([dch[i:i+L-1].mean() for i in starts]); stat = var < np.percentile(var, 25)
    S = Sk.max(0); K = Sk.argmax(0)
    ii, jj = np.meshgrid(np.arange(nw), np.arange(nw), indexing='ij'); S[np.abs(ii-jj)*hop < minsep] = -1
    S[stat, :] = -1; S[:, stat] = -1
    mu = np.median(S[S > -1]); sd = np.median(np.abs(S[S > -1]-mu))*1.4826
    A = (S >= thr) & ((S-mu)/sd >= zmin) & (jj > ii)
    # diagonaaliajot: sama (j-i) ja siirto k, perakkaiset i
    segs = []; seen = np.zeros_like(A)
    for i in range(nw):
        for j in np.where(A[i])[0]:
            if seen[i, j]: continue
            k = K[i, j]; i2, j2 = i, j; rs = [S[i, j]]; seen[i, j] = True
            while i2+1 < nw and j2+1 < nw and A[i2+1, j2+1] and K[i2+1, j2+1] == k: i2 += 1; j2 += 1; seen[i2, j2] = True; rs.append(S[i2, j2])
            segs.append(dict(a1=starts[i]*DT, b1=(starts[i2]+L)*DT, a2=starts[j]*DT, b2=(starts[j2]+L)*DT, k=int(k), r=float(np.mean(rs)), z=float((np.mean(rs)-mu)/sd)))
    return segs, mu, sd
def cluster_segments(segs, maxlen=20.0):
    segs = [d for d in segs if (d['b1']-d['a1']) <= maxlen+0.1]
    occ = []  # (a,b,r,id)
    for gi, d in enumerate(segs):
        occ.append(dict(a=d['a1'], b=d['b1'], r=d['r'], g=gi, role=0)); occ.append(dict(a=d['a2'], b=d['b2'], r=d['r'], g=gi, role=1))
    par = list(range(len(occ)))
    def f(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for g in range(len(segs)): par[f(2*g)] = f(2*g+1)           # parin kaksi paata samaan ryhmaan
    for x in range(len(occ)):
        for y in range(x+1, len(occ)):
            ov = min(occ[x]['b'], occ[y]['b'])-max(occ[x]['a'], occ[y]['a'])
            if ov > 0.65*max(occ[x]['b']-occ[x]['a'], occ[y]['b']-occ[y]['a']): par[f(x)] = f(y)
    G = {}
    for x, o in enumerate(occ): G.setdefault(f(x), []).append(o)
    out = []
    for g, os_ in G.items():
        # yhdista paallekkaiset esiintymat
        os_.sort(key=lambda o: o['a']); merged = []
        for o in os_:
            if merged and o['a'] < merged[-1]['b']-0.5*(o['b']-o['a']): merged[-1]['b'] = max(merged[-1]['b'], o['b']); merged[-1]['r'] = max(merged[-1]['r'], o['r'])
            else: merged.append(dict(o))
        out.append(dict(esiintymat=merged, voima=float(sum(o['r']*(o['b']-o['a']) for o in merged))))
    out = [c for c in out if len(c['esiintymat']) >= 2]; out.sort(key=lambda c: -c['voima']); return out
if __name__ == '__main__' and sys.argv[1] == 'toistot':
    ch, mp = features(); F = comb(ch, mp, 0.3)
    segs, mu, sd = repeat_segments(F, thr=float(sys.argv[2]) if len(sys.argv)>2 else 0.78, zmin=3.0); print('segs', len(segs), mu, sd)
    for c in cluster_segments(segs)[:25]: print(round(c['voima']), ' '.join(f"{mmss(o['a'])}-{mmss(o['b'])}({o['r']:.2f})" for o in c['esiintymat']))


# ---------------- OSTINATO ----------------
def ostinato():
    Co, Cb, Cm = load_cqt(); fr = SR/HOP; n = int(Co.shape[1]/fr*FPS)
    X = np.log1p(Co[0:72]/np.percentile(Co, 50)).mean(0)                         # C2-C4, orkesterin ylapuoli (ei bassoa)
    win, hop = 6.0, 0.5; ts = np.arange(win/2, Co.shape[1]/fr-win/2, hop); per = []; stren = []; ph = []
    for t in ts:
        e = X[int((t-win/2)*fr):int((t+win/2)*fr)]; x = np.arange(len(e))
        e = e-np.polyval(np.polyfit(x, e, 2), x); w = np.hanning(len(e)); sp = np.fft.rfft(e*w, 16384); f = np.fft.rfftfreq(16384, 1/fr)
        a = np.abs(sp); m = (f >= 0.25) & (f <= 8); b = (f >= 0.5) & (f <= 1.0)
        j = np.argmax(np.where(b, a, 0)); stren.append(a[j]/a[m].mean()); per.append(1/f[j]); ph.append((np.angle(sp[j])/(2*np.pi)) % 1.0)
    return ts, np.array(per), np.array(stren), np.array(ph)
if __name__ == '__main__' and sys.argv[1] == 'ostinato':
    ts, per, st, ph = ostinato()
    for a in range(0, 30, 3):
        m = (ts >= a) & (ts < a+3); print(a, 'periodi', np.round(np.median(per[m]), 2), 'voima', np.round(st[m].mean(), 1))
    print('koko osa: mediaani voima', np.median(st), 'p90', np.percentile(st, 90))
    m = (ts > 3) & (ts < 29); print('alku periodi mediaani', np.median(per[m]), 'MAD', np.median(np.abs(per[m]-np.median(per[m]))))
    for a in range(0, 774, 60):
        m = (ts >= a) & (ts < a+60); print(mmss(a), 'voima', np.round(st[m].mean(), 1), 'periodi', np.round(np.median(per[m]), 2))


# ---------------- FRAASIT ----------------
def ohjaus_():
    m = json.load(open(B/'ohjaus.json')); n = m['kanavia']; a = np.fromfile(B/'ohjaus.f32', dtype='<f4').reshape(-1, n)
    return m, a, {c['nimi']: i for i, c in enumerate(m['kanavat'])}
def fraasit(midi, conf):
    ev = json.load(open(R/'annotations/tapahtumat_kullervo1.json', encoding='utf8')); m, a, ix = ohjaus_(); n = len(midi)
    lvl = nd.uniform_filter1d(a[:n, ix['orkesteri_aanekkyys']].astype(float), 9)
    cand = []  # (aika, syy, paino)
    # 1) tasominimi (prominenssi)
    pk, pr = sg.find_peaks(-lvl, prominence=0.05, distance=int(0.8*FPS))
    for j, q in zip(pk, pr['prominences']): cand.append((j/FPS, 'tasolovi', 0.5+min(q*3, 0.5)))
    # 2) melodian pitkat savelet: raja nuotin paatteessa
    N = note_list(midi, conf, 0.15)
    for t, d, md, c in N:
        if d >= 1.1 and c >= 0.25: cand.append((t+d, 'pitka_savel', 0.6))
    # 3) tapahtumat: hiljaisuudet, fermaatit (loppu), pudotukset
    for h in ev['hiljaisuudet']: cand.append((h['alku'], 'tauko', 0.9))
    for fm in ev['fermaatit']: cand.append((fm['loppu'], 'fermaatti', 0.8))
    for pdt in ev['pudotukset']: cand.append((pdt.get('aika', pdt.get('alku', 0)), 'pudotus', 0.7))
    # 4) melodiahuono: luotettavuus alhainen >= 0.4 s
    low = nd.uniform_filter1d((conf < 0.12).astype(float), int(0.4*FPS)) > 0.95
    i = 0
    while i < n:
        if low[i]:
            j = i
            while j < n and low[j]: j += 1
            cand.append((i/FPS, 'melodiatauko', 0.5)); i = j
        else: i += 1
    cand = [c for c in cand if 1.0 < c[0] < n/FPS-1.0]; cand.sort(); merged = []
    for t, why, w in cand:
        if merged and t-merged[-1][0] < 1.2:
            if w > merged[-1][2]: merged[-1] = (t, why, w)
        else: merged.append((t, why, w))
    # fraasit min 2,5 s: tiputa heikoin raja liian lyhyen valilta
    bnd = [(0.0, 'alku', 1.0)]+merged+[(n/FPS, 'loppu', 1.0)]
    changed = True
    while changed:
        changed = False
        for i in range(1, len(bnd)-1):
            if bnd[i+1][0]-bnd[i][0] < 2.5 and bnd[i][2] < 1.0:
                j = i if bnd[i][2] <= bnd[i+1][2] or bnd[i+1][1] == 'loppu' else i+1
                if bnd[j][1] in ('alku', 'loppu'): j = i if j != i else i+1
                del bnd[j]; changed = True; break
    out = []
    for i in range(len(bnd)-1):
        a_, b_ = bnd[i][0], bnd[i+1][0]; fa, fb = int(a_*FPS), min(int(b_*FPS), n)
        seg = [(t, d, md, c) for (t, d, md, c) in N if a_ <= t < b_ and c >= 0.3 and d >= 0.15]
        pkn = max(seg, key=lambda x: x[2]) if seg else None
        mm = midi[fa:fb]; ok = ~np.isnan(mm)
        out.append(dict(id=f'fr{i+1:03d}', alku=round(a_, 2), loppu=round(b_, 2), kesto=round(b_-a_, 2), raja_alussa=bnd[i][1], raja_lopussa=bnd[i+1][1],
                        huippu_aika=round(pkn[0], 2) if pkn else None, huippu_savel=nimi(pkn[2]) if pkn else None, huippu_midi=pkn[2] if pkn else None,
                        alkusavel=nimi(np.nanmedian(mm[:int(0.4*FPS)])) if ok[:int(0.4*FPS)].any() else None, loppusavel=nimi(np.nanmedian(mm[-int(0.4*FPS):])) if ok[-int(0.4*FPS):].any() else None,
                        luotettavuus=round(float(conf[fa:fb].mean()), 2)))
    return out
if __name__ == '__main__' and sys.argv[1] == 'fraasit':
    z = np.load(CA/'mel.npz'); F_ = fraasit(z['midi'], z['conf']); print(len(F_))
    for f in F_[:25]: print(f['id'], mmss(f['alku']), mmss(f['loppu']), f['raja_alussa'], f['huippu_savel'], f['huippu_aika'], f['luotettavuus'])


# ---------------- HARMONIA ----------------
KP_MAJ = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
KP_MIN = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
def keyname(k):
    n = NAMES[k % 12] if k < 12 else NAMES[k-12]
    return n+'-duuri' if k < 12 else n.lower()+'-molli'
def chroma05(C, hop_s=0.5):
    fr = SR/HOP; semi = chroma_feat(C); n = int(semi.shape[1]/fr/hop_s)
    idx = (np.arange(n+1)*hop_s*fr).astype(int); cs = np.concatenate([np.zeros((12, 1)), np.cumsum(semi, 1)], 1)
    return ((cs[:, idx[1:]]-cs[:, idx[:-1]])/np.maximum(idx[1:]-idx[:-1], 1)).T
def key_track(ch, hop_s=0.5, win=4.0, step=2.0):
    P = np.array([np.roll(KP_MAJ, k) for k in range(12)]+[np.roll(KP_MIN, k) for k in range(12)]); P = P-P.mean(1, keepdims=True); P /= np.linalg.norm(P, axis=1, keepdims=True)
    w = int(win/hop_s); ts = []; cor = []
    for i in range(0, ch.shape[0]-w+1, int(step/hop_s)):
        v = np.sqrt(ch[i:i+w].mean(0)); v = v-v.mean(); v /= np.linalg.norm(v)+1e-9; cor.append(P@v); ts.append(i*hop_s+win/2)
    cor = np.array(cor); ts = np.array(ts)
    # Viterbi: sävellajin vaihdos maksaa (sama paralleli/relatiivi halvempi)
    nS = 24; trans = np.full((nS, nS), 0.015/(nS-1)); np.fill_diagonal(trans, 0.985)
    em = np.exp(8*cor); em /= em.sum(1, keepdims=True)
    path = librosa.sequence.viterbi(em.T, trans)
    return ts, cor, path
def key_segments(ts, cor, path, step=2.0, win=4.0):
    segs = []; i = 0
    while i < len(path):
        j = i
        while j+1 < len(path) and path[j+1] == path[i]: j += 1
        k = path[i]; r = cor[i:j+1, k]; srt = np.sort(cor[i:j+1], 1); marg = r-np.where(np.arange(24)[None, :] == k, -9, cor[i:j+1]).max(1)
        segs.append(dict(alku=float(ts[i]-step/2), loppu=float(ts[j]+step/2), savellaji=keyname(k), k=int(k), r=float(r.mean()), marg=float(marg.mean()))); i = j+1
    segs[0]['alku'] = 0.0
    # liian lyhyet (<4 s) yhdistetaan: lyhyt jakso liitetaan edelliseen
    out = []
    for d in segs:
        if out and (d['loppu']-d['alku'] < 4.0): out[-1]['loppu'] = d['loppu']
        elif out and out[-1]['k'] == d['k']: out[-1]['loppu'] = d['loppu']
        else: out.append(dict(d))
    for d in out:
        d['varmuus'] = round(float(0.6*np.clip(d['marg']/0.15, 0, 1)+0.4*np.clip((d['r']-0.4)/0.4, 0, 1)), 2)
    return out
def triad_track(ch1, bass_pc=None):
    """sointusuhde 1 s tasolla: 24 kolmisointua"""
    T = np.zeros((24, 12))
    for k in range(12): T[k, [k, (k+4) % 12, (k+7) % 12]] = [1.0, 0.8, 0.9]; T[12+k, [k, (k+3) % 12, (k+7) % 12]] = [1.0, 0.8, 0.9]
    T /= np.linalg.norm(T, axis=1, keepdims=True); v = np.sqrt(ch1); v /= np.linalg.norm(v, axis=1, keepdims=True)+1e-9
    return v@T.T
def triad_events(sim, hop_s, k, tmin, tmax, thr=0.66, gap=1.5):
    """kolmisoinnun k laajin yhtenainen jakso aikavalilla (sallii <= gap s aukot)"""
    i0, i1 = int(tmin/hop_s), int(tmax/hop_s); ok = sim[i0:i1, k] >= thr; best = None; i = 0
    while i < len(ok):
        if ok[i]:
            j = i; last = i
            while j+1 < len(ok) and (ok[j+1] or any(ok[j+1:j+1+int(gap/hop_s)+1])):
                j += 1
                if ok[j]: last = j
            seg = (i0+i, i0+last+1)
            if best is None or seg[1]-seg[0] > best[1]-best[0]: best = seg
            i = j+1
        else: i += 1
    return (best[0]*hop_s, best[1]*hop_s, float(sim[best[0]:best[1], k].mean())) if best else None
def pedals(bmidi, bconf, minlen=6.0):
    n = len(bmidi); sec = int(n/FPS); dom = []; frac = []
    for s_ in range(sec):
        m = bmidi[int(s_*FPS):int((s_+1)*FPS)]; c = bconf[int(s_*FPS):int((s_+1)*FPS)]; ok = ~np.isnan(m)
        if ok.sum() < 8: dom.append(-1); frac.append(0); continue
        h = np.zeros(12)
        for x, cc in zip(m[ok], c[ok]): h[int(round(x)) % 12] += max(cc, 0.1)
        dom.append(int(h.argmax())); frac.append(h.max()/h.sum())
    out = []; i = 0
    while i < sec:
        if dom[i] < 0: i += 1; continue
        j = i
        while j+1 < sec and dom[j+1] == dom[i] and frac[j+1] > 0.55: j += 1
        if j-i+1 >= minlen:
            m = bmidi[int(i*FPS):int((j+1)*FPS)]; ok = ~np.isnan(m)
            octs = np.round(np.nanmedian(m[(np.round(m) % 12 == dom[i]) & ok])) if ((np.round(m) % 12 == dom[i]) & ok).any() else None
            out.append(dict(alku=float(i), loppu=float(j+1), savel=NAMES[dom[i]], midi=float(octs) if octs else None, kesto=float(j-i+1), osuus=round(float(np.mean(frac[i:j+1])), 2), luotettavuus=round(float(bconf[int(i*FPS):int((j+1)*FPS)].mean()), 2)))
        i = j+1
    return out
if __name__ == '__main__' and sys.argv[1] == 'harmonia':
    Co, Cb, Cm = load_cqt(); ch = chroma05(Cm); ts, cor, path = key_track(ch); ks = key_segments(ts, cor, path)
    for d in ks: print(mmss(d['alku']), mmss(d['loppu']), d['savellaji'], d['varmuus'])
    z = np.load(CA/'mel.npz'); print('urkupisteet')
    for d in pedals(z['bmidi'], z['bconf']): print(mmss(d['alku']), mmss(d['loppu']), d['savel'], d['osuus'], d['luotettavuus'])
    sim = triad_track(nd.uniform_filter1d(ch, 3, axis=0), None)
    print('E-duuri', triad_events(sim, 0.5, 4, 360, 450)); print('c-molli', triad_events(sim, 0.5, 12+0, 280, 360)); print('F-duuri', triad_events(sim, 0.5, 5, 690, 730))


# ---------------- KOKOONPANO ----------------
def sgn(k): return int(((k+6) % 12)-6)
def overlap(a, b, c, d): return max(0.0, min(b, d)-max(a, c))
def build_theme(key, F, mel, N, extra=()):
    nm, kv, (a, b) = THEMES[key]; occ = []
    for i, m in enumerate(theme_matches(F, mel, key, zmin=3.0)):
        dur = m['loppu']-m['alku']
        if m['oma_ikkuna']:
            occ.append(dict(alku=m['alku'], loppu=m['loppu'], transpositio=0, rekisteri=m['rekisteri'], samankaltaisuus=1.0, varmuus='varma', peruste='ensiesiintymä (kyselyikkuna; määritelmä, ei hakutulos)', _z=99)); continue
        occ.append(dict(alku=m['alku'], loppu=m['loppu'], transpositio=sgn(m['transpositio']), rekisteri=m['rekisteri'], samankaltaisuus=m['samankaltaisuus'], varmuus=tier(m['z'], m['samankaltaisuus'], dur),
                        peruste=f"chroma+melodia, aikaskaalattu korrelaatio r={m['samankaltaisuus']:.2f}, z={m['z']:.1f}, tempo x{m['tempo_suhde']:.2f}", _z=m['z']))
    for (ea, eb, k, d, lab) in extra:
        hit = [o for o in occ if overlap(ea, eb, o['alku'], o['loppu']) > 0.5*(eb-ea)]
        if hit:
            for o in hit:
                if o['varmuus'] != 'varma' and d <= 0.3:
                    o['varmuus'] = 'varma'; o['peruste'] += f'; + melodiaintervallit täsmäävät ({lab}, ero {d:.2f} st)'
            continue
        reg, _ = rekisteri(mel[0], mel[1], ea, eb)
        occ.append(dict(alku=round(ea, 2), loppu=round(eb, 2), transpositio=sgn(k), rekisteri=reg, samankaltaisuus=round(1-d/3, 2), varmuus=('varma' if lab.count('-') >= 7 else 'todennäköinen') if d <= 0.3 else 'ehdokas',
                        peruste=f'vain melodian intervallijono ({lab}), keskiero {d:.2f} st; ei chroma-vahvistusta', _z=0))
    occ.sort(key=lambda o: o['alku'])
    for i, o in enumerate(occ):
        o['id'] = f'{key}_{i+1}'; o['alku'] = round(o['alku'], 2); o['loppu'] = round(o['loppu'], 2); o['samankaltaisuus'] = round(o['samankaltaisuus'], 2); o.pop('_z', None)
    return dict(id=key, nimi=nm, kuvaus=kv, kyselyikkuna=[a, b], esiintymat=occ)
def note_string(N, a, b):
    return [dict(aika=round(t, 2), kesto=round(d, 2), savel=nimi(md), midi=round(md, 1), luotettavuus=c, epavarma=bool(c < 0.3)) for t, d, md, c in N if a <= t < b]
def kuvaile(mel, a, b):
    reg, md = rekisteri(mel[0], mel[1], a, b)
    return reg, (nimi(md) if md else None)
def kaikki():
    ch, mp = features(); F = comb(ch, mp, 0.3); z = np.load(CA/'mel.npz'); mel = (z['midi'], z['conf']); n = len(z['midi'])
    N = note_list(z['midi'], z['conf'], 0.12)
    ankk = json.load(open(R/'annotations/ankkurit_kullervo1.json', encoding='utf8'))
    ival = {nm: interval_search(N, q) for nm, q in [('hyppy', [57, 59, 64, 66, 69, 66, 62, 64]), ('alku', [64, 62, 60, 59, 55]), ('hyppy_ydin', [59, 64, 66, 69])]}
    teemat = []
    teemat.append(build_theme('paateema', F, mel, N))
    teemat.append(build_theme('paateema_alkuaihe', F, mel, N, [(a, b, k, d, 'E4-D4-C4-H3-G3') for a, b, k, d in ival['alku'] if d <= 0.85]))
    teemat.append(build_theme('paateema_hyppy', F, mel, N, [(a, b, k, d, 'A3-H3-E4-Fis4-A4-Fis4-D4-E4') for a, b, k, d in ival['hyppy']]+[(a, b, k, d, 'H3-E4-Fis4-A4') for a, b, k, d in ival['hyppy_ydin'] if d <= 0.6 and (b-a) < 5]))
    teemat.append(build_theme('paateema_jatko', F, mel, N))
    teemat.append(build_theme('sivuteema', F, mel, N))
    teemat.append(build_theme('sivuteema_a', F, mel, N))
    teemat.append(build_theme('sivuteema_b', F, mel, N))
    teemat[0]['savelet_arvio'] = note_string(N, 31.9, 58.0); teemat[1]['savelet_arvio'] = note_string(N, 31.9, 35.8); teemat[2]['savelet_arvio'] = note_string(N, 35.8, 40.3)
    teemat[4]['savelet_arvio'] = note_string(N, 88.9, 116.0)
    for t_ in teemat: t_.setdefault('savelet_arvio', [])
    teemat[0]['kertauksen_savelet_vertailuun'] = note_string(N, 439.0, 448.0)
    known = [(o['alku'], o['loppu']) for t_ in teemat if t_['id'] in ('paateema', 'sivuteema') for o in t_['esiintymat']]
    segs, mu, sd = repeat_segments(F, thr=0.74, zmin=3.0)
    segs.sort(key=lambda d: -(d['b1']-d['a1'])*d['r']); aiheet = []; used = list(known)
    for d in segs:
        done = False
        for (a, b) in [(d['a1'], d['b1']), (d['a2'], d['b2'])]:
            if b-a < 4 or b-a > 20: continue
            if any(overlap(a, b, u0, u1) > 0.5*(b-a) for u0, u1 in used): continue
            R_ = scan(F, a, b); ms = [m for m in pick(R_, a, b, zthr=3.2, nmax=12) if not any(overlap(m['alku'], m['loppu'], u0, u1) > 0.5*(m['loppu']-m['alku']) for u0, u1 in known)]
            if len(ms) < 2 or not any(abs(m['alku']-a) < 1.5 for m in ms): continue
            nm = 'CDEFGH'[len(aiheet)]; occ = []
            for i, m in enumerate(ms):
                reg, md = rekisteri(z['midi'], z['conf'], m['alku'], m['loppu']); seed = abs(m['alku']-a) < 1.5
                occ.append(dict(id=f'aihe_{nm}_{i+1}', alku=round(m['alku'], 2), loppu=round(m['loppu'], 2), transpositio=sgn(m['transpositio']), rekisteri=reg, samankaltaisuus=round(m['samankaltaisuus'], 2),
                                varmuus='siemen' if seed else tier(m['z'], m['samankaltaisuus'], m['loppu']-m['alku']), peruste=f"itsesamankaltaisuus (siemenikkuna {mmss(a)}-{mmss(b)}), r={m['samankaltaisuus']:.2f}, z={m['z']:.1f}"))
            reg, mn = kuvaile(mel, a, b)
            aiheet.append(dict(id=f'aihe_{nm}', nimi=f'aihe_{nm}', kuvaus=f'toistuva jakso {mmss(a)}-{mmss(b)} ({b-a:.0f} s); rekisteri {reg}, mediaanisävel {mn}; löytyi ohjaamatta itsesamankaltaisuudesta; {len(occ)} esiintymää', kyselyikkuna=[a, b], savelet_arvio=note_string(N, a, b), esiintymat=occ))
            used += [(o['alku'], o['loppu']) for o in occ]; done = True; break
        if len(aiheet) >= 4: break
    teemat += aiheet
    fra = fraasit(z['midi'], z['conf'])
    ts, per, st, ph = ostinato(); mA = (ts > 3) & (ts < 29)
    Co, Cb, Cm = load_cqt(); ch05 = chroma05(Cm); kt, kc, kp = key_track(ch05); ks = key_segments(kt, kc, kp)
    sim = triad_track(nd.uniform_filter1d(ch05, 3, axis=0), None)
    triads = dict(E_duuri=triad_events(sim, 0.5, 4, 360, 450), c_molli=triad_events(sim, 0.5, 12, 285, 345), F_duuri=triad_events(sim, 0.5, 5, 690, 730))
    ped = pedals(z['bmidi'], z['bconf'])
    return dict(F=F, z=z, mel=mel, N=N, teemat=teemat, fra=fra, ost=(ts, per, st, ph, mA), ks=ks, triads=triads, ped=ped, ankk=ankk, sim=sim, ch05=ch05, kt=kt, kc=kc)
if __name__ == '__main__' and sys.argv[1] == 'kaikki':
    D = kaikki()
    for t_ in D['teemat']:
        print(t_['id'], len(t_['esiintymat']), '|', t_['kuvaus'])
        for o in t_['esiintymat']: print('   ', o['id'], mmss(o['alku']), mmss(o['loppu']), o['transpositio'], o['rekisteri'], o['samankaltaisuus'], o['varmuus'])
    print(D['triads'])


# ---------------- ULOSTULOT ----------------
def jsonable(o):
    if isinstance(o, dict): return {k: jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [jsonable(v) for v in o]
    if isinstance(o, (np.floating,)): return None if np.isnan(o) else float(o)
    if isinstance(o, (np.integer,)): return int(o)
    if isinstance(o, float): return None if np.isnan(o) else o
    return o
def paivita_varmuudet(D):
    T_ = {t['id']: t for t in D['teemat']}
    base = [o for o in T_['paateema_alkuaihe']['esiintymat']+T_['paateema_hyppy']['esiintymat'] if o['varmuus'] == 'varma' and o['alku'] > 100]
    for o in T_['paateema']['esiintymat']:
        if o['alku'] > 100 and any(overlap(o['alku'], o['loppu'], b['alku'], b['loppu']) > 2 for b in base):
            o['varmuus'] = 'varma'; o['peruste'] += '; + alkuaihe ja hyppäävä aihe täsmäävät sävel sävelelta (melodiaintervallit)'
    for o in T_['paateema_jatko']['esiintymat']:
        if o['alku'] > 100 and o['varmuus'] == 'ehdokas': o['varmuus'] = 'todennäköinen'; o['peruste'] += '; + saman kertauskohdan alkuaihe/hyppy varmat'
    for o in T_['paateema_hyppy']['esiintymat']:
        if 'vain melodian' in o['peruste'] and '(H3-E4-Fis4-A4)' in o['peruste']: o['varmuus'] = 'ehdokas'
def tiheyskayra(occs, n, wts={'varma': 1.0, 'siemen': 1.0, 'todennäköinen': 0.7, 'ehdokas': 0.4}):
    x = np.zeros(n, np.float32)
    for o in occs:
        a, b = int(o['alku']*FPS), min(int(o['loppu']*FPS), n); x[a:b] = np.maximum(x[a:b], wts.get(o['varmuus'], 0.4))
    return x
def kirjoita(D):
    z = D['z']; n = len(z['midi']); T_ = {t['id']: t for t in D['teemat']}
    paivita_varmuudet(D)
    ts, per, st, ph, mA = D['ost']
    ost30 = np.interp(np.arange(n)/FPS, ts, np.clip((st-4.0)/4.0, 0, 1)).astype(np.float32)
    paa = tiheyskayra([o for k in ('paateema', 'paateema_alkuaihe', 'paateema_hyppy', 'paateema_jatko') for o in T_[k]['esiintymat']], n)
    siv = tiheyskayra([o for k in ('sivuteema', 'sivuteema_a', 'sivuteema_b') for o in T_[k]['esiintymat']], n)
    aih = tiheyskayra([o for t in D['teemat'] if t['id'].startswith('aihe_') for o in t['esiintymat']], n)
    fra = D['fra']; fv = np.zeros(n, np.float32); fa = np.zeros(n, np.float32)
    for f in fra:
        a, b = int(f['alku']*FPS), min(int(f['loppu']*FPS), n)
        if b > a: fv[a:b] = np.linspace(0, 1, b-a, endpoint=False); fa[min(a, n-1)] = 1
    ks = D['ks']; kton = np.zeros(n, np.float32); kduur = np.zeros(n, np.float32); kvar = np.zeros(n, np.float32)
    for d in ks:
        a, b = int(d['alku']*FPS), min(int(d['loppu']*FPS), n); kton[a:b] = d['k'] % 12; kduur[a:b] = 1.0 if d['k'] < 12 else 0.0; kvar[a:b] = d['varmuus']
    ped = np.zeros(n, np.float32)
    for d in D['ped']: ped[int(d['alku']*FPS):min(int(d['loppu']*FPS), n)] = 1.0
    chans = [('melodia_f0', 'MIDI-sävelkorkeus (30 fps); 0 = ei ääntä; Viterbi-seuranta CQT-harmoninen summaus + torchcrepe; epäluotettava tiheässä tutissa', 0, 100, np.nan_to_num(z['midi'], nan=0.0)),
             ('melodia_luotettavuus', 'melodian luotettavuus 0..1 (kontrasti + crepe-yhteensopivuus)', 0, 1, z['conf']),
             ('basso_f0', 'bassolinja MIDI (E1..C4); 0 = ei ääntä', 0, 100, np.nan_to_num(z['bmidi'], nan=0.0)),
             ('basso_luotettavuus', 'bassolinjan luotettavuus 0..1', 0, 1, z['bconf']),
             ('ostinato_lasna', 'jaksollisen aaltoilun (n. 1,4 s) voimakkuus C2-C4:ssä 0..1; HEIKKO, ei vahvistettu kuvio', 0, 1, ost30),
             ('teema_paa_lasna', 'pääteeman tai sen osan esiintymä (1 varma, 0,7 todennäköinen, 0,4 ehdokas)', 0, 1, paa),
             ('teema_sivu_lasna', 'sivuteeman tai sen osan esiintymä', 0, 1, siv),
             ('aihe_lasna', 'ohjaamatta löydetyt toistuvat aiheet C-F', 0, 1, aih),
             ('fraasi_vaihe', 'edistyminen fraasin sisällä 0..1', 0, 1, fv),
             ('fraasi_alku', 'fraasin ensimmäinen ruutu = 1', 0, 1, fa),
             ('savellaji_tonika', 'sävellajin tonika 0..11 (C=0, Es=3, E=4 ... H=11)', 0, 11, kton),
             ('savellaji_duuri', '1 = duuri, 0 = molli', 0, 1, kduur),
             ('savellaji_varmuus', 'sävellajin varmuus 0..1', 0, 1, kvar),
             ('urkupiste', 'bassosävel pysyy >= 6 s', 0, 1, ped)]
    M = np.stack([c[4][:n].astype(np.float32) for c in chans], 1)
    M.astype('<f4').tofile(B/'melodia.f32')
    json.dump(dict(fps=FPS, frames=int(n), kesto_s=n/FPS, kanavia=len(chans), kanavat=[dict(nimi=c[0], kuvaus=c[1], min=c[2], max=c[3]) for c in chans], muoto='float32 little-endian rivi-ensin: arvo(ruutu i, kanava c) = f32[i*kanavia + c]; ruutu i = aika i/30 s',
                   tekija='analysis/teemat.py'), open(B/'melodia.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    # savellajit, vaihdokset
    sav = [dict(alku=round(d['alku'], 1), loppu=round(d['loppu'], 1), savellaji=d['savellaji'], varmuus=d['varmuus']) for d in ks]
    vaih = []
    for a, b in zip(ks[:-1], ks[1:]):
        ta, tb = a['k'] % 12, b['k'] % 12; ma, mb = a['k'] < 12, b['k'] < 12
        if ta == tb and ma != mb: mode = 'duuri/molli samalla tonikalla'
        elif (ma and not mb and tb == (ta+9) % 12) or ((not ma) and mb and tb == (ta+3) % 12): mode = 'relatiivinen duuri/molli'
        else: mode = 'sävellajinvaihdos'
        vaih.append(dict(aika=round(b['alku'], 1), mista=a['savellaji'], mihin=b['savellaji'], tyyppi=mode, varmuus=round(min(a['varmuus'], b['varmuus']), 2)))
    ped = [dict(alku=d['alku'], loppu=d['loppu'], savel=d['savel'], kesto=d['kesto'], osuus_ruuduista=d['osuus'], luotettavuus=d['luotettavuus']) for d in D['ped']]
    tr = {}
    for kk, v in D['triads'].items(): tr[kk] = dict(alku=round(v[0], 1), loppu=round(v[1], 1), kolmisointusamankaltaisuus=round(v[2], 2)) if v else None
    ost = dict(huomio='Säännöllistä ostinatoa ei voitu varmistaa: modulaatiospektri ja kuvio-autokorrelaatio antavat vain heikon jaksollisuuden',
               periodi_s_alku_3_29=round(float(np.median(per[mA])), 2), periodi_hajonta_MAD=round(float(np.median(np.abs(per[mA]-np.median(per[mA])))), 2), voima_mediaani_alku=round(float(np.median(st[mA])), 1), voima_mediaani_koko_osa=round(float(np.median(st)), 1),
               voima_p90_koko_osa=round(float(np.percentile(st, 90)), 1), vaihe_mediaani_alku=round(float(np.median(ph[mA])), 2), kuvio_autokorrelaatio='3-11 s: heikko huippu 2,8 s (0,02), ei merkitsevä', laskentatapa='log-verhokäyrä C2-C4, 6 s ikkuna, FFT-huippu 0,5-1,0 Hz; voima = huippu / keskiarvo 0,25-8 Hz',
               lasnaolo_kanava='melodia.f32: ostinato_lasna', lasnaolo_ylaosa=[dict(alku=round(float(a), 1), loppu=round(float(b), 1)) for a, b in zip(*([ [], [] ]))])
    # ostinaton lasnaolo >0.5 jaksot
    pres = np.clip((st-4.0)/4.0, 0, 1) > 0.5; i = 0; segs = []
    while i < len(pres):
        if pres[i]:
            j = i
            while j+1 < len(pres) and pres[j+1]: j += 1
            if (j-i+1)*0.5 >= 4: segs.append(dict(alku=round(float(ts[i]-3), 1), loppu=round(float(ts[j]+3), 1)))
            i = j+1
        else: i += 1
    ost['lasnaolo_ylaosa'] = segs
    out = dict(levytys='Spano / Atlanta SO 2006', transpositio_selite='+ = ylös puolisävelaskelina verrattuna kyselyikkunaan (ensiesiintymä); samankaltaisuus = Pearson-korrelaatio (0..1) tai 1-ero/3 melodiahaussa',
               menetelma='melodia: CQT-harmoninen summaus + torchcrepe, Viterbi; haku: chroma+melodia-piirre 0,25 s, aikaskaalaus 0,5-2,0, 12 transponointia; ohjaamaton: 6 s ikkunoiden itsesamankaltaisuus',
               teemat=D['teemat'], fraasit=fra, ostinato=ost, savellajit=sav, savellajin_vaihdokset=vaih, urkupisteet=ped, sointuhetket=tr)
    json.dump(jsonable(out), open(R/'annotations/teemat_kullervo1.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    return out
def kuuntelu(D, out):
    y, sr = sf.read(B/'soundtrack.wav', dtype='float32', always_2d=True); z = D['z']; n = len(z['midi'])
    t = np.arange(len(y))/sr; f = np.interp(t, np.arange(n)/FPS, np.nan_to_num(z['midi'], nan=0.0)); c = np.interp(t, np.arange(n)/FPS, z['conf'])
    # sivuuta soinniton: pidä edellinen sävelkorkeus mutta amplitudi 0
    ok = np.interp(t, np.arange(n)/FPS, (~np.isnan(z['midi'])).astype(float)) > 0.5
    amp = 0.07*np.clip((c-0.08)/0.3, 0, 1)*ok; amp = nd.uniform_filter1d(amp, int(sr*0.02))
    fr_ = 440.0*2**((np.where(f > 0, f, 60)-69)/12); ph = 2*np.pi*np.cumsum(fr_)/sr; sine = (amp*np.sin(ph)).astype(np.float32)
    pk = np.abs(y).max(); y = y*min(1.0, 0.9/pk) if pk > 0.9 else y
    Y = y.copy(); Y[:len(sine), 0] += sine[:len(Y)]
    marks = []
    def beep(t0, freq, dur, amp_, k=1, gap=0.15):
        for i in range(k):
            a = int((t0+i*gap)*sr); m = int(dur*sr); tt = np.arange(m)/sr; env = np.minimum(1, np.minimum(tt/0.005, (dur-tt)/0.01)); b = (amp_*env*np.sin(2*np.pi*freq*tt)).astype(np.float32)
            if a+m < len(Y): Y[a:a+m, :] += b[:, None]
    T_ = {tt['id']: tt for tt in D['teemat']}; lastp = -9; lasts = -9
    allp = sorted([o for k in ('paateema', 'paateema_alkuaihe', 'paateema_hyppy', 'paateema_jatko') for o in T_[k]['esiintymat']], key=lambda o: o['alku'])
    for o in allp:
        if o['alku']-lastp < 1.0: continue
        lastp = o['alku']; a_ = 0.18 if o['varmuus'] in ('varma', 'siemen') else 0.09; beep(o['alku'], 1760, 0.12, a_, 2); marks.append(dict(aika=o['alku'], tyyppi='pääteema (korkea, 2 piippausta)', id=o['id'], varmuus=o['varmuus']))
    alls = sorted([o for k in ('sivuteema', 'sivuteema_a', 'sivuteema_b') for o in T_[k]['esiintymat']], key=lambda o: o['alku'])
    for o in alls:
        if o['alku']-lasts < 1.0: continue
        lasts = o['alku']; a_ = 0.18 if o['varmuus'] in ('varma', 'siemen') else 0.09; beep(o['alku'], 330, 0.28, a_, 1); marks.append(dict(aika=o['alku'], tyyppi='sivuteema (matala, 1 piippaus)', id=o['id'], varmuus=o['varmuus']))
    for t_ in D['teemat']:
        if t_['id'].startswith('aihe_'):
            for o in t_['esiintymat']: beep(o['alku'], 880, 0.05, 0.12, 3, 0.09); marks.append(dict(aika=o['alku'], tyyppi=t_['id']+' (keskikorkea, 3 lyhyttä)', id=o['id'], varmuus=o['varmuus']))
    Y = np.clip(Y, -1, 1); sf.write(O/'teemat_kuuntelu.wav', Y, sr, subtype='PCM_16')
    out['kuuntelu_merkit'] = marks; json.dump(jsonable(out), open(R/'annotations/teemat_kullervo1.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    return marks


def kartta(D, out):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    z = D['z']; n = len(z['midi']); T_all = n/FPS; half = 6*60+27.0
    S = z['S']; midi = z['midi']; conf = z['conf']; bm = z['bmidi']
    lanes = [('paateema', '#d62728', 'pääteema'), ('paateema_alkuaihe', '#ff7f0e', ' alkuaihe'), ('paateema_hyppy', '#e377c2', ' hyppy'), ('paateema_jatko', '#8c564b', ' jatko'),
             ('sivuteema', '#1f77b4', 'sivuteema'), ('sivuteema_a', '#17becf', ' sivu a'), ('sivuteema_b', '#2ca02c', ' sivu b')]
    for t in D['teemat']:
        if t['id'].startswith('aihe_'): lanes.append((t['id'], ['#9467bd', '#bcbd22', '#7f7f7f', '#393b79'][len(lanes)-7], t['id']))
    T_ = {t['id']: t for t in D['teemat']}
    fig = plt.figure(figsize=(24, 14), dpi=100)
    gs = fig.add_gridspec(8, 1, height_ratios=[4.2, 2.0, 0.55, 0.5, 4.2, 2.0, 0.55, 0.5], hspace=0.28, left=0.06, right=0.995, top=0.925, bottom=0.04)
    jak = D['ankk']['jaksot']; fam = {'C': 'C', 'D': 'D'}
    lab = lambda m: ['C', 'Cis', 'D', 'Es', 'E', 'F', 'Fis', 'G', 'As', 'A', 'B', 'H'][m % 12]+str(m//12-1)
    ts_, per_, st_, ph_, mA_ = D['ost']; ostc = np.clip((st_-4.0)/4.0, 0, 1)
    for hi, (t0, t1) in enumerate([(0, half), (half, T_all)]):
        r0 = hi*4; axr = fig.add_subplot(gs[r0]); axt = fig.add_subplot(gs[r0+1], sharex=axr); axk = fig.add_subplot(gs[r0+2], sharex=axr); axo = fig.add_subplot(gs[r0+3], sharex=axr)
        f0, f1 = int(t0*FPS), min(int(t1*FPS), n)
        axr.imshow(np.log1p(S[:, f0:f1]*3), origin='lower', aspect='auto', extent=[t0, t1, 48-0.17, 96+0.17], cmap='Greys', alpha=0.55)
        tt = np.arange(f0, f1)/FPS; mm = np.where(conf[f0:f1] > 0.12, midi[f0:f1], np.nan)
        sc = axr.scatter(tt, mm, c=conf[f0:f1], cmap='turbo', s=7, vmin=0, vmax=0.8, zorder=3, linewidths=0)
        axr.set_ylim(48, 96); axr.set_yticks(range(48, 97, 4)); axr.set_yticklabels([lab(m) for m in range(48, 97, 4)], fontsize=8); axr.grid(alpha=0.25)
        axr.set_ylabel('melodia (väri = luotettavuus)\nharmaa = bassolinja +2 okt.', fontsize=8)
        for j in jak:
            if t0 <= j['alku_s'] < t1:
                for ax in (axr, axt, axk, axo): ax.axvline(j['alku_s'], color='k', ls='--', lw=0.6, alpha=0.7)
                axr.text(j['alku_s']+0.4, 95.6, j['nimi'].split('(')[0].strip()[:22], rotation=90, fontsize=8, va='top', ha='left', bbox=dict(fc='white', ec='none', alpha=0.7, pad=0.5), zorder=6)
        for li, (key, col, nm) in enumerate(lanes):
            for o in T_[key]['esiintymat']:
                if o['loppu'] < t0 or o['alku'] > t1: continue
                al = {'varma': 0.95, 'siemen': 0.95, 'todennäköinen': 0.6}.get(o['varmuus'], 0.28)
                axt.add_patch(Rectangle((o['alku'], len(lanes)-li-1+0.1), o['loppu']-o['alku'], 0.8, color=col, alpha=al, lw=0, ec=col if o['varmuus'] == 'ehdokas' else None))
                if o['varmuus'] in ('ehdokas',): axt.add_patch(Rectangle((o['alku'], len(lanes)-li-1+0.1), o['loppu']-o['alku'], 0.8, fill=False, ec=col, lw=0.8))
        axt.set_ylim(0, len(lanes)); axt.set_yticks(np.arange(len(lanes))+0.5); axt.set_yticklabels([l[2] for l in lanes][::-1], fontsize=8); axt.grid(alpha=0.2, axis='x')
        axt.set_ylabel('teemaesiintymät\n(täysi=varma, vaalea=ehdokas)', fontsize=8)
        cm = plt.get_cmap('tab20')
        for d in D['ks']:
            if d['loppu'] < t0 or d['alku'] > t1: continue
            k = d['k']; col = cm((k % 12)*2 + (0 if k < 12 else 1)); axk.add_patch(Rectangle((d['alku'], 0), d['loppu']-d['alku'], 1, color=col, alpha=0.4+0.6*d['varmuus'], lw=0))
            if d['loppu']-d['alku'] > 10: axk.text((max(d['alku'], t0)+min(d['loppu'], t1))/2, 0.5, d['savellaji'], ha='center', va='center', fontsize=8)
        for nm_, v in D['triads'].items():
            if v and v[1] > t0 and v[0] < t1:
                axk.add_patch(Rectangle((v[0], 0.02), v[1]-v[0], 0.96, fill=False, ec='k', lw=2.0)); axk.text((v[0]+v[1])/2, 1.12, nm_.replace('_', '-')+'-sointu '+mmss(v[0])+'-'+mmss(v[1]), ha='center', va='bottom', fontsize=8, clip_on=False)
        axk.set_ylim(0, 1); axk.set_yticks([]); axk.set_ylabel('sävellaji', fontsize=8)
        axo.fill_between(ts_, 0, ostc, color='#2a6', alpha=0.8); axo.set_ylim(0, 1); axo.set_ylabel('ostinato\n(heikko)', fontsize=8); axo.set_xlim(t0, t1)
        ticks = np.arange(int(np.ceil(t0/30))*30, t1+1, 30); axo.set_xticks(ticks); axo.set_xlim(t0, t1); axr.set_xlim(t0, t1); axo.set_xticklabels([f'{int(x//60)}:{int(x%60):02d}' for x in ticks], fontsize=8)
        for a_ in (axr, axt, axk): plt.setp(a_.get_xticklabels(), visible=False)
    fig.suptitle('Sibelius: Kullervo op. 7, I osa: melodia, teemaesiintymät, sävellajit ja ostinato (mitattu; Spano/Atlanta SO 2006)', fontsize=12, y=0.995)
    fig.savefig(O/'teemakartta.png', dpi=100); plt.close(fig)
def lisaykset():
    """Käsin varmistetut lisäykset teemat_kullervo1.json:iin (ent. scratchpad/lisaa.py; tehdään `valmis wav`:in JÄLKEEN, idempotentti):
    paateema_0 (ensiesitys 7,1-15,7 s; analysaattorin mittaus 6.12.2026, teemarajat_kullervo1.md §1) ja kooda_aihe (618,5-649,0 s, epävarma)."""
    p = R/'annotations/teemat_kullervo1.json'; raw = p.read_text(encoding='utf-8'); d = json.loads(raw)
    sav = [["H3", 7.1], ["E4", 7.4], ["D4", 8.3], ["C4", 8.8], ["H3", 9.5], ["G3", 10.2], ["A3", 11.2], ["H3", 11.4], ["D4", 13.4], ["E4", 14.2]]
    e0 = {"alku": 7.1, "loppu": 15.7, "transpositio": 0, "rekisteri": "keski", "samankaltaisuus": 1.0, "varmuus": "varma (sävelkulku) / todennäköinen (loppu)",
          "soitin": "puhallin (klarinetti todennäköinen)",
          "osat": [{"nimi": "alkuaihe", "alku": 7.4, "loppu": 10.9}, {"nimi": "hyppäävä osa", "alku": 10.9, "loppu": 15.7}],
          "savelet": [{"savel": s_, "aika": t_} for s_, t_ in sav]+[{"savel": "E4", "aika": 14.2, "loppu": 15.7}],
          "peruste": "teemarajat_kullervo1.md §1 (analysaattorin mittaus 6.12.2026): ensiesitys, melodia.f32 + CQT; sävelkulku varma, hyppäävä osa todennäköinen; toisto 31,9 on paateema_1",
          "id": "paateema_0"}
    for t in d['teemat']:
        if t['id'] == 'paateema' and not any(e['id'] == 'paateema_0' for e in t['esiintymat']): t['esiintymat'].insert(0, e0)
    def k(i, a, b, sv):
        return {"alku": a, "loppu": b, "transpositio": 0, "rekisteri": "keski", "samankaltaisuus": None, "varmuus": "epävarma (identiteetti vahvistamatta)", "peruste": sv, "id": i}
    if not any(t['id'] == 'kooda_aihe' for t in d['teemat']):
        d['teemat'].append({"id": "kooda_aihe", "nimi": "Kooda-aihe", "kuvaus": "Kooda: ensimmäinen selvä kuvio (H4-Ais4-H4-Cis5-Dis5-Cis5) ja heilahteleva puolisävelaskelkuvio (Cis4-C4-Cis4-Dis4-E4-Dis4-D4...)", "kyselyikkuna": [618.5, 649.0],
                            "esiintymat": [k("kooda_aihe_1", 618.5, 629.0, "teemarajat_kullervo1.md §2c; melodia.f32; toistoa ei löytynyt"), k("kooda_aihe_2", 629.6, 649.0, "teemarajat_kullervo1.md §2c; heilahteleva kuvio, jatkuu ~649")], "savelet_arvio": []})
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1)+(chr(10) if raw.endswith(chr(10)) else ''), encoding='utf-8', newline='')
if __name__ == '__main__' and sys.argv[1] == 'valmis':
    D = kaikki(); out = kirjoita(D); kartta(D, out)
    if len(sys.argv) > 2 and sys.argv[2] == 'wav': kuuntelu(D, out); lisaykset()
    print('valmis'); print(json.dumps({t['id']: [(o['id'], round(o['alku'], 1), o['varmuus']) for o in t['esiintymat']] for t in D['teemat']}, ensure_ascii=False)[:3000])
