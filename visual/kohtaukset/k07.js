// VALO (13b): matala aurinko kuvassa vasemmalla (ruutu x~430, y 470->592, laskee jonon reunalle); kaikki varjot lankeavat oikealle ja hieman alas (valo.heitto [0.7,0.28]), kirkas ilta, terävä varjo.
// Hänen varjonsa (maaVarjo) on kiinni maassa: jokainen siluetin piste heitetään maan pinnalle sen KORKEUDESTA PAIKALLISEN MAAN YLÄPUOLELLA (jalkapohja = korkeus 0 = varjon alku,
// ilmassa oleva jalka irtoaa varjostaan), ja varjo seuraa rinteen kaltevuutta. Jalat asetetaan rinteessä maahan (jalkojen korkeus lakiY:n mukaan).
// k07 "Tunturi · ruska" – versio 4 (käsikirjoitus v3 K07 + 3.2a: kortti vain pienenä esineenä kädessä, ei lähikuvaa, ei peukaloa).
// Kirjasto: visual/kortti.js + kohtaukset/tunturi.js + kortti_esine.js (vain korttiKuvaKehoon).
// KEVYT LOHKO (paatos .. matala_askel_009): hän JUOKSEE ylös rinnettä, vaivaiskoivun lehdet värisevät (tremolo), riekko lähtee lentoon
// (korkea_askel_016, siivet lyövät ylös-alas). TUMMA LOHKO (matala_askel_009 ->): laki, hän leveässä asennossa alhaalta nähtynä, porotokka
// virtaa rinnettä. KORTTI (aksentti_B_053 .. aksentti_B_055): pieni kortti hänen kädessään kokokuvassa maisemaa vasten, kamera lähestyy hiljalleen,
// kortti taskuun; vapautuva aika: kamera lähestyy kasvoja (lähikuva) ennen huutoa. HUUTO (tasanne_ff_001: huippu): suu auki, kaiku.
// Jokainen viulujen (jousiaksentti, voima01 >= 0.7, yhdistetty 0.45 s) isku saa OMAN porotokan jäsenen reagoimaan iskun hetkellä (dt >= 0, ei ennakkoa):
// pää nousee, korva kääntyy, hypähdys, sorkat polkevat, tokka aaltoilee iskun kohdasta eteenpäin. aksentti_A_015–017 = kolme etualan poroa (pysähtyvät iskun JÄLKEEN).
// Aurinko laskee kohti tunturijonoa; hänen valonsa liukuu K08:n alkuvaloon (aksentti_A_017 -> pudotus_002), jotta saumassa ei ole hyppyä.
// pudotus_002 on K08:n ensimmäinen hetki (kohtausraja): K07 päättyy auringon ollessa jonon reunalla (592), kamera (1000,595,zoom 1.75) ja valo = K08:n alku.
// Käyttö: visual/index.html?kohtaus=k07
//
// ANKKURITAULUKKO (CLAUDE.md 1; kolmas sarake = aikavakio / muoto)
//   näkyvä asia / liike                          | cue / kanava                                      | aikavakio
//   -- viisi musiikkikerrosta (käsikirjoitus 3.4) --
//   1 PULSSI: juoksun askelkierto (paikka/askel) | integroitu orkesteri_aanekkyys (S.voima m2 k1.5)  | askel = kuljettu matka (D = 8/3 * ankkuroituneen jalan matka)
//             kaiun renkaat (yksi per isku)      | iskut >= huippu (3 ensimmäistä)                   | rengas 1.6 s
//             poro reagoi viulun iskuun          | aksentit: soitinlaji jousiaksentti, voima01>=0.7  | pää tau 0.045 s, hyppy 0.30 s, korva 0.06 s, sorkat 0.18 s värähdys
//             tokka aaltoilee iskun kohdasta     | sama isku, viive = matka / 900 px/s              | amplitudi 0.3 * exp(-matka/520), eteen täysi, taakse puolet
//   2 MELODIA: hengitys, katse ja pää huudossa   | korkea (puhaltimet) S.pehmea 0.2/1.0; huippu = orkesteri_aanekkyys max tasanteessa | 0.2 / 1.0 s
//   3 BASSO/maa: porotokka virtaa rinnettä        | integroitu orkesteri_aanekkyys (jouset = maa)     | S.voima m3 k1
//             leveä asento, kamera alas          | matala_askel_009 (matala sisään)                  | asento 1.2 s, kamera smoothstep -> aksentti_B_053
//   4 SOITIN: huilu+tremolo = lehtien väre       | tremolo (ohjaus), vaimenee matala_askel_009:ssä    | S.pehmea 0.05/0.3; väreen vaihe S.voima(tremolo) kerroin 110
//             huilu = riekko lähtee lentoon      | korkea_askel_016 (korkea sisään); siipien lyönti: S.voima(korkea) | siipi vaihe = 65 * ∫korkea
//             sellot/torvet = tumma lohko        | matala_askel_009 (matala +15 dB), kaiku = torven ääni (kayratorvet-kanava ~0, ei käytetty)
//   5 PIDETYT/sisääntulot: leveä asento pitää     | tasanne_ff_001 alku..loppu (huuto), korkea_askel_017 (sisään)
//   -- yksittäiset --
//   nousu laelle, jarrutus (nopeus jatkuva)       | integroitu orkesteri_aanekkyys, normitettu paatos .. matala_askel_009 | g(): loppu 20 % hidastuu nollaan
//   juoksu -> leveä asento                         | matala_askel_009                                  | 1.2 s
//   käsi ottaa kortin povitaskusta rintaan (TOIMINNOT.korttiTaskuun 1->0) | aksentti_B_053 (ennen)           | smoothstep 1.2 s, päättyy 0.2 s ennen
//   kamera lähestyy korttia hiljalleen            | aksentti_B_053 .. aksentti_B_055                  | smoothstep
//   käsi panee kortin povitaskuun, käsi palaa (korttiTaskuun 0->1) | aksentti_B_054-0.2 s .. aksentti_B_055 | smoothstep 1.08 s
//   kamera lähestyy kasvoja (lähikuva)            | aksentti_B_055 .. huippu                          | smoothstep, zoom 3.1 -> 7.0
//   rinta aukeaa, leuka ylös (ennakko)            | tasanne_ff_001.alku+0.4 .. huippu                  | smoothstep; ulos tasanteen lopussa 1.2 s
//   huuto: suu auki, pää taakse                   | huippu (ennakko 0.5 s) .. tasanne_ff_001.loppu    | sisään 0.5 s, ulos 0.9 s
//   kamera nousee laen yli                        | tasanne_ff_001.loppu .. aksentti_A_015            | smoothstep
//   katse alas tokkaan                            | tasanne_ff_001.loppu+0.5 .. aksentti_A_015        | smoothstep
//   poro 1/2/3 reagoi + pysähtyy iskun jälkeen    | aksentti_A_015 / _016 / _017                       | reaktio heti (dt>=0), pysähtyy 0.5 s (hidastuvuus)
//   hän nyökkää kutakin poroa kohti iskun hetkellä| aksentti_A_015 / _016 / _017 (S.ennakoi ennen 0)  | 0 ennen / 0.9 jälkeen
//   hänen pään nykäys jokaisella viulun iskulla   | viulun iskut (S.ennakoi ennen 0)                  | 0.5 s
//   katse nousee aurinkoon                        | aksentti_A_017 .. pudotus_002                      | smoothstep
//   askel laelta alas, jalka laskeutuu iskuun     | aksentti_A_015 / _016 / _017 (jalka T, E, T)       | nosto 1.0 / 0.5 / 0.65 s ennen iskua, smoothstep; jalat maailmassa kiinni, lantio = jalkojen keskikohta
//   kädet rentoutuvat lanteelta, heiluvat askeleen mukana | aksentti_A_015 - 1.6 .. - 0.6; heilunta = jalkojen etäisyys | smoothstep 1.0 s
//   käsi ottaa kortin povitaskusta (korttiTaskuun 1->0) | aksentti_A_017 + 0.2 .. + 1.4                 | smoothstep 1.2 s
//   kortti nousee auringon viimeistä valoa kohti  | aksentti_A_017 + 1.4 .. pudotus_002                | smoothstep (loppu nopeus 0)
//   aurinko laskee kohti tunturijonoa             | paatos .. tasanne_ff_001.loppu .. pudotus_002      | lineaarinen, sitten Hermite-spline (nopeus jatkuva, loppu 0 = K08:n alku)
//   valo (väri, savy, reuna, heitto, varjo) -> K08:n alku | aksentti_A_017 .. pudotus_002                | smoothstep 2.3 s
//   SAUMA kamera -> K08:n alkukamera (1093,606,1.75)| aksentti_A_015 .. pudotus_002 (SAUMA.kamera)       | smoothstep; K08:n suodatin alkaa 0.5 s ennen pudotus_002:ta, siksi ei P0
//   porot kävelevät harjanteen taa (ei alfaa)     | aksentti_A_017+0.3 (+0.45*hash viive) .. pudotus_002-0.2 | smoothstep, lasku 2.9 * poron korkeus (F=ma: lähtö nollasta)
//   K08:n esineet (vaivaiskoivu 1430, kivi 1745, etukivet ja -varvut D 0.72) ruskan väreissä | tulevat kuvaan, kun ulkona ruudusta ja D-s >= 0.18 (ulkonaAika) | ei alfaa; varjo liukuu dusk-arvolla
//   K07:n omat pensaat                            | poistuvat kun ruudun ulkopuolella (tB .. tasanne_ff_001.loppu+0.5) | ei alfaa; jos ei koskaan ulkona, poistettu kokonaan
//   jalat maahan rinteessä, lonkka alas rinteessä | lakiY(h.x) (nilkka +-0.6 pään korkeutta), ly -0.45*rinne | jatkuva; varjon pituus lyhenee jyrkässä alamäessä: sx/(1+1.5*Gs)
//   tuuli: tukka, helma, pensaat, koivut          | orkesteri_aanekkyys (S.pehmea, S.voima jousi)      | viive helma 0.55, tukka 0.2 s
// Kamera liikkuu koko ajan (yksikään jakso > 2 s paikallaan); hän hengittää (korkea-kanava) ja heilahtaa (tuuliV).
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT, TOIMINNOT, kavely, sekoitaAsento, piirraKeho } from '../keho.js';
import { ILMEET } from '../hahmo.js';
import { korttiKuvaKehoon } from './kortti_esine.js';
import { maisema, poro, hahmoX, pensas, kivi, lakiY, tokkaY, LAKI, RINNE_D, CX, CY, sekoitaVari, PAL_RUSKA as P } from './tunturi.js';

const LEVEA = 1.2, HUUTO = { sisaan: 0.5, ulos: 0.9 };
const HAHMO_H = 220, PH = HAHMO_H / 7.5;                   // hahmon korkeus viitetasolla; pään mitta px
// laelta alas: kolme askelta (aksentti_A_015-017: jalka LASKEUTUU iskun hetkellä, nosto 0.5 s ennen). Jalat ovat maailmassa kiinni suunnitelluissa paikoissa (ei liukumista),
// lantio = jalkojen keskikohta. jalka = lentävä jalka (T kaukojalka, E lähijalka), pit = kuinka monta pään mittaa edelle toista jalkaa se laskeutuu. Askelmatka ASK_D päättyy saumaan
// (K08:n alku x 1250), joten laelle tullaan ASK_D verran aiemmin.
const ASK = { kesto: [1.0, 0.5, 0.65], jalka: ['T', 'E', 'T'], pit: [0.5, 1.0, 0.8], nosto: [0.5, 0.4, 0.4], E0: 1.15, T0: -1.1 };
const ASK_D = (() => { let e = ASK.E0, t = ASK.T0; ASK.jalka.forEach((f, i) => { if (f === 'T') t = e + ASK.pit[i]; else e = t + ASK.pit[i]; }); return ((e + t) / 2 - (ASK.E0 + ASK.T0) / 2) * (HAHMO_H / 7.5); })();
const REITTI = { x0: 2000, x1: LAKI.x + 10 + ASK_D };      // nousu oikealta rinteeltä laelle
const ZOOM = { juoksu0: 1.6, juoksu1: 2.0, keski: 2.6, kortti: 3.1, puoli: 7.0, yli: 2.0, loppu: 1.75 };   // juoksu: hahmo yli 30 % kuvan korkeudesta
const PORO = { h: 46, n: 30, nopeus: 55, kohde: [560, 700, 830], hidastus: 0.5 };
// poron reaktio viulun iskuun (dt = t - isku >= 0): pää nousee (tau 0.045 s), pito, palautuu; hyppy ballistinen 0.30 s; sorkat värähtävät; korva kääntyy
const REA = { kynnys: 0.7, yhdista: 0.45, paaTau: 0.045, paaPito: 0.75, paaPalaa: 0.55, hyppyKesto: 0.30, hyppyKorkeus: 0.2, jalkaAmp: 0.35, jalkaJakso: 0.18, jalkaTau: 0.25,
  aalto: 900, aaltoAmp: 0.3, aaltoMatka: 520, ikkuna: 4.5, kuuluu: [140, 1780, 260, 1010] };
const FR = [0.5, 0.28, 0.74, 0.4, 0.62, 0.18, 0.84, 0.34, 0.68];     // kohdeslotit ruudun leveydestä: reagoivat porot hajaantuvat kuvaan
const SAUMA = { kamera: [1093, 606] };   // K08:n ensimmäisestä ruudusta mitattu kamera (K08:n kameran suodatin alkaa 0.5 s ennen tP), tokan ja pensaiden häivytys pudotus_002:een
const VALO08 = { kohti: [-0.95, -0.22], vari: '#B4BEDD', varjo: '#0D1126', heitto: [0.55, 0.08], reuna: 0.45, savy: 0.38, varjoAlfa: 0.105, varjoPit: 0.55, esineVoima: 0.65 };   // K08:n alkuvalo
const HUUTO_ILME = { ...ILMEET.paatos, huuto: 0.8, suuAukko: 0.95, leukaAlas: 0.75, suuLeveys: 0.35, suuKaari: 0.35, kulmaKurtistus: 0.1, kulmaSisa: 0.1, luomiAukko: 0.7, katseY: -0.1, poskiJannitys: 0, alaluomiJannitys: 0, leuanTyonto: 0, nyokkays: 0 };
const JUOKSU_ILME = { ...ILMEET.paatos, suuAukko: 0.22, suuKaari: 0.2, kulmaKurtistus: 0.1, katseY: -0.15 };
const LINTU = { kupu: '#F1E7D4', kupuV: '#C9B79B', selka: '#6B4A38', selkaV: '#4A3329', pyrsto: '#2E2428', nokka: '#2A2228', silma: '#1E1A20' };
const KAIKU = { kesto: 1.6, nopeus: 26, r0: 4 };         // renkaan lähtösäde ja nopeus (viitetason px/s; puolikuvassa zoom ~7)
const SIIPI = { kerroin: 65, kulma0: 175, ala: 240, ylos: 110 };   // siiven suunta asteina: lepo 175 (taakse), ylös 110, alas 240

// ---------------- juoksusykli (keho.js:n kavely ei riitä: ei lentovaihetta, kädet suorina) ----------------
const DR = Math.PI / 180;
const rotp = (a, t) => [a[0] * Math.cos(t) - a[1] * Math.sin(t), a[0] * Math.sin(t) + a[1] * Math.cos(t)];
const KANTA = [-0.24, -0.28], PAKIA = [0.55, -0.28];
const tasaJ = (x) => [x, 0.28, 0];
const kantaJ = (x, k) => { const p = rotp(KANTA, -k * DR); return [x - p[0], -p[1], k]; };
const pakaJ = (x, k) => { const p = rotp(PAKIA, -k * DR); return [x - p[0], -p[1], k]; };
const ilmaJ = (x, y, k) => [x, y, k];
// neljä avainta 1/8 välein (isku, puristus, työntö, irtoaminen); keyt 4..7 peilattu. Ankkuroituneen jalan nilkka liikkuu tasaisesti
// 1.109 -> -1.391 pään mittaa kolmessa välissä (3/8 sykliä), joten askelen pituus = nopeus * sykli ja jalat eivät liu'u.
const JK = [
  { ly: 3.95, s1: 9, s2: 12, kaula: 2, paa: -3, vE: [-45, 88, 6], vT: [40, 96, 0], jE: kantaJ(0.95, -15), jT: ilmaJ(-1.5, 1.0, 62) },
  { ly: 3.70, s1: 11, s2: 13, kaula: 2, paa: -3, vE: [-32, 86, 6], vT: [28, 92, 0], jE: tasaJ(0.276), jT: ilmaJ(-0.3, 1.75, 70) },
  { ly: 4.00, s1: 10, s2: 12, kaula: 2, paa: -3, vE: [0, 86, 4], vT: [0, 90, 0], jE: ilmaJ(-0.558, 0.38, 14), jT: ilmaJ(1.2, 1.75, 30) },
  { ly: 4.30, s1: 9, s2: 11, kaula: 2, paa: -3, vE: [32, 90, 4], vT: [-28, 90, 0], jE: pakaJ(-1.15, 40), jT: ilmaJ(1.55, 1.1, 5) },
];
const JUOKSU_D = (JK[0].jE[0] - JK[3].jE[0]) * (8 / 3) * PH;      // px per sykli (kaksi askelta)
const peilaaK = (a) => ({ ...a, jE: a.jT, jT: a.jE, vE: a.vT, vT: a.vE });
function juoksu(v) {
  const w = (((v % 1) + 1) % 1) * 8, i = Math.floor(w), f = w - i;
  const avain = (j) => { const jj = j % 8, a = JK[jj % 4]; return { ...ASENNOT.kavely_kontakti, kE: 1, kT: 1, olat: 0.05, ...(jj < 4 ? a : peilaaK(a)) }; };
  return sekoitaAsento(avain(i), avain(i + 1), f);
}

// tokan jäsen i virtausparametrilla flow: paikka, koko, kävely/laidunnus (laiduntava = hitaampi, pää alhaalla)
function tokkaPoro(i, flow) {
  const W = 3200, laid = hash(i * 8.3) < 0.3, kv = laid ? 0.45 : 1;
  const x = ((((((i + 0.6 * hash(i * 3.7)) / PORO.n) * W + PORO.nopeus * flow * (0.85 + 0.3 * hash(i * 1.3)) * kv) % W) + W) % W) - 1100;
  return { x, y: tokkaY(x) - 30 + 45 * hash(i * 5.9), h: PORO.h * (0.85 + 0.25 * hash(i * 2.2)), suunta: 1, vaihe: flow * 0.9 * kv + hash(i * 7.1),
    paa: laid ? 0.06 + 0.05 * Math.sin(flow * 3 + i) : 0.25 + 0.15 * Math.sin(flow * 2 + i), liike: laid ? 0.55 : 1 };
}
// poron reaktio iskuun: dt = t - isku; a = voimakkuus. Alku täsmälleen iskun hetkellä (dt < 0 -> ei mitään).
function rea(dt, a) {
  if (dt < 0 || dt > REA.ikkuna || a <= 0) return null;
  const nousu = 1 - Math.exp(-dt / REA.paaTau), pito = dt < REA.paaPito ? 1 : Math.exp(-(dt - REA.paaPito) / REA.paaPalaa), u = dt / REA.hyppyKesto;
  return { paa: a * nousu * pito, hyppy: u < 1 ? a * 4 * u * (1 - u) : 0,
    jalka: a * REA.jalkaAmp * Math.sin((2 * Math.PI * dt) / REA.jalkaJakso) * Math.exp(-dt / REA.jalkaTau), liike: a * Math.exp(-dt / 0.4),
    korva: a * Math.min(1, dt / 0.06) * Math.exp(-Math.max(0, dt - 0.25) / 0.35) };
}
// kuvan (1920x1080) piste syvyystason D koordinaateista kameran jälkeen (sama kaava kuin K.nakyma)
function nayttoPiste(x, y, D, cam) { const s = 1 - 1 / cam.zoom, d = Math.max(D - s, 1e-3); return [CX + ((x - CX) * D - (cam.x - CX)) / d, CY + ((y - CY) * D - (cam.y - CY)) / d]; }

// ensimmäinen hetki [t1, t2]:ssa (askel 0.02 s), jolloin laatikko box = [x0, y0, x1, y1] (tason D koordinaatit) on kokonaan kuvan ulkopuolella; vain kun D - s >= minD
function ulkonaAika(V, S, box, D, t1, t2, minD = 0) {
  for (let t = t1; t <= t2; t += 0.02) {
    const cam = kamera(t, S, V); if (D - (1 - 1 / cam.zoom) < minD) continue;
    const a = nayttoPiste(box[0], box[1], D, cam), b = nayttoPiste(box[2], box[3], D, cam);
    if (b[0] < -40 || a[0] > 1960 || b[1] < -40 || a[1] > 1120) return t;
  }
  return null;
}
// K07:n omat pensaat (laki D 1, kaksi muuta erikseen): jäävät vain jos ne ovat K08:n alkukuvan ulkopuolella; muuten ne poistuvat kuvasta sillä hetkellä, kun ne ovat lähikuvassa ruudun ulkopuolella
const PENSAAT = [[880, 120, 34, 1], [1560, 140, 40, 2], [1000, 80, 26, 3], [1380, 110, 34, 4], [1730, 130, 38, 5], [1950, 120, 36, 6]];
// K08:n kiinteät esineet (paikat k08.js:stä): vaivaiskoivu (D 0.95), lisäkivi x 1745, etualan kivet ja varvut (D 0.72)
const KOIVU08 = { x: 1430, D: 0.95 }, KIVI08 = [1745, 17, 31];
const ETU08 = Array.from({ length: 12 }, (_, i) => { const x = 640 + 150 * i + 40 * hash(i * 3.3); return { i, x, yy: lakiY(x) + 190 + 40 * hash(i * 5.1), kivi: i % 3 === 0, r: 20 + 14 * hash(i * 1.7), w: 80 + 40 * hash(i), h: 30 + 18 * hash(i * 2.1) }; });

function valmistele(S) {
  const ta = (id) => { const c = S.cue(id); return c.t ?? c.alku; };
  const t0 = S.aikaAnkkurista('paatos');
  const tM = ta('matala_askel_009'), tR = ta('korkea_askel_016');
  const tB = ta('aksentti_B_053'), tUp = ta('aksentti_B_054'), tCE = ta('aksentti_B_055');
  const ff = S.cue('tasanne_ff_001');
  let tH = ff.alku, aH = -1;
  for (let x = ff.alku; x <= ff.loppu; x += 0.05) { const a = S.kanava('orkesteri_aanekkyys', x); if (a > aH) { aH = a; tH = x; } }
  const dim = S.cue('dim_aalto_013'), tLoppu = S.cue('pudotus_002').t;
  const poroT = ['aksentti_A_015', 'aksentti_A_016', 'aksentti_A_017'].map(ta);
  const kaikuT = (S.ev.iskut || []).filter((x) => x >= tH).slice(0, 3);
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const eten = S.voima((t) => 0.25 + A(t), { massa: 2, kitka: 1.5 });
  const F = (t) => eten.paikka(t);
  const tokka = S.voima((t) => 0.2 + A(t), { massa: 3, kitka: 1 });
  const tuuliV = S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 });
  const tuuliH = S.pehmea('orkesteri_aanekkyys', 0.3, 1.2);
  const henki = S.pehmea('korkea', 0.2, 1.0);
  const trem = S.pehmea('tremolo', 0.05, 0.3);
  const tremV = S.voima('tremolo', { massa: 0.05, kitka: 1, kerroin: 110 });
  const siipiV = S.voima('korkea', { massa: 0.05, kitka: 1, kerroin: SIIPI.kerroin });
  // viulujen iskut: jousiaksentti, voima01 >= kynnys; lähekkäiset (0.45 s) yhdistetään vahvimpaan; aksentti_A_015-017 mukana aina
  const jousi = (S.ev.aksentit || []).filter((q) => !q.laulu && q.soitinlaji === 'jousiaksentti' && q.voima01 >= REA.kynnys && q.t >= t0 && q.t < tLoppu - 0.1)
    .sort((p, q) => q.voima01 - p.voima01);
  const valitut = [];
  for (const q of jousi) if (!valitut.some((v) => Math.abs(v.t - q.t) < REA.yhdista)) valitut.push({ t: q.t, v: q.voima01 });
  poroT.forEach((tp) => { if (!valitut.some((v) => Math.abs(v.t - tp) < 0.05)) valitut.push({ t: tp, v: 0.95 }); });
  valitut.sort((p, q) => p.t - q.t);
  const iskuT = valitut.map((v) => v.t);
  // erikoisporot: ajautuvat tokan mukana iskuun asti, pysähtyvät sen JÄLKEEN (hidastuvuus), lähtöpaikka niin että pysähtyvät kohteeseen
  const tau = (t, ts) => { if (t < ts) return t; const u = Math.min(t - ts, PORO.hidastus); return ts + u - (u * u) / (2 * PORO.hidastus); };
  const x0P = poroT.map((ts, i) => PORO.kohde[i] - PORO.nopeus * tokka.paikka(tau(ts + 10, ts)));
  const V = { t0, tM, tR, tB, tUp, tCE, ff, tH, dim, tLoppu, poroT, kaikuT, iskuT, F, tokka, tuuliV, tuuliH, henki, trem, tremV, siipiV, tau, x0P };
  V.linnunX = hahmo(tR, V).x - 190;                          // riekko istuu pensaassa polun varrella, noin 190 px hänen edessään lähdön hetkellä
  // jokaiselle iskulle oma poro: kuvassa näkyvistä tokan jäsenistä se, joka on lähimpänä iskun slottia (FR), ei samaa kuin neljällä edellisellä
  const viimeksi = [];
  V.rea = valitut.map((v, k) => {
    const foc = poroT.findIndex((tp) => Math.abs(tp - v.t) < 0.05), a = 0.5 + 0.5 * clamp((v.v - REA.kynnys) / 0.3, 0, 1);
    if (foc >= 0) return { t: v.t, a, foc, i: -1, x: PORO.kohde[foc] };
    const cam = kamera(v.t, S, V), flow = tokka.paikka(v.t), tgt = FR[k % FR.length] * 1920;
    let paras = -1, ero = 1e9, vara = -1, eroVara = 1e9;
    for (let i = 0; i < PORO.n; i++) {
      if (viimeksi.includes(i)) continue;
      const p = tokkaPoro(i, flow), q = nayttoPiste(p.x, p.y, RINNE_D, cam), e = Math.abs(q[0] - tgt);
      if (e < eroVara) { eroVara = e; vara = i; }
      if (q[0] > REA.kuuluu[0] && q[0] < REA.kuuluu[1] && q[1] > REA.kuuluu[2] && q[1] < REA.kuuluu[3] && e < ero) { ero = e; paras = i; }
    }
    const i = paras >= 0 ? paras : vara; viimeksi.push(i); if (viimeksi.length > 4) viimeksi.shift();
    return { t: v.t, a, foc: -1, i, x: tokkaPoro(i, flow).x };
  });
  // saumaesineet: K08:n esineet ilmestyvät kuvaan vasta kun ne ovat ruudun ulkopuolella (ja kamera tarpeeksi kaukana), K07:n pensaat poistuvat kun ne ovat ulkona
  const nakyy = (box, D) => ulkonaAika(V, S, box, D, V.ff.loppu, V.tLoppu, 0.18) ?? ulkonaAika(V, S, [1e9, 1e9, 1e9 + 1, 1e9 + 1], D, V.ff.loppu, V.tLoppu, 0.18) ?? V.ff.loppu;
  V.uudet = {
    koivu: nakyy([KOIVU08.x - 130, lakiY(KOIVU08.x) - 80, KOIVU08.x + 130, lakiY(KOIVU08.x) + 20], KOIVU08.D),
    kivi: nakyy([KIVI08[0] - 30, lakiY(KIVI08[0]) - 40, KIVI08[0] + 30, lakiY(KIVI08[0]) + 12], 1),
    etu: ETU08.map((o) => nakyy(o.kivi ? [o.x - 60, o.yy - 60, o.x + 60, o.yy + 4] : [o.x - 100, o.yy - 90, o.x + 100, o.yy + 4], 0.72)),
  };
  const pois = (x, y, w, h, D) => ulkonaAika(V, S, [x - w, y - 1.5 * h, x + w, y + 8], D, V.tB, V.ff.loppu + 0.5) ?? -1e9;   // pensas piirretään vain t < tämä
  V.pensasT = PENSAAT.map(([x, w, h]) => pois(x, lakiY(x) + 8, w, h, 1));
  V.pensasT.push(pois(V.linnunX + 10, lakiY(V.linnunX + 10) + 10, 90, 34, 1));
  V.pensasT.push(pois(1150, lakiY(1150) + 16, 120, 40, 0.9));
  return V;
}

// askeleet laelta alas: jalkojen maailmapaikat (pään mittaa eteen = kuvassa vasemmalle), lantion siirtymä hip (pään mittaa), nilkan korkeus ja kulma
function jalat(t, ta) {
  const p = { E: ASK.E0, T: ASK.T0 }, y = { E: 0.28, T: 0.28 }, ang = { E: 0, T: 0 };
  for (let i = 0; i < ASK.jalka.length; i++) {
    const f = ASK.jalka[i], o = f === 'E' ? 'T' : 'E', te = ta[i], ts = te - ASK.kesto[i], to = p[o] + ASK.pit[i];
    if (t <= ts) break;
    if (t >= te) { p[f] = to; continue; }
    const u = (t - ts) / ASK.kesto[i];
    p[f] = lerp(p[f], to, smooth(0, 1, u)); y[f] = 0.28 + ASK.nosto[i] * Math.sin(Math.PI * smooth(0, 1, u));
    ang[f] = 30 * Math.sin(Math.PI * smooth(0, 0.5, u)) - 15 * Math.sin(Math.PI * smooth(0.5, 1, u));
    break;
  }
  const hip = (p.E + p.T) / 2 - (ASK.E0 + ASK.T0) / 2;
  return { hip, fE: p.E - hip, fT: p.T - hip, yE: y.E, yT: y.T, aE: ang.E, aT: ang.T };
}

// hahmon paikka viitetasolla
function hahmo(t, V) {
  const u = clamp((V.F(t) - V.F(V.t0)) / Math.max(V.F(V.tM) - V.F(V.t0), 1e-6), 0, 1);
  const g = (v) => v - (v > 0.8 ? (v - 0.8) ** 2 / 0.4 : 0);
  const x = lerp(REITTI.x0, REITTI.x1, g(u) / g(1)) - jalat(t, V.poroT).hip * PH;
  return { x, y: lakiY(x), u, v: (REITTI.x0 - x) / JUOKSU_D };
}
const nopeus = (t, V) => Math.abs(hahmo(t + 0.03, V).x - hahmo(t - 0.03, V).x) / 0.06;   // px/s

function kamera(t, S, V) {
  const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
  const h = hahmo(t, V);
  const xL = REITTI.x1, yL = lakiY(xL);
  const Pf = [h.x - 150, h.y - HAHMO_H * 0.5];                             // juoksu: hahmo ja rinne
  const Pk = [xL - 60, yL - HAHMO_H * 0.55];                               // keskikuva alhaalta (rinta ja jalat)
  const P2 = [xL + 15, yL + 2 - HAHMO_H * 0.80];                         // lähikuva (kasvot ja rinta)
  const P3 = [1010 + 0.5 * ASK_D, 600], P4 = SAUMA.kamera;                               // laen yli: tokka ja hän (P4 = K08:n alkukamera, mitattu)
  const eB = smooth(V.tM, V.tB, t);
  let zoom, x, y;
  if (t < V.tM) { const e = smooth(V.t0, V.tM, t); zoom = lz(ZOOM.juoksu0, ZOOM.juoksu1, e); x = Pf[0]; y = Pf[1]; }
  else { zoom = lz(ZOOM.juoksu1, ZOOM.keski, eB); x = lerp(Pf[0], Pk[0], eB); y = lerp(Pf[1], Pk[1], eB); }
  if (t > V.tB) zoom = lz(ZOOM.keski, ZOOM.kortti, smooth(V.tB, V.tCE, t));      // kortti: kamera lähestyy hiljalleen
  if (t > V.tCE) { const e = smooth(V.tCE, V.tH, t); zoom = lz(ZOOM.kortti, ZOOM.puoli, e); x = lerp(Pk[0], P2[0], e); y = lerp(Pk[1], P2[1], e); }   // lähikuva kasvoista ennen huutoa
  if (t > V.tH) zoom *= 1 + 0.05 * smooth(V.tH, V.ff.loppu, t);
  if (t > V.ff.loppu) { const e = smooth(V.ff.loppu, V.poroT[0], t); zoom = lz(ZOOM.puoli * 1.05, ZOOM.yli, e); x = lerp(P2[0], P3[0], e); y = lerp(P2[1], P3[1], e); }
  if (t > V.poroT[0]) { const e = smooth(V.poroT[0], V.tLoppu, t); zoom = lz(ZOOM.yli, ZOOM.loppu, e); x = lerp(P3[0], P4[0], e); y = lerp(P3[1], P4[1], e); }
  return { x, y, zoom, kehys: 0 };
}

// riekko: litteä julistemuoto, sivusta. x, y = vartalon keskipiste, koko px (vartalon pituus), suunta -1 = vasemmalle, nousu = ruumiin kallistus (rad, + ylös),
// siipi -1..1 (+1 ylös), istuu 0..1 (siivet kiinni, kyyhöttää)
function riekko(c, o) {
  const { x, y, koko, suunta = -1, nousu = 0, siipi = 0, istuu = 0 } = o;
  c.save(); c.translate(x, y); c.scale(suunta * koko, koko); c.rotate(-nousu);
  const el = (cx, cy, rx, ry, vari, rot = 0) => { c.fillStyle = vari; c.beginPath(); c.ellipse(cx, cy, rx, ry, rot, 0, 2 * Math.PI); c.fill(); };
  const poly = (pts, vari) => { c.fillStyle = vari; c.beginPath(); pts.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.closePath(); c.fill(); };
  const theta = (istuu > 0.5 ? SIIPI.kulma0 : lerp(SIIPI.kulma0, siipi >= 0 ? SIIPI.ylos : SIIPI.ala, Math.abs(siipi))) * DR;
  const siipiP = (vari, vari2, k) => {
    c.save(); c.translate(0.05, -0.1); c.rotate(-theta); c.scale(k * 1.35, k * 1.35);
    poly([[0, -0.14], [0.5, -0.2], [1.0, -0.05], [0.92, 0.06], [0.5, 0.16], [0, 0.14]], vari);
    poly([[0.62, -0.17], [1.0, -0.05], [0.92, 0.06], [0.6, 0.14]], vari2);     // kärjen tumma
    c.restore();
  };
  if (!istuu) siipiP('#7A5A44', LINTU.selkaV, 0.9);                          // kaukosiipi (tumma, takana)
  poly([[-0.42, -0.1], [-0.98, -0.06], [-0.92, 0.12], [-0.42, 0.16]], LINTU.pyrsto);   // pyrstö
  el(0, 0, 0.55, 0.33, LINTU.kupu);                                            // vartalo (vaalea maha)
  c.save(); c.beginPath(); c.ellipse(0, 0, 0.55, 0.33, 0, 0, 2 * Math.PI); c.clip();
  c.fillStyle = LINTU.selka; c.beginPath(); c.moveTo(-0.7, -0.5); c.lineTo(0.7, -0.5); c.lineTo(0.7, -0.06); c.quadraticCurveTo(0, 0.04, -0.7, -0.14); c.fill();
  c.restore();
  el(0.58, -0.2, 0.17, 0.15, LINTU.selka);                                     // pää
  poly([[0.72, -0.24], [0.9, -0.18], [0.72, -0.14]], LINTU.nokka);
  el(0.64, -0.23, 0.028, 0.028, LINTU.silma);
  if (istuu) {   // siipi laskostettuna selän päällä
    poly([[0.25, -0.2], [-0.35, -0.24], [-0.5, -0.08], [0.1, -0.02]], LINTU.kupuV);
  } else {
    el(0.0, 0.33, 0.1, 0.05, LINTU.pyrsto);                                    // jalat piilossa höyhenissä: vain tumma pilkku
    siipiP('#B8946C', LINTU.selka, 1.0);                                      // lähisiipi
  }
  c.restore();
}

const sekoitaIlme = (a, b, k) => { const o = {}; for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) o[key] = lerp(a[key] ?? 0, b[key] ?? 0, k); return o; };

// ---------------- maahan kiinnitetty heittovarjo (13b) ----------------
// Siluetti (sama piirraKeho kuin hahmoX:ssä) heitetään maahan: pisteen (u, v) korkeus z = paikallisen maan tangentti(u) - v; varjo osuu kohtaan
// X = x + sx*z, Y = maa(X) + sy*z. Jalkapohja (z = 0) on varjon alku, ilmassa oleva jalka irtoaa varjostaan, ja varjo seuraa rinteen kaltevuutta.
// Toteutus: hahmo piirretään vektorina (reunat siloiset) affiinilla tangenttikuvauksella; kolme päällekkäistä vaakakaistaa, joista jokaiselle oma kaarevuuskorjaus (maa - tangentti).
let SHD = null;
const puskuri = (b, w, h) => (!b || b.width < w || b.height < h ? new OffscreenCanvas(Math.max(w, b ? b.width : 0), Math.max(h, b ? b.height : 0)) : b);
function maaVarjo(c, K, o) {
  const { x, y, korkeus: h, alfa, pit, maa } = o;
  const V = K.valo, sy = V.heitto[1] * pit;
  if (alfa <= 0.003) return;
  const m = c.getTransform(), W = c.canvas.width, H = c.canvas.height, rs = H / 1080;
  const sc = Math.sqrt(Math.abs(m.a * m.d - m.b * m.c)), k1 = sc / rs;
  const fx = m.a * x + m.c * y + m.e, fy = m.b * x + m.d * y + m.f, hd = h * sc;
  if (fy > H + 0.05 * hd || fy + 1.9 * hd < 0 || fx + 2.4 * hd < 0 || fx - hd > W) return;
  const bw = Math.ceil(1.7 * hd), bh = Math.ceil(1.3 * hd), ox = Math.round(bw * 0.5), oy = Math.round(1.18 * hd);
  const bx0 = Math.max(0, Math.floor(fx - hd)), by0 = Math.max(0, Math.floor(fy - 0.5 * hd)), bx1 = Math.min(W, Math.ceil(fx + 2.4 * hd)), by1 = Math.min(H, Math.ceil(fy + 1.9 * hd));
  if (bx1 <= bx0 || by1 <= by0) return;
  SHD = puskuri(SHD, W, H);
  const s = SHD.getContext('2d');
  s.setTransform(1, 0, 0, 1, 0, 0); s.globalCompositeOperation = 'source-over'; s.globalAlpha = 1; s.clearRect(bx0, by0, bx1 - bx0, by1 - by0);
  const Gs = (maa(x + 3) - maa(x - 3)) / 6, db = Math.ceil(bh / 3);
  const sx = (V.heitto[0] * pit) / (1 + 1.5 * Math.max(Gs, 0));        // jyrkässä alamäessä (valoa vastaan kaltevassa rinteessä) varjo lyhenee, ettei siitä tule viiva
  const NT = new DOMMatrix([(m.a / sc) * rs, (m.b / sc) * rs, (m.c / sc) * rs, (m.d / sc) * rs, ox, oy]);
  const ko = { x: 0, y: 0, korkeus: h * k1, asento: o.asento, suunta: o.suunta, tuuli: o.tuuli ?? 0, tuuliHelma: o.tuuliHelma, tuuliTukka: o.tuuliTukka, maa: false, alhaalta: o.alhaalta || 0, talvi: 0, siluetti: V.varjo };
  for (let v0 = 0; v0 < bh; v0 += db) {
    const hh = Math.min(db + 24, bh - v0), zc = oy - (v0 + db / 2);
    const Xc = x + (sx * zc) / sc, corr = (maa(Xc) - y - Gs * (Xc - x)) * sc;
    const e = sx * (oy - Gs * ox);
    const Mb = new DOMMatrix([1 + sx * Gs, Gs * (1 + sx * Gs + sy), -sx, -(Gs * sx + sy), e + fx - ox, oy + Gs * (e - ox) + sy * (oy - Gs * ox) + corr + fy - oy]);
    s.save(); s.setTransform(Mb); s.beginPath(); s.rect(0, v0, bw, hh); s.clip();
    s.setTransform(Mb.multiply(NT)); piirraKeho(s, ko); s.restore();
  }
  s.setTransform(1, 0, 0, 1, 0, 0); s.globalCompositeOperation = 'source-in'; s.fillStyle = V.varjo; s.fillRect(bx0, by0, bx1 - bx0, by1 - by0);
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'multiply'; c.globalAlpha = alfa;
  c.drawImage(SHD, bx0, by0, bx1 - bx0, by1 - by0, bx0, by0, bx1 - bx0, by1 - by0); c.restore();
}

// rinteessä nilkkojen korkeus = maan korkeus jalan kohdalla (muuten jalka uppoaa eteen ylämäessä ja leijuu takana). suunta -1: eteen = vasemmalle.
function jalatMaahan(a, h) {
  const out = { ...a }, y0 = lakiY(h.x);
  for (const k of ['jE', 'jT']) {
    const j = a[k]; if (!Array.isArray(j)) continue;
    out[k] = [j[0], j[1] + clamp((y0 - lakiY(h.x - j[0] * PH)) / PH, -0.6, 0.6), j[2]];
  }
  return out;
}

// korvan käännös (poro()-funktion korva on kiinteä): kärki kääntyy taakse-alas -> ylös-eteen
function korvaPiirto(c, o, k) {
  const pk = [lerp(0.98, 0.86, o.paa), lerp(-0.62, -1.62, o.paa)], b = [pk[0] - 0.07, pk[1] - 0.05];
  const th = lerp(Math.PI + 0.4, 1.5 * Math.PI + 0.3, clamp(k * 1.3, 0, 1)), L = 0.27, tip = [b[0] + L * Math.cos(th), b[1] + L * Math.sin(th)];
  const nx = -Math.sin(th) * 0.05, ny = Math.cos(th) * 0.05;
  c.save(); c.translate(o.x, o.y); c.scale(o.suunta * o.h, o.h); c.fillStyle = o.vari;
  c.beginPath(); c.moveTo(b[0] + nx, b[1] + ny); c.lineTo(tip[0], tip[1]); c.lineTo(b[0] - nx, b[1] - ny); c.closePath(); c.fill(); c.restore();
}

function piirra(K, t, S, V) {
  const tuuliK = (viive) => clamp(0.2 + 1.1 * V.tuuliV.paikka(t - viive), -1, 1);
  // aurinko: hidas lasku, sitten Hermite-spline (nopeus jatkuva) jonon reunalle y 592, nopeus 0 = K08:n alku
  const sunY = (() => {
    const tA = V.t0, tB = V.ff.loppu, tC = V.tLoppu;
    if (t < tB) return lerp(470, 520, clamp((t - tA) / (tB - tA), 0, 1));
    const T = tC - tB, u = clamp((t - tB) / T, 0, 1), u2 = u * u, u3 = u2 * u, m0 = (50 / (tB - tA)) * T;
    return (2 * u3 - 3 * u2 + 1) * 520 + (u3 - 2 * u2 + u) * m0 + (-2 * u3 + 3 * u2) * 592;
  })();
  const flow = V.tokka.paikka(t);
  const kevyt = 1 - smooth(V.tM - 0.2, V.tM + 0.8, t);                                    // kevyt lohko: huilu ja tremolo
  const varina = kevyt * clamp(V.trem(t) * 2.2, 0, 1), varVaihe = V.tremV.paikka(t);
  const tuuliV = tuuliK(0.4);
  const h = hahmo(t, V);

  // valo liukuu K08:n alkuvaloon (A_017 -> pudotus_002): väri, savy, reuna, heitto, varjo; varjon voima ja pituus samalla rampilla
  const dusk = smooth(V.poroT[2], V.tLoppu, t);
  { const v = K.valo, nk = [lerp(v.kohti[0], VALO08.kohti[0], dusk), lerp(v.kohti[1], VALO08.kohti[1], dusk)], l = Math.hypot(nk[0], nk[1]) || 1;
    v.kohti = [nk[0] / l, nk[1] / l]; v.heitto = [lerp(v.heitto[0], VALO08.heitto[0], dusk), lerp(v.heitto[1], VALO08.heitto[1], dusk)];
    v.reuna = lerp(v.reuna, VALO08.reuna, dusk); v.savy = lerp(v.savy, VALO08.savy, dusk);
    v.vari = sekoitaVari(v.vari, VALO08.vari, dusk); v.varjo = sekoitaVari(v.varjo, VALO08.varjo, dusk); }
  const objV = lerp(0.8, VALO08.esineVoima, dusk);
  // tokka ei häivy alfalla: porot kävelevät harjanteen taa (laskeutuvat sen taakse) A_017:n jälkeen ja ovat poissa ennen tLoppua; lähtö tasaisesti kiihtyen (smoothstep), porokohtainen viive
  const lasku = (i, h) => 2.9 * h * smooth(V.poroT[2] + 0.3 + 0.45 * hash(i * 6.1 + 2), V.tLoppu - 0.2, t);

  // porojen reaktiot viulun iskuihin: yhdistetty reaktio avaimelle (tokan jäsen i >= 0, erikoisporo -(k+1)); x = poron nykyinen paikka (aallon suunta ja viive)
  const aktiiviset = V.rea.filter((r) => t >= r.t && t - r.t < REA.ikkuna + 4);
  const nykyX = (r) => (r.foc >= 0 ? V.x0P[r.foc] + PORO.nopeus * V.tokka.paikka(V.tau(t, V.poroT[r.foc])) : tokkaPoro(r.i, flow).x);
  const reaktiot = (avain, x) => {
    const R = { paa: 0, hyppy: 0, jalka: 0, liike: 0, korva: 0 };
    for (const r of aktiiviset) {
      const oma = r.foc >= 0 ? -(r.foc + 1) : r.i;
      if (oma === avain) { const q = rea(t - r.t, r.a); if (q) { R.paa = Math.max(R.paa, q.paa); R.hyppy += q.hyppy; R.jalka += q.jalka; R.liike = Math.max(R.liike, q.liike); R.korva = Math.max(R.korva, q.korva); } continue; }
      const d = x - nykyX(r), q = rea(t - r.t - Math.abs(d) / REA.aalto, r.a * REA.aaltoAmp * Math.exp(-Math.abs(d) / REA.aaltoMatka) * (d >= 0 ? 1 : 0.5));   // aalto eteenpäin (oikealle) täysi, taaksepäin puolet
      if (q) { R.paa = Math.max(R.paa, q.paa); R.korva = Math.max(R.korva, q.korva); R.liike = Math.max(R.liike, 0.5 * q.liike); }
    }
    return R;
  };

  // tummat laikut ovat irrallisia "varjoja" ilman heittäjää: nollataan (valo/varjo tulee vain heittoVarjosta)
  maisema(K, t, { ...P, lakiLaikku: 'rgba(0,0,0,0)', rinneLaikku: 'rgba(0,0,0,0)' }, {
    aurinko: { x: 430, y: sunY, r: 46 }, tuuli: tuuliK(0.6),
    tokka: (c, KK) => {
      // metsänrajan kuusten ja koivujen heittovarjot (puut tasolla 1.15): varjo rinteen tasolle puiden alle, paikat muunnettu tasolta 1.15 tasolle RINNE_D (kuten K08)
      { const tw = clamp(tuuliK(0.6), -1, 1), D1 = 1.15;
        const p0 = K.tasolle(K.nakyma(0, 0, D1), RINNE_D), px = K.tasolle(K.nakyma(1, 0, D1), RINNE_D), py = K.tasolle(K.nakyma(0, 1, D1), RINNE_D);
        c.save(); c.transform(px[0] - p0[0], 0, 0, py[1] - p0[1], p0[0], p0[1]);
        for (let i = 0; i < 14; i++) {
          const x = 1560 + i * 48 + 30 * hash(i * 2.3), yb = lakiY(x) + 40 + 30 * hash(i * 4.1), hh = 170 + 170 * hash(i * 6.7), koivu = hash(i * 9.1) < 0.35;
          K.heittoVarjo(c, { x, y: yb, voima: objV, kehys: [x - hh * 0.3, yb - hh, x + hh * 0.3, yb] }, (b) => {
            if (koivu) K.koivu(b, { x, y: yb, h: hh * 0.9, siemen: i + 3, tuuli: tw * 0.5, runko: '#000', runkoV: '#000', laikku: '#000', lehti: '#000', lehtiValo: '#000' });
            else K.kuusi(b, { x, y: yb, h: hh, siemen: i + 1, tuuli: tw * 0.4, vari: '#000', leveys: 0.3 });
          });
        }
        c.restore(); }
      // jokainen poro heittää oman siluettivarjonsa; reaktion hyppy nostaa poron, ei varjon kosketuspistettä
      const MU = '#000';
      const poroVarjolla = (o0, R, ind) => {
        const o = { ...o0, y: o0.y + lasku(ind, o0.h) };
        const hop = R.hyppy * o.h * REA.hyppyKorkeus;
        const q = { ...o, y: o.y - hop, paa: lerp(o.paa, 1, clamp(R.paa, 0, 1)), vaihe: o.vaihe + R.jalka, liike: Math.max(o.liike ?? 1, R.liike) };
        K.heittoVarjo(c, { x: o.x, y: o.y, voima: objV, kehys: [o.x - 1.4 * o.h, o.y - 2.9 * o.h, o.x + 1.4 * o.h, o.y + 2] },
          (b) => poro(b, KK, { ...q, vari: MU, valoVari: MU, kaulus: MU, sarvi: MU, sorkka: MU }));
        poro(c, KK, q); if (R.korva > 0.02) korvaPiirto(c, q, R.korva);
      };
      // tokka: virtaa oikealle, osa laiduntaa; jokaisella oma reaktio
      for (let i = 0; i < PORO.n; i++) {
        const p = tokkaPoro(i, flow);
        poroVarjolla({ ...p, vari: P.poro, valoVari: P.poroV, kaulus: P.kaulus, sarvi: P.sarvi, sorkka: P.sorkka }, reaktiot(i, p.x), i);
      }
      // kolme etualan poroa: kävelevät iskuun asti, reagoivat iskun hetkellä, pysähtyvät sen jälkeen ja jäävät valppaiksi
      V.poroT.forEach((ts, i) => {
        const tt = V.tau(t, ts), x = V.x0P[i] + PORO.nopeus * V.tokka.paikka(tt);
        poroVarjolla({ x, y: tokkaY(x) + 22 + 10 * i, h: PORO.h * 1.1, suunta: 1, vaihe: V.tokka.paikka(tt) * 0.9 + 0.3 * i, liike: 1 - smooth(ts, ts + PORO.hidastus, t),
          paa: lerp(0.3, 0.8, smooth(ts + 0.6, ts + 1.4, t)), vari: P.poro, valoVari: P.poroV, kaulus: P.kaulus, sarvi: P.sarvi, sorkka: P.sorkka }, reaktiot(-(i + 1), x), 100 + i);
      });
    },
    laki: (c, KK) => {
      // riekko pensaassa polun varrella: kyyhöttää, kunnes korkea_askel_016; sitten lentää vasemmalle ylös (nopeus jatkuva: eksponentiaalinen kiihtyvyys)
      const ux = t - V.tR, tauL = 0.45, ty = 0.7;
      const xr = V.linnunX, yr = lakiY(xr) - 11;
      if (ux < 0) riekko(c, { x: xr, y: yr, koko: 36, istuu: 1 });
      else {
        const s = (u, tc) => u - tc * (1 - Math.exp(-u / tc));
        const px = (u) => xr - 430 * s(u, tauL), py = (u) => yr - 11 - 330 * s(u, ty);
        const dxx = px(ux + 0.02) - px(ux - 0.02 > 0 ? ux - 0.02 : 0), dyy = py(ux + 0.02) - py(ux - 0.02 > 0 ? ux - 0.02 : 0);
        const kulma = clamp(Math.atan2(-dyy, -dxx), -0.2, 0.9);
        const amp = smooth(0, 0.12, ux), siipi = Math.sin(V.siipiV.paikka(t)) * amp;
        riekko(c, { x: px(ux), y: py(ux), koko: 36 * (1 + 0.1 * smooth(0, 0.5, ux)), nousu: kulma, siipi, istuu: 0 });
      }
      // kivet: varjo samalla säännöllä (kivi piirretään tunturi.js:ssä ennen tätä; varjo lankeaa oikealle, joten vain reunan yli ulottuva osa näkyy maassa)
      for (const [x, r] of [[1050, 20], [1440, 14], [760, 26], [1620, 22]]) {
        const yk = lakiY(x) + 6;
        K.heittoVarjo(c, { x, y: yk + 2, voima: objV, kehys: [x - 2 * r, yk - 1.2 * r, x + 2 * r, yk + 3] }, (b) => { b.beginPath(); b.ellipse(x, yk + 2, r * 1.3, r * 0.8, 0, Math.PI, 2 * Math.PI); b.closePath(); b.fill(); });
      }
      const MU = '#000';
      const pensasVarjolla = (o, tOff) => {
        if (!(t < tOff)) return;
        K.heittoVarjo(c, { x: o.x, y: o.y, voima: objV, kehys: [o.x - o.w, o.y - o.h * 1.5, o.x + o.w, o.y + 2] },
          (b) => pensas(b, KK, { ...o, vari: MU, valoVari: MU, oksa: MU }));
        pensas(c, KK, o);
      };
      PENSAAT.forEach(([x, w, hh, s], j) => pensasVarjolla({ x, y: lakiY(x) + 8, w, h: hh, siemen: s, taipuma: tuuliV, vari: P.pensas, valoVari: P.pensasV, oksa: P.oksa, varina, vaihe: varVaihe }, V.pensasT[j]));
      pensasVarjolla({ x: xr + 10, y: lakiY(xr + 10) + 10, w: 90, h: 34, siemen: 8, taipuma: tuuliV, vari: P.pensas, valoVari: P.pensasV, oksa: P.oksa, varina, vaihe: varVaihe }, V.pensasT[PENSAAT.length]);
      // K08:n lisäkivi x 1745 (ruskan väreissä; K08 jatkaa samasta)
      if (t >= V.uudet.kivi) {
        const [x, r, s2] = KIVI08, yk = lakiY(x) + 6;
        K.heittoVarjo(c, { x, y: yk, voima: objV, kehys: [x - r * 1.4, yk - r * 1.2, x + r * 1.4, yk] }, (b) => kivi(b, KK, { x, y: yk, r, vari: '#000', siemen: s2 }));
        kivi(c, K, { x, y: yk, r, vari: P.kivi, valoVari: P.kiviV, lumi: P.kiviLumi, siemen: s2 });
      }
    },
  });

  // Kullervo
  K.taso(1, (c, KK) => {
    const spd = nopeus(t, V);
    const kLev = smooth(V.tM, V.tM + LEVEA, t);
    const rinne = clamp((lakiY(h.x - 8) - lakiY(h.x + 8)) / 16, 0, 0.9);                  // jyrkkyys vasemmalle ylös: ylämäessä nojaa eteen
    const ajo = juoksu(h.v), kav = kavely(h.v);
    let a = sekoitaAsento(kav, ajo, smooth(25, 140, spd));
    a = { ...a, s1: a.s1 + 12 * rinne, s2: a.s2 + 8 * rinne, ly: a.ly - 0.45 * rinne, ilme: sekoitaIlme(ILMEET.lepo, JUOKSU_ILME, smooth(25, 140, spd)) };
    if (kLev > 0) a = sekoitaAsento(a, ASENNOT.leveasti, kLev);
    if (kLev > 0) a = TOIMINNOT.nyrkit(kLev, { pohja: a, korkeus: 0 });   // leveässä asennossa nyrkit alhaalla vartalon vieressä, ei kättä lanteella (rigin toiminto, sama cue kuin asento)
    // askeleet laelta alas (aksentti_A_015-017): jalat suunnitelluissa maailmapaikoissa (ei liukumista), kädet rentoutuvat lanteelta alas, käsivarret heiluvat askeleen mukana
    const W = jalat(t, V.poroT);
    if (kLev >= 1) {
      a = { ...a, jE: [W.fE, W.yE, W.aE], jT: [W.fT, W.yT, W.aT] };
      const rento = smooth(V.poroT[0] - 1.6, V.poroT[0] - 0.6, t);
      if (rento > 0.001) {
        const R = sekoitaAsento(a, ASENNOT.tuulessa, rento), sw = (W.fE - W.fT) / (ASK.E0 - ASK.T0) - 1;
        for (const k of ['s1', 's2', 'kaula', 'paa', 'olkaEteen', 'kE', 'kT']) a[k] = R[k];
        a.vE = [R.vE[0] - 7 * sw * rento, R.vE[1], R.vE[2]]; a.vT = [R.vT[0] + 7 * sw * rento, R.vT[1], R.vT[2]];
      }
    }
    a = jalatMaahan(a, h);
    // kortti otetaan povitaskusta rintaan (aksentti_B_053) ja pannaan takaisin taskuun (aksentti_B_054 -> aksentti_B_055): rigin TOIMINNOT.korttiTaskuun, vaihe 1 -> 0 -> 1
    // toinen otto: kolmannen poron noustessa (aksentti_A_017 + 0.2 s, 1.1 s) ja nosto auringon viimeistä valoa kohti (-> pudotus_002)
    const kv = Math.min(1 - smooth(V.tB - 1.4, V.tB - 0.2, t) * (1 - smooth(V.tCE - 1.2, V.tCE, t)), 1 - smooth(V.poroT[2] + 0.2, V.poroT[2] + 1.4, t)), kk = 1 - kv;   // otto 1.2 s, pano 1.2 s, otto 1.2 s
    const nosto = smooth(V.poroT[2] + 1.4, V.tLoppu, t);
    if (kk > 0.001) {
      const kp = TOIMINNOT.kortti(1), kh = kk * (1 - nosto), pa = { ...a, kaula: lerp(a.kaula, kp.kaula, kh), paa: lerp(a.paa, kp.paa, kh) };
      let pito = {};
      if (nosto > 0.001) { const d = TOIMINNOT.korttiTaskuun(pa, 0).ikE; pito = { pito: [d[0] + 0.2 * nosto, d[1] + 0.9 * nosto, lerp(d[2], 120, nosto)] }; }
      const il0 = typeof a.ilme === 'string' && t > V.ff.loppu ? ILMEET[a.ilme] : a.ilme;
      a = { ...TOIMINNOT.korttiTaskuun(pa, kv, pito), ilme: sekoitaIlme(il0, kp.ilme, kh) };
      for (const k of ['lx', 'ly', 'lk', 'jE', 'jT', 'zT']) a[k] = pa[k];
    }
    // henkäys (ennakko): rinta nousee, pää taakse; sitten ylävartalo eteen huutoon, molemmat kädet torveksi suun ympärille
    const henk = smooth(V.ff.alku + 0.4, V.tH - 0.9, t) * (1 - smooth(V.tH - 0.9, V.tH - 0.25, t));
    const huuto = smooth(V.tH - HUUTO.sisaan, V.tH, t) * (1 - smooth(V.ff.loppu, V.ff.loppu + HUUTO.ulos, t));
    const kadet = smooth(V.tH - 1.0, V.tH - 0.3, t) * (1 - smooth(V.ff.loppu, V.ff.loppu + 1.0, t));
    const hk = 0.03 * V.henki(t);
    { const q = henk; a = { ...a, s1: a.s1 + q, s2: a.s2 - 9 * q, kaula: a.kaula - 8 * q, paa: a.paa - 14 * q, olkaEteen: (a.olkaEteen || 0) - 0.1 * q, olat: (a.olat || 0) - 0.04 * q,
      lx: a.lx + 0.16 * q, ly: a.ly + 0.06 * q }; }
    if (kLev > 0.5) a = { ...a, s1: a.s1 + 8 * huuto, s2: a.s2 + 14 * huuto - 40 * hk, kaula: a.kaula + 2 * huuto, paa: a.paa + 4 * huuto, lx: a.lx + 0.2 * huuto };
    if (kadet > 0.001) { const ks = TOIMINNOT.kadetSuulle(kadet, { pohja: a }); a = { ...a, ...ks, ilme: a.ilme }; }   // rigin huutotorvi: kupit suun ympärille, vaihe = kadet (samat cuet)
    if (huuto > 0.01) a = { ...a, ilme: sekoitaIlme(typeof a.ilme === 'string' ? ILMEET[a.ilme] : a.ilme, HUUTO_ILME, huuto) };
    // katse alas tokkaan, nyökkäys kutakin poroa kohti iskun hetkellä, pään nykäys jokaisella viulun iskulla, katse aurinkoon
    const alas = smooth(V.ff.loppu + 0.5, V.poroT[0], t) * (1 - smooth(V.poroT[2] + 0.2, V.poroT[2] + 1.4, t));
    const nyok = S.ennakoi(V.poroT, t, { ennen: 0.001, jalkeen: 0.9, muoto: 'kosini' });
    const nykays = S.ennakoi(V.iskuT, t, { ennen: 0.001, jalkeen: 0.5, muoto: 'kosini' }) * smooth(V.ff.loppu, V.ff.loppu + 0.6, t);
    const aurinkoon = smooth(V.poroT[2], V.tLoppu - 0.3, t);
    a = { ...a, paa: a.paa + 8 * alas + 5 * nyok + 2.5 * nykays - 9 * aurinkoon, kaula: a.kaula + 3 * alas, olat: (a.olat || 0) + 0.05 * nyok };
    // elossa: hengitys (korkea-kanava) ja painonsiirto tuulen voimasta (F=ma), ei paikallaan jäätyneenä
    const heilu = clamp(V.tuuliV.paikka(t - 0.3), -1, 1);
    a = { ...a, s2: a.s2 + 2.5 * (V.henki(t) - 0.4), lx: a.lx + 0.06 * heilu * kLev, olat: (a.olat || 0) + 0.025 * heilu * kLev };
    const lahi = smooth(V.tM, V.tB, t) * (1 - smooth(V.ff.loppu, V.poroT[0], t));
    const w = (d) => 0.25 + 0.6 * V.tuuliH(t - d);
    const kuva = korttiKuvaKehoon({ valittu: 4, kaydyt: [1, 2, 3], kuluma: 0.35 });
    const asento = { ...a, korttiKuva: kuva }, ko = { tuuli: w(0), tuuliHelma: w(0.55), tuuliTukka: w(0.2), alhaalta: 0.38 * lahi };
    // varjo: jalkapohjista maahan, rinteen mukaan; ennen hahmoa
    maaVarjo(c, KK, { x: h.x, y: h.y, korkeus: HAHMO_H, suunta: -1, asento, ...ko, alfa: lerp(0.7, VALO08.varjoAlfa, dusk), pit: lerp(1, VALO08.varjoPit, dusk), maa: lakiY });
    const r = hahmoX(c, KK, { x: h.x, y: h.y, korkeus: HAHMO_H, suunta: -1, asento, ...ko, varjoAlfa: 0, kontakti: 0 });
    // kaiku: kolme rengasta suusta, yksi per isku huipun jälkeen
    if (r && r.suu) V.kaikuT.forEach((te) => {
      const u = (t - te) / KAIKU.kesto;
      if (u < 0 || u > 1) return;
      const rad = KAIKU.r0 + KAIKU.nopeus * (t - te);
      c.save(); c.translate(r.suu[0] - 0.5, r.suu[1]); c.globalAlpha = 1.0 * (1 - u) * smooth(0, 0.08, u);
      c.strokeStyle = '#FFF2D2'; c.lineCap = 'round'; c.lineWidth = Math.max(0.3, 1.6 * (1 - u));
      c.beginPath(); c.arc(0, 0, rad, Math.PI - 0.62, Math.PI + 0.55); c.stroke(); c.restore();
    });
  });
  // lähin pensas hänen edessään (syvyys 0.9)
  K.taso(0.9, (c, KK) => {
    if (!(t < V.pensasT[PENSAAT.length + 1])) return;
    const o = { x: 1150, y: lakiY(1150) + 16, w: 120, h: 40, siemen: 7, taipuma: tuuliK(0.3), vari: P.pensas, valoVari: P.pensasV, oksa: P.oksa };
    K.heittoVarjo(c, { x: o.x, y: o.y, voima: objV, kehys: [o.x - o.w, o.y - o.h * 1.5, o.x + o.w, o.y + 2] }, (b) => pensas(b, KK, { ...o, vari: '#000', valoVari: '#000', oksa: '#000' }));
    pensas(c, KK, o);
  });
  // K08:n kiinteät esineet ruskan väreissä, samat paikat ja koot: vaivaiskoivu (D 0.95) ja etualan kivet ja varvut (D 0.72); ne tulevat kuvaan vasta ruudun ulkopuolelta ja liukuvat yöhön saman valon (dusk) mukana
  K.taso(KOIVU08.D, (c, KK) => {
    if (!(t >= V.uudet.koivu)) return;
    const o = { x: KOIVU08.x, y: lakiY(KOIVU08.x) + 14, w: 110, h: 46, siemen: 5, taipuma: tuuliK(0.3) * 0.5 };
    K.heittoVarjo(c, { x: o.x, y: o.y, voima: objV, kehys: [o.x - 90, o.y - 80, o.x + 90, o.y] }, (b) => pensas(b, KK, { ...o, vari: '#000', valoVari: '#000', oksa: '#000' }));
    pensas(c, KK, { ...o, vari: P.pensas, valoVari: P.pensasV, oksa: P.oksa });
  });
  K.taso(0.72, (c, KK) => {
    const tw = clamp(tuuliK(0.3), -1, 1);
    for (const o of ETU08) {
      if (!(t >= V.uudet.etu[o.i])) continue;
      if (o.kivi) {
        K.heittoVarjo(c, { x: o.x, y: o.yy, voima: objV, kehys: [o.x - 60, o.yy - 60, o.x + 60, o.yy + 4] }, (b) => kivi(b, KK, { x: o.x, y: o.yy, r: o.r, vari: '#000', siemen: o.i + 30 }));
        kivi(c, KK, { x: o.x, y: o.yy, r: o.r, vari: P.etu, valoVari: P.etuV, lumi: P.kiviLumi, siemen: o.i + 30 });
      } else {
        const q = { x: o.x, y: o.yy, w: o.w, h: o.h, siemen: o.i + 40, taipuma: clamp(0.7 * tw, -1.2, 1.2) };
        K.heittoVarjo(c, { x: o.x, y: o.yy, voima: objV, kehys: [o.x - 100, o.yy - 90, o.x + 100, o.yy + 4] }, (b) => pensas(b, KK, { ...q, vari: '#000', oksa: '#000' }));
        pensas(c, KK, { ...q, vari: P.etuPensas, valoVari: P.etuPensasV, oksa: P.etu });
      }
    }
  });
}

const kortti = teeKortti({
  id: 'k07', otsikko: 'Tunturi · ruska', paletti: P,
  valo: { kohti: [-0.92, -0.3], vari: '#FFE2B0', varjo: '#3B2F4A', heitto: [0.7, 0.28], reuna: 0.6, savy: 0.14 },
  horisontti: 640, vesiraja: 760,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
