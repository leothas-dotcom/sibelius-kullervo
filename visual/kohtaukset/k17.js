// k17 "Tunturi · pakkanen" – postikortti 17 (teema 5, kertaus). K07:n laki samasta rajauksesta lumimyrskyssä (talvi).
// Porot seisovat selkä tuuleen. Hän nousee kolmessa vaiheessa polvelta leveään asentoon myrskyä vastaan; jokainen isku
// repii yhden lumilipan eri kohdasta; huipussa myrsky aukeaa hetkeksi ja tyhjä talvinen Lappi näkyy; tuuli loppuu kuin seinään.
// Kirjasto: visual/kortti.js + kohtaukset/tunturi.js. Käyttö: visual/index.html?kohtaus=k17
//
// ANKKURITAULUKKO (CLAUDE.md 1)
//   näkyvä asia / liike                          | cue / kanava                                   | aikavakio
//   kortti reunuksineen                          | tasanne_ff_004.alku .. ritardando_008.alku      | –
//   kamera sisään (reunus häipyy)                | ritardando_008.alku                             | 2.2 s
//   kamera lähestyy polvistunutta                | ritardando_008 -> tasanne_ff_005 -> _008 -> aihe_F_1 | smoothstep ankkurien välissä
//   lähikuva polvillaan (kasvot, huivi)          | tasanne_ff_008.alku .. aihe_F_1.alku            | –
//   nousu 1: polvelta kyyryyn                    | aihe_F_1                                        | 60 % esiintymästä
//   nousu 2: kyyrystä puoliksi pystyyn (uhma)    | aihe_F_2                                        | 60 % esiintymästä
//   myrsky aukeaa, tyhjä Lappi näkyy (laaja)     | t13                                             | ennakoi 1.2 s / 2.8 s
//   nousu 3: täysi leveä asento, alhaalta lähelle | aihe_F_3                                        | 60 % esiintymästä
//   lumilippa 1..10 repeää (eri kohdat)          | tasanne_ff_005..010.alku, aksentti_A_046..049   | lento 1.6 s, pöllähdys 2.2 s
//   myrskyn tiheys (verhot, juovat)              | orkesteri_aanekkyys S.pehmea; voima (juovat)    | 0.3 / 1.5
//   tuuli loppuu kuin seinään                    | pudotus_004                                     | 0.25 s
//   porot selkä tuuleen, huojuvat                | orkesteri_aanekkyys (S.voima jousi)             | –
//   hengityksen höyry                            | korkea (puhaltimet) S.pehmea                    | 0.15 / 0.9
//   tukka, huivi, helma tuulessa                 | myrskyn tiheys                                  | viive helma 0.55, tukka 0.2 s
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT, sekoitaAsento } from '../keho.js';
import { ILMEET } from '../hahmo.js';
import { maisema, poro, hahmoX, lakiY, rinneY, tokkaY, LAKI, RINNE_D, PAL_TALVI as P } from './tunturi.js';

const HAIVYTYS = 2.2, NOUSU = 0.6, LENTO = 1.6, POLLAHDYS = 2.2, SEINA = 0.25;
const HAHMO_H = 220, HX = LAKI.x + 10;
// kyyry: polvet koukussa, ylävartalo eteen tuulta vasten, kädet polvilla (pään mittoina, ks. keho.js)
const KYYRY = { ...ASENNOT.uhma, lx: 0.2, ly: 2.75, s1: 30, s2: 32, kaula: 34, paa: 18, olat: 0.35, vE: [26, 40, 0], vT: [34, 44, 0], kE: 1, kT: 1, jE: [1.05, 0.28, 0], jT: [-0.85, 0.28, 12], ilme: 'uhma' };
// huippu: leveä haara-asento, nyrkit sivuilla alhaalla (EI käsi lonkalla: se on vain K07:n ylpeysasento)
const LEVEA_ALAS = { ...ASENNOT.leveasti, vE: [-12, 12, 0], vT: [10, 12, 0], kE: 1, kT: 1, ly: 3.95 };
const VAIHEET = [ASENNOT.polvillaan, KYYRY, { ...ASENNOT.uhma }, LEVEA_ALAS];
// lumiliput: [syvyys, x, koko]; y maaprofiilista
const LIPAT = [[RINNE_D, 200, 1], [1, 1660, 1], [RINNE_D, 1000, 1.1], [0.45, 150, 1.4], [1, 820, 0.9], [RINNE_D, -300, 1.2], [1, 1900, 1.2], [RINNE_D, 600, 1], [1, 1440, 0.8], [0.45, 330, 1.3]];
const lippaY = (D, x) => (D === 1 ? lakiY(x) : D === RINNE_D ? rinneY(x) + 6 * Math.sin(x * 0.011) : 880 - 0.2 * (x - 120));
const POROT = [[150, 0], [270, 14], [420, 6], [560, 20], [700, 4], [850, 12], [330, 34]];

function valmistele(S) {
  const t0 = S.cue('tasanne_ff_004').alku, tEnt = S.cue('ritardando_008').alku;
  const ff = ['tasanne_ff_005', 'tasanne_ff_006', 'tasanne_ff_007', 'tasanne_ff_008', 'tasanne_ff_009', 'tasanne_ff_010'].map((id) => S.cue(id).alku);
  const ak = ['aksentti_A_046', 'aksentti_A_047', 'aksentti_A_048', 'aksentti_A_049'].map((id) => S.cue(id).t);
  const iskut = [...ff, ...ak].sort((a, b) => a - b);
  const F = S.teemaEsiintymat('aihe_F').filter((e) => ['aihe_F_1', 'aihe_F_2', 'aihe_F_3'].includes(e.id));
  const t13 = S.aikaAnkkurista('t13'), tLoppu = S.aikaAnkkurista('t14'), tP4 = S.cue('pudotus_004').t;
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const myrsky = S.pehmea('orkesteri_aanekkyys', 0.3, 1.5);
  const juova = S.voima((t) => 0.4 + A(t), { massa: 1, kitka: 1 });
  const huoju = S.voima((t) => A(t) - 0.6, { massa: 2, kitka: 1.2, jousi: 1.5 });
  const henki = S.pehmea('korkea', 0.15, 0.9);
  return { t0, tEnt, ff, ak, iskut, F, t13, tLoppu, tP4, myrsky, juova, huoju, henki };
}

// nousu 1 ja 2 aiheissa F_1, F_2; nousu 3 (leveä asento) valmis huippuun t13 mennessä (t13 on ennen aihe_F_3:a), alkaa kun nousu 2 on valmis
const vaiheet = (t, V) => {
  const [e1, e2] = V.F, a2 = e2.alku + (e2.loppu - e2.alku) * 0.4;
  return [smooth(e1.alku, e1.alku + (e1.loppu - e1.alku) * NOUSU, t), smooth(e2.alku, a2, t), smooth(a2 + 0.2, V.t13 - 0.15, t)];
};

function kamera(t, S, V) {
  const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
  const kehys = 1 - smooth(V.tEnt, V.tEnt + HAIVYTYS, t);
  const y0 = LAKI.y;
  const K = [
    [V.t0, 1, 960, 540],
    [V.ff[0], 1.7, 1150, 640],
    [V.ff[3], 3.4, HX - 5, y0 - HAHMO_H * 0.38],
    [V.F[0].alku, 6.0, HX - 12, y0 - HAHMO_H * 0.58],
    [V.F[1].alku, 3.2, HX, y0 - HAHMO_H * 0.48],
    [V.t13, 3.4, HX + 40, y0 - HAHMO_H * 0.5],
    [V.F[2].alku + 0.4, 3.4, HX + 40, y0 - HAHMO_H * 0.5],
    [V.F[2].alku + (V.tLoppu - V.F[2].alku) * 0.8, 4.2, HX + 30, y0 - HAHMO_H * 0.5],
  ];
  let zoom = 1, x = 960, y = 540;
  for (let i = 1; i < K.length; i++) {
    const [ta, za, xa, ya] = K[i - 1], [tb, zb, xb, yb] = K[i];
    const a0 = i === 1 ? V.tEnt : ta;
    if (t > a0) { const e = smooth(a0, tb, t); zoom = lz(za, zb, e); x = lerp(xa, xb, e); y = lerp(ya, yb, e); }
  }
  return { x, y, zoom, kehys };
}

function piirra(K, t, S, V) {
  const avaus = S.ennakoi([V.t13], t, { ennen: 1.2, jalkeen: 2.8 });
  const seina = 1 - smooth(V.tP4 - SEINA, V.tP4, t);
  const myrsky = clamp(0.45 + 0.55 * V.myrsky(t), 0, 1) * (1 - 0.85 * avaus) * seina;
  const huoju = clamp(V.huoju.paikka(t), -1, 1);
  const jp = V.juova.paikka(t);

  maisema(K, t, P, {
    aurinko: { x: 430, y: 470, r: 40 }, tuuli: 0.8 * myrsky,
    verho: (D) => myrsky * (D > 5 ? 0.55 : D > 3 ? 0.4 : 0.2),
    tokka: (c, KK) => POROT.forEach(([x, dy], i) => poro(c, KK, { x: x + 2 * huoju * (i % 2 ? 1 : -1), y: tokkaY(x) + dy, h: 48, suunta: 1, vaihe: 0.1 * i, liike: 0.15, paa: 0.02, lumi: 0.9, heilu: huoju * 0.5,
      vari: P.poro, valoVari: P.poroV, kaulus: P.kaulus, sarvi: P.sarvi, sorkka: P.sorkka, lumiVari: P.lippa })),
  });

  // lumiliput: jokainen isku repii yhden
  LIPAT.forEach(([D, x, k], i) => {
    const te = V.iskut[i], u = t - te, y = lippaY(D, x);
    if (u > POLLAHDYS) return;
    K.taso(D - 0.001, (c) => {
      const lippa = (cc) => { const w = 90 * k; cc.moveTo(x - w * 0.35, y + 2); cc.quadraticCurveTo(x - w * 0.1, y - 16 * k, x + w * 0.5, y - 10 * k); cc.quadraticCurveTo(x + w, y - 6 * k, x + w * 1.02, y + 8 * k); cc.quadraticCurveTo(x + w * 0.7, y + 2 * k, x + w * 0.5, y + 5 * k); cc.closePath(); };
      if (u < 0) { c.fillStyle = P.lippaV; c.beginPath(); c.save(); c.translate(0, 5 * k); lippa(c); c.restore(); c.fill(); c.fillStyle = P.lippa; c.beginPath(); lippa(c); c.fill(); return; }
      if (u < LENTO) {   // irronnut pala lentää tuulen alle ja hajoaa
        c.save(); c.globalAlpha = 1 - u / LENTO; c.translate(180 * u + 260 * u * u, -30 * u + 50 * u * u); c.translate(x, y); c.rotate(0.9 * u); c.translate(-x, -y);
        c.fillStyle = P.lippa; c.beginPath(); lippa(c); c.fill(); c.restore();
      }
      c.fillStyle = P.lippa;
      for (let j = 0; j < 30; j++) {   // pöllähdys
        const hv = hash(i * 31 + j), uu = clamp(u - 0.1 * hash(j * 3.3), 0, POLLAHDYS);
        const px = x + 90 * k * hash(j * 1.7) + (220 + 360 * hv) * uu * k, py = y - 8 * k - 70 * k * hash(j * 2.9) * uu + 14 * Math.sin(3 * uu + j);
        c.globalAlpha = clamp(1 - uu / POLLAHDYS, 0, 1) * 0.85; c.beginPath(); c.ellipse(px, py, (3 + 9 * uu) * k, (2 + 4 * uu) * k, -0.2, 0, 2 * Math.PI); c.fill();
      }
      c.globalAlpha = 1;
    });
  });

  // Kullervo: kolme nousua
  K.taso(1, (c, KK) => {
    const [v1, v2, v3] = vaiheet(t, V);
    let a = VAIHEET[0];
    a = sekoitaAsento(a, VAIHEET[1], v1); a = sekoitaAsento(a, VAIHEET[2], v2); a = sekoitaAsento(a, VAIHEET[3], v3);
    const il = v3 > 0.5 ? { ...ILMEET.uhma, katseY: -0.35, luomiAukko: 0.48 } : v1 > 0.3 ? ILMEET.uhma : { ...ILMEET.suru, luomiAukko: 0.25 };
    a = { ...a, ilme: il, talvi: 1 };
    const w = (d) => clamp((0.15 + 0.85 * (0.45 + 0.55 * V.myrsky(t - d)) * (1 - 0.85 * avaus)) * seina, 0, 1);
    const r = hahmoX(c, KK, { x: HX, y: LAKI.y, korkeus: HAHMO_H, suunta: -1, asento: a, tuuli: w(0), tuuliHelma: w(0.55), tuuliTukka: w(0.2), talvi: 1,
      alhaalta: 0.38 * v3, varjoAlfa: 0.25 });
    // hengityksen höyry (puhaltimet): kolme pöllähdystä suulta tuulen alle
    if (r) {
      const hk = V.henki(t);
      for (let j = 0; j < 3; j++) {
        const f = ((t * 0.7 + j / 3) % 1), d = f * HAHMO_H * 0.12 * (0.5 + myrsky);
        c.globalAlpha = (1 - f) * 0.45 * (0.4 + hk) * seina; c.fillStyle = '#F3F5F8';
        c.beginPath(); c.ellipse(r.suu[0] + d * 1.6, r.suu[1] - d * 0.2, HAHMO_H * (0.012 + 0.03 * f), HAHMO_H * (0.008 + 0.018 * f), 0, 0, 2 * Math.PI); c.fill();
      }
      c.globalAlpha = 1;
    }
  });

  // lumijuovat myrskyssä (kolme syvyyttä)
  for (const [D, n, l, s] of [[3, 60, 26, 1], [0.8, 50, 46, 2], [0.4, 26, 80, 3]]) {
    if (myrsky < 0.02 || !K.nakyy(D)) continue;
    K.taso(D, (c) => {
      c.strokeStyle = P.lippa; c.lineCap = 'round';
      const W = 3400;
      for (let i = 0; i < n; i++) {
        const a = hash(s * 7 + i * 1.3), b = hash(s * 11 + i * 2.7);
        const x = -700 + ((((a * W + jp * (900 + 500 * b) / D) % W) + W) % W), y = 1080 * hash(s * 3 + i * 4.1) + 40 * Math.sin(jp * 0.8 + i);
        c.globalAlpha = myrsky * (0.35 + 0.5 * b); c.lineWidth = (1.5 + 2.5 * b) * (D < 1 ? 1.6 : 1);
        c.beginPath(); c.moveTo(x, y); c.lineTo(x + l * (0.6 + b), y + l * 0.12); c.stroke();
      }
      c.globalAlpha = 1;
    });
  }
}

const kortti = teeKortti({
  id: 'k17', otsikko: 'Tunturi · pakkanen', paletti: P,
  valo: { kohti: [-0.9, -0.35], vari: '#F1F3F6', varjo: '#2A3040', heitto: [0.55, 0.1], reuna: 0.5, savy: 0.22 },
  horisontti: 640, vesiraja: 760,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
