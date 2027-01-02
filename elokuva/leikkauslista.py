"""Versio 8, "Tule kotiin": julkaistu elokuva otos otokselta, ja muutokset vain siellä, missä katsoja putosi kärryiltä. Mitä kukin kohta kertoo: docs/kasikirjoitus.md. Ajot: leikkaus.py"""
from leikkausapu import *

KESA = lambda t: (1.05, .10, 1.05)


def lause(a, b, suomi, englanti, y=.80):
    return teksti(a, b, KU.lause(suomi, englanti, y), 1.25)


def otos(alku, n, **k):
    return Pala(alku, n, **k)


# ---------- 1. ilmoitus, järvi ja laituri: kuka hän on, mitä hän haluaa, miksi ei pääse ----------
al, kl, ok, la, ob = T("alku"), T("teema_klarinetti"), T("teema_oktaavi"), T("klarinetti_laskee"), T("teema_oboet")
vaihda(NOLLA, al, [otos(NOLLA, "t02", syy="kadonnut poika, koti ja avain kaulassa")])
paalle("a01", teksti(al + .35, kl - .95, KU.kaksi_rivia("Kun Kullervo oli kahdeksan, hän lähti peuran perään", "metsään eikä löytänyt kotiin.", "When Kullervo was eight, he followed a deer", "into the forest and never found his way home.", .58), 1.25),
       teksti(kl - .90, tahti(7) - .15, KU.kaksi_rivia("Hän kasvoi vieraiden luona.", "Kaksitoista vuotta myöhemmin…", "He grew up among strangers.", "Twelve years later…", .58), 1.25))
vaihda(tahti(7), A("a02"), [otos(tahti(7), "t03", syy="hän on löytänyt ilmoituksen, ja poika kuvassa on hän"), otos(tahti(8.5), "t02b", kohta=A("t02b") + 1.5, syy="TULE KOTIIN. Isä ja äiti odottavat."),
                            otos(la, "a01", kohta=la, syy="siksi hän menee laiturin päähän: kamera tulee järven yli hänen luokseen")])
ko, ta = A("a02b"), tahti(17)
vaihda(ko, ta, [otos(ko, "t04", syy="mitä hän katsoo: koti on järven toisella puolella, ikkunassa on valo")])
vaihda(ta, A("a02c"), [otos(ta, "a02b", kohta=ta, rajaus=((.27, .31, .46), (0, 0, 1.0)), paalle=(valo("a02b", koko=1.3),), syy="välissä on jää, ja se halkeaa hänen edestään")])

# ---------- 2. järven ympäri ----------
for n in ("a03", "a07"):
    paalle(n, valo(n, koko=1.2))
paalle("a08", valo("a08", koko=.9))
vaihda(A("a07"), A("a08"), [otos(A("a07"), "a07", rajaus=((.17, .13, .46), (0, 0, 1.0)), paalle=(valo("a07", koko=1.2),), syy="läheltä: hän katsoo järven yli")])
vaihda(A("a06b"), A("a07"), [otos(A("a06b"), "a08", kohta=A("a08") + 3.2, rajaus=((.0, .17, .47), (.015, .165, .45)), paalle=(valo("a08", koko=.9),), syy="mihin hän katsoo: valo on yhä järven takana")])
# alkutekstit pääteeman fraaseilla; huipulla elokuvan nimi
paalle("a03", teksti(tahti(24), tahti(27) - .35, KU.nimet("KALEVALA", "vuonna 2027 / in the year 2027", .945, "o", .255, "Kullervon tarina / The story of Kullervo"), 1.1, .6))
paalle("a04", teksti(tahti(27) + .35, tahti(30) - .45, KU.nimet("JEAN SIBELIUS", "Kullervo, op. 7", .055, "v", .25, "Musiikki / Music"), 1.1, .6))
paalle("a05", teksti(tahti(30) + .15, tahti(32) - .25, KU.nimet("BOURNEMOUTH SYMPHONY ORCHESTRA", "Paavo Berglund, 1970", .055, "v", .15, None, .048, .12), 1.1, .45))
paalle("a07", teksti(tahti(37) + .8, tahti(41), KU.nimet("NIKO KILPI", "", .945, "o", .25, "Idea ja ohjaus / Idea and direction"), 1.1, .6))
paalle("a08", teksti(T("teema_huippu"), T("huippu_laskee") + .9, (("TULE KOTIIN", "segoeui.ttf", .135, .175, .34), ("COME HOME", "segoeui.ttf", .060, .300, .40)), 1.0, .7))
paalle("s02", valo("s02", lambda t: KU.s01(t, T("silta") + 1.2, T("silta") + 2.4), 1.5, 0))                # kartalla sama valo jää taakse: hän ajaa kotoa poispäin

# ---------- 3. metsä: sama virhe kuin pienenä ----------
for n in ("m09", "m09b", "m09c"):
    savy(n, lambda t: (.92, -.10, .95))                                                          # iskun jälkeen kulta on poissa
if "t09" in O:
    vaihda(A("m10"), A("m11"), [otos(A("m10"), "m10", kohta=A("m10") + 2.3, syy="hän nostaa katseensa"), otos(A("t09"), "t09", syy="yksi jäi ja katsoo häntä")])
if "t06" in O:
    vaihda(A("m09c"), A("m10"), [otos(A("m09c"), "t06", savy=lambda t: (.92, -.10, .95), syy="pyörä odottaa: matka kotiin jatkuisi tästä")])
pa = tahti(118) if "t05" in O else A("m12")
vaihda(A("m12"), A("m13"), ([otos(A("m12"), "t05", paalle=(lambda x, t: KU.rivi_esiin(x, .395, .615, .24, .05),), syy="hän muistaa rivin ilmoituksesta: lähti peuran perään metsään")] if "t05" in O else []) +
       [otos(pa, "m12", kohta=pa, rajaus=((.25, .30, .42), (0, 0, 1.0)), syy="ja lähtee silti sen perään")])
i0, i1 = T("fermaatti"), T("muisto_huilu")
for n in ("m18", "m19", "m19b", "m20", "m20b"):
    savy(n, lambda t: (1 - .62 * KU.s01(t, i0, i1), -.30 * KU.s01(t, i0, i1), 1.0))              # päivä loppuu kuva kuvalta ennen pysäkkiä

# ---------- 4. pysäkki: katsoja näkee kellon ja bussin ennen häntä ----------
NAYTTO, VALOT = (.50, .06, .46), (.04, .34, .42)
vaihda(A("y02"), A("y02b"), [otos(A("y02"), "y02", rajaus=((0, 0, 1.0), (.40, .26, .58)), syy="yö, pysäkki, hän odottaa bussia kotiin")])
vaihda(A("y06"), A("y07"), [otos(A("y06"), "y06", rajaus=((0, 0, 1.0), NAYTTO), syy="bussi tulee minuutin päästä, hän katsoo pöllöä")])
vaihda(T("hakkaus_2"), T("hakkaus_liukuu"), [otos(T("hakkaus_2"), "y06", kohta=A("y06") + 2.0, rajaus=NAYTTO, syy="minuutti kuluu")])
for a, b, k in ((T("kaanon_fis_2"), tahti(206) + .55, .0), (T("kaanon_fis_3"), tahti(212), 1.8)):
    vaihda(a, b, [otos(a, "y10", kohta=A("y10") + k, vauhti=.8, rajaus=VALOT, syy="bussin valot lähestyvät, hän ei näe")])
vaihda(A("y12"), A("y12b"), [otos(A("y12"), "y12", rajaus=((0, 0, 1.0), (.66, .22, .34)), syy="seuraava bussi vasta aamulla 06:50")])
vaihda(A("y12b"), A("y13"), [otos(A("y12b"), "y12b", rajaus=((0, 0, 1.0), (.22, .09, .54)), syy="hän ei jää odottamaan")])

# ---------- 5. penger: sama valo tien päässä, ja myrsky vie sen ----------
p1, p2 = T("purkaus_1"), T("purkaus_2")
pv = lambda t: (1 - .6 * KU.s01(t, p1, p1 + .5) * (1 - KU.s01(t, p1 + .9, p1 + 1.8))) * (1 - KU.s01(t, p2 + .1, p2 + 1.0))      # ensimmäinen puuska himmentää, toinen sammuttaa; huuto tulee vasta sen jälkeen
paalle("y15", valo("y15", pv, 2.6))
vaihda(A("y15b"), tahti(259), [otos(A("y15b"), "y15b", rajaus=((.37, .03, .42), (0, 0, 1.0)), syy="läheltä ja sitten kauas: hän on yksin")])

# ---------- 5. bussi: uni kodista ----------
paalle("p03b", valo("p03b", koko=lambda t: 1.3 + .9 * KU.s01(t, A("p03b"), B("p03b")), juova=0))            # nyt valo on edessä
vaihda(T("laajennus"), A("p04b"), [otos(T("laajennus"), "t14", kohta=B("t14") - (A("p04b") - T("laajennus")) * 1.2, vauhti=1.2, savy=KESA, syy="mitä hän toivoo: kesä ja avoin ovi")])

# ---------- 6. ovi: nimi, isän varjo, avain ja vaihdettu lukko ----------
na, lk = T("laulu_nousu"), T("laulu_kaantyy")
p6 = A("p06") + 8.6
vaihda(p6, A("p07b"), [otos(p6, "p07", kohta=A("p07")), otos(p6 + 2.6, "p07y", kohta=A("p07y")), otos(na - 1.9, "p07a", kohta=A("p07a"), syy="hän katsoo ovenpieltä"),
                       otos(na, "t15n", syy="siinä on hänen nimensä"), otos(A("t15a"), "t15a", syy="hän kaiversi sen pienenä, ja isä suuttui"),
                       otos(B("t15a"), "p07a", kohta=B("p07a") - (A("p07b") - B("t15a")), syy="nyt")])

# ---------- 7. ovikamera: miksi ovea ei avata ----------
KAS = np.array([(55, .605, .46, .12), (70, .593, .43, .13), (90, .578, .42, .15), (116, .512, .43, .16), (150, .50, .43, .165)])
_poika = Image.open(K.Path(__file__).resolve().parent.parent / "models" / "paperit" / "poika.png").convert("RGB")                # ladataan kokonaan heti: säikeet eivät saa avata samaa tiedostoa yhtä aikaa
ka, kh, kt = A("p09c") + 55 / 24, T("kaari_huippu"), T("kaari_tummuu")


def kamera(x, t):
    if not ka <= t < kt:
        return x
    f = (t - A("p09c")) * 24
    va = .6 * (t - ka) / .5 if t < ka + .5 else 1.0 + .9 * min(1, (t - ka - .5) / max(kh - ka - .5, .1)) if t < kh else 2.5
    return KU.ovikamera(x, t, _poika, tuple(float(np.interp(f, KAS[:, 0], KAS[:, k])) for k in (1, 2, 3)), va, kello=f"18.42.{7 + int(t - ka):02d}", siemen=int(f))


paalle("p09c", kamera)

# ---------- 8. uusi ilmoitus hiljaisuudessa viimeisen sävelen jälkeen ----------
if "t16" in O:
    e = A("t16")
    LOPPU = B("t16")
    vaihda(e, LOPPU, [otos(e, "t16", paalle=(lambda x, t: (x * (1 - KU.s01(t, e + 10.3, e + 11.4))).astype(np.uint8),), syy="he tajusivat, kuka hän oli")])
