// k21 "Itsenäisyyspäivä" – loppu, v3. Sama katu; joka soinnulla (subito_f_025–031) yhden ikkunan kynttilät sammuvat.
// HÄN HALUAA jättää viestin · TEKEE (kolme tekoa = kolme toistoa): (1) ottaa kortin ja kynän rintataskusta, kirjoittaa korttiin rivi kerrallaan,
// pysähtyy miettimään (katse ylös valaistuille ikkunoille), kirjoittaa viimeiset sanat; (2) nousee, ojentaa kortin postiluukulle, epäröi
// hiljaisuudessa ja päästää irti; (3) lähtee oikealle (suunta +1, ei käännöstä, ei peilausta), vetää huivia, pysähtyy lapsen ikkunan eteen,
// puhaltaa käsiinsä, jatkaa, vilkaisee olkansa yli kun lapsi nostaa kätensä, kävelee kuvan reunan yli · ESTE: pimeä talo, kylmä, sana ei tule ·
// TUNNE: kaipaus -> päätös -> helpotus ja haikeus.
// Alku = K20:n loppu täsmälleen (hahmo x 1385, istuu, kamera 1351/731/3.1, sama valo, sade, liekit, höyry, jäljet). Hahmo katsoo koko ajan oikealle.
// Postiluukku on ovessa hänen vieressään (oikealla): kortti ojennetaan eteen, kääntymistä ei tarvita. Kirjasto: kortti.js + katu.js.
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
//   TEKO 1: käsi rintataskuun, kortti ja kynä esiin          | subito_f_025 .. aihe_F_4 (puoliväli: esiin, loppu: syliin) | 1.3 s / 1.7 s
//   kamera työntyy kirjoituskuvaan                           | subito_f_025 .. aihe_F_4.loppu                         | smoothstep
//   kirjoitus: kynä rivi kerrallaan, käsi palaa rivin alkuun | subito_f_026 .. pudotus_006 · subito_f_027 .. paateema_hyppy_5 (puoliväli); tahti = voima(orkesteri_aanekkyys) | massa 0.4 kitka 1
//   kortin viivat kasvavat kynän perässä                     | sama kirjoituksen vaihe (phi)                           |
//   pysähtyy miettimään, katse ylös ikkunoille               | pudotus_006 .. hiljaisuus_009.alku; pito hiljaisuus_009 | 1.6 s
//   katse takaisin korttiin, viimeiset sanat                 | subito_f_027 (W7 sammuu) .. paateema_hyppy_5 puoliväli | 0.9 s
//   kynä taskuun, lukee valmiin kortin                       | paateema_hyppy_5 puoliväli .. loppu -1.3                | 0.8 s
//   TEKO 2: nousee seisomaan                                 | paateema_hyppy_5.loppu -1.3 .. dim_aalto_047.alku +0.5 | 2.4 s
//   kamera siirtyy luukun kuvaan (luukku kortin kohdalla)    | paateema_hyppy_5 puoliväli .. dim_aalto_047.alku       | smoothstep
//   ojentaa kortin luukulle                                  | dim_aalto_047.alku .. tauko_006.loppu                  | 2.0 s
//   epäröi luukun edessä (vain höyry liikkuu)                | hiljaisuus_010 (tauko_006.loppu .. aksentti_B_256)     | pito
//   päästää irti, kortti luukkuun, läppä kolahtaa            | aksentti_B_256                                         | 0.45 s / flap 0.25 s
//   käsi vetäytyy, olkapäät putoavat                         | aksentti_B_256 .. subito_f_029                          | 0.7 s
//   TEKO 3: katse nousee, päätös (1b)                        | subito_f_029 .. cresc_aalto_057.loppu                   | 2.2 s
//   kamera seuraa häntä (hahmo ~42 %)                        | subito_f_029 .. dim_aalto_048.alku+1.5 (V.x(t), F = ma)  | smoothstep
//   kamera vetäytyy, reunus palaa (ainoa kerta)              | aksentti_B_259 .. aksentti_A_078 (zoom 2.3 -> 1.55, kehys) | hidas
//   hän lähtee oikealle, tasainen hidas askel (KASK 0.75)    | dim_aalto_048.alku .. hiljaisuus_011.alku (pysähtyy)   | liikkeellelähtö 0.9 s, jarru 1.0 s
//   vetää huivia ylemmäs                                     | aksentti_B_257 .. subito_p_016                          | 0.5 s
//   pysähtyy lapsen ikkunan eteen, katsoo ylös               | hiljaisuus_011 (vain höyry)                             | pito
//   lapsen siluetti ikkunaan                                 | cresc_aalto_058.alku                                   | 1.0 s
//   puhaltaa käsiinsä (höyrypilvi)                           | subito_f_030 .. cresc_aalto_058.loppu                   | 0.6 s
//   jatkaa; pää laskee (ei vilkaisua), lapsen käsi nousee    | aksentti_B_258 .. dim_aalto_049.loppu                   | 0.7 s / 0.8 s
//   katsoo ylös lumisateeseen                                | aksentti_B_259 .. tasanne_pp_003.loppu                  | 0.7 s
//   astuu kuvan reunan yli (reunuksen keskelle)              | aksentti_A_078 (b2)                                     | kävelyn nopeus lasketaan tästä
//   häipyy pimeään (alfa), jäljet jatkuvat haalistuen        | aksentti_A_078 .. hiljaisuus_013.alku (poissa viimeistään) | smoothstep^2
//   jäljet (kengän muotoiset) hänen paikkansa mukaan, reunuksen yli | hänen x-paikkansa (katu.js jaljet)               |
//   kamera vetäytyy kokonaiseksi kortiksi                    | aksentti_A_078 .. hiljaisuus_013.loppu                  | smoothstep
//   lapsen ikkuna jää palamaan (W0 sammuu viimeisenä)        | aksentti_A_078 (subito_f_031)                           | 0.35 s
//   lumisade (sama kuin K20), liekit, lippu                  | orkesteri_aanekkyys (S.voima / S.pehmea), K20:n funktiot |
import { teeKortti, clamp, lerp, smooth } from '../kortti.js';
import { ASENNOT, kavely, sekoitaAsento } from '../keho.js';
import { ILMEET, sekoita as sekoitaIlme } from '../hahmo.js';
import { piirraKatu, aikataulu, yliReunan, hahmo, hoyry, piirraJaljet, valaise, sek, PALETTI, HAHMO, HOR, VR, yS, ASKEL, POSTILUUKKU } from './katu.js';
import { ISTUU } from './k20.js';

const VALO = { kohti: [-0.85, -0.35], vari: '#C9D8F0', varjo: '#2A3560', heitto: [0.5, 0.1], reuna: 0.5, savy: 0.3 };
const CX = 960, CY = 540, REUNA = 1920 * 0.04, DEG = Math.PI / 180;
const D = HAHMO.D, HK = HAHMO.korkeus, G = yS(D), H = HK / 7.5;
const KS = 0.85, KW = 0.64, KH = 0.44;            // keho.js: kämmenen mittakaava, kortin leveys ja korkeus (pään mittoja)
const X0 = 1385;                                  // K20:n loppu
const ZF = 2.3;                                   // seurantakuvan zoom (hahmo ~42 %)
const KASK = 0.75;                                // askelpituuden kerroin (hidas kadenssi, lyhyt askel)
const Z3 = 1.55;                                  // kävelykuvan zoom (reunuksen kanssa hahmo >= 20 % ruudun korkeudesta)
const XC_A = 1290, XC_B = 1328;                   // kävelykuvan keskipiste hahmotasolla (D 0.92): alku, loppu
const X_STOP = 1530;                              // pysähtyy lapsen ikkunan eteen
const SIT_KAM = { z: 3.1 };                       // K20:n loppukamera

const sOf = (z) => 1 - 1 / z;
const add = (a, b) => [a[0] + b[0], a[1] + b[1]], mul = (a, k) => [a[0] * k, a[1] * k];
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
  return { x: CX + ((Xp - CX) * D - (POSTILUUKKU.x - CX) * r) / (1 - r), y: CY + ((Yp - CY) * D - (POSTILUUKKU.y - CY) * r) / (1 - r), zoom: z };
}
// kortin geometria (keho.js piirraKeho: kortti lähikädessä): ranteen paikka W, kämmenen kulma ang, kortin kulma kulma (astetta)
function korttiGeom(W, ang, kulma) {
  const hx = dirA(ang), hy = perp(hx), up = rot(hx, kulma * DEG), rt = [up[1], -up[0]];
  const G0 = add(W, add(mul(hx, 0.42 * KS), mul(hy, 0.02 * KS)));
  const c0 = add(G0, add(mul(rt, -0.22 * KW), mul(up, -0.07)));
  const Q = (u, v) => add(c0, add(mul(rt, u), mul(up, v)));
  return { Q, up, rt, hx, keski: Q(KW / 2, KH / 2) };
}
const ranneKortille = (keski, ang, kulma) => { const g = korttiGeom([0, 0], ang, kulma); return [keski[0] - g.keski[0], keski[1] - g.keski[1]]; };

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

// ruumiin perusasennot
const KIRJ = { ...ISTUU, s1: 26, s2: 40, kaula: 46, paa: 54 };
const YLOS = { ...ISTUU, s1: 12, s2: 24, kaula: 24, paa: 4 };
const SEIS = { ...ASENNOT.seisoo, s1: 6, s2: 12, kaula: 20, paa: 30, olkaEteen: 0.12, istuinLaji: 'ei' };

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
  // kävely: x(t) taulukosta; nopeus portti x vakio, pysähtyy hiljaisuus_011:ssä; ylittää reunuksen keskellä hiljaisuus_013.alku:ssa
  const s3 = sOf(Z3), hw3 = 960 * (D - s3) / D, bw3 = REUNA * (D - s3) / D;
  V.edgeEnd = XC_B + hw3; V.xExit = V.edgeEnd + bw3 / 2;
  const a1 = V.dim48.alku, b1 = V.H11.alku, a2 = V.t030, b2 = V.tA078;
  const g1 = (t) => smooth(a1, a1 + 0.9, t) * (1 - smooth(b1 - 1.0, b1, t)) * (t < b1 ? 1 : 0);
  const g2 = (t) => smooth(a2, a2 + 1.0, t);
  const t0 = a1 - 0.5, dt = 0.01, N = Math.ceil((780 - t0) / dt) + 2, I1 = new Float32Array(N), I2 = new Float32Array(N);
  for (let i = 1; i < N; i++) { const tt = t0 + i * dt; I1[i] = I1[i - 1] + g1(tt) * dt; I2[i] = I2[i - 1] + g2(tt) * dt; }
  const idx = (t) => clamp((t - t0) / dt, 0, N - 1.001), at = (A_, t) => { const q = idx(t), i = Math.floor(q); return lerp(A_[i], A_[i + 1], q - i); };
  const v1 = (X_STOP - X0) / at(I1, b1 + 0.5), v2 = (V.xExit - X_STOP) / at(I2, b2);
  V.x = (t) => X0 + v1 * at(I1, t) + v2 * at(I2, t);
  V.nopeus = (t) => Math.abs(V.x(t + 0.04) - V.x(t - 0.04)) / 0.08 / ASKEL;      // askelta / s
  return V;
}

// ---- kamera ----
function kamera(t, S, V) {
  const e = (a, b) => smooth(a, b, t);
  const C0 = kamTaso(X0, G - 0.34 * HK, SIT_KAM.z, 0.5, 0.64);               // K20:n loppu: 1351 / 731 / 3.1
  const C1 = kamTaso(X0 + 1.1 * H, G - 3.3 * H, 4.4, 0.5, 0.5);              // kirjoituskuva: kasvot, kortti ja kädet
  const C2 = kamLuukku(3.1, 1.3, 4.6);                                       // luukku kortin kohdalla
  const C3b = { x: CX + D * (XC_B - CX), y: 610, zoom: Z3 };                  // reunuskuva: kiinteä, hän kävelee sen reunan yli
  const seuraa = kamTaso(V.x(t), G - 3.4 * H, ZF, 0.40, 0.56);               // seurantakuva: hahmo n. 42 % kuvan korkeudesta, tilaa eteen
  let k = C0;
  const mx = (b, f) => { k = { x: lerp(k.x, b.x, f), y: lerp(k.y, b.y, f), zoom: lz(k.zoom, b.zoom, f) }; };
  mx(C1, e(V.t025, V.fF.loppu));
  mx(C2, e(V.h5m, V.dim47.alku));
  mx(seuraa, e(V.t029, V.dim48.alku + 1.5));                                 // lähtö: kamera seuraa häntä (x = V.x(t), F = ma)
  mx(C3b, e(V.tB259, V.tA078));                                              // aksentti_B_259: hidas vetäytyminen, reuna tulee
  mx({ x: CX, y: CY, zoom: 1 }, e(V.tA078, V.H13.loppu));                    // aksentti_A_078: ylitys, vetäytyminen kokokuvaksi
  // hidas työntö kirjoittaessa (ei staattinen)
  const dolly = 1 + 0.04 * e(V.t026, V.t028) * (1 - e(V.h5m, V.dim47.alku));
  k = { ...k, zoom: k.zoom * dolly };
  return { x: k.x, y: k.y, zoom: k.zoom, kehys: e(V.tB259, V.tA078) };
}

// ---- hahmo ----
// palauttaa {a: asento, meta: kortin ja kynän paikat (pään mittoja, kuvatasossa)}
function pose(t, V, kamZ) {
  const e = (a, b) => smooth(a, b, t);
  const hen = 0.5 - 0.5 * Math.cos(2 * Math.PI * V.AT.tau(t) / 3.4);
  // ruumis: istuu -> kirjoittaa -> ylös miettimään -> kirjoittaa -> seisoo
  const gLean = e(V.t025, V.fF.loppu);
  const gUp = e(V.tP6, V.H9.alku) * (1 - e(V.t027, V.t027 + 0.9));
  const gStand = e(V.tSt0, V.tSt1);
  let a = sekoitaAsento(ISTUU, KIRJ, gLean);
  a = sekoitaAsento(a, YLOS, gUp);
  a = sekoitaAsento(a, SEIS, gStand);
  // nousu (1b) päätöksenä ja kävely
  const nousu = e(V.t029, V.cresc57.loppu) * (1 - e(V.dim48.alku, V.dim48.alku + 1.5));
  const x = V.x(t), liike = smooth(0.08, 0.7, V.nopeus(t));
  a = { ...a, nousu: 0.75 * nousu };
  if (liike > 0) {
    const w = { ...kavely((x - HAHMO.xPortaat) / (2 * ASKEL * KASK)), istuinLaji: 'ei', ikE: [0, 0, 0, 0], ikT: [0, 0, 0, 0], paino: 0.3 };
    a = sekoitaAsento(a, w, liike * 0.85);
  }
  // ---- kädet (IK-kohteet pään mittoina, hahmon origosta) ----
  const meta = { kortti: false, kynaA: 0, kuva: null };
  const kuva = { phi: V.phi.paikka(t) };
  // kortin paikat: istuen sylissä, rintataskulla, seisten luettavana, luukulla
  const ANG = 100, KUL = 80, SYLI = [1.55, 3.2];
  const wSyli = ranneKortille(SYLI, ANG, KUL), wLuku = ranneKortille([0.85, 4.95], ANG, KUL), wLuukku = ranneKortille([1.3, 4.6], ANG, KUL);
  const taskuE = [0.62, 3.05], taskuT = [0.7, 3.12];
  const nStand = e(V.tSt0, V.tSt1), nSlot = e(V.dim47.alku, V.tauko6.loppu);
  const irti = e(V.tLuukku, V.tLuukku + 0.35), paluu = e(V.tLuukku + 0.1, V.t029);
  // lähikäsi
  let Wn = [1.11, 2.585], wE = 0, kE = 3;
  {
    const eTaskuun = e(V.t025, V.t025 + 1.3), eSyliin = e(V.mC, V.fF.loppu);
    Wn = mix2(Wn, taskuE, eTaskuun); wE = eTaskuun;
    Wn = mix2(Wn, wSyli, eSyliin);
    Wn = mix2(Wn, wLuku, nStand);                        // nousu: kortti luettavaksi kasvojen eteen
    Wn = mix2(Wn, wLuukku, nSlot);                       // ojentaa luukulle
    wE = e(V.t025, V.t025 + 0.4) * (1 - paluu);
    kE = lerp(3, 2, e(V.mC - 0.2, V.mC + 0.2));
    meta.kortti = t >= V.mC && t < V.tLuukku;
  }
  let angE = lerp(190, ANG, e(V.mC - 0.6, V.mC + 0.4));
  // kynäkäsi: taskusta, kynä korttiin, kirjoitus, taskuun
  let Wt = [1.93, 2.22], wT = 0, kT = 3, tera = null;
  {
    const fTaskuun = e(V.t025 + 0.2, V.t025 + 1.5);
    Wt = mix2(Wt, taskuT, fTaskuun);
    const g = clamp(V.portti(t), 0, 1);
    const phi = V.phi.paikka(t) / 0.9, rivi = Math.floor(phi), f = phi - rivi;
    const rr = Math.min(rivi, 4);
    const uK = f < 0.88 ? 0.05 + 0.52 * (f / 0.88) : lerp(0.57, 0.05, smooth(0.88, 1.0, f));
    const vK = 0.37 - 0.07 * (rr + smooth(0.88, 1.0, f));
    const wig = f < 0.88 ? 1 : 0;
    const U = uK + wig * 0.022 * Math.sin(2 * Math.PI * 2.4 * f), Vv = vK + wig * 0.012 * Math.sin(2 * Math.PI * 3.3 * f);
    const geom = korttiGeom(Wn, angE, KUL), angT = 235;
    const kynaPois = mix2([0.55, -0.08], [0.45, -0.05], 0);   // kynä irti kortista: oikealle ja alas
    const nostoKynaa = 1 - g;                                   // kun kirjoitus ei ole sallittu, kynä nousee pois kortilta
    const tip0 = geom.Q(clamp(U, 0.03, 0.6), clamp(Vv, 0.04, 0.4));
    const tip = add(tip0, mul([0.55, -0.45], nostoKynaa));
    const hxT = dirA(angT);
    const Wkirj = add(tip, mul(hxT, -0.85));
    const fKorttiin = e(V.mC, V.fF.loppu + 0.2);
    Wt = mix2(Wt, Wkirj, fKorttiin);
    const fTaskuun2 = e(V.h5m + 0.1, V.h5m + 0.9);
    Wt = mix2(Wt, [0.7, 3.15], fTaskuun2);
    wT = e(V.t025 + 0.1, V.t025 + 0.6) * (1 - e(V.h5m + 0.9, V.h5m + 1.6));
    meta.kynaA = e(V.mC, V.mC + 0.2) * (1 - e(V.h5m + 0.75, V.h5m + 0.95));
    meta.kynaKarki = tip; meta.kynaG = g; meta.kynaOte = add(Wt, mul(hxT, 0.5)); meta.angT = angT;
    kuva.rivi = Math.min(phi, 4.999);
  }
  a.ikE = [Wn[0], Wn[1], angE, wE]; a.ikT = [Wt[0], Wt[1], 235, wT];
  a.kE = kE; a.kT = lerp(3, 2, e(V.mC - 0.2, V.mC + 0.2));
  a.kortti = meta.kortti ? 1 : 0; a.korttiKulma = KUL;
  { const pen = e(V.mC - 0.3, V.mC) * (1 - e(V.h5m + 0.9, V.h5m + 1.4)); a.zT = lerp(1, 9.6, pen); }
  a.zE = 9;
  meta.kuva = kuva;
  meta.korttiKeski = korttiGeom(Wn, angE, KUL).keski;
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
    // hengitys (K20:n tapa; hengitysaika pysähtyy hiljaisuuksissa)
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
  meta.puhallus = t - (V.t030 + 0.9);
  return { a, meta };
}

// kortin kuva (kirjoituspuoli): paperi ja lyijykynäviivat, jotka kasvavat kynän mukana; tekstiä ei näytetä
function korttiKuva(rivi) {
  return (cx, w, h) => {
    cx.fillStyle = '#F5F0E6'; cx.fillRect(0, 0, w, h);
    cx.strokeStyle = 'rgba(70,86,128,0.55)'; cx.lineWidth = Math.max(0.8, h * 0.03); cx.lineCap = 'round'; cx.lineJoin = 'round';
    for (let r = 0; r < 5; r++) {
      const p = clamp(rivi - r, 0, 1) / 1; if (p <= 0) continue;
      const pr = Math.min(1, p / 0.88), yv = 0.37 - 0.07 * r, y = (0.405 - yv) / 0.37 * h, u1 = 0.05 + 0.52 * pr;
      cx.beginPath();
      const n = 22;
      for (let i = 0; i <= n; i++) {
        const q = i / n * pr, u = 0.05 + 0.52 * q, xx = (u - 0.035) / 0.57 * w;
        const yy = y + h * 0.045 * Math.sin(i * 1.9 + r * 2.1) * (0.6 + 0.4 * Math.sin(i * 0.7 + r)) + h * 0.015 * Math.sin(i * 4.3);
        if (i) cx.lineTo(xx, yy); else cx.moveTo(xx, yy);
      }
      cx.stroke();
    }
  };
}

function hahmoTila(t, V, S) {
  const P = pose(t, V);
  const palavat = Object.values(V.AT.ikkunat(t)).reduce((s, v) => s + v.pala, 0) / 8;
  const x = V.x(t), taso = V.taso(t);
  const sammuu = 1;
  const Hm = {
    x, y: G, D, korkeus: HK, suunta: 1, asento: P.a, tuuli: -(0.3 + 0.6 * taso) * 0.5,
    varjo: true, varjoAlfa: 0.4, kontakti: 1,
    savyKohti: [-1.0, -0.45], savyValo: sek('#B4C8EE', '#FFC27A', 0.28 * (0.35 + 0.65 * palavat)), savyVarjo: '#2C3A6A',
    savy: 0.28, jako: 0.2, jakoX: 0.2, jakoY: 0, reunaVari: '#C9D8F0',
    korttiKuva: korttiKuva(P.meta.kuva.rivi),
  };
  return { Hm, meta: P.meta };
}

// hahmon piirto + höyry + kynä + kortti (tason D koordinaateissa)
function piirraHahmo(c, KK, Hm, meta, t, V) {
  const r = hahmo(c, Hm, KK);
  const px = (p) => [Hm.x + p[0] * H, Hm.y - p[1] * H];
  if (r) {
    hoyry(c, r.suu, V.hTau(t), 1, HK, 0.8, undefined, true);
    if (meta.puhallus > 0 && meta.puhallus < 2.6) hoyry(c, r.suu, meta.puhallus, 1, HK, 1.3, undefined, true);
  }
  if (meta.kynaA > 0.01 && meta.kynaKarki) {   // kynä: ote kädessä -> kärki kortilla
    const dd = dirA(meta.angT), L = 0.5 * H, [gx, gy] = px(meta.kynaOte), [tx, ty] = px(meta.kynaKarki), x1 = lerp(gx + dd[0] * 0.3 * H, tx, meta.kynaG), y1 = lerp(gy - dd[1] * 0.3 * H, ty, meta.kynaG), x0 = x1 - dd[0] * L, y0 = y1 + dd[1] * L;   // kärki ja pää kiinni kädessä (ote)   // lyijykynä: kämmenen mittainen
    c.save(); c.globalAlpha = meta.kynaA; c.lineCap = 'butt';
    c.strokeStyle = '#B07A3E'; c.lineWidth = 0.05 * H + 0.6; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1 - (x1 - x0) * 0.1, y1 - (y1 - y0) * 0.1); c.stroke();
    c.strokeStyle = '#2B2F3C'; c.lineWidth = 0.05 * H + 0.6; c.beginPath(); c.moveTo(x1 - (x1 - x0) * 0.1, y1 - (y1 - y0) * 0.1); c.lineTo(x1, y1); c.stroke();
    c.restore();
  }
  // kortti liukuu luukkuun (aksentti_B_256 .. +0.45 s): jatkaa eteen, pienenee ja häipyy
  const u = (t - V.tLuukku) / 0.45;
  if (u > 0 && u < 1 && meta.korttiKeski) {
    const [kx, ky] = px(meta.korttiKeski), s = 1 - 0.55 * u, w = KW * H * s, h = KH * H * s, dx = 0.3 * H * u;
    c.save(); c.globalAlpha = 1 - u * u;
    c.fillStyle = '#F5F0E6'; c.fillRect(kx + dx - w / 2, ky - h / 2, w, h);
    c.strokeStyle = 'rgba(70,86,128,0.55)'; c.lineWidth = 1; c.beginPath(); for (let i = 0; i < 4; i++) { c.moveTo(kx + dx - w * 0.4, ky - h * 0.3 + i * h * 0.2); c.lineTo(kx + dx + w * 0.4, ky - h * 0.3 + i * h * 0.2); } c.stroke();
    c.restore();
  }
}

function piirra(K, t, S, V) {
  const kam = kamera(t, S, V);
  // valo = K20:n loppu (kuu vasemmalta)
  K.valo.vari = '#C9D8F0'; K.valo.kohti = [-0.85, -0.35]; K.valo.heitto = [0.5, 0.1]; K.valo.reuna = 0.5;
  const ikk = V.AT.ikkunat(t);
  const lapsi = { nakyy: smooth(V.cresc58.alku, V.cresc58.alku + 1.0, t), kasi: smooth(V.tB258, V.tB258 + 0.8, t) * (0.9 + 0.1 * Math.sin(V.lepatus.paikka(t) * 3)) };
  const luukku = t > V.tLuukku ? Math.exp(-(t - V.tLuukku) / 0.25) * Math.abs(Math.cos((t - V.tLuukku) * 14)) : 0;
  const { Hm, meta } = hahmoTila(t, V, S);
  const x = Hm.x;
  const s = 1 - 1 / kam.zoom, edge = CX + ((1920 - CX) * (D - s) + (kam.x - CX)) / D;     // kuvan oikea reuna hahmotasolla
  const bw = REUNA * (D - s) / D;
  const T = {
    ikkunat: ikk, liekki: V.lepatus.paikka(t), lapsi, luukku,
    lippu: { tuuli: 0.3 + 0.4 * V.taso(t), vaihe: V.vaihe.paikka(t) * 1.6, isku: 0 },
    savu: V.vaihe.paikka(t) * 0.5, tuuli: 0.4 + 0.4 * V.taso(t),
    jaljet: [{ x0: 280, x1: 1330 }, { x0: X0 + 12, x1: Math.max(1619, x - 15) }],
    hoyry: null,
  };
  const haive = smooth(V.tA078, V.H13.alku, t);                            // häipyy pimeään: aksentti_A_078 .. hiljaisuus_013.alku
  const ulkona = x > edge - HK * 0.3 && kam.kehys > 0.05;                  // reunan yli: piirretään leikkeen ulkopuolelle
  piirraKatu(K, t, T);
  // lumisade: sama kuin K20:ssä (kaksi kevyttä kerrosta)
  const lv = valaise(PALETTI.lumiValo, T), lt = { t: V.lumiAika.paikka(t), tuuli: 0.3 + 0.8 * V.taso(t) };
  K.taso(1.4, (c) => K.lumi(c, { t: lt.t, n: 70, siemen: 3, tuuli: lt.tuuli, nopeus: 22, koko: 1.6, x0: -400, x1: 2400, y0: -100, y1: 1100, vari: lv }));
  K.taso(0.85, (c) => K.lumi(c, { t: lt.t, n: 30, siemen: 9, tuuli: lt.tuuli, nopeus: 34, koko: 1.3, x0: -400, x1: 2400, y0: -100, y1: 1150, vari: lv }));
  if (!ulkona) K.taso(D, (c, KK) => piirraHahmo(c, KK, Hm, meta, t, V));
  if (ulkona || x > edge - bw * 3) yliReunan(K, kam.kehys, (c) => {
    // c = kuvan (näkymän) koordinaatit reunuksen kehyksessä; piirrä hahmotason koordinaateissa
    const taso = (Dd, f) => { const d = Dd - s, k = Dd / d; c.save(); c.translate(CX - (CX * Dd + (kam.x - CX)) / d, CY - (CY * Dd + (kam.y - CY)) / d); c.scale(k, k); f(); c.restore(); };
    taso(0.93, () => piirraJaljet(c, [{ x0: edge, x1: Math.min(x - 15, edge + bw - 4) }], {}));
    if (ulkona && haive < 0.995) taso(D, () => { c.save(); c.globalAlpha = (1 - haive) * (1 - haive); piirraHahmo(c, K, { ...Hm, varjoAlfa: 0.25 }, meta, t, V); c.restore(); });
    taso(0.93, () => { c.save(); c.globalAlpha = 0.4; piirraJaljet(c, [{ x0: edge + bw - 4, x1: Math.min(x - 15, edge + bw + 220) }], {}); c.restore(); });
  });
}

const kortti = teeKortti({
  id: 'k21', otsikko: 'Itsenäisyyspäivä', paletti: { tausta: '#0B1022' },
  valo: VALO, horisontti: HOR, vesiraja: VR,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
