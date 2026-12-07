// k10 "Pitkospuut · marraskuu" – postikortti 10 (teema 6: maa käy häntä vastaan). Kirjasto: visual/kortti.js.
// Harmaa aapasuo aamuhämärässä, pitkospuut katoavat sumuun oikealla, kitumäntyjä. Hän kulkee pitkospuita oikealle; jokaisella
// subito_f:llä yksi lankku pettää hänen allaan eri tavalla ja musta vesi nousee raosta. Ei komediaa: liike on painavaa.
// Käyttö: visual/index.html?kohtaus=k10
//
// ANKKURITAULUKKO (CLAUDE.md 1)
//   näkyvä asia / liike                          | cue / kanava                                   | aikavakio
//   kortti reunuksineen                           | cresc_kaari_005.alku (kohtauksen alku)          | –
//   kamera sisään, nousee kuusten latvojen ohi    | aksentti_B_093 (1. sisäinen cue) .. subito_f_012 | häivytys 2.2 s; eteneminen = integroitu orkesteri
//   laaja kulku hänen rinnallaan                  | subito_f_012 .. subito_f_014                   | (S.voima massa 3, kitka 1.5)
//   ajo puolikuvaan (kasvot)                      | subito_f_014 .. fermaatti_021                   | sama integraali, normitettu
//   puolikuva pysyy                               | fermaatti_021 .. fermaatti_022.loppu            |
//   matalalle lankkujen tasalle                   | fermaatti_022.loppu .. subito_f_015             |
//   hänen etenemisensä lankulta seuraavalle       | subito_f_012..017 (paikka cuessa = lankun keskellä) | voima 0.25+orkesteri, 0 fermaateissa
//   kävelyaskel                                   | etenemisen integraali / askelpituus             | –
//   lankku 1 halkeaa                              | subito_f_012                                    | asettuu 0.25 s (kriittinen vaimennus)
//   lankku 2 keikahtaa (kierähtää pituusakselilla)| subito_f_013                                    | 0.25 s
//   lankku 3 uppoaa                               | subito_f_014                                    | 0.35 s
//   lankku 4 ponnahtaa (vipu, kaukopää ylös)      | subito_f_015                                    | jousi, yksi ylitys
//   lankku 5 katkeaa keskeltä                     | subito_f_016                                    | 0.25 s
//   lankku 6 lähtee kellumaan                     | subito_f_017                                    | 0.6 s
//   musta vesi nousee raosta + allikko leviää     | sama subito_f (joka kerta)                       | nousu 1.2 s, leviäminen 1.5 s
//   kädet levällään (perustaso + nousu iskussa)   | subito_f (S.ennakoi jälkeen 2.5 s) + fermaatit   | ennen 0.1 s
//   kehon horjahdus (vaimennettu jousi)           | subito_f: impulssi, suunta lankun tavasta       | S.voima massa 1, kitka 2.6, jousi 9
//   seisoo liikkumatta, kuuntelee                 | fermaatti_019–023                               | eteneminen 0, katse alas lankkuun
//   sara taipuu, sumu ja allikoiden väre kulkevat | orkesteri_aanekkyys (jouset = maa)               | S.voima massa 2 kitka 1.5 jousi 1 / massa 1.5
//   tukka ja helma tuulessa                       | orkesteri_aanekkyys                             | S.pehmea 0.3 / 1.2, viive 0.2 / 0.55
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { kavely, TOIMINNOT, sekoitaAsento } from '../keho.js';

const HAIVYTYS = 2.2;
const HOR = 470, VR = 760, F = 1100;                     // horisontti, maa syvyydellä 1; syvyysyksikkö maailman yksikköinä
const HK = 215;                                          // hahmon korkeus (viitetaso)
const L = 170, LEV = 46, PAK = 9, YK = 13;               // lankkuosuuden pituus, lankun leveys, paksuus, kannen korkeus
const ASKEL = 4.4 * HK / 7.5;                            // kävelysyklin (2 askelta) pituus
const ZOOM = { laaja: 1.35, kulku: 2.1, puoli: 7.2, matala: 3.0 };
const POLKU = [[-2600, 0.95], [420, 1.035], [640, 1.3], [820, 2.0], [1000, 3.5], [1180, 6], [1350, 10], [1500, 17]];
const TYYPIT = ['halkeaa', 'keikahtaa', 'uppoaa', 'ponnahtaa', 'katkeaa', 'kelluu'];
const HORJ = [-0.8, 1, 0.7, -1, 0.9, -0.6];              // horjahduksen suunta (+ eteen) lankun tavan mukaan

const P = {   // paletti: lyijynharmaa taivas, sinertävä metsä, suon okranharmaa, musta vesi, vaalea harmaa puu
  tausta: '#2A2E33',
  taivas: ['#7F8893', '#9AA2AB', '#B9BDBD', '#D3CBB9'],
  metsa: '#5C6670', metsaValo: '#7C868E', metsa2: '#46505A',
  sumu: 'rgba(200,203,201,0.62)', sumu2: 'rgba(214,214,208,0.5)',
  suo: ['#A3A49C', '#938F7E', '#837D6A', '#726C5A', '#625C4C'],
  sara: '#B3A786', saraV: '#565142', vesi: '#1C2125', vesiKiilto: '#97A0A6', vesiValo: 'rgba(225,222,210,0.55)',
  kansi: '#B4AEA2', kansiV: '#8C867C', kylki: '#4C4844', poikki: '#3A3632', rako: '#26231F',
  manty: '#333837', mantyValo: '#727A75', kuusi: '#252B2A', kuusiValo: '#46504C',
};

// polku (X, Z = D*F) uudelleennäytteistettynä tasavälein: s -> [X, Z, suuntaX, suuntaZ]
function teePolku() {
  const q = POLKU.map(([x, d]) => [x, d * F]), pit = [0];
  for (let i = 1; i < q.length; i++) pit.push(pit[i - 1] + Math.hypot(q[i][0] - q[i - 1][0], q[i][1] - q[i - 1][1]));
  const kohta = (u) => {
    let i = 1; while (i < q.length - 1 && pit[i] < u) i++;
    const k = clamp((u - pit[i - 1]) / (pit[i] - pit[i - 1]), 0, 1), a = q[i - 1], b = q[i];
    const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz);
    return [lerp(a[0], b[0], k), lerp(a[1], b[1], k), dx / l, dz / l];
  };
  return { kohta, pituus: pit[pit.length - 1] };
}
const PL = teePolku();
const Xu = (u) => PL.kohta(u)[0], Du = (u) => PL.kohta(u)[1] / F;
// ensimmäinen pettävä lankku: se, jonka keskellä X on lähinnä -500
const K0 = (() => { let k = 0; while (Xu((k + 1.5) * L) < -500) k++; return k; })();

function valmistele(S) {
  const tA = S.cue('cresc_kaari_005').alku, tLoppu = S.cue('dim_aalto_025').alku;
  const tIn = S.cue('aksentti_B_093').t;
  const sf = ['012', '013', '014', '015', '016', '017'].map((n) => S.cue('subito_f_' + n).t);
  const ferm = ['019', '020', '021', '022', '023'].map((n) => S.cue('fermaatti_' + n));
  const fe = (t) => ferm.reduce((m, f) => Math.max(m, smooth(f.alku - 0.15, f.alku + 0.1, t) * (1 - smooth(f.loppu - 0.1, f.loppu + 0.25, t))), 0);
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const eteneminen = S.voima((t) => 0.3 + A(t), { massa: 3, kitka: 1.5 });
  const G = (t) => eteneminen.paikka(t);
  const osuus = (a, b, t) => clamp((G(t) - G(a)) / Math.max(G(b) - G(a), 1e-6), 0, 1);
  // hänen etenemisensä: voima 0 fermaateissa (seisoo ja kuuntelee), muuten 0.25 + orkesteri; normitetaan cuejen väliin
  const kulku = S.voima((t) => (0.25 + A(t)) * (1 - fe(t)), { massa: 0.6, kitka: 1.2 });
  const Hk = (t) => kulku.paikka(t);
  const ajat = [tA, ...sf], paikat = [(K0 - 0.6) * L, ...sf.map((_, i) => (K0 + i + 0.5) * L)];
  const u = (t) => {
    if (t <= ajat[0]) return paikat[0];
    for (let i = 1; i < ajat.length; i++) if (t < ajat[i]) {
      const k = clamp((Hk(t) - Hk(ajat[i - 1])) / Math.max(Hk(ajat[i]) - Hk(ajat[i - 1]), 1e-6), 0, 1);
      return lerp(paikat[i - 1], paikat[i], smooth(0, 1, k) * 0.35 + k * 0.65);
    }
    return paikat[paikat.length - 1];
  };
  // horjahdus: impulssi jokaisessa subito_f:ssä -> vaimennettu jousi (F = ma)
  const impulssi = (t) => { let f = 0; for (let i = 0; i < sf.length; i++) { const d = t - sf[i]; if (d > 0 && d < 0.3) f += HORJ[i] * 22 * Math.sin(Math.PI * d / 0.3); } return f; };
  const horj = S.voima(impulssi, { massa: 1, kitka: 2.6, jousi: 9 });
  const tuuliV = S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 });
  const vaihe = S.voima((t) => 0.15 + A(t), { massa: 1.5, kitka: 1 });
  const tuuliH = S.pehmea('orkesteri_aanekkyys', 0.3, 1.2);
  return { tA, tLoppu, tIn, sf, ferm, fe, G, osuus, u, horj, tuuliV, vaihe, tuuliH };
}

// lankun muodonmuutos: e = asettumisen osuus (0..1), s = paikka pituudella 0..1, j = 0 lähilankku / 1 kaukolankku
function asettuu(tau, tyyppi) {
  if (tau <= 0) return 0;
  if (tyyppi === 'ponnahtaa') return 1 - Math.exp(-tau / 0.16) * Math.cos(tau * 5.5);          // jousilauta: yksi ylitys
  const T = tyyppi === 'uppoaa' ? 0.35 : tyyppi === 'kelluu' ? 0.6 : 0.25;
  return 1 - Math.exp(-tau / T) * (1 + tau / T);                                              // kriittinen vaimennus
}
function muoto(tyyppi, e, s, j) {
  switch (tyyppi) {
    case 'halkeaa': return { dy: -4 * e - (j ? 0 : 3 * e), dn: (j ? 8 : -8) * e };
    case 'keikahtaa': return { dy: (j ? 7 : -15) * e + (s - 0.5) * -10 * e, dn: 0 };
    case 'uppoaa': return { dy: -17 * e + 2 * Math.sin(s * 3 + j) * e, dn: 0 };
    case 'ponnahtaa': return { dy: (s - 0.62) * 62 * e, dn: 0 };
    case 'katkeaa': return { dy: -17 * e * (1 - Math.abs(2 * s - 1)), dn: 0 };
    case 'kelluu': return { dy: -9 * e, dn: 0, dz: 80 * e, kierto: 0.16 * e };
    default: return { dy: 0, dn: 0 };
  }
}
// pinnan korkeus hänen kohdallaan (kahden lankun keskiarvo)
function pinta(V, t, u) {
  const k = Math.floor(u / L), i = k - K0;
  if (i < 0 || i >= 6) return YK;
  const ty = TYYPIT[i], e = asettuu(t - V.sf[i], ty), s = u / L - k;
  return YK + 0.5 * (muoto(ty, e, s, 0).dy + muoto(ty, e, s, 1).dy);
}

function kamera(t, S, V) {
  const uh = V.u(t), X = Xu(uh), D = Du(uh), yJ = HOR + (VR - HOR - pinta(V, t, uh)) / D;
  const xJ = 960 + X / D;
  const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
  const f22 = V.ferm[3].loppu, f21 = V.ferm[2].alku;
  const e1 = smooth(0, 1, V.osuus(V.tIn, V.sf[0], t));
  const e2 = smooth(0, 1, V.osuus(V.sf[2], f21, t));
  const e3 = smooth(0, 1, V.osuus(f22, V.sf[3], t));
  const e4 = clamp(V.osuus(V.sf[3], V.tLoppu, t), 0, 1);
  const hh = HK / D;
  // laaja: kamera nousee (y ylös) ja ajaa sisään; kulku: hänen rinnallaan; puoli: kasvot; matala: lankkujen tasalla
  const pL = [lerp(960, xJ + 120, 0.5), 455], pK = [xJ + 150, yJ - hh * 0.45], pP = [xJ - 10, yJ - hh * 0.8], pM = [xJ + 110, yJ - hh * 0.3];
  let zoom = lz(1, ZOOM.laaja, e1), x = lerp(960, pL[0], e1), y = lerp(540, pL[1], e1);
  if (t > V.sf[0]) { const k = smooth(V.sf[0], V.sf[0] + 3.5, t); zoom = lz(ZOOM.laaja, ZOOM.kulku, k); x = lerp(pL[0], pK[0], k); y = lerp(pL[1], pK[1], k); }
  if (t > V.sf[2]) { zoom = lz(ZOOM.kulku, ZOOM.puoli, e2); x = lerp(pK[0], pP[0], e2); y = lerp(pK[1], pP[1], e2); }
  if (t > f22) { zoom = lz(ZOOM.puoli, ZOOM.matala, e3); x = lerp(pP[0], pM[0], e3); y = lerp(pP[1], pM[1], e3); }
  if (t > V.sf[3]) zoom = ZOOM.matala * (1 + 0.12 * e4);
  const kehys = 1 - smooth(V.tIn, V.tIn + HAIVYTYS, t);
  return { x, y, zoom, kehys };
}

function piirra(K, t, S, V) {
  const vaihe = V.vaihe.paikka(t);
  const tuuliK = (viive) => clamp(0.1 + 1.0 * V.tuuliV.paikka(t - viive), -1, 1);
  const yS = (D) => K.horisontti + (K.vesiraja - K.horisontti) / D;
  const p3z = (X, Y, Z) => K.p3(X, Y, Z / F);
  const allikko = (c, X, D, R, vari) => {   // litteä ellipsi maan tasossa
    if (!K.nakyy(D)) return;
    const [x, y, k] = K.p3(X, 0, D), ry = R * k * (VR - HOR) / (F * D);
    c.fillStyle = vari; c.beginPath(); c.ellipse(x, y, Math.max(R * k, 0.1), Math.max(ry, 0.1), 0, 0, 2 * Math.PI); c.fill();
  };

  // taivas: lyijy ylhäällä, aamun vaalea okranharmaa kaista horisontissa (valo oikealla)
  K.taso(100, (c) => {
    K.taivas(c, { kaistat: [{ y: 0, vari: P.taivas[0] }, { y: 190, vari: P.taivas[1] }, { y: 330, vari: P.taivas[2] }, { y: 420, vari: P.taivas[3] }] });
    K.pilvi(c, { x: 520, y: 150, l: 760, k: 44, siemen: 4, vari: '#A3AAB1', varjo: '#8A929C' });
    K.pilvi(c, { x: 1500, y: 270, l: 900, k: 34, siemen: 9, vari: '#C6C8C5', varjo: '#ABB1B5' });
    K.pilvi(c, { x: 260, y: 380, l: 600, k: 22, siemen: 13, vari: '#DDD6C6', varjo: '#C3C2BA' });
  });
  // suon pinta (maailma): kaistat syvyyksittäin, allikot ja niiden väre
  K.maailma(50, (c) => {
    const rajat = [[60, P.suo[0]], [5, P.suo[1]], [2.4, P.suo[2]], [1.3, P.suo[3]], [0.7, P.suo[4]]];
    for (const [D, vari] of rajat) { const y = D > 50 ? K.p3(0, 0, 1e4)[1] : K.p3(0, 0, D)[1]; c.fillStyle = vari; c.fillRect(-3000, y, 9000, 5000); }
    for (let i = 0; i < 46; i++) {
      const D = 0.55 + 9 * hash(i * 3.17) ** 1.7, X = -2400 + 4800 * hash(i * 7.31), R = (60 + 260 * hash(i * 1.9)) * (0.6 + 0.25 * D);
      if (Math.abs(X - 400) < 300 && D < 1.4) continue;
      allikko(c, X, D, R, P.vesi);
      // taivaan heijastus allikossa: vaalea viiva, väre kulkee jousten mukana
      if (!K.nakyy(D)) continue;
      const [x, y, k] = K.p3(X + 18 * Math.sin(vaihe * 0.7 + i), 0, D), l = R * k * (0.5 + 0.3 * Math.sin(vaihe * 0.5 + i * 1.3));
      c.fillStyle = P.vesiKiilto; c.fillRect(x - l * 0.6, y - Math.max(1, 1.5 * k) * 0.5, l, Math.max(1, 1.5 * k));
    }
    // sara: tupsut maan tasossa (tuuli = jouset)
    const tw = tuuliK(0.6);
    for (let i = 0; i < 130; i++) {
      const D = 0.6 + 5 * hash(i * 5.3) ** 1.5, X = -2200 + 4400 * hash(i * 2.9);
      if (!K.nakyy(D)) continue;
      const [x, y, k] = K.p3(X, 0, D), h = (16 + 22 * hash(i * 8.1)) * k;
      c.strokeStyle = hash(i * 4.4) > 0.4 ? P.sara : P.saraV; c.lineWidth = Math.max(0.8, 1.6 * k);
      c.beginPath();
      for (let j = -2; j <= 2; j++) { c.moveTo(x + j * 2.2 * k, y); c.quadraticCurveTo(x + j * 3 * k, y - h * 0.6, x + j * 5 * k + tw * h * 0.35, y - h + Math.abs(tw) * h * 0.1); }
      c.stroke();
    }
  });
  // kaukainen metsä horisontissa, sumu sen edessä
  // (metsanreuna täyttää alas: rajataan horisonttiin, ettei se peitä suota; taso on save/restore-kehyksessä)
  K.taso(12, (c) => (c.beginPath(), c.rect(-9e3, -9e3, 3e4, 9e3 + yS(12) + 2), c.clip(), K.metsanreuna(c, { x0: -1800, x1: 3800, y: yS(12) + 2, h: 42, siemen: 3, vari: P.metsa, valoVari: P.metsaValo, valo: 2, tiheys: 1.4 })));
  K.taso(9, (c) => { c.fillStyle = P.sumu2; const y = yS(9); c.beginPath(); c.moveTo(-1500, y + 30); for (let x = -1500; x <= 3500; x += 40) c.lineTo(x, y - 14 - 8 * Math.sin(x * 0.004 + vaihe * 0.15)); c.lineTo(3500, y + 30); c.fill(); });
  K.taso(7, (c) => (c.beginPath(), c.rect(-9e3, -9e3, 3e4, 9e3 + yS(7) + 2), c.clip(), K.metsanreuna(c, { x0: -1800, x1: 900, y: yS(7) + 2, h: 70, siemen: 8, vari: P.metsa2, valoVari: P.metsaValo, valo: 2, tiheys: 1.2 })));
  // kitumännyt kaukana
  K.taso(6, (c) => { for (const [x, h, s] of [[160, 90, 1], [420, 70, 2], [1640, 85, 3], [1790, 60, 4], [2050, 95, 5]]) K.manty(c, { x, y: yS(6) + 2, h, siemen: s, tuuli: tuuliK(1.0) * 0.5, vari: P.manty, valoVari: P.mantyValo }); });

  // pitkospuut: syvyysryhmissä (sumu kerrosten välissä); kaukaiset osat haalistuvat portaittain sumun sävyyn
  const n = Math.ceil(PL.pituus / L);
  const lankut = (Dmin, Dmax) => (c) => {
    for (let k = n - 1; k >= 0; k--) {
      const um = (k + 0.5) * L, Dm = Du(um);
      if (Dm < Dmin || Dm >= Dmax || !K.nakyy(Dm - 0.05)) continue;
      const i = k - K0, ty = i >= 0 && i < 6 ? TYYPIT[i] : null, tau = ty ? t - V.sf[i] : -1, e = ty ? asettuu(tau, ty) : 0;
      const haalea = Dm > 6 ? 0.8 : Dm > 3.4 ? 0.55 : Dm > 1.9 ? 0.25 : 0;
      // allikko leviää pettäneen lankun alle
      if (ty && tau > 0) { const [Xm, Zm] = PL.kohta(um); allikko(c, Xm, Zm / F, L * (0.35 + 0.55 * smooth(0, 1.5, tau)), P.vesi); }
      // poikkipuut lankun päissä
      for (const s of [0.08, 0.92]) {
        const [X0, Z0, dx, dz] = PL.kohta(k * L + s * L), nx = -dz, nz = dx;
        const a = p3z(X0 - nx * 52, 4, Z0 - nz * 52), b = p3z(X0 + nx * 52, 4, Z0 + nz * 52), g = p3z(X0, 0, Z0);
        c.strokeStyle = P.poikki; c.lineWidth = Math.max(1, 9 * g[2]); c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]); c.stroke();
      }
      const osat = ty === 'katkeaa' ? [[0.02, 0.47], [0.53, 0.98]] : [[0.02, 0.98]];
      for (const j of [1, 0]) for (const [s0, s1] of osat) {
        const ohut = ty === 'halkeaa' && j === 0 && e > 0.02;
        const kaistat = ohut ? [[-0.5, -0.04], [0.04, 0.5]] : [[-0.5, 0.5]];
        for (const [w0, w1] of kaistat) {
          const pts = (Y0, w) => {   // kannen reuna w (-0.5 lähi .. 0.5 kauko) pituudelta s0..s1
            const o = [];
            for (let m = 0; m <= 6; m++) {
              const s = lerp(s0, s1, m / 6), [X0, Z0, dx, dz] = PL.kohta(k * L + s * L), mu = ty ? muoto(ty, e, s, j) : { dy: 0, dn: 0 };
              let nx = -dz, nz = dx, X = X0, Z = Z0;
              if (mu.dz) { Z += mu.dz; const kk = mu.kierto * (s - 0.5) * L; X += kk * nx * 0.5; Z += kk * nz * 0.5; }
              const off = (j ? 1 : -1) * (LEV * 0.5 + 3) + w * LEV + (ohut ? Math.sign(w) * (mu.dn || 0) : (mu.dn || 0));
              const bob = ty === 'kelluu' ? 1.5 * Math.sin(vaihe * 1.3 + s * 2) * e : 0;
              o.push(p3z(X + nx * off, Y0 + mu.dy + bob, Z + nz * off));
            }
            return o;
          };
          const lahi = pts(YK, w0), kauko = pts(YK, w1), ala = pts(YK - PAK, w0);
          const mix = (a) => (haalea ? lerpVari(a, '#BFC2BF', haalea) : a);
          c.fillStyle = mix(P.kylki); c.beginPath(); lahi.forEach((q, ii) => (ii ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); for (let ii = ala.length - 1; ii >= 0; ii--) c.lineTo(ala[ii][0], ala[ii][1]); c.fill();
          c.fillStyle = mix(j ? P.kansiV : P.kansi); c.beginPath(); lahi.forEach((q, ii) => (ii ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); for (let ii = kauko.length - 1; ii >= 0; ii--) c.lineTo(kauko[ii][0], kauko[ii][1]); c.fill();
          // musta vesi nousee raosta kannen päälle (pettänyt lankku)
          if (ty && tau > 0) {
            const nous = smooth(0, 1.2, tau), lev = 0.12 + 0.42 * smooth(0, 1.5, tau), sk = ty === 'ponnahtaa' ? 0.1 : ty === 'katkeaa' ? 0.5 : 0.45;
            const sel = (arr) => arr.filter((_, ii) => Math.abs(lerp(s0, s1, ii / 6) - sk) <= lev + 0.09);
            const a1 = sel(lahi), a2 = sel(kauko);
            if (a1.length > 1) {
              c.globalAlpha = 0.9 * nous; c.fillStyle = P.vesi; c.beginPath(); a1.forEach((q, ii) => (ii ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); for (let ii = a2.length - 1; ii >= 0; ii--) c.lineTo(a2[ii][0], a2[ii][1]); c.fill();
              c.strokeStyle = P.vesiValo; c.lineWidth = Math.max(0.8, 1.4 * a1[0][2]); c.beginPath(); a2.forEach((q, ii) => (ii ? c.lineTo(q[0], q[1] + 1.5 * q[2]) : c.moveTo(q[0], q[1] + 1.5 * q[2]))); c.stroke();
              c.globalAlpha = 1;
            }
          }
        }
      }
    }
  };
  K.maailma(8, lankut(6, 99));
  K.taso(5.8, (c) => { c.fillStyle = P.sumu; const y = yS(5.8); c.beginPath(); c.moveTo(-1500, y + 40); for (let x = -1500; x <= 3500; x += 40) c.lineTo(x + 30 * Math.sin(vaihe * 0.1), y - 22 - 10 * Math.sin(x * 0.006 + 1 + vaihe * 0.12)); c.lineTo(3500, y + 40); c.fill(); });
  K.maailma(3.4, lankut(3.4, 6));
  K.taso(3.3, (c) => { for (const [x, h, s] of [[90, 170, 7], [1730, 150, 8], [1960, 210, 9]]) K.manty(c, { x, y: yS(3.3) + 2, h, siemen: s, tuuli: tuuliK(0.8) * 0.5, vari: P.manty, valoVari: P.mantyValo }); });
  K.taso(3.0, (c) => { c.fillStyle = P.sumu2; const y = yS(3.0); c.beginPath(); c.moveTo(-1500, y + 50); for (let x = -1500; x <= 3500; x += 40) c.lineTo(x - 40 * Math.sin(vaihe * 0.08), y - 12 - 9 * Math.sin(x * 0.005 + 2 + vaihe * 0.1)); c.lineTo(3500, y + 50); c.fill(); });
  K.maailma(1.9, lankut(1.9, 3.4));
  K.taso(1.85, (c) => K.manty(c, { x: 1680, y: yS(1.85) + 2, h: 300, siemen: 12, tuuli: tuuliK(0.6) * 0.5, vari: P.manty, valoVari: P.mantyValo }));
  K.maailma(1.1, lankut(0, 1.9));

  // Kullervo pitkospuilla
  const uh = V.u(t), Dh = Du(uh), Xh = Xu(uh);
  K.taso(Dh - 0.001, (c) => {
    const [x, y] = K.tasolle(K.p3(Xh, pinta(V, t, uh), Dh), Dh);
    const ost = S.ennakoi(V.sf, t, { ennen: 0.1, jalkeen: 2.5 });
    const fe = V.fe(t);
    const kad = clamp(0.5 + 0.5 * Math.max(ost, fe * 0.8), 0, 1);
    const kal = clamp(V.horj.paikka(t) * 0.55, -1, 1);
    const kk = clamp(V.horj.vauhti(t) * 0.1, 0, 1);
    const tp = TOIMINNOT.tasapaino(kad, { kallistus: kal, yksijalka: Math.max(kk, 0), jalka: 'taka' });
    const vauhti = Math.abs(V.u(t + 0.05) - V.u(t - 0.05)) / 0.1;
    const kav = kavely(uh / ASKEL);
    const liike = smooth(5, 40, vauhti);
    const pohja = sekoitaAsento(tp, kav, liike * (1 - 0.6 * ost));
    const asento = { ...pohja, vE: tp.vE, vT: tp.vT, kE: tp.kE, kT: tp.kT, olat: tp.olat, kallistus: tp.kallistus,
      ilme: { ...tp.ilme, katseY: lerp(0.55, 0.8, fe), luomiAukko: lerp(0.6, 0.45, fe), kulmaSisa: 0.35 + 0.3 * ost } };
    const w = (d) => 0.25 + 0.5 * V.tuuliH(t - d);
    K.hahmo(c, { x, y, korkeus: HK / Dh, suunta: 1, asento, tuuli: w(0), tuuliHelma: w(0.55), tuuliTukka: w(0.2), varjoAlfa: 0.4 });
  });

  // etuala: kitumänty oikealla, kuusten latvat alhaalla (kamera nousee niiden ohi)
  K.taso(0.72, (c) => K.manty(c, { x: 1830, y: 1250, h: 900, siemen: 21, tuuli: tuuliK(0.4) * 0.5, vari: P.manty, valoVari: P.mantyValo }));
  K.taso(0.4, (c) => {
    K.kuusi(c, { x: 120, y: 1700, h: 900, siemen: 3, tuuli: tuuliK(0.3), vari: P.kuusi, valoVari: P.kuusiValo, leveys: 0.36 });
    K.kuusi(c, { x: 1640, y: 1820, h: 820, siemen: 6, tuuli: tuuliK(0.35), vari: P.kuusi, valoVari: P.kuusiValo, leveys: 0.34 });
    K.kuusi(c, { x: -60, y: 1560, h: 760, siemen: 9, tuuli: tuuliK(0.25), vari: P.kuusi, valoVari: P.kuusiValo });
  });
}

function lerpVari(a, b, k) {
  const h = (s) => [1, 3, 5].map((i) => parseInt(s.slice(i, i + 2), 16));
  const A = h(a), B = h(b);
  return '#' + A.map((v, i) => Math.round(lerp(v, B[i], k)).toString(16).padStart(2, '0')).join('');
}

const kortti = teeKortti({
  id: 'k10', otsikko: 'Pitkospuut · marraskuu', paletti: P,
  valo: { kohti: [0.92, -0.38], vari: '#E2DACA', varjo: '#363D47', heitto: [-0.55, 0.1], reuna: 0.45, savy: 0.14 },
  horisontti: HOR, vesiraja: VR,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
