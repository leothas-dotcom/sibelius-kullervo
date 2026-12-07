// k13 "Ensilumi" – versio 3 (käsikirjoitus v3 K13, §3.8). Kirjasto: visual/kortti.js, kortti: kortti_esine.js.
// Sama lampi kuin K12. HAN EI HALUA MITAAN (ainoa hetki, kun hän ei yritä): aurinko murtautuu (aksentti_A_039), hän nostaa kasvot valoon ja
// sitten kämmenen; pitää sitä ojossa koko pidetyn soinnun (pitkat H3). Hiutale laskeutuu kämmenelle ehjänä, pizzicatot ovat hiutaleita jotka
// putoavat veteen renkaiksi. Joutsenen varjo pyyhkii yli (aksentti_A_040), hiutale sulaa. Sitten matalat jouset + fagotit: pilvi palaa,
// valo kylmenee, lampi jäätyy reunoilta. Hän tajuaa, että on joulukuu (rytmin vaihto), ottaa kortin (ruutu 7), vilkaisee ja kävelee pois
// (katsoo jo vasemmalle, joten kääntymistä ei tarvita: sama suunta, jalat iskuihin).
// VARJO lasketaan auringosta ja hahmon paikasta joka ruudussa (K.valo.heitto), ei kiinteänä; himmenee kun aurinko peittyy.
// Käyttö: visual/index.html?kohtaus=k13
//
// ANKKURITAULUKKO (CLAUDE.md 1)
//   kuvan tapahtuma / liike                           | cue / kanava                                      | aikavakio
//   -- viisi musiikkikerrosta --
//   1 PULSSI: hänen askeleensa kävelyssä               | tahdin_alut (aloitus) + iskut (yksi askel per isku) | Hermite, alku nopeudesta 0
//     kortin nosto ja lasku                            | tahdin_alut (tV+0.8 jälkeen 1. ja 2.)             | nousu 0.9 s ennen 1., lasku 0.85 s 2. jälkeen
//   2 MELODIA: hymy (epäröivä teema, ensin vähän)      | sivuteema_b_3 .. fermaatti_028                    | smooth; syvenee f28:ssa 2.2 s
//     katse/pää: aurinkoon, kämmeneen, joutsenta, korttiin| aksentti_A_039, korkea_askel_042, aksentti_A_040  | 1.4 / 2.2 / 0.7 s
//   3 BASSO/maa: pilven eteneminen, valon jäähtyminen, jään kasvu | S.voima(0.3+matala) (matalat jouset), dim_aalto_031 .. loppu; jää tasanne_021 .. loppu | massa 2 kitka 1.5
//   4 SOITIN: jouset = lumi ja tuuli (orkesteri_aanekkyys S.voima); fagotit+matalat = pilvi ja jää (yllä)
//             huilu/korkea = kiiltopylvään välke (S.pehmea korkea) ja hengitys (hartiat) | korkea              | 0.15 / 0.8 s ; 0.6 / 1.4 s
//             kayratorvet, muut_vasket: ≈0 tutissa, ei käytetä; puupuhaltimet ≈0 → teemaesiintymä sivuteema_b_3 kantaa; jouset_pizz heikko → cuet kantavat
//   5 PIDETYT: kämmen ojossa pidetyn soinnun ajan      | pitkat H3 (388.7–405.7) alku .. loppu             | nousu tIn → sbA+0.6, lasku loppu+2 s
//              reunavalo tukassa kasvaa                 | fermaatti_027                                     | 1.5 s
//   -- cuet --
//   valo: pilven varjon reuna pakenee kaukaa lähelle    | aksentti_A_039                                    | 0.9 s (kova raja)
//   tuuli, sara, vesi (kaislat nykäisevät)              | korkea_isku_ehdokas_023 (S.ennakoi), orkesteri    | gauss 1.6 s
//   kamera sisään + sulka alkaa leijua                  | korkea_askel_042 .. tasanne_020 / fermaatti_028   | integroitu orkesteri
//   hengitys / ele                                      | korkea_pois_011, korkea_askel_043, korkea_sisaan_012 (korkea-kanava) | 0.6 / 1.4 s
//   kämmen ojentuu, kamera lähikuvaan                   | tasanne_020                                       | smooth
//   hiutale kämmenelle, ehjänä; sulka veteen            | fermaatti_028 alku .. loppu                       | 1.2 s
//   hiutale putoaa veteen renkaaksi (6 kpl)             | aksentti_B_129,130,131,132,133 + subito_f_019     | putoaa 2.4 s tasaisella vauhdilla, rengas 1.8 s
//   joutsenen varjo hahmon yli, hiutale sulaa           | aksentti_A_040                                    | 1.1 s
//   kämmen laskee                                       | korkea_askel_043 / pitkat.loppu                   | 2 s
//   pilvi etenee, aurinko peittyy, valo kylmenee        | dim_aalto_031 (tyyntyy) .. loppu, matalat jouset  | S.voima
//   lampi jäätyy reunoilta (lähi- ja kaukoranta)        | tasanne_021 .. loppu                              | S.voima
//   hän tajuaa joulukuun (kulmat ylös, silmät auki)     | rytmi_vaihto-kanavan huippu (rytmin vaihto 409.46) | 0.6 s
//   jään halkeama kaukorannalta                         | matala_askel_021                                  | 0.3 s
//   kamera: laaja, sisään, puoli, kortti, kävely        | yllä olevat                                       | smooth
// Pisin väli ilman tekoa: noin 2.5 s (pidetty kämmen on teko; hengitys, hymy, katse jatkuvat).
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { TOIMINNOT, piirraKeho, kavely, sekoitaAsento } from '../keho.js';
import { ILMEET, sekoita as sekoitaIlme } from '../hahmo.js';
import { korttiKuvaKehoon } from './kortti_esine.js';

const HOR = 520, VR = 780;
const HK = 240, HX = 260;                       // hahmo rannalla (viitetaso), kasvot vasemmalle aurinkoa kohti
const ASKEL = 4.4 * HK / 7.5;                   // kävelysykli (kaksi askelta) px: jalat eivät liu'u
const ZOOM = { keski: 2.1, lahi: 5.4, puoli: 2.7, kortti: 9, kavely: 2.2 };
const VALO = 0.9;                               // valon reunan kulku kaukaa lähelle (s)
const AURINKO = [430, 400];
const ZS = 900, VARJO_PIT = 1.6;                // auringon etäisyys taakse (maan tasossa) ja varjon pituus korkeutta kohti
const HIUTALE_T = 2.4, RENGAS_T = 1.8;
const RENGAS_PAIKAT = [[-40, 1.35], [110, 1.5], [-120, 1.3], [20, 1.6], [-60, 2.0], [-250, 2.8]];   // [X, D] aikajärjestyksessä

const P = {
  tausta: '#2E2C30',
  taivas: ['#E9DCC0', '#F3E7CC', '#FAF0DA', '#FFF7E6'], aurinko: '#FFFBF0', kehat: ['#FBEFD2', '#F5E2B8'],
  pilvi: '#CFC6B8', pilviV: '#A9A7A8', pilviReuna: '#FFF4DC',
  metsa: '#4E4F55', metsaLumi: '#F4F0E6', harju: '#8F8C90',
  vesi: ['#FBF1DC', '#EADFC6', '#CFC8B8', '#A9ABAA', '#8F9499'], kiilto: '#FFFBF0',
  lumi: '#F6F3EC', lumiV: '#BFC6CF', ruoho: '#8A7A5C',
  kaisla: '#3E3B38', sulka: '#FFFFFF',
  harmaa: { taivas: ['#7D8794', '#98A0A6', '#B3B2A8', '#C7BFA9'], vesi: ['#B9B4A3', '#99A0A3', '#7D8893', '#66717D', '#56616C'], lumi: '#B9BCBC', metsa: '#3F474F', harju: '#5E6670' },
};

const KORTTI_KUVA = korttiKuvaKehoon({ valittu: 7, kaydyt: [1, 2, 3, 4, 5, 6], kuluma: 0.6, vari: 'talvi' });

function valmistele(S) {
  const ta = (id) => { const c = S.cue(id); return c.t ?? c.alku; };
  const tA = ta('aksentti_A_039'), tIn = ta('korkea_askel_042'), tT20 = S.cue('tasanne_020').alku, tT21 = S.cue('tasanne_021').alku;
  const f27 = S.cue('fermaatti_027'), f28 = S.cue('fermaatti_028'), tA40 = ta('aksentti_A_040'), tLoppu = ta('subito_f_020');
  const dim = S.cue('dim_aalto_031'), tMatala = ta('matala_askel_021');
  const sb = S.teemaEsiintymat('sivuteema_b').find((e) => e.id === 'sivuteema_b_3');
  const pk = (S.ev.pitkat || []).find((p) => p.midi === 59 && p.kesto > 10 && Math.abs(p.alku - tA) < 2) || { alku: tA + 0.7, loppu: tA40 };
  const pizz = S.cuet('aksentti_B').filter((c) => c.aika > tA && c.aika < tLoppu).map((c) => c.aika).concat([ta('subito_f_019')]).sort((a, b) => a - b);
  // rytmin vaihto: rytmi_vaihto-kanavan huippu A_040:n jälkeen
  let tV = tA40, aV = -1;
  for (let x = tA40; x <= tLoppu; x += 0.02) { const a = S.kanava('rytmi_vaihto', x); if (a > aV) { aV = a; tV = x; } }
  const tahdit = (S.ev.tahdin_alut || []).filter((x) => x >= tV + 0.8), b1 = tahdit[0], b2 = tahdit[1], b3 = tahdit[2];
  const isk = (S.ev.iskut || []).filter((x) => x > b3 + 0.1).slice(0, 3);
  // kävelyn askelvaihe: solmut b3 (v=0) ja kolme iskua (v = 0.5 per isku); Hermite, alun tangentti 0 (inertia)
  const KT = [b3, ...isk], KV = KT.map((_, i) => 0.5 * i), n = KT.length - 1;
  const KM = KT.map((_, i) => (i === 0 ? 0 : i === n ? (KV[i] - KV[i - 1]) / (KT[i] - KT[i - 1]) : (KV[i + 1] - KV[i - 1]) / (KT[i + 1] - KT[i - 1])));
  const vk = (t) => {
    if (t <= KT[0]) return 0;
    if (t >= KT[n]) return KV[n] + KM[n] * (t - KT[n]);
    let i = 0; while (t > KT[i + 1]) i++;
    const h = KT[i + 1] - KT[i], u = (t - KT[i]) / h, u2 = u * u, u3 = u2 * u;
    return (2 * u3 - 3 * u2 + 1) * KV[i] + (u3 - 2 * u2 + u) * h * KM[i] + (-2 * u3 + 3 * u2) * KV[i + 1] + (u3 - u2) * h * KM[i + 1];
  };
  const hx = (t) => 960 + HX - vk(t) * ASKEL;
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const et = S.voima((t) => 0.3 + A(t), { massa: 3, kitka: 1.5 });
  const G = (t) => et.paikka(t);
  const osuus = (a, b, t) => clamp((G(t) - G(a)) / Math.max(G(b) - G(a), 1e-6), 0, 1);
  const pil = S.voima((t) => 0.3 + S.kanava('matala', t), { massa: 2, kitka: 1.5 });
  const osuusP = (a, b, t) => clamp((pil.paikka(t) - pil.paikka(a)) / Math.max(pil.paikka(b) - pil.paikka(a), 1e-6), 0, 1);
  const lumiV = S.voima((t) => 0.5 + A(t), { massa: 1, kitka: 0.8 });
  const vaihe = S.voima((t) => 0.1 + 0.6 * A(t), { massa: 1.5, kitka: 1 });
  const hk = S.pehmea('korkea', 0.6, 1.4), hengitys = (t) => clamp(hk(t) * 1.6, 0, 1);
  const valke = S.pehmea('korkea', 0.15, 0.8);
  return { tA, tIn, tT20, tT21, f27, f28, tA40, tLoppu, dim, tMatala, pk, sbA: sb ? sb.alku : tA + 4.7, pizz, tV, b1, b2, b3, hx, vk, G, osuus,
    pilviP: (t) => osuusP(dim.alku, tLoppu, t), jaa: (t) => Math.pow(osuusP(tT21, tLoppu, t), 2), lumiV, vaihe, hengitys, valke };
}

// hahmon asento (puhdas t:n funktio)
function asento(V, t) {
  const kv = smooth(V.tIn, V.sbA + 0.6, t) * (1 - smooth(V.pk.loppu, V.pk.loppu + 2.0, t));   // kämmen ojossa pidetyn soinnun ajan
  const base = TOIMINNOT.kammen(kv);
  let a = base;
  const h = V.hengitys(t);
  const alas0 = 1 - smooth(V.tA, V.tA + 1.4, t);                                              // ennen valoa pää painuksissa
  const ylos = smooth(V.tA, V.tA + 1.4, t) * (1 - smooth(V.tIn, V.tIn + 2.2, t));              // kasvot aurinkoon, sitten kämmeneen
  const joutsen = smooth(V.tA40, V.tA40 + 0.7, t) * (1 - smooth(V.tV - 0.6, V.tV + 0.2, t));  // katse seuraa joutsenta
  a.paa = base.paa + 10 * alas0 - 14 * ylos - 12 * joutsen;
  a.kaula = base.kaula - 4 * ylos - 4 * joutsen;
  a.olat = (a.olat || 0) + 0.06 * (h - 0.5);
  a.s2 += 2 * (h - 0.5);
  // kortti (ruutu 7): nousee taskusta, saapuu ensimmäiselle tahdinalulle, laskee toisen jälkeen
  const kk = smooth(V.b1 - 0.9, V.b1, t) * (1 - smooth(V.b2, V.b2 + 0.85, t));
  if (kk > 0.001) {
    const kp = { ...TOIMINNOT.kortti(1), nousu: 0, paino: 0 }, keep = {};
    for (const k of ['lx', 'ly', 'lk', 'jE', 'jT', 'zT', 'zE']) keep[k] = a[k];
    a = sekoitaAsento(a, kp, kk); Object.assign(a, keep);
    a.korttiKuva = KORTTI_KUVA;
  }
  // kävely: sama suunta kuin katse, askeleet iskuihin
  const w = smooth(V.b2 + 0.7, V.b3 + 0.5, t);
  if (w > 0.001) a = sekoitaAsento(a, kavely(V.vk(t)), w);
  // ilme
  const hymyA = 0.35 * smooth(V.sbA, V.f28.alku, t) + 0.65 * smooth(V.f28.alku, V.f28.alku + 2.2, t);
  const hymy = hymyA * (1 - smooth(V.tA40, V.tA40 + 1.2, t));
  let il = { ...ILMEET.lepo, kulmaSisa: -0.05, kulmaUlko: 0.05, kulmaKurtistus: 0, luomiAukko: lerp(0.42, 0.34, kv) - 0.08 * ylos, alaluomiJannitys: 0.2, katseX: 0.1,
    katseY: lerp(0.05, 0.6, kv) - 0.45 * ylos - 0.45 * joutsen, suuKaari: 0.05 + 0.22 * hymy, suuAukko: 0.04, poskiJannitys: 0.1 + 0.25 * hymy };
  const r = smooth(V.tV - 0.1, V.tV + 0.5, t) * (1 - smooth(V.b1 - 0.3, V.b1 + 0.2, t));   // tajuaa joulukuun
  il = sekoitaIlme(il, ILMEET.ihmetys, 0.7 * r);
  if (kk > 0.001) il = sekoitaIlme(il, TOIMINNOT.kortti(1).ilme, kk);
  il = sekoitaIlme(il, { ...ILMEET.paatos, katseY: 0, kulmaKurtistus: 0.2, luomiAukko: 0.6, suuKaari: -0.1 }, 0.5 * w);
  a.ilme = il;
  return a;
}
let MITTA = null;
function luut(V, t) {   // kämmenen ja suun kohta (viitetason kuvakoordinaatit): piirretään pieneen kanvakseen näkymättä
  MITTA = MITTA || new OffscreenCanvas(4, 4).getContext('2d');
  MITTA.setTransform(1, 0, 0, 1, -5000, -5000);
  return piirraKeho(MITTA, { x: V.hx(t), y: VR, korkeus: HK, suunta: -1, asento: asento(V, t) });
}

function kamera(t, S, V) {
  const k = luut(V, t), hx = V.hx(t), suu = k.suuKuva || [hx, VR - HK * 0.85], kam = k.otteet ? k.otteet.E : suu;
  const lz = (a, b, e) => Math.exp(lerp(Math.log(a), Math.log(b), e));
  const mix = (a, b, e) => ({ x: lerp(a.x, b.x, e), y: lerp(a.y, b.y, e), zoom: lz(a.zoom, b.zoom, e) });
  const mid = [(suu[0] + kam[0]) / 2, (suu[1] + kam[1]) / 2];
  const st0 = { x: 960, y: 540, zoom: 1 };
  const st1 = { x: 960 + HX - 60, y: VR - HK * 0.55, zoom: ZOOM.keski };
  const st2 = { x: mid[0] - 20, y: mid[1] - 10, zoom: ZOOM.lahi * (1 + 0.05 * V.osuus(V.f28.alku, V.tA40, t)) };
  const st3 = { x: hx - 30, y: VR - HK * 0.62, zoom: ZOOM.puoli };
  const st4 = { x: kam[0] - 5, y: kam[1] - 14, zoom: ZOOM.kortti };
  const st5 = { x: hx - 120, y: VR - HK * 0.55, zoom: ZOOM.kavely };
  let c = mix(st0, st1, smooth(0, 1, V.osuus(V.tIn, V.tT20, t)));
  c = mix(c, st2, smooth(0, 1, V.osuus(V.tT20, V.f28.alku, t)));
  c = mix(c, st3, smooth(0, 1, V.osuus(V.tA40 + 0.6, V.tV, t)));
  c = mix(c, st4, smooth(V.b1 - 1.4, V.b1 - 0.1, t));
  c = mix(c, st5, smooth(V.b2 - 0.1, V.b2 + 1.3, t));
  return { x: c.x, y: c.y, zoom: c.zoom, kehys: 0 };
}

const mixV = (a, b, k) => {
  if (k <= 0) return a; if (k >= 1) return b;
  const h = (s) => [1, 3, 5].map((i) => parseInt(s.slice(i, i + 2), 16)), A = h(a), B = h(b);
  return '#' + A.map((v, i) => Math.round(lerp(v, B[i], k)).toString(16).padStart(2, '0')).join('');
};
const sm = (D, e, w) => { const x = Math.log(D / e) / w; return smooth(-1, 1, x); };   // 1 kun D >> e

function lumihiutale(c, x, y, r, rot, alfa) {
  c.save(); c.translate(x, y); c.rotate(rot); c.globalAlpha = alfa; c.lineCap = 'round';
  for (const [vari, lw] of [['rgba(120,138,160,0.75)', Math.max(1.4, r * 0.34)], ['#FFFFFF', Math.max(0.8, r * 0.18)]]) {
    c.strokeStyle = vari; c.lineWidth = lw; c.beginPath();
    for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; c.moveTo(0, 0); c.lineTo(Math.cos(a) * r, Math.sin(a) * r); const m = 0.55 * r; c.moveTo(Math.cos(a) * m, Math.sin(a) * m); c.lineTo(Math.cos(a + 0.5) * m * 1.25, Math.sin(a + 0.5) * m * 1.25); }
    c.stroke();
  }
  c.restore();
}

function piirra(K, t, S, V) {
  const lv = V.lumiV.paikka(t), vaihe = V.vaihe.paikka(t);
  const yS = (D) => K.horisontti + (K.vesiraja - K.horisontti) / D;
  // valo: auki (A_039) ja pilven myötä kylmenevä; lit 0..1 per syvyys
  const u = t - V.tA, reuna = u < 0 ? 1e9 : u >= VALO ? 0.2 : 60 * Math.pow(1 - u / VALO, 3) + 0.2 * (1 - u / VALO) + 0.2;
  const pP = V.pilviP(t), tummaReuna = 400 * Math.pow(0.2 / 400, pP);
  const lit = (D) => sm(D, reuna, 0.08) * (1 - sm(D, tummaReuna, 0.9));
  const pilviXL = lerp(2300, 60, pP), pilviL = 1300;
  const aurinkoNakyy = smooth(380, 640, pilviXL);                       // pilven vasen reuna ohittaa auringon
  const jaa = V.jaa(t);

  K.taso(100, (c) => {
    const l = lit(100), T = P.taivas.map((v, i) => mixV(P.harmaa.taivas[i], v, l));
    K.taivas(c, { kaistat: [{ y: 0, vari: T[0] }, { y: 190, vari: T[1] }, { y: 330, vari: T[2] }, { y: 440, vari: T[3] }] });
  });
  K.taso(80, (c) => {
    const a = lit(80) * aurinkoNakyy; if (a < 0.01) return;
    c.globalAlpha = a;
    K.kiekko(c, { x: AURINKO[0], y: AURINKO[1], r: 46, vari: P.aurinko, kehat: [{ r: 2.2, vari: P.kehat[0] }, { r: 3.6, vari: P.kehat[1] }] });
  });
  // pilvipankki ylhäällä
  const pilviY = (x) => 300 + 40 * Math.sin(x * 0.004) + 30 * Math.sin(x * 0.011 + 1) - (x < 900 ? 40 * smooth(900, 300, x) : 0);
  K.taso(70, (c) => {
    const l = lit(70);
    c.fillStyle = mixV('#8A929B', P.pilvi, l); c.beginPath(); c.moveTo(-1500, -200); c.lineTo(3500, -200); c.lineTo(3500, 250);
    for (let x = 3500; x >= -1500; x -= 60) c.lineTo(x, pilviY(x));
    c.closePath(); c.fill();
    if (l > 0.5) { c.globalAlpha = (l - 0.5) * 2; c.strokeStyle = P.pilviReuna; c.lineWidth = 7; c.beginPath(); for (let x = -1500; x <= 1500; x += 60) (x === -1500 ? c.moveTo(x, pilviY(x)) : c.lineTo(x, pilviY(x))); c.stroke(); c.globalAlpha = 1; }
    for (const [x, y, l2, k, s] of [[1500, 120, 900, 50, 2], [2300, 200, 700, 40, 5]]) K.pilvi(c, { x, y, l: l2, k, siemen: s, vari: mixV('#9AA0A6', P.pilvi, l), varjo: mixV('#7E8790', P.pilviV, l) });
  });
  // pilvi joka palaa ja peittää auringon (dim_aalto_031 .. loppu)
  if (pP > 0.001) K.taso(75, (c) => {
    K.pilvi(c, { x: pilviXL + pilviL / 2, y: 392, l: pilviL, k: 80, siemen: 3, vari: '#8D959E', varjo: '#6F7883' });
    K.pilvi(c, { x: pilviXL + pilviL * 0.9, y: 330, l: 800, k: 60, siemen: 8, vari: '#98A0A8', varjo: '#78818B' });
  });
  // lampi peilinä + jää
  K.maailma(50, (c) => {
    const rajat = [[60, 0], [4.5, 1], [2.6, 2], [1.6, 3], [1.2, 4]];
    for (const [D, i] of rajat) { const y = D > 50 ? K.p3(0, 0, 1e4)[1] : K.p3(0, 0, D)[1]; c.fillStyle = mixV(P.harmaa.vesi[i], P.vesi[i], lit(D)); c.fillRect(-4000, y, 12000, 5000); }
    const y6 = K.p3(0, 0, 6)[1], k6 = K.p3(0, 0, 6)[2];
    c.fillStyle = lit(6) > 0.5 ? 'rgba(90,88,96,0.35)' : 'rgba(40,48,56,0.3)'; c.beginPath(); c.moveTo(-4000, y6);
    for (let X = -12000; X <= 20000; X += 300) { const x = K.p3(X, 0, 6)[0]; c.lineTo(x, y6 + (52 + 14 * Math.sin(X * 0.002)) * k6 * 0.9); }
    c.lineTo(8000, y6); c.closePath(); c.fill();
    const kiiltoA = lit(5) * aurinkoNakyy;
    if (kiiltoA > 0.01) {
      const sx = K.nakyma(AURINKO[0], AURINKO[1], 80)[0], valke = 0.55 + 0.45 * clamp(V.valke(t) * 1.8, 0, 1);   // huilu = valo korkealla
      c.globalAlpha = kiiltoA * valke;
      for (let i = 0; i < 40; i++) {
        const D = 1 / (0.17 + 0.7 * ((i + 0.5) / 40) ** 1.2); if (!K.nakyy(D)) continue;
        const [, y, k] = K.p3(0, 0, D), pak = Math.max(1.1, 1.8 * k), hw = (28 + 40 / D) * Math.min(k, 3) * 0.5;
        for (let j = 0; j < 2; j++) { const hs = hash(i * 13.3 + j * 5.9); c.fillStyle = P.kiilto; const x = sx + (hs - 0.5) * 2 * hw + Math.sin(vaihe * (0.5 + hs) + i) * hw * 0.15; c.fillRect(x - hw * 0.25, y - pak * 0.6, hw * 0.5, pak * 1.2); }
      }
      c.globalAlpha = 1;
    }
    // jää kasvaa rannoilta (tasanne_021 .. loppu)
    if (jaa > 0.004) {
      const li = lit(2), vari = mixV('#B7C4D1', '#E6EEF4', li), kant = mixV('#9DB0C4', '#FFFFFF', li), dx = 110;
      const reunaJ = (Df, y0, X0, X1) => { const pts = []; for (let X = X0; X <= X1; X += dx) pts.push(K.p3(X, 0, Df(X))); return pts; };
      const taytto = (pts, pohjaD) => {
        const a = K.p3(pts.X0, 0, pohjaD), b = K.p3(pts.X1, 0, pohjaD);
        c.fillStyle = vari; c.beginPath(); c.moveTo(a[0], a[1]); pts.p.forEach((q) => c.lineTo(q[0], q[1])); c.lineTo(b[0], b[1]); c.closePath(); c.fill();
        c.strokeStyle = kant; c.lineJoin = 'miter'; c.lineWidth = Math.max(1.2, 2.2 * pts.p[0][2]); c.beginPath(); pts.p.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.stroke();
      };
      const X0 = -9000, X1 = 12000;
      const lahi = (X) => 1.08 + 0.8 * jaa * (0.55 + 0.45 * hash(Math.floor((X - X0) / dx) * 1.7 + 3));
      const kauko = (X) => 6 - 1.4 * jaa * (0.55 + 0.45 * hash(Math.floor((X - X0) / dx) * 2.3 + 9));
      taytto({ X0, X1, p: reunaJ(lahi, 0, X0, X1) }, 1.0);
      // kaukoranta: reuna alaspäin, täyttö kaukorannan viivaan
      { const p = reunaJ(kauko, 0, X0, X1), a = K.p3(X0, 0, 6), b = K.p3(X1, 0, 6);
        c.fillStyle = vari; c.beginPath(); c.moveTo(a[0], a[1]); p.forEach((q) => c.lineTo(q[0], q[1])); c.lineTo(b[0], b[1]); c.closePath(); c.fill();
        c.strokeStyle = kant; c.lineWidth = Math.max(1.2, 2.2 * p[0][2]); c.beginPath(); p.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.stroke(); }
      // halkeama kaukorannan jäällä (matala_askel_021): yksi viiva kasvaa 0.3 s:ssa
      const cu = clamp((t - V.tMatala) / 0.3, 0, 1);
      if (cu > 0) {
        const Xc = -100, pts = [[Xc, 6], [Xc + 70, 5.4], [Xc - 40, 4.9], [Xc + 50, 4.4]], m = 1 + cu * 3;
        c.strokeStyle = 'rgba(70,88,110,0.8)'; c.lineWidth = Math.max(1, 1.8 * K.p3(0, 0, 5)[2]); c.beginPath();
        for (let i = 0; i < pts.length; i++) { const f = clamp(m - i, 0, 1); if (f <= 0) break; const q = K.p3(pts[i][0], 0, pts[i][1]); i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]); void f; }
        c.stroke();
      }
    }
    // hiutaleet ja sulka osuvat veteen: renkaat (pizzicatot)
    const rengas = (X, D, tt, koko) => {
      const v = (t - tt) / RENGAS_T; if (v <= 0 || v >= 1 || !K.nakyy(D)) return;
      const [x, y, k] = K.p3(X, 0, D), r = koko * k * (0.2 + v), a = 1 - v, li = lit(D) > 0.3;
      const el = (oy, vari, lw) => { c.strokeStyle = vari; c.lineWidth = lw; c.beginPath(); c.ellipse(x, y + oy, r, r * 0.16 * (1.6 / D), 0, 0, 2 * Math.PI); c.stroke(); };
      el(1.6 * k, 'rgba(100,114,134,' + (0.55 * a).toFixed(3) + ')', Math.max(1, 2.4 * k * a));
      el(0, li ? 'rgba(255,252,240,' + (0.95 * a).toFixed(3) + ')' : 'rgba(225,230,235,' + (0.7 * a).toFixed(3) + ')', Math.max(0.9, 2 * k * a));
    };
    V.pizz.forEach((tt, i) => { const [X, D] = RENGAS_PAIKAT[i % RENGAS_PAIKAT.length]; rengas(X, D, tt, 55); });
    rengas(-80, 1.5, V.f28.alku, 60);   // sulka
  });
  // vastaranta: lumen peittämä havumetsä
  K.taso(7, (c) => K.vaara(c, { x0: -2500, x1: 5000, y: yS(7) + 2, h: 70, siemen: 4, vari: mixV(P.harmaa.harju, P.harju, lit(7)), valoVari: mixV(P.harmaa.harju, P.metsaLumi, lit(7)), valo: 3, alas: 2 }));
  K.taso(6, (c) => (c.beginPath(), c.rect(-9e3, -9e3, 3e4, 9e3 + yS(6) + 2), c.clip(),
    K.metsanreuna(c, { x0: -2500, x1: 5000, y: yS(6) + 2, h: 64, siemen: 9, vari: mixV(P.harmaa.metsa, P.metsa, lit(6)), valoVari: mixV(P.harmaa.metsa, P.metsaLumi, lit(6)), valo: 4, tiheys: 1.3 })));
  // lumi (jouset = maa)
  const lumi = (c, D, n, koko, siemen) => K.lumi(c, { t: lv, n, siemen, tuuli: 0.15, nopeus: 26 / D, koko, x0: -900, x1: 2900, y0: -300, y1: 1300, vari: mixV('#D7DBDC', P.lumi, lit(D)) });
  K.taso(4, (c) => lumi(c, 4, 260, 1.4, 3));
  // ranta: lumen peittämä ruohokaista
  K.maailma(1.1, (c) => {
    const l = lit(1.1);
    const a = K.p3(0, 0, 1.14)[1]; c.fillStyle = mixV('#8E9294', P.lumiV, l); c.fillRect(-4000, a, 12000, 3000);
    const b = K.p3(0, 0, 1.06)[1]; c.fillStyle = mixV(P.harmaa.lumi, P.lumi, l); c.fillRect(-4000, b, 12000, 3000);
    c.strokeStyle = P.ruoho; c.lineWidth = 1.3; c.beginPath();
    for (let i = 0; i < 90; i++) { const X = -1600 + 4000 * hash(i * 2.3), D = 1.03 + 0.12 * hash(i * 5.1); if (!K.nakyy(D)) continue; const [x, y, k] = K.p3(X, 0, D), h = (10 + 14 * hash(i)) * k; c.moveTo(x, y); c.lineTo(x + 2 * k, y - h); }
    c.stroke();
  });
  // putoavat hiutaleet (pizzicatot): tasainen vauhti, osuu veteen täsmälleen cuehetkellä
  K.maailma(1.25, (c) => {
    V.pizz.forEach((tt, i) => {
      const w = tt - t; if (w < 0 || w > HIUTALE_T) return;
      const [X, D] = RENGAS_PAIKAT[i % RENGAS_PAIKAT.length]; if (!K.nakyy(D)) return;
      const [x, y, k] = K.p3(X, 0, D), e = 1 - w / HIUTALE_T;
      lumihiutale(c, x + (1 - e) * 34 * k * Math.sin(w * 2.6 + i * 2.1), lerp(-60, y, e), 6.5 * k, w * 0.9 + i, 1);
    });
  });
  // sulka leijuu alas (korkea_askel_042 .. fermaatti_028.alku)
  K.taso(1.5, (c) => {
    const t0 = V.tIn, t1 = V.f28.alku, e = clamp((t - t0) / (t1 - t0), 0, 1);
    if (t < t0 || t > t1 + 0.6) return;
    const yW = yS(1.5), x = 880 + 70 * Math.sin(vaihe * 1.7), y = lerp(-60, yW - 4, e), a = 0.5 * Math.sin(vaihe * 1.7 + 1.2);
    c.save(); c.translate(x, y); c.rotate(a); c.fillStyle = P.sulka; c.beginPath(); c.moveTo(0, -16); c.quadraticCurveTo(9, -4, 2, 14); c.lineTo(-1, 14); c.quadraticCurveTo(-7, -2, 0, -16); c.fill();
    c.strokeStyle = '#D8D4CA'; c.lineWidth = 0.8; c.beginPath(); c.moveTo(0, -14); c.lineTo(0.5, 16); c.stroke(); c.restore();
  });

  // Kullervo rannalla
  K.taso(1, (c) => {
    const l = lit(1), hx = V.hx(t);
    K.valo.reuna = lerp(0.35, 1.0, l * smooth(V.f27.alku + 0.5, V.f27.alku + 2.0, t));
    K.valo.savy = lerp(0.05, 0.2, l);
    K.valo.vari = mixV('#C9CDD0', '#FFE9C2', l);
    // varjo auringosta: suunta hahmon paikasta, pituus korkeutta kohti; himmenee kun aurinko peittyy
    const dxs = hx - AURINKO[0], nn = Math.hypot(dxs, ZS);
    K.valo.heitto = [VARJO_PIT * dxs / nn, VARJO_PIT * 0.32 * ZS / nn];
    const sunVis = aurinkoNakyy * lit(80);
    const hArgs = { x: hx, y: VR, korkeus: HK, suunta: -1, asento: asento(V, t), tuuli: 0.08, tuuliHelma: 0.05, tuuliTukka: 0.1, varjoAlfa: lerp(0.12, 0.42, sunVis), varjoPituus: 1 };
    K.hahmo(c, hArgs);
    const k = luut(V, t);
    // hiutale kämmenellä
    if (k.otteet && t > V.f28.alku - 1.2 && t < V.tA40 + 0.8) {
      const [px, py] = k.otteet.E, d = clamp((t - (V.f28.alku - 1.2)) / 1.2, 0, 1), sulaa = 1 - smooth(V.f28.loppu, V.tA40 + 0.6, t);
      const x = px - 2 + 30 * (1 - d) * Math.sin(vaihe * 2), y = py - 6 - 80 * (1 - d), r = 3.2 * sulaa;
      if (r > 0.1) lumihiutale(c, x, y, r, 0.3 + 0.4 * (1 - d), 1);
    }
    // joutsenen varjo (aksentti_A_040)
    const vu = t - V.tA40;
    const joutsenVarjo = (c2, w) => {
      const sl = 0.55 + 0.45 * Math.sin(vu * 5.5), wing = (sgn) => {
        c2.beginPath(); c2.moveTo(14, 0);
        c2.quadraticCurveTo(10, sgn * 40 * sl, -6, sgn * 92 * sl); c2.lineTo(-16, sgn * 86 * sl); c2.lineTo(-14, sgn * 74 * sl); c2.lineTo(-26, sgn * 70 * sl);
        c2.lineTo(-22, sgn * 52 * sl); c2.lineTo(-36, sgn * 44 * sl); c2.quadraticCurveTo(-30, sgn * 16, -34, 0); c2.closePath(); c2.fill();
      };
      c2.beginPath(); c2.ellipse(0, 0, 44 + w, 13 + w, 0, 0, 2 * Math.PI); c2.fill();
      wing(1); wing(-1);
      c2.beginPath(); c2.moveTo(40, -3); c2.lineTo(64, 0); c2.lineTo(40, 3); c2.fill();
      c2.lineCap = 'round'; c2.lineJoin = 'round'; c2.lineWidth = 8 + w;
      c2.beginPath(); c2.moveTo(-40, 0); c2.bezierCurveTo(-70, -6, -92, 6, -118, 0); c2.stroke();
      c2.beginPath(); c2.ellipse(-122, 0, 10 + w, 6 + w, 0, 0, 2 * Math.PI); c2.fill();
      c2.beginPath(); c2.moveTo(-130, -3); c2.lineTo(-146, 0); c2.lineTo(-130, 3); c2.fill();
    };
    const SAVY = 'rgba(78,92,122,0.40)';
    if (vu > -0.8 && vu < 0.9 && k.suuKuva) {
      const [sx, sy] = k.suuKuva, en = 1 - smooth(0.45, 0.9, vu), ea = smooth(-0.8, -0.45, vu), a = en * ea;
      const x = sx + 620 * (-vu / 0.6);
      const oc = (V.oc = V.oc || new OffscreenCanvas(c.canvas.width, c.canvas.height)), o = oc.getContext('2d');
      o.setTransform(1, 0, 0, 1, 0, 0); o.clearRect(0, 0, oc.width, oc.height); o.setTransform(c.getTransform());
      K.hahmo(o, hArgs);
      o.save(); o.globalCompositeOperation = 'source-atop'; o.globalAlpha = a; o.fillStyle = o.strokeStyle = SAVY;
      o.translate(x, sy + 60 + 10 * vu); o.scale(3.2, 3.2); joutsenVarjo(o, 0); o.restore();
      c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.drawImage(oc, 0, 0); c.restore();
      c.save(); c.globalCompositeOperation = 'destination-over'; c.globalAlpha = 0.9 * a; c.fillStyle = c.strokeStyle = SAVY;
      c.beginPath(); c.rect(-3000, VR - 2, 8000, 400); c.clip();
      c.translate(x + 20, VR + 6); c.scale(0.9, 0.9 * 0.12); joutsenVarjo(c, 0); c.restore();
    }
  });
  // lähilumi ja etualan kaislat (tumma kehysmassa)
  K.taso(0.8, (c) => { const a = 1 - smooth(0.35, 0.6, K.s); if (a < 0.01) return; c.globalAlpha = a; lumi(c, 0.8, 160, 2.4, 7); });
  K.taso(0.45, (c) => {
    const aE = 1 - smooth(0.15, 0.33, K.s); if (aE < 0.01) return; c.globalAlpha = aE;
    const isku = S.ennakoi('cue:korkea_isku_ehdokas', t, { ennen: 0.1, jalkeen: 1.6, muoto: 'gauss' });   // tuulenpuuska A_039:n hetkellä
    K.kaislat(c, { x0: 1500, x1: 2300, y: 1200, h: 420, n: 30, siemen: 6, taipuma: 0.1 * Math.sin(vaihe * 0.5) + 0.12 * isku, vari: P.kaisla });
    K.kaislat(c, { x0: -300, x1: 200, y: 1200, h: 300, n: 18, siemen: 11, taipuma: 0.1 * Math.sin(vaihe * 0.5 + 1) + 0.12 * isku, vari: P.kaisla });
    lumi(c, 0.45, 50, 4, 11);
  });
}

const kortti = teeKortti({
  id: 'k13', otsikko: 'Ensilumi', paletti: P,
  valo: { kohti: [-0.9, -0.3], vari: '#FFE9C2', varjo: '#6F7C90', heitto: [0.7, 0.08], reuna: 0.5, savy: 0.18 },
  horisontti: HOR, vesiraja: VR,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
