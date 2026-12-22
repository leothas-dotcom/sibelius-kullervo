// paikat/harju.js – HARJU: lumipeitteinen harjutie järven yllä, kaksi vanhaa mäntyä laella, vastarannalla juhlatalo (oikea) ja pimeä mökki (vasen). Kohtaukset 2–6.
// Yksi maailma (harjuMaailma): tie z = 0, penger tien takana, rinne männikköineen, jää y = -6, vastaranta. Kuvat eroavat vain valolla, kameralla, hahmolla ja lisillä.
// Koekuvat: valot ja asennot kohtauksen tilasta (käsikirjoitus v21); ei liikettä.
import * as I from '../ilta.js';
import { maaY } from '../maailmat.js';
const { kuva, lin, ker, M, VALO, LAMPPU, KULTA, taivas, vaaraTaso, mantyTaso, kuusiTaso, maaTaso, varjo, valolaikka, mokki, juhlataloTaso, ulkotuli, kullervo, huuru, lumisade, maailma, piste, raketti, raketinValo, valaiseV, sekoitaV, ASENNOT, TOIMINNOT, ILMEET, sekoita, rnd } = I;
const { lg, rg, al, sek, kaari, polku, lumipallo } = M, PI = Math.PI;

const MAA = { y0: 0, kaar: 0, kumpu: 0.07, zk: 0 };
export const tieY = (x, z = 0) => maaY(x, z, MAA);
const JARVI = -6, JUHLA = { x: 44, z: 100, w: 14 }, MOKKIP = { x: -43, z: 96, w: 11 };

// ------------------------------------------------------------------ maalaukset
// tien pinta ylhäältä: rect [x0,z0,x1,z1]; ajourat (kaksi paria) kulkevat x-suunnassa
function tie(c, w, h, rect) {
  const [x0, z0, x1, z1] = rect, X = (x) => (x - x0) / (x1 - x0) * w, Z = (z) => h * (1 - (z - z0) / (z1 - z0)), mz = h / (z1 - z0), R = rnd(61);
  M.maa(c, w, h, { siemen: 17 });
  for (const [z, lev, a] of [[0.0, 0.17, 0.62], [-0.95, 0.19, 0.55], [-2.3, 0.16, 0.35], [0.75, 0.12, 0.30]]) {
    for (const [dz, vari, al_, lw] of [[0, '#7F97C6', a, lev], [lev * 0.62, '#FFFFFF', a * 1.1, lev * 0.30], [-lev * 0.55, '#5E78AE', a * 0.7, lev * 0.22]]) {
      c.strokeStyle = al(vari, al_); c.lineWidth = lw * mz; c.beginPath();
      for (let i = 0; i <= 220; i++) { const x = x0 + (x1 - x0) * i / 220, q = z + dz + 0.07 * Math.sin(x * 0.63 + z * 3) + 0.035 * Math.sin(x * 1.9 + z); if (i) c.lineTo(X(x), Z(q)); else c.moveTo(X(x), Z(q)); }
      c.stroke();
    }
  }
  for (let i = 0; i < 2600; i++) { const x = R() * w, y = R() * h, r = 1.5 + 4 * R() * R(); c.fillStyle = al(i % 3 ? '#FFFFFF' : '#7F97C6', 0.22 + 0.3 * R()); c.beginPath(); c.ellipse(x, y, r * 1.8, r * 0.8, 0, 0, 2 * PI); c.fill(); }
}
// tien takareunan lumipenger: aaltoileva harja, korsia ja pieniä lumipaakkuja
function penger(c, w, h) {
  const R = rnd(23), Y = (u) => h * (0.45 - 0.16 * Math.sin(u * 61) * Math.sin(u * 17 + 1) - 0.11 * Math.sin(u * 133 + 2) - 0.07 * Math.sin(u * 29)), ps = [[-20, h + 20]];
  for (let i = 0; i <= 500; i++) ps.push([w * i / 500, Y(i / 500)]); ps.push([w + 20, h + 20]);
  for (let i = 0; i < 260; i++) { const u = R(), x = u * w, y = Y(u) + h * 0.06, H = h * (0.14 + 0.28 * R() * R()); c.strokeStyle = al(R() < 0.5 ? '#3B3550' : '#6A5B62', 0.75); c.lineWidth = 2 + 1.6 * R(); for (let j = 0; j < 3; j++) { c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + (R() - 0.5) * H * 0.3, y - H * 0.7, x + (R() - 0.5) * H * 0.9, y - H * (0.6 + 0.4 * R())); c.stroke(); } }
  polku(c, ps); c.fillStyle = lg(c, 0, h * 0.2, 0, h, [[0, '#F6F9FF'], [0.22, '#E0E9F8'], [0.55, '#BCCBE8'], [1, '#C9D7F0']]); c.fill();
  c.save(); c.clip(); for (let i = 0; i < 320; i++) { const u = R(); c.fillStyle = al(i % 2 ? '#FFFFFF' : '#93A8D2', 0.20); c.beginPath(); c.ellipse(u * w, Y(u) + h * (0.08 + 0.4 * R()), w * (0.003 + 0.012 * R()), h * 0.05, 0.1, 0, 2 * PI); c.fill(); } c.restore();
}
// rinne järvelle: lumiaalto, jonka takaa pikkukuusia; alareuna häipyy jäähän
function rinne(c, w, h, o) {
  const R = rnd(o.s), Y = (u) => h * (0.40 + 0.20 * Math.sin(u * 9.2 + o.s) + 0.10 * Math.sin(u * 23 + o.s * 2) + 0.04 * Math.sin(u * 57)), ps = [[0, h]];
  for (let i = 0; i <= 200; i++) ps.push([w * i / 200, Y(i / 200)]); ps.push([w, h]);
  const kuusi = (u, H, dy) => { const x = u * w, y = Y(u) + dy, lv = H * 0.20; c.fillStyle = sek('#1D3350', '#3A557E', R()); for (let j = 0; j < 4; j++) { const q = j / 4; c.beginPath(); c.moveTo(x, y - H * (1 - q * 0.55)); c.lineTo(x + lv * (0.55 + q * 0.6), y - H * (0.55 - q * 0.58)); c.lineTo(x - lv * (0.55 + q * 0.6), y - H * (0.55 - q * 0.58)); c.fill(); } c.fillStyle = al('#EAF2FF', 0.75); c.beginPath(); c.moveTo(x, y - H); c.lineTo(x - lv * 0.55, y - H * 0.50); c.lineTo(x - lv * 0.05, y - H * 0.64); c.fill(); };
  for (let k = 0; k < 15; k++) { const u0 = R(), n = 3 + Math.floor(R() * 7); for (let i = 0; i < n; i++) kuusi(u0 + (R() - 0.5) * 0.04, h * (0.16 + 0.24 * R()), h * 0.04); }
  polku(c, ps); c.fillStyle = lg(c, 0, h * 0.15, 0, h, [[0, '#E2EBFA'], [0.45, '#B4C5E6'], [1, '#95ABD6']]); c.fill();
  c.save(); c.clip(); for (let i = 0; i < 90; i++) { const u = R(); c.fillStyle = al(i % 2 ? '#FFFFFF' : '#728ABC', 0.16); c.beginPath(); c.ellipse(u * w, Y(u) + h * (0.05 + 0.5 * R()), w * (0.008 + 0.03 * R()), h * 0.022, 0.08, 0, 2 * PI); c.fill(); } c.restore();
  for (let k = 0; k < 26; k++) { const u = R(); kuusi(u, h * (0.10 + 0.14 * R()), h * (0.12 + 0.35 * R())); }
}
// jää ylhäältä loivasti: ylhäällä (kaukana) ohuet, alhaalla leveämmät lumijuovat
function jaapinta(c, w, h) {
  const R = rnd(12); c.fillStyle = lg(c, 0, 0, 0, h, [[0, '#D6E2F6'], [0.10, '#A9BEE4'], [0.45, '#7F99CB'], [1, '#6F89BE']]); c.fillRect(0, 0, w, h);
  for (let i = 0; i < 900; i++) { const v = Math.pow(R(), 1.5), x = R() * w, y = v * h, r = w * (0.006 + 0.03 * v) * (0.4 + R()); c.save(); c.translate(x, y); c.scale(1, 0.045 + 0.07 * v); c.fillStyle = rg(c, 0, 0, 0, r, [[0, al(R() < 0.68 ? '#F2F7FF' : '#4D669C', 0.55)], [0.65, al('#C9D8F2', 0.20)], [1, al('#C9D8F2', 0)]]); c.beginPath(); c.arc(0, 0, r, 0, 2 * PI); c.fill(); c.restore(); }
}
// etualan männynrunko: kilpikaarna, lumi tuulen puolella
export function runko(c, w, h, o = {}) {
  const R = rnd(o.s ?? 3), X = (v) => w * (0.5 + 0.05 * Math.sin(v * 4 + (o.s ?? 3))), L = (v) => w * (0.20 + 0.04 * v * v + 0.10 * Math.max(0, v - 0.9) * 8 * Math.max(0, v - 0.9));
  const va = [], oi = []; for (let i = 0; i <= 40; i++) { const v = i / 40; va.push([X(v) - L(v), h * v]); oi.unshift([X(v) + L(v), h * v]); }
  polku(c, [...va, ...oi]); c.fillStyle = lg(c, w * 0.22, 0, w * 0.78, 0, [[0, '#8D7A78'], [0.3, '#5F4440'], [1, '#231C2C']]); c.fill(); c.save(); c.clip();
  for (let i = 0; i < 520; i++) { const v = R(), x = X(v) + (R() - 0.5) * 2 * L(v), y = h * v; c.strokeStyle = al(R() < 0.65 ? '#160F16' : '#C39A84', 0.5); c.lineWidth = w * (0.008 + 0.022 * R()); c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + (R() - 0.5) * w * 0.05, y + h * 0.012, x + (R() - 0.5) * w * 0.04, y + h * (0.014 + 0.03 * R())); c.stroke(); }
  for (let i = 0; i < 150; i++) { const v = R(), y = h * v; c.fillStyle = al('#E3ECFC', 0.85); c.beginPath(); c.ellipse(X(v) - L(v) + w * 0.03 * R(), y, w * (0.02 + 0.05 * R()), h * (0.008 + 0.014 * R()), 0, 0, 2 * PI); c.fill(); }
  c.restore();
}
const runkoTaso = (s, x, y, z, w, h, o = {}) => ({ l: 'kuva', kuva: kuva('runko' + s, 420, 2400, (c, a, b) => runko(c, a, b, { s })), x, y, z, w, h, til: 0.5, jaa: true, savy: o.savy ?? [0.55, 0.58, 0.75], kier: o.kier });
// lumen peittämä kivi istuimeksi
function kivi(c, w, h) {
  kaari(c, [[w * 0.06, h], [w * 0.1, h * 0.55], [w * 0.3, h * 0.32], [w * 0.7, h * 0.30], [w * 0.92, h * 0.6], [w * 0.95, h]]); c.fillStyle = lg(c, 0, h * 0.3, 0, h, [[0, '#6C7394'], [1, '#2B3152']]); c.fill();
  kaari(c, [[w * 0.07, h * 0.56], [w * 0.2, h * 0.24], [w * 0.5, h * 0.13], [w * 0.8, h * 0.24], [w * 0.93, h * 0.58], [w * 0.7, h * 0.45], [w * 0.45, h * 0.50], [w * 0.25, h * 0.46]]); c.fillStyle = lg(c, 0, h * 0.1, 0, h * 0.6, [[0, '#FAFCFF'], [1, '#A9BCE2']]); c.fill();
  lumipallo(c, w * 0.5, h * 0.99, w * 0.52, h * 0.09);
}
// pyörä ilman ajajaa: sama mittakaava kuin kullervon kuvassa (1,8 m = 1120 px); origo (keskiö maassa) kohdassa (600, 860)
const PK = { w: 1400, h: 900, ox: 600, oy: 860, u: 1120 / 7.5, pm: 1.8 / 1120 };
export function pyoraEhja(c) { I.piirraPyora(c, { x: PK.ox, y: PK.oy, korkeus: 1120, suunta: 1, vaihe: 0.2 }); }
const pyoraTaso = (nimi, piirto, x, y, z, o = {}) => ({ l: 'kuva', kuva: kuva(nimi, PK.w, PK.h, piirto), x: x + (PK.w / 2 - PK.ox) * PK.pm, y: y - (PK.h - PK.oy) * PK.pm, z, w: PK.w * PK.pm, h: PK.h * PK.pm, til: 0.35, jaa: true, kier: o.kier, kesk: [x - 0.43, y], omavalo: o.omavalo ?? 0.06, savy: o.savy });

// rikkinäinen pyörä: etuvanne taittunut kahtia, ketju poikki, lumi satulalla
function pyoraRikki(c) {
  const u = PK.u, P = (x, y) => [PK.ox + x * u, PK.oy - y * u];
  pyoraEhja(c);
  const [ex, ey] = P(2.64, 1.42);
  c.save(); c.globalCompositeOperation = 'destination-out'; c.beginPath(); c.arc(ex, ey, 1.56 * u, 0, 2 * PI); c.fill(); c.restore();
  const viiva = (ps, lw, v) => { c.strokeStyle = v; c.lineWidth = lw * u; c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath(); ps.forEach((p, i) => (i ? c.lineTo(...P(...p)) : c.moveTo(...P(...p)))); c.stroke(); };
  // taittunut vanne: kaksi puolikasta kulmassa, rengas irti toisesta
  const napa = [2.66, 1.30];
  const kaarre = (a, b, c1, c2, lw, v) => { c.strokeStyle = v; c.lineWidth = lw * u; c.lineCap = 'round'; c.beginPath(); c.moveTo(...P(...a)); c.bezierCurveTo(...P(...c1), ...P(...c2), ...P(...b)); c.stroke(); };
  for (const [p, q] of [[[1.75, 1.9], 0], [[2.3, 2.25], 0], [[1.6, 0.9], 0], [[3.3, 1.9], 0], [[3.75, 1.05], 0], [[2.2, 0.35], 0], [[3.0, 2.35], 0]]) viiva([napa, p], 0.025, '#9AA3BC');
  const osa = (lw, v) => { kaarre([1.62, 0.12], [2.55, 2.55], [0.95, 0.75], [1.15, 2.6], lw, v); kaarre([2.55, 2.55], [3.95, 0.35], [2.55, 1.6], [3.9, 1.75], lw, v); kaarre([1.62, 0.12], [3.0, 0.85], [2.1, 0.02], [2.55, 0.35], lw, v); };
  osa(0.25, '#14151F'); osa(0.075, '#B9C2D8');
  viiva([[3.95, 0.35], [4.2, 0.14], [4.05, 0.08]], 0.11, '#14151F');   // irti revennyt rengas
  // haarukka ja napa
  viiva([[2.18, 3.35], [2.38, 2.55], [2.66, 1.30]], 0.15, '#2C3A5E'); viiva([[2.18, 3.35], [2.38, 2.55], [2.66, 1.30]], 0.05, '#8FA2C8');
  c.fillStyle = '#C9D0E2'; c.beginPath(); c.arc(...P(...napa), 0.11 * u, 0, 2 * PI); c.fill();
  // katkennut ketju roikkuu eturattaalta lumeen
  const ketju = (ps) => { for (let i = 0; i + 1 < ps.length; i++) { const [a, b] = [ps[i], ps[i + 1]], L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.round(L / 0.085)); for (let j = 0; j < n; j++) { const x = a[0] + (b[0] - a[0]) * (j + 0.5) / n, y = a[1] + (b[1] - a[1]) * (j + 0.5) / n; c.save(); c.translate(...P(x, y)); c.rotate(-Math.atan2(b[1] - a[1], b[0] - a[0])); c.strokeStyle = '#1B1D29'; c.lineWidth = 0.035 * u; c.beginPath(); c.ellipse(0, 0, 0.055 * u, 0.034 * u, 0, 0, 2 * PI); c.stroke(); c.restore(); } } };
  ketju([[0.05, 0.72], [-0.12, 0.40], [-0.2, 0.12], [0.15, 0.05], [0.6, 0.08], [1.0, 0.04], [1.3, 0.09]]);
  // lumi satulalla, ohjaustangolla ja lokasuojalla
  for (const [x, y, rx, ry, k] of [[-0.62, 4.02, 0.50, 0.15, 0], [-0.82, 4.08, 0.22, 0.13, 0], [2.02, 4.72, 0.22, 0.10, 0.2], [-1.78, 2.95, 0.62, 0.12, 0], [0.9, 3.33, 0.35, 0.07, 0.05]]) lumipallo(c, ...P(x, y), rx * u, ry * u, k);
}
// ------------------------------------------------------------------ maailma
// T: { V, cx (kameran x), tiet (false = ei tasaista tietä), ranta, juhla:{x,z,w}, otava, kuu, kajo, tahdet, kull, lisat, pisteet, etu (false), laki (false), sade }
const RINTEEN = [ // [siemen, x, z, korkeus, maan y] – männyt rinteessä, ryhminä; aukot mökin ja juhlatalon näkymiin
  [1, -38, 17, 6.5, -4], [3, -35, 15, 5, -3.6], [2, -24.5, 8, 6.8, -2.6], [4, -22.4, 10, 5.4, -3], [5, -26.5, 13, 5, -3.6], [2, -15, 19, 6, -4.6], [1, -12.8, 16, 4.6, -4], [3, -8.5, 6.5, 4.4, -2.4], [4, -6.8, 8.5, 3.6, -2.8],
  [5, 7.5, 9, 4.8, -3], [2, 9.2, 12, 5.8, -3.6], [1, 12.5, 18, 4.6, -4.4], [3, 20, 7, 5.8, -2.4], [4, 22.3, 9.5, 4.8, -3], [5, 31, 17, 6, -4.2], [1, 33.5, 14, 4.6, -3.6], [2, 45, 12, 7, -3], [3, -47, 11, 7.5, -3] ];
export function harjuMaailma(T, t) {
  const V = T.V, cx = T.cx ?? 0, J = T.juhla ?? JUHLA;
  const tausta = [
    taivas(V, 140, JARVI, 92, { x: cx, kajo: T.kajo, otava: T.otava, kuu: T.kuu, tahdet: T.tahdet }),
    vaaraTaso('h_a', cx * 0.3, JARVI - 1, 130, 380, 40, { kerros: 0, siemen: 21, puut: 0.045, jyrkka: 0.34 }),
    vaaraTaso('h_b', 8, JARVI - 0.6, 116, 330, 22, { kerros: 1, siemen: 4, puut: 0.13, jyrkka: 0.24, taajuus: 1.2 }),
    vaaraTaso('h_c', -5, JARVI - 0.5, 104, 300, 9.5, { kerros: 2, siemen: 9, puut: 0.45, jyrkka: 0.10, taajuus: 2.0, sumuK: 0.75 }),
    { l: 'kuva', kuva: kuva('jaapinta', 4096, 1024, jaapinta), x: cx, y: JARVI - 26, z: 99.6, w: 330, h: 26, sumuK: 0.45 },
  ];
  const vastaranta = [
    mokki(MOKKIP.x, JARVI + 0.2, MOKKIP.z, { w: MOKKIP.w, savy: [0.75, 0.78, 0.95] }),
    [[-52, 4.5, 2], [-33.5, 5.5, 3], [-30, 3.8, 1], [J.x - J.w * 0.9, 5, 4], [J.x + J.w * 0.85, 6, 2], [J.x + J.w * 1.15, 4.4, 1]].map(([x, h, s]) => kuusiTaso(s, x, JARVI, (x > 0 ? J.z : MOKKIP.z) - 0.5, h)),
    { l: 'kehra', x: J.x, y: JARVI + J.w * 0.3, z: J.z + 0.4, r: J.w * 1.5, ry: J.w * 0.9, v: [...ker(LAMPPU, 0.16), 0.16], pot: 2 },
    juhlataloTaso(J.x, JARVI + 0.25, J.z, { w: J.w, valot: 1 }),
    [-0.42, 0.20].map((d, i) => ulkotuli('hj' + i, J.x + d * J.w, JARVI, J.z - 1.6, J.w * 0.085, t, 1.2)),
    [-0.34, -0.19, 0.12, 0.27, -0.02].map((d, i) => ({ l: 'kehra', x: J.x + d * J.w, y: JARVI - J.w * (0.07 + 0.05 * (i % 3)), z: J.z - 1.8, r: J.w * 0.035, ry: J.w * (0.14 + 0.04 * (i % 2)), v: [...ker(LAMPPU, 0.42), 0.34], pot: 1.6, lisa: 1 })),
  ];
  const rinteet = !T.ranta ? [
    { l: 'kuva', kuva: kuva('rinne_b', 4096, 640, (c, w, h) => rinne(c, w, h, { s: 5 })), x: cx * 0.5 - 4, y: -13.5, z: 34, w: 170, h: 9.6, havi: [-13.4, -10.5, 0, 1] },
    { l: 'kuva', kuva: kuva('rinne_a', 4096, 560, (c, w, h) => rinne(c, w, h, { s: 2 })), x: cx * 0.6 + 3, y: -8.2, z: 15.5, w: 110, h: 6.6, havi: [-8.0, -6.0, 0, 1] },
  ] : [];
  const rinnemannyt = !T.ranta ? RINTEEN.map(([s, x, z, h, y]) => mantyTaso(s, x, y, z, h, { savy: [0.9, 0.92, 1.0] })) : [];
  // harjun laki: kaksi vanhaa mäntyä tien takana
  const laki = T.laki === false ? [] : [mantyTaso(4, -3.05, -0.5, 2.6, 8.2), mantyTaso(1, 3.25, -0.6, 3.1, 7.6, { peili: true })];
  const x0 = Math.round(cx) - 20, rect = T.ranta ? [x0, -14, x0 + 40, 13] : [x0, -13, x0 + 40, 1.55];
  const lahi = T.tiet === false ? [] : [
    !T.ranta && { l: 'kuva', kuva: kuva('penger', 4096, 190, penger), x: x0 + 20, y: -0.46, z: 1.56, w: 40, h: 0.80, sumuK: 0 },
    maaTaso('harju_tie_' + rect.join('_'), rect, 1.5, { piirto: (c, w, h) => tie(c, w, h, rect), timantti: 0.8 }),
    T.ranta && { l: 'kuva', kuva: kuva('penger', 4096, 190, penger), x: x0 + 20, y: -0.30, z: 13, w: 40, h: 0.9 },
  ];
  return maailma(V, MAA, [tausta, vastaranta, rinteet, rinnemannyt, laki, lahi, T.kull, T.lisat, T.sade !== 0 && lumisade(cx, -0.5, 1, 12, 10, T.sade ?? 500, { koko: 0.016, vaj: 0.3, aika: t, alfa: 0.7 })], T.pisteet || []);
}

// ------------------------------------------------------------------ lisät
// takarenkaan lumisuihku: origo = renkaan kosketuskohta, suihku taakse (vasemmalle) ylös; kuva 3 x 1,6 m
function suihku(c, w, h, o = {}) {
  const R = rnd(o.s ?? 77), ox = w * 0.93, oy = h * 0.93, mx = w / 3;
  for (let i = 0; i < 46; i++) { const q = R(), x = ox - q * mx * 2.1, y = oy - mx * (0.72 * q * (1.45 - q)) * 0.9 + (R() - 0.5) * mx * 0.25 * q, r = mx * (0.05 + 0.16 * q) * (0.5 + R()); c.fillStyle = rg(c, x, y, 0, r, [[0, al('#F4F8FF', 0.34 * (1 - q * 0.7))], [1, al('#DCE8FF', 0)]]); c.beginPath(); c.arc(x, y, r, 0, 2 * PI); c.fill(); }
  for (let i = 0; i < 900; i++) { const q = Math.pow(R(), 1.3), v = 0.35 + 0.95 * R(), x = ox - q * mx * 2.5 * (0.7 + 0.3 * R()), y = Math.min(h - 3, oy - mx * v * 1.25 * q * (1.5 - q * 1.15) + (R() - 0.5) * mx * 0.08), r = mx * 0.004 + mx * 0.017 * R() * R() * (1 - q * 0.5); c.fillStyle = al(R() < 0.7 ? '#FFFFFF' : '#C3D6FF', (1 - q * 0.75) * (0.5 + 0.5 * R())); c.beginPath(); c.ellipse(x, y, r * (1 + 1.2 * R()), r, -0.5 + q, 0, 2 * PI); c.fill(); }
}
const suihkuTaso = (s, x, y, z, w, o = {}) => ({ l: 'kuva', kuva: kuva('suihku' + s, 1500, 800, (c, a, b) => suihku(c, a, b, { s })), x: x - 0.43 * w, y: y - 0.07 * w * 8 / 15, z, w, h: w * 8 / 15, omavalo: o.omavalo ?? 0.25, kier: o.kier, kesk: o.kesk, alfa: o.alfa });

// ------------------------------------------------------------------ 02c Vauhti
function vauhti(S, t, tr) {
  const x = -15.5, y = tieY(x), V = valaiseV(sekoitaV(VALO.rusko, VALO.sininen, 0.45), KULTA, 0.75 * raketinValo(0.4) + 0.15);
  const a = TOIMINNOT.pyoraily(0.3, { irti: 1 });
  a.ilme = { ...a.ilme, suuKaari: 0.55, suuAukko: 0.36, kulmaSisa: 0.25, kulmaKurtistus: 0, luomiAukko: 0.72, katseY: -0.15 };
  const k = kullervo('h_vauhti', tr, { x, y: y - 0.01, z: 0, asento: a, suunta: 1, tuuli: -0.9, omavalo: 0.20 });
  const kam = { x: x + 0.55, y: 2.25, z: -7.4, f: 0.37, sy: 0.075, kohd: 7.4, aukko: 8 };
  const lisat = [
    suihkuTaso(1, x - 0.43, y, -0.02, 2.9), suihkuTaso(2, x - 0.55, y - 0.02, 0.12, 2.0, { alfa: 0.7 }),
    varjo(x + 0.1, 0.0, 2.2, 0.55, 1.0, 0.55),
    runkoTaso(3, kam.x - 2.22, -0.7, -3.7, 0.42, 6.5, { kier: -0.035 }),
    I.kinosTaso(6, kam.x - 2.6, -0.72, -3.4, 3.6, 0.8), I.kinosTaso(8, kam.x + 2.9, -0.85, -3.5, 3.2, 0.75),
  ];
  return { maailma: harjuMaailma({ V, cx: kam.x, kajo: { x: kam.x + 30, y: 0, r: 55, k: 0.8, v: ker(lin('#FFB48A'), 0.45) }, tahdet: 0.6, laki: false,
    kull: [k.tasot, huuru(k.suu, -1, 0.7)], lisat: [lisat, raketti('h02', kam.x + 27, 16.5, 95, 12, 0.4, KULTA, { siemen: 4, n: 70, paksu: 4.6 })],
    pisteet: [piste(x + 3.2, 2.8, -1.6, KULTA, 2.3, 4.0), piste(x - 2.5, 2.4, 1.0, lin('#FF9E9A'), 0.9, 3.0)] }, t), kam };
}

// ------------------------------------------------------------------ 03 Epäröinti: kahden männyn välissä
function eparointi(S, t, tr) {
  const x = 0.15, y = tieY(x), V = VALO.sininen;
  const il = { ...ILMEET.lepo, luomiAukko: 0.45, suuAukko: 0.26, suuLeveys: -0.35, kulmaSisa: 0.6, katseY: -0.25, suuKaari: -0.2 };
  const k = kullervo('h_istuu', tr, { x, y: y - 0.02, z: -0.1, asento: { ...ASENNOT.laulaa, ilme: il, paa: 2 }, suunta: 1, omavalo: 0.24 });
  const kam = { x: 0.1, y: 2.75, z: -10.4, f: 0.37, sy: 0.04, kohd: 12.5, aukko: 4 };
  const lisat = [
    { l: 'kuva', kuva: kuva('istuinkivi', 700, 400, kivi), x: x - 0.20, y: y - 0.09, z: -0.04, w: 0.92, h: 0.52, til: 0.35, jaa: true },
    varjo(x + 0.05, -0.05, 1.5, 0.55, 1.0, 0.55),
    pyoraTaso('pyora_ehja', pyoraEhja, x + 2.05, tieY(x + 2.05, 0.35) - 0.03, 0.35, { kier: -0.09 }), varjo(x + 2.2, 0.35, 2.1, 0.45, 1.0, 0.45),
    huuru(k.suu, 1, 1.0, { pit: 1.25 }), huuru(k.suu && [k.suu[0] + 0.34, k.suu[1] + 0.22, k.suu[2]], 1, 0.6, { pit: 1.3 }),
    I.jalkijono([[x + 6.5, -0.5], [x + 3.2, -0.25], [x + 1.2, -0.35], [x + 0.5, -0.3]], 1.02, { k: 0.4 }),
    I.kinosTaso(7, -5.6, -1.0, -3.6, 5.5, 1.15), I.kinosTaso(9, 6.0, -1.1, -3.8, 5.8, 1.2),
  ];
  return { maailma: harjuMaailma({ V, cx: kam.x, kajo: { x: 40, y: -4, r: 42, k: 0.55, v: ker(lin('#9C8FC8'), 0.4) }, otava: { x: 0.5, y: 37.5, w: 26, k: 1.25 }, tahdet: 0.85,
    kull: k.tasot, lisat, sade: 260, pisteet: [piste(x + 1.6, 2.2, -2.2, lin('#AFC4FF'), 0.75, 3.2), piste(x + 4, 1.5, 1.2, lin('#FFB472'), 0.55, 3.0)] }, t), kam };
}

// ------------------------------------------------------------------ 04a Uhma: alamäki. Tie on kallistettu kuvataso (järvi pysyy vaakana).
const KALT = -0.13;
function alamaki(c, w, h) {   // 12 x 3,2 m; tien pinta: harja 0,28 kohdalla (ylhäältä), pyörän kosketuslinja 0,37
  const R = rnd(91), Y = (u) => h * (0.262 + 0.022 * Math.sin(u * 37) + 0.013 * Math.sin(u * 89 + 1) + 0.008 * Math.sin(u * 211)), ps = [[0, h]];
  for (let i = 0; i <= 400; i++) ps.push([w * i / 400, Y(i / 400)]); ps.push([w, h]);
  polku(c, ps); c.fillStyle = lg(c, 0, h * 0.24, 0, h, [[0, '#F8FBFF'], [0.05, '#C9D7F0'], [0.09, '#E8EFFB'], [0.25, '#D3DFF4'], [0.6, '#AFC1E6'], [1, '#7C92C4']]); c.fill(); c.save(); c.clip();
  for (const [v, lw, a] of [[0.375, 0.020, 0.65], [0.50, 0.035, 0.45], [0.70, 0.055, 0.35]]) for (const [dv, vari, k] of [[0, '#6F88BC', 1], [-lw * 0.75, '#FFFFFF', 1.2]]) { c.strokeStyle = al(vari, a * k); c.lineWidth = h * lw * (dv ? 0.35 : 1); c.beginPath(); for (let i = 0; i <= 200; i++) { const y = h * (v + dv + 0.006 * Math.sin(i * 0.31 + v * 9)); if (i) c.lineTo(w * i / 200, y); else c.moveTo(0, y); } c.stroke(); }
  for (let i = 0; i < 1500; i++) { const x = R() * w, y = h * (0.28 + 0.72 * R()), L = w * (0.008 + 0.06 * R() * R()); c.strokeStyle = al(R() < 0.6 ? '#FFFFFF' : '#748CC0', 0.10 + 0.25 * R()); c.lineWidth = h * (0.0015 + 0.007 * R()); c.beginPath(); c.moveTo(x, y); c.lineTo(x + L, y); c.stroke(); }
  c.restore();
}
function vauhtiviivat(c, w, h) { const R = rnd(55); for (let i = 0; i < 130; i++) { const x = R() * w * 0.82, y = R() * h, L = w * (0.05 + 0.16 * R()), a = 0.10 + 0.35 * R(); c.strokeStyle = lg(c, x, 0, x + L, 0, [[0, al('#EAF2FF', 0)], [0.8, al('#EAF2FF', a)], [1, al('#EAF2FF', 0)]]); c.lineWidth = 1.5 + 4 * R() * R(); c.beginPath(); c.moveTo(x, y); c.lineTo(x + L, y); c.stroke(); } }
function liikesumea(c, w, h, s) { const o = new OffscreenCanvas(420, 2400); runko(o.getContext('2d'), 420, 2400, { s }); for (let i = 0; i < 18; i++) { c.globalAlpha = 0.085 + 0.11 * Math.sin(PI * (i + 0.5) / 18); c.drawImage(o, i * (w - 420) / 17, 0); } c.globalAlpha = 1; }
function uhma(S, t, tr) {
  const x = 13, y = 0, V = valaiseV(VALO.sininen, [1.0, 0.86, 0.62], 0.34), c = Math.cos(KALT), s = Math.sin(KALT), kesk = [x, y];
  const R_ = (dx, dy) => [x + c * dx - s * dy, y + s * dx + c * dy];
  const a = TOIMINNOT.pyoraily(0.22, {});
  Object.assign(a, { s1: 34, s2: 45, kaula: 40, paa: -6, ly: 4.25, lx: -0.55, kaanto: 0.56, ilme: { ...ILMEET.uhma, suuAukko: 0.14, suuKaari: -0.45, katseY: -0.2, luomiAukko: 0.6 } });
  // kädet takaisin kahvoihin uudella ryhdillä
  const b = I.sekoitaAsento(a, a, 0); b.ikE = TOIMINNOT.pyoraily(0.22, {}).ikE; b.ikT = TOIMINNOT.pyoraily(0.22, {}).ikT;
  const k = kullervo('h_uhma', tr, { x, y: y - 0.005, z: 0, asento: b, suunta: 1, tuuli: -1, kier: KALT, kesk, omavalo: 0.24 });
  const kam = { x: x + 0.10, y: 1.12, z: -3.75, f: 0.37, sy: 0.02, kohd: 3.75, aukko: 9 };
  const tieT = (dy, z, o = {}) => ({ l: 'kuva', kuva: kuva('alamaki', 4096, 1100, alamaki), x: x + 0.0, y: y - 2.02 + dy, z, w: 12, h: 3.2, kier: KALT, kesk, jaa: true, sumuK: 0, ...o });
  const su = R_(-0.43, 0);
  const lisat = [
    suihkuTaso(3, su[0], su[1] + 0.02, -0.03, 3.0, { kier: KALT, kesk: su }), suihkuTaso(4, su[0] - 0.12, su[1], 0.1, 2.2, { kier: KALT, kesk: su, alfa: 0.75 }),
    suihkuTaso(5, su[0] + 1.05, su[1] - 0.14, -0.06, 1.0, { kier: KALT, kesk: [su[0] + 1.05, su[1] - 0.14], alfa: 0.55 }),
    { l: 'kuva', kuva: kuva('vauhtiviivat', 2048, 700, vauhtiviivat), x: x - 1.5, y: 0.02, z: -0.3, w: 3.4, h: 1.25, omavalo: 0.5, kier: KALT, kesk, alfa: 0.75 },
    { l: 'kuva', kuva: kuva('liikerunko1', 900, 2400, (cc, w, h) => liikesumea(cc, w, h, 3)), x: kam.x - 2.12, y: -0.9, z: -1.25, w: 0.66, h: 4.6, kier: KALT * 0.6, savy: [0.45, 0.48, 0.66], alfa: 0.96 },
    { l: 'kuva', kuva: kuva('liikerunko2', 900, 2400, (cc, w, h) => liikesumea(cc, w, h, 8)), x: kam.x + 2.40, y: -1.0, z: -1.0, w: 0.60, h: 4.8, kier: KALT * 0.6, savy: [0.5, 0.52, 0.7], alfa: 0.9 },
    [[-4.6, 1.9, 6.5], [2.9, 2.4, 5.8], [6.0, 4.5, 6]].map(([dx, z, h], i) => ({ ...mantyTaso([2, 5, 3][i], x + dx, -1.9, z, h, { savy: [0.75, 0.78, 0.95] }), kier: -0.02 })),
  ];
  return { maailma: harjuMaailma({ V, cx: kam.x, tiet: false, laki: false, tahdet: 0.8,
    kajo: { x: x - 20, y: 14, r: 50, k: 0.8, v: ker(lin('#D9C9A0'), 0.34) },
    lisat: [raketti('h04', x - 22, 17, 95, 9, 2.1, lin('#FFE9B8'), { siemen: 9, n: 60 }), tieT(0.02, 0.45, { savy: [0.9, 0.93, 1.0] }), lisat], kull: k.tasot, sade: 350,
    pisteet: [piste(x - 1.6, 2.6, -0.9, lin('#FFE2A8'), 1.9, 2.4), piste(x + 2.2, 1.4, -1.4, lin('#AFC4FF'), 0.9, 2.2)] }, t), kam };
}

// ------------------------------------------------------------------ 06a Pyörä jäi
function lumiputous(c, w, h) {   // oksalta putoava lumiläjä ja sen häntä
  const R = rnd(19);
  for (let i = 0; i < 240; i++) { const v = Math.pow(R(), 0.7), x = w / 2 + (R() - 0.5) * w * (0.18 + 0.30 * (1 - v)) + w * 0.05 * Math.sin(v * 5), y = h * (0.02 + 0.80 * v), r = w * (0.008 + 0.03 * R() * v); c.fillStyle = al('#EEF4FF', 0.15 + 0.6 * v * R()); c.beginPath(); c.ellipse(x, y, r, r * (1.6 - 0.6 * v), 0, 0, 2 * PI); c.fill(); }
  for (let i = 0; i < 16; i++) { const x = w / 2 + (R() - 0.5) * w * 0.28, y = h * (0.80 + 0.11 * R()); lumipallo(c, x, y, w * (0.05 + 0.08 * R()), w * (0.035 + 0.05 * R()), R() - 0.5); }
}
function jai(S, t, tr) {
  const x = 22, y = tieY(x, 0.1), V = VALO.yo;
  const kam = { x: x + 0.55, y: 1.75, z: -4.9, f: 0.37, sy: 0.085, kohd: 4.9, aukko: 7 };
  const lisat = [
    { ...mantyTaso(2, x - 0.82, y - 0.12, 0.42, 12.5), savy: [1.0, 1.0, 1.05] },
    pyoraTaso('pyora_rikki', pyoraRikki, x, y - 0.035, 0.05, { kier: 0.055, omavalo: 0.12 }),
    varjo(x + 0.15, 0.1, 2.3, 0.55, 1.0, 0.55), varjo(x - 0.75, 0.42, 1.3, 0.6, 1.01, 0.55),
    { l: 'kuva', kuva: kuva('lumiputous', 400, 900, lumiputous), x: x + 0.50, y: 1.55, z: -0.1, w: 0.62, h: 1.4, omavalo: 0.3 },
    I.kinosTaso(3, x - 0.75, y - 0.12, 0.2, 1.3, 0.30), I.kinosTaso(10, x - 3.1, y - 0.85, -1.9, 3.8, 0.9), I.kinosTaso(11, x + 3.3, y - 0.95, -2.0, 3.6, 0.95),
    I.jalkijono([[x - 0.9, -0.2], [x - 2.6, -0.75], [x - 5.5, -1.3]], 1.02, { k: 0.6, siemen: 4 }),
    mantyTaso(5, x + 4.6, -1.4, 4.5, 6.8, { savy: [0.8, 0.82, 0.95] }),
  ];
  return { maailma: harjuMaailma({ V, cx: kam.x, laki: false, kuu: null, otava: { x: kam.x + 6, y: 27, w: 24, k: 0.6 }, tahdet: 0.75, lisat, sade: 200,
    juhla: { x: x + 40, z: 100, w: 14 },
    pisteet: [piste(x + 2.0, 3.2, -2.4, lin('#B9CCFF'), 2.1, 3.0), piste(x - 2.4, 1.2, -1.2, lin('#7C9AE8'), 0.7, 2.0)] }, t), kam };
}

export const kuvat = [
  { id: '02c', t: 61.4, nimi: 'Vauhti', f: vauhti },
  { id: '03', t: 106.0, nimi: 'Epäröinti', f: eparointi },
  { id: '04a', t: 140.0, nimi: 'Uhma', f: uhma },
  { id: '06a', t: 211.0, nimi: 'Pyörä jäi', f: jai },
];
