// paikat/harju.js – HARJU: sama mäntyharju, joka näkyy laiturilta oikealla. Tie kulkee harjun selkää järven yllä, laella kaksi suurta mäntyä (tunnusmerkki).
// Kohtaukset 2 (D–E), 3 (A–G) ja 6 (C–D). Kuva on sivukuva: tie on maalattu leikkaus (tieY), järvi ja vaarat syvyydessä sen takana.
// Valonlähde: matala aurinko vasemmalla takana (rusko, sama kuin laiturilla) → sininen hetki → yöllä kuu vasemmalla ylhäällä. Varjot siitä oikealle ja katsojaa kohti.
// Ankkuritaulukko:
//   nopeus A_juoksu_2 → basso_askeltaa → teema_huippu (9 m/s) → silta_patarumpu → silta_lasku → pysahdys_1: polkimet, renkaat, rungot, tukka, lumipöly, pyöränura
//   notko huippu_nousu · kädet irti ja nauru teema_huippu → huippu_laskee · kultainen raketti teema_huippu
//   lumi oksilta silta · tuuli jäällä ja katse vasemmalle silta_basso · valot kirkastuvat silta_aksentti (aksentti_A_004) · kaksi polkaisua silta_tyonto · jalka maahan pysahdys_1
//   suu orkesteri_aanekkyys (torvi yksin) · pää torvi_toisto, torvi_painuu · Otava torvi_nousu → torvi_huippu · suu kiinni torvi_haipuu
//   neljä painoa: pizz_ehdokas_005, puoliväli, fermaatti_006, pizz_ehdokas_006 · talutus vasemmalle pysahdys_2
//   6C lumi satulalle aksentti_A_023 · ketju heilahtaa aksentti_A_024
import * as I from '../ilta.js';
import { talutus, PYORA_TALUTUS } from '../teot.js';
import { kyla, VARJO } from './laituri.js';
import * as PY from './pyora.js';   // 6C: kaatumispaikan mänty (XR, kaatoMannyt), kun pyora.js vie ne
const { kuva, lin, ker, M, taivas, maaTaso, varjot, manty2, kullervo, hengitys, raketti, maailma, piste, ASENNOT, TOIMINNOT, ILMEET, sekoita, kavely, rnd, hash1,
  aika, matka, reitti, smooth, smoother, lerp, clamp, KAVELY_M, POLJIN_M } = I;
const { lg, al, sek, kaari, polku, lumipallo } = M, PI = Math.PI;
const JARVI = -9, F = 0.37, ASP = 16 / 9;
const MAA = { y0: 0, kaar: 0, kumpu: 0, zk: 0 };
const VIOL = { vari: '#4A3558', valoVari: '#C98A78', runko: '#3F2E4A', valo: { kohti: [-0.85, -0.45] }, lumi: '#FFF6F4', lumiP: 0.034, reuna: 0.02 };

// ================================================================== matka ja tien profiili (lasketaan ankkureista kerran)
let G = null;
function geo() {
  if (G) return G;
  const m = matka([[aika('A_juoksu_2'), 3.2], [aika('basso_askeltaa'), 3.4], [53, 5.0], [56, 6.6], [aika('huippu_nousu'), 6.0], [59.2, 6.2], [aika('teema_huippu'), 9], [aika('huippu_laskee'), 9], [69, 6.2],
    [aika('silta_patarumpu'), 4.0], [aika('silta'), 3.2], [aika('silta_lasku'), 2.6], [aika('silta_lasku') + 0.35, 1.9], [aika('silta_lasku') + 1.3, 1.9], [aika('silta_lasku') + 1.65, 1.3], [aika('silta_lasku') + 2.7, 1.3], [aika('silta_lasku') + 3.05, 0.85], [aika('silta_lasku') + 3.8, 0.85], [aika('silta_lasku') + 4.15, 0.55], [aika('silta_aksentti'), 0.45], [aika('silta_tyonto') - 0.35, 0.22], [aika('silta_tyonto') + 0.3, 1.0],
    [aika('silta_tyonto') + 0.75, 0.30], [aika('silta_tyonto') + 1.15, 0.85], [aika('pysahdys_1'), 0]]);
  const XM = m.x(aika('pysahdys_1')), X = (n) => m.x(aika(n));
  const P = [[-60, 0], [X('A_juoksu_2') + 3, 0.0], [X('huippu_nousu') - 17, 0.55], [X('huippu_nousu'), -0.85], [X('teema_huippu') + 1, 0.60], [X('teema_huippu') + 16, 0.15], [X('huippu_laskee') + 18, 0.85], [X('silta_patarumpu'), 0.35], [XM - 6, 0.4], [XM - 2.4, 1.1], [XM + 400, 1.1]];
  return (G = { m, XM, P });
}
export function tieY(x) {
  const { P } = geo(); let i = 0; while (i < P.length - 2 && x >= P[i + 1][0]) i++;
  const [a, u] = P[i], [b, v] = P[i + 1]; return u + (v - u) * smooth(a, b, x);
}
const tieSiloitettu = (x) => { let s = 0; for (let i = -4; i <= 4; i++) s += tieY(x + i * 2.2); return s / 9; };
/** Laen kaksi suurta mäntyä (rungon keskilinja x, syvyys z, korkeus h). Pysähdyskohta on geo().XM. */
export const MANNYT = { get vasen() { return { x: geo().XM - 2.35, z: 0.45, h: 7.6 }; }, get oikea() { return { x: geo().XM + 0.52, z: 0.32, h: 7.9 }; }, get pysahdys() { return geo().XM; } };
const runkoPuoli = (y) => 0.24 - 0.012 * y;   // ison männyn rungon puolileveys korkeudella y (m)

// ================================================================== valo: k 0 rusko (laiturin valo) … 1 sininen hetki … 2 yö
const RUSKO = { ymp: [0.60, 0.53, 0.60], yla: [0.44, 0.39, 0.40], sumuV: lin('#D9A39A'), sumu: [0.0075, 24], ala: lin('#FFD9B2'), keski: lin('#EDB49C'), tyla: lin('#9A7FAE'), tahdet: 0 };
const SININEN = { ymp: [0.27, 0.34, 0.60], yla: [0.22, 0.27, 0.46], sumuV: lin('#66709F'), sumu: [0.0085, 24], ala: lin('#B58FB2'), keski: lin('#55629E'), tyla: lin('#1F2A5E'), tahdet: 0.55 };
const YO = { ymp: [0.15, 0.22, 0.44], yla: [0.13, 0.19, 0.36], sumuV: lin('#27386A'), sumu: [0.0095, 22], ala: lin('#2F4580'), keski: lin('#172655'), tyla: lin('#070D2A'), tahdet: 1.0 };
export const iltaV = (k) => (k <= 1 ? I.sekoitaV(RUSKO, SININEN, clamp(k, 0, 1)) : I.sekoitaV(SININEN, YO, clamp(k - 1, 0, 1)));
/** Illan vaihe ajan funktiona: laiturin rusko → 1:11 puoliväli → 1:41 sininen → 3:29 yö. */
export const iltaK = (t) => reitti([[aika('A_juoksu_2'), { k: 0.08 }], [aika('huippu_laskee'), { k: 0.55 }], [aika('silta_patarumpu'), { k: 0.7 }], [aika('torvi_nousu'), { k: 1.0 }], [aika('pysahdys_2'), { k: 1.15 }], [aika('muisto_huilu'), { k: 1.85 }]], t).k;
const varjoIlta = (k) => (k < 1.5 ? { ...VARJO, k: lerp(0.44, 0.16, clamp(k, 0, 1)) } : { dx: 0.9, dz: -0.55, k: 0.34, vari: [0.02, 0.03, 0.10], peh: [0.4, 0.9, 0.10] });

// ================================================================== maalaukset
// harjutien leikkaus: 12 m pala maailman x-koordinaateissa (i*12 …); yläreuna = tien takareuna, alla etupenger ja rinne
const TW = 12, TY0 = -4.6, TY1 = 2.4;
function tiePala(i) {
  return (c, w, h) => {
    const x0 = i * TW, X = (x) => (x - x0) / TW * w, Y = (y) => (TY1 - y) / (TY1 - TY0) * h, mh = h / (TY1 - TY0), mw = w / TW;
    const taka = (x) => tieY(x) + 0.17 + 0.018 * Math.sin(x * 2.9) + 0.012 * Math.sin(x * 7.3), etu = (x) => tieY(x) - 0.50 + 0.035 * Math.sin(x * 1.7 + 2) + 0.022 * Math.sin(x * 4.9);
    const nauha = (f, ala) => { const ps = []; for (let k = 0; k <= 120; k++) { const x = x0 + TW * k / 120; ps.push([X(x), Y(f(x))]); } ps.push([w, ala], [0, ala]); polku(c, ps); };
    nauha(taka, h); c.fillStyle = '#E7D2E4'; c.fill(); c.save(); c.clip();
    for (let k = 0; k <= 120; k++) { const x = x0 + TW * k / 120, y = tieY(x); c.fillStyle = lg(c, 0, Y(y + 0.2), 0, Y(y - 0.5), [[0, '#FFF2EE'], [0.45, '#F4E2EA'], [1, '#E5CFE2']]); c.fillRect(X(x) - 1, Y(y + 0.22), TW / 120 * mw + 2, 0.72 * mh); }
    const R = rnd(100 + ((i % 997) + 997) % 997);
    for (let k = 0; k < 130; k++) { const x = x0 + 0.5 + (TW - 1) * R(), y = tieY(x) + 0.10 - 0.55 * R(); c.fillStyle = al(R() < 0.5 ? '#FFFFFF' : '#B79CC8', 0.20 + 0.2 * R()); c.beginPath(); c.ellipse(X(x), Y(y), (0.05 + 0.22 * R()) * mw, (0.006 + 0.014 * R()) * mh, 0, 0, 2 * PI); c.fill(); }
    c.restore();
    // etupenger: varjoinen rinne ja sen lumiharja
    nauha(etu, h); c.fillStyle = '#B7A0C6'; c.fill(); c.save(); c.clip();
    for (let k = 0; k <= 120; k++) { const x = x0 + TW * k / 120, y = etu(x); c.fillStyle = lg(c, 0, Y(y), 0, Y(y - 2.6), [[0, '#E3CBDD'], [0.25, '#C5ADD0'], [1, '#8D74A4']]); c.fillRect(X(x) - 1, Y(y + 0.1), TW / 120 * mw + 2, h); }
    for (let k = 0; k < 90; k++) { const x = x0 + 0.8 + (TW - 1.6) * R(), y = etu(x) - 0.25 - 2.8 * R() * R(); c.fillStyle = al(k % 2 ? '#F1DDE8' : '#77608F', 0.22); c.beginPath(); c.ellipse(X(x), Y(y), (0.12 + 0.55 * R()) * mw, (0.025 + 0.06 * R()) * mh, -0.05, 0, 2 * PI); c.fill(); }
    c.restore();
    // penkereen lumiharja: epätasaisia kinoksia, ei yhtenäistä viivaa
    for (let k = 0; k < 9; k++) { const x = x0 + 0.7 + (TW - 1.4) * R(), a = 0.25 + 0.45 * R(), y = etu(x); c.fillStyle = al('#FFF4F4', 0.75); c.beginPath(); c.ellipse(X(x), Y(y - 0.02), a * mw, (0.035 + 0.035 * R()) * mh, -Math.atan((etu(x + 0.3) - etu(x - 0.3)) / 0.6), PI, 2 * PI); c.fill(); }
    // kuivat korret ja pienet katajat penkereessä: niistä vauhti näkyy
    for (let k = 0; k < 11; k++) { const x = x0 + 0.4 + (TW - 0.8) * R(), y = etu(x) - 0.04 - 0.35 * R(), H = 0.10 + 0.20 * R(); c.strokeStyle = al('#5A3F5E', 0.8); c.lineWidth = 0.011 * mh; for (let j = 0; j < 5; j++) { c.beginPath(); c.moveTo(X(x), Y(y)); c.quadraticCurveTo(X(x + (R() - 0.5) * H * 0.4), Y(y + H * 0.7), X(x + (R() - 0.5) * H * 1.3), Y(y + H * (0.6 + 0.4 * R()))); c.stroke(); } }
    for (let k = 0; k < 3; k++) { const x = x0 + 1.2 + (TW - 2.4) * R(), y = etu(x) - 0.8 - 1.0 * R(), a = 0.5 + 0.6 * R(); c.fillStyle = al('#F3E0EA', 0.7); c.beginPath(); c.moveTo(X(x - a), Y(y)); c.bezierCurveTo(X(x - a * 0.4), Y(y + 0.26), X(x + a * 0.3), Y(y + 0.22), X(x + a), Y(y - 0.03)); c.quadraticCurveTo(X(x), Y(y + 0.05), X(x - a), Y(y)); c.fill(); }
  };
}
// iso mänty: kuva 5,6 x 8,4 m, runko keskellä, latvus painottuu puolelle q (-1 vasen, 1 oikea); matalalla oikealla puolella kuollut oksa (matala)
const MW = 5.6, MH = 8.4;
function isoManty(c, w, h, o) {
  const m = w / MW, X = (x) => w / 2 + x * m, Y = (y) => h - y * m, R = rnd(o.s), H = o.h, q = o.q;
  const runko = (y) => q * 0.16 * smooth(3.6, H, y) * Math.sin((y - 3.6) * 0.8);
  const oksa = (y0, dx, dy, lw) => { c.strokeStyle = '#4A3148'; c.lineWidth = lw * m; c.lineCap = 'round'; c.beginPath(); c.moveTo(X(runko(y0)), Y(y0)); c.quadraticCurveTo(X(runko(y0) + dx * 0.55), Y(y0 + dy * 0.2), X(runko(y0) + dx), Y(y0 + dy)); c.stroke(); };
  const pilvi = (x, y, a, b) => {
    const ps = [], n = 22; for (let i = 0; i < n; i++) { const k = 2 * PI * i / n, r = 0.82 + 0.26 * R(), s = Math.sin(k); ps.push([X(x + Math.cos(k) * a * r), Y(y + s * b * r * (s > 0 ? 1.15 : 0.55))]); }
    kaari(c, ps); c.fillStyle = lg(c, 0, Y(y + b), 0, Y(y - b * 0.6), [[0, '#6E4E72'], [1, '#3D2A50']]); c.fill();
    for (let i = 0; i < 70; i++) { const u = (R() * 2 - 1), px = x + u * a * 0.95, py = y - b * 0.45 * Math.sqrt(1 - u * u) - 0.02 * R(); c.strokeStyle = al('#3D2A50', 0.95); c.lineWidth = 0.018 * m; c.beginPath(); c.moveTo(X(px), Y(py + 0.05)); c.lineTo(X(px + u * 0.08), Y(py - 0.02 - 0.05 * R())); c.stroke(); }
    const lumi = []; for (let i = 0; i <= 14; i++) { const u = i / 14 * 2 - 1; lumi.push([X(x + u * a * 0.93), Y(y + b * (0.18 + 0.95 * Math.sqrt(Math.max(0, 1 - u * u))) + 0.03 * R())]); }
    for (let i = 14; i >= 0; i--) { const u = i / 14 * 2 - 1; lumi.push([X(x + u * a * 0.88), Y(y + b * (0.06 + 0.45 * Math.sqrt(Math.max(0, 1 - u * u))) + 0.05 * Math.sin(i * 2.1 + x * 3))]); }
    polku(c, lumi); c.fillStyle = lg(c, 0, Y(y + b * 1.2), 0, Y(y), [[0, '#FFF6F4'], [1, '#DCC4DC']]); c.fill();
  };
  const lat = [[q * 1.40, 0.69, 0.90, 0.27], [-q * 0.20, 0.755, 0.45, 0.20], [q * 1.55, 0.805, 0.78, 0.26], [q * 0.45, 0.855, 0.95, 0.30], [-q * 0.15, 0.91, 0.55, 0.22], [q * 1.15, 0.915, 0.78, 0.26], [q * 0.45, 0.965, 0.85, 0.28]];
  for (const [x, y, a] of lat) oksa(y * H - 0.55, x, 0.50, 0.055 + 0.02 * a);
  // runko
  const va = [], oi = []; for (let i = 0; i <= 60; i++) { const y = H * 0.93 * i / 60, b = runkoPuoli(y) * (y > H * 0.7 ? lerp(1, 0.45, (y - H * 0.7) / (H * 0.23)) : 1) + 0.10 * Math.exp(-y / 0.16); va.push([X(runko(y) - b), Y(y)]); oi.unshift([X(runko(y) + b), Y(y)]); }
  polku(c, [...va, ...oi]); c.fillStyle = lg(c, 0, h, 0, Y(H), [[0, '#5A3E54'], [0.45, '#66414F'], [0.75, '#9A5A55'], [1, '#B06E5A']]); c.fill(); c.save(); c.clip();
  c.fillStyle = lg(c, X(-0.24), 0, X(0.24), 0, [[0, 'rgba(230,160,130,0.55)'], [0.28, 'rgba(200,130,120,0.12)'], [0.6, 'rgba(30,14,44,0.12)'], [1, 'rgba(30,14,44,0.55)']]); c.fillRect(0, 0, w, h);
  for (let i = 0; i < 260; i++) { const y = H * 0.65 * R(), x = runko(y) + (R() - 0.5) * 0.46; c.strokeStyle = al(R() < 0.7 ? '#2C1B36' : '#B98276', 0.55); c.lineWidth = (0.010 + 0.022 * R()) * m; c.beginPath(); c.moveTo(X(x), Y(y)); c.lineTo(X(x + (R() - 0.5) * 0.03), Y(y + 0.08 + 0.20 * R())); c.stroke(); }
  c.restore();
  for (const [x, y, a, b] of lat) pilvi(runko(y * H) + x, y * H, a, b);
  // kuivat tyngät
  oksa(3.6, -q * 0.55, 0.14, 0.05); oksa(2.9, q * 0.42, 0.08, 0.04);
  if (o.matala) { oksa(2.55, -0.72, -0.10, 0.075); oksa(2.50, -0.46, 0.22, 0.03); c.fillStyle = '#F6EEF6'; c.beginPath(); c.moveTo(X(-0.74), Y(2.47)); c.bezierCurveTo(X(-0.66), Y(2.56), X(-0.50), Y(2.55), X(-0.40), Y(2.57)); c.bezierCurveTo(X(-0.30), Y(2.62), X(-0.20), Y(2.60), X(-0.12), Y(2.57)); c.quadraticCurveTo(X(-0.45), Y(2.53), X(-0.74), Y(2.47)); c.fill(); }
  c.fillStyle = '#E4D6EC'; c.beginPath(); c.moveTo(X(-0.80), Y(0)); c.bezierCurveTo(X(-0.45), Y(0.02), X(-0.30), Y(0.13), X(0), Y(0.11)); c.bezierCurveTo(X(0.30), Y(0.13), X(0.48), Y(0.02), X(0.80), Y(0)); c.closePath(); c.fill();
}
const mantyKuva = (puoli) => kuva('isomanty' + puoli, 1120, 1680, (c, w, h) => isoManty(c, w, h, puoli === 'v' ? { s: 41, h: 7.6, q: -1 } : { s: 57, h: 7.9, q: 1, matala: true }));
const mantyTasot = (taipuma = 0) => [['v', MANNYT.vasen], ['o', MANNYT.oikea]].map(([p, q], i) => ({ l: 'kuva', kuva: mantyKuva(p), x: q.x, y: tieY(q.x) - 0.03, z: q.z, w: MW, h: MH, til: 0.2, jaa: true, sumuK: 0, kier: taipuma * (i ? 0.85 : 1), kesk: [q.x, tieY(q.x) - 0.03] }));
// 6D: tuuli taivuttaa latvoja kaksi kertaa (muisto_oboe ja noin 2 s myöhemmin)
const taipuma = (t) => [0, 2].reduce((s, dt) => { const d = t - aika('muisto_oboe') - dt; return s + (d > 0 && d < 1.8 ? 0.055 * Math.sin(PI * (d / 1.8) ** 0.7) ** 2 : 0); }, 0);

// rinne tien ja järven välissä: 40 m pala; harja seuraa tietä (syv = paljonko alempana)
const RW = 40, RY0 = -9.4, RY1 = 1.0;
const harja = (x, syv) => tieSiloitettu(x) - syv + 0.45 * Math.sin(x * 0.19 + syv) + 0.22 * Math.sin(x * 0.53 + 2 * syv);
function rinne(i, syv) {
  return (c, w, h) => {
    const x0 = i * RW, X = (x) => (x - x0) / RW * w, Y = (y) => (RY1 - y) / (RY1 - RY0) * h, ps = [[0, h]], R = rnd(300 + (((i + Math.round(syv * 31)) % 997) + 997) % 997);
    for (let k = 0; k <= 200; k++) { const x = x0 + RW * k / 200; ps.push([X(x), Y(harja(x, syv))]); } ps.push([w, h]);
    for (let k = 0; k < 46; k++) { const x = x0 + 0.5 + (RW - 1) * R(), y = harja(x, syv) - 0.12, H = 0.35 + 0.75 * R() * R(); c.fillStyle = sek('#5A4470', '#80638E', R()); c.beginPath(); c.moveTo(X(x), Y(y + H)); c.lineTo(X(x + H * 0.22), Y(y)); c.lineTo(X(x - H * 0.22), Y(y)); c.fill(); }
    polku(c, ps); c.fillStyle = syv < 3 ? '#C2A9CA' : '#AE94BC'; c.fill(); c.save(); c.clip();
    for (let k = 0; k <= 200; k++) { const x = x0 + RW * k / 200, y = harja(x, syv); c.fillStyle = lg(c, 0, Y(y), 0, Y(y - 2.2), syv < 3 ? [[0, '#EFD9E6'], [1, '#A68CB6']] : [[0, '#D8BED6'], [1, '#937AA8']]); c.fillRect(X(x) - 1, Y(y + 0.2), w / 200 + 2, h); }
    for (let k = 0; k < 120; k++) { const x = x0 + 1.5 + (RW - 3) * R(), y = harja(x, syv) - 0.2 - 2.6 * R(); c.fillStyle = al(k % 2 ? '#F6E2EA' : '#6F5A8C', 0.18); c.beginPath(); c.ellipse(X(x), Y(y), (0.2 + 1.1 * R()) / RW * w, (0.05 + 0.10 * R()) / (RY1 - RY0) * h, -0.05, 0, 2 * PI); c.fill(); }
    c.restore(); c.strokeStyle = '#FFE3D2'; c.lineWidth = 0.05 / (RY1 - RY0) * h; c.beginPath(); ps.slice(1, -1).forEach(([x, y], k) => (k ? c.lineTo(x, y) : c.moveTo(x, y))); c.stroke();
  };
}
// rinteen metsä: ryhmiä ja aukkoja, ei tasaväliä; juuret harjan takana (puu on rinteen takarinteessä)
function metsa(cx, z, syv, vali, h0, puoli, harvenna) {
  const out = [], i0 = Math.floor((cx - puoli) / vali), i1 = Math.ceil((cx + puoli) / vali);
  for (let i = i0; i <= i1; i++) {
    const a = hash1(i * 13 + syv * 7 + 3); if (a < 0.34) continue; const gx = i * vali + (hash1(i * 17 + syv * 5) - 0.5) * vali * 0.8; if (harvenna && harvenna(gx)) continue;
    const n = 1 + Math.floor(hash1(i * 29 + syv) * 4);
    for (let j = 0; j < n; j++) { const x = gx + (j - n / 2) * (0.7 + 1.1 * hash1(i * 31 + j)) + 0.4 * hash1(j * 7 + i), h = h0 * (0.6 + 0.65 * hash1(i * 41 + j * 3)); out.push(manty2([3, 4, 5, 8, 9, 11, 12, 14][Math.floor(hash1(i * 5 + j * 11) * 8)], x, harja(x, syv) - 0.55, z + 0.02 * j + 0.03, h, VIOL, { sumuK: 0.8, pieni: h < 4.5 })); }
  }
  return out;
}
const palat = (cx, puoli, leveys, f) => { const out = []; for (let i = Math.floor((cx - puoli) / leveys); i <= Math.floor((cx + puoli) / leveys); i++) out.push(f(i)); return out; };
// kaukaisuus (sama muoto ja sävy kuin laiturilla)
function selanne(siemen, a, b, vari, puut) { return (c, w, h) => { const R = rnd(siemen), n = 260, ps = [[0, h]]; for (let i = 0; i <= n; i++) { const u = i / n; ps.push([u * w, h * (0.96 - a * Math.sin(PI * u) ** 0.5 * (0.45 + 0.30 * Math.sin(u * 4.1 + siemen) + 0.17 * Math.sin(u * 9.7 + siemen * 2) + 0.08 * Math.sin(u * 21)))]); } ps.push([w, h]); polku(c, ps); c.fillStyle = lg(c, 0, h * (1 - a), 0, h, [[0, vari], [1, b]]); c.fill(); if (puut) { c.fillStyle = vari; for (let i = 0; i < w / (h * puut * 0.55); i++) { const x = R() * w, j = Math.floor(x / w * n), y = ps[j + 1][1] + h * 0.02, H = h * puut * (0.5 + 0.7 * R()); c.beginPath(); c.moveTo(x, y - H); c.lineTo(x + H * 0.2, y); c.lineTo(x - H * 0.2, y); c.fill(); } } }; }
function jaaKuva(c, w, h) {
  c.fillStyle = lg(c, 0, 0, 0, h, [[0, '#F7D3A0'], [0.06, '#EDB9A2'], [0.25, '#D29CA6'], [0.6, '#A982A6'], [1, '#86709F']]); c.fillRect(0, 0, w, h); const R = rnd(17);
  const laikku = (x, y, a, b, v, o) => { const n = 14, ps = []; for (let i = 0; i < n; i++) { const k = 2 * PI * i / n, r = 0.72 + 0.38 * R(); ps.push([x + Math.cos(k) * a * r, y + Math.sin(k) * b * r * (Math.sin(k) > 0 ? 0.8 : 1)]); } c.fillStyle = al(v, o); kaari(c, ps); c.fill(); };
  for (let i = 0; i < 620; i++) { const u = Math.pow(R(), 0.72), y = h * u, x = R() * w, a = w * (0.010 + 0.040 * R()), b = h * (0.005 + 0.018 * R()); laikku(x + a * 0.05, y + b * 0.30, a, b, '#9C82B0', 0.30); laikku(x, y, a, b, sek('#FFF0E6', '#F1E6F5', u), 0.97); }
}
function saari(c, w, h) { c.fillStyle = lg(c, 0, 0, 0, h, [[0, '#FFF2EE'], [0.45, '#D9BCD4'], [0.75, '#7E5C84'], [1, '#5E4470']]); c.beginPath(); c.moveTo(0, h); c.bezierCurveTo(w * 0.2, h * 0.1, w * 0.7, -h * 0.05, w, h); c.fill(); }
// koko hänen tähänastinen matkansa: laituri ja sen nokka pienenä kaukana
function kaukoLaituri(c, w, h) {
  const m = w / 16, Y = (y) => h - y * m;
  c.fillStyle = '#FFF2EE'; c.beginPath(); c.moveTo(0, h); c.lineTo(0, Y(1.25)); c.bezierCurveTo(m * 0.9, Y(1.7), m * 2.2, Y(1.1), m * 3.6, Y(0.15)); c.lineTo(m * 3.6, h); c.fill();   // rantakinos: laituri lähtee maalta
  c.fillStyle = '#3D2A50'; for (const [x, H] of [[0.35, 1.25], [0.9, 1.7], [1.5, 1.0]]) { c.beginPath(); c.moveTo(m * x, Y(1.0 + H)); c.lineTo(m * (x + 0.32), Y(1.0)); c.lineTo(m * (x - 0.32), Y(1.0)); c.fill(); }
  c.fillStyle = '#3A2440'; c.fillRect(m * 0.5, Y(0.75), m * 14.2, 0.30 * m); c.fillRect(m * 0.5, Y(0.95), m * 2.6, 0.42 * m); for (let x = 0.8; x < 14.8; x += 1.75) c.fillRect(m * x, Y(0.6), 0.20 * m, 0.6 * m); c.fillStyle = '#FFF2EE'; c.fillRect(m * 0.5, Y(0.88), m * 14.2, 0.15 * m); c.fillRect(m * 2.4, Y(1.06), m * 0.7, 0.13 * m);
}
// kaatunut kelorunko istuimeksi: pää oikealla (sahattu, vuosirenkaat), lumi vasemmalla, istumakohta pyyhitty puhtaaksi
function kelo(c, w, h) {
  const R = rnd(5), y0 = h * 0.14, y1 = h * 0.97, pr = w * 0.055, ex = w * 0.93;
  c.fillStyle = lg(c, 0, y0, 0, y1, [[0, '#B5806E'], [0.3, '#80535A'], [1, '#3A2840']]); c.beginPath(); c.moveTo(w * 0.03, y0 + h * 0.10); c.quadraticCurveTo(w * 0.5, y0 - h * 0.02, ex, y0); c.lineTo(ex, y1); c.quadraticCurveTo(w * 0.5, y1 + h * 0.03, w * 0.04, y1 - h * 0.05); c.quadraticCurveTo(0, h * 0.55, w * 0.03, y0 + h * 0.10); c.fill();
  for (let i = 0; i < 46; i++) { const x = w * (0.05 + 0.8 * R()), y = y0 + (y1 - y0) * (0.12 + 0.8 * R()); c.strokeStyle = al(R() < 0.6 ? '#2E1C34' : '#D9A48C', 0.6); c.lineWidth = h * 0.018; c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + w * 0.04, y + h * 0.02, x + w * (0.05 + 0.08 * R()), y - h * 0.01); c.stroke(); }
  c.fillStyle = '#D9A98C'; c.beginPath(); c.ellipse(ex, (y0 + y1) / 2, pr, (y1 - y0) / 2, 0, 0, 2 * PI); c.fill(); c.strokeStyle = '#8E5E58'; c.lineWidth = h * 0.02; for (const k of [0.72, 0.44, 0.18]) { c.beginPath(); c.ellipse(ex, (y0 + y1) / 2, pr * k, (y1 - y0) / 2 * k, 0, 0, 2 * PI); c.stroke(); }
  c.fillStyle = lg(c, 0, 0, 0, y0 + h * 0.16, [[0, '#FFF6F4'], [1, '#DCC4DC']]); c.beginPath(); c.moveTo(w * 0.025, y0 + h * 0.16); c.bezierCurveTo(w * 0.03, y0 - h * 0.08, w * 0.14, y0 - h * 0.10, w * 0.22, y0 - h * 0.05); c.bezierCurveTo(w * 0.30, y0 - h * 0.11, w * 0.38, y0 - h * 0.01, w * 0.47, y0 + h * 0.035); c.quadraticCurveTo(w * 0.34, y0 + h * 0.12, w * 0.24, y0 + h * 0.10); c.quadraticCurveTo(w * 0.14, y0 + h * 0.20, w * 0.025, y0 + h * 0.16); c.fill();
  c.fillStyle = '#E4D6EC'; c.beginPath(); c.moveTo(0, h); c.bezierCurveTo(w * 0.10, h * 0.86, w * 0.30, h * 0.93, w * 0.48, h * 0.95); c.bezierCurveTo(w * 0.66, h * 0.90, w * 0.85, h * 0.95, w * 0.99, h); c.closePath(); c.fill();
}

// ------------------------------------------------------------------ pyörä ilman ajajaa: sama mittakaava kuin Kullervon kuvassa (1,8 m = 1120 px); origo (keskiö maassa) kohdassa (600, 860)
const PK = { w: 1400, h: 900, ox: 600, oy: 860, u: 1120 / 7.5, pm: 1.8 / 1120 };
const pyoraEhja = (c) => I.piirraPyora(c, { x: PK.ox, y: PK.oy, korkeus: 1120, suunta: 1, vaihe: 0.2 });
function ketjuViiva(c, ps) { const u = PK.u, P = (x, y) => [PK.ox + x * u, PK.oy - y * u]; for (let i = 0; i + 1 < ps.length; i++) { const [a, b] = [ps[i], ps[i + 1]], L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.round(L / 0.085)); for (let j = 0; j < n; j++) { const x = a[0] + (b[0] - a[0]) * (j + 0.5) / n, y = a[1] + (b[1] - a[1]) * (j + 0.5) / n; c.save(); c.translate(...P(x, y)); c.rotate(-Math.atan2(b[1] - a[1], b[0] - a[0])); c.strokeStyle = '#1B1D29'; c.lineWidth = 0.04 * u; c.beginPath(); c.ellipse(0, 0, 0.058 * u, 0.036 * u, 0, 0, 2 * PI); c.stroke(); c.restore(); } } }
function pyoraRikki(c) {   // runko: etupyörä pois, ketju poikki (etupyörä ja roikkuva ketju ovat omia tasojaan, jotta ne voivat heilua)
  const u = PK.u, P = (x, y) => [PK.ox + x * u, PK.oy - y * u];
  pyoraEhja(c);
  c.save(); c.globalCompositeOperation = 'destination-out'; c.beginPath(); c.arc(...P(2.64, 1.42), 1.56 * u, 0, 2 * PI); c.fill(); c.restore();
  ketjuViiva(c, [[0.1, 0.62], [0.5, 0.12], [1.0, 0.05], [1.35, 0.10]]);   // irronnut pätkä lumessa
}
function pyoraEtu(c) {   // taittunut etuvanne haarukoineen
  const u = PK.u, P = (x, y) => [PK.ox + x * u, PK.oy - y * u];
  const viiva = (ps, lw, v) => { c.strokeStyle = v; c.lineWidth = lw * u; c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath(); ps.forEach((p, i) => (i ? c.lineTo(...P(...p)) : c.moveTo(...P(...p)))); c.stroke(); };
  const napa = [2.64, 1.42], keha = [[270, 1.38], [305, 1.20], [342, 1.10], [8, 0.34], [34, 1.18], [75, 1.40], [120, 1.42], [160, 1.22], [200, 1.36], [235, 1.30]].map(([k, r]) => [napa[0] + r * Math.cos(k * PI / 180), napa[1] + r * Math.sin(k * PI / 180)]);
  const n = keha.length, mid = (i) => P((keha[i][0] + keha[(i + 1) % n][0]) / 2, (keha[i][1] + keha[(i + 1) % n][1]) / 2);
  const rengas = (lw, v) => { c.strokeStyle = v; c.lineWidth = lw * u; c.lineJoin = 'round'; c.beginPath(); c.moveTo(...mid(n - 1)); for (let i = 0; i < n; i++) c.quadraticCurveTo(...P(...keha[i]), ...mid(i)); c.closePath(); c.stroke(); };
  keha.forEach((p, i) => { if (i !== 3) viiva([napa, p], 0.022, '#9AA3BC'); });
  viiva([napa, [3.05, 1.75], [3.0, 2.0]], 0.022, '#9AA3BC');   // katkennut pinna
  rengas(0.24, '#14151F'); rengas(0.075, '#B9C2D8');
  viiva([[2.18, 3.35], [2.42, 2.50], napa], 0.15, '#344A41'); viiva([[2.18, 3.35], [2.42, 2.50], napa], 0.07, '#4D6B5E');
  c.fillStyle = '#C9D0E2'; c.beginPath(); c.arc(...P(...napa), 0.13 * u, 0, 2 * PI); c.fill();
}
/** Pyörä nojaamassa (mäntyyn): x = keskiön kohta, z = syvyys, rikki = etuvanne taittunut ja ketju poikki. o.heilahdus rad (roikkuva ketju), o.y maan korkeus. Palauttaa tasot. */
export function pyoraNojaa(x, z = 0.12, rikki = false, o = {}) {
  const y = o.y ?? tieY(x) - 0.02, u = PK.u * PK.pm;
  const runko = { l: 'kuva', kuva: kuva(rikki ? 'harju_pyora_rikki' : 'harju_pyora', PK.w, PK.h, rikki ? pyoraRikki : pyoraEhja), x: x + (PK.w / 2 - PK.ox) * PK.pm, y: y - (PK.h - PK.oy) * PK.pm, z, w: PK.w * PK.pm, h: PK.h * PK.pm, til: 0.35, jaa: true, omavalo: o.omavalo ?? 0.14 };
  if (!rikki) return [runko];
  const px = x + 0.30 * u, py = y + 1.55 * u, w = 0.20, h = 0.34;   // kiinnityskohta eturattaan yläreunassa
  const ketju = { l: 'kuva', kuva: kuva('harju_ketju', 200, 340, (c, cw, ch) => { const s = cw / w; c.save(); c.scale(s / PK.u * PK.pm, s / PK.u * PK.pm); c.translate(cw / 2 / (s / PK.u * PK.pm) - PK.ox, 8 - PK.oy); ketjuViiva(c, [[0, 0], [0.10, -0.55], [0.03, -0.95], [0.12, -1.28]]); c.restore(); }), x: px, y: py - h, z: z - 0.004, w, h, kier: o.heilahdus ?? 0.05, kesk: [px, py], omavalo: o.omavalo ?? 0.14, jaa: false };
  const kp = [x + 2.18 * u, y + 3.35 * u];   // etuhaarukan kääntökohta
  const etu = { ...runko, kuva: kuva('harju_pyora_etu', PK.w, PK.h, pyoraEtu), z: z - 0.002, kier: o.etukier ?? 0, kesk: kp };
  return [runko, etu, ketju];
}

// ================================================================== MAAILMA
/** T: { k (illan vaihe), kam, kull, lisat, pisteet, edessa (etualan rungot), tuuliJaa (m siirtymä vasemmalle), valot (kirkkaus), otava: {n:[0..1 ×7], x, y, w} ruudun koordinaateissa, kuu: [x, y], ura (tulouran loppu x) } */
export function harjuMaailma(T, t) {
  const g = geo(), V = iltaV(T.k ?? 0), kam = T.kam, cx = kam.x, k = T.k ?? 0, XM = g.XM, puoli = 0.37 * ASP * (-kam.z) + 3;
  const ruutuun = (nx, ny, z) => [cx + nx * ASP * F * (z - kam.z), kam.y + (ny - kam.sy) * F * (z - kam.z)];
  const par = (p) => cx + (XM - cx) * p;
  const tausta = [taivas(V, 140, JARVI, 92, { x: cx, kajo: { x: cx - 46, y: JARVI + 9, r: 34, k: 0.85 * (1 - clamp(k, 0, 1) * 0.75) * (k > 1.5 ? 0 : 1), v: ker(lin('#FFD59A'), 0.55) } })];
  if (T.otava) { const { n, x, y, w } = T.otava, O = [[0.02, 0.36], [0.19, 0.30], [0.33, 0.42], [0.50, 0.50], [0.56, 0.76], [0.86, 0.74], [0.90, 0.40]], W = w * ASP * F * (139 - kam.z), [X0, Y0] = ruutuun(x, y, 139);
    O.forEach(([a, b], i) => { const q = n[i]; if (q > 0.01) tausta.push({ l: 'kehra', x: X0 + (a - 0.5) * W, y: Y0 - (b - 0.5) * W * 0.66, z: 139, r: W * 0.075, v: [0.75 * q, 0.88 * q, 1.15 * q, q], pot: 3.0 }, { l: 'kehra', x: X0 + (a - 0.5) * W, y: Y0 - (b - 0.5) * W * 0.66, z: 138.9, r: W * 0.026, v: [2.0 * q, 2.1 * q, 2.2 * q, q], pot: 0.8 }); }); }
  if (T.kuu) { const [mx, my] = ruutuun(T.kuu[0], T.kuu[1], 138); tausta.push(I.kuuTaso(mx, my, 138, 2.8, 1)); }
  // aurinko: kohtauksessa 2 puolikas kiekko kaukorannan selänteen takana, painunut näkymättömiin ennen 1:06; sen jälkeen vain kajo
  const a0 = aika('A_juoksu_2'), a1 = aika('huippu_laskee');
  if (t < a1) {
    const sx = cx - 46, u = (sx - (cx + (XM - cx) * 0.02 - 10) + 125) / 250, harjanne = JARVI - 0.2 + 9 * (0.04 + 0.80 * Math.sin(PI * clamp(u, 0, 1)) ** 0.5 * (0.45 + 0.30 * Math.sin(u * 4.1 + 3) + 0.17 * Math.sin(u * 9.7 + 6) + 0.08 * Math.sin(u * 21)));
    const ay = kam.y + (harjanne - kam.y) * (129.5 - kam.z) / (121 - kam.z) - 4.9 * clamp((t - a0) / (a1 - 0.4 - a0), 0, 1) ** 1.6, av = 1 - smooth(a1 - 1.2, a1 - 0.2, t);
    if (av > 0.01) tausta.push({ l: 'kehra', x: sx, y: ay, z: 129.6, r: 14, v: [0.30 * av, 0.21 * av, 0.10 * av, 0.42 * av], pot: 1.6 }, { l: 'kuva', kuva: kuva('aurinko', 512, 512, (c, w) => { c.fillStyle = '#FFF6DE'; c.beginPath(); c.arc(w / 2, w / 2, w * 0.49, 0, 2 * PI); c.fill(); }), x: sx, y: ay - 4.6, z: 129.5, w: 9.2, h: 9.2, omavalo: 1, savy: [1.25, 1.2, 1.1], sumuK: 0, alfa: 1 });
  }
  tausta.push(
    { l: 'kuva', kuva: kuva('selA', 4096, 300, selanne(3, 0.80, '#D9AFA6', '#C79AA4', 0)), x: par(0.02) - 10, y: JARVI - 0.2, z: 121, w: 250, h: 9.0, sumuK: 0 },
    { l: 'kuva', kuva: kuva('selB', 4096, 260, selanne(8, 0.80, '#B98A9C', '#94708F', 0.10)), x: par(0.05) + 30, y: JARVI - 0.2, z: 114, w: 190, h: 6.2, sumuK: 0 },
    { l: 'kuva', kuva: kuva('selC', 4096, 200, selanne(12, 0.66, '#C39AA0', '#9A7794', 0.20)), x: par(0.08) - 42, y: JARVI - 0.15, z: 106, w: 130, h: 4.4, sumuK: 0 },
    kyla(cx + (T.kylaX ?? 31), JARVI + 3.1, 105, T.valot ?? 1.15, 1.6),
    // oikealla vaara vaaran takana ennen valoja
    [['#A8849E', 104.4, 3.1, 36], ['#8A6890', 99, 2.3, 41], ['#6C5080', 93, 1.55, 32]].map(([v, z, H, dx], i) => ({ l: 'kuva', kuva: kuva('harju_vaara' + i, 2048, 96, selanne(31 + 7 * i, 0.80, v, v, 0.22)), x: cx + dx, y: JARVI - 0.05, z, w: 46 - 4 * i, h: H, sumuK: 0.15 })),
    { ...maaTaso('harju_jarvi', [-190, 10, 190, 104], 103.5, { px: 3600, piirto: jaaKuva, verkko: [8, 40], sumuK: 0.35 }), mk: [JARVI, 0, 0, 0], rect: [par(0.12) - 190, 10, par(0.12) + 190, 104] });
  const saaret = [[-20, 80, 11, 1.1, 14], [6, 92, 7, 0.7, 9]].map(([x, z, w, h, s]) => [{ l: 'kuva', kuva: kuva('saari' + s, 900, 120, saari), x: par(0.14) + x, y: JARVI - 0.08, z, w, h, sumuK: 0.4 }, [-0.26, -0.08, 0.10, 0.27].map((d, j) => manty2(s + j, par(0.14) + x + d * w, JARVI + h * 0.45, z - 0.05 - j * 0.01, [3.4, 4.4, 3.8, 2.8][j], VIOL, { sumuK: 0.5, pieni: 1 }))]);
  const laituri = { l: 'kuva', kuva: kuva('harju_kaukolaituri', 800, 150, kaukoLaituri), x: cx - 24 + (XM - cx) * 0.03, y: JARVI, z: 66, w: 18, h: 3.4, sumuK: 0.25 };
  const aukea = (gx) => gx > g.m.x(aika('teema_huippu')) - 6 && gx < g.m.x(aika('huippu_laskee')) + 4 || gx > XM - 13 && gx < XM + 14;
  const rinteet = [
    palat(cx, 22, RW, (i) => ({ l: 'kuva', kuva: kuva('harju_rinne_b' + i, 2048, 533, rinne(i, 4.4)), x: i * RW + RW / 2, y: RY0, z: 21, w: RW * 1.004, h: RY1 - RY0, jaa: false })),
    metsa(cx, 21, 4.4, 9, 4.2, 26, (gx) => gx > XM - 8 && gx < XM + 6),
    palat(cx, 16, RW, (i) => ({ l: 'kuva', kuva: kuva('harju_rinne_a' + i, 2048, 533, rinne(i, 2.0)), x: i * RW + RW / 2, y: RY0, z: 8.5, w: RW * 1.004, h: RY1 - RY0, jaa: false })),
    metsa(cx, 8.5, 2.0, 12, 4.6, 19, aukea),
  ];
  const tie = palat(cx, puoli + 1, TW, (i) => ({ l: 'kuva', kuva: kuva('harju_tie' + i, 2040, 1190, tiePala(i)), x: i * TW + TW / 2, y: TY0, z: 0.8, w: TW * 1.003, h: TY1 - TY0, jaa: true, sumuK: 0 }));
  const kuri = tieY(cx), m = mantyTasot(T.taipuma ?? 0), lahella = Math.abs(cx - XM) < 18;
  const mantyV = lahella ? [varjot([m[0]], { ...varjoIlta(k), dz: -0.10, k: varjoIlta(k).k * 0.5, maa: tieY(MANNYT.vasen.x) - 0.03, z: 0.75 })] : [];
  // tulouran jälki takarenkaasta: renkaiden syvyydessä ja kosketuskorkeudella (muuten parallaksi nostaa sen renkaiden yläpuolelle)
  const uraan = T.ura === undefined ? null : ura(cx - puoli, Math.min(T.ura, cx + puoli), T.uraDy ?? -0.012, { z: T.uraZ ?? 0.01 });
  const oma = [T.kull].flat(9).filter((q) => q && q.l === 'kuva' && !q.eiVarjoa);
  const kv = oma.length ? varjot(oma.map((q) => ({ ...q, kier: 0 })), { ...varjoIlta(k), maa: T.varjoMaa ?? kuri, z: 0.7 }) : [];
  const edessa = [];
  if (T.edessa) { const xb = g.m.x(aika('basso_askeltaa')), a0 = g.m.x(aika('huippu_nousu')) - 7, a1 = g.m.x(aika('huippu_laskee') + 1) + 6;
    for (let i = 0, x = g.m.x(aika('A_juoksu_2')) - 3; x < XM - 17; i++, x += lerp(10.5, 6.5, smooth(xb - 4, xb + 16, x)) * (0.6 + 0.8 * hash1(i * 7 + 2))) { if (Math.abs(x - cx) > 11 || (x > a0 && x < a1)) continue; const n = 2 + (i % 3), lev = 0.24 + 0.20 * hash1(i * 11);
      edessa.push({ l: 'kuva', kuva: kuva('harju_runko' + n, 340, 2400, (c, w, h) => runko(c, w, h, n)), x, y: -5, z: -3.4 - 0.5 * hash1(i * 3), w: lev * 2.6, h: 17, til: 0.4, jaa: true, sumuK: 0, savy: [0.62, 0.55, 0.72] }); } }
  return maailma(V, MAA, [tausta, saaret, laituri, rinteet, tie, T.tuuliJaa !== undefined ? I.ajolumi(cx, 16, 42, -T.tuuliJaa, T.tuuliK ?? 1, { z: 87, L: 34, mk: [JARVI + 0.03, 0, 0, 0] }) : [],
    uraan, mantyV, kv, lahella ? m : [], T.kull, T.lisat, edessa], T.pisteet || []);
}
function runko(c, w, h, s) {   // etualan männynrunko: kilpikaarna kahdessa sävyssä, lumi tuulen puolella
  const R = rnd(s), X = (v) => w * (0.5 + 0.04 * Math.sin(v * 5 + s)), L = (v) => w * (0.23 + 0.08 * v);
  const va = [], oi = []; for (let i = 0; i <= 40; i++) { const v = i / 40; va.push([X(v) - L(v), h * v]); oi.unshift([X(v) + L(v), h * v]); }
  polku(c, [...va, ...oi]); c.fillStyle = lg(c, w * 0.18, 0, w * 0.82, 0, [[0, '#B9808A'], [0.25, '#6E4660'], [1, '#2C1D3C']]); c.fill(); c.save(); c.clip();
  for (let i = 0; i < 520; i++) { const v = R(), x = X(v) + (R() - 0.5) * 2 * L(v), y = h * v; c.strokeStyle = al(R() < 0.65 ? '#1C1028' : '#C99098', 0.5); c.lineWidth = w * (0.012 + 0.03 * R()); c.beginPath(); c.moveTo(x, y); c.lineTo(x + (R() - 0.5) * w * 0.05, y + h * (0.012 + 0.028 * R())); c.stroke(); }
  for (let i = 0; i < 90; i++) { const v = R(); c.fillStyle = al('#FFF2F2', 0.9); c.beginPath(); c.ellipse(X(v) - L(v) + w * 0.03 * R(), h * v, w * (0.03 + 0.07 * R()), h * (0.004 + 0.010 * R()), 0, 0, 2 * PI); c.fill(); }
  c.restore();
  // kuolleet oksantyngät lumineen: kohdat näkyvällä korkeudella
  for (let i = 0; i < 3; i++) { const v = 0.24 + 0.16 * i + 0.04 * R(), q = i % 2 ? 1 : -1, x0 = X(v) + q * L(v) * 0.8, y0 = h * v, x1 = w * (q > 0 ? 0.86 + 0.06 * R() : 0.14 - 0.06 * R()), y1 = y0 - h * (0.006 + 0.012 * R());
    c.strokeStyle = '#3A2244'; c.lineWidth = w * 0.065; c.lineCap = 'round'; c.beginPath(); c.moveTo(x0, y0); c.quadraticCurveTo((x0 + x1) / 2, y0, x1, y1); c.stroke(); c.strokeStyle = '#F4E6EE'; c.lineWidth = w * 0.028; c.beginPath(); c.moveTo(x0 + q * w * 0.06, y0 - w * 0.04); c.quadraticCurveTo((x0 + x1) / 2, y0 - w * 0.04, x1 - q * w * 0.03, y1 - w * 0.035); c.stroke(); }
}
// pyöränura tien pinnassa: metrin pätkät tien kaltevuudessa x0 → x1
function ura(x0, x1, dy, o = {}) {
  const out = [], k = kuva('harju_ura', 200, 30, (c, w, h) => { c.fillStyle = 'rgba(255,255,255,0.85)'; c.fillRect(0, h * 0.62, w, h * 0.22); c.fillStyle = 'rgba(118,92,150,0.75)'; c.fillRect(0, h * 0.30, w, h * 0.34); });
  for (let i = Math.floor(x0); i < x1; i++) { const a = Math.max(i, x0), b = Math.min(i + 1, x1); if (b - a < 0.02) continue; const mx = (a + b) / 2, yy = tieY(mx) + dy; out.push({ l: 'kuva', kuva: k, x: mx, y: yy - 0.022, z: o.z ?? 0.72, w: b - a + 0.006, h: 0.045, kier: Math.atan((tieY(b) - tieY(a)) / (b - a)), kesk: [mx, yy], sumuK: 0 }); }
  return out;
}

// ================================================================== lisät
const lumiVari = (k) => (k < 0.8 ? [0.95, 0.88, 0.92] : k < 1.4 ? [0.55, 0.60, 0.82] : [0.34, 0.42, 0.66]);
const pallo = (x, y, z, r, vari, a, pot = 0.9) => ({ l: 'kehra', x, y, z, r, v: [...vari, a], pot, lisa: 0 });
// takarenkaan lumipöly: jokainen hiukkanen lähtee renkaan kosketuskohdasta hetkellä te ja lentää omaa rataansa; määrä ja voima nopeudesta
function poly(t, k) {
  const g = geo(), out = [], dt = 1 / 90;
  for (let n = Math.floor(t / dt), j = 0; j < 80; j++) { const te = (n - j) * dt, d = t - te, v = g.m.v(te), q = clamp((v - 1.5) / 6, 0, 1); if (hash1((n - j) * 3 + 1) > q * 1.1) continue; const a = hash1((n - j) * 5 + 2), b = hash1((n - j) * 7 + 3), elo = 0.30 + 0.45 * b; if (d > elo) continue;
    const x0 = g.m.x(te) - 0.66, x = x0 + d * v * (0.45 + 0.35 * a), y = tieY(x0) + 0.02 + (0.7 + 2.0 * a) * q * d - 3.4 * d * d; if (y < tieY(x) - 0.05) continue; out.push(pallo(x, y, 0.05, 0.014 + 0.028 * b + 0.05 * d, lumiVari(k), 0.85 * (1 - d / elo))); }
  return out;
}
// oksalta putoava lumi: y0 korkeus, pohja = osumakorkeus, t0 irtoaminen; putoaa ja pöllähtää
function putous(x, y0, pohja, z, t, t0, k, o = {}) {
  const d = t - t0; if (d < 0 || d > 2.6) return [];
  const out = [], T1 = Math.sqrt(2 * (y0 - pohja) / 9.8), v = lumiVari(k), n = o.n ?? 26, lev = o.lev ?? 0.34;
  for (let i = 0; i < n; i++) { const a = hash1(i * 3 + (o.s ?? 1)), b = hash1(i * 5 + (o.s ?? 1) * 7), dd = d - 0.14 * b * (i > 3 ? 1 : 0); if (dd < 0) continue; const y = y0 - 4.9 * dd * dd * (i < 8 ? 1 : 0.72 + 0.28 * b), x2 = x + (a - 0.5) * lev * (1 + dd); if (y > pohja) out.push(pallo(x2, y, z - 0.001 * i, (i < 8 ? 0.055 : 0.025) * (o.koko ?? 1) * (0.6 + b), v, 0.95, i < 8 ? 0.6 : 1.0)); }
  out.push(I.pollahdys(x, pohja, z - 0.03, t, t0 + T1, o.pol ?? 0.30, { n: 22, siemen: o.s ?? 3, vari: v, kesto: 1.3 }));
  return out;
}
// todella pieni kultainen raketti kaukana kylän yllä: nousuviiru, puhkeaa iskulla, kipinät putoavat ja sammuvat. Peittävät pisteet, jotta kulta näkyy ruskotaivasta vasten; lunta se ei valaise.
function pikkuraketti(x, y, z, r, d) {
  if (d < -0.9 || d > 3.6) return [];
  const kulta = [1.25, 0.50, 0.015], vaalea = [2.4, 1.7, 0.55], out = [], p = (px, py, s, v, a, pot = 0.55) => out.push({ l: 'kehra', x: px, y: py, z, r: s, v: [...v, a], pot, lisa: 0 });
  if (d < 0) { const u = 1 + d / 0.9; for (let i = 0; i < 9; i++) { const q = u - i * 0.035; if (q < 0) break; const e = 1 - (1 - q) * (1 - q); p(x, y - 5 * (1 - e), 0.20 * (1 - i / 11), i ? kulta : vaalea, 0.95 - i * 0.09); } return out; }
  const e = 1 - Math.exp(-d / 0.35), haip = clamp(1 - (d - 0.6) / 2.6, 0, 1);
  for (let i = 0; i < 22; i++) { const a = 2 * PI * (i + 0.4 * hash1(i * 3 + 1)) / 22, v = i % 3 === 0 ? 0.55 : 0.82 + 0.18 * hash1(i * 7), tw = 0.75 + 0.25 * Math.sin(d * 23 + i * 2.1);
    for (let j = 0; j < 5; j++) { const ej = e * (1 - j * 0.16), dj = d * (1 - j * 0.1); p(x + Math.cos(a) * r * v * ej, y + Math.sin(a) * r * v * ej - 0.16 * dj * dj, (j ? 0.22 : 0.34) * (1 - j * 0.12) * (0.5 + 0.5 * haip), j ? kulta : vaalea, haip * tw * (j ? 0.95 - j * 0.16 : 1)); } }
  p(x, y, 0.34 * (0.4 + 0.6 * haip), vaalea, haip * 0.9);
  if (d < 0.5) out.push({ l: 'kehra', x, y, z: z + 0.1, r: r * (0.8 + e), v: [1.4, 0.85, 0.25, 0.8 * (1 - d / 0.5)], pot: 1.8 });
  return out;
}
// takarenkaan sutaisu: lumiryöppy hetkellä te kohdasta x
function ryoppy(x, y, t, te, k, o = {}) {
  const d = t - te; if (d < 0 || d > 1.8) return [];
  const out = [], v = lumiVari(k), n = o.n ?? 90, q = o.q ?? 1;
  for (let i = 0; i < n; i++) { const a = hash1(i * 3 + 11), b = hash1(i * 5 + 13), c = hash1(i * 7 + 17), elo = 0.6 + 1.1 * b, dd = d + 0.05; if (dd > elo) continue;
    const e = (1 - Math.exp(-dd / 0.35)) * 0.35, px = x - e * (1.2 + 5.5 * a) * q, py = y + e * (1.5 + 7 * c) * q - 1.6 * dd * dd; if (py < y - 0.12) continue; out.push(pallo(px, py, -0.05 - i * 0.0002, (0.018 + 0.05 * b * b + 0.035 * dd) * q, v, 0.95 * (1 - dd / elo), 0.7)); }
  out.push(I.pollahdys(x - 0.3 * q, y + 0.05, 0.03, t, te, 0.55 * q, { n: 34, siemen: 21, vari: v, kesto: 1.5 }));
  return out;
}
// routakuoppa tiessä
const kuopat = () => KUOPAT().map((te) => { const x = geo().m.x(te) + 0.66, y = tieY(x); return { l: 'kuva', kuva: kuva('harju_routakuoppa', 200, 60, (c, w, h) => { c.fillStyle = 'rgba(92,66,126,0.9)'; c.beginPath(); c.ellipse(w / 2, h * 0.52, w * 0.45, h * 0.30, 0, 0, 2 * PI); c.fill(); c.fillStyle = 'rgba(58,40,90,0.9)'; c.beginPath(); c.ellipse(w * 0.54, h * 0.47, w * 0.34, h * 0.18, 0, 0, 2 * PI); c.fill(); c.strokeStyle = '#FFF4F4'; c.lineWidth = h * 0.10; c.beginPath(); c.ellipse(w / 2, h * 0.55, w * 0.46, h * 0.32, 0, 0.05 * PI, 0.95 * PI); c.stroke(); }), x, y: y - 0.12, z: 0.7, w: 0.75, h: 0.22, kier: Math.atan((tieY(x + 0.3) - tieY(x - 0.3)) / 0.6), kesk: [x, y], sumuK: 0 }; });
const tormays = (t, k) => KUOPAT().map((te, i) => { const x = geo().m.x(te) + 0.62; return ryoppy(x, tieY(x), t, te, k, { n: 45, q: 0.7 }); });
// männyn oksilta: kolme pientä pöllähdystä, sitten tasainen hieno pöly
const tienMannyt = () => [[1.9, 6.2, 9], [4.9, 5.4, 4]].map(([dx, h, sm]) => { const x = geo().m.x(aika('silta')) + dx; return manty2(sm, x, tieY(x) - 0.05, 1.3, h, VIOL, { sumuK: 0, jaa: true }); });
function oksapoly(t, t0, k) {
  const out = [], v = lumiVari(k), px = (dx) => geo().m.x(aika('silta')) + dx, L = [[px(1.2), 4.4], [px(2.6), 3.6], [px(4.4), 3.9], [px(2.0), 5.2]].map(([x, h]) => [x, tieY(x) + h]);
  [0, 0.4, 0.8].forEach((dt, i) => out.push(I.pollahdys(L[i][0], L[i][1], 0.2, t, t0 + dt, 0.5, { n: 30, siemen: 31 + i, vari: v, kesto: 1.4 })));
  for (let i = 0; i < 520; i++) { const a = hash1(i * 3 + 41), b = hash1(i * 5 + 43), tb = t0 + 1.2 + 3.6 * hash1(i * 7 + 47), d = t - tb, elo = 1.6 + 1.6 * b; if (d < 0 || d > elo) continue; const [ox, oy] = L[i % 4];
    out.push(pallo(ox + (a - 0.5) * 1.3 - d * (0.3 + 0.5 * b), oy - d * (0.9 + 1.0 * a) - 0.15 * d * d, 0.1, 0.034 + 0.036 * b + 0.025 * d, v, 0.95 * (1 - d / elo) * smooth(0, 0.2, d), 1.0)); }
  return out;
}
// 1:21,8 tuuli ajaa lunta rinnettä ylös (oikealle) hänen ympärillään
function tuisku(x, t, k) {
  const t0 = aika('silta_basso'); if (t < t0) return [];
  const out = [], v = lumiVari(k), q = smooth(t0, t0 + 0.8, t);
  for (let i = 0; i < 420; i++) { const a = hash1(i * 3 + 51), b = hash1(i * 5 + 53), c = hash1(i * 7 + 57), sp = 2.6 + 2.6 * b, u = ((a * 12 + (t - t0) * sp) % 12), px = x - 6 + u, z = c < 0.7 ? 0.25 + 0.4 * c : -0.3 - (c - 0.7);
    const py = tieY(px) + 0.02 + 1.5 * b * b * b + 0.12 * Math.sin(t * 5 + i), al0 = q * 0.85 * smooth(0, 1, u) * (1 - smooth(11, 12, u));
    for (let j = 0; j < 3; j++) out.push(pallo(px - j * 0.055, py - j * 0.014, z, (0.014 + 0.018 * c) * (1 - j * 0.22), v, al0 * (1 - j * 0.28), 0.8)); }
  return out;
}
// 1:23,1 iltaruskon viime valo lumella hänen ympärillään; jää
const ruskoK = (tr) => smoother(aika('silta_aksentti'), aika('silta_aksentti') + 0.7, tr);
function ruskoLumi(p) {
  if (p < 0.01) return [];
  const cx = geo().XM - 2.6, x0 = cx - 9, x1 = cx + 9, y0 = -0.6, y1 = 2.4;
  const k = kuva('harju_ruskovalo2', 1800, 300, (c, w, h) => {
    for (let i = 0; i < w; i += 2) { const x = x0 + (x1 - x0) * (i + 1) / w, f = 1 - smooth(2.5, 8.8, Math.abs(x - cx)), Y = (y) => (y1 - y) / (y1 - y0) * h, ya = tieY(x) + 0.2;
      c.fillStyle = lg(c, 0, Y(ya), 0, Y(ya - 1.5), [[0, 'rgba(255,214,170,0)'], [0.14, al('#FFDEB8', f)], [0.4, al('#FFCDAA', 0.45 * f)], [1, 'rgba(255,190,165,0)']]); c.fillRect(i, Y(ya), 2, Y(ya - 1.5) - Y(ya)); }
  });
  return [{ l: 'kuva', kuva: k, x: cx, y: y0, z: 0.74, w: x1 - x0, h: y1 - y0, alfa: 0.85 * p, omavalo: 0.75, sumuK: 0 }];
}
// ------------------------------------------------------------------ hahmo
const HAHMO_Z = 0;
const NAURU = { ...ILMEET.paatos, suuKaari: 0.85, suuAukko: 0.65, suuLeveys: 0.45, leukaAlas: 0.34, kulmaKurtistus: 0, kulmaSisa: 0.25, luomiAukko: 0.7, alaluomiJannitys: 0.4, poskiJannitys: 0.5, katseY: -0.15 };
// kammet: rullaa silta → silta_lasku polkematta; renkaat pyörivät silti (kokonaiset kampikierrokset eivät siirrä kampia)
function poljenta(x, t) {
  const g = geo(), s = aika('silta'), sl = aika('silta_lasku');
  if (t < s) return { v: x / POLJIN_M, rulla: 0 };
  const v0 = g.m.x(s) / POLJIN_M;
  if (t < sl) return { v: v0, rulla: Math.floor((x - g.m.x(s)) * 9) };
  return { v: v0 + (x - g.m.x(sl)) / POLJIN_M, rulla: 0 };
}
// routakuopat: etupyörä putoaa niihin 1:11,6 ja 1:12,9
const KUOPAT = () => [aika('silta_patarumpu'), aika('silta_patarumpu') + 1.3];
const toyssy = (tr) => KUOPAT().reduce((s, te) => { const d = tr - te; if (d < -0.08 || d > 1) return s; const e = Math.max(0, d - 0.07); return s + smooth(-0.08, 0.07, d) * Math.exp(-e / 0.22) * Math.cos(e * 15); }, 0);
// pyöräilijä matkan hetkessä: paikka t:stä, asento tr:stä; renkaat tien pinnalla ja pyörä tien kaltevuudessa
function ajaja(S, t, tr) {
  const g = geo(), x = g.m.x(t), xr = g.m.x(tr), v = g.m.v(tr), ya = tieY(x - 0.43), yb = tieY(x + 0.63), j = toyssy(tr), kier = Math.atan((yb - ya) / 1.06) - 0.07 * j, y = ya + (yb - ya) * 0.43 / 1.06 - 0.11 * j;
  const huippu = aika('teema_huippu'), lasku = aika('huippu_laskee'), silta = aika('silta_patarumpu'), sl = aika('silta_lasku'), sb = aika('silta_basso');
  const irti = smoother(huippu - 0.75, huippu + 0.15, tr) * (1 - smoother(lasku, lasku + 1.3, tr));
  const pj = poljenta(xr, tr), a = TOIMINNOT.pyoraily(pj.v, { irti });
  a.poljin += pj.rulla;
  const paatos = { ...ILMEET.paatos, kulmaKurtistus: 0.15, suuKaari: 0.05, katseY: -0.1 };
  let il = sekoita(paatos, ILMEET.ihmetys, 0.6 * smooth(aika('basso_askeltaa'), aika('basso_askeltaa') + 2.5, tr));
  il = sekoita(il, NAURU, smoother(aika('huippu_nousu') - 0.9, aika('huippu_nousu') + 0.5, tr));
  il = sekoita(il, { ...ILMEET.lepo, suuKaari: 0.8, suuAukko: 0.20, suuLeveys: 0.35, poskiJannitys: 0.4 }, smoother(lasku, lasku + 2.5, tr));
  il = sekoita(il, ILMEET.lepo, smoother(silta, silta + 2, tr));
  il = sekoita(il, ILMEET.orpo, smoother(sl, sl + 2.5, tr));
  a.ilme = il;
  // raskas poljenta: selkä painuu, hartiat ja pää laskevat; työntö vauhdin mukaan
  const raskas = smoother(silta + 0.6, sl + 2, tr), vauhti = smoother(aika('basso_askeltaa'), aika('huippu_nousu'), tr) * (1 - irti) * (1 - raskas), ph = 2 * PI * pj.v;
  a.s1 += 7 * vauhti + 9 * raskas + 2.5 * raskas * Math.abs(Math.sin(ph)); a.s2 += 7 * vauhti + 13 * raskas + 3 * raskas * Math.abs(Math.sin(ph)); a.paa += 9 * raskas; a.kaula += 5 * raskas;
  const tyonto = aika('silta_tyonto'), isku = (d) => (d < 0 ? smooth(-0.35, 0, d) * 0.3 : Math.exp(-d / 0.35) * smooth(-0.02, 0.1, d));
  const ty = isku(tr - tyonto) + isku(tr - tyonto - 0.85); a.s1 += 10 * ty; a.s2 += 12 * ty;
  // ensimmäinen kova polkaisu leikkauksessa; töyssyt: polvet ja selkä ottavat vastaan; vauhdin neljä porrasta näkyy nyökkäyksenä
  const e1 = Math.exp(-Math.max(0, tr - aika('A_juoksu_2') - 0.2) / 0.45); a.s1 += 14 * e1; a.s2 += 18 * e1; a.paa -= 6 * e1;
  a.s1 += 9 * j; a.s2 += 12 * j; a.paa += 10 * j; a.ly -= 0.14 * j;
  [0, 1.3, 2.7, 3.8].forEach((dt) => { const d = tr - sl - dt; if (d > 0 && d < 1) { const n = Math.sin(PI * d) ** 2; a.paa += 7 * n; a.s2 += 6 * n; } });
  // 1:21,8 nousee polkimille seisomaan
  const yl = smoother(sb - 0.15, sb + 0.75, tr); a.ly += 0.72 * yl; a.lx += 0.62 * yl; a.s1 += 9 * yl; a.s2 += 4 * yl; a.paa -= 10 * yl; a.kaula -= 6 * yl;
  // katse olan yli vasemmalle, kun tuuli vie lunta
  const taakse = smoother(sb, sb + 1.1, tr);
  a.kaanto = lerp(a.kaanto ?? 0.56, -0.5, taakse); a.paa += 14 * taakse; if (taakse > 0.5) a.ilme.katseY = 0.15;
  return { x, y, kier, a, v, irti };
}
function hahmoAjaa(S, t, tr, o = {}) {
  const h = ajaja(S, t, tr); h.x -= o.siirto ?? 0; const a = o.asento ? o.asento(h.a) : h.a, k = iltaK(tr);
  const p = kullervo('harju_ajo', tr, { x: h.x, y: h.y - 0.012, z: HAHMO_Z, asento: a, suunta: 1, lamppu: 0.001, tuuli: -clamp(h.v / 8, 0, 1), kier: h.kier, kesk: [h.x, h.y], omavalo: 0.12 + 0.10 * clamp(k, 0, 1), iso: o.iso });
  return { ...h, p };
}
const kamera = (x, y, o) => ({ x, y, z: o.z, f: F, sy: o.sy, kohd: o.kohd ?? -o.z, aukko: o.aukko ?? 4.5 });
const hengita = (suu, su, t, k, o = {}) => hengitys(suu, su, t, { vali: o.vali ?? 2.6, koko: o.koko ?? 0.85, k: o.k ?? 0.9, alku: o.alku ?? 0.3, vari: k < 0.6 ? [0.95, 0.92, 0.96] : [0.55, 0.62, 0.82] });

// ---------------------------------------------------------------- 2D + 2E: harjutie
const o2D = (S, t, tr) => {
  const g = geo(), h = hahmoAjaa(S, t, tr), k = iltaK(tr), a = aika('A_juoksu_2'), hn = aika('huippu_nousu'), hp = aika('teema_huippu'), hl = aika('huippu_laskee'), sp = aika('silta_patarumpu');
  const c = reitti([[a, { dx: 0.75, h: 2.05, z: -7.0, sy: 0.02 }], [aika('basso_askeltaa') + 2, { dx: 1.0, h: 2.1, z: -7.4, sy: 0.02 }], [hn, { dx: 0.55, h: 1.25, z: -5.3, sy: 0.02 }], [hn + 1.5, { dx: 0.6, h: 1.4, z: -5.5, sy: 0.02 }], [hp + 0.4, { dx: 1.5, h: 4.0, z: -13.0, sy: 0.09 }],
    [hl - 0.5, { dx: 1.8, h: 4.0, z: -13.0, sy: 0.09 }], [hl + 3.2, { dx: 1.6, h: 2.8, z: -9.2, sy: 0.03 }], [sp + 0.3, { dx: 4.2, h: 2.9, z: -11.6, sy: 0.0 }]], t);
  const x = g.m.x(t) + c.dx, kam = kamera(x, tieSiloitettu(g.m.x(t)) + c.h, { z: c.z, sy: c.sy, aukko: 4 });
  const R = pikkuraketti(x + 30, 0.6, 104, 2.6, tr - hp);
  return { maailma: harjuMaailma({ k, kam, edessa: true, ura: h.x - 0.43, kull: h.p.tasot, varjoMaa: h.y, lisat: [poly(t, k), ryoppy(g.m.x(a) - 0.66, tieY(g.m.x(a) - 0.66), t, a, k, { n: 130, q: 1.15 }), tienMannyt(), kuopat(), R, hengita(h.p.suu, 1, t, k, { vali: 1.5, koko: 0.6, k: 0.6 })] }, t), kam };
};
// ---------------------------------------------------------------- 3A: laelle
const o3A = (S, t, tr) => {
  const g = geo(), h = hahmoAjaa(S, t, tr), k = iltaK(tr), sp = aika('silta_patarumpu'), s = aika('silta'), sl = aika('silta_lasku'), sb = aika('silta_basso'), sa = aika('silta_aksentti');
  const c = reitti([[sp + 0.3, { dx: 4.2, h: 2.9, z: -11.6, sy: 0.0 }], [sl - 0.6, { dx: 3.6, h: 2.7, z: -10.6, sy: 0.0 }], [sl + 2.2, { dx: 1.0, h: 1.75, z: -5.4, sy: -0.02 }], [sb - 0.6, { dx: 0.8, h: 1.75, z: -5.2, sy: -0.02 }], [sa, { dx: 0.0, h: 2.3, z: -8.0, sy: -0.02 }]], t);
  const x = g.m.x(t) + c.dx, kam = kamera(x, Math.min(tieSiloitettu(g.m.x(t)), tieY(g.m.x(t)) + 0.05) + c.h, { z: c.z, sy: c.sy, aukko: 4 });
  const tuuli = Math.max(0, t - sb);
  return { maailma: harjuMaailma({ k, kam, ura: h.x - 0.43, kull: h.p.tasot, varjoMaa: h.y, tuuliJaa: tuuli * 5.5, tuuliK: smooth(sb, sb + 1.2, t), lisat: [tienMannyt(), kuopat(), tormays(t, k), oksapoly(t, s, k), tuisku(h.x, t, k), poly(t, k), hengita(h.p.suu, tr > sb + 0.6 ? -1 : 1, t, k, { vali: 1.9, k: 0.9 })] }, t), kam };
};
// ---------------------------------------------------------------- 3B: kasvot sivulta, valot kirkastuvat
const o3B = (S, t, tr) => {
  const g = geo(), sa = aika('silta_aksentti'), tA = S.cue('aksentti_A_004').aika, k = iltaK(tr);
  const h = hahmoAjaa(S, t, tr, { asento: (a) => { const n = smoother(sa + 0.25, sa + 1.35, tr); a.kaanto = lerp(-0.5, 0.62, n); a.paa = a.paa + 3 - 14 * n - 4 * Math.sin(PI * n); a.kaula -= 4; a.ilme = sekoita(ILMEET.orpo, { ...ILMEET.paatos, suuAukko: 0, suuKaari: -0.22, kulmaKurtistus: 0.25, katseY: -0.05 }, smoother(sa + 0.8, sa + 2.0, tr)); return a; } });
  const x = g.m.x(t) + 0.55, y = tieY(g.m.x(t)), back = smooth(sa, sa + 4, t), kam = kamera(h.x + 0.35 + 0.15 * back, y + 1.15 + 0.25 * back, { z: lerp(-3.9, -5.4, back), sy: 0.01, aukko: 5 });
  const p = smooth(tA - 0.03, tA + 0.14, tr) * Math.exp(-Math.max(0, tr - tA - 0.14) / 1.1), d0 = 105 - kam.z, pallot = [];
  // epäterävät valot kaukana: pehmeät kiekot kylän kohdalla, kirkastuvat aksentilla
  const bx = x + 0.36 * ASP * F * d0, by = JARVI + 3.25;
  [[-0.085, 0.00, 1.0], [-0.05, 0.022, 0.75], [-0.018, -0.006, 0.9], [0.02, 0.028, 1.15], [0.055, 0.002, 0.7], [0.09, 0.016, 0.95], [0.125, -0.008, 0.65]].forEach(([dx, dy, s], i) => { const q = 0.42 + 0.95 * p; pallot.push({ l: 'kehra', x: bx + dx * ASP * F * d0, y: by + dy * F * d0, z: 104.8 - i * 0.01, r: 0.019 * F * d0 * s * (1 + 0.35 * p), v: [2.3 * q, 1.55 * q, 0.65 * q, Math.min(1, 0.55 * q + 0.15)], pot: 0.28 }, { l: 'kehra', x: bx + dx * ASP * F * d0, y: by + dy * F * d0, z: 104.9, r: 0.055 * F * d0 * s, v: [0.55 * p, 0.34 * p, 0.12 * p, 0.45 * p], pot: 1.8 }); });
  return { maailma: harjuMaailma({ k, kam, kylaX: 0.36 * ASP * F * d0, valot: 0.6 + 1.0 * p, ura: h.x - 0.43, kull: h.p.tasot, varjoMaa: h.y, tuuliJaa: (t - aika('silta_basso')) * 5.5, lisat: [tienMannyt(), pallot, ruskoLumi(ruskoK(tr)), tuisku(h.x, t, k), hengita(h.p.suu, 1, t, k, { vali: 2.1, koko: 0.65, k: 0.7 })], pisteet: [piste(h.x + 0.9, h.y + 1.3, -1.2, lin('#FFC890'), 0.8 * ruskoK(tr), 3.0)] }, t), kam };
};
// ---------------------------------------------------------------- 3C: pysähdys mäntyjen väliin
const o3C = (S, t, tr) => {
  const g = geo(), k = iltaK(tr), ps = aika('pysahdys_1'), tv = aika('torvi');
  // pyörä pysähtyy mäntyjen väliin (keskiö 1 m ennen geo().XM:ää); kädet pysyvät tangossa ja lähijalka laskeutuu polkimelta maahan
  const h = hahmoAjaa(S, t, tr, { siirto: 1.0, asento: (a) => {
    const n = smoother(ps - 0.65, ps + 0.1, tr); a.kaanto = lerp(0.62, 0.55, n); a.ilme = sekoita(ILMEET.orpo, { ...ILMEET.orpo, katseY: 0.55, luomiAukko: 0.35 }, smoother(ps, ps + 1.5, tr)); a.paa = lerp(a.paa, 24, smoother(ps + 0.2, ps + 1.6, tr)); a.s1 += (1.2 * Math.sin(tr * 1.9) - 9) * n; a.s2 += (1.6 * Math.sin(tr * 1.9) - 11) * n;
    const maassa = [-0.55, 0.28, 0];   // nilkka maassa (tasainen jalkaterä)
    a.jE = a.jE.map((v, i) => lerp(v, maassa[i], n)); a.lx = lerp(a.lx, -0.78, n); a.ly = lerp(a.ly, 4.14, n);
    return a;
  } });
  const kam = kamera(g.XM - 0.75 + 0.12 * smooth(ps, tv, t), tieY(g.XM) + 2.5, { z: lerp(-12.6, -12.2, smooth(ps - 1.8, tv, t)), sy: -0.14 });
  return { maailma: harjuMaailma({ k, kam, ura: h.x - 0.43, kull: h.p.tasot, varjoMaa: h.y, tuuliJaa: (t - aika('silta_basso')) * 5.5, lisat: [ruskoLumi(1), tuisku(h.x, t, k), hengita(h.p.suu, 1, t, k, { vali: 2.0, koko: 0.75, k: 0.8 })], pisteet: [piste(h.x + 0.9, h.y + 1.3, -1.2, lin('#FFC890'), 0.8, 3.0)] }, t), kam };
};
// ---------------------------------------------------------------- 3D–3G: männyn juurella
export const PYORA_NOJA = -0.12;   // keskiö XM:ään nähden: ohjaustanko osuu oikean männyn rungon kylkeen
const ISTUU = -1.40, PYORA_X = PYORA_NOJA, KELO_X = -1.67, NOUSU = PYORA_X - 0.47 - ISTUU;
const lumiSatulalla = () => kuva('harju_satulalumi', 220, 120, (c, w, h) => { c.fillStyle = lg(c, 0, h * 0.2, 0, h, [[0, '#F4F6FF'], [1, '#B9C4E4']]); polku(c, [[2, h * 0.92], [w * 0.08, h * 0.66], [w * 0.20, h * 0.60], [w * 0.27, h * 0.38], [w * 0.40, h * 0.42], [w * 0.52, h * 0.26], [w * 0.63, h * 0.45], [w * 0.74, h * 0.42], [w * 0.86, h * 0.68], [w - 2, h * 0.90], [w * 0.80, h * 0.99], [w * 0.62, h * 0.88], [w * 0.40, h * 0.99], [w * 0.18, h * 0.90]]); c.fill(); const R = rnd(8); c.fillStyle = 'rgba(255,255,255,0.9)'; for (let i = 0; i < 40; i++) { c.beginPath(); c.arc(w * (0.15 + 0.7 * R()), h * (0.5 + 0.35 * R()), 1 + 3 * R(), 0, 2 * PI); c.fill(); } });
const paikalla = (S, t, tr, o) => {   // yhteinen: kelo, nojaava pyörä, tulouran jälki
  const g = geo(), y = tieY(g.XM);
  return { g, y, esineet: [{ l: 'kuva', kuva: kuva('harju_kelo', 700, 300, kelo), x: g.XM + KELO_X, y: y - 0.04, z: 0.10, w: 1.12, h: 0.45, til: 0.35, jaa: true }, pyoraNojaa(g.XM + PYORA_X, 0.14, false, { y: y - 0.02 })] };
};
const LAULU = { ...ILMEET.lepo, luomiAukko: 0.34, suuLeveys: -0.3, kulmaSisa: 0.55, katseY: 0.15, suuKaari: -0.1 };
function laulaja(S, t, tr) {   // istuva asento 3D–3E: suu soiton voimasta, pää sanojen mukaan
  const tt = aika('torvi_toisto'), tp = aika('torvi_painuu'), tn = aika('torvi_nousu'), th = aika('torvi_huippu'), ha = aika('torvi_haipuu'), tv = aika('torvi');
  const a0 = S.pehmea('orkesteri_aanekkyys', 0.08, 0.3)(tr), soi = smooth(tv, tv + 0.7, tr) * (1 - smoother(ha + 0.3, ha + 1.8, tr));
  const vas = smoother(tt, tt + 1.4, tr) * (1 - smoother(tp, tp + 1.1, tr)), alas = smoother(tp + 0.9, tp + 2.2, tr) * (1 - smoother(tn - 0.3, tn + 0.8, tr)), ylos = smoother(tn, tn + 1.6, tr) * (1 - smoother(ha, ha + 1.6, tr)), vas2 = smoother(ha + 0.6, ha + 2.0, tr);
  const hen = Math.sin(tr * 1.7);
  const a = { ...ASENNOT.laulaa, istuinLaji: 'ei', s1: 6 - 7 * ylos + 4 * alas + 0.8 * hen, s2: 10 - 14 * ylos + 6 * alas + 1.2 * hen, kaula: 14 - 16 * ylos + 4 * alas, paa: 12 - 34 * ylos + 16 * alas - 9 * Math.max(vas, vas2), kallistus: 9 * (1 - ylos) * (1 - vas) * (1 - vas2), kaanto: 0.6 - 1.1 * vas - 1.1 * vas2 };
  const suu = soi * (0.17 + 0.05 * Math.sin(tr * 4.3) + 0.30 * clamp((a0 - 0.3) / 0.35, 0, 1) + 0.14 * ylos * smooth(th - 1, th, tr));
  a.ilme = { ...sekoita(LAULU, { ...LAULU, luomiAukko: 0.72, katseY: -0.6 }, ylos), suuAukko: suu, leukaAlas: suu * 0.4 };
  a.ilme = sekoita(a.ilme, { ...ILMEET.suru, katseY: 0.3, suuAukko: 0 }, smoother(ha + 0.8, ha + 2.4, tr));
  return a;
}
const istuja = (S, t, tr, a, iso) => { const g = geo(), y = tieY(g.XM); return kullervo('harju_istuu', tr, { x: g.XM + ISTUU, y: y - 0.012, z: HAHMO_Z, asento: a, suunta: 1, lamppu: 0.001, omavalo: 0.24, iso, tuuli: -0.12 }); };
const o3D = (S, t, tr) => {
  const k = iltaK(tr), P = paikalla(S), tv = aika('torvi'), tn = aika('torvi_nousu'), p = istuja(S, t, tr, laulaja(S, t, tr));
  const c = reitti([[tv, { x: -0.7, h: 1.35, z: -4.6, sy: -0.06 }], [tv + 1.6, { x: -0.7, h: 1.4, z: -4.8, sy: -0.06 }], [aika('torvi_painuu') + 1.2, { x: -0.75, h: 3.1, z: -11.8, sy: -0.03 }], [tn, { x: -0.75, h: 3.15, z: -12.2, sy: -0.03 }]], t);
  const kam = kamera(P.g.XM + c.x, P.y + c.h, { z: c.z, sy: c.sy, aukko: 4 });
  return { maailma: harjuMaailma({ k, kam, ura: P.g.XM + PYORA_X - 0.43, uraZ: 0.15, uraDy: -0.02, kull: p.tasot, varjoMaa: P.y - 0.02, lisat: [P.esineet, hengita(p.suu, tr > aika('torvi_toisto') + 0.6 && tr < aika('torvi_painuu') + 0.5 ? -1 : 1, t, k, { vali: 2.5, koko: 0.9 })], pisteet: [piste(P.g.XM - 2.0, P.y + 2.4, -1.8, lin('#FFC9A0'), 0.35, 2.0)] }, t), kam };
};
const valiin = (g, cam) => (g.XM - 0.915 - cam.x) / (ASP * F * (0.38 - cam.z));   // mäntyjen puoliväli ruudulla
const otavaTahdet = (tr) => { const a = aika('torvi_nousu'), b = aika('torvi_huippu'); return Array.from({ length: 7 }, (_, i) => smooth(a + (b - a) * i / 6 - 0.05, a + (b - a) * i / 6 + 0.35, tr)); };
const o3E = (S, t, tr) => {
  const k = iltaK(tr), P = paikalla(S), tn = aika('torvi_nousu'), th = aika('torvi_huippu'), ha = aika('torvi_haipuu'), p = istuja(S, t, tr, laulaja(S, t, tr), { k: 1.5, x: 0, y: 0.92 });
  const c = reitti([[tn, { x: -0.53, h: 1.0, z: -2.2, sy: -0.40, ox: 0.30, oy: 0.56 }], [th, { x: -0.53, h: 1.05, z: -2.4, sy: -0.40, ox: 0.10, oy: 0.60 }], [ha + 0.6, { x: -0.75, h: 3.0, z: -13.6, sy: -0.17, ox: 0.0, oy: 0.13 }]], t);
  const kam = kamera(P.g.XM + c.x, P.y + c.h, { z: c.z, sy: c.sy, aukko: 5 });
  return { maailma: harjuMaailma({ k, kam, ura: P.g.XM + PYORA_X - 0.43, uraZ: 0.15, uraDy: -0.02, kull: p.tasot, varjoMaa: P.y - 0.02, otava: { n: otavaTahdet(tr), x: lerp(c.ox, valiin(P.g, kam), smooth(th, ha + 0.2, t)), y: c.oy, w: lerp(0.19, 0.14, smooth(th, ha + 0.2, t)) }, lisat: [P.esineet, hengita(p.suu, tr > ha + 1.3 ? -1 : 1, t, k, { vali: 2.4, koko: 0.9 })], pisteet: [piste(P.g.XM - 0.4, P.y + 3.0, -1.6, lin('#AFC4FF'), 0.55, 2.2)] }, t), kam };
};
// neljä painoa (torvi_painot): pää → kädet → seisomaan → käsi satulaan
const painot = (S) => { const a = S.cue('pizz_ehdokas_005').aika, c = S.cue('fermaatti_006').aika, d = S.cue('pizz_ehdokas_006').aika; return [a, (a + c) / 2, c, d]; };
const o3F = (S, t, tr) => {
  const k = iltaK(tr), P = paikalla(S), g = P.g, [p1, p2, p3, p4] = painot(S);
  const paa = smoother(p1, p1 + 0.85, tr), irti = smoother(p2, p2 + 0.9, tr), ylos = smoother(p3, p3 + 1.05, tr), askel = smoother(p4 - 0.15, p4 + 0.85, tr), kasi = smoother(p4 + 0.40, p4 + 1.10, tr);
  const il = sekoita(ILMEET.suru, ILMEET.tyhja, smoother(p2, p4, tr));
  const alku = { ...ASENNOT.laulaa, istuinLaji: 'ei', paa: 26, kaula: 22, kallistus: 4, kaanto: lerp(-0.5, 0.6, paa), ilme: { ...il, katseY: 0.6 - 0.6 * paa } };
  let a = { ...alku, paa: lerp(26, 0, paa), kaula: lerp(22, 8, paa) };
  const vapaa = { ...a, ikE: [0.55, 2.35, 80, 1], ikT: [0.95, 2.45, 80, 1], s1: 14, s2: 20 };
  a = I.sekoitaAsento(a, vapaa, irti);
  const seisoo = { ...ASENNOT.seisoo, istuinLaji: 'ei', istuin: 0, paa: 6, kaula: 10, kaanto: 0.6 };
  if (ylos > 0) { a = I.sekoitaAsento(a, seisoo, ylos); a.s1 += 24 * Math.sin(PI * ylos); a.s2 += 28 * Math.sin(PI * ylos); a.istuin = 0; }
  const siirto = NOUSU * askel;
  if (askel > 0) { const w = kavely(siirto / KAVELY_M), m = Math.sin(PI * askel); a = I.sekoitaAsento(a, { ...w, istuinLaji: 'ei', paa: 10, kaula: 12, kaanto: 0.6 }, Math.min(1, m * 1.6)); }
  if (kasi > 0) { const kohde = [(g.XM + PYORA_X - 0.24 - (g.XM + ISTUU + NOUSU)) / 0.24, 3.90], b = TOIMINNOT.kammenPintaan(1, kohde, { pohja: { ...a, s1: a.s1 + 17, s2: a.s2 + 23 }, normaali: [0.42, 0.91] });
    a = I.sekoitaAsento(a, b, kasi); }
  a.ilme = { ...il, katseY: lerp(0.6 - 0.55 * paa, 0.5, kasi), suuAukko: 0 };
  const p = kullervo('harju_nousee', tr, { x: g.XM + ISTUU + siirto, y: P.y - 0.012, z: HAHMO_Z, asento: a, suunta: 1, lamppu: 0.001, omavalo: 0.24, tuuli: -0.12 });
  const kam = kamera(g.XM - 0.65, P.y + 1.45, { z: lerp(-5.0, -5.15, smooth(p1, p4 + 1.4, t)), sy: -0.05, aukko: 5 });
  return { maailma: harjuMaailma({ k, kam, ura: g.XM + PYORA_X - 0.43, uraZ: 0.15, uraDy: -0.02, kull: p.tasot, varjoMaa: P.y - 0.02, otava: { n: [1, 1, 1, 1, 1, 1, 1], x: valiin(g, kam), y: 0.66, w: 0.19 }, lisat: [P.esineet, hengita(p.suu, 1, t, k, { vali: 2.2, koko: 0.9, alku: 0.9 })], pisteet: [piste(g.XM - 0.6, P.y + 2.6, -1.7, lin('#AFC4FF'), 0.55, 2.2)] }, t), kam };
};
// 3G: taluttaa pyörää vasemmalle, kotiin päin; uusi ura ja jäljet syntyvät hänen taakseen (oikealle)
const G3 = { x0: PYORA_X + 0.07, v: 0.85, dy: -0.27 };
// saappaanjälki sivusta: pohja ja erillinen kanta, kärki kulkusuuntaan (vasemmalle)
const jalki = () => kuva('harju_saapasjalki', 160, 52, (c, w, h) => { const osa = (x, y, a, b) => { c.fillStyle = 'rgba(255,255,255,0.85)'; c.beginPath(); c.ellipse(x, y + h * 0.10, a, b, 0, 0, 2 * PI); c.fill(); c.fillStyle = 'rgba(96,72,132,0.85)'; c.beginPath(); c.ellipse(x, y, a * 0.92, b * 0.82, 0, 0, 2 * PI); c.fill(); }; osa(w * 0.35, h * 0.46, w * 0.31, h * 0.32); osa(w * 0.82, h * 0.50, w * 0.14, h * 0.27); });
const o3G = (S, t, tr) => {
  const g = geo(), k = iltaK(tr), pp = aika('pysahdys_2'), P = paikalla(S);
  const d = (q) => G3.v * clamp(q - pp, 0, 7), x = g.XM + G3.x0 - d(t), xr = g.XM + G3.x0 - d(tr), y = P.y + G3.dy;
  const a = talutus((d(tr) + 0.3) / KAVELY_M, { katse: -1 }); a.s1 += 7; a.s2 += 10; a.paa += 14; a.kaula += 6; a.ilme = { ...ILMEET.tyhja, katseY: 0.6, luomiAukko: 0.3 };
  const p = kullervo('harju_taluttaa', tr, { x, y: y - 0.012, z: -0.05, asento: a, suunta: -1, lamppu: 0.001, omavalo: 0.24, taakse: (c, HK) => I.piirraPyora(c, { x: HK.w / 2 - PYORA_TALUTUS.dx * HK.kork / 7.5, y: HK.jalat, korkeus: HK.kork, suunta: -1, vaihe: 0.2 - d(tr) / 5.6 / 1 }) });
  const jaljet = []; for (let i = 0; i < 16; i++) { const jx = g.XM + G3.x0 + 0.15 - i * KAVELY_M / 2 + 0.07 * (hash1(i * 3 + 1) - 0.5); if (jx < xr + 0.35) break; jaljet.push({ l: 'kuva', kuva: jalki(), x: jx, y: y - 0.155 + (i % 2) * 0.085, z: -0.06, w: 0.28, h: 0.092, kier: 0.12 * (hash1(i * 7) - 0.5), kesk: [jx, y - 0.11 + (i % 2) * 0.085], sumuK: 0 }); }
  const uusi = ura(x + 0.36, g.XM + G3.x0 + 0.36, G3.dy - 0.012, { z: -0.04 });
  const kam = kamera(g.XM - 1.75 - 0.12 * d(t), P.y + 2.3, { z: -10.6, sy: -0.08 });
  return { maailma: harjuMaailma({ k, kam, ura: g.XM + PYORA_X - 0.43, uraZ: 0.15, uraDy: -0.02, kull: p.tasot, varjoMaa: y - 0.02, otava: { n: [1, 1, 1, 1, 1, 1, 1], x: valiin(g, kam), y: 0.64, w: 0.17 }, lisat: [{ ...P.esineet[0] }, uusi, jaljet, hengita(p.suu, -1, t, k, { vali: 2.3, koko: 1.0 })] }, t), kam };
};
// ---------------------------------------------------------------- 6C–6D: tyhjä maisema yöllä
// käännösura mäntyjen välissä: tulo ylempänä (taaempana) vasemmalta, silmukka, paluu lähempänä vasemmalle; yhtenäinen kapea ura ja erilliset saappaanjäljet
const KAANNOS = { x0: -4.6, x1: 0.2, y0: -0.78, y1: 0.08, alku: -1.9 };
function kaannos(c, w, h) {
  const X = (x) => (x - KAANNOS.x0) / (KAANNOS.x1 - KAANNOS.x0) * w, Y = (y) => (KAANNOS.y1 - y) / (KAANNOS.y1 - KAANNOS.y0) * h, m = h / (KAANNOS.y1 - KAANNOS.y0), a = KAANNOS.alku;
  const viiva = (dy, lw, v) => { c.strokeStyle = v; c.lineWidth = lw * m; c.lineCap = 'butt'; c.beginPath(); c.moveTo(X(a), Y(-0.02 + dy)); c.bezierCurveTo(X(0.55), Y(-0.02 + dy), X(0.55), Y(-0.52 + dy), X(a + 0.4), Y(-0.52 + dy)); c.lineTo(X(KAANNOS.x0), Y(-0.52 + dy)); c.stroke(); };
  viiva(-0.018, 0.018, 'rgba(255,255,255,0.8)'); viiva(0, 0.022, 'rgba(105,80,142,0.85)');
  for (let i = 0; i < 7; i++) { const x = a - 0.15 - i * 0.37 + 0.06 * (hash1(i * 5) - 0.5), y = -0.66 + (i % 2) * 0.06; for (const [dx, rx] of [[0, 0.075], [0.115, 0.034]]) { c.fillStyle = 'rgba(255,255,255,0.8)'; c.beginPath(); c.ellipse(X(x + dx), Y(y - 0.014), rx * m, 0.028 * m, 0, 0, 2 * PI); c.fill(); c.fillStyle = 'rgba(96,72,132,0.85)'; c.beginPath(); c.ellipse(X(x + dx), Y(y), rx * 0.9 * m, 0.022 * m, 0, 0, 2 * PI); c.fill(); } }
}
const tyhja = (S, t, tr, kam, ura1, lisat, kuuP, otava, xp, taip) => {
  const g = geo(), px = xp ?? g.XM, y = tieY(px);
  return harjuMaailma({ k: 2, kam, ura: ura1, uraZ: 0.15, uraDy: -0.02, kuu: kuuP, otava, lisat, taipuma: taip,
    varjoMaa: y - 0.02, pisteet: [piste(px - 1.6, y + 3.2, -2.4, lin('#B9CCFF'), 1.1, 3.0)] }, t);
};
const o6C = (S, t, tr) => {
  const g = geo(), XR = PY.XR?.(), bx = XR === undefined ? g.XM + PYORA_X : XR + 0.35, y = tieY(XR ?? g.XM), mh = aika('muisto_huilu'), t23 = S.cue('aksentti_A_023').aika, t24 = S.cue('aksentti_A_024').aika;
  const sx = bx - 0.24, sy = y + 0.97, y0 = y + 2.47, T1 = Math.sqrt(2 * (y0 - sy) / 9.8), d = t - t24;
  const hei = 0.05 + (d > 0 ? 0.55 * Math.exp(-d / 1.1) * Math.sin(d * 5.6) : 0.012 * Math.sin((t - mh) * 1.3));
  const bike = pyoraNojaa(bx, 0.14, true, { y: y - 0.02, heilahdus: hei, etukier: 0.11 * smooth(mh, mh + 0.7, t) * Math.sin((t - mh) * 4.6), omavalo: 0.2 });
  // lumi: irtoaa oksalta niin, että se osuu satulaan täsmälleen iskulla, ja jää kasaksi
  const kasa = t >= t23 ? { l: 'kuva', kuva: lumiSatulalla(), x: sx, y: sy - 0.035, z: 0.10, w: 0.30, h: 0.16, sumuK: 0, omavalo: 0.25 } : null;
  const pudotus = putous(sx + 0.07, y0, sy, 0.08, t, t23 - T1, 2, { s: 11, n: 24, lev: 0.16, koko: 0.95, pol: 0.20 });
  const kam = kamera(bx + 0.02, y + 1.45, { z: lerp(-5.0, -4.85, smooth(mh, mh + 5.4, t)), sy: -0.04, aukko: 5 });
  return { maailma: tyhja(S, t, tr, kam, bx - 0.43, [XR === undefined ? [] : PY.kaatoMannyt(), bike, kasa, pudotus], [-0.42, 0.66], undefined, XR), kam };   // ura päättyy takarenkaan kosketuskohtaan
};
const o6D = (S, t, tr) => {
  const g = geo(), y = tieY(g.XM), a = aika('muisto_oboe');
  const kam = kamera(g.XM - 1.0, y + 2.6, { z: lerp(-9.6, -10.1, smooth(a, a + 4, t)), sy: 0.0 });
  const kaari6 = { l: 'kuva', kuva: kuva('harju_kaannos2', 2040, 366, kaannos), x: g.XM + (KAANNOS.x0 + KAANNOS.x1) / 2, y: y + KAANNOS.y0, z: 0.15, w: KAANNOS.x1 - KAANNOS.x0, h: KAANNOS.y1 - KAANNOS.y0, sumuK: 0 };
  return { maailma: tyhja(S, t, tr, kam, g.XM + KAANNOS.alku, [paikalla(S).esineet[0], kaari6], [-0.62, 0.70], { n: [1, 1, 1, 1, 1, 1, 1], x: valiin(g, kam), y: 0.45, w: 0.17 }, undefined, taipuma(t)), kam };
};

export const otokset = [
  { id: '2D', alku: 'A_juoksu_2', f: o2D },
  { id: '3A', alku: 'silta_patarumpu', f: o3A }, { id: '3B', alku: 'silta_aksentti', f: o3B }, { id: '3C', alku: 'silta_tyonto', f: o3C },
  { id: '3D', alku: 'torvi', f: o3D }, { id: '3E', alku: 'torvi_nousu', f: o3E }, { id: '3F', alku: 'torvi_painot', f: o3F }, { id: '3G', alku: 'pysahdys_2', f: o3G },
  { id: '6C', alku: 'muisto_huilu', f: o6C }, { id: '6D', alku: 'muisto_oboe', f: o6D },
];
