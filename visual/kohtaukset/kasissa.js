// kasissa.js – pallo hänen käsissään (oma näkökulma, POV) ja matkat tasojen välillä: K02, K09, K15, K17, K18, K19, K21 (käsikirjoitus v6).
import { kuva, elava, lin, ker } from '../pino.js';
import * as M from '../maalaus.js';
import { pihaMaailma, PIHA, PIHA_SISUS, VALOT, sekoitaValo, virta, rav, aani, hahmo, maaY, reitti, kuulaEsine, jaljet, kulje, sammuu, syttyy, jousi, smooth, smoother, clamp, lerp } from '../maailmat.js';
import { ASENNOT, TOIMINNOT, sekoitaAsento, kavely } from '../keho.js';
import { PORRAS, RK, ENSI, HAN3, HIUT14, ase, istuja, istuva } from './piha.js';
import { makiMaailma, MAKI, MAKI_SISUS, makiY, perhe, sade, metsaMaailma, METSA_MAA, neste } from '../maailmat.js';
import { jaaMaailma, JAA, JAA_SISUS } from './jaa.js';
import { ILMEET } from '../hahmo.js';
import { taivaalla, VALO8 } from './maki.js';

export const RP = 0.075;                       // pallon säde käsissä (m)
const K = M.KADET, PX = RP / K.r;
// pallo käsissä: yksi jäykkä kappale (sormet takana, kuula, jalusta, peukalot edessä)
export function kasissa(Q, kall, sis, o = {}) {
  const { x, y, z } = Q, w = K.w * PX, h = K.h * PX, x0 = x, y0 = y + (K.cy * PX) - h, kesk = [x, y], et = o.etuZ ?? 0.05, D = o.D ?? 0.42, sk = Math.max(0.05, (D - et)) / D, pur = Math.round((o.puristus || 0) * 20) / 20;
  const kasi = (osa) => (pur ? elava('kadet_' + osa + 'P', K.w, K.h, pur, (c) => M.kadet(c, osa, { puristus: pur })) : kuva('kadet_' + osa, K.w, K.h, (c) => M.kadet(c, osa)));
  return [
    { l: 'kuva', kuva: kasi('taka'), x: x0, y: y0, z: z + 0.012, w, h, kier: kall, kesk, til: 0.25, savy: o.savy, sumuK: 0 },
    { l: 'kuva', kuva: kuva('jalusta', 1120, 420, M.jalusta), x, y: y - RP * 1.42, z: z + 0.004, w: RP * 1.87, h: RP * 0.70, kier: kall, kesk, til: 0.2, sumuK: 0 },
    { l: 'kuula', x, y, z, r: RP, kall, katso: o.katso, sisus: sis, saro: o.saro, saroK: o.saroK, envY: [0.05, 0.07, 0.13], envA: [0.10, 0.07, 0.05], heijastus: o.heijastus ?? 0.9 },
    o.paalle && { l: 'kuva', kuva: o.paalle, x, y: y - RP, z: z - 0.002, w: 2 * RP, h: 2 * RP, kier: kall, kesk, omavalo: 0.75, sumuK: 0 },
    { l: 'kehra', x, y, z: z + 0.02, r: RP * 2.8, v: [...ker(lin('#FFC070'), 0.35 * (o.hehku ?? 1)), 0.35 * (o.hehku ?? 1)], pot: 2.2 },
    { l: 'kuva', kuva: kasi('etu'), x: x0, y: y + (K.cy * PX - h) * sk, z: z - et, w: w * sk, h: h * sk, kier: kall, kesk, til: 0.25, savy: o.savy, alfa: o.etuA ?? 1, sumuK: 0 },
  ].filter(Boolean);
}
// ravistuksen liike: kädet heiluttavat palloa (vaimeneva jousi, pieni ennakko vastasuuntaan)
export function ravistus(lista, t) { let kall = 0, dx = 0, dy = 0; for (const [a, v] of lista) { const d = t - a + 0.12; if (d <= 0 || d > 4) continue; const n = smooth(0, 0.18, d), e = Math.exp(-d / 0.42); kall += 0.26 * v * n * e * Math.sin(2 * Math.PI * 2.6 * d); dx += 0.013 * v * n * e * Math.sin(2 * Math.PI * 2.6 * d + 0.7); dy += 0.010 * v * n * e * Math.sin(2 * Math.PI * 3.4 * d + 1.1); } return { kall, dx, dy }; }
const s0 = RP / PIHA.sade;
// ulkokamera, joka vastaa sisämaailman kameraa kk (kuula Q:ssa, ei kallistusta)
export const ulkoKam = (Q, kk, s = s0, keski = PIHA.keski) => ({ ...kk, x: Q.x + s * (kk.x - keski[0]), y: Q.y + s * (kk.y - keski[1]), z: Q.z + s * (kk.z - keski[2]), kohd: (kk.kohd ?? 8) * s });
const logi = (a, b, u) => Math.exp(lerp(Math.log(a), Math.log(b), u));
// ajo kohti lasia ja läpi: u 0..1 logaritmisessa etäisyydessä
export function lasiin(kam0, kam1, Q, u) { const D0 = Q.z - kam0.z, D1 = Q.z - kam1.z, D = logi(D0, D1, u), v = (D0 - D) / (D0 - D1), o = {}; for (const n of ['x', 'y', 'f', 'sx', 'sy', 'aukko', 'kall']) o[n] = lerp(kam0[n] || 0, kam1[n] || 0, n === 'x' || n === 'y' ? v : smooth(0, 1, v)); o.z = Q.z - D; o.kohd = logi(kam0.kohd, kam1.kohd, u); return o; }

const Q2 = { x: -2.35, y: 1.02, z: 2.15 };
export function k02(S, t, tr) {
  const c = (i) => S.cue(i).aika, t0 = c('aksentti_A_002'), tK = c('harmonia_vaihto_006'), tR = c('cresc_aalto_004'), tM = c('fermaatti_001'), t1 = c('fraasi_alku_007');
  const R = ravistus([[tR, 0.75]], t), nousu = 1 - smoother(t0 - 0.5, t0 + 1.3, t), kal = 0.17 * smoother(tK - 0.6, tK + 0.5, t) * (1 - smoother(tR - 0.35, tR + 0.1, t));
  const Q = { x: Q2.x + R.dx, y: Q2.y + R.dy - 0.17 * nousu, z: Q2.z }, kall = R.kall - kal * 0.8;
  const u = smooth(tM - 0.25, t1 + 0.35, t) , uu = clamp((t - (tM - 0.25)) / (t1 - (tM - 0.25))); const e = uu * uu * (1.5 - 0.5 * uu);
  const kam0 = { x: Q2.x, y: Q2.y + 0.012, z: Q2.z - lerp(0.44, 0.36, smooth(t0, tM, t)), f: 0.37, sx: 0, sy: 0.05, kohd: 0.42, aukko: 26 }, kam = lasiin(kam0, ulkoKam(Q2, ENSI), Q2, e);
  const D = Q2.z - kam.z, sis = PIHA_SISUS({ tila: 'ihanne', hiut: virta(S, t), kajo: 1.0, perheT: { lumi: 0.75 }, hahmot: t > tM ? [hahmo('kull', tr, { x: HAN3[0], z: HAN3[1], y: maaY(...HAN3) - 0.03, asento: ASENNOT.seisoo, suunta: 1, alfa: smooth(tM + 0.1, tM + 0.7, t) })] : [] });
  const T = { tila: 'autio', ikkunat: [0, 0, 0, 0], lyhty: 0, eiPoytaa: true, valo: { ...VALOT.autio, ymp: ker(VALOT.autio.ymp, 0.75) }, pisteet: [{ p: [Q.x, Q.y, Q.z - 0.08], v: ker(lin('#FFC68A'), 0.95), r: 0.16 }], linssi: [0, 0, 0, 0],
    lisat: [...kasissa(Q, kall, sis, { katso: [kal * 0.9 + R.dx * 4, 0.02], D: Math.max(D, 0.08), etuA: smooth(0.075, 0.13, D), hehku: smooth(0.08, 0.3, D) }), ...hihaHiutaleet(S, t, c('harmonia_vaihto_007'), Q)] };
  return { maailma: pihaMaailma(T), kam };
}
// muutama hiutale putoaa hihalle, vaikka ulkona ei sada (ravistajan seuraus)
function hihaHiutaleet(S, t, t0, Q) { const out = []; for (let i = 0; i < 9; i++) { const d = t - t0 + 0.55 - i * 0.11; if (d <= 0) continue; const xx = Q.x + (i % 2 ? 1 : -1) * (0.055 + 0.012 * ((i * 7) % 5)), alas = Q.y - 0.115 - 0.004 * (i % 3), y = Math.max(alas, Q.y + 0.16 - 0.24 * d); out.push({ l: 'kehra', x: xx + 0.006 * Math.sin(d * 4 + i), y, z: Q.z - 0.055, r: 0.0021 + 0.0008 * (i % 3), v: [0.8, 0.86, 1.0, 0.65 * smooth(0, 0.2, d)], pot: 1.1, lisa: 0 }); } return out; }

// ------------------------------------------------------------------------------------------------------------------
// TASOMATKA: loputon loitontuminen. u 0..1 = kuulan pinnalta (portaalla) saman maailman omaan lasiin.
// ------------------------------------------------------------------------------------------------------------------
export const GP = () => [PORRAS[0], maaY(PORRAS[0], PORRAS[2]) - 0.02 + RK * 1.34, PORRAS[2]];
export function tasoKam(u, G = GP(), r = RK, keski = PIHA.keski, sade = PIHA.sade, w0 = 0.70) { const D = r * Math.pow(sade / r, u), w = smooth(w0, 1, u), z = lerp(G[2], keski[2], w) - D; return { x: lerp(G[0], keski[0], w) + 0.30 * Math.sin(Math.PI * clamp(u / 0.98)) ** 2, y: lerp(G[1], keski[1], w) + 0.42 * Math.sin(Math.PI * clamp(u)) ** 2, z, f: 0.37, sx: 0, sy: 0, kohd: D, aukko: lerp(12, 8, u) }; }
// aika -> u: hidas kuvassa, jossa hän istuu pallon vieressä (u ~ 0,70), nopea lasin läpi
const TAU = (() => { const n = 400, a = [0]; for (let i = 1; i <= n; i++) { const u = (i - 0.5) / n; a.push(a[i - 1] + 1 / (1 - 0.86 * Math.exp(-(((u - 0.70) / 0.13) ** 2)))); } return a.map((x) => x / a[n]); })();
export const uAjasta = (tau) => { tau = clamp(tau); let a = 0, b = 400; while (b - a > 1) { const m = (a + b) >> 1; if (TAU[m] <= tau) a = m; else b = m; } return (a + (tau - TAU[a]) / (TAU[b] - TAU[a] || 1)) / 400; };
export const istuuPortaalla = (o = {}) => ({ ...TOIMINNOT.kadetPolvilla(1, { pohja: ASENNOT.laulaa }), istuinLaji: 'ei', kallistus: 0, paa: 30, kaula: 30, s1: 12, s2: 18, ...o });
export const ISTUU = { x: PORRAS[0] + 0.80, z: PORRAS[2] + 0.08 };
const SYLI = (y) => [ISTUU.x - 0.40, y + 0.50, ISTUU.z - 0.14];
export function pihaIstuen(nimi, S, t, tr, sis, o = {}) {      // aution talon piha, hän istuu portaan vieressä ja katsoo palloa
  const y = maaY(ISTUU.x, ISTUU.z), G = o.syli ? SYLI(y) : [PORRAS[0], maaY(PORRAS[0], PORRAS[2]) - 0.02, PORRAS[2]];   // syli: pallo hänen käsissään polvien päällä (kaukokuvat)
  return { tila: 'autio', valo: o.valo || { ...VALOT.autio, tahdet: 0.55 }, tahdet: 0.55, ikkunat: [0, 0, 0, 0], lyhty: 0, eiPoytaa: true, hiut: o.hiut ?? null, hiutO: o.hiutO, lumiO: o.lumiO, maaLisa: o.maaLisa,
    hahmot: o.eiHanta ? [] : [hahmo(nimi, tr, { x: ISTUU.x, z: ISTUU.z, y: y - 0.02, asento: o.asento || istuuPortaalla(), suunta: -1, tausta: undefined })],
    pisteet: [{ p: [G[0] + 0.05, G[1] + 0.35, G[2] - 0.35], v: ker(lin('#FFB45C'), 4.0 * (o.hehku ?? 1)), r: 0.95 }],
    lisat: [...kuulaEsine(...G, RK, sis, { hehku: 1.3 * (o.hehku ?? 1), D: o.D, ...(o.kuula || {}) }), { l: 'laikka', z: 10.6, x: PORRAS[0], pz: PORRAS[2] - 0.35, w: 3.4, d: 2.2, v: [...ker(lin('#FFB45C'), 1.0), 0.5 * (o.hehku ?? 1)], pot: 1.8, lisa: 1 }, { l: 'kuva', kuva: kuva('istuin', 900, 420, istuin), x: ISTUU.x + 0.10, y: y - 0.10, z: ISTUU.z + 0.06, w: 1.25, h: 0.50, til: 0.5, havi: [y - 0.09, y + 0.12, 0, 1] }, ...(o.lisat || [])] };
}
function istuin(c, w, h) { c.beginPath(); c.moveTo(0, h); for (let i = 0; i <= 60; i++) { const u = i / 60; c.lineTo(u * w, h * (1 - 0.92 * Math.exp(-(((u - 0.5) / 0.34) ** 4)))); } c.lineTo(w, h); c.closePath(); c.fillStyle = M.lg(c, 0, 0, 0, h, [[0, '#E4ECF8'], [0.3, '#CBD8EE'], [0.8, '#A6B8DA'], [1, '#B4C4E2']]); c.fill(); }   // pyöreä kinos, reunat häipyvät ennen kuvan laitaa

// --- K09 kaanon: seitsemän tasoa, sama ele -------------------------------------------------------------------------
const pihaIstuenD = (T, kam) => { const g = GP(), D = Math.hypot(kam.x - g[0], kam.y - g[1], kam.z - g[2]), f = smooth(2.2 * RK, 8 * RK, D); return { ...T, lisat: T.lisat.map((q) => (q.l === 'kehra' && Math.abs(q.x - g[0]) < 1e-6 && q.r === RK * 5 ? { ...q, v: q.v.map((x) => x * f) } : q)) }; };
const KT = (S) => { const c = (i) => S.cue(i).aika; return [c('taso_askel_062') + 1.0, c('fraasi_alku_051'), c('fraasi_alku_052'), c('fraasi_alku_053'), c('fraasi_alku_054'), c('fraasi_alku_056')]; };
let puuV = null;
export function k09(S, t, tr) {
  const c = (i) => S.cue(i).aika, T9 = KT(S), t0 = c('cresc_kaari_004'), tP = c('aksentti_A_026'), tS = c('aksentti_A_027'), t1 = c('cresc_kaari_005'); puuV ||= S.pehmea('puupuhaltimet', 0.15, 0.8); const heh = 0.75 + 0.55 * puuV(t), hiu = virta(S, t, { lepo: 0.10 }), haih = smooth(t0 + 0.1, t0 + 1.7, t);
  const maki = { hahmot: [hahmo('kull0', tr, { x: -0.6, z: -1.4, y: makiY(-0.6, -1.4) - 0.03, asento: { ...ASENNOT.polvillaan, paa: -34, kaula: -12, ilme: 'ihmetys' }, suunta: -1 })], tahdet: lerp(0.11, 0.4, haih), hiut: hiu, valo: sekoitaValo(VALO8, VALOT.maki, haih), lisat: taivaalla(0.75 * (1 - haih), 0.72 * (1 - haih), tr) };
  const ele = (n) => { const a = T9[n - 1], b = T9[n] ?? a + 6.2, x = a + 0.42 * (b - a); return smoother(x, x + 1.5, tr) * (n === 6 ? 1 : 1 - 0.6 * smoother(x + 2.6, x + 4.2, tr)); };
  const taso = (n) => (n <= 0 ? null : pihaIstuen('kull' + n, S, t, tr, n === 1 ? MAKI_SISUS(maki) : PIHA_SISUS(taso(n - 1)), { hehku: heh, hiut: hiu, asento: n === 6 ? loppuA(ele(6)) : istuuPortaalla({ paa: lerp(30, -20, ele(n)), kaula: lerp(30, 2, ele(n)), ilme: ele(n) > 0.5 ? 'ihmetys' : 'lepo' }) }));
  const loppuA = (e) => sekoitaAsento(istuuPortaalla({ paa: lerp(30, -14, e), kaula: lerp(30, 6, e), ilme: 'orpo' }), { ...TOIMINNOT.kammenPintaan(1, [1.45, 4.55], { normaali: 'vaaka', pohja: { ...ASENNOT.laulaa, ikE: [0, 0, 0, 0], paa: -6, kaula: 6 } }), istuinLaji: 'ei', kallistus: 0, ilme: 'paatos' }, smoother(tP - 0.9, tP + 0.05, tr));
  if (t < T9[0]) { const u = smooth(t0 - 0.2, T9[0] + 0.5, t) / smooth(t0 - 0.2, T9[0] + 0.5, T9[0]), a = { x: 0.0, y: 1.2, z: -9.6, sy: -0.42, kohd: 10, aukko: 5 }, b = { x: MAKI.keski[0], y: MAKI.keski[1], z: -MAKI.sade, sy: 0, kohd: 12.2, aukko: 8 }, k = { f: 0.37, sx: 0 }; for (const q in b) k[q] = lerp(a[q], b[q], u); return { maailma: makiMaailma(maki), kam: k }; }
  let n = 1; while (n < 6 && t >= T9[n]) n++;
  let u; if (n < 6) u = uAjasta((t - T9[n - 1]) / (T9[n] - T9[n - 1])); else { const tau = (t - T9[5]) / (tP - T9[5]); u = tau < 1 ? uAjasta(0.50 * (tau * (1.6 - 0.6 * tau))) : uAjasta(0.50); }
  let kam = tasoKam(u);
  if (n === 6) { const k = smoother(tP + 1.2, tS + 1.4, t), kas = { x: ISTUU.x - 0.42, y: maaY(ISTUU.x, ISTUU.z) + 1.08, z: ISTUU.z - 1.55, f: 0.37, sx: 0, sy: 0.02, kohd: 1.5, aukko: 13 }; for (const q in kas) kam[q] = lerp(kam[q], kas[q], k); }
  const TT = pihaIstuenD(taso(n), kam); return { maailma: pihaMaailma(TT), kam };
}

// --- K15 ulos: kesä -> kupla jäässä -> pallo portaalla ------------------------------------------------------------
export function k15(S, t, tr) {
  const c = (i) => S.cue(i).aika, t0 = c('subito_f_020'), tV = c('ritardando_006'), tB = c('subito_p_011'), tJ = c('cresc_aalto_039'), tP = c('tasanne_022'), t1 = c('harmonia_vaihto_090');
  const L1 = Math.log(JAA.sade / JAA.R), L2 = Math.log(PIHA.sade / RK), lam = reitti([[t0, { l: -1.12 }], [tV, { l: -1.02 }], [c('matala_sisaan_013') + 0.4, { l: -0.50 }], [tB - 0.6, { l: 0.34 }], [tJ + 1.3, { l: L1 + 0.35 }], [tP, { l: L1 + 0.60 * L2 }], [t1, { l: L1 + 0.70 * L2 }], [t1 + 3, { l: L1 + 0.71 * L2 }]], t).l;
  const lumi = smooth(c('aksentti_A_041') - 0.1, c('aksentti_A_041') + 1.6, t), har = smooth(c('harmonia_vaihto_087') - 0.6, c('harmonia_vaihto_087') + 3.4, t);
  const G = VALOT.kesa, V = sekoitaValo(G, { ...G, ymp: ker(lin('#7E90B8'), 0.55), yla: ker(lin('#A8B8DA'), 0.5), ala: ker(lin('#AEBBD8'), 0.7), keski: ker(lin('#8495BC'), 0.55), tyla: ker(lin('#55668F'), 0.5), sumuV: lin('#8C9BBE'), lamppuV: ker(lin('#DDE6F8'), 0.4) }, har);
  const las = (id) => smooth(c(id) - 0.05, c(id) + 0.5, t), sv = (k) => [lerp(1, 0.80, k), lerp(1, 0.90, k), lerp(1, 1.12, k)], h = { sisko: las('harmonia_vaihto_088'), aiti: las('aksentti_A_042'), isa: las('matala_sisaan_013') };
  const hv = virta(S, t, {}), kes = { tila: 'kesa', valo: V, ikkunat: [0, 0, 0, 0], lyhty: 0, hiut: hv, hiutO: { alfa: 1 - lumi }, perheT: { elaa: h.isa < 0.5, huoju: S.voima(() => 0.9, { massa: 1, kitka: 1 }).paikka(Math.min(t, c('harmonia_vaihto_088'))), kiilto: 0.55 * h.isa, lumi: 0.9 * smooth(c('matala_sisaan_013'), tB, t), savyt: { sisko: sv(h.sisko), aiti: sv(h.aiti), isa: sv(h.isa) }, paat: { aiti: 0.85, sisko: 0.5 } },
    lisat: [{ l: 'hiutaleet', keski: [0, -0.9, 0], sade: 12, korkeus: 14.5, maara: 13000, koko: 0.030, aine: 0, siemen: 2, valke: 0, vaalea: [1, 1, 1], tumma: [0.8, 0.85, 0.95], virta: hv, alfa: lumi }] };
  const heh = 0.8 + 0.3 * S.pehmea('taso', 0.3, 1)(t);
  if (lam < 0) { const k = clamp((lam + 1.12) / 1.12), kk = smooth(0.42, 1, k), a = { x: PIHA.poyta.x + 0.12, y: 1.58, z: -3.9, sy: 0, kohd: 2.2, aukko: 13 }, kam = { f: 0.37, sx: 0, sy: 0 }, D = PIHA.sade * Math.exp(lam); kam.x = lerp(a.x, 0, kk); kam.y = lerp(a.y, PIHA.keski[1], kk); kam.z = -D; kam.kohd = lerp(2.2, 12.2, kk); kam.aukko = lerp(13, 8, kk); if (t < tV) kes.lisat.push({ ...istuja(tr, istuva({ paa: -6, kaula: 6, ilme: 'orpo', kaanto: 0.66 })), alfa: 1 - smooth(t0 + 0.3, t0 + 2.4, t) }); return { maailma: pihaMaailma(kes), kam }; }
  const jaa = { valo: 0.55, aika: t, kuplat: { kierto: 0, vajoama: 0, ilmassa: 1, myrsky: 0.05, spin: 0, aika: t * 0.5, tuuli: 0, nousu: 0 }, kesaT: { ...kes, tila: 'kesa' }, hiut: virta(S, t, { lepo: 0.1 }) };
  if (lam < L1) { const kam = tasoKam(lam / L1, JAA.G, JAA.R, JAA.keski, JAA.sade, 0.25); return { maailma: jaaMaailma({ ...jaa, kam }), kam }; }
  const kam = tasoKam((lam - L1) / L2, GP(), RK);
  return { maailma: pihaMaailma({ ...pihaIstuenD(pihaIstuen('kull', S, t, tr, JAA_SISUS(jaa), { hehku: heh }), kam), sade: sade(S, t, { vahint: 0.75 * smooth(tP - 1, t1 + 1, t) }) }), kam };
}

// --- K16 pallo on pyöreä: pois, metsän läpi, takaisin samaan pihaan ------------------------------------------------
export const IHSIS = (S, t, o = {}) => PIHA_SISUS({ tila: 'ihanne', hiut: virta(S, t), kajo: 0.8, perheT: { lumi: 0.9, halki: { aiti: 1, isa: 1, sisko: 1 } }, ...o });
export function k16(S, t, tr) {
  const c = (i) => S.cue(i).aika, t0 = c('harmonia_vaihto_090'), tN = c('harmonia_vaihto_091'), tM = c('harmonia_vaihto_092'), tF = c('harmonia_vaihto_093'), tH = c('tasanne_ff_003'), tK = c('aksentti_A_045'), tB = c('fraasi_alku_110'), tI = c('cresc_aalto_042');
  const e = S.pehmea('orkesteri_aanekkyys', 0.4, 1.6)(t), tu = S.pehmea('jouset_arco', 0.4, 1.2)(t);
  if (t < tF) {
    const pol = [[tN + 1.8, ISTUU.x + 0.1, ISTUU.z - 0.25], [tM - 1.2, ISTUU.x + 0.1, ISTUU.z - 0.25], [tF + 1.5, 6.6, -2.6]], q = kulje(pol, tr), istuu = 1 - smoother(tN - 0.1, tN + 1.6, tr);
    const a = tr < tN + 1.7 ? sekoitaAsento({ ...ASENNOT.seisoo, paa: 10 }, istuuPortaalla(), istuu) : sekoitaAsento({ ...ASENNOT.seisoo, paa: 4 }, { ...kavely(q.matka / 1.06), paa: 12, s1: 10 }, q.k), T = pihaIstuen('kull', S, t, tr, IHSIS(S, t), { hehku: 0.8, eiHanta: true });
    T.hahmot = [hahmo('kull', tr, { x: tr < tN + 1.7 ? lerp(ISTUU.x + 0.1, ISTUU.x, istuu) : q.x, z: tr < tN + 1.7 ? lerp(ISTUU.z - 0.25, ISTUU.z, istuu) : q.z, y: maaY(q.x, q.z) - 0.02, asento: a, suunta: tr < tM - 1.5 ? -1 : 1 })];
    T.lisat.push(...jaljet(pol, tr)); T.sade = sade(S, t, { vahint: 0.75 }); T.taivutus = -0.5 * e;
    const kam = reitti([[t0, tasoKam(0.70)], [c('dim_aalto_034') + 2, { ...tasoKam(0.70), z: tasoKam(0.70).z + 0.5 }], [tM, { x: 0.9, y: 1.5, z: -5.6, f: 0.37, sy: 0, kohd: 6.8, aukko: 8 }], [tF, { x: 3.0, y: 1.6, z: -8.4, f: 0.37, sy: 0, kohd: 6.6, aukko: 8 }]], t);
    return { maailma: pihaMaailma(T), kam };
  }
  if (t < tB) {
    const V = tr < tH ? 1.0 : 0.72, x = 1.0 * (Math.min(tr, tH) - tF) + 0.72 * Math.max(0, tr - tH), z = -2.4, taip = smooth(tH - 1.5, tH + 0.6, tr) * (1 - 0.55 * smooth(c('dim_kaari_002') + 4, tB, tr)), kav = kavely(x / 1.0);
    const a = { ...kav, s1: lerp(10, 26, taip), s2: lerp(12, 32, taip), kaula: lerp(16, 34, taip), paa: lerp(10, 20, taip), ilme: 'paatos' }, dimi = smooth(c('dim_kaari_002'), tB, t), my = clamp(0.35 + 0.75 * e) * (1 - 0.5 * dimi);
    const askel = (k) => { const d = ((x / 0.5) % 1) * 0.5 / V + k * 0.5 / V, ax = x - ((x / 0.5) % 1) * 0.5 - k * 0.5; return { l: 'kehra', x: ax + 0.15 - 0.6 * d, y: 0.08 + 0.35 * d, z: z - 0.1, r: 0.30 + 0.7 * d, ry: 0.13 + 0.35 * d, v: [0.55, 0.65, 0.9, 0.6 * Math.exp(-d / 0.45) * smooth(0, 0.08, d)], pot: 1.4, lisa: 0 }; };
    const W = VALOT.autio, Vv = { ...W, ymp: ker(W.ymp, 1.15), yla: ker(W.yla, 1.15), sumuV: ker(lin('#4A62A0'), 0.55 + 0.35 * my), ala: ker(lin('#3C5288'), 0.7), keski: ker(lin('#22315E'), 0.7) };
    const T = { x: x + 0.6, valo: Vv, sumu: [0.05 + 0.10 * my, 5.5], taivutus: -(0.35 + 0.9 * my + 0.5 * tu * my) - 0.9 * jousi(t - tK, 0.5, 1.3) - 0.25 * Math.sin(neste(S, t).aika * 0.5) * my, sade: sade(S, t, { vahint: 0.95, tuuliK: 0.42, myrsky: 1.3 }), hahmot: [hahmo('kull', tr, { x, z, y: maaY(x, z, METSA_MAA) - 0.04, asento: a, suunta: 1, tuuli: 0.35 + 0.6 * my })], lisat: [askel(0), askel(1), askel(2), ...jaljet([[tF, 0, z], [tH, tH - tF, z], [tB, (tH - tF) + 0.72 * (tB - tH), z]], tr)] };
    const kam = { x: x + 0.9 - 0.8 * smooth(tH, tB, t), y: 1.55 - 0.25 * taip, z: lerp(-9.6, -7.4, smooth(tF, tH, t)) - 0.8 * dimi, f: 0.37, sx: 0, sy: -0.02, kohd: 5.6, aukko: 8 };
    return { maailma: metsaMaailma(T), kam };
  }
  const pol = [[tB - 1.5, -8.6, -3.4], [tI - 2.4, ISTUU.x - 0.1, ISTUU.z - 0.35], [tI + 9, ISTUU.x - 0.1, ISTUU.z - 0.35]], q = kulje(pol, tr), van = [[0, ISTUU.x + 0.1, ISTUU.z - 0.25], [1, 6.6, -2.6]], istuu = smoother(tI - 1.5, tI + 0.2, tr);
  const a = sekoitaAsento(sekoitaAsento({ ...ASENNOT.seisoo, paa: 16, ilme: 'orpo' }, { ...kavely(q.matka / 1.06), paa: 14, s1: 14, s2: 16 }, q.k), istuuPortaalla(), istuu), T = pihaIstuen('kull', S, t, tr, IHSIS(S, t), { hehku: 0.9, eiHanta: true });
  T.hahmot = [hahmo('kull', tr, { x: lerp(q.x, ISTUU.x, istuu), z: lerp(q.z, ISTUU.z, istuu), y: maaY(q.x, q.z) - 0.02, asento: a, suunta: tr < tI - 1.9 ? 1 : -1 })];
  T.lisat.push(...jaljet(van, 5), ...jaljet(pol, tr)); T.sade = sade(S, t, { vahint: 0.6 }); T.taivutus = -0.5 * e;
  const kam = reitti([[tB, { x: 0.2, y: 2.0, z: -11.4, f: 0.37, sy: -0.02, kohd: 9.5, aukko: 6 }], [tI - 3, { x: -0.4, y: 1.6, z: -5.8, f: 0.37, sy: -0.02, kohd: 7, aukko: 8 }], [tI + 0.4, { x: -1.0, y: 1.2, z: -2.2, f: 0.37, sy: 0.0, kohd: 4.2, aukko: 9 }]], t);
  return { maailma: pihaMaailma(T), kam };
}

// ------------------------------------------------------------------------------------------------------------------
// K17–K19: pallo käsissä portaalla, katse pihalle päin (ulkomaailma vastaa jokaiseen ravistukseen)
// ------------------------------------------------------------------------------------------------------------------
const Q3 = { x: -0.3, y: 1.30, z: -4.4 };
const saroViivat = () => (saroViivat.v ||= [M.lasisaro(71, 4, { x: 0.785, y: 0.47, pituus: 0.17, a0: 2.2, a1: 5.0 }), M.lasisaro(72, 4, { x: 0.785, y: 0.47, pituus: 0.36, a0: 2.4, a1: 4.9 }), M.lasisaro(75, 4, { x: 0.785, y: 0.47, pituus: 0.58, a0: 2.1, a1: 4.6 }), M.lasisaro(74, 6, { x: 0.785, y: 0.47, pituus: 0.95, a0: 1.7, a1: 5.0 })]);
function saroKuvat(k) {     // k = [0..1 x4]; taittokartta ja näkyvä särmä, molemmat samoista viivoista
  const key = k.map((x) => Math.round(x * 90)).join('|'); if (k.every((x) => x <= 0)) return {};
  const pyorea = (c, w) => { c.beginPath(); c.arc(w / 2, w / 2, w * 0.492, 0, 7); c.clip(); };
  const taite = elava('saroT', 1024, 1024, key, (c, w) => { pyorea(c, w); saroViivat().forEach((q, i) => k[i] > 0 && q.forEach(({ ps, alku }, j) => { const u = clamp((k[i] - alku) / (1 - alku + 1e-6)); if (u <= 0) return; const m = Math.max(1, Math.floor((ps.length - 1) * u)); c.strokeStyle = `rgba(${60 + (j * 53) % 140},${50 + (j * 91) % 150},14,0.8)`; c.lineWidth = 17; c.beginPath(); for (let a = 0; a <= m; a++) (a ? c.lineTo(ps[a][0] * w + 9, ps[a][1] * w + 9) : c.moveTo(ps[a][0] * w + 9, ps[a][1] * w + 9)); c.stroke(); })); });
  const naky = elava('saroN', 2048, 2048, key, (c, w) => { pyorea(c, w); saroViivat().forEach((q, i) => k[i] > 0 && M.piirraHalkeamat(c, q, k[i], w, w, 5.5, 'rgba(250,253,255,0.96)', '#1A2A4C', 0.6)); });
  return { saro: taite, naky };
}
const povKam = (D, sx = 0, sy = 0, s = 0.05, aukko = 20, kohd) => ({ x: Q3.x + sx, y: Q3.y + 0.010 + sy, z: Q3.z - D, f: 0.37, sx: 0, sy: s, kohd: kohd ?? D + 0.004, aukko });
// SISÄLTÄ: sama piha pallon sisältä; samat kädet ovat jättiläisinä taivaalla, ja ote, ravistus ja halkeama näkyvät siellä
const jattiPiha = (a, ote, v) => { const p = lerp(0.90, 0.74, ote) * PIHA.sade / K.r; return { l: 'kuva', kuva: kuva('kadet_taka', K.w, K.h, (c) => M.kadet(c, 'taka')), x: 0, y: PIHA.keski[1] + K.cy * p - K.h * p, z: 11.3, w: K.w * p, h: K.h * p, alfa: a, savy: [0.80 * v, 0.72 * v, 0.86 * v], omavalo: 0.35, sumuK: 0.3, vesi: 1.0, til: 0.3 }; };
function sisalta(S, t, tr, o) {
  const R = ravistus(o.rav || [], t), sk = saroKuvat(o.sarot || [0, 0, 0, 0]), n = 2 * PIHA.sade, kam = { ...o.kam, kall: (o.kam.kall || 0) + 0.75 * R.kall + (o.kall || 0), x: o.kam.x + 26 * R.dx, y: o.kam.y + 14 * R.dy };
  return { maailma: pihaMaailma({ tila: 'ihanne', hiut: o.hiut, kajo: o.kajo, taivutus: o.taivutus || 0, perheT: { lumi: 0.9, halki: { aiti: 1, isa: 1, sisko: 1 } }, lisat: [jattiPiha(o.kadet ?? 0.9, o.ote || 0, o.valo ?? 1), sk.naky && { l: 'kuva', kuva: sk.naky, x: 0, y: PIHA.keski[1] - PIHA.sade, z: 11.2, w: n, h: n, omavalo: 1, savy: [0.95, 1.0, 1.15], sumuK: 0 }].filter(Boolean) }), kam };
}
export function pov(S, t, tr, o) {
  const R = ravistus(o.rav || [], t), Q = { x: Q3.x + R.dx, y: Q3.y + R.dy, z: Q3.z }, kall = R.kall + (o.kall || 0), D = o.kam ? Q3.z - o.kam.z : o.D ?? 0.40, sx = o.kx || 0, sy = o.ky || 0, sk = saroKuvat(o.sarot || [0, 0, 0, 0]);
  const kam = o.kam || povKam(D, sx, sy, o.sy, o.aukko, o.kohd);
  const T = { tila: 'autio', eiTaloa: true, eiPoytaa: true, ikkunat: [0, 0, 0, 0], lyhty: 0, tahdet: 0.35, valo: { ...VALOT.autio, ymp: ker(VALOT.autio.ymp, 1.1) }, taivutus: o.taivutus || 0, kaatuu: o.kaatuu, sade: o.sade, sadeO: { keski: [Q3.x, -1.2, -1.5], valo: { ymp: [0.34, 0.40, 0.58], yla: [0.10, 0.12, 0.18], pisteet: [] } }, pisteet: [{ p: [Q.x, Q.y, Q.z - 0.09], v: ker(lin('#FFC68A'), 0.8 + 0.9 * (o.valo || 0)), r: 0.16 }], linssi: [0, 0, 0, 0],
    lisat: [...kasissa(Q, kall, o.sis, { katso: [(o.kall || 0) * -0.9 + R.dx * 4 + (o.katsoX || 0), 0.02], D, etuA: o.kam ? smooth(0.075, 0.13, D) : smooth(0.10, 0.17, D), hehku: 1 + 0.8 * (o.valo || 0), puristus: o.puristus, saro: sk.saro, saroK: sk.saro ? 1 : 0, paalle: sk.naky }), ...(o.lisat || [])] };
  return { maailma: pihaMaailma(T), kam };
}
export function k17(S, t, tr) {
  const c = (i) => S.cue(i).aika, t0 = c('cresc_kaari_008'), tE = c('harmonia_vaihto_100'), tH = c('fermaatti_029'), k1 = c('harmonia_vaihto_102'), k2 = c('harmonia_vaihto_105'), tU = c('fermaatti_031'), tL = c('harmonia_vaihto_106'), tY = c('tasanne_027'), tO = c('tasanne_028'), tV = c('harmonia_vaihto_114'), t1 = c('tasanne_ff_004');
  const v = reitti([[t0, { l: Math.log(0.46), x: 0, y: -0.10 }], [t0 + 1.6, { l: Math.log(0.40), x: 0, y: 0 }], [tE + 1.2, { l: Math.log(0.17), x: 0.012, y: -0.010 }], [tH, { l: Math.log(0.135), x: 0.016, y: -0.014 }], [k1 + 1.4, { l: Math.log(0.20), x: 0.008, y: -0.006 }], [tU + 1.5, { l: Math.log(0.46), x: 0, y: 0 }], [tL, { l: Math.log(0.40), x: 0, y: 0 }], [tL + 5, { l: Math.log(0.30), x: 0.002, y: -0.002 }], [tY - 1.7, { l: Math.log(0.25), x: 0, y: 0 }], [tV, { l: Math.log(0.42), x: 0, y: 0 }], [t1, { l: Math.log(0.36), x: 0, y: 0 }]], t);
  const kall = 0.20 * smoother(k1 - 0.6, k1 + 1.8, t) - 0.42 * smoother(k2 - 0.5, k2 + 2.2, t) + 0.22 * smoother(tL + 2, tL + 5, t), ark = S.pehmea('jouset_arco', 0.4, 1.4)(t), val = 0.35 * smooth(tL, tL + 2, t) + 0.35 * smooth(tV - 1, t1, t) + 0.2 * ark;
  const nn = { lepo: 0.16, aani: 0.75 }, vv = virta(S, t, nn), tD = tY - 1.7;
  if (t >= tY && t < tV) {   // sisällä: pyörre kiihtyy, ja taivaalla ovat hänen omat kätensä; ote tiukkenee
    const kam = reitti([[tY, ENSI], [tO, { x: 1.5, y: 1.35, z: -9.3, f: 0.37, sx: 0, sy: -0.24, kohd: 7.6, aukko: 7 }], [tV, { x: 1.8, y: 1.2, z: -8.4, f: 0.37, sx: 0, sy: -0.30, kohd: 6.8, aukko: 7 }]], t);
    return sisalta(S, t, tr, { kam, hiut: vv, kajo: 0.65 + 0.4 * val, kadet: 0.9 * smooth(tY + 0.3, tY + 2.6, t), ote: 0.45 * smooth(tO - 0.2, tO + 1.6, t), valo: 0.8 + 0.4 * val, taivutus: -0.4 * ark });
  }
  const ajo = t > tD && t < tY ? lasiin(povKam(0.25, 0, 0, 0.05, 18), ulkoKam(Q3, ENSI), Q3, ((u) => u * u * (1.5 - 0.5 * u))((t - tD) / 1.7)) : null;
  return pov(S, t, tr, { kam: ajo, D: Math.exp(v.l), kx: v.x, ky: v.y, kall, katsoX: 0, valo: val, puristus: 0.35 * smooth(tO - 0.2, tO + 1.2, t), taivutus: -0.8 * ark - 1.0 * kall, sade: sade(S, t, { ...nn, vahint: 0.35 }), rav: [], aukko: 18,
    sis: IHSIS(S, t, { hiut: vv, kajo: 0.75 + 0.9 * val, perheT: { lumi: 0.9, halki: { aiti: 1, isa: 1, sisko: 1 } } }) });
}
const kaato = (d) => { if (d <= 0) return 0; const a = 0.012 * Math.exp(d * 3.0); if (a < 1.42) return a; const d2 = d - Math.log(1.42 / 0.012) / 3.0; return 1.42 - 0.12 * Math.abs(Math.sin(d2 * 7)) * Math.exp(-d2 / 0.35); };
const KAADOT = (S, t) => { const c = (i) => S.cue(i).aika; return { 2: kaato(t - c('cresc_aalto_046')), 3: -kaato(t - c('aksentti_A_047')) }; };
export function k18(S, t, tr) {
  const c = (i) => S.cue(i).aika, r = ['tasanne_ff_004', 'tasanne_ff_005', 'tasanne_ff_006', 'tasanne_ff_008', 'tasanne_ff_010'].map((i, k) => [c(i), [0.8, 0.8, 0.8, 0.9, 1.0][k]]), w1 = c('cresc_aalto_046') - 0.2, w1b = c('tasanne_ff_005') - 0.35, w2 = c('aksentti_A_046') - 0.35, w2b = c('aksentti_A_047') - 1.6, w3 = w2b, w3b = c('tasanne_ff_008') - 0.4, tV = c('tasanne_ff_009'), tK = c('fermaatti_038'), tT = c('dim_aalto_041'), tY = c('fermaatti_040'), tE = c('pudotus_004');
  const e = S.pehmea('orkesteri_aanekkyys', 0.3, 1.2)(t), sd = sade(S, t, { vahint: 0.9, tuuliK: 0.30 }), taiv = -0.7 - 1.2 * e - 1.5 * r.reduce((s, [a, v]) => s + v * jousi(t - a, 0.55, 1.2), 0), W = VALOT.autio, V = { ...W, ymp: ker(W.ymp, 1.2), yla: ker(W.yla, 1.1), sumuV: ker(lin('#4A62A0'), 0.6), sumu: [0.05, 6] };
  if (t >= w1 && t < w1b || t >= w3 && t < w3b) {   // katse nousee pallosta: metsä pihan reunassa taipuu ja kuusi kaatuu
    const u = t < w1b ? smooth(w1, w1b, t) : smooth(w3, w3b, t), kuu = t < w1b;
    return { maailma: pihaMaailma({ tila: 'autio', eiTaloa: true, eiPoytaa: true, ikkunat: [0, 0, 0, 0], lyhty: 0, tahdet: 0.2, valo: V, taivutus: taiv, kaatuu: KAADOT(S, t), sade: sd, lisat: rysays(kuu ? t - c('cresc_aalto_046') - 1.55 : t - c('aksentti_A_047') - 1.45, kuu ? 6.0 : -7.0, kuu ? -1 : 1) }), kam: { x: kuu ? 3.6 : -4.4, y: 1.9, z: lerp(-4.8, -4.0, u), f: 0.37, sx: 0, sy: -0.36 + 0.03 * u, kohd: 12, aukko: 6 } };
  }
  if (t >= w2 && t < w2b) {   // sama voima repii lumen talon katolta
    const tA = c('aksentti_A_046'), u = smooth(w2, w2b, t);
    const P = pihaIstuen('kull18', S, t, tr, IHSIS(S, t), { syli: true, hehku: 1.0 });
    return { maailma: pihaMaailma({ ...P, tahdet: 0.2, valo: V, taivutus: taiv, kaatuu: KAADOT(S, t), sade: sd, lisat: [...P.lisat, ...katto(t - tA)] }), kam: { x: lerp(-1.0, -0.4, u), y: lerp(1.6, 2.2, u), z: lerp(-9.4, -8.4, u), f: 0.37, sx: 0, sy: -0.10, kohd: 12, aukko: 6 } };
  }
  const s1 = c('cresc_aalto_047'), s2 = tV, s2b = c('fermaatti_037');
  if (t >= s1 && t < w2 || t >= s2 && t < s2b) {   // sisällä: paisutus ja ravistus koetaan pöydän äärellä, jättiläiskädet puristuvat
    const A = t < w2, P = PIHA.poyta, vv = 0.5 + 0.35 * e + (A ? 0 : 0.5 * smooth(tV - 0.5, tV + 4, t)), kam = A ? reitti([[s1, { x: P.x - 1.3, y: 1.5, z: -7.4, f: 0.37, sx: 0, sy: -0.20, kohd: 5.6, aukko: 9 }], [w2, { x: P.x - 0.5, y: 1.35, z: -5.4, f: 0.37, sx: 0, sy: -0.24, kohd: 3.7, aukko: 10 }]], t) : reitti([[s2, { x: 0.6, y: 1.0, z: -9.6, f: 0.37, sx: 0, sy: -0.36, kohd: 9, aukko: 6 }], [s2b, { x: 0.9, y: 0.85, z: -8.0, f: 0.37, sx: 0, sy: -0.40, kohd: 7.6, aukko: 7 }]], t);
    return sisalta(S, t, tr, { kam, rav: r, kall: 0.05 * e * Math.sin((t - s1) * 1.15), hiut: virta(S, t, { lepo: 0.3, aani: 0.6, myrsky: 1.3 }), kajo: 0.6 + 0.5 * vv, kadet: 0.95, ote: A ? 0.35 + 0.35 * smooth(s1, w2, t) : 0.7 + 0.3 * smooth(s2, s2b, t), valo: 0.75 + 0.45 * vv, taivutus: -0.6 - 0.9 * e });
  }
  const ote = clamp(0.35 + 0.35 * smooth(c('fermaatti_034'), c('fermaatti_034') + 1.5, t) + 0.3 * smooth(tK - 0.3, tK + 1, t)), val = 0.5 + 0.35 * e + 0.5 * smooth(tV - 0.5, tV + 4, t) + 0.6 * smooth(tY - 1.4, tY + 0.6, t);
  const l = t < w1 ? lerp(0.36, 0.33, smooth(r[0][0], w1, t)) : t < w2 ? lerp(0.40, 0.31, smooth(w1b, w2, t)) : t < s2b ? lerp(0.40, 0.36, smooth(w3b, s2, t)) : Math.exp(lerp(Math.log(0.36), Math.log(0.25), smooth(s2b, tT, t)));
  const pk = smoother(tT, tE - 0.6, t);
  return pov(S, t, tr, { D: lerp(l, 0.17, pk), kx: 0.034 * pk, ky: -0.012 * pk, sy: lerp(0.05, 0, pk), rav: r, valo: val, puristus: ote, taivutus: taiv, kaatuu: KAADOT(S, t), sade: sd, aukko: 18, sis: IHSIS(S, t, { hiut: virta(S, t, { lepo: 0.3, aani: 0.6, myrsky: 1.3 }), kajo: 0.9 + 0.9 * val }) });
}
const sat = (i, k) => { const v = Math.sin(i * 57.3 + k * 91.7) * 43758.5; return v - Math.floor(v); };
function rysays(d, x, s) {   // lumi pöllähtää kaatuvan rungon matkalta: latvassa eniten
  return d <= 0 || d > 5 ? [] : Array.from({ length: 26 }, (_, i) => { const u = (i + 0.5 * sat(i, 1)) / 26, e = 1 - Math.exp(-d / (0.5 + 0.5 * sat(i, 2))), r = (0.35 + 0.9 * sat(i, 3)) * (0.5 + 1.3 * e) * (0.6 + 0.6 * u); return { l: 'kehra', x: x + s * u * 8 + s * 0.7 * e * sat(i, 4), y: maaY(x + s * u * 8, 6.5) + 0.2 + (0.5 + 1.9 * sat(i, 5)) * e * (0.5 + u) - 0.10 * d * d, z: 6.9 - 0.6 * sat(i, 6), r, v: [0.34, 0.43, 0.68, 0.38 * Math.exp(-d / (0.9 + 0.9 * sat(i, 7))) * smooth(0, 0.12, d)], pot: 1.5, lisa: 0 }; });
}
function katto(d) {
  if (d <= 0) return []; const T = PIHA.talo, out = [{ l: 'kuva', kuva: kuva('paljas', 1200, 1143, paljas), x: T.x, y: T.y, z: T.z - 0.015, w: T.w, h: T.h, til: 0.3, alfa: smooth(0.05, 0.9, d) }];
  for (let i = 0; i < 60; i++) { const h = (k) => { const v = Math.sin(i * 57.3 + k * 91.7) * 43758.5; return v - Math.floor(v); }, a = d - 0.9 * h(1); if (a <= 0) continue; const x = T.x - 3.2 + 5.6 * h(2) + (3.0 + 3 * h(3)) * (a - 0.7 * (1 - Math.exp(-a / 0.7))), y0 = T.y + T.h * (0.55 + 0.2 * h(4)), y = y0 + 1.6 * a * h(5) - 2.6 * a * a, z = T.z - 0.3 - 2.5 * h(6) * a; if (y < -0.4) continue; const r = 0.12 + 0.62 * h(7) ** 2; out.push({ l: 'kuva', kuva: kuva('kimpale' + (i % 6), 300, 220, (c, w, hh) => { M.polku(c, Array.from({ length: 9 }, (_, k) => { const a = k * Math.PI * 2 / 9 + 0.4 * sat(i * 9 + k, 1), r = 0.62 + 0.38 * sat(i * 9 + k, 2); return [w * (0.5 + 0.47 * r * Math.cos(a)), hh * (0.5 + 0.46 * r * Math.sin(a))]; })); c.fillStyle = M.lg(c, 0, 0, 0, hh, [[0, '#FFFFFF'], [0.45, '#DCE8F8'], [1, '#9FB4DA']]); c.fill(); }), x, y, z, w: r * 1.7, h: r * 0.9, kier: a * (h(8) - 0.5) * 4, kesk: [x, y + r / 2], til: 0.3, omavalo: 0.25, savy: [1.15, 1.2, 1.3] }); }
  for (let i = 0; i < 22; i++) { const e = 1 - Math.exp(-d / (0.7 + 0.8 * sat(i, 2))); out.push({ l: 'kehra', x: T.x - 2.6 + 3.6 * sat(i, 1) + (2.5 + 3.5 * sat(i, 3)) * e, y: T.y + T.h * (0.52 + 0.22 * sat(i, 4)) + 0.6 * e - 0.45 * d * sat(i, 5), z: T.z - 0.5, r: (0.3 + 0.7 * sat(i, 6)) * (0.6 + 1.6 * e), v: [0.55, 0.65, 0.9, 0.34 * Math.exp(-d / (0.8 + 1.0 * sat(i, 7))) * smooth(0, 0.15, d)], pot: 1.5, lisa: 0 }); }
  return out;
}
function paljas(c, w, h) {   // lumi on valunut räystään yli: aukko ulottuu räystäälle, alla on vanha lautakatto
  const ray = (x) => { const u = (x - 0.055) / 0.68; return 0.512 + 0.025 * Math.sin(Math.PI * u) * (1 + 0.3 * Math.sin(7 * u)); }, R = (i) => sat(i, 3);   // sama räystään linja kuin maalaus.js:n autiossa talossa
  const P = [[0.135, 0.60], [0.175, 0.520], [0.215, 0.450], [0.215, 0.395], [0.275, 0.350], [0.290, 0.305], [0.355, 0.282], [0.430, 0.292], [0.500, 0.268], [0.572, 0.282], [0.590, 0.332], [0.640, 0.372], [0.632, 0.440], [0.672, 0.520], [0.70, 0.60]].map(([x, y]) => [x * w, y * h]);
  const reuna = (dy, x0 = 0.10, x1 = 0.72) => { c.beginPath(); for (let i = 0; i <= 30; i++) { const x = x0 + (x1 - x0) * i / 30; c[i ? 'lineTo' : 'moveTo'](x * w, (ray(x) + dy) * h); } };
  c.save(); reuna(0.034); c.lineTo(0.72 * w, 0); c.lineTo(0.10 * w, 0); c.clip();
  M.kaari(c, P); c.strokeStyle = '#8FA3C8'; c.lineWidth = w * 0.026; c.lineJoin = 'round'; c.stroke(); M.kaari(c, P); c.strokeStyle = '#EAF1FB'; c.lineWidth = w * 0.012; c.stroke();
  M.kaari(c, P); c.save(); c.clip(); c.fillStyle = '#3A322F'; c.fillRect(0, 0, w, h);
  for (let r = 0; r < 12; r++) for (let i = 0; i < 29; i++) { const y = h * (0.262 + 0.026 * r), x = w * (0.13 + 0.020 * (i + 0.5 * (r % 2))), k = R(r * 31 + i); c.fillStyle = k < 0.33 ? '#4C423C' : k < 0.7 ? '#40362F' : '#322A27'; c.fillRect(x, y, w * 0.0188, h * 0.0245 * (0.86 + 0.16 * R(r * 17 + i * 3))); }
  c.fillStyle = 'rgba(8,10,20,0.45)'; c.fillRect(0, 0, w, h * 0.285); for (let i = 0; i < 16; i++) { c.fillStyle = 'rgba(214,226,244,0.75)'; c.beginPath(); c.ellipse(w * (0.23 + 0.40 * R(i + 200)), h * (0.31 + 0.19 * R(i + 230)), w * (0.006 + 0.014 * R(i + 260)), h * 0.006, 0, 0, 7); c.fill(); }
  reuna(0.022); c.strokeStyle = '#17131A'; c.lineWidth = h * 0.028; c.stroke(); reuna(0.004); c.strokeStyle = '#6A605A'; c.lineWidth = h * 0.011; c.stroke();   // räystäslauta ja sen varjo
  c.restore(); c.restore();
}
export function k19(S, t, tr) {
  const c = (i) => S.cue(i).aika, t0 = c('pudotus_004'), a1 = c('aksentti_A_050'), a2 = c('aksentti_A_051'), a3 = c('subito_p_012'), a4 = c('aksentti_A_052'), tP = c('fermaatti_042'), tT = c('subito_p_013'), tR = c('cresc_aalto_052'), kas = (x, n) => (t < x ? 0 : 1 - Math.exp(-(t - x) / n));
  const sar = [0.55 * kas(t0, 0.10) + 0.45 * kas(a1, 0.15), kas(a2, 0.20), kas(a3, 0.25), kas(a4, 0.22)], ht = c('tauko_003'), seis = (x) => x;
  const nn = { lepo: 0.0, aani: 0.25, lasku: 26 }, vv = virta(S, t, nn), taiv = kas(tT, 0.5), l = reitti([[t0, { D: 0.17, x: 0.034, y: -0.012, s: 0 }], [a1 + 3, { D: 0.21, x: 0.026, y: -0.008, s: 0.01 }], [a2, { D: 0.30, x: 0.010, y: 0, s: 0.03 }], [c('fermaatti_043'), { D: 0.34, x: 0.0, y: 0, s: 0.04 }], [tT, { D: 0.42, x: 0, y: 0.0, s: -0.10 }], [a4 + 1.5, { D: 0.38, x: 0, y: 0, s: -0.04 }], [c('hiljaisuus_006') - 2, { D: 0.30, x: 0, y: 0, s: 0.02 }], [c('subito_f_024') + 1, { D: 0.30, x: 0, y: 0, s: 0.02 }]], t);
  const d = t - tP, lisat = []; if (d > 0) { const s = 1 - Math.exp(-d / 2.6), st = s + 0.02 * Math.sin(d * 5) * Math.exp(-d / 3), x = Q3.x + RP * (0.60 + 0.10 * st), y = Q3.y + RP * (-0.32 - 0.36 * st); lisat.push({ l: 'kuva', kuva: kuva('pisara', 128, 192, pisara), x, y, z: Q3.z - 0.056, w: 0.0044, h: 0.0066 * (1 + 0.5 * Math.exp(-d / 1.2)), omavalo: 1, savy: [0.8, 0.9, 1.1], alfa: smooth(0, 0.4, d), sumuK: 0 }); }
  if (taiv > 0) lisat.push({ l: 'kuva', kuva: elava('taivasH', 2048, 1152, Math.round(kas(tT, 0.5) * 40 + kas(a4, 0.4) * 40), (cc, w, h) => M.piirraHalkeamat(cc, (k19.h ||= M.lasisaro(83, 11, { x: 0.62, y: 0.30, pituus: 0.62 })), 0.55 * kas(tT, 0.5) + 0.45 * kas(a4, 0.4), w, w, 3.6, '#DCE9FF', '#0A1226', 0.7)), x: 1.5, y: -3.0, z: 11.1, w: 30, h: 16.9, omavalo: 1, savy: ker([0.5, 0.7, 1.1], 0.9 + 0.8 * kas(tR, 0.4)), sumuK: 0 });
  const i0 = c('dim_kaari_003'), i1 = tP, u0 = c('fermaatti_044'), u1 = a4, sd = { ...sade(S, t, { ...nn, vahint: 0.85 * Math.exp(-Math.max(0, t - t0) / 26) + 0.1 }) };
  if (t >= i0 && t < i1) return sisalta(S, t, tr, { kam: reitti([[i0, { x: 1.1, y: 1.3, z: -9.4, f: 0.37, sx: 0, sy: -0.32, kohd: 8, aukko: 6 }], [i1, { x: 1.6, y: 1.2, z: -8.2, f: 0.37, sx: 0, sy: -0.36, kohd: 7, aukko: 6 }]], t), sarot: sar, hiut: vv, kajo: 0.85, kadet: 0.95, ote: 0.6, valo: 0.95 });   // sisältä: halkeama kulkee taivaan poikki
  const a3b = c('subito_p_013');
  const P = t >= u0 && t < u1 ? pihaIstuen('kull19', S, t, tr, IHSIS(S, t), { syli: true, hehku: 0.9, asento: istuuPortaalla({ paa: lerp(30, -16, smoother(a3b - 0.1, a3b + 1.0, tr)), kaula: lerp(30, 4, smoother(a3b - 0.1, a3b + 1.0, tr)), ilme: 'ihmetys' }) }) : null;
  if (P) return { maailma: pihaMaailma({ ...P, tahdet: 0.2, valo: { ...VALOT.autio, ymp: ker(VALOT.autio.ymp, 1.2), yla: ker(VALOT.autio.yla, 1.1) }, kaatuu: KAADOT(S, t), sade: sd, lisat: [...P.lisat, ...katto(99), ...lisat.filter((q) => q.z === 11.1)] }), kam: reitti([[u0, { x: 1.2, y: 1.8, z: -10.4, f: 0.37, sx: 0, sy: -0.26, kohd: 12, aukko: 5 }], [u1, { x: 1.5, y: 1.8, z: -9.8, f: 0.37, sx: 0, sy: -0.32, kohd: 12, aukko: 5 }]], t) };   // ulkona: sama taivas halkeaa
  return pov(S, t, tr, { D: l.D, kx: l.x, ky: l.y, sy: 0.05 + l.s, rav: [], valo: 0.75 + 0.3 * kas(tR, 0.4), puristus: 1 - 0.5 * kas(t0 + 0.3, 0.8), sarot: sar, taivutus: -0.7 * Math.exp(-Math.max(0, t - t0) / 1.2), kaatuu: KAADOT(S, t), sade: sd, aukko: 14 * Math.exp(-1.9 * smooth(tT - 0.5, tT + 0.7, t)), lisat, sis: IHSIS(S, t, { hiut: vv, kajo: 1.25 }) });
}
function pisara(c, w, h) { c.fillStyle = M.rg(c, w * 0.5, h * 0.62, 0, w * 0.5, [[0, 'rgba(220,235,255,0.35)'], [0.75, 'rgba(210,230,255,0.75)'], [1, 'rgba(255,255,255,0.95)']]); c.beginPath(); c.moveTo(w * 0.5, h * 0.03); c.bezierCurveTo(w * 0.62, h * 0.28, w * 0.96, h * 0.45, w * 0.96, h * 0.66); c.arc(w * 0.5, h * 0.66, w * 0.46, 0, Math.PI); c.bezierCurveTo(w * 0.04, h * 0.45, w * 0.38, h * 0.28, w * 0.5, h * 0.03); c.fill(); c.fillStyle = '#FFFFFF'; c.beginPath(); c.ellipse(w * 0.34, h * 0.58, w * 0.08, h * 0.10, 0.4, 0, 7); c.fill(); }

// --- K21 täydellinen koti ----------------------------------------------------------------------------------------
export function k21(S, t, tr) {
  const c = (i) => S.cue(i).aika, t0 = c('hiljaisuus_008'), tE = c('cresc_aalto_055'), f1 = c('subito_f_025'), f2 = c('aksentti_A_074'), f3 = c('aksentti_A_076'), tL = c('aksentti_A_077'), tS = c('aksentti_B_258'), tH = c('aksentti_B_259'), tV = c('aksentti_A_078'), her = smooth(tE - 0.3, f1 + 2.5, t);
  const V0 = VALOT.autio, V = { ...V0, ymp: ker(V0.ymp, 1.15 * her), yla: ker(V0.yla, 1.2 * her), ala: ker(lin('#4B5F92'), 0.55 * her), keski: ker(V0.keski, her), tyla: ker(V0.tyla, her), sumuV: ker(V0.sumuV, her) };
  // oikea lumi putoaa suoraan; tauoissa se hidastuu. Putoaminen seuraa tasokanavaa (inertia)
  putoaa.S !== S && Object.assign(putoaa, { S, v: S.voima((x) => 0.010 + 0.075 * S.pehmea('taso', 0.2, 1.2)(x), { massa: 0.9, kitka: 1.0 }) }); const pv = putoaa.v;
  const lum = { kierto: 0, vajoama: pv.paikka(t) - pv.paikka(t0), ilmassa: 1.2 * smooth(f1 - 0.2, f1 + 2.5, t), myrsky: 0, spin: 0, aika: 0.6 * (pv.paikka(t) * 12), tuuli: 0, nousu: 0 };
  const lam = syttyy(t, tL - 0.1, 1.1), taso = S.pehmea('taso', 0.2, 1.4)(t), heh = 0.18 + 0.95 * lam * (0.8 + 0.4 * taso);
  // pallon sisällä kaikki on hiljaa; viimeinen hiutale lähtee viimeisestä äänestä
  const vd = t - tV, vh = vd > 0 ? [{ l: 'kehra', x: PIHA.poyta.x + 0.95 + 0.10 * Math.sin(vd * 1.1), y: maaY(PIHA.poyta.x, -2.4) + 0.05 + Math.max(0, 1.15 * smooth(0, 1.2, vd) + 0.75 - 0.215 * vd - 0.75 * smooth(0, 9.2, vd) * 0.0), z: -2.45, r: 0.034, v: [1.7, 1.75, 1.9, 0.98], pot: 0.8, lisa: 0 }] : [];
  const sisT = { tila: 'ihanne', valo: sekoitaValo({ ...VALOT.ihanne, ymp: ker(VALOT.ihanne.ymp, 0.40), yla: ker(VALOT.ihanne.yla, 0.40), ala: ker(VALOT.ihanne.ala, 0.25), keski: ker(VALOT.ihanne.keski, 0.35), tyla: ker(VALOT.ihanne.tyla, 0.4), sumuV: ker(VALOT.ihanne.sumuV, 0.4), lamppuV: ker(VALOT.ihanne.lamppuV, 0.25) }, VALOT.ihanne, lam), ikkunat: [0, 1, 2, 3].map((i) => syttyy(t, tL + 0.12 * i, 0.7)), lyhty: lam, kajo: 0.95, savu: syttyy(t, tS, 2.0), hiut: null, perheT: { lumi: 1, han: true, kiilto: 0.4 }, lisat: vh };
  const sarot = [1, 0.75, 0, 0], sk = saroKuvat(sarot), G = GP();
  const pol = [[0, 6.6, -4.4], [0.5, 1.1, -2.2], [1, PORRAS[0] + 0.55, PORRAS[2] - 0.25]];
  const Gq = { x: G[0], y: G[1], z: G[2] }, s = RK / PIHA.sade, L0 = { x: PIHA.poyta.x - 0.5, y: 2.0, z: -9.0, f: 0.37, sx: 0, sy: -0.02, kohd: 7.3, aukko: 9 }, tG = c('fermaatti_052');
  const ulk = reitti([[t0, { x: 0.6, y: 2.0, z: -12.4, f: 0.37, sy: -0.05, kohd: 12, aukko: 5 }], [f1 + 0.5, { x: 0.5, y: 2.0, z: -11.8, f: 0.37, sy: -0.05, kohd: 11, aukko: 6 }], [f2 - 2.2, { x: 0.1, y: 1.7, z: -8.6, f: 0.37, sy: -0.03, kohd: 9.5, aukko: 7 }], [f2 + 0.4, { x: -0.2, y: 1.5, z: -7.4, f: 0.37, sy: -0.02, kohd: 8.6, aukko: 7 }], [tG, { x: G[0], y: G[1] + 0.10, z: G[2] - 1.05, f: 0.37, sy: 0.0, kohd: 1.05, aukko: 14 }], [f3, { x: G[0], y: G[1] + 0.06, z: G[2] - 0.80, f: 0.37, sy: 0.0, kohd: 0.80, aukko: 14 }]], t);
  const tI = tL - 1.2;
  const u = (t - f3) / (tI - f3), kamU = t < f3 ? ulk : lasiin({ ...ulk, x: G[0], y: G[1] + 0.06, z: G[2] - 0.80 }, ulkoKam(Gq, L0, s), Gq, smooth(-0.15, 1, Math.min(u, 1)) * Math.min(u, 1) ** 0.35), saA = smooth(0.17, 0.55, G[2] - kamU.z);   // halkeama on lasissa: se jää taakse, kun kamera menee läpi
  const T = { tila: 'autio', valo: V, tahdet: 0.25 * her, ikkunat: [0, 0, 0, 0], lyhty: 0, eiPoytaa: true, hahmot: [], sade: lum, sadeO: { maara: 9000, koko: 0.034 }, pisteet: [{ p: [PORRAS[0] + 0.05, PORRAS[1] + 0.35, PORRAS[2] - 0.35], v: ker(lin('#FFB45C'), 4.0 * heh), r: 0.95 }],
    lisat: [...kuulaEsine(PORRAS[0], maaY(PORRAS[0], PORRAS[2]) - 0.02, PORRAS[2], RK, PIHA_SISUS(sisT), { hehku: 1.3 * heh, saro: sk.saro, saroK: 0.8 * saA }), { l: 'kuva', kuva: sk.naky, alfa: saA, x: G[0], y: G[1] - RK, z: G[2] - 0.004, w: 2 * RK, h: 2 * RK, omavalo: 0.7, savy: ker([1, 1, 1], 0.55 * her), sumuK: 0 }, { l: 'laikka', z: 10.6, x: PORRAS[0], pz: PORRAS[2] - 0.35, w: 3.4, d: 2.2, v: [...ker(lin('#FFB45C'), 1.0), 0.5 * heh], pot: 1.8, lisa: 1 }, ...jaljet(pol, smooth(c('aksentti_A_073') - 0.5, c('aksentti_A_073') + 0.3, t) > 0 ? 2 : 2)] };
  if (t < f3) return { maailma: pihaMaailma(T), kam: ulk };
  if (u < 1) return { maailma: pihaMaailma({ ...T, linssi: [0, 0, 0, 0] }), kam: kamU };
  const kam = reitti([[tI, L0], [tS, { x: PIHA.poyta.x - 0.35, y: 1.75, z: -7.2, f: 0.37, sy: -0.01, kohd: 5.5, aukko: 10 }], [tH + 0.8, { x: PIHA.poyta.x - 0.12, y: 1.62, z: -5.4, f: 0.37, sy: 0.0, kohd: 3.7, aukko: 11 }], [tV + 1, { x: PIHA.poyta.x + 0.12, y: 1.56, z: -4.75, f: 0.37, sy: 0.0, kohd: 3.0, aukko: 12 }], [776, { x: PIHA.poyta.x + 0.22, y: 1.52, z: -4.5, f: 0.37, sy: 0.0, kohd: 2.8, aukko: 12 }]], t);
  return { maailma: pihaMaailma(sisT), kam };
}
const putoaa = {};
