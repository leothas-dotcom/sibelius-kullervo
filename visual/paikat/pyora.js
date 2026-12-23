// paikat/pyora.js – PYÖRÄ, TÄHTISÄDETIKKU ja PIMEÄN alku: kohtaukset 4 (A–I), 5 (A–E) ja 6 (A–B). Sama harju kuin K3:ssa (harju.js: vain luku).
// Valo: sininen hetki → yö (iltaK). Varjot harju.js:n tapaan hahmon omasta kuvasta. Kohtauksen 5 ainoa lämmin valo hänen lähellään on tikku.
// Ankkuritaulukko:
//   4A isku_h: tempaisu, lumikaari → aksentti_A_007 lumi iskee männyn runkoon · 4B kaiku_torvesta: uhma → ihmetys, valo silmässä
//   4C kaiku_ylempana: juoksu kiihtyy · 4D isku_2 + aksentti_B_037/038: poljinpainallus, lumiryöppy, kuva kallistuu
//   4E aksentti_A_009/010/011: ketju nykäisee suoraksi; aksentti_A_012: ketju hyppää hampaan yli · 4F jankutus: huojunta, mutkaura; viisi_iskua: viisi polkaisua;
//   valike: ketju poikki, lumipöllähdys · 4G valike_syke: lumi laskeutuu, takapyörä hidastuu; valike_jyrina: hän näkyy · 4H valike_katko: ote;
//   aksentti_A_013 pinnat poikki, aksentti_A_014 vanne kahtia · 4I fis_huokaukset: vanne hankeen; aksentti_B_052: pyörä mäntyä vasten, käsi irtoaa
//   5A kasvu_h kolme valoa, kasvu_fis nousee polvelta · 5B aksentti_B_055 suoristuu, lumi putoaa · 5C pasuunat tikku, H_sekstolit liekki
//   5D triangeli_1 syttyy, laukka juoksu; aksentti_A_015/016 ryöpyt ja loikat, aksentti_A_017 leimahdus · 5E fermaatti tikku sammuu, liuku pysähdyksiin
//   6A lautanen_hiljaa hehku sammuu ja savu nousee, paatos_altto savu nykii, I_sellot tikku rintaa vasten · 6B huokaus_a, huokaus_b tikku taskuun,
//   nikottelu viisi painallusta (0,7 s välein), nikottelu_vastaus kaksi turhaa ja ravistus
import * as I from '../ilta.js';
import { talutus, juoksu, juoksuTikku, tikunKarki, TIKKU, PYORA_TALUTUS } from '../teot.js';
import { harjuMaailma, MANNYT, tieY, pyoraNojaa, iltaK } from './harju.js';
const { kuva, elava, M, kullervo, hengitys, piste, ASENNOT, TOIMINNOT, ILMEET, sekoita, sekoitaAsento, kavely, piirraPyora, hash1, rnd,
  aika, matka, reitti, smooth, smoother, lerp, clamp, lin, KAVELY_M, JUOKSU_M, POLJIN_M } = I;
const { lg, al, polku } = M, PI = Math.PI, F = 0.37;
const H = 1.8 / 7.5;                 // pään mitta metreinä
const HKW = 1700, HKH = 1500, HKJ = 1330, HKK = 1120;   // ilta.js:n hahmokuva
const PYORA_X = 0.35;                // nojaava pyörä mäntyä vasten (sama kuin harju.js)
const XM = () => MANNYT.pysahdys;
const KV = { rengas: '#2C2825', teras: '#A9AAA4', terasV: '#73756F', pyora: '#4D6B5E', pyoraV: '#344A41', viiva: '#2E2620' };

// ------------------------------------------------------------------ yhteiset
const kamera = (x, y, o) => ({ x, y, z: o.z, f: F, sy: o.sy ?? 0, sx: o.sx ?? 0, kall: o.kall ?? 0, kohd: o.kohd ?? -o.z, aukko: o.aukko ?? 4.5 });
const lumiVari = (k) => (k < 1.4 ? [0.58, 0.63, 0.84] : [0.40, 0.49, 0.74]);
const pallo = (x, y, z, r, vari, a, pot = 0.9) => ({ l: 'kehra', x, y, z, r, v: [...vari, a], pot, lisa: 0 });
const hengita = (suu, su, t, o = {}) => hengitys(suu, su, t, { vali: o.vali ?? 2.3, koko: o.koko ?? 0.85, k: o.k ?? 0.9, alku: o.alku ?? 0.3, vari: [0.52, 0.60, 0.82] });
const isku = (t, t0, nousu = 0.05, haip = 0.3) => (t < t0 - nousu ? 0 : t < t0 ? smooth(t0 - nousu, t0, t) : Math.exp(-(t - t0) / haip));
/** hahmo harjulla: omavalo pitää kasvot näkyvinä sinisessä yössä */
const hahmo = (nimi, tr, o) => kullervo('pyora_' + nimi, tr, { z: 0, suunta: 1, omavalo: 0.24, tuuli: -0.12, ...o });
/** hahmokuvan sisäiset koordinaatit (taakse/paalle-piirtoihin) lähikuvan tarkennuksella */
const kuvaKoord = (iso, su = 1) => { const zi = iso?.k ?? 1, pm = 1.8 / HKK / zi, X0 = iso ? HKW / 2 - iso.x / pm : HKW / 2, Y0 = iso ? HKH / 2 + iso.y / pm : HKJ, Hp = HKK * zi / 7.5; return { pm, X0, Y0, Hp, P: (ux, uy) => [X0 + su * ux * Hp, Y0 - uy * Hp] }; };
const talutusPyora = (su, vaihe, iso) => (c) => { const k = kuvaKoord(iso, su); piirraPyora(c, { x: k.X0 + su * PYORA_TALUTUS.dx * k.Hp, y: k.Y0, korkeus: 7.5 * k.Hp, suunta: su, vaihe }); };

// ---- samat maalaukset kuin harju.js:ssä (kelo, tuloura, jäljet): ne jäävät maailmaan, kun 3G:stä jatketaan
function kelo(c, w, h) {
  const R = rnd(5), y0 = h * 0.14, y1 = h * 0.97, pr = w * 0.055, ex = w * 0.93;
  c.fillStyle = lg(c, 0, y0, 0, y1, [[0, '#B5806E'], [0.3, '#80535A'], [1, '#3A2840']]); c.beginPath(); c.moveTo(w * 0.03, y0 + h * 0.10); c.quadraticCurveTo(w * 0.5, y0 - h * 0.02, ex, y0); c.lineTo(ex, y1); c.quadraticCurveTo(w * 0.5, y1 + h * 0.03, w * 0.04, y1 - h * 0.05); c.quadraticCurveTo(0, h * 0.55, w * 0.03, y0 + h * 0.10); c.fill();
  for (let i = 0; i < 46; i++) { const x = w * (0.05 + 0.8 * R()), y = y0 + (y1 - y0) * (0.12 + 0.8 * R()); c.strokeStyle = al(R() < 0.6 ? '#2E1C34' : '#D9A48C', 0.6); c.lineWidth = h * 0.018; c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + w * 0.04, y + h * 0.02, x + w * (0.05 + 0.08 * R()), y - h * 0.01); c.stroke(); }
  c.fillStyle = '#D9A98C'; c.beginPath(); c.ellipse(ex, (y0 + y1) / 2, pr, (y1 - y0) / 2, 0, 0, 2 * PI); c.fill(); c.strokeStyle = '#8E5E58'; c.lineWidth = h * 0.02; for (const k of [0.72, 0.44, 0.18]) { c.beginPath(); c.ellipse(ex, (y0 + y1) / 2, pr * k, (y1 - y0) / 2 * k, 0, 0, 2 * PI); c.stroke(); }
  c.fillStyle = lg(c, 0, 0, 0, y0 + h * 0.16, [[0, '#FFF6F4'], [1, '#DCC4DC']]); c.beginPath(); c.moveTo(w * 0.025, y0 + h * 0.16); c.bezierCurveTo(w * 0.03, y0 - h * 0.08, w * 0.14, y0 - h * 0.10, w * 0.22, y0 - h * 0.05); c.bezierCurveTo(w * 0.30, y0 - h * 0.11, w * 0.38, y0 - h * 0.01, w * 0.47, y0 + h * 0.035); c.quadraticCurveTo(w * 0.34, y0 + h * 0.12, w * 0.24, y0 + h * 0.10); c.quadraticCurveTo(w * 0.14, y0 + h * 0.20, w * 0.025, y0 + h * 0.16); c.fill();
  c.fillStyle = '#E4D6EC'; c.beginPath(); c.moveTo(0, h); c.bezierCurveTo(w * 0.10, h * 0.86, w * 0.30, h * 0.93, w * 0.48, h * 0.95); c.bezierCurveTo(w * 0.66, h * 0.90, w * 0.85, h * 0.95, w * 0.99, h); c.closePath(); c.fill();
}
const keloTaso = () => ({ l: 'kuva', kuva: kuva('harju_kelo', 700, 300, kelo), x: XM() - 1.67, y: tieY(XM()) - 0.04, z: 0.10, w: 1.12, h: 0.45, til: 0.35, jaa: true });
const uraKuva = () => kuva('pyora_ura', 200, 30, (c, w, h) => { c.fillStyle = 'rgba(255,255,255,0.6)'; c.fillRect(0, h * 0.58, w, h * 0.14); c.fillStyle = 'rgba(100,78,138,0.70)'; c.fillRect(0, h * 0.36, w, h * 0.24); });
/** pyöränura x0 → x1; mutka(x) = sivuttaisheitto (m) */
function ura(x0, x1, dy, z = 0.72, mutka = null) {
  const out = [], k = uraKuva(), pala = mutka ? 0.25 : 1;
  for (let i = Math.floor(x0 / pala); i * pala < x1; i++) { const a = Math.max(i * pala, x0), b = Math.min((i + 1) * pala, x1); if (b - a < 0.02) continue; const mx = (a + b) / 2, ya = tieY(a) + dy + (mutka ? mutka(a) : 0), yb = tieY(b) + dy + (mutka ? mutka(b) : 0), yy = (ya + yb) / 2; out.push({ l: 'kuva', kuva: k, x: mx, y: yy - 0.022, z, w: Math.hypot(b - a, yb - ya) + 0.012, h: 0.045, kier: Math.atan((yb - ya) / (b - a)), kesk: [mx, yy], sumuK: 0 }); }
  return out;
}
const jalkiKuva = () => kuva('harju_jalki', 120, 44, (c, w, h) => { c.fillStyle = 'rgba(255,255,255,0.85)'; c.beginPath(); c.ellipse(w * 0.5, h * 0.62, w * 0.46, h * 0.34, 0, 0, 2 * PI); c.fill(); c.fillStyle = 'rgba(112,86,146,0.80)'; c.beginPath(); c.ellipse(w * 0.5, h * 0.46, w * 0.42, h * 0.28, 0, 0, 2 * PI); c.fill(); });
// 3G:n talutus: mihin se jäi iskun hetkellä (sama laskenta kuin harju.js o3G)
const G3 = { x0: -0.04, v: 0.85, dy: -0.27 };
const g3 = () => { const pp = aika('pysahdys_2'), d = G3.v * clamp(aika('isku_h') - pp, 0, 7), x = XM() + G3.x0 - d; return { d, x, y: tieY(XM()) + G3.dy, kx: XM() - 1.75 - 0.12 * d }; };
const jaljet3G = () => { const g = g3(), out = []; for (let i = 0; i < 16; i++) { const jx = XM() + G3.x0 + 0.15 - i * KAVELY_M / 2; if (jx < g.x + 0.35) break; out.push({ l: 'kuva', kuva: jalkiKuva(), x: jx, y: g.y - 0.045 + (i % 2) * 0.045, z: 0.68, w: 0.24, h: 0.085, sumuK: 0 }); } return [ura(g.x - 0.71, XM() + G3.x0 + 0.36, G3.dy, 0.69), out]; };

/** maailma harjulla: k ajasta; paikalla = kelo ja 3G:n jäljet männyillä */
function harju(T, t) {
  return harjuMaailma({ k: iltaK(t), ...T, lisat: [t >= aika('valike') - 1.5 ? kaatoMannyt() : [], T.lisat] }, t);
}
/** K4I2–K6 tapahtuu kaatumispaikan vieressä (ei K3:n männyillä) */
export const XR = () => X_C() + 3.0;
const PUU = { vari: '#1C1646', valoVari: '#8C93CC', runko: '#4E2E4C' };
export const kaatoMannyt = () => [[4, XR() + PYORA_X - 0.22, 0.30, 7.4], [6, XR() + 3.6, 1.6, 6.0]].map(([sm, x, z, h]) => I.manty2(sm, x, tieY(x) - 0.04, z, h, PUU, { sumuK: 0, jaa: true }));
const otava = (x, y, w = 0.17) => ({ n: [1, 1, 1, 1, 1, 1, 1], x, y, w });
/** kolme erottuvaa valopistettä kylän kohdalla (17 km jäljellä): kamx + dx */
const kolmeValoa = (cx, dx, k = 1) => [-2.3, 0, 2.6].map((d, i) => [{ l: 'kehra', x: cx + dx + d, y: -9 + 1.9 + [0.1, 0.5, 0.2][i], z: 104.6, r: 0.34, v: [3.4 * k, 2.5 * k, 1.2 * k, k], pot: 1.0 }, { l: 'kehra', x: cx + dx + d, y: -9 + 1.9 + [0.1, 0.5, 0.2][i], z: 104.7, r: 1.2, v: [0.30 * k, 0.19 * k, 0.07 * k, 0.35 * k], pot: 2.0 }]);

// ------------------------------------------------------------------ 4A: tempaisu
const TAL_SEIS = () => { const s = talutus(0.25, { katse: 0.5 }); return { ...s, jE: [0.62, 0.28, 0], jT: [-0.62, 0.28, 0], ly: 3.82 }; };
/** männyn oksalta rysähtävä lumi: putoaa hänen ja pyörän päälle ja pölähtää hartioilla (yg = maa) */
function rysays(x, yg, t, t0) {
  const out = [], d = t - t0; if (d < -0.1 || d > 3) return out;
  for (let i = 0; i < 130; i++) { const a = hash1(i * 3 + 1) - 0.5, b = hash1(i * 5 + 2), c = hash1(i * 7 + 3), dd = d - 0.22 * c; if (dd < 0) continue; const X = x + 0.15 + a * 1.1, loppu = Math.abs(X - x) < 0.3 ? 1.55 + 0.15 * b : Math.abs(X - x - 0.25) < 0.55 ? 0.8 + 0.25 * b : 0.02, Y = yg + 4.4 + 0.5 * b - 6.5 * dd * dd;
    if (Y > yg + loppu) out.push(pallo(X, Y, i % 4 ? 0.1 + 0.1 * b : -0.12, 0.025 + 0.05 * c * c, lumiVari(1.3), 0.95, 0.7)); }
  out.push(I.pollahdys(x, yg + 1.55, 0.12, t, t0 + 0.68, 0.45, { n: 46, siemen: 71, vari: lumiVari(1.5), kesto: 1.4, yla: 0.6 }), I.pollahdys(x + 0.35, yg + 0.9, 0.12, t, t0 + 0.75, 0.35, { n: 26, siemen: 72, vari: lumiVari(1.5), kesto: 1.2, yla: 0.4 }));
  return out;
}
const tRys = () => aika('isku_h') + 0.15;
/** pudonnut lumi pöllähtää maasta ylös pilveksi (1,3 s) ja laskeutuu (2,6 s) hänen hartioilleen ja ympärilleen */
function nousupilvi(x, y, t, t0) {
  const d = t - t0, out = []; if (d < 0 || d > 4.6) return out;
  const nous = 1 - (1 - clamp(d / 1.3, 0, 1)) ** 2.4;
  for (let i = 0; i < 240; i++) { const a = hash1(i * 3 + 11) + hash1(i * 19 + 2) - 1, b = hash1(i * 5 + 12), c = hash1(i * 7 + 13), e = hash1(i * 23 + 14), harteille = i % 3 === 0;
    const dn = Math.max(0, d - 0.35 * e), nu = 1 - (1 - clamp(dn / 1.1, 0, 1)) ** 2.4;
    const x0 = x + 0.2 + a * 0.8, huippuX = x + 0.1 + a * 1.25 + 0.2 * (e - 0.5), huippuY = y + 0.7 + 1.9 * b * (1 - 0.45 * Math.abs(a)), loppuX = harteille ? x - 0.04 + (c - 0.5) * 0.36 : huippuX + 0.25 * a, loppuY = harteille ? y + 1.42 + 0.06 * e : y + 0.03;
    const q = smooth(0, 1, clamp((d - 1.35 - 0.6 * c) / (1.3 + 0.8 * b), 0, 1)), X = lerp(lerp(x0, huippuX, nu), loppuX, q), Y = lerp(lerp(y + 0.05 + 0.3 * c, huippuY, nu), loppuY, q * q);
    out.push(pallo(X, Y, harteille || i % 2 ? -0.12 : 0.1, (0.010 + 0.034 * c * c) * (1 - 0.3 * q), [0.74, 0.80, 1.0], 0.97 * smooth(0, 0.15, dn) * (harteille ? 1 - smooth(0.92, 1, q) : 1 - smooth(3.0, 3.8, d)), 0.7)); }
  for (let i = 0; i < 16; i++) { const a = hash1(i * 13 + 5) - 0.5, b = hash1(i * 17 + 6);
    out.push({ l: 'kehra', x: x + 0.15 + a * 2.0 * (0.4 + 0.6 * nous), y: y + 0.2 + (0.5 + 1.4 * b) * nous - 0.5 * smooth(1.3, 3.6, d), z: 0.2 + 0.004 * i, r: 0.28 + 0.28 * b, ry: 0.2 + 0.2 * b, v: [0.62, 0.68, 0.92, 0.75 * smooth(0, 0.25, d) * (1 - smooth(1.5, 3.4, d))], pot: 1.2, lisa: 0 }); }
  return out;
}
const o4A = (S, t, tr) => {
  const ti = aika('isku_h'), tn = aika('viulut_syoksy'), tos = S.cue('aksentti_A_007').aika, th = tRys() + 0.7, g = g3(), ka = tr >= ti + 0.14;
  // ennen iskua sama talutus kuin 3G:ssä; iskulla painuu ja riuhtaisee, käännös tapahtuu pöllähdyksen takana
  let a, su = -1, x = g.x, vaihe = 0.2 - g.d / 5.6;
  if (!ka) {
    a = talutus((g.d - G3.v * (ti - Math.min(tr, ti)) + 0.3) / KAVELY_M, { katse: -1 }); a.s1 += 7; a.s2 += 10; a.paa += 14; a.kaula += 6; a.ilme = { ...ILMEET.tyhja, katseY: 0.6, luomiAukko: 0.3 };
    const n = smoother(ti - 0.30, ti + 0.12, tr); if (n > 0) { a = { ...a, ly: a.ly - 0.75 * n, s1: a.s1 + 14 * n, s2: a.s2 + 16 * n }; a.ilme = sekoita(a.ilme, ILMEET.uhma, n); }
  } else {
    su = 1;
    const alas = 1 - smoother(ti + 0.14, ti + 0.85, tr), nyk = isku(tr, tos, 0.1, 0.4);
    const s = TAL_SEIS(), hen = Math.sin((tr - ti) * 4.2) * (1 - 0.5 * smooth(ti + 2, ti + 5, tr));
    a = { ...s, ly: s.ly - 0.55 * alas - 0.05 * nyk, s1: s.s1 + 13 * alas + 2.2 * hen + 3 * nyk, s2: s.s2 + 16 * alas + 3.2 * hen + 4 * nyk, paa: s.paa - 4 - 5 * smooth(ti + 1.5, ti + 3.5, tr) };
    a.ilme = sekoita(ILMEET.uhma, { ...ILMEET.paatos, suuAukko: 0.22 + 0.12 * Math.max(0, hen), leukaAlas: 0.15, katseY: -0.1 }, smoother(ti + 0.6, ti + 2.2, tr));
  }
  const y = g.y, p = hahmo('a', tr, { x, y: y - 0.012, z: -0.05, asento: a, suunta: su, taakse: talutusPyora(su, vaihe), kuura: 0.3 * smooth(th - 0.05, th + 0.25, tr) + 0.7 * smooth(tn + 1.8, tn + 3.8, tr), lamppu: 0.001 });
  const lah = smoother(ti + 0.3, tn + 1.2, t);
  const kam = kamera(lerp(g.kx, g.x + 0.55, lah) + 0.2 * smoother(ti, ti + 4.5, t), tieY(XM()) + lerp(2.3, 1.45, lah), { z: lerp(-10.6, -5.6, lah), sy: -0.08 });
  return { maailma: harju({ kam, kull: p.tasot, varjoMaa: y - 0.02, otava: otava(0.42 - 0.02 * smoother(ti, ti + 4.5, t), 0.62),
    lisat: [keloTaso(), ka ? [] : jaljet3G(), rysays(g.x, y, t, tRys()), nousupilvi(g.x, y, t, tn), ka ? lumiharteilla(p, su, smooth(tn + 2.0, tn + 3.8, tr)) : [], I.pollahdys(g.x + 0.05, y - 0.02, 0.15, t, ti, 1.25, { n: 60, siemen: 6, vari: lumiVari(1.3), kesto: 2.0, yla: 1.5 }),
      hengita(p.suu, su, t, { vali: 1.25, koko: 1.1, alku: ti + 0.5 })] }, t), kam };
};

/** molemmat kädet samassa kahvassa (kaukokäsi jää lähikäden taakse) */
function yksiOte(a) { if (a.ikE) { a.ikT = [...a.ikE]; a.kT = a.kE; a.kmT = a.kmE; a.kPeiliT = a.kPeiliE; a.kKiertoT = a.kKiertoE; } return a; }
/** hartioille kertynyt lumi: peittävät kinokset olkapäillä, repun päällä ja päälaella (q 0..1 = määrä) */
function lumiharteilla(p, su, q) { const out = []; if (q < 0.02) return out; const [sx, sy] = p.suu, [ox, oy] = p.otsa;
  for (let i = 0; i < 26; i++) { const u = i / 25, a = hash1(i * 3 + 61); out.push({ l: 'kehra', x: sx - su * (0.02 + 0.24 * u), y: sy - 0.085 - 0.05 * u * u + 0.012 * a, z: -0.14, r: (0.022 + 0.014 * a) * (0.4 + 0.6 * q), ry: (0.012 + 0.010 * a) * (0.4 + 0.6 * q), v: [0.80, 0.86, 1.0, smooth(0, 0.6, q - 0.3 * a)], pot: 0.45, lisa: 0 }); }
  return out;
}
/** hartioilta valuva lumi */
function hartialumi(x, y, t, t0, kesto = 3.2) { const out = []; for (let i = 0; i < 34; i++) { const d = t - t0 - kesto * hash1(i * 3 + 4); if (d < 0 || d > 0.6) continue; out.push(pallo(x + (hash1(i * 5) - 0.5) * 0.3 - 0.08 * d, y - 0.1 * hash1(i * 7) - 2.4 * d * d, -0.05, 0.006 + 0.008 * hash1(i * 9), [0.75, 0.80, 1.0], 0.9 * (1 - d / 0.6), 0.8)); } return out; }

// ------------------------------------------------------------------ 4B: kasvot, valo silmässä
const o4B = (S, t, tr) => {
  const t0 = aika('kaiku_torvesta'), g = g3(), s = TAL_SEIS(), m = smoother(t0 + 0.9, t0 + 2.6, tr);
  const hen = Math.sin((tr - t0) * 2.9);
  const a = { ...s, s1: s.s1 + 1.2 * hen, s2: s.s2 + 1.8 * hen, paa: s.paa - 9 + 4 * (1 - m), kaanto: 0.6 };
  a.ilme = sekoita({ ...ILMEET.uhma, suuAukko: 0.2, katseY: -0.1 }, { ...ILMEET.ihmetys, suuAukko: 0.16, katseY: -0.15, luomiAukko: 0.85 }, m);
  const iso = { k: 2.0, x: 0.22, y: 1.33 };
  yksiOte(a);
  const p = hahmo('b', tr, { x: g.x, y: g.y - 0.012, asento: a, iso, kuura: 1, lamppu: 0.001, taakse: talutusPyora(1, 0.2 - g.d / 5.6, iso), omavalo: 0.20 });
  const u = smooth(t0, t0 + 4.9, t), d = lerp(1.62, 1.42, u);
  const kam = kamera(g.x + 0.34, g.y + 1.43, { z: -d, sy: -0.02, aukko: 9 });
  // silmä: rigin otsapisteen alapuolella
  const e = [lerp(p.suu[0], p.otsa[0], 0.62) - 0.012, lerp(p.suu[1], p.otsa[1], 0.62) - 0.004];
  const q = 0.85 - 0.55 * Math.cos(2 * PI * (tr - t0) / 2.4);   // valopiste kirkastuu ja himmenee hitaasti
  const d0 = 105 - kam.z, bx = kam.x + 0.50 * (16 / 9) * F * d0, by = -9 + 1.9, valot = [];
  [[-0.055, 0.0, 1.0], [0.0, 0.018, 1.15], [0.062, 0.004, 0.85]].forEach(([dx, dy, k], i) => valot.push({ l: 'kehra', x: bx + dx * (16 / 9) * F * d0, y: by + dy * F * d0, z: 104.8 - i * 0.01, r: 0.022 * F * d0 * k, v: [1.9 * q, 1.3 * q, 0.55 * q, 0.6 * q], pot: 0.3 }));
  const kiilto = [{ l: 'kehra', x: e[0], y: e[1], z: -0.012, r: 0.014, v: [0.5 * q, 0.34 * q, 0.10 * q, 0.35 * q], pot: 2.0 }];
  return { maailma: harju({ kam, kylaX: bx - kam.x, valot: 0.35, kull: p.tasot, varjoMaa: g.y - 0.02, lisat: [valot, kiilto, lumiharteilla(p, 1, 1), hartialumi(g.x - 0.12, g.y + 1.45, t, t0 + 0.1), hengita(p.suu, 1, t, { vali: 1.5, koko: 0.75, k: 1.0, alku: t0 + 0.2 })],
    pisteet: [piste(g.x + 0.9, g.y + 1.6, -0.7, lin('#FFC27A'), 0.20 * q, 0.6)] }, t), kam };
};

// ------------------------------------------------------------------ 4C: juoksu pyörän kanssa
let MC = null; const kulkuC = () => (MC ||= (() => { const a = aika('kaiku_ylempana'); return matka([[a - 0.4, 0], [a + 0.1, 0], [a + 1.0, 1.05], [a + 3.0, 1.2], [aika('isku_2') + 0.3, 1.2]], g3().x); })());
const o4C = (S, t, tr) => {
  const m = kulkuC(), x = m.x(t), xr = m.x(tr), v = m.v(tr), t0 = aika('kaiku_ylempana'), dist = xr - g3().x;
  const j = 0, k = smooth(0.0, 0.7, v);
  let a = sekoitaAsento(TAL_SEIS(), talutus(dist / KAVELY_M, { katse: 0.4 }), k);
  if (j > 0) { const r = juoksu(dist / JUOKSU_M); a = sekoitaAsento(a, { ...a, ly: r.ly - 0.12, jE: r.jE, jT: r.jT, s1: r.s1 + 9, s2: r.s2 + 12 }, j); }
  a.ilme = sekoita({ ...ILMEET.ihmetys, suuAukko: 0.1 }, { ...ILMEET.paatos, suuAukko: 0.2, katseY: -0.15, kulmaKurtistus: 0.2 }, smoother(t0, t0 + 1.2, tr));
  a.paa -= 4 * smooth(t0 + 0.2, t0 + 1.2, tr);
  const y = lerp(g3().y, tieY(x) - 0.22, smooth(t0 + 0.3, t0 + 3, t));
  yksiOte(a);
  const p = hahmo('c', tr, { x, y: y - 0.012, asento: a, taakse: talutusPyora(1, 0.2 - g3().d / 5.6 + dist / 5.6), tuuli: -clamp(v / 6, 0.1, 1), kuura: 1, lamppu: 0.001 });
  const kx = x + lerp(2.3, 1.0, smooth(t0, t0 + 5.6, t));
  const kam = kamera(kx, tieY(XM()) + 1.75, { z: lerp(-8.2, -6.6, smooth(t0, t0 + 5.6, t)), sy: -0.08 });
  return { maailma: harju({ kam, kull: p.tasot, varjoMaa: y - 0.02, lisat: [keloTaso(), jaljet3G(), ura(g3().x + 0.6, x - 0.4, G3.dy - 0.02, 0.66), lumiJaljessa(t, m, -0.45, 1.2, () => y), lumiharteilla(p, 1, 1 - smooth(t0 + 3, aika('isku_2'), tr) * 0.5),
    hengita(p.suu, 1, t, { vali: 0.95, koko: 0.8, alku: t0 })] }, t), kam };
};
/** renkaan / saappaan lumipöly: hiukkaset lähtevät kosketuskohdasta hetkellä te */
function lumiJaljessa(t, m, dx, kynnys, maa, o = {}) {
  const out = [], dt = 1 / 90;
  for (let n = Math.floor(t / dt), j = 0; j < 80; j++) { const te = (n - j) * dt, d = t - te, v = m.v(te), q = clamp((v - kynnys) / 6, 0, 1) * (o.q ?? 1); if (hash1((n - j) * 3 + 1) > q * 1.1) continue; const a = hash1((n - j) * 5 + 2), b = hash1((n - j) * 7 + 3), elo = 0.30 + 0.45 * b; if (d > elo) continue;
    const x = m.x(te) + dx + d * v * (0.45 + 0.35 * a), yy = maa(x) + 0.02 + (0.7 + 2.0 * a) * q * d * (o.yla ?? 1) - 3.4 * d * d; if (yy < maa(x) - 0.05) continue; out.push(pallo(x, yy, -0.02, (0.014 + 0.028 * b + 0.05 * d) * (o.koko ?? 1), lumiVari(1.4), 0.85 * (1 - d / elo))); }
  return out;
}

// ------------------------------------------------------------------ 4D–4F: alamäki. Yksi matka koko laskulle
const X_D = () => XM() + 58;
let MD = null; const kulkuD = () => (MD ||= matka([[aika('isku_2') - 1, 7.6], [aika('isku_2') + 2.6, 9.4], [aika('jankutus'), 9.2], [aika('valike'), 7.6], [aika('valike') + 0.75, 0]], X_D()));
/** polkimien vaihe: painallus (vaihe .25 lähijalka, .75 kaukojalka) osuu iskuihin */
function poljinAvaimet(S) {
  const A = (n) => S.cue(n).aika, v = aika('vastaiskut');
  // jokainen rivi = jalka runnoo polkimen alas: ensimmäinen isku, kahdeksan vastaiskua (1,4 s välein) ja välien kovat polkaisut
  const osumat = [aika('isku_2'), v, v + 1.4, A('aksentti_A_009'), A('aksentti_A_010'), A('aksentti_A_011'), v + 4.2, A('aksentti_A_012'), v + 7.0, v + 8.4, aika('viisi_iskua') + 0.8, v + 9.8];
  return [[aika('isku_2') - 1, -0.6], ...osumat.map((t, i) => [t, 0.25 + 0.5 * i]), [aika('valike'), 6.2]];
}
const poljin = (S, t) => { const P = poljinAvaimet(S); let i = 0; while (i < P.length - 2 && t >= P[i + 1][0]) i++; const [a, u] = P[i], [b, v] = P[i + 1]; return u + (v - u) * Math.pow(clamp((t - a) / (b - a), 0, 1), 1.5); };
/** polkaisujen nytkähdys ja takapyörästä lentävä lumi */
const polkaisut = (S) => poljinAvaimet(S).slice(1, -1).map((p) => p[0]);
const nytky = (S, tr) => polkaisut(S).reduce((s, ti) => s + isku(tr, ti, 0.1, 0.22), 0);
const takalumi = (S, m, t) => polkaisut(S).map((ti, k) => { const d = t - ti, out = []; if (d < 0 || d > 0.9) return out; const x = m.x(t) - 0.43, yg = tieY(x);
  out.push(I.pollahdys(x - 0.35 - 1.4 * d, yg + 0.05, -0.15, t, ti, 0.6, { n: 40, siemen: 11 + k, vari: [0.80, 0.86, 1.0], k: 1.3, kesto: 0.9, vx: -1.2, yla: 1.4 }));
  for (let i = 0; i < 60; i++) { const a = hash1(i * 3 + 7 * k), b = hash1(i * 5 + k + 1), Y = yg + 0.03 + (1.2 + 2.8 * b) * d - 5.2 * d * d; if (Y < yg - 0.02) continue; out.push(pallo(x - 0.08 - (0.6 + 3.2 * a) * d, Y, -0.2, 0.010 + 0.026 * a * b, [0.82, 0.88, 1.05], 0.97 * (1 - d / 0.9), 0.6)); }
  return out; });
/** polkija alamäessä: lean = lisäkumara */
function polkija(S, tr, o = {}) {
  const ph = poljin(S, tr), a = TOIMINNOT.pyoraily(((ph % 1) + 1) % 1);
  const paino = Math.sin(2 * PI * ph);
  a.s1 += 13 + 4 * Math.abs(paino) + (o.s ?? 0); a.s2 += 17 + 5 * Math.abs(paino) + (o.s ?? 0) * 1.3; a.paa -= 16 + (o.s ?? 0) * 0.6; a.kaula -= 4; a.lx += 0.22; a.ly += 0.10 * paino;
  yksiOte(a);
  a.ilme = o.ilme ?? { ...ILMEET.uhma, suuAukko: 0.16, katseY: -0.1 };
  return { a, ph };
}
// etuala: lumiset katajapensaat tien etureunassa, vilahtavat ohi (vauhti)
function kataja(c, w, h) {
  const R = rnd(7);
  c.lineCap = 'round';
  for (let i = 0; i < 22; i++) { const u = R() * 2 - 1, x = w * (0.5 + 0.30 * u), top = h * (0.10 + 0.35 * u * u + 0.2 * R()); c.strokeStyle = '#3A2A50'; c.lineWidth = w * 0.010; c.beginPath(); c.moveTo(w * (0.5 + 0.2 * u), h * 0.8); c.quadraticCurveTo(x, (h + top) / 2, x + u * w * 0.12, top); c.stroke(); }
  c.fillStyle = lg(c, 0, h * 0.45, 0, h, [[0, '#D8D0EC'], [1, '#8E7EB0']]); c.beginPath(); c.moveTo(0, h); c.bezierCurveTo(w * 0.10, h * 0.62, w * 0.28, h * 0.66, w * 0.38, h * 0.52); c.bezierCurveTo(w * 0.52, h * 0.34, w * 0.68, h * 0.55, w * 0.74, h * 0.62); c.bezierCurveTo(w * 0.88, h * 0.62, w * 0.96, h * 0.80, w, h); c.closePath(); c.fill();
}
function vilahdukset(cx, kam, maa, vali = 8.5) {
  const out = [], d = -kam.z - 1.6, puoli = F * (16 / 9) * d + 2;
  for (let i = Math.floor((cx - puoli) / vali); i <= Math.floor((cx + puoli) / vali); i++) { const x = i * vali + (hash1(i * 7 + 2) - 0.5) * vali * 0.5, s = 0.75 + 0.5 * hash1(i * 11);
    const yBot = kam.y - F * d * (1.28 + 0.1 * hash1(i * 3));
    out.push({ l: 'kuva', kuva: kuva('pyora_kataja', 500, 400, kataja), x, y: yBot - (x - cx) * Math.tan(kam.kall || 0) * 0, z: kam.z + d, w: 0.75 * s, h: 0.62 * s, til: 0.3, sumuK: 0, savy: [0.75, 0.72, 0.85] }); }
  return out;
}
const kalte = (x) => Math.atan((tieY(x + 0.5) - tieY(x - 0.5)) / 1.0);   // tien kaltevuus: vain pyörä ja hän kallistuvat
const alamaki = (nimi, S, t, tr, kam) => {
  const m = kulkuD(), x = m.x(t), y = tieY(x) - 0.02, nyk = nytky(S, tr);
  const { a, ph } = polkija(S, tr, { s: 4 * nyk });
  const p = hahmo(nimi, tr, { x, y: y - 0.012 - 0.015 * nyk, asento: a, tuuli: -1, kier: kalte(x) + 0.025 * nyk, kesk: [x, y], lamppu: 0.001 });
  return { maailma: harju({ kam, ura: x - 0.43, kull: p.tasot, varjoMaa: y, otava: otava(0.34, 0.74, 0.15), lisat: [kolmeValoa(x, 27, 0.6), lumiJaljessa(t, m, -0.45, 1.5, tieY), takalumi(S, m, t), hengita(p.suu, -1, t, { vali: 0.75, koko: 0.7 }), vilahdukset(x, kam)], valot: 0.3, kylaX: 27 + (x - kam.x) }, t), kam };
};
const o4D = (S, t, tr) => {
  const x = kulkuD().x(t), y = tieY(x) - 0.02, t0 = aika('isku_2'), u = smooth(t0, t0 + 3, t);
  return alamaki('d', S, t, tr, kamera(x + lerp(0.55, 0.85, u), y + 1.12, { z: lerp(-4.6, -4.2, u), sy: -0.02, aukko: 4 }));
};
// ------------------------------------------------------------------ 4E: sama sivukuva lähempää
const o4E = (S, t, tr) => {
  const x = kulkuD().x(t), y = tieY(x) - 0.02, u = smooth(aika('kolme_aksenttia'), aika('jankutus'), t);
  return alamaki('e', S, t, tr, kamera(x + lerp(0.15, 0.3, u), y + 0.92, { z: lerp(-3.2, -3.0, u), sy: -0.03, aukko: 5 }));
};

// ------------------------------------------------------------------ 4F: huojunta, ketju poikki, kaatuminen lumen taakse
const huojunta = (t) => { const j = aika('jankutus'), v = aika('viisi_iskua'); return (0.012 + 0.020 * smooth(j, v, t) + 0.085 * smooth(v, aika('valike'), t)) * smooth(j - 0.2, j + 0.4, t) * Math.sin((t - v) * PI / 0.44 + PI / 2); };
const o4F = (S, t, tr) => {
  const m = kulkuD(), x = m.x(t), y = tieY(x) - 0.02, j = aika('jankutus'), v = aika('viisi_iskua'), tk = aika('valike'), tp = tk + 0.75, tm = tp + 0.45;
  const vas = nytky(S, tr) * smooth(j, v, tr), cx = X_C(), cy = tieY(cx) - 0.04;
  const poikki = smooth(tk, tk + 0.14, tr);
  const { a } = polkija(S, tr, { s: 5 * vas, ilme: sekoita({ ...ILMEET.uhma, suuAukko: 0.08, leukaAlas: 0, katseY: -0.1 }, { ...ILMEET.ihmetys, suuAukko: 0.6, leukaAlas: 0.3, luomiAukko: 0.95 }, poikki) });
  a.paa += 10 * smooth(v, v + 0.4, tr);
  a.jE = [a.jE[0] + 0.25 * poikki, lerp(a.jE[1], 0.3, poikki), lerp(a.jE[2], -25, poikki)];   // jalka putoaa tyhjään
  a.s1 += 10 * poikki; a.s2 += 12 * poikki; a.lx += 0.2 * poikki;
  const kier = kalte(x) + huojunta(tr) * (1 - smooth(tk, tk + 0.2, tr));
  let p, suu = -1;
  if (tr < tp) p = hahmo('f', tr, { x, y: y - 0.012 - 0.1 * isku(tr, tk, 0.02, 0.2), asento: a, tuuli: -1, kier, kesk: [x, y], lamppu: 0.001, avain: 'f' });
  else if (tr < tm) {   // horjahtaa tangon yli eteen ja sivulle pehmeään lumeen; lumipöllähdys peittää
    const u = smooth(tp, tm, tr), hx = lerp(cx + 0.45, cx + HX4, u), hy = cy - 0.10;
    const b = sekoitaAsento({ ...ASENNOT.seisoo, istuinLaji: 'ei', ly: 2.7, s1: 34, s2: 48, paa: -4, kaula: 10, kaanto: 0.6, jE: [0.9, 0.3, 0], jT: [-0.8, 0.9, 40], vE: [70, 30, 0], vT: [90, 25, 0] }, LEPO(), smooth(0.45, 1, u));
    b.istuinLaji = 'ei'; b.ilme = { ...ILMEET.ihmetys, suuAukko: 0.6, leukaAlas: 0.3, luomiAukko: 0.95 };
    p = hahmo('fk', tr, { x: hx, y: hy, z: -0.08, asento: b, kier: -0.35 * Math.sin(PI * u), kesk: [hx, hy], lamppu: 0.001, kuura: 0.5 * u }); suu = 1;
  } else p = hahmo('g', tr, { x: cx + HX4, y: cy - 0.10, z: -0.06, asento: LEPO(), suunta: -1, kuura: 0.9, lamppu: 0.001 });
  const u = smooth(j, tk, t), kx = lerp(x + 0.45, cx + 0.65, smoother(tk - 0.1, tp + 0.2, t));
  const kam = kamera(kx, tieY(kx) + 1.02, { z: lerp(-3.9, -3.45, u) - 0.5 * smoother(tk, tk + 1.3, t), sy: -0.02, aukko: 4 });
  const mutka = (xx) => huojunta(j + (xx - m.x(j)) / 8.4 * 1.0) * 2.8;
  const ketjuPala = tr > tk ? [{ l: 'kuva', kuva: kuva('pyora_ketjupala', 400, 80, (c, w, h) => { const P = (a, b) => [20 + a * 300, h / 2 - b * 300]; piirraKetjuPala(c, P, [[0, 0], [0.3, 0.08], [0.7, -0.05], [1.15, 0.02]], 300); }), x: m.x(tk) - 0.2 - 1.3 * (t - tk), y: Math.max(tieY(x) - 0.05, tieY(x) + 0.25 + 2.6 * (t - tk) - 4.9 * (t - tk) ** 2), z: -0.3, w: 0.40, h: 0.08, kier: 7 * Math.min(t - tk, 0.6), kesk: [m.x(tk) - 0.2 - 1.3 * (t - tk), Math.max(tieY(x) - 0.01, tieY(x) + 0.29 + 2.6 * (t - tk) - 4.9 * (t - tk) ** 2)] }] : [];
  const uppo = smooth(tp - 0.15, tp + 0.4, tr);
  const lumet = [I.pollahdys(cx + ETU + 0.2, cy + 0.2, -0.02, t, tp, 0.7, { n: 70, siemen: 8, vari: lumiVari(1.5), kesto: 1.4, yla: 1.2 }), I.pollahdys(cx + HX4, cy + 0.05, 0.12, t, tm - 0.04, 0.95, { n: 90, siemen: 18, vari: lumiVari(1.5), kesto: 1.8, yla: 1.3 }),
    peittoPilvi(cx + HX4 - 0.15, cy, t, tp - 0.05), hyppylumi(cx + HX4, cy + 0.1, t, tm - 0.04), tr >= tm ? kinosEteen(cx, cy) : []];
  return { maailma: harju({ kam, ura: x - 0.43 - 4, kull: p.tasot, varjoMaa: y, otava: otava(0.40, 0.74, 0.15), lisat: [ura(kx - 5, Math.min(x - 0.43, kx + 5), -0.02, 0.72, (xx) => (xx > m.x(j) ? mutka(xx) : 0)), lumiJaljessa(t, m, -0.45, 1.5, tieY), takalumi(S, m, t), ketjuPala,
    tr >= tp ? pystyssa(cx, cy, TILT * smooth(tp, tp + 0.45, tr), 0.06 * uppo) : [], kinosTaka(cx, cy, 0.34), tr >= tp ? kinosPera(cx, cy) : [], kinosEtu(cx, cy, 1), lumet, hengita(p.suu, suu, t, { vali: 0.7, koko: 0.7 }), t < tk + 0.2 ? vilahdukset(kx, kam) : []], valot: 0.3, kylaX: 30 }, t), kam };
};
function piirraKetjuPala(c, P, pts, mk) {
  c.lineCap = 'round';
  for (let i = 0; i + 1 < pts.length; i++) for (let j = 0; j < 4; j++) { const a = P(lerp(pts[i][0], pts[i + 1][0], j / 4), lerp(pts[i][1], pts[i + 1][1], j / 4)), b = P(lerp(pts[i][0], pts[i + 1][0], (j + 0.85) / 4), lerp(pts[i][1], pts[i + 1][1], (j + 0.85) / 4)); c.strokeStyle = '#14141C'; c.lineWidth = 0.075 * mk; c.beginPath(); c.moveTo(...a); c.lineTo(...b); c.stroke(); c.strokeStyle = j % 2 ? '#8E93A8' : '#C4C9DA'; c.lineWidth = 0.032 * mk; c.beginPath(); c.moveTo(...a); c.lineTo(...b); c.stroke(); }
}
/** kaatumisen peittävä lumipöllähdys: tiheä, hahmon edessä, hälvenee noin sekunnissa */
function peittoPilvi(x, y, t, t0) {
  const out = [], d = t - t0; if (d < 0 || d > 1.5) return out;
  const nous = 1 - Math.exp(-d / 0.14), k = smooth(0, 0.12, d) * (1 - smooth(0.6, 1.45, d));
  for (let i = 0; i < 90; i++) { const a = hash1(i * 41 + 7) - 0.5, b = hash1(i * 67 + 3), c = hash1(i * 29 + 5), r = 0.05 + 0.15 * c * c;
    out.push({ l: 'kehra', x: x + a * 1.5 * (0.35 + 0.65 * nous) - 0.06 * d, y: y + 0.08 + b * (0.95 - 0.8 * Math.abs(a)) * nous - 0.12 * d * d, z: -0.25 - 0.001 * i, r: r * (0.8 + 0.5 * d), ry: r * (0.65 + 0.4 * d), v: [0.70 + 0.14 * c, 0.76 + 0.13 * c, 0.98, k], pot: 0.6, lisa: 0 }); }
  return out;
}
// ------------------------------------------------------------------ 4G–4I: kaatumapaikka
const X_C = () => kulkuD().x(aika('valike') + 0.75);
/** hänen paikkansa lumessa: eturenkaan oikealla puolella */
const HX4 = 0.93, TILT = 0.14, UPPO = 0.10;
const ETU = 2.64 * H;   // etunavan paikka pyörän keskeltä
/** rikkinäinen pyörä (sama mitta kuin harju.js:n nojaava): vanne 0..3 (mutkalla → taittunut), kulma = takapyörän asento */
const PK = { w: 1400, h: 900, ox: 600, oy: 860, u: 1120 / 7.5, pm: 1.8 / 1120 };
function piirraRikki(c, vanne, kulma) {
  const u = PK.u, P = (x, y) => [PK.ox + x * u, PK.oy - y * u], m = 0.3 + 0.7 * vanne / 3;
  piirraPyora(c, { x: PK.ox, y: PK.oy, korkeus: 1120, suunta: 1, vaihe: 0.2 + kulma / (2 * PI * 2.6), kampi: 0.2 });
  c.save(); c.globalCompositeOperation = 'destination-out'; c.beginPath(); c.arc(...P(2.64, 1.42), 1.56 * u, 0, 2 * PI); c.fill(); c.restore();
  const viiva = (ps, lw, v) => { c.strokeStyle = v; c.lineWidth = lw * u; c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath(); ps.forEach((p, i) => (i ? c.lineTo(...P(...p)) : c.moveTo(...P(...p)))); c.stroke(); };
  const napa = [2.64, 1.42], keha = [[270, 1.38], [305, 1.20], [342, 1.10], [8, 0.34], [34, 1.18], [75, 1.40], [120, 1.42], [160, 1.22], [200, 1.36], [235, 1.30]].map(([k, r]) => { const rr = lerp(1.42, r, m); return [napa[0] + rr * Math.cos(k * PI / 180), napa[1] + rr * Math.sin(k * PI / 180)]; });
  const n = keha.length, mid = (i) => P((keha[i][0] + keha[(i + 1) % n][0]) / 2, (keha[i][1] + keha[(i + 1) % n][1]) / 2);
  const rengas = (lw, v) => { c.strokeStyle = v; c.lineWidth = lw * u; c.lineJoin = 'round'; c.beginPath(); c.moveTo(...mid(n - 1)); for (let i = 0; i < n; i++) c.quadraticCurveTo(...P(...keha[i]), ...mid(i)); c.closePath(); c.stroke(); };
  const poikki = [[], [3], [3, 7], [3, 7, 1]][Math.round(vanne)];
  keha.forEach((p, i) => { if (!poikki.includes(i)) viiva([napa, p], 0.022, '#9AA3BC'); });
  if (vanne >= 1) viiva([napa, [3.05, 1.75], [3.0, 2.0]], 0.022, '#9AA3BC');
  if (vanne >= 2) viiva([napa, [2.3, 0.85], [2.45, 0.6]], 0.022, '#9AA3BC');
  rengas(0.24, '#14151F'); rengas(0.075, '#B9C2D8');
  viiva([[2.18, 3.35], [2.42, 2.50], napa], 0.15, '#344A41'); viiva([[2.18, 3.35], [2.42, 2.50], napa], 0.07, '#4D6B5E');
  // takapyörän lumipaakut ja heijastin: näyttävät, milloin pyörä naksahtaa eteenpäin
  for (const [da, r, v] of [[0, 0.12, '#F4F7FF'], [2.3, 0.08, '#E4EAFF'], [4.1, 0.10, '#F4F7FF']]) { const k = 1.9 - kulma + da; c.fillStyle = v; c.beginPath(); c.arc(...P(-1.78 + 1.36 * Math.cos(k), 1.42 + 1.36 * Math.sin(k)), r * u, 0, 2 * PI); c.fill(); }
  c.fillStyle = '#FFC862'; c.beginPath(); const hk = 0.6 - kulma; c.ellipse(...P(-1.78 + 0.85 * Math.cos(hk), 1.42 + 0.85 * Math.sin(hk)), 0.16 * u, 0.09 * u, -hk, 0, 2 * PI); c.fill();
}
/** pyörä pystyssä kinoksessa: th = takapyörän nousu (rad, etupyörän alareunan ympäri), uppo = renkaiden alaosa hangessa (m) */
function pystyssa(bx, yg, th, uppo, vanne = 0, kulma = 0) {
  const y = yg - 0.02 - uppo, v = Math.round(vanne * 2) / 2, k = Math.round(kulma * 30) / 30;
  return { l: 'kuva', kuva: kuva('pyora_rikki_' + v + '_' + k, PK.w, PK.h, (c) => piirraRikki(c, v, k)), x: bx + (PK.w / 2 - PK.ox) * PK.pm, y: y - (PK.h - PK.oy) * PK.pm, z: 0, w: PK.w * PK.pm, h: PK.h * PK.pm, jaa: true, omavalo: 0.3, sumuK: 0, kier: -th, kesk: [bx + ETU, y] };
}
/** ohjaustangon kahva maailmassa, kun pyörä on kallellaan th */
const kahva = (bx, yg, th, uppo) => { const y = yg - 0.02 - uppo, dx = 0.30 - ETU, dy = 1.13; return [bx + ETU + dx * Math.cos(th) + dy * Math.sin(th), y - dx * Math.sin(th) + dy * Math.cos(th)]; };
const kinos = (x, y, z, w0, h, s = 1, w = w0 * 1.55) => ({ l: 'kuva', kuva: kuva('pyora_kinos_v' + s, 700, 260, (c, cw, ch) => { const R = rnd(s * 9); c.filter = 'blur(3px)'; c.fillStyle = lg(c, 0, 0, 0, ch, [[0, '#FFFFFF'], [0.45, '#E2E4FA'], [1, '#B4ACD8']]); c.beginPath(); c.moveTo(0, ch); c.bezierCurveTo(cw * 0.08, ch * 0.55, cw * 0.18, ch * 0.50, cw * 0.28, ch * 0.34); c.bezierCurveTo(cw * 0.40, ch * 0.02, cw * 0.58, ch * 0.10, cw * 0.68, ch * 0.36); c.bezierCurveTo(cw * 0.80, ch * 0.34, cw * 0.92, ch * 0.60, cw, ch); c.closePath(); c.fill(); c.save(); c.clip(); const hv = lg(c, 0, ch * 0.86, 0, ch, [[0, 'rgba(0,0,0,0)'], [1, 'rgba(0,0,0,1)']]); for (let i = 0; i < 26; i++) { c.fillStyle = al(i % 2 ? '#FFFFFF' : '#8C7CB4', 0.22); c.beginPath(); c.ellipse(cw * R(), ch * (0.35 + 0.65 * R()), cw * (0.03 + 0.06 * R()), ch * 0.05, 0, 0, 2 * PI); c.fill(); } c.restore(); c.globalCompositeOperation = 'destination-out'; c.fillStyle = hv; c.fillRect(0, 0, cw, ch); c.globalCompositeOperation = 'source-over'; }), x, y: y - 0.05, z, w, h, sumuK: 0, savy: [1.05, 1.08, 1.15], omavalo: 0.42 });
// lumivalli takapyörän navan korkeudelle (pitää pyörän pystyssä), kinos johon eturengas uppoaa, ja pehmeä lumi hänen päällään
const kinosTaka = (cx, y, h = 0.44) => kinos(cx - 0.02, y - 0.04, 0.06, 0.85, h, 2);
const kinosEtu = (cx, y, k) => kinos(cx + ETU + 0.02, y - 0.06, -0.03, 0.46, 0.18 + 0.28 * k, 3);
const kinosEteen = (cx, y, k = 1) => kinos(cx + HX4 + 0.05, y - 0.17, -0.1, 0.85, 0.20 + 0.14 * k, 4);
/** takapyörä jää kinokseen: valli pyörän etupuolella lähes navan korkeudelle */
const kinosPera = (cx, y) => kinos(cx - 0.52, y - 0.02, -0.025, 0.9, 0.54, 2, 1.15);
/** pehmeästä lumesta lentävät paakut */
function hyppylumi(x, y, t, t0) { const out = [], d = t - t0; if (d < 0 || d > 0.9) return out; for (let i = 0; i < 60; i++) { const a = hash1(i * 3 + 31) - 0.5, b = hash1(i * 5 + 32); const Y = y + (1.2 + 2.2 * b) * d - 4.4 * d * d; if (Y < y - 0.05) continue; out.push(pallo(x + a * (0.4 + 2.2 * d), Y, -0.2, 0.018 + 0.035 * b * b, [0.74, 0.80, 1.0], 0.95 * (1 - d / 0.9), 0.7)); } return out; }
const ISTUU_HANGESSA = () => ({ ...ASENNOT.seisoo, istuinLaji: 'ei', ly: 0.92, lx: -0.1, s1: 8, s2: 16, kaula: 10, paa: 12, kaanto: 0.6,
  jE: [2.55, 0.34, -28], jT: [2.05, 0.30, -10], vE: [28, 40, 6], vT: [42, 36, 4], kE: 0.3, kT: 0.3, zT: 1 });
/** selällään pehmeässä lumessa */
const LEPO = () => ({ ...ISTUU_HANGESSA(), ly: 0.72, s1: -38, s2: -50, kaula: 12, paa: 20, vE: [30, 55, 0], vT: [40, 50, 0], ilme: { ...ILMEET.tyhja, luomiAukko: 0.3, suuAukko: 0.3, katseY: 0.4 } });
const o4G = (S, t, tr) => {
  const tk = aika('valike'), t0 = aika('valike_syke'), tj = aika('valike_jyrina'), tl = aika('valike_katko'), cx = X_C(), y = tieY(cx) - 0.04;
  const hx = cx + HX4, fy = y - 0.10;
  const nousu = smoother(tj - 0.1, tj + 0.8, tr), veto = smoother(tl - 0.8, tl - 0.05, tr), ylos = smoother(tj + 2.6, tj + 3.3, tr);
  // takapyörä naksahtaa neljästi, joka kerralla lyhyemmän matkan
  const kulma = [[0, 0.75], [1.35, 0.52], [2.85, 0.34], [4.25, 0.18]].reduce((s, [d, k]) => s + k * smooth(t0 + d + 0.02, t0 + d + 0.14, tr), 0);
  const th = TILT * (1 - veto), uppo = lerp(0.06, UPPO, veto), [kx, ky] = kahva(cx, y, th, uppo);
  const hen = Math.sin((tr - t0) * 3.6) * (1 - 0.4 * smooth(tj, tl, tr));
  let a = LEPO(); a.s1 += 2.4 * hen; a.s2 += 3.4 * hen;
  if (nousu > 0.001) {
    const b = { ...ISTUU_HANGESSA(), ly: 1.55, jE: [2.2, 0.34, -20], jT: [1.7, 0.30, -5], s1: lerp(14, -2, veto) + 1.5 * hen, s2: lerp(22, -2, veto) + 2 * hen, paa: 14 - 16 * ylos, kaula: 12 - 8 * ylos };
    a = sekoitaAsento(a, b, nousu);
    const ote = smoother(tj + 0.1, tj + 0.9, tr);
    if (ote > 0.001) { const c = TOIMINNOT.kammenPintaan(1, [(hx - kx) / H, (ky - fy) / H], { pohja: a, normaali: 'pysty' }); a = sekoitaAsento(a, { ...c, kE: 2, kmE: undefined }, ote); }
  }
  a.ilme = sekoita(sekoita(LEPO().ilme, { ...ILMEET.paatos, katseY: 0.5 }, nousu), { ...ILMEET.paatos, katseY: -0.05, suuKaari: -0.1 }, ylos);
  const p = hahmo('g', tr, { x: hx, y: fy, z: -0.06, suunta: -1, asento: a, kuura: 0.9 - 0.5 * smooth(tj, tl, tr), tuuli: -0.1, lamppu: 0.001 });
  const u = smoother(t0, tl, t);
  const kam = kamera(cx + lerp(0.55, 0.68, u), y + lerp(0.92, 0.80, u), { z: lerp(-4.6, -3.6, u), sy: -0.08, aukko: 4 });
  return { maailma: harju({ kam, kull: p.tasot, varjoMaa: y - 0.02, otava: otava(0.40, 0.72, 0.15), valot: 0.3, kylaX: 30,
    lisat: [ura(cx - 6, cx - 0.45, -0.05, 0.04), pystyssa(cx, y, th, uppo, 0, kulma), kinosTaka(cx, y, lerp(0.34, 0.44, veto)), kinosPera(cx, y), kinosEtu(cx, y, 1 - veto), kinosEteen(cx, y, 1 - nousu), kinos(hx + 0.14, y - 0.12, -0.09, 0.6, 0.46, 4, 0.95),   // hän istuu lumipenkassa
      hartialumi(hx - 0.05, y + 0.62, t, tj + 0.2, 3.3), hartialumi(hx + 0.12, y + 0.5, t, tj + 0.4, 3.1), hengita(p.suu, -1, t, { vali: 1.5, koko: 0.9, alku: t0 })] }, t), kam };
};
// ------------------------------------------------------------------ 4H: vääntö
const vaannot = (S) => [S.cue('aksentti_A_013').aika, S.cue('aksentti_A_014').aika, aika('isku_3') + 2.1];
function vaantoV(S, tr) {
  const [a, b, c] = vaannot(S), t0 = aika('valike_katko');
  let v = lerp(0.06, 0.22, smoother(t0, a - 0.35, tr));
  v -= 0.07 * smooth(a - 0.35, a - 0.12, tr) * (1 - smooth(a - 0.12, a, tr));
  v = lerp(v, 0.56, smooth(a - 0.12, a + 0.05, tr));
  v -= 0.12 * smoother(a + 0.18, b - 0.22, tr);
  v = lerp(v, 0.9, smooth(b - 0.13, b + 0.05, tr));
  v -= 0.45 * smoother(b + 0.25, c - 0.35, tr);
  v = lerp(v, 1.15, smooth(c - 0.14, c + 0.06, tr));
  return v;
}
function siruLento(x, y, t, t0, s) {
  const out = [], d = t - t0; if (d < 0 || d > 0.55) return out;
  for (let i = 0; i < 9; i++) { const a = 2 * PI * hash1(i * 3 + s), v = 0.8 + 1.2 * hash1(i * 5 + s), X = x + Math.cos(a) * v * d, Y = y + Math.sin(a) * v * d * 0.8 + 0.8 * d - 4.6 * d * d;
    out.push({ l: 'kuva', kuva: kuva('pyora_puola', 160, 14, (c, w, h) => { c.strokeStyle = '#2C2825'; c.lineWidth = 9; c.beginPath(); c.moveTo(4, h / 2); c.lineTo(w - 4, h / 2); c.stroke(); c.strokeStyle = '#D8DCEA'; c.lineWidth = 4; c.beginPath(); c.moveTo(6, h / 2); c.lineTo(w - 6, h / 2); c.stroke(); }), x: X, y: Y, z: -0.2, w: 0.14 + 0.08 * hash1(i + s), h: 0.012, kier: a + d * (9 - 18 * hash1(i * 9)), kesk: [X, Y], omavalo: 0.7 }); }
  return out;
}
/** vanteesta putoava pinna (parilliset) tai lumipaakku: irtoaa hetkellä t0, putoaa lumeen ja jää siihen */
function putoaa(x, y0, yMaa, t, t0, i) {
  const d = t - t0; if (d < 0) return [];
  const Y = Math.max(yMaa, y0 - 3.2 * d * d), T = Math.sqrt((y0 - yMaa) / 3.2), X = x + (i % 2 ? 0.14 : -0.10) * Math.min(d, T) + 0.04 * i, osui = d >= T;
  const osat = i % 2 ? [pallo(X, Y + 0.02, -0.16, 0.038, [0.86, 0.90, 1.0], 1, 0.5)]
    : [{ l: 'kuva', kuva: kuva('pyora_puola', 160, 14, (c, w, h) => { c.strokeStyle = '#2C2825'; c.lineWidth = 9; c.beginPath(); c.moveTo(4, h / 2); c.lineTo(w - 4, h / 2); c.stroke(); c.strokeStyle = '#D8DCEA'; c.lineWidth = 4; c.beginPath(); c.moveTo(6, h / 2); c.lineTo(w - 6, h / 2); c.stroke(); }), x: X, y: Y, z: -0.16, w: 0.24, h: 0.022, kier: osui ? 0.2 - 0.15 * i : 5 * d + i, kesk: [X, Y + 0.011], omavalo: 0.8 }];
  if (osui) osat.push(I.pollahdys(X, yMaa, -0.18, t, t0 + T, 0.14, { n: 14, siemen: 40 + i, vari: lumiVari(1.5), kesto: 0.8 }));
  return osat;
}
const putoamiset = (cx, y, t, mista) => [0, 1.3, 2.7, 4.1, 5.4, 6.8].map((d, i) => putoaa(mista + [-0.16, 0.08, 0.18, -0.06, 0.12, -0.2][i], y + [0.42, 0.34, 0.5, 0.38, 0.46, 0.36][i], y - 0.03, t, aika('fis_syke') + d, i));
/** polvillaan etupyörän vieressä, molemmat kämmenet vanteen päällä (pyörän yksiköt: pyoraRikki, vanteen kehä); v = väännön voima (vartalo painuu) */
const VIERESSA = 0.56;   // hänen lantionsa etunavasta oikealle (katsoo vasemmalle)
const POLVI_Y = -0.06;   // hänen kuvansa maanpinta tien suhteen (m)
/** vanteen kehän kohta [ux, uy] → käden kohde rigin yksiköissä */
const vanteelle = ([ux, uy]) => [(ETU + VIERESSA - ux * H) / H, (-0.02 - UPPO + uy * H - POLVI_Y) / H];
function vanteella(v) {
  const poh = { ...ASENNOT.polvillaan, istuinLaji: 'ei', s1: lerp(24, 32, v), s2: lerp(36, 46, v), kaula: 10, paa: 6, olat: lerp(0.1, 0.45, v), kaanto: 0.6 };
  const b = TOIMINNOT.kammenPintaan(1, vanteelle([3.36 - 0.25 * v, 2.08]), { pohja: poh, normaali: 'pysty' });
  const d = TOIMINNOT.kammenPintaan(1, vanteelle([2.76 - 0.25 * v, 2.38]), { kasi: 'T', pohja: b, normaali: 'pysty' });
  return { ...d, kE: 2, kT: 2, kmE: undefined, kmT: undefined };
}
const o4H = (S, t, tr) => {
  const t0 = aika('valike_katko'), [a13, a14, a15] = vaannot(S), cx = X_C(), y = tieY(cx) - 0.04;
  const v = vaantoV(S, tr), a = vanteella(v), wx = cx + ETU, hx = wx + VIERESSA;
  const ihm = smoother(a15 + 0.2, a15 + 0.7, tr);
  a.ilme = sekoita(sekoita({ ...ILMEET.paatos, katseY: 0.5 }, { ...ILMEET.raivo, suuAukko: 0.45, katseY: 0.4, luomiAukko: 0.3 }, smooth(a13 - 0.45, a13, tr)), { ...ILMEET.ihmetys, suuAukko: 0.3, katseY: 0.55, luomiAukko: 0.9 }, ihm);
  a.s1 -= 4 * ihm; a.s2 -= 7 * ihm;
  const p = hahmo('h', tr, { x: hx, y: y + POLVI_Y, z: -0.02, suunta: -1, asento: a, kuura: 0.4, lamppu: 0.001 });
  const nyk = isku(t, a13, 0.04, 0.2) + isku(t, a14, 0.04, 0.3) + isku(t, a15, 0.04, 0.4);
  const kam = kamera(wx + 0.14, y + 0.62, { z: lerp(-2.7, -2.5, smooth(t0, a14 + 1, t)) - 0.05 * nyk, sy: 0.0, aukko: 6 });
  const vanne = [a13, a14, a15].reduce((s, ti) => s + smooth(ti - 0.04, ti + 0.1, tr), 0);
  return { maailma: harju({ kam, kull: p.tasot, varjoMaa: y - 0.06, lisat: [pystyssa(cx, y, 0, UPPO, vanne, 1.79), kinosTaka(cx, y), kinosPera(cx, y),
    [a13, a14, a15].map((ti, i) => [siruLento(wx - 0.05, y + 0.3, t, ti, 3 + i * 11), I.pollahdys(wx, y + 0.05, -0.15, t, ti, 0.25 + 0.08 * i, { n: 30, siemen: 50 + i, vari: lumiVari(1.5), kesto: 0.8 })]),
    hengita(p.suu, -1, t, { vali: 1.6, koko: 0.55, k: 0.8, alku: a14 + 0.2 })], pisteet: [piste(hx - 0.3, y + 1.5, -0.8, lin('#BFD0FF'), 0.55, 0.9)] }, t), kam };
};
// ------------------------------------------------------------------ 4I1: kädet irti
const o4I = (S, t, tr) => {
  const t0 = aika('fis_huokaukset'), cx = X_C(), y = tieY(cx) - 0.04, wx = cx + ETU, hx = wx + VIERESSA;
  const irti = smoother(t0, t0 + 1.0, tr), paa = smoother(t0 + 0.7, t0 + 2.6, tr);
  const huo = Math.sin(PI * clamp((tr - t0 - 1.6) / 1.9, 0, 1));
  const a = sekoitaAsento(vanteella(1.15), { ...ASENNOT.polvillaan }, irti);
  a.s1 += 4 * paa - 4 * huo; a.s2 += 7 * paa - 6 * huo; a.paa = lerp(a.paa, 34, paa); a.kaula = lerp(a.kaula, 26, paa);
  a.ilme = sekoita({ ...ILMEET.ihmetys, suuAukko: 0.25, katseY: 0.55 }, { ...ILMEET.suru, katseY: 0.6, luomiAukko: 0.28 }, smoother(t0 + 0.3, t0 + 2.2, tr));
  const p = hahmo('i', tr, { x: hx, y: y - 0.06, z: -0.02, suunta: -1, asento: a, kuura: 0.35, lamppu: 0.001 });
  const kam = kamera(wx + 0.05, y + 0.80, { z: lerp(-3.1, -3.6, smoother(t0, t0 + 4.2, t)), sy: -0.03, aukko: 5 });
  return { maailma: harju({ kam, kull: p.tasot, varjoMaa: y - 0.06, otava: otava(0.34, 0.74, 0.15), valot: 0.3, kylaX: 30,
    lisat: [pystyssa(cx, y, 0, UPPO, 3, 1.79), kinosTaka(cx, y), kinosPera(cx, y), putoamiset(cx, y, t, wx),
      hengita(p.suu, -1, t, { vali: 2.8, koko: 1.25, k: 1.0, alku: t0 + 1.9 })] }, t), kam };
};
// ------------------------------------------------------------------ 4I2: pyörä mäntyä vasten, käsi satulalla ja irti
const rikki = (o = {}) => pyoraNojaa(XR() + PYORA_X, 0.14, true, { y: tieY(XR()) - 0.02, heilahdus: o.heilahdus ?? 0.05, omavalo: 0.22 });
const o4I2 = (S, t, tr) => {
  const t0 = S.cue('aksentti_B_052').aika, loppu = aika('kasvu_h'), y = tieY(XR()), x = XR() - 0.50;
  let a = { ...ASENNOT.polvillaan, istuinLaji: 'ei', paa: 24, kaula: 18, kaanto: 0.6, s1: 6, s2: 10 };
  a.ilme = { ...sekoita(ILMEET.suru, ILMEET.tyhja, 0.4 * smoother(loppu - 2.1, loppu - 0.7, tr)), katseY: 0.6, luomiAukko: 0.3, suuAukko: 0 };
  const th3 = aika('fis_syke') + 6.8, ote = 1 - smoother(th3 + 0.1, th3 + 1.3, tr);   // käsi irtoaa satulalta viimeisen pudotuksen jälkeen
  if (ote > 0.001) { const il = a.ilme; a = sekoitaAsento(a, TOIMINNOT.kammenPintaan(1, [(XR() + PYORA_X - 0.24 - x) / H, 3.75], { pohja: a, normaali: 'pysty' }), ote); a.ilme = il; }
  const p = hahmo('i2', tr, { x, y: y - 0.012, asento: a, kuura: 0.35, lamppu: 0.001 });
  const u = smoother(t0, loppu, t);
  const kam = kamera(XR() - 0.02 - 0.45 * u, y + lerp(1.05, 1.5, u), { z: lerp(-3.0, -5.3, u), sy: -0.04, aukko: 5 });
  return { maailma: harju({ kam, kull: p.tasot, varjoMaa: y - 0.02, otava: otava(0.10, 0.70, 0.17), lisat: [rikki(), putoamiset(X_C(), y - 0.04, t, XR() + PYORA_X + ETU), hengita(p.suu, 1, t, { vali: 2.6, koko: 0.9, alku: t0 + 0.4 })],
    pisteet: [piste(XR() - 0.8, y + 2.4, -1.8, lin('#AFC4FF'), 0.55, 2.2)] }, t), kam };
};

const pimeaMetsa = () => Array.from({ length: 46 }, (_, i) => { const x = XR() + 7 + 26 * hash1(i * 3 + 2), z = 5 + 11 * hash1(i * 5 + 1); return I.manty2(3 + (i % 6), x, tieY(x) - 0.9 - 0.04 * z, z, 3.2 + 2.6 * hash1(i * 7), { vari: '#141034', valoVari: '#2A2458', runko: '#100C26' }, { sumuK: 0.2 }); });
// ================================================================== 5: tähtisädetikku
const HX = -0.50;   // sama paikka, johon hän jäi 4I2:ssa polvilleen (suhteessa kaatumispaikkaan)
// nousu polviltaan 2:45,5–2:53,6 yhtenä jaksona: polvillaan → yhden polven varaan (kasvu_fis) → puoliksi pystyyn → ponnistus ja nyrkit ylös (huippu_tutti)
const POLVILTA = () => ({ ...ASENNOT.polvillaan, istuinLaji: 'ei', paa: 24, kaula: 18, kaanto: 0.6, s1: 6, s2: 10 });
const YKSI_POLVI = () => ({ ...POLVILTA(), ly: 2.35, lx: -0.2, s1: 16, s2: 22, kaula: 10, paa: 2, jE: [0.95, 0.28, 0], vE: [30, 40, 4], vT: [8, 20, 4] });
const PUOLIKSI = () => ({ ...ASENNOT.seisoo, istuinLaji: 'ei', kaanto: 0.6, ly: 3.35, lx: -0.1, s1: 18, s2: 24, kaula: 8, paa: -4, jE: [0.85, 0.28, 0], jT: [-0.85, 0.42, 25], vE: [22, 30, 4], vT: [12, 24, 4] });
const PYSTY = () => ({ ...ASENNOT.seisoo, istuinLaji: 'ei', kaanto: 0.6, s1: -7, s2: -9, kaula: -3, paa: -13, olat: 0.25, jE: [0.65, 0.28, 0], jT: [-0.7, 0.28, 0], kE: 1, kT: 1 });
function nousuAsento(tr) {
  const t0 = aika('kasvu_h'), t1 = aika('kasvu_fis'), th = aika('huippu_tutti');
  const u1 = clamp((tr - t0 - 0.1) / (t1 - t0 - 0.1), 0, 1), u2 = smooth(t1 + 0.3, th - 0.5, tr), u3 = smoother(th - 0.6, th, tr), ylos = smoother(th - 0.5, th, tr), alas = smoother(th + 0.9, th + 1.45, tr);
  let a = sekoitaAsento(POLVILTA(), YKSI_POLVI(), 0.6 * u1 + 0.4 * smooth(0, 1, u1));
  if (u2 > 0) a = sekoitaAsento(a, PUOLIKSI(), u2);
  if (u3 > 0) a = sekoitaAsento(a, PYSTY(), u3);
  if (ylos > 0) a = sekoitaAsento(a, { ...a, ikE: [-0.55, 8.35, 100, 1], ikT: [1.35, 8.3, 80, 1], kE: 1, kT: 1 }, ylos);
  if (alas > 0) a = sekoitaAsento(a, { ...PYSTY(), paa: 2, s1: -3, s2: -3 }, alas);
  a.ilme = sekoita(sekoita({ ...ILMEET.suru, katseY: 0.5 }, { ...ILMEET.ihmetys, katseY: -0.05, suuAukko: 0.12 }, smoother(t0 + 1.0, t0 + 2.8, tr)), { ...ILMEET.paatos, suuAukko: 0, katseY: -0.2, suuKaari: 0.1 }, smoother(t1, t1 + 1.8, tr));
  const huuto = smooth(th - 0.2, th + 0.05, tr) * (1 - smoother(th + 0.8, th + 1.4, tr));
  if (huuto > 0) a.ilme = sekoita(a.ilme, { ...ILMEET.raivo, suuAukko: 0.6, leukaAlas: 0.3, katseY: -0.4, luomiAukko: 0.5 }, huuto);
  return a;
}
/** hangelta lähtevä ajolumi: tuuli oikealta vasemmalle; q = voimakkuus 0..1.6, mukana korkealle pöllyävä osa */
function tuisku(x0, t, q) {
  const out = []; if (q < 0.02) return out; const n = Math.round(90 + 150 * q);
  for (let i = 0; i < n; i++) { const a = hash1(i * 3 + 201), b = hash1(i * 5 + 202), c = hash1(i * 7 + 203), v = 1.6 + 2.4 * b, L = 11, u = ((a * L - v * t) % L + L) % L, x = x0 - 4.5 + u;
    const kork = i % 4 === 0 ? 2.9 * c * c * Math.min(1, q) : 0.55 * c * c * c * q, yy = tieY(x) + 0.02 + kork + 0.05 * Math.sin(t * 5 + i);
    out.push({ l: 'kehra', x, y: yy, z: i % 3 ? -0.3 - 0.4 * b : 0.3, r: 0.010 + 0.012 * c, ry: 0.006 + 0.006 * a, v: [0.70, 0.77, 1.0, Math.min(0.9, 0.55 * q + 0.15) * Math.sin(PI * u / L)], pot: 0.8, lisa: 0 }); }
  return out;
}
const tuulenVoima = (t) => 0.15 + 0.55 * smooth(aika('kasvu_h'), aika('huippu_tutti'), t);
/** hänen harteiltaan ja männyn oksilta kerralla putoava lumi (huippu_tutti) */
function kerralla(x, y, t) {
  const th = aika('huippu_tutti'), px = XR() + PYORA_X - 0.22;
  return [hartialumi(x - 0.12, y + 1.5, t, th - 0.1, 0.7), hartialumi(x + 0.14, y + 1.42, t, th - 0.1, 0.7), I.pollahdys(x - 0.1, y + 1.2, -0.14, t, th, 0.28, { n: 40, siemen: 45, vari: lumiVari(1.5), kesto: 1.1, yla: 0.2, k: 0.7 }),
    [[px - 0.7, 2.2], [px + 0.6, 2.9], [px - 0.5, 3.6], [XR() + 3.0, 2.4], [XR() + 4.1, 3.2], [XR() + 3.5, 1.7]].map(([ox, h], i) => { const d = t - th, out = []; if (d < 0 || d > 1.7) return out;
      for (let j = 0; j < 70; j++) { const a = hash1(j * 37 + i * 101 + 1) - 0.5, b = hash1(j * 61 + i * 13 + 2), c = hash1(j * 17 + i * 71 + 3), dd = d - 0.3 * c; if (dd < 0) continue; const Y = tieY(ox) + h + 0.5 * (b - 0.5) - (0.5 + 2.4 * b) * dd * dd; if (Y > tieY(ox)) out.push(pallo(ox + a * (0.8 + 0.5 * dd), Y, i < 3 ? 0.15 : 1.4, 0.012 + 0.034 * c * c, [0.80, 0.86, 1.0], 0.95 * (1 - d / 1.7), 0.7)); }
      return out; })];
}
const nousija = (nimi, t, tr, y) => { const th = aika('huippu_tutti'), x = XR() + HX; return hahmo(nimi, tr, { x, y: y - 0.012, asento: nousuAsento(tr), kuura: 0.35 * (1 - smooth(th - 0.05, th + 0.5, tr)), lamppu: 0.001, tuuli: -0.12 - 0.3 * smooth(aika('kasvu_h'), th, tr) }); };
const hartiat = (p, tr) => lumiharteilla(p, 1, 0.9 * smooth(aika('kasvu_h') + 0.3, aika('kasvu_fis'), tr) * (1 - smooth(aika('huippu_tutti') - 0.1, aika('huippu_tutti') + 0.05, tr)));
const o5A = (S, t, tr) => {   // sivukuva: hän vasemmassa reunassa, järvenselkä ja kolme pistettä oikealla
  const t0 = aika('kasvu_h'), y = tieY(XR()), u = smoother(t0, aika('kasvu_fis') + 0.4, t);
  const kam = kamera(XR() + lerp(2.4, 3.0, u), y + 1.75, { z: lerp(-7.4, -6.8, u), sy: -0.05, aukko: 4 });
  const p = nousija('a5', t, tr, y), k = 1 + 0.25 * Math.sin((t - t0) * 2.3);
  return { maailma: harju({ kam, valot: 0.0, kylaX: 24, kull: p.tasot, varjoMaa: y - 0.02, otava: otava(0.30, 0.70, 0.17), lisat: [rikki(), pimeaMetsa(), kolmeValoa(kam.x, 24, 1.1 * k), hartiat(p, tr), tuisku(kam.x, t, tuulenVoima(t)), hengita(p.suu, 1, t, { vali: 2.2, koko: 0.9, alku: t0 + 0.3 })] }, t), kam };
};
const o5A2 = (S, t, tr) => {   // puolikuva sivulta: yhden polven varassa, nousee edelleen
  const t0 = aika('kasvu_fis'), y = tieY(XR()), x = XR() + HX, u = smoother(t0, t0 + 3, t);
  const p = nousija('a52', t, tr, y);
  const kam = kamera(x + lerp(0.75, 0.9, u), y + lerp(1.05, 1.3, u), { z: lerp(-4.0, -4.3, u), sy: -0.03, aukko: 5 });
  return { maailma: harju({ kam, kylaX: 24, kull: p.tasot, varjoMaa: y - 0.02, otava: otava(0.34, 0.74, 0.17), valot: 0.0, lisat: [rikki(), pimeaMetsa(), kolmeValoa(kam.x, 24, 1.0), hartiat(p, tr), tuisku(x + 0.8, t, tuulenVoima(t)), hengita(p.suu, 1, t, { vali: 1.7, koko: 0.85, alku: t0 + 0.2 })],
    pisteet: [piste(x + 0.6, y + 2.0, -1.4, lin('#AFC4FF'), 0.6, 1.8)] }, t), kam };
};
const o5B = (S, t, tr) => {   // täyteen mittaansa, matalalta
  const t0 = aika('huippu_tutti') - 0.97, th = aika('huippu_tutti'), y = tieY(XR()), x = XR() + HX;
  const p = nousija('b5', t, tr, y), u = smoother(t0, t0 + 2.5, t);
  const kam = kamera(x + 0.7, y + 0.65, { z: lerp(-5.0, -5.4, u), sy: -0.34, aukko: 4 });
  return { maailma: harju({ kam, kull: p.tasot, varjoMaa: y - 0.02, otava: otava(0.34, 0.72, 0.19), valot: 0.0, lisat: [rikki(), kolmeValoa(kam.x, 30, 1.0), hartiat(p, tr), tr >= th - 0.1 ? kerralla(x, y, t) : [], tuisku(x + 0.7, t, tuulenVoima(t)), hengita(p.suu, 1, t, { vali: 1.9, koko: 1.1, alku: th + 0.3 })],
    pisteet: [piste(x - 0.4, y + 2.6, -1.4, lin('#AFC4FF'), 0.75, 1.8)] }, t), kam };
};
// tikku: varsi kädestä kärkeen; L = jäljellä oleva massa 1..0, musta = palanut
function piirraTikku(c, k, su, Hp, L, hehku = 0) {
  if (!k.otteet) return;
  const E = [k.otteet.E[0], k.otteet.E[1]], kar = tikunKarki({ otteet: k.otteet, Hpx: Hp }, su), P = (u) => [lerp(E[0], kar[0], u), lerp(E[1], kar[1], u)];
  const pit = 0.28 + 0.72 * L;
  c.save(); c.lineCap = 'round';
  const viiva = (a, b, w, v) => { c.strokeStyle = v; c.lineWidth = w * Hp; c.beginPath(); c.moveTo(...P(a)); c.lineTo(...P(b)); c.stroke(); };
  const palanut = L < 0.1, loppu = palanut ? 0.56 : 1.06;
  for (const [a, b] of [[-0.20, -0.07], [0.10, loppu]]) { viiva(a, b, 0.042, '#14161E'); viiva(a, b, 0.020, '#C6CADA'); }
  if (palanut) viiva(0.30, loppu, 0.085, '#0E0C10'); else if (L < 0.98) viiva(0.30 + 0.66 * L, 0.96, 0.070, '#17151A');               // palanut kuona
  if (L > 0.02) { viiva(0.34, 0.30 + 0.66 * L, 0.105, '#2A262C'); viiva(0.34, 0.30 + 0.66 * L, 0.066, '#8D8580'); for (let i = 1; i < 14 * L; i++) { const u = 0.34 + 0.66 * L * i / 14, q = P(u); c.fillStyle = i % 2 ? '#B9B0A8' : '#5E5854'; c.beginPath(); c.arc(q[0], q[1], 0.016 * Hp, 0, 2 * PI); c.fill(); } }
  if (hehku > 0.02) { c.fillStyle = `rgba(255,150,60,${hehku})`; c.beginPath(); c.arc(...P(palanut ? loppu : 0.30 + 0.66 * L), 0.055 * Hp, 0, 2 * PI); c.fill(); }
  c.restore();
}
/** palavan kohdan paikka maailmassa: käden paikasta */
const palo = (E, su, L) => { const u = 0.30 + 0.66 * L, r = TIKKU.pituus * H, k = TIKKU.kulma * PI / 180; return [E[0] + su * u * r * Math.cos(k), E[1] + u * r * Math.sin(k), -0.02]; };
const TIKKU_SEIS = () => ({ ...ASENNOT.seisoo, istuinLaji: 'ei', ikE: juoksuTikku(0).ikE, kE: 2, s1: 2, s2: 4, kaula: 10, paa: 8, kaanto: 0.6 });
const lampo = (p, k, maa) => [piste(p[0] + 0.10, p[1] - 0.05, p[2] - 0.42, lin('#FFB45C'), 1.55 * k, 0.75), piste(p[0], maa + 0.35, -0.55, lin('#FFAE50'), 1.2 * k, 1.1), piste(p[0] - 0.3, p[1] + 1.0, -1.6, lin('#7F9FDC'), 0.25, 1.6)];
const laikka = (x, k, maa, w = 2.4) => ({ l: 'kehra', x, y: maa - 0.10, z: 0.75, r: w * 0.5 * (0.7 + 0.3 * k), ry: 0.20, v: [0.42 * k, 0.24 * k, 0.06 * k, 0.40 * k], pot: 1.4, lisa: 0.8 });
const o5C = (S, t, tr) => {
  const t0 = aika('pasuunat'), ts = aika('H_sekstolit'), tp = aika('H_patarumpu'), td = aika('triangeli_1'), y = tieY(XR()), x = XR() + HX;
  // tikku taskusta → suoralla kädellä pään yläpuolelle → tuulen iskiessä rinnan eteen, sytytin toisessa kädessä, selkä kaarella
  const vyo = smoother(t0, t0 + 0.45, tr), nosto = smoother(t0 + 0.45, t0 + 1.15, tr), alas = smoother(ts, ts + 0.75, tr), tuli = smoother(ts + 0.4, ts + 1.0, tr), kaari = smoother(ts + 0.1, ts + 0.9, tr);
  const seis = { ...PYSTY(), paa: 2, s1: -3, s2: -3, olat: 0.05, kE: 2, kT: 0.35 };
  const vyolla = { ...TOIMINNOT.kammenPintaan(1, [0.45, 3.9], { pohja: { ...seis, paa: 16, kaula: 12 }, normaali: 'vaaka', suunta: -1 }), kE: 2 };
  let a = sekoitaAsento(seis, vyolla, vyo);
  if (nosto > 0) a = sekoitaAsento(a, { ...seis, ikE: [0.75, 8.5, 90, 1], kE: 2, s1: -6, s2: -8, kaula: -2, paa: -16, olat: 0.3, jE: [0.75, 0.28, 0], jT: [-0.8, 0.28, 0] }, nosto);
  const liepeet = Math.sin(tr * 8.3) * kaari;
  if (alas > 0) a = sekoitaAsento(a, { ...TIKKU_SEIS(), s1: 14 + 1.2 * liepeet, s2: 26 + 2 * liepeet, kaula: 24, paa: 18, olat: 0.45, ly: 3.85, jE: [0.95, 0.28, 0], jT: [-0.9, 0.28, 0] }, alas);
  if (tuli > 0) { const b = TOIMINNOT.kammenPintaan(1, [2.05, 5.55], { kasi: 'T', pohja: a, normaali: 'pysty' }); const c = sekoitaAsento(a, b, tuli); c.kT = lerp(a.kT ?? 0.35, 1, tuli); c.kmT = undefined; c.zT = 8; a = c; }
  a.ilme = sekoita(sekoita({ ...ILMEET.paatos, suuKaari: 0.15, katseY: -0.45 }, { ...ILMEET.raivo, suuAukko: 0.14, katseY: 0.35, luomiAukko: 0.45 }, smoother(ts, ts + 0.8, tr)), { ...ILMEET.ihmetys, suuAukko: 0.12, katseY: 0.3, luomiAukko: 0.85 }, smooth(td - 0.25, td, tr));
  // kolme epäonnistunutta yritystä: liekki syttyy, repeilee vaakaan ja sammuu
  const yritys = (a0, b0) => smooth(a0, a0 + 0.08, tr) * (1 - smooth(b0 - 0.15, b0, tr));
  const liekki = clamp((yritys(ts + 0.95, ts + 1.45) + yritys(ts + 1.65, ts + 2.05) + yritys(ts + 2.2, ts + 2.66)) * (0.55 + 0.3 * Math.sin(tr * 31) + 0.2 * Math.sin(tr * 53)), 0, 1), lep = 1 + 0.3 * Math.sin(tr * 23) + 0.2 * Math.sin(tr * 37);
  const vyossa = vyo >= 0.97;
  const iso = { k: 0.8, x: 0.0, y: 1.3 };
  const tuuliV = -0.3 - (0.55 + 0.25 * Math.sin(tr * 9) + 0.15 * Math.sin(tr * 14.7)) * smooth(tp - 0.1, tp + 0.25, tr) * (1 - 0.5 * smooth(td - 0.3, td, tr));
  const p = hahmo('c5', tr, { x, y: y - 0.012, asento: a, iso, lamppu: 0.001, tuuli: tuuliV, omavalo: 0.22 - 0.08 * liekki,
    paalle: (c, HK, q) => { const k = kuvaKoord(iso); if (vyossa) piirraTikku(c, q, 1, k.Hp, 1); if (tuli > 0.15 && q.otteet) { const [tx, ty] = q.otteet.T, H2 = k.Hp; c.fillStyle = '#C9CEDC'; c.strokeStyle = '#14161E'; c.lineWidth = 0.025 * H2; c.beginPath(); c.roundRect(tx - 0.075 * H2, ty - 0.24 * H2, 0.15 * H2, 0.24 * H2, 0.03 * H2); c.fill(); c.stroke(); c.fillStyle = '#6E7488'; c.fillRect(tx - 0.075 * H2, ty - 0.28 * H2, 0.15 * H2, 0.06 * H2); } } });
  const lp = p.T ? [p.T[0], p.T[1] + 0.072, -0.03] : [x + 0.45, y + 1.35, -0.03];
  const u = smoother(ts, ts + 1.4, t);
  const kam = kamera(x + lerp(0.5, 0.35, u), y + lerp(1.30, 1.32, u), { z: lerp(-4.3, -2.3, u), sy: -0.03, aukko: lerp(5, 7, u) });
  const tuliT = liekki > 0.01 ? [I.liekki('tikkutuli', lp[0] - 0.02 * liekki, lp[1] - 0.01, lp[2], 0.085 * lep, t, liekki), { l: 'kehra', x: lp[0] - 0.05, y: lp[1] + 0.02, z: lp[2] - 0.01, r: 0.22 * lep, v: [0.55 * liekki, 0.30 * liekki, 0.09 * liekki, 0.45 * liekki], pot: 2.4 }] : [];
  const poly = smooth(tp - 0.15, tp + 0.2, t) * (1 - 0.6 * smooth(td - 0.2, td + 0.3, t));
  return { maailma: harju({ kam, kull: p.tasot, varjoMaa: y - 0.02, valot: 0.0, lisat: [rikki(), kolmeValoa(kam.x, 30, 0.7), tuliT, liekki > 0 ? laikka(x + 0.5, 0.5 * liekki * lep, y, 1.6) : [], tuisku(x + 0.4, t, tuulenVoima(t) * (1 - smooth(tp - 0.2, tp + 0.2, t))), tuisku(x + 0.4, t * 1.7, 1.6 * poly), hengita(p.suu, 1, t, { vali: 2.2, koko: 0.6, k: 0.7, alku: t0 + 0.4 })],
    pisteet: liekki > 0.01 ? lampo(lp, 1.2 * liekki * lep, y) : [piste(x + 0.6, y + 2.0, -1.4, lin('#AFC4FF'), 0.6, 1.8)] }, t), kam };
};
// ---------------- 5D–6: juoksu tikun kanssa, pysähdys ja pimeä. Yksi matka
let M5 = null; const kulku5 = () => (M5 ||= (() => { const a = aika('triangeli_1'), f = aika('fermaatti'); return matka([[a, 0], [a + 0.7, 0], [a + 1.6, 2.2], [f - 4, 2.5], [f - 0.3, 2.5], [f + 0.25, 0]], XR() + HX); })());
/** pysähtynyt kesken askeleen: etujalka edessä, takajalan kantapää koholla */
const KESKEN = () => ({ ...TIKKU_SEIS(), ly: 3.75, s1: 6, s2: 8, jE: [1.15, 0.28, -10], jT: [-1.15, 0.85, 45] });
/** juoksun asento hetkellä tr, mukana kaksi pitkää loikkaa */
function juoksija(S, tr) {
  const m = kulku5(), f = aika('fermaatti'), x = m.x(tr), v = m.v(tr), dist = x - (XR() + HX), a15 = S.cue('aksentti_A_015').aika, a16 = S.cue('aksentti_A_016').aika;
  const loikka = (ti) => { const u = (tr - ti + 0.05) / 0.52; return u > 0 && u < 1 ? Math.sin(PI * u) : 0; };
  const l1 = loikka(a15), l2 = loikka(a16), l = l1 + l2;
  const j = smooth(0.15, 1.5, v);
  let a = TIKKU_SEIS();
  if (j > 0) { const r = juoksuTikku(dist / JUOKSU_M, { ilo: 1 }); if (l > 0) { const q = l1 > 0 ? { jE: [1.75, 1.05, -5], jT: [-1.75, 1.15, 55] } : { jE: [-1.75, 1.15, 55], jT: [1.75, 1.05, -5] }; r.jE = r.jE.map((z, i) => lerp(z, q.jE[i], l)); r.jT = r.jT.map((z, i) => lerp(z, q.jT[i], l)); r.ly += 0.25 * l; } a = sekoitaAsento(a, r, j); }
  const liuku = smoother(f - 0.25, f + 0.1, tr);
  if (liuku > 0) { a = sekoitaAsento(a, KESKEN(), liuku); }
  const nauru = { ...ILMEET.paatos, suuKaari: 0.75, suuAukko: 0.45, suuLeveys: 0.4, leukaAlas: 0.22, kulmaKurtistus: 0, kulmaSisa: 0.2, luomiAukko: 0.65, alaluomiJannitys: 0.4, poskiJannitys: 0.5, katseY: 0.05 };
  a.ilme = sekoita(sekoita({ ...ILMEET.ihmetys, katseY: 0.1, suuAukko: 0.12 }, nauru, smoother(aika('triangeli_1') + 0.2, aika('triangeli_1') + 1.4, tr)), { ...ILMEET.ihmetys, suuAukko: 0.5, leukaAlas: 0.2, suuKaari: 0.1, katseY: 0.1 }, smoother(f, f + 0.5, tr));
  return { a, x, v, y: tieY(x) - 0.012 + 0.20 * l, l };
}
/** sammuneen tikun ohut harmaa savukiehkura: lähtee kärjestä koko ajan välillä t0..loppu */
function kiehkura(p, t, t0, loppu = 1e9, k = 1, sivu = 0) {
  const out = [], vali = 0.028, kesto = 1.5;
  for (let i = Math.max(0, Math.floor((t - kesto - t0) / vali)); i <= (Math.min(t, loppu) - t0) / vali; i++) {
    const d = t - t0 - i * vali; if (d < 0 || d > kesto) continue; const u = d / kesto;
    out.push({ l: 'kehra', x: p[0] + 0.03 * d + 0.035 * u * Math.sin(d * 7 - t * 2.0) + sivu * Math.min(1, d / 0.45), y: p[1] + 0.22 * d, z: p[2] - 0.01, r: 0.007 + 0.018 * u, v: [0.60, 0.64, 0.73, 0.30 * k * (1 - u) ** 1.2], pot: 1.5, lisa: 0 });
  }
  return out;
}
/** 3:14,8–3:16,1: kolme pientä nykäystä sivulle, uudestaan ja uudestaan */
const savunNykays = (t) => { const a = aika('paatos_altto'), b = aika('I_sellot'); if (t < a || t > b) return 0; const u = (t - a) % 0.65; return u < 0.51 ? 0.075 * Math.sin(PI * (u % 0.17) / 0.17) ** 2 : 0; };
const paloL = (S, t) => reitti([[aika('triangeli_1'), { L: 1 }], [aika('fermaatti'), { L: 0.06 }]], t).L;
/** tikun valo, kipinät ja vana; karki(te) lasketaan juoksun historiasta */
function tikkuValo(S, t, p, maa) {
  const td = aika('triangeli_1'), tf = aika('fermaatti');
  const karki = (te) => { const m = kulku5(), x = m.x(te), v = m.v(te), bob = v > 0.3 ? 0.07 * Math.cos(4 * PI * (x - XR() - HX) / JUOKSU_M) : 0, L = paloL(S, te); const u = (0.30 + 0.66 * L) * TIKKU.pituus * H, k = TIKKU.kulma * PI / 180; return [x + 1.45 * H + u * Math.cos(k), tieY(x) + 5.55 * H + bob + u * Math.sin(k), -0.02]; };
  const r = ['aksentti_A_016', 'aksentti_A_017'].reduce((s, n, i) => s + [1, 1.4][i] * isku(t, S.cue(n).aika, 0.04, 0.35), 0);
  // nykyinen kärki rigin kädestä, vana radalta
  const nyt = p.E ? palo(p.E, 1, paloL(S, t)) : karki(t);
  const alku = karki(t), ero = [nyt[0] - alku[0], nyt[1] - alku[1]];
  const T = I.tikku((te) => { const q = karki(te); return [q[0] + ero[0], q[1] + ero[1], q[2]]; }, t, td, tf, { ryoppy: 0.75 * r, maa: maa - 0.01, r: 0.21, vx: -0.3, nimi: '5' });
  T.tasot = T.tasot.map((q) => (q.l === 'kehra' && q.r < 0.04 && q.pot === 1.0 ? { ...q, r: q.r * 0.45, z: 0.03 } : q.l === 'kehra' && q.r > 1 ? { ...q, v: q.v.map((z) => z * 0.7) } : q));
  T.tasot = T.tasot.filter((q) => !(q.l === 'kehra' && q.r < 0.04 && Math.hypot(q.x - nyt[0], q.y - nyt[1]) > 0.45));
  const lp = aika('laukka_puupuhaltimet');
  if (t < lp) { let n = 0; T.tasot = T.tasot.filter((q) => !(q.l === 'kehra' && q.r < 0.04) || n++ % 9 === 0); }   // ennen ryöppyjä vain yksittäisiä kipinöitä
  // ryöppy ryöpyn perään ylhäältä alas 3:04,6 → sammumiseen
  const ryopyt = [0, 0.65, 1.3, 1.95, 2.6, 3.25, 3.9].map((dt, i) => { const ti = lp + dt, d = t - ti, out = []; if (d < 0 || d > 1.0 || t > tf + 0.1) return out; const o = [nyt[0] - ero[0] - 0.3 * d, nyt[1] - ero[1]];   // ryöppy lähtee tikun kärjestä ja putoaa sen alle
    for (let j = 0; j < 46; j++) { const dd = d - 0.35 * hash1(j * 11 + i); if (dd < 0) continue; const X = o[0] + ero[0] + (hash1(j * 13 + i) - 0.5) * 0.9 * dd - 0.25 * dd, Y = o[1] + ero[1] - 1.1 * dd - (1.6 + 3.0 * hash1(j * 7 + i)) * dd * dd, f = Math.max(0, 1 - dd / 0.9); if (f > 0 && Y > maa) out.push({ l: 'kehra', x: X, y: Y, z: 0.02, r: 0.010 + 0.012 * f, v: [2.8 * f, 2.0 * f, 0.8 * f, f], pot: 1.0 }); }
    for (let j = 0; j < 40; j++) { const an = 2 * PI * hash1(j * 3 + i * 101), sp = 0.8 + 1.8 * hash1(j * 5 + i * 37), X = o[0] + ero[0] + Math.cos(an) * sp * d + 1.2 * d, Y = o[1] + ero[1] + Math.sin(an) * sp * d + 0.6 * d - 3.2 * d * d, f = Math.max(0, 1 - d / (0.45 + 0.55 * hash1(j + i))); if (f > 0 && Y > maa) out.push({ l: 'kehra', x: X, y: Y, z: 0.03, r: 0.008 + 0.012 * f, v: [2.8 * f, 2.0 * f, 0.8 * f, f], pot: 1.0 }); } return out; });
  return { T, r, ryopyt, nyt };
}
/** kipinävana hangessa ja hangen kimallus */
function vana(t, td, tf, x1, maa) {
  const out = [], m = kulku5();
  for (let i = 0; i < 150; i++) { const te = td + i * 0.055; if (te > Math.min(t, tf)) break; const a = hash1(i * 3 + 9), b = hash1(i * 7 + 2), d = t - te, x = m.x(te) + 0.25 + 0.6 * (a - 0.5), f = Math.exp(-d / 3.5); out.push({ l: 'kehra', x, y: maa(x) - 0.03 - 0.16 * b, z: 0.5, r: 0.007 + 0.007 * a, v: [2.2 * f * f, 1.2 * f * f, 0.35 * f * f, 0.9 * f], pot: 0.9 }); }
  return out;
}
const kimallus = (x, y, t, k) => { const out = []; for (let i = 0; i < 40; i++) { const dx = (hash1(i * 5 + 1) - 0.5) * 2.4, gx = Math.floor(x / 2.4) * 2.4 + hash1(i * 9) * 2.4, px = gx + (Math.abs(gx - x) > 1.2 ? (gx < x ? 2.4 : -2.4) : 0) + dx * 0; const tw = Math.max(0, Math.sin(t * 9 + i * 2.6)) ** 6, f = k * tw * Math.max(0, 1 - Math.abs(px - x) / 1.3); if (f > 0.02) out.push({ l: 'kehra', x: px, y: y - 0.02 - 0.3 * hash1(i * 11), z: 0.3, r: 0.014, v: [2.4 * f, 1.9 * f, 1.0 * f, f], pot: 0.8 }); } return out; };
const tikkuHahmo = (nimi, S, t, tr, o = {}) => {
  const q = juoksija(S, tr), x = kulku5().x(t), iso = o.iso;
  const L = paloL(S, tr), tf = aika('fermaatti'), hehku = tr > tf ? Math.exp(-(tr - tf) / 0.6) : 0;
  const p = hahmo(nimi, tr, { x, y: q.y, asento: q.a, iso, lamppu: 0.001, tuuli: -clamp(q.v / 4, 0.1, 1), omavalo: o.omavalo ?? 0.12, paalle: (c, HK, rig) => piirraTikku(c, rig, 1, kuvaKoord(iso).Hp, L, hehku) });
  return { ...q, p, x };
};
const o5D = (S, t, tr) => {
  const td = aika('triangeli_1'), tf = aika('fermaatti'), a17 = S.cue('aksentti_A_017').aika;
  const h = tikkuHahmo('d5', S, t, tr), x = h.x, y = tieY(x), tv = tikkuValo(S, t, h.p, y);
  const k = tv.T.k * (1 + 0.45 * tv.r) * (1 + 0.06 * Math.sin(t * 31));
  // lähikuva syttyessä → vetäytyy juoksun sivukuvaksi → puolikuva leimahdukselle
  const c = reitti([[td, { dx: 0.28, h: 1.34, d: 1.75 }], [td + 0.9, { dx: 0.30, h: 1.30, d: 2.0 }], [td + 2.6, { dx: 0.75, h: 1.12, d: 4.3 }], [a17 - 0.8, { dx: 0.7, h: 1.12, d: 4.2 }], [a17 - 0.05, { dx: 0.4, h: 1.15, d: 3.6 }], [tf, { dx: 0.4, h: 1.15, d: 3.6 }]], t);
  const kam = kamera(x + c.dx, y + c.h, { z: -c.d, sy: -0.02, aukko: 6 });
  return { maailma: harju({ kam, kull: h.p.tasot, varjoMaa: y - 0.02, valot: 0.0, lisat: [rikki(), kolmeValoa(kam.x, 30, 0.6), vana(t, td, tf, x, tieY), laikka(x + 0.35, k, y), kimallus(x + 0.3, y - 0.02, t, k), tv.T.tasot, tv.ryopyt,
    lumiJaljessa(t, kulku5(), -0.2, 0.6, tieY, { koko: 1.0, yla: 0.8 }), hengita(h.p.suu, 1, t, { vali: 0.7, koko: 0.6, alku: td + 1 })], pisteet: lampo(tv.nyt, k, y) }, t), kam };
};
const o5E = (S, t, tr) => {   // tikku sammuu, jalat liukuvat pysähdyksiin
  const td = aika('triangeli_1'), tf = aika('fermaatti');
  const h = tikkuHahmo('e5', S, t, tr, { omavalo: 0.14 }), x = h.x, y = tieY(x), tv = tikkuValo(S, t, h.p, y), k = tv.T.k;
  const kam = kamera(x + 0.35, y + 1.15, { z: -3.7, sy: -0.02, aukko: 6 });
  return { maailma: harju({ kam, kull: h.p.tasot, varjoMaa: y - 0.02, valot: 0.0, lisat: [kolmeValoa(kam.x, 30, 0.6), vana(t, td, tf, x, tieY), laikka(x + 0.35, k, y), tv.T.tasot,
    I.pollahdys(x + 0.35, y, 0.12, t, tf + 0.05, 0.42, { n: 40, siemen: 61, vari: lumiVari(1.6), kesto: 1.4, vx: 0.9 }), h.p.E ? kiehkura(palo(h.p.E, 1, 0.39), t, tf) : [], hengita(h.p.suu, 1, t, { vali: 0.9, koko: 0.4, k: 0.7, alku: tf + 0.2 })],
    pisteet: k > 0.02 ? lampo(tv.nyt, k, y) : [piste(x + 0.6, y + 2.0, -1.4, lin('#AFC4FF'), 0.5, 1.8)] }, t), kam };
};
// ================================================================== 6A–6B
const yoVari = (x, y) => piste(x + 0.5, y + 2.1, -1.5, lin('#9DB6F2'), 0.75, 1.9);
function seisoja(S, nimi, t, tr, a, o = {}) {
  const x = kulku5().x(aika('fermaatti') + 3), y = tieY(x);
  return { x, y, p: hahmo(nimi, tr, { x, y: y - 0.012, asento: a, lamppu: 0.001, tuuli: -0.3 - 0.2 * Math.sin(tr * 1.3), ...o }) };
}
/** käsi laskee A_020:sta, tikku mustana; vyölle huokaus_b:ssä */
function pimeaAsento(S, tr) {
  const a18 = S.cue('aksentti_A_018').aika, a19 = S.cue('aksentti_A_019').aika, a20 = S.cue('aksentti_A_020').aika, ts = aika('I_sellot');
  const rinta = smoother(ts, ts + 1.3, tr), askel = smoother(a18, a18 + 1.8, tr);
  let a = askel < 1 ? sekoitaAsento(KESKEN(), TIKKU_SEIS(), askel) : TIKKU_SEIS();
  // sammunut tikku molemmissa käsissä rintaa vasten (3:16,1): kaukokäsi tarttuu varteen lähikäden yläpuolelta
  if (rinta > 0) a = sekoitaAsento(a, { ...TIKKU_SEIS(), ikE: [0.8, 4.75, 112, 1], ikT: [1.12, 5.22, 112, 1], kE: 2, kT: 2, zT: 8, kaula: 20, paa: 22, s1: 3, s2: 8 }, rinta);
  const ylos = smoother(a19 + 0.1, a19 + 0.9, tr) * (1 - smoother(a19 + 1.7, a19 + 2.6, tr));
  a.paa -= 16 * ylos; a.kaula -= 5 * ylos;
  a.ilme = sekoita(sekoita({ ...ILMEET.ihmetys, suuAukko: 0.4, katseY: 0.1 }, { ...ILMEET.tyhja, suuAukko: 0.08, katseY: 0.25 }, smoother(a18, a18 + 2.0, tr)), { ...ILMEET.orpo, katseY: 0.4 }, smoother(a20, a20 + 2, tr));
  if (rinta > 0) a.ilme = sekoita(a.ilme, { ...ILMEET.suru, suuKaari: 0.15, luomiAukko: 0.22, katseY: 0.55, suuAukko: 0 }, rinta);
  if (ylos > 0) a.ilme = { ...a.ilme, katseY: lerp(a.ilme.katseY, -0.55, ylos), luomiAukko: 0.7 };
  return a;
}
const tikkuKadessa = (iso, hehku) => (c, HK, rig) => piirraTikku(c, rig, 1, kuvaKoord(iso).Hp, 0.06, hehku);
const hehkuKarki = (p, t) => { const h = 1 - smoother(aika('lautanen_hiljaa'), aika('lautanen_hiljaa') + 0.5, t); return { h, tasot: p.E && h > 0.02 ? [{ l: 'kehra', ...(([x, y]) => ({ x, y }))(palo(p.E, 1, 0.39)), z: -0.04, r: 0.028, v: [2.2 * h, 0.8 * h, 0.2 * h, h], pot: 1.2 }, { l: 'kehra', ...(([x, y]) => ({ x, y }))(palo(p.E, 1, 0.39)), z: -0.05, r: 0.13, v: [0.5 * h, 0.15 * h, 0.03 * h, 0.5 * h], pot: 2.2 }] : [] }; };
const o6A = (S, t, tr) => {   // laaja, vetäytyy: hehku sammuu
  const t0 = aika('lautanen_hiljaa'), g = 1 - smoother(t0, t0 + 0.5, t);
  const { x, y, p } = seisoja(S, 'a6', t, tr, pimeaAsento(S, tr), { paalle: tikkuKadessa(null, g) });
  const u = smoother(t0, t0 + 3, t), hk = hehkuKarki(p, t);
  const kam = kamera(x + lerp(0.45, 0.9, u), y + lerp(1.3, 2.1, u), { z: lerp(-3.4, -7.4, u), sy: -0.05, aukko: 4 });
  return { maailma: harju({ kam, kull: p.tasot, varjoMaa: y - 0.02, valot: 0.0, otava: otava(0.36, 0.72, 0.17), lisat: [kolmeValoa(kam.x, 30, 0.8), vana(t, aika('triangeli_1'), aika('fermaatti'), x, tieY), hk.tasot, p.E ? kiehkura(palo(p.E, 1, 0.39), t, t0, 1e9, 2.4) : [], hengita(p.suu, 1, t, { vali: 2.4, koko: 0.9, alku: t0 + 0.3 })],
    pisteet: [yoVari(x, y), piste(x + 0.5, y + 1.5, -0.4, lin('#FF9040'), 0.6 * g, 0.4)] }, t), kam };
};
const o6A2 = (S, t, tr) => {   // puolikuva: viimeinen savukiehkura, sitten käsi laskee
  const a19 = S.cue('aksentti_A_019').aika, a20 = S.cue('aksentti_A_020').aika;
  const iso = { k: 1.15, x: 0.15, y: 1.20 };
  const { x, y, p } = seisoja(S, 'a62', t, tr, pimeaAsento(S, tr), { iso, paalle: tikkuKadessa(iso, 0), omavalo: 0.26 });
  const u = smoother(a20 - 0.4, a20 + 1.6, t);
  const kam = kamera(x + lerp(0.52, 0.32, u), y + lerp(1.48, 1.22, u), { z: lerp(-2.5, -2.05, u), sy: -0.02, aukko: 7 });
  const savu = p.E ? kiehkura(palo(p.E, 1, 0.39), t, aika('lautanen_hiljaa'), 1e9, 2.4, savunNykays(t)) : [];
  return { maailma: harju({ kam, kull: p.tasot, varjoMaa: y - 0.02, valot: 0.0, lisat: [kolmeValoa(kam.x, 30, 0.8), savu, hengita(p.suu, 1, t, { vali: 2.6, koko: 0.4, k: 0.65, alku: a19 + 0.8 })], pisteet: [yoVari(x, y)] }, t), kam };
};
/** yksi pitkä huokaus: pehmeät pilvet lähtevät suusta peräkkäin, laajenevat ja nousevat */
function isoHuuru(suu, t, t0) {
  const out = [];
  for (let i = 0; i < 14; i++) { const d = t - t0 - i * 0.065; if (d < 0 || d > 2.0) continue; const u = d / 2.0, e = 1 - Math.exp(-d / 0.5);
    for (const [ex, ey, q] of [[0, 0, 1], [0.5, 0.4, 0.75], [-0.3, -0.35, 0.65]]) { const r = 0.030 + 0.17 * u; out.push({ l: 'kehra', x: suu[0] + 0.012 + 0.16 * e + ex * r * 0.7, y: suu[1] + 0.34 * Math.pow(u, 1.2) + ey * r * 0.6, z: suu[2] - 0.05 - 0.001 * i, r: r * q, ry: r * q * 0.8, v: [0.62, 0.69, 0.90, 0.15 * q * Math.min(1, d / 0.12) * (1 - u) ** 1.3], pot: 1.5, lisa: 0 }); } }
  return out;
}
const o6B = (S, t, tr) => {   // kasvot: pitkä huuru
  const t0 = aika('huokaus_a'), hn = smoother(t0 - 0.1, t0 + 0.5, tr) * (1 - smoother(t0 + 0.6, t0 + 1.3, tr));
  const a = pimeaAsento(S, tr); a.olat = 0.05 + 0.35 * hn; a.s1 -= 3 * hn; a.s2 -= 5 * hn; a.paa = 12 - 8 * hn + 6 * smooth(t0 + 0.6, t0 + 1.4, tr);
  a.ilme = { ...ILMEET.orpo, suuAukko: 0.28 * smooth(t0, t0 + 0.15, tr) * (1 - smoother(t0 + 0.9, t0 + 1.3, tr)), katseY: 0.35 };
  const iso = { k: 2.0, x: 0.16, y: 1.33 };
  const { x, y, p } = seisoja(S, 'b6', t, tr, a, { iso, omavalo: 0.26 });
  const kam = kamera(x + 0.34, y + 1.46, { z: lerp(-1.55, -1.45, smooth(t0, t0 + 1.4, t)), sy: -0.02, aukko: 9 });
  const huuru = p.suu ? isoHuuru(p.suu, t, t0 + 0.1) : [];
  return { maailma: harju({ kam, kull: p.tasot, varjoMaa: y - 0.02, valot: 0.0, lisat: [kolmeValoa(kam.x, 30, 0.8), huuru], pisteet: [yoVari(x, y)] }, t), kam };
};
/** kytkimen painallukset: viisi välähdystä (kaksi viimeistä heikkoja), kaksi turhaa */
const painallukset = () => { const n = aika('nikottelu'), v = aika('nikottelu_vastaus'); return [[n, 1], [n + 0.7, 0.9], [n + 1.4, 0.8], [n + 2.1, 0.5], [n + 2.8, 0.36], [v, 0], [v + 0.7, 0]]; };
const lamppuKuva = (rajaus) => (S, t, tr) => {
  const t0 = aika('huokaus_b'), n = aika('nikottelu'), nv = aika('nikottelu_vastaus'), P = painallukset();
  const vyo = smoother(t0 + 0.05, t0 + 0.6, tr), pois = smoother(t0 + 0.75, t0 + 1.15, tr);
  const seis = { ...ASENNOT.seisoo, istuinLaji: 'ei', kE: 2, kaula: 14, paa: 14, kaanto: 0.6, s1: 7, s2: 10 };
  const vyolla = { ...TOIMINNOT.kammenPintaan(1, [0.45, 3.9], { pohja: { ...seis, paa: 30, kaula: 22 }, normaali: 'vaaka', suunta: -1 }), kE: 2 };
  let a = sekoitaAsento(sekoitaAsento(pimeaAsento(S, tr), vyolla, vyo), seis, pois);
  // kaukokäsi lampun kytkimelle otsalle edestä-ylhäältä (ei kasvojen eteen); painallus = pieni liike lamppua kohti
  const kasi = smoother(t0 + 0.95, n - 0.12, tr) * (1 - smoother(nv + 1.8, nv + 2.15, tr));
  const paina = P.reduce((s, [ti]) => s + isku(tr, ti, 0.14, 0.07), 0);
  const rav = smooth(nv + 1.15, nv + 1.25, tr) * (1 - smooth(nv + 1.72, nv + 1.82, tr)), heilu = rav * Math.sin((tr - nv - 1.2) * 2 * PI * 5.5);
  const mutina = smooth(n, n + 0.3, tr) * (1 - smooth(nv + 2, nv + 2.4, tr));
  a.paa = lerp(a.paa, 6, kasi) + 3 * Math.sin((tr - n) * 4.5) * mutina + 3 * heilu;
  if (kasi > 0.001) { const il = a.ilme; const b = { ...a, ikT: [1.55 - 0.17 * Math.min(1, paina) + 0.13 * heilu, 7.15 - 0.04 * Math.min(1, paina) + 0.07 * heilu, -78, 1], kT: 2, zT: 8 }; a = sekoitaAsento(a, b, kasi); a.ilme = il; }
  const vasen = smoother(nv + 1.85, nv + 2.25, tr);
  a.kaanto = lerp(0.6, -0.5, vasen); a.paa -= 6 * vasen;
  const huo = Math.sin(PI * clamp((tr - t0) / 1.1, 0, 1));
  a.olat = (a.olat ?? 0.05) + 0.2 * huo;
  const vala = (ti, k, l) => (t >= ti && t < ti + l ? k * (1 - 0.35 * (t - ti) / l) : 0);
  const lv = P.reduce((s, [ti, k]) => s + (k > 0 ? vala(ti, k, k > 0.6 ? 0.34 : 0.24) : 0), 0);
  const rapy = P.reduce((s, [ti, k]) => s + (k > 0 ? isku(tr, ti + 0.06, 0.05, 0.14) : 0), 0);
  a.ilme = { ...sekoita({ ...ILMEET.suru, katseY: 0.5 }, { ...ILMEET.orpo, katseY: -0.35, suuAukko: 0, kulmaKurtistus: 0.45 }, smoother(n - 0.4, n + 0.2, tr)), luomiAukko: Math.max(0.05, 0.55 - 0.5 * Math.min(1, rapy)), katseX: vasen ? -0.3 * vasen : 0, suuAukko: 0.1 * Math.max(0, Math.sin((tr - n) * 13)) * mutina };
  const iso = rajaus ? { k: 1.7, x: 0.14, y: 1.36 } : { k: 1.15, x: 0.10, y: 1.12 };
  const { x, y, p } = seisoja(S, rajaus ? 'b63' : 'b62', t, tr, a, { iso, omavalo: 0.24 + 0.15 * lv, lamppu: Math.max(0.001, lv), avain: Math.round(lv * 40),
    paalle: (c, HK, rig) => { const k = kuvaKoord(iso); if (vyo < 0.97 && tr < t0 + 0.6) piirraTikku(c, rig, 1, k.Hp, 0.06); } });   // taskussa tikku ei näy
  const lp = p.otsa;
  const valo = lv > 0.01 && lp ? [{ l: 'kehra', x: lp[0] + 0.03, y: lp[1], z: -0.05, r: 0.045, v: [2.8 * lv, 2.4 * lv, 1.6 * lv, lv], pot: 0.9 }, { l: 'kehra', x: lp[0] + 0.08, y: lp[1], z: -0.06, r: 0.55, v: [0.55 * lv, 0.45 * lv, 0.26 * lv, 0.45 * lv], pot: 2.2 }] : [];
  const kam = rajaus ? kamera(x + 0.30, y + 1.55, { z: lerp(-1.75, -1.65, smoother(n, nv, t)), sy: -0.02, aukko: 8 }) : kamera(x + 0.32, y + 1.24, { z: lerp(-2.3, -2.5, smoother(t0, t0 + 7, t)), sy: -0.02, aukko: 7 });
  return { maailma: harju({ kam, kull: p.tasot, varjoMaa: y - 0.02, valot: 0.0, lisat: [kolmeValoa(kam.x, 30, 0.8), valo, hengita(p.suu, vasen > 0.6 ? -1 : 1, t, { vali: 2.9, koko: 0.4, k: 0.7, alku: t0 + 0.05 })],
    pisteet: [yoVari(x, y), lv > 0.01 && lp ? piste(lp[0] + 0.45, lp[1], -0.3, lin('#FFE2A6'), 1.6 * lv, 0.7) : null] }, t), kam };
};
const o6B2 = lamppuKuva(false), o6B3 = lamppuKuva(true);

export const otokset = [
  { id: '4A', alku: 'isku_h', f: o4A }, { id: '4B', alku: 'kaiku_torvesta', f: o4B }, { id: '4C', alku: 'kaiku_ylempana', f: o4C },
  { id: '4D', alku: 'isku_2', f: o4D }, { id: '4E', alku: ['isku_2', 2.993], f: o4E }, { id: '4F', alku: 'jankutus', f: o4F },
  { id: '4G', alku: 'valike_syke', f: o4G }, { id: '4H', alku: 'valike_katko', f: o4H }, { id: '4I', alku: 'fis_huokaukset', f: o4I }, { id: '4I2', alku: ['fis_huokaukset', 4.15], f: o4I2 },
  { id: '5A', alku: 'kasvu_h', f: o5A }, { id: '5A2', alku: 'kasvu_fis', f: o5A2 }, { id: '5B', alku: ['huippu_tutti', -0.97], f: o5B },
  { id: '5C', alku: 'pasuunat', f: o5C }, { id: '5D', alku: 'triangeli_1', f: o5D }, { id: '5E', alku: 'fermaatti', f: o5E },
  { id: '6A', alku: 'lautanen_hiljaa', f: o6A }, { id: '6A2', alku: ['I_sellot', -2.6], f: o6A2 }, { id: '6B', alku: 'huokaus_a', f: o6B }, { id: '6B2', alku: 'huokaus_b', f: o6B2 },
  { id: '6B3', alku: ['nikottelu', -0.3], f: o6B3 }, { id: '6B4', alku: ['nikottelu_vastaus', -0.12], f: o6B2 },
];
