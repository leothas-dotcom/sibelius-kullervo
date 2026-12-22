// keho.js - Kullervon kokovartalorigi (maalattu tyyli kuten hahmo.js v1d: litteä pohjaväri + YKSI varjopinta kovalla
// rajalla + ohut tumma ääriviiva). Canvas2D, ei riippuvuuksia, ei satunnaisuutta: sama asento = sama kuva.
// Pää piirretään hahmo.js:n piirraKasvot-funktiolla (oletustyyli), jotta pää on sama hahmo; hahmo.js:ää ei muuteta.
//
// Rajapinta:
//   piirraKeho(ctx, {x, y, korkeus, asento, suunta(-1|1), tuuli(-1..1), siluetti(väri), maa(bool), alhaalta(0..0.6), luut(bool),
//     asu('moderni' oletus | 'kalevala'), talvi(0..1), reppu(false = ei reppua)}) -> luuranko k; k.suuKuva = suun kohta kankaalla (px)
//     x, y = maan taso jalkojen kohdalla (px), korkeus = seisovan hahmon korkeus (px) = 7,5 pään mittaa.
//     alhaalta = kameran alakulma (lähellä maata oleva on suurempi, pää pienempi).
//   ASENNOT (nimetty kirjasto niveldataa), sekoitaAsento(a, b, k) (pehmeä väliasento), kavely(v) (v 0..1 = kaksi askelta).
//
// Asentoavaruus: yksikkö = pään mitta H, x eteenpäin (katseen suuntaan), y ylös, origo maassa. Kulmat asteina.
// Luuranko nivelkulmina: lantio (lx, ly, lk), selkä kahdella nivelellä (s1, s2; + = eteen), kaula, pää (paa; + = alas,
// kallistus = pään sivukallistus kuvatasossa), olkapäät (olat 0..1 = koholla, olatE/olatT = lähi-/kaukoolan lisä,
// olkaEteen = hartioiden työntö eteen), kädet
// [olka, kyynär, ranne] (olka: 0 = suoraan alas, + = eteen; kyynär/ranne: + = koukistus) tai IK-kohde ikE/ikT = [x, y,
// kämmenen kulma, paino], kämmenen muoto kE/kT (0 riippuva, 1 nyrkki, 2 tarttuu, 3 kämmen ylös, 4 auki, 5 lattea), jalat
// [nilkka x, nilkka y, jalkaterän kulma (+ = kärki alas)]. Reisi ja sääri: analyyttinen IK lantiosta nilkkaan (polvi eteen);
// jos jalka ei ulotu, lantio laskee, joten jalat pysyvät maassa.
// Muuntimet minkä tahansa asennon päälle (0..1, teemakirjan pääteema): painuu (1a: pää ja hartiat painuvat),
// avautuu (1b: leuka ja katse nousevat, rinta aukeaa), pienenee (1c: katse laskee, hän käpertyy pieneksi).
// Raaja on yksi muoto (olkavarsi + kyynärvarsi + kämmen, reisi + sääri), jonka ääriviiva kulkee nivelen yli;
// vaatteet (hiha, housut) ovat värialueita raajan sisällä, eivät erillisiä paloja.
import { piirraKasvot, VARIT, ILMEET, ILMEOLETUS } from './hahmo.js';

const PI = Math.PI, D = PI / 180;
const { sin, cos, hypot, sqrt, min, max, abs, acos, pow, log } = Math;
const clamp = (x, a, b) => (x < a ? a : x > b ? b : x);
const lerp = (a, b, k) => a + (b - a) * k;
const add = (a, b) => [a[0] + b[0], a[1] + b[1]];
const sub = (a, b) => [a[0] - b[0], a[1] - b[1]];
const mul = (a, s) => [a[0] * s, a[1] * s];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1];
const len = (a) => hypot(a[0], a[1]);
const nrm = (a) => { const l = len(a) || 1; return [a[0] / l, a[1] / l]; };
const rot = (a, t) => { const c = cos(t), s = sin(t); return [a[0] * c - a[1] * s, a[0] * s + a[1] * c]; };
const perp = (a) => [-a[1], a[0]];
const lerp2 = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];
const dirA = (deg) => [sin(deg * D), -cos(deg * D)];   // kulma suoraan alhaalta, + eteen
const dirV = (deg) => [sin(deg * D), cos(deg * D)];    // kulma pystystä, + eteen

// ---------------- värit (iho, tukka ja viiva hahmo.js:stä) ----------------
export const KEHOVARIT = {
  iho: VARIT.ihoValo, ihoV: VARIT.ihoVarjo,
  tukka: VARIT.tukka, tukkaV: VARIT.tukkaVarjo,
  paita: '#E4DAC1', paitaV: '#B9A782',
  housu: '#807C73', housuV: '#5C5953',
  sukka: '#33467F', sukkaV: '#222D57', sukkaRaita: '#6475AE',
  kenka: '#4E3727', kenkaV: '#2F2118',
  vyo: '#3D2C1F', vyoV: '#261A12',
  torvi: '#C29862', torviV: '#8A673C', torviRaita: '#6E5030',
  puu: '#8D7254', puuV: '#62503B',
  mattas: '#9C9870', mattasV: '#75724F',
  veitsi: '#A7A8A2', veitsiV: '#6F716C',
  varjoMaa: '#D9CEB4',
  viiva: VARIT.viiva, tausta: VARIT.tausta,
  // moderni asu (oletus, k6): yönsininen anorakki, luunvalkea villapaita, tummanharmaat housut, nahkaiset vaelluskengät,
  // okra kangasreppu, harmaa villahuivi (talvi). Ei punaista.
  takki: '#24405F', takkiV: '#172A3F', takkiValo: '#3A5F86',
  villa: '#E6DECB', villaV: '#BDB29A',
  housuM: '#3D3F43', housuMV: '#28292C',
  saapas: '#6E4B30', saapasV: '#4A3120', pohja: '#2B2420',
  reppu: '#BC8F53', reppuV: '#8E6A3A', hihna: '#5E4B33', hihnaV: '#45372A',
  huivi: '#8E8C88', huiviV: '#6B6966',
  // k7: polkupyörä (sammalenvihreä teräsrunko), renkaat, teräsosat, postikortti
  pyora: '#4D6B5E', pyoraV: '#344A41', rengas: '#2C2825', rengasV: '#1E1B19', teras: '#A9AAA4', terasV: '#73756F',
  kortti: '#F4F0E6', korttiV: '#D6CFBF',
};
const KV = KEHOVARIT;

// ---------------- mitat (pään mittoina) ----------------
const REIS = 1.85, SAARI = 1.82, NILKKA = 0.28;
const SELKA1 = 0.85, SELKA2 = 1.17, KAULA = 0.27;
const OLKA = 1.1, KYYNAR = 0.9, OLKA0 = OLKA, KYYNAR0 = KYYNAR;   // k5: ranne lonkan tasolla, sormenpäät reiden puolivälissä (ennen 1.3 + 1.08)
const KS = 0.85;                   // kämmenen mittakaava (k5: 15 % pienempi)
const TORVI = 2.2;
const KANTA = [-0.24, -0.28], PAKIA = [0.55, -0.28];

// ---------------- jalkaterän apurit asentojen kirjoittamiseen ----------------
const tasa = (x) => [x, NILKKA, 0];                                              // jalka maassa, nilkka x:ssä
const kanta = (x, kulma) => { const p = rot(KANTA, -kulma * D); return [x - p[0], -p[1], kulma]; };  // kantapää maassa x:ssä
const paka = (x, kulma) => { const p = rot(PAKIA, -kulma * D); return [x - p[0], -p[1], kulma]; };   // päkiä maassa x:ssä
const ilma = (x, y, kulma) => [x, y, kulma];

// ---------------- asennot ----------------
const OLETUS = {
  lx: 0, ly: 4.05, lk: 0, s1: 0, s2: 0, kaula: 6, paa: 0, kallistus: 0, olat: 0, olkaEteen: 0, kaanto: 0.62, ilme: 'lepo',
  vE: [0, 8, 0], vT: [0, 8, 0], kE: 0.35, kT: 0.35, jE: tasa(0.15), jT: tasa(-0.15), ikE: [0, 0, 0, 0], ikT: [0, 0, 0, 0],
  kPeiliE: 0, kPeiliT: 0, kKiertoE: 0, kKiertoT: 0, kpwE: 0, kpwT: 0, kpE: [22, 12, 8, 8], kpT: [22, 12, 8, 8], korttiKierto: 0, korttiVapaa: 0, kynaE: 0, kynaT: 0, kynaMitta: 1, puhelin: 0, puhKulma: 4, puhKierto: 54, puhOte: 0.30, puhValo: 0, puhTaakse: 0,
  torvi: 0, torviKulma: 15, esine: 0, oksa: 0, istuin: 0, istuinLaji: 'mattas', zT: 0, zE: 9, selin: 0,
  paino: 0, nousu: 0, lasku: 0, tuuliEdesta: 0, olatE: 0, olatT: 0,
  lyhE: 0, lyhT: 0, lyhKE: 0, lyhKT: 0, kLyhE: 0, kLyhT: 0, k3E: [0, 0, 0, 0, 0, 0], k3T: [0, 0, 0, 0, 0, 0], kasiErikseenT: 0, korttiKoko: 1,   // k3: käden asento kolmiulotteisena [sormien suunta x,y,z, kämmenen normaali x,y,z] (x eteen kuvassa, y ylös, z katsojaa kohti); pituus = paino 0..1
    // kLyh: kämmen lyhennettynä (sormet osoittavat katsojaa kohti tai poispäin)
    // lyhennys 0..0.85: olkavarsi (lyh) tai kyynärvarsi (lyhK) osoittaa katsojaa kohti tai poispäin ja näkyy lyhyempänä (kyynärpää sivulla: lippa, käsi korvalla, kädet suulla)
};
const A = (o) => ({ ...OLETUS, ...o });
export const ASENNOT = {
  // 1 lepo: kontraposto. Paino takajalalla (suora, lantion alla), etujalka rento polvi edessä ja kantapää koholla,
  // lantio eteen ja rintakehä taakse (loiva S), kädet rennosti vartalon vieressä, pää hieman eteen
  seisoo: A({ lx: -0.1, ly: 4.05, lk: -5, s1: -9, s2: 7, kaula: 12, paa: 6, olkaEteen: 0.1, ilme: 'lepo', kaanto: 0.6,
    vE: [3, 16, 8], vT: [-4, 14, 6], kE: 0, kT: 0, jE: paka(0.5, 24), jT: tasa(-0.1) }),
  // 2 kävely, neljä avainta (lähijalka edessä); toinen askel peilataan kavely():ssä
  kavely_kontakti: A({ ly: 4.05, s1: 2, s2: 5, kaula: 6, paa: -2, ilme: 'lepo',
    vE: [-28, 16, 6], vT: [26, 24, 0], kE: 0.3, kT: 0.3, jE: kanta(1.2, -22), jT: paka(-1.0, 34) }),
  kavely_alas: A({ ly: 3.74, s1: 4, s2: 7, kaula: 8, paa: 0, ilme: 'lepo',
    vE: [-20, 14, 4], vT: [18, 22, 0], kE: 0.3, kT: 0.3, jE: tasa(0.55), jT: ilma(-1.02, 0.86, 52) }),
  kavely_ohitus: A({ ly: 3.98, s1: 2, s2: 4, kaula: 6, paa: -2, ilme: 'lepo',
    vE: [-2, 12, 2], vT: [2, 16, 0], kE: 0.3, kT: 0.3, jE: tasa(0.02), jT: ilma(0.02, 0.86, 22) }),
  kavely_ylos: A({ ly: 4.1, s1: 1, s2: 3, kaula: 6, paa: -3, ilme: 'lepo',
    vE: [18, 22, 0], vT: [-18, 12, 4], kE: 0.3, kT: 0.3, jE: paka(-0.3, 24), jT: ilma(1.0, 0.56, -10) }),
  // 3 soittaa torvea kävellessä: rinta auki, leuka ylhäällä, vapaa käsi heilahtaa taakse avoimena
  torvi: A({ ly: 4.05, s1: -3, s2: -10, kaula: -4, paa: -10, ilme: 'paatos', kaanto: 0.7,
    vE: [-34, 22, 14], kE: 4, vT: [30, 90, 0], kT: 2, jE: kanta(1.05, -16), jT: paka(-0.95, 28),
    torvi: 1, torviKulma: 16, zT: 8 }),
  // 4 istuu mättäällä kumarassa, kyynärvarret polvilla, pää painuksissa
  mattas: A({ istuin: 1.55, lx: -0.45, ly: 1.85, s1: 26, s2: 48, kaula: 62, paa: 38, olat: 0.15, ilme: 'suru', kaanto: 0.55,
    vE: [22, 22, -36], vT: [18, 30, -40], kE: 0, kT: 0, jE: tasa(1.0), jT: tasa(0.72), zT: 1 }),
  // 5 istuu ja katsoo käsissään pientä esinettä (isän veitsi)
  esine: A({ istuin: 1.55, lx: -0.45, ly: 1.85, s1: 14, s2: 22, kaula: 30, paa: 34, olat: 0.05, ilme: 'orpo', kaanto: 0.6,
    vE: [30, 78, 4], vT: [12, 94, 0], ikT: [0.95, 2.35, 62, 1], kE: 3, kT: 0, jE: tasa(1.05), jT: tasa(0.55), esine: 1, zT: 1 }),   // kaukokäsi tukee esinettä lähikäden vieressä (ei ojossa tyhjänä)
  // 6 vastatuuleen, uhma: jalat haralla, nyrkit alhaalla, vartalo etukenossa
  uhma: A({ ly: 3.75, s1: 12, s2: 15, kaula: 22, paa: 10, olat: 0.25, ilme: 'uhma', kaanto: 0.66,
    vE: [-16, 12, 0], vT: [-6, 10, 0], kE: 1, kT: 1, jE: tasa(1.25), jT: paka(-1.45, 14) }),
  // 9 polvistuu, avoin kämmen maahan
  // (k6: syvempi kumarrus, jotta kaukokämmen yltää maahan etusäären eteen; lähikäsi lepää etupolvella)
  polvi: A({ lx: -0.15, ly: 1.95, s1: 38, s2: 82, kaula: 80, paa: 68, olat: 0.1, ilme: 'suru', kaanto: 0.58,
    ikE: [1.4, 2.2, 70, 1], ikT: [1.62, 0.36, 58, 1], kE: 0, kT: 4.6, jE: tasa(1.05), jT: ilma(-1.55, 0.55, 72), zT: 1 }),
  // 10 seisoo selin 3/4, katsoo kauas: paino takajalalla, kädet rennosti
  selin: A({ selin: 1, lx: -0.05, ly: 4.05, lk: 3, s1: -4, s2: 3, kaula: 0, paa: -8, olat: 0, ilme: 'tyhja',
    vE: [-2, 12, 4], vT: [4, 12, 4], kE: 0, kT: 0, jE: paka(0.45, 16), jT: tasa(-0.12) }),

  // --- teemakirjan uudet asennot ---
  // Pääteema: sankari pystyssä tuulessa, 3/4 sivusta. Ryhti: selkä suora, rinta hieman edessä (kevyt etukeno tuuleen),
  // pää pystyssä; paino molemmilla jaloilla, jalat lantion levyisesti, lähijalka puoli askelta edessä. Kädet rennot mutta
  // elävät: kyynärpäät hieman koukussa, lähikäsi löyhästi nyrkissä. Tuuli edestä (tuuliEdesta: tuuli 0..1 puhaltaa taakse).
  // Eleet muuntimina 0..1: paino (1a), nousu (1b), lasku (1c).
  tuulessa: A({ lx: 0.03, ly: 4.0, lk: -3, s1: 5, s2: -1, kaula: 3, paa: -4, olat: 0.05, olkaEteen: -0.05, ilme: 'lepo', kaanto: 0.62,
    vE: [-6, 22, 6], vT: [2, 16, 4], kE: 0.75, kT: 0.15, jE: tasa(0.42), jT: tasa(-0.38), tuuliEdesta: 1, helmaTuuli: 1.7 }),
  // (vanha luonnos k1:stä, korvattu tuulessa-asennolla)
  pystytuuli: A({ ly: 4.05, lk: -2, s1: -4, s2: -6, kaula: 0, paa: -8, olkaEteen: -0.04, ilme: 'paatos', kaanto: 0.64,
    vE: [-10, 12, 6], vT: [6, 14, 4], kE: 0.4, kT: 0.4, jE: paka(0.62, 10), jT: tasa(-0.32) }),
  // B sivuteema: istuu yksin ja laulaa itsekseen, kädet polvilla, pää hieman kallellaan
  laulaa: A({ istuin: 1.55, lx: -0.45, ly: 1.85, s1: 6, s2: 10, kaula: 14, paa: 12, kallistus: 9, olat: 0.05, kaanto: 0.6,
    ilme: { ...ILMEET.lepo, luomiAukko: 0.3, suuAukko: 0.2, suuLeveys: -0.3, kulmaSisa: 0.35, katseY: 0.3 },
    ikE: [0.6, 2.5, 62, 1], ikT: [0.95, 2.35, 62, 1], kE: 0, kT: 0, jE: tasa(1.0), jT: tasa(0.72), zT: 1 }),
  // istuu penkillä sivukuvassa (laituri): sama kuin laulaa, mutta lähikäsi lepää reiden keskellä. Polven päällä se sulautui polvella lepäävän kaukokäden sormiin (raati 5: sorminippu)
  penkilla: A({ istuin: 1.55, lx: -0.45, ly: 1.85, s1: 6, s2: 10, kaula: 14, paa: 12, kallistus: 9, olat: 0.05, kaanto: 0.6,
    ilme: { ...ILMEET.lepo, luomiAukko: 0.3, suuAukko: 0.2, suuLeveys: -0.3, kulmaSisa: 0.35, katseY: 0.3 },
    ikE: [0.20, 2.52, 62, 1], ikT: [0.95, 2.35, 62, 1], kE: 0, kT: 0, jE: tasa(1.0), jT: tasa(0.72), zT: 1 }),
  // C sivuteeman jatko: kädet tarttuvat edessä olevaan oksaan ja puristavat
  tarttuu: A({ ly: 3.9, s1: 8, s2: 16, kaula: 18, paa: 14, olat: 0.45, olkaEteen: 0.08, ilme: 'raivo', kaanto: 0.66,
    ikE: [0.5, 4.62, 112, 1], ikT: [1.02, 4.98, 112, 1], kE: 2, kT: 2, oksa: 1, zT: 8, jE: tasa(0.75), jT: paka(-0.75, 12) }),
  // D päätösryhmä: seisoo leveästi ja täyttää kuvan (ylpeys), lähinyrkki lantiolla, rinta ulos (piirrä alhaalta > 0)
  leveasti: A({ ly: 4.0, s1: -5, s2: -9, kaula: -2, paa: -9, olkaEteen: -0.06, ilme: 'paatos', kaanto: 0.6,
    vE: [-42, 118, -24], vT: [8, 14, 0], kE: 1, kT: 1, jE: tasa(1.15), jT: tasa(-1.1) }),
  // E kooda: painuu maahan, kolme vaihetta
  polvillaan: A({ lx: -0.15, ly: 2.15, s1: 4, s2: 10, kaula: 14, paa: 16, olat: 0, ilme: 'tyhja', kaanto: 0.58,
    vE: [4, 10, 4], vT: [2, 12, 4], jE: ilma(-1.55, 0.8, 70), jT: ilma(-1.7, 0.8, 72) }),   // k7: nilkka 0,5 -> 0,8, kengänkärki ei uppoa maahan
  kantapailla: A({ lx: -1.5, ly: 0.98, s1: 10, s2: 18, kaula: 26, paa: 28, olat: 0.1, ilme: 'suru', kaanto: 0.56,
    ikE: [0.15, 1.1, 92, 1], ikT: [0.5, 1.1, 92, 1], kE: 0.4, kT: 0.4, kPeiliE: 0.295, kPeiliT: 0.705, jE: ilma(-1.38, 0.2, 180), jT: ilma(-1.5, 0.2, 180), zT: 1 }),
  kumartuu: A({ lx: -1.4, ly: 1.02, s1: 62, s2: 100, kaula: 112, paa: 130, olat: 0.3, ilme: 'suru', kaanto: 0.5,
    ikE: [0.8, 0.12, 92, 1], ikT: [1.5, 0.12, 92, 1], lyhE: 0.45, lyhKE: 0.35, lyhT: 0.3, lyhKT: 0.25, kE: 5, kT: 5, kPeiliE: 0.295, kPeiliT: 0.705, jE: ilma(-1.32, 0.2, 180), jT: ilma(-1.45, 0.2, 180), zT: 1 }),
};
ASENNOT.kavely = ASENNOT.kavely_kontakti;

// Käsivarren sekoitus nivelkulmissa: kun toisessa asennossa käsi on IK-ohjattu (ikE/ikT paino > 0) ja kohde muuttuu tai paino vaihtuu, ranteen paikkaa ei liu'uteta
// suoraa viivaa (kyynärpää hyppäisi ja käsi kulkisi rungon läpi). Sen sijaan molempien päiden käsi muutetaan olka-, kyynär- ja rannekulmiksi (FK) ja kulmat sekoitetaan
// kaarena: kyynärpää koukistuu ensin (käsi nousee vartalon läheltä, ei suorana), olka seuraa, ranne viimeisenä. Muuten (ei IK:ta tai sama kiinteä kohde) sekoitus on entinen.
const kulmaLoppu = (x) => { let y = ((x % 360) + 540) % 360 - 180; return y; };
const lerpKulma = (a0, a1, f) => a0 + kulmaLoppu(a1 - a0) * f;
const kasiKulmat = (kk) => { const a1 = kulmaA(sub(kk.E, kk.S)), a2 = kulmaA(sub(kk.W, kk.E)), a3 = kulmaA(kk.hx); return [a1, max(0, kulmaLoppu(a2 - a1)), kulmaLoppu(a3 - a2)]; };
const KAARI_VIIVE = [[0.05, 1], [0, 0.65], [0.25, 1]];   // olka, kyynär, ranne: alku- ja loppuosuus sekoituksesta (kyynärpää koukistuu ensin: käsi kulkee kaaressa vartalon läheltä, ranne seuraa)
function sekoitaKasiIK(a, b, k, o) {
  for (const s of ['E', 'T']) {
    const ia = a['ik' + s] || [0, 0, 0, 0], ib = b['ik' + s] || [0, 0, 0, 0];
    const wa = ia[3] || 0, wb = ib[3] || 0;
    if (!(wa > 0 || wb > 0)) continue;
    if (wa >= 1 && wb >= 1 && hypot(ia[0] - ib[0], ia[1] - ib[1]) < 0.02 && abs(kulmaLoppu(ia[2] - ib[2])) < 2) continue;   // sama kiinteä kohde: entinen sekoitus
    const ka = luuranko({ ...OLETUS, ...a }), kb = luuranko({ ...OLETUS, ...b });
    const va = kasiKulmat(s === 'E' ? ka.kE : ka.kT), vb = kasiKulmat(s === 'E' ? kb.kE : kb.kT);
    const f = KAARI_VIIVE.map(([x0, x1]) => { const u = clamp((k - x0) / (x1 - x0), 0, 1); return u * u * (3 - 2 * u); });
    // pehmeä jakso: k:n lineaarinen osuus mukaan, jotta sekoitus pysyy jatkuvana kun kohtaus käyttää omaa pehmennystään
    const ff = f.map((x) => lerp(k, x, 0.85));
    // Kun olkavarsi kääntyy paljon (käsi nousee päähän tai laskee sieltä), kyynärpää koukistuu matkalla lisää: käsi kulkee vartalon läheltä, ei suorana ojennettuna (sääntö 19b f).
    const dOlka = abs(kulmaLoppu(vb[0] - va[0])), taitto = clamp((dOlka - 40) * 0.9, 0, 85) * Math.sin(PI * k);
    o['v' + s] = [lerpKulma(va[0], vb[0], ff[0]), min(lerp(va[1], vb[1], ff[1]) + taitto, max(150, va[1], vb[1])), lerpKulma(va[2], vb[2], ff[2])];
    o['ik' + s] = [0, 0, 0, 0];
  }
}
export function sekoitaAsento(a, b, k) {
  const o = {};
  for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) {
    let va = a[key] ?? OLETUS[key], vb = b[key] ?? OLETUS[key];
    if (key === 'kmE' || key === 'kmT') { const pu = key[2]; va = kmKelpaa(a, pu) || muotoPainot(a['k' + pu] ?? OLETUS['k' + pu] ?? 0); vb = kmKelpaa(b, pu) || muotoPainot(b['k' + pu] ?? OLETUS['k' + pu] ?? 0); }
    if (typeof va === 'number' && typeof vb === 'number') o[key] = va + (vb - va) * k;
    else if (Array.isArray(va) && Array.isArray(vb)) o[key] = va.map((x, i) => x + (vb[i] - x) * k);
    else o[key] = k < 0.5 ? va : vb;
  }
  if (k > 0 && k < 1 && !o.__eiIK) sekoitaKasiIK(a, b, k, o);
  return o;
}
const peilaa = (a) => ({ ...a, jE: a.jT, jT: a.jE, vE: a.vT, vT: a.vE, kE: a.kT, kT: a.kE });
const KAVELY = ['kavely_kontakti', 'kavely_alas', 'kavely_ohitus', 'kavely_ylos'];
// v 0..1 = koko kävelysykli (kaksi askelta); avaimet 1/8 välein, välit sekoitaAsento:lla
export function kavely(v) {
  const w = (((v % 1) + 1) % 1) * 8, i = Math.floor(w), f = w - i;
  const key = (j) => { const jj = j % 8; const a = ASENNOT[KAVELY[jj % 4]]; return jj < 4 ? a : peilaa(a); };
  return sekoitaAsento(key(i), key(i + 1), f);
}
// ---------------- eleet (pääteema) minkä tahansa asennon päälle, 0..1, sekoitettavissa ----------------
// paino (1a, taakka): pää ja hartiat painuvat eteen-alas, yläselkä pyöristyy, kädet jännittyvät nyrkkiin; jalat ja
//   lantio pysyvät paikallaan. nousu (1b, sankarin hetki): leuka ja katse ylös, rinta auki, hartiat taakse, paino
//   päkiöille (kantapäät irti), kädet avautuvat irti vartalosta (3/4-kuvassa lähikäsi taakse, kaukokäsi eteen).
//   lasku (1c, luopuminen): lähiolka valahtaa, etupolvi antaa periksi (kanta irti), lantio taakse-alas, pää riippuu ja
//   kääntyy sivulle alas, kädet roikkuvat velttoina suorina. 1a ja 1c eroavat siluettina: 1a = eteen painunut yläselkä
//   suorilla jaloilla, 1c = notkahtanut polvi ja olka, pää alhaalla kääntyneenä.
const sekoitaIlme = (a0, b0, k) => { const o = {}; for (const key of Object.keys(ILMEOLETUS)) o[key] = lerp(a0[key] ?? ILMEOLETUS[key], b0[key] ?? ILMEOLETUS[key], k); return o; };
const ELE_ILME = {
  paino: sekoitaIlme(ILMEET.suru, ILMEET.paatos, 0.4),    // surua ja sitkeyttä: kulmat kurtussa, silmät alhaalla, suu kiinni
  nousu: sekoitaIlme(ILMEET.paatos, ILMEET.uhma, 0.35),   // päättäväisyys ja uhma
  lasku: sekoitaIlme(ILMEET.tyhja, ILMEET.orpo, 0.5),     // tyhjä, katse alas ja sivuun
};
function kantaIrti(j, kulma) {   // jalka maassa -> päkiälle (päkiä pysyy paikallaan)
  if (j[1] > 0.6) return j;
  const fx = rot([1, 0], -j[2] * D), fy = perp(fx);
  const pak = add([j[0], j[1]], add(mul(fx, PAKIA[0]), mul(fy, PAKIA[1])));
  return paka(pak[0], max(j[2], kulma));
}
function muunna(a) {
  const p = clamp(a.paino || a.painuu || 0, 0, 1), q = clamp(a.nousu || a.avautuu || 0, 0, 1), r = clamp(a.lasku || a.pienenee || 0, 0, 1);
  if (!p && !q && !r) return a;
  const b = { ...a, vE: a.vE.slice(), vT: a.vT.slice() };
  b.s1 += 3 * p + 1 * q - 3 * r;
  b.s2 += 16 * p - 9 * q + 9 * r;
  b.kaula += 20 * p - 8 * q + 6 * r;
  b.paa += 30 * p - 22 * q + 40 * r;
  b.kallistus += 12 * r;
  b.kaanto -= 0.22 * r;                                   // 1c: katse kääntyy sivulle (kohti katsojaa) ja alas
  b.olkaEteen += 0.1 * p - 0.1 * q + 0.04 * r;
  b.olat += -0.2 * p - 0.04 * q - 0.1 * r;
  b.olatE += -1.0 * r;                                    // 1c: lähiolka valahtaa
  b.lx += 0.16 * q - 0.16 * r;
  b.ly += 0.06 * q - 0.1 * r;
  b.vE[0] += 2 * p - 12 * q; b.vT[0] += -2 * p + 7 * q;   // 1b: kädet irti vartalosta (kulma on pystystä, + eteen)
  b.vE[1] += -12 * p - 10 * q; b.vT[1] += -10 * p - 6 * q;   // 1a: kädet riippuvat raskaina suoremmiksi
  b.vE[0] = lerp(b.vE[0], -2, r); b.vT[0] = lerp(b.vT[0], 3, r);   // 1c: veltot, suorat
  b.vE[1] = lerp(b.vE[1], 3, r); b.vT[1] = lerp(b.vT[1], 3, r);
  b.vE[2] = lerp(b.vE[2], 2, r); b.vT[2] = lerp(b.vT[2], 2, r);
  b.kE = lerp(lerp(lerp(b.kE, 1, p * 0.85), 0, q), 0, r); b.kT = lerp(lerp(lerp(b.kT, 1, p * 0.85), 0, q), 0, r);
  if (q > 0) { b.jE = sekoitaAsento({ j: b.jE }, { j: kantaIrti(b.jE, 16) }, q).j; b.jT = sekoitaAsento({ j: b.jT }, { j: kantaIrti(b.jT, 9) }, q).j; }
  if (r > 0) b.jE = sekoitaAsento({ j: b.jE }, { j: kantaIrti(b.jE, 18) }, r).j;   // 1c: etupolvi antaa periksi
  let il = typeof a.ilme === 'string' ? ILMEET[a.ilme] : a.ilme;
  il = sekoitaIlme(il, ELE_ILME.paino, p); il = sekoitaIlme(il, ELE_ILME.nousu, q); il = sekoitaIlme(il, ELE_ILME.lasku, r);
  b.ilme = il;
  return b;
}
// viive: kanavan f(t) syy-seuraus-tasoitus aikavakiolla tau (s); puhdas aikafunktio (integroi 5 tau taaksepäin).
// Tuulessa tukka ja helma saavat saman tuulikanavan eri viiveellä: tuuliTukka = viive(f, t, TUULIVIIVE.tukka) jne.
export const TUULIVIIVE = { tukka: 0.2, helma: 0.55 };
export function viive(f, t, tau, dt = 1 / 60) {
  if (!(tau > 0)) return f(t);
  let y = f(t - 5 * tau);
  for (let x = t - 5 * tau + dt; x <= t + 1e-9; x += dt) y += (f(x) - y) * min(1, dt / tau);
  return y;
}

// ---------------- toiminta-asennot (k7): puhtaita funktioita, vaihe 0..1 (ei tilaa) -> asento piirraKeho:lle ----------------
// Käyttö: piirraKeho(ctx, {..., asento: TOIMINNOT.kirves(vaihe, {katkennut: 1})}). Ks. visual/KEHO_ASENNOT.md.
const pakaP = (x, y, kulma) => { const p = rot(PAKIA, -kulma * D); return [x - p[0], y - p[1], kulma]; };   // päkiä pisteessä (x, y)
const kulmaA = (v) => Math.atan2(v[0], -v[1]) / D;                                // vektori -> kulma alhaalta (+ eteen)
const pehmea = (x) => { const t = clamp(x, 0, 1); return t * t * (3 - 2 * t); };
const ikOte = (G, hx, w = 1) => { const W = sub(G, add(mul(hx, 0.38 * KS), mul(perp(hx), 0.03 * KS))); return [W[0], W[1], kulmaA(hx), w]; };   // otekohta G -> ranne (kämmen 2)
// ote kahvasta niin, että otekohta pysyy kahvassa myös ranteen taittorajan jälkeen (raja kääntää kättä kyynärvarren mukaan, ja ilman tätä sormet irtoavat kahvasta, kun hartiat
// tulevat lähelle kahvaa). S = olkapää (luuranko().SE tai .ST). Kun raja ei tule vastaan, tulos on sama kuin ikOte(G, hx0).
const ikOteSovita = (S, G, hx0, w = 1) => { let r = ikOte(G, hx0, w); for (let i = 0; i < 5; i++) { const [E2, W2] = ik2(S, [r[0], r[1]], OLKA, KYYNAR, -1), hx = ranneKulma(nrm(sub(W2, E2)), hx0).hx; r = ikOte(G, hx, w); } return r; };
const kyynarSuunta = (S, G, alas = 0.3) => nrm(add(nrm(sub(G, S)), [0, -alas]));

// polkupyörä: yksikkö pään mitta, origo maassa keskiön (poljinakselin) kohdalla; kampi kiertää myötäpäivään (ajo +x)
export const PYORA = { keskio: [0, 1.15], taka: [-1.78, 1.42], etu: [2.64, 1.42], r: 1.42, kampi: 0.7, valitys: 2.6,
  kahvaE: [0.95, 4.72], kahvaT: [1.2, 4.8] };
function poljinKohta(vaihe, puoli) { const th = PI / 2 - 2 * PI * vaihe + (puoli === 'T' ? PI : 0); return add(PYORA.keskio, [PYORA.kampi * cos(th), PYORA.kampi * sin(th)]); }
const nilkkaKulma = (ph) => 13 - 10 * cos(ph - 0.5);   // kärki alas vedossa, vaakaan ylhäällä

// 1 pyöräily (K03): vaihe = poljinkierros (0 = lähipoljin ylhäällä), irti 0..1 = kädet irti tangosta ja levälleen.
export function pyoraily(vaihe = 0, p = {}) {
  const r = pehmea(p.irti ?? 0);
  if (r <= 0 || r >= 1) return pyorailyR(vaihe, r);
  const o = sekoitaAsento(pyorailyR(vaihe, 0), pyorailyR(vaihe, 1), r);   // kädet kahvasta levälleen nivelkulmien kaarena (kyynärpää johtaa), ei ranteen suoraa liukua
  o.ilme = pyorailyR(vaihe, r).ilme;
  return o;
}
function pyorailyR(vaihe, r) {
  const ph = 2 * PI * vaihe;
  const QE = poljinKohta(vaihe, 'E'), QT = poljinKohta(vaihe, 'T');
  const il = sekoitaIlme(ILMEET.lepo, { ...ILMEET.paatos, kulmaKurtistus: 0, kulmaSisa: 0.2, suuKaari: 0.3, katseY: -0.3 }, r);
  const b = A({ lx: -0.9, ly: 4.3, lk: 8, s1: lerp(18, 5, r), s2: lerp(26, 0, r), kaula: lerp(26, -2, r), paa: lerp(8, -16, r),
    olat: 0.08, kaanto: 0.56, ilme: il, kE: lerp(2, 5, r), kT: lerp(2, 5, r), zT: 1.45, pyora: 1, poljin: vaihe,
    jE: pakaP(QE[0], QE[1] + 0.1, nilkkaKulma(ph)), jT: pakaP(QT[0], QT[1] + 0.1, nilkkaKulma(ph + PI)),
    vE: [-104 + 26 * r, 22, 8 + 2 * r], vT: [104 - 42 * r, 18 + 6 * r, 4 - 16 * r], kPeiliE: 0.295 * r, kPeiliT: 0.705 * r });
  const k0 = luuranko(b);
  b.ikE = ikOte(PYORA.kahvaE, kyynarSuunta(k0.SE, PYORA.kahvaE), 1 - r);
  b.ikT = ikOte(PYORA.kahvaT, kyynarSuunta(k0.ST, PYORA.kahvaT), 1 - r);
  return b;
}

// 2 kirves (K06): haara-asento, kirves kahdessa kädessä; vaihe 0 = kirves pään yläpuolella, 1 = isku alhaalla.
// katkennut 1 = kädessä vain varren tynkä. Isku osuu noin kohtaan x 4, y 2 (pään mittoina hahmon origosta).
const KIRVES0 = A({ lx: -0.1, ly: 4.0, lk: -4, s1: -5, s2: -9, kaula: 6, paa: 20, olat: 0.3, ilme: 'uhma', kaanto: 0.6,
  kE: 2, kT: 2, jE: tasa(0.75), jT: paka(-0.7, 10), zT: 1, zE: 9 });
const KIRVES1 = A({ lx: 0.15, ly: 3.55, lk: 6, s1: 30, s2: 38, kaula: 48, paa: 54, olat: 0.1, ilme: 'uhma', kaanto: 0.6,
  kE: 2, kT: 2, jE: tasa(0.75), jT: paka(-0.7, 10), zT: 1, zE: 9 });
export function kirves(vaihe = 0, p = {}) {
  const u = clamp(vaihe, 0, 1), e = pehmea(u);
  const b = sekoitaAsento(KIRVES0, KIRVES1, e);
  b.ilme = sekoitaIlme(ILMEET.uhma, ILMEET.raivo, 0.35 * sin(PI * u));
  const k0 = luuranko(b), Sm = lerp2(k0.SE, k0.ST, 0.5);
  const be = (100 - 155 * u) * D, rr = lerp(1.7, 1.75, e);
  const G = add(Sm, [rr * cos(be), rr * sin(be)]);                       // alempi ote (kaukokäsi, varren pää)
  const al = 192 - 232 * pow(u, 1.35), d = [cos(al * D), sin(al * D)];     // varsi jää jälkeen ja ehtii iskuun (ranteen napsu)
  const G2 = add(G, mul(d, lerp(0.85, 0.32, e)));                          // ylempi ote (lähikäsi) liukuu alas
  b.ikT = ikOte(G, kyynarSuunta(k0.ST, G, 0.1)); b.ikE = ikOte(G2, kyynarSuunta(k0.SE, G2, 0.1));
  b.kirves = 1; b.kirvesKulma = al; b.katkennut = p.katkennut ? 1 : 0;
  return b;
}

// 3 soutu (K06): istuu tuhdolla selkä menosuuntaan, kädet airojen kahvoilla; vaihe 0 = eteen kurottunut (otto),
// 1 = veto loppuun selkä takakenossa. lauta: false = ei piirretä tuhtoa (kohtaus piirtää veneen).
const SOUTU0 = A({ istuin: 1.2, istuinLaji: 'teljo', lx: -0.4, ly: 1.5, lk: 10, s1: 26, s2: 30, kaula: 30, paa: 12, olat: 0.15,
  olkaEteen: 0.1, ilme: 'lepo', kaanto: 0.6, kE: 2, kT: 2, jE: kanta(2.2, -18), jT: kanta(2.0, -18), zT: 1 });
const SOUTU1 = A({ istuin: 1.2, istuinLaji: 'teljo', lx: -0.4, ly: 1.5, lk: -6, s1: -16, s2: -22, kaula: -10, paa: -4, olat: 0.05,
  olkaEteen: -0.05, ilme: 'lepo', kaanto: 0.6, kE: 2, kT: 2, jE: kanta(2.2, -18), jT: kanta(2.0, -18), zT: 1 });
export function soutu(vaihe = 0, p = {}) {
  const e = pehmea(vaihe);
  const b = sekoitaAsento(SOUTU0, SOUTU1, e);
  b.ilme = sekoitaIlme(ILMEET.lepo, ILMEET.paatos, 0.3 + 0.4 * e);
  if (p.lauta === false) b.istuinLaji = 'ei';
  const k0 = luuranko(b);
  const G = add(lerp2([1.95, 2.62], [0.2, 2.66], e), [0, 0.08 * sin(PI * e)]);
  b.ikE = ikOte(G, kyynarSuunta(k0.SE, G, 0.1)); b.ikT = ikOte(add(G, [0.14, 0.06]), kyynarSuunta(k0.ST, add(G, [0.14, 0.06]), 0.1));
  return b;
}

// 4 tasapaino (K10): vaihe 0..1 = kädet nousevat levälleen sivuille; kallistus -1..1 (+ = eteen, koko keho nilkoista),
// yksijalka 0..1 = takajalka (jalka: 'etu' = etujalka) irti lankusta.
export function tasapaino(vaihe = 1, p = {}) {
  const w = pehmea(vaihe), kk = clamp(p.kallistus ?? 0, -1, 1), y1 = pehmea(p.yksijalka ?? 0), etu = p.jalka === 'etu';
  const il = { ...sekoitaIlme(ILMEET.lepo, ILMEET.paatos, 0.55), katseY: 0.55, luomiAukko: 0.6 };
  const b = A({ lx: 0.3 * kk + (etu ? -0.22 : 0.22) * y1, ly: 3.95 - 0.08 * y1, lk: 4 * kk, s1: 4 + 10 * kk, s2: 3 + 14 * kk,
    kaula: 10 + 8 * kk, paa: 18 + 4 * kk, kallistus: -6 * kk, olat: 0.22 * w, ilme: il, kaanto: 0.6,
    vE: [lerp(3, LEVALLE.E[0] - 8 * kk, w), lerp(14, LEVALLE.E[1], w), lerp(6, LEVALLE.E[2], w)], vT: [lerp(-4, LEVALLE.T[0] - 8 * kk, w), lerp(12, LEVALLE.T[1], w), lerp(4, LEVALLE.T[2], w)],
    kE: lerp(0, 5, w), kT: lerp(0, 5, w), kPeiliE: 0.295 * w, kPeiliT: 0.705 * w, jE: tasa(0.55), jT: tasa(-0.5) });
  if (y1 > 0) {
    if (etu) b.jE = sekoitaAsento({ j: b.jE }, { j: ilma(1.05, 1.0, 6) }, y1).j;
    else b.jT = sekoitaAsento({ j: b.jT }, { j: ilma(-1.15, 1.25, 42) }, y1).j;
  }
  return b;
}

// 5 kämmen (K13): seisoo, lähikäsi ojentuu eteen kämmen ylöspäin, katse kämmenessä; vaihe 0 = käsi sivulla, 1 = ojennettu.
function kammenAsento(vaihe = 1) {
  const e = pehmea(vaihe);
  const b = A({ ...ASENNOT.seisoo, s1: -6, s2: lerp(7, 12, e), kaula: lerp(12, 20, e), paa: lerp(6, 36, e), olat: 0.05, kE: lerp(0, 3, e),
    ilme: { ...ILMEET.lepo, luomiAukko: lerp(0.5, 0.36, e), katseY: lerp(0, 0.6, e), suuKaari: 0.08, kulmaSisa: 0.15 } });
  const k0 = luuranko(b), W = add(k0.SE, [1.3, -0.72]);   // kyynärpää selvästi koukussa (sisäkulma alle 110 astetta), käsi rinnan korkeudella lähempänä vartaloa
  b.ikE = [W[0], W[1], kulmaA([1, 0.14]), e]; b.kKiertoE = 80 * e;   // kämmen ylös kasvoja kohti, sormet eteen (katsoo kämmentään)
  return b;
}

// 6 kortti (K04, K11, K21): pitää postikorttia lähikädessä rinnan korkeudella, katse kortissa. vaihe 0 = käsi alhaalla,
// 1 = kortti ylhäällä; istuu 0..1 (1 = istuu, piirtää penkin 'teljo'; asento.istuinLaji = 'ei' jättää penkin pois).
// Kortin kuva: piirraKeho(..., {korttiKuva: (ctx, lev, kork) => ...}) piirtää kuva-alaan (px, y alas, ei peilausta).
function korttiAsento(vaihe = 1, p = {}) {
  const e = pehmea(vaihe), i = clamp(p.istuu ?? 0, 0, 1);
  const seiso = A({ ...ASENNOT.seisoo, s2: 10, kaula: lerp(12, 18, e), paa: lerp(6, 34, e), olat: 0.05 });
  const istu = A({ istuin: 1.75, istuinLaji: 'teljo', lx: -0.5, ly: 2.05, s1: 10, s2: 18, kaula: lerp(16, 22, e), paa: lerp(14, 36, e),
    olat: 0.08, kaanto: 0.6, ikT: [0.75, 2.35, 70, 1], kT: 0, jE: tasa(1.05), jT: tasa(0.75), zT: 1 });
  const b = sekoitaAsento(seiso, istu, i);
  b.istuin = i > 0.001 ? 1.75 : 0; b.istuinLaji = 'teljo';
  b.ilme = { ...ILMEET.lepo, luomiAukko: 0.4, katseY: lerp(0.1, 0.6, e), kulmaSisa: 0.35, suuKaari: -0.1 };
  const k0 = luuranko(b), W = add(k0.SE, [1.12, -0.82]);
  b.ikE = [W[0], W[1], 160, e]; b.kE = lerp(0, 2, e);
  b.kortti = 1; b.korttiKulma = lerp(0, 26, e);
  return b;
}
// 7 kirjoitus (K21; Niko P45): istuu, postikortti lähemmän reiden päällä. LÄHIKÄSI kirjoittaa (kyynärpää kyljessä, kyynärvarsi reittä pitkin, käsi
// nähdään pikkusormen puolelta, kynä peukalon ja etusormen välissä, kärki paperilla). KAUKOKÄSI pitää korttia etukulmasta sormenpäillä: kädet ovat
// eri kohdissa korttia, eivät päällekkäin eivätkä ristissä. Kaikki vaiheet 0..1 ajetaan kohtauksesta (cue tai kanava):
//   pohja  istuma-asento, jonka päälle toiminto rakentuu (oletus: ASENNOT.esine ilman esinettä)
//   esiin  lähikäsi hakee kortin povitaskusta ja laskee sen reidelle, kaukokäsi tulee pitämään sitä
//   kyna   lähikäsi hakee kynän takin sivutaskusta ja tuo kärjen paperille
//   rivi   kirjoituksen vaihe: kokonaisosa = rivi (0..4), murto-osa = kohta rivillä; kirjoitusRivit(rivi) antaa saman jäljen kortin kuvaan
//   irti   kärki irti paperista (tauko), katse = pää ylös (kädet jäävät kortille)
//   pois   kynä takaisin taskuun ja kortti lähikäteen (kaukokäsi irrottaa)
const KORTTI_W = 0.64, KORTTI_H = 0.44;
const sst = (a, b, x) => { const u = clamp((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u); };
// Kirjoittajan näkökulma (Niko P47b: "kirjoittaa alhaalta ylöspäin"): hän istuu sivuttain, joten HÄNEN vasemmalta oikealle = kortin kaukoreunasta lähireunaan (v laskee)
// ja HÄNEN ylhäältä alas = polvesta vartaloa kohti (u laskee). Rivi kulkee siis v-suuntaan, ja seuraava rivi on aina lähempänä vartaloa.
const RIVI_U0 = 0.5, RIVI_DU = 0.085, RIVI_V0 = 0.84, RIVI_V1 = 0.2, RIVI_K = 0.86, RIVEJA = 5;
// kynän kärki kortilla (u pitkin korttia 0..1 lonkasta polveen, v lähireunasta kaukoreunaan 0..1) ja nosto (0..1) rivinvaihdossa
export function kirjoitusKarki(rivi) {
  const ph = clamp(rivi, 0, RIVEJA - 0.14), r = Math.floor(ph), f = ph - r;
  if (f <= RIVI_K) {
    const q = f / RIVI_K;   // kirjaimet nousevat rivin yläpuolelle (kirjoittajan ylös = +u)
    return { u: RIVI_U0 - RIVI_DU * r + 0.03 * abs(sin(2 * PI * 7 * q + 1.3 * r)) * (0.6 + 0.4 * sin(5 * q + 2 * r)), v: lerp(RIVI_V0, RIVI_V1, q) + 0.012 * sin(2 * PI * 7 * q + r), nosto: 0 };
  }
  const s = sst(RIVI_K, 1, f);
  return { u: RIVI_U0 - RIVI_DU * (r + s), v: lerp(RIVI_V1, RIVI_V0, s), nosto: sin(PI * s) };
}
// tähän asti kirjoitettu jälki murtoviivoina [[u, v], ...] (sama funktio kuin kynän kärjellä: muste on kärjen jälki)
export function kirjoitusRivit(rivi) {
  const out = [], ph = clamp(rivi, 0, RIVEJA - 0.14);
  for (let r = 0; r <= Math.floor(ph) && r < RIVEJA; r++) {
    const f1 = min(ph - r, RIVI_K); if (f1 <= 0) continue;
    const n = max(2, Math.ceil(f1 * 70)), pts = [];
    for (let i = 0; i <= n; i++) { const q = kirjoitusKarki(r + (f1 * i) / n); pts.push([q.u, q.v]); }
    out.push(pts);
  }
  return out;
}
const KIRJ_KIERTO = -62, KIRJ_KALLISTUS = -6;
function kirjoitus(p = {}) {
  const pohja = A(p.pohja || { ...ASENNOT.esine, esine: 0, istuinLaji: 'ei' });
  const e1 = clamp(p.esiin ?? 1, 0, 1), e2 = clamp(p.kyna ?? 1, 0, 1), e3 = clamp(p.pois ?? 0, 0, 1);
  const irti = clamp(p.irti ?? 0, 0, 1), katse = clamp(p.katse ?? 0, 0, 1), rivi = p.rivi ?? 0;
  // vartalo: kumartuu kortin yli, kun kortti on reidellä; katse ylös nostaa pään ja selän, kädet jäävät kortille
  let b = sekoitaAsento(pohja, { ...pohja, s1: 10, s2: 20, kaula: 26, paa: 50 }, sst(0.35, 1, e1));
  b = sekoitaAsento(b, { ...pohja, s1: 9, s2: 18, kaula: 16, paa: -8 }, katse);
  b.ikE = [0, 0, 0, 0]; b.ikT = [0, 0, 0, 0];
  const k0 = luuranko(b);
  const ax = nrm(sub(k0.KE, k0.HE)), n = perp(ax), Lr = len(sub(k0.KE, k0.HE));
  // kortti reidellä: pitkä sivu reiden suuntaan, lyhyt sivu lyhentyneenä (kortti makaa reiden päällä ja nähdään viistosti sivulta)
  const O = add(k0.HE, add(mul(ax, 0.5 * Lr), mul(n, 0.23))), sy = add(mul(n, 0.27), mul(ax, 0.07));
  const Qc = (u, v) => add(O, add(mul(ax, u * KORTTI_W), mul(sy, v)));
  const tila = (W, ang, kierto, m, w, pen = 0, mitta = 1) => ({ W, ang, kierto, m, w, pen, mitta });
  const L = (a, c, f) => ({ W: lerp2(a.W, c.W, f), ang: lerp(a.ang, c.ang, f), kierto: lerp(a.kierto, c.kierto, f), m: lerp(a.m, c.m, f), w: lerp(a.w, c.w, f), pen: lerp(a.pen, c.pen, f), mitta: lerp(a.mitta, c.mitta, f) });
  const ranteelle = (kohta, hx, loc) => { const hy = perp(hx); return sub(kohta, add(mul(hx, loc[0] * KS), mul(hy, loc[1] * KS))); };
  // ranne ja käden suunta niin, että käden piste loc osuu kohtaan MYÖS ranteen taittorajan jälkeen (raja kääntää kättä kyynärvarren mukaan)
  const sovita = (S, kohta, hx0, loc) => { let hx = hx0, W = ranteelle(kohta, hx, loc); for (let i = 0; i < 4; i++) { const [E2, W2] = ik2(S, W, OLKA, KYYNAR, -1); hx = ranneKulma(nrm(sub(W2, E2)), hx0).hx; W = ranteelle(kohta, hx, loc); } return { W, hx }; };
  // ---- lähikäsi (E) ----
  const lepoE = tila(k0.kE.W, b.vE[0] + b.vE[1] + b.vE[2], 0, b.kE, 0);
  const hxPovi = dirA(148), povi = tila(ranteelle(k0.C(0.3, -0.62), hxPovi, [0.6, 0]), 148, 0, 2, 1);
  const hxPito = rot(n, -75 * D);   // kortti kädessä: pitkä sivu reiden suuntaan (korttiKulma 75)
  const pito = tila(sub(add(O, add(mul(ax, 0.22 * KORTTI_W), mul(n, 0.07))), add(mul(hxPito, 0.42 * KS), mul(perp(hxPito), 0.02 * KS))), kulmaA(hxPito), 0, 2.6, 1);
  const hxTasku = dirA(-18), taskuP = add(k0.HE, add(mul(ax, 0.22), mul(n, 0.5)));
  const tasku = tila(ranteelle(taskuP, hxTasku, [0.5, 0]), -18, -20, 2, 1), taskuK = { ...tasku, pen: 1, mitta: 0 };
  const kq = kirjoitusKarki(rivi), hxK = rot(ax, KIRJ_KALLISTUS * D);
  const karki = add(Qc(kq.u, kq.v), mul(n, 0.07 * max(irti, kq.nosto)));
  const sK = sovita(k0.SE, karki, hxK, kasiPisteet(0, 'E', KIRJ_KIERTO, 1).karki);
  const kirj = tila(sK.W, kulmaA(sK.hx), KIRJ_KIERTO, 0, 1, 1, 1);
  let E = e1 < 0.42 ? L(lepoE, povi, sst(0, 0.42, e1)) : L(povi, pito, sst(0.42, 1, e1));
  if (e2 > 0) E = e2 < 0.45 ? L(pito, { ...tasku, pen: sst(0.3, 0.45, e2) }, sst(0, 0.45, e2)) : L({ ...taskuK, mitta: sst(0.45, 0.8, e2) }, kirj, sst(0.45, 1, e2));
  if (e3 > 0) E = e3 < 0.5 ? L({ ...kirj, mitta: 1 - sst(0.25, 0.5, e3) }, taskuK, sst(0, 0.5, e3)) : L({ ...tasku, pen: 1 - sst(0.5, 0.6, e3) }, pito, sst(0.5, 1, e3));
  // ---- kaukokäsi (T): sormenpäät kortin etummaisessa kaukokulmassa, käsi nähdään peukalon puolelta ----
  const wT = sst(0.62, 1, e1);   // kaukokäsi pysyy kortilla, kunnes kohtaus vie asennon eteenpäin (ei palaa lepoasentoon välillä)
  const sT = sovita(k0.ST, add(Qc(1.0, 1.0), mul(n, 0.03)), rot(ax, -4 * D), kasiPisteet(6, 'T', 90).karjet[1]), WT = sT.W;   // käsi lepää reittä pitkin kortin TAKANA, sormet kaukoreunalla
  b.ikE = [E.W[0], E.W[1], E.ang, E.w]; b.kE = E.m; b.kKiertoE = E.kierto; b.kynaE = E.pen; b.kynaMitta = E.mitta;
  const rl = reidelleIK(k0, 'T');   // kaukokäsi lepää reidellä (ei ojossa eteen) kunnes se tulee pitämään korttia
  b.ikT = [lerp(rl[0], WT[0], wT), lerp(rl[1], WT[1], wT), lerp(rl[2], kulmaA(sT.hx), wT), 1]; b.kT = lerp(4.6, 6, wT); b.kKiertoT = 90 * wT; b.kPeiliT = lerp(0.705, 0, wT);
  b.zE = 9; b.zT = pohja.zT ?? 1;   // kaukokäsivarsi on vartalon TAKANA (Niko P46): siitä näkyy vain kyynärvarsi sylin yllä ja sormet kortin kaukoreunalla
  b.kortti = e1 > 0.42 ? 1 : 0; b.korttiKulma = 75; b.korttiKierto = 86 * (1 - sst(0.42, 0.75, e1));
  b.korttiVapaa = sst(0.8, 1, e1) * (1 - sst(0.85, 1, e3)); b.korttiO = O; b.korttiAx = ax; b.korttiSy = sy;
  return b;
}
// 8 kortti povitaskuun / taskusta esiin (Niko P47: "tavarat katoilee ja hyppii käteen … ei tavara voi vaan kadota").
// pohja = asento ilman korttia (esim. kävely). vaihe 0 = kortti lähikädessä rinnan edessä (katsottavana), 0..0.55 = käsi vie kortin takin
// povitaskuun (kortti kääntyy syrjälleen ja liukuu käden mukana takin alle), 0.55..1 = tyhjä käsi palaa pohjan asentoon. Esiin ottaminen = vaihe 1 -> 0.
// Kortti näkyy täsmälleen niin kauan kuin käsi ei ole taskulla: se ei ilmesty eikä katoa ilmassa.
function korttiTaskuun(pohja, vaihe = 0, p = {}) {
  const u = clamp(vaihe, 0, 1), b = A({ ...pohja });
  const k0 = luuranko({ ...b, ikE: [0, 0, 0, 0] });
  const kTa = p.tasku ?? 148, hx = dirA(kTa), hy = perp(hx), Pk = k0.C(0.3, -0.62), Wp = sub(Pk, add(mul(hx, 0.6 * KS), mul(hy, 0)));   // ranne niin, että sormet ovat takin rintamuksen alla
  const W0 = p.pito ? [p.pito[0], p.pito[1]] : add(k0.SE, [1.12, -0.82]), ang0 = p.pito ? p.pito[2] : 160;        // pito: kortti rinnan edessä (sama kuin TOIMINNOT.kortti(1))
  const f1 = sst(0, 0.55, u), f2 = sst(0.6, 1, u);
  const W = lerp2(W0, Wp, f1), ang = lerp(ang0, kTa, f1);
  b.ikE = [W[0], W[1], ang, 1 - f2]; b.kE = lerp(2, pohja.kE ?? 0, f2);
  if (b.istuin > 0) {   // istuen käsi laskeutuu taskulta reidelle lepäämään (ei palaa pohjan asentoon ilmaan)
    const R = p.lepo || reidelleIK(k0, 'E'); b.ikE = [lerp(W[0], R[0], f2), lerp(W[1], R[1], f2), lerp(ang, R[2], f2), 1]; b.kE = lerp(2, p.lepo ? 0 : 4.6, f2); b.kPeiliE = (p.lepo ? 0 : 0.295) * f2;   // p.lepo = lepoasennon ik (puhelin: sama kuin alkukuvassa)
  }
  if (b.istuin > 0 && !(b.esine > 0.5) && !((b.ikT || [0, 0, 0, 0])[3] > 0)) { b.ikT = reidelleIK(k0, 'T'); b.kT = 4.6; b.kPeiliT = 0.705; }   // istuen kaukokäsi lepää reidellä, ei ojossa eteen
  b.kortti = u < 0.5 ? 1 : 0; b.korttiKulma = lerp(p.kulma ?? 26, 60, f1); b.korttiKierto = 86 * sst(0.2, 0.5, u);
  b.zE = 9;
  return b;
}
// PUHELIN (tuottaja 22.12.2026): lähikäsi pitää puhelinta rinnan alapuolella, kyynärpää kyljessä, pää painuu ruutua kohti. vaihe 0..1 = lepo -> katsoo.
// p.istuu 0..1. p.alas 0..1 = käsi laskee puhelimen reidelle (ruudun sammutus kuuluu kohtaukselle: puhValo). Puhelin on rigin esine: se seuraa otetta.
const PUH_KIERTO = 132;   // puhelin kädessä: ruutu on häneen päin, katsoja näkee takakannen viistosti ja sormet sen päällä (raati 6: ruutu oli katsojaan päin eikä hänen kasvoihinsa)
function puhelinAsento(vaihe = 1, p = {}) {
  const e = pehmea(vaihe), b = korttiAsento(vaihe, p), al = pehmea(p.alas ?? 0);
  const k0 = luuranko({ ...b, ikE: [0, 0, 0, 0] }), W = add(k0.SE, [0.98, -1.08]);
  b.kortti = 0; b.puhelin = 1; b.puhKulma = 4; b.puhKierto = PUH_KIERTO; b.puhOte = 0.30;
  b.ikE = [W[0], W[1], 148, e]; b.kE = lerp(0, 2, e);
  if ((p.istuu ?? 0) > 0.5) { b.ikT = [...ASENNOT.laulaa.ikT]; b.kT = 0; b.kPeiliT = 0; b.kKiertoT = 0; }   // istuen kaukokäsi lepää reidellä rentona kuten alkukuvassa (raati 3: penkkiin nojaava käsi näkyi reiden alta irtosormina)
  if (al > 0) { const R = reidelleIK(k0, 'E'); b.ikE = [lerp(W[0], R[0] + 0.10, al), lerp(W[1], R[1] + 0.16, al), lerp(148, 78, al), 1]; b.kaula = lerp(b.kaula, 6, al); b.paa = lerp(b.paa, -4, al); b.puhKulma = lerp(4, 0, al); b.puhKierto = lerp(PUH_KIERTO, 124, al); }
  return b;
}
// PUHELIN PENKILTÄ (tuottaja 22.12.2026; raati 2: "puhelin on yhtäkkiä kädessä"). Puhelin makaa penkillä hänen takanaan vaakasuorassa, yläpää taaksepäin;
// p.ote = [x, y] = otekohta rigin yksiköissä (kohtaus laskee sen puhelimen paikasta). vaihe 0 = istuu, lähikäsi reidellä · 0..0.42 käsi kurkottaa taakse ja
// vartalo nojaa mukana (käsivarsi ei muuten yllä penkkiin) · 0.42..0.52 käsi on paikallaan ja sormet sulkeutuvat · 0.52..1 nostaa puhelimen katseen eteen (= puhelin(1)).
// b.puhelin on 1 vasta, kun ote on kiinni (vaihe >= 0.47): siihen asti kohtaus piirtää puhelimen penkille samaan kohtaan ja asentoon (vaaka, syrjä katsojaan).
const POIMI_KULMA = -50;   // käden suunta tarttuessa: taakse alas
function puhelinPenkilta(vaihe = 0, p = {}) {
  const u = clamp(vaihe, 0, 1), loppu = puhelinAsento(1, { istuu: 1 }), b = A({ ...loppu });
  const kur = sst(0, 0.40, u) * (1 - sst(0.52, 0.86, u)), nos = sst(0.52, 1, u), ote = sst(0.42, 0.50, u);
  b.s1 = loppu.s1 - (p.noja1 ?? 27) * kur; b.s2 = loppu.s2 - (p.noja2 ?? 23) * kur; b.kaula = lerp(lerp(12, 4, kur), loppu.kaula, nos); b.paa = lerp(lerp(6, 26, kur), loppu.paa, nos);
  b.kaanto = lerp(loppu.kaanto ?? 0.6, 0.34, kur);
  const k0 = luuranko({ ...b, ikE: [0, 0, 0, 0] }), R = ASENNOT.penkilla.ikE, hx = dirA(POIMI_KULMA), G = p.ote || [-1.96, 1.645], Wg = ikOte(G, hx, 1), Wv = loppu.ikE;
  const f1 = sst(0, 0.42, u), kaari = Math.sin(Math.PI * f1) * 0.30;
  let W = [lerp(R[0], Wg[0], f1), lerp(R[1], Wg[1], f1) + kaari], ang = lerp(R[2], POIMI_KULMA, f1);
  if (u > 0.52) { W = lerp2([Wg[0], Wg[1]], [Wv[0], Wv[1]], nos); ang = lerp(POIMI_KULMA, Wv[2], nos); }
  b.ikE = [W[0], W[1], ang, 1]; b.kE = u < 0.42 ? lerp(0, 0.7, f1) : lerp(0.7, 2, ote); b.kPeiliE = 0;   // käsi rentona (raati 3: avoin käsi näytti harottavilta sormilta), sulkeutuu otteeksi puhelimen päällä
  b.puhelin = u >= 0.47 ? 1 : 0; b.puhKulma = lerp(-90 - POIMI_KULMA, 4, nos); b.puhKierto = lerp(90, PUH_KIERTO, sst(0.56, 0.95, u)); b.puhOte = 0.30;
  b.ilme = { ...loppu.ilme, katseY: lerp(lerp(0.1, 0.55, kur), loppu.ilme.katseY, nos), katseX: lerp(0, -0.75, kur) };
  return b;
}
// puhelin taskuun: sama liike kuin kortilla; levy kääntyy syrjälleen ja liukuu takin rintamuksen alle (piirretään vartalon taakse), käsi palaa pohjaan.
function puhelinTaskuun(pohja, vaihe = 0, p = {}) {
  const u = clamp(vaihe, 0, 1), b = korttiTaskuun(pohja, vaihe, { tasku: 128, lepo: ASENNOT.penkilla.ikE, pito: p.pito ?? [luuranko({ ...A({ ...pohja }), ikE: [0, 0, 0, 0] }).SE[0] + 0.98, luuranko({ ...A({ ...pohja }), ikE: [0, 0, 0, 0] }).SE[1] - 1.08, 148] });
  b.kortti = 0; b.puhelin = u < 0.37 ? 1 : 0; b.puhKulma = 4; b.puhOte = 0.30; b.puhKierto = lerp(PUH_KIERTO, 122, sst(0.1, 0.5, u)); b.zE = u > (p.alle0 ?? 0.30) && u < (p.alle1 ?? 0.72) ? 3.085 : 9;   // käsi liukuu huivin hännän alle takin rintamukselle (huivi 3,09, hihna 3,08) ja tulee takaisin esiin (raati 6: käsi jäi takin ja huivin päälle)
  b.puhTaakse = u > (p.taakse ?? 0.22) ? 1 : 0; b.puhValo = 0;   // levy pysyy levynä: syrjälleen käännettynä se näytti irtoviivalta (raati 3)
  return b;
}
// ---------------- yhteiset käsitoiminnot (P53, 15.12.2026): kohtaus ei aseta käsiä omilla ik-vakioillaan ----------------
// Kaikki: vaihe v 0..1 (pehmeä), p.pohja = asento, josta lähdetään (oletus ASENNOT.seisoo tai toiminnon oma), p.kasi 'E' (lähi, oletus) | 'T' (kauko).
// Paluu = asento piirraKeho:lle. v = 0 antaa pohjan (kädet pohjan asennossa), v = 1 valmis ele. Kohde-ik: ranne ei taitu yli rigin rajan (ranneKulma).
export const KASI_OTE = [0.38 * KS, 0.03 * KS];                    // ranteesta kämmenen keskelle (pitkin, peukalon puoli), rigin yksikköä
export const KORTTI_MITAT = { W: KORTTI_W, H: KORTTI_H, ote: [0.42 * KS, 0.02 * KS] };   // kortin koko ja pitokohta kädessä
export const OJENNUS = OLKA + KYYNAR;   // käsivarren enimmäispituus (olkapää -> ranne)
export const KURKOTUS = sqrt(OLKA * OLKA + KYYNAR * KYYNAR + OLKA * KYYNAR);   // olkapää -> ranne, kun kyynärpään sisäkulma on 120 astetta (kämmen pintaan: käsi ei suoristu)
export { ikOte, ikOteSovita, luuranko, kulmaA };
// käden otepiste (rigin yksikköä, origo kuten asento) k:sta (piirraKeho:n tai luuranko():n paluuarvo); sama kuin k.otteet px:nä
export function otePiste(k, puoli = 'E') { const kk = puoli === 'T' ? k.kT : k.kE; return add(kk.W, add(mul(kk.hx, KASI_OTE[0]), mul(kk.hy, KASI_OTE[1]))); }
// kortin pitokohta (kortin kulmasta laskettu ote) k:sta
export function korttiOtePiste(k) { const kk = k.kE; return add(kk.W, add(mul(kk.hx, KORTTI_MITAT.ote[0]), mul(kk.hy, KORTTI_MITAT.ote[1]))); }

// lepäävä käsi reidellä: kämmen reittä vasten, sormet reiden suuntaan (istuen); k = luuranko(...)
function reidelleIK(k, puoli) {
  const H = puoli === 'T' ? k.HT : k.HE, K = puoli === 'T' ? k.KT : k.KE, ax = nrm(sub(K, H)), n = perp(ax);
  return ikOte(add(add(H, mul(sub(K, H), 0.62)), mul(n, 0.24)), ax, 1);
}
const ok0 = (b) => ({ ...b, ikE: [0, 0, 0, 0], ikT: [0, 0, 0, 0] });
// pään pisteet rigin yksiköinä (luuranko k0): suu, silmä, otsa, korva (kuulokäytävä), pään keskipiste; hu = pään ylös, hf = pään eteen
function paaPisteet(k) {
  const { hu, hf, suu } = k, on = (u, f) => add(suu, add(mul(hu, u), mul(hf, f)));
  return { suu, silma: on(0.36, 0.1), otsa: on(0.66, 0.12), korva: on(0.24, -0.3), keski: on(0.2, -0.02), leuka: on(-0.28, 0.08), hu, hf };
}
// asettaa kädelle muodon ja kierron (e = vaihe 0..1 pohjasta)
// Käden muoto painovektorina (km): muodosta toiseen siirrytään SUORAAN (rento -> lattea ei kulje nyrkin kautta, vaikka numerot 0..5 kulkisivat).
const muotoPainot = (k) => { const w = [0, 0, 0, 0, 0, 0], i = clamp(Math.floor(k), 0, 5), j = min(i + 1, 5), fr = clamp(k - i, 0, 1); w[i] += 1 - fr; w[j] += fr; return w; };
function kasiMuoto(b, puoli, muoto, e, peili = 0, kierto = 0) {
  const w0 = kmKelpaa(b, puoli) || muotoPainot(b['k' + puoli] ?? 0), w1 = muotoPainot(muoto);
  b['km' + puoli] = w0.map((x, i) => lerp(x, w1[i], e));
  b['k' + puoli] = lerp(b['k' + puoli] ?? 0, muoto, e);
  b['kPeili' + puoli] = lerp(b['kPeili' + puoli] || 0, peili, e);
  b['kKierto' + puoli] = lerp(b['kKierto' + puoli] || 0, kierto, e);
}
// käden otepiste G ja käden suunta hx0 (ranteesta sormiin) -> asennon ik; ranteen taite otetaan huomioon (sama sovitus kuin kirjoituksessa).
// Jos pohjassa käsi on jo ik-ohjattu (paino > 0), siirrytään pohjan rannekohdasta; muuten FK-asennosta painolla e.
function kasiPaikkaan(b, puoli, G, hx0, e, loc = KASI_OTE) {
  const pk = luuranko(b), S = puoli === 'T' ? pk.ST : pk.SE, kk = puoli === 'T' ? pk.kT : pk.kE;
  const rt = (hx) => sub(G, add(mul(hx, loc[0]), mul(perp(hx), loc[1])));
  let hx = nrm(hx0), W = rt(hx);
  const LO = OLKA * (1 - clamp(b['lyh' + puoli] || 0, 0, 0.85)), LK = KYYNAR * (1 - clamp(b['lyhK' + puoli] || 0, 0, 0.85));
  const vap = clamp((b['lyhK' + puoli] || 0) / 0.4, 0, 1);
  for (let i = 0; i < 4; i++) { const [E2, W2] = ik2(S, W, LO, LK, -1); hx = nrm(lerp2(ranneKulma(nrm(sub(W2, E2)), nrm(hx0)).hx, nrm(hx0), vap)); W = rt(hx); }
  const wp = (b['ik' + puoli] || [0, 0, 0, 0])[3];
  let ik;
  if (wp > 0) { const Wm = lerp2(kk.W, W, e), hm = nrm(lerp2(kk.hx, hx, e)); ik = [Wm[0], Wm[1], kulmaA(hm), 1]; }
  else {
    // Reitti levosta kohteeseen kulkee vartalon läheltä (välipiste olkapään edessä, korkeus puolivälissä), ei suoran ojennetun käden kautta (sääntö 19b f).
    const via = [S[0] + 0.38, (kk.W[1] + W[1]) / 2], u = 1 - e;
    const Wb = [u * u * kk.W[0] + 2 * u * e * via[0] + e * e * W[0], u * u * kk.W[1] + 2 * u * e * via[1] + e * e * W[1]];
    const hm = nrm(lerp2(kk.hx, hx, e)), w = clamp(e / 0.3, 0, 1);
    ik = [Wb[0], Wb[1], kulmaA(hm), w * w * (3 - 2 * w)];
  }
  b['ik' + puoli] = ik;
}
// ---- käden asento kolmiulotteisena suhteessa kasvoihin (Niko P58: "mieti aina suhteessa kasvoihin", kämmenen asento määrää) ----
// Kuvakulma: hahmo nähdään sivulta, kasvot kääntyneinä KUVAKULMA astetta katsojaa kohti. Kasvojen akselit kuvan 3D-koordinaateissa:
// F = kasvoista eteen, U = päälaelle, R = hahmon oikealle (lähikäden puoli, katsojaa kohti).
const KUVAKULMA = 30 * D;
function kasvot3(P) {
  const c = cos(KUVAKULMA), sn = sin(KUVAKULMA), F = [c * P.hf[0], c * P.hf[1], sn], U = [P.hu[0], P.hu[1], 0];
  const R = [F[1] * U[2] - F[2] * U[1], F[2] * U[0] - F[0] * U[2], F[0] * U[1] - F[1] * U[0]];
  const v = (f, u, r) => [f * F[0] + u * U[0] + r * R[0], f * F[1] + u * U[1] + r * R[1], f * F[2] + u * U[2] + r * R[2]];   // suunta kasvojen akseleissa -> kuvan 3D
  return { F, U, R, v };
}
// Asettaa käden: kämmenen keskikohta kuvassa G (rigin 2D), sormien suunta f3 ja kämmenen normaali n3 (kuvan 3D). Ranne lasketaan kämmenestä taaksepäin.
function kasi3D(b, puoli, G, f3, n3, e) {
  const fl = hypot(f3[0], f3[1], f3[2]) || 1, f = [f3[0] / fl, f3[1] / fl, f3[2] / fl];
  b['k3' + puoli] = [f[0] * e, f[1] * e, f[2] * e, n3[0], n3[1], n3[2]];
  const W = [G[0] - f[0] * KASI_OTE[0], G[1] - f[1] * KASI_OTE[0]], f2 = hypot(f[0], f[1]) > 0.25 ? nrm([f[0], f[1]]) : [1, 0];
  const wp = (b['ik' + puoli] || [0, 0, 0, 0])[3];
  b['ik' + puoli] = wp > 0 ? (() => { const kk = luuranko(b)['k' + puoli]; const Wm = lerp2(kk.W, W, e); return [Wm[0], Wm[1], kulmaA(f2), 1]; })() : [W[0], W[1], kulmaA(f2), e];
}
// Kasvoele määrää pään asennon MAAILMASSA (selkä + kaula + pää yhteensä), ei lisäystä pohjaan: kumarassa, polvillaan tai kämmentään katsovassa pohjassa
// kasvot nousevat samaan asentoon kuin seisten, jolloin 'suun edessä' on suun edessä eikä rinnalla (P63: K13:n puhallus jäi rinnalle, koska pää oli jo 62 astetta kumarassa).
const paaYht = (b) => (b.s1 || 0) + (b.s2 || 0) + (b.kaula || 0) + (b.paa || 0);
function paaMaailmaan(b, yht0, tavoite, e) {
  const d = lerp(yht0, tavoite, e) - paaYht(b);
  b.kaula = clamp((b.kaula || 0) + 0.4 * d, -14, 28); b.paa = clamp((b.paa || 0) + (lerp(yht0, tavoite, e) - paaYht(b)), -32, 42);
}
const puoliP = (p) => (p.kasi === 'T' ? 'T' : 'E');
const toinenP = (s) => (s === 'E' ? 'T' : 'E');
const pohjaB = (p, oletus) => A({ ...(p.pohja || oletus) });
const kaukoEteen = (b, puoli) => { if (puoli === 'T') b.zT = 8; };   // kaukokäsi kasvojen/vartalon edessä: piirretään pään ja rungon yli

// 1 käsi silmille (lippa): tähystävä ihminen nojaa hieman eteen, pää pysyy suorassa, katse kauas. Käsi on silmien YLÄPUOLELLA otsan edessä
// (ei pään päällä): kämmen alas, sormet yhdessä katseen suuntaan hieman alaspäin, kyynärpää jyrkässä koukussa ja osoittaa eteen-alas.
// Olkavarsi korkeintaan vaakaan. Välivaiheessa käsi nousee vartalon lähellä rintaa pitkin, ei suorana ylös.
function kasiSilmille(v = 1, p = {}) {
  // Tähystää (Niko P56–P59): katsoo kauas, silmät eivät peity. OIKEA käsi (lähikäsi) poikittain otsan edessä KULMAKARVAN korkeudella: kämmen ALAS, sormet yhdessä ja suorina,
  // SORMET OSOITTAVAT SIVULLE (toista ohimoa kohti, katsojasta poispäin), etusormen syrjä kulmakarvoja vasten. Kyynärpää sivulla koholla (käsivarsi lyhenee katsojaa kohti).
  const d = p.dbg || {};
  const e = pehmea(v), b = pohjaB(p, ASENNOT.seisoo), y0 = paaYht(b);
  b.s1 += 3 * e; b.s2 += 5 * e; paaMaailmaan(b, y0, d.yht ?? 24, e);
  b.lyhE = lerp(b.lyhE || 0, d.lyh ?? 0.3, e); b.lyhKE = lerp(b.lyhKE || 0, d.lyhK ?? 0.3, e);
  kasiMuoto(b, 'E', d.muoto ?? 5, e, 0, 0);
  const k0 = luuranko(ok0(b)), P = paaPisteet(k0), K = kasvot3(P);
  const G = add(P.otsa, add(mul(P.hf, d.f ?? 0.1), mul(P.hu, d.u ?? 0.1)));   // kämmen kulmakarvan korkeudella, silmä jää alle näkyviin
  kasi3D(b, 'E', G, K.v(d.ff ?? -0.25, 0, -1), K.v(0, -1, 0), e);
  return b;
}
// 2 käsi korvalle (kupiksi korvan taakse)
function kasiKorvalle(v = 1, p = {}) {
  // Kuunteleva ihminen kääntää korvan ääntä kohti ja kallistaa päätä; käsi on kuppina korvan TAKANA, sormet ylös, kyynärpää sivulla (olkavarsi lyhenee).
  // Sivukuvassa näkyvä korva on lähikäden puolella: ele tehdään lähikädellä, kyynärvarsi nousee niskan takaa eikä peitä kasvoja.
  const d = p.dbg || {};
  const e = pehmea(v), s = 'E', b = pohjaB(p, ASENNOT.seisoo), y0 = paaYht(b);
  b.kallistus += (d.kal ?? -2) * e; b.s2 += (d.s2 ?? 4) * e; paaMaailmaan(b, y0, d.yht ?? 32, e);
  b.lyhE = lerp(b.lyhE || 0, d.lyh ?? 0.45, e);
  // Käden asento kasvoihin nähden (P58): kämmen ETEEN ääntä kohti, sormet ylös ja hieman ulos, käsi kuppina; pikkusormen syrjä päätä vasten korvan takana, korva jää kämmenen eteen.
  kasiMuoto(b, s, d.muoto ?? 3, e, 0, 0);
  const k0 = luuranko(ok0(b)), P = paaPisteet(k0), K = kasvot3(P);
  const G = add(P.korva, add(mul(P.hf, d.f ?? -0.26), mul(P.hu, d.u ?? -0.1)));
  kasi3D(b, s, G, K.v(d.ff ?? 0.1, 1, d.fr ?? 0.3), K.v(1, 0, d.nr ?? -0.35), e);
  return b;
}
// 3 kädet suulle: torvi (oletus) = huuto yhdellä kuppiin kaartuneella kädellä suun vieressä (kaukokäsi rungon takana, jottei kaksi pystyyn nousevaa kättä muistuta rukousta),
// pää nousee, leuka ylös, kyynärvarsi kulkee leuan alta. puhallus = molemmat kädet kuppina yhteen suun eteen, kämmenet ylös (kuin pitäisi pientä lintua), pää kumartuu kohti käsiä.
function kadetSuulle(v = 1, p = {}) {
  // torvi (huuto): kaukokäsi kuppina suun vieressä, sormet eteen-ylös, kyynärpää sivulla (lyhenee); lähikäsi sama pään takana (ei näy kuin sormet) -> ei kahta pystyä kättä (rukous).
  // puhallus: molemmat kädet kuppina yhdessä suun edessä-alla, kyynärpäät alhaalla rintaa vasten, pää kumartuu käsiin.
  const d = p.dbg || {};
  const e = pehmea(v), puhallus = !!p.puhallus && !p.torvi, b = pohjaB(p, ASENNOT.seisoo), y0 = paaYht(b);
  if (puhallus && !p.lammitys) {
    // puhaltaa jotain kämmeneltä (hiutale): yksi käsi avoinna ja litteänä suun edessä, kämmen ylös, sormet eteenpäin sinne, minne puhalletaan (Niko P56);
    // ranne leuan edessä, kyynärpää alhaalla koukussa, pää kumartuu hieman kämmenen puoleen.
    b.s2 += 4 * e; paaMaailmaan(b, y0, d.yht ?? 34, e);
    kasiMuoto(b, 'E', d.muoto ?? 4.7, e, 0, 0);
    const k0 = luuranko(ok0(b)), P = paaPisteet(k0), K = kasvot3(P);
    kasi3D(b, 'E', add(P.suu, add(mul(P.hf, d.f ?? 0.5), mul(P.hu, d.u ?? -0.22))), K.v(1, d.fu ?? 0.05, d.fr ?? -0.2), [0, 1, d.nz ?? 0.7], e);   // kämmen ylös (hieman katsojaan päin kallellaan, jotta kämmen näkyy), sormet eteen
    return b;
  }
  if (puhallus) {
    b.s1 += 4 * e; b.s2 += (d.s2 ?? 12) * e; paaMaailmaan(b, y0, d.yht ?? 50, e);
    kasiMuoto(b, 'E', d.muoto ?? 2.5, e, 0, 0); kasiMuoto(b, 'T', d.muoto ?? 2.5, e, 0, 0);
    b.zT = lerp(b.zT ?? 0, 1, e);
    b.lyhE = lerp(b.lyhE || 0, d.lyhE ?? 0.4, e); b.lyhT = lerp(b.lyhT || 0, d.lyhT ?? 0.4, e);
    // puhaltaa käsiinsä (P58): kädet löysästi kupissa VASTAKKAIN suun edessä, kämmenet toisiaan kohti, sormet ylös ja hieman eteen, sormenpäät nenän korkeudella,
    // peukalot suuta vasten: lämmin ilma puhalletaan peukaloiden välistä kämmenten väliin. Kyynärpäät alhaalla rintaa vasten.
    const k0 = luuranko(ok0(b)), P = paaPisteet(k0), K = kasvot3(P);
    const kanta = add(P.suu, add(mul(P.hf, d.f ?? 0.16), mul(P.hu, d.u ?? -0.34)));
    for (const [sP, r] of [['E', 1], ['T', -1]]) {
      const f3 = K.v(d.et ?? 0.3, 1, r * (d.ulos ?? 0.12)), fl = hypot(f3[0], f3[1], f3[2]), G = [kanta[0] + (f3[0] / fl) * KASI_OTE[0] + r * K.R[0] * 0.07, kanta[1] + (f3[1] / fl) * KASI_OTE[0]];
      kasi3D(b, sP, G, f3, K.v(-0.25, 0, -r), e);
    }
    return b;
  }
  // huuto (Niko P57–P58): kädet KUPISSA suun edessä, kämmenten kannat vastakkain leuan edessä; kämmenet aukeavat eteen ja sivuille suppiloksi suun ympärille.
  // Kummankin käden sormet osoittavat ylös-eteen-ulos, kämmen sisäänpäin toista kättä ja suuta kohti; sormet hieman kaarella. Kyynärpäät alhaalla rinnan edessä lähekkäin.
  b.s2 += -2 * e; paaMaailmaan(b, y0, d.yht ?? 5, e);
  kasiMuoto(b, 'E', d.muoto ?? 2.6, e, 0, 0); kasiMuoto(b, 'T', d.muoto ?? 2.6, e, 0, 0); b.zT = lerp(b.zT ?? 0, 1, e);
  b.lyhE = lerp(b.lyhE || 0, d.lyhE ?? 0.3, e); b.lyhT = lerp(b.lyhT || 0, d.lyhT ?? 0.3, e);
  const k0 = luuranko(ok0(b)), P = paaPisteet(k0), K = kasvot3(P);
  const kanta = add(P.suu, add(mul(P.hf, d.f ?? 0.1), mul(P.hu, d.u ?? -0.2)));   // kannat yhdessä leuan edessä
  const ulos = d.ulos ?? 0.95, et = d.et ?? 1.1, yl = d.yl ?? 0.8;
  for (const [sP, r] of [['E', 1], ['T', -1]]) {
    const f3 = K.v(et, yl, r * ulos), fl = hypot(f3[0], f3[1], f3[2]), G = [kanta[0] + (f3[0] / fl) * KASI_OTE[0] + r * K.R[0] * 0.05, kanta[1] + (f3[1] / fl) * KASI_OTE[0] + r * K.R[1] * 0.05];
    kasi3D(b, sP, G, f3, K.v(0.5, 0, -r), e);
  }
  return b;
}
// 4 kädet polvilla: istuen tai polvillaan kädet reisillä, kämmenet alas, sormet polvea kohti, hartiat hieman eteen (p.pohja: istuva tai polvillaan oleva asento)
function kadetPolvilla(v = 1, p = {}) {
  const e = pehmea(v), b = pohjaB(p, ASENNOT.polvillaan);
  b.s1 += 14 * e; b.s2 += 16 * e; b.kaula += 8 * e;
  for (const s of ['E', 'T']) kasiMuoto(b, s, 5, e, s === 'E' ? 0.295 : 0.705);
  b.zT = lerp(b.zT ?? 0, 1.2, e);
  const k0 = luuranko(ok0(b));
  for (const [s, H, K, f0] of [['E', k0.HE, k0.KE, 0], ['T', k0.HT, k0.KT, 0.06]]) {
    const ax = nrm(sub(K, H)), n0 = perp(ax), n = n0[1] >= 0 ? n0 : mul(n0, -1), f = lerp(0.3, 0.72, clamp(abs(ax[0]) * 1.4 - 0.2, 0, 1)) + f0;   // istuen reisi on vaaka: käsi polven päällä; polvillaan reisi pysty: käsi reiden etupinnalla
    kasiPaikkaan(b, s, add(add(H, mul(sub(K, H), f)), mul(n, 0.2)), ax, e);
  }
  return b;
}
// 5 pää käsiin: kumartuneena (istuen tai polvillaan) kasvot käsiin. Lähikäsi (E) painuu kasvoja vasten: kämmen peittää silmät ja otsan, sormenpäät hiusrajassa, kämmenselkä
// näkyy katsojalle; kaukokäsi on samassa kohdassa pään takana (profiilissa näkyy vain yksi käsi, ei kahta pystyyn nousevaa kättä = rukous). Pää painuu käsiin, selkä pyöristyy,
// kyynärpäät lepäävät polvilla. Välivaiheessa kädet nousevat erillään (kaukokäsi sivussa pään takana), ei kämmenet vastakkain. p.pohja kuten kadetPolvilla
function paaKasiin(v = 1, p = {}) {
  const d = p.dbg || {};
  const e = pehmea(v), b = pohjaB(p, ASENNOT.polvillaan);
  { const ist = (b.istuin || 0) > 0.5 ? 1 : 0; b.s1 += (22 + 14 * ist) * e; b.s2 += (30 + 12 * ist) * e; b.kaula += 18 * e; b.paa += (d.paa ?? 22) * e; }   // kumartuu syvään: kyynärpäät painuvat polvia kohti
  kasiMuoto(b, 'E', d.muoto ?? 3, e, 0, 0); kasiMuoto(b, 'T', d.muoto ?? 3, e, 0, 0);
  b.zT = lerp(b.zT ?? 0, 0, e);
  // Käden asento kasvoihin nähden (P58): kämmenet KASVOJA VASTEN (kämmenen normaali kasvoihin päin), sormet ylös otsaa kohti, kädet vierekkäin: kannat leuan alla,
  // kämmenet poskilla ja silmillä, sormenpäät hiusrajassa. Katsoja näkee lähikäden kämmenselän; kaukokäden sormet näkyvät sen takaa nenän edessä.
  const k0 = luuranko(ok0(b)), P = paaPisteet(k0), K = kasvot3(P);
  b.lyhKE = lerp(b.lyhKE || 0, 0.25, e); b.lyhKT = lerp(b.lyhKT || 0, 0.25, e); b.zT = lerp(b.zT ?? 0, 1, e);
  for (const [sP, r] of [['E', 1], ['T', -1]]) {
    const G = add(P.suu, add(mul(P.hf, (d.f ?? 0.02) - r * 0.07), mul(P.hu, d.u ?? 0.2)));
    kasi3D(b, sP, G, K.v(d.ft ?? -0.12, 1, r * 0.08), K.v(-1, 0, -r * 0.35), e);
  }
  return b;
}
// 6 molemmat kämmenet ylös rinnan edessä (anova, näyttää tyhjät kädet): kyynärvarret eteen, kämmenet ylöspäin; kaukokäsi hieman edempänä
function kammenet(v = 1, p = {}) {
  const e = pehmea(v), b = pohjaB(p, ASENNOT.seisoo);
  b.s2 += 3 * e; b.paa += 4 * e;
  kasiMuoto(b, 'E', 3, e, 0, 80); kasiMuoto(b, 'T', 3, e, 0, -80);
  b.zT = lerp(b.zT ?? 0, 1.4, e);
  const k0 = luuranko(ok0(b));
  const d = p.dbg || {};
  const Ge = add(k0.SE, [d.xe ?? 1.1, d.y ?? -1.02]), Gt = add(k0.ST, [d.xt ?? 0.95, d.y ?? -1.02]);
  kasiPaikkaan(b, 'E', Ge, [1, d.h ?? 0.12], e);
  kasiPaikkaan(b, 'T', Gt, [1, d.h ?? 0.12], e);
  return b;
}
// 6b lämmittely tulen (kiukaan luukun) edessä (Niko P64): molemmat kädet auki tulta kohti, kämmenet KÄÄNNETTYNÄ TULTA PÄIN (hahmon eteen, katsesuuntaan; ei ylös, ei katsojaan, ei itseen),
// sormet ylös-eteen, hieman harallaan ja pehmeästi koukussa. Kyynärpäät koukussa lähellä kylkiä, kädet rinnan ja vyötärön välissä noin pään mitan päässä rinnasta.
// Kaksi kättä hieman eri korkeudella ja etäisyydellä, kaukokäsi vähän edempänä. Sivukuvassa kämmen näkyy syrjästä (kapea), kämmenselkä on hahmoon päin. Pää kumartuu hieman tulta kohti.
// Kämmenet eivät ole vastakkain (ei rukous): kummankin normaali on eteen, vain 0,15 sisäänpäin.
function lammittely(v = 1, p = {}) {
  const d = p.dbg || {};
  const e = pehmea(v), b = pohjaB(p, ASENNOT.seisoo), y0 = paaYht(b);
  b.s2 += (d.s2 ?? 3) * e; paaMaailmaan(b, y0, d.yht ?? clamp(y0, 14, 28), e);
  kasiMuoto(b, 'E', d.muoto ?? 3.9, e, 0, 0); kasiMuoto(b, 'T', d.muoto ?? 3.9, e, 0, 0);
  b.zT = lerp(b.zT ?? 0, 1.4, e);
  const k0 = luuranko(ok0(b)), P = paaPisteet(k0), K = kasvot3(P);
  const kasit = [['E', 1, k0.SE, d.xe ?? 0.85, d.ye ?? -1.1], ['T', -1, k0.ST, d.xt ?? 1.0, d.yt ?? -0.92]];
  for (const [sP, r, S, x, y] of kasit) {
    const f3 = K.v(d.et ?? 0.9, d.yl ?? 1, r * (d.ulos ?? 0.12)), n3 = K.v(1, -(d.et ?? 0.9), -r * (d.sis ?? 0.15));   // sormet ylös-eteen, kämmen eteen (tulta kohti)
    kasi3D(b, sP, add(S, [x, y]), f3, n3, e);
  }
  return b;
}
// 7 kämmen pintaan: kämmen litteänä kohteeseen (rigin yksikköinä). p.normaali: 'vaaka' (oletus) = pinnan normaali vaakasuora eli pinta on PYSTY (ovi, aita, seinä),
// 'pysty' = normaali ylös eli pinta on VAAKA (jää, lankku, maa), tai oma vektori [nx, ny]. p.suunta ±1 = normaalin merkki (pysty pinta hahmon edessä: -1, oletus;
// vaakapinta alta: +1, oletus). Kämmen on pinnan suuntainen (sormet pitkin pintaa), kämmenen keskikohta kohteessa. Ulottuvuus: OJENNUS pään mittaa olkapäästä.
function kammenPintaan(v = 1, kohde = [1.5, 4.5], p = {}) {
  const e = pehmea(v), s = puoliP(p), b = pohjaB(p, ASENNOT.seisoo);
  let n;
  if (Array.isArray(p.normaali)) n = nrm(p.normaali);
  else if (p.normaali === 'pysty') n = [0, p.suunta ?? 1];
  else n = [p.suunta ?? -1, 0];
  kaukoEteen(b, s);
  const vaakaPinta = abs(n[1]) > abs(n[0]);
  kasiMuoto(b, s, 5, e, vaakaPinta ? (s === 'E' ? 0.295 : 0.705) : 0, vaakaPinta ? 0 : (s === 'E' ? -84 : 84));
  const t = (p.sormet != null) ? dirA(p.sormet) : (vaakaPinta ? [1, 0] : [0, 1]);   // sormien suunta pinnan suuntaisena (oletus: vaakapinnalla eteen, pystypinnalla ylös)
  const tn = nrm(sub(t, mul(n, dot(t, n))));
  // Kyynärpää on aina koukussa (sisäkulma enintään 120 astetta): jos kohde on kauempana kuin KURKOTUS, käsi jää vajaaksi (ei suoristu) ja puuttuva matka
  // palautetaan asennon kentässä `puuttuu` (rigin yksikköä): kohtaus siirtää vartaloa sen verran kohti pintaa.
  const S0 = (s === 'T' ? luuranko(ok0(b)).ST : luuranko(ok0(b)).SE);
  let tgt = add(kohde, mul(n, 0.07));
  for (let i = 0; i < 6; i++) {
    const bt = { ...b }; kasiPaikkaan(bt, s, tgt, tn, 1);
    const kk = luuranko(bt), W = (s === 'T' ? kk.kT : kk.kE).W, dW = len(sub(W, S0));
    if (dW <= KURKOTUS) break;
    tgt = add(S0, mul(sub(tgt, S0), (KURKOTUS / dW) * 0.99));
  }
  kasiPaikkaan(b, s, tgt, tn, e);
  b.puuttuu = len(sub(add(kohde, mul(n, 0.07)), tgt));
  return b;
}
// Kädet levällä (sivukuvassa lähikäsi taakse, kaukokäsi eteen): molemmat kämmenet alas, käsivarret 10-20 astetta olkalinjan alapuolella, kyynärpää pehmeästi 24 asteen koukussa,
// ranteet rennot (käsi vaipuu hieman alas), molemmat kädet saman muotoiset. Kyynärpään koukistus nostaa kaukokäden kämmentä ja laskee lähikäden kämmentä, joten kaukokäden
// olkavarsi on lähikättä alempana: kämmenten korkeusero jää alle 0,15 pään mittaa.
const LEVALLE = { E: [-78, 24, 10], T: [62, 24, -12] };
// 8 kädet levälle: molemmat kädet sivuille (sivukuvassa lähikäsi taakse, kaukokäsi eteen), kämmenet alas, kevyesti kohoten (K03:n irti-ote, K12:n siivet)
function kadetLevalle(v = 1, p = {}) {
  const e = pehmea(v), b = pohjaB(p, ASENNOT.seisoo);
  b.olat += 0.2 * e;
  b.vE = [lerp(b.vE[0], LEVALLE.E[0], e), lerp(b.vE[1], LEVALLE.E[1], e), lerp(b.vE[2], LEVALLE.E[2], e)];
  b.vT = [lerp(b.vT[0], LEVALLE.T[0], e), lerp(b.vT[1], LEVALLE.T[1], e), lerp(b.vT[2], LEVALLE.T[2], e)];
  kasiMuoto(b, 'E', 5, e, 0.295); kasiMuoto(b, 'T', 5, e, 0.705);
  return b;
}
// 9 nyrkit: kädet nyrkkiin; p.kasi 'E' | 'T' | 'molemmat' (oletus molemmat). Kyynärpäät ovat aina jyrkässä koukussa vartalon lähellä ja nyrkit rinnan edessä
// (ei roikkuvia nyrkkejä, ei ojennettua työntävää kättä): korkeus 0 = nyrkit vatsan/alarinnan edessä jännittyneinä (pidättely), 1 = nyrkit rinnan korkeudella (uhma, taisteluvalmis).
function nyrkit(v = 1, p = {}) {
  // Puristaa kädet nyrkkiin. korkeus 0: kädet vartalon sivuilla hieman irti, kyynärpäät vähän koukussa, nyrkit reisien vieressä (pidättelee).
  // korkeus 1: nyrkit nousevat rinnan eteen lähelle vartaloa, kyynärpäät alhaalla kyljissä (ei ojennettua kättä, ei nyrkkeilyasentoa).
  const e = pehmea(v), b = pohjaB(p, ASENNOT.seisoo), h = clamp(p.korkeus ?? 0, 0, 1);
  const puolet = p.kasi === 'E' ? ['E'] : p.kasi === 'T' ? ['T'] : ['E', 'T'];
  b.s2 += (2 + 3 * h) * e; b.olat = (b.olat || 0) + 0.2 * e;
  for (const s of puolet) {
    kasiMuoto(b, s, 1, e);
    const v0 = b['v' + s] || [0, 8, 0], t = s === 'E' ? [lerp(-8, -12, h), lerp(24, 128, h), 0] : [lerp(2, -12, h), lerp(20, 134, h), 0];
    b['v' + s] = v0.map((x, i) => lerp(x, t[i], e));
  }
  return b;
}
// 10 kanto: kantaa sylissä (halot, airon palat): molemmat kyynärvarret vaakaan vatsan edessä, kämmenet ylös kuorman alla, selkä hieman taakse. Kuorma on kohtauksen
// piirtämä; sen keskikohta on lähi- ja kaukokäden otepisteiden (otePiste) välissä, ja käsien täytyy olla kuorman ALLA.
function kanto(v = 1, p = {}) {
  const e = pehmea(v), b = pohjaB(p, ASENNOT.seisoo);
  b.s1 += -4 * e; b.s2 += -6 * e; b.paa += 6 * e; b.kaula += 4 * e;
  kasiMuoto(b, 'E', 3, e, 0, 78); kasiMuoto(b, 'T', 3, e, 0, -78);
  b.zT = lerp(b.zT ?? 0, 1.4, e);
  const k0 = luuranko(ok0(b));
  kasiPaikkaan(b, 'E', add(k0.SE, [1.18, -1.28]), [1, 0.1], e);
  kasiPaikkaan(b, 'T', add(k0.ST, [1.0, -1.28]), [1, 0.1], e);
  return b;
}
// 11 kuulaKanto (Lasikuula, tuottaja 17.12.2026): 25 cm lasikuula kahdessa kädessä. Kyynärpäät kyljissä, kyynärvarret eteen, kämmenet KUPPINA
// kuulan alaosan ympärillä (muoto 2,6 = ote + kantaa: sormet kaartuvat lasia pitkin), sormet eteen ja hieman sisään. Lähikäsi kuulan lähipuolella
// (sormet lasin alaosan edessä, piirretään kuulan päälle), kaukokäsi kuulan takana (kuula peittää sen; sormenpäät voivat näkyä reunalla).
// p.korkeus 0 = vatsan edessä (kanto) .. 1 = rinnan edessä (nosto, katse lasiin); p.nosto (yks.) = keinutuksen siirtymä ylös; p.sade (0,52 = 25 cm).
// Kuulan keskipiste palautetaan b.kuulaC:nä (rigin koordinaatit); piirraKeho piirtää kuulan, kun asennossa on kuula: 1 ja kuulaPiirto.
// Ei: ojennettu tarjotin, litteät sormet, kädet peräkkäin.
function kuulaKanto(v = 1, p = {}) {
  const e = pehmea(v), b = pohjaB(p, ASENNOT.seisoo), h = clamp(p.korkeus ?? 0, 0, 1), r = p.sade ?? 0.52, ny = p.nosto ?? 0;
  b.s1 += -3 * e; b.s2 += -4 * e; b.paa += 14 * clamp(p.katse ?? 0, 0, 1) * e;   // katse 0..1: pää painuu kuulaa kohti
  const km = p.muoto ?? 2.85, kd = p.d || {};
  kasiMuoto(b, 'E', km, e, 0, 0); kasiMuoto(b, 'T', km, e, 0, 0);
  // peukalo loitonnettuna ja nostettuna kämmenen eteen: lepää pallon kyljellä (kriitikko 17.12.: 'peukaloton laasta')
  for (const pu of ['E', 'T']) { b['kpw' + pu] = lerp(b['kpw' + pu] ?? 0, 1, e); b['kp' + pu] = kd['p' + pu] || [32, 22, 24, 20]; }
  b.zT = lerp(b.zT ?? 0, 1.4, e);
  const k0 = luuranko(ok0(b));
  const G = add(k0.SE, [lerp(1.35, 1.15, h), lerp(-1.45, -0.85, h) + ny]);           // kämmenten keskikohta kuulan pohjan alla
  const C = add(G, [kd.cx ?? 0, (kd.cy ?? 0.8) * r]);
  kasi3D(b, 'E', add(G, [0.02, 0]), kd.fE || [0.9, 0.12, -0.42], kd.nE || [0, 0.9, -0.44], e);
  kasi3D(b, 'T', add(G, kd.gT || [0.18, -0.05]), kd.fT || [0.9, 0.12, 0.42], kd.nT || [0, 0.9, 0.44], e);   // kaukokäden sormenpäät näkyvät lasin etualaosassa: kaksi kättä
  b.kuulaC = C; b.kuulaSade = r;
  return b;
}
// Yhteisten käsitoimintojen siirtymä: asento v = 0 (pohja) -> v = 1 (valmis ele) sekoitetaan sekoitaAsento:lla (nivelkulmien kaari, ei ranteen suoraa liukua)
const ilmeObj = (i) => (typeof i === 'string' ? ILMEET[i] : i);
const kaari = (f) => (v = 1, ...r) => {
  const e = pehmea(v);
  if (e <= 0) return f(0, ...r);
  if (e >= 1) return f(1, ...r);
  const b0 = f(0, ...r), b1 = f(1, ...r), o = sekoitaAsento(b0, b1, e);
  if (b1.ilme !== b0.ilme && b0.ilme && b1.ilme) o.ilme = sekoitaIlme(ilmeObj(b0.ilme), ilmeObj(b1.ilme), e);
  if (b1.puuttuu != null) o.puuttuu = b1.puuttuu * e;
  return o;
};
export const TOIMINNOT = { pyoraily, kirves, soutu, tasapaino, kammen: kammenAsento, kortti: korttiAsento, kirjoitus, korttiTaskuun, puhelin: puhelinAsento, puhelinTaskuun, puhelinPenkilta,
  kasiSilmille: kaari(kasiSilmille), kasiKorvalle: kaari(kasiKorvalle), kadetSuulle: kaari(kadetSuulle), kadetPolvilla: kaari(kadetPolvilla), paaKasiin: kaari(paaKasiin),
  kammenet: kaari(kammenet), lammittely: kaari(lammittely), kammenPintaan: (v = 1, kohde, p = {}) => kaari((u) => kammenPintaan(u, kohde, p))(v), kadetLevalle: kaari(kadetLevalle), nyrkit: kaari(nyrkit), kanto: kaari(kanto), kuulaKanto: kaari(kuulaKanto) };

// ---- esineiden osat (rigin yksikköinä) ----
const ympyra = (C, r, n = 40) => { const o = []; for (let i = 0; i < n; i++) { const t = (i / n) * 2 * PI; o.push([C[0] + r * cos(t), C[1] + r * sin(t)]); } return o; };
const rengasM = (C, r0, r1, n = 72) => { const a = [], b = []; for (let i = 0; i <= n; i++) { const t = (i / n) * 2 * PI; a.push([C[0] + r0 * cos(t), C[1] + r0 * sin(t)]); b.push([C[0] + r1 * cos(t), C[1] + r1 * sin(t)]); } return a.concat(b.reverse()); };
// pyörän putki: suora, päät pyöreät. (Aiemmin putki() kahdella pisteellä: käyrä ampui päissä yli ja rungon liitoksiin jäi piikit; raati 3 ja 4.)
const tanko = (A0, B, w) => { const ax = nrm(sub(B, A0)), n = perp(ax), ps = []; for (let i = 0; i <= 6; i++) { const k = -PI / 2 + PI * i / 6; ps.push(add(B, add(mul(ax, 0.6 * w * cos(k)), mul(n, -w * sin(k))))); }
  for (let i = 0; i <= 6; i++) { const k = PI / 2 + PI * i / 6; ps.push(add(A0, add(mul(ax, 0.6 * w * cos(k)), mul(n, -w * sin(k))))); } return ps; };
function pyoraOsat(vaihe, lod, kv = vaihe) {   // kv = kampien kierros erikseen: taluttaessa renkaat pyörivät, kammet eivät (vapaaratas)
  const P = PYORA, BB = P.keskio, ph = 2 * PI * vaihe, phK = 2 * PI * kv, ps = -ph * P.valitys;
  const pyora = (C) => {
    const n = lod > 0.5 ? 18 : 12, puolat = [];
    for (let i = 0; i < n; i++) { const t = ps + (i / n) * 2 * PI; puolat.push({ pts: nauha([add(C, [0.08 * cos(t + 0.35), 0.08 * sin(t + 0.35)]), add(C, [(P.r - 0.15) * cos(t), (P.r - 0.15) * sin(t)])], () => 0.009), vari: KV.terasV }); }
    return [
      { muoto: [rengasM(C, P.r, P.r - 0.1)], vari: KV.rengas, varjo: KV.rengasV, siirto: 0.03 },
      { muoto: [rengasM(C, P.r - 0.1, P.r - 0.16)], vari: KV.teras, varjo: KV.terasV, siirto: 0.02 },
      { muoto: [ympyra(C, 0.1, 16)], vari: KV.teras, varjo: KV.terasV, siirto: 0.02, viivat: puolat, vapaa: true },
    ];
  };
  const kampi = (puoli) => {
    const Q = poljinKohta(kv, puoli), f = rot([1, 0], -nilkkaKulma(phK + (puoli === 'T' ? PI : 0)) * D), n2 = perp(f);
    const R = (x, y) => add(Q, add(mul(f, x), mul(n2, y)));
    return [{ muoto: [tanko(BB, Q, 0.05)], vari: KV.teras, varjo: KV.terasV, siirto: 0.02 },
      { muoto: [[R(-0.2, -0.04), R(0.2, -0.04), R(0.2, 0.08), R(-0.2, 0.08)]], vari: KV.rengas, varjo: KV.rengasV, siirto: 0.02 }];
  };
  const SC = [-0.78, 3.55], HT0 = [1.95, 3.85], HT1 = [2.12, 3.25], DT = [2.07, 3.42], HA = [2.545, 1.75];
  const runko = [tanko(BB, SC, 0.062), tanko(SC, HT0, 0.055), tanko(DT, BB, 0.07), tanko(HT0, HT1, 0.078), tanko(BB, P.taka, 0.045),
    tanko(P.taka, SC, 0.04), tanko(HT1, HA, 0.05), tanko(HA, P.etu, 0.045)];
  const satula = kayra([[-0.42, 3.93, 1], [-0.75, 3.99], [-1.2, 4.03], [-1.5, 3.99], [-1.53, 3.86, 1], [-1.1, 3.82], [-0.55, 3.86]], true, 4);
  const tanko2 = (pts, w) => nauha(kayra(pts, false, 5), () => w);
  const ohjain = tanko2([[1.9, 4.42], [1.8, 4.6], [1.5, 4.72], [1.2, 4.74], [0.86, 4.7]], 0.04);
  const ohjainT = tanko2([[1.9, 4.42], [1.84, 4.64], [1.56, 4.8], [1.12, 4.83]], 0.04);
  const kahvat = [tanko2([[1.2, 4.74], [0.84, 4.7]], 0.055)], kahvaT = [tanko2([[1.4, 4.82], [1.1, 4.83]], 0.055)];
  const ketju = [nauha([[BB[0], BB[1] + 0.41], [P.taka[0], P.taka[1] + 0.16]], () => 0.022), nauha([[BB[0], BB[1] - 0.41], [P.taka[0], P.taka[1] - 0.16]], () => 0.022)];
  const ratasV = []; { const q = []; for (let i = 0; i <= 32; i++) { const t = (i / 32) * 2 * PI; q.push(add(BB, [0.3 * cos(t), 0.3 * sin(t)])); } ratasV.push({ pts: nauha(q, () => 0.012), vari: KV.terasV }); }
  return [
    [1.25, kampi('T')],
    [1.4, [...pyora(P.taka), ...pyora(P.etu)]],
    [1.42, [{ muoto: [ohjainT], vari: KV.teras, varjo: KV.terasV, siirto: 0.02 }, { muoto: kahvaT, vari: KV.kenka, varjo: KV.kenkaV, siirto: 0.02 }]],
    [1.5, [{ muoto: [tanko(SC, [-0.92, 3.87], 0.04), tanko(HT0, [1.9, 4.42], 0.045), ohjain], vari: KV.teras, varjo: KV.terasV, siirto: 0.02 },
      { muoto: runko, vari: KV.pyora, varjo: KV.pyoraV, siirto: 0.035 },
      { muoto: [satula], vari: KV.kenka, varjo: KV.kenkaV, siirto: 0.05 }, { muoto: kahvat, vari: KV.kenka, varjo: KV.kenkaV, siirto: 0.02 }]],
    [1.55, [{ muoto: ketju, vari: KV.rengas, varjo: KV.rengasV, siirto: 0 }, { muoto: [ympyra(BB, 0.42, 40)], vari: KV.teras, varjo: KV.terasV, siirto: 0.04, viivat: ratasV }]],
    [1.8, kampi('E')],
  ];
}
function kirvesOsat(G, d, katki) {   // G = alempi ote, d = varren suunta kohti terää; terä lyönnin suuntaan (myötäpäivään)
  const n = [d[1], -d[0]], P = (u, t) => add(G, add(mul(d, u), mul(n, t)));
  const L = katki ? 1.25 : 2.56;
  const loppu = katki ? [P(L, -0.05), [...P(L + 0.1, -0.02), 1], [...P(L + 0.01, 0.0), 1], [...P(L + 0.14, 0.025), 1], P(L, 0.055)] : [P(L, -0.06), P(L, 0.06)];
  const varsi = kayra([[...P(-0.38, -0.07), 1], P(-0.28, -0.075), P(0.3, -0.05), P(1.6, -0.055), ...loppu, P(1.6, 0.055), P(0.3, 0.05), P(-0.28, 0.075), [...P(-0.38, 0.07), 1]], true, 4);
  const osat = [{ muoto: [varsi], vari: KV.puu, varjo: KV.puuV, siirto: 0.03 }];
  if (!katki) {
    const ter = kayra([[...P(2.36, -0.2), 1], [...P(2.64, -0.2), 1], P(2.67, 0.1), [...P(2.84, 0.55), 1], P(2.5, 0.68), [...P(2.17, 0.6), 1], P(2.33, 0.1)], true, 4);
    osat.push({ muoto: [ter], vari: KV.veitsi, varjo: KV.veitsiV, siirto: 0.05, oma: true, viivat: [viiva([P(2.22, 0.5), P(2.5, 0.58), P(2.8, 0.48)], 0.02, '#C9CAC4', 0.6)] });
  }
  return osat;
}

// ---------------- geometria-apurit ----------------
function kayra(pts, suljettu = true, n = 5) {   // Catmull-Rom (Hermite); piste [x, y, terava]
  const N = pts.length, out = [];
  if (N < 2) return pts.map((p) => [p[0], p[1]]);
  const P = (i) => (suljettu ? pts[((i % N) + N) % N] : pts[max(0, min(N - 1, i))]);
  const segs = suljettu ? N : N - 1;
  for (let i = 0; i < segs; i++) {
    const p0 = P(i - 1), p1 = P(i), p2 = P(i + 1), p3 = P(i + 2);
    const m1 = p1[2] ? [0, 0] : [(p2[0] - p0[0]) * 0.5, (p2[1] - p0[1]) * 0.5];
    const m2 = p2[2] ? [0, 0] : [(p3[0] - p1[0]) * 0.5, (p3[1] - p1[1]) * 0.5];
    for (let j = 0; j < n; j++) {
      const t = j / n, t2 = t * t, t3 = t2 * t;
      const h00 = 2 * t3 - 3 * t2 + 1, h10 = t3 - 2 * t2 + t, h01 = -2 * t3 + 3 * t2, h11 = t3 - t2;
      out.push([h00 * p1[0] + h10 * m1[0] + h01 * p2[0] + h11 * m2[0], h00 * p1[1] + h10 * m1[1] + h01 * p2[1] + h11 * m2[1]]);
    }
  }
  if (!suljettu) out.push([pts[N - 1][0], pts[N - 1][1]]);
  return out;
}
const ala = (p) => { let s = 0; for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i + 1) % p.length]; s += a[0] * b[1] - b[0] * a[1]; } return s / 2; };
// piste on monikulmion sisällä, kun sisäsyvyys > -m (m > 0 levittää muotoa ulospäin, m < 0 kutistaa sisäänpäin; syvyyspäätös: onko käsi rungon kohdalla)
function lahella(p, poly, m) {
  let sis = false, dmin = 1e9;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const a = poly[i], b = poly[j];
    if ((a[1] > p[1]) !== (b[1] > p[1]) && p[0] < ((b[0] - a[0]) * (p[1] - a[1])) / (b[1] - a[1]) + a[0]) sis = !sis;
    const d = sub(b, a), l2 = dot(d, d) || 1, t = clamp(dot(sub(p, a), d) / l2, 0, 1);
    dmin = min(dmin, len(sub(p, add(a, mul(d, t)))));
  }
  return (sis ? dmin : -dmin) > -m;
}
function ik2(A0, B, l1, l2, puoli) {   // kaksinivelinen IK: palauttaa [keskinivel, pää]
  const d = sub(B, A0), L = clamp(len(d), abs(l1 - l2) + 1e-4, (l1 + l2) * 0.9999), u = nrm(d);
  const al = acos(clamp((l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), -1, 1));
  return [add(A0, mul(rot(u, puoli * al), l1)), add(A0, mul(u, L))];
}
// raajan pala: tasot [s, etu, taka] (s 0..1 A->B, etu > 0 = normaalin puoli, taka < 0), pyöreät päät
function putki(A0, B, tasot, korkki = [0.7, 0.7]) {
  const ax = nrm(sub(B, A0)), n = perp(ax), L = len(sub(B, A0));
  const P = (s, w) => add(A0, add(mul(ax, s * L), mul(n, w)));
  const f = tasot.map(([s, e]) => P(s, e)), t = tasot.map(([s, , b]) => P(s, b)).reverse();
  const a = tasot[0], b = tasot[tasot.length - 1];
  const loppu = add(P(b[0], (b[1] + b[2]) / 2), mul(ax, ((b[1] - b[2]) / 2) * korkki[1]));
  const alku = add(P(a[0], (a[1] + a[2]) / 2), mul(ax, (-(a[1] - a[2]) / 2) * korkki[0]));
  return kayra([...f, loppu, ...t, alku], true, 5);
}
function nelio(A0, B, s0, s1, w) {   // alue raajan akselin ympärillä (vaatteen väriraja)
  const ax = nrm(sub(B, A0)), n = perp(ax), L = len(sub(B, A0));
  const P = (s, ww) => add(A0, add(mul(ax, s * L), mul(n, ww)));
  return [P(s0, w), P(s1, w), P(s1, -w), P(s0, -w)];
}
function hull(pts) {   // Andrew; pts {p, tag}; CCW (y ylös)
  const p = pts.slice().sort((a, b) => a.p[0] - b.p[0] || a.p[1] - b.p[1]);
  const cr = (o, a, b) => (a.p[0] - o.p[0]) * (b.p[1] - o.p[1]) - (a.p[1] - o.p[1]) * (b.p[0] - o.p[0]);
  const lo = []; for (const q of p) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], q) <= 0) lo.pop(); lo.push(q); }
  const up = []; for (let i = p.length - 1; i >= 0; i--) { const q = p[i]; while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], q) <= 0) up.pop(); up.push(q); }
  lo.pop(); up.pop(); return lo.concat(up);
}
const bez = (a, b, c, t) => add(add(mul(a, (1 - t) * (1 - t)), mul(b, 2 * t * (1 - t))), mul(c, t * t));
const bezd = (a, b, c, t) => add(mul(sub(b, a), 2 * (1 - t)), mul(sub(c, b), 2 * t));
function nauha(pts, wf) {   // vaihtuvalevyinen nauha avoimen murtoviivan ympärille; wf(s) = puolileveys
  const n = pts.length; if (n < 2) return [];
  const cum = [0]; for (let i = 1; i < n; i++) cum.push(cum[i - 1] + len(sub(pts[i], pts[i - 1])));
  const T = cum[n - 1] || 1, Lp = [], Rp = [];
  for (let i = 0; i < n; i++) {
    const t = nrm(sub(pts[min(n - 1, i + 1)], pts[max(0, i - 1)])), nn = perp(t), w = wf(cum[i] / T);
    Lp.push(add(pts[i], mul(nn, w))); Rp.push(sub(pts[i], mul(nn, w)));
  }
  return Lp.concat(Rp.reverse());
}
const kapea = (w0, a = 0.15) => (s) => w0 * (a + (1 - a) * sin(PI * clamp(s, 0, 1)));
const viiva = (pts, w, vari = KV.viiva, a = 0.2) => ({ pts: nauha(kayra(pts, false, 4), kapea(w, a)), vari });

/// ---------------- kädet (v3; Niko P43/2 ja P45): kolmiulotteinen käsi, joka piirretään projektiona ----------------
// Käden koordinaatisto: x ranteesta sormiin, y peukalon puoli, z kämmenen puoli (sormet koukistuvat +z:aan). Mitat ovat KS-kertaisia:
// pituus ranteesta keskisormen kärkeen ~0,95 x KS = ~0,8 päänmittaa. Jokaisella sormella on kolme luuta ja kolme niveltä (tyvi, keski, kärki);
// peukalo lähtee kämmenen tyvestä (peukalonhanka) ja kääntyy kämmenen eteen. Sama käsi nähdään kämmenselästä, kämmenestä tai sivusta, kun sitä
// kierretään kyynärvarren akselin ympäri (rho): mikään asento ei ole erikseen piirretty muoto, joten peukalo on aina oikealla puolella.
// Asento = { f: neljän sormen koukistukset [tyvi, keski, kärki] astetta (etusormi -> pikkusormi), s: harotus astetta, p: peukalo [loitonnus
// kämmenen tasossa, nosto kämmenen eteen, tyvinivelen koukistus, kärkinivelen koukistus] }. Asentojen välillä sekoitetaan kulmia.
const RW = 0.12;
const SORMI = [   // B rystynen [x, y], L luiden pituudet, r puolileveys tyvessä ja kärjessä
  { B: [0.5, 0.116], L: [0.19, 0.115, 0.09], r: [0.05, 0.041] },
  { B: [0.52, 0.04], L: [0.21, 0.125, 0.095], r: [0.051, 0.042] },
  { B: [0.5, -0.036], L: [0.195, 0.115, 0.09], r: [0.049, 0.04] },
  { B: [0.455, -0.106], L: [0.15, 0.09, 0.078], r: [0.044, 0.036] },
];
const PEUKALO = { B: [0.08, 0.095, 0.03], L: [0.2, 0.135, 0.11], r: [0.075, 0.06, 0.053, 0.045] };
const KAMMEN = [[-0.08, -0.12], [0.03, -0.126], [0.2, -0.148], [0.36, -0.154], [0.45, -0.146], [0.485, -0.11], [0.52, -0.04], [0.545, 0.03], [0.54, 0.1],
  [0.515, 0.155], [0.44, 0.166], [0.3, 0.162], [0.16, 0.15], [0.03, 0.128], [-0.08, 0.12]];
const KA = (f, s, p) => ({ f, s, p });
const KASIT = [
  // 0 riippuva / rento: sormet hieman koukussa, pikkusormea kohti enemmän; peukalo etusormen vieressä hieman kämmenen edessä
  KA([[12, 22, 12], [16, 26, 14], [20, 30, 16], [26, 34, 18]], [4, 0, -3, -8], [24, 20, 12, 14]),
  // 1 nyrkki: sormet kiertyneet kämmeneen, peukalo sormien päällä
  KA([[78, 100, 62], [80, 102, 64], [82, 102, 64], [84, 100, 62]], [2, 0, -1, -3], [10, 56, 40, 55]),
  // 2 ote: sormet kiertyvät esineen ympäri (esine ~0.38, 0.03), peukalo esineen toisella puolella
  KA([[56, 78, 44], [58, 80, 45], [60, 80, 45], [62, 78, 44]], [3, 0, -2, -5], [16, 52, 26, 38]),
  // 3 kämmen ylös (kantaa): sormet yhdessä, kevyesti kaarella, peukalo kämmenen vieressä
  KA([[8, 14, 8], [10, 16, 9], [12, 17, 9], [15, 18, 10]], [3, 0, -2, -5], [22, 12, 8, 8]),
  // 4 auki: sormet suorina ja harallaan, peukalo irti
  KA([[2, 4, 2], [2, 4, 2], [3, 5, 3], [4, 6, 3]], [12, 3, -6, -16], [52, 8, 0, 6]),
  // 5 lattea: kämmen pintaa vasten
  KA([[0, 3, 2], [0, 3, 2], [0, 3, 2], [1, 4, 2]], [7, 1, -4, -11], [32, 2, 4, 6]),
  // 6 sormenpäät: sormet kaarella, kärjet painavat pintaa (pitää paperia paikallaan), peukalo etusormen vieressä
  KA([[20, 16, 6], [22, 17, 7], [24, 18, 7], [26, 18, 8]], [5, 1, -3, -8], [16, 10, 6, 6]),
];
// kynäote: peukalo, etusormi ja keskisormi puristavat kynää; nimetön ja pikkusormi koukussa niiden alla. Kynä lepää etusormen tyven päällä.
const KYNAOTE = KA([[34, 46, 16], [44, 56, 24], [62, 80, 42], [68, 86, 46]], [0, 0, 0, -2], [18, 48, 26, 24]);
export const KYNA_PITUUS = 0.8;
const kaL = (a, b, f) => ({ f: a.f.map((v, i) => v.map((x, j) => lerp(x, b.f[i][j], f))), s: a.s.map((x, i) => lerp(x, b.s[i], f)), p: a.p.map((x, i) => lerp(x, b.p[i], f)) });
// km on voimassa vain, jos se vastaa asennon numeerista muotoa (jos joku on muuttanut k:ta jälkeenpäin, numero voittaa)
function kmKelpaa(a, puoli) {
  const w = a['km' + puoli]; if (!Array.isArray(w)) return null;
  let m = 0, sum = 0; for (let i = 0; i < 6; i++) { m += w[i] * i; sum += w[i]; }
  return abs(sum - 1) < 0.01 && abs(m - (a['k' + puoli] ?? 0)) < 0.02 ? w : null;
}
function asentoPainoista(w, kyna = 0) {
  let res = null, acc = 0;
  for (let i = 0; i < 6; i++) if (w[i] > 1e-4) { acc += w[i]; res = res ? kaL(res, KASIT[min(i, KASIT.length - 1)], w[i] / acc) : KASIT[min(i, KASIT.length - 1)]; }
  res = res || KASIT[0];
  return kyna > 0 ? kaL(res, KYNAOTE, clamp(kyna, 0, 1)) : res;
}
function kasiAsento(k, kyna = 0) {
  const i = clamp(Math.floor(k), 0, KASIT.length - 1), j = min(i + 1, KASIT.length - 1), f = clamp(k - i, 0, 1);
  const a = f > 0 ? kaL(KASIT[i], KASIT[j], f) : KASIT[i];
  return kyna > 0 ? kaL(a, KYNAOTE, clamp(kyna, 0, 1)) : a;
}
function peukalo3(p) {   // peukalon nivelpisteet käden koordinaateissa: tyvi (hanka), tyvinivel, kärkinivel, kärki
  const T = PEUKALO, a = p[0] * D, e = p[1] * D;
  const a3 = (u, v, s) => [u[0] + v[0] * s, u[1] + v[1] * s, u[2] + v[2] * s];
  let d = [cos(a) * cos(e), sin(a) * cos(e), sin(e)];
  let g = [0.3, -0.72, 0.62];
  { const gd = g[0] * d[0] + g[1] * d[1] + g[2] * d[2]; g = a3(g, d, -gd); const gl = hypot(g[0], g[1], g[2]) || 1; g = [g[0] / gl, g[1] / gl, g[2] / gl]; }
  const pts = [T.B, a3(T.B, d, T.L[0])];
  for (const [f, L] of [[p[2], T.L[1]], [p[3], T.L[2]]]) {
    const c = cos(f * D), s = sin(f * D), d2 = [d[0] * c + g[0] * s, d[1] * c + g[1] * s, d[2] * c + g[2] * s];
    g = [g[0] * c - d[0] * s, g[1] * c - d[1] * s, g[2] * c - d[2] * s]; d = d2;
    pts.push(a3(pts[pts.length - 1], d, L));
  }
  return pts;
}
function sormi3(i, fl, spAste) {   // sormen nivelpisteet: rystynen, keskinivel, kärkinivel, kärki
  const F = SORMI[i], sp = spAste * D, cs = cos(sp), ss = sin(sp);
  let th = 0, p = [F.B[0], F.B[1], 0];
  const pts = [p];
  for (let j = 0; j < 3; j++) { th += fl[j] * D; p = [p[0] + F.L[j] * cos(th) * cs, p[1] + F.L[j] * cos(th) * ss, p[2] + F.L[j] * sin(th)]; pts.push(p); }
  return pts;
}
// peukalon kulmat haetaan niin, että kärki osuu annettuun kohtaan (käden koordinaateissa): peukalo ei jää ilmaan eikä mene sormien läpi
function peukaloKohteeseen(kohde) {
  let paras = 1e9, pp = null;
  for (let a = 0; a <= 50; a += 5) for (let e = 15; e <= 85; e += 5) for (let f1 = 0; f1 <= 66; f1 += 6) for (let f2 = 5; f2 <= 65; f2 += 10) {
    const q = peukalo3([a, e, f1, f2])[3], dd = hypot(q[0] - kohde[0], q[1] - kohde[1], q[2] - kohde[2]) + 0.0006 * abs(f2 - f1 * 0.8);
    if (dd < paras) { paras = dd; pp = [a, e, f1, f2]; }
  }
  return pp;
}
{
  const ek = sormi3(0, KYNAOTE.f[0], KYNAOTE.s[0])[3];
  KYNAOTE.p = peukaloKohteeseen([ek[0] - 0.035, ek[1] + 0.055, ek[2] + 0.035]);   // kynäote: peukalon kärki kynällä etusormen kärjen vieressä
  for (const i of [1, 2]) {   // nyrkki ja ote: peukalon kärki etu- ja keskisormen keskiluiden päällä (kämmenen puolella)
    const e2 = sormi3(0, KASIT[i].f[0], KASIT[i].s[0]), m2 = sormi3(1, KASIT[i].f[1], KASIT[i].s[1]);
    KASIT[i].p = peukaloKohteeseen([(e2[1][0] + e2[2][0] + m2[1][0] + m2[2][0]) / 4 - 0.02, (e2[1][1] + m2[1][1]) / 2 + 0.01, (e2[1][2] + e2[2][2]) / 2 + 0.1]);
  }
}
function kapseli(A0, B, ra, rb, n = 5) {   // kahden nivelen välinen luu: pyöreät päät, kapenee
  const d = sub(B, A0), L = len(d), u = L > 1e-5 ? mul(d, 1 / L) : [1, 0], nn = perp(u), out = [];
  for (let i = 0; i <= n; i++) { const t = -PI / 2 + (PI * i) / n; out.push(add(B, add(mul(u, rb * cos(t)), mul(nn, rb * sin(t))))); }
  for (let i = 0; i <= n; i++) { const t = PI / 2 + (PI * i) / n; out.push(add(A0, add(mul(u, ra * cos(t)), mul(nn, ra * sin(t))))); }
  return out;
}
// käsi käden omassa kuvatasossa [x, Y]: rho = kierto kyynärvarren akselin ympäri (0 = peukalo +Y:ssä), pz = +1 kun rho 0:ssa näkyy kämmen
// (kaukokäsi), -1 kun kämmenselkä (lähikäsi). Palauttaa kämmenen, osat (sormet, peukalo, kynä; syv = syvyys katsojaa kohti) ja kärkipisteet.
function kasi3(as, rho = 0, pz = 1, kyna = 0, kynaMitta = 1, m3 = null) {
  const cr = cos(rho), sr = sin(rho);
  const pr0 = (q) => [q[0], q[1] * cr - pz * q[2] * sr, q[1] * sr + pz * q[2] * cr];
  // m3 = { f, n, hx, hy, w }: sormien suunta f ja kämmenen normaali n kuvan 3D-koordinaateissa; peukalon puoli t seuraa kätisyydestä (kaukokäsi = vasen, lähikäsi = oikea).
  let pr = pr0;
  if (m3 && m3.w > 0.001) {
    const F = m3.f, N = m3.n, c = [N[1] * F[2] - N[2] * F[1], N[2] * F[0] - N[0] * F[2], N[0] * F[1] - N[1] * F[0]], T = pz > 0 ? c : [-c[0], -c[1], -c[2]];
    pr = (q) => { const o = pr0(q), X = q[0] * F[0] + q[1] * T[0] + q[2] * N[0], Y = q[0] * F[1] + q[1] * T[1] + q[2] * N[1], Z = q[0] * F[2] + q[1] * T[2] + q[2] * N[2];
      const n3 = [X * m3.hx[0] + Y * m3.hx[1], X * m3.hy[0] + Y * m3.hy[1], Z]; return [lerp(o[0], n3[0], m3.w), lerp(o[1], n3[1], m3.w), lerp(o[2], n3[2], m3.w)]; };
  }
  const osat = [], karjet = [], P3 = {};
  SORMI.forEach((F, i) => {
    const c3 = sormi3(i, as.f[i], as.s[i]), pts = [[F.B[0] - 0.06, F.B[1], 0], ...c3];
    const q = pts.map(pr), r = [F.r[0], F.r[0], lerp(F.r[0], F.r[1], 0.45), lerp(F.r[0], F.r[1], 0.8), F.r[1]];
    osat.push({ muoto: [0, 1, 2, 3].map((j) => kapseli(q[j], q[j + 1], r[j], r[j + 1])), syv: (q[2][2] + q[3][2] + q[4][2]) / 3, tyvi: [q[0][0], q[0][1]], r: r[0] });
    karjet.push([q[4][0], q[4][1]]);
    if (i === 0) { P3.etuK = pts[4]; P3.etuT = pts[1]; }
  });
  const pe = peukalo3(as.p);
  {
    const T = PEUKALO, q = pe.map(pr);
    osat.push({ muoto: [0, 1, 2].map((j) => kapseli(q[j], q[j + 1], T.r[j], T.r[j + 1])), syv: (q[1][2] + q[2][2] + q[3][2]) / 3, tyvi: [q[0][0], q[0][1]], r: T.r[0] * 0.8, peukalo: true });
    karjet.push([q[3][0], q[3][1]]);
    P3.peuK = pe[3];
  }
  // kämmen: laatta, joka on tyvestä paksumpi (peukalon ja pikkusormen puoleiset lihakset) ja ohenee rystysiin; ranne on pyöreä.
  // Peukalonhanka: peukalon tyviluun ja etusormen rystysen välinen iho kuuluu kämmeneen (peukalo ei ole irrallinen tikku).
  const hp = [], lisaa = (q3) => { const q = pr(q3); hp.push({ p: [q[0], q[1]] }); };
  for (const [x, y] of KAMMEN) { const t = lerp(0.082, 0.05, clamp(x / 0.5, 0, 1)); lisaa([x, y, -t * 0.75]); lisaa([x, y, t]); }
  for (const x of [-0.08, 0.04]) for (let i = 0; i < 10; i++) { const w = (i / 10) * 2 * PI; lisaa([x, RW * cos(w), 0.092 * sin(w)]); }
  { const m = pe[1], h = [lerp(pe[0][0], m[0], 0.8), lerp(pe[0][1], m[1], 0.8), lerp(pe[0][2], m[2], 0.8)], rr = PEUKALO.r[1] * 0.75;
    for (let i = 0; i < 8; i++) { const w = (i / 8) * 2 * PI; lisaa([h[0] + rr * cos(w), h[1] + rr * sin(w), h[2]]); lisaa([h[0], h[1] + rr * cos(w), h[2] + rr * sin(w)]); } }
  const kammen = hull(hp).map((h) => h.p);
  let kynaO = null;
  if (kyna > 0.5) {   // kynä: puristuskohdasta (peukalon ja etusormen kärkien väli) etusormen tyven yli taakse; kärki puristuskohdan edessä
    const P = [0, 1, 2].map((i) => (P3.etuK[i] + P3.peuK[i]) / 2), Wb = [P3.etuT[0] - 0.13, P3.etuT[1] + 0.07, P3.etuT[2] - 0.04];
    let u = [P[0] - Wb[0], P[1] - Wb[1], P[2] - Wb[2]]; const ul = hypot(u[0], u[1], u[2]) || 1; u = [u[0] / ul, u[1] / ul, u[2] / ul];
    const tip = [P[0] + u[0] * 0.15, P[1] + u[1] * 0.15, P[2] + u[2] * 0.15], Lp = lerp(0.2, KYNA_PITUUS, clamp(kynaMitta, 0, 1));
    const pera = [tip[0] - u[0] * Lp, tip[1] - u[1] * Lp, tip[2] - u[2] * Lp];
    const qt = pr(tip), qp = pr(pera);
    kynaO = { karki: [qt[0], qt[1]], pera: [qp[0], qp[1]], syv: pr(P)[2] - 0.02 };
    osat.push({ kyna: kynaO, syv: kynaO.syv });
  }
  return { kammen, osat, karjet, kyna: kynaO };
}
// kynän kärjen ja sormenpäiden paikat käden kuvatasossa (x KS = pään mittoja): toiminnot asettavat ranteen näiden mukaan
function kasiPisteet(muoto, puoli, kierto = 0, kyna = 0) {
  const K3 = kasi3(kasiAsento(muoto, kyna), kierto * D, puoli === 'E' ? -1 : 1, kyna);
  return { karki: K3.kyna ? K3.kyna.karki : null, karjet: K3.karjet };
}
// käden osat rigin yksiköiksi. H2: käden kuvataso -> rigin koordinaatit; rpx = sormen puolileveys ruudulla (px): pienenä sormien omat
// ääriviivat häipyvät ja käsi on yksi siluetti, isona jokainen sormi piirtyy erikseen.
function kasiYksikot(K3, H2, rpx) {
  const lwK = clamp((rpx - 1.5) / 1.7, 0, 1), sv = 0.035 * lwK;
  const osa = (o) => {
    if (o.kyna) {
      const tip = H2(o.kyna.karki), pe = H2(o.kyna.pera), d = nrm(sub(tip, pe)), nn = perp(d), pw = 0.026, Lp = len(sub(tip, pe));
      const Pq = (u, w2) => add(tip, add(mul(d, -u), mul(nn, w2))), kk = min(0.11, Lp * 0.5);
      return [{ muoto: [[Pq(kk, pw), Pq(Lp, pw), Pq(Lp, -pw), Pq(kk, -pw)]], vari: '#C08A46', varjo: '#8E6230', siirto: 0.012, oma: true },
        { muoto: [[Pq(kk, pw), Pq(kk, -pw), Pq(0, 0)]], vari: '#E6D2A8', varjo: '#BFA57A', siirto: 0.01, oma: true },          // teroitettu puu
        { muoto: [[Pq(0.036, pw * 0.36), Pq(0.036, -pw * 0.36), Pq(0, 0)]], vari: '#2B2F3C', varjo: '#2B2F3C', siirto: 0, oma: true }];   // lyijy
    }
    return [{ muoto: o.muoto.map((p) => p.map(H2)), vari: KV.iho, varjo: KV.ihoV, siirto: sv, oma: true, lwK }];
  };
  const taka = K3.osat.filter((o) => o.syv <= 0.03).sort((a, b) => a.syv - b.syv), etu = K3.osat.filter((o) => o.syv > 0.03).sort((a, b) => a.syv - b.syv);
  const mk = len(sub(H2([1, 0]), H2([0, 0])));
  const hitsi = (o) => (o.kyna ? [] : [{ muoto: [ympyra(H2(o.tyvi), o.r * 0.9 * mk, 12)], vari: KV.iho }]);
  return { massa: K3.kammen.map(H2), taka: taka.flatMap(osa), etu: etu.flatMap((o) => [...osa(o), ...hitsi(o)]) };
}
// ranteen taite piirrossa: käden kulma kyynärvarteen rajataan pehmeästi (alle RANNE_POLVI ei muutu, raja RANNE_RAJA)
const RANNE_RAJA = 70, RANNE_POLVI = 50;
function ranneKulma(fd, hx) {
  const a = Math.atan2(fd[0] * hx[1] - fd[1] * hx[0], dot(fd, hx)) / D, aa = abs(a);
  const b = aa <= RANNE_POLVI ? aa : RANNE_POLVI + (RANNE_RAJA - RANNE_POLVI) * Math.tanh((aa - RANNE_POLVI) / (RANNE_RAJA - RANNE_POLVI));
  const hx2 = rot(fd, Math.sign(a) * b * D);
  return { hx: hx2, hy: perp(hx2), yli: aa - b };
}

// ---------------- luuranko ----------------
function luuranko(a0) {
  const a = muunna(a0);
  const k = { a };
  const lk = a.lk * D;
  const hoE = rot([-0.08, -0.1], lk), hoT = rot([0.09, -0.08], lk);
  const jalka = (j) => { const fx = rot([1, 0], -j[2] * D); return { A: [j[0], j[1]], fx, fy: perp(fx) }; };
  k.fE = jalka(a.jE); k.fT = jalka(a.jT);
  let P0 = [a.lx, a.ly];
  const R = (REIS + SAARI) * 0.998;
  // Lantion lasku = pehmeä maksimi (0, tarve E, tarve T): kova max antoi lantion nopeuteen kulman, kun hallitseva jalka vaihtuu,
  // ja suoran jalan polvi (IK:n neliöjuuriherkkyys) ponnahti siitä. Ero kovaan maksimiin alle 1,1 * PEHMEA_LASKU.
  const PEHMEA_LASKU = 0.025;
  let dy = 1;   // exp(0 / PEHMEA_LASKU)
  for (const [ho, f] of [[hoE, k.fE], [hoT, k.fT]]) {
    const hx = P0[0] + ho[0], hy = P0[1] + ho[1], dx = hx - f.A[0];
    if (abs(dx) < R) { const need = hy - f.A[1] - sqrt(R * R - dx * dx); dy += Math.exp(clamp(need / PEHMEA_LASKU, -60, 60)); }
  }
  dy = PEHMEA_LASKU * Math.log(dy);
  P0 = [P0[0], P0[1] - dy];
  k.P0 = P0; k.HE = add(P0, hoE); k.HT = add(P0, hoT);
  [k.KE, k.AE] = ik2(k.HE, k.fE.A, REIS, SAARI, 1);
  [k.KT, k.AT] = ik2(k.HT, k.fT.A, REIS, SAARI, 1);
  k.u1 = dirV(a.s1); k.P1 = add(P0, mul(k.u1, SELKA1));
  k.u2 = dirV(a.s2); k.P2 = add(k.P1, mul(k.u2, SELKA2));
  k.f2 = [k.u2[1], -k.u2[0]];
  k.un = dirV(a.kaula); k.N = add(k.P2, mul(k.un, KAULA));
  k.hu = dirV(a.paa); k.hf = [k.hu[1], -k.hu[0]];
  k.C = (x, y) => add(k.P2, add(mul(k.f2, x), mul(k.u2, y)));
  const oe = a.olkaEteen, selin = a.selin > 0.5, olE = a.olat + (a.olatE || 0), olT = a.olat + (a.olatT || 0);
  k.SE = selin ? k.C(0.4 + oe, -0.23 + 0.16 * olE) : k.C(-0.46 + oe, -0.21 + 0.16 * olE);
  k.ST = selin ? k.C(-0.46 + oe, -0.25 + 0.16 * olT) : k.C(0.4 + oe, -0.25 + 0.16 * olT);
  k.suu = add(k.N, add(mul(k.hf, 0.31), mul(k.hu, 0.33)));
  const kasi = (S, v0, ik, ikK, lo = 0, lk = 0) => {
    const OLKA = OLKA0 * (1 - clamp(lo || 0, 0, 0.85)), KYYNAR = KYYNAR0 * (1 - clamp(lk || 0, 0, 0.85));
    const v = [v0[0], max(v0[1], 0), v0[2]];   // kyynärpää taipuu vain koukistussuuntaan (ei yliojennusta FK:ssa; IK:ssa suunta on kiinteä)
    let E = add(S, mul(dirA(v[0]), OLKA));
    let W = add(E, mul(dirA(v[0] + v[1]), KYYNAR));
    let hx = dirA(v[0] + v[1] + v[2]);
    const w = clamp((ik ? ik.w : ikK[3]) || 0, 0, 1);   // IK-paino 0..1 (yli 1 venyttäisi kohdetta; NaN = ei IK:ta)
    if (w > 0) {
      const Wt = ik ? ik.W : [ikK[0], ikK[1]], hk = ik ? ik.hx : dirA(ikK[2]);
      [E, W] = ik2(S, lerp2(W, Wt, w), OLKA, KYYNAR, -1);
      hx = nrm(lerp2(hx, hk, w));
    }
    { const hr = ranneKulma(nrm(sub(W, E)), hx).hx, vap = clamp((lk || 0) / 0.4, 0, 1); hx = nrm(lerp2(hr, hx, vap)); }   // ranne ei taitu yli rajan (Niko P43/2, P45): käsi seuraa kyynärvartta, ranteen kulma ei työnny ulos hihasta
    return { S, E, W, hx, hy: perp(hx) };
  };
  let ikT = null;
  if (a.torvi > 0.01) {   // torvi suulla: kaukokäden ote torvessa (IK)
    const d = [cos(a.torviKulma * D), sin(a.torviKulma * D)];
    const G = add(k.suu, mul(d, 0.62)), hx = perp(d);
    ikT = { W: sub(G, mul(hx, 0.38 * KS)), hx, w: clamp(a.torvi, 0, 1) };
    k.torviS = { M: add(k.suu, mul(d, 0.03)), d };
  }
  k.kE = kasi(k.SE, a.vE, null, a.ikE, a.lyhE, a.lyhKE); k.kT = kasi(k.ST, a.vT, ikT, a.ikT, a.lyhT, a.lyhKT);
  return k;
}

// ---------------- osat ----------------
// osa: {muoto: [monikulmio...] (yhdiste), vari, varjo, siirto (kova varjo = muoto ∖ valoa kohti siirretty muoto),
//       alue: [monikulmio...] (värialue muodon sisällä, esim. hiha), oma: oma ääriviiva, viivat: [{pts, vari}], vapaa: viivoja ei leikata}
function jalkaOsat(k, puoli, lod) {
  const H = puoli === 'E' ? k.HE : k.HT, K = puoli === 'E' ? k.KE : k.KT, Aa = puoli === 'E' ? k.AE : k.AT, f = puoli === 'E' ? k.fE : k.fT;
  const selin = k.a.selin > 0.5;
  // Jalka on YKSI monikulmio: etureuna lantiosta polven ulkokulman kautta nilkkaan, takareuna nilkasta polvitaipeen
  // (reunojen leikkauspiste) kautta lantioon. Taivutuksessa polvi on ääriviivan (viistetty) kulma, ei pallo.
  const WK = 0.235;
  const TR = [[-0.06, 0.37, -0.4], [0.25, 0.4, -0.36], [0.6, 0.33, -0.3], [0.88, 0.26, -0.25], [1.0, WK, -WK]];
  const TS = [[0.0, WK, -WK], [0.14, 0.205, -0.27], [0.34, 0.19, -0.305], [0.6, 0.16, -0.23], [0.86, 0.13, -0.15], [1.0, 0.13, -0.15]];
  const ax1 = nrm(sub(K, H)), ax = nrm(sub(Aa, K)), n1 = perp(ax1), n = perp(ax), L = len(sub(Aa, K)), L1 = len(sub(K, H));
  const P1 = (s, w) => add(H, add(mul(ax1, s * L1), mul(n1, w)));
  const P = (s, w) => add(K, add(mul(ax, s * L), mul(n, w)));
  const taivu = acos(clamp(dot(ax1, ax), -1, 1));   // polven taivutus (rad)
  const bis = nrm(add(add(n1, n), sub(ax1, ax)));
  const kulma = add(K, mul(bis, WK / max(cos(taivu / 2), 0.7)));
  const e1 = add(K, mul(n1, WK)), e2 = add(K, mul(n, WK));
  const k1 = lerp2(e1, kulma, 0.8), k2 = lerp2(e2, kulma, 0.8);
  const polvi = [K, e1, k1, k2, e2];
  const muoto = [(() => {
    const etu = TR.slice(0, -1).map(([s, w]) => P1(s, w));
    if (taivu < 0.2) etu.push(lerp2(k1, k2, 0.5)); else etu.push(e1, [...k1, 1], [...k2, 1], e2);
    etu.push(...TS.slice(1).map(([s, w]) => P(s, w)));
    const b = TS[TS.length - 1], a0 = TR[0];
    const nilkka = add(P(b[0], (b[1] + b[2]) / 2), mul(ax, ((b[1] - b[2]) / 2) * 0.4));
    const lantio = add(P1(a0[0], (a0[1] + a0[2]) / 2), mul(ax1, (-(a0[1] - a0[2]) / 2) * 0.5));
    // takareunat ja polvitaive: ensimmäinen leikkaus reiden ja säären takareunan välillä
    const B1 = TR.map(([s, , w]) => P1(s, w)), B2 = TS.map(([s, , w]) => P(s, w));
    let X = null, iX = B1.length - 1, jX = 0;
    const leikkaa = (p, p2, q, q2) => {
      const r = sub(p2, p), sv = sub(q2, q), den = r[0] * sv[1] - r[1] * sv[0];
      if (abs(den) < 1e-9) return null;
      const qp = sub(q, p), t = (qp[0] * sv[1] - qp[1] * sv[0]) / den, u2 = (qp[0] * r[1] - qp[1] * r[0]) / den;
      return t >= 0 && t <= 1 && u2 >= 0 && u2 <= 1 ? add(p, mul(r, t)) : null;
    };
    haku: for (let j = 0; j < B2.length - 1; j++) for (let i = B1.length - 2; i >= 0; i--) {
      const x = leikkaa(B1[i], B1[i + 1], B2[j], B2[j + 1]);
      if (x) { X = x; iX = i; jX = j + 1; break haku; }
    }
    const taka = B2.slice(jX).reverse();
    if (X) taka.push([...X, 1]); else if (len(sub(B2[0], B1[B1.length - 1])) > 0.03) taka.push(lerp2(B2[0], B1[B1.length - 1], 0.5));
    taka.push(...B1.slice(0, X ? iX + 1 : B1.length - 1).reverse());
    return kayra([...etu, nilkka, ...taka, lantio], true, 5);
  })()];
  const reisi = putki(H, K, TR, [0.5, 0]);   // vain housun värialueeksi
  const wF = (s) => (s < 0.34 ? lerp(0.205, 0.19, s / 0.34) : lerp(0.19, 0.13, clamp((s - 0.34) / 0.52, 0, 1)));
  const wB = (s) => (s < 0.34 ? -lerp(0.25, 0.305, s / 0.34) : -lerp(0.305, 0.15, clamp((s - 0.34) / 0.52, 0, 1)));
  const M = k.moderni;
  const raidat = [];
  const RS = M ? (lod > 0.5 ? [0.64, 0.71, 0.78] : [0.7]) : (lod > 0.5 ? [0.27, 0.4, 0.53, 0.66, 0.79] : [0.4, 0.66]);
  for (const s of RS) raidat.push(viiva([P(s, wB(s) * 1.1), P(s + 0.02, (wF(s) + wB(s)) / 2), P(s, wF(s) * 1.1)], lod > 0.5 ? 0.017 : 0.028, KV.sukkaRaita, 0.9));
  // kalevala: housunlahje helman alta polven yli sukan suuhun (sukka lahkeen päällä) + säärinauha.
  // moderni: kapeat housut, lahje käännetty säären puoliväliin, jolloin raidallinen sukka näkyy lahkeen ja kengän välissä.
  const SG = M ? 0.58 : 0.19;
  const housuAlue = [reisi, polvi, nelio(K, Aa, -0.35, SG, 0.5)];
  const nauhaV = M ? [] : [viiva([P(SG, wB(SG) * 1.2), P(SG + 0.012, (wF(SG) + wB(SG)) / 2), P(SG, wF(SG) * 1.2)], 0.034, KV.vyo, 0.95)];
  // polven alapinta varjossa (pieni taso kulman alla), vain taivutetussa polvessa
  const tv = clamp((taivu - 0.3) / 0.6, 0, 1);
  const polviVarjo = tv > 0 ? [[lerp2(k1, k2, 0.45), k2, add(e2, mul(ax, 0.2 * tv)), add(K, add(mul(n, WK * 0.3), mul(ax, 0.1 * tv)))]] : null;
  const osat = [
    { muoto, vari: KV.sukka, varjo: KV.sukkaV, siirto: 0.17, viivat: raidat },
    { muoto, alue: housuAlue, alueVarjo: false, vari: M ? KV.housuM : KV.housu, varjo: M ? KV.housuMV : KV.housuV, siirto: 0.2, viivat: nauhaV, varjoLisa: polviVarjo },
  ];
  if (M) {   // lahkeen käänne: nauha hieman säärtä leveämpi, oma ääriviiva
    const s0 = SG - 0.1, s1 = SG;
    const kaanne = kayra([[...P(s0, wF(s0) + 0.03), 1], [...P(s1, wF(s1) + 0.035), 1], [...P(s1, wB(s1) - 0.035), 1], [...P(s0, wB(s0) - 0.03), 1]], true, 2);
    osat.push({ muoto: [kaanne], vari: KV.housuM, varjo: KV.housuMV, siirto: 0.08, oma: true,
      viivat: [viiva([P(s0 + 0.05, wB(s0) - 0.02), P(s0 + 0.055, (wF(s0) + wB(s0)) / 2), P(s0 + 0.05, wF(s0) + 0.02)], 0.01, KV.housuMV, 0.5)] });
  }
  // kenkä (lapikas, nokka hieman ylös), oma ääriviiva; selin kärki lyhenee (jalkaterä poispäin)
  const sk = selin ? 0.72 : 1;
  const F = (x, y) => add(Aa, add(mul(f.fx, x > 0 ? x * sk : x), mul(f.fy, y)));
  if (M) {   // nahkainen vaelluskenkä: varsi nilkan yli, pehmustettu suu, tumma pohja, nauhoitus; pituus 1,04 H
    const kg = kayra([[-0.17, 0.28], [-0.23, 0.11], [-0.25, -0.1], [-0.25, -0.25], [-0.22, -0.32, 1], [0.2, -0.32], [0.58, -0.32], [0.75, -0.3], [0.8, -0.215, 1],
      [0.74, -0.14], [0.56, -0.09], [0.36, -0.01], [0.23, 0.11], [0.19, 0.25, 1], [0.0, 0.29]].map(([x, y, t]) => [...F(x, y), t]), true, 5);
    const pohja = [F(-0.4, -0.25), F(1.0, -0.25), F(1.0, -0.5), F(-0.4, -0.5)];
    const kv = [viiva([F(-0.2, 0.2), F(0.0, 0.22), F(0.2, 0.2)], 0.012, KV.saapasV, 0.5)];
    if (lod > 0.4) for (let i = 0; i < 3; i++) { const x = 0.2 + 0.09 * i, y = 0.16 - 0.08 * i; kv.push(viiva([F(x - 0.06, y - 0.04), F(x, y), F(x + 0.05, y + 0.05)], 0.011, KV.saapasV, 0.4)); }
    kv.push(viiva([F(-0.22, -0.05), F(0.25, -0.12), F(0.75, -0.2)], 0.01, KV.saapasV, 0.3));
    osat.push({ muoto: [kg], vari: KV.saapas, varjo: KV.saapasV, siirto: 0.1, oma: true, viivat: kv });
    osat.push({ muoto: [kg], alue: [pohja], alueVarjo: false, vari: KV.pohja, varjo: KV.pohja, siirto: 0 });
    return osat;
  }
  // k5: pituus 1,05 pään mittaa (kanta -0.245 .. kärki 0.81), matalampi rinta ja kapeampi kärki
  const kenka = kayra([[-0.15, 0.12], [-0.22, 0.0], [-0.245, -0.18], [-0.205, -0.29, 1], [0.1, -0.3], [0.52, -0.3], [0.72, -0.275], [0.81, -0.205, 1], [0.68, -0.17], [0.44, -0.105], [0.22, 0.01], [0.13, 0.12]].map(([x, y, t]) => [...F(x, y), t]), true, 5);
  const kv = [viiva([F(-0.19, -0.225), F(0.3, -0.24), F(0.7, -0.225)], 0.011, KV.kenkaV, 0.6)];
  if (lod > 0.5) kv.push(viiva([F(-0.08, 0.08), F(0.02, -0.03), F(0.13, -0.11)], 0.011, KV.kenkaV, 0.4));
  osat.push({ muoto: [kenka], vari: KV.kenka, varjo: KV.kenkaV, siirto: 0.1, oma: true, viivat: kv });
  return osat;
}

function vartaloOsat(k, tuuliU, lod) {
  const { P0, P1, P2, a } = k;
  const B = (t) => bez(P0, P1, P2, t), Tn = (t) => nrm(bezd(P0, P1, P2, t));
  const F = (t) => { const tt = Tn(t); return [tt[1], -tt[0]]; };
  const at = (t, w) => add(B(t), mul(F(t), w));
  const selin = a.selin > 0.5, C = k.C;
  const olE = a.olat + (a.olatE || 0), olT = a.olat + (a.olatT || 0);   // lähi- ja kaukoolka erikseen (1c: lähiolka valahtaa)
  const lev = [[0.24, -0.46, 0.41], [0.4, -0.47, 0.42], [0.56, -0.53, 0.47], [0.72, -0.58, 0.51]];
  const back = lev.map(([t, b]) => at(t, b)), front = lev.map(([t, , f]) => at(t, f));
  const top = selin
    ? [C(-0.64, -0.34), C(-0.52, -0.08 + 0.14 * olT), C(-0.24, 0.07), C(0.2, 0.06), C(0.48, -0.06 + 0.14 * olE), C(0.6, -0.32)]
    // hartialinja: epäkäslihas laskee kaulasta ulospäin, hartian korkein kohta kaulan juuren alapuolella;
    // pääntie on U kaulan edessä (kaula piirretään rungon taakse)
    : [C(-0.64, -0.3), C(-0.55, -0.07 + 0.14 * olE), C(-0.45, 0.03 + 0.08 * olE), [...C(-0.37, 0.1 + 0.03 * olE), 1], C(-0.2, 0.02), C(0.03, -0.02),
      [...C(0.22, 0.04), 1], C(0.33, 0.0 + 0.07 * olT), C(0.45, -0.08 + 0.12 * olT), C(0.52, -0.32)];
  const torso = kayra([...back, ...top, ...front.slice().reverse()], true, 5);
  // helma: kupera verho vyöltä reisien yli polven tasalle
  const tb = 0.24;
  const Bb = at(tb, -0.47), Bf = at(tb, 0.42);
  const pts = [{ p: add(Bb, [0, 0.08]), tag: 'vyo' }, { p: add(Bf, [0, 0.08]), tag: 'vyo' }];
  const M = k.moderni, FH = M ? 0.2 : 0.9;
  // tuuli helmassa: tuulen puolella kangas painuu reittä vasten (kapeampi), alapuolella liehuu tuulen suuntaan ja nousee
  const hw = tuuliU * (a.helmaTuuli || 1), wv = min(abs(hw), 1.2), wd = Math.sign(hw), wk = min(wv, 1);
  // moderni: lantiolle ulottuva anorakki (helma pakaran alla), liehuu lyhyemmin
  const HP = M ? [[-0.16, 0.46, 'lantio'], [0.0, 0.54, 'lantio'], [FH, 0.52, 'helma']]
    : [[-0.16, 0.42, 'lantio'], [0.0, 0.52, 'lantio'], [0.45, 0.48, 'reisi'], [0.7, 0.45, 'liepe'], [FH, 0.42, 'helma']];
  const HL = M ? [0.3, 0.07, 0.12, 0.06] : [0.55, 0.26, 0.13, 1];   // takareunan siirto, nosto, tuulen puolen kavennus, pudotus
  for (const [Hh, K] of [[k.HE, k.KE], [k.HT, k.KT]]) {
    const ax = nrm(sub(K, Hh)), n = perp(ax);
    const drop = 0.32 * (1 - abs(ax[1])) * HL[3];
    // -0.16: pakara lantionivelen takana (istuessa helma peittää sen, seistessä piste jää vyön alle rungon sisään)
    for (const [f, w, tag] of HP) {
      const c = add(Hh, mul(ax, f * REIS));
      for (const sgn of [1, -1]) {
        const lee = wd !== 0 && sgn * n[0] * wd > 0;
        if (tag === 'liepe' && !lee) continue;
        const ww = w - (lee ? 0 : (tag === 'helma' ? HL[2] : tag === 'reisi' ? 0.09 : 0) * wk);
        let p = add(c, mul(n, sgn * ww));
        if (tag === 'helma') p = add(p, [wd * wv * (lee ? HL[0] : 0.06), -drop - 0.04 + wv * (lee ? HL[1] : 0.02)]);
        if (tag === 'liepe') p = add(p, [wd * wv * 0.44, 0.08 * wv]);
        if (tag === 'reisi') p = add(p, [wd * wv * (lee ? 0.22 : 0.02), 0]);
        if (tag === 'lantio' && lee) p = add(p, [wd * wv * 0.05, 0]);
        pts.push({ p, tag, lee });
      }
    }
  }
  const hl = hull(pts);
  const hpts = [];
  for (let i = 0; i < hl.length; i++) {
    const q = hl[i], nx = hl[(i + 1) % hl.length];
    hpts.push([q.p[0], q.p[1], q.tag === 'vyo' || q.tag === 'helma' ? 1 : 0]);
    if (q.tag === 'helma' && nx.tag === 'helma') {   // helman laineet
      const d = sub(nx.p, q.p), m = len(d), nOut = nrm([d[1], -d[0]]);
      const cnt = max(1, Math.round(m / 0.42));
      for (let j = 1; j < cnt * 2; j++) hpts.push([...add(add(q.p, mul(d, j / (cnt * 2))), mul(nOut, (j % 2 ? 0.05 : -0.02) * (M ? 0.4 : 1))), 0]);
    } else if (wv > 0.1 && q.lee && nx.lee && q.tag !== 'lantio') {   // liehuva takareuna: laineet tuulen alapuolella
      const d = sub(nx.p, q.p), m = len(d), nOut = nrm([d[1], -d[0]]);
      const cnt = max(1, Math.round(m / 0.28));
      for (let j = 1; j < cnt * 2; j++) hpts.push([...add(add(q.p, mul(d, j / (cnt * 2))), mul(nOut, (j % 2 ? 0.07 : -0.025) * wk * (M ? 0.5 : 1))), 0]);
    } else if (wv > 0.1 && !q.lee && !nx.lee && q.tag !== 'vyo' && nx.tag !== 'vyo') {   // tuulen puoli: kangas painuu reittä vasten
      const d = sub(nx.p, q.p), nOut = nrm([d[1], -d[0]]);
      hpts.push([...add(add(q.p, mul(d, 0.5)), mul(nOut, -0.035 * wk)), 0]);
    }
  }
  const hame = kayra(hpts, true, 5);
  const ketju = [];
  { const s = hl.findIndex((q, i) => q.tag === 'helma' && hl[(i - 1 + hl.length) % hl.length].tag !== 'helma');
    if (s >= 0) for (let j = 0; j < hl.length; j++) { const q = hl[(s + j) % hl.length]; if (q.tag !== 'helma') break; ketju.push(q.p); } }
  const poimut = [];
  if (ketju.length >= 2) {
    for (const q of M ? (lod > 0.5 ? [0.35, 0.72] : []) : lod > 0.5 ? [0.3, 0.58, 0.82] : [0.5]) {
      const top0 = lerp2(Bb, Bf, q), x = q * (ketju.length - 1), i = min(Math.floor(x), ketju.length - 2);
      const bot = lerp2(ketju[i], ketju[i + 1], x - i);
      const t0 = add(top0, mul(sub(bot, top0), 0.16)), m = lerp2(top0, bot, 0.6);
      poimut.push({ pts: nauha(kayra([t0, add(m, [0.03, 0]), add(bot, mul(nrm(sub(top0, bot)), 0.02))], false, 5), (s) => 0.05 * pow(s, 1.3) + 0.004), vari: M ? KV.takkiV : KV.paitaV });
    }
  }
  const vyo = kayra([at(0.2, -0.6), at(0.3, -0.6), at(0.3, 0.6), at(0.2, 0.6)].map((p) => [...p, 1]), true, 2);
  const viivat = [...poimut];
  const muoto = [torso, hame];
  if (!M) {
    if (!selin && lod > 0.3) viivat.push(viiva([C(0.3, 0.02), C(0.34, -0.2), C(0.36, -0.4)], 0.012));
    if (selin && lod > 0.3) viivat.push(viiva([C(-0.06, 0.0), C(-0.1, -0.4), C(-0.14, -0.85)], 0.014, KV.paitaV, 0.1), viiva([C(-0.42, -0.3), C(-0.3, -0.5), C(-0.24, -0.72)], 0.012, KV.paitaV, 0.1));
    return {
      runko: { muoto, vari: KV.paita, varjo: KV.paitaV, siirto: 0.34, viivat },
      vyo: { muoto, alue: [vyo], vari: KV.vyo, varjo: KV.vyoV, siirto: 0.05, oma: true },
      lantio: { Bb, Bf },
      torso,
    };
  }
  // ---- moderni anorakki ----
  // puolivetoketju ja rintatasku edessä; selin selkäsauma
  if (!selin && lod > 0.3) {
    viivat.push(viiva([C(0.1, -0.02), C(0.13, -0.4), C(0.16, -0.8)], 0.014, KV.takkiV, 0.15));
    viivat.push(viiva([at(0.62, 0.12), at(0.6, 0.3), at(0.63, 0.44)], 0.012, KV.takkiV, 0.3));
  }
  if (selin && lod > 0.3) viivat.push(viiva([C(-0.06, 0.0), C(-0.1, -0.4), C(-0.14, -0.85)], 0.014, KV.takkiV, 0.1));
  const ext = [];   // [z, osat]
  // huppu: kasana niskassa hartioiden takana; tuuli nostaa ja vie sen ulkoreunaa tuulen suuntaan
  const hv = (m) => [wd * wv * 0.14 * m, wv * 0.05 * m];
  const hupP = selin
    ? [[-0.36, 0.12, 0], [0.0, 0.2, 0.5], [0.34, 0.1, 0], [0.32, -0.24, 0.3], [0.0, -0.4, 1], [-0.32, -0.24, 0.3]]
    : [[-0.3, 0.2, 0], [-0.5, 0.27, 0.6], [-0.74, 0.12, 1], [-0.8, -0.14, 1], [-0.66, -0.36, 0.5], [-0.46, -0.3, 0], [-0.36, -0.04, 0]];
  const huppu = kayra(hupP.map(([x, y, m]) => add(C(x, y), hv(m))), true, 5);
  const hupV = selin ? [viiva([C(-0.24, 0.06), C(0.0, -0.22), C(0.24, 0.05)], 0.014, KV.takkiV, 0.2)]
    : [viiva([add(C(-0.34, 0.16), hv(0.2)), add(C(-0.6, 0.06), hv(0.8)), add(C(-0.62, -0.22), hv(0.6))], 0.016, KV.takkiV, 0.2)];
  ext.push([3.06, [{ muoto: [huppu], vari: KV.takki, varjo: KV.takkiV, valo: KV.takkiValo, siirto: 0.12, oma: true, viivat: hupV }]]);
  if (!selin) {
    // villapaidan kaulus pääntiessä
    const kaulus = kayra([[...C(-0.37, 0.1), 1], C(-0.2, 0.02), C(0.03, -0.02), [...C(0.22, 0.04), 1], C(0.2, 0.14), C(0.02, 0.09), C(-0.2, 0.13), C(-0.34, 0.2)], true, 4);
    ext.push([3.02, [{ muoto: [kaulus], vari: KV.villa, varjo: KV.villaV, siirto: 0.06, oma: true,
      viivat: lod > 0.5 ? [viiva([C(-0.3, 0.13), C(-0.1, 0.07), C(0.1, 0.05), C(0.2, 0.09)], 0.009, KV.villaV, 0.3)] : [] }]]);
    // reppu selässä (rungon takana: näkyy selän ääriviivan ulkopuolella) ja olkahihnat rinnan päällä
    const reppu = kayra([[...at(0.36, -0.4), 1], at(0.38, -0.86), at(0.5, -0.97), at(0.78, -0.95), at(0.9, -0.82), at(0.93, -0.62), [...at(0.92, -0.4), 1]], true, 5);
    const kansi = viiva([at(0.74, -0.55), at(0.72, -0.78), at(0.76, -0.97)], 0.016, KV.reppuV, 0.2);
    if (k.reppu !== false) ext.push([2.95, [{ muoto: [reppu], vari: KV.reppu, varjo: KV.reppuV, siirto: 0.14, oma: true, viivat: [kansi] }]]);
    // hihnat kaartuvat kainaloon (lähikäsivarren alle) ja rinnan etureunan taakse, päät kapenevat
    const hihna = (pts, w) => ({ pts: nauha(kayra(pts, false, 5), (s) => w * (s < 0.75 ? 1 : 1 - 0.75 * (s - 0.75) / 0.25)), vari: KV.hihna });
    const h1 = hihna([C(-0.52, 0.0), C(-0.36, 0.06), C(-0.2, -0.2), C(-0.2, -0.6), C(-0.38, -0.92)], 0.04);
    const h2 = hihna([C(0.3, 0.02), C(0.41, -0.22), C(0.47, -0.52)], 0.03);
    ext.push([3.08, [{ muoto: [h1.pts, h2.pts], vari: KV.hihna, varjo: KV.hihnaV, siirto: 0.04, oma: true }]]);
  } else {
    const reppu = kayra([[...C(-0.34, -0.42), 1], C(0.3, -0.42), [...C(0.34, -1.3), 1], [...C(-0.36, -1.3), 1]], true, 4);
    if (k.reppu !== false) ext.push([3.6, [{ muoto: [reppu], vari: KV.reppu, varjo: KV.reppuV, siirto: 0.14, oma: true, viivat: [viiva([C(-0.32, -0.7), C(0.0, -0.74), C(0.3, -0.7)], 0.016, KV.reppuV, 0.2)] }]]);
  }
  // talvi: harmaa villahuivi kaulan ympärillä, pää riippuu rinnalla ja liehuu tuulen suuntaan
  if (k.talvi > 0.3 && !selin) {
    const un = k.un, fn = [un[1], -un[0]];
    const Q = (x, y) => add(k.P2, add(mul(fn, x), mul(un, y)));
    const rulla = kayra([Q(-0.52, -0.18), Q(-0.55, 0.08), Q(-0.42, 0.3), Q(0.0, 0.3), Q(0.36, 0.22), Q(0.44, 0.0), Q(0.36, -0.2), Q(0.0, -0.26)], true, 5);
    const s0 = Q(0.22, -0.12), pa = add(s0, [-0.05 + wd * wv * 0.3, -0.85 + 0.1 * wv]);
    const hanta = nauha(kayra([s0, add(lerp2(s0, pa, 0.5), [wd * wv * 0.06, 0]), pa], false, 5), (s) => 0.12 + 0.02 * s);
    const hv2 = lod > 0.5 ? [viiva([Q(-0.4, 0.02), Q(0.0, -0.06), Q(0.34, 0.02)], 0.012, KV.huiviV, 0.3)] : [];
    ext.push([3.09, [{ muoto: [hanta], vari: KV.huivi, varjo: KV.huiviV, siirto: 0.08, oma: true }, { muoto: [rulla], vari: KV.huivi, varjo: KV.huiviV, siirto: 0.1, oma: true, viivat: hv2 }]]);
  }
  return {
    runko: { muoto, vari: KV.takki, varjo: KV.takkiV, valo: KV.takkiValo, siirto: 0.34, viivat },
    vyo: null, ext,
    lantio: { Bb, Bf },
    torso,
  };
}

function kasiOsat(k, puoli, lod, runko, tuuliU = 0) {
  const kk = puoli === 'E' ? k.kE : k.kT, a = k.a, muotoK = puoli === 'E' ? a.kE : a.kT;
  const { S, E, W, hx, hy } = kk;
  // olkavarsi (hihan leveys, hartialihaksen pyöreys) + paljas kyynärvarsi + kämmen = yksi muoto.
  // Yläpää alkaa olkanivelestä ja jää rungon hartialinjan sisään (ei omaa kaarta vartalon päälle).
  const olka = putki(S, E, [[0.0, 0.2, -0.22], [0.12, 0.25, -0.27], [0.4, 0.235, -0.235], [0.72, 0.215, -0.215], [0.9, 0.2, -0.2], [1.0, 0.18, -0.19]], [0.7, 0.85]);
  const varsi = putki(E, W, [[0.0, 0.175, -0.185], [0.2, 0.21, -0.195], [0.52, 0.17, -0.15], [0.88, 0.115, -0.105], [1.0, 0.105, -0.1]], [0.85, 0.4]);
  // käsi (v3): kolmiulotteinen käsi projektiona. kPeiliE / kPeiliT 0..1 = puoli kierrosta kyynärvarren akselin ympäri (0,5 = peukalon puoli
  // katsojaan, 1 = toinen puoli näkyvissä); kKiertoE / kKiertoT = lisäkierto asteina (negatiivinen = pikkusormen puoli katsojaan).
  // Lähikäsi (E = hahmon oikea käsi) näkyy kierrolla 0 kämmenselän puolelta, kaukokäsi (T = vasen) kämmenen puolelta.
  const pen = clamp((puoli === 'E' ? a.kynaE : a.kynaT) || 0, 0, 1);   // 0..1: käsi kynäotteessa, kynä mukana kun > 0.5
  const pk = clamp((puoli === 'E' ? a.kPeiliE : a.kPeiliT) || 0, 0, 1), kierto = (puoli === 'E' ? a.kKiertoE : a.kKiertoT) || 0;
  const k3 = (puoli === 'E' ? a.k3E : a.k3T) || [0, 0, 0, 0, 0, 0], k3w = clamp(hypot(k3[0], k3[1], k3[2]), 0, 1);
  let m3 = null;
  if (k3w > 0.001) {   // ortonormeeraa: f yksikkövektoriksi, n kohtisuoraan f:ää vastaan
    const F = [k3[0] / k3w, k3[1] / k3w, k3[2] / k3w].map((x, i, v) => x / (hypot(v[0], v[1], v[2]) || 1));
    const dn = k3[3] * F[0] + k3[4] * F[1] + k3[5] * F[2]; let N = [k3[3] - dn * F[0], k3[4] - dn * F[1], k3[5] - dn * F[2]]; const nl = hypot(N[0], N[1], N[2]) || 1; N = [N[0] / nl, N[1] / nl, N[2] / nl];
    m3 = { f: F, n: N, hx, hy, w: k3w };
  }
  const kmv = kmKelpaa(a, puoli);
  let AS = kmv ? asentoPainoista(kmv, pen) : kasiAsento(muotoK, pen);
  const kpw = clamp(a['kpw' + puoli] || 0, 0, 1);   // peukalon oma asento (esim. kuulaKanto: peukalo pallon kyljellä), painolla kpw
  if (kpw > 0.001 && Array.isArray(a['kp' + puoli])) AS = { ...AS, p: AS.p.map((x, i) => lerp(x, a['kp' + puoli][i], kpw)) };
  const K3 = kasi3(AS, PI * pk + kierto * D, puoli === 'E' ? -1 : 1, pen, a.kynaMitta ?? 1, m3);
  const kl = 1 - clamp((puoli === 'E' ? a.kLyhE : a.kLyhT) || 0, 0, 0.8);
  const H2 = ([x, y]) => add(W, add(mul(hx, x * KS * kl), mul(hy, y * KS)));
  const KY = kasiYksikot(K3, H2, 0.04 * KS * (k.Hpx || 60));
  const massa = KY.massa;
  const muoto = [olka, varsi, massa];
  const ax = nrm(sub(E, S)), n = perp(ax), L = len(sub(E, S));
  const P = (s, w) => add(S, add(mul(ax, s * L), mul(n, w)));
  const HS = 0.8;   // hihansuu (käärity) kyynärpään yläpuolella
  const hihaAlue = [nelio(S, E, -0.6, HS, 0.34)];
  // tuulessa hihansuun liepeet liehuvat tuulen alapuolella (tuulen puolella hiha on käsivartta vasten)
  const wv = min(abs(tuuliU) * (a.helmaTuuli || 1), 1.2), wd = Math.sign(tuuliU);
  if (wv > 0.05) {
    const sg = Math.sign(n[0] * wd) || -1, dv = [wd, 0];
    const Q = (s, w, m, t) => [...add(P(s, sg * w), mul(dv, m * wv)), t ? 1 : 0];
    const liepe = kayra([Q(HS - 0.5, 0.12, 0), Q(HS - 0.3, 0.235, 0.04), Q(HS - 0.1, 0.255, 0.12), Q(HS + 0.01, 0.25, 0.19, 1),
      Q(HS + 0.045, 0.205, 0.12), Q(HS + 0.03, 0.15, 0.1, 1), Q(HS, 0.04, 0)], true, 4);
    muoto.push(liepe); hihaAlue.push(liepe);
  }
  const suu = [viiva([P(HS, 0.26), P(HS + 0.02, 0), P(HS, -0.26)], 0.016), viiva([P(HS - 0.11, 0.26), P(HS - 0.1, 0), P(HS - 0.11, -0.26)], 0.01, KV.paitaV, 0.3)];
  if (k.moderni) {   // pitkä anorakin hiha ranteeseen asti; resorisuu ranteessa, kyynärtaipeen ryppy
    const varsiH = putki(E, W, [[0.0, 0.2, -0.21], [0.2, 0.22, -0.21], [0.52, 0.19, -0.175], [0.86, 0.15, -0.14], [1.0, 0.135, -0.125]], [0.85, 0.3]);
    const ax2 = nrm(sub(W, E)), n2 = perp(ax2), L2 = len(sub(W, E));
    const P2 = (s, w) => add(E, add(mul(ax2, s * L2), mul(n2, w)));
    const mo = [olka, varsiH, massa];
    const hiha = [nelio(S, E, -0.6, 1.05, 0.4), nelio(E, W, -0.2, 0.985, 0.4)];
    const hv = [viiva([P2(0.86, 0.16), P2(0.88, 0), P2(0.86, -0.15)], 0.013, KV.takkiV, 0.4)];
    if (lod > 0.5) hv.push(viiva([P(0.82, 0.12), P(0.92, 0.02), P(0.98, -0.12)], 0.011, KV.takkiV, 0.3));
    const osatM = [
      { muoto: mo, vari: KV.iho, varjo: KV.ihoV, siirto: 0.12, liitos: runko && k.a.selin < 0.5 ? { runko, S, r: 0.4 } : null },
      { muoto: mo, alue: hiha, vari: KV.takki, varjo: KV.takkiV, valo: KV.takkiValo, siirto: 0.16, viivat: hv },
    ];
    return palautaKasi(puoli, k, kk, KY, osatM);
  }
  const osat = [
    { muoto, vari: KV.iho, varjo: KV.ihoV, siirto: 0.12, liitos: runko && k.a.selin < 0.5 ? { runko, S, r: 0.4 } : null },
    { muoto, alue: hihaAlue, vari: KV.paita, varjo: KV.paitaV, siirto: 0.16, viivat: suu },
  ];
  return palautaKasi(puoli, k, kk, KY, osat);
}

// Käsivarsi palautetaan kahtena yksikkönä (kaukokäsi T): olka + olkavarsi (aina rungon takana) ja kyynärvarsi + käsi (syvyys geometriasta,
// piirraKeho). Molemmat piirtävät saman hihan/ihon muodon, mutta kumpikin vain oman puolensa kyynärpään halkaisijatason (kulmanpuolittaja)
// kummallakin puolella -> sauma on sama kuin yhdessä yksikössä (ei rakoa eikä kaksoisviivaa). Lähikäsi (E) on yksi yksikkö.
function palautaKasi(puoli, k, kk, KY, osat) {
  if (puoli !== 'T') return { yksi: [...KY.taka, ...osat, ...KY.etu] };
  const d1 = nrm(sub(kk.E, kk.S)), d2 = nrm(sub(kk.W, kk.E)), b = add(d1, d2);
  const n = len(b) > 1e-3 ? nrm(b) : d1;
  const leike = (puoli2, eps) => (o) => ({ ...o, leike: { p: kk.E, n, puoli: puoli2, eps } });
  return { ylos: osat.map(leike(-1, 0)), alas: [...KY.taka, ...osat.map(leike(1, 0.015)), ...KY.etu], varsi: osat.map(leike(1, 0.015)), kasi: [...KY.taka, ...KY.etu], saumaN: n };
}

function torviOsat(M, d, lod, mitta = 1, kaari = 0.0) {   // M suukappale, d suunta; kartio + tuohiraidat
  const n = perp(d), Lt = TORVI * mitta;
  const P = (s, w) => add(M, add(mul(d, s * Lt), mul(n, w + kaari * sin(PI * s))));
  const r = (s) => 0.035 + 0.11 * pow(s, 1.6);
  const ss = [0, 0.25, 0.5, 0.75, 0.92, 1.0];
  const pts = [...ss.map((s) => P(s, r(s))), [...P(1.02, 0.17), 1], [...P(1.02, -0.17), 1], ...ss.slice().reverse().map((s) => P(s, -r(s)))];
  const raidat = [];
  for (const s of lod > 0.5 ? [0.18, 0.38, 0.58, 0.78] : [0.3, 0.65]) raidat.push({ pts: nauha([P(s - 0.02, r(s) * 0.95), P(s + 0.03, -r(s) * 0.95)], () => 0.018), vari: KV.torviRaita });
  return [{ muoto: [kayra(pts, true, 4)], vari: KV.torvi, varjo: KV.torviV, siirto: 0.07, viivat: raidat }];
}

// ---------------- piirto ----------------
const suunnista = (p) => (ala(p) < 0 ? p.slice().reverse() : p);
function polku(ctx, pts) { ctx.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]); ctx.closePath(); }
function polut(ctx, ps) { ctx.beginPath(); for (const p of ps) if (p.length > 2) polku(ctx, suunnista(p)); }
function laajenna(pts, L, lw) {   // ulospäin laajennettu ääriviiva: varjopuolella paksumpi
  const n = pts.length, s = ala(pts) > 0 ? 1 : -1, out = [];
  for (let i = 0; i < n; i++) {
    const t = nrm(sub(pts[(i + 1) % n], pts[(i - 1 + n) % n]));
    const no = s > 0 ? [t[1], -t[0]] : [-t[1], t[0]];
    out.push(add(pts[i], mul(no, lw * (0.75 + 1.1 * clamp(-dot(no, L), 0, 1)))));
  }
  return out;
}
const TAYTTO = (ctx) => ctx.fillRect(-60, -30, 120, 80);
function piirraYksikko(ctx, u, Y) {
  if (u.piirra) { if (!Y.siluetti) u.piirra(ctx, Y); return; }   // k7: oma piirtofunktio (kortin kuva)
  const V = Y.vaanna;
  const osat = u.osat.map((o) => ({ ...o, muoto: o.muoto.map(V), alue: o.alue ? o.alue.map(V) : null, viivat: (o.viivat || []).map((v) => ({ ...v, pts: V(v.pts) })),
    varjoLisa: o.varjoLisa ? o.varjoLisa.map(V) : null, liitos: o.liitos ? { runko: V(o.liitos.runko), S: V([o.liitos.S])[0], r: o.liitos.r } : null }));
  // leike: osa piirretään vain kyynärpään halkaisijatason toisella puolella (käsivarren kaksi yksikköä, ks. palautaKasi)
  const leikkaa = (o) => {
    if (!o.leike) return;
    const { p, n, puoli, eps } = o.leike, tg = perp(n);
    const a0 = add(p, mul(n, -eps)), P = (q) => V([q])[0], Lg = 30;
    const c = puoli > 0 ? [add(a0, mul(tg, Lg)), add(a0, mul(tg, -Lg)), add(add(a0, mul(tg, -Lg)), mul(n, Lg)), add(add(a0, mul(tg, Lg)), mul(n, Lg))]
      : [add(p, mul(tg, Lg)), add(p, mul(tg, -Lg)), add(add(p, mul(tg, -Lg)), mul(n, -Lg)), add(add(p, mul(tg, Lg)), mul(n, -Lg))];
    ctx.beginPath(); polku(ctx, suunnista(c.map(P))); ctx.clip();
  };
  if (Y.siluetti) { ctx.fillStyle = Y.siluetti; for (const o of osat) if (!o.alue) { ctx.save(); leikkaa(o); polut(ctx, o.muoto); ctx.fill(); ctx.restore(); } return; }
  const VIIVA = Y.viiva || KV.viiva;
  ctx.fillStyle = VIIVA;
  if (u.halo !== false) for (const o of osat) if (!o.alue) {
    ctx.save(); leikkaa(o);
    const reuna = () => { ctx.beginPath(); for (const p of o.muoto) polku(ctx, suunnista(laajenna(p, Y.L, Y.lw))); };
    if (o.liitos) {
      // raajan ja rungon liitos: rungon ulkopuolella täysi ääriviiva, rungon päällä viiva häipyy olkanivelen ympäriltä,
      // jolloin hartia, rinta ja olkavarren yläosa ovat yhtä muotoa
      const { runko, S, r } = o.liitos;
      ctx.save(); ctx.beginPath(); polku(ctx, [[-60, -30], [60, -30], [60, 50], [-60, 50]]); polku(ctx, runko); ctx.clip('evenodd');
      reuna(); ctx.fill(); ctx.restore();
      ctx.save(); polut(ctx, [runko]); ctx.clip();
      const g = ctx.createRadialGradient(S[0], S[1], r * 0.7, S[0], S[1], r * 1.3);
      g.addColorStop(0, 'rgba(46,38,32,0)'); g.addColorStop(1, VIIVA);
      ctx.fillStyle = g; reuna(); ctx.fill(); ctx.restore(); ctx.fillStyle = VIIVA;
    } else { reuna(); ctx.fill(); }
    ctx.restore();
  }
  for (const o of osat) {
    ctx.save(); leikkaa(o);
    ctx.save();
    if (o.alue) { polut(ctx, o.muoto); ctx.clip(); }
    const R = o.alue || o.muoto;
    if (o.oma && (o.lwK ?? 1) > 0.02) { ctx.fillStyle = VIIVA; ctx.beginPath(); for (const p of R) polku(ctx, suunnista(laajenna(p, Y.L, Y.lw * (o.lwK ?? 1)))); ctx.fill(); }
    polut(ctx, R); ctx.clip();
    const varj = o.varjo && o.siirto;
    ctx.fillStyle = varj ? o.varjo : o.vari; TAYTTO(ctx);
    if (varj) {
      const sv = [Y.L[0] * o.siirto, Y.L[1] * o.siirto * 0.7];
      const sh = (ps) => ps.map((p) => p.map((q) => add(q, sv)));
      if (o.alue) { polut(ctx, sh(o.muoto)); ctx.clip(); }
      if (!(o.alue && o.alueVarjo === false)) { polut(ctx, sh(R)); ctx.clip(); }
      ctx.fillStyle = o.valo || o.vari; TAYTTO(ctx);
      if (o.valo) {   // kolmas sävy: valoa kohti oleva kapea reuna (muoto ∖ valosta poispäin siirretty muoto)
        const sv2 = [-Y.L[0] * o.siirto * 0.35, -Y.L[1] * o.siirto * 0.35 * 0.7];
        polut(ctx, o.muoto.map((p) => p.map((q) => add(q, sv2)))); ctx.clip();
        ctx.fillStyle = o.vari; TAYTTO(ctx);
      }
    }
    ctx.restore();
    if (o.varjoLisa) { ctx.save(); polut(ctx, o.muoto); ctx.clip(); if (o.alue) { polut(ctx, o.alue); ctx.clip(); } ctx.fillStyle = o.varjo; polut(ctx, o.varjoLisa); ctx.fill(); ctx.restore(); }
    if (o.viivat.length) {
      ctx.save();
      if (!o.vapaa) { polut(ctx, o.muoto); ctx.clip(); }
      for (const v of o.viivat) if (v.pts.length > 2) { ctx.fillStyle = v.vari; ctx.beginPath(); polku(ctx, v.pts); ctx.fill(); }
      ctx.restore();
    }
    ctx.restore();
  }
}

// pään rigin muoto (hahmo.js:n lvl/sec/kaulaA replikoituina, vain leikkausta varten): pää ja rigin oma kaula kuvatasossa
const PAA_TAULU = [[-0.35, 0.64, 0.62, 0.88, 2.2], [-0.05, 0.64, 0.64, 0.82, 2.3], [0.12, 0.64, 0.60, 0.70, 2.4],
  [0.40, 0.57, 0.57, 0.52, 2.7], [0.62, 0.47, 0.58, 0.36, 3.2], [0.82, 0.33, 0.60, 0.26, 3.2], [0.93, 0.22, 0.60, 0.20, 3.0], [1.0, 0.22, 0.60, 0.20, 3.0]];
const sstep = (a0, b0, x) => { const t = clamp((x - a0) / (b0 - a0), 0, 1); return t * t * (3 - 2 * t); };
function paaTaso(y, LT) {
  let r;
  if (y < -0.35) { const t = (y + 0.35) / 0.65, f = sqrt(max(0, 1 - t * t)); r = { a: 0.64 * f, zf: 0.62 * f, zb: 0.88 * f, n: 2.2 }; }
  else {
    let i = 0; while (i < PAA_TAULU.length - 2 && y > PAA_TAULU[i + 1][0]) i++;
    const A0 = PAA_TAULU[i], B0 = PAA_TAULU[i + 1], kk = clamp((y - A0[0]) / (B0[0] - A0[0]), 0, 1);
    r = { a: lerp(A0[1], B0[1], kk), zf: lerp(A0[2], B0[2], kk), zb: lerp(A0[3], B0[3], kk), n: lerp(A0[4], B0[4], kk) };
  }
  if (y > 0.93) { const t = (y - 0.93) / 0.07, f = pow(max(0, 1 - t * t), 0.3); r.a *= f; r.zf *= 0.9 + 0.1 * f; r.zb *= f; }
  r.zf += 0.05 * Math.exp(-(((y + 0.15) / 0.07) ** 2)) + (0.03 + 0.06 * LT) * Math.exp(-(((y - 0.93) / 0.09) ** 2));
  r.a += 0.025 * Math.exp(-(((y - 0.08) / 0.14) ** 2));
  return r;
}
function paaSec(lv, ang, zc = 0) {
  const c = cos(ang), s = sin(ang), p = 2 / lv.n;
  const zr = Math.sign(s) * pow(abs(s), p);
  return [lv.a * Math.sign(c) * pow(abs(c), p), zc + (zr >= 0 ? lv.zf * zr : lv.zb * zr)];
}
const kuori = (pts) => hull(pts.map((p) => ({ p }))).map((q) => q.p);
function rigAlueet(Tm, ilme, laaj) {   // palauttaa [pään ääriviiva (laajennettu viivan verran), rigin kaula] Tm-koordinaatein
  const jaw = clamp(ilme.leukaAlas || 0, -0.3, 1) + 0.6 * clamp(ilme.huuto || 0, 0, 1), LT = clamp(ilme.leuanTyonto || 0, 0, 1);
  const dy = (y) => y + jaw * 0.17 * sstep(0.38, 0.8, y);
  const pp = [], kp = [];
  for (let y = -1; y <= 1.0001; y += 0.04) {
    const lv = paaTaso(y, LT); lv.a += laaj; lv.zf += laaj; lv.zb += laaj;
    for (let i = 0; i < 36; i++) { const s2 = paaSec(lv, (i / 36) * 2 * PI); pp.push(Tm(s2[0], dy(y), s2[1])); }
  }
  for (let y = 0.5; y <= 1.8001; y += 0.1) {
    const lv = { a: 0.33 + 0.035 * sstep(0.9, 1.6, y) + 0.05, zf: 0.41, zb: 0.41, n: 2.4 };
    for (let i = 0; i < 24; i++) { const s2 = paaSec(lv, (i / 24) * 2 * PI, -0.12); kp.push(Tm(s2[0], y, s2[1])); }
  }
  return [kuori(pp), kuori(kp)];
}

function rigPaita(o) {   // rigin paita (hahmo.js Tb), laajennettuna viivojen verran
  const u = o.koko / 2, thb = clamp(o.kaanto, -1, 1) * PI / 2 * 0.4, cb = cos(thb), sb = sin(thb);
  const rb = o.kallistus * 0.1, crb = cos(rb), srb = sin(rb);
  const Tb = (x, y, z) => { const X = x * cb + z * sb, dyy = y - 1.9; return [(X * crb - dyy * srb) * u, ((X * srb + dyy * crb) + 1.9) * u]; };
  const pts = [];
  for (const [x, y, z] of [[-0.42, 1.52, 0.1], [-1.15, 1.72, -0.05], [-1.62, 2.0, 0.0], [-2.0, 7, 0.0], [2.0, 7, 0.0], [1.62, 2.0, 0.0], [1.15, 1.72, -0.05], [0.42, 1.52, 0.1], [0.22, 1.7, 0.3], [0, 1.98, 0.42], [-0.22, 1.7, 0.3]])
    for (const [ex, ey] of [[0.07, 0], [-0.07, 0], [0, 0.07], [0, -0.07]]) pts.push(Tb(x + ex, y + ey, z));
  return kuori(pts);
}

// pään rigin muunnos (hahmo.js piirraKasvot T(), replikoitu ankkurin ja leikkauksen laskemiseen)
function paaMuunnos(o) {
  const u = o.koko / 2, th = clamp(o.kaanto, -1, 1) * PI / 2, ct = cos(th), st = sin(th);
  const ph = -(o.nyokkays) * 0.5 + (o.lt || 0) * 0.12, cp = cos(ph), sp = sin(ph);
  const ro = o.kallistus * 0.4, cr = cos(ro), sr = sin(ro);
  return (x, y, z) => {
    const X = x * ct + z * st, Z = -x * st + z * ct, Y = y - 0.6;
    const Y2 = Y * cp - Z * sp + 0.6, dxx = X, dyy = Y2 - 1.9;
    return [(dxx * cr - dyy * sr) * u, ((dxx * sr + dyy * cr) + 1.9) * u];
  };
}

// Eheys (P54): NaN tai ääretön ei pääse piirtoon. Ei-äärellinen luku asennossa korvataan oletuksella (OLETUS) ja koko luuranko tarkistetaan;
// jos jokin piste on silti ei-äärellinen, piirretään lepoasento (ASENNOT.seisoo). Puhdas funktio (ei muistia edelliseen ruutuun).
const aarellinen = (v) => (typeof v === 'number' ? Number.isFinite(v) : Array.isArray(v) ? v.every(aarellinen) : true);
function puhdista(as) {
  let korjattu = null;
  for (const key of Object.keys(as)) {
    const v = as[key];
    if (typeof v === 'number' ? Number.isFinite(v) : Array.isArray(v) ? v.every((x) => typeof x !== 'number' || Number.isFinite(x)) : true) continue;
    if (!korjattu) korjattu = { ...as };
    const o0 = OLETUS[key];
    korjattu[key] = Array.isArray(v) ? v.map((x, i) => (typeof x === 'number' && !Number.isFinite(x) ? (Array.isArray(o0) ? o0[i] ?? 0 : 0) : x)) : (typeof o0 === 'number' ? o0 : 0);
  }
  return korjattu ? { as: korjattu, korjattu: true } : { as, korjattu: false };
}
const LUURANKO_PISTEET = ['P0', 'P1', 'P2', 'N', 'HE', 'HT', 'KE', 'KT', 'AE', 'AT', 'SE', 'ST', 'suu'];
const luurankoKelvollinen = (k) => LUURANKO_PISTEET.every((n) => aarellinen(k[n])) && [k.kE, k.kT].every((q) => aarellinen(q.S) && aarellinen(q.E) && aarellinen(q.W) && aarellinen(q.hx));
function turvaLuuranko(as0) {
  const { as, korjattu } = puhdista({ ...OLETUS, ...as0 });
  let k = luuranko(as), nan = korjattu;
  if (!luurankoKelvollinen(k)) { k = luuranko({ ...OLETUS, ...ASENNOT.seisoo }); nan = true; }
  k.nan = nan;
  return k;
}

export function piirraKeho(ctx, o) {
  const korkeus = o.korkeus || 400, Hpx = korkeus / 7.5, s = o.suunta === -1 ? -1 : 1;
  const k = turvaLuuranko(o.asento || ASENNOT.seisoo);
  const a = k.a;
  k.Hpx = Hpx;
  // asu: 'moderni' (oletus: anorakki, reppu, vaelluskengät) tai 'kalevala' (vanha tunika, vyö ja torvi vyöllä).
  // talvi 0..1 (valinta tai asento): > 0,3 = villahuivi; palautetaan k.suuKuva (suun kohta kankaalla, hengityshöyryä varten).
  k.moderni = (o.asu ?? a.asu ?? 'moderni') !== 'kalevala';
  k.talvi = clamp(o.talvi ?? a.talvi ?? 0, 0, 1); k.reppu = (o.reppu ?? a.reppu) !== false;   // reppu: false = ei reppua (juhlijoiden siluetit)
  // tuuli kuvatasossa (+ = oikealle); tuuliEdesta-asennossa tuuli 0..1 puhaltaa hahmon taakse. Helma ja tukka voivat
  // saada eri viiveellä tasoitetun arvon (tuuliHelma, tuuliTukka).
  const ws = a.tuuliEdesta ? -s : 1;
  const wHelma = clamp((o.tuuliHelma ?? o.tuuli ?? 0) * ws, -1, 1), wTukka = clamp((o.tuuliTukka ?? o.tuuli ?? 0) * ws, -1, 1);
  const tuuliU = wHelma * s;
  const lod = clamp((Hpx - 20) / 30, 0, 1);
  // alakulma: lähellä maata oleva suurempi, ylhäällä pienempi (sc), pystysuunta puristuu samassa suhteessa
  const c = clamp(o.alhaalta || 0, 0, 0.8);
  const sc = (y) => 1 / (1 + (c * max(y, -1)) / 7.5);
  const Yv = (y) => (c > 0 ? (7.5 / c) * log(1 + (c * max(y, -1)) / 7.5) : y);
  const vp = (p) => (c > 0 ? [p[0] * sc(p[1]), Yv(p[1])] : p);
  const Lw = [-0.53, 0.85];                            // valo maailmassa: ylhäältä vasemmalta (kuten pään rigissä)
  const Y = { L: [Lw[0] * s, Lw[1]], lw: max(1.1, 0.0075 * Hpx) / Hpx, siluetti: o.siluetti || null, vaanna: (ps) => ps.map(vp) };
  const yks = [];
  const U = (z, osat, extra = {}) => yks.push({ z, osat, ...extra });

  // maa: kosketusvarjo kontaktien alla
  const kosk = [];
  for (const [Aa, f] of [[k.AE, k.fE], [k.AT, k.fT]]) for (const q of [[-0.24, -0.28], [0.8, -0.22], [0.5, -0.3], [0.1, 0.2], [-0.2, 0.17]]) { const p = add(Aa, add(mul(f.fx, q[0]), mul(f.fy, q[1]))); if (p[1] < 0.15) kosk.push(p[0]); }
  if (a.istuin > 0) kosk.push(k.P0[0] - 1.55, k.P0[0] + 1.35);
  for (const kk of [k.kE, k.kT]) if (kk.W[1] < 0.35) kosk.push(kk.W[0] - 0.1, kk.W[0] + 0.85 * KS);
  for (const p of [k.KE, k.KT]) if (p[1] < 0.45) kosk.push(p[0] + 0.2);
  if (a.pyora > 0.5) kosk.push(PYORA.taka[0] - 0.5, PYORA.etu[0] + 0.5);
  if (!o.siluetti && o.maa !== false && kosk.length) {
    const x0 = Math.min(...kosk) - 0.3, x1 = Math.max(...kosk) + 0.3, cx = (x0 + x1) / 2, rx = (x1 - x0) / 2;
    const el = []; for (let i = 0; i < 32; i++) { const t = (i / 32) * 2 * PI; el.push([cx + rx * cos(t), -0.01 + 0.085 * sin(t)]); }
    U(-3, [{ muoto: [el], vari: KV.varjoMaa }], { halo: false });
  }
  // istuin ('ei' = ei piirretä, k7)
  if (a.istuin > 0 && a.istuinLaji !== 'ei') {
    const h = a.istuin, cx = k.P0[0] - 0.1;
    if (a.istuinLaji === 'teljo') {
      const lauta = kayra([[cx - 0.9, h - 0.17, 1], [cx + 0.7, h - 0.17, 1], [cx + 0.7, h, 1], [cx - 0.9, h, 1]], true, 2);
      U(-2, [{ muoto: [lauta], vari: KV.puu, varjo: KV.puuV, siirto: 0.06 }]);
    } else {
      const w = 1.45;
      const m = kayra([[cx - w, 0, 1], [cx - w * 0.85, h * 0.55], [cx - w * 0.45, h * 0.95], [cx + 0.05, h], [cx + w * 0.5, h * 0.9], [cx + w * 0.86, h * 0.5], [cx + w, 0, 1]], true, 6);
      const ruoho = [];
      for (const [x0, l, kk] of [[-0.75, 0.32, -0.3], [-0.4, 0.38, -0.15], [0.62, 0.3, 0.3], [0.85, 0.24, 0.45]]) {
        const bx = cx + x0 * w, by = h * (1 - 0.7 * (x0 * x0)) - 0.04;
        ruoho.push({ pts: nauha(kayra([[bx, by], [bx + kk * 0.5 * l + tuuliU * 0.06, by + l * 0.6], [bx + kk * l + tuuliU * 0.12, by + l]], false, 4), (t) => 0.035 * (1 - t)), vari: KV.mattasV });
      }
      U(-2, [{ muoto: [m], vari: KV.mattas, varjo: KV.mattasV, siirto: 0.4, viivat: ruoho, vapaa: true }]);
    }
  }
  U(1, jalkaOsat(k, 'T', lod));
  U(2, jalkaOsat(k, 'E', lod));
  if (a.pyora > 0.5) for (const [z, os] of pyoraOsat(a.poljin || 0, lod)) U(z, os);   // k7: pyörä jalkojen väliin
  if (a.kirves > 0.5) {   // k7: kirves kaukokäden otteesta varren suuntaan
    const kk = k.kT, G = add(kk.W, add(mul(kk.hx, 0.38 * KS), mul(kk.hy, 0.03 * KS)));
    U(4.5, kirvesOsat(G, [cos(a.kirvesKulma * D), sin(a.kirvesKulma * D)], a.katkennut > 0.5));
  }
  if (a.kortti > 0.5) {   // k7: postikortti lähikädessä (reunus + kuva-ala omalla piirtofunktiolla, kuva ei peilaudu)
    const kk = k.kE, G = add(kk.W, add(mul(kk.hx, 0.42 * KS), mul(kk.hy, 0.02 * KS)));
    const up = rot(kk.hx, (a.korttiKulma || 0) * D), rt = [up[1], -up[0]], kKoko = a.korttiKoko || 1, KW = 0.64 * kKoko, KH = 0.44 * kKoko, R = 0.035 * kKoko;   // korttiKoko: kohtauksen oma kortin koko (K08: sama kuin lentävä kortti), oletus 1
    // korttiKierto (astetta): kortti kääntyy pystyakselinsa ympäri; leveys ~ |cos|, yli 90 ° näkyy takapuoli
    const kc = a.korttiKierto ? cos(a.korttiKierto * D) : 1, taka = kc < 0, ac = a.korttiKierto ? max(0.025, abs(kc)) : 1;
    const c0 = add(G, add(mul(rt, -0.22 * KW), mul(up, -0.07)));
    // korttiVapaa 0..1: kortti ei ole kädessä vaan paikassa korttiO (lähikulma), pitkä sivu korttiAx, lyhyt sivu korttiSy (lyhentynyt: makaa reidellä)
    const vap = clamp(a.korttiVapaa || 0, 0, 1), c1 = vap ? lerp2(c0, a.korttiO, vap) : c0, ex = vap ? lerp2(rt, a.korttiAx, vap) : rt, ey = vap ? lerp2(up, mul(a.korttiSy, 1 / KH), vap) : up;
    const Q = (x, y) => add(c1, add(mul(ex, ac === 1 ? x : KW / 2 + (x - KW / 2) * ac), mul(ey, y)));
    U(a.zE - 0.5, [{ muoto: [[Q(0, 0), Q(KW, 0), Q(KW, KH), Q(0, KH)]], vari: taka ? '#E9E1CB' : KV.kortti, varjo: taka ? '#C9BFA4' : KV.korttiV, siirto: 0.012 }]);
    const kuva = taka ? ((c2, w, h) => {   // takapuoli: jakoviiva, osoiteviivat, postimerkin kehys
      c2.strokeStyle = '#8A8068'; c2.lineWidth = max(0.8, 0.012 * h); c2.lineCap = 'round';
      c2.beginPath(); c2.moveTo(0.5 * w, 0.08 * h); c2.lineTo(0.5 * w, 0.92 * h);
      for (const fy of [0.5, 0.64, 0.78]) { c2.moveTo(0.58 * w, fy * h); c2.lineTo(0.92 * w, fy * h); }
      c2.stroke(); c2.strokeRect(0.78 * w, 0.1 * h, 0.14 * w, 0.22 * h);
    }) : (o.korttiKuva || a.korttiKuva || ((c2, w, h) => {
      c2.fillStyle = '#2F4C7E'; c2.fillRect(0, 0, w, h); c2.fillStyle = '#F2C94C';
      for (const fx of [0.42, 0.58]) { c2.beginPath(); c2.arc(fx * w, 0.55 * h, max(0.6, 0.065 * h), 0, 2 * PI); c2.fill(); }
    }));
    U(a.zE - 0.45, [], { piirra: (cx, Yy) => {
      let [TL, TR, BL] = [Q(R, KH - R), Q(KW - R, KH - R), Q(R, R)];
      if (s < 0) [TL, TR, BL] = [TR, TL, Q(KW - R, R)];
      [TL, TR, BL] = Yy.vaanna([TL, TR, BL]);
      const X = sub(TR, TL), Yd = sub(BL, TL), h = len(Yd) * Hpx, w = len(X) * Hpx / ac;   // w = täysi leveys, kuva puristuu muunnoksessa
      cx.save(); cx.beginPath(); polku(cx, [TL, TR, add(TR, Yd), BL]); cx.clip();
      cx.transform(X[0] / w, X[1] / w, Yd[0] / h, Yd[1] / h, TL[0], TL[1]); kuva(cx, w, h); cx.restore();
    } });
  }
  if (a.puhelin > 0.5) {
    // PUHELIN lähikädessä (tuottaja 22.12.2026; Niko: "kun liikutetaan jotain asiaa, niin se liikkuu loogisesti siinä suhteessa, kuka sitä liikuttaa").
    // Tumma levy, jonka paikka ja kulma lasketaan joka ruudussa lähikäden otekohdasta: sillä ei ole omaa liikerataa. Pitkä sivu puhKulma astetta
    // käden suunnasta (oletus 4 = kämmentä ja sormia pitkin, yläpää sormenpäiden yli). Nähdään viistosti: puhKierto 0 = ruutu suoraan katsojaan, 90 = syrjä, yli 90 = takakansi.
    // puhValo 0..1 = ruudun valo; puhKuva(ctx, w, h) = ruudun kuva pystyssä. puhTaakse 1 = levy piirretään vartalon taakse (liukuu takin alle).
    const kk = k.kE, G = add(kk.W, add(mul(kk.hx, KASI_OTE[0]), mul(kk.hy, KASI_OTE[1])));
    const pit = rot(kk.hx, (a.puhKulma ?? 4) * D), lev = [-pit[1], pit[0]];   // pit = pitkä sivu (alhaalta ylös), lev = ruudun leveys
    const PH = 0.62, PW = 0.30, kr = (a.puhKierto ?? 54) * D, kc = cos(kr), taka = kc < 0, ac = max(0.05, abs(kc)), e = 0.036 * abs(sin(kr)), w = PW * ac, valo = clamp(a.puhValo ?? 0, 0, 1);
    const o0 = add(G, add(mul(pit, -(a.puhOte ?? 0.30) * PH), mul(lev, -0.5 * (w + e))));
    const Q = (x, y) => add(o0, add(mul(lev, x), mul(pit, y)));
    const pyo = (x0, y0, x1, y1, r) => { const rx = min(r * ac + 0.004, (x1 - x0) / 2), ry = min(r, (y1 - y0) / 2), ps = []; for (const [cx, cy, a0] of [[x1 - rx, y1 - ry, 0], [x0 + rx, y1 - ry, 90], [x0 + rx, y0 + ry, 180], [x1 - rx, y0 + ry, 270]]) for (let i = 0; i <= 4; i++) { const q = (a0 + 22.5 * i) * D; ps.push(Q(cx + cos(q) * rx, cy + sin(q) * ry)); } return ps; };
    const zP = a.puhTaakse > 0.5 ? 2.95 : a.zE - 0.5;
    U(zP, [{ muoto: [pyo(-0.012, -0.012, w + e + 0.012, PH + 0.012, 0.055)], vari: '#8E96B4' }, { muoto: [pyo(0, 0, w + e, PH, 0.05)], vari: '#232838', varjo: '#11141F', siirto: 0.01 }]);
    if (!taka) U(zP + 0.05, [], { piirra: (cx, Yy) => {
      const m = 0.028; let [TL, TR, BL] = [Q(e + m * ac, PH - m), Q(e + w - m * ac, PH - m), Q(e + m * ac, m)];
      if (s < 0) [TL, TR, BL] = [TR, TL, Q(e + w - m * ac, m)];
      [TL, TR, BL] = Yy.vaanna([TL, TR, BL]);
      const X = sub(TR, TL), Yd = sub(BL, TL), h = len(Yd) * Hpx, wp = len(X) * Hpx / ac;
      cx.save(); cx.beginPath(); polku(cx, [TL, TR, add(TR, Yd), BL]); cx.clip();
      cx.transform(X[0] / wp, X[1] / wp, Yd[0] / h, Yd[1] / h, TL[0], TL[1]);
      const g = cx.createLinearGradient(0, 0, wp, h); g.addColorStop(0, '#7C86AE'); g.addColorStop(0.35, '#3A4260'); g.addColorStop(1, '#161A28'); cx.fillStyle = g; cx.fillRect(0, 0, wp, h);
      if (valo > 0.004) { cx.globalAlpha = valo; const kuva = o.puhKuva || a.puhKuva; if (kuva) kuva(cx, wp, h); else { cx.fillStyle = '#DDE7FF'; cx.fillRect(0, 0, wp, h); } cx.globalCompositeOperation = 'lighter'; cx.globalAlpha = 1; cx.fillStyle = `rgba(190,208,255,${(0.14 * valo).toFixed(3)})`; cx.fillRect(0, 0, wp, h); }
      cx.restore();
    } });
    else U(zP + 0.05, [{ muoto: [pyo(e + w * 0.56, PH * 0.80, e + w * 0.86, PH * 0.93, 0.03)], vari: '#0B0D15' }]);
  }
  if (a.kuula > 0.5 && (o.kuulaPiirto || a.kuulaPiirto)) {
    // Lasikuula (tuottaja 17.12.2026): lepää kämmenillä (kanto) lähi- ja kaukokäden otepisteiden välissä, vartalon ja kaukokäden EDESSÄ,
    // lähikäden TAKANA (lähikäden sormet kaartuvat lasin alaosan eteen). Säde rigin yksikköinä (1 yks. = 1/7,5 pituudesta):
    // 25 cm lasi 1,8 m miehellä = halkaisija 1,04 -> säde 0,52. kuulaNosto (yks.) nostaa kuulaa kämmenistä (keinutus kuvataan kohtauksessa).
    // kuulaPiirto(ctx, x, y, r) piirtää kuulan LAITEPIKSELEISSÄ (muunnos nollattu): kohtaus kutsuu kuula.js:n pallo()-funktiota.
    const r = a.kuulaSade ?? 0.52, G = mul(add(otePiste(k, 'E'), otePiste(k, 'T')), 0.5), C = a.kuulaC || add(G, [0, r * 0.8 + (a.kuulaNosto ?? 0)]);
    const piirto = o.kuulaPiirto || a.kuulaPiirto;
    U(a.zE - 0.5, [], { piirra: (cx, Yy) => {
      const [P] = Yy.vaanna([C]), m = cx.getTransform();
      const X = m.a * P[0] + m.c * P[1] + m.e, Yp = m.b * P[0] + m.d * P[1] + m.f, rp = r * Math.hypot(m.a, m.b);
      cx.save(); cx.setTransform(1, 0, 0, 1, 0, 0); piirto(cx, X, Yp, rp); cx.restore();
    } });
    k.kuula = { C, r };
  }
  const v = vartaloOsat(k, tuuliU, lod);
  U(3, v.vyo ? [v.runko, v.vyo] : [v.runko]);
  for (const [z, os] of v.ext || []) U(z, os);
  if (a.torvi < 0.5 && !k.moderni) {   // torvi vyöllä (vain kalevala-asussa)
    const kiinni = lerp2(v.lantio.Bb, v.lantio.Bf, 0.18);
    const d = nrm(rot([-0.35, -1], tuuliU * 0.06));
    U(3.5, torviOsat(add(kiinni, [0.05, 0.05]), d, lod));
  }
  if (a.selin > 0.5) {   // selin: vanha kaula (korjataan omalla kierroksellaan)
    const ax = nrm(sub(k.N, k.P2));
    const kaula = putki(add(k.P2, mul(ax, -0.22)), add(k.N, mul(ax, 0.12)), [[0, 0.26, -0.3], [0.45, 0.2, -0.21], [1.0, 0.18, -0.18]], [0.3, 0.3]);
    U(4, [{ muoto: [kaula], vari: KV.iho, varjo: KV.ihoV, siirto: 0.12 }]);
  } else {   // kaula: paksu, rungon takana (pääntie = rungon yläreuna), niska ja kurkku eri linjat; pään rigin oma kaula leikataan pois
    const un = k.un, fn = [un[1], -un[0]], L = KAULA;
    const Q = (x, y, t) => [...add(k.P2, add(mul(fn, x), mul(un, y))), t ? 1 : 0];
    const kaula = kayra([Q(-0.52, -0.3, 1), Q(-0.4, 0.04), Q(-0.3, 0.26), Q(-0.25, L + 0.12), Q(-0.2, L + 0.46), Q(0.06, L + 0.52), Q(0.22, L + 0.2),
      Q(0.2, L - 0.02), Q(0.22, 0.12), Q(0.27, -0.08), Q(0.12, -0.34, 1)], true, 5);
    // leuan alainen varjo kurkussa ja niskan yläosassa (yksi muoto)
    const leuka = [Q(0.45, L + 0.08), Q(0.18, L + 0.05), Q(-0.1, L + 0.15), Q(-0.34, L + 0.28), Q(-0.34, L + 0.8), Q(0.45, L + 0.8)].map((p) => [p[0], p[1]]);
    U(2.9, [{ muoto: [kaula], vari: KV.iho, varjo: KV.ihoV, siirto: 0.1, varjoLisa: [leuka] }]);
  }
  // Kaukokäsivarsi kahtena yksikkönä. Olka + olkavarsi AINA rungon taakse (z <= 1,9: kaukojalan edessä, lähijalan takana).
  // Kyynärvarsi + käsi: SYVYYSSÄÄNTÖ (geometriasta): rungon ja pään EDESSÄ (z 8), kun kämmenen keskikohta on rungon (hame ei) tai pään
  // ääriviivan sisällä; muuten rungon takana olkavarren kanssa. Asennon toive zT säätää ääriviivoja jatkuvasti: zT <= 1,5 kutistaa runkoa 0,15 ja
  // pään melkein pois (käsi on takana, ellei se ole syvällä rungon päällä), zT >= 6,5 levittää kumpaakin 0,25 pään mittaa.
  const kT = k.kT, zU = min(a.zT, 1.9), zq = clamp((a.zT - 1.5) / 5, 0, 1), mRunko = lerp(-0.15, 0.25, zq), mPaa = lerp(-0.1, 0.25, zq);
  const Hc = add(k.N, mul(k.hu, 0.62));
  const paassa = (p, m) => { const d = sub(p, Hc), x = dot(d, k.hf) / (0.4 + m), y = dot(d, k.hu) / (0.55 + m); return x * x + y * y < 1; };
  const rungossa = (p, mr, mp) => lahella(p, v.torso, mr) || paassa(p, mp);
  const kamm = add(kT.W, mul(kT.hx, 0.45 * KS)), karki = add(kT.W, mul(kT.hx, 0.9 * KS));
  const kyynarOtokset = [0.2, 0.4, 0.6, 0.8, 1].map((q) => lerp2(kT.E, kT.W, q));
  const edessa = rungossa(kamm, mRunko, mPaa);
  const peittaa = [...kyynarOtokset, kamm, karki].some((p) => rungossa(p, 0, 0));   // kyynärvarsi tai käsi on rungon tai pään päällä
  const zF = edessa ? 8 : zU + 0.01;
  k.syvT = { edessa, peittaa };
  const kasiT = kasiOsat(k, 'T', lod, v.torso, tuuliU);
  U(zU, kasiT.ylos);
  if ((a.kasiErikseenT || 0) >= 0.5) { U(zU + 0.01, kasiT.varsi); U(8, kasiT.kasi); }   // kyynärvarsi pään takana, käsi kasvojen edessä (tähystys: kaukokäsi otsalla)
  else U(zF, kasiT.alas);
  U(a.zE, kasiOsat(k, 'E', lod, v.torso, tuuliU).yksi);
  if (a.torvi >= 0.5 && k.torviS) U(zF - 0.5, torviOsat(k.torviS.M, k.torviS.d, lod));
  if (a.esine > 0.5) {   // isän veitsi lähikämmenellä
    const kk = k.kE, c0 = add(kk.W, add(mul(kk.hx, 0.55 * KS), mul(kk.hy, 0.1 * KS)));
    const d = nrm(add(kk.hx, mul(kk.hy, 0.4))), n = perp(d);
    const P = (s2, w) => add(c0, add(mul(d, s2), mul(n, w)));
    const tera = kayra([[...P(-0.05, 0.04), 1], P(0.25, 0.05), [...P(0.5, 0.0), 1], P(0.3, -0.04), [...P(-0.05, -0.04), 1]], true, 4);
    const pa = kayra([[...P(-0.05, 0.05), 1], [...P(-0.34, 0.045), 1], [...P(-0.34, -0.045), 1], [...P(-0.05, -0.05), 1]], true, 2);
    U(a.zE - 0.5, [{ muoto: [pa], vari: KV.puu, varjo: KV.puuV, siirto: 0.03 }, { muoto: [tera], vari: KV.veitsi, varjo: KV.veitsiV, siirto: 0.03, oma: true }]);
  }
  if (a.oksa > 0.5) {   // oksa, johon molemmat kädet tarttuvat (otteiden kautta)
    const G1 = add(k.kE.W, mul(k.kE.hx, 0.38 * KS)), G2 = add(k.kT.W, mul(k.kT.hx, 0.38 * KS));
    const d = nrm(sub(G2, G1)), n = perp(d);
    const P = (s2, w) => add(G1, add(mul(d, s2), mul(n, w)));
    const Lg = len(sub(G2, G1));
    const ok = kayra([[...P(-0.9, 0.06), 1], P(Lg * 0.5, 0.085), P(Lg + 0.6, 0.075), [...P(Lg + 1.4, 0.05), 1], [...P(Lg + 1.4, -0.05), 1], P(Lg + 0.6, -0.075), P(Lg * 0.5, -0.085), [...P(-0.9, -0.06), 1]], true, 4);
    const varpu = kayra([[...P(Lg + 0.8, 0.05), 1], [...add(P(Lg + 1.2, 0.0), mul(n, 0.45)), 1], [...add(P(Lg + 1.24, 0.0), mul(n, 0.43)), 1], [...P(Lg + 1.0, 0.04), 1]], true, 2);
    U(zF - 0.5, [{ muoto: [ok, varpu], vari: KV.puu, varjo: KV.puuV, siirto: 0.05 }]);
  }
  yks.sort((p, q) => p.z - q.z);

  // pää: rigin kaula kallistetaan kuvatasossa kaulan kulmaan, pään oma nyökkäys kaulaan nähden 3D:nä
  const kaanto = s * a.kaanto;
  const ilme = { ...(typeof a.ilme === 'string' ? ILMEET[a.ilme] : a.ilme), nyokkays: 0, kallistus: 0 };
  const nyok = clamp((a.paa - a.kaula) * D * 2, -0.8, 1.3);
  const kall = (s * (a.kaula + a.kallistus) * D) / 0.4;
  const koko = Hpx * sc(k.N[1]);
  const Tm = paaMuunnos({ koko, kaanto, nyokkays: nyok, kallistus: kall, lt: clamp(ilme.leuanTyonto || 0, 0, 1) });
  const ank = Tm(0, 1.3 - (a.paaAlas || 0), -0.12);   // paaAlas: pää istuu syvemmällä hartioissa (kaula lyhyempi), esim. laulun lähikuvassa (Niko P47: "kaula katkee")

  const piirto = (cx) => {
    cx.save(); cx.translate(o.x, o.y); cx.scale(s * Hpx, -Hpx);
    for (const u of yks) if (u.z < 5) piirraYksikko(cx, u, Y);
    cx.restore();
    const Nw = vp(k.N), Np = [o.x + s * Nw[0] * Hpx, o.y - Nw[1] * Hpx];
    if (a.selin > 0.5) {
      { const q = vp(k.suu); k.suuKuva = [o.x + s * q[0] * Hpx, o.y - q[1] * Hpx]; }
      cx.save(); cx.translate(o.x, o.y); cx.scale(s * Hpx, -Hpx); piirraTakaraivo(cx, k, Y, tuuliU); cx.restore();
    } else {
      const px = Np[0] - ank[0], py = Np[1] - ank[1];
      const Tc = (x, y) => { const q = Tm(x, y, -0.12); return [px + q[0], py + q[1]]; };
      { const q = Tm(0, 0.64, 0.6); k.suuKuva = [px + q[0], py + q[1]]; }   // suu (hahmo.js: suun taso y 0,64, kasvon pinta z ~0,6)
      cx.save();
      const cl = [Tc(-4, 1.3), Tc(4, 1.3), Tc(4, -4), Tc(-4, -4)];
      cx.beginPath(); cx.moveTo(cl[0][0], cl[0][1]); for (const q of cl.slice(1)) cx.lineTo(q[0], q[1]); cx.closePath(); cx.clip();
      {   // rigin oma (ohut) kaula pois pään ulkopuolelta: tilalla on keho.js:n kaula
        const [pa, ka] = rigAlueet(Tm, ilme, 0.03);
        const sp = (q) => [px + q[0], py + q[1]];
        const suunta2 = (p, m) => (Math.sign(ala(p)) === m ? p : p.slice().reverse());
        const ps = rigPaita({ koko, kaanto, kallistus: kall });
        for (const pois of [ka, ps]) {   // kaula ja paita pois, paitsi pään sisällä (nonzero: kehys +, pois -, pää +)
          cx.beginPath();
          polku(cx, suunta2([[-1e4, -1e4], [3e4, -1e4], [3e4, 3e4], [-1e4, 3e4]], 1));
          polku(cx, suunta2(pois.map(sp), -1));
          polku(cx, suunta2(pa.map(sp), 1));
          cx.clip();
        }
      }
      piirraKasvot(cx, { x: px, y: py, koko, kaanto, nyokkays: nyok, kallistus: kall, ilme, tukkaTuuli: { x: wTukka * 0.9, y: 0 }, siemen: 7 });
      cx.restore();
    }
    cx.save(); cx.translate(o.x, o.y); cx.scale(s * Hpx, -Hpx);
    for (const u of yks) if (u.z >= 5) piirraYksikko(cx, u, Y);
    if (o.luut) piirraLuut(cx, k, Hpx, vp);
    cx.restore();
  };
  if (o.siluetti) {
    const cv = new OffscreenCanvas(ctx.canvas.width, ctx.canvas.height), c2 = cv.getContext('2d');
    c2.setTransform(ctx.getTransform());
    piirto(c2);
    c2.setTransform(1, 0, 0, 1, 0, 0); c2.globalCompositeOperation = 'source-in'; c2.fillStyle = o.siluetti; c2.fillRect(0, 0, cv.width, cv.height);
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(cv, 0, 0); ctx.restore();
  } else piirto(ctx);
  // k7: otteiden kohdat kankaalla (px), esim. airojen tai muiden esineiden piirtoon kohtauksessa
  const ot = (kk) => { const q = vp(add(kk.W, add(mul(kk.hx, 0.38 * KS), mul(kk.hy, 0.03 * KS)))); return [o.x + s * q[0] * Hpx, o.y - q[1] * Hpx]; };
  k.otteet = { E: ot(k.kE), T: ot(k.kT) };
  if (globalThis.__nykays && !o.siluetti && ctx.canvas && ctx.canvas.width > 64) { k.eheys = eheysTarkistus(k, a); globalThis.__nykays(o, k, Hpx, s); }   // nykäysmittari (render.mjs --nykays): nivelpisteet ja eheyslöydöt talteen, ei vaikuta kuvaan
  return k;
}

// Eheystarkistus (vain mittarille): palauttaa löydöt [nivel, arvo, selite] ja kaukokyynärvarren syvyystilan (sy: 1 = edessä, pk: peittää runkoa/päätä).
const EHEYS_PITUUS = 0.02, EHEYS_TAIPUMA = 1.5;   // pituuspoikkeama 2 %, taipumasuunnan sietorajan (astetta)
function eheysTarkistus(k, a) {
  const l = [];
  const kulmaKaksi = (p0, p1, p2) => Math.atan2(cross2(sub(p1, p0), sub(p2, p1)), dot(sub(p1, p0), sub(p2, p1))) / D;   // + = vastapäivään
  const pit = (nimi, p, q, L) => { const d = len(sub(q, p)); if (!Number.isFinite(d) || abs(d / L - 1) > EHEYS_PITUUS) l.push([nimi, +(d / L - 1).toFixed(3), 'luun pituus poikkeaa ' + (100 * (d / L - 1)).toFixed(1) + ' %']); };
  const ly = (x) => 1 - clamp(x || 0, 0, 0.85);
  pit('kE.olkavarsi', k.kE.S, k.kE.E, OLKA * ly(a.lyhE)); pit('kE.kyynarvarsi', k.kE.E, k.kE.W, KYYNAR * ly(a.lyhKE));
  pit('kT.olkavarsi', k.kT.S, k.kT.E, OLKA * ly(a.lyhT)); pit('kT.kyynarvarsi', k.kT.E, k.kT.W, KYYNAR * ly(a.lyhKT));
  pit('KE.reisi', k.HE, k.KE, REIS); pit('KE.saari', k.KE, k.AE, SAARI); pit('KT.reisi', k.HT, k.KT, REIS); pit('KT.saari', k.KT, k.AT, SAARI);
  for (const [n, kk] of [['kE', k.kE], ['kT', k.kT]]) {   // kyynärpää taipuu vain koukistussuuntaan (+ = vastapäivään kuvatasossa, kuten dirA)
    const ang = kulmaKaksi(kk.S, kk.E, kk.W);
    if (ang < -EHEYS_TAIPUMA) l.push([n + '.E', +ang.toFixed(1), 'kyynärpää väärään suuntaan (yliojennus) ' + ang.toFixed(1) + ' astetta']);
    const rk = nrm(sub(kk.W, kk.E)), ra = abs(Math.atan2(rk[0] * kk.hx[1] - rk[1] * kk.hx[0], dot(rk, kk.hx)) / D);
    if (ra > RANNE_RAJA + 0.5 && !((n.endsWith('E') ? a.lyhKE : a.lyhKT) > 0.05)) l.push([n + '.W', +ra.toFixed(1), 'ranne yli rajan (' + ra.toFixed(1) + ' > ' + RANNE_RAJA + ')']);
    if (len(sub(kk.S, k.P2)) > 1.1) l.push([n + '.S', +len(sub(kk.S, k.P2)).toFixed(2), 'olkapää irti rungosta']);
  }
  for (const [n, H, K, A0] of [['KE', k.HE, k.KE, k.AE], ['KT', k.HT, k.KT, k.AT]]) {   // polvi taipuu eteen (myötäpäivään reisi -> sääri)
    const ang = kulmaKaksi(H, K, A0);
    if (ang > EHEYS_TAIPUMA) l.push([n, +ang.toFixed(1), 'polvi väärään suuntaan ' + ang.toFixed(1) + ' astetta']);
  }
  // KIELLETYT ELEET (saannot.md 19/19b): nimet alkavat 'ele.'; render.mjs erottaa ne omaan osioonsa
  const sis = (kk) => 180 - abs(kulmaKaksi(kk.S, kk.E, kk.W)), kE = k.kE, kT = k.kT, iE = sis(kE), iT = sis(kT);
  for (const [n, kk, ii] of [['kE', kE, iE], ['kT', kT, iT]]) if (kk.W[1] > kk.S[1] + 0.05 && ii > 150 && !((n === 'kE' ? (a.lyhE || 0) + (a.lyhKE || 0) : (a.lyhT || 0) + (a.lyhKT || 0)) > 0.15)) l.push(['ele.' + n + '.ranne_ylhaalla_suorana', +ii.toFixed(0), 'ranne olkapään yläpuolella ja kyynärkulma ' + ii.toFixed(0) + ' astetta (yli 150): suora nostettu käsi']);
  if (iE > 170 && iT > 170) l.push(['ele.kyynarpaat_lukossa', +Math.min(iE, iT).toFixed(0), 'molemmat kyynärpäät lähes suorat (yli 170 astetta)']);
  {
    const ulos = (kk) => len(sub(kk.W, kk.S)) > 1.2, ys = (kk) => abs(kk.W[1] - kk.S[1]) < 0.5;
    const ps = (((a.kPeiliE || 0) + (a.kPeiliT || 0)) % 1 + 1) % 1, pe = Math.min(ps, 1 - ps);
    if (ulos(kE) && ulos(kT) && ys(kE) && ys(kT) && pe > 0.3) l.push(['ele.kammenet_vastakkain', +pe.toFixed(2), 'molemmat ranteet olkapään korkeudella, kämmenet eri suuntiin (toinen ylös, toinen alas)']);
    const ylos = (kk) => kk.W[1] - kk.E[1] > 0.55 * KYYNAR, alas = (kk) => kk.E[1] - kk.W[1] > 0.55 * KYYNAR, vaaka = (kk) => abs(kk.E[1] - kk.S[1]) < 0.35 * OLKA;
    if (vaaka(kE) && vaaka(kT) && ((ylos(kE) && alas(kT)) || (alas(kE) && ylos(kT)))) l.push(['ele.hakaristi_taite', 1, 'kädet taittuvat vastakkaisiin suuntiin suorassa kulmassa (toinen kyynärvarsi ylös, toinen alas, olkavarret vaakaan)']);
  }
  if (k.nan) l.push(['luuranko', 'NaN', 'ei-äärellinen luku asennossa tai luurangossa (korvattu oletuksella tai lepoasennolla)']);
  return { l, sy: k.syvT && k.syvT.edessa ? 1 : 0, pk: k.syvT && k.syvT.peittaa ? 1 : 0 };
}
const cross2 = (a, b) => a[0] * b[1] - a[1] * b[0];

// Yksittäinen käsi kohtauksen omaan piirtoon (esim. K05: pyyhkeen päälle). Sama muoto, sama ääriviiva ja samat värit kuin hahmon oma käsi.
// o: ranne [x, y] (kuvakoordinaatit, canvasin nykyisessä muunnoksessa), suunta [dx, dy] (yksikkövektori ranteesta sormenpäihin),
// H (pään mitta px, sama kuin hahmon korkeus / 7,5), peili 1 | -1 (peukalon puoli), ote 0..1 (0 rento käsi, 1 sormet kiertyneet otteeseen),
// varit { iho, ihoVarjo, viiva } (oletus: KEHOVARIT iho, ihoV, viiva).
export function piirraKasi(c, o) {
  const { ranne, suunta, H, peili = 1, ote = 0, varit = {} } = o;
  const iho = varit.iho || KV.iho, ihoV = varit.ihoVarjo || KV.ihoV, viivaV = varit.viiva || KV.viiva;
  // muoto (0..6, kuten asennon kE) ohittaa otteen; kierto astetta kyynärvarren akselin ympäri; puoli 'T' (oletus: kämmen näkyy) | 'E' (kämmenselkä); kyna 0..1
  const as = o.muoto != null ? kasiAsento(o.muoto, o.kyna || 0) : kaL(KASIT[0], KASIT[2], clamp(ote, 0, 1));
  const K3 = kasi3(as, (o.kierto || 0) * D, o.puoli === 'E' ? -1 : 1, o.kyna || 0);
  const hx = nrm([suunta[0], -suunta[1]]), hy = perp(hx), ym = peili >= 0 ? 1 : -1;   // maailmaksi (y ylös), kuten hahmon omassa piirrossa
  const H2 = ([x, y]) => add(mul(hx, x * KS), mul(hy, y * ym * KS));
  const KY = kasiYksikot(K3, H2, 0.04 * KS * H);
  const vr = (os) => os.map((u) => (u.vari === KV.iho ? { ...u, vari: iho, varjo: u.varjo ? ihoV : u.varjo } : u));
  const Y = { L: [-0.53, 0.85], lw: max(1.1, 0.0075 * H) / H, siluetti: null, vaanna: (ps) => ps, viiva: viivaV };
  c.save(); c.translate(ranne[0], ranne[1]); c.scale(H, -H);
  piirraYksikko(c, { z: 0, osat: [...vr(KY.taka), { muoto: [KY.massa], vari: iho, varjo: ihoV, siirto: 0.045 }, ...vr(KY.etu)] }, Y);
  c.restore();
}

// k7: polkupyörä ilman ajajaa (samat x, y, korkeus, suunta, alhaalta kuin piirraKeho; x = keskiön kohta maassa).
// vaihe = kammen kierros. osa: 'kaikki' (oletus) | 'taka' (kaukokampi, pyörät, runko) | 'etu' (lähikampi).
export function piirraPyora(ctx, o) {
  const Hpx = (o.korkeus || 400) / 7.5, s = o.suunta === -1 ? -1 : 1, lod = clamp((Hpx - 20) / 30, 0, 1);
  const c = clamp(o.alhaalta || 0, 0, 0.8);
  const vp = (p) => (c > 0 ? [p[0] / (1 + (c * max(p[1], -1)) / 7.5), (7.5 / c) * log(1 + (c * max(p[1], -1)) / 7.5)] : p);
  const Y = { L: [-0.53 * s, 0.85], lw: max(1.1, 0.0075 * Hpx) / Hpx, siluetti: o.siluetti || null, vaanna: (ps) => ps.map(vp) };
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s * Hpx, -Hpx);
  // o.kampi = kampien kierros erikseen (taluttaessa vakio); o.z0, o.z1 = piirrä vain osat, joiden syvyys on välillä [z0, z1) (kädet kahvojen ympärille: kaukokahva 1,42, lähikahva 1,5)
  for (const [z, os] of pyoraOsat(o.vaihe || 0, lod, o.kampi ?? (o.vaihe || 0))) if ((o.osa === 'taka' ? z < 1.6 : o.osa === 'etu' ? z >= 1.6 : true) && (o.z0 == null || z >= o.z0) && (o.z1 == null || z < o.z1)) piirraYksikko(ctx, { z, osat: os }, Y);
  ctx.restore();
}

// selin 3/4: niska, tukan massa suortuvina (kärjet niskaan), korva tukan alla, poski ja leuka kadonneena profiilina
function piirraTakaraivo(c, k, Y, tuuliU) {
  const Hc = add(k.N, mul(k.hu, 0.62));
  const P = (x, y) => add(Hc, add(mul(k.hf, x), mul(k.hu, y)));
  const w = tuuliU * 0.14;
  // pää ja niska iholla: poski ja leuka oikealla (kasvot poispäin), niska alas hartioihin
  const iho = kayra([[0.22, 0.3], [0.3, 0.1], [0.31, -0.12], [0.26, -0.3], [0.17, -0.42], [0.1, -0.5], [0.1, -0.78, 1], [-0.32, -0.8, 1], [-0.3, -0.5], [-0.38, -0.1], [-0.3, 0.3], [0.0, 0.48]].map(([x, y, t]) => [...P(x, y), t]), true, 5);
  const korva = kayra([[0.04, -0.06], [0.12, -0.04], [0.17, -0.12], [0.16, -0.25], [0.09, -0.3], [0.04, -0.22]].map(([x, y]) => P(x, y)), true, 4);
  // tukka: täyteläinen massa takaraivolla, suortuvien kärjet niskassa, korvan takana ja ohimolla
  const tukka = kayra([
    [0.26, 0.34], [0.2, 0.5], [0.02, 0.62], [-0.24, 0.6], [-0.42, 0.44], [-0.5, 0.16], [-0.48 + w * 0.3, -0.14], [-0.42 + w * 0.7, -0.4, 1],
    [-0.36, -0.3], [-0.31 + w, -0.52, 1], [-0.24, -0.38], [-0.18 + w, -0.56, 1], [-0.11, -0.4], [-0.05 + w * 0.8, -0.5, 1], [-0.01, -0.33],
    [0.03, -0.18], [0.02, -0.04], [0.08, 0.06], [0.14, 0.02, 1], [0.17, 0.14], [0.24, 0.18, 1], [0.23, 0.26],
  ].map(([x, y, t]) => [...P(x, y), t]), true, 5);
  const su = (q, ww) => ({ pts: nauha(kayra(q.map(([x, y]) => P(x + w * 0.4 * max(0, -y), y)), false, 4), (t) => ww * sin(PI * t) * (1 - 0.3 * t)), vari: KV.tukkaV });
  const suortuvat = [su([[-0.04, 0.6], [-0.26, 0.38], [-0.36, 0.0], [-0.36, -0.3]], 0.022), su([[0.08, 0.56], [-0.1, 0.32], [-0.18, -0.04], [-0.2, -0.34]], 0.02), su([[0.18, 0.44], [0.04, 0.24], [-0.04, -0.06], [-0.06, -0.3]], 0.018)];
  piirraYksikko(c, { osat: [{ muoto: [iho], vari: KV.iho, varjo: KV.ihoV, siirto: 0.12, viivat: [viiva([P(0.2, -0.36), P(0.12, -0.44), P(0.04, -0.47)], 0.012, KV.ihoV)] }] }, Y);
  piirraYksikko(c, { osat: [{ muoto: [korva], vari: KV.iho, varjo: KV.ihoV, siirto: 0.05, oma: true }] }, Y);
  piirraYksikko(c, { osat: [{ muoto: [tukka], vari: KV.tukka, varjo: KV.tukkaV, siirto: 0.22, viivat: suortuvat }] }, Y);
}

function piirraLuut(c, k, Hpx, vp) {
  c.strokeStyle = 'rgba(200,0,0,0.8)'; c.lineWidth = 1.5 / Hpx;
  const L = (...p) => { c.beginPath(); const q = p.map(vp); c.moveTo(q[0][0], q[0][1]); for (const r of q.slice(1)) c.lineTo(r[0], r[1]); c.stroke(); };
  L(k.HE, k.KE, k.AE); L(k.HT, k.KT, k.AT); L(k.P0, k.P1, k.P2, k.N);
  L(k.kE.S, k.kE.E, k.kE.W); L(k.kT.S, k.kT.E, k.kT.W);
}
