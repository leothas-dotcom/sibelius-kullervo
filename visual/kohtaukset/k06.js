// k06 "Saunapuut · elokuu" – postikortti 6 (teema 4: voima ilman mittaa, kaikki mihin hän tarttuu hajoaa; Kalevala 31 ja 35).
// Käyttö: visual/index.html?kohtaus=k06. Kirjasto: visual/kortti.js, keho.js (TOIMINNOT.kirves, soutu, kammen, ASENNOT.kumartuu).
//
// ANKKURITAULUKKO (CLAUDE.md 1)                      ASTE: pieni / SUURI / hiljainen
//   näkyvä asia / vastaanottaja                     | cue / kanava                          | aikavakio
//   kortti reunuksineen, sitten sisään              | cresc_aalto_011                        | häivytys 2.2 s
//   kirves nousee ja iskee (vaihe huippu = isku)    | aksentti_A_006, aksentti_A_007         | ennakoi 0.34 s, paluu 0.7 s
//   [pieni] 006: HALKO halkeaa kahtia + PÖLKKY      | aksentti_A_006                         | puoliskot ballistisesti, lastut 12 kpl
//           (kantopölkky) halkeaa V:ksi
//   [pieni] 007: VARSI katkeaa, terä lentää maahan  | aksentti_A_007                         | terä ja varren pää ballistisesti
//   kirveen varsi, tynkä katseessa                  | fermaatti_007 (puolikuva)              | kamera lähelle 007:ään mennessä
//   hän kävelee pinon luo                           | fermaatti_007 .. fermaatti_008         | matka -> askelkierto
//   PINO kaatuu hitaasti, kolme kerrosta            | fermaatti_008, 009, 010                | gravitaatio 420 px/s2, vierintä
//   hän kääntyy ja menee veneelle                   | fermaatti_009 .. aksentti_A_008        | smoothstep, askelkierto matkasta
//   [SUURI] 008: HANKA (haka) murtuu, airo irti     | aksentti_A_008                         | veto huippuu cuessa (ennakoi 0.5 s)
//   [SUURI] 009: AIRO katkeaa, ulompi puoli kelluu  | aksentti_A_009                         | puoliskot ballistisesti, kelluu
//   [SUURI] 010: TOINEN AIRO katkeaa                | aksentti_A_010                         | sama
//   [SUURI] 011: TUHTO halkeaa, hän painuu          | aksentti_A_011                         | puoliskot kallistuvat 0.4 s
//   [SUURI] 012: LAITA antaa periksi, vesi sisään   | aksentti_A_012                         | aukko, suihkut 2 s, vene vajoaa 2.5 s
//   vene ajelehtii rantaan, hän astuu maihin        | cresc_kaari_003 (kanava voima)         | jousi/orkesteri_aanekkyys
//   [SUURI] 013: köli raapii kiveä, vene rantaan    | aksentti_A_013                         | pölypuuskat, keula nousee 0.6 s
//   [SUURI] 014: laiturin TOLPPA katkeaa, laituri   | aksentti_A_014                         | kallistus 1.3 s, tolpan pää putoaa
//           kallistuu
//   [hiljainen] hän katsoo käsiään, kumartuu        | aksentti_A_014 .. dim_aalto_012        | smoothstep
//   [hiljainen] airon palat vierekkäin, 2 ryhmää    | dim_aalto_012, korkea_askel_015        | lasku 0.9 s, kitkalla
//   [hiljainen] avoimet kädet lähikuvassa           | korkea_askel_015 .. loppu              | kamera, kämmenet ylös
//   kädet avautuvat täysin                          | aksentti_B_052                         | kämmen 3 -> 4 (0.8 s)
//   vesi, kaislat, savu, ruoho elävät               | orkesteri_aanekkyys (voima, taso)      | S.voima massa 1.5 kitka 1
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT, TOIMINNOT, kavely, sekoitaAsento, piirraKeho } from '../keho.js';

const HOR = 500, VR = 720;
const FIGH = 250, H = FIGH / 7.5;
const GY = 790;                           // piha: jalkojen y
const BX = 1262, XC = BX - 4 * H;         // pölkyn paikka ja hakkaajan paikka (isku x+4H)
const SHED_Y = 748;                       // vajan ja pinon pohja
const WL = 734, BL = 480, XB0 = 700;      // vene: vesiviiva, pituus, lähtöpaikka
const RANTA = 1060;                       // rantakivet ja ruohon reuna
const PIER = { x0: 540, x1: 1045, deck: 692, pivot: 1040, tolppa: 640 };
const XPILE = 1470, XPILE_R = 1700;
const STRIDE = 4.4 * H;                   // kävelysykli (kaksi askelta) px
const G = 900;                            // painovoima ballistiikassa px/s2

const P = {
  tausta: '#1F302C',
  taivas: ['#86B0A4', '#CDD8AE', '#EFDCA6'], aurinko: '#FFF0C0', kehat: ['#F8E6B0', '#EDD494'], pilvi: '#EADBB2', pilviV: '#A8BEA2',
  vesi: ['#E2D8A0', '#A5B994', '#709E8C', '#4A7F78', '#336369'], vesiValo: 'rgba(255,244,205,0.55)', vesiTumma: 'rgba(24,60,64,0.30)',
  metsa2: '#5F8B6C', metsa2V: '#CCD8A0', metsa: '#2F5B49', metsaV: '#B9CC8A',
  ruoho: '#7F9D58', ruohoV: '#B3C26C', ruoho2: '#5F7F47', kivi: '#8C8F86', kiviV: '#B8BAAE', kiviT: '#5A5F5B',
  vaja: '#6C5E4D', vajaV: '#8A7A64', katto: '#3A403E', kattoV: '#7C837C', pylvas: '#4B3F33',
  halko: '#E6C98E', halkoV: '#C9A465', halkoR: '#B58B4E', kuori: '#6E5538', pölkky: '#8E7552', pölkkyV: '#5E4A33',
  terä: '#B9BFC1', teräV: '#7C8588', vartta: '#9A7C52',
  kansi: '#B79C6C', kansiV: '#7C6B4B', sivu: '#5A4A3A', tolppa: '#3F3326',
  vene: '#EDE3CF', veneV: '#A89883', veneS: '#5B4B3C', laita: '#C9A872', laitaV: '#8E7650', tuhto: '#B89A62', airo: '#D2B27A', airoV: '#8E7248',
  sade: '#F3F1DE', pisara: '#F4F0D8', vaahto: '#F7F4E2',
  manty: '#22403A', kaisla: '#243B34', kaisla2: '#3F5A44', rengas: 'rgba(250,244,214,0.8)',
};

const puls = (t, tc, ennen, jalkeen) => (t < tc ? smooth(tc - ennen, tc, t) : 1 - smooth(tc, tc + jalkeen, t));
const rot = (c, x, y, a, f) => { c.save(); c.translate(x, y); c.rotate(a); f(c); c.restore(); };
// ballistiikka: alku (x0,y0), nopeus (vx,vy), maa (y), kulmanopeus w, kitka tau -> {x,y,a,maassa}
function ball(u, o) {
  const { x0, y0, vx, vy, maa, w = 0, tau = 0.25 } = o;
  const disc = vy * vy + 2 * G * (maa - y0), tl = (-vy + Math.sqrt(Math.max(disc, 0))) / G;
  if (u <= tl) return { x: x0 + vx * u, y: y0 + vy * u + 0.5 * G * u * u, a: w * u, maassa: false, tl };
  const a1 = w * tl, aT = Math.round(a1 / (Math.PI / 2)) * (Math.PI / 2), v = u - tl;
  return { x: x0 + vx * tl + vx * tau * (1 - Math.exp(-v / tau)), y: maa, a: lerp(a1, aT, smooth(0, 0.3, v)), maassa: true, tl };
}

function valmistele(S) {
  const c = (id) => S.cue(id).t, A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const V = {
    t0: S.aikaAnkkurista('t03'), t1: S.aikaAnkkurista('paatos'),
    tIn: c('cresc_aalto_011'), t6: c('aksentti_A_006'), t7: c('aksentti_A_007'),
    f7: c('fermaatti_007'), f8: c('fermaatti_008'), f9: c('fermaatti_009'), f10: c('fermaatti_010'),
    a8: c('aksentti_A_008'), a9: c('aksentti_A_009'), a10: c('aksentti_A_010'), a11: c('aksentti_A_011'), a12: c('aksentti_A_012'),
    a13: c('aksentti_A_013'), a14: c('aksentti_A_014'), d12: c('dim_aalto_012'), k15: c('korkea_askel_015'), b52: c('aksentti_B_052'),
    A,
    vaihe: S.voima((t) => 0.15 + A(t), { massa: 1.5, kitka: 1 }),
    taso: S.pehmea('orkesteri_aanekkyys', 0.6, 2.5),
    tuuliV: S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 }),
    savu: S.voima((t) => 0.25 + A(t), { massa: 2, kitka: 1.5 }),
    ajelu: S.voima((t) => 0.3 + A(t), { massa: 3, kitka: 1.5 }),
  };
  V.rowCues = [V.a8, V.a9, V.a10, V.a11, V.a12];
  V.ajeluF = (t) => V.ajelu.paikka(t);
  V.ajeluO = (a, b, t) => clamp((V.ajeluF(t) - V.ajeluF(a)) / Math.max(V.ajeluF(b) - V.ajeluF(a), 1e-6), 0, 1);
  // kamera-avaimet: saapumisaika, paikka, zoom, lähdön viive
  const HAND = [XC + 1190 - 1128 + 70, GY - 3.4 * H];
  V.avaimet = [
    { t: V.t0, P: [960, 540], z: 1 },
    { t: V.tIn, P: [960, 540], z: 1, viive: 0 },
    { t: V.t7, P: [XC + 55, GY - 2.2 * H], z: 3.0, viive: 0.0 },
    { t: V.f7, P: [XC + 40, GY - 4.2 * H], z: 4.6, viive: 0.4 },
    { t: V.f8, P: [1330, GY - 2.6 * H], z: 2.4, viive: 1.0 },
    { t: V.f10, P: [1400, GY - 2.5 * H], z: 2.3, viive: 0.2 },
    { t: V.a8, P: [830, 690], z: 2.2, viive: 0.0 },
    { t: V.a12, P: [XB0 + 50, 700], z: 2.4, viive: 0.0 },
    { t: V.a13, P: [900, 690], z: 1.75, viive: 1.0 },
    { t: V.a14 + 0.6, P: [900, 690], z: 1.75, viive: 0.0 },
    { t: V.k15, P: [1170, GY - 3.0 * H], z: 3.4, viive: 0.0 },
    { t: V.t1, P: [1160, GY - 3.7 * H], z: 4.2, viive: 0.5 },
  ];
  return V;
}

function kamera(t, S, V) {
  const K = V.avaimet;
  let i = 0; while (i + 1 < K.length && t >= K[i + 1].t) i++;
  const a = K[i], b = K[Math.min(i + 1, K.length - 1)];
  let e = 1;
  if (b.t > a.t) { const u = clamp((t - a.t) / (b.t - a.t), 0, 1), h = Math.min(0.8, (b.viive || 0) / (b.t - a.t)); e = smooth(h, 1, u); }
  if (t >= K[K.length - 1].t) e = 1;
  const ref = (t >= K[K.length - 1].t) ? K[K.length - 1] : null;
  const z = ref ? ref.z : Math.exp(lerp(Math.log(a.z), Math.log(b.z), e));
  const x = ref ? ref.P[0] : lerp(a.P[0], b.P[0], e), y = ref ? ref.P[1] : lerp(a.P[1], b.P[1], e);
  return { x, y, zoom: z, kehys: 1 - smooth(V.tIn, V.tIn + 2.2, t) };
}

// ---------------------------------------------------------------- hahmon tila (puhdas aikafunktio)
function hahmo(t, V) {
  const yRantaan = GY;
  // 1. hakkaus ja tynkä
  const chop = t < V.f7 + 1.9;
  if (t < V.f7 + 1.9) {
    const v = Math.max(puls(t, V.t6, 0.34, 0.7), puls(t, V.t7, 0.34, 0.7));
    const tynkaVaihe = lerp(v, 0.92, smooth(V.t7 + 0.6, V.t7 + 2.0, t));
    return { x: XC, y: yRantaan, s: 1, ase: TOIMINNOT.kirves(tynkaVaihe, { katkennut: t >= V.t7 ? 1 : 0 }), varjo: 0.55, kuva: 'kirves' };
  }
  // 2. kävely pinolle
  const walk0 = V.f7 + 1.9, xP = XPILE - 150;
  if (t < V.f8) {
    const e = smooth(walk0, V.f8 - 0.1, t), x = lerp(XC, xP, e);
    return { x, y: yRantaan, s: 1, ase: kavely(((x - XC) / STRIDE)), varjo: 0.55, kuva: 'kavely' };
  }
  // 3. kurottaa pinoon (tyhjin käsin), pino kaatuu
  const kurotus = V.f9 + 0.3;
  if (t < kurotus + 0.4) {
    const e = smooth(V.f8, V.f8 + 0.8, t) * (1 - smooth(kurotus - 0.2, kurotus + 0.4, t));
    return { x: xP, y: yRantaan, s: 1, ase: TOIMINNOT.kammen(e), varjo: 0.55, kuva: 'kammen' };
  }
  // 4. kävelee veneelle (vasemmalle)
  const ts = kurotus + 0.4, tSeat = V.a8 - 0.3, xSeat = XB0 + 8;
  if (t < tSeat) {
    const e = smooth(ts, tSeat, t), x = lerp(xP, XB0 + 5, e);
    const ph = (xP - x) / STRIDE;
    const ase = kavely(-ph * -1 + 0);
    return { x, y: lerp(yRantaan, WL - 2, smooth(tSeat - 1.1, tSeat, t)), s: -1, ase: kavely(ph), varjo: 0.5 * (1 - smooth(tSeat - 1.1, tSeat, t)), kuva: 'kavely' };
  }
  // 5. soutaa (vene liikkuu: yB, sink hoitaa piirto)
  const tOut = V.a12 + 4.5;
  if (t < tOut) {
    let vaihe = 0;
    for (const rc of V.rowCues) vaihe = Math.max(vaihe, puls(t, rc, 0.5, 0.6));
    if (t > V.a12) vaihe = lerp(vaihe, 0.35, smooth(V.a12 + 0.7, V.a12 + 2.0, t));
    const sit = smooth(tSeat, V.a8 - 0.02, t);
    const sinkTuhto = 0.35 * H * puls(t, V.a11, 0.0001, 0.0001) * 0 + 0;
    let ase = TOIMINNOT.soutu(vaihe, { lauta: false });
    return { x: boatX(t, V) + 5, y: 0, s: 1, ase, varjo: 0, kuva: 'soutu', vaihe, istuu: sit };
  }
  // 6. astuu maihin ja vetää: kävely oikealle (suunta 1), köysi
  const tLand = V.a12 + 10.5;
  const xBoat = (tt) => boatX(tt, V);
  if (t < tLand + 0.001) {
    const e = smooth(tOut, tLand, t), x = lerp(boatX(tOut, V) + 5, 1215, e);
    return { x, y: lerp(WL - 2, GY - 8, smooth(tOut + 1.2, tLand - 0.5, t)), s: 1, ase: kavely((x - XB0) / STRIDE), varjo: 0.5 * smooth(tLand - 1.5, tLand, t), kuva: 'kavely', koysi: true };
  }
  // 7. polvillaan (pieni teko: kädet vetävät kappaleita itseään kohti a13..a14), nousu a14 -> d12+0.3 (>= 1,2 s, jatkuva), sitten käsi ojoon, kämmenet
  const xL = 1215;
  const tUp0 = V.a14, tUp1 = V.d12 + 0.3;                              // nousun alku (tolppa katkeaa) ja loppu (seisoo)
  const nous = smooth(tUp0, tUp1, t);                                  // 0 -> 1, S-käyrä: lähtee hitaasti ja pysähtyy pehmeästi
  const kokoa = smooth(V.a13 + 0.15, V.a14 - 0.1, t);                  // kädet kokoavat (a13 -> a14)
  const hengi = clamp((V.taso(t) - 0.4) / 0.4, 0, 1);                  // hengitys: orkesteri_aanekkyys
  const kum = { ...ASENNOT.kumartuu, ikE: [lerp(1.0, 0.72, kokoa), 0.12, 92, 1], ikT: [lerp(1.15, 0.88, kokoa), 0.12, 92, 1],
    s1: ASENNOT.kumartuu.s1 + 5 * hengi - 6 * kokoa, paa: ASENNOT.kumartuu.paa - 8 * kokoa };
  const oja = Math.max(smooth(tUp1 - 0.15, tUp1 + 0.75, t), smooth(V.k15 + 0.8, V.k15 + 2.2, t));   // käsi ojoon vasta seisten
  const pysty = TOIMINNOT.kammen(oja);
  // laskeutuminen: tLand (askel pysähtyy) -> a13-0.3: kävely -> polvillaan -> kantapäillä -> kumartuu (>= 1,2 s). Suunta kääntyy kantapäillä (vartalo kasassa)
  const tL1 = V.a13 - 0.3, lask = smooth(tLand, tL1, t);
  let suunta = -1, ase;
  const ik = (a, b2, k, key) => {
    const ia = a[key], ib = b2[key];
    if (ia[3] >= 1 && ib[3] >= 1) return ia.map((v, i) => lerp(v, ib[i], k));
    const base = ia[3] >= ib[3] ? ia : ib;
    return [base[0], base[1], base[2], lerp(ia[3], ib[3], k)];
  };
  if (t < tL1) {
    const seg = [kavely((xL - XB0) / STRIDE), ASENNOT.polvillaan, ASENNOT.kantapailla, kum];
    const w = lask * 3, i = Math.min(2, Math.floor(w)), k = w - i;
    ase = sekoitaAsento(seg[i], seg[i + 1], k);
    ase.ikE = ik(seg[i], seg[i + 1], k, 'ikE'); ase.ikT = ik(seg[i], seg[i + 1], k, 'ikT');
    // kääntyminen: vartalon kierto (kaanto) kiertyy ensin vastakkaiseksi (>= 0,5 s), suunta vaihtuu vasta kun kierto on valmis (kuten k05)
    const kf = smooth(0.25, 0.68, lask), kb = ase.kaanto;
    if (lask < 0.68) { ase.kaanto = lerp(kb, -kb, kf); suunta = 1; } else { suunta = -1; }
  } else if (nous <= 0) ase = kum;
  else if (nous >= 1) ase = pysty;
  else {
    // kumartuu -> kantapäillä -> polvillaan -> pysty (paloittain lineaarinen, globaali S-käyrä antaa inertian)
    const seg = [kum, ASENNOT.kantapailla, ASENNOT.polvillaan, pysty];
    const w = nous * 3, i = Math.min(2, Math.floor(w)), k = w - i;
    ase = sekoitaAsento(seg[i], seg[i + 1], k);
    ase.ikE = ik(seg[i], seg[i + 1], k, 'ikE'); ase.ikT = ik(seg[i], seg[i + 1], k, 'ikT');
  }
  const k5 = smooth(V.b52 - 0.2, V.b52 + 0.8, t);
  if (k5 > 0) ase = { ...ase, kE: lerp(ase.kE, 4, k5) };
  return { x: xL, y: GY - 8, s: suunta, ase, varjo: 0.55, kuva: 'kammen' };
}

// veneen x: lähtö, ajelehtii rantaan, vedetään kiville
function boatX(t, V) {
  const drift = 70 * V.ajeluO(V.a12, V.a13 - 3.2, t) * smooth(V.a12, V.a12 + 1.5, t);
  const haul = 50 * smooth(V.a13 - 3.2, V.a13 + 0.9, t);
  return XB0 + drift + haul;
}

// ---------------------------------------------------------------- piirto
function piirra(K, t, S, V) {
  const tuuliK = (viive) => clamp(0.15 + 1.1 * V.tuuliV.paikka(t - viive), -1, 1);
  const vaihe = V.vaihe.paikka(t), amp = clamp((V.taso(t) - 0.4) / 0.4, 0, 1);
  const yS = (D) => HOR + (VR - HOR) / D;
  const hh = hahmo(t, V);
  const veneessa = hh.kuva === 'soutu';
  const bx = boatX(t, V);
  const sink = 16 * smooth(V.a12, V.a12 + 2.5, t) + 4 * smooth(V.a11, V.a11 + 0.5, t);
  const bob = 2.2 * Math.sin(vaihe * 0.9) * (0.5 + amp);
  const yB = WL + sink + bob;
  const keula = 0.05 * puls(t, V.a13 + 0.2, 0.6, 1.5);
  const tilt = 0.012 * Math.sin(vaihe * 0.8 + 1) + keula - 0.006 * smooth(V.a12, V.a12 + 2.5, t);
  const hB = hash;

  // taivas ja aurinko
  K.taso(40, (c) => {
    K.taivas(c, { kaistat: [{ y: 0, vari: P.taivas[0] }, { y: 250, vari: P.taivas[1] }, { y: 400, vari: P.taivas[2] }] });
    K.pilvi(c, { x: 1450, y: 175, l: 520, k: 40, siemen: 3, vari: P.pilvi, varjo: P.pilviV });
    K.pilvi(c, { x: 360, y: 235, l: 380, k: 28, siemen: 9, vari: P.pilvi, varjo: P.pilviV });
  });
  K.taso(30, (c) => K.kiekko(c, { x: 1000, y: 484, r: 34, vari: P.aurinko, kehat: [{ r: 1.9, vari: P.kehat[0] }, { r: 3.0, vari: P.kehat[1] }] }));
  // lampi
  K.maailma(9, (c) => {
    const rajat = [[60, P.vesi[0]], [2.4, P.vesi[1]], [1.35, P.vesi[2]], [0.75, P.vesi[3]], [0.42, P.vesi[4]]];
    for (const [D, vari] of rajat) { const y = D > 50 ? K.p3(0, 0, 1e4)[1] : K.p3(0, 0, D)[1]; c.fillStyle = vari; c.fillRect(-2000, y, 6000, 4000); }
    const sx = K.nakyma(1000, 484, 30)[0];
    for (let i = 0; i < 60; i++) {
      const D = 1 / (0.12 + 3.6 * ((i + 0.5) / 60) ** 1.25);
      if (!K.nakyy(D)) continue;
      const [, y, k] = K.p3(0, 0, D), pak = Math.max(1.2, 2.2 * k);
      for (let j = 0; j < 3; j++) {
        const hs = hash(i * 7.1 + j * 3.3);
        let X = -1400 + 2800 * hash(i * 3.7 + j * 11.1) + vaihe * (18 + 24 * hs) * (j % 2 ? 1 : -0.6);
        X = ((X + 1400) % 2800 + 2800) % 2800 - 1400;
        const x = K.p3(X, 0, D)[0], l = (40 + 90 * hs) * (0.55 + 0.6 * amp) * k;
        c.fillStyle = j % 2 ? P.vesiTumma : P.vesiValo; c.fillRect(x - l / 2, y - pak / 2, l, pak);
      }
      const hw = (24 + 36 / D) * Math.min(k, 3) * 0.6;
      for (let j = 0; j < 2; j++) {
        const hs = hash(i * 13.3 + j * 5.9), x = sx + (hs - 0.5) * 2 * hw + Math.sin(vaihe * (0.6 + hs) + i) * hw * 0.2;
        const l = hw * (0.3 + 0.5 * hash(i * 3 + j)) * (0.7 + 0.5 * amp);
        c.fillStyle = P.aurinko; c.globalAlpha = 0.8; c.fillRect(x - l / 2, y - pak * 0.6, l, pak * 1.2); c.globalAlpha = 1;
      }
    }
  });
  // kaukametsät
  K.taso(7, (c) => { c.beginPath(); c.rect(-3000, -3000, 9000, 3000 + yS(7) + 3); c.clip(); K.metsanreuna(c, { x0: -600, x1: 3000, y: yS(7) + 2, h: 62, siemen: 3, vari: P.metsa2, valoVari: P.metsa2V, valo: 3 }); });
  K.taso(5, (c) => { c.beginPath(); c.rect(-3000, -3000, 9000, 3000 + yS(5) + 3); c.clip(); K.metsanreuna(c, { x0: -600, x1: 3000, y: yS(5) + 2, h: 96, siemen: 8, vari: P.metsa, valoVari: P.metsaV, valo: 3, tiheys: 0.9 }); });
  K.taso(3, (c) => {   // vastaranta ja männyt
    const yb = yS(3) + 2;
    K.vaara(c, { x0: -500, x1: 1000, y: yb + 4, h: 24, siemen: 6, vari: P.ruoho2, valoVari: P.ruohoV, valo: 3, alas: 8 });
    K.manty(c, { x: 150, y: yb + 4, h: 230, siemen: 4, tuuli: tuuliK(1) * 0.4, vari: P.manty, valoVari: P.metsaV, valo: 0.04 });
    K.manty(c, { x: 330, y: yb + 4, h: 170, siemen: 9, tuuli: tuuliK(1.2) * 0.4, vari: P.manty, valoVari: P.metsaV, valo: 0.04 });
  });

  // ---- piha (D=1): ruoho, kivet, vaja, pino
  K.taso(1.04, (c) => {
    // vaja: avoin etuseinä, takaseinä, katto, pylväät
    c.fillStyle = P.vaja; c.fillRect(1400, 560, 540, SHED_Y - 560);
    c.fillStyle = P.vajaV; for (let i = 0; i < 9; i++) c.fillRect(1400, 585 + i * 20, 540, 2);
    c.fillStyle = 'rgba(30,24,18,0.45)'; c.fillRect(1400, 560, 540, SHED_Y - 560);
    c.fillStyle = P.katto; c.beginPath(); c.moveTo(1376, 566); c.lineTo(1960, 540); c.lineTo(1960, 566); c.lineTo(1376, 596); c.closePath(); c.fill();
    c.fillStyle = P.kattoV; c.beginPath(); c.moveTo(1700, 553); c.lineTo(1960, 540); c.lineTo(1960, 566); c.lineTo(1700, 580); c.closePath(); c.fill();
    c.fillStyle = P.pylvas; for (const x of [1412, 1700, 1930]) c.fillRect(x - 7, 566, 14, SHED_Y - 566 + 4);
  });
  // heittovarjot (13b): vaja ja pino. Piirretään ruohon (D 1.0) jälkeen, ennen pinoa; vajan koordinaatit (D 1.04) muunnetaan tähän tasoon.
  K.taso(0.9992, (c) => {
    const kartta = (cc, D1, D2) => {     // taso D1 -> taso D2 (tasainen skaala + siirto), varjon leikkaussuhde säilyy
      const p0 = K.tasolle(K.nakyma(0, 0, D1), D2), px = K.tasolle(K.nakyma(1, 0, D1), D2), py = K.tasolle(K.nakyma(0, 1, D1), D2);
      cc.transform(px[0] - p0[0], 0, 0, py[1] - p0[1], p0[0], p0[1]);
    };
    const maa = (cc) => { cc.rect(1000, SHED_Y - 6, 2200, 700); };   // vain piha (ei vettä)
    c.save(); kartta(c, 1.04, 0.9992);
    K.heittoVarjo(c, { x: 1670, y: SHED_Y, kehys: [1370, 530, 1980, SHED_Y], voima: 0.8 }, (b) => {
      b.fillRect(1400, 560, 540, SHED_Y - 560);
      b.beginPath(); b.moveTo(1376, 566); b.lineTo(1960, 540); b.lineTo(1960, 596); b.lineTo(1376, 596); b.closePath(); b.fill();
      for (const x of [1412, 1700, 1930]) b.fillRect(x - 7, 566, 14, SHED_Y - 566 + 4);
    });
    c.restore();
    // pino: pysyvät hirret (maa = vajan pohja) ja liikkuvat/pudonneet (maa = pihan taso, GY-12)
    const r = 12, ryh = [V.f8, V.f9, V.f10], pysyvat = [], liikkuvat = [];
    for (let row = 0; row < 7; row++) {
      const n = row % 2 ? 7 : 8, x0 = 1470 + (row % 2 ? r : 0), grp = row >= 4 ? 6 - row : -1;
      for (let i = 0; i < n; i++) {
        let x = x0 + i * 2 * r + r, y = SHED_Y - r - row * (r * 1.8), liikkuu = false;
        if (grp >= 0 && t > ryh[grp]) {
          const u = t - ryh[grp] - 0.5 * hash(row * 7 + i * 3) * 0.8;
          if (u > 0) {
            const vx = (hash(row * 3 + i) - 0.35) * 150, w = (hash(i * 5 + row) - 0.5) * 3;
            const maa2 = GY - 20 + 18 * hash(i + row * 2) - 6 * (6 - row);
            const bb = ball(u, { x0: x, y0: y, vx, vy: -20, maa: Math.min(maa2, GY - r + 4 * hash(i)), w, tau: 0.7 });
            x = bb.x; y = bb.y; liikkuu = true;
          }
        }
        (liikkuu ? liikkuvat : pysyvat).push([x, y]);
      }
    }
    const ympyrat = (lista) => (b) => { for (const [x, y] of lista) { b.beginPath(); b.arc(x, y, r, 0, 7); b.fill(); } };
    K.heittoVarjo(c, { x: 1600, y: SHED_Y, kehys: [1440, SHED_Y - 170, 1700, SHED_Y] }, ympyrat(pysyvat));
    if (liikkuvat.length) K.heittoVarjo(c, { x: 1600, y: GY - 12, kehys: [1100, 540, 2000, GY + 20], leike: maa }, ympyrat(liikkuvat));
  });
  // pino: päätypyöreät hirret; kerrokset 0 (alin) .. 6; kolme ylintä putoaa
  K.taso(0.999, (c) => {
    const r = 12, rows = 7, ryh = [V.f8, V.f9, V.f10];
    for (let row = 0; row < rows; row++) {
      const n = row % 2 ? 7 : 8, x0 = 1470 + (row % 2 ? r : 0);
      const grp = row >= 4 ? 6 - row : -1;                              // 6 -> 0, 5 -> 1, 4 -> 2
      for (let i = 0; i < n; i++) {
        let x = x0 + i * 2 * r + r, y = SHED_Y - r - row * (r * 1.8);
        let a = 0;
        if (grp >= 0 && t > ryh[grp]) {
          const u = t - ryh[grp] - 0.5 * hash(row * 7 + i * 3) * 0.8;
          if (u > 0) {
            const vx = (hash(row * 3 + i) - 0.35) * 150, w = (hash(i * 5 + row) - 0.5) * 3;
            const maa = GY - 20 + 18 * hash(i + row * 2) - 6 * (6 - row);
            const bb = ball(u, { x0: x, y0: y, vx, vy: -20, maa: Math.min(maa, GY - r + 4 * hash(i)), w, tau: 0.7 });
            x = bb.x; y = bb.y; a = bb.a;
          }
        }
        c.fillStyle = P.kuori; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill();
        c.fillStyle = P.halko; c.beginPath(); c.arc(x - 1, y - 0.5, r - 2.4, 0, 7); c.fill();
        c.strokeStyle = P.halkoR; c.lineWidth = 1.2; c.beginPath(); c.arc(x - 1, y - 0.5, r * 0.5, a, a + 4.6); c.stroke();
        c.fillStyle = P.halkoR; c.beginPath(); c.arc(x - 1, y - 0.5, 1.6, 0, 7); c.fill();
      }
    }
  });
  // ruoho ja kivet
  K.taso(1.0, (c) => {
    const ranta = (y) => 1030 + Math.max(0, y - SHED_Y) * 0.78;      // rantaviiva vinossa: kauempaa vasemmalle, lähellä oikealle
    c.fillStyle = P.ruoho2; c.beginPath(); c.moveTo(ranta(SHED_Y), SHED_Y - 6); c.lineTo(3000, SHED_Y - 6); c.lineTo(3000, 1300); c.lineTo(ranta(1300), 1300); c.closePath(); c.fill();
    c.fillStyle = P.ruoho; c.beginPath(); c.moveTo(ranta(SHED_Y + 6), SHED_Y + 6); c.lineTo(3000, SHED_Y + 6); c.lineTo(3000, 1300); c.lineTo(ranta(1300), 1300); c.closePath(); c.fill();
    c.fillStyle = P.ruohoV; c.fillRect(ranta(SHED_Y + 6), SHED_Y + 6, 3000, 3);
    c.fillStyle = P.ruoho2; c.beginPath(); c.moveTo(ranta(SHED_Y) - 40, SHED_Y + 6); c.lineTo(ranta(SHED_Y) + 30, SHED_Y + 6); c.lineTo(ranta(1300) + 30, 1300); c.lineTo(ranta(1300) - 60, 1300); c.closePath(); c.fill();
    const kivet = [];
    for (let i = 0; i < 9; i++) { const y = SHED_Y + 4 + i * 6 + 8 * hash(i * 7); kivet.push({ y, x: 1030 + (y - SHED_Y) * 0.78 - 14 - 14 * hash(i) + 10 * (i % 3), r: 9 + 9 * hash(i * 3) }); }
    for (const { x, y, r } of kivet) {                              // kivien heittovarjot (13b), ennen kiviä; maa = kiven alareuna
      const gy0 = y + r * 0.75;
      K.heittoVarjo(c, { x, y: gy0, kehys: [x - r * 1.4 - 2, y - r - 2, x + r * 1.4 + 2, gy0 + 2] }, (b) => { b.beginPath(); b.ellipse(x, y, r * 1.4, r, 0, 0, 7); b.fill(); });
    }
    for (let i = 0; i < 9; i++) {                                  // kivet rannassa
      const { x, y, r } = kivet[i];
      c.fillStyle = P.kivi; c.beginPath(); c.ellipse(x, y, r * 1.4, r, 0, 0, 7); c.fill();
      c.fillStyle = P.kiviV; c.beginPath(); c.ellipse(x + r * 0.25, y - r * 0.2, r * 0.8, r * 0.55, 0, 0, 7); c.fill();
    }
  });

  // ---- pölkky ja halko (hakkuu)
  K.taso(1, (c) => {
    const u6 = t - V.t6, u7 = t - V.t7, yBase = GY, stump = 1.3 * H, logH = 0.9 * H, lw = 0.8 * H;
    // kantopölkky: halkeaa V:ksi iskusta 006
    const e = u6 > 0 ? smooth(0, 0.25, u6) : 0, sw = 0.95 * H;
    // halon palojen, terän ja varren paikat (yhteiset varjolle ja piirrolle)
    const halkoP = (puoli) => {
      const w = lw / 2; let x = BX + puoli * lw * 0.25, y = yBase - stump - logH / 2, a = 0;
      if (u6 > 0) { const b = ball(u6, { x0: x, y0: y, vx: puoli * (150 + 60 * hash(puoli + 3)), vy: -(190 + 40 * hash(puoli + 5)), maa: yBase - w / 2, w: puoli * 6.3, tau: 0.28 }); x = b.x; y = b.y; a = b.a; }
      return { x, y, a };
    };
    const t0x = BX - 0.2 * H, t0y = yBase - stump - 0.3 * H;
    const teraB = u7 > 0 ? ball(u7, { x0: t0x, y0: t0y, vx: 215, vy: -330, maa: yBase - 7, w: 10.5, tau: 0.22 }) : null;
    const varsiB = u7 > 0 ? ball(u7, { x0: t0x + 12, y0: t0y - 10, vx: -170, vy: -240, maa: yBase - 3, w: -7.2, tau: 0.3 }) : null;
    // heittovarjot (13b), ennen esineitä: kantopölkky, halot, terä ja varsi (maa = pölkyn juuri)
    K.heittoVarjo(c, { x: BX, y: yBase, kehys: [BX - sw - 10, yBase - stump - 10, BX + sw + 10, yBase] }, (b) => {
      for (const side of [-1, 1]) rot(b, BX + side * 0.02, yBase, side * 0.075 * e, (cc) => { cc.beginPath(); if (side < 0) { cc.moveTo(-sw, 0); cc.lineTo(-sw * 0.96, -stump); cc.lineTo(0, -stump); cc.lineTo(0, 0); } else { cc.moveTo(0, 0); cc.lineTo(0, -stump); cc.lineTo(sw * 0.96, -stump); cc.lineTo(sw, 0); } cc.closePath(); cc.fill(); });
    });
    if (t < V.t6 + 0.0001 || u6 > 0) {
      K.heittoVarjo(c, { x: BX, y: yBase, kehys: [BX - 420, yBase - 4 * H, BX + 420, yBase + 10] }, (b) => {
        for (const puoli of [-1, 1]) { const p = halkoP(puoli); rot(b, p.x, p.y, p.a, (cc) => cc.fillRect(-lw / 4, -logH / 2, lw / 2, logH)); }
      });
    }
    if (teraB) K.heittoVarjo(c, { x: BX, y: yBase, kehys: [BX - 300, yBase - 8 * H, BX + 500, yBase + 10] }, (b) => {
      rot(b, teraB.x, teraB.y, teraB.a, (cc) => { cc.beginPath(); cc.moveTo(-10, -12); cc.lineTo(8, -14); cc.lineTo(24, 9); cc.lineTo(-4, 11); cc.closePath(); cc.fill(); });
      rot(b, varsiB.x, varsiB.y, varsiB.a, (cc) => { cc.beginPath(); cc.moveTo(-26, -3); cc.lineTo(24, -4); cc.lineTo(20, 4); cc.lineTo(-30, 3); cc.closePath(); cc.fill(); });
    });
    for (const side of [-1, 1]) {
      rot(c, BX + side * 0.02, yBase, side * 0.075 * e, (cc) => {
        cc.beginPath(); if (side < 0) { cc.moveTo(-sw, 0); cc.lineTo(-sw * 0.96, -stump); cc.lineTo(0, -stump); cc.lineTo(0, 0); } else { cc.moveTo(0, 0); cc.lineTo(0, -stump); cc.lineTo(sw * 0.96, -stump); cc.lineTo(sw, 0); } cc.closePath();
        cc.fillStyle = side < 0 ? P.pölkkyV : P.pölkky; cc.fill();
        cc.fillStyle = P.halkoV; cc.fillRect(side < 0 ? -sw * 0.96 : 0, -stump, sw * 0.96, 5);
      });
    }
    if (e > 0) { c.fillStyle = '#2A2118'; c.beginPath(); c.moveTo(BX - 3, yBase - stump + 3); c.lineTo(BX - 0.075 * e * stump - 6 * e, yBase - stump - 1); c.lineTo(BX + 0.075 * e * stump + 6 * e, yBase - stump - 1); c.lineTo(BX + 3, yBase - stump + 3); c.lineTo(BX, yBase - 4); c.closePath(); c.fill(); }
    // halko: pystyssä pölkyn päällä; iskusta kahtia ja sivuille
    const halko = (puoli) => {
      const w = lw / 2, { x, y, a } = halkoP(puoli);
      rot(c, x, y, a, (cc) => {
        cc.fillStyle = puoli < 0 ? P.halkoV : P.halko; cc.fillRect(-w / 2, -logH / 2, w, logH);
        cc.fillStyle = P.kuori; cc.fillRect(puoli < 0 ? -w / 2 : w / 2 - 3, -logH / 2, 3, logH);
        cc.fillStyle = P.halkoR; cc.fillRect(-w / 2, -logH / 2, w, 2);
      });
    };
    if (t < V.t6 + 0.0001 || u6 > 0) { halko(-1); halko(1); }
    // lastut iskusta
    if (u6 > 0 && u6 < 1.4) for (let i = 0; i < 12; i++) {
      const hx = hash(i * 1.7 + 2), hy = hash(i * 2.9 + 1), vx = (hx - 0.5) * 360, vy = -120 - 240 * hy;
      const b = ball(u6, { x0: BX + (hx - 0.5) * 14, y0: yBase - stump - 0.4 * H, vx, vy, maa: yBase - 2, w: (hx - 0.5) * 16, tau: 0.2 });
      c.save(); c.globalAlpha = 1 - smooth(0.9, 1.4, u6); rot(c, b.x, b.y, b.a, (cc) => { cc.fillStyle = i % 2 ? P.halko : P.halkoV; cc.fillRect(-4, -1.2, 8 + 6 * hy, 2.4); }); c.restore();
    }
    // terä ja varren pää (007)
    if (u7 > 0) {
      const b = teraB;
      rot(c, b.x, b.y, b.a, (cc) => {
        cc.fillStyle = P.teräV; cc.beginPath(); cc.moveTo(-10, -12); cc.lineTo(8, -14); cc.lineTo(24, 9); cc.lineTo(-4, 11); cc.closePath(); cc.fill();
        cc.fillStyle = P.terä; cc.beginPath(); cc.moveTo(-10, -12); cc.lineTo(8, -14); cc.lineTo(14, -3); cc.lineTo(-8, -2); cc.closePath(); cc.fill();
        cc.fillStyle = '#4A5054'; cc.beginPath(); cc.ellipse(-3, -2, 3.2, 4.2, 0, 0, 7); cc.fill();
      });
      const b2 = varsiB;
      rot(c, b2.x, b2.y, b2.a, (cc) => { cc.fillStyle = P.vartta; cc.beginPath(); cc.moveTo(-26, -3); cc.lineTo(24, -4); cc.lineTo(20, 4); cc.lineTo(-30, 3); cc.lineTo(-24, 0); cc.closePath(); cc.fill(); });
    }
  });

  // ---- laituri (kallistuu tolpan katketessa)
  K.taso(1, (c) => {
    const u14 = t - V.a14, ang = u14 > 0 ? -0.075 * smooth(0, 1.3, u14) * (1 - 0.06 * Math.exp(-Math.max(0, u14 - 1.3))) : 0;
    // heittovarjot veteen (13b): laiturin vedenpäällinen osa (tolpat, sivu, kansi) ja katkennut tolpan pää; maa = vesiviiva
    K.heittoVarjo(c, { x: PIER.x0, y: WL, kehys: [PIER.x0 - 10, PIER.deck - 20, PIER.x1 + 10, WL], voima: 0.8 }, (b) => {
      b.save(); b.beginPath(); b.rect(PIER.x0 - 20, PIER.deck - 60, PIER.x1 - PIER.x0 + 40, WL - PIER.deck + 60); b.clip();   // vain vesiviivan yläpuoli
      b.translate(PIER.pivot, PIER.deck); b.rotate(ang); b.translate(-PIER.pivot, -PIER.deck);
      for (let x = PIER.x0 + 40; x < PIER.x1; x += 100) { if (Math.abs(x - PIER.tolppa) < 2 && u14 > 0) continue; b.fillRect(x - 6, PIER.deck, 12, WL + 46 - PIER.deck); }
      b.fillRect(PIER.x0, PIER.deck - 3, PIER.x1 - PIER.x0, 25);
      b.restore();
      b.fillRect(PIER.tolppa - 6, WL - 6, 12, 6);
    });
    if (u14 > 0) {
      const pb = ball(u14, { x0: PIER.tolppa + 4, y0: PIER.deck + 26, vx: -48, vy: -30, maa: WL + 14, w: -2.2, tau: 0.5 });
      K.heittoVarjo(c, { x: PIER.tolppa, y: WL + 14, kehys: [PIER.tolppa - 120, PIER.deck - 40, PIER.tolppa + 60, WL + 30], voima: 0.8 }, (b) => rot(b, pb.x, pb.y, pb.a, (cc) => cc.fillRect(-6, -26, 12, 52)));
    }
    c.save(); c.translate(PIER.pivot, PIER.deck); c.rotate(ang); c.translate(-PIER.pivot, -PIER.deck);
    for (let x = PIER.x0 + 40; x < PIER.x1; x += 100) {
      if (Math.abs(x - PIER.tolppa) < 2 && u14 > 0) {   // katennut tolppa: tynkä, yläpää putoaa
        c.fillStyle = P.tolppa; c.fillRect(x - 6, WL - 6, 12, 40);
        continue;
      }
      c.fillStyle = P.tolppa; c.fillRect(x - 6, PIER.deck, 12, WL + 46 - PIER.deck);
    }
    c.fillStyle = P.sivu; c.fillRect(PIER.x0, PIER.deck + 6, PIER.x1 - PIER.x0, 16);
    c.fillStyle = P.kansi; c.fillRect(PIER.x0, PIER.deck - 3, PIER.x1 - PIER.x0, 10);
    c.fillStyle = P.kansiV; c.fillRect(PIER.x0, PIER.deck + 6, PIER.x1 - PIER.x0, 3);
    c.restore();
    if (u14 > 0) {   // tolpan yläpää: kaatuu veteen
      const x = PIER.tolppa, b = ball(u14, { x0: x + 4, y0: PIER.deck + 26, vx: -48, vy: -30, maa: WL + 14, w: -2.2, tau: 0.5 });
      rot(c, b.x, b.y, b.a, (cc) => { cc.fillStyle = P.tolppa; cc.fillRect(-6, -26, 12, 52); cc.fillStyle = '#6B5638'; cc.beginPath(); cc.moveTo(-6, 26); cc.lineTo(-1, 20); cc.lineTo(3, 27); cc.lineTo(6, 22); cc.lineTo(6, 28); cc.lineTo(-6, 28); cc.fill(); });
      if (u14 > 0.35 && u14 < 2.4) for (let r = 0; r < 2; r++) { const uu = u14 - 0.35 - 0.3 * r; if (uu <= 0) continue; const rx = 8 + 60 * Math.pow(uu / 2, 0.6); c.strokeStyle = P.rengas; c.globalAlpha = Math.max(0, 1 - uu / 2); c.lineWidth = 2; c.beginPath(); c.ellipse(x - 40, WL + 18, rx, rx * 0.22, 0, 0, 7); c.stroke(); c.globalAlpha = 1; }
    }
  });

  // ---- vene (+ soutaja, airot, rikkoutumiset)
  const L = BL;
  const gy = (x) => -34 - 12 * Math.max(0, -x / (L / 2)) ** 2 - 4 * Math.max(0, x / (L / 2)) ** 2;
  const GAP = [-L * 0.04, L * 0.2];                                  // laidan rikkoutuva osuus (veneen koordinaatit)
  const u12 = t - V.a12, laitaRikki = u12 > 0;
  const veneRunko = (c, vain) => {
    c.save(); c.translate(bx, yB); c.rotate(tilt);
    c.beginPath(); c.moveTo(-L / 2, gy(-L / 2));
    for (let x = -L / 2; x <= L / 2 + 0.1; x += 20) {
      const g = gy(x); c.lineTo(x, (laitaRikki && x >= GAP[0] && x <= GAP[1]) ? g + 16 + 5 * Math.sin(x * 0.9) : g);
    }
    c.lineTo(L * 0.44, 2); c.quadraticCurveTo(0, 26, -L * 0.43, 2); c.closePath();
    c.fillStyle = P.vene; c.fill();
    c.save(); c.clip(); c.fillStyle = P.veneV; c.beginPath(); c.moveTo(-L, -8); c.lineTo(L, -2); c.lineTo(L, 60); c.lineTo(-L, 60); c.closePath(); c.fill();
    c.fillStyle = P.veneS; c.fillRect(-L, -4, 2 * L, 1.6); c.restore();
    // laita (yläreunan lauta)
    c.strokeStyle = P.laita; c.lineWidth = 7; c.lineCap = 'butt';
    c.beginPath(); let pen = false;
    for (let x = -L / 2; x <= L / 2 + 0.1; x += 20) {
      if (laitaRikki && x > GAP[0] && x < GAP[1]) { pen = false; continue; }
      if (!pen) { c.moveTo(x, gy(x) + 1); pen = true; } else c.lineTo(x, gy(x) + 1);
    }
    c.stroke();
    c.restore();
  };
  const veneMuoto = (cc) => {   // rungon ääriviiva tason koordinaatteina (path; kallistus mukana)
    cc.save(); cc.translate(bx, yB); cc.rotate(tilt); cc.moveTo(-L / 2, gy(-L / 2));
    for (let x = -L / 2; x <= L / 2 + 0.1; x += 20) cc.lineTo(x, gy(x));
    cc.lineTo(L * 0.44, 2); cc.quadraticCurveTo(0, 26, -L * 0.43, 2); cc.closePath(); cc.restore();
  };
  const veneYla = (cc) => {   // rungon vedenpäällinen osa (laidasta vesiviivaan): sinne hahmon varjo voi langeta
    cc.save(); cc.translate(bx, yB); cc.rotate(tilt); cc.moveTo(-L / 2, gy(-L / 2));
    for (let x = -L / 2; x <= L / 2 + 0.1; x += 20) cc.lineTo(x, gy(x));
    cc.lineTo(L * 0.44, 1); cc.lineTo(-L * 0.43, 1); cc.closePath(); cc.restore();
  };
  const bt = (lx, ly) => { const cs = Math.cos(tilt), sn = Math.sin(tilt); return [bx + lx * cs - ly * sn, yB + lx * sn + ly * cs]; };
  // airot
  const seatX = veneessa ? hh.x : boatX(t, V) + 5;
  const lockX = seatX + 1.1 * H, Lo = 3.4 * H;
  const jalkaY = yB - 2 + (u12 > 0 ? 0 : 0);
  const tuhtoPudotus = 0.3 * H * smooth(V.a11, V.a11 + 0.4, t);
  const istuuY = jalkaY + tuhtoPudotus;
  const rowState = () => {
    const ve = hh.vaihe ?? 0, e = ve * ve * (3 - 2 * ve);
    const gE = [seatX + (lerp(1.95, 0.2, e)) * H, istuuY - lerp(2.62, 2.66, e) * H - 0.08 * H * Math.sin(Math.PI * e) * 0];
    const gT = [gE[0] + 0.14 * H, gE[1] - 0.06 * H];
    return { gE, gT };
  };
  const airo = (c, g, lock, kind, tcrack, tone) => {
    // kind: 'E' lähi, 'T' kaukoairo. lock = [x, y] hanka. Kunkin airon tila: ennen 008 napa lukossa; 008 jälkeen vapaa; tcrack jälkeen katki
    const dx = lock[0] - g[0], dy = lock[1] - g[1], dl = Math.hypot(dx, dy) || 1;
    let dir = [dx / dl, dy / dl];
    const u8 = t - V.a8;
    if (u8 > 0) {   // hanka poissa: terä vajoaa (kulma kohti alas), pysyy kädessä
      const e = 1 - Math.exp(-u8 / 0.6), a0 = Math.atan2(dir[1], dir[0]), a1 = Math.atan2(1, 0.25 * (kind === 'E' ? 1 : -1));
      const a = a0 + (a1 - a0) * 0.8 * e; dir = [Math.cos(a), Math.sin(a)];
    }
    const full = Lo, ucr = t - tcrack, cut = 0.55 * full;
    const col = tone ? P.airoV : P.airo, colV = P.airoV;
    const seg = (a, b, w) => { c.strokeStyle = colV; c.lineWidth = w + 2; c.lineCap = 'round'; c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]); c.stroke(); c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]); c.stroke(); };
    const blade = (p, d, len) => {
      const n = [-d[1], d[0]]; c.fillStyle = col; c.strokeStyle = colV; c.lineWidth = 1.5; c.beginPath();
      c.moveTo(p[0] + n[0] * 3.5, p[1] + n[1] * 3.5); c.lineTo(p[0] + d[0] * len + n[0] * 7, p[1] + d[1] * len + n[1] * 7); c.lineTo(p[0] + d[0] * len - n[0] * 7, p[1] + d[1] * len - n[1] * 7); c.lineTo(p[0] - n[0] * 3.5, p[1] - n[1] * 3.5); c.closePath(); c.fill(); c.stroke();
    };
    const brk = ucr > 0;
    const pEnd = brk ? [g[0] + dir[0] * cut, g[1] + dir[1] * cut] : [g[0] + dir[0] * full, g[1] + dir[1] * full];
    seg(g, pEnd, 5);
    if (!brk) blade([g[0] + dir[0] * (full - 30), g[1] + dir[1] * (full - 30)], dir, 36);
    else {   // sirpale kellumaan
      const x0 = pEnd[0], y0 = pEnd[1], vx = (kind === 'E' ? 1 : -1) * 60 + 20;
      const b = ball(ucr, { x0, y0, vx, vy: -80, maa: WL + 16 + (kind === 'E' ? 0 : 6), w: (kind === 'E' ? 1 : -1) * 2.6, tau: 0.8 });
      c.save(); c.translate(b.x, b.y); c.rotate(b.maassa ? Math.atan2(dir[1], dir[0]) * 0.2 + 0.3 * Math.sin(vaihe * 0.7 + (kind === 'E' ? 0 : 2)) : Math.atan2(dir[1], dir[0]) + b.a);
      seg([0, 0], [(full - cut) * 0.5, 0], 5); seg([(full - cut) * 0.5, 0], [full - cut - 30, 0], 5); blade([full - cut - 30, 0], [1, 0], 36); c.restore();
      // katkeamiskohdan sirpaleet
      if (ucr < 0.9) { c.fillStyle = P.halko; for (let i = 0; i < 4; i++) c.fillRect(pEnd[0] + (i - 1.5) * 4 + ucr * 40 * (i - 1.5), pEnd[1] - 5 + ucr * ucr * 200 * (0.6 + hash(i)), 5, 2); }
    }
  };
  // hanka: kaksi tappia laidassa; 008: toinen murtuu ja lentää
  const hanka = (c, kind) => {
    const lx = lockX - (kind === 'T' ? -0.0 : 0), ly0 = (kind === 'E' ? gy(lx - bx) + 1 : gy(lx - bx) - 3);
    const [px, py] = bt(lx - bx, ly0 - 0);
    const u = t - V.a8;
    c.fillStyle = P.tolppa;
    if (kind === 'E') {
      c.fillRect(px - 4, py - 17, 4, 17);
      if (u < 0) c.fillRect(px + 4, py - 17, 4, 17);
      else { const b = ball(u, { x0: px + 6, y0: py - 9, vx: 120, vy: -230, maa: WL + 14, w: 11, tau: 0.3 }); rot(c, b.x, b.y, b.a, (cc) => { cc.fillStyle = P.tolppa; cc.fillRect(-2, -8, 4, 16); cc.fillStyle = P.halko; cc.fillRect(-2, 6, 4, 2); }); c.fillStyle = P.tolppa; c.fillRect(px + 4, py - 5, 4, 5); }
    }
  };

  // far gunwale + far oar (behind figure)
  if (veneessa || t < V.a12 + 4.6) {
    // (kaukolaita piirretään osana runkoa)
  }
  K.taso(1, (c) => {
    if (veneessa) {
      const { gT } = rowState();
      airo(c, gT, [lockX + 0.1 * H, bt(lockX - bx, gy(lockX - bx) - 3)[1]], 'T', V.a10, true);
    }
  });
  // vene runko takaa ja soutaja
  K.taso(1, (c) => {
    // vene on piirretty hahmon takaa; hahmo sitten, sitten lähilaita
    // veneen heittovarjo veteen (13b): rungon vedenpäällinen osa, maa = vesiviiva (yB)
    K.heittoVarjo(c, { x: bx, y: yB, kehys: [bx - L / 2 - 20, yB - 60, bx + L / 2 + 20, yB + 4], voima: 0.7 }, (b) => {
      b.save(); b.beginPath(); b.rect(bx - L, yB - 100, 2 * L, 100 + 2); b.clip(); veneRunko(b); b.restore();
    });
    veneRunko(c);
    // tuhto: poikkilauta; halkeaa 011
    const u11 = t - V.a11;
    const thw = (c2, side) => {
      const x = seatX - 0.2 * H, y = istuuY - 1.2 * H + 0.12 * H;
      const a = u11 > 0 ? side * 0.18 * smooth(0, 0.4, u11) : 0, dx = side * 0.06 * H * (u11 > 0 ? smooth(0, 0.4, u11) : 0);
      rot(c2, x + dx, y, a, (cc) => { cc.fillStyle = P.tuhto; cc.fillRect(side < 0 ? -0.95 * H : 0, -4, 0.95 * H, 8); cc.fillStyle = P.laitaV; cc.fillRect(side < 0 ? -0.95 * H : 0, 1, 0.95 * H, 3); });
    };
    thw(c, -1); thw(c, 1);
    if (u11 > 0 && u11 < 0.8) { c.fillStyle = '#E2C58D'; for (let i = 0; i < 5; i++) c.fillRect(seatX - 0.2 * H + (i - 2) * 4 + (i - 2) * u11 * 30, istuuY - 1.08 * H - 10 * u11 * (1 + hash(i)) + 40 * u11 * u11, 4, 2); }
  });
  K.taso(1, (c) => {
    // vastavalo: aurinko on hänen takanaan ja alempana kuin pää (kuva-y 484), joten kasvot ja etupuoli ovat varjossa ja valo kulkee vain reunaa pitkin valon (oikealle) puolelle
    K.valo.kohti = [0.97, 0.26]; K.valo.vari = '#E3CC98'; K.valo.savy = 0.29; K.valo.reuna = 0.95;
    if (hh.kuva === 'soutu') {
      const e = 1;
      K.hahmo(c, { x: hh.x, y: istuuY, korkeus: FIGH, suunta: hh.s, asento: hh.ase, tuuli: 0.05 + 0.1 * amp, tuuliHelma: 0.05, tuuliTukka: 0.08, varjoAlfa: 0 });
    } else {
      K.hahmo(c, { x: hh.x, y: hh.y, korkeus: FIGH, suunta: hh.s, asento: hh.ase, tuuli: 0.08 + 0.12 * amp, tuuliHelma: 0.08, tuuliTukka: 0.1 + 0.1 * amp, varjoAlfa: hh.varjo });
    }
  });
  // lähilaita: veneen etupuoli peittää sääret; lähiairo; hanka; laidan rikkoutuminen ja suihkut
  K.taso(1, (c) => {
    if (veneessa || t < V.a12 + 4.6) {
      // lähi runko (yläreunan alapuoli) uudestaan hahmon päälle: vain runko-osa laidasta alas
      c.save(); c.beginPath(); c.rect(bx - L / 2 - 20, yB - 60, L + 40, 200); c.clip();
      c.save(); c.translate(bx, yB); c.rotate(tilt);
      c.beginPath(); c.moveTo(-L / 2, gy(-L / 2));
      for (let x = -L / 2; x <= L / 2 + 0.1; x += 20) { const g = gy(x); c.lineTo(x, (laitaRikki && x >= GAP[0] && x <= GAP[1]) ? g + 16 + 5 * Math.sin(x * 0.9) : g); }
      c.lineTo(L * 0.44, 2); c.quadraticCurveTo(0, 26, -L * 0.43, 2); c.closePath();
      c.fillStyle = P.vene; c.fill(); c.clip(); c.fillStyle = P.veneV; c.beginPath(); c.moveTo(-L, -8); c.lineTo(L, -2); c.lineTo(L, 60); c.lineTo(-L, 60); c.closePath(); c.fill();
      c.restore(); c.restore();
      // vesi peittää rungon pinnanalaisen osan (vain rungon muoto, ei suorakaidetta) ja veneen peilikuva vedessä (13b): rungon pystypeilaus vesiviivan ympäri,
      // 8 kaistaa joiden vaakasiirto väreilee (vaihe = sama kanava kuin muu vesi), himmenee syvemmälle
      c.save(); c.beginPath(); c.rect(bx - L, yB + 2, 2 * L, 200); c.clip();
      c.fillStyle = 'rgba(52,104,108,0.55)'; c.beginPath(); veneMuoto(c); c.fill(); c.restore();
      for (let i = 0; i < 8; i++) {
        c.save(); c.beginPath(); c.rect(bx - L / 2 - 40, yB + 2 + i * 6, L + 80, 6); c.clip();
        c.globalAlpha = 0.34 * (1 - 0.1 * i); c.translate(2.2 * Math.sin(vaihe * 0.8 + i * 1.7) * (0.6 + 0.25 * i), 2 * (yB + 2)); c.scale(1, -1);
        veneRunko(c); c.restore();
      }
      c.fillStyle = 'rgba(255,244,205,0.5)'; c.fillRect(bx - L * 0.43, yB + 1, L * 0.86, 2);
      // lähilaidan lauta uudestaan
      c.save(); c.translate(bx, yB); c.rotate(tilt); c.strokeStyle = P.laita; c.lineWidth = 7; c.beginPath(); let pen = false;
      for (let x = -L / 2; x <= L / 2 + 0.1; x += 20) { if (laitaRikki && x > GAP[0] && x < GAP[1]) { pen = false; continue; } if (!pen) { c.moveTo(x, gy(x) + 1); pen = true; } else c.lineTo(x, gy(x) + 1); }
      c.stroke(); c.restore();
      // soutajan varjo lankeaa veneen SISÄÄN (ei näy sivukuvassa): ulkokylkeen ei piirretä varjoa, koska kylki on itse poispäin auringosta (13b, tuottaja 7.12.)
      if (veneessa) { hanka(c, 'E'); const { gE } = rowState(); airo(c, gE, [lockX, bt(lockX - bx, gy(lockX - bx))[1] - 8], 'E', V.a9, false); }
      // laita: pudonnut lauta ja suihkut
      if (laitaRikki) {
        const xm = (GAP[0] + GAP[1]) / 2;
        const [px, py] = bt(xm, gy(xm) + 4);
        const b = ball(u12, { x0: px, y0: py, vx: 60, vy: -150, maa: WL + 24, w: 3.4, tau: 0.6 });
        rot(c, b.x, b.y, b.a * 0.7, (cc) => { cc.fillStyle = P.laita; cc.fillRect(-(GAP[1] - GAP[0]) / 2, -4, GAP[1] - GAP[0], 8); cc.fillStyle = P.laitaV; cc.fillRect(-(GAP[1] - GAP[0]) / 2, 1, GAP[1] - GAP[0], 3); });
        if (u12 < 2.6) for (let i = 0; i < 16; i++) {
          const hx = hash(i * 2.1), uu = u12 - 0.04 * i * hash(i), v0 = 120 + 160 * hx;
          if (uu <= 0 || uu > 1.1) continue;
          const x = px - 60 + (GAP[1] - GAP[0]) * hx + (hx - 0.5) * 60 * uu, y = py - 8 + (-v0 * uu + 0.5 * 700 * uu * uu);
          c.globalAlpha = 1 - smooth(0.6, 1.1, uu); c.fillStyle = P.vaahto; c.beginPath(); c.ellipse(x, y, 3 + 2 * hx, 4 + 3 * hx, 0, 0, 7); c.fill(); c.globalAlpha = 1;
        }
      }
    }
  });
  // vene kivellä: raapimisen pöly (013)
  K.taso(1, (c) => {
    const u = t - V.a13;
    if (u > 0 && u < 2.0) for (let i = 0; i < 10; i++) {
      const hx = hash(i * 1.3 + 4), uu = u - 0.05 * i; if (uu <= 0) continue;
      const x = bx + L * 0.46 + 8 * i * hx + 30 * uu * (0.4 + hx), y = WL + 20 - 26 * uu * (0.5 + hash(i)) + 14 * uu * uu, r = 4 + 9 * uu * (0.6 + hx);
      c.globalAlpha = 0.7 * (1 - smooth(0.6, 2.0, uu)); c.fillStyle = P.kiviV; c.beginPath(); c.ellipse(x, y, r, r * 0.8, 0, 0, 7); c.fill(); c.globalAlpha = 1;
    }
  });
  // köysi (veto maihin)
  K.taso(1, (c) => {
    if (hh.koysi || (t > tLandT(V) && t < V.a13 + 0.9)) {
      const sx = bx + L * 0.5 - 8, sy = yB - 30, ex = hh.x + 10, ey = hh.y - 3.1 * H, slack = 18 * (1 - smooth(V.a13 - 3, V.a13, t)) + 10;
      c.strokeStyle = '#7A6A4C'; c.lineWidth = 2.6; c.beginPath(); c.moveTo(sx, sy); c.quadraticCurveTo((sx + ex) / 2, Math.max(sy, ey) + slack, ex, ey); c.stroke();
    }
  });
  // airon palat maassa (hiljainen)
  K.taso(1, (c) => {
    const ryh = [V.d12, V.k15];
    ryh.forEach((tc, g) => {
      const u = t - tc; if (u <= 0) return;
      const e = 1 - Math.pow(1 - Math.min(1, u / 0.9), 3);
      for (let k = 0; k < 2; k++) {
        const len = (g ? 2.6 : 3.2) * H * (k ? 0.92 : 1), y = GY - 8 + 5 + (g * 2 + k) * 6.5 - 15 * (1 - e), x = 1215 - 1.1 * H - len - k * 6;
        c.save(); c.translate(x, y); c.rotate(-0.03 * (k ? -1 : 1) + g * 0.02);
        c.fillStyle = 'rgba(30,24,16,0.35)'; c.fillRect(2, 5, len, 3);
        c.fillStyle = P.airoV; c.fillRect(0, -2.8, len, 6); c.fillStyle = P.airo; c.fillRect(0, -2.8, len, 3.2);
        if (g) { c.beginPath(); c.moveTo(len - 4, -3); c.lineTo(len + 34, -9); c.lineTo(len + 34, 9); c.lineTo(len - 4, 4); c.closePath(); c.fillStyle = P.airo; c.fill(); }
        c.fillStyle = P.halko; c.fillRect(g ? 0 : len - 3, -2.8, 3, 6);
        c.restore();
      }
    });
  });
  // etuala: kaislat ja ruohonkorret
  K.taso(0.34, (c) => {
    K.kaislat(c, { x0: 180, x1: 520, y: 1100, h: 230, n: 22, siemen: 9, taipuma: tuuliK(0.4), vari: P.kaisla });
    K.kaislat(c, { x0: 1620, x1: 2040, y: 1100, h: 280, n: 26, siemen: 3, taipuma: tuuliK(0.3), vari: P.kaisla });
  });
  K.taso(0.3, (c) => K.kaislat(c, { x0: 1760, x1: 2070, y: 1110, h: 360, n: 12, siemen: 5, taipuma: tuuliK(0.2), vari: P.kaisla2, paksuus: 1.3 }));
}
const tLandT = (V) => V.a12 + 10.5;

const kortti = teeKortti({
  id: 'k06', otsikko: 'Saunapuut · elokuu', paletti: P,
  valo: { kohti: [0.88, -0.42], vari: '#FFE9B0', varjo: '#23403F', heitto: [-0.45, 0.2], reuna: 0.5, savy: 0.14 },
  horisontti: HOR, vesiraja: VR, valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
