// k21 "Itsenäisyyspäivä" – loppu, v4. Sama katu; joka soinnulla (subito_f_025–031) yhden ikkunan kynttilät sammuvat.
// HÄN HALUAA jättää viestin · TEKEE (kolme tekoa = kolme toistoa): (1) ottaa kortin ja kynän rintataskusta, asettaa kortin polvelleen (toinen käsi
// pitää sen paikallaan), kirjoittaa pienin vedoin rivi kerrallaan vasemmalta oikealle, pysähtyy miettimään (katse ylös valaistuille ikkunoille),
// kirjoittaa viimeiset sanat; (2) nousee, nostaa kortin postiluukun eteen, epäröi (yksi hengitys), avaa läpän toisella kädellä, työntää kortin
// näkyvästi luukkuun, läppä sulkeutuu, käsi jää hetkeksi luukulle ja laskee; (3) lähtee oikealle (suunta +1), vetää huivia, pysähtyy lapsen
// ikkunan eteen, puhaltaa käsiinsä, jatkaa kun lapsen käsi nousee, kävelee pois katua pitkin ja häipyy pimeään · ESTE: pimeä talo, kylmä, sana ei
// tule · TUNNE: kaipaus -> päätös -> helpotus ja haikeus.
// Alku = K20:n loppu täsmälleen (hahmo x 1385, istuu, kamera 1351/731/3.1, sama valo, sade, liekit, höyry, jäljet). Hahmo katsoo koko ajan oikealle.
// Ei reunusta, ei kuvatekstiä, ei kortin tekstiä (Niko 7.12.): loppu on puhdas kuva. Kirjasto: kortti.js + katu.js.
// Käyttö: visual/index.html?kohtaus=k21
//
// VALO (13b): kuu ylhäällä vasemmalla (kiekko x 330) = ainoa heittovarjon lähde; varjot oikealle, lyhyet (heitto [0.5,0.1]). Kynttiläikkunat
// antavat vain lämpimän sävyn hahmolle ja lumelle (ei omaa varjoa); kun ikkuna sammuu, sen valolaikku lumelta sammuu samalla cuella.
//
// ANKKURITAULUKKO (CLAUDE.md 1)   (c = cue-id; ajat smoothstepillä, F = ma: S.voima / S.pehmea)
//   näkyvä asia / liike                                    | cue / kanava                                           | aikavakio
//   alku = K20:n loppu (kuva, hengitys, höyry, sade)        | hiljaisuus_008.alku = K20:n viimeinen tila             | -
//   hiljaisuudessa vain höyry liikkuu (hidastettuna)         | hiljaisuus_008/009/010/011/013 (hengitysaika pysähtyy) | höyry 0.55 x
//   ikkunan kynttilät sammuvat, yksi per sointu, + laikku    | A_072 W3 · 073 W4 · 074 W7 · 075 W6 · 076 W2 · 077 W1 · 078 W0 (subito_f_025–031) | 0.35 s
//   TEKO 1: käsi rintataskuun, kortti ja kynä esiin          | subito_f_025 .. aihe_F_4 (puoliväli: esiin, loppu: polvella) | 1.3 s / 1.7 s
//   kortti polvella, vapaa käsi pitää sitä (sormet reunalla) | aihe_F_4 (puoliväli .. loppu)                        | smoothstep
//   kamera työntyy kirjoituskuvaan                           | subito_f_025 .. aihe_F_4.loppu                         | smoothstep
//   kirjoitus: kynä pienin vedoin, rivi kerrallaan vas. -> oik., käsi palaa rivin alkuun | subito_f_026 .. pudotus_006 · subito_f_027 .. paateema_hyppy_5 (puoliväli); tahti = voima(orkesteri_aanekkyys) | massa 0.4 kitka 1
//   kortin viivat kasvavat kynän perässä                     | sama kirjoituksen vaihe (phi)                           |
//   pysähtyy miettimään, katse ylös ikkunoille               | pudotus_006 .. hiljaisuus_009.alku; pito hiljaisuus_009 | 1.6 s
//   katse takaisin korttiin, viimeiset sanat                 | subito_f_027 (W7 sammuu) .. paateema_hyppy_5 puoliväli | 0.9 s
//   kynä taskuun, lukee valmiin kortin                       | paateema_hyppy_5 puoliväli .. loppu -1.3                | 0.8 s
//   TEKO 2: nousee seisomaan                                 | paateema_hyppy_5.loppu -1.3 .. dim_aalto_047.alku +0.5 | 2.4 s
//   kamera siirtyy luukun kuvaan (luukku kortin kohdalla)    | paateema_hyppy_5 puoliväli .. dim_aalto_047.alku       | smoothstep
//   nostaa kortin luukun eteen                               | dim_aalto_047.alku .. tauko_006.loppu                  | 2.0 s
//   epäröi: yksi hengitys (sisään, ulos), kortti hieman mukana | hiljaisuus_010 (.20 .. .56 osuus; hengitysaika seisoo)  | smoothstep
//   toinen käsi tulee luukulle ja nostaa läppää              | aksentti_B_256 -0.9 .. -0.2 (käsi), -0.4 .. 0 (läppä) | smoothstep
//   kortti liukuu näkyvästi luukkuun (leikkautuu luukun rajalla) | aksentti_B_256 .. subito_f_029                      | smoothstep 0.75 s
//   läppä putoaa kiinni (painovoima, t^2), käsi jää luukulle | subito_f_029 +0.15 .. +0.45; käsi laskee subito_f_029 +1.1 .. +2.2 | 0.3 s / 1.1 s
//   TEKO 3: katse nousee, päätös (1b)                        | subito_f_029 .. cresc_aalto_057.loppu                   | 2.2 s
//   kamera seuraa häntä (hahmo ~40 %)                        | subito_f_029 .. dim_aalto_048.alku+1.5 (V.x(t), F = ma) | smoothstep
//   hän lähtee oikealle, tasainen kävelyvauhti 1.3 askelta/s | dim_aalto_048.alku +1.0 .. hiljaisuus_011.alku (pysähtyy) | trapetsi, loiva alku ja loppu 0.8 s
//   vetää huivia ylemmäs                                     | aksentti_B_257 .. subito_p_016                          | 0.5 s
//   pysähtyy lapsen ikkunan eteen, katsoo ylös               | hiljaisuus_011 (vain höyry)                             | pito
//   lapsen siluetti ikkunaan                                 | cresc_aalto_058.alku                                   | 1.0 s
//   puhaltaa käsiinsä (höyrypilvi)                           | subito_f_030 .. cresc_aalto_058.loppu                   | 0.6 s
//   lähtee jatkamaan, pää laskee, lapsen käsi nousee         | aksentti_B_258 (kävely alkaa) .. dim_aalto_049.loppu    | trapetsi 0.9 s / 0.8 s
//   katsoo ylös lumisateeseen                                | aksentti_B_259 .. tasanne_pp_003.loppu                  | 0.7 s
//   (tauko) kynä taskuun, käsi suulle + höyry, sivelee kortin, kynä takaisin | pudotus_006 .. subito_f_027 (q(f) osuuksina: .14 tasku, .36-.58 puhallus, .64-.78 sivelu = aksentti_B_255, .9 kynä esiin) | smoothstep
//   luukulla kamera puolikuvaan + hidas sisäänajo (hahmo ~65 %) | dim_aalto_047.alku .. subito_f_029 +0.3; ulos subito_f_029 +2.2 | smoothstep
//   kortti liukuu vaakasuoraan aukkoon, läppä auki sormella   | aksentti_B_256 -0.5 .. subito_f_029 +0.2; läppä kiinni subito_f_029 +0.3 .. +0.6 |
//   poistuu katua pitkin täysin peitettynä (ei läpinäkyvyyttä), kamera vetäytyy, poissa kuvasta ennen hiljaisuus_013.loppua (tyhjää katua ~2 s) | trapetsi aksentti_B_258 .. X_P; tasanne_pp_003.loppu -0.45 .. hiljaisuus_013.loppu -1.0 |
//   jäljet (kengän muotoiset) hänen paikkansa mukaan          | hänen x-paikkansa (katu.js jaljet), loppuvat häipymiskohtaan |
//   kamera vetäytyy hitaasti leveäksi kuvaksi, ei reunusta   | aksentti_B_259 .. hiljaisuus_013.loppu                  | smoothstep, zoom logaritmisesti
//   lapsen ikkuna jää palamaan (W5 ei sammu)                 | SAMMUMISJARJESTYS (katu.js)                             |
//   lumisade (sama kuin K20), liekit, lippu                  | orkesteri_aanekkyys (S.voima / S.pehmea), K20:n funktiot |
import { teeKortti, clamp, lerp, smooth } from '../kortti.js';
import { ASENNOT, kavely, sekoitaAsento, KYNA_KARKI } from '../keho.js';
import { ILMEET, sekoita as sekoitaIlme } from '../hahmo.js';
import { piirraKatu, aikataulu, hahmo, hoyry, valaise, sek, PALETTI, HAHMO, HOR, VR, yS, ASKEL, POSTILUUKKU } from './katu.js';
import { ISTUU } from './k20.js';

const VALO = { kohti: [-0.85, -0.35], vari: '#C9D8F0', varjo: '#2A3560', heitto: [0.5, 0.1], reuna: 0.5, savy: 0.3 };
const CX = 960, CY = 540, DEG = Math.PI / 180;
const D = HAHMO.D, HK = HAHMO.korkeus, G = yS(D), H = HK / 7.5;
const KS = 0.85, KW = 0.64, KH = 0.44;            // keho.js: kämmenen mittakaava, kortin leveys ja korkeus (pään mittoja)
const X0 = 1385;                                  // K20:n loppu
const ZF = 2.3;                                   // seurantakuvan zoom (hahmo ~42 %)
const X_STOP = 1530;                              // pysähtyy lapsen ikkunan eteen
const X_P = 1700;                                 // pysähtyy katsomaan ylös ja taakse (lapsen ikkuna)
const X_EXIT = 2420;                              // kadun pää: hän poistuu kuvasta hiljaisuus_013.loppu -3.6 s
const SIT_KAM = { z: 3.1 };                       // K20:n loppukamera
const SLOT = { x: POSTILUUKKU.x + 4, y: POSTILUUKKU.y - 2 };     // messinkilevyn keskipiste oven yksiköissä (peittää katu.js:n pienen levyn; oven keskilinja 1385, leveys 64)
const PLEVY = 38;                                                   // levyn leveys oven yksiköissä = 59 % oven leveydestä (sama joka kameran etäisyydellä)
const LUUKKU = [0.75, 4.5];                        // luukun paikka hahmon tasolla (pään mittoina, hahmon origosta); kamera asettaa sen tähän

const sOf = (z) => 1 - 1 / z;
const add = (a, b) => [a[0] + b[0], a[1] + b[1]], sub = (a, b) => [a[0] - b[0], a[1] - b[1]], mul = (a, k) => [a[0] * k, a[1] * k];
const dirA = (deg) => [Math.sin(deg * DEG), -Math.cos(deg * DEG)], perp = (a) => [-a[1], a[0]];
const rot = (a, t) => { const c = Math.cos(t), s = Math.sin(t); return [a[0] * c - a[1] * s, a[0] * s + a[1] * c]; };
const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
const mix2 = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];

// kamera: hahmotason (D) piste (xw, yw) kuvan paikkaan (fx, fy) zoomilla z
function kamTaso(xw, yw, z, fx, fy) {
  const s = sOf(z);
  return { x: CX + D * (xw - CX) - (fx * 1920 - CX) * (D - s), y: CY + D * (yw - CY) - (fy * 1080 - CY) * (D - s), zoom: z };
}
// kamera niin, että luukku (syvyys 1) on hahmon (x = X0, maa G) kohdalla paikassa (wx, wy) pään mittoina
function kamLuukku(z, wx, wy) {
  const s = sOf(z), r = (D - s) / (1 - s), Xp = X0 + wx * H, Yp = G - wy * H;
  return { x: CX + ((Xp - CX) * D - (SLOT.x - CX) * r) / (1 - r), y: CY + ((Yp - CY) * D - (SLOT.y - CY) * r) / (1 - r), zoom: z };
}
// kortin geometria (keho.js piirraKeho: kortti lähikädessä): ranteen paikka W, kämmenen kulma ang, kortin kulma kulma (astetta)
// kortin pitkä sivu on kulmassa (ang - 100) vaakatasosta (kulma = 80)
function korttiGeom(W, ang, kulma) {
  const hx = dirA(ang), hy = perp(hx), up = rot(hx, kulma * DEG), rt = [up[1], -up[0]];
  const G0 = add(W, add(mul(hx, 0.42 * KS), mul(hy, 0.02 * KS)));
  const c0 = add(G0, add(mul(rt, -0.22 * KW), mul(up, -0.07)));
  const Q = (u, v) => add(c0, add(mul(rt, u), mul(up, v)));
  return { Q, up, rt, hx, keski: Q(KW / 2, KH / 2) };
}
const ranneKortille = (keski, ang, kulma) => { const g = korttiGeom([0, 0], ang, kulma); return [keski[0] - g.keski[0], keski[1] - g.keski[1]]; };
// kynäkäsi: ranne niin, että kynän kärki on pisteessä tip, kämmen kulmassa angH, kynän akseli kulmassa angP (kärki 0.33 otteesta)
const PEN_OTE = 0.33;
const ranneKynalle = (tip, angH, angP) => {
  const hx = dirA(angH), hy = perp(hx);   // kynä on rigin käden osa (keho.js KYNA_KARKI): ranne = kärki - kärjen paikka kädessä
  return sub(tip, add(mul(hx, KYNA_KARKI[0] * KS), mul(hy, KYNA_KARKI[1] * KS)));
};
// kämmenen otepiste (kynä, läppä): sama kuin keho.js:n tarttuu-ote
const otePiste = (W, ang) => { const hx = dirA(ang), hy = perp(hx); return add(W, add(mul(hx, 0.38 * KS), mul(hy, 0.03 * KS))); };

// ilmeet
const il = (nimi, yli = {}) => ({ ...ILMEET[nimi], ...yli });
const E = {
  alku: sekoitaIlme(ILMEET.tyhja, ILMEET.suru, 0.5),                      // K20:n loppuilme
  kirjoittaa: il('lepo', { luomiAukko: 0.34, katseX: 0.25, katseY: 0.7, kulmaSisa: 0.55, kulmaUlko: -0.1, suuKaari: -0.12, suuAukko: 0.04, nyokkays: 0.35 }),
  mietti: il('lepo', { luomiAukko: 0.62, katseX: 0.45, katseY: -0.5, kulmaSisa: 0.6, kulmaUlko: -0.05, suuKaari: -0.18, suuAukko: 0.1, nyokkays: -0.1 }),
  lukee: il('suru', { luomiAukko: 0.3, katseY: 0.6, katseX: 0.2, kulmaSisa: 0.8, suuKaari: -0.3, nyokkays: 0.4 }),
  ojentaa: il('suru', { luomiAukko: 0.36, katseY: 0.45, katseX: 0.4, kulmaSisa: 0.9, suuKaari: -0.45, suuLeveys: -0.2, nyokkays: 0.45 }),
  luopuu: sekoitaIlme(ILMEET.tyhja, ILMEET.orpo, 0.55),
  paatos: sekoitaIlme(ILMEET.paatos, ILMEET.suru, 0.45),
  kavelee: sekoitaIlme(ILMEET.tyhja, ILMEET.suru, 0.5),
  katsoo: il('ihmetys', { luomiAukko: 0.62, kulmaSisa: 0.55, kulmaUlko: 0.1, katseX: 0.55, katseY: -0.55, suuAukko: 0.08, suuLeveys: -0.2, leukaAlas: 0.05, nyokkays: -0.15 }),
  puhaltaa: il('lepo', { luomiAukko: 0.14, kulmaSisa: 0.5, suuAukko: 0.3, suuLeveys: -0.55, suuKaari: 0.1, nyokkays: 0.35 }),
  vilkaisee: il('suru', { luomiAukko: 0.5, katseX: -0.95, katseY: 0.1, kulmaSisa: 0.7, suuKaari: -0.3, nyokkays: 0.05 }),
  ylos: il('lepo', { luomiAukko: 0.7, katseX: 0.3, katseY: -0.75, kulmaSisa: 0.45, suuKaari: -0.08, suuAukko: 0.1, nyokkays: -0.3 }),
};

// ruumiin perusasennot: kirjoittaessa istuu suorassa, pää kumarassa (olkapäät ovat silloin taka-asennossa, kädet yltävät polvelle luonnollisesti)
const KIRJ = { ...ISTUU, s1: 10, s2: 20, kaula: 26, paa: 50 };   // kumartuu polven yli: molemmat käsivarret laskeutuvat kortille ylhäältä (ei ristiin, ranne ei taitu; Niko P45)
const YLOS = { ...ISTUU, s1: 9, s2: 18, kaula: 16, paa: -8 };
const SEIS = { ...ASENNOT.seisoo, s1: 2, s2: 5, kaula: 12, paa: 14, olkaEteen: 0.12, istuinLaji: 'ei' };   // suora seisoma-asento

// kortin ja kynän tilat (pään mittoja hahmon origosta)
const KUL = 80, KUL_LAP = 75;   // sylissä pitävä käsi tukee korttia ALHAALTA (kämmen reidellä, sormet ylös-eteen), jotta kädet eivät ole päällekkäin (Niko P31)
const ANG = { lap: 75, luku: 95, yla: 100 };                     // kämmenen kulma; kortin pitkä sivu = ang - 100 (lap: -30 astetta, oikea reuna alhaalla polvella)
const KC = { lap: [1.12, 2.62], luku: [0.95, 4.85], yla: [LUUKKU[0] + 0.17, LUUKKU[1]], sis: [LUUKKU[0] + 0.87, LUUKKU[1]] };   // yla: kortin alareuna 0.08 luukun yläpuolella; sis: yläreuna luukun alapuolella (kortti kokonaan sisällä)
const KW_ = (n) => ranneKortille(KC[n], ANG[n === 'sis' ? 'yla' : n], n === 'lap' ? KUL_LAP : KUL);
const PEN_H = 66, PEN_P = 16, PEN_L = 0.72;                    // kirjoituskäsi: kämmenen kulma, kynän akseli, kynän pituus
const TASKU_E = [0.5, 2.75], TASKU_T = [0.8, 2.72], TASKU_P = [0.8, 2.72], TASKU_A = 100;   // kynä on takin sivutaskussa sylin korkeudella: käsi ei nouse rinnalle eikä ranne kierry (Niko P45)   // TASKU_P/_A: tauon kynänhaku, käsi povella sormet kohti rintaa   // kynäkäsi rintataskulla: ranne rinnan edessä, sormet kohti rintaa (ei kämmen auki koholla)
const U0 = 0.36, U1 = 0.62;                                         // rivin alku ja loppu kortilla (vapaa käsi peittää vasemman reunan u < 0.27)

function valmistele(S) {
  const c = (id) => S.cue(id), AT = aikataulu(S);
  const h5 = S.teemaEsiintymat('paateema_hyppy').find((e) => e.id === 'paateema_hyppy_5');
  const fF = S.teemaEsiintymat('aihe_F').find((e) => e.id === 'aihe_F_4');
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  // K20:n omat funktiot (sama sade, liekit, lippu ja tuuli ilman hyppyä saumassa)
  const vaihe = S.voima((t) => 0.2 + A(t), { massa: 1.5, kitka: 1 });
  const lepatus = S.voima((t) => 0.6 + 2 * A(t), { massa: 0.5, kitka: 1 });
  const taso = S.pehmea('orkesteri_aanekkyys', 0.2, 1.2);
  const lumiAika = S.voima((t) => 0.3 + 1.2 * A(t), { massa: 2, kitka: 1.5 });
  const V = {
    AT, h5, fF, vaihe, lepatus, taso, lumiAika,
    tH8: c('hiljaisuus_008'), t025: c('subito_f_025').t, t026: c('subito_f_026').t, tP6: c('pudotus_006').t,
    H9: c('hiljaisuus_009'), t027: c('subito_f_027').t, t028: c('subito_f_028').t,
    dim47: c('dim_aalto_047'), tauko6: c('tauko_006'), H10: c('hiljaisuus_010'), tLuukku: c('aksentti_B_256').t,
    t029: c('subito_f_029').t, tA078: c('aksentti_A_078').t, tA076: c('aksentti_A_076').t, cresc57: c('cresc_aalto_057'),
    dim48: c('dim_aalto_048'), tB257: c('aksentti_B_257').t, tP16: c('subito_p_016').t, H11: c('hiljaisuus_011'),
    t030: c('subito_f_030').t, cresc58: c('cresc_aalto_058'), tB258: c('aksentti_B_258').t, tB259: c('aksentti_B_259').t,
    dim49: c('dim_aalto_049'), tas3: c('tasanne_pp_003'), tB260: c('aksentti_B_260').t, H13: c('hiljaisuus_013'),
  };
  V.h5m = (h5.alku + h5.loppu) / 2;                       // kirjoitus päättyy teeman puolivälissä
  V.mC = (fF.alku + fF.loppu) / 2;                        // kortti ja kynä esiin
  V.tSt0 = h5.loppu - 1.3; V.tSt1 = V.dim47.alku + 0.5;   // nousu
  // kirjoituksen portti (vain äänen sallimina hetkinä) ja kirjoitusvaihe phi (F = ma: tahti = äänekkyys)
  const portti = (t) => smooth(V.t026, V.t026 + 0.4, t) * (1 - smooth(V.tP6 - 0.1, V.tP6 + 0.3, t)) + smooth(V.t027, V.t027 + 0.4, t) * (1 - smooth(V.h5m - 0.3, V.h5m + 0.1, t));
  V.portti = portti;
  V.phi = S.voima((t) => portti(t) * (0.5 + A(t)), { massa: 0.4, kitka: 1 });
  // höyry: hiljaisuuksissa 0.55 x vauhdilla (K20:n tau ennen hiljaisuus_008:aa)
  const sil0 = V.tH8.alku - AT.tau(V.tH8.alku);
  V.hTau = (t) => AT.tau(t) + 0.55 * Math.max(0, (t - AT.tau(t)) - sil0);
  // kävely: x(t) kolmesta osasta, kaikki trapetsiprofiililla (loiva alku ja loppu, ei äkillisiä vauhdinmuutoksia), jalkasykli = matka / (2 x ASKEL)
  const trap = (a, b, r, L) => { const vm = L / ((b - a) - r), T = b - a; return (t) => { const u = clamp(t - a, 0, T); return u < r ? vm * u * u / (2 * r) : u > T - r ? L - vm * (T - u) * (T - u) / (2 * r) : vm * (u - r / 2); }; };
  // osa 1: ovelta lapsen ikkunalle; alkaa dim_aalto_048.alku +1.0, pysähtyy hiljaisuus_011.alku:ssa
  const d1 = trap(V.dim48.alku + 1.0, V.H11.alku, 0.8, X_STOP - X0);
  // osa 2: lähtee aksentti_B_258:ssa (tahti 70 px/s = 1.3 askelta/s), pysähtyy katsomaan ylös ja taakse (B_259 .. tasanne_pp_003.loppu)
  const a2 = V.tB258, r2 = 0.9, b2 = a2 + (X_P - X_STOP) / 70 + r2;
  const d2 = trap(a2, b2, r2, X_P - X_STOP);
  // osa 3: jatkaa tasaisesti kadun päähän, poissa kuvasta hiljaisuus_013.loppu -3.6 s (tyhjää katua vain viimeiset 3.6 s)
  V.tL = V.tas3.loppu - 0.45; V.tExit = V.H13.loppu - 1.0;
  const r3 = 0.9, vm3 = (X_EXIT - X_P) / ((V.tExit - V.tL) - r3 / 2);
  const d3 = (t) => { const u = Math.max(0, t - V.tL); return u < r3 ? vm3 * u * u / (2 * r3) : vm3 * (u - r3 / 2); };
  V.x = (t) => X0 + d1(t) + d2(t) + d3(t);
  V.nopeus = (t) => Math.abs(V.x(t + 0.04) - V.x(t - 0.04)) / 0.08 / ASKEL;      // askelta / s
  V.t255 = c('aksentti_B_255').t;
  return V;
}

// ---- kamera ----
function kamera(t, S, V) {
  const e = (a, b) => smooth(a, b, t);
  const C0 = kamTaso(X0, G - 0.34 * HK, SIT_KAM.z, 0.5, 0.64);               // K20:n loppu: 1351 / 731 / 3.1
  const C1 = kamTaso(X0 + 1.0 * H, G - 3.3 * H, 4.4, 0.5, 0.5);              // kirjoituskuva: kasvot, kortti ja kädet
  const C2 = kamLuukku(3.7, LUUKKU[0], LUUKKU[1]);                           // luukku kortin kohdalla
  const seuraa = kamTaso(V.x(t), G - 3.4 * H, ZF, 0.40, 0.56);               // seurantakuva: hahmo n. 42 % kuvan korkeudesta, tilaa eteen
  const LAAJA = { x: 1110, y: CY, zoom: 0.85 };                              // loppu: koko katu (hän pienenee), ei reunusta
  let k = C0;
  const mx = (b, f) => { k = { x: lerp(k.x, b.x, f), y: lerp(k.y, b.y, f), zoom: lz(k.zoom, b.zoom, f) }; };
  mx(C1, e(V.t025, V.fF.loppu));
  const CF = kamTaso(X0 + 0.55 * H, G - 4.3 * H, 6.6, 0.42, 0.5);             // kasvolähikuva miettiessä (Niko P45)
  mx(CF, e(V.tP6 - 0.5, V.H9.alku + 0.2) * (1 - e(V.t027 - 0.1, V.t027 + 1.6)));   // sisään pudotus_006:n aikana, perillä hiljaisuus_009:n alussa; ulos subito_f_027:ssä
  mx(C2, e(V.h5m, V.dim47.alku));
  mx(seuraa, e(V.t029 + 2.2, V.dim48.alku + 1.5));                                 // lähtö: kamera seuraa häntä (x = V.x(t), F = ma)
  mx(LAAJA, e(V.tB259, V.tExit));                                        // aksentti_B_259 .. hiljaisuus_013.loppu: hidas vetäytyminen koko kuvaksi
  // hidas työntö kirjoittaessa (ei staattinen)
  const dolly = (1 + 0.04 * e(V.t026, V.t028) * (1 - e(V.h5m, V.dim47.alku))) * (1 + 0.10 * e(V.dim47.alku, V.t029 + 0.3) * (1 - e(V.t029 + 2.2, V.t029 + 3.4)));   // luukulla hidas sisäänajo
  k = { ...k, zoom: k.zoom * dolly };
  return { x: k.x, y: k.y, zoom: k.zoom, kehys: 0 };
}

// ---- kortin viivat (u, v kortin koordinaateissa): kasvavat kynän mukana; ei luettavaa tekstiä ----
function viivat(rivi) {
  const out = [];
  for (let r = 0; r < 5; r++) {
    const p = clamp(rivi - r, 0, 1); if (p <= 0) continue;
    const pr = Math.min(1, p / 0.88), n = 22, pts = [];
    for (let i = 0; i <= n; i++) {
      const q = i / n * pr;
      pts.push([U0 + (U1 - U0) * q, 0.39 - 0.045 * r + 0.012 * Math.sin(i * 1.9 + r * 2.1) * (0.6 + 0.4 * Math.sin(i * 0.7 + r)) + 0.005 * Math.sin(i * 4.3)]);
    }
    out.push(pts);
  }
  return out;
}

// ---- hahmo ----
// palauttaa {a: asento, meta: kortin ja kynän paikat (pään mittoja, kuvatasossa)}
function pose(t, V) {
  const e = (a, b) => smooth(a, b, t);
  const hen0 = 0.5 - 0.5 * Math.cos(2 * Math.PI * V.AT.tau(t) / 3.4);
  // epäröinti hiljaisuus_010:ssä: yksi hengitys (hengitysaika seisoo hiljaisuudessa, joten oma sisään- ja uloshengitys: .20 .. .38 sisään, .38 .. .56 ulos)
  const hd = V.H10.loppu - V.H10.alku;
  const br = e(V.H10.alku + 0.2 * hd, V.H10.alku + 0.38 * hd) * (1 - e(V.H10.alku + 0.38 * hd, V.H10.alku + 0.56 * hd));
  const hen = lerp(hen0, 1, br);
  // ruumis: istuu -> kirjoittaa -> ylös miettimään -> kirjoittaa -> seisoo
  const gLean = e(V.t025, V.fF.loppu);
  // tauko (pudotus_006 .. subito_f_027): kynä taskuun, huuhtaisee käsiä (höyry), silittää kortin polvea vasten, kynä takaisin; q(f) = osuus tauosta
  const Dp = V.t027 - V.tP6, q = (f) => V.tP6 + Dp * f;
  const gUp = e(V.tP6 + 0.2, V.H9.alku) * (1 - e(V.t027, V.t027 + 0.8));   // nostaa katseen ennen hiljaisuutta, laskee sen subito_f_027:ssä; hiljaisuudessa vain höyry liikkuu
  const gStand = e(V.tSt0, V.tSt1);
  let a = sekoitaAsento(ISTUU, KIRJ, gLean);
  a = sekoitaAsento(a, YLOS, gUp);
  a = sekoitaAsento(a, SEIS, gStand);
  // nousu (1b) päätöksenä ja kävely
  const nousu = e(V.t029, V.cresc57.loppu) * (1 - e(V.dim48.alku, V.dim48.alku + 1.5));
  const x = V.x(t), liike = smooth(0.08, 0.7, V.nopeus(t));
  a = { ...a, nousu: 0.75 * nousu };
  // pää: lukee kumarassa, epäröinnin hengitys kumartaa, luukun jälkeen pää laskee
  a.paa += 14 * e(V.h5m, V.h5m + 0.8) * (1 - e(V.dim47.alku, V.dim47.alku + 1.0)) + 16 * (e(V.H10.alku + 0.12 * hd, V.H10.alku + 0.3 * hd) * (1 - e(V.H10.alku + 0.6 * hd, V.H10.alku + 0.78 * hd)))
    + 14 * e(V.t029 + 0.4, V.t029 + 1.4);
  a.kaula += 6 * (e(V.H10.alku + 0.12 * hd, V.H10.alku + 0.3 * hd) * (1 - e(V.H10.alku + 0.6 * hd, V.H10.alku + 0.78 * hd)));
  { const p0 = 22, p1 = 16; if (a.paa > p0) a.paa = p0 + p1 * Math.tanh((a.paa - p0) / p1); }   // pään kumarrus pehmeästi rajattu 38 asteeseen: leuka ei painu huivin ja rinnan läpi (Niko P32)
  if (liike > 0) {
    const w = { ...kavely((x - HAHMO.xPortaat) / (2 * ASKEL)), istuinLaji: 'ei', ikE: [0, 0, 0, 0], ikT: [0, 0, 0, 0], paino: 0.3 };
    a = sekoitaAsento(a, w, liike * 0.85);
  }
  // ---- kädet (IK-kohteet pään mittoina, hahmon origosta) ----
  const meta = { kortti: false, kynaA: 0, kuva: null, sprite: false, flap: 0 };
  const kuva = { phi: V.phi.paikka(t) };
  const nStand = e(V.tSt0, V.tSt1), nSlot = e(V.dim47.alku, V.tauko6.loppu), nPush = e(V.tLuukku - 0.5, V.t029 + 0.2);
  // lähikäsi (E): pitää korttia
  let Wn = [1.11, 2.585], wE = 0, kE = 3, angE = 75;
  {
    const eTaskuun = e(V.t025, V.t025 + 1.3), eSyliin = e(V.mC, V.fF.loppu);
    Wn = mix2(Wn, TASKU_E, eTaskuun); wE = eTaskuun;
    Wn = mix2(Wn, KW_('lap'), eSyliin);
    Wn = mix2(Wn, KW_('luku'), nStand);                  // nousu: kortti luettavaksi kasvojen eteen
    Wn = mix2(Wn, KW_('yla'), nSlot);                    // nostaa kortin luukun eteen
    meta.Wn0 = [Wn[0], Wn[1]];                           // pitopaikka luukun edessä: kortin etureuna on tässä aukon reunalla; kortti katoaa vasta työnnön mukana (Niko P43/4)
    Wn = mix2(Wn, KW_('sis'), nPush);                    // työntää kortin luukkuun
    angE = ANG.lap;
    angE = lerp(angE, ANG.luku, nStand); angE = lerp(angE, ANG.yla, nSlot);
    Wn = [Wn[0], Wn[1] + 0.05 * br];                     // hengitys nostaa korttia hieman
    // lukitaan ote: lähikäsi pysyy kortilla / luukulla, kunnes käsi laskee (subito_f_029 +1.1 .. +2.2)
    wE = wE * (1 - e(V.t029 + 1.1, V.t029 + 2.2));
    kE = lerp(3, 2, e(V.mC - 0.2, V.mC + 0.2));
    // kortti pysyy KÄDESSÄ (vartalon edessä) luukulle asti; vasta työnnön alkaessa se piirretään luukun tasoon (aiemmin se siirtyi luukun tasoon jo noustessa ja näkyi vartalon takana = "kirje menee kehon läpi", Niko P32)
    meta.kortti = t >= V.mC && t < V.tLuukku - 0.5;
    meta.sprite = t >= V.tLuukku - 0.5 && t < V.t029 + 0.6;
  }
  const kul = lerp(KUL_LAP, KUL, nStand);
  const geom = korttiGeom(Wn, angE, kul);
  meta.Wn = Wn; meta.angE = angE; meta.kul = kul;
  // kynäkäsi (T): taskusta, kynä korttiin, kirjoitus, taskuun; myöhemmin läpän nosto
  let Wt = [1.93, 2.22], wT = 0, kT = 3, angT = 100, tip = null, pAng = PEN_P, pm = 0, kPm = 2, pen0 = 0;
  {
    const fTaskuun = e(V.t025 + 0.2, V.t025 + 1.5);
    Wt = mix2(Wt, TASKU_T, fTaskuun);
    const g = clamp(V.portti(t), 0, 1);
    const phi = V.phi.paikka(t) / 0.9, rivi = Math.floor(phi), f = phi - rivi, rr = Math.min(rivi, 4);
    kuva.rivi = Math.min(phi, 4.999);
    const uK = f < 0.88 ? U0 + (U1 - U0) * (f / 0.88) : lerp(U1, U0, smooth(0.88, 1.0, f));
    const vK = 0.39 - 0.045 * (rr + smooth(0.88, 1.0, f));   // rivit pysyvät kortin yläosassa: kynäkäsi ei laskeudu pitävän käden päälle (P31)
    const wig = f < 0.88 ? 1 : 0;
    const Uu = uK + wig * 0.016 * Math.sin(2 * Math.PI * 5 * f), Vv = vK + wig * 0.02 * Math.abs(Math.sin(2 * Math.PI * 5 * f));
    // kärki kortilla; kun kirjoitus ei ole sallittu, kärki nousee hieman irti kortista (kortin normaalin suuntaan)
    const tipC = add(geom.Q(clamp(Uu, 0.03, 0.6), clamp(Vv, 0.04, 0.4)), mul(geom.up, 0.12 * (1 - g)));
    // ranne seuraa kärkeä vain osittain (pienet vedot tulevat sormista, rivin vaihto ranteesta)
    const tipRanne = mix2(tipC, geom.Q(0.45, vK), 0.4);
    const Wkirj = ranneKynalle(tipC, PEN_H, PEN_P);
    const fKorttiin = e(V.mC, V.fF.loppu + 0.2);
    Wt = mix2(Wt, Wkirj, fKorttiin);
    angT = lerp(angT, PEN_H, fKorttiin);
    const fTaskuun2 = e(V.h5m + 0.1, V.h5m + 0.9);
    Wt = mix2(Wt, TASKU_T, fTaskuun2); angT = lerp(angT, 100, fTaskuun2);
    wT = e(V.t025 + 0.1, V.t025 + 0.6) * (1 - e(V.h5m + 0.9, V.h5m + 1.6));
    meta.kynaA = e(V.mC, V.mC + 0.2) * (1 - e(V.h5m + 0.75, V.h5m + 0.95)) * (1 - pen0);
    // tauko: kynä taskuun, käsi suulle (puhallus), sivelee korttia, kynä takaisin (q(f) = osuus tauosta pudotus_006 .. subito_f_027)
    {
      const MOUTH = [0.62, 3.52], SA = [0.78, 3.12], SB = [1.0, 2.98];   // sively ylhäältä (kämmen alas-eteen), ei pitävän käden päältä (P31)
      const kf = [[0.14, TASKU_P, TASKU_A, 2], [0.18, TASKU_P, TASKU_A, 2], [0.36, MOUTH, 160, 4], [0.58, MOUTH, 160, 4], [0.72, TASKU_P, TASKU_A, 2], [0.8, TASKU_P, TASKU_A, 2], [0.86, TASKU_P, TASKU_A, 2], [0.9, TASKU_P, TASKU_A, 2]];
      let i = 0; while (i < kf.length - 2 && t >= q(kf[i + 1][0])) i++;
      const A_ = kf[i], B_ = kf[i + 1], u = clamp((t - q(A_[0])) / (q(B_[0]) - q(A_[0])), 0, 1), us = u * u * (3 - 2 * u);
      const Wp = mix2(A_[1], B_[1], us);
      pm = 0;   // P45: tauolla kädet pysyvät kortilla (ei taskua, ei kättä suulle): kuva on kasvoissa
      Wt = mix2(Wt, Wp, pm); angT = lerp(angT, lerp(A_[2], B_[2], us), pm); kPm = lerp(A_[3], B_[3], us);
      pen0 = 0;
      meta.kynaA *= 1 - pen0;   // kynä on tauon ajan taskussa (aiemmin pen0 luettiin ennen kuin se laskettiin, joten kynä jäi käteen kasvojen eteen)
    }
    // kynän kärki: korttiin asti kun kirjoittaa, muuten otteesta eteen
    const Gp = otePiste(Wt, angT), pD = dirA(angT + 15);
    const tipFree = add(Gp, mul(pD, PEN_OTE));
    tip = mix2(tipFree, tipC, fKorttiin * (1 - fTaskuun2) * (1 - pm));
    const dd = sub(tip, Gp), dl = Math.hypot(dd[0], dd[1]) || 1;
    meta.pen = { tip, dir: [dd[0] / dl, dd[1] / dl] };
  }
  // luukun läppä: toinen käsi nostaa sitä (aksentti_B_256 -0.9 .. -0.2 käsi, -0.4 .. 0 läppä), läppä putoaa kiinni subito_f_029 +0.15 .. +0.45
  const fFl = e(V.tLuukku - 0.9, V.tLuukku - 0.5), uCl = clamp((t - (V.t029 + 0.3)) / 0.3, 0, 1);
  const avaus = e(V.tLuukku - 0.6, V.tLuukku - 0.2) * (1 - uCl * uCl);
  meta.flap = avaus;
  {
    const lip = [LUUKKU[0] + 0.5, LUUKKU[1] + 0.34 - 0.06 * avaus];           // läpän YLÄREUNA: käsi tulee ylhäältä ja painaa läpän sisään, jotta se ei ole korttikäden päällä (P32)
    const angF = 20, WF = sub(lip, add(mul(dirA(angF), 0.38 * KS), mul(perp(dirA(angF)), 0.03 * KS)));
    const wF = fFl * (1 - e(V.t029 + 0.35, V.t029 + 0.8));
    Wt = mix2(Wt, WF, fFl); angT = lerp(angT, angF, fFl); wT = Math.max(wT * (1 - fFl), wF);
    kT = lerp(lerp(3, 2, e(V.mC - 0.2, V.mC + 0.2)), 2, fFl);
    kT = lerp(kT, kPm, pm);
  }
  a.ikE = [Wn[0], Wn[1], angE, wE]; a.ikT = [Wt[0], Wt[1], angT, wT];
  a.peukaloPiiloE = e(V.mC, V.fF.loppu) * (1 - nStand);   // sylissä pitävän käden peukalo on kortin alla
  a.kynaT = meta.kynaA; meta.kynaA = 0;   // kynä piirretään rigin kädessä (peukalon ja etusormen välissä), ei erikseen käden päälle (Niko P45)
  // kun kädet laskeutuvat luukulta, ne rentoutuvat (muoto 0): ote-muoto riippuvassa kädessä näytti peukalolta kämmenen väärällä puolella (Niko P33)
  a.kE = lerp(kE, 0, e(V.t029 + 1.1, V.t029 + 2.2)); a.kT = lerp(kT, 0, e(V.t029 + 0.5, V.t029 + 1.4));
  a.kortti = meta.kortti ? 1 : 0; a.korttiKulma = kul;
  { const pen = e(V.mC - 0.3, V.mC) * (1 - e(V.h5m + 0.9, V.h5m + 1.4)); a.zT = lerp(1, 8.8, pen); }   // kynäkäsi kortin edessä (8,5) mutta lähikäden (9) takana: kädet eivät mene ristiin (Niko P45)
  a.zE = 9;
  meta.kuva = kuva;
  // ---- kävelyn eleet ----
  // huivin veto (aksentti_B_257 .. subito_p_016): lähikäsi kaulalle
  const eH = e(V.tB257, V.tB257 + 0.5) * (1 - e(V.tP16 - 0.45, V.tP16));
  // puhaltaa käsiinsä (subito_f_030 .. cresc_aalto_058.loppu): molemmat kädet suulle
  const eB = e(V.t030, V.t030 + 0.6) * (1 - e(V.cresc58.loppu - 0.5, V.cresc58.loppu));
  if (eH > 0) { a.ikE = [lerp(a.ikE[0], 0.6, eH), lerp(a.ikE[1], 5.6, eH), lerp(a.ikE[2], 150, eH), Math.max(a.ikE[3] * (1 - eH), 0) + eH]; a.kE = lerp(a.kE, 4, eH); }
  if (eB > 0) {
    a.ikE = [lerp(a.ikE[0], 0.52, eB), lerp(a.ikE[1], 6.0, eB), lerp(a.ikE[2], 172, eB), Math.max(a.ikE[3] * (1 - eB), 0) + eB];
    a.ikT = [lerp(a.ikT[0], 0.66, eB), lerp(a.ikT[1], 5.92, eB), lerp(a.ikT[2], 165, eB), Math.max(a.ikT[3] * (1 - eB), 0) + eB];
    a.kE = lerp(a.kE, 4, eB); a.kT = lerp(a.kT, 4, eB);
    a.paa += 8 * eB; a.s2 += 3 * eB;
  }
  // katse: ikkunalle (hiljaisuus_011), olan yli (B_258), ylös (B_259)
  const eK = e(V.H11.alku - 0.2, V.H11.alku + 0.4) * (1 - e(V.t030, V.t030 + 0.6));
  const eV = e(V.tB258, V.tB258 + 0.7) * (1 - e(V.dim49.loppu - 0.8, V.dim49.loppu));
  const eY = e(V.tB259, V.tB259 + 0.7) * (1 - e(V.tas3.loppu - 0.8, V.tas3.loppu));
  a.paa += -12 * eK - 14 * eY + 10 * eV; a.kaula += -6 * eK - 6 * eY;
  // hengitys (K20:n tapa; hengitysaika pysähtyy hiljaisuuksissa, epäröinnin hengitys br mukana)
  const kokoIst = 1 - gStand;
  a.s2 += 3.96 * hen * kokoIst; a.olat = (a.olat ?? 0) + 0.41 * hen * kokoIst + 0.2 * hen * (1 - kokoIst); a.s1 += 4 * (hen - 0.5) * kokoIst;
  a.istuinLaji = 'ei'; a.talvi = 0.6; a.tuuliEdesta = 0; a.selin = 0;
  // ilme
  let m = E.alku;
  m = sekoitaIlme(m, E.kirjoittaa, gLean * (1 - gUp));
  m = sekoitaIlme(m, E.mietti, gUp);
  m = sekoitaIlme(m, E.lukee, e(V.h5m, V.h5m + 0.8) * (1 - e(V.tSt1, V.dim47.alku + 1.5)));
  m = sekoitaIlme(m, E.ojentaa, e(V.dim47.alku, V.tauko6.loppu) * (1 - e(V.tLuukku + 0.3, V.tLuukku + 1.0)));
  m = sekoitaIlme(m, E.luopuu, e(V.tLuukku + 0.3, V.tLuukku + 1.0) * (1 - e(V.t029 + 0.3, V.cresc57.loppu)));
  m = sekoitaIlme(m, E.paatos, e(V.t029 + 0.3, V.cresc57.loppu));
  m = sekoitaIlme(m, E.kavelee, e(V.dim48.alku, V.dim48.alku + 1.5));
  m = sekoitaIlme(m, E.katsoo, eK);
  m = sekoitaIlme(m, E.puhaltaa, eB);
  m = sekoitaIlme(m, E.luopuu, 0.8 * eV);
  m = sekoitaIlme(m, E.ylos, eY);
  a.ilme = m;
  meta.puhallus = t - (V.t030 + 0.9); meta.puh2 = t - V.t255;   // aksentti_B_255: yksi pidempi huokaus (höyry)
  return { a, meta };
}

// kortin kuva (kirjoituspuoli, keho.js:n kortti): paperi ja lyijykynäviivat, jotka kasvavat kynän mukana; tekstiä ei näytetä
function korttiKuva(rivi) {
  return (cx, w, h) => {
    cx.fillStyle = '#F5F0E6'; cx.fillRect(0, 0, w, h);
    cx.strokeStyle = 'rgba(70,86,128,0.55)'; cx.lineWidth = Math.max(0.8, h * 0.03); cx.lineCap = 'round'; cx.lineJoin = 'round';
    for (const pts of viivat(rivi)) {
      cx.beginPath();
      pts.forEach(([u, v], i) => { const xx = (u - 0.035) / 0.57 * w, yy = (0.405 - v) / 0.37 * h; if (i) cx.lineTo(xx, yy); else cx.moveTo(xx, yy); });
      cx.stroke();
    }
  };
}

function hahmoTila(t, V, S) {
  const P = pose(t, V);
  const palavat = Object.values(V.AT.ikkunat(t)).reduce((s, v) => s + v.pala, 0) / 8;
  const x = V.x(t), taso = V.taso(t);
  // häipyminen pimeään: tummuu ja himmenee paikkansa mukaan (x 1500 .. X_POIS); varjo ja kontakti himmenevät samassa suhteessa
  const dk = 0.5 * smooth(1500, 2300, x), al = 1;                // ei läpinäkyvyyttä: kaukana vain hieman tummempi ilmaperspektiivi
  const Hm = {
    x, y: G, D, korkeus: HK, suunta: 1, asento: P.a, tuuli: -(0.3 + 0.6 * taso) * 0.5,
    varjo: true, varjoAlfa: 0.4 * al, kontakti: 0,
    savyKohti: [-1.0, -0.45], savyValo: sek(sek('#B4C8EE', '#FFC27A', 0.28 * (0.35 + 0.65 * palavat)), '#1B2650', dk), savyVarjo: sek('#2C3A6A', '#141C3C', dk),
    savy: lerp(0.28, 0.7, dk), jako: 0.2, jakoX: 0.2, jakoY: 0, reunaVari: sek('#C9D8F0', '#3A4C86', dk),
    korttiKuva: korttiKuva(P.meta.kuva.rivi ?? 0),
  };
  P.meta.alfa = al;
  return { Hm, meta: P.meta };
}

// hahmon piirto + höyry + kynä (tason D koordinaateissa)
function piirraHahmo(c, KK, Hm, meta, t, V) {
  if (meta.alfa <= 0.002) return;
  const px = (p) => [Hm.x + p[0] * H, Hm.y - p[1] * H];
  c.save(); c.globalAlpha = meta.alfa;
  const r = hahmo(c, Hm, KK);
  if (r) {
    hoyry(c, r.suu, V.hTau(t), 1, HK, 0.8, undefined, true);
    if (meta.puhallus > 0 && meta.puhallus < 2.6) hoyry(c, r.suu, meta.puhallus, 1, HK, 1.3, undefined, true);
    if (meta.puh2 > 0 && meta.puh2 < 2.4) hoyry(c, r.suu, meta.puh2, 1, HK, 1.1, undefined, true);
  }
  if (meta.kynaA > 0.01 && meta.pen) {   // kynä: kärki kortilla, ote kädessä (kärki ja runko samaa suoraa)
    const [tx, ty] = px(meta.pen.tip), d = meta.pen.dir, L = PEN_L * H, x0 = tx - d[0] * L, y0 = ty + d[1] * L, vx = tx - d[0] * L * 0.12, vy = ty + d[1] * L * 0.12;
    c.save(); c.globalAlpha = meta.alfa * meta.kynaA; c.lineCap = 'butt';
    c.strokeStyle = '#B07A3E'; c.lineWidth = 0.05 * H + 0.6; c.beginPath(); c.moveTo(x0, y0); c.lineTo(vx, vy); c.stroke();
    c.strokeStyle = '#2B2F3C'; c.beginPath(); c.moveTo(vx, vy); c.lineTo(tx, ty); c.stroke();
    c.restore();
  }
  c.restore();
}

// luukun taso: messinkinen postiluukku (syvyys 1, piirretty juuri hahmon taakse, D + 0.0002), mitoitettu pään mittoina (H) niin että kortti mahtuu:
// levy 1.6 x 0.8, aukko 1.2 x 0.52, läppä saranoitu aukon yläreunasta ja avautuu sisäänpäin (lyhenee ylös). Kortti liukuu vaakasuoraan aukkoon ja
// leikkautuu aukon oikeaan reunaan (menee levyn oikean kehyksen alle); sama kuva koko kohtauksen ajan (ei ilmestymistä).
function piirraLuukkuTaso(c, K, Hm, meta, t, V) {
  const v = K.nakyma(SLOT.x, SLOT.y, 1), kk = v[2] / K.nakyma(0, 0, D)[2];   // kk: oven yksikkö -> hahmotason px
  // sauma K20:een: katu.js piirtää saman levyn samassa koossa ja paikassa (38 x 19, keskipiste POSTILUUKKU + (4, -2)); levy ei kasva
  const mm = 1, p0 = K.tasolle([v[0], v[1]], D);
  const p = [p0[0] - 4 * kk * (1 - mm), p0[1] + 2 * kk * (1 - mm)], sx = lerp(30 / 38, 1, mm), sy = lerp(8 / 19, 1, mm);
  const px = (q) => [Hm.x + q[0] * HK / 7.5, Hm.y - q[1] * HK / 7.5];
  const H = PLEVY / 1.6 * kk;                                       // levyn mitta (1.6 H = levyn leveys) skaalautuu oven mukana
  const hx = (u) => p[0] + u * H, hy = (w) => p[1] - w * H;      // u, w: pään mittoja luukun keskeltä
  const OL = -0.6, OR = 0.6, OT = 0.26, OB = -0.26;
  c.save(); c.translate(p[0], p[1]); c.scale(sx, sy); c.translate(-p[0], -p[1]);
  // levy: messinki, vino reunavalo ylhäällä vasemmalla (kuu), varjo alhaalla oikealla
  const g = c.createLinearGradient(hx(-0.8), hy(0.4), hx(0.8), hy(-0.4));
  g.addColorStop(0, '#D9BC72'); g.addColorStop(0.5, '#BFA05A'); g.addColorStop(1, '#8F7440');
  c.fillStyle = g; c.fillRect(hx(-0.8), hy(0.4), 1.6 * H, 0.8 * H);
  c.strokeStyle = '#E9D79B'; c.lineWidth = 0.03 * H; c.beginPath(); c.moveTo(hx(-0.8), hy(-0.4)); c.lineTo(hx(-0.8), hy(0.4)); c.lineTo(hx(0.8), hy(0.4)); c.stroke();
  c.strokeStyle = '#6E5A30'; c.beginPath(); c.moveTo(hx(0.8), hy(0.4)); c.lineTo(hx(0.8), hy(-0.4)); c.lineTo(hx(-0.8), hy(-0.4)); c.stroke();
  c.fillStyle = '#5E4C2A'; for (const [u, w] of [[-0.72, 0.32], [0.72, 0.32], [-0.72, -0.32], [0.72, -0.32]]) { c.beginPath(); c.arc(hx(u), hy(w), 0.035 * H, 0, 7); c.fill(); }
  // aukko (tumma)
  c.fillStyle = '#10142A'; c.fillRect(hx(OL), hy(OT), (OR - OL) * H, (OT - OB) * H);
  c.fillStyle = '#1C2140'; c.fillRect(hx(OL), hy(OT), (OR - OL) * H, 0.07 * H);
  // kortti: vaakasuora liuku, leikkautuu aukon oikeaan reunaan
  if (meta.sprite) {
    const gm = korttiGeom(meta.Wn, meta.angE, meta.kul);
    const P = (u, w) => px(gm.Q(u, w));
    c.save();
    const g0 = korttiGeom(meta.Wn0 || meta.Wn, meta.angE, meta.kul), raja = Math.max(px(g0.Q(KW, 0))[0], px(g0.Q(KW, KH))[0]);   // leikkausraja = kortin etureuna pitopaikassa: työntö vie kortin rajan taa
    c.beginPath(); c.rect(-4000, -4000, raja + 4000, 12000); c.clip();
    const A = P(0, 0), B = P(KW, 0), C = P(KW, KH), Dd = P(0, KH);
    c.fillStyle = '#F4F0E6'; c.beginPath(); c.moveTo(...A); c.lineTo(...B); c.lineTo(...C); c.lineTo(...Dd); c.closePath(); c.fill();
    c.strokeStyle = '#D6CFBF'; c.lineWidth = 1.2; c.stroke();
    const o = P(0, 0), eu = [P(1, 0)[0] - o[0], P(1, 0)[1] - o[1]], ev = [P(0, 1)[0] - o[0], P(0, 1)[1] - o[1]];
    c.transform(eu[0], eu[1], ev[0], ev[1], o[0], o[1]);
    c.strokeStyle = 'rgba(70,86,128,0.55)'; c.lineWidth = 0.014; c.lineCap = 'round'; c.lineJoin = 'round';
    for (const pts of viivat(5)) { c.beginPath(); pts.forEach(([u, w], i) => { if (i) c.lineTo(u, w); else c.moveTo(u, w); }); c.stroke(); }
    c.restore();
  }
  // läppä: saranoitu aukon yläreunasta; auki = kääntyy sisäänpäin (lyhenee ylöspäin), putoaa kiinni
  {
    const h = (OT - OB) * (1 - 0.86 * meta.flap);
    c.fillStyle = '#C5A760'; c.fillRect(hx(OL), hy(OT), (OR - OL) * H, h * H);
    c.fillStyle = '#E7D494'; c.fillRect(hx(OL), hy(OT) + h * H - 0.035 * H, (OR - OL) * H, 0.035 * H);
    c.fillStyle = '#7A6334'; c.fillRect(hx(OL), hy(OT), (OR - OL) * H, 0.03 * H);       // sarana
  }
  c.restore();
}

function piirra(K, t, S, V) {
  // valo = K20:n loppu (kuu vasemmalta)
  K.valo.vari = '#C9D8F0'; K.valo.kohti = [-0.85, -0.35]; K.valo.heitto = [0.5, 0.1]; K.valo.reuna = 0.5;
  const ikk = V.AT.ikkunat(t);
  const lapsi = { nakyy: smooth(V.cresc58.alku, V.cresc58.alku + 1.0, t), kasi: smooth(V.tB258, V.tB258 + 0.8, t) * (0.9 + 0.1 * Math.sin(V.lepatus.paikka(t) * 3)) };
  const { Hm, meta } = hahmoTila(t, V, S);
  const x = Hm.x;
  const T = {
    ikkunat: ikk, liekki: V.lepatus.paikka(t), lapsi, luukku: 0,
    lippu: { tuuli: 0.3 + 0.4 * V.taso(t), vaihe: V.vaihe.paikka(t) * 1.6, isku: 0 },
    savu: V.vaihe.paikka(t) * 0.5, tuuli: 0.4 + 0.4 * V.taso(t),
    jaljet: [{ x0: 280, x1: 1330 }, { x0: X0 + 12, x1: Math.max(1619, Math.min(x, X_EXIT) - 15) }],      // omat jäljet loppuvat häipymispaikkaan
    hoyry: null,
  };
  piirraKatu(K, t, T);
  // lumisade: sama kuin K20:ssä (kaksi kevyttä kerrosta)
  const lv = valaise(PALETTI.lumiValo, T), lt = { t: V.lumiAika.paikka(t), tuuliMatka: 0.7 * V.lumiAika.paikka(t) };   // sivumatka = saman voiman integraali (tuuli * t hyppäsi)
  K.taso(1.4, (c) => K.lumi(c, { t: lt.t, n: 70, siemen: 3, tuuliMatka: lt.tuuliMatka, nopeus: 22, koko: 1.6, x0: -400, x1: 2400, y0: -100, y1: 1100, vari: lv }));
  K.taso(0.85, (c) => K.lumi(c, { t: lt.t, n: 30, siemen: 9, tuuliMatka: lt.tuuliMatka, nopeus: 34, koko: 1.3, x0: -400, x1: 2400, y0: -100, y1: 1150, vari: lv }));
  K.taso(D + 0.0002, (c) => piirraLuukkuTaso(c, K, Hm, meta, t, V));
  K.taso(D, (c, KK) => piirraHahmo(c, KK, Hm, meta, t, V));
}

const kortti = teeKortti({
  id: 'k21', otsikko: '', paletti: { tausta: '#0B1022' },
  valo: VALO, horisontti: HOR, vesiraja: VR,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
