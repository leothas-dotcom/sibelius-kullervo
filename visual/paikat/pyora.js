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
//   6A aksentti_A_018 hehku sammuu, A_019 savu, A_020 käsi laskee · 6B huokaus_a, huokaus_b/aksentti_A_021 tikku vyölle, aksentti_A_022 lamppu 2×, nikottelu_vastaus 3×
import * as I from '../ilta.js';
import { talutus, juoksu, juoksuTikku, tikunKarki, TIKKU, vaanto, vaantoTaitto, piirraVanne, VANNE, PYORA_TALUTUS } from '../teot.js';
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
const uraKuva = () => kuva('harju_ura', 200, 30, (c, w, h) => { c.fillStyle = 'rgba(255,255,255,0.85)'; c.fillRect(0, h * 0.62, w, h * 0.22); c.fillStyle = 'rgba(118,92,150,0.75)'; c.fillRect(0, h * 0.30, w, h * 0.34); c.fillStyle = 'rgba(90,66,128,0.55)'; for (let i = 3; i < w; i += 16) c.fillRect(i, h * 0.34, 7, h * 0.26); });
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
  return harjuMaailma({ k: iltaK(t), ura: XM() + PYORA_X - 0.43, ...T }, t);
}
const otava = (x, y, w = 0.17) => ({ n: [1, 1, 1, 1, 1, 1, 1], x, y, w });
/** kolme erottuvaa valopistettä kylän kohdalla (17 km jäljellä): kamx + dx */
const kolmeValoa = (cx, dx, k = 1) => [-2.3, 0, 2.6].map((d, i) => [{ l: 'kehra', x: cx + dx + d, y: -9 + 1.9 + [0.1, 0.5, 0.2][i], z: 104.6, r: 0.34, v: [3.4 * k, 2.5 * k, 1.2 * k, k], pot: 1.0 }, { l: 'kehra', x: cx + dx + d, y: -9 + 1.9 + [0.1, 0.5, 0.2][i], z: 104.7, r: 1.2, v: [0.30 * k, 0.19 * k, 0.07 * k, 0.35 * k], pot: 2.0 }]);

// ------------------------------------------------------------------ 4A: tempaisu
const TAL_SEIS = () => { const s = talutus(0.25, { katse: 0.5 }); return { ...s, jE: [0.62, 0.28, 0], jT: [-0.62, 0.28, 0], ly: 3.82 }; };
// lumi: lähtee renkaiden alta kaarena oikealle; osa iskeytyy vasemman männyn runkoon (aksentti_A_007) ja jää siihen
function lumikaari(t, t0, tOsuma, x0, y0) {
  const out = [], d = t - t0, m = MANNYT.vasen, T = tOsuma - t0, g = 9.8;
  if (d < 0) return out;
  const vari = lumiVari(1.3);
  for (let i = 0; i < 170; i++) {
    const a = hash1(i * 3 + 1), b = hash1(i * 5 + 2), c = hash1(i * 7 + 3), te = 0.10 * c, dd = d - te; if (dd < 0) continue;
    if (i < 64) {   // runkoon osuvat
      const Ti = T - te + 0.45 * b * b, xx = m.x - 0.20 + 0.34 * a, yy = tieY(m.x) + 0.35 + 2.2 * Math.pow(c * b, 0.5), sx = x0 + (b - 0.5) * 0.8, sy = y0 + 0.1;
      if (dd < Ti) { const u = dd / Ti, x = lerp(sx, xx, u), y = lerp(sy, yy, u) + 0.5 * g * 0.55 * dd * (Ti - dd); out.push(pallo(x, y, m.z - 0.02 - 0.1 * a, 0.022 + 0.05 * b, vari, 0.95)); }
      else { const s = dd - Ti; out.push(pallo(xx, yy - 0.015 * Math.min(1, s), m.z - 0.02, 0.025 + 0.045 * b, vari, 0.9 * (i < 40 ? 1 : Math.exp(-s / 1.5)), 0.7)); if (s < 0.6) out.push(pallo(xx - 0.25 * s * (1 + a), yy - 1.2 * s * s, m.z - 0.1, 0.02 + 0.09 * s, vari, 0.5 * (1 - s / 0.6), 1.6)); }
    } else {   // vapaat: kaari ylös ja takaisin hankeen
      const vx = -0.6 + 3.2 * a, vy = 1.6 + 4.6 * b, x = x0 + (c - 0.5) * 1.1 + vx * dd, y = y0 + 0.05 + vy * dd - 0.5 * g * dd * dd;
      if (y > y0 - 0.02) out.push(pallo(x, y, -0.05 - 0.2 * c, 0.014 + 0.05 * c * c + 0.03 * dd, vari, 0.95));
    }
  }
  return out;
}
const o4A = (S, t, tr) => {
  const ti = aika('isku_h'), tos = S.cue('aksentti_A_007').aika, g = g3(), ka = tr >= ti + 0.14;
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
  const y = g.y, p = hahmo('a', tr, { x, y: y - 0.012, z: -0.05, asento: a, suunta: su, taakse: talutusPyora(su, vaihe) });
  const kam = kamera(g.kx + 0.35 * smoother(ti, ti + 4.5, t), tieY(XM()) + 2.3, { z: -10.6, sy: -0.08 });
  return { maailma: harju({ kam, kull: p.tasot, varjoMaa: y - 0.02, otava: otava(0.42 - 0.02 * smoother(ti, ti + 4.5, t), 0.62),
    lisat: [keloTaso(), jaljet3G(), lumikaari(t, ti, tos, g.x, y), I.pollahdys(g.x + 0.05, y - 0.02, -0.35, t, ti, 1.25, { n: 60, siemen: 6, vari: lumiVari(1.3), kesto: 2.0, yla: 1.5 }),
      hengita(p.suu, su, t, { vali: 1.25, koko: 1.1, alku: ti + 0.5 })] }, t), kam };
};

// ------------------------------------------------------------------ 4B: kasvot, valo silmässä
const o4B = (S, t, tr) => {
  const t0 = aika('kaiku_torvesta'), g = g3(), s = TAL_SEIS(), m = smoother(t0 + 0.9, t0 + 2.6, tr);
  const hen = Math.sin((tr - t0) * 2.9);
  const a = { ...s, s1: s.s1 + 1.2 * hen, s2: s.s2 + 1.8 * hen, paa: s.paa - 9 + 4 * (1 - m), kaanto: 0.6 };
  a.ilme = sekoita({ ...ILMEET.uhma, suuAukko: 0.2, katseY: -0.1 }, { ...ILMEET.ihmetys, suuAukko: 0.16, katseY: -0.15, luomiAukko: 0.85 }, m);
  const iso = { k: 2.0, x: 0.22, y: 1.33 };
  const p = hahmo('b', tr, { x: g.x, y: g.y - 0.012, asento: a, iso, taakse: talutusPyora(1, 0.2 - g.d / 5.6, iso), omavalo: 0.20 });
  const u = smooth(t0, t0 + 4.9, t), d = lerp(1.62, 1.42, u);
  const kam = kamera(g.x + 0.34, g.y + 1.43, { z: -d, sy: -0.02, aukko: 9 });
  // silmä: rigin otsapisteen alapuolella
  const e = [lerp(p.suu[0], p.otsa[0], 0.62) - 0.012, lerp(p.suu[1], p.otsa[1], 0.62) - 0.004];
  const q = 0.55 + 0.45 * smooth(t0 + 0.6, t0 + 1.6, tr) + 0.25 * isku(tr, t0 + 2.6, 0.4, 0.9);
  const d0 = 105 - kam.z, bx = kam.x + 0.50 * (16 / 9) * F * d0, by = -9 + 1.9, valot = [];
  [[-0.055, 0.0, 1.0], [0.0, 0.018, 1.15], [0.062, 0.004, 0.85]].forEach(([dx, dy, k], i) => valot.push({ l: 'kehra', x: bx + dx * (16 / 9) * F * d0, y: by + dy * F * d0, z: 104.8 - i * 0.01, r: 0.022 * F * d0 * k, v: [1.9 * q, 1.3 * q, 0.55 * q, 0.6 * q], pot: 0.3 }));
  const kiilto = [{ l: 'kehra', x: e[0], y: e[1], z: -0.01, r: 0.0042, v: [3.2 * q, 2.4 * q, 1.0 * q, Math.min(1, q)], pot: 0.6 }, { l: 'kehra', x: e[0], y: e[1], z: -0.012, r: 0.014, v: [0.5 * q, 0.34 * q, 0.10 * q, 0.35 * q], pot: 2.0 }];
  return { maailma: harju({ kam, kylaX: bx - kam.x, valot: 0.35, kull: p.tasot, varjoMaa: g.y - 0.02, lisat: [valot, kiilto, hengita(p.suu, 1, t, { vali: 1.7, koko: 0.45, k: 0.75, alku: t0 + 0.2 })],
    pisteet: [piste(g.x + 0.9, g.y + 1.6, -0.7, lin('#FFC27A'), 0.20 * q, 0.6)] }, t), kam };
};

// ------------------------------------------------------------------ 4C: juoksu pyörän kanssa
let MC = null; const kulkuC = () => (MC ||= (() => { const a = aika('kaiku_ylempana'); return matka([[a - 0.4, 0], [a + 0.25, 0], [a + 1.2, 1.3], [a + 3.0, 2.3], [aika('isku_2') + 0.3, 4.4]], g3().x); })());
const o4C = (S, t, tr) => {
  const m = kulkuC(), x = m.x(t), xr = m.x(tr), v = m.v(tr), t0 = aika('kaiku_ylempana'), dist = xr - g3().x;
  const j = smoother(0.9, 2.4, v), k = smooth(0.0, 0.7, v);
  let a = sekoitaAsento(TAL_SEIS(), talutus(dist / KAVELY_M, { katse: 0.4 }), k);
  if (j > 0) { const r = juoksu(dist / JUOKSU_M); a = sekoitaAsento(a, { ...a, ly: r.ly - 0.12, jE: r.jE, jT: r.jT, s1: r.s1 + 9, s2: r.s2 + 12 }, j); }
  a.ilme = sekoita({ ...ILMEET.ihmetys, suuAukko: 0.1 }, { ...ILMEET.paatos, suuAukko: 0.2, katseY: -0.15, kulmaKurtistus: 0.2 }, smoother(t0, t0 + 1.2, tr));
  a.paa -= 4 * smooth(t0 + 0.2, t0 + 1.2, tr);
  const y = lerp(g3().y, tieY(x) - 0.22, smooth(t0 + 0.3, t0 + 3, t));
  const p = hahmo('c', tr, { x, y: y - 0.012, asento: a, taakse: talutusPyora(1, 0.2 - g3().d / 5.6 + dist / 5.6), tuuli: -clamp(v / 6, 0.1, 1) });
  const kx = x + lerp(2.3, 1.0, smooth(t0, t0 + 5.6, t));
  const kam = kamera(kx, tieY(XM()) + 1.75, { z: lerp(-8.2, -6.6, smooth(t0, t0 + 5.6, t)), sy: -0.08 });
  return { maailma: harju({ kam, kull: p.tasot, varjoMaa: y - 0.02, lisat: [keloTaso(), jaljet3G(), ura(g3().x + 0.6, x - 0.4, G3.dy - 0.02, 0.66), lumiJaljessa(t, m, -0.45, 1.2, () => y),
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
let MD = null; const kulkuD = () => (MD ||= matka([[aika('isku_2') - 1, 7.6], [aika('isku_2') + 2.6, 9.4], [aika('jankutus'), 9.2], [aika('valike'), 7.6], [aika('valike') + 0.55, 0]], X_D()));
/** polkimien vaihe: painallus (vaihe .25 lähijalka, .75 kaukojalka) osuu iskuihin */
function poljinAvaimet(S) {
  const A = (n) => S.cue(n).aika;
  return [[aika('isku_2') - 1, -1.0], [aika('isku_2'), 0.25], [A('aksentti_B_037'), 0.75], [A('aksentti_B_038'), 1.75],
    [A('aksentti_A_009'), 2.25], [A('aksentti_A_010'), 2.75], [A('aksentti_A_011'), 3.25], [A('aksentti_A_012'), 4.25], [A('aksentti_A_012') + 0.6, 5.05],
    [aika('jankutus'), 6.25], [aika('viisi_iskua'), 7.25], [aika('viisi_iskua') + 0.44, 7.75], [aika('viisi_iskua') + 0.88, 8.25], [aika('viisi_iskua') + 1.32, 8.75], [aika('viisi_iskua') + 1.76, 9.25], [aika('valike'), 9.45], [aika('valike') + 1, 9.9]];
}
const poljin = (S, t) => { const P = poljinAvaimet(S); let i = 0; while (i < P.length - 2 && t >= P[i + 1][0]) i++; const [a, u] = P[i], [b, v] = P[i + 1]; return u + (v - u) * clamp((t - a) / (b - a), 0, 1); };
/** polkija alamäessä: lean = lisäkumara */
function polkija(S, tr, o = {}) {
  const ph = poljin(S, tr), a = TOIMINNOT.pyoraily(((ph % 1) + 1) % 1);
  const paino = Math.sin(2 * PI * ph);
  a.s1 += 13 + 4 * Math.abs(paino) + (o.s ?? 0); a.s2 += 17 + 5 * Math.abs(paino) + (o.s ?? 0) * 1.3; a.paa -= 16 + (o.s ?? 0) * 0.6; a.kaula -= 4; a.lx += 0.22; a.ly += 0.10 * paino;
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
const o4D = (S, t, tr) => {
  const m = kulkuD(), x = m.x(t), t0 = aika('isku_2'), v = m.v(tr), y = tieY(x) - 0.02;
  const nyk = isku(tr, t0, 0.1, 0.25) + isku(tr, S.cue('aksentti_B_037').aika, 0.1, 0.25) + isku(tr, S.cue('aksentti_B_038').aika, 0.1, 0.25);
  const { a, ph } = polkija(S, tr, { s: 4 * nyk });
  const p = hahmo('d', tr, { x, y: y - 0.012 - 0.015 * nyk, asento: a, tuuli: -1 });
  const u = smooth(t0, t0 + 3, t);
  const kam = kamera(x + lerp(0.55, 0.85, u), y + 1.12, { z: lerp(-4.6, -4.2, u), sy: -0.02, kall: -0.10, aukko: 4 });
  const ryoppy = [t0, S.cue('aksentti_B_037').aika, S.cue('aksentti_B_038').aika].map((ti, i) => I.pollahdys(m.x(ti) - 0.55 + 4.0 * Math.max(0, t - ti), tieY(x), -0.15, t, ti, 0.55, { n: 34, siemen: 11 + i, vari: lumiVari(1.4), kesto: 0.9, vx: -1.6 }));
  return { maailma: harju({ kam, ura: x - 0.43, kull: p.tasot, varjoMaa: y, otava: otava(0.34, 0.74, 0.15), lisat: [kolmeValoa(x, 27, 0.6), lumiJaljessa(t, m, -0.45, 1.5, tieY), ryoppy, hengita(p.suu, -1, t, { vali: 0.75, koko: 0.7 }), vilahdukset(x, kam)], valot: 0.3, kylaX: 27 + (x - kam.x) }, t), kam };
};

// ------------------------------------------------------------------ 4E: ketju lähikuvassa
const BB = [0, 1.15], TAKA = [-1.78, 1.42], R1 = 0.43, R2 = 0.17;
/** ketju lenkkeinä: ylävedon riippuma sag (yks.), värinä, hyppy (nousu hampaiden päältä) */
function piirraKetju(c, P, Hp, o) {
  const { siirto, sagY, sagA, varina, hyppy, faasi } = o, pts = [];
  const ala = (u) => [lerp(TAKA[0], BB[0], u), lerp(TAKA[1] - R2, BB[1] - R1, u) - sagA * Math.sin(PI * u)];
  const yla = (u) => [lerp(BB[0], TAKA[0], u), lerp(BB[1] + R1, TAKA[1] + R2, u) - sagY * Math.sin(PI * u) + varina * Math.sin(3 * PI * u + faasi) * Math.sin(PI * u) + hyppy * Math.pow(1 - u, 1.4)];
  for (let i = 0; i <= 20; i++) pts.push(ala(i / 20));
  for (let i = 0; i <= 16; i++) { const k = -PI / 2 + PI * i / 16; pts.push([BB[0] + R1 * Math.cos(k), BB[1] + R1 * Math.sin(k) + hyppy * smooth(0, 1, (Math.sin(k) + 0.2) / 1.2)]); }
  for (let i = 0; i <= 24; i++) pts.push(yla(i / 24));
  for (let i = 0; i <= 10; i++) { const k = PI / 2 + PI * i / 10; pts.push([TAKA[0] + R2 * Math.cos(k), TAKA[1] + R2 * Math.sin(k)]); }
  const L = [0]; for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const tot = L[L.length - 1], vali = tot / Math.round(tot / 0.135);
  const at = (s) => { s = ((s % tot) + tot) % tot; let i = 1; while (i < L.length - 1 && L[i] < s) i++; const u = (s - L[i - 1]) / (L[i] - L[i - 1] || 1); return [lerp(pts[i - 1][0], pts[i][0], u), lerp(pts[i - 1][1], pts[i][1], u)]; };
  const n = Math.round(tot / vali);
  for (let pass = 0; pass < 2; pass++) for (let i = 0; i < n; i++) {
    const s = i * vali + siirto, a = P(...at(s)), b = P(...at(s + vali));
    const ulko = i % 2 === pass % 2; if ((pass === 0) !== (i % 2 === 0)) continue; void ulko;
    c.lineCap = 'round'; c.strokeStyle = '#14141C'; c.lineWidth = (pass ? 0.075 : 0.095) * Hp; c.beginPath(); c.moveTo(...a); c.lineTo(...b); c.stroke();
    c.strokeStyle = pass ? '#8E93A8' : '#B9BECF'; c.lineWidth = (pass ? 0.028 : 0.046) * Hp; c.beginPath(); c.moveTo(...a); c.lineTo(...b); c.stroke();
    c.fillStyle = '#E6EAF6'; c.beginPath(); c.arc(a[0], a[1], 0.014 * Hp, 0, 2 * PI); c.fill();
  }
}
function hammasratas(c, P, Hp, C, r, n, kulma, lw) {
  c.save(); c.fillStyle = KV.teras; c.strokeStyle = KV.viiva; c.lineWidth = 0.018 * Hp; c.beginPath();
  for (let i = 0; i <= n * 4; i++) { const k = kulma + 2 * PI * i / (n * 4), rr = (i % 4 < 2 ? r + 0.055 : r - 0.015), p = P(C[0] + rr * Math.cos(k), C[1] + rr * Math.sin(k)); i ? c.lineTo(...p) : c.moveTo(...p); }
  c.closePath(); c.fill(); c.stroke();
  const o = P(...C); c.globalCompositeOperation = 'source-atop'; c.fillStyle = KV.terasV; c.beginPath(); c.arc(o[0], o[1], (r - lw) * Hp, 0, 2 * PI); c.fill(); c.globalCompositeOperation = 'source-over';
  if (r > 0.3) for (let i = 0; i < 5; i++) { const k = kulma + 2 * PI * i / 5, p = P(C[0] + r * 0.45 * Math.cos(k), C[1] + r * 0.45 * Math.sin(k)); c.fillStyle = '#3A3C46'; c.beginPath(); c.arc(p[0], p[1], 0.075 * Hp, 0, 2 * PI); c.fill(); }
  c.fillStyle = KV.teras; c.beginPath(); c.arc(o[0], o[1], 0.09 * Hp, 0, 2 * PI); c.fill(); c.stroke(); c.restore();
}
const ketjunTila = (S, tr) => {
  const osu = ['aksentti_A_009', 'aksentti_A_010', 'aksentti_A_011'].map((n) => S.cue(n).aika), th = S.cue('aksentti_A_012').aika;
  let kirea = 0, varina = 0;
  for (const ti of osu) { kirea = Math.max(kirea, tr < ti ? smooth(ti - 0.07, ti, tr) : 1 - smoother(ti + 0.18, ti + 0.45, tr)); if (tr >= ti) varina += 0.075 * Math.exp(-(tr - ti) / 0.16); }
  const ennen = smoother(th - 1.3, th - 0.1, tr); kirea = Math.max(kirea, ennen);
  varina += 0.022 * ennen * (tr < th ? 1 : 0);
  const d = tr - th, hyppy = d < 0 ? 0 : d < 0.34 ? 0.34 * Math.sin(PI * d / 0.34) : 0.07 * Math.abs(Math.sin((d - 0.34) * 15)) * Math.exp(-(d - 0.34) / 0.3);
  if (d >= 0) { varina += 0.11 * Math.exp(-d / 0.45); }
  return { sagY: 0.20 * (1 - kirea), sagA: 0.16 + 0.10 * (d > 0 ? smooth(0, 0.5, d) : 0), varina, hyppy, faasi: tr * 61 };
};
/** pyörä, jonka ketju on piirretty lenkkeinä; kaukojalkaa ei näy pyörän edessä */
function pyoraKetjulla(S, tr, iso, vaihe) {
  return (c) => {
    const k = kuvaKoord(iso), P = k.P, Hp = k.Hp, q = new OffscreenCanvas(HKW, HKH), x = q.getContext('2d'), pv = { x: k.X0, y: k.Y0, korkeus: 7.5 * Hp, vaihe };
    piirraPyora(x, { ...pv, osa: 'taka' });
    // rigin suorat ketjuviivat pois, takahaarukan putki takaisin
    x.globalCompositeOperation = 'destination-out'; x.lineWidth = 0.13 * Hp; x.lineCap = 'butt';
    for (const [a, b] of [[[0, 1.56], [-1.78, 1.58]], [[0, 0.74], [-1.78, 1.26]]]) { x.beginPath(); x.moveTo(...P(...a)); x.lineTo(...P(...b)); x.stroke(); }
    x.beginPath(); x.arc(...P(...BB), 0.50 * Hp, 0, 2 * PI); x.fill(); x.globalCompositeOperation = 'source-over';
    x.lineCap = 'round'; for (const [v, w] of [[KV.viiva, 0.12], [KV.pyora, 0.085]]) { x.strokeStyle = v; x.lineWidth = w * Hp; x.beginPath(); x.moveTo(...P(...TAKA)); x.lineTo(...P(...BB)); x.lineTo(...P(-0.42, 2.4)); x.moveTo(...P(...BB)); x.lineTo(...P(0.8, 1.99)); x.stroke(); }
    hammasratas(x, P, Hp, BB, R1 - 0.01, 30, -2 * PI * vaihe, 0.09); hammasratas(x, P, Hp, TAKA, R2 - 0.01, 12, -2 * PI * vaihe * 2.6, 0.05);
    piirraKetju(x, P, Hp, { ...ketjunTila(S, tr), siirto: vaihe * 2 * PI * R1 });
    piirraPyora(x, { ...pv, osa: 'etu' });
    c.drawImage(q, 0, 0);
  };
}
const o4E = (S, t, tr) => {
  const m = kulkuD(), x = m.x(t), y = tieY(x) - 0.02, t0 = S.cue('aksentti_A_009').aika, th = S.cue('aksentti_A_012').aika, ph = poljin(S, tr), vaihe = ((ph % 1) + 1) % 1;
  const a = TOIMINNOT.pyoraily(vaihe); a.pyora = 0; a.lx += 0.22; a.s1 += 14; a.s2 += 18; a.jT = a.jE;   // kaukojalka jää lähijalan taakse
  const iso = { k: 2.0, x: -0.14, y: 0.46 };
  const p = hahmo('e', tr, { x, y, asento: a, iso, taakse: pyoraKetjulla(S, tr, iso, vaihe), tuuli: -1, omavalo: 0.30 });
  const nyk = ['aksentti_A_009', 'aksentti_A_010', 'aksentti_A_011'].reduce((s, n) => s + isku(t, S.cue(n).aika, 0.04, 0.12), 0) + 1.8 * isku(t, th, 0.04, 0.18);
  const u = smooth(t0, t0 + 5, t), d = lerp(1.02, 0.90, u) - 0.14 * smoother(th - 0.7, th, t);
  const kam = kamera(x + lerp(-0.14, -0.08, smoother(th - 0.9, th, t)), y + 0.34 + 0.004 * nyk * Math.sin(t * 70), { z: -d, sy: 0.0, kall: -0.10, aukko: 7 });
  // vauhti: lumi suhahtaa takana ja edessä
  const viirut = []; for (let i = 0; i < 46; i++) { const c = hash1(i * 7 + 3), z = i % 3 ? 0.35 + 0.4 * c : -0.18 - 0.1 * c, L = 3.2, xx = Math.floor((x - hash1(i * 5) * L) / L) * L + hash1(i * 5) * L + L / 2 + (c - 0.5); const yy = y + 0.02 + 0.45 * hash1(i * 11) ** 2 + 0.2 * (xx - x) * -0.1; viirut.push({ l: 'kehra', x: xx, y: yy, z, r: 0.055, ry: 0.004, v: [...lumiVari(1.4), 0.55], pot: 0.8, lisa: 0 }); }
  const tikut = []; for (let i = 0; i < 14; i++) { const d = t - th; if (d < 0 || d > 0.4) continue; const a = PI * (0.25 + 0.9 * hash1(i * 3 + 31)), v = 0.6 + 1.1 * hash1(i * 5); tikut.push({ l: 'kehra', x: x + Math.cos(a) * v * d, y: y + 0.40 + Math.sin(a) * v * d - 3 * d * d, z: -0.05, r: 0.0045, v: [1.4, 1.5, 1.9, 1 - d / 0.4], pot: 0.6, lisa: 0 }); }
  return { maailma: harju({ kam, ura: x - 0.43, kull: p.tasot, varjoMaa: y, lisat: [viirut, tikut], pisteet: [piste(x + 0.35, y + 0.8, -0.6, lin('#BFD0FF'), 0.5, 0.8)] }, t), kam };
};

// ------------------------------------------------------------------ 4F: huojunta, ketju poikki, kaatuminen lumen taakse
const huojunta = (t) => { const j = aika('jankutus'), v = aika('viisi_iskua'); return (0.012 + 0.020 * smooth(j, v, t) + 0.085 * smooth(v, aika('valike'), t)) * smooth(j - 0.2, j + 0.4, t) * Math.sin((t - v) * PI / 0.44 + PI / 2); };
const o4F = (S, t, tr) => {
  const m = kulkuD(), x = m.x(t), xr = m.x(tr), y = tieY(x) - 0.02, j = aika('jankutus'), v = aika('viisi_iskua'), tk = aika('valike');
  const vas = [0, 1, 2, 3, 4].reduce((s, i) => s + isku(tr, v + 0.44 * i, 0.12, 0.2) * (0.6 + 0.2 * i), 0);
  const kat = smoother(tk, tk + 0.45, tr);
  const { a, ph } = polkija(S, tr, { s: 5 * vas, ilme: sekoita({ ...ILMEET.uhma, suuAukko: 0.08, leukaAlas: 0, katseY: -0.1 }, { ...ILMEET.ihmetys, suuAukko: 0.6, leukaAlas: 0.3, luomiAukko: 0.95 }, smooth(tk, tk + 0.12, tr)) });
  a.paa += 10 * smooth(v, v + 0.4, tr) * (1 - kat);
  a.s1 += 22 * kat; a.s2 += 26 * kat; a.lx += 0.45 * kat;
  const kier = huojunta(tr) * (1 - smooth(tk, tk + 0.2, tr)) - 0.34 * Math.pow(smooth(tk + 0.04, tk + 0.45, tr), 1.3);
  const p = hahmo('f', tr, { x, y: y - 0.012 + 0.10 * kat * (1 - kat) * 2, asento: a, tuuli: -1, kier, kesk: [x + 0.63 * kat, y], alfa: 1 - smooth(tk + 0.22, tk + 0.5, tr), avain: 'f' });
  const u = smooth(j, tk, t), cx = lerp(x + 0.45, m.x(tk) + 0.9, smoother(tk - 0.1, tk + 0.6, t));
  const kam = kamera(cx, tieY(cx) + 1.02, { z: lerp(-3.9, -3.45, u) - 0.5 * smoother(tk, tk + 1.3, t), sy: -0.02, kall: -0.10 * (1 - smoother(tk + 0.2, tk + 1.2, t)), aukko: 4 });
  const mutka = (xx) => huojunta(j + (xx - m.x(j)) / 8.4 * 1.0) * 1.6;
  const ketjuPala = tr > tk ? [{ l: 'kuva', kuva: kuva('pyora_ketjupala', 400, 80, (c, w, h) => { const P = (a, b) => [20 + a * 300, h / 2 - b * 300]; piirraKetjuPala(c, P, [[0, 0], [0.3, 0.08], [0.7, -0.05], [1.15, 0.02]], 300); }), x: m.x(tk) - 0.2 - 1.3 * (t - tk), y: tieY(x) + 0.25 + 2.6 * (t - tk) - 4.9 * (t - tk) ** 2, z: -0.3, w: 0.40, h: 0.08, kier: 7 * (t - tk), kesk: [m.x(tk) - 0.2 - 1.3 * (t - tk), tieY(x) + 0.29 + 2.6 * (t - tk) - 4.9 * (t - tk) ** 2] }] : [];
  const bx = m.x(Math.min(t, tk + 0.55)) + 0.25, by = tieY(bx);
  const pilvi = [isoPilvi(bx, by + 0.15, t, tk + 0.05, 1), isoPilvi(bx + 0.1, by + 0.35, t, tk + 0.14, 0.9), I.pollahdys(bx - 0.2, by, -0.5, t, tk + 0.08, 1.5, { n: 90, siemen: 8, vari: lumiVari(1.4), kesto: 2.4, yla: 1.3 }), I.pollahdys(bx + 0.5, by, -0.45, t, tk + 0.36, 1.1, { n: 50, siemen: 18, vari: lumiVari(1.4), kesto: 2.0, yla: 1.2 })];
  return { maailma: harju({ kam, ura: x - 0.43 - 4, kull: p.tasot, varjoMaa: y, otava: otava(0.40, 0.74, 0.15), lisat: [ura(cx - 5, Math.min(x - 0.43, cx + 5), -0.02, 0.72, (xx) => (xx > m.x(j) ? mutka(xx) : 0)), lumiJaljessa(t, m, -0.45, 1.5, tieY), ketjuPala, pilvi, hengita(p.suu, -1, t, { vali: 0.7, koko: 0.7 }), t < tk + 0.2 ? vilahdukset(cx, kam) : []], valot: 0.3, kylaX: 30 }, t), kam };
};
function piirraKetjuPala(c, P, pts, mk) {
  c.lineCap = 'round';
  for (let i = 0; i + 1 < pts.length; i++) for (let j = 0; j < 4; j++) { const a = P(lerp(pts[i][0], pts[i + 1][0], j / 4), lerp(pts[i][1], pts[i + 1][1], j / 4)), b = P(lerp(pts[i][0], pts[i + 1][0], (j + 0.85) / 4), lerp(pts[i][1], pts[i + 1][1], (j + 0.85) / 4)); c.strokeStyle = '#14141C'; c.lineWidth = 0.075 * mk; c.beginPath(); c.moveTo(...a); c.lineTo(...b); c.stroke(); c.strokeStyle = j % 2 ? '#8E93A8' : '#C4C9DA'; c.lineWidth = 0.032 * mk; c.beginPath(); c.moveTo(...a); c.lineTo(...b); c.stroke(); }
}
/** iso lumipilvi, joka peittää kaatumisen: nousee nopeasti, laskeutuu hitaasti */
function isoPilvi(x, y, t, t0, k) {
  const d = t - t0; if (d < -0.05 || d > 6) return [];
  const out = [], nousu = smooth(-0.05, 0.14, d), haip = 1 - smoother(0.9, 4.6, d), leva = 1 - Math.exp(-Math.max(0, d) / 0.3);
  for (let i = 0; i < 150; i++) { const a = hash1(i * 3 + 5) - 0.5, a2 = hash1(i * 11 + 4) - 0.5, b = hash1(i * 5 + 9), c = hash1(i * 7 + 1);
    out.push({ l: 'kehra', x: x + (a + a2) * (1.1 + 1.3 * leva) + 0.12 * d, y: y + (0.05 + 1.45 * b * b) * (0.5 + 0.5 * leva) * (1 - 0.55 * smooth(0.8, 4.0, d)) * (1 - Math.abs(a + a2) * 0.6), z: -0.55 - 0.0005 * i, r: (0.12 + 0.24 * c) * (0.7 + 0.5 * leva), ry: (0.09 + 0.19 * c) * (0.7 + 0.5 * leva), v: [...(i % 3 ? lumiVari(1.3) : [0.66, 0.72, 0.94]), Math.min(1, k) * nousu * haip * 0.8], pot: 1.15, lisa: 0 }); }
  for (let i = 0; i < 110; i++) { const a = hash1(i * 13 + 2) - 0.5, b = hash1(i * 17 + 3), X = x + a * (1.0 + 2.6 * leva) + 0.2 * d, Y = y + (0.2 + 1.9 * b) * leva - 0.55 * d * d; if (Y > y && d > 0 && d < 2.6) out.push(pallo(X, Y, -0.75, 0.010 + 0.022 * hash1(i), [0.75, 0.80, 1.0], 0.9 * (1 - d / 2.6), 0.8)); }
  return out;
}
// ------------------------------------------------------------------ 4G–4I1: kaatumapaikka
const X_C = () => kulkuD().x(aika('valike') + 0.45) + 0.2;
const PK = { w: 1400, h: 900, ox: 600, oy: 860, u: HKK / 7.5, pm: 1.8 / HKK };
/** runko ilman etupyörää: haarukka näkyy, vanne on poissa tai erillinen */
function runkoIlmanEtua(c) {
  const u = PK.u, P = (x, y) => [PK.ox + x * u, PK.oy - y * u];
  piirraPyora(c, { x: PK.ox, y: PK.oy, korkeus: HKK, vaihe: 0.2 });
  c.save(); c.globalCompositeOperation = 'destination-out'; c.beginPath(); c.arc(...P(2.64, 1.42), 1.56 * u, 0, 2 * PI); c.fill(); c.restore();
  c.lineCap = 'round'; for (const [v, w] of [[KV.viiva, 0.17], [KV.teras, 0.11]]) { c.strokeStyle = v; c.lineWidth = w * u; c.beginPath(); c.moveTo(...P(2.10, 3.32)); c.lineTo(...P(2.54, 1.75)); c.lineTo(...P(2.66, 1.36)); c.stroke(); }
}
const runkoKuva = () => kuva('pyora_runko_ilman', PK.w, PK.h, runkoIlmanEtua);
const vanneKuva = (nimi, taitto) => kuva('pyora_vanne_' + nimi, 700, 700, (c, w, h) => piirraVanne(c, { x: w / 2, y: h / 2, H: w / 4.4, taitto }));
const vanneTaso = (nimi, taitto, x, y, z, kier = 0, sy = 1) => ({ l: 'kuva', kuva: vanneKuva(nimi, taitto), x, y: y - 2.2 * H * sy, z, w: 4.4 * H, h: 4.4 * H * sy, kier, kesk: [x, y], omavalo: 0.3, til: 0.25 });
// pyörivät puolat ja heijastin takapyörässä
const pyorivat = () => kuva('pyora_pyorivat', 420, 420, (c, w) => { const C = w / 2, R = w / 2 - 6; c.lineCap = 'round'; for (const k of [0, 1.25, 2.3, 3.6, 4.9]) { c.strokeStyle = 'rgba(214,224,248,0.8)'; c.lineWidth = 4; c.beginPath(); c.moveTo(C, C); c.lineTo(C + Math.cos(k) * R * 0.92, C + Math.sin(k) * R * 0.92); c.stroke(); } c.fillStyle = '#F2D08A'; c.beginPath(); c.roundRect(C + R * 0.52, C - 9, R * 0.24, 18, 7); c.fill(); });
/** kaatunut pyörä: etupää kinoksessa, takapyörä ilmassa pyörien. kierto = takapyörän kulma */
function kaatunut(x, y, kierto) {
  const th = -0.34, u = H, etu = [x + 2.64 * u, y + 1.12 * u];   // etunapa: uponnut hankeen
  const R = (ux, uy) => { const dx = (ux - 2.64) * u, dy = (uy - 1.42) * u; return [etu[0] + dx * Math.cos(th) - dy * Math.sin(th), etu[1] + dx * Math.sin(th) + dy * Math.cos(th)]; };
  const x0 = x + (PK.w / 2 - PK.ox) * PK.pm, y0 = y - (PK.h - PK.oy) * PK.pm - 0.36 * u;
  const runko = { l: 'kuva', kuva: runkoKuva(), x: x0, y: y0, z: 0.04, w: PK.w * PK.pm, h: PK.h * PK.pm, kier: th, kesk: etu, omavalo: 0.3, til: 0.35 };
  const taka = R(-1.78, 1.42);
  const spin = { l: 'kuva', kuva: pyorivat(), x: taka[0], y: taka[1] - 1.34 * u, z: 0.03, w: 2.68 * u, h: 2.68 * u, kier: kierto, kesk: taka, omavalo: 0.6 };
  return [runko, spin, vanneTaso('mutka2', 0.55, etu[0] + 0.02, etu[1], 0.02, -0.5)];
}
const kinos = (x, y, z, w0, h, s = 1, w = w0 * 1.55) => ({ l: 'kuva', kuva: kuva('pyora_kinos' + s, 700, 260, (c, cw, ch) => { const R = rnd(s * 9); c.fillStyle = lg(c, 0, 0, 0, ch, [[0, '#EEEBFC'], [0.45, '#C4BCE4'], [1, '#A99CCE']]); c.beginPath(); c.moveTo(0, ch); c.bezierCurveTo(cw * 0.08, ch * 0.55, cw * 0.18, ch * 0.50, cw * 0.28, ch * 0.34); c.bezierCurveTo(cw * 0.40, ch * 0.02, cw * 0.58, ch * 0.10, cw * 0.68, ch * 0.36); c.bezierCurveTo(cw * 0.80, ch * 0.34, cw * 0.92, ch * 0.60, cw, ch); c.closePath(); c.fill(); c.save(); c.clip(); const hv = lg(c, 0, ch * 0.86, 0, ch, [[0, 'rgba(0,0,0,0)'], [1, 'rgba(0,0,0,1)']]); for (let i = 0; i < 26; i++) { c.fillStyle = al(i % 2 ? '#FFFFFF' : '#8C7CB4', 0.22); c.beginPath(); c.ellipse(cw * R(), ch * (0.35 + 0.65 * R()), cw * (0.03 + 0.06 * R()), ch * 0.05, 0, 0, 2 * PI); c.fill(); } c.restore(); c.globalCompositeOperation = 'destination-out'; c.fillStyle = hv; c.fillRect(0, 0, cw, ch); c.globalCompositeOperation = 'source-over'; }), x, y: y - 0.05, z, w, h, sumuK: 0, savy: [0.92, 0.92, 0.98], omavalo: 0.12 });
const ISTUU_HANGESSA = () => ({ ...ASENNOT.seisoo, istuinLaji: 'ei', ly: 0.92, lx: -0.1, s1: 8, s2: 16, kaula: 10, paa: 12, kaanto: 0.6,
  jE: [2.55, 0.34, -28], jT: [2.05, 0.30, -10], vE: [28, 40, 6], vT: [42, 36, 4], kE: 0.3, kT: 0.3, zT: 1 });
const o4G = (S, t, tr) => {
  const m = kulkuD(), tk = aika('valike'), t0 = aika('valike_syke'), tj = aika('valike_jyrina'), tl = aika('valike_katko'), cx = X_C(), y = tieY(cx) - 0.04;
  const d = t - tk, kierto = -(2.6 * 3.0) * 2.2 * (1 - Math.exp(-d / 2.2));
  const hx = cx - 1.20, n = smoother(tj + 0.9, tj + 2.2, tr), ylos = smoother(tj + 2.6, tj + 3.6, tr);
  const a = ISTUU_HANGESSA(); const hen = Math.sin((tr - t0) * 3.6) * (1 - 0.4 * smooth(tj, tl, tr));
  a.s1 += 2.4 * hen - 6 * n; a.s2 += 3.4 * hen - 9 * n; a.paa = lerp(30, 16, n) - 24 * ylos; a.kaula = lerp(20, 12, n) - 8 * ylos;
  a.ilme = sekoita(sekoita({ ...ILMEET.tyhja, luomiAukko: 0.25, suuAukko: 0.3, katseY: 0.6 }, { ...ILMEET.paatos, katseY: 0.5 }, n), { ...ILMEET.paatos, katseY: -0.05, suuKaari: -0.1 }, ylos);
  const p = hahmo('g', tr, { x: hx, y: y - 0.10, z: -0.06, asento: a, kuura: 0.55, tuuli: -0.1 });
  const u = smoother(t0, tl, t);
  const kam = kamera(cx - lerp(0.20, 0.32, u), y + lerp(0.95, 0.82, u), { z: lerp(-5.4, -3.9, u), sy: -0.08, aukko: 4 });
  return { maailma: harju({ kam, ura: cx - 9, kull: p.tasot, varjoMaa: y - 0.02, otava: otava(0.40, 0.72, 0.15), valot: 0.3, kylaX: 30,
    lisat: [ura(cx - 6, hx - 0.5, -0.04, 0.72, (xx) => 0.07 * Math.sin((xx - cx) * 3.4)), kaatunut(cx, y, kierto), kinos(cx + 0.66, y - 0.01, -0.02, 0.85, 0.26, 2), kinos(hx + 0.05, y - 0.08, -0.09, 1.20, 0.24, 3),
      isoPilvi(cx - 0.6, tieY(cx), t, tk + 0.05, 1), hengita(p.suu, 1, t, { vali: 1.5, koko: 0.9, alku: tj })] }, t), kam };
};
// ------------------------------------------------------------------ 4H: vääntö
function vaantoV(S, tr) {
  const a = S.cue('aksentti_A_013').aika, b = S.cue('aksentti_A_014').aika, t0 = aika('valike_katko');
  let v = lerp(0.06, 0.22, smoother(t0, a - 0.35, tr));
  v -= 0.07 * smooth(a - 0.35, a - 0.12, tr) * (1 - smooth(a - 0.12, a, tr));
  v = lerp(v, 0.56, smooth(a - 0.12, a + 0.05, tr));
  v -= 0.12 * smoother(a + 0.18, b - 0.22, tr);
  v = lerp(v, 1.0, smooth(b - 0.13, b + 0.05, tr));
  return v;
}
function siruLento(x, y, t, t0, s) {
  const out = [], d = t - t0; if (d < 0 || d > 1.2) return out;
  for (let i = 0; i < 9; i++) { const a = 2 * PI * hash1(i * 3 + s), v = 1.2 + 1.8 * hash1(i * 5 + s), X = x + Math.cos(a) * v * d, Y = y + Math.sin(a) * v * d * 0.8 + 0.8 * d - 4.6 * d * d;
    out.push({ l: 'kuva', kuva: kuva('pyora_puola', 160, 14, (c, w, h) => { c.strokeStyle = '#2C2825'; c.lineWidth = 9; c.beginPath(); c.moveTo(4, h / 2); c.lineTo(w - 4, h / 2); c.stroke(); c.strokeStyle = '#D8DCEA'; c.lineWidth = 4; c.beginPath(); c.moveTo(6, h / 2); c.lineTo(w - 6, h / 2); c.stroke(); }), x: X, y: Y, z: -0.2, w: 0.14 + 0.08 * hash1(i + s), h: 0.012, kier: a + d * (9 - 18 * hash1(i * 9)), kesk: [X, Y], omavalo: 0.7 }); }
  return out;
}
const vanneHahmossa = (iso, taitto) => (c) => { const k = kuvaKoord(iso); piirraVanne(c, { x: k.X0 + VANNE.x * k.Hp, y: k.Y0 - VANNE.y * k.Hp, H: k.Hp, taitto }); };
const o4H = (S, t, tr) => {
  const t0 = aika('valike_katko'), a13 = S.cue('aksentti_A_013').aika, a14 = S.cue('aksentti_A_014').aika, cx = X_C(), y = tieY(cx) - 0.04;
  const v = vaantoV(S, tr), a = vaanto(v), hx = cx - 0.55;
  const ihm = smoother(a14 + 0.45, a14 + 1.3, tr);
  a.ilme = sekoita(sekoita({ ...ILMEET.paatos, katseY: 0.5 }, { ...ILMEET.raivo, suuAukko: 0.45, katseY: 0.4, luomiAukko: 0.3 }, smooth(a13 - 0.45, a13, tr)), { ...ILMEET.ihmetys, suuAukko: 0.3, katseY: 0.55, luomiAukko: 0.9 }, ihm);
  a.s1 -= 4 * ihm; a.s2 -= 7 * ihm;
  const iso = { k: 1.8, x: 0.22, y: 0.82 };
  const p = hahmo('h', tr, { x: hx, y: y - 0.06, z: -0.02, asento: a, iso, taakse: vanneHahmossa(iso, vaantoTaitto(v)), kuura: 0.5 });
  const nyk = isku(t, a13, 0.04, 0.2) + isku(t, a14, 0.04, 0.3);
  const kam = kamera(hx + 0.25, y + 0.86, { z: lerp(-1.75, -1.62, smooth(t0, a14 + 1, t)) - 0.05 * nyk, sy: 0.0, aukko: 8 });
  const wx = hx + VANNE.x * H, wy = y - 0.06 + VANNE.y * H;
  return { maailma: harju({ kam, ura: cx - 9, kull: p.tasot, varjoMaa: y - 0.06, lisat: [pyoraMakaa(cx + 0.95, y), kinos(hx - 0.05, y - 0.11, -0.08, 1.2, 0.20, 3), siruLento(wx, wy, t, a13, 3), siruLento(wx, wy + 0.05, t, a14, 17),
    hengita(p.suu, 1, t, { vali: 1.6, koko: 0.55, k: 0.8, alku: a14 + 0.2 })], pisteet: [piste(hx + 0.7, y + 1.5, -0.8, lin('#BFD0FF'), 0.55, 0.9)] }, t), kam };
};
/** runko ilman etupyörää hangessa haarukan varassa */
const pyoraMakaa = (x, y) => [{ l: 'kuva', kuva: runkoKuva(), x: x + (PK.w / 2 - PK.ox) * PK.pm, y: y - (PK.h - PK.oy) * PK.pm - 0.02, z: 0.2, w: PK.w * PK.pm, h: PK.h * PK.pm, kier: -0.30, kesk: [x - 0.43, y], omavalo: 0.22, til: 0.35 }, kinos(x + 0.66, y - 0.04, 0.16, 0.8, 0.30, 2)];
// ------------------------------------------------------------------ 4I1: kädet irti
const o4I = (S, t, tr) => {
  const t0 = aika('fis_huokaukset'), cx = X_C(), y = tieY(cx) - 0.04, hx = cx - 0.55;
  const irti = smoother(t0, t0 + 1.3, tr), paa = smoother(t0 + 0.7, t0 + 2.6, tr);
  const huo = Math.sin(PI * clamp((tr - t0 - 1.6) / 1.9, 0, 1));
  const a = sekoitaAsento(vaanto(1), { ...ASENNOT.polvillaan }, irti);
  a.s1 += 4 * paa - 4 * huo; a.s2 += 7 * paa - 6 * huo; a.paa = lerp(a.paa, 34, paa); a.kaula = lerp(a.kaula, 26, paa);
  a.ilme = sekoita({ ...ILMEET.ihmetys, suuAukko: 0.25, katseY: 0.55 }, { ...ILMEET.suru, katseY: 0.6, luomiAukko: 0.28 }, smoother(t0 + 0.3, t0 + 2.2, tr));
  const p = hahmo('i', tr, { x: hx, y: y - 0.06, z: -0.02, asento: a, kuura: 0.45 });
  // vanne putoaa käsistä hankeen ja jää nojalleen
  const u = smoother(t0 + 0.15, t0 + 0.75, t), wx = lerp(hx + VANNE.x * H, hx + 0.72, u), wy = lerp(y - 0.06 + VANNE.y * H, y + 0.16, u * u);
  const kam = kamera(hx + 0.55, y + 0.85, { z: lerp(-3.0, -3.5, smoother(t0, t0 + 4.2, t)), sy: -0.03, aukko: 5 });
  return { maailma: harju({ kam, ura: cx - 9, kull: p.tasot, varjoMaa: y - 0.06, otava: otava(0.34, 0.74, 0.15), valot: 0.3, kylaX: 30,
    lisat: [pyoraMakaa(cx + 0.95, y), vanneTaso('poikki', 1, wx, wy, -0.05, -0.55 * u), kinos(wx + 0.02, y - 0.13, -0.07, 0.62, 0.22, 2), kinos(hx - 0.05, y - 0.11, -0.08, 1.2, 0.20, 3),
      hengita(p.suu, 1, t, { vali: 2.8, koko: 1.25, k: 1.0, alku: t0 + 1.9 })] }, t), kam };
};
// ------------------------------------------------------------------ 4I2: pyörä mäntyä vasten, käsi satulalla ja irti
const rikki = (o = {}) => pyoraNojaa(XM() + PYORA_X, 0.14, true, { y: tieY(XM()) - 0.02, heilahdus: o.heilahdus ?? 0.05, omavalo: 0.22 });
const o4I2 = (S, t, tr) => {
  const t0 = S.cue('aksentti_B_052').aika, loppu = aika('kasvu_h'), y = tieY(XM()), x = XM() - 0.28;
  const irti = smoother(loppu - 2.1, loppu - 0.7, tr);
  const pohja = { ...ASENNOT.seisoo, istuinLaji: 'ei', paa: 24, kaula: 20, kaanto: 0.6, s1: 8, s2: 14 };
  const kiinni = TOIMINNOT.kammenPintaan(1, [(XM() + PYORA_X - 0.25 - x) / H, 3.98], { pohja, normaali: 'pysty' });
  const vapaa = { ...ASENNOT.seisoo, istuinLaji: 'ei', paa: 30, kaula: 22, kaanto: 0.6, s1: 6, s2: 12 };
  const a = sekoitaAsento(kiinni, vapaa, irti);
  a.ilme = { ...sekoita(ILMEET.suru, ILMEET.tyhja, 0.4 * irti), katseY: 0.6, luomiAukko: 0.3, suuAukko: 0 };
  const p = hahmo('i2', tr, { x, y: y - 0.012, asento: a, kuura: 0.35 });
  const u = smoother(t0, loppu, t);
  const kam = kamera(XM() - 0.02 - 0.45 * u, y + lerp(1.05, 1.5, u), { z: lerp(-3.0, -5.3, u), sy: -0.04, aukko: 5 });
  return { maailma: harju({ kam, kull: p.tasot, varjoMaa: y - 0.02, otava: otava(0.10, 0.70, 0.17), lisat: [keloTaso(), jaljet3G(), rikki(), hengita(p.suu, 1, t, { vali: 2.6, koko: 0.9, alku: t0 + 0.4 })],
    pisteet: [piste(XM() - 0.8, y + 2.4, -1.8, lin('#AFC4FF'), 0.55, 2.2)] }, t), kam };
};

// ================================================================== 5: tähtisädetikku
const HX = -0.72;   // hänen paikkansa männyn edessä (suhteessa pysähdyskohtaan)
const o5A = (S, t, tr) => {   // järvenselkä männyn takaa: kolme pistettä
  const t0 = aika('kasvu_h'), y = tieY(XM()), u = smoother(t0, aika('kasvu_fis') + 0.4, t);
  const kam = kamera(XM() + lerp(0.6, 2.4, u), y + 2.6, { z: lerp(-9.6, -8.2, u), sy: -0.04, aukko: 4 });
  const a = { ...ASENNOT.polvillaan, istuinLaji: 'ei', paa: lerp(26, -4, smoother(t0 + 0.8, t0 + 2.6, tr)), kaula: 12, kaanto: 0.6 };
  a.ilme = sekoita({ ...ILMEET.suru, katseY: 0.5 }, { ...ILMEET.ihmetys, katseY: -0.05, suuAukko: 0.12 }, smoother(t0 + 1.0, t0 + 2.8, tr));
  const p = hahmo('a5', tr, { x: XM() + HX, y: y - 0.06, asento: a, kuura: 0.35, lamppu: 0.001 });
  const k = 1 + 0.25 * Math.sin((t - t0) * 2.3);
  return { maailma: harju({ kam, valot: 0.0, kylaX: 24, kull: p.tasot, varjoMaa: y - 0.06, otava: otava(0.30, 0.70, 0.17), lisat: [keloTaso(), jaljet3G(), rikki(), kolmeValoa(kam.x, 24, 1.1 * k), kinos(XM() + HX + 0.05, y - 0.2, -0.08, 1.3, 0.32, 3), hengita(p.suu, 1, t, { vali: 2.2, koko: 0.9, alku: t0 + 0.3 })] }, t), kam };
};
const o5A2 = (S, t, tr) => {   // nousee polvelta, pyyhkii lunta rinnasta
  const t0 = aika('kasvu_fis'), y = tieY(XM()), x = XM() + HX;
  const pyyhi = smoother(t0 + 0.2, t0 + 0.9, tr) * (1 - smoother(t0 + 2.0, t0 + 2.7, tr)), ylos = smoother(t0 + 1.7, t0 + 2.9, tr);
  let a = { ...ASENNOT.polvillaan, istuinLaji: 'ei', paa: 16, kaula: 16, kaanto: 0.6 };
  if (ylos > 0) { a = sekoitaAsento(a, { ...ASENNOT.seisoo, istuinLaji: 'ei', paa: 2, kaula: 8, kaanto: 0.6 }, ylos); a.s1 += 22 * Math.sin(PI * ylos); a.s2 += 26 * Math.sin(PI * ylos); }
  const vatu = 0.5 - 0.5 * Math.cos(2 * PI * clamp((tr - t0 - 0.7) / 0.62, 0, 2));
  if (pyyhi > 0) { const b = TOIMINNOT.kammenPintaan(1, [0.55 + 0.05 * vatu, (a.ly ?? 4) + 1.75 - 0.7 * vatu], { pohja: a, normaali: 'vaaka', suunta: -1 }); const c = sekoitaAsento(a, b, pyyhi); c.paa = a.paa + 14 * pyyhi; c.kaula = a.kaula + 8 * pyyhi; a = c; }
  a.ilme = sekoita({ ...ILMEET.ihmetys, suuAukko: 0.1, katseY: 0.3 }, { ...ILMEET.paatos, katseY: -0.05 }, ylos);
  const p = hahmo('a52', tr, { x, y: y - lerp(0.06, 0.012, ylos), asento: a, kuura: 0.35 * (1 - 0.3 * pyyhi), lamppu: 0.001 });
  const flakes = [0, 1].map((i) => I.pollahdys(x + 0.18, y + lerp(0.80, 0.9, ylos), -0.1, t, t0 + 0.85 + 0.62 * i, 0.16, { n: 14, siemen: 41 + i, vari: lumiVari(1.5), kesto: 0.9, yla: 0.4 }));
  const u = smoother(t0, t0 + 3, t);
  const kam = kamera(x + 0.55, y + lerp(0.92, 1.15, u), { z: lerp(-3.5, -3.9, u), sy: -0.03, aukko: 5 });
  return { maailma: harju({ kam, kull: p.tasot, varjoMaa: y - 0.04, otava: otava(0.34, 0.74, 0.17), valot: 0.0, lisat: [keloTaso(), jaljet3G(), rikki(), kolmeValoa(kam.x, 30, 1.0), flakes, hengita(p.suu, 1, t, { vali: 2.0, koko: 0.85, alku: t0 + 0.2 })],
    pisteet: [piste(x + 0.6, y + 2.0, -1.4, lin('#AFC4FF'), 0.6, 1.8)] }, t), kam };
};
const o5B = (S, t, tr) => {   // täyteen mittaansa, matalalta
  const t0 = S.cue('aksentti_B_055').aika, th = aika('huippu_tutti'), y = tieY(XM()), x = XM() + HX;
  const n = smoother(th - 0.55, th + 0.45, tr);
  const a = { ...sekoitaAsento({ ...ASENNOT.seisoo, s1: 10, s2: 16, kaula: 14, paa: 14 }, { ...ASENNOT.seisoo, s1: -7, s2: -9, kaula: -3, paa: -13, jE: [0.65, 0.28, 0], jT: [-0.7, 0.28, 0], olat: 0.25 }, n), istuinLaji: 'ei', kaanto: 0.6 };
  a.ilme = sekoita({ ...ILMEET.ihmetys, suuAukko: 0.1 }, { ...ILMEET.paatos, suuAukko: 0, katseY: -0.2, suuKaari: 0.1 }, n);
  const p = hahmo('b5', tr, { x, y: y - 0.012, asento: a, kuura: 0.35 * (1 - smooth(th, th + 0.8, tr)), lamppu: 0.001 });
  const lumet = [-0.16, 0.02, 0.17].map((dx, i) => I.pollahdys(x + dx, y + 1.34, -0.08, t, th + 0.04 * i, 0.10, { n: 26, siemen: 51 + i * 3, vari: lumiVari(1.55), kesto: 1.5, yla: 0.25, k: 0.5 }));
  const u = smoother(t0, t0 + 2.5, t);
  const kam = kamera(x + 0.7, y + 0.65, { z: lerp(-4.4, -4.8, u), sy: -0.34, aukko: 4 });
  return { maailma: harju({ kam, kull: p.tasot, varjoMaa: y - 0.02, otava: otava(0.34, 0.72, 0.19), valot: 0.0, lisat: [keloTaso(), jaljet3G(), rikki(), kolmeValoa(kam.x, 30, 1.0), lumet, hengita(p.suu, 1, t, { vali: 1.9, koko: 1.1, alku: th + 0.3 })],
    pisteet: [piste(x - 0.4, y + 2.6, -1.4, lin('#AFC4FF'), 0.75, 1.8)] }, t), kam };
};
// tikku: varsi kädestä kärkeen; L = jäljellä oleva massa 1..0, musta = palanut
function piirraTikku(c, k, su, Hp, L, hehku = 0) {
  if (!k.otteet) return;
  const E = [k.otteet.E[0], k.otteet.E[1]], kar = tikunKarki({ otteet: k.otteet, Hpx: Hp }, su), P = (u) => [lerp(E[0], kar[0], u), lerp(E[1], kar[1], u)];
  const pit = 0.28 + 0.72 * L;
  c.save(); c.lineCap = 'round';
  const viiva = (a, b, w, v) => { c.strokeStyle = v; c.lineWidth = w * Hp; c.beginPath(); c.moveTo(...P(a)); c.lineTo(...P(b)); c.stroke(); };
  viiva(-0.14, 1.06, 0.042, '#14161E'); viiva(-0.14, 1.06, 0.020, '#C6CADA');
  if (L < 0.98) viiva(0.30 + 0.66 * L, 0.96, 0.070, '#17151A');               // palanut kuona
  if (L > 0.02) { viiva(0.34, 0.30 + 0.66 * L, 0.105, '#2A262C'); viiva(0.34, 0.30 + 0.66 * L, 0.066, '#8D8580'); for (let i = 1; i < 14 * L; i++) { const u = 0.34 + 0.66 * L * i / 14, q = P(u); c.fillStyle = i % 2 ? '#B9B0A8' : '#5E5854'; c.beginPath(); c.arc(q[0], q[1], 0.016 * Hp, 0, 2 * PI); c.fill(); } }
  if (hehku > 0.02) { c.fillStyle = `rgba(255,150,60,${hehku})`; c.beginPath(); c.arc(...P(0.30 + 0.66 * L), 0.055 * Hp, 0, 2 * PI); c.fill(); }
  c.restore();
}
/** palavan kohdan paikka maailmassa: käden paikasta */
const palo = (E, su, L) => { const u = 0.30 + 0.66 * L, r = TIKKU.pituus * H, k = TIKKU.kulma * PI / 180; return [E[0] + su * u * r * Math.cos(k), E[1] + u * r * Math.sin(k), -0.02]; };
const TIKKU_SEIS = () => ({ ...ASENNOT.seisoo, istuinLaji: 'ei', ikE: juoksuTikku(0).ikE, kE: 2, s1: 2, s2: 4, kaula: 10, paa: 8, kaanto: 0.6 });
const lampo = (p, k, maa) => [piste(p[0] + 0.10, p[1] - 0.05, p[2] - 0.42, lin('#FFB45C'), 1.55 * k, 0.75), piste(p[0], maa + 0.35, -0.55, lin('#FFAE50'), 1.2 * k, 1.1), piste(p[0] - 0.3, p[1] + 1.0, -1.6, lin('#7F9FDC'), 0.25, 1.6)];
const laikka = (x, k, maa, w = 2.4) => ({ l: 'kehra', x, y: maa - 0.10, z: 0.75, r: w * 0.5 * (0.7 + 0.3 * k), ry: 0.20, v: [0.42 * k, 0.24 * k, 0.06 * k, 0.40 * k], pot: 1.4, lisa: 0.8 });
const o5C = (S, t, tr) => {
  const t0 = aika('pasuunat'), ts = aika('H_sekstolit'), td = aika('triangeli_1'), y = tieY(XM()), x = XM() + HX;
  // käsi vyölle, tikku käteen, eteen; kaukokäsi tuo tulitikun kärjen alle
  const vyo = smoother(t0, t0 + 0.75, tr), esiin = smoother(t0 + 0.95, t0 + 1.9, tr), tuli = smoother(ts - 1.0, ts - 0.1, tr);
  const seis = { ...ASENNOT.seisoo, istuinLaji: 'ei', kaula: 10, paa: 8, kaanto: 0.6 };
  const vyolla = { ...TOIMINNOT.kammenPintaan(1, [0.45, 3.9], { pohja: seis, normaali: 'vaaka', suunta: -1 }), kE: 2 };
  let a = sekoitaAsento(seis, vyolla, vyo);
  const eteen = TIKKU_SEIS(); eteen.paa = 14; eteen.kaula = 14;
  if (esiin > 0) a = sekoitaAsento(a, eteen, esiin);
  if (tuli > 0) { const b = TOIMINNOT.kammenPintaan(1, [2.05, 5.95], { kasi: 'T', pohja: a, normaali: 'pysty' }); const c = sekoitaAsento(a, b, tuli); c.kT = lerp(a.kT ?? 0.35, 2, tuli); c.zT = 8; a = c; }
  a.ilme = sekoita({ ...ILMEET.paatos, katseY: 0.1 }, { ...ILMEET.ihmetys, suuAukko: 0.12, katseY: 0.15, luomiAukko: 0.85 }, smooth(ts - 0.1, ts + 0.6, tr));
  const liekki = smooth(ts, ts + 0.12, tr), lep = 1 + 0.18 * Math.sin(tr * 23) + 0.10 * Math.sin(tr * 37);
  const iso = { k: 1.8, x: 0.18, y: 1.12 }, vyossa = vyo >= 0.97 && tr > t0 + 0.8;
  const p = hahmo('c5', tr, { x, y: y - 0.012, asento: a, iso, lamppu: 0.001, omavalo: 0.20 - 0.08 * liekki,
    paalle: (c, HK, q) => { const k = kuvaKoord(iso); if (vyossa) piirraTikku(c, q, 1, k.Hp, 1); if (tuli > 0.15 && q.otteet) { const E = [q.otteet.E[0], q.otteet.E[1]], kar = tikunKarki({ otteet: q.otteet, Hpx: k.Hp }, 1), tip = [lerp(E[0], kar[0], 0.96), lerp(E[1], kar[1], 0.96) + 0.20 * k.Hp]; c.strokeStyle = '#D9B88A'; c.lineWidth = 0.05 * k.Hp; c.lineCap = 'round'; c.beginPath(); c.moveTo(...q.otteet.T); c.lineTo(...tip); c.stroke(); c.fillStyle = '#7A2A22'; c.beginPath(); c.arc(tip[0], tip[1], 0.04 * k.Hp, 0, 2 * PI); c.fill(); } } });
  const pl = p.E ? palo(p.E, 1, 1) : [x, y + 1.3, 0], lp = [pl[0] - 0.005, pl[1] - 0.052, -0.03];
  const u = smoother(ts - 0.3, td + 0.2, t);
  const kam = kamera(x + lerp(0.42, 0.28, u), y + lerp(1.12, 1.32, u), { z: lerp(-2.45, -1.75, u), sy: -0.02, aukko: 8 });
  const tuliT = liekki > 0.01 ? [I.liekki('tikkutuli', lp[0], lp[1] - 0.01, lp[2], 0.085 * lep, t, liekki), { l: 'kehra', x: lp[0], y: lp[1] + 0.03, z: lp[2] - 0.01, r: 0.22, v: [0.55 * liekki, 0.30 * liekki, 0.09 * liekki, 0.45 * liekki], pot: 2.4 }] : [];
  return { maailma: harju({ kam, kull: p.tasot, varjoMaa: y - 0.02, valot: 0.0, lisat: [keloTaso(), jaljet3G(), rikki(), kolmeValoa(kam.x, 30, 0.7), tuliT, liekki > 0 ? laikka(x + 0.5, 0.5 * liekki * lep, y, 1.6) : [], hengita(p.suu, 1, t, { vali: 2.2, koko: 0.6, k: 0.7, alku: t0 + 0.4 })],
    pisteet: liekki > 0.01 ? lampo(lp, 0.8 * liekki * lep, y) : [piste(x + 0.6, y + 2.0, -1.4, lin('#AFC4FF'), 0.6, 1.8)] }, t), kam };
};
// ---------------- 5D–6: juoksu tikun kanssa, pysähdys ja pimeä. Yksi matka
let M5 = null; const kulku5 = () => (M5 ||= (() => { const a = aika('triangeli_1'), f = aika('fermaatti'); return matka([[a, 0], [a + 0.7, 0], [a + 1.6, 2.2], [f - 4, 2.5], [f - 0.3, 2.5], [f + 0.9, 0]], XM() + HX); })());
/** juoksun asento hetkellä tr, mukana kaksi pitkää loikkaa */
function juoksija(S, tr) {
  const m = kulku5(), f = aika('fermaatti'), x = m.x(tr), v = m.v(tr), dist = x - (XM() + HX), a15 = S.cue('aksentti_A_015').aika, a16 = S.cue('aksentti_A_016').aika;
  const loikka = (ti) => { const u = (tr - ti + 0.05) / 0.52; return u > 0 && u < 1 ? Math.sin(PI * u) : 0; };
  const l1 = loikka(a15), l2 = loikka(a16), l = l1 + l2;
  const j = smooth(0.15, 1.5, v);
  let a = TIKKU_SEIS();
  if (j > 0) { const r = juoksuTikku(dist / JUOKSU_M, { ilo: 1 }); if (l > 0) { const q = l1 > 0 ? { jE: [1.75, 1.05, -5], jT: [-1.75, 1.15, 55] } : { jE: [-1.75, 1.15, 55], jT: [1.75, 1.05, -5] }; r.jE = r.jE.map((z, i) => lerp(z, q.jE[i], l)); r.jT = r.jT.map((z, i) => lerp(z, q.jT[i], l)); r.ly += 0.25 * l; } a = sekoitaAsento(a, r, j); }
  const liuku = smoother(f - 0.25, f + 0.25, tr) * (1 - smoother(f + 0.8, f + 1.5, tr));
  if (liuku > 0) { a = sekoitaAsento(a, { ...TIKKU_SEIS(), ly: 3.55, s1: -11, s2: -13, jE: [1.45, 0.28, -12], jT: [-0.55, 0.28, 0] }, liuku); }
  const nauru = { ...ILMEET.paatos, suuKaari: 0.75, suuAukko: 0.45, suuLeveys: 0.4, leukaAlas: 0.22, kulmaKurtistus: 0, kulmaSisa: 0.2, luomiAukko: 0.65, alaluomiJannitys: 0.4, poskiJannitys: 0.5, katseY: 0.05 };
  a.ilme = sekoita(sekoita({ ...ILMEET.ihmetys, katseY: 0.1, suuAukko: 0.12 }, nauru, smoother(aika('triangeli_1') + 0.2, aika('triangeli_1') + 1.4, tr)), { ...ILMEET.ihmetys, suuAukko: 0.5, leukaAlas: 0.2, suuKaari: 0.1, katseY: 0.1 }, smoother(f, f + 0.5, tr));
  return { a, x, v, y: tieY(x) - 0.012 + 0.20 * l, l };
}
const paloL = (S, t) => reitti([[aika('triangeli_1'), { L: 1 }], [aika('fermaatti'), { L: 0.06 }]], t).L;
/** tikun valo, kipinät ja vana; karki(te) lasketaan juoksun historiasta */
function tikkuValo(S, t, p, maa) {
  const td = aika('triangeli_1'), tf = aika('fermaatti');
  const karki = (te) => { const m = kulku5(), x = m.x(te), v = m.v(te), bob = v > 0.3 ? 0.07 * Math.cos(4 * PI * (x - XM() - HX) / JUOKSU_M) : 0, L = paloL(S, te); const u = (0.30 + 0.66 * L) * TIKKU.pituus * H, k = TIKKU.kulma * PI / 180; return [x + 1.45 * H + u * Math.cos(k), tieY(x) + 5.55 * H + bob + u * Math.sin(k), -0.02]; };
  const r = ['aksentti_A_015', 'aksentti_A_016', 'aksentti_A_017'].reduce((s, n, i) => s + [1, 1, 1.4][i] * isku(t, S.cue(n).aika, 0.04, 0.35), 0);
  // nykyinen kärki rigin kädestä, vana radalta
  const nyt = p.E ? palo(p.E, 1, paloL(S, t)) : karki(t);
  const alku = karki(t), ero = [nyt[0] - alku[0], nyt[1] - alku[1]];
  const T = I.tikku((te) => { const q = karki(te); return [q[0] + ero[0], q[1] + ero[1], q[2]]; }, t, td, tf, { ryoppy: 0.75 * r, maa: maa - 0.01, r: 0.21, vx: -0.3, nimi: '5' });
  T.tasot = T.tasot.map((q) => (q.l === 'kehra' && q.r < 0.04 && q.pot === 1.0 ? { ...q, r: q.r * 0.45, z: 0.03 } : q.l === 'kehra' && q.r > 1 ? { ...q, v: q.v.map((z) => z * 0.7) } : q));
  const ryopyt = ['aksentti_A_015', 'aksentti_A_016', 'aksentti_A_017'].map((n, i) => { const ti = S.cue(n).aika, d = t - ti, out = []; if (d < 0 || d > 1.0) return out; const o = karki(ti); for (let j = 0; j < 60; j++) { const an = 2 * PI * hash1(j * 3 + i * 101), sp = 0.8 + 1.8 * hash1(j * 5 + i * 37), X = o[0] + ero[0] + Math.cos(an) * sp * d + 1.2 * d, Y = o[1] + ero[1] + Math.sin(an) * sp * d + 0.6 * d - 3.2 * d * d, f = Math.max(0, 1 - d / (0.45 + 0.55 * hash1(j + i))); if (f > 0 && Y > maa) out.push({ l: 'kehra', x: X, y: Y, z: 0.03, r: 0.008 + 0.012 * f, v: [2.8 * f, 2.0 * f, 0.8 * f, f], pot: 1.0 }); } return out; });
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
  const c = reitti([[td, { dx: 0.28, h: 1.34, d: 1.75 }], [td + 0.9, { dx: 0.30, h: 1.30, d: 2.0 }], [td + 2.6, { dx: 0.75, h: 1.12, d: 4.3 }], [a17 - 0.8, { dx: 0.7, h: 1.12, d: 4.2 }], [a17 - 0.05, { dx: 0.35, h: 1.28, d: 2.7 }], [tf, { dx: 0.35, h: 1.28, d: 2.7 }]], t);
  const kam = kamera(x + c.dx, y + c.h, { z: -c.d, sy: -0.02, aukko: 6 });
  return { maailma: harju({ kam, kull: h.p.tasot, varjoMaa: y - 0.02, valot: 0.0, lisat: [keloTaso(), jaljet3G(), rikki(), kolmeValoa(kam.x, 30, 0.6), vana(t, td, tf, x, tieY), laikka(x + 0.35, k, y), kimallus(x + 0.3, y - 0.02, t, k), tv.T.tasot, tv.ryopyt,
    lumiJaljessa(t, kulku5(), -0.2, 0.6, tieY, { koko: 1.0, yla: 0.8 }), hengita(h.p.suu, -1, t, { vali: 0.7, koko: 0.7, alku: td + 1 })], pisteet: lampo(tv.nyt, k, y) }, t), kam };
};
const o5E = (S, t, tr) => {   // tikku sammuu, jalat liukuvat pysähdyksiin
  const td = aika('triangeli_1'), tf = aika('fermaatti');
  const h = tikkuHahmo('e5', S, t, tr, { omavalo: 0.14 }), x = h.x, y = tieY(x), tv = tikkuValo(S, t, h.p, y), k = tv.T.k;
  const kam = kamera(x + 0.35, y + 1.22, { z: -3.1, sy: -0.02, aukko: 6 });
  return { maailma: harju({ kam, kull: h.p.tasot, varjoMaa: y - 0.02, valot: 0.0, lisat: [kolmeValoa(kam.x, 30, 0.6), vana(t, td, tf, x, tieY), laikka(x + 0.35, k, y), tv.T.tasot,
    I.pollahdys(x + 0.35, y, -0.1, t, tf + 0.05, 0.42, { n: 40, siemen: 61, vari: lumiVari(1.6), kesto: 1.4, vx: 0.9 }), I.savu(tv.nyt, t, tf, { k: 0.5, kesto: 2.4 }), hengita(h.p.suu, 1, t, { vali: 0.9, koko: 1.0, alku: tf + 0.2 })],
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
  const a18 = S.cue('aksentti_A_018').aika, a19 = S.cue('aksentti_A_019').aika, a20 = S.cue('aksentti_A_020').aika;
  const alas = smoother(a20 + 0.6, a20 + 3.6, tr);
  const a = sekoitaAsento(TIKKU_SEIS(), { ...ASENNOT.seisoo, istuinLaji: 'ei', kE: 2, kaula: 14, paa: 14, kaanto: 0.6, s1: 7, s2: 10 }, alas);
  const ylos = smoother(a19 + 0.1, a19 + 0.9, tr) * (1 - smoother(a19 + 1.7, a19 + 2.6, tr));
  a.paa -= 16 * ylos; a.kaula -= 5 * ylos;
  a.ilme = sekoita(sekoita({ ...ILMEET.ihmetys, suuAukko: 0.4, katseY: 0.1 }, { ...ILMEET.tyhja, suuAukko: 0.08, katseY: 0.25 }, smoother(a18, a18 + 2.0, tr)), { ...ILMEET.orpo, katseY: 0.4 }, smoother(a20, a20 + 2, tr));
  if (ylos > 0) a.ilme = { ...a.ilme, katseY: lerp(a.ilme.katseY, -0.55, ylos), luomiAukko: 0.7 };
  return a;
}
const tikkuKadessa = (iso, hehku) => (c, HK, rig) => piirraTikku(c, rig, 1, kuvaKoord(iso).Hp, 0.06, hehku);
const hehkuKarki = (p, t) => { const a18 = aika('fermaatti'), g = t < a18 ? 1 : 1 - smoother(aika('lautanen_hiljaa'), aika('lautanen_hiljaa') + 1.6, t), h = Math.exp(-(t - a18) / 2.0) * g; return { h, tasot: p.E && h > 0.02 ? [{ l: 'kehra', ...(([x, y]) => ({ x, y }))(palo(p.E, 1, 0.06)), z: -0.04, r: 0.028, v: [2.2 * h, 0.8 * h, 0.2 * h, h], pot: 1.2 }, { l: 'kehra', ...(([x, y]) => ({ x, y }))(palo(p.E, 1, 0.06)), z: -0.05, r: 0.13, v: [0.5 * h, 0.15 * h, 0.03 * h, 0.5 * h], pot: 2.2 }] : [] }; };
const o6A = (S, t, tr) => {   // laaja, vetäytyy: hehku sammuu
  const t0 = aika('lautanen_hiljaa'), g = Math.exp(-(t - aika('fermaatti')) / 2.0) * (1 - smoother(t0, t0 + 1.6, t));
  const { x, y, p } = seisoja(S, 'a6', t, tr, pimeaAsento(S, tr), { paalle: tikkuKadessa(null, g) });
  const u = smoother(t0, t0 + 3, t), hk = hehkuKarki(p, t);
  const kam = kamera(x + lerp(0.45, 0.9, u), y + lerp(1.3, 2.1, u), { z: lerp(-3.4, -7.4, u), sy: -0.05, aukko: 4 });
  return { maailma: harju({ kam, kull: p.tasot, varjoMaa: y - 0.02, valot: 0.0, otava: otava(0.36, 0.72, 0.17), lisat: [kolmeValoa(kam.x, 30, 0.8), vana(t, aika('triangeli_1'), aika('fermaatti'), x, tieY), hk.tasot, p.E ? I.savu(palo(p.E, 1, 0.06), t, aika('fermaatti'), { k: 0.4, kesto: 2.4, loppu: t0 + 2 }) : [], hengita(p.suu, 1, t, { vali: 2.4, koko: 0.9, alku: t0 + 0.3 })],
    pisteet: [yoVari(x, y), piste(x + 0.5, y + 1.5, -0.4, lin('#FF9040'), 0.6 * g, 0.4)] }, t), kam };
};
const o6A2 = (S, t, tr) => {   // puolikuva: viimeinen savukiehkura, sitten käsi laskee
  const a19 = S.cue('aksentti_A_019').aika, a20 = S.cue('aksentti_A_020').aika;
  const iso = { k: 1.6, x: 0.15, y: 1.25 };
  const { x, y, p } = seisoja(S, 'a62', t, tr, pimeaAsento(S, tr), { iso, paalle: tikkuKadessa(iso, 0), omavalo: 0.26 });
  const u = smoother(a20 - 0.4, a20 + 1.6, t);
  const kam = kamera(x + lerp(0.52, 0.32, u), y + lerp(1.48, 1.22, u), { z: lerp(-2.5, -2.05, u), sy: -0.02, aukko: 7 });
  const kiehkura = p.E ? I.savu(palo(p.E, 1, 0.06), t, a19, { k: 0.75, r: 0.020, kesto: 2.6, vali: 0.07, loppu: a19 + 1.0, nousu: 0.22, tuuli: 0.05 }) : [];
  const tuuli = I.savu(palo(p.E ?? [x, y + 1.2, 0], 1, 0.06), t, a20, { k: 0.16, r: 0.030, kesto: 1.8, loppu: a20 + 0.6, tuuli: 0.30, nousu: 0.14, vali: 0.035 });
  return { maailma: harju({ kam, kull: p.tasot, varjoMaa: y - 0.02, valot: 0.0, lisat: [kolmeValoa(kam.x, 30, 0.8), kiehkura, tuuli, hengita(p.suu, 1, t, { vali: 2.6, koko: 0.55, k: 0.7, alku: a19 + 0.8 })], pisteet: [yoVari(x, y)] }, t), kam };
};
/** yksi pitkä huokaus: pehmeät pilvet lähtevät suusta peräkkäin, laajenevat ja nousevat */
function isoHuuru(suu, t, t0) {
  const out = [];
  for (let i = 0; i < 14; i++) { const d = t - t0 - i * 0.065; if (d < 0 || d > 2.0) continue; const u = d / 2.0, e = 1 - Math.exp(-d / 0.5);
    for (const [ex, ey, q] of [[0, 0, 1], [0.5, 0.4, 0.75], [-0.3, -0.35, 0.65]]) { const r = 0.030 + 0.17 * u; out.push({ l: 'kehra', x: suu[0] + 0.04 + 0.22 * e + ex * r * 0.7, y: suu[1] + 0.34 * Math.pow(u, 1.2) + ey * r * 0.6, z: suu[2] - 0.05 - 0.001 * i, r: r * q, ry: r * q * 0.8, v: [0.62, 0.69, 0.90, 0.15 * q * Math.min(1, d / 0.12) * (1 - u) ** 1.3], pot: 1.5, lisa: 0 }); } }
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
const o6B2 = (S, t, tr) => {   // puolikuva: toinen huuru, tikku vyölle, lamppu välähtää, ottaa lampun, pää vasemmalle
  const t0 = aika('huokaus_b'), a22 = S.cue('aksentti_A_022').aika, nv = aika('nikottelu_vastaus');
  const vyo = smoother(t0 + 0.05, t0 + 0.75, tr), pois = smoother(t0 + 0.95, t0 + 1.5, tr);
  const seis = { ...ASENNOT.seisoo, istuinLaji: 'ei', kE: 2, kaula: 14, paa: 14, kaanto: 0.6, s1: 7, s2: 10 };
  const vyolla = { ...TOIMINNOT.kammenPintaan(1, [0.45, 3.9], { pohja: { ...seis, paa: 30, kaula: 22 }, normaali: 'vaaka', suunta: -1 }), kE: 2 };
  let a = sekoitaAsento(seis, vyolla, vyo * (1 - pois));
  // lamppu pois otsalta: käsi nousee, peittää lampun, tuo sen rinnalle
  const otto = nv + 1.15, ylos = smoother(otto - 0.75, otto, tr) * (1 - smoother(otto + 0.1, otto + 0.9, tr)), rinnalle = smoother(otto + 0.1, otto + 0.9, tr);
  if (rinnalle > 0) a = sekoitaAsento(seis, { ...TOIMINNOT.kammenPintaan(1, [1.15, 4.5], { pohja: seis, normaali: 'pysty' }), kE: 2 }, rinnalle);
  if (ylos > 0) a = sekoitaAsento(a, TOIMINNOT.kasiSilmille(1, { pohja: seis }), ylos);
  const vasen = smoother(nv + 1.5, nv + 2.05, tr);
  a.kaanto = lerp(0.6, -0.5, vasen); a.paa -= 6 * vasen;
  const huo = Math.sin(PI * clamp((tr - t0) / 1.1, 0, 1));
  a.olat = (a.olat ?? 0.05) + 0.2 * huo;
  // välähdykset: kaksi (A_022), kolme heikompaa (nikottelu_vastaus)
  const vala = (ti, k, l = 0.11) => (t >= ti && t < ti + l ? k * (1 - 0.35 * (t - ti) / l) : 0);
  const lv = vala(a22, 1) + vala(a22 + 0.55, 0.85) + vala(nv, 0.5, 0.09) + vala(nv + 0.27, 0.34, 0.08) + vala(nv + 0.52, 0.2, 0.07);
  const rapy = isku(tr, a22 + 0.05, 0.05, 0.25) + isku(tr, a22 + 0.6, 0.05, 0.25);
  a.ilme = { ...sekoita({ ...ILMEET.suru, katseY: 0.5 }, { ...ILMEET.orpo, katseY: -0.05, suuAukko: 0 }, smoother(a22, a22 + 0.4, tr)), luomiAukko: Math.max(0.05, 0.5 - 0.45 * Math.min(1, rapy)), katseX: vasen ? -0.3 * vasen : 0, suuAukko: 0 };
  const paassa = tr < otto, iso = { k: 1.6, x: 0.10, y: 1.20 };
  const { x, y, p } = seisoja(S, 'b62', t, tr, a, { iso, omavalo: 0.24 + 0.15 * lv, lamppu: paassa ? Math.max(0.001, lv) : undefined, avain: Math.round(lv * 40),
    paalle: (c, HK, rig) => { const k = kuvaKoord(iso); if (vyo < 0.97 && tr < t0 + 0.75) piirraTikku(c, rig, 1, k.Hp, 0.06);
      else { const X = k.X0 + 0.42 * k.Hp, Y = k.Y0 - 4.35 * k.Hp; c.strokeStyle = '#14161E'; c.lineCap = 'round'; c.lineWidth = 0.11 * k.Hp; c.beginPath(); c.moveTo(X, Y + 0.30 * k.Hp); c.lineTo(X + 0.14 * k.Hp, Y - 0.38 * k.Hp); c.stroke(); c.strokeStyle = '#8A8E9E'; c.lineWidth = 0.035 * k.Hp; c.beginPath(); c.moveTo(X, Y + 0.30 * k.Hp); c.lineTo(X + 0.14 * k.Hp, Y - 0.38 * k.Hp); c.stroke(); }
      if (!paassa && rig.otteet) { const [ex, ey] = rig.otteet.E, H2 = k.Hp; c.strokeStyle = '#20283C'; c.lineWidth = 0.075 * H2; c.beginPath(); c.moveTo(ex, ey); c.quadraticCurveTo(ex - 0.25 * H2, ey + 0.55 * H2, ex + 0.05 * H2, ey + 0.75 * H2); c.quadraticCurveTo(ex + 0.28 * H2, ey + 0.45 * H2, ex + 0.10 * H2, ey); c.stroke(); c.fillStyle = '#39435E'; c.beginPath(); c.roundRect(ex - 0.08 * H2, ey - 0.16 * H2, 0.24 * H2, 0.22 * H2, 0.05 * H2); c.fill(); c.fillStyle = lv > 0.02 ? `rgba(255,244,205,${0.5 + 0.5 * lv})` : '#7C86A0'; c.beginPath(); c.arc(ex + 0.16 * H2, ey - 0.05 * H2, 0.075 * H2, 0, 2 * PI); c.fill(); } } });
  const lp = paassa ? p.otsa : p.E;
  const valo = lv > 0.01 && lp ? [{ l: 'kehra', x: lp[0] + 0.03, y: lp[1], z: -0.05, r: 0.045, v: [2.8 * lv, 2.4 * lv, 1.6 * lv, lv], pot: 0.9 }, { l: 'kehra', x: lp[0] + 0.08, y: lp[1], z: -0.06, r: 0.55, v: [0.55 * lv, 0.45 * lv, 0.26 * lv, 0.45 * lv], pot: 2.2 }] : [];
  const kam = kamera(x + 0.32, y + 1.24, { z: lerp(-2.3, -2.5, smoother(t0, t0 + 7, t)), sy: -0.02, aukko: 7 });
  return { maailma: harju({ kam, kull: p.tasot, varjoMaa: y - 0.02, valot: 0.0, lisat: [kolmeValoa(kam.x, 30, 0.8), valo, hengita(p.suu, vasen > 0.6 ? -1 : 1, t, { vali: 2.9, koko: 0.75, k: 0.9, alku: t0 + 0.05 })],
    pisteet: [yoVari(x, y), lv > 0.01 && lp ? piste(lp[0] + 0.45, lp[1], -0.3, lin('#FFE2A6'), 1.6 * lv, 0.7) : null] }, t), kam };
};

export const otokset = [
  { id: '4A', alku: 'isku_h', f: o4A }, { id: '4B', alku: 'kaiku_torvesta', f: o4B }, { id: '4C', alku: 'kaiku_ylempana', f: o4C },
  { id: '4D', alku: 'isku_2', f: o4D }, { id: '4E', alku: ['isku_2', 2.993], f: o4E }, { id: '4F', alku: 'jankutus', f: o4F },
  { id: '4G', alku: 'valike_syke', f: o4G }, { id: '4H', alku: 'valike_katko', f: o4H }, { id: '4I', alku: 'fis_huokaukset', f: o4I }, { id: '4I2', alku: ['fis_huokaukset', 4.15], f: o4I2 },
  { id: '5A', alku: 'kasvu_h', f: o5A }, { id: '5A2', alku: 'kasvu_fis', f: o5A2 }, { id: '5B', alku: ['huippu_tutti', -0.97], f: o5B },
  { id: '5C', alku: 'pasuunat', f: o5C }, { id: '5D', alku: 'triangeli_1', f: o5D }, { id: '5E', alku: 'fermaatti', f: o5E },
  { id: '6A', alku: 'lautanen_hiljaa', f: o6A }, { id: '6A2', alku: ['I_sellot', -2.6], f: o6A2 }, { id: '6B', alku: 'huokaus_a', f: o6B }, { id: '6B2', alku: 'huokaus_b', f: o6B2 },
];
