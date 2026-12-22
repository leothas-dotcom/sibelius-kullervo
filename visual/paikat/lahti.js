// paikat/lahti.js – LAHTI: koko järvi, kotiranta vasemmalla (mökki, veräjätön riukuaita, kumottu vene, pyörä) ja juhlatalo oikealla. Kohtaukset 1, 2 ja 17 (alku ja loppu).
// Yksi maailma: sama kamera liukuu laajasta maisemasta pihalle ja takaisin. Omistaja: tuottaja (malli muille paikoille).
// Ankkurit: valot ja asennot kohtauksen tilasta (käsikirjoitus v21), liekit t:stä, puhelimen valo teema_oboet / torven_painot / A2.
import * as I from '../ilta.js';
const { kuva, lin, ker, M, VALO, LAMPPU, KULTA, taivas, vaaraTaso, kuusiTaso, mantyTaso, maaTaso, varjo, valolaikka, kinosTaso, jalkijono, mokki, juhlataloTaso, ulkotuli, kullervo, huuru, lumisade, maailma, piste, ASENNOT, TOIMINNOT, sekoitaAsento, kavely, rnd } = I;
const { lg, rg, al, sek, kaari, polku, lumipallo } = M, PI = Math.PI;
const MAA = { y0: 0, kaar: 0, kumpu: 0.05, zk: 0 };
const KOTI = { x: -21, z: 9 }, JUHLA = { x: 21, z: 11 }, VENE = { x: -14.6, z: 0.6 }, AITA = -9.6;

// ---- maalaukset: riukuaita (vinot riu'ut seiväsparien välissä), aita kuvan syvyyteen, vene
const riuku = (c, x0, y0, x1, y1, p0, p1, R) => { const a = Math.atan2(y1 - y0, x1 - x0), n = [-Math.sin(a), Math.cos(a)]; polku(c, [[x0 + n[0] * p0, y0 + n[1] * p0], [x1 + n[0] * p1, y1 + n[1] * p1], [x1 - n[0] * p1, y1 - n[1] * p1], [x0 - n[0] * p0, y0 - n[1] * p0]]); c.fillStyle = lg(c, x0 - n[0] * p0, y0 - n[1] * p0, x0 + n[0] * p0, y0 + n[1] * p0, [[0, '#B8AEA8'], [0.4, '#86796F'], [1, '#4A4041']]); c.fill(); c.strokeStyle = al('#F2F7FF', 0.92); c.lineWidth = Math.max(p0, p1) * 0.75; c.beginPath(); c.moveTo(x0 - n[0] * p0 * 0.9, y0 - n[1] * p0 * 0.9); c.lineTo(x1 - n[0] * p1 * 0.9, y1 - n[1] * p1 * 0.9); c.stroke(); };
const seivas = (c, x, y0, y1, p) => { c.fillStyle = lg(c, x - p, 0, x + p, 0, [[0, '#A79B93'], [0.5, '#7A6D65'], [1, '#3C3436']]); polku(c, [[x - p, y0], [x + p, y0], [x + p * 0.8, y1], [x, y1 - p * 1.6], [x - p * 0.8, y1]]); c.fill(); lumipallo(c, x, y1 - p * 0.9, p * 1.7, p * 1.1); };
export function riukuaita(c, w, h) { const R = rnd(14), n = 9; for (let i = 0; i < n; i++) seivas(c, w * (i + 0.42) / n - h * 0.018, h, h * (0.16 + 0.05 * R()), h * 0.022); for (let i = -4; i < n * 3; i++) { const x = w * i / (n * 3), y = h * (0.90 + 0.05 * R()); riuku(c, x, y, x + w * 0.20, y - h * (0.62 + 0.05 * R()), h * 0.024, h * 0.017, R); } for (let i = 0; i < n; i++) { const x = w * (i + 0.42) / n; seivas(c, x + h * 0.045, h, h * (0.12 + 0.05 * R()), h * 0.024); for (const y of [0.34, 0.56, 0.78]) { c.strokeStyle = '#5A4A3E'; c.lineWidth = h * 0.013; c.beginPath(); c.ellipse(x + h * 0.014, h * y, h * 0.052, h * 0.018, -0.3, 0, 2 * PI); c.stroke(); } } }
// aita kuvan syvyyteen (kauempaa oikealta lähelle vasemmalle), katkennut 0 | 1: toinen riuku ylhäältä poikki hänen kohdaltaan
export function aitaSyvyyteen(c, w, h, o = {}) {
  const R = rnd(6), P = (u) => [w * (0.95 - 0.80 * Math.pow(u, 1.25)), h * (0.60 + 0.37 * Math.pow(u, 1.25)), 0.32 + 0.68 * Math.pow(u, 1.25)];   // u 0 kaukana .. 1 lähellä: x, maan y, mittakaava
  const H = h * 0.60, pt = (u, k) => { const [x, y, s] = P(u); return [x, y - H * k * s, s]; };
  for (const u of [0, 0.22, 0.46, 0.72, 1]) { const [x, y, s] = P(u); seivas(c, x + H * 0.03 * s, y, y - H * 1.02 * s, H * 0.028 * s); }
  const v = o.katkennut; [0.16, 0.33, 0.50, 0.67, 0.84].forEach((k, i) => { const [x0, y0, s0] = pt(0, k), [x1, y1, s1] = pt(1.02, k + 0.02); if (!(v && i >= 2)) { riuku(c, x1, y1, x0, y0, H * 0.032 * s1, H * 0.032 * s0, R); return; }
    const ka = [0.50, 0.44, 0.52][i - 2], [mx, my, ms] = pt(ka, k), pu = (i - 1) * 0.05; riuku(c, x0, y0, mx + w * 0.02, my + H * (0.10 + 0.14 * i - 0.2), H * 0.032 * s0, H * 0.032 * ms, R); riuku(c, x1, y1, mx - w * (0.05 + pu), my + H * (0.42 - 0.08 * i), H * 0.032 * s1, H * 0.030 * ms, R); for (let q = 0; q < 6; q++) { c.strokeStyle = '#E8C79A'; c.lineWidth = H * 0.007; c.beginPath(); c.moveTo(mx + w * 0.02, my + H * (0.14 * i - 0.1)); c.lineTo(mx + w * 0.02 + (R() - 0.75) * H * 0.09, my + H * (0.14 * i - 0.1) + (R() - 0.4) * H * 0.07); c.stroke(); } });
  for (const u of [0, 0.22, 0.46, 0.72, 1]) { const [x, y, s] = P(u); seivas(c, x - H * 0.03 * s, y, y - H * 1.05 * s, H * 0.030 * s); for (const k of [0.25, 0.58, 0.88]) { c.strokeStyle = '#5A4A3E'; c.lineWidth = H * 0.014 * s; c.beginPath(); c.ellipse(x, y - H * k * s, H * 0.060 * s, H * 0.020 * s, -0.3, 0, 2 * PI); c.stroke(); } lumipallo(c, x, y, H * 0.12 * s, H * 0.045 * s); }
}
export function vene(c, w, h) {   // kumottu puuvene lumessa, pohja ylöspäin, köli ja limilaudat, paksu lumi selässä
  const X = (v) => v * w, Y = (v) => v * h, ala = 0.86, muoto = [[X(0.02), Y(ala - 0.10)], [X(0.12), Y(0.46)], [X(0.30), Y(0.30)], [X(0.55), Y(0.26)], [X(0.80), Y(0.33)], [X(0.93), Y(0.50)], [X(0.985), Y(ala - 0.12)], [X(0.93), Y(ala)], [X(0.5), Y(ala + 0.03)], [X(0.08), Y(ala)]];
  kaari(c, muoto); c.fillStyle = lg(c, 0, Y(0.25), 0, Y(0.9), [[0, '#8E8279'], [0.5, '#6A5D56'], [1, '#3A3236']]); c.fill(); c.save(); c.clip(); for (let i = 0; i < 6; i++) { const y = 0.44 + 0.075 * i; c.strokeStyle = al('#1C120D', 0.75); c.lineWidth = Y(0.014); c.beginPath(); c.moveTo(X(-0.02), Y(y + 0.17)); c.bezierCurveTo(X(0.20), Y(y - 0.02), X(0.75), Y(y - 0.04), X(1.02), Y(y + 0.17)); c.stroke(); c.strokeStyle = al('#D8CFC8', 0.32); c.lineWidth = Y(0.008); c.beginPath(); c.moveTo(X(-0.02), Y(y + 0.185)); c.bezierCurveTo(X(0.20), Y(y - 0.005), X(0.75), Y(y - 0.025), X(1.02), Y(y + 0.185)); c.stroke(); } c.restore();
  kaari(c, [[X(0.10), Y(0.49)], [X(0.17), Y(0.34)], [X(0.32), Y(0.19)], [X(0.55), Y(0.145)], [X(0.78), Y(0.22)], [X(0.90), Y(0.40)], [X(0.925), Y(0.52)], [X(0.80), Y(0.43)], [X(0.68), Y(0.40)], [X(0.52), Y(0.41)], [X(0.38), Y(0.385)], [X(0.24), Y(0.45)]]); c.fillStyle = lg(c, 0, Y(0.14), 0, Y(0.5), [[0, '#FAFCFF'], [0.5, '#DDE7F6'], [1, '#8FA6CF']]); c.fill();
  kaari(c, [[X(-0.02), Y(1.05)], [X(0.0), Y(0.80)], [X(0.12), Y(0.80)], [X(0.35), Y(0.90)], [X(0.62), Y(0.89)], [X(0.88), Y(0.80)], [X(1.0), Y(0.78)], [X(1.02), Y(1.05)]]); c.fillStyle = lg(c, 0, Y(0.78), 0, Y(1), [[0, '#F4F8FF'], [1, '#C6D4EC']]); c.fill();
}
// puhelimen kuva: sama talon piirros, avoin portti ja kaksi tulta (ei tekstiä)
export function puhelinKuva(c, w, h) { c.fillStyle = lg(c, 0, 0, 0, h, [[0, '#26407F'], [0.62, '#7F8FCB'], [0.63, '#DCE7F8'], [1, '#B9CBE8']]); c.fillRect(0, 0, w, h); const s = Math.min(w, h * 1.1) * 0.92, o = new OffscreenCanvas(800, 800); I.juhlatalo(o.getContext('2d'), 800, 800, { valot: 1 }); c.drawImage(o, w / 2 - s * 0.5, h * 0.80 - s * 0.84, s, s); for (const x of [0.16, 0.84]) { c.fillStyle = rg(c, w * x, h * 0.80, 0, h * 0.16, [[0, '#FFF3C2'], [0.25, '#FFB347'], [1, 'rgba(255,150,60,0)']]); c.beginPath(); c.arc(w * x, h * 0.80, h * 0.16, 0, 2 * PI); c.fill(); } }

// ---- maailma. T: {V, valot (talo), kull (tasot), aita 0|1 katkennut, pyora 0|1, ulkotulet, lisat, sade}
export function lahtiMaailma(T, t) {
  const V = T.V, tu = T.tulet ?? 1, va = T.valot ?? 1, tausta = [
    taivas(V, 130, -2, 86, { kajo: T.kajo, otava: T.otava, kuu: T.kuu, tahdet: T.tahdet }),
    vaaraTaso('a', 0, -4, 118, 330, 46, { kerros: 0, siemen: 3, puut: 0.035, jyrkka: 0.34 }), vaaraTaso('b', 14, -4, 100, 290, 32, { kerros: 1, siemen: 8, puut: 0.09, jyrkka: 0.28 }),
    vaaraTaso('c', -8, -2.5, 82, 250, 17, { kerros: 2, siemen: 12, puut: 0.24, jyrkka: 0.20, taajuus: 1.4 }),
    { l: 'kuva', kuva: kuva('harju', 4096, 760, harju), x: -50, y: -1.4, z: 46, w: 110, h: 20.4, sumuK: 1, havi: [-1.0, 1.6, 0, 1] },
    maaTaso('lahti', [-150, -70, 150, 117], 116, { piirto: (c, w, h) => I.jaa(c, w, h, { siemen: 4 }), verkko: [60, 60], timantti: 0 }) ];
  const rannat = [   // maa nousee jäältä kinoksena kummallakin rannalla
    kinosTaso(2, -24, -1.6, 20, 40, 5.2), kinosTaso(5, 30, -1.7, 21, 44, 5.6), kinosTaso(3, -27, -1.15, 12.5, 34, 3.0), kinosTaso(4, 27, -1.2, 14.5, 36, 3.2) ];
  const metsa = [ [1, -33, 15, 12], [3, -29.4, 13.6, 9.5], [2, -36.5, 11, 13], [4, -30.5, 10.2, 7.0], [2, -14.4, 17, 9], [1, -11.6, 18.5, 7.4], [3, 33.5, 19, 13], [1, 31.2, 16.8, 10.5], [4, 36.5, 15.5, 12.5], [2, 11.4, 18.6, 9.4], [4, 8.6, 20, 7.2], [3, 40, 13, 13] ].map(([s, x, z, h]) => [kuusiTaso(s, x, -0.2, z, h), varjo(x + 0.6, z, h * 0.44, h * 0.20, 115, 0.35)]);
  const koti = [ I.lumiTaso('koti', [-34, -9, -2, 13], 115.5, {}), varjo(KOTI.x + 0.4, KOTI.z + 0.3, 8.6, 4.4, 115, 0.5), mokki(KOTI.x, 0, KOTI.z, { savy: T.mokkiSavy || [0.92, 0.94, 1.05] }),
    { l: 'kuva', kuva: kuva('riukuaita', 4096, 330, riukuaita), x: -19.3, y: -0.10, z: 5.2, w: 19.6, h: 1.58, til: 0.2, jaa: true }, varjo(-19.3, 5.2, 20, 0.7, 115, 0.30),
    { l: 'kuva', kuva: kuva('vene', 1800, 620, vene), x: VENE.x, y: -0.14, z: VENE.z + 0.35, w: 3.7, h: 0.98, til: 0.3, jaa: true, havi: [-0.13, 0.06, 0, 1] }, varjo(VENE.x, VENE.z + 0.3, 4.6, 1.5, 114, 0.5),
    { l: 'kuva', kuva: kuva('aitaS' + (T.aita ? 1 : 0), 1400, 1100, (c, w, h) => aitaSyvyyteen(c, w, h, { katkennut: T.aita })), x: AITA + 0.55, y: -0.36, z: T.aitaZ ?? -0.25, w: 3.3, h: 2.6, til: 0.2, jaa: true },
    !T.eiPyoraa && { l: 'kuva', kuva: kuva('pyoraN', 1500, 1000, (c, w, h) => { c.save(); c.translate(w * 0.5, h * 0.96); c.rotate(-0.05); I.piirraPyora(c, { x: -40, y: 0, korkeus: 1500, suunta: 1, vaihe: 0.2 }); c.restore(); for (const [x, y, r] of [[0.375, 0.235, 60], [0.62, 0.30, 90]]) lumipallo(c, w * x, h * y, r, 16); }), x: AITA + 2.7, y: -0.06, z: 0.30, w: 1.8 * 1500 / 1500 * 1.0 * 1.5 / 1.25, h: 1.44, til: 0.3, jaa: true }, !T.eiPyoraa && varjo(AITA + 2.7, 0.3, 2.2, 0.5, 114, 0.4),
    jalkijono([[KOTI.x - 0.6, 6.9], [-19, 3.4], [-16.6, 0.9], [VENE.x - 0.5, 0.0]], 113, { k: 0.5 }) ];
  const juhla = [ varjo(JUHLA.x, JUHLA.z + 0.2, 15, 5, 115, 0.5), [0, 1, 2].map((i) => valolaikka(JUHLA.x + (I.TALO_IKK[i][0] - 0.45) * 13.4, JUHLA.z - 3.0, 3.2, 5.4, 112, ker(LAMPPU, 1.0), 0.55 * va)), juhlataloTaso(JUHLA.x, 0, JUHLA.z, { w: 13.4, valot: va }),
    [[JUHLA.x - 3.1, 0], [JUHLA.x + 1.1, 1]].map(([x, i]) => [valolaikka(x, 5.4, 4.6, 3.0, 111, ker(LAMPPU, 1.1), 0.6 * tu), ulkotuli('l' + i, x, 0, 5.6, 0.62, t, tu)]) , T.portti !== 0 && portti(JUHLA.x - 1.0, 5.2) ];
  const etu = [ kuusiTaso(2, 13.6, -1.2, -33, 8.2, { jaa: true }), kinosTaso(5, 4, -1.9, -36.5, 26, 3.4), kinosTaso(2, -6.5, -2.0, -38, 22, 3.2) ];
  return maailma(V, MAA, [tausta, rannat, metsa, koti, juhla, etu, T.kull, T.lisat, T.sade && lumisade(T.sade.x ?? 0, -0.5, T.sade.z ?? -36, 14, 14, T.sade.n ?? 2600, { koko: 0.028, vaj: 0.31, aika: t, alfa: 0.75 })],
    T.pisteet || [piste(JUHLA.x - 1, 1.6, 6.5, LAMPPU, 1.6 * tu, 3.0)]);
}
const portti = (x, z) => [-2.6, 1.6].map((d) => ({ l: 'kuva', kuva: kuva('portinpylvas', 160, 560, (c, w, h) => { c.fillStyle = lg(c, w * 0.25, 0, w * 0.75, 0, [[0, '#FFFDF6'], [1, '#A9A3A6']]); c.fillRect(w * 0.28, h * 0.12, w * 0.44, h * 0.88); lumipallo(c, w * 0.5, h * 0.10, w * 0.38, h * 0.06); lumipallo(c, w * 0.5, h * 0.99, w * 0.6, h * 0.05); }), x: x + d, y: -0.05, z, w: 0.44, h: 1.55, til: 0.3 }));
function harju(c, w, h) {   // harju metsineen: samat männyt pieninä, kaksi isoa mäntyä erottuu harjanteella; laskee kummassakin päässä jäälle
  const R = rnd(44), Y = (x) => h * (0.97 - 0.50 * Math.pow(Math.sin(Math.min(1, Math.max(0, x)) * PI), 0.8) - 0.02 * Math.sin(x * 21)), ps = [[0, h]]; for (let i = 0; i <= 160; i++) ps.push([w * i / 160, Y(i / 160)]); ps.push([w, h]);
  const S = [1, 2, 3, 4, 5].map((s) => { const o = new OffscreenCanvas(400, 640), x = o.getContext('2d'); x.filter = 'brightness(0.60) saturate(0.75)'; I.manty(x, 400, 640, { siemen: s }); return o; });
  const leima = (x, H, s, dy = 0) => c.drawImage(S[s % 5], x * w - H * 0.3125, Y(x) - H * 0.965 + dy, H * 0.625, H);
  for (let i = 0; i < 130; i++) { const x = 0.03 + 0.94 * (i + R()) / 130; if (x > 0.60 && x < 0.80) { R(); R(); continue; } leima(x, h * (0.17 + 0.13 * R()), Math.floor(R() * 5), h * 0.03); }
  polku(c, ps); c.fillStyle = lg(c, 0, h * 0.4, 0, h, [[0, '#D3DFF3'], [0.5, '#A9BCE0'], [1, '#8DA2CE']]); c.fill(); c.save(); c.clip(); for (let i = 0; i < 60; i++) { const x = R() * w, y = Y(x / w) + h * 0.5 * R(); c.fillStyle = al(i % 2 ? '#FFFFFF' : '#6F86B8', 0.12); c.beginPath(); c.ellipse(x, y, w * (0.02 + 0.04 * R()), h * 0.03, 0.05, 0, 2 * PI); c.fill(); } c.restore();
  for (let i = 0; i < 46; i++) { const x = 0.05 + 0.9 * R(); if (x > 0.58 && x < 0.82) { R(); continue; } leima(x, h * (0.20 + 0.10 * R()), i, h * (0.04 + 0.05 * R())); }
  leima(0.690, h * 0.50, 4); leima(0.722, h * 0.46, 1);
}

// ---- koekuvat ----
const RUSKO = VALO.rusko, KAJO = { x: -6, y: 1, r: 34, k: 0.9, v: ker(lin('#FFB48A'), 0.55) };
const LAAJA = { x: 0, y: 6.2, z: -48, f: 0.37, sy: -0.16, kohd: 58, aukko: 5 };
const PIHA = { x: -13.6, y: 1.35, z: -6.6, f: 0.37, sy: -0.02, kohd: 7.2, aukko: 7 };
const istuu = (tr, o = {}) => { const k = kullervo('koti', tr, { x: VENE.x + 0.30, y: 0.03, z: VENE.z + 0.05, asento: { ...ASENNOT.laulaa, ilme: 'lepo', suuAukko: 0, ...o.asento }, suunta: 1, varjo: 110, korttiKuva: o.korttiKuva, avain: o.avain }); return k; };
export const kuvat = [
  { id: '01a', t: 4.0, nimi: 'Kaksi rantaa', f: (S, t, tr) => { const k = istuu(tr); return { maailma: lahtiMaailma({ V: RUSKO, kajo: KAJO, kull: k.tasot, sade: { n: 1400 } }, t), kam: LAAJA }; } },
  { id: '01b', t: 13.0, nimi: 'Kumotulla veneellä', f: (S, t, tr) => { const k = istuu(tr); return { maailma: lahtiMaailma({ V: RUSKO, kajo: KAJO, kull: [k.tasot, huuru(k.suu, 1)] }, t), kam: PIHA }; } },
  { id: '17b', t: 766.0, nimi: 'Lopun maisema', f: (S, t, tr) => { const V = VALO.yo, k = kullervo('loppu', tr, { x: JUHLA.x - 0.5, y: 0.35, z: JUHLA.z - 0.6, asento: { ...ASENNOT.laulaa, ilme: 'suru' }, suunta: -1, varjo: 110 }); return { maailma: lahtiMaailma({ V, valot: 0, kull: k.tasot, aita: 1, eiPyoraa: 1, otava: { x: -10, y: 40, w: 30 }, sade: { n: 500 } }, t), kam: LAAJA }; } },
];
