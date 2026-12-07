// k09 "Korpi · lokakuu" – postikortti 9 (teema 6). Kirjasto: visual/kortti.js (+ tunturi.js: hahmo, ruutuleike).
// Ikikuusikko yöllä, naavaa. Hänen otsalamppunsa keila (puhaltimet) on kuvan ainoa valo: leveä vaakasuora kiila kulkusuuntaan
// paljastaa rungot ja naavan lämpiminä väripintoina, muu on lähes musta-sinistä siluettimetsää (jouset = pimeä metsä).
// Pöllö lentää keilan läpi kameran yli; kaatunut runko murtuu käsissä keilan valossa.
// Käyttö: visual/index.html?kohtaus=k09
//
// ANKKURITAULUKKO (CLAUDE.md 1)
//   näkyvä asia / liike                          | cue / kanava                                 | aikavakio
//   kortti reunuksineen                          | cresc_kaari_004.alku .. cresc_aalto_020       | pito 1.2 s
//   otsalamppu syttyy                            | cresc_aalto_020.alku                          | 0.25 s
//   kamera sisään (reunus häipyy)                | cresc_aalto_020.alku + pito                   | 2.2 s
//   kävely runkojen välissä (paikka, askel)      | integroitu orkesteri_aanekkyys, pysähdykset   | S.voima m1.2 k2
//   pysähtyy ja kuuntelee; keila hiipuu ja palaa | fermaatti_013 / _014 / _015 / _016            | sin(pi u) fermaatin sisällä, 45 %
//   puolikuva kasvoista lampun kajossa           | fermaatti_013 ja fermaatti_016                | 1.5 s sisään, 0.9 s ulos
//   keila löytää rungon kerrallaan (pieni käänne) | aksentti_B (matalat iskut) K09:n sisällä      | 0.08 s ennen, 0.5 s siirtymä
//   keilan kirkkaus                              | korkea (puhaltimet) S.pehmea                  | 0.2 / 1.0
//   naava ja oksat heiluvat                      | orkesteri_aanekkyys (S.voima, jousi)          | –
//   keila osuu pöllöön                           | aksentti_A_026 (ennen)                        | 0.6 s
//   pöllö lentää keilan läpi kameran yli         | aksentti_A_026                                | lento 1.5 s
//   kävely loppuu kaatuneen rungon eteen         | aksentti_B_090 .. aksentti_B_091              | smoothstep
//   tarttuu runkoon, keila laskee runkoon        | aksentti_B_090 .. aksentti_B_091              | –
//   runko murtuu kahtia, säleet lentävät         | aksentti_A_027                                | murtuma 0.12 s, säleet 0.9 s
//   päästää irti: palat putoavat, kädet laskevat | fermaatti_017.alku .. fermaatti_018.alku      | putoaminen 0.7 s
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT, kavely, sekoitaAsento } from '../keho.js';
import { ILMEET } from '../hahmo.js';
import { hahmoX, ruutuLeike, ruudussa } from './tunturi.js';

const PITO = 1.2, HAIVYTYS = 2.2, SYTTYY = 0.25, PUTOAA = 0.7, LENTO = 1.5, HIIPUU = 0.45;
const G = 900, X0 = 700, KM = 260;            // maa (y) syvyydellä 1, alku x, px / voimayksikkö, kävelysykli px
const H = 230, Hh = H / 7.5;                                // hahmon korkeus ja pään mitta
const ASKEL = 5.2 * Hh;                                     // kävelysyklin (kaksi askelta) pituus px = suhteessa pään mittaan; mitattu: maassa oleva jalka liikkuu ruudussa maan vauhtia (vaihe = kuljettu matka / ASKEL)
const KEILA = { puoli: 0.24, pituus: 2800, perus: 0.04 };   // puolikulma (rad), pituus (ruudun px), perussuunta (vaaka, hieman alas)
const KULMAT = [0, -0.06, 0.07, -0.02, 0.05, -0.08, 0.02, 0.07, -0.04, 0.03, -0.07, 0.05, 0.0, -0.04, 0.06, -0.02, 0.04];

const P = {
  tausta: '#05070F',
  taivas: ['#0A0F24', '#0F1630', '#141C3C'],
  kauko: '#0E1530', kaukoV: '#131B38', keski: '#0B1126', keskiV: '#10172E', runko: '#080C1B', runkoV: '#0E1428', naavaT: '#161E36', maa: '#090D1C', etu: '#030509',
  kaarna: '#7A5C3E', kaarnaV: '#BC9160', naava: '#D2CFA2', sammal: '#6B6A38', maaValo: '#5E5238', keila: '#F6E7C4',
  pollo: '#B49A78', polloV: '#E3CFA8', polloT: '#141A2C', silma: '#EADFC0',
};

function valmistele(S) {
  const t0 = S.cue('cresc_kaari_004').alku, tLoppu = S.cue('cresc_kaari_005').alku;
  const tLamppu = S.cue('cresc_aalto_020').alku, tEnt = tLamppu + PITO;
  const ferm = ['fermaatti_013', 'fermaatti_014', 'fermaatti_015', 'fermaatti_016'].map((id) => S.cue(id));
  const tA26 = S.cue('aksentti_A_026').t, tA27 = S.cue('aksentti_A_027').t;
  const tB90 = S.cue('aksentti_B_090').t, tB91 = S.cue('aksentti_B_091').t;
  const f17 = S.cue('fermaatti_017').alku, f18 = S.cue('fermaatti_018').alku;
  const iskut = S.cuet('aksentti_B').filter((c) => c.aika > t0 && c.aika < tLoppu).map((c) => c.aika);
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const pys = (t) => {
    let v = 0;
    for (const f of ferm) v = Math.max(v, smooth(f.alku - 0.2, f.alku + 0.3, t) * (1 - smooth(f.loppu - 0.3, f.loppu + 0.2, t)));
    return Math.max(v, smooth(tB90, tB91, t));
  };
  const eten = S.voima((t) => (0.2 + A(t)) * (1 - pys(t)), { massa: 1.2, kitka: 2 });
  const X = (t) => X0 + KM * (eten.paikka(t) - eten.paikka(t0));
  const xG = X(tB91 + 2);
  const heilu = S.voima((t) => A(t) - 0.45, { massa: 2, kitka: 1.2, jousi: 1.5 });
  const kirkas = S.pehmea('korkea', 0.2, 1.0);
  return { t0, tLoppu, tLamppu, tEnt, ferm, tA26, tA27, tB90, tB91, f17, f18, iskut, pys, X, xG, heilu, kirkas };
}

function kamera(t, S, V) {
  const lz = (a, b, k) => Math.exp(lerp(Math.log(Math.max(a, 1e-3)), Math.log(Math.max(b, 1e-3)), clamp(k, 0, 1)));
  const x = V.X(t);
  const sisaan = smooth(V.tEnt, V.tEnt + HAIVYTYS + 1, t);
  let zoom = lz(1, 2.2, sisaan);
  let y = lerp(540, G - H * 0.62, sisaan), px = lerp(960, x + 300, sisaan);
  // puolikuva kasvoista lampun kajossa: fermaatti_013 ja fermaatti_016 (sisään 1.5 s ennen, ulos 0.9 s jälkeen)
  let wF = 0;
  for (const i of [0, 3]) { const f = V.ferm[i]; wF = Math.max(wF, smooth(f.alku - 1.5, f.alku, t) * (1 - smooth(f.loppu, f.loppu + 0.9, t))); }
  zoom = lz(zoom, 5.6, wF * sisaan); y = lerp(y, G - H * 0.77, wF * sisaan); px = lerp(px, x + 85, wF * sisaan);
  // pöllö: laajempi, jotta lento keilan läpi kameran yli näkyy
  const wO = smooth(V.tA26 - 1.4, V.tA26 - 0.3, t) * (1 - smooth(V.tA26 + 1.3, V.tA26 + 2.6, t));
  zoom = lz(zoom, 1.7, wO); y = lerp(y, G - H * 0.8, wO); px = lerp(px, x + 380, wO);
  // runko: puolilähi
  const wR = smooth(V.tB90 - 1.0, V.tB91, t);
  zoom = lz(zoom, 3.2, wR); y = lerp(y, G - H * 0.62, wR); px = lerp(px, V.xG + 90, wR);
  const kehys = 1 - smooth(V.tEnt, V.tEnt + HAIVYTYS, t);
  return { x: px, y, zoom, kehys };
}

// runko: kuusen runko, roikkuvat oksat (havumassa kiiloina) ja naava
function runko(c, o) {
  const { x, y, h, w, vari, valoVari, oksa, naava, siemen, heilu = 0, valoLeveys = 0.25 } = o;
  const X = (u) => x + (hash(siemen) - 0.5) * 0.02 * h * u;
  c.fillStyle = vari;
  c.beginPath(); c.moveTo(X(0) - w * 0.6, y); c.lineTo(X(1) - w * 0.25, y - h); c.lineTo(X(1) + w * 0.25, y - h); c.lineTo(X(0) + w * 0.6, y); c.closePath(); c.fill();
  if (valoVari) { c.fillStyle = valoVari; c.beginPath(); c.moveTo(X(0) - w * 0.6, y); c.lineTo(X(1) - w * 0.25, y - h); c.lineTo(X(1) - w * (0.25 - valoLeveys * 0.5), y - h); c.lineTo(X(0) - w * (0.6 - valoLeveys), y); c.closePath(); c.fill(); }
  for (let i = 0; i < 16; i++) {
    const u = 0.2 + 0.05 * i + 0.03 * hash(siemen * 5 + i), side = i % 2 ? 1 : -1, by = y - u * h, bx = X(u) + side * w * 0.3;
    const l = w * (1.6 + 1.8 * hash(siemen * 7 + i)) * (1.1 - 0.5 * u);
    const ex = bx + side * l, ey = by + l * 0.35;
    // roikkuva havuoksa: kapea kiila oksan alla
    c.fillStyle = oksa; c.beginPath(); c.moveTo(bx, by - w * 0.08); c.quadraticCurveTo(bx + side * l * 0.5, by - l * 0.05, ex, ey); c.lineTo(ex - side * l * 0.15, ey + l * 0.12); c.quadraticCurveTo(bx + side * l * 0.4, by + l * 0.2, bx, by + w * 0.12); c.closePath(); c.fill();
    if (hash(siemen * 11 + i) < 0.6) {
      c.strokeStyle = naava; c.lineWidth = Math.max(1.2, w * 0.045); c.lineCap = 'round';
      for (let j = 0; j < 4; j++) {
        const sx = lerp(bx, ex, 0.35 + 0.18 * j), sy = lerp(by, ey, 0.35 + 0.18 * j), nl = l * (0.4 + 0.55 * hash(siemen * 13 + i * 4 + j));
        const sw = heilu * nl * 0.25 * (0.6 + hash(i + j));
        c.beginPath(); c.moveTo(sx, sy); c.quadraticCurveTo(sx + sw * 0.5, sy + nl * 0.5, sx + sw, sy + nl); c.stroke();
      }
    }
  }
}

// pöllö: istuu (siivet kiinni) tai lentää (siivet auki, lyönnin vaihe)
function pollo(c, o) {
  const { x, y, r, lento = 0, vaihe = 0, vari, valoVari, tumma, silma } = o;
  c.save(); c.translate(x, y);
  if (lento > 0.01) {
    const a = Math.sin(vaihe * 2 * Math.PI) * 0.9 * lento;
    for (const s of [-1, 1]) {
      c.save(); c.scale(s, 1); c.rotate(-a * 0.6);
      c.fillStyle = vari; c.beginPath(); c.moveTo(r * 0.3, -r * 0.4);
      c.bezierCurveTo(r * 1.6, -r * 1.3 * lento, r * 3.4 * lento, -r * 0.6, r * 3.6 * lento, r * 0.1);
      c.bezierCurveTo(r * 2.6 * lento, r * 0.3, r * 1.2, r * 0.6, r * 0.3, r * 0.5); c.closePath(); c.fill();
      c.fillStyle = valoVari; c.beginPath(); c.moveTo(r * 0.4, r * 0.1); c.bezierCurveTo(r * 1.4, r * 0.25, r * 2.4 * lento, r * 0.15, r * 3.4 * lento, r * 0.08); c.bezierCurveTo(r * 2.4 * lento, r * 0.4, r * 1.2, r * 0.6, r * 0.35, r * 0.45); c.closePath(); c.fill();
      c.restore();
    }
  }
  c.fillStyle = vari; c.beginPath(); c.ellipse(0, r * 0.1, r * 0.75, r * 1.05, 0, 0, 2 * Math.PI); c.fill();
  c.fillStyle = valoVari; c.beginPath(); c.ellipse(0, r * 0.35, r * 0.5, r * 0.7, 0, 0, 2 * Math.PI); c.fill();
  c.fillStyle = vari; c.beginPath(); c.ellipse(0, -r * 0.95, r * 0.62, r * 0.55, 0, 0, 2 * Math.PI); c.fill();
  c.fillStyle = valoVari; c.beginPath(); c.ellipse(0, -r * 0.92, r * 0.48, r * 0.4, 0, 0, 2 * Math.PI); c.fill();
  c.fillStyle = silma; for (const s of [-1, 1]) { c.beginPath(); c.ellipse(s * r * 0.2, -r * 0.98, r * 0.13, r * 0.13, 0, 0, 2 * Math.PI); c.fill(); }
  c.fillStyle = tumma; for (const s of [-1, 1]) { c.beginPath(); c.ellipse(s * r * 0.2, -r * 0.98, r * 0.06, r * 0.07, 0, 0, 2 * Math.PI); c.fill(); }
  c.beginPath(); c.moveTo(-r * 0.05, -r * 0.82); c.lineTo(r * 0.05, -r * 0.82); c.lineTo(0, -r * 0.7); c.fill();
  c.restore();
}

// kaatunut runko: nojaa vasemmalla pystyrunkoon (A), oikealla tyvi maassa (B)
const RUNKO_A = (V) => [V.xG - 1.3 * Hh, G - 6.4 * Hh], RUNKO_B = (V) => [V.xG + 4.6 * Hh, G - 0.25 * Hh];
const MURTUMA = 0.36;   // murtumakohta A:sta B:hen (kättensä välissä)

function rungonPalat(t, V) {
  const A = RUNKO_A(V), B = RUNKO_B(V), M = [lerp(A[0], B[0], MURTUMA), lerp(A[1], B[1], MURTUMA)];
  const murt = smooth(V.tA27 - 0.02, V.tA27 + 0.12, t), uP = clamp((t - V.f17) / PUTOAA, 0, 1), pud = uP * uP;
  const k1 = 0.16 * murt + 0.9 * pud, k2 = -0.12 * murt - 0.55 * pud;
  return { A, B, M, murt, k1, k2 };
}

function piirra(K, t, S, V) {
  const x = V.X(t);
  const lamppu = smooth(V.tLamppu, V.tLamppu + SYTTYY, t);
  // keilan kirkkaus: puhaltimet + fermaattien hiipuminen ja paluu
  let himm = 0;
  for (const f of V.ferm) if (t > f.alku && t < f.loppu) himm = Math.max(himm, Math.sin(Math.PI * (t - f.alku) / (f.loppu - f.alku)));
  const I = lamppu * (0.8 + 0.2 * V.kirkas(t)) * (1 - HIIPUU * himm);
  // keilan suunta: vaaka kulkusuuntaan, iskut kääntävät sitä vähän (rungosta toiseen)
  let th = KEILA.perus + KULMAT[0];
  V.iskut.forEach((ti, i) => { const a = KULMAT[(i + 1) % KULMAT.length], b = KULMAT[i % KULMAT.length]; th += (a - b) * smooth(ti - 0.08, ti + 0.5, t); });
  // otsalamppu: pantaan kiinnitetty lamppu otsalla (silmän yläpuolella). Keilan kärki on LAMPUN linssissä (ei silmässä);
  // pää seuraa keilan suuntaa (nyökkäys = keilan kulma), joten kun keila kääntyy, pää ja lamppu kääntyvät mukana.
  const kG = smooth(V.tB90, V.tB91, t) * (1 - smooth(V.f17, V.f18, t));
  const paa = [x + lerp(0.35, 0.75, kG) * Hh, G - lerp(6.95, 6.6, kG) * Hh];   // silmän / kasvon etureunan taso viitetasolla
  const lampPos = (al) => { const rot = (dx, dy) => [dx * Math.cos(al) - dy * Math.sin(al), dx * Math.sin(al) + dy * Math.cos(al)], f = rot(-0.02, -0.34), l = rot(0.15, -0.34); return { body: [paa[0] + f[0] * Hh, paa[1] + f[1] * Hh], lens: [paa[0] + l[0] * Hh, paa[1] + l[1] * Hh] }; };
  const o = K.nakyma(lampPos(0).lens[0], lampPos(0).lens[1], 1);   // alustava kärki tähtäystä varten
  // pöllö: oksalla keilan korkeudella; keila kohdistuu siihen iskussa
  const OWL = { x: V.X(V.tA26) + 600, y: 640, D: 1.5 };
  const uO = (t - V.tA26) / LENTO;
  const Dpollo = uO > 0 ? lerp(OWL.D, 0.05, Math.min(uO, 1) ** 1.6) : OWL.D;   // jatkuva nopeus lähdössä (ei ääretöntä alkunopeutta)
  const oP = K.nakyma(OWL.x, OWL.y, OWL.D);
  const wO = smooth(V.tA26 - 0.6, V.tA26, t) * (1 - smooth(V.tA26 + 0.4, V.tA26 + 1.4, t));
  th = lerp(th, Math.atan2(oP[1] - o[1], oP[0] - o[0]), wO);
  // runko: keila laskee murtumakohtaan
  const Rk = rungonPalat(t, V), mP = K.nakyma(Rk.M[0], Rk.M[1], 1.01);
  th = lerp(th, Math.atan2(mP[1] - o[1], mP[0] - o[0]) + 0.08, kG);
  const paaKulma = clamp((th - KEILA.perus) * 180 / Math.PI * 0.9, -26, 26);   // pään nyökkäys asteina: keila = pään suunta
  const lampA = lampPos(paaKulma * Math.PI / 180), lampO = K.nakyma(lampA.lens[0], lampA.lens[1], 1);
  o[0] = lampO[0]; o[1] = lampO[1];   // kärki lampun linssiin (tähtäys th laskettu alustavasta kärjestä, ero muutama px)
  const kiila = (cc, kerroin = 1) => {
    const L = KEILA.pituus, a = KEILA.puoli * kerroin;
    cc.moveTo(o[0], o[1]); cc.lineTo(o[0] + L * Math.cos(th - a), o[1] + L * Math.sin(th - a)); cc.lineTo(o[0] + L * Math.cos(th + a), o[1] + L * Math.sin(th + a)); cc.closePath();
  };
  const heilu = clamp(V.heilu.paikka(t), -1, 1);
  const valaise = (D, f) => { if (I > 0.01) K.taso(D, (c) => { c.save(); ruutuLeike(c, K, D, (cc) => kiila(cc)); c.globalAlpha = clamp(I / (1 + 0.12 * Math.max(D - 1, 0)), 0, 1); f(c); c.restore(); }); };

  // taivas latvojen välissä ja kaukainen kuusiseinä
  K.taso(30, (c) => K.taivas(c, { kaistat: [{ y: 0, vari: P.taivas[0] }, { y: 200, vari: P.taivas[1] }, { y: 380, vari: P.taivas[2] }] }));
  K.taso(8, (c) => K.metsanreuna(c, { x0: -2000, x1: 6000, y: 760, h: 520, siemen: 3, vari: P.kauko, valoVari: P.kaukoV, valo: 3, tiheys: 1.6 }));
  // runkotasot: pimeä siluetti + keilassa lämmin väripinta
  const tasot = [[4, 26, 34, 5], [2.2, 18, 30, 9], [1.4, 12, 38, 13]];
  for (const [D, n, w, s] of tasot) {
    const lista = [];
    for (let i = 0; i < n * 3; i++) lista.push([-1500 + i * (260 / n) * 12 + 120 * hash(s + i), 1500 + 600 * hash(s * 3 + i), w * (0.7 + 0.6 * hash(s * 5 + i)), s * 10 + i]);
    const yb = G - (G - 640) * (1 - 1 / D) - 10;
    K.taso(D, (c) => { for (const [rx, h, rw, sm] of lista) runko(c, { x: rx, y: yb + 20 * hash(sm), h, w: rw, vari: D > 3 ? P.keski : P.runko, valoVari: D > 3 ? P.keskiV : P.runkoV, oksa: D > 3 ? P.keski : P.runko, naava: P.naavaT, siemen: sm, heilu }); });
    valaise(D, (c) => { for (const [rx, h, rw, sm] of lista) runko(c, { x: rx, y: yb + 20 * hash(sm), h, w: rw, vari: P.kaarna, valoVari: P.kaarnaV, oksa: P.sammal, naava: P.naava, siemen: sm, heilu, valoLeveys: 0.35 }); });
  }
  // pöllön runko ja oksa
  const owlRunko = (c, vari, valoVari, oksa, naava) => {
    runko(c, { x: OWL.x - 40, y: G - (G - 640) * (1 - 1 / OWL.D), h: 1500, w: 40, vari, valoVari, oksa, naava, siemen: 77, heilu });
    c.strokeStyle = vari; c.lineWidth = 7; c.beginPath(); c.moveTo(OWL.x - 40, OWL.y + 26); c.lineTo(OWL.x + 60, OWL.y + 34); c.stroke();
  };
  K.taso(OWL.D + 0.001, (c) => owlRunko(c, P.runko, P.runkoV, P.runko, P.naavaT));
  valaise(OWL.D + 0.001, (c) => owlRunko(c, P.kaarna, P.kaarnaV, P.sammal, P.naava));
  // maa (polku) ja sen valaistu osa
  const maaPolku = (c) => { c.beginPath(); c.moveTo(-3000, 3000); for (let xx = -3000; xx <= 9000; xx += 40) c.lineTo(xx, G - 8 + 6 * Math.sin(xx * 0.01)); c.lineTo(9000, 3000); c.closePath(); };
  K.taso(1.02, (c) => { maaPolku(c); c.fillStyle = P.maa; c.fill(); });
  valaise(1.02, (c) => { maaPolku(c); c.fillStyle = P.maaValo; c.fill(); c.fillStyle = P.sammal; for (let i = 0; i < 160; i++) { const xx = -1000 + i * 60 + 30 * hash(i); c.beginPath(); c.ellipse(xx, G + 8 + 60 * hash(i * 3), 20 + 30 * hash(i * 5), 4, 0, 0, 2 * Math.PI); c.fill(); } });

  // kaatunut runko (hahmon takana, kädet sen päällä); keilassa lämmin
  K.taso(1.01, (c) => {
    const R = Rk, lev = 0.75 * Hh;
    const pala = (p0, p1, piv, k, vari, valoVari) => {
      c.save(); c.translate(piv[0], piv[1]); c.rotate(k); c.translate(-piv[0], -piv[1]);
      const dx = p1[0] - p0[0], dy = p1[1] - p0[1], l = Math.hypot(dx, dy), nx = -dy / l * lev / 2, ny = dx / l * lev / 2;
      c.fillStyle = vari; c.beginPath(); c.moveTo(p0[0] + nx, p0[1] + ny); c.lineTo(p1[0] + nx, p1[1] + ny); c.lineTo(p1[0] - nx, p1[1] - ny); c.lineTo(p0[0] - nx, p0[1] - ny); c.closePath(); c.fill();
      c.fillStyle = valoVari; c.beginPath(); c.moveTo(p0[0] - nx, p0[1] - ny); c.lineTo(p1[0] - nx, p1[1] - ny); c.lineTo(p1[0] - nx * 0.3, p1[1] - ny * 0.3); c.lineTo(p0[0] - nx * 0.3, p0[1] - ny * 0.3); c.closePath(); c.fill();
      c.restore();
    };
    const lit = I * kG > 0.2 || I > 0.3 && t > V.tB90 - 1;
    const [v1, v2] = lit ? [P.kaarna, P.kaarnaV] : [P.runko, P.runkoV];
    if (R.murt < 0.5) pala(R.A, R.B, R.A, 0, v1, v2);
    else { pala(R.A, R.M, R.A, R.k1, v1, v2); pala(R.M, R.B, R.B, R.k2, v1, v2); }
    const u = t - V.tA27;
    if (u > 0 && u < 0.9) for (let i = 0; i < 14; i++) {
      const hv = hash(i * 2.9), vx = (hash(i * 4.1) - 0.5) * 520, vy = -260 - 380 * hv;
      const sx = R.M[0] + vx * u, sy = R.M[1] + vy * u + 900 * u * u;
      c.save(); c.translate(sx, sy); c.rotate(u * 12 * (hv - 0.5)); c.globalAlpha = 1 - u / 0.9; c.fillStyle = P.naava; c.fillRect(-6, -1.5, 12, 3); c.restore();
    }
  });

  // Kullervo
  K.taso(1, (c, KK) => {
    const kW = (1 - V.pys(t)) * smooth(V.t0, V.t0 + 0.6, t);
    const v = (x - X0) / ASKEL;
    let a = { ...ASENNOT.seisoo, ilme: { ...ILMEET.paatos, katseY: -0.1, luomiAukko: 0.6 } };
    if (kW > 0.001) a = sekoitaAsento(a, kavely(v), kW);
    if (kG > 0.001) {
      const R = Rk;
      const yL = (xx) => R.A[1] + (R.B[1] - R.A[1]) * (xx - R.A[0]) / (R.B[0] - R.A[0]);
      const ote = (dx) => [dx, (G - yL(x + dx * Hh)) / Hh];
      const jannite = smooth(V.tB91, V.tA27, t) * (1 - smooth(V.tA27, V.tA27 + 0.4, t));
      const [eX, eY] = ote(1.15), [tX, tY] = ote(0.5);
      const tart = { ...ASENNOT.tarttuu, oksa: 0, ikE: [eX, eY + 0.1 * R.murt, 112, 1], ikT: [tX, tY, 112, 1], s1: ASENNOT.tarttuu.s1 + 6 * jannite,
        ilme: sekoitaIlme(ILMEET.uhma, ILMEET.raivo, jannite) };
      a = sekoitaAsento(a, tart, kG);
    }
    a = { ...a, paa: (a.paa || 0) + paaKulma };
    hahmoX(c, KK, { x, y: G, korkeus: H, suunta: 1, asento: a, varjoAlfa: 0.3 });
    {   // panta pään ympäri + lamppu otsalla (näkyy aina; linssi hohtaa vasta kun lamppu syttyy)
      const [bx, by] = lampA.body, [lx, ly] = lampA.lens, al = paaKulma * Math.PI / 180;
      c.save(); c.strokeStyle = '#1B2236'; c.lineCap = 'round'; c.lineWidth = 0.085 * Hh;
      c.beginPath(); c.moveTo(bx, by + 0.02 * Hh); c.quadraticCurveTo(bx - 0.35 * Hh, by - 0.02 * Hh, bx - 0.68 * Hh, by + 0.2 * Hh); c.stroke();
      c.translate(bx + 0.06 * Hh * Math.cos(al), by + 0.06 * Hh * Math.sin(al)); c.rotate(al);
      c.fillStyle = '#2A3144'; c.beginPath(); c.roundRect(-0.11 * Hh, -0.09 * Hh, 0.24 * Hh, 0.18 * Hh, 0.04 * Hh); c.fill();
      c.fillStyle = '#4A5470'; c.fillRect(-0.11 * Hh, -0.09 * Hh, 0.24 * Hh, 0.03 * Hh);
      c.restore();
      c.fillStyle = P.keila; c.globalAlpha = 0.25 * lamppu; c.beginPath(); c.ellipse(lx, ly, 0.3 * Hh, 0.3 * Hh, 0, 0, 2 * Math.PI); c.fill();
      c.globalAlpha = 0.25 + 0.75 * lamppu; c.beginPath(); c.ellipse(lx, ly, 0.075 * Hh, 0.075 * Hh, 0, 0, 2 * Math.PI); c.fill(); c.globalAlpha = 1;
    }
  });

  // keila itse: kerroksittainen läpikuultava kiila (porrastettu, ei liukuväriä) ja pöly keilassa
  if (I > 0.01) K.taso(0.98, (c) => ruudussa(c, K, 0.98, (cc) => {
    for (const [k, a] of [[1, 0.09], [0.62, 0.09], [0.3, 0.12]]) { cc.globalAlpha = a * I; cc.fillStyle = P.keila; cc.beginPath(); kiila(cc, k); cc.fill(); }
    cc.save(); cc.beginPath(); kiila(cc); cc.clip(); cc.globalAlpha = 0.55 * I; cc.fillStyle = P.keila;
    for (let i = 0; i < 80; i++) { const d = 80 + 1500 * hash(i * 3.3), aa = th + (hash(i * 5.7) - 0.5) * 2 * KEILA.puoli; cc.fillRect(o[0] + d * Math.cos(aa) + 8 * Math.sin(heilu * 3 + i), o[1] + d * Math.sin(aa) + 6 * Math.sin(heilu * 2 + i * 2), 2, 2); }
    cc.restore();
  }));

  // pöllö: lentää keilan läpi kohti kameraa ja sen yli (kasvaa isoksi)
  if (uO < 1 && K.nakyy(Dpollo)) K.taso(Dpollo, (c) => {
    const lento = smooth(0, 0.12, uO), yy = OWL.y - (uO > 0 ? 390 * uO * uO : 0), xx = OWL.x + (uO > 0 ? -260 * uO * uO : 0);
    const valossa = clamp(1 - uO * 1.2, 0, 1) * I;
    pollo(c, { x: xx, y: yy, r: 26, lento, vaihe: Math.max(uO, 0) * LENTO * 3.2, vari: valossa > 0.25 ? P.pollo : P.polloT, valoVari: valossa > 0.25 ? P.polloV : '#2A3150', tumma: P.polloT, silma: P.silma });
  });

  // etuala: lähimmät rungot kehyksenä (pimeät)
  K.taso(0.64, (c) => { for (let i = 0; i < 8; i++) runko(c, { x: -600 + i * 900 + 200 * hash(i * 7), y: 1150, h: 2200, w: 34, vari: P.etu, oksa: P.etu, naava: P.naavaT, siemen: 300 + i, heilu }); });
  K.taso(0.48, (c) => { for (let i = 0; i < 5; i++) runko(c, { x: -300 + i * 1500 + 300 * hash(i * 9), y: 1250, h: 2400, w: 48, vari: P.etu, oksa: P.etu, naava: P.etu, siemen: 400 + i, heilu }); });
}

function sekoitaIlme(a, b, k) { const o = {}; for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) o[key] = lerp(a[key] ?? 0, b[key] ?? 0, k); return o; }

const kortti = teeKortti({
  id: 'k09', otsikko: 'Korpi · lokakuu', paletti: P,
  valo: { kohti: [0.85, -0.2], vari: '#F0DDB4', varjo: '#04060D', heitto: [-0.3, 0.05], reuna: 0.6, savy: 0.5 },
  horisontti: 640, vesiraja: G,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
