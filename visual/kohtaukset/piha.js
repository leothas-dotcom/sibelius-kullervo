// piha.js – kohtaukset PIHAlla (käsikirjoitus v6): K01, K03, K04, K05, K06. Jokainen palauttaa {maailma, kam}.
import { kuva, elava, lin, ker } from '../pino.js';
import * as M from '../maalaus.js';
import { pihaMaailma, PIHA, PIHA_SISUS, VALOT, sekoitaValo, virta, aani, hahmo, maaY, reitti, perhe, sirpaleet, paikka, PAIKAT, kuulaEsine, jaljet, kulje, sammuu, syttyy, jousi, smooth, smoother, clamp, lerp } from '../maailmat.js';
import { ASENNOT, TOIMINNOT, sekoitaAsento, kavely } from '../keho.js';
import { ILMEET } from '../hahmo.js';

const P = PIHA.poyta, py = maaY(P.x, P.z);
export const PORRAS = [-1.55, 0.02, 2.05];       // pallo portaan edessä (x, y, z)
export const RK = 0.13;                          // pallon säde ulkomaailmassa
const ase = (t, lista) => { let a = lista[0][1]; for (let i = 1; i < lista.length; i++) { const [t0, b, kesto = 1.2] = lista[i]; if (t > t0) a = sekoitaAsento(a, b, smoother(t0, t0 + kesto, t)); } return a; };
export { ase };
export const ILO = 1;

// --- K01 autio koti -------------------------------------------------------------------------------------------------
export function k01(S, t, tr) {
  const c = (i) => S.cue(i).aika, tV = c('korkea_sisaan_001'), tK = c('tasanne_001'), tS = c('harmonia_vaihto_001'), tM = c('harmonia_vaihto_004'), tL = c('aksentti_A_002');
  const pol = [[tK - 0.6, 8.9, -4.4], [tS, 1.1, -2.2], [tM, 1.1, -2.2], [tL - 1.0, PORRAS[0] + 0.62, PORRAS[2] - 0.10], [tL + 1, PORRAS[0] + 0.62, PORRAS[2] - 0.10]], q = kulje(pol, tr);
  const seis = { ...ASENNOT.seisoo, paa: lerp(26, -14, smoother(c('harmonia_vaihto_001'), c('harmonia_vaihto_002'), tr)), kaula: 14 };
  let a = sekoitaAsento(seis, { ...kavely(q.matka / 1.06), paa: 24, kaula: 20 }, q.k); if (tr > tL - 1.35) a = sekoitaAsento(a, ASENNOT.polvillaan, smoother(tL - 1.35, tL - 0.15, tr));
  const valo = syttyy(t, tV, 1.4) * (0.75 + 0.25 * S.pehmea('taso', 0.3, 1.0)(t)), herays = smoother(0, c('cresc_aalto_002') + 2, t);
  const V = { ...VALOT.autio, tahdet: 0.55 }, V0 = { ...V, ymp: ker(V.ymp, 0.2 + 0.8 * herays), yla: ker(V.yla, 0.1 + 0.9 * herays), ala: ker(V.ala, 0.25 + 0.75 * herays), keski: ker(V.keski, 0.3 + 0.7 * herays), sumuV: ker(V.sumuV, 0.3 + 0.7 * herays) };
  const T = { tila: 'autio', valo: V0, ikkunat: [0, 0, 0, 0], lyhty: 0, tahdet: 0.55 * herays, eiPoytaa: true, hahmot: [hahmo('kull', tr, { x: q.x, z: q.z, y: maaY(q.x, q.z) - 0.03, asento: a, suunta: tr < tM ? -1 : -1 })],
    pisteet: [{ p: [PORRAS[0], PORRAS[1] + 0.35, PORRAS[2] - 0.35], v: ker(lin('#FFB45C'), 4.2 * valo), r: 0.9 }],
    lisat: [...kuulaEsine(PORRAS[0], maaY(PORRAS[0], PORRAS[2]) - 0.02, PORRAS[2], RK, { ...PIHA_SISUS({ tila: 'ihanne', perheT: { lumi: 0.6 }, hiut: null }) }, { hehku: 1.5 * valo, pimea: 1 - valo, alfa: 1 }),
      { l: 'laikka', z: 10.6, x: PORRAS[0], pz: PORRAS[2] - 0.35, w: 3.4, d: 2.2, v: [...ker(lin('#FFB45C'), 1.0), 0.5 * valo], pot: 1.8, lisa: 1 }, ...jaljet(pol, tr)] };
  const kam = reitti([[0, { x: 1.6, y: 2.1, z: -13.2, f: 0.37, sy: -0.06, kohd: 11, aukko: 6 }], [c('tasanne_001'), { x: 1.5, y: 1.9, z: -12.6, f: 0.37, sy: -0.05, kohd: 9, aukko: 7 }], [c('harmonia_vaihto_001'), { x: 0.7, y: 1.6, z: -9.6, f: 0.37, sy: -0.06, kohd: 7.6, aukko: 8 }],
    [c('harmonia_vaihto_002') + 2.2, { x: 0.0, y: 1.9, z: -8.6, f: 0.37, sy: -0.02, kohd: 9.2, aukko: 7 }], [tM, { x: -0.2, y: 1.7, z: -7.4, f: 0.37, sy: -0.02, kohd: 7, aukko: 8 }], [tL, { x: -1.0, y: 0.95, z: -1.4, f: 0.37, sy: 0.02, kohd: 3.5, aukko: 10 }]], t);
  const nim = smooth(c('cresc_aalto_002') - 0.4, c('cresc_aalto_002') + 1.0, t) * (1 - smooth(c('cresc_aalto_002') + 3.6, c('cresc_aalto_002') + 5.2, t));
  if (nim > 0.003) T.lisat.push(nimio(kam, nim));
  return { maailma: pihaMaailma(T), kam };
}
export function nimio(kam, a) {
  const z = kam.kohd, w = 2 * 1.7778 * kam.f * z * 0.62, h = w * 300 / 2000; const k = kuva('nimi', 2000, 300, (c, W, H) => { c.fillStyle = '#F4EBD6'; c.textAlign = 'center'; c.font = '92px Georgia, serif'; try { c.letterSpacing = '7px'; } catch {} c.fillText('Jean Sibelius', W / 2, 120); c.font = 'italic 62px Georgia, serif'; try { c.letterSpacing = '5px'; } catch {} c.fillText('Kullervo op. 7 · I', W / 2, 225); });
  return { l: 'kuva', kuva: k, x: kam.x - (kam.sx || 0) * kam.f * z, y: kam.y + (0.53 - (kam.sy || 0)) * kam.f * z, z: kam.z + z, w, h, omavalo: 1, alfa: a, sumuK: 0, jarj: 9, terava: 1, jaa: false };
}

// --- K03 sisällä ----------------------------------------------------------------------------------------------------
export const ENSI = { x: 0.7, y: 2.0, z: -10.6, f: 0.37, sx: 0, sy: -0.04, kohd: 8.2, aukko: 9 };    // kamera, johon lasin läpi tullaan
export const HAN3 = [0.55, -3.0];
const LAMPO = { kajo: 1 };
export function k03(S, t, tr) {
  const c = (i) => S.cue(i).aika, t0 = c('fraasi_alku_007'), tY = c('dim_aalto_004'), tH = c('aksentti_A_003'), tN = c('cresc_aalto_006'), tP = c('tasanne_005'), tL = c('fermaatti_002'), tK = c('tasanne_006'), tE = c('matala_pois_001');
  const katso = { ...ASENNOT.seisoo, paa: -22, kaula: 2, s2: 2, ilme: 'ihmetys' };
  let a = ase(tr, [[0, ASENNOT.seisoo], [tY, katso, 1.8]]); a = sekoitaAsento(a, { ...TOIMINNOT.kammen(1), ilme: 'lepo' }, smoother(tH - 0.9, tH + 0.5, tr) * (1 - smoother(c('harmonia_vaihto_012') - 0.6, c('harmonia_vaihto_012') + 1.2, tr))); a = sekoitaAsento(a, katso, smoother(c('harmonia_vaihto_012'), c('harmonia_vaihto_012') + 2, tr) * (1 - smoother(tK - 1.2, tK + 0.8, tr)));
  const T = { tila: 'ihanne', hiut: virta(S, t), kajo: 0.85 + 0.35 * S.pehmea('jouset_arco', 0.5, 1.5)(t), perheT: { lumi: 0.75 }, hahmot: [hahmo('kull', tr, { x: HAN3[0], z: HAN3[1], y: maaY(...HAN3) - 0.03, asento: a, suunta: 1 })], lisat: [...jaljet([[t0 - 1, HAN3[0] - 0.1, HAN3[1]], [t0 - 0.9, HAN3[0] + 0.1, HAN3[1]]], tr)] };
  const kam = reitti([[t0, ENSI], [tH, { x: 0.2, y: 1.7, z: -8.2, f: 0.37, sy: -0.02, kohd: 5.2, aukko: 10 }], [c('harmonia_vaihto_012'), { x: 1.1, y: 1.7, z: -7.4, f: 0.37, sy: -0.02, kohd: 4.6, aukko: 10 }], [tN, { x: 0.6, y: 2.9, z: -9.6, f: 0.37, sy: 0.02, kohd: 7.2, aukko: 8 }],
    [tP + 2.5, { x: 0.2, y: 4.9, z: -11.8, f: 0.37, sy: 0.74, kohd: 11.5, aukko: 5 }], [tL + 2, { x: 0.4, y: 4.5, z: -11.6, f: 0.37, sy: 0.58, kohd: 11.0, aukko: 5 }], [tK, { x: 1.4, y: 2.0, z: -9.0, f: 0.37, sy: 0.0, kohd: 6.6, aukko: 9 }], [tE, { x: 1.9, y: 1.7, z: -7.6, f: 0.37, sy: 0.0, kohd: 5.2, aukko: 10 }]], t);
  return { maailma: pihaMaailma(T), kam };
}

// --- K04 he eivät liiku ---------------------------------------------------------------------------------------------
const SEIS4 = [P.x + 1.75, P.z - 0.62];
export function k04(S, t, tr) {
  const c = (i) => S.cue(i).aika, t0 = c('matala_pois_001'), tA = c('aksentti_A_004'), tP = c('pudotus_001');
  const pol = [[t0, HAN3[0], HAN3[1]], [c('ritardando_002') + 1.2, P.x + 0.1, P.z - 1.5], [tP + 2, P.x + 0.1, P.z - 1.5]], q = kulje(pol, tr);
  const a = sekoitaAsento(sekoitaAsento({ ...ASENNOT.seisoo, paa: -22, kaula: 2, s2: 2, ilme: 'ihmetys' }, { ...ASENNOT.seisoo, paa: 10 }, smoother(t0, t0 + 1.1, tr)), { ...kavely(q.matka / 1.06), paa: 4 }, q.k * smoother(t0, t0 + 0.8, tr)), hal = smooth(c('harmonia_vaihto_024') - 1, c('harmonia_vaihto_024') + 1.6, t);
  const T = { tila: 'ihanne', hiut: virta(S, t), kajo: lerp(1.05, 0.62, hal), perheT: { lumi: 1, halki: { aiti: 0.42 * smooth(c('harmonia_vaihto_023') - 0.2, c('harmonia_vaihto_023') + 1.6, t) + 0.001 }, kiilto: 0.35 + 0.5 * smooth(c('cresc_aalto_008'), c('harmonia_vaihto_023'), t) },
    hahmot: [hahmo('kull', tr, { x: q.x, z: q.z, y: maaY(q.x, q.z) - 0.03, asento: a, suunta: 1 })], lisat: jaljet(pol, tr) };
  const ai = paikka('aiti');
  const kam = reitti([[t0, { x: 1.9, y: 1.7, z: -7.6, f: 0.37, sy: 0.0, kohd: 5.2, aukko: 10 }], [c('harmonia_vaihto_020') + 0.8, { x: 2.9, y: 1.62, z: -5.6, f: 0.37, sy: 0.0, kohd: 3.8, aukko: 11 }], [c('cresc_aalto_008') + 0.4, { x: ai[0] - 0.1, y: 1.62, z: -3.55, f: 0.37, sy: 0.0, kohd: 1.8, aukko: 14 }], [tA + 0.6, { x: ai[0] + 0.02, y: ai[1] + 0.70, z: ai[2] - 0.92, f: 0.37, sy: 0.02, kohd: 0.92, aukko: 18 }], [tP, { x: ai[0] + 0.05, y: ai[1] + 0.70, z: ai[2] - 0.80, f: 0.37, sy: 0.02, kohd: 0.8, aukko: 18 }]], t);
  if (kam.z > q.z - 0.9) T.hahmot = [];      // kamera ohittaa hänet: hän jää kuvan ulkopuolelle
  return { maailma: pihaMaailma(T), kam };
}

// --- K05 tyhjä paikka ja K06 särkyy ---------------------------------------------------------------------------------
const istuva = (o = {}) => ({ ...TOIMINNOT.kadetPolvilla(1, { pohja: ASENNOT.laulaa }), istuinLaji: 'ei', kallistus: 0, ...o });
export const HAN = () => { const p = paikka('han'); return { x: p[0] + 0.32, y: p[1] - 0.80, z: p[2] - 0.02 }; };
const IPIT = 2.05;   // istuva piirretään perheen mittakaavaan
export const istuja = (tr, a, o = {}) => { const h = HAN();   // o.dx: kurottaa lähemmäs
  return { ...hahmo('kull', tr, { x: h.x + (o.dx || 0), z: h.z, y: h.y, asento: a, suunta: -1, til: 0.7, pit: IPIT }), havi: [paikka('han')[1] + 0.02, paikka('han')[1] + 0.07, 0, 1], jarj: 3 }; };
export function k05(S, t, tr) {
  const c = (i) => S.cue(i).aika, tP = c('pudotus_001'), tI = c('cresc_aalto_009'), tK = c('fermaatti_006'), tT = c('subito_f_003');
  const A0 = istuva({ paa: 6, kaula: 14 }), isa = istuva({ paa: -10, kaula: 4, s2: 6, kaanto: 0.72 }), aiti = istuva({ paa: -2, kaula: 12, s1: 10, kaanto: 0.6 }), sisko = istuva({ paa: 16, kaula: 24, s1: 12, s2: 16, kaanto: 0.55 });
  let a = ase(tr, [[0, A0], [c('fraasi_alku_022'), isa, 1.6], [c('fraasi_alku_024') - 0.6, aiti, 1.6], [tK - 0.4, sisko, 1.8]]);
  const oj = smoother(tK + 1.6, tT + 0.02, tr); if (oj > 0) a = sekoitaAsento(a, KOSKE(), oj);
  const tl = S.pehmea('kayratorvet', 0.4, 1.6)(t), lam = lerp(0.62, 1.2, clamp(tl * 1.6)) * lerp(1, 0.72, smooth(c('dim_aalto_009'), c('dim_aalto_009') + 2, t) * (1 - smooth(tK, tK + 2, t)));
  const seisoo = tr < tI + 0.2;
  const T = { tila: 'ihanne', hiut: { ...virta(S, t, { lepo: 0.24 }) }, kajo: lam, perheT: { lumi: 1, halki: { aiti: 0.42 } }, hanLumi: smooth(c('harmonia_vaihto_029'), tK, t), hahmot: [], lisat: [istuja(tr, a, { dx: -0.24 * oj })] };
  const pi = paikka('sisko'), kx = P.x - 0.1;
  const kam = reitti([[tP, { x: kx - 0.5, y: 1.75, z: -6.6, f: 0.37, sy: -0.02, kohd: 4.9, aukko: 10 }], [c('fraasi_alku_021'), { x: kx, y: 1.62, z: -4.7, f: 0.37, sy: 0.0, kohd: 3.0, aukko: 12 }], [c('fraasi_alku_022') + 1.0, { x: kx + 0.35, y: 1.60, z: -3.9, f: 0.37, sy: 0.02, kohd: 2.2, aukko: 13 }], [c('fraasi_alku_024'), { x: kx + 0.05, y: 1.60, z: -4.0, f: 0.37, sy: 0.02, kohd: 2.3, aukko: 13 }],
    [tK, { x: kx + 0.55, y: 1.52, z: -3.6, f: 0.37, sy: 0.02, kohd: 1.9, aukko: 14 }], [c('cresc_aalto_011'), { x: pi[0] + 0.24, y: pi[1] + 0.42, z: pi[2] - 1.35, f: 0.37, sy: 0.02, kohd: 1.35, aukko: 16 }], [c('harmonia_vaihto_032') + 0.2, { x: pi[0] + 0.22, y: pi[1] + 0.40, z: pi[2] - 1.28, f: 0.37, sy: 0.02, kohd: 1.28, aukko: 16 }]], t);
  return { maailma: pihaMaailma(T), kam };
}
// kämmen siskon käden päälle: pöydän pinta on vaakapinta rigin yksiköissä
let koskeA = null; function KOSKE() { if (koskeA) return koskeA; const h = HAN(), s = paikka('sisko'), yks = IPIT / 7.5, tx = (h.x - (s[0] + 0.13)) / yks, ty = (s[1] + 0.085 - h.y) / yks; koskeA = { ...TOIMINNOT.kammenPintaan(1, [Math.min(tx, 1.9), ty], { normaali: 'pysty', pohja: { ...ASENNOT.laulaa, s1: 16, s2: 22, kaula: 26, paa: 18 } }), istuinLaji: 'ei', kallistus: 0 }; return koskeA; }

let halkMaa = null, halkTalo = null;
export function k06(S, t, tr) {
  const c = (i) => S.cue(i).aika, tS = c('sisaantulo_001'), d = t - tS, tA = c('fermaatti_007'), tM = c('aksentti_A_014');
  const ikT = ['aksentti_B_040', 'aksentti_B_041', 'aksentti_B_043', 'aksentti_B_045'].map(c), ik = ikT.map((x) => sammuu(t, x, 0.3)), ly = sammuu(t, c('aksentti_B_046'), 0.45), ikJ = [ik[0], ik[1], ik[2], ik[3]];
  const vaihto = tS + 1.5;    // lumipilvi peittää nousun: istuva -> seisova
  const X0 = P.x + 1.95, Z0 = P.z - 0.75, pol = [[tS, X0 - 0.5, Z0], [tA - 0.8, X0 - 0.5, Z0], [tA + 0.8, X0 - 0.05, Z0 - 0.05], [tM, X0 - 0.05, Z0 - 0.05], [tM + 6.6, X0 - 8.6, Z0 - 2.2]], q = kulje(pol, tr);
  const kasiin = { ...TOIMINNOT.kammenet(1), paa: 26, kaula: 22, ilme: 'orpo' }, katselee = { ...ASENNOT.seisoo, paa: 0, ilme: 'ihmetys' };
  let a = ase(tr, [[0, { ...ASENNOT.seisoo, s1: -12, ilme: 'ihmetys' }], [tA + 0.6, kasiin, 1.8], [c('aksentti_A_008') - 0.5, katselee, 1.5], [c('aksentti_B_040') - 0.3, { ...ASENNOT.seisoo, paa: -8, ilme: 'orpo' }, 1.2]]);
  if (q.k > 0) a = sekoitaAsento(a, tr < tM ? kavely(-q.matka / 1.06) : { ...kavely(q.matka / 1.12), s1: 14, paa: 14 }, q.k);
  const tt = [c('aksentti_A_008'), c('aksentti_A_010'), c('aksentti_A_013')], kas = (x, n = 1.3) => (t < x ? 0 : 1 - Math.exp(-(t - x) / (n / 3)));
  const poytaH = kas(tt[0]), perheH = kas(tt[1]), maaH = kas(tt[2], 2);
  halkMaa ||= M.halkeamat(7, 9, { x: 0, y: 0, pituus: 0.55 }); halkTalo ||= M.halkeamat(19, 4, { x: 0.52, y: 0.80, pituus: 0.55, kulma: -Math.PI / 2, levitys: 2.2 });
  const pilvi = Math.exp(-(((t - tS - 1.45) / 0.55) ** 2)) * smooth(0, 0.35, d), W = VALOT.ihanne, Vt = { ...VALOT.ihanne, ymp: ker(W.ymp, 0.62), yla: ker(W.yla, 0.62), ala: ker(lin('#5F6FA8'), 0.42), keski: ker(W.keski, 0.36), tyla: ker(W.tyla, 0.35), sumuV: ker(W.sumuV, 0.45), lamppuV: ker(lin('#9FB8F0'), 0.25) };
  const V = sekoitaValo(W, Vt, 0.45 * smooth(tS, tS + 3, t) + 0.55 * smooth(ikT[0], c('aksentti_B_046') + 1.5, t));
  const kk = (n, w, h, k, piirto) => k > 0.002 && elava(n, w, h, Math.round(k * 50), piirto);
  const lisat = [...sirpaleet(d)];
  if (tr < vaihto) lisat.push(istuja(tr, sekoitaAsento(KOSKE(), { ...istuva({ paa: -4, kaula: 4, s1: -8 }), ilme: 'ihmetys' }, smoother(tS + 0.12, tS + 0.9, tr)), { dx: -0.24 + 0.3 * smoother(tS + 0.12, tS + 1.0, tr) }));
  if (poytaH > 0) lisat.push({ l: 'kuva', kuva: kk('hP', 1400, 620, poytaH, (x, w, h) => { M.poyta(x, w, h); x.globalCompositeOperation = 'source-in'; x.fillStyle = 'rgba(0,0,0,0)'; x.fillRect(0, 0, w, h); x.globalCompositeOperation = 'source-over'; x.save(); x.beginPath(); x.rect(w * 0.03, h * 0.13, w * 0.94, h * 0.58); x.clip(); M.piirraHalkeamat(x, M.halkeamat(31, 8, { x: 0.55, y: 0.09, pituus: 0.6 }), poytaH, w, w, 4.5, '#38405A'); x.restore(); }), x: P.x, y: py - 0.06, z: P.z - 0.001, w: P.w, h: 1.1 });
  if (maaH > 0) lisat.push({ l: 'maa', z: 10.5, rect: [P.x - 9, P.z - 6.5, P.x + 6, P.z + 5.5], kuva: kk('hM', 2400, 1920, maaH, (x, w, h) => { x.save(); x.translate(w * 0.6, h * 0.46); M.piirraHalkeamat(x, halkMaa, maaH, w, h, 9, '#1D2C4E', '#FFFFFF', 0.6); x.restore(); }), sumuK: 0.8 },
    { l: 'kuva', kuva: kk('hT', 1200, 1143, maaH, (x, w, h) => { x.save(); x.beginPath(); x.rect(w * 0.1, h * 0.5, w * 0.6, h * 0.3); x.clip(); M.piirraHalkeamat(x, halkTalo, maaH, w, h, 5, '#0A0D16', '#9FB4DC', 0.7); x.restore(); }), x: PIHA.talo.x, y: PIHA.talo.y, z: PIHA.talo.z - 0.02, w: PIHA.talo.w, h: PIHA.talo.h });
  if (pilvi > 0.01) for (const [dx, dy, r, k] of [[1.20, 0.75, 0.75, 1], [1.40, 0.25, 0.65, 1], [1.20, 1.25, 0.60, 0.95], [0.4, 0.7, 0.7, 0.4], [-0.3, 1.1, 0.5, 0.3], [1.55, -0.30, 0.8, 1], [1.75, 0.85, 0.8, 1]]) lisat.push({ l: 'kehra', x: P.x + dx, y: py + dy + d * 0.25, z: P.z - 1.0, r: r * (0.7 + 0.35 * d), v: [0.30, 0.37, 0.60, 0.98 * k * pilvi], pot: 0.9, lisa: 0 });
  const T = { tila: 'ihanne', valo: V, hiut: virta(S, t, { myrsky: 1.2 }), ikkunat: ikJ, lyhty: ly, kajo: 0.9, lamppu: 1, perheT: { lumi: 1 - smooth(tS, tS + 0.4, t), poissa: d > 0 ? ['sisko'] : [], halki: { aiti: Math.max(0.42, perheH), isa: perheH } }, hahmot: tr >= vaihto ? [hahmo('kull', tr, { x: q.x, z: q.z, y: maaY(q.x, q.z) - 0.03, asento: a, suunta: tr < tM ? -1 : -1 })] : [], lisat: [...lisat, ...jaljet(pol.slice(3), tr)] };
  const pi = paikka('sisko'), iv = Math.exp(-Math.max(0, d) / 0.5) * smooth(0, 0.08, d);
  const kam = reitti([[tS, { x: pi[0] + 0.22, y: pi[1] + 0.40, z: pi[2] - 1.28, f: 0.37, sy: 0.02, kohd: 1.28, aukko: 16 }], [tS + 3.4, { x: P.x + 0.4, y: 1.75, z: -6.2, f: 0.37, sy: 0.0, kohd: 4.4, aukko: 10 }], [tA + 3, { x: P.x + 0.95, y: 1.6, z: -5.6, f: 0.37, sy: 0.0, kohd: 3.4, aukko: 12 }], [c('aksentti_A_008') - 1, { x: P.x + 0.5, y: 1.65, z: -5.4, f: 0.37, sy: 0, kohd: 3.7, aukko: 11 }], [c('aksentti_A_010') + 1, { x: P.x + 0.1, y: 1.65, z: -5.2, f: 0.37, sy: 0, kohd: 3.5, aukko: 11 }],
    [ikT[0] - 0.4, { x: 1.7, y: 2.1, z: -9.8, f: 0.37, sy: -0.03, kohd: 10, aukko: 6 }], [c('aksentti_B_046') + 1, { x: 1.7, y: 2.1, z: -10.1, f: 0.37, sy: -0.03, kohd: 9, aukko: 6 }], [tM, { x: 1.6, y: 2.3, z: -10.4, f: 0.37, sy: 0.02, kohd: 8.5, aukko: 6 }], [c('harmonia_vaihto_039') + 0.2, { x: -2.6, y: 2.0, z: -10.0, f: 0.37, sy: 0.0, kohd: 6.4, aukko: 9 }]], t);
  kam.x += iv * 0.02 * Math.sin(d * 40);
  return { maailma: pihaMaailma(T), kam };
}

// --- K14 kesä: sama piha, sama sommittelu; perhe elää ---------------------------------------------------------------
export const HIUT14 = (S, t) => virta(S, t, { lepo: 0.55, aani: 0.4, kierto: 0.8, vajoama: 0.45 });
const VIHR = lin('#A6E878');
export const KESAVALO = (v) => ({ ymp: VALOT.kesa.ymp.map((x) => x + 0.45 * v), yla: VALOT.kesa.yla.map((x) => x + 0.35 * v) });   // valo avautuu: sama nousu pallon läpi (K13) ja pihassa (K14)
export const HAN14 = { x: -0.6, z: -3.6, asento: { ...ASENNOT.seisoo, paa: -10, ilme: 'ihmetys' } };
// tulee pöydän taakse oikealta ja istuutuu (ei ilmesty)
const tuleePoytaan = (tr, tI) => { const u = smoother(tI - 1.6, tI - 0.05, tr), v = smooth(tI - 1.6, tI - 1.2, tr) * (1 - smooth(tI - 0.5, tI - 0.05, tr)); return sekoitaAsento(sekoitaAsento({ ...ASENNOT.seisoo, paa: 10 }, { ...kavely(1.9 * u / 1.06), paa: 6 }, v), istuva({ paa: 0, kaula: 10, ilme: 'lepo', kaanto: 0.66 }), smoother(tI - 0.2, tI + 0.8, tr)); };
export function k14(S, t, tr) {
  const c = (i) => S.cue(i).aika, t0 = c('aksentti_A_039'), tW = c('fraasi_alku_094'), tA = c('aksentti_A_040'), tG = c('subito_f_019'), tI = c('aksentti_B_133'), tL = c('harmonia_vaihto_085'), t1 = c('subito_f_020');
  const pol = [[t0 - 1, -0.6, -3.6], [tW - 0.2, -0.6, -3.6], [tI - 1.2, P.x + 1.75, P.z - 0.35], [t1 + 2, P.x + 1.75, P.z - 0.35]], q = kulje(pol, tr), isku = S.pehmea('jouset_pizz', 0.05, 0.6)(t);
  let a = ase(tr, [[0, { ...ASENNOT.seisoo, paa: -10, ilme: 'ihmetys' }], [c('fraasi_alku_093'), { ...TOIMINNOT.kammen(1), ilme: 'lepo' }, 1.6], [tW - 1.4, { ...ASENNOT.seisoo, paa: 2 }, 1.2]]); a = sekoitaAsento(a, { ...kavely(q.matka / 1.06), paa: 0 }, q.k);
  const kaanto = 0.85 * smoother(tA - 0.15, tA + 1.3, t), istuu = tr > tI - 1.6, vih = smooth(tG, tG + 1.4, t), val = Math.exp(-Math.max(0, t - t0) / 1.0);
  const V0 = VALOT.kesa, V = { ...V0, ...KESAVALO(val) };
  const ai = paikka('aiti'), T = { tila: 'kesa', valo: V, ikkunat: [0, 0, 0, 0], lyhty: 0, hiut: HIUT14(S, t), perheT: { elaa: true, huoju: S.voima(() => 0.9, { massa: 1, kitka: 1 }).paikka(t), kiilto: 0.0, paat: { aiti: kaanto, sisko: 0.5 * smoother(tA + 1.4, tA + 2.8, t) } }, pisteet: [{ p: [ai[0] + 0.1, ai[1] + 0.8, ai[2] - 0.7], v: ker(VIHR, 1.5 * vih), r: 0.9 }],
    hahmot: istuu ? [] : [hahmo('kull', tr, { x: q.x, z: q.z, y: maaY(q.x, q.z) - 0.03, asento: a, suunta: 1, talvi: 0 })], lisat: [...kukat(S, t), ...(istuu ? [istuja(tr, tuleePoytaan(tr, tI), { dx: 1.9 * (1 - smoother(tI - 1.6, tI - 0.05, tr)) })] : []), ].filter(Boolean) };
  const kam = reitti([[t0, ENSI], [c('fraasi_alku_093') + 1.2, { x: 0.15, y: 1.45, z: -7.3, f: 0.37, sy: -0.06, kohd: 3.7, aukko: 10 }], [tW - 1.0, { x: 0.8, y: 1.7, z: -8.6, f: 0.37, sy: -0.03, kohd: 5.6, aukko: 9 }], [tA - 0.4, { x: 2.2, y: 1.7, z: -7.0, f: 0.37, sy: 0.0, kohd: 5.0, aukko: 10 }], [tG + 2.2, { x: ai[0] + 0.45, y: 1.58, z: -4.0, f: 0.37, sy: 0.0, kohd: 2.3, aukko: 13 }], [tL, { x: P.x + 0.15, y: 1.58, z: -4.3, f: 0.37, sy: 0.0, kohd: 2.6, aukko: 12 }], [t1, { x: P.x + 0.12, y: 1.58, z: -3.9, f: 0.37, sy: 0.0, kohd: 2.2, aukko: 13 }]], t);
  if (kam.z > q.z - 0.7 && !istuu) T.hahmot = [];
  return { maailma: pihaMaailma(T), kam };
}
// kukat aukeavat pizzicatoista: jokainen kukka kuuluu yhteen iskuun
let KUK = null; function kukat(S, t) {
  if (!KUK) { const cs = S.cuet('aksentti_B').map((x) => x.aika).filter((x) => x > 396 && x < 415); KUK = Array.from({ length: 42 }, (_, i) => { const u = Math.sin(i * 91.7) * 43758.5, v = Math.sin(i * 37.3) * 24634.6, a = u - Math.floor(u), b = v - Math.floor(v); return { x: -3 + 8.6 * a, z: -6.2 + 3.6 * b, t: cs[i % Math.max(1, cs.length)] + 0.03 * (i % 5), i }; }); }
  return KUK.map((k) => { const d = t - k.t, a = d <= 0 ? 0 : 1 - Math.exp(-d / 0.35) * Math.cos(d * 7); const y = maaY(k.x, k.z), s = 0.10 + 0.22 * a; return { l: 'kuva', kuva: kuva('kukka' + (k.i % 4), 300, 420, (c, w, h) => kukka(c, w, h, k.i % 4)), x: k.x, y: y - 0.02, z: k.z, w: s * 0.714 * (0.4 + 0.6 * a), h: s, til: 0.3 }; });
}
function kukka(c, w, h, i) { c.strokeStyle = '#3F7430'; c.lineWidth = 12; c.beginPath(); c.moveTo(w / 2, h); c.quadraticCurveTo(w * 0.42, h * 0.7, w / 2, h * 0.4); c.stroke(); const v = ['#FFFFFF', '#F6D86A', '#C5B2F2', '#FFFFFF'][i]; for (let k = 0; k < 9; k++) { c.save(); c.translate(w / 2, h * 0.32); c.rotate(k * Math.PI * 2 / 9); c.fillStyle = M.lg(c, 0, 0, 0, -h * 0.24, [[0, M.sek(v, '#B8C890', 0.4)], [1, v]]); c.beginPath(); c.ellipse(0, -h * 0.15, w * 0.085, h * 0.12, 0, 0, 7); c.fill(); c.restore(); } c.fillStyle = '#E9A72F'; c.beginPath(); c.arc(w / 2, h * 0.32, w * 0.11, 0, 7); c.fill(); }
export { istuva, SEIS4 };
