// k17 "Tunturi · pakkasmyrsky" – versio 4 (käsikirjoitus v3, K17). Kirjasto: visual/kortti.js + kohtaukset/tunturi.js + kortti_esine.js.
// HALUAA yli viimeisen tunturin · TEKEE kahlaa uppoavassa hangessa (askel = neljä iskua: nosto, keinu, upotus, painonsiirto), kaatuu
// polvilleen (subito_f_022), raahaa itseään käsillä, nousee kolmesti (aihe_F_1..3) · ESTE myrsky, joka repii lumiliput ja kaataa ·
// TUNNE sitkeys -> voitto. t13: myrsky aukeaa, laaksossa näkyvät kaupungin valot; kortti (iso kuva, sama katu) hänen kädessään.
// Laella hän huutaa; tuuli loppuu kuin seinään (pudotus_004). Ei punaista, ei kehystä.
// Käyttö: visual/index.html?kohtaus=k17
//
// ANKKURITAULUKKO (CLAUDE.md 1). Soitinkanavista käytetty vain luotettavaa: orkesteri_aanekkyys (kokonaisääni), korkea (puhaltimet, pehmeä).
//   näkyvä asia / liike                          | cue / kanava                                          | aikavakio / muoto
//   -- viisi musiikkikerrosta --
//   1 PULSSI JA RYTMI
//     askeleen neljä vaihetta (nosto, keinu, upotus,  | S.ev.iskut: neljä peräkkäistä iskua = yksi askel (tb[0..4])      | pchip-jono, nopeus jatkuva
//       painonsiirto); keho liikkuu vain siirto-iskuilla |   viimeinen askel pysähtyy jalka ilmassa fermaatti_032 (alku..loppu)
//     käsivetojen sykli (raahautuminen polvillaan)   | S.ev.iskut 585.12 -> 594.28, neljä iskua per veto             | sama
//     teon laatu vaihtuu rytmin vaihtuessa           | soitinryhmat rytmin_vaihdot (545.64, 577.98, 587.86, 592.14, 611.76) | 0.6 s smoothstep: nosto, heilunta, lumen tiheys
//   2 MELODIA                                       | aihe_F_1..3 (teemaesiintymät); melodiaa ei erikseen kuvassa, katse nousee nousuissa | nousu 60 / 55 / 40 % esiintymästä
//   3 BASSO/URKUPISTE = MAA                        | orkesteri_aanekkyys S.voima (hanki: lumijuovat, porot huojuvat jousi); ei erillistä bassokanavaa | massa 1 kitka 1 / jousi 1.5
//   4 SOITIN = KUKA LIIKKUU
//     jouset = myrsky ja hanki (tuiskujuovat, ajolumi, porot) | orkesteri_aanekkyys S.voima / S.pehmea                      | 0.3 / 1.5
//     yläpuupuhaltimet = lumilippojen reunat valossa korkealla | tasanne_ff_005..010, aksentti_A_046..049 (kukin yhden lipan) | repeäminen 0.03 s per kohta, lento 1.8 s
//     hengityksen höyry                               | korkea (S.pehmea)                                            | 0.15 / 0.9
//   5 PIDETYT JA SISÄÄNTULOT
//     fermaatti_032: pysähdys jalka ilmassa           | fermaatti_032.alku .. loppu                                   | pito, sitten upotus
//     fermaatti_034 (3.3 s): hän pitää pintansa, nojaa  | fermaatti_034 / subito_f_021 -> subito_f_022                | tuuliV (jousi 1.5)
//     fermaatti_040: sisäänhengitys                  | fermaatti_040.alku .. loppu                                   | 0.4 s
//     fermaatti_041: huuto jäätyy ilmaan               | fermaatti_041 -> pudotus_004                                  | suu kiinni 0.25 s (seinä)
//   -- yksittäiset --
//   askeleet kahlatessa (jalat uppoavat, eivät liu'u)  | S.ev.iskut ryhmittäin (4), ensimmäinen ja viimeinen askel ankkuroitu t0 / fermaatti_032 | askelen pituus 26 px = kuljettu matka
//   lumiliput 1..10 repeävät (eri kohdista)         | tasanne_ff_005, _006, aksentti_A_046, tasanne_ff_007, aksentti_A_047, tasanne_ff_008,
//                                                    |   aksentti_A_048, tasanne_ff_009, tasanne_ff_010, aksentti_A_049 (aikajärjestyksessä) | S.ennakoi 0.5 s
//   puuska työntää (nojaa taakse)                   | subito_f_021                                                 | ennakoi 0.1 / 1.0 gauss
//   puuska kaataa polvilleen                        | subito_f_022 (+ tasanne_ff_008)                              | 1.0 s smoothstep
//   kamera lähikuvaan polvillaan                    | tasanne_ff_008.alku -> aihe_F_1.alku                          | smoothstep ankkurien välissä
//   nousu 1: polvelta kyyryyn                       | aihe_F_1                                                     | 60 % esiintymästä
//   nousu 2: kyyrystä puoliksi pystyyn              | aihe_F_2                                                     | 55 %
//   kortti taskusta käteen                          | tasanne_ff_010.alku -> t13                                    | smoothstep
//   myrsky aukeaa, kaupungin valot (iso kuva)       | t13 (S.ennakoi 1.2 s ennen, pysyy auki pudotus_004:ään)       | 1.2 s
//   kortti lähikuvassa (hän pitää kiinni), sama katu | t13 -> aihe_F_3.alku + 0.4                                  | nousu 0.8 s, lasku 0.6 s
//   nousu 3: täyteen asentoon                       | aihe_F_3                                                     | 40 % esiintymästä
//   huuto: henkäys, suu aukeaa, kaiku                | fermaatti_040 (henkäys) -> seuraava isku (huuto), kaiut iskuilla | 0.4 s; kaiku 1.6 s
//   tuuli loppuu kuin seinään                       | pudotus_004                                                  | 0.25 s
// Diskreettien tekojen väli: pisin hiljainen kohta n. 3 s (fermaatti_034: nojaa tuulta vasten, pää ja kädet liikkuvat jatkuvasti).
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT, TOIMINNOT, sekoitaAsento } from '../keho.js';
import { ILMEET } from '../hahmo.js';
import { piirraKortinKadet, piirraKorttiEsine, korttiKuvaKehoon, KORTTI_SUHDE } from './kortti_esine.js';
import { maisema, hahmoX, lakiY, LAKI, PAL_TALVI, sekoitaVari } from './tunturi.js';

// paletti: sinisempi varjo, kontrastia; ei punaista
const P = { ...PAL_TALVI, tunturi: '#4F6288', tunturiV: '#7F91B3', tunturiLumi: ['#8FA0BE', '#BDC9DB'], kauko: '#7283A6', kaukoV: '#B2BDD0', kaukoLumi: ['#ABB7CC', '#D3DAE6'],
  laki: '#BAC6D9', lakiV: '#EEF2F8', kuusi: '#232B3E', kuusiV: '#C9D2E0', verho: '#D5DCE7' };

const { sin, cos, exp, abs, min, max, PI, hypot, floor, sqrt, atan2 } = Math;
const HAHMO_H = 220, PH = HAHMO_H / 7.5;
const L = 26, C = 22;                       // askelen pituus (kuljettu matka) ja vedon pituus polvillaan, px
const SINK = { x0: 1.65, x1: 1.4, polvi: 0.95 };    // hangen syvyys (pään mittoina) kahlatessa / polvillaan
const NILKKA = 0.28;
const NOUSU = [0.6, 0.55, 0.4];
const POLLAHDYS = 2.2, SEINA = 0.25;
const KORTTI_D = 0.0124;
const HUUTO_ILME = { ...ILMEET.paatos, huuto: 0.85, suuAukko: 0.95, leukaAlas: 0.75, suuLeveys: 0.35, suuKaari: 0.35, kulmaKurtistus: 0.1, kulmaSisa: 0.1, luomiAukko: 0.7, katseY: -0.2, poskiJannitys: 0, alaluomiJannitys: 0, leuanTyonto: 0, nyokkays: 0 };
const TUULI_ILME = { ...ILMEET.uhma, luomiAukko: 0.26, katseY: 0.15, alaluomiJannitys: 0.8 };
// huuto laella: leveä asento, rintakehä auki, pää taakse, nyrkit sivuilla
const HUUTO_P = { ...ASENNOT.leveasti, lx: -0.1, ly: 3.95, s1: -8, s2: -16, kaula: 4, paa: -20, olat: 0.5, vE: [-58, 26, 0], vT: [52, 24, 0], kE: 4, kT: 4, jE: [1.7, 0.28, 10], jT: [-1.7, 0.28, -10] };
const SURU_ILME = { ...ILMEET.suru, luomiAukko: 0.22 };
let RYTMI = null;                           // soitinryhmat_kullervo1.json (rytmin_vaihdot), ladataan alusta():ssa

const sm01 = (x) => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
const sekoitaIlme = (a, b, k) => { const o = {}; for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) o[key] = lerp(a[key] ?? 0, b[key] ?? 0, k); return o; };
const ilmeOlio = (x) => (typeof x === 'string' ? ILMEET[x] : x);
function pchip(pts) {   // monotoninen kuutiointerpolaatio; peräkkäiset samat arvot = pysähdys (kulmakerroin 0)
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
// kaukaiset harjat (tunturit-funktion profiili, samat siemenet kuin tunturi.js:ssä): lumiliput istuvat harjalla
const harja = (siemen, y, h) => (x) => { let v = 0; for (let i = 0; i < 3; i++) { const a = hash(siemen + i * 3.1), fr = 0.0011 * (1 + i * 1.9 + a); v += (0.62 / (i + 1)) * (0.5 + 0.5 * cos(x * fr + a * 6.3)); } return y - h * clamp(v / 1.05, 0.05, 1) ** 1.3; };
const HARJA = { 5: harja(11, 712, 170), 9: harja(3, 668, 120) };

// ---------------- asennot ----------------
const ilma = (x, y, k) => [x, y, k];
const WADE = { ...ASENNOT.uhma, lx: 0.3, ly: 3.95, s1: 22, s2: 24, kaula: 26, paa: 14, olat: 0.4, olkaEteen: 0.12, kaanto: 0.66, vE: [0, 60, 0], vT: [58, 120, 0], kE: 1, kT: 4 };
const KYYRY = { ...ASENNOT.uhma, lx: 0.2, ly: 2.75, s1: 30, s2: 32, kaula: 34, paa: 18, olat: 0.35, vE: [24, 14, 0], vT: [30, 16, 0], kE: 1, kT: 1, jE: [1.05, 0.28, 0], jT: [-0.85, 0.28, 12], ilme: 'uhma' };
const LEVEA = { ...ASENNOT.leveasti, vE: [-28, 22, 0], vT: [24, 22, 0], kE: 1, kT: 1, ly: 3.95 };
const KNEEL = { ...ASENNOT.polvillaan, lx: 0.1, ly: 2.0, s1: 26, s2: 44, kaula: 40, paa: 30, olat: 0.3, kaanto: 0.58, vE: [50, 118, 0], vT: [20, 50, 0], kE: 4, kT: 1, jE: ilma(-1.45, 0.4, 70), jT: ilma(-1.65, 0.4, 72) };
const KNEEL_PYSTY = { ...ASENNOT.polvillaan, lx: 0.0, ly: 2.2, s1: 16, s2: 26, kaula: 30, paa: 22, olat: 0.2, vE: [20, 10, 0], vT: [30, 12, 0], kE: 1, kT: 1, jE: ilma(-1.5, 0.78, 70), jT: ilma(-1.65, 0.78, 72) };

// ---------------- valmistelu ----------------
function valmistele(S) {
  const ta = (id) => { const c = S.cue(id); return c.t ?? c.alku; };
  const t0 = S.cue('tasanne_ff_004').alku, t13 = S.aikaAnkkurista('t13'), tLoppu = S.aikaAnkkurista('t14'), tP4 = S.cue('pudotus_004').t;
  const ffId = ['tasanne_ff_005', 'tasanne_ff_006', 'tasanne_ff_007', 'tasanne_ff_008', 'tasanne_ff_009', 'tasanne_ff_010'];
  const ff = ffId.map((id) => S.cue(id).alku), ak = ['aksentti_A_046', 'aksentti_A_047', 'aksentti_A_048', 'aksentti_A_049'].map(ta);
  const iskutLiput = [...ff, ...ak].sort((a, b) => a - b);
  const F = S.teemaEsiintymat('aihe_F').filter((e) => ['aihe_F_1', 'aihe_F_2', 'aihe_F_3'].includes(e.id)).sort((a, b) => a.alku - b.alku);
  const fer32 = S.cue('fermaatti_032'), fer40 = S.cue('fermaatti_040'), fer41 = S.cue('fermaatti_041');
  const tG1 = ta('subito_f_021'), tK = ta('subito_f_022');
  const isk = S.ev.iskut;
  const near = (x) => { let b = 0; for (let i = 1; i < isk.length; i++) if (abs(isk[i] - x) < abs(isk[b] - x)) b = i; return b; };

  // --- kahlaus: askel = neljä iskua. Viimeinen askel: nosto, keinu, pito (fermaatti_032), upotus, painonsiirto puuskaan (subito_f_021) ---
  const iF = near(fer32.alku);
  const wade = [];
  { const last = { T: [isk[iF - 2], isk[iF - 1], fer32.alku, fer32.loppu, fer32.loppu + 0.7, tG1], Pv: [0, 0.25, 0.5, 0.5, 0.75, 1] };
    let st = iF - 2; const lista = [last];
    for (;;) { st -= 4; if (st < 0) break; lista.unshift({ T: [isk[st], isk[st + 1], isk[st + 2], isk[st + 3], isk[st + 4]], Pv: [0, 0.25, 0.5, 0.75, 1] }); if (isk[st] <= t0) break; }
    lista.forEach((s, k) => { s.k = k; s.f = pchip(s.T.map((tt, i) => [tt, s.Pv[i]])); s.tLift = s.T[0]; s.tPlant = s.T[s.T.length - 2]; wade.push(s); });
  }
  // --- polvillaan raahautuminen: veto = neljä iskua alkaen A_048:sta (tasanne_ff_008 jälkeen) ---
  const tA48 = ta('aksentti_A_048'), crawl = [];
  { let i = near(tA48);
    for (; isk[i + 4] <= F[0].alku - 0.4; i += 4) { const s = { T: [isk[i], isk[i + 1], isk[i + 2], isk[i + 3], isk[i + 4]], Pv: [0, 0.25, 0.5, 0.75, 1], k: crawl.length }; s.f = pchip(s.T.map((tt, j) => [tt, s.Pv[j]])); crawl.push(s); } }
  const N = wade.length, M = crawl.length;
  const XEND = LAKI.x + 10, X0 = XEND + N * L + M * C;
  const gb = (u) => sm01((u - 0.6) / 0.4), gc = (u) => sm01((u - 0.45) / 0.4);
  const stepAt = (lista, t) => {
    if (t <= lista[0].T[0]) return { st: lista[0], u: 0 };
    for (const s of lista) if (t < s.T[s.T.length - 1]) return { st: s, u: s.f(t) };
    return { st: lista[lista.length - 1], u: 1 };
  };
  const progW = (t) => { const { st, u } = stepAt(wade, t); return st.k * L + L * gb(u); };
  const progC = (t) => { if (t <= crawl[0].T[0]) return 0; const { st, u } = stepAt(crawl, t); return st.k * C + C * gc(u); };
  const prog = (t) => progW(t) + progC(t);
  const xb = (t) => X0 - prog(t);
  const tCrawl0 = crawl[0].T[0], tCrawl1 = crawl[M - 1].T[4];

  // --- rytmin vaihdot -> teon laatu (nosto, heilunta, lumen tiheys) ---
  const vaihdot = RYTMI.rytmin_vaihdot.filter((v) => v.aika >= t0 - 30 && v.aika <= tLoppu + 5).sort((a, b) => a.aika - b.aika);
  const rp = (m) => (/nopea figuraatio/.test(m) ? { nosto: 1.0, heilu: 1.0, tiheys: 1.8 } : /trioli/.test(m) ? { nosto: 1.15, heilu: 1.9, tiheys: 1.25 } : /kaksijako/.test(m) ? { nosto: 1.3, heilu: 1.0, tiheys: 1.0 } : { nosto: 1.0, heilu: 1.0, tiheys: 1.3 });
  const osat = [{ t: -1e9, p: rp(vaihdot[0].mista) }, ...vaihdot.map((v) => ({ t: v.aika, p: rp(v.mihin) }))];
  const rytmi = (t) => {
    let p = osat[0].p;
    for (let i = 1; i < osat.length; i++) { const e = sm01((t - (osat[i].t - 0.3)) / 0.6); p = { nosto: lerp(p.nosto, osat[i].p.nosto, e), heilu: lerp(p.heilu, osat[i].p.heilu, e), tiheys: lerp(p.tiheys, osat[i].p.tiheys, e) }; }
    return p;
  };

  // --- nousut ja huuto ---
  const rise = [sm01Alku(F[0], NOUSU[0]), sm01Alku(F[1], NOUSU[1]), sm01Alku(F[2], NOUSU[2])];
  function sm01Alku(e, osa) { return (t) => smooth(e.alku, e.alku + (e.loppu - e.alku) * osa, t); }
  const tCut0 = t13, tCut1 = F[2].alku + 0.4;                         // kortin lähikuva: t13 -> aihe_F_3 + 0.4
  const tHuuto = isk.find((x) => x >= fer40.loppu - 0.05) ?? fer40.loppu;
  const kaiut = isk.filter((x) => x > tHuuto + 0.1 && x < tP4 - 0.3).slice(0, 4);

  // --- kanavat ---
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const myrsky = S.pehmea('orkesteri_aanekkyys', 0.3, 1.5);
  const juova = S.voima((t) => 0.4 + A(t), { massa: 1, kitka: 1 });
  const huoju = S.voima((t) => A(t) - 0.6, { massa: 2, kitka: 1.5, jousi: 1.5 });
  const tuuliV = S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 });
  const henki = S.pehmea('korkea', 0.15, 0.9);

  const V = { t0, t13, tLoppu, tP4, ff, ak, iskutLiput, F, fer32, fer40, fer41, tG1, tK, wade, crawl, N, M, X0, XEND, stepAt, progW, progC, prog, xb, tCrawl0, tCrawl1,
    gb, gc, rytmi, rise, tCut0, tCut1, tHuuto, kaiut, A, myrsky, juova, huoju, tuuliV, henki, isk };
  V.kamera = valmisteleKamera(V, S);
  V.lipat = valmisteleLiput(V, S);
  return V;
}

// ---------------- hangen syvyys (pään mittoina) ----------------
function sinkH(t, V) {
  const x = V.xb(t), a = clamp((V.X0 - x) / (V.X0 - V.XEND), 0, 1);
  const kahlaus = lerp(SINK.x0, SINK.x1, a);
  const kaato = sm01((t - V.tK) / 1.0);
  const r1 = V.rise[0](t), r2 = V.rise[1](t), r3 = V.rise[2](t);
  let s = lerp(kahlaus, SINK.polvi, kaato);
  s = lerp(s, 0.55, r1); s = lerp(s, 0.25, r2); s = lerp(s, 0.0, r3);
  return s;
}

// ---------------- hahmon asento ----------------
function kahlausAsento(t, V) {
  const { st, u } = V.stepAt(V.wade, t), k = st.k, ry = V.rytmi(t);
  const sw = k % 2 === 0 ? 'T' : 'E';
  const sink = sinkH(t, V), lift = 1.1 * ry.nosto;
  const sb = k * L + L * V.gb(u), X0 = V.X0, G = (p) => lakiY(X0 - p);
  const hs = u < 0.5 ? lerp(-sink, lift, sm01(u / 0.25)) : lerp(lift, -sink, sm01((u - 0.5) / 0.25));
  const fs = (k - 0.5) * L + 2 * L * sm01((u - 0.1) / 0.45), fp = (k + 0.5) * L;
  const rel = (p) => (p - sb) / PH, dg = (p) => (G(sb) - G(p)) / PH;
  const kulma = lerp(0, 46, sm01(u / 0.25) * (1 - sm01((u - 0.5) / 0.25))) + 8 * sin(PI * clamp((u - 0.75) / 0.25, 0, 1));
  const swing = [rel(fs), NILKKA + sink + hs + dg(fs), kulma], stance = [rel(fp), NILKKA + dg(fp), 6 * sm01((u - 0.75) / 0.25)];
  // keho: lantio painuu upotuksessa ja nousee painonsiirrossa; ylävartalo keinuu iskujen mukana
  const dip = 0.2 * sm01((u - 0.5) / 0.25) - 0.2 * sm01((u - 0.75) / 0.25);
  const ew = sm01((u - 0.1) / 0.5), pump = sw === 'E' ? 1 - ew : ew;
  const a = { ...WADE, ly: WADE.ly - dip, s1: WADE.s1 + 4 * sin(PI * clamp((u - 0.5) / 0.5, 0, 1)), vE: [lerp(-18, 30, 1 - pump), 52, 0], ilme: TUULI_ILME,
    jE: sw === 'E' ? swing : stance, jT: sw === 'T' ? swing : stance };
  return a;
}
function tukeutuminen(t, V) {   // fermaatti_034: hän pitää pintansa, nojaa tuulta vasten, pää ja kädet liikkuvat
  const w = sm01((t - V.tG1) / 0.6);
  const s = V.tuuliV.paikka(t);
  return { s1: 10 * w + 5 * sin(s * 1.3), s2: 6 * w, paa: 8 * w + 3 * sin(s * 0.9 + 1), vE: [lerp(10, 34, w) + 6 * sin(s * 1.7), 58 + 8 * w, 0], w };
}
function raahaus(t, V) {   // polvillaan: veto = neljä iskua. Vetävä käsi: ojennus, upotus, veto (keho liikkuu), nosto. Toinen käsi suojaa kasvoja.
  const { st, u } = V.stepAt(V.crawl, t), k = st.k, sinkk = sinkH(t, V);
  const E = k % 2 === 0;                       // vetävä käsi: E (lähi) parillisilla
  const sb = k * C + C * V.gc(u), reach = 1.9, hw = k * C + reach * PH;     // käden maailmapaikka (kiinni hangessa) vedon ajan
  const aktiivi = clamp(sm01(u / 0.12) * (1 - sm01((u - 0.9) / 0.1)), 0, 1);
  const ylos = u < 0.5 ? lerp(0.7, 0.1, sm01((u - 0.2) / 0.3)) : lerp(0.1, 0.5, sm01((u - 0.85) / 0.15));
  const x = u < 0.5 ? lerp(1.0, reach, sm01(u / 0.3)) : (hw - sb) / PH;
  const y = sinkk + ylos - 0.05;
  const ik = [x, y, 70, aktiivi];
  const a = { ...KNEEL, ly: KNEEL.ly - 0.1 * sm01((u - 0.45) / 0.2) + 0.1 * sm01((u - 0.65) / 0.3), s1: KNEEL.s1 + 8 * sm01((u - 0.4) / 0.3) - 8 * sm01((u - 0.7) / 0.3), ilme: SURU_ILME, kT: 1, ikE: [0, 0, 0, 0], ikT: [0, 0, 0, 0] };
  if (E) { a.ikE = ik; a.kE = 4; a.vT = [58, 120, 0]; a.kT = 4; } else { a.ikT = ik; a.kT = 4; a.vE = [22, 30, 0]; a.kE = 1; }
  return a;
}

function asento(t, V) {
  let a;
  const tW1 = V.tG1;
  if (t < tW1 + 0.001) a = kahlausAsento(t, V);
  else {
    a = kahlausAsento(tW1, V);
    const q = tukeutuminen(t, V);
    a = { ...a, s1: a.s1 + q.s1, s2: a.s2 + q.s2, paa: a.paa + q.paa, vE: q.vE };
    const g = V.tuuliV.paikka(t);
    a.lx = a.lx - 0.12 * q.w; a.ly = a.ly - 0.12 * q.w + 0.04 * sin(g * 1.4);
  }
  // puuska työntää (subito_f_021): ylävartalo taakse, kevyt reaktio
  const tyonto = V.rytmi(t).heilu * clamp(1.0 * smooth(V.tG1 - 0.12, V.tG1, t) * (1 - smooth(V.tG1, V.tG1 + 1.0, t)), 0, 1);
  a = { ...a, s1: a.s1 - 14 * tyonto, s2: a.s2 - 10 * tyonto, paa: a.paa - 8 * tyonto, lx: a.lx - 0.2 * tyonto };
  // kaatuminen polvilleen (subito_f_022)
  const kaato = sm01((t - V.tK) / 1.0);
  if (kaato > 0) {
    const polvi = t >= V.tCrawl0 && t < V.tCrawl1 + 0.001 ? raahaus(t, V) : (t >= V.tCrawl1 ? { ...KNEEL_PYSTY } : { ...KNEEL, ilme: SURU_ILME, kT: 1 });
    // vetokäsien ja kyykyn välitila: pehmennä liittymä veron alkuun ja loppuun
    const ala = sm01((t - V.tCrawl0) / 0.5), yla = 1 - sm01((t - (V.tCrawl1 - 0.1)) / 0.9);
    const kneel = sekoitaAsento({ ...KNEEL, ilme: SURU_ILME }, polvi, t >= V.tCrawl1 ? (1 - yla) : ala);
    kneel.ikE = polvi.ikE ?? [0, 0, 0, 0]; kneel.ikT = polvi.ikT ?? [0, 0, 0, 0];
    if (t >= V.tCrawl1) { kneel.ikE = [0, 0, 0, 0]; kneel.ikT = [0, 0, 0, 0]; }
    a = sekoitaAsento(a, kneel, kaato);
    if (kaato > 0.5) { a.ikE = polvi.ikE ?? a.ikE; a.ikT = polvi.ikT ?? a.ikT; }
  }
  // nousut
  const [r1, r2, r3] = V.rise.map((f) => f(t));
  if (r1 > 0) a = sekoitaAsento(a, KYYRY, r1);
  if (r2 > 0) a = sekoitaAsento(a, { ...ASENNOT.uhma }, r2);
  if (r3 > 0) a = sekoitaAsento(a, LEVEA, r3);
  if (r1 > 0) { a.ikE = [0, 0, 0, 0]; a.ikT = [0, 0, 0, 0]; }
  // jatkuva elo: tuuli (F = ma -kanava) heittää ylävartaloa; nousuissa liike koko ajan
  { const sw = V.tuuliV.paikka(t), nm = clamp(0.4 + 0.6 * V.myrsky(t), 0, 1), pu1 = sin(PI * r1), st2 = sin(PI * r2);
    a = { ...a, s1: a.s1 + 4 * nm * sin(sw * 1.1) + 6 * st2 * sin(sw * 0.7 + 2), paa: a.paa + 3 * nm * sin(sw * 0.8 + 1), lx: a.lx + 0.05 * nm * sin(sw * 0.9) + 0.3 * st2 * (1 - r2) * sin(sw * 1.6), ly: a.ly - 0.2 * pu1 + 0.12 * st2 * sin(sw * 1.3) };
    const hold = t >= V.tCrawl1 && r1 <= 0 ? 1 : 0;   // polvilla ennen nousua: hengitys ja käsien painallus hankeen tuulen tahdissa
    if (hold) { const p = sin(sw * 1.9); a = { ...a, ly: a.ly + 0.16 * p, s1: a.s1 + 7 * p, vE: [14 + 12 * p, 8, 0], vT: [26 - 12 * p, 12, 0] }; }
    if (r1 > 0 && r1 < 1) { a.vE = [26 + 30 * pu1, 8 + 10 * pu1, 0]; a.vT = [34 + 34 * pu1, 10, 0]; }
    if (r2 > 0 && r2 < 1) { a.vE = [-24 * st2 + 14, 24, 0]; a.vT = [30 * st2 + 20, 20, 0]; } }
  // ilme
  let il = ilmeOlio(a.ilme);
  il = r3 > 0.5 ? sekoitaIlme(il, { ...ILMEET.uhma, katseY: -0.35, luomiAukko: 0.48 }, 0.8) : r1 > 0.3 ? sekoitaIlme(il, ILMEET.uhma, 0.8) : il;
  // kortti taskusta käteen (tasanne_ff_010 -> t13), laskee taskuun cutaway'n jälkeen
  const kk = smooth(V.ff[5], V.t13 - 0.1, t) * (1 - smooth(V.tCut1 + 0.2, V.tCut1 + 1.3, t));
  if (kk > 0.001) {
    const base = a, kp = { ...TOIMINNOT.kortti(1), nousu: 0, paino: 0 };
    a = sekoitaAsento(a, kp, kk);
    for (const k of ['lx', 'ly', 'lk', 'jE', 'jT', 'zT', 'zE', 's1', 's2']) a[k] = base[k];
    il = sekoitaIlme(il, ilmeOlio(kp.ilme), kk * 0.8);
  }
  // henkäys (fermaatti_040) ja huuto (seuraava isku) -> suu kiinni seinässä (pudotus_004)
  const henk = smooth(V.fer40.alku, V.fer40.alku + 0.45, t) * (1 - smooth(V.tHuuto - 0.1, V.tHuuto + 0.2, t));
  const huuto = smooth(V.tHuuto, V.tHuuto + 0.4, t) * (1 - smooth(V.tP4 - SEINA, V.tP4, t));
  if (henk > 0.001) a = { ...a, s1: a.s1 + 1 * henk, s2: a.s2 - 8 * henk, kaula: a.kaula - 8 * henk, paa: a.paa - 16 * henk, lx: a.lx + 0.16 * henk, ly: a.ly + 0.05 * henk };
  if (huuto > 0.001) { a = sekoitaAsento(a, HUUTO_P, huuto); const hs = V.tuuliV.paikka(t); a.paa += 2 * sin(hs * 1.3) * huuto; il = sekoitaIlme(il, HUUTO_ILME, huuto); }
  a.ilme = il;
  return a;
}

// ---------------- kamera ----------------
function valmisteleKamera(V, S) {
  const lz = (a, b, k) => exp(lerp(Math.log(a), Math.log(b), k));
  const Z = [[V.t0, 1.15], [V.ff[0], 1.5], [V.fer32.alku, 2.5], [V.tK, 3.2], [V.F[0].alku, 3.6], [V.F[1].alku, 3.0], [V.t13, 2.6], [V.tCut1, 2.3], [V.tHuuto - 1.0, 2.3], [V.tP4 - 0.1, 1.9], [V.tLoppu, 1.9]];
  const zf = (t) => { if (t <= Z[0][0]) return Z[0][1]; for (let i = 1; i < Z.length; i++) if (t < Z[i][0]) return lz(Z[i - 1][1], Z[i][1], smooth(Z[i - 1][0], Z[i][0], t)); return Z[Z.length - 1][1]; };
  const trend = (t) => { let s = 0; for (let j = -3; j <= 3; j++) s += V.prog(t + j * 0.35); return V.X0 - s / 7; };
  const WIDE = { x: 960, y: 540, z: 1.04 };
  const wide = (t) => smooth(V.t13 - 1.8, V.t13, t) * (1 - smooth(V.tCut1, V.tCut1 + 2.4, t));
  return (t) => {
    const zz = zf(t), xt = trend(t), yg = lakiY(xt);
    const fx = xt - 0.16 * 1920 / zz;
    let fy = yg - 0.4 * 1080 / zz;
    const lo = sm01((t - V.F[2].alku) / 2.5);                  // täysi asento: kamera alhaalta
    fy = lerp(fy, yg - HAHMO_H * 0.62, lo);
    const rev = smooth(V.tHuuto - 1.0, V.tP4 - 0.1, t);               // huudosta: kamera paljastaa laakson, hän oikealla laella
    fy = lerp(fy, yg - 100 / zz, rev); const fx2 = lerp(fx, xt - 540 / zz, rev);
    const w = wide(t);
    return { x: lerp(fx2, WIDE.x, w), y: lerp(fy, WIDE.y, w), zoom: lz(zz, WIDE.z, w), kehys: 0 };
  };
}
function kamera(t, S, V) { return V.kamera(t); }

// ---------------- lumiliput: ylikaartuva harjan reuna; iskusta repeää kappaleiksi (lohkareet), jotka hajoavat tuuleen ----------------
const LIPPA_ASETUS = [   // [syvyys, ruudun x-osuus iskun hetkellä, koko]; jokainen isku eri paikasta
  [5, 0.84, 1.25], [9, 0.3, 1.2], [5, 0.16, 1.1], [9, 0.72, 1.3], [5, 0.9, 1.2], [9, 0.14, 1.1], [5, 0.5, 1.3], [9, 0.55, 1.2], [5, 0.3, 1.0], [9, 0.88, 1.2],
];
function valmisteleLiput(V, S) {
  return V.iskutLiput.map((te, i) => {
    const [D, fr, k] = LIPPA_ASETUS[i], cam = V.kamera(te), s = 1 - 1 / cam.zoom, d = D - s;
    const x = 960 + ((fr * 1920 - 960) * d + (cam.x - 960)) / D;
    return { D, x, y: HARJA[D](x), k, te };
  });
}
let _prof = null;   // harjan profiili: lippa kiinnittyy oikeaan harjaviivaan
const lippaPolku = (c, X, Y, Lw, H) => {
  const n = 14; c.beginPath();
  for (let i = 0; i <= n; i++) { const q = i / n, xx = X - Lw * 0.5 + Lw * q, yy = _prof(xx) - H * 1.1 * sin(PI * q ** 0.8) ** 0.8; i ? c.lineTo(xx, yy) : c.moveTo(xx, yy); }
  const xr = X + Lw * 0.5; c.lineTo(xr + Lw * 0.1, _prof(xr) + H * 0.05); c.lineTo(xr - Lw * 0.06, _prof(xr) + H * 0.22);
  for (let i = n; i >= 0; i--) { const xx = X - Lw * 0.5 + Lw * i / n; c.lineTo(xx, _prof(xx) + 5); }
  c.closePath();
};
function lippaKuva(c, X, Y, Lw, H, a, valo) {   // varjopuoli sinistä, yläreuna valossa (yläpuupuhaltimet), tumma ääriviiva erottaa taivaasta
  c.globalAlpha = a;
  c.fillStyle = '#6F80A6'; lippaPolku(c, X + 3, Y + 5, Lw, H); c.fill();
  c.fillStyle = '#A9B6CF'; lippaPolku(c, X, Y, Lw, H); c.fill();
  c.save(); lippaPolku(c, X, Y, Lw, H); c.clip();
  c.fillStyle = P.lippa; c.translate(-Lw * 0.02, -H * 0.3); lippaPolku(c, X, Y, Lw, H); c.fill(); c.restore();
  c.strokeStyle = 'rgba(58,72,110,0.6)'; c.lineWidth = 2.4; lippaPolku(c, X, Y, Lw, H); c.stroke();
  if (valo > 0.02) { c.strokeStyle = `rgba(255,240,214,${0.85 * valo})`; c.lineWidth = 2.6; c.beginPath(); for (let i = 0; i <= 14; i++) { const q = i / 14, xx = X - Lw * 0.5 + Lw * q, yy = _prof(xx) - H * 1.1 * sin(PI * q ** 0.8) ** 0.8; i ? c.lineTo(xx, yy) : c.moveTo(xx, yy); } c.stroke(); }
}
function lippa(c, o, t, V, valo) {
  const { x, y, k, te, D, i } = o, u = t - te, n = 5;
  _prof = HARJA[D]; const Lw = (D === 5 ? 250 : 175) * k, H = Lw * 0.17;
  const pre = u < 0 ? sm01((u + 0.35) / 0.35) : 0;                       // jännite: reuna kohoaa hiukan ennen iskua
  const grow = u < 1.4 ? 0 : sm01((u - 1.4) / 6);                          // repeämän jälkeen jää tyvi, uusi lippa kasvaa hitaasti
  if (u < 0) { lippaKuva(c, x, y - 3 * pre, Lw, H * (1 + 0.1 * pre), 1, valo); c.globalAlpha = 1; return; }
  lippaKuva(c, x - Lw * 0.3 + Lw * 0.3 * grow, y, Lw * (0.22 + 0.78 * grow), H * (0.5 + 0.5 * grow), 1, valo);   // tyvi / uusi kasvu
  for (let j = 0; j < n; j++) {
    const tau = u - 0.05 * j, xa = x - Lw * 0.5 + Lw * 1.07 * j / n, xb = x - Lw * 0.5 + Lw * 1.07 * (j + 1) / n, cx = (xa + xb) / 2, cy = y - H * 0.3;
    const h1 = hash(i * 5 + j), h2 = hash(i * 9 + j * 2 + 1);
    let dx = 0, dy = 0, rot = 0, sc = 1, al = 1;
    if (tau > 0) {
      const T = 0.1, q = tau - T * (1 - exp(-tau / T));                      // F = ma: hidas alku, sitten tuuli vie
      dx = (900 + 500 * h1) * q * (0.8 + 0.6 * j / n); dy = -(260 + 200 * h2) * q + 110 * tau * tau; rot = (h1 - 0.35) * 3.4 * q; sc = 1 + 0.5 * tau;
      al = 1 - smooth(0.6, 2.0, tau);
      for (let m = 1; m <= 4; m++) {                                         // hajoava lumipöly kappaleen perässä
        const tm = tau - 0.12 * m; if (tm <= 0) continue;
        const qm = tm - T * (1 - exp(-tm / T));
        c.globalAlpha = 0.5 * al * (1 - m / 5); c.fillStyle = P.lippa;
        c.beginPath(); c.ellipse(cx + (900 + 500 * h1) * qm * (0.8 + 0.6 * j / n) - 8 * m, cy - (260 + 200 * h2) * qm + 110 * tm * tm, (22 + 11 * m) * k, (10 + 5 * m) * k, rot * 0.5, 0, 2 * PI); c.fill();
      }
    }
    if (al < 0.02) continue;
    c.save(); c.translate(cx + dx, cy + dy); c.rotate(rot); c.scale(sc, sc); c.translate(-cx, -cy);
    c.beginPath(); c.moveTo(xa - 4, y - 400); c.lineTo(xb + 5, y - 400); c.lineTo(xb - 3, y + 400); c.lineTo(xa + 4, y + 400); c.closePath(); c.clip();
    lippaKuva(c, x, y, Lw, H, al, valo);
    c.restore();
  }
  for (let m = 0; m < 9; m++) {   // lumiroiske repeämäkohdasta: kirkas pilvi laajenee ja haihtuu tuuleen
    const f = u / 1.3; if (f < 0 || f > 1) break;
    const ang = -0.2 - 0.9 * hash(i * 3 + m), v = 120 + 260 * hash(i * 7 + m), q = u - 0.14 * (1 - exp(-u / 0.14));
    c.globalAlpha = 0.85 * (1 - f) ** 1.5; c.fillStyle = '#FFFFFF';
    c.beginPath(); c.ellipse(x + Lw * (0.05 + 0.08 * m) + v * cos(ang) * q * 2, y - H * 0.5 + v * sin(ang) * q * 1.4, (16 + 40 * f) * k, (9 + 24 * f) * k, -0.3, 0, 2 * PI); c.fill();
  }
  c.globalAlpha = 1;
}

// ---------------- apurit: ruutukoordinaatit, lumisade, harjan savu, laakso ----------------
function ruutuun(c) { const sc = c.canvas.width / 1920; c.setTransform(sc, 0, 0, sc, 0, 0); }
function lumisade(c, V, t, cam, o) {   // kaarevia juovia ruudun koordinaateissa; tuulen asento = F = ma -kanava (juova)
  ruutuun(c);
  const W = 2300, jp = V.juova.paikka(t); c.lineCap = 'round'; c.strokeStyle = '#F8FAFD';
  for (let i = 0; i < o.n; i++) {
    const a = hash(o.s * 31 + i * 1.7), b = hash(o.s * 17 + i * 2.9), g = hash(o.s * 5 + i * 4.3);
    const x = ((((a * W + jp * o.v * (0.7 + 0.6 * b) - cam.x * o.par) % W) + W) % W) - 190;
    const y = ((((b * 1300 + jp * o.fall * (0.6 + 0.8 * g) + 40 * sin(jp * 0.5 + a * 9) - cam.y * o.par * 0.5) % 1180) + 1180) % 1180) - 50;
    const Ln = o.len * (0.6 + 0.8 * g), sw = 0.2 * Ln * sin(jp * 0.7 + i);
    c.globalAlpha = o.alpha * (0.5 + 0.5 * b); c.lineWidth = o.w * (0.7 + 0.6 * g);
    c.beginPath(); c.moveTo(x - Ln, y - 0.16 * Ln + sw); c.quadraticCurveTo(x - Ln * 0.5, y - 0.02 * Ln - sw, x, y); c.stroke();
  }
  c.globalAlpha = 1;
}
function harjaSavu(c, D, V, t, myrsky, cam) {   // hanki savuaa harjoilta myötätuuleen
  const jp = V.juova.paikka(t), sc = D === 5 ? 1 : 0.7;
  const x0 = floor((cam.x - 1400) / 110) * 110;
  for (let x = x0; x < cam.x + 1400; x += 110) {
    const h = hash(x * 0.37 + D);
    if (h < 0.4) continue;
    const y = HARJA[D](x);
    for (let j = 0; j < 7; j++) {
      const f = j / 6, wob = sin(jp * 0.8 + x * 0.05 + j * 0.9);
      c.globalAlpha = myrsky * 0.42 * (1 - f) * (0.6 + 0.4 * h); c.fillStyle = P.lippa;
      c.beginPath(); c.ellipse(x + f * 150 * sc * (0.7 + 0.5 * h) + 6 * wob, y - 5 - 28 * f * sc * h + 8 * wob * f, (14 + 34 * f) * sc, (5 + 14 * f) * sc, -0.2, 0, 2 * PI); c.fill();
    }
  }
  c.globalAlpha = 1;
}
function klippaPolku(c, xe) {   // tunturin laen reuna: rinne putoaa hänen edessään
  const y0 = lakiY(xe);
  c.moveTo(xe + 90, lakiY(xe + 90) - 4);
  c.bezierCurveTo(xe + 30, lakiY(xe + 30) + 1, xe - 24, y0 + 26, xe - 34, y0 + 120);
  c.bezierCurveTo(xe - 42, y0 + 300, xe - 52, y0 + 700, xe - 58, y0 + 3200);
}

// ---------------- piirto ----------------
function piirra(K, t, S, V) {
  const ry = V.rytmi(t);
  const avaus = smooth(V.t13 - 1.2, V.t13, t);                      // myrsky aukeaa t13:ssa ja pysyy auki
  const seina = 1 - smooth(V.tP4 - SEINA, V.tP4, t);
  const myrsky = clamp(0.45 + 0.55 * V.myrsky(t), 0, 1) * (1 - 0.85 * avaus) * seina;
  const huoju = clamp(V.huoju.paikka(t), -1, 1);
  const jp = V.juova.paikka(t) * seina;
  const A = asento(t, V);
  const xb = V.xb(t), sink = sinkH(t, V), yG = lakiY(xb), yb = yG + sink * PH;
  const piilossa = t >= V.tCut0 && t < V.tCut1;
  const cam = V.kamera(t), xe = V.XEND - 150;

  maisema(K, t, P, {
    aurinko: { x: 430, y: 470, r: 40 }, tuuli: 0.8 * myrsky,
    verho: (D) => myrsky * (D > 5 ? 0.3 : D > 3 ? 0.25 : 0.15),
    leike: (c, D) => { if (D === 0.45 && avaus > 0.5) { c.beginPath(); c.rect(0, 0, 1, 1); c.clip(); return; } if (D !== 1) return; c.beginPath(); c.rect(-5000, -5000, 12000, 12000); klippaPolku(c, xe); c.lineTo(-4000, lakiY(xe) + 3200); c.lineTo(-4000, lakiY(xe) - 4); c.closePath(); c.clip('evenodd'); },
  });

  // taivas: pehmeä liukuma (ei kovareunaisia kaistoja); t13:ssa pilven rako: matalan lämmin valo auringosta
  K.taso(40, (c) => {
    const g = c.createLinearGradient(0, -200, 0, 560);
    g.addColorStop(0, sekoitaVari('#6C7C9A', '#4E6592', avaus)); g.addColorStop(0.55, sekoitaVari('#98A5BB', '#8497BC', avaus)); g.addColorStop(1, sekoitaVari('#C2CAD8', '#E3DDD6', avaus));
    c.fillStyle = g; c.fillRect(-3000, -3000, 8000, 6000);
    if (avaus > 0.01) { const r = c.createRadialGradient(430, 470, 10, 430, 470, 620); r.addColorStop(0, `rgba(255,232,186,${0.62 * avaus})`); r.addColorStop(1, 'rgba(255,232,186,0)'); c.fillStyle = r; c.fillRect(-300, -200, 1500, 1000); }
  });

  // hanki savuaa harjoilta
  for (const D of [9, 5]) if (myrsky > 0.03) K.taso(D, (c) => harjaSavu(c, D, V, t, myrsky, cam));
  // kaukainen lumisade (sumuna)
  const tihe = ry.tiheys, vis = clamp(0.25 + 0.75 * myrsky, 0, 1);
  if (myrsky > 0.02) K.taso(4.5, (c) => lumisade(c, V, t, cam, { n: floor(420 * tihe), s: 1, w: 1.1, len: 14, v: 260, fall: 26, par: 0.15, alpha: 0.5 * vis }));
  // laakso ja kaupunki: syvällä alhaalla, sinisessä hämärässä
  K.taso(2.3, (c) => dolina(c, t, V, avaus, clamp(0.78 * (1 - avaus) * (0.7 + 0.3 * V.myrsky(t)), 0, 1)));

  // lumiliput: tasanne_ff_005..010 ja aksentti_A_046..049, kukin yksi lippa eri kohdasta
  V.lipat.forEach((o, i) => { K.taso(o.D, (c) => lippa(c, { ...o, i }, t, V, avaus)); });

  // laen reuna: valon reuna ja sininen varjo
  K.taso(1, (c) => {
    c.globalAlpha = 0.3 + 0.7 * avaus; c.strokeStyle = 'rgba(96,114,156,0.3)'; c.lineWidth = 34; c.lineJoin = 'round'; c.save(); c.translate(17, 0); c.beginPath(); klippaPolku(c, xe); c.stroke(); c.restore();
    c.strokeStyle = `rgba(255,${244 - 14 * avaus},${226 - 40 * avaus},0.95)`; c.lineWidth = 3.4; c.beginPath(); klippaPolku(c, xe); c.stroke(); c.globalAlpha = 1;
    // ura: jäljessä jää syvä kuoppa lumeen (ei pyöreitä jälkiä); sivuilla vallit
    const x1 = V.X0 + 40;
    c.beginPath();
    for (let x = xb; x <= x1; x += 6) { const f = clamp((x - xb) / 520, 0, 1), d = (13 - 5 * f) + 2.6 * sin(x * 2 * PI / L); (x === xb ? c.moveTo : c.lineTo).call(c, x, lakiY(x) + 2 + d * (x < xb + 30 ? (x - xb) / 30 : 1)); }
    for (let x = x1; x >= xb; x -= 6) c.lineTo(x, lakiY(x) + 1);
    c.closePath(); c.fillStyle = 'rgba(92,108,148,0.7)'; c.fill();
    c.strokeStyle = 'rgba(244,247,252,0.9)'; c.lineWidth = 2; c.beginPath(); for (let x = xb; x <= x1; x += 6) (x === xb ? c.moveTo : c.lineTo).call(c, x, lakiY(x) + 0.5 - 2 * sin(x * 2 * PI / L)); c.stroke();
  });

  // Kullervo: leikataan hangen pinnasta (jalat uppoavat), ympärille keko ja pölähdys
  if (!piilossa) K.taso(1, (c, KK) => {
    const w = (d) => clamp((0.4 + 0.6 * (0.45 + 0.55 * V.myrsky(t - d)) * (1 - 0.7 * avaus)) * seina, 0, 1);
    c.save();
    c.beginPath(); c.moveTo(xb - 400, -3000); c.lineTo(xb + 400, -3000);
    for (let x = xb + 400; x >= xb - 400; x -= 20) c.lineTo(x, lakiY(x) + 1);
    c.closePath(); c.clip();
    const kuva = korttiKuvaKehoon({ valittu: 0, kaydyt: [1, 2, 3, 4, 5, 6, 7], kuluma: 0.6, vari: 'talvi' });
    const r = hahmoX(c, KK, { x: xb, y: yb, korkeus: HAHMO_H, suunta: -1, asento: { ...A, korttiKuva: kuva }, tuuli: w(0), tuuliHelma: w(0.55), tuuliTukka: w(0.2), talvi: 0.6,
      alhaalta: 0.38 * V.rise[2](t), varjoAlfa: 0 });
    c.restore();
    // heittovarjo hangen pinnalle (leikkaus poisti rigin varjon)
    c.save(); c.globalCompositeOperation = 'multiply'; c.globalAlpha = 0.34; c.fillStyle = K.valo.varjo;
    c.beginPath(); c.moveTo(xb - 20, yG + 2); c.quadraticCurveTo(xb + 150, yG - 6, xb + 250 * (HAHMO_H / 220), yG + 14); c.quadraticCurveTo(xb + 120, yG + 14, xb + 20, yG + 6); c.closePath(); c.fill(); c.restore();
    kekoJaPolahdykset(c, t, V, xb, yG, sink, A);
    if (r && r.suu) hoyry(c, t, V, r, myrsky, seina);
    if (r && r.suu && t >= V.tHuuto) kaiku(c, t, V, r);
  });

  // lumituisku: pinnan ajolumi, keskialan ja etualan tuiskuava lumi (näkyvyys = orkesterin voima)
  K.taso(0.9, (c) => ajolumi(c, t, V, xb, jp, myrsky, K));
  if (myrsky > 0.02) {
    K.taso(1.6, (c) => lumisade(c, V, t, cam, { n: floor(210 * tihe), s: 2, w: 2.2, len: 34, v: 560, fall: 60, par: 0.5, alpha: 0.7 * vis }));
    K.taso(1, (c) => {
      lumisade(c, V, t, cam, { n: floor(60 * tihe), s: 3, w: 5.2, len: 90, v: 1000, fall: 110, par: 0.95, alpha: 0.78 * vis });
      ruutuun(c);   // kulkeva tuiskupilvi: näkyvyys vaihtelee
      for (let k = 0; k < 3; k++) {
        const px = ((((hash(k * 3.7) * 2300 + jp * (420 + 160 * k) - cam.x * 0.4) % 2300) + 2300) % 2300) - 190, py = 380 + 260 * hash(k * 5.1) + 30 * sin(jp * 0.4 + k);
        const g = c.createRadialGradient(px, py, 20, px, py, 560); g.addColorStop(0, `rgba(228,233,242,${0.34 * myrsky})`); g.addColorStop(1, 'rgba(228,233,242,0)');
        c.fillStyle = g; c.fillRect(px - 600, py - 600, 1200, 1200);
      }
      c.fillStyle = `rgba(214,222,236,${0.03 + 0.1 * myrsky})`; c.fillRect(0, 0, 1920, 1080);
    });
  }

  // kortin lähikuva t13 -> aihe_F_3 + 0.4: kortti hänen käsissään valon edessä
  if (!K._korttiPatch) { const n0 = K.nakyy; K.nakyy = (D) => D === KORTTI_D || n0(D); K._korttiPatch = true; }
  if (piilossa) K.maailma(KORTTI_D, (c) => {
    const el = V.tuuliV.paikka(t), nousuK = smooth(V.tCut0, V.tCut0 + 0.8, t), laskuK = smooth(V.tCut1 - 0.6, V.tCut1, t);
    const W = 760, o = { x: 1450 + 4 * sin(el * 2), y: 470 + (1 - nousuK) * 760 + laskuK * 760 + 3 * sin(el * 1.6 + 1), leveys: W, kulma: 0.05 + 0.006 * sin(el * 1.4),
      valittu: 0, kaydyt: [1, 2, 3, 4, 5, 6, 7], kuluma: 0.6, vari: 'talvi', puristus: 0.6 + 0.4 * smooth(V.tCut0 + 0.2, V.tCut0 + 0.5, t) };
    piirraKortinKadet(c, { ...o, vaihe: 'taka' });
    piirraKorttiEsine(c, o);
    piirraKortinKadet(c, { ...o, vaihe: 'etu' });
  });
}

// ---- laakso ja kaupunki (D = 2.3; maailmakoordinaatit): kaupunki pieninä lämpiminä valopisteinä, katuverkko ----
function dolina(c, t, V, kaup, sumu) {
  const xc = V.XEND - 650, y0 = 716;
  const lg = (a, b, stops) => { const g = c.createLinearGradient(0, a, 0, b); stops.forEach(([o, col]) => g.addColorStop(o, col)); return g; };
  c.fillStyle = lg(690, 1500, [[0, '#B8C3D6'], [0.16, '#93A3C3'], [0.5, '#5F7099'], [1, '#2F3C66']]);
  c.beginPath(); c.moveTo(-3000, 3200); c.lineTo(-3000, y0);
  for (let x = -3000; x <= 5000; x += 50) c.lineTo(x, y0 + 9 * sin(x * 0.004) + 5 * sin(x * 0.013 + 2));
  c.lineTo(5000, 3200); c.closePath(); c.fill();
  for (const [yy, amp, col, ph] of [[800, 24, 'rgba(96,114,152,0.55)', 1], [905, 32, 'rgba(62,78,122,0.62)', 4]]) {   // lähempiä kumpuja: tummempia
    c.fillStyle = col; c.beginPath(); c.moveTo(-3000, 3200); c.lineTo(-3000, yy);
    for (let x = -3000; x <= 5000; x += 50) c.lineTo(x, yy + amp * sin(x * 0.0035 + ph) + 0.4 * amp * sin(x * 0.011 + ph * 2));
    c.lineTo(5000, 3200); c.closePath(); c.fill();
  }
  if (kaup > 0.01) {
    const lampi = '#FFC76E', ikkuna = '#F7B75A';
    c.save();
    // katuverkko: pääkatu ja poikkikadut valopisteinä (perspektiivissä: alempana harvemmin ja isompina)
    const kadut = [[-300, 930, 300, 985, 0], [-240, 1000, 280, 1040, 1], [-120, 905, -60, 1040, 2], [80, 905, 150, 1040, 3], [-260, 960, -150, 905, 4], [200, 925, 330, 960, 5]];
    for (const [ax, ay, bx, by, s] of kadut) {
      const nL = floor(hypot(bx - ax, by - ay) / 13);
      for (let m = 0; m <= nL; m++) {
        const f = m / nL, x = xc + ax + (bx - ax) * f, y = ay + (by - ay) * f + 3 * sin(f * 6 + s), r = 1.1 + 0.9 * (y - 900) / 140 * (0.7 + 0.5 * hash(m + s * 9));
        c.globalAlpha = kaup * 0.26; c.fillStyle = '#FFD8A0'; c.beginPath(); c.ellipse(x, y, r * 3.6, r * 2.4, 0, 0, 2 * PI); c.fill();
        c.globalAlpha = kaup * (0.78 + 0.22 * hash(m * 3 + s)); c.fillStyle = lampi; c.beginPath(); c.ellipse(x, y, r, r * 0.85, 0, 0, 2 * PI); c.fill();
      }
    }
    // talot katujen varsilla: tummia, ikkunoissa lämmin valo
    for (let m = 0; m < 70; m++) {
      const x = xc - 290 + 590 * hash(m * 2.3), y = 912 + 120 * hash(m * 4.1) ** 1.2, w = 9 + 10 * hash(m * 6.7), h = 5 + 6 * hash(m * 8.3);
      c.globalAlpha = kaup * 0.8; c.fillStyle = '#2C3858'; c.fillRect(x, y - h, w, h);
      if (hash(m * 1.9) > 0.35) { c.globalAlpha = kaup * 0.95; c.fillStyle = ikkuna; c.fillRect(x + w * 0.25, y - h * 0.7, 2.4, 2.4); }
    }
    // kortin katu: neljä taloa riviin (talo 3 = koti, vasen ikkuna palaa)
    const TALO = [[0, 38, 24, '#4A5678', false], [0.33, 34, 20, '#56627F', false], [0.62, 38, 26, '#46526F', true], [0.97, 40, 22, '#4D5A7A', false]];
    const katuX = xc - 60, katuY = 1056;
    TALO.forEach(([dx, w, h, vari, koti]) => {
      const x = katuX + dx * 120;
      c.globalAlpha = kaup * 0.92; c.fillStyle = vari; c.fillRect(x, katuY - h, w, h);
      c.fillStyle = '#343F5E'; c.beginPath(); c.moveTo(x - 3, katuY - h + 1); c.lineTo(x + w * 0.5, katuY - h - 10); c.lineTo(x + w + 3, katuY - h + 1); c.closePath(); c.fill();
      c.fillStyle = '#E4EAF3'; c.fillRect(x - 3, katuY - h - 1, w + 6, 2);
      for (const fx of [0.28, 0.72]) {
        const lit = koti ? fx < 0.5 : false;
        c.globalAlpha = kaup * (lit ? 1 : 0.8); c.fillStyle = lit ? '#FFC76E' : '#2B3552'; c.fillRect(x + w * fx - 3.5, katuY - h * 0.72, 7, 9);
        if (lit) { c.globalAlpha = kaup * 0.34; c.fillStyle = lampi; c.beginPath(); c.ellipse(x + w * fx, katuY - h * 0.55, 16, 12, 0, 0, 2 * PI); c.fill(); }
      }
    });
    for (let m = 0; m < 6; m++) { const x = katuX - 10 + m * 36; c.globalAlpha = kaup * 0.9; c.fillStyle = lampi; c.beginPath(); c.arc(x, katuY + 8, 2, 0, 2 * PI); c.fill(); c.globalAlpha = kaup * 0.25; c.beginPath(); c.arc(x, katuY + 8, 7, 0, 2 * PI); c.fill(); }
    c.restore();
  }
  // ilmaperspektiivi: vaalea hämy laakson yläreunassa; myrskyssä laakso häviää sumuun
  c.globalAlpha = 1; c.fillStyle = lg(690, 880, [[0, 'rgba(214,221,233,0.7)'], [1, 'rgba(214,221,233,0)']]); c.fillRect(-3000, 690, 8000, 200);
  if (sumu > 0.01) { c.globalAlpha = sumu; c.fillStyle = '#DCE2EC'; c.fillRect(-3000, 690, 8000, 2600); }
  c.globalAlpha = 1;
}

// ---- keko jalkojen ympärillä ja lumen pölähdys askeleiden iskuissa ----
function kasa(c, x, y, w, h, siemen) {   // matala, epätasainen lumikeko: ei levyä, vaan töyssyjä
  const n = 5, pts = [];
  for (let i = 0; i <= n; i++) { const u = i / n; pts.push([x - w + 2 * w * u, y - h * (0.35 + 0.65 * sin(PI * u) ** 0.8) * (0.7 + 0.5 * hash(siemen + i))]); }
  const polku = (off) => { c.beginPath(); c.moveTo(x - w * 1.05, y + 3); pts.forEach((q, i) => { const p = pts[max(i - 1, 0)]; c.quadraticCurveTo(p[0] + off, p[1] + off * 0.3, (p[0] + q[0]) / 2 + off, (p[1] + q[1]) / 2 + off * 0.3); }); c.lineTo(x + w * 1.05, y + 3); c.closePath(); };
  c.fillStyle = 'rgba(96,108,134,0.28)'; polku(3); c.fill();
  c.fillStyle = P.laki; polku(0); c.fill();
  c.save(); polku(0); c.clip(); c.fillStyle = P.lakiV; c.translate(-3, -3); polku(0); c.fill(); c.restore();
}
function kekoJaPolahdykset(c, t, V, xb, yG, sink, A) {
  const kuf = clamp(sink / 0.4, 0, 1);
  if (kuf > 0.02) { kasa(c, xb - 40, yG + 3, 58 * kuf, 30 * kuf, 3); kasa(c, xb - 8, yG + 4, 40 * kuf, 17 * kuf, 5); kasa(c, xb + 42, yG + 2, 28 * kuf, 9 * kuf, 8); }
  // pölähdykset: kahlauksen nostossa (irtoavat möykyt) ja upotuksessa (jauhe)
  const lista = V.wade.filter((s) => t >= s.tLift - 0.1 && t < s.tPlant + 1.6);
  for (const s of lista) {
    const k = s.k, tUp = s.T[0], tDown = s.tPlant;
    const x = V.X0 - (k + 1.5) * L, y = lakiY(x);
    // upotus: jauhepilvi
    const tu = t - (tDown - 0.15);
    if (tu > 0 && tu < 1.4) {
      for (let j = 0; j < 12; j++) {
        const a = hash(k * 13 + j), b = hash(k * 7 + j * 2.1), f = tu / 1.4;
        const px = x + (a - 0.45) * 60 * (0.4 + f) + 26 * f, py = y - 4 - 26 * b * sqrt(f) + 12 * f * f;
        c.globalAlpha = (1 - f) * 0.8; c.fillStyle = P.lippa; c.beginPath(); c.ellipse(px, py, 3 + 8 * f * (0.5 + b), 2 + 4 * f, -0.3, 0, 2 * PI); c.fill();
      }
    }
    // nosto: möykyt putoavat saappaasta
    const tn = t - tUp;
    if (tn > 0 && tn < 1.1) {
      const xs0 = V.X0 - (k - 0.5) * L;
      for (let j = 0; j < 5; j++) {
        const a = hash(k * 3 + j * 1.9), g = 380;
        const px = xs0 + 10 + (a - 0.3) * 40 * tn, py = lakiY(xs0) - 6 - 40 * (1 - exp(-tn * 3)) * (0.5 + a) + 0.5 * g * tn * tn * 0.5;
        c.globalAlpha = (1 - tn / 1.1) * 0.9; c.fillStyle = P.lippa; c.beginPath(); c.ellipse(px, py, 3.5 + 2 * a, 2.8, 0, 0, 2 * PI); c.fill();
      }
    }
  }
  c.globalAlpha = 1;
}

// ---- pinnan ajolumi (kaarevia, liikkuvia huntuja) ----
function ajolumi(c, t, V, xb, jp, myrsky, K) {
  if (myrsky < 0.03) return;
  for (let i = 0; i < 4; i++) {
    const hh = 14 + 20 * hash(i * 3.1), sp = 420 + 260 * hash(i * 1.7);
    c.fillStyle = P.lippa; c.globalAlpha = myrsky * (0.16 + 0.12 * hash(i * 5)) ;
    c.beginPath();
    const x0 = xb - 700, x1 = xb + 700;
    for (let x = x0; x <= x1; x += 28) {
      const y = lakiY(x) - 4 - hh * (0.35 + 0.65 * (0.5 + 0.5 * sin(x * 0.011 + i * 2 - jp * sp * 0.012 * 3)));
      x === x0 ? c.moveTo(x, y) : c.lineTo(x, y);
    }
    for (let x = x1; x >= x0; x -= 28) c.lineTo(x, lakiY(x) + 2 + 10 * hash(i + 1) * (i + 1));
    c.closePath(); c.fill();
  }
  c.globalAlpha = 1;
}

// ---- hengitys ----
function hoyry(c, t, V, r, myrsky, seina) {
  const hk = V.henki(t);
  for (let j = 0; j < 3; j++) {
    const f = ((t * 0.7 + j / 3) % 1), d = f * HAHMO_H * 0.12 * (0.5 + myrsky);
    c.globalAlpha = (1 - f) * 0.45 * (0.4 + hk) * seina; c.fillStyle = '#F3F5F8';
    c.beginPath(); c.ellipse(r.suu[0] + d * 1.6, r.suu[1] - d * 0.2 - 3 * f * f * 10, HAHMO_H * (0.012 + 0.03 * f), HAHMO_H * (0.008 + 0.018 * f), 0, 0, 2 * PI); c.fill();
  }
  c.globalAlpha = 1;
}
// ---- kaiku: renkaat suusta, yksi per isku huudon jälkeen ----
function kaiku(c, t, V, r) {
  V.kaiut.forEach((te) => {
    const u = (t - te) / 1.6;
    if (u < 0 || u > 1) return;
    const rad = 6 + 34 * (t - te);
    c.save(); c.translate(r.suu[0] - 4, r.suu[1]); c.globalAlpha = 0.85 * (1 - u) * smooth(0, 0.08, u);
    c.strokeStyle = '#F8FAFC'; c.lineCap = 'round'; c.lineWidth = max(0.4, 1.8 * (1 - u));
    c.beginPath(); c.arc(0, 0, rad, PI - 0.62, PI + 0.55); c.stroke(); c.restore();
  });
}

const kortti = teeKortti({
  id: 'k17', otsikko: 'Tunturi · pakkanen', paletti: P,
  valo: { kohti: [-0.9, -0.35], vari: '#F1F3F6', varjo: '#2A3040', heitto: [0.55, 0.1], reuna: 0.5, savy: 0.22 },
  horisontti: 640, vesiraja: 760,
  valmistele, kamera, piirra,
});
export const { id, frag, uniformit, laatu } = kortti;
export const alusta = async (S) => {   // rytmin_vaihdot ladataan ennen kuin kohtaus valmistellaan
  const vast = await fetch(`/annotations/soitinryhmat_${S.meta.paketti}.json`);
  if (!vast.ok) throw new Error('k17: soitinryhmat-tiedostoa ei löytynyt');
  RYTMI = await vast.json();
  return kortti.alusta(S);
};
