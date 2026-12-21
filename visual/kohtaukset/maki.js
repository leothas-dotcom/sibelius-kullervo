// maki.js – K07 Voima, K08 Joku ravistaa, K10 Kämmen kämmentä vasten (käsikirjoitus v6). Mäki on saman pallon korkein kohta.
import { kuva, elava, lin, ker } from '../pino.js';
import * as M from '../maalaus.js';
import { makiMaailma, makiY, MAKI, VALOT, sekoitaValo, virta, aani, hahmo, reitti, jaljet, kulje, sammuu, syttyy, jousi, smooth, smoother, clamp, lerp } from '../maailmat.js';
import { ASENNOT, TOIMINNOT, sekoitaAsento, kavely, piirraKasi } from '../keho.js';
import { piirraKasvot, ILMEET, sekoita } from '../hahmo.js';
import { ase } from './piha.js';

const H0 = [-0.6, -1.4];
const UHMA = { ...ASENNOT.tuulessa, tuuliEdesta: 0, olat: 0.2, kE: 1, kT: 1, ilme: 'uhma' };   // seisoo ryhdissä molemmilla jaloilla (ei harppauksen keskivaihetta)
const REVO = [0.10, 0.85, 0.50];   // vihreä alareuna, violetti yläosa (shader peilaa kanavat)
let revoV = null; const revoSuunta = (S, t) => { revoV ||= S.voima('jouset_arco', { massa: 1.2, kitka: 0.8 }); return 0.6 + 0.4 * clamp(revoV.vauhti(t) * 1.5); };
export function k07(S, t, tr) {
  const c = (i) => S.cue(i).aika, t0 = c('harmonia_vaihto_039'), tJ = c('tasanne_011'), tN = c('harmonia_vaihto_041'), tV = c('harmonia_vaihto_042'), tH = c('tasanne_ff_001'), tR = c('dim_aalto_013'), tP = c('pudotus_002');
  const pol = [[t0 - 2.5, 4.4, -3.4], [tJ - 0.9, H0[0], H0[1]], [tP + 5, H0[0], H0[1]]], q = kulje(pol, tr);
  const lev = { ...UHMA, ly: 3.98, s1: -3, s2: -8, kaula: -4, paa: -6, vE: [-20, 34, 0], vT: [16, 26, 0] }, isku = tJ + 0.05, nosto = smoother(isku - 0.75, isku - 0.22, tr) * (1 - smoother(isku - 0.16, isku, tr));
  let a = sekoitaAsento(UHMA, { ...kavely(q.matka / 1.06), s1: 12, paa: 12 }, q.k); a = sekoitaAsento(a, lev, smoother(isku - 0.1, isku + 0.7, tr));
  if (nosto > 0) a = sekoitaAsento(a, { ...UHMA, jE: { ...UHMA.jE, x: 0.75, y: 1.05 }, ly: 4.03, s1: -5 }, nosto);
  const hu = smoother(tH - 0.55, tH + 0.15, tr) * (1 - smoother(tR - 0.4, tR + 0.6, tr));
  a = sekoitaAsento(a, { ...UHMA, s1: -8, s2: -16, kaula: -18, paa: -34, vE: [-34, 30, 0], vT: [30, 26, 0], ilme: { ...ILMEET.raivo, huuto: 1, luomiAukko: 0.5 } }, hu); a = sekoitaAsento(a, { ...ASENNOT.seisoo, paa: -24, kaula: -2, ilme: 'ihmetys' }, smoother(tR + 0.4, tR + 2.0, tr));
  const revo = syttyy(t, tV, 1.4) * (1 - 0.35 * smooth(c('tasanne_012'), c('tasanne_012') + 1.5, t) - 0.35 * smooth(c('aksentti_A_015'), c('aksentti_A_015') + 1.5, t)) * sammuu(t, tP, 0.35) * revoSuunta(S, t);
  const d = t - tR, reng = d > 0 ? Math.exp(-d / 3.4) * smooth(0, 0.3, d) : 0, val = sammuu(t, tP, 0.4), W = VALOT.maki;
  const V = { ...W, ymp: ker(W.ymp, 0.55 + 0.45 * val).map((x, i) => x + 0.10 * revo * REVO[i]), yla: ker(W.yla, 0.5 + 0.5 * val).map((x, i) => x + 0.45 * revo * REVO[i]), ala: W.ala.map((x, i) => x * (0.5 + 0.5 * val) + 0.10 * revo * REVO[i]) };
  const isk = t - isku, poly = isk > 0 ? Math.exp(-isk / 0.7) * smooth(0, 0.08, isk) : 0;
  const T = { valo: V, tahdet: 0.6 * (0.4 + 0.6 * val), revo: [...REVO, 0.62 * revo], rengas: [H0[0] + 0.6, 7.4, d * 2.4, 0.9 * reng], hiut: virta(S, t, { kierto: 1.4, myrsky: 1.1 }), hahmot: [hahmo('kull', tr, { x: q.x, z: q.z, y: makiY(q.x, q.z) - 0.03, asento: a, suunta: tr < tJ - 0.4 ? -1 : -1, alhaalta: 0.25 * smooth(tJ, tH, tr) })],
    lisat: [...jaljet(pol, tr), poly > 0.01 && { l: 'kehra', x: H0[0] - 0.3, y: makiY(...H0) + 0.1 + 0.4 * isk, z: H0[1] - 0.1, r: 0.9 + 1.2 * isk, ry: 0.35 + 0.8 * isk, v: [0.6, 0.68, 0.9, 0.8 * poly], pot: 1.4, lisa: 0 }].filter(Boolean) };
  const kam = reitti([[t0, { x: 2.0, y: 1.5, z: -8.2, f: 0.37, sy: -0.02, kohd: 5.2, aukko: 9 }], [c('harmonia_vaihto_040') + 1.0, { x: 0.8, y: 2.6, z: -9.2, f: 0.37, sy: 0.12, kohd: 8.5, aukko: 6 }], [tN + 1.6, { x: 0.2, y: 1.7, z: -8.0, f: 0.37, sy: -0.02, kohd: 6.6, aukko: 7 }], [tH - 0.4, { x: -0.4, y: 0.9, z: -6.4, f: 0.37, sy: -0.22, kohd: 5.0, aukko: 8 }], [tR, { x: -0.5, y: 0.8, z: -6.0, f: 0.37, sy: -0.26, kohd: 4.7, aukko: 7 }], [c('tasanne_012'), { x: -0.2, y: 1.1, z: -8.8, f: 0.37, sy: -0.36, kohd: 8, aukko: 5 }], [tP, { x: 0.0, y: 1.3, z: -9.2, f: 0.37, sy: -0.32, kohd: 8, aukko: 6 }]], t);
  return { maailma: makiMaailma(T), kam };
}

// jättiläiskädet kuulan ympärillä sisältä katsottuna: sama piirros kuin POV:ssa, mittakaavassa pallon seinälle
const jattiKadet = (a, savy = [0.95, 0.92, 1.15]) => { const p = 0.86 * MAKI.sade / M.KADET.r; return { l: 'kuva', kuva: kuva('kadet_taka', M.KADET.w, M.KADET.h, (c) => M.kadet(c, 'taka')), x: 0, y: MAKI.keski[1] + M.KADET.cy * p - M.KADET.h * p, z: 11.45, w: M.KADET.w * p, h: M.KADET.h * p, alfa: a, savy, sumuK: 0.4, vesi: 1.2, til: 0.3 }; };
const jattiKasvot = (a, tr, ilme, nyok = 0.35, silm = 0) => ({ l: 'kuva', kuva: elava('jkasvot', 1500, 1500, `${Math.round(nyok * 60)}|${Math.round(silm * 30)}`, (x, w, h) => { const o = new OffscreenCanvas(w, h), y = o.getContext('2d'); piirraKasvot(y, { x: 750, y: 820, koko: 1150, kaanto: 0.0, nyokkays: nyok, katse: 0.8, ilme }); x.filter = 'saturate(0.25) brightness(1.1) blur(2.5px)'; x.drawImage(o, 0, 0); x.filter = 'none'; }), x: 0.0, y: -2.7, z: 11.42, w: 24, h: 24, alfa: a, savy: [0.40, 0.52, 0.95], omavalo: 0.55, havi: [1.5, 6.5, 0, 1], sumuK: 0.1, vesi: 2.2, til: 0 });
export const VALO8 = { ...VALOT.maki, ymp: ker(VALOT.maki.ymp, 0.80), yla: ker(VALOT.maki.yla, 0.75), ala: ker(VALOT.maki.ala, 0.70) };
export const taivaalla = (sor, kas, tr) => [sor > 0.004 && jattiKadet(sor), kas > 0.004 && jattiKasvot(kas, tr, { ...ILMEET.orpo, katseX: 0, luomiAukko: 0.85, katseY: 0.35, kallistus: 0 }, 0.30)].filter(Boolean);   // samat kädet ja kasvot K08:ssa ja K09:n alussa
const POLVI = { ...ASENNOT.polvillaan, jE: { ...ASENNOT.polvillaan.jE, y: 0.5 }, jT: { ...ASENNOT.polvillaan.jT, y: 0.5 } };   // mäen kaarella nilkat alempana, kengät maassa
export function k08(S, t, tr) {
  const c = (i) => S.cue(i).aika, t0 = c('pudotus_002'), k1 = c('subito_f_006'), k2 = c('subito_f_007'), k3 = c('aksentti_A_021'), k4 = c('aksentti_A_022'), k5 = c('aksentti_A_023'), tS = c('aksentti_A_025'), tF = c('fermaatti_012'), tU = c('cresc_kaari_004');
  const hei = (x, A, f = 0.42, tau = 1.6) => A * jousi(t - x + 0.03, f, tau);
  const kall = hei(k1, 0.34) + hei(k2, -0.16) + hei(k3, 0.27) + hei(k4, -0.20) + hei(k5, 0.15) , sivu = 1.6 * kall;
  const tas = Math.min(1, Math.abs(kall) * 5), alas = c('dim_aalto_015');
  let a = sekoitaAsento({ ...ASENNOT.seisoo, paa: -20, ilme: 'ihmetys' }, TOIMINNOT.tasapaino(1, { kallistus: clamp(kall * 4, -1, 1) }), tr < alas ? smoother(k1, k1 + 0.5, tr) * tas : 0);
  a = sekoitaAsento(a, { ...POLVI, ilme: 'orpo' }, smoother(alas, alas + 1.3, tr)); a = sekoitaAsento(a, { ...POLVI, paa: -6, kaula: 2, ilme: 'tyhja' }, smoother(c('dim_aalto_016') - 0.2, c('dim_aalto_016') + 1.0, tr)); a = sekoitaAsento(a, { ...POLVI, paa: -36, kaula: -14, s2: -4, ilme: 'ihmetys' }, smoother(tS + 0.2, tS + 1.8, tr));
  const ote = [k1, k2, k3, k4, k5].reduce((s, k, i) => Math.max(s, [0.34, 0.42, 0.52, 0.58, 0.64][i] * smooth(k - 0.12, k + 0.25, t) * Math.exp(-Math.max(0, t - k - 0.3) / 1.9)), 0), sor = Math.max(ote, 0.75 * syttyy(t, tS, 0.8)), kas = 0.72 * smooth(tF - 0.5, tF + 1.4, t), W = VALOT.maki, V = VALO8;
  const T = { valo: V, tahdet: 0.4 * (1 - kas), heil: kall * 1.6, hiut: virta(S, t, { myrsky: 1.5, tuuli: 0 }), hahmot: [hahmo('kull', tr, { x: H0[0], z: H0[1], y: makiY(...H0) - 0.03, asento: a, suunta: -1, kier: -kall * 0.35, kesk: [H0[0], makiY(...H0)] })], lisat: [...jaljet([[0, 2.2, -2.5], [1, H0[0], H0[1]]], t), ...taivaalla(sor, kas, tr)].filter(Boolean) };
  const nousu = smoother(tU - 0.2, tU + 2.4, t);
  const kam = reitti([[t0, { x: 0.0, y: 1.3, z: -9.2, f: 0.37, sy: -0.32, kohd: 8, aukko: 6 }], [k1, { x: -0.2, y: 1.2, z: -7.6, f: 0.37, sy: -0.22, kohd: 6.2, aukko: 7 }], [alas, { x: -0.3, y: 1.1, z: -6.4, f: 0.37, sy: -0.16, kohd: 5.0, aukko: 8 }], [c('dim_aalto_016'), { x: -0.8, y: 0.9, z: -5.0, f: 0.37, sy: -0.14, kohd: 3.6, aukko: 9 }], [k5 + 1.5, { x: -0.6, y: 0.9, z: -6.2, f: 0.37, sy: -0.24, kohd: 5, aukko: 8 }], [tF - 0.4, { x: 0.0, y: 1.0, z: -9.0, f: 0.37, sy: -0.42, kohd: 9, aukko: 5 }], [tU, { x: 0.0, y: 1.2, z: -9.6, f: 0.37, sy: -0.42, kohd: 10, aukko: 5 }]], t);
  kam.kall = kall; kam.x += sivu * 0.4;
  return { maailma: makiMaailma(T), kam };
}

// --- K10 kämmen kämmentä vasten: pieni käsi sisältä, sama käsi valtavana ulkoa, välissä lasi (kaari sivusta) ---------
const LX = 1.05;   // lasin pinta hänen edessään (x)
export function k10(S, t, tr) {
  const c = (i) => S.cue(i).aika, t0 = c('cresc_kaari_005'), f19 = c('fermaatti_019'), f20 = c('fermaatti_020'), f21 = c('fermaatti_021'), f22 = c('fermaatti_022'), f23 = c('fermaatti_023'), tL = c('aksentti_A_032'), t1 = c('dim_aalto_025');
  const X = LX - 0.40, Z = -2.2, y0 = makiY(X, Z) - 0.03, yk = 1.8 / 7.5, kohde = [(LX - X) / yk - 0.05, 5.35];
  const p1 = Math.exp(-(((t - f21 - 0.5) / 0.9) ** 2)), p2 = Math.exp(-(((t - f22 - 0.5) / 0.9) ** 2)), p3 = smooth(f23 - 0.3, f23 + 1.0, t) * (1 - smooth(tL, tL + 0.3, t));
  const pohj = { ...ASENNOT.seisoo, paa: -14, kaula: 2, s1: 2 + 7 * p1 + 6 * p3, ilme: 'orpo' }, kos = { ...TOIMINNOT.kammenPintaan(1, kohde, { normaali: 'vaaka', pohja: pohj }), ilme: p1 + p3 > 0.5 ? 'paatos' : 'orpo' };
  let a = sekoitaAsento({ ...ASENNOT.seisoo, paa: -12, ilme: 'orpo' }, kos, smoother(f19 - 1.3, f19 + 0.05, tr)); a = sekoitaAsento(a, { ...ASENNOT.seisoo, s2: 12, kaula: 18, paa: 30, ilme: 'suru' }, smoother(tL, tL + 0.7, tr));
  const e = S.pehmea('orkesteri_aanekkyys', 0.3, 1.2)(t), val = smooth(c('cresc_aalto_027'), c('cresc_aalto_027') + 3, t) * (0.35 + 0.35 * smooth(c('korkea_sisaan_009'), f23, t) + 0.6 * e) * (1 - smooth(tL, tL + 0.35, t)), P = [LX, y0 + 5.35 * yk + 0.06, Z];
  const tule = smoother(f20 - 2.4, f20 + 0.1, tr), pois = smoother(tL + 0.1, tL + 1.2, tr), HK = 1500, jm = 6.4;     // jättikäden kuva 1500 px = 6,4 m
  const iso = elava('jkasi', HK, HK, Math.round(tr * 30), (x) => { piirraKasi(x, { ranne: [HK * 0.30, HK * 0.86], suunta: [-0.10, -0.995], H: 1050, peili: -1, muoto: 4.6, kierto: 62 }); });
  const paino = 0.05 * p2 + 0.09 * p3, jx = LX + 0.02 + lerp(3.6, 0, tule) + 2.2 * pois - paino;
  const vare = (x0, n) => { const d = t - x0; return d <= 0 ? [] : Array.from({ length: n }, (_, i) => { const r = Math.max(0, d * 0.75 - i * 0.35), v = 0.22 * Math.exp(-d / 2.4) * smooth(0, 0.3, r); return v > 0.004 && { l: 'kuva', kuva: kuva('vare', 512, 512, vareKuva), x: LX + 0.02, y: P[1] - r, z: Z - 0.05, w: r * 0.30, h: 2 * r, omavalo: 1, lisaava: true, savy: [0.6 * v, 0.8 * v, 1.1 * v], sumuK: 0 }; }).filter(Boolean); };
  const W = VALOT.maki, V = { ...W, ymp: ker(W.ymp, 0.60), yla: ker(W.yla, 0.5), ala: ker(W.ala, 0.6) };
  const T = { valo: V, tahdet: 0.5, hiut: virta(S, t, { lepo: 0.12, tuuli: 0 }), pisteet: [{ p: [P[0] - 0.12, P[1], P[2] - 0.35], v: ker(lin('#FFE2B0'), 2.0 * val), r: 1.2 }],
    hahmot: [hahmo('kull', tr, { x: X, z: Z, y: y0, asento: a, suunta: 1 })],
    lisat: [{ l: 'kuva', kuva: kuva('lasikaari', 700, 2000, lasikaari), x: LX + 0.62, y: -2.6, z: Z + 0.02, w: 2.9, h: 8.3, omavalo: 1, lisaava: true, savy: ker([0.45, 0.6, 0.95], 0.32 + 0.35 * val + 0.3 * smooth(t0, t0 + 1.5, t) * (1 - val)), sumuK: 0 },
      tule > 0 && { l: 'kuva', kuva: iso, x: jx + jm * 0.5 - 1.32, y: P[1] - jm * (1 - 0.60), z: Z + 0.05, w: jm, h: jm, savy: [0.62, 0.66, 0.86], alfa: 0.92 * smooth(0, 0.3, tule), sumuK: 0, vesi: 0.8 },
      { l: 'kehra', x: P[0], y: P[1], z: Z - 0.08, r: 1.0 + 0.7 * val, v: [...ker(lin('#FFE0A8'), 0.6 * val), 0.6 * val], pot: 2.8 }, { l: 'kehra', x: P[0], y: P[1], z: Z - 0.09, r: 0.22, v: [1.4 * val, 1.3 * val, 1.1 * val, val], pot: 1.6 }, ...vare(f19, 1), ...vare(f20, 2), ...vare(f21, 1), ...vare(f22, 2), ...vare(c('tasanne_014'), 4), ...vare(f23, 3)].filter(Boolean) };
  const kam = reitti([[t0, { x: 0.5, y: 1.15, z: -5.6, f: 0.37, sy: 0.0, kohd: 3.4, aukko: 10 }], [f20, { x: 0.95, y: 1.35, z: -6.1, f: 0.37, sy: -0.02, kohd: 3.9, aukko: 9 }], [f22, { x: 1.05, y: 1.45, z: -5.5, f: 0.37, sy: -0.02, kohd: 3.3, aukko: 10 }], [f23, { x: 1.0, y: 1.30, z: -4.7, f: 0.37, sy: 0.0, kohd: 2.5, aukko: 12 }], [tL, { x: 1.0, y: 1.30, z: -4.5, f: 0.37, sy: 0.0, kohd: 2.3, aukko: 12 }], [t1 + 0.1, { x: 0.8, y: 0.75, z: -4.3, f: 0.37, sy: 0.30, kohd: 2.3, aukko: 12 }]], t);
  return { maailma: makiMaailma(T), kam };
}
function lasikaari(c, w, h) { for (const [L, a] of [[60, 0.10], [22, 0.22], [5, 0.9]]) { c.strokeStyle = `rgba(255,255,255,${a})`; c.lineWidth = L; c.beginPath(); c.moveTo(w * 0.62, 0); c.bezierCurveTo(w * 0.20, h * 0.22, w * 0.20, h * 0.60, w * 0.52, h); c.stroke(); } }
function vareKuva(c, w, h) { const g = c.createRadialGradient(w / 2, h / 2, w * 0.34, w / 2, h / 2, w * 0.5); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(0.72, 'rgba(255,255,255,0.9)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, w, h); }
export { jattiKadet, jattiKasvot };
