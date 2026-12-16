// hahmo.js - Kullervon kasvo- ja paarigi v1: GRAAFINEN PELKISTYS. Canvas2D, ei kirjastoja, ei Math.random.
// Paa on yksinkertainen 3D-malli (poikkileikkaustaulukko); piirteilla on paikka paan pinnalla (x,y) ja ne projisoidaan
// (kaanto -1..1 = profiili vasen .. edesta .. profiili oikea, yksi jatkuva projektio).
// Pinta: kaksi ihosavya (valo + yksi varjo) + ymparysviiva. Varjo on YKSI yhtenainen muoto valon vastakkaisella puolella.
// Tukka: yksi iso keltainen massa + 8 suurta suortuvaa + ohuet irtosuortuvat (tuuli taivuttaa kärjet).
// Piirtojarjestys: kaula -> paita -> takatukka -> korva -> paa + varjo -> silmat -> kulmat -> nena -> suu -> tukka -> viivat.

// ---------- PALETTI (yksi taulukko) ----------
export const VARIT = {
  ihoValo: '#E2C9A0', ihoKeski: '#C9A377', ihoVarjo: '#9A7350', ihoSyva: '#5E4634',
  tukka: '#D9B24A', tukkaVarjo: '#A9842F', viiva: '#2E2620',
  valkuainen: '#EDE6D2', iiris: '#4F6A8A', tausta: '#EFE8D6',
  // johdetut (samoista savyista)
  tukkaSyva: '#7C5F22', valkuainenVarjo: '#C9BC9E', iirisVarjo: '#34475F', suuSisa: '#2E2620',
};
const V = VARIT;

// ---------- ILMEET ----------
export const ILMEOLETUS = {
  kulmaSisa: 0, kulmaUlko: 0, kulmaKurtistus: 0, luomiAukko: 0.55, alaluomiJannitys: 0.1, katseX: 0, katseY: 0,
  suuKaari: 0, suuAukko: 0, suuLeveys: 0, ylahuuliNosto: 0, leukaAlas: 0, sieraimet: 0, poskiJannitys: 0,
  huuto: 0,   // 0..1: iso avoin suu (leuka laskee lisaa, pyoreahko suuaukko, hampaat, kulmat alas/yhteen); 0 = ei vaikutusta
  // paan asento ilmeen osana
  nyokkays: 0, kallistus: 0, leuanTyonto: 0, epasymmetria: 0, huppu: 0,
};
const il = (o) => ({ ...ILMEOLETUS, ...o });
export const ILMEET = {
  lepo: il({ luomiAukko: 0.5, katseX: 0.1, suuKaari: -0.05, nyokkays: 0.05 }),
  orpo: il({ kulmaSisa: 1, kulmaUlko: -0.35, luomiAukko: 0.42, katseX: -0.2, katseY: 0.7, suuKaari: -0.35, suuLeveys: -0.45, nyokkays: 0.55, kallistus: -0.15 }),
  uhma: il({ kulmaSisa: -0.45, kulmaUlko: 0.1, kulmaKurtistus: 0.4, luomiAukko: 0.5, alaluomiJannitys: 0.6, katseX: 0.1, suuKaari: -0.6, suuLeveys: 0.1, poskiJannitys: 0.6, nyokkays: -0.3, leuanTyonto: 0.9, epasymmetria: 0.9 }),
  raivo: il({ kulmaSisa: -1, kulmaUlko: -0.1, kulmaKurtistus: 1, luomiAukko: 0.62, alaluomiJannitys: 0.8, suuKaari: -0.5, suuAukko: 0.78, suuLeveys: 0.95, ylahuuliNosto: 1, leukaAlas: 0.35, sieraimet: 1, poskiJannitys: 0.9, nyokkays: 0.3, leuanTyonto: 0.2 }),
  suru: il({ kulmaSisa: 1, kulmaUlko: -0.6, kulmaKurtistus: 0.2, luomiAukko: 0.1, alaluomiJannitys: 0, katseY: 0.5, suuKaari: -0.9, suuAukko: 0.08, suuLeveys: -0.35, poskiJannitys: 0.3, nyokkays: 0.75, kallistus: -0.25 }),
  tyhja: il({ kulmaSisa: 0.1, kulmaUlko: 0.05, luomiAukko: 0.4, alaluomiJannitys: 0, katseX: 0.8, katseY: 0.1, suuAukko: 0.14, suuKaari: 0.05, leukaAlas: 0.1, nyokkays: 0.1, kallistus: 0.12 }),
  ihmetys: il({ kulmaSisa: 0.7, kulmaUlko: 1, luomiAukko: 1, alaluomiJannitys: 0, katseX: 0.15, katseY: -0.1, suuAukko: 0.32, suuLeveys: -0.5, leukaAlas: 0.3, nyokkays: -0.2 }),
  paatos: il({ kulmaSisa: 0.4, kulmaUlko: -0.1, kulmaKurtistus: 0.5, luomiAukko: 0.72, alaluomiJannitys: 0.3, katseY: -0.4, suuKaari: -0.25, suuLeveys: 0.2, poskiJannitys: 0.3, nyokkays: -0.3, leuanTyonto: 0.7 }),
  uupumus: il({ kulmaSisa: 0.5, kulmaUlko: -0.5, luomiAukko: 0.03, alaluomiJannitys: 0, suuKaari: -0.3, suuAukko: 0.38, suuLeveys: -0.2, leukaAlas: 0.45, nyokkays: 0.55, kallistus: 0.55 }),
};
export function sekoita(a, b, k) {
  const A = typeof a === 'string' ? ILMEET[a] : a, B = typeof b === 'string' ? ILMEET[b] : b;
  const o = {};
  for (const key of Object.keys(ILMEOLETUS)) {
    const x = A[key] ?? ILMEOLETUS[key], y = B[key] ?? ILMEOLETUS[key];
    o[key] = x + (y - x) * k;
  }
  return o;
}

// ---------- apurit ----------
const clamp = (x, a, b) => (x < a ? a : x > b ? b : x);
const lerp = (a, b, k) => a + (b - a) * k;
const sstep = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
function h32(a) { a |= 0; a = Math.imul(a ^ (a >>> 16), 0x45d9f3b); a = Math.imul(a ^ (a >>> 16), 0x45d9f3b); a ^= a >>> 16; return (a >>> 0) / 4294967296; }
const HH = (s, i, j = 0) => h32((Math.imul(s | 0, 374761393) + Math.imul(i | 0, 668265263) + Math.imul(j | 0, 1274126177) + 0x9e3779b9) | 0);

function crom(p, sub = 5, closed = false) {   // Catmull-Rom = bezier-segmentit
  const n = p.length; if (n < 3) return p.slice();
  const g = (i) => (closed ? p[(i + n) % n] : p[clamp(i, 0, n - 1)]);
  const out = []; const last = closed ? n : n - 1;
  for (let i = 0; i < last; i++) {
    const p0 = g(i - 1), p1 = g(i), p2 = g(i + 1), p3 = g(i + 2);
    for (let s = 0; s < sub; s++) {
      const t = s / sub, t2 = t * t, t3 = t2 * t;
      out.push([
        0.5 * (2 * p1[0] + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3),
        0.5 * (2 * p1[1] + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3),
        p1[2] ?? 0,
      ]);
    }
  }
  if (!closed) out.push(p[n - 1]);
  return out;
}
function hull(pts) {
  const p = pts.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lo = []; for (const q of p) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], q) <= 0) lo.pop(); lo.push(q); }
  const up = []; for (let i = p.length - 1; i >= 0; i--) { const q = p[i]; while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], q) <= 0) up.pop(); up.push(q); }
  lo.pop(); up.pop(); return lo.concat(up);
}
const area = (p) => { let s = 0; for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i + 1) % p.length]; s += a[0] * b[1] - b[0] * a[1]; } return s / 2; };

// ---------- paan malli (y: -1 kallo .. +1 leuka; x oikea; z katsojaa kohti) ----------
const TAULU = [  // y, puoliLeveys a, etu zf, taka zb, eksponentti n   (kapea, pitkanomainen, selkea leuka)
  [-0.35, 0.64, 0.62, 0.88, 2.2], [-0.05, 0.64, 0.64, 0.82, 2.3], [0.12, 0.64, 0.60, 0.70, 2.4],
  [0.40, 0.57, 0.57, 0.52, 2.7], [0.62, 0.47, 0.58, 0.36, 3.2], [0.82, 0.33, 0.60, 0.26, 3.2], [0.93, 0.22, 0.60, 0.20, 3.0], [1.0, 0.22, 0.60, 0.20, 3.0],
];
let LT = 0;   // leuan tyonto (asetetaan piirtokerralla)
function lvl(y) {
  let r;
  if (y < -0.35) { const t = (y + 0.35) / 0.65, f = Math.sqrt(Math.max(0, 1 - t * t)); r = { a: 0.64 * f, zf: 0.62 * f, zb: 0.88 * f, n: 2.2 }; }
  else {
    let i = 0; while (i < TAULU.length - 2 && y > TAULU[i + 1][0]) i++;
    const A = TAULU[i], B = TAULU[i + 1], k = clamp((y - A[0]) / (B[0] - A[0]), 0, 1);
    r = { a: lerp(A[1], B[1], k), zf: lerp(A[2], B[2], k), zb: lerp(A[3], B[3], k), n: lerp(A[4], B[4], k) };
  }
  if (y > 0.93) { const t = (y - 0.93) / 0.07, f = Math.pow(Math.max(0, 1 - t * t), 0.3); r.a *= f; r.zf *= 0.9 + 0.1 * f; r.zb *= f; }
  r.zf += 0.05 * Math.exp(-(((y + 0.15) / 0.07) ** 2)) + (0.03 + 0.06 * LT) * Math.exp(-(((y - 0.93) / 0.09) ** 2));
  r.a += 0.025 * Math.exp(-(((y - 0.08) / 0.14) ** 2));   // korkeat poskipaat
  return r;
}
function zface(x, y) {
  const lv = lvl(y), u = Math.min(Math.abs(x) / lv.a, 1);
  return lv.zf * Math.pow(Math.max(0, 1 - Math.pow(u, lv.n)), 1 / lv.n);
}
function sec(lv, ang, zc = 0) {
  const c = Math.cos(ang), s = Math.sin(ang), p = 2 / lv.n;
  const x = lv.a * Math.sign(c) * Math.pow(Math.abs(c), p);
  const zr = Math.sign(s) * Math.pow(Math.abs(s), p);
  return [x, zc + (zr >= 0 ? lv.zf * zr : lv.zb * zr)];
}
const KAULA_Z = -0.12;
const kaulaA = (y) => 0.33 + 0.035 * sstep(0.9, 1.6, y);

// ---------- paafunktio ----------
export function piirraKasvot(ctx, o = {}) {
  const opt = { x: 960, y: 540, koko: 800, kaanto: 0, kallistus: 0, nyokkays: 0, katse: 0.75, tukkaTuuli: { x: 0, y: 0 }, siemen: 1, ilme: ILMEET.lepo, ...o };
  const e = { ...ILMEOLETUS, ...(typeof opt.ilme === 'string' ? ILMEET[opt.ilme] : opt.ilme) };
  const hu = clamp(e.huuto, 0, 1);
  if (hu > 0) {   // huuto vetaa myos kulmat, posket ja sieraimet mukaan (yksi parametri); ilmeen omat arvot jaavat, jos ne ovat voimakkaampia
    e.kulmaSisa = lerp(e.kulmaSisa, Math.min(e.kulmaSisa, -0.75), hu);
    e.kulmaKurtistus = Math.max(e.kulmaKurtistus, 0.85 * hu);
    // posken ryppyviivaa ei pakoteta (vanhensi kasvot huudossa, tuottaja 7.12.2026): ilmeen oma poskiJannitys jää voimaan
    e.alaluomiJannitys = Math.max(e.alaluomiJannitys, 0.5 * hu);
    e.sieraimet = Math.max(e.sieraimet, 0.6 * hu);
    e.ylahuuliNosto = Math.max(e.ylahuuliNosto, 0.5 * hu);
  }
  const seed = opt.siemen | 0;
  const u = opt.koko / 2;
  LT = clamp(e.leuanTyonto, 0, 1);
  const th = clamp(opt.kaanto, -1, 1) * Math.PI / 2, ct = Math.cos(th), st = Math.sin(th);
  const ph = -(opt.nyokkays + e.nyokkays) * 0.5 + LT * 0.12, cp = Math.cos(ph), sp = Math.sin(ph);   // + nyokkays = pää alas
  const roll = opt.kallistus + e.kallistus;
  const ro = roll * 0.4, cr = Math.cos(ro), sr = Math.sin(ro);
  const wind = opt.tukkaTuuli || { x: 0, y: 0 };
  const jaw = clamp(e.leukaAlas, -0.3, 1) + 0.6 * hu;
  const dy = (y) => y + jaw * 0.17 * sstep(0.38, 0.80, y);
  const pyr = Math.min(1, 160 / u);   // pienella paalla viivat paksummiksi (luettavuus)
  const lwMin = 1.1;

  function T(x, y, z) {
    const X = x * ct + z * st, Z = -x * st + z * ct;
    const Y = y - 0.6;
    const Y2 = Y * cp - Z * sp + 0.6, Z2 = Y * sp + Z * cp;
    const dxx = X, dyy = Y2 - 1.9;
    return [opt.x + (dxx * cr - dyy * sr) * u, opt.y + ((dxx * sr + dyy * cr) + 1.9) * u, Z2];
  }
  // hartiat/paita: kaantyvat vain osan paan kaannosta, ei nyokkausta, vahan kallistusta
  const thb = th * 0.4, cb = Math.cos(thb), sb = Math.sin(thb), rb = roll * 0.1, crb = Math.cos(rb), srb = Math.sin(rb);
  function Tb(x, y, z) {
    const X = x * cb + z * sb, Z = -x * sb + z * cb;
    const dxx = X, dyy = y - 1.9;
    return [opt.x + (dxx * crb - dyy * srb) * u, opt.y + ((dxx * srb + dyy * crb) + 1.9) * u, Z];
  }
  function N(nx, ny, nz) {
    const X = nx * ct + nz * st, Z = -nx * st + nz * ct;
    const Y2 = ny * cp - Z * sp, Z2 = ny * sp + Z * cp;
    return [X * cr - Y2 * sr, X * sr + Y2 * cr, Z2];
  }
  let Lx = -0.52 + 0.32 * Math.sin(th), Ly = -0.55, Lz = 0.65;
  { const l = Math.hypot(Lx, Ly, Lz); Lx /= l; Ly /= l; Lz /= l; }
  const lam = (n3) => { const n = N(n3[0], n3[1], n3[2]); const l = Math.hypot(n[0], n[1], n[2]) || 1; return (n[0] * Lx + n[1] * Ly + n[2] * Lz) / l; };
  const vis = (n3) => N(n3[0], n3[1], n3[2])[2];
  const P = (x, y, off = 0) => T(x, dy(y), zface(x, y) + off);
  const planeP = (pts) => pts.map(([x, y, off]) => P(x, y, off || 0));
  // varjopuoli: kummalla (x-merkki) puolella pinta on varjossa, ja kuinka paljon (k 0..1)
  const limbX = (y) => {   // suurin x, jolla pinta katsoo kameraan (sx=+1 oletus; kaytto: kerrotaan sx:lla ennen kutsua)
    return (sx) => {
      const lv = lvl(y); let best = 0;
      for (let x = 0; x <= lv.a; x += lv.a / 24) {
        const z = zface(x, y), zz = Math.max(z, 0.02);
        const n = N(sx * x / (lv.a * lv.a), 0, zz / (lv.zf * lv.zf));
        if (n[2] > 0.03) best = x; else break;
      }
      return best;
    };
  };
  const sideK = (sx) => clamp((0.40 - lam([sx * 0.8, 0, 0.6])) / 0.5, 0, 1);
  const kS = { '-1': sideK(-1), '1': sideK(1) };
  const shadowSign = kS['1'] >= kS['-1'] ? 1 : -1;

  const poly = (pts, fill, strokeCol, lw) => {
    if (pts.length < 3) return;
    ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]); ctx.closePath();
    if (fill) { ctx.fillStyle = fill; ctx.fill(); }
    if (strokeCol) { ctx.strokeStyle = strokeCol; ctx.lineWidth = lw || 1; ctx.lineJoin = 'round'; ctx.stroke(); }
  };
  const phs = [HH(seed, 901) * 6.28, HH(seed, 902) * 6.28];
  const wob = (i) => 1 + 0.14 * Math.sin(i * 0.37 + phs[0]) + 0.08 * Math.sin(i * 0.91 + phs[1]);
  function ribbon(pts, wpx, color) {
    const n = pts.length; if (n < 2) return;
    const Lp = [], Rp = [];
    for (let i = 0; i < n; i++) {
      const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)];
      let tx = b[0] - a[0], ty = b[1] - a[1]; const l = Math.hypot(tx, ty) || 1; tx /= l; ty /= l;
      const nx = -ty, ny = tx, w = Math.max(typeof wpx === 'function' ? wpx(i, nx, ny, n) : wpx, 0) / 2;
      Lp.push([pts[i][0] + nx * w, pts[i][1] + ny * w]); Rp.push([pts[i][0] - nx * w, pts[i][1] - ny * w]);
    }
    ctx.beginPath(); ctx.moveTo(Lp[0][0], Lp[0][1]);
    for (let i = 1; i < n; i++) ctx.lineTo(Lp[i][0], Lp[i][1]);
    for (let i = n - 1; i >= 0; i--) ctx.lineTo(Rp[i][0], Rp[i][1]);
    ctx.closePath(); ctx.fillStyle = color || V.viiva; ctx.fill();
  }
  const lds = (() => { const l = Math.hypot(Lx, Ly) || 1; return [Lx / l, Ly / l]; })();
  const W = (base) => Math.max(base * u * Math.max(pyr, 0.0) , 0);
  const lw = (c) => Math.max(c * u, lwMin);   // viivan paksuus px, vahintaan lwMin
  const shadowW = (c, k = 1.0, sign = 1) => (i, nx, ny) => lw(c) * wob(i) * (1 + k * clamp(-(nx * sign * lds[0] + ny * sign * lds[1]), 0, 1) * 1.1);
  const taper = (c, k = 0.35) => (i, nx, ny, n) => lw(c) * wob(i) * (k + (1 - k) * Math.sin(Math.PI * (i + 0.5) / n));
  const hullPathOf = (Hh) => () => { ctx.beginPath(); ctx.moveTo(Hh[0][0], Hh[0][1]); for (const q of Hh) ctx.lineTo(q[0], q[1]); ctx.closePath(); };

  // ---------- geometria ----------
  const LV = []; for (let y = -1; y <= 1.0001; y += 0.04) LV.push(y);
  const headPts = [];
  for (const y of LV) { const lv = lvl(y), yy = dy(y); for (let k = 0; k < 36; k++) { const s = sec(lv, (k / 36) * 6.2832); headPts.push(T(s[0], yy, s[1])); } }
  const H = hull(headPts), Hdir = area(H) > 0 ? 1 : -1, hullPath = hullPathOf(H);
  const headC = T(0, -0.2, 0);
  if (opt.tyyli === 'vedos') {
    return vedos({ ctx, opt, e, u, T, Tb, N, P, planeP, lam, vis, kS, shadowSign, limbX, H, hull, headC, ribbon, poly, crom, wob, lds, hullPathOf, seed, wind, Lx, Ly, th, sstepF: sstep, HHf: HH, kaulaA, KZ: KAULA_Z, lvlF: lvl, zfaceF: zface, dy });
  }

  // ================= 1. KAULA =================
  {
    const ys = []; for (let y = 0.5; y <= 1.8001; y += 0.1) ys.push(y);
    const NP = (x, y) => { const a = kaulaA(y), uu = Math.min(Math.abs(x) / a, 1); return T(x, y, KAULA_Z + 0.36 * Math.pow(Math.max(0, 1 - Math.pow(uu, 2.4)), 1 / 2.4)); };
    const nPts = []; for (const y of ys) for (let k = 0; k < 24; k++) { const s = sec({ a: kaulaA(y), zf: 0.36, zb: 0.36, n: 2.4 }, (k / 24) * 6.2832, KAULA_Z); nPts.push(T(s[0], y, s[1])); }
    const NH = hull(nPts), nPath = hullPathOf(NH);
    poly(NH, V.ihoValo);
    ctx.save(); nPath(); ctx.clip();
    // varjopuoli: yksi pinta
    const k = kS[String(shadowSign)], xt = 0.04 + 0.28 * (1 - k);
    if (k > 0.05) poly([...ys.map((y) => NP(shadowSign * xt * kaulaA(y) / 0.34, y)), ...ys.slice().reverse().map((y) => NP(shadowSign * kaulaA(y) * 1.1, y))], V.ihoVarjo);
    // leuan alainen varjo (yksi muoto)
    poly([[-0.42, 0.55], [0.42, 0.55], [0.4, 1.0], [0.18 * shadowSign + 0.1, 1.28], [-0.1, 1.18], [-0.4, 0.95]].map(([x, y]) => NP(x, y)), V.ihoVarjo);
    ctx.restore();
    // kaksi viivaa + kuoppa
    ribbon(NH.concat([NH[0]]), shadowW(0.011, 0.9, Hdir), V.viiva);
    ribbon(crom([NP(-0.09, 1.56), NP(0, 1.62), NP(0.09, 1.56)], 5), taper(0.009, 0.3), V.ihoSyva);
    // paita: hartialinja, kaulus
    const S3 = (x, y, z) => Tb(x, y, z);
    const shirt = [[-0.42, 1.52, 0.1], [-1.15, 1.72, -0.05], [-1.62, 2.0, 0.0], [-2.0, 7, 0.0], [2.0, 7, 0.0], [1.62, 2.0, 0.0], [1.15, 1.72, -0.05], [0.42, 1.52, 0.1], [0.22, 1.7, 0.3], [0, 1.98, 0.42], [-0.22, 1.7, 0.3]].map(([x, y, z]) => S3(x, y, z));
    poly(shirt, V.valkuainen);
    ctx.save(); hullPathOf(shirt)(); ctx.clip();
    const sx_ = shadowSign;
    poly([[sx_ * 0.1, 1.3, 0.1], [sx_ * 1.9, 1.5, 0], [sx_ * 2.4, 7, 0], [sx_ * 0.35, 7, 0.1], [sx_ * 0.3, 2.2, 0.35], [sx_ * 0.12, 1.9, 0.4]].map(([x, y, z]) => S3(x, y, z)), V.valkuainenVarjo);
    // kankaan poimu
    ribbon(crom([[sx_ * -0.5, 2.4, 0.3], [sx_ * -0.55, 2.9, 0.3], [sx_ * -0.5, 3.4, 0.3]].map(([x, y, z]) => S3(x, y, z)), 5), taper(0.007, 0.2), V.valkuainenVarjo);
    ctx.restore();
    ribbon(crom([S3(-0.42, 1.52, 0.1), S3(-1.15, 1.72, -0.05), S3(-1.62, 2.0, 0)], 5), shadowW(0.011, 0.8, Hdir), V.viiva);
    ribbon(crom([S3(0.42, 1.52, 0.1), S3(1.15, 1.72, -0.05), S3(1.62, 2.0, 0)], 5), shadowW(0.011, 0.8, Hdir), V.viiva);
    ribbon(crom([S3(-0.42, 1.52, 0.1), S3(-0.22, 1.7, 0.3), S3(0, 1.98, 0.42), S3(0.22, 1.7, 0.3), S3(0.42, 1.52, 0.1)], 5), taper(0.009, 0.5), V.viiva);
  }

  // ================= TUKKA: apu =================
  const projS = (psi, phi, R, wscale = 1) => {
    const cps = Math.max(0.85, Math.cos(psi)), cph = Math.cos(phi), sph = Math.sin(phi);
    return T(R * 0.68 * cps * sph, -0.30 - 0.72 * Math.sin(psi), R * (cph > 0 ? 0.64 : 0.86) * cps * cph);
  };
  const lockDefs = [  // phi0, psi0, psiEnd, swirl, width, nimi
    [0.25, 78, 16, -0.85, 0.20],   // otsakutri: vasemman kulman yli
    [0.95, 70, 20, 0.3, 0.17], [1.55, 62, -22, 0.1, 0.17], [2.4, 62, -52, 0.15, 0.19],
    [-1.55, 62, -22, -0.1, 0.17], [-0.75, 72, 26, -0.25, 0.17], [3.1, 60, -56, 0.0, 0.2], [-2.4, 62, -50, -0.12, 0.18],
  ];
  const locks = lockDefs.map(([phi0, psi0d, psiEd, swirl, w0], k) => {
    const psi0 = psi0d * Math.PI / 180, psiE = psiEd * Math.PI / 180;
    const pts = []; let zs = 0, l = 0;
    for (let i = 0; i < 10; i++) {
      const s = i / 9, psi = psi0 + (psiE - psi0) * Math.pow(s, 0.9);
      const phi = phi0 + swirl * s + 0.12 * Math.sin(2.4 * s + k * 1.7);
      const Rr = 1.0 + 0.09 * Math.sin(Math.PI * Math.min(1, s * 1.1)) + 0.07 * s;
      const p = projS(psi, phi, Rr);
      p[0] += wind.x * u * 0.22 * s * s; p[1] += wind.y * u * 0.15 * s * s;
      pts.push(p); zs += p[2];
      if (i === 5) l = lam([Math.sin(phi) * 1.0, (-0.3 - 0.72 * Math.sin(psi) + 0.3) * 0.8, Math.cos(phi) * 0.8]);
    }
    return { pts: crom(pts, 5), w0, depth: zs / 10, L: l, id: k };
  });
  const loose = [];
  for (let k = 0; k < 13; k++) {
    const r = (j) => HH(seed, 100 + k, j);
    const phi0 = ((k + 0.5) / 13) * 6.2832 + (r(1) - 0.5) * 0.4;
    const psi0 = (28 + 40 * r(2)) * Math.PI / 180, psiE = (-30 - 40 * r(3)) * Math.PI / 180;
    const front = false; if (Math.cos(phi0) > 0.15) continue;
    const pts = []; let zs = 0;
    for (let i = 0; i < 9; i++) {
      const s = i / 8, psi = psi0 + ((front ? 10 * Math.PI / 180 : psiE) - psi0) * Math.pow(s, 0.9);
      const phi = phi0 + (r(5) - 0.5) * 0.5 * s;
      const Rr = 1.10 + 0.22 * s + 0.1 * (r(6) - 0.5);
      const p = projS(psi, phi, Rr);
      const ws = s * s;
      p[0] += wind.x * u * (0.7 + 0.5 * r(7)) * ws; p[1] += wind.y * u * 0.5 * ws + 0.08 * u * ws;   // jalkiliike: karki taipuu eniten
      p[0] += Math.sin(s * 5 + r(8) * 6) * 0.025 * u * s;
      pts.push(p); zs += p[2];
    }
    loose.push({ pts: crom(pts, 4), depth: zs / 9, id: k, w0: 0.011 + 0.006 * r(9) });
  }
  const strokeInk = (c) => Math.max(c * u, 1.0);
  function drawLock(s) {
    const n = s.pts.length;
    const wf = (i) => { const t = i / (n - 1); return (s.w0 * u * (1 - Math.pow(t, 1.6)) * (1 + 0.12 * Math.sin(t * 7 + s.id))) * sstep(0, 0.3, t); };
    ribbon(s.pts, (i) => wf(i) + strokeInk(0.0075) * sstep(0, 0.3, i / (n - 1)), V.viiva);
    ribbon(s.pts, wf, V.tukka);
    // varjosävy: kapeampi nauha varjon puolelle
    const mid = s.pts[n >> 1], nxt = s.pts[(n >> 1) + 1];
    let tx = nxt[0] - mid[0], ty = nxt[1] - mid[1]; const tl = Math.hypot(tx, ty) || 1; tx /= tl; ty /= tl;
    const sgn = (-ty * -lds[0] + tx * -lds[1]) >= 0 ? 1 : -1;   // normaali (-ty,tx) kohti varjoa?
    const off = s.pts.map((p, i) => { const a = s.pts[Math.max(0, i - 1)], b = s.pts[Math.min(n - 1, i + 1)]; let dx = b[0] - a[0], dyy = b[1] - a[1]; const l = Math.hypot(dx, dyy) || 1; return [p[0] + (-dyy / l) * sgn * wf(i) * 0.22, p[1] + (dx / l) * sgn * wf(i) * 0.22]; });
    ribbon(off.slice(1, n - 1), (i) => wf(i + 1) * 0.5, V.tukkaVarjo);
  }
  function drawLoose(s) {
    const n = s.pts.length, wf = (i) => { const t = i / (n - 1); return Math.max(s.w0 * u * (1 - 0.85 * t), 1.1); };
    ribbon(s.pts, (i) => wf(i) + 1.3, V.viiva);
    ribbon(s.pts, wf, V.tukkaVarjo);
  }

  // ================= 2. TAKATUKKA (paan takana) =================
  for (const s of locks.slice().sort((a, b) => a.depth - b.depth)) if (s.depth < -0.3) drawLock(s);
  for (const s of loose) if (s.depth < -0.3) drawLoose(s);

  // ================= 3. PAA =================
  hullPath(); ctx.fillStyle = V.ihoValo; ctx.fill();
  ctx.save(); hullPath(); ctx.clip();
  // YKSI yhtenainen varjomuoto (kulmaluu -> silmakuoppa -> nenan sivu -> poski -> leuan alus)
  const shadowShape = (sx, k) => {
    const xt = 0.05 + 0.72 * (1 - k);
    const x2 = (d) => Math.min(xt + d, 0.9);
    const pts = [
      [xt, -0.27], [0.34, -0.29], [0.62, -0.2], [0.9, -0.1], [0.9, 0.3], [0.8, 0.6], [0.55, 0.95], [0.3, 1.06], [Math.min(xt * 0.4, 0.2), 1.04],
      [x2(0.02), 0.84], [x2(0.12), 0.64], [x2(0.04), 0.5], [x2(0.1), 0.36], [x2(0.16), 0.24], [x2(0.02), 0.1], [xt, -0.1],
    ];
    return pts.map(([x, y]) => { const lx = limbX(y)(sx); return P(sx * Math.min(x, Math.max(lx, 0)), y, 0); });
  };
  for (const sx of [-1, 1]) {
    const k = kS[String(sx)];
    if (k > 0.04 && 0.05 + 0.72 * (1 - k) < limbX(0.1)(sx)) poly(shadowShape(sx, k), V.ihoVarjo);
    // silmakuoppa myos valon puolella (pieni): kulmaluun alla
    if (k < 0.7) {
      const f = 0.8;
      poly(planeP([[0.1, -0.2, 0], [0.26, -0.235, 0.02], [0.46, -0.19, 0], [0.5, -0.05, -0.03], [0.4, 0.06, -0.03], [0.24, 0.05, -0.02], [0.13, 0.02, -0.01]].map(([x, y, z]) => [sx * (0.26 + (x - 0.26) * f), -0.02 + (y + 0.02) * f, z])), V.ihoVarjo);
    }
  }
  ctx.restore();
  ribbon(H.concat([H[0]]), shadowW(0.0125, 1.0, Hdir), V.viiva);

  // ================= 4. KORVA (lahin, osin tukan alla) =================
  const earVis = (sx) => vis([sx * 0.95, 0, 0.1]);
  const earLocal = [[0.05, 0.02], [-0.03, -0.05], [-0.14, -0.06], [-0.22, 0.0], [-0.24, 0.12], [-0.2, 0.26], [-0.12, 0.36], [-0.04, 0.37], [0.0, 0.28], [0.035, 0.15]];
  for (const sx of [-1, 1]) {
    if (earVis(sx) <= 0.15) continue;
    const ep = crom(earLocal.map(([zz, yy]) => { const y = yy; const lv = lvl(y); const xo = lv.a * 0.99 + 0.02 + 0.05 * clamp(-zz / 0.25, 0, 1); return T(sx * xo, y, zz - 0.05); }), 4, true);
    poly(ep, lam([sx * 0.9, 0, 0.3]) < 0.3 ? V.ihoVarjo : V.ihoValo, V.viiva, lw(0.009));
    ribbon(crom([[-0.02, 0.05], [-0.12, 0.08], [-0.17, 0.18], [-0.1, 0.28]].map(([zz, yy]) => { const lv = lvl(yy); return T(sx * (lv.a * 0.99 + 0.045), yy, zz - 0.05); }), 4), taper(0.006, 0.2), V.ihoSyva);
  }

  // ================= 5. SILMAT =================
  const pj = clamp(e.poskiJannitys, 0, 1), kurt = clamp(e.kulmaKurtistus, 0, 1);
  function eye(sx) {
    if (vis([sx * 0.35, 0, 0.94]) < 0.04) return;
    const ex = sx * 0.275, ey = -0.02, ew = 0.14;
    const lum = clamp(e.luomiAukko, 0, 1), alaJ = clamp(e.alaluomiJannitys, 0, 1);
    const sad = Math.max(0, e.kulmaSisa), ang = Math.max(0, -e.kulmaSisa);
    const hU = 0.006 + 0.085 * lum * (1 - 0.25 * pj), hL = 0.020 * (1 - 0.6 * alaJ) + 0.004;
    const f = (t) => {
      let v = Math.pow(Math.max(0, 1 - t * t), 0.8) * (1 - 0.1 * t);
      v *= 1 - 0.5 * ang * Math.max(0, (1 - t) / 2) * (0.5 + 0.5 * kurt);
      v *= 1 - 0.3 * sad * Math.max(0, (t + 1) / 2);
      return v;
    };
    const cy = (t) => ey - 0.014 * t + 0.008 * (1 - t) / 2;
    const up = [], lo = [];
    for (let i = 0; i <= 8; i++) { const t = -1 + i / 4; up.push([ex + sx * ew * t, cy(t) - hU * f(t), -0.03]); }
    for (let i = 1; i <= 7; i++) { const t = 1 - i / 4; lo.push([ex + sx * ew * t, cy(t) + hL * Math.pow(Math.max(0, 1 - t * t), 0.9), -0.03]); }
    const upP3 = planeP(up), upP = crom(upP3, 5), loP = crom([upP3[8], ...planeP(lo), upP3[0]], 5);
    const opening = upP.concat(loP.slice(1, -1));
    const closed = lum < 0.07;
    if (!closed) {
      ctx.save();
      ctx.beginPath(); ctx.moveTo(opening[0][0], opening[0][1]); for (const q of opening) ctx.lineTo(q[0], q[1]); ctx.closePath(); ctx.clip();
      ctx.fillStyle = V.valkuainenVarjo; const bx = opening.reduce((m, q) => Math.min(m, q[0]), 1e9), by = opening.reduce((m, q) => Math.min(m, q[1]), 1e9); ctx.fillRect(bx - 4, by - 4, 300, 300);
      // iiris
      const zE = zface(ex, ey) - 0.14, Rb = 0.15;
      const cam = opt.katse;
      const gx = clamp(-st, -0.6, 0.6) * cam + e.katseX * 0.62, gy = e.katseY * 0.4;
      let g = [gx, gy, 1]; { const l = Math.hypot(g[0], g[1], g[2]); g = [g[0] / l, g[1] / l, g[2] / l]; }
      const e1 = (() => { const a = [g[2], 0, -g[0]]; const l = Math.hypot(a[0], a[2]) || 1; return [a[0] / l, 0, a[2] / l]; })();
      const e2 = [g[1] * e1[2] - g[2] * e1[1], g[2] * e1[0] - g[0] * e1[2], g[0] * e1[1] - g[1] * e1[0]];
      const ri = 0.08;
      const ic = [ex + Rb * g[0], dy(ey) + Rb * g[1], zE + Rb * g[2]];
      const disc = (r) => { const a = []; for (let kk = 0; kk < 24; kk++) { const A = (kk / 24) * 6.2832; a.push(T(ic[0] + r * (Math.cos(A) * e1[0] + Math.sin(A) * e2[0]), ic[1] + r * (Math.cos(A) * e1[1] + Math.sin(A) * e2[1]), ic[2] + r * (Math.cos(A) * e1[2] + Math.sin(A) * e2[2]))); } return a; };
      poly(disc(ri), V.iirisVarjo, V.viiva, lw(0.006));
      poly(disc(ri * 0.42), V.viiva, null);
      const hp = T(ic[0] + ri * (-0.3 * e1[0] - 0.45 * e2[0]), ic[1] + ri * (-0.3 * e1[1] - 0.45 * e2[1]), ic[2] + ri * (-0.3 * e1[2] - 0.45 * e2[2]));
      const rr = Math.max(0.009 * u, 1.1); poly([[hp[0] - rr, hp[1] - rr], [hp[0] + rr, hp[1] - rr], [hp[0] + rr, hp[1] + rr], [hp[0] - rr, hp[1] + rr]], V.valkuainen);
      ctx.restore();
    }
    // alaluomi: lähes nakymaton
    ribbon(loP, taper(0.0035, 0.1), V.ihoSyva);
    // ylaluomi: paksu paaviiva, ulkonurkassa lenkki
    const ext = planeP([[up[8][0] + sx * 0.035, up[8][1] + 0.004, -0.03]]);
    ribbon(upP.concat(ext), (i, nx, ny, n) => lw(0.017) * wob(i + 3) * (0.45 + 0.85 * Math.pow(i / (n - 1), 0.8)) * (closed ? 1.15 : 1), V.viiva);
  }
  for (const sx of [-1, 1]) eye(sx);

  // ================= 6. KULMAT =================
  function brow(sx) {
    if (vis([sx * 0.4, -0.2, 0.9]) < 0.04) return;
    const dEpa = sx * e.epasymmetria * 0.7;   // + epasymmetria: vasen (sx=-1) kulma alas, oikea ylos
    const kSi = clamp(e.kulmaSisa + dEpa, -1, 1), kUl = clamp(e.kulmaUlko + dEpa * 0.8, -1, 1);
    const asy = (v, upc, dn) => (v > 0 ? v * upc : v * dn);
    const xi = sx * (0.065 - 0.04 * kurt), xo = sx * 0.55, xp = sx * 0.33;
    const yi = -0.125 - asy(kSi, 0.22, 0.12) + 0.03 * kurt;
    const yo = -0.15 - asy(kUl, 0.2, 0.1) - 0.02 * Math.max(0, -kSi);
    const yp = lerp(yi, yo, 0.55) - 0.045 * (1 - 0.6 * kurt) - 0.02 * Math.max(0, kUl);
    const c = [[xi, yi], [lerp(xi, xp, 0.5), lerp(yi, yp, 0.6)], [xp, yp], [lerp(xp, xo, 0.55), lerp(yp, yo, 0.55)], [xo, yo]];
    const th0 = [0.07, 0.065, 0.055, 0.04, 0.015];
    const top = c.map(([x, y], i) => [x, y - th0[i] * 0.55, 0.07]);
    const bot = c.map(([x, y], i) => [x, y + th0[i] * 0.45, 0.065]);
    ctx.save(); hullPath(); ctx.clip();
    poly(planeP(top).concat(planeP(bot).reverse()), V.tukkaSyva, V.viiva, lw(0.006));
    ctx.restore();
  }
  for (const sx of [-1, 1]) brow(sx);
  // otsan ja kulmien välin viivat (vain voimakkaassa ilmeessä)
  if (kurt > 0.3) for (const sx of [-1, 1]) ribbon(crom([P(sx * 0.04, -0.3), P(sx * 0.045, -0.2), P(sx * 0.03, -0.14)], 5), taper(0.007 * kurt, 0.2), V.ihoSyva);

  // ================= 7. NENA (pieni, pelkistetty) =================
  {
    const sier = clamp(e.sieraimet, 0, 1), s = shadowSign;
    const p3 = (a) => P(a[0], a[1], a[2]);
    const bt = [s * 0.05, -0.10, 0.04], bm = [s * 0.055, 0.12, 0.10], al = [s * (0.10 + 0.03 * sier), 0.32, 0.09], bs = [s * 0.06, 0.365, 0.12];
    const tip = [0, 0.31, 0.225], sub = [0, 0.395, 0.08];
    // nenan siluetti: kaantyneessa paassa nena ulottuu paan ulkorajan yli; taytetaan koko nena ihosavylla (ei vain varjopuolta),
    // jotta karki ja siipi nakyvat kokonaan eika paan ymparysviiva halkaise nenaa
    const pf2 = sstep(0.15, 0.7, Math.abs(th)), sg = Math.sign(th) || 1;
    if (pf2 > 0.02) {
      poly(crom([[0, -0.10, 0.04], [0, 0.12, 0.10], tip, [0, 0.355, 0.15], sub].map(p3), 5).concat([[0, 0.40, -0.04], [0, 0.12, -0.04], [0, -0.10, -0.04]].map(p3)), V.ihoValo);
      poly([[0, 0.12, 0.10], [sg * 0.055 * pf2, 0.12, 0.10], [sg * (0.10 + 0.03 * sier) * pf2, 0.32, 0.09], [sg * 0.06 * pf2, 0.365, 0.12], sub].map(p3), V.ihoValo);
      if (sg !== s) ribbon(crom([[sg * 0.048, -0.1, 0.035], [sg * 0.055, 0.12, 0.10], [sg * 0.075, 0.24, 0.09], [sg * 0.10, 0.32, 0.09], [sg * 0.06, 0.365, 0.12]].map(p3), 5), taper(0.0095 * pf2, 0.3), V.viiva);
    }
    // valopuolen (lahi) siipi, kun paa on kaantynyt varjopuolelle (sg === s): nena nakyy valoisana kylkena posken varjoa vasten;
    // x-ulottuvuus kasvaa jatkuvasti (pn), joten ei hyppya. Ilman tata nena hukkui posken varjoon (kaanto +0.15..+0.85).
    const pn = sg === s ? sstep(0.05, 0.5, Math.abs(th)) : 0;
    const nr = -s * pn;   // lahipuolen x-kerroin
    if (pn > 0.02) {
      poly(crom([[nr * 0.05, -0.10, 0.04], [nr * 0.055, 0.12, 0.10], [nr * 0.075, 0.24, 0.09], [nr * (0.10 + 0.03 * sier), 0.32, 0.09], [nr * 0.06, 0.365, 0.12]].map(p3), 5)
        .concat([sub, tip, [0, 0.355, 0.15], [0, 0.12, 0.10], [0, -0.10, 0.04]].map(p3)), V.ihoValo);
    }
    // varjopuolen pinta
    poly([bt, bm, al, bs, [0, 0.35, 0.18], [0, 0.0, 0.07]].map(p3), V.ihoVarjo);
    if (pn > 0.02) {   // lahipuolen siivenreuna + sierainvarjo karjen alla
      ribbon(crom([[nr * 0.075, 0.24, 0.09], [nr * (0.10 + 0.03 * sier), 0.32, 0.09], [nr * 0.06, 0.365, 0.12], [nr * 0.02, 0.385, 0.17]].map(p3), 4), taper(0.0085 * pn, 0.3), V.viiva);
      poly([[nr * 0.03, 0.375, 0.13], [nr * 0.075, 0.352, 0.115], [nr * 0.04, 0.395, 0.15]].map(p3), V.ihoSyva);
    }
    // varjopuolen reunaviiva (selka -> siipi)
    ribbon(crom([[s * 0.048, -0.1, 0.035], bm, [s * 0.075, 0.24, 0.09], al, bs].map(p3), 5), shadowW(0.0095, 1.0, 1), V.viiva);
    // kaerme: lyhyt koukku karjen alle
    ribbon(crom([[s * 0.075, 0.36, 0.11], [s * 0.03, 0.385, 0.2], [0, 0.375, 0.2]].map(p3), 4), taper(0.0085, 0.3), V.viiva);
    // profiili: keskilinja
    const pf = sstep(0.5, 1.15, Math.abs(th));
    if (pf > 0.02) ribbon(crom([[0, -0.1, 0.04], [0, 0.12, 0.10], tip, [0, 0.355, 0.15], sub].map(p3), 5), taper(0.0095 * pf + 0.0005, 0.25), V.viiva);
    if (sier > 0.5) { const q = [[s * 0.06, 0.345, 0.12], [s * (0.115 + 0.03 * sier), 0.33, 0.09], [s * 0.09, 0.375, 0.1]].map(p3); poly(q, V.viiva); }
  }

  // ================= 8. SUU =================
  {
    const open = Math.max(clamp(e.suuAukko, 0, 1), hu), sn = clamp(e.ylahuuliNosto, 0, 1);
    const openH = 0.14 * open + 0.03 * sn + 0.13 * hu;
    const ym = 0.64, hw = 0.20 * (1 + 0.55 * e.suuLeveys) * (1 + 0.1 * sn) * (1 - 0.22 * hu);
    const ec = e.epasymmetria;
    const yc = (sx) => ym - 0.095 * e.suuKaari + 0.3 * openH + (sx > 0 ? 0 : 0) - sx * 0.035 * ec * (e.suuKaari < 0 ? 1 : 0.4);   // uhmassa toinen suupieli kireämmin
    const ts = []; for (let i = 0; i <= 14; i++) ts.push(-1 + i / 7);
    const expo = 1.6 + 3.4 * clamp(open * 1.5, 0, 1);
    const gR = (t) => Math.pow(Math.max(0, 1 - t * t), 0.6);   // huuto: pyoreahko suuaukko (puoliellipsi), kulmat pysyvat yc:ssa
    const yU = (t) => { const a = lerp(ym - 0.025 * sn, yc(Math.sign(t) || 1), Math.pow(Math.abs(t), expo)); return hu > 0 ? lerp(a, yc(Math.sign(t) || 1) + (ym - 0.025 * sn - yc(Math.sign(t) || 1)) * gR(t), hu) : a; };
    const yL = (t) => { const a = lerp(ym + openH, yc(Math.sign(t) || 1), Math.pow(Math.abs(t), expo * 1.1)); return hu > 0 ? lerp(a, yc(Math.sign(t) || 1) + (ym + openH - yc(Math.sign(t) || 1)) * gR(t), hu) : a; };
    // huudossa suupielet vetaytyvat taakse (profiilissa suu nakyy syvana kiilana, ei kapeana viirona)
    const off = (t) => 0.07 * Math.pow(Math.max(0, 1 - t * t), 0.5) - 0.17 * hu * t * t;
    const pU = ts.map((t) => P(t * hw, yU(t), off(t)));
    const pL = ts.map((t) => P(t * hw, yL(t), off(t)));
    // ylahuuli: varjosävy-kaari
    const thU = (t) => (0.042 * (1 - Math.pow(Math.abs(t), 1.4)) * (1 - 0.5 * sn) + 0.004);
    const pUo = ts.map((t) => P(t * hw, yU(t) - thU(t), off(t) + 0.01));
    poly(pUo.concat(pU.slice().reverse()), V.ihoVarjo, null);
    // alahuuli: lyhyt varjoviiva alle
    const thL = (t) => 0.06 * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(t), 1.8)), 0.8);
    const pLo = ts.map((t) => P(t * hw * 0.8, yL(t * 0.8) + thL(t) * 1.0, off(t) + 0.005));
    const inner = pU.concat(pL.slice().reverse());
    if (openH > 0.008) {
      ctx.save(); ctx.beginPath(); ctx.moveTo(inner[0][0], inner[0][1]); for (const q of inner) ctx.lineTo(q[0], q[1]); ctx.closePath(); ctx.clip();
      poly(inner, V.suuSisa);
      // hampaat yhtena vaaleana kaistana
      const tU = hu > 0 ? Math.min(openH * lerp(0.7, 0.26, hu), 0.05 + 0.025 * sn) : Math.min(openH * 0.7, 0.05 + 0.025 * sn);
      if (hu > 0.3) {   // kieli: tumma ruskea muoto alaleuan sisapuolella
        const tg = ts.map((t) => P(t * hw * 0.85, yL(t) - 0.55 * (yL(t) - yU(t)) * Math.pow(Math.max(0, 1 - t * t), 0.7) * 0.8, off(t) - 0.02));
        const tl = ts.map((t) => P(t * hw * 0.85, yL(t) + 0.02, off(t) - 0.02));
        poly(tg.concat(tl.slice().reverse()), V.ihoSyva);
      }
      if (open > 0.3 || sn > 0.3) {
        const tb = ts.map((t) => P(t * hw * 0.93, yU(t), off(t) - 0.005));
        const tt = ts.map((t) => P(t * hw * 0.93, Math.min(yU(t) + tU * (1 - Math.pow(Math.abs(t), 3)), yL(t)), off(t) - 0.005));
        poly(tb.concat(tt.slice().reverse()), V.valkuainen);
      }
      ctx.restore();
    }
    ribbon(pU, (i) => lw(openH > 0.008 ? 0.009 : 0.014) * (0.5 + 0.9 * (1 - Math.abs(ts[i]))) * wob(i), V.viiva);
    if (openH > 0.008) ribbon(pL, (i) => lw(0.009) * (0.5 + 0.6 * (1 - Math.abs(ts[i]))) * wob(i), V.viiva);
    ribbon(pLo.slice(3, 12), taper(0.0075, 0.1), V.ihoSyva);
    // suupielten viivat
    for (const sx of [-1, 1]) {
      if (vis([sx * 0.4, 0.6, 0.9]) < 0.04) continue;
      const c0 = P(sx * hw, yc(sx), off(1)), c1 = P(sx * (hw + 0.03), yc(sx) + 0.02 * Math.sign(-e.suuKaari || 1), 0);
      ribbon([c0, c1], taper(0.011, 0.5), V.viiva);
    }
    // purentalihas
    if (pj > 0.3) for (const sx of [-1, 1]) { if (vis([sx * 0.6, 0.3, 0.5]) < 0.1) continue; ribbon(crom([P(sx * 0.58, 0.22), P(sx * 0.54, 0.45), P(sx * 0.4, 0.72)], 5), taper(0.007 * pj, 0.1), V.ihoSyva); }
    // poskiviiva (jannitys): nenasta suupielen ohi
    if (pj > 0.2 || sn > 0.3) for (const sx of [-1, 1]) {
      if (vis([sx * 0.4, 0.2, 0.9]) < 0.04) continue;
      ribbon(crom([P(sx * 0.15, 0.36), P(sx * 0.22, 0.5, 0.02), P(sx * (hw + 0.07), yc(sx) + 0.01)], 5), taper(0.005 * Math.max(pj, sn), 0.1), V.ihoSyva);
    }
  }

  // ================= 9. TUKKA (paan paalla) =================
  {
    const M = 44, loop = [], vv = [];
    const HL = [[0, -0.62], [0.2, -0.58], [0.33, -0.42], [0.42, -0.05], [0.5, 0.18], [0.6, 0.22], [0.75, 0.38], [0.9, 0.55], [1, 0.6]];
    const hl = (a) => { let i = 0; while (i < HL.length - 2 && a > HL[i + 1][0]) i++; const A = HL[i], B = HL[i + 1]; return lerp(A[1], B[1], clamp((a - A[0]) / (B[0] - A[0]), 0, 1)); };
    for (let i = 0; i < M; i++) {
      const phi = (i / M) * 6.2832;
      const a = Math.abs(((phi + Math.PI) % 6.2832) - Math.PI) / Math.PI;
      const yh = hl(a) + (HH(seed, i, 50) - 0.5) * 0.06 + (a > 0.38 && i % 2 ? 0.07 : 0);   // sahalaita: suortuvien karjet
      const lv = lvl(yh), c = Math.cos(phi), s = Math.sin(phi), pw = 2 / lv.n;
      const x = 1.06 * lv.a * Math.sign(s) * Math.pow(Math.abs(s), pw), z = 1.06 * (c >= 0 ? lv.zf * Math.pow(Math.abs(c), pw) : -lv.zb * Math.pow(Math.abs(c), pw));
      loop.push(T(x, dy(yh), z));
      vv.push(N(x / (lv.a * lv.a), 0, z / ((z >= 0 ? lv.zf : lv.zb) ** 2))[2] > 0);
    }
    let st0 = -1; for (let i = 0; i < M; i++) if (vv[i] && !vv[(i + M - 1) % M]) { st0 = i; break; }
    if (st0 >= 0) {
      const run = []; for (let k = 0; k < M; k++) { const i = (st0 + k) % M; if (!vv[i]) break; run.push(loop[i]); }
      const A = run[0], B = run[run.length - 1];
      const near = (p) => { let bi = 0, bd = 1e18; H.forEach((q, i) => { const d = (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2; if (d < bd) { bd = d; bi = i; } }); return bi; };
      const iA = near(A), iB = near(B), nH = H.length;
      const arc = (i0, i1) => { const r = [i0]; let i = i0; while (i !== i1) { i = (i + 1) % nH; r.push(i); } return r.map((k) => H[k]); };
      const a1 = arc(iA, iB), a2 = arc(iB, iA);
      const miny = (a) => a.reduce((m, q) => Math.min(m, q[1]), 1e9);
      let capArc = miny(a1) < miny(a2) ? a1.slice().reverse() : a2;
      capArc = capArc.map((q, i, arr) => { const s = i / Math.max(1, arr.length - 1), f = 1 + 0.12 * Math.sin(Math.PI * s) + 0.05 * (HH(seed, i, 60) - 0.5); return [headC[0] + (q[0] - headC[0]) * f, headC[1] + (q[1] - headC[1]) * f]; });
      const capP = crom(run.concat(capArc), 3, true);
      poly(capP, V.tukka, null);
      ctx.save(); ctx.beginPath(); ctx.moveTo(capP[0][0], capP[0][1]); for (const q of capP) ctx.lineTo(q[0], q[1]); ctx.closePath(); ctx.clip();
      { // YKSI varjomuoto massaan
        const dl = Math.hypot(Lx, Ly * 0.3) || 1, dx = -Lx / dl, dyy = -Ly * 0.3 / dl, px = -dyy, py = dx, R = 2.2 * u, off0 = -0.10 * u, rc = T(0, -0.6, 0);
        const pts = [];
        for (let k = -6; k <= 6; k++) { const a = k / 6, zig = (HH(seed, k + 20, 71) - 0.5) * 0.1 * u * (k % 2 ? 1 : 0.3); pts.push([rc[0] + dx * (off0 + zig) + px * a * R, rc[1] + dyy * (off0 + zig) + py * a * R]); }
        pts.push([rc[0] + dx * 3 * u + px * R, rc[1] + dyy * 3 * u + py * R]); pts.push([rc[0] + dx * 3 * u - px * R, rc[1] + dyy * 3 * u - py * R]);
        poly(pts, V.tukkaVarjo, null);
      }
      ctx.restore();
      // massan reunaviiva: uloreuna paksu, hiusraja ohut
      ribbon(crom(capArc, 3), shadowW(0.009, 0.9, Hdir), V.viiva);
      ribbon(crom(run, 3), taper(0.0075, 0.4), V.viiva);
    }
    for (const s of locks.slice().sort((a, b) => a.depth - b.depth)) if (s.depth >= -0.3) drawLock(s);
    for (const s of loose) if (s.depth >= -0.3) drawLoose(s);
  }
}


// =====================================================================================================
// TYYLI 'vedos': 1935 Kalevala-postimerkin henki. Kaksi arvoa: painovari + paperi. Varjo = viivoitus (muotoa seuraavat viillot).
// opt.vedosMassa: 'paperi' (vaalea hahmo, tumma tausta; oletus) | 'vari' (tumma hahmo, vaalea tausta; valo kaiverrettu paperiviivoilla).
// opt.huppu 0..1: hupullinen villapusero (0 niskassa, 1 paassa). Sama rajapinta ja samat ilmeparametrit kuin vektoritilassa.
// =====================================================================================================
export const VEDOS = { vari: 'oklch(0.36 0.11 265)', paperi: 'oklch(0.94 0.025 90)' };

function vedos(c) {
  const { ctx, opt, e, u, T, Tb, N, P, planeP, lam, vis, kS, shadowSign, limbX, H, hull, headC, ribbon, poly, crom, wob, lds, hullPathOf, seed, wind, Lx, Ly, th, sstepF, HHf, kaulaA, KZ, lvlF, zfaceF } = c;
  const INK = VEDOS.vari, PAPER = VEDOS.paperi;
  const paperMode = opt.vedosMassa !== 'vari';
  const BASE = paperMode ? PAPER : INK, MARK = paperMode ? INK : PAPER;
  const h = clamp((opt.huppu || 0) + (e.huppu || 0), 0, 1);
  const pj = clamp(e.poskiJannitys, 0, 1), kurt = clamp(e.kulmaKurtistus, 0, 1);
  const lw = (k) => Math.max(k * u, 1.1);
  const taper = (k, m = 0.3) => (i, nx, ny, n) => lw(k) * wob(i) * (m + (1 - m) * Math.sin(Math.PI * (i + 0.5) / n));
  const swell = (n, wpx) => (i) => wpx * Math.pow(Math.sin(Math.PI * (i + 0.5) / n), 0.8) + 0.3;
  const spBase = Math.max(0.05, 6.5 / u);
  const darkFill = (pts) => { poly(pts, INK); if (!paperMode) ribbon(pts.concat([pts[0]]), lw(0.0045), PAPER); };
  const clipPoly = (pts) => { ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (const q of pts) ctx.lineTo(q[0], q[1]); ctx.closePath(); ctx.clip(); };
  const darkCov = (d) => clamp(paperMode ? d : 1 - d, 0, 0.88);
  const Hsign = (() => { let s = 0; for (let i = 0; i < H.length; i++) { const a = H[i], b = H[(i + 1) % H.length]; s += a[0] * b[1] - b[0] * a[1]; } return s > 0 ? 1 : -1; })();

  // viivoitus paan pinnalla: muotoa seuraavat viillot, katkeavat, paisuvat ja kapenevat
  function hatchFace(dFn, o2 = {}) {
    const sp = o2.sp || spBase, shear = o2.shear ?? 0.12, id = o2.id || 0;
    const n = Math.ceil(1.9 / sp);
    for (let j = 0; j <= n; j++) {
      const c0 = -0.95 + j * sp;
      let t = -1.0 + 0.2 * HHf(seed, j, 11 + id), g = 0;
      while (t < 1.05 && g++ < 12) {
        const len = 0.55 + 0.6 * HHf(seed, j * 13 + g, 12 + id);
        const t1 = Math.min(t + len, 1.05), pts = [], ws = [];
        for (let m = 0; m <= 8; m++) {
          const tt = t + (t1 - t) * m / 8, x = c0 + shear * tt, y = tt;
          const lv = lvlF(y), xs = c0 * lv.a / 0.64 + 0.2 * shear * tt;
          if (Math.abs(xs) > lv.a * 0.98) continue;
          const z = zfaceF(xs, y);
          if (N(xs / (lv.a * lv.a), 0, Math.max(z, 0.02) / (lv.zf * lv.zf))[2] < 0.03) continue;
          pts.push(P(xs, y, 0)); ws.push(darkCov(dFn(xs, y)) * sp * u * Math.pow(Math.sin(Math.PI * (m + 0.5) / 9), 0.7));
        }
        if (pts.length > 3) ribbon(pts, (i) => (ws[i] / (sp * u) < 0.12 ? 0 : Math.max(ws[i], 0.55 * sp * u * Math.pow(Math.sin(Math.PI * (i + 0.5) / pts.length), 0.7))), MARK);
        t = t1 + 0.02 + 0.07 * HHf(seed, j * 7 + g, 13 + id);
      }
    }
  }
  const g2 = (v, m, w) => Math.exp(-(((v - m) / w) ** 2));
  const faceTone = (x, y) => {
    const lv = lvlF(y), z = Math.max(zfaceF(x, y), 0.02), ax = Math.abs(x);
    const ny = -0.6 * sstepF(-0.3, -0.75, y) + 0.9 * sstepF(0.62, 1.0, y);
    const l = lam([x / (lv.a * lv.a), ny, z / (lv.zf * lv.zf)]);
    let d = Math.pow(clamp((0.58 - l) / 0.7, 0, 1), 1.1);
    d += 0.55 * g2(y, -0.02, 0.07) * sstepF(0.05, 0.2, ax) * (1 - sstepF(0.5, 0.62, ax));
    d += 0.5 * g2(y, 0.46, 0.07) * (1 - sstepF(0.1, 0.2, ax));
    d += 0.4 * g2(y, 0.86, 0.05) * (1 - sstepF(0.1, 0.22, ax));
    d += 0.6 * sstepF(0.88, 1.04, y);
    d += 0.28 * g2(y, 0.38, 0.2) * sstepF(0.42, 0.62, ax);
    return clamp(d, 0, 1);
  };
  const sideD = (xt) => (x, y) => 0.35 + 0.55 * clamp((Math.abs(x) - xt) / 0.45, 0, 1) + 0.12 * sstepF(0.55, 1.0, y);
  const litD = (x, y) => (paperMode ? 0.04 + 0.62 * sstepF(0.30, 0.74, Math.abs(x)) : 0.12 + 0.25 * clamp(Math.abs(x) / 0.7, 0, 1));
  const shadowShape = (sx, k) => {
    const xt = 0.05 + 0.72 * (1 - k), x2 = (d) => Math.min(xt + d, 0.9);
    const pts = [[xt, -0.27], [0.34, -0.29], [0.62, -0.2], [0.9, -0.1], [0.9, 0.3], [0.8, 0.6], [0.55, 0.95], [0.3, 1.06], [Math.min(xt * 0.4, 0.2), 1.04], [x2(0.02), 0.84], [x2(0.12), 0.64], [x2(0.04), 0.5], [x2(0.1), 0.36], [x2(0.16), 0.24], [x2(0.02), 0.1], [xt, -0.1]];
    return pts.map(([x, y]) => { const lx = limbX(y)(sx); return P(sx * Math.min(x, Math.max(lx, 0)), y, 0); });
  };
  const shadows = [];
  for (const sx of [-1, 1]) { const k = kS[String(sx)]; if (k > 0.04 && 0.05 + 0.72 * (1 - k) < limbX(0.1)(sx)) shadows.push({ sx, k, xt: 0.05 + 0.72 * (1 - k), poly: shadowShape(sx, k) }); }
  const hullPath = hullPathOf(H);

  // hiukset
  const projS = (psi, phi, R) => { const cps = Math.max(0.85, Math.cos(psi)), cph = Math.cos(phi), sph = Math.sin(phi); return T(R * 0.68 * cps * sph, -0.30 - 0.72 * Math.sin(psi), R * (cph > 0 ? 0.64 : 0.86) * cps * cph); };
  const lockDefs = [[0.25, 78, 16, -0.85, 0.20], [0.95, 70, 20, 0.3, 0.17], [1.55, 56, -22, 0.1, 0.17], [2.4, 56, -52, 0.15, 0.19], [-1.55, 56, -22, -0.1, 0.17], [-0.75, 72, 26, -0.25, 0.17], [3.1, 56, -56, 0.0, 0.2], [-2.4, 56, -50, -0.12, 0.18]];
  const locks = lockDefs.map(([phi0, psi0d, psiEd, swirl, w0], k) => {
    const psi0 = psi0d * Math.PI / 180, psiE = psiEd * Math.PI / 180; const pts = []; let zs = 0, l = 0;
    for (let i = 0; i < 12; i++) {
      const s = i / 11, psi = psi0 + (psiE - psi0) * Math.pow(s, 0.9) * 1.12, phi = phi0 + swirl * s * 1.1 + 0.12 * Math.sin(2.4 * s + k * 1.7);
      const Rr = 1.0 + 0.09 * Math.sin(Math.PI * Math.min(1, s * 1.1)) + 0.08 * s;
      const p = projS(psi, phi, Rr); p[0] += wind.x * u * 0.3 * s * s; p[1] += wind.y * u * 0.2 * s * s + 0.05 * u * s * s * s;
      pts.push(p); zs += p[2]; if (i === 6) l = lam([Math.sin(phi), (-0.72 * Math.sin(psi)) * 0.8, Math.cos(phi) * 0.8]);
    }
    return { pts: crom(pts, 5), w0, depth: zs / 12, L: l, id: k };
  });
  const loose = [];
  for (let k = 0; k < 14; k++) {
    const r = (j) => HHf(seed, 100 + k, j), phi0 = ((k + 0.5) / 14) * 6.2832 + (r(1) - 0.5) * 0.4;
    if (Math.cos(phi0) > 0.15) continue;
    const psi0 = (28 + 40 * r(2)) * Math.PI / 180, psiE = (-30 - 40 * r(3)) * Math.PI / 180, pts = []; let zs = 0;
    for (let i = 0; i < 9; i++) {
      const s = i / 8, psi = psi0 + (psiE - psi0) * Math.pow(s, 0.9), phi = phi0 + (r(5) - 0.5) * 0.5 * s, Rr = 1.08 + 0.26 * s + 0.1 * (r(6) - 0.5);
      const p = projS(psi, phi, Rr), ws = s * s * s;
      p[0] += wind.x * u * (0.9 + 0.6 * r(7)) * ws + Math.sin(s * 5 + r(8) * 6) * 0.03 * u * s; p[1] += wind.y * u * 0.6 * ws + 0.1 * u * ws;
      pts.push(p); zs += p[2];
    }
    loose.push({ pts: crom(pts, 4), depth: zs / 9, id: k });
  }
  function drawLoose(s) { const n = s.pts.length; ribbon(s.pts, (i) => Math.max(1.5 * (1 - 0.8 * i / (n - 1)) * Math.max(u / 220, 0.7), 0.9), MARK); }
  function drawLock(s, fade) {
    const n = s.pts.length; if (fade <= 0.02) return;
    const wf = (i) => { const t = i / (n - 1); return s.w0 * u * Math.pow(Math.max(0, 1 - t), 1.1) * sstepF(0, 0.25, t); };
    const offs = (f) => s.pts.map((p, i) => { const a = s.pts[Math.max(0, i - 1)], b = s.pts[Math.min(n - 1, i + 1)]; const dx = b[0] - a[0], dyy = b[1] - a[1], l = Math.hypot(dx, dyy) || 1; return [p[0] + (-dyy / l) * wf(i) * f, p[1] + (dx / l) * wf(i) * f]; });
    const lineW = (i) => Math.max(1.0, 2.4 * (u / 300 + 0.4)) * Math.pow(1 - i / (n - 1), 0.6) * sstepF(0, 0.2, i / (n - 1));
    const shaded = s.L < 0.15;
    for (const f of [-0.5, 0.5]) ribbon(offs(f).slice(1), (i) => lineW(i + 1) * (f > 0 ? (shaded ? 1.5 : 1) : 0.9), MARK);
    for (const f of (shaded ? [-0.2, 0.05, 0.3] : [0.1])) ribbon(offs(f).slice(2, n - 3), (i) => lineW(i + 2) * 0.55, MARK);
  }

  // ---------------- 1. PAITA / HARTIAT ----------------
  {
    const S3 = (x, y, z) => Tb(x, y, z);
    const shirt = [[-0.42, 1.52, 0.1], [-1.15, 1.72, -0.05], [-1.62, 2.0, 0.0], [-2.0, 7, 0.0], [2.0, 7, 0.0], [1.62, 2.0, 0.0], [1.15, 1.72, -0.05], [0.42, 1.52, 0.1], [0.22, 1.7, 0.3], [0, 1.98, 0.42], [-0.22, 1.7, 0.3]].map(([x, y, z]) => S3(x, y, z));
    poly(shirt, BASE);
    ctx.save(); clipPoly(shirt);
    const shape = (x) => { const a = Math.abs(x); return a < 0.42 ? 1.52 + 0.45 * (0.42 - a) : a < 1.15 ? lerp(1.52, 1.72, (a - 0.42) / 0.73) : lerp(1.72, 2.0, clamp((a - 1.15) / 0.47, 0, 1)) + 1.5 * clamp((a - 1.62) / 0.4, 0, 1); };
    const spc = Math.max(0.075, 7 / u);
    for (let j = 1; j * spc < 2.6; j++) {
      for (const sx of [-1, 1]) {
        const dark = sx === shadowSign ? 0.72 : 0.22, pts = [];
        for (let i = 0; i <= 14; i++) { const x = sx * (0.34 + i * 0.12), y = shape(x) + j * spc * (1 + 0.15 * Math.sin(j)) + 0.03 * Math.sin(i * 0.9 + j); pts.push(S3(x, y, 0.02)); }
        const cv = darkCov(dark) * (1 - 0.35 * j * spc / 2.6);
        ribbon(pts, swell(15, spc * u * cv), MARK);
      }
    }
    ctx.restore();
    ribbon(crom([S3(-0.42, 1.52, 0.1), S3(-1.15, 1.72, -0.05), S3(-1.62, 2.0, 0)], 5), lw(0.011), MARK);
    ribbon(crom([S3(0.42, 1.52, 0.1), S3(1.15, 1.72, -0.05), S3(1.62, 2.0, 0)], 5), lw(0.011), MARK);
  }

  // ---------------- 2. HUPUN TAKAOSA ----------------
  {
    const nk = Tb(0, 1.55, -0.3), sc = lerp(0.7, 1.17, h), cen = [lerp(nk[0], headC[0], h), lerp(nk[1] + 0.05 * u, headC[1] - 0.04 * u * h, h)];
    const scaled = (f) => H.map((q) => [cen[0] + (q[0] - headC[0]) * sc * f, cen[1] + (q[1] - headC[1]) * sc * f]);
    const body = scaled(1);
    const drape = [Tb(-1.15, 1.9, -0.3), Tb(-0.85, 1.2, -0.3), Tb(-0.75, 1.1, -0.3), Tb(0.75, 1.1, -0.3), Tb(1.15, 1.9, -0.3)];
    poly(drape, BASE);
    poly(body, BASE);
    const sp2 = (q) => ((q[0] - cen[0]) * lds[0] + (q[1] - cen[1]) * lds[1]) / u;
    ctx.save(); clipPoly(body);
    const nf = Math.max(4, Math.round(8 * sc));
    for (let j = 1; j <= nf; j++) {
      const f = 1 - j / (nf + 1) * 0.85, ring = scaled(f).concat([scaled(f)[0]]);
      ribbon(ring, (i) => { const cv = darkCov(clamp(0.38 - 0.8 * sp2(ring[i]) + 0.2 * j / nf, 0, 0.95)); return cv < 0.3 ? 0 : cv * Math.max(7, 0.05 * u) * 0.8; }, MARK);
    }
    ctx.restore();
    ctx.save(); clipPoly(drape);
    for (let k = -8; k <= 8; k++) {
      const pts2 = []; for (let i = 0; i <= 10; i++) pts2.push(Tb(k * 0.14 + 0.03 * Math.sin(i * 0.8 + k), 1.1 + i * 0.09, -0.3));
      const cv = darkCov(clamp(0.45 - 0.8 * sp2(pts2[5]), 0.1, 0.95)); ribbon(pts2, swell(11, cv * Math.max(7, 0.05 * u)), MARK);
    }
    ctx.restore();
    ribbon(body.concat([body[0]]), lw(0.012), MARK);
  }

  // ---------------- 3. KAULA ----------------
  {
    const ys = []; for (let y = 0.5; y <= 1.8001; y += 0.1) ys.push(y);
    const NP = (x, y) => { const a = kaulaA(y), uu = Math.min(Math.abs(x) / a, 1); return T(x, y, KZ + 0.36 * Math.pow(Math.max(0, 1 - Math.pow(uu, 2.4)), 1 / 2.4)); };
    const nPts = []; for (const y of ys) for (let k = 0; k < 24; k++) { const a = (k / 24) * 6.2832, cc = Math.cos(a), ss = Math.sin(a); nPts.push(T(kaulaA(y) * Math.sign(cc) * Math.pow(Math.abs(cc), 0.83), y, KZ + 0.36 * Math.sign(ss) * Math.pow(Math.abs(ss), 0.83))); }
    const NH = hull(nPts);
    poly(NH, BASE);
    ctx.save(); clipPoly(NH);
    const sp = Math.max(0.06, 6.5 / u);
    for (let y = 0.55; y < 1.8; y += sp) {
      const pts = []; for (let i = 0; i <= 12; i++) pts.push(NP(-kaulaA(y) * 0.98 + (i / 12) * kaulaA(y) * 1.96, y));
      const under = 0.95 * Math.exp(-(((y - 0.7) / 0.28) ** 2));
      for (const [a, b] of [[0, 6], [5, 12]]) {
        const seg = pts.slice(a, b + 1), midx = (a + b) / 12 - 1;
        const dark = Math.max(under, (midx * shadowSign > 0 ? 0.3 + 0.5 * Math.abs(midx) : 0.0));
        ribbon(seg, swell(seg.length, darkCov(dark) * sp * u * (0.6 + 0.4 * HHf(seed, Math.round(y * 50), a))), MARK);
      }
    }
    ctx.restore();
    ribbon(NH.concat([NH[0]]), lw(0.011), MARK);
    ribbon(crom([NP(-0.09, 1.56), NP(0, 1.62), NP(0.09, 1.56)], 5), taper(0.009, 0.3), MARK);
  }

  // ---------------- 4. TAKATUKKA ----------------
  for (const s of loose) if (s.depth < -0.3) drawLoose(s);

  // ---------------- 5. PAA ----------------
  hullPath(); ctx.fillStyle = BASE; ctx.fill();
  ctx.save(); hullPath(); ctx.clip();
  if (paperMode) {
    hatchFace(faceTone, { id: 5, shear: 0.18 });
  } else {
    hatchFace((x, y) => faceTone(x, y) * 0.78, { id: 7, shear: 0.18 });
  }
  ctx.restore();
  if (paperMode) ribbon(H.concat([H[0]]), (i, nx, ny) => lw(0.0125) * wob(i) * (1 + clamp(-(nx * Hsign * lds[0] + ny * Hsign * lds[1]), 0, 1)), MARK);

  // ---------------- 6. KORVA ----------------
  const earLocal = [[0.05, 0.02], [-0.03, -0.05], [-0.14, -0.06], [-0.22, 0.0], [-0.24, 0.12], [-0.2, 0.26], [-0.12, 0.36], [-0.04, 0.37], [0.0, 0.28], [0.035, 0.15]];
  for (const sx of [-1, 1]) {
    if (vis([sx * 0.95, 0, 0.1]) <= 0.15) continue;
    const ep = crom(earLocal.map(([zz, yy]) => { const lv = lvlF(yy); return T(sx * (lv.a * 0.99 + 0.02 + 0.05 * clamp(-zz / 0.25, 0, 1)), yy, zz - 0.05); }), 4, true);
    poly(ep, BASE); ribbon(ep.concat([ep[0]]), lw(0.009), MARK);
    ribbon(crom([[-0.02, 0.05], [-0.12, 0.08], [-0.17, 0.18], [-0.1, 0.28]].map(([zz, yy]) => { const lv = lvlF(yy); return T(sx * (lv.a * 0.99 + 0.045), yy, zz - 0.05); }), 4), taper(0.007, 0.2), MARK);
  }

  // ---------------- 7. HUPUN VARJO OTSALLA ----------------
  const openY = lerp(-0.86, -0.34, h);
  const rimIn = [];
  for (let i = 0; i <= 14; i++) { const a = (-128 + 256 * i / 14) * Math.PI / 180, cyy = (openY + 0.95) / 2, ryy = (0.95 - openY) / 2; rimIn.push([0.7 * Math.sin(a), cyy - ryy * Math.cos(a)]); }
  if (h > 0.15) {
    const d = 0.14 * h, top = rimIn.filter(([x]) => Math.abs(x) < 0.6);
    const band = planeP(top.map(([x, y]) => [x, y, 0.03])).concat(planeP(top.map(([x, y]) => [x * 0.96, y + d + 0.1 * Math.cos(x * 2.4), 0.03])).reverse());
    ctx.save(); hullPath(); ctx.clip(); darkFill(band); ctx.restore();
  }

  // ---------------- 8. SILMAT ----------------
  function brow(sx) {
    if (vis([sx * 0.4, -0.2, 0.9]) < 0.04) return null;
    const dEpa = sx * e.epasymmetria * 0.7, kSi = clamp(e.kulmaSisa + dEpa, -1, 1), kUl = clamp(e.kulmaUlko + dEpa * 0.8, -1, 1);
    const asy = (v, a, b) => (v > 0 ? v * a : v * b);
    const xi = sx * (0.065 - 0.04 * kurt), xo = sx * 0.55, xp = sx * 0.33;
    const yi = -0.125 - asy(kSi, 0.22, 0.12) + 0.03 * kurt, yo = -0.15 - asy(kUl, 0.2, 0.1) - 0.02 * Math.max(0, -kSi);
    const yp = lerp(yi, yo, 0.55) - 0.045 * (1 - 0.6 * kurt) - 0.02 * Math.max(0, kUl);
    return [[xi, yi], [lerp(xi, xp, 0.5), lerp(yi, yp, 0.6)], [xp, yp], [lerp(xp, xo, 0.55), lerp(yp, yo, 0.55)], [xo, yo]];
  }
  function eye(sx) {
    if (vis([sx * 0.35, 0, 0.94]) < 0.04) return;
    const bc = brow(sx); if (!bc) return;
    const ex = sx * 0.275, ey = -0.02, ew = 0.14;
    const lum = clamp(e.luomiAukko, 0, 1), alaJ = clamp(e.alaluomiJannitys, 0, 1), sad = Math.max(0, e.kulmaSisa), ang = Math.max(0, -e.kulmaSisa);
    const hU = 0.006 + 0.085 * lum * (1 - 0.25 * pj), hL = 0.020 * (1 - 0.6 * alaJ) + 0.004;
    const f = (t) => { let v = Math.pow(Math.max(0, 1 - t * t), 0.8) * (1 - 0.1 * t); v *= 1 - 0.5 * ang * Math.max(0, (1 - t) / 2) * (0.5 + 0.5 * kurt); v *= 1 - 0.3 * sad * Math.max(0, (t + 1) / 2); return v; };
    const cy = (t) => ey - 0.014 * t + 0.008 * (1 - t) / 2;
    const up = [], lo = [];
    for (let i = 0; i <= 8; i++) { const t = -1 + i / 4; up.push([ex + sx * ew * t, cy(t) - hU * f(t), -0.03]); }
    for (let i = 1; i <= 7; i++) { const t = 1 - i / 4; lo.push([ex + sx * ew * t, cy(t) + hL * Math.pow(Math.max(0, 1 - t * t), 0.9), -0.03]); }
    // silmakuoppa + kulmakarva yhtena tummana muotona
    const kk = kS[String(sx)], deep = 0.04 + 0.05 * kk + 0.04 * h;
    const th0 = [0.085, 0.082, 0.07, 0.052, 0.02];
    const top = bc.map(([x, y], i) => [x, y - th0[i] * 0.55, 0.07]);
    const botEdge = [[bc[4][0] * 0.98, bc[4][1] + 0.02], [lerp(bc[4][0], ex, 0.5), ey + 0.015 + deep * 0.3], [ex, ey + 0.028 + deep * 0.4], [ex - sx * 0.12, ey + 0.02 + deep * 0.3], [bc[0][0], bc[0][1] + th0[0] * 0.4 + 0.02]];
    const socket = planeP(top).concat(planeP(botEdge.map(([x, y]) => [x, y, 0.0])));
    ctx.save(); hullPath(); ctx.clip(); darkFill(socket); ctx.restore();
    const upP3 = planeP(up), upP = crom(upP3, 5), loP = crom([upP3[8], ...planeP(lo), upP3[0]], 5);
    const opening = upP.concat(loP.slice(1, -1));
    if (lum >= 0.07) {
      ctx.save(); clipPoly(opening);
      ctx.fillStyle = PAPER; const bx = opening.reduce((m, q) => Math.min(m, q[0]), 1e9), by = opening.reduce((m, q) => Math.min(m, q[1]), 1e9); ctx.fillRect(bx - 4, by - 4, 300, 300);
      const zE = zfaceF(ex, ey) - 0.14, Rb = 0.15, cam = opt.katse;
      const gx = clamp(-Math.sin(th), -0.6, 0.6) * cam + e.katseX * 0.62, gy = e.katseY * 0.4;
      let g = [gx, gy, 1]; { const l = Math.hypot(g[0], g[1], g[2]); g = [g[0] / l, g[1] / l, g[2] / l]; }
      const e1 = (() => { const a = [g[2], 0, -g[0]]; const l = Math.hypot(a[0], a[2]) || 1; return [a[0] / l, 0, a[2] / l]; })();
      const e2 = [g[1] * e1[2] - g[2] * e1[1], g[2] * e1[0] - g[0] * e1[2], g[0] * e1[1] - g[1] * e1[0]];
      const ri = 0.078, ic = [ex + Rb * g[0], c.dy(ey) + Rb * g[1], zE + Rb * g[2]];
      const disc = (r) => { const a = []; for (let q = 0; q < 24; q++) { const A = (q / 24) * 6.2832; a.push(T(ic[0] + r * (Math.cos(A) * e1[0] + Math.sin(A) * e2[0]), ic[1] + r * (Math.cos(A) * e1[1] + Math.sin(A) * e2[1]), ic[2] + r * (Math.cos(A) * e1[2] + Math.sin(A) * e2[2]))); } return a; };
      poly(disc(ri), INK);
      const hp = T(ic[0] + ri * (-0.3 * e1[0] - 0.45 * e2[0]), ic[1] + ri * (-0.3 * e1[1] - 0.45 * e2[1]), ic[2] + ri * (-0.3 * e1[2] - 0.45 * e2[2]));
      const rr = Math.max(0.009 * u, 1.1); poly([[hp[0] - rr, hp[1] - rr], [hp[0] + rr, hp[1] - rr], [hp[0] + rr, hp[1] + rr], [hp[0] - rr, hp[1] + rr]], PAPER);
      ctx.restore();
    }
    const ext = planeP([[up[8][0] + sx * 0.035, up[8][1] + 0.004, -0.03]]);
    ribbon(upP.concat(ext), (i, nx, ny, n) => lw(0.017) * wob(i + 3) * (0.45 + 0.85 * Math.pow(i / (n - 1), 0.8)), INK);
  }
  for (const sx of [-1, 1]) eye(sx);
  if (kurt > 0.3) for (const sx of [-1, 1]) ribbon(crom([P(sx * 0.04, -0.3), P(sx * 0.045, -0.2), P(sx * 0.03, -0.14)], 5), taper(0.007 * kurt, 0.2), MARK);

  // ---------------- 9. NENA ----------------
  {
    const sier = clamp(e.sieraimet, 0, 1), s = shadowSign, p3 = (a) => P(a[0], a[1], a[2]);
    const bt = [s * 0.05, -0.10, 0.04], bm = [s * 0.055, 0.12, 0.10], al = [s * (0.10 + 0.03 * sier), 0.32, 0.09], bs = [s * 0.06, 0.365, 0.12];
    const side = [bt, bm, al, bs, [0, 0.35, 0.18], [0, 0.0, 0.07]].map(p3);
    {   // nenan siluetti peruspinnalla (kaantyneessa paassa nena ulottuu paan ulkorajan yli; sama kuin piirraKasvot)
      const tip = [0, 0.31, 0.225], sub = [0, 0.395, 0.08], pf2 = sstepF(0.15, 0.7, Math.abs(th)), sg = Math.sign(th) || 1;
      if (pf2 > 0.02) {
        poly(crom([[0, -0.10, 0.04], [0, 0.12, 0.10], tip, [0, 0.355, 0.15], sub].map(p3), 5).concat([[0, 0.40, -0.04], [0, 0.12, -0.04], [0, -0.10, -0.04]].map(p3)), BASE);
        poly([[0, 0.12, 0.10], [sg * 0.055 * pf2, 0.12, 0.10], [sg * (0.10 + 0.03 * sier) * pf2, 0.32, 0.09], [sg * 0.06 * pf2, 0.365, 0.12], sub].map(p3), BASE);
        if (sg !== s) ribbon(crom([[sg * 0.048, -0.1, 0.035], [sg * 0.055, 0.12, 0.10], [sg * 0.075, 0.24, 0.09], [sg * 0.10, 0.32, 0.09], [sg * 0.06, 0.365, 0.12]].map(p3), 5), lw(0.0095 * pf2), MARK);
      }
    }
    ctx.save(); clipPoly(side);
    for (let i = 0; i < 6; i++) { const f = i / 6; ribbon(crom([[s * (0.01 + 0.1 * f), 0.0 + 0.1 * f, 0.07], [s * (0.01 + 0.1 * f), 0.2, 0.1], [s * (0.01 + 0.1 * f), 0.34, 0.14]].map(p3), 4), swell(12, lw(0.007) * (0.6 + 0.8 * f)), MARK); }
    ctx.restore();
    ribbon(crom([[s * 0.048, -0.1, 0.035], bm, [s * 0.075, 0.24, 0.09], al, bs].map(p3), 5), lw(0.0095), MARK);
    ribbon(crom([[s * 0.075, 0.36, 0.11], [s * 0.03, 0.385, 0.2], [0, 0.375, 0.2]].map(p3), 4), taper(0.0085, 0.3), MARK);
    const pf = sstepF(0.5, 1.15, Math.abs(th));
    if (pf > 0.02) ribbon(crom([[0, -0.1, 0.04], [0, 0.12, 0.10], [0, 0.31, 0.225], [0, 0.355, 0.15], [0, 0.395, 0.08]].map(p3), 5), taper(0.0095 * pf + 0.0005, 0.25), MARK);
    if (sier > 0.5) poly([[s * 0.06, 0.345, 0.12], [s * (0.115 + 0.03 * sier), 0.33, 0.09], [s * 0.09, 0.375, 0.1]].map(p3), INK);
  }

  // ---------------- 10. SUU ----------------
  {
    const hu = clamp(e.huuto, 0, 1);
    const open = Math.max(clamp(e.suuAukko, 0, 1), hu), sn = clamp(e.ylahuuliNosto, 0, 1), openH = 0.14 * open + 0.03 * sn + 0.13 * hu;
    const ym = 0.64, hw = 0.20 * (1 + 0.55 * e.suuLeveys) * (1 + 0.1 * sn) * (1 - 0.22 * hu), ec = e.epasymmetria;
    const yc = (sx) => ym - 0.095 * e.suuKaari + 0.3 * openH - sx * 0.035 * ec * (e.suuKaari < 0 ? 1 : 0.4);
    const ts = []; for (let i = 0; i <= 14; i++) ts.push(-1 + i / 7);
    const expo = 1.6 + 3.4 * clamp(open * 1.5, 0, 1);
    const gR = (t) => Math.pow(Math.max(0, 1 - t * t), 0.6);
    const yU = (t) => { const a = lerp(ym - 0.025 * sn, yc(Math.sign(t) || 1), Math.pow(Math.abs(t), expo)); return hu > 0 ? lerp(a, yc(Math.sign(t) || 1) + (ym - 0.025 * sn - yc(Math.sign(t) || 1)) * gR(t), hu) : a; };
    const yL = (t) => { const a = lerp(ym + openH, yc(Math.sign(t) || 1), Math.pow(Math.abs(t), expo * 1.1)); return hu > 0 ? lerp(a, yc(Math.sign(t) || 1) + (ym + openH - yc(Math.sign(t) || 1)) * gR(t), hu) : a; };
    const off = (t) => 0.07 * Math.pow(Math.max(0, 1 - t * t), 0.5) - 0.17 * hu * t * t;
    const pU = ts.map((t) => P(t * hw, yU(t), off(t))), pL = ts.map((t) => P(t * hw, yL(t), off(t)));
    if (openH > 0.008) {
      const inner = pU.concat(pL.slice().reverse());
      poly(inner, PAPER);
      ctx.save(); clipPoly(inner);
      for (let i = 0; i < 5; i++) { const f = 0.35 + i * 0.14; ribbon(ts.map((t) => P(t * hw * 0.95, lerp(yU(t), yL(t), f), off(t))), swell(15, lw(0.012) * (0.5 + 0.2 * i)), INK); }
      ctx.restore();
      ribbon(pU, (i) => lw(0.011) * (0.5 + 0.9 * (1 - Math.abs(ts[i]))) * wob(i), INK);
      ribbon(pL, (i) => lw(0.011) * (0.5 + 0.6 * (1 - Math.abs(ts[i]))) * wob(i), INK);
    } else {
      ribbon(pU, (i) => lw(0.015) * (0.5 + 0.9 * (1 - Math.abs(ts[i]))) * wob(i), MARK);
    }
    const base = ym + openH + 0.045;
    for (let i = 0; i < 4; i++) { const yy = base + i * 0.024, wdt = (0.11 - 0.022 * i) * (1 + 0.3 * e.suuLeveys); ribbon(crom([P(-wdt, yy, 0.05), P(0, yy + 0.008, 0.06), P(wdt, yy, 0.05)], 4), swell(12, lw(0.008) * (1 - 0.18 * i)), MARK); }
    for (const sx of [-1, 1]) {
      if (vis([sx * 0.4, 0.6, 0.9]) < 0.04) continue;
      ribbon([P(sx * hw, yc(sx), off(1)), P(sx * (hw + 0.03), yc(sx) + 0.02 * Math.sign(-e.suuKaari || 1), 0)], taper(0.011, 0.5), MARK);
    }
    if (pj > 0.2 || sn > 0.3) for (const sx of [-1, 1]) {
      if (vis([sx * 0.4, 0.2, 0.9]) < 0.04) continue;
      ribbon(crom([P(sx * 0.15, 0.36), P(sx * 0.22, 0.5, 0.02), P(sx * (hw + 0.07), yc(sx) + 0.01)], 5), taper(0.006 * Math.max(pj, sn), 0.1), MARK);
    }
    if (pj > 0.3) for (const sx of [-1, 1]) { if (vis([sx * 0.6, 0.3, 0.5]) < 0.1) continue; ribbon(crom([P(sx * 0.58, 0.22), P(sx * 0.54, 0.45), P(sx * 0.4, 0.72)], 5), taper(0.007 * pj, 0.1), MARK); }
  }

  // ---------------- 11. TUKKA ----------------
  const hair = 1 - h;
  {
    const M = 44, loop = [], vv = [];
    const HL = [[0, -0.62], [0.2, -0.58], [0.33, -0.42], [0.42, -0.05], [0.5, 0.18], [0.6, 0.22], [0.75, 0.38], [0.9, 0.55], [1, 0.6]];
    const hl = (a) => { let i = 0; while (i < HL.length - 2 && a > HL[i + 1][0]) i++; const A = HL[i], B = HL[i + 1]; return lerp(A[1], B[1], clamp((a - A[0]) / (B[0] - A[0]), 0, 1)); };
    for (let i = 0; i < M; i++) {
      const phi = (i / M) * 6.2832, a = Math.abs(((phi + Math.PI) % 6.2832) - Math.PI) / Math.PI;
      const yh = hl(a) + (HHf(seed, i, 50) - 0.5) * 0.06 + (a > 0.38 && i % 2 ? 0.07 : 0);
      const lv = lvlF(yh), cc = Math.cos(phi), ss = Math.sin(phi), pw = 2 / lv.n;
      const x = 1.06 * lv.a * Math.sign(ss) * Math.pow(Math.abs(ss), pw), z = 1.06 * (cc >= 0 ? lv.zf * Math.pow(Math.abs(cc), pw) : -lv.zb * Math.pow(Math.abs(cc), pw));
      loop.push(T(x, c.dy(yh), z)); vv.push(N(x / (lv.a * lv.a), 0, z / ((z >= 0 ? lv.zf : lv.zb) ** 2))[2] > 0);
    }
    let st0 = -1; for (let i = 0; i < M; i++) if (vv[i] && !vv[(i + M - 1) % M]) { st0 = i; break; }
    if (st0 >= 0 && hair > 0.05) {
      const run = []; for (let k = 0; k < M; k++) { const i = (st0 + k) % M; if (!vv[i]) break; run.push(loop[i]); }
      const A = run[0], B = run[run.length - 1];
      const near = (p) => { let bi = 0, bd = 1e18; H.forEach((q, i) => { const d = (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2; if (d < bd) { bd = d; bi = i; } }); return bi; };
      const iA = near(A), iB = near(B), nH = H.length;
      const arc = (i0, i1) => { const r = [i0]; let i = i0; while (i !== i1) { i = (i + 1) % nH; r.push(i); } return r.map((k) => H[k]); };
      const a1 = arc(iA, iB), a2 = arc(iB, iA), miny = (a) => a.reduce((m, q) => Math.min(m, q[1]), 1e9);
      let capArc = miny(a1) < miny(a2) ? a1.slice().reverse() : a2;
      capArc = capArc.map((q, i, arr) => { const s = i / Math.max(1, arr.length - 1), f = 1 + 0.12 * Math.sin(Math.PI * s) + 0.015 * (HHf(seed, i, 60) - 0.5); return [headC[0] + (q[0] - headC[0]) * f, headC[1] + (q[1] - headC[1]) * f]; });
      const capP = crom(run.concat(capArc), 3, true);
      poly(capP, BASE);
      ctx.save(); clipPoly(capP);
      const dl = Math.hypot(Lx, Ly * 0.3) || 1, dx = -Lx / dl, dyy = -Ly * 0.3 / dl, px = -dyy, py = dx, rc = T(0, -0.6, 0);
      const spc = Math.max(0.055, 7 / u);
      for (let j = -14; j <= 14; j++) {
        const a0 = j * spc * u, pts = [];
        for (let m = 0; m <= 10; m++) { const tt = m / 10; pts.push([rc[0] + dx * (-0.10 * u + tt * 1.1 * u) + px * a0 + Math.sin(tt * 3 + j) * 0.02 * u, rc[1] + dyy * (-0.10 * u + tt * 1.1 * u) + py * a0 + tt * 0.5 * u]); }
        ribbon(pts, (i) => { const q = pts[i], sp2 = ((q[0] - headC[0]) * lds[0] + (q[1] - headC[1]) * lds[1]) / u; const cv = darkCov(clamp(0.3 - 0.9 * sp2 + 0.25 * i / 10, 0, 0.9)); return cv < 0.3 ? 0 : cv * spc * u * 0.9 * Math.sin(Math.PI * Math.min(1, (i + 0.5) / 10.5)); }, MARK);
      }
      ctx.restore();
      ribbon(crom(capArc, 3), (i, nx, ny) => lw(0.009) * wob(i) * (1 + 0.9 * clamp(-(nx * lds[0] + ny * lds[1]), 0, 1)), MARK);
      ribbon(crom(run, 3), taper(0.0075, 0.4), MARK);
    }
    for (const s of locks.slice().sort((a, b) => a.depth - b.depth)) if (s.depth >= -0.3) drawLock(s, hair - (h > 0.6 ? 1 : 0));
    for (const s of loose) if (s.depth >= -0.3) drawLoose(s);
  }

  // ---------------- 12. HUPUN ETUREUNA ----------------
  if (h > 0.3) {
    const ip = planeP(rimIn.map(([x, y]) => [x, y, 0.05]));
    const outer = ip.map((p, i) => { const dxo = p[0] - headC[0], dyo = p[1] - headC[1], l = Math.hypot(dxo, dyo) || 1, thk = (0.17 + 0.1 * Math.cos(((i / 14) * 2 - 1) * 1.4)) * u * (0.7 + 0.3 * h); return [p[0] + dxo / l * thk, p[1] + dyo / l * thk]; });
    const Sr = [Tb(1.0, 1.75, 0), Tb(1.38, 1.98, -0.05)], Sl = [Tb(-1.38, 1.98, -0.05), Tb(-1.0, 1.75, 0)];
    const rim = ip.concat(outer.slice().reverse());
    ctx.save();
    ctx.globalAlpha = sstepF(0.3, 0.7, h);
    poly(rim, BASE);
    ctx.save(); clipPoly(rim);
    for (let j = 1; j <= 9; j++) {
      const f = j / 9.5, pts = ip.map((p, i) => [lerp(p[0], outer[i][0], f), lerp(p[1], outer[i][1], f)]);
      for (const [a, b] of [[0, 7], [7, 14]]) { const seg = pts.slice(a, b + 1), dark = (a === 0) === (shadowSign < 0) ? 0.7 : 0.3; ribbon(seg, swell(seg.length, darkCov(dark) * Math.max(7, 0.05 * u)), MARK); }
    }
    ctx.restore();
    ribbon(ip, lw(0.012), MARK);
    ribbon(outer, lw(0.011), MARK);
    ctx.restore();
  }
}
