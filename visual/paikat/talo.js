// paikat/talo.js – KYLÄN RAITTI (kohtaukset 11E–17D): katu.js:n puutalokatu suoraan edestä, ja rantakuvat 13C ja 16B (takaranta: nuotio, siluetit, rakettiteline). Omistaja: tuottaja.
import * as I from '../ilta.js';
import { kammenOveen } from '../teot.js';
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
  const lk = T.leimahdus || 0;
  out.push({ l: 'kehra', x: F[0], y: 1.1, z: F[1], jz: 3.2, r: 4.6 + 2.4 * lk, v: [1.0 * lep, 0.50 * lep, 0.17 * lep, (0.50 + 0.3 * lk) * el], pot: 3.0 }, { l: 'laikka', z: 99, x: F[0], pz: 0.2, w: 15, d: 9, v: [1.0, 0.55, 0.22, 0.55 * lep * el], pot: 1.5, lisa: 0.8 }, ...I.nuotio(F[0], 0, F[1], el, t, { koko: 1.25 + 1.0 * lk }));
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
    piirraJaljet(c, [{ polku: true, x0: 1425, x1: 2400, siemen: 5 }], T, K);   // monien kulkijoiden polku portailta oikealle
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
    const lahi = 1 - smooth(1440, 1650, n.x), lam = Math.max(smooth(1150, 1340, n.x) * 0.45 * lahi, (n.oviValo || 0) * lahi, n.kasvoValo || 0), su = n.suunta || 1, pu = n.punainen || 0, vi = n.vihrea || 0, h = HAHMO.korkeus;
    const valoV = pu > 0.05 ? '#FF6A5A' : vi > 0.05 ? '#C8F59A' : lam > 0.15 ? '#FFC27A' : '#B4C8EE';
    const o = { x: n.x, y: n.y, korkeus: h, suunta: su, asento: { ...n.a, istuinLaji: 'ei' }, kontakti: 0, varjo: n.y > Y_KATU - 3, tuuli: n.tuuli ?? 0.25, tuuliTukka: n.tuuli ?? 0.25, tuuliHelma: n.tuuli ?? 0.25,
      savyKohti: pu > 0.05 || vi > 0.05 ? [1, -0.45] : n.kasvoValo > 0 ? [-1, -0.2] : lam > 0.3 ? [1, -0.3] : [-1, -0.45], savyValo: valoV, savyVarjo: '#2C3A6A', varjoAlfa: n.varjoAlfa, savy: n.savy ?? 0.24 + 0.22 * Math.max(lam, pu, vi), jako: 0.15 };
    const heitto0 = KK.valo.heitto; if (n.heitto) KK.valo.heitto = n.heitto;
    const r = katuHahmo(c, o, KK); KK.valo.heitto = heitto0;
    if (!r) return;
    if (n.tikku !== undefined && r.k.otteet) { const m = c.getTransform(), k1 = Math.sqrt(Math.abs(m.a * m.d - m.b * m.c)) / (c.canvas.height / 1080), E = r.k.otteet.E; tikkuK(c, [n.x + E[0] / k1, n.y + E[1] / k1], su, h / 7.5, n.tikku); }
    if (n.puhelin > 0.01 && r.k.otteet) { const m = c.getTransform(), k1 = Math.sqrt(Math.abs(m.a * m.d - m.b * m.c)) / (c.canvas.height / 1080), E = r.k.otteet.E, px = n.x + E[0] / k1, py = n.y + E[1] / k1;
      c.save(); c.globalAlpha = n.puhelin; c.translate(px, py - 3); c.rotate(-0.35 * su); c.fillStyle = '#0E1222'; c.fillRect(-3.4, -8, 6.8, 13); c.fillStyle = '#DCEBFF'; c.fillRect(su > 0 ? -3.4 : 1.2, -7, 2.2, 11); c.restore();
      c.save(); c.globalCompositeOperation = 'lighter'; pilvi(c, r.suu[0] - su * 1, r.suu[1] + 2, 17, 17, '110,150,220', 0.5 * n.puhelin); c.restore(); }
    if (n.tikkuPutoaa !== undefined && r.k.otteet) { const m = c.getTransform(), k1 = Math.sqrt(Math.abs(m.a * m.d - m.b * m.c)) / (c.canvas.height / 1080), E = r.k.otteet.E, d = n.tikkuPutoaa, f = clamp(d / 0.42, 0, 1) ** 2, x = n.x + lerp(E[0] / k1, 14 * su, f), y = lerp(n.y + E[1] / k1, n.y + 1, f); tikkuK(c, [x, y], su, h / 7.5, lerp(60, 2, f)); if (d > 0.42 && d < 1.1) pilvi(c, x + su * 14, n.y, 16 + 20 * d, 6 + 6 * d, '232,240,255', 0.8 * (1.1 - d)); }
    const hP = h / 7.5, sm = [r.suu[0] - su * 0.1 * hP, r.suu[1] + 0.27 * hP], hu = n.huuto || 0;
    if ((n.hoyry ?? 0.7) > 0) katuHoyry(c, sm, t, su, h, (n.hoyry ?? 0.7) * (1 - hu), undefined, true);
    if (hu > 0.02) for (let j = 0; j < 12; j++) { const u = ((t / 1.1 + j / 12) % 1), e = 1 - (1 - u) ** 2, d = hP * (0.1 + 1.3 * e); pilvi(c, sm[0] + su * d * 0.92, sm[1] - d * 0.4, hP * (0.08 + 0.3 * e), hP * (0.07 + 0.22 * e), '255,241,244', 0.7 * hu * (1 - u) * Math.min(1, u * 8)); }
  });
}

// osan A omat tapahtumat: valosarjan heilahdus, koputus, oven tärinä ja saumalumi, ajolumi, puuskat, myrsky (tehdään vain, kun kenttä on annettu)
function efektitA(K, t, n) {
  const hiutale = (c, x, y, r, a) => { c.fillStyle = `rgba(214,228,252,${clamp(a, 0, 1)})`; c.beginPath(); c.arc(x, y, r, 0, 2 * PI); c.fill(); };
  if (n.sarja !== undefined) K.taso(0.9993, (c) => {   // sama valosarja kuin katu.js:ssä, mutta heiluu (n.sarja px)
    const x0 = 1075, x1 = 1455, y = 611, m = 4, lev = (x1 - x0 - 12) / m, pt = (i, u) => [x0 + 6 + lev * (i + u) + n.sarja * 4 * u * (1 - u), y + 4 * (12 + 0.6 * n.sarja * (i % 2 ? -1 : 1)) * u * (1 - u)];
    c.strokeStyle = '#12162C'; c.lineWidth = 1.4; c.beginPath(); for (let i = 0; i < m; i++) for (let j = 0; j <= 12; j++) { const q = pt(i, j / 12); j || i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]); } c.stroke();
    for (let l = 0; l < 13; l++) { const u = (l / 12) * m, i = Math.min(m - 1, Math.floor(u)), [x, yy] = pt(i, u - i), ly = yy + 4; pilvi(c, x, ly, 12, 12, '255,196,110', 0.6); c.fillStyle = '#FFE9B0'; c.beginPath(); c.ellipse(x, ly, 2.6, 3.4, 0, 0, 2 * PI); c.fill(); }
  });
  if (n.ikkunaK) K.taso(0.9992, (c) => { if (n.ikkunaK > 0) { c.save(); c.globalCompositeOperation = 'lighter'; pilvi(c, 1166, 689, 62, 68, '255,170,80', 0.32 * n.ikkunaK); c.restore(); } else { c.fillStyle = `rgba(16,20,48,${-0.62 * n.ikkunaK})`; c.fillRect(1136, 643, 61, 91); } });
  if (n.taristys > 0.02 || n.rako > 0 || n.lehti > 0.01) K.taso(R_D.hahmo + 0.0001, (c) => {
    if (n.taristys > 0.02) { const d = 4 * n.taristys * Math.sin(t * 70); c.strokeStyle = `rgba(70,96,160,${n.taristys})`; c.lineWidth = 2.5; c.strokeRect(1353 + 9 + d, 664, 46, 54); c.strokeRect(1353 + 9 + d, 730, 46, 60); c.strokeStyle = `rgba(3,6,18,${n.taristys})`; c.lineWidth = 3; c.strokeRect(1353 + d * 0.6, 652, 64, 150); }
    if (n.rako > 0) { c.save(); c.globalCompositeOperation = 'lighter'; const g = c.createLinearGradient(1415, 0, 1384, 0); g.addColorStop(0, `rgba(255,190,100,${0.55 * n.rako})`); g.addColorStop(1, 'rgba(255,190,100,0)'); c.fillStyle = g; c.fillRect(1384, 654, 31, 146); c.fillStyle = `rgba(255,224,160,${0.9 * n.rako})`; c.fillRect(1413, 653, 2.5, 148); c.restore(); }
    if (n.lehti > 0.01) { const w = 64 * clamp(n.lehti, 0, 0.8); c.fillStyle = '#121E46'; c.fillRect(1353, 653, w, 148); c.fillStyle = '#2A3C70'; c.fillRect(1353 + w - 3, 653, 3, 148); c.strokeStyle = '#24356A'; c.lineWidth = 3; if (w > 16) { c.strokeRect(1353 + w * 0.15, 665, w * 0.7, 52); c.strokeRect(1353 + w * 0.15, 730, w * 0.7, 58); } }
  });
  K.taso(R_D.hahmo - 0.0006, (c) => {
    if (n.isku > 0.05) { const [x, y] = n.iskuKasi; pilvi(c, x, y, 9, 9, '232,240,255', 0.75 * n.isku); c.strokeStyle = `rgba(236,242,255,${n.isku})`; c.lineWidth = 1.3; for (let i = 0; i < 6; i++) { const a = -1.9 + i * 0.75, r0 = 6 + 3 * (1 - n.isku), r1 = r0 + 5; c.beginPath(); c.moveTo(x + r0 * Math.cos(a), y + r0 * Math.sin(a)); c.lineTo(x + r1 * Math.cos(a), y + r1 * Math.sin(a)); c.stroke(); } }
    if (n.sauma > 0.05) for (let i = 0; i < 14; i++) { const v = 1 - n.sauma, x = i % 2 ? 1417 + 14 * v * hash1(i) : 1353 - 14 * v * hash1(i), y = 656 + 140 * hash1(i * 5) + 26 * v * hash1(i * 7); pilvi(c, x, y, (3 + 9 * v) * (0.5 + hash1(i * 9)), 2 + 5 * v, '226,236,255', 0.45 * n.sauma); for (let j = 0; j < 4; j++) hiutale(c, x + (hash1(i * 4 + j) - 0.5) * 18, y + 14 * v + 14 * hash1(i * 6 + j), 0.6 + 1.1 * hash1(i + j * 3), n.sauma); }
    for (const [u, k] of n.puuskat || []) if (u > 0 && u < 1.8) { const q = u / 1.8, a = 0.55 * Math.min(1, u * 5) * (1 - q), x = n.x + (n.puuskaSu || 1) * (13 + 24 * q * k), y = n.y - (n.puuskaY ?? 108) - 26 * q * k; for (let j = 0; j < 5; j++) pilvi(c, x + (j * 4.5 - 5) * k * (0.5 + q), y + (6 * hash1(j * 7) - 3) * k - j * 2 * q * k, (4 + 6 * q) * k * (0.7 + 0.5 * hash1(j)), (3 + 5 * q) * k, '214,226,255', a * (k > 2 ? 1.2 : 0.6)); }
    if (n.huutoA > 0.02) for (let j = 0; j < 14; j++) { const u = (t / 1.0 + j / 14) % 1, e = 1 - (1 - u) ** 2, x = n.x + 9 + 30 * e, y = n.y - 104 - 6 * e + (hash1(j) - 0.5) * 14 * e; pilvi(c, x, y, 2.5 + 8 * e, 2 + 6 * e, '236,238,252', 0.42 * n.huutoA * (1 - u) * Math.min(1, u * 8)); }
    for (const [u, x, y] of n.tuprut || []) if (u > 0 && u < 1.4) { const a = Math.min(1, u * 6) * (1 - u / 1.4); for (let j = 0; j < 7; j++) pilvi(c, x + (j - 3) * 9 * (0.6 + u), y + 34 * u * u + 8 * hash1(j + x), 12 + 13 * u, 9 + 9 * u, '236,244,255', 0.95 * a); for (let j = 0; j < 34; j++) hiutale(c, x + (hash1(j * 3) - 0.5) * 66, y + 16 * u + 120 * u * u * (0.3 + hash1(j * 5)), 1.2 + 2.2 * hash1(j), Math.min(1, a * 1.4)); }
    for (const u of n.harteilta || []) if (u > 0 && u < 0.9) for (let i = 0; i < 30; i++) hiutale(c, n.x + 6 + 46 * (hash1(i) - 0.3) * u + 9 * hash1(i * 3), n.y - 92 + 62 * u * u + 18 * hash1(i * 7) * (u - 0.3), 1.3 + 1.5 * hash1(i * 11), 1 - u / 0.9);
    if (n.vana > 0 && n.vana < 6.6) { const k = smooth(0, 0.5, n.vana) * (1 - smooth(5.6, 6.6, n.vana)); for (let i = 0; i < 90; i++) { const u = (t * 0.9 + hash1(i)) % 1, x = 1232 + 8 * (hash1(i * 3) - 0.5) * (1 + 3 * u) + 5 * Math.sin(u * 7 + i); hiutale(c, x, 600 + 215 * u * u + 8 * u, 1.2 + 1.8 * hash1(i * 5), k * (1 - 0.5 * u)); } pilvi(c, 1232, 815, 26, 9, '222,232,255', 0.5 * k); }
    if (n.paakku > 0 && n.paakku < 2.5) { const u = n.paakku, f = clamp(u / 0.4, 0, 1), y = u < 0.4 ? 612 + 112 * f * f : 725 + 260 * Math.max(0, u - 1.0) ** 2; if (y < 802) { for (let i = 0; i < 6; i++) hiutale(c, 1407 + 7 * (hash1(i) - 0.5), y + 6 * (hash1(i * 3) - 0.5), 1.2 + 1.8 * hash1(i * 7), 0.95); } }
    for (const [v, x, r] of [[n.kasa, 1344, 10], [n.paakku2, 1428, 7]]) if (v > 0 && v < 4) { const f = clamp(v / 0.42, 0, 1), y = 612 + 188 * f * f; if (f >= 1) { c.fillStyle = '#B9C8EC'; for (let i = 0; i < 9; i++) { c.beginPath(); c.arc(x + r * 3 * (hash1(i * 11) - 0.5), 801 - r * 0.28 * hash1(i * 13), r * (0.16 + 0.22 * hash1(i * 17)), 0, 2 * PI); c.fill(); } if (v < 1) pilvi(c, x, 796, r * (1.5 + 2 * v), r, '232,240,255', 0.8 * (1 - v)); } else { pilvi(c, x, y - r, r * 0.6, r * 2.4, '214,228,252', 0.25); for (let i = 0; i < 16; i++) hiutale(c, x + r * 1.1 * (hash1(i) - 0.5), y - r * 2 * hash1(i * 3) ** 2, r * (0.1 + 0.18 * hash1(i * 7)), 0.95); } }
    if (n.ylos > 0 && n.ylos < 4.5) for (let i = 0; i < 150; i++) { const u = n.ylos / 1.8 - 0.55 * hash1(i); if (u <= 0 || u >= 1.25) continue; const q = Math.min(1, u), x = 1300 + 160 * hash1(i * 3) + 18 * Math.sin(u * 6 + i), y = 805 - 215 * q * (0.6 + 0.4 * hash1(i * 7)) + 30 * Math.max(0, u - 1); hiutale(c, x, y, 0.5 + 1.3 * hash1(i * 5) ** 2, Math.min(1, u * 5) * (1.25 - u) * 1.2); }
    if (n.myrsky > 0.02) for (let i = 0; i < 170; i++) { const u = (t * (0.8 + 0.6 * hash1(i)) + hash1(i * 3)) % 1, ulos = i % 3 !== 0, x = ulos ? 1385 - 190 * u * (0.4 + hash1(i * 5)) * (i % 2 ? 1 : -0.6) : 1500 - 130 * u, y = 660 + 130 * hash1(i * 7) + (ulos ? 40 * u * (hash1(i * 9) - 0.3) : 20 * u); hiutale(c, x, y, 0.5 + 1.4 * hash1(i * 11) ** 2, n.myrsky * Math.sin(PI * u)); }
    if (n.sade > 0.02) for (let i = 0; i < 90; i++) { const u = (t * 0.7 + hash1(i * 2)) % 1, x = 1100 + ((520 * hash1(i * 3) + 260 * u) % 520), y = 600 + ((240 * hash1(i * 5) + 120 * u) % 240); c.strokeStyle = `rgba(214,228,252,${0.55 * n.sade * Math.sin(PI * u)})`; c.lineWidth = 1.4; c.beginPath(); c.moveTo(x, y); c.lineTo(x - 11, y - 4); c.stroke(); }
    if (n.hiljaLumi > 0) for (let i = 0; i < 60; i++) hiutale(c, 1315 + 140 * hash1(i * 3) + 3 * Math.sin(t + i), 630 + ((170 * hash1(i * 5) + 16 * n.hiljaLumi) % 170), 1 + 1.3 * hash1(i * 7), 0.85);
  });
  const A = n.ajolumi;
  if (A?.k > 0.01) K.taso(R_D.hahmo - 0.0007, (c) => {   // ajolumi virtaa kadun pinnassa oikealle
    const L = Math.max(-300, n.cam.x - 1000 / n.cam.z), W = 2000 / n.cam.z;
    for (let i = 0; i < 150; i++) { const v = 0.6 + hash1(i), x = L + ((hash1(i * 3) * W + t * 90 * v) % W), h = A.h * hash1(i * 5) ** 1.6, y = 853 + 14 * hash1(i * 7) - h + 2.5 * Math.sin(t * 3 + i), len = 7 + 15 * hash1(i * 9);
      c.strokeStyle = `rgba(216,229,255,${A.k * (0.42 - 0.18 * h / 40)})`; c.lineWidth = 0.6 + 1.0 * hash1(i * 11); c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x - len / 2, y + 2.5, x - len, y + 1); c.stroke(); }
    for (let i = 0; i < 18; i++) { const x = L + ((hash1(i * 13) * W + t * 70) % W); pilvi(c, x, 858 - A.h * 0.35, 46, 6 + A.h * 0.3, '200,216,250', 0.14 * A.k); }
    if (A.porras > 0.01) for (let i = 0; i < 70; i++) { const u = (t * 0.7 + hash1(i * 17)) % 1, x = 1300 + 150 * u, y = 828 - 30 * hash1(i * 19) * A.porras - 10 * u; c.strokeStyle = `rgba(216,229,255,${0.6 * A.porras * Math.sin(PI * u)})`; c.lineWidth = 1.4; c.beginPath(); c.moveTo(x, y); c.lineTo(x - 12, y + 2); c.stroke(); }
  });
  if (n.kulta > 0.01) K.taso(3, (c) => { c.save(); c.globalCompositeOperation = 'lighter'; pilvi(c, n.cam.x, 850, 900, 260, '190,130,40', 0.3 * n.kulta); for (let i = 0; i < 60; i++) { const u = (t * 0.25 + hash1(i)) % 1; c.fillStyle = `rgba(255,196,100,${n.kulta * Math.sin(PI * u)})`; c.beginPath(); c.arc(n.cam.x - 500 + 1000 * hash1(i * 3), 380 + 260 * hash1(i * 5) + 90 * u, 2.2, 0, 2 * PI); c.fill(); } c.restore(); });
}

const kortti = teeKortti({
  id: 'raitti', paletti: { tausta: '#0B1022' }, valo: R_VALO, horisontti: HOR, vesiraja: VR,
  kamera: () => ({ x: NYT.cam.x, y: NYT.cam.y, zoom: NYT.cam.z, kehys: 0 }),
  piirra: (K, t) => {
    const n = NYT, ovi_ = n.ovi || 0, T = {
      takapuut: 0, rinnetalot: 0, langat: 0, kynttilat: 0, lippu: 0, luukku: false, polkujaljet: 0, talot: R_TALOT, valosarja: { T4: n.sarja === undefined ? 1 : null }, ikkunat: { Wk: { pala: 1 } }, liekki: t, savu: 0.3 * t, tuuli: 0.3,
      lumisade: { t, tuuli: 0.3 }, ovet: { T4: ovi_ }, oviValo: { T4: n.kiila ? 0 : n.oviValo || 0 }, oviHeilu: { T4: n.heilu || 0 }, raystas: n.raystas || [],
      punainen: n.punainen || 0, vihrea: n.vihrea || 0,
      oviVino: { T4: n.vino ?? smooth(0.2, 0.9, ovi_) }, yo: n.yo ?? 1, etupenkka: 0, irtolumi: 1, pehmeaValo: 1, pieniHoyry: 1, jalkaKoko: 0.62,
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
    lyhtyR(K, t); jaljetR(K, T, n); hahmoR(K, t, n); efektitA(K, t, n); efektitB(K, t, n);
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
// ---------------- osa A (kohtaukset 11 loppu – 14): yhteiset apurit
const eh = (t, a, b, r = 0.3) => smooth(a - r, a, t) * (1 - smooth(b, b + r, t));   // ylös ennen a:ta, alas b:n jälkeen
// ovella hän on SELIN (valmis raitti edestä); kädet ik-kohteina pään mitoissa hahmon origosta, x oikealle, y ylös
const selka = (o = {}) => ({ ...seis, selin: 1, lx: -0.05, ly: 4.05, s1: -4, s2: 3, kaula: 0, paa: -8, olat: 0, vE: [-2, 12, 4], vT: [4, 12, 4], kE: 0, kT: 0, ...o });
const kadet = (a, E, T, wE = 1, wT = 1) => ({ ...a, ikE: E && wE > 0 ? [E[0], E[1], E[2] ?? 100, clamp(wE, 0, 1)] : a.ikE, ikT: T && wT > 0 ? [T[0], T[1], T[2] ?? 80, clamp(wT, 0, 1)] : a.ikT });
// kävely x(t): tasainen vauhti raitin vasemmasta päästä, pysähtyy portaiden eteen juuri ennen laulu_a:ta
let KU = null;
export function kulku(t) {
  if (!KU) { const a = aika('laajennus_laskee'), c = aika('laulu_a'), v = 55; KU = { m: matka([[a, v], [c - 1.0, v], [c - 0.2, 0]], 1335 - v * (c - 0.6 - a)) }; }
  return { x: KU.m.x(t), y: Y_KATU, v: (KU.m.x(t) + 180) / SYKLI, w: smooth(2, 35, KU.m.v(t)) };
}
const kulkuAsento = (k, lisa, ilme) => { const a = sekoitaAsento({ ...seis, ...lisa }, { ...kavely(k.v), paa: lisa.paa ?? -2, kE: lisa.kE ?? 0.35 }, k.w); a.ilme = ilme; return a; };
// ajolumi kadulla: matala 8:08,3 alkaen, polven korkeudelle 8:55,0, nilkkoihin kun hän kuuntelee ovea, lakkaa katkossa
function ajolumi(t) {
  const u = aika('h_urkupiste'), va = aika('vaisto'), lp = aika('lapimurto'), kt = aika('katko'), on = smooth(aika('dominantti') - 0.2, aika('dominantti') + 1.2, t) * (1 - smooth(kt, kt + 0.5, t));
  const kuuntelu = smooth(va, va + 0.8, t) * (1 - smooth(lp - 0.4, lp, t));
  return { k: on, h: lerp(lerp(9, 34, smooth(u - 0.3, u + 1.2, t)) + 6 * smooth(aika('huippu_h'), aika('lautanen_4'), t), 9, kuuntelu), porras: smooth(aika('kaari_4'), aika('kaari_4') + 2.5, t) * (1 - kuuntelu) };
}
const muistiin = (S, tr, k, a, cam, muut = {}) => raitti(S, tr, { x: k.x, y: k.y, a, cam, ajolumi: ajolumi(tr), ...muut });
const r12 = (S, tr, k, lisa, ilme, cam, muut = {}) => muistiin(S, tr, k, kulkuAsento(k, lisa, ilme), cam, muut);
const HYMY = { ...ILMEET.lepo, suuKaari: 0.55, luomiAukko: 0.62, kulmaUlko: 0.15, poskiJannitys: 0.3 };
// räystäältä varisevat ryöpyt: [hetki, x, talo]
const ryopyt = (tr, L) => L.filter(([a]) => tr >= a && tr < a + 3.5).map(([a, x, talo = 'T4']) => ({ talo, u: tr - a, x0: x - 62, x1: x + 62 }));
// ---------------- K11 loppu: kasvot lähellä (raketin hymy), 8:05,0 alkaen koko vartaloon
const o11E = (S, t, tr, o) => { const k = kulku(tr), a = aika('laajennus_laskee'), u = smoother(a + 3.0, a + 6.0, tr), puu = 0.5 + 0.5 * Math.sin((tr - a) * 4.6);
  const q = kulkuAsento(k, { paa: -5, s2: -1 + 2 * puu }, sekoita(HYMY, { ...HYMY, suuAukko: 0.3 }, puu * (1 - u)));
  return muistiin(S, tr, k, q, { z: Math.exp(lerp(Math.log(7.5), Math.log(2.1), u)), x: k.x + lerp(14, 150, u), y: lerp(748, 735, u) }, { hoyry: 1.2, kulta: 1 - smooth(a, a + 3.6, tr) }); };
// ---------------- K12: neljä lumiryöppyä, hyräily ja puhelin, lumet harteilta, huivi ja tukka, keinunta, ikkuna, jäljet, kolme askelmaa
const o12A = (S, t, tr, o) => { const k = kulku(tr), d = aika('silta_huilu'), L = [0, 1.3, 2.6, 3.9].flatMap((s, i) => { const x = kulku(d + s).x + 170 + 40 * (i % 2); return [[d + s, x, x < 310 ? 'T1' : 'T2'], [d + s + 0.12, x + 55, x + 55 < 310 ? 'T1' : 'T2']]; });
  const tuprut = [0, 1.3, 2.6, 3.9].map((s, i) => [tr - d - s, [215, 130, 455, 560][i], 604]);
  return r12(S, tr, k, { paa: -5 }, sekoita(ILMEET.ihmetys, ILMEET.lepo, smoother(o.t0 + 2, o.t0 + 4, tr)), { z: 2.1, x: k.x + 190, y: 705 }, { hoyry: 1.2, raystas: ryopyt(tr, L), tuprut }); };
// pää keinuu 5 + 3 neljäsosaa (tahti 4 s)
const keinu5 = (tr) => { const u = ((tr - aika('laulu')) % 4 + 4) % 4; return smooth(0, 0.5, u) * (1 - smooth(2.3, 2.8, u)); };
const o12B = (S, t, tr, o) => { const k = kulku(tr), up = smoother(o.t0, o.t0 + 1.0, tr), kats = smoother(o.t0 + 2.6, o.t0 + 3.2, tr) * (1 - smoother(o.t0 + 4.2, o.t0 + 4.8, tr));
  const a = kulkuAsento(k, { paa: lerp(lerp(8, -10, keinu5(tr)) + 10 * up, -8, kats), olat: -0.1 * up }, laulaaIlme(S, tr));
  return muistiin(S, tr, k, kadet(a, [1.15, 5.15, 55], null, up), { z: 4.2, x: k.x + 40, y: 752 }, { puhelin: up, hoyry: 1.1 }); };
const o12C = (S, t, tr, o) => { const k = kulku(tr), alas = smoother(o.t0 + 0.2, o.t0 + 1.3, tr), a = kulkuAsento(k, { paa: lerp(8, 2, alas) + 6 * keinu5(tr) - 3, s2: 3 * alas, olat: -0.08 * alas }, sekoita(laulaaIlme(S, tr), ILMEET.lepo, smooth(o.t0 + 0.5, o.t0 + 2.5, tr)));
  return muistiin(S, tr, k, kadet(a, [lerp(1.15, 0.2, alas), lerp(5.15, 3.9, alas), lerp(55, 20, alas)], null, 1 - smoother(o.t0 + 1.4, o.t0 + 2.2, tr)), { z: 5.2, x: k.x + 16, y: 758 }, { puhelin: 1 - smooth(o.t0 + 1.1, o.t0 + 1.35, tr), hoyry: 1.1 }); };
const o12D = (S, t, tr, o) => { const k = kulku(tr), n = aika('laulu_nousu'), pyy = eh(tr, o.t0 + 0.6, o.t0 + 3.2, 0.5), veto = 0.5 - 0.5 * Math.cos(2 * PI * (tr - o.t0 - 0.6) / 1.1);
  const hui = eh(tr, n, n + 0.45, 0.35), tuk = eh(tr, n + 0.8, n + 1.85, 0.35), sivu = 0.5 - 0.5 * Math.cos(2 * PI * (tr - n - 0.8) / 0.8);
  let a = kulkuAsento(k, { paa: -10 + 4 * keinu5(tr) + 8 * pyy - 4 * smooth(n, n + 1.5, tr), s2: -1 - 3 * smooth(n, n + 2, tr) }, sekoita(sekoita(ILMEET.ihmetys, ILMEET.lepo, 0.4), HYMY, smoother(n, n + 1.8, tr)));
  if (pyy > 0.01) a = kadet(a, [lerp(0.15, 0.95, veto), lerp(5.35, 4.35, veto), 140], null, pyy);
  if (hui > 0.01) a = kadet(a, [0.6, 5.25 + 0.2 * Math.sin((tr - n) * 9), 120], null, hui);
  if (tuk > 0.01) a = kadet(a, [lerp(0.05, -0.7, sivu), lerp(6.75, 6.6, sivu), 165], null, tuk);
  return muistiin(S, tr, k, a, { z: 3.8, x: k.x + 50, y: 750 }, { hoyry: 1, harteilta: pyy > 0.5 ? [tr - o.t0 - 0.9, tr - o.t0 - 2.0, tr - o.t0 - 3.1] : null }); };
const o12F = (S, t, tr, o) => { const P = 2.1, u = Math.max(0, tr - o.t0), v = 0.5 - 0.5 * Math.cos(2 * PI * u / P), a = selka({ s2: 3 - 2 * v, paa: -10 - 3 * v, jE: [0.42, 0.28 + 0.14 * v, 10 * v], jT: [-0.42, 0.28 + 0.14 * v, 10 * v], ly: 4.0 + 0.1 * v });
  return muistiin(S, tr, { x: 1385, y: Y_KATU - 4 * v }, a, rKam([[o.t0, 3.4, 1320, 752], [o.t0 + 8.5, 3.7, 1330, 752]], tr), { hoyry: 0.6, puuskat: [0, 1, 2, 3].map((i) => [u - i * P - 0.5, 1]) }); };
const o12G = (S, t, tr, o) => { const niel = eh(tr, o.t0 + 1.3, o.t0 + 1.6, 0.3), alas = smoother(o.t0 + 1.6, o.t0 + 2.4, tr) * (1 - smoother(o.t0 + 3.0, o.t0 + 3.9, tr));
  const a = { ...seis, paa: lerp(-6, 24, alas) + 5 * niel, kaula: lerp(3, 18, alas), s2: 5 * alas, olat: -0.16 * alas, kE: 0.35, ilme: sekoita({ ...ILMEET.ihmetys }, { ...ILMEET.orpo, katseY: 0.6 }, Math.max(alas, niel)) };
  return raitti(S, tr, { x: 1290, y: Y_KATU, suunta: -1, a, cam: rKam([[o.t0, 6.2, 1235, 738], [o.t0 + 4.3, 6.8, 1240, 736]], tr), ikkunaK: 0.35, ajolumi: ajolumi(tr), hoyry: 0.8 }); };
const o12H = (S, t, tr, o) => { const u = smoother(o.t0 - 0.2, o.t0 + 0.8, tr), a = selka({ s2: 3 - 7 * u, paa: -8 - 10 * u + 3 * Math.sin(tr * 2.2), kaula: -3 * u, ly: 4.05 + 0.05 * u });
  return muistiin(S, tr, { x: 1385, y: Y_KATU }, a, rKam([[o.t0, 2.7, 1360, 730], [o.t0 + 2.6, 2.4, 1620, 748]], tr), { hoyry: 1, puuskat: [0, 1, 2].map((i) => [tr - o.t0 - i * 0.8, 2.6]) }); };
const o12I = (S, t, tr, o) => { const p = aika('pitka_paisutus'), H = [p, p + 2.9, p + 5.9], Y = [Y_KATU, 822, 812, Y_OVI]; let y = Y_KATU, nosto = 0, puoli = 0;
  H.forEach((h, i) => { y = lerp(y, Y[i + 1], smoother(h + 0.25, h + 1.0, tr)); const n = eh(tr, h + 0.4, h + 0.55, 0.4); if (n > nosto) { nosto = n; puoli = i & 1; } });
  const nj = (j, k) => [j[0], j[1] + 0.85 * k, 25 * k], a = selka({ jE: nj([0.42, 0.28], puoli ? 0 : nosto), jT: nj([-0.42, 0.28], puoli ? nosto : 0), ly: 4.05 - 0.14 * nosto, s2: 3 + 4 * nosto, paa: -8 - 6 * smooth(p, p + 7, tr) });
  return muistiin(S, tr, { x: 1385, y }, a, rKam([[o.t0, 3.0, 1315, 750], [p + 8, 4.0, 1345, 725]], tr), { hoyry: 0.6, ikkunaK: 0.5 * smooth(p, p + 7, tr), puuskat: H.map((h) => [tr - h - 0.6, 1.4]) }); };
// ---------------- K13 koputus: 16 kutsua, kolme lyöntiä; 10–11 soivat rantakuvan aikana
const VOIMA = [0.1, 0.15, 0.18, 0.16, 0.22, 0.3, 0.45, 0.6, 0.75, 0, 0, 0.6, 0.75, 0.85, 0.95, 1];
function koputtaja(tr) { const P = (aika('lapimurto') - aika('patarumpukutsu')) / 16, k = clamp(Math.floor((tr - aika('patarumpukutsu') + 0.7) / P), 0, 15), ta = kutsuAika(k), q = LYONTI(), vo = VOIMA[k];
  const isk = Math.max(pulssi(tr - ta, 0.13, 0.09), pulssi(tr - ta - q, 0.13, 0.09), pulssi(tr - ta - 2 * q, 0.13, 0.09));
  return { k, vo, isk, kasi: smoother(ta - 0.65, ta - 0.15, tr) * (1 - smoother(ta + 2 * q + 0.3, ta + 2 * q + 0.9, tr)) }; }
// lyönnit, joista räystäs ja valosarja vastaavat
const lyonnit = () => VOIMA.flatMap((v, k) => (v ? [0, 1, 2].map((j) => [kutsuAika(k) + j * LYONTI(), v, k]) : []));
function sarjaK(tr) { let h = 0; for (const [a, v] of lyonnit()) { const d = tr - a; if (d > 0 && d < 3) h += (3.5 + 5 * v) * Math.exp(-d / 0.5) * Math.sin(2 * PI * 1.3 * d); }
  const e = tr - aika('kaari_2'); if (e > 0 && e < 5) h += 17 * Math.exp(-e / 1.6) * Math.sin(2 * PI * 0.9 * e);
  return clamp(h, -20, 20) * (1 - smooth(aika('vaisto'), aika('vaisto') + 0.25, tr) * (1 - smooth(kutsuAika(15) - 0.05, kutsuAika(15), tr))); }
const varisee = (tr) => ryopyt(tr, lyonnit().filter((q, i) => i % 3 === 0).map(([a, , k]) => [a + 0.05, 1262 + ((k * 67) % 165)]));
// koputtava käsi: irti ovesta vedetty -> rystyset ovessa
const koputa = (a, p, w = p.kasi) => (w <= 0.001 ? a : kadet({ ...a, kE: 1 }, [lerp(1.0 + 0.55 * p.vo, 0.5, p.isk), lerp(5.3 - 0.45 * p.vo, 5.6, p.isk), lerp(70, 112, p.isk)], null, w));
const KOPY = (tr) => { const p = koputtaja(tr); return { p, isk: p.isk * p.kasi }; };
const ovi13 = (S, tr, x, y, a, cam, muut = {}) => { const k = KOPY(tr), v = k.p.vo; return raitti(S, tr, { x, y, a, cam, ajolumi: ajolumi(tr), sarja: sarjaK(tr), raystas: varisee(tr), isku: k.isk, iskuKasi: [x + 14, y - 93], ovi: 0.001, heilu: -0.012 * v * v * k.isk, ...muut }); };
// kasvokuva: pää ja hartiat profiilissa keltaista seinää vasten; kädet eivät koske oveen
const kasvo = (S, tr, suunta, a, cam, muut = {}) => raitti(S, tr, { x: suunta < 0 ? 1292 : 1270, y: Y_OVI, suunta, a: { ...seis, kE: 0.3, kT: 0.3, ...a }, cam, ajolumi: ajolumi(tr), sarja: sarjaK(tr), ...muut });
const KV = (suunta, z = 7.6) => ({ z, x: suunta < 0 ? 1262 : 1298, y: 699 });
const o13A = (S, t, tr, o) => {
  const t0 = aika('laulu_e_molli'), u6 = aika('tahtilaji_6_4'), hu = aika('h_urkupiste'), ku = aika('patarumpukutsu'), k1 = aika('kaari_1'), kh = aika('kaari_1_huippu'), d = aika('kaari_d');
  const rinta = smoother(t0, t0 + 1.1, tr), nyr = smoother(t0 + 1.2, t0 + 1.9, tr) * (1 - smoother(ku - 0.7, ku - 0.4, tr)), varp = smoother(k1, kh, tr) * (1 - smoother(kh + 1.6, kh + 4.0, tr));
  const p = koputtaja(tr), sap = eh(tr, ku + 2 * LYONTI() + 0.55, ku + 2.0, 0.4), kah = eh(tr, kh + 0.95, kh + 1.35, 0.4), kal = smoother(d, d + 1.0, tr);
  let a = selka({ s1: -4 - 3 * rinta, s2: 7 - 10 * rinta - 7 * varp, ly: 3.93 + 0.14 * rinta + 0.14 * varp, kaula: -7 * varp, paa: -6 - 18 * varp + 22 * kal + 4 * sap, olat: -0.1 + 0.1 * rinta, jE: [0.42, 0.28 + 0.14 * varp, 18 * varp], jT: [-0.42, 0.28 + 0.14 * varp, 18 * varp] });
  if (nyr > 0.01) a = kadet({ ...a, kE: 1 }, [0.85, 5.55, 95], null, nyr);
  a = koputa(a, p); if (kah > 0.01) a = kadet({ ...a, kE: 0.2 }, [1.3, 4.35, 95], null, kah);
  return ovi13(S, tr, 1385 - 9 * sap - 5 * varp, Y_OVI, a, rKam([[o.t0, 2.7, 1295, 722], [ku - 1.4, 2.8, 1300, 722], [ku - 0.4, 4.4, 1352, 718], [k1 + 0.4, 4.4, 1350, 718], [k1 + 1.6, 3.6, 1305, 718], [kh + 3, 3.8, 1320, 718], [d + 2, 4.6, 1368, 712]], tr), { hoyry: 0.8, valoHahmo: 1 }); };
const o13B = (S, t, tr, o) => { const p = koputtaja(tr), a = koputa(selka({ paa: -6 + 4 * p.kasi }), p);
  return ovi13(S, tr, 1385, Y_OVI, a, rKam([[o.t0, 1.75, 1285, 662], [aika('kaari_3'), 2.35, 1315, 690]], tr), { hoyry: 0.8, vana: tr - aika('kaari_2_e'), sade: 1 }); };
const o13C = (S, t, tr, o) => { const r = aika('kaari_3'), kam = reitti([[o.t0, { x: 15.2, y: 2.0, z: -9.4, f: 0.37, sy: -0.06, kohd: 9.4, aukko: 2 }], [r + 5.6, { x: 16.9, y: 2.0, z: -9.0, f: 0.37, sy: -0.06, kohd: 9.4, aukko: 2 }]], t); return { maailma: rantaMaailma({ leimahdus: smooth(r - 0.1, r + 0.35, tr) * (0.35 + 0.65 * Math.exp(-Math.max(0, tr - r - 0.35) / 1.8)) }, t), kam }; };
// 9:27,8–9:35,3: kasvot ja ovikuva vuorotellen; ikkuna kirkastuu ja himmenee
const ikk = (tr) => smoother(aika('kaari_huippu') - 0.1, aika('kaari_huippu') + 0.5, tr) * (1 - smoother(aika('kaari_tummuu'), aika('kaari_tummuu') + 0.9, tr)) - 0.9 * smoother(aika('kaari_tummuu'), aika('kaari_tummuu') + 0.9, tr);
const o13Dk = (S, t, tr, o) => { const k = aika('kaari_huippu'), u = smoother(k - 0.1, k + 0.7, tr);
  return kasvo(S, tr, -1, { s2: -1 - 4 * u, paa: -2 - 7 * u, ilme: sekoita({ ...ILMEET.lepo }, { ...HYMY, suuKaari: 0.75, luomiAukko: 0.75 }, u) }, KV(-1), { ikkunaK: ikk(tr), kasvoValo: 0.3 + 0.7 * Math.max(0, ikk(tr)) }); };
const o13Do = (S, t, tr, o) => { const p = koputtaja(tr), a = koputa(selka({ paa: -4 + 8 * eh(tr, o.t0 + 0.3, o.t0 + 0.45, 0.2) }), p);
  return ovi13(S, tr, 1385, Y_OVI, a, { z: 4.9, x: 1365, y: 714 }, { ikkunaK: ikk(tr), paakku: tr - S.cue('aksentti_A_046').aika, hoyry: 0.7 }); };
const o13Dk2 = (S, t, tr, o) => { const u = smoother(aika('kaari_tummuu'), aika('kaari_tummuu') + 1.7, tr);
  return kasvo(S, tr, -1, { s2: 8 * u - 3, paa: -6 + 18 * u, kaula: 3 + 8 * u, olat: -0.14 * u, ilme: sekoita({ ...HYMY, suuKaari: 0.75 }, { ...ILMEET.suru, suuKaari: -0.55 }, u) }, KV(-1), { ikkunaK: ikk(tr), kasvoValo: 1 - u }); };
const o13Do2 = (S, t, tr, o) => { const p = koputtaja(tr), ff = aika('kaari_tummuu') + 3.2, kats = eh(tr, ff + 0.55, ff + 1.5, 0.45);
  let a = koputa(selka({ s2: 8, paa: 2 - 26 * kats, kaula: -10 * kats, olat: -0.12 }), p); if (tr > kutsuAika(12) && p.k === 12) a = kadet({ ...a, kE: 1 }, [0.75, 5.0, 100], null, smooth(kutsuAika(12) + 2 * LYONTI() + 0.1, kutsuAika(12) + 2 * LYONTI() + 0.3, tr));
  a.kaanto = lerp(0.62, -0.6, kats);
  return ovi13(S, tr, 1385, Y_OVI, a, rKam([[o.t0, 3.8, 1330, 720], [aika('kaari_4'), 4.2, 1340, 718]], tr), { ikkunaK: ikk(tr), kasa: tr - ff, hoyry: 0.7 }); };
const o13E = (S, t, tr, o) => {
  const k4 = aika('kaari_4'), va = aika('vaisto'), yk = aika('kutsu_yksin'), p = koputtaja(tr), varp = smoother(k4, k4 + 1.2, tr) * (1 - smoother(va - 0.3, va + 0.4, tr)), kuu = smoother(va + 0.25, va + 0.85, tr) * (1 - smoother(yk - 0.55, yk - 0.1, tr)), jaa = smooth(yk + 0.8, yk + 1.0, tr);
  let a = selka({ s2: 3 - 4 * varp + 13 * kuu, s1: -4 + 7 * kuu, paa: -8 + 30 * kuu, kaula: 16 * kuu, ly: 4.05 + 0.12 * varp - 0.1 * kuu, jE: [0.42, 0.28 + 0.14 * varp, 18 * varp], jT: [-0.42, 0.28 + 0.14 * varp, 18 * varp] });
  if (kuu > 0.01) a = kadet({ ...a, kE: lerp(1, 0, kuu) }, [0.95, 5.3, 150], null, Math.max(kuu, p.kasi)); else a = koputa(a, p, Math.max(p.kasi, jaa));
  return ovi13(S, tr, 1385 + 4 * kuu, Y_OVI, a, rKam([[o.t0, 4.4, 1352, 715], [va, 4.6, 1356, 714], [va + 0.9, 5.8, 1378, 708], [yk - 0.3, 5.8, 1378, 708], [yk + 0.4, 4.8, 1360, 714]], tr), { hoyry: 0.7 * (1 - kuu), paakku2: tr - yk - 0.2 }); };
const o13F = (S, t, tr, o) => { const u = smoother(o.t0, o.t0 + 0.8, tr);
  return kasvo(S, tr, 1, { s2: 8, paa: 14 - 8 * u, kaula: 8, ilme: sekoita({ ...ILMEET.orpo, luomiAukko: 0.15 }, { ...ILMEET.uhma, luomiAukko: 0.85 }, u) }, KV(1), { hoyry: 0.8 }); };
// ---------------- K14 ovi: hakkaa nyrkeillä, olkapää, puuska, syöksy, murtuminen, pauhu, katko
const HV = 2.35, iskuV = (tr) => (tr - aika('lapimurto')) * HV;   // nyrkit vuorotellen: kaksi iskua kierrosta kohti
const X_LOPPU14 = 1338;   // K15 alkaa tästä
const lyoja = (tr) => { const v = iskuV(tr), c = Math.cos(2 * PI * v), uE = smooth(0, 1, 0.5 + 0.5 * c), uT = 1 - uE, k = (u, s) => [s * lerp(1.45, 0.45, u ** 2), lerp(4.6, 5.75, u ** 2), 90 + s * 20 * u];
  return kadet(selka({ kE: 1, kT: 1, ly: 3.9, s1: 2 * c, s2: 6 * c, paa: 6 * c - 2, olat: 0.3, jE: [0.62, 0.28, 0], jT: [-0.62, 0.28, 0] }), k(uE, 1), k(uT, -1)); };
const isku = (tr) => { const u = iskuV(tr) * 2, d = (u - Math.floor(u + 0.08)) / (HV * 2); return tr < aika('lapimurto') - 0.05 ? 0 : clamp(Math.exp(-Math.max(0, d) / 0.09), 0, 1); };
const o14A = (S, t, tr, o) => { const l = aika('lapimurto'), i = isku(tr), a = sekoitaAsento(koputa(selka(), { vo: 1, isk: 0 }, 1), lyoja(tr), smooth(l - 0.1, l + 0.12, tr));
  return raitti(S, tr, { x: 1385 + 3 * Math.cos(PI * 2 * iskuV(tr)), y: Y_OVI, a, cam: rKam([[o.t0, 4.6, 1365, 710], [o.t0 + 0.9, 3.8, 1345, 708]], tr), ovi: 0.001, taristys: i, sauma: i, sarja: 9 * smooth(aika('lapimurto_ylhaalla') - 0.6, aika('lapimurto_ylhaalla'), tr) * Math.sin(tr * 7), raystas: ryopyt(tr, [[l, 1300], [l + 0.05, 1385], [l + 0.1, 1430], [l + 0.45, 1345]]), ajolumi: ajolumi(tr), hoyry: 1.2 }); };
const o14Ak = (S, t, tr, o) => { const v = 0.5 - 0.5 * Math.cos((tr - o.t0) * 2 * PI * HV), a = aika('lapimurto_ylhaalla');
  return kasvo(S, tr, 1, { s1: 8 + 4 * v, s2: 14 + 8 * v, kaula: 16, paa: 2 + 6 * v, olat: 0.25, ilme: { ...ILMEET.raivo, huuto: 0.75 + 0.25 * v, suuAukko: 0.85, leukaAlas: 0.55 } }, KV(1, 7.2), { sarja: 9 * Math.sin(tr * 7), huutoA: smooth(a - 0.2, a + 0.2, tr), hoyry: 0 }); };
const o14A2 = (S, t, tr, o) => raitti(S, tr, { x: 1385 + 3 * Math.cos(PI * 2 * iskuV(tr)), y: Y_OVI, a: lyoja(tr), cam: { z: 4.2, x: 1355, y: 712 }, ovi: 0.001, taristys: isku(tr), sauma: isku(tr), sarja: 10 * Math.sin(tr * 7), raystas: ryopyt(tr, [[o.t0 - 0.3, 1330], [o.t0 + 0.6, 1420]]), ajolumi: ajolumi(tr), hoyry: 1.2 });
const o14B = (S, t, tr, o) => { const nk = aika('nousu_kirkas'), t0 = aika('lapimurto') + 5.0, P = (nk - t0) / 4, u = (((tr - t0) / P) % 1 + 1) % 1, taka = smoother(0.2, 0.7, u) * (1 - smoother(0.82, 1.0, u)), osu = u < 0.3 && tr > t0 + 0.5 ? Math.exp(-u * P / 0.12) : 0, tyo = tr < t0 + 0.5 ? 0 : (1 - taka) * (u < 0.3 ? 1 : 0.4), raolla = smooth(nk - 0.05, nk + 0.2, tr);
  const a = selka({ s1: 10 * tyo - 4 * taka, s2: 3 + 24 * tyo - 8 * taka, kaula: 12 * tyo, paa: -4 + 26 * tyo, olat: 0.2, ly: 4.0 - 0.18 * tyo, kE: 1, kT: 1, jE: [0.7, 0.28, 0], jT: [-0.6 - 0.3 * taka, 0.28, 0], vE: [6, 20, 4], vT: [8, 30, 4] });
  return raitti(S, tr, { x: 1381 + 14 * tyo - 16 * taka, y: Y_OVI + 8 * taka, a, cam: rKam([[o.t0, 4.2, 1352, 716], [nk - 0.3, 4.6, 1365, 712], [nk + 4.5, 6.0, 1388, 708]], tr), ovi: 0.001 + 0.085 * raolla, oviValo: 0.35 * raolla, rako: raolla, taristys: osu, sauma: osu, sarja: 8 * osu * Math.sin(tr * 20) + 3 * Math.sin(tr * 3), ajolumi: ajolumi(tr), hoyry: 1.2, valoHahmo: raolla }); };
// puuska (9:58,2), lataus (10:00,0) ja syöksy (10:04,5)
const o14C = (S, t, tr, o) => { const p0 = aika('juoksu_huipulle'), hh = aika('huippu_h'), l = aika('lautanen_4'), taka = smoother(p0 + 0.3, p0 + 1.5, tr), lat = smoother(hh, hh + 3.6, tr), syo = smooth(l - 0.28, l - 0.02, tr), vap = Math.sin(tr * 17) * lat * (1 - syo);
  const a = selka({ s1: lerp(-4 - 6 * lat, 14, syo), s2: lerp(lerp(-7 * taka, -14, lat), 30, syo) + 0.8 * vap, paa: lerp(lerp(-8 - 14 * taka, 8, lat), 30, syo), kaula: 14 * syo, olat: 0.15 + 0.2 * lat, ly: lerp(4.05 - 0.3 * lat, 3.85, syo), kE: 1, kT: 1, jE: [lerp(0.42, 0.85, lat), 0.28, 0], jT: [lerp(-0.42, -0.85, lat), 0.28, 0], vE: [4 + 10 * lat, 20 + 30 * lat, 4], vT: [6 + 8 * lat, 20 + 40 * lat, 4] });
  return raitti(S, tr, { x: lerp(lerp(1385, 1362, taka) - 10 * lat, 1396, syo), y: lerp(Y_OVI + 10 * taka + 4 * lat, Y_OVI, syo), a, cam: rKam([[o.t0, 3.4, 1345, 712], [p0 + 1.8, 2.9, 1335, 690], [hh, 3.0, 1338, 695], [l, 3.9, 1360, 718]], tr), ovi: 0.086, oviValo: 0.35, rako: 1, sarja: (6 + 8 * lat) * Math.sin(tr * 6) - 10 * taka, ylos: tr - p0, sade: lat, raystas: ryopyt(tr, [[p0 + 1.6, 1330], [hh + 1.5, 1410], [hh + 3.2, 1290]]), ajolumi: ajolumi(tr), hoyry: 1.1, tuuli: 0.3 + 0.6 * lat, valoHahmo: 0.6 }); };
// ovi murtuu ja paukkuu: oviHeilu kimmottaa lehden näkyviin oviaukkoon ja takaisin
const pauke = (tr) => { const d = tr - aika('lautanen_4'); return d < 0.35 || tr > aika('katko') ? 0 : -0.1 + 1.2 * Math.abs(Math.sin(PI * (d - 0.35) / 0.85)) * (0.8 + 0.2 * Math.sin(d * 2.3)); };
function murrettu(S, tr, x, y, a, cam, muut = {}) { const l = aika('lautanen_4'), kt = aika('katko'), d = tr - l, myrsky = 1 - smooth(kt, kt + 0.15, tr), av = smooth(-0.02, 0.18, d), h = pauke(tr);
  return raitti(S, tr, { x, y, a, cam, ovi: lerp(0.086, 1 - 0.55 * Math.max(0, h), av), heilu: 0.12 * Math.min(h, 0) * myrsky, lehti: Math.max(0, h), oviValo: lerp(0.35, 1 - 0.35 * Math.max(0, h), av), valoHahmo: 1, sarja: 17 * Math.sin(tr * 8.3) * myrsky, myrsky: av * myrsky, sade: myrsky, hiljaLumi: smooth(kt, kt + 0.4, tr) * (tr - kt), tuuli: 0.25 + 0.7 * myrsky, ajolumi: ajolumi(tr), hoyry: 1,
    raystas: ryopyt(tr, [[l, 1330], [l + 0.06, 1420], [l + 1.7, 1290], [l + 3.2, 1405], [l + 4.8, 1320], [l + 6.4, 1430], [l + 8.0, 1300]]), ...muut }); }
const uhmaa = (tr) => { const l = aika('lautanen_4'), kt = aika('katko'), pys = smoother(l + 0.7, l + 1.3, tr), auki = smoother(kt + 0.6, kt + 2.4, tr), huu = 0.5 + 0.5 * Math.sin((Math.min(tr, kt) - l) * 2 * PI / 1.7), h = lerp(1, 0.2, auki);
  return kadet(selka({ kE: h, kT: h, s1: -2, s2: lerp(5 + 8 * huu, 6, auki), paa: lerp(2 - 10 * huu, 0, auki), olat: lerp(0.3, 0.05, auki), ly: 3.92, jE: [0.75, 0.28, 0], jT: [-0.7, 0.28, 0], vE: [-2, 12, 4], vT: [4, 12, 4] }), [1.5, 6.55 + 0.2 * huu, 100], [-1.5, 6.55 + 0.2 * huu, 80], pys * (1 - auki), pys * (1 - auki)); };
const o14D = (S, t, tr, o) => { const l = aika('lautanen_4'), hor = smoother(l, l + 0.45, tr), pys = smoother(l + 0.6, l + 1.3, tr);
  let a = sekoitaAsento(selka({ s2: 30, s1: 14, paa: 30, kaula: 14, ly: 3.85, kE: 1, kT: 1 }), selka({ s2: 14, paa: 8, ly: 3.7, jE: [0.95, 0.28, 0], jT: [-0.7, 0.28, 0], vE: [30, 30, 4], vT: [40, 30, 4] }), hor); a = sekoitaAsento(a, uhmaa(tr), pys);
  return murrettu(S, tr, lerp(lerp(1396, 1400, hor), 1385, pys), Y_OVI, a, rKam([[l, 1.9, 1300, 672], [l + 4.3, 2.15, 1310, 682]], tr), { hoyry: 1.2 }); };
const o14E = (S, t, tr, o) => murrettu(S, tr, 1385, Y_OVI, uhmaa(tr), { z: 4.0, x: 1350, y: 710 }, { huutoA: 0.5 + 0.5 * Math.max(0, Math.sin((tr - o.t0) * 2 * PI / 1.7)), hoyry: 0 });
const o14F = (S, t, tr, o) => { const kt = aika('katko'), v = 0.5 + 0.5 * Math.sin((Math.min(tr, kt - 0.3) - o.t0) * 2 * PI / 1.5), jah = smooth(kt - 0.05, kt + 0.1, tr), tyh = smoother(kt + 0.5, kt + 1.8, tr);
  const il = { ...ILMEET.raivo, huuto: lerp(0.6 + 0.4 * v, 0, jah), suuAukko: lerp(0.65 + 0.3 * v, 0.95, jah), leukaAlas: lerp(0.5, 0.75, jah), luomiAukko: lerp(0.45, 0.9, jah) };
  return kasvo(S, tr, 1, { s1: 8, s2: lerp(12 + 9 * v, 14, jah), kaula: 14, paa: lerp(-4 + 10 * v, 0, jah), olat: lerp(0.25, 0.05, tyh), ilme: sekoita(il, { ...ILMEET.tyhja, suuAukko: 0.85, leukaAlas: 0.65, luomiAukko: 0.85 }, tyh) }, rKam([[o.t0, 6.8, 1298, 700], [kt, 7.8, 1296, 698]], Math.min(tr, kt)), { ovi: 1 - 0.55 * Math.max(0, pauke(tr)), oviValo: 1, valoHahmo: 1, huutoA: (0.5 + 0.5 * v) * (1 - jah), hoyry: jah, sarja: 17 * Math.sin(tr * 8.3) * (1 - jah), myrsky: 1 - jah, sade: 1 - jah }); };
const o14G = (S, t, tr, o) => murrettu(S, tr, 1385, Y_OVI, uhmaa(tr), { z: 3.6, x: 1345, y: 712 });

// ================================================================ K15–K17: sama raitti, ovi auki; K17:ssä ovi vedetään karmiin
const sm = (a, b, t) => smoother(a, b, t);
const XI = 1398, YI = 822;   // istumapaikka: takamus kynnyksellä, selkä oikeaa ovenpieltä vasten, jalat askelmalla
const ISTU = { ...ISTUU, ly: 1.38, istuinLaji: 'ei', ikE: [1.25, 2.75, 95, 0] };
const kasiE = (a, ik, k = 1, kE = a.kE) => (k <= 0 ? a : sekoitaAsento({ ...a, ikE: a.ikE?.[3] ? a.ikE : [ik[0], ik[1], ik[2], 0] }, { ...a, ikE: ik, kE }, k));
// kääntyminen: pää ja vartalo katsojaa kohti, puoli vaihtuu keskellä
const kaannos = (u, a, b) => ({ suunta: u < 0.5 ? a : b, kaanto: u < 0.5 ? lerp(0.6, 0.82, 2 * u) : lerp(0.82, 0.6, 2 * u - 1) });
// K15–K17:n lisäefektit (vain, kun kenttä on annettu)
function efektitB(K, t, n) {
  const hiutale = (c, x, y, r, a) => { c.fillStyle = `rgba(236,244,255,${clamp(a, 0, 1)})`; c.beginPath(); c.arc(x, y, r, 0, 2 * PI); c.fill(); };
  // oviaukon valokiila portailla: leveys = oven rako
  if (n.kiila) K.taso(0.99835, (c) => { const [e, a] = n.kiila, x1 = 1417, w = Math.max(2.5, x1 - e), cx = x1 - w / 2, PL = 22 + 98 * Math.min(1, Math.max(0, (w - 4) / 40)) /* kapea rako: valo vain ylimmälle portaalle */, g = c.createLinearGradient(0, Y_OVI, 0, Y_OVI + PL); g.addColorStop(0, `rgba(255,206,122,${0.62 * a})`); g.addColorStop(0.55, `rgba(255,196,104,${0.36 * a})`); g.addColorStop(1, 'rgba(255,190,100,0)'); c.fillStyle = g; c.beginPath(); c.moveTo(cx - w / 2, Y_OVI - 2); c.lineTo(cx + w / 2, Y_OVI - 2); c.lineTo(cx + w * 1.25, Y_OVI + PL); c.lineTo(cx - w * 1.25, Y_OVI + PL); c.closePath(); c.fill(); });
  K.taso(R_D.hahmo - 0.0008, (c) => {
    // hieno lumipöly leijuu oviaukon valossa (tummempi sävy, jotta erottuu keltaista vasten)
    if (n.poly > 0.01) for (let i = 0; i < 90; i++) { const u = (t * (0.035 + 0.03 * hash1(i)) + hash1(i * 3)) % 1, x = 1384 + 31 * hash1(i * 5) + 4 * Math.sin(t * 0.9 + i), y = 645 + 150 * u + 2 * Math.sin(t * 2 + i * 3); hiutale(c, x, y, 0.45 + 0.75 * hash1(i * 7), n.poly * (0.65 + 0.35 * Math.sin(t * 3 + i))); }
    // oven päältä valahtava lumi
    for (const [d, m] of n.ovilumi || []) if (d > 0 && d < 1.6) for (let i = 0; i < m; i++) { const y = 646 + (60 + 190 * hash1(i * 7)) * d * d + 14 * hash1(i * 3); if (y < 801) hiutale(c, 1358 + 55 * hash1(i) + 5 * d * (hash1(i * 9) - 0.5), y, 0.7 + 1.7 * hash1(i * 11) ** 2, 0.95 * Math.min(1, d * 8)); }
  });
  // tuuli nostaa kadulta lumipölyä kerran
  if (n.katupoly > 0 && n.katupoly < 3.4) K.taso(R_D.hahmo - 0.0009, (c) => { const u = n.katupoly / 3.4, nousu = Math.sin(PI * Math.min(1, u * 1.15)), a = Math.min(1, u * 6) * (1 - u); for (let i = 0; i < 14; i++) pilvi(c, 1150 + 36 * i + 90 * u, 852 - 50 * nousu * (0.4 + hash1(i)), 40 + 20 * u, 10 + 18 * nousu, '214,226,252', 0.5 * a); for (let i = 0; i < 260; i++) hiutale(c, 1130 + 520 * hash1(i * 3) + 110 * u, 855 - 95 * nousu * hash1(i * 5), 0.5 + 1.2 * hash1(i * 7), a * 1.5); });
  // palanut tikku lumessa kadun päässä
  if (n.tikkuMaassa) K.taso(R_D.jaljet - 0.00005, (c) => tikkuK(c, [1904, Y_KATU + 1], 1, HAHMO.korkeus / 7.5, 2));
  // kipinäryöppy kattojen takaa: nousee ja sammuu kesken nousun (lämmin keltainen)
  if (n.ryoppy > 0 && n.ryoppy < 1.75) K.taso(3, (c) => { c.save(); c.globalCompositeOperation = 'lighter'; const u = n.ryoppy, a = smooth(0, 0.12, u) * (1 - smooth(1.2, 1.7, u)); for (let i = 0; i < 90; i++) { const v = u - 0.35 * hash1(i * 3); if (v <= 0) continue; const x = 1880 + 110 * (hash1(i) - 0.5) * (0.3 + v), y = 420 - (240 * v - 75 * v * v) * (0.55 + 0.45 * hash1(i * 5)); c.strokeStyle = `rgba(255,${190 + (i % 3) * 25},90,${a * (0.5 + 0.5 * hash1(i * 7))})`; c.lineWidth = 3 + 3 * hash1(i * 11); c.lineCap = 'round'; c.beginPath(); c.moveTo(x, y); c.lineTo(x - 2 * (hash1(i) - 0.5), y + 14); c.stroke(); } pilvi(c, 1880, 320, 150, 190, '255,180,80', 0.3 * a); c.restore(); });
}
// murtunut ovi nytkähtää saranallaan jokaisella näppäyksellä (kaksi tahdissa): sama koko syke_yksin asti, sitten pienenee ja pysähtyy
function syke(t) {
  const a = aika('syke'), SP = (aika('kooda') - a) / 73, loppu = aika('kooda') - 0.3, ys = aika('syke_yksin'), n = Math.floor((t - a) / SP), tn = a + n * SP, d = t - tn;
  if (n < 0 || tn > loppu - 0.5 || t > loppu) return 0;
  const koko = tn < ys ? 1 : 1 - (tn - ys) / (loppu - ys);
  return koko * (d < 0.08 ? smooth(0, 0.08, d) : Math.exp(-(d - 0.08) / 0.28));   /* hitaampi palautus: nytkähdys ehtii näkyä */
}
// yksi ruutu keskiyön raitilta: ovi auki, valo kadulla
const yo = (S, tr, n) => raitti(S, tr, { ovi: 1, oviValo: 1, raja: 1290, lahilumi: n.cam.z < 1.6, savy: 0.26 + 0.18 * (n.punainen || 0) + 0.5 * (n.vihrea || 0), ...n });
// K15:n yhteiset: nytkähdys, pöly, valosarja ja huurupuuskat
function r15(S, tr, n) {
  const j = syke(tr), a = aika('syke'), oh = aika('syke_ohenee'), va = smooth(aika('syke_aalto') - 0.1, aika('syke_aalto'), tr);
  return yo(S, tr, { vino: 1 - 0.3 * j, heilu: -0.17 * j, poly: smooth(aika('syke_viulut'), aika('syke_viulut') + 1.2, tr) * (1 - smooth(oh + 1.2, oh + 3.0, tr)),
    sarja: (5 * Math.sin((tr - a) * 3.4) + 2.5 * j) * (1 - smooth(oh + 3.0, oh + 5.4, tr)), katupoly: va ? tr - aika('syke_aalto') : 0,
    hoyry: 0.55 - 0.35 * sm(aika('syke_ohenee') + 8, aika('syke_yksin') - 0.6, tr), ...n });
}
const puhallukset = (tr) => ['syke_nousut', ['syke_nousut', 2.0], ['syke_nousut', 4.8]].map((q, i) => [tr - (i ? aika(q[0]) + q[1] : aika(q)), 1.9]);
const o15A = (S, t, tr, o) => {
  const a0 = aika('syke'), li = aika('syke_linja'), paino = sm(a0, a0 + 1.0, tr), suo = sm(li, li + 7.4, tr), pu = puhallukset(tr), rinta = pu.reduce((m, [d]) => Math.max(m, eh(d, 0, 0.5, 0.3)), 0);
  let a = sekoitaAsento(uhmaa(tr), selka({ kE: 1.1, kT: 1.1, paa: 18, kaula: 6, s2: 13, olat: -0.05, ly: 3.95 }), paino);
  a = sekoitaAsento(a, selka({ kE: 1.2, kT: 1.2, paa: -4, kaula: 0, s2: 2, ly: 4.05 }), suo); a.s2 -= 4 * rinta; a.olat += 0.18 * rinta; a.paa -= 4 * rinta;
  return r15(S, tr, { x: 1385, y: Y_OVI, a, cam: rKam([[o.t0, 3.6, 1345, 712], [a0 + 1.2, 3.75, 1352, 716], [o.t0 + 7, 4.4, 1378, 718]], tr), puuskat: pu });
};
// laaja 10:24,5: hän kääntyy selin oveen, kasvot raitille
const o15A2 = (S, t, tr, o) => {
  const u = sm(o.t0 + 0.4, o.t0 + 2.4, tr), edesta = u >= 0.5;
  const a = edesta ? { ...seis, paa: 4 * (1 - u), s2: 2, kaanto: lerp(1, 0.66, 2 * u - 1), ilme: ILMEET.tyhja } : selka({ kE: 1, kT: 1, paa: -4, s2: 2, kaanto: lerp(0.62, 1, 2 * u) });
  return r15(S, tr, { x: 1385 + 3 * Math.sin(PI * u), y: Y_OVI, suunta: edesta ? -1 : 1, a, cam: rKam([[o.t0, 1.75, 1390, 690], [o.t0 + 3.6, 1.95, 1390, 705]], tr) });
};
// istuva hahmo K15:ssä: rystyset ja nyrkki -> tikku taskusta -> seitsemän kääntöä -> katse olan yli oviaukkoon -> pää takaisin ja painuu
function istuja15(S, tr) {
  const ke = aika('syke_keski'), k0 = aika('syke_huokaus'), ta = k0 - 1.5, le = aika('syke_leimahdus'), vi = aika('syke_viimeinen_aani'), aa = aika('syke_aalto'), ys = aika('syke_yksin');
  const nosto = sm(ke + 1.0, ke + 2.0, tr), tasku = sm(ta - 0.8, ta, tr), ylos = sm(ta + 0.15, ta + 1.3, tr), taa = sm(le + 0.2, le + 1.6, tr) * (1 - sm(vi, ys, tr)), pai = sm(vi + 1.0, ys + 0.5, tr);
  let a = { ...ISTU, kaula: 20, paa: 26, s2: ISTU.s2 + 1.2 * Math.sin(tr * 1.4) * (1 - sm(aa, ys, tr)) };
  const rysty = [1.2, 2.85, 100, 1], povi = [0.15, 2.25, 40, 1], pito = [1.15, 2.7, 80, 1];
  const kE = 1.0 + 1.8 * eh(tr, ke + 2.7, ke + 3.2, 0.45);   // nyrkki auki ja kiinni kerran noin 10:31
  a = kasiE(a, rysty, nosto * (1 - tasku), kE);
  if (tasku > 0) { const p = sekoitaAsento({ ...a, ikE: povi, kE: 1.6 }, { ...a, ikE: pito, kE: 1.3 }, ylos); a = sekoitaAsento(a.ikE[3] ? a : { ...a, ikE: [povi[0], povi[1], povi[2], 0] }, p, tasku); }
  // seitsemän kääntöä 10:36,0–10:46,3
  const P = (le - k0) / 7, i = clamp(Math.floor((tr - k0) / P), 0, 6), u = tr < k0 ? 0 : sm(0, 0.65, tr - k0 - i * P), v = i % 2 ? 1 - u : u, kulma = lerp(40, 108, v);
  if (tr > k0 && tr < le + 0.3) { a.paa += 7 * (v - 0.5); a.ikE = [a.ikE[0] + 0.14 * (v - 0.5), a.ikE[1] + 0.12 * (v - 0.5), a.ikE[2], a.ikE[3]]; }
  a.ilme = sekoita(sekoita(ILMEET.ihmetys, ILMEET.suru, 0.75 * sm(k0, aa + 4, tr)), ILMEET.suru, pai);
  a.ilme = { ...a.ilme, katseY: lerp(0.55, -0.05, taa), suuAukko: lerp(0.14 * sm(ta + 0.3, ta + 1.0, tr), 0, pai) };
  a.kaanto = lerp(0.6, -0.55, taa); a.paa -= 34 * taa; a.kaula -= 18 * taa; a.s2 -= 14 * taa; a.s1 -= 10 * taa;
  a.paa += 12 * pai; a.kaula += 6 * pai; a.olat = 0.05 - 0.22 * pai; a.s2 += 6 * pai;
  return { a, tikku: tr < ta + 0.15 ? undefined : kulma };
}
const ist15 = (S, tr, cam, muut = {}) => { const p = istuja15(S, tr); return r15(S, tr, { x: XI, y: YI, suunta: -1, a: p.a, tikku: p.tikku, cam, savy: 0.1, puuskaSu: -1, puuskaY: 66, ...muut }); };
// 10:28,1 hän istuu
const o15B = (S, t, tr, o) => {
  const ke = aika('syke_keski'), ist = sm(ke, ke + 1.5, tr), p = istuja15(S, tr);
  const a = sekoitaAsento({ ...seis, paa: 6, kaanto: 0.66, ilme: ILMEET.tyhja }, p.a, ist); if (ist >= 1) Object.assign(a, p.a);
  return r15(S, tr, { x: lerp(1385, XI, ist), y: lerp(Y_OVI, YI, ist), suunta: -1, a, tikku: p.tikku, savy: 0.1, cam: rKam([[o.t0, 4.4, 1377, 735], [o.t0 + 3, 5.0, 1378, 746], [o.t0 + 6.4, 5.1, 1378, 746]], tr) });
};
const o15C = (S, t, tr, o) => ist15(S, tr, rKam([[o.t0, 5.1, 1378, 746], [o.t0 + 5, 5.5, 1378, 748]], tr));
const o15D = (S, t, tr, o) => ist15(S, tr, rKam([[o.t0, 5.0, 1378, 744], [o.t0 + 5.5, 5.0, 1378, 744]], tr));
// 10:46,3 laaja: ryöppy kadun päässä, hän kääntää päänsä oviaukkoon
const o15L = (S, t, tr, o) => ist15(S, tr, rKam([[o.t0, 1.4, 1470, 620], [o.t0 + 1.5, 1.45, 1470, 624]], tr), { ryoppy: tr - o.t0 });
const o15M = (S, t, tr, o) => ist15(S, tr, rKam([[o.t0, 4.6, 1385, 740], [o.t0 + 6.7, 5.0, 1387, 742]], tr));
const o15N = (S, t, tr, o) => ist15(S, tr, rKam([[o.t0, 7.4, 1384, 756], [o.t0 + 6, 7.8, 1382, 760]], tr));
const o15E = (S, t, tr, o) => ist15(S, tr, rKam([[o.t0, 5.0, 1378, 744], [o.t0 + 9, 4.5, 1376, 736]], tr), { puuskat: [[tr - aika('syke_yksin') - 1.0, 3.0]] });
const o15F = (S, t, tr, o) => ist15(S, tr, rKam([[o.t0, 1.4, 1450, 612], [o.t0 + 1.2, 1.38, 1450, 610]], tr));

// ---------------------------------------------------------------- K16 keskiyö. Raketit: aika, x, y, säde metreinä, väri
let RL = null; const raketit16 = (S) => (RL ||= (() => {
  const c = (n) => S.cue('aksentti_A_0' + n).aika, h = aika('kooda_huokaukset'), bl = aika('kooda_basso_laskee'), Fh = aika('F_huokaukset');
  return [{ t: c(53), x: 22.0, y: 12.5, r: 6.0, n: 53 }, { t: c(54), x: 17.5, y: 7.2, r: 2.6, n: 54 }, { t: c(55), x: 24.0, y: 13.6, r: 7.6, n: 55 }, { t: c(56), x: 14.5, y: 8.6, r: 1.8, n: 56 },
    { t: c(59), x: 21.0, y: 12.0, r: 4.6, n: 59 }, { t: c(60), x: 17.0, y: 10.4, r: 4.2, n: 60 }, { t: c(61), x: 23.0, y: 9.0, r: 3.8, n: 61 }, { t: c(62), x: 19.0, y: 7.6, r: 3.4, n: 62 },
    // neljä huokausta: raketti on juuri hajonnut, kipinät valuvat huokauksella
    ...[0, 1.7, 3.5, 5.2].map((d, i) => ({ t: h + d - 0.35, x: [21.5, 12, 17, 9][i], y: [12.5, 12, 11, 10.5][i], r: 3.6, n: 100 + i })),
    { t: aika('kooda_2') + 0.02, x: 10.0, y: 14.0, r: 8.5, n: 90 }, { t: aika('kooda_2') + 0.25, x: 19.0, y: 13.0, r: 7.0, n: 91 },
    { t: c(64), x: 9.0, y: 13.0, r: 4.2, n: 64 }, { t: c(65), x: 19.0, y: 15.0, r: 5.4, n: 65 }, { t: c(66), x: 13.0, y: 11.0, r: 4.6, n: 66 },
    // viisi: jokainen edellistä matalammalla ja kauempana
    ...[bl, c(67), bl + 4.1, c(68), c(69)].map((q, i) => ({ t: q, x: [8, 11, 14, 17, 20][i], y: [15.5, 14.2, 13, 11.9, 10.9][i], r: [5.2, 4.3, 3.5, 2.8, 2.2][i], n: 110 + i }))]
    .map((q) => ({ ...q, v: PUNA })).concat([{ t: aika('F_duuri'), x: 11.0, y: 14.0, r: 8.0, v: VIHR, n: 200 },
    ...[0, 1, 2, 3, 4, 5, 6].map((i) => ({ t: Fh + 1.2 * i - 0.3, x: [10.5, 14.5, 9, 13, 11.5, 15, 10][i], y: [11.4, 12.6, 13.1, 11.0, 12.3, 11.2, 12.0][i], r: 3.0, v: VIHR, n: 201 + i })),
    { t: aika('loppuisku'), x: 12.0, y: 13.0, r: 7.0, v: VALK, n: 210 }]).sort((a, b) => a.t - b.t);
})());
const RGB = new Map([[PUNA, [255, 72, 56]], [VIHR, [150, 240, 110]], [VALK, [240, 244, 255]]]);
// raketit ruudun tasoon ja valon voimakkuus (punainen vasta ensimmäisestä puhkeamisesta, vihreä vain F-duurissa, loppuiskun jälkeen ei mitään)
function taivas16(S, t) {
  const L = raketit16(S), raketit = [], a = aika('kooda'), F = aika('F_duuri'), li = aika('loppuisku'); let pv = 0, vv = 0;
  for (const r of L) { const d = t - r.t; if (d < -1.1 || d > 3.6) continue; if (t >= li && (r.v !== VALK || d > 0.45)) continue; raketit.push({ X: 250 + (r.x - 4) * 75, Y: 530 - r.y * 24, R: r.r * 24, d, vari: RGB.get(r.v), siemen: r.n }); const k = I.raketinValo(d) * Math.min(1, r.r / 5.5); if (r.v === PUNA) pv += k; else if (r.v === VIHR) vv += k; }
  return { raketit, punainen: t < a ? 0 : clamp((0.3 * smooth(a, a + 0.25, t) + 0.55 * Math.min(1, pv)) * (1 - smooth(F, F + 0.5, t)), 0, 0.85), vihrea: t < F || t >= li ? 0 : clamp(0.5 * smooth(F, F + 0.25, t) + 0.4 * Math.min(1, vv), 0, 0.8), savut: smooth(a + 3, F, t) };
}
// kulku keskiyöllä: [t, x, y]; välit tasaisia, pysähdykset toistuvina pisteinä
let PT = null;
const polku16 = (S) => (PT ||= (() => { const c56 = S.cue('aksentti_A_056').aika, kh = aika('kooda_h_pohja'), ask = aika('kooda_askeleet'), F = aika('F_duuri'), so = aika('sointu_1');
  return [[c56, XI, YI], [c56 + 1.0, 1462, Y_KATU], [c56 + 4.2, 1890, Y_KATU], [kh + 0.8, 1890, Y_KATU], [695.1 - 695.401 + S.cue('aksentti_A_063').aika, 1000, Y_KATU], [ask - 0.15, 1000, Y_KATU], [ask + 0.3, 965, Y_KATU], [ask + 0.8, 965, Y_KATU], [ask + 1.2, 930, Y_KATU], [ask + 1.6, 930, Y_KATU], [ask + 2.0, 895, Y_KATU], [ask + 3.2, 895, Y_KATU], [F - 0.1, 400, Y_KATU], [so - 1.6, 400, Y_KATU], [so + 1.0, 560, Y_KATU]]; })());
const paikka16 = (S, t) => { const P = polku16(S); let i = 0; while (i < P.length - 2 && t >= P[i + 1][0]) i++; const a = P[i], b = P[i + 1], u = clamp((t - a[0]) / (b[0] - a[0]), 0, 1); return { x: lerp(a[1], b[1], u), y: lerp(a[2], b[2], u) }; };
// hänen jälkensä: raitin päähän (oikealle) ja takaisin (vasemmalle), syntyvät hänen taakseen
function jaljet16(S, t) {
  const x = paikka16(S, t).x, kaanto = aika('kooda_h_pohja') + 0.8, takaisin = t >= kaanto, askel = SYKLI / 2, o = [], v = [];
  const xo = takaisin ? 1890 : x; if (t > S.cue('aksentti_A_056').aika + 0.8) for (let k = 0; 1448 + k * askel < xo - 8; k++) o.push({ x: 1448 + k * askel, puoli: k & 1, u: clamp((xo - 8 - 1448 - k * askel) / 14, 0, 1) });
  if (takaisin) for (let k = 0; 1868 - k * askel > x + 8; k++) v.push({ x: 1868 - k * askel, puoli: k & 1, u: clamp((1868 - k * askel - x - 8) / 14, 0, 1) });
  return [{ askeleet: o }, { askeleet: v, suunta: -1 }];
}
// yhteinen: kävely polulla (vaihe paikasta, paino nopeudesta), suunta ja kääntymiset
function kulkija(S, tr, lepo = {}) {
  const p = paikka16(S, tr), v = Math.abs(paikka16(S, tr + 0.1).x - paikka16(S, tr - 0.1).x) / 0.2, w = smooth(4, 40, v);
  const c56 = S.cue('aksentti_A_056').aika, kh = aika('kooda_h_pohja'), F = aika('F_duuri');
  const t1 = sm(c56 - 0.1, c56 + 0.4, tr), t2 = sm(kh + 0.45, kh + 1.0, tr), t3 = sm(F + 0.1, F + 1.0, tr);
  const kn = tr < kh ? kaannos(t1, -1, 1) : tr < F ? kaannos(t2, 1, -1) : kaannos(t3, -1, 1);
  let a = { ...seis, ...lepo }; a = sekoitaAsento(a, { ...kavely((p.x - 1000) / SYKLI * (kn.suunta)), paa: a.paa, kaula: a.kaula, s2: a.s2, kE: a.kE, kT: a.kT }, w);
  a.kaanto = kn.kaanto;
  return { x: p.x, y: p.y, suunta: kn.suunta, a, w };
}
const ry = (S, tr, n) => yo(S, tr, { ...taivas16(S, tr), jaljet: jaljet16(S, tr), tikkuMaassa: tr > aika('kooda_h_pohja') + 0.8, ...n });
const o16A = (S, t, tr, o) => {
  const c54 = S.cue('aksentti_A_054').aika, c55 = S.cue('aksentti_A_055').aika, paa = sm(o.t0, o.t0 + 0.45, tr), nou = sm(c54 - 0.05, c55 + 0.35, tr), eteen = eh(tr, c54, c54 + 0.3, 0.35), k = kulkija(S, tr, { paa: -14, kaula: 0, kE: 1.2, kT: 1.8 });
  const p = istuja15(S, aika('kooda') - 0.05);
  let a = { ...p.a, paa: lerp(p.a.paa, -18, paa), kaula: lerp(p.a.kaula, 0, paa) }; a = sekoitaAsento(a, k.a, nou);
  if (nou >= 1) a = k.a; a.s2 += 22 * eteen; a.s1 += 8 * eteen; a.ilme = { ...sekoita(ILMEET.suru, ILMEET.ihmetys, paa), katseY: -0.2 };
  return ry(S, tr, { x: k.x, y: k.y, suunta: k.suunta, a, tikku: 62, cam: rKam([[o.t0, 1.3, 1360, 575], [c54, 1.35, 1365, 590], [c55 + 0.6, 1.2, 1420, 540]], tr) });
};
// 16B ranta: telineestä lähtee raketti (11:19,1 ja 11:19,8), kaksi aukeaa rannassa
const rantaR = (S, t, tr, q) => q.flatMap(([n, x, y, lahto]) => { const b = S.cue('aksentti_A_0' + n).aika; return I.raketti('ranta' + n, x, y, 2.0 + 0.001 * n, 1.25, t - b, PUNA, { nousu: b - lahto(b), y0: 1.4, siemen: n, n: 48 }); });
const o16B = (S, t, tr, o) => {
  const l1 = S.cue('aksentti_A_057').aika, l2 = S.cue('aksentti_A_058').aika, R = taivas16(S, t);
  const takana = [...rantaR(S, t, tr, [[59, 19.4, 6.4, () => l1], [60, 21.8, 5.2, () => l2]]), ...[l1, l2].flatMap((l, i) => I.raketti('suihku' + i, 21.0 + 0.6 * i, 1.7, 1.9, 0.55, t - l, PUNA, { nousu: 0.02, y0: 1.6, siemen: 7 + i, n: 30 }))];
  const V = I.valaiseV(I.sekoitaV(YO, VALO.punainen, 0.45), PUNA, 0.5 * R.punainen);
  const kam = reitti([[o.t0, { x: 17.0, y: 2.2, z: -10.0, f: 0.37, sy: -0.13, kohd: 10.6, aukko: 2 }], [o.t0 + 4, { x: 17.6, y: 2.2, z: -9.6, f: 0.37, sy: -0.13, kohd: 10.2, aukko: 2 }]], t);
  return { maailma: rantaMaailma({ V, takana, lahteneet: (tr >= l1 ? 1 : 0) + (tr >= l2 ? 1 : 0) }, t), kam };
};
// 16B2 kadun päässä: hän vasemmalla profiilissa vyötäröstä ylös, oikealla rannan taivas, nuotio ja siluetit; raketit 3 ja 4
const o16B2 = (S, t, tr, o) => {
  const c61 = S.cue('aksentti_A_061').aika, c62 = S.cue('aksentti_A_062').aika, ym = sm(c61 - 0.2, c62 + 0.4, tr), si = sm(c62 - 0.1, c62 + 0.5, tr), R = taivas16(S, t);
  const valo = Math.max(I.raketinValo(t - c61), 0.55 * I.raketinValo(t - c62));
  const ilme = sekoita(ILMEET.ihmetys, ILMEET.suru, ym), a = { ...seis, paa: -6 + 16 * ym, kaula: 6 + 8 * ym, olat: -0.12 * ym, kE: 1.2, ilme: { ...ilme, luomiAukko: lerp(ilme.luomiAukko ?? 0.7, 0, si) } };
  const kk = I.kullervo('talo16', tr, { x: 12.3, y: 0.78, z: -7.35, asento: a, suunta: 1, tuuli: 0.2, iso: { k: 1.4, x: 0, y: 1.1 }, omavalo: 0.3, savy: [0.95 + 0.45 * valo, 0.66 + 0.1 * valo, 0.74 + 0.08 * valo] });
  const takana = rantaR(S, t, tr, [[61, 16.6, 4.6, (b) => b - 0.8], [62, 18.6, 3.5, (b) => b - 0.8]]);
  const V = I.valaiseV(I.sekoitaV(YO, VALO.punainen, 0.45), PUNA, 0.5 * R.punainen);
  const kam = reitti([[o.t0, { x: 13.3, y: 2.2, z: -10.0, f: 0.37, sy: -0.13, kohd: 10.0, aukko: 1 }], [o.t0 + 4, { x: 13.4, y: 2.2, z: -10.0, f: 0.37, sy: -0.13, kohd: 10.0, aukko: 1 }]], t);
  return { maailma: rantaMaailma({ V, takana: [...takana, ...kk.tasot], lahteneet: 4 }, t), kam };
};
// 11:27,0 tikku putoaa kädestä lumeen
const o16B3 = (S, t, tr, o) => {
  const kh = aika('kooda_h_pohja'), auki = smooth(kh - 0.08, kh + 0.08, tr), d = tr - kh;
  const a = kadet({ ...seis, paa: 16, kaula: 14, s2: 8, olat: -0.12, kE: lerp(1.1, 2.8, auki), ilme: { ...ILMEET.suru, katseY: 0.5 } }, [1.15, 3.9 - 0.25 * sm(kh, kh + 0.8, tr), 100], null);
  return ry(S, tr, { x: 1890, y: Y_KATU, suunta: 1, a, tikku: d < 0 ? 62 : undefined, tikkuPutoaa: d >= 0 ? d : undefined, tikkuMaassa: false, hoyry: 0.9, cam: rKam([[o.t0, 5.2, 1900, 790], [o.t0 + 1.5, 5.5, 1902, 795]], tr) });
};
const o16C = (S, t, tr, o) => {
  const H = aika('kooda_huokaukset'), h = [0, 1.7, 3.5, 5.2].reduce((s, d) => s + sm(H + d - 0.1, H + d + 0.6, tr), 0), hn = [0, 1.7, 3.5, 5.2].map((d) => [tr - H - d, 1.7]);
  const taka = eh(tr, o.t0, o.t0 + 0.3, 0.3), kasiin = sm(H + 5.2, H + 5.9, tr);
  const k = kulkija(S, tr, { paa: 6 + 4 * h, kaula: 10 + 4 * h, s2: 8 + 4 * h });
  let a = { ...k.a, s1: (k.a.s1 || 0) + 7 * Math.sin(tr * 2.1) * k.w - 14 * taka, olat: -0.03 - 0.06 * h }; a.s2 -= 8 * taka;
  if (kasiin > 0) a = kadet({ ...a, kE: 2, paa: a.paa + 10 * kasiin }, [0.75, 6.1, 130], [0.45, 6.0, 100], kasiin, kasiin);
  a.ilme = sekoita(ILMEET.suru, { ...ILMEET.suru, suuAukko: 0.35 }, 0.7);
  return ry(S, tr, { x: k.x, y: k.y, suunta: k.suunta, a, hoyry: 0.9, puuskat: hn, puuskaSu: -1, cam: { z: 1.45, x: clamp(k.x - 60, 700, 1600), y: 615 } });
};
const o16D = (S, t, tr, o) => {
  const a63 = S.cue('aksentti_A_063').aika, h2 = aika('kooda_2'), ask = aika('kooda_askeleet'), bl = aika('kooda_basso_laskee'), F = aika('F_duuri');
  const hu = sm(h2 - 0.12, h2 + 0.05, tr) * (1 - sm(ask - 0.6, ask + 0.1, tr)), ny = sm(a63, a63 + 0.8, tr) * (1 - sm(F - 3.5, F - 1.5, tr)), veto = sm(a63, h2 - 0.2, tr) * (1 - hu) * (1 - sm(ask - 0.4, ask, tr));
  const k = kulkija(S, tr, { paa: 16, kaula: 16, s2: 12, olat: -0.1 });
  let a = k.a; a.paa -= 22 * veto; a.kaula -= 12 * veto; a.s2 -= 14 * veto; a.olat += 0.3 * veto;
  if (hu > 0) a = sekoitaAsento(a, { ...UHMA, istuinLaji: 'ei', ikE: [0, 0, 0, 0], ikT: [0, 0, 0, 0] }, hu);
  if (ny > 0) a = TOIMINNOT.nyrkit(ny, { pohja: a, korkeus: 0 });
  a.ilme = sekoita(sekoita(ILMEET.suru, ILMEET.uupumus, smooth(ask, ask + 2, tr)), { ...ILMEET.raivo, huuto: 1, luomiAukko: 0.6, suuAukko: 0.95, leukaAlas: 0.75, suuLeveys: 0.35 }, hu);
  const cam = tr < h2 + 0.9 ? rKam([[o.t0, 3.4, 1008, 762], [h2, 4.4, 1003, 752], [h2 + 0.9, 4.7, 1003, 748]], tr) :   /* huuto alkaa puolikuvassa, laaja vasta 0,9 s iskun jälkeen */ tr < ask - 0.2 ? { z: 1.15, x: 960, y: 545 } : tr < bl ? { z: 3.4, x: 945, y: 775 } : rKam([[bl, 1.3, 880, 600], [F, 1.3, 760, 600]], tr);
  // varjo pitenee ja haalenee jokaisella viidellä raketilla
  const vj = [bl, S.cue('aksentti_A_067').aika, bl + 4.1, S.cue('aksentti_A_068').aika, S.cue('aksentti_A_069').aika].reduce((s, q) => s + smooth(q, q + 0.4, tr), 0);
  return ry(S, tr, { x: k.x, y: k.y, suunta: k.suunta, a, huuto: hu, hoyry: 1, heitto: [0.5 + 0.42 * vj, 0.1 + 0.025 * vj], varjoAlfa: tr < bl ? undefined : 0.75 - 0.11 * vj, cam });
};
const o16E = (S, t, tr, o) => {
  const F = aika('F_duuri'), Fh = aika('F_huokaukset'), li = aika('loppuisku'), ta = aika('suuri_tauko'), ylos = sm(F + 0.4, F + 1.6, tr), ov = sm(ta + 1.2, ta + 2.6, tr), ny = sm(li, li + 0.1, tr) * Math.exp(-Math.max(0, tr - li) / 0.4);
  const k = kulkija(S, tr, { paa: lerp(lerp(14, -16, ylos), 2, ov), kaula: lerp(lerp(16, -2, ylos), 8, ov), s2: 8, olat: -0.12 + 0.3 * ny, kE: 2.2, kT: 2.2 });
  k.a.ilme = { ...sekoita(ILMEET.uupumus, ILMEET.orpo, ylos), katseY: lerp(-0.25, 0.1, ov) };
  const cam = tr < Fh - 0.4 ? rKam([[F, 1.35, 720, 590], [Fh - 0.4, 1.42, 700, 595]], tr) : tr < li - 0.4 ? { z: 1.5 + 0.006 * (tr - Fh), x: 760, y: 560 } : rKam([[li - 0.4, 1.05, 940, 545], [ta + 1.5, 1.05, 940, 548], [ta + 4.6, 1.3, 880, 630]], tr);
  const R = taivas16(S, tr);
  return ry(S, tr, { x: k.x, y: k.y, suunta: k.suunta, a: k.a, ...R, savut: R.savut * (1 - 0.3 * smooth(ta, ta + 5, tr)), puuskat: [0, 1, 2, 3, 4, 5, 6].map((i) => [tr - Fh - 1.2 * i, 1.7]), cam });
};

// ---------------------------------------------------------------- K17 kynnys: selin ylimmällä portaalla, ovi vedetään karmiin, istumaan
// oven lehden vapaa reuna kahvan korkeudella (katu.js ovi/vinoOvi)
const oviReuna = (ovi, vino) => { const l0 = clamp(64 * (1 - 0.82 * ovi), 6, 64), l = lerp(l0, Math.max(l0, 28), vino), k = vino * 8 * PI / 180; return 1353 + (vino > 0 ? 1 : 0) + l * Math.cos(k) + 74 * Math.sin(k); };
function ovi17(S, tr) {
  const c = (n) => S.cue('aksentti_A_0' + n).aika, a73 = c(73), a75 = c(75), v1 = sm(a73 - 0.1, a73 + 1.5, tr), v2 = sm(a75 - 0.05, a75 + 0.8, tr);
  const ovi = lerp(lerp(1, 0.4, v1), 0.09, v2), vino = lerp(lerp(1, 0.55, v1), 0.3, v2);
  return { ovi, vino, reuna: oviReuna(ovi, vino) };
}
const lumi17 = (S, tr) => [[tr - S.cue('aksentti_A_073').aika - 1.75, 70], [tr - S.cue('aksentti_A_075').aika - 0.6, 26], [tr - aika('loppuhuokaus_3') - 0.3, 12]];
const r17 = (S, tr, cam, x, a) => {
  const d = ovi17(S, tr), h = 1 - 0.7 * smooth(aika('sointu_1'), aika('loppukuvio') + 6, tr);
  return yo(S, tr, { x, y: Y_OVI, a, cam, ovi: d.ovi, vino: d.vino, kiila: [d.reuna, 0.95], oviValo: lerp(0.3, 1, d.ovi), jaljet: jaljet16(S, 1e4), tikkuMaassa: true, savut: h, ovilumi: lumi17(S, tr), hoyry: 0.9 });
};
// kahva kädessä: hän seisoo niin, että oikea käsi näkyy vartalon vieressä oven reunalla
const vedossa = (S, tr) => {
  const c = (n) => S.cue('aksentti_A_0' + n).aika, a72 = c(72), a73 = c(73), a74 = c(74), a75 = c(75), d = ovi17(S, tr);
  const kurk = sm(a72, a72 + 1.4, tr), ote = eh(tr, a74 - 0.25, a74 - 0.05, 0.3), veto = eh(tr, a73, a73 + 1.3, 0.35) + eh(tr, a75, a75 + 0.6, 0.3), x = d.reuna - 24;
  const hy = lerp(5.0, 4.45, sm(a74 - 0.1, a74 + 0.5, tr)) + 0.45 * ote;
  const a = kadet(selka({ kE: 1.2, kT: 1, s1: -3 - 7 * veto, s2: lerp(12, 7, kurk) - 8 * veto, paa: 4 - 4 * veto, olat: -0.12 * veto, ly: 3.97 - 0.1 * veto }), [(d.reuna - x) / (HAHMO.korkeus / 7.5) + 0.05 - 0.35 * ote, hy, 100], null, kurk);
  return { x: lerp(1374, x, kurk), a };
};
const o17A = (S, t, tr, o) => { const q = vedossa(S, tr); return r17(S, tr, rKam([[o.t0, 4.2, 1382, 728], [o.t0 + 10.6, 4.7, 1388, 728]], tr), q.x, q.a); };
const o17B = (S, t, tr, o) => { const q = vedossa(S, tr); return r17(S, tr, rKam([[o.t0, 4.7, 1388, 728], [o.t0 + 10, 4.9, 1390, 728]], tr), q.x, q.a); };
// 12:25,8 kämmen suljetulle ovelle, 12:29,6 otsa ovea vasten
const o17C = (S, t, tr, o) => {
  const c76 = S.cue('aksentti_A_076').aika, h3 = aika('loppuhuokaus_3'), pois = sm(c76 - 0.45, c76, tr), ots = sm(h3 - 0.1, h3 + 0.9, tr), q = vedossa(S, c76 - 0.5);
  const kammen = kadet(selka({ kE: 2.8, kT: 1, s1: -2 + 6 * ots, s2: 9 + 20 * ots, kaula: 22 * ots, paa: 6 + 30 * ots, olat: -0.14 * ots, ly: 3.95 - 0.08 * ots }), [1.5, 5.35, 120], null);
  return r17(S, tr, rKam([[o.t0, 4.9, 1390, 728], [o.t0 + 8, 5.3, 1390, 726]], tr), lerp(q.x, 1382, pois), sekoitaAsento(q.a, kammen, pois));
};
// 12:34,0 istuu portaalla sivuttain selkä ovea vasten ja laulaa; laaja liuku
const o17D = (S, t, tr, o) => {
  const k = aika('loppukuvio'), n1 = aika('loppu_nappays_1'), n2 = aika('loppu_nappays_2'), v = aika('viimeinen'), laulu = smooth(k + 0.1, k + 0.6, tr) * (1 - smooth(v - 0.35, v + 0.05, tr));
  const nousu = sm(k + 1.2, k + 3.4, tr) * (1 - sm(k + 5.0, k + 7.5, tr)), l = laulaaIlme(S, tr);
  const a = { ...ISTU, kaula: 14 - 4 * nousu, paa: 12 - 10 * nousu, kaanto: 0.6, ilme: sekoita({ ...ILMEET.suru, suuAukko: 0 }, { ...l, kulmaSisa: 0.7, suuAukko: Math.max(0.14, l.suuAukko) }, laulu) };
  const d = ovi17(S, tr), h = 1 - 0.7 * smooth(aika('sointu_1'), k + 6, tr);
  return yo(S, tr, { x: XI, y: YI, suunta: -1, a, savy: 0.1, ovi: d.ovi, vino: d.vino, kiila: [d.reuna, 0.95], oviValo: lerp(0.3, 1, d.ovi), jaljet: jaljet16(S, 1e4), tikkuMaassa: true, savut: h, hoyry: 0.3 + 0.8 * laulu, hiutaleet: [tr - n1, tr - n2],
    cam: tr < n1 ? rKam([[k, 4.6, 1378, 752], [n1, 4.4, 1372, 752]], tr) : rKam([[n1, 1.6, 900, 640], [n2, 1.25, 950, 605], [v, 1.0, 960, 540]], tr) });
};

export const otokset = [
  { id: '11E', alku: 'laajennus_laskee', f: o11E }, { id: '12A', alku: 'silta_huilu', f: o12A },
  { id: '12B', alku: 'laulu', f: o12B }, { id: '12C', alku: 'laulu_laskee', f: o12C }, { id: '12D', alku: 'laulu_fis', f: o12D }, { id: '12F', alku: 'laulu_a', f: o12F }, { id: '12G', alku: 'laulu_kaantyy', f: o12G }, { id: '12H', alku: 'laulu_c', f: o12H }, { id: '12I', alku: 'pitka_paisutus', f: o12I },
  { id: '13A', alku: 'laulu_e_molli', f: o13A }, { id: '13B', alku: 'kaari_2', f: o13B }, { id: '13C', alku: 'kaari_3', f: o13C },
  { id: '13D', alku: 'kaari_huippu', f: o13Dk }, { id: '13D2', alku: ['kaari_huippu', 1.1], f: o13Do }, { id: '13D3', alku: ['kaari_tummuu', 0.4], f: o13Dk2 }, { id: '13D4', alku: ['kaari_tummuu', 2.1], f: o13Do2 },
  { id: '13E', alku: ['kaari_4', -0.25], f: o13E }, { id: '13F', alku: ['kutsu_yksin', 1.6], f: o13F },
  { id: '14A', alku: 'lapimurto', f: o14A }, { id: '14A2', alku: 'lapimurto_ylhaalla', f: o14Ak }, { id: '14A3', alku: ['lapimurto_ylhaalla', 2.0], f: o14A2 }, { id: '14B', alku: ['lapimurto', 5.0], f: o14B }, { id: '14C', alku: 'juoksu_huipulle', f: o14C },
  { id: '14D', alku: 'lautanen_4', f: o14D }, { id: '14E', alku: ['pauhu', 4.0], f: o14E }, { id: '14F', alku: ['pauhu', 6.0], f: o14F }, { id: '14G', alku: ['katko', 1.6], f: o14G },
  { id: '15A', alku: 'syke', f: o15A }, { id: '15A2', alku: ['syke_linja', 3.9], f: o15A2 }, { id: '15B', alku: 'syke_keski', f: o15B }, { id: '15C', alku: 'syke_huokaus', f: o15C }, { id: '15D', alku: 'syke_aalto', f: o15D },
  { id: '15L', alku: 'syke_leimahdus', f: o15L }, { id: '15M', alku: 'syke_ohenee', f: o15M }, { id: '15N', alku: 'syke_viimeinen_aani', f: o15N }, { id: '15E', alku: 'syke_yksin', f: o15E }, { id: '15F', alku: ['kooda', -1.2], f: o15F },
  { id: '16A', alku: 'kooda', f: o16A }, { id: '16B', alku: 'kooda_patarumpu', f: o16B }, { id: '16B2', alku: ['kooda_lasku', 2.9], f: o16B2 }, { id: '16B3', alku: ['kooda_h_pohja', -0.7], f: o16B3 }, { id: '16C', alku: ['kooda_h_pohja', 0.8], f: o16C }, { id: '16D', alku: ['kooda_2', -1.3], f: o16D }, { id: '16E', alku: 'F_duuri', f: o16E },
  { id: '17A', alku: 'sointu_1', f: o17A }, { id: '17B', alku: 'sointu_2', f: o17B }, { id: '17C', alku: ['sointu_3', -0.6], f: o17C }, { id: '17D', alku: 'loppukuvio', f: o17D },
];
