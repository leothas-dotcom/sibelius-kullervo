// k18 "6.12. · kello 18" – postikortti 18 (kooda_a). Puutalokatu sinisessä pakkashämärässä; kynttilät syttyvät ikkuna ikkunalta,
// hän kävelee katua pitkin kortin talon eteen (ainoa pimeä ikkuna) ja vajoaa portaille. Kirjasto: kortti.js + katu.js.
// Käyttö: visual/index.html?kohtaus=k18
//
// ANKKURITAULUKKO (CLAUDE.md 1)
//   näkyvä asia / liike                           | cue / kanava                                   | aikavakio
//   kortti reunuksineen, ikkunat pimeinä         | pudotus_004 (t14) .. aksentti_A_050            | –
//   kamera menee kuvan sisään (reunus pois)       | aksentti_A_050                                 | häivytys 2.2 s
//   1. ikkunaan syttyy kaksi kynttilää (W0)       | aksentti_A_050                                 | syttyy 0.5 s (2. liekki viiveellä)
//   kynttiläparit W1–W7 vasemmalta oikealle       | kooda_aihe_1:n 7 voimakkainta aksentti_B:tä    | 0.5 s kukin
//   kamera laaja (kaikki ikkunat näkyvät)         | aksentti_A_050 .. kooda_aihe_1.loppu           | zoom 1 -> 1.12
//   kamera hänen rinnallaan katua pitkin          | kooda_aihe_1.loppu ->                          | seuraa 0.5/1.0 s viiveellä
//   hän kävelee (paikka ja askel)                 | integroitu orkesteri_aanekkyys (S.voima) normitettuna: pudotus_004 -> aksentti_A_051 -> aksentti_A_052
//   liekit värisevät, lippu liikahtaa             | kooda_aihe_2 (väli) x orkesteri_aanekkyys      | lepatusvaihe S.voima
//   oven lehti sulkeutuu (T3)                     | aksentti_A_051 (sulkeutuu täsmälleen iskussa)  | 0.5 s ennen
//   lumi putoaa räystäältä oven edessä            | aksentti_A_051                                 | painovoima, 2.2 s
//   hän pysähtyy oven luo, pää painuu (1c)        | aksentti_A_051 .. fermaatti_042 (+0.8–2.0 s)   |
//   hän pysähtyy kortin talon eteen               | aksentti_A_052                                 | jarrutus 1.2 s
//   polvet / kantapäät / pää alas                 | aksentti_B_237 / _238 / _239                    | 0.7 s kukin
//   kamera lähikuvaan kasvoista                   | aksentti_B_239 .. tasanne_pp_002               | lähikuva, hidas ajo
//   hengityksen höyry (puhaltimet = hän)          | jakso 3.4 s hengitysajassa, joka pysähtyy hiljaisuus_002–007:ssä
//   lumisade, savu, kuusen huojunta (jouset)      | orkesteri_aanekkyys (S.pehmea)                 |
//   poski lämmin / poski sininen (lähikuva)       | jako valon suunnassa, lämmin puoli kohti naapurin ikkunaa (W5)
import { teeKortti, clamp, lerp, smooth } from '../kortti.js';
import { ASENNOT, kavely, sekoitaAsento } from '../keho.js';
import { piirraKatu, aikataulu, HAHMO, HOR, VR, yS, ASKEL } from './katu.js';

const HAIVYTYS = 2.2, Z_LAAJA = 1.12, Z_SEURAA = 1.8, Z_LAHI = 6.2;
const VALO = { kohti: [-0.85, -0.35], vari: '#C9D8F0', varjo: '#2A3560', heitto: [0.5, 0.1], reuna: 0.45, savy: 0.3 };

function valmistele(S) {
  const c = (id) => S.cue(id), AT = aikataulu(S);
  const k1 = S.teemaEsiintymat('kooda_aihe').find((e) => e.id === 'kooda_aihe_1');
  const k2 = S.teemaEsiintymat('kooda_aihe').find((e) => e.id === 'kooda_aihe_2');
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const sis2 = (t) => smooth(k2.alku - 0.5, k2.alku + 0.5, t) * (1 - smooth(k2.loppu - 0.5, k2.loppu + 1.5, t));
  const lepatus = S.voima((t) => 0.4 + 2.5 * sis2(t) * (0.3 + A(t)), { massa: 0.5, kitka: 1 });
  const lippuV = S.voima((t) => 0.3 + 1.2 * sis2(t) + A(t), { massa: 1, kitka: 1 });
  const taso = S.pehmea('orkesteri_aanekkyys', 0.4, 2.0);
  return {
    AT, k1, k2, sis2, lepatus, lippuV, taso,
    tA: c('pudotus_004').t, tSis: c('aksentti_A_050').t, tA051: c('aksentti_A_051').t, tA052: c('aksentti_A_052').t,
    tB1: c('aksentti_B_237').t, tB2: c('aksentti_B_238').t, tB3: c('aksentti_B_239').t, tPP: c('tasanne_pp_002').t,
    tF42: c('fermaatti_042').t, tLoppu: c('subito_f_024').t,
  };
}

// asento ajan funktiona (kävely -> pysähdys -> polvet -> kantapäät -> pää alas)
function asento(t, V) {
  const x = V.AT.kavelyX(t), v = V.AT.kavelyNopeus(t);
  const liike = clamp(v / 30, 0, 1);
  let a = sekoitaAsento(ASENNOT.seisoo, kavely(x / (2 * ASKEL)), liike);
  const ovi = smooth(V.tA051, V.tA051 + 0.8, t) * (1 - smooth(V.tF42 + 0.8, V.tF42 + 2.0, t));
  a = { ...a, paino: 0.35 * liike, lasku: 0.6 * ovi };
  const p1 = smooth(V.tB1, V.tB1 + 0.7, t), p2 = smooth(V.tB2, V.tB2 + 0.7, t), p3 = smooth(V.tB3, V.tB3 + 0.9, t);
  if (p1 > 0) a = sekoitaAsento(a, ASENNOT.polvillaan, p1);
  if (p2 > 0) a = sekoitaAsento(a, ASENNOT.kantapailla, p2);
  if (p3 > 0) a = sekoitaAsento(a, sekoitaAsento(ASENNOT.kantapailla, ASENNOT.kumartuu, 0.28), p3);
  return a;
}

// pään likimääräinen paikka (kuvan koordinaatit) kameraa varten: seisten / polvillaan / kantapäillä
function paa(t, V) {
  const x = V.AT.kavelyX(t), y = yS(HAHMO.D), h = HAHMO.korkeus;
  const p1 = smooth(V.tB1, V.tB1 + 0.7, t), p2 = smooth(V.tB2, V.tB2 + 0.7, t);
  const k = lerp(lerp(0.9, 0.6, p1), 0.47, p2);
  return [x + h * 0.04 + 5, y - h * k + 10];
}

function kamera(t, S, V) {
  const kehys = 1 - smooth(V.tSis, V.tSis + HAIVYTYS, t);
  const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
  const e1 = smooth(V.tSis, V.k1.loppu, t);
  let zoom = lz(1, Z_LAAJA, e1), x = lerp(960, 900, e1), y = lerp(540, 560, e1);
  // seuraa: x hänen edellään viiveellä (inertia)
  const hx = 0.5 * (V.AT.kavelyX(t - 0.5) + V.AT.kavelyX(t - 1.0));
  const e2 = smooth(V.k1.loppu, V.k1.loppu + 5, t);
  if (e2 > 0) { zoom = lz(zoom, Z_SEURAA, e2); x = lerp(x, hx + 110, e2); y = lerp(y, 660, e2); }
  // pysähdys ja vajoaminen: hieman lähemmäs; sitten lähikuva kasvoista
  const e3 = smooth(V.tA052 - 1, V.tB3, t);
  if (e3 > 0) zoom = lz(zoom, 2.4, e3);
  const e4 = smooth(V.tB3, V.tPP, t);
  if (e4 > 0) {
    const [px, py] = paa(t, V), D = HAHMO.D;
    const zl = lz(Z_LAHI, Z_LAHI * 1.08, smooth(V.tPP, V.tLoppu, t));
    zoom = lz(zoom, zl, e4);
    const s = 1 - 1 / zoom;
    const Px = 960 + (px - 960) * D - 0 * s, Py = 540 + (py - 540) * D;   // pää ruudun keskelle (nakyma-kaavan käänteinen)
    x = lerp(x, Px + 6, e4); y = lerp(y, Py + 4, e4);
  }
  return { x, y, zoom, kehys };
}

function piirra(K, t, S, V) {
  const T = {
    ikkunat: V.AT.ikkunat(t), liekki: V.lepatus.paikka(t), painuma: {},
    ovi: 1 - smooth(V.tA051 - 0.5, V.tA051, t),
    raystas: [{ talo: 'T3', u: t - V.tA051, x0: 905, x1: 985, n: 22 }],
    lippu: { tuuli: 0.22 + 0.25 * V.sis2(t) * V.taso(t), vaihe: V.lippuV.paikka(t), isku: 0 },
    savu: V.lepatus.paikka(t) * 0.3, tuuli: 0.3 + 0.5 * V.taso(t),
    lumisade: { t, tuuli: 0.2 + 0.8 * V.taso(t) },
    jaljet: [{ x0: V.AT.X0, x1: V.AT.kavelyX(t) - 20 }],
    hoyry: { tau: V.AT.tau(t), voima: 1 },
  };
  const lahi = smooth(V.tB3, V.tPP, t);
  T.hahmo = {
    x: V.AT.kavelyX(t), y: yS(HAHMO.D), D: HAHMO.D, korkeus: HAHMO.korkeus, suunta: 1, asento: asento(t, V),
    tuuli: 0.15 + 0.3 * V.taso(t), savyKohti: [1, -0.15], savyValo: '#FFB45E', savyVarjo: '#34477F', savy: lerp(0.22, 0.5, lahi), jako: lerp(0.15, 0.05, lahi),
  };
  piirraKatu(K, t, T);
}

const kortti = teeKortti({
  id: 'k18', otsikko: '6.12. · kello 18', paletti: { tausta: '#0B1022' },
  valo: VALO, horisontti: HOR, vesiraja: VR,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
