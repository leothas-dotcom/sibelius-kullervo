// paikat/sula.js – SULA: järven jäässä iso sula, jonka virta pitää auki; musta tyyni vesi, seitsemän laulujoutsenta, tähdet ja kuu (kohtaus 10).
// Peilikuva on oikea: vesi on reikä jäämaassa, ja sen alle piirretään maailma peilattuna pinnan y = 0 suhteen. Jotta peilikuva piirtyy ennen jäätä,
// se työnnetään kameran suunnassa 1000 m kauemmas (sama projektio, eri piirtojärjestys): kauas().
// Sula on ison erämaajärven virtapaikassa: juhlaan on vielä kilometrejä jäätä, kylästä näkyy vain pieni valorivi taivaanrannassa.
// Valonlähde: kuu. 10F: halkeama juoksee kantavassa jäässä; 10G: ohut reuna painuu ja vesi nousee sen yli (ei säröjä). Otokset 10A-10G: lautanen_2, pizzicatot, pizzicatot_yksin, S-teema (subito_f_019), subito_f_020, vaara_alku, vaara_alku_paisuu.
import * as I from '../ilta.js';
const { kuva, elava, lin, ker, M, VALO, KULTA, taivas, kuusiTaso, kullervo, huuru, lumisade, maailma, piste, aika, ASENNOT, TOIMINNOT, rnd, clamp, smooth, smoother, lerp, sekoitaAsento, ILMEET, sekoita } = I;
const { lg, rg, al, kaari, polku, lumipallo } = M, PI = Math.PI;
import { kumpuun, kantapaillaKammen } from '../teot.js';
import { luuranko } from '../keho.js';
const V = VALO.kuu, MAA = { y0: 0, kaar: 0, kumpu: 0, zk: 0 };

// ================================================================ JÄÄ JA SULA (maailman koordinaateissa x, z)
// rantaviiva vastapäivään: etureuna, oikea ranta, kaukoranta, vasen ranta (hänen edessään)
const SULA = [[-1.95, -0.3], [-1.55, -1.55], [-0.4, -2.35], [1.4, -2.2], [3.0, -2.75], [5.2, -2.3], [7.4, -0.9], [10.5, 1.2], [13.0, 5.0], [17.5, 9.5], [18.5, 15], [21.5, 22], [19, 29], [12, 34.5], [4, 32], [-5, 35.5], [-13, 32], [-16, 26], [-11.5, 19], [-10.0, 12.5], [-6.2, 8.8], [-5.0, 5.2], [-3.0, 3.4], [-2.55, 1.5]];
const rantaP = (() => {   // Catmull-Rom + pieni rosoisuus
  const out = [], n = SULA.length, g = (i) => SULA[(i + n) % n];
  for (let i = 0; i < n; i++) for (let j = 0; j < 14; j++) {
    const t = j / 14, [a, b, c, d] = [g(i - 1), g(i), g(i + 1), g(i + 2)], p = [0, 1].map((k) => 0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t * t * t)), s = i * 14 + j;
    out.push([p[0] + 0.035 * Math.sin(s * 0.47) + 0.018 * Math.sin(s * 1.31) * Math.sin(s * 0.23), p[1] + 0.045 * Math.sin(s * 0.61 + 1) + 0.025 * Math.sin(s * 1.73) * Math.sin(s * 0.31)]);
  }
  return out;
})();
function jaaMaalaus(rect, o = {}) {
  return (c, w, h) => {
    const [x0, z0, x1, z1] = rect, sx = w / (x1 - x0), sz = h / (z1 - z0), maailmaan = () => c.setTransform(sx, 0, 0, -sz, -x0 * sx, z1 * sz);
    maailmaan(); c.fillStyle = '#D9E5F7'; c.fillRect(x0, z0, x1 - x0, z1 - z0);
    const laikku = (x, z, rx, rz, v, a) => { c.save(); c.translate(x, z); c.scale(rx, rz); c.fillStyle = rg(c, 0, 0, 0, 1, [[0, al(v, a)], [0.65, al(v, a * 0.6)], [1, al(v, 0)]]); c.beginPath(); c.arc(0, 0, 1, 0, 2 * PI); c.fill(); c.restore(); };
    const R = rnd(61); for (let i = 0; i < 2600; i++) { const x = -75 + 150 * R(), z = -22 + 100 * R() * R(), r = 0.4 + 2.6 * R() * R(), v = R() < 0.55 ? '#FFFFFF' : '#93AAD6'; laikku(x, z, r * 1.8, r * 0.7, v, 0.30); }
    for (let i = 0; i < 5200; i++) { const x = -14 + 34 * R(), z = -11 + 36 * R(), r = 0.05 + 0.22 * R() * R(), v = R() < 0.6; laikku(x, z + 0.03, r * 2.4, r * 0.55, v ? '#FFFFFF' : '#8FA6D4', v ? 0.55 : 0.30); }   // tuiskun jäljiltä pienet lumiaallot
    for (let i = 0; i < 1400; i++) { const z = 30 + 600 * R() * R(), x = (R() - 0.5) * (80 + z * 2.6); laikku(x, z, 6 + 26 * R(), 0.6 + z * 0.012 * R(), R() < 0.55 ? '#FFFFFF' : '#7D97CC', 0.38); }   // kauas jatkuvan jään tuulijuovat
    const viiva = (lev, v, dz = 0) => { c.strokeStyle = v; c.lineWidth = lev; c.lineJoin = 'round'; c.beginPath(); rantaP.forEach(([x, z], i) => (i ? c.lineTo(x, z + dz) : c.moveTo(x, z + dz))); c.closePath(); c.stroke(); };
    c.filter = `blur(${Math.round(0.22 * sx)}px)`; viiva(0.9, al('#6F8CC0', 0.34)); viiva(0.32, al('#FFFFFF', 0.85)); c.filter = 'none';   // märkä jää, lumireuna
    c.globalCompositeOperation = 'destination-out'; c.fillStyle = '#000'; polku(c, rantaP); c.fill(); c.globalCompositeOperation = 'source-over';
    viiva(0.055, al('#EAF4FF', 0.95)); c.save(); polku(c, rantaP); c.clip(); viiva(0.16, al('#16294E', 0.50)); viiva(0.07, al('#9FC0EE', 0.45), -0.02);
    const W = rnd(9); c.lineCap = 'round'; for (let i = 0; i < (o.vareet ?? 0); i++) { const x = -8 + 24 * W(), z = -2.5 + 22 * W() * W(), L = 0.15 + 0.9 * W() * W(); c.strokeStyle = al('#8FAEE6', 0.03 + 0.09 * W()); c.lineWidth = 0.006 + 0.014 * W(); c.beginPath(); c.moveTo(x - L, z); c.quadraticCurveTo(x, z + 0.02 * (W() - 0.5), x + L, z); c.stroke(); }
    c.restore();
    if (o.aukko) { c.globalCompositeOperation = 'destination-out'; const [a, b, d, e] = o.aukko; c.fillStyle = '#000'; c.fillRect(a, b, d - a, e - b); c.globalCompositeOperation = 'source-over'; }
    c.setTransform(1, 0, 0, 1, 0, 0);
  };
}
const LAHI = [-18, -10, 24, 40];
const jaatasot = () => [
  { l: 'maa', z: 2001, rect: [-700, -40, 700, 660], kuva: kuva('sula_jaaK', 4096, 2048, jaaMaalaus([-700, -40, 700, 660], { aukko: [LAHI[0] + 0.3, LAHI[1] + 0.3, LAHI[2] - 0.3, LAHI[3] - 0.3] })), verkko: [50, 60], timantti: 0 },
  { l: 'maa', z: 2000, rect: LAHI, kuva: kuva('sula_jaaL', 4096, 4096, jaaMaalaus(LAHI, { vareet: 650 })), verkko: [50, 50], timantti: 0.55 } ];

// ================================================================ PEILAUS JA KAUKAISUUS
// sama projektio, mutta z + 3000 (o.siirto): piirtyy ennen jäätä. peili: y -> -y. sumu lasketaan alkuperäisen etäisyyden mukaan.
function kauas(tasot, kam, peili, o = {}) {
  return tasot.flat(9).filter(Boolean).map((q) => {
    const z = q.z, off = o.siirto ?? 3000, k = (z + off - kam.z) / (z - kam.z), X = (x) => kam.x + k * (x - kam.x), Y = (y) => kam.y + k * ((peili ? -y * (o.veny ?? 1) : y) - kam.y), n = { ...q, z: z + off, jaa: false };
    if (q.l === 'taivas') { n.rajat = q.rajat.map((y) => kam.y + k * (y - kam.y)); return n; }
    n.x = X(q.x); n.y = Y(q.y);
    if (q.l === 'kehra') { n.r = q.r * k; n.ry = (q.ry ?? q.r) * k; if (peili) { const a = o.alfa ?? 0.6; n.v = q.v.map((v) => v * a); } return n; }
    n.w = q.w * k; n.h = q.h * k * (peili ? -(o.veny ?? 1) : 1); n.kesk = [n.x, n.y];
    n.sumuK = (q.sumuK ?? 1) * (1 - Math.exp(-V.sumu[0] * Math.max(z - kam.z - V.sumu[1], 0)));
    if (q.havi) n.havi = [Y(q.havi[0]), Y(q.havi[1]), q.havi[2], q.havi[3]];
    if (peili) { n.savy = (q.savy || [1, 1, 1]).map((v, i) => v * (o.savy ?? [0.5, 0.58, 0.75])[i]); n.alfa = (q.alfa ?? 1) * (o.alfa ?? 0.85); n.vesi = o.vesi ?? 0; n.til = 0; }
    return n;
  });
}
// ruudun piste p (x ±1,78, y ±1) etäisyydellä z -> maailman [x, y]
const ruutu = (kam, z, px, py) => { const d = z - kam.z; return [kam.x + (px - (kam.sx || 0)) * kam.f * d, kam.y + (py - (kam.sy || 0)) * kam.f * d]; };
const ruudussa = (kam, x, y, z) => { const d = kam.f * (z - kam.z); return [(x - kam.x) / d + (kam.sx || 0), (y - kam.y) / d + (kam.sy || 0)]; };
// veden pohjaväri: taivaan peilikuva, horisontista mustaan
function vesiPohja(c, w, h) { c.fillStyle = lg(c, 0, 0, 0, h, [[0, '#35528C'], [0.10, '#1F366A'], [0.28, '#0F1E45'], [0.55, '#081129'], [1, '#040917']]); c.fillRect(0, 0, w, h); }
// kuun valosilta: lyhyitä vaakasuoria välkkeitä kuun alla horisontista alaspäin (p-koordinaateissa), leveys kasvaa lähemmäs
function kuunSilta(kam, kuu) {
  const [mx, my] = kuu, hy = kam.sy || 0, alin = hy - (my - hy), R = rnd(77), out = [];
  for (let i = 0; i < 150; i++) {
    const u = Math.pow(R(), 0.8), py = hy - 0.03 - u * (hy - alin + 0.22), e = Math.abs(py - alin), k = Math.exp(-e * e / 0.16) * 0.9 + 0.22, spread = 0.012 + 0.11 * u;
    const px = mx + (R() + R() - 1) * spread, rx = (0.006 + 0.040 * R() * (0.4 + u)), ry = 0.0017 + 0.0022 * u * R(), [x, y] = ruutu(kam, 3002, px, py), s = kam.f * (3002 - kam.z), a = k * (0.25 + 0.6 * R());
    out.push({ l: 'kehra', x, y, z: 3002, r: rx * s, ry: ry * s, v: [0.55 * a, 0.68 * a, 0.95 * a, a * 0.8], pot: 1.1 });
  }
  return out;
}

// ================================================================ LAULUJOUTSEN (maalaus 900 x 800, vesiraja y = 640, 500 px = 1 m; maalataan katsomaan vasemmalle, suunta 1 peilaa)
// kaula 0..1: 0 nukkuu (kaula makaa selän päällä taaksepäin, pää siiven alla), 0,55 kaula S-kaarella, 1 pystyssä; alas 0..1 = pää vettä kohti. Bezier [tyvi, o1, o2, niska], pään paikka niskasta, kallistus (+ = nokka alas)
const KAULA = [
  { k: [[300, 560], [225, 450], [350, 468], [465, 492]], d: [2, 2], p: 0.45 },
  { k: [[300, 545], [130, 430], [370, 300], [292, 248]], d: [-2, -4], p: 0.45 },
  { k: [[300, 540], [135, 470], [345, 265], [262, 165]], d: [-10, -7], p: 0.16 },
];
const KAULA_ALAS = { k: [[300, 560], [95, 500], [150, 385], [92, 522]], d: [-4, 8], p: 1.25 };
function kaulaAsento(n, alas = 0) {
  const x = clamp(n), i = x < 0.55 ? 0 : 1, f = i ? (x - 0.55) / 0.45 : x / 0.55, A = KAULA[i], B = KAULA[i + 1], L = (a, b, u = f) => a + (b - a) * u;
  let k = A.k.map((q, j) => [L(q[0], B.k[j][0]), L(q[1], B.k[j][1])]), d = [L(A.d[0], B.d[0]), L(A.d[1], B.d[1])], kal = L(A.p, B.p);
  let sx = Math.cos(PI * smooth(0.18, 0.46, x)); sx = (sx >= 0 ? 1 : -1) * Math.max(0.42, Math.abs(sx));   // pää kääntyy takaa eteen
  if (alas > 0) { k = k.map((q, j) => [L(q[0], KAULA_ALAS.k[j][0], alas), L(q[1], KAULA_ALAS.k[j][1], alas)]); d = [L(d[0], KAULA_ALAS.d[0], alas), L(d[1], KAULA_ALAS.d[1], alas)]; kal = L(kal, KAULA_ALAS.p, alas); if (alas > 0.5) sx = -1; }
  return { k, p: [k[3][0] + d[0], k[3][1] + d[1]], kal, sx };
}
const bez = (P, t) => [0, 1].map((i) => (1 - t) ** 3 * P[0][i] + 3 * t * (1 - t) ** 2 * P[1][i] + 3 * t * t * (1 - t) * P[2][i] + t ** 3 * P[3][i]);
function joutsenKuva(c, w, h, o) {
  const A = kaulaAsento(o.kaula, o.alas), uni = o.kaula < 0.16 && !o.alas, R = rnd(o.siemen ?? 3), X = (x) => x, VR = 640;
  const P = (ps) => ps.map(([x, y]) => [X(x), y]), muoto = (ps) => kaari(c, P(ps));
  c.save(); if (o.suunta > 0) { c.translate(w, 0); c.scale(-1, 1); } c.beginPath(); c.rect(0, 0, w, VR); c.clip();
  // kauempi siipi selän takana
  muoto([[330, 500], [430, 438], [560, 432], [690, 478], [800, 505], [690, 545], [520, 545]]); c.fillStyle = lg(c, 0, 430, 0, 560, [[0, '#E2EAF6'], [1, '#98AACB']]); c.fill();
  // runko
  const runko = [[200, 590], [215, 535], [275, 505], [345, 500], [440, 470], [560, 462], [660, 490], [735, 530], [800, 520], [842, 500], [805, 565], [745, 625], [640, 668], [440, 675], [290, 660], [220, 635]];
  muoto(runko); c.fillStyle = lg(c, 0, 465, 0, VR + 6, [[0, '#FDFEFF'], [0.42, '#EDF2FA'], [0.68, '#C3D0E8'], [1, '#7C90B9']]); c.fill();
  c.save(); muoto(runko); c.clip();
  c.fillStyle = rg(c, X(285), 545, 0, 150, [[0, 'rgba(255,255,255,0.9)'], [1, 'rgba(255,255,255,0)']]); c.fillRect(0, 0, w, h);
  c.fillStyle = lg(c, X(560), 0, X(850), 0, [[0, 'rgba(90,112,160,0)'], [1, 'rgba(90,112,160,0.35)']]); c.fillRect(0, 0, w, h);
  c.filter = 'blur(3px)'; for (let i = 0; i < 46; i++) { const x = 230 + 560 * R(), y = 560 + 75 * R(); c.strokeStyle = al(i % 3 ? '#8799C0' : '#FFFFFF', 0.30); c.lineWidth = 4; c.beginPath(); c.moveTo(X(x), y); c.quadraticCurveTo(X(x + 28), y + 9, X(x + 58), y + 3); c.stroke(); } c.filter = 'none';
  c.restore();
  const siipi = () => {
  // lähisiipi: peitinhöyhenet ja pitkät siipisulat kerroksina perää kohti
  const sulka = (x0, y0, x1, y1, lev, v0, v1) => { const dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy), nx = -dy / L * lev, ny = dx / L * lev; c.beginPath(); c.moveTo(X(x0 + nx * 0.6), y0 + ny * 0.6); c.quadraticCurveTo(X(x0 + dx * 0.6 + nx * 1.2), y0 + dy * 0.6 + ny * 1.2, X(x1), y1); c.quadraticCurveTo(X(x0 + dx * 0.6 - nx * 1.2), y0 + dy * 0.6 - ny * 1.2, X(x0 - nx * 0.6), y0 - ny * 0.6); c.closePath(); c.fillStyle = lg(c, X(x0 + nx), y0 + ny, X(x0 - nx), y0 - ny, ny > 0 ? [[0, v1], [1, v0]] : [[0, v0], [1, v1]]); c.fill(); c.strokeStyle = al('#7E91BA', 0.38); c.lineWidth = 1.6; c.stroke(); };
  muoto([[315, 540], [370, 500], [470, 478], [580, 485], [690, 520], [720, 560], [600, 598], [450, 600], [355, 582]]); c.fillStyle = lg(c, 0, 478, 0, 600, [[0, '#FBFCFF'], [1, '#CCD8ED']]); c.fill();
  for (const [a, b, d, e, l] of [[560, 570, 790, 545, 15], [520, 552, 815, 525, 15], [500, 532, 832, 508, 15], [500, 512, 790, 500, 13]]) sulka(a, b, d, e, l, '#F4F7FD', '#B3C2E0');
  for (let r = 0; r < 4; r++) for (let i = 0; i < 6 - (r > 2 ? 2 : 0); i++) { const x = 360 + i * 46 + r * 17 + 8 * R(), y = 512 + r * 22 + i * 3; sulka(x, y - 4, x + 82, y + 12, 10, '#FFFFFF', '#D3DDF0'); }
  muoto([[310, 545], [360, 495], [460, 475], [570, 482], [640, 500], [540, 505], [430, 512], [370, 540]]); c.fillStyle = 'rgba(255,255,255,0.85)'; c.fill();
  };
  const kaulaJaPaa = () => {
  // kaula: muuttuva leveys tyvestä niskaan
  const va = [], oi = []; for (let i = 0; i <= 40; i++) { const t = i / 40, p = bez(A.k, t), q = bez(A.k, Math.min(1, t + 0.01)), r = bez(A.k, Math.max(0, t - 0.01)), dx = q[0] - r[0], dy = q[1] - r[1], L = Math.hypot(dx, dy) || 1, lev = 24 + 54 * Math.pow(1 - t, 2.4); va.push([p[0] - dy / L * lev, p[1] + dx / L * lev]); oi.unshift([p[0] + dy / L * lev, p[1] - dx / L * lev]); }
  const kaulaP = () => { polku(c, P([...va, ...oi])); };
  kaulaP(); c.fillStyle = lg(c, 150, 250, 380, 560, [[0, '#FBFDFF'], [1, '#CFDBF0']]); c.fill();
  c.save(); kaulaP(); c.clip(); c.filter = 'blur(9px)'; c.strokeStyle = al('#8396BE', 0.55); c.lineWidth = 16; c.beginPath(); for (let i = 0; i <= 30; i++) { const t = i / 30, p = bez(A.k, t); const x = X(p[0]) + 16 + 16 * (1 - t), y = p[1] + 8; i ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke(); c.filter = 'none'; c.restore();
  // tyven sulautus rintaan
  c.save(); muoto(runko); c.clip(); const tv = A.k[0]; c.fillStyle = rg(c, X(tv[0] - 30), tv[1] + 22, 0, 95, [[0, 'rgba(246,249,255,0.95)'], [0.6, 'rgba(238,243,252,0.6)'], [1, 'rgba(238,243,252,0)']]); c.fillRect(0, 0, w, h); c.restore();
  // pää ja nokka (paikalliset: +x nokan suuntaan)
  c.save(); c.translate(A.p[0], A.p[1]); c.scale(A.sx, 1); c.rotate(A.kal);
  c.beginPath(); c.moveTo(-26, -20); c.bezierCurveTo(-10, -36, 30, -34, 50, -14); c.lineTo(56, 2); c.bezierCurveTo(40, 22, 0, 30, -26, 16); c.bezierCurveTo(-36, 8, -36, -10, -26, -20); c.fillStyle = lg(c, 0, -34, 0, 30, [[0, '#FFFFFF'], [1, '#CBD7EE']]); c.fill();
  c.beginPath(); c.moveTo(38, -23); c.quadraticCurveTo(66, -17, 98, 0); c.quadraticCurveTo(118, 9, 112, 15); c.quadraticCurveTo(84, 18, 48, 13); c.quadraticCurveTo(36, -4, 38, -23); c.fillStyle = '#10131C'; c.fill();
  c.beginPath(); c.moveTo(38, -22); c.quadraticCurveTo(58, -18, 76, -9); c.lineTo(91, 4); c.quadraticCurveTo(70, 6, 46, 6); c.quadraticCurveTo(36, -6, 38, -22); c.fillStyle = lg(c, 0, -22, 0, 10, [[0, '#FFD94A'], [1, '#E0A018']]); c.fill();
  c.strokeStyle = '#10131C'; c.lineWidth = 4; c.lineCap = 'round'; c.beginPath(); c.moveTo(46, 5); c.quadraticCurveTo(80, 7, 110, 12); c.stroke();
  if (o.kaula < 0.16 && !o.alas) { c.beginPath(); c.moveTo(16, -10); c.quadraticCurveTo(27, -3, 37, -11); c.stroke(); } else { c.fillStyle = '#0B0E18'; c.beginPath(); c.ellipse(27, -11, 5.5, 5, 0, 0, 2 * PI); c.fill(); c.fillStyle = '#EAF2FF'; c.beginPath(); c.arc(25.5, -12.5, 1.6, 0, 2 * PI); c.fill(); }
  c.restore();
  };
  if (uni) { kaulaJaPaa(); siipi(); } else { siipi(); kaulaJaPaa(); }
  c.restore();
  // vesirajan kiilto ja varjo rungon alla
  c.save(); c.translate(X(505), VR - 4); c.scale(300, 9); c.fillStyle = rg(c, 0, 0, 0, 1, [[0, 'rgba(20,36,76,0.75)'], [1, 'rgba(20,36,76,0)']]); c.beginPath(); c.arc(0, 0, 1, 0, 2 * PI); c.fill(); c.restore();
}
// reunavalo: kuvan oma ääriviiva valon puolelta (dx, dy = valon suunta canvasilla)
function reunavalo(c, lahde, w, h, dx, dy, vari, alfa, pehm = 2) {
  const o = new OffscreenCanvas(w, h), m = o.getContext('2d'); m.drawImage(lahde, 0, 0); m.globalCompositeOperation = 'source-in'; m.fillStyle = vari; m.fillRect(0, 0, w, h); m.globalCompositeOperation = 'destination-out'; m.filter = `blur(${pehm}px)`; m.drawImage(lahde, -dx, -dy); m.drawImage(lahde, -dx * 0.5, -dy * 0.5);
  c.save(); c.globalCompositeOperation = 'source-atop'; c.globalAlpha = alfa; c.drawImage(o, 0, 0); c.restore();
}
// joutsen maailmaan: x,z = rungon keskikohta vedessä; s = koko; kulta = raketin reunavalo oikealta
function joutsen(j, o) {
  const s = j.s ?? 1, w = 1.55 * s, h = 1.378 * s, n = Math.round(o.kaula * 60) / 60, al_ = Math.round((o.alas ?? 0) * 40) / 40, kulta = Math.round((o.kulta ?? 0) * 10) / 10;
  const k = elava('sula_j_' + j.id, 900, 800, `${n}|${al_}|${kulta}`, (c, a, b) => { const t = new OffscreenCanvas(a, b), m = t.getContext('2d'); m.lineCap = 'round'; joutsenKuva(m, a, b, { kaula: n, alas: al_, suunta: j.suunta, siemen: j.siemen }); reunavalo(m, t, a, b, -9, -11, '#FFFFFF', 0.95, 3); if (kulta) { reunavalo(m, t, a, b, 17, -5, '#FFB93A', kulta, 4); reunavalo(m, t, a, b, 6, -2, '#FFE09A', kulta, 1); } c.drawImage(t, 0, 0); });
  return { l: 'kuva', kuva: k, x: o.x, y: o.y, ay: 0.2, z: o.z, w, h, omavalo: 0.20, savy: [1.06, 1.08, 1.12], til: 0.12, kier: o.kier || 0, kesk: [o.x, o.y] };
}
// V-vana: kärki kuvan oikeassa reunassa (kulkusuunta), haarat taakse; välke vauhdin mukaan
function vanaKuva(c, w, h) {
  const R = rnd(33); c.lineCap = 'round';
  for (const s of [-1, 1]) {
    c.strokeStyle = 'rgba(2,6,24,0.60)'; c.lineWidth = 26; c.beginPath(); c.moveTo(w * 0.95, h / 2 + s * h * 0.09); c.lineTo(w * 0.08, h / 2 + s * h * 0.40); c.stroke();
    for (const [o0, a0] of [[0.045, 1], [-0.07, 0.6]]) for (let i = 0; i < 16; i++) { const u = (i + 0.5 * R()) / 16, x = w * (0.97 - 0.93 * u), y = h / 2 + s * h * (o0 + 0.39 * u), L = w * (0.055 + 0.05 * R()); c.strokeStyle = al('#C2D6FF', a0 * (1 - u) ** 0.6); c.lineWidth = 5 + 7 * (1 - u); c.beginPath(); c.moveTo(x, y); c.lineTo(x - L, y + s * L * 0.19); c.stroke(); }
  }
}
// tyyni vesi joutsenen ympärillä: pari vaakaviivaa rungon vierellä
function viivatKuva(c, w, h) { const R = rnd(35); c.lineCap = 'round'; for (let i = 0; i < 26; i++) { const y = h * (0.15 + 0.7 * R()), x = w * (0.1 + 0.7 * R()), L = w * (0.05 + 0.16 * R()); c.strokeStyle = al('#8FAEE6', 0.25 + 0.4 * R()); c.lineWidth = 2 + 3 * R(); c.beginPath(); c.moveTo(x, y); c.lineTo(x + L, y); c.stroke(); } }
// parvi: paikka levosta (ennen S-teemaa) rantaan hänen eteensä; kaula nousee ja painuu kukin omaan aikaansa
// epäsäännöllinen ryhmä: a-d, f uivat häntä kohti (keula vasemmalle), e ja g jäävät paikalleen (keula oikealle). lepo/valve: kaulan asento ennen ja jälkeen S-teeman, alas = pää vettä kohti
const PARVI = [
  { id: 'a', a: [1.0, 3.4], b: [-1.15, 1.6], suunta: -1, siemen: 1, s: 1.04, lepo: 0, valve: 1.0, herää: 405.87, lähtö: 406.7 },
  { id: 'b', a: [3.0, 7.0], b: [0.9, 4.6], suunta: -1, siemen: 2, s: 0.93, lepo: 0.55, valve: 0.55, herää: 406.97, lähtö: 407.3 },
  { id: 'c', a: [4.9, 3.0], b: [0.0, 0.7], suunta: -1, siemen: 3, s: 0.98, lepo: 0.55, alas: 1, valve: 0.72, herää: 407.5, lähtö: 407.9 },
  { id: 'd', a: [0.6, 10.5], b: [-1.2, 7.6], suunta: -1, siemen: 4, s: 1.0, lepo: 1.0, valve: 0.82, herää: 408.3, lähtö: 408.7 },
  { id: 'e', a: [7.4, 6.4], b: [7.0, 6.4], suunta: 1, siemen: 5, s: 0.86, lepo: 0, valve: 0.55, herää: 408.8, lähtö: 409.2 },
  { id: 'f', a: [3.8, 14.5], b: [1.9, 10.5], suunta: -1, siemen: 6, s: 1.05, lepo: 0, valve: 1.0, herää: 409.5, lähtö: 409.9 },
  { id: 'g', a: [-1.8, 19.0], b: [-1.9, 18.0], suunta: 1, siemen: 7, s: 0.9, lepo: 0.55, alas: 1, valve: 0.6, herää: 410.2, lähtö: 410.6 } ];
const AALTO_T = 413.3, aaltoZ = (t) => 14 - (t - AALTO_T) * 6.5;   // S_matala: leveä tumma väre kulkee kaukaa lähelle
const joutsenPaikka = (j, t) => { const u = smoother(j.lähtö, aika('puupuhaltimet_yksin'), t); return [j.a[0] + (j.b[0] - j.a[0]) * u, j.a[1] + (j.b[1] - j.a[1]) * u]; };
// joutsenet tasoiksi: väre, vana, peilikuva ja runko
function parvi(t, tr, kam, o = {}) {
  const runko = [], peili = [], vana = [];
  PARVI.forEach((j, i) => {
    const [x, z] = joutsenPaikka(j, t), [x1, z1] = joutsenPaikka(j, t + 0.1), [x0, z0] = joutsenPaikka(j, t - 0.1), vx = (x1 - x0) / 0.2, vz = (z1 - z0) / 0.2, v = Math.hypot(vx, vz);
    const hereilla = smoother(j.herää, j.herää + 1.7, tr), seis = aika('puupuhaltimet_yksin'), kumu = aika('vaara_alku');
    let kaula = lerp(j.lepo, j.valve, hereilla), alas = (j.alas ?? 0) * (1 - hereilla);
    if (j.suunta < 0) kaula = lerp(kaula, 1, smoother(seis - 1.3, seis, tr));   // rannassa kaulat pystyssä
    // kaksi painaa päänsä siiven alle, yksi kummallakin soinnulla
    const tu = j.id === 'a' ? aika('puupuhaltimet_painot') : j.id === 'c' ? aika('puupuhaltimet_painot') + 0.73 : null;
    if (tu !== null) kaula = lerp(kaula, 0, smoother(tu - 0.35, tu + 0.9, tr));
    // jää kumahtaa: kaikki nostavat kaulansa
    const nosto = smoother(kumu + 0.05 * i, kumu + 0.9 + 0.05 * i, tr);
    kaula = lerp(kaula, 1, nosto); alas *= 1 - nosto;
    const keinu = smooth(aika('vaara_alku_keinuu') - 0.2, aika('vaara_alku_keinuu') + 0.5, tr), vaihe = Math.sin((t - aika('vaara_alku_keinuu')) * 3.6 + i * 0.7);
    const d = (z - aaltoZ(t)) / 0.9, bump = t > AALTO_T - 0.5 && t < AALTO_T + 4 ? Math.exp(-d * d) : 0;
    const y = 0.006 * Math.sin(t * 1.15 + i * 1.9) + 0.055 * bump + 0.035 * keinu * Math.abs(vaihe), kier = 0.008 * Math.sin(t * 0.9 + i * 2.7) - 0.07 * d * bump + 0.11 * keinu * vaihe;
    const q = joutsen(j, { x, z, y, kier, kaula, alas, kulta: (o.kulta ?? 0) * (1 - 0.04 * i) });
    runko.push(q); peili.push(...kauas([{ ...q, y: -y, kesk: [x, -y], kier: -kier, omavalo: 0.35 }], kam, true, { alfa: 0.62, savy: [0.55, 0.66, 0.9], vesi: 0.10 + (o.hairio ?? 0) * 2.5 }));
    vana.push({ l: 'leima', kuva: kuva('sula_viivat', 512, 256, viivatKuva), z: 80 + 0.001 * i, x, pz: z - 0.02, w: 2.0 * (j.s ?? 1), d: 0.6, alfa: 0.55 });
    const a = Math.min(1, v / 0.28) * (0.80 + 0.20 * Math.sin(t * 5.3 + i * 2.1));
    if (a > 0.02) { const L = 3.2, h = v > 1e-4 ? Math.atan2(vz, vx) : PI; vana.push({ l: 'leima', kuva: kuva('sula_vana', 1024, 512, vanaKuva), z: 81 + 0.001 * i, x: x + Math.cos(h) * (0.55 - L / 2), pz: z + Math.sin(h) * (0.55 - L / 2), w: L, d: 1.7, kier: h, alfa: a }); }
  });
  return [vana, peili, runko];
}

// ---- hiutaleet veteen (näppäykset): jokainen putoaa ja koskettaa pintaa täsmälleen näppäyksen hetkellä, siitä laajeneva rengas ----
function rengasKuva(c, w, h) { c.translate(w / 2, h / 2); c.filter = 'blur(2px)'; c.lineCap = 'round'; for (const [r, lw, a, kaaret] of [[0.45, 11, 0.95, [[0.03, 0.55], [0.62, 0.97], [1.05, 1.52], [1.60, 1.98]]], [0.24, 7, 0.65, [[0.20, 0.80], [1.20, 1.80]]]]) { c.strokeStyle = al('#D4E4FF', a); c.lineWidth = lw; for (const [a0, a1] of kaaret) { c.beginPath(); c.arc(0, 0, w * r, a0 * PI, a1 * PI); c.stroke(); } } }
let PISARAT = null;
function pisarat(S) {
  // pizzicatot: 3 tai 4 hiutaletta tahdissa; pizzicatot_yksin: yksitellen näppäyksillä (väli vähintään 0,85 s); viimeinen pizzicatot_loppu
  if (PISARAT) return PISARAT;
  const t0 = aika('pizzicatot'), t1 = aika('pizzicatot_yksin'), t2 = aika('pizzicatot_loppu'), tahti = (t1 - t0) / 4, ajat = [];
  for (let b = 0; b < 4; b++) { const n = b % 2 ? 4 : 3; for (let j = 0; j < n; j++) ajat.push({ t: t0 + (b + j / n) * tahti, voima01: 0.6 }); }
  const E = S.ev.pizz_vuoro.filter((e) => e.t >= t1 && e.t <= t2 - 0.85), ot = [{ t: t1, voima01: 0.8 }, { t: t2, voima01: 1 }];
  for (const e of [...E].sort((a, b) => b.voima01 - a.voima01)) if (ot.every((q) => Math.abs(q.t - e.t) >= 0.85)) ot.push(e);
  const R = rnd(71); ot[1].paikka = [-1.0, -0.3]; ajat.push(...ot);   // viimeinen rengas näkyvään kohtaan ajat.sort((a, b) => a.t - b.t);
  // paikat vuorotellen lähellä ja kauempana, aina avovedessä hänen edessään (ei jäällä)
  const P = [[-1.0, 0.3], [0.35, -0.4], [-0.55, 1.6], [0.9, 0.6], [-1.1, -0.25], [0.5, 2.4], [-0.25, -0.15], [-1.4, 1.1], [1.3, 1.5], [-0.1, 0.8], [-0.9, 2.6], [1.7, 2.3]];
  const L = [[-0.85, 0.45], [-0.35, 1.3], [-0.6, 0.9], [0.0, 2.0], [-1.0, 0.15], [-0.2, 1.6]];   // 10C:n kuva-alan vesi
  return (PISARAT = ajat.map((e, i) => { if (e.paikka) return { t: e.t, v: e.voima01, x: e.paikka[0], z: e.paikka[1] }; if (e.t >= t1 && e.t < aika('S_teema')) return { t: e.t, v: e.voima01, x: L[i % L.length][0], z: L[i % L.length][1] }; const z = P[i % P.length][1] + 0.2 * (R() - 0.5); return { t: e.t, v: e.voima01, x: Math.max(P[i % P.length][0] + 0.2 * (R() - 0.5), reunaX(z) + 0.95), z }; }));
}
function renkaat(S, t) {
  const out = [];
  for (const q of pisarat(S)) {
    const d = t - q.t;
    if (d < 0 && d > -2.6) { const y = -d * 0.42; out.push({ l: 'kehra', x: q.x + 0.05 * Math.sin(d * 3 + q.x * 7), y, z: q.z, r: 0.021, v: [0.95, 1.0, 1.15, 0.95 * Math.min(1, (d + 2.6) / 0.5)], pot: 0.8, lisa: 0 }, { l: 'kehra', x: q.x + 0.05 * Math.sin(d * 3 + q.x * 7), y: -y, z: q.z + 0.001, r: 0.016, v: [0.20, 0.27, 0.45, 0.5 * Math.max(0, 1 - y)], pot: 0.8, lisa: 0 }); }
    if (d >= 0 && d < 2.4) { const u = d / 2.4, D = 0.14 + 0.62 * (1 - (1 - u) ** 2); out.push({ l: 'leima', kuva: kuva('sula_rengas', 512, 512, rengasKuva), z: 82, x: q.x, pz: q.z, w: D, d: D, alfa: (0.85 + 0.15 * q.v) * (1 - u) ** 0.8 }); if (d < 0.45) out.push({ l: 'kehra', x: q.x, y: 0.012, z: q.z, r: 0.05, ry: 0.018, v: [1.0, 1.1, 1.3, 1 - d / 0.45], pot: 1.2 }); }
  }
  return out;
}
// S_matala: leveä tumma väre veden poikki
function aaltoKuva(c, w, h) {
  const R = rnd(48); c.lineCap = 'round';
  for (const [y0, v, lw, a] of [[0.30, '#01040F', 34, 0.85], [0.44, '#7FA2E8', 8, 0.75], [0.58, '#01040F', 30, 0.75], [0.70, '#6C8CD0', 6, 0.55], [0.83, '#01040F', 18, 0.5]]) { c.strokeStyle = al(v, a); c.lineWidth = lw; let x = 0; while (x < w) { const L = w * (0.10 + 0.16 * R()), y = h * (y0 + 0.05 * Math.sin(x / w * 11 + y0 * 9)); c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + L / 2, y - h * 0.035, x + L, y + h * 0.01); c.stroke(); x += L * (0.9 + 0.35 * R()); } }
  c.globalCompositeOperation = 'destination-in'; c.fillStyle = lg(c, 0, 0, w, 0, [[0, 'rgba(0,0,0,0)'], [0.22, '#000'], [0.78, '#000'], [1, 'rgba(0,0,0,0)']]); c.fillRect(0, 0, w, h);
}
const aalto = (t) => (t < AALTO_T - 0.3 || t > AALTO_T + 4.2) ? [] : [{ l: 'leima', kuva: kuva('sula_aalto', 1024, 512, aaltoKuva), z: 79, x: 3.6, pz: aaltoZ(t), w: 11, d: 3.6, alfa: smooth(AALTO_T - 0.3, AALTO_T + 0.4, t) * (1 - smooth(AALTO_T + 1.9, AALTO_T + 2.9, t)) }];
// E_patarumpu: pinnan värinä (vaalea juovikko), tyyntyy peiliksi
const hairio = (t) => t < 388.7 ? 1 : Math.exp(-(t - 388.7) / 1.25);
function varinaKuva(c, w, h) { const R = rnd(44); c.lineCap = 'round'; for (let i = 0; i < 520; i++) { const x = w * R(), y = h * R(), L = w * (0.01 + 0.04 * R()); c.strokeStyle = al(R() < 0.7 ? '#8FB0EE' : '#D8E6FF', 0.25 + 0.55 * R()); c.lineWidth = 1.5 + 2.5 * R(); c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + L / 2, y - 3, x + L, y); c.stroke(); } }
const varina = (t) => { const k = hairio(t); return k < 0.02 ? [] : [0, 1].map((i) => ({ l: 'leima', kuva: kuva('sula_varina', 1024, 1024, varinaKuva), z: 83 + i, x: 3.2 + (i ? -1 : 1) * 0.09 * Math.sin(t * 17), pz: 4 + 0.07 * Math.sin(t * 23 + i * 2), w: 9, d: 11, alfa: 0.75 * k * (0.6 + 0.4 * Math.sin(t * 19 + i * PI)) })); };

// ================================================================ RANNAN KASVIT JA LUMI
function kaislat(c, w, h, o = {}) {
  const R = rnd(o.siemen ?? 8), n = o.n ?? 70;
  for (let i = 0; i < n; i++) {
    const x = w * (0.5 + (R() + R() + R() - 1.5) * 0.40), H = h * (0.25 + 0.68 * R() * (1 - Math.abs(x / w - 0.5))), tx = x + (R() - 0.5) * w * 0.20, ty = h - H, mx = x + (tx - x) * 0.25, lehti = R() < 0.4;
    c.lineCap = 'round'; c.strokeStyle = R() < 0.5 ? '#7E745F' : '#575449'; c.lineWidth = lehti ? 4 : 6; c.beginPath(); c.moveTo(x, h); c.quadraticCurveTo(mx, h - H * 0.62, tx, ty); c.stroke();
    c.strokeStyle = al('#EAF3FF', 0.80); c.lineWidth = 2; c.beginPath(); c.moveTo(x - 2, h); c.quadraticCurveTo(mx - 2.5, h - H * 0.62, tx - 1, ty); c.stroke();
    if (!lehti) { const a = Math.atan2(ty - (h - H * 0.62), tx - mx); for (let j = 0; j < 26; j++) { const u = R(), px = tx + Math.cos(a) * u * 46 + (R() - 0.5) * 16 * u, py = ty + Math.sin(a) * u * 46 + (R() - 0.3) * 16 * u; c.fillStyle = R() < 0.55 ? al('#F2F8FF', 0.9) : al('#8D8470', 0.9); c.beginPath(); c.arc(px, py, 1.8 + 2.6 * R(), 0, 2 * PI); c.fill(); } }
    for (let j = 0; j < 7; j++) { const u = R(); c.fillStyle = al('#FFFFFF', 0.8); c.beginPath(); c.arc(x + (tx - x) * u * u, h - H * u, 1 + 2 * R(), 0, 2 * PI); c.fill(); }
  }
  for (let i = 0; i < 9; i++) lumipallo(c, w * (0.2 + 0.075 * i), h - 34, w * 0.07, h * 0.040);
}
const kaisla = (siemen, x, z, w, hh) => ({ l: 'kuva', kuva: kuva('sula_kaisla' + siemen, 900, 700, (c, a, b) => kaislat(c, a, b, { siemen })), x, y: -0.02, z, w, h: hh, til: 0.3, omavalo: 0.06, jaa: true, havi: [-0.02, hh * 0.14, 0, 1] });
function kumpare(c, w, h, o = {}) {   // pyöreä lumikinos: kupu, kuun puoli vaalea, alareuna häipyy
  const R = rnd(o.siemen ?? 2);
  kaari(c, [[w * 0.01, h * 1.02], [w * 0.10, h * 0.66], [w * 0.27, h * 0.30], [w * 0.46, h * 0.13], [w * 0.66, h * 0.24], [w * 0.82, h * 0.52], [w * 0.99, h * 1.02]]);
  c.fillStyle = rg(c, w * 0.34, h * 0.20, 0, w * 0.62, [[0, '#FFFFFF'], [0.35, '#E6EEFB'], [0.72, '#B7C8E9'], [1, '#91A6D2']]); c.fill(); c.save(); c.clip(); c.filter = 'blur(5px)';
  for (let i = 0; i < 14; i++) { c.strokeStyle = al(i % 2 ? '#FFFFFF' : '#8098C8', 0.22); c.lineWidth = h * 0.03; const x = w * R(), y = h * (0.3 + 0.6 * R()); c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + w * 0.09, y - h * 0.05, x + w * 0.20, y + h * 0.03); c.stroke(); }
  c.restore();
}
const kinos = (siemen, x, z, w, h) => ({ l: 'kuva', kuva: kuva('sula_kumpare' + siemen, 900, 300, (c, a, b) => kumpare(c, a, b, { siemen })), x, y: -0.04, z, w, h, jaa: true, havi: [-0.04, h * 0.45, 0, 1] });
function rantakuuset(c, w, h, o = {}) {   // kaukorannan tumma metsä: tiheä kuusirivi, lumi oksien kärjissä
  const R = rnd(o.siemen ?? 5), n = o.n ?? 150;
  for (let i = 0; i < n; i++) {
    const x = w * (i + R()) / n, H = h * (0.28 + 0.68 * Math.pow(R(), 1.6)) * (0.75 + 0.25 * Math.sin(i * 0.11 + (o.siemen ?? 0))) * Math.min(1, 0.08 + 3.2 * Math.min(i / n, 1 - i / n)), b = H * 0.17, v = I.M.sek('#10203F', '#2B4270', R());
    for (let j = 0; j < 9; j++) { const u = j / 9, y = h - H + H * u, lev = b * (0.18 + u * 0.95); c.fillStyle = v; c.beginPath(); c.moveTo(x, y - H * 0.11); c.quadraticCurveTo(x + lev * 0.4, y + H * 0.04, x + lev, y + H * 0.09); c.lineTo(x - lev, y + H * 0.09); c.quadraticCurveTo(x - lev * 0.4, y + H * 0.04, x, y - H * 0.11); c.fill(); c.strokeStyle = al('#BCD0F2', 0.30); c.lineWidth = 2.2; c.beginPath(); c.moveTo(x, y - H * 0.10); c.quadraticCurveTo(x - lev * 0.4, y + H * 0.02, x - lev * 0.9, y + H * 0.08); c.stroke(); }
  }
  c.fillStyle = '#1F325A'; polku(c, [[0, h], [w * 0.12, h * 0.955], [w * 0.88, h * 0.955], [w, h]]); c.fill();
}
const rantaTaso = (siemen, x, z, w, h) => ({ l: 'kuva', kuva: kuva('sula_ranta' + siemen, 4096, 420, (c, a, b) => rantakuuset(c, a, b, { siemen, n: 190 })), x, y: -0.05, z, w, h, havi: [-0.05, h * 0.09, 0, 1] });

// ================================================================ KAUKAISUUS: haalistuvat vaararivistöt ja kylän valot
function selanne(c, w, h, o) {   // yksi vaararivistö: pehmeä selänne, metsän hento sahalaita; oikealla matalampi (järvi jatkuu)
  const R = rnd(o.siemen), ps = [[0, h]], n = 1600, s = o.siemen;
  for (let i = 0; i <= n; i++) { const x = i / n, y = 0.50 + 0.22 * Math.sin(x * 9.3 + s) + 0.13 * Math.sin(x * 21.7 + s * 2.1) + 0.07 * Math.sin(x * 47 + s * 0.7), oik = 1 - 0.45 * Math.exp(-((x - (o.aukko ?? 0.62)) ** 2) / 0.006); ps.push([x * w, h - h * Math.max(0.06, y * oik) + (i % 2 ? -1 : 1) * o.piikki * R()]); }
  ps.push([w, h]); polku(c, ps); c.fillStyle = lg(c, 0, h * 0.1, 0, h, [[0, o.vari], [0.75, o.vari], [1, o.ala]]); c.fill();
}
const vaararivi = (nimi, z, w, h, o) => ({ l: 'kuva', kuva: kuva('sula_vaara_' + nimi, 4096, 300, (c, a, b) => selanne(c, a, b, o)), x: 0, y: -0.6, z, w, h, omavalo: 1, sumuK: 0 });
const VAARAT = () => [
  vaararivi('1', 640, 1900, 66, { siemen: 2, piikki: 2, vari: '#2C4478', ala: '#34508A' }),
  vaararivi('2', 470, 1400, 36, { siemen: 11, piikki: 4, vari: '#20355F', ala: '#2D467C' }),
  vaararivi('3', 300, 900, 15, { siemen: 6, piikki: 7, vari: '#152649', ala: '#24396A' }) ];
// kylä: kahdeksan lämmintä pistettä rivissä taivaanrannassa; px = rivin keskikohta ruudulla
const KYLA = [[-0.215, 1.7, 1], [-0.150, 1.2, 0.8], [-0.105, 1.5, 0.95], [-0.035, 1.1, 0.75], [0.012, 2.1, 1], [0.075, 1.3, 0.9], [0.140, 1.6, 0.7], [0.200, 1.2, 0.85]];
function kyla(kam, px) {
  const Z = 220, d = kam.f * (Z - kam.z), X = (p) => kam.x + (p - (kam.sx || 0)) * d, hy = kam.sy || 0, valot = [], R = rnd(91), heij = [];
  valot.push({ l: 'kehra', x: X(px), y: 3.5, z: Z + 0.5, r: 0.46 * d, ry: 0.11 * d, v: [0.42, 0.23, 0.10, 0.42], pot: 1.8 });
  for (const [dx, h, k] of KYLA) {
    const x = X(px + dx * 1.05); valot.push({ l: 'kehra', x, y: h, z: Z, r: 0.0105 * d, v: [1.5 * k, 0.80 * k, 0.28 * k, 0.85], pot: 1.6 }, { l: 'kehra', x, y: h, z: Z - 0.1, r: 0.0055 * d, v: [2.4 * k, 1.7 * k, 0.8 * k, 1], pot: 0.5 });
    for (let i = 0; i < 26; i++) { const u = i / 26, py = hy - 0.012 - u * 0.33 - 0.008 * R(), a = k * (1 - u) * (0.35 + 0.65 * R()), [wx, wy] = ruutu(kam, 3001, px + dx * 1.05 + (R() - 0.5) * 0.008, py), s = kam.f * (3001 - kam.z); heij.push({ l: 'kehra', x: wx, y: wy, z: 3001, r: (0.004 + 0.008 * R()) * s, ry: 0.0022 * s, v: [1.45 * a, 1.2 * a, 0.45 * a, 0.85 * a], pot: 0.8 }); }
  }
  const talot = { l: 'kuva', kuva: kuva('sula_kylatalot', 1024, 128, (c, w, h) => {
    KYLA.forEach(([dx, hh], i) => { const cx = w * (0.5 + dx * 1.05 / 0.5), lev = 46 + 9 * (i % 3), raysta = h * (1 - (hh + 0.9) / 6.5), katto = raysta - 24 - 4 * (i % 2);
      c.fillStyle = '#101C3C'; polku(c, [[cx - lev, h], [cx - lev, raysta], [cx, katto], [cx + lev, raysta], [cx + lev, h]]); c.fill();
      c.strokeStyle = al('#A9BEE6', 0.7); c.lineWidth = 3; c.beginPath(); c.moveTo(cx - lev - 4, raysta + 1); c.lineTo(cx, katto); c.lineTo(cx + lev + 4, raysta + 1); c.stroke(); });
  }), x: X(px), y: -0.2, z: Z + 0.2, w: 0.5 * d, h: 6.5, omavalo: 1, sumuK: 0, til: 0 };
  return { talot, valot, heij };
}

// ================================================================ MAAILMA
function sulaMaailma(o, t) {
  const kam = o.kam, hy = kam.sy || 0, [kux, kuy] = o.kuu || [-0.62, 0.70], [ox, oy] = o.otava || [0.55, 0.74];
  const [mx, my] = ruutu(kam, 130, kux, kuy), [o1, o2] = ruutu(kam, 130, ox, oy), ss = kam.f * (130 - kam.z);
  const taivasT = taivas(V, 130, -2, 100, { tahdet: 1.15, w: 420 }).flat(9).filter(Boolean);
  const taivasY = [ I.otava(o1, o2, 130.2, 0.42 * ss, 0.9), I.kuuTaso(mx, my, 130, 0.064 * ss) ].flat(9).filter(Boolean);
  const vaarat = VAARAT(), ky = kyla(kam, o.kylaX ?? 1.0);
  const rannat = [ rantaTaso(3, -54, 66, 88, 7.4), rantaTaso(7, -100, 150, 150, 9.0), rantaTaso(9, 250, 260, 160, 8.0) ];
  // peilikuvat (piirtyvät jään reiän läpi)
  const [bx0, by0] = ruutu(kam, 125, -2.2, -1.3), [bx1, by1] = ruutu(kam, 125, 2.2, hy + 0.02);
  const pohja = { l: 'kuva', kuva: kuva('sula_vesipohja', 8, 1024, vesiPohja), x: (bx0 + bx1) / 2, y: by0, z: 125, w: bx1 - bx0, h: by1 - by0, omavalo: 1, sumuK: 0 };
  const heij = [
    kauas([taivasT[0]], kam, false, { siirto: 6000 }), kauas([pohja], kam, false),
    kauas(taivasT.slice(1), kam, true, { alfa: 1.0, savy: [0.95, 1.0, 1.1] }),
    kauas(taivasY, kam, true, { alfa: 0.7, savy: [0.8, 0.85, 1.0] }),
    kauas(vaarat, kam, true, { alfa: 0.85, savy: [0.50, 0.58, 0.75], veny: 1.25, vesi: (o.hairio ?? 0) * 3 }),
    kauas(rannat, kam, true, { alfa: 0.94, savy: [0.40, 0.46, 0.66], veny: 1.2, vesi: 0.05 + (o.hairio ?? 0) * 2.5 }),
    o.peilit && kauas(o.peilit, kam, true, { alfa: 0.55, savy: [0.45, 0.55, 0.8], vesi: 0.12 + (o.hairio ?? 0) * 2 }),
    ky.heij, kuunSilta(kam, [kux, kuy]) ];
  const ranta = [
    kinos(1, -10.5, 6.5, 6.0, 0.8), kinos(2, -5.6, 3.8, 2.6, 0.42), kinos(3, -7.4, 0.8, 3.6, 0.55), kinos(4, 12.6, 0.4, 5.2, 0.75), kinos(5, 27, 20, 9, 1.1), kinos(6, -23, 26, 11, 1.3), kinos(7, -30, 48, 18, 1.9), kinos(8, 34, 46, 20, 1.3), kinos(9, 2, 52, 16, 0.7),
    kaisla(1, -5.3, 4.3, 2.3, 1.45), kaisla(2, -12.5, 13, 3.4, 1.7), kaisla(3, 14.5, 7.0, 3.0, 1.55), kaisla(4, 22.5, 19, 3.8, 1.7), kaisla(5, -17.5, 30, 5, 1.9),
    ...(o.etu || [kaisla(6, -4.6, -2.3, 1.7, 0.85), kinos(10, -5.6, -2.6, 3.4, 0.42)]) ];
  const metsa = [ [1, -37, 30, 12], [3, -32, 36, 9], [2, -43, 33, 14], [4, -27, 52, 8] ].map(([s, x, z, h]) => kuusiTaso(s, x, -0.15, z, h, { savy: [0.7, 0.75, 0.9] }));
  return maailma(o.V || V, MAA, [heij, jaatasot(), ohutJaa(), kauas([taivasY, taivasT.slice(1)], kam, false, { siirto: 600 }), vaarat, ky.talot, ky.valot, rannat, metsa, ranta, o.parvi, o.kull, o.lisat,
    o.sade && lumisade(o.sade.x, -0.1, o.sade.z, o.sade.r, o.sade.h, o.sade.n, { koko: o.sade.koko ?? 0.016, vaj: 0.31, aika: t, alfa: 0.85 })], o.pisteet || []);
}

// ================================================================ KULLERVO: kuun reunavalo, (raketin kulta) ja tuiskun lumi hartioilla ja repussa
const hahmoPaalle = (o = {}) => (c, HK, q) => {
  const t = new OffscreenCanvas(HK.w, HK.h); t.getContext('2d').drawImage(c.canvas, 0, 0);
  if (o.lumi) {
    const s = q.suuKuva || [HK.w / 2, HK.h / 2], l = new OffscreenCanvas(HK.w, HK.h), m = l.getContext('2d'); m.drawImage(t, 0, 0); m.globalCompositeOperation = 'source-in'; m.fillStyle = '#EDF4FF'; m.fillRect(0, 0, HK.w, HK.h); m.globalCompositeOperation = 'destination-out'; m.drawImage(t, 0, o.lumi);
    m.fillStyle = '#000'; m.fillRect(0, s[1] + 200, HK.w, HK.h);
    m.globalCompositeOperation = 'destination-out'; m.fillStyle = '#000'; m.beginPath(); m.ellipse(s[0] - 25, s[1] - 55, 135, 135, 0, 0, 2 * PI); m.fill();   // ei kasvoihin eikä tukkaan
    for (const k of [q.otteet?.E, q.otteet?.T]) if (k) { m.beginPath(); m.arc(k[0], k[1], 0.6 * q.Hpx, 0, 2 * PI); m.fill(); }
    c.save(); c.globalCompositeOperation = 'source-atop'; c.drawImage(l, 0, 0); const R = rnd(12); for (let i = 0; i < 230; i++) { const x = s[0] - 320 + 360 * R(), y = s[1] + 50 + 200 * R() * R(); if (x > s[0] - 40 && y < s[1] + 110) continue; c.fillStyle = al('#F2F7FF', 0.5 + 0.45 * R()); c.beginPath(); c.arc(x, y, 1.2 + 2.6 * R() * R(), 0, 2 * PI); c.fill(); } c.restore();
  }
  reunavalo(c, t, HK.w, HK.h, -7, -6, '#BFD6FF', 0.6, 3);
  if (o.kulta) { reunavalo(c, t, HK.w, HK.h, 17, -6, '#FFB040', o.kulta, 3); reunavalo(c, t, HK.w, HK.h, 7, -2, '#FFDC90', o.kulta, 1); }
};

// ---- hiutale kämmenellä: ehjä kuusisakarainen lumikide ----
function hiutaleKuva(c, w, h) {
  c.translate(w / 2, h / 2); c.lineCap = 'round';
  const sakarat = (lev, v) => { c.strokeStyle = v; c.lineWidth = lev; for (let i = 0; i < 6; i++) { c.save(); c.rotate(i * PI / 3); c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -222); c.moveTo(-68, -186); c.lineTo(0, -122); c.lineTo(68, -186); c.stroke(); c.restore(); } };
  sakarat(60, 'rgba(24,52,128,0.92)'); sakarat(30, '#FFFFFF');
}
const hiutale = (x, y, z, s) => [ { l: 'kehra', x, y, z: z + 0.001, r: s * 0.9, v: [0.10, 0.18, 0.36, 0.30], pot: 2.2 },
  { l: 'kuva', kuva: kuva('sula_hiutale', 512, 512, hiutaleKuva), x, y: y - s * 0.3, z, w: s, h: s * 0.6, omavalo: 1, savy: [1.3, 1.35, 1.45], sumuK: 0 } ];

// ================================================================ OTOKSET
// hänen paikkansa rannalla (leikkaa: polvillaan maanpinnan alle jäävä kengänkärki ei näy)
const HX = -2.72, HZ = 0;
const hahmo = (nimi, tr, asento, o = {}) => kullervo(nimi, tr, { x: o.x ?? HX, y: o.y ?? -0.04, z: HZ, asento, suunta: 1, omavalo: o.omavalo ?? 0.22, paalle: hahmoPaalle(o), avain: o.avain, lamppu: 0.001, leikkaa: o.leikkaa,  kuura: o.kuura, iso: o.iso, til: 0.45 });
const hengita = (A, t, k = 1) => ({ ...A, s2: A.s2 + 0.9 * k * Math.sin(t * 1.55), kaula: A.kaula - 0.7 * k * Math.sin(t * 1.55 - 0.5), olat: (A.olat || 0) + 0.035 * k * (1 + Math.sin(t * 1.55)) });
const huurut = (k, t, voima, pit = 0.7) => voima > 0.02 && huuru(k.suu, 1, voima * (0.25 + 0.75 * Math.max(0, Math.sin(t * 1.55))), { pit });
const silmat = (ilme, auki, o = {}) => ({ ...ilme, luomiAukko: (ilme.luomiAukko ?? 0.5) * auki, ...o });
const kuunPaikka = { kuu: [-0.95, 0.52], otava: [0.30, 0.76] };
// tuiskun jäännös: verho, joka putoaa 0,85 sekunnissa (ei häivy), takaa paljastuu kirkas yö
function verhoKuva(c, w, h) {
  const R = rnd(52), reuna = h * 0.17, Y = (x) => reuna * (1 + 0.16 * Math.sin(x / w * 9) + 0.10 * Math.sin(x / w * 23 + 2));
  c.filter = 'blur(90px)'; c.fillStyle = lg(c, 0, reuna, 0, h, [[0, '#8C9FC4'], [0.35, '#A9BAD8'], [1, '#8598BF']]); c.beginPath(); c.moveTo(-60, h + 60); for (let i = 0; i <= 40; i++) c.lineTo(i * w / 40, Y(i * w / 40)); c.lineTo(w + 60, h + 60); c.fill(); c.filter = 'none';
  for (let i = 0; i < 260; i++) { const x = R() * w, y = Y(x) + (h - Y(x)) * R(), L = 40 + 180 * R(); c.strokeStyle = al('#E8F0FF', 0.10 + 0.28 * R()); c.lineWidth = 3 + 16 * R() * R(); c.lineCap = 'round'; c.beginPath(); c.moveTo(x, y); c.lineTo(x + L * 0.18, y + L); c.stroke(); }
  for (let i = 0; i < 4200; i++) { const x = R() * w, y = Y(x) * 0.2 + (h - Y(x) * 0.2) * Math.pow(R(), 0.9), r = 1.5 + 7 * R() * R(); c.fillStyle = al('#F4F8FF', 0.35 + 0.55 * R()); c.beginPath(); c.arc(x, y, r, 0, 2 * PI); c.fill(); }
}
function verho(kam, t, t0) {
  const u = (t - t0) / 0.85; if (u >= 1) return [];
  const d = 0.7, s = kam.f * d, hauta = 1.75 - 3.55 * Math.pow(Math.max(0, u), 1.5), H = 5.2, ylin = hauta + 0.17 * H, [x, y] = ruutu(kam, kam.z + d, kam.sx || 0, ylin - H);
  return [{ l: 'kuva', kuva: kuva('sula_verho', 1600, 2048, verhoKuva), x, y, z: kam.z + d, w: 4.2 * s, h: H * s, omavalo: 1, sumuK: 0, til: 0, alfa: 0.74 }];
}
const liuku = (t, t0, t1) => smooth(t0 - 0.6, t1 + 0.6, t);

function o10A(S, t, tr, o) {
  const u = liuku(t, o.t0, o.t0 + 5), kam = { x: 0.2 - 0.25 * u, y: 2.0 - 0.12 * u, z: -7.5 + 0.75 * u, f: 0.37, sy: 0.02, kohd: 8.4, aukko: 3 };
  const nousu = smoother(389.2, 393.3, tr), P = kumpuun(0.84 - 0.18 * nousu), A = hengita({ ...P, ilme: silmat(P.ilme, smooth(389.3, 390.9, tr)) }, tr);
  const k = hahmo('10a', tr, A, { kuura: 0.8, lumi: 24 });
  return { maailma: sulaMaailma({ kam, ...kuunPaikka, kylaX: 1.0, hairio: hairio(t), parvi: parvi(t, tr, kam, { hairio: hairio(t) }), peilit: k.tasot,
    kull: [k.tasot, huurut(k, tr, smooth(389.0, 390.5, tr), 0.8)], lisat: [varina(t), verho(kam, t, o.t0)],
    sade: tr < 393.6 && { x: 0, z: -1, r: 9, h: 6, n: Math.round(lerp(1400, 40, smooth(388.3, 392.6, tr))), koko: 0.020 }, pisteet: [piste(HX + 1.3, 1.5, -1.0, lin('#BCD6FF'), 0.55, 1.6)] }, t), kam };
}
function o10B(S, t, tr, o) {
  const u = liuku(t, o.t0, 398.2), kam = { x: -1.05 - 0.08 * u, y: 1.35 - 0.06 * u, z: -4.0 + 0.3 * u, f: 0.37, sy: 0.16, kohd: 4.0, aukko: 4 };
  const nousu = smoother(o.t0 + 0.2, o.t0 + 3.2, tr), P = kumpuun(0.66 - 0.16 * nousu);
  const viime = pisarat(S).filter((q) => q.t <= tr + 0.5).pop(), nyok = viime ? Math.exp(-(((tr - viime.t) / 0.45) ** 2)) : 0;
  const A = hengita({ ...P, paa: P.paa + 7 * nyok - 9 * smooth(o.t0 + 2.5, o.t0 + 4, tr), ilme: sekoita(P.ilme, { ...ILMEET.ihmetys, katseY: 0.6, katseX: 0.45 }, smooth(o.t0 + 1, o.t0 + 3, tr)) }, tr);
  const kuura = lerp(0.8, 0.32, smooth(o.t0 + 0.4, o.t0 + 2.6, tr)), k = hahmo('10b', tr, A, { kuura, lumi: Math.round(lerp(24, 14, nousu)) });
  return { maailma: sulaMaailma({ kam, ...kuunPaikka, parvi: parvi(t, tr, kam), peilit: k.tasot,
    kull: [k.tasot, huurut(k, tr, 0.9), varise(t, o.t0 + 0.6, HX, 0.72, -0.05)], lisat: renkaat(S, t),
    sade: { x: HX + 2, z: 2.5, r: 5, h: 3, n: 30, koko: 0.012 }, pisteet: [piste(HX + 1.2, 1.3, -0.9, lin('#C4DAFF'), 0.6, 1.2)] }, t), kam };
}
// hiutale laskeutuu kämmenelle täsmälleen näppäyksen hetkellä (399,93)
function o10C(S, t, tr, o) {
  const osuma = S.ev.pizz_vuoro.filter((e) => e.t > o.t0 + 1.3).find((e) => e.voima01 > 0.7)?.t ?? o.t0 + 1.7;
  const u = liuku(t, o.t0, 405.87), kam = { x: HX + 0.66 - 0.05 * u, y: 1.03, z: -2.42 + 0.24 * u, f: 0.37, sy: 0.30, kohd: 2.3, aukko: 7 };
  const nosto = smoother(o.t0, o.t0 + 1.35, tr), P = kantapaillaKammen(nosto), pidatys = smooth(o.t0 + 0.6, o.t0 + 1.2, tr);
  const ihme = smooth(osuma - 0.1, osuma + 0.6, tr), A = hengita({ ...P, paa: P.paa - 3 * ihme, ilme: sekoita(P.ilme, { ...ILMEET.ihmetys, katseY: 0.75, katseX: 0.3, suuAukko: 0.12, leukaAlas: 0.08 }, ihme) }, tr, 1 - 0.92 * pidatys);
  const k = hahmo('10c', tr, A, { kuura: 0, lumi: 14, omavalo: 0.28, iso: { k: 1.5, x: 0.25, y: 0.75 } });
  const E = k.E || [HX + 0.55, 0.9, 0], d = t - osuma, kx = E[0] + 0.01 + (d < 0 ? 0.07 * Math.sin(d * 2.6) * Math.min(1, -d) : 0), ky = E[1] + 0.012 + (d < 0 ? -d * 0.21 : 0);
  return { maailma: sulaMaailma({ kam, ...kuunPaikka, kylaX: 1.0, parvi: parvi(t, tr, kam), peilit: k.tasot, etu: [],
    kull: [k.tasot, d > -2.4 && hiutale(kx, ky, E[2] - 0.03, 0.052), huurut(k, tr, 0.6 * (1 - pidatys), 0.45)], lisat: renkaat(S, t),
    sade: { x: HX + 2, z: 2.8, r: 5, h: 3, n: 18, koko: 0.011 }, pisteet: [piste(E[0] + 0.35, E[1] + 0.55, -0.7, lin('#C4DAFF'), 0.95, 0.75), piste(E[0], E[1] + 0.12, -0.12, lin('#D6E6FF'), 0.45, 0.16)] }, t), kam };
}
function o10D(S, t, tr, o) {
  const u = liuku(t, o.t0, 415.1), kam = { x: -0.92 - 0.10 * u, y: 0.50, z: -4.15 + 0.55 * u, f: 0.37, sy: -0.10, kohd: 4.2, aukko: 4 };
  const sulje = smoother(AALTO_T - 0.2, AALTO_T + 0.7, tr), lasku = smoother(414.3, 415.9, tr), P = kantapaillaKammen(1 - lasku), lepo = smooth(o.t0 + 1.0, o.t0 + 5, tr);
  const nyrkki = sekoitaAsento(P, { ...P, kE: 1.3 }, sulje * (1 - lasku));
  const A = hengita({ ...nyrkki, paa: P.paa - 14 * smooth(o.t0 + 0.4, o.t0 + 2.2, tr) * (1 - lasku), ilme: sekoita({ ...ILMEET.ihmetys, katseY: 0.3, katseX: 0.55 }, { ...ILMEET.lepo, katseY: 0.3, katseX: 0.45 }, lepo) }, tr);
  const k = hahmo('10d', tr, A, { kuura: 0, lumi: 14 });
  const E = k.E;
  return { maailma: sulaMaailma({ kam, ...kuunPaikka, parvi: parvi(t, tr, kam), peilit: k.tasot, etu: [kinos(10, -3.6, -1.5, 2.2, 0.26)],
    kull: [k.tasot, E && hiutale(E[0] + 0.01, E[1] + 0.01, E[2] - 0.03, 0.042), huurut(k, tr, 0.6)], lisat: [renkaat(S, t), aalto(t)],
    pisteet: [piste(HX + 1.2, 1.2, -0.9, lin('#C4DAFF'), 0.5, 1.2)] }, t), kam };
}
// istuu kantapäillään, kädet ristissä samalla polvella (kaukokäsi hieman edempänä)
const lepoKadet = () => { const K = TOIMINNOT.kadetPolvilla(1, { pohja: kantapaillaKammen(0) }); return { ...K, ikT: [K.ikE[0] + 0.2, K.ikE[1] + 0.07, K.ikE[2], K.ikE[3]], zT: 0.3 }; };
function o10E(S, t, tr, o) {
  const u = smooth(o.t0 - 1, 427.1, t), kam = { x: -1.82 - 0.06 * u, y: 0.92, z: -2.85 + 0.22 * u, f: 0.37, sy: 0.10, kohd: 2.75, aukko: 5 };
  const painuu = smoother(o.t0 + 1.0, 424.5, tr), K = lepoKadet();
  const A = hengita({ ...K, s2: K.s2 + 7 * painuu, kaula: K.kaula + 9 * painuu, paa: K.paa - 8 + 26 * painuu, olat: 0.1 - 0.1 * painuu,
    ilme: silmat({ ...ILMEET.lepo, katseY: 0.4 + 0.4 * painuu }, 1 - smoother(422.0, 423.95, tr)) }, tr, 1 - 0.55 * painuu);
  const k = hahmo('10e', tr, A, { kuura: Math.round(smooth(422.6, 427.2, tr) * 14) / 20, lumi: Math.round(lerp(14, 26, smooth(421.5, 427.0, tr))) });
  return { maailma: sulaMaailma({ kam, ...kuunPaikka, kylaX: 1.0, parvi: parvi(t, tr, kam), peilit: k.tasot, etu: [],
    kull: [k.tasot, huurut(k, tr, lerp(0.8, 0.22, painuu), 0.6)], pisteet: [piste(HX + 1.3, 1.3, -0.9, lin('#C4DAFF'), 0.55, 1.3)] }, t), kam };
}
// halkeama kantavassa jäässä: kaukaa vasemmalta rantaa pitkin hänen eteensä (maailman x, z)
const HALKEAMA = (() => {
  const R = rnd(83), K = [[-26, 58], [-19, 38], [-17.5, 23], [-10, 11], [-6.0, 6.2], [-4.0, 3.5], [-3.5, 1.7], [-2.75, 0.45], [-2.85, -0.35], [-2.3, -0.95]], ps = [K[0]];
  for (let i = 1; i < K.length; i++) { const [a, b] = [K[i - 1], K[i]], L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(3, Math.round(L / (b[1] > 8 ? 1.6 : 0.28))); for (let j = 1; j <= n; j++) { const u = j / n, k = j < n ? (j % 2 ? 1 : -1) * (0.35 + 0.65 * R()) * Math.min(0.55, L / n * 0.3) : 0; ps.push([lerp(a[0], b[0], u) - (b[1] - a[1]) / L * k, lerp(a[1], b[1], u) + (b[0] - a[0]) / L * k]); } }
  let s = 0; return ps.map((p, i) => ({ p, s: i ? (s += Math.hypot(p[0] - ps[i - 1][0], p[1] - ps[i - 1][1]) / ((p[1] + ps[i - 1][1]) / 2 + 4.5)) : 0 }));   // s = matka ruudulla
})();
function sarokuva(c, w, h) {
  c.fillStyle = 'rgba(200,222,255,0.7)'; polku(c, [[0, h * 0.5], [w * 0.12, h * 0.04], [w * 0.88, h * 0.04], [w, h * 0.5], [w * 0.88, h * 0.96], [w * 0.12, h * 0.96]]); c.fill();
  c.fillStyle = '#030A1E'; polku(c, [[0, h * 0.5], [w * 0.08, h * 0.12], [w * 0.92, h * 0.12], [w, h * 0.5], [w * 0.92, h * 0.88], [w * 0.08, h * 0.88]]); c.fill();
}
function halkeama(t) {
  const x = (t - aika('vaara_alku')) / 1.0; if (x < 0) return [];
  const koko = HALKEAMA[HALKEAMA.length - 1].s, karki = koko * clamp(x), out = [], k = kuva('sula_saro', 256, 64, sarokuva);
  const pala = (a, b, lev, i) => { const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz); out.push({ l: 'leima', kuva: k, z: 80 + 0.0001 * i, x: (a[0] + b[0]) / 2, pz: (a[1] + b[1]) / 2, w: L * 1.22, d: lev, kier: Math.atan2(dz, dx), alfa: 1 }); };
  for (let i = 1; i < HALKEAMA.length; i++) {
    const A = HALKEAMA[i - 1], B = HALKEAMA[i]; if (A.s >= karki) break;
    const u = clamp((karki - A.s) / (B.s - A.s)), b = [lerp(A.p[0], B.p[0], u), lerp(A.p[1], B.p[1], u)], lev = clamp(0.085 + 0.045 * A.p[1], 0.085, 1.7);
    pala(A.p, b, lev, i);
    if (i % 7 === 3 && u === 1) { const s = i % 2 ? 1 : -1, L = 0.35 + 0.03 * Math.max(0, B.p[1]); pala(B.p, [B.p[0] - L, B.p[1] + s * L * 0.7], lev * 0.45, i + 0.5); }
    if (x < 1 && u < 1) out.push({ l: 'kehra', x: b[0], y: 0.08, z: b[1], r: 0.14 + 0.012 * Math.max(0, b[1]), ry: 0.10 + 0.01 * Math.max(0, b[1]), v: [0.95, 1.05, 1.25, 0.9], pot: 1.4 });
  }
  return out;
}
// polvillaan jalat rennosti: jalkapöytä lumessa. Polvi pysyy, nilkka lasketaan säären pituuden päähän sen taakse.
function jalatMaahan(P) {
  const k = luuranko(P), o = { ...P };
  for (const [K, N, j] of [['KE', 'AE', 'jE'], ['KT', 'AT', 'jT']]) { const L = Math.hypot(k[N][0] - k[K][0], k[N][1] - k[K][1]), dy = clamp((0.26 - k[K][1]) / L, -0.9, 0.9); o[j] = [k[K][0] - L * Math.sqrt(1 - dy * dy), k[K][1] + dy * L, 176]; }
  return o;
}
// polvilta seisomaan: etujalka eteen (toinen polvi maassa), paino sille, ylös
function nousuAsento(B, tr) {
  const P0 = aika('vaara_alku_paisuu');
  if (tr <= P0 - 0.75) return B;
  const S0 = ASENNOT.seisoo, maa = S0.jT[1];
  const puoli = { ...B, lx: -0.1, ly: 2.25, s1: 10, s2: 18, kaula: 18, jE: [1.15, maa, 0] };
  const kyykky = { ...S0, lx: 0.15, ly: 3.0, lk: 0, s1: 24, s2: 34, kaula: 26, paa: 8, jE: [1.05, maa, 0], jT: [-0.75, maa + 0.25, 30], vE: [30, 30, 8], vT: [14, 22, 6] };
  const ylos = seisoAsento();
  const u1 = smoother(P0 - 0.75, P0 - 0.25, tr), u2 = smoother(P0 - 0.3, P0, tr), u3 = smoother(P0, P0 + 0.8, tr);
  return u3 > 0 ? sekoitaAsento(kyykky, ylos, u3) : u2 > 0 ? sekoitaAsento(puoli, kyykky, u2) : sekoitaAsento(B, puoli, u1);
}
function o10F(S, t, tr, o) {
  const kumu = aika('vaara_alku'), keinuu = aika('vaara_alku_keinuu'), paisuu = aika('vaara_alku_paisuu');
  const u = smoother(keinuu - 0.25, paisuu + 1.2, t), kam = { x: -0.95 + 0.10 * u, y: 1.25, z: -4.55, f: 0.37, sy: 0.08, kohd: 4.6, aukko: 4 }, kylaX = 1.0;
  const nousee = smoother(keinuu, keinuu + 1.0, tr), herää = smoother(kumu - 0.05, kumu + 0.3, tr), P0 = kumpuun(0.5 * (1 - nousee)), P = sekoitaAsento(P0, jalatMaahan(P0), nousee);
  const alku = lepoKadet(), B = sekoitaAsento({ ...alku, s2: alku.s2 + 7, kaula: alku.kaula + 9, paa: alku.paa + 18, olat: 0 }, P, smoother(kumu + 0.9, keinuu, tr));
  const paatos = smooth(paisuu - 1.2, paisuu - 0.4, tr), huojuu = smooth(keinuu + 0.2, keinuu + 0.7, tr) * (1 - smooth(paisuu - 0.8, paisuu - 0.3, tr)), h = Math.sin((tr - keinuu - 0.2) * 4.6) * huojuu;
  const alas = smooth(kumu + 0.35, kumu + 0.9, tr) * (1 - smooth(keinuu + 0.6, keinuu + 1.2, tr));   // katse halkeamaan
  const ilme = silmat(sekoita(sekoita({ ...ILMEET.ihmetys, katseY: -0.2, katseX: 0.5 }, { ...ILMEET.ihmetys, katseY: 0.9, katseX: 0.25 }, alas), { ...ILMEET.paatos, katseY: 0, katseX: 0.5 }, paatos), herää, {});
  const C = nousuAsento(B, tr);
  const paa = lerp(lerp(lerp(C.paa, -12, herää * (1 - paatos)), 24, alas), 2, paatos);
  const A = hengita({ ...C, lx: C.lx + 0.28 * h, s1: C.s1 + 6 * h, s2: C.s2 + 10 * h, paa, ilme }, tr);
  const kuura = Math.round((1 - smooth(keinuu - 0.4, keinuu + 1.3, tr)) * 14) / 20;
  const k = hahmo('10f', tr, A, { x: HX + 0.05, kuura, lumi: Math.round(lerp(22, 12, nousee)) });
  return { maailma: sulaMaailma({ kam, ...kuunPaikka, kylaX, parvi: parvi(t, tr, kam), peilit: k.tasot, etu: [kinos(10, -4.4, -1.9, 2.2, 0.30)],
    kull: [k.tasot, huurut(k, tr, 0.8, 0.7), varise(t, keinuu + 0.3, HX + 0.1, 0.85, -0.06)], lisat: halkeama(t),
    pisteet: [piste(HX - 0.3, 1.8, -1.2, lin('#AFC8FF'), 0.45, 1.4)] }, t), kam };
}
// ---- ohut jää rannan ja avoveden välissä: harmaansininen kaista, terävä reuna; painuu askelissa, vesi nousee reunan yli, ei säröjä ----
// neljä raskasta askelta oikealle ja nopea paluu: hetket vaara_alku_paisuu-ankkurista
const ASKEL = [1.53, 2.23, 2.83, 3.53], PALUU = 4.63, askelT = (i) => aika('vaara_alku_paisuu') + ASKEL[i];
const painuma = (t) => [0.022, 0.022, 0.028, 0.033].reduce((a, k, i) => a + k * smoother(askelT(i) - 0.1, askelT(i) + 0.3, t), 0) * (1 - smoother(aika('vaara_alku_paisuu') + PALUU - 0.1, aika('vaara_alku_paisuu') + PALUU + 0.55, t));
const RANTA_VAS = rantaP.filter(([x, z]) => x > -3.6 && x < 0.3 && z > -2.4 && z < 4).sort((a, b) => a[1] - b[1]);
const reunaX = (z) => { const i = RANTA_VAS.findIndex((p) => p[1] >= z); if (i <= 0) return RANTA_VAS[i < 0 ? RANTA_VAS.length - 1 : 0][0]; const [a, b] = [RANTA_VAS[i - 1], RANTA_VAS[i]]; return lerp(a[0], b[0], (z - a[1]) / (b[1] - a[1] || 1)); };
const JA = { x0: -3.6, x1: 3.6, z0: -3.3, z1: 3.9 }, JALKAX = -1.88;
function ohutJaa() {
  const k = kuva('sula_ohutjaa', 2160, 2160, (c, w, h) => {
    const PM = 300, X = (x) => (x - JA.x0) * PM, Y = (z) => (JA.z1 - z) * PM, sisa = [], ulko = [], R = rnd(31);
    const jono = [...rantaP.slice(308), ...rantaP.slice(0, 57)], N = jono.length - 1;   // eturanta vasemmalta oikealle, leveys rannan normaalin suuntaan
    const kohta = (i, d) => { const a = jono[Math.max(0, i - 2)], b = jono[Math.min(N, i + 2)], L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [X(jono[i][0] - (b[1] - a[1]) / L * d), Y(jono[i][1] + (b[0] - a[0]) / L * d)]; };
    jono.forEach((_, i) => { const kapenee = smooth(0, 14, i) * (1 - smooth(N - 14, N, i)); sisa.push(kohta(i, -0.10 * kapenee)); ulko.push(kohta(i, (0.42 + 0.03 * (R() - 0.5) + 0.025 * Math.sin(i * 0.5)) * kapenee)); });
    const ala = () => { c.beginPath(); sisa.forEach(([x, y], i) => c[i ? 'lineTo' : 'moveTo'](x, y)); for (let i = ulko.length - 1; i >= 0; i--) c.lineTo(...ulko[i]); c.closePath(); };
    ala(); c.fillStyle = 'rgba(156,184,222,0.92)'; c.fill();
    c.save(); ala(); c.clip(); c.lineCap = 'round';
    for (let i = 0; i < 120; i++) { const z = JA.z0 + (JA.z1 - JA.z0) * R(), x = reunaX(z) + 0.5 * R(), L = 0.04 + 0.14 * R(); c.strokeStyle = al(R() < 0.5 ? '#B9CCEC' : '#5C79AE', 0.45); c.lineWidth = 3 + 7 * R(); c.beginPath(); c.moveTo(X(x), Y(z)); c.lineTo(X(x + L), Y(z - 0.02)); c.stroke(); }
    c.restore();
    c.strokeStyle = 'rgba(214,232,255,0.95)'; c.lineWidth = 7; c.lineJoin = 'round'; c.beginPath(); ulko.forEach(([x, y], i) => c[i ? 'lineTo' : 'moveTo'](x, y)); c.stroke();
  });
  return { l: 'maa', z: 1999, rect: [JA.x0, JA.z0, JA.x1, JA.z1], kuva: k, verkko: [60, 90], timantti: 0 };
}

// varisevat kuurahiutaleet: irtoavat hartioilta ja tukasta, putoavat painovoimalla
// vesi ohuen jään päällä: ulkoreunalta sisään leviävä tumma lammikko (vaalea raja) ja saappaiden päälle nouseva pinta
function lammikko(c, w, h) {
  const R = rnd(14), ps = [[0.98, 0.30], [0.80, 0.12], [0.55, 0.05], [0.36, 0.16], [0.20, 0.13], [0.13, 0.30], [0.04, 0.45], [0.12, 0.60], [0.09, 0.74], [0.27, 0.84], [0.48, 0.96], [0.74, 0.86], [0.98, 0.70]].map(([x, y]) => [w * x, h * y]);
  kaari(c, ps); c.fillStyle = lg(c, 0, 0, w, 0, [[0, 'rgba(34,70,128,0.88)'], [0.6, 'rgba(12,28,66,0.94)'], [1, 'rgba(8,18,46,0)']]); c.fill();
  c.strokeStyle = lg(c, 0, 0, w, 0, [[0, 'rgba(232,244,255,0.95)'], [0.55, 'rgba(232,244,255,0.75)'], [0.95, 'rgba(232,244,255,0)']]); c.lineWidth = 7; kaari(c, ps); c.stroke();
  c.strokeStyle = al('#9FC0EE', 0.5); c.lineWidth = 4; c.lineCap = 'round'; for (let i = 0; i < 16; i++) { const x = w * (0.22 + 0.5 * R()), y = h * (0.2 + 0.6 * R()); c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + w * 0.05, y + h * 0.015, x + w * 0.1, y); c.stroke(); }
}
function pintaKuva(c, w, h) {   // matala vedenpinta: läpikuultava kaistale ja väreviivat saappaiden kohdalla
  c.fillStyle = lg(c, 0, 0, w, 0, [[0, 'rgba(40,78,140,0)'], [0.2, 'rgba(40,78,140,0.82)'], [0.8, 'rgba(40,78,140,0.82)'], [1, 'rgba(40,78,140,0)']]); c.fillRect(0, h * 0.18, w, h * 0.55);
  c.lineCap = 'round'; c.strokeStyle = 'rgba(225,240,255,0.95)'; c.lineWidth = h * 0.09; for (const [a, b, y] of [[0.07, 0.24, 0.24], [0.33, 0.52, 0.16], [0.60, 0.72, 0.22], [0.80, 0.94, 0.17], [0.16, 0.36, 0.62], [0.62, 0.84, 0.66]]) { c.beginPath(); c.moveTo(w * a, h * y); c.lineTo(w * b, h * y); c.stroke(); }
}
const vesikalvo = (t) => { const k = painuma(t) / 0.105; if (k < 0.02) return []; const lev = 0.30 + 0.75 * k; return [{ l: 'leima', kuva: kuva('sula_lammikko', 512, 512, lammikko), z: 80.5, x: reunaX(0) + 0.62 - lev / 2, pz: 0, w: lev, d: 0.8 + 1.1 * k, alfa: smooth(0, 0.2, k) }]; };
// pinta saappaiden edessä: jää on painunut jalkojen alta veden alle
const vesipinta = (t, x) => { const p = painuma(t); if (p < 0.008) return []; return [{ l: 'kuva', kuva: kuva('sula_pinta', 512, 128, pintaKuva), x, y: -p - 0.015, z: -0.04, w: 0.55 + p * 2, h: p * 0.9 + 0.02, omavalo: 1, sumuK: 0, til: 0 }]; };
function varise(t, t0, x, y, z) {
  const out = [], R = rnd(27);
  for (let i = 0; i < 46; i++) { const ax = x + (R() - 0.5) * 0.42, ay = y + (R() - 0.3) * 0.38, d = t - t0 - 0.7 * R(), vx = (R() - 0.5) * 0.35, r = 0.006 + 0.008 * R(); if (d < 0 || d > 1.4) continue; const py = ay - 0.9 * d * d; if (py < 0.02) continue; out.push({ l: 'kehra', x: ax + vx * d, y: py, z: z - 0.001 * (i % 5), r, v: [0.62, 0.70, 0.90, 0.85 * Math.min(1, d / 0.1) * (1 - d / 1.4)], pot: 0.8, lisa: 0 }); }
  return out;
}
// seisoo: etujalka hieman edessä (sama asento 10F:n lopussa ja 10G:ssä)
function seisoAsento() {
  const B = ASENNOT.seisoo, maa = B.jT[1];
  return { ...B, lx: -0.1, ly: 3.88, lk: 0, s1: 3, s2: 6, kaula: 10, paa: 8, jE: [0.45, maa, 0], jT: [-0.45, maa, 0], ilme: { ...ILMEET.paatos, katseY: 0.1, katseX: 0.5 } };
}
// jalkojen paikat rigin yksiköissä X0:sta (1 yksikkö = 0,24 m); jalka on ilmassa 0,4 s ennen iskua
function askelAsento(tr) {
  const B = seisoAsento(), maa = B.jT[1], P = 1.8 / 7.5, paluu = aika('vaara_alku_paisuu') + PALUU;
  const jalka = (x0, liikkeet, nousu) => { let x = x0, y = 0, kulma = 0; for (const [t1, x1, kesto, kork] of liikkeet) { if (tr <= t1 - kesto) break; const u = clamp((tr - t1 + kesto) / kesto), e = smoother(0, 1, u); x = lerp(x, x1, e); y = kork * Math.sin(PI * u); kulma = 10 * Math.sin(PI * u); } return [x, y, kulma]; };
  const T = jalka(-0.45, [[askelT(0), 1.05, 0.42, 0.55], [askelT(2), 2.35, 0.42, 0.55], [paluu, 0.1, 0.3, 0.45]]);
  const E = jalka(0.45, [[askelT(1), 1.75, 0.42, 0.55], [askelT(3), 2.8, 0.42, 0.55], [paluu + 0.35, 0.9, 0.3, 0.4]]);
  const runko = (q) => { const k = (e) => smoother(0, 1, clamp(e)); return ASKEL.reduce((a, d, i) => a + [0.75, 0.70, 0.65, 0.45][i] * k((q - askelT(i) + 0.45) / 0.6), 0) - 2.05 * k((q - paluu + 0.4) / 0.75); };
  const b = runko(tr), isku = [0, 1, 2, 3].reduce((a, i) => a + Math.exp(-(((tr - askelT(i) - 0.07) / 0.14) ** 2)), 0), sag = (x) => painuma(tr) * smooth(0.5, 1.2, x) / P;
  const perus = { ...B, lx: -0.1, ly: 3.82 - 0.22 * isku - painuma(tr) * 2, s1: B.s1 + 4 * isku, s2: B.s2 + 7 * isku, jE: [E[0] - b, maa - sag(E[0]) + E[1], E[2]], jT: [T[0] - b, maa - sag(T[0]) + T[1], T[2]] };
  const saikahdys = smooth(askelT(3), askelT(3) + 0.45, tr) * (1 - smooth(paluu + 0.3, paluu + 0.9, tr)), Tp = TOIMINNOT.tasapaino(1, { kallistus: -0.25 });
  const kadet = sekoitaAsento(perus, { ...perus, vE: Tp.vE, vT: Tp.vT, kE: Tp.kE, kT: Tp.kT, kPeiliE: Tp.kPeiliE, kPeiliT: Tp.kPeiliT, olat: Tp.olat }, saikahdys);
  return { asento: { ...kadet, paa: 4 + 18 * saikahdys, ilme: sekoita({ ...ILMEET.paatos, katseY: 0.05, katseX: 0.5 }, { ...ILMEET.ihmetys, katseY: 0.7, katseX: 0.4 }, saikahdys) }, dx: b * P };
}
function o10G(S, t, tr, o) {
  const u = smooth(o.t0 - 0.5, o.t0 + 5, t), kam = { x: -2.0 + 0.12 * u, y: 0.92, z: -3.45 + 0.10 * u, f: 0.37, sy: 0, kohd: 3.4, aukko: 4 };
  const Q = askelAsento(tr), A = hengita(Q.asento, tr, 0.6), X0 = HX + 0.30, x = X0 + Q.dx;
  const k = hahmo('10g', tr, A, { x, y: -0.015, kuura: 0, lumi: 10 });
  const rengas = [0, 1, 2, 3].map((i) => { const d = t - askelT(i); if (d < 0 || d > 2.0) return null; const v = d / 2.0, D = 0.2 + (0.5 + 0.2 * i) * v; return { l: 'leima', kuva: kuva('sula_rengas', 512, 512, rengasKuva), z: 81 + i * 0.01, x: reunaX(0) + 0.55 + D / 2, pz: 0.1 * i, w: D, d: D * 0.9, alfa: (0.55 + 0.15 * i) * (1 - v) }; });
  return { maailma: sulaMaailma({ kam, ...kuunPaikka, kylaX: 1.0, parvi: parvi(t, tr, kam), peilit: k.tasot, etu: [],
    kull: [k.tasot, vesipinta(tr, x), huurut(k, tr, 0.9, 0.45)], lisat: [halkeama(t), rengas, vesikalvo(tr)], pisteet: [piste(HX + 1.4, 1.4, -1.1, lin('#C4DAFF'), 0.6, 1.4)] }, t), kam };
}

export const otokset = [
  { id: '10A', alku: 'lautanen_2', f: o10A },
  { id: '10B', alku: 'pizzicatot', f: o10B },
  { id: '10C', alku: 'pizzicatot_yksin', f: o10C },
  { id: '10D', alku: ['S_teema', -0.03], f: o10D },        // cue subito_f_019
  { id: '10E', alku: ['puupuhaltimet_yksin', -0.01], f: o10E },   // cue subito_f_020
  { id: '10F', alku: 'vaara_alku', f: o10F },
  { id: '10G', alku: ['vaara_alku_paisuu', 1.25], f: o10G },   // hän nousee paisutuksella 10F:ssä, askel jäälle 10G:ssä
];
