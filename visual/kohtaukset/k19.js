// k19 "Revontulet" – kooda_b (osan huippu). Sama katu ilman kortin reunusta (kova käänne). Säästetty punainen #BA2B28 on VALOA:
// revontulet repeävät rintamana horisontista koko taivaan yli subito_f_024:ssä, värjäävät lumen ja katot ja lopuksi hänen kasvonsa.
// Kirjasto: kortti.js + katu.js. Käyttö: visual/index.html?kohtaus=k19
//
// ANKKURITAULUKKO (CLAUDE.md 1)
//   näkyvä asia / liike                            | cue / kanava                                  | aikavakio
//   kova leikkaus laajaan katukuvaan               | subito_f_024 (= aksentti_A_053)               | –
//   punainen rintama horisontista taivaan yli      | subito_f_024 .. accelerando_011.alku          | hidastuva (1-(1-u)^3): inertia
//   punainen valo lumella ja katoilla              | subito_f_024 +0.3 .. +2.0 s, taso x orkesteri_aanekkyys
//   verhon laskokset aaltoilevat (jouset)          | orkesteri_aanekkyys voimana (S.voima)         | massa 1.5 kitka 1
//   kamera nousee kadulta taivaalle                | subito_f_024 +1.8 .. aksentti_A_062           |
//   leikkaus matalaan leveään kuvaan: hän haara-asennossa keskellä katua, kasvot ylös, taivas takana | tasanne_ff_012.alku (kova leikkaus) |
//   leveä kuva pysyy (hidas ajelehtiminen)         | tasanne_ff_012 (alku .. loppu)                |
//   kamera työntyy hänen kasvoihinsa               | tasanne_ff_012.loppu .. tasanne_ff_013.alku +1.5 s | hidastuva (smooth)
//   lähikuva punaisessa valossa                    | tasanne_ff_013 (osan maksimi)                 |
//   kamera puolikuvaan (K20 jatkaa)                | tasanne_ff_013.loppu .. kooda_c               |
//   hän nousee: kantapäät, polvet, seisoo, leveästi kasvot ylös | accelerando_011 (osuudet 0 / .2 / .45 / .7)  |
//   punainen valo hänen kasvoillaan               | aksentti_A_062 .. tasanne_ff_013.alku +1.5 s   |
//   iskut, jokaisella eri vastaanottaja (VASTAANOTTAJAT alla, järjestyksessä aksentti_A_054 … aksentti_A_070):
//     054 verhon laskos (nauha 0) | 055 lumi kortin talon katolta | 056 lippu paukahtaa suoraksi | 057 laskos (nauha 1)
//     058 sähkölanka 1 | 059 laskos (nauha 2) | 060 lumi T3:n katolta | 061 sähkölanka 2 | 062 laskos (nauha 3)
//     063 hänen tukkansa | 064 hänen takkinsa helma | 065 nyrkit aukeavat ja puristuvat | 066 postiluukun läppä
//     067 liekit painuvat W5 | 068 liekit painuvat W6 | 069 lumi T5:n katolta | 070 liekit painuvat W7
import { teeKortti, clamp, lerp, smooth } from '../kortti.js';
import { ASENNOT, sekoitaAsento } from '../keho.js';
import { piirraKatu, aikataulu, HAHMO, HOR, VR, yS, LASKOKSET, sek } from './katu.js';

// huipun uhma-asento: haara, vartalo taakse, kasvot ylös, käsivarret irti vartalosta, nyrkit (ei käsi lonkalla)
export const UHMA = { ...ASENNOT.leveasti, ly: 3.3, s1: -2, s2: -9, kaula: -14, paa: -40, olkaEteen: -0.16, olat: 0.05, ilme: 'uhma',
  vE: [-34, 38, 0], vT: [38, 42, 0], kE: 1, kT: 1, jE: [1.85, 0.28, 0], jT: [-1.8, 0.28, 0] };
// huipun lähihahmo: lähellä kameraa (syvyys DB), jotta taivas näkyy hänen takanaan; luovutetaan kadun hahmolle ruutupaikan sekoituksella
const DB = 0.26, XB = 900, YB = yS(DB), HB = HAHMO.korkeus * HAHMO.D / DB;
const proj = (cam, X, Y, D) => { const s = 1 - 1 / Math.max(cam.zoom, 1e-3), d = Math.max(D - s, 1e-3); return [960 + (D * (X - 960) - (cam.x - 960)) / d, 540 + (D * (Y - 540) - (cam.y - 540)) / d, D / d]; };

const VASTAANOTTAJAT = [
  ['laskos', 0], ['katto', 'T4'], ['lippu'], ['laskos', 4], ['lanka', 0], ['laskos', 6], ['katto', 'T3'], ['lanka', 1], ['laskos', 11],
  ['tukka'], ['takki'], ['nyrkit'], ['luukku'], ['liekit', 'W5'], ['liekit', 'W6'], ['katto', 'T5'], ['liekit', 'W7'],
];
const KATTO = { T3: [720, 1030], T4: [1100, 1440], T5: [1510, 1870] };
const VALO = { kohti: [-0.85, -0.35], vari: '#C9D8F0', varjo: '#2A3560', heitto: [0.5, 0.1], reuna: 0.5, savy: 0.3 };

function valmistele(S) {
  const c = (id) => S.cue(id), AT = aikataulu(S);
  const tA = c('subito_f_024').t, acc = c('accelerando_011'), ff13 = c('tasanne_ff_013'), tLoppu = S.aikaAnkkurista('kooda_c');
  const iskut = S.cuet('aksentti_A').filter((q) => q.t > tA + 0.5 && q.t < tLoppu).slice(0, VASTAANOTTAJAT.length);
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const vaihe = S.voima((t) => 0.2 + A(t), { massa: 1.5, kitka: 1 });
  const lepatus = S.voima((t) => 0.6 + 2 * A(t), { massa: 0.5, kitka: 1 });
  const taso = S.pehmea('orkesteri_aanekkyys', 0.2, 1.2);
  const ff12 = c('tasanne_ff_012');
  return { AT, tA, acc, ff12, ff13, tLoppu, iskut, vaihe, lepatus, taso, t62: c('aksentti_A_062').t };
}

// isku vastaanottajalle: lyö (nopea nousu) ja vaimenee jousen tavoin (inertia), 0 ennen iskua
const pulssi = (u, lasku = 0.7) => (u < 0 ? 0 : (1 - Math.exp(-u / 0.05)) * Math.exp(-u / lasku));
function vastaanotot(t, V) {
  const o = { laskos: {}, katto: {}, lanka: [{ amp: 0, vaihe: 0 }, { amp: 0, vaihe: 0 }], liekit: {}, lippu: 0, tukka: 0, takki: 0, nyrkit: 0, luukku: 0, kattoU: {} };
  V.iskut.forEach((q, i) => {
    const [laji, k] = VASTAANOTTAJAT[i], u = t - q.t, p = pulssi(u) * (0.6 + 0.4 * q.voima);
    if (laji === 'laskos') o.laskos[k] = Math.max(o.laskos[k] || 0, p);
    else if (laji === 'katto') o.kattoU[k] = u;
    else if (laji === 'lanka') o.lanka[k] = { amp: 26 * pulssi(u, 1.2), vaihe: u * 22 };
    else if (laji === 'liekit') o.liekit[k] = Math.max(o.liekit[k] || 0, pulssi(u, 0.9));
    else o[laji] = Math.max(o[laji], laji === 'nyrkit' ? pulssi(u, 0.6) : p);
  });
  return o;
}

function asento(t, V, R) {
  const u = clamp((t - V.acc.t) / (V.acc.loppu - V.acc.t), 0, 1);
  let a = sekoitaAsento(ASENNOT.kantapailla, ASENNOT.kumartuu, 0.28 * (1 - smooth(V.tA, V.tA + 0.8, t)));
  a = sekoitaAsento(a, ASENNOT.polvillaan, smooth(0.15, 0.3, u));
  a = sekoitaAsento(a, ASENNOT.seisoo, smooth(0.38, 0.55, u));
  a = sekoitaAsento(a, UHMA, smooth(0.62, 0.8, u));
  if (R.nyrkit > 0) a = { ...a, kE: lerp(a.kE ?? 1, 4, R.nyrkit), kT: lerp(a.kT ?? 1, 4, R.nyrkit) };
  return a;
}

function kamera(t, S, V) {
  const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
  // 1 laaja katukuva -> 2 nousu taivaalle -> (leikkaus ff_012) 3 matala leveä kuva hänestä -> 4 työntö kasvoihin -> 5 puolikuva
  const e1 = smooth(V.tA + 1.8, V.t62, t), e3 = smooth(V.ff13.loppu, V.tLoppu, t);
  let zoom = lz(1.12, 1.3, e1), x = lerp(1180, 1020, e1), y = lerp(520, 170, e1);
  if (t >= V.ff12.t) {
    const eB = smooth(V.ff12.loppu, V.ff13.t + 1.5, t), hy = YB - 0.93 * HB, drift = smooth(V.ff12.t, V.ff12.loppu, t);
    zoom = lz(1.0 + 0.03 * drift, 1.24, eB); x = lerp(960 + 14 * drift, 960 + DB * (XB - 48 - 960), eB); y = lerp(712 - 10 * drift, 540 + DB * (hy + 0.22 * HB - 540) - 9, eB);
    zoom *= 1 + 0.012 * smooth(V.ff13.t, V.ff13.loppu, t);
  }
  if (e3 > 0) { zoom = lz(zoom, 2.75, e3); x = lerp(x, 1480, e3); y = lerp(y, 690, e3); }
  return { x, y, zoom, kehys: 0 };
}

// hahmon paikka: ennen leikkausta kadun hahmo; huipussa lähihahmo; lopussa ruutupaikan sekoitus kadun hahmoon
function hahmoPaikka(K, t, S, V) {
  const far = { D: HAHMO.D, x: HAHMO.xPortaat, y: yS(HAHMO.D), korkeus: HAHMO.korkeus };
  if (t < V.ff12.t) return far;
  if (t <= V.ff13.loppu) return { D: DB, x: XB, y: YB, korkeus: HB };
  const camE = kamera(V.ff13.loppu, S, V), camT = kamera(t, S, V), nE = proj(camE, XB, YB, DB), nF = proj(camT, far.x, far.y, far.D);
  const hsE = HB * nE[2], hsF = far.korkeus * nF[2], m = smooth(V.ff13.loppu, V.tLoppu, t);
  const hs = Math.exp(lerp(Math.log(hsE), Math.log(hsF), m));
  const hx = lerp(nE[0], nF[0], m), hyP = lerp(nE[1] - 0.93 * hsE, nF[1] - 0.93 * hsF, m);
  const sT = 1 - 1 / camT.zoom, k = far.D / (far.D - sT), p = K.tasolle([hx, hyP + 0.93 * hs], far.D);
  return { D: far.D, x: p[0], y: p[1], korkeus: hs / k };
}

function piirra(K, t, S, V) {
  const R = vastaanotot(t, V);
  const u = clamp((t - V.tA) / (V.acc.t - V.tA), 0, 1), etu = t < V.tA ? 0 : 1 - (1 - u) ** 3;
  const pun = smooth(V.tA + 0.3, V.tA + 2.0, t);
  const kasvot = smooth(V.t62, V.ff13.t + 1.5, t);
  K.valo.vari = sek('#C9D8F0', '#F08070', pun);
  const raystas = Object.entries(R.kattoU).map(([id, uu]) => ({ talo: id, u: uu, x0: KATTO[id][0], x1: KATTO[id][1], n: 40 }));
  const painuma = {}; for (const [id, p] of Object.entries(R.liekit)) painuma[id] = p;
  const laskos = LASKOKSET.map((_, i) => R.laskos[i] || 0);
  const T = {
    ikkunat: V.AT.ikkunat(t), liekki: V.lepatus.paikka(t), painuma, luukku: R.luukku,
    raystas, lippu: { tuuli: 0.5 + 0.4 * V.taso(t), vaihe: V.vaihe.paikka(t) * 1.6, isku: R.lippu },
    langat: R.lanka, savu: V.vaihe.paikka(t) * 0.5, tuuli: 0.6 + 0.4 * V.taso(t), punainen: pun,
    lumisade: { t, tuuli: 0.6 + 1.2 * V.taso(t) },
    verho: { uusi: true, etu, alfa: 1, vaihe: V.vaihe.paikka(t) * 0.5, laskos },
    jaljet: [{ x0: V.AT.X0, x1: V.AT.X2 - 20 }],
    hoyry: { tau: V.AT.tau(t), voima: 0.7, pehmea: true },
  };
  const w = -(0.3 + 0.6 * V.taso(t)), hp = hahmoPaikka(K, t, S, V);   // tuuli takaa vasemmalle (hän katsoo oikealle): tukka ei lyö kasvoille
  T.hahmo = {
    x: hp.x, y: hp.y, D: hp.D, korkeus: hp.korkeus, suunta: 1, asento: asento(t, V, R),
    tuuli: w, tuuliTukka: clamp(w - 0.8 * R.tukka, -1, 1), tuuliHelma: clamp(w - 0.8 * R.takki, -1, 1),
    alhaalta: 0.25 * smooth(V.t62, V.ff13.t, t),
    // litteä kahden sävyn valo: etu/yläpuoli taivaan valossa (punainen), selkäpuoli tummana; kova raja, ei liukumaa
    savyKohti: [1, -0.1], savyValo: sek('#EE5E4E', '#E04444', kasvot), savyVarjo: '#22204A', savy: 0.5, jako: 0.012, jakoX: -1.0, jakoY: 0,
    reunaVari: sek('#C9D8F0', '#FF8A78', pun),
  };
  piirraKatu(K, t, T);
}

const kortti = teeKortti({
  id: 'k19', otsikko: 'Revontulet', paletti: { tausta: '#0B1022' },
  valo: VALO, horisontti: HOR, vesiraja: VR,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
