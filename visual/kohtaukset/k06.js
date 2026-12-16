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
//   hän kävelee pinon luo ja kurottaa                | fermaatti_007.loppu .. fermaatti_008    | trapetsiprofiili (vauhti <= ~160 px/s), asento 0.6 s
//   PINO kaatuu hitaasti, kolme kerrosta (3D-hirret)| fermaatti_008, 009, 010                | gravitaatio 420 px/s2, vierintä
//   hän kääntyy pinolta (kierto, sitten suunta)      | fermaatti_008 + 0.3 .. +0.95            | kierto 0.65 s
//   hän kävelee veneelle rantaan, istuu             | fermaatti_008 .. aksentti_A_008         | trapetsi; istuutuminen 0.6 s ennen vetoa
//   VENE vedessä: maininki ja kallistus              | matala-kanava (S.voima, jousi)          | massa 2.5, kitka 1.4, jousi 1.2; nosto 3 px
//   VENE etenee: yksi veto per isku (vedon pituus = iskun voima01; diminuutio lyhyempiä)
//                                                    | aksentti_A_008..012 (veto huipussa)     | veto 0.9 s + liuku 2.4 s; airon lapa jättää renkaan
//   [SUURI] 008: HANKA (haka) murtuu, airo irti     | aksentti_A_008                         | veto huippuu cuessa (ennakoi 0.5 s); vene kallistuu
//   [SUURI] 009: AIRO katkeaa, ulompi puoli kelluu  | aksentti_A_009                         | puoliskot ballistisesti, kelluu; vene keinahtaa
//   [SUURI] 010: TOINEN AIRO katkeaa                | aksentti_A_010                         | sama
//   [SUURI] 011: TUHTO halkeaa, hän painuu          | aksentti_A_011                         | puoliskot kallistuvat 0.4 s
//   [SUURI] 012: LAITA antaa periksi, vesi sisään   | aksentti_A_012                         | aukko, suihkut 2 s, vene vajoaa 2.5 s
//   vene ajelehtii rantaan: köli osuu rantaan        | aksentti_A_013 (V.tG = a13)             | ajeluO(a12+0.4 .. a13): integraalin loppu = kosketus rantaan
//   hän astuu maihin vasta kun vene on rannassa      | a13 .. dim_aalto_012                    | trapetsi a13 -> d12 (XL), kävely keulaan a13-3.6 .. a13-0.3; kääntyminen d12 .. d12+0.8
//   [SUURI] 013: köli raapii kiveä, vene rantaan    | aksentti_A_013                         | vene +14 px 1 s, keula nousee 0.6 s, jyvät lentävät kivistä
//   [SUURI] 014: laiturin TOLPPA katkeaa            | aksentti_A_014                         | vasen pää notkahtaa 1.3 s ehjän tolpan ympäri, sirpaleet, renkaat
//   [hiljainen] hän katsoo käsiään, kumartuu        | aksentti_A_014 .. dim_aalto_012        | smoothstep
//   [hiljainen] airon palat vierekkäin, 2 ryhmää    | dim_aalto_012, korkea_askel_015        | lasku 0.9 s, kitkalla; hän kumartuu k15:ssä laskemaan toiset palat
//   [hiljainen] katse palasta toiseen, sitten kämmen | dim_aalto_012, korkea_askel_015        | smoothstep, hengitys orkesteri_aanekkyys
//   pitkät vedet 3-4: soutu jatkuu + veto jatkuu liu'ulla | aksentti_A_008..012 + ajelu         | 3 kanavalla: vene >= 1.5 veneenmittaa kivistä viimeisen vedon jälkeen; kamera leveä (z 1.4)
//   vesi: ohuet suippenevat välkkeet ja juonteet     | matala-kanava (mainFas)                 | korkeus <= 1/10 leveydestä; tihenevät horisonttia kohti
//   nousu veneessä viidessä portaassa: polvet, lantio, selkä, hartiat, leuka | tapahtumat.triolit.iskut (144,38/145,08/145,78/146,48/147,16) | porras smoothstep iskusta -0.15 .. +0.5; paino eteen ennen 1. iskua; vene keinahtaa joka portaalla
//   [pieni] 012: laudan roiske, vedon pisarat        | aksentti_A_012; aksentti_A_008..012     | 1-2 px pisarat g = 700, putoavat veteen renkaiksi (ei vartalon päällä)
//   kävely pölkyn editse (ei läpi)                   | kävelyn x (pölkyn reuna 1231)           | reitti 16 px lähempänä kameraa x 1165..1215, hahmo piirtyy pölkyn päälle
//   airon tyngät kädessä (kanto syliin), putoavat maahan | triolit.iskut[2..4] .. tDrop (d12+0.55) | kädet syliin iskusta 3 alkaen; pudotus 0,55 s painovoimalla kun kääntyminen valmis
//   k15: laskeutuminen (askel, polvi, kädet paloille)| korkea_askel_015 (+0.2 .. +2.0)        | kädet kohti paloja: lähikäsi k15+0.2..1.7, kaukokäsi +0.5..2.0; selkä hengittää (orkesteri_aanekkyys), katse gaze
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
    ajelu: S.voima((t) => 0.3 + A(t), { massa: 3, kitka: 1.5 }),
  };
  V.rowCues = [V.a8, V.a9, V.a10, V.a11, V.a12];
  V.ajeluF = (t) => V.ajelu.paikka(t);
  V.ajeluO = (a, b, t) => clamp((V.ajeluF(t) - V.ajeluF(a)) / Math.max(V.ajeluF(b) - V.ajeluF(a), 1e-6), 0, 1);
  // ---- ajoitukset (kaikki cueista)
  V.f7e = S.cue('fermaatti_007').loppu;                 // fermaatin loppu: hän lähtee tynkä kädessä
  V.w1a = V.f7e + 0.2; V.w1b = V.f8 - 0.1;             // kävely pinolle (vähintään normaali askelvauhti)
  V.pT0 = V.f8 + 0.3; V.pT1 = V.f8 + 0.95;             // kääntyminen pinolta (kierto 0,65 s)
  V.w2a = V.f8 + 0.85; V.w2b = V.a8 - 0.55;             // kävely veneelle
  V.sit0 = V.a8 - 1.15;                                 // istuutumisen siirtymä alkaa (0,6 s)
  // pasuunoiden viisi tasaista iskua (tapahtumat_kullervo1.json: triolit.iskut, 144,38..147,16): viisi nousun porrasta
  const tri = ((S.ev && S.ev.triolit) || []).find((e) => e.iskut && e.iskut.length >= 5 && e.alku > V.a12 - 6 && e.alku < V.a12 + 6);
  if (!tri) throw new Error('k06: triolit (pasuunaiskut a12:n jälkeen) puuttuvat tapahtumadatasta');
  V.tri = tri.iskut.slice(0, 5);
  V.tG = V.a13;                                         // vene koskettaa rantaa: köli osuu aksentti_A_013:ssa (ajelu-kanavan integraali päättyy)
  V.tSt = V.tri[0] - 0.7;                               // ennakko: paino eteen ennen ensimmäistä iskua
  V.RELB = 0.36 * BL;                                   // seisomapaikka keulassa (veneen koordinaatti)
  V.wA0 = V.tG - 3.6; V.wA1 = V.tG - 0.3;               // kävely veneessä keulaan
  V.tLand = V.d12;                                      // maihin astuttu ja pysähtynyt: dim_aalto_012
  V.tT0 = V.tLand; V.tT1 = V.tLand + 0.8;               // kääntyminen palojen puolelle (kierto, sitten suunta)
  V.tDrop = V.tT1 - 0.25; V.TD = 0.55;                   // palat kädestä maahan, kun kääntyminen on valmis
  // veneen vedot: yksi veto per isku, pituus = iskun voima01 (diminuutiossa vedot lyhenevät ja tihenevät)
  V.vedot = V.rowCues.map((c, i) => ({ c, S: 195 * S.cue(['aksentti_A_008', 'aksentti_A_009', 'aksentti_A_010', 'aksentti_A_011', 'aksentti_A_012'][i]).voima }));
  V.vetoSum = V.vedot.reduce((s, v) => s + v.S, 0);
  // maininki: matala-kanava (basso) on voima, vene kelluu jousella: paikka = nosto, vauhti = kallistus
  V.mainFas = S.voima((t) => 0.15 + S.kanava('matala', t), { massa: 1.5, kitka: 1 });   // välkkeiden vaihe: matala-kanavan integraali
  V.main = S.voima((t) => S.kanava('matala', t), { massa: 2.5, kitka: 1.4, jousi: 1.2 });
  { let sm = 0, n = 0, mx = 0, vx = 0; for (let tt = V.t0; tt < V.t1; tt += 0.1) { sm += V.main.paikka(tt); n++; }
    V.mainM = sm / n; for (let tt = V.t0; tt < V.t1; tt += 0.1) { mx = Math.max(mx, Math.abs(V.main.paikka(tt) - V.mainM)); vx = Math.max(vx, Math.abs(V.main.vauhti(tt))); }
    V.mainS = Math.max(mx, 1e-6); V.mainV = Math.max(vx, 1e-6); }
  // kamera-avaimet: saapumisaika, paikka, zoom, lähdön viive
  const HAND = [XC + 1190 - 1128 + 70, GY - 3.4 * H];
  V.avaimet = [
    { t: V.t0, P: [960, 540], z: 1 },
    { t: V.tIn, P: [lerp(960, XC + 55, 0.35), lerp(540, GY - 2.2 * H, 0.35)], z: 1.45, viive: 0 },   // tauossa kamera kulkee: hidas ajo kohti hakkuupaikkaa alusta asti (P40, P47)
    { t: V.t7, P: [XC + 55, GY - 2.2 * H], z: 3.0, viive: 0.0 },
    { t: V.f7, P: [XC + 40, GY - 4.2 * H], z: 4.6, viive: 0.4 },
    { t: V.f8, P: [1330, GY - 2.6 * H], z: 2.4, viive: 1.0 },
    { t: V.a8 - 1.7, P: [1090, GY - 2.5 * H], z: 2.2, viive: 0.3 },
    { t: V.a8, P: [840, 720], z: 2.0, viive: 0.0 },
    { t: V.a12 + 0.5, P: [430, 725], z: 1.4, viive: 0.0 },   // laaja kuva: ranta, laiturin tolpat ja vene liikkuvat toistensa ohi (kamera ei seuraa venettä)
    { t: V.a13, P: [960, 720], z: 1.75, viive: 1.0 },
    { t: V.a14 + 0.6, P: [960, 720], z: 1.75, viive: 0.0 },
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
  const yG = GY, xP = XPILE - 150, xSeat0 = XB0 + SEAT, vt = veneTila(t, V);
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
  // 2. tynkä pudotetaan, kävely pinolle, kurotus, kääntyminen, kävely veneelle, istuutuminen (yksi jatkuva nopeusprofiili per osuus)
  if (t < V.w2b) {
    let x, s = 1, ase;
    if (t < V.pT1) {
      x = lerp(XC, xP, trap(t, V.w1a, V.w1b, 0.4));
      const bl = smooth(V.w1a - 0.2, V.w1a + 0.5, t);
      let a1 = mixA(chopH, kavely((x - XC) / STRIDE), bl); a1 = { ...a1, kirves: bl < 0.4 ? 1 : 0 };
      const reach = smooth(V.f8 - 0.5, V.f8 + 0.1, t) * (1 - smooth(V.f8 + 0.25, V.f8 + 0.85, t));
      ase = mixA(a1, TOIMINNOT.kammen(reach), smooth(V.f8 - 0.7, V.f8 - 0.1, t));
      if (t >= V.pT0) { const kf = smooth(V.pT0, V.pT1, t), kb = ase.kaanto; ase = { ...ase, kaanto: lerp(kb, -kb, kf) }; }   // vartalon kierto ensin, suunta vaihtuu kun kierto on valmis
    } else {
      s = -1; x = xP - (xP - xSeat0) * trap(t, V.pT1, V.w2b, 0.5);
      ase = mixA(TOIMINNOT.kammen(0), kavely((xP - x) / STRIDE), smooth(V.pT1, V.pT1 + 0.6, t));
      ase = mixA(ase, TOIMINNOT.soutu(0, { lauta: false }), smooth(V.sit0, V.a8 - 0.55, t));
    }
    const maa = smooth(1100, 1020, x);                                   // veneen reunan kohdalla jalat siirtyvät veneen pohjalle
    const editse = 16 * smooth(1165, 1215, x);                           // pölkyn (x 1231..1293) editse: reitti kulkee lähempänä kameraa, jalat pölkyn pohjakaaren alapuolella, hahmo piirtyy pölkyn päälle (ei läpi)
    return { x, y: lerp(yG + editse, vt.y - 2, maa), s, ase, varjo: 0.55 * (1 - maa), kuva: 'kavely', oar: smooth(V.a8 - 1.0, V.a8 - 0.5, t) };
  }
  // 3. soutaa (vene liikkuu: veneTila): vaihe = veto huipussa cuessa; rikkoutumisen jälkeen maininki keinuttaa
  const vaiheR = clamp(0.35 + 0.22 * swell, 0, 1);                     // airojen pitoasento a12:n jälkeen (sama kuin soudun lopussa)
  if (t < V.tLand) {
    const tuhtoP = 0.3 * H * smooth(V.a11, V.a11 + 0.4, t);
    let vaihe = 0;
    for (const rc of V.rowCues) vaihe = Math.max(vaihe, puls(t, rc, 0.5, 0.6));
    if (t > V.a12) vaihe = lerp(vaihe, vaiheR, smooth(V.a12 + 0.7, V.a12 + 2.0, t));
    vaihe = clamp(vaihe, 0, 1);
    const ysit = vt.y - 2 + tuhtoP, xs = vt.x + SEAT;
    const ase = TOIMINNOT.soutu(vaihe, { lauta: false });
    if (t < V.tSt) return { x: xs, y: ysit, s: 1, ase, varjo: 0, kuva: 'soutu', vaihe, oar: 1 };
    // 4. nousu seisomaan viidessä portaassa pasuunaiskuilla (V.tri): polvet, lantio, selkä, hartiat, leuka; jokainen porras smoothstep (0,65 s, alkaa 0,15 s ennen iskua)
    const lean = smooth(V.tSt, V.tri[0] - 0.1, t);                      // ennakko: paino eteen ennen ensimmäistä iskua
    const A0 = mixA(ase, TOIMINNOT.soutu(0, { lauta: false }), lean), B0 = TOIMINNOT.kammen(0);
    const L = V.tri.map((tc) => smooth(tc - 0.15, tc + 0.5, t));
    const aL = mixA(A0, B0, (L[0] + L[1]) / 2), aS = mixA(A0, B0, L[2]), aH = mixA(A0, B0, L[3]), aP = mixA(A0, B0, L[4]);
    const aM = mixA(A0, B0, (L[0] + L[1] + L[2] + L[3] + L[4]) / 5);
    const stand = { ...aM, lx: aL.lx, ly: aL.ly, lk: aL.lk, jE: aL.jE, jT: aL.jT, istuin: aL.istuin, istuinLaji: aL.istuinLaji, s1: aS.s1, s2: aS.s2,
      olat: aH.olat, olkaEteen: aH.olkaEteen, kaula: aP.kaula, paa: aP.paa };
    // kävely veneen keulaan (wA0..wA1), odotus keulassa, askel maihin vasta kun vene on rannassa (V.tG) ja maihin pysähdys V.tLand
    const rel = (tt) => SEAT + (V.RELB - SEAT) * trap(tt, V.wA0, V.wA1, 0.5);
    const walkX = (tt, bxc) => { const xa = bxc + rel(tt); return xa + trap(tt, V.tG, V.tLand, 0.4) * (XL - xa); };
    const x = walkX(t, vt.x);
    // kävelyn vaihe = kuljettu matka (ilman veneen liikettä): kävely alkaa aina kontaktiasennosta; painotus ikkunoittain (ei vauhdista)
    const dW = (tt, bxc) => { const xa = bxc + rel(tt); return (rel(tt) - SEAT) + trap(tt, V.tG, V.tLand, 0.4) * (XL - xa); };
    const wk = Math.max(smooth(V.wA0 - 0.1, V.wA0 + 0.5, t) * (1 - smooth(V.wA1 - 0.25, V.wA1 + 0.35, t)), smooth(V.tG - 0.1, V.tG + 0.4, t) * (1 - smooth(V.tLand - 0.5, V.tLand + 0.1, t)));
    // seisoessa: veneen keinunta (matala-kanava) heiluttaa; katse: palat vedessä (alas) ja sitten rantaan (ylös ennen kävelyä)
    const sway = swell * 0.12 * (1 - wk), kat = smooth(V.tri[4] + 0.4, V.tri[4] + 1.6, t) * (1 - smooth(V.tri[4] + 1.6, V.wA0 - 0.1, t));
    const stand2 = { ...stand, lx: stand.lx + sway, s1: stand.s1 + 2.5 * swell * (1 - wk), paa: stand.paa + 9 * kat, kaula: stand.kaula + 4 * kat };
    const a3 = mixA(stand2, kavely(dW(t, vt.x) / STRIDE), wk);
    const maa = smooth(1040, 1100, x), up = (L[0] + L[1]) / 2;
    const ase3 = kanto(a3, t, V, hengi);
    if (t < V.tLand - 1e-9) return { x, y: lerp(lerp(ysit, vt.y - 2, up), YK, maa), s: 1, ase: ase3, varjo: 0.55 * smooth(0.85, 1, maa), kuva: 'kavely', vaihe, oar: 1, fw: 1 };
  }
  // 5. maissa: pysähtyy dim_aalto_012:ssa, kääntyy palojen puolelle (kierto, sitten suunta), palat kädestä maahan (tDrop), sitten k15: laskeutuu polvilleen, käsi ojoon
  const xL = XL;
  const c2 = smooth(V.k15 - 0.5, V.k15 + 0.5, t) * (1 - smooth(V.k15 + 1.6, V.k15 + 3.0, t));   // lasku palojen luo (k15)
  const tUp1 = V.d12 + 0.3;
  const oja = smooth(tUp1 - 0.15, tUp1 + 0.75, t) * (1 - smooth(V.k15 - 0.55, V.k15 + 0.15, t));
  const ojaK = smooth(V.k15 + 2.6, V.k15 + 3.8, t);   // lopussa molemmat kämmenet auki rinnan edessä (aksentti_B_052 avaa sormet)
  const pysty0 = ojaK > 0 ? TOIMINNOT.kammenet(ojaK, { pohja: TOIMINNOT.kammen(oja) }) : TOIMINNOT.kammen(oja);
  const gaze = smooth(V.d12, V.d12 + 0.8, t) * (1 - smooth(V.k15 - 0.3, V.k15 + 0.3, t)) - smooth(V.k15 + 2.0, V.k15 + 3.0, t) * 0.5;   // katse: 1. palat, 2. palat, sitten kämmen
  // k15-lasku (c2): paino ensin eteen (ylävartalo kallistuu eteen, lähijalka astuu eteen), sitten kauempi polvi maahan (toinen polvi ensin),
  // lantio laskee tasaisesti; kädet hakeutuvat kohti paloja. Maakosketus: polvi ja kengänkärki nurmella pölkyn vasemmalla puolella.
  const pysty1 = { ...pysty0, paa: pysty0.paa + 7 * gaze * (1 - oja), s1: pysty0.s1 + 3 * (hengi - 0.5) };
  const pAskel = { ...ASENNOT.polvillaan, lx: 0.3, ly: 3.15, s1: 12, s2: 20, kaula: 12, paa: 16, ilme: pysty1.ilme, vE: [30, 22, 0], vT: [22, 26, 0], jE: [1.0, 0.28, 0], jT: [-1.25, 0.55, 50],
    ikE: [1.75, 1.35, 75, 0], ikT: [1.95, 1.25, 75, 0], kE: 2, kT: 2, zT: 1 };   // kädet valmiiksi IK-mixissä painolla 0: ei IK:n äkillistä päälle kytkeytymistä polvistumisen alussa
  // polvillaan ei jämähdä: kädet jatkavat kohti paloja (k15 + palojen putoaminen, lähikäsi ensin, kaukokäsi viiveellä), ylävartalo painuu eteen,
  // hengitys (orkesteri_aanekkyys = hengi) nostaa ja laskee selkää ja hartioita, katse seuraa paloja (gaze)
  const kr = smooth(V.k15 + 0.2, V.k15 + 1.7, t), kr2 = smooth(V.k15 + 0.5, V.k15 + 2.0, t);
  const pPolvi = { ...ASENNOT.polvillaan, lx: 0.35, ly: 2.4, s1: 24 + 6 * kr + 4 * (hengi - 0.5), s2: 40 + 8 * kr + 3 * (hengi - 0.5), kaula: 20 + 6 * kr, paa: 26 + 8 * kr - 4 * gaze, olat: 0.1 * hengi,
    ilme: pysty1.ilme, jE: [1.1, 0.28, 0], jT: [-1.55, 0.55, 72],
    ikE: [lerp(1.75, 2.2, kr), lerp(1.35, 0.62, kr), 75 + 15 * kr, 1], ikT: [lerp(1.95, 2.4, kr2), lerp(1.25, 0.55, kr2), 75 + 15 * kr2, 1], kE: 2, kT: 2, zT: 1 };
  const wK = clamp(c2, 0, 1) * 2, iK = Math.min(1, Math.floor(wK)), sK = [pysty1, pAskel, pPolvi];
  const pysty = c2 <= 0 ? pysty1 : mixA(sK[iK], sK[iK + 1], wK - iK);
  let suunta = -1, ase = kanto(pysty, t, V, hengi), fw = -1;
  // kääntyminen: vartalon kierto (kaanto) kiertyy ensin vastakkaiseksi, suunta vaihtuu vasta kun kierto on valmis
  if (t < V.tT1) {
    const kf = smooth(V.tT0, V.tT1, t), kb = ase.kaanto;
    ase = { ...ase, kaanto: lerp(kb, -kb, kf) }; suunta = 1; fw = lerp(1, -1, kf);
  }
  const k5 = smooth(V.b52 - 0.2, V.b52 + 0.8, t);
  if (k5 > 0) ase = { ...ase, kE: lerp(ase.kE, 4, k5) };
  return { x: xL, y: YK, s: suunta, ase, varjo: 0.55, kuva: 'kammen', vaihe: vaiheR, oar: 1, fw };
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

// airon tyngät käsissä: kädet nousevat syliin (kanto) viimeisen iskun tienoilla ja pysyvät siinä kunnes palat putoavat (tDrop)
// ikE/ikT = ranteen kohta (pään mittoja jaloista, eteenpäin), sekoitetaan pohja-asennon käsiin; kädet otteessa (kE/kT = 2)
const KANTO_E = [1.0, 3.45, 90], KANTO_T = [1.2, 3.55, 90];
function kantoPaino(t, V) { return smooth(V.tri[2], V.tri[4] + 2.4, t) * (1 - smooth(V.tDrop, V.tDrop + 0.9, t)); }
function ikSek(a, tgt, w) {   // jatkuva sekoitus: kohteiden painot a[3]*(1-w) ja w; FK-osuus (1-a[3])*(1-w)
  if (w <= 0) return a;
  const aw = a ? a[3] : 0, wa = aw * (1 - w), wb = w, tot = wa + wb;
  if (!a || tot <= 1e-6) return [tgt[0], tgt[1], tgt[2], w];
  return [(wa * a[0] + wb * tgt[0]) / tot, (wa * a[1] + wb * tgt[1]) / tot, (wa * a[2] + wb * tgt[2]) / tot, 1 - (1 - aw) * (1 - w)];
}
function kanto(ase, t, V, hengi) {
  const w = kantoPaino(t, V);
  if (w <= 0) return ase;
  return { ...ase, ikE: ikSek(ase.ikE, KANTO_E, w), ikT: ikSek(ase.ikT, KANTO_T, w), kE: lerp(ase.kE ?? 0, 2, w), kT: lerp(ase.kT ?? 0, 2, w), zT: 1,
    s1: ase.s1 + 1.5 * (hengi - 0.5) * w };
}

// veneen x: lähtö (rannassa), yksi veto per isku (a8..a12), ajelehtii rantaan (ajelu-kanavan integraali), köli raapii (a13)
function boatX(t, V) {
  let x = XB0;
  for (const { c, S } of V.vedot) { const u = t - (c - 0.5); x -= S * (0.55 * smooth(0, 1.3, u) + 0.45 * smooth(0.6, 3.2, u)); }   // veto 1,3 s (huippunopeus cuen jälkeen) + pitkä liuku (3 s)
  x += (XG - (XB0 - V.vetoSum)) * smooth(V.a12 + 0.4, V.a12 + 2.2, t) * (0.5 * V.ajeluO(V.a12 + 0.4, V.tG, t) + 0.5 * smooth(V.a12 + 0.4, V.tG, t));   // ajelu-kanava + pehmeä pysähdys kivelle
  x += 14 * smooth(V.a13, V.a13 + 1.0, t);                             // 013: köli raapii, aalto työntää rungon kivelle
  return x;
}
// veneen tila: x, y (vedessä, maininki matala-kanavasta), kallistus (veto, rikkoutumiset, maininki)
// Varjon suunta esineen paikan mukaan (13b, P42): aurinko näkyy kuvassa x SUNX:ssä horisontissa takana, joten sen vasemmalla puolella olevat esineet
// heittävät varjon vasemmalle eteen ja oikealla puolella olevat oikealle eteen; suoraan auringon edessä varjo tulee kohti katsojaa.
const SUNX = 1000;
const heittoX = (x) => [-0.45 * clamp((SUNX - x) / 450, -1, 1), 0.2];
function varjoX(K, c, o, piirra) { const v = K.valo, vanha = v.heitto; v.heitto = heittoX(o.x); K.heittoVarjo(c, o, piirra); v.heitto = vanha; }

function veneTila(t, V) {
  const x = boatX(t, V);
  const mn = clamp((V.main.paikka(t) - V.mainM) / V.mainS, -1.5, 1.5), mv = clamp(V.main.vauhti(t) / V.mainV, -1.5, 1.5);
  const sink = 16 * smooth(V.a12, V.a12 + 2.5, t) + 4 * smooth(V.a11, V.a11 + 0.5, t);
  let kick = 0, dip = 0;
  V.rowCues.forEach((c, i) => {
    const u = t - c, f = u > 0 ? Math.exp(-u / 0.8) * smooth(0, 0.12, u) : 0;   // rikkoutuminen / veto: vaimeneva keinahdus
    kick += (i === 0 ? 0.018 : 0.012) * f * Math.sin(2 * Math.PI * u / 1.5); dip += 1.6 * f;
  });
  const pull = V.rowCues.reduce((s, c) => Math.max(s, puls(t, c, 0.5, 0.7)), 0);
  const keula = 0.05 * puls(t, V.a13 + 0.2, 0.6, 1.5);
  // nousu viidessä portaassa (V.tri): paino eteen kallistaa venettä ennen ensimmäistä iskua, jokainen porras keinauttaa venettä, vaimeneva heilahdus
  const ln = smooth(V.tSt, V.tri[0] - 0.1, t);
  let rockT = 0.016 * ln * (1 - smooth(V.tri[0], V.tri[0] + 0.5, t)), rockY = 2.2 * ln * (1 - smooth(V.tri[0], V.tri[0] + 0.5, t));
  for (const tc of V.tri) { const u = t - tc; if (u > 0) { const f = Math.exp(-u / 0.6) * smooth(0, 0.1, u); rockT += 0.007 * f * Math.sin(2 * Math.PI * u / 1.4); rockY -= 0.7 * f * Math.sin(Math.PI * Math.min(1, u / 0.5)); } }
  return { x, y: WLB + sink + 3.2 * mn + dip - 1.2 * pull + rockY, tilt: 0.011 * mv + kick - 0.005 * pull + keula - 0.006 * smooth(V.a12, V.a12 + 2.5, t) + rockT };
}

// ---------------------------------------------------------------- esineet: tilavuus (päätyellipsi, kaarnan sivu, valo oikealta takaa)
// Valo (13b): aurinko oikealla takana (valo.kohti [0.88,-0.42]), varjot lankeavat vasemmalle alas. Siksi valopuoli = oikea ylä (reunavalo),
// varjopuoli = vasen ala; esineet heittävät varjon K.heittoVarjolla samalla säännöllä kuin hahmo.
function pinoLista(t, V) {
  const r = 12, ryh = [V.f8, V.f9, V.f10], out = [];
  for (let row = 0; row < 7; row++) {
    const n = row % 2 ? 7 : 8, x0 = 1470 + (row % 2 ? r : 0), grp = row >= 4 ? 6 - row : -1;   // kerrokset 0 (alin) .. 6; kolme ylintä putoaa
    for (let i = 0; i < n; i++) {
      let x = x0 + i * 2 * r + r, y = SHED_Y - r - row * (r * 1.8), a = 0, liikkuu = false;
      if (grp >= 0 && t > ryh[grp]) {
        const u = t - ryh[grp] - 0.5 * hash(row * 7 + i * 3) * 0.8;
        if (u > 0) {
          const vx = (hash(row * 3 + i) - 0.35) * 150, w = (hash(i * 5 + row) - 0.5) * 3;
          const maa2 = GY - 20 + 18 * hash(i + row * 2) - 6 * (6 - row);
          const bb = ball(u, { x0: x, y0: y, vx, vy: -20, maa: Math.min(maa2, GY - r + 4 * hash(i)), w, tau: 0.7 });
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
  const oarA = hh.oar ?? 0, veneessa = oarA > 0.001;                 // airot (ja kelluvat palat) näkyvät soudusta alkaen
  // airon tyngät käsissä (nousu, kanto): ranteen paikat luurangosta (apukanvas, ei kirjaudu nykäysmittariin), tyngän suunta eteenpäin-alas
  const kasiT = (tt) => {
    const h2 = tt === t ? hh : hahmo(tt, V);
    V.apu = V.apu || new OffscreenCanvas(8, 8);
    const k = piirraKeho(V.apu.getContext('2d'), { x: 0, y: 0, korkeus: FIGH, suunta: h2.s, asento: h2.ase, tuuli: 0 });
    return { E: [h2.x + k.otteet.E[0], h2.y + k.otteet.E[1]], T: [h2.x + k.otteet.T[0], h2.y + k.otteet.T[1]], fw: h2.fw ?? h2.s };
  };
  const holdOn = t >= V.tSt - 0.3 && t < V.tDrop;
  const kasi = holdOn ? kasiT(t) : null;
  const holdW = smooth(V.tSt - 0.3, V.tSt + 0.3, t), carryW = smooth(V.tri[2], V.tri[4] + 2.4, t);
  const holdE = kasi && { g: kasi.E, fw: kasi.fw, alpha: 0.96 }, holdT = kasi && { g: kasi.T, fw: kasi.fw, alpha: 0.66 };   // tyngän kulma alaspäin (rad) eteenpäin-alas
  const vt = veneTila(t, V), bx = vt.x, yB = vt.y, tilt = vt.tilt;      // vene VEDESSÄ: maininki (matala-kanava), vedot, rikkoutumisreaktiot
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
    c.fillStyle = P.ruoho2; c.beginPath(); c.moveTo(ranta(SHED_Y), SHED_Y - 6); c.lineTo(3000, SHED_Y - 6); c.lineTo(3000, 1300); c.lineTo(ranta(1300), 1300); c.closePath(); c.fill();
    c.fillStyle = P.ruoho; c.beginPath(); c.moveTo(ranta(SHED_Y + 6), SHED_Y + 6); c.lineTo(3000, SHED_Y + 6); c.lineTo(3000, 1300); c.lineTo(ranta(1300), 1300); c.closePath(); c.fill();
    c.fillStyle = P.ruohoV; c.fillRect(ranta(SHED_Y + 6), SHED_Y + 6, 3000, 3);
    c.fillStyle = P.ruoho2; c.beginPath(); c.moveTo(ranta(SHED_Y) - 40, SHED_Y + 6); c.lineTo(ranta(SHED_Y) + 30, SHED_Y + 6); c.lineTo(ranta(1300) + 30, 1300); c.lineTo(ranta(1300) - 60, 1300); c.closePath(); c.fill();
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
  const bt = (lx, ly) => { const cs = Math.cos(tilt), sn = Math.sin(tilt); return [bx + lx * cs - ly * sn, yB + lx * sn + ly * cs]; };
  // airot
  const seatX = bx + SEAT;
  const lockX = seatX + 1.1 * H, Lo = 3.4 * H;
  const jalkaY = yB - 2;
  const tuhtoPudotus = 0.3 * H * smooth(V.a11, V.a11 + 0.4, t);
  const istuuY = jalkaY + tuhtoPudotus;
  const rowState = () => {
    const ve = hh.vaihe ?? 0, e = ve * ve * (3 - 2 * ve);
    const gE = [seatX + (lerp(1.95, 0.2, e)) * H, istuuY - lerp(2.62, 2.66, e) * H - 0.08 * H * Math.sin(Math.PI * e) * 0];
    const gT = [gE[0] + 0.14 * H, gE[1] - 0.06 * H];
    // soutuvaiheessa airojen kahvat ovat rigin todellisissa käsissä: yksi käsi per airo (lähikäsi E lähiairossa, kaukokäsi T kaukoairossa)
    const rw = 1 - smooth(V.tSt - 1.2, V.tSt - 0.3, t);
    if (rw > 0 && t >= V.a8 - 1.0) { const kk = kasiT(t); return { gE: [lerp(gE[0], kk.E[0], rw), lerp(gE[1], kk.E[1], rw)], gT: [lerp(gT[0], kk.T[0], rw), lerp(gT[1], kk.T[1], rw)] }; }
    return { gE, gT };
  };
  const airo = (c, g, lock, kind, tcrack, tone, hold) => {
    // kind: 'E' lähi, 'T' kaukoairo. lock = [x, y] hanka. Kunkin airon tila: ennen 008 napa lukossa; 008 jälkeen vapaa; tcrack jälkeen katki
    const dx = lock[0] - g[0], dy = lock[1] - g[1], dl = Math.hypot(dx, dy) || 1;
    let dir = [dx / dl, dy / dl];
    const u8 = t - (kind === 'E' ? V.a8 : V.a10);   // lähiairon hanka murtuu a8:ssa; kaukoairo pysyy hangassa kunnes katkeaa (a10)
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
    const pEnd = brk ? [g[0] + dir[0] * cut, g[1] + dir[1] * cut] : [g[0] + dir[0] * full, g[1] + dir[1] * full];   // kelluvan palan lähtöpaikka: istuma-asennon mukaan (kuten ennen)
    if (hold && brk) {   // nousu ja kanto: tynkä on hänen kädessään (ote = ranne), suunta kääntyy eteenpäin-alas
      const dC = [hold.fw * Math.cos(hold.alpha), Math.sin(hold.alpha)];
      const dd = [lerp(dir[0], dC[0], carryW), lerp(dir[1], dC[1], carryW)], dn = Math.hypot(dd[0], dd[1]) || 1;
      const gH = [lerp(g[0], hold.g[0], holdW), lerp(g[1], hold.g[1], holdW)], d2 = [dd[0] / dn, dd[1] / dn];
      seg(gH, [gH[0] + d2[0] * cut, gH[1] + d2[1] * cut], 5);
    } else if (!(brk && t >= V.tDrop && kind)) seg(g, pEnd, 5);
    if (!brk) blade([g[0] + dir[0] * (full - 30), g[1] + dir[1] * (full - 30)], dir, 36);
    else {   // sirpale kellumaan
      const x0 = pEnd[0], y0 = pEnd[1], vx = (kind === 'E' ? 1 : -1) * 60 + 20;
      const b = ball(ucr, { x0, y0, vx, vy: -80, maa: WLB + 16 + (kind === 'E' ? 0 : 6), w: (kind === 'E' ? 1 : -1) * 2.6, tau: 0.8 });
      c.save(); c.translate(b.x, b.y); c.rotate(b.maassa ? Math.atan2(dir[1], dir[0]) * 0.2 + 0.3 * Math.sin(vaihe * 0.7 + (kind === 'E' ? 0 : 2)) : Math.atan2(dir[1], dir[0]) + b.a);
      seg([0, 0], [(full - cut) * 0.5, 0], 5); seg([(full - cut) * 0.5, 0], [full - cut - 30, 0], 5); blade([full - cut - 30, 0], [1, 0], 36); c.restore();
      // katkeamiskohdan sirpaleet
      if (ucr < 0.9) { c.fillStyle = P.halko; for (let i = 0; i < 4; i++) c.fillRect(pEnd[0] + (i - 1.5) * 4 + ucr * 40 * (i - 1.5), pEnd[1] - 5 + ucr * ucr * 200 * (0.6 + hash(i)), 5, 2); }
    }
  };
  // hanka: kaksi tappia laidassa; 008: toinen murtuu ja lentää
  const hanka = (c, kind) => {
    const lx = lockX, ly0 = (kind === 'E' ? gy(lx - bx) + 1 : gy(lx - bx) - 3);
    const [px, py] = bt(lx - bx, ly0 - 0);
    const u = t - V.a8;
    c.fillStyle = P.tolppa;
    if (kind === 'E') {
      c.fillRect(px - 4, py - 17, 4, 17);
      if (u < 0) c.fillRect(px + 4, py - 17, 4, 17);
      else { const b = ball(u, { x0: px + 6, y0: py - 9, vx: 120, vy: -230, maa: WLB + 14, w: 11, tau: 0.3 }); rot(c, b.x, b.y, b.a, (cc) => { cc.fillStyle = P.tolppa; cc.fillRect(-2, -8, 4, 16); cc.fillStyle = P.halko; cc.fillRect(-2, 6, 4, 2); }); c.fillStyle = P.tolppa; c.fillRect(px + 4, py - 5, 4, 5); }
    }
  };

  // kaukolaita ja kaukoairo (hahmon takana)
  K.taso(1, (c) => {
    if (veneessa) {
      const { gT } = rowState();
      c.save(); c.globalAlpha = oarA;
      airo(c, gT, [lockX + 1.4 * H, bt(lockX - bx, gy(lockX - bx) - 3)[1] - 0.6 * H], 'T', V.a10, true, holdT);
      c.restore();
    }
  });
  // vene runko takaa ja soutaja
  K.taso(1, (c) => {
    // vene on piirretty hahmon takaa; hahmo sitten, sitten lähilaita
    // veneen heittovarjo veteen (13b): rungon vedenpäällinen osa, maa = vesiviiva (yB)
    varjoX(K, c, { x: bx, y: yB, kehys: [bx - L / 2 - 20, yB - 60, bx + L / 2 + 20, yB + 4], voima: 0.7 }, (b) => {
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
    const vanhaHeitto = K.valo.heitto; K.valo.heitto = heittoX(hh.x);
    if (hh.kuva === 'soutu') {
      K.hahmo(c, { x: hh.x, y: hh.y, korkeus: FIGH, suunta: hh.s, asento: hh.ase, tuuli: 0.05 + 0.1 * amp, tuuliHelma: 0.05, tuuliTukka: 0.08, varjoAlfa: 0 });
    } else {
      K.hahmo(c, { x: hh.x, y: hh.y, korkeus: FIGH, suunta: hh.s, asento: hh.ase, tuuli: 0.08 + 0.12 * amp, tuuliHelma: 0.08, tuuliTukka: 0.1 + 0.1 * amp, varjoAlfa: hh.varjo });
    }
    K.valo.heitto = vanhaHeitto;
    // kantopölkky uudestaan hänen eteensä (hän polvistuu sen taakse, YK): sama halkeama kuin hakkuussa (e = 1)
    if (t > V.tLand - 2.5) {
      const yb = GY, st = 1.3 * H, sw2 = 0.95 * H;
      for (const side of [-1, 1]) rot(c, BX + side * 0.02, yb, side * 0.075, (cc) => puolipolkky(cc, side, sw2, st));
      c.fillStyle = '#2A2118'; c.beginPath(); c.moveTo(BX - 3, yb - st + 3); c.lineTo(BX - 0.075 * st - 6, yb - st - 1); c.lineTo(BX + 0.075 * st + 6, yb - st - 1); c.lineTo(BX + 3, yb - st + 3); c.lineTo(BX, yb - 4); c.closePath(); c.fill();
    }
  });
  // lähilaita: veneen etupuoli peittää sääret (aina, koska hän astuu veneeseen ja pois); lähiairo; hanka; laidan rikkoutuminen ja suihkut
  K.taso(1, (c) => {
    {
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
      if (veneessa) { c.save(); c.globalAlpha = oarA; hanka(c, 'E'); const { gE } = rowState(); airo(c, gE, [lockX, bt(lockX - bx, gy(lockX - bx))[1] - 8], 'E', V.a9, false, holdE); c.restore(); }
      // laita: pudonnut lauta ja suihkut
      if (laitaRikki) {
        const xm = (GAP[0] + GAP[1]) / 2;
        const [px, py] = bt(xm, gy(xm) + 4);
        const b = ball(u12, { x0: px, y0: py, vx: 60, vy: -150, maa: WLB + 24, w: 3.4, tau: 0.6 });
        rot(c, b.x, b.y, b.a * 0.7, (cc) => { cc.fillStyle = P.laita; cc.fillRect(-(GAP[1] - GAP[0]) / 2, -4, GAP[1] - GAP[0], 8); cc.fillStyle = P.laitaV; cc.fillRect(-(GAP[1] - GAP[0]) / 2, 1, GAP[1] - GAP[0], 3); });
        // 012: laidan murtuessa pudonnut lauta lyö veteen: pienet pisarat (1-2 px) lentävät kaaressa veden pinnalta veneen ulkopuolelle ja putoavat veteen renkaiksi (ei vartalon päällä)
        if (u12 < 2.6) for (let i = 0; i < 10; i++) {
          const hx = hash(i * 2.1), uu = u12 - 0.06 * i * hash(i) - 0.3, v0 = 90 + 110 * hx;
          if (uu <= 0 || uu > 1.6) continue;
          const x0 = px + (hx - 0.5) * 50, vx = (hx < 0.5 ? -1 : 1) * (40 + 90 * hash(i + 5)), y0 = WLB + 8;
          const y = y0 + (-v0 * uu + 350 * uu * uu), x = x0 + vx * uu;
          if (y < y0) { c.fillStyle = P.vaahto; c.beginPath(); c.arc(x, y, 1.1 + 0.9 * hx, 0, 7); c.fill(); }
          else { const r = clamp((uu - 2 * v0 / 700) / 0.7, 0, 1); c.strokeStyle = P.rengas; c.globalAlpha = 0.6 * (1 - r); c.lineWidth = 1.2; c.beginPath(); c.ellipse(x, y0, 2 + 9 * r, (2 + 9 * r) * 0.2, 0, 0, 7); c.stroke(); c.globalAlpha = 1; }
        }
      }
    }
  });
  // veto: airon lapa vedessä jättää renkaan joka vedolla (cue = veto huipussa), keulavaahto veneen oman nopeuden mukaan
  K.taso(1, (c) => {
    for (const rc of V.rowCues) {
      const u = t - rc; if (u < -0.1 || u > 2.2) continue;
      const wx = boatX(rc, V) + SEAT + 62, e = clamp(u / 2.2, 0, 1), rx = 6 + 34 * Math.pow(e, 0.6);
      c.strokeStyle = P.rengas; c.globalAlpha = 0.75 * (1 - e) * smooth(-0.1, 0.1, u); c.lineWidth = 2; c.beginPath(); c.ellipse(wx, WLB + 10, rx, rx * 0.2, 0, 0, 7); c.stroke(); c.globalAlpha = 1;
      // veden pinnasta lähtevät pienet pisarat airon lavan osumakohdasta (veto huipussa): kaari painovoimalla (g = 700), putoavat veteen pieniksi renkaiksi; vain 1-2 px, lentävät poispäin vartalosta
      for (let i = 0; i < 7; i++) {
        const hx = hash(i * 1.7 + rc), uu = u - 0.025 * i, v0 = 110 + 90 * hx, vx = 35 + 85 * hash(i * 3.1 + rc), y0 = WLB + 10;
        if (uu <= 0 || uu > 1.4) continue;
        const x = wx + vx * uu, y = y0 + (-v0 * uu + 350 * uu * uu);
        if (y < y0) { c.fillStyle = P.vaahto; c.beginPath(); c.arc(x, y, 1 + 0.8 * hx, 0, 7); c.fill(); }
        else { const r = clamp((uu - 2 * v0 / 700) / 0.6, 0, 1); c.strokeStyle = P.rengas; c.globalAlpha = 0.6 * (1 - r); c.lineWidth = 1.2; c.beginPath(); c.ellipse(x, y0, 2 + 8 * r, (2 + 8 * r) * 0.2, 0, 0, 7); c.stroke(); c.globalAlpha = 1; }
      }
    }
    const sp = -(boatX(t + 0.05, V) - boatX(t - 0.05, V)) / 0.1, a = clamp(sp / 55, 0, 1);   // + = keula (vasen pää) edellä
    if (a > 0.02) for (let k = 0; k < 4; k++) { c.globalAlpha = a * (0.85 - 0.18 * k); c.fillStyle = P.vaahto; c.beginPath(); c.ellipse(bx - L * 0.44 + 6 + k * 15, yB + 3, 11 * a * (1 - 0.12 * k) + 2, 2.4, 0, 0, 7); c.fill(); }
    c.globalAlpha = 1;
  });
  // vene kivellä: raapimisen sora (013): pienet kovat jyvät lentävät kivistä ja putoavat (ei savua)
  K.taso(1, (c) => {
    const u = t - V.a13;
    if (u > 0 && u < 2.0) for (let i = 0; i < 14; i++) {
      const hx = hash(i * 1.3 + 4), uu = u - 0.03 * i; if (uu <= 0) continue;
      const b = ball(uu, { x0: bx + L * 0.46 + 4 * i * hx, y0: WLB - 2, vx: 30 + 70 * hx, vy: -70 - 90 * hash(i + 2), maa: WLB + 18, w: 0, tau: 0.1 });
      c.globalAlpha = 1 - smooth(1.2, 2.0, u); c.fillStyle = i % 2 ? P.kiviT : P.kiviV; c.beginPath(); c.arc(b.x, b.y, 1.4 + 1.6 * hash(i * 3), 0, 7); c.fill(); c.globalAlpha = 1;
    }
  });
  // airon palat maassa (hiljainen): ryhmä 0 = kädessä kannetut tyngät (putoavat kädestä tDrop, 0,55 s, painovoima), ryhmä 1 = k15:ssä lasketut palat
  K.taso(1, (c) => {
    const ryh = [V.tDrop, V.k15];
    const lenT = 0.55 * Lo;
    let alku = null;
    ryh.forEach((tc, g) => {
      const u = t - tc; if (u <= 0) return;
      const e = 1 - Math.pow(1 - Math.min(1, u / 0.9), 3);
      for (let k = 0; k < 2; k++) {
        const len = g ? (2.6 * H * (k ? 0.92 : 1)) : lenT, yG = YK + 5 + (g * 2 + k) * 6.5, xG = XL - 1.1 * H - len - k * 6, rotG = -0.03 * (k ? -1 : 1) + g * 0.02;
        let cx = xG + len / 2, cy = yG - (g ? 15 * (1 - e) : 0), ca = rotG;
        if (!g && u < V.TD) {   // putoaminen kädestä: painovoima (ease-in), kulma kääntyy vaakaan
          if (!alku) alku = kasiT(V.tDrop);
          const hd = k ? alku.T : alku.E, al = k ? 0.66 : 0.96, dC = [alku.fw * Math.cos(al), Math.sin(al)];
          const f2 = Math.pow(u / V.TD, 2);
          const sx0 = hd[0] + dC[0] * lenT / 2, sy0 = hd[1] + dC[1] * lenT / 2;
          let a0 = Math.atan2(dC[1], dC[0]); if (Math.abs(a0) > Math.PI / 2) a0 -= Math.sign(a0) * Math.PI;
          cx = lerp(sx0, cx, f2); cy = lerp(sy0, cy, f2); ca = lerp(a0, rotG, f2);
        }
        c.save(); c.translate(cx, cy); c.rotate(ca);
        c.fillStyle = 'rgba(30,24,16,0.35)'; c.fillRect(-len / 2 + 2, 5, len, 3);
        c.fillStyle = P.airoV; c.fillRect(-len / 2, -2.8, len, 6); c.fillStyle = P.airo; c.fillRect(-len / 2, -2.8, len, 3.2);
        if (g) { c.beginPath(); c.moveTo(len / 2 - 4, -3); c.lineTo(len / 2 + 34, -9); c.lineTo(len / 2 + 34, 9); c.lineTo(len / 2 - 4, 4); c.closePath(); c.fillStyle = P.airo; c.fill(); }
        c.fillStyle = P.halko; c.fillRect(g ? -len / 2 : len / 2 - 3, -2.8, 3, 6);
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

const kortti = teeKortti({
  id: 'k06', otsikko: 'Saunapuut · elokuu', paletti: P,
  valo: { kohti: [0.88, -0.42], vari: '#FFE9B0', varjo: '#23403F', heitto: [-0.45, 0.2], reuna: 0.5, savy: 0.14 },
  horisontti: HOR, vesiraja: VR, valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
