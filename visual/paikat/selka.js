// paikat/selka.js – JÄRVENSELKÄ: kuutamoinen jäinen selkä (K11 A–C ja E) ja talo suoraan edestä (K12 A, sama rajaus kuin puhelimen kutsukuvassa).
// Juoksu kulkee aina vasemmalta oikealle. Paikka tulee nopeudesta (matka); juoksusykli samasta matkasta, jottei jalka luista (tukivaihe 0,504 m / 0,375 sykliä, lento päälle).
// Valonlähde: kuu vasemmalta ylhäältä (reunavalo ja heittovarjot oikealle). Perillä lisäksi kaksi ulkotulta ja ikkunat.
// Otokset: 11A lähtö sulalta · 11A2 lähikuva · 11A3 väreet jäässä · 11B talo erottuu, käsi silmille · 11C täysi juoksu, kultainen vana ·
//          (11D = ilmakuva.js) · 11E hidastaa portin luona (talo sivulta = talo.js) · 12A portti ja talo suoraan edestä.
import * as I from '../ilta.js';
import { juoksu } from '../teot.js';
import * as TALO from './talo.js';   // E:n piha sivulta on sama kuin 12B:ssä
const { kuva, elava, lin, ker, M, VALO, KULTA, LAMPPU, taivas, maaTaso, varjot, kullervo, huuru, maailma, piste, kuusiTaso, raketti, ulkotuli, valolaikka, jaljetPolku, pollahdys, otava, matka, kavely, sekoitaV, valaiseV,
  ASENNOT, TOIMINNOT, ILMEET, sekoita, sekoitaAsento, rnd, hash1, clamp, lerp, smooth, smoother, aika, KAVELY_M } = I;
const { lg, rg, al, sek, polku, kaari, lumipallo } = M, PI = Math.PI;
const V = VALO.kuu, MAA = { y0: 0, kaar: 0, kumpu: 0, zk: 0 };
const W0 = { kuu: { x: -58, y: 44, r: 3.2 }, otava: { x: 34, y: 46, w: 30 } }, YO = { ...VALO.yo, ymp: ker(VALO.yo.ymp, 1.30), yla: ker(VALO.yo.yla, 1.55) };   // sama kuin talo.js:n piha

// ================================================================ APUT
// ruudun piste (x ±1,78, y ±1) etäisyydellä d kamerasta -> maailman x, y
const ruutu = (kam, d, px, py) => [kam.x + (px - (kam.sx || 0)) * kam.f * d, kam.y + (py - (kam.sy || 0)) * kam.f * d];
// reunavalo: hahmon oma ääriviiva kuun puolelta
function reunavalo(c, lahde, w, h, dx, dy, vari, alfa) {
  const o = new OffscreenCanvas(w, h), m = o.getContext('2d'); m.drawImage(lahde, 0, 0); m.globalCompositeOperation = 'source-in'; m.fillStyle = vari; m.fillRect(0, 0, w, h); m.globalCompositeOperation = 'destination-out'; m.filter = 'blur(3px)'; m.drawImage(lahde, -dx, -dy); m.drawImage(lahde, -dx * 0.5, -dy * 0.5);
  c.save(); c.globalCompositeOperation = 'source-atop'; c.globalAlpha = alfa; c.drawImage(o, 0, 0); c.restore();
}
const paalle = (o) => (c, HK) => { const t = new OffscreenCanvas(HK.w, HK.h); t.getContext('2d').drawImage(c.canvas, 0, 0); reunavalo(c, t, HK.w, HK.h, -7, -6, '#BFD6FF', 0.6); if (o.kulta > 0.02) { reunavalo(c, t, HK.w, HK.h, o.kultaDx ?? 14, -6, '#FFB040', o.kulta); } };
const hahmo = (nimi, tr, o) => { const kulta = Math.round((o.kulta ?? 0) * 20) / 20; return kullervo(nimi, tr, { y: -0.015, z: 0, suunta: 1, omavalo: 0.22, til: 0.45, ...o, paalle: paalle({ kulta, kultaDx: o.kultaDx }), avain: kulta }); };

// juoksusyklin vaihe kuljetusta matkasta: puolisykli = 1,0 m, josta tukivaihe 0,504 m (jalka paikallaan maassa) ja loput lentoa
const ASKEL = 1.0, TUKI = 0.504;
const vaihe = (x) => { const n = Math.floor(x / ASKEL), r = x - n * ASKEL; return n * 0.5 + (r < TUKI ? r / TUKI * 0.375 : 0.375 + (r - TUKI) / (ASKEL - TUKI) * 0.125); };
// juoksun ja kävelyn asento samasta matkasta; k = 1 juoksu, 0 kävely, sv = paikallaan 0..1
const SEIS = { ...ASENNOT.tuulessa, tuuliEdesta: 0, kE: 0.35, kT: 0.35, jE: [0.30, 0.28, 0], jT: [-0.34, 0.28, 0], ly: 4.03, s1: 0, s2: 3, kaula: 6, paa: 0 };
function liike(x, v, ilo = 0) {
  const k = smooth(1.6, 2.5, v), sv = 1 - smooth(0.05, 0.55, v);
  let a = { ...kavely(x / KAVELY_M), paa: -2 };
  if (k > 0) a = sekoitaAsento(a, juoksu(vaihe(x), { ilo }), k);
  if (sv > 0) a = sekoitaAsento(a, SEIS, sv);
  return a;
}

// ================================================================ MATKA A–C: nopeus musiikin kohdista
let MA = null;
const matkaA = (S) => (MA ||= (() => {
  const a = aika('T_kertaus'), a43 = S.cue('aksentti_A_043').aika, b = aika('T_vetaytyy'), c = aika('T_paisutus');
  return matka([[a - 1, 3.0], [a, 3.1], [aika('T_kaari'), 3.5], [a43 - 0.3, 3.6], [a43 + 0.9, 4.5], [aika('T_basso_askeltaa'), 4.6], [b, 4.5], [b + 1.6, 1.25], [c - 0.45, 1.05], [c + 0.25, 1.8], [c + 0.95, 4.8], [aika('lautanen_3') + 1, 5.2]], 0);
})());
const hetkiX = (m, x, t0, t1) => { for (let i = 0; i < 28; i++) { const t = (t0 + t1) / 2; if (m.x(t) < x) t0 = t; else t1 = t; } return (t0 + t1) / 2; };
// askeleet, jotka ovat osuneet maahan aikavälillä: [{t, x, z, n}]
function askeleet(S, t, taakse, alku) {
  const m = matkaA(S), out = [], x1 = m.x(t);
  for (let n = Math.floor(x1 / ASKEL); n >= 0 && n * ASKEL > x1 - taakse; n--) { const te = hetkiX(m, n * ASKEL, aika('T_kertaus') - 1, aika('lautanen_3') + 1); if (te >= alku) out.push({ t: te, x: n * ASKEL + 0.20, z: n % 2 ? 0.09 : -0.09, n }); }
  return out;
}

// ================================================================ JÄÄ
// lumen ja kirkkaan jään laatta, saumaton x-suunnassa (laatta 16 m x 32 m, z -8..24)
const LW = 24, LZ0 = -8, LZ1 = 24;
function jaaLaatta(siemen) {   // yksi laatta toistuu: kaikki kuviot kiertävät reunan yli
  return (c, w, h) => {
    const R = rnd(siemen), sx = w / LW, sz = h / (LZ1 - LZ0);
    c.fillStyle = '#C3D3EF'; c.fillRect(0, 0, w, h);
    const laikku = (x, y, rx, rz, v, a) => { for (const dx of [-w, 0, w]) { c.save(); c.translate(x + dx, y); c.scale(rx * sx, rz * sz); c.fillStyle = rg(c, 0, 0, 0, 1, [[0, al(v, a)], [0.62, al(v, a * 0.75)], [1, al(v, 0)]]); c.beginPath(); c.arc(0, 0, 1, 0, 2 * PI); c.fill(); c.restore(); } };
    for (let i = 0; i < 105; i++) laikku(R() * w, R() * h, 1.6 + 3.4 * R(), 0.35 + 0.9 * R(), R() < 0.55 ? '#4C6BAA' : '#6E8CC4', 0.62);   // kirkas musta jää
    for (let i = 0; i < 390; i++) laikku(R() * w, R() * h, 0.4 + 1.8 * R() * R(), 0.07 + 0.22 * R(), R() < 0.7 ? '#F6F9FF' : '#97AEDA', 0.70);   // tuulen piirtämät lumijuovat
    c.lineCap = 'round';
    for (let i = 0; i < 14; i++) { let x = R() * w, y = R() * h, k = (R() - 0.5) * 0.9; const ps = [[x, y]]; for (let j = 0; j < 16; j++) { k += (R() - 0.5) * 0.7; x += Math.cos(k) * 0.34 * sx; y += Math.sin(k) * 0.20 * sz; ps.push([x, y]); } for (const dx of [-w, 0, w]) { c.strokeStyle = al('#EEF5FF', 0.55); c.lineWidth = 2.2; polku(c, ps.map(([a, b]) => [a + dx, b]), false); c.stroke(); } }   // railot
    for (let i = 0; i < 2700; i++) { const x = R() * w, y = R() * h, l = (0.03 + 0.20 * R()) * sx; c.strokeStyle = al(R() < 0.6 ? '#FFFFFF' : '#5F7CB4', 0.35 + 0.35 * R()); c.lineWidth = 1 + 2.2 * R(); for (const dx of [-w, 0]) { c.beginPath(); c.moveTo(x + dx, y); c.lineTo(x + dx + l, y + (R() - 0.5) * 3); c.stroke(); } }
  };
}
function jaaKaukaa(c, w, h) {   // kauas jatkuva selkä: vaakajuovia
  c.fillStyle = lg(c, 0, 0, 0, h, [[0, '#8FA6D4'], [0.5, '#AFC1E6'], [1, '#C3D3EF']]); c.fillRect(0, 0, w, h); const R = rnd(29);
  for (let i = 0; i < 900; i++) { const x = R() * w, y = h * R(), a = w * (0.004 + 0.05 * R() * R()), b = 1.5 + 5 * R(); c.fillStyle = al(R() < 0.5 ? '#E9F0FF' : '#4F6DA8', 0.42); c.beginPath(); c.ellipse(x, y, a, b, 0, 0, 2 * PI); c.fill(); }
}
function jaatasot(kam) {
  const out = [{ l: 'maa', z: 104, rect: [-500, -30, 800, 420], kuva: kuva('selka_jaaK', 4096, 2048, jaaKaukaa), verkko: [40, 60], sumuK: 0.9 }];
  const i0 = Math.floor((kam.x - 30) / LW);
  for (let i = i0; i <= i0 + 3; i++) { out.push({ l: 'maa', z: 103.9, rect: [i * LW, LZ0, (i + 1) * LW, LZ1], kuva: kuva('selka_laatta', 4096, 4096, jaaLaatta(41)), verkko: [24, 40], timantti: 0.55, sumuK: 1 }); }
  return out;
}
// kuun silta jäässä: kiiltäviä vaakaviiruja kuun alla; kulkee kameran mukana (kuu juoksee mukana)
function kuunJaa(kam, t, px, k = 1) {
  const R = rnd(77), out = [], hy = kam.sy || 0;
  for (let i = 0; i < 170; i++) {
    const u = R(), py = hy - 0.012 - 0.92 * Math.pow(u, 1.5), d = kam.y / (kam.f * (hy - py)), levp = 0.015 + 0.16 * Math.pow(u, 0.8), x = px + (R() + R() - 1) * levp, rx = 0.010 + 0.055 * R() * (0.3 + u), [wx] = ruutu(kam, d, x, 0), z = kam.z + d;
    const vil = 0.55 + 0.45 * Math.sin(wx * (2.3 + 2 * R()) + i * 1.7 + t * 0.6), a = k * (0.55 + 0.85 * R()) * vil * (1 - 0.40 * u);
    out.push({ l: 'kehra', x: wx, y: 0.004, z, jz: 75, r: rx * kam.f * d, ry: (0.0028 + 0.0036 * u) * kam.f * d, v: [0.62 * a, 0.76 * a, 1.05 * a, a * 0.75], pot: 1.0 });
  }
  return out;
}

// ================================================================ TAIVAS JA RANNAT
function kuuKiekko(c, w, h) { c.fillStyle = rg(c, w * 0.5, h * 0.5, 0, w * 0.30, [[0, '#FFFDF4'], [0.8, '#F1F2EE'], [1, '#D2DAE8']]); c.beginPath(); c.arc(w / 2, h / 2, w * 0.30, 0, 2 * PI); c.fill(); c.save(); c.clip(); c.filter = 'blur(6px)'; for (const [x, y, r] of [[0.41, 0.40, 0.080], [0.51, 0.36, 0.05], [0.57, 0.48, 0.068], [0.42, 0.56, 0.055], [0.53, 0.62, 0.038]]) { c.fillStyle = 'rgba(160,176,202,0.55)'; c.beginPath(); c.ellipse(w * x, h * y, w * r, w * r * 0.8, 0.4, 0, 2 * PI); c.fill(); } c.restore(); }
const kuuOma = (x, y, z, r) => I.kuuTaso(x, y, z, r).map((q) => q.l !== 'kuva' ? q : { ...q, kuva: kuva('selka_kuu', 512, 512, kuuKiekko), y: y - r * 1.667, w: r * 3.333, h: r * 3.333 });
const KUU_P = [-1.12, 0.70], OTAVA_P = [0.34, 0.74], KUU_R = 0.064;
function ylataivas(val, kam) {
  const d = 130 - kam.z, [kx, ky] = ruutu(kam, d, ...KUU_P), [ox, oy] = ruutu(kam, d, ...OTAVA_P), ss = kam.f * d;
  return [taivas(val, 130, -2, 100, { tahdet: 1.15, w: 420, x: kam.x }), otava(ox, oy, 129.6, 0.42 * ss, 0.9), kuuOma(kx, ky, 129.4, KUU_R * ss)];
}
const vaara = (nimi, x, z, w, h, o) => ({ ...I.vaaraTaso('selka_' + nimi, x, -0.5, z, w, h, o), jz: o.jz });
const rannat = () => [
  vaara('a', 40, 330, 1400, 26, { jz: 103, kerros: 1, siemen: 4, puut: 0.10, jyrkka: 0.26, taajuus: 2.6, savy: [0.55, 0.62, 0.85], px: 4096 }),
  vaara('b', -40, 240, 900, 11, { jz: 102, kerros: 3, siemen: 9, puut: 0.34, jyrkka: 0.20, taajuus: 3.4, savy: [0.55, 0.62, 0.85], px: 4096 }) ];
// pienet luodot ja niemet keskitasossa: lumikumpu ja muutama kuusi (parallaksi)
const LUODOT = [[-24, 62, 3], [22, 48, 1], [61, 76, 4], [83, 40, 2], [118, 58, 3], [152, 70, 1], [176, 46, 4]];
const luodot = (kam) => LUODOT.filter(([x, z]) => Math.abs(x - kam.x) < (z - kam.z) * 0.8 + 12).map(([x, z, n]) => [
  { l: 'kuva', kuva: kuva('selka_luoto' + n, 1400, 220, (c, w, h) => { const R = rnd(n * 7); kaari(c, [[0, h * 1.05], [w * 0.12, h * 0.72], [w * 0.30, h * (0.30 + 0.2 * R())], [w * 0.55, h * (0.18 + 0.2 * R())], [w * 0.74, h * 0.46], [w * 0.90, h * 0.74], [w, h * 1.05]]); c.fillStyle = lg(c, 0, h * 0.2, 0, h, [[0, '#E4EDFC'], [0.55, '#AFC2E8'], [1, '#8EA5D4']]); c.fill(); }), x, y: -0.05, z, w: 9 + n, h: 1.1 + 0.15 * n },
  [[-2.4, 2.6], [-1.2, 4.3], [0.1, 3.4], [1.3, 5.0], [2.5, 3.0]].slice(n % 2, 3 + n % 3).map(([dx, hh], j) => kuusiTaso(n * 3 + j, x + dx, 0.75 + 0.05 * n, z - 0.1 - j * 0.02, hh * (0.85 + 0.08 * n), { savy: [0.62, 0.70, 0.92] })) ]);
// kylän valorivi vastarannalla: s = koko (ruudulla), px = keskikohta; heijastus kiiltävään jäähän
const KYLA = [[-0.20, 0.010, 1], [-0.155, 0.004, 0.75], [-0.11, 0.016, 0.9], [-0.052, 0.007, 0.7], [-0.004, 0.026, 1], [0.048, 0.008, 0.85], [0.105, 0.013, 0.65], [0.150, 0.005, 0.95], [0.205, 0.010, 0.7]];
function kyla(kam, t, px, s, k = 1) {
  const d = 225 - kam.z, hy = kam.sy || 0, out = [], R = rnd(91), U = kam.f * d;
  const at = (a, b) => ruutu(kam, d, px + a, hy + b);
  const [gx, gy] = at(0, 0.014 * s);
  out.push({ l: 'kehra', x: gx, y: gy, z: 225.5, r: 0.36 * s * U, ry: 0.085 * s * U, v: [0.40 * k, 0.21 * k, 0.09 * k, 0.40 * k], pot: 1.9 });
  KYLA.forEach(([a, b, q], i) => {
    const [x, y] = at(a * s, b * s + 0.010), r = (0.0062 + 0.0022 * s) * U * (0.8 + 0.3 * q), m = q * k * (0.92 + 0.08 * Math.sin(t * 2.3 + i * 2.6));
    out.push({ l: 'kehra', x, y, z: 225, r: r * 1.9, v: [1.3 * m, 0.70 * m, 0.24 * m, 0.8 * m], pot: 1.7 }, { l: 'kehra', x, y, z: 224.9, r, v: [3.0 * m, 2.2 * m, 1.0 * m, m], pot: 0.6 });
    for (let j = 0; j < 9; j++) { const u = (j + R()) / 9, [wx, wy] = at(a * s + (R() - 0.5) * 0.006, -0.012 - u * 0.11 * (0.6 + 0.4 * s)), al0 = m * (1 - u) * (0.4 + 0.6 * R()); out.push({ l: 'kehra', x: wx, y: wy, z: 224.8, r: (0.004 + 0.006 * R()) * U, ry: 0.0022 * U, v: [1.3 * al0, 0.70 * al0, 0.22 * al0, 0.8 * al0], pot: 0.8 }); }
  });
  return out.map((q) => ({ ...q, jz: 101 }));
}

// ================================================================ TALO SUORAAN EDESTÄ (speksit: TALO, mitat kaikille) – sama talo puhelimessa, sivukuvissa ja portilla
// julkisivun kuva: 6,8 m leveä (seinä 6,0 m keskellä, räystäät 0,4 m) ja 6,0 m korkea; maanpinta kuvan alareunassa; portaat erikseen (portaat)
const TM = 6.8, TK = 6.0, TW = 2176, TH = 1920, SEINA = 3.25, IKM = [-2.2, -1.2, 1.2, 2.2];
export function julkisivu(c, w = TW, h = TH, o = {}) {
  const X = (m) => (m + TM / 2) / TM * w, Y = (m) => h - m / TK * h, px = w / TW, R = rnd(19);
  const r = (x0, y0, dx, dy, st) => { c.fillStyle = st; c.fillRect(X(x0), Y(y0 + dy), X(x0 + dx) - X(x0), Y(y0) - Y(y0 + dy)); };   // vasen alakulma, metreinä
  // piippu harjan oikealla puolella
  r(1.35, 4.7, 0.50, 1.02, lg(c, X(1.35), 0, X(1.85), 0, [[0, '#B87662'], [1, '#7C463E']])); for (let i = 0; i < 7; i++) r(1.35, 4.86 + 0.12 * i, 0.50, 0.018, 'rgba(240,210,195,0.45)'); r(1.29, 5.66, 0.62, 0.11, '#7E4A3E');
  c.fillStyle = '#F4F8FF'; kaari(c, [[X(1.28), Y(5.76)], [X(1.34), Y(5.90)], [X(1.58), Y(5.95)], [X(1.82), Y(5.90)], [X(1.92), Y(5.76)]]); c.fill();
  // seinä: keltainen vaakalauta, nurkkalaudat
  r(-3.0, 0.55, 6.0, 2.70, lg(c, 0, Y(SEINA), 0, Y(0.55), [[0, '#C6912F'], [0.14, '#E9B64A'], [1, '#E2AC42']]));
  for (let v = 0.70; v < 3.2; v += 0.15) { r(-3.0, v, 6.0, 0.022, 'rgba(120,80,20,0.42)'); r(-3.0, v - 0.016, 6.0, 0.015, 'rgba(255,233,170,0.30)'); }
  for (let i = 0; i < 300; i++) r(-2.95 + 5.8 * R(), 0.6 + 2.6 * R(), 0.05 + 0.13 * R(), 0.008, al('#8A5E1C', 0.22));
  r(-3.0, 3.05, 6.0, 0.20, lg(c, 0, Y(3.25), 0, Y(3.05), [[0, 'rgba(60,30,10,0.55)'], [1, 'rgba(60,30,10,0)']]));
  for (const x of [-3.02, 2.90]) { r(x, 0.55, 0.12, 2.70, '#FBF3E2'); r(x + (x < 0 ? 0.09 : 0), 0.55, 0.03, 2.70, '#C9BFC8'); }
  // kivijalka
  r(-3.0, 0, 6.0, 0.55, '#6E6A77'); for (let k = 0; k < 2; k++) for (let i = -0.5 * k; i < 10; i++) { const a = Math.max(-3.0, -3.0 + 0.62 * i), b = Math.min(3.0, -3.0 + 0.62 * i + 0.59); c.fillStyle = sek('#8E8A98', '#B0ACB9', R()); c.beginPath(); c.roundRect(X(a), Y(0.53 - 0.27 * k), X(b) - X(a), 0.245 / TK * h, 10 * px); c.fill(); }
  // ikkunat 0,55 x 0,95
  const x0i = 1.55, y1 = 2.50;
  for (const m of IKM) {
    const a = m - 0.275, y0 = y1 - 0.95;
    r(a - 0.09, y0 - 0.08, 0.73, 1.11, '#FFF6E4'); r(a - 0.13, y1 + 0.09, 0.81, 0.07, '#FBF3E2'); r(a - 0.13, y1 + 0.05, 0.81, 0.04, 'rgba(90,55,20,0.35)');
    r(a, y0, 0.55, 0.95, lg(c, 0, Y(y1), 0, Y(y0), [[0, '#FFE6A8'], [1, '#F2B05A']]));
    for (const q of [1, -1]) { const u = q > 0 ? a : a + 0.55; c.fillStyle = al('#F3E6C8', 0.38); c.beginPath(); c.moveTo(X(u), Y(y1)); c.lineTo(X(u + q * 0.23), Y(y1)); c.quadraticCurveTo(X(u + q * 0.19), Y(y0 + 0.52), X(u + q * 0.06), Y(y0 + 0.45)); c.quadraticCurveTo(X(u + q * 0.12), Y(y0 + 0.25), X(u + q * 0.11), Y(y0)); c.lineTo(X(u), Y(y0)); c.fill(); }
    r(a, y1 - 0.07, 0.55, 0.07, '#EAD9B4'); r(m - 0.022, y0, 0.044, 0.95, '#FFF6E4'); r(a, y0 + 0.52, 0.55, 0.05, '#FFF6E4'); r(a - 0.13, y0 - 0.14, 0.81, 0.07, '#FBF3E2');
    c.fillStyle = '#F4F8FF'; c.beginPath(); c.moveTo(X(a - 0.14), Y(y0 - 0.08)); c.bezierCurveTo(X(a), Y(y0 + 0.03), X(a + 0.22), Y(y0 - 0.06), X(a + 0.34), Y(y0 - 0.02)); c.bezierCurveTo(X(a + 0.50), Y(y0 + 0.02), X(a + 0.66), Y(y0 - 0.02), X(a + 0.69), Y(y0 - 0.08)); c.fill();
  }
  // ovi 0,9 x 2,05 kivijalan päällä
  r(-0.58, 0.55, 1.16, 2.18, '#FFF6E4'); r(-0.63, 2.73, 1.26, 0.08, '#FBF3E2');
  if (o.ovi === false) c.clearRect(X(-0.45), Y(2.60), X(0.45) - X(-0.45), Y(0.55) - Y(2.60));
  else {
    r(-0.45, 0.55, 0.90, 2.05, lg(c, X(-0.45), 0, X(0.45), 0, [[0, '#3A7079'], [1, '#234E58']]));
    r(-0.30, 1.72, 0.60, 0.70, '#E9E0D0'); r(-0.26, 1.76, 0.52, 0.62, rg(c, X(0), Y(2.0), 0, 0.5 / TM * w, [[0, '#FFF6CE'], [1, '#F0B45E']])); r(-0.018, 1.76, 0.036, 0.62, '#E9E0D0'); r(-0.26, 2.05, 0.52, 0.036, '#E9E0D0');
    for (const x of [-0.33, 0.05]) { r(x, 0.72, 0.28, 0.80, '#1E4651'); r(x + 0.035, 0.76, 0.21, 0.72, '#2F6670'); }
    r(0.24, 1.53, 0.14, 0.05, '#E7C268'); c.fillStyle = '#E7C268'; c.beginPath(); c.arc(X(0.35), Y(1.555), 9 * px, 0, 2 * PI); c.fill();
  }
  // katto: harja julkisivun suuntainen, edestä näkyy lappeen suorakaide; punaiset pellit reunoissa, päällä paksu lumi
  c.fillStyle = '#7E4A3E'; polku(c, [[X(-3.40), Y(3.20)], [X(-3.26), Y(4.94)], [X(3.26), Y(4.94)], [X(3.40), Y(3.20)]]); c.fill(); r(-3.40, 3.16, 6.80, 0.16, lg(c, 0, Y(3.32), 0, Y(3.16), [[0, '#8A5A4C'], [1, '#5A3630']]));
  const lumi = [[-3.26, 3.34], [-3.17, 4.90], [-3.02, 5.05]]; for (let i = 1; i < 20; i++) lumi.push([-3.02 + 6.04 * i / 20, 5.08 + 0.025 * Math.sin(i * 1.9) + 0.015 * Math.sin(i * 4.3)]); lumi.push([3.02, 5.05], [3.17, 4.90], [3.26, 3.34]); for (let i = 15; i >= 1; i--) lumi.push([-3.26 + 6.52 * i / 16, 3.34 - (i % 2 ? 0.07 : 0)]);
  kaari(c, lumi.map(([a, b]) => [X(a), Y(b)])); c.fillStyle = lg(c, 0, Y(5.1), 0, Y(3.3), [[0, '#FFFFFF'], [0.55, '#E4ECFB'], [1, '#BCCDEE']]); c.fill();
  c.save(); c.clip(); c.lineCap = 'round'; for (let i = 0; i < 80; i++) { const x = -3.2 + 6.1 * R(), y = 3.5 + 1.5 * R(); c.strokeStyle = al(i % 2 ? '#FFFFFF' : '#9DB2DF', 0.42); c.lineWidth = (5 + 8 * R()) * px; c.beginPath(); c.moveTo(X(x), Y(y)); c.quadraticCurveTo(X(x + 0.22), Y(y + 0.05), X(x + 0.50), Y(y - 0.02)); c.stroke(); } c.restore();
  // jääpuikot räystäässä
  c.fillStyle = al('#D6E6FF', 0.9); for (let i = 0; i < 52; i++) { const x = -3.3 + 6.6 * (i + 0.7 * R()) / 52, L = 0.06 + 0.22 * R() * R(); polku(c, [[X(x - 0.025), Y(3.17)], [X(x + 0.025), Y(3.17)], [X(x), Y(3.17 - L)]]); c.fill(); }
  // valosarjan johto
  c.strokeStyle = '#4A3A30'; c.lineWidth = 4 * px; c.beginPath(); for (let i = 0; i <= 6; i++) { const a = -3.12 + 1.04 * i; i ? c.quadraticCurveTo(X(a - 0.52), Y(2.68), X(a), Y(3.08)) : c.moveTo(X(a), Y(3.08)); } c.stroke();
}
// ikkunoiden ja oven lasi omavaloisena kerroksena
function hehkuKuva(c, w, h) {
  const o = new OffscreenCanvas(w, h); julkisivu(o.getContext('2d'), w, h); const X = (m) => (m + TM / 2) / TM * w, Y = (m) => h - m / TK * h;
  c.save(); c.beginPath(); for (const m of IKM) c.rect(X(m - 0.275), Y(2.50), X(0.55) - X(0), Y(1.55) - Y(2.50)); c.rect(X(-0.26), Y(2.38), X(0.52) - X(0), Y(1.76) - Y(2.38)); c.clip(); c.drawImage(o, 0, 0); c.restore();
}
/** Avoportaat oven edessä, suoraan edestä: kuva 2,3 m x 0,62 m, maa alareunassa; taso 1,9 m, kolme askelmaa. */
export function portaat(c, w, h) {
  const X = (m) => (m + 1.15) / 2.3 * w, Y = (m) => h - m / 0.62 * h;
  for (let i = 0; i < 3; i++) { const y = 0.55 - 0.183 * i, e = 0.95 + 0.06 * i; c.fillStyle = lg(c, 0, Y(y), 0, Y(y - 0.183), [[0, '#A8876A'], [1, '#6B503C']]); c.fillRect(X(-e), Y(y), X(e) - X(-e), Y(y - 0.183) - Y(y)); c.fillStyle = '#3D2E24'; c.fillRect(X(-e), Y(y - 0.150), X(e) - X(-e), Y(y - 0.183) - Y(y - 0.150)); c.fillStyle = '#F1F5FF'; c.fillRect(X(-e), Y(y + 0.028), X(e) - X(-e), Y(y - 0.022) - Y(y + 0.028)); c.fillStyle = '#C2CFEA'; c.fillRect(X(-0.48), Y(y + 0.028), X(0.48) - X(-0.48), Y(y - 0.022) - Y(y + 0.028)); }
}
// talo ruudulle: um = ruudun yksikköä metriä kohti, pxC = keskikohta, pyB = maanpinta seinän juuressa. Sijoitus maailmaan niin, että juuri on maassa.
function talokuva(kam, t, o) {
  const um = o.um, pxC = o.pxC ?? 0, pyB = o.pyB, sy = kam.sy || 0;
  const d = kam.y / (kam.f * (sy - pyB)), U = kam.f * d, Z = kam.z + d, P = (x, y) => ruutu(kam, d, pxC + x * um, pyB + y * um);
  const [x0, y0] = P(0, 0), W = TM * um * U, H = TK * um * U;
  const out = [{ l: 'kuva', kuva: kuva('selka_julkisivu', TW, TH, julkisivu), x: x0, y: y0, z: Z, w: W, h: H, sumuK: o.sumuK ?? 0.2, omavalo: o.omavalo ?? 0.22 },
    { l: 'kuva', kuva: kuva('selka_hehku', TW, TH, hehkuKuva), x: x0, y: y0, z: Z - 0.01, w: W, h: H, omavalo: 1, savy: [1.55, 1.40, 1.20], sumuK: 0 },
    { l: 'kuva', kuva: kuva('selka_portaat', 920, 248, portaat), x: x0, y: P(0, -0.03)[1], z: Z - 0.015, w: 2.3 * um * U, h: 0.62 * um * U, omavalo: 0.25 }];
  for (const m of [...IKM, 0]) { const [x, y] = P(m, 2.0); out.push({ l: 'kehra', x, y, z: Z - 0.02, r: 0.85 * um * U, v: [...ker(LAMPPU, 0.14), 0.14], pot: 2.6 }); }
  for (let i = 0; i < 24; i++) { const u = (i + 0.5) / 4, q = u - Math.floor(u), [x, y] = P(-3.12 + 1.04 * u, 3.08 - 0.80 * q * (1 - q) - 0.05), m = 0.85 + 0.15 * Math.sin(t * 3.1 + i * 2.2); out.push({ l: 'kehra', x, y, z: Z - 0.03, r: 0.17 * um * U, v: [1.0 * m, 0.68 * m, 0.26 * m, 0.55 * m], pot: 2.2 }, { l: 'kehra', x, y, z: Z - 0.04, r: 0.062 * um * U, v: [3.0 * m, 2.5 * m, 1.4 * m, m], pot: 0.7 }); }
  return { tasot: out, P, d, U, um };
}
function tolppaKuva(c, w, h) { c.fillStyle = lg(c, w * 0.2, 0, w * 0.8, 0, [[0, '#FFFFFF'], [0.5, '#F4ECE0'], [1, '#A39FB4']]); c.fillRect(w * 0.22, h * 0.07, w * 0.56, h * 0.93); c.fillRect(w * 0.10, h * 0.055, w * 0.80, h * 0.035); c.fillStyle = '#FFFFFF'; c.beginPath(); c.moveTo(w * 0.08, h * 0.060); c.bezierCurveTo(w * 0.14, -h * 0.006, w * 0.86, -h * 0.006, w * 0.92, h * 0.060); c.fill(); c.fillStyle = 'rgba(120,110,140,0.35)'; c.fillRect(w * 0.22, h * 0.09, w * 0.56, h * 0.012); }
// portin tolpat (1,45 m) ja ulkotulet niiden ulkopuolella, puhelinkuvan kohdissa (u); k = koko portilla-rajaukseen nähden
function portti(kam, t, o) {
  const k = o.k ?? 1, pxC = o.pxC ?? 0, pyB = o.pyB, sy = kam.sy || 0, d = kam.y / (kam.f * (sy - pyB)), U = kam.f * d, Z = kam.z + d;
  const X = (u) => ruutu(kam, d, pxC + (u - 0.5) * 3.56 * k, 0)[0], H = 0.46 * k * U, out = [];
  for (const u of [0.161, 0.811]) out.push({ l: 'kuva', kuva: kuva('selka_tolppa', 180, 900, tolppaKuva), x: X(u), y: -0.01, z: Z, w: 0.12 * k * U, h: H, til: 0.15, omavalo: 0.10 });
  const th = 0.34 * H;
  [0.108, 0.866].forEach((u, i) => out.push(ulkotuli('selka' + i, X(u), 0, Z - 0.08, th, t)));
  return { tasot: out, d, U, X, pisteet: [0.108, 0.866].map((u) => ({ p: [X(u), H * 0.55, Z - 0.5], v: ker(LAMPPU, 1.7), r: H * 0.9 })), laikat: [0.108, 0.866].map((u) => valolaikka(X(u), Z - 0.1, H * 2.0, H * 1.3, 90, ker(LAMPPU, 1.0), 0.42)) };
}
// lumiranta, jolla talo ja portti seisovat: maan tasossa, pehmeäreunainen; kuuset talon molemmin puolin
function rantaKuva(c, w, h) {
  const R = rnd(57), ps = []; for (let i = 0; i < 36; i++) { const a = 2 * PI * i / 36, q = 0.90 + 0.09 * R(); ps.push([w / 2 + Math.cos(a) * w * 0.48 * q, h / 2 + Math.sin(a) * h * 0.47 * q]); }
  c.filter = 'blur(5px)'; kaari(c, ps); c.fillStyle = '#E3ECFC'; c.fill(); c.filter = 'none'; c.save(); c.clip(); c.lineCap = 'round';
  for (let i = 0; i < 90; i++) { const x = R() * w, y = R() * h; c.strokeStyle = al(i % 3 ? '#FFFFFF' : '#9FB4E2', 0.35); c.lineWidth = 3 + 5 * R(); c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + 60, y - 4, x + 130 + 120 * R(), y + 2); c.stroke(); }
  c.restore();
}
function ranta(kam, T, P, pxC) {
  const x = ruutu(kam, T.d, pxC, 0)[0], xp = ruutu(kam, P.d, pxC, 0)[0], z0 = kam.z + P.d - 2.5, z1 = kam.z + T.d + 16, m = T.um * T.U;
  const puut = [[-7.2, 3, 7.0], [-5.6, 7, 5.6], [-4.4, 1.5, 3.6], [4.6, 6, 5.4], [5.7, 1, 7.4], [7.4, 8, 4.6]].map(([a, dz, hh], i) => kuusiTaso(40 + i, x + a * m, -0.1, kam.z + T.d + dz, hh * m, { savy: [0.55, 0.66, 0.92] }));
  return [{ l: 'leima', kuva: kuva('selka_ranta', 1024, 512, rantaKuva), z: 81, x: (x + xp) / 2, pz: (z0 + z1) / 2, w: 17 * m, d: z1 - z0 }, puut];
}
/** Portti ja talo suoraan edestä (12A:n rajaus) 2D-kuvana puhelimen ruutuun: sama julkisivu, portaat, tolpat ja tulet. Ruutu x ±1,78, y ±1. */
export function kutsukuva(c, w, h) {
  const X = (px) => (px / 3.56 + 0.5) * w, Y = (py) => (0.5 - py / 2) * h, um = UM12;
  c.fillStyle = lg(c, 0, 0, 0, Y(HORIS), [[0, '#0C1B4A'], [1, '#2B4488']]); c.fillRect(0, 0, w, h); c.fillStyle = lg(c, 0, Y(HORIS), 0, h, [[0, '#8AA0D4'], [1, '#C9D8F2']]); c.fillRect(0, Y(HORIS), w, h - Y(HORIS));
  const tw = X(TM * um) - X(0), th = Y(0) - Y(TK * um); c.save(); c.translate(X(0) - tw / 2, Y(MAA12 + TK * um)); julkisivu(c, tw, th); c.restore();
  const pw = X(2.3 * um) - X(0), ph = Y(0) - Y(0.62 * um); c.save(); c.translate(X(0) - pw / 2, Y(MAA12 - 0.03 * um + 0.62 * um)); portaat(c, pw, ph); c.restore();
  for (const u of [0.161, 0.811]) { const cw = w * 0.034, ch = h * 0.23; c.save(); c.translate(w * u - cw / 2, Y(PORTTI12) - ch); tolppaKuva(c, cw, ch); c.restore(); }
  for (const u of [0.108, 0.866]) { const x = w * u, y = Y(PORTTI12) - h * 0.055; c.fillStyle = rg(c, x, y, 0, h * 0.17, [[0, 'rgba(255,210,120,0.95)'], [0.25, 'rgba(255,170,70,0.55)'], [1, 'rgba(255,150,60,0)']]); c.fillRect(x - h * 0.17, y - h * 0.17, h * 0.34, h * 0.34); c.fillStyle = '#FFE9A8'; c.beginPath(); c.moveTo(x, y - h * 0.05); c.quadraticCurveTo(x + w * 0.016, y + h * 0.015, x, y + h * 0.035); c.quadraticCurveTo(x - w * 0.016, y + h * 0.015, x, y - h * 0.05); c.fill(); }
}
const UM12 = 0.262, MAA12 = -0.48, PORTTI12 = -0.60, HORIS = -0.14;

// ================================================================ SULA JA JOUTSENET TAKANA (K11 A:n alku)
function sulaKaukaa(c, w, h) {
  c.translate(w / 2, h / 2); const R = rnd(33), ps = []; for (let i = 0; i < 40; i++) { const a = 2 * PI * i / 40, r = 0.86 + 0.12 * R() + 0.05 * Math.sin(a * 3); ps.push([Math.cos(a) * w * 0.49 * r, Math.sin(a) * h * 0.47 * r]); }
  kaari(c, ps); c.fillStyle = lg(c, 0, -h / 2, 0, h / 2, [[0, '#1C3060'], [0.5, '#0C1838'], [1, '#070F26']]); c.fill(); c.strokeStyle = al('#EAF4FF', 0.95); c.lineWidth = 7; c.stroke(); c.save(); c.clip();
  for (let i = 0; i < 90; i++) { const x = (R() - 0.5) * w, y = (R() - 0.5) * h, L = 20 + 90 * R(); c.strokeStyle = al('#8FB0EE', 0.12 + 0.3 * R()); c.lineWidth = 2 + 3 * R(); c.beginPath(); c.moveTo(x, y); c.lineTo(x + L, y); c.stroke(); } c.restore();
}
function joutsenKaukaa(c, w, h, nosto) {   // lepäävä joutsen: runko ja kaula selän päällä (tai koholla)
  c.fillStyle = lg(c, 0, h * 0.35, 0, h, [[0, '#FDFEFF'], [1, '#93A7D2']]);
  kaari(c, [[w * 0.10, h * 0.72], [w * 0.26, h * 0.54], [w * 0.55, h * 0.52], [w * 0.80, h * 0.62], [w * 0.98, h * 0.50], [w * 0.88, h * 0.82], [w * 0.60, h * 0.94], [w * 0.25, h * 0.92]]); c.fill();
  c.strokeStyle = '#F2F6FE'; c.lineWidth = h * 0.085; c.lineCap = 'round'; const hy = nosto ? h * 0.16 : h * 0.42, hx = nosto ? w * 0.22 : w * 0.50;
  c.beginPath(); c.moveTo(w * 0.24, h * 0.68); if (nosto) c.bezierCurveTo(w * 0.08, h * 0.50, w * 0.34, h * 0.36, hx, hy); else c.bezierCurveTo(w * 0.04, h * 0.30, w * 0.36, h * 0.22, hx, hy); c.stroke();
  c.fillStyle = '#F6F9FF'; c.beginPath(); c.ellipse(hx, hy, h * 0.085, h * 0.065, 0, 0, 2 * PI); c.fill(); c.strokeStyle = '#E8B52A'; c.lineWidth = h * 0.045; c.beginPath(); c.moveTo(hx + (nosto ? -h * 0.05 : h * 0.05), hy); c.lineTo(hx + (nosto ? -h * 0.15 : h * 0.14), hy + h * 0.06); c.stroke();
}
const SULA_X = -5.0, SULA_Z = 9;
function sula(t) {
  const out = [{ l: 'leima', kuva: kuva('selka_sula', 1024, 512, sulaKaukaa), z: 80, x: SULA_X, pz: SULA_Z, w: 12, d: 9 }];
  [[-3.4, 7.4, 0], [-1.6, 10.4, 1], [0.8, 8.4, 0], [1.9, 12.2, 1], [3.2, 9.6, 0], [-4.6, 11.6, 0], [-0.4, 6.6, 1]].forEach(([dx, z, n], i) => {
    const x = SULA_X + dx, y = 0.008 * Math.sin(t * 1.3 + i * 2), q = { l: 'kuva', kuva: kuva('selka_joutsen' + n, 300, 180, (c, w, h) => joutsenKaukaa(c, w, h, n)), x, y: y - 0.05, z, w: 1.15, h: 0.69, omavalo: 0.25, peili: i % 3 === 0 };
    out.push(q, { ...q, y: -y + 0.05, h: -0.69, alfa: 0.28, z: z + 0.01 });
  });
  return out;
}

// ================================================================ YHTEINEN SIVUKUVA A–C
function selkaMaailma(S, t, tr, kam, o) {
  const m = matkaA(S), val = o.V || V;
  // saappaan jäljet hänen takanaan
  const jalki = askeleet(S, t, 16, aika('T_kertaus') - 0.6).map((q) => jaljetPolku([[q.x - 0.05, q.z], [q.x + 0.30, q.z]], { vali: 0.6, alku: 0.1, lev: 0, z: 76, alfa: 0.5 }));
  // lumipöly askelista (T_kaari alkaen) ja leveä matala väre jäässä (basson askelista alkaen)
  const poly = [], vare = [];
  for (const q of askeleet(S, t, 14, aika('T_kaari') - 0.1)) {
    poly.push(pollahdys(q.x - 0.10, 0.02, q.z - 0.05, t, q.t, 0.17 + 0.05 * smooth(aika('T_kaari'), aika('T_kaari') + 2, q.t), { n: 16, siemen: 3 + q.n % 7, kesto: 0.9, vx: -1.2, k: 0.9, vari: [0.80, 0.86, 1.0] }));
    const d = t - q.t; if (q.t >= aika('T_basso_askeltaa') - 0.05 && d >= 0 && d < 1.7) { const u = d / 1.7, D = 0.5 + 6.5 * (1 - (1 - u) ** 2); vare.push({ l: 'leima', kuva: kuva('selka_vare', 512, 512, vareKuva), z: 78 - 0.001 * (q.n % 50), x: q.x, pz: q.z, w: D, d: D * 0.8, alfa: 0.6 * (1 - u) ** 1.3 * Math.min(1, d / 0.08) }); }
  }
  return maailma(val, MAA, [ylataivas(val, kam), jaatasot(kam), rannat(), luodot(kam), o.kyla && kyla(kam, t, ...o.kyla), o.talo, kuunJaa(kam, t, KUU_P[0]), m.x(t) < 34 && sula(t), jalki, vare, poly, o.kull, o.lisat], o.pisteet || []);
}
function vareKuva(c, w, h) { c.translate(w / 2, h / 2); c.filter = 'blur(7px)'; for (const [r, lw, v, a] of [[0.44, 22, '#10245A', 0.55], [0.47, 9, '#EAF3FF', 0.80], [0.33, 14, '#10245A', 0.30], [0.355, 6, '#DCEBFF', 0.50]]) { c.strokeStyle = al(v, a); c.lineWidth = lw; c.beginPath(); c.arc(0, 0, w * r, 0, 2 * PI); c.stroke(); } }
// hengityshuuru juostessa: puuskat suusta, jäävät jälkeen
function puuskat(S, t, suu, o = {}) {
  if (!suu) return []; const out = [], vali = o.vali ?? 0.66, ke = 1.1, m = o.v ?? 4;
  for (let i = Math.floor((t - ke) / vali); i <= t / vali; i++) { const d = t - i * vali; if (d < 0 || d > ke) continue; const u = d / ke, r = 0.045 + 0.17 * Math.sqrt(u), a = 0.40 * Math.min(1, d / 0.1) * (1 - u) ** 1.4; out.push({ l: 'kehra', x: suu[0] + 0.13 + 0.16 * u - m * d * 0.30, y: suu[1] - 0.04 - 0.24 * u, z: suu[2] - 0.04, r, ry: r * 0.72, v: [0.66, 0.73, 0.90, a], pot: 1.5, lisa: 0.1 }); }
  return out;
}
const juoksuIlme = (ilo, ihme = 0) => sekoita(sekoita({ ...ILMEET.paatos, suuAukko: 0.2, katseX: 0.5, katseY: -0.1 }, { ...ILMEET.paatos, suuAukko: 0.42, suuKaari: 0.75, suuLeveys: 0.4, leukaAlas: 0.22, kulmaUlko: 0.35, kulmaKurtistus: 0, luomiAukko: 0.62, poskiJannitys: 0.5, alaluomiJannitys: 0.4, katseX: 0.5, katseY: -0.15 }, ilo), { ...ILMEET.ihmetys, katseY: -0.5, katseX: 0.45 }, ihme);
// juoksija A-jaksossa
function juoksija(S, t, tr, o = {}) {
  const m = matkaA(S), x = m.x(tr), v = m.v(tr), ilo = smooth(aika('T_basso_askeltaa') - 6, aika('T_basso_askeltaa') + 1, tr);
  let a = liike(x, v, ilo);
  const leuka = smooth(aika('T_kaari') - 0.1, aika('T_kaari') + 0.9, tr);
  a = { ...a, paa: a.paa - 5 * leuka, helmaTuuli: 0.9, ilme: juoksuIlme(ilo) };
  const k = hahmo(o.nimi || 'selka', tr, { x: m.x(t), asento: a, tuuli: -0.9, kuura: 0.36, iso: o.iso });
  return { k, x, v, a, xt: m.x(t) };
}
const VARJO = (k) => varjot(k.tasot, { dx: 1.15, dz: -0.55, k: 0.36, z: 77, peh: [0.3, 0.8, 0.14] });
const hahmoPiste = (x) => piste(x + 0.9, 1.6, -1.3, lin('#BCD6FF'), 0.55, 1.6);

// A1: laaja sivukuva, sula ja joutsenet jäävät taakse, valorivi kasvaa (T_kaari)
function o11A(S, t, tr, o) {
  const h = juoksija(S, t, tr), u = smoother(o.t0 - 0.2, o.t0 + 5.5, t), lahi = smooth(aika('T_kaari') - 1, S.cue('aksentti_A_043').aika + 0.3, t);
  const kam = { x: h.xt + lerp(0.2, 1.7, u), y: lerp(1.55, 1.30, lahi), z: lerp(-6.8, -5.1, lahi), f: 0.37, sy: 0.02, kohd: lerp(6.8, 5.1, lahi), aukko: 3 };
  const g = smoother(aika('T_kaari') - 0.15, aika('T_kaari') + 2.4, t);
  return { maailma: selkaMaailma(S, t, tr, kam, { kyla: [1.05, lerp(0.55, 1.15, g), lerp(0.85, 1.1, g)], kull: [VARJO(h.k), h.k.tasot], lisat: puuskat(S, t, h.k.suu, { v: h.v }), pisteet: [hahmoPiste(h.xt)] }), kam };
}
// A2: A43 – vauhti kiihtyy, lähikuva sivulta; kädet pumppaavat, huivi ja tukka liehuvat, kuu kulkee jäässä mukana
function o11A2(S, t, tr, o) {
  const h = juoksija(S, t, tr, { nimi: 'selkaL', iso: { k: 1.6, x: 0.08, y: 1.30 } }), u = smoother(o.t0, aika('T_basso_askeltaa'), t);
  const kam = { x: h.xt + lerp(0.50, 0.24, u), y: lerp(1.42, 1.46, u), z: lerp(-2.15, -1.92, u), f: 0.37, sy: 0.0, kohd: lerp(2.15, 1.92, u), aukko: 7 };
  return { maailma: selkaMaailma(S, t, tr, kam, { kyla: [1.20, 1.25], kull: h.k.tasot, lisat: puuskat(S, t, h.k.suu, { v: h.v, vali: 0.55 }), pisteet: [piste(h.xt + 0.8, 1.9, -0.8, lin('#BCD6FF'), 0.65, 0.9), piste(h.xt - 0.9, 1.7, 0.5, lin('#9FC0FF'), 0.6, 0.8)] }), kam };
}
// A3: basso askeltaa – laaja sivukuva, jokaisesta askeleesta leveä matala väre
function o11A3(S, t, tr, o) {
  const h = juoksija(S, t, tr), u = smooth(o.t0 - 0.3, aika('T_vetaytyy') + 0.3, t);
  const kam = { x: h.xt + lerp(1.2, 1.9, u), y: lerp(2.15, 2.05, u), z: lerp(-7.6, -7.0, u), f: 0.37, sy: 0.08, kohd: 7.2, aukko: 3 };
  return { maailma: selkaMaailma(S, t, tr, kam, { kyla: [1.10, lerp(1.45, 1.75, u)], kull: [VARJO(h.k), h.k.tasot], lisat: puuskat(S, t, h.k.suu, { v: h.v }), pisteet: [hahmoPiste(h.xt)] }), kam };
}
// B: valoista erottuu keltainen talo, portti ja tulet; hän hidastaa, nostaa käden silmille ja katsoo
function o11B(S, t, tr, o) {
  const m = matkaA(S), x = m.x(tr), v = m.v(tr), b = o.t0, c = aika('T_paisutus');
  const kasi = 0;   // käsi silmien varjoksi poistettu (tuottaja 23.12.): yöllä ei varjosteta silmiä, ja ele näytti kunnianteolta
  let a = liike(x, v, 0.6); a.ilme = sekoita(juoksuIlme(0.7), { ...ILMEET.ihmetys, katseY: 0.0, katseX: 0.65, suuAukko: 0.2 }, smooth(b + 0.3, b + 1.6, tr));
  if (kasi > 0) { const K = TOIMINNOT.kasiSilmille(1); const il = a.ilme; a = sekoitaAsento(a, { ...K, jE: a.jE, jT: a.jT, ly: a.ly, lx: a.lx, lk: a.lk, ilme: il }, kasi); a.ilme = il; }
  const xt = m.x(t), k = hahmo('selka', tr, { x: xt, asento: a, tuuli: -0.9 * (1 - smooth(b, b + 1.6, tr)) - 0.15, kuura: 0.36 });
  const u = smoother(b - 0.2, c, t), kam = { x: xt + lerp(1.75, 1.55, u), y: 1.62, z: lerp(-5.0, -4.7, u), f: 0.37, sy: 0.02, kohd: 5.0, aukko: 2 };
  const um = lerp(0.118, 0.148, smooth(b, c, t)), pxC = 0.42, pyB = -0.085;
  const T = talokuva(kam, t, { um, pxC, pyB, sumuK: 0.25 }), P = portti(kam, t, { k: um / UM12, pxC, pyB: pyB - 0.75 * um });
  return { maailma: selkaMaailma(S, t, tr, kam, { talo: [ranta(kam, T, P, pxC), T.tasot, P.laikat, P.tasot], kull: [VARJO(k), k.tasot], lisat: puuskat(S, t, k.suu, { v: m.v(t), vali: 1.0 }), pisteet: [hahmoPiste(xt), ...P.pisteet] }), kam };
}
// C: täysi juoksu; talo lähenee, kylän laidalta nousee paksu kultainen vana (puhkeaa lautasella, D = ilmakuva)
function o11C(S, t, tr, o) {
  const m = matkaA(S), x = m.x(tr), v = m.v(tr), xt = m.x(t), L = aika('lautanen_3'), nousu = 0.75, d = t - L;
  const ylos = smooth(L - nousu - 0.1, L - 0.15, tr);
  let a = liike(x, v, 1); a = { ...a, paa: a.paa - 17 * ylos, kaula: a.kaula - 7 * ylos, helmaTuuli: 0.9, ilme: juoksuIlme(1, ylos) };
  const val = smooth(L - nousu, L, t);
  const k = hahmo('selka', tr, { x: xt, asento: a, tuuli: -0.9, kuura: 0.36, kulta: val * 0.5 });
  const u = smoother(o.t0 - 0.2, L + 0.3, t), kam = { x: xt + 1.45, y: 1.30, z: -5.1, f: 0.37, sy: 0.0, kohd: 5.1, aukko: 3 };
  const um = lerp(0.100, 0.148, u), pxC = lerp(1.18, 0.98, u), pyB = -0.055;
  const T = talokuva(kam, t, { um, pxC, pyB, sumuK: 0.2 }), P = portti(kam, t, { k: um / UM12, pxC, pyB: pyB - 0.75 * um });
  // vana: nousee talon takaa kylän laidalta
  const vana = [];
  if (d > -nousu) {
    const D = T.d + 6, U = kam.f * D, p0 = [pxC - 0.66, pyB + 0.04], p1 = [pxC - 0.46, 0.70], e = (q) => 1 - (1 - q) * (1 - q), q1 = clamp(1 + d / nousu);
    for (let i = 0; i < 46; i++) { const q = q1 - i * 0.012; if (q <= 0) break; const f = (1 - i / 46), w = Math.sin(i * 2.7 + t * 19) * 0.003 * (i / 20), [wx, wy] = ruutu(kam, D, lerp(p0[0], p1[0], e(q)) + w, lerp(p0[1], p1[1], e(q))); vana.push({ l: 'kehra', x: wx, y: wy, z: kam.z + D, r: (0.008 + 0.020 * f) * U, v: [2.6 * f, 1.75 * f, 0.55 * f, f], pot: 1.3 }); }
    const [hx, hy] = ruutu(kam, D, lerp(p0[0], p1[0], e(q1)), lerp(p0[1], p1[1], e(q1))); vana.push({ l: 'kehra', x: hx, y: hy, z: kam.z + D - 0.1, r: 0.11 * U, v: [1.4, 0.95, 0.30, 0.6], pot: 2.2 }, { l: 'kehra', x: hx, y: hy, z: kam.z + D - 0.2, r: 0.030 * U, v: [4.0, 3.2, 1.6, 1], pot: 0.8 });
  }
  return { maailma: selkaMaailma(S, t, tr, kam, { V: valaiseV(V, KULTA, 0.22 * val), talo: [ranta(kam, T, P, pxC), vana, T.tasot, P.laikat, P.tasot], kull: [VARJO(k), k.tasot], lisat: puuskat(S, t, k.suu, { v }), pisteet: [hahmoPiste(xt), ...P.pisteet] }), kam };
}

// ================================================================ E: raketin valo hiipuu, hän hidastaa kävelyyn portin luona (piha sivulta = talo.js:n maailma, sisus kuvan ulkopuolella)
const PORTTI_E = -10.75;
let ME = null;
const matkaE = () => (ME ||= (() => { const a = aika('laajennus_laskee'), b = aika('silta_huilu'); const av = [[a - 0.5, 3.6], [a, 3.5], [a + 1.0, 2.9], [a + 2.2, 1.2], [b - 1.6, 1.0], [b - 0.35, 0]]; const m0 = matka(av, 0); return matka(av, PORTTI_E - m0.x(b)); })());
function o11E(S, t, tr, o) {
  const m = matkaE(), x = m.x(tr), v = m.v(tr), xt = m.x(t), a0 = o.t0;
  const hiipuu = 1 - smoother(a0, a0 + 3.8, t), puu = 1 - smooth(a0 + 3.2, a0 + 5.6, tr);
  let a = liike(x, v, 0.3); const hh = Math.sin(tr * 5.2);
  a = { ...a, s2: a.s2 + 3 + 3.5 * hh * (1 - 0.5 * smooth(1.2, 2.5, v)), olat: (a.olat || 0) + 0.07 * (1 + hh), paa: a.paa + 4 * puu - 4, kaula: a.kaula + 3 * puu,
    ilme: sekoita({ ...ILMEET.ihmetys, katseX: 0.6, katseY: -0.1, suuAukko: 0.25 }, { ...ILMEET.lepo, katseX: 0.6, katseY: 0, suuAukko: 0.22 }, smooth(a0 + 1.5, a0 + 4, tr)) };
  const k = hahmo('selkaE', tr, { x: xt, y: 0.004, asento: a, kuura: 0.36, kulta: 0.6 * hiipuu, kultaDx: -12 });
  const u = smoother(a0 - 0.3, aika('silta_huilu') - 0.3, t), kam = { x: lerp(m.x(a0) + 2.8, -4.4, u), y: 1.60, z: lerp(-8.8, -10.4, u), f: 0.37, sy: -0.04, kohd: 8.5, aukko: 3 };
  const pohja = sekoitaV(V, YO, smoother(a0 + 0.5, a0 + 5.5, t)), val = valaiseV(pohja, KULTA, 0.30 * hiipuu);
  // viimeiset kipinät putoavat ja sammuvat: lyhyet häntäiset viirut kahdessa sammuvassa kukassa
  const kip = [], R = rnd(63); for (let i = 0; i < 46; i++) { const c = i % 3 ? [-0.55, 0.66] : [0.45, 0.72], an = 2 * PI * R(), sade = 0.10 + 0.36 * Math.sqrt(R()), elo = 0.8 + 2.6 * R(), d = t - a0, f = 1 - d / elo; if (f <= 0) continue; const tw = 0.7 + 0.3 * Math.sin(t * 17 + i * 2.3);
    for (let j = 0; j < 6; j++) { const q = d + 1.2 - j * 0.07, lev = 1 - Math.exp(-q / 0.7), [wx, wy] = ruutu(kam, 60, c[0] + Math.cos(an) * sade * lev, c[1] + Math.sin(an) * sade * lev - 0.028 * q * q), g = f * tw * (1 - j / 6); kip.push({ l: 'kehra', x: wx, y: wy, z: kam.z + 60, r: (0.0080 - 0.0008 * j) * kam.f * 60, v: [2.4 * g, 1.6 * g, 0.5 * g, g], pot: 0.9 }); } }
  const jalki = jaljetPolku([[m.x(a0) - 9, 0.03], [xt - 0.10, 0.03]], { vali: 0.62, lev: 0.09, z: 90, alfa: 0.4 });
  return { maailma: TALO.taloMaailma({ ...W0, V: val, kull: k.tasot, jaljet: jalki, lisat: [kip, puuskat(S, t, k.suu, { v: m.v(t), vali: lerp(0.8, 1.3, smooth(a0, a0 + 6, t)) }), varjot(k.tasot, { dx: 1.1, dz: -0.55, k: 0.33, z: 89 })] }, t, kam), kam };
}

// ================================================================ 12 A: portti, kaksi ulkotulta ja talo suoraan edestä – täsmälleen puhelimen kutsukuvan rajaus
function pihaEdesta(c, w, h) {   // rect x -24..24, z 0..72
  const R = rnd(23), X = (x) => (x + 24) / 48 * w, Y = (z) => h - z / 72 * h;
  c.fillStyle = '#D3DFF6'; c.fillRect(0, 0, w, h); c.lineCap = 'round';
  for (let i = 0; i < 420; i++) { const x = -24 + 48 * R(), z = 60 * R() * R(), a = 0.6 + 2.6 * R(); c.strokeStyle = al(i % 3 ? '#FFFFFF' : '#93A9D8', i % 3 ? 0.30 : 0.18); c.lineWidth = (0.05 + 0.14 * R()) / 72 * h; c.beginPath(); c.moveTo(X(x), Y(z)); c.quadraticCurveTo(X(x + a * 0.5), Y(z + 0.12), X(x + a), Y(z)); c.stroke(); }
  c.filter = 'blur(12px)'; c.fillStyle = al('#A9BBE4', 0.50); polku(c, [[X(-1.2), Y(0)], [X(1.0), Y(0)], [X(0.45), Y(10.4)], [X(-0.45), Y(10.4)]]); c.fill(); c.filter = 'none';
}
function o12A(S, t, tr, o) {
  const u = smooth(o.t0, o.t0 + 6.5, t), kam = { x: 0, y: 1.41, z: 0.12 * u, f: 0.37, sx: 0, sy: HORIS, kohd: 9.5, aukko: 2 };
  const k0 = { ...kam, z: 0 }, T = talokuva(k0, t, { um: UM12, pyB: MAA12, sumuK: 0 }), P = portti(k0, t, { pyB: PORTTI12 });
  const d = P.d - 0.15, x = ruutu(k0, d, -1.08, 0)[0];
  const rauha = smooth(o.t0, o.t0 + 5, tr), hh = Math.sin(tr * lerp(4.6, 3.0, rauha)), amp = lerp(1, 0.45, rauha);
  const a = { ...SEIS, s2: SEIS.s2 + 3.2 * hh * amp, kaula: 4 - 2 * hh * amp, paa: -5 + 2 * hh * amp, olat: 0.14 * amp * (1 + hh), kaanto: 0.52,
    ilme: { ...ILMEET.ihmetys, katseX: 0.6, katseY: -0.1, suuAukko: 0.2 + 0.06 * hh * amp } };
  const k = hahmo('selka12', tr, { x, y: -0.01, z: d, asento: a, kuura: 0.36 });
  const tausta = [taivas(YO, 130, -2, 100, { tahdet: 1.1, w: 420 }), otava(...ruutu(kam, 129.6 - kam.z, 0.98, 0.80), 129.6, 0.34 * kam.f * 129.6, 0.9), kuuOma(...ruutu(kam, 129.4 - kam.z, -1.36, 0.68), 129.4, KUU_R * kam.f * 129.4),
    vaara('taka', 0, 110, 260, 13, { jz: 102, kerros: 3, siemen: 17, puut: 0.40, jyrkka: 0.16, taajuus: 2.6, savy: [0.55, 0.62, 0.85], px: 4096 })];
  const maa = [maaTaso('selka_piha', [-24, 0, 24, 72], 103.9, { px: 2600, piirto: pihaEdesta, verkko: [20, 60], timantti: 0.5, sumuK: 0.5 }), { l: 'maa', z: 104, rect: [-300, -10, 300, 300], kuva: kuva('selka_pihaK', 64, 64, (c) => { c.fillStyle = '#C3D3F0'; c.fillRect(0, 0, 64, 64); }), verkko: [10, 30], sumuK: 0.8 }];
  const metsa = [[-1.72, 34, 6.4], [-1.45, 40, 5.4], [1.45, 38, 6.0], [1.72, 31, 7.0], [1.22, 48, 4.4], [-1.18, 52, 4.0]].map(([px, z, hh2], i) => kuusiTaso(20 + i, ruutu(kam, z, px, 0)[0], -0.1, z, hh2, { savy: [0.55, 0.64, 0.90] }));
  const valot = [...IKM, 0].map((m) => valolaikka(T.P(m, 0)[0], T.d - 1.3, 0.9, 2.2, 90, ker(LAMPPU, 1.0), 0.30));
  const jalki = jaljetPolku([[x - 2.6, 4.2], [x - 1.0, 6.2], [x - 0.05, d - 0.05]], { vali: 0.55, lev: 0.10, z: 89, alfa: 0.45 });
  return { maailma: maailma(YO, MAA, [tausta, maa, metsa, T.tasot, valot, P.laikat, jalki, P.tasot, varjot(k.tasot, { dx: 0.9, dz: -0.6, k: 0.34, z: 88 }), k.tasot, puuskat(S, t, k.suu, { v: 0, vali: lerp(1.1, 1.9, rauha) })], [...P.pisteet, piste(x + 1.0, 1.6, d - 1.2, lin('#FFD9A8'), 0.55, 1.2)]), kam };
}

export const otokset = [
  { id: '11A', alku: 'T_kertaus', f: o11A },
  { id: '11A2', alku: ['T_syoksy', 0.07], f: o11A2 },   // cue aksentti_A_043
  { id: '11A3', alku: 'T_basso_askeltaa', f: o11A3 },
  { id: '11B', alku: 'T_vetaytyy', f: o11B },
  { id: '11C', alku: 'T_paisutus', f: o11C },
  { id: '11E', alku: 'laajennus_laskee', f: o11E },
  { id: '12A', alku: 'silta_huilu', f: o12A },
];
