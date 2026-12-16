// k06 "Saunapuut · elokuu" – postikortti 6 (teema 4: voima ilman mittaa, kaikki mihin hän tarttuu hajoaa; Kalevala 31 ja 35).
// Käyttö: visual/index.html?kohtaus=k06. Kirjasto: visual/kortti.js, keho.js (TOIMINNOT.kirves, soutu, kammen, ASENNOT.kumartuu).
//
// ANKKURITAULUKKO (CLAUDE.md 1)                      ASTE: pieni / SUURI / hiljainen
//   näkyvä asia / vastaanottaja                     | cue / kanava                          | aikavakio
//   kortti reunuksineen, sitten sisään              | cresc_aalto_011                        | häivytys 2.2 s
//   kirves nousee ja iskee (vaihe huippu = isku)    | aksentti_A_006, aksentti_A_007         | ennakoi 0.34 s, paluu 0.7 s
//   tauko (a): terä halolla, mittaa iskun           | pizz_ehdokas_007                       | 1.3 s (nousee ja palaa)
//   tauko (a): kirves nousee jatkuvana liikkeenä     | pizz_ehdokas_008 .. aksentti_A_006-0.36 | smoothstep^2, ei pysähdystä
//   tauko (b): suoristuu, tynkä katseen eteen        | aksentti_A_007+0.4 .. dim_aalto_010+1.4 | smoothstep
//   tauko (b): katse terään maassa ja takaisin       | fermaatti_007 alku -0.3 .. +2.1        | 0.8 s kumpaankin suuntaan
//   tauko (b): kädet laskevat                        | fermaatti_007 loppu -1.1 .. loppu      | smoothstep
//   kamera ajaa hitaasti kohti hakkuupaikkaa         | t03 .. cresc_aalto_011                 | smoothstep
//   [pieni] 006: HALKO halkeaa kahtia + PÖLKKY      | aksentti_A_006                         | puoliskot ballistisesti, lastut 12 kpl
//           (kantopölkky) halkeaa V:ksi
//   [pieni] 007: VARSI katkeaa, terä lentää maahan  | aksentti_A_007                         | terä ja varren pää ballistisesti
//   kirveen varsi, tynkä katseessa                  | fermaatti_007 (puolikuva)              | kamera lähelle 007:ään mennessä
//   tynkä putoaa hänen kädestään, hän lähtee         | fermaatti_007 (loppu) + 0.2             | tynkä ballistisesti; kävely 0.4 s kiihdytys, ihmisen askelvauhti
//   hän kävelee pinon luo, kämmen pinon kylkeen    | fermaatti_007.loppu .. fermaatti_008    | trapetsi ~140 px/s; kämmen pinnalla f8 .. f8+0.35 (TOIMINNOT.kammenPintaan)
//   PINO sortuu kosketuskohdasta (3 ylintä kerrosta)| fermaatti_008+0.2 .. fermaatti_010-0.3  | halko liikkuu kun häiriö (58 px/s) saapuu; painovoima, kitka; ei liiku ennen kosketusta
//   hän kääntyy pinolta ja kävelee ulos kuvasta     | fermaatti_008 + 0.5 .. +1.15, kävely    | kierto 0.65 s; askelvauhti ~140 px/s
//   LEIKKAUS laajaan venekuvaan, hän istuu veneessä | aksentti_A_008 - 1.0                    | hahmo 0.5 x 250 px = 11.6 % kuvan korkeudesta; ei nousua, ei kävelyä veneessä
//   VENE vedessä: maininki ja kallistus              | matala-kanava (S.voima, jousi)          | massa 2.5, kitka 1.4, jousi 1.2; nosto 3 px
//   VENE etenee VAIN vedoista: sysäys per veto      | tapahtumat.iskut a8-0.25 .. a9+0.1      | S.voima massa 2.5 kitka 1.2 (vauhti hidastuu vetojen välissä); keula edellä; vanavesi lähtee veneestä
//   soutu: veto huipussa joka iskulla               | V.pulls (iskut)                         | vaihe 0.45 s ennen, 0.25 s jälkeen; airon lapa jättää renkaan ja pisarat
//   [SUURI] 008: HANKAIN pettää, lähiairo irtoaa kädestä, putoaa ja kelluu KOKONAISENA | aksentti_A_008 | tappi murtuu (yläpuoli putoaa veneeseen); airo ajelehtii (tuuli = driftO)
//   [SUURI] 009: KAUKOAIRO katkeaa hankaimen kohdalta, tynkä jää käteen, ulompi pala roikkuu hankaimessa | aksentti_A_009 | rigidit palat, ei muodonmuutosta
//   [SUURI] 010: ulompi pala (lapapää) irtoaa, putoaa veteen ja kelluu | aksentti_A_010 | painovoima, renkaat laskeutuessa, kelluu ja ajelehtii
//   [SUURI] 011: tuuli iskee: vene alkaa kääntyä (keula rantaa kohti) ja ajelehtia | aksentti_A_011 | V.kaanto, V.ajelu (S.voima); keinahdus; ei lentäviä osia
//   [SUURI] 012: tuulen puuska: ajelu ja kääntyminen kiihtyvät | aksentti_A_012 | sama voima + puuska; hän istuu tynkä kädessä
//   vene ajelehtii rantaan: keula osuu rantaan       | aksentti_A_013 (V.tG = a13)             | driftO 0..1 = V.ajelu-voiman integraali a11 .. a13
//   [SUURI] 013: keula raapii kiveä, vene rantaan   | aksentti_A_013                         | vene +14 px 1 s, keula nousee 0.6 s, jyvät lentävät kivistä
//   [SUURI] 014: laiturin TOLPPA katkeaa            | aksentti_A_014                         | vasen pää notkahtaa 1.3 s ehjän tolpan ympäri, sirpaleet, renkaat
//   LEIKKAUS rannalle: hän on polvillaan palojen ääressä | dim_aalto_012                     | airon palat rannalla: lähiairo kokonaisena, kaukoairon lapapää ja tynkä
//   [hiljainen] katse palasta toiseen, sitten kämmen | dim_aalto_012, korkea_askel_015        | smoothstep, hengitys orkesteri_aanekkyys
//   vesi: ohuet suippenevat välkkeet ja juonteet     | matala-kanava (mainFas)                 | korkeus <= 1/10 leveydestä; tihenevät horisonttia kohti
//   kävely pölkyn editse (ei läpi)                   | kävelyn x (pölkyn reuna 1231)           | reitti 16 px lähempänä kameraa x 1165..1215, hahmo piirtyy pölkyn päälle
//   k15: kädet kohti paloja (polvillaan)            | korkea_askel_015 (+0.2 .. +2.0)        | kädet kohti paloja: lähikäsi k15+0.2..1.7, kaukokäsi +0.5..2.0; selkä hengittää (orkesteri_aanekkyys), katse gaze
//   kädet avautuvat täysin                          | aksentti_B_052                         | kämmen 3 -> 4 (0.8 s)
//   vesi, kaislat, savu, ruoho elävät               | orkesteri_aanekkyys (voima, taso)      | S.voima massa 1.5 kitka 1
//   (ei köyttä; ei kortin lähikuvaa: kortti ei näy tässä kohtauksessa, 3.2a)
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT, TOIMINNOT, kavely, sekoitaAsento, piirraKeho, luuranko, ikOte } from '../keho.js';

const HOR = 500, VR = 720;
const FIGH = 250, H = FIGH / 7.5;
const GY = 790;                           // piha: jalkojen y
const BX = 1262, XC = BX - 4 * H;         // pölkyn paikka ja hakkaajan paikka (isku x+4H)
const SHED_Y = 748;                       // vajan ja pinon pohja
const WL = 734, BL = 480, XB0 = 815;      // WL = laiturin vesiviiva (kaukana); vene on lähempänä: WLB, XB0 = lähtöpaikka (keskikohta)
const WLB = 796;                          // veneen vesiviiva (etualalla, laiturin edessä: välissä näkyy vettä)
const SEAT = 75;                          // soutajan paikka veneen keskikohdasta (kohti perää)
const XG = 840;                           // veneen paikka rannassa (perä kivillä)
const RANTA = 1060;                       // rantakivet ja ruohon reuna
const PIER = { x0: 540, x1: 1045, deck: 692, pivot: 780, tolppa: 680 };   // pivot = ehjä tolppa, josta vasen pää notkahtaa
const XPILE = 1470, XPILE_R = 1700;
const XL = 1150;                          // polvistumiskohta: pölkyn (vasen reuna 1231) vasemmalla puolella, takajalan kenkä ei ulotu pölkkyyn
const YK = GY - 34;                       // rannalla polvistuminen: pölkyn TAKANA (jalat pölkyn pohjaa ylempänä), pölkky piirretään hänen eteensä
const STRIDE = 4.4 * H;                   // kävelysykli (kaksi askelta) px
const G = 900;                            // painovoima ballistiikassa px/s2

const P = {
  tausta: '#1F302C',
  taivas: ['#86B0A4', '#CDD8AE', '#EFDCA6'], aurinko: '#FFF0C0', kehat: ['#F8E6B0', '#EDD494'], pilvi: '#EADBB2', pilviV: '#A8BEA2',
  vesi: ['#E2D8A0', '#A5B994', '#709E8C', '#4A7F78', '#336369'], vesiValo: 'rgba(255,244,205,0.55)', vesiTumma: 'rgba(24,60,64,0.30)',
  metsa2: '#5F8B6C', metsa2V: '#CCD8A0', metsa: '#2F5B49', metsaV: '#B9CC8A',
  ruoho: '#7F9D58', ruohoV: '#B3C26C', ruoho2: '#5F7F47', kivi: '#8C8F86', kiviV: '#B8BAAE', kiviT: '#5A5F5B',
  vaja: '#6C5E4D', vajaV: '#8A7A64', katto: '#3A403E', kattoV: '#7C837C', pylvas: '#4B3F33',
  halko: '#E6C98E', halkoV: '#C9A465', halkoR: '#B58B4E', halkoL: '#F4E2B2', kuori: '#6E5538', kuoriT: '#3A2D20', kuoriL: '#A88556', pölkky: '#8E7552', pölkkyV: '#5E4A33',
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
    pz7: c('pizz_ehdokas_007'), pz8: c('pizz_ehdokas_008'), pz9: c('pizz_ehdokas_009'), d10: c('dim_aalto_010'),
    f7: c('fermaatti_007'), f8: c('fermaatti_008'), f9: c('fermaatti_009'), f10: c('fermaatti_010'),
    a8: c('aksentti_A_008'), a9: c('aksentti_A_009'), a10: c('aksentti_A_010'), a11: c('aksentti_A_011'), a12: c('aksentti_A_012'),
    a13: c('aksentti_A_013'), a14: c('aksentti_A_014'), d12: c('dim_aalto_012'), k15: c('korkea_askel_015'), b52: c('aksentti_B_052'),
    A,
    vaihe: S.voima((t) => 0.15 + A(t), { massa: 1.5, kitka: 1 }),
    taso: S.pehmea('orkesteri_aanekkyys', 0.6, 2.5),
    tuuliV: S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 }),
    savu: S.voima((t) => 0.25 + A(t), { massa: 2, kitka: 1.5 }),
  };
  V.rowCues = [V.a8, V.a9, V.a10, V.a11, V.a12];
  // ---- ajoitukset (kaikki cueista)
  V.f7e = S.cue('fermaatti_007').loppu;                 // fermaatin loppu: hän lähtee tynkä kädessä
  // PINO (muutos 1): kämmen koskee pinon vasempaan kylkeen (rivi 5, vasen hirsi) fermaatti_008:ssa; mikään halko ei liiku ennen kosketusta.
  // Sortuminen alkaa kosketuskohdasta (V.kosk) ja etenee etäisyyden mukaan: ensimmäinen halko liikkuu f8 + 0,2, viimeinen f10 - 0,3.
  V.kosk = [1482, 628]; V.xP = V.kosk[0] - 2 - 0.9 * H; V.kohde = [(V.kosk[0] - 2 - V.xP) / H, (GY + 16 - V.kosk[1]) / H];
  V.tCut = V.a8 - 1.0;                                  // leikkaus laajaan venekuvaan: yksi sekunti ennen ensimmäistä vetoa (aksentti_A_008)
  V.tPino0 = V.f8 + 0.2; V.tPino1 = V.f10 - 0.3;
  V.w1a = V.f7e + 0.2; V.w1b = V.f8;                    // kävely pinolle (askelvauhti ~140 px/s), kämmen osuu pintaan fermaatti_008:ssa
  V.pT0 = V.f8 + 0.5; V.pT1 = V.f8 + 1.15;             // kämmen irti f8+0,35..0,95, kääntyminen pinolta (kierto 0,65 s)
  // VENE (muutos 2): näkyy vain laajassa kuvassa leikkauksesta V.tCut alkaen (hahmo 12 % kuvan korkeudesta), hän istuu veneessä siitä asti.
  // Vene liikkuu vain vedoista: yksi veto per isku (V.pulls, tapahtumat.iskut a8..a9), sysäys = voima, vauhti hidastuu kitkalla (S.voima).
  // Airot menetetään: a8 lähiairon hankain pettää, a9 kaukoairo katkeaa, a10 lapapää putoaa; a11 ja a12 tuuli kääntää ja ajaa venettä (S.voima) rantaan a13:een.
  V.tG = V.a13;                                         // keula osuu rantaan: aksentti_A_013
  V.tCut2 = V.d12;                                      // leikkaus rannalle polvilleen: dim_aalto_012
  V.pulls = ((S.ev && S.ev.iskut) || []).filter((x) => x > V.a8 - 0.25 && x < V.a9 + 0.1);   // 135,9 .. 138,76; a8 = 1. veto, a9 = viimeinen (airo katkeaa)
  if (V.pulls.length < 3) throw new Error('k06: iskut a8..a9 puuttuvat tapahtumadatasta');
  V.pullF = V.pulls.map((p, i) => (i === 0 ? 2 : 1));  // 1. veto kahdella airolla, sen jälkeen yhdellä (lähiairo irti a8:ssa)
  V.bo = S.voima((t) => V.pulls.reduce((sm, p, i) => sm + V.pullF[i] * puls(t, p, 0.45, 0.1), 0), { massa: 2.5, kitka: 1.2 });
  V.bo0 = V.bo.paikka(V.tCut);
  V.Kr = 330 / Math.max(V.bo.paikka(V.a11) - V.bo0, 1e-6);   // vetojen siirtymä a11:een mennessä ~330 px (veneen pituus 480)
  V.ajelu = S.voima((t) => (0.35 + A(t)) * smooth(V.a11, V.a11 + 0.6, t) + 0.6 * puls(t, V.a12, 0.15, 0.9), { massa: 3, kitka: 1.5 });   // tuuli ajaa rantaan: a11 alkaa, a12 puuska
  V.driftO = (t) => clamp((V.ajelu.paikka(t) - V.ajelu.paikka(V.a11)) / Math.max(V.ajelu.paikka(V.tG) - V.ajelu.paikka(V.a11), 1e-6), 0, 1);
  V.kaanto = S.voima((t) => (0.3 + A(t)) * smooth(V.a11, V.a11 + 0.5, t) + 0.8 * puls(t, V.a11 + 0.4, 0.4, 0.8) + 0.5 * puls(t, V.a12, 0.15, 0.9), { massa: 2, kitka: 1 });   // tuuli kääntää venettä keula rantaa kohti
  V.tY1 = V.tG - 2.5;
  V.yawO = (t) => clamp((V.kaanto.paikka(t) - V.kaanto.paikka(V.a11)) / Math.max(V.kaanto.paikka(V.tY1) - V.kaanto.paikka(V.a11), 1e-6), 0, 1);
  V.memo = {};
  // maininki: matala-kanava (basso) on voima, vene kelluu jousella: paikka = nosto, vauhti = kallistus
  V.mainFas = S.voima((t) => 0.15 + S.kanava('matala', t), { massa: 1.5, kitka: 1 });   // välkkeiden vaihe: matala-kanavan integraali
  V.main = S.voima((t) => S.kanava('matala', t), { massa: 2.5, kitka: 1.4, jousi: 1.2 });
  { let sm = 0, n = 0, mx = 0, vx = 0; for (let tt = V.t0; tt < V.t1; tt += 0.1) { sm += V.main.paikka(tt); n++; }
    V.mainM = sm / n; for (let tt = V.t0; tt < V.t1; tt += 0.1) { mx = Math.max(mx, Math.abs(V.main.paikka(tt) - V.mainM)); vx = Math.max(vx, Math.abs(V.main.vauhti(tt))); }
    V.mainS = Math.max(mx, 1e-6); V.mainV = Math.max(vx, 1e-6); }
  // kamera-avaimet: saapumisaika, paikka, zoom, lähdön viive. Kolme jaksoa, joiden välissä LEIKKAUS (ei sulava ajo): pino, laaja vene, ranta.
  const kA = [
    { t: V.t0, P: [960, 540], z: 1 },
    { t: V.tIn, P: [lerp(960, XC + 55, 0.35), lerp(540, GY - 2.2 * H, 0.35)], z: 1.45, viive: 0 },   // tauossa kamera kulkee: hidas ajo kohti hakkuupaikkaa alusta asti (P40, P47)
    { t: V.t7, P: [XC + 55, GY - 2.2 * H], z: 3.0, viive: 0.0 },
    { t: V.f7, P: [XC + 40, GY - 4.2 * H], z: 4.6, viive: 0.4 },
    { t: V.f8, P: [1340, GY - 2.6 * H], z: 2.4, viive: 1.0 },
    { t: V.tCut - 0.01, P: [1290, GY - 2.5 * H], z: 2.3, viive: 0.0 },   // pino pysyy kuvassa sortumisen ajan, hän kävelee vasemmalle ulos pinolta
  ];
  const kB = [
    { t: V.tCut, P: [720, 480], z: 0.5 },                          // LAAJA: hahmo 0,5 x 250 px = 11,6 % kuvan korkeudesta
    { t: V.tG, P: [900, 480], z: 0.5, viive: 0 },                  // hidas ajo oikealle veneen paluun mukana
  ];
  const kC = [
    { t: V.tCut2, P: [1170, GY - 3.0 * H], z: 3.4 },
    { t: V.k15, P: [1170, GY - 3.0 * H], z: 3.4, viive: 0.0 },
    { t: V.t1, P: [1160, GY - 3.7 * H], z: 4.2, viive: 0.5 },
  ];
  V.avaimet = kA; V.avaimetB = kB; V.avaimetC = kC;
  return V;
}

function kamera(t, S, V) {
  const K = t < V.tCut ? V.avaimet : t < V.tCut2 ? V.avaimetB : V.avaimetC;   // jaksojen välissä leikkaus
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

// ---------------------------------------------------------------- apufunktiot
// trapetsi-nopeusprofiilin integraali 0..1: kiihtyy r s, vakionopeus, hidastuu r s (kävelyn tahti pysyy ihmisen vauhdissa)
function trap(t, a, b, r) {
  if (t <= a) return 0; if (t >= b) return 1;
  const T = b - a, rr = Math.min(r, T / 2), vc = 1 / (T - rr), u = t - a;
  if (u < rr) return vc * u * u / (2 * rr);
  if (u > T - rr) { const w = T - u; return 1 - vc * w * w / (2 * rr); }
  return vc * (rr / 2 + (u - rr));
}
const ikM = (a, b, k, key) => {
  const ia = a[key], ib = b[key];
  if (!ia || !ib) return ia || ib;
  if (ia[3] >= 1 && ib[3] >= 1) return ia.map((v, i) => lerp(v, ib[i], k));
  const base = ia[3] >= ib[3] ? ia : ib;
  return [base[0], base[1], base[2], lerp(ia[3], ib[3], k)];
};
const mixA = (a, b, k) => {
  if (k <= 0) return a; if (k >= 1) return b;
  const o = sekoitaAsento(a, b, k); o.ikE = ikM(a, b, k, 'ikE'); o.ikT = ikM(a, b, k, 'ikT'); return o;
};

// ---------------------------------------------------------------- hahmon tila (puhdas aikafunktio)
// Paikka on aina sileän nopeuden integraali (trap): ei hyppyjä, asennonvaihdot mixA:lla vähintään 0,5 s.
function hahmo(t, V) {
  const yG = GY, xP = V.xP, vt = veneTila(t, V);
  const hengi = clamp((V.taso(t) - 0.4) / 0.4, 0, 1);                  // hengitys: orkesteri_aanekkyys
  const swell = clamp((V.main.paikka(t) - V.mainM) / V.mainS, -1.5, 1.5);   // maininki (matala-kanava) keinuttaa soutajaa
  // 1. hakkaus ja tynkä
  const chopV = Math.max(puls(t, V.t6, 0.34, 0.7), puls(t, V.t7, 0.34, 0.7));
  // TAUOT (käsikirjoitus K06 tauot, P47; Niko: "ei voi olla paikallaan kenraalipaussin ajan, kirves kädessä"):
  // (a) ennen iskua terä lepää halon päällä; pizz_ehdokas_007: hän mittaa iskun (terä nousee halolta ja palaa); pizz_ehdokas_008: paino taakse ja
  //     kirves lähtee nousemaan YHTENÄ jatkuvana liikkeenä (ei pysähdystä huipulle), huippu juuri ennen iskua aksentti_A_006.
  // (b) varren katkettua hän jää hetkeksi lyönnin loppuun, suoristuu dim_aalto_010:ssa ja nostaa tyngän katseensa eteen, katsoo fermaatti_007:n
  //     alussa maahan jäänyttä terää ja takaisin tynkään, ja laskee kädet fermaatin loppuun mennessä (tynkä putoaa, hän lähtee pinolle).
  const mitta = 0.9 - 0.2 * Math.sin(Math.PI * smooth(V.pz7, V.pz7 + 1.3, t)) + 0.012 * (hengi - 0.5);
  const nosto = smooth(V.pz8, V.t6 - 0.36, t);
  const ennen = mitta * (1 - nosto * nosto * (3 - 2 * nosto));
  // tynkä pysyy hänen EDESSÄÄN rinnan korkeudella (vaihe ~0.7: ei nouse pään päälle) ja liike jatkuu koko fermaatin: nousee katseen eteen, vajoaa hitaasti
  const jalkeen = lerp(lerp(lerp(1, 0.68, smooth(V.t7 + 0.4, V.d10 + 1.4, t)), 0.8, smooth(V.d10 + 1.4, V.f7e - 1.1, t)), 0.92, smooth(V.f7e - 1.1, V.f7e - 0.05, t)) + 0.02 * (hengi - 0.5);
  // tynkä silmien tasalle: vartalo suoristuu (kirves-asennon vaihe 0,3: selkä pystympi, hartiat ylös) nostoikkunassa, kädet laskevat fermaatin lopussa
  const nostoK = t >= V.t7 ? smooth(V.t7 + 0.4, V.f7 + 0.2, t) * (1 - smooth(V.f7e - 1.1, V.f7e - 0.05, t)) : 0;
  const tynkaVaihe = t >= V.t7 ? lerp(jalkeen, 0.3, nostoK) : Math.max(ennen, chopV);
  if (t < V.w1a - 0.2) {
    let ase = TOIMINNOT.kirves(tynkaVaihe, { katkennut: t >= V.t7 ? 1 : 0 });
    const asePohja = { ...ase };                                       // pään katseliike ei liikuta tyngän paikkaa
    const tera = smooth(V.f7 - 0.3, V.f7 + 0.5, t) * (1 - smooth(V.f7 + 1.3, V.f7 + 2.1, t));   // katse terään maassa ja takaisin tynkään
    ase.paa += 14 * tera; ase.kaula += 6 * tera;
    ase.ilme = { ...ase.ilme, katseX: lerp(ase.ilme.katseX || 0, 0.8, tera), katseY: lerp(ase.ilme.katseY || 0, 0.5, tera) };
    // tynkä nousee silmien tasalle (aksentti_A_007+0.4 .. fermaatti_007+0.2), kääntyy hitaasti (f7 .. f7e-1.1), vapaa käsi koskee säröistä päätä sormenpäillä
    // (f7+0.4 .. f7+1.6); kädet laskevat fermaatin loppuun mennessä (sama ikkuna kuin jalkeen)
    if (nostoK > 0) ase = tynkaSilmille(ase, nostoK, smooth(V.f7 + 0.4, V.f7 + 1.6, t) * (1 - smooth(V.f7e - 1.1, V.f7e - 0.5, t)), lerp(64, 98, smooth(V.f7, V.f7e - 1.1, t)), asePohja);
    return { x: XC, y: yG, s: 1, ase, varjo: 0.55, kuva: 'kirves' };
  }
  const chopH = TOIMINNOT.kirves(0.92, { katkennut: 1 });
  // 2. tynkä pudotetaan, kävely pinolle, kämmen pinoon (V.kohde), kääntyminen pinolta, kävely vasemmalle ulos pinon kuvasta; leikkaus V.tCut
  if (t < V.tCut) {
    let x, s = 1, ase;
    if (t < V.pT1) {
      x = lerp(XC, xP, trap(t, V.w1a, V.w1b, 0.4));
      const bl = smooth(V.w1a - 0.2, V.w1a + 0.5, t);
      let a1 = mixA(chopH, kavely((x - XC) / STRIDE), bl); a1 = { ...a1, kirves: bl < 0.4 ? 1 : 0 };
      const reach = smooth(V.f8 - 0.9, V.f8, t) * (1 - smooth(V.f8 + 0.35, V.f8 + 0.95, t));   // kämmen pinnalla f8 .. f8+0,35
      ase = TOIMINNOT.kammenPintaan(reach, V.kohde, { pohja: a1, normaali: 'vaaka', suunta: -1 });
      if (t >= V.pT0) { const kf = smooth(V.pT0, V.pT1, t), kb = ase.kaanto; ase = { ...ase, kaanto: lerp(kb, -kb, kf) }; }   // vartalon kierto ensin, suunta vaihtuu kun kierto on valmis
    } else {
      s = -1; x = xP - 525 * trap(t, V.pT1, V.pT1 + 4.0, 0.5);      // askelvauhti ~140 px/s, jatkuva kävely kunnes leikkaus
      ase = mixA(TOIMINNOT.kammen(0), kavely((xP - x) / STRIDE), smooth(V.pT1, V.pT1 + 0.6, t));
    }
    const editse = 16 * smooth(1165, 1215, x);                           // pölkyn (x 1231..1293) editse: reitti kulkee lähempänä kameraa, jalat pölkyn pohjakaaren alapuolella, hahmo piirtyy pölkyn päälle (ei läpi)
    return { x, y: yG + editse, s, ase, varjo: 0.55, kuva: 'kavely' };
  }
  // 3. veneessä (leikkaus V.tCut, laaja kuva): hän ISTUU ja soutaa. Veto huipussa joka iskulla (V.pulls); a8: lähikäsi irti airosta (lepää polvella);
  //    a9: kaukoairo katkeaa, tynkä jää käteen; sen jälkeen hän istuu tynkä kädessä ja vene ajelehtii (S.voima). Ei nousua, ei kävelyä veneessä.
  if (t < V.tCut2) {
    const pullPh = V.pulls.reduce((m, p) => Math.max(m, puls(t, p, 0.45, 0.25)), 0);
    const vaiheR = clamp(0.35 + 0.22 * swell, 0, 1);                    // pitoasento soudun jälkeen
    const vaihe = lerp(pullPh, vaiheR, smooth(V.a9 + 0.3, V.a9 + 1.6, t));
    let ase = TOIMINNOT.soutu(vaihe, { lauta: false });
    const rel = smooth(V.a8, V.a8 + 0.9, t);                            // lähikäsi irti airosta a8:ssa: käsi laskeutuu polvelle
    if (rel > 0) {
      const kp = TOIMINNOT.kadetPolvilla(1, { pohja: ase });
      ase = mixA(ase, { ...ase, ikE: kp.ikE, kE: kp.kE, kPeiliE: kp.kPeiliE, kmE: kp.kmE }, rel);
    }
    return { x: vt.x + SEAT, y: vt.y - 2, s: 1, ase, varjo: 0, kuva: 'soutu', vaihe, oar: 1 };
  }
  // 4. rannalla (leikkaus V.tCut2 = dim_aalto_012): polvillaan palojen ääressä; k15: kädet kohti paloja; lopussa nousu ja kämmenet auki (aksentti_B_052)
  const xL = XL;
  const c2 = 1 - smooth(V.k15 + 1.6, V.k15 + 3.0, t);                  // polvillaan (c2 = 1) -> nousu pystyyn lopussa
  const ojaK = smooth(V.k15 + 2.6, V.k15 + 3.8, t);   // lopussa molemmat kämmenet auki rinnan edessä (aksentti_B_052 avaa sormet)
  const pysty0 = ojaK > 0 ? TOIMINNOT.kammenet(ojaK, { pohja: TOIMINNOT.kammen(0) }) : TOIMINNOT.kammen(0);
  const gaze = (1 - smooth(V.k15 - 0.3, V.k15 + 0.3, t)) - smooth(V.k15 + 2.0, V.k15 + 3.0, t) * 0.5;   // katse: 1. palat, sitten kämmen
  // polvilleen-asennot: pAskel (polvi maahan) ja pPolvi (kädet kohti paloja k15:ssä, selkä hengittää, katse seuraa)
  const pysty1 = { ...pysty0, paa: pysty0.paa + 7 * gaze, s1: pysty0.s1 + 3 * (hengi - 0.5) };
  const pAskel = { ...ASENNOT.polvillaan, lx: 0.3, ly: 3.15, s1: 12, s2: 20, kaula: 12, paa: 16, ilme: pysty1.ilme, vE: [30, 22, 0], vT: [22, 26, 0], jE: [1.0, 0.28, 0], jT: [-1.25, 0.55, 50],
    ikE: [1.75, 1.35, 75, 0], ikT: [1.95, 1.25, 75, 0], kE: 2, kT: 2, zT: 1 };   // kädet valmiiksi IK-mixissä painolla 0: ei IK:n äkillistä päälle kytkeytymistä
  const kr = smooth(V.k15 + 0.2, V.k15 + 1.7, t), kr2 = smooth(V.k15 + 0.5, V.k15 + 2.0, t);
  const pPolvi = { ...ASENNOT.polvillaan, lx: 0.35, ly: 2.4, s1: 24 + 6 * kr + 4 * (hengi - 0.5), s2: 40 + 8 * kr + 3 * (hengi - 0.5), kaula: 20 + 6 * kr, paa: 26 + 8 * kr - 4 * gaze, olat: 0.1 * hengi,
    ilme: pysty1.ilme, jE: [1.1, 0.28, 0], jT: [-1.55, 0.55, 72],
    ikE: [lerp(1.75, 2.2, kr), lerp(1.35, 0.62, kr), 75 + 15 * kr, 1], ikT: [lerp(1.95, 2.4, kr2), lerp(1.25, 0.55, kr2), 75 + 15 * kr2, 1], kE: 2, kT: 2, zT: 1 };
  const wK = clamp(c2, 0, 1) * 2, iK = Math.min(1, Math.floor(wK)), sK = [pysty1, pAskel, pPolvi];
  const pysty = c2 <= 0 ? pysty1 : mixA(sK[iK], sK[iK + 1], wK - iK);
  let ase = pysty;
  const k5 = smooth(V.b52 - 0.2, V.b52 + 0.8, t);
  if (k5 > 0) ase = { ...ase, kE: lerp(ase.kE, 4, k5) };
  return { x: xL, y: YK, s: -1, ase, varjo: 0.55, kuva: 'kammen', vaihe: 0.35, oar: 0, fw: -1 };
}

// tynkä silmien tasalle: säröinen pää silmän korkeudella 0,8 pään mittaa edessä, kaukokäsi pitää alapäästä, lähikäsi liukuu varrella
// kohti säröistä päätä ja koskee sitä sormenpäillä (kE 6). w = nosto 0..1, tk = vapaa käsi särölle 0..1, kulma = varren suunta (asteita, 90 = pystyssä).
const nrm2 = (v) => { const l = Math.hypot(v[0], v[1]) || 1; return [v[0] / l, v[1] / l]; };
function tynkaSilmille(ase, w, tk, kulma, pohja) {
  const k0 = luuranko(pohja), L = 1.25;                                  // katkenneen varren pituus otteesta (keho.js kirvesOsat)
  const si = [k0.suu[0] + k0.hu[0] * 0.36 + k0.hf[0] * 0.1, k0.suu[1] + k0.hu[1] * 0.36 + k0.hf[1] * 0.1];
  const al = lerp(ase.kirvesKulma, kulma, w), d = [Math.cos(al * Math.PI / 180), Math.sin(al * Math.PI / 180)];
  const tip = [si[0] + 0.8, si[1] - 0.12], G = [tip[0] - d[0] * L, tip[1] - d[1] * L];
  const alas = (S, P) => { const u = nrm2([P[0] - S[0], P[1] - S[1]]); return nrm2([u[0], u[1] - 0.1]); };
  const sE = lerp(0.4, L - 0.36, tk), GE = [G[0] + d[0] * sE, G[1] + d[1] * sE];
  const hxE = alas(k0.SE, GE), hxE2 = nrm2([lerp(hxE[0], d[0], 0.6 * tk), lerp(hxE[1], d[1], 0.6 * tk)]);
  const iT = ikOte(G, alas(k0.ST, G)), iE = ikOte(GE, hxE2);
  const mix = (a, b) => (a ? a.map((v, i) => lerp(v, b[i], w)) : b);
  return { ...ase, kirvesKulma: al, ikT: mix(ase.ikT, iT), ikE: mix(ase.ikE, iE), kE: lerp(ase.kE ?? 2, lerp(2, 6, tk), w) };
}

// veneen x: lepää (XB0) kunnes ensimmäinen veto; liike VAIN vedoista (V.bo = S.voima: sysäys per veto, kitka hidastaa vetojen välissä) ja a11:stä alkaen tuulesta
// (V.ajelu = S.voima, driftO 0..1 päättyy a13:ssa kun keula osuu rantaan); köli raapii kiveä (a13)
function boatX(t, V) {
  const row = (tt) => -V.Kr * (V.bo.paikka(tt) - V.bo0);
  let x = XB0 + row(t) + (XG - XB0 - row(V.tG)) * V.driftO(t);
  x += 14 * smooth(V.a13, V.a13 + 1.0, t);                             // 013: köli raapii, aalto työntää rungon kivelle
  return x;
}
// veneen kääntyminen pystyakselin ympäri (tuuli, V.kaanto = S.voima): 0 = keula vasemmalle (soudettaessa), PI = keula oikealle (rantaa kohti)
const veneKaanto = (t, V) => Math.PI * smooth(0, 1, V.yawO(t));
// veneen tila: x, y (vedessä, maininki matala-kanavasta), kallistus (veto, rikkoutumiset, maininki)
// Varjon suunta esineen paikan mukaan (13b, P42): aurinko näkyy kuvassa x SUNX:ssä horisontissa takana, joten sen vasemmalla puolella olevat esineet
// heittävät varjon vasemmalle eteen ja oikealla puolella olevat oikealle eteen; suoraan auringon edessä varjo tulee kohti katsojaa.
const SUNX = 1000;
const heittoX = (x) => [-0.45 * clamp((SUNX - x) / 450, -1, 1), 0.2];
function varjoX(K, c, o, piirra) { const v = K.valo, vanha = v.heitto; v.heitto = heittoX(o.x); K.heittoVarjo(c, o, piirra); v.heitto = vanha; }

function veneTila(t, V) {
  const x = boatX(t, V);
  const mn = clamp((V.main.paikka(t) - V.mainM) / V.mainS, -1.5, 1.5), mv = clamp(V.main.vauhti(t) / V.mainV, -1.5, 1.5);
  let kick = 0, dip = 0;
  V.rowCues.forEach((c, i) => {   // a8..a10 airojen menetys, a11 tuulen isku, a12 puuska: vaimeneva keinahdus (ei lentäviä osia)
    const u = t - c, f = u > 0 ? Math.exp(-u / 0.8) * smooth(0, 0.12, u) : 0;
    kick += (i === 0 ? 0.018 : 0.012) * f * Math.sin(2 * Math.PI * u / 1.5); dip += 1.6 * f;
  });
  const pull = V.pulls.reduce((s, p) => Math.max(s, puls(t, p, 0.45, 0.25)), 0);
  const keula = 0.05 * puls(t, V.a13 + 0.2, 0.6, 1.5);
  return { x, y: WLB + 3.2 * mn + dip - 1.2 * pull, tilt: 0.011 * mv + kick - 0.005 * pull + keula };
}

// ---------------------------------------------------------------- airot (muutos 3): kaksi KIINTEÄÄ, samanmittaista esinettä (varsi + lapa)
// Airo on jäykkä sauva: pituus LO (varsi + lapa LBL) ei muutu eikä se häivy. Kädessä: kädensija on hänen otepisteessään (kasiAt), sauva kulkee
// hankaimen (lukkoAt) kautta, joten se kääntyy hankaimen kohdalta. a8: lähiairon hankain pettää, airo irtoaa kädestä ja kelluu kokonaisena.
// a9: kaukoairo katkeaa hankaimen kohdalta: tynkä jää käteen, ulompi pala roikkuu hankaimessa; a10: lapapää irtoaa, putoaa veteen ja kelluu.
const LO = 5.0 * H, LBL = 40, GRIP = 6;
const gyB = (x) => -34 - 12 * Math.max(0, -x / (BL / 2)) ** 2 - 4 * Math.max(0, x / (BL / 2)) ** 2;   // laidan korkeus veneen koordinaatissa x
function kasiAt(tt, V, hh) {   // käsien otepisteet maailman koordinaateissa (luurangosta; apukanvas, ei kirjaudu nykäysmittariin)
  const h2 = hh || hahmo(tt, V);
  V.apu = V.apu || new OffscreenCanvas(8, 8);
  const k = piirraKeho(V.apu.getContext('2d'), { x: 0, y: 0, korkeus: FIGH, suunta: h2.s, asento: h2.ase, tuuli: 0 });
  return { E: [h2.x + k.otteet.E[0], h2.y + k.otteet.E[1]], T: [h2.x + k.otteet.T[0], h2.y + k.otteet.T[1]] };
}
function lukkoAt(tt, V, kind) {   // hankain maailman koordinaateissa (veneen kehys ilman kääntymistä)
  const vt = veneTila(tt, V), cs = Math.cos(vt.tilt), sn = Math.sin(vt.tilt), lx = SEAT + 1.1 * H, ly = gyB(lx);
  const bt = (a, b) => [vt.x + a * cs - b * sn, vt.y + a * sn + b * cs];
  return kind === 'E' ? [vt.x + lx, bt(lx, ly)[1] - 8] : [vt.x + lx + 1.4 * H, bt(lx, ly - 3)[1] - 0.6 * H];
}
function oarAtt(tt, V, kind, hh) {   // kädessä oleva airo: alku (kädensijan pää) ja suunta hankaimen kautta
  const ka = kasiAt(tt, V, hh), g = kind === 'E' ? ka.E : ka.T, Lk = lukkoAt(tt, V, kind);
  const dx = Lk[0] - g[0], dy = Lk[1] - g[1], dl = Math.hypot(dx, dy) || 1, d = [dx / dl, dy / dl];
  return { st: [g[0] - d[0] * GRIP, g[1] - d[1] * GRIP], d, dl, lock: Lk };
}
const vBoat = (tt, V) => (boatX(tt + 0.02, V) - boatX(tt - 0.02, V)) / 0.04;
// vapaa kelluva pala: putoaa painovoimalla veteen (yW), kääntyy vaakaan, kelluu; vauhti hidastuu veden kitkalla (tau), tuuli ajaa hitaasti rantaan (o.tuuli(t))
function vapaaPala(t, t0, s0, o) {
  const u = Math.max(0, t - t0), vy0 = o.vy ?? 0, vx = o.vx ?? 0, tau = o.tau ?? 1.0;
  const tl = (-vy0 + Math.sqrt(Math.max(vy0 * vy0 + 2 * G * (o.yW - s0.y), 0))) / G;
  const aT = Math.round(s0.a / Math.PI) * Math.PI, a = lerp(s0.a, aT, smooth(0, 0.55, u));
  let x, y;
  if (u <= tl) { x = s0.x + vx * u; y = s0.y + vy0 * u + 0.5 * G * u * u; }
  else { const v = u - tl; x = s0.x + vx * tl + vx * tau * (1 - Math.exp(-v / tau)); y = o.yW + 1.4 * Math.sin(o.vaihe(t) * 0.7 + (o.siemen || 0)) * smooth(tl, tl + 0.8, u); }
  x += o.tuuli(t) - o.tuuli(t0);
  return { x, y, a, u, tl };
}
const tSnap = (V) => V.memo.T9 ??= (() => { const o = oarAtt(V.a9, V); return { ...o, sB: o.dl + GRIP + 16, phi: Math.atan2(o.d[1], o.d[0]) }; })();   // kaukoairon tila katkeamishetkellä (a9)
function airot(t, V, hh) {   // kuvaus joka ruudussa: jokaisen airon osan paikka ja syy
  const out = [], tuuli = (k) => (tt) => k * (XG - XB0 + V.Kr * (V.bo.paikka(V.tG) - V.bo0)) * V.driftO(tt), vaihe = (tt) => V.mainFas.paikka(tt);
  // lähiairo (E): kädessä hankaimessa -> a8 irti, putoaa veteen, kelluu kokonaisena veneen vieressä ja ajelehtii hitaasti
  if (t < V.a8) { const o = oarAtt(t, V, 'E', hh); out.push({ k: 'E', p0: o.st, d: o.d, len: LO, bl: LBL }); }
  else {
    const e8 = V.memo.E8 ??= oarAtt(V.a8, V), c0 = [e8.st[0] + e8.d[0] * LO / 2, e8.st[1] + e8.d[1] * LO / 2];
    const f = vapaaPala(t, V.a8, { x: c0[0], y: c0[1], a: Math.atan2(e8.d[1], e8.d[0]) }, { vx: vBoat(V.a8, V), yW: WLB + 20, tau: 1.0, tuuli: tuuli(0.35), vaihe, siemen: 0 });
    out.push({ k: 'vesiE', c: [f.x, f.y], a: f.a, len: LO, bl: LBL, f });
  }
  // kaukoairo (T): kädessä hankaimessa -> a9 katkeaa (tynkä kädessä, ulompi pala roikkuu) -> a10 ulompi pala irtoaa ja putoaa veteen
  if (t < V.a9) { const o = oarAtt(t, V, 'T', hh); out.push({ k: 'T', p0: o.st, d: o.d, len: LO, bl: LBL }); }
  else {
    const t9 = tSnap(V);
    const hand = kasiAt(t, V, hh).T, phS = lerp(t9.phi, Math.PI / 2 + 0.35, smooth(V.a9, V.a9 + 1.5, t)), dS = [Math.cos(phS), Math.sin(phS)];
    out.push({ k: 'T', p0: [hand[0] - dS[0] * GRIP, hand[1] - dS[1] * GRIP], d: dS, len: t9.sB, bl: 0, katki: 'loppu' });   // tynkä kädessä
    const outer = LO - t9.sB;
    const hang = (tt) => { const ph = lerp(t9.phi, Math.PI / 2 + 0.12, 0.8 * smooth(0, 0.55, tt - V.a9)), d = [Math.cos(ph), Math.sin(ph)], Lk = lukkoAt(tt, V, 'T'); return { p0: [Lk[0] + d[0] * 16, Lk[1] + d[1] * 16], d, ph }; };
    if (t < V.a10) { const h = hang(t); out.push({ k: 'T', p0: h.p0, d: h.d, len: outer, bl: LBL, katki: 'alku' }); }
    else {
      const h = hang(V.a10), c0 = [h.p0[0] + h.d[0] * outer / 2, h.p0[1] + h.d[1] * outer / 2];
      const f = vapaaPala(t, V.a10, { x: c0[0], y: c0[1], a: h.ph }, { vx: vBoat(V.a10, V), yW: WLB - 4, tau: 1.0, tuuli: tuuli(0.3), vaihe, siemen: 2 });
      out.push({ k: 'vesiT', c: [f.x, f.y], a: f.a, len: outer, bl: LBL, katki: 'alku', f });
    }
  }
  return out;
}
// yksi airon osa: p0 = alku, d = suunta, len = pituus, bl = lavan pituus (0 = ei lapaa), katki 'alku' | 'loppu' = rosoinen katkeamispää
function airoPiirto(c, p0, d, len, bl, katki) {
  const e = [p0[0] + d[0] * (len - bl), p0[1] + d[1] * (len - bl)], tip = [p0[0] + d[0] * len, p0[1] + d[1] * len], n = [-d[1], d[0]];
  c.lineCap = 'round';
  c.strokeStyle = P.airoV; c.lineWidth = 7; c.beginPath(); c.moveTo(p0[0], p0[1]); c.lineTo(e[0], e[1]); c.stroke();
  c.strokeStyle = P.airo; c.lineWidth = 5; c.beginPath(); c.moveTo(p0[0], p0[1]); c.lineTo(e[0], e[1]); c.stroke();
  if (bl > 0) {
    c.fillStyle = P.airo; c.strokeStyle = P.airoV; c.lineWidth = 1.5; c.beginPath();
    c.moveTo(e[0] + n[0] * 3.5, e[1] + n[1] * 3.5); c.lineTo(tip[0] + n[0] * 7, tip[1] + n[1] * 7); c.lineTo(tip[0] - n[0] * 7, tip[1] - n[1] * 7); c.lineTo(e[0] - n[0] * 3.5, e[1] - n[1] * 3.5); c.closePath(); c.fill(); c.stroke();
  }
  if (katki) {   // rosoinen katkeamispää: kolme puusärmää
    const q = katki === 'alku' ? p0 : tip, sg = katki === 'alku' ? -1 : 1;
    c.fillStyle = P.halko; c.beginPath();
    c.moveTo(q[0] + n[0] * 3.2, q[1] + n[1] * 3.2); c.lineTo(q[0] + sg * d[0] * 6 + n[0] * 1.8, q[1] + sg * d[1] * 6 + n[1] * 1.8); c.lineTo(q[0] + sg * d[0] * 2, q[1] + sg * d[1] * 2);
    c.lineTo(q[0] + sg * d[0] * 7 - n[0] * 1.2, q[1] + sg * d[1] * 7 - n[1] * 1.2); c.lineTo(q[0] - n[0] * 3.2, q[1] - n[1] * 3.2); c.closePath(); c.fill();
  }
}
const airoKeskelle = (c, o) => { c.save(); c.translate(o.c[0], o.c[1]); c.rotate(o.a); airoPiirto(c, [-o.len / 2, 0], [1, 0], o.len, o.bl, o.katki); c.restore(); };

// ---------------------------------------------------------------- esineet: tilavuus (päätyellipsi, kaarnan sivu, valo oikealta takaa)
// Valo (13b): aurinko oikealla takana (valo.kohti [0.88,-0.42]), varjot lankeavat vasemmalle alas. Siksi valopuoli = oikea ylä (reunavalo),
// varjopuoli = vasen ala; esineet heittävät varjon K.heittoVarjolla samalla säännöllä kuin hahmo.
function pinoLista(t, V) {
  const r = 12, out = [];
  for (let row = 0; row < 7; row++) {
    const n = row % 2 ? 7 : 8, x0 = 1470 + (row % 2 ? r : 0), kaatuu = row >= 4;   // kerrokset 0 (alin) .. 6; kolme ylintä sortuu
    for (let i = 0; i < n; i++) {
      let x = x0 + i * 2 * r + r, y = SHED_Y - r - row * (r * 1.8), a = 0, liikkuu = false;
      if (kaatuu) {
        // sortuminen kämmenen kosketuskohdasta (V.kosk): halko lähtee liikkeelle, kun häiriö (etenee ~58 px/s) saapuu sen kohdalle; alaspäin etäisyys painottuu
        const d = Math.hypot(x - V.kosk[0], 1.5 * (y - V.kosk[1])), on = V.tPino0 + (V.tPino1 - V.tPino0) * clamp(d / 175, 0, 1);
        const u = t - on;
        if (u > 0) {
          const vx = 25 + 55 * hash(row * 3 + i), w = (hash(i * 5 + row) - 0.2) * 2.4;
          const maa2 = GY - 20 + 18 * hash(i + row * 2) - 6 * (6 - row);
          const bb = ball(u, { x0: x, y0: y, vx, vy: 0, maa: Math.min(maa2, GY - r + 4 * hash(i)), w, tau: 0.7 });
          x = bb.x; y = bb.y; a = bb.a; liikkuu = true;
        }
      }
      out.push({ x, y, r, a, liikkuu });
    }
  }
  return out;
}
function hirsiTaka(c, x, y, r, pit) {   // hirren sivu: takapää siirtyy vasemmalle ylös (varjopuoli), kaistan tangenttiviivat
  const dx = -pit * r, dy = -0.32 * r, l = Math.hypot(dx, dy), ux = -dy / l * r, uy = dx / l * r;
  c.fillStyle = P.kuoriT; c.beginPath(); c.arc(x + dx, y + dy, r, 0, 7); c.fill();
  c.beginPath(); c.moveTo(x + ux, y + uy); c.lineTo(x + dx + ux, y + dy + uy); c.lineTo(x + dx - ux, y + dy - uy); c.lineTo(x - ux, y - uy); c.closePath(); c.fill();
}
function hirsiPinta(c, x, y, r, a) {    // etupääty: kaarnarengas, vuosirenkaat, halkeama, reunavalo oikealla ylhäällä, varjo vasemmalla alhaalla
  c.fillStyle = P.kuori; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill();
  const g = c.createRadialGradient(x + 0.22 * r, y - 0.2 * r, 0.05 * r, x, y, r * 0.95);
  g.addColorStop(0, P.halkoL); g.addColorStop(0.55, P.halko); g.addColorStop(1, P.halkoR);
  c.fillStyle = g; c.beginPath(); c.arc(x, y, r - 2.2, 0, 7); c.fill();
  c.strokeStyle = P.halkoR; c.lineWidth = 0.9; c.globalAlpha = 0.8;
  for (const q of [0.32, 0.58, 0.82]) { c.beginPath(); c.arc(x - 0.8, y - 0.4, (r - 2.2) * q, a + q * 2, a + q * 2 + 4.4); c.stroke(); }
  c.beginPath(); c.moveTo(x - 0.8, y - 0.4); c.lineTo(x - 0.8 + Math.cos(a + 0.7) * (r - 2.6), y - 0.4 + Math.sin(a + 0.7) * (r - 2.6)); c.stroke();   // halkeama pyörii hirren mukana
  c.globalAlpha = 1;
  c.strokeStyle = P.kuoriL; c.lineWidth = 1.3; c.beginPath(); c.arc(x, y, r - 0.6, -1.35, 0.15); c.stroke();
  c.strokeStyle = P.kuoriT; c.lineWidth = 1.2; c.beginPath(); c.arc(x, y, r - 0.6, 1.9, 3.3); c.stroke();
  c.fillStyle = P.halkoR; c.beginPath(); c.arc(x - 0.8, y - 0.4, 1.3, 0, 7); c.fill();
}
function hirsi(c, x, y, r, a) { hirsiTaka(c, x, y, r, 0.7); hirsiPinta(c, x, y, r, a); }

// kantopölkyn puolisko (pystyyn halkaistu), origo = halkaisulinjan juuri; yläpinta puoliellipsinä renkaineen, kyljessä valo oikealta
function puolipolkky(cc, side, sw, stump) {
  const ry = 0.27 * sw, top = -stump;
  cc.beginPath();
  if (side < 0) { cc.moveTo(-sw, 0); cc.lineTo(-sw * 0.96, top); cc.lineTo(0, top); cc.lineTo(0, ry); cc.ellipse(0, 0, sw, ry, 0, Math.PI / 2, Math.PI); }
  else { cc.moveTo(sw, 0); cc.lineTo(sw * 0.96, top); cc.lineTo(0, top); cc.lineTo(0, ry); cc.ellipse(0, 0, sw, ry, 0, Math.PI / 2, 0, true); }
  cc.closePath();
  const g = cc.createLinearGradient(-sw, 0, sw, 0); g.addColorStop(0, P.pölkkyV); g.addColorStop(0.6, P.pölkky); g.addColorStop(1, P.kuoriL);
  cc.fillStyle = g; cc.fill();
  cc.strokeStyle = P.kuoriT; cc.globalAlpha = 0.45; cc.lineWidth = 1.2;
  for (const q of [0.22, 0.5, 0.78]) { const xx = side * sw * q; cc.beginPath(); cc.moveTo(xx, top + ry + 3); cc.lineTo(xx + 1.2, -4); cc.stroke(); }
  cc.globalAlpha = 1;
  const yp = (a0, a1, rx, rry, ac) => { cc.beginPath(); cc.ellipse(0, top, rx, rry, 0, a0, a1, ac); };
  const [a0, a1] = side < 0 ? [Math.PI / 2, Math.PI * 1.5] : [-Math.PI / 2, Math.PI / 2];
  yp(a0, a1, sw * 0.96, ry * 0.96); cc.closePath(); cc.fillStyle = P.halko; cc.fill();
  cc.strokeStyle = P.halkoR; cc.lineWidth = 1; for (const q of [0.35, 0.65]) { yp(a0, a1, sw * 0.96 * q, ry * 0.96 * q); cc.stroke(); }
  cc.strokeStyle = P.kuoriT; cc.lineWidth = 1.2; yp(a0, a1, sw * 0.96, ry * 0.96); cc.stroke();
}
// halkaistu halko (puolisylinteri) pystyssä: keskipiste (0,0), leveys w, korkeus h; puoli<0: kaarna vasemmalla, halkaisupinta oikealla (valossa)
function halkoKappale(cc, puoli, w, h) {
  const x0 = -w / 2, y0 = -h / 2, ry = 0.3 * w, cutX = puoli < 0 ? w / 2 : -w / 2;
  const g = cc.createLinearGradient(x0, 0, x0 + w, 0);
  if (puoli < 0) { g.addColorStop(0, P.kuoriT); g.addColorStop(0.2, P.kuori); g.addColorStop(0.24, P.halkoV); g.addColorStop(1, P.halko); }
  else { g.addColorStop(0, P.halkoR); g.addColorStop(0.78, P.halkoV); g.addColorStop(0.82, P.kuoriL); g.addColorStop(1, P.kuori); }
  cc.fillStyle = g; cc.fillRect(x0, y0, w, h);
  const [a0, a1] = puoli < 0 ? [Math.PI / 2, Math.PI * 1.5] : [-Math.PI / 2, Math.PI / 2];
  cc.beginPath(); cc.ellipse(cutX, -y0, w, ry, 0, puoli < 0 ? Math.PI / 2 : 0, puoli < 0 ? Math.PI : Math.PI / 2); cc.closePath(); cc.fill();   // pohjan kaari
  cc.beginPath(); cc.ellipse(cutX, y0, w, ry, 0, a0, a1); cc.closePath(); cc.fillStyle = P.halko; cc.fill();                                           // yläpääty
  cc.strokeStyle = P.halkoR; cc.lineWidth = 0.9; for (const q of [0.4, 0.72]) { cc.beginPath(); cc.ellipse(cutX, y0, w * q, ry * q, 0, a0, a1); cc.stroke(); }
  cc.strokeStyle = P.kuoriT; cc.lineWidth = 1; cc.beginPath(); cc.ellipse(cutX, y0, w, ry, 0, a0, a1); cc.stroke();
}
// kivi: litteä, kulmikas; valopuolen tahko (oikea ylä) ja varjopuoli (vasen ala), kova reuna
function kiviPolku(c, x, y, r, s) {
  const n = 8; c.beginPath();
  for (let k = 0; k < n; k++) {
    const a = (k / n) * 6.2832 + 0.4 * hash(s + k), rr = r * (0.78 + 0.4 * hash(s * 3.1 + k * 1.7));
    const px = x + Math.cos(a) * rr * 1.35, py = y + Math.sin(a) * rr * 0.85;
    if (k) c.lineTo(px, py); else c.moveTo(px, py);
  }
  c.closePath();
}
function piirraKivi(c, x, y, r, s) {
  kiviPolku(c, x, y, r, s); c.fillStyle = P.kivi; c.fill();
  c.save(); kiviPolku(c, x, y, r, s); c.clip();
  c.fillStyle = P.kiviT; c.globalAlpha = 0.6; c.beginPath(); c.moveTo(x - 2 * r, y + 0.05 * r); c.lineTo(x + 0.3 * r, y + 0.5 * r); c.lineTo(x + 2 * r, y + 0.45 * r); c.lineTo(x + 2 * r, y + 2 * r); c.lineTo(x - 2 * r, y + 2 * r); c.closePath(); c.fill();
  c.globalAlpha = 1; c.fillStyle = P.kiviV; c.beginPath(); c.moveTo(x - 0.2 * r, y - r); c.lineTo(x + 1.6 * r, y - 0.6 * r); c.lineTo(x + 1.6 * r, y + 0.05 * r); c.lineTo(x + 0.25 * r, y - 0.2 * r); c.closePath(); c.fill();
  c.restore();
  kiviPolku(c, x, y, r, s); c.strokeStyle = P.kiviT; c.lineWidth = 1.3; c.stroke();
}
const KIVET = [[758, 9, 1.3, -9], [775, 12, 2.1, 6], [792, 15, 3.3, -3], [809, 11, 4.6, 9], [828, 13, 5.2, 0]];   // y, r, siemen, x-siirto rannasta
const rantaX = (y) => 1030 + Math.max(0, y - SHED_Y) * 0.78;

// ---------------------------------------------------------------- piirto
function piirra(K, t, S, V) {
  const tuuliK = (viive) => clamp(0.15 + 1.1 * V.tuuliV.paikka(t - viive), -1, 1);
  const vaihe = V.vaihe.paikka(t), amp = clamp((V.taso(t) - 0.4) / 0.4, 0, 1);
  const yS = (D) => HOR + (VR - HOR) / D;
  const hh = hahmo(t, V);
  const veneessa = t >= V.tCut && t < V.tCut2;                         // soutu: hän istuu veneessä (laaja kuva)
  const vt = veneTila(t, V), bx = vt.x, yB = vt.y, tilt = vt.tilt;      // vene VEDESSÄ: maininki (matala-kanava), vedot (S.voima), tuuli
  const yaw = veneKaanto(t, V), cyw = Math.cos(yaw), sxE = (cyw < 0 ? -1 : 1) * Math.max(0.2, Math.abs(cyw));   // vene kääntyy tuulessa keula rantaan: vaakapuristus + peilaus
  const YM = (c) => { c.translate(bx, 0); c.scale(sxE, 1); c.translate(-bx, 0); };
  const airoL = veneessa ? airot(t, V, hh) : [];
  const hB = hash;
  const pino = pinoLista(t, V);

  // taivas ja aurinko
  K.taso(40, (c) => {
    K.taivas(c, { kaistat: [{ y: 0, vari: P.taivas[0] }, { y: 250, vari: P.taivas[1] }, { y: 400, vari: P.taivas[2] }] });
    K.pilvi(c, { x: 1450, y: 175, l: 520, k: 40, siemen: 3, vari: P.pilvi, varjo: P.pilviV });
    K.pilvi(c, { x: 360, y: 235, l: 380, k: 28, siemen: 9, vari: P.pilvi, varjo: P.pilviV });
  });
  K.taso(30, (c) => K.kiekko(c, { x: SUNX, y: 484, r: 34, vari: P.aurinko, kehat: [{ r: 1.9, vari: P.kehat[0] }, { r: 3.0, vari: P.kehat[1] }] }));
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
        // pitkä vesijuonne: ohut, päistään suippeneva ellipsi (sama kieli kuin välkkeet), lyhyempi, pehmeä alfa; ei suorakaiteen päitä
        c.fillStyle = j % 2 ? P.vesiTumma : P.vesiValo; c.globalAlpha = 0.8; c.beginPath(); c.ellipse(x, y, l * 0.3, Math.min(pak * 0.5, l * 0.03), 0, 0, 7); c.fill(); c.globalAlpha = 1;
      }
      const hw = (24 + 36 / D) * Math.min(k, 3) * 0.6;
      for (let j = 0; j < 2; j++) {
        const hs = hash(i * 13.3 + j * 5.9), fas = V.mainFas.paikka(t) * 4, sw = Math.sin(fas * (0.6 + hs) + i * 1.3), x = sx + (hs - 0.5) * 2 * hw + sw * hw * 0.2;
        const l = hw * (0.3 + 0.5 * hash(i * 3 + j)) * (0.7 + 0.5 * amp);
        const pituus = l * (0.8 + 0.25 * sw), ry = Math.min(pak * 0.6, pituus / 22);   // välke: korkeus (2*ry) enintään 1/10 leveydestä myös lähellä, päistään suippeneva ellipsi, maininki (matala) elävöittää pituutta ja kirkkautta
        c.fillStyle = P.aurinko; c.globalAlpha = 0.55 + 0.25 * sw; c.beginPath(); c.ellipse(x, y, pituus / 2, ry, 0, 0, 7); c.fill(); c.globalAlpha = 1;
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
    varjoX(K, c, { x: 1670, y: SHED_Y, kehys: [1370, 530, 1980, SHED_Y], voima: 0.8 }, (b) => {
      b.fillRect(1400, 560, 540, SHED_Y - 560);
      b.beginPath(); b.moveTo(1376, 566); b.lineTo(1960, 540); b.lineTo(1960, 596); b.lineTo(1376, 596); b.closePath(); b.fill();
      for (const x of [1412, 1700, 1930]) b.fillRect(x - 7, 566, 14, SHED_Y - 566 + 4);
    });
    c.restore();
    // pino: pysyvät hirret (maa = vajan pohja) ja liikkuvat/pudonneet (maa = pihan taso, GY-12)
    const pysyvat = pino.filter((l) => !l.liikkuu), liikkuvat = pino.filter((l) => l.liikkuu);
    const ympyrat = (lista) => (b) => { const rivit = new Map(); for (const l of lista) { const k = Math.round(l.y / 4); const q = rivit.get(k) || { x0: 1e9, x1: -1e9, y: l.y, r: l.r }; q.x0 = Math.min(q.x0, l.x - l.r); q.x1 = Math.max(q.x1, l.x + l.r); rivit.set(k, q); } for (const q of rivit.values()) b.fillRect(q.x0, q.y - q.r, q.x1 - q.x0, 2 * q.r); };   // pinon siluetti riveittäin (ei kiekkoja)
    varjoX(K, c, { x: 1600, y: SHED_Y, kehys: [1440, SHED_Y - 170, 1700, SHED_Y] }, ympyrat(pysyvat));
    if (liikkuvat.length) varjoX(K, c, { x: 1600, y: GY - 12, kehys: [1100, 540, 2000, GY + 20], leike: maa }, (b) => { for (const { x, y, r } of liikkuvat) { b.beginPath(); b.arc(x, y, r, 0, 7); b.fill(); } });
  });
  // pino: kolmiulotteiset hirret (päätyellipsi, kaarna, reunavalo); ensin pysyvien takapinnat (pimeät raot), sitten päädyt, sitten putoavat kokonaisina
  K.taso(0.999, (c) => {
    const st = pino.filter((l) => !l.liikkuu), mv = pino.filter((l) => l.liikkuu);
    for (const l of st) hirsiTaka(c, l.x, l.y, l.r, 0.55);
    for (const l of st) hirsiPinta(c, l.x, l.y, l.r, 0);
    for (const l of mv) hirsi(c, l.x, l.y, l.r, l.a);
  });
  // ruoho ja kivet
  K.taso(1.0, (c) => {
    const ranta = (y) => 1030 + Math.max(0, y - SHED_Y) * 0.78;      // rantaviiva vinossa: kauempaa vasemmalle, lähellä oikealle
    c.fillStyle = P.ruoho2; c.beginPath(); c.moveTo(ranta(SHED_Y), SHED_Y - 6); c.lineTo(3000, SHED_Y - 6); c.lineTo(3000, 3200); c.lineTo(ranta(3200), 3200); c.closePath(); c.fill();
    c.fillStyle = P.ruoho; c.beginPath(); c.moveTo(ranta(SHED_Y + 6), SHED_Y + 6); c.lineTo(3000, SHED_Y + 6); c.lineTo(3000, 3200); c.lineTo(ranta(3200), 3200); c.closePath(); c.fill();
    c.fillStyle = P.ruohoV; c.fillRect(ranta(SHED_Y + 6), SHED_Y + 6, 3000, 3);
    c.fillStyle = P.ruoho2; c.beginPath(); c.moveTo(ranta(SHED_Y) - 40, SHED_Y + 6); c.lineTo(ranta(SHED_Y) + 30, SHED_Y + 6); c.lineTo(ranta(3200) + 30, 3200); c.lineTo(ranta(3200) - 60, 3200); c.closePath(); c.fill();
    // kivet: kulmikkaita, kovareunaisia, maassa kiinni rantaviivalla (heittovarjo samasta valosta); eivät kasaa, välit näkyvät
    for (const [y, r, sd, dx] of KIVET) {
      const x = rantaX(y) + dx, gy0 = y + r * 0.8;
      varjoX(K, c, { x, y: gy0, kehys: [x - r * 1.6 - 2, y - r - 2, x + r * 1.6 + 2, gy0 + 2] }, (b) => { kiviPolku(b, x, y, r, sd); b.fill(); });
    }
    for (const [y, r, sd, dx] of KIVET) piirraKivi(c, rantaX(y) + dx, y, r, sd);

  });

  // ---- pölkky ja halko (hakkuu): kantopölkky ja halot ovat tilavuuksia (yläpääty puoliellipsinä, kaarna, valo oikealta), varjo maahan
  K.taso(1, (c) => {
    const u6 = t - V.t6, u7 = t - V.t7, yBase = GY, stump = 1.3 * H, logH = 0.9 * H, lw = 0.8 * H;
    // kantopölkky: halkeaa V:ksi iskusta 006
    const e = u6 > 0 ? smooth(0, 0.25, u6) : 0, sw = 0.95 * H;
    // halon palojen, terän ja varren paikat (yhteiset varjolle ja piirrolle)
    const halkoP = (puoli) => {
      const w = lw / 2; let x = BX + puoli * lw * 0.25, y = yBase - stump - logH / 2, a = 0;
      if (u6 > 0) { const b = ball(u6, { x0: x, y0: y, vx: puoli * (150 + 60 * hash(puoli + 3)), vy: -(190 + 40 * hash(puoli + 5)), maa: yBase - w / 2, w: puoli * 6.3, tau: 0.28 }); x = b.x; y = b.y; a = b.a;
        if (b.maassa) { const a1 = puoli * 6.3 * b.tl, tg = (Math.round(a1 / Math.PI - 0.5) + 0.5) * Math.PI; a = lerp(a1, tg, smooth(0, 0.3, u6 - b.tl)); } }   // maahan makaamaan (ei pystyyn)
      return { x, y, a };
    };
    const t0x = BX - 0.2 * H, t0y = yBase - stump - 0.3 * H;
    const makaa = (b, w, u) => (b && b.maassa ? { ...b, a: lerp(w * b.tl, Math.round(w * b.tl / Math.PI) * Math.PI, smooth(0, 0.3, u - b.tl)) } : b);   // maahan makaamaan (ei pystyyn)
    const teraB = u7 > 0 ? makaa(ball(u7, { x0: t0x, y0: t0y, vx: 215, vy: -330, maa: yBase - 7, w: 10.5, tau: 0.22 }), 10.5, u7) : null;
    const varsiB = u7 > 0 ? makaa(ball(u7, { x0: t0x + 12, y0: t0y - 10, vx: -170, vy: -240, maa: yBase - 3, w: -7.2, tau: 0.3 }), -7.2, u7) : null;
    // tynkä (katkenneen varren pätkä) putoaa hänen kädestään kun hän lähtee fermaatin jälkeen (fermaatti_007 loppu + 0,3)
    const uD = t - (V.w1a + 0.10);
    const stubB = uD > 0 ? makaa(ball(uD, { x0: XC + 1.8 * H, y0: yBase - 3.0 * H, vx: 28, vy: -40, maa: yBase - 4, w: 3.0, tau: 0.25 }), 3.0, uD) : null;
    const stubPiirto = (cc) => { cc.beginPath(); cc.moveTo(-22, -3); cc.lineTo(20, -4); cc.lineTo(17, 3); cc.lineTo(-24, 3); cc.lineTo(-20, 0); cc.closePath(); cc.fill(); };
    // heittovarjot (13b), ennen esineitä: kantopölkky, halot, terä, varsi ja tynkä (maa = pölkyn juuri)
    varjoX(K, c, { x: BX, y: yBase, kehys: [BX - sw - 10, yBase - stump - 10, BX + sw + 10, yBase] }, (b) => {
      for (const side of [-1, 1]) rot(b, BX + side * 0.02, yBase, side * 0.075 * e, (cc) => puolipolkky(cc, side, sw, stump));
    });
    if (t < V.t6 + 0.0001 || u6 > 0) {
      varjoX(K, c, { x: BX, y: yBase, kehys: [BX - 420, yBase - 4 * H, BX + 420, yBase + 10] }, (b) => {
        for (const puoli of [-1, 1]) { const p = halkoP(puoli); rot(b, p.x, p.y, p.a, (cc) => cc.fillRect(-lw / 4, -logH / 2, lw / 2, logH)); }
      });
    }
    if (teraB) varjoX(K, c, { x: BX, y: yBase, kehys: [BX - 300, yBase - 8 * H, BX + 500, yBase + 10] }, (b) => {
      rot(b, teraB.x, teraB.y, teraB.a, (cc) => { cc.beginPath(); cc.moveTo(-10, -12); cc.lineTo(8, -14); cc.lineTo(24, 9); cc.lineTo(-4, 11); cc.closePath(); cc.fill(); });
      rot(b, varsiB.x, varsiB.y, varsiB.a, (cc) => { cc.beginPath(); cc.moveTo(-26, -3); cc.lineTo(24, -4); cc.lineTo(20, 4); cc.lineTo(-30, 3); cc.closePath(); cc.fill(); });
    });
    if (stubB) varjoX(K, c, { x: XC, y: yBase, kehys: [XC - 40, yBase - 4 * H, XC + 340, yBase + 10] }, (b) => rot(b, stubB.x, stubB.y, stubB.a, stubPiirto));
    // kantopölkky (kaksi puolta, V-halkeama)
    for (const side of [-1, 1]) rot(c, BX + side * 0.02, yBase, side * 0.075 * e, (cc) => puolipolkky(cc, side, sw, stump));
    if (e > 0) { c.fillStyle = '#2A2118'; c.beginPath(); c.moveTo(BX - 3, yBase - stump + 3); c.lineTo(BX - 0.075 * e * stump - 6 * e, yBase - stump - 1); c.lineTo(BX + 0.075 * e * stump + 6 * e, yBase - stump - 1); c.lineTo(BX + 3, yBase - stump + 3); c.lineTo(BX, yBase - 4); c.closePath(); c.fill(); }
    // halko: pystyssä pölkyn päällä; iskusta kahtia ja sivuille
    const halko = (puoli) => { const { x, y, a } = halkoP(puoli); rot(c, x, y, a, (cc) => halkoKappale(cc, puoli, lw / 2, logH)); };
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
    if (stubB) rot(c, stubB.x, stubB.y, stubB.a, (cc) => { cc.fillStyle = P.vartta; stubPiirto(cc); });
  });

  // ---- laituri: tolppa katkeaa (014); laiturin vasen pää notkahtaa ehjän tolpan ympäri (yksi kulma alas, ei hajoa); tynkä jää veteen, yläosa laskeutuu sen päälle
  K.taso(1, (c) => {
    const u14 = t - V.a14, ang = u14 > 0 ? -0.06 * smooth(0, 1.3, u14) * (1 - 0.05 * Math.exp(-Math.max(0, u14 - 1.3))) : 0;
    const HX = PIER.pivot, HY = PIER.deck + 10, posts = [580, 680, 780, 880, 980];
    const osa = (cc, sh, vasen) => {        // vasen = pivotin vasen puoli (kääntyy), muuten paikallaan
      cc.save();
      cc.beginPath(); cc.rect(PIER.x0 - 80, PIER.deck - 80, PIER.x1 - PIER.x0 + 160, WL + 6 - (PIER.deck - 80)); cc.clip();   // tolpat päättyvät vesiviivaan
      if (vasen) { cc.translate(HX, HY); cc.rotate(ang); cc.translate(-HX, -HY); }
      const x0 = vasen ? PIER.x0 : HX, x1 = vasen ? HX : PIER.x1;
      for (const x of posts) {
        if (vasen ? x >= HX : x < HX) continue;
        if (!sh) cc.fillStyle = P.tolppa;
        if (u14 > 0 && Math.abs(x - PIER.tolppa) < 2) { cc.beginPath(); cc.moveTo(x - 6, PIER.deck); cc.lineTo(x + 6, PIER.deck); cc.lineTo(x + 6, WL - 10); cc.lineTo(x + 2, WL - 15); cc.lineTo(x - 2, WL - 9); cc.lineTo(x - 6, WL - 13); cc.closePath(); cc.fill(); }   // yläosa, sirpaleinen alapää
        else cc.fillRect(x - 6, PIER.deck, 12, WL + 46 - PIER.deck);
      }
      if (!sh) cc.fillStyle = P.sivu; cc.fillRect(x0, PIER.deck + 6, x1 - x0, 16);
      if (!sh) cc.fillStyle = P.kansi; cc.fillRect(x0, PIER.deck - 3, x1 - x0, 10);
      if (!sh) { cc.fillStyle = P.kansiV; cc.fillRect(x0, PIER.deck + 6, x1 - x0, 3); }
      cc.restore();
    };
    varjoX(K, c, { x: PIER.x0, y: WL, kehys: [PIER.x0 - 10, PIER.deck - 20, PIER.x1 + 10, WL], voima: 0.8 }, (b) => { osa(b, true, true); osa(b, true, false); });
    // tolpan tynkä veteen (jää paikoilleen), yläosa on kääntyvässä osassa
    if (u14 > 0) { c.fillStyle = P.tolppa; c.beginPath(); c.moveTo(PIER.tolppa - 6, WL + 8); c.lineTo(PIER.tolppa - 6, WL - 6); c.lineTo(PIER.tolppa - 1, WL - 2); c.lineTo(PIER.tolppa + 3, WL - 7); c.lineTo(PIER.tolppa + 6, WL - 3); c.lineTo(PIER.tolppa + 6, WL + 8); c.closePath(); c.fill(); }
    osa(c, false, false); osa(c, false, true);
    // vesirenkaat tolppien tyvellä (vaihe = sama kanava kuin muu vesi)
    c.strokeStyle = P.rengas; c.lineWidth = 1.2; c.globalAlpha = 0.4;
    for (const x of posts) { c.beginPath(); c.ellipse(x, WL + 5, 10 + 2 * Math.sin(vaihe * 0.8 + x), 2.2, 0, 0, 7); c.stroke(); }
    c.globalAlpha = 1;
    if (u14 > 0 && u14 < 2.4) {
      for (let i = 0; i < 7; i++) {   // sirpaleet katkeamiskohdasta
        const hx = hash(i * 2.3 + 9), hy = hash(i * 1.9 + 4), uu = u14 - 0.02 * i; if (uu <= 0) continue;
        const b = ball(uu, { x0: PIER.tolppa + (hx - 0.5) * 10, y0: WL - 12, vx: (hx - 0.5) * 140, vy: -60 - 110 * hy, maa: WL + 6, w: (hx - 0.5) * 14, tau: 0.1 });
        c.globalAlpha = 1 - smooth(1.4, 2.4, u14); rot(c, b.x, b.y, b.a, (cc) => { cc.fillStyle = i % 2 ? P.halko : P.tolppa; cc.fillRect(-4, -1.2, 8 + 5 * hy, 2.4); }); c.globalAlpha = 1;
      }
      for (let r = 0; r < 2; r++) { const uu = u14 - 0.35 - 0.3 * r; if (uu <= 0) continue; const rx = 8 + 60 * Math.pow(uu / 2, 0.6); c.strokeStyle = P.rengas; c.globalAlpha = Math.max(0, 1 - uu / 2); c.lineWidth = 2; c.beginPath(); c.ellipse(PIER.tolppa, WL + 8, rx, rx * 0.22, 0, 0, 7); c.stroke(); c.globalAlpha = 1; }
    }
  });

  // ---- vene (+ soutaja, airot): vene on aina piirretty; veneessä (laaja kuva) se kääntyy tuulessa (YM: vaakapuristus + peilaus, keula rantaa kohti)
  const L = BL, gy = gyB;
  const veneRunko = (c) => {
    c.save(); c.translate(bx, yB); c.rotate(tilt);
    c.beginPath(); c.moveTo(-L / 2, gy(-L / 2));
    for (let x = -L / 2; x <= L / 2 + 0.1; x += 20) c.lineTo(x, gy(x));
    c.lineTo(L * 0.44, 2); c.quadraticCurveTo(0, 26, -L * 0.43, 2); c.closePath();
    c.fillStyle = P.vene; c.fill();
    c.save(); c.clip(); c.fillStyle = P.veneV; c.beginPath(); c.moveTo(-L, -8); c.lineTo(L, -2); c.lineTo(L, 60); c.lineTo(-L, 60); c.closePath(); c.fill();
    c.fillStyle = P.veneS; c.fillRect(-L, -4, 2 * L, 1.6); c.restore();
    c.strokeStyle = P.laita; c.lineWidth = 7; c.lineCap = 'butt';   // laita (yläreunan lauta)
    c.beginPath(); for (let x = -L / 2; x <= L / 2 + 0.1; x += 20) { const yy = gy(x) + 1; if (x === -L / 2) c.moveTo(x, yy); else c.lineTo(x, yy); } c.stroke();
    c.restore();
  };
  const veneMuoto = (cc) => {   // rungon ääriviiva tason koordinaatteina (path; kallistus mukana)
    cc.save(); cc.translate(bx, yB); cc.rotate(tilt); cc.moveTo(-L / 2, gy(-L / 2));
    for (let x = -L / 2; x <= L / 2 + 0.1; x += 20) cc.lineTo(x, gy(x));
    cc.lineTo(L * 0.44, 2); cc.quadraticCurveTo(0, 26, -L * 0.43, 2); cc.closePath(); cc.restore();
  };
  const bt = (lx, ly) => { const cs = Math.cos(tilt), sn = Math.sin(tilt); return [bx + lx * cs - ly * sn, yB + lx * sn + ly * cs]; };
  const seatX = bx + SEAT, istuuY = yB - 2, lockX = seatX + 1.1 * H;
  // hankain: kaksi tappia laidassa (lähilaita); a8: oikeanpuoleinen tappi murtuu, sen yläpuoli putoaa veneen SISÄÄN laidan taakse (ei lennä ulos)
  const hanka = (c) => {
    const [px, py] = bt(lockX - bx, gy(lockX - bx) + 1), u = t - V.a8;
    c.fillStyle = P.tolppa; c.fillRect(px - 4, py - 17, 4, 17);
    if (u < 0) c.fillRect(px + 4, py - 17, 4, 17); else c.fillRect(px + 4, py - 5, 4, 5);
  };
  const hankaPala = (c) => {
    const u = t - V.a8; if (!veneessa || u <= 0 || u > 0.45) return;
    const [px, py] = bt(lockX - bx, gy(lockX - bx) + 1);
    c.fillStyle = P.tolppa; c.fillRect(px + 4, py - 17 + 0.5 * G * u * u, 4, 12); c.fillStyle = P.halko; c.fillRect(px + 4, py - 6 + 0.5 * G * u * u, 4, 1.5);
  };

  // airon palat rannalla (leikkauksen V.tCut2 jälkeen): sama kaksi airoa kokonaisina osina: lähiairo (kokonaan), kaukoairon lapapää ja tynkä; veneen takana (vene on lähempänä kameraa ja peittää niiden päät), kädet piirtyvät niiden päälle
  K.taso(1, (c) => {
    if (t < V.tCut2) return;
    const t9 = tSnap(V), outer = LO - t9.sB, x0 = XL - 1.1 * H + 30;
    const osat = [
      { cx: x0 - LO / 2 - 6, cy: YK + 5, len: LO, bl: LBL, katki: null, a: 0.02 },
      { cx: x0 - outer / 2 - 40, cy: YK + 11.5, len: outer, bl: LBL, katki: 'alku', a: -0.03 },
      { cx: x0 - t9.sB / 2 - 14, cy: YK + 18, len: t9.sB, bl: 0, katki: 'loppu', a: 0.03 }];
    for (const o of osat) {
      c.save(); c.translate(o.cx, o.cy); c.rotate(Math.PI + o.a);
      c.fillStyle = 'rgba(30,24,16,0.35)'; c.fillRect(-o.len / 2 + 2, -8, o.len, 3);
      airoPiirto(c, [-o.len / 2, 0], [1, 0], o.len, o.bl, o.katki); c.restore();
    }
  });
  // vanavesi: veneen jäljessä veteen jääneet juonteet (paikka = veneen aiempi paikka, vahvuus = veneen silloinen vauhti)
  K.taso(1, (c) => {
    if (t < V.tCut || t >= V.tCut2 + 1) return;
    c.strokeStyle = P.vaahto; c.lineCap = 'round';
    for (let k = 1; k <= 18; k++) {
      const s = 0.3 * k, tt = t - s; if (tt < V.tCut) break;
      const sp = Math.abs(boatX(tt + 0.05, V) - boatX(tt - 0.05, V)) / 0.1, a = clamp(sp / 55, 0, 1) * (1 - s / 5.5);
      if (a < 0.03) continue;
      const xk = boatX(tt, V), rx = 14 + 11 * s, dy = 3 + 2.2 * Math.pow(s, 0.8);
      c.globalAlpha = 0.8 * a; c.lineWidth = 3.4; c.beginPath(); c.ellipse(xk, WLB + 4 + dy, rx, 1.5, 0, 0, 7); c.stroke();
      c.lineWidth = 2.4; c.beginPath(); c.ellipse(xk, WLB - 3 - dy * 0.5, rx * 0.8, 1.1, 0, 0, 7); c.stroke();
    }
    c.globalAlpha = 1;
  });
  // kaukoairo (hahmon takana): kädessä hankaimessa / tynkä kädessä / ulompi pala roikkuu hankaimessa / kelluu
  K.taso(1, (c) => {
    for (const o of airoL) {
      if (o.k === 'T') { c.save(); YM(c); airoPiirto(c, o.p0, o.d, o.len, o.bl, o.katki); c.restore(); }
      else if (o.k === 'vesiT') airoKeskelle(c, o);
    }
  });
  // vene runko takaa
  K.taso(1, (c) => {
    // veneen heittovarjo veteen (13b): rungon vedenpäällinen osa, maa = vesiviiva (yB)
    varjoX(K, c, { x: bx, y: yB, kehys: [bx - L / 2 - 20, yB - 60, bx + L / 2 + 20, yB + 4], voima: 0.7 }, (b) => {
      b.save(); YM(b); b.beginPath(); b.rect(bx - L, yB - 100, 2 * L, 100 + 2); b.clip(); veneRunko(b); b.restore();
    });
    c.save(); YM(c);
    veneRunko(c);
    hankaPala(c);
    // tuhto: poikkilauta (ehjä)
    const x = seatX - 0.2 * H, y = istuuY - 1.2 * H + 0.12 * H;
    c.fillStyle = P.tuhto; c.fillRect(x - 0.95 * H, y - 4, 1.9 * H, 8); c.fillStyle = P.laitaV; c.fillRect(x - 0.95 * H, y + 1, 1.9 * H, 3);
    c.restore();
  });
  K.taso(t < V.tCut ? 0.9985 : 1, (c) => {   // pinon luona hahmo piirtyy pinon (0,999) päälle: kämmen koskee hirsiin; veneessä taso 1 (lähilaita peittää sääret)
    // vastavalo: aurinko on hänen takanaan ja alempana kuin pää (kuva-y 484), joten kasvot ja etupuoli ovat varjossa ja valo kulkee vain reunaa pitkin valon (oikealle) puolelle
    K.valo.kohti = [0.97, 0.26]; K.valo.vari = '#E3CC98'; K.valo.savy = 0.29; K.valo.reuna = 0.95;
    const vanhaHeitto = K.valo.heitto; K.valo.heitto = heittoX(hh.x);
    if (hh.kuva === 'soutu') {
      c.save(); YM(c);
      K.hahmo(c, { x: hh.x, y: hh.y, korkeus: FIGH, suunta: hh.s, asento: hh.ase, tuuli: 0.05 + 0.1 * amp, tuuliHelma: 0.05, tuuliTukka: 0.08, varjoAlfa: 0 });
      c.restore();
    } else {
      K.hahmo(c, { x: hh.x, y: hh.y, korkeus: FIGH, suunta: hh.s, asento: hh.ase, tuuli: 0.08 + 0.12 * amp, tuuliHelma: 0.08, tuuliTukka: 0.1 + 0.1 * amp, varjoAlfa: hh.varjo });
    }
    K.valo.heitto = vanhaHeitto;
    // kantopölkky uudestaan hänen eteensä (hän polvistuu sen taakse, YK): sama halkeama kuin hakkuussa (e = 1)
    if (t >= V.tCut2) {
      const yb = GY, st = 1.3 * H, sw2 = 0.95 * H;
      for (const side of [-1, 1]) rot(c, BX + side * 0.02, yb, side * 0.075, (cc) => puolipolkky(cc, side, sw2, st));
      c.fillStyle = '#2A2118'; c.beginPath(); c.moveTo(BX - 3, yb - st + 3); c.lineTo(BX - 0.075 * st - 6, yb - st - 1); c.lineTo(BX + 0.075 * st + 6, yb - st - 1); c.lineTo(BX + 3, yb - st + 3); c.lineTo(BX, yb - 4); c.closePath(); c.fill();
    }
  });
  // lähilaita: veneen etupuoli peittää sääret; lähiairo (kädessä); hanka
  K.taso(1, (c) => {
    c.save(); YM(c);
    // lähi runko (yläreunan alapuoli) uudestaan hahmon päälle: vain runko-osa laidasta alas
    c.save(); c.beginPath(); c.rect(bx - L / 2 - 20, yB - 60, L + 40, 200); c.clip();
    c.save(); c.translate(bx, yB); c.rotate(tilt);
    c.beginPath(); c.moveTo(-L / 2, gy(-L / 2));
    for (let x = -L / 2; x <= L / 2 + 0.1; x += 20) c.lineTo(x, gy(x));
    c.lineTo(L * 0.44, 2); c.quadraticCurveTo(0, 26, -L * 0.43, 2); c.closePath();
    c.fillStyle = P.vene; c.fill(); c.clip(); c.fillStyle = P.veneV; c.beginPath(); c.moveTo(-L, -8); c.lineTo(L, -2); c.lineTo(L, 60); c.lineTo(-L, 60); c.closePath(); c.fill();
    c.restore(); c.restore();
    // vesi peittää rungon pinnanalaisen osan (vain rungon muoto) ja veneen peilikuva vedessä (13b): rungon pystypeilaus vesiviivan ympäri,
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
    c.save(); c.translate(bx, yB); c.rotate(tilt); c.strokeStyle = P.laita; c.lineWidth = 7; c.beginPath();
    for (let x = -L / 2; x <= L / 2 + 0.1; x += 20) { const yy = gy(x) + 1; if (x === -L / 2) c.moveTo(x, yy); else c.lineTo(x, yy); }
    c.stroke(); c.restore();
    // hanka ja lähiairo (kädessä, kiinteä): kädensija kädessä, kulkee hankaimen kautta
    if (veneessa) { hanka(c); for (const o of airoL) if (o.k === 'E') airoPiirto(c, o.p0, o.d, o.len, o.bl, o.katki); }
    c.restore();
  });
  // vesi: vedon renkaat ja pisarat (veto huipussa = isku), kelluvat airon palat ja niiden laskeutumisrenkaat, keulavaahto
  K.taso(1, (c) => {
    if (veneessa) for (const o of airoL) if (o.k === 'vesiE' || o.k === 'vesiT') {
      if (o.k === 'vesiE') airoKeskelle(c, o);   // (kaukoairon pala piirretään hankaimen takana, hahmon ja rungon alla)
      const u2 = o.f.u - o.f.tl;   // renkaat siitä, kun pala osuu veteen
      if (u2 > 0 && u2 < 2.4) for (let r = 0; r < 2; r++) { const uu = u2 - 0.3 * r; if (uu <= 0) continue; const rx = 8 + 46 * Math.pow(uu / 2.1, 0.6); c.strokeStyle = P.rengas; c.globalAlpha = Math.max(0, 0.8 * (1 - uu / 2.1)); c.lineWidth = 1.8; c.beginPath(); c.ellipse(o.f.x, o.k === 'vesiE' ? WLB + 20 : WLB - 4, rx, rx * 0.2, 0, 0, 7); c.stroke(); c.globalAlpha = 1; }
    }
    if (veneessa) V.pulls.forEach((pk, pi) => {
      const u = t - pk; if (u < -0.1 || u > 2.2) return;
      const lapat = [['T', WLB + 6]]; if (pk < V.a8 + 0.3) lapat.push(['E', WLB + 16]);   // kaksi airoa vain 1. vedossa
      for (const [kd, wy] of lapat) {
        const o = oarAtt(pk, V, kd), wx = o.st[0] + o.d[0] * LO, e = clamp(u / 2.2, 0, 1), rx = 6 + 34 * Math.pow(e, 0.6);
        c.strokeStyle = P.rengas; c.globalAlpha = 0.75 * (1 - e) * smooth(-0.1, 0.1, u); c.lineWidth = 2; c.beginPath(); c.ellipse(wx, wy, rx, rx * 0.2, 0, 0, 7); c.stroke(); c.globalAlpha = 1;
        // veden pinnasta lähtevät pienet pisarat (1-2 px): kaari painovoimalla (g = 700), putoavat veteen pieniksi renkaiksi
        for (let i = 0; i < 6; i++) {
          const hx = hash(i * 1.7 + pk), uu = u - 0.025 * i, v0 = 110 + 90 * hx, vx = (hx < 0.5 ? -1 : 1) * (35 + 85 * hash(i * 3.1 + pk));
          if (uu <= 0 || uu > 1.4) continue;
          const x = wx + vx * uu, y = wy + (-v0 * uu + 350 * uu * uu);
          if (y < wy) { c.fillStyle = P.vaahto; c.beginPath(); c.arc(x, y, 1 + 0.8 * hx, 0, 7); c.fill(); }
          else { const r = clamp((uu - 2 * v0 / 700) / 0.6, 0, 1); c.strokeStyle = P.rengas; c.globalAlpha = 0.6 * (1 - r); c.lineWidth = 1.2; c.beginPath(); c.ellipse(x, wy, 2 + 8 * r, (2 + 8 * r) * 0.2, 0, 0, 7); c.stroke(); c.globalAlpha = 1; }
        }
      }
    });
    const spR = (boatX(t + 0.05, V) - boatX(t - 0.05, V)) / 0.1, bowSp = -Math.sign(sxE) * spR, a = clamp(bowSp / 55, 0, 1);   // keulavaahto veneen oman nopeuden mukaan (keula edellä)
    if (a > 0.02) for (let k = 0; k < 4; k++) { c.globalAlpha = a * (0.85 - 0.18 * k); c.fillStyle = P.vaahto; c.beginPath(); c.ellipse(bx + sxE * (-L * 0.44 + 6 + k * 15), yB + 3, 11 * a * (1 - 0.12 * k) + 2, 2.4, 0, 0, 7); c.fill(); }
    c.globalAlpha = 1;
  });
  // vene kivellä: raapimisen sora (013): pienet kovat jyvät lentävät kivistä ja putoavat (ei savua); keula (oikea pää) osuu rantaan
  K.taso(1, (c) => {
    const u = t - V.a13;
    if (u > 0 && u < 2.0) for (let i = 0; i < 14; i++) {
      const hx = hash(i * 1.3 + 4), uu = u - 0.03 * i; if (uu <= 0) continue;
      const b = ball(uu, { x0: bx - sxE * L * 0.46 + 4 * i * hx, y0: WLB - 2, vx: 30 + 70 * hx, vy: -70 - 90 * hash(i + 2), maa: WLB + 18, w: 0, tau: 0.1 });
      c.globalAlpha = 1 - smooth(1.2, 2.0, u); c.fillStyle = i % 2 ? P.kiviT : P.kiviV; c.beginPath(); c.arc(b.x, b.y, 1.4 + 1.6 * hash(i * 3), 0, 7); c.fill(); c.globalAlpha = 1;
    }
  });
  // etuala: kaislat ja ruohonkorret. Laajassa venekuvassa ne kehystävät alakulmat (paikka näytön reunoista, ei veneen päällä)
  const laaja = t >= V.tCut && t < V.tCut2;
  K.taso(0.34, (c) => {
    if (laaja) {
      const yb = K.tasolle([0, 1085], 0.34)[1], xa = K.tasolle([40, 0], 0.34)[0], xb = K.tasolle([300, 0], 0.34)[0], xc = K.tasolle([1640, 0], 0.34)[0], xd = K.tasolle([1890, 0], 0.34)[0];
      K.kaislat(c, { x0: xa, x1: xb, y: yb, h: 520, n: 22, siemen: 9, taipuma: tuuliK(0.4), vari: P.kaisla });
      K.kaislat(c, { x0: xc, x1: xd, y: yb, h: 600, n: 24, siemen: 3, taipuma: tuuliK(0.3), vari: P.kaisla });
      return;
    }
    K.kaislat(c, { x0: 180, x1: 520, y: 1100, h: 230, n: 22, siemen: 9, taipuma: tuuliK(0.4), vari: P.kaisla });
    K.kaislat(c, { x0: 1620, x1: 2040, y: 1100, h: 280, n: 26, siemen: 3, taipuma: tuuliK(0.3), vari: P.kaisla });
  });
  K.taso(0.3, (c) => { if (!laaja) K.kaislat(c, { x0: 1760, x1: 2070, y: 1110, h: 360, n: 12, siemen: 5, taipuma: tuuliK(0.2), vari: P.kaisla2, paksuus: 1.3 }); });
}

const kortti = teeKortti({
  id: 'k06', otsikko: 'Saunapuut · elokuu', paletti: P,
  valo: { kohti: [0.88, -0.42], vari: '#FFE9B0', varjo: '#23403F', heitto: [-0.45, 0.2], reuna: 0.5, savy: 0.14 },
  horisontti: HOR, vesiraja: VR, valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
