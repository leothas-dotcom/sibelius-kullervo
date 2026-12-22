// paikat/sula.js – SULA: järven jäässä iso sula, jonka virta pitää auki; musta tyyni vesi, seitsemän laulujoutsenta, tähdet ja kuu (kohtaus 10).
// Peilikuva on oikea: vesi on reikä jäämaassa, ja sen alle piirretään maailma peilattuna pinnan y = 0 suhteen. Jotta peilikuva piirtyy ennen jäätä,
// se työnnetään kameran suunnassa 1000 m kauemmas (sama projektio, eri piirtojärjestys): kauas().
// Sula on ison erämaajärven virtapaikassa: juhlaan on vielä kilometrejä jäätä, kylästä näkyy vain pieni valorivi taivaanrannassa.
// Valonlähde: kuu (10c: lisäksi kultainen raketti). Ankkurit: A39 lau2 (tuisku lakkaa, 10a), pizzicatot_yksin (hiutale, 10b), vaara_alku (raketti, 10c).
import * as I from '../ilta.js';
const { kuva, lin, ker, M, VALO, KULTA, LAMPPU, taivas, vaaraTaso, kuusiTaso, kinosTaso, raketti, kullervo, huuru, lumisade, maailma, piste, ASENNOT, TOIMINNOT, rnd } = I;
const { lg, rg, al, kaari, polku, lumipallo } = M, PI = Math.PI;
let TEOT = null; try { TEOT = await import('../teot.js'); } catch { TEOT = null; }   // toisen agentin asennot; puuttuessa varalla seisova kämmen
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

// ================================================================ LAULUJOUTSEN (maalaus 900 x 800, vesiraja y = 640, 500 px = 1 m; perusasento katsoo vasemmalle)
const ASENTO = {   // kaula: keskiviivan bezier [tyvi, o1, o2, niska]; pää: [x, y, kulma] (kulma: nokan suunta, rad; PI = vasemmalle)
  pysty:  { k: [[300, 540], [120, 500], [350, 330], [262, 222]], p: [252, 215, PI - 0.20] },
  ylpea:  { k: [[300, 540], [130, 470], [330, 300], [250, 170]], p: [240, 160, PI - 0.02] },
  kumara: { k: [[292, 545], [150, 520], [210, 340], [160, 380]], p: [155, 388, PI * 0.70] },
  nukkuu: { k: [[300, 545], [170, 440], [270, 300], [390, 420]], p: [396, 438, 0.30] },
  taipuu: { k: [[300, 545], [130, 490], [300, 320], [210, 300]], p: [202, 303, PI * 0.82] },
};
const bez = (P, t) => [0, 1].map((i) => (1 - t) ** 3 * P[0][i] + 3 * t * (1 - t) ** 2 * P[1][i] + 3 * t * t * (1 - t) * P[2][i] + t ** 3 * P[3][i]);
function joutsenKuva(c, w, h, o) {
  const A = ASENTO[o.asento], peili = o.suunta > 0, R = rnd(o.siemen ?? 3), X = (x) => (peili ? w - x : x), VR = 640;
  const P = (ps) => ps.map(([x, y]) => [X(x), y]), muoto = (ps) => kaari(c, P(ps));
  c.save(); c.beginPath(); c.rect(0, 0, w, VR); c.clip();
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
  // lähisiipi: peitinhöyhenet ja pitkät siipisulat kerroksina perää kohti
  const sulka = (x0, y0, x1, y1, lev, v0, v1) => { const dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy), nx = -dy / L * lev, ny = dx / L * lev; c.beginPath(); c.moveTo(X(x0 + nx * 0.6), y0 + ny * 0.6); c.quadraticCurveTo(X(x0 + dx * 0.6 + nx * 1.2), y0 + dy * 0.6 + ny * 1.2, X(x1), y1); c.quadraticCurveTo(X(x0 + dx * 0.6 - nx * 1.2), y0 + dy * 0.6 - ny * 1.2, X(x0 - nx * 0.6), y0 - ny * 0.6); c.closePath(); c.fillStyle = lg(c, X(x0 + nx), y0 + ny, X(x0 - nx), y0 - ny, ny > 0 ? [[0, v1], [1, v0]] : [[0, v0], [1, v1]]); c.fill(); c.strokeStyle = al('#7E91BA', 0.38); c.lineWidth = 1.6; c.stroke(); };
  muoto([[315, 540], [370, 500], [470, 478], [580, 485], [690, 520], [720, 560], [600, 598], [450, 600], [355, 582]]); c.fillStyle = lg(c, 0, 478, 0, 600, [[0, '#FBFCFF'], [1, '#CCD8ED']]); c.fill();
  for (const [a, b, d, e, l] of [[560, 570, 790, 545, 15], [520, 552, 815, 525, 15], [500, 532, 832, 508, 15], [500, 512, 790, 500, 13]]) sulka(a, b, d, e, l, '#F4F7FD', '#B3C2E0');
  for (let r = 0; r < 4; r++) for (let i = 0; i < 6 - (r > 2 ? 2 : 0); i++) { const x = 360 + i * 46 + r * 17 + 8 * R(), y = 512 + r * 22 + i * 3; sulka(x, y - 4, x + 82, y + 12, 10, '#FFFFFF', '#D3DDF0'); }
  muoto([[310, 545], [360, 495], [460, 475], [570, 482], [640, 500], [540, 505], [430, 512], [370, 540]]); c.fillStyle = 'rgba(255,255,255,0.85)'; c.fill();
  // kaula: muuttuva leveys tyvestä niskaan
  const va = [], oi = []; for (let i = 0; i <= 40; i++) { const t = i / 40, p = bez(A.k, t), q = bez(A.k, Math.min(1, t + 0.01)), r = bez(A.k, Math.max(0, t - 0.01)), dx = q[0] - r[0], dy = q[1] - r[1], L = Math.hypot(dx, dy) || 1, lev = 24 + 54 * Math.pow(1 - t, 2.4); va.push([p[0] - dy / L * lev, p[1] + dx / L * lev]); oi.unshift([p[0] + dy / L * lev, p[1] - dx / L * lev]); }
  const kaulaP = () => { polku(c, P([...va, ...oi])); };
  kaulaP(); c.fillStyle = lg(c, X(150), 250, X(380), 560, peili ? [[0, '#E9EFF9'], [1, '#C9D6EC']] : [[0, '#FFFFFF'], [1, '#D2DDF1']]); c.fill();
  c.save(); kaulaP(); c.clip(); c.filter = 'blur(9px)'; c.strokeStyle = al('#8396BE', 0.55); c.lineWidth = 16; c.beginPath(); for (let i = 0; i <= 30; i++) { const t = i / 30, p = bez(A.k, t); const x = X(p[0]) + 16 + 16 * (1 - t), y = p[1] + 8; i ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke(); c.filter = 'none'; c.restore();
  // tyven sulautus rintaan
  c.save(); muoto(runko); c.clip(); const tv = A.k[0]; c.fillStyle = rg(c, X(tv[0] - 30), tv[1] + 22, 0, 95, [[0, 'rgba(246,249,255,0.95)'], [0.6, 'rgba(238,243,252,0.6)'], [1, 'rgba(238,243,252,0)']]); c.fillRect(0, 0, w, h); c.restore();
  // pää ja nokka (paikalliset: +x nokan suuntaan)
  const [px, py, kul] = A.p; c.save(); c.translate(X(px), py); c.rotate(peili ? PI - kul : kul); const alas = (peili ? PI - kul : kul), ylos = Math.cos(alas) >= 0 ? -1 : 1; c.scale(1, -ylos);
  c.beginPath(); c.moveTo(-26, -20); c.bezierCurveTo(-10, -36, 30, -34, 50, -14); c.lineTo(56, 2); c.bezierCurveTo(40, 22, 0, 30, -26, 16); c.bezierCurveTo(-36, 8, -36, -10, -26, -20); c.fillStyle = lg(c, 0, -34, 0, 30, [[0, '#FFFFFF'], [1, '#CBD7EE']]); c.fill();
  c.beginPath(); c.moveTo(38, -23); c.quadraticCurveTo(66, -17, 98, 0); c.quadraticCurveTo(118, 9, 112, 15); c.quadraticCurveTo(84, 18, 48, 13); c.quadraticCurveTo(36, -4, 38, -23); c.fillStyle = '#10131C'; c.fill();
  c.beginPath(); c.moveTo(38, -22); c.quadraticCurveTo(58, -18, 76, -9); c.lineTo(91, 4); c.quadraticCurveTo(70, 6, 46, 6); c.quadraticCurveTo(36, -6, 38, -22); c.fillStyle = lg(c, 0, -22, 0, 10, [[0, '#FFD94A'], [1, '#E0A018']]); c.fill();
  c.strokeStyle = '#10131C'; c.lineWidth = 4; c.lineCap = 'round'; c.beginPath(); c.moveTo(46, 5); c.quadraticCurveTo(80, 7, 110, 12); c.stroke();
  if (o.asento === 'nukkuu') { c.beginPath(); c.moveTo(16, -10); c.quadraticCurveTo(27, -3, 37, -11); c.stroke(); } else { c.fillStyle = '#0B0E18'; c.beginPath(); c.ellipse(27, -11, 5.5, 5, 0, 0, 2 * PI); c.fill(); c.fillStyle = '#EAF2FF'; c.beginPath(); c.arc(25.5, -12.5, 1.6, 0, 2 * PI); c.fill(); }
  c.restore();
  c.restore();
  // vesirajan kiilto ja varjo rungon alla
  c.fillStyle = rg(c, 0, 0, 0, 1, []); c.save(); c.translate(X(505), VR - 4); c.scale(300, 9); c.fillStyle = rg(c, 0, 0, 0, 1, [[0, 'rgba(20,36,76,0.75)'], [1, 'rgba(20,36,76,0)']]); c.beginPath(); c.arc(0, 0, 1, 0, 2 * PI); c.fill(); c.restore();
}
// reunavalo: kuvan oma ääriviiva valon puolelta (dx, dy = valon suunta canvasilla)
function reunavalo(c, lahde, w, h, dx, dy, vari, alfa, pehm = 2) {
  const o = new OffscreenCanvas(w, h), m = o.getContext('2d'); m.drawImage(lahde, 0, 0); m.globalCompositeOperation = 'source-in'; m.fillStyle = vari; m.fillRect(0, 0, w, h); m.globalCompositeOperation = 'destination-out'; m.filter = `blur(${pehm}px)`; m.drawImage(lahde, -dx, -dy); m.drawImage(lahde, -dx * 0.5, -dy * 0.5);
  c.save(); c.globalCompositeOperation = 'source-atop'; c.globalAlpha = alfa; c.drawImage(o, 0, 0); c.restore();
}
// joutsen maailmaan: x,z = rungon keskikohta vedessä; s = koko; kulta = raketin reunavalo oikealta
function joutsen(nimi, x, z, asento, suunta, o = {}) {
  const s = o.s ?? 1, w = 1.8 * s, h = 1.6 * s, kulta = o.kulta ?? 0, key = `sula_j_${asento}_${suunta}_${o.siemen ?? 1}_${kulta}`;
  const k = kuva(key, 900, 800, (c, a, b) => { const t = new OffscreenCanvas(a, b), m = t.getContext('2d'); m.lineCap = 'round'; joutsenKuva(m, a, b, { asento, suunta, siemen: o.siemen }); reunavalo(m, t, a, b, -9, -11, '#FFFFFF', 0.95, 3); if (kulta) { reunavalo(m, t, a, b, 17, -5, '#FFB93A', kulta, 4); reunavalo(m, t, a, b, 6, -2, '#FFE09A', kulta, 1); } c.drawImage(t, 0, 0); });
  return { nimi, x, z, s, asento, suunta, taso: { l: 'kuva', kuva: k, x, y: 0, ay: 0.2, z, w, h, omavalo: 0.20 + (o.omavalo ?? 0), savy: [1.06, 1.08, 1.12], til: 0.12 } };
}
// joutsenet tasoiksi: peilikuva, vana ja runko
function parvi(lista, kam) {
  const runko = [], peili = [], vana = [];
  for (const j of lista) {
    runko.push(j.taso); peili.push(...kauas([{ ...j.taso, omavalo: 0.35 }], kam, true, { alfa: 0.62, savy: [0.55, 0.66, 0.9], vesi: 0.10 }));
    const t = -j.suunta;   // vana jää taakse
    for (const [dx, dz, ww, d, a] of [[t * 0.95, 0.16, 1.5, 0.028, 0.34], [t * 1.15, -0.20, 1.8, 0.024, 0.28], [t * 1.9, 0.34, 1.4, 0.020, 0.16], [0.0, -0.12, 1.5, 0.035, 0.30]]) vana.push({ l: 'laikka', z: j.z + 0.01, x: j.x + dx * j.s, pz: j.z + dz * j.s, w: ww * j.s, d, kier: -dz * t * 0.25, v: [0.22, 0.34, 0.62, a], pot: 1.0, lisa: 1 });
  }
  return [peili, vana, runko];
}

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
const KYLA = [[-0.215, 3.4, 1], [-0.150, 2.2, 0.8], [-0.105, 2.9, 0.95], [-0.035, 2.0, 0.75], [0.012, 4.1, 1], [0.075, 2.4, 0.9], [0.150, 3.0, 0.7], [0.190, 2.1, 0.85]];
function kyla(kam, px) {
  const Z = 220, d = kam.f * (Z - kam.z), X = (p) => kam.x + (p - (kam.sx || 0)) * d, hy = kam.sy || 0, valot = [], R = rnd(91), heij = [];
  valot.push({ l: 'kehra', x: X(px), y: 3.5, z: Z + 0.5, r: 0.46 * d, ry: 0.11 * d, v: [0.42, 0.23, 0.10, 0.42], pot: 1.8 });
  for (const [dx, h, k] of KYLA) {
    const x = X(px + dx * 1.05); valot.push({ l: 'kehra', x, y: h, z: Z, r: 0.0105 * d, v: [1.5 * k, 0.80 * k, 0.28 * k, 0.85], pot: 1.6 }, { l: 'kehra', x, y: h, z: Z - 0.1, r: 0.0055 * d, v: [2.4 * k, 1.7 * k, 0.8 * k, 1], pot: 0.5 });
    for (let i = 0; i < 26; i++) { const u = i / 26, py = hy - 0.012 - u * 0.33 - 0.008 * R(), a = k * (1 - u) * (0.35 + 0.65 * R()), [wx, wy] = ruutu(kam, 3001, px + dx * 1.05 + (R() - 0.5) * 0.008, py), s = kam.f * (3001 - kam.z); heij.push({ l: 'kehra', x: wx, y: wy, z: 3001, r: (0.004 + 0.008 * R()) * s, ry: 0.0022 * s, v: [1.3 * a, 0.68 * a, 0.22 * a, 0.85 * a], pot: 0.8 }); }
  }
  return { valot, heij };
}

// kuu: reunavaraa kiekon ympärillä, jottei syväsumennus tee siitä neliötä
function kuuKiekko(c, w, h) { c.fillStyle = rg(c, w * 0.5, h * 0.5, 0, w * 0.30, [[0, '#FFFDF4'], [0.8, '#F1F2EE'], [1, '#D2DAE8']]); c.beginPath(); c.arc(w / 2, h / 2, w * 0.30, 0, 2 * PI); c.fill(); c.save(); c.clip(); c.filter = 'blur(6px)'; for (const [x, y, r] of [[0.41, 0.40, 0.080], [0.51, 0.36, 0.05], [0.57, 0.48, 0.068], [0.42, 0.56, 0.055], [0.53, 0.62, 0.038]]) { c.fillStyle = 'rgba(160,176,202,0.55)'; c.beginPath(); c.ellipse(w * x, h * y, w * r, w * r * 0.8, 0.4, 0, 2 * PI); c.fill(); } c.restore(); }
const kuuOma = (x, y, z, r) => I.kuuTaso(x, y, z, r).map((q) => q.l !== 'kuva' ? q : { ...q, kuva: kuva('sula_kuu', 512, 512, kuuKiekko), y: y - r * 1.667, w: r * 3.333, h: r * 3.333 });

// ================================================================ MAAILMA
function sulaMaailma(o, t) {
  const kam = o.kam, hy = kam.sy || 0, [kux, kuy] = o.kuu || [-0.62, 0.70], [ox, oy] = o.otava || [0.55, 0.74];
  const [mx, my] = ruutu(kam, 130, kux, kuy), [o1, o2] = ruutu(kam, 130, ox, oy), ss = kam.f * (130 - kam.z);
  const taivasT = taivas(V, 130, -2, 100, { tahdet: 1.15, w: 420 }).flat(9).filter(Boolean);
  const taivasY = [ I.otava(o1, o2, 130.2, 0.42 * ss, 0.9), kuuOma(mx, my, 130, 0.046 * ss) ].flat(9).filter(Boolean);
  const vaarat = VAARAT(), ky = kyla(kam, o.kylaX ?? 1.02);
  const rannat = [ rantaTaso(3, -54, 66, 88, 7.4), rantaTaso(7, -100, 150, 150, 9.0), rantaTaso(9, 250, 260, 160, 8.0) ];
  // peilikuvat (piirtyvät jään reiän läpi)
  const [bx0, by0] = ruutu(kam, 125, -2.2, -1.3), [bx1, by1] = ruutu(kam, 125, 2.2, hy + 0.02);
  const pohja = { l: 'kuva', kuva: kuva('sula_vesipohja', 8, 1024, vesiPohja), x: (bx0 + bx1) / 2, y: by0, z: 125, w: bx1 - bx0, h: by1 - by0, omavalo: 1, sumuK: 0 };
  const heij = [
    kauas([taivasT[0]], kam, false, { siirto: 6000 }), kauas([pohja], kam, false),
    kauas(taivasT.slice(1), kam, true, { alfa: 0.8, savy: [0.55, 0.6, 0.72] }),
    kauas(taivasY, kam, true, { alfa: 0.7, savy: [0.8, 0.85, 1.0] }),
    kauas(vaarat, kam, true, { alfa: 0.85, savy: [0.50, 0.58, 0.75], veny: 1.25, vesi: 0 }),
    kauas(rannat, kam, true, { alfa: 0.94, savy: [0.40, 0.46, 0.66], veny: 1.2, vesi: 0.05 }),
    ky.heij, kuunSilta(kam, [kux, kuy]) ];
  const ranta = [
    kinos(1, -10.5, 6.5, 6.0, 0.8), kinos(2, -5.6, 3.8, 2.6, 0.42), kinos(3, -7.4, 0.8, 3.6, 0.55), kinos(4, 12.6, 0.4, 5.2, 0.75), kinos(5, 27, 20, 9, 1.1), kinos(6, -23, 26, 11, 1.3), kinos(7, -30, 48, 18, 1.9), kinos(8, 34, 46, 20, 1.3), kinos(9, 2, 52, 16, 0.7),
    kaisla(1, -5.3, 4.3, 2.3, 1.45), kaisla(2, -12.5, 13, 3.4, 1.7), kaisla(3, 14.5, 7.0, 3.0, 1.55), kaisla(4, 22.5, 19, 3.8, 1.7), kaisla(5, -17.5, 30, 5, 1.9),
    ...(o.etu || [kaisla(6, -4.6, -2.3, 1.7, 0.85), kaisla(7, 6.8, -2.0, 2.0, 1.0), kinos(10, -5.6, -2.6, 3.4, 0.42), kinos(11, 8.6, -2.6, 3.8, 0.50)]) ];
  const metsa = [ [1, -37, 30, 12], [3, -32, 36, 9], [2, -43, 33, 14], [4, -27, 52, 8] ].map(([s, x, z, h]) => kuusiTaso(s, x, -0.15, z, h, { savy: [0.7, 0.75, 0.9] }));
  return maailma(o.V || V, MAA, [heij, jaatasot(), kauas([taivasY, taivasT.slice(1)], kam, false, { siirto: 600 }), vaarat, ky.valot, rannat, metsa, ranta, o.parvi && parvi(o.parvi, kam), o.kull, o.lisat,
    o.sade && lumisade(o.sade.x, -0.1, o.sade.z, o.sade.r, o.sade.h, o.sade.n, { koko: o.sade.koko ?? 0.016, vaj: 0.31, aika: t, alfa: 0.85 })], o.pisteet || []);
}

// ================================================================ KULLERVO: kuun reunavalo, (raketin kulta) ja tuiskun lumi hartioilla ja repussa
const hahmoPaalle = (o = {}) => (c, HK, q) => {
  const t = new OffscreenCanvas(HK.w, HK.h); t.getContext('2d').drawImage(c.canvas, 0, 0);
  if (o.lumi) {
    const s = q.suuKuva || [HK.w / 2, HK.h / 2], l = new OffscreenCanvas(HK.w, HK.h), m = l.getContext('2d'); m.drawImage(t, 0, 0); m.globalCompositeOperation = 'source-in'; m.fillStyle = '#EDF4FF'; m.fillRect(0, 0, HK.w, HK.h); m.globalCompositeOperation = 'destination-out'; m.drawImage(t, 0, o.lumi);
    m.fillStyle = '#000'; m.fillRect(0, s[1] + 200, HK.w, HK.h);
    m.globalCompositeOperation = 'destination-out'; m.fillStyle = '#000'; m.beginPath(); m.ellipse(s[0] - 25, s[1] - 55, 135, 135, 0, 0, 2 * PI); m.fill();   // ei kasvoihin eikä tukkaan
    c.save(); c.globalCompositeOperation = 'source-atop'; c.drawImage(l, 0, 0); const R = rnd(12); for (let i = 0; i < 230; i++) { const x = s[0] - 320 + 360 * R(), y = s[1] + 50 + 200 * R() * R(); if (x > s[0] - 40 && y < s[1] + 110) continue; c.fillStyle = al('#F2F7FF', 0.5 + 0.45 * R()); c.beginPath(); c.arc(x, y, 1.2 + 2.6 * R() * R(), 0, 2 * PI); c.fill(); } c.restore();
  }
  reunavalo(c, t, HK.w, HK.h, -7, -6, '#BFD6FF', 0.6, 3);
  if (o.kulta) { reunavalo(c, t, HK.w, HK.h, 17, -6, '#FFB040', o.kulta, 3); reunavalo(c, t, HK.w, HK.h, 7, -2, '#FFDC90', o.kulta, 1); }
};

// ---- hiutale kämmenellä: ehjä kuusisakarainen lumikide ----
function hiutaleKuva(c, w, h) {
  c.translate(w / 2, h / 2); c.lineCap = 'round';
  const sakara = (lev, v) => { c.strokeStyle = v; for (let i = 0; i < 6; i++) { c.save(); c.rotate(i * PI / 3); c.lineWidth = lev * 1.25; c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -226); c.stroke(); c.lineWidth = lev; for (const [y, L] of [[80, 56], [132, 74], [182, 40]]) { c.beginPath(); c.moveTo(-L * 0.87, -y - L * 0.5); c.lineTo(0, -y); c.lineTo(L * 0.87, -y - L * 0.5); c.stroke(); } c.restore(); } };
  sakara(24, 'rgba(40,80,170,0.60)'); sakara(13, '#FFFFFF');
  c.fillStyle = '#FFFFFF'; c.strokeStyle = 'rgba(90,140,220,0.9)'; c.lineWidth = 6; c.beginPath(); for (let i = 0; i < 6; i++) c.lineTo(46 * Math.cos(i * PI / 3 + PI / 6), 46 * Math.sin(i * PI / 3 + PI / 6)); c.closePath(); c.fill(); c.stroke();
}
const hiutale = (x, y, z, s) => [ { l: 'kehra', x, y, z: z + 0.001, r: s * 1.7, v: [0.20, 0.34, 0.62, 0.55], pot: 2.2 },
  { l: 'kuva', kuva: kuva('sula_hiutale', 512, 512, hiutaleKuva), x, y: y - s / 2, z, w: s, h: s, omavalo: 1, savy: [1.35, 1.4, 1.5], sumuK: 0 },
  { l: 'kehra', x, y, z: z - 0.001, r: s * 0.30, v: [1.1, 1.2, 1.4, 0.8], pot: 2.0 },
  [[-0.30, 0.34, 0.20], [0.36, -0.06, 0.15]].map(([a, b, k]) => ({ l: 'kehra', x: x + a * s, y: y + b * s, z: z - 0.002, r: s * k, ry: s * k * 0.07, v: [1.6, 1.8, 2.2, 0.9], pot: 1.0 })) ];

// ================================================================ KOEKUVAT
// hänen paikkansa rannalla
const HX = -2.72, HZ = 0;
const polvillaan = (lisa) => ({ ...ASENNOT.kantapailla, ...lisa });
const hahmo = (nimi, tr, asento, o = {}) => kullervo(nimi, tr, { x: o.x ?? HX, y: o.y ?? -0.04, z: HZ, asento, suunta: 1, varjo: 110, varjoW: 1.5, omavalo: o.omavalo ?? 0.20, paalle: hahmoPaalle(o), avain: o.avain, savy: o.savy, til: 0.45 });
const lumiJalkoihin = (x) => ({ ...kinos(12, x - 0.10, -0.22, 1.35, 0.17), havi: [-0.04, 0.09, 0, 1] });

export const kuvat = [
  { id: '10a', t: 391.0, nimi: 'Tuisku lakkasi', f: (S, t, tr) => {
    const kam = { x: 0.2, y: 2.0, z: -7.4, f: 0.37, sy: 0.02, kohd: 9, aukko: 3 };
    const k = hahmo('10a', tr, polvillaan({ s1: 12, s2: 22, kaula: 18, paa: 4, ilme: 'ihmetys' }), { lumi: 22 });
    const parviL = [ joutsen('a', 0.3, 3.2, 'pysty', -1, { siemen: 1 }), joutsen('b', 2.5, 5.6, 'nukkuu', -1, { siemen: 2 }), joutsen('c', 4.6, 3.4, 'nukkuu', 1, { siemen: 3, s: 1.04 }), joutsen('d', 1.0, 9.6, 'nukkuu', 1, { siemen: 4 }),
      joutsen('e', 6.6, 9.0, 'pysty', -1, { siemen: 5, s: 0.95 }), joutsen('f', 3.9, 13.5, 'kumara', 1, { siemen: 6 }), joutsen('g', -0.9, 16.5, 'nukkuu', -1, { siemen: 7, s: 0.96 }) ];
    return { maailma: sulaMaailma({ kam, parvi: parviL, kull: [k.tasot, lumiJalkoihin(HX), huuru(k.suu, 1, 0.8, { pit: 0.8 })], sade: { x: 0, z: -1, r: 9, h: 6, n: 420, koko: 0.018 },
      pisteet: [piste(HX + 1.3, 1.5, -1.0, lin('#BCD6FF'), 0.55, 1.6)] }, t), kam };
  } },
  { id: '10b', t: 399.5, nimi: 'Hiutale kämmenellä', f: (S, t, tr) => {
    const kam = { x: HX + 0.66, y: 1.03, z: -2.35, f: 0.37, sy: 0.30, kohd: 2.35, aukko: 7 };
    const perus = TEOT?.kantapaillaKammen ? TEOT.kantapaillaKammen(1) : TOIMINNOT.kammen(1);
    const k = hahmo('10b', tr, { ...perus, ilme: { ...I.ILMEET.ihmetys, katseY: 0.75, katseX: 0.3, suuAukko: 0.12, leukaAlas: 0.08 } }, { lumi: 16, y: TEOT?.kantapaillaKammen ? -0.04 : -0.62, omavalo: 0.26, avain: TEOT ? 'teot' : 'vara' });
    const E = k.E || [HX + 0.55, 0.9, 0];
    const parviL = [ joutsen('a', -0.35, 5.0, 'pysty', -1, { siemen: 1 }), joutsen('b', 1.55, 7.6, 'nukkuu', -1, { siemen: 2 }), joutsen('c', 3.6, 6.2, 'pysty', -1, { siemen: 3 }), joutsen('d', -2.4, 12.5, 'nukkuu', 1, { siemen: 4 }),
      joutsen('e', 1.0, 14, 'kumara', 1, { siemen: 5 }), joutsen('f', 6.4, 13, 'nukkuu', 1, { siemen: 6 }), joutsen('g', 4.4, 21, 'nukkuu', -1, { siemen: 7 }) ];
    return { maailma: sulaMaailma({ kam, parvi: parviL, kuu: [-1.40, 0.82], otava: [0.6, 0.80], kylaX: 1.25, kull: [k.tasot, lumiJalkoihin(HX), hiutale(E[0] + 0.02, E[1] + 0.058, E[2] - 0.03, 0.095), huuru(k.suu, 1, 0.25, { pit: 0.45 })],
      etu: [kaisla(6, -4.4, -0.9, 1.5, 0.75)], sade: { x: HX + 1, z: 2.5, r: 5, h: 3, n: 45, koko: 0.012 },
      pisteet: [piste(E[0] + 0.35, E[1] + 0.55, -0.7, lin('#C4DAFF'), 0.95, 0.75), piste(E[0], E[1] + 0.12, -0.12, lin('#D6E6FF'), 0.45, 0.16)] }, t), kam };
  } },
  { id: '10c', t: 428.4, nimi: 'Raketti ja joutsenet', f: (S, t, tr) => {
    const kam = { x: -0.55, y: 1.25, z: -4.7, f: 0.37, sy: 0.08, kohd: 4.9, aukko: 4.5 };
    const k = hahmo('10c', tr, polvillaan({ s1: 4, s2: 9, kaula: 3, paa: -17, olat: 0, ilme: { ...I.ILMEET.ihmetys, katseY: -0.45, katseX: 0.5 } }), { x: HX + 0.28, kulta: 0.95, omavalo: 0.20 });
    const D = 0.5, kylaX = 0.66, rz = 219, d0 = kam.f * (rz - kam.z), rx = kam.x + kylaX * d0, ry = kam.y + (0.40 - kam.sy) * d0;
    const parviL = [ joutsen('a', -0.55, -0.45, 'taipuu', -1, { siemen: 1, s: 1.05, kulta: 0.9 }), joutsen('b', 0.35, 2.4, 'ylpea', -1, { siemen: 2, kulta: 0.85 }), joutsen('c', 2.35, 0.7, 'pysty', -1, { siemen: 3, kulta: 0.85 }), joutsen('d', 3.6, 5.2, 'nukkuu', -1, { siemen: 4, kulta: 0.75 }),
      joutsen('e', -1.3, 6.4, 'pysty', 1, { siemen: 5, kulta: 0.7 }), joutsen('f', 5.9, 8.5, 'kumara', -1, { siemen: 6, kulta: 0.7 }), joutsen('g', 1.6, 11.5, 'pysty', -1, { siemen: 7, kulta: 0.65 }) ];
    const R = raketti('sula', rx, ry, rz, 0.165 * d0, D, KULTA, { siemen: 4, n: 60, paksu: 17 }), R2 = [R.filter((q) => q.l === 'kuva').map((q) => ({ ...q, z: q.z - 0.01 })), { l: 'kehra', x: rx, y: ry, z: rz - 0.3, r: 0.20 * d0, v: [0.55, 0.34, 0.10, 0.40], pot: 2.4 }, { l: 'kehra', x: rx, y: ry, z: rz - 0.4, r: 0.022 * d0, v: [2.6, 2.0, 1.0, 1], pot: 1.6 }];
    // raketin valo vedessä: peilikuva ja sen alla kultainen välkkyvä pylväs
    const rk = [ ...kauas([R, R2], kam, true, { alfa: 1.0, savy: [1.0, 0.9, 0.7], veny: 1.0, vesi: 0.12 }) ];
    const [mx, my] = ruudussa(kam, rx, ry, rz), hy = kam.sy, W = rnd(55);
    for (let i = 0; i < 170; i++) { const u = W(), py = hy - 0.05 - u * (my - hy + 0.18), e = py - (2 * hy - my), a = (Math.exp(-e * e / 0.05) * 0.8 + 0.2) * (0.3 + 0.6 * W()), [x, y] = ruutu(kam, 3001, mx + (W() + W() - 1) * (0.02 + 0.13 * u), py), s = kam.f * (3001 - kam.z); rk.push({ l: 'kehra', x, y, z: 3001, r: (0.008 + 0.044 * W()) * s, ry: (0.0018 + 0.002 * u) * s, v: [1.5 * a, 0.95 * a, 0.30 * a, 0.85 * a], pot: 1.1 }); }
    const Vr = I.valaiseV(V, KULTA, 0.30);
    return { maailma: sulaMaailma({ kam, V: Vr, parvi: parviL, kuu: [-1.05, 0.72], otava: [0.15, 0.76], kylaX, kull: [k.tasot, lumiJalkoihin(HX + 0.28), huuru(k.suu, 1, 0.7, { pit: 0.7 })],
      lisat: [rk, R, R2], etu: [kaisla(6, -4.3, -1.6, 1.5, 0.8), kinos(10, -4.4, -1.9, 2.2, 0.30)],
      pisteet: [piste(HX + 1.7, 1.3, -0.9, KULTA, 0.65, 1.3), piste(1.6, 2.2, -0.6, KULTA, 0.8, 2.2), piste(HX - 0.3, 1.8, -1.2, lin('#AFC8FF'), 0.30, 1.4)] }, t), kam };
  } },
];
