// k08 "Kaamos" – postikortti 8 (teema 6: mitä hänelle tehdään). Kirjasto: visual/kortti.js + kohtaukset/tunturi.js.
// Sama laki kuin K07. Alussa (wow 1) aurinko putoaa tunturin taakse ja kaamoksen sininen laskee taivaalta alas rintamana.
// Puuskat lyövät häntä, kukin eri vastaanottajaan; tyvenissä hän kuuntelee; olan yli katse sinne, missä aurinko oli;
// hän lähtee alas pimeään ja pysähtyy metsänrajaan.
// Käyttö: visual/index.html?kohtaus=k08
//
// ANKKURITAULUKKO (CLAUDE.md 1)
//   näkyvä asia / liike                          | cue / kanava                          | aikavakio
//   kortti reunuksineen (K07:n paikka)           | pudotus_002 .. subito_f_006           | –
//   aurinko putoaa tunturin taakse (kiihtyen)    | pudotus_002                           | 0.45 s
//   kaamoksen sininen rintama ylhäältä alas      | pudotus_002 -> subito_f_006           | smoothstep ankkurien välissä
//   tähdet syttyvät rintaman takana, tuike       | rintama; kirkas (S.pehmea)            | –
//   kamera sisään (reunus häipyy)                | subito_f_006                          | 2.2 s
//   puuska 1: takin helma repeää                 | subito_f_006                          | ennakoi 0.12 / 1.0 s (gauss)
//   puuska 2: tukka lyö eteen (toinen suunta)    | subito_f_007                          | sama
//   puuska 3: lumijuova irtoaa kivestä           | subito_f_008                          | 1.8 s lento
//   tyven 1-4: tuuli laantuu, hän kuuntelee       | subito_p_002 / _003 / _004 / _005      | S.isku nousu 0.3, lasku 1.6
//   puuska 4: vaivaiskoivu taipuu, lehdet irti   | subito_f_009                          | 1.5 s lento
//   puuska 5: askel horjahtaa (kallistuu taakse) | subito_f_010                          | ennakoi 0.12 / 1.2 s
//   puuska 6: ruskanlehdet pyörteenä etualalla   | subito_f_011                          | 2.2 s
//   lähikuva: katse olan yli auringon suuntaan   | subito_p_004 .. aksentti_A_025         | 1.2 s kääntö
//   lähtee alas, kamera vetäytyy taakse ja ylös   | aksentti_A_025 -> fermaatti_012.alku   | smoothstep
//   pysähtyy metsänrajaan                        | fermaatti_012                         | 0.5 s
//   perustuuli: tukka, helma, puut, pensaat      | orkesteri_aanekkyys (S.pehmea, voima)  | viive helma 0.55, tukka 0.2 s
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT, kavely, sekoitaAsento } from '../keho.js';
import { ILMEET } from '../hahmo.js';
import { maisema, hahmoX, pensas, kivi, lakiY, LAKI, ruutuLeike, ruudussa, PAL_RUSKA, PAL_KAAMOS as P } from './tunturi.js';

const PUTOAA = 0.45, KAANTO = 1.2, PYSAHDYS = 0.5;
const HAHMO_H = 220, ASKEL = 190, X0 = LAKI.x + 10, X1 = 1600;
const PUUSKA = { ennen: 0.12, jalkeen: 1.0, muoto: 'gauss' };
const SUUNTA = [-1, 1, 1, -1, -1, -1];   // puuskan tulosuunta: -1 oikealta vasemmalle, +1 vasemmalta oikealle
// asennon vaste puuskaan (inertia tulee ennakoi-pulssista): s1, s2, paa, kaula (astetta), vE (lähikäden heilahdus)
const VASTE = [{ s1: -7, s2: -4, paa: -3, kaula: -3, vE: 16 }, { s1: 5, s2: 3, paa: 12, kaula: 8, vE: -12 }, { s1: 4, s2: 2, paa: -6, kaula: -2, vE: 8 },
  { s1: -3, s2: -2, paa: 7, kaula: 5, vE: -8 }, { s1: -10, s2: -6, paa: 6, kaula: 4, vE: 22 }, { s1: -6, s2: -8, paa: -9, kaula: -5, vE: 14 }];
const CX0 = 960, CY0 = 540;
const KIVI = { x: 1050, r: 20 }, KOIVU = { x: 1430, D: 0.95 };

function valmistele(S) {
  const tP = S.cue('pudotus_002').t;
  const f = ['subito_f_006', 'subito_f_007', 'subito_f_008', 'subito_f_009', 'subito_f_010', 'subito_f_011'].map((id) => S.cue(id).t);
  const p = ['subito_p_002', 'subito_p_003', 'subito_p_004', 'subito_p_005'].map((id) => S.cue(id).t);
  const tA25 = S.cue('aksentti_A_025').t, tF12 = S.cue('fermaatti_012').alku, tLoppu = S.cue('cresc_kaari_004').alku;
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const tuuliH = S.pehmea('orkesteri_aanekkyys', 0.3, 1.2);
  const tuuliV = S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 });
  const tuike = S.pehmea('kirkas', 0.1, 0.8);
  return { tP, f, p, tA25, tF12, tLoppu, tuuliH, tuuliV, tuike };
}
const puuska = (S, V, i, t) => S.ennakoi([V.f[i]], t, PUUSKA);
const tyven = (S, V, t) => S.isku(V.p, t, { nousu: 0.3, lasku: 1.6, amp: null });

function hahmo(t, V) {
  const e = smooth(V.tA25, V.tF12 + PYSAHDYS, t);
  const x = lerp(X0, X1, e);
  return { x, y: lakiY(x), v: (x - X0) / ASKEL, kW: smooth(V.tA25, V.tA25 + 0.5, t) * (1 - smooth(V.tF12 - 0.3, V.tF12 + PYSAHDYS, t)) };
}

function kamera(t, S, V) {
  const h = hahmo(t, V);
  const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
  const kehys = 0;   // ei korttikehystä: jatkuu suoraan K07:n loppukuvasta
  const P0 = [1000, 595], P1 = [X0 + 40, LAKI.y - HAHMO_H * 0.5], P2 = [X0 + 20, LAKI.y - HAHMO_H * 0.55];
  const P3 = [X0 - 4, LAKI.y - HAHMO_H * 0.83], P4 = [1330, 575];
  let e = smooth(V.f[0], V.f[1], t);
  let zoom = lz(1.75, 3.2, e), x = lerp(P0[0], P1[0], e), y = lerp(P0[1], P1[1], e);
  if (t > V.f[1]) { e = smooth(V.f[1], V.p[2], t); zoom = lz(3.2, 3.8, e); x = lerp(P1[0], P2[0], e); y = lerp(P1[1], P2[1], e); }
  if (t > V.p[2]) { e = smooth(V.p[2], V.p[2] + KAANTO * 1.5, t); zoom = lz(3.8, 9.5, e); x = lerp(P2[0], P3[0], e); y = lerp(P2[1], P3[1], e); }
  if (t > V.tA25) { e = smooth(V.tA25, V.tF12, t); zoom = lz(9.5, 1.3, e); x = lerp(P3[0], P4[0], e); y = lerp(P3[1], P4[1], e); }
  if (t > V.tF12) zoom = 1.3 * (1 - 0.04 * smooth(V.tF12, V.tLoppu, t));
  return { x, y, zoom, kehys };
}

function piirra(K, t, S, V) {
  const calm = tyven(S, V, t);
  const w0 = (0.3 + 0.55 * V.tuuliH(t)) * (1 - 0.75 * calm);
  const g = [0, 1, 2, 3, 4, 5].map((i) => puuska(S, V, i, t));
  const tuuliK = (viive) => clamp(-0.25 - 1.0 * V.tuuliV.paikka(t - viive), -1, 1) * (1 - 0.7 * calm) - 0.9 * g[3] * 0;
  const rintama = lerp(-60, 1140, smooth(V.tP, V.f[0], t));    // ruudun y
  const siirtyma = t < V.f[0] + 0.05;
  const tahdet = clamp(0.6 + 0.4 * V.tuike(t), 0, 1);

  // taivas ja maa: kaamos rintaman yläpuolella; ruskan ilta (K07:n loppu) sen alapuolella siirtymän ajan
  const yla = siirtyma ? (c, D) => ruutuLeike(c, K, D, (cc) => cc.rect(-600, -600, 3200, rintama + 600)) : null;
  maisema(K, t, P, { tahdet, tuike: V.tuike(t), tuuli: tuuliK(0.6), leike: yla,
    laki: (c, KK) => {
      // lumijuova kivestä (puuska 3): lumilakki kiven päällä, irtoaa ja lentää oikealle ylös
      const yk = lakiY(KIVI.x) + 6, u = t - V.f[2];
      if (u < 0.05) { c.fillStyle = P.lumijuova; c.beginPath(); c.ellipse(KIVI.x - 2, yk - KIVI.r * 0.95, KIVI.r * 1.1, KIVI.r * 0.3, 0, 0, 2 * Math.PI); c.fill(); }
      if (u > -0.12 && u < 1.8) {
        c.fillStyle = P.lumijuova;
        for (let i = 0; i < 34; i++) {
          const hv = hash(i * 3.1), uu = clamp(u * (0.7 + 0.6 * hv) - 0.05 * hash(i * 7.7), 0, 2);
          const x = KIVI.x - KIVI.r + 2 * KIVI.r * hash(i * 5.3) + 260 * uu * (0.6 + hv) - 60 * uu * uu;
          const y = yk - KIVI.r + 4 * Math.sin(i) - 70 * uu * (0.4 + hash(i * 2.2)) + 30 * uu * uu;
          c.globalAlpha = clamp(1 - uu / 1.6, 0, 1) * smooth(-0.12, 0, u); c.beginPath(); c.ellipse(x, y, 3 + 5 * uu, 1.5, -0.3, 0, 2 * Math.PI); c.fill();
        }
        c.globalAlpha = 1;
      }
    },
    etu: (c, KK) => {
      // ruskanlehdet pyörteenä (puuska 6)
      const u = t - V.f[5];
      if (u > -0.1 && u < 2.2) {
        for (let i = 0; i < 26; i++) {
          const hv = hash(i * 4.3), uu = clamp(u - 0.15 * hv, 0, 2.2);
          const x = 900 + 900 * hash(i * 1.9) - 520 * uu * (0.6 + hv), y = 1060 - 240 * uu * (0.5 + hash(i * 6.1)) + 50 * Math.sin(5 * uu + i);
          c.save(); c.translate(x, y); c.rotate(6 * uu + i); c.globalAlpha = clamp(1.6 - uu * 0.7, 0, 1) * smooth(-0.1, 0.05, u);
          c.fillStyle = i % 2 ? P.pensasV : P.pensas; c.beginPath(); c.ellipse(0, 0, 9, 4, 0, 0, 2 * Math.PI); c.fill(); c.restore();
        }
      }
    },
  });
  if (siirtyma) {
    const ala = (c, D) => ruutuLeike(c, K, D, (cc) => cc.rect(-600, rintama, 3200, 2400));
    const uS = clamp((t - V.tP) / PUTOAA, 0, 1);
    maisema(K, t, PAL_RUSKA, { aurinko: { x: 430, y: 592 + 140 * uS * uS, r: 46 }, leike: ala, tuuli: tuuliK(0.6) });
    // rintaman reuna: ohut kalpea viiva
    K.taso(0.32, (c) => ruudussa(c, K, 0.32, (cc) => { cc.fillStyle = 'rgba(200,210,236,0.55)'; cc.fillRect(-600, rintama - 2, 3200, 3); }));
  }

  // vaivaiskoivu hänen vieressään (puuska 4)
  K.taso(KOIVU.D, (c, KK) => {
    const u = t - V.f[3];
    pensas(c, KK, { x: KOIVU.x, y: lakiY(KOIVU.x) + 14, w: 110, h: 46, siemen: 5, taipuma: clamp(tuuliK(0.3) - 1.1 * g[3], -1.2, 1), vari: P.pensas, valoVari: P.pensasV, oksa: P.oksa, irti: 0.5 * smooth(V.f[3] - 0.05, V.f[3] + 0.3, t) });
    if (u > -0.05 && u < 1.6) for (let i = 0; i < 12; i++) {
      const uu = clamp(u - 0.05 * hash(i), 0, 1.6), x = KOIVU.x - 20 + 40 * hash(i * 2.7) - 420 * uu * (0.6 + hash(i * 3.3)), y = lakiY(KOIVU.x) - 20 - 120 * uu * hash(i * 5.1) + 20 * Math.sin(6 * uu + i);
      c.globalAlpha = clamp(1.4 - uu, 0, 1); c.fillStyle = P.pensasV; c.beginPath(); c.ellipse(x, y, 7, 3.5, uu * 5 + i, 0, 2 * Math.PI); c.fill(); c.globalAlpha = 1;
    }
  });

  // Kullervo
  K.taso(1, (c, KK) => {
    const h = hahmo(t, V);
    // K07:n loppuasennosta (leveasti) tuulessa-asentoon heti pudotus_002:sta; käännös katse poispäin kadonneesta auringosta
    let a = sekoitaAsento({ ...ASENNOT.leveasti }, { ...ASENNOT.tuulessa }, smooth(V.tP, V.tP + 1.0, t));
    for (let i = 0; i < 6; i++) { const w = VASTE[i], e = 1.6 * g[i]; a.s1 += w.s1 * e; a.s2 += w.s2 * e; a.paa += w.paa * e; a.kaula += w.kaula * e; a.vE = [a.vE[0] + w.vE * e, a.vE[1], a.vE[2]]; }
    // horjahdus (puuska 5): paino taakse, ylävartalo kallistuu
    a.lx -= 0.35 * g[4];
    // tyven: kuuntelee (pää kallistuu, katse ylös)
    a.kallistus = (a.kallistus || 0) + 7 * calm; a.paa -= 5 * calm;
    // katse olan yli: pää kääntyy sinne, missä aurinko oli (vasemmalle taakse)
    const look = smooth(V.p[2], V.p[2] + KAANTO, t) * (1 - smooth(V.tA25 - 0.2, V.tA25 + 0.6, t));
    a.kaanto = lerp(a.kaanto, -0.38, look);
    a.ilme = sekoitaIlme(ILMEET.lepo, { ...ILMEET.orpo, katseX: -0.9, katseY: 0.05, nyokkays: 0.1 }, Math.max(look, 0.4 * calm));
    if (h.kW > 0.001) a = sekoitaAsento(a, kavely(h.v), h.kW);
    const w = (d) => w0 * (0.8 + 0.4 * Math.sin(0)) ;
    const kaanto = smooth(V.tP + 0.9, V.tP + 1.5, t), sx = Math.cos(Math.PI * kaanto);   // litteä käännös (kutistus ja peilaus)
    c.save(); c.translate(h.x, 0); c.scale(Math.max(Math.abs(sx), 0.04), 1); c.translate(-h.x, 0);
    hahmoX(c, KK, { x: h.x, y: h.y, korkeus: HAHMO_H, suunta: sx > 0 ? -1 : 1, asento: a,
      tuuli: w(0), tuuliHelma: clamp(w(0) + 0.9 * g[0] + 0.3 * g[4], -1, 1), tuuliTukka: clamp(w(0) - 1.4 * g[1], -1, 1), varjoAlfa: 0.35 });
    c.restore();
  });

  // puuskat: jokainen on lumi-/varpujuovien rintama, joka pyyhkäisee kuvan poikki ja osuu omaan vastaanottajaansa (ruudun koordinaateissa)
  const kam = kamera(t, S, V), hh = hahmo(t, V);
  const pr = (wx, wy) => [CX0 + (wx - kam.x) * kam.zoom, CY0 + (wy - kam.y) * kam.zoom];
  const vast = [pr(hh.x, hh.y - 0.4 * HAHMO_H), pr(hh.x, hh.y - 0.92 * HAHMO_H), pr(KIVI.x, lakiY(KIVI.x) - 15), pr(KOIVU.x, lakiY(KOIVU.x) - 25), pr(hh.x, hh.y - 0.62 * HAHMO_H), pr(hh.x, hh.y - 0.12 * HAHMO_H)];
  K.taso(0.9, (c) => ruudussa(c, K, 0.9, (cc) => {
    cc.strokeStyle = P.lumijuova; cc.lineCap = 'round';
    for (let i = 0; i < 6; i++) {
      const u = t - V.f[i];
      if (u < -0.55 || u > 0.9) continue;
      const d = SUUNTA[i], [vx, vy] = vast[i];
      for (let j = 0; j < 44; j++) {
        const a = hash(i * 13 + j * 1.7), b = hash(i * 7 + j * 3.1), uu = u + 0.12 * a - 0.04;
        const x = vx + d * (-d * 0) + d * 2200 * uu * (0.85 + 0.3 * b) - d * 120 * (a - 0.5), y = vy + (b - 0.5) * 260 + 30 * Math.sin(5 * uu + j);
        const l = 90 + 260 * a;
        cc.globalAlpha = 0.85 * Math.sin(Math.PI * clamp((uu + 0.5) / 1.1, 0, 1)) * (0.4 + 0.6 * b); cc.lineWidth = 2 + 3 * b;
        cc.beginPath(); cc.moveTo(x, y); cc.lineTo(x - d * l, y + 6 * (a - 0.5)); cc.stroke();
      }
      cc.globalAlpha = 1;
    }
  }));
}

function sekoitaIlme(a, b, k) { const o = {}; for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) o[key] = lerp(a[key] ?? 0, b[key] ?? 0, k); return o; }

const kortti = teeKortti({
  id: 'k08', otsikko: 'Kaamos', paletti: P,
  valo: { kohti: [-0.95, -0.22], vari: '#B4BEDD', varjo: '#0D1126', heitto: [0.55, 0.08], reuna: 0.45, savy: 0.38 },
  horisontti: 640, vesiraja: 760,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
