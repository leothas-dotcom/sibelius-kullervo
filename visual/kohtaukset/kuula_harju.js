// kuula_harju.js – Lasikuula, T2 kuula 1: harju KESÄLLÄ (B011/A09 t=33,0 ja B015 t=52,5; talvi, hahmo ja pyörä tulevat myöhemmin).
// Sisäkuva (tyyliopas §2.3): koko kuva on harjua. Ei lasia, kaarta, kupolia eikä läpinäkyvää kalvoa. Kuulan oma aine: kultaiset hiutaleet,
// koivun siemenet ja siitepöly leijuvat nesteessä; maisema seisoo, hile elää. Valo: keskikesän aurinko 25° vasemmalla (kuvan ulkopuolella),
// varjot oikealle noin 2,1 x esineen korkeus. Horisontti 28 % korkeudelta. Maisema on oikeaa 3D-geometriaa (harju, kaksi järveä, rinteet),
// projisoitu kamerasta; kamera ei pyöri (kallistus ja kierto vakioita), se vain nousee ja kulkee eteenpäin.
//
// ANKKURITAULUKKO (CLAUDE.md 1, saannot 8–9). Maisema on staattinen ("maisema seisoo, hile elää", storyboard A4).
//   näkyvä asia / liike                          | cue / kanava                                              | aikavakio
//   ravistuksen jälki: hiutaleiden myrsky        | S.ev.iskut cresc_aalto_004:n sisällä (28,9 / 29,56 / 29,96; kortti B007) | nesteen vakiot (kuula.js), lasku = dim_aalto_004 / 1,5
//   myrskyn laskeutuminen (N3 -> N2)             | dim_aalto_003 30,6–32,2 ja dim_aalto_004 33,7–40,6        | LASKU = dim_aalto_004:n kesto / 1,5 (4,6 s)
//   lämpöpylväs vasemmalta, kaari oikealle       | kimalle-virtaus: phi = tempo- ja äänekkyysintegraali       | S.voima (kuula.js), alue siirretty niin että nousuvirta on x≈25 %
//   virtauksen nopeus                            | tempo + orkesteri_aanekkyys (S.voima)                      | massa 3, kitka 1,5 (kuula.js)
//   hileen tiheys ja korkeus                     | orkesteri_aanekkyys (S.pehmea) + melodia_f0               | 0,2 s nousu / 1,5 s lasku (kuula.js)
//   kamera eteenpäin (ei pyöri)                  | orkesteri_aanekkyys: S.voima(0,3 + A, massa 3, kitka 1,5)  | 3 m per voima-sekunti
//   kamera: YK 8 m (B011) -> lasku PK-korkeuteen | fermaatti_001.loppu (31,86) -> tahdin alku 33,28 -> pyyhkäisy 37,52 | smoothstep
//   kamera: nousu 3 m -> 12 m (S15, B015)        | S.ev.pyyhkaisyt[1] (47,44) + 1,2 s                         | smoothstep 1,2 s
//   maailman paikka: kaikki muu                  | ei liikettä (maisema seisoo); varjot, valo ja värit kiinteät | –
// Pois jätetty tässä vaiheessa: Kullervo, pyörä (B011:ssä, B015:ssä), siitepölypilvi männystä (B014 aksentti_A_003), lintuparvi (B016), talvi.
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { KUULAT, AINEET, kimalle, hile, puskuri } from '../kuula.js';
import { piirraPyora, TOIMINNOT } from '../keho.js';

const W = 1920, H = 1080, CXs = 960, CYs = 540;
const F = 955;                                        // polttoväli (px)
const KALLISTUS = (14 * Math.PI) / 180;               // kameran kallistus alas: horisontti = 540 - F tan 14° = 302 (28 %)
const KAANTO = -0.14;                                 // kameran kierto (rad): katoamispiste oikealle (ei keskelle)
const HOR = CYs - F * Math.tan(KALLISTUS);
const VESI = -12;                                     // vedenpinta tien tasosta (m)
const TAN_AURINKO = Math.tan((25 * Math.PI) / 180);   // aurinko 25° -> varjon pituus 1 / tan = 2,14 x korkeus
const VARJO_PIT = 1 / TAN_AURINKO;
const VARJO_DIR = (() => { const x = 0.98, z = -0.2, l = Math.hypot(x, z); return [x / l, z / l]; })();   // oikealle ja hieman kohti kameraa
const ETENEMIS_M = 3;                                 // kameran matka metreinä per voima-sekunti
const HC = { yk: 18, pk: 3.2, la: 16 };                // kameran korkeus tien yllä: yleiskuva, pyörän kanssa, ylhäältä (B015; harju on ~100 m leveä, joten 'LA' = 16 m (tuottaja 12–20 m): katse 24° alas, harju kapenee kohti horisonttia ja molemmat järvet näkyvät sivuilla)
const KALL_LA = (24 * Math.PI) / 180;                  // B015: viistokulma, katse 24° alas: horisontti ~11 % korkeudelta
const KALL_S = 3.2;                                    // kallistuksen kesto (s): huippunopeus alle 20 °/s
const NOUSU_S = 1.2;                                  // S15 nousu (storyboard)
const LASKU_JAKO = 1.5;                               // laskeutumisaika = dim_aalto_004:n kesto / tämä
// Virtausalue: kimalle kiertää kahta rullaa (keskipisteet 0,27 W ja 0,73 W, vaakasäde 0,27 W). Alue on valittu niin, että oikea rulla on yksi iso
// soikio, joka peittää koko kuvan (keskipiste x≈900, vaakasäde 1300, pystysäde 730); vasen rulla ja rullien päällekkäisyys jäävät kuvan ulkopuolelle.
// Hiutaleet nousevat kuvan vasemmassa laidassa, kaartuvat ylhäältä oikealle ja laskevat oikealla. Keskellä (silmässä) on harvempaa (vapaa-ympyrä keskikokoisille).
const ALUE = [-2604, -310, 2196, 1390];
const ALUE_SUHDE = ((ALUE[2] - ALUE[0]) * (ALUE[3] - ALUE[1])) / (W * H);   // maaran korotus, jotta näkyvä tiheys on sama kuin koko kuvassa
const ALUE_MITT = H / (ALUE[3] - ALUE[1]);            // kimalle skaalaa kokoa alueen korkeudella: tämä kumoaa sen
const LUM_W = 96, LUM_H = 54;

const V = KUULAT.harju.vari;
const HAZE = '#C9DDD2';

// ------------------------------------------------------------------------------------------------------------------
// Värit
// ------------------------------------------------------------------------------------------------------------------
const rgb = (h) => { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
const seko = (a, b, k) => {
  const A = rgb(a), B = rgb(b);
  return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * k).toString(16).padStart(2, '0')).join('');
};
const ilma = (vari, d) => seko(vari, HAZE, 0.8 * (1 - Math.exp(-Math.max(d, 0) / 620)));   // ilmaperspektiivi etäisyyden (m) mukaan

const MAA = { valo2: '#D9CF70', valo: '#D0C964', keski: '#B1AC49', varjo: '#7E8734', syva: '#5C6E2E' };
const TIE = { valo: '#EBDDAE', varjo: '#BBA76E', ura: '#CDB87F', ruoho: '#A9A650' };
const RANTA = '#CDBE7C';
const MANTY = { vari: '#1C4733', valo: '#4F9462', runko: '#5E3E29' };
const VESI_Z = [4000, 2200, 1200, 700, 420, 250, 150, 85, 48, 26, 12];
const VESI_VARIT = ['#C0DCE2', '#AED2DD', '#9CC8D8', '#8ABDD3', '#79B2CC', '#69A6C4', '#5C9ABB', '#518FB2', '#4885A9', '#407CA1', '#397399'];
const LAHI = [0.0, 0.12, 0.26, 0.42, 0.6, 0.78, 0.94, 1.0];   // rinteen jako: 0 = harjun reuna (5,5 m), 1 = ranta

// ------------------------------------------------------------------------------------------------------------------
// Maaston geometria (metriä): X sivulle, Y ylös (0 = tien taso), Z eteenpäin
// ------------------------------------------------------------------------------------------------------------------
const xc = (Z) => 2 + 9 * Math.sin(Z / 150 + 0.4) + 4 * Math.sin(Z / 57 + 1.9);
const wl = (Z) => 46 + 12 * Math.sin(Z / 110 + 0.5) + 7 * Math.sin(Z / 37 + 2.2);
const wr = (Z) => 60 + 14 * Math.sin(Z / 130 + 2.9) + 8 * Math.sin(Z / 43 + 0.6);
function ground(X, Z) {
  const dx = X - xc(Z), a = Math.abs(dx), w = dx < 0 ? wl(Z) : wr(Z);
  if (a <= 5.5) return -0.25 * (a / 5.5) * (a / 5.5);
  const u = clamp((a - 5.5) / (w - 5.5), 0, 1);
  return -0.25 + (VESI + 0.25) * (0.5 * u + 0.5 * u * u * (3 - 2 * u));
}

// ------------------------------------------------------------------------------------------------------------------
// Kiinteä maailma (deterministinen, hash): männyt, koivut, lohkareet, saaret, kasvilaikut, veden välkkeet
// ------------------------------------------------------------------------------------------------------------------
const MAENNYT = [];
for (let i = 0; i < 330; i++) {
  const q = (k) => hash(i * 7.31 + k * 3.17 + 11);
  const Z = 6 + 1250 * Math.pow(q(1), 2.3);
  const puoli = q(2) < 0.36 ? -1 : 1;
  if (puoli < 0 && Z < 130) continue;                                       // vasen puoli auki lähellä: aurinko ja järvi näkyvät
  const w = puoli < 0 ? wl(Z) : wr(Z);
  if (q(5) > 0.5 + 0.5 * Math.sin(Z / 41 + puoli * 2.0) + 0.1) continue;   // harvennukset: näköalat järville
  const a = (Z < 140 ? 9 : 6.2) + (w - 9) * Math.pow(q(3), 1.3) * 0.9;
  const X = xc(Z) + puoli * a;
  MAENNYT.push({ X, Y: ground(X, Z), Z, h: 14 + 8 * q(4), s: i * 3.7 + 1, puoli });
}
const KOIVUT = [];
for (let i = 0; i < 16; i++) {
  const q = (k) => hash(i * 5.17 + k * 2.71 + 301);
  const Z = 10 + 260 * Math.pow(q(1), 1.7), puoli = q(2) < 0.5 ? -1 : 1, w = puoli < 0 ? wl(Z) : wr(Z);
  const X = xc(Z) + puoli * (4.8 + (w - 6) * 0.45 * q(3));
  KOIVUT.push({ X, Y: ground(X, Z), Z, h: 9 + 5 * q(4), s: i * 2.3 + 5 });
}
const LOHKAREET = [];
for (let i = 0; i < 46; i++) {
  const q = (k) => hash(i * 4.43 + k * 1.93 + 701);
  const Z = 9 + 520 * Math.pow(q(1), 1.8), puoli = q(2) < 0.5 ? -1 : 1, w = puoli < 0 ? wl(Z) : wr(Z);
  const X = xc(Z) + puoli * (3.4 + (w - 5) * 0.8 * Math.pow(q(3), 1.3));
  LOHKAREET.push({ X, Y: ground(X, Z), Z, r: 0.5 + 1.0 * q(4), s: i * 1.7 + 3 });
}
const KIVIKKO = [];   // lisäkivikko rinteillä: näkyy vain korkealta (hk), ei muuta 33,0-kuvaa
for (let i = 0; i < 140; i++) {
  const q = (k) => hash(i * 6.13 + k * 2.03 + 4001);
  const Z = 20 + 330 * Math.pow(q(1), 1.3), puoli = q(2) < 0.5 ? -1 : 1, w = puoli < 0 ? wl(Z) : wr(Z);
  const X = xc(Z) + puoli * (6 + (w - 8) * Math.pow(q(3), 0.8));
  KIVIKKO.push({ X, Y: ground(X, Z), Z, r: 0.9 + 1.7 * q(4), s: i * 2.9 + 7 });
}
const KASVIT = [];
for (let i = 0; i < 900; i++) {
  const q = (k) => hash(i * 3.91 + k * 2.17 + 1301);
  const Z = 5 + 700 * Math.pow(q(1), 1.9), puoli = q(2) < 0.5 ? -1 : 1, w = puoli < 0 ? wl(Z) : wr(Z);
  const X = xc(Z) + puoli * (2.6 + (w - 3) * Math.pow(q(3), 0.9));
  if (ground(X, Z) < VESI + 2.4) continue;   // ei kasvilaikkuja rantahiekalle (puoliksi veden päällä)
  KASVIT.push({ X, Y: ground(X, Z), Z, r: 0.4 + 1.3 * q(4), laji: q(5) < 0.62 ? 0 : q(5) < 0.9 ? 1 : 2 });
}
const SAARET = [{ X: -190, Z: 330, rx: 46, rz: 26, n: 7, s: 11 }, { X: 215, Z: 560, rx: 70, rz: 34, n: 9, s: 23 }, { X: -330, Z: 820, rx: 90, rz: 40, n: 8, s: 31 }];
const VEDEN_VALKKEET = [];
for (let i = 0; i < 900; i++) {
  const q = (k) => hash(i * 2.77 + k * 1.31 + 2001);
  VEDEN_VALKKEET.push({ X: -700 + 1400 * q(1), Z: 18 + 2700 * Math.pow(q(2), 2.0), L: 3 + 11 * q(3), vaalea: q(4) < 0.52 });
}
for (let i = 0; i < 700; i++) {   // auringon kiilto vedessä (vasemmalla)
  const q = (k) => hash(i * 1.93 + k * 2.41 + 3001);
  VEDEN_VALKKEET.push({ X: -480 + 440 * q(1), Z: 30 + 900 * Math.pow(q(2), 1.6), L: 2 + 5 * q(3), vaalea: true, kiilto: true });
}
// etumänty ja lohkareet kameran läheisyydessä (tie nojaa mäntyyn oikealla)
const ETUMANTY = { X: xc(27) + 6.8, Z: 27, h: 23, s: 17.3 };   // lähin mänty tien vieressä: pyörä nojaa siihen (B011)
ETUMANTY.Y = ground(ETUMANTY.X, ETUMANTY.Z);
const ETULOHKAREET = [
  { dX: 2.8, dZ: -1.6, r: 1.7, s: 2 }, { dX: 4.4, dZ: 0.6, r: 1.2, s: 5 }, { dX: 1.6, dZ: 2.6, r: 0.9, s: 9 }, { dX: 6.0, dZ: -2.4, r: 1.4, s: 13 },
].map((b) => { const X = ETUMANTY.X + b.dX, Z = ETUMANTY.Z + b.dZ; return { X, Z, Y: ground(X, Z), r: b.r, s: b.s, etu: true }; });

// ------------------------------------------------------------------------------------------------------------------
// Projektio: kamera {x, y (korkeus tien yllä), z}; kierto ja kallistus vakioita
// ------------------------------------------------------------------------------------------------------------------
function teeProj(cam) {
  const kal = cam.kall === undefined ? KALLISTUS : cam.kall;
  const cy = Math.cos(KAANTO), sy = Math.sin(KAANTO), cp = Math.cos(kal), sp = Math.sin(kal);
  return (X, Y, Z) => {
    const rx = X - cam.x, ry = Y - cam.y, rz = Z - cam.z;
    const x1 = rx * cy - rz * sy, z1 = rx * sy + rz * cy;
    const zc = -ry * sp + z1 * cp, yc = ry * cp + z1 * sp;
    if (zc < 0.45) return null;
    const k = F / zc;
    return [CXs + x1 * k, CYs - yc * k, k, zc];
  };
}

// ------------------------------------------------------------------------------------------------------------------
// Piirtoapurit
// ------------------------------------------------------------------------------------------------------------------
const poly = (c, pts) => { c.beginPath(); pts.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]))); c.closePath(); };
const taytto = (c, pts, vari) => { poly(c, pts); c.fillStyle = vari; c.fill(); c.strokeStyle = vari; c.lineWidth = 0.9; c.stroke(); };   // saumaton

function varjoKapseli(c, K, P, X0, Z0, pit, r0, r1, alfa) {   // varjo maassa kosketuskohdasta valosta poispäin (korkeus maaston mukaan)
  const dx = VARJO_DIR[0], dz = VARJO_DIR[1], nx = -dz, nz = dx, N = Math.max(3, Math.ceil(pit / 1.5)), L = [], R = [];
  let uEnd = 1;
  for (let k = 0; k <= N; k++) {
    const u = k / N, X = X0 + dx * pit * u, Z = Z0 + dz * pit * u, r = lerp(r0, r1, u);
    if (k > 0 && ground(X, Z) < -1.6) { uEnd = (k - 1) / N; break; }   // varjo päättyy rantaan (ei veden päälle)
    L.push([X + nx * r, Z + nz * r]); R.push([X - nx * r, Z - nz * r]);
  }
  const tip = [X0 + dx * pit * uEnd + dx * r1 * 0.5, Z0 + dz * pit * uEnd + dz * r1 * 0.5];
  const ring = L.concat([tip], R.reverse());
  const pts = [];
  for (const [X, Z] of ring) { const p = P(X, ground(X, Z), Z); if (!p) return; pts.push(p); }
  const a0 = c.globalAlpha;
  c.save();
  c.globalCompositeOperation = 'multiply'; c.globalAlpha = alfa * a0; c.fillStyle = K.valo.varjo;
  poly(c, pts); c.fill();
  c.restore();
}

function piirraManty(c, K, P, cam, m, o = {}) {
  const b = P(m.X, m.Y, m.Z), top = P(m.X, m.Y + m.h, m.Z);
  if (!b || !top) return;
  const hpx = b[1] - top[1];
  if (hpx < 5 || b[1] > H + 1500 || b[0] < -hpx || b[0] > W + hpx) return;
  const d = m.Z - cam.z;
  if (!o.pieni && d < 520) varjoKapseli(c, K, P, m.X, m.Z, VARJO_PIT * m.h * 0.5, 0.4, 0.3, 0.5), varjoKapseli(c, K, P, m.X, m.Z, VARJO_PIT * m.h * 0.98, 0.2 * m.h, 0.12 * m.h, 0.5);
  const tt = 0;   // puut piirretään aina pystyyn (ei ristikuvaa latvuslevyihin)
  if (tt < 0.98) { c.save(); c.globalAlpha = 1 - tt; K.manty(c, { x: b[0], y: b[1], h: hpx, siemen: m.s, tuuli: 0.05, vari: ilma(MANTY.vari, d), valoVari: ilma(MANTY.valo, d), runko: ilma(MANTY.runko, d), valo: 0.05 }); c.restore(); }
  if (tt > 0.02) {
    const r = 0.17 * m.h * b[2], tp = P(m.X, m.Y + m.h * 0.92, m.Z) || top;
    c.save(); c.globalAlpha = tt;
    c.strokeStyle = ilma(MANTY.runko, d); c.lineWidth = Math.max(1, 0.45 * b[2]); c.beginPath(); c.moveTo(b[0], b[1]); c.lineTo(tp[0], tp[1]); c.stroke();
    c.fillStyle = ilma(MANTY.vari, d); c.beginPath(); c.ellipse(tp[0], tp[1], r, r * 0.82, 0, 0, Math.PI * 2); c.fill();
    c.fillStyle = ilma(MANTY.valo, d); c.beginPath(); c.ellipse(tp[0] - r * 0.28, tp[1] - r * 0.2, r * 0.62, r * 0.5, 0, 0, Math.PI * 2); c.fill();
    c.restore();
  }
}

function lohkareenMuoto(c, x, y, rx, hh, s, vari, valoV) {
  const w = (k) => 0.88 + 0.24 * hash(s * 3.1 + k);
  const pts = [[x - rx, y], [x - rx * 0.92 * w(1), y - hh * 0.5], [x - rx * 0.5 * w(2), y - hh * 0.93], [x + rx * 0.08, y - hh * w(3)], [x + rx * 0.6 * w(4), y - hh * 0.8], [x + rx * 0.97 * w(5), y - hh * 0.38], [x + rx, y], [x + rx * 0.3, y + hh * 0.1], [x - rx * 0.5, y + hh * 0.08]];
  c.fillStyle = vari; poly(c, pts); c.fill();
  if (valoV) {   // valon puoli (vasen ja ylä): yksi kova fasetti
    c.fillStyle = valoV; poly(c, [pts[0], pts[1], pts[2], pts[3], [x + rx * 0.02, y - hh * 0.5], [x - rx * 0.32, y - hh * 0.12]]); c.fill();
  }
  return pts;
}

function piirraLohkare(c, K, P, cam, m, o = {}) {
  const b = P(m.X, m.Y, m.Z);
  if (!b) return;
  const rx = m.r * b[2] * 1.15, hh = m.r * b[2] * 1.3;
  if (rx < 1.5 || b[1] > H + 800 || b[0] < -rx - 40 || b[0] > W + rx + 40) return;
  const d = m.Z - cam.z;
  if (!o.pieni) {
    if (m.etu) K.heittoVarjo(c, { x: b[0], y: b[1], alfa: 0.55, kehys: [b[0] - rx - 4, b[1] - hh * 1.3, b[0] + rx + 4, b[1] + 4] }, (bb) => lohkareenMuoto(bb, b[0], b[1], rx, hh, m.s, '#000', null));
    else varjoKapseli(c, K, P, m.X, m.Z, VARJO_PIT * m.r * 1.1, m.r * 0.95, m.r * 0.7, 0.5);
  }
  lohkareenMuoto(c, b[0], b[1], rx, hh, m.s, ilma('#7A716E', d), ilma('#CBBFB0', d));
  c.fillStyle = ilma('#9C9189', d); c.fillRect(b[0] + rx * 0.35, b[1] - hh * 0.28, rx * 0.5, Math.max(1, hh * 0.1));   // halkeama / sammaleraita
}

function piirraSaari(c, K, P, cam, s, o) {
  const d = s.Z - cam.z, ring = [], top = [];
  for (let k = 0; k < 28; k++) {
    const a = (k / 28) * Math.PI * 2, wob = 0.86 + 0.28 * hash(s.s + k * 1.7);
    const X = s.X + Math.cos(a) * s.rx * wob, Z = s.Z + Math.sin(a) * s.rz * wob;
    const p = P(X, VESI, Z), q = P(s.X + Math.cos(a) * s.rx * wob * 0.7, VESI + 2.6, s.Z + Math.sin(a) * s.rz * wob * 0.7);
    if (!p || !q) return;
    ring.push(p); top.push(q);
  }
  const c0 = P(s.X, VESI, s.Z);
  if (!c0) return;
  // heijastus veteen (peilaus vedenpinnan yli) ja saaren kaksisävyinen maa
  const peili = [];
  for (let k = 0; k < 28; k++) { const a = (k / 28) * Math.PI * 2, wob = 0.86 + 0.28 * hash(s.s + k * 1.7); const q = P(s.X + Math.cos(a) * s.rx * wob * 0.7, VESI - 4.2 - 9 * (1 - Math.abs(Math.sin(a))) , s.Z + Math.sin(a) * s.rz * wob * 0.7); if (q) peili.push(q); }
  if (peili.length > 4) taytto(c, peili, seko(ilma('#3E7A62', d), '#4A8DB6', 0.45));
  taytto(c, ring, ilma(MAA.varjo, d));
  taytto(c, top, ilma(MAA.keski, d));
  c.save(); c.beginPath(); poly(c, top); c.clip();   // valon puoli (vasen)
  c.translate(-s.rx * c0[2] * 0.35, 0); poly(c, top); c.fillStyle = ilma(MAA.valo, d); c.fill(); c.restore();
  const hasi = P(s.X, VESI + 2.6, s.Z);
  for (let k = 0; k < s.n; k++) {
    const a = (k / s.n) * 6.28 + hash(s.s + k) * 0.8, rr = 0.55 * (0.4 + 0.6 * hash(s.s + k * 2.2));
    const X = s.X + Math.cos(a) * s.rx * rr, Z = s.Z + Math.sin(a) * s.rz * rr;
    piirraManty(c, K, P, cam, { X, Y: VESI + 2.6, Z, h: 10 + 6 * hash(s.s + k * 3.1), s: s.s * 3 + k * 7 }, { pieni: o.pieni });
  }
  void hasi;
}

// ------------------------------------------------------------------------------------------------------------------
// Koko maisema yhdelle kameralle (kuvan 1920x1080-koordinaatit; c voi olla pieni luminanssipuskuri, o.pieni = ei hienoja yksityiskohtia)
// ------------------------------------------------------------------------------------------------------------------
function maisema(c, K, cam, o = {}) {
  const P = teeProj(cam);
  const kal = cam.kall === undefined ? KALLISTUS : cam.kall, hor = CYs - F * Math.tan(kal);   // horisontin rivi (negatiivinen = kuvan yläpuolella)
  const rowFar = (P(0, VESI, 2600) || [0, hor + 12])[1];

  // 1. taivas: litteät kaistat (lämmin horisonttikaista), pilvet valon puolelta kirkkaita
  { const g = c.createLinearGradient(0, -400, 0, rowFar + 40);   // yksi tasainen liukuma (ei portaita)
    g.addColorStop(0, '#93C3D6'); g.addColorStop(0.45, '#A9D2D7'); g.addColorStop(0.75, '#CBE3D2'); g.addColorStop(1, '#F2EBBF');
    c.fillStyle = g; c.fillRect(-100, -500, W + 200, rowFar + 541); }
  for (const [x, y, l, k, s] of [[360, 128, 620, 90, 3], [1290, 92, 760, 100, 8], [980, 232, 380, 52, 19]]) K.pilvi(c, { x, y, l, k, siemen: s, vari: '#FFF8DE', varjo: '#EFE4B9' });

  // 2. vesi: vaakakaistat etäisyyden mukaan (kova raja), välkkeet vedessä (suurimmat vasemmalla auringon puolella)
  c.fillStyle = VESI_VARIT[0]; c.fillRect(-100, Math.max(-100, hor - 6), W + 200, H + 400);
  for (let i = 1; i < VESI_Z.length; i++) {   // kaista i alkaa viivasta, joka on VESI_Z[i-1] edessä (viiva kallistuu kameran kierron mukaan)
    const pa = P(cam.x - 3000, VESI, cam.z + VESI_Z[i - 1]), pb = P(cam.x + 3000, VESI, cam.z + VESI_Z[i - 1]);
    if (!pa || !pb) { if (kal > 0.6) { c.fillStyle = VESI_VARIT[i]; c.fillRect(-100, -100, W + 200, H + 400); } continue; }
    c.fillStyle = VESI_VARIT[i]; poly(c, [pa, pb, [pb[0], H + 3000], [pa[0], H + 3000]]); c.fill();
  }
  if (!o.pieni) {
    const ds = VEDEN_VALKKEET.map((v) => ({ v, p: P(v.X, VESI, v.Z) })).filter((e) => e.p && e.p[1] > hor + 2 && e.p[1] < H + 20).sort((a, b) => b.v.Z - a.v.Z);
    for (const { v, p } of ds) {
      const len = v.L * p[2], th = clamp(len * 18 / p[3], 1.0, 9) * 0.3 + 1.1;
      if (len < 2) continue;
      c.fillStyle = v.kiilto ? '#FFF4C8' : v.vaalea ? (v.X < cam.x ? '#EAF5F0' : '#CBE4EC') : '#3578A6';
      c.fillRect(p[0] - len / 2, p[1] - th / 2, len, th);
    }
  }

  // 3. kaukorannat: pehmeät siniset vaarat ja kaksi metsänrajaa (ilmaperspektiivi), leikataan vedenrajaan
  c.save(); c.beginPath(); c.rect(-10, 0, W + 20, rowFar + 1); c.clip();
  K.vaara(c, { x0: -300, x1: 2300, y: rowFar - 1, h: 34, siemen: 4, vari: '#B3CFD2', valoVari: '#C5DDD9', valo: 4, alas: 6 });
  K.metsanreuna(c, { x0: -300, x1: 2300, y: rowFar, h: 17, siemen: 3, vari: '#8CB4A5', valoVari: '#A6C8B6', valo: 3, tiheys: 1.2 });
  c.restore();
  c.save(); c.beginPath(); c.rect(-10, rowFar - 30, W + 20, 40); c.clip();
  K.metsanreuna(c, { x0: -300, x1: 760, y: rowFar + 4, h: 12, siemen: 9, vari: '#78A390', valoVari: '#94BBA3', valo: 3, tiheys: 1.1 });
  K.metsanreuna(c, { x0: 1390, x1: 2300, y: rowFar + 5, h: 11, siemen: 12, vari: '#78A390', valoVari: '#94BBA3', valo: 3, tiheys: 1.1 });
  c.restore();

  // 4. harju: viipaleet kaukaa lähelle, kasvit, puut, lohkareet ja saaret samassa syvyysjärjestyksessä
  const Zs = [];
  for (let z = cam.z + lerp(2.2, 0.2, clamp((kal - KALLISTUS) / 0.4, 0, 1)); z < 1600;) { Zs.push(z); z += Math.max(1.0, (z - cam.z) * 0.032); }
  const kork = (dx, Z) => ground(xc(Z) + dx, Z);
  const vii = Zs.map((Z) => {
    const wL = wl(Z), wR = wr(Z), xs = xc(Z), dxs = [];
    for (const f of LAHI) dxs.push(-(5.5 + f * (wL - 5.5)));
    dxs.push(-2.2, 2.2, -3.6, 3.6, -4.6, 4.6);
    for (let i = LAHI.length - 1; i >= 0; i--) dxs.push(5.5 + LAHI[i] * (wR - 5.5));
    dxs.sort((a, b) => a - b);
    return dxs.map((dx) => ({ dx, p: P(xs + dx, kork(dx, Z), Z), Y: kork(dx, Z) }));
  });
  const hk = smooth(0.3, 0.41, kal);   // korkea kamera: kivikko ja rinteiden muoto (jatkuva siirtymä, 33,0 ei muutu)
  const aurinkoXY = [-Math.cos(Math.PI * 25 / 180), Math.sin(Math.PI * 25 / 180)];
  const ops = [];
  const tasoVari = (a, b, d, tie, olka) => {   // kaistan väri: valaistus normaalista (aurinko vasemmalla 25°), kolme kovaa sävyä
    const dX = b.dx - a.dx, dY = b.Y - a.Y, l = Math.hypot(dX, dY) || 1, nx = -dY / l, ny = dX / l;
    const lam = nx * aurinkoXY[0] + ny * aurinkoXY[1], dd = lam - Math.sin(Math.PI * 25 / 180);
    if (tie) return dd < -0.2 ? TIE.varjo : TIE.valo;
    const vanha = olka ? MAA.valo : dd > 0.14 ? MAA.valo2 : dd > -0.1 ? MAA.valo : dd > -0.26 ? MAA.keski : dd > -0.4 ? MAA.varjo : MAA.syva;
    if (hk < 0.01) return vanha;
    // leveä liukuma koko lakea pitkin: valoisuus riippuu paikasta harjanteen poikki (noin neljännes rinteen leveydestä), ei paikallisesta kaltevuudesta; vain valoisuus muuttuu, ei sävy
    const mx = (a.dx + b.dx) / 2, lev = 0.25 * (mx < 0 ? 46 : 60);
    const g = dY / (dX || 1), Lv = clamp(0.5 - 0.5 * Math.tanh((mx + 3) / lev) + g * 0.35, 0, 1);   // 0 varjo .. 1 valo
    const pohja = MAA.keski, valoV = seko(pohja, '#FFFFFF', 0.2), varjoV = seko(pohja, '#000000', 0.3);
    const uusi = Lv < 0.5 ? seko(varjoV, pohja, Lv * 2) : seko(pohja, valoV, (Lv - 0.5) * 2);
    return seko(vanha, uusi, hk);
  };
  for (let i = 0; i + 1 < Zs.length; i++) {
    ops.push({ z: Zs[i + 1], f: () => {
      const A = vii[i], B = vii[i + 1], d = Zs[i] - cam.z, nb = A.length - 1;
      // heijastus vedessä: harjun rinteet peilautuvat vedenpinnan yli (litteä tumma vihreä, peittyy omalla rinteellä ja lähemmillä viipaleilla)
      if (!o.pieni) {
        const vv = VESI_VARIT[Math.max(0, VESI_Z.findIndex((z) => z <= d))], rv = seko(vv, ilma('#2B6650', d), 0.55);
        for (const [js, jm] of [[0, 7], [nb, 14]]) {
          const a0 = A[js].p, b0 = B[js].p;
          const a1 = P(xc(Zs[i]) + A[jm].dx, 2 * VESI - A[jm].Y, Zs[i]), b1 = P(xc(Zs[i + 1]) + B[jm].dx, 2 * VESI - B[jm].Y, Zs[i + 1]);
          if (a0 && b0 && a1 && b1) taytto(c, [b0, b1, a1, a0], rv);
        }
      }
      for (let j = 0; j < nb; j++) {
        const a0 = A[j].p, a1 = A[j + 1].p, b0 = B[j].p, b1 = B[j + 1].p;
        if (!a0 || !a1 || !b0 || !b1) continue;
        const dxm = (A[j].dx + A[j + 1].dx) / 2, tie = Math.abs(dxm) < 2.3, olka = !tie && Math.abs(dxm) < 5.6;
        let vari = tie ? tasoVari(A[j], A[j + 1], d, true) : tasoVari(A[j], A[j + 1], d, false, olka);
        if (j === 0 || j === nb - 1) vari = RANTA;                     // rantahiekka ensimmäisellä kaistalla
        if (!tie && !olka && (j === 1 || j === nb - 2) && vari === MAA.valo2) vari = MAA.valo;
        taytto(c, [b0, b1, a1, a0], ilma(vari, d));
      }
      // pyörätien urat (kaksi tummaa viivaa) ja keskiruoho; vain lähellä ja keskellä
      if (!o.pieni && d < 220) {
        const r = (S, dx) => { const Zz = S === A ? Zs[i] : Zs[i + 1]; return P(xc(Zz) + dx, ground(xc(Zz) + dx, Zz), Zz); };
        for (const [dx, vari, lw] of [[-0.85, TIE.ura, 0.34], [0.85, TIE.ura, 0.34], [0, TIE.ruoho, 0.42]]) {
          const ra = r(A, dx), rb = r(B, dx);
          if (!ra || !rb) continue;
          c.strokeStyle = ilma(vari, d); c.lineWidth = Math.max(0.6, lw * ra[2]); c.lineCap = 'round';
          c.beginPath(); c.moveTo(ra[0], ra[1]); c.lineTo(rb[0], rb[1]); c.stroke();
        }
      }
    } });
  }
  for (const k of KASVIT) {
    if (k.Z < cam.z - 20) continue;
    ops.push({ z: k.Z, f: () => {
      const p = P(k.X, k.Y, k.Z), q = P(k.X, k.Y, k.Z + k.r), r = P(k.X + k.r, k.Y, k.Z);
      if (!p || !q || !r) return;
      const rx = Math.abs(r[0] - p[0]) * 1.1, ry = Math.abs(p[1] - q[1]);
      if (rx < 1.2 || rx > 140 || p[0] < -rx || p[0] > W + rx || p[1] > H + 50) return;
      const d = k.Z - cam.z, lit = k.X < xc(k.Z);
      c.fillStyle = ilma(k.laji === 0 ? (lit ? MAA.keski : MAA.varjo) : k.laji === 1 ? (lit ? '#C9C458' : MAA.keski) : '#8D9A3E', d);
      c.beginPath(); c.ellipse(p[0], p[1], rx, Math.max(0.7, ry), 0, 0, Math.PI * 2); c.fill();
    } });
  }
  for (const m of MAENNYT) { if (m.Z > cam.z - 20) ops.push({ z: m.Z, f: () => piirraManty(c, K, P, cam, m, o) }); }
  for (const b of KOIVUT) {
    if (b.Z < cam.z - 20) continue;
    ops.push({ z: b.Z, f: () => {
      const p = P(b.X, b.Y, b.Z), t = P(b.X, b.Y + b.h, b.Z);
      if (!p || !t) return;
      const hpx = p[1] - t[1], d = b.Z - cam.z;
      if (hpx < 8 || p[0] < -hpx || p[0] > W + hpx) return;
      if (!o.pieni) varjoKapseli(c, K, P, b.X, b.Z, VARJO_PIT * b.h * 0.9, 0.2 * b.h, 0.1 * b.h, 0.5);
      K.koivu(c, { x: p[0], y: p[1], h: hpx, siemen: b.s, tuuli: 0.05, runko: ilma('#F4EBD6', d), runkoV: ilma('#B9AE98', d), laikku: ilma('#2A2630', d), lehti: ilma('#6E9248', d), lehtiValo: ilma('#C7D766', d) });
    } });
  }
  for (const b of LOHKAREET.concat(ETULOHKAREET)) { if (b.Z > cam.z - 20) ops.push({ z: b.Z, f: () => piirraLohkare(c, K, P, cam, b, o) }); }
  if (hk > 0.02) for (const b of KIVIKKO) { if (b.Z > cam.z - 20) ops.push({ z: b.Z, f: () => { c.save(); c.globalAlpha = hk; piirraLohkare(c, K, P, cam, b, o); c.restore(); } }); }
  for (const s of SAARET) ops.push({ z: s.Z, f: () => piirraSaari(c, K, P, cam, s, o) });
  if (ETUMANTY.Z > cam.z - 20) ops.push({ z: ETUMANTY.Z, f: () => {
    const b = P(ETUMANTY.X, ETUMANTY.Y, ETUMANTY.Z), t = P(ETUMANTY.X, ETUMANTY.Y + ETUMANTY.h, ETUMANTY.Z);
    if (!b || !t) return;
    const hpx = b[1] - t[1], par = { x: b[0], y: b[1], h: hpx, siemen: ETUMANTY.s, tuuli: 0.03, vari: MANTY.vari, valoVari: MANTY.valo, runko: '#6A4529', valo: 0.05 };
    if (!o.pieni) K.heittoVarjo(c, { x: b[0], y: b[1], alfa: 0.5, kehys: [b[0] - hpx * 0.4, b[1] - hpx, b[0] + hpx * 0.4, b[1] + 6] }, (bb) => K.manty(bb, { ...par, vari: '#000', valoVari: '#000', runko: '#000' }));
    K.manty(c, par);
  } });
  if (cam.puuhun && !o.pieni) ops.push({ z: ETUMANTY.Z - 0.9, f: () => {   // pyörä nojaa mäntyyn tien puolelta (B011)
    const bt = P(ETUMANTY.X, ETUMANTY.Y, ETUMANTY.Z), pb = P(ETUMANTY.X - 0.9, ground(ETUMANTY.X - 0.9, ETUMANTY.Z - 0.9), ETUMANTY.Z - 0.9);
    if (!bt || !pb) return;
    const u = 0.246 * pb[2], bx = bt[0] - 4.3 * u, by = pb[1];
    const pyora = (cc) => { cc.save(); cc.translate(bx + 2.64 * u, by); cc.rotate(0.3); cc.translate(-2.64 * u, 0); piirraPyora(cc, { x: 0, y: 0, korkeus: 7.5 * u, vaihe: 0.2, suunta: 1 }); cc.restore(); };
    K.heittoVarjo(c, { x: bx + 2.64 * u, y: by, alfa: 0.55, kehys: [bx - 2.5 * u, by - 6 * u, bx + 6 * u, by + u] }, (bb) => pyora(bb));
    pyora(c);
  } });
  if (cam.ajaa && !o.pieni) { const Zr = cam.z + 36, Xr = xc(Zr) - 0.5; ops.push({ z: Zr, f: () => {   // hän pyörällä tiellä, pieni (B015)
    const pr = P(Xr, ground(Xr, Zr), Zr);
    if (!pr) return;
    c.save(); c.translate(pr[0], pr[1]);
    K.hahmo(c, { x: 0, y: 0, korkeus: 1.8 * pr[2], suunta: 1, asento: { ...TOIMINNOT.pyoraily(cam.vaihe), poljin: cam.vaihe }, varjoAlfa: 0.5 });
    c.restore();
  } }); }
  ops.sort((a, b) => b.z - a.z);
  for (const op of ops) op.f();
}

// ------------------------------------------------------------------------------------------------------------------
// Luminanssikartta kimalteelle: sama maisema pieneen puskuriin, sävy 0..1 (tumma hiutale vaalealla, kirkas tummalla)
// ------------------------------------------------------------------------------------------------------------------
function lumKartta(K, cam) {
  const b = puskuri('harju_lum', LUM_W, LUM_H), x = b.getContext('2d', { willReadFrequently: true });
  x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1; x.globalCompositeOperation = 'source-over'; x.filter = 'none';
  x.fillStyle = '#B0B0B0'; x.fillRect(0, 0, LUM_W, LUM_H);
  x.setTransform(LUM_W / W, 0, 0, LUM_H / H, 0, 0);
  maisema(x, K, cam, { pieni: true });
  x.setTransform(1, 0, 0, 1, 0, 0);
  const d = x.getImageData(0, 0, LUM_W, LUM_H).data, L = new Float32Array(LUM_W * LUM_H);
  for (let i = 0; i < L.length; i++) L[i] = (0.2126 * d[i * 4] + 0.7152 * d[i * 4 + 1] + 0.0722 * d[i * 4 + 2]) / 255;
  return (px, py) => {
    const ix = clamp(Math.floor((px / W) * LUM_W), 0, LUM_W - 1), iy = clamp(Math.floor((py / H) * LUM_H), 0, LUM_H - 1);
    return L[iy * LUM_W + ix];
  };
}

// Lähikerros: 6 isoa epätarkkaa kultaista kiekkoa (täytetty, ei reunaa), hitaat silmukat virtauksen vaiheessa
function bokeh(c, ph, lit) {
  for (let i = 0; i < 6; i++) {
    const q = (j) => hash(i * 4.13 + j * 1.91 + 801);
    const x = 160 + 1600 * q(1) + 120 * Math.sin(ph * 0.35 + q(2) * 6.28), y = 130 + 760 * q(3) + 80 * Math.cos(ph * 0.3 + q(4) * 6.28), r = 28 + 22 * q(5);
    const g = c.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, 'rgba(236,204,110,0.34)'); g.addColorStop(0.6, 'rgba(233,200,97,0.26)'); g.addColorStop(1, 'rgba(233,200,97,0)');
    c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, 6.283); c.fill();
  }
  void lit;
}

export const kortti = teeKortti({
  id: 'kuula_harju', paletti: { tausta: '#9CC9D6' },
  // aurinko 25° vasemmalla (kuvan ulkopuolella): valo tulee vasemmalta ylhäältä, varjot oikealle (heitto = 1 / tan 25° ≈ 2,1 x korkeus)
  valo: { kohti: [-0.9, -0.42], vari: '#FFE9B0', varjo: '#34506A', heitto: [VARJO_PIT, 0.1], reuna: 0.5, savy: 0.2 },
  kamera: () => ({ x: 960, y: 540, zoom: 1, kehys: 0 }),
  valmistele(S) {
    const cue = (id) => { const c = S.cue(id); if (!c) throw new Error('kuula_harju: cue puuttuu: ' + id); return c; };
    const fer = cue('fermaatti_001'), cr = cue('cresc_aalto_004'), dimA = cue('dim_aalto_004');
    const tAlku = fer.loppu;                                                     // 31,86: kamera on nesteessä, harju alkaa
    const tTulo = S.ev.tahdin_alut.find((x) => x > tAlku + 0.5);                 // 33,28: hän tulee kuvaan
    const tPyy1 = S.ev.pyyhkaisyt[0].alku, tPyy2 = S.ev.pyyhkaisyt[1].alku;      // 37,52 ja 47,44 (S15)
    const ravistukset = S.ev.iskut.filter((x) => x >= cr.alku - 0.05 && x < fer.alku - 0.05);   // 28,9 / 29,56 / 29,96
    const laskeutuminen = (dimA.loppu - dimA.alku) / LASKU_JAKO;
    const aan = (t) => S.kanava('orkesteri_aanekkyys', t);
    const etene = S.voima((t) => 0.3 + aan(t), { massa: 3, kitka: 1.5 });
    const tAjo = Math.max(...S.ev.tahdin_alut.filter((x) => x <= tPyy2));   // B015:n alku (47,24): hän ottaa pyörän ja lähtee ajamaan
    const kamera = (t) => {
      const m = Math.max(0, etene.paikka(t) - etene.paikka(tAlku)) * ETENEMIS_M;
      const nou = smooth(tPyy2, tPyy2 + NOUSU_S, t), kall = smooth(tPyy2, tPyy2 + KALL_S, t);
      const hc = lerp(lerp(HC.yk, HC.pk, smooth(tTulo, tPyy1, t)), HC.la, nou);
      const z = m, off = lerp(-3, 3, kall);
      return { x: xc(z + lerp(20, 30, kall)) + off, y: hc, z, kall: lerp(KALLISTUS, KALL_LA, kall), puuhun: t < tAjo, ajaa: t >= tAjo, vaihe: etene.paikka(t) * 0.9 };
    };
    return { ravistukset, laskeutuminen, kamera, etene };
  },
  piirra(K, t, S, Va) {
    const cam = Va.kamera(t);
    K.taso(1, (c) => {
      maisema(c, K, cam);
      if (K.esine) return;                                                       // pallo piirtää oman kimalteensa ja hileensä
      const lum = lumKartta(K, cam);
      const lit = (x, y) => clamp((lum(x, y) - 0.1) / 0.4, 0.2, 1);
      const yht = { ...AINEET.harju, t, S, alue: ALUE, ravistukset: Va.ravistukset, laskeutuminen: Va.laskeutuminen, virtaus: 0.7, tausta: lum, valoKerroin: lit, mittakaava: AINEET.harju.mittakaava * ALUE_MITT };
      const maara = Math.round(AINEET.harju.maara * ALUE_SUHDE * 1.2);   // 1,2: soikion kulmat jäävät kuvan ulkopuolelle
      kimalle(c, { ...yht, maara, syvyys: 'taka' });
      kimalle(c, { ...yht, maara, syvyys: 'keski', vapaa: [[930, 560, 230]] });   // virtauksen silmä: keskikokoisia hiutaleita vähemmän keskellä
      // koivunsiemenet pieniä ja vähän (kauempana pienempiä), siitepöly seassa; kulta on pääaine
      const hy = { t, S, alue: ALUE, virtaus: 0.7, ravistukset: Va.ravistukset, valo: lit };
      hile(c, { ...hy, laji: 'koivunsiemen', maara: 70, siemen: 5, mittakaava: 0.34 });
      hile(c, { ...hy, laji: 'koivunsiemen', maara: 12, siemen: 6, mittakaava: 0.62 });
      hile(c, { ...hy, laji: 'siitepoly', maara: 330, siemen: 9, mittakaava: 1.5 });
      // lähikerros: muutama iso sumea hiutale, kaikki harjun kultaa/pronssia (ei harmaata)
      bokeh(c, Va.etene.paikka(t), lit);   // lähikerros: pehmeitä, epätarkkoja kultaisia kiekkoja
    });
  },
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
