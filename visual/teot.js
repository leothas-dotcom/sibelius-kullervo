// teot.js: illan tekojen asennot keho.js:n rigille. Puhtaita funktioita: v 0..1 -> asento piirraKeho:lle (ei tilaa, ei satunnaisuutta).
// Yksikkö = pään mitta (hahmo 7,5 yks. = 1,8 m), x eteen, y ylös maasta, origo hahmon jalkojen kohdalla.
// Pystypinnat (ovi, aita) ovat hahmon edessä kohdassa x. keho.js:ää ja hahmo.js:ää ei muuteta.
import { ASENNOT, kavely, TOIMINNOT, PYORA, sekoitaAsento, ikOte, ikOteSovita, luuranko, kulmaA } from './keho.js';
import { ILMEET, sekoita } from './hahmo.js';

const DR = Math.PI / 180;
const { sin, cos, PI, hypot } = Math;
const clamp = (x, a = 0, b = 1) => (x < a ? a : x > b ? b : x);
const lerp = (a, b, k) => a + (b - a) * k;
const lerp2 = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];
const pehmea = (x) => { const t = clamp(x); return t * t * (3 - 2 * t); };
const sst = (a, b, x) => pehmea((x - a) / (b - a));
const suunta = (kulma) => [sin(kulma * DR), -cos(kulma * DR)];          // 0 = alas, 90 = eteen, 180 = ylös
const ilme = (pohja, o = {}) => ({ ...(typeof pohja === 'string' ? ILMEET[pohja] : pohja), ...o });
const asento = (pohja, o) => ({ ...pohja, ...o, istuinLaji: 'ei' });
const ik = (ranne, kulma, paino = 1) => [ranne[0], ranne[1], kulma, paino];

// ---------------- 1 juoksu ----------------
const rot = (a, t) => [a[0] * cos(t) - a[1] * sin(t), a[0] * sin(t) + a[1] * cos(t)];
const KANTA = [-0.24, -0.28], PAKIA = [0.55, -0.28];
const tasaJ = (x) => [x, 0.28, 0];
const kantaJ = (x, k) => { const p = rot(KANTA, -k * DR); return [x - p[0], -p[1], k]; };
const pakaJ = (x, k) => { const p = rot(PAKIA, -k * DR); return [x - p[0], -p[1], k]; };
const ilmaJ = (x, y, k) => [x, y, k];
// neljä avainta 1/8 välein (isku, puristus, työntö, irtoaminen); avaimet 4..7 peilattu (sama kuin k07.js:n juoksusykli)
const JK = [
  { ly: 3.95, s1: 9, s2: 12, kaula: 2, paa: -3, vE: [-45, 88, 6], vT: [40, 96, 0], jE: kantaJ(0.95, -15), jT: ilmaJ(-1.5, 1.0, 62) },
  { ly: 3.70, s1: 11, s2: 13, kaula: 2, paa: -3, vE: [-32, 86, 6], vT: [28, 92, 0], jE: tasaJ(0.276), jT: ilmaJ(-0.3, 1.75, 70) },
  { ly: 4.00, s1: 10, s2: 12, kaula: 2, paa: -3, vE: [0, 86, 4], vT: [0, 90, 0], jE: ilmaJ(-0.558, 0.38, 14), jT: ilmaJ(1.2, 1.75, 30) },
  { ly: 4.30, s1: 9, s2: 11, kaula: 2, paa: -3, vE: [32, 90, 4], vT: [-28, 90, 0], jE: pakaJ(-1.15, 40), jT: ilmaJ(1.55, 1.1, 5) },
];
/** Yhden syklin (kaksi askelta) pituus pään mittoina: kohtaus siirtää x:ää tämän verran per v 0..1, niin jalat eivät liu'u. */
export const JUOKSU_ASKEL = (JK[0].jE[0] - JK[3].jE[0]) * (8 / 3);
const JUOKSU_ILME = ilme('paatos', { suuAukko: 0.22, suuKaari: 0.2, kulmaKurtistus: 0.1, katseY: -0.15 });
const NAURU_ILME = ilme('paatos', { suuAukko: 0.35, suuKaari: 0.7, suuLeveys: 0.4, leukaAlas: 0.2, kulmaSisa: 0.1, kulmaUlko: 0.35, kulmaKurtistus: 0, luomiAukko: 0.6, alaluomiJannitys: 0.45, poskiJannitys: 0.5, leuanTyonto: 0.2, katseY: -0.15 });
const peilaaJ = (a) => ({ ...a, jE: a.jT, jT: a.jE, vE: a.vT, vT: a.vE });
export function juoksu(v = 0, { ilo = 0 } = {}) {
  const w = (((v % 1) + 1) % 1) * 8, i = Math.floor(w), f = w - i, q = clamp(ilo);
  const avain = (j) => { const jj = j % 8, a = JK[jj % 4]; return { ...ASENNOT.kavely_kontakti, kE: 1, kT: 1, olat: 0.05, ...(jj < 4 ? a : peilaaJ(a)) }; };
  const b = sekoitaAsento(avain(i), avain(i + 1), f);
  return asento(b, { paa: b.paa - 10 * q, kaula: b.kaula - 3 * q, ilme: sekoita(JUOKSU_ILME, NAURU_ILME, q) });
}

// ---------------- 2 juoksu, tähtisädetikku lähikädessä ----------------
export const TIKKU = { pituus: 0.9, kulma: 58, ranne: [1.45, 5.55] };   // kulma vaakatasosta ylös-eteen (astetta)
export function juoksuTikku(v = 0, p = {}) {
  const b = juoksu(v, p), bob = b.ly - 4.0;
  return { ...b, ikE: ik([TIKKU.ranne[0], TIKKU.ranne[1] + 0.6 * bob], 112), kE: 2 };
}
/** Tikun kärki kankaalla (px). k = piirraKeho:n paluuarvo, s = hahmon suunta. Tikku piirretään k.otteet.E:stä tähän. */
export function tikunKarki(k, s = 1) {
  const L = TIKKU.pituus * k.Hpx;
  return [k.otteet.E[0] + s * L * cos(TIKKU.kulma * DR), k.otteet.E[1] - L * sin(TIKKU.kulma * DR)];
}

// ---------------- 3 talutus ----------------
/** Pyörän keskiön x-siirto (yks.) hahmon origosta: piirraPyora(ctx, {x: X + PYORA_TALUTUS.dx * H, y, korkeus: 7.5 * H}) ENNEN hahmoa. */
export const PYORA_TALUTUS = { dx: 0.3 };
const kahva = (p) => [p[0] + PYORA_TALUTUS.dx, p[1]];
/** v 0..1 = kaksi askelta; katse -1 (alas, painuksissa) .. 1 (ylös, kauas). putoaa 0..1 = jalka pettää: lantio putoaa PUTOUS yks. suoraan alas ja vartalo jää pystyyn
 * käsivarsien varaan (kohtaus asettaa jalat). Kädet pysyvät kahvoissa: ote sovitetaan ranteen taittorajaan (ikOteSovita). */
export const PUTOUS = 0.85, TYONTO = 0.70;   // lantio putoaa 20 cm ja pyörä rullaa samalla 17 cm eteen: käsivarret ojentuvat ja kädet pysyvät kahvoissa (mitattu: kaukokäden kulma 81, tavoite 80; ilman työntöä ranne taittuu yli rajan)
// keno 0..1 (raati 6: jalka petti, eikä vartalo reagoinut): ylävartalo horjahtaa eteen ohjaustangon päälle 16–20 astetta ja pyörä rullaa käsien varassa vielä KENO_TYONTO eteen
// (mitattu: putoaa 1 + keno 1 -> lähikäsivarren ojennus 1,94 / 2,0, kaukokäden kulma 84, tavoite 80)
export const KENO_TYONTO = 0.6;
export function talutus(v = 0, { katse = 0, putoaa = 0, keno = 0 } = {}) {
  const w = kavely(v), c = clamp(katse, -1, 1), p = clamp(putoaa), kn = clamp(keno), ty = TYONTO * p + KENO_TYONTO * kn, G = (q) => [q[0] + PYORA_TALUTUS.dx + ty, q[1]];
  const b = asento(w, { s1: w.s1 + 5 - 6 * p + 16 * kn, s2: w.s2 + 7 - 8 * p + 20 * kn, ly: w.ly - PUTOUS * p, kaula: 12 - 8 * c, paa: 8 - 18 * c, olkaEteen: 0.1,
    kE: 2, kT: 2, zT: 1, ilme: ilme('lepo', { katseY: -0.5 * c }) });
  const k0 = luuranko({ ...b, ikE: [0, 0, 0, 0], ikT: [0, 0, 0, 0] });
  b.ikE = ikOteSovita(k0.SE, G(PYORA.kahvaE), suunta(78));
  b.ikT = ikOteSovita(k0.ST, G(PYORA.kahvaT), suunta(80));
  b.pyoraDx = ty;   // kohtaus piirtää pyörän tämän verran edemmäs (yks.)
  return b;
}

// ---------------- 4 koputus ----------------
// nyrkin etummaisin kohta (rystyset) ranteesta, käden kulmalla 104 astetta, rigin yksikköä
const RYSTY = [0.45, 0.14];
export const KOPUTUS = { x: 1.55, y: 5.5, vali: 0.35 };
/** v 0 rystyset 0,35 irti pinnasta, v 1 rystyset pinnassa kohdassa x (korkeus 5,5). voima 0 varovainen .. 1 kova. */
export function koputus(v = 0, { x = KOPUTUS.x, voima = 0 } = {}) {
  const e = pehmea(v), f = clamp(voima), S = ASENNOT.seisoo;
  const gap = KOPUTUS.vali * (1 - e), isku = f * e;
  const b = asento(S, {
    lx: -0.05 + 0.06 * isku, s1: lerp(-3, 3, f) + 4 * isku, s2: lerp(10, 8, f) + 3 * isku,
    kaula: lerp(20, 12, f), paa: lerp(24, 8, f), olat: 0.05 + 0.15 * f,
    jE: f > 0.5 ? [0.75, 0.28, 0] : S.jE, kT: lerp(0, 1, f),
    ilme: sekoita(ilme('orpo', { katseY: 0.55, suuKaari: -0.15 }), ilme('uhma', { suuAukko: 0.12 }), f),
  });
  b.kE = lerp(1.25, 1, f);   // varovaisena rystynen hieman muita edellä (ote-nyrkki), kovana tiukka nyrkki
  // ranne: rystyset pinnassa; voimakkaassa koputuksessa käsi vedetään myös alemmas ja taakse (ranne napsahtaa)
  const W = [x - gap - RYSTY[0], KOPUTUS.y - RYSTY[1] - 0.06 * f * (1 - e)];
  b.ikE = ik(W, 104 + 22 * (1 - e) * (0.4 + f) - 4 * f * e + 6 * (1 - f) * e);
  return b;
}

// ---------------- 5 hakkaaminen ----------------
export const HAKKAA = { x: 2.0 };
/** Kaksi nyrkkiä vuorotellen pystypintaan kohdassa x: v 0 lähikäsi pinnassa, v 0,5 kaukokäsi pinnassa (jaksollinen). */
export function hakkaa(v = 0, { x = HAKKAA.x } = {}) {
  const c = cos(2 * PI * v), uE = pehmea((1 + c) / 2), uT = 1 - uE, U = ASENNOT.uhma;
  const b = asento(U, {
    lx: (x - HAKKAA.x) + 0.04 * c, ly: 3.72, s1: 12 + 2 * c, s2: 15 + 3 * c, kaula: 18, paa: 8, olat: 0.3, kE: 1, kT: 1, zT: 1,
    jE: [U.jE[0] + (x - HAKKAA.x), U.jE[1], U.jE[2]], jT: [U.jT[0] + (x - HAKKAA.x), U.jT[1], U.jT[2]],
    ilme: ilme('raivo', { huuto: 0.8, suuAukko: 0.7, leukaAlas: 0.3, luomiAukko: 0.35 }),
  });
  // isku: nyrkki pinnassa (ranne 0,42 pinnan takana); vedetty: nyrkki kasvojen edessä-alla, kyynärpää jyrkässä koukussa
  // kaari: lähikäsi lyö ylätietä, kaukokäsi alatietä, jotteivät nyrkit kohtaa puolivälissä (ei kahta kättä yhdessä kasvojen edessä)
  const kasi = (u, vedetty, osuma, mutka) => {
    const W = lerp2(vedetty, osuma, u); W[1] += mutka * sin(PI * u);
    return ik(W, lerp(150, 122, u));
  };
  b.ikE = kasi(uE, [x - 1.6, 4.55], [x - 0.42, 5.45], 0.3);
  b.ikT = kasi(uT, [x - 1.0, 4.45], [x - 0.42, 5.55], -0.25);
  return b;
}

// ---------------- 6 olkapää ----------------
/** Olan kärjen (ääriviivan etummaisen kohdan) x yksikköinä, kun v = 1: ovi/pinta piirretään tähän, ennen hahmoa. Pää ja nyrkit jäävät pinnan taakse. */
export const OLKAPAA_X = 2.4;
export function olkapaa(v = 0) {
  const e = pehmea(v);
  const taka = asento(ASENNOT.uhma, { lx: -0.55, ly: 3.6, s1: -2, s2: 2, kaula: 14, paa: 12, olat: 0.3, olkaEteen: 0.05,
    jE: [1.15, 0.28, 0], jT: [-1.35, 0.28, 0], kE: 1, kT: 1, zT: 1, vE: [-4, 112, 0], vT: [20, 118, 0], ilme: ilme('uhma') });
  const osuu = asento(ASENNOT.uhma, { lx: 0.55, ly: 3.45, s1: 30, s2: 36, kaula: -4, paa: 10, olat: 0.65, olkaEteen: 0.4, kaanto: 0.68,
    jE: [1.5, 0.28, 0], jT: [-1.2, 0.55, 30], kE: 1, kT: 1, zT: 1, vE: [-50, 170, 10], vT: [-62, 178, 0], ilme: ilme('raivo', { luomiAukko: 0.15, suuAukko: 0.55, katseY: 0.3 }) });
  const b = sekoitaAsento(taka, osuu, e);
  b.ilme = sekoita(taka.ilme, osuu.ilme, e);
  return b;
}

// ---------------- 7 vääntö: pyörän vanne ----------------
export const VANNE = { x: 1.15, y: 3.62, r: PYORA.r, kulma: 70 };   // kulma: lähikäden otteen kulma vanteen keskeltä (astetta, 0 = eteen); kaukokäsi vastakkaisella puolella
const TAITTO_MAX = 68 * DR;
/** Vanteen kehän piste yksikköinä keskipisteen suhteen. a = kulma astetta, taitto 0..1. Vanne taittuu otteiden välisen akselin poikki kulkevaa taitosta pitkin. */
export function vanneKohta(a, taitto = 0, r = VANNE.r) {
  const t = clamp(taitto), rad = (a - VANNE.kulma) * DR;
  const mutka = 1 + (0.035 * sin(2 * rad + 0.6) + 0.02 * sin(3 * rad)) * (1 - t);      // lievä mutka jo ennestään
  const u = r * cos(rad) * mutka, w = r * sin(rad) * mutka;                             // u kohti lähikäden otetta, w taitoksen suunta
  const fi = TAITTO_MAX * t, u2 = u * cos(fi), w2 = w - Math.abs(u) * sin(fi) * 0.62;   // puoliskot kääntyvät toisiaan kohti
  const k = VANNE.kulma * DR, U = [cos(k), sin(k)], W = [-sin(k), cos(k)];
  return [u2 * U[0] + w2 * W[0], u2 * U[1] + w2 * W[1]];
}
/** Vanteen taittuma väännön vaiheessa v (sama arvo annetaan piirraVanne:lle). */
export const vaantoTaitto = (v) => pehmea((v - 0.15) / 0.85);
export function vaanto(v = 0) {
  const e = pehmea(v), t = vaantoTaitto(v), C = [VANNE.x, VANNE.y];
  const osa = (a) => { const p = vanneKohta(a, t); return [C[0] + p[0], C[1] + p[1]]; };
  const P = ASENNOT.polvillaan;
  const b = asento(P, {
    lx: -0.2 - 0.05 * e, ly: 2.15 - 0.05 * e, s1: lerp(4, 16, e), s2: lerp(8, 26, e), kaula: lerp(12, 22, e), paa: lerp(14, 18, e),
    olat: lerp(0.1, 0.45, e), olkaEteen: 0.1 * e, kE: 2, kT: 2, zT: 8,
    ilme: sekoita(ilme('paatos', { katseY: 0.5 }), ilme('raivo', { suuAukko: 0.3, katseY: 0.4, luomiAukko: 0.3 }), e),
  });
  const GE = osa(VANNE.kulma + 180), GT = osa(VANNE.kulma);
  b.ikE = ikOte(GE, suunta(lerp(84, 70, e)));          // lähikäsi alhaalla edessä
  b.ikT = ikOte(GT, suunta(lerp(96, 110, e)));         // kaukokäsi ylhäällä vanteen päällä
  return b;
}
/** Pyörän vanne pinnoineen. x, y = keskipiste px, H = pään mitta px, taitto 0..1. Piirretään ENNEN hahmoa. */
export function piirraVanne(ctx, { x, y, H, taitto = 0, r = VANNE.r }) {
  const t = clamp(taitto);
  const P = (a, rr = r) => { const p = vanneKohta(a, t, rr); return [x + p[0] * H, y - p[1] * H]; };
  const keha = (rr, vari, lw) => {
    ctx.strokeStyle = vari; ctx.lineWidth = lw * H; ctx.beginPath();
    for (let i = 0; i <= 120; i++) { const q = P(VANNE.kulma + i * 3, rr); if (i) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]); }
    ctx.stroke();
  };
  const jana = (a, b) => { ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke(); };
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'miter';
  // pinnat: navasta kehälle; taittuessa osa irtoaa toisesta päästään ja törröttää
  const napa = [x, y - (t * 0.12) * H];
  ctx.strokeStyle = '#73756F'; ctx.lineWidth = Math.max(1, 0.022 * H);
  for (let i = 0; i < 18; i++) {
    const a = VANNE.kulma + 10 + i * 20, q = P(a, r - 0.14);
    const irti = (i === 2 || i === 7 || i === 13) ? sst(0.2, 0.6, t) : 0;
    if (!irti) { jana(napa, q); continue; }
    const loose = [lerp(q[0], x + cos(a * DR * 1.3) * 0.9 * r * H, irti), lerp(q[1], y - sin(a * DR * 1.3) * 0.9 * r * H, irti)];
    ctx.beginPath(); ctx.moveTo(napa[0], napa[1]); ctx.quadraticCurveTo((napa[0] + q[0]) / 2 + irti * 0.25 * H, (napa[1] + q[1]) / 2 - irti * 0.2 * H, loose[0], loose[1]); ctx.stroke();
  }
  keha(r - 0.04, '#1E1B19', 0.2);
  keha(r - 0.02, '#2C2825', 0.13);
  keha(r - 0.14, '#73756F', 0.09);
  keha(r - 0.125, '#A9AAA4', 0.045);
  ctx.fillStyle = '#A9AAA4'; ctx.strokeStyle = '#2C2825'; ctx.lineWidth = 0.035 * H;
  ctx.beginPath(); ctx.arc(napa[0], napa[1], 0.11 * H, 0, 2 * PI); ctx.fill(); ctx.stroke();
  ctx.restore();
}

// ---------------- 8 oven nosto ----------------
export const OVI = { x: 1.45 };
// kolme avainta: v 0 kyykyssä (ote matalalla), v 0,5 ovi vyötäröllä, v 1 seisoo pystyn oven takana
const OVI_KEHO = [
  { lx: -0.75, ly: 1.75, s1: 34, s2: 44, kaula: 36, paa: 22, olat: 0.1, olkaEteen: 0.1, jE: [0.55, 0.28, 0], jT: [-1.35, 0.78, 45] },
  { lx: -0.35, ly: 3.2, s1: 18, s2: 24, kaula: 24, paa: 16, olat: 0.3, olkaEteen: 0.05, jE: [0.75, 0.28, 0], jT: [-1.0, 0.28, 0] },
  { lx: -0.02, ly: 3.95, s1: 3, s2: 8, kaula: 18, paa: 18, olat: 0.3, olkaEteen: 0.05, jE: [0.7, 0.28, 0], jT: [-0.6, 0.28, 0] },
];
// otteet suhteessa oveen: [dx oven pinnasta, y, käden kulma]; E = lähikäsi, T = kaukokäsi
const OVI_E = [[-0.2, 0.9, 55], [-0.14, 3.55, 92], [-0.04, 3.6, 100]];
const OVI_T = [[-0.02, 1.0, 55], [-0.05, 3.75, 100], [-0.24, 5.0, 150]];
const kolme = (avaimet, v) => { const w = clamp(v) * 2, i = w >= 1 ? 1 : 0, f = w - i; return [avaimet[i], avaimet[i + 1], f]; };
/** Lähi- ja kaukokäden otekohdat (yks.) vaiheessa v: ovi piirretään näiden kautta. */
export function oviOtteet(v = 0, { x = OVI.x } = {}) {
  const u = lerp(clamp(v), pehmea(v), 0.6);
  return Object.fromEntries([['E', OVI_E], ['T', OVI_T]].map(([s, t]) => { const [a, b, f] = kolme(t, u); return [s, [x + lerp(a[0], b[0], f), lerp(a[1], b[1], f)]]; }));
}
export function oviNosto(v = 0, { x = OVI.x } = {}) {
  const u = lerp(clamp(v), pehmea(v), 0.6), [a, c, f] = kolme(OVI_KEHO, u);
  const b = asento(ASENNOT.seisoo, { kE: 2, kT: 2, zT: 8, ilme: ilme('suru', { luomiAukko: 0.3, suuAukko: 0.15 }) });
  for (const key of ['lx', 'ly', 's1', 's2', 'kaula', 'paa', 'olat', 'olkaEteen']) b[key] = lerp(a[key], c[key], f);
  b.lx += x - OVI.x;
  for (const key of ['jE', 'jT']) { b[key] = a[key].map((q, i) => lerp(q, c[key][i], f)); b[key][0] += x - OVI.x; }
  const G = oviOtteet(v, { x });
  for (const [s, t] of [['E', OVI_E], ['T', OVI_T]]) { const [p, q, g] = kolme(t, u); b['ik' + s] = ikOte(G[s], suunta(lerp(p[2], q[2], g))); }
  return b;
}
/** Seisoo pää painuksissa, lähikämmen litteänä ovea vasten, silmät kiinni. v 0 kädet alhaalla. */
export function kammenOveen(v = 0, { x = OVI.x } = {}) {
  const e = pehmea(v), S = ASENNOT.seisoo;
  const pohja = asento(S, { lx: -0.1 + (x - OVI.x), s1: -2, s2: lerp(7, 16, e), kaula: lerp(12, 28, e), paa: lerp(6, 40, e), olat: 0.05,
    jE: [S.jE[0] + (x - OVI.x), S.jE[1], S.jE[2]], jT: [S.jT[0] + (x - OVI.x), S.jT[1], S.jT[2]],
    ilme: sekoita(ilme('suru'), ilme('suru', { luomiAukko: 0, katseY: 0.6, suuAukko: 0 }), e) });
  // käsi nousee ensin vartalon vierestä ja tulee pintaan vasta lopussa (ei oven läpi välivaiheessa)
  const loppu = TOIMINNOT.kammenPintaan(1, [x - 0.6 * (1 - e), lerp(4.2, 4.95, e)], { pohja });
  const b = sekoitaAsento(pohja, loppu, sst(0, 0.7, v));
  return asento(b, { ilme: pohja.ilme });
}

// ---------------- 9 pienet ----------------
/** Molemmat kädet kuppina rinnan edessä pienen lämpimän esineen ympärillä. Palauttaa myös kuulaC [x, y] ja kuulaSade (esineen paikka yks.). */
export function lamppuKammenissa(v = 1) {
  const pohja = asento(ASENNOT.seisoo, { paa: lerp(6, 16, pehmea(v)), kaula: lerp(12, 18, pehmea(v)) });
  const b = TOIMINNOT.kuulaKanto(v, { pohja, korkeus: 0.85, katse: 1, sade: 0.3 });
  return asento(b, { ilme: sekoita(ILMEET.lepo, ilme('lepo', { luomiAukko: 0.35, katseY: 0.65, katseX: 0, suuKaari: 0.2, kulmaSisa: 0.25 }), pehmea(v)) });
}
// polvillaan -> kantapäille: polvet pysyvät maassa, reisi ja sääri kiertyvät polven ympäri (suora lantion ja nilkan sekoitus upottaisi polven maahan)
function istahdus(f) {
  const A = ASENNOT.polvillaan, B = ASENNOT.kantapailla, o = sekoitaAsento(A, B, f);
  if (f <= 0 || f >= 1) return o;
  const ka = luuranko(A), kb = luuranko(B);
  const kierra = (a, c) => { const x = Math.atan2(a[1], a[0]), d = ((Math.atan2(c[1], c[0]) - x + 3 * PI) % (2 * PI)) - PI, L = lerp(hypot(a[0], a[1]), hypot(c[0], c[1]), f); return [L * cos(x + d * f), L * sin(x + d * f)]; };
  const ero = (p, q) => [p[0] - q[0], p[1] - q[1]];
  const lantio = [0, 0];
  for (const [H, K, N, j, ho] of [['HE', 'KE', 'AE', 'jE', [-0.08, -0.1]], ['HT', 'KT', 'AT', 'jT', [0.09, -0.08]]]) {
    const polvi = lerp2(ka[K], kb[K], f), reisi = kierra(ero(ka[H], ka[K]), ero(kb[H], kb[K])), saari = kierra(ero(ka[N], ka[K]), ero(kb[N], kb[K]));
    o[j] = [polvi[0] + saari[0], polvi[1] + saari[1], o[j][2]];
    lantio[0] += (polvi[0] + reisi[0] - ho[0]) / 2; lantio[1] += (polvi[1] + reisi[1] - ho[1]) / 2;
  }
  o.lx = lantio[0]; o.ly = lantio[1];
  return o;
}
/** v 0 polvillaan, 0,5 kantapäillään, 1 kumartunut: yksi jatkuva liike. */
export function kumpuun(v = 0) {
  const u = lerp(clamp(v), pehmea(v), 0.6) * 2, P = ASENNOT.polvillaan, K = ASENNOT.kantapailla, M = ASENNOT.kumartuu;
  const ala = u < 1, f = ala ? u : u - 1;
  const o = ala ? istahdus(f) : sekoitaAsento(K, M, f);
  return asento(o, { ilme: ala ? sekoita(P.ilme, K.ilme, f) : sekoita(K.ilme, M.ilme, f) });
}
/** Istuu kantapäillään, lähikäsi koukussa edessä kämmen ylös (hiutale), katse kämmenessä. v 0 kädet reisillä. */
export function kantapaillaKammen(v = 1) {
  const e = pehmea(v), K = ASENNOT.kantapailla;
  const alku = asento(K, {});
  const loppu = asento(K, { s1: 6, s2: 14, kaula: 22, paa: 36, olat: 0.05, kE: 3, kKiertoE: 80, kPeiliE: 0 });
  const k0 = luuranko({ ...loppu, ikE: [0, 0, 0, 0] });
  loppu.ikE = ik([k0.SE[0] + 1.22, k0.SE[1] - 0.75], kulmaA([1, 0.12]));
  const b = sekoitaAsento(alku, loppu, e);
  b.ilme = sekoita(K.ilme, ilme('lepo', { luomiAukko: 0.38, katseY: 0.6, suuKaari: 0.12, kulmaSisa: 0.35, suuAukko: 0.08 }), e);
  return b;
}
/** Kämmenen päälle tulevan hiutaleen paikka kankaalla (px): k = piirraKeho:n paluuarvo. */
export const hiutaleKohta = (k) => [k.otteet.E[0], k.otteet.E[1] - 0.16 * k.Hpx];
