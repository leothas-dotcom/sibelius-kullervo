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
//   kortti taskusta rinnalle, hän kirjoittaa korttiin (teko 1) | dim_aalto_046.alku .. paateema_hyppy_5 (kirjoitusliike: orkesteri_aanekkyys S.voima) | 1.6 s nosto
//   hän lähtee kävelemään pois (teko 3)           | dim_aalto_048.alku .. hiljaisuus_013.alku (reunuksen keskelle) | tasainen vauhti, liikkeellelähtö tau 0.8 s
//   jäljet (jalkineen muotoiset, kuun valo vasemmalta) | hänen x-paikkansa                      |
//   lapsen käsi heiluu hiljaa                     | orkesteri_aanekkyys (S.voima)              | massa 0.5 kitka 1
// VALO (13b): kuu ylhäällä vasemmalla (kiekko x 330) = ainoa heittovarjon lähde, varjot oikealle; lähimmän palavan ikkunan lämmin valo vain
//   hahmon sävynä oikealta (savy kasvaa palavien ikkunoiden mukana, ei omaa varjoa).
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
import { korttiKuvaKehoon } from './kortti_esine.js';

const VALO = { kohti: [-0.85, -0.35], vari: '#C9D8F0', varjo: '#2A3560', heitto: [0.5, 0.1], reuna: 0.45, savy: 0.3 };
const REUNA = 1920 * 0.04;

function valmistele(S) {
  const c = (id) => S.cue(id), AT = aikataulu(S);
  const fF = S.teemaEsiintymat('aihe_F').find((e) => e.id === 'aihe_F_4');
  const h5 = S.teemaEsiintymat('paateema_hyppy').find((e) => e.id === 'paateema_hyppy_5');
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const lepatus = S.voima((t) => 0.4 + A(t), { massa: 0.5, kitka: 1 });
  const taso = S.pehmea('orkesteri_aanekkyys', 0.4, 2.0);
  const V0 = {
    AT, fF, h5, lepatus, taso, tA: c('hiljaisuus_008').t,
    tA072: c('aksentti_A_072').t, tA075: c('aksentti_A_075').t, tA078: c('aksentti_A_078').t,
    tKortti: c('cresc_aalto_057').t, tLuukku: c('aksentti_B_256').t, tLapsi: c('cresc_aalto_058').t, tKasi: c('aksentti_B_258').t,
    tKehys: c('aksentti_A_076').t, tH11: c('hiljaisuus_011').t,
    tK1: c('dim_aalto_046').t, tH13: c('hiljaisuus_013').t,
  };
  // oma poistumiskäyrä: reunuksen keskelle (x = 1920 + REUNA/2) tasan hiljaisuus_013.alku:ssa, tasainen vauhti kitkalla liikkeelle
  const TAU = 0.8, X2 = HAHMO.xPortaat, tL = AT.tLahto, dT = V0.tH13 - tL;
  const Vx = (1920 + REUNA / 2 - X2) / (dT - TAU * (1 - Math.exp(-dT / TAU)));
  V0.poistuX = (t) => { const u = Math.max(0, t - tL); return X2 + Vx * (u - TAU * (1 - Math.exp(-u / TAU))); };
  return V0;
}

function kamera(t, S, V) {
  const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
  const D = HAHMO.D, hy = yS(D) - HAHMO.korkeus * 0.93;
  const e1 = smooth(V.tA, V.tA072, t);
  let zoom = lz(2.79, 1.65, e1), x = lerp(1492, 1330, e1), y = lerp(696, 640, e1);
  zoom *= 1 + 0.06 * smooth(V.tA072, V.h5.alku, t);
  const e2 = smooth(V.h5.alku, V.h5.alku + 1.8, t);                          // viimeinen puolikuva katseen nostossa
  if (e2 > 0) { zoom = lz(zoom, 3.3, e2); x = lerp(x, 1440, e2); y = lerp(y, 540 + (hy - 540) * D + 53, e2); }   // pää yläkolmannekseen, W6 taustalla
  const u = clamp((t - V.tA075) / (V.tH11 - V.tA075), 0, 1), e3 = u * u * (3 - 2 * u);   // vetäytyy, hidastuu kitkalla
  if (u > 0) { zoom = lz(zoom, 1, e3); x = lerp(x, 960, e3); y = lerp(y, 540, e3); }
  const kehys = smooth(V.tKehys, V.tH11, t);   // reunus palaa kameran vetäytyessä, ennen kuin hän astuu sen yli
  return { x, y, zoom, kehys };
}

function asento(t, V) {
  const x = V.poistuX(t), liikkuu = smooth(V.AT.tLahto, V.AT.tLahto + 1.2, t);
  let a = sekoitaAsento(ISTUU, ASENNOT.seisoo, smooth(V.fF.alku, V.fF.loppu, t));
  const nousu = smooth(V.h5.alku - 0.3, V.h5.alku + 1.2, t) * (1 - smooth(V.h5.loppu - 0.2, V.h5.loppu + 0.8, t));
  const lasku = smooth(V.h5.loppu - 0.2, V.h5.loppu + 1.0, t) * (1 - smooth(V.tKortti - 0.5, V.tKortti + 0.3, t));
  // kortti: ylös taskusta rinnalle (dim_aalto_046), kirjoitusliike (paateema_hyppy_5 asti), sitten luukulle (cresc_aalto_057 .. aksentti_B_256)
  const kv0 = 0.78 * smooth(V.tK1, V.tK1 + 1.6, t) + 0.22 * smooth(V.tKortti, V.tLuukku - 0.15, t);
  const kirj = smooth(V.tK1 + 1.8, V.tK1 + 2.6, t) * (1 - smooth(V.h5.alku - 0.5, V.h5.alku, t));
  const kv = kv0 * (1 + 0.05 * kirj * Math.sin(V.lepatus.paikka(t) * 9)) * (1 - smooth(V.tLuukku + 0.2, V.tLuukku + 1.4, t));
  if (kv > 0) a = sekoitaAsento(a, { ...TOIMINNOT.kortti(kv), kortti: t < V.tLuukku ? 1 : 0 }, smooth(V.tK1 - 0.3, V.tK1 + 0.5, t) * (1 - smooth(V.tLuukku + 0.2, V.tLuukku + 1.4, t)));
  a = { ...a, nousu, lasku, paino: 0.25 * smooth(V.fF.alku, V.fF.loppu, t) * (1 - nousu) };
  if (liikkuu > 0) a = sekoitaAsento(a, { ...kavely((x - HAHMO.xPortaat) / (2 * ASKEL)), paino: 0.3 }, liikkuu);
  return a;
}

// jalanjäljet: jalkineen muotoinen painuma lumeen, vasen/oikea vuorotellen; kuu vasemmalta ylhäältä -> valoisa reuna vasemmalla ylhäällä, varjo oikealla alhaalla
function oma(c, x0, x1) {
  const y = yS(HAHMO.D) + 3, a = Math.min(x0, x1), b = Math.max(x0, x1);
  for (let x = Math.ceil(a / ASKEL) * ASKEL; x <= b; x += ASKEL) {
    const i = Math.round(x / ASKEL), py = y + (i % 2 ? 4 : -3);
    c.fillStyle = 'rgba(70,92,150,0.5)'; c.beginPath(); c.ellipse(x + 1, py + 1, 12, 3.6, 0, 0, 2 * Math.PI); c.fill();            // painuma
    c.fillStyle = 'rgba(150,168,214,0.55)'; c.beginPath(); c.ellipse(x + 3, py + 1.6, 9, 2.4, 0, 0, 2 * Math.PI); c.fill();         // pohja varjossa
    c.strokeStyle = 'rgba(240,246,255,0.85)'; c.lineWidth = 1.4; c.beginPath(); c.ellipse(x, py, 12, 3.6, 0, Math.PI * 0.85, Math.PI * 1.55); c.stroke();   // kuun valo reunalla
  }
}

function piirra(K, t, S, V) {
  const ikk = V.AT.ikkunat(t);
  const palavat = Object.entries(ikk).filter(([id]) => id !== LAPSI).reduce((s, [, v]) => s + v.pala, 0) / 7;
  const lapsi = { nakyy: smooth(V.tLapsi, V.tLapsi + 1.0, t), kasi: smooth(V.tKasi, V.tKasi + 0.8, t) * (0.9 + 0.1 * Math.sin(V.lepatus.paikka(t) * 3)) };
  const x = V.poistuX(t), kehys = kamera(t, S, V).kehys;
  const luukku = t > V.tLuukku ? Math.exp(-(t - V.tLuukku) / 0.25) * Math.abs(Math.cos((t - V.tLuukku) * 14)) : 0;
  const T = {
    ikkunat: ikk, liekki: V.lepatus.paikka(t), lapsi, luukku,
    lippu: { tuuli: 0.12 + 0.15 * V.taso(t), vaihe: V.lepatus.paikka(t) * 0.4, isku: 0 },
    savu: V.lepatus.paikka(t) * 0.2, tuuli: 0.2 + 0.3 * V.taso(t), tuike: 0.4,
    jaljet: [],
    hoyry: { tau: V.AT.tau(t), voima: 1 },
  };
  const ulkona = x > 1920 - HAHMO.korkeus * 0.3;                            // reunan yli: piirretään leikkeen ulkopuolelle
  const Hm = {
    x, y: yS(HAHMO.D), D: HAHMO.D, korkeus: HAHMO.korkeus, suunta: 1, asento: asento(t, V), tuuli: 0.15 + 0.2 * V.taso(t),
    savyKohti: [1, -0.15], savyValo: '#FFB45E', savyVarjo: '#34477F', savy: 0.12 + 0.35 * palavat, jako: 0.1,
    korttiKuva: korttiKuvaKehoon({ valittu: 0, kaydyt: [1, 2, 3, 4, 5, 6, 7], kuluma: 0.7, vari: 'talvi' }),
    kortinPudotus: t >= V.tLuukku ? t - V.tLuukku : null,
  };
  if (!ulkona) T.hahmo = Hm;
  const taso0 = K.taso;   // jäljet omana kerroksenaan (hahmotason maa, D 0.93)
  K.taso = function (D, f) { taso0.call(K, D, f); if (D === 0.93) taso0.call(K, 0.93, (c) => { oma(c, V.AT.X0, V.AT.X2 - 20); oma(c, V.AT.X2 + 20, Math.min(x - 15, 1920 + 40)); }); };
  try { piirraKatu(K, t, T); } finally { K.taso = taso0; }
  if (ulkona || x > 1900) yliReunan(K, kehys, (c) => {
    const KK = { ...K, valo: K.valo };
    // jäljet reunuksella: kuvan reunasta reunuksen loppuun
    oma(c, 1920 + ASKEL * 0.5, Math.min(x - 15, 1920 + REUNA - 6));
    if (ulkona) { const r = hahmo(c, { ...Hm, varjoAlfa: 0.25 }, KK); if (r) hoyry(c, r.suu, V.AT.tau(t), 1, Hm.korkeus, 1); }
  });
}

const kortti = teeKortti({
  id: 'k21', otsikko: 'Itsenäisyyspäivä', paletti: { tausta: '#0B1022' },
  valo: VALO, horisontti: HOR, vesiraja: VR,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
