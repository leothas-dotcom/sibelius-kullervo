// k12 "Joutsenet lähtevät" – postikortti 12 (teema 6 -> G-duuri). Kirjasto: visual/kortti.js.
// Suolampi aamunkoitossa, okra valo nousee, lammella laulujoutsenia. Hän kävelee vastatuuleen rantaan, joutsenet nousevat parvi
// kerrallaan ja kaartavat hänen ylitseen etelään; hän juoksee pitkospuita niiden alla kädet levällään ja pysähtyy leveään asentoon.
// Käyttö: visual/index.html?kohtaus=k12
//
// ANKKURITAULUKKO (CLAUDE.md 1)
//   näkyvä asia / liike                          | cue / kanava                                    | aikavakio
//   kortti reunuksineen                           | matala_sisaan_012 (kohtauksen alku)              | –
//   kamera sisään, matalalla hänen perässään      | aksentti_B_112 (1. sisäinen cue) .. accelerando_006 | häivytys 2.2 s; integroitu orkesteri
//   kävelee vastatuuleen rantaan                  | alku .. accelerando_006.alku                     | voima 0.3+orkesteri
//   joutsenet alkavat juosta veden pintaa         | accelerando_006.alku (parvi 1)                    | juoksu 2.2 s ennen nousua
//   hän juoksee kädet levällään                   | accelerando_006 .. aihe_D_2.alku                 | voima 0.5+orkesteri
//   parvi nousee (pyyhkäisy alas)                 | aksentti_B_117, B_118, B_120, B_122, korkea_askel_038, B_124, matala_askel_020 | porrastus 0.18 s
//   puolikuva ylöspäin katsoen, parvi yli         | korkea_askel_036 .. fermaatti_024                | integroitu orkesteri
//   pysähtyy leveään asentoon                     | aihe_D_2.alku                                    | 1.0 s
//   kamera erkanee sivulle ja ylös                | fermaatti_024.loppu .. tasanne_ff_002            | integroitu orkesteri
//   viisi viimeistä joutsenta nousee, siivet lyövät veteen | aksentti_A_034, _035, _036, _037, _038 (yksi kukin) | roiske 1.2 s
//   siipien lyönti                                | integroitu orkesteri_aanekkyys (jouset = maa, linnut) | S.voima massa 1 kitka 0.8
//   vesi, ruoho ja ruskea sara tuulessa            | orkesteri_aanekkyys                             | S.voima massa 2 kitka 1.5 jousi 1
//   tukka ja helma (vastatuuli)                   | orkesteri_aanekkyys                             | S.pehmea 0.3 / 1.2
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { kavely, TOIMINNOT, ASENNOT, sekoitaAsento } from '../keho.js';

const HAIVYTYS = 2.2;
const HOR = 500, VR = 770, F = 1600;
const HK = 225, ASKEL = 4.4 * HK / 7.5;
const D_H = 1.0, PIT = { D: 0.985, Y: 12 };
const X0 = -700, X1 = -260, X2 = 2350;                    // alku, juoksun alku, pysähdys lammen reunaan
const ZOOM = { perassa: 1.7, juoksu: 1.9, puoli: 6.4, laaja: 1.15 };

const P = {   // paletti: sinertävä aamuharmaa, okra valo, tumma metsä, valkoinen joutsen, harmaa puu
  tausta: '#2A2D33',
  taivas: ['#6F8092', '#93A0AA', '#BDB9A6', '#DCC79C'], hehku: '#E7D3A6', pilvi: '#A6ADB2', pilviV: '#8592A0',
  metsa: '#37414B', metsaValo: '#9C8A66', harju: '#56606A',
  vesi: ['#D8C79F', '#AEB0A6', '#8792A0', '#66727F', '#4D5864'], vesiValo: 'rgba(240,226,190,0.6)', vesiTumma: 'rgba(40,50,60,0.25)',
  ruoho: '#A08B5E', ruohoV: '#6B6049', ruohoValo: '#CDB27A',
  kansi: '#AFA89B', kansiV: '#857F75', kylki: '#4A4642',
  joutsen: '#F3F1EA', joutsenV: '#C3C8CB', nokka: '#24262A', nokkaT: '#D3C08E', roiske: '#F0EDE4',
  kaisla: '#2F3532', kaisla2: '#4E4A3A',
};

// joutsen litteänä julistemuotona. x,y = rungon keskipiste (px), k = skaala (px / yks), suunta 1 = oikealle.
// m = { kal: rungon kallistus (rad), e: kaulan pose 0 uinti .. 1 juoksu .. 2 lento (jatkuva), siipi: lyönnin vaihe 0..1 (0 ylhäällä),
//       avaus: siipien avaus 0..1, amp: lyönnin laajuus 0..1, jalka: juoksujalat 0..1, fl: jalkojen vaihe, nosta: lisäys jalat taakse 0..1, lift: vesiviiva rungosta (yks) }
// Siipi on kiinni hartiassa ja sen kärki kulkee sivusta nähtynä PYSTYSUORAA kaarta rungon yläpuolelta alapuolelle (ei vaakaa).
const SIIPI_LYONTI = 0.38;                                   // alaslyönnin osuus kierrosta (alaslyönti nopeampi kuin nosto)
const siipiW = (f) => { f = ((f % 1) + 1) % 1; return f < SIIPI_LYONTI ? 0.5 - 0.5 * Math.cos(Math.PI * f / SIIPI_LYONTI) : 0.5 + 0.5 * Math.cos(Math.PI * (f - SIIPI_LYONTI) / (1 - SIIPI_LYONTI)); };
const KAULA = [   // [alku, ohjain1, ohjain2, pää(+pään keskipiste)] : uinti, juoksu, lento
  { a: [48, -6], b: [70, -20], c: [58, -60], d: [64, -92], h: [66, -96] },
  { a: [50, -6], b: [78, -18], c: [96, -36], d: [112, -50], h: [116, -52] },
  { a: [46, -4], b: [82, -7], c: [116, -10], d: [150, -12], h: [154, -12] },
];
function joutsen(c, x, y, k, m, suunta = 1) {
  c.save(); c.translate(x, y); c.scale(k * suunta, k);
  const { kal, e, siipi, avaus, amp, jalka, fl, nosta, lift, agua } = m;
  // jalat: vuorotellen veden pinnalla (askel = puoli kierrosta), lennossa taakse
  if (jalka > 0.02) {
    c.strokeStyle = P.nokka; c.fillStyle = P.nokka; c.lineWidth = 5; c.lineCap = 'round'; c.globalAlpha = jalka;
    for (let i = 0; i < 2; i++) {
      const g = (((fl + i * 0.5) % 1) + 1) % 1; let fx, fy;
      if (g < 0.6) { fx = lerp(16, -20, g / 0.6); fy = lift; } else { const s2 = (g - 0.6) / 0.4; fx = lerp(-20, 16, s2); fy = lift - 14 * Math.sin(Math.PI * s2); }
      fx = lerp(fx, -62 - 14 * i, nosta); fy = lerp(fy, 16 + 4 * i, nosta);
      c.beginPath(); c.moveTo(-8, 8); c.lineTo(fx, fy); c.stroke();
      c.beginPath(); c.moveTo(fx, fy); c.lineTo(fx + 15, fy + 1); c.lineTo(fx + 2, fy + 4); c.closePath(); c.fill();
    }
    c.globalAlpha = 1;
  }
  c.rotate(kal);
  const wing = (kauko) => {
    if (avaus < 0.02) return;
    const sh = kauko ? [14, -12] : [8, -8], L = 150 * avaus, ph = siipi + (kauko ? 0.05 : 0);
    const bt = (w) => lerp(0.45 + 0.55 * amp, -0.3 - 0.55 * amp, w);          // korotuskulma: ylös +, alas -
    const dir = (b) => [-0.3 * Math.cos(b), -Math.sin(b)];                    // sivukuvan suunta: kärki kulkee pystyssä, hieman taakse
    // veden pinta: kärki ei mene sen läpi (runko-kehyksessä y = agua pyörityksen jälkeen); alaslyönti rajataan, kärki koskettaa ja roiskahtaa
    const sk = Math.sin(kal), ck = Math.cos(kal), lim = agua - 3;
    let b1 = bt(siipiW(ph)), b2 = bt(siipiW(ph - 0.1)), d1, d2, W, T, kosk = 0;
    for (let it = 0; it < 14; it++) {
      d1 = dir(b1); d2 = dir(b2);
      W = [sh[0] + d1[0] * L * 0.46, sh[1] + d1[1] * L * 0.46]; T = [W[0] + d2[0] * L * 0.58, W[1] + d2[1] * L * 0.58];
      const yT = T[0] * sk + T[1] * ck;
      if (yT <= lim) break;
      kosk = 1; if (b1 < 0.2) b1 = b1 * 0.8 + 0.05; if (b2 < 0.2) b2 = b2 * 0.8 + 0.05;
    }
    if (kosk && !kauko) { const tx = T[0] * ck - T[1] * sk, a0 = 0.5 + 0.5 * Math.sin(2 * Math.PI * siipi);   // roiske koskettaessa
      c.save(); c.rotate(-kal); c.strokeStyle = P.roiske; c.fillStyle = P.roiske; c.lineWidth = 2.5; c.globalAlpha = 0.85;
      c.beginPath(); c.ellipse(tx, agua, 16 + 10 * a0, 3 + 2 * a0, 0, 0, 2 * Math.PI); c.stroke();
      for (let i = 0; i < 4; i++) { c.beginPath(); c.ellipse(tx + (i - 1.5) * 9, agua - 6 - 5 * ((i + 1) % 3), 2.6, 2.6, 0, 0, 2 * Math.PI); c.fill(); }
      c.restore(); }
    const wd = [W[0] - 30 * avaus, W[1] + 4], td = [T[0] - 8, T[1] + 6 * Math.sign(d2[1] || 1)], sb = [sh[0] - 34 * avaus, sh[1] + 6];
    const notch = (p, q, n) => { const o = []; for (let i = 1; i <= n; i++) { const f = i / (n + 1); o.push([lerp(p[0], q[0], f), lerp(p[1], q[1], f) + (i % 2 ? 7 : -3) * (d1[1] > 0 ? 1 : -1) * avaus]); } return o; };
    c.fillStyle = kauko ? P.joutsenV : P.joutsen; c.beginPath();
    c.moveTo(sh[0] + 6, sh[1]); c.lineTo(W[0] + 8, W[1]); c.lineTo(T[0], T[1]); c.lineTo(td[0], td[1]);
    for (const q of notch(td, wd, 3)) c.lineTo(q[0], q[1]);
    c.lineTo(wd[0], wd[1]);
    for (const q of notch(wd, sb, 2)) c.lineTo(q[0], q[1]);
    c.lineTo(sb[0], sb[1]); c.closePath(); c.fill();
  };
  wing(true);
  // runko
  c.fillStyle = P.joutsenV; c.beginPath(); c.ellipse(0, 0, 56, 17, 0, 0, 2 * Math.PI); c.fill();
  c.fillStyle = P.joutsen; c.beginPath(); c.ellipse(-4, -4, 52, 13, 0, 0, 2 * Math.PI); c.fill();
  // kaula ja pää (pose jatkuva)
  const i0 = Math.min(Math.floor(e), 1), f0 = e - i0, A0 = KAULA[i0], A1 = KAULA[i0 + 1];
  const pt = (key) => [lerp(A0[key][0], A1[key][0], f0), lerp(A0[key][1], A1[key][1], f0)];
  const na = pt('a'), nb = pt('b'), nc = pt('c'), nd = pt('d'), [hx, hy] = pt('h');
  c.strokeStyle = P.joutsen; c.lineCap = 'round'; c.lineWidth = 13;
  c.beginPath(); c.moveTo(na[0], na[1]); c.bezierCurveTo(nb[0], nb[1], nc[0], nc[1], nd[0], nd[1]); c.stroke();
  c.fillStyle = P.joutsen; c.beginPath(); c.ellipse(hx, hy, 11, 8, 0, 0, 2 * Math.PI); c.fill();
  c.fillStyle = P.nokkaT; c.beginPath(); c.moveTo(hx + 6, hy - 5); c.lineTo(hx + 16, hy - 3); c.lineTo(hx + 14, hy + 3); c.lineTo(hx + 6, hy + 4); c.fill();
  c.fillStyle = P.nokka; c.beginPath(); c.moveTo(hx + 14, hy - 3); c.lineTo(hx + 30, hy + 1); c.lineTo(hx + 14, hy + 4); c.fill();
  wing(false);
  c.restore();
}

function valmistele(S) {
  const ta = (id) => { const c = S.cue(id); return c.t ?? c.alku; };
  const tA = ta('matala_sisaan_012'), tIn = ta('aksentti_B_112'), tAcc = S.cue('accelerando_006').alku;
  const aD = S.teemaEsiintymat('aihe_D').find((e) => e.id === 'aihe_D_2');
  const tStop = aD.alku, tKa = ta('korkea_askel_036'), f24 = S.cue('fermaatti_024'), tFF = S.cue('tasanne_ff_002').alku, tLoppu = ta('aksentti_A_039');
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const et = S.voima((t) => 0.3 + A(t), { massa: 3, kitka: 1.5 });
  const G = (t) => et.paikka(t);
  const osuus = (a, b, t) => clamp((G(t) - G(a)) / Math.max(G(b) - G(a), 1e-6), 0, 1);
  const kulku = S.voima((t) => (t < tAcc ? 0.3 + A(t) : 1.6 + 1.5 * A(t)) * (1 - smooth(tStop - 0.4, tStop + 0.5, t)), { massa: 0.8, kitka: 1.0 });
  const siipi = S.voima((t) => 0.6 + A(t), { massa: 1, kitka: 0.8 });
  const tuuliV = S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 });
  const vaihe = S.voima((t) => 0.15 + A(t), { massa: 1.5, kitka: 1 });
  const tuuliH = S.pehmea('orkesteri_aanekkyys', 0.3, 1.2);
  // parvet: nousuhetki cuesta; viisi viimeistä yksi kerrallaan
  const parvet = [['aksentti_B_117', 5], ['aksentti_B_118', 5], ['aksentti_B_120', 4], ['aksentti_B_122', 4], ['korkea_askel_038', 4], ['aksentti_B_124', 3], ['matala_askel_020', 3]];
  const linnut = [];
  parvet.forEach(([id, n], p) => { for (let i = 0; i < n; i++) linnut.push({ tL: ta(id) + 0.18 * i, X: -300 + 2100 * hash(p * 7.3 + i * 1.9), D: 2.0 + 1.6 * hash(p * 3.1 + i * 5.7), siemen: p * 10 + i }); });
  ['aksentti_A_034', 'aksentti_A_035', 'aksentti_A_036', 'aksentti_A_037', 'aksentti_A_038'].forEach((id, i) => linnut.push({ tL: ta(id), X: 1400 + 400 * i, D: [1.2, 1.45, 1.3, 1.55, 1.35][i], siemen: 100 + i, viimeinen: true }));
  return { tA, tIn, tAcc, tStop, tKa, f24, tFF, tLoppu, G, osuus, kulku, siipi, tuuliV, vaihe, tuuliH, linnut };
}

function hanenX(V, t) {
  const k = V.kulku, a = k.paikka(V.tA), b = k.paikka(V.tAcc), c = k.paikka(V.tStop + 1);
  const p = k.paikka(t);
  if (t < V.tAcc) return lerp(X0, X1, clamp((p - a) / Math.max(b - a, 1e-6), 0, 1));
  return lerp(X1, X2, clamp((p - b) / Math.max(c - b, 1e-6), 0, 1));
}
// linnun paikka: juoksu veden pinnalla 2.2 s ennen nousua, sitten nousu ja kaarto hänen ylitseen etelään (oikealle, kameraa kohti)
function lintu(L, t) {
  const u = t - L.tL, r = clamp((u + 2.2) / 2.2, 0, 1), ur = Math.max(u, 0);
  // jatkuvat tilaparametrit: kaula uinti -> juoksu -> lento, rungon kallistus, siipien avaus, rungon nosto vedestä
  const e = smooth(0, 0.25, r) + smooth(0, 0.8, ur);
  const kal = lerp(0, -0.22, smooth(0.2, 1, r)) + 0.15 * smooth(0, 1.2, ur);
  const lift = 12 + 20 * smooth(0, 0.7, r);
  const o = { D: L.D, u, e, kal, lift, tila: u < -2.2 ? 0 : u < 0 ? 1 : 2, avaus: smooth(0, 0.3, r), amp: lerp(0.45, 1, smooth(0.2, 1, r)), jalka: smooth(0, 0.12, r), nosta: smooth(0, 0.8, ur) };
  if (u < -2.2) return { ...o, X: L.X, Y: 0 };
  if (u < 0) return { ...o, X: L.X + 260 * r * r, Y: 0 };       // nopeus 0 -> 236 px/s jatkuvasti
  // nousu: nopeus jatkuu juoksusta (236 px/s), nousu alkaa vaakanopeudella 0 ylöspäin ja kasvaa vähitellen
  const sn = L.viimeinen ? smooth(0, 0.8, u) : smooth(0, 1.0, u);
  return L.viimeinen
    ? { ...o, X: L.X + 260 + 236 * u + 80 * u * u, Y: (170 * u + 90 * u * u) * sn, D: Math.max(1.12, L.D - 0.05 * u) }
    : { ...o, X: L.X + 260 + 236 * u + 22 * u * u, Y: (70 * u + 30 * u * u) * sn, D: Math.max(1.12, L.D - 0.16 * u - 0.012 * u * u) };   // pysyy hänen takanaan: ei peitä päätä
}

function kamera(t, S, V) {
  const X = hanenX(V, t), xJ = 960 + X, yJ = VR - PIT.Y, hh = HK;
  const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
  const e1 = smooth(0, 1, V.osuus(V.tIn, V.tAcc, t));
  let zoom = lz(1, ZOOM.perassa, e1), x = lerp(960, xJ + 140, e1), y = lerp(540, yJ - hh * 0.55, e1);
  if (t > V.tAcc) { const e = smooth(V.tAcc, V.tAcc + 3, t); zoom = lz(ZOOM.perassa, ZOOM.juoksu, e); x = xJ + 140 + 80 * e; y = yJ - hh * 0.55 - 60 * e; }
  if (t > V.tKa) { const e = smooth(0, 1, V.osuus(V.tKa, V.f24.alku, t)); zoom = lz(ZOOM.juoksu, ZOOM.puoli, e); x = lerp(xJ + 220, xJ + 20, e); y = lerp(yJ - hh * 0.55 - 60, yJ - hh * 0.8, e); }
  if (t > V.f24.loppu) { const e = smooth(0, 1, V.osuus(V.f24.loppu, V.tFF, t)); zoom = lz(ZOOM.puoli, ZOOM.laaja, e); x = lerp(xJ + 20, xJ + 300, e); y = lerp(yJ - hh * 0.8, 420, e); }
  if (t > V.tFF) { const e = V.osuus(V.tFF, V.tLoppu, t); zoom = ZOOM.laaja * (1 + 0.05 * e); x = xJ + 300 + 120 * e; y = 420; }
  const kehys = 1 - smooth(V.tIn, V.tIn + HAIVYTYS, t);
  return { x, y, zoom, kehys };
}

function piirra(K, t, S, V) {
  const vaihe = V.vaihe.paikka(t), sv = V.siipi.paikka(t);
  const tuuliK = (viive) => clamp(-0.15 - 1.0 * V.tuuliV.paikka(t - viive), -1, 1);
  const yS = (D) => K.horisontti + (K.vesiraja - K.horisontti) / D;
  const aurinko = [380, 480];

  K.taso(100, (c) => {
    K.taivas(c, { kaistat: [{ y: 0, vari: P.taivas[0] }, { y: 230, vari: P.taivas[1] }, { y: 380, vari: P.taivas[2] }, { y: 450, vari: P.taivas[3] }] });
    for (const [x, y, l, k, s] of [[700, 160, 900, 50, 3], [1600, 260, 800, 40, 6], [2600, 200, 900, 46, 9], [-200, 300, 700, 30, 12]]) K.pilvi(c, { x, y, l, k, siemen: s, vari: P.pilvi, varjo: P.pilviV });
  });
  K.taso(60, (c) => { c.fillStyle = P.hehku; c.beginPath(); c.ellipse(aurinko[0], HOR + 4, 260, 46, 0, Math.PI, 2 * Math.PI); c.fill(); });
  // lampi (maailma): kaistat, heijastusviivat, okra valopylväs
  K.maailma(50, (c) => {
    for (const [D, vari] of [[60, P.vesi[0]], [4.5, P.vesi[1]], [2.6, P.vesi[2]], [1.6, P.vesi[3]], [1.2, P.vesi[4]]]) { const y = D > 50 ? K.p3(0, 0, 1e4)[1] : K.p3(0, 0, D)[1]; c.fillStyle = vari; c.fillRect(-4000, y, 12000, 5000); }
    const sx = K.nakyma(aurinko[0], aurinko[1], 60)[0];
    for (let i = 0; i < 46; i++) {
      const D = 1 / (0.18 + 0.7 * ((i + 0.5) / 46) ** 1.2);
      if (!K.nakyy(D)) continue;
      const [, y, k] = K.p3(0, 0, D), pak = Math.max(1.1, 1.8 * k);
      for (let j = 0; j < 5; j++) {
        const hs = hash(i * 7.1 + j * 3.3);
        let X = -3000 + 6000 * hash(i * 3.7 + j * 11.1) + vaihe * (30 + 30 * hs) * (j % 2 ? 1 : -0.6);
        X = ((X + 3000) % 6000 + 6000) % 6000 - 3000;
        const x = K.p3(X, 0, D)[0], l = (50 + 80 * hs) * k;
        c.fillStyle = j % 2 ? P.vesiTumma : P.vesiValo; c.fillRect(x - l / 2, y - pak / 2, l, pak);
      }
      const hw = (30 + 40 / D) * Math.min(k, 3) * 0.5, hs = hash(i * 13.3);
      c.fillStyle = P.hehku; c.fillRect(sx + (hs - 0.5) * 2 * hw - hw * 0.3, y - pak * 0.6, hw * 0.6, pak * 1.2);
    }
  });
  // vastaranta: metsä, jonka latvoja okra valo koskettaa
  K.taso(6, (c) => K.vaara(c, { x0: -2500, x1: 5000, y: yS(6) + 2, h: 60, siemen: 4, vari: P.harju, valoVari: P.metsaValo, valo: 2, alas: 2 }));
  K.taso(4.6, (c) => (c.beginPath(), c.rect(-9e3, -9e3, 3e4, 9e3 + yS(4.6) + 2), c.clip(), K.metsanreuna(c, { x0: -2500, x1: 5000, y: yS(4.6) + 2, h: 70, siemen: 9, vari: P.metsa, valoVari: P.metsaValo, valo: 2.5, tiheys: 1.3 })));
  K.taso(4.55, (c) => { c.fillStyle = 'rgba(40,50,60,0.25)'; c.fillRect(-2500, yS(4.6) + 2, 7500, 28); });

  // joutsenet (lammella ja ilmassa) omilla syvyyksillään
  const roiske = (c, x, y, k, u) => {   // siivenlyönti veteen: kaari pisaroita ja rengas
    const v = clamp(u / 1.2, 0, 1); if (v <= 0 || v >= 1) return;
    c.globalAlpha = 1 - v; c.fillStyle = P.roiske;
    for (let i = 0; i < 12; i++) { const a = Math.PI * (0.15 + 0.7 * hash(i * 3.1)), r = 160 * k * v * (0.5 + 0.5 * hash(i * 1.7)); c.beginPath(); c.ellipse(x + Math.cos(a) * r * (i % 2 ? 1 : -1), y - Math.sin(a) * r * (1 - v) * 1.2, 4 * k, 4 * k, 0, 0, 2 * Math.PI); c.fill(); }
    c.strokeStyle = P.roiske; c.lineWidth = Math.max(1, 3 * k); c.beginPath(); c.ellipse(x, y, 120 * k * v + 20 * k, (120 * k * v + 20 * k) * 0.12, 0, 0, 2 * Math.PI); c.stroke();
    c.globalAlpha = 1;
  };
  const FLAP = 0.8, FRAC = (v) => ((v % 1) + 1) % 1;                       // siivenlyönnin vaihe = yksi monotoninen integraali (kierrosta)
  const vaiheL = (L, tt) => V.siipi.paikka(tt) * FLAP + hash(L.siemen) * 3;
  const pisara = (c, x, y, k, a) => { c.globalAlpha = Math.max(0, 1 - a / 0.7) * 0.9; c.fillStyle = P.roiske; c.beginPath(); c.ellipse(x, y, 3.4 * k, 3.4 * k, 0, 0, 2 * Math.PI); c.fill(); c.globalAlpha = 1; };
  for (const L of V.linnut) {
    const q = lintu(L, t);
    K.maailma(q.D, (c) => {
      if (!K.nakyy(q.D)) return;
      const [x, y, k] = K.p3(q.X, q.Y, q.D), ks = (L.viimeinen ? 1.25 : 1.0) * k * (L.viimeinen ? 0.85 + 0.15 * (L.siemen % 3) : 1);
      if (y < -400 || x < -600 || x > 2600) return;
      const fl = vaiheL(L, t), yw = K.p3(q.X, 0, q.D)[1];
      // ei päällekkäisyyttä hahmon kanssa: lintu vaimenee (sukeltaa pois) kun sen kuva-ala osuisi hänen vartalonsa kohdalle
      const hv = K.nakyma(960 + hanenX(V, t), VR - PIT.Y, D_H), M = 80 * ks + 0.5 * HK * hv[2];
      const peite = y > hv[1] - HK * hv[2] - 60 ? smooth(M, 1.7 * M, Math.abs(x - hv[0])) : 1;
      if (peite < 0.02) return;
      c.save(); c.globalAlpha = peite;
      if (q.tila < 2) { c.fillStyle = P.vesiTumma; c.fillRect(x - 70 * ks, yw + 2 * ks, 140 * ks, 3 * ks); }
      // jalkojen roiskeet: jäävät veteen sinne, missä jalka osui (kulkevat hitaasti taakse, putoavat)
      if (q.tila >= 1 && q.u < 0.6) {
        const rate = Math.max((fl - vaiheL(L, t - 0.05)) / 0.05, 0.3), n1 = Math.floor(fl * 2);
        for (let j = n1; j > n1 - 3; j--) {
          const tj = t - (fl * 2 - j) / (2 * rate), a = t - tj, qj = lintu(L, tj);
          if (qj.u > 0.3 || a > 0.7) continue;
          const [xj, yj, kj] = K.p3(qj.X, 0, qj.D);
          for (let i = 0; i < 4; i++) { const hv = hash(L.siemen * 3.7 + j * 1.3 + i); pisara(c, xj - (20 + 50 * hv) * a * kj - 12 * i * kj, yj - Math.max(0, 110 * hv * a - 260 * a * a) * kj - 2 * kj, kj, a); }
        }
      }
      joutsen(c, x, y - q.lift * ks, ks, { kal: q.kal, e: q.e, siipi: fl, avaus: q.avaus, amp: q.amp, jalka: q.jalka, fl, nosta: q.nosta, lift: q.lift, agua: q.lift + q.Y * k / ks }, 1);
      if (L.viimeinen) { const [rx, ry] = K.p3(L.X + 260, 0, L.D); roiske(c, rx, ry, k * 2.4, t - L.tL); }
      c.restore();
    });
  }

  // ranta: ruohokaista ja pitkospuut
  K.maailma(1.1, (c) => {
    const a = K.p3(0, 0, 1.12)[1]; c.fillStyle = P.ruohoV; c.fillRect(-4000, a, 12000, 3000);
    const b = K.p3(0, 0, 1.05)[1]; c.fillStyle = P.ruoho; c.fillRect(-4000, b, 12000, 3000);
    const tw = tuuliK(0.5);
    c.strokeStyle = P.ruohoValo; c.lineWidth = 1.4;
    c.beginPath();
    for (let i = 0; i < 140; i++) { const X = -1400 + 5200 * hash(i * 2.3), D = 1.02 + 0.1 * hash(i * 5.1); if (!K.nakyy(D)) continue; const [x, y, k] = K.p3(X, 0, D), h = (14 + 16 * hash(i)) * k; c.moveTo(x, y); c.quadraticCurveTo(x, y - h * 0.6, x + tw * h * 0.5, y - h); }
    c.stroke();
  });
  K.maailma(PIT.D + 0.01, (c) => {
    const d0 = PIT.D - 0.025, d1 = PIT.D + 0.025;
    for (let i = -8; i < 26; i++) {
      const Xa = i * 190, Xb = Xa + 175;
      if (Xa > X2 + 150) break;
      const p = (X, Y, D) => K.p3(X, Y, D);
      const A1 = p(Xa, PIT.Y, d0), B1 = p(Xb, PIT.Y, d0), B2 = p(Xb, PIT.Y, d1), A2 = p(Xa, PIT.Y, d1), A3 = p(Xa, PIT.Y - 8, d0), B3 = p(Xb, PIT.Y - 8, d0);
      c.fillStyle = P.kylki; c.beginPath(); c.moveTo(A1[0], A1[1]); c.lineTo(B1[0], B1[1]); c.lineTo(B3[0], B3[1]); c.lineTo(A3[0], A3[1]); c.fill();
      c.fillStyle = P.kansi; c.beginPath(); c.moveTo(A1[0], A1[1]); c.lineTo(B1[0], B1[1]); c.lineTo(B2[0], B2[1]); c.lineTo(A2[0], A2[1]); c.fill();
      const m = p((Xa + Xb) / 2, PIT.Y, PIT.D); c.strokeStyle = P.kansiV; c.lineWidth = Math.max(0.8, 1.2 * m[2]); c.beginPath(); c.moveTo(A1[0], (A1[1] + A2[1]) / 2); c.lineTo(B1[0], (B1[1] + B2[1]) / 2); c.stroke();
    }
  });

  // Kullervo
  K.taso(D_H, (c) => {
    const X = hanenX(V, t), x = 960 + X, y = VR - PIT.Y;
    const juoksu = smooth(V.tAcc, V.tAcc + 1.2, t) * (1 - smooth(V.tStop - 0.3, V.tStop + 0.7, t));
    const seis = smooth(V.tStop - 0.3, V.tStop + 1.0, t);
    const sykli = (X - X0) / (ASKEL * (1 + 0.7 * juoksu));
    const tp = TOIMINNOT.tasapaino(1, {});
    let asento = kavely(sykli);
    asento = { ...asento, vE: lerp3(asento.vE, tp.vE, juoksu), vT: lerp3(asento.vT, tp.vT, juoksu), kE: lerp(asento.kE, 4, juoksu), kT: lerp(asento.kT, 4, juoksu), s1: asento.s1 + 6 * juoksu, paa: asento.paa - 12 * juoksu,
      ilme: { luomiAukko: 0.6, katseY: -0.4 * juoksu, suuAukko: 0.25 * juoksu, kulmaSisa: 0.3, suuKaari: 0.1 * juoksu } };
    if (seis > 0) {
      const yl = smooth(V.f24.alku - 1.0, V.f24.alku, t);
      const lev = { ...ASENNOT.leveasti, vE: tp.vE, vT: tp.vT, kE: 4, kT: 4, paa: -9 - 26 * yl, kaula: -2 - 10 * yl, ilme: { kulmaSisa: 0.45, luomiAukko: 0.72, katseY: -0.8 * yl, suuAukko: 0.12, kulmaKurtistus: 0.1 } };
      asento = sekoitaAsento(asento, lev, seis);
    }
    const w = (d) => -(0.25 + 0.6 * V.tuuliH(t - d));
    K.hahmo(c, { x, y, korkeus: HK, suunta: 1, asento, tuuli: w(0), tuuliHelma: w(0.55), tuuliTukka: w(0.2), varjoAlfa: 0.45 });
  });

  // etuala: kaislat (tumma kehysmassa alakulmissa)
  K.taso(0.5, (c) => {
    K.kaislat(c, { x0: -600, x1: 300, y: 1180, h: 380, n: 36, siemen: 5, taipuma: tuuliK(0.3), vari: P.kaisla });
    K.kaislat(c, { x0: 2700, x1: 4200, y: 1180, h: 360, n: 40, siemen: 9, taipuma: tuuliK(0.35), vari: P.kaisla });
  });
  K.taso(0.36, (c) => K.kaislat(c, { x0: 1500, x1: 2200, y: 1200, h: 330, n: 22, siemen: 3, taipuma: tuuliK(0.2), vari: P.kaisla2, paksuus: 1.3 }));
}
const lerp3 = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));

const kortti = teeKortti({
  id: 'k12', otsikko: 'Joutsenet lähtevät', paletti: P,
  valo: { kohti: [-0.88, -0.32], vari: '#E6CFA0', varjo: '#323A46', heitto: [0.6, 0.1], reuna: 0.55, savy: 0.15 },
  horisontti: HOR, vesiraja: VR,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
