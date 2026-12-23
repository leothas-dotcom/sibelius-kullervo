// paikat/selka.js – JÄRVENSELKÄ: kuutamoinen jäinen selkä (K11 A–C ja E) ja talo suoraan edestä (K12 A, sama rajaus kuin puhelimen kutsukuvassa).
// Juoksu kulkee aina vasemmalta oikealle. Paikka tulee nopeudesta (matka); juoksusykli samasta matkasta, jottei jalka luista (tukivaihe 0,504 m / 0,375 sykliä, lento päälle).
// Valonlähde: kuu vasemmalta ylhäältä (reunavalo ja heittovarjot oikealle). Perillä lisäksi kaksi ulkotulta ja ikkunat.
// Otokset: 11A lähtö sulalta · 11A2 lähikuva · 11A3 halkeamat jäässä · 11B talo erottuu, käsi silmille · 11C täysi juoksu, kultainen vana ·
//          puhkeaa ja kuva aukeaa laajaan (kylä suoraan edestä) · 11E ja 12 ovat talo.js:ssä. Määränpää on kylän talorivi (kylaRannassa).
import * as I from '../ilta.js';
import { juoksu } from '../teot.js';
import { piirraKatu, HOR, VR } from '../kohtaukset/katu.js';
import { palikka } from '../kortti.js';
const { kuva, elava, lin, ker, M, VALO, KULTA, LAMPPU, taivas, maaTaso, varjot, kullervo, huuru, maailma, piste, kuusiTaso, raketti, ulkotuli, valolaikka, jaljetPolku, pollahdys, otava, matka, kavely, sekoitaV, valaiseV,
  ASENNOT, TOIMINNOT, ILMEET, loppu, sekoita, sekoitaAsento, rnd, hash1, clamp, lerp, smooth, smoother, aika, KAVELY_M,
  julkisivu, hehkuKuva, portaat, TM, TK, TW, TH, IKM } = I;
const { lg, rg, al, sek, polku, kaari, lumipallo } = M, PI = Math.PI;
const V = VALO.kuu, MAA = { y0: 0, kaar: 0, kumpu: 0, zk: 0 };
const YO = { ...VALO.yo, ymp: ker(VALO.yo.ymp, 1.30), yla: ker(VALO.yo.yla, 1.55) };   // sama kuin talo.js:n piha

// ================================================================ APUT
// ruudun piste (x ±1,78, y ±1) etäisyydellä d kamerasta -> maailman x, y
const ruutu = (kam, d, px, py) => [kam.x + (px - (kam.sx || 0)) * kam.f * d, kam.y + (py - (kam.sy || 0)) * kam.f * d];
// reunavalo: hahmon oma ääriviiva kuun puolelta
function reunavalo(c, lahde, w, h, dx, dy, vari, alfa) {
  const o = new OffscreenCanvas(w, h), m = o.getContext('2d'); m.drawImage(lahde, 0, 0); m.globalCompositeOperation = 'source-in'; m.fillStyle = vari; m.fillRect(0, 0, w, h); m.globalCompositeOperation = 'destination-out'; m.filter = 'blur(3px)'; m.drawImage(lahde, -dx, -dy); m.drawImage(lahde, -dx * 0.5, -dy * 0.5);
  c.save(); c.globalCompositeOperation = 'source-atop'; c.globalAlpha = alfa; c.drawImage(o, 0, 0); c.restore();
}
const paalle = (o) => (c, HK) => { const t = new OffscreenCanvas(HK.w, HK.h); t.getContext('2d').drawImage(c.canvas, 0, 0); reunavalo(c, t, HK.w, HK.h, -7, -6, '#BFD6FF', 0.6); if (o.kulta > 0.02) { reunavalo(c, t, HK.w, HK.h, o.kultaDx ?? 14, -6, '#FFB040', o.kulta); } };
const hahmo = (nimi, tr, o) => { const kulta = Math.round((o.kulta ?? 0) * 20) / 20; return kullervo(nimi, tr, { y: -0.015, z: 0, suunta: 1, omavalo: 0.22, til: 0.45, lamppu: 0.001, ...o, paalle: paalle({ kulta, kultaDx: o.kultaDx }), avain: kulta }); };

// juoksusyklin vaihe kuljetusta matkasta: puolisykli = 1,0 m, josta tukivaihe 0,504 m (jalka paikallaan maassa) ja loput lentoa
const ASKEL = 1.0, TUKI = 0.504;
const vaihe = (x) => { const n = Math.floor(x / ASKEL), r = x - n * ASKEL; return n * 0.5 + (r < TUKI ? r / TUKI * 0.375 : 0.375 + (r - TUKI) / (ASKEL - TUKI) * 0.125); };
// juoksun ja kävelyn asento samasta matkasta; k = 1 juoksu, 0 kävely, sv = paikallaan 0..1
const SEIS = { ...ASENNOT.tuulessa, tuuliEdesta: 0, kE: 0.35, kT: 0.35, jE: [0.30, 0.28, 0], jT: [-0.34, 0.28, 0], ly: 4.03, s1: 0, s2: 3, kaula: 6, paa: 0 };
function liike(x, v, ilo = 0) {
  const k = smooth(1.6, 2.5, v), sv = 1 - smooth(0.05, 0.55, v);
  let a = { ...kavely(x / KAVELY_M), paa: -2 };
  if (k > 0) { const w = 2 * PI * vaihe(x), c = Math.cos(w), j = juoksu(vaihe(x), { ilo }), e = 56 + 30 * Math.abs(c); a = sekoitaAsento(a, { ...j, vE: [-42 * c - 14, e, 6], vT: [42 * c - 14, e, 6] }, k); }
  if (sv > 0) a = sekoitaAsento(a, SEIS, sv);
  return a;
}

// ================================================================ MATKA A–C: nopeus musiikin kohdista
let MA = null;
const matkaA = (S) => (MA ||= (() => {
  const a = aika('T_kertaus'), a43 = S.cue('aksentti_A_043').aika, b = aika('T_vetaytyy'), c = aika('T_paisutus');
  return matka([[a - 1, 3.0], [a, 3.1], [aika('T_kaari'), 3.5], [a43 - 0.3, 3.6], [a43 + 0.9, 4.5], [aika('T_basso_askeltaa'), 4.6], [b, 4.5], [b + 1.6, 1.25], [c - 0.45, 1.05], [c + 0.25, 1.8], [c + 0.95, 4.8], [aika('lautanen_3') + 1, 5.2]], -0.05);
})());
const hetkiX = (m, x, t0, t1) => { for (let i = 0; i < 28; i++) { const t = (t0 + t1) / 2; if (m.x(t) < x) t0 = t; else t1 = t; } return (t0 + t1) / 2; };
// askeleet, jotka ovat osuneet maahan aikavälillä: [{t, x, z, n}]
function askeleet(S, t, taakse, alku) {
  const m = matkaA(S), out = [], x1 = m.x(t);
  for (let n = Math.floor(x1 / ASKEL); n >= 0 && n * ASKEL > x1 - taakse; n--) { const te = hetkiX(m, n * ASKEL, aika('T_kertaus') - 1, aika('laajennus_laskee') + 1); if (te >= alku) out.push({ t: te, x: n * ASKEL + 0.20, z: n % 2 ? 0.09 : -0.09, n }); }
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
const luotoKuva = (n) => (c, w, h) => { const R = rnd(n * 7); kaari(c, [[0, h * 1.02], [w * 0.16, h * 0.82], [w * 0.32, h * (0.46 + 0.14 * R())], [w * 0.52, h * (0.34 + 0.14 * R())], [w * 0.70, h * 0.56], [w * 0.86, h * 0.80], [w, h * 1.02]]); c.fillStyle = lg(c, 0, h * 0.35, 0, h, [[0, '#E4EDFC'], [0.55, '#B9CBEE'], [1, '#C3D3EF']]); c.fill();
  c.globalCompositeOperation = 'destination-out'; c.fillStyle = lg(c, 0, h * 0.55, 0, h, [[0, 'rgba(0,0,0,0)'], [1, 'rgba(0,0,0,1)']]); c.fillRect(0, h * 0.55, w, h * 0.45); c.fillStyle = lg(c, 0, 0, w, 0, [[0, 'rgba(0,0,0,1)'], [0.25, 'rgba(0,0,0,0)'], [0.75, 'rgba(0,0,0,0)'], [1, 'rgba(0,0,0,1)']]); c.fillRect(0, 0, w, h); c.globalCompositeOperation = 'source-over'; };
const luodot = (kam) => LUODOT.filter(([x, z]) => Math.abs(x - kam.x) < (z - kam.z) * 0.8 + 14).map(([x, z, n]) => {
  const puut = [[-2.4, 2.6], [-1.2, 4.3], [0.1, 3.4], [1.3, 5.0], [2.5, 3.0]].slice(n % 2, 3 + n % 3).map(([dx, hh], j) => kuusiTaso(n * 3 + j, x + dx, 0.45 + 0.04 * n, z - 0.1 - j * 0.02, hh * (0.85 + 0.08 * n), { savy: [0.62, 0.70, 0.92] }));
  return [{ l: 'kuva', kuva: kuva('selka_luoto' + n, 1400, 220, luotoKuva(n)), x, y: -0.12, z, w: 16 + n, h: 1.2 + 0.15 * n }, puut, puut.map((q) => ({ ...q, y: -q.y, h: -q.h, alfa: 0.16, z: q.z + 0.03 }))];
});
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
// julkisivun maalarit (julkisivu, hehkuKuva, portaat) ja mitat ovat ilta.js:ssä: sama talo kuin kolmiulotteisessa mallissa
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
// ---------------- KYLÄ vastarannalla: puhelimen kutsun raitti (katu.js) yhtenä leveänä kuvana ilman taivasta ja etualaa ----------------
const KYLA_T = { takapuut: 0, rinnetalot: 0, kynttilat: 0, lippu: 0, langat: 0, luukku: false, polkujaljet: 0, talot: { T1: { laji: 'sininen' }, T5: { laji: 'harmaa' }, T4: { laji: 'okra', kortin: false } }, valosarja: { T4: 1 }, ikkunat: { Wk: { pala: 1 } } };
const KX0 = -560, KX1 = 2360, KY0 = 240, KY1 = 885, KM = 60, KMID = (KX0 + KX1) / 2;   // sommitelman yksikköä metriä kohti: talo ~6 m, rivi ~48 m
function kylaKuva(c, w, h) {
  const valo = { kohti: [-0.92, -0.39], vari: '#C9D8F0', varjo: '#2A3560', heitto: [0.5, 0.1], reuna: 0.45, savy: 0.3 };
  const tasot = [], taso = (D, f) => tasot.push({ D, f, i: tasot.length });
  const K = { valo, taso, maailma: taso, nakyy: () => true, p3: (X, Y, D) => [960 + X / D, 540 + ((HOR - 540) * D + (VR - HOR - Y)) / D, 1 / D] };
  for (const n of ['taivas', 'tahdet', 'kiekko', 'metsanreuna', 'kuusi', 'lumi']) K[n] = (cc, oo) => palikka(n, cc, oo, valo);
  piirraKatu(K, 0, KYLA_T);
  const sx = w / (KX1 - KX0), sy = h / (KY1 - KY0);
  const piirra = (g, ehto) => { g.setTransform(sx, 0, 0, sy, -KX0 * sx, -KY0 * sy); for (const L of tasot.filter(ehto).sort((a, b) => (b.D - a.D) || (a.i - b.i))) { g.save(); L.f(g, K); g.restore(); } };
  // rinne omaan kuvaan; päät taivutetaan loivasti rantaan (pystysuikaleina), ettei mäki pääty leikattuun reunaan
  const O = new OffscreenCanvas(w, h), m = O.getContext('2d'); piirra(m, (q) => q.D === 1.35);
  m.setTransform(sx, 0, 0, sy, -KX0 * sx, -KY0 * sy); const R = rnd(83);   // harjanteen kuuset
  for (let x = -520; x < 2340; x += 34) { const xx = x + 30 * R(), laita = clamp((Math.abs(xx - 900) - 300) / 500); if (R() < 0.45 - 0.4 * laita) continue; K.kuusi(m, { x: xx, y: 392 + 0.02 * (xx - 900), h: 30 + 42 * R() + 80 * laita * R(), siemen: x * 0.013, vari: '#1D2C58', valoVari: '#34487C', leveys: 0.45 }); }
  const M2 = new OffscreenCanvas(w, h), n = M2.getContext('2d');
  for (let px = 0; px < w; px += 2) { const x = KX0 + px / sx, u = clamp(x < 900 ? (-160 - x) / 385 : (x - 1950) / 400), q = (x - 900) / 800; n.drawImage(O, px, 0, 2, h, px, (500 * u * u * (1.6 - 0.6 * u) + 120 * q * q + 9 * Math.sin(x * 0.011) + 6 * Math.sin(x * 0.027 + 2)) * sy, 2, h); }
  n.clearRect(0, (866 - KY0) * sy, w, h); c.drawImage(M2, 0, 0, w, h);
  // talorivi, aidat ja katu päälle sellaisinaan; päät ja alareuna häipyvät rannan lumeen
  const E = new OffscreenCanvas(w, h), e = E.getContext('2d'); piirra(e, (q) => q.D > 0.9 && q.D < 3 && q.D !== 1.35);
  e.globalCompositeOperation = 'destination-in'; e.filter = 'blur(8px)'; e.fillStyle = '#000'; e.fillRect(-545, 240, 2895, 626);
  c.drawImage(E, 0, 0, w, h);
}
// nuotio rannassa: ristikkäin ladotut halot ja niistä nousevat liekit (yhteinen vienti, jos se on ilta.js:ssä)
function halotKuva(c, w, h) {
  c.lineCap = 'round';
  for (const [x0, y0, x1, y1] of [[0.06, 0.86, 0.66, 0.34], [0.94, 0.86, 0.34, 0.34], [0.16, 0.62, 0.90, 0.88], [0.84, 0.62, 0.10, 0.88], [0.30, 0.90, 0.56, 0.30]]) { c.strokeStyle = '#2A1A16'; c.lineWidth = h * 0.17; c.beginPath(); c.moveTo(x0 * w, y0 * h); c.lineTo(x1 * w, y1 * h); c.stroke(); c.strokeStyle = '#8A4A26'; c.lineWidth = h * 0.05; c.beginPath(); c.moveTo(x0 * w, y0 * h - h * 0.04); c.lineTo(x1 * w, y1 * h - h * 0.04); c.stroke(); c.fillStyle = '#E8A458'; c.beginPath(); c.arc(x0 * w, y0 * h, h * 0.07, 0, 2 * PI); c.fill(); }
}
function nuotioTulet(x, z, t, koko = 1.8) {
  if (I.nuotio) return I.nuotio(x, 0, z, 1, t, { koko });
  return [[-0.45, 0.02, 1.5], [0.05, 0.04, 2.3], [0.55, 0.01, 1.4]].map(([dx, y, hh], i) => I.liekki('selka_nuotio' + i, x + dx, 0.25 + y, z - 0.02 * i, hh, t)).concat({ l: 'kuva', kuva: kuva('selka_halot', 400, 200, halotKuva), x, y: -0.05, z: z - 0.1, w: 2.4, h: 0.9, omavalo: 0.7, sumuK: 0 });
}
// kultainen valo: tason oma väri lämpenee (g 0..1)
const kullata = (tasot, g) => (g < 0.01 ? tasot : [tasot].flat(9).filter(Boolean).map((q) => (q.l === 'kuva' && !q.lisaava) || q.l === 'maa' || q.l === 'leima' ? { ...q, savy: (q.savy || [1, 1, 1]).map((v, i) => v * [1 + 1.15 * g, 1 + 0.55 * g, 1 - 0.62 * g][i]) } : q));
// kylä ruudulle: um = ruudun yksikköä metriä kohti (etäisyys sen mukaan, todellinen koko), pxC = rivin keskikohta
function kylaRannassa(kam, t, um, pxC, roihu) {
  const d = 1 / (kam.f * um), Z = kam.z + d, cx = ruutu(kam, d, pxC, 0)[0], X = (x) => cx + (x - KMID) / KM, Y = (y) => (VR - y) / KM, nx = X(2420);
  const ranta = { l: 'leima', kuva: kuva('selka_ranta', 1024, 512, rantaKuva), z: 81, x: cx + 0.5, pz: Z + 2, w: 64, d: 12 };
  const puut = [[-26.5, -0.5, 8.6], [-24.8, -1, 4.6], [27.4, -0.5, 7.6], [-25, 5, 5.0], [-28.8, 3, 4.2], [28.6, 5, 5.4], [30.2, 1, 7.0], [-30.8, 8, 4.8]].map(([a, dz, hh], i) => kuusiTaso(40 + i, cx + a, -0.1, Z + dz, hh, { savy: [0.55, 0.66, 0.92] }));
  const takametsa = Array.from({ length: 30 }, (_, i) => { const puoli = i % 2 ? 1 : -1, a = puoli * (18.5 + 1.35 * Math.floor(i / 2) + 0.9 * hash1(i * 3)); return kuusiTaso(80 + (i % 9), cx + a, -0.1, Z + 3 + 2 * hash1(i * 7), 4.2 + 3.6 * hash1(i * 11), { savy: [0.42, 0.52, 0.82] }); });   // metsä liittää rinteen rantametsään
  const sivumetsa = [[-24, 0.4, 10.5], [-21.5, 0.6, 7.5], [-19.6, 0.8, 8.6], [-27, 0.5, 7.0], [21.8, 0.6, 8.0], [23.8, 0.4, 11.0], [26, 0.7, 8.4], [33, 2, 7.6], [-34, 2, 6.8]].map(([a, dz, hh], i) => kuusiTaso(60 + i, cx + a, -0.1, Z + dz, hh, { savy: [0.50, 0.60, 0.88] }));
  const kinokset = [[-17, 9, 0.7], [-6.5, 6, 0.45], [3.5, 8, 0.55], [14, 7, 0.6], [24, 10, 0.8]].map(([a, ww, hh], i) => I.kinosTaso(11 + i, cx + a, -0.12, Z - 0.3 - i * 0.01, ww, hh, { savy: [0.82, 0.88, 1.0] }));
  const talot = { l: 'kuva', kuva: kuva('selka_kyla', 4096, 904, kylaKuva), x: cx, y: Y(KY1), z: Z, w: (KX1 - KX0) / KM, h: (KY1 - KY0) / KM, sumuK: 0.15, omavalo: 0.45 };
  const valot = [];
  for (let i = 0; i < 9; i++) { const u = (i + 0.5) / 9, x = X(1085 + 360 * u), y = Y(614 + 10 * Math.sin(u * PI * 3) ** 2), m = 0.85 + 0.15 * Math.sin(t * 3.1 + i * 2.2); valot.push({ l: 'kehra', x, y, z: Z - 0.05, r: 0.34, v: [1.0 * m, 0.68 * m, 0.26 * m, 0.55 * m], pot: 2.0 }, { l: 'kehra', x, y, z: Z - 0.06, r: 0.11, v: [3.0 * m, 2.4 * m, 1.3 * m, m], pot: 0.7 }); }
  valot.push({ l: 'kehra', x: X(1165), y: Y(690), z: Z - 0.07, r: 2.0, v: [...ker(LAMPPU, 0.30), 0.30], pot: 2.2 });
  // nuotion kajo kylän oikeassa päässä: hehku, pieni liekki ja nousevat kipinät (ei ihmisiä)
  const lep = 0.88 + 0.12 * Math.sin(t * 9.3) * Math.sin(t * 4.1 + 1);
  const rd = roihu === undefined ? -1 : t - roihu, fl = rd < -0.15 ? 0 : smooth(-0.15, 0.08, rd) * Math.exp(-Math.max(0, rd) / 0.9);   // nuotio leimahtaa kerran
  valot.push({ l: 'kehra', x: nx, y: 0.8 + 0.8 * fl, z: Z - 0.05, r: 3.6 + 2.6 * fl, ry: 2.2 + 1.6 * fl, v: [0.55 * lep + 0.9 * fl, 0.26 * lep + 0.45 * fl, 0.08 * lep + 0.12 * fl, 0.45 * lep + 0.4 * fl], pot: 2.2 }, nuotioTulet(nx, Z - 0.4, t, 1.8 + 1.9 * fl));
  if (rd >= 0 && rd < 3.2) for (let i = 0; i < 90; i++) { const h1 = hash1(i * 5 + 3), h2 = hash1(i * 9 + 4), elo = 1.3 + 1.9 * h2, f = 1 - rd / elo; if (f <= 0) continue; const nou = (2.5 + 6.5 * h1) * (1 - Math.exp(-rd / 0.55)) - 0.35 * rd * rd;
    for (let j = 0; j < 3; j++) { const g = f * (1 - j / 3.5); valot.push({ l: 'kehra', x: nx + (hash1(i * 13) - 0.5) * 5.5 * (1 - Math.exp(-rd / 0.7)), y: 0.8 + nou - j * 0.22 * Math.exp(-rd), z: Z - 0.14, r: 0.13 - 0.025 * j, v: [3.2 * g, 1.9 * g, 0.55 * g, g], pot: 0.8 }); } }
  for (let i = 0; i < 16; i++) { const elo = 1.6 + hash1(i * 3 + 1), u = ((t + hash1(i * 7) * elo) % elo) / elo, g = (1 - u) * Math.min(1, u * 8); valot.push({ l: 'kehra', x: nx + (hash1(i * 5 + 2) - 0.5) * 1.6 + 0.7 * u * Math.sin(i + u * 4), y: 0.8 + u * (2.5 + 3 * hash1(i * 11)), z: Z - 0.13, r: 0.10, v: [3.0 * g, 1.8 * g, 0.5 * g, g], pot: 0.8 }); }
  return { tasot: [ranta, takametsa, sivumetsa, puut, talot, kinokset, valot], d, Z, cx, nx, laikka: valolaikka(nx, Z - 0.5, 7, 4, 90, ker(LAMPPU, 1.0), 0.40) };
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
function selkaMaailma(S, t, tr, kam, o) {   // o.talo (kylä) annettuna luodot pois, etteivät ne peitä rantaa
  const m = matkaA(S), val = o.V || V;
  // saappaan jäljet hänen takanaan
  const jalki = !o.pov && askeleet(S, t, 16, aika('T_kertaus') - 0.05).filter((q) => !o.jono || q.x > o.jono).map((q) => jaljetPolku([[q.x - 0.05, q.z], [q.x + 0.30, q.z]], { vali: 0.6, alku: 0.1, lev: 0, z: 76, alfa: o.jono ? 0.95 : 0.5, w: o.jono ? 0.55 : undefined, d: o.jono ? 0.36 : undefined }));
  // lumipöly askelista (T_kaari alkaen) ja halkeamat jäässä askelten kohdalla (basson askelista alkaen; ei renkaita, E16)
  const poly = [], vare = [];
  for (const q of askeleet(S, t, 14, aika('T_kertaus') - 0.05)) {
    const d0 = t - q.t, voima = askelVoima(S, q.t), elo = 1.0 + 0.35 * voima;   // lumikaari: hiutaleita lentää askeleesta taakse kaaressa
    if (!o.pov && d0 >= 0 && d0 < elo) for (let i = 0; i < 26; i++) { const h1 = hash1(q.n * 31 + i), h2 = hash1(q.n * 17 + i * 5), vy = (1.0 + 2.2 * h1) * voima, y = vy * d0 - 2.6 * d0 * d0; if (y < 0) continue; const f = (1 - d0 / elo) * Math.min(1, d0 / 0.05); poly.push({ l: 'kehra', x: q.x - 0.05 - 0.30 * hash1(q.n * 13 + i * 3) - (0.1 + 0.9 * h2) * d0, y: 0.02 + y, z: q.z - 0.06, r: (0.012 + 0.015 * h2) * (0.6 + 0.55 * voima), v: [0.95 * f, 1.0 * f, 1.15 * f, 0.9 * f], pot: 0.8 }); }
    const d = t - q.t; if (!o.pov && q.t >= aika('T_basso_askeltaa') - 0.05 && d >= 0) { const s = (1.2 + 0.9 * hash1(q.n * 7 + 1)) * Math.min(1, 0.3 + d / 0.10); vare.push({ l: 'leima', kuva: kuva('selka_sarot' + (q.n % 4), 512, 512, saroKuva(q.n % 4)), z: 78 - 0.001 * (q.n % 50), x: q.x + 0.05, pz: q.z, w: s, d: s * 0.8, alfa: 0.8 * Math.min(1, d / 0.05) * (1 - smooth(4.5, 6.5, d)) }); }   // E16: jäähän ei tule renkaita, vaan halkeamia, jotka jäävät
  }
  const g = o.kulta || 0;
  return maailma(val, MAA, [ylataivas(val, kam), kullata(jaatasot(kam), 0.55 * g), kullata(rannat(), 0.5 * g), !o.talo && luodot(kam), o.kyla && kyla(kam, t, ...o.kyla), o.talo, !o.jono && !o.pov && ekaRailo(t), virta(S, t, kam), kuunJaa(kam, t, KUU_P[0]), !o.pov && m.x(t) < 34 && sula(t), kullata(jalki || [], g), vare, poly, o.kull, o.lisat], o.pisteet || []);
}
// askeleen lumen korkeus: kaari nousee ja laskee (T_kaari), lopun täydessä juoksussa nousee askel askeleelta lautaselle asti
function askelVoima(S, te) {
  const a = aika('T_kaari'), b = loppu('T_kaari'), c = aika('T_paisutus'), L = aika('lautanen_3');
  if (te >= a - 0.1 && te <= b) return 0.7 + 1.15 * smooth(a, a + 1.3, te) * (1 - smooth(a + 1.3, b, te));
  if (te >= c) return te < L ? 0.7 + 1.2 * clamp((te - c) / (L - c)) : 1.0;
  return 0.7;
}
// ensimmäisen askeleen halkeama: lähtee jalan alta T_kertaus, juoksee taakse sulaa kohti patarummun jyrähdyksen ajan, levenee sen jälkeen tummaksi
const EKA = [[3.2, 0.0], [2.4, 0.25], [1.6, 0.55], [0.8, 1.0], [0.0, 1.6], [-0.8, 2.4], [-1.6, 3.4], [-2.4, 4.6]];
const ekaKuva = (s) => (c, w, h) => { const R = rnd(207 + s * 5); c.lineCap = 'round'; c.lineJoin = 'round'; const ps = []; for (let i = 0; i <= 6; i++) ps.push([w * (0.03 + 0.94 * i / 6), h * (0.5 + (i === 0 || i === 6 ? 0 : 0.34 * (R() - 0.5)))]);
  const veto = (q, lw) => { for (const [v, dy, l] of [['rgba(226,240,255,0.85)', 0, lw + 14], ['rgba(6,14,44,1)', 0, lw * 1.25]]) { c.strokeStyle = v; c.lineWidth = l; c.beginPath(); q.forEach((p, i) => i ? c.lineTo(p[0], p[1] + dy) : c.moveTo(p[0], p[1] + dy)); c.stroke(); } };
  for (const i of [2, 4]) { const [x, y] = ps[i], k = R() < 0.5 ? -1 : 1; veto([[x, y], [x - 30 - 30 * R(), y + k * (50 + 30 * R())]], 9); } veto(ps, 30); };
function ekaRailo(t) {
  const a = aika('T_patarumpu'), b = loppu('T_patarumpu'), d = t - a; if (d < 0) return [];
  const u = 1 - Math.pow(1 - clamp(d / (b - a)), 1.7), lev = smooth(b, b + 6, t), N = EKA.length - 1, out = [];
  for (let i = 0; i < N; i++) { const q = clamp(u * N - i); if (q <= 0) break; const [x0, z0] = EKA[i], x1 = lerp(x0, EKA[i + 1][0], q), z1 = lerp(z0, EKA[i + 1][1], q), l = Math.hypot(x1 - x0, z1 - z0);
    const L = { l: 'leima', kuva: kuva('selka_eka' + (i % 3), 512, 256, ekaKuva(i % 3)), z: 77.4 - 0.001 * i, x: (x0 + x1) / 2, pz: (z0 + z1) / 2, w: l * 1.06, d: lerp(1.5, 2.6, lev), kier: Math.atan2(z1 - z0, x1 - x0) };
    out.push(L); }
  const s = 2.6 * Math.min(1, 0.4 + d / 0.12);
  out.push({ l: 'leima', kuva: kuva('selka_sarot0', 512, 512, saroKuva(0)), z: 77.3, x: 3.2, pz: 0.05, w: s, d: s * 0.8, alfa: Math.min(1, d / 0.03) });
  return out;
}
// ajolumi jään yli oikealle hänen rinnallaan: T_jatko -> T_vetaytyy (laskeutuu jäälle), nousee uudestaan T_paisutus
function virta(S, t, kam) {
  const j = aika('T_jatko'), b = aika('T_vetaytyy'), c = aika('T_paisutus'), L = aika('lautanen_3');
  const k1 = smooth(j - 0.1, j + 0.8, t) * (1 - smooth(b + 0.2, b + 2.2, t)), k2 = smooth(c, c + 0.9, t) * (1 - smooth(L + 2, L + 5.2, t)), k = Math.max(k1, k2);
  if (k < 0.01) return [];
  const siirto = matkaA(S).x(t) + 2.2 * t, W = 22, out = [];
  for (let i = 0; i < 300; i++) { const h1 = hash1(i * 3 + 2), h2 = hash1(i * 7 + 5), h3 = hash1(i * 11 + 1), x = kam.x - W / 2 + ((((h1 * W + siirto * (0.92 + 0.16 * h2) - kam.x) % W) + W) % W), z = -1.0 + 7.5 * h3 * h3,
      y = 0.02 + (0.03 + 0.55 * h2 * h2 + 0.07 * Math.sin(t * 3 + i)) * k, f = k * (0.45 + 0.55 * hash1(i * 13));
    out.push({ l: 'kehra', x, y: Math.max(0.01, y), z, r: 0.10 + 0.30 * h2 * h3 + 0.08, ry: 0.007 + 0.012 * h3, v: [0.92 * f, 0.97 * f, 1.12 * f, 0.8 * f], pot: 1.1 }); }
  for (let i = 0; i < 260; i++) { const h1 = hash1(i * 17 + 9), h2 = hash1(i * 19 + 4), h3 = hash1(i * 23 + 6), x = kam.x - W / 2 + ((((h1 * W + siirto * (0.95 + 0.2 * h2) - kam.x) % W) + W) % W), f = k * (0.5 + 0.5 * h3);
    out.push({ l: 'kehra', x, y: 0.05 + 1.7 * h2 * h2 * k + 0.08 * Math.sin(t * 4 + i * 1.7), z: -0.3 + 6.5 * h3, r: 0.030 + 0.030 * h3, ry: 0.009 + 0.006 * h2, v: [0.95 * f, 1.0 * f, 1.15 * f, 0.9 * f], pot: 0.9 }); }
  return [I.ajolumi(kam.x, -1.5, 7, siirto, 0.4 * k, { z: 76.8 }), out];
}
// halkeamat jäässä askeleen kohdalla: ohuet haarautuvat säröt, vaalea viiva ja tumma reuna (ei renkaita, E16)
const saroKuva = (s) => (c, w, h) => { const R = rnd(71 + s * 13); c.translate(w / 2, h / 2); c.lineCap = 'round'; c.lineJoin = 'round'; const haara = (x, y, a, L, lw) => { const ps = [[x, y]]; let px = x, py = y; const n = 3 + Math.floor(3 * R()); for (let i = 0; i < n; i++) { a += (R() - 0.5) * 0.9; px += Math.cos(a) * L / n; py += Math.sin(a) * L / n; ps.push([px, py]); if (lw > 2.5 && R() < 0.45) haara(px, py, a + (R() < 0.5 ? 1 : -1) * (0.5 + 0.5 * R()), L * 0.35, 2); } for (const [v, dx, l] of [['rgba(16,36,90,0.55)', 1.5, lw + 1], ['rgba(234,243,255,0.95)', 0, lw]]) { c.strokeStyle = v; c.lineWidth = l; c.beginPath(); ps.forEach((p, i) => i ? c.lineTo(p[0] + dx, p[1] + dx) : c.moveTo(p[0] + dx, p[1] + dx)); c.stroke(); } }; const k = 5 + Math.floor(2 * R()); for (let i = 0; i < k; i++) haara(0, 0, 2 * PI * (i + 0.6 * R()) / k, w * (0.22 + 0.24 * R()), 3.2); };
const railoKuva = (s) => (c, w, h) => { const R = rnd(131 + s * 7); c.lineCap = 'round'; c.lineJoin = 'round'; const ps = []; for (let i = 0; i <= 14; i++) ps.push([w * (0.01 + 0.07 * i), h * (0.5 + (i === 0 || i === 14 ? 0 : 0.32 * (R() - 0.5)))]); const veto = (q, lw) => { for (const [v, dy, l] of [['rgba(240,247,255,0.9)', 9, lw], ['rgba(18,36,86,0.95)', 0, lw * 1.5]]) { c.strokeStyle = v; c.lineWidth = l; c.beginPath(); q.forEach((p, i) => i ? c.lineTo(p[0], p[1] + dy) : c.moveTo(p[0], p[1] + dy)); c.stroke(); } }; veto(ps, 9); for (let i = 2; i < 13; i += 3) { const [x, y] = ps[i], k = R() < 0.5 ? -1 : 1; veto([[x, y], [x - 40 - 40 * R(), y + k * (35 + 25 * R())], [x - 110 - 50 * R(), y + k * (60 + 40 * R())]], 4); } };
// hengityshuuru juostessa: puuskat suusta, jäävät jälkeen
function puuskat(S, t, suu, o = {}) {
  if (!suu) return []; const out = [], vali = o.vali ?? 0.66, ke = 1.1, m = o.v ?? 4;
  for (let i = Math.floor((t - ke) / vali); i <= t / vali; i++) { const d = t - i * vali; if (d < 0 || d > ke) continue; const u = d / ke, r = 0.022 + 0.085 * Math.sqrt(u), a = 0.30 * Math.min(1, d / 0.1) * (1 - u) ** 1.4; out.push({ l: 'kehra', x: suu[0] + 0.13 + 0.16 * u - m * d * 0.30, y: suu[1] - 0.04 - 0.24 * u, z: suu[2] - 0.04, r, ry: r * 0.72, v: [0.66, 0.73, 0.90, a], pot: 1.5, lisa: 0.1 }); }
  return out;
}
const juoksuIlme = (ilo, ihme = 0, auki = 0) => sekoita(sekoita({ ...ILMEET.paatos, suuKaari: Math.min(0, ILMEET.paatos.suuKaari ?? 0), suuAukko: auki, katseX: 0.5, katseY: -0.1 }, { ...ILMEET.paatos, suuAukko: 0.42, suuKaari: 0.75, suuLeveys: 0.4, leukaAlas: 0.22, kulmaUlko: 0.35, kulmaKurtistus: 0, luomiAukko: 0.62, poskiJannitys: 0.5, alaluomiJannitys: 0.4, katseX: 0.5, katseY: -0.15 }, ilo), { ...ILMEET.ihmetys, katseY: -0.5, katseX: 0.45 }, ihme);
// juoksija A-jaksossa
function juoksija(S, t, tr, o = {}) {
  const m = matkaA(S), x = m.x(tr), v = m.v(tr), auki = 0.28 * smooth(aika('T_basso_askeltaa') - 0.2, aika('T_basso_askeltaa') + 0.8, tr);
  let a = liike(x, v, 0);
  const leuka = smooth(aika('T_kaari') - 0.1, aika('T_kaari') + 0.9, tr);
  a = { ...a, paa: a.paa - 5 * leuka, helmaTuuli: 0.9, ilme: juoksuIlme(0, 0, auki) };
  const k = hahmo(o.nimi || 'selka', tr, { x: m.x(t), asento: { ...a, helmaTuuli: 2.6 }, tuuli: -0.18, kuura: 0.36, iso: o.iso });
  return { k, x, v, a, xt: m.x(t) };
}
const VARJO = (k) => varjot(k.tasot, { dx: 1.15, dz: -0.55, k: 0.36, z: 77, peh: [0.3, 0.8, 0.14] });
const hahmoPiste = (x) => piste(x + 0.9, 1.6, -1.3, lin('#BCD6FF'), 0.55, 1.6);

// A1: laaja sivukuva, sula ja joutsenet jäävät taakse, valorivi kasvaa (T_kaari)
function o11A(S, t, tr, o) {
  const h = juoksija(S, t, tr), u = smoother(o.t0 - 0.2, o.t0 + 5.5, t), lahi = smooth(aika('T_kaari') - 1, S.cue('aksentti_A_043').aika + 0.3, t);
  const a = aika('T_patarumpu'), kx = lerp(4.0, h.xt + lerp(0.2, 1.7, u), smoother(a + 0.7, a + 3.8, t));   // kamera lähtee perään vasta, kun halkeama on juossut
  const kam = { x: kx, y: lerp(1.55, 1.30, lahi), z: lerp(-6.8, -5.1, lahi), f: 0.37, sy: 0.02, kohd: lerp(6.8, 5.1, lahi), aukko: 3 };
  const g = smoother(aika('T_kaari') - 0.15, aika('T_kaari') + 2.4, t);
  return { maailma: selkaMaailma(S, t, tr, kam, { kyla: [0.90, lerp(0.8, 1.7, g), lerp(0.85, 1.1, g)], kull: [VARJO(h.k), h.k.tasot], lisat: puuskat(S, t, h.k.suu, { v: h.v }), pisteet: [hahmoPiste(h.xt)] }), kam };
}
// A2: A43 – vauhti kiihtyy, lähikuva sivulta; kädet pumppaavat, huivi ja tukka liehuvat, kuu kulkee jäässä mukana
function o11A2(S, t, tr, o) {
  const h = juoksija(S, t, tr, { nimi: 'selkaL', iso: { k: 1.6, x: 0.08, y: 1.30 } }), u = smoother(o.t0, aika('T_basso_askeltaa'), t);
  const kam = { x: h.xt + lerp(0.50, 0.24, u), y: lerp(1.42, 1.46, u), z: lerp(-2.15, -1.92, u), f: 0.37, sy: 0.0, kohd: lerp(2.15, 1.92, u), aukko: 7 };
  return { maailma: selkaMaailma(S, t, tr, kam, { kyla: [0.85, 1.9], kull: h.k.tasot, lisat: puuskat(S, t, h.k.suu, { v: h.v, vali: 0.55 }), pisteet: [piste(h.xt + 0.8, 1.9, -0.8, lin('#BCD6FF'), 0.65, 0.9), piste(h.xt - 0.9, 1.7, 0.5, lin('#9FC0FF'), 0.6, 0.8)] }), kam };
}
// A3: basso askeltaa – laaja sivukuva, jokaisesta askeleesta halkeamia jäähän
function o11A3(S, t, tr, o) {
  const h = juoksija(S, t, tr), u = smooth(o.t0 - 0.3, aika('T_vetaytyy') + 0.3, t);
  const kam = { x: h.xt + lerp(1.2, 1.9, u), y: lerp(2.15, 2.05, u), z: lerp(-7.6, -7.0, u), f: 0.37, sy: 0.08, kohd: 7.2, aukko: 3 };
  return { maailma: selkaMaailma(S, t, tr, kam, { kyla: [0.75, lerp(2.0, 2.9, u)], kull: [VARJO(h.k), h.k.tasot], lisat: puuskat(S, t, h.k.suu, { v: h.v }), pisteet: [hahmoPiste(h.xt)] }), kam };
}
// B: hänen silmillään – kylä jäältä suoraan edestä, talorivi kasvaa hitaasti (häntä ei näy, ei jälkiä edessä)
function o11B(S, t, tr, o) {
  const c = aika('T_paisutus'), u = smooth(o.t0 - 0.2, c, t), x0 = matkaA(S).x(o.t0);
  const kam = { x: x0 + 2.0, y: 1.66, z: lerp(-6.0, -4.2, u), f: 0.37, sy: 0.02, kohd: 40, aukko: 1.2 };
  const K = kylaRannassa(kam, t, lerp(0.040, 0.052, u), 0.04);
  const huurut = [];
  for (const [alku, sx] of [[o.t0 + 0.55, 0.10], [o.t0 + 2.7, -0.08]]) { const d = t - alku; if (d < 0 || d > 1.5) continue; const g = Math.min(1, d / 0.2) * (1 - d / 1.5);
    for (let i = 0; i < 16; i++) { const h1 = hash1(i * 3 + 1), h2 = hash1(i * 7 + 2), [x, y] = ruutu(kam, 1.6, sx + (h1 - 0.5) * (0.25 + 0.5 * d) + 0.08 * d, -1.02 + (0.20 + 0.40 * h2) * (1 - Math.exp(-d / 0.5)) + 0.06 * d);
      huurut.push({ l: 'kehra', x, y, z: kam.z + 1.6, r: (0.07 + 0.09 * h2) * (1 + d) * kam.f * 1.6, v: [0.72, 0.79, 0.95, 0.20 * g], pot: 1.5, lisa: 0.1 }); } }
  return { maailma: selkaMaailma(S, t, tr, kam, { pov: true, talo: [K.tasot, K.laikka], lisat: huurut }), kam };
}
// C: täysi juoksu; kylä lähenee, nuotion kajon kohdalta nousee paksu kultainen vana. Lautasella se puhkeaa ja kuva leikkaa laajaan:
// kylä jäältä suoraan edestä, hän pienenä etualalla vasemmalla; kipinät ja kultainen valo viipyvät 11E:hen asti
function o11C(S, t, tr, o) {
  const m = matkaA(S), x = m.x(tr), v = m.v(tr), xt = m.x(t), L = aika('lautanen_3'), E = aika('laajennus_laskee'), nousu = 0.75, d = t - L, laaja = d >= 0;
  const ylos = smooth(L - nousu - 0.1, L - 0.15, tr);
  const A = S.cue('aksentti_A_044').aika, ilo = smooth(A - 0.05, A + 0.45, tr), nos = smoother(A - 0.4, A + 0.08, tr) * (1 - smoother(A + 3.9, A + 4.8, tr));
  let a = liike(x, v, ilo); a = { ...a, paa: a.paa - 27 * ylos, kaula: a.kaula - 11 * ylos, helmaTuuli: 0.9, ilme: juoksuIlme(ilo, ylos * (1 - ilo), 0.2) };
  if (nos > 0) a = sekoitaAsento(a, { ...a, vE: [158, 0, 0], vT: [202, 0, 0], kE: 1, kT: 1, olat: 1, s1: 1, s2: 1 }, nos);   // molemmat nyrkit suorina pään yläpuolelle
  const val = smooth(L - nousu, L, t) * (0.75 + 0.45 * Math.exp(-Math.max(0, d) / 2.5));
  const k = hahmo('selka', tr, { x: xt, asento: a, tuuli: -0.9, kuura: 0.36, kulta: val * 0.5 });
  const u = smoother(o.t0 - 0.2, L, t), w = smoother(L, E + 1, t);
  const kam = laaja ? { x: xt + lerp(3.75, 1.3, smoother(L + 2.5, aika('laajennus_trioli') + 0.3, t)), y: 2.2, z: lerp(-9.2, -8.6, w), f: 0.37, sy: 0.0, kohd: 9.0, aukko: 1.5 } : { x: xt + 1.45, y: 1.30, z: -5.1, f: 0.37, sy: 0.0, kohd: 5.1, aukko: 3 };
  const um = laaja ? lerp(0.060, 0.055, w) : lerp(0.043, 0.052, u), pxC = laaja ? -0.06 : lerp(0.55, 0.30, u);
  const K = kylaRannassa(kam, t, um, pxC, S.cue('aksentti_A_045').aika);
  // vana nousee kajon kohdalta, puhkeaa lautasella (raketti), kipinät leijuvat ja sammuvat laskussa
  const vana = [];
  if (d > -nousu) {
    const D = K.d + 6, U = kam.f * D, nx = pxC + (K.nx - K.cx) * um, p0 = [nx, (0.8 - kam.y) * um], p1 = [nx - 0.30, 0.56], e = (q) => 1 - (1 - q) * (1 - q), q1 = clamp(1 + d / nousu);
    const P1 = (q) => ruutu(kam, D, lerp(p0[0], p1[0], e(q)), lerp(p0[1], p1[1], e(q)));
    const hiipuva = 1 - smooth(0, 0.14, d);
    if (hiipuva > 0) for (let i = 0; i < 46; i++) { const q = q1 - i * 0.012; if (q <= 0) break; const f = (1 - i / 46) * hiipuva, [wx, wy] = P1(q); vana.push({ l: 'kehra', x: wx + Math.sin(i * 2.7 + t * 19) * 0.003 * (i / 20) * U, y: wy, z: kam.z + D, r: (0.012 + 0.030 * f) * U, v: [2.8 * f, 1.85 * f, 0.55 * f, f], pot: 1.3 }); }
    const [hx, hy] = P1(q1);
    if (d < 0) vana.push({ l: 'kehra', x: hx, y: hy, z: kam.z + D - 0.1, r: 0.11 * U, v: [1.4, 0.95, 0.30, 0.6], pot: 2.2 }, { l: 'kehra', x: hx, y: hy, z: kam.z + D - 0.2, r: 0.030 * U, v: [4.0, 3.2, 1.6, 1], pot: 0.8 });
    else {
      vana.push(raketti('selka_iso', hx, hy, kam.z + D - 0.3, 0.52 * U, d, KULTA, { n: 90, siemen: 6 }));
      const R = rnd(63), sam = 1 - smooth(E - 2.5, E + 0.3, t);
      for (let i = 0; i < 56; i++) { const an = 2 * PI * R(), sade = 0.12 + 0.40 * Math.sqrt(R()), syt = 0.3 + 6.5 * R(), elo = 4 + 8 * R(), q = d - syt; if (q <= 0 || q >= elo) continue;
        const f = Math.min(1, q / 0.4) * (1 - q / elo) * sam, tw = 0.7 + 0.3 * Math.sin(t * 13 + i * 2.3);
        for (let j = 0; j < 5; j++) { const s = Math.max(0, q - j * 0.12), [wx, wy] = ruutu(kam, D, p1[0] + Math.cos(an) * sade * (1 + 0.04 * s), p1[1] + Math.sin(an) * sade * 0.6 - 0.035 * s), g = f * tw * (1 - j / 5); vana.push({ l: 'kehra', x: wx, y: wy, z: kam.z + D - 0.4, r: (0.0085 - 0.0010 * j) * U, v: [2.4 * g, 1.6 * g, 0.5 * g, g], pot: 0.9 }); } }
    }
  }
  if (laaja) vana.push(kipinaSade(t, kam, K.d - 1, pxC));
  // hänen yksinäinen jälkijononsa halkeamineen tulee kaukaa vasemmalta jään yli
  const jono = [], X0 = m.x(L);
  if (laaja) { const ps = [[X0 - 22, 40], [X0 - 10, 20], [X0 - 2.5, 7], [X0 + 0.3, 2], [X0 + 2.0, 0]];
    jono.push(jaljetPolku(ps, { vali: 0.75, lev: 0.16, w: 0.55, d: 0.36, z: 76.5, alfa: 0.95 }));
    // tumma haarautuva halkeama jonoa pitkin: kaukaa hänen kintereilleen asti, vain kulkijan takana
    const railo = (x, z, len, kier, i) => jono.push({ l: 'leima', kuva: kuva('selka_railo' + (i % 3), 1024, 256, railoKuva(i % 3)), z: 77.5, x, pz: z, w: len * 1.06, d: 1.3, kier, alfa: 0.9 });
    for (let i = 0; i + 1 < ps.length; i++) { const [x0, z0] = ps[i], [x1, z1] = ps[i + 1], l = Math.hypot(x1 - x0, z1 - z0), n = Math.ceil(l / 3.5); for (let j = 0; j < n; j++) { const q = (j + 0.5) / n; railo(lerp(x0, x1, q), lerp(z0, z1, q) + 0.1, l / n, Math.atan2(z1 - z0, x1 - x0), i + j); } }
    for (let x = X0 + 2.0, i = 0; x + 3.0 < xt - 0.6; x += 3.0, i++) railo(x + 1.5, 0.05, 3.0, 0, i); }
  const g = clamp(0.55 * val * (laaja ? 1 : 0));
  return { maailma: selkaMaailma(S, t, tr, kam, { V: valaiseV(V, KULTA, 0.45 * val), kulta: g, jono: laaja ? X0 + 2.0 : 0, talo: [vana, kullata(K.tasot, 0.8 * g), K.laikka, kullata(jono, g)], kull: [VARJO(k), k.tasot], lisat: puuskat(S, t, k.suu, { v }), pisteet: [hahmoPiste(xt)] }), kam };
}

// kipinät varisevat kylän ylle hienona pölynä (laajennus -> laajennus_laskee) ja trioliäänillä kolme suurempaa ryhmää
function kipinaSade(t, kam, D, pxC) {
  const a = aika('laajennus'), b = aika('laajennus_laskee'), T = aika('laajennus_trioli'), loppuu = 1 - smooth(b - 0.6, b + 0.1, t), out = [], U = kam.f * D;
  if (t < a || loppuu <= 0) return out;
  const piste2 = (px, py, r, g) => { const [x, y] = ruutu(kam, D, px, py); out.push({ l: 'kehra', x, y, z: kam.z + D, r: r * U, v: [2.6 * g, 1.75 * g, 0.55 * g, Math.min(1, g)], pot: 0.9 }); };
  const R = rnd(117);
  for (let i = 0; i < 620; i++) { const px = pxC + (R() - 0.5) * 2.6, y0 = 0.16 + 0.56 * R(), tb = a + 6.5 * R() * R(), v = 0.045 + 0.04 * R(), tw = R() * 6.3, d = t - tb, py = y0 - v * d;
    if (d < 0 || py < -0.06) continue; const g = loppuu * Math.min(1, d / 0.3) * (0.55 + 0.45 * Math.sin(t * 7 + tw)) * clamp((py + 0.06) / 0.1);
    piste2(px + 0.012 * Math.sin(t * 1.1 + tw), py, 0.0030 + 0.0022 * R(), 0.85 * g); }
  [[-0.62, 0.52], [0.04, 0.60], [0.66, 0.50]].forEach(([cx, cy], n) => { const d = t - (T + n * 0.43); if (d < 0) return; const Q = rnd(201 + n * 9), lev = 1 - Math.exp(-d / 0.35);
    for (let i = 0; i < 70; i++) { const an = 2 * PI * Q(), s = 0.05 + 0.22 * Math.sqrt(Q()), elo = 3.2 + 3 * Q(), v = 0.040 + 0.03 * Q(); if (d > elo) continue; const f = loppuu * Math.min(1, d / 0.05) * (1 - d / elo) * (0.75 + 0.25 * Math.sin(t * 13 + i));
      for (let j = 0; j < 4; j++) { const e = Math.max(0, d - j * 0.14); piste2(pxC + cx + Math.cos(an) * s * (0.4 + 0.6 * lev) * 1.2, cy + Math.sin(an) * s * (0.4 + 0.6 * lev) * 0.7 - v * e, 0.0072 - 0.0012 * j, 1.5 * f * (1 - j / 5)); } }
    const h = Math.exp(-d / 0.5) * Math.min(1, d / 0.05) * loppuu; if (h > 0.01) { const [x, y] = ruutu(kam, D, pxC + cx, cy); out.push({ l: 'kehra', x, y, z: kam.z + D + 0.1, r: 0.30 * U, v: [0.45 * h, 0.28 * h, 0.08 * h, 0.3 * h], pot: 2.2 }); } });
  return out;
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
];
