"""Kullervo I: jaksoanalyysi mitatusta datasta. Vaiheet: python jaksot.py piirteet | tulosta | (loppu lisataan)"""
import sys, json, numpy as np, librosa, scipy.signal as sg, scipy.ndimage as nd
from pathlib import Path
R = Path(__file__).resolve().parents[1]; B = R/'build/kullervo1'; O = R/'runs/analyysi'
NAMES = ['C','Cis','D','Es','E','F','Fis','G','As','A','H','H#']
NAMES = ['C','Cis','D','Es','E','F','Fis','G','As','A','B','H']  # B = engl. Bb -> suomeksi H = engl. B
NAMES[10]='B'; NAMES[11]='H'
def ohjaus():
    m = json.load(open(B/'ohjaus.json')); n = m['kanavia']
    a = np.fromfile(B/'ohjaus.f32', dtype='<f4').reshape(-1, n)
    return m, a, {c['nimi']: i for i, c in enumerate(m['kanavat'])}
def piirteet():
    y, sr = librosa.load(B/'soundtrack.wav', sr=22050, mono=True)
    tun = float(librosa.estimate_tuning(y=y, sr=sr))
    hop = 512
    ch = librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=hop, tuning=tun, n_octaves=6, fmin=librosa.note_to_hz('C1'))
    np.savez(O/'cache.npz', chroma=ch, sr=sr, hop=hop, tuning=tun)
    print('tuning', tun, ch.shape)
KP_MAJ = np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88])
KP_MIN = np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
def avainprofiilit():
    P = []; lab = []
    for k in range(12):
        P.append(np.roll(KP_MAJ, k)); lab.append(NAMES[k]+'-duuri')
    for k in range(12):
        P.append(np.roll(KP_MIN, k)); lab.append(NAMES[k].lower()+'-molli')
    return np.array(P), lab
def savellaji(ch, fs, win=8.0, step=2.0):
    P, lab = avainprofiilit(); Pz = (P-P.mean(1,keepdims=True)); Pz/=np.linalg.norm(Pz,axis=1,keepdims=True)
    T = ch.shape[1]/fs; ts = np.arange(win/2, T-win/2+1e-9, step); out = []
    for t in ts:
        i0, i1 = int((t-win/2)*fs), int((t+win/2)*fs)
        v = ch[:, i0:i1].mean(1); v = v-v.mean(); v/= (np.linalg.norm(v)+1e-9)
        c = Pz@v; out.append(c)
    return ts, np.array(out), lab
def mmss(t): return f'{int(t//60)}:{t%60:04.1f}'
if __name__ == '__main__':
    st = sys.argv[1]
    if st == 'piirteet': piirteet()

    if st == 'tulosta':
        m,a,ix = ohjaus(); c = np.load(O/'cache.npz'); fs = float(c['sr'])/int(c['hop'])
        ts, cor, lab = savellaji(c['chroma'], fs)
        E = a[:, ix['orkesteri_aanekkyys']]; tk = a[:, ix['taso']]
        print('t   | aan(1s) taso kirk matala | paras avain (r) | e-molli  c-molli E-duuri')
        for t, r in zip(ts, cor):
            j = np.argsort(r)[::-1][:3]
            f = int(t*30); w = slice(max(f-120,0), f+120)
            print(f'{mmss(t)} | {E[w].mean():.2f} {tk[w].mean():.2f} {a[w,ix["kirkkaus"]].mean():.2f} {a[w,ix["matala"]].mean():.2f} | '+', '.join(f'{lab[k]} {r[k]:.2f}' for k in j)+f' | {r[lab.index("e-molli")]:.2f} {r[lab.index("c-molli")]:.2f} {r[lab.index("E-duuri")]:.2f}')

def chroma_s(ch, fs, dt=0.5):
    n = int(ch.shape[1]/fs/dt); out = np.zeros((n,12))
    for i in range(n):
        v = ch[:, int(i*dt*fs):int((i+1)*dt*fs)].mean(1); out[i] = v
    return out
def seq_corr(C, a, b, dt=0.5, shifts=range(12)):
    """template C[a:b] vs all positions; palauttaa (n_pos, 12 siirtoa) korrelaatiot"""
    i0, i1 = int(a/dt), int(b/dt); L = i1-i0; T = C[i0:i1]
    def norm(X): X = X-X.mean(); return X/(np.linalg.norm(X)+1e-9)
    n = C.shape[0]-L+1; out = np.zeros((n, 12))
    for k in shifts:
        Tk = norm(np.roll(T, k, axis=1))
        for j in range(n):
            out[j,k] = (norm(C[j:j+L])*Tk).sum()
    return out
def huiput_lista(x, dt, thr, sep):
    pk,_ = sg.find_peaks(x, height=thr, distance=int(sep/dt)); return pk
if __name__ == '__main__' and sys.argv[1] == 'tema':
    c = np.load(O/'cache.npz'); fs = float(c['sr'])/int(c['hop']); C = chroma_s(c['chroma'], fs)
    a, b = float(sys.argv[2]), float(sys.argv[3])
    r = seq_corr(C, a, b); mx = r.max(1); k = r.argmax(1)
    pk = huiput_lista(mx, 0.5, 0.5, 12)
    print('template', a, b)
    for j in pk: print(mmss(j*0.5), f'{mx[j]:.2f}', 'siirto', NAMES[k[j]], f'(0-siirto {r[j,0]:.2f})')

def ssm(C, L=16):
    n = C.shape[0]-L+1
    nz = lambda v: (v-v.mean())/(np.linalg.norm(v-v.mean())+1e-9)
    X = np.array([nz(C[j:j+L].ravel()) for j in range(n)])
    return X@X.T
if __name__ == '__main__' and sys.argv[1] == 'ssm':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    c = np.load(O/'cache.npz'); fs = float(c['sr'])/int(c['hop']); C = chroma_s(c['chroma'], fs)
    S = ssm(C, 16); fig, ax = plt.subplots(figsize=(11,11))
    ax.imshow(S, origin='lower', extent=[0,S.shape[0]*0.5/60]*2, cmap='magma', vmin=0.2, vmax=1)
    ax.set_xticks(range(0,14)); ax.set_yticks(range(0,14)); ax.grid(alpha=.2)
    fig.savefig(sys.argv[2], dpi=80)

def novelty(S, K=12):
    g = np.outer(np.r_[-np.ones(K), np.ones(K)], np.r_[-np.ones(K), np.ones(K)]) * 0
    k = np.r_[-np.ones(K), np.ones(K)]; g = np.outer(k, k)*np.sign(np.outer(k, k)) * 0
    # tarkistuslautaskernel: +1 samassa lohkossa, -1 ristiin
    sgn = np.sign(k); g = np.outer(sgn, sgn)
    n = S.shape[0]; nv = np.zeros(n)
    for i in range(K, n-K): nv[i] = (S[i-K:i+K, i-K:i+K]*g).sum()
    return nv/ (2*K)**2
if __name__ == '__main__' and sys.argv[1] == 'nov':
    c = np.load(O/'cache.npz'); fs = float(c['sr'])/int(c['hop']); C = chroma_s(c['chroma'], fs)
    S = ssm(C, 8); nv = novelty(S, 12); pk = huiput_lista(nv, 0.5, nv.max()*0.25, 8)
    for j in pk: print(mmss(j*0.5+4), f'{nv[j]:.2f}')
if __name__ == '__main__' and sys.argv[1] == 'dtw':
    c = np.load(O/'cache.npz'); fs = float(c['sr'])/int(c['hop']); C = chroma_s(c['chroma'], fs, 1.0)
    nz = lambda X: (X-X.mean(1,keepdims=True))/(np.linalg.norm(X-X.mean(1,keepdims=True),axis=1,keepdims=True)+1e-9)
    X = nz(C[0:190]).T; Y = nz(C[400:640]).T
    D, wp = librosa.sequence.dtw(X=X, Y=Y, subseq=True, metric='cosine')
    wp = wp[::-1]
    print('alku', wp[0], 'loppu', wp[-1])
    for i0,j0 in wp[::12]: print(f'ekspositio {mmss(i0)} -> kertaus {mmss(j0+400)}  kos.etaisyys {1-0:.0f}')

if __name__ == '__main__' and sys.argv[1] == 'tema2':
    c = np.load(O/'cache.npz'); fs = float(c['sr'])/int(c['hop']); C = chroma_s(c['chroma'], fs)
    for a, b in [(26,36),(36,46),(46,56),(26,41)]:
        r = seq_corr(C, a, b); mx = r.max(1); k = r.argmax(1)
        pk = huiput_lista(mx, 0.5, 0.6, 8)
        print('template', a, b, ' | '.join(f'{mmss(j*0.5)} {mx[j]:.2f} s={NAMES[k[j]]}' for j in pk if j*0.5 > 60))
if __name__ == '__main__' and sys.argv[1] == 'terssi':
    c = np.load(O/'cache.npz'); fs = float(c['sr'])/int(c['hop']); ch = c['chroma']
    for a, b in [(0,26),(28,60),(388,412),(412,440),(440,470),(680,700),(700,720),(722,740),(750,774)]:
        v = ch[:, int(a*fs):int(b*fs)].mean(1); v/=v.max()
        print(f'{mmss(a)}-{mmss(b)}', ' '.join(f'{NAMES[i]}:{v[i]:.2f}' for i in range(12)), '| G/Gis', f'{v[7]:.2f}/{v[8]:.2f}')

if __name__ == '__main__' and sys.argv[1] == 'intra':
    c = np.load(O/'cache.npz'); fs = float(c['sr'])/int(c['hop']); C = chroma_s(c['chroma'], fs)
    r = seq_corr(C, 30, 40); mx = r.max(1); k = r.argmax(1)
    pk = huiput_lista(mx, 0.5, 0.4, 6)
    print(' | '.join(f'{mmss(j*0.5)} {mx[j]:.2f} s={NAMES[k[j]]}' for j in pk if j*0.5<190))

# ---------------- lopputuotokset ----------------
LEVYTYS = "Spano / Atlanta SO 2006 (build/kullervo1/soundtrack.wav, 774,19 s = 12:54)"
# (id, nimi, alku, loppu, luonne, varmuus, peruste)
JAKSOT = [
 ("alku", "Alku (jousikuvio, nousu hiljaisuudesta)", 0.0, 29.6, "Hiljaisuudesta nouseva, e-pedaalin ja kvintin varaan rakentuva alku; huipentuu fermaattiin ennen teemaa", "mitattu",
  "Paisutus 0:02,3-0:29,6 +15,5 dB (taso 0,48->0,78); pitkät sävelet E2 ja G3 heti alussa; terssi G>Gis (e-molli). Soitin (jouset): kirjallisuuden mukaan."),
 ("paateema", "Pääteema (e-molli)", 29.6, 72.0, "Eteenpäin kantava, voimakas; e-molli kääntyy a-molliin", "mitattu",
  "Fermaatti 0:30,6, isku 0:30,4 (0,83); taso 0,72-0,83; e-molli 0,90 (0:40), a-molli 0:48-1:08. Sama chroma-kuvio palaa 7:18 (r=0,86-0,89, ei transponointia). Klarinetit+käyrätorvet: kirjallisuuden mukaan. Teeman toistoa jousilla/valoistumista ei löydy chromasta (sisäinen korrelaatio <=0,47); kirkkaus 0,33-0,41, ei selvää kirkastumista."),
 ("siirtyma1", "Siirtymä sivuteemaan (nousu ja romahdus)", 72.0, 88.9, "Sävellaji irtoaa e-mollista (H-duuri, as-molli, es-molli); nousu 0,77:ään, sitten äkillinen pudotus", "mitattu",
  "Paisutus 1:15,7-1:26,5 +6,6 dB; pudotus 1:28,9 -18,1 dB (0,72->0,37); sävellaji 1:12-1:24 H-duuri/as-molli/es-molli."),
 ("sivuteema", "Sivuteema (hiljainen, mietteliäs)", 88.9, 116.0, "Hiljainen, harva ja tumma; vaimenee ekspositionin hiljaisimpaan kohtaan", "todennäköinen",
  "Taso 0,24-0,54; sävellaji cis-duuri 0,84 (1:44), b-molli 0,82; hiipuminen 1:47,2-1:55,4 -18,4 dB; hiljaisuus 1:58,9. Käyrätorvi (soitin): kirjallisuuden mukaan, ei varmistettavissa. Nimi ja raja perustuvat dynamiikkaan, ei teeman tunnistukseen."),
 ("siirtyma2", "Siirtymä ja jatkokehittely (nousu)", 116.0, 162.0, "Räjähtävä sointu hiljaisuuden jälkeen, sitten vaihteleva ja kasvava", "todennäköinen",
  "Isku 1:59,8 (1,0) 0,6 s hiljaisuuden jälkeen; paisutus +12,2 dB; sävellajit Cis/Fis, lyhyt e-molli 2:20-2:28, cis-molli 2:32-2:40. Ylinouseva kvartti: ei löytynyt mittauksella."),
 ("paatos", "Päätösryhmä (huippu, H-/Fis-duuri)", 162.0, 189.0, "Suuri nousu ekspositionin huippuun ja pudotus", "mitattu",
  "Paisutus 2:42,1-2:54,6 +14,2 dB, taso 0,89 (2:56); sävellaji Fis-duuri 0,87 / H-duuri 0,85 (dominanttialue); hiipuminen 2:59,8-3:09,8 -22,8 dB; pudotus 3:08,9."),
 ("keh_a", "Kehittely 1: hiljainen alku", 189.0, 224.0, "Hiljainen, sävellajiltaan häilyvä (ei selvää keskusta)", "mitattu",
  "Taso 0,33-0,55; paras avain-korrelaatio matala (0,45-0,59); Fis-duuri/h-molli/H-duuri vaihtelee. Brucknermaisuus: ei mitattavissa."),
 ("keh_b", "Kehittely 2: tummat sävellajit (es-molli)", 224.0, 268.0, "Tumma, hiljainen; es-molli ja b-molli", "mitattu",
  "es-molli r=0,78-0,95 (3:44-4:24), b-molli 0,75 (4:16-4:20); taso 0,33-0,59; paisutus 3:59,0-4:07,7 +8,8 dB."),
 ("keh_c", "Kehittely 3: fis-molli, nousu", 268.0, 302.0, "Nousu hiljaisuudesta fis-mollissa", "mitattu",
  "fis-molli r=0,93 (4:40-4:44); paisutus 4:31,0-4:47,5 +13,7 dB hiljaisuudesta (taso 0,48->0,74)."),
 ("keh_d", "Kehittely 4: g-molli ja c-molli", 302.0, 330.0, "Tumma, painava; c-molli selvimmillään 5:16-5:24", "mitattu",
  "c-molli r=0,87 (5:16) ja 0,95 (5:20); 5:08 g-molli, 5:24-5:28 As-duuri/c-molli; taso 0,56-0,66."),
 ("keh_e", "Kehittely 5: G-duuri, suuri nousu", 330.0, 388.0, "Kasvava, voimakas; laskevat pyyhkäisyt, päättyy kovaan iskuun", "mitattu",
  "G-duuri r=0,78-0,84 (5:32-6:24); pyyhkäisyt alas 5:42,6 ja 5:51,0; paisutus 6:08,7-6:15,0 +12,4 dB, taso 0,93 (6:16); isku 6:28,0 (1,0)."),
 ("keh_f", "Kehittelyn loppu: pitkä E-duurisointu", 388.0, 413.0, "Hiljenevä, paikallaan pysyvä E-duuri-pedaali, tiheät matalat iskut (pizz/rumpu-tyyppiset)", "mitattu",
  "Gis 0,53 > G 0,23 -> duuri; E-duuri r=0,68-0,83 (6:32-6:52); pitkä H3 6:28,7-6:45,7 (17 s), E3 6:32,8-6:40,5, E5 6:45,8-6:52,2; hiipuminen 6:20,8-6:40,6 -21 dB; taso 0,47-0,64. Pizzicato-tulkinta: luokittelu pizz/harppu ja matalat iskut, ei varmistettavissa."),
 ("paluu", "Paluuvalmistelu (nousu teemaan)", 413.0, 437.8, "Paisuva, harmonisesti vaeltava (cis-molli, H-duuri, h-molli) kohti e-mollia", "mitattu",
  "Paisutus 6:44,7-7:09,4 +9,0 dB ja 7:13,2-7:17,2 +8,7 dB; cis-molli 0,95 (6:56), H-duuri 0,89 (7:04), h-molli 0,83 (7:08); vastaa alun nousua (huippu 0:29,6 <-> 7:17,2, siirto 6:47,6)."),
 ("kertaus_a", "Kertaus: pääteema (e-molli -> a-molli)", 437.8, 484.0, "Teema palaa tutti-voimalla; huippu 7:47-7:56 (0,92)", "mitattu",
  "Isku 7:17,8 (0,92); chroma-sormenjälki 0:36-0:56 palaa 7:23-7:33 r=0,89/0,87; e-molli 0,89 (7:28), a-molli 0,81 (7:48); paisutus 7:44,7-7:47,8 +9,3 dB, isku 7:47,5 (1,0, luokka rumpu). Vaskit+puhaltimet: kirjallisuuden mukaan, ei varmistettavissa; osan voimakkain kohta tämä ei ole (ks. kooda)."),
 ("kertaus_b", "Kertaus: harmoninen vaellus, jatko", 484.0, 536.0, "Kuvio hellittää (taso 0,59-0,72), fis-molli ja h-molli; tempo hidastuu 8:28-8:52", "todennäköinen",
  "Taso putoaa 0,92->0,59 (7:56-8:08); fis-molli 0,70-0,72 (8:12-8:40); hidastus 8:28,4-8:52,0 (95,6->88 bpm); chroma ei enää vastaa ekspositiota. Sivuteeman paluuta ei voi osoittaa."),
 ("kertaus_c", "Kertaus: päätösryhmä, B-pedaali ja huipennus", 536.0, 614.9, "Pitkä, kova H-pedaali; nousu osan toiseksi voimakkaimpaan kohtaan, sitten romahdus", "mitattu",
  "H-duuri/h-molli r=0,63-0,88 (9:00-10:20); taso 0,80-0,97; paisutus 9:41,0-10:05,7 +11,4 dB, taso 0,98 (10:08), iskut 1,0 10:04,6-10:13,0, pyyhkäisy ylös 10:07,6; pudotus 10:14,9 -19,5 dB. Vastaa ekspositionin päätösryhmää (3:09,8 <-> 10:14,9)."),
 ("kooda_a", "Kooda 1: hiipuminen hiljaisuuteen", 614.9, 672.7, "Hiipuva, tyhjä; lähes täysi hiljaisuus 11:08,9-11:12,7", "mitattu",
  "Taso 0,57->0,05; hiipuminen 10:47,1-11:07,4 -23,1 dB; hiljaisuudet 11:08,9, 11:10,6, 11:12,1; sävellaji H-duuri/es-molli epäselvä."),
 ("kooda_b", "Kooda 2: e-molli fortissimo (osan huippu)", 672.7, 711.0, "Osan voimakkain kohta; e-molli tutti", "mitattu",
  "Paisutus 11:12,5-11:14,9 +24,1 dB (0,48->0,94); taso maksimi 0,996 (11:17,9); e-molli r=0,82 (11:16), 0,85 (11:44); pyyhkäisyt 11:25,9, 11:40,4, 11:48,2. Pääteeman paluuta chroma ei tue (transponoitu 0,56 vain). Soittimet: ei varmistettavissa."),
 ("kooda_c", "Kooda 3: F-duurisointu ja romahdus", 711.0, 722.4, "F-duurisointu, äkillinen romahdus", "mitattu",
  "F-duuri r=0,67-0,68 (11:52-11:56), F-sävel voimakkain 11:40-12:00; hiipuminen 11:48,8-12:02,4 -40,3 dB; pudotus 12:00,2 (0,89->0,55)."),
 ("loppu", "Loppu (hiljainen, H/e)", 722.4, 774.19, "Hiljainen, harva; Fis4 pitkänä, e-molli/H-pedaali, katoaa hiljaisuuteen", "mitattu",
  "Taso 0,05-0,43; e-molli 0,62-0,77 / H-duuri 0,71-0,82; pitkät Fis4 12:05,0-12:11,0 ja 12:15,6-12:20,9; hiipuminen 12:41,9-12:47,3 -17,6 dB; hiljaisuudet 12:32,0 (1,9 s), 12:49,0 (2,9 s)."),
]
TAPAHTUMAT = [
 ("t01", 29.6, "pitkä crescendo", "Alun nousu hiljaisuudesta (0:02,3-0:29,6, +15,5 dB, taso 0,48->0,78) ja fermaatti 0:30,6 ennen teemaa", "mitattu", "paisutukset, fermaatit"),
 ("t02", 88.9, "pudotus", "Äkillinen pudotus 18,1 dB (0,72->0,37): teema/siirtymä -> hiljainen sivuteema", "mitattu", "pudotukset"),
 ("t03", 115.4, "hiipuminen", "Hiipuminen 1:47,2-1:55,4 (-18,4 dB) ekspositionin hiljaisimpaan kohtaan", "mitattu", "hiipumiset, taso 0,24 (1:56)"),
 ("t04", 119.8, "suuri isku", "Sointuisku (voima 1,0) 0,6 s hiljaisuuden jälkeen (1:58,9); tulee kaikissa kaistoissa", "mitattu", "aksentit, hiljaisuudet, sisaantulot 119,77"),
 ("t05", 174.6, "pitkä crescendo", "Päätösryhmän nousu 2:42,1-2:54,6 (+14,2 dB) ekspositionin huippuun 0,89", "mitattu", "paisutukset"),
 ("t06", 188.9, "pudotus", "Ekspositionin loppu: hiipuminen 2:59,8-3:09,8 (-22,8 dB), pudotus 3:08,9 (-17,9 dB)", "mitattu", "hiipumiset, pudotukset"),
 ("t07", 287.5, "pitkä crescendo", "Nousu hiljaisuudesta fis-mollissa 4:31,0-4:47,5 (+13,7 dB)", "mitattu", "paisutukset"),
 ("t08", 320.0, "sävellajin käännekohta", "c-mollin selvin kohta (r=0,95, 5:20); jakso 5:14-5:28", "mitattu", "sävellajiikkunat 8 s/2 s"),
 ("t09", 376.0, "pitkä crescendo", "Nousu 6:08,7-6:15,0 (+12,4 dB) huippuun 0,93 (6:16); isku 6:28,0 (1,0) katkaisee", "mitattu", "paisutukset, aksentit"),
 ("t10", 388.7, "pitkä sointu", "E-duuri-pedaali: H3 6:28,7-6:45,7 (17 s), E3 6:32,8-6:40,5, E5 6:45,8-6:52,2; Gis>G (duuri)", "mitattu", "pitkat, chroma"),
 ("t11", 437.8, "teeman paluu", "Pääteeman paluu (isku 0,92); chroma-sormenjälki r=0,86-0,89 samassa sävellajissa", "mitattu", "liukuva korrelaatio, DTW"),
 ("t12", 467.5, "suuri isku", "Isku 7:47,5 (1,0, luokka rumpu) ja crescendo 7:44,7-7:47,8 (+9,3 dB) kertauksen teeman huipulle 0,92", "todennäköinen", "aksentit, paisutukset; patarumpu-tulkinta luokittelusta"),
 ("t13", 605.7, "pitkä crescendo", "Huipennus 9:41,0-10:05,7 (+11,4 dB) tasolle 0,98; maksimi-iskut 10:04,6-10:13,0", "mitattu", "paisutukset, huiput 606,1"),
 ("t14", 614.9, "pudotus", "Pudotus 19,5 dB (0,83->0,46) huipennuksesta; vastaa ekspositionin 3:08,9", "mitattu", "pudotukset"),
 ("t15", 668.9, "hiljaisuus", "Hiipuminen 10:47,1-11:07,4 (-23,1 dB) lähes täyteen hiljaisuuteen 11:08,9-11:12,7 (taso 0,05)", "mitattu", "hiipumiset, hiljaisuudet, sisaantulot 672,73"),
 ("t16", 677.9, "suuri isku / huippu", "Nousu 11:12,5-11:14,9 hiljaisuudesta +24,1 dB; osan taso-maksimi 0,996 (11:17,9)", "mitattu", "paisutukset, huiput"),
 ("t17", 722.4, "pudotus", "F-duurisointu ja romahdus: hiipuminen 11:48,8-12:02,4 (-40,3 dB)", "mitattu", "hiipumiset, pudotukset 720,21"),
 ("t18", 769.0, "hiljaisuus", "Loppu: hiipuminen 12:41,9-12:47,3 (-17,6 dB), hiljaisuudet 12:49,0 ja 12:51,9", "mitattu", "hiipumiset, hiljaisuudet"),
]
SHORT = ['Alku','Pääteema','Siirtymä','Sivuteema','Siirtymä 2','Päätösryhmä','Keh. 1 hiljainen','Keh. 2 es-molli','Keh. 3 fis-molli','Keh. 4 c-molli','Keh. 5 G-duuri','Keh. loppu E-duuri','Paluuvalmistelu','Kertaus: teema','Kertaus: vaellus','Kertaus: huipennus','Kooda 1 hiipuu','Kooda 2 e-molli ff','Kooda 3 F-duuri','Loppu']
def smooth(x, n): return nd.uniform_filter1d(x, n, mode='nearest')
def valmis():
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, colorsys
    from matplotlib.patches import Rectangle
    m, a, ix = ohjaus(); c = np.load(O/'cache.npz'); fs = float(c['sr'])/int(c['hop']); ch = c['chroma']
    T = m['kesto_s']; t30 = np.arange(a.shape[0])/30
    E = a[:, ix['orkesteri_aanekkyys']]; E1 = smooth(E, 30); E10 = smooth(E, 300)
    P, lab = avainprofiilit(); Pz = P-P.mean(1,keepdims=True); Pz/=np.linalg.norm(Pz,axis=1,keepdims=True)
    def key_of(v):
        v = v-v.mean(); v = v/(np.linalg.norm(v)+1e-9); r = Pz@v; j = np.argsort(r)[::-1]; return j, r
    out_j = []
    for (id_, nimi, a0, b0, lu, va, pe) in JAKSOT:
        v = ch[:, int(a0*fs):int(b0*fs)].mean(1); j, r = key_of(v)
        i0, i1 = int(a0*30), min(int(b0*30), len(E))
        ka = float(E[i0:i1].mean())
        sv = f'{lab[j[0]]} (r={r[j[0]]:.2f}); toinen {lab[j[1]]} ({r[j[1]]:.2f})'
        out_j.append(dict(id=id_, nimi=nimi, alku_s=round(a0,1), loppu_s=round(b0,1), savellaji_mitattu=sv, taso_ka=round(ka,2), luonne=lu, varmuus=va, peruste=pe))
    out_t = [dict(id=i, aika_s=round(t,1), laji=l, kuvaus=k, varmuus=v, peruste=p) for (i,t,l,k,v,p) in TAPAHTUMAT]
    json.dump(dict(levytys=LEVYTYS, jaksot=out_j, tapahtumat=out_t), open(R/'annotations/ankkurit_kullervo1.json','w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for j in out_j: print(f"{mmss(j['alku_s'])}-{mmss(j['loppu_s'])} {j['id']:10s} taso {j['taso_ka']:.2f} {j['savellaji_mitattu']}")
    Cs = chroma_s(ch, fs)
    r = seq_corr(Cs, 36, 56); r0 = r[:,0]; rm = r.max(1); tt = (np.arange(len(r0))*0.5)+10
    ts, cor, labk = savellaji(ch, fs)
    fig = plt.figure(figsize=(24,12), dpi=100)
    gs = fig.add_gridspec(4, 1, height_ratios=[3.2,0.9,1.8,1.6], hspace=0.12, left=0.06, right=0.985, top=0.84, bottom=0.07)
    axs = [fig.add_subplot(gs[i]) for i in range(4)]
    for ax in axs[1:]: ax.sharex(axs[0])
    ax = axs[0]; ax.plot(t30, E, color='#c9d3e6', lw=0.5, label='äänekkyys (ruutu)')
    ax.plot(t30, E1, color='#3b6fb6', lw=1.1, label='1 s tasoitus'); ax.plot(t30, E10, color='#d1495b', lw=2.2, label='10 s tasoitus')
    ax.set_ylabel('äänekkyys 0..1'); ax.set_ylim(0,1.02); ax.legend(loc='lower right', ncol=3, fontsize=9); ax.grid(alpha=.25)
    ax = axs[1]; ax.set_ylim(0,1); ax.set_yticks([])
    cols = {}
    for k in range(24):
        hue = (((k % 12)*7) % 12)/12
        cols[k] = colorsys.hls_to_rgb(hue, 0.75 if k < 12 else 0.42, 0.55)
    step = ts[1]-ts[0]; runs = []
    for t, rr in zip(ts, cor):
        k = int(np.argmax(rr)); ax.add_patch(Rectangle((t-step/2, 0), step, 1, color=cols[k], lw=0))
        if runs and runs[-1][0] == k and abs(runs[-1][2]-(t-step/2)) < 1e-6: runs[-1][2] = t+step/2
        else: runs.append([k, t-step/2, t+step/2])
    for k, s0, s1 in runs:
        if s1-s0 >= 8: ax.text((s0+s1)/2, 0.5, labk[k].replace('-duuri','').replace('-molli','m'), ha='center', va='center', fontsize=7.5, color='black')
    ax.set_ylabel('sävellaji (8 s)\nvaalea=duuri\ntumma=molli', rotation=0, ha='right', va='center', fontsize=9)
    ax = axs[2]; ax.plot(tt, rm, color='#999999', lw=0.8, label='teeman (0:36-0:56) samankaltaisuus, paras transponointi (aika = ikkunan keskikohta)')
    ax.plot(tt, r0, color='#1a7f37', lw=1.6, label='sama sävellajissa (siirto 0)'); ax.axhline(0.8, color='#1a7f37', ls=':', lw=0.8)
    ax.set_ylim(-0.4, 1.02); ax.set_ylabel('teema'); ax.legend(loc='upper center', fontsize=9, ncol=2); ax.grid(alpha=.25)
    ax = axs[3]; names = ['matala','keski_matala','keski','korkea','kirkas']; nf = int(T)
    Bm = np.array([[a[i*30:(i+1)*30, ix[n]].mean() for i in range(nf)] for n in names])
    ax.imshow(Bm, aspect='auto', origin='lower', extent=[0,nf,0,5], cmap='viridis', vmin=0, vmax=1, interpolation='nearest')
    ax.set_yticks(np.arange(5)+0.5); ax.set_yticklabels(['20-150','150-500','0,5-2k','2-6k','6-20k Hz'], fontsize=9); ax.set_ylabel('kaistat')
    ax.set_xlim(0, T)
    tk = np.arange(0, T, 60); ax.set_xticks(tk); ax.set_xticklabels([f'{int(x//60)}:{int(x%60):02d}' for x in tk])
    for ax in axs[:3]: plt.setp(ax.get_xticklabels(), visible=False)
    for n, (id_, nimi, a0, b0, *_ ) in enumerate(JAKSOT):
        for ax in axs: ax.axvline(a0, color='k', lw=0.8, ls='--', alpha=0.7)
        axs[0].annotate(f'{mmss(a0)[:-2]} {SHORT[n]}', xy=(a0, 1.0), xycoords=('data','axes fraction'), xytext=(2, 3), textcoords='offset points', rotation=70, ha='left', va='bottom', fontsize=8.5)
    fig.suptitle('Sibelius: Kullervo op. 7, I osa - mitatut muotojaksot (Spano / Atlanta SO 2006)', fontsize=15, y=0.995)
    fig.savefig(O/'kartta.png'); print('kartta ok')
    pk,_ = sg.find_peaks(E10, prominence=0.1, distance=300); vl,_ = sg.find_peaks(-E10, prominence=0.1, distance=300)
    print('huiput(10s)', [(mmss(t30[i]), round(float(E10[i]),2)) for i in pk]); print('suvannot(10s)', [(mmss(t30[i]), round(float(E10[i]),2)) for i in vl])
if __name__ == '__main__' and sys.argv[1] == 'valmis': valmis()
