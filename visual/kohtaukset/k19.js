// k19 "Revontulet" (versio 3, vedos 6: docs/kasikirjoitus.md 9.3-9.4) – osan huippu. Sama katu kuin K18, ei reunusta. Jatkuu täsmälleen K18:n lopusta: hän istuu kortin talon
// ylimmällä portaalla (x 1385, suunta +1, kämmenet kasvoilla), kamera lähikuvassa (z 4.9). Säästetty punainen #BA2B28 on VALOA ja ilmestyy
// ensimmäistä kertaa koko videossa tässä: subito_f_024 (= aksentti_A_053) repäisee rintaman alhaalta taivaan yli.
// HÄN HALUAA huutaa taivaalle · TEKEE: kädet polville, pää nousee punaiseen taivaaseen, nousee portaalta hitaasti (>= 1,5 s), kaksi raskasta askelta kadulle (yksi per isku),
//   pysähtyy PYSTYYN leveään asentoon (nyrkit kyljillä, kasvot ylös), huutaa osan huipussa (lähikuva), huudon jälkeen 2-3 askelta keskelle katua ja jää seisomaan ·
// ESTE: musertava väsymys (K18:n romahdus) ja se, ettei kukaan vastaa (pimeä ikkuna, kynttilät naapureissa) · TUNNE: järkytys -> raivo -> uhma.
// Ei lumen heittoa, ei nyrkkiä aitaan, ei kumaraa leveää asentoa. Kääntymistä ei ole: hän katsoo koko ajan oikealle (ei peilausta). Kaikki koodilla.
// VALO (13b): (1) revontulet = laaja hajavalo taivaalta, edestä-ylhäältä (punainen); hajavalo, joten vain pehmeä kontaktivarjo jaloissa, ei
// teräviä heittovarjoja; lumi/katot/seinät punertuvat, vastavalossa hahmon selkäpuoli on tumma; (2) kuu ennen rintamaa (vasemmalta ylhäältä);
// (3) kynttiläikkunat (oikealla) lämmin kajo lumella. Ei hehkua ilman lähdettä; rintaman valonauha on rintaman oma valo.
// Käyttö: visual/index.html?kohtaus=k19
//
// OSAN HUIPPU (valinta): annotations/tapahtumat_kullervo1.json `huiput` K19:n sisällä: 677.9 s (taso 0.996, korostus 0.981), 685.5 (0.973), 701.07 (0.989); orkesteri_aanekkyys
// saavuttaa 1.0 kohdissa 676.5, 678.0 ja 701.0 ja pysyy korkeimmillaan tasanne_ff_011:ssä (675.25-684.5, 3 s keskiarvo 0.985, enemmän kuin ff_013 0.980) -> huuto 677.9 -> 684.5.
//
// ANKKURITAULUKKO (CLAUDE.md 1; kuvan tapahtuma | cue / kanava | aikavakio)
//   -- KERROS 1 PULSSI JA RYTMI --
//   punainen rintama alhaalta taivaan yli + valonauha     | subito_f_024 (= aksentti_A_053) .. aksentti_A_054 | 1-(1-u)^3 (inertia)
//   kädet kasvoilta polville                               | subito_f_024 +0.05 .. +1.3 s                  | smoothstep
//   pää nousee taivaalle                                   | subito_f_024 +0.3 .. +1.3 s                   | smoothstep
//   nousu portaalta (nojaus, pystyyn; >= 1,5 s)            | subito_f_024 +1.2 .. aksentti_A_054            | smoothstep, hitain liike
//   kaksi raskasta askelta kadulle (jalat eivät liu'u)     | nosto aksentti_A_054, jalka maahan _055 ja _056 | smoothstep per askel, matka = 2 x ASKEL
//   leveä pysty asento, nyrkit kyljillä (UHMA)             | aksentti_A_056 .. +0.9 s                      | smoothstep
//   pää nousee ja ilme kiristyy ennen jokaista huippua     | `huiput` (677.9, 685.5, 701.07) -0.8 .. -0.5 s | smoothstep
//   sisäänhengitys + lataus                                | aksentti_A_056 +0.5 .. huippu -0.1; lataus huippu -0.9 .. -0.1 | smoothstep
//   HUUTO (huuto-ilmeparametri), höyry suusta              | suu auki huippu -0.3 .. huippu (677.9); kestää tasanne_ff_011:n loppuun (684.5) | smoothstep; höyryn puhallus alkaa suun auetessa (hengitysaika siirretty sileästi)
//   nyrkkien värinä                                        | tremolo_ehdokas_012 / _013 (S.voima-vaihe)   | massa 0.2 kitka 1
//   2-3 raskasta askelta keskelle katua                    | aksentti_A_066 +0.2 .. aksentti_A_067          | smoothstep, kävely keho.js
//   pysähtyy pystyyn, HUOHOTUS: rinta/hartiat nousevat sisään, vartalo eteen ulos, höyry uloshengityksen alussa | aksentti_A_067 .. kooda_c; tahti 0.46 -> 0.23 jaksoa/s dim_aalto_044:n mukana, syvyys x(0.85..1.15) orkesteri_aanekkyys, amplitudi 0 kooda_c:ssä | S.voima massa 1.2 kitka 1
//   kamera seuraa askelia (hahmo kuvassa 30 % -> 42 %)      | aksentti_A_066 .. aksentti_A_067             | smoothstep, zoom 2.4
//   kamera työntyy hitaasti lähemmäs (zoom 2.4 -> 2.75, hahmo 44 % -> 52 % kuvan korkeudesta, jalat 93 %) | aksentti_A_067 .. aksentti_A_070 | smoothstep, zoom logaritmisesti; K20 alkaa tästä
//   nyrkit aukeavat hitaasti (kE/kT 1 -> 2.3)               | dim_aalto_044                                | smoothstep
//   paino siirtyy jalalta toiselle                          | aksentti_A_067 +0.4 .. A_068, A_068 +0.2 .. A_069 | smoothstep
//   pää laskee ikkunoihin, sitten käsiin                    | A_066 +0.6 .. A_068 +0.6; A_068 +0.6 .. A_070 | smoothstep
//   -- KERROS 2 MELODIA --
//   katse taivaalle / ikkunoihin                           | subito_f_024 +0.3 (pää ylös), huiput, aksentti_A_066 .. 068 | 1.0-1.8 s
//   -- KERROS 3 BASSO / MAA --
//   tuuli, lumisade, lippu                                 | orkesteri_aanekkyys S.voima / S.pehmea        | massa 1.5 kitka 1 / 0.2–1.2 s
//   (tasanne_ff_011/012/013, cresc_aalto_053/054, dim_aalto_043/044, dim_kaari_004: tuulen ja lumen voimakkuus tästä kanavasta)
//   liekkien lepatus                                       | orkesteri_aanekkyys (S.voima)                | massa 0.5
//   -- KERROS 4 SOITIN: jouset = verho, lumi, tuuli, lippu; (tutti: hän ja maa törmäävät) --
//   revontulinauhat (4 kaarevaa S-nauhaa) aaltoilevat: laajuus + nopeus | S.pehmea('jouset_arco', 0.5, 2.0) -> S.voima massa 2 kitka 1.2 (vaihe) | nousu 0.5 s, lasku 2 s
//   -- KERROS 5 ISKUT, joka iskulla eri vastaanottaja (VASTAANOTTAJAT alla, järjestyksessä aksentti_A_054 … 070):
//     (laskos = yksi revontulinauha kirkastuu: pehmeä nousu 0.05 s, hidas lasku 0.7 s; nauhat 0 = etumainen .. 3 = takimmainen)
//     054 nauha 3 (takimmainen) | 055 lumi T4:n katolta | 056 lippu paukahtaa suoraksi | 057 nauha 2 | 058 nauha 1 | 059 nauha 0 (etumainen)
//     060 lumi T3:n katolta | 061 lippu paukahtaa uudelleen | 062 nauha 3 | 063 hänen tukkansa | 064 hänen takkinsa helma | 065 nauha 2
//     066 postiluukun läppä | 067 liekit painuvat W5 | 068 liekit painuvat W6 | 069 lumi T5:n katolta | 070 liekit painuvat W7
//   -- KAMERA (siirtää, ei pyöri) --
//   lähikuva (K18:n loppu) vetäytyy leveäksi                | subito_f_024 +0.35 .. aksentti_A_055          | smoothstep, zoom logaritmisesti
//   työntö askeleista kohti kasvoja                        | aksentti_A_055 .. huippu (677.9)              | smoothstep
//   kova leikkaus lähikuvaan kasvoista (huuto)              | huippu 677.9 .. aksentti_A_060 -0.15           | hidas työntö
//   leikkaus leveään kuvaan (katto T3, lippu, verhot)       | aksentti_A_060 -0.15 .. tasanne_ff_012         | hidas ajelehtiminen
//   kova leikkaus matalaan kuvaan, työntö kasvoihin         | tasanne_ff_012.alku .. aksentti_A_064          | smoothstep
//   puolikuva: ovi, hän, ikkunat W5–W7, T5:n katto         | aksentti_A_064 .. kooda_c                    | smoothstep
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT, TOIMINNOT, kavely, sekoitaAsento, luuranko, kulmaA } from '../keho.js';
import { ILMEET, sekoita as sekoitaIlme } from '../hahmo.js';
import { piirraKatu, aikataulu, HAHMO, HOR, VR, yS, LASKOKSET, sek, ASKEL } from './katu.js';

// huipun uhma-asento: haara, vartalo taakse, kasvot ylös, käsivarret irti vartalosta, nyrkit (K20 jatkaa tästä)
export const UHMA = { ...ASENNOT.leveasti, lx: 0, ly: 3.95, s1: -3, s2: -6, kaula: -9, paa: -26, olkaEteen: -0.1, olat: 0.1, ilme: 'uhma',
  vE: [-32, 24, 0], vT: [-26, 28, 0], kE: 1, kT: 1, jE: [1.05, 0.28, 0], jT: [-1.0, 0.28, 0] };

const D = HAHMO.D, HK = HAHMO.korkeus, G = yS(D), H = HK / 7.5;
const X_ISTUIN = 1385;                                   // K18:n loppu: origo
const REACH = 2.2;                                       // nyrkin kantama pään mittoina (isku)
const KATTO = { T3: [720, 1030], T4: [1100, 1440], T5: [1510, 1870] };
const VALO = { kohti: [-0.85, -0.35], vari: '#C9D8F0', varjo: '#2A3560', heitto: [0.5, 0.1], reuna: 0.5, savy: 0.3 };
const CAM6 = { z: 2.4, x: 1625, y: 653 };               // iskun kuva (kamera kiinteä, jotta nyrkki osuu aitaan kuvassa)
// loppukamera (A_067 .. A_070 työntö): hahmo kuvan 42 %:ssa, jalat 93 %:ssa, hahmo n. 52 % kuvan korkeudesta; K20 alkaa täsmälleen tästä
export const KAM_LOPPU = { z: 2.75, fx: 0.42, fy: 0.93 };
const AITA_X = 1480;                                     // aita T4:n ja T5:n välissä (syvyys 1.01)
const DB = 0.26, XB = 900, YB = yS(DB), HB = HK * D / DB;   // huipun lähihahmo (matala kuva): syvyys DB, taivas näkyy hänen takanaan
const heroPB = (x, y) => [960 + (x - 960) * DB, 540 + (y - 540) * DB];
const heroP = (x, y) => [960 + (x - 960) * D, 540 + (y - 540) * D];
const sx = (Dd, X, cam) => { const s = 1 - 1 / cam.z; return 960 + (Dd * (X - 960) - (cam.x - 960)) / (Dd - s); };

// hahmon X, jolla nyrkki osuu aitaan kuvassa (iskun kamera CAM6): ratkaisu projektion käänteiskaavasta
const XP = (() => { const s = 1 - 1 / CAM6.z, sxF = sx(1.01, AITA_X, CAM6); return 960 + ((sxF - 960) * (D - s) + (CAM6.x - 960)) / D - REACH * H; })();

const ISKUT = [   // [cue, laji, avain]
  ['aksentti_A_054', 'laskos', 10], ['aksentti_A_055', 'katto', 'T4'], ['aksentti_A_056', 'lippu'], ['aksentti_A_057', 'laskos', 7],
  ['aksentti_A_058', 'laskos', 4], ['aksentti_A_059', 'laskos', 1], ['aksentti_A_060', 'katto', 'T3'], ['aksentti_A_061', 'lippu'],
  ['aksentti_A_062', 'laskos', 9], ['aksentti_A_063', 'tukka'], ['aksentti_A_064', 'takki'], ['aksentti_A_065', 'laskos', 6],
  ['aksentti_A_066', 'luukku'], ['aksentti_A_067', 'liekit', 'W5'], ['aksentti_A_068', 'liekit', 'W6'], ['aksentti_A_069', 'katto', 'T5'],
  ['aksentti_A_070', 'liekit', 'W7'],
];

function valmistele(S) {
  const c = (id) => S.cue(id), ta = (id) => { const q = c(id); return q.t ?? q.alku; };
  const AT = aikataulu(S);
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const V = { AT, A, tA: ta('subito_f_024'), acc: c('accelerando_011'), ff12: c('tasanne_ff_012'), ff13: c('tasanne_ff_013'), dim: c('dim_aalto_044'), tLoppu: S.aikaAnkkurista('kooda_c') };
  V.iskut = ISKUT.map(([id, laji, k]) => ({ t: ta(id), laji, k, voima: c(id).voima01 ?? c(id).voima ?? 0.6 }));
  V.tI = {}; for (const [id] of ISKUT) V.tI[id.slice(-3)] = ta(id);
  V.vaihe = S.voima((t) => 0.2 + A(t), { massa: 1.5, kitka: 1 });
  V.lepatus = S.voima((t) => 0.6 + 2 * A(t), { massa: 0.5, kitka: 1 });
  V.taso = S.pehmea('orkesteri_aanekkyys', 0.2, 1.2);
  V.jou = S.pehmea('jouset_arco', 0.5, 2.0);                                   // revontulinauhojen aaltoilun laajuus (jouset = maa/taivas)
  V.jouVaihe = S.voima((t) => 0.12 + 0.5 * V.jou(t), { massa: 2, kitka: 1.2 });   // aallon vaihe: nopeus = jouset inertialla
  V.lumiTuuli = S.voima((t) => 0.6 + 1.2 * A(t), { massa: 1.5, kitka: 1 });   // lumen sivumatka = tuulen integraali (ei tuuli * t: se heitti hiutaleet edestakaisin)
  // tremolo-ikkunat (nyrkkien värinä)
  V.trem = S.cuet('tremolo_ehdokas').filter((q) => q.t > V.tA && q.t < V.tLoppu).map((q) => ({ a: q.t, b: q.loppu ?? q.t + (q.kesto || 3) }));
  const trEnv = (t) => Math.max(0, ...V.trem.map((q) => smooth(q.a, q.a + 0.6, t) * (1 - smooth(q.b - 0.7, q.b, t))));
  V.trEnv = trEnv;
  V.trFaasi = S.voima((t) => trEnv(t) * (1 + 3 * A(t)), { massa: 0.2, kitka: 1 });
  // huohotus pysähtymisen jälkeen: oma hengitysvaihe (jaksoa/s), tihenee iskun jälkeen ja hidastuu dim_aalto_044:n ja kanavan mukana; F = ma
  V.hSw = V.tI['067'];
  V.hVoima = S.voima((t) => { const pd = smooth(V.dim.t, V.dim.loppu, t); return lerp(1 / 3.4, 0.46 * lerp(1, 0.5, pd) * (0.85 + 0.3 * clamp(A(t), 0, 1)), smooth(V.hSw, V.hSw + 1.5, t)); }, { massa: 1.2, kitka: 1 });
  // osan huippu: suurin `huiput`-lista (tapahtumat_kullervo1.json) kohdan K19 sisällä; sen kohdalla huuto, suu auki 0,3 s ennen (S.ennakoi-tyyli)
  V.ff11 = c('tasanne_ff_011');
  const hk = (S.ev.huiput || []).filter((h) => h.t > V.tA && h.t < V.tLoppu && h.taso > 0.95);
  V.huiput = hk.map((h) => h.t);                                   // suuret huiput: pää nousee ja ilme kiristyy 0,5-0,8 s ennen kutakin
  V.tPk = hk.reduce((m, h) => (h.taso > m.taso ? h : m), hk[0]).t;   // 677.9 s: taso 0.996, korostus 0.981, orkesteri_aanekkyys 1.0 (tasanne_ff_011:n sisällä)
  V.tE = V.ff11.loppu;                                              // huuto kestää tasanteen (tasanne_ff_011) loppuun
  V.tens = (t) => Math.max(0, ...V.huiput.map((tp) => smooth(tp - 0.8, tp - 0.5, t) * (1 - smooth(tp, tp + 0.8, t))));
  // hengitysaika siirretään sileästi niin, että höyryn puhallus alkaa täsmälleen suun auetessa (tPk - 0.3)
  { const pm = V.AT.tau(V.tPk - 0.3) % 3.4; const D0 = pm <= 1.7 ? -pm : 3.4 - pm; V.tauK = (t) => V.AT.tau(t) + D0 * smooth(V.tA + 0.5, V.tPk - 0.8, t); }
  V.hPh = (t) => (t < V.hSw ? V.tauK(t) / 3.4 : V.tauK(V.hSw) / 3.4 + V.hVoima.paikka(t) - V.hVoima.paikka(V.hSw));   // vaihe 1.0 = täysi keuhko, uloshengitys alkaa (höyry)
  V.hTau = (t) => V.hPh(t) * 3.4;
  // rintaman eteneminen (0..1): hidastuva
  V.etu = (t) => { const u = clamp((t - V.tA) / (V.tI['054'] - V.tA), 0, 1); return t < V.tA ? 0 : 1 - (1 - u) ** 3; };
  // nousun osuudet accelerando_011:stä
  const d = V.acc.loppu - V.acc.t; V.fa = (f) => V.acc.t + f * d;
  // askeleet kadulle
  // kaksi raskasta askelta portaalta: nosto aksentti_A_054:ssä, jalka maahan _055:ssä ja _056:ssa (askelpituus = ASKEL, jalat eivät liu'u)
  V.tS = [V.tI['054'], V.tI['055'], V.tI['056']];
  V.cyc1 = (t) => 0.5 * smooth(V.tS[0], V.tS[1], t) + 0.5 * smooth(V.tS[1], V.tS[2], t);   // syklit 0..1 (kontaktit 0, 0.5, 1)
  V.X1 = X_ISTUIN + 2 * ASKEL;                                      // seisomapaikka ennen huutoa
  V.tW2a = V.tI['066'] + 0.2; V.tW2b = V.tI['067']; V.matka2 = (XP + 2.4 * ASKEL) - V.X1;   // 2-3 raskasta askelta keskelle katua huudon jälkeen (K20:n X_ALKU = XP + 2.4 x ASKEL, ennallaan)
  V.xH = (t) => V.X1 + (V.cyc1(t) - 1) * 2 * ASKEL + V.matka2 * smooth(V.tW2a, V.tW2b, t);
  V.tCutB = V.tI['060'] - 0.15;                                     // lähikuva (huuto) -> leveä kuva, jossa katto T3 / lippu näkyvät
  V.nopeus = (t) => (V.xH(t + 0.04) - V.xH(t - 0.04)) / 0.08 / ASKEL;   // askelta / s
  V.hu = (t) => smooth(V.tPk - 0.3, V.tPk, t) * (1 - smooth(V.tE - 0.9, V.tE, t));   // suu täysin auki täsmälleen osan huipussa, huuto tasanteen loppuun
  return V;
}

// ---------------- iskut vastaanottajille ----------------
const pulssi = (u, lasku = 0.7) => (u < 0 ? 0 : (1 - Math.exp(-u / 0.05)) * Math.exp(-u / lasku));
function vastaanotot(t, V) {
  const o = { laskos: {}, kattoU: {}, liekit: {}, lippu: 0, tukka: 0, takki: 0, luukku: 0 };
  for (const q of V.iskut) {
    const u = t - q.t, p = pulssi(u) * (0.6 + 0.4 * q.voima);
    if (q.laji === 'laskos') o.laskos[q.k] = Math.max(o.laskos[q.k] || 0, p);
    else if (q.laji === 'katto') o.kattoU[q.k] = u;
    else if (q.laji === 'liekit') o.liekit[q.k] = Math.max(o.liekit[q.k] || 0, pulssi(u, 0.9));
    else o[q.laji] = Math.max(o[q.laji], q.laji === 'luukku' ? pulssi(u, 0.5) : p);
  }
  return o;
}

// ---------------- asennot ----------------
const jalka = (x) => [x, 0.28, 0];
// Istuva alkuasento = K20:n/K21:n ISTUU (sama rakenne kuin k20.js: kädet polvilla rigin kadetPolvilla-toiminnolla, takamus portaalla, selkä lähes pysty ja hieman kumara,
// pää alas). Kopio k20.js:n määrittelystä (k20 tuo tämän tiedoston, joten sitä ei voi tuoda tähän); k18.js päättyy samaan asentoon.
const ISTUU0 = { ...ASENNOT.esine, esine: 0, istuinLaji: 'ei', ilme: 'tyhja', s1: 16, s2: 27, kaula: 34, paa: 40, vE: [22, 60, 4], vT: [26, 58, 0], zE: 9, kE: 3, kT: 3, ikE: [0, 0, 0, 0], ikT: [0, 0, 0, 0] };
const ISTUU_KASI = TOIMINNOT.kadetPolvilla(1, { pohja: { ...ISTUU0, s1: ISTUU0.s1 - 14, s2: ISTUU0.s2 - 16, kaula: ISTUU0.kaula - 8 } });
const kLo = (x) => ((x % 360) + 540) % 360 - 180;
const fkKulmat = (kk) => { const a1 = kulmaA([kk.E[0] - kk.S[0], kk.E[1] - kk.S[1]]), a2 = kulmaA([kk.W[0] - kk.E[0], kk.W[1] - kk.E[1]]); return [a1, Math.max(0, kLo(a2 - a1)), kLo(kulmaA(kk.hx) - a2)]; };
const KL_ISTUU = luuranko(ISTUU_KASI);
export const ISTUU = { ...ISTUU0, vE: fkKulmat(KL_ISTUU.kE), vT: fkKulmat(KL_ISTUU.kT), kE: ISTUU_KASI.kE, kT: ISTUU_KASI.kT, kPeiliE: ISTUU_KASI.kPeiliE, kPeiliT: ISTUU_KASI.kPeiliT, zT: ISTUU_KASI.zT };
const KNEES = { ...ISTUU, s1: 9, s2: 12, kaula: 6, paa: -24, olat: 0.2, kE: 1, kT: 1 };                          // pää ylös taivaalle
const LEAN = { ...KNEES, lx: 0.2, ly: 2.2, s1: 44, s2: 26, kaula: 8, paa: -14, ikE: [1.9, 2.5, 85, 1], ikT: [1.65, 2.55, 80, 1], jE: jalka(0.85), jT: jalka(0.4) };
const STAND = { ...ASENNOT.seisoo, istuinLaji: 'ei', lx: -0.1, ly: 4.05, s1: -7, s2: -3, kaula: -4, paa: -26, olat: 0.2, olkaEteen: -0.04,
  vE: [-14, 22, 2], vT: [10, 26, 0], kE: 1, kT: 1, ikE: [0, 0, 0, 0], ikT: [0, 0, 0, 0], jE: jalka(0.5), jT: jalka(-0.15), selin: 0, kaanto: 0.6 };

const E = {
  alku: sekoitaIlme(ILMEET.suru, ILMEET.uupumus, 0.7),
  sokki: { ...ILMEET.ihmetys, luomiAukko: 1, suuAukko: 0.2, kulmaSisa: 0.9, kulmaUlko: 0.8 },
  paatos: ILMEET.paatos, uhma: ILMEET.uhma, raivo: ILMEET.raivo,
  tyhja: sekoitaIlme(ILMEET.uhma, ILMEET.tyhja, 0.45),
};

function asento(t, V, R, S) {
  const tI = V.tI, tA = V.tA;
  // nousu portaalta (augmentoitu teema): pää taivaalle -> eteenpäin nojaus -> pystyyn; nousu alkaa tA + 1.2 ja päättyy aksentti_A_054:ään (>= 1,5 s)
  const pUp = smooth(tA + 0.3, tA + 1.3, t), pLean = smooth(tA + 1.2, tA + 2.1, t), pP2 = smooth(tA + 1.9, tI['054'], t);
  let a = sekoitaAsento(ISTUU, KNEES, pUp);
  a = sekoitaAsento(a, LEAN, pLean);
  a = sekoitaAsento(a, STAND, pP2);
  // leveä asento (UHMA): pysähdyttyä (jalka maahan aksentti_A_056:ssä) jalat leveäksi, nyrkit kyljille
  const pW = smooth(V.tS[2], V.tS[2] + 0.9, t);
  if (pW > 0) {
    a = sekoitaAsento(a, { ...UHMA, istuinLaji: 'ei', ikE: [0, 0, 0, 0], ikT: [0, 0, 0, 0] }, pW);
    a = TOIMINNOT.nyrkit(pW, { pohja: a, korkeus: 0 });   // nyrkit alhaalla vartalon vieressä (korkeus 0)
  }
  // askeleet: vakiokävely (jalat eivät liu'u: syklivaihe = matka / (2 x ASKEL)); 1) portaalta 2 askelta, 2) huudon jälkeen keskelle katua
  const ikk = (u) => smooth(0, 0.12, u) * (1 - smooth(0.88, 1, u));
  const c1 = V.cyc1(t), l1 = smooth(0, 0.12, c1) * (1 - pW);
  if (l1 > 0) {
    const w = { ...kavely(c1), kE: 1, kT: 1, istuinLaji: 'ei', paa: a.paa, kaula: a.kaula, ikE: [0, 0, 0, 0], ikT: [0, 0, 0, 0] };
    a = sekoitaAsento(a, w, l1);
  }
  const l2 = ikk(smooth(V.tW2a, V.tW2b, t)), cyc2 = (V.xH(t) - V.X1) / (2 * ASKEL);
  if (l2 > 0) {
    const w = { ...kavely(cyc2), kE: 1, kT: 1, istuinLaji: 'ei', paa: a.paa, kaula: a.kaula, ikE: [0, 0, 0, 0], ikT: [0, 0, 0, 0] };
    a = sekoitaAsento(a, w, l2);
  }
  // huuto: sisäänhengitys (rinta ylös, hartiat alas), lataus ennen huippua: vartalo kaareutuu taakse, laukeaa huipussa; pää nousee ja ilme kiristyy ennen jokaista huippua
  const inh = smooth(V.tS[2] + 0.5, V.tPk - 0.1, t) * (1 - smooth(V.tE, V.tE + 1.5, t));
  const lat = smooth(V.tPk - 0.9, V.tPk - 0.1, t) * (1 - smooth(V.tPk, V.tPk + 0.7, t));
  a.paa -= 4 * lat + 7 * V.tens(t); a.s2 -= 3 * lat; a.s1 -= 2 * lat;
  a.paa -= 6 * inh; a.s2 -= 4 * inh; a.olat = (a.olat ?? 0) + 0.35 * inh; a.vE = [a.vE[0] - 3 * inh, a.vE[1] + 8 * inh, a.vE[2]]; a.vT = [a.vT[0] - 3 * inh, a.vT[1] + 8 * inh, a.vT[2]];   // nyrkit pysyvät alhaalla
  const t65 = tI['065'];
  // iskun jälkeen: paino siirtyy jalalta toiselle (A_066 -> A_067 taakse, A_068 -> A_069 eteen), ei hyppyjä
  const sw = smooth(tI['067'] + 0.4, tI['068'], t) - smooth(tI['068'] + 0.2, tI['069'], t) * 0.8;
  a.lx = (a.lx ?? 0) - 0.35 * sw; a.ly = (a.ly ?? 4) - 0.12 * sw;
  const pU = smooth(V.tW2b - 0.8, V.tW2b + 0.6, t);   // pysähdyttyä pystyyn: ei takakenoa
  a.s1 = lerp(a.s1, 2, pU); a.s2 = lerp(a.s2, 2, pU); a.kaula = lerp(a.kaula, 0, pU); a.ly = lerp(a.ly ?? 4, 3.75, pU); a.lx = lerp(a.lx ?? 0, 0, pU * 0.7);
  a.jE = [lerp(a.jE[0], 0.8, pU), a.jE[1], a.jE[2]]; a.jT = [lerp(a.jT[0], -0.75, pU), a.jT[1], a.jT[2]];
  // nyrkit aukeavat hitaasti dim_aalto_044:n mukana (K20 avaa lopun)
  const auki = smooth(V.dim.t + 0.6, V.dim.loppu, t) * smooth(tI['065'] + 0.8, tI['066'] + 0.6, t);
  a.kE = lerp(a.kE, 2.3, auki); a.kT = lerp(a.kT, 2.3, auki);
  // pää laskee taivaalta ikkunoihin (A_066 .. A_068), nyrkit pysyvät kiinni
  const lask = smooth(tI['066'] + 0.6, tI['068'] + 0.6, t);
  a.paa = lerp(a.paa, -6, lask); a.kaula = lerp(a.kaula, 4, lask); a.s2 += 4 * lask;
  const lask2 = smooth(tI['068'] + 0.6, tI['070'], t);   // katse painuu kohti käsiä (K20 jatkaa)
  a.paa = lerp(a.paa, 8, lask2); a.kaula = lerp(a.kaula, 8, lask2);
  // nyrkkien värinä (tremolo)
  const tr = V.trEnv(t), ph = V.trFaasi.paikka(t);
  if (tr > 0) { a.vE = [a.vE[0] + 3.2 * tr * Math.sin(ph * 9), a.vE[1] + 4 * tr * Math.sin(ph * 7.3 + 1), a.vE[2]]; a.vT = [a.vT[0] - 3.2 * tr * Math.sin(ph * 8.1), a.vT[1] + 4 * tr * Math.sin(ph * 6.7), a.vT[2]]; }
  // hengitys (hengitysaika), raskas isku jälkeen
  const hen = 0.5 - 0.5 * Math.cos(2 * Math.PI * V.tauK(t) / 3.4), raskas = lerp(1, 1.9, smooth(t65, t65 + 1.5, t));
  const pys = smooth(V.tW2b - 0.5, V.tW2b + 1, t), vanha = 1 - pys;
  a.s2 += 2.2 * hen * raskas * smooth(V.tA + 1, V.tA + 3, t) * vanha; a.olat = (a.olat ?? 0) + 0.3 * hen * (raskas - 1) / 0.9 * vanha;
  // huohotus (pys): sisäänhengitys = rintakehä laajenee, hartiat ja käsivarret nousevat, selkä suoristuu; uloshengitys = vartalo painuu eteen, höyry
  const pd = smooth(V.dim.t, V.dim.loppu, t), hPh = V.hPh(t), fn = 0.5 + 0.5 * Math.cos(2 * Math.PI * hPh), hc = fn - 0.5;
  const env = pys * lerp(1, 0.5, pd) * (0.85 + 0.3 * clamp(V.A(t), 0, 1)) * (1 - smooth(V.tLoppu - 1.4, V.tLoppu, t));   // 0 kohdassa kooda_c: lepokohta K20:lle
  a.olat += 1.5 * env * hc; a.olkaEteen = (a.olkaEteen ?? 0) + 0.2 * env * hc;
  a.s1 += 13 * env * -hc; a.s2 += 10 * env * -hc + 3 * env * 0.5; a.paa += 10 * env * -hc; a.kaula += 6 * env * -hc;   // eteen uloshengityksessä
  a.ly = (a.ly ?? 4) + 0.5 * env * hc;
  a.vE = [a.vE[0] - 22 * env * hc, a.vE[1] + 14 * env * hc, a.vE[2]]; a.vT = [a.vT[0] - 22 * env * hc, a.vT[1] + 14 * env * hc, a.vT[2]];
  a.lx = (a.lx ?? 0) + 0.14 * env * Math.sin(Math.PI * hPh);   // paino keinuu hitaasti (puolijakso)
  a.talvi = 0.6; a.tuuliEdesta = 0; a.selin = 0; a.istuinLaji = 'ei';
  a.ilme = ilme(t, V);
  return a;
}

function ilme(t, V) {
  const tI = V.tI, tA = V.tA;
  let e = E.alku;
  e = sekoitaIlme(e, E.sokki, smooth(tA + 0.2, tA + 1.3, t));
  e = sekoitaIlme(e, E.paatos, smooth(tA + 1.2, tI['054'], t));
  e = sekoitaIlme(e, E.uhma, smooth(tI['054'], tI['056'], t));
  e = sekoitaIlme(e, E.raivo, 0.65 * smooth(V.tS[2], V.tPk - 0.3, t) * (1 - smooth(V.tE, V.tE + 1.5, t)));   // raivo kasvaa pysähdyksestä huutoon
  e = sekoitaIlme(e, E.raivo, 0.5 * V.tens(t));                                                              // ilme kiristyy 0,5-0,8 s ennen jokaista huippua
  const hu = V.hu(t);
  e = { ...e, huuto: 1.0 * hu, luomiAukko: lerp(e.luomiAukko, 0.75, hu), suuAukko: lerp(e.suuAukko ?? 0, 0.95, hu), leukaAlas: lerp(e.leukaAlas ?? 0, 0.75, hu), suuLeveys: lerp(e.suuLeveys ?? 0, 0.35, hu) };
  e = sekoitaIlme(e, E.tyhja, smooth(tI['066'] + 1, tI['068'] + 1, t));
  return e;
}

// K19:n piirtämä asento ja ilme täsmälleen hetkellä kooda_c (K20 aloittaa tästä, ei kopiota)
export function loppuAsento(S) {
  const V = valmistele(S);
  return asento(V.tLoppu, V, vastaanotot(V.tLoppu, V), S);
}

// ---------------- kamera ----------------
// vaiheet: leveä (nousu, askeleet) -> kova leikkaus lähikuvaan osan huipussa (huuto) -> leveä (katto, lippu) -> lähikuva (ff_012..) -> puolikuva (A_064 ..)
const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
const lahiA = (t, V) => t >= V.tPk && t < V.tCutB;
const lahiB = (t, V) => t >= V.ff12.t && t < V.tI['064'];
function kamera(t, S, V) {
  const x = V.xH(t), tI = V.tI;
  if (t >= tI['064']) {   // kova leikkaus kadun tasolle: puolikuva ikkunoihin
    // kamera seuraa askelia: hahmo siirtyy kuvan vaaka-akselilla f0 -> 0.42 (A_066 .. A_067); pysähdyksen jälkeen hidas työntö
    // (A_067 .. A_070, smoothstep): zoom 2.4 -> KAM_LOPPU.z, jalat kuvan 97 % -> 93 %, hahmo vaakasuunnassa 42 %
    const f0 = sx(D, V.X1, CAM6) / 1920, fr = lerp(f0, KAM_LOPPU.fx, smooth(tI['066'], tI['067'], t));
    const p = smooth(tI['067'], tI['070'], t), zc = lz(CAM6.z, KAM_LOPPU.z, p), s = 1 - 1 / zc;
    const yE = 540 + D * (G - 540) - (KAM_LOPPU.fy * 1080 - 540) * (D - (1 - 1 / KAM_LOPPU.z));
    const cx = t < tI['066'] ? CAM6.x : 960 + D * (x - 960) - (fr * 1920 - 960) * (D - s);
    return { x: cx, y: lerp(CAM6.y, yE, p), zoom: zc, kehys: 0 };
  }
  if (lahiB(t, V)) {   // matala leveä kuva: lähihahmo, taivas takana; työntö kasvoihin
    const eP = smooth(V.ff12.loppu, V.ff13.t + 0.8, t), [x0, y0] = heroPB(XB - 40, YB - 0.74 * HB), [x1, y1] = heroPB(XB + 6, YB - 0.72 * HB);
    const z = lz(1.0, 1.18, eP) * (1 + 0.02 * smooth(V.ff13.t + 1.5, tI['064'], t));
    return { x: lerp(x0, x1, eP), y: lerp(y0, y1, eP), zoom: z, kehys: 0 };
  }
  if (lahiA(t, V)) {   // huuto: lähikuva kasvoista (lähihahmon kerros: zoom 1.22 -> 1.25 = pää n. 35 % kuvan korkeudesta), hidas työntö
    const e = smooth(V.tPk, V.tCutB, t), [cx, cy] = heroPB(XB + 30, YB - 0.86 * HB);
    return { x: cx, y: cy, zoom: lz(1.22, 1.25, e), kehys: 0 };
  }
  if (t >= V.tCutB) {   // leveä kuva huudon jatkuessa: katot, lippu, verhot ja hän
    const e = smooth(V.tCutB, V.tCutB + 3, t);
    return { x: lerp(1250, 1275, e), y: 560, zoom: lz(1.5, 1.55, e), kehys: 0 };
  }
  const shots = [
    { t0: 0, t1: 0, f: () => { const [cx, cy] = heroP(x + 22, G - HK * 0.34); return { z: 4.9, x: cx, y: cy }; } },   // K18:n loppu
    { t0: V.tA + 0.35, t1: tI['055'], f: () => ({ z: 1.6, x: 1260, y: 560 }) },
    { t0: tI['055'], t1: V.tPk, f: () => { const [cx, cy] = heroP(x + 28, G - HK * 0.78); return { z: 2.2, x: cx, y: cy }; } },   // askeleista työntö kohti kasvoja huipulle
  ];
  let cam = shots[0].f();
  for (let i = 1; i < shots.length; i++) {
    const sh = shots[i], e = smooth(sh.t0, sh.t1, t);
    if (e <= 0) continue;
    const c2 = sh.f();
    cam = { z: lz(cam.z, c2.z, e), x: lerp(cam.x, c2.x, e), y: lerp(cam.y, c2.y, e) };
  }
  return { x: cam.x, y: cam.y, zoom: cam.z, kehys: 0 };
}

// ---------------- piirto ----------------
function piirra(K, t, S, V) {
  const R = vastaanotot(t, V), cam = kamera(t, S, V), tI = V.tI;
  const etu = V.etu(t), pun = 0.92 * smooth(0.25, 0.85, etu);
  const yRintama = lerp(1150, -260, etu), etuTaivas = clamp((760 - yRintama) / 1020, 0, 1);
  // valo: kuu -> revontulet (hajavalo ylhäältä-edestä): pehmeä, lyhyt heitto
  K.valo.vari = sek('#C9D8F0', '#F08070', pun);
  K.valo.kohti = [lerp(-0.85, 0.5, pun), lerp(-0.35, -0.85, pun)];
  K.valo.heitto = [lerp(0.5, 0.12, pun), lerp(0.1, 0.08, pun)];
  K.valo.reuna = lerp(0.5, 0.65, pun);
  const raystas = Object.entries(R.kattoU).map(([id, uu]) => ({ talo: id, u: uu, x0: KATTO[id][0], x1: KATTO[id][1], n: 40 }));
  const laskos = LASKOKSET.map((_, i) => R.laskos[i] || 0);
  const near = lahiA(t, V) || lahiB(t, V);
  const hp = near ? { D: DB, x: XB, y: YB, korkeus: HB } : { D, x: V.xH(t), y: G, korkeus: HK }, x = V.xH(t);
  const T = {
    ikkunat: V.AT.ikkunat(t), liekki: V.lepatus.paikka(t), painuma: { ...R.liekit }, luukku: R.luukku, raystas,
    lippu: { tuuli: 0.5 + 0.4 * V.taso(t), vaihe: V.vaihe.paikka(t) * 1.6, isku: R.lippu },
    savu: V.vaihe.paikka(t) * 0.5, tuuli: 0.6 + 0.4 * V.taso(t), punainen: pun,
    lumisade: { t, tuuliMatka: V.lumiTuuli.paikka(t) },
    verho: { uusi: true, etu: etuTaivas, alfa: etu > 0 ? 1 : 0, vaihe: V.jouVaihe.paikka(t), jouset: V.jou(t), laskos },
    jaljet: [{ x0: 280, x1: 1330 }, { x0: X_ISTUIN + 12, x1: x - 18 }],
    hoyry: { tau: V.hTau(t), voima: lerp(0.8, 1.0, smooth(V.tPk - 1, V.tPk, t)), pehmea: true },
  };
  const w = -(0.3 + 0.6 * V.taso(t));   // tuuli takaa vasemmalle (hän katsoo oikealle): tukka ei lyö kasvoille
  T.hahmo = {
    x: hp.x, y: hp.y, D: hp.D, korkeus: hp.korkeus, suunta: 1, asento: asento(t, V, R, S), varjo: false,
    tuuli: w, tuuliTukka: clamp(w - 0.8 * R.tukka, -1, 1), tuuliHelma: clamp(w - 0.8 * R.takki, -1, 1),
    // valo edestä ylhäältä (revontulet): etu/yläpuoli punaisessa valossa, selkäpuoli tummana; kova raja
    savyKohti: [lerp(-0.85, 0.9, pun), lerp(-0.35, -0.45, pun)], savyValo: sek('#B4C8EE', '#F0604C', pun), savyVarjo: sek('#2C3A6A', '#2A1C4A', pun),
    savy: lerp(0.3, 0.5, pun), jako: lerp(0.2, 0.3, pun), jakoX: lerp(0.2, -0.8, pun), jakoY: 0,
    reunaVari: sek('#C9D8F0', '#FF8A78', pun),
  };
  // hahmon tasolle: pehmeä kontaktivarjo (hajavalo: ei terävää varjoa, ei kiekkoa)
  const taso0 = K.taso;
  K.taso = function (Dd, f) {
    if (Dd === 1.25) return;   // sähkölangat ja tolpat pois kuvasta (Niko 7.12.)
    if (Dd === hp.D) taso0.call(K, Dd, (c, KK) => {
      const ist = 1 - smooth(V.tA + 1.2, V.tI['054'], t), rx = hp.korkeus * lerp(0.3, 0.42, ist), ry = hp.korkeus * 0.05;
      c.save(); c.translate(hp.x + 4, hp.y + 2); c.scale(1, ry / rx);
      const g = c.createRadialGradient(0, 0, 0, 0, 0, rx);
      g.addColorStop(0, `rgba(24,10,40,${lerp(0.4, 0.55, pun)})`); g.addColorStop(0.6, `rgba(24,10,40,${lerp(0.2, 0.28, pun)})`); g.addColorStop(1, 'rgba(24,10,40,0)');
      c.fillStyle = g; c.beginPath(); c.arc(0, 0, rx, 0, 2 * Math.PI); c.fill(); c.restore();
      f(c, KK);
    }, { eiHaivy: true });   // lähihahmo (D 0,26) ei häivy läpikuultavaksi lähikuvan zoomissa (D - s = 0,06..0,08)
    else taso0.call(K, Dd, f);
  };
  try { piirraKatu(K, t, T); } finally { K.taso = taso0; }
  rintamanValo(K, cam, etu, yRintama);
  punaSavy(K, cam, pun);
}

// rintaman oma valo: vaakasuuntainen pehmeä valonauha liikkuu alhaalta ylös ruudun poikki (ei koko ruudun välähdys); vain rintaman liikkuessa
function rintamanValo(K, cam, etu, yR) {
  if (etu <= 0 || etu >= 1) return;
  const Dp = 0.86, s = 1 - 1 / cam.zoom;
  K.taso(Dp, (c) => {
    const Y = (ys) => 540 + ((ys - 540) * (Dp - s) + (cam.y - 540)) / Dp, y0 = Y(yR - 170), y1 = Y(yR + 70), a = 0.5 * Math.sqrt(1 - etu);
    const g = c.createLinearGradient(0, y0, 0, y1);
    g.addColorStop(0, 'rgba(255,80,60,0)'); g.addColorStop(0.7, `rgba(255,96,70,${a})`); g.addColorStop(0.82, `rgba(255,150,120,${a * 0.9})`); g.addColorStop(1, 'rgba(255,80,60,0)');
    c.save(); c.globalCompositeOperation = 'lighter'; c.fillStyle = g; c.fillRect(-4000, y0, 9000, y1 - y0); c.restore();
  });
}

// punaisen valon sävytys: matala monikerto (syventää lumen ja seinien vaalean pinkin kylläiseksi punaiseksi; ei välähdys, kasvaa rintaman mukana)
function punaSavy(K, cam, pun) {
  if (pun <= 0) return;
  K.taso(0.86, (c) => { c.save(); c.globalCompositeOperation = 'multiply'; c.globalAlpha = 0.10 * pun; c.fillStyle = '#B8606A'; c.fillRect(-4000, -4000, 12000, 12000); c.restore(); });
}

const kortti = teeKortti({
  id: 'k19', otsikko: 'Revontulet', paletti: { tausta: '#0B1022' },
  valo: VALO, horisontti: HOR, vesiraja: VR,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
