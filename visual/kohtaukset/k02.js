// k02 "Saimaa · heinäkuu" – versio 2 (V2.3 + V2.5 + V2.6). Kirjasto: visual/kortti.js, kortti: visual/kohtaukset/kortti_esine.js.
// Kesäilta, matala aurinko vasemmalta takaa, laituri etualalta järvelle. Kullervo JUOKSEE laituria pitkin (askel per iskut-isku),
// pysähtyy päähän: vene on jo selällä (1a hartiat painuvat), ottaa kortin ja nostaa sen maiseman eteen (1b, leuka nousee), kortti
// rintataskuun (1c), aalto lyö (A_002): hän nauraa eikä väisty; lopuksi nappaa pyörän. Miljöö, värit, kamera ja kasvot ennallaan.
// Käyttö: visual/index.html?kohtaus=k02
//
// ANKKURITAULUKKO (CLAUDE.md 1)
//   näkyvä asia / liike                      | cue / kanava                                        | aikavakio
//   kortti reunuksineen, sitten sisään       | paateema_0.alku                                     | pito 1.5 s, häivytys 2.2 s
//   kamera ajaa laituria pitkin -> 45 %      | paateema_0.alku+pito .. 1c alku (viim. sävel, E4)    | eteneminen = integroitu orkesteri_aanekkyys
//   kamera pysyy 1c:ssä (hidas lähestyminen) | 1c alku .. paateema_0.loppu                          |   (S.voima massa 3, kitka 1.5, pohja 0.3),
//   kamera -> puolikuva kasvoista            | paateema_0.loppu .. cresc_aalto_003.alku             |   normitettu ankkurien väliin, smoothstep
//   puolikuva, hidas ajo                     | cresc_aalto_003.alku -> (sama integraali)            | +6 % zoom / sama matka kuin edellinen väli
//   ele 1a paino                             | teema osa 'alkuaihe'                                 | sisään 0.25+0.8 s, ulos 0.3+0.5 s
//   ele 1b nousu                             | osa 'hyppäävä osa' alku .. viimeisen sävelen alku     | sisään 0.3+0.7 s
//   ele 1c lasku                             | viimeinen sävel (E4) .. paateema_0.loppu             | sisään 0.25+0.8 s, ulos loppu+0.3..+2.5 s
//   tuuli hahmossa (helma, tukka viiveellä)  | orkesteri_aanekkyys                                 | S.pehmea 0.3 / 1.2; viive helma 0.55, tukka 0.2 s
//   veden viivojen kulku / pituus            | orkesteri_aanekkyys voimana / tasona                 | S.voima massa 1.5 kitka 1 / S.pehmea 0.6, 2.5
//   kaislat, koivun lehvät taipuvat          | orkesteri_aanekkyys (-0.5) voimana, jousi            | S.voima massa 2, kitka 1.5, jousi 1
//   veneen keinunta                          | sama veden vaihe                                     | (yllä)
//   aalto lähestyy laiturin päätä            | aksentti_A_002 (ennen)                               | 0.9 s ennen
//   roiskeverho nousee hänen eteensä, putoaa | aksentti_A_002                                       | nousu 0.35 s, koko 1.2 s
//   vene kolahtaa laituria vasten, keinahtaa | aksentti_B_002                                       | S.ennakoi kosini 0.15 / 1.0 s
//   kaislatupas veneen vieressä nytkähtää    | aksentti_B_003                                       | 0.15 / 0.9 s
//   rengas nousee veteen hänen taakseen      | aksentti_B_004                                       | rengas 1.8 s cuesta
//   yksi harjun mänty huojahtaa              | aksentti_B_005 (joka 6. mänty)                       | 0.1 / 1.0 s
//   takin helma ja tukka läpsähtävät         | aksentti_B_006                                       | 0.1 / 0.6 s
//   auringonsillan kimallus sammuu / syttyy  | korkea_pois_001 / korkea_sisaan_002                  | smoothstep 0.5 s
//   reunavalo tukassa syttyy                 | korkea_askel_002                                     | 0.35 / 1.5 s
//   kameran ajo hidastuu                     | ritardando_001                                       | ajovoima -45 % 6 s:ssa
//   veden viivojen värinä laiturin juuressa  | parina_ehdokas_002 (alku..loppu)                     | 0.3 s sisään/ulos
//   (tempo_epavarma_002: ei kuvaa, mittausepävarmuus)
// --- V2 (juoni, kortti, musiikkikerrokset) ---
//   juoksun askel (jalat osuvat maahan)       | S.ev.iskut: ensimmäinen isku >= paateema_0.alku .. isku ennen 'hyppäävä osa' -1 s | N(t): C1-Hermite iskujen läpi,
//                                             |   (pysähdys = viimeinen isku, vauhti -> 0 edellisellä välillä)            | askelvaihe v = N/2, vauhti jatkuva
//   juoksun paikka laiturilla                 | sama N(t)                                           | D = 1 - (kStop - N) * dD (askel -> matka, sileä)
//   hartiat painuvat (1a)                     | pysähdys (viimeinen juoksuisku) .. osa 'hyppäävä osa'.alku | sisään 1.0 s, ulos 0.8 s
//   kortti ulos taskusta ja maiseman eteen    | osa 'hyppäävä osa'.alku (1b)                          | 1.3 s; sisäkuva (peukalo ruudussa 1) sama hetki
//   leuka nousee kortin yli (1b)              | 'hyppäävä osa'.alku + 0.9 .. viimeinen sävel (1c)    | 1.5 s sisään, ulos 0.75 s
//   kortti rintataskuun (1c)                  | viimeinen sävel E4 (1c alku)                          | 1.3 s
//   vene selällä ajelehtii pois               | orkesteri_aanekkyys (veden vaihe), aksentti_B_002 = keinahdus | S.voima massa 1.5 kitka 1; 0.12 / 1.1 s
//   käsivarret aukeavat tuuleen               | orkesteri_aanekkyys (V.taso) tuulikanava, tasoitettu   | S.pehmea 0.6 / 2.5
//   vilkaisu olan yli renkaaseen              | aksentti_B_004                                       | ennakoi 0.5 / 1.4 s
//   nojaa tuuleen                             | cresc_aalto_003.alku                                   | smoothstep 1.3 s
//   nauru: ilme ja pää taakse                 | aksentti_A_002 (alku) .. +2.6 s                      | ennakoi 0.05 / 2.6 s
//   olkapäiden nytkähdys nauraessa            | iskut aksentti_A_002 .. +3.2 s (yksi per isku)        | ennakoi 0.12 / 0.4 s
//   käsi tarttuu pyörän ohjaustankoon         | cresc_aalto_004.alku .. aksentti_B_006 (otteen sulkeutuminen) | smoothstep
// V2.4: 1 pulssi = juoksun askeleet + nauru-nytkähdykset (iskut) | 2 melodia = kortti ylös/alas (1b/1c) ja leuka (nousu) fraasin mukaan | 3 basso = vene ja renkaan
//   nousu (B_002, B_004) | 4 soitinryhmä: kantaja jouset 0-12 s = vesi/vene liikkuu, puhaltimet 12 s-> = hän (kortti, tuuli hahmossa) | 5 pitkät: 1c-sävel E4 = kortti pysyy rinnalla,
//   sisääntulo = kortin sisäkuva (peukalo ruudussa 1)
// Diskreettien tekojen väli: pisin n. 3.9 s (15.7 käsivarret aukeavat, 19.6 vilkaisu, 23.5 nojaus, 25.7 aalto); ei yli 4 s.
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT, TOIMINNOT, kavely, sekoitaAsento, piirraPyora } from '../keho.js';
import { piirraKortinKadet, piirraKorttiEsine, korttiKuvaKehoon } from './kortti_esine.js';
const KORTTI_D = 0.0124;                                   // päällyskerroksen avain (sisäkuva)
const JUOKSU = { D0: 0.6, laituriKulma: 328, jalkaSkaala: 1.4 };

const PITO = 1.5, HAIVYTYS = 2.2;
const HOR = 560, VR = 720;                               // horisontti ja vesiraja syvyydellä 1 (kuvan y)
const HAHMO = { X: 220, D: 1, korkeus: 240 };            // laiturin pää (viitetaso)
const LAITURI = { korkeus: 40, leveys: 150, keski: [[236, 1.07], [-10, 0.32], [-70, 0.16]] };
const ZOOM = { c1: 0.45, puoli: 7.0 };                    // 1c: hahmo 45 % kuvan korkeudesta; puolikuva
const ROISKE = { D: 0.965, nousu: 0.35, kesto: 1.2, vyotaro: 0.62 };   // nousu ja koko kesto (s), huippu vyötärön korkeudelle

const P = {   // paletti: persikka, ruusu, luumu, munakoiso, kerma (+ koivun oliivi, repun petrooli)
  tausta: '#2B2430',
  taivas: ['#E7C3BE', '#F2C79E', '#F8DCA9'], aurinko: '#FFF3D4', kehat: ['#FBE6B6', '#F7D49E'],
  pilvi: '#F7D9B8', pilviV: '#E3AFA2',
  kauko: '#D79F92', kaukoV: '#F0BE9A', harju2: '#AC7480', harju: '#5F4662', harjuValo: '#E9A27A', manty: '#3C2F46',
  vesi: ['#F2C495', '#E0A58B', '#B0808C', '#77607E', '#574A6C'], vesiValo: 'rgba(255,236,200,0.55)', vesiTumma: 'rgba(60,40,75,0.28)',
  kansi: '#C99070', kansiV: '#8E5E5A', kylki: '#4B3547', tolppa: '#3A2B3C', rako: '#7A5250',
  vene: '#EBDDC7', veneV: '#A08A8A', veneSisa: '#5B4652',
  koivu: '#F2E8D8', koivuV: '#B9A7A2', laikku: '#2E2834', lehti: '#4A4A3E', lehtiValo: '#A08C58',
  kaisla: '#3A3343', kaisla2: '#5D5544',
  vaahto: '#F6C878', vaahtoV: '#E3A25E', vaahtoValo: '#FFF2D2',
};

function valmistele(S) {
  const esi = S.teemaEsiintymat('paateema').find((e) => e.id === 'paateema_0');
  const osat = esi.osat || [];
  const savelet = esi.savelet || [];
  const t1a = osat[0].alku, t1b = osat[1].alku, t1c = savelet[savelet.length - 1].aika, tLoppu = esi.loppu;
  const tC = S.cue('cresc_aalto_003').alku;
  const roiske = S.cue('aksentti_A_002');
  const ta = (id) => { const c = S.cue(id); return c.t ?? c.alku; };
  const q = { b2: ta('aksentti_B_002'), b3: ta('aksentti_B_003'), b4: ta('aksentti_B_004'), b5: ta('aksentti_B_005'), b6: ta('aksentti_B_006'),
    pois: ta('korkea_pois_001'), sis: ta('korkea_sisaan_002'), ask: ta('korkea_askel_002'), par: S.cue('parina_ehdokas_002'), rit: S.cue('ritardando_001') };
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const eteneminen = S.voima((t) => 0.3 + A(t), { massa: 3, kitka: 1.5 });
  const tuuliV = S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 });
  const vaihe = S.voima((t) => 0.15 + A(t), { massa: 1.5, kitka: 1 });
  const taso = S.pehmea('orkesteri_aanekkyys', 0.6, 2.5);
  const tuuliH = S.pehmea('orkesteri_aanekkyys', 0.3, 1.2);
  const eteneminen2 = S.voima((t) => (0.3 + A(t)) * (1 - 0.45 * smooth(q.rit.alku, q.rit.alku + 6, t)), { massa: 3, kitka: 1.5 });   // ritardando_001: ajo hidastuu
  const F = (t) => eteneminen.paikka(t), F2 = (t) => eteneminen2.paikka(t);
  const osuus = (a, b, t) => clamp((F(t) - F(a)) / Math.max(F(b) - F(a), 1e-6), 0, 1);
  // --- juoksu: askel per isku, N(t) = askelmäärä (C1-Hermite iskujen läpi: vauhti jatkuva, pysähdys viimeisellä iskulla) ---
  const bi = S.ev.iskut.filter((x) => x >= esi.alku - 0.01);
  const kStop = Math.max(2, bi.findIndex((x) => x >= t1b - 1.0));
  const bt = bi.slice(0, kStop + 1), tStop = bt[kStop];
  const sl = bt.map((x, k) => (k === 0 ? 1 / (bt[1] - bt[0]) : k === kStop ? 0 : 2 / (bt[k + 1] - bt[k - 1])));
  const N = (t) => {
    if (t >= tStop) return kStop;
    if (t <= bt[0]) return (t - bt[0]) * sl[0];
    let k = 0; while (t > bt[k + 1]) k++;
    const h = bt[k + 1] - bt[k], u = (t - bt[k]) / h, u2 = u * u, u3 = u2 * u;
    return (2 * u3 - 3 * u2 + 1) * k + (u3 - 2 * u2 + u) * h * sl[k] + (-2 * u3 + 3 * u2) * (k + 1) + (u3 - u2) * h * sl[k + 1];
  };
  const askeliaYht = kStop - N(esi.alku), dDaskel = (1 - JUOKSU.D0) / askeliaYht;
  const naurunIskut = S.ev.iskut.filter((x) => x >= roiske.t - 0.05 && x <= roiske.t + 3.2);
  const c4 = S.cue('cresc_aalto_004'), nyk = ta('aksentti_B_006');
  return { esi, t1a, t1b, t1c, tLoppu, tC, roiske, q, F, F2, osuus, tuuliV, vaihe, taso, tuuliH, tA: esi.alku,
    N, kStop, tStop, dDaskel, naurunIskut, tKurkotus: c4.alku, tOte: nyk };
}

// juoksuasento: kävelyn neljä avainta (askelpituus = iskujen väli), eteen nojaten, kyynärpäät koukussa, polvet ylemmäs
function juoksuAsento(v) {
  const a = kavely(v), SC = JUOKSU.jalkaSkaala, f = (j) => [j[0] * SC, j[1] > 0.5 ? j[1] * 1.45 : j[1], j[2]];
  return { ...a, s1: a.s1 + 9, s2: a.s2 + 5, kaula: a.kaula + 3, paa: a.paa - 6, ly: a.ly - 0.28,
    vE: [a.vE[0] * 1.8, a.vE[1], a.vE[2]], vT: [a.vT[0] * 1.8, a.vT[1], a.vT[2]], kE: 2.3, kT: 2.3, jE: f(a.jE), jT: f(a.jT), ilme: 'paatos' };
}
// laiturin kansi polkuna (heittovarjon leike), näkymän koordinaateissa
function kansiLeikeEkr(c, K) {
  const [[Xa, Da], [Xb, Db]] = LAITURI.keski, pts = [];
  for (const sx of [1, -1]) for (let i = 0; i <= 12; i++) {
    const v = sx > 0 ? i / 12 : 1 - i / 12, D = lerp(Da, Db, v);
    if (!K.nakyy(D)) continue;
    pts.push(K.p3(lerp(Xa, Xb, v) + sx * LAITURI.leveys / 2, LAITURI.korkeus, D));
  }
  pts.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])));
  c.closePath();
}

// laiturin kansi polkuna hahmon tasolle (heittovarjon leike): reunat keskilinjasta, K.p3 -> K.tasolle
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
// hahmon paikka kuvassa (sommitelma levossa): jalat laiturin kannella
const jalat = (K) => [960 + HAHMO.X, K.horisontti + (K.vesiraja - K.horisontti - LAITURI.korkeus)];

function kamera(t, S, V) {
  const h = HAHMO.korkeus, yJ = VR - LAITURI.korkeus, xJ = 960 + HAHMO.X;
  const z1 = (ZOOM.c1 * 1080) / h, z2 = z1 * 1.06, z3 = ZOOM.puoli;
  const P0 = [960, 540], P1 = [xJ - 70, yJ - h * 0.5], P3 = [xJ - 18, yJ - h * 0.78];
  const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
  const tAlku = V.tA + PITO;
  const e1 = smooth(0, 1, V.osuus(tAlku, V.t1c, t));
  const e2 = V.osuus(V.t1c, V.tLoppu, t);
  const e3 = smooth(0, 1, V.osuus(V.tLoppu, V.tC, t));
  const e4 = (V.F2(t) - V.F2(V.tC)) / Math.max(V.F(V.tC) - V.F(V.tLoppu), 1e-6);
  let zoom = lz(1, z1, e1), x = lerp(P0[0], P1[0], e1), y = lerp(P0[1], P1[1], e1);
  if (t > V.t1c) zoom = lz(z1, z2, e2);
  if (t > V.tLoppu) { zoom = lz(z2, z3, e3); x = lerp(P1[0], P3[0], e3); y = lerp(P1[1], P3[1], e3); }
  if (t > V.tC) zoom = z3 * (1 + 0.06 * clamp(e4, 0, 1.5));
  const kehys = 1 - smooth(tAlku, tAlku + HAIVYTYS, t);
  return { x, y, zoom, kehys };
}

const ell = (c, x, y, rx, ry, v) => { c.fillStyle = v; c.beginPath(); c.ellipse(x, y, rx, ry, 0, 0, 2 * Math.PI); c.fill(); };
function piirra(K, t, S, V) {
  const A = (x) => S.kanava('orkesteri_aanekkyys', x);
  const vaihe = V.vaihe.paikka(t), amp = clamp((V.taso(t) - 0.4) / 0.4, 0, 1);
  const tuuliK = (viive) => clamp(0.15 + 1.1 * V.tuuliV.paikka(t - viive), -1, 1);
  const yS = (D) => K.horisontti + (K.vesiraja - K.horisontti) / D;   // vesiraja syvyydellä D (kuvan y)
  const aurinko = [520, 505];
  const Q = V.q, en = (tt, ennen = 0.15, jalkeen = 1.0) => S.ennakoi([tt], t, { ennen, jalkeen, muoto: 'kosini' });
  // auringonsillan kimallus: sammuu korkea_pois_001:ssä, syttyy korkea_sisaan_002:ssa
  const kimallus = 1 - 0.8 * smooth(Q.pois - 0.1, Q.pois + 0.4, t) * (1 - smooth(Q.sis - 0.1, Q.sis + 0.4, t)) + 0.15 * smooth(Q.sis - 0.1, Q.sis + 0.4, t);
  const parE = smooth(Q.par.alku, Q.par.alku + 0.3, t) * (1 - smooth(Q.par.loppu - 0.3, Q.par.loppu, t));

  // taivas ja aurinko
  K.taso(40, (c) => {
    K.taivas(c, { kaistat: [{ y: 0, vari: P.taivas[0] }, { y: 250, vari: P.taivas[1] }, { y: 410, vari: P.taivas[2] }] });
    K.pilvi(c, { x: 1450, y: 190, l: 520, k: 46, siemen: 3, vari: P.pilvi, varjo: P.pilviV });
    K.pilvi(c, { x: 1780, y: 300, l: 300, k: 30, siemen: 7, vari: P.pilvi, varjo: P.pilviV });
    K.pilvi(c, { x: 260, y: 150, l: 380, k: 26, siemen: 11, vari: P.pilvi, varjo: P.pilviV });
  });
  K.taso(30, (c) => K.kiekko(c, { x: aurinko[0], y: aurinko[1], r: 50, vari: P.aurinko, kehat: [{ r: 1.9, vari: P.kehat[0] }, { r: 3.1, vari: P.kehat[1] }] }));

  // järvi (maailma): kaistat syvyyksittäin + heijastusviivat + auringon kiiltopylväs
  K.maailma(9, (c) => {
    const rajat = [[60, P.vesi[0]], [2.4, P.vesi[1]], [1.35, P.vesi[2]], [0.75, P.vesi[3]], [0.42, P.vesi[4]]];
    for (const [D, vari] of rajat) { const y = D > 50 ? K.p3(0, 0, 1e4)[1] : K.p3(0, 0, D)[1]; c.fillStyle = vari; c.fillRect(-2000, y, 6000, 4000); }
    const sx = K.nakyma(aurinko[0], aurinko[1], 30)[0];
    for (let i = 0; i < 70; i++) {
      const D = 1 / (0.12 + 3.6 * ((i + 0.5) / 70) ** 1.25);   // 8 .. 0.27
      if (!K.nakyy(D)) continue;
      const [, y, k] = K.p3(0, 0, D);
      const pak = Math.max(1.2, 2.2 * k);
      for (let j = 0; j < 4; j++) {
        const hs = hash(i * 7.1 + j * 3.3);
        let X = -1400 + 2800 * hash(i * 3.7 + j * 11.1) + vaihe * (25 + 30 * hs) * (j % 2 ? 1 : -0.6);
        X = ((X + 1400) % 2800 + 2800) % 2800 - 1400;
        const x = K.p3(X, 0, D)[0], l = (40 + 90 * hs) * (0.55 + 0.6 * amp) * k;
        c.fillStyle = j % 2 ? P.vesiTumma : P.vesiValo; c.fillRect(x - l / 2, y - pak / 2, l, pak);
      }
      const hw = (26 + 40 / D) * Math.min(k, 3) * 0.6;
      for (let j = 0; j < 2; j++) {
        const hs = hash(i * 13.3 + j * 5.9);
        const x = sx + (hs - 0.5) * 2 * hw + Math.sin(vaihe * (0.6 + hs) + i) * hw * 0.2;
        const l = hw * (0.3 + 0.5 * hash(i * 3 + j)) * (0.7 + 0.5 * amp);
        c.fillStyle = P.aurinko; c.globalAlpha = 0.85 * Math.min(kimallus, 1); c.fillRect(x - l / 2, y - pak * 0.6, l * (0.6 + 0.4 * Math.min(kimallus, 1.15)), pak * 1.2); c.globalAlpha = 1;
      }
    }
  });

  // vastaranta: kaukaiset vaarat, kaksi harjua, mäntyjä
  K.taso(7, (c) => K.vaara(c, { x0: -1200, x1: 3200, y: yS(7) + 2, h: 46, siemen: 2, vari: P.kauko, valoVari: P.kaukoV, valo: 4, alas: 2 }));
  K.taso(5.5, (c) => K.vaara(c, { x0: 1000, x1: 3400, y: yS(5.5) + 2, h: 190, siemen: 5, vari: P.harju2, valoVari: P.harjuValo, valo: 3, alas: 2,
    profiili: (x) => smooth(1000, 1700, x) * (0.75 + 0.25 * Math.cos(x * 0.004)) + 0.05 }));
  K.taso(4, (c) => {
    const yb = yS(4) + 2;
    const f = (x) => 0.06 + smooth(560, 1350, x) * (0.62 + 0.22 * Math.cos(x * 0.0052 + 1) + 0.12 * Math.cos(x * 0.013));
    K.vaara(c, { x0: -2000, x1: 3400, y: yb, h: 210, vari: P.harju, valoVari: P.harjuValo, valo: 3, profiili: f, alas: 2 });
    for (let i = 0; i < 40; i++) {
      const x = 660 + i * 52 + 40 * (hash(i * 3.3) - 0.5), hh = 210 * f(x);
      if (hh < 25 || hash(i * 9.1) < 0.18) continue;                      // aukkoja harjulla
      K.manty(c, { x, y: yb - hh + 18, h: 60 + 95 * hash(i * 5.7) ** 0.7, siemen: i + 1, tuuli: tuuliK(1.0) * 0.4 + (i % 6 === 2 ? 1.2 * en(Q.b5, 0.1, 1.0) : 0), vari: P.manty, valoVari: P.harjuValo, valo: 0.05 });
    }
  });
  // harjun heijastus veteen
  K.taso(3.98, (c) => {
    const yb = yS(4) + 2;
    c.fillStyle = 'rgba(70,45,80,0.22)'; c.beginPath(); c.moveTo(400, yb);
    for (let x = 400; x <= 3400; x += 20) { const f = 0.06 + smooth(560, 1350, x) * (0.62 + 0.22 * Math.cos(x * 0.0052 + 1) + 0.12 * Math.cos(x * 0.013)); c.lineTo(x + 4 * Math.sin(vaihe * 0.8 + x * 0.05), yb + 210 * f * 0.55); }
    c.lineTo(3400, yb); c.closePath(); c.fill();
  });

  // laituri (maailma) ja aalto
  K.maailma(1.2, (c) => {
    K.laituri(c, { keski: LAITURI.keski, leveys: LAITURI.leveys, korkeus: LAITURI.korkeus, kansi: P.kansi, kansiV: P.kansiV, kylki: P.kylki, tolppa: P.tolppa, rako: P.rako, lankut: 34 });
    // lähestyvä aalto (aksentti_A_002): vaalea harja kulkee laiturin päätä kohti
    const dt = V.roiske.t - t;
    if (dt > 0 && dt < 0.9) {
      const e = smooth(0.9, 0.5, dt), D = 1.0 + 0.55 * (dt / 0.9);
      const [x0, y] = K.p3(HAHMO.X - 260, 0, D), [x1] = K.p3(HAHMO.X + 140, 0, D), k = K.p3(0, 0, D)[2];
      c.globalAlpha = e; c.fillStyle = P.vaahto; c.beginPath();
      c.moveTo(x0, y); c.quadraticCurveTo((x0 + x1) / 2, y - 9 * k, x1, y); c.quadraticCurveTo((x0 + x1) / 2, y + 3 * k, x0, y); c.fill(); c.globalAlpha = 1;
    }
    // rengas laiturin tolpasta veteen (aksentti_B_004): laajenee ja haalistuu 1.8 s
    const rv = (t - Q.b4) / 1.8;
    if (rv > 0 && rv < 1) {
      const [rx, ry] = K.nakyma(kamera(Q.b4, S, V).x + 330, yS(2.0), 2.0), rk = K.p3(0, 0, 2.0)[2], r = (40 + 190 * rv) * rk;
      c.strokeStyle = P.vaahtoValo; c.globalAlpha = 0.85 * (1 - rv); c.lineWidth = Math.max(2.5, 5 * rk * (1 - rv));
      c.beginPath(); c.ellipse(rx, ry, r, r * 0.16, 0, 0, 2 * Math.PI); c.stroke(); c.globalAlpha = 1;
    }
    // veden viivojen värinä laiturin juuressa (parina_ehdokas_002, 17.8 Hz -> hidastettu värinä)
    if (parE > 0) for (let i = 0; i < 7; i++) {
      const [vx, vy, vk] = K.p3(HAHMO.X + 40 + 30 * i, 0, 0.85 + 0.03 * (i % 3));
      c.fillStyle = i % 2 ? P.vesiTumma : P.vaahtoValo;
      c.fillRect(vx - 40 * vk + 4 * parE * Math.sin(t * 17.8 * 0.5 + i * 1.7), vy + 2 * vk * (i % 3), 80 * vk, Math.max(1.6, 3 * vk));
    }
  });
  // vene on jo selällä (V2.3: hän myöhästyi): kaukana vedessä, ajelehtii pois; aksentti_B_002 = keinahdus
  K.taso(2.4, (c) => {
    const y = yS(2.4), kolhu = en(Q.b2, 0.12, 1.1), keinu = 0.03 * Math.sin(vaihe * 0.9) * (0.5 + amp) + 0.05 * kolhu * Math.sin(10 * (t - Q.b2));
    ell(c, 640 - 6 * vaihe, y + 6, 190, 4, 'rgba(60,40,75,0.28)');
    K.vene(c, { x: 640 - 6 * vaihe, y: y + 4 + 3 * Math.sin(vaihe * 0.9 + 1), l: 300, keinu, vari: P.vene, variV: P.veneV, sisa: P.veneSisa });
  });

  // pieni kaislatupas veneen vieressä: nytkähtää cuessa aksentti_B_003
  K.taso(0.9, (c) => {
    const y = yS(0.9) + 4;
    K.kaislat(c, { x0: 1010, x1: 1070, y, h: 70, n: 7, siemen: 21, taipuma: 0.3 * tuuliK(0.2) + 0.9 * en(Q.b3, 0.12, 0.9), vari: P.kaisla });
  });

  // pyörä laiturin päässä (Kullervo tarttuu siihen lopussa)
  const Hh = HAHMO.korkeus, apuK = (X, D) => K.p3(X, LAITURI.korkeus, D);
  const pyoraX = HAHMO.X + 12;                                 // pyörä seisoo laiturin pään takana (D 1.045), hän juoksee sen eteen
  K.maailma(1.05, (c) => {
    const [bx, by, bk] = apuK(pyoraX, 1.045);
    piirraPyora(c, { x: bx, y: by, korkeus: Hh * bk, suunta: -1, vaihe: 0, osa: 'kaikki' });
  });

  // Kullervo: juoksee laituria (askel per isku), pysähtyy päähän, 1a-1b-1c ja kortti, nauru, pyörä
  K.maailma(1.0, (c) => {
    const N = V.N(t), Dv = 1 - (V.kStop - N) * V.dDaskel, Xv = HAHMO.X - JUOKSU.laituriKulma * (1 - Dv);
    const [px, py, pk] = apuK(Xv, Dv);
    const paino = smooth(V.tStop - 0.1, V.tStop + 0.9, t) * (1 - smooth(V.t1b - 0.3, V.t1b + 0.5, t));
    const nousu = smooth(V.t1b + 0.9, V.t1b + 2.4, t) * (1 - smooth(V.t1c - 0.25, V.t1c + 0.5, t));
    const lasku = smooth(V.t1c - 0.25, V.t1c + 0.8, t) * (1 - smooth(V.tLoppu + 0.3, V.tLoppu + 2.5, t));
    const w = (d) => 0.3 + 0.6 * V.tuuliH(t - d);
    const isku6 = en(Q.b6, 0.1, 0.6);
    K.valo.reuna = 0.55 + 0.35 * en(Q.ask, 0.35, 1.5);
    let pose = { ...ASENNOT.tuulessa, paino, nousu, lasku };
    const nauru = S.ennakoi([V.roiske.t], t, { ennen: 0.05, jalkeen: 2.6, muoto: 'kosini' });
    const nytk = V.naurunIskut.length ? S.ennakoi(V.naurunIskut, t, { ennen: 0.12, jalkeen: 0.4, muoto: 'kosini' }) : 0;
    // käsivarret aukeavat tuuleen (taso), nojaus (cresc_aalto_003), vilkaisu renkaaseen (B_004)
    const aukeaa = clamp((V.taso(t) - 0.45) / 0.35, 0, 1) * smooth(V.tLoppu + 0.5, V.tLoppu + 2.5, t) * (1 - smooth(V.roiske.t - 0.4, V.roiske.t + 0.2, t));
    const nojaa = smooth(V.tC - 0.3, V.tC + 1.0, t) * (1 - smooth(V.roiske.t - 0.2, V.roiske.t + 0.8, t));
    if (aukeaa > 0.001) pose = sekoitaAsento(pose, TOIMINNOT.tasapaino(1, { kallistus: 0.5 * nojaa }), 0.55 * aukeaa);
    pose.kaanto = (pose.kaanto ?? 0.62) - 0.3 * en(Q.b4, 0.5, 1.4);
    // kortti: ulos taskusta ja maiseman eteen (1b), rintataskuun (1c)
    const kk = smooth(V.t1b - 0.3, V.t1b + 1.0, t) * (1 - smooth(V.t1c - 0.1, V.t1c + 1.2, t));
    if (kk > 0.001) pose = sekoitaAsento(pose, { ...TOIMINNOT.kortti(1), nousu: pose.nousu, paino: pose.paino }, kk);
    // juoksu: askelvaihe = N / 2 (kaksi askelta = yksi sykli), liukuu seisoma-asentoon pysähdyksen jälkeen
    const juoksuK = 1 - smooth(V.tStop, V.tStop + 0.7, t);
    if (juoksuK > 0.001) pose = sekoitaAsento(pose, juoksuAsento(N / 2), juoksuK);
    // nauru
    if (nauru > 0.02) {
      const A0 = ASENNOT.laulaa.ilme;
      pose = { ...pose, ilme: { ...A0, luomiAukko: lerp(0.6, 0.3, nauru), suuAukko: 0.8 * nauru, suuLeveys: 0.85 * nauru, suuKaari: 0.9 * nauru, kulmaSisa: -0.05, katseY: 0, kulmaKurtistus: 0 },
        paa: pose.paa - 10 * nauru - 5 * nytk, kaula: pose.kaula - 4 * nauru, olat: (pose.olat || 0) + 0.18 * nytk * nauru };
    }
    // pyörä: käsi tarttuu ohjaustankoon (kurkotus -> ote B_006:ssa)
    const ote = smooth(V.tKurkotus, V.tOte + 0.1, t);
    if (ote > 0.001) pose = { ...pose, ikE: [1.15, 4.45, 100, ote], kE: lerp(pose.kE ?? 0, 1.5, ote) };
    pose = { ...pose, korttiKuva: korttiKuvaKehoon({ valittu: 1 }) };
    K.hahmo(c, { x: px, y: py, korkeus: Hh * pk, suunta: -1, asento: pose, tuuli: w(0), tuuliHelma: Math.min(1, w(0.55) + 0.5 * isku6), tuuliTukka: Math.min(1, w(0.2) + 0.4 * isku6),
      varjoLeike: kansiLeikeEkr });
  });

  // sisäkuva (1b): kortti ja peukalo ruudussa 1 rinnakkain todellisen maiseman kanssa (sama sommitelma: aurinko vasemmalla, harju oikealla, laituri)
  const ik = smooth(V.t1b - 0.2, V.t1b + 0.7, t) * (1 - smooth(V.t1c, V.t1c + 0.8, t));
  if (ik > 0.001) {
    if (!K._korttiPatch) { const n0 = K.nakyy; K.nakyy = (D) => D === KORTTI_D || n0(D); K._korttiPatch = true; }
    K.maailma(KORTTI_D, (c) => {
      const wx = 1295, wy = 38, ww = 590, wh = 430, el = V.tuuliV.paikka(t);
      c.save(); c.globalAlpha = ik; c.translate(0, (1 - ik) * -40);
      c.beginPath(); c.roundRect(wx, wy, ww, wh, 22); c.fillStyle = 'rgba(14,20,36,0.55)'; c.fill(); c.clip();
      const o = { x: wx + ww / 2 + 2 * Math.sin(el * 2), y: wy + wh * 0.44, leveys: 505, kulma: 0.02 + 0.006 * Math.sin(el * 1.4), valittu: 1, puristus: 0 };
      piirraKortinKadet(c, { ...o, vaihe: 'taka' }); piirraKorttiEsine(c, o); piirraKortinKadet(c, { ...o, vaihe: 'etu' });
      c.restore();
      c.save(); c.globalAlpha = ik; c.strokeStyle = 'rgba(255,243,212,0.85)'; c.lineWidth = 3; c.beginPath(); c.roundRect(wx, wy + (1 - ik) * -40, ww, wh, 22); c.stroke(); c.restore();
    });
  }

  // roiskeverho (aksentti_A_002): nousee hänen eteensä vyötärön korkeudelle (ruudulla) ja putoaa; kultainen vastavalossa
  const u = t - V.roiske.t;
  if (u > 0 && u < ROISKE.kesto) K.taso(ROISKE.D, (c) => {
    const [xJ, yJ] = jalat(K), hH = HAHMO.korkeus, yw = yS(ROISKE.D) - 4;
    const ks = ROISKE.D / (ROISKE.D - K.s);                                    // tason skaala ruudulla (px -> 1/ks)
    const vyo = K.nakyma(xJ, yJ - ROISKE.vyotaro * hH, HAHMO.D);              // vyötärö ruudulla -> roisketason y
    const yb = Math.min(yw, K.tasolle([0, 1100], ROISKE.D)[1]);              // verho nousee rajauksen alareunasta (tai vedestä)
    const Hmax = Math.max(40, yb - K.tasolle(vyo, ROISKE.D)[1]) * (0.85 + 0.25 * V.roiske.voima);
    const kayra = (uu, T) => (uu < ROISKE.nousu ? 1 - (1 - uu / ROISKE.nousu) ** 2 : Math.max(0, 1 - ((uu - ROISKE.nousu) / (T - ROISKE.nousu)) ** 2));
    const n = 24, x0 = xJ - hH * 0.3, x1 = xJ + hH * 0.22;
    const korkeus = (i) => { const T = ROISKE.kesto * (0.85 + 0.15 * hash(i * 2.7)); return Hmax * Math.sin(Math.PI * i / (n - 1)) ** 0.7 * (i % 2 ? 1 : 0.8) * (0.8 + 0.2 * hash(i * 5.1)) * kayra(u, T); };
    const pois = 1 - smooth(ROISKE.kesto * 0.8, ROISKE.kesto, u);
    const reuna = (k) => {   // pehmeä kruunu: kärjet pyöristettyinä kaarina pisteiden välissä
      const q = []; for (let i = 0; i < n; i++) q.push([lerp(x0, x1, i / (n - 1)), yb - korkeus(i) * k]);
      c.beginPath(); c.moveTo(x0, yw + 400); c.lineTo(q[0][0], q[0][1]);
      for (let i = 1; i < n - 1; i++) c.quadraticCurveTo(q[i][0], q[i][1], (q[i][0] + q[i + 1][0]) / 2, (q[i][1] + q[i + 1][1]) / 2);
      c.lineTo(q[n - 1][0], q[n - 1][1]); c.lineTo(x1, yw + 400); c.closePath();
    };
    c.globalAlpha = 0.92 * pois;
    reuna(1); c.fillStyle = P.vaahtoValo; c.fill();                           // kultainen reuna (vastavalo)
    c.save(); reuna(1); c.clip(); c.translate(2.5 / ks, 3 / ks); reuna(1); c.fillStyle = P.vaahto; c.fill(); c.restore();
    reuna(0.55); c.fillStyle = P.vaahtoV; c.fill();                           // verhon tiheä alaosa
    // pisarat: ballistisesti, venyneet liikkeen suuntaan, koko ruudulla 3-6 px
    for (let i = 0; i < 16; i++) {
      const hx = hash(i * 1.9 + 3), hv = hash(i * 3.7 + 1), T = ROISKE.kesto * (0.6 + 0.4 * hv), v = u / T;
      if (v >= 1 || v <= 0) continue;
      const x = lerp(x0, x1, hx) + (hx - 0.5) * hH * 0.35 * v, y = yb - Hmax * (0.9 + 0.5 * hv) * 4 * v * (1 - v);
      const r = (2 + 3 * hash(i * 7.3)) / ks;
      c.fillStyle = hv > 0.5 ? P.vaahtoValo : P.vaahto; c.beginPath(); c.ellipse(x, y, r, r * (1 + 1.5 * Math.abs(1 - 2 * v)), 0, 0, 2 * Math.PI); c.fill();
    }
    c.globalAlpha = 1;
  });

  // etuala: koivu vasemmalla, kaislat kulmissa (kehyksenä)
  K.taso(0.42, (c) => K.koivu(c, { x: 105, y: 1180, h: 1250, siemen: 4, tuuli: tuuliK(0.5) * 0.6, runko: P.koivu, runkoV: P.koivuV, laikku: P.laikku, lehti: P.lehti, lehtiValo: P.lehtiValo }));
  K.taso(0.34, (c) => {
    K.kaislat(c, { x0: 1480, x1: 2000, y: 1100, h: 300, n: 34, siemen: 2, taipuma: tuuliK(0.3), vari: P.kaisla });
    K.kaislat(c, { x0: -40, x1: 360, y: 1100, h: 230, n: 26, siemen: 9, taipuma: tuuliK(0.4), vari: P.kaisla });
  });
  K.taso(0.3, (c) => K.kaislat(c, { x0: 1620, x1: 2050, y: 1110, h: 380, n: 16, siemen: 5, taipuma: tuuliK(0.2), vari: P.kaisla2, paksuus: 1.3 }));
}

const kortti = teeKortti({
  id: 'k02', otsikko: 'Saimaa · heinäkuu', paletti: P,
  valo: { kohti: [-0.85, -0.45], vari: '#FFD9A0', varjo: '#3A2C48', heitto: [0.45, 0.22], reuna: 0.55, savy: 0.1 },
  horisontti: HOR, vesiraja: VR,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
