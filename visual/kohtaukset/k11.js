// k11 "Linja-autopysäkki · marraskuu" – postikortti 11 (teema 6, c-molli). Kirjasto: visual/kortti.js.
// Suon laidassa suora tie, yksinäinen pysäkkikatos ja yksi katulamppu lyijyisen pilvikaton alla, räntä vaakasuoraan.
// Lampun valokiila on kortin ainoa lämmin väri. Hän istuu katokseen, katsoo korttiaan; linja-auto ajaa ohi pysähtymättä.
// Käyttö: visual/index.html?kohtaus=k11
//
// ANKKURITAULUKKO (CLAUDE.md 1)
//   näkyvä asia / liike                            | cue / kanava                                    | aikavakio
//   kortti reunuksineen                             | dim_aalto_025.alku (kohtauksen alku)             | –
//   kamera sisään, pitkä polttoväli hänessä          | matala_askel_017 (1. sisäinen cue) .. cresc_kaari_006 | häivytys 2.2 s; integroitu orkesteri
//   tila kasvaa valtavaksi (kamera vetäytyy)         | cresc_kaari_006.alku .. ritardando_005.alku      | sama integraali
//   kävely katokselle, askel hidastuu                | alku .. ritardando_005.alku                      | voima 0.3+orkesteri, hidastus ritardandossa
//   istuutuu                                         | ritardando_005.alku                              | 1.4 s
//   ottaa kortin esiin (kynttilät lampun valossa)    | aksentti_B_108                                   | 1.3 s
//   lähikuva kasvoista ja kortista                   | ritardando_005 .. matala_askel_018               | integroitu orkesteri
//   kamera väljenee bussia varten                    | matala_sisaan_011 .. aksentti_A_033              |
//   bussin ajovalot lähestyvät, valo pyyhkii hänet   | aksentti_A_033 (ennen, S.ennakoi 2.5 s)          | nopeus vakio
//   bussi ohittaa katoksen pysähtymättä               | aksentti_A_033 (keula hänen kohdallaan)          | 1600 yks/s
//   räntä pyörteilee bussin perässä                  | aksentti_A_033 + bussin pituus                   | vaimenee 2.5 s
//   lähikuva: leuka tiukkana, kortti taskuun          | aksentti_B_110 .. dim_aalto_026                  | kortti alas 1.6 s
//   nousee                                           | dim_aalto_026.alku                               | 1.5 s
//   kävelee tietä pitkin pois, ei käänny             | dim_aalto_026 .. loppu                           | voima 0.25+orkesteri
//   kamera vetäytyy laajaksi                         | aksentti_B_111 .. matala_sisaan_012              | integroitu orkesteri
//   räntä (määrä ja vauhti), sara taipuu, allikot     | orkesteri_aanekkyys (jouset = maa)                | S.voima massa 1 kitka 0.6 / 2,1.5,jousi 1
//   tukka ja huivi tuulessa                          | orkesteri_aanekkyys                              | S.pehmea 0.3 / 1.2
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { kavely, TOIMINNOT, sekoitaAsento } from '../keho.js';

const HAIVYTYS = 2.2;
const HOR = 560, VR = 790, F = 4000;                 // pitkä polttoväli: syvyys litistyy (F = syvyysyksikkö maailman yksikköinä)
const HK = 230, ASKEL = 4.4 * HK / 7.5;
const TIE = { lahi: 0.83, keski: 0.94, kauko: 1.05 };
const KATOS = { x0: -340, x1: 40, etu: 1.09, taka: 1.16, kork: 300 };
const LAMPPU = { X: 190, D: 1.07, kork: 640, varsi: 230 };
const BUSSI = { pit: 1600, Y: 430, z0: 0.955, z1: 1.04, nopeus: 1600 };
const ISTUIN = { X: -150, D: 1.125 };
const ZOOM = { tele: 1.9, laaja: 1.12, lahi: 6.2, bussi: 1.45 };

const P = {   // paletti: lyijy, asfaltti ja katos (sinertävä harmaa), suon oliivinharmaa, räntä, lampun lämmin (ainoa)
  tausta: '#24272B',
  taivas: ['#464C53', '#575D63', '#6B7075', '#8D8F8A'],
  pilvi: '#3E444A', pilviV: '#353A40',
  metsa: '#3D454B', metsaValo: '#59616A',
  suo: ['#7E8079', '#6F6C5E', '#615D50', '#4F4C42', '#3B3A34'], vesi: '#1E2226', kiilto: '#8C949A',
  asfaltti: '#3A3E43', asfalttiV: '#2E3236', viiva: '#B4B7B1', piennar: '#5E5B54',
  katos: '#5A6067', katosV: '#3F444A', runko: '#2B2F34', lasi: 'rgba(170,184,192,0.22)', kyltti: '#5D7795',
  lamppu: '#F3DCAA', kiila: 'rgba(236,196,130,0.22)', kiila2: 'rgba(236,196,130,0.16)',
  bussi: '#5E6670', bussiV: '#464D56', ikkuna: '#D5DCDF', ikkunaV: '#9AA3A9', pyora: '#1E2124', ajovalo: '#F2F4EF', keila: 'rgba(222,230,232,0.2)',
  ranta: 'rgba(222,226,224,0.75)', sara: '#2C2F2D', sara2: '#454842',
};

// kortin kuva: puutalokatu sinisessä hämärässä, ikkunassa kaksi kynttilää (sama kuva kuin K04/K18)
function korttiKuva(c, w, h) {
  c.fillStyle = '#2E4466'; c.fillRect(0, 0, w, h);
  c.fillStyle = '#3B5478'; c.fillRect(0, h * 0.45, w, h * 0.2);
  const talo = (x0, x1, y, vari, katto) => {
    c.fillStyle = vari; c.fillRect(x0 * w, y * h, (x1 - x0) * w, h);
    c.fillStyle = katto; c.beginPath(); c.moveTo(x0 * w - w * 0.02, y * h); c.lineTo((x0 + x1) / 2 * w, (y - 0.16) * h); c.lineTo(x1 * w + w * 0.02, y * h); c.fill();
  };
  talo(0.02, 0.36, 0.5, '#B7A27C', '#EEF0EE'); talo(0.38, 0.74, 0.42, '#C9C3B4', '#F4F4F2'); talo(0.76, 1.02, 0.52, '#9A8E78', '#E8EAE8');
  c.fillStyle = '#E8ECEE'; c.fillRect(0, h * 0.86, w, h * 0.14);
  c.fillStyle = '#F1E3BE'; c.fillRect(w * 0.47, h * 0.56, w * 0.18, h * 0.2);
  for (const fx of [0.52, 0.6]) { c.fillStyle = '#F8F1E0'; c.fillRect(w * (fx - 0.007), h * 0.66, w * 0.014, h * 0.08); c.fillStyle = '#F2CF86'; c.beginPath(); c.arc(w * fx, h * 0.635, Math.max(0.6, h * 0.025), 0, 2 * Math.PI); c.fill(); }
}

function valmistele(S) {
  const c = (id) => S.cue(id), ta = (x) => (x.t ?? x.alku);
  const tA = c('dim_aalto_025').alku, tIn = ta(c('matala_askel_017')), tK = c('cresc_kaari_006').alku, tR = c('ritardando_005').alku;
  const tKortti = ta(c('aksentti_B_108')), tM = ta(c('matala_askel_018')), tMs = ta(c('matala_sisaan_011')), tBus = ta(c('aksentti_A_033'));
  const tB110 = ta(c('aksentti_B_110')), tNousu = c('dim_aalto_026').alku, tB111 = ta(c('aksentti_B_111')), tLoppu = ta(c('matala_sisaan_012'));
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const et = S.voima((t) => 0.3 + A(t), { massa: 3, kitka: 1.5 });
  const G = (t) => et.paikka(t);
  const osuus = (a, b, t) => clamp((G(t) - G(a)) / Math.max(G(b) - G(a), 1e-6), 0, 1);
  const kulku = S.voima((t) => (0.3 + A(t)) * (1 - 0.6 * smooth(tR - 2.5, tR, t)), { massa: 0.8, kitka: 1.2 });
  const poispain = S.voima((t) => (0.25 + A(t)) * smooth(tNousu + 1.0, tNousu + 2.0, t), { massa: 0.8, kitka: 1.2 });
  const tuuliV = S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 });
  const ranta = S.voima((t) => 0.35 + A(t), { massa: 1, kitka: 0.6 });
  const vaihe = S.voima((t) => 0.15 + A(t), { massa: 1.5, kitka: 1 });
  const tuuliH = S.pehmea('orkesteri_aanekkyys', 0.3, 1.2);
  return { tA, tIn, tK, tR, tKortti, tM, tMs, tBus, tB110, tNousu, tB111, tLoppu, G, osuus, kulku, poispain, tuuliV, ranta, vaihe, tuuliH };
}

// hänen paikkansa: X, syvyys, istuminen, korttivaihe, kävelysyklin vaihe
function hanen(V, t) {
  const X0 = 700;
  const k1 = clamp((V.kulku.paikka(t) - V.kulku.paikka(V.tA)) / Math.max(V.kulku.paikka(V.tR) - V.kulku.paikka(V.tA), 1e-6), 0, 1);
  const p2 = V.poispain.paikka(t) - V.poispain.paikka(V.tNousu);
  const p2max = V.poispain.paikka(V.tLoppu) - V.poispain.paikka(V.tNousu);
  let X = lerp(X0, ISTUIN.X, k1), D = lerp(1.07, ISTUIN.D, smooth(0.8, 1, k1));
  const ulos = clamp(p2 / Math.max(p2max, 1e-6), 0, 1);
  if (t > V.tNousu) { X = ISTUIN.X - 950 * ulos; D = lerp(ISTUIN.D, 1.07, smooth(0, 0.2, ulos)); }
  const istuu = smooth(V.tR, V.tR + 1.4, t) * (1 - smooth(V.tNousu, V.tNousu + 1.5, t));
  const kortti = smooth(V.tKortti - 0.3, V.tKortti + 1.0, t) * (1 - smooth(V.tB110 + 0.4, V.tNousu - 0.2, t));
  const matka = (X0 - X) + (t > V.tNousu ? 0 : 0);
  const kav = t < V.tR + 0.2 ? 1 - smooth(V.tR - 0.3, V.tR + 0.2, t) : smooth(V.tNousu + 1.0, V.tNousu + 2.0, t);
  return { X, D, istuu, kortti, sykli: (t > V.tNousu ? 950 * ulos + 2 * (X0 - ISTUIN.X) : matka) / ASKEL, kav };
}

function kamera(t, S, V) {
  const h = hanen(V, t), xJ = 960 + h.X / h.D, yJ = HOR + (VR - HOR) / h.D, hh = HK / h.D;
  const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
  const pIstuu = [960 + ISTUIN.X / ISTUIN.D, HOR + (VR - HOR) / ISTUIN.D];
  const lahi = [pIstuu[0] + 30, pIstuu[1] - hh * 0.62];
  let zoom = 1, x = 960, y = 540;
  const e0 = smooth(0, 1, V.osuus(V.tIn, V.tK, t));
  zoom = lz(1, ZOOM.tele, e0); x = lerp(960, xJ - 60, e0); y = lerp(540, yJ - hh * 0.5, e0);
  if (t > V.tK) { const e = smooth(0, 1, V.osuus(V.tK, V.tR, t)); zoom = lz(ZOOM.tele, ZOOM.laaja, e); x = lerp(xJ - 60, 900, e); y = lerp(yJ - hh * 0.5, 560, e); }
  if (t > V.tR) { const e = smooth(0, 1, V.osuus(V.tR, V.tM, t)); zoom = lz(ZOOM.laaja, ZOOM.lahi, e); x = lerp(900, lahi[0], e); y = lerp(560, lahi[1], e); }
  if (t > V.tMs) { const e = smooth(0, 1, V.osuus(V.tMs, V.tBus - 0.6, t)); zoom = lz(ZOOM.lahi, ZOOM.bussi, e); x = lerp(lahi[0], 930, e); y = lerp(lahi[1], 600, e); }
  if (t > V.tB110) { const e = smooth(0, 1, V.osuus(V.tB110, V.tNousu, t)); zoom = lz(ZOOM.bussi, ZOOM.lahi * 0.92, e); x = lerp(930, lahi[0], e); y = lerp(600, lahi[1], e); }
  if (t > V.tNousu) { const e = smooth(0, 1, V.osuus(V.tNousu, V.tLoppu, t)); zoom = lz(ZOOM.lahi * 0.92, 1.0, e); x = lerp(lahi[0], 640, e); y = lerp(lahi[1], 540, e); }
  const kehys = 1 - smooth(V.tIn, V.tIn + HAIVYTYS, t);
  return { x, y, zoom, kehys };
}

function piirra(K, t, S, V) {
  const vaihe = V.vaihe.paikka(t), rv = V.ranta.paikka(t);
  const tuuliK = (viive) => clamp(-0.2 - 1.0 * V.tuuliV.paikka(t - viive), -1, 1);   // tuuli oikealta
  const yS = (D) => K.horisontti + (K.vesiraja - K.horisontti) / D;
  const quad = (c, pts, vari) => { c.fillStyle = vari; c.beginPath(); pts.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.closePath(); c.fill(); };
  const Xb = 40 - BUSSI.nopeus * (t - V.tBus) + ISTUIN.X - 40;   // keula hänen kohdallaan aksentti_A_033:ssa

  // matala pilvikatto
  K.taso(100, (c) => {
    K.taivas(c, { kaistat: [{ y: 0, vari: P.taivas[0] }, { y: 260, vari: P.taivas[1] }, { y: 420, vari: P.taivas[2] }, { y: 520, vari: P.taivas[3] }] });
    for (const [x, y, l, k, s] of [[300, 250, 900, 50, 2], [1300, 300, 1100, 60, 5], [800, 410, 800, 34, 8], [1700, 470, 600, 26, 11]]) K.pilvi(c, { x, y, l, k, siemen: s, vari: P.taivas[(s % 3) + 1] === undefined ? P.pilvi : P.pilvi, varjo: P.pilviV });
  });
  // suo ja allikot
  K.maailma(50, (c) => {
    for (const [D, vari] of [[60, P.suo[0]], [4, P.suo[1]], [2, P.suo[2]], [1.3, P.suo[3]], [0.75, P.suo[4]]]) { const y = D > 50 ? K.p3(0, 0, 1e4)[1] : K.p3(0, 0, D)[1]; c.fillStyle = vari; c.fillRect(-3000, y, 9000, 5000); }
    for (let i = 0; i < 30; i++) {
      const D = 1.25 + 8 * hash(i * 3.3) ** 1.6, X = -2600 + 5200 * hash(i * 7.7), R = 200 + 500 * hash(i * 1.3);
      if (!K.nakyy(D)) continue;
      const [x, y, k] = K.p3(X, 0, D); c.fillStyle = P.vesi; c.beginPath(); c.ellipse(x, y, R * k, Math.max(0.5, R * k * (VR - HOR) / (F * D) * 6), 0, 0, 2 * Math.PI); c.fill();
      c.fillStyle = P.kiilto; c.fillRect(x - R * k * 0.4 + 10 * Math.sin(vaihe * 0.6 + i) * k, y - 0.6, R * k * 0.5, 1.2);
    }
  });
  K.taso(14, (c) => (c.beginPath(), c.rect(-9e3, -9e3, 3e4, 9e3 + yS(14) + 2), c.clip(), K.metsanreuna(c, { x0: -2000, x1: 4000, y: yS(14) + 2, h: 34, siemen: 6, vari: P.metsa, valoVari: P.metsaValo, valo: 1.5, tiheys: 1.5 })));
  K.taso(5, (c) => { for (const [x, h, s] of [[260, 80, 3], [1580, 64, 5], [1850, 92, 7]]) K.manty(c, { x, y: yS(5) + 2, h, siemen: s, tuuli: tuuliK(1) * 0.4, vari: P.metsa, valoVari: P.metsaValo }); });
  // räntä kaukana
  const ranta = (c, D, n, koko, siemen) => {
    const W = 4200, H = 1400, nop = 1, kul = 0.12;
    c.strokeStyle = P.ranta; c.lineWidth = koko * 0.45; c.lineCap = 'round'; c.beginPath();
    for (let i = 0; i < n; i++) {
      const a = hash(siemen + i * 1.7), b = hash(siemen * 3 + i * 2.3), v = 0.7 + 0.6 * hash(i * 5.1 + siemen);
      let x = -1100 + ((((a * W - rv * 900 * v * nop) % W) + W) % W), y = -100 + ((((b * H + rv * 900 * v * kul) % H) + H) % H);
      // pyörre bussin perässä
      const tp = t - V.tBus - 0.9;
      if (Math.abs(D - 1) < 0.2 && tp > -0.2 && tp < 3) {
        const cx = 960 + (Xb + BUSSI.pit + 250) / 0.98, cy = yS(0.98) - 160, dx = x - cx, dy = y - cy, r = Math.hypot(dx, dy);
        const th = 2.2 * Math.exp(-r / 260) * smooth(-0.2, 0.2, tp) * Math.exp(-Math.max(tp, 0) / 1.2);
        x = cx + dx * Math.cos(th) - dy * Math.sin(th); y = cy + dx * Math.sin(th) + dy * Math.cos(th);
      }
      const l = koko * 6 * v;
      c.moveTo(x, y); c.lineTo(x + l, y - l * kul);
    }
    c.stroke();
  };
  K.taso(3, (c) => ranta(c, 3, 220, 2.2, 1));

  // tie: asfaltti, keskiviiva, pientareet
  K.maailma(1.2, (c) => {
    const kaista = (d0, d1, vari) => { const a = K.p3(0, 0, d0)[1], b = K.p3(0, 0, d1)[1]; c.fillStyle = vari; c.fillRect(-3000, b, 9000, a - b); };
    kaista(TIE.kauko, 1.09, P.piennar); kaista(TIE.lahi, TIE.kauko, P.asfaltti); kaista(TIE.lahi, TIE.lahi - 0.015, P.piennar);
    const vk = 0.015;
    for (let i = -14; i < 14; i++) {   // keskiviivan katkot
      const X = i * 300, a = K.p3(X, 0, TIE.keski), b = K.p3(X + 160, 0, TIE.keski);
      c.fillStyle = P.viiva; c.fillRect(a[0], a[1] - 1.5 * a[2], b[0] - a[0], Math.max(1, 3 * a[2]));
    }
    // lampun valolammikko tiellä ja pientareella
    const [lx, ly, lk] = K.p3(LAMPPU.X - LAMPPU.varsi, 0, 1.0);
    c.fillStyle = P.kiila; c.beginPath(); c.ellipse(lx, ly, 420 * lk, 30 * lk, 0, 0, 2 * Math.PI); c.fill();
    // bussin ajovalojen keilat tiellä (keulan edessä)
    if (Xb < 2600 && Xb > -3600) {
      const e = 0.6 + 0.4 * S.ennakoi([V.tBus], t, { ennen: 2.5, jalkeen: 1.0 });
      const p = [K.p3(Xb, 0, BUSSI.z0 + 0.01), K.p3(Xb - 1600, 0, BUSSI.z0 - 0.05), K.p3(Xb - 1600, 0, BUSSI.z1 + 0.04), K.p3(Xb, 0, BUSSI.z1 - 0.01)];
      c.globalAlpha = e; quad(c, p, P.keila); c.globalAlpha = 1;
    }
  });

  // katos: takaseinä, katto ja lasiset päätyseinät
  K.maailma(KATOS.taka, (c) => {
    const p = (X, Y, D) => K.p3(X, Y, D);
    quad(c, [p(KATOS.x0, 0, KATOS.taka), p(KATOS.x1, 0, KATOS.taka), p(KATOS.x1, KATOS.kork, KATOS.taka), p(KATOS.x0, KATOS.kork, KATOS.taka)], P.katos);
    quad(c, [p(KATOS.x0, 60, KATOS.taka), p(KATOS.x1, 60, KATOS.taka), p(KATOS.x1, 78, KATOS.taka), p(KATOS.x0, 78, KATOS.taka)], P.katosV);
    // aikataulu
    quad(c, [p(KATOS.x1 - 110, 150, KATOS.taka), p(KATOS.x1 - 40, 150, KATOS.taka), p(KATOS.x1 - 40, 240, KATOS.taka), p(KATOS.x1 - 110, 240, KATOS.taka)], '#C9CCC8');
    for (const X of [KATOS.x0, KATOS.x1]) quad(c, [p(X, 0, KATOS.etu), p(X, 0, KATOS.taka), p(X, KATOS.kork, KATOS.taka), p(X, KATOS.kork, KATOS.etu)], P.lasi);
  });

  // Kullervo
  const h = hanen(V, t);
  K.taso(h.D, (c) => {
    const [x, y] = K.tasolle(K.p3(h.X, 0, h.D), h.D);
    const kv = TOIMINNOT.kortti(h.kortti, { istuu: h.istuu });
    let asento = { ...kv, korttiKuva, talvi: 0.6 };
    if (h.kav > 0.001) asento = { ...sekoitaAsento(asento, kavely(h.sykli), h.kav), korttiKuva, talvi: 0.6, kortti: 0 };
    if (h.istuu < 0.02 && h.kortti < 0.02) asento.kortti = 0;
    asento.ilme = { ...asento.ilme, kulmaKurtistus: 0.35, poskiJannitys: 0.45, leuanTyonto: 0.4, suuKaari: -0.3 };
    const w = (d) => -(0.25 + 0.55 * V.tuuliH(t - d));
    K.hahmo(c, { x, y, korkeus: HK / h.D, suunta: -1, asento, tuuli: w(0), tuuliHelma: w(0.55), tuuliTukka: w(0.2), varjoAlfa: 0.35 });
  });

  // bussin valo pyyhkii katoksen ja hänet (ennen ohitusta): kova kaksiportainen kaista
  K.taso(1.1, (c) => {
    const e = S.ennakoi([V.tBus], t, { ennen: 1.4, jalkeen: 0.4 });
    if (e <= 0.01) return;
    const xa = 960 + (Xb - 950) / 1.1, xb = 960 + (Xb - 60) / 1.1, y0 = yS(1.1) - KATOS.kork / 1.1 - 40, y1 = yS(1.1) + 10;
    c.fillStyle = `rgba(226,234,236,${0.16 * e})`; c.fillRect(xa - 200, y0, xb - xa + 200, y1 - y0);
    c.fillStyle = `rgba(226,234,236,${0.2 * e})`; c.fillRect(xa + 120, y0 + 30, xb - xa - 220, y1 - y0 - 30);
  });
  // katoksen etureuna: tolpat ja katon otsa
  K.maailma(KATOS.etu, (c) => {
    const p = (X, Y, D) => K.p3(X, Y, D);
    quad(c, [p(KATOS.x0 - 20, KATOS.kork, KATOS.etu - 0.01), p(KATOS.x1 + 20, KATOS.kork, KATOS.etu - 0.01), p(KATOS.x1 + 20, KATOS.kork + 30, KATOS.etu - 0.01), p(KATOS.x0 - 20, KATOS.kork + 30, KATOS.etu - 0.01)], P.runko);
    for (const X of [KATOS.x0, KATOS.x1]) quad(c, [p(X - 7, 0, KATOS.etu), p(X + 7, 0, KATOS.etu), p(X + 7, KATOS.kork, KATOS.etu), p(X - 7, KATOS.kork, KATOS.etu)], P.runko);
    // pysäkkimerkki
    const a = p(KATOS.x0 - 70, 0, KATOS.etu - 0.02), b = p(KATOS.x0 - 70, 330, KATOS.etu - 0.02);
    c.fillStyle = P.runko; c.fillRect(a[0] - 2.5 * a[2], b[1], 5 * a[2], a[1] - b[1]);
    c.fillStyle = P.kyltti; c.fillRect(b[0] - 34 * b[2], b[1] - 2, 68 * b[2], 52 * b[2]);
    c.fillStyle = '#E9ECEA'; c.fillRect(b[0] - 22 * b[2], b[1] + 14 * b[2], 44 * b[2], 18 * b[2]); c.fillStyle = P.kyltti; c.fillRect(b[0] - 18 * b[2], b[1] + 17 * b[2], 30 * b[2], 7 * b[2]);
  });
  // katulamppu ja sen valokiila (kortin ainoa lämmin väri)
  K.maailma(LAMPPU.D, (c) => {
    const a = K.p3(LAMPPU.X, 0, LAMPPU.D), b = K.p3(LAMPPU.X, LAMPPU.kork, LAMPPU.D), v = K.p3(LAMPPU.X - LAMPPU.varsi, LAMPPU.kork + 10, LAMPPU.D);
    const g0 = K.p3(LAMPPU.X - LAMPPU.varsi - 300, 0, 1.0), g1 = K.p3(LAMPPU.X - LAMPPU.varsi + 260, 0, 1.0);
    quad(c, [[v[0] - 22 * v[2], v[1] + 8 * v[2]], [v[0] + 22 * v[2], v[1] + 8 * v[2]], g1, g0], P.kiila2);
    quad(c, [[v[0] - 14 * v[2], v[1] + 8 * v[2]], [v[0] + 14 * v[2], v[1] + 8 * v[2]], [lerp(v[0], g1[0], 0.6), g1[1]], [lerp(v[0], g0[0], 0.6), g0[1]]], P.kiila);
    c.strokeStyle = P.runko; c.lineCap = 'butt';
    c.lineWidth = 9 * a[2]; c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]); c.stroke();
    c.lineWidth = 5 * a[2]; c.beginPath(); c.moveTo(b[0], b[1]); c.quadraticCurveTo(b[0], v[1] - 30 * v[2], v[0], v[1]); c.stroke();
    c.fillStyle = P.runko; c.beginPath(); c.ellipse(v[0], v[1], 30 * v[2], 9 * v[2], 0, 0, 2 * Math.PI); c.fill();
    c.fillStyle = P.lamppu; c.beginPath(); c.ellipse(v[0], v[1] + 6 * v[2], 22 * v[2], 5 * v[2], 0, 0, 2 * Math.PI); c.fill();
  });

  // linja-auto (aksentti_A_033): sivu ja keula 3D:nä kaukaiselta kaistalta
  K.maailma(1.0, (c) => {
    if (Xb > 3200 || Xb + BUSSI.pit < -3400) return;
    const p = (X, Y, D) => K.p3(X, Y, D), z0 = BUSSI.z0, z1 = BUSSI.z1, X1 = Xb + BUSSI.pit;
    if (Xb > 0) quad(c, [p(Xb, 25, z0), p(Xb, 25, z1), p(Xb, BUSSI.Y, z1), p(Xb, BUSSI.Y, z0)], P.bussiV);   // keula näkyy, kun se on oikealla
    quad(c, [p(Xb, 25, z0), p(X1, 25, z0), p(X1, BUSSI.Y, z0), p(Xb, BUSSI.Y, z0)], P.bussi);
    quad(c, [p(Xb, 25, z0), p(X1, 25, z0), p(X1, 110, z0), p(Xb, 110, z0)], P.bussiV);
    quad(c, [p(Xb + 60, 200, z0), p(X1 - 40, 200, z0), p(X1 - 40, 350, z0), p(Xb + 60, 350, z0)], P.ikkunaV);
    for (let i = 0; i < 7; i++) { const xa = Xb + 90 + i * 210; quad(c, [p(xa, 210, z0), p(xa + 180, 210, z0), p(xa + 180, 340, z0), p(xa, 340, z0)], P.ikkuna); }
    for (const X of [Xb + 260, X1 - 330]) { const q = p(X, 50, z0); c.fillStyle = P.pyora; c.beginPath(); c.ellipse(q[0], q[1], 58 * q[2], 58 * q[2], 0, 0, 2 * Math.PI); c.fill(); }
    for (const z of [z0 + 0.012, z1 - 0.012]) { const q = p(Xb - 2, 85, z); c.fillStyle = P.ajovalo; c.beginPath(); c.ellipse(q[0], q[1], 16 * q[2], 11 * q[2], 0, 0, 2 * Math.PI); c.fill(); }
  });
  K.taso(0.98, (c) => ranta(c, 0.98, 160, 3, 7));
  // lähin oja ja sara (tumma kehys alhaalla), räntä lähellä
  K.taso(0.62, (c) => {
    K.kaislat(c, { x0: -300, x1: 2300, y: 1150, h: 210, n: 90, siemen: 4, taipuma: tuuliK(0.4), vari: P.sara2 });
  });
  K.taso(0.45, (c) => {
    K.kaislat(c, { x0: -200, x1: 520, y: 1220, h: 420, n: 40, siemen: 8, taipuma: tuuliK(0.3), vari: P.sara });
    K.kaislat(c, { x0: 1550, x1: 2300, y: 1220, h: 360, n: 34, siemen: 12, taipuma: tuuliK(0.35), vari: P.sara });
    ranta(c, 0.45, 70, 4.5, 13);
  });
}

const kortti = teeKortti({
  id: 'k11', otsikko: 'Linja-autopysäkki · marraskuu', paletti: P,
  valo: { kohti: [0.62, -0.78], vari: '#E9C690', varjo: '#2B3036', heitto: [-0.32, 0.08], reuna: 0.5, savy: 0.16 },
  horisontti: HOR, vesiraja: VR,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
