// k08 "Kaamos" – versio 3 (käsikirjoitus v3 K08). Kirjasto: visual/kortti.js + kohtaukset/tunturi.js + kortti_esine.js.
// Alku (wow 1, pudotus_002): aurinko putoaa tunturin taakse SAMASTA kohdasta kuin K07:n lopussa (x 430, y 592), kaamoksen sininen laskee
// ylhäältä alas rintamana; hän seisoo laella (K07:n leveä asento, katse aurinkoon), vetää kortin rintaan. subito_f_006: ensimmäinen puuska
// REPII KORTIN hänen kädestään ja hän jahtaa sitä. Kolme teemakatkelmaa = kortti lentää kolmeen paikkaan kolmella eri liikkeellä:
//   huilu (f_006 -> f_007)  korkealla ilmassa, pyörii, laskeutuu kiven kylkeen;
//   oboe  (f_007 -> f_009)  laahaa maata pitkin kiveltä kiville (pyörii kuin suorakulmio kulmiltaan);
//   klarinetti (f_009)       painuu vaivaiskoivun oksiin.
// Katkelmien tarkkaa rajaa ei ole mitattu (aihe_E_1 on vasta 219 s); jako on puuskajärjestys. f_010 repii kortin koivusta ylös, tuuli lakkaa
// kuin seinään kahdesti (subito_p_003 ja subito_p_005): lumi ja lehdet pysähtyvät ilmaan ja putoavat. Torvien pidetty sointu (pitkat 219.93 ->):
// kortti leijuu paikallaan hänen kätensä yläpuolella. fermaatti_012: hän nappaa kortin ja puristaa sen rintaa vasten, kortti on rypyssä.
// Käyttö: visual/index.html?kohtaus=k08
//
// ANKKURITAULUKKO (CLAUDE.md 1; kolmas sarake = aikavakio / muoto). Soitinkanavat tässä jaksossa: puupuhaltimet 0.00-0.55 (huiput 217-219 s,
// 213 s 0.2), kayratorvet ~0 paitsi 205-209 s (0.1-0.57), jouset_arco vaihtelee 0.0-1.0 (193 s ja 197 s 1.0; 205-211 s ~0), muut_vasket 0.3-0.8
// (207-209, 217 s). Kanavat ovat heikkoja (kuunteluopas 6.5), joten jokainen tapahtuma on sidottu ensisijaisesti cueen.
//   -- viisi musiikkikerrosta (käsikirjoitus 3.4) --
//   1 PULSSI/rytmi: juoksun/kävelyn askeltahti      | kulkunopeus (waypointit cue-aikoihin), askel = kuljettu matka (D_juoksu 196 px, D_kavely 157 px) | juoksu f-cueissa, hiipiminen p-cueissa
//                   lumihiutaleet ja lehdet           | tuuli = orkesteri_aanekkyys (S.pehmea 0.3/1.2) x suunta (f_007 vaihtaa)          | vauhti 520 px/s tuulella 1
//                   tuulen suunta kääntyy             | subito_f_006 (oikealta) -> subito_f_007 (vasemmalta)                             | 0.5 s smoothstep
//   2 MELODIA: katse ja pää nousevat korkean kaistan mukana | korkea (S.pehmea 0.2/1.0)                                                  | 0.2 / 1.0 s
//                   kortin korkeus leijuessa          | korkea (sama pehmea), jäljellä pitkat 219.93 -> fermaatti_012                    | +-6 px
//   3 BASSO/maa: maan pinnan lumiliehu               | matala (S.pehmea 0.15/1.0), liike = tuulen integraali                            | kaistaleet y = laki + 6..36 px
//                   kortin kierto maata pitkin       | jouset_arco (S.pehmea) ei käytetty; vierintä kulkee matkan mukaan (ei vapaata kiertoa) | N pariton kierrosta
//   4 SOITIN: huilu = kortti ilmassa (pyörii)         | subito_f_006 -> subito_f_007 (huilu-lohko, kaaren korkeus 300 px)                | u^0.7 smoothstep
//             oboe = kortti laahaa maata pitkin       | subito_f_007 -> subito_f_008 -> cresc_aalto_016.loppu                            | u^0.8 / u^0.7
//             klarinetti = kortti koivuun             | subito_f_009 (+0.85 s lento)                                                     | u^0.6
//             puupuhaltimet = hänen kätensä väre      | puupuhaltimet (S.pehmea 0.1/0.6), kädenväre kurottaessa                          | amplitudi 0.04 rad
//             torvet = pidetty sointu, ei ääntä       | kayratorvet ~0 tässä: sido pitkat-hetkeen 219.93, ei omaa kanavaliikettä         | kortti leijuu
//   5 PIDETYT/sisääntulot: kortti leijuu kädessä      | pitkat 219.93 -> fermaatti_012.alku (torvien sointu)                             | nosto 0.45 s (A_025 -> p_005), pito
//                   viulut sisään = puolikuva kasvoista, kortin takapuoli | fermaatti_012 -> cresc_kaari_004                                 | kamera yksi hidas ajo (tL0+0.6 .. fermaatti_012+0.9)
//   -- yksittäiset --
//   aurinko jatkaa K07:n loppuasennosta (y 592, nopeus 0) jonon taakse | pudotus_002 -> subito_f_006 - 0.05          | smoothstep (ei pudotusta 0.45 s:ssa)
//   kamera: ensikuva = K07:n SAUMA.kamera (1093, 606, 1.75), suodin alkaa pudotus_002:sta | pudotus_002                  | tau 0.27 s
//   tuuli, lumi, hiutaleet, maan lumiliehu, varvut alkavat vähitellen | pudotus_002 -> subito_f_006 - 0.1     | smoothstep (tiheys x alkuR)
//   kiinteät esineet (koivu, kivet, varvut) väri = paletti (pal), ei kiinteää yöväriä | pudotus_002 -> subito_f_006 | sama yo-liuku
//   kaamoksen sininen rintama ylhäältä alas          | pudotus_002 -> subito_f_006                      | smoothstep ankkurien välissä
//   tähdet syttyvät rintaman takana, tuike           | rintama; kirkas (S.pehmea 0.1/0.8)               | -
//   tuuli pitää tauon (tyven alkaa)                  | fermaatti_011 (189.04-190.56)                    | tuuli 0 pitoajan
//   hän katsoo auringon putoamisen                   | pudotus_002                                      | pää alas 0.8 s
//   hän vetää kortin taskusta rintaan                | pudotus_002+0.4 -> subito_f_006                  | 1.0 s
//   puuska 1: kortti irtoaa kädestä, helma lyö       | subito_f_006                                     | ennakoi 0.12 / 1.0 s (gauss)
//   hän ojentaa käden perään, lähtee juoksuun        | subito_f_006 (+0.5 s)                            | nopeus jatkuva (pchip)
//   puuska 2: tuuli kääntyy, tukka lyö, kortti vierii| subito_f_007                                     | sama
//   hän kurottaa korttia kohti, se livahtaa ohi      | subito_f_007 +0.45 .. +1.3                       | 0.5 / 0.8 s
//   hän kääntyy (kierto kaanto-kanavalla, suunta vaihtuu frontaalissa) | subito_f_007 +1.15 .. +1.95            | 0.8 s
//   puuska 3: lumijuova irtoaa kivestä, kortti mukaan| subito_f_008                                     | lento 1.8 s, kortti -> cresc_aalto_016.loppu
//   hän kurottaa, kaatuu polvilleen ja nousee        | subito_f_008 +0.12 .. +2.6                       | 1.0 s alas, pito 0.6 s, 0.85 s ylös
//   tyven 1: tuuli laantuu, hän hiipii käsi ojossa   | subito_p_002 / dim_aalto_015 (199.2-202.6)       | S.isku nousu 0.3, lasku 1.6
//   puuska 4: vaivaiskoivu taipuu, lehdet irti       | subito_f_009; kortti lentää koivuun              | 1.5 s lento
//   puuska 5: askel horjahtaa, kortti irti koivusta  | subito_f_010 (kortti nousee -> subito_p_003)     | ennakoi 0.12 / 1.2 s
//   tuuli lakkaa seinään 1: lumi/lehdet pysähtyvät   | subito_p_003 (S.isku nousu 0.1, lasku 2.4)       | kortti putoaa pysähdyksestä
//   puuska 6: ruskanlehdet pyörteenä, kortti vierii  | subito_f_011 -> cresc_aalto_018.loppu            | 2.2 s
//   hän seuraa korttia: pää/katse = kortin korkeuskulma    | f_010 -> fermaatti ja kortin rata (V.seur, alipäästö 0.3 s)        | inertia 0.3 s
//   hän kävelee kortin perässä kohti 1475                | subito_f_010 +0.9 -> subito_p_003 (kortin seg8)                   | tasainen nopeus
//   hän kurottaa kun kortti ulottuvilla, laskee kun karkaa| kortin etäisyys kädestä (smooth 110..240 px)                      | -
//   kamera: jalat+varjo+kortti kuvassa                    | subito_f_010 -1.5 -> subito_f_011 +2.0 (rajaus zoom/y)            | yksi hidas ajo
//   kortin varjo: särmiö kuun suunnassa, himmenee korkealla| kortin korkeus (ero), K.valo.heitto (sama kuin hahmolla)          | -
//   tyven 4: lähikuva, katse olan yli aurinkoon      | subito_p_004                                     | 1.2 s kääntö, lähikuva 2.6 s
//   hän hiipii korttia kohti käsi ojossa             | subito_p_004 -> aksentti_A_025                   | nopeus jatkuva (pchip)
//   aksentti_A_025: tuuli nostaa kortin maasta       | aksentti_A_025 -> subito_p_005                   | 0.45 s, kamera vetäytyy
//   tuuli lakkaa seinään 2 + torvet: kortti leijuu   | subito_p_005 / pudotus_003 / pitkat 219.93       | S.isku nousu 0.1, lasku 2.4
//   hän kääntää kortin itseään kohti (takapuoli näkyy) | tL0+0.5 .. fermaatti_012+0.8                   | smoothstep, reunatysten 90 asteessa
//   hän nappaa kortin, katsoo sitä vyötärön korkeudella| fermaatti_012.alku .. +1.3                        | 0.35 s; ryppy 0.6
//   kortti liukuu rigin kortin paikkaan (sama koko), rigin kortti (a.korttiKoko) tilalle | fermaatti_012 + 0.2 .. +0.8 (T.tH0, T.tH1) | smoothstep 0.6 s; käsi: TOIMINNOT.korttiTaskuun vaihe 0
//   kortti pysyy kädessä kohtauksen loppuun (ei panoa, ei häipymistä) | fermaatti_012 + 0.8 .. cresc_kaari_004.alku | K09 vie sen taskuun
//   pieni askel p_004:n lähikuvassa                    | subito_p_004 + 0.15 .. tw0 (isku)                | 1520 -> 1545 px
//   helpotus kasvoissa (ilme HELPOTUS)                 | fermaatti_012 + 0.15 .. +0.9                     | smoothstep
// Diskreettien tekojen väli: pisin hiljainen kohta n. 3 s (p_004 lähikuva katse olan yli -> hiipimisen alku; hengitys ja pää liikkuvat jatkuvasti).
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT, TOIMINNOT, kavely, sekoitaAsento, piirraKeho } from '../keho.js';
import { ILMEET } from '../hahmo.js';
import { piirraKorttiEsine, korttiKuvaKehoon } from './kortti_esine.js';
import { maisema, hahmoX, pensas, kivi, lakiY, LAKI, RINNE_D, ruutuLeike, ruudussa, PAL_RUSKA, PAL_KAAMOS as P } from './tunturi.js';

const { sin, cos, exp, abs, min, max, PI, floor, atan2, hypot, pow } = Math;
const DR = PI / 180, TAU2 = 2 * PI;
const PUTOAA = 0.45;
const HAHMO_H = 220, PH = HAHMO_H / 7.5, KS = 0.85;
const WC = 0.64 * PH, HC = WC / 1.45;                               // kortin leveys ja korkeus viitetasolla
const PUUSKA = { ennen: 0.12, jalkeen: 1.0, muoto: 'gauss' };
const DIR = [-1, 1, 1, 1, 1, 1];                              // puuskan suunta (ruudulla: -1 oikealta vasemmalle, +1 vasemmalta oikealle)
const D_KAVELY = 157, D_JUOKSU = 196;                         // px per sykli (kaksi askelta)
const L = { l1: 812, l2: 1011, l3: 1345, kx: 1428, l5: 1578, l6: 1655, hover: 125 };   // kortin paikat (viitetason x); kiven kylki = kortti vasten kiveä
const KIVI = { x: 1050, r: 20 }, KOIVU = { x: 1430, D: 0.95 };
const LISAKIVET = [[1745, 17, 31]];                           // lisäkivi (K08: ei muuteta tunturi.js:n listaa)
const TUNTURI_KIVET = [[1050, 20, 1], [1440, 14, 2], [760, 26, 3], [1620, 22, 4]];   // sama lista kuin tunturi.js:n lakikivissä (D 1)
const maaLeike = (cc) => { cc.moveTo(-1500, 3000); for (let X = -1500; X <= 3400; X += 10) cc.lineTo(X, lakiY(X) + 4); cc.lineTo(3400, 3000); cc.closePath(); };   // varjo vain maahan
// kortin ote: puristus ennen puuskaa (f_006 -0.5 .. -0.1), sormet aukeavat f_006 +0.02 .. +0.24; kortti irtoaa vasta, kun sormet ovat auki (kE >= 3.2)
const kOtto = (f0, t) => (t < f0 ? lerp(2, 1.6, smooth(f0 - 0.5, f0 - 0.1, t)) : lerp(1.6, 4, smooth(f0 + 0.02, f0 + 0.24, t)));
const smooth01 = (x) => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
const G = lakiY;
const DT = 1 / 120;
const MOON = { x: 520, y: 400 };   // kuun paikka taivaalla (kiinteä maailmassa, taso 30); korkeus horisontista (640): (640 - y) / 640 * 90 astetta

// ---------------- heittovarjo maan pintaan (13b, Niko 16.12.): kuu on ainoa valo ----------------
// Kuun korkeus MOON.y:stä: el = (640 - y) / 640 * 90 astetta; kuu on hieman esineiden takana (AZ), joten varjo lankeaa oikealle ja hieman katsojaa kohti.
// Pisteen korkeus z maan yläpuolella heittää varjon pisteeseen (X + sx z, G(X) + sy z): sx = cos(AZ) / tan(el), sy = (syvyyden lyhennys 0.45) sin(AZ) / tan(el).
// Varjo piirretään ensin litteänä (leikkaus) apupuskuriin ja siirretään sitten pystykaistaleina X:n mukaan maan korkeusfunktion G(X) - y0 verran: varjo taipuu rinteen mukana.
const KUU_EL = (640 - MOON.y) / 640 * 90 * DR, KUU_AZ = 35 * DR;
const HEITTO_YO = [cos(KUU_AZ) / Math.tan(KUU_EL), 0.45 * sin(KUU_AZ) / Math.tan(KUU_EL)];
let VB1 = null, VB2 = null;
// o: { xa, xb (esineen x-väli), hmax (esineen korkeus), y0 (pohjaviiva), maa(X) (maan y), sx, sy, piirra(b) (musta siluetti), vari, alfa, flipX, flipS }
function varjoMaahan(c, o) {
  const m = c.getTransform(), W = c.canvas.width, H = c.canvas.height, sc = Math.sqrt(Math.abs(m.a * m.d - m.b * m.c));
  const { xa: Xa, y0, hmax, sx, sy } = o, Xb = o.xb + sx * hmax;
  let lo = 0, hi = 0;
  for (let X = Xa; X <= Xb + 20; X += 20) { const d = o.maa(X) - y0; lo = min(lo, d); hi = max(hi, d); }
  const Ya = y0 + lo - 6, Yb = y0 + hi + sy * hmax + 10;
  const kul = [[Xa, Ya], [Xb, Ya], [Xa, Yb], [Xb, Yb]].map(([px, py]) => [m.a * px + m.c * py + m.e, m.b * px + m.d * py + m.f]);
  if (max(...kul.map((q) => q[0])) < 0 || min(...kul.map((q) => q[0])) > W || max(...kul.map((q) => q[1])) < 0 || min(...kul.map((q) => q[1])) > H) return;
  const bw = min(4096, Math.ceil((Xb - Xa) * sc) + 2), bh1 = Math.ceil((sy * hmax + 8) * sc) + 2, bh2 = min(4096, Math.ceil((Yb - Ya) * sc) + 2);
  if (!VB1 || VB1.width < bw || VB1.height < bh1) VB1 = new OffscreenCanvas(max(bw, VB1 ? VB1.width : 0), max(bh1, VB1 ? VB1.height : 0));
  if (!VB2 || VB2.width < bw || VB2.height < bh2) VB2 = new OffscreenCanvas(max(bw, VB2 ? VB2.width : 0), max(bh2, VB2 ? VB2.height : 0));
  const b = VB1.getContext('2d'), r = VB2.getContext('2d');
  b.setTransform(1, 0, 0, 1, 0, 0); b.globalCompositeOperation = 'source-over'; b.clearRect(0, 0, VB1.width, VB1.height);
  b.setTransform(sc, 0, 0, sc, -Xa * sc, -(y0 - 4) * sc);
  if (o.flipX !== undefined) { b.translate(o.flipX, 0); b.scale(o.flipS, 1); b.translate(-o.flipX, 0); }
  b.transform(1, 0, -sx, -sy, sx * y0, y0 + sy * y0);   // x' = x + sx (y0 - y), y' = y0 + sy (y0 - y)
  o.piirra(b);
  b.setTransform(1, 0, 0, 1, 0, 0); b.globalCompositeOperation = 'source-in'; b.fillStyle = o.vari; b.fillRect(0, 0, VB1.width, VB1.height); b.globalCompositeOperation = 'source-over';
  r.setTransform(1, 0, 0, 1, 0, 0); r.globalCompositeOperation = 'source-over'; r.clearRect(0, 0, VB2.width, VB2.height);
  const ws = 1.5 / sc;   // kaistaleen leveys ~1.5 ruutupikseliä (ei portaita lähikuvassa)
  for (let X = Xa; X < Xb; X += ws) {
    const d = o.maa(X + ws / 2) - y0, sxp = (X - Xa) * sc, w = min(ws * sc + 0.6, bw - sxp);
    if (w <= 0) break;
    r.drawImage(VB1, sxp, 0, w, bh1, sxp, (y0 - 4 + d - Ya) * sc, w, bh1);
  }
  c.save(); c.globalCompositeOperation = 'multiply'; c.globalAlpha = o.alfa;
  c.drawImage(VB2, 0, 0, bw, bh2, Xa, Ya, bw / sc, bh2 / sc);
  c.restore();
}

// ---------------- juoksusykli (kopio K07:stä: keho.js:n kavely ei riitä juoksuun) ----------------
const rotp = (a, t) => [a[0] * cos(t) - a[1] * sin(t), a[0] * sin(t) + a[1] * cos(t)];
const KANTA = [-0.24, -0.28], PAKIA = [0.55, -0.28];
const tasaJ = (x) => [x, 0.28, 0];
const kantaJ = (x, k) => { const p = rotp(KANTA, -k * DR); return [x - p[0], -p[1], k]; };
const pakaJ = (x, k) => { const p = rotp(PAKIA, -k * DR); return [x - p[0], -p[1], k]; };
const ilmaJ = (x, y, k) => [x, y, k];
const JK = [
  { ly: 3.95, s1: 9, s2: 12, kaula: 2, paa: -3, vE: [-45, 88, 6], vT: [40, 96, 0], jE: kantaJ(0.95, -15), jT: ilmaJ(-1.5, 1.0, 62) },
  { ly: 3.70, s1: 11, s2: 13, kaula: 2, paa: -3, vE: [-32, 86, 6], vT: [28, 92, 0], jE: tasaJ(0.276), jT: ilmaJ(-0.3, 1.75, 70) },
  { ly: 4.00, s1: 10, s2: 12, kaula: 2, paa: -3, vE: [0, 86, 4], vT: [0, 90, 0], jE: ilmaJ(-0.558, 0.38, 14), jT: ilmaJ(1.2, 1.75, 30) },
  { ly: 4.30, s1: 9, s2: 11, kaula: 2, paa: -3, vE: [32, 90, 4], vT: [-28, 90, 0], jE: pakaJ(-1.15, 40), jT: ilmaJ(1.55, 1.1, 5) },
];
const peilaaK = (a) => ({ ...a, jE: a.jT, jT: a.jE, vE: a.vT, vT: a.vE });
function juoksu(v) {
  const w = (((v % 1) + 1) % 1) * 8, i = floor(w), f = w - i;
  const avain = (j) => { const jj = j % 8, a = JK[jj % 4]; return { ...ASENNOT.kavely_kontakti, kE: 1, kT: 1, olat: 0.05, ...(jj < 4 ? a : peilaaK(a)) }; };
  return sekoitaAsento(avain(i), avain(i + 1), f);
}

// K07:n loppuasento (K07 piirra: leveasti -> tuulessa-yläruumis, askelten loppupaikat E 2.65 / T 3.45, jalatMaahan, korttiTaskuun vaihe 0 nostettuna pitoon)
// = K08:n ensimmäinen ruutu. Hahmon x = LAKI.x + 10 = 1250 (K07 REITTI.x1 - hip * PH).
function k07Loppu() {
  const E = 2.65, Tt = 3.45, hip = (E + Tt) / 2 - 0.025, fE = E - hip, fT = Tt - hip, R = ASENNOT.tuulessa;
  const a = { ...ASENNOT.leveasti, jE: [fE, 0.28, 0], jT: [fT, 0.28, 0] }, sw = (fE - fT) / 2.25 - 1;
  for (const k of ['s1', 's2', 'kaula', 'paa', 'olkaEteen', 'kE', 'kT']) a[k] = R[k];
  a.vE = [R.vE[0] - 7 * sw, R.vE[1], R.vE[2]]; a.vT = [R.vT[0] + 7 * sw, R.vT[1], R.vT[2]];
  const x = 1250, y0 = lakiY(x);
  for (const k of ['jE', 'jT']) { const j = a[k]; a[k] = [j[0], j[1] + clamp((y0 - lakiY(x - j[0] * PH)) / PH, -0.6, 0.6), j[2]]; }
  const d = TOIMINNOT.korttiTaskuun(a, 0).ikE;
  const b = { ...TOIMINNOT.korttiTaskuun(a, 0, { pito: [d[0] + 0.2, d[1] + 0.9, 120] }) };
  for (const k of ['lx', 'ly', 'lk', 'jE', 'jT', 'zT']) b[k] = a[k];
  b.paa -= 9; b.kortti = 0;
  return b;
}
const sekoitaTaul = (x, y, k) => (Array.isArray(x) ? x.map((v, i) => lerp(v, y[i], k)) : lerp(x, y, k));

// ---------------- koivut (tunturi.js:n metsänraja, taso 1.15): kortti painuu lähimmän rungon kohdalle ----------------
const KOIVUT = [];
for (let i = 0; i < 14; i++) if (hash(i * 9.1) < 0.35) { const h = (170 + 170 * hash(i * 6.7)) * 0.9, x = 1560 + i * 48 + 30 * hash(i * 2.3); KOIVUT.push({ i, x, yb: lakiY(x) + 40 + 30 * hash(i * 4.1), h, siemen: i + 3 }); }
const PINB = 0;   // käytettävä koivu (indeksi KOIVUT:ssa)
const runkoY1 = (K, b, u) => K.tasolle(K.nakyma(b.x, b.yb - u * b.h, 1.15), 1)[1];   // rungon y hahmon tasolla korkeudella u (0 tyvi .. 1 latva)
const runkoX1 = (K, b) => { const kal = (hash(b.siemen) - 0.5) * 0.1 * b.h, u = 0.35; return K.tasolle(K.nakyma(b.x + kal * sin(u * 2.2), b.yb - u * b.h, 1.15), 1)[0]; };   // rungon x hahmon tasolla (kamera huomioiden)

// ---------------- apurit ----------------
function pchip(pts) {   // monotoninen kuutiointerpolaatio, päät levossa; peräkkäiset samat arvot = pysähdys
  const n = pts.length, h = [], d = [], m = new Array(n).fill(0);
  for (let i = 0; i < n - 1; i++) { h[i] = pts[i + 1][0] - pts[i][0]; d[i] = (pts[i + 1][1] - pts[i][1]) / h[i]; }
  for (let i = 1; i < n - 1; i++) {
    if (d[i - 1] * d[i] <= 0) m[i] = 0;
    else { const w1 = 2 * h[i] + h[i - 1], w2 = h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i]); }
  }
  return (t) => {
    if (t <= pts[0][0]) return pts[0][1];
    if (t >= pts[n - 1][0]) return pts[n - 1][1];
    let i = 0; while (pts[i + 1][0] < t) i++;
    const s = (t - pts[i][0]) / h[i], s2 = s * s, s3 = s2 * s;
    return (2 * s3 - 3 * s2 + 1) * pts[i][1] + (s3 - 2 * s2 + s) * h[i] * m[i] + (-2 * s3 + 3 * s2) * pts[i + 1][1] + (s3 - s2) * h[i] * m[i + 1];
  };
}
function taulu(t0, t1, f) {   // näytejono 120 Hz; f(t, i, a) täyttää (integraalit lasketaan edellisestä)
  const n = Math.ceil((t1 - t0) / DT) + 3, a = new Float64Array(n);
  for (let i = 0; i < n; i++) a[i] = f(t0 + i * DT, i, a);
  return { at(t) { const x = clamp((t - t0) / DT, 0, n - 1.001), i = floor(x), fr = x - i; return a[i] * (1 - fr) + a[i + 1] * fr; } };
}
const win = (a0, a1, b0, b1, t) => smooth(a0, a1, t) * (1 - smooth(b0, b1, t));
const sekoitaIlme = (a, b, k) => { const o = {}; for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) o[key] = lerp(a[key] ?? 0, b[key] ?? 0, k); return o; };
const HATA = { ...ILMEET.ihmetys, kulmaSisa: 1, kulmaUlko: 0.45, luomiAukko: 1, suuAukko: 0.34, suuLeveys: -0.3, leukaAlas: 0.3, alaluomiJannitys: 0, nyokkays: -0.05, katseX: 0, katseY: 0.1 };
const HELPOTUS = { ...ILMEET.lepo, kulmaSisa: 0.7, kulmaUlko: -0.45, luomiAukko: 0.3, alaluomiJannitys: 0, suuKaari: 0.55, suuAukko: 0.2, suuLeveys: 0.35, leukaAlas: 0.12, poskiJannitys: 0.45, nyokkays: 0.45, kallistus: -0.25, katseY: 0.35 };
const KESKITTYY = { ...ILMEET.paatos, kulmaKurtistus: 0.6, luomiAukko: 0.7, katseY: 0.35, suuKaari: -0.2, nyokkays: 0.1 };

// paletin liukuva sekoitus (hex ja rgba-merkkijonot, taulukot alkioittain); puuttuva vastinväri = yötaivaan keskiväri
const vari2 = (c) => {
  if (c[0] === '#') return [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16), 1];
  const m = c.match(/[\d.]+/g).map(Number); return [m[0], m[1], m[2], m[3] ?? 1];
};
const sekoitaVari = (a, b, k) => { const x = vari2(a), y = vari2(b), o = x.map((v, i) => lerp(v, y[i], k)); return `rgba(${o[0] | 0},${o[1] | 0},${o[2] | 0},${o[3].toFixed(3)})`; };
function sekoitaPaletti(A, B, k) {
  const o = { ...A }, fb = B.taivas[1];
  for (const key of Object.keys(A)) {
    const a = A[key], b = B[key] ?? (Array.isArray(a) ? a.map(() => fb) : fb);
    if (typeof a === 'string') o[key] = sekoitaVari(a, typeof b === 'string' ? b : fb, k);
    else if (Array.isArray(a)) o[key] = a.map((v, i) => sekoitaVari(v, Array.isArray(b) ? (b[i] ?? b[0]) : b, k));
  }
  return o;
}

// ---------------- valmistelu ----------------
// ilmaperspektiivi: kaukaiset tunturit vaaleampia ja sinisempiä kerroksittain
const PK = { ...P, kauko: '#5B6D9F', kaukoV: '#8496C4', tunturi: '#38487C', tunturiV: '#5E6EA2' };
function valmistele(S) {
  const c = (id) => S.cue(id);
  const T = {
    tP: c('pudotus_002').t,
    f: ['subito_f_006', 'subito_f_007', 'subito_f_008', 'subito_f_009', 'subito_f_010', 'subito_f_011'].map((id) => c(id).t),
    p: ['subito_p_002', 'subito_p_003', 'subito_p_004', 'subito_p_005'].map((id) => c(id).t),
    tA25: c('aksentti_A_025').t, tF12: c('fermaatti_012').alku, tEnd: c('cresc_kaari_004').alku,
    fer11: c('fermaatti_011'), cr15: c('cresc_aalto_015'), cr16: c('cresc_aalto_016').loppu, cr18: c('cresc_aalto_018').loppu,
  };
  { let tt = T.f[0]; while (kOtto(T.f[0], tt) < 3.2 && tt < T.f[0] + 0.5) tt += 0.002; T.tRel = tt; }   // kortin irtoamishetki: sormet auki (subito_f_006 + ~0.14 s)
  // kortin kiinniotto (p_004 -> fermaatti_012): vaiheet sidottu pulssi-iskuihin (S.ev.iskut, ~0.65 s välein)
  { const ik = S.ev.iskut, ap = ik.filter((x) => x > T.p[2]);
    T.tw0 = ap[1]; T.tw1 = ap[3]; T.tK1 = ap[5];            // kaksi askelta: isku 2 -> isku 4; polvistuminen valmis isku 6
    T.tL0 = ik.find((x) => x >= T.p[3] + 0.5);
    T.tH0 = T.tF12 + 0.2; T.tH1 = T.tF12 + 0.8; T.tV0 = T.tF12 + 0.85; T.tV1 = T.tF12 + 1.1; }   // fermaatti_012: ote rinnalle +0.2 .. +0.8 s, rigin kortti näkyviin +0.8, kohtauksen iso kortti häipyy +0.85 .. +1.1; kortti jää käteen loppuun (K09 hoitaa panon taskuun)
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const tuuliH = S.pehmea('orkesteri_aanekkyys', 0.3, 1.2);
  const tuuliV = S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 });
  const tuike = S.pehmea('kirkas', 0.1, 0.8);
  const henki = S.pehmea('korkea', 0.2, 1.0);
  const matala = S.pehmea('matala', 0.15, 1.0);
  const puhal = S.pehmea('puupuhaltimet', 0.1, 0.6);
  const calmSoft = (t) => S.isku([T.p[0], T.p[2]], t, { nousu: 0.3, lasku: 1.6, amp: null });
  const wall = (t) => S.isku([T.p[1], T.p[3]], t, { nousu: 0.1, lasku: 2.4, amp: null });
  const pf = (i, t) => S.ennakoi([T.f[i]], t, PUUSKA);
  // tuuli (ruudulla + = oikealle). K07:n lopun tuuli (vasemmalta) vaimenee tyven-pitoon (fermaatti_011), sitten oikealta (f_006), f_007 kääntää.
  const signW = (t) => 1 - 2 * smooth01((t - (T.f[1] - 0.25)) / 0.5) ;       // -1 ennen f_007, +1 jälkeen
  const mag = (t) => clamp(0.2 + 1.0 * tuuliH(t), 0.15, 1) * (1 - 0.8 * calmSoft(t)) * (1 - 0.96 * wall(t));
  const ws0 = (t) => (0.25 + 0.6 * tuuliH(t));
  const ws = (t) => {
    const alku = ws0(t) * (1 - smooth(T.tP, T.fer11.alku + 0.5, t));
    const ramppi = smooth(T.cr15.alku, T.cr15.alku + 0.8, t);
    let w = alku - ramppi * mag(t) * (t < T.f[1] ? 1 : 0) * 1;   // oikealta (negatiivinen)
    if (t >= T.f[1] - 0.25) w = alku + mag(t) * (-signW(t)) * (-1) * 1 * 0 + (t < T.f[1] + 0.25 ? -ramppi * mag(t) * (1 - smooth01((t - (T.f[1] - 0.25)) / 0.5)) + mag(t) * smooth01((t - (T.f[1] - 0.25)) / 0.5) : mag(t));
    for (let i = 0; i < 6; i++) w += DIR[i] * 0.8 * pf(i, t);
    return clamp(w, -1.3, 1.3);
  };
  const t0 = T.tP - 0.5, t1 = T.tEnd + 1.5;
  let XwI = 0, YwI = 0;
  const Xw = taulu(t0, t1, (t, i, a) => { if (i > 0) XwI += 520 * ws(t) * DT; return XwI; });
  const Yw = taulu(t0, t1, (t, i, a) => { if (i > 0) { const m = min(1, mag(t) + 0.3 * abs(ws(t))); YwI += 70 * (1 - m) * (1 - m) * DT; } return YwI; });
  const wsT = taulu(t0, t1, (t) => ws(t));

  // ---- hänen paikkansa: waypointit (t, x) cue-aikoihin; ankkurit kommenteissa ----
  const f = T.f, p = T.p, XK = 1562, X0 = 1520;   // XK: pysähdyspaikka siten, että koivun runko on käsivarren mitan päässä hänen edessään (runko ei peity vartaloon)
  const hw = [
    [T.tP, 1250], [f[0] + 0.5, 1250],                                         // seisoo, vetää kortin, puuska repii; lähtee juoksuun f_006 + 0.5
    [191.7, 1210], [192.3, 1090], [192.9, 975], [f[1], 905],                  // juoksu vasemmalle kortin perään (kortti laskeutuu 812 f_007:ssä)
    [f[1] + 0.35, 882], [f[1] + 0.7, 868], [f[1] + 1.1, 872], [f[1] + 1.7, 886],  // loikkaa kurottaen, kortti livahtaa sormien alta, horjahtaa taakse ja kääntyy (f_007 + 1.3..1.8)
    [f[1] + 2.25, 915], [f[2], 935],                                          // kävelee varovasti oikealle kiven luo: kortti (1011) jää hänen EDESSÄÄN
    [f[2] + 0.45, 945], [f[2] + 1.6, 945],                                    // kurottaa ja kaatuu polvilleen kortin taakse (väli näkyy)
    [f[2] + 2.35, 945], [f[2] + 2.95, 1000], [f[2] + 3.55, 1090], [200.0, 1130],   // nousee, hölkkää, hiipimisen alku
    [201.2, 1195], [f[3] - 0.27, 1255],                                       // hiipii käsi ojossa; kortti (1345) edessä
    [f[3] + 0.5, 1255], [f[3] + 0.95, 1310], [f[3] + 1.35, 1342], [f[4] + 0.15, 1342], [f[4] + 0.9, 1324],                 // koivu: ojentaa kätensä; f_010 horjauttaa askeleen taakse
    ...[1, 2, 3, 4, 5, 6].map((k) => [f[4] + 0.9 + k * (T.p[1] - f[4] - 0.9) / 6, 1324 + 151 * k / 6]),   // seuraa kortin nousua tasaisin askelin (f_010 -> p_003), kortti kulkee 1430 -> 1578 jäljessä
    [T.p[1] + 1.0, 1475], [T.p[1] + 2.0, 1495],                                // seinän jälkeen: askel kortin putoamispaikkaa kohti
    [T.f[5] + 0.0, 1495],     [T.f[5] + 0.2, 1495], [T.f[5] + 0.8, 1510], [T.f[5] + 1.3, 1520], [T.p[2] + 0.15, 1520], [T.tw0, X0],   // f_011: lyhyt loikka perään, pysähtyy
    [T.tw1, XK], [T.tEnd + 1.5, XK],                                          // kaksi varovaista askelta (isku 2 -> isku 4), polvistuu kortin viereen, nousee paikallaan
  ];
  const hx = pchip(hw);
  const nop = (t) => abs(hx(t + 0.02) - hx(t - 0.02)) / 0.04;
  let psiI = 0;
  // juoksu vain puuskissa (subito f), hiipiminen/kävely hiljaisissa (subito p); vaihto animoituu liukuvasti
  const runW = (t) => Math.max(win(f[2] + 2.4, f[2] + 2.7, f[2] + 3.5, f[2] + 3.9, t), win(f[5] - 0.1, f[5] + 0.15, f[5] + 1.2, f[5] + 1.5, t));
  let snap = false;
  const psi = taulu(t0, t1, (t, i) => { if (!snap && t >= T.tw0 - 0.2) { psiI = Math.ceil(psiI); snap = true; } if (i > 0) { const s = nop(t), D = lerp(D_KAVELY, D_JUOKSU, runW(t)) * (t > T.tw0 - 0.3 && t < T.tw1 + 0.3 ? (XK - X0) / D_KAVELY : 1); psiI += s * DT / D; } return psiI; });
  // suunnan vaihto (kierron keskikohta) osuu kahden ruudun väliin (30 r/s): muuten sulkimen alinäytteet osuvat vaihdon eri puolille ja ruudussa näkyy kaksoishahmo (P42, 195,0 s)
  const flipK = (Math.floor((f[1] + 1.55) * 30) + 0.5) / 30, flip0 = flipK - 0.4, flip1 = flipK + 0.4;   // kierto 0.8 s (f_007 + 1.15 .. 1.95); suunta vaihtuu frontaalissa (kaanto 0)

  const V = { XK, pinX: XK + 81, pinY: G(XK + 40) - 0.62 * HAHMO_H, runW, T, A, tuuliH, tuuliV, tuike, henki, matala, puhal, calmSoft, wall, pf, ws, Xw, Yw, wsT, hx, nop, psi, flip0, flip1, mag,
    kayra: { x0: 0, y0: 0 } };
  // ---- kortin kädessä-paikka kohdan f_006 hetkellä: sama rigi pienelle piirtopinnalle ----
  V.endA = k07Loppu();
  V.hand0 = { dx: -29, dy: -127 };
  try {
    const cv = new OffscreenCanvas(40, 40), cx = cv.getContext('2d');
    const a = heroAsento(T.tRel, V, S, null, { ohitaReach: true });
    const k = piirraKeho(cx, { x: 0, y: 0, korkeus: HAHMO_H, asento: a.a, suunta: a.suunta, tuuli: 0, maa: false, alhaalta: 0 });
    if (k && k.otteet) V.hand0 = { dx: k.otteet.E[0], dy: k.otteet.E[1] };
  } catch (e) { /* varaarvo */ }
  V.kortti = valmisteleKortti(V, S);
  V.kam = valmisteleKamera(V, S);
  // katseen seuranta: kortin korkeuskulma hahmon päästä, kaksivaiheinen alipäästö (inertia 0.3 s); käyttö heroAsento
  { let s1 = 0, s2 = 0, alku = true;
    V.seur = taulu(t0, t1, (t) => { const kt = V.kortti.tila(t), x = V.hx(t), yh = G(x) - HAHMO_H * 0.85;
      const el = atan2(yh - min(kt.y, G(kt.x)), max(abs(kt.x - x), 40)) / DR, k = 1 - exp(-DT / 0.3);
      if (alku) { s1 = s2 = el; alku = false; } s1 += (el - s1) * k; s2 += (s1 - s2) * k; return s2; });
    V.seurW = (t) => win(T.f[4] - 0.25, T.f[4] + 0.25, T.f[5] + 0.3, T.f[5] + 0.9, t);
    // pää ja katse seuraavat korttia myös puuskissa 1 ja 3 (kortti lentää ylös / livahtaa pois; hän juoksee, ei kurota): subito_f_006 -> f_007, subito_f_008 -> f_009
    V.seurW2 = (t) => Math.max(win(T.f[0] + 0.15, T.f[0] + 0.5, T.f[1] - 0.05, T.f[1] + 0.3, t), win(T.f[2] - 0.2, T.f[2] + 0.2, T.f[3] - 0.4, T.f[3] - 0.05, t)); }
  return V;
}

// ---------------- kortin lentorata ----------------
const yRest = (x) => G(x) + 12;                                  // kortin alareuna maassa
const halfExt = (rho) => (WC / 2) * abs(sin(rho)) + (HC / 2) * abs(cos(rho));
const hop = (x, xs, w, h) => h * exp(-(((x - xs) / w) ** 2));
function valmisteleKortti(V, S) {
  const T = V.T, f = T.f;
  const yK = G(L.kx) + 14 - 30;
  const fl = (t) => V.tuuliV.paikka(t);
  const hx0 = 1250 + V.hand0.dx, hy0 = G(1250) + V.hand0.dy;      // kortin keskipiste kädessä (karkea; tarkka lasketaan hahmon otteesta)
  const hold = { x: hx0 - 5, y: hy0 - 7 };   // = kortin paikka kädessä (ote.E + suunta*5, -7): irtoaminen ilman hyppyä
  const tLento = f[1] - T.tRel;
  const lyY = (x, rho, sq) => yRest(x) - halfExt(rho) * sq;
  // seinäpysähdys: tila hetkellä p_003 (segmentin 8 loppu) ja sen derivaatat
  const seg8 = (t) => {
    const u = clamp((t - f[4]) / (T.p[1] - f[4]), 0, 1), e = 1 - cos(PI / 2 * u);
    const x = L.kx + (L.l5 - L.kx) * e + 16 * sin(TAU2 * 1.9 * u) * sin(PI * u);
    const y = yK - 330 * (1 - exp(-2.2 * u)) + 20 * sin(TAU2 * 2.3 * u) * smooth01(u * 3);
    const rho = -TAU2 * 3 * e, thx = TAU2 * 2.7 * e;
    return { x, y, rho, thx };
  };
  const e8 = 1e-3, wa = seg8(T.p[1] - e8), wb = seg8(T.p[1]), wall0 = { ...wb,
    vx: (wb.x - wa.x) / e8, vy: (wb.y - wa.y) / e8, vr: (wb.rho - wa.rho) / e8, vth: (wb.thx - wa.thx) / e8 };
  const TAUW = 0.12, VT = 150, TF = 0.35;
  const vapaa = (dt) => {
    const k = 1 - exp(-dt / TAUW);
    const x = wall0.x + wall0.vx * TAUW * k + 14 * sin(TAU2 * 1.1 * dt) * (1 - exp(-dt / 0.6));
    const y = wall0.y + wall0.vy * TAUW * k + VT * (dt - TF * (1 - exp(-dt / TF)));
    const k2 = 1 - exp(-dt / 0.3);
    const rho = wall0.rho + wall0.vr * 0.3 * k2 + 0.55 * sin(TAU2 * 1.0 * dt) * (1 - exp(-dt / 0.4));
    const thx = wall0.thx + wall0.vth * 0.3 * k2 + 0.8 * sin(TAU2 * 0.9 * dt + 1) * (1 - exp(-dt / 0.4));
    return { x, y, rho, thx };
  };
  let tLand = T.p[1] + 3;
  for (let dt = 0.01; dt < 4; dt += 0.005) { const s = vapaa(dt); if (s.y >= yRest(s.x) - HC * 0.5 * 0.4) { tLand = T.p[1] + dt; break; } }
  const landState = vapaa(tLand - T.p[1]);
  const yH = G(L.l6 + 6) - L.hover;

  function tila0(t) {
    const r = (x, y, rho, thx, sq, extra = {}) => ({ x, y, rho, thx, sx: cos(thx), sq, kulu: 0.35, tila: 'ilma', tilt: 0, ...extra });
    if (t < T.tRel) return r(hold.x, hold.y, 0.25, 0, 1, { tila: 'kasi' });
    if (t < f[1]) {   // huilu: korkealla ilmassa, pyörii, kaari
      const u = (t - T.tRel) / tLento, e = smooth01(pow(u, 0.7));
      const x = lerp(hold.x, L.l1, e);
      const yEnd = yRest(L.l1) - HC * 0.5 * 0.4;
      const y = lerp(hold.y, yEnd, smooth01(u)) - 300 * pow(sin(PI * u), 2) + 9 * sin(3.2 * fl(t)) * sin(PI * u);
      const rho = lerp(0.25, -2 * TAU2, e), thx = 2 * TAU2 * e;
      const sq = lerp(1, 0.4, smooth(0.86, 1, u));
      return r(x, y, rho, thx, sq);
    }
    if (t < f[2]) {   // oboe: laahaa maata pitkin kiveltä kiville (vierii kulmiltaan)
      const u = (t - f[1]) / (f[2] - f[1]), e = smooth01(pow(u, 0.8)), N = 4;
      const x = lerp(L.l1, L.l2, e), rho = PI * N * e, sq = lerp(1, 0.4, smooth(0.84, 1, u));
      const y = yRest(x) - halfExt(rho) * sq - 14 * sin(PI * min(1, u * 3)) * (u < 0.34 ? 1 : 0);
      return r(x, y, rho, 0, sq, { tila: 'maa' });
    }
    if (t < T.cr16) {   // vauhti kasvaa lumijuovassa: yli kiven (hyppy) ja eteenpäin
      const u = (t - f[2]) / (T.cr16 - f[2]), e = smooth01(pow(u, 0.7)), N = 8;
      const x = lerp(L.l2, L.l3, e), rho = PI * N * e, sq = lerp(1, 0.4, smooth(0.86, 1, u));
      const y = yRest(x) - halfExt(rho) * sq - hop(x, KIVI.x, 36, 58) - 7 * sin(PI * N * 0.5 * e) ** 2;
      return r(x, y, rho, 0, sq, { tila: 'maa' });
    }
    if (t < f[3]) {   // makaa hiljaa
      const w = V.mag(t);
      return r(L.l3, yRest(L.l3) - HC * 0.5 * 0.4 - 1.2 * w * abs(sin(2.6 * fl(t))), 0.05 * sin(2.0 * fl(t)) * w, 0, 0.4, { tila: 'maa' });
    }
    const tl = f[3] + 0.85;
    if (t < tl) {   // klarinetti: painuu vaivaiskoivuun
      const u = (t - f[3]) / 0.85, e = smooth01(pow(u, 0.6));
      const x = lerp(L.l3, L.kx, e), y0 = yRest(L.l3) - HC * 0.5 * 0.4;
      const y = lerp(y0, yK, e) - 70 * pow(sin(PI * u), 2);
      return r(x, y, lerp(0, -TAU2 - 0.55, e), 0.7 * sin(PI * u), lerp(0.4, 1, smooth(0.2, 0.7, u)));
    }
    if (t < f[4]) {   // oksissa
      const w = V.mag(t);
      return r(L.kx + 1.2 * sin(3 * fl(t)) * w, yK + 1.2 * sin(2.3 * fl(t) + 1) * w, -0.55 + 0.12 * sin(2.7 * fl(t)) * w, 0, 1, { tila: 'koivu' });
    }
    if (t < T.p[1]) { const s = seg8(t); return r(s.x, s.y, s.rho, s.thx, 1); }
    if (t < tLand) { const s = vapaa(t - T.p[1]); return r(s.x, s.y, s.rho, s.thx, 1); }
    if (t < f[5]) {   // maassa; asettuu litteäksi
      const g = smooth(tLand, tLand + 0.4, t);
      const rm = ((landState.rho + PI) % TAU2 + TAU2) % TAU2 - PI, tm = ((landState.thx + PI) % TAU2 + TAU2) % TAU2 - PI;
      const rho = rm * (1 - g), thx = tm * (1 - g), sq = lerp(1, 0.4, g);
      const x = landState.x + 0 * g;
      return r(x, lyY(x, rho, sq) , rho, thx, sq, { tila: 'maa' });
    }
    // puuska 6 (viimeinen lento): tuuli nostaa kortin maasta ja painaa sen koivun runkoa vasten hänen rintansa korkeudelle (PINX, PINY = nimellinen paikka; piirra siirtää x:n
    // oikean rungon kohdalle kameran mukaan, kentta `pin` = siirron paino). Kortti pyörii lennossa ja asettuu litteäksi runkoa vasten (rho -> 0, sq -> 1).
    const PINX = V.pinX, PINY = V.pinY;
    if (t < T.cr18) {
      const u = (t - f[5]) / (T.cr18 - f[5]), e = smooth01(pow(u, 0.7)), x0 = landState.x, y0 = yRest(x0) - HC * 0.5 * 0.4;
      const x = lerp(x0, PINX, e), y = lerp(y0, PINY, e) - 50 * pow(sin(PI * u), 2);
      return r(x, y, TAU2 * 2 * (1 - e), 0, lerp(0.4, 1, smooth(0.25, 0.8, u)), { tila: 'ilma', pin: e });
    }
    const pinTila = (tt) => { const w = V.mag(tt);   // runkoa vasten: tuulen voima (orkesteri_aanekkyys -> tuuliV) väristää korttia
      return r(PINX + 1.4 * sin(3.1 * fl(tt)) * w, PINY + 1.2 * sin(2.3 * fl(tt) + 1) * w, 0.07 * sin(2.7 * fl(tt)) * w, 0, 1, { tila: 'nosto', pin: 1 }); };
    if (t < T.tL0) return pinTila(t);
    // nosto: hän ottaa kortin rungolta (alkaa iskusta tL0) ja vetää sen itselleen, rinnalle fermaatti_012:een mennessä
    const l0 = pinTila(T.tL0), xH = V.hx(T.tF12), eX = xH + 30, eY = G(xH + 40) - 126;
    const u = smooth01((t - T.tL0) / (T.tF12 - T.tL0));
    return r(lerp(l0.x, eX, u), lerp(l0.y, eY, u), lerp(l0.rho, 0.06, u), 0, lerp(l0.sq, 1, u), { tila: 'nosto', tilt: lerp(0, 0.05, u), pin: 1 - u });
  }
  // pizzicatot (pizz_ehdokas_012..015) kuuluvat kortille: kun kortti makaa maassa (seinän jälkeen), se hypähtää ja kääntyy iskusta (nopea nousu, 0.12 s lasku)
  const PIZZ = ['pizz_ehdokas_012', 'pizz_ehdokas_013', 'pizz_ehdokas_014', 'pizz_ehdokas_015'].map((id) => S.cue(id).t);
  function tila(t) {
    const k = tila0(t);
    if (k.tila !== 'maa' || t < T.p[1]) return k;
    let h = 0, tw = 0;
    for (const tp of PIZZ) { const u = t - tp; if (u >= 0 && u < 1) { const e = exp(-u / 0.12) * (1 - exp(-u / 0.02)); h += e; tw += e * (hash(tp) < 0.5 ? -1 : 1); } }
    return h > 0.001 ? { ...k, y: k.y - 11 * h, rho: k.rho + 0.45 * tw } : k;
  }
  return { tila, tLand, yH, hold };
}

// ---------------- kamera: kohdepiste ja zoom, kaksivaiheinen alipäästö (inertia) ----------------
function valmisteleKamera(V, S) {
  const T = V.T, f = T.f;
  const t0 = T.tP, t1 = T.tEnd + 1.5;   // suodin alkaa tP:stä: ensikuva = K07:n loppukamera (K07 SAUMA.kamera, zoom 1.75)
  const P0 = [1093, 606], Z0 = 1.75;
  const face = (t) => { const x = V.hx(t); return [x, G(x) - HAHMO_H * 0.8]; };
  const chest = (t) => { const x = V.hx(t); return [x, G(x) - HAHMO_H * 0.62]; };
  const target = (t) => {
    const h = chest(t), kt = V.kortti.tila(t);
    const ch = [0.5 * h[0] + 0.5 * kt.x, 0.5 * h[1] + 0.5 * min(kt.y, G(kt.x))];
    const dist = hypot(kt.x - h[0], (kt.y - h[1]) * 1.4);
    let z = clamp(1500 / (dist + 300), 1.9, 3.3);
    let x = ch[0], y = ch[1] - 18;
    // alku: K07:n loppukuvasta (1000, 595, zoom 1.75) sisään
    const e0 = smooth(T.tP + 0.3, f[0] - 0.1, t);
    if (t < f[0] + 0.5) { const hh = [h[0] - 20, h[1] - 10]; x = lerp(P0[0], hh[0], e0); y = lerp(P0[1], hh[1], e0); z = lerp(Z0, 2.6, e0); }
    // lähikuva 1: katse olan yli (p_004)
    const cu1 = smooth(T.p[2] - 0.2, T.p[2] + 0.6, t) * (1 - smooth(T.p[2] + 2.3, T.p[2] + 3.3, t));
    if (cu1 > 0) { const fc = face(t); x = lerp(x, 0.6 * fc[0] + 0.4 * kt.x + 10, cu1); y = lerp(y, 0.6 * fc[1] + 0.4 * min(kt.y, G(kt.x)) + 4, cu1); z = exp(lerp(Math.log(z), Math.log(3.4), cu1)); }
    // A_025 -> p_005: kamera vetäytyy taakse ja ylös
    const pu = smooth(T.tA25, T.tA25 + 0.9, t) * (1 - smooth(T.tF12 - 0.2, T.tF12 + 0.3, t));
    if (pu > 0) { y -= 18 * pu; z = z * (1 - 0.05 * pu); }
    // fermaatti_012: lähikuva kortista rinnalla, sitten kasvoihin
    const cu2 = smooth(T.tL0 + 0.6, T.tF12 + 0.9, t);   // yksi hidas ajo kasvoihin kortin noston aikana
    if (cu2 > 0) { const fc = face(t);   // puolikuva: pää n. 1/3 kuvan korkeudesta (keskipiste 1/6 kuvan korkeutta pään alle), kortti jää alalaitaan
      const tz = 6.0, tx = fc[0] + 6, ty = fc[1] + 1080 / tz / 6;
      x = lerp(x, tx, cu2); y = lerp(y, ty, cu2); z = exp(lerp(Math.log(z), Math.log(tz), cu2)); }
    // kortti ja hahmo pysyvät aina kuvassa (ennen nappausta): zoom rajataan etäisyyden mukaan
    const fitK = 1 - smooth(T.tF12 - 0.3, T.tF12 + 0.3, t);
    if (fitK > 0) {
      const ky = kt.tila === 'kasi' ? h[1] : kt.y;
      const zx = 0.30 * 1920 * 2 / max(abs(kt.x - h[0]), 1), zy = 0.30 * 1080 * 2 / max(abs(ky - h[1]), 1);
      const zm = clamp(min(zx, zy), 1.15, 8);
      z = exp(lerp(Math.log(z), Math.log(min(z, zm)), fitK));
      const mx = 0.5 * (kt.x + h[0]), my = 0.5 * (ky + h[1]);
      x = lerp(x, mx, 0.7 * fitK); y = lerp(y, my, 0.7 * fitK);
    }
    // jalat, varjo ja maa pysyvät kuvassa kortin noustessa: yksi hidas ajo (f_010 -0.9 s .. fermaatti: f_011 +1.4 s), zoom ulos ja y rajataan
    const gw = smooth(f[4] - 1.5, f[4] - 0.2, t) * (1 - smooth(f[5] + 0.6, f[5] + 2.0, t));
    if (gw > 0.001) {
      const gy = G(h[0]), top = min(kt.y - 90, gy - HAHMO_H - 20), bot = gy + 80;
      const z2 = min(z, 1080 / (bot - top) * 0.97), ylo = bot - 540 / z2, yhi = top + 540 / z2;
      const yy = ylo > yhi ? 0.5 * (ylo + yhi) : clamp(y, ylo, yhi);
      y = lerp(y, yy, gw); z = exp(lerp(Math.log(z), Math.log(z2), gw));
    }
    return [x, y, z];
  };
  const tauK = 0.27;
  let a = [P0[0], P0[1], Math.log(Z0)], b = [P0[0], P0[1], Math.log(Z0)];
  const arr = [[], [], []];
  const n = Math.ceil((t1 - t0) / DT) + 3;
  for (let i = 0; i < n; i++) {
    const t = t0 + i * DT, tg = target(t), k = 1 - exp(-DT / tauK);
    const tv = [tg[0], tg[1], Math.log(tg[2])];
    for (let j = 0; j < 3; j++) { a[j] += (tv[j] - a[j]) * k; b[j] += (a[j] - b[j]) * k; arr[j].push(b[j]); }
  }
  const at = (j, t) => { const x = clamp((t - t0) / DT, 0, n - 1.001), i = floor(x), fr = x - i; return arr[j][i] * (1 - fr) + arr[j][i + 1] * fr; };
  return (t) => ({ x: at(0, t), y: at(1, t), zoom: exp(at(2, t)) });
}
const kamera = (t, S, V) => ({ ...V.kam(t), kehys: 0 });

// ---------------- hahmon asento ----------------
function heroAsento(t, V, S, kt, opt = {}) {
  const T = V.T, f = T.f, p = T.p;
  const x = V.hx(t), spd = V.nop(t), psi = V.psi.at(t);
  const y = G(x + 40 * smooth(T.tw0, T.tw1, t));   // rinteessä jalat osuvat pintaan: lähestyessä y luetaan etujalan kohdasta
  const kFlip = smooth01((t - V.flip0) / (V.flip1 - V.flip0));
  const sxFlip = 1, fs = kFlip < 0.5 ? -1 : 1, suunta = fs;       // fs: -1 = vasemmalle, +1 = oikealle; käännös selin-asennon kautta (ei peilausta)
  const g = [0, 1, 2, 3, 4, 5].map((i) => V.pf(i, t));
  const calm = V.calmSoft(t), wallv = V.wall(t);
  // --- pohja: K07:n leveä asento -> tuulessa; kävely/juoksu nopeudesta
  const lev = { ...ASENNOT.leveasti, paa: ASENNOT.leveasti.paa - 9 };
  const e1 = smooth(T.tP + 0.2, T.tP + 1.2, t);
  let base = sekoitaAsento(lev, { ...ASENNOT.tuulessa }, e1);
  // alku = K07:n loppuasento (sama jalkojen paikka, kortti nostettuna kädessä); käsi laskee kortin rinnalle suojaan hold-asentoon (hh) pehmeästi
  const aE = V.endA, sA = 1 - smooth(T.tP + 1.0, T.tP + 1.4, t);   // yläruumis: K07:n loppu -> hold (hh, tP+0.4..1.4) suoraan, ei väliasentoa
  if (sA > 0.001) base = sekoitaAsento(base, aE, sA);
  const gait = sekoitaAsento(kavely(psi), juoksu(psi), V.runW(t));
  let a = sekoitaAsento(base, gait, smooth(6, 30, spd));
  { const kl = 1 - smooth(f[0] + 0.3, f[0] + 0.9, t);   // seisoessa jalat pysyvät K07:n loppuasennossa (ei liukumista); juoksu alkaa f_006 + 0.5
    if (kl > 0.001) for (const k of ['lx', 'ly', 'lk', 'jE', 'jT']) a[k] = sekoitaTaul(a[k], aE[k], kl); }
  // pää katsoo auringon putoamisen, sitten alas
  a.paa += 9 * smooth(T.tP, T.tP + 0.8, t);
  // kortti taskusta rintaan (hold-asento: kädet ja ylävartalo, jalat pohjasta)
  a.kortti = 0;
  const hold = TOIMINNOT.kortti(smooth(T.tP + 0.4, T.tP + 1.4, t));
  const hh = smooth(T.tP + 0.4, T.tP + 1.4, t) * (1 - smooth(f[0] + 0.35, f[0] + 1.05, t));   // käsi jää ilmaan sormet auki, laskee vasta sitten (ei pudota kättä irtoamisen aikana)
  if (hh > 0.001) {
    const b0 = a, hp = { ...hold, nousu: 0, paino: 0 };
    a = sekoitaAsento(a, hp, hh);
    for (const k of ['lx', 'ly', 'lk', 'jE', 'jT', 'zT', 'zE', 'paino', 'nousu', 'lasku']) a[k] = b0[k];   // jalat ja niihin vaikuttavat avaimet pohjasta (hold kestää nyt juoksun alkuun)
    a.kortti = 0;
    a.kE = lerp(a.kE, kOtto(f[0], t), hh);   // puristus -> sormet aukeavat
  }
  // kortti nostettu kasvojen eteen ja katse siinä ennen repäisyä; repäisyn jälkeen käsi jää tyhjänä ilmaan ja pää kääntyy kortin perään
  const raise = smooth(T.tP + 1.0, T.tP + 1.7, t) * (1 - smooth(f[0] + 0.35, f[0] + 1.05, t));
  if (raise > 0.001 && a.ikE) {
    a.ikE = [lerp(a.ikE[0], 0.85, raise), lerp(a.ikE[1], 5.4, raise), lerp(a.ikE[2] || 0, 100, raise), Math.max(a.ikE[3] || 0, raise)];
    if (a.ikT) a.ikT = [lerp(a.ikT[0], 0.7, raise), lerp(a.ikT[1], 5.1, raise), lerp(a.ikT[2] || 0, 110, raise), Math.max(a.ikT[3] || 0, raise)];
    a.paa += 7 * raise;
  }
  // puuskien vaste: kaikki yhden elementin tapahtumia
  const VASTE = [{ s1: 6, s2: 4, paa: -11, kaula: -6, vE: 10 }, { s1: -5, s2: -3, paa: -10, kaula: -6, vE: -12 }, { s1: 3, s2: 2, paa: -4, kaula: -2, vE: 8 },
    { s1: -3, s2: -2, paa: 7, kaula: 5, vE: -8 }, { s1: -10, s2: -6, paa: 6, kaula: 4, vE: 22 }, { s1: -6, s2: -8, paa: -9, kaula: -5, vE: 14 }];
  for (let i = 0; i < 6; i++) { const w = VASTE[i], e = 1.2 * g[i]; a.s1 += w.s1 * e; a.s2 += w.s2 * e; a.paa += w.paa * e; a.kaula += w.kaula * e; }
  a.lx -= 0.35 * g[4] * fs * -1 * (fs > 0 ? 1 : 1);
  // hiipiminen (käsi ojossa, kyyristyy): tyven-ikkunat + lähestyminen
  const sneak = smooth(T.tw0 - 0.3, T.tw0 + 0.3, t) * (1 - smooth(T.tL0, T.tF12 - 0.1, t));   // vain lopun lähestyminen (P64: keskellä ei kyyristelyä eikä kurotuksia tyhjään)
  const kauas = clamp(spd / 80, 0, 1);
  const lean = Math.max(0.25 * sneak, 0);   // lopun lähestyminen: kumarrus alle ~15 astetta
  a.s1 += 24 * lean; a.s2 += 28 * lean; a.kaula += 6 * lean; a.paa -= 16 * lean; a.ly -= 0.5 * lean; a.lx += 0.3 * lean;
  // polvilleen: f_008 jälkeen (kurottaa, kaatuu, nousee)
  const kn2 = 0;   // ei polvistumista lopussa (P64 jatko): kortti on koivun rungolla hänen rintansa korkeudella; alkup. win(T.tw1, T.tK1, T.tL0, T.tF12 - 0.1, t)
  //   // kyykistys kortin viereen (isku 4 -> 6), ylös nostossa (tL0 -> fermaatti_012)
  const kn = 0;   // ei polvistumista keskellä: polvistuu vain kerran lopussa (kn2)   // alas 1.0 s (ei nytkähdä), ylös 0.85 s
  const knP = Math.max(kn, 0.95 * kn2);
  if (knP > 0.001) { const b0 = a; a = sekoitaAsento(a, { ...ASENNOT.polvillaan }, knP); a.kallistus = 0; }   // rigin polvillaan-pohja (selkä lähes pysty), yksi käsi kurottaa korttiin; ei nelinkontin (ASENNOT.polvi: molemmat kädet maassa)
  // käsi painuu kortille: selkä taipuu syvemmälle kortin laskeutuessa (isku 6 -> A_025), nousee nostossa
  { const bow = 0 * smooth(T.tK1 - 0.3, T.tA25, t) * (1 - smooth(T.tL0, T.tF12 - 0.1, t)); a.s1 += 46 * bow; a.s2 += 22 * bow; a.paa += 10 * bow; a.lx += 0.2 * bow; a.ly -= 0.7 * bow; }
  // kurotus: käsi korttia kohti (kt = kortin tila); ei ennen f_006
  const swO = opt.ohitaReach ? 0 : V.seurW(t), sw = Math.max(swO, opt.ohitaReach ? 0 : V.seurW2(t)), el = sw > 0 ? V.seur.at(t) : 0;   // seuraa korttia: pää, katse, kaula kortin korkeuskulmaan
  if (sw > 0.001) { a.paa -= sw * clamp(0.5 * el, -22, 30); a.kaula -= sw * 0.2 * clamp(el, 0, 60); }
  let reach = 0;
  if (!opt.ohitaReach && kt) {
    const near = swO * (1 - smooth(110, 240, hypot(kt.x - x, kt.y - (y - 120))));   // kurottaa kun kortti on käden ulottuvilla, laskee kun karkaa
    const win = (a0, a1, b0, b1) => smooth(a0, a1, t) * (1 - smooth(b0, b1, t));
    // kurotus vain, kun kortti on käsivarren mitan päässä (lähimmän olan paikasta; taipuu alas enintään 110 px, takana oleva kortti on kauempana): muuten juoksu ja katse
    const ahead = fs * (kt.x - x), shY = y - HAHMO_H * lerp(0.76, 0.44, knP), dv = min(kt.y, G(kt.x) + 8) - shY;
    const dKort = hypot(ahead >= 0 ? ahead : -1.5 * ahead, dv > 0 ? max(0, dv - 110) : -dv);
    const prox = 1 - smooth(90, 130, dKort);
    reach = Math.max(   // vain lopussa: kurotus kortille (p_004 -> fermaatti_012); keskellä ei kurotuksia tyhjään
      0.95 * win(T.tw1 + 1.0, T.tL0 - 0.1, T.tF12 - 0.15, T.tF12 + 0.1),   // hidas kurotus: alkaa 1 s pysähtymisen (tw1) jälkeen ja kestää kunnes ote (tL0)   // käsi ojossa kohti korttia: lähestyminen, laskeutuu kortille (A_025), painaa, nostaa
      smooth(T.p[3], T.p[3] + 0.8, t) * (1 - smooth(T.tF12 + 0.0, T.tF12 + 0.25, t)) * 0.95);   // kortti leijuu
    reach *= (1 - kn * 0.8);
    if (reach > 0.001) {
      let tx = fs * (kt.x - x) / PH, ty = (y - kt.y) / PH;
      if (kt.tila === 'maa' || kt.tila === 'ilma') { /* kortin keskipisteeseen */ }
      if (kt.tila === 'maa' && t < p[2]) { if (sneak > 0.3) ty += 1.0; }                                       // (hyväksytty jakso ennallaan)
      else if (kt.tila === 'maa') ty += 0.1 + 1.1 * (1 - smooth(T.tK1, T.tA25, t));   // käsi kortin yläpuolella, laskeutuu hitaasti ja osuu A_025:ssä
      else if (kt.tila === 'nosto') ty += 0.12;
      const len = hypot(tx, ty) || 1, d = atan2(tx / len, -ty / len) / DR;
      const cont = (kt.tila === 'maa' || kt.tila === 'nosto') ? smooth(T.tK1, T.tA25, t) : 0, dd = lerp(d, 72, cont);   // kämmen tasaisena kortin päällä
      const wx = tx - sin(dd * DR) * 0.38 * KS, wy = ty + cos(dd * DR) * 0.38 * KS;
      const tre = 0.04 * V.puhal(t) * sin(37 * t) ;                          // puupuhaltimet: käden väre (puhaltimet-kanava)
      a.ikE = [wx, wy + tre, dd, clamp(reach, 0, 1)];
      const kEt = (kt.tila === 'maa' || kt.tila === 'nosto') ? lerp(lerp(4, 5, smooth(T.tK1, T.tA25, t)), 2, smooth(T.tL0 - 0.1, T.tL0 + 0.25, t)) : 4;   // auki -> lattea (paine) -> ote (nosto)
      a.kE = lerp(a.kE, kEt, clamp(reach * 1.4, 0, 1));
      const ley = reach * (kt.y > y - 80 ? 1 : 0.5);
      a.s1 += 8 * ley; a.s2 += 10 * ley; a.lx += 0.12 * ley;
    }
  }
  // suojaa kasvoja kädellä puuskassa (f_007, f_010, f_011); loikka kurottaen f_007:n jälkeen
  const sh = Math.max(win(f[4] - 0.45, f[4] + 0.05, f[4] + 0.6, f[4] + 1.3, t), win(f[5] - 0.4, f[5] + 0.1, f[5] + 0.5, f[5] + 1.1, t)) * (1 - kn);
  if (sh > 0.001) {   // puuska horjauttaa: kaukokäsi lentää sivulle tasapainoksi (rigin kadetLevalle, vain kaukokäsi; kämmen alas), ei niskalla eikä korvalla
    const lv = sekoitaAsento(a, TOIMINNOT.kadetLevalle(1, { pohja: a }), clamp(sh, 0, 1));
    for (const k of ['vT', 'kT', 'kmT', 'kPeiliT', 'kKiertoT']) if (lv[k] !== undefined) a[k] = lv[k];
    a.paa += 5 * sh;
  }
  a.s1 += 10 * win(f[1] + 0.1, f[1] + 0.35, f[1] + 0.6, f[1] + 0.95, t);
  // kortti on livahtanut pois (f_011 jälkeen -> subito_p_004): tyhjät kämmenet ylös rinnan edessä (rigin kammenet), ei elottomia käsiä; kurotus (p_004) ottaa vallan
  { const ty = win(f[5] + 1.0, f[5] + 1.6, p[2] - 0.15, p[2] + 0.45, t) * (1 - knP);
    if (ty > 0.001 && !opt.ohitaReach) { const kp = TOIMINNOT.kammenet(1, { pohja: a }); a = { ...sekoitaAsento(a, kp, ty), ilme: a.ilme }; } }
  // puuska 5: horjahdus
  a.lx -= 0.35 * g[4];
  // käännös vaiheittain: vartalo ja pää kääntyvät selin-asennon kautta, suunta vaihtuu selin kohdalla (f_007 + 1.3 .. 1.8)
  const selW = sin(PI * kFlip);
  // (ei selin-asentoa eikä ristihäivytystä: vartalo kiertyy kaanto-kanavalla frontaaliin, suunta vaihtuu vasta kun kierto on valmis, kuten k05/k06)
  // tyven: kuuntelee (pää kallistuu); kaksi seinää: pysähtyy kuin seinään
  a.kallistus = (a.kallistus || 0) + 7 * calm * (1 - sneak); a.paa -= 5 * calm * (1 - sneak) + 4 * wallv * (1 - sneak);
  // katse olan yli auringon suuntaan (lähikuva 1)
  const look = 0.12 * smooth(p[2] - 0.1, p[2] + 0.5, t) * (1 - smooth(p[2] + 2.0, p[2] + 2.9, t));   // katse pysyy kortissa, ei olan yli
  a.kaanto = lerp(a.kaanto, -0.38, look);
  const lb = win(f[1] + 0.45, f[1] + 0.9, f[1] + 1.3, f[1] + 1.6, t);
  a.kaanto = lerp(a.kaanto, -0.38, lb);
  a.s1 += 14 * lb; a.s2 += 10 * lb; a.paa += 8 * lb;   // kortti jaloissa: katse alas ja kumartuu heti
  const ala = Math.max(lb, sneak * (kt && kt.tila === 'maa' ? 1 : 0), knP);
  a.paa += 6 * sneak * (kt && kt.tila === 'maa' ? 1 : 0);   // katsoo olan yli ohi livahtanutta korttia ennen käännöstä
  // pää nousee korkean kaistan mukana (melodia-kerros): katse ja pää
  const hk = V.henki(t);
  // (ei pään liikettä korkean kaistan mukana: Niko 16.12. nyökkäykset pois)
  // lopun asennot: ote kortista rintaan (kädet yhteen rinnan korkeudella), ryhti nousee
  const grab = smooth(T.tF12, T.tF12 + 0.35, t), press = smooth(T.tF12 + 0.2, T.tF12 + 0.8, t);
  if (grab > 0.001 && !opt.ohitaReach) {
    // pito: kortti vyötärön korkeudella, katse kortissa; sitten oikea käsi vie sen rintataskuun (k02:n POTKU), vapaa käsi irtoaa; lopuksi käsi laskee
    const tk = TOIMINNOT.korttiTaskuun({ ...a, kortti: 0 }, 0);   // vaihe 0 = kortti kädessä rinnan edessä (rigin oma pito)
    const cE = tk.ikE.slice(0, 3), cT = [1.2, 3.5, 130];
    const wE = max(a.ikE[3] || 0, press), wT = press * (1 - smooth(T.tF12 + 0.3, T.tF12 + 0.9, t));
    a.ikE = [lerp(a.ikE[0], cE[0], press), lerp(a.ikE[1], cE[1], press), lerp(a.ikE[2] || 0, cE[2], press), wE];
    a.ikT = [lerp(a.ikT[0], cT[0], press), lerp(a.ikT[1], cT[1], press), lerp(a.ikT[2] || 0, cT[2], press), wT];
    a.kE = lerp(a.kE, tk.kE, press); a.kT = lerp(a.kT, 2, press * (1 - smooth(T.tF12 + 0.3, T.tF12 + 0.9, t)));
    a.s1 += -6 * press; a.s2 += 10 * press; a.paa += 12 * press;
    if (t >= T.tH1) {   // rigin kortti vaihtuu kohtauksen kortin tilalle (sama koko, paikka ja kulma); kortti jää käteen loppuun
      a.kortti = 1; a.korttiKulma = tk.korttiKulma; a.korttiKierto = 0; a.zE = tk.zE;
      a.korttiKoko = WC / (0.64 * PH);   // rigin kortin leveys px = 0.64 * PH * korttiKoko = WC
      a.korttiKuva = korttiKuvaKehoon({ valittu: 0, kaydyt: [1, 2, 3], kuluma: 0.5, takapuoli: true });   // sama takapuoli (6.12.) kuin lentävällä kortilla
    }
  }
  // katse kortissa heti pysähtyessä (tw1) ja siitä eteenpäin: pää alas kohti kortin paikkaa rungolla, silmät alas
  const gz = smooth(T.tw1 - 0.2, T.tw1 + 0.5, t) * (1 - smooth(T.tF12 + 0.5, T.tF12 + 0.9, t));
  a.paa += 13 * gz; a.kaula += 4 * gz;
  // ilme
  let il = sekoitaIlme(ILMEET.lepo, ILMEET.paatos, 0.5 * (1 - smooth(T.tP + 0.2, T.tP + 1.0, t)));
  il = sekoitaIlme(il, ILMEET.ihmetys, S.ennakoi([T.tP], t, { ennen: 0.001, jalkeen: 1.3, muoto: 'pehmea' }) * 0.9);
  il = sekoitaIlme(il, ILMEET.orpo, 0.4 * smooth(T.tP + 0.8, T.tP + 1.4, t) * (1 - smooth(f[0] - 0.1, f[0] + 0.1, t)));
  const hata = smooth(f[0], f[0] + 0.25, t) * (1 - smooth(p[1], p[1] + 0.8, t) * 0.5) * (1 - calm * 0.5);
  il = sekoitaIlme(il, HATA, hata * 0.85);
  il = sekoitaIlme(il, KESKITTYY, sneak * 0.8);
  il = sekoitaIlme(il, { ...ILMEET.suru, kulmaSisa: 1, luomiAukko: 0.6 }, kn * 0.7);
  il = sekoitaIlme(il, { ...HATA, kulmaUlko: 0.2, luomiAukko: 0.85, suuAukko: 0.12, katseX: -0.9, katseY: 0.05 }, look * 0.9);
  il = sekoitaIlme(il, HELPOTUS, smooth(T.tF12 + 0.15, T.tF12 + 0.9, t));
  il = sekoitaIlme(il, { ...il, katseY: lerp(il.katseY, -0.2, clamp((hk - 0.4) * 2, -1, 1) * 0.5 + 0.5) }, 0.0);
  il = sekoitaIlme(il, { ...il, katseY: 0.5, katseX: 0 }, 0.85 * ala);   // katse kortissa
  a.kaanto *= abs(1 - 2 * kFlip);   // kierto: katsesuunta -> frontaali (kFlip 0.5, suunta vaihtuu) -> uusi katsesuunta
  if (sw > 0.001) il = sekoitaIlme(il, { ...il, katseY: -clamp(el / 50, -1, 1) * 0.9 }, 0.8 * sw);   // katse kortissa
  il = sekoitaIlme(il, { ...il, katseY: 0.5, katseX: 0 }, 0.85 * gz);
  a.ilme = il;
  return { a, suunta, sxFlip, fs, x, y, spd, g, kFlip };
}

// ---------------- piirto ----------------
function korttiPiirto(c, k, Wc = WC) {
  c.save(); c.translate(k.x, k.y); c.rotate(k.tilt || 0); c.scale(1, k.sq); c.rotate(k.rho); c.scale(max(abs(k.sx), 0.04), 1);
  piirraKorttiEsine(c, { x: 0, y: 0, leveys: Wc, kulma: 0, valittu: 0, kaydyt: [1, 2, 3], kuluma: k.kulu, takapuoli: k.sx < 0 });
  if (k.ryppy > 0.01) ryppy(c, Wc, k.ryppy);
  { // kuun/tähtien valo (vasemmalta) osuu vaaleaan korttiin: viileä valo reunalla, kortti = yön vaalein pinta
    const H = Wc / 1.45, g = c.createLinearGradient(-Wc / 2, -H / 2, Wc / 2, H / 2);
    g.addColorStop(0, 'rgba(225,235,255,0.30)'); g.addColorStop(0.55, 'rgba(225,235,255,0.06)'); g.addColorStop(1, 'rgba(225,235,255,0)');
    c.globalCompositeOperation = 'lighter'; c.fillStyle = g; c.fillRect(-Wc / 2, -H / 2, Wc, H);
  }
  c.restore();
}
function ryppy(c, W, r) {   // rypistetty kortti: taitokset ja varjot alariville ja reunoille (iso kotikuva pysyy ehjänä)
  const H = W / 1.45, a = clamp(r, 0, 1);
  c.save(); c.beginPath(); c.rect(-W / 2, -H / 2 + H * 0.58, W, H * 0.42); c.clip();
  c.lineCap = 'round';
  const li = [[-0.48, 0.1, 0.42, 0.34], [-0.42, 0.42, 0.46, 0.15], [-0.2, 0.46, 0.1, 0.06], [-0.46, 0.28, -0.1, 0.46], [0.05, 0.12, 0.48, 0.46], [-0.3, 0.2, 0.3, 0.5]];
  for (const [x0, y0, x1, y1] of li) {
    c.strokeStyle = `rgba(52,44,60,${0.55 * a})`; c.lineWidth = max(0.5, W * 0.016);
    c.beginPath(); c.moveTo(x0 * W, (y0 - 0.5) * H); c.lineTo(x1 * W, (y1 - 0.5) * H); c.stroke();
    c.strokeStyle = `rgba(255,255,255,${0.6 * a})`; c.lineWidth = max(0.4, W * 0.008);
    c.beginPath(); c.moveTo(x0 * W + W * 0.01, (y0 - 0.5) * H + W * 0.008); c.lineTo(x1 * W + W * 0.01, (y1 - 0.5) * H + W * 0.008); c.stroke();
  }
  c.restore();
  // taittunut kulma ja reunan aaltoilu
  c.fillStyle = `rgba(216,208,190,${a})`; c.beginPath(); c.moveTo(W / 2, H / 2); c.lineTo(W / 2 - W * 0.2, H / 2); c.lineTo(W / 2, H / 2 - H * 0.28); c.closePath(); c.fill();
  c.strokeStyle = `rgba(52,44,60,${0.5 * a})`; c.lineWidth = max(0.5, W * 0.012); c.beginPath(); c.moveTo(W / 2 - W * 0.2, H / 2); c.lineTo(W / 2, H / 2 - H * 0.28); c.stroke();
}

function piirra(K, t, S, V) {
  const T = V.T, f = T.f, p = T.p;
  const calm = V.calmSoft(t);
  const g = [0, 1, 2, 3, 4, 5].map((i) => V.pf(i, t));
  const ws = V.ws(t);
  // yön tulo: sama maasto, väripaletti liukuu ruskasta kaamokseen portaattomasti koko maisemassa yhtä aikaa (pudotus_002 -> subito_f_006); tähdet syttyvät
  const yo = smooth(T.tP + 0.15, f[0] - 0.05, t);
  const pal = yo >= 1 ? PK : sekoitaPaletti(PAL_RUSKA, PK, yo);
  const uS = smooth01((t - T.tP) / (f[0] - 0.05 - T.tP));   // aurinko jatkaa K07:n loppuasennosta (y 592, nopeus 0) pehmeästi jonon taakse, sama väli kuin yö (yo)
  const tahdet = clamp(0.6 + 0.4 * V.tuike(t), 0, 1) * smooth(T.tP + 0.5, f[0] + 0.1, t);
  const alkuR = smooth(T.tP, f[0] - 0.1, t);   // tuuli, lumi ja hiutaleet alkavat vähitellen (pudotus_002 -> subito_f_006)
  const wsV = (d) => V.wsT.at(t - d) * alkuR;
  let kt = V.kortti.tila(t);
  if (kt.pin > 0) {   // kiinnityskohta rungolla: 0,31 rungon pituudesta latvasta alas, jolloin runko jatkuu kortin ylle (yli 1/3) ja oksat/lehdet näkyvät sen yläpuolella
    const b = KOIVUT[PINB], yTop = runkoY1(K, b, 1), yBase = runkoY1(K, b, 0), yPin = yTop + 0.31 * (yBase - yTop);
    kt = { ...kt, x: kt.x + (runkoX1(K, b) - V.pinX) * kt.pin, y: kt.y + (yPin - V.pinY) * kt.pin };
  }   // kortti rungon kohdalle (nimellinen PINX -> todellinen)
  const HA = heroAsento(t, V, S, kt);

  // kuu: valonlähde (valo.kohti = vasemmalla, matalalla). Nousee tunturien takaa samaa yön tulo -muuttujaa (yo) seuraten; kirkastuu kun yö saapuu.
  // Ohut kehä + pehmeä halo, ei hehkupalloa. kuuNak 0..1 = kuinka voimakkaasti kuu valaisee (ohjaa varjon alfaa ja pituutta, painanteita)
  const kuuNak = smooth(0.35, 0.95, yo);
  const kuuNae = smooth(T.tP + 1.2, f[0] + 0.3, t);   // yksi valo kerrallaan: kuu tulee näkyviin vasta kun aurinko on kokonaan laskenut (aurinko piilossa tP+~0.9 jälkeen)
  if (kuuNae > 0.005) K.taso(30, (c) => {
    const kx = MOON.x, ky = 760 - (760 - MOON.y) * smooth(0, 1, yo);   // nousu tunturijonon taakse -> kuu vasemmalla (kiinteä paikka MOON)
    c.save(); c.globalAlpha = kuuNae;
    K.kiekko(c, { x: kx, y: ky, r: 24, vari: '#D3D9EC', kehat: [{ r: 3.4, vari: 'rgba(96,112,168,0.07)' }, { r: 2.2, vari: 'rgba(126,142,196,0.12)' }, { r: 1.45, vari: 'rgba(170,184,224,0.30)' }] });
    c.restore();
  });
  // vastavalo yöllä: kuu vasemmalla matalalla -> etupuoli tummempi ja sinisempi, selkään kylmä reunavalo, pitkä varjo oikealle (päivä = lähtöarvot)
  { const V0 = (K.valo0 = K.valo0 || { ...K.valo, heitto: [...K.valo.heitto] }), n = kuuNak;
    K.valo.savy = lerp(V0.savy, 0.62, n); K.valo.reuna = lerp(V0.reuna, 0.85, n);
    K.valo.heitto = [lerp(V0.heitto[0], HEITTO_YO[0], n), lerp(V0.heitto[1], HEITTO_YO[1], n)]; K.valo.varjo = sekoitaVari(V0.varjo, '#070B1E', n); }   // varjon väri liukuu jatkuvasti yön mukana
  // esinevarjot (13b): kivet, vaivaiskoivu ja etualan varvut heittävät varjon samalla valolla kuin hahmo (K.valo.heitto: päivä = aurinko vasemmalla, yö = kuu vasemmalla).
  // Kuunvalossa varjo on sininen ja himmeämpi kuin päivällä; väri ja voima liukuvat samalla yo-kanavalla kuin muu yö.
  const objVarjo = sekoitaVari(K.valo0.varjo, '#16215A', kuuNak), objVoima = lerp(0.65, 0.5, kuuNak);
  const esineVarjo = (c, o, piirraSil) => { const [xa, ya, xb] = o.kehys, off = o.y - G(o.x);   // maa(X) = sama rinteen funktio kuin maan piirrossa (+ esineen oma siirtymä rinteessä)
    varjoMaahan(c, { xa, xb, hmax: max(8, o.y - ya), y0: o.y, maa: (X) => G(X) + off, sx: K.valo.heitto[0], sy: K.valo.heitto[1], piirra: piirraSil, vari: objVarjo, alfa: objVoima + 0.1 }); };
  const koivuTaipuma = clamp(0.5 * clamp(wsV(0.3), -1, 1) + 1.0 * g[3], -1.2, 1.2);
  // keksimättömät tummat soikiot (varvikko-/laikkukaistaleet ilman heittäjää) luetaan toiseksi varjoksi: pois koko kohtauksesta (13b, Niko 7.12.)
  const palK = { ...pal, lakiLaikku: 'rgba(0,0,0,0)', rinneLaikku: 'rgba(0,0,0,0)' };
  maisema(K, t, palK, { tahdet, tuike: V.tuike(t), tuuli: clamp(wsV(0.6), -1, 1), ...(t < f[0] + 0.05 ? { aurinko: { x: 430, y: 592 + 300 * uS, r: 46 } } : {}),
    // metsänrajan kuusten ja koivujen heittovarjot (tunturi.js piirtää puut tasolla 1.15, rinteen/maan takana): varjo rinteen tasolle PUIDEN ALLE, puiden paikka muunnettu tasolta 1.15 tasolle RINNE_D
    tokka: (c, KK) => {
      const tw = clamp(wsV(0.6), -1, 1), D1 = 1.15;
      const p0 = K.tasolle(K.nakyma(0, 0, D1), RINNE_D), px = K.tasolle(K.nakyma(1, 0, D1), RINNE_D), py = K.tasolle(K.nakyma(0, 1, D1), RINNE_D);
      c.save(); c.transform(px[0] - p0[0], 0, 0, py[1] - p0[1], p0[0], p0[1]);
      for (let i = 0; i < 14; i++) {
        const x = 1560 + i * 48 + 30 * hash(i * 2.3), yb = lakiY(x) + 40 + 30 * hash(i * 4.1), h = 170 + 170 * hash(i * 6.7), koivu = hash(i * 9.1) < 0.35;
        esineVarjo(c, { x, y: yb, leike: null, kehys: [x - h * 0.3, yb - h, x + h * 0.3, yb] }, (b) => {
          if (koivu) K.koivu(b, { x, y: yb, h: h * 0.9, siemen: i + 3, tuuli: tw * 0.5, runko: '#000', runkoV: '#000', laikku: '#000', lehti: '#000', lehtiValo: '#000' });
          else K.kuusi(b, { x, y: yb, h, siemen: i + 1, tuuli: tw * 0.4, vari: '#000', leveys: 0.3 });
        });
      }
      c.restore();
    },
    laki: (c, KK) => {
      // kivien heittovarjot (tunturi.js:n lakikivet ja lisäkivi)
      for (const [x, r, s] of [...TUNTURI_KIVET, ...LISAKIVET]) esineVarjo(c, { x, y: G(x) + 6, kehys: [x - r * 1.4, G(x) + 6 - r * 1.2, x + r * 1.4, G(x) + 6] }, (b) => kivi(b, KK, { x, y: G(x) + 6, r, vari: '#000', siemen: s }));
      // lisäkivi (kortti vierii kiveltä kiville)
      for (const [x, r, s] of LISAKIVET) kivi(c, K, { x, y: G(x) + 6, r, vari: pal.kivi, valoVari: pal.kiviV, lumi: P.kiviLumi, siemen: s });
      // maan pinnan lumiliehu: matala-kaista ja tuulen integraali (basso = maa)
      const mm = V.matala(t), xw = V.Xw.at(t);
      c.fillStyle = P.lumijuova;
      for (let i = 0; i < 26; i++) {
        const hv = hash(i * 2.3), x = 500 + ((hash(i * 7.1) * 1600 + xw * (0.35 + 0.4 * hv)) % 1600 + 1600) % 1600;
        const y = G(x) + 5 + 34 * hash(i * 5.7), len = 22 + 46 * hash(i * 3.9);
        c.globalAlpha = clamp(0.5 * mm + 0.1, 0, 0.55) * (1 - 0.9 * V.wall(t)) * alkuR; c.beginPath(); c.ellipse(x, y, len / 2, 1.6, 0, 0, TAU2); c.fill();
      }
      c.globalAlpha = 1;
      // lumijuova kivestä (puuska 3): lumilakki kiven päällä, irtoaa ja lentää oikealle ylös
      const yk = G(KIVI.x) + 6, u = t - f[2];
      if (u < 0.05) { c.fillStyle = P.lumijuova; c.globalAlpha = 0.3; c.beginPath(); c.ellipse(KIVI.x - 2, yk - KIVI.r * 0.9, KIVI.r * 1.0, KIVI.r * 0.22, 0, 0, TAU2); c.fill(); c.globalAlpha = 1; }
      if (u > -0.12 && u < 1.8) {
        c.fillStyle = P.lumijuova;
        for (let i = 0; i < 34; i++) {
          const hv = hash(i * 3.1), uu = clamp(u * (0.7 + 0.6 * hv) - 0.05 * hash(i * 7.7), 0, 2);
          const x = KIVI.x - KIVI.r + 2 * KIVI.r * hash(i * 5.3) + 260 * uu * (0.6 + hv) - 60 * uu * uu;
          const y = yk - KIVI.r + 4 * sin(i) - 70 * uu * (0.4 + hash(i * 2.2)) + 30 * uu * uu;
          c.globalAlpha = clamp(1 - uu / 1.6, 0, 1) * smooth(-0.12, 0, u); c.beginPath(); c.ellipse(x, y, 3 + 5 * uu, 1.5, -0.3, 0, TAU2); c.fill();
        }
        c.globalAlpha = 1;
      }
    },
    etu: (c, KK) => {
      // ruskanlehdet pyörteenä (puuska 6)
      const u = t - f[5];
      if (u > -0.1 && u < 2.2) {
        for (let i = 0; i < 26; i++) {
          const hv = hash(i * 4.3), uu = clamp(u - 0.15 * hv, 0, 2.2);
          const x = 900 - 100 + 900 * hash(i * 1.9) + 520 * uu * (0.6 + hv) - 520, y = 1060 - 240 * uu * (0.5 + hash(i * 6.1)) + 50 * sin(5 * uu + i);
          c.save(); c.translate(x, y); c.rotate(-6 * uu + i); c.globalAlpha = clamp(1.6 - uu * 0.7, 0, 1) * smooth(-0.1, 0.05, u);
          c.fillStyle = i % 2 ? pal.pensasV : pal.pensas; c.beginPath(); c.ellipse(0, 0, 9, 4, 0, 0, TAU2); c.fill(); c.restore();
        }
      }
    },
  });

  // vaivaiskoivu (puuska 4); lehdet irti ja kulkevat tuulen mukana, pysähtyvät seinässä ja putoavat
  K.taso(KOIVU.D, (c, KK) => {
    const u = t - f[3];
    esineVarjo(c, { x: KOIVU.x, y: G(KOIVU.x) + 14, kehys: [KOIVU.x - 90, G(KOIVU.x) + 14 - 80, KOIVU.x + 90, G(KOIVU.x) + 14] },   // vaivaiskoivun heittovarjo (sama muoto ja taipuma kuin pensaalla)
      (b) => pensas(b, KK, { x: KOIVU.x, y: G(KOIVU.x) + 14, w: 110, h: 46, siemen: 5, taipuma: koivuTaipuma, vari: '#000', oksa: '#000', irti: 0.5 * smooth(f[3] - 0.05, f[3] + 0.3, t) }));
    pensas(c, KK, { x: KOIVU.x, y: G(KOIVU.x) + 14, w: 110, h: 46, siemen: 5, taipuma: clamp(0.5 * clamp(wsV(0.3), -1, 1) + 1.0 * g[3], -1.2, 1.2), vari: pal.pensas, valoVari: pal.pensasV, oksa: pal.oksa, irti: 0.5 * smooth(f[3] - 0.05, f[3] + 0.3, t) });
    if (u > -0.05) {
      const dX = V.Xw.at(t) - V.Xw.at(f[3]), dY = V.Yw.at(t) - V.Yw.at(f[3]);
      for (let i = 0; i < 14; i++) {
        const a0 = u - 0.04 * i; if (a0 < 0) continue;
        const h1 = hash(i * 2.7), h2 = hash(i * 3.3), h3 = hash(i * 5.1), h4 = hash(i * 1.9);
        const lift = 36 * h3 * (1 - exp(-a0 * 1.4));
        let x = KOIVU.x - 22 + 44 * h1 + (0.25 + 0.45 * h2) * dX * 0.5 * (1 - exp(-a0 * 3)), y = G(KOIVU.x) - 14 - lift + (0.5 + h4) * dY * 0.55;
        const gy = G(x) + 10 + 4 * h2; let al = 1;
        if (y > gy) { y = gy; al = 1 - smooth(T.p[1] + 2.5, f[5] + 1.5, t); }
        c.globalAlpha = al; c.fillStyle = i % 2 ? pal.pensasV : pal.pensas;
        c.beginPath(); c.ellipse(x, y, 6.5, 3.2, 3 * a0 * (y < gy ? 1 : 0) + i, 0, TAU2); c.fill();
      }
      c.globalAlpha = 1;
    }
  });

  // Kullervo ja kortti (sama taso: sama parallaksi)
  K.taso(1, (c, KK) => {
    const h = HA;
    // kortti makaa/nousee käden alla: piirretään ennen hahmoa (kämmen kortin päällä), nostossa (tL0) liukuu hahmon eteen
    const under = t >= T.cr18 && t < T.tL0 + 0.3;
    if (under) korttiPiirto(c, kt);
    // kortin paikka kädessä: ote (hahmoX palauttaa otteet tason koordinaateissa)
    c.save(); c.translate(h.x, 0); c.scale(max(abs(h.sxFlip), 0.04), 1); c.translate(-h.x, 0);
    const w = (d) => clamp(wsV(d), -1, 1) * -h.suunta;           // suhteessa katseen suuntaan
    { const s0 = max(abs(h.sxFlip), 0.04);   // hahmon heittovarjo: lähtee jalkaterien kosketuksesta, kuusta poispäin, taipuu rinteen mukaan
      varjoMaahan(c, { xa: h.x - 0.7 * HAHMO_H, xb: h.x + 0.7 * HAHMO_H, hmax: 1.08 * HAHMO_H, y0: h.y, maa: (X) => G(X) + (h.y - G(h.x)), sx: K.valo.heitto[0], sy: K.valo.heitto[1],
        flipX: h.x, flipS: s0, vari: objVarjo, alfa: lerp(0.1, 0.6, kuuNak),
        piirra: (b) => piirraKeho(b, { x: h.x, y: h.y, korkeus: HAHMO_H, asento: h.a, suunta: h.suunta, tuuli: w(0), tuuliHelma: clamp(w(0.55), -1, 1), tuuliTukka: clamp(w(0.2), -1, 1), maa: false, alhaalta: 0, talvi: 0, siluetti: '#000' }) }); }
    const r = hahmoX(c, KK, { x: h.x, y: h.y, korkeus: HAHMO_H, suunta: h.suunta, asento: h.a, tuuli: w(0),
      tuuliHelma: clamp(w(0.55) + 0.9 * g[0] * -h.suunta * -DIR[0] * 0 + 0.0, -1, 1), tuuliTukka: clamp(w(0.2), -1, 1), varjoAlfa: 0 });
    c.restore();
    // kortti
    let k = { ...kt };
    const ote = r && r.otteet ? r.otteet : null;
    const sx = (px) => px;   // litteä käännös: otteet on jo mapattu tason koordinaatteihin
    if (t < T.tRel || (kt.tila === 'kasi')) {
      if (ote) {
        const kor = 1;   // kortti on kädessä jo ensimmäisessä ruudussa (K07:n loppu), ei ilmesty
        k.x = ote.E[0] + h.suunta * 5; k.y = ote.E[1] - 7; k.rho = 0.25 * h.suunta * -1; k.sq = 1;
        k.scaleIn = kor;
        if (kor > 0.01) { c.save(); c.translate(k.x, k.y); c.scale(kor, kor); c.translate(-k.x, -k.y); korttiPiirto(c, k); c.restore(); }
      }
    } else {
      // varjo maahan (korkeuden mukaan) ja kortti
      const gy = G(k.x) + 11, ero = clamp((gy - k.y) / 330, 0, 1);
      if (t < T.tF12) {   // kortin heittovarjo: kortin siluetti heitetään kuusta poispäin maan pintaan (sama heitto ja rinteen funktio kuin hahmolla), korkealla himmeämpi
        const y0 = G(k.x) + 12, hmaxK = max(8, y0 - k.y + WC * 0.8);
        varjoMaahan(c, { xa: k.x - WC, xb: k.x + WC, hmax: hmaxK, y0, maa: (X) => G(X) + 12, sx: K.valo.heitto[0], sy: K.valo.heitto[1], vari: objVarjo, alfa: lerp(0.1, 0.55, kuuNak) * (1 - 0.7 * ero),
          piirra: (b) => { b.translate(k.x, k.y); b.rotate(k.tilt || 0); b.scale(1, k.sq); b.rotate(k.rho); b.scale(max(abs(k.sx), 0.04), 1); b.beginPath(); b.rect(-WC / 2, -HC / 2, WC, HC); b.fillStyle = '#000'; b.fill(); } }); }
      const aU = (under ? smooth(T.tL0, T.tL0 + 0.3, t) : 1) * (1 - smooth(T.tH1 + 0.04, T.tH1 + 0.16, t));   // rigin kortti on jo samassa kohdassa (tH1), iso häipyy sen päältä
      if (t >= T.tF12) {   // nappaus: kortti siirtyy rigin kortin paikkaan ja kulmaan samassa koossa (rigin pito: TOIMINNOT.korttiTaskuun vaihe 0)
        const u = smooth(T.tF12, T.tF12 + 0.35, t), hk = smooth(T.tH0, T.tH1, t);
        if (ote) {
          const Hp = HAHMO_H / 7.5, sg = h.suunta, tk = TOIMINNOT.korttiTaskuun({ ...h.a, kortti: 0 }, 0);
          const ang = ((h.a.ikE || [0, 0, 160])[2] || 160) * PI / 180, ku = (tk.korttiKulma ?? 26) * PI / 180;
          const hx = [Math.sin(ang), -Math.cos(ang)], hy = [-hx[1], hx[0]], up = [hx[0] * Math.cos(ku) - hx[1] * Math.sin(ku), hx[0] * Math.sin(ku) + hx[1] * Math.cos(ku)], rt = [up[1], -up[0]];
          const KWr = WC / Hp, KHr = HC / Hp;   // rigin kortin mitat rigin yksikköinä (kuten a.korttiKoko)
          const d = [0, 1].map((i) => hx[i] * 0.04 * KS + hy[i] * -0.01 * KS + rt[i] * 0.28 * KWr + up[i] * (-0.07 + 0.5 * KHr));
          const cx = ote.E[0] + sg * d[0] * Hp, cy = ote.E[1] - d[1] * Hp, rho = Math.atan2(-rt[1], sg * rt[0]);
          const mx = 0.5 * (ote.E[0] + ote.T[0]), my = 0.5 * (ote.E[1] + ote.T[1]) - 3;
          const px = lerp(mx, cx, hk), py = lerp(my, cy, hk);
          k.x = lerp(kt.x, px, u); k.y = lerp(kt.y, py, u); k.rho = lerp(kt.rho, rho, smooth(T.tF12 + 0.1, T.tH1, t)); k.sq = 1;
          k.ryppy = 0.6 * smooth(T.tF12 + 0.1, T.tF12 + 0.4, t) * (1 - hk); k.kulu = 0.5;
        }
      }
      // kortti kääntyy itseään kohti noston aikana (katsoja näkee takapuolen: reunatysten 90 asteessa)
      if (t >= T.tL0 + 0.3) { const ang = PI * smooth(T.tL0 + 0.5, T.tF12 + 0.8, t); k.thx = ang; k.sx = cos(ang); }
      if (aU > 0.001) { c.globalAlpha = aU; korttiPiirto(c, k, WC); c.globalAlpha = 1; }
      if (aU > 0.001 && t >= T.tH0 - 0.3) {   // hahmon yösävy (hahmoX: gradientti vari -> varjo, alfa savy, valon suunnasta) lentävälle kortille liu'un aikana, jatkuva rigin kortin sävyyn
        const V = K.valo, Lh = V.kohti, Rr = 0.75 * HAHMO_H, cxh = h.x, cyh = h.y - 0.525 * HAHMO_H;
        const sg = clamp(0.5 + ((k.x - cxh) * Lh[0] + (k.y - cyh) * Lh[1]) / (0.8 * Rr), 0, 1);
        const c1 = vari2(V.vari), c2 = vari2(V.varjo);   // vari2: hex/rgba -> [r,g,b,a]
        const col = c1.map((v, i) => Math.round(lerp(v, c2[i], sg)));
        c.save(); c.translate(k.x, k.y); c.rotate(k.tilt || 0); c.scale(1, k.sq); c.rotate(k.rho);
        c.globalAlpha = aU * V.savy * smooth(T.tH0 - 0.3, T.tH1, t); c.fillStyle = `rgb(${col[0]},${col[1]},${col[2]})`;
        c.beginPath(); c.rect(-WC / 2 * max(abs(k.sx), 0.04), -HC / 2, WC * max(abs(k.sx), 0.04), HC); c.fill(); c.restore();
      }
    }
  });

  // etualan kivet ja varvut (lähempänä kuin hahmo, tummat siluetit): syvyyden etutaso; varvut taipuvat tuulen mukana ja palaavat inertialla
  K.taso(0.72, (c, KK) => {
    const tw = clamp(wsV(0.3), -1, 1);
    for (let i = 0; i < 12; i++) {
      const x = 640 + 150 * i + 40 * hash(i * 3.3), yy = G(x) + 190 + 40 * hash(i * 5.1);
      if (i % 3 === 0) esineVarjo(c, { x, y: yy, leike: null, kehys: [x - 60, yy - 60, x + 60, yy + 4] }, (b) => kivi(b, KK, { x, y: yy, r: 20 + 14 * hash(i * 1.7), vari: '#000', siemen: i + 30 }));
      else esineVarjo(c, { x, y: yy, leike: null, kehys: [x - 100, yy - 90, x + 100, yy + 4] }, (b) => pensas(b, KK, { x, y: yy, w: 80 + 40 * hash(i), h: 30 + 18 * hash(i * 2.1), siemen: i + 40, taipuma: clamp(0.7 * tw + 0.5 * gAll0 * (tw < 0 ? -1 : 1), -1.2, 1.2), vari: '#000', oksa: '#000' }));
      if (i % 3 === 0) kivi(c, KK, { x, y: yy, r: 20 + 14 * hash(i * 1.7), vari: pal.etu, valoVari: pal.etuV, lumi: P.kiviLumi, siemen: i + 30 });
      else pensas(c, KK, { x, y: yy, w: 80 + 40 * hash(i), h: 30 + 18 * hash(i * 2.1), siemen: i + 40, taipuma: clamp(0.7 * tw + 0.5 * gAll0 * (tw < 0 ? -1 : 1), -1.2, 1.2), vari: pal.etuPensas, valoVari: pal.etuPensasV, oksa: pal.etu });
    }
  });
  // tuuli: lumi ja lehdet lentävät kaarevia ratoja kolmella syvyystasolla (ruutukoordinaatit). Rata = tuulen integraali (Xw, Yw)
  // + kaareva pystyheilahdus, jonka amplitudi seuraa tuulen voimaa; häntä piirretään saman radan aiemmista pisteistä.
  // Puuskat (subito f) tihentävät hiutaleita ja lehtiä; seinässä (subito p_003, p_005) tuuli ja hiukkaset pysähtyvät ja putoavat.
  const gAll0 = clamp(g.reduce((q, v) => q + v, 0), 0, 1);
  const gAll = clamp(g.reduce((s, v) => s + v, 0), 0, 1);
  const tiheys = clamp(0.4 + 0.55 * gAll + 0.25 * abs(V.wsT.at(t)), 0.3, 1) * alkuR;
  const TUULI_KERROS = [[0.5, 44, 3.6, 1.15, 0.85, 0.5, 0], [0.9, 52, 2.4, 0.7, 0.65, 0.35, 1], [1.7, 70, 1.5, 0.35, 0.45, 0.25, 2]];
  for (const [D, n, koko, kerroin, alfa, lehtiOsuus, kerrosI] of TUULI_KERROS) {
    K.taso(D, (c) => ruudussa(c, K, D, (cc) => {
      const sijainti = (tt, i, a, b, s) => {
        const dxx = V.Xw.at(tt), dyy = V.Yw.at(tt), w = V.wsT.at(tt);
        const curl = (22 + 70 * abs(w)) * sin(0.0042 * dxx * kerroin * s + 6.28 * a + 1.7 * dyy / 60);
        const x = (((a * 2200 + dxx * kerroin * s) % 2200) + 2200) % 2200 - 140;
        const y = ((((b * 1240 + dyy * kerroin * (0.6 + s * 0.6)) % 1240) + 1240) % 1240) - 80 + curl;
        return [x, y];
      };
      cc.lineCap = 'round';
      for (let i = 0; i < n; i++) {
        const a = hash(i * 3.7 + D * 11), b = hash(i * 5.3 + D * 7), s = 0.55 + 0.9 * hash(i * 1.9), hv = hash(i * 9.1);
        if (hv > tiheys) continue;
        const leaf = hash(i * 2.9 + kerrosI) < lehtiOsuus * 0.35;
        const [x, y] = sijainti(t, i, a, b, s);
        const w = abs(V.wsT.at(t)), al = alfa * (0.55 + 0.45 * hv) * smooth(0, 0.25, tiheys - hv * 0.7);
        if (leaf) {
          const rot = 0.016 * V.Xw.at(t) * kerroin * s + i, sc = 0.35 + 0.65 * abs(cos(rot * 0.7));
          cc.save(); cc.translate(x, y); cc.rotate(rot); cc.scale(1, sc); cc.globalAlpha = al;
          cc.fillStyle = i % 2 ? pal.pensasV : pal.lehtiValo; cc.beginPath(); cc.ellipse(0, 0, koko * 2.4 * s, koko * 1.2 * s, 0, 0, TAU2); cc.fill(); cc.restore();
        } else {
          const p1 = sijainti(t - 0.045 * (0.5 + w), i, a, b, s), p2 = sijainti(t - 0.1 * (0.5 + w), i, a, b, s);
          cc.globalAlpha = al; cc.strokeStyle = P.lumijuova; cc.lineWidth = koko * s * 0.9;
          if (hypot(x - p2[0], y - p2[1]) > 3 && hypot(x - p2[0], y - p2[1]) < 260) { cc.beginPath(); cc.moveTo(x, y); cc.quadraticCurveTo(p1[0], p1[1], p2[0], p2[1]); cc.stroke(); }
          else { cc.fillStyle = P.lumijuova; cc.beginPath(); cc.arc(x, y, koko * s * 0.55, 0, TAU2); cc.fill(); }
        }
      }
      cc.globalAlpha = 1;
    }));
  }
}

const kortti = teeKortti({
  id: 'k08', otsikko: 'Kaamos', paletti: P,
  valo: { kohti: [-0.95, -0.22], vari: '#B4BEDD', varjo: '#0D1126', heitto: [0.55, 0.08], reuna: 0.45, savy: 0.38 },
  horisontti: 640, vesiraja: 760,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
