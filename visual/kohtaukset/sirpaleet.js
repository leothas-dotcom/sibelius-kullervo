// sirpaleet.js – K20 Taivas särkyy (käsikirjoitus v6). Kuva, jossa olimme, hajoaa; jäljellä hän, punainen valo ja sirpaleet, joista jokainen on yhä elävä maailma.
import { kuva, elava, lin, ker, sirpalePiste } from '../pino.js';
import * as M from '../maalaus.js';
import { pihaMaailma, PIHA, PIHA_SISUS, MAKI, MAKI_SISUS, makiY, VALOT, virta, hahmo, maaY, MAA, reitti, kulje, ikkunaPaikka, paikka, sammuu, syttyy, smooth, smoother, clamp, lerp } from '../maailmat.js';
import { ASENNOT, sekoitaAsento, kavely, piirraKasi } from '../keho.js';
import { ILMEET } from '../hahmo.js';
import { hash1 } from '../data.js';
import { ase, HIUT14 } from './piha.js';
import { k19, pov, IHSIS } from './kasissa.js';

const PUN = lin('#FF3A24'), PUNT = lin('#8E1512'), VIHR = lin('#A6E878'), X0 = -2.1;
const asp = 16 / 9;
// --- kuva hajoaa: säteittäiset palat halkeaman alkupisteestä, leikattu ruudun reunoihin -------------------------------
const O = [0.40, -0.14];
let PAL = null; function palat() {
  if (PAL) return PAL; PAL = []; const R = [0, 0.20, 0.46, 0.85, 1.45, 3.4], NS = [0, 7, 9, 11, 12];
  const leik = (p) => { for (const [a, s, r] of [[0, 1, asp * 1.01], [0, -1, asp * 1.01], [1, 1, 1.01], [1, -1, 1.01]]) { const o = []; for (let i = 0; i < p.length; i++) { const A = p[i], B = p[(i + 1) % p.length], da = r - s * A[a], db = r - s * B[a]; if (da >= 0) o.push(A); if (da * db < 0) { const u = da / (da - db); o.push([A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u]); } } p = o; if (p.length < 3) return []; } return p; };
  const n = 12, kul = (i, j) => (Math.PI * 2 * (i + 0.55 * (hash1((i % n) * 7 + 3) - 0.5))) / n, sad = (i, j) => (j === 0 ? 0 : R[j] * (1 + 0.34 * (hash1((i % n) * 13 + j * 31) - 0.5)));
  const pt = (i, j) => [O[0] + Math.cos(kul(i)) * sad(i, j), O[1] + Math.sin(kul(i)) * sad(i, j)];
  for (let j = 0; j < 5; j++) for (let i = 0; i < n; i++) { const osat = j === 0 ? [[pt(i, 0), pt(i, 1), pt(i + 1, 1)]] : hash1(i * 5 + j) > 0.55 ? [[pt(i, j), pt(i, j + 1), pt(i + 1, j + 1), pt(i + 1, j)]] : [[pt(i, j), pt(i, j + 1), pt(i + 1, j + 1)], [pt(i, j), pt(i + 1, j + 1), pt(i + 1, j)]]; for (const o of osat) { const p = leik(o); if (p.length < 3 || p.length > 8) continue; const c = [0, 1].map((k) => p.reduce((s, q) => s + q[k], 0) / p.length); PAL.push({ p, c, i: PAL.length }); } }
  return PAL;
}
function pirstaleet(S, t, k0, t0) {   // k0 = kamera hajoamisen hetkellä; palat ovat maailmassa sen edessä
  const D0 = 1.7, f = k0.f, s = f * D0, out = []; if (t - t0 > 7.5) return null;
  for (const { p, c, i } of palat()) {
    const h = (k) => hash1(i * 17 + k), r = Math.hypot(c[0] - O[0], c[1] - O[1]), d = Math.max(0, t - t0 - 0.10 * r), dr = 1 - Math.exp(-d / 0.45), u = [(c[0] - O[0]) / (r + 0.05), (c[1] - O[1]) / (r + 0.05)];
    const vm = (0.10 + 0.22 * h(1)) * (d - 0.35 * dr), g = -0.17 * d * d * (0.7 + 0.6 * h(2)), dz = (-0.10 - 0.22 * h(3)) * (d - 0.3 * dr);
    const q = { x: k0.x + (c[0] - (k0.sx || 0)) * s + u[0] * vm, y: k0.y + (c[1] - (k0.sy || 0)) * s + u[1] * vm + 0.10 * dr * h(4) + g, z: k0.z + D0 + dz, yaw: (h(5) - 0.5) * 2.6 * (d - 0.3 * dr), nyok: (h(6) - 0.5) * 2.4 * (d - 0.3 * dr), kier: (h(7) - 0.5) * 0.9 * (d - 0.3 * dr) };
    const pts = p.map((a) => [(a[0] - c[0]) * s, (a[1] - c[1]) * s]); out.push({ ...q, pts, s: p, v: pts.map((a) => sirpalePiste(q, a)), fas: 0.012 * smooth(0, 0.25, d) + 0.004, koko: 0.4, suih: 1.6 - 3.0 * Math.abs(q.yaw) - 1.5 * q.nyok, reunaV: [0.9 + 0.5 * smooth(0, 1, d), 0.75, 0.75].map((x) => x * smooth(0, 0.08, d + 0.03)), kiiltoV: ker([0.5, 0.42, 0.42], smooth(0, 0.3, d)) });
  }
  return out.sort((a, b) => b.z - a.z);
}
// --- suuret sirpaleet -------------------------------------------------------------------------------------------------
const muoto = (si, w, h, n = 7) => Array.from({ length: n }, (_, i) => { const a = Math.PI * 2 * (i + 0.45 * (hash1(si * 31 + i) - 0.5)) / n - Math.PI / 2 + 0.3 * hash1(si), r = 0.86 + 0.26 * hash1(si * 17 + i * 3); return [Math.cos(a) * w * r, Math.sin(a) * h * r]; });
const kammenSisus = (tr) => ({ keski: [0.1, 3.1, -1.0], sade: 1, maailma: (kam) => { const m = MAKI_SISUS({ hiut: null, tahdet: 0.4, lisat: [{ l: 'kuva', kuva: kuva('jkasi2', 1500, 1500, (x) => piirraKasi(x, { ranne: [450, 1290], suunta: [-0.10, -0.995], H: 1050, peili: -1, muoto: 4.6, kierto: 62 })), x: 0.55, y: -0.9, z: -0.6, w: 7.2, h: 7.2, savy: [1.0, 0.9, 0.85], omavalo: 0.25, sumuK: 0 }, { l: 'kehra', x: 0.0, y: 2.9, z: -0.7, r: 3.2, v: [0.5, 0.36, 0.2, 0.5], pot: 2.2 }] }).maailma({ ...kam }); return m; } });
let TH = null;
export function k20(S, t, tr) {
  const c = (i) => S.cue(i).aika, t0 = c('subito_f_024'), tI = c('aksentti_A_057'), tS = c('fermaatti_047'), tM = c('aksentti_A_062'), tA = c('ritardando_012'), tD = c('dim_kaari_004'), tK = c('cresc_aalto_054'), tV = c('fermaatti_049'), tP = c('aksentti_A_071'), tO = c('pudotus_005'), t1 = c('hiljaisuus_008');
  if (!TH || TH.S !== S) TH = { S, v: S.voima((x) => 0.05 + 0.20 * S.pehmea('orkesteri_aanekkyys', 0.2, 1.2)(x), { massa: 1.4, kitka: 1.0 }) }; const th = (x) => TH.v.paikka(x), e = S.pehmea('orkesteri_aanekkyys', 0.2, 1.0)(t);
  // askel kerrallaan: jalka osuu lumeen iskulla
  const ask = ['ritardando_012', 'aksentti_A_063', 'aksentti_B_246', 'aksentti_A_064', 'aksentti_A_066', 'aksentti_B_247', 'aksentti_A_067', 'aksentti_A_068'].map(c), st = (x) => ask.reduce((s, a) => s + smoother(a - 0.80, a + 0.02, x), 0), X1 = X0 + ask.length * 0.53;
  const ov = { x: X1 + 2.75, z: 2.1, yaw: -0.20 }, xr = ov.x - 0.62, zr = ov.z + 0.62 * Math.tan(-ov.yaw) * -1, pol = [[tK + 0.35, X1, 0], [tP - 2.2, xr, zr + 0.05], [tP + 0.6, xr + 0.25, zr + 1.5]], q = kulje(pol, tr), kav = tr > tK, x = kav ? q.x : X0 + 0.53 * st(tr), z = kav ? q.z : 0;
  const pun = syttyy(t, c('aksentti_A_053'), 0.35) * (0.72 + 0.5 * e) * (1 - 0.6 * smooth(tK, tV + 1, t)) * sammuu(t, tO - 0.25, 0.22), vih = syttyy(t, tV - 0.05, 0.9) * sammuu(t, tP + 0.05, 0.30), kesK = smooth(tK - 0.5, tK + 1.2, t);
  let a = ase(tr, [[0, { ...ASENNOT.tuulessa, s1: 9, olat: 0.3, kE: 1, kT: 1, paa: -14, ilme: { ...ILMEET.raivo, luomiAukko: 0.7 } }], [tI - 0.6, { ...ASENNOT.tuulessa, paa: -10, ilme: 'ihmetys' }, 1.4], [tS - 0.2, { ...ASENNOT.seisoo, paa: -12, kaula: 4, ilme: 'orpo' }, 1.4], [tM + 2.5, { ...ASENNOT.seisoo, paa: 8, kaula: 14, s1: 8, s2: 14, ilme: 'suru' }, 2.0]]);
  if (tr > ask[0] - 0.9) { const m = st(tr) * 0.53, pt = kav ? m + q.matka : m; a = sekoitaAsento(a, { ...kavely(pt / 1.06), s1: 10, s2: 14, paa: 10, kaula: 14, ilme: 'uupumus' }, smoother(ask[0] - 0.9, ask[0] - 0.1, tr)); if (kav) a = sekoitaAsento({ ...ASENNOT.seisoo, paa: -4, ilme: 'ihmetys' }, { ...kavely((m + q.matka) / 1.06), s1: 5, paa: -4, ilme: 'ihmetys' }, Math.max(q.k, 1 - smoother(tK, tK + 0.5, tr))); }
  const Xc = kav ? X1 : x, R = 8.0, hy = maaY(x, z) - 0.03;
  const reunaV = [1.5 * pun + 0.15, 0.30 * pun + 0.16, 0.24 * pun + 0.20], kiiltoV = [0.45 * pun, 0.10 * pun, 0.08 * pun];
  const iso = (i, ti, ps0, w, h, y, sisus, r, o = {}) => { const ps = ps0 * Math.PI / 180 - (th(t) - th(ti)) * 0.92, pal = syttyy(t, ti - 0.02, 0.30) * sammuu(t, tO - 0.3, 0.2), zz = R * Math.cos(ps) * (o.R || 1), yaw = -0.55 * ps + 0.22 * Math.sin(th(t) * 1.1 + i * 2); if (Math.abs(ps) > 1.75) return null; return { l: 'sirpale', x: Xc + R * (o.R || 1) * Math.sin(ps), y: y + 0.18 * Math.sin(th(t) * 1.7 + i), z: zz, yaw, nyok: 0.05 * Math.sin(th(t) + i), kier: 0.10 * Math.sin(th(t) * 0.8 + i * 1.7), pts: muoto(i + 3, w, h), sisus: pal > 0.03 ? sisus : null, r, savy: pal > 0.03 ? ker([1.05, 0.95, 0.95], pal) : [0.10, 0.02, 0.03], paksuus: 0.16, fas: 0.16, koko: 2.6, suih: 1.4 * Math.sin(th(t) * 1.3 + i), reunaV, kiiltoV: ker(kiiltoV, 0.6), alfa: 1, lahin: o.lahin }; };
  const hv = virta(S, t, {}), ihT = (o = {}) => ({ tila: 'ihanne', hiut: hv, perheT: { lumi: 0.9, halki: { aiti: 1, isa: 1, sisko: 1 } }, ...o }), ik = ikkunaPaikka(2), si = paikka('sisko');
  const suuret = [
    iso(0, tI, -6, 2.6, 3.4, 3.6, { ...PIHA_SISUS(ihT({ perheT: null })), keski: [ik[0], ik[1] - 0.05, ik[2]], sade: 1.15 }, 2.6, { lahin: -1.2 }),
    iso(1, tS, -2, 2.4, 3.3, 3.5, { ...PIHA_SISUS(ihT()), keski: [si[0], si[1] + 0.52, si[2]], sade: 0.56 }, 3.0, { lahin: -0.6 }),
    iso(2, tM, 27, 3.0, 3.0, 4.0, { ...MAKI_SISUS({ tahdet: 0.5, revo: [0.10, 0.85, 0.50, 0.7], hiut: hv, hahmot: t > tM - 0.1 && t < tM + 14 ? [hahmo('maellaS', 1, { x: 0.0, z: -1.4, y: makiY(0, -1.4) - 0.03, asento: { ...ASENNOT.leveasti, paa: -20 }, suunta: -1 })] : [] }), keski: [0.2, 3.0, -1.0], sade: 3.4 }, 3.0, { lahin: -1, R: 1.05 }),
    iso(3, tM, 66, 2.5, 3.5, 3.6, kammenSisus(tr), 1.0, { lahin: -0.5 }),
    iso(4, c('aksentti_A_064'), 12, 2.7, 3.2, 3.6, { keski: [-0.3, 1.302, -4.4], sade: 0.135, maailma: () => pov(S, t, tr, { D: 0.4, sis: IHSIS(S, t), valo: 0.8, puristus: 1, sade: null }).maailma }, 3.0, { lahin: -0.3 }),
  ];
  // kesäsirpale on ovi: laskeutuu maahan ja jää odottamaan
  const tul = smoother(tD + 1.5, tK + 1.2, t), kiinni = smoother(tP - 0.05, tO - 0.05, t), hc = 2.35, go = maaY(ov.x, ov.z), ovX = lerp(ov.x + 8.5, ov.x, tul), ovY = go + hc + 1.6 * (1 - tul) - 0.10, ovYaw = lerp(-1.0, ov.yaw, tul) - 1.36 * kiinni;
  const xi = 1.70, zi = -3.7, gi = maaY(xi + xr - ov.x, zi + zr - ov.z), yi = ovY - (maaY(xr, zr) - gi), sis = kav && z > ov.z - (x - ov.x) * Math.tan(-ovYaw) * -1 - 0.02 && tr > tP - 3.2;
  const ai = paikka('aiti'), kesT = { tila: 'kesa', ikkunat: [0, 0, 0, 0], lyhty: 0, hiut: HIUT14(S, t), perheT: { elaa: true, huoju: t * 1.2, kiilto: 0, paat: { aiti: -0.65 * smoother(tV - 0.2, tV + 1.5, t) } }, pisteet: [{ p: [ai[0] - 0.4, ai[1] + 0.9, ai[2] - 0.8], v: ker(VIHR, 1.6 * vih), r: 1.4 }], hahmot: sis ? [hahmo('kull', tr, { x: xi + x - ov.x, z: zi + z - ov.z, y: maaY(xi + x - ov.x, zi + z - ov.z) - 0.03, asento: a, suunta: 1 })] : [] };
  const ovi = tul > 0 && kiinni < 1 && { l: 'sirpale', x: ovX, y: ovY, z: ov.z + 1.5 * (1 - tul), yaw: ovYaw, kier: 0.12 * (1 - tul), pts: [[-1.55, -2.42], [1.62, -2.40], [1.86, -0.5], [1.44, 1.75], [0.35, 2.55], [-1.05, 2.12], [-1.80, 0.35]], sisus: kesK > 0.02 ? { keski: [xi, yi, zi], sade: 1, maailma: (kam) => pihaMaailma({ ...kesT, linssi: null }) } : null, r: 1, savy: kesK > 0.02 ? ker([1, 1, 1], kesK * sammuu(t, tO - 0.2, 0.15)) : [0.10, 0.02, 0.03], paksuus: 0.14, fas: 0.11, koko: 2.2, suih: 2.2 - 3.6 * tul, reunaV: [reunaV[0] * (1 - 0.6 * vih) + 0.5 * vih, reunaV[1] + 0.9 * vih, reunaV[2] + 0.4 * vih], kiiltoV: ker(kiiltoV, 0.6), lahin: -0.4 };
  const pienet = Array.from({ length: 15 }, (_, i) => { const h = (k) => hash1(i * 23 + k + 400), rr = 3.6 + 5.5 * h(1), an = h(2) * 6.283 - th(t) * (0.9 + 0.9 * h(3)) * (6 / rr), zz = rr * Math.cos(an), w = 0.25 + 0.65 * h(4) * h(4); if (zz < -3.2) return null; return { l: 'sirpale', x: Xc + rr * Math.sin(an) * 1.1, y: 0.9 + 5.4 * h(5) + 0.3 * Math.sin(th(t) * 2 + i), z: zz, yaw: th(t) * (2.2 * h(6) + 0.8) + i, nyok: 0.5 * Math.sin(th(t) * 1.6 + i), kier: h(7) * 6 + th(t) * (h(8) - 0.5) * 2, pts: muoto(i + 40, w, w * (1.1 + 0.9 * h(9)), 4 + (i % 3)), savy: [0.30 * pun, 0.05 * pun, 0.05 * pun], paksuus: 0.05, fas: 0.05, koko: w, suih: 2.0 * Math.sin(th(t) * 3 + i * 1.3), reunaV, kiiltoV: ker(kiiltoV, 2.0), alfa: 0.85 * smooth(0, 1, pun * 2 + 0.05) }; }).filter(Boolean);
  const pysty = [[-4.6, 1.2, 0.9, 0.35], [-0.6, 3.2, 1.3, -0.25], [1.2, -1.7, 0.55, 0.5], [4.2, 4.6, 1.6, 0.2], [-3.2, -2.1, 0.45, -0.4], [7.4, 0.2, 1.0, -0.3]].map(([px, pz, h, k], i) => ({ l: 'sirpale', x: px, y: maaY(px, pz) + h * 0.70, z: pz, yaw: 0.6 * Math.sin(i * 2.1), kier: k, pts: [[-0.22 * h, -h * 0.75], [0.26 * h, -h * 0.70], [0.30 * h, h * 0.2], [0.05 * h, h], [-0.24 * h, h * 0.35]], savy: [0.35 * pun, 0.06 * pun, 0.06 * pun], paksuus: 0.05, fas: 0.05, koko: h, suih: 1.2 * Math.sin(th(t) + i), reunaV, kiiltoV, alfa: 0.9 * smooth(0, 0.6, pun) }));
  const poly = ask.map((s) => t - s).filter((d) => d > 0 && d < 3).map((d, i, L) => ({ l: 'kehra', x: x + 0.15, y: hy + 0.08 + 0.3 * d, z: z - 0.1, r: 0.35 + 0.8 * d, ry: 0.14 + 0.35 * d, v: [0.55 * pun + 0.1, 0.18, 0.2, 0.55 * Math.exp(-d / 0.5) * smooth(0, 0.06, d)], pot: 1.4, lisa: 0 }));
  const kam = reitti([[t0, { x: X0 + 0.5, y: 1.7, z: -8.8, f: 0.37, sx: 0, sy: -0.34, kohd: 8.8, aukko: 5 }], [c('accelerando_011'), { x: X0 + 0.45, y: 1.65, z: -8.4, f: 0.37, sx: 0, sy: -0.34, kohd: 8.4, aukko: 5 }], [tI, { x: X0 + 0.3, y: 1.6, z: -7.4, f: 0.37, sx: 0, sy: -0.38, kohd: 7.4, aukko: 5 }], [tM, { x: X0 + 0.2, y: 1.5, z: -6.6, f: 0.37, sx: 0, sy: -0.40, kohd: 6.6, aukko: 5 }], [tA - 1, { x: X0 + 0.3, y: 1.5, z: -6.4, f: 0.37, sx: 0, sy: -0.36, kohd: 6.4, aukko: 5 }], [ask[3], { x: X0 + 2.1, y: 1.45, z: -5.6, f: 0.37, sx: 0, sy: -0.32, kohd: 5.6, aukko: 5 }], [ask[6], { x: X0 + 3.7, y: 1.5, z: -5.4, f: 0.37, sx: 0, sy: -0.28, kohd: 5.4, aukko: 5 }], [tK, { x: X1 + 1.0, y: 1.6, z: -7.6, f: 0.37, sx: 0, sy: -0.26, kohd: 8.0, aukko: 4 }], [tV + 1, { x: X1 + 1.5, y: 1.6, z: -7.0, f: 0.37, sx: 0, sy: -0.22, kohd: 8.6, aukko: 4 }], [tP - 1.2, { x: ov.x - 0.15, y: 1.65, z: -4.4, f: 0.37, sx: 0, sy: -0.18, kohd: 8.0, aukko: 4 }], [tO + 0.4, { x: ov.x - 0.05, y: 1.65, z: -3.9, f: 0.37, sx: 0, sy: -0.18, kohd: 7.6, aukko: 4 }]], t);
  const k0 = { x: X0 + 0.5, y: 1.7, z: -8.8, f: 0.37, sx: 0, sy: -0.34 }, pal = pirstaleet(S, t, k0, t0), ek = pal && k19(S, t0 - 0.02, t0 - 0.02), val = sammuu(t, tO - 0.25, 0.22);
  const tasot = [
    { l: 'taivas', z: 11.5, ala: ker(PUNT, 0.40 * pun + 0.02), keski: ker(lin('#3A0A16'), 0.34 * pun + 0.05), yla: ker(lin('#160611'), (0.6 + 0.4 * pun) * val), rajat: [-1.5, 3.0, 11], lamppu: [Xc - 3.5, -0.2, 3.8, 0.42 * pun], lamppuV: ker(PUN, 0.55), tahdet: 0.25 * val },
    { l: 'maa', z: 10.9, rect: [-17, -12.5, 17, 9.6], kuva: kuva('maa_autio', 3400, 2210, (c2, w, h) => M.maa(c2, w, h, {})), timantti: 0.6, sumuK: 1 },
    { l: 'laikka', z: 10.65, x, pz: z, w: 1.6, d: 0.7, v: [0.02, 0.0, 0.0, sis ? 0 : 0.6] }, vih > 0.01 && { l: 'laikka', z: 10.6, x: ov.x - 0.3, pz: ov.z - 1.7, w: 5.5, d: 4.2, v: [...ker(VIHR, 0.9), 0.55 * vih], pot: 1.5, lisa: 1 },
    ...suuret, ...pienet, ...pysty, ovi, ...poly,
    !sis && hahmo('kull', tr, { x, z, y: hy, asento: a, suunta: 1, tuuli: 0.15 + 0.35 * e * (1 - kesK) }),
    { l: 'hiutaleet', keski: [Xc, -0.8, 0.5], sade: 10, korkeus: 11, maara: 900, koko: 0.075, aine: 5, siemen: 21, valke: 9, vaalea: [1, 0.80, 0.78], tumma: [0.30, 0.08, 0.10], virta: hv }, { l: 'hiutaleet', keski: [Xc, -0.8, 0.5], sade: 11, korkeus: 12, maara: 9000, koko: 0.026, aine: 0, siemen: 22, valke: 0, vaalea: [1, 1, 1], tumma: [0.7, 0.6, 0.65], virta: hv },
  ].filter(Boolean);
  if (pal) tasot.push({ l: 'pirstale', z: kam.z + 0.5, jaa: true, sisus: ek, palat: pal });
  return { maailma: { valo: { ymp: ker([0.16, 0.05, 0.075], (0.35 + 0.7 * pun) * val), yla: ker([0.24, 0.055, 0.06], pun), sumuV: ker(PUNT, 0.34 * pun), sumu: [0.055, 9], pisteet: [{ p: [Xc - 3.4, 2.4, 2.6], v: ker(PUN, 2.3 * pun), r: 3.2 }, { p: [Xc + 2.5, 1.2, -3.0], v: ker(PUN, 0.55 * pun), r: 2.6 }, { p: [ov.x - 0.5, go + 1.6, ov.z - 1.3], v: ker(VIHR, 2.6 * vih), r: 1.9 }] }, maa: MAA, tasot, linssi: ker([0.035, 0.0011, 0.006, 0.7], smooth(t0 + 0.4, t0 + 3, t)) }, kam };
}
