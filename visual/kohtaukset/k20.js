// k20 "Revontulet" (sama katu) – kooda_c, F-duuri. v3.
// HÄN HALUAA päästää irti · TEKEE: kädet laskeutuvat uhmasta, nyrkit aukeavat sormi sormelta, kämmenet nousevat eteen ja hän katsoo niitä (hartiat putoavat),
// nostaa katseen vihreään taivaaseen, peruuttaa raskain askelin omia jälkiään pitkin portaille (kasvot yhä oikealle, ei käännöstä), seuraa katseella
// verhon kasaantumista ja vajoaa istumaan ylimmälle portaalle, kämmenet auki sylissä · ESTE: ote ei herpoa heti (nyrkit kiristyvät, kun kädet jo laskevat),
// verho vie mukanaan sen, mitä hän huusi · TUNNE: uhma -> helpotus -> ihmetys -> tyhjyys.
// Punainen (K19:n säästetty väri) on tässä vain jäännösvaloa: se kääntyy kellanvihreäksi #A6E878 accelerando_013:ssa eikä palaa.
// Alku = K19:n loppu täsmälleen (hahmo x = XP + 2.4 x ASKEL, kamera 1634.6 / 653 / 2.4, T.punainen 0.92); loppu = istuu x 1385 (K18:n loppu, K21:n alku).
// Ei reunusta. Ei käännöksiä, ei peilausta: hän katsoo koko ajan oikealle. Kirjasto: kortti.js + katu.js.
// Käyttö: visual/index.html?kohtaus=k20
//
// VALO (saannot 13b): (1) revontulien verho taivaalla = laaja hajavalo hänen edessään ylhäällä oikealla (sävy punainen -> vihreä; vain pehmeä
// kontaktitummentuma, ei heittovarjoa), (2) kun verho on sammunut: kuu vasemmalla ylhäällä = heittovarjon suunta (varjo oikealle, sama kuin K18:n lopussa;
// lyhty on 1000 px vasemmalla, sen valopiiri ei yllä), (3) kynttiläikkunat (T5) oikealla = pieni lämmin sävy kasvoilla ja lämmin heijastus kadussa.
//
// ANKKURITAULUKKO (CLAUDE.md 1)
//   näkyvä asia / liike                                   | cue / kanava                                   | aikavakio
//   alku = K19:n loppu (hahmo, kamera, väri, hengitys)    | kooda_c (K19:n viimeinen tila, ei hyppyä)      | -
//   hengitys rauhoittuu (raskas -> tasainen), hartiat     | accelerando_013.alku .. fermaatti_049.loppu +1.5 | smoothstep; ero hengitysaika-kanava AT.tau
//   putoavat, kädet laskeutuvat uhmasta, nyrkit kiristyvät| accelerando_013.alku .. fermaatti_049.alku      | smoothstep 1.1 s
//   nyrkit aukeavat: lähikäsi, kaukokäsi +0.35 s          | fermaatti_049.alku +0.2 .. +1.1 / +1.45          | smoothstep (kämmenmuoto 1 -> 4 -> 3)
//   kämmenet nousevat eteen, katse käsissä (pää alas)     | fermaatti_049.alku .. fermaatti_049.loppu +0.4   | smoothstep
//   kamera työntyy käsiin ja kasvoihin (lähikuva)         | accelerando_013.alku .. fermaatti_049.alku +0.2  | smoothstep, zoom logaritmisesti 2.4 -> 3.0
//   kamera vetäytyy leveämmäksi, katse nousee taivaaseen  | fermaatti_049.loppu +0.3 .. accelerando_013.loppu | smoothstep
//   punainen -> kellanvihreä raja valuu ylhäältä          | accelerando_013 (alku .. loppu)                  | smoothstep, raja kulkee näkyvän taivaan yli
//   lumi, katot, talot ja hahmon valo vihreiksi           | accelerando_013 +0.8 s .. loppu +0.5 s           | smoothstep
//   hän peruuttaa 4.75 askelta portaille (jalat askeltavat)| accelerando_013.loppu .. aksentti_A_071 +0.4 s   | matka = askelet x ASKEL, sykli = matka / (2 x ASKEL), smoothstep
//   kamera seuraa peruuttavaa hahmoa                      | sama ikkuna                                      | hahmo kuvan oikealla puolella, tilaa taakse
//   kädet valuvat alas, kämmenet pysyvät auki             | aksentti_B_252 .. aksentti_B_253 +1.2 s          | smoothstep
//   liekit painuvat W3:ssa                                | aksentti_B_252 (korkea isku)                     | 0.9 s
//   verhon laskokset elävät (jouset)                      | tremolo_ehdokas_014 (alku .. loppu) x orkesteri_aanekkyys | S.voima massa 1.5
//   verho taittuu kasaan horisonttiin, pää seuraa alas    | aksentti_A_071                                   | 0.9 s
//   verho sammuu, vihreä valo pois, kuun varjo syntyy     | pudotus_005                                      | 0.6 s
//   hän vajoaa istumaan, kämmenet auki sylissä            | pudotus_005 .. tauko_004.loppu                   | smoothstep
//   kamera siirtyy istuvaan kuvaan (K21:n alku)           | aksentti_A_071 +0.2 .. tauko_004.loppu           | smoothstep
//   lumisade (kaksi kerrosta) ja tuuli vaimenevat         | orkesteri_aanekkyys (S.pehmea), dim_aalto_045    |
//   hengitys (olkapäät, höyry)                            | hengitysaika (pysähtyy hiljaisuuksissa)          | jakso 3.4 s
//   liekit lepattavat, lippu elää                         | orkesteri_aanekkyys S.voima                      |
// Pisin väli ilman hänen tekoaan: ~0.5 s (pysähdys ennen vajoamista, A_071 .. pudotus_005 0.9 s: pää seuraa verhoa).
import { teeKortti, clamp, lerp, smooth } from '../kortti.js';
import { ASENNOT, sekoitaAsento, kavely } from '../keho.js';
import { ILMEET, sekoita as sekoitaIlme } from '../hahmo.js';
import { piirraKatu, aikataulu, HAHMO, HOR, VR, yS, LASKOKSET, sek, valaise, PALETTI, ASKEL } from './katu.js';
import { UHMA } from './k19.js';

const VALO = { kohti: [-0.85, -0.35], vari: '#C9D8F0', varjo: '#2A3560', heitto: [0.5, 0.1], reuna: 0.5, savy: 0.3 };
export const ISTUU = { ...ASENNOT.esine, esine: 0, istuinLaji: 'ei', ilme: 'tyhja', s1: 16, s2: 27, kaula: 34, paa: 40, vE: [22, 60, 4], vT: [26, 58, 0], zE: 9, kE: 3, kT: 3 };

const D = HAHMO.D, HK = HAHMO.korkeus, G = yS(D), H = HK / 7.5;
const X_ISTUIN = 1385;                                   // K18:n loppu, K19:n X_ISTUIN
// K19:n loppupaikka: sama laskenta kuin k19.js:n XP + matka2 (iskun kamera CAM6, aita, nyrkin kantama)
const CAM6 = { z: 2.4, x: 1625, y: 653 }, AITA_X = 1480, REACH = 2.2;
const sxK = (Dd, X, cam) => { const s = 1 - 1 / cam.z; return 960 + (Dd * (X - 960) - (cam.x - 960)) / (Dd - s); };
const XP = (() => { const s = 1 - 1 / CAM6.z, sxF = sxK(1.01, AITA_X, CAM6); return 960 + ((sxF - 960) * (D - s) + (CAM6.x - 960)) / D - REACH * H; })();
const X_ALKU = XP + 2.4 * ASKEL;                          // hahmo K19:n lopussa
const KAM_ALKU = { z: 2.4, fx: 0.42 };                    // K19:n loppukamera: hahmo kuvan 42 %:ssa, y 653

const il = (nimi, yli = {}) => ({ ...ILMEET[nimi], ...yli });
const E = {
  uhma: sekoitaIlme(ILMEET.uhma, ILMEET.tyhja, 0.45),     // K19:n loppuilme
  helpotus: il('lepo', { luomiAukko: 0.5, kulmaSisa: 0.3, kulmaKurtistus: 0, suuAukko: 0.16, suuKaari: -0.08, katseX: 0.1, katseY: 0.3, nyokkays: 0.2 }),
  kammenet: il('lepo', { luomiAukko: 0.34, katseY: 0.65, kulmaSisa: 0.5, kulmaUlko: -0.1, suuKaari: -0.05, suuAukko: 0.05, nyokkays: 0.35 }),
  taivas: il('ihmetys', { luomiAukko: 0.8, kulmaSisa: 0.45, kulmaUlko: 0.45, katseX: 0.3, katseY: -0.45, suuAukko: 0.14, suuLeveys: -0.2, leukaAlas: 0.15, nyokkays: -0.25 }),
  tyhja: ILMEET.tyhja,
  suru: il('suru', { luomiAukko: 0.3, katseY: 0.1 }),
  uupumus: ILMEET.uupumus,
};

function valmistele(S) {
  const c = (id) => S.cue(id), AT = aikataulu(S);
  const acc = c('accelerando_013'), f49 = c('fermaatti_049');
  const tA071 = c('aksentti_A_071').t, tP = c('pudotus_005').t, tau4 = c('tauko_004'), tB252 = c('aksentti_B_252').t, tB253 = c('aksentti_B_253').t;
  const trem = c('tremolo_ehdokas_014');
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const vaihe = S.voima((t) => 0.2 + A(t), { massa: 1.5, kitka: 1 });
  const lepatus = S.voima((t) => 0.6 + 2 * A(t), { massa: 0.5, kitka: 1 });
  const taso = S.pehmea('orkesteri_aanekkyys', 0.2, 1.2);
  const lumiAika = S.voima((t) => 0.3 + 1.2 * A(t), { massa: 2, kitka: 1.5 });
  // peruutus portaille: hahmon x (smoothstep), jalkasykli = matka / (2 x ASKEL), päättyy kontaktiin (vaihe 0)
  const tW0 = acc.loppu, tW1 = tA071 + 0.4, matka = X_ALKU - X_ISTUIN, n = matka / (2 * ASKEL);
  const xH = (t) => X_ALKU - matka * smooth(tW0, tW1, t);
  const cyc = (t) => n + (xH(t) - X_ALKU) / (2 * ASKEL);
  const nopeus = (t) => Math.abs(xH(t + 0.04) - xH(t - 0.04)) / 0.08 / ASKEL;   // askelta / s
  return { AT, lumiAika, acc, f49, tA071, tP, tau4, tB252, tB253, trem, vaihe, lepatus, taso, tW0, tW1, matka, xH, cyc, nopeus };
}

// kamera hahmoon: hahmotason piste (hahmon x, korkeus hk) kuvan paikkaan (fx, fy) zoomilla z (sama projektio kuin K19:n loppukamerassa)
function kamHahmoon(xw, hk, z, fx, fy) {
  const s = 1 - 1 / z;
  return { x: 960 + D * (xw - 960) - (fx * 1920 - 960) * (D - s), y: 540 + D * (G - hk * HK - 540) - (fy * 1080 - 540) * (D - s), z };
}
const FY0 = (() => { const s = 1 - 1 / 2.4; return (540 + (540 + D * (G - 540) - 653) / (D - s)) / 1080; })();   // K19:n loppukameran y 653 -> jalat kuvan 97 %:ssa

function kamera(t, S, V) {
  const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
  const x = V.xH(t), f = V.f49;
  const S0 = kamHahmoon(x, 0, KAM_ALKU.z, KAM_ALKU.fx, FY0);
  const S1 = kamHahmoon(x, 0.62, 3.0, 0.4, 0.56);              // kämmenet ja kasvot lähikuvassa
  const S2 = kamHahmoon(x, 0, 2.3, 0.46, 0.975);              // leveämpi, taivasta enemmän
  const S3 = kamHahmoon(x, 0, 2.3, 0.57, 0.975);              // peruutus: tilaa taakse (vasemmalle)
  const S4 = kamHahmoon(x, 0.34, 3.1, 0.5, 0.64);             // istuva hahmo (K21:n alku)
  const e01 = smooth(V.acc.t, f.t + 0.2, t), e12 = smooth(f.loppu + 0.3, V.acc.loppu, t), e23 = smooth(V.tW0 - 0.2, V.tW0 + 1.0, t), e34 = smooth(V.tA071 + 0.2, V.tau4.loppu, t);
  let k = S0;
  for (const [b, e] of [[S1, e01], [S2, e12], [S3, e23], [S4, e34]]) k = { x: lerp(k.x, b.x, e), y: lerp(k.y, b.y, e), z: lz(k.z, b.z, e) };
  return { x: k.x, y: k.y, zoom: k.z, kehys: 0 };
}

// K19:n loppuasento (ilman hengitystä): sama kuin k19.js asento() hetkellä kooda_c; hengitys lisätään erikseen (raskas -> tasainen)
const UH0 = (() => {
  const a = { ...UHMA, istuinLaji: 'ei', ikE: [0, 0, 0, 0], ikT: [0, 0, 0, 0] };
  const sw = 0.2;                                      // paino-siirto (k19: sw), lopussa 0.2
  a.lx = (a.lx ?? 0) - 0.35 * sw; a.ly = (a.ly ?? 4) - 0.12 * sw;
  a.s1 = 2; a.s2 = 2 + 4; a.kaula = 8; a.ly = 3.75; a.lx = lerp(a.lx, 0, 0.7);
  a.jE = [0.8, a.jE[1], a.jE[2]]; a.jT = [-0.75, a.jT[1], a.jT[2]];
  a.kE = 2.3; a.kT = 2.3; a.paa = 8;
  return a;
})();

function asento(t, S, V) {
  const e = (a, b) => smooth(a, b, t);
  const f = V.f49;
  const luovu = e(V.acc.t, f.t);                         // kädet alas, hartiat putoavat
  const kamm = e(f.t, f.loppu + 0.4);                    // kämmenet eteen ylös, katse niissä
  const nosta = e(V.acc.loppu - 1.3, V.acc.loppu);       // katse taivaalle
  const valu = e(V.tB252, V.tB253 + 1.2);                // kädet valuvat alas
  const seuraa = e(V.tA071, V.tA071 + 0.9);              // pää seuraa verhoa alas
  const istu = e(V.tP, V.tau4.loppu);                    // vajoaminen
  // uhma -> kädet riippuvat, jalat pysyvät (haara-asento ei muutu askeleeksi); ylävartalo rentoutuu ja hartiat putoavat
  const RIPPU = { ...UH0, s1: 4, s2: 8, kaula: 12, paa: 16, olkaEteen: 0.08, olat: -0.08, ly: 3.95, lx: 0, vE: [4, 12, 4], vT: [-4, 10, 6], kE: 1, kT: 1 };
  const KAMMEN = { ...RIPPU, s1: 2, s2: 12, kaula: 20, paa: 34, olkaEteen: 0.1, olat: -0.04, vE: [30, 80, 0], vT: [22, 92, -4], zE: 9, kE: 3, kT: 3 };
  const YLOS = { ...KAMMEN, s1: -1, s2: 4, kaula: 6, paa: -12, vE: [26, 72, 0], vT: [18, 80, -4] };
  const ALAS = { ...YLOS, s1: 2, s2: 6, vE: [3, 10, 4], vT: [-4, 8, 6], kE: 0, kT: 0 };
  const SEURAA = { ...ALAS, s2: 10, kaula: 14, paa: 12 };
  let a = sekoitaAsento(UH0, RIPPU, luovu);
  a = sekoitaAsento(a, KAMMEN, kamm);
  a = sekoitaAsento(a, YLOS, nosta);
  a = sekoitaAsento(a, ALAS, valu);
  a = sekoitaAsento(a, SEURAA, seuraa);
  // nyrkit: ensin kiristyvät (ote ei herpoa heti), sitten aukeavat: lähikäsi ensin, kaukokäsi 0.35 s myöhemmin; kämmen ylös (3); lopuksi riippuvat (0)
  const kiri = e(V.acc.t, V.acc.t + 0.9);
  const avE = e(f.t + 0.2, f.t + 1.1), avT = e(f.t + 0.55, f.t + 1.45), kamE = e(f.t + 1.1, f.loppu + 0.5), kTt = e(f.t + 1.45, f.loppu + 0.8);
  const kE = lerp(lerp(lerp(2.3, 1, kiri), 4, avE), 3, kamE), kT = lerp(lerp(lerp(2.3, 1, kiri), 4, avT), 3, kTt);
  a.kE = lerp(kE, 0, valu); a.kT = lerp(kT, 0, valu);
  // peruutus: jalat askeltavat (kavely(sykli), sykli laskee), käsivarret ja pää säilyvät; hidas ja raskas
  const liike = smooth(0.08, 0.7, V.nopeus(t));
  if (liike > 0) {
    const w = { ...kavely(V.cyc(t)), istuinLaji: 'ei', ikE: [0, 0, 0, 0], ikT: [0, 0, 0, 0] };
    for (const k of ['vE', 'vT', 'kE', 'kT', 'paa', 'kaula', 'olat', 'olkaEteen', 'ilme']) w[k] = a[k];
    w.s1 = a.s1; w.s2 = a.s2;
    a = sekoitaAsento(a, w, liike);
  }
  // vajoaminen: pudotus_005 .. tauko_004.loppu
  if (istu > 0) a = sekoitaAsento(a, ISTUU, istu);
  a.istuinLaji = 'ei';
  // hengitys (hengitysaika pysähtyy hiljaisuuksissa): K19:n raskas hengitys rauhoittuu (kerroin 1.9 -> 0.9)
  const hen = 0.5 - 0.5 * Math.cos(2 * Math.PI * V.AT.tau(t) / 3.4), raskas = lerp(1.9, 0.9, e(V.acc.t, f.loppu + 1.5));
  a.s2 += 4.4 * hen * raskas;
  a.olat = (a.olat ?? 0) + 0.8 * hen * (raskas - 1) / 0.9 + 0.5 * hen;
  a.ly = (a.ly ?? 4) + 0.3 * (hen - 0.5) * (1 - istu);
  a.paa -= 9 * (hen - 0.5) * (1 - istu);
  a.s1 += 4 * (hen - 0.5);
  a.vE = [a.vE[0] - 12 * (hen - 0.5) * (1 - kamm), a.vE[1], a.vE[2]]; a.vT = [a.vT[0] - 12 * (hen - 0.5) * (1 - kamm), a.vT[1], a.vT[2]];
  a.lx = (a.lx ?? 0) + 0.12 * Math.sin(2 * Math.PI * V.AT.tau(t) / 6.8) * (1 - istu);
  a.lasku = 0.7 * seuraa * (1 - istu);        // luopuminen (1c): olka valahtaa, polvi antaa periksi ennen vajoamista
  a.talvi = 0.6; a.tuuliEdesta = 0; a.selin = 0;
  a.ilme = ilme(t, V);
  return a;
}

function ilme(t, V) {
  const e = (a, b) => smooth(a, b, t), f = V.f49;
  let x = sekoitaIlme(E.uhma, E.helpotus, e(V.acc.t + 0.1, V.acc.t + 1.0));
  x = sekoitaIlme(x, E.kammenet, e(f.t - 0.2, f.t + 0.8));
  x = sekoitaIlme(x, E.taivas, e(V.acc.loppu - 1.3, V.acc.loppu - 0.3));
  x = sekoitaIlme(x, E.tyhja, e(V.tB252 + 0.3, V.tB253 + 1.2));
  x = sekoitaIlme(x, E.suru, 0.6 * e(V.tA071, V.tA071 + 0.8) * (1 - e(V.tP, V.tP + 0.5)));
  x = sekoitaIlme(x, E.uupumus, e(V.tP, V.tP + 0.9) * (1 - e(V.tau4.alku, V.tau4.loppu)));
  x = sekoitaIlme(x, sekoitaIlme(E.tyhja, E.suru, 0.5), e(V.tau4.alku, V.tau4.loppu));
  return x;
}

// vihreä raja (y näytöllä): kulkee näkyvän taivaan (yläreuna .. kattolinja) koko accelerandon ajan, sitten nopeasti piiloon talojen taakse
function vihrea(u) {
  const y = u < 0.88 ? lerp(-70, 270, u / 0.88) : lerp(270, 900, (u - 0.88) / 0.12);
  return (y + 300) / 1200;
}

function piirra(K, t, S, V) {
  const u = clamp((t - V.acc.t) / (V.acc.loppu - V.acc.t), 0, 1);
  const gS = vihrea(u * u * (3 - 2 * u));                                  // raja valuu ylhäältä alas (inertia: smoothstep)
  const gP = smooth(V.acc.t + 0.8, V.acc.loppu + 0.5, t);                  // pintojen valo vihreäksi
  const kasaan = smooth(V.tA071, V.tA071 + 0.9, t), sammuu = smooth(V.tP, V.tP + 0.6, t);
  const valo = (1 - sammuu) * (1 - 0.4 * kasaan);
  const pv = 0.92 * valo;                                                  // verhon valon voima (K19:n loppu 0.92)
  const verhoVari = sek('#F08070', '#C9F0A0', gP);
  // valo: kuu -> revontulet (hajavalo ylhäältä-edestä, lyhyt heitto) -> kuu; sama kuin K19:n loppu pv = 0.92:lla
  K.valo.vari = sek('#C9D8F0', verhoVari, pv);
  K.valo.kohti = [lerp(-0.85, 0.5, pv), lerp(-0.35, -0.85, pv)];
  K.valo.heitto = [lerp(0.5, 0.12, pv), lerp(0.1, 0.08, pv)];
  K.valo.reuna = lerp(0.5, 0.65, pv);
  // laskokset elävät tremolon aikana (kanava x jousi)
  const tr = smooth(V.trem.t, V.trem.t + 0.6, t) * (1 - smooth(V.trem.loppu - 0.6, V.trem.loppu, t)) * (0.4 + 0.6 * V.taso(t));
  const vp = V.vaihe.paikka(t);
  const laskos = LASKOKSET.map((_, i) => 0.34 * tr * (0.5 + 0.5 * Math.sin(vp * 1.3 + i * 1.7)));
  const x = V.xH(t);
  const T = {
    ikkunat: V.AT.ikkunat(t), liekki: V.lepatus.paikka(t), painuma: { W3: Math.max(0, t - V.tB252) < 3 ? Math.exp(-Math.max(0, t - V.tB252) / 0.9) * (t > V.tB252) : 0 },
    lippu: { tuuli: 0.3 + 0.4 * V.taso(t), vaihe: vp * 1.6, isku: 0 },
    savu: vp * 0.5, tuuli: 0.4 + 0.4 * V.taso(t),
    punainen: (1 - gP) * pv, vihrea: gP * pv * 0.62,        // vihreä valo osittain: talot ja lumi säilyttävät oman värinsä
    verho: { uusi: true, etu: 1, alfa: 1 - sammuu, vaihe: vp * 0.5, laskos, vihrea: gS, korkeus: 1 - 0.85 * kasaan },
    jaljet: [{ x0: 280, x1: 1330 }, { x0: X_ISTUIN + 12, x1: X_ALKU - 18 }],   // tulojäljet: hän peruuttaa niitä pitkin
    hoyry: { tau: V.AT.tau(t), voima: 0.8, pehmea: true },
  };
  const w = -(0.3 + 0.6 * V.taso(t)) * (1 - 0.5 * smooth(V.tP, V.tau4.loppu, t));   // tuuli takaa vasemmalle: tukka ei lyö kasvoille
  // hahmon valo: verho = pehmeä, laaja valo ylhäältä edestä (jako 0.3); verhon sammuttua kuu vasemmalta (selkävalo) ja lämmin kynttiläsävy
  T.hahmo = {
    x, y: G, D, korkeus: HK, suunta: 1, asento: asento(t, S, V), tuuli: w,
    varjo: sammuu > 0.001, varjoAlfa: 0.4 * sammuu, kontakti: sammuu,
    savyKohti: [lerp(-1.0, lerp(-0.85, 0.9, 0.92 * (1 - 0.4 * kasaan)), valo), -0.45],
    savyValo: sek(sek('#B4C8EE', '#FFC27A', 0.28 * sammuu), sek('#F0604C', '#B8E070', gP), valo),
    savyVarjo: sek('#2C3A6A', sek('#2A1C4A', '#1E3A3A', gP), valo),
    savy: lerp(lerp(0.3, 0.5, 0.92), 0.28, sammuu), jako: lerp(0.28, 0.2, sammuu), jakoX: lerp(-0.72, 0.2, sammuu), jakoY: 0,
    reunaVari: sek('#C9D8F0', sek('#FF8A78', '#C9F0A0', gP), valo),
  };
  // hahmon tasolle: pehmeä kontaktivarjo, kun verho valaisee (hajavalo: ei terävää varjoa, ei kiekkoa); kuun varjon hoitaa hahmo()
  const taso0 = K.taso;
  K.taso = function (Dd, f) {
    if (Dd === D) taso0.call(K, Dd, (c, KK) => {
      const ist = smooth(V.tP, V.tau4.loppu, t), rx = HK * lerp(0.3, 0.42, ist), ry = HK * 0.05, a = (1 - sammuu);
      c.save(); c.translate(x + 4, G + 2); c.scale(1, ry / rx);
      const g = c.createRadialGradient(0, 0, 0, 0, 0, rx);
      g.addColorStop(0, `rgba(24,10,40,${0.5 * a})`); g.addColorStop(0.6, `rgba(24,10,40,${0.25 * a})`); g.addColorStop(1, 'rgba(24,10,40,0)');
      c.fillStyle = g; c.beginPath(); c.arc(0, 0, rx, 0, 2 * Math.PI); c.fill(); c.restore();
      f(c, KK);
    });
    else taso0.call(K, Dd, f);
  };
  try { piirraKatu(K, t, T); } finally { K.taso = taso0; }
  // verhon sävytys: matala monikerto (ei välähdys; sama kuin K19:n loppu, punainen -> vihreä, sammuu verhon mukana)
  K.taso(0.86, (c) => { c.save(); c.globalCompositeOperation = 'multiply'; c.globalAlpha = 0.10 * pv / 0.92; c.fillStyle = sek('#B8606A', '#98B880', gP); c.fillRect(-4000, -4000, 12000, 12000); c.restore(); });
  // lumisade (jouset): katu.js:n lähin lumikerros (D 0.7) kasvaa kameran ajossa valtaviksi kiekoiksi, joten oma kevyempi kaksikerros
  const lv = valaise(PALETTI.lumiValo, T), lt = { t: V.lumiAika.paikka(t), tuuli: 0.3 + 0.8 * V.taso(t) };
  K.taso(1.4, (c) => K.lumi(c, { t: lt.t, n: 70, siemen: 3, tuuli: lt.tuuli, nopeus: 22, koko: 1.6, x0: -400, x1: 2400, y0: -100, y1: 1100, vari: lv }));
  K.taso(0.85, (c) => K.lumi(c, { t: lt.t, n: 30, siemen: 9, tuuli: lt.tuuli, nopeus: 34, koko: 1.3, x0: -400, x1: 2400, y0: -100, y1: 1150, vari: lv }));
}

const kortti = teeKortti({
  id: 'k20', otsikko: 'Revontulet', paletti: { tausta: '#0B1022' },
  valo: VALO, horisontti: HOR, vesiraja: VR,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
