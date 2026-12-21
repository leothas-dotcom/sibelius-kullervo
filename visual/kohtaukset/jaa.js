// jaa.js – K11 Jää, K12 Hän lyö jäätä, K13 Uppoaa (käsikirjoitus v6). Poikkileikkaus: yllä yö ja hän, jään alla syvyys, jonka pohjalla on kesä omassa pallossaan.
import { kuva, elava, lin, ker } from '../pino.js';
import * as M from '../maalaus.js';
import { PIHA, PIHA_SISUS, VALOT, virta, aani, hahmo, maaY, reitti, sammuu, syttyy, jousi, smooth, smoother, clamp, lerp } from '../maailmat.js';
import { ASENNOT, TOIMINNOT, sekoitaAsento } from '../keho.js';
import { rnd, hash1 } from '../data.js';
import { ase, ENSI, HIUT14, KESAVALO, HAN14 } from './piha.js';
import { lasiin, ulkoKam } from './kasissa.js';

export const JAA = { keski: [0, -3.4, 0], sade: 12.2, maa: { y0: 0, kaar: 0.002, kumpu: 0.0, zk: -3 }, G: [1.5, -7.6, 2.6], R: 2.3, ZF: -3.2 };
const HX = -0.5, HZ = JAA.ZF + 0.35, JPAK = 0.85;
let hal = null; const H = () => (hal ||= [M.halkeamat(5, 5, { x: 0.5, y: 0.0, pituus: 0.20, kulma: Math.PI / 2, levitys: 2.6 }), M.halkeamat(15, 7, { x: 0.5, y: 0.0, pituus: 0.34, kulma: Math.PI / 2, levitys: 2.9 }), M.halkeamat(25, 9, { x: 0.5, y: 0.0, pituus: 0.55, kulma: Math.PI / 2, levitys: 3.05 })]);
function syvyys(c, w, h) {
  c.fillStyle = M.lg(c, 0, 0, 0, h, [[0, '#17375A'], [0.25, '#134A66'], [0.55, '#1E7A78'], [0.8, '#4FAE86'], [1, '#A7DE9A']]); c.fillRect(0, 0, w, h); const R = rnd(3);
  for (let i = 0; i < 60; i++) { const x = R() * w, y = h * R(); c.fillStyle = M.rg(c, x, y, 0, w * 0.16, [[0, M.al(R() < 0.5 ? '#0B2A48' : '#8FE0B8', 0.10)], [1, M.al('#000000', 0)]]); c.fillRect(0, 0, w, h); }
}
function jaareuna(c, w, h) {   // jään poikkileikkaus: kirkas yläreuna, jäätyneet kuplat kolmen ryhmissä
  const R = rnd(8); c.fillStyle = M.lg(c, 0, 0, 0, h, [[0, 'rgba(240,248,255,0.98)'], [0.05, 'rgba(190,220,245,0.80)'], [0.35, 'rgba(110,165,205,0.55)'], [0.8, 'rgba(120,185,205,0.42)'], [0.93, 'rgba(210,240,250,0.65)'], [1, 'rgba(210,240,250,0)']]); c.fillRect(0, 0, w, h);
  for (let i = 0; i < 130; i++) { const x = R() * w, a = 0.05 + 0.10 * R(); c.strokeStyle = `rgba(235,248,255,${a})`; c.lineWidth = 2 + 10 * R(); c.beginPath(); c.moveTo(x, h * 0.03); c.lineTo(x + (R() - 0.5) * 180, h * (0.4 + 0.5 * R())); c.stroke(); }
  for (let i = 0; i < 54; i++) { const x = (i + 0.5 * R()) * w / 54, y0 = h * (0.18 + 0.45 * R()); for (let k = 0; k < 3; k++) { const r = h * (0.030 + 0.030 * R()) * (1 + 0.35 * k), y = y0 + k * h * 0.13; c.fillStyle = M.rg(c, x, y, 0, r * 1.6, [[0, 'rgba(255,255,255,0.95)'], [0.7, 'rgba(225,242,255,0.75)'], [1, 'rgba(160,205,235,0.15)']], x - r * 0.4, y - r * 0.3); c.beginPath(); c.ellipse(x + (R() - 0.5) * 10, y, r * 1.6, r * 0.62, 0, 0, 7); c.fill(); } }
}
function kiila(c, w, h) { const g = c.createLinearGradient(0, h, 0, 0); g.addColorStop(0, 'rgba(255,255,255,0.85)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.filter = 'blur(14px)'; c.fillStyle = g; c.beginPath(); c.moveTo(w * 0.40, h); c.lineTo(w * 0.60, h); c.lineTo(w * 0.86, 0); c.lineTo(w * 0.14, 0); c.fill(); c.filter = 'none'; }
const LOHKOT = [[[0.03, 0.07], [0.34, 0.03], [0.70, 0.06], [0.97, 0.04], [0.90, 0.34], [0.96, 0.62], [0.74, 0.95], [0.50, 0.84], [0.24, 0.97], [0.08, 0.52]], [[0.05, 0.04], [0.48, 0.07], [0.95, 0.05], [0.99, 0.48], [0.83, 0.78], [0.62, 0.90], [0.36, 0.80], [0.13, 0.94], [0.02, 0.44]], [[0.02, 0.05], [0.40, 0.04], [0.93, 0.08], [0.86, 0.50], [0.92, 0.88], [0.55, 0.97], [0.30, 0.82], [0.12, 0.70]], [[0.08, 0.05], [0.62, 0.03], [0.98, 0.07], [0.94, 0.40], [0.72, 0.62], [0.68, 0.96], [0.32, 0.90], [0.04, 0.66]], [[0.03, 0.08], [0.55, 0.04], [0.96, 0.05], [0.88, 0.72], [0.60, 0.80], [0.42, 0.98], [0.16, 0.76], [0.09, 0.40]]];
function lohko(c, w, h, k = 0) {   // jäälohkare: särmikäs, sama aine kuin jään poikkileikkauksessa
  const P = LOHKOT[k].map(([x, y]) => [x * w, y * h]), R = rnd(4 + k * 7), n = P.length; c.save(); M.polku(c, P); c.clip();
  c.fillStyle = M.lg(c, 0, 0, 0, h, [[0, '#F6FBFF'], [0.10, '#C9E2F4'], [0.45, '#7DB4CF'], [1, '#3F8799']]); c.fillRect(0, 0, w, h);
  const m = [w * (0.25 + 0.5 * R()), h * (0.62 + 0.2 * R())]; for (let i = 0; i < n; i++) { const a = P[i], b = P[(i + 1) % n]; c.fillStyle = `rgba(${i % 2 ? '255,255,255' : '18,62,88'},${i % 3 === 0 ? 0.04 + 0.13 * R() : 0.02 + 0.04 * R()})`; M.polku(c, [a, b, m]); c.fill(); }
  for (let i = 0; i < 9; i++) { const x = w * (0.1 + 0.8 * R()), y = h * (0.25 + 0.3 * R()); for (let q = 0; q < 3; q++) { c.fillStyle = 'rgba(240,250,255,0.55)'; c.beginPath(); c.ellipse(x, y + q * h * 0.10, 12 + 8 * q, 5 + 2 * q, 0, 0, 7); c.fill(); } }
  c.restore(); c.strokeStyle = 'rgba(240,250,255,0.9)'; c.lineWidth = 5; c.lineJoin = 'round'; M.polku(c, P); c.stroke();
}
export function jaaMaailma(T) {
  // T: {valo 0..1 (alhaalta), sar [3] halkeamien pituudet, auki 0.. (s jään aukeamisesta), hahmot, hiut, kesaT, kuplat: virta, valahdys}
  const V0 = VALOT.autio, a = T.valo ?? 0.4, vl = lin('#B9F0A0'), G = JAA.G, auki = T.auki || 0, tr = Math.max(...(T.sar || [0]));
  const valo = { ymp: ker(V0.ymp, 0.95), yla: ker(V0.yla, 0.9), sumuV: lin('#0F2A44'), sumu: [0.012, 9], pisteet: [{ p: [HX + 0.3, -0.5, HZ - 0.9], v: ker(lin('#CFF5A8'), 1.7 * a), r: 1.5 }, { p: [G[0], G[1] + 2, G[2] - 3], v: ker(vl, 1.0 * a), r: 3.0 }] };
  const kam = T.kam || { x: 0, y: 1, z: -9 }, ala = kam.y < 0, vy = ala ? kam.y + (-kam.y) * (11.1 - kam.z) / (JAA.ZF - kam.z) + 0.02 : -0.1;   // vesi yltää jään reunan tasolle, kun kamera on pinnan alla
  const sek = [0.35 + 0.65 * a, 0.35 + 0.65 * a, 0.4 + 0.6 * a];
  const tasot = [
    { l: 'taivas', z: 11.5, ala: V0.ala, keski: V0.keski, yla: V0.tyla, rajat: V0.rajat, lamppu: [0, 14, 6, 0], tahdet: 0.6 },
    { l: 'kuva', kuva: kuva('takaseinaT', 4096, 1536, (c, w, h) => M.takaseina(c, w, h, {})), x: 0, y: -2.7, z: 11.2, w: 36, h: 13.5 },
    { l: 'kuva', kuva: kuva('syvyys', 1024, 1024, syvyys), x: 0, y: -17, z: 11.1, w: 44, h: 17 + vy, omavalo: 1, savy: ker(sek, 0.62), sumuK: 0 },
    ...[[-3.6, 0.16, 3.4], [-1.1, 0.05, 2.6], [1.6, -0.04, 3.0], [4.0, -0.15, 3.6]].map(([dx, k, w], i) => ({ l: 'kuva', kuva: kuva('kiila', 512, 1024, kiila), x: G[0] + dx * 0.55, y: G[1] + 0.8, z: G[2] + 1.5 - i * 0.9, w, h: 8.6, kier: k, kesk: [G[0], G[1]], omavalo: 1, lisaava: true, savy: ker(vl, (0.10 + 0.05 * Math.sin((T.aika || 0) * 0.7 + i * 2)) * a), sumuK: 0 })),
    { l: 'kehra', x: G[0], y: G[1], z: G[2] + 0.1, r: 7.5, v: [...ker(vl, 0.55 * a), 0.55 * a], pot: 2.2 },
    { l: 'kuula', x: G[0], y: G[1], z: G[2], r: JAA.R, sisus: PIHA_SISUS({ tila: 'kesa', ikkunat: [0, 0, 0, 0], lyhty: 0, hiut: T.kesaH, perheT: { elaa: true, huoju: T.huoju || 0, kiilto: 0 }, hahmot: [], ...(T.kesaT || {}) }), envY: [0.10, 0.22, 0.22], envA: [0.05, 0.12, 0.10], heijastus: 0.6, jaa: true },
    !ala && { l: 'maa', z: JAA.ZF + 0.9, rect: [-17, JAA.ZF, 17, 10.8], kuva: kuva('jaapinta', 3000, 1300, jaapinta), alfa: 0.93, timantti: 0.7, sumuK: 0.6, verkko: [40, 24] },
    !ala && { l: 'laikka', z: JAA.ZF + 0.89, x: HX + 0.6, pz: 0.4, w: 9, d: 6.5, v: [...ker(vl, 0.9), 0.30 * a], pot: 1.6, lisa: 1 },
    auki <= 0 && { l: 'kuva', kuva: kuva('jaareuna', 4096, 220, jaareuna), x: 0, y: -JPAK, z: JAA.ZF, w: 30, h: JPAK + 0.01, omavalo: 0.55, savy: [0.42 + 0.5 * a, 0.46 + 0.55 * a, 0.56 + 0.45 * a], sumuK: 0, jaa: true },
  ];
  if (tr > 0.002 && auki <= 0) tasot.push({ l: 'kuva', kuva: elava('jhal', 2600, 340, (T.sar || []).map((x) => Math.round(x * 60)).join('|'), (c, w, h) => H().forEach((q, i) => T.sar[i] > 0 && M.piirraHalkeamat(c, q, T.sar[i], w, w, [5, 6, 7][i], '#0E2C46', '#FFFFFF', 0.95))), x: HX, y: -JPAK * 1.1, z: JAA.ZF - 0.002, w: 7.2, h: 0.94, omavalo: 0.8, savy: [1 + a, 1.05 + a, 1 + 0.6 * a], sumuK: 0 });
  if (auki > 0) {   // jää aukeaa: lohkot kääntyvät ja keinuvat vedessä
    const n = 9; for (let i = 0; i < n; i++) { const u = (i - (n - 1) / 2), x = HX + u * 1.05 + Math.sign(u || 1) * 1.4 * (1 - Math.exp(-auki / 1.3)) * Math.exp(-Math.abs(u) / 3.2), k = (hash1(i + 5) - 0.5) * 1.5 * (1 - Math.exp(-auki / 0.8)) * Math.exp(-Math.abs(u) / 2.4) + 0.05 * Math.sin(auki * 1.6 + i); tasot.push({ l: 'kuva', kuva: kuva('lohko' + (i % 5), 640, 440, (c, w, h) => lohko(c, w, h, i % 5)), x, y: -0.86 + 0.10 * Math.sin(auki * 1.3 + i * 2) - 0.25 * Math.exp(-Math.abs(u)) * smooth(0, 1, auki), z: JAA.ZF + 0.02 * (i % 2), w: 1.24, h: 0.88, kier: k, kesk: [x, -0.4], omavalo: 0.35, savy: [0.6 + 0.5 * a, 0.65 + 0.5 * a, 0.75 + 0.4 * a], til: 0.4, sumuK: 0, jaa: i === 0 }); }
    for (const s of [-1, 1]) tasot.push({ l: 'kuva', kuva: kuva('jaareuna', 4096, 220, jaareuna), x: HX + s * (5.0 + 15), y: -JPAK, z: JAA.ZF + 0.03, w: 30, h: JPAK + 0.01, omavalo: 0.55, savy: [0.42 + 0.5 * a, 0.46 + 0.55 * a, 0.56 + 0.45 * a], sumuK: 0, peili: s < 0 });
  }
  tasot.push(...(T.hahmot || []), ...(T.lisat || []));
  // jäätyneet ja nousevat kuplat koko syvyydessä
  tasot.push({ l: 'hiutaleet', keski: [0.4, -12.5, 1.0], sade: 9.5, korkeus: 11.6, maara: T.kuplaM ?? 900, koko: 0.085, aine: 4, siemen: 9, valke: 0, vaalea: [1, 1, 1], tumma: [0.8, 0.95, 0.9], valo: { ymp: [0.30 + 0.35 * a, 0.42 + 0.45 * a, 0.45 + 0.35 * a], yla: [0.1, 0.1, 0.1], pisteet: [] }, virta: T.kuplat });
  if (T.hiut) tasot.push({ l: 'hiutaleet', keski: [0, -0.02, 2], sade: 11, korkeus: 9.5, maara: 9000, koko: 0.026, aine: 1, siemen: 11, valke: 6, vaalea: [1, 1, 1], tumma: ker(lin('#33456F'), 0.6), virta: T.hiut });
  if (T.pohja > 0.003) tasot.push({ l: 'kuva', kuva: kuva('pohjaT', 2000, 900, (c, w, h) => M.pohja(c, w, h, false)), x: 0, y: -21.5, z: -11.6, w: 30, h: 9.6, alfa: 0, sumuK: 0 });
  return { valo, maa: JAA.maa, tasot: tasot.filter(Boolean), linssi: T.linssi ?? [0.035, 0.0013, 0.006, 0.7] };
}
function jaapinta(c, w, h) { const R = rnd(6); c.fillStyle = '#2C4668'; c.fillRect(0, 0, w, h); for (let i = 0; i < 90; i++) { const x = R() * w, y = R() * h, r = w * (0.03 + 0.07 * R()); c.save(); c.translate(x, y); c.scale(2.4, 0.8); c.fillStyle = M.rg(c, 0, 0, 0, r, [[0, M.al(R() < 0.55 ? '#DDE9F8' : '#16304E', 0.55)], [1, M.al('#DDE9F8', 0)]]); c.beginPath(); c.arc(0, 0, r, 0, 7); c.fill(); c.restore(); } for (let i = 0; i < 40; i++) { c.strokeStyle = M.al('#CFE6F6', 0.35); c.lineWidth = 1.5 + 2 * R(); c.beginPath(); let x = R() * w, y = R() * h; c.moveTo(x, y); for (let k = 0; k < 7; k++) { x += (R() - 0.3) * w * 0.06; y += (R() - 0.5) * h * 0.07; c.lineTo(x, y); } c.stroke(); } }
const kuplavirta = (S, t, k = 1) => { const tri = S.pehmea('rytmi_trioli', 0.1, 0.7)(t); return { kierto: 0, vajoama: 0, ilmassa: 1, myrsky: 0.0 + 0.05 * tri * k, spin: 0, aika: t * 0.9 * (0.3 + 0.7 * k), tuuli: 0, nousu: 0 }; };
export const JAA_SISUS = (T) => ({ keski: JAA.keski, sade: JAA.sade, maailma: (kam) => jaaMaailma({ ...T, kam, linssi: null }) });
const han = (tr, a, y = 0, o = {}) => hahmo('kull', tr, { x: HX, z: HZ, y: y - 0.02, asento: a, suunta: 1, ...o });

export function k11(S, t, tr) {
  const c = (i) => S.cue(i).aika, t0 = c('dim_aalto_025'), tP = c('cresc_kaari_006'), tV = c('cresc_aalto_030'), tW = c('harmonia_vaihto_072'), tA = c('aksentti_A_033'), tK = c('harmonia_vaihto_075'), tL = c('cresc_aalto_031'), t1 = c('matala_sisaan_012');
  const kohde = [1.35, 0.30], pohja = { ...ASENNOT.polvi, ilme: 'orpo' }; let a = ase(tr, [[0, { ...ASENNOT.seisoo, paa: 30, kaula: 22 }], [tP - 0.2, { ...ASENNOT.polvillaan, paa: 34, kaula: 26 }, 1.5], [tW - 0.4, pohja, 1.2], [tA - 0.2, { ...pohja, ilme: 'ihmetys' }, 0.8]]);
  const pyyh = smooth(tW - 0.3, tW + 0.2, t) * (1 - smooth(tW + 0.9, tW + 2.0, t)), val = 0.12 + 0.50 * smooth(tV, tA + 1, t) + 0.25 * smooth(tK, t1, t) + 0.2 * S.pehmea('taso', 0.4, 1.2)(t);
  const T = { valo: val, aika: t, hahmot: [han(tr, a)], kuplat: kuplavirta(S, t), hiut: virta(S, t, { lepo: 0.02, aani: 0.12 }), kesaH: HIUT14(S, t), huoju: t * 1.2, kesaT: { hahmot: [hahmo('kesaH', tr, { x: lerp(3.5, 0.4, smooth(tA - 0.1, tA + 5.5, t)), z: -3.4, y: maaY(1, -3.4) - 0.03, asento: ASENNOT.seisoo, suunta: -1, talvi: 0 })] },
    lisat: [pyyh > 0.01 && { l: 'kehra', x: HX + 0.45 + 1.2 * (t - tW + 0.3), y: 0.12, z: HZ - 0.1, r: 0.8, ry: 0.22, v: [0.7, 0.8, 1.0, 0.7 * pyyh], pot: 1.3, lisa: 0 }].filter(Boolean) };
  const kam = reitti([[t0, { x: 0.4, y: 1.3, z: -9.4, f: 0.37, sy: 0.02, kohd: 6.4, aukko: 8 }], [tP + 0.6, { x: 0.3, y: 0.3, z: -9.0, f: 0.37, sy: 0.05, kohd: 6.2, aukko: 7 }], [tA - 1.5, { x: 0.7, y: -3.4, z: -10.6, f: 0.37, sy: 0.04, kohd: 11, aukko: 5 }], [tA + 2.6, { x: 1.1, y: -5.6, z: -8.6, f: 0.37, sy: 0.02, kohd: 11.0, aukko: 4 }], [tL - 1.2, { x: 0.5, y: -1.3, z: -10.4, f: 0.37, sy: 0.02, kohd: 7.5, aukko: 6 }], [t1, { x: 0.1, y: 0.12, z: -8.0, f: 0.37, sy: 0.0, kohd: 5.2, aukko: 8 }]], t);
  T.kam = kam; return { maailma: jaaMaailma(T), kam };
}
export function k12(S, t, tr) {
  const c = (i) => S.cue(i).aika, t0 = c('matala_sisaan_012'), tN = c('aksentti_B_113'), p1 = c('aksentti_B_115'), p2 = c('aksentti_B_118'), p3 = c('aksentti_B_123'), tK = c('tasanne_ff_002'), tA = c('aksentti_A_034');
  const polku = [p1, c('aksentti_B_117') + 0.5, p2, p3], lyonti = tA - 0.05, uh = { ...ASENNOT.tuulessa, tuuliEdesta: 0, olat: 0.25, kE: 1, kT: 1, s1: 7, s2: 9, paa: 26, kaula: 24, ilme: 'paatos' };
  let a = ase(tr, [[0, { ...ASENNOT.polvi, ilme: 'ihmetys' }], [tN - 0.2, { ...uh, ilme: 'paatos' }, 1.8]]);
  for (const x of polku) { const n = smoother(x - 0.85, x - 0.24, tr) * (1 - smoother(x - 0.16, x + 0.02, tr)); if (n > 0) a = sekoitaAsento(a, { ...uh, ly: 4.03, s1: -3, s2: 2, jE: { ...uh.jE, x: 0.75, y: 1.15 }, ilme: 'raivo' }, n); }
  a = sekoitaAsento(a, { ...ASENNOT.polvillaan, paa: 10, ilme: 'raivo', vE: [-60, 110, 0], kE: 4 }, smoother(tK - 0.2, tK + 0.9, tr)); a = sekoitaAsento(a, { ...ASENNOT.polvi, ilme: { luomiAukko: 0.1 } && 'raivo' }, smoother(lyonti - 0.28, lyonti, tr));
  const e = S.pehmea('orkesteri_aanekkyys', 0.3, 1.4)(t), kas = (x, n = 2.2) => (t < x ? 0 : 1 - Math.exp(-(t - x) / (n / 3))), sar = [kas(p1), kas(p2), 0.45 * kas(p3) + 0.55 * kas(tK, 1.6)], val = 0.55 + 0.15 * sar[0] + 0.15 * sar[1] + 0.30 * smooth(c('cresc_aalto_034'), tA, t) + 0.35 * e;
  const isk = polku.concat([lyonti]).map((x) => t - x), poly = isk.map((d) => (d > 0 ? Math.exp(-d / 0.6) * smooth(0, 0.06, d) : 0));
  const T = { valo: val, aika: t, sar, hahmot: [han(tr, a)], kuplat: { ...kuplavirta(S, t, 1 + 2 * smooth(c('cresc_aalto_033'), tK, t)) }, hiut: virta(S, t, { lepo: 0.05, aani: 0.35 }), kesaH: HIUT14(S, t), huoju: t * 1.2, lisat: poly.map((p, i) => p > 0.01 && { l: 'kehra', x: HX + 0.25, y: 0.10 + 0.25 * isk[i], z: HZ - 0.1, r: 0.5 + 1.1 * isk[i], ry: 0.18 + 0.5 * isk[i], v: [0.7, 0.8, 1.0, 0.75 * p], pot: 1.4, lisa: 0 }).filter(Boolean) };
  const kam = reitti([[t0, { x: 0.1, y: 0.12, z: -8.0, f: 0.37, sy: 0.0, kohd: 5.2, aukko: 8 }], [tN + 1.5, { x: 0.2, y: 0.20, z: -8.6, f: 0.37, sy: 0.0, kohd: 5.8, aukko: 8 }], [p1 + 1, { x: 0.0, y: 0.42, z: -7.9, f: 0.37, sy: 0.0, kohd: 5.0, aukko: 9 }], [c('accelerando_006') + 2, { x: 0.6, y: -2.0, z: -11.2, f: 0.37, sy: 0.02, kohd: 8.2, aukko: 6 }], [p2 + 1, { x: 0.3, y: 0.25, z: -8.4, f: 0.37, sy: 0.0, kohd: 5.4, aukko: 8 }], [p3, { x: 0.1, y: 0.48, z: -7.5, f: 0.37, sy: 0.0, kohd: 4.6, aukko: 9 }], [tK, { x: -0.1, y: 0.42, z: -7.0, f: 0.37, sy: 0.0, kohd: 4.1, aukko: 10 }], [tA, { x: -0.1, y: 0.30, z: -6.6, f: 0.37, sy: 0.0, kohd: 3.7, aukko: 10 }]], t);
  kam.y += poly.reduce((s, p, i) => s + 0.03 * p * Math.sin(isk[i] * 26), 0);
  T.kam = kam; return { maailma: jaaMaailma(T), kam };
}
export function k13(S, t, tr) {
  const c = (i) => S.cue(i).aika, t0 = c('aksentti_A_034'), ker4 = ['aksentti_A_035', 'aksentti_A_036', 'aksentti_A_037', 'aksentti_A_038'].map(c), t1 = c('aksentti_A_039'), d = t - t0, dr = Math.max(0, tr - t0);
  // vajoaminen: painovoima, sitten veden vastus; hidastuu lempeäksi
  const vaj = 0.95 * dr + 1.7 * (1 - Math.exp(-dr / 0.55)) - 1.2 * (1 - Math.exp(-dr / 3)) * 0.0, y = -Math.min(vaj, 7.2 + 0.25 * dr * 0.2), x = HX + 1.5 * smoother(0.8, 9.5, dr), z = HZ + 1.4 * smoother(1, 9, dr);
  const kel = { ...ASENNOT.polvillaan, ly: 3.2, s1: -14, s2: -18, kaula: -14, paa: -20, jE: { ...ASENNOT.polvillaan.jE, x: 0.5, y: 1.3, k: 40 }, jT: { ...ASENNOT.polvillaan.jT, x: -0.6, y: 0.7 }, vE: [-96, 34, 10], vT: [84, 30, 0], kE: 0.4, kT: 0.4, ilme: 'uupumus' };
  const a = sekoitaAsento(sekoitaAsento(ASENNOT.polvi, kel, smoother(0, 1.6, dr)), { ...kel, vE: [-78, 44, 10], vT: [70, 42, 0], s1: -8 }, (0.5 + 0.5 * Math.sin(dr * 0.9)) * smoother(0.3, 2.2, dr));
  const kerr = ker4.reduce((s, x0) => s + 0.16 * syttyy(t, x0, 0.4), 0), val = 0.95 + kerr;
  const Gq = { x: JAA.G[0], y: JAA.G[1], z: JAA.G[2] }, s = JAA.R / PIHA.sade, ko = ulkoKam(Gq, ENSI, s), tM = t1 - 4.2;
  const alku = reitti([[t0, { x: -0.1, y: 0.30, z: -6.6, f: 0.37, sy: 0.0, kohd: 3.7, aukko: 10 }], [t0 + 2.6, { x: 0.2, y: -3.1, z: -8.4, f: 0.37, sy: 0.02, kohd: 5.6, aukko: 7 }], [tM, { x: 0.9, y: -5.8, z: -8.0, f: 0.37, sy: 0.02, kohd: 7.5, aukko: 6 }], [t1 + 3, { x: 1.4, y: -7.6, z: -7.6, f: 0.37, sy: 0.0, kohd: 9.5, aukko: 6 }]], t);
  let kam = alku; const uu = clamp((t - tM) / (t1 - tM)); if (uu > 0) { const e = uu * uu * (1.6 - 0.6 * uu); kam = lasiin({ ...alku }, ko, Gq, e); }
  const alfa = 1 - smooth(t1 - 1.9, t1 - 0.9, t);
  const T = { valo: val, aika: t, auki: Math.max(d, 0.001), hahmot: alfa > 0.01 ? [{ ...hahmo('kull', tr, { x, z, y: y - 0.02, asento: a, suunta: 1, tuuli: -0.4 + 0.2 * Math.sin(dr * 1.1), kier: 0.30 * smoother(0.3, 3, dr) + 0.10 * Math.sin(dr * 0.7), kesk: [x, y + 0.9], alfa, vesi: 0.7 }) }] : [], kesaT: { valo: { ...VALOT.kesa, ...KESAVALO(smooth(t1 - 1.3, t1, t)) }, hahmot: t > t1 - 1.2 ? [hahmo('kesaK', tr, { ...HAN14, y: maaY(HAN14.x, HAN14.z) - 0.03, suunta: 1, talvi: 0, alfa: smooth(t1 - 1.1, t1 - 0.25, t) })] : [] }, kuplaM: 1500, kuplat: { kierto: 0, vajoama: -0.05 * d - 0.10 * (1 - Math.exp(-d / 1.5)), ilmassa: 1, myrsky: 0.15 * Math.exp(-d / 3), spin: 0, aika: t, tuuli: 0, nousu: 0 }, kesaH: HIUT14(S, t), huoju: t * 1.2, hiut: d < 4 ? virta(S, t, {}) : null,
    lisat: roiske(d) };
  T.kam = kam; return { maailma: jaaMaailma(T), kam };
}
function roiske(d) {   // vesi ja jäänmurut lentävät ylös ja putoavat; ohut sumu jää hetkeksi
  if (d <= 0 || d > 3) return []; const h = (i, k) => hash1(i * 5 + k + 70), out = [];
  for (let i = 0; i < 70; i++) { const y = (1.6 + 4.2 * h(i, 1)) * d - 4.9 * d * d; if (y < -0.5) continue; out.push({ l: 'kehra', x: HX + (h(i, 0) - 0.5) * (0.9 + 3.4 * d), y, z: HZ - 0.4 + 0.5 * h(i, 3), r: 0.018 + 0.05 * h(i, 2) ** 2, v: [0.80, 0.95, 1.05, 0.9 * Math.exp(-d / 1.2)], pot: 0.6, lisa: 0 }); }
  for (let i = 0; i < 7; i++) { const e = 1 - Math.exp(-d / 0.5); out.push({ l: 'kehra', x: HX + (h(i, 4) - 0.5) * 2.6 * e, y: 0.15 + 0.8 * h(i, 5) * e, z: HZ - 0.2, r: (0.35 + 0.5 * h(i, 6)) * (0.5 + e), v: [0.45, 0.60, 0.75, 0.26 * Math.exp(-d / 0.7) * smooth(0, 0.1, d)], pot: 1.8, lisa: 0 }); }
  return out;
}
