// k15 "Laituri · joulukuu" – postikortti 15 (pääteeman kertaus, teema 8). K02:n sommitelma ja kamerareitti (k02.js kopioituna),
// talvena: laituri lumessa, vene kumollaan lumen alla, polkupyörä hangessa, lumipyry, kova kylmä valo. Sama muotokuva, kovempi.
// Käyttö: visual/index.html?kohtaus=k15
//
// ANKKURITAULUKKO (CLAUDE.md 1)
//   näkyvä asia / liike                      | cue / kanava                                        | aikavakio
//   kortti reunuksineen, sitten sisään       | t11 (alku) + pito                                   | pito 1.5 s, häivytys 2.2 s
//   kamera laituria pitkin -> 45 %           | t11+pito .. paateema_hyppy_4.loppu (1c alku)        | eteneminen = integroitu orkesteri_aanekkyys
//   kamera pysyy 1c:ssä (hidas lähestyminen) | 1c alku .. tasanne_023.loppu (1c pidempi kuin K02)  |   (S.voima massa 3, kitka 1.5, pohja 0.3)
//   kamera -> puolikuva kasvoista            | tasanne_023.loppu .. cresc_aalto_041.alku           |   normitettu ankkurien väliin, smoothstep
//   puolikuva, hidas ajo                     | cresc_aalto_041.alku ->                             | +6 % zoom / sama matka kuin edellinen väli
//   ele 1a paino (nyrkit, leuka lukossa)     | paateema_alkuaihe_4                                 | sisään 0.25+0.8 s, ulos 0.3+0.5 s
//   ele 1b nousu                             | paateema_hyppy_4.alku .. .loppu                     | sisään 0.3+0.7 s
//   ele 1c lasku (pidempi)                   | paateema_hyppy_4.loppu .. tasanne_023.loppu         | sisään 0.25+0.8 s, ulos +0.3..+2.5 s
//   pyry lyö häntä vasten: lumirintama vaakaan| aksentti_A_043                                      | rintama ylittää hänet 1.3 s; tuulen lisä ennakoi 0.15/1.5 s
//   hän nojaa tuuleen                        | tasanne_ff_003                                      | sisään 1.0 s, ulos 2.0 s
//   jää paukkuu laiturin alla (halkeama)     | aksentti_A_044                                      | halkeama etenee 0.35 s, pöly 1.2 s
//   pyry sulkee vastarannan                  | aksentti_A_045                                      | verho nousee 2.5 s
//   lumipyry (hiutaleiden kulku ja nopeus)   | integroitu orkesteri_aanekkyys (S.voima massa 2 kitka 1.5) | –
//   lumiviirut jäällä                        | orkesteri_aanekkyys voimana / tasona                 | S.voima massa 1.5 kitka 1 / S.pehmea 0.6, 2.5
//   tuuli hahmossa (helma, tukka, huivi)     | orkesteri_aanekkyys                                 | S.pehmea 0.3 / 1.2; viive helma 0.55, tukka 0.2 s
//   kaislat, koivun oksat                    | orkesteri_aanekkyys (-0.5) voimana, jousi            | S.voima massa 2, kitka 1.5, jousi 1
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT, piirraPyora } from '../keho.js';

const PITO = 1.5, HAIVYTYS = 2.2;
const HOR = 560, VR = 720;
const HAHMO = { X: 220, D: 1, korkeus: 240 };
const LAITURI = { korkeus: 40, leveys: 150, keski: [[236, 1.07], [-10, 0.32], [-70, 0.16]] };
const ZOOM = { c1: 0.45, puoli: 7.0 };
const PUUSKA = { kesto: 1.3, D: 0.97 };
const HALKEAMA = { kesto: 0.35, poly: 1.2 };
const VERHO = { nousu: 2.5, pohja: 0.22, taysi: 0.78 };
const NOJA = { sisaan: 1.0, ulos: 2.0 };

const P = {   // paletti: lumivalkoinen, jäänharmaa, teräksensininen varjo, musta havu, kuivan kaislan khaki
  tausta: '#0F1317',
  taivas: ['#C3CBD0', '#D9DEDF', '#EDEDE7'], aurinko: '#FFFDF6', kehat: ['#F1F1EC', '#E5E8E5'],
  pilvi: '#E6E9E7', pilviV: '#B3BCC2',
  kauko: '#6B7782', kaukoV: '#EEF1F1', harju2: '#3A444E', harju: '#1C2228', harjuValo: '#F3F5F4', manty: '#11161A',
  jaa: ['#3B444C', '#C8D0D4', '#D6DCDF', '#E2E7E8', '#ECEFEF'], viiruValo: 'rgba(255,255,255,0.75)', viiruTumma: 'rgba(80,95,108,0.35)',
  kansi: '#EDF0EF', kansiV: '#AAB4BA', kylki: '#252B31', tolppa: '#1B2025', rako: '#B9C2C7',
  vene: '#3A444E', veneV: '#252C33', veneP: '#2B3239', lumi: '#F5F7F6', lumiV: '#B7C2C8',
  koivu: '#E7EBE9', koivuV: '#97A2A9', laikku: '#1D2227', tyhja: 'rgba(0,0,0,0)',
  kaisla: '#262B2F', kaisla2: '#716D5F', verho: '#E2E6E7', halkeama: '#0A0D10',
};

function valmistele(S) {
  const ala = S.teemaEsiintymat('paateema_alkuaihe').find((e) => e.id === 'paateema_alkuaihe_4');
  const hyp = S.teemaEsiintymat('paateema_hyppy').find((e) => e.id === 'paateema_hyppy_4');
  const tA = S.aikaAnkkurista('t11');
  const t1a = ala.alku, t1b = hyp.alku, t1c = hyp.loppu, tLoppu = S.cue('tasanne_023').loppu;
  const tC = S.cue('cresc_aalto_041').alku;
  const puuska = S.cue('aksentti_A_043'), jaa = S.cue('aksentti_A_044'), sulkee = S.cue('aksentti_A_045'), ff = S.cue('tasanne_ff_003');
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const eteneminen = S.voima((t) => 0.3 + A(t), { massa: 3, kitka: 1.5 });
  const tuuliV = S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 });
  const vaihe = S.voima((t) => 0.15 + A(t), { massa: 1.5, kitka: 1 });
  const lumiAika = S.voima((t) => 0.3 + 1.2 * A(t), { massa: 2, kitka: 1.5 });
  const taso = S.pehmea('orkesteri_aanekkyys', 0.6, 2.5);
  const tuuliH = S.pehmea('orkesteri_aanekkyys', 0.3, 1.2);
  const F = (t) => eteneminen.paikka(t);
  const osuus = (a, b, t) => clamp((F(t) - F(a)) / Math.max(F(b) - F(a), 1e-6), 0, 1);
  return { tA, t1a, t1b, t1c, tLoppu, tC, puuska, jaa, sulkee, ff, F, osuus, tuuliV, vaihe, lumiAika, taso, tuuliH };
}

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
const jalat = (K) => [960 + HAHMO.X, K.horisontti + (K.vesiraja - K.horisontti - LAITURI.korkeus)];

function kamera(t, S, V) {   // k02:n reitti, K15:n ankkurit
  const h = HAHMO.korkeus, yJ = VR - LAITURI.korkeus, xJ = 960 + HAHMO.X;
  const z1 = (ZOOM.c1 * 1080) / h, z2 = z1 * 1.06, z3 = ZOOM.puoli;
  const P0 = [960, 540], P1 = [xJ - 70, yJ - h * 0.5], P3 = [xJ - 18, yJ - h * 0.78];
  const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
  const tAlku = V.tA + PITO;
  const e1 = smooth(0, 1, V.osuus(tAlku, V.t1c, t));
  const e2 = V.osuus(V.t1c, V.tLoppu, t);
  const e3 = smooth(0, 1, V.osuus(V.tLoppu, V.tC, t));
  const e4 = (V.F(t) - V.F(V.tC)) / Math.max(V.F(V.tC) - V.F(V.tLoppu), 1e-6);
  let zoom = lz(1, z1, e1), x = lerp(P0[0], P1[0], e1), y = lerp(P0[1], P1[1], e1);
  if (t > V.t1c) zoom = lz(z1, z2, e2);
  if (t > V.tLoppu) { zoom = lz(z2, z3, e3); x = lerp(P1[0], P3[0], e3); y = lerp(P1[1], P3[1], e3); }
  if (t > V.tC) zoom = z3 * (1 + 0.06 * clamp(e4, 0, 1.5));
  const kehys = 1 - smooth(tAlku, tAlku + HAIVYTYS, t);
  return { x, y, zoom, kehys };
}

function piirra(K, t, S, V) {
  const vaihe = V.vaihe.paikka(t), amp = clamp((V.taso(t) - 0.4) / 0.4, 0, 1);
  const tuuliK = (viive) => clamp(0.25 + 1.1 * V.tuuliV.paikka(t - viive), -1, 1);
  const yS = (D) => K.horisontti + (K.vesiraja - K.horisontti) / D;
  const aurinko = [520, 520];
  const lumiT = V.lumiAika.paikka(t);
  const puuskaLisa = (d) => S.ennakoi([V.puuska.t], t - d, { ennen: 0.15, jalkeen: 1.5 });
  const lumi = (D, n, siemen, koko, nopeus) => K.taso(D, (c) => K.lumi(c, { t: lumiT, n, siemen, tuuli: 2.2, nopeus, koko, vari: P.lumi, x0: -400, x1: 2400, y0: -150, y1: 1200 }));

  K.taso(40, (c) => {
    K.taivas(c, { kaistat: [{ y: 0, vari: P.taivas[0] }, { y: 270, vari: P.taivas[1] }, { y: 430, vari: P.taivas[2] }] });
    K.pilvi(c, { x: 1450, y: 210, l: 620, k: 50, siemen: 3, vari: P.pilvi, varjo: P.pilviV });
    K.pilvi(c, { x: 240, y: 160, l: 460, k: 34, siemen: 11, vari: P.pilvi, varjo: P.pilviV });
  });
  K.taso(30, (c) => K.kiekko(c, { x: aurinko[0], y: aurinko[1], r: 30, vari: P.aurinko, kehat: [{ r: 2.2, vari: P.kehat[0] }, { r: 3.8, vari: P.kehat[1] }] }));

  // jäätynyt järvi: kaukana musta avovesi, lähempänä lumen peittämä jää; lumiviirut kulkevat tuulessa
  K.maailma(9, (c) => {
    const rajat = [[60, P.jaa[0]], [3.2, P.jaa[1]], [1.6, P.jaa[2]], [0.85, P.jaa[3]], [0.45, P.jaa[4]]];
    for (const [D, vari] of rajat) { const y = D > 50 ? K.p3(0, 0, 1e4)[1] : K.p3(0, 0, D)[1]; c.fillStyle = vari; c.fillRect(-2000, y, 6000, 4000); }
    const sx = K.nakyma(aurinko[0], aurinko[1], 30)[0];
    for (let i = 0; i < 60; i++) {
      const D = 1 / (0.31 + 3.4 * ((i + 0.5) / 60) ** 1.25);
      if (!K.nakyy(D)) continue;
      const [, y, k] = K.p3(0, 0, D);
      const pak = Math.max(1.2, 2.4 * k);
      for (let j = 0; j < 4; j++) {
        const hs = hash(i * 7.1 + j * 3.3);
        let X = -1400 + 2800 * hash(i * 3.7 + j * 11.1) + vaihe * (60 + 60 * hs);
        X = ((X + 1400) % 2800 + 2800) % 2800 - 1400;
        const x = K.p3(X, 0, D)[0], l = (60 + 140 * hs) * (0.5 + 0.7 * amp) * k;
        c.fillStyle = j % 2 ? P.viiruTumma : P.viiruValo; c.fillRect(x - l / 2, y - pak / 2, l, pak);
      }
      const hw = (20 + 30 / D) * Math.min(k, 3) * 0.5;
      const hs = hash(i * 13.3);
      c.fillStyle = P.aurinko; c.globalAlpha = 0.45;
      c.fillRect(sx + (hs - 0.5) * hw - hw * 0.4, y - pak * 0.6, hw * 0.8, pak * 1.2); c.globalAlpha = 1;
    }
  });

  // vastaranta lumessa
  K.taso(7, (c) => K.vaara(c, { x0: -1200, x1: 3200, y: yS(7) + 2, h: 46, siemen: 2, vari: P.kauko, valoVari: P.kaukoV, valo: 4, alas: 2 }));
  K.taso(5.5, (c) => K.vaara(c, { x0: 1000, x1: 3400, y: yS(5.5) + 2, h: 190, siemen: 5, vari: P.harju2, valoVari: P.harjuValo, valo: 4, alas: 2,
    profiili: (x) => smooth(1000, 1700, x) * (0.75 + 0.25 * Math.cos(x * 0.004)) + 0.05 }));
  K.taso(4, (c) => {
    const yb = yS(4) + 2;
    const f = (x) => 0.06 + smooth(560, 1350, x) * (0.62 + 0.22 * Math.cos(x * 0.0052 + 1) + 0.12 * Math.cos(x * 0.013));
    K.vaara(c, { x0: -2000, x1: 3400, y: yb, h: 210, vari: P.harju, valoVari: P.harjuValo, valo: 4, profiili: f, alas: 2 });
    for (let i = 0; i < 40; i++) {
      const x = 660 + i * 52 + 40 * (hash(i * 3.3) - 0.5), hh = 210 * f(x);
      if (hh < 25 || hash(i * 9.1) < 0.18) continue;
      K.manty(c, { x, y: yb - hh + 18, h: 60 + 95 * hash(i * 5.7) ** 0.7, siemen: i + 1, tuuli: tuuliK(1.0) * 0.6, vari: P.manty, valoVari: P.harjuValo, valo: 0.05 });
    }
  });
  lumi(3.6, 700, 3, 1.9, 90);
  // pyryverho vastarannan edessä: ohut koko ajan, aksentti_A_045 sulkee vastarannan
  K.taso(3.5, (c) => {
    const a = lerp(VERHO.pohja, VERHO.taysi, smooth(V.sulkee.t, V.sulkee.t + VERHO.nousu, t)) * (0.85 + 0.15 * amp);
    c.globalAlpha = a; c.fillStyle = P.verho; c.fillRect(-4000, -4000, 12000, 8000);
    c.globalAlpha = 1;
  });

  // jään halkeama (aksentti_A_044): laiturin päästä selälle, kaksi haaraa
  K.maailma(1.6, (c) => {
    const u = smooth(V.jaa.t, V.jaa.t + HALKEAMA.kesto, t);
    if (u <= 0) return;
    const haara = (Xa, Da, Xb, Db, n, s, osa) => {
      const pts = [];
      for (let i = 0; i <= n; i++) {
        const v = i / n; if (v > osa) break;
        const D = Math.exp(lerp(Math.log(Da), Math.log(Db), v)), X = lerp(Xa, Xb, v) + 70 * (hash(i * 3.1 + s) - 0.5) * (i ? 1 : 0);
        if (K.nakyy(D)) pts.push(K.p3(X, 0, D));
      }
      if (pts.length < 2) return;
      c.lineJoin = 'round';
      c.strokeStyle = 'rgba(255,255,255,0.9)'; c.lineWidth = 4; c.beginPath(); pts.forEach((q, i) => (i ? c.lineTo(q[0], q[1] - 1.5) : c.moveTo(q[0], q[1] - 1.5))); c.stroke();
      c.strokeStyle = P.halkeama; c.lineWidth = 2.2; c.beginPath(); pts.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.stroke();
    };
    haara(300, 1.1, 1500, 3.4, 18, 1, u);
    haara(300, 1.1, -900, 2.6, 16, 7, smooth(0.2, 1, u));
    // lumipöly nousee halkeamasta
    const w = t - V.jaa.t;
    if (w < HALKEAMA.poly) {
      const a = (1 - w / HALKEAMA.poly) * 0.8;
      c.fillStyle = P.lumi; c.globalAlpha = a;
      for (let i = 0; i < 26; i++) {
        const v = hash(i * 2.9) * Math.min(1, u * 1.2), D = Math.exp(lerp(Math.log(1.1), Math.log(3.4), v));
        if (!K.nakyy(D)) continue;
        const [x, y, k] = K.p3(lerp(300, 1500, v), 0, D);
        const r = (3 + 4 * hash(i * 5.3)) * k * (1 + w);
        c.beginPath(); c.ellipse(x + 30 * w * k, y - 25 * w * k * (0.5 + hash(i)), r * 1.6, r, 0, 0, 6.2832); c.fill();
      }
      c.globalAlpha = 1;
    }
  });

  // laituri lumessa
  K.maailma(1.2, (c) => K.laituri(c, { keski: LAITURI.keski, leveys: LAITURI.leveys, korkeus: LAITURI.korkeus, kansi: P.kansi, kansiV: P.kansiV, kylki: P.kylki, tolppa: P.tolppa, rako: P.rako, lankut: 34 }));
  // vene kumollaan lumen alla laiturin vieressä
  // vene kumollaan lumen alla laiturin vieressä: reelinki maata vasten, köli ylhäällä, keula kaartuu oikealle, peräpeili vasemmalla
  K.taso(0.78, (c) => {
    const x = 870, y = yS(0.78) + 6, l = 260, k = 58;
    const kolI = (u) => y - k * (0.92 - 0.5 * u ** 3);                     // kölilinja u 0 (perä) .. 1 (keula)
    c.fillStyle = P.vene; c.beginPath(); c.moveTo(x - l / 2, y - k * 0.05);
    c.lineTo(x - l / 2 + 6, kolI(0));
    for (let i = 1; i <= 12; i++) { const u = i / 12; c.lineTo(x - l / 2 + 6 + (l - 6) * u, kolI(u)); }
    c.quadraticCurveTo(x + l / 2 + 10, y - k * 0.2, x + l / 2 - 4, y - k * 0.12);   // keulan kaari
    c.quadraticCurveTo(x, y + k * 0.06, x - l / 2, y - k * 0.05); c.closePath(); c.fill();
    c.strokeStyle = P.veneV; c.lineWidth = 2.5;                              // laudoitus (lankkujen saumat)
    for (const f of [0.35, 0.62]) { c.beginPath(); c.moveTo(x - l / 2 + 4, lerp(y, kolI(0), f)); for (let i = 1; i <= 12; i++) { const u = i / 12; c.lineTo(x - l / 2 + (l - 10) * u, lerp(y - k * 0.06 * u, kolI(u), f) - 2 * u); } c.stroke(); }
    c.fillStyle = P.veneP; c.fillRect(x - l / 2, kolI(0), 8, y - kolI(0) - k * 0.05);   // peräpeili
    // lumi kölin päällä (paksu, reunasta valuva) ja kinos reelingin juurella
    c.fillStyle = P.lumi; c.beginPath(); c.moveTo(x - l / 2 - 8, kolI(0) + 8);
    for (let i = 0; i <= 12; i++) { const u = i / 12; c.lineTo(x - l / 2 + (l - 6) * u, kolI(u) - k * 0.32 * (1 - 0.6 * u ** 2)); }
    for (let i = 12; i >= 0; i--) { const u = i / 12; c.lineTo(x - l / 2 + (l - 6) * u, kolI(u) + 6 + 5 * Math.sin(u * 19)); }
    c.closePath(); c.fill();
    c.fillStyle = P.lumiV; c.beginPath(); c.ellipse(x - l * 0.05, y + 4, l * 0.66, 12, 0, 0, 6.2832); c.fill();
    c.fillStyle = P.lumi; c.beginPath(); c.ellipse(x - l * 0.08, y + 2, l * 0.6, 9, 0, 0, 6.2832); c.fill();
  });
  lumi(1.3, 380, 7, 2.4, 150);
  lumi(0.95, 280, 13, 0.45, 25);

  // Kullervo laiturin päässä: eleet kovempina, talvi
  K.taso(HAHMO.D, (c) => {
    const [x, y] = jalat(K);
    const paino = smooth(V.t1a - 0.25, V.t1a + 0.8, t) * (1 - smooth(V.t1b - 0.3, V.t1b + 0.5, t));
    const nousu = smooth(V.t1b - 0.3, V.t1b + 0.7, t) * (1 - smooth(V.t1c - 0.25, V.t1c + 0.5, t));
    const lasku = smooth(V.t1c - 0.25, V.t1c + 0.8, t) * (1 - smooth(V.tLoppu + 0.3, V.tLoppu + 2.5, t));
    const noja = smooth(V.ff.alku, V.ff.alku + NOJA.sisaan, t) * (1 - smooth(V.ff.loppu, V.ff.loppu + NOJA.ulos, t));
    const w = (d) => clamp(0.4 + 0.6 * V.tuuliH(t - d) + 0.5 * puuskaLisa(d), 0, 1);
    const b = ASENNOT.tuulessa;
    const asento = { ...b, kE: 1, kT: 1, ilme: 'uhma', talvi: 1, paino, nousu, lasku, s1: b.s1 + 8 * noja, s2: b.s2 + 3 * noja, kaula: b.kaula + 4 * noja };
    K.hahmo(c, { x, y, korkeus: HAHMO.korkeus, suunta: -1, asento, tuuli: w(0), tuuliHelma: w(0.55), tuuliTukka: w(0.2), varjoLeike: kansiLeike });
  });

  // puuska (aksentti_A_043): lumirintama pyyhkäisee vaakasuoraan vasemmalta hänen ylitseen (verho + viirut)
  const u = (t - V.puuska.t) / PUUSKA.kesto;
  if (u > -0.4 && u < 1.3) K.taso(PUUSKA.D, (c) => {
    const [xJ, yJ] = jalat(K), h = HAHMO.korkeus;
    const xf = xJ - 650 + 1250 * u, a = smooth(-0.4, 0.05, u) * (1 - smooth(0.8, 1.3, u)), lev = 560;
    const y0 = yJ - h * 1.45, y1 = yJ + 30;
    c.fillStyle = P.verho; c.globalAlpha = 0.6 * a; c.beginPath(); c.moveTo(xf - lev - 300, y0 + 40);   // verho: repaleinen etureuna
    for (let i = 0; i <= 14; i++) { const yy = lerp(y0, y1, i / 14); c.lineTo(xf - 60 * hash(i * 3.7) - 30 * Math.sin(i * 1.3 + u * 6), yy); }
    c.lineTo(xf - lev - 300, y1); c.closePath(); c.fill();
    c.fillStyle = P.lumi; c.globalAlpha = 0.95 * a;
    for (let i = 0; i < 220; i++) {
      const hx = hash(i * 1.7 + 0.3), hy = hash(i * 3.9 + 0.7);
      const x = xf + 40 - (lev + 200) * hx ** 0.7, yy = lerp(y0, y1, hy);
      const l = 20 + 60 * hash(i * 5.1), r = 1.5 + 2.5 * hash(i * 7.3);
      c.fillRect(x - l, yy - r / 2, l, r);
    }
    c.globalAlpha = 1;
  });

  // etuala: paljas koivu, kuivat kaislat lumessa, polkupyörä hangessa
  K.taso(0.7, (c) => {   // polkupyörä hangessa: kallellaan, alaosa kinoksen alla
    const y = yS(0.7) + 14, x = 420, k = 0.7;
    c.save(); c.translate(x, y); c.rotate(-0.12); piirraPyora(c, { x: 0, y: 0, korkeus: 240 / k, suunta: 1, vaihe: 0.3 }); c.restore();
    c.fillStyle = P.lumiV; c.beginPath(); c.moveTo(x - 260, y + 30); c.quadraticCurveTo(x - 120, y - 110, x + 40, y - 88); c.quadraticCurveTo(x + 200, y - 70, x + 260, y + 30); c.closePath(); c.fill();
    c.fillStyle = P.lumi; c.beginPath(); c.moveTo(x - 260, y + 30); c.quadraticCurveTo(x - 130, y - 116, x + 30, y - 94); c.quadraticCurveTo(x + 110, y - 82, x + 160, y - 50); c.quadraticCurveTo(x + 20, y - 44, x - 260, y + 30); c.fill();
  });
  K.taso(0.42, (c) => K.koivu(c, { x: 105, y: 1180, h: 1250, siemen: 4, tuuli: tuuliK(0.5) * 0.7, runko: P.koivu, runkoV: P.koivuV, laikku: P.laikku, lehti: P.tyhja, lehtiValo: P.tyhja }));
  K.taso(0.34, (c) => {
    K.kaislat(c, { x0: 1480, x1: 2000, y: 1100, h: 300, n: 34, siemen: 2, taipuma: tuuliK(0.3), vari: P.kaisla });
    K.kaislat(c, { x0: -40, x1: 360, y: 1100, h: 230, n: 26, siemen: 9, taipuma: tuuliK(0.4), vari: P.kaisla });
    c.fillStyle = P.lumi; c.beginPath(); c.moveTo(1400, 1100); c.quadraticCurveTo(1700, 1010, 2100, 1040); c.lineTo(2100, 1200); c.lineTo(1400, 1200); c.fill();
  });
  K.taso(0.3, (c) => K.kaislat(c, { x0: 1620, x1: 2050, y: 1110, h: 380, n: 16, siemen: 5, taipuma: tuuliK(0.2), vari: P.kaisla2, paksuus: 1.3 }));
  lumi(0.6, 110, 11, 4.2, 260);
}

const kortti = teeKortti({
  id: 'k15', otsikko: 'Laituri · joulukuu', paletti: P,
  valo: { kohti: [-0.85, -0.4], vari: '#F7F5EE', varjo: '#2A3848', heitto: [0.6, 0.2], reuna: 0.6, savy: 0.12 },
  horisontti: HOR, vesiraja: VR,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
