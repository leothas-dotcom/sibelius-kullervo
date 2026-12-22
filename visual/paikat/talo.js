// paikat/talo.js – KYLÄN RAITTI (kohtaukset 11E–17D): katu.js:n puutalokatu suoraan edestä, ja rantakuvat 13C ja 16B (takaranta: nuotio, siluetit, rakettiteline). Omistaja: tuottaja.
import * as I from '../ilta.js';
import { koputus, hakkaa, olkapaa, kammenOveen } from '../teot.js';
import { teeKortti } from '../kortti.js';
import { piirraKatu, piirraJaljet, HAHMO, HOR, VR, yS, hahmo as katuHahmo, hoyry as katuHoyry } from '../kohtaukset/katu.js';
import { ISTUU, UHMA } from '../kohtaukset/k19.js';
const { kuva, elava, ker, M, VALO, PUNA, VIHR, VALK, taivas, maaTaso, maailma, ASENNOT, TOIMINNOT, kavely, sekoitaAsento, rnd, hash1, clamp, lerp, smooth, smoother, reitti, aika, matka, KAVELY_M, ILMEET, sekoita } = I;
const { lg, al, polku } = M, PI = Math.PI;
const MAA = { y0: 0, kaar: 0, kumpu: 0, zk: 0 };
const W0 = { kuu: { x: -58, y: 44, r: 3.2 }, otava: { x: 34, y: 46, w: 30 } }, YO = { ...VALO.yo, ymp: ker(VALO.yo.ymp, 1.30), yla: ker(VALO.yo.yla, 1.55) };
export const kutsuAika = (k) => aika('patarumpukutsu') + k * (aika('lapimurto') - aika('patarumpukutsu')) / 16, LYONTI = () => (aika('lapimurto') - aika('patarumpukutsu')) / 16 / 9;   // patarummun kutsu 16 kertaa, kolme lyöntiä

// ================================================================ RANTA (x 13–24): nuotio, juhlijoiden siluetit ja heidän varjonsa lumella, penkki ja mukit, rakettiteline
export function takaranta(T, t) { const el = T.ranta ?? 1; if (el < 0.01) return []; const out = [], F = [16.6, 2.6], lep = 0.88 + 0.08 * Math.sin(t * 7.3) + 0.05 * Math.sin(t * 13.1);
  out.push({ l: 'kehra', x: F[0], y: 1.1, z: F[1], jz: 3.2, r: 4.6, v: [1.0 * lep, 0.50 * lep, 0.17 * lep, 0.50 * el], pot: 3.0 }, { l: 'laikka', z: 99, x: F[0], pz: 0.2, w: 15, d: 9, v: [1.0, 0.55, 0.22, 0.55 * lep * el], pot: 1.5, lisa: 0.8 }, I.liekki('n1', F[0] - 0.2, 0.55, F[1], 1.9, t, el), I.liekki('n2', F[0] + 0.45, 0.45, F[1] + 0.02, 1.5, t + 3.1, el));
  // juhlijat: kuusi mustaa siluettia puolikaaressa nuotion ääressä; varjo alkaa jaloista ja osoittaa nuotiosta poispäin (sama kuva kaadettuna)
  const H = [[14.5, 2.2, 1.72, 0], [15.15, 1.45, 1.60, 1], [15.95, 1.05, 1.82, 2], [17.2, 1.0, 1.55, 0], [17.9, 1.6, 1.85, 1], [18.8, 2.3, 1.66, 2]]; H.forEach(([x, z, h, m], i) => { const q = I.juhlija('talo' + i, x, z, { h, m, suunta: x < F[0] ? 1 : -1, alfa: el }), d = Math.hypot(x - F[0], z - F[1]), L = 1.95 + 0.12 * Math.sin(t * 0.5 + i), huoj = 0.05 * Math.sin(t * (0.8 + 0.13 * i) + i * 2.2); out.push({ l: 'heitto', kuva: q.kuva, x, y: 0, w: q.w, h: q.h, pz: z, z: 98, maa: 0, suunta: [(x - F[0]) / d * L + huoj, (z - F[1]) / d * L], v: [0.05, 0.05, 0.18, 0.80 * el * lep], peh: [0.8, 0.7, 0.06] }, q); });
  // penkki ja höyryävät mukit
  out.push({ l: 'kuva', kuva: kuva('rantapenkki', 640, 230, (c, w, h) => { c.fillStyle = '#6B4A44'; c.fillRect(w * 0.08, h * 0.42, w * 0.05, h * 0.58); c.fillRect(w * 0.87, h * 0.42, w * 0.05, h * 0.58); c.fillStyle = '#9A6E58'; c.fillRect(0, h * 0.34, w, h * 0.12); for (const [x, q] of [[0.18, '#E9E2D6'], [0.34, '#7E95C4'], [0.70, '#D9B467'], [0.82, '#E9E2D6']]) { c.fillStyle = q; c.beginPath(); c.roundRect(w * x, h * 0.10, w * 0.055, h * 0.25, 5); c.fill(); c.strokeStyle = q; c.lineWidth = 6; c.beginPath(); c.arc(w * (x + 0.062), h * 0.22, 12, -1.4, 1.4); c.stroke(); } }), x: 12.0, y: -0.01, z: 0.2, jz: 0.9, w: 1.7, h: 0.61 }); for (const x of [11.48, 11.75, 12.40]) out.push(I.savu([x, 0.58, 0.2], t, Math.floor(t / 2.1) * 2.1 - 2.1, { kesto: 2.6, r: 0.03, k: 0.22, nousu: 0.22 }));
  // rakettiteline: lauta ja kuusi keppiä, niissä raketit. T.lahteneet = montako on jo lähtenyt
  out.push({ l: 'kuva', kuva: kuva('teline' + (T.lahteneet ?? 0), 620, 560, (c, w, h) => { c.strokeStyle = '#5E4238'; c.lineWidth = 16; c.lineCap = 'round'; for (const [a, b] of [[0.10, 0.02], [0.90, 0.98]]) { c.beginPath(); c.moveTo(w * a, h * 0.55); c.lineTo(w * b, h * 0.98); c.stroke(); } c.fillStyle = '#7C5A4A'; c.fillRect(w * 0.05, h * 0.54, w * 0.90, h * 0.05); for (let i = 0; i < 6; i++) { if (i < (T.lahteneet ?? 0)) continue; const x = w * (0.14 + 0.145 * i); c.strokeStyle = '#C9A98A'; c.lineWidth = 7; c.beginPath(); c.moveTo(x, h * 0.92); c.lineTo(x, h * 0.30); c.stroke(); c.fillStyle = ['#5B7BC0', '#D9B467', '#7E95C4', '#E9E2D6', '#C9A35A', '#5B7BC0'][i]; c.fillRect(x - 15, h * 0.16, 30, h * 0.24); polku(c, [[x - 17, h * 0.16], [x + 17, h * 0.16], [x, h * 0.05]]); c.fill(); } }), x: 21.4, y: -0.01, z: 0.6, jz: 0.95, w: 1.75, h: 1.58 });
  return out; }
const kaukaa = () => [ ['tA', 121, 260, 11, 3, 0.80, '#1E2D5E', '#2A3C74', 0], ['tB', 112, 200, 7.5, 8, 0.80, '#1A2752', '#243566', 0.10], ['tC', 104, 170, 5.2, 12, 0.72, '#142046', '#1C2B58', 0.20] ].map(([n, z, w, h, s, a, v1, v2, puut]) => ({ l: 'kuva', kuva: kuva('selT' + n, 4096, Math.round(4096 * h / w * 1.5), selanne(s, a, v1, v2, puut)), x: 0, y: -0.2, z, w, h, sumuK: 0.2, omavalo: 0.75 }));
function selanne(siemen, a, vari, ala, puut) { return (c, w, h) => { const R = rnd(siemen), n = 260, ps = [[0, h]]; for (let i = 0; i <= n; i++) { const u = i / n; ps.push([u * w, h * (0.96 - a * (0.42 + 0.30 * Math.sin(u * 5.1 + siemen) + 0.17 * Math.sin(u * 11.7 + siemen * 2) + 0.08 * Math.sin(u * 25)))]); } ps.push([w, h]); polku(c, ps); c.fillStyle = lg(c, 0, h * (1 - a), 0, h, [[0, vari], [1, ala]]); c.fill(); if (puut) { c.fillStyle = vari; for (let i = 0; i < w / (h * puut * 0.5); i++) { const x = R() * w, j = Math.floor(x / w * n), y = ps[j + 1][1] + h * 0.02, H = h * puut * (0.5 + 0.7 * R()); polku(c, [[x, y - H], [x + H * 0.2, y], [x - H * 0.2, y]]); c.fill(); } } }; }
function pihaMaa(c, w, h) { c.fillStyle = lg(c, 0, 0, 0, h, [[0, '#8FA4D6'], [0.25, '#B7C6EA'], [1, '#DCE5F8']]); c.fillRect(0, 0, w, h); const R = rnd(17); for (let i = 0; i < 520; i++) { const y = h * R(), x = R() * w, a = w * (0.006 + 0.03 * R()), b = h * (0.003 + 0.010 * R()); c.fillStyle = al(i % 3 ? '#F4F8FF' : '#8EA3D2', i % 3 ? 0.40 : 0.22); c.beginPath(); c.ellipse(x, y, a, b, 0, 0, 2 * PI); c.fill(); } }
const POLKU_MONTA = [[-2.75, -0.1], [-3.0, -1.3], [-1.6, -2.35], [2.0, -2.75], [6.5, -2.70], [10.0, -2.0], [12.8, -0.7], [15.5, 0.2]];
const monet = () => [0, 1, 2, 3, 4].flatMap((i) => I.jaljetPolku(POLKU_MONTA.map(([x, z]) => [x, z + (i - 2) * 0.24]), { siemen: i * 13, haja: 0.16, vali: 0.60 + 0.03 * i, alku: 0.1 + 0.13 * i, z: 90, alfa: 0.95, vari: [0.80, 0.84, 1.0] }));
const rantaMaailma = (T, t) => maailma(T.V || YO, MAA, [taivas(T.V || YO, 130, -1, 74, W0), kaukaa(), maaTaso('taloPiha', [-120, -9, 120, 104], 103, { px: 3400, piirto: pihaMaa, verkko: [20, 40], sumuK: 0.6 }), monet(), T.takana, takaranta(T, t)], [{ p: [16.6, 1.5, 0.2], v: [1.7, 0.95, 0.42], r: 4.2 }]);

// ================================================================ yhteiset
const seis = { ...ASENNOT.tuulessa, tuuliEdesta: 0, kE: 0.35, kT: 0.35, jE: [0.30, 0.28, 0], jT: [-0.34, 0.28, 0], ly: 4.03, s1: 0, s2: 3, kaula: 6, paa: 0, helmaTuuli: 0.6 };
const pulssi = (d, a = 0.05, b = 0.12) => (d < -a || d > b * 6 ? 0 : d < 0 ? smooth(-a, 0, d) : Math.exp(-d / b));
const laulaaIlme = (S, t, k = 1) => { const a = 0.5 + 0.5 * Math.sin(t * 2.3) * Math.sin(t * 0.9 + 1); return { ...ILMEET.lepo, luomiAukko: 0.42, suuAukko: 0.10 + 0.26 * a * k, suuLeveys: -0.25, leukaAlas: 0.16 * a * k, kulmaSisa: 0.35, katseY: -0.1 }; };

// ================================================================ RAITTI (katu.js vanhalla 2D-kehyksellä, kortti.js)
// Koordinaatit: sommitelma 1920 × 1080, hahmo 125 px = 1,8 m (69 px/m). Juhlatalo T4: ovi x 1385 (1353..1417, kynnys y 800), portaat 802/812/822, katu (jalat) 850.
// Ovella hahmo, portaat ja ovi ovat samassa tasossa (D ≈ 1), joten käsi osuu oveen joka kuvakoossa. Kamera: kortin zoom + keskipiste.
const R_VALO = { kohti: [-0.85, -0.35], vari: '#C9D8F0', varjo: '#2A3560', heitto: [0.5, 0.1], reuna: 0.45, savy: 0.3 };
const R_D = { portaat: 0.9985, lyhty: 0.9984, jaljet: 0.9982, hahmo: 0.998 };
const R_TALOT = { T1: { laji: 'sininen' }, T5: { laji: 'valkoinen' }, T4: { laji: 'okra', kortin: false } };
const Y_KATU = 850, Y_OVI = 802, PXM = HAHMO.korkeus / 1.8, SYKLI = KAVELY_M * PXM;
const X_KOP = 1359, X_HAK = 1366, X_OLKA = 1362, X_KAMMEN = 1361;   // hahmon origo ovella: rystyset / nyrkit / olka / kämmen ovessa
let NYT = null, PIIRTO = null, R_S = null;
function lyhtyR(K, tr) {   // etualan katulyhty (sama kuin k18.js:ssä)
  K.taso(R_D.lyhty, (c) => {
    const x = 330, y0 = 843, h = 250, f = 1 + 0.03 * Math.sin(tr * 5.3) + 0.015 * Math.sin(tr * 11.7), ly = y0 - h - 6;
    c.globalAlpha = 0.26 * f; c.fillStyle = '#F0B766'; c.beginPath(); c.ellipse(x, y0 + 14, 170, 24, 0, 0, 2 * PI); c.fill(); c.globalAlpha = 0.2 * f; c.beginPath(); c.ellipse(x, y0 + 14, 105, 14, 0, 0, 2 * PI); c.fill(); c.globalAlpha = 1;
    c.fillStyle = '#10172E'; c.fillRect(x - 5, y0 - h, 10, h); c.fillRect(x - 14, y0 - 12, 28, 12); c.fillRect(x - 9, y0 - 24, 18, 12); c.fillRect(x - 20, ly, 40, 8);
    c.beginPath(); c.moveTo(x - 24, ly); c.lineTo(x + 24, ly); c.lineTo(x + 16, ly - 14); c.lineTo(x - 16, ly - 14); c.closePath(); c.fill(); c.fillRect(x - 3, ly - 22, 6, 9);
    c.fillStyle = '#F7C46A'; c.fillRect(x - 17, ly - 50, 34, 50); c.fillStyle = '#FFF0C0'; c.fillRect(x - 9, ly - 36, 18, 30); c.fillStyle = '#10172E'; c.fillRect(x - 18, ly - 51, 36, 4); c.fillRect(x - 18, ly - 1, 36, 4); c.fillRect(x - 1.5, ly - 50, 3, 50);
    const g = c.createRadialGradient(x, ly - 14, 4, x, ly - 14, 170 * f); g.addColorStop(0, 'rgba(255,214,130,0.5)'); g.addColorStop(0.35, 'rgba(255,200,110,0.18)'); g.addColorStop(1, 'rgba(255,200,110,0)'); c.fillStyle = g; c.beginPath(); c.arc(x, ly - 14, 170 * f, 0, 2 * PI); c.fill();
  });
}
// hänen omat jälkensä vasemmalta portaiden juurelle (raja), monien saappaiden jäljet portailta oikealle, ja n.jaljet (keskiyön kulku raitin päähän ja takaisin)
function jaljetR(K, T, n) {
  K.taso(R_D.jaljet, (c) => {
    const omat_ = [], raja = n.raja ?? Math.min(n.x, 1290);
    for (let k = -16; ; k++) { const x = -180 + k * SYKLI / 2 + 6; if (x > raja - 12) break; omat_.push({ x, puoli: k & 1, u: clamp((raja - 12 - x) / 14, 0, 1) }); }
    piirraJaljet(c, [{ askeleet: omat_ }], T, K);
    for (let j = 0; j < 4; j++) { c.save(); c.translate(0, -5 + 9 * j); piirraJaljet(c, [{ askeleet: Array.from({ length: 24 }, (_, i) => ({ x: 1446 + i * 37 + 11 * j + 14 * hash1(i * 7 + j), puoli: (i + j) & 1, u: 1 })) }], T, K); c.restore(); }
    if (n.jaljet) piirraJaljet(c, n.jaljet, T, K);
  });
}
// kuu: vaalea kiekko ja pehmeä kehä (ei umpinaisia tummia kehäkiekkoja, jotka näkyivät rinteen takana pallona)
function kuuR(c, k) {
  if (k <= 0.01) return;
  const x = 330, y = 120, a0 = c.globalAlpha, g = c.createRadialGradient(x, y, 24, x, y, 90);
  g.addColorStop(0, 'rgba(206,218,246,0.34)'); g.addColorStop(1, 'rgba(206,218,246,0)');
  c.globalAlpha = a0 * k; c.fillStyle = g; c.fillRect(x - 90, y - 90, 180, 180);
  c.fillStyle = '#E6ECF4'; c.beginPath(); c.arc(x, y, 28, 0, 2 * PI); c.fill();
  c.fillStyle = 'rgba(160,176,214,0.35)'; for (const [dx, dy, r] of [[-9, -6, 7], [7, 9, 5], [10, -10, 3.5]]) { c.beginPath(); c.arc(x + dx, y + dy, r, 0, 2 * PI); c.fill(); }
  c.globalAlpha = a0;
}
// raketit raitilta: kattojen takana (D 3), nousu lämpimänä pisteenä, puhkeaminen säteinä, kipinät putoavat ja sammuvat
function rakettiR(c, q) {
  const { X, Y, R, d, vari, siemen } = q, rgb = (a) => `rgba(${vari[0]},${vari[1]},${vari[2]},${clamp(a, 0, 1)})`;
  c.save(); c.globalCompositeOperation = 'lighter'; c.lineCap = 'round';
  if (d < 0) {
    const u = 1 + d / 1.1, e = 1 - (1 - u) * (1 - u), y = lerp(640, Y, e);
    const g = c.createLinearGradient(0, y, 0, y + 70); g.addColorStop(0, 'rgba(255,214,150,0.9)'); g.addColorStop(1, 'rgba(255,190,110,0)');
    c.strokeStyle = g; c.lineWidth = 3; c.beginPath(); c.moveTo(X, y); c.lineTo(X, y + 70); c.stroke(); c.fillStyle = '#FFF0CC'; c.beginPath(); c.arc(X, y, 3.5, 0, 2 * PI); c.fill();
  } else {
    const rr = rnd(siemen * 17 + 3), n = R > 90 ? 56 : 36;
    for (let i = 0; i < n; i++) {
      const a = 2 * PI * (i + 0.5 * rr()) / n, v = 0.5 + 0.5 * Math.sqrt(rr()), elo = 1.6 + 1.5 * rr(), hi = 1 - d / elo; if (hi <= 0) continue;
      const pt = (s) => { const uu = 1 - Math.exp(-s / 0.42); return [X + Math.cos(a) * v * uu * R, Y + Math.sin(a) * v * uu * R + 0.11 * s * s * R]; };
      const p1 = pt(d), p0 = pt(Math.max(0, d - 0.22)), pm = pt(Math.max(0, d - 0.11));
      c.strokeStyle = rgb(0.95 * hi ** 0.7); c.lineWidth = 2.5 + 4 * hi; c.beginPath(); c.moveTo(...p0); c.quadraticCurveTo(...pm, ...p1); c.stroke();
      c.fillStyle = `rgba(255,236,224,${0.8 * hi})`; c.beginPath(); c.arc(p1[0], p1[1], 1 + 1.6 * hi, 0, 2 * PI); c.fill();
    }
    const h = I.raketinValo(d), g = c.createRadialGradient(X, Y, 0, X, Y, R * 1.2);
    g.addColorStop(0, rgb(0.6 * h)); g.addColorStop(1, rgb(0)); c.fillStyle = g; c.fillRect(X - R * 1.2, Y - R * 1.2, R * 2.4, R * 2.4);
  }
  c.restore();
}
const pilvi = (c, x, y, rx, ry, v, a) => { c.save(); c.translate(x, y); c.scale(1, ry / rx); const g = c.createRadialGradient(0, 0, 0, 0, 0, rx); g.addColorStop(0, `rgba(${v},${a})`); g.addColorStop(1, `rgba(${v},0)`); c.fillStyle = g; c.fillRect(-rx, -rx, 2 * rx, 2 * rx); c.restore(); };
// palanut tähtisädetikku lähikädessä (sama rakenne kuin paikat/pyora.js:n piirraTikku): E = käden ote, kulma astetta vaakatasosta ylös-eteen
function tikkuK(c, E, su, Hp, kulma) {
  const L = 1.35 * Hp, a = kulma * PI / 180, P = (u) => [E[0] + su * u * L * Math.cos(a), E[1] - u * L * Math.sin(a)];
  const viiva = (u0, u1, w, v) => { c.strokeStyle = v; c.lineWidth = w * Hp; c.beginPath(); c.moveTo(...P(u0)); c.lineTo(...P(u1)); c.stroke(); };
  c.save(); c.lineCap = 'round'; viiva(-0.22, 1, 0.075, '#14161E'); viiva(-0.22, 1, 0.038, '#C6CADA'); viiva(0.40, 0.96, 0.13, '#17151A'); c.restore();
}
// hahmo omana tasonaan (katu.js:n hahmo), hengitys, huuto ja kädessä oleva esine
function hahmoR(K, t, n) {
  K.taso(R_D.hahmo, (c, KK) => {
    const lahi = 1 - smooth(1440, 1650, n.x), lam = Math.max(smooth(1150, 1340, n.x) * 0.45 * lahi, (n.oviValo || 0) * lahi), su = n.suunta || 1, pu = n.punainen || 0, vi = n.vihrea || 0, h = HAHMO.korkeus;
    const valoV = pu > 0.05 ? '#FF6A5A' : vi > 0.05 ? '#C8F59A' : lam > 0.15 ? '#FFC27A' : '#B4C8EE';
    const o = { x: n.x, y: n.y, korkeus: h, suunta: su, asento: { ...n.a, istuinLaji: 'ei' }, kontakti: 0, varjo: n.y > Y_KATU - 3, tuuli: 0.25, tuuliTukka: 0.25, tuuliHelma: 0.25,
      savyKohti: pu > 0.05 || vi > 0.05 ? [1, -0.45] : lam > 0.3 ? [1, -0.3] : [-1, -0.45], savyValo: valoV, savyVarjo: '#2C3A6A', savy: n.savy ?? 0.24 + 0.22 * Math.max(lam, pu, vi), jako: 0.15 };
    const heitto0 = KK.valo.heitto; if (n.heitto) KK.valo.heitto = n.heitto;
    const r = katuHahmo(c, o, KK); KK.valo.heitto = heitto0;
    if (!r) return;
    if (n.tikku !== undefined && r.k.otteet) { const m = c.getTransform(), k1 = Math.sqrt(Math.abs(m.a * m.d - m.b * m.c)) / (c.canvas.height / 1080), E = r.k.otteet.E; tikkuK(c, [n.x + E[0] / k1, n.y + E[1] / k1], su, h / 7.5, n.tikku); }
    const hP = h / 7.5, sm = [r.suu[0] - su * 0.1 * hP, r.suu[1] + 0.27 * hP], hu = n.huuto || 0;
    if ((n.hoyry ?? 0.7) > 0) katuHoyry(c, sm, t, su, h, (n.hoyry ?? 0.7) * (1 - hu), undefined, true);
    if (hu > 0.02) for (let j = 0; j < 12; j++) { const u = ((t / 1.1 + j / 12) % 1), e = 1 - (1 - u) ** 2, d = hP * (0.1 + 1.3 * e); pilvi(c, sm[0] + su * d * 0.92, sm[1] - d * 0.4, hP * (0.08 + 0.3 * e), hP * (0.07 + 0.22 * e), '255,241,244', 0.7 * hu * (1 - u) * Math.min(1, u * 8)); }
  });
}

const kortti = teeKortti({
  id: 'raitti', paletti: { tausta: '#0B1022' }, valo: R_VALO, horisontti: HOR, vesiraja: VR,
  kamera: () => ({ x: NYT.cam.x, y: NYT.cam.y, zoom: NYT.cam.z, kehys: 0 }),
  piirra: (K, t) => {
    const n = NYT, ovi_ = n.ovi || 0, T = {
      kynttilat: 0, lippu: 0, luukku: false, polkujaljet: 0, talot: R_TALOT, valosarja: { T4: 1 }, ikkunat: { Wk: { pala: 1 } }, liekki: t, savu: 0.3 * t, tuuli: 0.3,
      lumisade: { t, tuuli: 0.3 }, ovet: { T4: ovi_ }, oviValo: { T4: n.oviValo || 0 }, oviHeilu: { T4: n.heilu || 0 }, raystas: n.raystas || [],
      punainen: n.punainen || 0, vihrea: n.vihrea || 0,
      verho: { alfa: 0.002, etu: 0 },   // näkymätön verho: piippujen savu piirtyy pehmeänä huntuna eikä kovina kiekkoina
    };
    const taso0 = K.taso;
    K.taso = function (D, f, o) {
      if (D === 32) return taso0.call(K, D, (c) => kuuR(c, 1 - Math.max(n.punainen || 0, n.vihrea || 0)), o);
      if (D === 0.7 && n.lahilumi === false) return;          // K15–K17 lähikuvat: etualan iso hiutale näyttäisi pallolta
      if (D === 0.36) return;                                  // etualan iso kuusi pois: se peittäisi laajan kuvan
      if (D === 0.965) return taso0.call(K, R_D.portaat, f, o);   // portaat ja ovikiila samaan tasoon oven ja hahmon kanssa
      if (D === 1.35) return taso0.call(K, D, (c, KK) => { const v = T.ikkunat; T.ikkunat = { W1: { pala: 1 }, W4: { pala: 1 } }; try { f(c, KK); } finally { T.ikkunat = v; } }, o);   // rinteessä pari valoa, kadun talot pimeinä
      return taso0.call(K, D, f, o);
    };
    try { piirraKatu(K, t, T); } finally { K.taso = taso0; }
    lyhtyR(K, t); jaljetR(K, T, n); hahmoR(K, t, n);
    if (n.raketit?.length || n.kipinat > 0 || n.savut > 0) K.taso(3, (c) => {
      if (n.savut > 0) for (let i = 0; i < 8; i++) pilvi(c, ((i * 310 + 14 * t) % 2500) - 250, 250 + 90 * Math.sin(i * 2.1), 260, 70, '132,120,156', 0.34 * n.savut);
      for (const q of n.raketit || []) rakettiR(c, q);
      if (n.kipinat > 0) for (let i = 0; i < 70; i++) { const P = 2.2 + 1.6 * hash1(i * 3), u = ((t / P + hash1(i * 7)) % 1), x = 1760 + 330 * hash1(i * 11) + 30 * Math.sin(u * 5 + i) + 40 * u, y = 430 - (70 + 190 * hash1(i * 5)) * u; c.globalAlpha = n.kipinat * Math.min(1, u * 6) * (1 - u * u * u); c.fillStyle = i % 3 ? '#FFB45A' : '#FFE3A0'; c.beginPath(); c.arc(x, y, 3 + 2.6 * hash1(i * 13), 0, 2 * PI); c.fill(); }
      c.globalAlpha = 1;
    });
    // yksittäiset hiutaleet katulyhdyn valossa
    if (n.hiutaleet?.length) K.taso(R_D.hahmo - 0.001, (c) => { for (const d of n.hiutaleet) { if (d < 0 || d > 5) continue; c.fillStyle = 'rgba(255,248,230,0.95)'; c.beginPath(); c.arc(318 + 12 * Math.sin(d * 1.7), 540 + 58 * d, 3.6, 0, 2 * PI); c.fill(); } });
  },
});
function alustaRaitti(S) { if (R_S === S) return; kortti.alusta(Object.create(S, { kerros: { value: (n, f) => { PIIRTO = f; } } })); R_S = S; }
// yksi ruutu raitilta: tila {x, y, a (asento), cam {x, y, z}, ovi, oviValo, heilu, raystas, hoyry} -> koko ruudun kuva pinon tasona
export function raitti(S, tr, tila) {
  alustaRaitti(S); NYT = tila;
  const k = elava('raitti', 1920, 1080, 'r' + tr, (c, w, h) => PIIRTO(c, tr, w, h));
  const f = 0.37, H = 2 * f, W = H * 16 / 9;
  return { maailma: maailma(YO, MAA, [{ l: 'kuva', kuva: k, x: 0, y: -H / 2, z: 1, w: W, h: H, omavalo: 1, sumuK: 0, til: 0 }]), kam: { x: 0, y: 0, z: 0, f, kohd: 1, aukko: 0 } };
}
// kamera-avaimet [[t, z, x, y], ...]: pehmeät siirtymät avainten välillä (zoom logaritmisesti)
export const rKam = (av, t) => { let i = 0; while (i < av.length - 2 && t >= av[i + 1][0]) i++; const a = av[i], b = av[Math.min(i + 1, av.length - 1)], u = b === a ? 0 : smoother(a[0], b[0], t); return { z: Math.exp(lerp(Math.log(a[1]), Math.log(b[1]), u)), x: lerp(a[2], b[2], u), y: lerp(a[3], b[3], u) }; };
// kulku raitilla: vasemmalta keltaisen talon eteen (laulu_fis), portaiden juurelle (laulu_a), kolme askelmaa ovelle (pitka_paisutus)
let KU = null;
export function kulku(t) {
  if (!KU) {
    const a = aika('laajennus_laskee'), b = aika('laulu_fis'), c = aika('laulu_a'), p = aika('pitka_paisutus'), v = 1330 / (b - 1.2 - a + 0.8);
    KU = { a, m1: matka([[a, v], [b - 1.2, v], [b + 0.4, 0]], -180), c, m2: matka([[c, 0], [c + 0.5, 58], [c + 2.5, 58], [c + 3.0, 0]], 1150),
      askel: [[p + 0.3, 1295, Y_KATU], [p + 1.6, 1326, 822], [p + 3.0, 1342, 812], [p + 4.4, X_KOP, Y_OVI]] };
  }
  const A = KU.askel;
  if (t < A[0][0]) { const m = t < KU.c ? KU.m1 : KU.m2, x = t < KU.c ? Math.min(m.x(t), 1150) : Math.min(m.x(t), 1295), v = m.v(t); return { x, y: Y_KATU, v: (x + 180) / SYKLI, w: smooth(2, 35, v) }; }
  let x = 1295, y = Y_KATU, vaihe = (1295 + 180) / SYKLI, w = 0;
  for (let i = 1; i < A.length; i++) { const u = smoother(A[i - 1][0], A[i - 1][0] + 1.2, t); if (u <= 0) break; x = lerp(A[i - 1][1], A[i][1], u); y = lerp(A[i - 1][2], A[i][2], smoother(0.1, 0.8, u)) - 4 * Math.sin(PI * u); vaihe += 0.5 * u; w = Math.max(w, 0.75 * Math.sin(PI * u)); }
  return { x, y, v: vaihe, w };
}
const kulkuAsento = (k, lisa, ilme) => { const a = sekoitaAsento({ ...seis, ...lisa }, { ...kavely(k.v), paa: lisa.paa ?? -2 }, k.w); a.ilme = ilme; return a; };
// ---------------- K11 loppu ja K12
const r12 = (S, tr, k, lisa, ilme, cam, muut = {}) => raitti(S, tr, { x: k.x, y: k.y, a: kulkuAsento(k, lisa, ilme), cam, ...muut });
const o11E = (S, t, tr, o) => { const k = kulku(tr); return r12(S, tr, k, { paa: -4 }, ILMEET.ihmetys, rKam([[o.t0, 1.6, 560, 690], [aika('silta_huilu'), 1.78, 590, 700]], tr), { hoyry: 1 }); };
const o12A = (S, t, tr, o) => { const k = kulku(tr); return r12(S, tr, k, { paa: -5 }, sekoita(ILMEET.ihmetys, ILMEET.lepo, smoother(o.t0 + 1, o.t0 + 4, tr)), { z: 2.7, x: k.x + 190, y: 742 }, { hoyry: 1 }); };
const o12B = (S, t, tr, o) => { const k = kulku(tr); return r12(S, tr, k, { paa: -6 }, laulaaIlme(S, tr), { z: lerp(2.9, 3.3, smoother(o.t0, o.t0 + 6, tr)), x: k.x + 100, y: 755 }); };
const o12C = (S, t, tr, o) => { const k = kulku(tr); return r12(S, tr, k, { paa: -4 + 3 * Math.sin(tr * 1.1) }, laulaaIlme(S, tr), { z: 6, x: k.x + 16, y: 772 }); };
const o12D = (S, t, tr, o) => { const k = kulku(tr), n = aika('laulu_nousu'), hy = smoother(n + 0.1, n + 0.9, tr) * (1 - smoother(n + 1.5, n + 2.1, tr));
  return r12(S, tr, k, { paa: 2 - 10 * smoother(o.t0 + 1.2, o.t0 + 2.4, tr) * (1 - smoother(n - 0.5, n + 0.3, tr)) }, sekoita(sekoita(ILMEET.lepo, ILMEET.orpo, 0.35), { ...ILMEET.lepo, suuKaari: 0.6, luomiAukko: 0.55, poskiJannitys: 0.3 }, hy), rKam([[o.t0, 3.8, 1165, 752], [o.t0 + 7, 4.4, 1168, 750]], tr)); };
const o12F = (S, t, tr, o) => { const k = kulku(tr); return r12(S, tr, k, { paa: -4 }, sekoita(ILMEET.paatos, ILMEET.orpo, smoother(o.t0 + 2, o.t0 + 5, tr)), { z: 2.6, x: lerp(1240, 1330, smoother(o.t0, o.t0 + 5, tr)), y: 740 }); };
const o12G = (S, t, tr, o) => { const k = kulku(tr), n = smoother(o.t0 + 0.8, o.t0 + 1.4, tr) * (1 - smoother(o.t0 + 1.4, o.t0 + 1.9, tr)), yl = smoother(o.t0 + 2.2, o.t0 + 3.2, tr);
  return r12(S, tr, k, { paa: lerp(24, -12, yl) + 5 * n, kaula: lerp(16, 2, yl) }, sekoita({ ...ILMEET.orpo, katseY: 0.6 }, ILMEET.paatos, yl * 0.7), rKam([[o.t0, 4.0, 1310, 750], [o.t0 + 4, 4.4, 1310, 748]], tr)); };
const o12H = (S, t, tr, o) => { const k = kulku(tr); return r12(S, tr, k, { paa: -6 }, laulaaIlme(S, tr), rKam([[o.t0, 2.8, 1345, 772], [o.t0 + 2.5, 2.8, 1560, 772]], tr)); };
const o12I = (S, t, tr, o) => { const k = kulku(tr), p = o.t0; return r12(S, tr, k, { paa: -6 - 4 * smoother(p + 4.5, p + 6, tr) }, sekoita(ILMEET.orpo, ILMEET.paatos, smoother(p, p + 5, tr) * 0.8), tr < p + 5.0 ? rKam([[p, 3.4, 1330, 750], [p + 5, 4.0, 1355, 735]], tr) : rKam([[p + 5, 5.6, 1372, 744], [p + 8.2, 5.8, 1374, 743]], tr)); };
// ---------------------------------------------------------------- K13 koputus: 16 kutsua, kolme lyöntiä; voima, käsi ja odotus muuttuvat
const VOIMA = [0, 0.10, 0.12, 0.10, 0.18, 0.20, 0.22, 0.26, 0.26, 0.30, 0.30, 0.12, 0.10, 0.50, 0, 0.75];
function koputtaja(tr) { const P = (aika('lapimurto') - aika('patarumpukutsu')) / 16, k0 = Math.floor((tr - aika('patarumpukutsu') + 0.55) / P), k = clamp(k0, 0, 15), ta = kutsuAika(k), q = LYONTI(), vo = VOIMA[k], isk = Math.max(pulssi(tr - ta, 0.09, 0.075), pulssi(tr - ta - q, 0.09, 0.075), pulssi(tr - ta - 2 * q, 0.09, 0.075)), kasi = k0 < 0 ? 0 : smoother(ta - 0.55, ta - 0.12, tr) * (1 - smoother(ta + 2 * q + 0.25, ta + 2 * q + 0.85, tr)); return { vo, isk, kasi }; }
function hero13(tr, lisa = {}) { const p = koputtaja(tr), odo = 1 - p.kasi, ov = koputus(p.isk, { voima: p.vo });
  const lep = { ...seis, paa: 2, kaula: 8, kallistus: 5 * (lisa.kallista || 0) }; const a = sekoitaAsento(lep, ov, p.kasi); a.ilme = lisa.ilme || a.ilme; if (lisa.paa !== undefined) a.paa += lisa.paa * odo; return { a, p, x: X_KOP - 10 * odo * (lisa.taakse ?? 1) }; }
const HYMY = { ...ILMEET.lepo, suuKaari: 0.45, luomiAukko: 0.62, kulmaUlko: 0.15, poskiJannitys: 0.25 };
const ovella = (S, tr, x, a, cam, muut = {}) => raitti(S, tr, { x, y: Y_OVI, a, cam, ...muut });
const o13A = (S, t, tr, o) => { const l = aika('kaari_1_huippu'), d = aika('kaari_d'), ku = kutsuAika(0), hy = smoother(ku - 0.8, ku + 0.6, tr) * (1 - 0.45 * smoother(d, d + 1.6, tr)), kah = smoother(l + 1.7, l + 2.6, tr) * (1 - smoother(l + 3.0, l + 3.8, tr)), kal = smoother(d + 0.3, d + 1.1, tr);
  const h = hero13(tr, { ilme: sekoita(sekoita(ILMEET.paatos, ILMEET.lepo, 0.4), HYMY, hy), kallista: kal, paa: -2 }); if (kah > 0) h.a = sekoitaAsento(h.a, { ...h.a, ikE: [1.18, 4.15, 92, 1], kE: 0.8 }, kah);
  return ovella(S, tr, h.x, h.a, rKam([[o.t0, 2.7, 1270, 725], [ku - 1.6, 2.8, 1290, 725], [ku - 0.3, 4.6, 1375, 738], [d - 0.6, 4.8, 1378, 736], [d + 0.8, 5.6, 1372, 742], [d + 3, 5.8, 1372, 742]], tr)); };
const o13B = (S, t, tr, o) => { const h = hero13(tr, { ilme: sekoita(HYMY, ILMEET.orpo, 0.35) }); return ovella(S, tr, h.x, h.a, rKam([[o.t0, 2.4, 1275, 718], [aika('kaari_3'), 3.0, 1320, 722]], tr)); };
// leikkaus rantaan kadun päässä; Kullervoa ei näy
const o13C = (S, t, tr, o) => { const r = aika('kaari_3'), kam = reitti([[o.t0, { x: 15.2, y: 2.0, z: -9.4, f: 0.37, sy: -0.06, kohd: 9.4, aukko: 2 }], [r + 5.6, { x: 16.9, y: 2.0, z: -9.0, f: 0.37, sy: -0.06, kohd: 9.4, aukko: 2 }]], t); return { maailma: rantaMaailma({}, t), kam }; };
const o13D = (S, t, tr, o) => { const t0 = o.t0, tu = aika('kaari_tummuu'), ff = t0 + 5.2, sam = smoother(t0 + 1.2, tu + 1.5, tr), va = smoother(ff + 0.2, ff + 1.2, tr) * (1 - smoother(aika('kaari_4') - 1.2, aika('kaari_4') - 0.4, tr));
  const h = hero13(tr, { ilme: sekoita(sekoita(HYMY, ILMEET.lepo, smoother(t0 + 1.0, t0 + 1.6, tr)), ILMEET.orpo, sam), taakse: 0.6 }); h.a.paa += 6 * sam * (1 - h.p.kasi); if (va > 0) h.a.kaanto = lerp(0.62, -0.45, va);
  const cam = tr < t0 + 1.2 ? { z: 4.6, x: 1376, y: 736 } : tr < ff ? rKam([[t0 + 1.2, 5.6, 1370, 742], [ff, 5.8, 1371, 742]], tr) : { z: 3.6, x: 1315, y: 740 };
  return ovella(S, tr, h.x, h.a, cam, { raystas: [{ talo: 'T4', u: tr - ff, x0: 1270, x1: 1390 }] }); };
const o13E = (S, t, tr, o) => { const va = aika('vaisto'), la = kutsuAika(15), ko = smoother(va - 0.6, va + 0.5, tr) * (1 - smoother(la - 0.35, la + 0.25, tr)), uh = smooth(la, la + 1.4, tr); const h = hero13(tr, { ilme: ILMEET.paatos, taakse: 0.4 }), kv = { ...kammenOveen(0.9), kaula: 24, paa: 4, s1: 6, s2: 13, kallistus: 14 }; kv.ilme = { ...ILMEET.orpo, luomiAukko: 0.0, suuAukko: 0.14 };
  let a = sekoitaAsento(h.a, kv, ko), x = lerp(h.x, X_KAMMEN, ko); if (uh > 0) { a = sekoitaAsento(a, { ...koputus(1, { voima: 1 }), kE: 1 }, smooth(la + 0.75, la + 1.1, tr)); x = lerp(x, X_KOP, uh); } a.ilme = sekoita(sekoita(ILMEET.paatos, kv.ilme, ko), ILMEET.uhma, uh);
  return ovella(S, tr, x, a, rKam([[o.t0, 4.4, 1376, 736], [va - 0.8, 4.6, 1376, 735], [va + 0.5, 5.7, 1376, 742], [la, 5.8, 1376, 742], [aika('lapimurto'), 5.2, 1374, 730]], tr), { hoyry: ko > 0.5 ? 0 : 0.7 }); };
// ---------------------------------------------------------------- K14 ovi murtuu
const HV = 2.35, iskuV = (tr) => (tr - aika('lapimurto')) * HV;   // nyrkit vuorotellen: kaksi iskua kierrosta kohti
const isku = (tr) => { const u = iskuV(tr) * 2, d = (u - Math.floor(u)) / (HV * 2); return tr < aika('lapimurto') ? 0 : Math.exp(-d / 0.07); };
const hakkaaja = (tr) => { const a = hakkaa(iskuV(tr)); a.ilme = { ...ILMEET.raivo, huuto: 0.55 + 0.35 * Math.sin(tr * 3.1) }; return a; };
const X_LOPPU14 = 1338;   // K14:n loppu: molemmat jalat toisella askelmalla
const o14A = (S, t, tr, o) => { const i = isku(tr), a = sekoitaAsento(koputus(1, { voima: 1 }), hakkaaja(tr), smooth(0, 0.18, tr - o.t0)); a.ilme = hakkaaja(tr).ilme;
  const lumi = [[1190, 0.05], [1300, 0.45], [1440, 0.8], [1235, 1.6], [1400, 2.5]].map(([x, q]) => ({ talo: 'T4', u: tr - o.t0 - q, x0: x - 60, x1: x + 60 }));
  return ovella(S, tr, X_HAK, a, rKam([[o.t0, 3.8, 1350, 728], [o.t0 + 0.8, 4.2, 1355, 728], [o.t0 + 1.6, 5.5, 1372, 741], [o.t0 + 5, 5.7, 1373, 741]], tr), { ovi: 0.001, heilu: -0.09 * i, raystas: lumi, hoyry: 1.2 }); };
// olkapäällä: hän nojaa taakse ja iskee noin sekunnin välein; karmi pettää (nousu_kirkas) ja ovi jää raolleen
const o14B = (S, t, tr, o) => { const nk = aika('nousu_kirkas'), u = ((tr - o.t0) / 1.15) % 1, v = smoother(0.25, 0.68, u) * (1 - smoother(0.74, 1.0, u)), a = olkapaa(v), osu = u > 0.66 ? Math.exp(-(u - 0.66) / 0.08) : 0, raolla = smooth(nk - 0.05, nk + 0.15, tr);
  a.ilme = { ...ILMEET.raivo, huuto: 0.2 * v }; a.jT = [Math.max(a.jT[0], -0.7), a.jT[1], a.jT[2]]; a.jE = [Math.min(a.jE[0], 0.9), a.jE[1], a.jE[2]];
  return ovella(S, tr, X_OLKA, a, rKam([[o.t0, 4.4, 1366, 728], [nk - 0.3, 4.8, 1370, 726], [nk + 4.5, 5.3, 1378, 737]], tr), { ovi: 0.001 + 0.11 * raolla, oviValo: 0.3 * raolla, heilu: -0.1 * osu, hoyry: 1.2 }); };
// peräytyy, hengittää, syöksyy: ovi murtuu (lautanen_4), hän jää kynnyksen eteen valoon eikä astu sisään; katko: askelma alemmas
const o14C = (S, t, tr, o) => { const l = aika('lautanen_4'), d = tr - l, kt = aika('katko'), taka = smoother(o.t0 - 0.1, o.t0 + 1.4, tr), ol = smoother(l - 1.4, l - 0.6, tr), osu = smooth(l - 0.24, l, tr), pys = smoother(l + 0.05, l + 0.8, tr), al_ = smoother(aika('pauhu') + 2.2, aika('pauhu') + 5.0, tr), alas = smoother(kt, kt + 0.9, tr);
  let a = sekoitaAsento(olkapaa(0), { ...seis, s1: -4, s2: -2 + 5 * Math.sin((tr - o.t0) * 2.4), kE: 1, kT: 1, paa: 6, ilme: ILMEET.raivo }, taka); a = sekoitaAsento(a, olkapaa(0), ol); a = sekoitaAsento(a, olkapaa(1), osu);
  a = sekoitaAsento(a, { ...TOIMINNOT.nyrkit(1, { korkeus: 0.8, kasi: 'molemmat' }), s1: 2, s2: 4 + 3 * Math.sin(tr * 3.4), jE: [0.62, 0.28, 0], jT: [-0.55, 0.28, 0], ly: 3.92 }, pys);
  a = sekoitaAsento(a, { ...seis, s2: 5, paa: 4, kE: 0.3, kT: 0.3 }, al_);
  if (alas > 0) a = sekoitaAsento(a, { ...kavely(0.25), paa: 2 }, 0.45 * Math.sin(PI * alas));
  a.ilme = sekoita(sekoita(ILMEET.raivo, { ...ILMEET.raivo, huuto: 0.8 }, osu * (1 - pys)), ILMEET.ihmetys, al_);
  const x = tr < l ? lerp(lerp(X_OLKA, 1330, taka), X_OLKA, smooth(l - 0.5, l, tr) ** 2) : lerp(lerp(X_OLKA, 1345, pys), X_LOPPU14, alas), y = Y_OVI + 10 * alas;
  const cam = tr < l ? rKam([[o.t0, 3.4, 1355, 742], [l, 3.7, 1358, 740]], tr) : rKam([[l, 2.4, 1345, 735], [l + 2.5, 2.45, 1345, 735], [kt, 3.7, 1372, 745], [kt + 3, 3.7, 1372, 745]], tr);
  return raitti(S, tr, { x, y, a, cam, ovi: d < 0 ? 0.11 + 0.05 * smooth(o.t0, o.t0 + 0.4, tr) : 0.16 + 0.84 * smooth(0, 0.15, d), oviValo: d < 0 ? 0.3 : 0.3 + 0.7 * smooth(0, 0.15, d), heilu: d > 0 ? 0.22 * Math.exp(-d / 1.4) * Math.sin(2 * PI * 1.2 * d) : 0, hoyry: 1 }); };

// ================================================================ K15–K17: sama raitti. Hän istuu ylimmällä portaalla selkä avoimeen oveen (kasvot vasemmalle).
const sm = (a, b, t) => smoother(a, b, t);
const XI = 1362, YI = 822;   // istumapaikka: takamus ylimmällä askelmalla (802), jalat kolmannella (822)
const ISTU = { ...ISTUU, ly: 1.38, istuinLaji: 'ei', ikE: [1.25, 2.75, 95, 0] };
const kasiE = (a, ik, k = 1, kE = a.kE) => (k <= 0 ? a : sekoitaAsento({ ...a, ikE: a.ikE?.[3] ? a.ikE : [ik[0], ik[1], ik[2], 0] }, { ...a, ikE: ik, kE }, k));
// kääntyminen: pää ja vartalo katsojaa kohti, puoli vaihtuu keskellä
const kaannos = (u, a, b) => ({ suunta: u < 0.5 ? a : b, kaanto: u < 0.5 ? lerp(0.6, 0.82, 2 * u) : lerp(0.82, 0.6, 2 * u - 1) });
// murtunut ovi heilahtaa saranallaan näppäyksillä; heilahdukset harvenevat ja pienenevät ja loppuvat 672,5
function heiluK(t) {
  const a = aika('syke'), SP = (aika('kooda') - a) / 73, vali = t < aika('syke_keski') ? 1 : t < aika('syke_aalto') ? 2 : 4, n = Math.floor((t - a) / (SP * vali)), d = t - a - n * SP * vali;
  return n < 0 || t > 672.6 ? 0 : lerp(0.34, 0.12, smooth(a, 672, t)) * Math.exp(-d / 0.35) * Math.sin(2 * PI * 1.5 * d) * (1 - smooth(aika('syke_yksin') + 11, aika('syke_yksin') + 11.9, t));
}
// yksi ruutu keskiyön raitilta: ovi auki, valo kadulla
const yo = (S, tr, n) => raitti(S, tr, { ovi: 1, oviValo: 1, raja: 1290, lahilumi: n.cam.z < 1.6, savy: 0.26 + 0.18 * (n.punainen || 0) + 0.5 * (n.vihrea || 0), ...n });
const r15 = (S, tr, n) => yo(S, tr, { heilu: heiluK(tr), ...n });
const o15A = (S, t, tr, o) => {
  const li = aika('syke_linja'), ke = aika('syke_keski'), k = sm(li, li + 1.8, tr), ist = sm(ke - 1.4, ke + 0.5, tr), kn = kaannos(k, 1, -1);
  let a = { ...seis, paa: lerp(2, 16, sm(li - 1, li + 1, tr)), s2: 4 + 1.2 * Math.sin(tr * 1.6), kE: lerp(1.2, 2.2, sm(o.t0 + 1, li + 2, tr)), kT: lerp(1.2, 2.2, sm(o.t0 + 1, li + 2, tr)) };
  if (k > 0 && k < 1) a = sekoitaAsento(a, { ...kavely(k), paa: a.paa }, 0.4 * Math.sin(PI * k));
  a = sekoitaAsento(a, { ...ISTU, kaula: 20, paa: 24 }, ist); a.kaanto = kn.kaanto; a.ilme = sekoita(ILMEET.tyhja, ILMEET.ihmetys, 0.6 * sm(li, ke, tr));
  return r15(S, tr, { x: lerp(X_LOPPU14, XI, k), y: lerp(812, YI, ist), suunta: kn.suunta, a, cam: rKam([[o.t0, 3.2, 1362, 738], [li - 0.2, 3.4, 1362, 740], [li + 1.6, 4.4, 1362, 752], [ke + 1, 4.8, 1362, 760]], tr) });
};
// istuva hahmo K15:ssä: kädet -> tikku taskusta -> katse olan yli -> pää painuu
function istuja15(S, tr) {
  const ke = aika('syke_keski'), ta = S.cue('aksentti_A_051').aika, le = aika('syke_leimahdus'), vi = aika('syke_viimeinen_aani'), aa = aika('syke_aalto');
  const nosto = sm(ke + 0.6, ke + 1.8, tr), tasku = sm(ta - 1.0, ta - 0.1, tr), ylos = sm(ta + 0.25, ta + 1.5, tr), taa = sm(le, le + 1.7, tr) * (1 - sm(vi, vi + 1.4, tr)), pai = sm(vi + 0.4, vi + 3.0, tr);
  let a = { ...ISTU, kaula: 20, paa: 26, s2: ISTU.s2 + 1.2 * Math.sin(tr * 1.4) };
  const rysty = [1.2, 2.85, 100, 1], povi = [0.15, 2.25, 40, 1], pito = [1.15, 2.7, 80, 1];
  const kE = 1.0 + 1.5 * (0.5 - 0.5 * Math.cos(2 * PI * (tr - ke) / 3.1));
  a = kasiE(a, rysty, nosto * (1 - tasku), kE);
  if (tasku > 0) { const p = sekoitaAsento({ ...a, ikE: povi, kE: 1.6 }, { ...a, ikE: pito, kE: 1.3 }, ylos); a = sekoitaAsento(a.ikE[3] ? a : { ...a, ikE: [povi[0], povi[1], povi[2], 0] }, p, tasku); }
  a.ilme = sekoita(sekoita(ILMEET.ihmetys, ILMEET.suru, 0.75 * sm(aa, aa + 4, tr)), ILMEET.suru, pai);
  a.ilme = { ...a.ilme, katseY: lerp(0.55, -0.05, taa), suuAukko: lerp(0.14 * sm(ta + 0.6, ta + 1.4, tr), 0, pai) };
  // olan yli oviaukkoon: hartiat ja pää kääntyvät taakse, tikku jää käteen
  a.kaanto = lerp(0.6, -0.55, taa); a.paa -= 34 * taa; a.kaula -= 18 * taa; a.s2 -= 14 * taa; a.s1 -= 10 * taa;
  a.paa += 12 * pai; a.kaula += 6 * pai; a.olat = 0.05 - 0.22 * pai; a.s2 += 6 * pai;
  const tikku = tr < ta + 0.3 ? undefined : 58 + 24 * Math.sin((tr - aa) * 2.2) * sm(aa, aa + 0.8, tr) * (1 - sm(le - 0.6, le, tr));
  return { a, tikku };
}
const ist15 = (S, t, tr, cam, muut = {}) => { const p = istuja15(S, tr); return r15(S, tr, { x: XI, y: YI, suunta: -1, a: p.a, tikku: p.tikku, cam, ...muut }); };
const o15B = (S, t, tr, o) => ist15(S, t, tr, rKam([[o.t0, 4.8, 1362, 760], [o.t0 + 2.5, 5.6, 1354, 772], [o.t0 + 8, 5.8, 1353, 772]], tr));
const o15C = (S, t, tr, o) => ist15(S, t, tr, rKam([[o.t0, 5.6, 1354, 773], [o.t0 + 5, 5.8, 1352, 772]], tr));
const o15D = (S, t, tr, o) => { const le = aika('syke_leimahdus'), vi = aika('syke_viimeinen_aani'), ys = aika('syke_yksin');
  return ist15(S, t, tr, tr < le ? rKam([[o.t0, 5.8, 1352, 772], [le, 5.8, 1350, 771]], tr) : tr < vi ? rKam([[le, 4.3, 1372, 748], [vi, 4.6, 1374, 748]], tr) : rKam([[vi, 5.8, 1352, 760], [ys, 5.8, 1352, 764]], tr)); };
const laaja15 = (tr) => rKam([[aika('syke_yksin') + 0.9, 1.4, 1470, 620], [aika('kooda'), 1.34, 1450, 612]], tr);
const o15E = (S, t, tr, o) => ist15(S, t, tr, laaja15(tr), { kipinat: smooth(S.cue('aksentti_A_052').aika - 0.2, S.cue('aksentti_A_052').aika + 1.2, tr) });
const o15F = (S, t, tr, o) => { const p = istuja15(S, tr), u = sm(672.0, 672.7, tr); p.a.paa -= 26 * u; p.a.kaula -= 10 * u; return r15(S, tr, { x: XI, y: YI, suunta: -1, a: p.a, tikku: p.tikku, cam: laaja15(tr), kipinat: 1 }); };

// ---------------------------------------------------------------- K16 keskiyö. Raketit: [cue, x, y, säde] metreinä, väri
let RL = null; const raketit16 = (S) => (RL ||= [...[[53, 22.0, 12.5, 6.0], [54, 17.5, 7.2, 2.6], [55, 25.5, 16.0, 7.0], [56, 14.5, 8.6, 2.8], [57, 20.0, 12.0, 4.6], [58, 26.0, 14.0, 5.0], [59, 16.0, 11.0, 4.4], [60, 23.0, 13.0, 5.0], [61, 18.5, 10.2, 4.0], [62, 26.0, 8.4, 3.2], [63, 15.0, 16.5, 7.5], [64, 9.0, 13.0, 4.2], [65, 21.0, 16.0, 5.4], [66, 12.0, 18.0, 6.2], [67, 17.0, 14.0, 5.8], [68, 6.0, 15.0, 5.0], [69, 24.0, 16.5, 5.6]].map(([n, x, y, r]) => ({ t: S.cue('aksentti_A_0' + n).aika, x, y, r, v: PUNA, n })), { t: aika('kooda_2') + 0.02, x: 10.0, y: 17.0, r: 8.0, v: PUNA, n: 90 }, ...[0.8, 1.7, 2.5, 3.6, 4.4, 5.3].map((d, i) => ({ t: aika('kooda_huokaukset') + d, x: 8 + 3.1 * ((i * 5) % 6), y: 9.5 + 1.8 * (i % 3), r: 2.4, v: PUNA, n: 100 + i })), ...[0.9, 1.9, 2.8].map((d, i) => ({ t: aika('kooda_basso_laskee') + d, x: 8 + 5 * i, y: 12 + 2 * (i % 2), r: 3.6, v: PUNA, n: 120 + i })),
  { t: aika('F_duuri'), x: 11.0, y: 15.0, r: 8.0, v: VIHR, n: 200 }, { t: aika('F_huokaukset'), x: 17.0, y: 12.5, r: 5.0, v: VIHR, n: 201 }, { t: aika('F_huokaukset') + 3.2, x: 8.0, y: 13.0, r: 4.4, v: VIHR, n: 202 }, { t: aika('F_huokaukset') + 6.0, x: 13.0, y: 11.0, r: 3.6, v: VIHR, n: 203 }, { t: aika('loppuisku'), x: 12.0, y: 19.0, r: 7.0, v: VALK, n: 210 }].sort((a, b) => a.t - b.t));
const RGB = new Map([[PUNA, [255, 72, 56]], [VIHR, [150, 240, 110]], [VALK, [240, 244, 255]]]);
// raketit ruudun tasoon ja valon voimakkuus (punainen vasta ensimmäisestä puhkeamisesta, vihreä vain F-duurissa)
function taivas16(S, t) {
  const L = raketit16(S), raketit = []; let pv = 0, vv = 0;
  for (const r of L) { const d = t - r.t; if (d < -1.1 || d > 3.6) continue; raketit.push({ X: 250 + (r.x - 4) * 75, Y: 530 - r.y * 24, R: r.r * 24, d, vari: RGB.get(r.v), siemen: r.n }); const k = I.raketinValo(d) * Math.min(1, r.r / 5.5); if (r.v === PUNA) pv += k; else if (r.v === VIHR) vv += k; }
  const a = aika('kooda'), F = aika('F_duuri'), li = aika('loppuisku');
  return { raketit, punainen: t < a ? 0 : clamp(0.28 * (1 - smooth(F - 0.2, F + 0.6, t)) * smooth(a, a + 0.6, t) + 0.55 * Math.min(1, pv), 0, 0.85), vihrea: t < F ? 0 : clamp(0.52 * (1 - smooth(li - 1.2, li, t)) * smooth(F, F + 0.6, t) + 0.55 * Math.min(1, vv), 0, 0.8), savut: smooth(a + 3, F, t) };
}
// kulku keskiyöllä: [t, x, y]; välit tasaisia, pysähdykset toistuvina pisteinä
let PT = null;
const polku16 = () => (PT ||= (() => { const kh = aika('kooda_h_pohja'), ask = aika('kooda_askeleet'), F = aika('F_duuri');
  return [[676.9, XI, YI], [677.7, XI, YI], [678.5, 1420, Y_KATU], [679.2, 1470, Y_KATU], [681.5, 1890, Y_KATU], [kh + 0.3, 1890, Y_KATU], [695.1, 1000, Y_KATU], [ask - 0.15, 1000, Y_KATU], [ask + 0.3, 965, Y_KATU], [ask + 0.8, 965, Y_KATU], [ask + 1.2, 930, Y_KATU], [ask + 1.6, 930, Y_KATU], [ask + 2.0, 895, Y_KATU], [ask + 3.2, 895, Y_KATU], [F - 0.1, 430, Y_KATU]]; })());
const paikka16 = (t) => { const P = polku16(); let i = 0; while (i < P.length - 2 && t >= P[i + 1][0]) i++; const a = P[i], b = P[i + 1], u = clamp((t - a[0]) / (b[0] - a[0]), 0, 1); return { x: lerp(a[1], b[1], u), y: lerp(a[2], b[2], u) }; };
// hänen jälkensä: raitin päähän (oikealle) ja takaisin (vasemmalle), syntyvät hänen taakseen
function jaljet16(t) {
  const x = paikka16(t).x, takaisin = t >= aika('kooda_h_pohja') + 0.3, askel = SYKLI / 2, o = [], v = [];
  const xo = takaisin ? 1890 : x; if (t > 678.4) for (let k = 0; 1448 + k * askel < xo - 8; k++) o.push({ x: 1448 + k * askel, puoli: k & 1, u: clamp((xo - 8 - 1448 - k * askel) / 14, 0, 1) });
  if (takaisin) for (let k = 0; 1868 - k * askel > x + 8; k++) v.push({ x: 1868 - k * askel, puoli: k & 1, u: clamp((1868 - k * askel - x - 8) / 14, 0, 1) });
  return [{ askeleet: o }, { askeleet: v, suunta: -1 }];
}
// yhteinen: kävely polulla (vaihe paikasta, paino nopeudesta), suunta ja kääntymiset
function kulkija(S, tr, lepo = {}) {
  const p = paikka16(tr), v = Math.abs(paikka16(tr + 0.1).x - paikka16(tr - 0.1).x) / 0.2, w = smooth(4, 40, v);
  const li = aika('loppuisku'), kh = aika('kooda_h_pohja'), F = aika('F_duuri');
  const t1 = sm(676.9, 677.7, tr), t2 = sm(kh - 0.2, kh + 0.5, tr), t3 = sm(F + 0.1, F + 1.0, tr);
  const kn = tr < 682 ? kaannos(t1, -1, 1) : tr < F ? kaannos(t2, 1, -1) : kaannos(t3, -1, 1);
  let a = { ...seis, ...lepo }; a = sekoitaAsento(a, { ...kavely((p.x - 1000) / SYKLI * (kn.suunta)), paa: a.paa, kaula: a.kaula, s2: a.s2, kE: a.kE, kT: a.kT }, w);
  a.kaanto = kn.kaanto;
  return { x: p.x, y: p.y, suunta: kn.suunta, a, w, li };
}
const ry = (S, tr, n) => yo(S, tr, { ...taivas16(S, tr), jaljet: jaljet16(tr), ...n });
const o16A = (S, t, tr, o) => {
  const c54 = S.cue('aksentti_A_054').aika, paa = sm(o.t0 + 0.05, o.t0 + 0.8, tr), nou = sm(c54 - 0.1, c54 + 1.4, tr), k = kulkija(S, tr, { paa: -14, kaula: 0, kE: 1.8, kT: 1.8 });
  const p = istuja15(S, Math.min(tr, aika('kooda') - 0.05));
  let a = { ...p.a, paa: lerp(p.a.paa, -16, paa), kaula: lerp(p.a.kaula, 2, paa) }; a = sekoitaAsento(a, k.a, nou);
  if (nou >= 1) a = k.a; a.ilme = { ...sekoita(ILMEET.suru, ILMEET.ihmetys, paa), katseY: -0.2 };
  return ry(S, tr, { x: k.x, y: k.y, suunta: tr < 676.9 ? -1 : k.suunta, a, tikku: tr < c54 + 0.3 ? p.tikku : undefined, cam: rKam([[o.t0, 1.3, 1360, 575], [c54, 1.3, 1360, 575], [o.t0 + 6.4, 1.2, 1420, 540]], tr) });
};
// 16B ranta: raketit lähtevät telineestä
const o16B = (S, t, tr, o) => {
  const R = taivas16(S, t), L = raketit16(S).filter((r) => r.n >= 55 && r.n <= 62), takana = L.map((r, i) => I.raketti('ranta' + r.n, 19.6 + 1.25 * ((i * 3) % 4), 4.6 + 0.8 * ((i * 2) % 3), 2.0 + 0.1 * i, 1.5, t - r.t, PUNA, { nousu: 0.9, y0: 1.4, siemen: r.n, n: 48 }));
  const V = I.valaiseV(I.sekoitaV(YO, VALO.punainen, 0.45), PUNA, 0.5 * R.punainen);
  const kam = reitti([[o.t0, { x: 16.4, y: 2.2, z: -10.0, f: 0.37, sy: -0.13, kohd: 10.6, aukko: 2 }], [o.t0 + 3, { x: 17.1, y: 2.2, z: -9.6, f: 0.37, sy: -0.13, kohd: 10.2, aukko: 2 }]], t);
  return { maailma: rantaMaailma({ V, takana, lahteneet: L.filter((r) => t > r.t - 0.9).length }, t), kam };
};
const o16B2 = (S, t, tr, o) => {
  const c61 = S.cue('aksentti_A_061').aika, c62 = S.cue('aksentti_A_062').aika, ym = sm(c61 - 0.2, c62 + 0.4, tr), si = sm(c62 + 0.4, c62 + 1.2, tr), k = kulkija(S, tr, { paa: -6 + 16 * ym, kaula: 6 + 8 * ym, olat: -0.12 * ym });
  k.a.ilme = sekoita(ILMEET.ihmetys, ILMEET.suru, ym); k.a.ilme = { ...k.a.ilme, luomiAukko: lerp(k.a.ilme.luomiAukko ?? 0.7, 0, si) };
  return ry(S, tr, { x: k.x, y: k.y, suunta: k.suunta, a: k.a, cam: { z: 5.5 + 0.05 * Math.min(6, tr - o.t0), x: k.x + 8, y: 728 } });
};
const o16C = (S, t, tr, o) => {
  const k = kulkija(S, tr, { paa: 14 + 6 * Math.sin(tr * 1.3), kaula: 18, s2: 16 }), h = smooth(aika('kooda_huokaukset') - 1, aika('kooda_huokaukset') + 2, tr);
  let a = { ...k.a, s1: (k.a.s1 || 0) + 7 * Math.sin(tr * 2.1) * k.w, olat: -0.12 }; a.kaula += 6 * h; a.paa += 6 * h;
  a.ilme = sekoita(ILMEET.suru, { ...ILMEET.suru, suuAukko: 0.35 }, 0.7);
  return ry(S, tr, { x: k.x, y: k.y, suunta: k.suunta, a, hoyry: 1.1, cam: { z: 1.45, x: clamp(k.x - 60, 700, 1600), y: 615 } });
};
const o16D = (S, t, tr, o) => {
  const a63 = S.cue('aksentti_A_063').aika, ask = aika('kooda_askeleet'), bl = aika('kooda_basso_laskee'), F = aika('F_duuri');
  const hu = sm(a63 - 0.4, a63 + 0.1, tr) * (1 - sm(ask - 0.6, ask + 0.1, tr)), ny = sm(a63 - 1.0, a63 - 0.2, tr) * (1 - sm(F - 3.5, F - 1.5, tr));
  const k = kulkija(S, tr, { paa: 16, kaula: 16, s2: 12, olat: -0.1 });
  let a = k.a;
  if (hu > 0) a = sekoitaAsento(a, { ...UHMA, istuinLaji: 'ei', ikE: [0, 0, 0, 0], ikT: [0, 0, 0, 0] }, hu);
  if (ny > 0) a = TOIMINNOT.nyrkit(ny, { pohja: a, korkeus: 0 });
  a.ilme = sekoita(sekoita(ILMEET.suru, ILMEET.uupumus, smooth(ask, ask + 2, tr)), { ...ILMEET.raivo, huuto: 1, luomiAukko: 0.6, suuAukko: 0.95, leukaAlas: 0.75, suuLeveys: 0.35 }, hu);
  const cam = tr < a63 + 2.0 ? rKam([[o.t0, 3.2, 1010, 760], [a63, 4.4, 1005, 752], [a63 + 2.0, 4.6, 1005, 750]], tr) : tr < ask - 0.2 ? { z: 1.15, x: 960, y: 545 } : tr < bl ? { z: 3.4, x: 945, y: 775 } : rKam([[bl, 1.3, 880, 600], [F, 1.3, 760, 600]], tr);
  const vj = smooth(S.cue('aksentti_A_067').aika - 1.5, S.cue('aksentti_A_067').aika, tr);
  return ry(S, tr, { x: k.x, y: k.y, suunta: k.suunta, a, huuto: hu, hoyry: 1, heitto: [lerp(0.5, -1.5, vj), lerp(0.1, 0.16, vj)], cam });
};
const o16E = (S, t, tr, o) => {
  const F = aika('F_duuri'), li = aika('loppuisku'), ta = aika('suuri_tauko'), ylos = sm(F + 0.4, F + 1.6, tr), ov = sm(ta + 0.6, ta + 2.4, tr), ny = sm(li, li + 0.1, tr) * Math.exp(-Math.max(0, tr - li) / 0.4);
  const k = kulkija(S, tr, { paa: lerp(lerp(14, -20, ylos), 0, ov), kaula: lerp(lerp(16, -2, ylos), 8, ov), s2: 8, olat: -0.12 + 0.3 * ny, kE: 2.2, kT: 2.2 });
  k.a.ilme = { ...sekoita(ILMEET.uupumus, ILMEET.orpo, ylos), katseY: lerp(-0.25, 0.1, ov) };
  const cam = tr < F + 1.4 ? rKam([[F, 1.35, 720, 590], [F + 1.4, 1.45, 700, 600]], tr) : tr < li - 0.4 ? { z: 5.0 + 0.04 * (tr - F), x: 432, y: 752 } : rKam([[li - 0.4, 1.05, 940, 545], [ta, 1.05, 940, 548], [ta + 3.5, 1.3, 880, 630]], tr);
  const R = taivas16(S, tr);
  return ry(S, tr, { x: k.x, y: k.y, suunta: k.suunta, a: k.a, ...R, savut: R.savut * (1 - 0.3 * smooth(ta, ta + 5, tr)), cam });
};

// ---------------------------------------------------------------- K17 kynnys: portaat, kämmen oveen, ovi karmiin, istumaan
const oviReuna = (ovi) => 1353 + clamp(64 * (1 - 0.82 * ovi), 6, 64);   // oven lehden vapaa reuna (katu.js ovi)
const KAMMEN = 23;                                                      // kämmen hahmon origosta (teot.js OVI.x päämittaa)
let KU17 = null;
const tila17 = (S, t, tr) => {
  const c = (n) => S.cue('aksentti_A_0' + n).aika, a72 = c(72), a73 = c(73), a74 = c(74), h3 = aika('loppuhuokaus_3'), h = 1 - 0.7 * smooth(aika('sointu_1'), aika('loppukuvio') + 6, tr);
  const ovi = lerp(1, 0.12, smoother(a73 + 0.5, a74 + 0.3, tr)), X0 = oviReuna(1) - KAMMEN;
  KU17 ||= [[a72 - 0.1, 1350, Y_KATU], [a72 + 1.2, 1352, 822], [a72 + 2.4, 1350, 812], [a72 + 3.6, X0 + 3, Y_OVI]];
  let x = 1350, y = Y_KATU, vaihe = (1350 + 180) / SYKLI, w = 0;
  for (let i = 1; i < KU17.length; i++) { const u = smoother(KU17[i - 1][0], KU17[i - 1][0] + 1.2, tr); if (u <= 0) break; x = lerp(KU17[i - 1][1], KU17[i][1], u); y = lerp(KU17[i - 1][2], KU17[i][2], smoother(0.1, 0.8, u)) - 4 * Math.sin(PI * u); vaihe += 0.5 * u; w = Math.max(w, 0.75 * Math.sin(PI * u)); }
  let a = sekoitaAsento({ ...seis, paa: 10, kaula: 14, s2: 7 }, { ...kavely(vaihe), paa: 10 }, w);
  const kasi = sm(a73 - 1.0, a73, tr) * (1 - sm(h3, h3 + 1.0, tr)), tyonto = sm(a73 + 0.5, a74 + 0.3, tr);
  if (tr >= a73 + 0.5) x = oviReuna(ovi) - KAMMEN;
  if (tyonto > 0 && tyonto < 1) a = sekoitaAsento(a, { ...kavely(x / SYKLI), paa: 10 }, 0.3 * Math.sin(PI * tyonto));
  if (kasi > 0) { const km = kammenOveen(kasi); km.paa = lerp(8, 24, smooth(a74, a74 + 4, tr)); km.kaula = 18; a = sekoitaAsento(a, km, smooth(0, 0.35, kasi)); }
  // irti, kääntyminen ja istuutuminen selkä oveen
  const kn = kaannos(sm(h3 + 0.7, h3 + 1.9, tr), 1, -1), ist = sm(h3 + 1.6, h3 + 3.3, tr), siir = sm(h3 + 0.9, h3 + 3.0, tr);
  x = lerp(x, XI, siir); y = lerp(y, YI, ist);
  const laulu = smooth(aika('loppukuvio') - 0.4, aika('loppukuvio') + 0.6, tr) * (1 - smooth(aika('viimeinen') - 1.0, aika('viimeinen') + 0.6, tr));
  if (ist > 0) a = sekoitaAsento(a, { ...ISTU, kaula: 14, paa: 10 + 2 * Math.sin(tr * 0.9) }, ist);
  a.kaanto = kn.kaanto;
  a.ilme = sekoita(sekoita(sekoita(ILMEET.suru, ILMEET.uupumus, 0.8 * smooth(c(76) - 1, c(76) + 1.5, tr) * (1 - ist)), { ...ILMEET.suru, luomiAukko: 0 }, smooth(c(76), c(76) + 1, tr) * (1 - sm(h3, h3 + 1, tr))), { ...laulaaIlme(S, tr), kulmaSisa: 0.7 }, 0.8 * laulu);
  return { x, y, suunta: kn.suunta, a, ovi, oviValo: lerp(0.28, 1, smooth(0.12, 1, ovi)), jaljet: jaljet16(2000), savut: h, hiutaleet: [tr - aika('loppu_nappays_1') + 0.3, tr - aika('loppu_nappays_2') + 0.3], raystas: [{ talo: 'T4', u: tr - a73 - 1.8, x0: 1335, x1: 1440 }] };
};
const r17 = (S, t, tr, cam) => yo(S, tr, { ...tila17(S, t, tr), cam });
const o17A = (S, t, tr, o) => { const a73 = S.cue('aksentti_A_073').aika; return r17(S, t, tr, tr < a73 - 0.4 ? rKam([[o.t0, 3.0, 1360, 752], [a73 - 0.4, 3.6, 1360, 745]], tr) : rKam([[a73 - 0.4, 4.8, 1378, 737], [o.t0 + 11, 5.2, 1390, 737]], tr)); };
const o17B = (S, t, tr, o) => r17(S, t, tr, rKam([[o.t0, 4.2, 1375, 745], [o.t0 + 4, 5.6, 1388, 726], [o.t0 + 10, 5.8, 1388, 726]], tr));
const o17C = (S, t, tr, o) => { const h3 = aika('loppuhuokaus_3'); return r17(S, t, tr, rKam([[o.t0, 5.4, 1388, 728], [h3, 5.2, 1388, 730], [h3 + 2.6, 4.4, 1370, 755]], tr)); };
const o17D = (S, t, tr, o) => { const k = aika('loppukuvio'), n1 = aika('loppu_nappays_1'), n2 = aika('loppu_nappays_2'), v = aika('viimeinen');
  return r17(S, t, tr, rKam([[o.t0, 4.4, 1368, 757], [k, 3.6, 1320, 752], [n1 - 0.3, 1.45, 900, 625], [n2, 1.18, 955, 600], [v, 1.0, 960, 540]], tr)); };

export const otokset = [
  { id: '11E', alku: 'laajennus_laskee', f: o11E }, { id: '12A', alku: 'silta_huilu', f: o12A },
  { id: '12B', alku: 'laulu', f: o12B }, { id: '12C', alku: 'laulu_laskee', f: o12C }, { id: '12D', alku: 'laulu_fis', f: o12D }, { id: '12F', alku: 'laulu_a', f: o12F }, { id: '12G', alku: 'laulu_kaantyy', f: o12G }, { id: '12H', alku: 'laulu_c', f: o12H }, { id: '12I', alku: 'pitka_paisutus', f: o12I },
  { id: '13A', alku: 'laulu_e_molli', f: o13A }, { id: '13B', alku: 'kaari_2', f: o13B }, { id: '13C', alku: ['kaari_3', -0.2], f: o13C }, { id: '13D', alku: 'kaari_huippu', f: o13D }, { id: '13E', alku: 'kaari_4', f: o13E },
  { id: '14A', alku: 'lapimurto', f: o14A }, { id: '14B', alku: ['nousu_kirkas', -4.0], f: o14B }, { id: '14C', alku: 'juoksu_huipulle', f: o14C },
  { id: '15A', alku: 'syke', f: o15A }, { id: '15B', alku: 'syke_keski', f: o15B }, { id: '15C', alku: 'syke_huokaus', f: o15C }, { id: '15D', alku: 'syke_aalto', f: o15D }, { id: '15E', alku: ['syke_yksin', 0.9], f: o15E }, { id: '15F', alku: ['kooda', -3.4], f: o15F },
  { id: '16A', alku: 'kooda', f: o16A }, { id: '16B', alku: 'kooda_patarumpu', f: o16B }, { id: '16B2', alku: ['kooda_lasku', 1.6], f: o16B2 }, { id: '16C', alku: ['kooda_h_pohja', 0.7], f: o16C }, { id: '16D', alku: ['kooda_2', -1.3], f: o16D }, { id: '16E', alku: 'F_duuri', f: o16E },
  { id: '17A', alku: 'sointu_1', f: o17A }, { id: '17B', alku: 'sointu_2', f: o17B }, { id: '17C', alku: 'sointu_3', f: o17C }, { id: '17D', alku: ['loppukuvio', -1.6], f: o17D },
];
