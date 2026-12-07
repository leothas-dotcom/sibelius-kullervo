// k21 "Itsenäisyyspäivä" – loppu. Sama katu tähtitaivaan alla; joka soinnulla yhden ikkunan kynttilät sammuvat. Hän nousee portaalta,
// nostaa katseen (1b) ja laskee sen (1c), pudottaa kortin pimeän talon postiluukkuun ja kävelee pois; naapurin ikkunassa lapsi nostaa
// kätensä. Kamera vetäytyy kortiksi; hän kävelee kuvan reunan yli reunukselle ja ulos, jäljet jatkuvat valkoisen reunuksen yli.
// Kirjasto: kortti.js + katu.js. Käyttö: visual/index.html?kohtaus=k21
//
// ANKKURITAULUKKO (CLAUDE.md 1)
//   näkyvä asia / liike                            | cue / kanava                              | aikavakio
//   hän istuu portaalla, höyry pysähtyy           | hiljaisuus_008 (hengitysaika pysähtyy)    |
//   kamera K20:n puolikuvasta keskikuvaan         | hiljaisuus_008 .. aksentti_A_072          |
//   ikkunan kynttilät sammuvat, yksi kerrallaan   | aksentti_A_072 W3 · 073 W4 · 074 W7 · 075 W6 · 076 W2 · 077 W1 · 078 W0 (subito_f_025–031) | 0.35 s
//   lämmin valo hänen kasvoillaan hiipuu          | palavien ikkunoiden määrä (yllä)           |
//   hän nousee portaalta                          | aihe_F_4 (alku .. loppu)                   |
//   katse nousee horisonttiin (1b)                | paateema_hyppy_5 (alku .. loppu)           | 0.3 s ennen, 1.2 s nousu
//   viimeinen puolikuva                           | paateema_hyppy_5.alku .. +1.8 s (ajo sisään)|
//   katse laskee (1c)                             | paateema_hyppy_5.loppu .. +2 s             |
//   kortti taskusta rinnalle                      | cresc_aalto_057.alku .. aksentti_B_256     | (TOIMINNOT.kortti)
//   kortti postiluukkuun, läppä kolahtaa          | aksentti_B_256                             | 0.5 s / 0.8 s
//   hän lähtee kävelemään pois                    | dim_aalto_048.alku                         | 36 px/s, liikkeellelähtö tau 0.8 s
//   kamera vetäytyy (kuva kokonaan)               | aksentti_A_075 .. hiljaisuus_011           | hidastuva (inertia)
//   lapsen siluetti ikkunaan / käsi nousee        | cresc_aalto_058.alku / aksentti_B_258      | 1.0 s / 0.8 s
//   reunus palaa: kuva on taas postikortti        | aksentti_A_076 .. hiljaisuus_011.alku     |
//   hän astuu kuvan reunan yli reunukselle ja ulos | aksentti_A_077 (subito_f_030): keskellä reunusta | (kävelyn nopeus lasketaan tästä)
//   jäljet jatkuvat valkoisen reunuksen yli       | hänen x-paikkansa                          |
//   viimeinen sointu: lapsen ikkuna jää palamaan  | aksentti_A_078 (W0 sammuu, W5 ei)          |
import { teeKortti, clamp, lerp, smooth } from '../kortti.js';
import { ASENNOT, TOIMINNOT, kavely, sekoitaAsento } from '../keho.js';
import { piirraKatu, aikataulu, yliReunan, hahmo, hoyry, piirraJaljet, HAHMO, HOR, VR, yS, ASKEL, LAPSI, sek } from './katu.js';
import { ISTUU } from './k20.js';

const VALO = { kohti: [-0.85, -0.35], vari: '#C9D8F0', varjo: '#2A3560', heitto: [0.5, 0.1], reuna: 0.45, savy: 0.3 };
const REUNA = 1920 * 0.04;

function valmistele(S) {
  const c = (id) => S.cue(id), AT = aikataulu(S);
  const fF = S.teemaEsiintymat('aihe_F').find((e) => e.id === 'aihe_F_4');
  const h5 = S.teemaEsiintymat('paateema_hyppy').find((e) => e.id === 'paateema_hyppy_5');
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const lepatus = S.voima((t) => 0.4 + A(t), { massa: 0.5, kitka: 1 });
  const taso = S.pehmea('orkesteri_aanekkyys', 0.4, 2.0);
  return {
    AT, fF, h5, lepatus, taso, tA: c('hiljaisuus_008').t,
    tA072: c('aksentti_A_072').t, tA075: c('aksentti_A_075').t, tA078: c('aksentti_A_078').t,
    tKortti: c('cresc_aalto_057').t, tLuukku: c('aksentti_B_256').t, tLapsi: c('cresc_aalto_058').t, tKasi: c('aksentti_B_258').t,
    tKehys: c('aksentti_A_076').t, tH11: c('hiljaisuus_011').t,
  };
}

function kamera(t, S, V) {
  const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
  const D = HAHMO.D, hy = yS(D) - HAHMO.korkeus * 0.93;
  const e1 = smooth(V.tA, V.tA072, t);
  let zoom = lz(2.79, 1.65, e1), x = lerp(1492, 1330, e1), y = lerp(696, 640, e1);
  zoom *= 1 + 0.06 * smooth(V.tA072, V.h5.alku, t);
  const e2 = smooth(V.h5.alku, V.h5.alku + 1.8, t);                          // viimeinen puolikuva katseen nostossa
  if (e2 > 0) { zoom = lz(zoom, 3.3, e2); x = lerp(x, 1440, e2); y = lerp(y, 540 + (hy - 540) * D + 53, e2); }   // pää yläkolmannekseen, W6 taustalla
  const u = clamp((t - V.tA075) / (V.tH11 - V.tA075), 0, 1), e3 = 1 - (1 - u) ** 2.2;   // vetäytyy, hidastuu kitkalla
  if (u > 0) { zoom = lz(zoom, 1, e3); x = lerp(x, 960, e3); y = lerp(y, 540, e3); }
  const kehys = smooth(V.tKehys, V.tH11, t);   // reunus palaa kameran vetäytyessä, ennen kuin hän astuu sen yli
  return { x, y, zoom, kehys };
}

function asento(t, V) {
  const x = V.AT.poistuX(t), liikkuu = smooth(V.AT.tLahto, V.AT.tLahto + 1.2, t);
  let a = sekoitaAsento(ISTUU, ASENNOT.seisoo, smooth(V.fF.alku, V.fF.loppu, t));
  const nousu = smooth(V.h5.alku - 0.3, V.h5.alku + 1.2, t) * (1 - smooth(V.h5.loppu - 0.2, V.h5.loppu + 0.8, t));
  const lasku = smooth(V.h5.loppu - 0.2, V.h5.loppu + 1.0, t) * (1 - smooth(V.tKortti - 0.5, V.tKortti + 0.3, t));
  a = { ...a, nousu, lasku, paino: 0.25 * smooth(V.fF.alku, V.fF.loppu, t) * (1 - nousu) };
  const kv = smooth(V.tKortti, V.tLuukku - 0.15, t) * (1 - smooth(V.tLuukku + 0.2, V.tLuukku + 1.4, t));
  if (kv > 0) a = sekoitaAsento(a, { ...TOIMINNOT.kortti(kv), kortti: t < V.tLuukku ? 1 : 0 }, smooth(V.tKortti - 0.3, V.tKortti + 0.4, t) * (1 - smooth(V.tLuukku + 0.2, V.tLuukku + 1.4, t)));
  if (liikkuu > 0) a = sekoitaAsento(a, { ...kavely((x - HAHMO.xPortaat) / (2 * ASKEL)), paino: 0.3 }, liikkuu);
  return a;
}

function piirra(K, t, S, V) {
  const ikk = V.AT.ikkunat(t);
  const palavat = Object.entries(ikk).filter(([id]) => id !== LAPSI).reduce((s, [, v]) => s + v.pala, 0) / 7;
  const lapsi = { nakyy: smooth(V.tLapsi, V.tLapsi + 1.0, t), kasi: smooth(V.tKasi, V.tKasi + 0.8, t) };
  const x = V.AT.poistuX(t), kehys = kamera(t, S, V).kehys;
  const luukku = t > V.tLuukku ? Math.exp(-(t - V.tLuukku) / 0.25) * Math.abs(Math.cos((t - V.tLuukku) * 14)) : 0;
  const T = {
    ikkunat: ikk, liekki: V.lepatus.paikka(t), lapsi, luukku,
    lippu: { tuuli: 0.12 + 0.15 * V.taso(t), vaihe: V.lepatus.paikka(t) * 0.4, isku: 0 },
    savu: V.lepatus.paikka(t) * 0.2, tuuli: 0.2 + 0.3 * V.taso(t), tuike: 0.4,
    jaljet: [{ x0: V.AT.X0, x1: V.AT.X2 - 20, tumma: true }, { x0: V.AT.X2 + 20, x1: Math.min(x - 15, 1920 + 40), tumma: true }],
    hoyry: { tau: V.AT.tau(t), voima: 1 },
  };
  const ulkona = x > 1920 - HAHMO.korkeus * 0.3;                            // reunan yli: piirretään leikkeen ulkopuolelle
  const Hm = {
    x, y: yS(HAHMO.D), D: HAHMO.D, korkeus: HAHMO.korkeus, suunta: 1, asento: asento(t, V), tuuli: 0.15 + 0.2 * V.taso(t),
    savyKohti: [1, -0.15], savyValo: '#FFB45E', savyVarjo: '#34477F', savy: 0.12 + 0.35 * palavat, jako: 0.1,
    kortinPudotus: t >= V.tLuukku ? t - V.tLuukku : null,
  };
  if (!ulkona) T.hahmo = Hm;
  piirraKatu(K, t, T);
  if (ulkona || x > 1900) yliReunan(K, kehys, (c) => {
    const KK = { ...K, valo: K.valo };
    // jäljet reunuksella: kuvan reunasta reunuksen loppuun
    piirraJaljet(c, [{ x0: 1920 + ASKEL * 0.5, x1: Math.min(x - 15, 1920 + REUNA - 6), tumma: true }], {});
    if (ulkona) { const r = hahmo(c, { ...Hm, varjoAlfa: 0.25 }, KK); if (r) hoyry(c, r.suu, V.AT.tau(t), 1, Hm.korkeus, 1); }
  });
}

const kortti = teeKortti({
  id: 'k21', otsikko: 'Itsenäisyyspäivä', paletti: { tausta: '#0B1022' },
  valo: VALO, horisontti: HOR, vesiraja: VR,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
