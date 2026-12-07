// c_yhteiset.js – ryhmä C:n yhteiset palikat (K07, K08, K09, K17): tunturi, poro, purskeet, leikkaus. Ei muuta kirjastoa.
// Kaikki on t:n ja parametrien puhdas funktio (ei Math.randomia).
import { clamp, lerp, smooth, hash } from '../kortti.js';

const { sin, cos, exp, abs, PI, floor, max, min, hypot } = Math;

// ---- tunturin laki (sommitelman koordinaatit, syvyystaso 1) ----
export const XS = 1030, BASE = 1000, HK = 380;               // laen x, rinteen pohja, korkeus
export const harjaF = (x) => exp(-((abs(x - XS) / (x < XS ? 1100 : 700)) ** 2.2));   // pitkä loiva nousu vasemmalta, jyrkempi oikealta
export const harjaY = (x) => BASE - HK * harjaF(x);
export const HAHMO_H = 250;

export const ellipsi = (c, x, y, rx, ry, a = 0) => c.ellipse(x, y, max(rx, 0.01), max(ry, 0.01), a, 0, 2 * PI);

// kaksi sävyä: muoto + valon puolelle siirretty reuna (kuten kortti.js:n kaksiSavy; lokaali valosuunta L = [x, y])
export function kaksi(c, polku, vari, valoVari, lev, L) {
  c.save();
  c.beginPath(); polku(c); c.fillStyle = valoVari || vari; c.fill();
  if (valoVari && lev > 0) {
    c.clip(); c.translate(-L[0] * lev, -L[1] * lev);
    c.beginPath(); polku(c); c.fillStyle = vari; c.fill();
  }
  c.restore();
}

// leikkaus kuvakoordinaatteihin (näkymän) määritellyllä monikulmiolla riippumatta tason muunnoksesta
// base = ctx:n muunnos maailmatasossa (otetaan K.maailma(1e3, ...) -tasossa)
export function leikePoly(c, base, pts) {
  const R = c.getTransform().inverse().multiply(base);
  c.beginPath();
  pts.forEach(([x, y], i) => { const p = R.transformPoint(new DOMPoint(x, y)); if (i) c.lineTo(p.x, p.y); else c.moveTo(p.x, p.y); });
  c.closePath(); c.clip();
}

// ---- maiseman profiilit ----
const pfKauko = (s) => (x) => clamp(0.5 + 0.24 * sin(x * 0.0021 + s) + 0.15 * sin(x * 0.0057 + s * 2.3) + 0.07 * sin(x * 0.013 + s * 4), 0.05, 1);
export const PF = { a: pfKauko(1.1), b: pfKauko(3.7), c: pfKauko(5.9), d: pfKauko(8.3) };

// litteät laikut rinteessä (ruskan, lumen varjon, kivien laikut): pinnan sisällä
function laikut(c, pf, y, h, x0, x1, n, siemen, varit, ry = 0.2) {
  for (let i = 0; i < n; i++) {
    const x = x0 + (x1 - x0) * hash(siemen + i * 1.7), f = pf(x), d = hash(siemen * 3 + i * 2.3);
    const yy = y - h * f + 12 + d * h * f * 0.8, rx = 40 + 110 * hash(siemen * 5 + i), vari = varit[floor(hash(siemen * 7 + i) * varit.length)];
    c.fillStyle = vari; c.beginPath(); ellipsi(c, x, yy, rx, rx * ry * (0.6 + 0.8 * hash(siemen * 9 + i))); c.fill();
  }
}

// vaivaiskoivu / kanerva: matala tuppaan muodostuva tuppi, taipuu tuulessa
export function pensas(c, K, o) {
  const { x, y, r = 40, vari, valoVari, tuuli = 0, siemen = 1 } = o;
  const L = K.valo.kohti;
  const polku = (cc) => {
    cc.moveTo(x - r, y);
    const n = 4;
    for (let i = 0; i < n; i++) {
      const a = x - r + (2 * r * i) / n, b = x - r + (2 * r * (i + 1)) / n, hh = r * (0.55 + 0.5 * hash(siemen * 3 + i));
      cc.bezierCurveTo(a + tuuli * hh * 0.25, y - hh * 1.3, b + tuuli * hh * 0.35, y - hh * 1.3, b, y);
    }
    cc.closePath();
  };
  kaksi(c, polku, vari, valoVari, max(2, r * 0.12), L);
}

// ---- tunturimaisema: kerrokset kaukaa lähelle (T(D, f) = K.taso kääreessä) ----
// P: paletti. o: { aurinko: {x,y,r}|null, pilvet, tahdet: {n,tuike}|null, tuuliK(viive), lumi (bool: lumipinnat), sumu: {a1,a2,a3} (kerrosten sumu 0..1),
//   porras (kuusi­raja) , etu (tumma kehysmassa), s: kameran dolly (K.s) }
export function tunturi(T, K, t, P, o = {}) {
  const tuuliK = o.tuuliK || (() => 0);
  T(40, (c) => {
    K.taivas(c, { kaistat: [{ y: 0, vari: P.taivas[0] }, { y: 250, vari: P.taivas[1] }, { y: 420, vari: P.taivas[2] }] });
    if (o.tahdet) { c.globalAlpha = o.tahdet.a ?? 1; K.tahdet(c, { n: o.tahdet.n || 90, siemen: 3, x0: -600, x1: 2500, y0: -200, y1: 430, vari: P.tahti || '#fff', tuike: o.tahdet.tuike || 0 }); c.globalAlpha = 1; }
    if (o.pilvet) for (const [x, y, l, k, s] of o.pilvet) K.pilvi(c, { x, y, l, k, siemen: s, vari: P.pilvi, varjo: P.pilviV });
  });
  if (o.aurinko) T(30, (c) => K.kiekko(c, { x: o.aurinko.x, y: o.aurinko.y, r: o.aurinko.r, vari: P.aurinko, kehat: [{ r: 1.9, vari: P.kehat[0] }, { r: 3.1, vari: P.kehat[1] }] }));
  const sumu = (D, a) => { if (a > 0.003) T(D, (c) => { c.globalAlpha = a; c.fillStyle = P.sumu; c.fillRect(-3000, -3000, 9000, 9000); c.globalAlpha = 1; }); };
  // kaukaiset tunturit
  T(12, (c) => K.vaara(c, { x0: -1500, x1: 3600, y: 575, h: 60, siemen: 2, vari: P.kauko, valoVari: P.kaukoV, valo: 3, profiili: PF.a, alas: 3000 }));
  sumu(9.5, o.sumu ? o.sumu.a1 : 0);
  T(8, (c) => K.vaara(c, { x0: -1500, x1: 3600, y: 625, h: 110, siemen: 5, vari: P.vuori1, valoVari: P.vuori1V, valo: 3, profiili: PF.b, alas: 3000 }));
  T(5.5, (c) => K.vaara(c, { x0: -1500, x1: 3600, y: 665, h: 120, siemen: 8, vari: P.vuori2, valoVari: P.vuori2V, valo: 3, profiili: PF.c, alas: 3000 }));
  sumu(4.6, o.sumu ? o.sumu.a2 : 0);
  // iso tunturi: laikut
  T(3.4, (c) => {
    K.vaara(c, { x0: -1500, x1: 3600, y: 705, h: 150, siemen: 11, vari: P.fell, valoVari: P.fellV, valo: 4, profiili: PF.d, alas: 3000 });
    laikut(c, PF.d, 705, 150, -1200, 3300, 26, 4, P.laikut, 0.16);
  });
  if (o.valoraidat) for (const r of o.valoraidat) if (r.a > 0.01) T(r.D, (c) => {   // valoraita: vino suunnikas tunturin sisällä
    c.save(); c.beginPath(); c.moveTo(-1500, r.y + 400);
    for (let xx = -1500; xx <= 3600; xx += 12) c.lineTo(xx, r.y - r.h * r.pf(xx));
    c.lineTo(3600, r.y + 400); c.closePath(); c.clip();
    c.globalAlpha = r.a; c.fillStyle = P.raita; c.beginPath();
    c.moveTo(r.x - r.w, r.y - r.h - 20); c.lineTo(r.x + r.w * 0.5, r.y - r.h - 20); c.lineTo(r.x + r.w * 0.5 + 260, r.y + 200); c.lineTo(r.x - r.w + 260, r.y + 200); c.closePath(); c.fill();
    c.restore();
  });
  sumu(2.5, o.sumu ? o.sumu.a3 : 0);
  T(2.0, (c) => {
    K.vaara(c, { x0: -1500, x1: 3600, y: 805, h: 120, siemen: 14, vari: P.harja2, valoVari: P.harja2V, valo: 4, profiili: (x) => clamp(0.3 + 0.45 * exp(-(((x - 1900) / 900) ** 2)) + 0.15 * sin(x * 0.004 + 1) + 0.12 * exp(-(((x + 200) / 600) ** 2)), 0.05, 1), alas: 3000 });
    laikut(c, (x) => 0.55, 805, 120, -1000, 3200, 18, 9, P.laikut, 0.2);
  });
  // laki: rinne ja pensaat
  T(1.0, (c) => {
    K.vaara(c, { x0: -1500, x1: 3600, y: BASE, h: HK, vari: P.rinne, valoVari: P.rinneV, valo: 4, profiili: harjaF, alas: 3000 });
    laikut(c, harjaF, BASE, HK, -300, 2500, 40, 21, P.laikut, 0.17);
    if (o.lumi) laikut(c, harjaF, BASE, HK, -300, 2500, 14, 31, [P.rinneV], 0.13);
    // kivet rinteessä
    for (let i = 0; i < 16; i++) {
      const x = -200 + 2400 * hash(i * 3.3 + 1), y = harjaY(x) + 30 + 150 * hash(i * 5.1), r = 14 + 26 * hash(i * 7.7);
      if (abs(x - XS) < 90 && y < harjaY(XS) + 60) continue;
      kaksi(c, (cc) => { cc.moveTo(x - r, y); cc.quadraticCurveTo(x - r * 0.7, y - r * 0.9, x - r * 0.1, y - r * 0.95); cc.quadraticCurveTo(x + r * 0.8, y - r * 0.9, x + r, y); cc.closePath(); }, P.kallio, P.kallioV, r * 0.18, K.valo.kohti);
    }
    for (let i = 0; i < 22; i++) {
      const x = -200 + 2400 * hash(i * 2.9 + 8), y = harjaY(x) + 24 + 190 * hash(i * 4.3);
      if (abs(x - XS) < 120 && y < harjaY(XS) + 70) continue;
      pensas(c, K, { x, y, r: 26 + 38 * hash(i * 6.1), vari: P.pensas, valoVari: P.pensasV, tuuli: tuuliK(0.3 + 0.1 * hash(i)), siemen: i + 1 });
    }
  });
  // tumma kehysmassa lähitasolla: häivytetään kun kamera ajaa ohi
  if (o.etu) {
    const a = smooth(0.12, 0.35, 0.7 - K.s);
    if (a > 0.01) T(0.7, (c) => {
      c.globalAlpha = a; c.fillStyle = P.etu;
      for (const [x, s] of [[-100, 1], [140, 0.7], [1760, 0.9], [2000, 1.1]]) pensas(c, K, { x, y: 1180, r: 220 * s, vari: P.etu, valoVari: P.etuV, tuuli: tuuliK(0.2) * 0.5, siemen: x + 3 });
      c.globalAlpha = 1;
    });
  }
}

// ---- poro: litteä julistemuoto; x,y = sorkkien kohta, h = korkeus selkään asti (~0.78 koko korkeudesta päineen), suunta ±1 ----
// vaihe = askelsykli (0..1, sidotaan matkaan), vauhti 0..1 = jalan heilahduksen amplitudi, paa 0..1 = pää alhaalla (0) .. nostettu (1), lumi 0..1 = lumi selässä
export function poro(c, K, o) {
  const { x, y, h = 80, suunta = 1, vaihe = 0, vauhti = 1, paa = 0.2, lumi = 0, sar = 1, siemen = 1, vari, variV, valoVari, vatsa, sarvi, sorkka = '#2B2420', lumiVari = '#F3F6F9' } = o;
  const u = h / 70, s = suunta;                         // paikalliset yksiköt: selkä ~ -72
  const Ll = [K.valo.kohti[0] * s, K.valo.kohti[1]];
  c.save(); c.translate(x, y); c.scale(s * u, u);
  const hx = lerp(47, 54, paa), hy = lerp(-30, -98, paa);
  const ph = vaihe;
  const hipF = [24, -46], hipR = [-27, -48];
  const jalka = (hip, off, front, col, w) => {
    const a = 2 * PI * (ph + off), sw = sin(a) * 15 * vauhti, lift = max(0, cos(a)) * 8 * vauhti;
    const foot = [hip[0] + sw, -lift], mid = [(hip[0] + foot[0]) / 2 + (front ? 5 : -5) * (0.5 + 0.5 * vauhti), (hip[1] + foot[1]) / 2 + 2];
    c.strokeStyle = col; c.lineWidth = w; c.lineCap = 'round'; c.lineJoin = 'round';
    c.beginPath(); c.moveTo(hip[0], hip[1]); c.lineTo(mid[0], mid[1]); c.lineTo(foot[0], foot[1] - 1); c.stroke();
    c.fillStyle = sorkka; c.beginPath(); ellipsi(c, foot[0] + 1.2, foot[1] - 1, 3.2, 2); c.fill();
  };
  jalka(hipF, 0.5, true, variV, 4.6); jalka(hipR, 0.0, false, variV, 4.8);        // kaukojalat
  // sarvet (kauko) ja kaula
  const sarvet = (kr, lw, col) => {
    const b = [hx - 1 + kr * 3, hy - 5], k = sar;
    c.strokeStyle = col; c.lineWidth = lw; c.lineCap = 'round';
    c.beginPath(); c.moveTo(b[0], b[1]); c.quadraticCurveTo(b[0] - 13 * k, b[1] - 24 * k, b[0] + 4 * k + kr * 4, b[1] - 46 * k); c.stroke();
    for (const [u2, dx, dy] of [[0.35, 14, -5], [0.62, 12, -9], [0.88, 6, -10]]) {
      const px = b[0] + (-13 * (1 - u2) * u2 * 2 + (4 * k + kr * 4) * u2 * u2) * 1, py = b[1] - 46 * k * u2 * (0.9 + 0.1 * u2);
      c.beginPath(); c.moveTo(px - 3 * u2, py); c.quadraticCurveTo(px + dx * 0.4 * k, py + dy * 0.2 * k - 3, px + dx * k * 0.85, py + dy * k); c.stroke();
    }
  };
  sarvet(-1, 1.7, sarvi);
  kaksi(c, (cc) => { cc.moveTo(20, -76); cc.quadraticCurveTo((20 + hx) / 2 - 2, (-76 + hy) / 2 - 6, hx - 5, hy - 5); cc.lineTo(hx + 6, hy + 7); cc.quadraticCurveTo((30 + hx) / 2 + 5, (-56 + hy) / 2 + 4, 31, -54); cc.closePath(); }, vari, valoVari, 2.4, Ll);
  // runko
  const runko = (cc) => {
    cc.moveTo(-37, -58); cc.bezierCurveTo(-35, -75, -9, -79, 13, -77); cc.quadraticCurveTo(29, -77, 31, -62); cc.bezierCurveTo(32, -50, 24, -43, 3, -42); cc.bezierCurveTo(-16, -41, -30, -44, -35, -50); cc.closePath();
  };
  kaksi(c, runko, vari, valoVari, 3.2, Ll);
  c.fillStyle = vatsa; c.beginPath(); ellipsi(c, 27, -56, 7.5, 12, 0.15); c.fill();                          // rinta
  c.beginPath(); c.moveTo(-26, -45); c.quadraticCurveTo(0, -38, 22, -44); c.lineTo(20, -49); c.quadraticCurveTo(0, -44, -26, -50); c.closePath(); c.fill();   // vatsa
  c.beginPath(); ellipsi(c, -38, -64, 4.8, 4.2); c.fill();                                                    // häntä
  if (lumi > 0.01) {                                                                                           // lumi selässä
    c.fillStyle = lumiVari; c.beginPath(); c.moveTo(-34, -66); c.bezierCurveTo(-30, -78, -8, -81, 13, -79); c.quadraticCurveTo(27, -78, 30, -66);
    c.quadraticCurveTo(14, -72 + 4 * (1 - lumi), -8, -72 + 3 * (1 - lumi)); c.quadraticCurveTo(-24, -70, -34, -66); c.closePath(); c.fill();
  }
  jalka(hipF, 0.0, true, vari, 5.0); jalka(hipR, 0.5, false, vari, 5.2);                                     // lähijalat
  // pää: kuono edessä alas
  const ang = lerp(0.95, 0.38, paa);
  c.save(); c.translate(hx + 6, hy + 3); c.rotate(ang);
  kaksi(c, (cc) => { cc.moveTo(-10, -4.5); cc.quadraticCurveTo(4, -6.5, 17, -2.5); cc.quadraticCurveTo(21, 0, 17, 3); cc.quadraticCurveTo(4, 7, -10, 5.5); cc.closePath(); }, vari, valoVari, 1.8, [Ll[0] * cos(-ang) - Ll[1] * sin(-ang), Ll[0] * sin(-ang) + Ll[1] * cos(-ang)]);
  c.fillStyle = vatsa; c.beginPath(); ellipsi(c, 15, 1.5, 4.5, 3.4); c.fill();
  c.fillStyle = sorkka; c.beginPath(); ellipsi(c, 19, 0.4, 2.1, 1.8); c.fill(); c.beginPath(); ellipsi(c, 3, -1.2, 1, 1); c.fill();
  c.restore();
  c.fillStyle = vari; c.beginPath(); c.moveTo(hx - 3, hy - 4); c.lineTo(hx - 12, hy - 11); c.lineTo(hx - 1, hy - 1); c.closePath(); c.fill();   // korva
  sarvet(1, 2.3, sarvi);
  c.restore();
}

// ---- purskeet (kukin yhden cuen vastaanottaja) ----
// lehtipurske: u = aika cuesta (s). Ballistinen + ilmanvastus, tuulen ajama. Palauttaa true jos piirsi.
export function lehtiPurske(c, o) {
  const { x, y, u, tuuli = 1, vari = ['#D9822B'], n = 14, siemen = 1, kesto = 1.9 } = o;
  if (u <= 0 || u >= kesto) return false;
  for (let i = 0; i < n; i++) {
    const a = -PI / 2 + (hash(siemen + i * 1.3) - 0.5) * 2.2, v0 = 120 + 160 * hash(siemen * 3 + i), k = 1.6, g = 190;
    const e = (1 - exp(-k * u)) / k;
    const px = x + Math.cos(a) * v0 * e + tuuli * 90 * (u - e), py = y + Math.sin(a) * v0 * e + 0.5 * g * u * u * (0.4 + 0.6 * smooth(0, 1, u));
    const rot = (hash(siemen * 5 + i) - 0.5) * 6 * u * 2, al = 1 - smooth(kesto * 0.65, kesto, u);
    c.save(); c.translate(px, py); c.rotate(rot); c.globalAlpha = al; c.fillStyle = vari[i % vari.length];
    c.beginPath(); ellipsi(c, 0, 0, 5 + 3 * hash(i + siemen), 2 + 1.2 * hash(i * 2 + siemen)); c.fill(); c.restore();
  }
  c.globalAlpha = 1; return true;
}

// kivet: liukuvat alas rinnettä kitkalla (ei pomppua), pölypilvi lähtöpisteessä. dir = ±1 (alas rinnettä)
export function kivet(c, K, o) {
  const { x, u, dir = 1, n = 5, siemen = 1, vari, pöly, kesto = 2.2 } = o;
  if (u <= 0 || u >= kesto) return false;
  const al = 1 - smooth(kesto * 0.6, kesto, u);
  c.globalAlpha = 0.5 * al * (1 - smooth(0, 1.0, u));
  c.fillStyle = pöly; c.beginPath(); ellipsi(c, x + dir * 8 * u, harjaY(x) - 4 - 14 * smooth(0, 0.8, u), 10 + 36 * smooth(0, 1, u), 5 + 18 * smooth(0, 1, u)); c.fill();
  c.globalAlpha = al;
  for (let i = 0; i < n; i++) {
    const v0 = (80 + 140 * hash(siemen + i * 2.1)), k = 1.3, e = (1 - exp(-k * u)) / k, r = 3.5 + 5 * hash(siemen * 3 + i);
    const px = x + dir * (v0 * e + 14 * i * 0.3), py = harjaY(px) - r * 0.4;
    c.fillStyle = vari; c.beginPath(); c.moveTo(px - r, py); c.quadraticCurveTo(px - r * 0.5, py - r * 1.1, px, py - r); c.quadraticCurveTo(px + r * 0.9, py - r * 0.9, px + r, py); c.closePath(); c.fill();
  }
  c.globalAlpha = 1; return true;
}

// nelisakarainen kimallus
export function kimallus(c, x, y, r, vari) {
  if (r <= 0.3) return;
  c.fillStyle = vari;
  c.beginPath(); c.moveTo(x, y - r * 2.6); c.lineTo(x + r * 0.32, y); c.lineTo(x, y + r * 2.6); c.lineTo(x - r * 0.32, y); c.closePath(); c.fill();
  c.beginPath(); c.moveTo(x - r * 2.6, y); c.lineTo(x, y + r * 0.32); c.lineTo(x + r * 2.6, y); c.lineTo(x, y - r * 0.32); c.closePath(); c.fill();
}

// integraali taulukkona (aika t0..t1, askel 1/60): palauttaa t => ∫ f
export function integraali(f, t0, t1, dt = 1 / 60) {
  const n = Math.ceil((t1 - t0) / dt) + 2, a = new Float64Array(n);
  for (let i = 1; i < n; i++) a[i] = a[i - 1] + 0.5 * (f(t0 + (i - 1) * dt) + f(t0 + i * dt)) * dt;
  return (t) => { const x = clamp((t - t0) / dt, 0, n - 1.001), i = floor(x); return a[i] + (a[i + 1] - a[i]) * (x - i); };
}

// aurinko K07:ssä ja K08:ssa (sama paikka: K08 jatkaa siitä mihin K07 jäi)
export const AUR = { x: 330, y0: 500, r: 58, lasku: 90 };
