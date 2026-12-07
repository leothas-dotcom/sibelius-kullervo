// k07 "Tunturi · ruska" – postikortti 7 (teema 5, ylpeys). Kirjasto: visual/kortti.js + kohtaukset/tunturi.js.
// Lapin tunturin laki syyskuussa, matala aurinko vasemmalla, kaukana sininen tunturijono. Hän nousee viimeiset metrit
// laelle, seisoo leveästi ja huutaa ilosta; alhaalla porotokka virtaa rinnettä; kolme poroa nostaa päänsä häntä kohti.
// Käyttö: visual/index.html?kohtaus=k07
//
// ANKKURITAULUKKO (CLAUDE.md 1)
//   näkyvä asia / liike                          | cue / kanava                                   | aikavakio
//   kortti reunuksineen                          | paatos (jakso, alku) .. korkea_askel_016        | –
//   kamera sisään (reunus häipyy)                | korkea_askel_016                                | häivytys 2.2 s
//   nousu laelle pitkin askelin (paikka, askel)  | integroitu orkesteri_aanekkyys (S.voima m2 k1.5) | normitettu paatos .. tasanne_ff_001.alku
//   saapuu laelle, kävely -> leveä asento        | tasanne_ff_001.alku                             | 1.2 s
//   kamera alas ja lähelle: puolikuva alhaalta   | tasanne_ff_001.alku .. huippu                   | huippu = orkesteri_aanekkyys max tasanteessa
//   huuto ilosta (suu auki, leuka ylös)          | huippu (ennakko) .. tasanne_ff_001.loppu        | sisään 0.5 s, ulos 0.9 s
//   kamera nousee hänen ohitseen laen yli        | tasanne_ff_001.loppu .. aksentti_A_015          | smoothstep ankkurien välissä
//   porotokka virtaa rinnettä (paikka, askel)    | integroitu orkesteri_aanekkyys (jouset = maa)   | S.voima m3 k1
//   poro 1/2/3 pysähtyy ja nostaa päänsä         | aksentti_A_015 / _016 / _017                    | pysähdys 0.9 s ennen, pää 0.35 s ennen
//   aurinko laskee kohti tunturijonoa            | paatos .. dim_aalto_013.alku .. pudotus_002     | lineaarinen / smoothstep
//   tuuli: tukka, helma, pensaat, koivut         | orkesteri_aanekkyys (S.pehmea, S.voima jousi)   | viive helma 0.55, tukka 0.2 s
//   hengitys (rinta), katse                      | korkea (puhaltimet) S.pehmea                    | 0.2 / 1.0
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT, kavely, sekoitaAsento } from '../keho.js';
import { ILMEET } from '../hahmo.js';
import { maisema, poro, hahmoX, pensas, lakiY, tokkaY, LAKI, RINNE_D, PAL_RUSKA as P } from './tunturi.js';

const HAIVYTYS = 2.2, LEVEA = 1.2, HUUTO = { sisaan: 0.5, ulos: 0.9 };
const HAHMO_H = 220, ASKEL = 190;                         // hahmon korkeus viitetasolla; kävelysyklin (2 askelta) matka px
const REITTI = { x0: 1720, x1: LAKI.x + 10 };             // nousu oikealta rinteeltä laelle
const ZOOM = { nousu: 1.9, puoli: 7.0, yli: 2.0, loppu: 1.75 };
const PORO = { h: 46, n: 30, nopeus: 55, kohde: [560, 700, 830], pysahdys: 0.9, paa: 0.35 };
const HUUTO_ILME = { ...ILMEET.paatos, suuAukko: 0.95, leukaAlas: 0.75, suuLeveys: 0.35, suuKaari: 0.35, kulmaKurtistus: 0.2, kulmaSisa: 0.1, luomiAukko: 0.62, katseY: -0.45, poskiJannitys: 0.7 };

function valmistele(S) {
  const t0 = S.aikaAnkkurista('paatos');
  const tE = S.cue('korkea_askel_016').t;
  const ff = S.cue('tasanne_ff_001');
  let tH = ff.alku, aH = -1;
  for (let x = ff.alku; x <= ff.loppu; x += 0.05) { const a = S.kanava('orkesteri_aanekkyys', x); if (a > aH) { aH = a; tH = x; } }
  const dim = S.cue('dim_aalto_013'), tLoppu = S.cue('pudotus_002').t;
  const poroT = ['aksentti_A_015', 'aksentti_A_016', 'aksentti_A_017'].map((id) => S.cue(id).t);
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const eten = S.voima((t) => 0.25 + A(t), { massa: 2, kitka: 1.5 });
  const F = (t) => eten.paikka(t);
  const tokka = S.voima((t) => 0.2 + A(t), { massa: 3, kitka: 1 });
  const tuuliV = S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 });
  const tuuliH = S.pehmea('orkesteri_aanekkyys', 0.3, 1.2);
  const henki = S.pehmea('korkea', 0.2, 1.0);
  // erikoisporot: aikavääristys (hidastuu lineaarisesti nollaan pysähdyksessä), lähtöpaikka niin että pysähtyy kohteeseen
  const tau = (t, ts) => { const a = ts - PORO.pysahdys; if (t < a) return t; const u = Math.min(t - a, PORO.pysahdys); return a + u - (u * u) / (2 * PORO.pysahdys); };
  const x0P = poroT.map((ts, i) => PORO.kohde[i] - PORO.nopeus * tokka.paikka(tau(ts + 10, ts)));
  return { t0, tE, ff, tH, dim, tLoppu, poroT, F, tokka, tuuliV, tuuliH, henki, tau, x0P };
}

// hahmon paikka viitetasolla
function hahmo(t, V) {
  const u = clamp((V.F(t) - V.F(V.t0)) / Math.max(V.F(V.ff.alku) - V.F(V.t0), 1e-6), 0, 1);
  const g = (v) => v - (v > 0.8 ? (v - 0.8) ** 2 / 0.4 : 0);
  const x = lerp(REITTI.x0, REITTI.x1, g(u) / g(1));
  return { x, y: lakiY(x), u, v: (REITTI.x0 - x) / ASKEL };
}

function kamera(t, S, V) {
  const h = hahmo(t, V);
  const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
  const kehys = 1 - smooth(V.tE, V.tE + HAIVYTYS, t);
  const P0 = [960, 540];
  const P1 = [h.x - 120, h.y - HAHMO_H * 0.45];                       // nousu: hahmo ja rinne
  const P2 = [LAKI.x + 25, LAKI.y - HAHMO_H * 0.74];                   // puolikuva alhaalta (rinta ja kasvot)
  const P3 = [1010, 600], P4 = [1000, 595];                            // laen yli: tokka ja hän
  let zoom, x, y;
  const e1 = smooth(V.tE, V.ff.alku, t);
  zoom = lz(1, ZOOM.nousu, e1); x = lerp(P0[0], P1[0], e1); y = lerp(P0[1], P1[1], e1);
  if (t > V.ff.alku) { const e = smooth(V.ff.alku, V.tH, t); zoom = lz(ZOOM.nousu, ZOOM.puoli, e); x = lerp(P1[0], P2[0], e); y = lerp(P1[1], P2[1], e); }
  if (t > V.tH) zoom *= 1 + 0.05 * smooth(V.tH, V.ff.loppu, t);
  if (t > V.ff.loppu) { const e = smooth(V.ff.loppu, V.poroT[0], t); zoom = lz(ZOOM.puoli * 1.05, ZOOM.yli, e); x = lerp(P2[0], P3[0], e); y = lerp(P2[1], P3[1], e); }
  if (t > V.poroT[0]) { const e = smooth(V.poroT[0], V.tLoppu, t); zoom = lz(ZOOM.yli, ZOOM.loppu, e); x = lerp(P3[0], P4[0], e); y = lerp(P3[1], P4[1], e); }
  return { x, y, zoom, kehys };
}

function piirra(K, t, S, V) {
  const tuuliK = (viive) => clamp(0.2 + 1.1 * V.tuuliV.paikka(t - viive), -1, 1);
  const sunY = t < V.dim.alku ? lerp(470, 525, clamp((t - V.t0) / (V.dim.alku - V.t0), 0, 1)) : lerp(525, 592, smooth(V.dim.alku, V.tLoppu, t));
  const flow = V.tokka.paikka(t);

  maisema(K, t, P, {
    aurinko: { x: 430, y: sunY, r: 46 }, tuuli: tuuliK(0.6),
    tokka: (c, KK) => {
      // tokka: taustan porot virtaavat oikealle; kolme erikoisporoa lähimpänä
      for (let i = 0; i < PORO.n; i++) {
        const W = 3200, x = ((((((i + 0.6 * hash(i * 3.7)) / PORO.n) * W + PORO.nopeus * flow * (0.85 + 0.3 * hash(i * 1.3))) % W) + W) % W) - 1100;
        const y = tokkaY(x) - 30 + 45 * hash(i * 5.9);
        poro(c, KK, { x, y, h: PORO.h * (0.85 + 0.25 * hash(i * 2.2)), suunta: 1, vaihe: flow * 0.9 + hash(i * 7.1), paa: 0.25 + 0.15 * Math.sin(flow * 2 + i),
          vari: P.poro, valoVari: P.poroV, kaulus: P.kaulus, sarvi: P.sarvi, sorkka: P.sorkka });
      }
      V.poroT.forEach((ts, i) => {
        const tt = V.tau(t, ts), x = V.x0P[i] + PORO.nopeus * V.tokka.paikka(tt);
        const liike = 1 - smooth(ts - PORO.pysahdys, ts - 0.1, t);
        poro(c, KK, { x, y: tokkaY(x) + 22 + 10 * i, h: PORO.h * 1.1, suunta: 1, vaihe: V.tokka.paikka(tt) * 0.9 + 0.3 * i, liike,
          paa: lerp(0.3, 1, smooth(ts - PORO.paa, ts, t)), vari: P.poro, valoVari: P.poroV, kaulus: P.kaulus, sarvi: P.sarvi, sorkka: P.sorkka });
      });
    },
    laki: (c, KK) => {
      for (const [x, w, hh, s] of [[880, 120, 34, 1], [1560, 140, 40, 2], [1000, 80, 26, 3]]) pensas(c, KK, { x, y: lakiY(x) + 8, w, h: hh, siemen: s, taipuma: tuuliK(0.4), vari: P.pensas, valoVari: P.pensasV, oksa: P.oksa });
    },
  });

  // Kullervo
  K.taso(1, (c, KK) => {
    const h = hahmo(t, V);
    const kLev = smooth(V.ff.alku, V.ff.alku + LEVEA, t);
    const kv = kavely(h.v);
    const nouseva = { ...kv, s1: kv.s1 + 9, s2: kv.s2 + 5, kaula: kv.kaula + 4 };
    let a = kLev > 0 ? sekoitaAsento(nouseva, ASENNOT.leveasti, kLev) : nouseva;
    // huuto ilosta huipussa
    const huuto = smooth(V.tH - HUUTO.sisaan, V.tH, t) * (1 - smooth(V.ff.loppu, V.ff.loppu + HUUTO.ulos, t));
    const hk = 0.03 * V.henki(t);
    if (kLev > 0.5) a = { ...a, paa: a.paa - 14 * huuto, kaula: a.kaula - 6 * huuto, s2: a.s2 - 6 * huuto - 40 * hk };
    if (huuto > 0.01) a = { ...a, ilme: sekoitaIlme(ILMEET.paatos, HUUTO_ILME, huuto) };
    const lahi = smooth(V.ff.alku, V.tH, t) * (1 - smooth(V.ff.loppu, V.poroT[0], t));
    const w = (d) => 0.25 + 0.6 * V.tuuliH(t - d);
    hahmoX(c, KK, { x: h.x, y: h.y, korkeus: HAHMO_H, suunta: -1, asento: a, tuuli: w(0), tuuliHelma: w(0.55), tuuliTukka: w(0.2), alhaalta: 0.38 * lahi, varjoAlfa: 0.5 });
  });
  // lähin pensas hänen edessään (syvyys 0.9)
  K.taso(0.9, (c, KK) => pensas(c, KK, { x: 1150, y: lakiY(1150) + 16, w: 120, h: 40, siemen: 7, taipuma: tuuliK(0.3), vari: P.pensas, valoVari: P.pensasV, oksa: P.oksa }));
}

function sekoitaIlme(a, b, k) { const o = {}; for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) o[key] = lerp(a[key] ?? 0, b[key] ?? 0, k); return o; }

const kortti = teeKortti({
  id: 'k07', otsikko: 'Tunturi · ruska', paletti: P,
  valo: { kohti: [-0.92, -0.3], vari: '#FFE2B0', varjo: '#3B2F4A', heitto: [0.75, 0.12], reuna: 0.6, savy: 0.14 },
  horisontti: 640, vesiraja: 760,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
