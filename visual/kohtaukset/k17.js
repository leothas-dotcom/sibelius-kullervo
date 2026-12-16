// k17 "Tunturi · pakkasmyrsky" – versio 7 (käsikirjoitus v3, K17; v7 = Nikon katselupalaute 7.12.: ei korttia katsojalle (§3.2a), kolme lähikuvaa ja ilmeen kaari, kinokset maailmassa, jalat rinteeseen, ei saumaa lumessa). Kirjasto: visual/kortti.js + kohtaukset/tunturi.js.
// HALUAA yli viimeisen tunturin · TEKEE kahlaa uppoavassa hangessa (askel = neljä iskua: nosto, keinu, upotus, painonsiirto), kaatuu
// polvilleen (subito_f_022), raahaa itseään käsillä, nousee kolmesti (aihe_F_1..3) · ESTE myrsky, joka repii lumiliput ja kaataa ·
// TUNNE sitkeys -> voitto. t13: myrsky aukeaa, laaksossa näkyvät kaupungin valot (sama katu kuin kortin iso kuva; korttia ei näytetä).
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
//     yläpuupuhaltimet = lumilippojen reunat valossa korkealla | tasanne_ff_005..010, aksentti_A_046..049 (kukin yhden lipan) | repeäminen 0.04 s per lohkare, lento 1.8 s; lohkareet: rosoiset pyöristetyt, tuuli + painovoima (520 px/s2)
//     harjanne (läpinäkymätön rinne laen takaa oikealle ylös, lippojen kanta) = maasto, ei reagoi kanavaan; sen muoto on kiinteä (profiili huudon kuvasta), lipat istuvat sen reunalla
//     talviaurinko (kalpea kermankeltainen ydin + hehku) ja hangen lämmin valon puoli | t13 (avaus, S.ennakoi 1.2 s)  | 1.2 s; varjot pysyvät sinisinä, suunta K.valo.heitto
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
//   myrsky aukeaa, kaupungin valot (iso kuva)       | t13 (S.ennakoi 1.2 s ennen, pysyy auki pudotus_004:ään)       | 1.2 s
//   lähikuva 1 (pää ja hartiat): ponnistus -> uupumus | tasanne_ff_007 (+0.6..+2.2) .. fermaatti_032.loppu + 0.2 (ulos subito_f_021 mennessä) | kamera seuraa pään paikkaa (asento), zoom 5.4
//   lähikuva 2: uupumus -> uhma, nousu 1..2         | aihe_F_1.alku - 1.0 .. aihe_F_2.alku + 2.6 (ulos ennen t13 - 1.8)  | zoom 5.6
//   lähikuva 3: ihmetys -> katse ylös -> sisäänhengitys | t13 + 1.5 .. fermaatti_040.alku + 0.3 -> pudotus: huudon kuva (ennallaan) | zoom 6.0
//   ilme: ponnistus -> uupumus -> suru (polvilla) -> uupumus -> uhma -> ihmetys -> päättäväinen -> henkäys -> huuto | ff_007 .. fer32.loppu; tK; tCrawl1; aihe_F_1; t13; aihe_F_3; fermaatti_040; tHuuto | 0.6–0.9 s smoothstep
//   jäljet: käsi uppoaa hankeen (maailmassa paikallaan)  | S.ev.iskut (vedon toinen isku), crawl-vedot                  | jauhepöllähdys 1.3 s
//   jalka osuu rinteeseen (nilkka = lakiY jalan kohdalla) | rinteen muoto, asento joka hetki                          | ei aikavakiota (geometria)
//   nousu 3: täyteen asentoon                       | aihe_F_3                                                     | 40 % esiintymästä
//   huuto: henkäys, suu aukeaa, kaiku                | fermaatti_040 (henkäys) -> seuraava isku (huuto), kaiut iskuilla | 0.4 s; kaiku 1.6 s
//   tuuli loppuu kuin seinään                       | pudotus_004                                                  | 0.25 s
// Diskreettien tekojen väli: pisin hiljainen kohta n. 3 s (fermaatti_034: nojaa tuulta vasten, pää ja kädet liikkuvat jatkuvasti).
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT, sekoitaAsento, piirraKeho, TOIMINNOT } from '../keho.js';
import { ILMEET } from '../hahmo.js';
import { maisema, hahmoX, lakiY, LAKI, PAL_TALVI, sekoitaVari, kaksi, ruutuLeike } from './tunturi.js';

// paletti: sinisempi varjo, kontrastia; ei punaista
const P = { ...PAL_TALVI, tunturi: '#4F6288', tunturiV: '#7F91B3', tunturiLumi: ['#8FA0BE', '#BDC9DB'], kauko: '#7283A6', kaukoV: '#B2BDD0', kaukoLumi: ['#ABB7CC', '#D3DAE6'],
  laki: '#BAC6D9', lakiV: '#EEF2F8', kuusi: '#232B3E', kuusiV: '#C9D2E0', verho: '#9EABC3', lakiLaikku: 'rgba(0,0,0,0)', rinneLaikku: 'rgba(0,0,0,0)' };

const { sin, cos, exp, abs, min, max, PI, hypot, floor, sqrt, atan2 } = Math;
const HAHMO_H = 220, PH = HAHMO_H / 7.5;
const L = 26, C = 22;                       // askelen pituus (kuljettu matka) ja vedon pituus polvillaan, px
const SINK = { x0: 1.65, x1: 1.4, polvi: 0.95 };    // hangen syvyys (pään mittoina) kahlatessa / polvillaan
const NILKKA = 0.28;
const NOUSU = [0.6, 0.55, 0.4];
const POLLAHDYS = 2.2, SEINA = 0.25;
const HUUTO_ILME = { ...ILMEET.paatos, huuto: 0.85, suuAukko: 0.95, leukaAlas: 0.75, suuLeveys: 0.35, suuKaari: 0.35, kulmaKurtistus: 0.1, kulmaSisa: 0.1, luomiAukko: 0.7, katseY: -0.2, poskiJannitys: 0, alaluomiJannitys: 0, leuanTyonto: 0, nyokkays: 0 };
const TUULI_ILME = { ...ILMEET.uhma, luomiAukko: 0.26, katseY: 0.15, alaluomiJannitys: 0.8 };
// huuto laella: uhma. Jalat leveästi, polvet koukussa, rintakehä auki ja eteen, pää taakse, nyrkit viistosti alas-taakse
const HUUTO_P = { ...ASENNOT.leveasti, lx: -0.1, ly: 3.4, s1: -3, s2: -12, kaula: -2, paa: -30, olat: 0.8, olkaEteen: -0.1, vE: [-42, 30, 8], vT: [135, 55, 0], kE: 1, kT: 1, jE: [1.55, 0.28, 8], jT: [-1.55, 0.28, -8] };
const SURU_ILME = { ...ILMEET.suru, luomiAukko: 0.22 };
const UUPUMUS_ILME = { ...ILMEET.uupumus, luomiAukko: 0.12 };
const IHMETYS_ILME = { ...ILMEET.ihmetys, suuAukko: 0.12, luomiAukko: 0.85 };
const HENKI_ILME = { ...ILMEET.paatos, luomiAukko: 0.88, katseY: -0.4, suuAukko: 0.3 };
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
  { const last = { T: [isk[iF - 2], isk[iF - 1], fer32.alku, fer32.loppu, fer32.loppu + 0.7, tG1], Pv: [0, 0.25, 0.5, 0.58, 0.78, 1] };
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
  const tWide1 = F[2].alku + 0.4;                                     // laaja kuva (kaupungin valot) päättyy: aihe_F_3 + 0.4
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
    gb, gc, rytmi, rise, tWide1, tHuuto, kaiut, A, myrsky, juova, huoju, tuuliV, henki, isk };
  V.kamera = valmisteleKamera(V, S);
  valmisteleHarja(V);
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
  const sink = sinkH(t, V), lift = 0.55 * ry.nosto;
  const sb = k * L + L * V.gb(u), X0 = V.X0, G = (p) => lakiY(X0 - p);
  const hs = u < 0.5 ? lerp(-sink, lift, sm01(u / 0.25)) : lerp(lift, -sink, sm01((u - 0.5) / 0.25));
  const fs = (k - 0.5) * L + 2 * L * sm01((u - 0.1) / 0.45), fp = (k + 0.5) * L;
  const rel = (p) => (p - sb) / PH, dg = () => 0;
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
  // aihe_F_3 (täysi asento): kädet nyrkkiin, kyynärpäät koukussa rinnan korkeudelle (rigin nyrkit), ei suorina roikkuen; korkeus keinuu tuulikanavan (tuuliV) tahdissa
  { const wn = sm01((t - (V.F[2].alku - 1.0)) / 1.2);
    if (wn > 0.001) { const sw = V.tuuliV.paikka(t); a = TOIMINNOT.nyrkit(wn, { pohja: a, korkeus: clamp(0.5 + 0.12 * sin(sw * 0.8 + 0.5), 0, 1) }); } }
  // ilme
  let il = ilmeOlio(a.ilme);
  // ilmeen kaari: ponnistus (kahlaus) -> uupumus (fermaatti_032 .. kaato) -> suru (polvillaan) -> uupumus (polvilla ennen nousua) -> uhma (aihe_F_1..2, nousu 1..2)
  //   -> ihmetys (t13: kaupungin valot) -> päättäväinen katse ylös (aihe_F_3) -> henkäys (fermaatti_040) -> huuto. Kaikki pehmeitä liukuja, ei hyppyjä.
  il = sekoitaIlme(il, UUPUMUS_ILME, 0.9 * smooth(V.ff[2] + 1.5, V.fer32.loppu + 0.2, t) * (1 - smooth(V.tK, V.tK + 0.9, t)));
  il = sekoitaIlme(il, UUPUMUS_ILME, 0.75 * smooth(V.tCrawl1 - 0.5, V.tCrawl1 + 0.5, t) * (1 - smooth(V.F[0].alku, V.F[0].alku + 0.8, t)));
  il = sekoitaIlme(il, ILMEET.uhma, 0.9 * sm01(r1 / 0.6));
  il = sekoitaIlme(il, IHMETYS_ILME, 0.6 * smooth(V.t13 - 0.3, V.t13 + 0.7, t) * (1 - smooth(V.F[2].alku, V.F[2].alku + 0.9, t)));
  il = sekoitaIlme(il, { ...ILMEET.uhma, katseY: -0.35, luomiAukko: 0.48 }, 0.8 * sm01(r3 / 0.6));
  // henkäys (fermaatti_040) ja huuto (seuraava isku) -> suu kiinni seinässä (pudotus_004)
  const henk = smooth(V.fer40.alku, V.fer40.alku + 0.45, t) * (1 - smooth(V.tHuuto - 0.1, V.tHuuto + 0.2, t));
  const huuto = smooth(V.tHuuto, V.tHuuto + 0.4, t) * (1 - smooth(V.tP4 - SEINA, V.tP4, t));
  if (henk > 0.001) a = { ...a, s1: a.s1 - 4 * henk, s2: a.s2 - 12 * henk, kaula: a.kaula - 8 * henk, paa: a.paa - 18 * henk, lx: a.lx + 0.2 * henk, ly: a.ly + 0.08 * henk, olat: a.olat + 0.7 * henk, vE: a.vE.map((v, i) => v + [-14, 6, 0][i] * henk), vT: a.vT.map((v, i) => v + [-14, 6, 0][i] * henk) };   // syvä sisäänhengitys: hartiat nousevat, nojaa taakse
  if (henk > 0.001) il = sekoitaIlme(il, HENKI_ILME, 0.7 * henk);
  if (huuto > 0.001) { a = sekoitaAsento(a, HUUTO_P, huuto); const hs = V.tuuliV.paikka(t); a.paa += 2 * sin(hs * 1.3) * huuto; il = sekoitaIlme(il, HUUTO_ILME, huuto); }
  // huudon jälkeen (pudotus_004): hartiat laskevat ja hän hengittää (korkea-kanava = höyry ja rinnan nousu)
  { const jalk = smooth(V.tP4 - SEINA, V.tP4 + 0.8, t), hk = V.henki(t);
    if (jalk > 0.001 && t >= V.tHuuto) a = { ...a, olat: a.olat - 0.55 * jalk + 0.3 * hk * jalk, s1: a.s1 + 7 * jalk - 3 * hk * jalk, s2: a.s2 + 6 * jalk, paa: a.paa + 10 * jalk, ly: a.ly + 0.07 * hk * jalk }; }
  // kortti ulos povitaskusta (fermaatti_041, huuto laskee): rigin TOIMINNOT.korttiTaskuun vaihe 1 -> 0, 1,2 s; kortti on kädessä leikkaukseen (K18:n alku) asti
  { const otto = smooth(V.fer41.alku, V.fer41.alku + 1.2, t);
    if (otto > 0.001) { const kt = TOIMINNOT.korttiTaskuun(a, 1 - otto); for (const k of ['ikE', 'kE', 'kortti', 'korttiKulma', 'korttiKierto', 'zE']) a[k] = kt[k]; } }
  a.ilme = il;
  // jalat osuvat rinteen pintaan: nilkan korkeus = rinteen korkeus jalan kohdalla suhteessa vartalon kohtaan (kaikki asennot)
  { const xx = V.xb(t), g = lakiY(xx); for (const k of ['jE', 'jT']) { const j = a[k]; a[k] = [j[0], j[1] + (g - lakiY(xx - j[0] * PH)) / PH, ...j.slice(2)]; } }
  // kädet rigin kadetPolvilla-toiminnolla (kämmenet reisillä, työntävät): (1) kahlatessa lumessa kädet reisillä, kaato (subito_f_022) vie ne pois;
  // (2) polvilla ennen nousua ja nousussa 1 (tCrawl1 .. aihe_F_2.alku) kädet polvilla/reisillä tukena, ei ojossa ilmassa
  { const wW = (1 - sm01((t - V.tK) / 1.0)) * sm01((t - V.t0) / 0.8);
    const wK = sm01((t - V.tCrawl1) / 0.9) * (1 - smooth(V.F[1].alku - 1.2, V.F[1].alku, t));
    const wh = max(wW, wK);
    if (wh > 0.001) a = TOIMINNOT.kadetPolvilla(wh, { pohja: a }); }
  return a;
}

// ---------------- kamera ----------------
function valmisteleKamera(V, S) {
  const lz = (a, b, k) => exp(lerp(Math.log(a), Math.log(b), k));
  const Z = [[V.t0, 1.15], [V.ff[0], 1.5], [V.fer32.alku, 2.5], [V.tK, 3.2], [V.F[0].alku, 3.6], [V.F[1].alku, 3.0], [V.t13, 2.6], [V.tWide1, 2.3], [V.tHuuto - 1.0, 2.3], [V.tP4 - 0.1, 1.9], [V.tLoppu, 1.9]];
  const zf = (t) => { if (t <= Z[0][0]) return Z[0][1]; for (let i = 1; i < Z.length; i++) if (t < Z[i][0]) return lz(Z[i - 1][1], Z[i][1], smooth(Z[i - 1][0], Z[i][0], t)); return Z[Z.length - 1][1]; };
  const trend = (t) => { let s = 0; for (let j = -3; j <= 3; j++) s += V.prog(t + j * 0.35); return V.X0 - s / 7; };
  const WIDE = { x: 960, y: 540, z: 1.04 };
  const wide = (t) => smooth(V.t13 - 1.8, V.t13, t) * (1 - smooth(V.t13 + 0.9, V.tWide1, t));
  // lähikuvat (puolilähikuva päästä ja hartioista, kamera seuraa pään paikkaa): [sisään alku, sisään loppu, ulos alku, ulos loppu, zoom]
  //  1 tasanne_ff_007 .. fermaatti_032: ponnistus -> uupumus (lippojen revetessä 581.3 / 584.3 / 585.1 kamera on jo ulkona, jotta ne näkyvät) · 2 aihe_F_1..2: uupumus -> uhma, nousu · 3 aihe_F_3 + fermaatti_040: ihmetys -> katse ylös -> sisäänhengitys
  const CU = [[V.ff[2] + 0.6, V.ff[2] + 2.2, V.fer32.loppu + 0.2, V.tG1 - 0.1, 5.4], [V.F[0].alku - 1.0, V.F[0].alku + 0.4, V.F[1].alku + 1.0, V.F[1].alku + 2.6, 5.6],
    [V.t13 + 1.5, V.tWide1 + 0.3, V.fer40.alku + 0.3, V.tHuuto - 0.1, 6.0]];
  const cuf = (t) => { let k = 0, z = 6; for (const w of CU) { const e = smooth(w[0], w[1], t) * (1 - smooth(w[2], w[3], t)); if (e > k) { k = e; z = w[4]; } } return [k, z]; };
  return (t) => {
    let zz = zf(t);
    const xt = trend(t), yg = lakiY(xt);
    const fx = xt - 0.16 * 1920 / zz;
    let fy = yg - 0.4 * 1080 / zz;
    const lo = sm01((t - V.F[2].alku) / 2.5);                  // täysi asento: kamera alhaalta
    fy = lerp(fy, yg - HAHMO_H * 0.62, lo);
    let fxc = fx;
    const [cu, zc] = cuf(t);
    if (cu > 0.0005) { const [hx, hy] = paaPaikka(t, V); zz = lz(zz, zc, cu); fxc = lerp(fx, hx - 0.1 * 1920 / zz, cu); fy = lerp(fy, hy + 1.2 * PH, cu); }
    const rev = smooth(V.tHuuto - 1.0, V.tP4 - 0.1, t);               // huudosta: kamera paljastaa laakson, hän oikealla laella
    fy = lerp(fy, yg - 100 / zz, rev); const fx2 = lerp(fxc, xt - 540 / zz, rev);
    const w = wide(t);
    return { x: lerp(fx2, WIDE.x, w), y: lerp(fy, WIDE.y, w), zoom: lz(zz, WIDE.z, w), kehys: 0 };
  };
}
// pään keskipiste maailmassa asennosta (selkä, kaula ja pää nivelkulmista), pehmennetty viidellä näytteellä: lähikuvan kamera seuraa päätä
function paaPaikka(t, V) {
  let sx = 0, sy = 0; const dv = (d) => [sin(d * PI / 180), cos(d * PI / 180)];
  for (let j = -2; j <= 2; j++) {
    const tt = t + j * 0.2, a = asento(tt, V), u1 = dv(a.s1), u2 = dv(a.s2), un = dv(a.kaula), hu = dv(a.paa);
    const px = a.lx + u1[0] * 0.85 + u2[0] * 1.17 + un[0] * 0.27 + hu[0] * 0.5, py = a.ly + u1[1] * 0.85 + u2[1] * 1.17 + un[1] * 0.27 + hu[1] * 0.5;
    const xb = V.xb(tt), yb = lakiY(xb) + sinkH(tt, V) * PH;
    sx += xb - px * PH; sy += yb - py * PH;
  }
  return [sx / 5, sy / 5];
}
function kamera(t, S, V) { return V.kamera(t); }

// ---------------- lumilippa: sen rinteen harjan jatke, jota hän nousee. Tuulta kohti ylikaartuva terävä reuna, alapuoli sinisessä varjossa.
// Iskusta repeää kappaleiksi (lohkareet), jotka hajoavat tuuleen; jäljelle jää tumma repeämäpinta. ----------------
const RIDGE_D = 1.5;
// harjanne = maastoa: läpinäkymätön rinne nousee laen takaa oikealle ylös; profiili määrätään huudon kuvan (kamera t = pudotus_004) ruutupisteistä,
// kauempana oikealla vanha harjan käyrä (lippojen paikka). PROF asetetaan valmistele():ssa ennen lippojen sijoitusta.
const ridgeOld = (x) => 545 - 80 * (0.5 + 0.5 * sin(x * 0.0017 + 0.6)) ** 1.4 + 26 * sin(x * 0.0053 + 1.7) + 12 * sin(x * 0.013);
let PROF = null;
const ridgeY = (x) => (PROF ? PROF(x) : ridgeOld(x));
function valmisteleHarja(V) {
  const cam = V.kamera(V.tP4 - 0.1), s = 1 - 1 / cam.zoom, d = RIDGE_D - s;
  const lx = (sx) => 960 + ((sx - 960) * d + (cam.x - 960)) / RIDGE_D, ly = (sy) => 540 + ((sy - 540) * d + (cam.y - 540)) / RIDGE_D;
  const SP = [[1000, 820], [1250, 740], [1480, 690], [1620, 615], [1720, 520], [1820, 400], [1920, 300]];
  const pts = SP.map(([sx, sy]) => [lx(sx), ly(sy)]);
  const pc = pchip(pts), xa = pts[0][0], xb = pts[pts.length - 1][0];
  PROF = (x) => (x <= xa ? pts[0][1] + (xa - x) * 0.55 : x >= xb ? lerp(pts[pts.length - 1][1], ridgeOld(x), sm01((x - xb) / 500)) : pc(x));
  V.harjaX0 = xa;
}
const LIPPA_ASETUS = [   // [ruudun x-osuus iskun hetkellä, koko]; jokainen isku eri paikasta, hänen yläpuolellaan oikealla / edessä
  [0.9, 1.25], [0.6, 1.15], [0.78, 1.1], [0.93, 1.3], [0.62, 1.2], [0.8, 1.15], [0.94, 1.3], [0.6, 1.2], [0.78, 1.05], [0.9, 1.2],
];
function valmisteleLiput(V, S) {
  return V.iskutLiput.map((te, i) => {
    const [fr, k] = LIPPA_ASETUS[i], cam = V.kamera(te), s = 1 - 1 / cam.zoom, d = RIDGE_D - s;
    const x = 960 + ((fr * 1920 - 960) * d + (cam.x - 960)) / RIDGE_D;
    return { x, y: ridgeY(x), k, te };
  });
}
function lippaPisteet(X, Lw, H) {   // oikea kiinnityskohta ja kärki (kärki nousee harjan yläpuolelle: reuna on harjan yli ulkona)
  const rX = X + Lw * 0.5, tx = rX - Lw * 1.0;
  return { rX, tx, ty: ridgeY(tx) - H * 0.3 };
}
const lippaPolku = (c, X, Lw, H) => {   // aalto: harjalta nouseva selkä, terävä kärki tuulta kohti (vasemmalle), alapinta kaartuu sisään
  const { rX, tx, ty } = lippaPisteet(X, Lw, H), n = 18; c.beginPath();
  for (let i = 0; i <= n; i++) {
    const q = i / n, xx = rX - Lw * q, hump = (q < 0.22 ? sin(PI / 2 * q / 0.22) : 1) * (1 - q) ** 0.85;
    const yy = ridgeY(xx) - H * 1.05 * hump - 0.3 * H * q ** 3;
    i ? c.lineTo(xx, yy) : c.moveTo(xx, yy);
  }
  c.quadraticCurveTo(tx + Lw * 0.22, ty + H * 0.7, rX - Lw * 0.5, ridgeY(rX - Lw * 0.5) + 2);
  c.lineTo(rX, ridgeY(rX) + 8); c.closePath();
};
function lippaKuva(c, X, Lw, H, a, valo) {   // valon puoli (ylä)valossa, alapuoli ja kärjen alla sininen varjo; ei ääriviivaa
  c.globalAlpha = a;
  c.fillStyle = '#5F72A2'; lippaPolku(c, X, Lw, H); c.fill();
  c.save(); lippaPolku(c, X, Lw, H); c.clip();
  c.fillStyle = sekoitaVari('#EEF2F8', '#FFF1DA', valo); c.translate(-Lw * 0.035, -H * 0.36); lippaPolku(c, X, Lw, H); c.fill();
  c.restore();
  c.globalAlpha = 1;
}
function repeama(c, X, Lw, H, grow) {   // tumma repeämäpinta (varjopuoli taustana), kutistuu uuden lipan kasvaessa
  const x0 = X - Lw * 0.5, x1 = X + Lw * 0.52;
  c.fillStyle = sekoitaVari('#44558A', '#6A7DAC', 0.5 * grow); c.globalAlpha = 1; c.beginPath();
  for (let x = x0; x <= x1; x += 12) { const q = (x - x0) / (x1 - x0); const yy = ridgeY(x) - H * 0.62 * sin(PI * q) ** 0.8 * (1 - 0.85 * grow); x === x0 ? c.moveTo(x, yy) : c.lineTo(x, yy); }
  c.lineTo(x1, ridgeY(x1) + 8); c.lineTo(x0, ridgeY(x0) + 8); c.closePath(); c.fill(); c.globalAlpha = 1;
}
function pilvi(c, x, y, rx, ry, rot, al, vari = '255,255,255') {   // pehmeä lumipilvi: säteittäinen liukuma, ei kovaa reunaa
  c.save(); c.translate(x, y); c.rotate(rot); c.scale(rx, ry);
  const g = c.createRadialGradient(0, 0, 0, 0, 0, 1); g.addColorStop(0, `rgba(${vari},${al})`); g.addColorStop(0.55, `rgba(${vari},${al * 0.5})`); g.addColorStop(1, `rgba(${vari},0)`);
  c.fillStyle = g; c.beginPath(); c.arc(0, 0, 1, 0, 2 * PI); c.fill(); c.restore();
}
function lumikokkare(c, K, cx, cy, rx, ry, rot, seed, valo, al) {   // rosoinen mutta pyöristetty lumenlohkare: valon puoli vaalea, muu sininen
  const n = 8, pts = [];
  for (let i = 0; i < n; i++) {
    const an = (i / n) * 2 * PI, px = cos(an) * rx * (0.6 + 0.6 * hash(seed + i * 1.7)), py = sin(an) * ry * (0.6 + 0.6 * hash(seed + i * 2.3 + 5));
    pts.push([cx + px * cos(rot) - py * sin(rot), cy + px * sin(rot) + py * cos(rot)]);
  }
  const polku = (cc) => { const m = (p, q) => [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]; let q0 = m(pts[n - 1], pts[0]); cc.moveTo(q0[0], q0[1]);
    for (let i = 0; i < n; i++) { const p = pts[i], q = m(pts[i], pts[(i + 1) % n]); cc.quadraticCurveTo(p[0], p[1], q[0], q[1]); } cc.closePath(); };
  c.globalAlpha = al; kaksiPolku(c, K, polku, '#6A7EAC', sekoitaVari('#D4DDEC', '#F6E6CE', valo), rx * 0.7); c.globalAlpha = 1;
}
function lippa(c, o, t, V, valo, K) {
  const { x, y, k, te, i } = o, u = t - te, n = 7;
  const Lw = 270 * k, H = Lw * 0.3;
  const pre = u < 0 ? sm01((u + 0.35) / 0.35) : 0;                       // jännite: reuna kohoaa hiukan ennen iskua
  const grow = u < 1.4 ? 0 : sm01((u - 1.4) / 6);                          // repeämän jälkeen uusi lippa kasvaa hitaasti
  if (u < 0) { lippaKuva(c, x, Lw, H * (1 + 0.1 * pre), 1, valo); c.globalAlpha = 1; return; }
  const rX = x + Lw * 0.5;
  repeama(c, x, Lw, H, grow);
  { const Lg = Lw * (0.2 + 0.8 * grow), Hg = H * (0.35 + 0.65 * grow); lippaKuva(c, rX - Lg * 0.5, Lg, Hg, 1, valo); }   // tyvi / uusi kasvu
  if (u < 0.12) lippaKuva(c, x, Lw, H, 1 - u / 0.12, valo);              // alkuhetken liittymä: lippa murtuu lohkareiksi
  for (let j = 0; j < n; j++) {
    const tau = u - 0.04 * j, q0 = (j + 0.5) / n, cx = rX - Lw * 1.0 + Lw * 1.04 * q0, hump = (q0 < 0.22 ? sin(PI / 2 * q0 / 0.22) : 1) * (1 - q0) ** 0.85;
    const cy = ridgeY(cx) - H * (0.3 + 0.55 * hump);
    const h1 = hash(i * 5 + j), h2 = hash(i * 9 + j * 2 + 1);
    const rx = Lw / n * (0.5 + 0.4 * h1), ry = H * (0.2 + 0.26 * h2);
    let dx = 0, dy = 0, rot = 0, sc = 1, al = 1;
    if (tau > 0) {
      const T = 0.1, q = tau - T * (1 - exp(-tau / T));                      // F = ma: hidas alku, sitten tuuli vie, painovoima vetää alas
      dx = (700 + 400 * h1) * q * (0.8 + 0.6 * j / n); dy = -(120 + 160 * h2) * q + 520 * tau * tau; rot = (h1 - 0.2) * 2.6 * q; sc = 1 + 0.2 * tau;
      al = 1 - smooth(0.9, 2.4, tau);
      for (let m = 1; m <= 4; m++) {                                         // hajoava lumipöly kappaleen perässä
        const tm = tau - 0.12 * m; if (tm <= 0) continue;
        const qm = tm - T * (1 - exp(-tm / T));
        c.globalAlpha = 1; pilvi(c, cx + (700 + 400 * h1) * qm * (0.8 + 0.6 * j / n) - 8 * m, cy - (120 + 160 * h2) * qm + 520 * tm * tm, (36 + 14 * m) * k, (20 + 8 * m) * k, rot * 0.5, 0.6 * al * (1 - m / 5), '244,247,252');
      }
    }
    if (al < 0.02) continue;
    lumikokkare(c, K, cx + dx, cy + dy, rx * sc, ry * sc, rot, i * 31 + j * 7, valo, al);
  }
  for (let m = 0; m < 9; m++) {   // lumiroiske repeämäkohdasta: kirkas pilvi laajenee ja haihtuu tuuleen
    const f = u / 1.3; if (f < 0 || f > 1) break;
    const ang = -0.2 - 0.9 * hash(i * 3 + m), v = 120 + 260 * hash(i * 7 + m), q = u - 0.14 * (1 - exp(-u / 0.14));
    c.globalAlpha = 1; pilvi(c, rX - Lw * (0.95 - 0.1 * m) + v * Math.abs(cos(ang)) * q * 2, ridgeY(rX - Lw * 0.5) - H * 0.5 + v * sin(ang) * q * 1.4, (30 + 70 * f) * k, (18 + 40 * f) * k, -0.3, 0.95 * (1 - f) ** 1.5);
  }
  c.globalAlpha = 1;
}
function kaksiPolku(c, K, polku, vari, valoVari, leveys) {
  const L = K.valo.kohti;
  c.save(); c.beginPath(); polku(c); c.fillStyle = valoVari; c.fill();
  c.clip(); c.translate(-L[0] * leveys, -L[1] * leveys); c.beginPath(); polku(c); c.fillStyle = vari; c.fill(); c.restore();
}
const hexA = (h, a) => { const p = parseInt(h.slice(1), 16); return `rgba(${(p >> 16) & 255},${(p >> 8) & 255},${p & 255},${a})`; };
function harjaRunko(c, K, V, cam, myrsky, avaus) {   // harjanne: läpinäkymätön rinne nousee laen takaa oikealle; valon puoli (vasen ja ylä) vaalea, muu sininen
  const x0 = V.harjaX0 - 3000, x1 = cam.x + 2600;
  const polku = (cc) => { cc.moveTo(x0, 3600); for (let x = x0; x <= x1; x += 20) cc.lineTo(x, ridgeY(x)); cc.lineTo(x1, 3600); cc.closePath(); };
  const f = Math.min(0.18, 0.18 * myrsky);
  const gr = (a, b) => { const g = c.createLinearGradient(0, 300, 0, 1000); g.addColorStop(0, sekoitaVari(a, P.verho, f)); g.addColorStop(1, sekoitaVari(b, P.verho, f)); return g; };
  const valo = sekoitaVari('#DCE4F2', '#F6E9D2', avaus * 0.7);
  kaksiPolku(c, K, polku, gr('#7488B4', '#566A96'), gr(valo, sekoitaVari(valo, '#9FB0D2', 0.5)), 46);
}

// ---------------- apurit: ruutukoordinaatit, tuiskun virtaus, harjan savu, laen reuna ----------------
function ruutuun(c) { const sc = c.canvas.width / 1920; c.setTransform(sc, 0, 0, sc, 0, 0); }
// tuisku = virtaus: pitkiä tuulen suuntaisia vanoja, eri pituisia; tuulen paikka = F = ma -kanava (juova), joten ne kiihtyvät orkesterin voiman mukana;
// voima 0..1 (orkesterin äänekkyys) tihentää: yksittäinen vana tulee näkyviin kynnyksensä mukaan
function tuiskuvanat(c, V, t, cam, o) {
  ruutuun(c);
  const W = 2600, jp = V.juova.paikka(t); c.lineCap = 'round'; c.strokeStyle = '#F8FAFD';
  for (let i = 0; i < o.n; i++) {
    const thr = hash(o.s * 7 + i * 3.3), act = smooth(thr * 0.7, thr * 0.7 + 0.25, o.voima);
    if (act < 0.02) continue;
    const a = hash(o.s * 31 + i * 1.7), b = hash(o.s * 17 + i * 2.9), g = hash(o.s * 5 + i * 4.3);
    const x = ((((a * W + jp * o.v * (0.6 + 0.8 * b) - cam.x * o.par) % W) + W) % W) - 350;
    const y = ((((b * 1300 + jp * o.fall * (0.3 + 0.6 * g) - cam.y * o.par * 0.4 + 26 * sin(jp * 0.35 + a * 9)) % 1180) + 1180) % 1180) - 50;
    const Ln = o.len * (0.3 + 2.2 * g * g), cv = 0.04 * Ln * sin(jp * 0.4 + i);
    c.globalAlpha = o.alpha * (0.35 + 0.65 * b) * act; c.lineWidth = o.w * (0.6 + 0.8 * g);
    c.beginPath(); c.moveTo(x - Ln, y - 0.09 * Ln - cv); c.quadraticCurveTo(x - Ln * 0.5, y - 0.04 * Ln + cv, x, y); c.stroke();
  }
  c.globalAlpha = 1;
}
function isotHiutaleet(c, V, t, cam, voima) {   // etualan isot sumeat hiutaleet, nopeasti
  ruutuun(c);
  const W = 2800, jp = V.juova.paikka(t);
  for (let i = 0; i < 16; i++) {
    const thr = hash(i * 2.1 + 40), act = smooth(thr * 0.7, thr * 0.7 + 0.25, voima); if (act < 0.02) continue;
    const a = hash(i * 3.7 + 1), b = hash(i * 5.3 + 2), g = hash(i * 7.9 + 3);
    const x = ((((a * W + jp * (1500 + 700 * b) - cam.x * 1.1) % W) + W) % W) - 400, y = ((((b * 1400 + jp * 170 * (0.5 + g) - cam.y * 0.5) % 1260) + 1260) % 1260) - 90;
    const r = 18 + 34 * g, st = 1.6 + 2.6 * b;
    c.save(); c.translate(x, y); c.rotate(0.08); c.scale(st, 1);
    const gr = c.createRadialGradient(0, 0, 0, 0, 0, r); gr.addColorStop(0, 'rgba(250,252,255,0.9)'); gr.addColorStop(0.5, 'rgba(244,247,252,0.4)'); gr.addColorStop(1, 'rgba(244,247,252,0)');
    c.globalAlpha = 0.5 * act; c.fillStyle = gr; c.beginPath(); c.arc(0, 0, r, 0, 2 * PI); c.fill(); c.restore();
  }
  c.globalAlpha = 1;
}
// laen reuna: epäsäännöllinen lumen ja kiven reuna. Pieni lumilippa kärkenä, rinne putoaa jyrkästi laaksoon. Ei ääriviivaa.
function laenReuna(xe) {
  const pts = [], yl = lakiY(xe + 40);
  for (let x = xe + 170; x >= xe + 50; x -= 24) pts.push([x, lakiY(x) - 3]);
  pts.push([xe + 12, yl - 1], [xe - 24, yl + 8], [xe - 36, yl + 17], [xe - 10, yl + 31]);   // lumilipan kärki ja alapinta
  for (let k = 0, dy = 48; dy <= 3300; k++, dy += dy < 700 ? 20 + 26 * hash(k * 1.3) : 400) {
    const off = 24 * (hash(floor(dy / 40) * 1.7 + 3) - 0.5) + 9 * sin(dy * 0.031);
    pts.push([xe - 8 - 0.13 * Math.min(dy, 700) + off, yl + dy]);
  }
  return pts;
}
function klippaPolku(c, xe) {   // alue laen reunan vasemmalla puolella (laakson puoli)
  const pts = laenReuna(xe);
  c.moveTo(pts[0][0], pts[0][1]);
  for (const q of pts) c.lineTo(q[0], q[1]);
  c.lineTo(-4000, pts[pts.length - 1][1]); c.lineTo(-4000, lakiY(xe) - 4);
}
function laenPeite(c, xe) {   // sama alue kokonaan: hangen alla, vasemmalla (peittää laakson myrskyssä)
  const pts = laenReuna(xe); c.moveTo(-1500, lakiY(-1500));
  for (let x = -1500; x <= xe + 170; x += 40) c.lineTo(x, lakiY(x));
  for (const q of pts) c.lineTo(q[0], q[1]);
  c.lineTo(-1500, pts[pts.length - 1][1]); c.closePath();
}
function kivenMuoto(c, x, y, r, siemen, ylos) {   // pyöristetty lohkare, jonka pohja on suora
  const n = 7, pts = [];
  for (let i = 0; i < n; i++) { const an = PI + (i / (n - 1)) * PI, rr = r * (0.8 + 0.3 * hash(siemen * 5 + i)); pts.push([x + cos(an) * rr * 1.25, y + sin(an) * rr * 0.85 * ylos]); }
  c.moveTo(x - r * 1.3, y + 2);
  for (let i = 0; i < n; i++) { const p = pts[i], q = i < n - 1 ? [(p[0] + pts[i + 1][0]) / 2, (p[1] + pts[i + 1][1]) / 2] : [x + r * 1.3, y + 2]; c.quadraticCurveTo(p[0], p[1], q[0], q[1]); }
  c.closePath();
}
function lakiKuva(c, K, xe, a) {   // laen reuna: yksi läpinäkymätön lumikallion reuna. Valoisa pehmeä yläpinta, lipan alla sininen varjo, kallion seinämä, muutama kivi
  const pts = laenReuna(xe), yl = lakiY(xe + 40), ala = pts.filter((q) => q[1] > yl + 40);
  c.save();
  c.beginPath(); c.rect(-6000, -6000, 12000, 12000); klippaPolku(c, xe); c.lineTo(-4000, lakiY(xe) - 4); c.clip('evenodd');   // vain laen oikea puoli
  // seinämä: aurinko vasemmalta valaisee sen (kasvot laaksoon päin): lämmin valkea ylhäällä, alaspäin sininen
  const g = c.createLinearGradient(0, yl + 30, 0, yl + 2600);
  g.addColorStop(0, hexA('#7C8DB8', 1)); g.addColorStop(0.03, hexA('#F2E8DA', 1)); g.addColorStop(0.2, hexA('#C3CDE2', 1)); g.addColorStop(0.5, hexA('#93A5CB', 1)); g.addColorStop(1, hexA('#5A6C9A', 1));
  c.globalAlpha = a; c.fillStyle = g; c.beginPath();
  ala.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])));
  for (let i = ala.length - 1; i >= 0; i--) c.lineTo(ala[i][0] + 150 + 60 * hash(i * 2.3 + 5) + 0.02 * (ala[i][1] - yl), ala[i][1]);
  c.closePath(); c.fill();
  c.strokeStyle = 'rgba(70,86,132,0.4)'; c.lineCap = 'round'; c.lineJoin = 'round';   // muutama halkeama
  for (let k = 0; k < 6; k++) {
    const dy = 80 + 1300 * hash(k * 3.7) ** 1.3, x = xe - 8 - 0.13 * Math.min(dy, 700) + 24 + 90 * hash(k * 5.1);
    c.globalAlpha = a * 0.7; c.lineWidth = 1.6 + 1.6 * hash(k * 1.9); c.beginPath(); c.moveTo(x, yl + dy);
    for (let j = 1; j <= 3; j++) c.lineTo(x + 12 * j * (hash(k * 7 + j) - 0.3), yl + dy + 34 * j * (0.6 + hash(k * 9 + j)));
    c.stroke();
  }
  for (let k = 0; k < 5; k++) {   // muutama kivi: tumma pyöreä lohkare, lumi päällä, valo vasemmalta
    const dy = 120 + 900 * hash(k * 2.9) ** 1.2, x = xe - 8 - 0.13 * Math.min(dy, 700) + 40 + 100 * hash(k * 6.1), r = 12 + 16 * hash(k * 4.3);
    c.globalAlpha = a; kaksiPolku(c, K, (cc) => kivenMuoto(cc, x, yl + dy, r, k + 2, 1), '#3F4A68', '#6B7AA0', r * 0.3);
    c.fillStyle = sekoitaVari('#F2F5FA', '#FFEFD6', 0.5); c.beginPath(); c.ellipse(x - r * 0.15, yl + dy - r * 0.78, r * 1.0, r * 0.3, -0.1, 0, 2 * PI); c.fill();
  }
  // lipan alla sininen varjo: pehmeä, ei kolmio (aurinko vasemmalla, lippa varjostaa seinämän yläosan)
  { const sg = c.createLinearGradient(0, yl + 6, 0, yl + 150); sg.addColorStop(0, 'rgba(58,74,124,0.62)'); sg.addColorStop(1, 'rgba(58,74,124,0)');
    c.globalAlpha = a; c.fillStyle = sg; c.beginPath(); c.moveTo(xe - 30, yl + 8); c.quadraticCurveTo(xe + 60, yl + 20, xe + 150, yl + 6); c.lineTo(xe + 190, yl + 150); c.lineTo(xe - 60, yl + 150); c.closePath(); c.fill(); }
  // lumilipan yläpinta: valoisa, pyöreä reuna ulos laakson päälle
  c.globalAlpha = a; c.fillStyle = sekoitaVari('#F4F2EC', '#FFF0D8', 0.6); c.beginPath(); c.moveTo(xe + 140, lakiY(xe + 140) - 3);
  c.quadraticCurveTo(xe + 40, yl - 4, xe + 4, yl - 1); c.quadraticCurveTo(xe - 36, yl + 3, xe - 30, yl + 12); c.quadraticCurveTo(xe - 6, yl + 22, xe + 36, yl + 12); c.quadraticCurveTo(xe + 90, yl + 6, xe + 140, lakiY(xe + 140) + 6); c.closePath(); c.fill();
  c.restore(); c.globalAlpha = 1;
}

// ---------------- piirto ----------------
const VARJO_PIT = 2.3;   // matala aurinko: pitkä heittovarjo (heitto-vektori * tämä)
function piirra(K, t, S, V) {
  const ry = V.rytmi(t);
  const avaus = smooth(V.t13 - 1.2, V.t13, t);                      // myrsky aukeaa t13:ssa ja pysyy auki
  const seina = 1 - smooth(V.tP4 - SEINA, V.tP4, t);
  const myrsky = clamp(0.45 + 0.55 * V.myrsky(t), 0, 1) * (1 - 0.85 * avaus) * seina;
  const voima = clamp(V.myrsky(t) * 1.1, 0, 1) * (1 - 0.8 * avaus) * seina;   // orkesterin voima -> tuiskun tiheys
  const huoju = clamp(V.huoju.paikka(t), -1, 1);
  const jp = V.juova.paikka(t) * seina;
  const A = asento(t, V);
  const xb = V.xb(t), sink = sinkH(t, V), yG = lakiY(xb), yb = yG + sink * PH;
  const cam = V.kamera(t), xe = V.XEND - 150;

  const Pf = { ...P, lakiV: sekoitaVari(P.lakiV, '#FCF0DC', 0.55 * avaus), rinneV: sekoitaVari(P.rinneV, '#F8EAD2', 0.5 * avaus), tunturiV: sekoitaVari(P.tunturiV, '#D9C9B6', 0.4 * avaus), kuusiV: sekoitaVari(P.kuusiV, '#F2E6D0', 0.4 * avaus),
    tunturiLumi: [P.tunturiLumi[0], sekoitaVari(P.tunturiLumi[1], '#FBEFD9', 0.6 * avaus)], kaukoV: sekoitaVari(P.kaukoV, '#E4D6C2', 0.4 * avaus) };
  maisema(K, t, Pf, {
    tuuli: 0.8 * myrsky,
    verho: (D) => (D > 3 ? 0 : D > 1.7 ? myrsky * 0.3 : myrsky * 0.15),
    leike: (c, D) => { if (D === 0.45 && avaus > 0.5) { c.beginPath(); c.rect(0, 0, 1, 1); c.clip(); return; } if (D !== 1) return; c.beginPath(); c.rect(-5000, -5000, 12000, 12000); klippaPolku(c, xe); c.closePath(); c.clip('evenodd'); },
  });

  // taivas: tumma siniharmaa myrskytaivas; t13:ssa pilven rako ja matalan auringon lämmin valo (aurinko vasemmalla)
  K.taso(40, (c) => {
    const g = c.createLinearGradient(0, -200, 0, 560);
    g.addColorStop(0, sekoitaVari('#44526F', '#4E6592', avaus)); g.addColorStop(0.55, sekoitaVari('#7080A0', '#8497BC', avaus)); g.addColorStop(1, sekoitaVari('#A5B0C5', '#E3DDD6', avaus));
    c.fillStyle = g; c.fillRect(-3000, -3000, 8000, 6000);
    if (avaus > 0.01) { const r = c.createRadialGradient(430, 470, 10, 430, 470, 620); r.addColorStop(0, `rgba(255,232,186,${0.62 * avaus})`); r.addColorStop(1, 'rgba(255,232,186,0)'); c.fillStyle = r; c.fillRect(-300, -200, 1500, 1000); }
  });
  // aurinko näkyy vasta t13:n jälkeen, matalalla vasemmalla (valonlähde, sääntö 13b)
  K.taso(30, (c) => {
    if (avaus < 0.01) return;
    const sx = 430, sy = 470;
    let g = c.createRadialGradient(sx, sy, 0, sx, sy, 380); g.addColorStop(0, `rgba(255,240,205,${0.5 * avaus})`); g.addColorStop(0.25, `rgba(255,232,190,${0.22 * avaus})`); g.addColorStop(1, 'rgba(255,228,180,0)');
    c.fillStyle = g; c.fillRect(sx - 400, sy - 400, 800, 800);
    g = c.createRadialGradient(sx, sy, 0, sx, sy, 62); g.addColorStop(0, `rgba(255,250,232,${avaus})`); g.addColorStop(0.45, `rgba(255,243,208,${avaus})`); g.addColorStop(0.72, `rgba(255,236,190,${0.7 * avaus})`); g.addColorStop(1, 'rgba(255,230,180,0)');
    c.fillStyle = g; c.beginPath(); c.arc(sx, sy, 62, 0, 2 * PI); c.fill();   // kalpea talviaurinko: vaalea kermankeltainen ydin, pehmeä hehku
  });
  // näkyvyys: kaukaiset tunturit katoavat tuiskuun (orkesterin voima), palaavat t13:ssa
  for (const [D, k] of [[8, 0.95], [4, 0.95]]) if (myrsky > 0.02) K.taso(D, (c) => {
    const g = c.createLinearGradient(0, 470, 0, 690); g.addColorStop(0, 'rgba(158,171,195,0)'); g.addColorStop(1, `rgba(158,171,195,${k * myrsky})`);
    c.fillStyle = g; c.fillRect(-4000, 470, 10000, 4000);
  });

  // hanki savuaa harjoilta
  // kaukainen lumisade (sumuna)
  const tihe = ry.tiheys, vis = clamp(0.25 + 0.75 * myrsky, 0, 1);
  if (voima > 0.02) K.taso(4.5, (c) => tuiskuvanat(c, V, t, cam, { n: floor(300 * tihe), s: 1, w: 1.2, len: 60, v: 300, fall: 25, par: 0.15, alpha: 0.55 * vis, voima }));
  // laakso ja kaupunki: syvällä alhaalla, sinisessä hämärässä
  K.taso(2.3, (c) => dolina(c, t, V, avaus, clamp(0.78 * (1 - avaus) * (0.7 + 0.3 * V.myrsky(t)), 0, 1)));

  // harjanne ja sen lumiliput (tasanne_ff_005..010 ja aksentti_A_046..049, kukin yksi lippa eri kohdasta). Harjanteen vasen pää päättyy laen kohdalle.
  K.taso(RIDGE_D, (c) => {
    ruutuLeike(c, K, RIDGE_D, (cc) => { const pp = laenReuna(xe), i0 = pp.findIndex((q) => q[0] <= xe + 14), sc = pp.slice(i0).map((q) => K.nakyma(q[0], q[1], 1)); cc.moveTo(sc[0][0], -3000); for (const q of sc) cc.lineTo(q[0], q[1]); cc.lineTo(5000, sc[sc.length - 1][1]); cc.lineTo(5000, -3000); cc.closePath(); });
    harjaRunko(c, K, V, cam, myrsky, avaus);
    V.lipat.forEach((o, i) => lippa(c, { ...o, i }, t, V, avaus, K));
  });

  // metsän (D 1.15) puut heittävät varjon samaan suuntaan kuin hahmo (t13:n jälkeen); myrskyssä ei terävää varjoa
  const hV = K.valo.heitto, tuulinen = avaus * seina;
  K.taso(1, (c) => {
    // myrskyn aikana laen tuolla puolen ei näy mitään: hanki jatkuu; t13:ssa se aukeaa laaksoon
    if (avaus < 0.995) { c.globalAlpha = 1 - avaus; kaksi(c, K, (cc) => laenPeite(cc, xe), P.laki, P.lakiV, 4); c.globalAlpha = 1; }
    if (avaus > 0.01) lakiKuva(c, K, xe, avaus);
    // hangen pinnan valo ja varjo: tuulen veistämät kinokset (valaistu vasen, sininen oikea) ja alaspäin tummuva rinne
    { const g = c.createLinearGradient(0, 700, 0, 1350); g.addColorStop(0, 'rgba(70,90,140,0)'); g.addColorStop(1, `rgba(70,90,140,${0.34 - 0.1 * avaus})`);
      c.save(); c.beginPath(); c.moveTo(cam.x - 1500, 4000); for (let x = cam.x - 1500; x <= cam.x + 1500; x += 30) c.lineTo(x, lakiY(x) + 2); c.lineTo(cam.x + 1500, 4000); c.closePath(); c.clip();
      c.fillStyle = g; c.fillRect(cam.x - 1500, 600, 3000, 1000);
      const x0 = floor((cam.x - 1500) / 230) * 230;
      for (let x = x0; x < cam.x + 1500; x += 230) {
        const kk = x / 230, h = hash(kk * 1.9), cx = x + 120 * h, w = 100 + 140 * h, bh = 11 + 18 * hash(kk * 4.1), cy = lakiY(cx) + 26 + 170 * hash(kk * 3.3) ** 1.2;
        const f = cx > xe + 280 ? 1 : 1 - avaus; if (f < 0.02) continue;
        const ang = Math.atan((lakiY(cx + 20) - lakiY(cx - 20)) / 40) * 0.8;
        const q0 = 0.4, pt = (q) => [cx - w * 0.5 + w * 1.5 * q, cy - bh * 1.5 * sin(PI * q ** 0.7) ** 1.3];
        const ca = Math.cos(ang), sa = Math.sin(ang), tf = ([px, py]) => [cx + (px - cx) * ca - (py - cy) * sa, cy + (px - cx) * sa + (py - cy) * ca];
        c.globalAlpha = f; { const gs = c.createLinearGradient(0, cy - bh * 1.5, 0, cy + 3); gs.addColorStop(0, 'rgba(74,94,146,0.34)'); gs.addColorStop(1, 'rgba(74,94,146,0.04)'); c.fillStyle = gs; } c.beginPath();   // varjopuoli (oikea): kinoksen luovi ja pitkä häntä myötätuuleen
        { let p = tf(pt(q0)); c.moveTo(p[0], p[1]); for (let q = q0; q <= 1.0001; q += 0.03) { p = tf(pt(q)); c.lineTo(p[0], p[1]); } p = tf([cx - w * 0.5 + w * 1.5, cy + 2]); c.lineTo(p[0], p[1]); p = tf([cx - w * 0.5 + w * 1.5 * q0, cy + 3]); c.lineTo(p[0], p[1]); c.closePath(); c.fill(); }
        { const gl = c.createLinearGradient(0, cy - bh * 1.5, 0, cy + 3), v0 = sekoitaVari('#F8F9FC', '#FFF3DF', avaus * 0.7); gl.addColorStop(0, v0); gl.addColorStop(1, hexA(sekoitaVari('#E4E9F2', '#F3E7D4', avaus * 0.5), 0)); c.fillStyle = gl; } c.globalAlpha = 0.9 * f; c.beginPath();   // valaistu puoli (vasen)
        { let p = tf([cx - w * 0.5, cy + 2]); c.moveTo(p[0], p[1]); for (let q = 0; q <= q0 + 0.0001; q += 0.03) { p = tf(pt(q)); c.lineTo(p[0], p[1]); } p = tf([cx - w * 0.5 + w * 1.5 * q0, cy + 3]); c.lineTo(p[0], p[1]); c.closePath(); c.fill(); }
      }
      c.restore(); c.globalAlpha = 1; }
    // kivet ja kuuset heittävät varjon aurinkoa poispäin (oikealle ja kohti katsojaa) samalla säännöllä kuin hahmo
    if (tuulinen > 0.02) {
      c.save(); c.globalCompositeOperation = 'multiply'; c.globalAlpha = 0.34 * tuulinen; c.fillStyle = K.valo.varjo;
      for (const [x, r] of [[1050, 20], [1440, 14], [760, 26], [1620, 22]]) {
        if (x < xe + 70) continue;
        const y = lakiY(x) + 6, sl = (lakiY(x + 120) - lakiY(x)) / 120, Lr = r * 1.6 * VARJO_PIT * hV[0];
        c.beginPath(); c.moveTo(x - r * 1.2, y + 2); c.lineTo(x + r * 1.2, y + 2); c.lineTo(x + r * 1.2 + Lr, y + 2 + sl * Lr + r * hV[1] * VARJO_PIT * 0.5); c.lineTo(x + Lr * 0.5, y + 2 + sl * Lr * 0.5 + r * 0.3); c.closePath(); c.fill();
      }
      for (let i = 0; i < 14; i++) {   // metsänraja (D 1.15): tunturi.js:n sama kaava; sijainti syvyyden 1 tasolle
        const x = 1560 + i * 48 + 30 * hash(i * 2.3), yb2 = lakiY(x) + 40 + 30 * hash(i * 4.1), h = 170 + 170 * hash(i * 6.7);
        const p = K.tasolle(K.nakyma(x, yb2, 1.15), 1), kS = (1.15 / (1.15 - K.s)) * (1 - K.s), hh = h * kS, Ls = hh * hV[0] * VARJO_PIT, sl = (lakiY(p[0] + 200) - lakiY(p[0])) / 200;
        c.beginPath(); c.moveTo(p[0] - hh * 0.02, p[1]); c.lineTo(p[0] + hh * 0.02, p[1]); c.lineTo(p[0] + Ls + 5, p[1] + sl * Ls + hh * hV[1] * VARJO_PIT * 0.5); c.lineTo(p[0] + Ls - 5, p[1] + sl * Ls + hh * hV[1] * VARJO_PIT * 0.5); c.closePath(); c.fill();
      }
      c.restore();
    }
    // ura: jäljessä jää syvä kuoppa lumeen (ei pyöreitä jälkiä); sivuilla vallit
    const x1 = V.X0 + 40;
    c.beginPath();
    for (let x = xb; x <= x1; x += 6) { const f = clamp((x - xb) / 520, 0, 1), d = (13 - 5 * f) + 2.6 * sin(x * 2 * PI / L); (x === xb ? c.moveTo : c.lineTo).call(c, x, lakiY(x) + 2 + d * (x < xb + 30 ? (x - xb) / 30 : 1)); }
    for (let x = x1; x >= xb; x -= 6) c.lineTo(x, lakiY(x) + 1);
    c.closePath(); c.fillStyle = 'rgba(92,108,148,0.7)'; c.fill();
    c.strokeStyle = 'rgba(244,247,252,0.9)'; c.lineWidth = 2; c.beginPath(); for (let x = xb; x <= x1; x += 6) (x === xb ? c.moveTo : c.lineTo).call(c, x, lakiY(x) + 0.5 - 2 * sin(x * 2 * PI / L)); c.stroke();
  });

  const sumuKerros = (c, k) => {   // kulkeva tuiskupilvi + sävytys; k = osuus täydestä peitosta
    ruutuun(c);
    for (let q = 0; q < 3; q++) {
      const px = ((((hash(q * 3.7) * 2300 + jp * (420 + 160 * q) - cam.x * 0.4) % 2300) + 2300) % 2300) - 190, py = 380 + 260 * hash(q * 5.1) + 30 * sin(jp * 0.4 + q);
      const g = c.createRadialGradient(px, py, 20, px, py, 560); g.addColorStop(0, `rgba(228,233,242,${k * 0.3 * myrsky})`); g.addColorStop(1, 'rgba(228,233,242,0)');
      c.fillStyle = g; c.fillRect(px - 600, py - 600, 1200, 1200);
    }
    c.fillStyle = `rgba(190,201,220,${k * (0.02 + 0.07 * myrsky)})`; c.fillRect(0, 0, 1920, 1080);
  };
  // isot etualan tuiskuvanat ja hiutaleet piirretään hahmon TAKANA (ennen hahmoa): hahmo ei näy läpinäkyvänä (työlista 7.17/1)
  if (voima > 0.02) K.taso(1, (c) => {
    tuiskuvanat(c, V, t, cam, { n: floor(42 * tihe), s: 3, w: 5, len: 380, v: 1500, fall: 90, par: 0.95, alpha: 0.72 * vis, voima });
    isotHiutaleet(c, V, t, cam, voima);
    sumuKerros(c, 0.78);   // loppu sumusta hahmon taakse
  });

  // Kullervo: leikataan hangen pinnasta (jalat uppoavat), ympärille keko ja pölähdys
  K.taso(1, (c, KK) => {
    const w = (d) => clamp((0.4 + 0.6 * (0.45 + 0.55 * V.myrsky(t - d)) * (1 - 0.7 * avaus)) * seina, 0, 1);
    // heittovarjo hangen pinnalle: aurinko matalalla vasemmalla -> varjo pitkänä oikealle ja kohti katsojaa, pinnan mukaan (vain t13:n jälkeen).
    // Myrskyssä ei terävää varjoa, vain pehmeä tummentuma jalkojen juuressa.
    if (avaus > 0.02 && seina > 0.02) {
      const sl = (lakiY(xb + 260) - lakiY(xb)) / 260, sx = K.valo.heitto[0] * VARJO_PIT, sy = K.valo.heitto[1] * VARJO_PIT;
      c.save(); c.beginPath(); c.moveTo(xb - 200, 4000); for (let x = xb - 200; x <= xb + 900; x += 20) c.lineTo(x, lakiY(x) - 3); c.lineTo(xb + 900, 4000); c.closePath(); c.clip();
      c.globalCompositeOperation = 'multiply'; c.globalAlpha = 0.5 * avaus * seina;
      c.translate(xb, yG); c.transform(1, sl, -sx, -sl * sx - sy, 0, 0);
      piirraKeho(c, { x: 0, y: sink * PH, korkeus: HAHMO_H, asento: A, suunta: -1, tuuli: 0, maa: false, alhaalta: 0.38 * V.rise[2](t), talvi: 0.6, siluetti: K.valo.varjo });
      c.restore();
    }
    c.save();
    c.beginPath(); c.moveTo(xb - 400, -3000); c.lineTo(xb + 400, -3000);
    for (let x = xb + 400; x >= xb - 400; x -= 20) c.lineTo(x, lakiY(x) + 1);
    c.closePath(); c.clip();
    const r = hahmoX(c, KK, { x: xb, y: yb, korkeus: HAHMO_H, suunta: -1, asento: A, tuuli: w(0), tuuliHelma: w(0.55), tuuliTukka: w(0.2), talvi: 0.6,
      alhaalta: 0.38 * V.rise[2](t), varjoAlfa: 0 });
    c.restore();
    kekoJaPolahdykset(c, t, V, xb, yG, sink, A);
    if (r && r.suu) hoyry(c, t, V, r, myrsky, seina);
    if (r && r.suu && t >= V.tHuuto) kaiku(c, t, V, r);
  });

  // lumituisku: pinnan ajolumi, keskialan ja etualan tuiskuava lumi (näkyvyys = orkesterin voima)
  K.taso(0.9, (c) => ajolumi(c, t, V, xb, jp, myrsky, K, xe, avaus));
  if (voima > 0.02 || myrsky > 0.02) {
    K.taso(1.6, (c) => tuiskuvanat(c, V, t, cam, { n: floor(150 * tihe), s: 2, w: 2.4, len: 150, v: 700, fall: 55, par: 0.5, alpha: 0.7 * vis, voima }));
    K.taso(1, (c) => {
      sumuKerros(c, 0.22);   // hahmon päällä vain 22 % pilvestä ja sävytyksestä
    });
  }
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
  if (sumu > 0.01) { c.globalAlpha = 1; c.fillStyle = lg(640, 800, [[0, 'rgba(220,226,236,0)'], [1, `rgba(220,226,236,${sumu})`]]); c.fillRect(-3000, 640, 8000, 160); c.globalAlpha = sumu; c.fillStyle = '#DCE2EC'; c.fillRect(-3000, 800, 8000, 2500); }
  c.globalAlpha = 1;
}

// ---- keko jalkojen ympärillä ja lumen pölähdys askeleiden iskuissa ----
function kekoJaPolahdykset(c, t, V, xb, yG, sink, A) {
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
  // polvillaan: käsi uppoaa hankeen vedon alussa (maailmassa paikallaan, hänen kohdallaan), jauhetta nousee
  for (const s of V.crawl) {
    const tu = t - (s.T[1] - 0.1);
    if (tu < 0 || tu > 1.3) continue;
    const x = V.X0 - V.N * L - (s.k * C + 1.9 * PH), y = lakiY(x);
    for (let j = 0; j < 8; j++) {
      const a = hash(s.k * 17 + j), b = hash(s.k * 5 + j * 2.7), f = tu / 1.3;
      c.globalAlpha = (1 - f) * 0.75; c.fillStyle = P.lippa; c.beginPath();
      c.ellipse(x + (a - 0.7) * 44 * (0.4 + f), y - 3 - 20 * b * sqrt(f) + 8 * f * f, 3 + 7 * f * (0.5 + b), 2 + 3.5 * f, -0.3, 0, 2 * PI); c.fill();
    }
  }
  c.globalAlpha = 1;
}

// ---- pinnan ajolumi: hangen pinnasta irtoava lumisavu, pitkiä vanoja myötätuuleen (kaarevia huntuja + pinnan virtaus) ----
function ajolumi(c, t, V, xb, jp, myrsky, K, xe, avaus) {
  if (myrsky < 0.03) return;
  const xL = avaus > 0.3 ? Math.max(xb - 700, xe + 40) : xb - 700;
  for (let i = 0; i < 4; i++) {
    const hh = 14 + 20 * hash(i * 3.1), sp = 420 + 260 * hash(i * 1.7);
    const x0 = xL, x1 = xb + 700, gh = c.createLinearGradient(x0, 0, x1, 0);   // päät häipyvät: ei pystysaumaa lumessa
    gh.addColorStop(0, 'rgba(243,246,251,0)'); gh.addColorStop(0.3, 'rgba(243,246,251,1)'); gh.addColorStop(0.7, 'rgba(243,246,251,1)'); gh.addColorStop(1, 'rgba(243,246,251,0)');
    c.fillStyle = gh; c.globalAlpha = myrsky * (0.16 + 0.12 * hash(i * 5));
    c.beginPath();
    for (let x = x0; x <= x1; x += 28) {
      const y = lakiY(x) - 4 - hh * (0.35 + 0.65 * (0.5 + 0.5 * sin(x * 0.011 + i * 2 - jp * sp * 0.012 * 3)));
      x === x0 ? c.moveTo(x, y) : c.lineTo(x, y);
    }
    for (let x = x1; x >= x0; x -= 28) c.lineTo(x, lakiY(x) + 2 + 10 * hash(i + 1) * (i + 1));
    c.closePath(); c.fill();
  }
  c.strokeStyle = '#F6F8FC'; c.lineCap = 'round';
  for (let i = 0; i < 26; i++) {   // vanat: pinnan yli virtaava lumi, eri pituisia
    const a = hash(i * 3.3), b = hash(i * 7.7), g = hash(i * 5.5), span = 1800;
    const x = xb - 900 + ((((a * span + jp * (520 + 520 * b)) % span) + span) % span), Ln = 90 + 460 * g * g;
    const reuna = smooth(xL, xL + 260, x - Ln);   // vana häipyy laen reunalla ja kaistan päissä (ei äkillistä katkeamista)
    if (reuna < 0.02) continue;
    const y = lakiY(x) - 3 - 22 * b * b;
    c.globalAlpha = myrsky * (0.3 + 0.35 * b) * reuna * (1 - smooth(xb + 450, xb + 900, x)); c.lineWidth = 2.5 + 4 * g;
    c.beginPath(); c.moveTo(x - Ln, lakiY(x - Ln) - 3 - 22 * b * b - 0.05 * Ln * 0.3); c.quadraticCurveTo(x - Ln * 0.5, y - 5 - 8 * g, x, y); c.stroke();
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
