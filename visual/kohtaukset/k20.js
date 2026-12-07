// k20 "Revontulet" (sama kortti) – kooda_c, F-duuri. Punainen kääntyy kellanvihreäksi #A6E878 ja valuu alas; hän laskee katseensa
// ja avaa kätensä; verho taittuu kasaan ja sammuu. Ei reunusta (jatkuu K19:n kuvasta). Kirjasto: kortti.js + katu.js.
// Käyttö: visual/index.html?kohtaus=k20
//
// ANKKURITAULUKKO (CLAUDE.md 1)
//   näkyvä asia / liike                          | cue / kanava                              | aikavakio
//   kamera paikallaan puolikuvassa, hidastuu     | kooda_c ->                                 | ajelehtiminen vaimenee kitkalla (tau 1.5 s)
//   punainen -> kellanvihreä valuu ylhäältä alas | accelerando_013 (alku .. loppu)            | raja kulkee taivaan yli
//   lumi ja katot vihreiksi                      | accelerando_013 +1.5 s .. loppu +0.5 s     |
//   katse laskee, kämmen aukeaa ylöspäin         | fermaatti_049 .. +2.5 s                    | (TOIMINNOT.kammen)
//   liekit painuvat W3:ssa                       | aksentti_B_252 (korkea isku)               | 0.9 s
//   verho taittuu kasaan horisonttiin            | aksentti_A_071                             | 0.9 s
//   verho sammuu, vihreä valo pois               | pudotus_005                                | 0.6 s
//   hän vajoaa istumaan portaalle                | pudotus_005 .. tauko_004.loppu             | (ASENNOT.mattas, ei mätästä)
//   hengityksen höyry                            | hengitysaika (pysähtyy hiljaisuuksissa)    |
import { teeKortti, clamp, lerp, smooth } from '../kortti.js';
import { ASENNOT, TOIMINNOT, sekoitaAsento } from '../keho.js';
import { piirraKatu, aikataulu, HAHMO, HOR, VR, yS, LASKOKSET, sek } from './katu.js';
import { UHMA } from './k19.js';

const VALO = { kohti: [-0.85, -0.35], vari: '#C9D8F0', varjo: '#2A3560', heitto: [0.5, 0.1], reuna: 0.5, savy: 0.3 };
export const ISTUU = { ...ASENNOT.mattas, istuinLaji: 'ei', ilme: 'tyhja' };

function valmistele(S) {
  const c = (id) => S.cue(id), AT = aikataulu(S);
  const tA = S.aikaAnkkurista('kooda_c'), acc = c('accelerando_013'), f49 = c('fermaatti_049');
  const tA071 = c('aksentti_A_071').t, tP = c('pudotus_005').t, tau4 = c('tauko_004'), tB252 = c('aksentti_B_252').t;
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const vaihe = S.voima((t) => 0.2 + A(t), { massa: 1.5, kitka: 1 });
  const lepatus = S.voima((t) => 0.6 + 2 * A(t), { massa: 0.5, kitka: 1 });
  const taso = S.pehmea('orkesteri_aanekkyys', 0.2, 1.2);
  return { AT, tA, acc, f49, tA071, tP, tau4, tB252, vaihe, lepatus, taso };
}

function kamera(t, S, V) {
  const d = Math.max(0, t - V.tA), drift = 1 - Math.exp(-d / 1.5);       // K19:n loppuliike vaimenee kitkalla
  return { x: 1480 + 12 * drift, y: 690 + 6 * drift, zoom: 2.75 * (1 + 0.02 * drift), kehys: 0 };
}

function asento(t, V) {
  const leveas = { ...UHMA };   // sama uhma-asento kuin K19:n huipussa (haara, käsivarret irti, nyrkit)
  let a = sekoitaAsento(leveas, TOIMINNOT.kammen(smooth(V.f49.t, V.f49.t + 2.5, t)), smooth(V.f49.t - 0.4, V.f49.t + 1.2, t));
  const istu = smooth(V.tP, V.tau4.loppu, t);
  if (istu > 0) a = sekoitaAsento(a, ISTUU, istu);
  return a;
}

function piirra(K, t, S, V) {
  const gS = smooth(V.acc.t, V.acc.loppu, t);                              // vihreä raja valuu ylhäältä alas
  const gP = smooth(V.acc.t + 1.5, V.acc.loppu + 0.5, t);                  // pintojen valo vihreäksi
  const kasaan = smooth(V.tA071, V.tA071 + 0.9, t), sammuu = smooth(V.tP, V.tP + 0.6, t);
  const valo = (1 - sammuu) * (1 - 0.4 * kasaan);
  K.valo.vari = sek(sek('#C9D8F0', '#F08070', 1 - gP), '#C9F0A0', gP * valo);
  const T = {
    ikkunat: V.AT.ikkunat(t), liekki: V.lepatus.paikka(t), painuma: { W3: Math.max(0, t - V.tB252) < 3 ? Math.exp(-Math.max(0, t - V.tB252) / 0.9) * (t > V.tB252) : 0 },
    lippu: { tuuli: 0.3 + 0.4 * V.taso(t), vaihe: V.vaihe.paikka(t) * 1.6, isku: 0 },
    savu: V.vaihe.paikka(t) * 0.5, tuuli: 0.4 + 0.4 * V.taso(t),
    punainen: (1 - gP) * valo, vihrea: gP * valo * 0.55,   // vihreä valo vain osittain: talot ja lumi säilyttävät oman värinsä
    lumisade: { t, tuuli: 0.3 + 0.8 * V.taso(t) },
    verho: { uusi: true, etu: 1, alfa: 1 - sammuu, vaihe: V.vaihe.paikka(t) * 0.5, laskos: LASKOKSET.map(() => 0), vihrea: gS, korkeus: 1 - 0.85 * kasaan },
    jaljet: [{ x0: V.AT.X0, x1: V.AT.X2 - 20 }],
    hoyry: { tau: V.AT.tau(t), voima: 0.8, pehmea: true },
  };
  const w = -(0.2 + 0.4 * V.taso(t));   // tuuli takaa vasemmalle: tukka ei lyö kasvoille
  T.hahmo = {
    x: HAHMO.xPortaat, y: yS(HAHMO.D), D: HAHMO.D, korkeus: HAHMO.korkeus, suunta: 1, asento: asento(t, V), tuuli: w,
    // litteä kahden sävyn valo (kova raja): etupuoli valossa, selkäpuoli tummana
    savyKohti: [1, -0.1], savyValo: sek(sek('#E04444', '#9FD878', gP), '#FFB45E', sammuu), savyVarjo: '#22204A', savy: lerp(0.5, 0.3, sammuu), jako: 0.012, jakoX: -1.0, jakoY: 0,
    reunaVari: sek('#FF8A78', '#C9F0A0', gP),
  };
  piirraKatu(K, t, T);
}

const kortti = teeKortti({
  id: 'k20', otsikko: 'Revontulet', paletti: { tausta: '#0B1022' },
  valo: VALO, horisontti: HOR, vesiraja: VR,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
