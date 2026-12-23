// paikat/vaara.js – VAARA JA TUISKU (kohtaus 9, 5:03,1–6:28,1). Puuton vaara suon reunasta laelle: rinne nousee vasemmalta oikealle, laelta aukeaa laakso,
// järvenselkä ja kylän valorivi. Sitten tuisku: lumi tulee oikealta vastaan (järven puolelta rinnettä ylös), kolme voimistuvaa vaihetta, kaksi kaatumista,
// valkoinen ja vajoaminen neljällä soinnulla. Valonlähde: pilvien takana oleva kuu vasemmalla ylhäällä (hajavalo, varjot oikealle); otsalamppu päässä.
// Ankkurit: c_kudos, c_teema, c_matala, aksentti_A_033, c_teema_taysi, as_molli, c_kaari, O_urkupiste, purkaus_1..4(_huippu), O_juoksu, triangeli_3,
// viime_notkahdus, loppupaisutus, lautanen_1, ketju_1..4, aksentti_A_035..038 ja aksentit B_110..127.
import * as I from '../ilta.js';
import { kumpuun } from '../teot.js';
const { kuva, lin, ker, M, VALO, sekoitaV, vaaraTaso, varjot, kullervo, huuru, lumisade, maailma, piste, keila, tuuli, rnd, hash1, ILMEET, sekoita, ASENNOT, TOIMINNOT, sekoitaAsento, aika, matka, clamp, smooth, smoother, lerp } = I;
const { lg, rg, al, polku } = M, PI = Math.PI, HU = 1.8 / 7.5;

// ================================================================ MAASTO: h(x) = lumen pinta hänen tasossaan
const PROF = [[-60, 0.25], [-16.6, 0.25], [-15.4, 0.34], [-13, 1.05], [-10, 2.25], [-7, 3.45], [-4, 4.45], [-1.5, 5.05], [0.5, 5.27], [3, 5.34], [6, 5.22], [10, 4.95], [15, 4.3], [20, 3.0], [26, 0.5], [60, -12]];
function h(x) {   // Catmull-Rom solmujen läpi
  let i = 1; while (i < PROF.length - 3 && x >= PROF[i + 1][0]) i++;
  const [p0, p1, p2, p3] = [PROF[i - 1], PROF[i], PROF[i + 1], PROF[i + 2]], u = clamp((x - p1[0]) / (p2[0] - p1[0]), 0, 1), d = p2[0] - p1[0];
  const m1 = (p2[1] - p0[1]) / (p2[0] - p0[0]) * d, m2 = (p3[1] - p1[1]) / (p3[0] - p1[0]) * d, u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * p1[1] + (u3 - 2 * u2 + u) * m1 + (-2 * u3 + 3 * u2) * p2[1] + (u3 - u2) * m2;
}
const kalt = (x) => (h(x + 0.15) - h(x - 0.15)) / 0.3;

// ================================================================ AIKAJANA
let J = null;
function jana(S) {
  if (J && J.S === S) return J;
  const a = aika, c = (n) => S.cue(n).aika;
  const T = { A: a('c_kudos'), teema: a('c_teema'), matala: a('c_matala'), uppo: a('c_isku'), taysi: a('c_teema_taysi'), huilu: a('O_huilu'), alas: a('O_juoksu_alas'), irti: c('aksentti_B_110'), molli: a('as_molli'), kaari: a('c_kaari'), urku: a('O_urkupiste'),
    p1: a('purkaus_1'), p2: a('purkaus_2'), juoksu: a('O_juoksu'), tri: a('triangeli_3'), p3: a('purkaus_3'), k1: a('purkaus_3_huippu'), p4: a('purkaus_4'), k2: a('purkaus_4_huippu'),
    notko: a('viime_notkahdus'), loppu: a('loppupaisutus'), lautanen: a('lautanen_1'), v1: a('ketju_1'), v2: a('ketju_2'), v3: a('ketju_3'), v4: a('ketju_4'), v5: a('ketju_4'), E: a('E_duuri') };
  // ASKELEET: {t = jalka maahan, x, E = lähijalka, u = uppoama m}
  const ast = []; let E = false, x = -17.02;
  const askel = (t, dx, o = {}) => { x += dx; E = !E; ast.push({ t, x, E, u: o.u ?? 0.035, dur: o.dur ?? 0.62, nosto: o.nosto ?? 0.13 }); };
  const hyppaa = (t, x0) => { x = x0; ast.push({ t: t - 0.02, x: x0 - 0.22, E: !E, u: 0.04, dur: 0, nosto: 0 }, { t: t - 0.01, x: x0 + 0.20, E, u: 0.04, dur: 0, nosto: 0 }); };
  E = true; askel(T.teema + 0.35, 0.62, { u: 0.01 }); for (let i = 1; i <= 4; i++) askel(T.teema + 0.35 + 1.27 * i, i === 1 ? 0.62 : 0.52);   // c_teema: raskaat askeleet pehmeän sykkeen tahdissa
  askel(T.matala + 0.75, 0.46, { dur: 0.95, nosto: 0.18 });
  // hanki upottaa: leikkaus keskirinteelle (matka jatkuu)
  hyppaa(a('c_isku') - 0.45, -10.4); E = false;
  askel(T.uppo, 0.52, { u: 0.40, dur: 0.6 }); askel(T.irti + 0.05, 0.50, { dur: 0.55 }); askel(T.irti + 1.25, 0.56, { u: 0.02, dur: 0.95, nosto: 0.48 });
  for (let t = T.irti + 2.7, i = 0; t < T.urku - 0.6; t += 1.42, i++) askel(t, 0.46, { u: 0.02, dur: 0.8, nosto: 0.22 });
  // laki: viimeiset askeleet ja pysähdys
  hyppaa(T.urku - 0.005, -0.75); E = false; askel(T.urku + 0.35, 0.42); askel(T.urku + 1.35, 0.30); askel(T.p1 + 0.35, 0.22, { dur: 0.45, nosto: 0.2 });
  // vastatuuli: tuplapainolla
  for (const t of [341.5, 343.4, 345.3, 347.2, 349.1]) askel(t, 0.34, { u: 0.02, dur: 1.0, nosto: 0.20 });
  for (const t of [352.1, 353.4, 355.3]) askel(t, 0.34, { u: 0.02, dur: 0.8, nosto: 0.22 });
  askel(T.k2 - 1.2, 0.30, { u: 0.02, dur: 0.6 });
  // kolme askelta nousujen tahdissa
  askel(T.loppu + 1.3, 0.36, { u: 0.18, dur: 0.6, nosto: 0.12 }); askel(T.loppu + 2.4, 0.36, { u: 0.18, dur: 0.85, nosto: 0.12 }); askel(T.loppu + 3.6, 0.36, { u: 0.18, dur: 0.85, nosto: 0.12 });
  // jalkojen paikat ajan funktiona
  const jalat = [true, false].map((e) => [{ t: -1e9, x: -17.02 + (e ? 0.15 : -0.23), u: 0, dur: 0, nosto: 0 }, ...ast.filter((q) => q.E === e)]);
  const jalka = (i, t) => { const L = jalat[i]; let k = 0; while (k + 1 < L.length && L[k + 1].t <= t) k++; const p = L[k], n = L[k + 1];
    if (!n || !n.dur) return { x: p.x, u: p.u, y: 0, k: 0 };
    const s = Math.max(p.t + 0.04, n.t - n.dur); if (t <= s) return { x: p.x, u: p.u, y: 0, k: 0 };
    const v = (t - s) / (n.t - s), ylos = Math.sin(PI * v);
    return { x: lerp(p.x, n.x, smoother(0, 1, v)), u: lerp(p.u, n.u, smoother(0, 1, v)), y: n.nosto * ylos + p.u * Math.sin(PI * clamp(v * 1.6, 0, 1)) * 0.5, k: -22 * ylos, v }; };
  // lantio: askelten keskikohtien kautta, pehmennetty
  const av = []; { let xe = -17.02 + 0.15, xt = -17.02 - 0.23; av.push([0, (xe + xt) / 2]); for (const s of [...ast].sort((p, q) => p.t - q.t)) { const hyp = !s.dur, ed = av[av.length - 1]; if (s.E) xe = s.x; else xt = s.x; const m = (xe + xt) / 2 + 0.04; if (hyp) av.push([s.t - 0.001, ed[1]], [s.t + 0.02, m]); else av.push([Math.max(ed[0] + 0.01, s.t - s.dur * 0.9), ed[1]], [s.t + 0.12, m]); } }
  av.sort((p, q) => p[0] - q[0]);
  const lin1 = (t) => { if (t <= av[0][0]) return av[0][1]; let i = 0; while (i < av.length - 2 && t >= av[i + 1][0]) i++; if (t >= av[av.length - 1][0]) return av[av.length - 1][1]; const [p, q] = [av[i], av[i + 1]]; return lerp(p[1], q[1], clamp((t - p[0]) / (q[0] - p[0]), 0, 1)); };
  const hyppyt = ast.filter((s) => !s.dur).map((s) => s.t);
  const lantio = (t) => { let s = 0; for (let i = -3; i <= 3; i++) { let q = t + i * 0.09; for (const j of hyppyt) if ((q - j - 0.02) * (t - j - 0.02) < 0) q = t; s += lin1(q); } return s / 7; };
  // TUISKU: voima 0..1 ja puuskat aksenteilla
  const VOIMA = [[T.A, 0], [T.molli - 1, 0.02], [T.molli + 1, 0.10], [T.urku, 0.10], [T.p1 + 0.4, 0.16], [T.juoksu - 0.3, 0.14], [T.juoksu + 0.8, 0.36], [T.alas, 0.36], [T.alas + 0.55, 0.05], [T.tri, 0.05], [T.tri + 1.6, 0.34], [T.tri + 4, 0.40], [T.p3, 0.56], [T.k1, 0.66], [T.p4 + 1, 0.70], [T.k2, 0.76], [T.notko - 0.1, 0.70], [T.notko + 0.6, 0.26], [T.loppu, 0.34], [T.loppu + 3.2, 0.80], [T.lautanen, 1.0], [T.v1, 1.0], [T.v3, 0.80], [T.E, 0.72]];
  const voima = (t) => { let i = 0; if (t <= VOIMA[0][0]) return 0; while (i < VOIMA.length - 2 && t >= VOIMA[i + 1][0]) i++; const [p, q] = [VOIMA[i], VOIMA[i + 1]]; return lerp(p[1], q[1], smooth(p[0], q[0], t)); };
  const PUUSKAT = [[T.juoksu, 0.8], ...['B_114', 'B_116', 'B_117', 'B_118'].map((n) => [c('aksentti_' + n), 0.55]), [T.k1, 1.0], ['B_120', 0.5], ['B_121', 0.45], ['B_122', 0.55], [T.k2, 1.0], ['B_124', 0.6], ['B_125', 0.8], ['B_126', 0.9], [T.lautanen, 1.0]].map((q) => (typeof q[0] === 'string' ? [c('aksentti_' + q[0]), q[1]] : q));
  const laantuu = (t) => smooth(T.alas - 0.1, T.alas + 0.6, t) * (1 - smooth(T.tri, T.tri + 1.2, t));
  const puuska = (t) => { let s = 0; for (const [p, v] of PUUSKAT) { const d = t - p; if (d > -0.3 && d < 3) s += v * (d < 0 ? smooth(-0.3, 0, d) : Math.exp(-d / 0.75)); } return Math.min(1.2, s) * (1 - 0.9 * laantuu(t)); };
  const TU = tuuli(S), nop = []; for (let t = T.A - 2; t <= T.E + 2; t += 0.1) nop.push([t, 0.35 + 5.5 * voima(t) + 3.0 * puuska(t) * (voima(t) > 0.2 ? 1 : 0.4) + 0.25 * TU.vauhti(t)]);
  const virta = matka(nop);
  return (J = { S, T, ast, jalka, lantio, voima, puuska, virta, hyppyt, laantuu });
}

// ================================================================ ASENNOT
const poh = (o) => ({ ...ASENNOT.kavely_kontakti, kE: 0.4, kT: 0.4, olat: 0.2, ...o, istuinLaji: 'ei' });
const ORPO = { ...ILMEET.orpo, katseY: 0.4 }, UUPU = { ...ILMEET.uupumus, luomiAukko: 0.3, katseY: 0.5 };
const SIRRI = { ...ILMEET.uhma, luomiAukko: 0.2, alaluomiJannitys: 0.8, katseY: 0.1, suuAukko: 0, suuKaari: -0.12 };
const AARI = { ...ILMEET.raivo, suuAukko: 0.22, luomiAukko: 0.3, katseY: 0.2 };
const IHME = { ...ILMEET.ihmetys, luomiAukko: 0.8, suuAukko: 0.14, katseY: 0.25, suuKaari: 0.12 };
const PAATOS = { ...ILMEET.paatos, katseY: 0.1 };
const sek = (a, b, k) => (k <= 0 ? a : k >= 1 ? b : sekoitaAsento(a, b, k));
const sekI = (a, b, k) => sekoita(a, b, clamp(k, 0, 1));
// suon reunalla (sama loppuasento kuin suon 8G): lähijalka polveen asti vedessä, toinen polvi lankulla
const VEDESSA = () => poh({ lx: -0.9, ly: 1.05, s1: 24, s2: 34, kaula: 24, paa: 30, olat: 0, jE: [0.62, -2.35, 6], jT: [-0.90, 0.74, 78], vE: [-48, 38, 8], vT: [2, 24, 8], ikE: [0.50, 0.80, 92, 1], kE: 0.35, kT: 0.45 });
// kyynärvarsi kasvojen edessä tuiskun suojana (käsi otsan korkeudella edessä, ei päässä kiinni)
const suojaKasi = (a) => ({ ...a, ikE: [1.55, a.ly + 2.35 - 0.012 * (a.s2 || 0), 115, 1], kE: 5, paa: a.paa + 8 });
// kontallaan hangessa: polvet ja kädet lumessa
const KONTTA = () => ({ ...sek(ASENNOT.polvillaan, ASENNOT.kumartuu, 0.55), kaula: 44, paa: 22, ikE: [1.05, -0.12, 20, 1], ikT: [1.45, 0.05, 20, 1], kE: 4, kT: 4, istuinLaji: 'ei', zT: 1 });
const SYVA = () => ({ ...sek(ASENNOT.polvillaan, ASENNOT.kumartuu, 0.90), ikE: [0.85, -0.30, 10, 1], ikT: [1.60, -0.10, 10, 1], kE: 4, kT: 4, istuinLaji: 'ei', zT: 1 });
// kävely jalkojen paikoista: jalat täsmälleen maassa (rinteessäkin), ei liukumista
function kavelyAsento(j, tr, o = {}) {
  const x = j.lantio(tr), y = h(x), E = j.jalka(0, tr), T = j.jalka(1, tr);
  const rel = (q) => [(q.x - x) / HU, 0.28 + (h(q.x) - q.u + q.y - y) / HU, q.k - Math.atan(kalt(q.x)) * -57 * (q.y < 0.01 ? 1 : 0.4)];
  const jE = rel(E), jT = rel(T), vaihe = clamp((jE[0] - jT[0]) / 2.2, -1, 1), ylos = Math.max(E.y, T.y), k = o.kumara ?? 0.3, raskas = Math.max(E.y > 0.02 ? Math.sin(PI * (E.v || 0)) : 0, T.y > 0.02 ? Math.sin(PI * (T.v || 0)) : 0);
  const a = poh({ lx: 0, ly: 3.82 - 0.22 * k - 0.16 * Math.abs(vaihe) + 0.05 * raskas + Math.max(-0.5, Math.min(0, Math.min(jE[1], jT[1]) - 0.28)) * 0.75, s1: 6 + 26 * k, s2: 8 + 30 * k, kaula: 6 + 20 * k, paa: 4 + 14 * k,
    jE, jT, vE: [-22 * vaihe - 4, 26 + 20 * k, 4], vT: [22 * vaihe + 6, 26 + 20 * k, 4] });
  return { a, x, y, E, T, vaihe, ylos };
}

// ---- hahmon asento, paikka ja ilme koko kohtaukselle (puhdas funktio ajasta tr)
function hero(j, tr) {
  const T = j.T; let a, x, y, ilme, kier = 0, kuura = 0, lumi = 0, leikkaa = [], kaanto = 0.62, jaassa = smooth(T.matala - 3.5, T.matala + 0.6, tr), maassa = 0, tuu = 0;
  if (tr < T.teema + 0.0) {                                   // 9A: vetää jalan vedestä ja nousee
    x = -17.02; y = 0.25;
    const veto = smoother(T.A + 0.15, T.A + 1.0, tr), nousu = smoother(T.A + 1.0, T.teema - 0.02, tr), V = VEDESSA();
    const polvi = poh({ lx: -0.55, ly: 1.55, s1: 26, s2: 36, kaula: 22, paa: 22, jE: [0.95, 0.30, 0], jT: [-0.90, 0.74, 78], vE: [-10, 60, 8], vT: [8, 14, 6], ikE: [0.95, 2.28, 25, 1], kE: 0.5, kT: 0.5 });
    const nosto = { ...polvi, jE: [0.75, 1.0, -20], ikE: [0.8, 2.3, 40, 1] };
    a = veto < 0.5 ? sek(V, nosto, veto * 2) : sek(nosto, polvi, veto * 2 - 1);
    const s = kavelyAsento(j, T.teema, { kumara: 0.45 }); a = sek(a, s.a, nousu); x = lerp(x, s.x, nousu); y = lerp(0.25, s.y, nousu);
    ilme = sekI(ORPO, { ...PAATOS, katseY: 0.3 }, smoother(T.teema - 1.0, T.teema, tr));
    if (tr < T.A + 0.75) leikkaa = [[-3, -3, 3, -0.235]];
  } else {
    const nyrkit = smooth(T.matala - 1.2, T.matala + 0.2, tr) * (1 - smoother(T.uppo - 0.5, T.uppo, tr));
    const k = tr < T.matala ? 0.45 : tr < T.irti ? 0.5 : tr < T.molli ? lerp(0.55, 0.75, smooth(T.irti, T.irti + 4, tr)) : tr < T.urku - 0.5 ? 0.72 : tr < T.p1 ? lerp(0.25, -0.05, smoother(T.urku, T.urku + 1.6, tr)) : lerp(0.1, 0.75, smoother(T.juoksu - 0.4, T.tri, tr));
    const s = kavelyAsento(j, tr, { kumara: k }); a = s.a; x = s.x; y = s.y;
    ilme = sekI({ ...PAATOS, katseY: 0.35 }, ORPO, smooth(T.matala - 1, T.matala + 1, tr) * 0.7);
    if (nyrkit > 0) { a = sek(a, TOIMINNOT.nyrkit(1, { korkeus: 0.75, pohja: a }), nyrkit); a.olat = 0.2 + 0.5 * nyrkit; }
    // hytinä
    const hyt = smooth(T.A, T.teema, tr) * (1 - smooth(T.uppo, T.irti, tr)); a.kaula += 1.1 * hyt * Math.sin(tr * 31) * (0.6 + 0.4 * Math.sin(tr * 2.3)); a.olat += 0.06 * hyt * Math.sin(tr * 27);
    // uppoaminen ja nykäisy
    const hor = smoother(T.uppo - 0.12, T.uppo + 0.14, tr) * (1 - smoother(T.irti - 0.35, T.irti + 0.45, tr));
    if (hor > 0) { a.s1 += 20 * hor; a.s2 += 22 * hor; a.paa -= 8 * hor; a.kaula -= 6 * hor; a.ly -= 0.25 * hor; a.vE = [lerp(a.vE[0], -70, hor), lerp(a.vE[1], 30, hor), 4]; a.vT = [lerp(a.vT[0], 80, hor), lerp(a.vT[1], 30, hor), 4]; ilme = sekI(ilme, { ...ILMEET.ihmetys, katseY: 0.8, kulmaSisa: 0.6 }, hor); }
    ilme = sekI(ilme, UUPU, smooth(T.irti + 0.3, T.irti + 3, tr));
    // leuka huiviin, sitten pää nousee ja painuu hengityksen mukana
    const leuka = smoother(T.molli, T.molli + 1.2, tr) * (1 - smoother(T.kaari - 0.3, T.kaari + 0.5, tr)); a.paa += 14 * leuka; a.kaula += 8 * leuka;
    const heng = smooth(T.kaari, T.kaari + 0.8, tr) * (1 - smooth(T.urku - 1, T.urku - 0.5, tr)), hv = Math.sin((tr - T.kaari) * 1.45); a.paa -= 16 * heng * Math.max(0, hv) - 4 * heng; a.kaula -= 8 * heng * Math.max(0, hv);
    // 9C: laki. katse nousee, ihmetys, päätös
    const nak = smoother(T.urku + 0.3, T.urku + 1.9, tr); if (tr > T.urku - 0.6) { ilme = sekI(UUPU, IHME, nak); ilme = sekI(ilme, PAATOS, smooth(T.urku + 2.2, T.urku + 3.2, tr)); a.paa -= 10 * nak * (1 - smoother(T.juoksu, T.juoksu + 1, tr)); a.kaula -= 6 * nak * (1 - smoother(T.juoksu, T.juoksu + 1, tr)); }
    const hor1 = Math.exp(-(((tr - T.p1 - 0.25) / 0.3) ** 2)); a.s1 += 14 * hor1; a.s2 += 12 * hor1;
    // käsi silmille: etsii valoja
    const silm = smoother(T.p2 + 0.05, T.p2 + 0.95, tr) * (1 - smoother(T.juoksu - 0.2, T.juoksu + 0.7, tr));
    if (silm > 0) { a = sek(a, suojaKasi(a), silm); ilme = sekI(ilme, { ...SIRRI, luomiAukko: 0.34 }, silm); }
    // 9D: tuisku
    const tu = smooth(T.juoksu - 0.1, T.juoksu + 0.8, tr); if (tu > 0) { ilme = sekI(ilme, SIRRI, tu); tuu = tu * (1 - j.laantuu(tr)); }
    ilme = sekI(ilme, AARI, smooth(T.p3 - 0.3, T.p3 + 0.8, tr) * 0.8);
    // pienet vastaanotot puuskille
    if (tr > T.juoksu) { const p = j.puuska(tr) * 0.5; a.s1 += 7 * p; a.s2 += 8 * p; a.paa += 5 * p; }
    // 9D lopussa: kyynärvarsi suojaksi
    const suoja = smoother(T.p3 - 0.1, T.p3 + 0.9, tr) * (1 - smoother(T.k1 - 0.75, T.k1 - 0.3, tr));
    if (suoja > 0) a = sek(a, suojaKasi(a), suoja * 0.92);
    // 9E: ensimmäinen kaatuminen (osuma k1), ponnistus p4 -> polvi -> seisomaan
    const kaatuu = (alku, osu, P, ylos0, ylos1) => smoother(alku, osu, tr) * (1 - smoother(ylos0, ylos1, tr));
    const f1 = smoother(T.k1 - 0.55, T.k1 + 0.02, tr), y1 = smoother(T.p4 + 0.15, T.p4 + 1.35, tr), y2 = smoother(T.p4 + 1.7, T.p4 + 3.0, tr);
    if (f1 > 0 && y2 < 1) {
      const P = KONTTA(), polvi = poh({ lx: -0.35, ly: 1.95, s1: 34, s2: 46, kaula: 26, paa: 14, jE: [1.05, 0.30, 0], jT: [-0.95, 0.55, 62], ikE: [1.25, 2.3, 60, 1], vT: [24, 40, 6], kE: 1.2, kT: 1 });
      const alas = { ...a, lx: a.lx + 0.4, ly: a.ly - 1.0, s1: 40, s2: 52 };
      let b = f1 < 0.5 ? sek(a, alas, f1 * 2) : sek(alas, P, f1 * 2 - 1);
      b = sek(b, polvi, y1); a = sek(b, a, y2); maassa = f1 * (1 - y2);
      ilme = sekI(ilme, { ...ILMEET.ihmetys, luomiAukko: 0.1, suuAukko: 0.4 }, f1 * (1 - smooth(T.k1 + 0.3, T.k1 + 1.0, tr))); ilme = sekI(ilme, AARI, y1 * (1 - y2 * 0.3));
    }
    // toinen kaatuminen (syvemmälle), pää nousee hitaasti, nousee ja katsoo valoja
    const f2 = smoother(T.k2 - 0.55, T.k2 + 0.02, tr), pa = smoother(T.notko - 0.05, T.notko + 0.6, tr), y3 = smoother(T.loppu - 0.1, T.loppu + 0.45, tr), y4 = smoother(T.loppu + 0.35, T.loppu + 1.1, tr);
    if (f2 > 0 && y4 < 1) {
      const P = SYVA(), nostaa = { ...P, kaula: 34, paa: 0, s1: P.s1 - 14, s2: P.s2 - 30 }, polvi = poh({ lx: -0.35, ly: 2.0, s1: 26, s2: 34, kaula: 14, paa: 0, jE: [1.05, 0.30, 0], jT: [-0.95, 0.55, 62], ikE: [1.2, 2.3, 60, 1], vT: [24, 40, 6], kE: 1, kT: 1 });
      const alas = { ...a, lx: a.lx + 0.5, ly: a.ly - 1.2, s1: 46, s2: 62 };
      let b = f2 < 0.5 ? sek(a, alas, f2 * 2) : sek(alas, P, f2 * 2 - 1);
      b = sek(b, nostaa, pa); b = sek(b, polvi, y3); a = sek(b, a, y4); maassa = Math.max(maassa, f2 * (1 - y4));
      ilme = sekI({ ...UUPU, luomiAukko: 0.02 }, AARI, pa);
    }
    // 9E3: katsoo valoja, päätös
    const katso = smooth(T.notko + 0.4, T.notko + 1.0, tr) * (1 - smooth(T.loppu + 0.3, T.loppu + 1.0, tr)); if (katso > 0) { ilme = sekI(ilme, { ...PAATOS, luomiAukko: 0.65 }, katso); a.s1 -= 8 * katso; a.s2 -= 10 * katso; a.paa -= 8 * katso; a.kaula -= 8 * katso; }
    // 9F: käsi silmille, sitten ojentuu koukussa eteen ja putoaa
    const f = smoother(T.loppu + 1.0, T.loppu + 1.7, tr) * (1 - smoother(T.lautanen - 1.3, T.lautanen - 0.75, tr));
    if (f > 0) a = sek(a, suojaKasi(a), f);
    const ojo = smoother(T.lautanen - 0.95, T.lautanen - 0.15, tr) * (1 - smoother(T.lautanen + 0.45, T.v1 - 0.25, tr));
    if (ojo > 0) { const b = { ...a, ikE: [2.0, 4.6, 92, 1], ikT: [0, 0, 0, 0], kE: 0.6 }; a = sek(a, b, ojo); }
    if (tr > T.loppu) ilme = sekI(ilme, SIRRI, smooth(T.loppu, T.loppu + 1, tr));
    ilme = sekI(ilme, UUPU, smooth(T.lautanen - 0.1, T.lautanen + 0.9, tr));
    // 9G: vajoaminen neljällä soinnulla: polvet, kantapäät, kädet, otsa
    if (tr > T.v1 - 0.75) {
      const polvet = smoother(T.v1 - 0.75, T.v1 + 0.05, tr), kanta = smoother(T.v2 - 0.55, T.v2 + 0.05, tr), kadet = smoother(T.v3 - 0.55, T.v3 + 0.05, tr), otsa = smoother(T.v4 - 0.65, T.v4 + 0.08, tr), painuu = smoother(T.v5 - 0.3, T.v5 + 1.4, tr);
      const P0 = kumpuun(0), K = kumpuun(0.5), KD = { ...K, s1: 18, s2: 30, kaula: 34, paa: 40, ikE: [1.05, -0.48, 25, 1], ikT: [1.75, -0.42, 25, 1] };
      const alas = { ...a, ly: a.ly - 0.9, s1: a.s1 + 6, jT: [a.jT[0] - 0.4, a.jT[1] + 0.1, 40] };
      let b = polvet < 0.5 ? sek(a, alas, polvet * 2) : sek(alas, P0, polvet * 2 - 1);
      b = sek(b, K, kanta); b = sek(b, KD, kadet); b = sek(b, { ...kumpuun(1), kaula: 66, paa: 74, olat: 0.3, ikE: [1.50, 0.26, 80, 1], ikT: [1.90, 0.22, 80, 1], kE: 4, kT: 4, istuinLaji: 'ei' }, otsa); a = b; maassa = polvet;
      ilme = sekI(ilme, { ...ILMEET.suru, luomiAukko: 0.25 }, kanta); ilme = sekI(ilme, { ...ILMEET.tyhja, luomiAukko: 0.2 }, kadet); ilme = sekI(ilme, { ...ILMEET.tyhja, luomiAukko: 0 }, painuu);
      const he = Math.sin(tr * 1.55) * (1 - 0.6 * painuu); a.s2 += 0.9 * he; a.olat = (a.olat || 0) + 0.03 * (1 + he);
    }
    // hengitys ja paino, kun seisoo
    a.s2 += 1.1 * Math.sin(tr * 2.1) * (tr > T.urku ? 1 : 0.4);
    if (!(maassa > 0.5) && s.E.y < 0.01 && s.T.y < 0.01) { /* paino jaloilla */ }
  }
  // lumi ja kuura hänessä
  kuura = 0.12 * smooth(T.teema, T.molli, tr) + 0.16 * smooth(T.molli, T.juoksu, tr) + 0.22 * smooth(T.juoksu, T.p3 + 2, tr) + 0.30 * smooth(T.v1, T.v5 + 1, tr);
  lumi = 4 * smooth(T.juoksu, T.p3, tr) + 6 * smooth(T.k1 - 0.1, T.k1 + 0.6, tr) - 3 * smooth(T.p4 + 1.6, T.p4 + 3.2, tr) + 6 * smooth(T.k2 - 0.1, T.k2 + 0.6, tr) - 4 * smooth(T.notko - 0.1, T.notko + 1.0, tr) + 3 * smooth(T.loppu + 1, T.lautanen + 0.5, tr) + 8 * smooth(T.v1, T.v3, tr) + 18 * smooth(T.v4, T.E, tr);
  kier = maassa * Math.atan(kalt(x));
  a.ilme = ilme; a.kaanto = kaanto; a.zT = a.zT ?? 0; a.istuinLaji = 'ei';
  // hanki peittää: jalkaterät lumen sisällä (seistessä kunkin jalan uppoama erikseen)
  if (tr >= T.teema && maassa < 0.3) for (const i of [0, 1]) { const q = j.jalka(i, tr); if (q.u > 0.1 && q.y < q.u) { const px = q.x - x, pinta = h(q.x) - y - 0.04; leikkaa.push([px - 0.16, -2, px + 0.30, pinta]); } }
  if (maassa >= 0.3) leikkaa.push([-2, -2, 2.4, -0.02]);
  return { a, x, y, kier, kuura: Math.min(0.85, kuura), lumi, leikkaa, marka: tr < T.A + 0.75 ? 1 : 0.9, jaassa, tuuli: tuu, maassa };
}

// lumi hänen päällään (sama tapa kuin sulan 10A:ssa): valkoinen kerros yläpintoihin, ei kasvoihin
const lumiPaalle = (lumi, pilkut = 1) => (c, HK, q) => {
  if (lumi < 1) return; const t = new OffscreenCanvas(HK.w, HK.h); t.getContext('2d').drawImage(c.canvas, 0, 0);
  const s = q.suuKuva || [HK.w / 2, HK.h / 2], l = new OffscreenCanvas(HK.w, HK.h), m = l.getContext('2d'); m.drawImage(t, 0, 0); m.globalCompositeOperation = 'source-in'; m.fillStyle = '#EDF4FF'; m.fillRect(0, 0, HK.w, HK.h); m.globalCompositeOperation = 'destination-out';
  const H = q.Hpx, d = Math.min(lumi, 0.13 * H); for (const dx of [0, -d, d]) m.drawImage(t, dx, d);   // vain loivat yläpinnat (alle 45 astetta), ei sivuja eikä alapintoja
  m.fillRect(0, s[1] + 1.05 * H, HK.w, HK.h);   // ei käsiin, polviin eikä jalkoihin: lunta vain päähän, hartioihin, selkään ja reppuun
  m.fillStyle = '#000'; m.beginPath(); m.ellipse(s[0] - 5, s[1] - 35, 90, 95, 0, 0, 2 * PI); m.fill();
  c.save(); c.globalCompositeOperation = 'source-atop'; c.drawImage(l, 0, 0); const R = rnd(12); for (let i = 0; i < Math.round(lumi * 14 * pilkut); i++) { const x = s[0] - 320 + 360 * R(), y = s[1] + 50 + 320 * R() * R(); c.fillStyle = al('#F2F7FF', 0.45 + 0.5 * R()); c.beginPath(); c.arc(x, y, 1.2 + 3.2 * R() * R(), 0, 2 * PI); c.fill(); } c.restore();
};

// polvillaan asennossa takin ja jalkojen väliin jäävä rako umpeen: housun värinen pinta hahmon TAAKSE
const umpeen = (maara) => (c, HK, q) => {
  if (maara < 0.5) return; const s = q.suuKuva, P = (a) => [s[0] + (a[0] - q.suu[0]) * q.Hpx, s[1] - (a[1] - q.suu[1]) * q.Hpx];
  c.save(); c.globalCompositeOperation = 'destination-over'; polku(c, [q.P0, q.P1, q.P2, q.KE].map(P)); c.fillStyle = '#0B1830'; c.fill(); c.restore();
};

// jaatynyt lahje ja kenka: ohut epatasainen huurre lahijalan saareen ja kenkaan (vain hahmon omalle pinnalle)
const huurre = (maara) => (c, HK, q) => {
  if (maara < 0.01) return; const H = q.Hpx, s = q.suuKuva, P = (a) => [s[0] + (a[0] - q.suu[0]) * H, s[1] - (a[1] - q.suu[1]) * H];
  const n = P(q.AE), k = P(q.KE), v = [k[0] - n[0], k[1] - n[1]], R = rnd(17), U = (u, d) => [n[0] + v[0] * u - v[1] * d, n[1] + v[1] * u + v[0] * d];
  c.save(); c.globalCompositeOperation = 'source-atop'; c.lineCap = 'round';
  // peittava huurre: saappaan oma vari pysyy, paalla erillisia valkoisia kiteita (ei lapikuultavaa harsoa)
  const g = c.createLinearGradient(...U(-0.25, 0), ...U(0.85, 0)); g.addColorStop(0, `rgba(170,190,228,${0.28 * maara})`); g.addColorStop(0.6, `rgba(170,190,228,${0.20 * maara})`); g.addColorStop(1, 'rgba(170,190,228,0)');
  c.strokeStyle = g; c.lineWidth = 0.56 * H; c.beginPath(); c.moveTo(...U(-0.25, 0)); c.lineTo(...U(0.85, 0)); c.stroke();
  c.strokeStyle = `rgba(184,202,238,${0.72 * maara})`; c.lineWidth = 0.56 * H; c.lineCap = 'butt'; c.beginPath(); c.moveTo(...U(0.14, 0)); c.lineTo(...U(0.56, 0)); c.stroke();
  c.fillStyle = `rgba(232,241,255,${maara})`; for (let i = 0; i < 260; i++) { const u = -0.22 + 0.95 * R() ** 1.5, d = (R() - 0.5) * 0.5, [x, y] = U(u, d); c.beginPath(); c.arc(x, y, (0.008 + 0.017 * R()) * H, 0, 2 * PI); c.fill(); }
  c.restore();
};

// otsalamppu hiusten päällä (panta takaraivolta otsalle ja lamppu); istuu myös kumartuneessa päässä
function otsalamppu(c, HK, q, kumara = 0) {   // kumara: polvillaan lamppu vedetaan otsaa vasten
  const H = HK.kork / 7.5 * (c.__zi || 1), p = (a) => [HK.w / 2 + a[0] * H, HK.jalat - a[1] * H], f = q.hf, u = q.hu, at = (a, b) => p([q.suu[0] + a * u[0] + b * f[0], q.suu[1] + a * u[1] + b * f[1]]);
  const s = q.suuKuva, m0 = p(q.suu), k = q.Hpx / H, P = (a) => [s[0] + (a[0] - m0[0]) * k, s[1] + (a[1] - m0[1]) * k], Hk = q.Hpx;
  const e = P(at(lerp(0.56, 0.62, kumara), lerp(0.17, -0.10, kumara))), t0 = P(at(0.30, -0.52)), m = P(at(0.56, -0.22)), kk = Math.atan2(P(at(0.56, 1.2))[1] - e[1], P(at(0.56, 1.2))[0] - e[0]);
  c.save(); c.lineCap = 'butt'; c.strokeStyle = '#232B40'; c.lineWidth = 0.07 * Hk; c.globalCompositeOperation = 'source-atop'; c.beginPath(); c.moveTo(...t0); c.quadraticCurveTo(...m, ...e); c.stroke(); c.globalCompositeOperation = 'source-over'; c.translate(...e); c.rotate(kk); c.fillStyle = '#39435E'; c.beginPath(); c.roundRect(-0.06 * Hk, -0.09 * Hk, 0.16 * Hk, 0.18 * Hk, 0.04 * Hk); c.fill(); c.fillStyle = '#FFF4CC'; c.beginPath(); c.ellipse(0.10 * Hk, 0, 0.04 * Hk, 0.075 * Hk, 0, 0, 2 * PI); c.fill(); c.restore();
}

// ================================================================ MAALAUKSET
const laikku = (c, x, y, rx, ry, v, a, k = 0) => { c.save(); c.translate(x, y); c.rotate(k); c.scale(rx, ry); c.fillStyle = rg(c, 0, 0, 0, 1, [[0, al(v, a)], [0.6, al(v, a * 0.65)], [1, al(v, 0)]]); c.beginPath(); c.arc(0, 0, 1, 0, 2 * PI); c.fill(); c.restore(); };
// kivi: litteä muoto kahdella sävyllä ja lumihattu
function kivi(c, x, y, w, kor, siemen) {
  const R = rnd(siemen), ps = [[x - w / 2, y + kor * 0.15]]; for (let i = 1; i < 8; i++) { const u = i / 8; ps.push([x - w / 2 + w * u, y - kor * Math.sin(PI * u) ** 0.6 * (0.75 + 0.45 * R())]); } ps.push([x + w / 2, y + kor * 0.15]);
  polku(c, ps); c.fillStyle = '#3B466B'; c.fill(); c.save(); c.clip(); polku(c, [ps[0], ps[1], ps[2], ps[3], [x - w * 0.02, y + kor * 0.2]]); c.fillStyle = '#56628C'; c.fill(); c.restore();
  const yla = ps.slice(1, -1); c.beginPath(); c.moveTo(x - w * 0.44, y - kor * 0.30); for (const [a, b] of yla) c.lineTo(a, b - kor * 0.10); c.lineTo(x + w * 0.44, y - kor * 0.34); c.quadraticCurveTo(x + w * 0.2, y - kor * 0.62, x, y - kor * 0.50); c.quadraticCurveTo(x - w * 0.22, y - kor * 0.66, x - w * 0.44, y - kor * 0.30); c.fillStyle = '#E4EDFC'; c.fill();
}
function heinat(c, x, y, k, siemen) { const R = rnd(siemen); c.lineCap = 'round'; for (let i = 0; i < 9; i++) { const d = (R() - 0.5) * k * 0.9, L = k * (0.5 + 0.8 * R()); c.strokeStyle = ['#8F8458', '#6D6448', '#B0A272'][i % 3]; c.lineWidth = Math.max(1.2, k * 0.05); c.beginPath(); c.moveTo(x + d * 0.4, y); c.quadraticCurveTo(x + d, y - L * 0.8, x + d * 2 - L * 0.5, y - L * 0.75); c.stroke(); } }
// RINNE: hänen tasonsa lumi 6 m:n paloina. Yläreuna = h(x); alaspäin pinta tummenee ja siinä on rinteen suuntaisia tuulen muotoja, kiviä ja heiniä
const SEG = 6, ALA = -5;
const PINTA = (() => { const R = rnd(400), X = () => -18 + 56 * R(), t = (n, f) => Array.from({ length: n }, (_, i) => f(i));
  return { laikut: t(850, () => ({ x: X(), d: 0.12 + 2.8 * R() * R(), rx: 0.25 + 0.7 * R(), ry: 0.02 + 0.05 * R(), v: R() < 0.6 ? '#E8F0FF' : '#5F74A8' })),
    kivet: t(40, (i) => ({ x: -15.6 + 52 * (i + 0.8 * R()) / 40, d: 0.45 + 1.9 * R(), w: 0.22 + 0.55 * R() * R(), k: 0.10 + 0.20 * R(), s: 31 + i })),
    heinat: t(140, (i) => ({ x: X(), d: 0.20 + 2.2 * R(), k: 0.07 + 0.09 * R(), s: 13 + i })),
    rakeet: t(4500, () => ({ x: X(), d: 0.02 + 2.5 * R() * R(), a: 0.25 + 0.5 * R(), w: 2 + 2 * R() })) }; })();
const alareuna = (x) => lerp(h(x) - 0.3 * smooth(-18.0, -17.2, x), ALA, smooth(-16.6, -12.5, x));
function rinneKuva(n, W) { return (c, w, ph) => {
  const x0 = n * SEG - 0.03, x1 = (n + 1) * SEG + 0.03, y1 = W.y1, sx = w / (x1 - x0), sy = ph / (y1 - ALA), X = (x) => (x - x0) * sx, Y = (y) => (y1 - y) * sy;
  const ps = []; for (let i = 0; i <= 120; i++) { const x = x0 + (x1 - x0) * i / 120; ps.push([X(x), Y(h(x) + 0.012 * Math.sin(x * 7.3) + 0.008 * Math.sin(x * 19))]); } for (let i = 120; i >= 0; i--) { const x = x0 + (x1 - x0) * i / 120; ps.push([X(x), Y(alareuna(x))]); }
  polku(c, ps); c.fillStyle = '#AFC2E6'; c.fill(); c.save(); c.clip();
  // pinnan vaalea kaista ja syvyyssävyt rinteen suuntaan
  const kaista = (d0, d1, v) => { c.beginPath(); for (let i = 0; i <= 80; i++) { const x = x0 + (x1 - x0) * i / 80, y = Y(h(x) - d0 - 0.05 * Math.sin(x * 2.1 + d0 * 9)); i ? c.lineTo(X(x), y) : c.moveTo(X(x), y); } for (let i = 80; i >= 0; i--) { const x = x0 + (x1 - x0) * i / 80; c.lineTo(X(x), Y(h(x) - d1 - 0.09 * Math.sin(x * 1.3 + d1 * 5) - 0.04 * Math.sin(x * 4.7))); } c.fillStyle = v; c.fill(); };
  kaista(-0.1, 0.07, '#FFFFFF'); kaista(0.07, 0.24, '#D6E3FA'); kaista(0.55, 9, '#9CB0DA'); kaista(1.25, 9, '#879CCB'); kaista(2.4, 9, '#7389BA');
  const lahella = (q, d = 1.2) => q > x0 - d && q < x1 + d;
  for (const q of PINTA.laikut) if (lahella(q.x, 1.8)) laikku(c, X(q.x), Y(h(q.x) - q.d), sx * q.rx, sy * q.ry * (1 + q.d), q.v, 0.55, -Math.atan(kalt(q.x)) * sy / sx);
  for (const q of PINTA.kivet) if (lahella(q.x)) kivi(c, X(q.x), Y(h(q.x) - q.d), sx * q.w, sy * q.k, q.s);
  for (const q of PINTA.heinat) if (lahella(q.x)) heinat(c, X(q.x), Y(h(q.x) - q.d), sx * q.k, q.s);
  for (const q of PINTA.rakeet) if (lahella(q.x, 0.1)) { c.fillStyle = al('#FFFFFF', q.a); c.fillRect(X(q.x), Y(h(q.x) - q.d), q.w, 1.5); }
  c.restore();
}; }
function rinne(x0, x1) {
  const out = [];
  for (let n = Math.floor(x0 / SEG); n <= Math.floor(x1 / SEG); n++) {
    if (n < -3 || n > 6) continue; let y1 = -9; for (let i = 0; i <= 12; i++) y1 = Math.max(y1, h(n * SEG + i * 0.5)); y1 += 0.08;
    if (n === -3) { out.push({ l: 'kuva', kuva: kuva('vaara_rinne' + n, 1536, 2048, rinneKuva(n, { y1 })), x: n * SEG + SEG / 2, y: ALA, z: 0.03, jz: 0.6, w: SEG + 0.06, h: y1 - ALA, til: 0.05 }); continue; }
    out.push({ l: 'kuva', kuva: kuva('vaara_rinne' + n, 1536, 2048, rinneKuva(n, { y1 })), x: n * SEG + SEG / 2, y: ALA, z: 0.03, jz: 0.6, w: SEG + 0.06, h: y1 - ALA, til: 0.05 });
  }
  return out;
}
// kinos hänen edessään (peittää jalkaterät / sääret)
const kinosKuva = (c, w, ph) => { M.kaari(c, [[0, ph], [w * 0.08, ph * 0.62], [w * 0.24, ph * 0.30], [w * 0.40, ph * 0.36], [w * 0.56, ph * 0.12], [w * 0.72, ph * 0.28], [w * 0.88, ph * 0.55], [w, ph]]); c.fillStyle = lg(c, 0, 0, 0, ph, [[0, '#E2ECFD'], [0.55, '#C3D3F1'], [1, '#AFC2E6']]); c.fill(); c.save(); c.clip(); const R = rnd(5); for (let i = 0; i < 40; i++) laikku(c, R() * w, ph * (0.3 + 0.7 * R()), w * 0.08, ph * 0.06, R() < 0.5 ? '#FFFFFF' : '#8EA3D0', 0.4); c.restore(); };
const kinos = (x, w, k, z = -0.12) => ({ l: 'kuva', kuva: kuva('vaara_kinos', 700, 260, kinosKuva), x, y: h(x) - 0.14, z, w, h: k + 0.14, havi: [h(x) - 0.14, h(x) - 0.02, 0, 1], til: 0.1 });
// etuala: matalia kinoksia ja heinätupsuja kameran edessä (parallaksi)
const etuKuva = (s) => (c, w, ph) => { const R = rnd(s), ps = [[0, ph]]; for (let i = 0; i <= 60; i++) { const u = i / 60; ps.push([u * w, ph * (1 - 0.62 * Math.sin(PI * u) ** 0.8 * (0.8 + 0.2 * Math.sin(u * 9 + s)))]); } ps.push([w, ph]); polku(c, ps); c.fillStyle = lg(c, 0, ph * 0.35, 0, ph, [[0, '#B9CBEE'], [0.5, '#7E93C4'], [1, '#55689A']]); c.fill(); for (let i = 0; i < 9; i++) { const u = 0.12 + 0.76 * R(); heinat(c, u * w, ph * (1 - 0.58 * Math.sin(PI * u) ** 0.8 * R()), ph * (0.18 + 0.16 * R()), s * 7 + i); } };
const etuala = (x, y, z, w, ph, s) => ({ l: 'kuva', kuva: kuva('vaara_etu' + s, 1100, 300, etuKuva(s)), x, y, z, w, h: ph, sumuK: 0.3 });
// TAKARINNE: vaaran laki edessä päin (9A, 9B): suuri muoto oikealle ylös
const takaKuva = (c, w, ph) => { const R = rnd(8), ps = [[0, ph]]; for (let i = 0; i <= 160; i++) { const u = i / 160; ps.push([u * w, ph * (0.985 - 0.90 * smooth(0.12, 0.93, u) ** 1.1 - 0.022 * Math.sin(u * 17) - 0.01 * Math.sin(u * 43) + 0.05 * smooth(0.9, 1, u))]); } ps.push([w, ph]); polku(c, ps); c.fillStyle = lg(c, 0, 0, 0, ph, [[0, '#A9BCE2'], [0.45, '#788DBC'], [0.85, '#8397C6'], [1, '#A3B6DF']]); c.fill(); c.save(); c.clip();
  for (let i = 0; i < 120; i++) laikku(c, R() * w, R() * ph, w * (0.02 + 0.07 * R()), ph * (0.008 + 0.02 * R()), R() < 0.55 ? '#C9D8F4' : '#485B8A', 0.55, -0.22);
  for (let i = 0; i < 50; i++) { const u = 0.2 + 0.78 * R(), y = ph * (0.99 - 0.9 * smooth(0.12, 0.93, u) ** 1.1 + 0.05 + 0.5 * R() * R()); kivi(c, u * w, y, w * (0.004 + 0.012 * R() * R()), ph * (0.008 + 0.02 * R()), i); }
  c.restore(); c.strokeStyle = 'rgba(214,228,252,0.7)'; c.lineWidth = 7; c.beginPath(); ps.slice(1, -1).forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y))); c.stroke(); };
const takarinne = (x, ylin, z = 30, w = 80) => ({ l: 'kuva', kuva: kuva('vaara_taka', 3000, 800, takaKuva), x, y: 0, z, w, h: ylin, sumuK: 0.5 });
const kiviKuva = (s) => (c, w, ph) => { kivi(c, w * 0.5, ph * 0.86, w * 0.9, ph * 0.72, s * 5 + 1); c.beginPath(); c.ellipse(w / 2, ph * 0.92, w * 0.5, ph * 0.09, 0, 0, 2 * PI); c.fillStyle = '#C3D3F1'; c.fill(); };
const lohkare = (x, y, z, k, s) => ({ l: 'kuva', kuva: kuva('vaara_lohkare' + (s % 3), 500, 240, kiviKuva(s % 3)), x, y: y - 0.12 * k, z, w: k * 2.0, h: k * 0.96, sumuK: 0.8 });
// SUO rinteen juurella (9A, 9B): hanki y = 0, vesisilmät, kelot, pitkospuut jotka hän kulki, katkennut lankku ja avanto
const suoHanki = (silmat) => (c, w, ph) => { const R = rnd(21); c.fillStyle = '#A9BCE2'; c.fillRect(0, 0, w, ph); for (let i = 0; i < 1500; i++) { const x = R() * w, y = R() * ph, r = 8 + 40 * R() * R(); laikku(c, x, y, r * 2.4, r * 0.8, R() < 0.5 ? '#E8F0FF' : '#647AAE', 0.45); } for (let i = 0; i < silmat; i++) { const x = R() * w, y = R() * ph * 0.82, r = 14 + 40 * R(); c.beginPath(); c.ellipse(x, y, r * 1.8, r * 0.6, 0, 0, 2 * PI); c.fillStyle = '#152448'; c.fill(); c.strokeStyle = '#D5E2FA'; c.lineWidth = 4; c.stroke(); } };
const keloKuva = (c, w, ph) => { const X = w * 0.5; c.strokeStyle = '#3E4264'; c.lineCap = 'round'; c.lineWidth = w * 0.10; c.beginPath(); c.moveTo(X, ph); c.quadraticCurveTo(X - w * 0.08, ph * 0.5, X + w * 0.04, ph * 0.03); c.stroke(); c.lineWidth = w * 0.035; for (const [y, d, l] of [[0.30, -1, 0.34], [0.45, 1, 0.30], [0.62, -1, 0.22], [0.20, 1, 0.20]]) { c.beginPath(); c.moveTo(X, ph * y); c.quadraticCurveTo(X + d * w * l * 0.6, ph * (y - 0.01), X + d * w * l, ph * (y - 0.08)); c.stroke(); } c.strokeStyle = '#C9D8F4'; c.lineWidth = w * 0.02; c.beginPath(); c.moveTo(X - w * 0.04, ph); c.quadraticCurveTo(X - w * 0.12, ph * 0.5, X, ph * 0.04); c.stroke(); };
const lankku = (murtunut) => (c, w, ph) => { c.fillStyle = '#B9BCC9'; c.fillRect(0, 0, w, ph * 0.46); c.fillStyle = '#EEF3FF'; c.fillRect(0, 0, w, ph * 0.22); c.fillStyle = '#77707F'; c.fillRect(0, ph * 0.46, w, ph * 0.54); c.strokeStyle = '#33323F'; c.lineWidth = 2; const R = rnd(3); for (let i = 0; i < 8; i++) { const x = R() * w, y = ph * (0.5 + 0.45 * R()); c.beginPath(); c.moveTo(x, y); c.lineTo(x + w * 0.2, y + 2); c.stroke(); }
  if (murtunut) { c.globalCompositeOperation = 'destination-out'; const s = murtunut; c.beginPath(); const e = s > 0 ? w : 0, d = s > 0 ? -1 : 1; c.moveTo(e, 0); for (const [a, b] of [[0.10, 0.2], [0.02, 0.4], [0.14, 0.6], [0.03, 0.8], [0.09, 1]]) c.lineTo(e + d * w * a, ph * b); c.lineTo(e, ph); c.fill(); c.globalCompositeOperation = 'source-over'; } };
function suo(silmat = 70) {
  const out = [{ l: 'maa', z: 45, mk: [0, 0, 0, 0], rect: [-75, -9, 40, 70], kuva: kuva('vaara_suo' + silmat, 2048, 2048, suoHanki(silmat)), verkko: [40, 40], sumuK: 0.6 }];
  for (const [x, z, k] of [[-31, 14, 3.2], [-25.5, 8, 2.4], [-21.5, 17, 3.6], [-38, 24, 4], [-19.5, 5.5, 1.7], [-28, 30, 4.2], [-44, 12, 3], [-16.5, 26, 3.4]]) out.push({ l: 'kuva', kuva: kuva('vaara_kelo', 260, 800, keloKuva), x, y: -0.04, z, w: k * 0.33, h: k, sumuK: 0.7 });
  // pitkospuut vasemmalta avannolle ja siitä rinteen juureen
  const pala = (x0, x1, m) => out.push({ l: 'kuva', kuva: kuva('vaara_lankku' + (m || 0), 700, 70, lankku(m)), x: (x0 + x1) / 2, y: 0.165, z: 0.10, jz: 0.45, w: x1 - x0, h: 0.15, omavalo: 0.26 });
  for (let x = -17.48; x > -34; x -= 1.9) pala(x - 1.88, x, 0);
  pala(-17.50, -15.45, -1); out.push(kinos(-15.45, 1.1, 0.13, 0.06));
  for (let x = -16.7; x > -34; x -= 1.9) out.push({ l: 'kuva', kuva: kuva('vaara_tukki2', 200, 110, (c, w, ph) => { c.fillStyle = '#565266'; c.fillRect(w * 0.30, 0, w * 0.40, ph * 0.9); c.fillStyle = '#3F3D52'; c.fillRect(w * 0.54, 0, w * 0.16, ph * 0.9); c.fillStyle = '#B6C8EC'; c.beginPath(); c.moveTo(0, ph); c.quadraticCurveTo(w * 0.22, ph * 0.55, w * 0.42, ph * 0.66); c.quadraticCurveTo(w * 0.70, ph * 0.45, w, ph); c.fill(); }), x, y: -0.02, z: 0.05, jz: 0.5, w: 0.42, h: 0.20 });
  for (const [x, z, w, k, s] of [[-62, 52, 42, 5.0, 4], [-26, 60, 46, 4.2, 9], [8, 56, 40, 4.6, 4], [-20, 33, 30, 2.4, 9], [6, 32.5, 28, 2.6, 4]]) out.push({ l: 'kuva', kuva: kuva('vaara_suoranta' + s, 2048, 256, rantapuutKuva(s)), x, y: -0.3, z, w, h: k, sumuK: 0.75 });
  return out;
}
// avanto hänen jalkansa kohdalla: musta vesi jäänreunoin (piirretään lumen päälle pystytasoon, hänen jalkansa taakse)
const avantoKuva = (c, w, ph) => { const R = rnd(14), ps = []; for (let i = 0; i < 24; i++) { const a = 2 * PI * i / 24, r = 0.75 + 0.25 * R(); ps.push([w / 2 + Math.cos(a) * w * 0.47 * r, ph / 2 + Math.sin(a) * ph * 0.46 * r]); } M.kaari(c, ps); c.fillStyle = lg(c, 0, 0, 0, ph, [[0, '#2A3E6E'], [0.5, '#0C1530'], [1, '#050A1C']]); c.fill(); c.strokeStyle = '#D7E4FB'; c.lineWidth = 8; c.stroke(); };
const rengas = (c, w) => { for (const [r, l, a] of [[0.46, 9, 0.8], [0.32, 6, 0.55], [0.18, 4, 0.4]]) { c.strokeStyle = `rgba(160,190,240,${a})`; c.lineWidth = l; c.beginPath(); c.ellipse(w / 2, w / 2, w * r, w * r, 0, 0, 2 * PI); c.stroke(); } };
// LAAKSO (9C eteenpäin): järvenselkä y = -28, saaret, vastaranta ja sen kylä
const jarvi = (c, w, ph) => { const R = rnd(33); c.fillStyle = lg(c, 0, 0, 0, ph, [[0, '#7F95C4'], [0.4, '#A9BDE4'], [1, '#8CA2D0']]); c.fillRect(0, 0, w, ph); for (let i = 0; i < 700; i++) { const x = R() * w, y = R() * ph; laikku(c, x, y, w * (0.008 + 0.04 * R()), ph * (0.002 + 0.008 * R()), R() < 0.55 ? '#D9E6FC' : '#566CA0', 0.5); }
  // metsäiset rannat ja saaret ylhäältä
  const metsa = (cx, cy, rx, ry) => { const n = Math.round(rx * ry / 120); c.fillStyle = '#B9CBEC'; c.beginPath(); c.ellipse(cx, cy, rx * 1.08, ry * 1.15, 0, 0, 2 * PI); c.fill(); for (let i = 0; i < n; i++) { const a = R() * 2 * PI, r = Math.sqrt(R()), x = cx + Math.cos(a) * rx * r, y = cy + Math.sin(a) * ry * r; c.fillStyle = ['#1D2C55', '#26386A', '#31467A'][i % 3]; c.beginPath(); c.ellipse(x, y, 5 + 5 * R(), 7 + 9 * R(), 0, 0, 2 * PI); c.fill(); } };
  for (const [x, y, rx, ry] of [[0.06, 0.80, 0.13, 0.20], [0.20, 0.97, 0.15, 0.12], [0.93, 0.75, 0.11, 0.17], [0.40, 0.55, 0.035, 0.035], [0.47, 0.60, 0.022, 0.025], [0.70, 0.42, 0.05, 0.035], [0.30, 0.30, 0.028, 0.022], [0.82, 0.93, 0.10, 0.10], [0.55, 1.0, 0.16, 0.09], [0.0, 0.35, 0.09, 0.18], [1.0, 0.22, 0.08, 0.14]]) metsa(x * w, y * ph, rx * w, ry * ph); };
const rantapuutKuva = (s) => (c, w, ph) => { const R = rnd(s); for (let i = 0; i < 330; i++) { const x = R() * w, e = Math.sin(PI * clamp(x / w, 0.02, 0.98)) ** 0.6, k = ph * (0.22 + 0.5 * R() * R()) * (0.45 + 0.55 * Math.abs(Math.sin(x / w * 7 + s))) * e, y = ph * (0.90 - 0.10 * e * R()) + ph * 0.04; c.fillStyle = ['#17254B', '#1E3060', '#152040'][i % 3]; c.beginPath(); c.moveTo(x, y - k); c.lineTo(x + k * 0.22, y); c.lineTo(x - k * 0.22, y); c.fill(); if (i % 2) { c.fillStyle = 'rgba(190,210,245,0.45)'; c.beginPath(); c.moveTo(x, y - k); c.lineTo(x - k * 0.12, y - k * 0.42); c.lineTo(x, y - k * 0.55); c.fill(); } } c.fillStyle = '#A9BDE6'; c.beginPath(); c.moveTo(0, ph); c.quadraticCurveTo(w * 0.15, ph * 0.86, w * 0.5, ph * 0.90); c.quadraticCurveTo(w * 0.85, ph * 0.86, w, ph); c.fill(); };
const JY = -28, KYLA = { x: 98, y: JY + 2.4, z: 300 };
function laakso(k, valot, tr, alku) {
  const out = [{ l: 'maa', z: 420, mk: [JY, 0, 0, 0], rect: [-420, 30, 520, 340], kuva: kuva('vaara_jarvi', 4096, 2048, jarvi), verkko: [50, 50], sumuK: 0.55 },
    vaaraTaso('vaara_l1', 40, JY - 2, 410, 900, 40, { kerros: 0, siemen: 2, puut: 0.05, jyrkka: 0.22, sumuK: 0.8 }), vaaraTaso('vaara_l2', -90, JY - 1, 370, 520, 21, { kerros: 1, siemen: 7, puut: 0.12, jyrkka: 0.22, sumuK: 0.55 }), vaaraTaso('vaara_l3', 90, JY - 0.6, 318, 460, 9, { kerros: 2, siemen: 5, puut: 0.30, jyrkka: 0.08, sumuK: 0.4 }),
    { l: 'kuva', kuva: kuva('vaara_rantapuut', 2048, 256, rantapuutKuva(4)), x: -55, y: JY - 1, z: 130, w: 110, h: 9, sumuK: 0.5 }, { l: 'kuva', kuva: kuva('vaara_rantapuut2', 2048, 256, rantapuutKuva(9)), x: 75, y: JY - 1, z: 165, w: 100, h: 8, sumuK: 0.5 }];
  const v = valot * (1 + 0.08 * Math.sin(tr * 2.3) * Math.sin(tr * 0.9));
  // valot syttyvät yksi kerrallaan rivin päästä päähän (5:29,3 alkaen), jokainen välähtää syttyessään
  const sy = (i) => smooth(alku + 0.1 + 0.3 * i, alku + 0.3 + 0.3 * i, tr), lyo = (i) => Math.exp(-(((tr - alku - 0.3 - 0.3 * i) / 0.22) ** 2));
  let palaa = 0; for (let i = 0; i < 10; i++) if (sy(i) > 0.5) palaa = i + 1;
  // talot vastarannalla: tummat rungot, lumikatot; ikkunat hehkuvat valojen mukana
  const TALOT = [[-13.5, 4.6, 2.3], [-7.6, 5.6, 2.9], [-1.0, 4.4, 2.2], [4.6, 5.2, 2.7], [11.2, 4.8, 2.4]];
  out.push({ l: 'kuva', kuva: kuva('vaara_talot', 1024, 224, (c, w, ph) => { const S = w / 36, X = (a) => w / 2 + a * S, maa = ph - 1.1 * S; c.fillStyle = '#A9BDE6'; c.beginPath(); c.moveTo(0, ph); c.quadraticCurveTo(w * 0.12, maa - 4, w * 0.5, maa); c.quadraticCurveTo(w * 0.88, maa - 4, w, ph); c.fill(); for (const [a, l, k] of TALOT) { c.fillStyle = '#121C40'; c.fillRect(X(a - l / 2), maa - k * S, l * S, k * S); c.beginPath(); c.moveTo(X(a - l / 2 - 0.4), maa - k * S); c.lineTo(X(a), maa - (k + 1.8) * S); c.lineTo(X(a + l / 2 + 0.4), maa - k * S); c.fill(); c.strokeStyle = '#D8E6FF'; c.lineWidth = 0.5 * S; c.beginPath(); c.moveTo(X(a - l / 2 - 0.4), maa - k * S); c.lineTo(X(a), maa - (k + 1.8) * S); c.lineTo(X(a + l / 2 + 0.4), maa - k * S); c.stroke(); } }), x: KYLA.x, y: JY - 0.6, z: KYLA.z - 0.5, w: 36, h: 36 * 224 / 1024, sumuK: 0.25, omavalo: 0.25 });
  if (v > 0.01) out.push({ l: 'kehra', x: KYLA.x, y: KYLA.y - 1.0, z: KYLA.z, r: 30, ry: 8, v: [...ker(lin('#FFB45C'), 0.035 * palaa * v), 0.03 * palaa * v], pot: 2.0 },
    ...TALOT.flatMap(([a, l, k], n) => [-0.24, 0.24].map((d, m) => { const i = n * 2 + m, q = v * sy(i) * (1 + 1.6 * lyo(i)), R = 1.1 * (0.7 + 0.45 * valot + 0.9 * lyo(i)); return { l: 'kehra', x: KYLA.x + a + d * l, y: JY - 0.6 + 1.1 + k * 0.5, z: KYLA.z - 1, r: R, ry: R * 0.85, v: [1.2 * q, 0.8 * q, 0.32 * q, Math.min(0.9, 0.4 * q)], pot: 1.6 }; })),
    { l: 'kuva', kuva: kuva('vaara_ikkunat' + palaa, 1024, 224, (c, w, ph) => { const S = w / 36, maa = ph - 1.1 * S; c.fillStyle = '#FFD27A'; TALOT.forEach(([a, l, k], n) => [-0.24, 0.24].forEach((d, m) => { if (n * 2 + m < palaa) c.fillRect(w / 2 + (a + d * l) * S - 0.55 * S, maa - k * 0.5 * S - 0.65 * S, 1.1 * S, 1.3 * S); })); }), x: KYLA.x, y: JY - 0.6, z: KYLA.z - 1.2, w: 36, h: 36 * 224 / 1024, alfa: Math.min(1, v * 1.2), sumuK: 0, omavalo: 1 },
    ...[-7.6, -1.0, 4.6, 11.2].map((a, i) => ({ l: 'kehra', x: KYLA.x + a, y: JY - 1.6 - i % 2, z: KYLA.z - 2, r: 0.5, ry: 2.6, v: [1.4 * v, 0.95 * v, 0.4 * v, 0.45 * v].map((q) => q * sy(i * 2 + 3)), pot: 1.2 })));
  return out;
}
// LUMIVERHO: tuiskupilvi ajautuu järven yli kylän valojen eteen (peitto 0..1); valot häipyvät sen taakse
const verhoKuva = (c, w, ph) => { const R = rnd(77); for (let i = 0; i < 260; i++) { const x = w * (0.5 + (R() - 0.5) * 0.9), e = Math.max(0, 1 - Math.abs(x / w - 0.5) * 2.1), y = ph * (0.55 + (R() - 0.5) * 0.45 * (0.4 + 0.6 * e)); laikku(c, x, y, w * (0.03 + 0.07 * R()), ph * (0.05 + 0.13 * R()), R() < 0.55 ? '#8FA3CC' : '#6C82B2', 0.30 * Math.sqrt(e), -0.05); } c.lineCap = 'round'; for (let i = 0; i < 1100; i++) { const x = w * (0.06 + 0.84 * R()), y = ph * (0.14 + 0.78 * R()), l = w * (0.01 + 0.05 * R()), e = Math.sin(PI * x / w) ** 1.5 * Math.sin(PI * y / ph) ** 1.5; c.strokeStyle = `rgba(206,221,250,${0.55 * e * R()})`; c.lineWidth = 0.8 + 2.4 * R(); c.beginPath(); c.moveTo(x, y); c.lineTo(x + l, y + l * 0.08); c.stroke(); } };
function lumiverho(kam, peitto, t) {
  if (peitto < 0.02) return [];
  const z = 120, k = (z - kam.z) / (KYLA.z - kam.z), U = kam.f * (z - kam.z), x = kam.x + (KYLA.x - kam.x) * k + U * (0.7 * (1 - peitto) - 0.03 * Math.sin(t * 0.7)), y = kam.y + (KYLA.y - 1 - kam.y) * k;
  return [0, 1].map((i) => ({ l: 'kuva', kuva: kuva('vaara_verho2', 2048, 512, verhoKuva), x: x + U * 0.25 * (i - 0.3), y: y - U * (0.24 + 0.04 * i), z: z - i, w: U * (2.8 - 0.8 * i), h: U * (0.46 - 0.06 * i), alfa: Math.min(1, peitto * 1.3), omavalo: 0.45, sumuK: 0 }));
}
// TAIVAS: pilvinen; kuu pilven takana vasemmalla ylhäällä (hajavalon suunta)
const pilviKuva = (s) => (c, w, ph) => { const R = rnd(s); c.filter = `blur(${Math.round(w * 0.028)}px)`; const tup = (x, y, rx, ry, v) => { c.fillStyle = v; c.beginPath(); c.ellipse(x, y, rx, ry, 0, 0, 2 * PI); c.fill(); }; const ps = []; for (let i = 0; i < 70; i++) { const u = R(), e = Math.sin(PI * u); ps.push([w * (0.12 + 0.76 * u), ph * (0.55 + (R() - 0.5) * 0.3 * e), ph * (0.06 + 0.17 * e) * (0.6 + 0.8 * R())]); } for (const [x, y, r] of ps) tup(x, y - r * 0.2, r * 1.5, r, al('#6C84B8', 0.22)); for (const [x, y, r] of ps) tup(x, y + r * 0.1, r * 1.45, r * 0.9, al('#1B2850', 0.45)); c.filter = 'none'; };
function taivasTasot(kam, V, t, tuisku, z = 500) {
  const d = z - kam.z, hor = kam.y, U = kam.f * d, P = (px, py) => [kam.x + px * U, kam.y + (py - (kam.sy || 0)) * U];
  const out = [{ l: 'taivas', z: z + 1, ala: V.ala, keski: V.keski, yla: V.tyla, rajat: [hor - 0.05 * U, hor + 0.35 * U, hor + 1.2 * U], lamppu: [0, 0, 1, 0], lamppuV: [1, 1, 1], tahdet: 0 }];
  const k = 1 - tuisku; if (k <= 0.02) return out;
  const [mx, my] = P(-1.05, 0.74); out.push({ l: 'kehra', x: mx, y: my, z, r: 0.75 * U, ry: 0.45 * U, v: [0.16 * k, 0.22 * k, 0.36 * k, 0.55 * k], pot: 2.0 }, { l: 'kehra', x: mx, y: my, z: z - 0.2, r: 0.16 * U, v: [0.42 * k, 0.50 * k, 0.68 * k, 0.6 * k], pot: 1.6 });
  for (const [i, px, py, pw, ph] of [[1, -1.45, 0.70, 1.9, 0.55], [2, 0.35, 0.86, 2.8, 0.7], [3, 1.45, 0.55, 2.2, 0.45], [4, -0.45, 0.47, 2.4, 0.36], [5, 0.9, 0.34, 1.7, 0.22], [6, -0.55, 0.90, 2.0, 0.55]]) { const [x, y] = P(((px + 0.004 * i * (t - 303) + 2.8) % 5.6) - 2.8, py); out.push({ l: 'kuva', kuva: kuva('vaara_pilvi' + i, 1200, 360, pilviKuva(20 + i)), x, y: y - ph * U / 2, z: z - 0.4 - 0.01 * i, w: pw * U, h: ph * U, alfa: 0.9 * k, omavalo: 1, sumuK: 0, savy: [1.0, 1.0, 1.0] }); }
  return out;
}
// ================================================================ TUISKU
// juovakerros: saumaton kuvalaatta. Lumi kulkee oikealta vasemmalle; juovan pää (kirkkain) on vasemmalla
const juovat = (s, n, L, lev, alfa, kalt0, pisteet) => (c, w, ph) => { const R = rnd(s); c.lineCap = 'round';
  for (let i = 0; i < n; i++) { const x = R() * w, y = R() * ph, l = L * (0.35 + 1.3 * R() * R()), k = kalt0 * (0.7 + 0.6 * R()), a = alfa * (0.45 + 0.55 * R()), lv = lev * (0.5 + R());
    for (const dx of [-w, 0, w]) for (const dy of [-ph, 0, ph]) { if (x + dx + l < 0 || x + dx > w || y + dy + l < 0 || y + dy - l > ph) continue; const g = c.createLinearGradient(x + dx, y + dy, x + dx + l, y + dy + l * k); g.addColorStop(0, `rgba(244,249,255,${a})`); g.addColorStop(1, 'rgba(244,249,255,0)'); c.strokeStyle = g; c.lineWidth = lv; c.beginPath(); c.moveTo(x + dx, y + dy); c.lineTo(x + dx + l, y + dy + l * k); c.stroke(); } }
  for (let i = 0; i < pisteet; i++) { const x = R() * w, y = R() * ph, r = lev * (0.25 + 0.55 * R() * R()); c.fillStyle = `rgba(248,251,255,${alfa * (0.6 + 0.4 * R())})`; for (const dx of [-w, 0, w]) { c.beginPath(); c.ellipse(x + dx, y, r * 1.5, r, -0.1, 0, 2 * PI); c.fill(); } } };
// pehmeä lumiryöppy (puuska): epämääräinen vaalea pilvi vanoineen
const ryoppyKuva = (s) => (c, w, ph) => { const R = rnd(s); c.lineCap = 'round'; for (let i = 0; i < 700; i++) { const x = w * (0.08 + 0.74 * R()), y = ph * (0.2 + 0.6 * R()), l = w * (0.02 + 0.10 * R()); const e = Math.sin(PI * x / w) * Math.sin(PI * y / ph); c.strokeStyle = `rgba(246,250,255,${0.7 * e * R()})`; c.lineWidth = 1.5 + 4 * R() * R(); c.beginPath(); c.moveTo(x, y); c.lineTo(x + l, y + l * 0.09); c.stroke(); } };
function kerros(kam, nimi, z, W, maalaus, vx, vy, alfa, o = {}) {
  if (alfa < 0.012) return []; const d = z - kam.z, U = kam.f * d, cy = kam.y - (kam.sy || 0) * U, ww = U * W, hh = ww / 2, out = [];
  const ox = ((vx % ww) + ww) % ww, oy = ((vy % hh) + hh) % hh, i0 = Math.round((kam.x + ox) / ww), j0 = Math.round((cy - oy) / hh);
  for (let i = -1; i <= 1; i++) for (let k = -2; k <= 1; k++) { const x = (i0 + i) * ww - ox, y = (j0 + k) * hh + oy; if (Math.abs(x - kam.x) > 1.8 * U + ww / 2 || y > cy + U * 1.1 || y + hh < cy - U * 1.1) continue; out.push({ l: 'kuva', kuva: kuva(nimi, 2048, 1024, maalaus), x, y, z, w: ww * 1.001, h: hh * 1.001, alfa: Math.min(1, alfa), omavalo: o.omavalo ?? 0.35, sumuK: 0, savy: o.savy, jz: o.jz }); }
  return out;
}
// koko tuisku: taakse (kaukana, keskellä, juuri takana) ja eteen (ohut)
function tuiskuTasot(j, kam, t, tr, voima, o = {}) {
  const s = j.virta.x(t), p = j.puuska(tr), d0 = -kam.z, taka = [], etu = [];
  const v1 = smooth(0.08, 0.40, voima), v2 = smooth(0.42, 0.66, voima), v3 = smooth(0.74, 1.0, voima), nousu = smooth(j.T.juoksu - 0.2, j.T.juoksu + 0.4, tr) * (1 - smooth(j.T.tri, j.T.tri + 3, tr));
  const vy = (k) => s * k * (0.10 * nousu - 0.07 * (1 - nousu));
  taka.push(...kerros(kam, 'v_j_kauko', 22, 3.6, juovat(3, 1500, 60, 2.2, 0.55, 0.09, 1500), s * 3.0, vy(3.0), 0.9 * v1),
    ...kerros(kam, 'v_j_kesk', 5.5, 3.3, juovat(7, 520, 110, 3.6, 0.62, 0.10, 500), s * 1.5, vy(1.5), 0.85 * v1),
    ...kerros(kam, 'v_j_kesk2', 2.2, 3.5, juovat(17, 420, 190, 4.5, 0.55, 0.13, 250), s * 1.3, vy(1.3), 0.9 * v2),
    ...kerros(kam, 'v_j_lahi', 0.55, 3.4, juovat(11, 300, 240, 5.5, 0.55, 0.11, 160), s * 0.9, vy(0.9), 0.75 * v1 * (0.55 + 0.45 * v2)),
    ...kerros(kam, 'v_j_tihea', 0.4, 3.1, juovat(23, 700, 320, 6, 0.6, 0.12, 500), s * 0.95, vy(0.95), 0.9 * v3));
  etu.push(...kerros(kam, 'v_j_etu', -d0 * 0.45, 3.9, juovat(13, 70, 340, 9, 0.55, 0.10, 40), s * 0.55, vy(0.55), 0.55 * v1 + 0.3 * v2),
    ...kerros(kam, 'v_j_etu2', -d0 * 0.22, 4.1, juovat(29, 150, 420, 8, 0.48, 0.14, 90), s * 0.45, vy(0.45), (o.etu ?? 1) * (0.5 * v2 + 0.4 * v3)));
  // ryöpyt: jokainen puuska kulkee kuvan poikki oikealta vasemmalle, huippu aksentilla
  const U1 = kam.f * (d0 + 0.5), cy = kam.y - (kam.sy || 0) * U1;
  if (voima > 0.2) for (const [i, z, off, yk] of [[0, 3.5, 0.0, 0.1], [1, 0.45, 0.9, -0.45], [2, -d0 * 0.3, -0.7, -0.55]]) { const U = kam.f * (z - kam.z), x = kam.x + U * (((off * 3 - s * 0.35 / Math.max(1, U1)) % 5.2 + 7.8) % 5.2 - 2.6); (i === 2 ? etu : taka).push({ l: 'kuva', kuva: kuva('v_ryoppy' + i, 1400, 700, ryoppyKuva(40 + i)), x, y: kam.y - (kam.sy || 0) * U + yk * U - 0.6 * U, z, w: 3.4 * U, h: 1.2 * U, alfa: Math.min(0.85, p * (0.35 + 0.6 * voima)) * (i === 2 ? 0.55 : 1), omavalo: 0.3, sumuK: 0 }); }
  return { taka, etu };
}
// maata pitkin juokseva lumi: viiruja rinteen pintaa pitkin
const maaViiru = (n) => (c, w, ph) => { const R = rnd(12); c.lineCap = 'round'; for (let i = 0; i < n; i++) { const x = w * (0.04 + 0.7 * R()), y = ph * (0.15 + 0.75 * R() ** 0.6), l = w * (0.08 + 0.22 * R()); const g = c.createLinearGradient(x, 0, x + l, 0); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(0.18, `rgba(255,255,255,${0.5 + 0.4 * R()})`); g.addColorStop(1, 'rgba(255,255,255,0)'); c.strokeStyle = g; c.lineWidth = 2 + 6 * R(); c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + l * 0.5, y - 12 * R(), x + l, y + 3); c.stroke(); } };
function maalumi(j, x0, x1, t, k, z = 0.04, maara = 70) {
  if (k < 0.01) return []; const s = j.virta.x(t) * 1.1, L = 1.2, out = [];
  for (let n = 0; n < 3; n++) { const sn = s * (1 + 0.23 * n) + n * 1.1, ox = ((sn % L) + L) % L; for (let i = Math.floor((x0 + ox) / L) - 1; i * L - ox < x1 + L; i++) { const x = i * L - ox, sl = Math.atan(kalt(x)); out.push({ l: 'kuva', kuva: kuva('v_maaviiru' + maara, 1024, 128, maaViiru(maara)), x, y: h(x) - 0.08 + 0.07 * n, z: z - 0.01 * n, w: L * 1.15, h: 0.11 + 0.025 * n, kier: sl, kesk: [x, h(x) - 0.02 + 0.07 * n], alfa: k * (0.9 - 0.2 * n) * (0.7 + 0.3 * Math.sin(i * 7.1 + n)), omavalo: 0.3, sumuK: 0 }); } }
  return out;
}
// VALKOINEN: verho kaiken takana (maan ja taivaan raja katoaa) – sama sävy kuin sulan 10A:n putoavassa verhossa
const valkoKuva = (c, w, ph) => { const R = rnd(52); c.fillStyle = lg(c, 0, 0, 0, ph, [[0, '#8C9FC4'], [0.45, '#B2C2E0'], [1, '#93A5CA']]); c.fillRect(0, 0, w, ph); for (let i = 0; i < 70; i++) laikku(c, R() * w, R() * ph, w * (0.08 + 0.18 * R()), ph * (0.05 + 0.12 * R()), R() < 0.6 ? '#D3DEF3' : '#7F93BC', 0.5, -0.12); c.lineCap = 'round'; for (let i = 0; i < 600; i++) { const x = R() * w, y = R() * ph, l = 40 + 190 * R(); c.strokeStyle = al('#EEF4FF', 0.10 + 0.3 * R()); c.lineWidth = 2 + 12 * R() * R(); c.beginPath(); c.moveTo(x, y); c.lineTo(x + l, y + l * 0.12); c.stroke(); } };
const valkoVerho = (kam, z, alfa, s) => (alfa < 0.01 ? [] : kerros(kam, 'v_valko', z, 3.8, valkoSaumaton, s * 0.4, 0, alfa, { omavalo: 1 }));
const valkoSaumaton = (c, w, ph) => { const R = rnd(52); c.fillStyle = '#A9BAD8'; c.fillRect(0, 0, w, ph); for (let i = 0; i < 90; i++) { const x = R() * w, y = R() * ph, rx = w * (0.08 + 0.16 * R()), ry = ph * (0.06 + 0.12 * R()), v = R() < 0.6 ? '#D3DEF3' : '#8A9DC6'; for (const dx of [-w, 0, w]) for (const dy of [-ph, 0, ph]) laikku(c, x + dx, y + dy, rx, ry, v, 0.55, -0.12); } c.lineCap = 'round'; for (let i = 0; i < 700; i++) { const x = R() * w, y = R() * ph, l = 40 + 190 * R(), a = 0.10 + 0.32 * R(), lv = 2 + 12 * R() * R(); c.strokeStyle = al('#F2F6FF', a); c.lineWidth = lv; for (const dx of [-w, 0, w]) { c.beginPath(); c.moveTo(x + dx, y); c.lineTo(x + dx + l, y + l * 0.12); c.stroke(); } } };

// ================================================================ VALO
const V9 = { ...VALO.kuu, ymp: ker(lin('#4C6296'), 0.66), yla: ker(lin('#AFC2EA'), 0.38), sumuV: ker(lin('#2E4270'), 0.68), sumu: [0.0035, 30], ala: ker(lin('#536A9C'), 0.68), keski: ker(lin('#2B3D6A'), 0.66), tyla: ker(lin('#131E42'), 0.72), tahdet: 0 };
const VS = { ...V9, ymp: ker(lin('#2F6284'), 0.66), yla: ker(lin('#7FB0CC'), 0.34), sumuV: ker(lin('#1F4560'), 0.68), ala: ker(lin('#3F7090'), 0.66), keski: ker(lin('#1F4464'), 0.66), tyla: ker(lin('#0E2036'), 0.72) };
const VT = { ...V9, ymp: ker(lin('#7486AE'), 0.60), yla: ker(lin('#C4D3EA'), 0.30), sumuV: ker(lin('#667A A4'.replace(' ', '')), 0.75), sumu: [0.022, 5], ala: ker(lin('#7C8FB6'), 0.70), keski: ker(lin('#5A6D96'), 0.66), tyla: ker(lin('#36476F'), 0.66) };
const VW = { ...V9, ymp: ker(lin('#B9C8E6'), 0.62), yla: ker(lin('#E0EAFA'), 0.30), sumuV: lin('#A9BAD8'), sumu: [0.07, 3], ala: lin('#A9BAD8'), keski: lin('#9FB0D2'), tyla: lin('#8C9FC4') };

// ================================================================ MAAILMA
function jaljet(j, t, x0, x1) {   // askeljäljet: saappaan painanne rinteessä kulkijan takana; lähijalan märkä jälki tummempi; tuisku täyttää. Leikkauksen yli kuljettu matka täytetään
  const out = [], tayttyy = (s) => { let k = 1; if (t > j.T.juoksu) k = Math.exp(-Math.max(0, t - Math.max(s.t, j.T.juoksu)) * (0.15 + 0.55 * j.voima(t))); return k; };
  const painanne = (tumma) => kuva('vaara_jalki' + tumma, 128, 48, (c, w, ph) => { c.fillStyle = tumma ? '#263766' : '#4A5E96'; c.beginPath(); c.moveTo(w * 0.04, ph * 0.12); c.quadraticCurveTo(w * 0.10, ph * 0.92, w * 0.50, ph * 0.86); c.quadraticCurveTo(w * 0.92, ph * 0.92, w * 0.96, ph * 0.12); c.closePath(); c.fill(); c.strokeStyle = 'rgba(240,247,255,0.95)'; c.lineWidth = 6; c.beginPath(); c.moveTo(w * 0.04, ph * 0.14); c.quadraticCurveTo(w * 0.10, ph * 0.94, w * 0.50, ph * 0.88); c.quadraticCurveTo(w * 0.92, ph * 0.94, w * 0.96, ph * 0.14); c.stroke(); });
  const yksi = (x, syva, marka, k) => { if (k < 0.05 || x < x0 || x > x1 || x < -15.3) return; const H = 0.042 * syva, y = h(x); out.push({ l: 'kuva', kuva: painanne(marka), x: x + 0.05, y: y - H, z: -0.02, jz: 0.44, w: 0.28, h: H, kier: Math.atan(kalt(x)), kesk: [x + 0.05, y - H / 2], alfa: k, sumuK: 0, omavalo: 0.15 }); };
  let ed = null;
  for (const s of [...j.ast].sort((p, q) => p.t - q.t)) {
    if (s.t > t) break;
    if (ed !== null) for (let x = ed + 0.5; x < s.x - 0.55; x += 0.5) yksi(x, 1, 0, tayttyy(s));   // leikkauksen aikana kuljettu matka
    ed = Math.max(ed ?? s.x, s.x); if (s.dur) yksi(s.x, 1 + s.u * 2, s.E && s.t < j.T.uppo - 2 ? 1 : 0, tayttyy(s));
  }
  return out;
}
const HAHMO = 'vaara';
// PILVEN VARJO (5:11,7): teräksensininen rintama etenee rinteen yli vasemmalta oikealle ja jää
const VARJO_N = 32, VXA = -22, VXB = 14, VYY = 6.4;
const varjoKuva = (k) => (c, w, ph) => { const sx = w / (VXB - VXA), sy = ph / (VYY - ALA), e = VXA - 3 + (VXB - VXA + 3) * k / VARJO_N, ps = [];
  for (let i = 0; i <= 200; i++) { const x = VXA + (VXB - VXA) * i / 200; ps.push([(x - VXA) * sx, (VYY - h(x) - 0.015) * sy]); }
  for (let i = 200; i >= 0; i--) { const x = VXA + (VXB - VXA) * i / 200; ps.push([(x - VXA) * sx, (VYY - alareuna(x)) * sy]); }
  const g = c.createLinearGradient((e - VXA) * sx, 0, (e + 3 - VXA) * sx, -0.6 * sx); g.addColorStop(0, 'rgba(38,82,112,0.56)'); g.addColorStop(1, 'rgba(38,82,112,0)'); polku(c, ps); c.fillStyle = g; c.fill(); };
function pilvivarjo(j, tr) {
  const k = Math.round(VARJO_N * smooth(j.T.matala, j.T.matala + 1.3, tr)); if (k <= 0) return [];
  return [{ l: 'kuva', kuva: kuva('vaara_pvarjo' + k, 1024, 384, varjoKuva(k)), x: (VXA + VXB) / 2, y: ALA, z: 0.03, jz: 0.59, w: VXB - VXA, h: VYY - ALA, sumuK: 0 }];
}
// viisi puuskaa (6:07,4–6:12,3): lumiaalto nousee hangelta, jokainen edellistä korkeampi
function viisiPuuskaa(j, t, tr, x) {
  const out = [], P = [0, 1.3, 2.4, 3.6, 4.9];
  P.forEach((d, i) => { const u = tr - j.T.loppu - d + 0.2; if (u < 0 || u > 1.4) return; const kor = 0.6 + 0.55 * i, nousu = smooth(0, 0.35, u), px = x + 2.6 - 3.6 * u;
    out.push({ l: 'kuva', kuva: kuva('v_ryoppy' + (i % 3), 1400, 700, ryoppyKuva(40 + (i % 3))), x: px, y: h(px) - 0.25 * kor, z: -0.3 - 0.01 * i, w: 2.6 + 0.35 * i, h: kor * 1.6 * (0.35 + 0.65 * nousu), alfa: 0.95 * nousu * (1 - smooth(0.8, 1.4, u)), omavalo: 0.45, sumuK: 0 });
    // aalto nousee hangesta: tiheä pohja, harveneva latva, epäsäännöllinen harja
    const Q = rnd(70 + i); for (let m = 0; m < 34 + 10 * i; m++) { const a = Q(), b = Q() ** 1.4, mx = px - 0.8 + 1.9 * a, ylin = kor * nousu * (1 - 0.5 * Math.abs(a - 0.3)), rr = 0.10 + 0.16 * Q() * (1 - 0.5 * b); out.push({ l: 'kehra', x: mx, y: h(mx) + ylin * b, z: -0.25 - 0.0005 * m, r: rr * 1.3, ry: rr * 0.75, v: [0.74, 0.81, 0.98, 0.30 * (1 - 0.55 * b) * nousu * (1 - smooth(0.8, 1.4, u))], pot: 1.3, lisa: 0 }); }
    const R = rnd(90 + i); for (let n = 0; n < 40 + 14 * i; n++) { const a = R(), b = R(), v = u - 0.35 * R(); if (v < 0) continue; const qx = x + 1.4 + 1.6 * a - 2.6 * v, qy = h(qx) + kor * (0.35 + 0.75 * b) * Math.sin(Math.min(PI * 0.85, v * 2.4)); out.push({ l: 'kehra', x: qx, y: qy, z: -0.32 - 0.0005 * n, r: 0.010 + 0.016 * R(), ry: 0.008 + 0.008 * a, v: [0.82, 0.88, 1.0, 0.9 * (1 - smooth(0.8, 1.4, u))], pot: 0.7, lisa: 0 }); } });
  return out;
}
// puuskan laantuessa (5:42,7) ylös nostettu lumi sataa alas hänen ympärilleen
function lasku(j, tr, x) {
  const out = [], d = tr - j.T.alas; if (d < 0 || d > 3.2) return out;
  const R = rnd(61); for (let n = 0; n < 240; n++) { const a = R(), b = R(), c = R(), qx = x - 1.6 + 3.4 * a + 0.05 * Math.sin(d * 3 + n), qy = h(qx) + 0.5 + 2.6 * b - (0.55 + 0.7 * c) * d - 0.12 * d * d; if (qy < h(qx)) continue; out.push({ l: 'kehra', x: qx, y: qy, z: -0.4 + 0.9 * R(), r: 0.006 + 0.010 * c, v: [0.90, 0.94, 1.0, 0.95 * smooth(0, 0.3, d)], pot: 0.6, lisa: 0 }); }
  return out;
}
function kohtaus(j, t, tr, kam, o = {}) {
  const T = j.T, voima = j.voima(tr), valko = smooth(T.lautanen - 0.9, T.lautanen + 0.55, tr), valkoJaa = valko * lerp(1, 0.86, smooth(T.v1 + 1, T.v3, tr));
  const V = sekoitaV(sekoitaV(sekoitaV(V9, VS, smooth(T.matala, T.matala + 1.3, tr)), VT, smooth(0.1, 0.75, voima)), VW, valkoJaa);
  const H = hero(j, tr), x = H.x, y = H.y;
  const k = kullervo(HAHMO, tr, { x, y: y - 0.012, z: 0, asento: H.a, suunta: 1, kuura: tr > T.v1 - 0.75 ? lerp(H.kuura, 0, H.maassa) : H.kuura, marka: H.marka * (1 - H.jaassa), jaassa: 0, sumuK: 1 - valko, leikkaa: H.leikkaa, iso: o.iso, omavalo: o.omavalo ?? 0.22, kier: H.kier, kesk: [x, y], paalle: (c, HK, q) => { huurre(H.jaassa * (1 - smooth(0, 0.5, H.maassa)))(c, HK, q); lumiPaalle(H.lumi, tr > T.juoksu ? 0 : 1)(c, HK, q); otsalamppu(c, HK, q, H.maassa); umpeen(H.maassa)(c, HK, q); }, til: 0.45, tuuli: -H.tuuli * (0.55 + 0.3 * j.puuska(tr)) - 0.05, savy: valko > 0 ? [lerp(1, 0.66, valko * (o.sini ?? 0.5)), lerp(1, 0.80, valko * (o.sini ?? 0.5)), 1.0] : undefined });
  const alue = kam.f * 1.9 * (0.5 - kam.z) + 1.0, x0 = kam.x - alue, x1 = kam.x + alue;
  const tu = tuiskuTasot(j, kam, t, tr, voima, o); if (valko > 0.99) tu.etu = []; else if (valko > 0) tu.etu = tu.etu.map((q) => ({ ...q, alfa: q.alfa * (1 - valko) }));
  const s = j.virta.x(t);
  // otsalamppu: keila eteen ja alas katseen mukaan
  const kulma = clamp(k.katse - 0.10, -1.1, 0.35), ke = keila(k.otsa, kulma, o.keilaPit ?? 2.6, (o.keilaK ?? 0.42) * (1 - 0.7 * valko) * (1 - 0.8 * H.maassa), { valo: 0.35 });
  if (ke.tasot[1]) ke.tasot[1] = { ...ke.tasot[1], r: 0.09, v: ke.tasot[1].v.map((v) => v * 0.5) };
  // jääkiteet keilassa
  const kiteet = [];
  if (tr > T.juoksu) for (let i = 0; i < (o.kiteet ?? 26); i++) { const a = hash1(i * 3 + 1), b = hash1(i * 7 + 2), c = hash1(i * 11 + 3), u = ((a + s * (0.22 + 0.3 * c)) % 1 + 1) % 1, dist = 0.12 + (1 - u) * 1.3, sp = (b - 0.5) * 0.55 * dist; const px = k.otsa[0] + Math.cos(kulma) * dist - Math.sin(kulma) * sp, py = k.otsa[1] + Math.sin(kulma) * dist + Math.cos(kulma) * sp, tw = 0.5 + 0.5 * Math.sin(t * (9 + 7 * c) + i * 2); kiteet.push({ l: 'kehra', x: px, y: py, z: -0.1 - 0.001 * i, r: 0.006 + 0.008 * c, v: [1.5, 1.45, 1.25, (0.25 + 0.75 * tw) * smooth(T.juoksu, T.juoksu + 1.5, tr) * (1 - valko)], pot: 0.8 }); }
  // huurut: hengitys; c_kaari pitkä pilvi, joka nousee ja painuu takaisin
  const huut = [];
  if (tr < T.kaari || tr > T.urku - 0.3) { const vali = tr > T.k1 ? 1.25 : 2.0, a = ((tr - T.A) % vali) / vali, voim = Math.max(0, Math.sin(PI * clamp(a * 1.8, 0, 1))); if (k.suu) huut.push(...huuru([k.suu[0] - a * voima * 0.5, k.suu[1], -0.05], voima > 0.4 ? -0.3 : 1, voim * lerp(0.9, 0.5, voima) * (tr > T.v3 ? 0.5 : 1) * (1 - valko * 0.5), { pit: (o.huuru ?? 0.8) })); }
  else if (k.suu) { for (let i = 0; i < 4; i++) { const u = (((tr - T.kaari) / 1.8 + 0.3 - i * 0.09) % 1 + 1) % 1; if (u > 0.7) continue; const v = u / 0.7; huut.push({ l: 'kehra', x: k.suu[0] + 0.012 + 0.14 * v, y: k.suu[1] + 0.05 * Math.sin(PI * v) - 0.02 * v, z: -0.01 - 0.001 * i, r: 0.016 + 0.05 * v, ry: 0.011 + 0.032 * v, v: [0.55, 0.62, 0.80, 0.42 * Math.sin(PI * v)], pot: 1.5, lisa: 0.1 }); } }
  // lumipöllähdykset: uppoaminen, askeleet, kaatumiset, polvet, kädet
  const pol = [];   // uppoamisen lumipaakut (ei pehmeitä hehkuja: kaatuminen näkyy asennosta)
  { const d = tr - T.uppo, px = j.ast.find((q) => q.t === T.uppo)?.x ?? 0; if (d >= 0 && d < 0.8) for (let i = 0; i < 40; i++) { const r1 = hash1(i * 3 + 161), r2 = hash1(i * 5 + 167), qx = px + 0.08 + (r1 - 0.5) * (0.35 + 1.3 * d), qy = h(px) + (0.6 + 1.0 * r2) * d - 3.2 * d * d; if (qy < h(qx)) continue; pol.push({ l: 'kehra', x: qx, y: qy, z: -0.16 - 0.001 * i, r: 0.014 + 0.016 * r2, ry: 0.012 + 0.012 * r1, v: [0.80, 0.87, 1.0, 0.95], pot: 0.6, lisa: 0 }); } }
  { const d = tr - (T.irti - 0.25), px = j.ast.find((q) => q.t === T.uppo)?.x ?? 0; if (d > 0 && d < 0.7) for (let i = 0; i < 14; i++) { const r1 = hash1(i * 3 + 61), r2 = hash1(i * 5 + 67), qx = px + 0.05 + (r1 - 0.35) * 0.9 * d, qy = h(px) + (0.7 + 0.9 * r2) * d - 3.2 * d * d; if (qy < h(qx)) continue; pol.push({ l: 'kehra', x: qx, y: qy, z: -0.15 - 0.001 * i, r: 0.012 + 0.012 * r2, ry: 0.010 + 0.010 * r1, v: [0.55, 0.64, 0.85, 0.95], pot: 0.5, lisa: 0 }); } }
  // uppoaman reuna jalan ympärillä ja hangen kinokset
  const reunat = [];
  if (tr >= T.teema && H.maassa < 0.3) for (const i of [0, 1]) { const q = j.jalka(i, tr); if (q.u > 0.05 && q.y < 0.05) reunat.push({ l: 'kehra', x: q.x + 0.05, y: h(q.x) - q.u - 0.005, z: -0.03 - 0.001 * i, r: 0.20 + q.u * 0.3, ry: 0.035 + q.u * 0.06, kier: Math.atan(kalt(q.x)), v: [0.07, 0.11, 0.24, 0.55], pot: 0.7, lisa: 0 }, kinos(q.x + 0.06, 0.34 + q.u * 0.7, 0.035 + q.u * 0.06, -0.04 - 0.002 * i)); }
  // vajoaminen: kinos kasvaa säärien eteen ja nietos hänen taakseen ja päälleen
  const peitto = [];
  if (H.maassa > 0.01 && tr > T.k1 - 0.2) { const kasv = H.maassa * (tr < T.v1 - 1 ? 0.10 : lerp(0.07, 0.22, smooth(T.v1, T.v3 + 1, tr))); peitto.push(kinos(x - 0.62, 0.9, kasv * 0.55, -0.15), kinos(x - 0.05, 2.9, kasv * 0.65, -0.13), kinos(x - 0.25, 1.3, kasv, -0.14), kinos(x + 0.75, 1.5, kasv * 0.4, -0.16)); }
  // lumisade
  const sade = tr < T.molli ? { n: 260, koko: 0.016, vaj: 0.10, tuuli: -s * 0.02 } : { n: Math.round(300 + 2200 * voima), koko: 0.015 + 0.006 * voima, vaj: 0.08, tuuli: -s / 14 };
  const onSuo = o.suo, lak = o.laakso;
  const nakyy = o.valot ?? (1 - smooth(0.12, 0.34, voima)), kauas = lak ? [...laakso(kam, nakyy * (1 - valko), tr, T.urku), ...(o.verho ? lumiverho(kam, clamp((1 - Math.min(1, nakyy)) / 0.92, 0, 1) * (1 - valko), t) : [])] : [];
  const kesk = [];
  if (o.nousuKivet) for (const [px, z, kk, ss] of [[-14.2, 2.6, 0.42, 1], [-9.4, 3.4, 0.55, 2], [-6.2, 1.7, 0.22, 3], [-3, 5, 0.7, 4]]) kesk.push(lohkare(px, h(px) - 0.05, z, kk, ss));
  const vedet = [];
  if (onSuo && tr < T.teema + 2) { vedet.push({ l: 'kuva', kuva: kuva('vaara_avanto', 400, 140, avantoKuva), x: -17.0, y: -0.20, z: 0.08, jz: 0.47, w: 0.86, h: 0.235, sumuK: 0, omavalo: 0.25 });
    const d = tr - (T.A + 0.55); for (let i = 0; i < 3; i++) { const q = d - 0.3 * i; const rr = q < 0 ? 0 : 0.14 + 0.35 * q; if (rr > 0 && q < 1.6) vedet.push({ l: 'kehra', x: -16.88, y: 0.0, z: -0.05, r: rr, ry: rr * 0.16, v: [0.35, 0.48, 0.80, 0.0], pot: 1 }, { l: 'kuva', kuva: kuva('vaara_rengas', 256, 256, rengas), x: -16.9, y: -rr * 0.17, z: -0.04, w: rr * 2, h: rr * 0.34, alfa: 0.8 * (1 - q / 1.6), omavalo: 0.5, sumuK: 0 }); }
    if (d > 0 && d < 1.2) for (let i = 0; i < 14; i++) { const r1 = hash1(i * 3 + 5), r2 = hash1(i * 5 + 9), tt = d - 0.4 * r2; if (tt < 0) continue; const py = 0.22 + 0.12 * r1 - 3.4 * tt * tt; if (py < 0.0) continue; vedet.push({ l: 'kehra', x: -16.93 + (r1 - 0.5) * 0.18 + 0.1 * tt, y: py, z: -0.08, r: 0.008, ry: 0.020, v: [0.55, 0.72, 1.0, 0.95], pot: 0.6, lisa: 0.2 }); } }
  const huuruEtu = o.lisat || [];
  // varjo: hajavalo vasemmalta, heikko; katoaa tuiskussa
  const varj = varjot(k.tasot, { dx: 0.55, dz: -0.55, k: 0.30 * (1 - smooth(0.15, 0.5, voima)) * (tr > T.teema ? 1 : 0), vari: [0.04, 0.06, 0.18], maa: y + 0.004, z: 0.3, peh: [0.8, 1.2, 0.2] }).map((q) => ({ ...q, jz: 0.3 }));
  const etualat = [];
  if (o.etuala) for (const [px, z, w, ph, ss, dy] of o.etuala) etualat.push(etuala(px, h(px) + dy, z, w, ph, ss));
  const maaL = smooth(T.molli - 0.5, T.molli + 1.5, tr) * (tr < T.juoksu ? 0.8 : 0.7 + 0.3 * j.puuska(tr));
  const valkoTaka = valkoVerho(kam, 0.33, valkoJaa * (tr < T.v1 ? 0.93 : 0.80), s);
  const valkoEtu = [];
  if (valko > 0.01) for (let i = 0; i < 22; i++) { const u = ((hash1(i * 3 + 41) - s * (0.10 + 0.08 * hash1(i * 5 + 2))) % 1 + 1) % 1, fz = -0.35 - 0.9 * hash1(i * 7 + 3), U = kam.f * (fz - kam.z); valkoEtu.push({ l: 'kehra', x: kam.x + (u - 0.5) * 2.2 * U, y: kam.y - (kam.sy || 0) * U + (hash1(i * 11 + 4) - 0.5) * 1.1 * U + 0.03 * U * Math.sin(t * 3 + i), z: fz, r: (0.003 + 0.004 * hash1(i * 13 + 1)) * U, v: [0.90, 0.94, 1.0, 0.9 * valko], pot: 0.7, lisa: 0 }); }
  return maailma(V, { y0: 0, kaar: 0, kumpu: 0, zk: 0 }, [
    taivasTasot(kam, V, t, smooth(0.15, 0.6, voima)), kauas, onSuo ? suo(o.sula ? 0 : 70) : [], o.taka || [], kesk, rinne(x0 - 1, x1 + 1), pilvivarjo(j, tr), vedet, jaljet(j, tr, x0, x1), tu.taka, valkoTaka,
    varj, k.tasot, reunat, peitto, maalumi(j, x0, x1, t, maaL * (1 - 0.6 * valko), 0.04), maalumi(j, x0, x1, t, maaL * (1 - 0.6 * valko), -0.17, 4), kiteet, ke.tasot, huut, pol, lasku(j, tr, x), viisiPuuskaa(j, t, tr, x), tu.etu, valkoEtu, etualat, huuruEtu,
    lumisade(x, y - 1.2, 1.2, 7, 6.5, sade.n, { koko: sade.koko, vaj: sade.vaj, tuuli: sade.tuuli, aika: t, alfa: 0.85 * (1 - 0.5 * valko) }),
  ], [...ke.pisteet.slice(0, 2), piste(x + 0.9, y + 1.7, -1.4, lin('#AFC6F4'), 0.30 + 0.25 * valko, 1.5)]);
}

// ================================================================ OTOKSET
const kam = (x, y, z, sy, o = {}) => ({ x, y, z, f: 0.37, sy, kohd: -z, aukko: o.aukko ?? 3.5 });
const tee = (f) => (S, t, tr, o) => { const j = jana(S), { kam: k, ...op } = f(j, t, tr, o); return { maailma: kohtaus(j, t, tr, k, op), kam: k }; };
const seuraa = (j, t, w = 0.9) => { let s = 0; for (let i = -4; i <= 4; i++) { let q = t + i * w / 4; for (const h0 of j.hyppyt) if ((q - h0 - 0.02) * (t - h0 - 0.02) < 0) q = t; s += j.lantio(q); } return s / 9; };
// 9A1: avanto ja pitkospuut läheltä; nousee seisomaan
const o9A1 = tee((j, t) => { const u = smooth(j.T.A, j.T.teema, t); return { kam: kam(lerp(-16.75, -16.6, u), lerp(1.0, 1.22, u), lerp(-3.5, -3.8, u), 0.0, { aukko: 5 }), suo: 1, taka: [takarinne(6, 13)], keilaK: 0.45 }; });
// 9A2: laaja, ylämäki edessä
const o9A2 = tee((j, t) => { const u = smooth(j.T.teema, j.T.matala, t); return { kam: kam(lerp(-15.6, -14.4, u), lerp(2.35, 2.95, u), lerp(-9.6, -8.6, u), -0.02), suo: 1, taka: [takarinne(6, 13)], nousuKivet: 1, keilaK: 0.5 }; });
// 9A3: märkä sukka ja lahje jäätyvät
const o9A3 = tee((j, t) => { const x = seuraa(j, t, 0.5); return { kam: kam(x + 0.9, h(x) + 1.35, -8.0, 0.0, { aukko: 5 }), taka: [takarinne(6, 13)], keilaK: 0.35, suo: 1, nousuKivet: 1 }; });
// 9B1–2: uppoaa, sitten liuku taakse laajaan (jäljet alas suolle)
const o9B = tee((j, t) => { const x = seuraa(j, t), u = smoother(j.T.irti + 0.6, j.T.irti + 6.0, t); return { kam: kam(x + lerp(0.35, -2.6, u), h(x) + lerp(1.15, 1.7, u), lerp(-4.6, -13.5, u), lerp(-0.04, -0.02, u)), suo: 1, taka: [takarinne(9, 15, 34, 84)], nousuKivet: 1, keilaK: 0.45, etuala: u < 0.6 ? [[x + 1.9, -1.6, 2.2, 0.45, 2, -0.95]] : [] }; });
// 9B3: lumi nousee nilkkoihin, leuka huiviin
const o9B3 = tee((j, t) => { const x = seuraa(j, t), u = smooth(j.T.molli, j.T.kaari, t); return { kam: kam(x + 0.35, h(x) + 1.05, lerp(-4.3, -3.7, u), -0.02, { aukko: 5 }), taka: [takarinne(11, 16, 34, 84)], nousuKivet: 1, suo: 1, sula: 1 }; });
// 9B4: kasvot, pitkä huurupilvi
const o9B4 = tee((j, t) => { const x = seuraa(j, t, 0.5), u = smooth(j.T.kaari, j.T.urku, t); return { kam: kam(x + 0.52, h(x) + 1.52, lerp(-2.05, -1.85, u), 0.0, { aukko: 3 }), iso: { k: 1.55, x: 0.30, y: 1.30 }, etu: 0.3, taka: [takarinne(11, 16, 34, 84)], suo: 1, keilaK: 0.22 }; });
// 9C1: laki aukeaa – koko jäljellä oleva matka
const o9C = tee((j, t) => { const u = smoother(j.T.urku, j.T.p2, t); return { kam: kam(lerp(2.6, 2.4, u), h(0) + lerp(2.55, 2.45, u), lerp(-9.8, -8.8, u), 0.20), laakso: 1, laki: 1, verho: 1, valot: valot9C(j, t), keilaK: 0.32, keilaPit: 3.0, etuala: [[-3.6, -2.6, 3.4, 0.7, 3, -1.25], [6.8, -2.0, 3.0, 0.6, 4, -1.15]] }; });
const valot9C = (j, t) => (1 - 0.92 * Math.max(smooth(j.T.p1, j.T.p1 + 0.4, t) * (1 - smooth(j.T.p1 + 0.8, j.T.p1 + 1.5, t)), smooth(j.T.p1 + 1.9, j.T.p2 - 0.2, t) * (1 - smooth(j.T.p2, j.T.p2 + 0.45, t)))) * (0.75 + 1.05 * smooth(j.T.p2, j.T.p2 + 0.45, t));
// 9C2: lähemmäs sivulta: käsi silmille, etsii valoja
const o9C2 = tee((j, t) => { const u = smooth(j.T.p2, j.T.juoksu, t), x = 0.25; return { kam: kam(x + lerp(1.15, 1.05, u), h(x) + 1.62, lerp(-4.3, -3.9, u), 0.13, { aukko: 4 }), laakso: 1, laki: 1, verho: 1, valot: valot9C(j, t), keilaK: 0.34 }; });
// 9D1: matalalta, lumi ryöpsähtää hänen ohitseen
const o9D1 = tee((j, t) => { const x = seuraa(j, t); return { kam: kam(x + 0.75, h(x) + 0.55, -3.7, -0.24, { aukko: 4 }), laakso: 1, laki: 1, keilaK: 0.45 }; });
// 9D2: lähikuva sivulta
const o9D2 = tee((j, t) => { const x = seuraa(j, t, 0.7), u = smooth(j.T.tri, j.T.p3, t); return { kam: kam(x + 0.50, h(x) + 1.44, lerp(-1.95, -1.75, u), 0.0, { aukko: 6 }), iso: { k: 1.65, x: 0.35, y: 1.28 }, laki: 1, keilaK: 0.30, keilaPit: 2.0, huuru: 0.45, kiteet: 60, etu: 0.4 }; });
// 9D3–9E1: puolikuva, puskee tuuleen ja kaatuu
const o9D3 = tee((j, t) => { const x = seuraa(j, t, 1.2), u = smooth(j.T.p3, j.T.k1, t), al0 = smoother(j.T.k1 - 0.6, j.T.k1 + 0.4, t); return { kam: kam(x + lerp(0.55, 0.45, u), h(x) + lerp(1.10, 0.92, al0), lerp(-4.5, -4.1, u), -0.02), laki: 1, keilaK: 0.42, etu: 0.6 }; });
// 9E2: matalalta läheltä: ponnistus ja toinen kaatuminen
const o9E2 = tee((j, t) => { const x = seuraa(j, t, 1.2), u = smooth(j.T.p4, j.T.notko, t); return { kam: kam(x + lerp(0.55, 0.50, u), h(x) + 0.62, lerp(-3.7, -3.15, u), -0.14, { aukko: 4 }), laki: 1, keilaK: 0.40, etu: 0.45 }; });
// 9E3: tuisku ohenee: valot heikkona täplänä edessä oikealla
const o9E3 = tee((j, t) => { const x = seuraa(j, t); return { kam: kam(x + 1.55, h(x) + 1.55, -5.2, 0.08), laakso: 1, laki: 1, valot: 0.55 * smooth(j.T.notko, j.T.notko + 0.5, t) * (1 - smooth(j.T.loppu + 0.2, j.T.loppu + 1.1, t)), keilaK: 0.35 }; });
// 9F: tiukka puolikuva; valkoinen nielaisee
const o9F = tee((j, t) => { const x = seuraa(j, t, 1.2), u = smooth(j.T.loppu, j.T.v1, t); return { kam: kam(x + lerp(0.50, 0.35, u), h(x) + lerp(1.18, 1.10, u), lerp(-3.6, -3.2, u), 0.0, { aukko: 4 }), laki: 1, keilaK: 0.35, sini: 0.9 }; });
// 9G1: hidas liuku kohti: neljä sointua, neljä vaihetta
const o9G = tee((j, t) => { const u = smooth(j.T.v1 - 0.5, j.T.v5 + 1, t), x = j.lantio(j.T.v1); return { kam: kam(x + lerp(0.30, 0.28, u), h(x) + lerp(0.95, 0.62, u), lerp(-4.4, -2.8, u), lerp(-0.02, -0.08, u), { aukko: 4 }), laki: 1, keilaK: 0.25, keilaPit: 1.8, sini: 0.55, etu: 0.3 }; });
// 9G2: lähikuva: silmät painuvat kiinni, lumi kertyy
const o9G2 = tee((j, t) => { const u = smooth(j.T.v5, j.T.E, t), x = j.lantio(j.T.v1); return { kam: kam(x + 0.20, h(x) + 0.50, lerp(-1.95, -1.80, u), -0.05, { aukko: 6 }), iso: { k: 1.5, x: 0.15, y: 0.55 }, laki: 1, keilaK: 0.10, keilaPit: 1.0, sini: 0.4, huuru: 0.45, etu: 0.25 }; });

export const otokset = [
  { id: '9A', alku: 'c_kudos', f: o9A1 }, { id: '9Ab', alku: 'c_teema', f: o9A2 }, { id: '9Ac', alku: 'c_matala', f: o9A3 },
  { id: '9B', alku: ['c_isku', -0.45], f: o9B }, { id: '9Bb', alku: 'as_molli', f: o9B3 }, { id: '9Bc', alku: 'c_kaari', f: o9B4 },
  { id: '9C', alku: 'O_urkupiste', f: o9C }, { id: '9Cb', alku: 'purkaus_2', f: o9C2 },
  { id: '9D', alku: 'O_juoksu', f: o9D1 }, { id: '9Db', alku: 'triangeli_3', f: o9D2 }, { id: '9Dc', alku: 'purkaus_3', f: o9D3 },
  { id: '9E', alku: 'purkaus_4', f: o9E2 }, { id: '9Eb', alku: 'viime_notkahdus', f: o9E3 },
  { id: '9F', alku: 'loppupaisutus', f: o9F }, { id: '9G', alku: 'ketju_1', f: o9G }, { id: '9Gb', alku: ['ketju_4', 0.1], f: o9G2 },
];
