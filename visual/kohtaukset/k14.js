// k14 "Saimaa jäässä" – versio 4 (käsikirjoitus v3 K14, §3.8, §3.2a + Nikon katselupalaute 7.12.). Kirjasto: visual/kortti.js + kortti_esine.js + keho.js.
// K01:n järvi samasta kohdasta, nyt jäässä (aurinko vasemmalla matalalla, saaret, laituri, kallio ja katajat etualalla). Kova leikkaus K13:sta.
// HALUAA oikaista jään yli · TEKEE: katsoo korttia (ruutu 7), kävelee laiturin päähän, koettaa jäätä kantapäällä kolmesti, astuu jäälle ja
// kävelee selälle · ESTE: jää (halkeaa askeleesta, taipuu hänen alla) · TUNNE: uhkarohkeus (varovaisuus -> virne).
// v4: ei korttirituaalia (3.2a): kohtaus alkaa puolikuvassa, hän kävelee jo laiturilla ja vilkaisee korttia ~1,5 s; ei lähikuvaa. Ei reunusta.
// v4: YKSI varjo (valonlähde SUN), seuraa maan muotoa (maanVarjo: laiturin kansi -> jää, putoaa kannen reunalla); ei kontaktikiekkoa (kontakti 0, varjoAlfa 0).
// v4: halkeama kulmikas, haarautuva, hehku+valkoinen+tumma ydin, perspektiivissä; lumi pöllähtää särön kohdalta; ritinä = pieniä sivusäröjä jalkojen ympärillä. Kääntymistä ei ole: hän katsoo jo vasemmalle (K13) ja kävelee vasemmalle.
// VALO (13b): aurinko matalalla vasemmalla horisontin yllä (SUN [760,500], kuvassa x ~ 760-800) = vastavalo, kirkas ja pilvetön -> terävä sinertävä varjo;
// kaikki varjot (hahmo, laituri ja tolpat, saarten männyt ja saaret, etualan katajat) lankeavat auringosta poispäin katsojaa kohti, suunta esineen ruutupaikasta (valoPaikalle).
// Käyttö: visual/index.html?kohtaus=k14
//
// ANKKURITAULUKKO (CLAUDE.md 1; viisi musiikkikerrosta omilla riveillään). Soitinkanavat (jouset/puupuhaltimet/vaskit) ovat tuttissa
// epäluotettavia (mitattu 415-438 s: puupuhaltimet 0.9 -> 0.0 kesken jakson), joten niitä ei käytetä; soitin kantaa cue-lajin kautta
// (tapahtumat_kullervo1.json: aksenttien soitinlaji: 415-423 puupuhallin/vaski = hänen katseensa, 424-438 jousiaksentti = jää/maa).
//   näkyvä asia / liike                               | cue / kanava                                              | aikavakio
//   KERROS 1 PULSSI JA RYTMI
//   kävelyn askel (kantapää osuu iskuun)               | S.ev.iskut (v += 0.5 per isku, Hermite, alku nopeudesta 0) | 419.4 -> 421.3 laiturilla; 423.3 -> loppu jäällä
//   ensimmäinen askel                                  | ensimmäinen tahdin_alut >= leikkaus + 1.0 s               | pehmeä alku (inertia)
//   kantapääkoe 1 / 2 / 3                              | aksentti_B_136 (pehmeä) / seuraava isku / seuraava tahdin_alku | ennen 0.30 s, jälkeen 0.25 s (S.ennakoi)
//   painonsiirto jäälle                                | koe 3 + 0.12 s .. aksentti_A_042 - 0.66 s                 | puoli askelsykliä
//   jään vastaus (hiushalkeama) askelten välissä       | aksentit: jousiaksentti, matala/keski_matala, iskujen_valissa, voima01 >= 0.45 | kasvu 0.25 s
//   hengityshöyry (yksi uloshengitys per tahti)        | tahdin_alut                                               | 1.5 s
//   KERROS 2 MELODIA
//   katse korttiin -> jäälle -> kaukaa vastarannan valoon | leikkaus .. koe 3 .. korkea_askel_045 (puupuhaltimet = hän) | 0.6 / 0.8 / 1.0 s
//   virne, kun jää kestää                              | aksentti_A_042 + 0.3 s                                    | 0.6 s sisään, pysyy
//   KERROS 3 BASSO / MAA
//   jään taipuminen: tumma vyöhyke + harja horisontista rantaan | cresc_aalto_038 (+ matala_askel_022 alussa), cresc_aalto_039 | matka = paisutuksen kesto
//   jäälinjojen (tuulenviirut) pituus                  | S.pehmea orkesteri_aanekkyys 0.6 / 2.5 (dim_aalto_032/033, cresc_aalto_037) | taso
//   hän huojahtaa kun vyöhyke ohittaa hänen syvyytensä | maininki.ohitus(D = 1)                                    | S.ennakoi 0.5 s ennen, 1.0 s jälkeen
//   KERROS 4 SOITIN = KUKA LIIKKUU
//   jousiaksentit = jää reagoi (hiushalkeamat), puupuhallinaksentit = hänen katseensa ja kätensä | yllä                 | –
//   KERROS 5 PIDETYT JA SISÄÄNTULOT
//   kortti koholla pidetyn sävelen (Cis4 415.8-419.8) ajan | leikkaus .. tahdin_alku 418.2                         | koko lähikuva
//   kortti laskee ja menee taskuun                     | tahdin_alku 418.2 -> +0.85 s                              | smoothstep
//   CUET
//   lumi putoaa katajasta (yksi elementti)             | aksentti_A_041                                            | nousu 0.15 s, kesto 1.6 s
//   peukalo painaa ruutua 7 (päätös, pehmeä ele)       | aksentti_B_134                                            | ennen 0.25 s, jälkeen 0.45 s
//   hän nostaa katseen jäälle edessään                 | aksentti_B_135 (pehmeä)                                   | 0.5 s
//   halkeama kantapäästä pitkänä viivana selälle       | aksentti_A_042                                            | etenee 0.5 s; lumipoly kantapäästä 0.55 s
//   veden/jään viivat lyhenevät / pitenevät            | dim_aalto_032, cresc_aalto_037, dim_aalto_033             | orkesteri_aanekkyys S.pehmea (yllä)
//   lumisade, hidastuu tyvenessä                       | S.voima(orkesteri_aanekkyys) integroitu (subito_p_011 = hiljenee) | massa 2 kitka 2
//   kamera sisään, ulos, sisään ja pysähtyy            | integroitu orkesteri_aanekkyys: ritardando_006 .. aksentti_A_042 .. cresc_aalto_038 .. cresc_aalto_039 .. matala_askel_024 | smoothstep osuus
//   tasainen tuuli hahmossa                            | tasanne_022 (S.pehmea orkesteri_aanekkyys 0.3 / 1.2 koko ajan, lisäys tasanteella) | viive tukka 0.2, helma 0.55 s
//   kaislat taipuvat maininkin saapuessa               | maininki.ohitus(D = 0.42) (S.ennakoi)                     | 0.3 s ennen, 1.2 s jälkeen
//   v4: murtoviivahalkeamat haarautuvat, ohenevat, rintama etenee | aksentti_A_042 (pää, 0.5 s) / jousiaksentit (hius, 0.45 s)  | rintama hidastuu
//   v4: ajolumi jään pinnalla, kiiltopolun välke               | S.voima(orkesteri_aanekkyys) integroitu (lumiA); pituus taso | massa 2 kitka 2
//   v4: lähikuva työntyy ruutuun 7                             | osuus(leikkaus .. aksentti_B_134 + 0.3), G-integraali       | smoothstep osuus
//   v4: varjo seuraa maata (kansi/jää)                 | hahmon askelvaihe (iskut), laiturin reuna X_EDGE  | jatkuva
//   v4: lumi pöllähtää särön kohdalta                  | aksentti_A_042 (rintaman käänteisfunktio)          | 0.9 s
//   v4: ritinä: sivusäröt jalkojen ympärillä           | jousiaksentit iskujen_valissa voima>=0.4          | 0.45 s
// Pisin väli ilman tekoa: noin 1.5 s (kävely, kantapääkokeet, katse, hengitys ja höyry jatkuvat koko ajan).
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { TOIMINNOT, piirraKeho, kavely, sekoitaAsento } from '../keho.js';
import { ILMEET, sekoita as sekoitaIlme } from '../hahmo.js';

const HOR = 520, VR = 760;
const HK = 260, U = HK / 7.5, ASKEL = 4.4 * HK / 7.5;          // hahmon korkeus, pään mitta px, askelsykli (kaksi askelta) px: jalat eivät liu'u
const DECK = 20;                                                 // laiturin kansi jään yläpuolella (lumen peitossa) px
const X_STAND = -60, X_EDGE = X_STAND - 30;                      // seisahdus laiturin päässä, kannen reuna
const SUN = [760, 500];
const TAP = { ennen: 0.30, jalkeen: 0.25 };
const MAIN = { Dkauko: 30, Dlahi: 0.3, sarky: 0.6 };
const POLLAHDYS = { nousu: 0.15, kesto: 1.6 };
const HALKEAMA = { kesto: 0.5 };
const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
// valo esinekohtaisesti auringon ruutupaikasta (13b): aurinko esineen vasemmalla -> varjo oikealle alas (katsojaa kohti), oikealla -> vasemmalle alas.
// xs = esineen näkymäkoordinaatti (K.nakyma); palauttaa palautusfunktion. Hahmon heitto (0.5) vastaa tätä, kun hän on auringon oikealla puolella.
function valoPaikalle(K, xs) {
  const sunX = aurinko(K).vx, s = clamp((sunX - xs) / 450, -1, 1), v = K.valo, vanha = v.heitto;
  v.heitto = [-0.5 * s, vanha[1]];
  return () => { v.heitto = vanha; };
}

// paletti: valkoinen, vaaleansininen jää, musta kirkas jää, tumma havu; tukka kuvan ainoa keltainen; ei punaista
const P = {
  tausta: '#0E1216',
  taivas: ['#9DB0CE', '#D3CDE0', '#F6DDD6'], pilvi: '#F3E9EC', pilviV: '#B7C0DA', pilviLampo: '#F7DCD0',
  aurinko: '#FFF9E8', kehat: ['#FFEBCF', '#FBE2D2'],
  kauko: '#8794B4', kaukoV: '#F3E6EA', saari2: '#7D8CB0', saari3: '#5C6D94', saari: '#3A4766', saariValo: '#F5E8EC', manty: '#1B2630',
  jaa: ['#F3DDE0', '#E2CFDF', '#C2C9E2', '#A2B3DA', '#8599C8'], jaaTumma: '#4A6291', lumi: '#F8EBEE', lumiV: '#B9C6E2', viiva: '#FFF5EA',
  halkeama: '#0A0D10', halkeamaHehku: '#8FB0DC', harja: '#F6E9EF',
  kansi: '#EFE0E8', kansiV: '#AEBBDA', kylki: '#2A3040', tolppa: '#1D2333', rako: '#A9B2D0',
  kallio: '#2B3342', kallioValo: '#F3E4EA', kataja: '#161C21', kaisla: '#22272B', kaisla2: '#6E6C60',
  hoyry: '#F7EEF1',
};

function hermite(KT, KV, loppuKulma) {   // v(t): alku nopeudesta 0; loppu: jatkuu (loppuKulma undefined) tai pysähtyy (0)
  const n = KT.length - 1;
  const KM = KT.map((_, i) => (i === 0 ? 0 : i === n ? (loppuKulma ?? (KV[i] - KV[i - 1]) / (KT[i] - KT[i - 1])) : (KV[i + 1] - KV[i - 1]) / (KT[i + 1] - KT[i - 1])));
  return (t) => {
    if (t <= KT[0]) return KV[0];
    if (t >= KT[n]) return KV[n] + KM[n] * (t - KT[n]);
    let i = 0; while (t > KT[i + 1]) i++;
    const h = KT[i + 1] - KT[i], u = (t - KT[i]) / h, u2 = u * u, u3 = u2 * u;
    return (2 * u3 - 3 * u2 + 1) * KV[i] + (u3 - 2 * u2 + u) * h * KM[i] + (-2 * u3 + 3 * u2) * KV[i + 1] + (u3 - u2) * h * KM[i + 1];
  };
}

// halkeamapuu: jääsärö = lähes suora jänne, joka taittuu terävästi harvoin; iskukohdasta lähtee useita säröjä eri suuntiin (pääsärö pisin, kohti horisonttia),
// ja niistä haarautuu lyhyitä sivusäröjä terävässä kulmassa. Pisteet [X, D] maailmassa; askel dD kasvaa syvyyden mukana (viiva tihenee ja kapenee horisonttia kohti)
function murto(Xs, Ds, n, g, kx, zig, s, kink = 0.14) {
  const pts = [[Xs, Ds]]; let x = Xs, d = Ds, sg = hash(s) < 0.5 ? -1 : 1;
  for (let j = 0; j < n; j++) {
    const dd = d * (Math.exp(g * (0.7 + 0.6 * hash(s + j * 3.7))) - 1), kn = hash(s * 1.9 + j * 5.3) < kink;
    if (kn) sg = -sg;
    x += dd * (kx * (0.88 + 0.24 * hash(s * 2.3 + j * 1.3)) + (kn ? sg * zig : sg * zig * 0.07));
    d += dd; pts.push([x, d]);
  }
  return pts;
}
// o: {n, g, kx, zig, s, lev, haarat: [[kohta, sivu, pituus, g]], radiaalit: [{n, g, kx, lev, v, haarat}]}
function halkeamaPuu(Xs, Ds, o) {
  const { n, g, kx, zig, s, haarat, lev } = o, main = murto(Xs, Ds, n, g, kx, zig, s), osat = [{ pts: main, alku: 0, lev, v: 1 }];
  const lisaa = (pts, alku, haarat2, kx2, lev2, zig2, s2) => haarat2.forEach(([at, sivu, n2, g2], i) => {
    const [x, d] = pts[at]; osat.push({ pts: murto(x, d, n2, g2, kx2 * 0.2 + sivu * Math.abs(kx2) * 1.25, zig2 * 1.1, s2 + 11 + i * 7, 0.3), alku: alku + at, lev: lev2 * 0.55, haara: true, v: 1.7 });
  });
  lisaa(main, 0, haarat || [], kx, lev, zig, s);
  (o.radiaalit || []).forEach((r, k) => {
    const pts = murto(Xs, Ds, r.n, r.g, r.kx, zig, s + 31 + k * 9);
    osat.push({ pts, alku: 0, lev: r.lev ?? lev * 0.7, v: r.v ?? 0.6 });
    lisaa(pts, 0, r.haarat || [], r.kx, r.lev ?? lev * 0.7, zig, s + 57 + k * 5);
  });
  return { osat, Ftot: n };
}

function valmistele(S) {
  const ta = (id) => { const c = S.cue(id); return c.t ?? c.alku; };
  const tCut = ta('subito_f_020'), tA41 = ta('aksentti_A_041'), tB134 = ta('aksentti_B_134'), tB135 = ta('aksentti_B_135'), tB136 = ta('aksentti_B_136');
  const tDim = S.cue('dim_aalto_032').alku, tA42 = ta('aksentti_A_042'), tKa45 = ta('korkea_askel_045'), tM24 = ta('matala_askel_024'), tRit = ta('ritardando_006');
  const c38 = S.cue('cresc_aalto_038'), c39 = S.cue('cresc_aalto_039'), tEnd = S.aikaAnkkurista('t11'), tT22 = S.cue('tasanne_022').alku;
  const tahdit = S.ev.tahdin_alut, isk = S.ev.iskut;
  // (3.2a: korttia ei näytetä lähikuvassa.) Kohtaus alkaa puolikuvassa: hän kävelee jo laiturilla kortti kädessä ja vilkaisee sitä; yksi askel per isku leikkauksesta laiturin päähän.
  const tP2 = tahdit.find((x) => x >= tB134 + 0.05), b0o = tahdit.find((x) => x >= tP2 + 1.0);
  const tStop = isk.filter((x) => x >= b0o - 1e-6).slice(0, 4)[3];       // laiturin pää (3. askel aksentti_B_134:n jälkeisestä tahdista)
  const kn1 = isk.filter((x) => x >= tCut - 1.4 && x <= tStop + 1e-6), b0 = kn1.find((x) => x >= tCut + 0.3);   // askeleet alkavat ennen leikkausta: hän kävelee jo, kun kuva vaihtuu (Niko P43/8: ei pysähdystä saumassa); b0 = ensimmäinen isku leikkauksen jälkeen (kortin ajoitus)
  const tap = [tB136, isk.find((x) => x >= tB136 + 0.3), tahdit.find((x) => x >= tB136 + 0.8)];
  const tSh = Math.max(tap[2] + 0.12, tA42 - 0.66);                        // painonsiirto jäälle
  const kn2 = [tSh, tA42, ...isk.filter((x) => x > tA42 + 0.25 && x < tEnd + 2)];
  const v1 = hermite(kn1, kn1.map((_, i) => 0.5 * i), 0), v2 = hermite(kn2, kn2.map((_, i) => -0.5 + 0.5 * i));
  const XS = X_STAND + ASKEL * 0.5 * (kn1.length - 1);                    // lähtöpaikka: matka = askeleet * askelpituus
  const X = (t) => XS - ASKEL * (v1(t) + (t >= tSh ? v2(t) + 0.5 : 0));
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const et = S.voima((t) => 0.3 + A(t), { massa: 3, kitka: 1.5 }), G = (t) => et.paikka(t);
  const osuus = (a, b, t) => clamp((G(t) - G(a)) / Math.max(G(b) - G(a), 1e-6), 0, 1);
  const LL = Math.log(MAIN.Dkauko / MAIN.Dlahi);
  const mainingit = [c38, c39].map((c) => ({ t0: c.alku, T: c.loppu - c.alku, ohitus: (D) => c.alku + (c.loppu - c.alku) * Math.log(MAIN.Dkauko / D) / LL }));
  // jään ritinä (ostinaton ristipaino): jousiaksentit iskujen välissä (hänen askeleensa ovat iskuilla) -> pieniä kulmikkaita sivusäröjä hänen jalkojensa ympärille
  const vastKaikki = (S.ev.aksentit || []).filter((a) => a.t > tA42 + 0.5 && a.t < tEnd && a.voima01 >= 0.4 && a.selva && a.soitinlaji === 'jousiaksentti'
    && a.paikka === 'iskujen_valissa').map((a, i) => {
    const Xc = X(a.t) - U * (0.1 + 2.2 * hash(i * 3.1 + 0.7)), D = 1.0 + 0.55 * hash(i * 5.7 + 1.3);
    const sivu = hash(i * 9.1 + 0.4) < 0.5 ? -1 : 1;
    return { t0: a.t, puu: halkeamaPuu(Xc, D, { n: 6, g: 0.07, kx: -50, zig: 150, s: 3 + i * 13.7, haarat: [[2 + Math.floor(2 * hash(i * 6.6)), sivu, 3, 0.05]], lev: 2.2 }) };
  });
  const vast = [0, 1, 2, 3, 4, 5, 6, 7].map((k) => vastKaikki[Math.floor((k + 0.5) * vastKaikki.length / 8)]).filter((v, i, arr) => v && arr.indexOf(v) === i);   // enintään 8 sivusäröä
  // pääsyöte halkeamalle (aksentti_A_042): kantapää (etujalka 1.2 pään mittaa edessä) -> selälle; kulmikas, haarautuva, kapenee ja tihenee horisonttiin
  const Xh = X(tA42) - 1.2 * U;
  const paa = halkeamaPuu(Xh, 1.0, { n: 26, g: 0.13, kx: -210, zig: 170, s: 5.3, lev: 10, haarat: [[4, -1, 4, 0.08], [9, 1, 4, 0.08], [14, -1, 3, 0.07], [19, 1, 3, 0.07]],
    radiaalit: [{ n: 13, g: 0.1, kx: 90, v: 0.6, haarat: [[5, 1, 3, 0.06]] }, { n: 8, g: 0.08, kx: -520, v: 0.55, haarat: [[4, -1, 3, 0.06]] }, { n: 6, g: -0.05, kx: -150, v: 0.5, lev: 4.5 }] });
  const tuuliV = S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 });
  const taso = S.pehmea('orkesteri_aanekkyys', 0.6, 2.5), tuuliH = S.pehmea('orkesteri_aanekkyys', 0.3, 1.2);
  const lumiA = S.voima((t) => 0.25 + A(t), { massa: 2, kitka: 2 });
  const hengitys = S.pehmea('orkesteri_aanekkyys', 0.4, 1.0);
  // tuulen ajama lumi jään pinnassa (Niko 16.12.: "jää ei aaltoile"): voima = orkesteri_aanekkyys + matala-kaista + puuska cresc_aalto_038/039:ssä; inertia ja kitka (F = ma)
  const puuska = (t) => [c38, c39].reduce((s, c) => s + smooth(c.alku, c.alku + 0.6 * (c.loppu - c.alku), t) * (1 - smooth(c.loppu, c.loppu + 1.2, t)), 0);
  const ajoP = S.voima((t) => 0.18 + 0.9 * A(t) + 0.5 * S.kanava('matala', t) + 0.9 * puuska(t), { massa: 2, kitka: 2 });
  let vmax = 1e-6; for (let tt = tCut; tt <= tEnd; tt += 0.25) vmax = Math.max(vmax, ajoP.vauhti(tt));
  const V = { ajoP, vmax, tCut, tA41, tDim, tB134, tB135, tB136, tA42, tKa45, tM24, tRit, c38, c39, tEnd, tT22, tahdit, tP2, b0, tStop, tap, tSh, v1, v2, X, G, osuus, mainingit, LL, XS,
    vast, paa, tuuliV, taso, tuuliH, lumiA, hengitys, Xh,
    piilossa: () => false,                                                  // ei korttilähikuvaa (3.2a)
    saapuu: mainingit.map((m) => m.ohitus(0.42)), huojahdus: mainingit.map((m) => m.ohitus(1.0)) };
  V.deckLeft = (t) => DECK * (1 - smooth(-0.40, -0.12, t >= tSh ? v2(t) : -0.5));
  return V;
}

const kadet = (a, b, k) => {   // vain kädet ja olat b:stä a:han (jalat ja selkä pysyvät)
  const o = { ...a };
  for (const key of ['vE', 'vT', 'kE', 'kT', 'olat']) o[key] = Array.isArray(a[key]) ? a[key].map((x, i) => lerp(x, b[key][i], k)) : lerp(a[key], b[key], k);
  return o;
};

// hahmon asento ja ilme: puhdas t:n funktio
function asento(V, S, t) {
  // alku (6.0 kohta 6, 7.14 lyönnit 1-2): kortti on jo povitaskussa eikä näy. Lähikäsi on koholla rinnan edessä, kämmen ylös; hän katsoo tyhjää kämmentä.
  // subito_f_020 -> aksentti_A_041: kämmen sulkeutuu nyrkkiin iskulla; dim_aalto_032: nyrkki laskee puoliksi kiinni sivulle ja katse nousee horisonttiin.
  const kk = 1 - smooth(V.tDim, V.tDim + 0.9, t);   // katse kämmenessä -> horisonttiin (dim_aalto_032)
  const kortti = TOIMINNOT.kortti(1);               // vain pään ja kaulan kallistus kämmentä kohti
  const walk = t < V.tSh ? kavely(V.v1(t)) : kavely(V.v2(t));   // kävely koko ajan (jalat eivät pysähdy leikkauksessa)
  let a = { ...walk };
  a.kaula = lerp(walk.kaula, kortti.kaula, kk); a.paa = lerp(walk.paa, kortti.paa, kk); a.s2 = walk.s2 + 4 * kk;
  const km = TOIMINNOT.kammen(1), nosto = 1 - smooth(V.tDim - 0.1, V.tDim + 1.6, t);   // kämmenasento: K13:n kämmen, tuotuna lähemmäs rintaa
  a.ikE = [km.ikE[0] - 0.32 + (walk.lx - km.lx), km.ikE[1] + 0.12 + (walk.ly - km.ly), 94, nosto];
  const nyrkki = smooth(V.tCut + 0.08, V.tA41 + 0.06, t), laskuK = smooth(V.tDim, V.tDim + 0.9, t), pehme = smooth(V.tB134, V.tB134 + 1.2, t);
  a.kE = lerp(lerp(lerp(3, 1, nyrkki), 0.55, laskuK), walk.kE, pehme);
  // kantapääkoe: etujalka (T) ojentuu kannen reunan yli, hovaa jään yläpuolella ja lyö kantapään jäähän (S.ennakoi); jää on kannen alla deckLeft px
  const reach = smooth(V.tStop, V.tStop + 0.5, t), ext = smooth(V.tStop, V.tStop + 0.4, t) * (1 - smooth(V.tSh, V.tSh + 0.35, t));
  const lasku = Math.max(S.ennakoi(V.tap, t, TAP), smooth(V.tap[2], V.tap[2] + 0.05, t));
  const dk = V.deckLeft(t) / U, L = reach * (1 - lasku);
  if (reach > 0 && t < V.tA42 + 0.05) {
    // P49 (Niko: "koettaa laituria, ei jäätä"): jalka ojentuu selvästi kannen reunan YLI ja kantapää käy jäässä asti (kannen alla dk);
    // jotta jalka yltää alas, tukijalan polvi joustaa (lantio laskee) koputuksen mukana. Kärki ylhäällä = kantapää edellä.
    // Koettava jalka on ETUJALKA (E, jo reunan yli jään päällä); aiemmin liike oli takajalassa, joka on kannella.
    a.jE = [lerp(a.jE[0], Math.max(a.jE[0], 1.3), ext), a.jE[1] - dk * reach + (dk + 0.22) * L, a.jE[2] - 14 * ext];
    a.ly = a.ly - (0.15 + 0.5 * lasku) * ext;
    a.jT = [a.jT[0], lerp(a.jT[1], 0, ext), lerp(a.jT[2], 0, ext)];   // tukijalka koko pohjallaan kannella (ei varpaillaan)
    // koko vartalo varovasti: kädet hieman sivulle tasapainoksi, paino taakse
    a = kadet(a, TOIMINNOT.tasapaino(1), 0.24 * ext);
  }
  const bal = Math.max(S.ennakoi(V.huojahdus, t, { ennen: 0.5, jalkeen: 1.0 }));   // jään taipuminen hänen alla
  if (bal > 0.001 && t > V.tSh) a = kadet(a, TOIMINNOT.tasapaino(1), 0.25 * bal);
  const look = smooth(V.tStop - 0.3, V.tStop + 0.4, t) * (1 - smooth(V.tA42 + 0.1, V.tA42 + 0.7, t));   // katse jäähän
  const eteen = smooth(V.tB135 - 0.1, V.tB135 + 0.5, t) * (1 - smooth(V.tStop - 0.3, V.tStop + 0.3, t));  // katse jäälle edessä
  const far = smooth(V.tKa45 - 0.1, V.tKa45 + 0.9, t);
  const h = V.hengitys(t);
  const horis = smooth(V.tDim, V.tDim + 0.9, t) * (1 - smooth(V.tStop - 1.0, V.tStop - 1.0 + 0.7, t));   // katse horisonttiin kotiin päin (halu)
  // loppukävely (cresc_aalto_039 -> matala_askel_024): kädet heilahtavat koukistetuin kyynärpäin ja rennoin, avoimin sormin (peukalo näkyy), ei suorina laatikkonyrkkeinä
  const loppu = smooth(V.c39.alku, V.tM24, t);
  a.vE = [a.vE[0], a.vE[1] + 18 * loppu, a.vE[2]]; a.vT = [a.vT[0], a.vT[1] + 18 * loppu, a.vT[2]];
  a.kE = lerp(a.kE, 0, loppu); a.kT = lerp(a.kT, 0, loppu);
  a.paa += 15 * look - 4 * eteen - 10 * far - 5 * horis;
  a.kaula += 6 * look - 4 * far;
  a.s2 += 2.4 * (h - 0.5) + 3 * ext;
  a.olat = (a.olat || 0) + 0.05 * (h - 0.5);
  // ilme: toivo -> varovaisuus -> uhkarohkeus (virne) -> kaukainen valo
  let il = { ...ILMEET.lepo, kulmaSisa: 0.2, luomiAukko: 0.5, katseY: 0.2, suuKaari: 0.0 };
  il = sekoitaIlme(il, { ...TOIMINNOT.kortti(1).ilme }, smooth(0, 1, kk));
  il = sekoitaIlme(il, { ...ILMEET.paatos, katseY: 0.1, kulmaKurtistus: 0.25, luomiAukko: 0.62, suuKaari: 0.05 }, smooth(V.b0 - 0.4, V.b0 + 0.3, t) * 0.7);
  il = sekoitaIlme(il, { ...ILMEET.paatos, katseY: 0.75, luomiAukko: 0.55, kulmaSisa: 0.5, kulmaKurtistus: 0.3, suuKaari: -0.1 }, look * 0.85);
  const yllatys = smooth(V.tA42 + 0.05, V.tA42 + 0.3, t) * (1 - smooth(V.tA42 + 0.6, V.tA42 + 1.1, t));
  il = sekoitaIlme(il, { ...ILMEET.ihmetys, luomiAukko: 0.9, suuAukko: 0.15 }, 0.8 * yllatys);
  const virne = smooth(V.tA42 + 0.4, V.tA42 + 1.2, t);
  il = sekoitaIlme(il, { ...ILMEET.uhma, suuKaari: 0.42, luomiAukko: 0.6, katseY: -0.1, kulmaKurtistus: 0.2, leuanTyonto: 0.5, epasymmetria: 0.4 }, 0.85 * virne * (1 - far));
  il = sekoitaIlme(il, { ...ILMEET.paatos, katseY: -0.55, luomiAukko: 0.85, suuKaari: 0.1, kulmaSisa: 0.45, kulmaUlko: 0.3 }, 0.8 * far);
  a.ilme = il; a.talvi = 0.6;
  return a;
}

let MITTA = null;
function hahmoParam(V, S, t) {
  const dl = V.deckLeft(t), as = asento(V, S, t);
  return { x: 960 + V.X(t), y: VR - dl, as };
}
function suu(V, S, t) {   // suun kohta (viitetason kuvakoordinaatit) höyryä varten
  MITTA = MITTA || new OffscreenCanvas(4, 4).getContext('2d');
  MITTA.setTransform(1, 0, 0, 1, -5000, -5000);
  const h = hahmoParam(V, S, t);
  const k = piirraKeho(MITTA, { x: h.x, y: h.y, korkeus: HK, suunta: -1, asento: h.as });
  return k.suuKuva || [h.x - 8, h.y - HK * 0.85];
}

// VARJO SEURAA MAAN MUOTOA (Niko 7.12.): hahmon heittovarjo piirretään puskuriin (kirjaston heittoVarjo, sama valo ja suunta kuin muilla varjoilla)
// ja siirretään sarakkeittain pystysuunnassa maan korkeuden mukaan: laiturin kannella varjo on kannen tasolla, kannen reunan yli se putoaa jäälle.
// o: {x, y (jalat), as, tuuli.., alfa, pit, maa: (x) => korkeus (px, + ylös) viitetasolla, jalka: jalkojen maan korkeus}
let VARJOPUSKURI = null;
function maanVarjo(c, K, o) {
  const m = c.getTransform(), W = c.canvas.width, H = c.canvas.height, heittoVanha = K.valo.heitto;
  K.valo.heitto = [2.4, 0.16];   // matala talviaurinko: pitkä (2,4 x pituus), litistetty varjo auringosta poispäin (aurinko koodissa vasemmalla -> varjo oikealle ja hieman katsojaa kohti)
  if (!VARJOPUSKURI || VARJOPUSKURI.width !== W || VARJOPUSKURI.height !== H) VARJOPUSKURI = new OffscreenCanvas(W, H);
  const b = VARJOPUSKURI.getContext('2d');
  b.setTransform(1, 0, 0, 1, 0, 0); b.globalCompositeOperation = 'source-over'; b.globalAlpha = 1; b.clearRect(0, 0, W, H);
  b.setTransform(m);
  K.heittoVarjo(b, { x: o.x, y: o.y, alfa: 1, voima: o.alfa, pituus: o.pit, kehys: [o.x - 1.3 * HK, o.y - 1.3 * HK, o.x + 1.3 * HK, o.y + 6] },
    (s) => piirraKeho(s, { x: o.x, y: o.y, korkeus: HK, suunta: -1, asento: o.as, tuuli: o.tuuli, tuuliHelma: o.tuuliHelma, tuuliTukka: o.tuuliTukka, maa: false, siluetti: '#000' }));
  const sx = Math.abs(K.valo.heitto[0] * o.pit), xa = o.x - 1.2 * HK, xb = o.x + 1.2 * HK + sx * 1.3 * HK, ST = 3;
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'multiply';
  const qa = m.a * xa + m.e, qb = m.a * xb + m.e, d0 = Math.max(0, Math.floor(Math.min(qa, qb))), d1 = Math.min(W, Math.ceil(Math.max(qa, qb)));   // peilaus: m.a < 0
  for (let xd = d0; xd < d1; xd += ST) {
    const xw = (xd + ST / 2 - m.e) / m.a, dh = o.maa(xw) - o.jalka;
    c.drawImage(VARJOPUSKURI, xd, 0, Math.min(ST, W - xd), H, xd, -dh * m.d, Math.min(ST, W - xd), H);
  }
  c.restore(); K.valo.heitto = heittoVanha;
}

function kamera(t, S, V) {
  const Xh = V.X(t), lead = -100;
  const wide = { x: 960 + 300, y: 560, zoom: 1.12 * (1 + 0.05 * V.osuus(V.tCut, V.tP2, t)) };
  if (V.piilossa(t)) return { ...wide, kehys: 0 };
  const seg = (a, b, t0, t1) => lz(a, b, smooth(0, 1, V.osuus(t0, t1, t)));
  let z;
  if (t < V.tStop) z = seg(1.9, 2.5, V.tRit, V.tStop);
  else if (t < V.tA42) z = 2.5;
  else if (t < V.c38.alku) z = seg(2.5, 2.15, V.tA42, V.c38.alku);
  else if (t < V.c39.alku) z = seg(2.15, 2.0, V.c38.alku, V.c39.alku);
  else z = seg(2.0, 3.2, V.c39.alku, V.tM24);
  z *= lz(1, 1.55, 1 - smooth(V.tDim, V.tDim + 2.0, t));   // alku lähempää (kämmen erottuu), pehmeä vetäytyminen laajaan kuvaan dim_aalto_032:n jälkeen
  return { x: 960 + Xh + lead, y: VR - HK * (0.55 + 0.06 * smooth(0, 1, (z - 1.9) / 1.0)), zoom: z, kehys: 0 };
}

// halkeama: pts = [[X, D], ...] maailmassa, u = kasvu 0..1 (etenevä rintama); vaaleansininen hehku + valkoinen reuna + tumma ydin, ohenee kärkeä kohti.
// Leveys = lev * perspektiiviskaala, joten viiva kapenee horisonttia kohti.
function halkeamaViiva(c, K, pts, u, lev) {
  const n = pts.length - 1, m = clamp(u, 0, 1) * n, out = [];
  for (let i = 0; i <= Math.min(Math.floor(m), n); i++) out.push([pts[i][0], pts[i][1], i / n]);
  if (m < n) { const i = Math.floor(m), f = m - i; if (f > 0) out.push([lerp(pts[i][0], pts[i + 1][0], f), lerp(pts[i][1], pts[i + 1][1], f), (i + f) / n]); }
  const uu = Math.max(clamp(u, 0, 1), 1e-3);
  const q = out.filter(([, D]) => K.nakyy(D)).map(([X, D, r]) => { const p = K.p3(X, 0, D); return [p[0], p[1], p[2], r / uu]; });
  if (q.length < 2) return;
  c.lineJoin = 'miter'; c.miterLimit = 6; c.lineCap = 'butt';
  const lw = (i) => Math.max(0.7, lev * (q[i][2] + q[i - 1][2]) / 2 * (1 - 0.8 * clamp((q[i][3] + q[i - 1][3]) / 2, 0, 1)));
  for (const [vari, kerr, al] of [[P.halkeamaHehku, 2.6, 0.6], ['#F4FAFF', 1.25, 0.95]]) {
    c.strokeStyle = vari; c.globalAlpha = al;
    for (let i = 1; i < q.length; i++) { c.lineWidth = lw(i) * kerr; c.beginPath(); c.moveTo(q[i - 1][0], q[i - 1][1]); c.lineTo(q[i][0], q[i][1]); c.stroke(); }
  }
  c.strokeStyle = '#18222D';   // ohut tumma ydin vain lähimpänä kameraa
  for (let i = 1; i < q.length; i++) { const k = (q[i][2] + q[i - 1][2]) / 2, a = clamp((k - 0.7) / 1.4, 0, 1) * 0.85; if (a < 0.02) continue; c.globalAlpha = a; c.lineWidth = Math.max(0.6, lw(i) * 0.3); c.beginPath(); c.moveTo(q[i - 1][0], q[i - 1][1]); c.lineTo(q[i][0], q[i][1]); c.stroke(); }
  c.globalAlpha = 1;
}
// puu: haarat alkavat kasvaa, kun rintama saavuttaa haarakohdan (ja kasvavat pääsäröä nopeammin); rintama kiitää alussa ja hidastuu
const RINTAMA = 2.4;
const rintama = (x) => 1 - (1 - clamp(x, 0, 1)) ** RINTAMA;
function piirraPuu(c, K, puu, x) {
  const F = rintama(x) * puu.Ftot;
  for (const o of puu.osat) { const n = o.pts.length - 1, u = clamp((F - o.alku) * (o.v || 1) / n, 0, 1); if (u > 0) halkeamaViiva(c, K, o.pts, u, o.lev); }
}
// lumi ja jäähile pöllähtää särön kohdalta (aksentti_A_042): iskukohdasta ja joka toisesta pääsärön pisteestä, kun rintama ohittaa sen; kulmikkaita siruja
function sarkyvaLumi(c, K, puu, t0, kesto, t, tuuli) {
  const pts = puu.osat[0].pts, nn = pts.length - 1;
  for (let i = 0; i <= nn; i += 2) {
    const xi = i === 0 ? 0 : 1 - Math.pow(1 - i / puu.Ftot, 1 / RINTAMA), ti = t0 + xi * kesto, a = t - ti;
    if (!(i / puu.Ftot < 1) || a < 0 || a > 0.9 || !K.nakyy(pts[i][1])) continue;
    const [px, py, k] = K.p3(pts[i][0], 0, pts[i][1]), e = a / 0.9, kk = Math.min(k, 3);
    for (let j = 0; j < 9; j++) {
      const hs = hash(i * 3.3 + j * 1.7), hv = hash(i * 5.1 + j * 2.9), r = (2.4 + 4.2 * hv) * Math.min(k, 2.5) * (1 - 0.5 * e);
      const x = px + ((hs - 0.5) * 60 + 30 * tuuli * e) * kk * Math.sqrt(e + 0.05), y = py - (8 + 54 * hv) * kk * Math.sqrt(e) + 90 * kk * e * e * hv, rot = hs * 6.28 + 3 * e * (hv - 0.5);
      c.save(); c.translate(x, y); c.rotate(rot); c.globalAlpha = 0.95 * (1 - e) * smooth(0, 0.06, e);
      c.fillStyle = j % 3 === 0 ? '#CFE6F4' : P.lumi; c.beginPath(); c.moveTo(r, 0); c.lineTo(-r * 0.45, r * 0.8); c.lineTo(-r * 0.7, -r * 0.35); c.closePath(); c.fill(); c.restore();
    }
  }
  c.globalAlpha = 1;
}

// lumipoly kantapäästä: kuvan tason hiukkaset, ikä a (s)
function lumipoly(c, X, y, t0, t, n, sk, siemen) {
  const a = t - t0, T = 0.55;
  if (a < 0 || a > T) return;
  c.fillStyle = P.lumi;
  for (let i = 0; i < n; i++) {
    const hs = hash(siemen + i * 1.7), hv = hash(siemen * 3 + i * 2.3);
    const vx = (hs - 0.35) * 150 * sk, vy = (60 + 150 * hv) * sk, x = 960 + X + vx * a, yy = y - vy * a + 0.5 * 520 * a * a;
    c.globalAlpha = 1 - a / T; c.beginPath(); c.arc(x, yy, (1.6 + 2.2 * hv) * (0.7 + sk * 0.3), 0, 6.2832); c.fill();
  }
  c.globalAlpha = 1;
}

// AURINKO (16.12.): matala aurinko horisontissa saaren männyn vieressä: näkymän paikka sidottu D = 8 -saaren [-300,380] viimeiseen mäntyyn (sama kaava kuin saari()).
const SUN_Y = 466, SUN_X8 = 690;   // aurinko avoimella horisontilla D = 8 -saarten [-300,380] ja [1000,1700] välissä; kiekko kokonaan horisontin yläpuolella; näkymän paikka seuraa D = 8 -tasoa (parallaksi)
function aurinko(K) {
  const vx = K.nakyma(SUN_X8, 540, 8)[0], vy = K.nakyma(0, SUN_Y, 30)[1];
  return { vx, vy, taso: (D) => K.tasolle([vx, vy], D) };   // taso(D) = [x, y] syvyyden D tason koordinaateissa
}
const mixHex = (a, b, k) => { const p = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)); const A = p(a), B = p(b); return '#' + A.map((x, i) => Math.round(lerp(x, B[i], k)).toString(16).padStart(2, '0')).join(''); };

// TUULEN AJAMA LUMI jään pinnassa: pitkiä matalia juovia, jotka liukuvat yhteen suuntaan (+X). Paikka = integroitu voima (ajoP), pituus = taso, tiheys = vauhti.
// Juovat kiertävät saaret, laiturin ja hahmon jalat: syvyys D taipuu esteen kaistan reunaan (ajoD). Sijainti kuvatason x:nä oman syvyytensä tasolla (tasainen tiheys kuvassa).
const AJO = { n: 800, x0: -1300, span: 4400 };
const AJOT = Array.from({ length: AJO.n }, (_, i) => ({ D0: lz(0.86, 26, hash(i * 3.9 + 0.7)), xp0: hash(i * 8.3 + 1.9) * AJO.span, sp: 90 + 110 * hash(i * 1.1 + 0.2),
  Lb: 70 + 200 * hash(i * 2.7), th: 2.0 + 3.0 * hash(i * 8.1), thr: 0.75 * hash(i * 4.3 + 2.1), tint: hash(i * 6.7) }));
const SAARET_ESTE = [[8, -1500, -700], [8, -300, 380], [8, 1000, 1700], [8, 2100, 2900], [4.5, -1100, -300], [4.5, 100, 620], [4.5, 1250, 1750],
  [3.2, -1000, -420], [3.2, 750, 1050], [3.2, 1500, 1900], [2.1, -900, -160], [2.1, 1000, 1500]];
const SAARET_E = SAARET_ESTE.map(([D, a, b]) => ({ D1: 0.9 * D, D2: 1.1 * D, mid: D, Xa: (a - 960) * D, Xb: (b - 960) * D, m: 140 * D }));
const PIERI_E = { D1: 0.93, D2: 1.1, mid: 1.0, Xa: X_EDGE - 20, Xb: 2700, m: 60 };
function ajoD(X, D0, esteet) {
  let D = D0;
  for (const e of esteet) {
    if (D0 < e.D1 || D0 > e.D2) continue;
    const w = smooth(e.Xa - e.m, e.Xa, X) * smooth(e.Xb + e.m, e.Xb, X);
    if (w > 0) D = lerp(D, D0 < e.mid ? e.D1 : e.D2, w);
  }
  return D;
}
function ajolumi(c, K, t, V, au, esteet, amp, lo, hi) {
  const P = V.ajoP.paikka(t), vl = clamp(V.ajoP.vauhti(t) / V.vmax, 0, 1), N = 8;
  for (const s of AJOT) {
    if (s.D0 < lo || s.D0 >= hi || !K.nakyy(s.D0 - 0.05)) continue;
    const a0 = smooth(s.thr - 0.05, s.thr + 0.2, 0.15 + 0.95 * vl); if (a0 < 0.02) continue;
    const xh = (((s.xp0 + P * s.sp / s.D0) % AJO.span) + AJO.span) % AJO.span, f = smooth(0, 0.06, xh / AJO.span) * (1 - smooth(0.94, 1, xh / AJO.span));
    if (f < 0.02) continue;
    const xp = xh + AJO.x0, Lp = s.Lb * (0.6 + 0.1 * s.D0) * (0.5 + 0.7 * amp + 0.5 * vl) / s.D0;
    const top = [], bot = []; let ok = true, xm = 0;
    for (let j = 0; j <= N; j++) {
      const u = j / N, X = (xp - Lp * (1 - u) - 960) * s.D0, D = ajoD(X, s.D0, esteet);
      if (!K.nakyy(D)) { ok = false; break; }
      const [x, y, k] = K.p3(X, 0, D), env = Math.pow(Math.sin(Math.PI * Math.pow(u, 0.65)), 0.8), th = Math.max(0.9, s.th * k) * env;
      if (x < -300 || x > 2220 || y > 1300) { ok = false; break; }
      top.push([x, y - th / 2]); bot.push([x, y + th / 2]); xm += x / (N + 1);
    }
    if (!ok) continue;
    const lit = 1 - clamp(Math.abs(xm - au.vx) / 260, 0, 1);
    c.fillStyle = mixHex(mixHex('#D3DDF1', '#FBEAE8', clamp(Math.log(s.D0) / Math.log(6), 0, 1)), '#FFF8EC', 0.8 * lit);
    c.globalAlpha = (0.6 + 0.35 * s.tint) * a0 * f;
    c.beginPath(); top.forEach((q, j) => (j ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); for (let j = N; j >= 0; j--) c.lineTo(bot[j][0], bot[j][1]); c.closePath(); c.fill();
  }
  c.globalAlpha = 1;
}
const AJO_KAISTAT = [[8, 1e9, 9], [4.5, 8, 7], [3.2, 4.5, 4], [2.1, 3.2, 2.8], [1.07, 2.1, 1.6], [1.0, 1.07, 1.05], [0.95, 1.0, 0.99], [0.8, 0.95, 0.94]];

function piirra(K, t, S, V) {
  const au = aurinko(K), SUNPAIKKA = (D) => au.taso(D);
  const hahmoE = { D1: 0.92, D2: 1.08, mid: 1.0, Xa: V.X(t) - 0.6 * ASKEL, Xb: V.X(t) + 0.6 * ASKEL, m: 40 };
  const esteet = [...SAARET_E, PIERI_E, hahmoE];
  const yS = (D) => K.horisontti + (K.vesiraja - K.horisontti) / D;
  const amp = clamp((V.taso(t) - 0.4) / 0.4, 0, 1), lumiT = V.lumiA.paikka(t), tuuliP = V.tuuliV.paikka(t);
  const nudge = S.ennakoi(V.saapuu, t, { ennen: 0.3, jalkeen: 1.2 });
  const tuuliK = (viive) => clamp(0.18 + 0.9 * V.tuuliV.paikka(t - viive) + 0.5 * nudge, -1, 1);   // + = oikealle (tuuli vastaan, hän kulkee vasemmalle)
  const sarky = (m, D) => smooth(m.ohitus(D), m.ohitus(D) + MAIN.sarky, t);

  // taivas: pehmeä liuku, aurinkohehku valonlähteen ympärillä, litteät stratus-pilvet (eivät kupoleita)
  K.taso(100, (c) => {
    const g = c.createLinearGradient(0, -200, 0, 560);
    g.addColorStop(0, P.taivas[0]); g.addColorStop(0.62, P.taivas[1]); g.addColorStop(1, P.taivas[2]);
    c.fillStyle = g; c.fillRect(-3000, -3000, 8000, 3560);
    const [sx100, sy100] = SUNPAIKKA(100), r = c.createRadialGradient(sx100, sy100, 8, sx100, sy100, 760);
    r.addColorStop(0, 'rgba(255,244,214,0.85)'); r.addColorStop(0.3, 'rgba(255,238,210,0.34)'); r.addColorStop(1, 'rgba(255,238,205,0)');
    c.fillStyle = r; c.fillRect(-3000, -3000, 8000, 4000);
    const drift = lumiT * 9;
    for (let i = 0; i < 9; i++) {
      const cx = -900 + 3900 * hash(i * 2.7 + 0.3) + drift * (0.6 + 0.8 * hash(i)), cy = 130 + 300 * hash(i * 4.9 + 1) ** 1.3, l = 420 + 700 * hash(i * 7.3), h = 14 + 26 * hash(i * 1.9 + 4);
      const lampo = smooth(1400, 200, cx);   // aurinkoa lähellä olevan pilven alapinta lämmin
      c.fillStyle = P.pilviV; c.beginPath(); c.ellipse(cx, cy + h * 0.28, l * 0.5, h * 0.55, 0, 0, 6.2832); c.fill();
      c.fillStyle = P.pilvi; c.beginPath(); c.ellipse(cx - l * 0.04, cy - h * 0.02, l * 0.46, h * 0.5, 0, 0, 6.2832); c.fill();
      c.beginPath(); c.ellipse(cx + l * 0.2, cy - h * 0.18, l * 0.28, h * 0.4, 0, 0, 6.2832); c.fill();
      c.fillStyle = P.pilviLampo; c.globalAlpha = 0.65 * lampo; c.beginPath(); c.ellipse(cx - l * 0.1, cy + h * 0.2, l * 0.4, h * 0.22, 0, 0, 6.2832); c.fill(); c.globalAlpha = 1;
    }
  });
  K.taso(30, (c) => K.kiekko(c, { x: SUNPAIKKA(30)[0], y: SUNPAIKKA(30)[1], r: 46, vari: P.aurinko, kehat: [{ r: 1.9, vari: P.kehat[0] }, { r: 3.4, vari: P.kehat[1] }] }));

  // jää (maailma): syvyysliuku, musta kirkas jää, tuulen kinostamat lumilaikut, painehalkeamaharjanne, auringonkiilto, taipuvyöhyke, halkeamat
  K.maailma(9, (c) => {
    const y0 = K.p3(0, 0, 1e4)[1], yB = 1100;
    const g = c.createLinearGradient(0, y0, 0, yB);
    [[60, 0], [6, 1], [2.2, 2], [1.2, 3], [0.8, 4]].forEach(([D, k], i, arr) => {
      const y = D > 50 ? y0 : K.nakyy(D) ? K.p3(0, 0, D)[1] : yB; g.addColorStop(clamp((y - y0) / (yB - y0), i ? 0.001 * i : 0, 1), P.jaa[k]);
    });
    c.fillStyle = g; c.fillRect(-2000, y0, 6000, yB - y0 + 200);
    // kirkas jää: pitkiä, epäsäännöllisiä, tasaisia laikkuja (ei soikioita, ei tummia): taivasta heijastava vaalea pinta ja katkonainen lumireuna
    for (let i = 0; i < 40; i++) {
      const D = lz(0.95, 14, hash(i * 3.3 + 0.2)), X = lerp(-5200, 2600, hash(i * 7.1 + 1.1));
      if (!K.nakyy(D)) continue;
      const [x, y, k] = K.p3(X, 0, D), rx = (160 + 520 * hash(i * 1.7)) * k, ry = Math.max(2, rx * (0.03 + 0.035 * hash(i * 5.3)));
      if (x + rx < -200 || x - rx > 2120 || y > 1300) continue;
      const n = 14, pyt = hash(i * 2.9 + 0.4), ylo = [], ala = [];
      for (let j = 0; j <= n; j++) {   // epäsymmetrinen: toinen pää tylppä, toinen kapea; reunat repaleiset
        const u = j / n, env = Math.pow(Math.sin(Math.PI * Math.pow(u, 0.6 + 0.8 * pyt)), 0.75), xx = x + rx * (2 * u - 1);
        ylo.push([xx, y - ry * env * (0.8 + 0.4 * hash(i * 3.1 + j * 1.9))]); ala.push([xx, y + ry * 0.8 * env * (0.8 + 0.4 * hash(i * 5.1 + j * 2.3))]);
      }
      c.fillStyle = P.taivas[1]; c.globalAlpha = 0.5; c.beginPath(); ylo.forEach((q, j) => (j ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); for (let j = n; j >= 0; j--) c.lineTo(ala[j][0], ala[j][1]); c.closePath(); c.fill();
      c.strokeStyle = P.lumi; c.lineCap = 'round'; c.lineWidth = Math.max(1, 2.2 * k);   // lumireuna vain osassa yläreunaa
      for (let j = 1; j <= n; j++) { if (hash(i * 7.7 + j * 3.3) < 0.35) continue; c.globalAlpha = 0.45; c.beginPath(); c.moveTo(ylo[j - 1][0], ylo[j - 1][1] - 0.5 * k); c.lineTo(ylo[j][0], ylo[j][1] - 0.5 * k); c.stroke(); }
      c.globalAlpha = 1;
    }
    // auringon valopolku jäässä (matta jää: himmeä, katkonainen): lyhyitä vaakaviiruja auringon alla, kapea horisontissa ja leveämpi kameraa kohti, himmenee lähellä; staattinen (ei välkettä, ei aaltoa)
    { const gx = au.vx, gg = c.createRadialGradient(gx, y0 + 6, 4, gx, y0 + 6, 420);
      gg.addColorStop(0, 'rgba(255,240,222,0.28)'); gg.addColorStop(1, 'rgba(255,240,222,0)'); c.save(); c.translate(0, y0 + 6); c.scale(1, 0.25); c.translate(0, -(y0 + 6)); c.fillStyle = gg; c.fillRect(gx - 500, y0 - 500, 1000, 1000); c.restore();
      for (let i = 0; i < 34; i++) {
        const D = lz(30, 0.95, (i + 0.5) / 34); if (!K.nakyy(D)) continue;
        const [, y, k] = K.p3(0, 0, D); if (y > 1090) continue;
        const hw = 8 + 150 * clamp(Math.log(30 / D) / Math.log(30 / 0.95), 0, 1) ** 1.3, dim = 1 - smooth(0.2, 1, clamp(Math.log(2.6 / D) / Math.log(2.6 / 0.9), 0, 1)) * 0 - 0.65 * smooth(1.8, 0.95, D);
        for (let j = 0; j < 4; j++) {
          const hs = hash(i * 7.7 + j * 3.1), l = hw * (0.25 + 0.5 * hash(i * 2.9 + j * 5.3)), x = gx + (hash(i * 4.1 + j * 1.3) - 0.5) * 1.8 * hw;
          if (hs < 0.25) continue;
          c.fillStyle = '#FFF4E2'; c.globalAlpha = 0.5 * dim * (0.5 + 0.5 * hs); c.fillRect(x - l / 2, y - Math.max(1.1, 1.6 * k * 0.5), l, Math.max(1.4, 2.4 * Math.min(k, 2.5) * 0.6));
        }
      }
      c.globalAlpha = 1; }
    // hiushalkeamat (jään vastaus askelten välissä) ja pääsyöte (aksentti_A_042: kantapäästä selälle)
    for (const h of V.vast) { const x = (t - h.t0) / 0.45; if (x > 0) piirraPuu(c, K, h.puu, x); }
    const uh = (t - V.tA42) / HALKEAMA.kesto;
    if (uh > 0) piirraPuu(c, K, V.paa, uh);
  });

  // tuulen ajama lumi: kaistoittain syvyyden mukaan, jotta saaret, hahmo ja laituri peittävät ja ovat peitettyinä oikein
  { const amp2 = clamp((V.taso(t) - 0.4) / 0.4, 0, 1); for (const [lo, hi, d] of AJO_KAISTAT) K.maailma(d, (c) => ajolumi(c, K, t, V, au, esteet, amp2, lo, hi)); }

  // vastaranta ja saaret (lumisia mäntyjä; ilmaperspektiivi: kaukana vaaleampi ja sinisempi)
  K.taso(14, (c) => K.vaara(c, { x0: -5000, x1: 6000, y: yS(14) + 1, h: 46, siemen: 3, vari: P.kauko, valoVari: P.kaukoV, valo: 3, alas: 2 }));
  const saari = (D, x0, x1, h, siemen, vari, valoVari, mannyt) => K.taso(D, (c) => {
    const yb = yS(D) + 1, w = x1 - x0;
    const f = (x) => smooth(x0, x0 + w * 0.3, x) * smooth(x1, x1 - w * 0.35, x) * (0.75 + 0.25 * Math.cos((x - x0) * 0.012 + siemen));
    const pk = valoPaikalle(K, K.nakyma((x0 + x1) / 2, 0, D)[0]), hs = K.valo.heitto; pk();
    c.fillStyle = 'rgba(40,56,76,0.2)'; c.beginPath(); c.moveTo(x0, yb);   // saaren heittovarjo jäälle: aurinkoa vastapäätä, katsojaa kohti
    for (let x = x0; x <= x1; x += 10) c.lineTo(x + hs[0] * h * f(x), yb + hs[1] * h * f(x)); c.lineTo(x1, yb); c.closePath(); c.fill();
    K.vaara(c, { x0, x1, y: yb, h, vari, valoVari, valo: 3 + 0.05 * h, profiili: f, alas: 2 });
    const maa = (cc) => { cc.moveTo(x0, yb + 2); for (let x = x0; x <= x1; x += 10) cc.lineTo(x, yb - h * f(x) - 1); cc.lineTo(x1, yb + 2); cc.closePath(); };
    c.fillStyle = P.lumi; c.beginPath(); c.moveTo(x0, yb - h * f(x0));
    for (let x = x0; x <= x1; x += 8) c.lineTo(x, yb - h * f(x) - 1);
    for (let x = x1; x >= x0; x -= 8) c.lineTo(x, yb - h * f(x) + (4 + 0.09 * h) * (0.6 + 0.4 * Math.sin(x * 0.07 + siemen)) * (f(x) > 0.05 ? 1 : 0));
    c.closePath(); c.fill();
    for (let i = 0; i < mannyt; i++) {
      const x = x0 + w * (0.12 + 0.76 * (i + 0.5) / mannyt) + 12 * (hash(siemen * 5 + i) - 0.5), hh = h * f(x);
      if (hh < h * 0.25) continue;
      const gy = yb - hh + 6, mh = h * (0.9 + 0.9 * hash(siemen * 3 + i)), po = { x, y: gy, h: mh, siemen: siemen * 10 + i, tuuli: tuuliK(1.0) * 0.3 };
      const pv = valoPaikalle(K, K.nakyma(x, 0, D)[0]);   // männyn heittovarjo saaren lumelle ja rinteelle (ei taivaalle), ennen puuta
      K.heittoVarjo(c, { x, y: gy, voima: 0.8, leike: maa, kehys: [x - 0.5 * mh, gy - mh - 4, x + 0.5 * mh, gy + 2] }, (b) => K.manty(b, { ...po, vari: '#000', valoVari: '#000', runko: '#000', valo: 0 }));
      pv();
      K.manty(c, { ...po, vari: P.manty, valoVari, valo: 0.05 });
    }
  });
  [[-1500, -700, 30, 21], [-300, 380, 36, 22], [1000, 1700, 32, 23], [2100, 2900, 30, 24]].forEach(([a, b, h, s]) => saari(8, a, b, h, s, P.saari2, P.kaukoV, 9));
  [[-1100, -300, 62, 31], [100, 620, 70, 32], [1250, 1750, 60, 33]].forEach(([a, b, h, s]) => saari(4.5, a, b, h, s, P.saari3, P.saariValo, 7));
  [[-1000, -420, 50, 41], [750, 1050, 52, 42], [1500, 1900, 46, 43]].forEach(([a, b, h, s]) => saari(3.2, a, b, h, s, P.saari, P.saariValo, 4));
  [[-900, -160, 110, 51], [1000, 1500, 100, 52]].forEach(([a, b, h, s]) => saari(2.1, a, b, h, s, P.saari, P.saariValo, 6));

  // laituri (K01:n laituri sivusta, lumen peitossa): kansi D 0.95..1.07, tolpat ja etureuna
  const PX1 = 2300;
  K.maailma(1.03, (c) => {
    const p = (X, Y, D) => K.p3(X, Y, D), A = [p(X_EDGE, DECK, 0.95), p(PX1, DECK, 0.95), p(PX1, DECK, 1.07), p(X_EDGE, DECK, 1.07)];
    c.fillStyle = P.kansi; c.beginPath(); A.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.closePath(); c.fill();
    c.fillStyle = P.kansiV; c.beginPath(); [p(X_EDGE, DECK, 1.0), p(PX1, DECK, 1.0), p(PX1, DECK, 1.07), p(X_EDGE, DECK, 1.07)].forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.closePath(); c.globalAlpha = 0.5; c.fill(); c.globalAlpha = 1;
    c.strokeStyle = P.rako; for (let X = X_EDGE + 40; X < PX1; X += 46) { const a = p(X, DECK, 0.95), b = p(X + 6, DECK, 1.07); if (a[0] < -50 || a[0] > 2000) continue; c.lineWidth = Math.max(0.8, 1.2 * a[2]); c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]); c.stroke(); }
    const e = p(X_EDGE, DECK, 0.95), e2 = p(X_EDGE, DECK, 1.07);   // pään lumireuna
    c.fillStyle = P.lumi; c.beginPath(); c.moveTo(e[0], e[1]); c.lineTo(e2[0], e2[1]); c.lineTo(e2[0] - 7 * e[2], e2[1] + 4 * e[2]); c.lineTo(e[0] - 9 * e[2], e[1] + 3 * e[2]); c.closePath(); c.fill();
  });
  K.maailma(0.95, (c) => {
    const p = (X, Y, D) => K.p3(X, Y, D), a = p(X_EDGE, DECK, 0.95), b = p(PX1, 0, 0.95);
    { const pv = valoPaikalle(K, clamp((Math.max(a[0], 0) + Math.min(b[0], 1920)) / 2, 0, 1920));   // laiturin ja tolppien heittovarjo jäälle (sama valo kuin hahmolla), ennen laituria
      K.heittoVarjo(c, { x: a[0], y: b[1], alfa: 0.5, kehys: [a[0], a[1], b[0], b[1]] }, (s) => s.fillRect(a[0], a[1], b[0] - a[0], b[1] - a[1])); pv();
      for (let X = X_EDGE + 24; X < PX1; X += 220) {
        const q = p(X, DECK + 12, 0.95), r = p(X, 0, 0.95), wd = 12 * q[2];
        if (q[0] < -100 || q[0] > 2020) continue;
        const pt = valoPaikalle(K, q[0]);
        K.heittoVarjo(c, { x: q[0], y: r[1], alfa: 0.5, kehys: [q[0] - wd, q[1] - wd, q[0] + wd, r[1]] }, (s) => { s.fillRect(q[0] - wd / 2, q[1], wd, r[1] - q[1]); s.beginPath(); s.ellipse(q[0], q[1], wd * 0.7, wd * 0.32, 0, 0, 6.2832); s.fill(); }); pt();
      } }
    c.fillStyle = P.kylki; c.fillRect(a[0], a[1], b[0] - a[0], b[1] - a[1]);
    c.fillStyle = P.lumi; c.fillRect(a[0], a[1] - 1, b[0] - a[0], Math.max(2, 4 * a[2]));
    for (let X = X_EDGE + 24; X < PX1; X += 220) {
      const q = p(X, DECK + 12, 0.95), r = p(X, 0, 0.95), wd = 12 * q[2];
      if (q[0] < -100 || q[0] > 2020) continue;
      c.fillStyle = P.tolppa; c.fillRect(q[0] - wd / 2, q[1], wd, r[1] - q[1]);
      c.fillStyle = P.lumi; c.beginPath(); c.ellipse(q[0], q[1], wd * 0.7, wd * 0.32, 0, Math.PI, 2 * Math.PI); c.fill();
      c.fillStyle = P.lumiV; c.beginPath(); c.ellipse(r[0], r[1] + 1, wd * 1.3, wd * 0.28, 0, 0, 6.2832); c.fill();
    }
  });

  // hahmo (kohtaus alkaa puolikuvassa: hän kävelee jo laiturilla kortti kädessä)
  K.taso(1.0, (c) => {
    const h = hahmoParam(V, S, t), w = (d) => 0.3 + 0.6 * V.tuuliH(t - d) + 0.25 * smooth(V.tT22 - 0.5, V.tT22 + 0.8, t);
    // lumipoly kantapäistä: kokeet (pienet) ja aksentti_A_042 (isompi)
    const yI = VR;
    V.tap.forEach((tt, i) => lumipoly(c, X_STAND - 1.5 * U, yI, tt, t, [8, 11, 14][i], 0.7 + 0.15 * i, 7 + i * 5));
    lumipoly(c, V.Xh, yI, V.tA42, t, 22, 1.5, 31);
    // YKSI varjo (valonlähde: matala aurinko SUN vasemmalla horisontissa): lähtee jalkapohjista poispäin auringosta (oikealle, katsojaa kohti), seuraa maan muotoa
    const reuna = K.tasolle(K.p3(X_EDGE, DECK, 1.0), 1.0)[0], dl = V.deckLeft(t);
    maanVarjo(c, K, { x: h.x, y: h.y, as: h.as, tuuli: w(0), tuuliHelma: w(0.55), tuuliTukka: w(0.2), alfa: 0.5, pit: 1,
      maa: (xw) => DECK * smooth(reuna - 14, reuna + 14, xw), jalka: dl });
    K.hahmo(c, { x: h.x, y: h.y, korkeus: HK, suunta: -1, asento: h.as, tuuli: w(0), tuuliHelma: w(0.55), tuuliTukka: w(0.2), varjoAlfa: 0, kontakti: 0 });
    // hengityshöyry: yksi uloshengitys per tahti, ajelehtii tuulen mukana oikealle ja nousee
    for (const tb of V.tahdit) {
      const a = t - tb - 0.15; if (a < 0 || a > 1.5 || tb < V.tCut - 1.5) continue;
      const [sx, sy] = suu(V, S, tb + 0.15), r = (7 + 22 * a) * (HK / 260), al = 0.5 * (1 - a / 1.5) * smooth(0, 0.12, a);
      c.fillStyle = P.hoyry; c.globalAlpha = al; c.beginPath(); c.ellipse(sx - 10 + 46 * a * (0.5 + V.tuuliH(t)), sy - 26 * a, r, r * 0.8, 0, 0, 6.2832); c.fill();
      c.beginPath(); c.ellipse(sx - 4 + 70 * a * (0.5 + V.tuuliH(t)), sy - 34 * a - 4, r * 0.7, r * 0.55, 0, 0, 6.2832); c.fill();
    }
    c.globalAlpha = 1;
  });
  // lumi pöllähtää särön kohdalta (aksentti_A_042), ennen hahmoa ja laiturin etureunaa
  K.maailma(1.01, (c) => sarkyvaLumi(c, K, V.paa, V.tA42, HALKEAMA.kesto, t, tuuliK(0.2)));

  // etuala: kallio ja katajat vasemmassa alakulmassa (K01), katajan lumi putoaa aksentti_A_041:ssä; jäätyneet kaislat
  K.taso(0.6, (c) => {
    const f = (x) => smooth(520, 760, x) * smooth(1250, 980, x) * (0.8 + 0.2 * Math.cos(x * 0.01));
    const yb = yS(0.6) + 30;
    K.vaara(c, { x0: 500, x1: 1300, y: yb, h: 120, vari: P.kallio, valoVari: P.kallioValo, valo: 4, profiili: f, alas: 600 });
    c.fillStyle = P.lumi; c.beginPath(); c.moveTo(500, yb - 120 * f(500) + 2);
    for (let x = 500; x <= 1300; x += 12) c.lineTo(x, yb - 120 * f(x) - 3);
    for (let x = 1300; x >= 500; x -= 12) c.lineTo(x, yb - 120 * f(x) + 9 + 5 * Math.sin(x * 0.05));
    c.closePath(); c.fill();
    const rock = (cc) => { cc.moveTo(500, yb + 20); for (let x = 500; x <= 1300; x += 12) cc.lineTo(x, yb - 120 * f(x) - 3); cc.lineTo(1300, yb + 20); cc.closePath(); };
    for (let i = 0; i < 4; i++) {
      const x = 640 + i * 90 + 30 * hash(i * 3.1), gy = yb - 120 * f(x) + 8, kh = 70 + 50 * hash(i * 7.7);
      const ko = { x, y: gy, h: kh, siemen: 20 + i, tuuli: tuuliK(0.6), leveys: 0.55 };
      const pv = valoPaikalle(K, K.nakyma(x, 0, 0.6)[0]);   // katajan heittovarjo kallion lumelle (ei taivaalle), ennen puuta
      K.heittoVarjo(c, { x, y: gy, voima: 0.8, leike: rock, kehys: [x - kh * 0.4, gy - kh - 4, x + kh * 0.4, gy + 2] }, (b) => K.kuusi(b, { ...ko, vari: '#000', valoVari: '#000', valo: 0 }));
      pv();
      K.kuusi(c, { ...ko, vari: P.kataja, valoVari: P.kallioValo, valo: 0.03 });
    }
    const u = t - V.tA41;
    if (u > 0 && u < POLLAHDYS.kesto) {
      const v = u / POLLAHDYS.kesto, a = smooth(0, POLLAHDYS.nousu / POLLAHDYS.kesto, v) * (1 - smooth(0.4, 1, v));
      const x0 = 790, y0 = yb - 120 * f(790) - 100;
      c.fillStyle = P.lumi; c.globalAlpha = a;
      for (let i = 0; i < 40; i++) {
        const hx = hash(i * 2.3), hy = hash(i * 4.1), r = 2 + 4 * hash(i * 6.7);
        const x = x0 + (hx - 0.5) * 120 * Math.sqrt(v) + 40 * v, y = y0 + (hy - 0.3) * 40 * Math.sqrt(v) + 130 * v * v;
        c.beginPath(); c.ellipse(x, y, r * (1 + v), r * (1 + v), 0, 0, 6.2832); c.fill();
      }
      c.globalAlpha = 1;
    }
  });
  K.taso(0.5, (c) => K.kaislat(c, { x0: 1340, x1: 1900, y: 1130, h: 280, n: 26, siemen: 3, taipuma: tuuliK(0.4), vari: P.kaisla }));
  K.taso(0.45, (c) => K.kaislat(c, { x0: 450, x1: 700, y: 1130, h: 230, n: 14, siemen: 8, taipuma: tuuliK(0.3), vari: P.kaisla2, paksuus: 1.2 }));

  // lumisade: hiutaleet kulkevat integroidulla orkesterikanavalla (hidastuu tyvenessä)
  K.taso(2.6, (c) => K.lumi(c, { t: lumiT, n: 150, siemen: 5, tuuli: 0.5, nopeus: 60, koko: 1.5, vari: P.lumi, x0: -300, x1: 2300, y0: -100, y1: 1150 }));
  K.taso(0.85, (c) => K.lumi(c, { t: lumiT, n: 34, siemen: 9, tuuli: 0.5, nopeus: 110, koko: 1.6, vari: P.lumi, x0: -300, x1: 2300, y0: -100, y1: 1150 }));

}

export const kortti = teeKortti({
  id: 'k14', peili: true, otsikko: 'Saimaa · joulukuu', paletti: P,
  valo: { kohti: [-0.6, -0.3], vari: '#F4F1E8', varjo: '#2A3760', heitto: [0.5, 0.18], reuna: 0.45, savy: 0.14 },
  horisontti: HOR, vesiraja: VR, valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
