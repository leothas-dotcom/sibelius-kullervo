// k14 "Saimaa · joulukuu" – postikortti 14 (paluu, teema 0). K01:n järvi täsmälleen samasta kohdasta ja samalla
// kamerareitillä (rakentaja teeJarviKortti k01.js:stä), nyt joulukuussa: musta vesi, ensilumi rannoilla, riite reunoilla.
// Kova leikkaus K13:sta. Laiturin päässä hän jo seisoo: selkä, lopussa profiili.
// Käyttö: visual/index.html?kohtaus=k14
//
// ANKKURITAULUKKO (CLAUDE.md 1)
//   näkyvä asia / liike                          | cue / kanava                                   | aikavakio
//   kortti reunuksineen (kova leikkaus)           | subito_f_020 (kohtauksen alku)                 | –
//   lumipöllähdys katajasta etualan kalliolla     | aksentti_A_041                                 | nousu 0.15 s, kesto 1.6 s
//   reunus pois, kamera sisään (K01:n reitti)     | aksentti_A_041 -> t11                           | häivytys 3.0 s; eteneminen = integroitu
//                                                 |                                                |   orkesteri_aanekkyys (kuten K01), smoothstep
//   musta maininki 1                              | cresc_aalto_038.alku -> .loppu                 | matka = paisutuksen kesto
//   musta maininki 2                              | cresc_aalto_039.alku -> .loppu                 | matka = paisutuksen kesto
//   riite halkeaa rannasta selälle                | aksentti_A_042                                 | halkeama etenee 0.5 s
//   veden viivat, kaislat, männyt                 | orkesteri_aanekkyys (kuten K01)                | (k01)
//   lumisade (hiutaleiden kulku)                  | integroitu orkesteri_aanekkyys (S.voima massa 2 kitka 2) | –
//   hän laiturin päässä selin                     | koko kohtaus                                    | –
//   pää kääntyy: profiili                         | korkea_askel_045 (puupuhaltimet = hän)         | ristikkäin 0.5 s
//   takki ja tukka tuulessa                       | orkesteri_aanekkyys (S.pehmea 0.3 / 1.2)       | viive helma 0.55, tukka 0.2 s
import { clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT } from '../keho.js';
import { teeJarviKortti, HAHMO, LAITURI, VR } from './k01.js';

// paletti: valkoinen, harmaa, musta vesi, sinertävä riite, tumma havu (tukka ainoa keltainen)
const TALVI = {
  tausta: '#0E1216',
  taivas: ['#B9C2C8', '#D6DBDC', '#ECEBE4'], aurinko: '#FBF8EE', kehat: ['#EEEDE6', '#E2E4DF'],
  pilvi: '#E9EBE7', pilviV: '#AEB7BD',
  kauko: '#5D6A75', kaukoV: '#E8ECEC', saari2: '#3A444E', saari: '#1B2127', saariValo: '#F2F4F2', manty: '#14191E',
  vesi: ['#454D55', '#262C32', '#181D22', '#121619', '#0D1013'], vesiValo: 'rgba(220,228,232,0.4)', vesiTumma: 'rgba(0,0,0,0.4)',
  heij: 'rgba(0,0,0,0.3)', harja: '#A3AEB5', harjaV: 'rgba(0,0,0,0.55)',
  kallio: '#262C33', kallioValo: '#F2F4F2', kataja: '#161C21',
  kansi: '#E8ECEB', kansiV: '#A9B3B9', kylki: '#242A30', tolppa: '#1A1F24', rako: '#B7C0C5',
  kaisla: '#22272B', kaisla2: '#6E6C60',
  riite: '#87939C', riiteV: '#6C7882', riiteValo: '#D3DBDF', lumi: '#F4F6F5', halkeama: '#07090B',
};
const POLLAHDYS = { nousu: 0.15, kesto: 1.6 };
const HALKEAMA = { kesto: 0.5 };
const KAANTO = { kesto: 0.5 };

// riitteen ulkoreuna syvyytenä (X = sivusuunta viitetason px)
const riiteReuna = (X) => 0.6 + 0.07 * Math.sin(X * 0.0031 + 1.3) + 0.03 * Math.sin(X * 0.011) + 0.32 * smooth(-500, 260, X);

function kansiLeike(c, K) {
  const [[Xa, Da], [Xb, Db]] = LAITURI.keski, pts = [];
  for (const sx of [1, -1]) for (let i = 0; i <= 12; i++) {
    const v = sx > 0 ? i / 12 : 1 - i / 12, D = lerp(Da, Db, v);
    if (!K.nakyy(D)) continue;
    pts.push(K.tasolle(K.p3(lerp(Xa, Xb, v) + sx * LAITURI.leveys / 2, LAITURI.korkeus, D), HAHMO.D));
  }
  pts.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])));
  c.closePath();
}

const kortti = teeJarviKortti({
  id: 'k14', otsikko: 'Saimaa · joulukuu', P: TALVI, talvi: true,
  valo: { kohti: [-0.6, -0.3], vari: '#F4F1E8', varjo: '#1E2A36', heitto: [0.5, 0.18], reuna: 0.45, savy: 0.14 },
  ajat(S) {
    const a41 = S.cue('aksentti_A_041'), c38 = S.cue('cresc_aalto_038'), c39 = S.cue('cresc_aalto_039');
    return {
      tIn: a41.t, tLoppu: S.aikaAnkkurista('t11'), a41, a42: S.cue('aksentti_A_042'), tKaanto: S.cue('korkea_askel_045').t,
      mainingit: [{ t0: c38.alku, T: c38.loppu - c38.alku, amp: 1 }, { t0: c39.alku, T: c39.loppu - c39.alku, amp: 1 }],
      tuuliH: S.pehmea('orkesteri_aanekkyys', 0.3, 1.2),
    };
  },
  // riite rannan ja laiturin ympärillä + halkeama (aksentti_A_042)
  vesiLisa(c, K, t, S, V) {
    const P = TALVI, pts = [], X0 = -2600, X1 = 300;
    const Dl = Math.max(0.2, K.s + 0.03);
    for (let X = X0; X <= X1; X += 40) pts.push(K.p3(X, 0, riiteReuna(X)));
    for (let X = X1; X >= X0; X -= 200) pts.push(K.p3(X, 0, Dl));
    c.fillStyle = P.riite; c.beginPath(); pts.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.closePath(); c.fill();
    // ulkoreunan vaalea huuruinen reuna ja muutama tuulen viiru riitteessä
    c.strokeStyle = P.riiteValo; c.lineWidth = 2; c.beginPath();
    for (let X = X0, i = 0; X <= X1; X += 40, i++) { const q = K.p3(X, 0, riiteReuna(X)); i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]); }
    c.stroke();
    c.fillStyle = P.riiteV;
    for (let i = 0; i < 26; i++) {
      const D = lerp(0.3, 0.9, hash(i * 3.3)), X = lerp(-2200, 100, hash(i * 7.1));
      if (!K.nakyy(D) || D > riiteReuna(X) - 0.05) continue;
      const [x, y, k] = K.p3(X, 0, D); c.fillRect(x, y, (60 + 120 * hash(i * 1.7)) * k, Math.max(1, 1.5 * k));
    }
    // halkeama: rannasta selälle, etenee aksentti_A_042:sta
    const u = smooth(V.a42.t, V.a42.t + HALKEAMA.kesto, t);
    if (u > 0) {
      const n = 22, lista = [];
      for (let i = 0; i <= n; i++) {
        const v = i / n, X = lerp(-950, -60, v) + 40 * (hash(i * 5.3) - 0.5) * (i > 0 && i < n ? 1 : 0);
        const D = lerp(0.32, riiteReuna(-60), v);
        if (v > u) break;
        if (K.nakyy(D)) lista.push(K.p3(X, 0, D));
      }
      if (lista.length > 1) {
        c.lineJoin = 'round';
        c.strokeStyle = P.riiteValo; c.lineWidth = 5; c.beginPath(); lista.forEach((q, i) => (i ? c.lineTo(q[0], q[1] - 1.5) : c.moveTo(q[0], q[1] - 1.5))); c.stroke();
        c.strokeStyle = P.halkeama; c.lineWidth = 2.6; c.beginPath(); lista.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.stroke();
      }
    }
  },
  // lumi kalliolla ja katajissa; pöllähdys (aksentti_A_041)
  kallioLisa(c, K, t, S, V, { yS, f }) {
    const P = TALVI, yb = yS(0.6) + 30;
    c.fillStyle = P.lumi; c.beginPath(); c.moveTo(-300, yb - 120 * f(-300) + 2);
    for (let x = -300; x <= 800; x += 12) c.lineTo(x, yb - 120 * f(x) - 3);
    for (let x = 800; x >= -300; x -= 12) c.lineTo(x, yb - 120 * f(x) + 9 + 5 * Math.sin(x * 0.05));
    c.closePath(); c.fill();
    const u = t - V.a41.t;
    if (u > 0 && u < POLLAHDYS.kesto) {
      const v = u / POLLAHDYS.kesto, a = smooth(0, POLLAHDYS.nousu / POLLAHDYS.kesto, v) * (1 - smooth(0.4, 1, v));
      const x0 = 140, y0 = yb - 120 * f(140) - 95;
      c.fillStyle = P.lumi; c.globalAlpha = a;
      for (let i = 0; i < 40; i++) {
        const hx = hash(i * 2.3), hy = hash(i * 4.1), r = 2 + 4 * hash(i * 6.7);
        const x = x0 + (hx - 0.3) * 160 * Math.sqrt(v) + 60 * v, y = y0 + (hy - 0.5) * 60 * Math.sqrt(v) + 70 * v * v;
        c.beginPath(); c.ellipse(x, y, r * (1 + v), r * (1 + v), 0, 0, 6.2832); c.fill();
      }
      c.globalAlpha = 1;
    }
  },
  lisaTaka(K, t, S, V, { lumiT }) {
    K.taso(2.6, (c) => K.lumi(c, { t: lumiT, n: 160, siemen: 5, tuuli: 0.5, nopeus: 70, koko: 1.6, vari: TALVI.lumi, x0: -300, x1: 2300, y0: -100, y1: 1150 }));
  },
  lisaEtu(K, t, S, V, { lumiT }) {
    K.taso(0.75, (c) => K.lumi(c, { t: lumiT, n: 50, siemen: 9, tuuli: 0.5, nopeus: 130, koko: 3.2, vari: TALVI.lumi, x0: -300, x1: 2300, y0: -100, y1: 1150 }));
  },
  // hän laiturin päässä selin; korkea_askel_045: pää kääntyy profiiliin (lyhyt ristikkäisvaihto)
  hahmo(K, t, S, V) {
    K.taso(HAHMO.D, (c) => {
      const x = 960 + HAHMO.X, y = VR - LAITURI.korkeus;
      const w = (d) => 0.3 + 0.6 * V.tuuliH(t - d);
      const k = smooth(V.tKaanto, V.tKaanto + KAANTO.kesto, t);
      const yht = { x, y, korkeus: HAHMO.korkeus, suunta: -1, tuuli: w(0), tuuliHelma: w(0.55), tuuliTukka: w(0.2), varjoLeike: kansiLeike, varjoAlfa: 0.4 };
      if (k < 1) { c.save(); c.globalAlpha = 1 - k; K.hahmo(c, { ...yht, asento: { ...ASENNOT.selin, talvi: 1 } }); c.restore(); }
      if (k > 0) { c.save(); c.globalAlpha = k; K.hahmo(c, { ...yht, asento: { ...ASENNOT.tuulessa, kaanto: 0.72, ilme: 'tyhja', talvi: 1, kE: 1, kT: 0.6 } }); c.restore(); }
    });
  },
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
