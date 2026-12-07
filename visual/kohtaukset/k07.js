// VALO (13b): matala aurinko kuvassa vasemmalla (ruutu x~430, y 470->592, laskee jonon reunalle); kaikki varjot lankeavat oikealle ja hieman alas (valo.heitto [0.75,0.12]), kirkas ilta, terävä varjo.
// k07 "Tunturi · ruska" – versio 3 (käsikirjoitus v3 K07). Kirjasto: visual/kortti.js + kohtaukset/tunturi.js + kortti_esine.js.
// Miljöö, värit ja kamera-ajatus ennallaan; muuttunut on se, mitä hän TEKEE.
// KEVYT LOHKO (paatos .. matala_askel_009): hän JUOKSEE ylös rinnettä, vaivaiskoivun lehdet värisevät (tremolo), riekko lähtee lentoon
// (korkea_askel_016, siivet lyövät ylös-alas). TUMMA LOHKO (matala_askel_009 ->): laki, hän leveässä asennossa alhaalta nähtynä, porotokka
// virtaa rinnettä. KORTTIRITUAALI (aksentti_B_053 .. aksentti_B_055): lähikuva käsistä ja kortista, peukalo siirtyy ruutuun 4 (tunturi),
// kortti koholla koko maisemaa vasten (sama sommitelma), kortti laskee ja taskuun. HUUTO (tasanne_ff_001: huippu): suu auki, kaiku.
// aksentti_A_015–017: kolme poroa nostaa päänsä yksi kerrallaan, hän nyökkää kutakin kohti. Aurinko laskee kohti tunturijonoa (dim_aalto_013 ->);
// pudotus_002 on K08:n ensimmäinen hetki (kohtausraja): K07 päättyy auringon ollessa jonon reunalla, ja K08 jatkaa putoamisesta samasta y:stä.
// Käyttö: visual/index.html?kohtaus=k07
//
// ANKKURITAULUKKO (CLAUDE.md 1; kolmas sarake = aikavakio / muoto)
//   näkyvä asia / liike                          | cue / kanava                                      | aikavakio
//   -- viisi musiikkikerrosta (käsikirjoitus 3.4) --
//   1 PULSSI: juoksun askelkierto (paikka/askel) | integroitu orkesteri_aanekkyys (S.voima m2 k1.5)  | askel = kuljettu matka (D = 8/3 * ankkuroituneen jalan matka)
//             kortin peukalon siirto ruutuun 4   | tahdin_alut (ensimmäinen >= aksentti_B_053+1 s)   | 0.6 s smoothstep, painallus 0.4 s
//             kaiun renkaat (yksi per isku)      | iskut >= huippu (3 ensimmäistä)                   | rengas 1.6 s
//   2 MELODIA: hengitys, katse ja pää huudossa   | korkea (puhaltimet) S.pehmea 0.2/1.0; huippu = orkesteri_aanekkyys max tasanteessa | 0.2 / 1.0 s
//   3 BASSO/maa: porotokka virtaa rinnettä        | integroitu orkesteri_aanekkyys (jouset = maa)     | S.voima m3 k1
//             leveä asento, kamera alas          | matala_askel_009 (matala sisään)                  | asento 1.2 s, kamera smoothstep -> aksentti_B_053
//   4 SOITIN: huilu+tremolo = lehtien väre       | tremolo (ohjaus), vaimenee matala_askel_009:ssä    | S.pehmea 0.05/0.3; väreen vaihe S.voima(tremolo) kerroin 110
//             huilu = riekko lähtee lentoon      | korkea_askel_016 (korkea sisään); siipien lyönti: S.voima(korkea) | siipi vaihe = 65 * ∫korkea
//             sellot/torvet = tumma lohko        | matala_askel_009 (matala +15 dB), kaiku = torven ääni (kayratorvet-kanava ~0, ei käytetä)
//   5 PIDETYT/sisääntulot: leveä asento pitää     | tasanne_ff_001 alku..loppu (huuto), kortti sisäkuva = aksentti_B_053 (sisääntulo), korkea_askel_017 (sisään)
//   -- yksittäiset --
//   nousu laelle, jarrutus (nopeus jatkuva)       | integroitu orkesteri_aanekkyys, normitettu paatos .. matala_askel_009 | g(): loppu 20 % hidastuu nollaan
//   juoksu -> leveä asento                         | matala_askel_009                                  | 1.2 s
//   kortti nousee taskusta rintaan                | aksentti_B_053 (ennen)                            | 1.1 s päättyy 0.2 s ennen
//   leikkaus lähikuvaan, kortti nousee            | aksentti_B_053                                    | nousu 0.8 s
//   kortti laskee, leikkaus takaisin              | aksentti_B_054 .. aksentti_B_055                  | 0.9 s
//   kortti taskuun                                | aksentti_B_055 -> +1.4 s                          | smoothstep
//   rinta aukeaa, leuka ylös (ennakko)            | tasanne_ff_001.alku+0.4 .. huippu                  | smoothstep; ulos tasanteen lopussa 1.2 s
//   huuto: suu auki, pää taakse                   | huippu (ennakko 0.5 s) .. tasanne_ff_001.loppu    | sisään 0.5 s, ulos 0.9 s
//   kamera: puolikuva alhaalta                    | tasanne_ff_001.alku .. huippu                      | smoothstep
//   kamera nousee laen yli                        | tasanne_ff_001.loppu .. aksentti_A_015             | smoothstep
//   katse alas tokkaan                            | tasanne_ff_001.loppu+0.5 .. aksentti_A_015-0.35   | smoothstep
//   poro 1/2/3 pysähtyy ja nostaa päänsä          | aksentti_A_015 / _016 / _017                       | pysähdys 0.9 s ennen, pää 0.35 s ennen
//   hän nyökkää kutakin poroa kohti               | aksentti_A_015 / _016 / _017 (S.ennakoi)           | 0.35 ennen / 0.9 jälkeen
//   katse nousee aurinkoon                        | aksentti_A_017 .. pudotus_002                      | smoothstep
//   aurinko laskee kohti tunturijonoa             | paatos .. dim_aalto_013.alku .. pudotus_002        | lineaarinen / smoothstep
//   tuuli: tukka, helma, pensaat, koivut          | orkesteri_aanekkyys (S.pehmea, S.voima jousi)      | viive helma 0.55, tukka 0.2 s
// Diskreettien tekojen väli: pisin n. 2.2 s (181.7 katse alas -> 183.55 nyökkäys; muuten jatkuvaa liikettä). Ei yli 4 s.
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT, TOIMINNOT, kavely, sekoitaAsento } from '../keho.js';
import { ILMEET } from '../hahmo.js';
import { piirraKortinKadet, piirraKorttiEsine, korttiKuvaKehoon, ruudunKeski, KORTTI_SUHDE } from './kortti_esine.js';
import { maisema, poro, hahmoX, pensas, lakiY, tokkaY, LAKI, RINNE_D, PAL_RUSKA as P } from './tunturi.js';

const KORTTI_D = 0.0124;                                  // päällyskerroksen avain (sisäkuva), kuten k02
const LEVEA = 1.2, HUUTO = { sisaan: 0.5, ulos: 0.9 };
const HAHMO_H = 220, PH = HAHMO_H / 7.5;                   // hahmon korkeus viitetasolla; pään mitta px
const REITTI = { x0: 2000, x1: LAKI.x + 10 };             // nousu oikealta rinteeltä laelle
const ZOOM = { juoksu0: 1.2, juoksu1: 1.7, keski: 2.6, puoli: 7.0, yli: 2.0, loppu: 1.75 };
const PORO = { h: 46, n: 30, nopeus: 55, kohde: [560, 700, 830], pysahdys: 0.9, paa: 0.35 };
const HUUTO_ILME = { ...ILMEET.paatos, huuto: 0.8, suuAukko: 0.95, leukaAlas: 0.75, suuLeveys: 0.35, suuKaari: 0.35, kulmaKurtistus: 0.1, kulmaSisa: 0.1, luomiAukko: 0.7, katseY: -0.1, poskiJannitys: 0, alaluomiJannitys: 0, leuanTyonto: 0, nyokkays: 0 };
const JUOKSU_ILME = { ...ILMEET.paatos, suuAukko: 0.22, suuKaari: 0.2, kulmaKurtistus: 0.1, katseY: -0.15 };
const LINTU = { kupu: '#F1E7D4', kupuV: '#C9B79B', selka: '#6B4A38', selkaV: '#4A3329', pyrsto: '#2E2428', nokka: '#2A2228', silma: '#1E1A20' };
const KAIKU = { kesto: 1.6, nopeus: 26, r0: 4 };         // renkaan lähtösäde ja nopeus (viitetason px/s; puolikuvassa zoom ~7)
const SIIPI = { kerroin: 65, kulma0: 175, ala: 240, ylos: 110 };   // siiven suunta asteina: lepo 175 (taakse), ylös 110, alas 240

// ---------------- juoksusykli (keho.js:n kavely ei riitä: ei lentovaihetta, kädet suorina) ----------------
const DR = Math.PI / 180;
const rotp = (a, t) => [a[0] * Math.cos(t) - a[1] * Math.sin(t), a[0] * Math.sin(t) + a[1] * Math.cos(t)];
const KANTA = [-0.24, -0.28], PAKIA = [0.55, -0.28];
const tasaJ = (x) => [x, 0.28, 0];
const kantaJ = (x, k) => { const p = rotp(KANTA, -k * DR); return [x - p[0], -p[1], k]; };
const pakaJ = (x, k) => { const p = rotp(PAKIA, -k * DR); return [x - p[0], -p[1], k]; };
const ilmaJ = (x, y, k) => [x, y, k];
// neljä avainta 1/8 välein (isku, puristus, työntö, irtoaminen); keyt 4..7 peilattu. Ankkuroituneen jalan nilkka liikkuu tasaisesti
// 1.109 -> -1.391 pään mittaa kolmessa välissä (3/8 sykliä), joten askelen pituus = nopeus * sykli ja jalat eivät liu'u.
const JK = [
  { ly: 3.95, s1: 9, s2: 12, kaula: 2, paa: -3, vE: [-45, 88, 6], vT: [40, 96, 0], jE: kantaJ(0.95, -15), jT: ilmaJ(-1.5, 1.0, 62) },
  { ly: 3.70, s1: 11, s2: 13, kaula: 2, paa: -3, vE: [-32, 86, 6], vT: [28, 92, 0], jE: tasaJ(0.276), jT: ilmaJ(-0.3, 1.75, 70) },
  { ly: 4.00, s1: 10, s2: 12, kaula: 2, paa: -3, vE: [0, 86, 4], vT: [0, 90, 0], jE: ilmaJ(-0.558, 0.38, 14), jT: ilmaJ(1.2, 1.75, 30) },
  { ly: 4.30, s1: 9, s2: 11, kaula: 2, paa: -3, vE: [32, 90, 4], vT: [-28, 90, 0], jE: pakaJ(-1.15, 40), jT: ilmaJ(1.55, 1.1, 5) },
];
const JUOKSU_D = (JK[0].jE[0] - JK[3].jE[0]) * (8 / 3) * PH;      // px per sykli (kaksi askelta)
const peilaaK = (a) => ({ ...a, jE: a.jT, jT: a.jE, vE: a.vT, vT: a.vE });
function juoksu(v) {
  const w = (((v % 1) + 1) % 1) * 8, i = Math.floor(w), f = w - i;
  const avain = (j) => { const jj = j % 8, a = JK[jj % 4]; return { ...ASENNOT.kavely_kontakti, kE: 1, kT: 1, olat: 0.05, ...(jj < 4 ? a : peilaaK(a)) }; };
  return sekoitaAsento(avain(i), avain(i + 1), f);
}

function valmistele(S) {
  const ta = (id) => { const c = S.cue(id); return c.t ?? c.alku; };
  const t0 = S.aikaAnkkurista('paatos');
  const tM = ta('matala_askel_009'), tR = ta('korkea_askel_016');
  const tB = ta('aksentti_B_053'), tUp = ta('aksentti_B_054'), tCE = ta('aksentti_B_055');
  const tBar = (S.ev.tahdin_alut || []).find((x) => x >= tB + 1.0) ?? tB + 1.3;
  const ff = S.cue('tasanne_ff_001');
  let tH = ff.alku, aH = -1;
  for (let x = ff.alku; x <= ff.loppu; x += 0.05) { const a = S.kanava('orkesteri_aanekkyys', x); if (a > aH) { aH = a; tH = x; } }
  const dim = S.cue('dim_aalto_013'), tLoppu = S.cue('pudotus_002').t;
  const poroT = ['aksentti_A_015', 'aksentti_A_016', 'aksentti_A_017'].map(ta);
  const kaikuT = (S.ev.iskut || []).filter((x) => x >= tH).slice(0, 3);
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const eten = S.voima((t) => 0.25 + A(t), { massa: 2, kitka: 1.5 });
  const F = (t) => eten.paikka(t);
  const tokka = S.voima((t) => 0.2 + A(t), { massa: 3, kitka: 1 });
  const tuuliV = S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 });
  const tuuliH = S.pehmea('orkesteri_aanekkyys', 0.3, 1.2);
  const henki = S.pehmea('korkea', 0.2, 1.0);
  const trem = S.pehmea('tremolo', 0.05, 0.3);
  const tremV = S.voima('tremolo', { massa: 0.05, kitka: 1, kerroin: 110 });
  const siipiV = S.voima('korkea', { massa: 0.05, kitka: 1, kerroin: SIIPI.kerroin });
  // erikoisporot: aikavääristys (hidastuu lineaarisesti nollaan pysähdyksessä), lähtöpaikka niin että pysähtyy kohteeseen
  const tau = (t, ts) => { const a = ts - PORO.pysahdys; if (t < a) return t; const u = Math.min(t - a, PORO.pysahdys); return a + u - (u * u) / (2 * PORO.pysahdys); };
  const x0P = poroT.map((ts, i) => PORO.kohde[i] - PORO.nopeus * tokka.paikka(tau(ts + 10, ts)));
  const V = { t0, tM, tR, tB, tUp, tCE, tBar, ff, tH, dim, tLoppu, poroT, kaikuT, F, tokka, tuuliV, tuuliH, henki, trem, tremV, siipiV, tau, x0P,
    piilossa: (t) => t >= tB && t < tCE };
  V.linnunX = hahmo(tR, V).x - 190;                          // riekko istuu pensaassa polun varrella, noin 190 px hänen edessään lähdön hetkellä
  return V;
}

// hahmon paikka viitetasolla
function hahmo(t, V) {
  const u = clamp((V.F(t) - V.F(V.t0)) / Math.max(V.F(V.tM) - V.F(V.t0), 1e-6), 0, 1);
  const g = (v) => v - (v > 0.8 ? (v - 0.8) ** 2 / 0.4 : 0);
  const x = lerp(REITTI.x0, REITTI.x1, g(u) / g(1));
  return { x, y: lakiY(x), u, v: (REITTI.x0 - x) / JUOKSU_D };
}
const nopeus = (t, V) => Math.abs(hahmo(t + 0.03, V).x - hahmo(t - 0.03, V).x) / 0.06;   // px/s

function kamera(t, S, V) {
  const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
  if (V.piilossa(t)) return { x: 960, y: 540, zoom: 1.04, kehys: 0 };          // leikkaus lähikuvaan: laaja kuva taustalla (sama näkymä kuin ruudun 4 kuva)
  const h = hahmo(t, V);
  const xL = REITTI.x1, yL = lakiY(xL);
  const Pf = [h.x - 150, h.y - HAHMO_H * 0.5];                             // juoksu: hahmo ja rinne
  const Pk = [xL - 60, yL - HAHMO_H * 0.55];                               // keskikuva alhaalta (rinta ja jalat)
  const P2 = [LAKI.x + 25, LAKI.y - HAHMO_H * 0.74];                       // puolikuva (rinta ja kasvot)
  const P3 = [1010, 600], P4 = [1000, 595];                                // laen yli: tokka ja hän
  const drift = 1 + 0.06 * smooth(V.tM, V.ff.alku, t);
  const eB = smooth(V.tM, V.tB, t);
  let zoom, x, y;
  if (t < V.tM) { const e = smooth(V.t0, V.tM, t); zoom = lz(ZOOM.juoksu0, ZOOM.juoksu1, e); x = Pf[0]; y = Pf[1]; }
  else { zoom = lz(ZOOM.juoksu1, ZOOM.keski, eB) * drift; x = lerp(Pf[0], Pk[0], eB); y = lerp(Pf[1], Pk[1], eB); }
  if (t > V.ff.alku) { const e = smooth(V.ff.alku, V.tH, t); zoom = lz(ZOOM.keski * 1.06, ZOOM.puoli, e); x = lerp(Pk[0], P2[0], e); y = lerp(Pk[1], P2[1], e); }
  if (t > V.tH) zoom *= 1 + 0.05 * smooth(V.tH, V.ff.loppu, t);
  if (t > V.ff.loppu) { const e = smooth(V.ff.loppu, V.poroT[0], t); zoom = lz(ZOOM.puoli * 1.05, ZOOM.yli, e); x = lerp(P2[0], P3[0], e); y = lerp(P2[1], P3[1], e); }
  if (t > V.poroT[0]) { const e = smooth(V.poroT[0], V.tLoppu, t); zoom = lz(ZOOM.yli, ZOOM.loppu, e); x = lerp(P3[0], P4[0], e); y = lerp(P3[1], P4[1], e); }
  return { x, y, zoom, kehys: 0 };
}

// riekko: litteä julistemuoto, sivusta. x, y = vartalon keskipiste, koko px (vartalon pituus), suunta -1 = vasemmalle, nousu = ruumiin kallistus (rad, + ylös),
// siipi -1..1 (+1 ylös), istuu 0..1 (siivet kiinni, kyyhöttää)
function riekko(c, o) {
  const { x, y, koko, suunta = -1, nousu = 0, siipi = 0, istuu = 0 } = o;
  c.save(); c.translate(x, y); c.scale(suunta * koko, koko); c.rotate(-nousu);
  const el = (cx, cy, rx, ry, vari, rot = 0) => { c.fillStyle = vari; c.beginPath(); c.ellipse(cx, cy, rx, ry, rot, 0, 2 * Math.PI); c.fill(); };
  const poly = (pts, vari) => { c.fillStyle = vari; c.beginPath(); pts.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.closePath(); c.fill(); };
  const theta = (istuu > 0.5 ? SIIPI.kulma0 : lerp(SIIPI.kulma0, siipi >= 0 ? SIIPI.ylos : SIIPI.ala, Math.abs(siipi))) * DR;
  const siipiP = (vari, vari2, k) => {
    c.save(); c.translate(0.05, -0.1); c.rotate(-theta); c.scale(k * 1.35, k * 1.35);
    poly([[0, -0.14], [0.5, -0.2], [1.0, -0.05], [0.92, 0.06], [0.5, 0.16], [0, 0.14]], vari);
    poly([[0.62, -0.17], [1.0, -0.05], [0.92, 0.06], [0.6, 0.14]], vari2);     // kärjen tumma
    c.restore();
  };
  if (!istuu) siipiP('#7A5A44', LINTU.selkaV, 0.9);                          // kaukosiipi (tumma, takana)
  poly([[-0.42, -0.1], [-0.98, -0.06], [-0.92, 0.12], [-0.42, 0.16]], LINTU.pyrsto);   // pyrstö
  el(0, 0, 0.55, 0.33, LINTU.kupu);                                            // vartalo (vaalea maha)
  c.save(); c.beginPath(); c.ellipse(0, 0, 0.55, 0.33, 0, 0, 2 * Math.PI); c.clip();
  c.fillStyle = LINTU.selka; c.beginPath(); c.moveTo(-0.7, -0.5); c.lineTo(0.7, -0.5); c.lineTo(0.7, -0.06); c.quadraticCurveTo(0, 0.04, -0.7, -0.14); c.fill();
  c.restore();
  el(0.58, -0.2, 0.17, 0.15, LINTU.selka);                                     // pää
  poly([[0.72, -0.24], [0.9, -0.18], [0.72, -0.14]], LINTU.nokka);
  el(0.64, -0.23, 0.028, 0.028, LINTU.silma);
  if (istuu) {   // siipi laskostettuna selän päällä
    poly([[0.25, -0.2], [-0.35, -0.24], [-0.5, -0.08], [0.1, -0.02]], LINTU.kupuV);
  } else {
    el(0.0, 0.33, 0.1, 0.05, LINTU.pyrsto);                                    // jalat piilossa höyhenissä: vain tumma pilkku
    siipiP('#B8946C', LINTU.selka, 1.0);                                      // lähisiipi
  }
  c.restore();
}

const sekoitaIlme = (a, b, k) => { const o = {}; for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) o[key] = lerp(a[key] ?? 0, b[key] ?? 0, k); return o; };

function piirra(K, t, S, V) {
  const tuuliK = (viive) => clamp(0.2 + 1.1 * V.tuuliV.paikka(t - viive), -1, 1);
  const sunY = t < V.dim.alku ? lerp(470, 525, clamp((t - V.t0) / (V.dim.alku - V.t0), 0, 1)) : lerp(525, 592, smooth(V.dim.alku, V.tLoppu, t));
  const flow = V.tokka.paikka(t);
  const kevyt = 1 - smooth(V.tM - 0.2, V.tM + 0.8, t);                                    // kevyt lohko: huilu ja tremolo
  const varina = kevyt * clamp(V.trem(t) * 2.2, 0, 1), varVaihe = V.tremV.paikka(t);
  const tuuliV = tuuliK(0.4);
  const h = hahmo(t, V);

  // tummat laikut ovat irrallisia "varjoja" ilman heittäjää: nollataan (valo/varjo tulee vain heittoVarjosta)
  maisema(K, t, { ...P, lakiLaikku: 'rgba(0,0,0,0)', rinneLaikku: 'rgba(0,0,0,0)' }, {
    aurinko: { x: 430, y: sunY, r: 46 }, tuuli: tuuliK(0.6),
    tokka: (c, KK) => {
      // tokka: taustan porot virtaavat oikealle; kolme erikoisporoa lähimpänä
      // jokainen poro heittää oman siluettivarjonsa (sama heitto kuin hahmolla), ennen poroa
      const poroVarjolla = (o) => {
        const MU = '#000';
        K.heittoVarjo(c, { x: o.x, y: o.y, voima: 0.8, kehys: [o.x - 1.4 * o.h, o.y - 2.3 * o.h, o.x + 1.4 * o.h, o.y + 2] },
          (b) => poro(b, KK, { ...o, vari: MU, valoVari: MU, kaulus: MU, sarvi: MU, sorkka: MU }));
        poro(c, KK, o);
      };
      for (let i = 0; i < PORO.n; i++) {
        const W = 3200, x = ((((((i + 0.6 * hash(i * 3.7)) / PORO.n) * W + PORO.nopeus * flow * (0.85 + 0.3 * hash(i * 1.3))) % W) + W) % W) - 1100;
        const y = tokkaY(x) - 30 + 45 * hash(i * 5.9);
        poroVarjolla({ x, y, h: PORO.h * (0.85 + 0.25 * hash(i * 2.2)), suunta: 1, vaihe: flow * 0.9 + hash(i * 7.1), paa: 0.25 + 0.15 * Math.sin(flow * 2 + i),
          vari: P.poro, valoVari: P.poroV, kaulus: P.kaulus, sarvi: P.sarvi, sorkka: P.sorkka });
      }
      V.poroT.forEach((ts, i) => {
        const tt = V.tau(t, ts), x = V.x0P[i] + PORO.nopeus * V.tokka.paikka(tt);
        const liike = 1 - smooth(ts - PORO.pysahdys, ts - 0.1, t);
        poroVarjolla({ x, y: tokkaY(x) + 22 + 10 * i, h: PORO.h * 1.1, suunta: 1, vaihe: V.tokka.paikka(tt) * 0.9 + 0.3 * i, liike,
          paa: lerp(0.3, 1, smooth(ts - PORO.paa, ts, t)), vari: P.poro, valoVari: P.poroV, kaulus: P.kaulus, sarvi: P.sarvi, sorkka: P.sorkka });
      });
    },
    laki: (c, KK) => {
      // riekko pensaassa polun varrella: kyyhöttää, kunnes korkea_askel_016; sitten lentää vasemmalle ylös (nopeus jatkuva: eksponentiaalinen kiihtyvyys)
      const ux = t - V.tR, tauL = 0.45, ty = 0.7;
      const xr = V.linnunX, yr = lakiY(xr) - 11;
      if (ux < 0) riekko(c, { x: xr, y: yr, koko: 36, istuu: 1 });
      else {
        const s = (u, tc) => u - tc * (1 - Math.exp(-u / tc));
        const px = (u) => xr - 430 * s(u, tauL), py = (u) => yr - 11 - 330 * s(u, ty);
        const dxx = px(ux + 0.02) - px(ux - 0.02 > 0 ? ux - 0.02 : 0), dyy = py(ux + 0.02) - py(ux - 0.02 > 0 ? ux - 0.02 : 0);
        const kulma = clamp(Math.atan2(-dyy, -dxx), -0.2, 0.9);
        const amp = smooth(0, 0.12, ux), siipi = Math.sin(V.siipiV.paikka(t)) * amp;
        riekko(c, { x: px(ux), y: py(ux), koko: 36 * (1 + 0.1 * smooth(0, 0.5, ux)), nousu: kulma, siipi, istuu: 0 });
      }
      // kivet: varjo samalla säännöllä (kivi piirretään tunturi.js:ssä ennen tätä; varjo lankeaa oikealle, joten vain reunan yli ulottuva osa näkyy maassa)
      for (const [x, r] of [[1050, 20], [1440, 14], [760, 26], [1620, 22]]) {
        const yk = lakiY(x) + 6;
        K.heittoVarjo(c, { x, y: yk + 2, voima: 0.8, kehys: [x - 2 * r, yk - 1.2 * r, x + 2 * r, yk + 3] }, (b) => { b.beginPath(); b.ellipse(x, yk + 2, r * 1.3, r * 0.8, 0, Math.PI, 2 * Math.PI); b.closePath(); b.fill(); });
      }
      const MU = '#000';
      const pensasVarjolla = (o) => {
        K.heittoVarjo(c, { x: o.x, y: o.y, voima: 0.8, kehys: [o.x - o.w, o.y - o.h * 1.5, o.x + o.w, o.y + 2] },
          (b) => pensas(b, KK, { ...o, vari: MU, valoVari: MU, oksa: MU }));
        pensas(c, KK, o);
      };
      for (const [x, w, hh, s] of [[880, 120, 34, 1], [1560, 140, 40, 2], [1000, 80, 26, 3], [1380, 110, 34, 4], [1730, 130, 38, 5], [1950, 120, 36, 6]]) pensasVarjolla({ x, y: lakiY(x) + 8, w, h: hh, siemen: s, taipuma: tuuliV, vari: P.pensas, valoVari: P.pensasV, oksa: P.oksa, varina, vaihe: varVaihe });
      pensasVarjolla({ x: xr + 10, y: lakiY(xr + 10) + 10, w: 90, h: 34, siemen: 8, taipuma: tuuliV, vari: P.pensas, valoVari: P.pensasV, oksa: P.oksa, varina, vaihe: varVaihe });
    },
  });

  // Kullervo
  if (!V.piilossa(t)) K.taso(1, (c, KK) => {
    const spd = nopeus(t, V);
    const kLev = smooth(V.tM, V.tM + LEVEA, t);
    const rinne = clamp((lakiY(h.x - 8) - lakiY(h.x + 8)) / 16, 0, 0.9);                  // jyrkkyys vasemmalle ylös: ylämäessä nojaa eteen
    const ajo = juoksu(h.v), kav = kavely(h.v);
    let a = sekoitaAsento(kav, ajo, smooth(25, 140, spd));
    a = { ...a, s1: a.s1 + 12 * rinne, s2: a.s2 + 8 * rinne, ilme: sekoitaIlme(ILMEET.lepo, JUOKSU_ILME, smooth(25, 140, spd)) };
    if (kLev > 0) a = sekoitaAsento(a, ASENNOT.leveasti, kLev);
    // kortti taskusta rintaan ennen leikkausta (aksentti_B_053), taskuun leikkauksen jälkeen (aksentti_B_055)
    const kk = smooth(V.tB - 1.3, V.tB - 0.2, t) * (1 - smooth(V.tCE + 0.3, V.tCE + 1.4, t));
    if (kk > 0.001) {
      const base = a, kp = { ...TOIMINNOT.kortti(1), nousu: 0, paino: 0 };
      a = sekoitaAsento(a, kp, kk);
      for (const k of ['lx', 'ly', 'lk', 'jE', 'jT', 'zT', 'zE']) a[k] = base[k];
    }
    // rinta aukeaa (ennakko) ja huuto huipussa
    // henkäys (ennakko): rinta nousee, pää taakse; sitten ylävartalo eteen huutoon, molemmat kädet torveksi suun ympärille
    const henk = smooth(V.ff.alku + 0.4, V.tH - 0.9, t) * (1 - smooth(V.tH - 0.9, V.tH - 0.25, t));
    const huuto = smooth(V.tH - HUUTO.sisaan, V.tH, t) * (1 - smooth(V.ff.loppu, V.ff.loppu + HUUTO.ulos, t));
    const kadet = smooth(V.tH - 1.0, V.tH - 0.3, t) * (1 - smooth(V.ff.loppu, V.ff.loppu + 1.0, t));
    const hk = 0.03 * V.henki(t);
    { const q = henk; a = { ...a, s1: a.s1 + q, s2: a.s2 - 9 * q, kaula: a.kaula - 8 * q, paa: a.paa - 14 * q, olkaEteen: (a.olkaEteen || 0) - 0.1 * q, olat: (a.olat || 0) - 0.04 * q,
      lx: a.lx + 0.16 * q, ly: a.ly + 0.06 * q }; }
    if (kLev > 0.5) a = { ...a, s1: a.s1 + 8 * huuto, s2: a.s2 + 14 * huuto - 40 * hk, kaula: a.kaula + 2 * huuto, paa: a.paa + 4 * huuto, lx: a.lx + 0.2 * huuto };
    if (kadet > 0.001) a = { ...a, ikE: [0.5 + 0.1 * huuto, 6.0 - 0.1 * huuto, 95, kadet], ikT: [0.72 + 0.1 * huuto, 6.2 - 0.1 * huuto, 100, kadet], kE: lerp(a.kE, 4, kadet), kT: lerp(a.kT, 4, kadet) };
    if (huuto > 0.01) a = { ...a, ilme: sekoitaIlme(typeof a.ilme === 'string' ? ILMEET[a.ilme] : a.ilme, HUUTO_ILME, huuto) };
    // katse alas tokkaan, nyökkäys kutakin poroa kohti, katse aurinkoon
    const alas = smooth(V.ff.loppu + 0.5, V.poroT[0] - 0.35, t) * (1 - smooth(V.poroT[2] + 0.2, V.poroT[2] + 1.4, t));
    const nyok = S.ennakoi(V.poroT, t, { ennen: 0.35, jalkeen: 0.9, muoto: 'kosini' });
    const aurinkoon = smooth(V.poroT[2], V.tLoppu - 0.3, t);
    a = { ...a, paa: a.paa + 8 * alas + 5 * nyok - 9 * aurinkoon, kaula: a.kaula + 3 * alas, olat: (a.olat || 0) + 0.05 * nyok };
    const lahi = smooth(V.tM, V.tB, t) * (1 - smooth(V.ff.loppu, V.poroT[0], t));
    const w = (d) => 0.25 + 0.6 * V.tuuliH(t - d);
    const kuva = korttiKuvaKehoon({ valittu: t < V.tCE ? 3 : 4, kaydyt: t < V.tCE ? [1, 2] : [1, 2, 3], kuluma: 0.35 });
    const r = hahmoX(c, KK, { x: h.x, y: h.y, korkeus: HAHMO_H, suunta: -1, asento: { ...a, korttiKuva: kuva }, tuuli: w(0), tuuliHelma: w(0.55), tuuliTukka: w(0.2), alhaalta: 0.38 * lahi, varjoAlfa: 0.5 });
    // kaiku: kolme rengasta suusta, yksi per isku huipun jälkeen
    if (r && r.suu) V.kaikuT.forEach((te) => {
      const u = (t - te) / KAIKU.kesto;
      if (u < 0 || u > 1) return;
      const rad = KAIKU.r0 + KAIKU.nopeus * (t - te);
      c.save(); c.translate(r.suu[0] - 0.5, r.suu[1]); c.globalAlpha = 1.0 * (1 - u) * smooth(0, 0.08, u);
      c.strokeStyle = '#FFF2D2'; c.lineCap = 'round'; c.lineWidth = Math.max(0.3, 1.6 * (1 - u));
      c.beginPath(); c.arc(0, 0, rad, Math.PI - 0.62, Math.PI + 0.55); c.stroke(); c.restore();
    });
  });
  // lähin pensas hänen edessään (syvyys 0.9)
  K.taso(0.9, (c, KK) => {
    const o = { x: 1150, y: lakiY(1150) + 16, w: 120, h: 40, siemen: 7, taipuma: tuuliK(0.3), vari: P.pensas, valoVari: P.pensasV, oksa: P.oksa };
    K.heittoVarjo(c, { x: o.x, y: o.y, voima: 0.8, kehys: [o.x - o.w, o.y - o.h * 1.5, o.x + o.w, o.y + 2] }, (b) => pensas(b, KK, { ...o, vari: '#000', valoVari: '#000', oksa: '#000' }));
    pensas(c, KK, o);
  });

  // leikkaus (ruututaso): lähikuva käsistä ja kortista oikean maiseman edessä; peukalo siirtyy ruutuun 4
  if (!K._korttiPatch) { const n0 = K.nakyy; K.nakyy = (D) => D === KORTTI_D || n0(D); K._korttiPatch = true; }
  if (V.piilossa(t)) K.maailma(KORTTI_D, (c) => {
    const el = V.tuuliV.paikka(t), nousuK = smooth(V.tB, V.tB + 0.8, t), laskuK = smooth(V.tUp, V.tCE, t);
    const W = 1000, Hk = W / KORTTI_SUHDE;
    const o = { x: 1130 + 5 * Math.sin(el * 2), y: 620 + (1 - nousuK) * 760 + laskuK * 780 + 3 * Math.sin(el * 1.6 + 1), leveys: W, kulma: 0.01 + 0.006 * Math.sin(el * 1.4),
      valittu: 0, kaydyt: [1, 2, 3], kuluma: 0.35, puristus: 0 };
    piirraKortinKadet(c, { ...o, vaihe: 'taka' });
    piirraKorttiEsine(c, o);
    // ruutu 3 -> 4: korostus ja vasen peukalo liukuvat yhdessä (peukalon kärki ruudun alakulmassa)
    const e = smooth(V.tBar, V.tBar + 0.6, t), puri = smooth(V.tBar + 0.5, V.tBar + 0.7, t) * (1 - smooth(V.tBar + 0.7, V.tBar + 1.1, t));
    const m = W * 0.035, gap = W * 0.016, tw = (W - 2 * m - 6 * gap) / 7, th = Hk * 0.255;
    const j3 = ruudunKeski(3, W), j4 = ruudunKeski(4, W), j = [lerp(j3[0], j4[0], e), lerp(j3[1], j4[1], e)];
    c.save(); c.translate(o.x, o.y); c.rotate(o.kulma);
    const pd = W * 0.008;
    c.strokeStyle = '#FFF6DC'; c.lineWidth = Math.max(2, W * 0.0055); c.strokeRect(j[0] - tw / 2 - pd, j[1] - th / 2 - pd, tw + 2 * pd, th + 2 * pd);
    c.strokeStyle = 'rgba(240,162,74,0.9)'; c.lineWidth = Math.max(1, W * 0.0022); c.strokeRect(j[0] - tw / 2 - 2 * pd, j[1] - th / 2 - 2 * pd, tw + 4 * pd, th + 4 * pd);
    c.restore();
    // oikea peukalo levossa kirjaston piirtäjällä (vasen puoli leikataan pois), vasen peukalo tässä
    c.save(); c.beginPath(); c.rect(o.x, -4000, 8000, 8000); c.clip(); piirraKortinKadet(c, { ...o, vaihe: 'etu' }); c.restore();
    c.save(); c.translate(o.x, o.y); c.rotate(o.kulma);
    const s = -1, ry = Hk * 0.30, bx = s * (W / 2 + W * 0.012), by = ry + Hk * 0.14, pu = puri * W * 0.012;
    const px = j[0] - tw * 0.42 - s * pu, py = j[1] + th * 0.40 - pu * 0.5, dx = px - bx, dy = py - by, len = Math.hypot(dx, dy), nx = -dy / len, ny = dx / len, w0 = W * 0.052;
    const IHO = '#E7B592', IHO_V = '#C48E6D';
    c.fillStyle = 'rgba(20,14,24,0.22)'; c.beginPath(); c.moveTo(bx + nx * w0 + 4, by + ny * w0 + 5); c.lineTo(px + nx * w0 * 0.6 + 4, py + ny * w0 * 0.6 + 5); c.lineTo(px - nx * w0 * 0.6 + 4, py - ny * w0 * 0.6 + 5); c.lineTo(bx - nx * w0 + 4, by - ny * w0 + 5); c.fill();
    c.fillStyle = IHO_V; c.beginPath(); c.moveTo(bx + nx * w0, by + ny * w0); c.lineTo(px + nx * w0 * 0.62, py + ny * w0 * 0.62); c.arc(px, py, w0 * 0.62, Math.atan2(ny, nx), Math.atan2(ny, nx) + Math.PI, true); c.lineTo(bx - nx * w0, by - ny * w0); c.closePath(); c.fill();
    c.fillStyle = IHO; c.beginPath(); c.moveTo(bx + nx * w0 * 0.7, by + ny * w0 * 0.7); c.lineTo(px + nx * w0 * 0.4, py + ny * w0 * 0.4); c.arc(px - dx / len, py - dy / len, w0 * 0.42, Math.atan2(ny, nx), Math.atan2(ny, nx) + Math.PI, true); c.lineTo(bx - nx * w0 * 0.7, by - ny * w0 * 0.7); c.closePath(); c.fill();
    c.fillStyle = '#F6DCC8'; c.beginPath(); c.ellipse(px + dx / len * w0 * 0.1, py + dy / len * w0 * 0.1, w0 * 0.34, w0 * 0.26, Math.atan2(dy, dx), 0, 2 * Math.PI); c.fill();
    c.restore();
  });
}

const kortti = teeKortti({
  id: 'k07', otsikko: 'Tunturi · ruska', paletti: P,
  valo: { kohti: [-0.92, -0.3], vari: '#FFE2B0', varjo: '#3B2F4A', heitto: [0.75, 0.12], reuna: 0.6, savy: 0.14 },
  horisontti: 640, vesiraja: 760,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
