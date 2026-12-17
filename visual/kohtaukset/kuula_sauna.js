// kuula_sauna.js – Lasikuula, T2 kuula 2: sauna KESÄYÖNÄ (A11/B026 t=95,40 ja B029 t=113,80; talvi ja hahmo tulevat myöhemmin).
// Sisäkuva (tyyliopas §2.3): koko kuva on saunan ranta. Ei lasia, kaarta, kupolia eikä kalvoa. Kuulan oma aine: oranssit kipinät ja harmaa tuhka.
// AINOA valonlähde: nuotio maan tasalla oikealla. Kaikki varjot lankeavat nuotiosta poispäin (vasemmalle, pitkinä) ja huojuvat musiikista.
// Pimeä kuva: kaikki muu on tummaa; esineet saavat nuotion valon sävyn etäisyyden mukaan (kovareunaiset elliptiset vyöhykkeet).
//
// ANKKURITAULUKKO (CLAUDE.md 1, saannot 8–9). Maisema seisoo (vain kamera ja valo/tuli/hile elävät).
//   näkyvä asia / liike                              | cue / kanava                                              | aikavakio
//   ravistuksen jälki (X3, keinutus 92,2–93,56)      | S.ev.iskut fermaatti_004.alku (93,56 = subito_f_001)       | nesteen vakiot (kuula.js), lasku = cresc_aalto_009:n kesto / 2
//   kimalteen virtaus (nostevirta nuotion kohdalla)  | tempo + orkesteri_aanekkyys (kuula.js nesteTila)           | alue sijoitettu niin, että nousuvirta on x = nuotio
//   kipinät nousevat nuotiosta                       | musiikin vaihe (kuula.js: m.ph(t)) + orkesteri_aanekkyys   | kipinän elinkaari kuula.js:ssä
//   tuhka (näkyy vain tulen valossa)                 | sama neste (virtaus) + orkesteri_aanekkyys                  | 0,2 s nousu / 1,5 s lasku (kuula.js)
//   liekin keinuminen ja kasvu                       | orkesteri_aanekkyys (S.voima, massa 2, kitka 1,2)           | inertia, ei hyppyjä
//   varjojen huojunta (suunta ja pituus)             | sama S.voima-vaihe kuin liekissä                           | ±0,05 rad, ±6 % pituus
//   nuotion heijastus järvessä                       | sama S.voima-vaihe                                         | –
//   kamera B026: hidas lähestyminen                  | cresc_aalto_009 (91,05–99,56), smoothstep                  | zoom 1 -> 1,04, siirto 30 px
//   kamera B029: leikkaus katseen linjalle           | fermaatti_006.alku (111,84), hidas lähestyminen loppuun    | zoom 1 -> 1,03
//   maailman muu paikka (pölkyt, kivet, sauna)       | ei liikettä                                                | –
// Pois jätetty: Kullervo (istuu pölkyllä B027 alkaen), B031:n vierivät pölkyt (POLKUT-lista on exportattu valmiiksi), talvi.
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { KUULAT, AINEET, kimalle, hile, puskuri } from '../kuula.js';

const W = 1920, H = 1080;
const HOR = 378;                                    // horisontti 35 %
const FIRE = { x: 1350, y: 770 };                   // nuotion pohja (maan taso)
const V = KUULAT.sauna.vari;
const LUM_W = 96, LUM_H = 54;
const KUVAT = [{ cx: 0, cy: 0, z: 1 }, { cx: 960, cy: -40, z: 1.6 }];   // B026 ja B029 (leikkaus fermaatti_006:n alussa)
const LAHDE_PIT = 3.0;                              // varjon pituus / korkeus (matala valo maan tasalla)

// ------------------------------------------------------------------------------------------------------------------
// Värit ja valo
// ------------------------------------------------------------------------------------------------------------------
const rgb = (h) => { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
const seko = (a, b, k) => {
  const A = rgb(a), B = rgb(b);
  return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * clamp(k, 0, 1)).toString(16).padStart(2, '0')).join('');
};
const valoVoima = (x, y) => Math.exp(-(((x - FIRE.x) / 620) ** 2) - (((y - FIRE.y) / 330) ** 2));   // 0..1, maailmakoordinaateissa
const poly = (c, pts) => { c.beginPath(); pts.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]))); c.closePath(); };

// ------------------------------------------------------------------------------------------------------------------
// Kiinteä maailma: pölkyt, kivet, tähdet (hash, ei satunnaisuutta)
// ------------------------------------------------------------------------------------------------------------------
const SAUNA = { x0: 200, x1: 520, yAla: 690, yYla: 470, sivuX: 695 };
const PINO = { x0: 150, y1: 1038, rivit: [9, 8, 8, 7, 5, 3] };        // halkopino: 40 pölkkyä (pohjarivistä ylöspäin)
export const POLKUT = [];                                              // jokainen pölkky oma muotonsa (B031: 40 vierii maahan)
{
  let id = 0;
  PINO.rivit.forEach((n, r) => {
    const rivinLev = n * 54, alku = PINO.x0 + (9 * 54 - rivinLev) / 2;
    for (let k = 0; k < n; k++, id++) {
      const q = (j) => hash(id * 3.71 + j * 1.93 + 17);
      const R = 23 + 5.5 * q(1);
      POLKUT.push({
        id, r: R, ry: R * (0.94 + 0.08 * q(2)), x: alku + 27 + k * 54 + (q(3) - 0.5) * 5, y: PINO.y1 - 25 - r * 46 + (q(4) - 0.5) * 4, rot: q(5) * 6.28,
        puu: Math.floor(q(6) * 4), renkaita: 2 + Math.floor(q(7) * 3), halkeama: q(8) < 0.45, halkeamaKulma: q(9) * 3.14, kuori: q(10),
      });
    }
  });
}
const PUUT = ['#B98A52', '#A97C48', '#C39560', '#9A7040'];   // päätypinnan vaaleat sävyt (yöllä tummennetaan valolla)
const TAHDET = [];
for (let i = 0; i < 46; i++) {
  const q = (j) => hash(i * 2.19 + j * 1.31 + 77);
  TAHDET.push({ x: -1000 + 5400 * q(1), y: -50 + (HOR - 60) * Math.pow(q(2), 0.7), r: 0.5 + 0.8 * q(3), a: 0.12 + 0.28 * q(4) });
}
const RENGAS = [];   // nuotion kivirengas: 14 kiveä
for (let i = 0; i < 14; i++) {
  const q = (j) => hash(i * 4.07 + j * 2.11 + 311), a = (i / 14) * Math.PI * 2 + (q(1) - 0.5) * 0.18;
  RENGAS.push({ x: FIRE.x + Math.cos(a) * (132 + 6 * q(2)), y: FIRE.y + 6 + Math.sin(a) * (42 + 3 * q(3)), rx: 31 + 8 * q(4), ry: 22 + 6 * q(5), s: i * 3 + 1 });
}
const RANTAKIVET = [   // 10 rantakiveä kolmessa ryhmässä (+ yksi lähellä nuotiota); tulen valo määrää sävyn
  { x: 600, y: 612, rx: 40, ry: 26, s: 3 }, { x: 664, y: 624, rx: 28, ry: 18, s: 7 }, { x: 716, y: 610, rx: 34, ry: 22, s: 11 },
  { x: 1470, y: 608, rx: 38, ry: 24, s: 15 }, { x: 1530, y: 620, rx: 26, ry: 16, s: 19 },
  { x: 1850, y: 614, rx: 36, ry: 22, s: 23 }, { x: 1912, y: 604, rx: 26, ry: 16, s: 27 }, { x: 1968, y: 620, rx: 32, ry: 20, s: 31 },
  { x: 2290, y: 606, rx: 38, ry: 24, s: 35 }, { x: 2350, y: 616, rx: 26, ry: 16, s: 39 },
];
const ETUKIVET = [
  { x: 640, y: 1010, rx: 118, ry: 62, s: 3 }, { x: 785, y: 1048, rx: 82, ry: 38, s: 8 }, { x: 74, y: 1060, rx: 92, ry: 46, s: 12 },
];
const LAHIKIVET = [   // tulen valaisemat rantakivet nuotion oikealla puolella (B029:n etualalla)
  { x: 1560, y: 826, rx: 42, ry: 27, s: 61 }, { x: 1620, y: 836, rx: 26, ry: 16, s: 63 }, { x: 1790, y: 820, rx: 44, ry: 28, s: 65 },
];
const TUPSUT = [];   // heinätupsut maassa
for (let i = 0; i < 300; i++) {
  const q = (j) => hash(i * 2.41 + j * 1.63 + 1501);
  const x = -500 + 3500 * q(1), y = shoreY(x) + 30 + 480 * Math.pow(q(2), 0.8);
  TUPSUT.push({ x, y, h: 10 + 22 * q(3), n: 4 + Math.floor(q(4) * 4), s: i * 3.3 });
}
function shoreY(x) { return 572 + 22 * Math.sin(x / 210 + 1) + 10 * Math.sin(x / 73); }

// ------------------------------------------------------------------------------------------------------------------
// Piirtoapurit
// ------------------------------------------------------------------------------------------------------------------
function kivenMuoto(c, x, y, rx, ry, s) {   // pehmeä, pyöristetty kivi (suljettu käyrä 8 pisteen kautta)
  const pts = [];
  for (let k = 0; k < 8; k++) { const a = (k / 8) * 6.283 + 0.2, w = 0.86 + 0.24 * hash(s * 2.3 + k); pts.push([x + Math.cos(a) * rx * w, y + Math.sin(a) * ry * w - ry * 0.35]); }
  c.beginPath();
  const m = (i) => { const A = pts[i % 8], B = pts[(i + 1) % 8]; return [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2]; };
  const m0 = m(7); c.moveTo(m0[0], m0[1]);
  for (let i = 0; i < 8; i++) { const mm = m(i); c.quadraticCurveTo(pts[i][0], pts[i][1], mm[0], mm[1]); }
  c.closePath();
}
// kivi: tumma runko, tulen puoleinen fasetti valon sävyssä (valoisuus etäisyyden mukaan)
function kivi(c, o) {   // tilavuus: tulen puoli ja yläpinta lämpimiä (matala kylläisyys), varjopuoli tumma; kaukana tulesta tumma siluetti
  const { x, y, rx, ry, s, tumma = '#17161C', fx = FIRE.x, fy = FIRE.y } = o;
  const I = valoVoima(x, y), dx = fx - x, dy = fy - y, l = Math.hypot(dx, dy) || 1, nx = dx / l, ny = dy / l;
  c.save();
  kivenMuoto(c, x, y, rx, ry, s);
  const g = c.createLinearGradient(x - nx * rx, y - ny * ry, x + nx * rx, y + ny * ry);
  g.addColorStop(0, tumma); g.addColorStop(0.5, seko(tumma, '#4A3E3A', I * 0.8)); g.addColorStop(1, seko(tumma, '#B48A66', Math.pow(I, 0.8)));
  c.fillStyle = g; c.fill(); c.clip();
  if (I > 0.02) { c.globalAlpha = 0.6 * I; c.fillStyle = seko(tumma, '#A88468', I); c.beginPath(); c.ellipse(x, y - ry * 0.8, rx * 0.72, ry * 0.4, 0, 0, 6.283); c.fill(); }   // yläpinta
  c.globalAlpha = 0.55; c.fillStyle = tumma; c.fillRect(x - rx * 1.2, y + ry * 0.05, rx * 2.4, ry);   // alapinta varjossa
  c.restore();
}
function lohkoPyoreaPaa(c, p) {   // pölkyn päätypinta kameraan päin
  const I = valoVoima(p.x, p.y), puu = PUUT[p.puu];
  c.save();
  c.translate(p.x, p.y);
  c.fillStyle = seko('#161012', '#3A2418', I); c.beginPath(); c.ellipse(0, 0, p.r + 2.4, p.ry + 2.4, 0, 0, 6.283); c.fill();               // kuori
  c.fillStyle = seko(seko(puu, '#000000', 0.86), puu, I * 0.9); c.beginPath(); c.ellipse(0, 0, p.r - 2.2, p.ry - 2.2, 0, 0, 6.283); c.fill();   // päätypinta
  c.strokeStyle = seko('#2A1A12', '#6A4020', I * 0.8); c.lineWidth = 1.1;
  for (let k = 1; k <= p.renkaita; k++) { const f = k / (p.renkaita + 1); c.beginPath(); c.ellipse(0.8 * (p.kuori - 0.5), 0.6 * (p.kuori - 0.5), (p.r - 2.2) * f, (p.ry - 2.2) * f, 0, 0, 6.283); c.stroke(); }
  if (p.halkeama) { c.strokeStyle = '#120C0A'; c.lineWidth = 1.6; c.beginPath(); c.moveTo(Math.cos(p.halkeamaKulma) * 2, Math.sin(p.halkeamaKulma) * 2); c.lineTo(Math.cos(p.halkeamaKulma) * (p.r - 3), Math.sin(p.halkeamaKulma) * (p.r - 3)); c.stroke(); }
  c.restore();
}
function saunanSiluetti(c) {   // koko saunan ääriviiva (varjoa varten)
  c.fillStyle = '#000';
  poly(c, [[SAUNA.x0 - 12, SAUNA.yAla], [SAUNA.x0 - 12, 474], [205, 402], [600, 402], [SAUNA.sivuX, 456], [SAUNA.sivuX, 672], [SAUNA.x1, SAUNA.yAla]]); c.fill();
  c.fillRect(262, 318, 40, 90);
}

// valon sävy päälle (hierarkia): leikataan esineen sisään ja piirretään nuotiosta kasvavat lämpimät vyöhykkeet
function valaise(c, polku, k = 1, kohde = [FIRE.x, FIRE.y - 60]) {
  c.save(); polku(); c.clip();
  for (const [r, a] of [[1500, 0.05], [1000, 0.07], [700, 0.09], [480, 0.12], [300, 0.16], [170, 0.2]]) {
    c.globalAlpha = Math.min(1, a * k); c.fillStyle = '#F28A2E';
    c.beginPath(); c.ellipse(kohde[0], kohde[1], r, r * 0.62, 0, 0, 6.283); c.fill();
  }
  c.restore();
}

// ------------------------------------------------------------------------------------------------------------------
// Maisema yhdelle kuvalle. c = kuvakoordinaatit; kam = {cx, cy, z}; ph = tulen/huojunnan vaihe (S.voima); o.pieni = luminanssipuskuri
// ------------------------------------------------------------------------------------------------------------------
function maisema(c, K, kam, ph, o = {}) {
  const { cx, cy, z } = kam;
  const sk = (f) => { c.setTransform(1, 0, 0, 1, 0, 0); };   // nollaus (ei käytössä)
  void sk;
  const base = c.getTransform();
  const kerros = (fx, fy) => { c.setTransform(base); c.translate(960, 540); c.scale(z, z); c.translate(-960 - cx * fx, -540 - cy * fy); };
  const huoj = 0.05 * Math.sin(ph * 2.3) + 0.03 * Math.sin(ph * 5.9 + 1.2), pitK = 1 + 0.06 * Math.sin(ph * 3.1 + 0.5);

  // 1. taivas: yksi tasainen liukuma (tummansininen ylhäällä, vaaleampi horisontin lähellä), harvat himmeät tähdet (kerros 0,4)
  kerros(0.4, 1);
  {
    const g = c.createLinearGradient(0, -700, 0, HOR + 24);
    g.addColorStop(0, '#050914'); g.addColorStop(0.4, '#0A1230'); g.addColorStop(0.75, '#16224C'); g.addColorStop(1, '#2C3E74');
    c.fillStyle = g; c.fillRect(-2500, -2500, 7000, HOR + 24 + 2500);
  }
  c.fillStyle = '#8D9CCB';
  for (const s of TAHDET) { c.globalAlpha = s.a; c.beginPath(); c.arc(s.x, s.y, s.r, 0, 6.283); c.fill(); }
  c.globalAlpha = 1;

  // 2. pimeä vastaranta: puurivi siluettina vaaleampaa horisonttia vasten (kerros 0,6)
  kerros(0.6, 1);
  const rajaY = HOR + 6;
  c.fillStyle = '#03050B';
  c.beginPath(); c.moveTo(-2500, rajaY + 40);
  for (let x = -2500; x <= 4500; x += 6) {
    const k = Math.floor(x / 6), ps = hash(Math.floor(x / 13) * 2.3 + 9), q = hash(k * 1.7 + 5);
    const puu = 5 + 24 * ps * ps, kar = Math.abs(((x % 13) + 13) % 13 / 13 - 0.5) * 2;   // kolmiomainen kärki per puu
    c.lineTo(x, rajaY - 4 - puu * (1 - 0.85 * kar) - 3 * q - 5 * Math.sin(x / 260));
  }
  c.lineTo(4500, rajaY + 40); c.closePath(); c.fill();
  c.fillStyle = '#04060C'; c.fillRect(-2500, rajaY - 4, 7000, 30);

  // 3. järvi: musta, kapea taivaan heijastus horisontin tuntumassa; nuotion heijastus katkeilevana pylväänä (kerros 1,0)
  kerros(1, 1);
  const jarviAla = 780;
  {
    const g = c.createLinearGradient(0, HOR + 6, 0, jarviAla);
    g.addColorStop(0, '#142046'); g.addColorStop(0.1, '#0C1330'); g.addColorStop(0.4, '#070A18'); g.addColorStop(1, '#04050A');
    c.fillStyle = g; c.fillRect(-2500, HOR + 6, 7000, jarviAla - HOR);
  }
  const rs = shoreY(FIRE.x), pit = rs - HOR - 8;
  for (let i = 0; i < 46; i++) {
    const f = i / 45, q = (j) => hash(i * 1.9 + j * 2.3 + 5);
    if (q(5) < 0.12 + 0.35 * f) continue;                                   // katkoja, enemmän kauempana
    const y = rs - 3 - f * pit * 0.96, w = lerp(120, 26, Math.sqrt(f)) * (0.35 + 0.9 * q(1)) * (1 + 0.15 * Math.sin(ph * 4 + i)), dx = 20 * Math.sin(ph * 3.3 + i * 0.9) * (0.2 + f) + (q(2) - 0.5) * 34 * (0.3 + f);
    c.globalAlpha = lerp(0.7, 0.07, Math.pow(f, 0.8)) * (0.55 + 0.45 * q(3));
    c.fillStyle = q(4) < 0.3 ? V.liekki : V.tuli;
    c.fillRect(FIRE.x + dx - w / 2, y, w, lerp(5.5, 2.2, f) * (0.7 + 0.6 * q(6)));
  }
  c.globalAlpha = 1;

  // 4. ranta ja maa: valaistu pohjasävy + polku + laikut + heinätupsut, päälle nuotiosta pehmeästi hiipuva pimeys (kerros 1,0)
  const maaPolku = () => { c.beginPath(); c.moveTo(-2500, 1300); for (let x = -2500; x <= 4500; x += 40) c.lineTo(x, shoreY(x)); c.lineTo(4500, 1300); c.closePath(); };
  maaPolku(); c.fillStyle = '#6A4424'; c.fill();
  c.save(); maaPolku(); c.clip();
  for (let i = 0; i < 40; i++) {   // maan laikut
    const q = (j) => hash(i * 2.7 + j * 1.3 + 2201), x = -400 + 3200 * q(1), y = shoreY(x) + 40 + 460 * q(2);
    c.fillStyle = q(3) < 0.5 ? '#62401F' : '#6F4A28'; c.beginPath(); c.ellipse(x, y, 60 + 150 * q(4), 14 + 36 * q(4), 0, 0, 6.283); c.fill();
  }
  // polku saunan ovelta nuotiolle (vaaleampi hiekka)
  {
    const pp = [[300, 704], [420, 748], [600, 770], [820, 790], [1010, 800], [1100, 796]];
    c.fillStyle = '#9C6E3C'; c.beginPath();
    pp.forEach(([x, y], i) => { const w = lerp(34, 62, i / 5); i ? c.lineTo(x, y - w * 0.28) : c.moveTo(x, y - w * 0.28); });
    for (let i = pp.length - 1; i >= 0; i--) { const w = lerp(34, 62, i / 5); c.lineTo(pp[i][0], pp[i][1] + w * 0.28); }
    c.closePath(); c.fill();
    c.fillStyle = '#B58650'; c.beginPath();
    pp.forEach(([x, y], i) => { const w = lerp(34, 62, i / 5); i ? c.lineTo(x, y - w * 0.1) : c.moveTo(x, y - w * 0.1); });
    for (let i = pp.length - 1; i >= 0; i--) { const w = lerp(34, 62, i / 5); c.lineTo(pp[i][0], pp[i][1] + w * 0.08); }
    c.closePath(); c.fill();
  }
  for (const tp of TUPSUT) {
    for (let k = 0; k < tp.n; k++) {
      const a = -0.5 + (k / (tp.n - 1)) * 1.0 + 0.15 * Math.sin(ph * 1.3 + tp.s + k) * 0.3, hh = tp.h * (0.7 + 0.5 * hash(tp.s + k));
      c.fillStyle = k % 2 ? '#5F6B2E' : '#4C5A22';
      c.beginPath(); c.moveTo(tp.x + (k - tp.n / 2) * 2.2 - 1.6, tp.y); c.lineTo(tp.x + (k - tp.n / 2) * 2.2 + Math.sin(a) * hh, tp.y - Math.cos(a) * hh); c.lineTo(tp.x + (k - tp.n / 2) * 2.2 + 1.6, tp.y); c.closePath(); c.fill();
    }
  }
  // nuotion valo: pimeys hiipuu pehmeästi nuotiosta ulospäin, vähän epäsäännöllisesti (huojuva keskipiste)
  {
    c.translate(FIRE.x + 8 * Math.sin(ph * 2.1), FIRE.y + 20); c.scale(1, 0.44);
    const g = c.createRadialGradient(0, 0, 0, 0, 0, 1500);
    for (const [st, a] of [[0, 0.0], [0.05, 0.08], [0.12, 0.3], [0.2, 0.5], [0.32, 0.68], [0.48, 0.78], [0.7, 0.84], [1, 0.87]]) g.addColorStop(st, `rgba(6,5,11,${a})`);
    c.fillStyle = g; c.fillRect(-4000, -4000, 8000, 8000);
    c.setTransform(base); kerros(1, 1);
    const g2 = null; void g2;
  }
  c.restore();
  c.strokeStyle = '#120D0C'; c.lineWidth = 4; c.beginPath();
  for (let x = -2500; x <= 4500; x += 40) { const y = shoreY(x) + 2; x === -2500 ? c.moveTo(x, y) : c.lineTo(x, y); }
  c.stroke();

  // 5. varjot (maan päälle, tulesta poispäin, huojuvat): sauna, rengas, istumapölkky, pino, etukivet
  const varjo = (x, y, kehys, piirra, alfa = 0.6) => {   // säteittäin: jokaisen esineen varjo lankeaa suoraan nuotiosta poispäin
    const ex = x - FIRE.x, ey = (y - FIRE.y) / 0.44, n = Math.hypot(ex, ey) || 1;   // 0,44 = maan tason pystyperspektiivi
    const sx = (LAHDE_PIT * pitK * ex) / n, sy = (LAHDE_PIT * pitK * 0.44 * ey) / n;
    K.valo.heitto = [sx + huoj * 1.2 * (ey / n), sy - huoj * 1.2 * (ex / n) * 0.44];
    K.heittoVarjo(c, { x, y, alfa, kehys }, piirra);
  };
  if (!o.pieni) {
    varjo(360, SAUNA.yAla, [150, 300, 720, SAUNA.yAla + 4], (b) => saunanSiluetti(b), 0.92);
    varjo(1170, 812, [1070, 700, 1270, 818], (b) => { b.fillStyle = '#000'; b.beginPath(); b.ellipse(1170, 790, 92, 26, 0, 0, 6.283); b.fill(); b.fillRect(1078, 790, 184, 22); }, 0.88);
    for (const k of RENGAS) varjo(k.x, k.y + k.ry * 0.5, [k.x - k.rx - 4, k.y - k.ry * 2, k.x + k.rx + 4, k.y + k.ry], (b) => { b.fillStyle = '#000'; kivenMuoto(b, k.x, k.y, k.rx, k.ry, k.s); b.fill(); }, 0.8);
    for (const k of RANTAKIVET) varjo(k.x, k.y + k.ry * 0.5, [k.x - k.rx - 4, k.y - k.ry * 2, k.x + k.rx + 4, k.y + k.ry], (b) => { b.fillStyle = '#000'; kivenMuoto(b, k.x, k.y, k.rx, k.ry, k.s); b.fill(); }, 0.5);
    varjo(340, PINO.y1 - 4, [PINO.x0 - 10, 740, PINO.x0 + 9 * 54 + 10, PINO.y1], (b) => { b.fillStyle = '#000'; for (const p of POLKUT) { b.beginPath(); b.ellipse(p.x, p.y, p.r + 2, p.ry + 2, 0, 0, 6.283); b.fill(); } }, 0.88);
    for (const k of LAHIKIVET.concat(ETUKIVET)) varjo(k.x, k.y + k.ry * 0.5, [k.x - k.rx - 4, k.y - k.ry * 2, k.x + k.rx + 4, k.y + k.ry], (b) => { b.fillStyle = '#000'; kivenMuoto(b, k.x, k.y, k.rx, k.ry, k.s); b.fill(); }, 0.5);
  }

  for (const k of RANTAKIVET) kivi(c, { ...k, tumma: '#15141A' });

  // 6. sauna (hirsiseinät, katto, piippu, ovi); tulen valo päälle
  const { x0, x1, yAla, yYla, sivuX } = SAUNA;
  const kaikkiSauna = () => saunanSiluetti(c);
  c.save();
  // etuseinä
  const rivit = 9, rh = (yAla - yYla) / rivit;
  c.fillStyle = '#25160F'; c.fillRect(x0, yYla, x1 - x0, yAla - yYla);
  for (let r = 0; r < rivit; r++) {
    const y = yYla + r * rh, q = hash(r * 1.7 + 3);
    c.fillStyle = r % 2 ? '#2E1C13' : '#291811'; c.fillRect(x0, y + 1, x1 - x0, rh - 2);
    c.fillStyle = '#150C08'; c.fillRect(x0, y + rh - 3, x1 - x0, 3);
    c.fillStyle = '#3A2418'; c.fillRect(x0, y + 1, x1 - x0, 3);
    // pölkynpäät kulmissa
    const out = r % 2 ? 9 : 0;
    c.fillStyle = '#2A1810'; c.beginPath(); c.ellipse(x0 - out + 2, y + rh / 2, 11, rh / 2 - 1, 0, 0, 6.283); c.fill();
    c.fillStyle = '#4A2F1E'; c.beginPath(); c.ellipse(x0 - out + 2, y + rh / 2, 5, rh / 2 - 6, 0, 0, 6.283); c.fill();
    void q;
  }
  // sivuseinä (kohti nuotiota, kapenee oikealle ylöspäin kohti horisonttia)
  const siv = [[x1, yYla], [sivuX, 452], [sivuX, 672], [x1, yAla]];
  c.fillStyle = '#2B1A12'; poly(c, siv); c.fill();
  c.save(); poly(c, siv); c.clip();
  for (let r = 0; r < rivit; r++) {
    const f0 = r / rivit, f1 = (r + 1) / rivit, ya = lerp(yYla, yAla, f0), yb = lerp(yYla, yAla, f1), ya2 = lerp(452, 672, f0), yb2 = lerp(452, 672, f1);
    c.fillStyle = r % 2 ? '#34200F' : '#2E1B10'; poly(c, [[x1, ya + 1], [sivuX, ya2 + 1], [sivuX, yb2 - 1], [x1, yb - 1]]); c.fill();
    c.strokeStyle = '#150C08'; c.lineWidth = 3; c.beginPath(); c.moveTo(x1, yb); c.lineTo(sivuX, yb2); c.stroke();
  }
  c.restore();
  // katto: etulappeet ja päätykolmio, piippu
  c.fillStyle = '#12121A'; poly(c, [[x0 - 36, 480], [x1 + 18, 480], [610, 402], [212, 402]]); c.fill();
  c.fillStyle = '#1A1A24'; for (let i = 0; i < 6; i++) { poly(c, [[lerp(x0 - 36, 212, i / 6), lerp(480, 402, i / 6)], [lerp(x1 + 18, 610, i / 6), lerp(480, 402, i / 6)], [lerp(x1 + 18, 610, (i + 0.12) / 6), lerp(480, 402, (i + 0.12) / 6)], [lerp(x0 - 36, 212, (i + 0.12) / 6), lerp(480, 402, (i + 0.12) / 6)]]); c.fill(); }
  c.fillStyle = '#17171F'; poly(c, [[x1 + 18, 480], [sivuX + 16, 460], [610, 402]]); c.fill();
  c.fillStyle = '#15151C'; c.fillRect(262, 318, 40, 90); c.fillStyle = '#0D0D13'; c.fillRect(256, 308, 52, 14);   // piippu ja sen hattu
  c.fillStyle = '#1C1C26'; c.fillRect(262, 318, 8, 90);
  // ovi ja pieni ikkuna
  c.fillStyle = '#120A07'; c.fillRect(268, 556, 76, yAla - 556); c.fillStyle = '#1F120C';
  for (let i = 0; i < 4; i++) c.fillRect(272 + i * 18, 560, 15, yAla - 564);
  c.fillStyle = '#3A2418'; c.fillRect(336, 640, 4, 14);
  c.fillStyle = '#0A0D18'; c.fillRect(404, 540, 78, 56); c.strokeStyle = '#1D120C'; c.lineWidth = 6; c.strokeRect(404, 540, 78, 56);
  c.beginPath(); c.moveTo(443, 540); c.lineTo(443, 596); c.moveTo(404, 568); c.lineTo(482, 568); c.stroke();
  c.restore();
  valaise(c, () => poly(c, [[x0 - 20, yAla], [x0 - 20, 474], [212, 402], [610, 402], [sivuX, 456], [sivuX, 672], [x1, yAla]]), 0.55);
  valaise(c, () => poly(c, siv), 0.9, [FIRE.x, FIRE.y - 40]);   // sivuseinä on käännetty nuotiota kohti
  void kaikkiSauna;

  // 7. istumapölkky nuotion vasemmalla puolella (makaa), valon puoli oikealla
  {
    const lx = 1170, ly = 800;
    const runko = () => { c.beginPath(); c.moveTo(lx - 90, ly - 22); c.lineTo(lx + 90, ly - 22); c.ellipse(lx + 90, ly, 14, 22, 0, -1.5708, 1.5708); c.lineTo(lx - 90, ly + 22); c.ellipse(lx - 90, ly, 14, 22, 0, 1.5708, 4.712); c.closePath(); };
    runko(); c.fillStyle = '#1D120C'; c.fill();
    c.fillStyle = '#26170F'; c.fillRect(lx - 88, ly - 22, 176, 8);
    c.fillStyle = '#B98A52'; c.globalAlpha = 0.4 + 0.5 * valoVoima(lx + 90, ly); c.beginPath(); c.ellipse(lx + 90, ly, 14, 22, 0, 0, 6.283); c.fill(); c.globalAlpha = 1;
    c.strokeStyle = '#2A1810'; c.lineWidth = 1.2; c.beginPath(); c.ellipse(lx + 90, ly, 8, 13, 0, 0, 6.283); c.stroke();
    valaise(c, runko, 1.6, [FIRE.x, FIRE.y - 20]);
  }

  // 8. nuotio: takakivet, hiillos ja halot, liekki, etukivet
  const taka = RENGAS.filter((k) => k.y < FIRE.y + 6).sort((a, b) => a.y - b.y), etu = RENGAS.filter((k) => k.y >= FIRE.y + 6).sort((a, b) => a.y - b.y);
  for (const k of taka) kivi(c, { ...k, tumma: '#201E26' });
  // hiillos ja halot
  c.fillStyle = '#2A1408'; c.beginPath(); c.ellipse(FIRE.x, FIRE.y + 6, 108, 30, 0, 0, 6.283); c.fill();
  c.fillStyle = V.hirsiVarjo;
  for (const [dx, dy, a, l] of [[-46, 8, -0.28, 104], [40, 10, 0.32, 108], [4, 0, 1.5708 + 0.05, 94]]) {
    c.save(); c.translate(FIRE.x + dx, FIRE.y + dy); c.rotate(a);
    c.fillStyle = '#2B170C'; c.beginPath(); c.roundRect(-l / 2, -9, l, 18, 9); c.fill();
    c.fillStyle = '#7A3A14'; c.fillRect(-l / 2 + 8, -9, l - 16, 4);   // kuumana hehkuva yläreuna
    c.fillStyle = '#F28A2E'; c.fillRect(-l / 2 + 22, -9, l - 44, 2);
    c.restore();
  }
  for (let i = 0; i < 14; i++) {   // hiillos: pieniä oransseja suuntakulmioita (muotoja, ei hehkusumua)
    const q = (j) => hash(i * 2.9 + j * 1.7 + 5), x = FIRE.x - 78 + 156 * q(1), y = FIRE.y + 8 + 14 * q(2), s = 5 + 6 * q(3), fl = 0.7 + 0.3 * Math.sin(ph * 4.1 + i * 1.9);
    c.fillStyle = seko('#7A2E0C', V.tuli, fl * q(4)); poly(c, [[x - s, y], [x - s * 0.3, y - s * 0.8], [x + s, y - s * 0.2], [x + s * 0.6, y + s * 0.5]]); c.fill();
  }
  // liekki: kolme kerrosta kielekkeitä (ulko-oranssi, keski-keltainen, ydin), keinuvat musiikista
  const kork = 150 + 40 * (0.5 + 0.5 * Math.sin(ph * 2.6)) + 25 * Math.sin(ph * 6.1);
  const kieli = (x, h, w, lean, vari) => {
    c.fillStyle = vari; c.beginPath(); c.moveTo(x - w, FIRE.y + 4);
    c.bezierCurveTo(x - w * 1.2, FIRE.y - h * 0.4, x + lean * 0.35 - w * 0.4, FIRE.y - h * 0.75, x + lean, FIRE.y - h);
    c.bezierCurveTo(x + lean * 0.6 + w * 0.7, FIRE.y - h * 0.62, x + w * 1.3, FIRE.y - h * 0.35, x + w, FIRE.y + 4); c.closePath(); c.fill();
  };
  const tong = [[-52, 0.62, 26, 0], [-20, 0.92, 32, 1.3], [16, 1.0, 34, 2.4], [48, 0.7, 28, 3.5], [0, 0.78, 36, 4.7]];
  for (const [dx, f, w, k] of tong) kieli(FIRE.x + dx, kork * f, w, 22 * Math.sin(ph * 3.2 + k) + 10 * Math.sin(ph * 7.1 + k * 2), V.tuli);
  for (const [dx, f, w, k] of tong) kieli(FIRE.x + dx * 0.8, kork * f * 0.72, w * 0.66, 15 * Math.sin(ph * 3.6 + k + 0.4), V.liekki);
  for (const [dx, f, w, k] of tong.slice(1, 4)) kieli(FIRE.x + dx * 0.55, kork * f * 0.4, w * 0.4, 8 * Math.sin(ph * 4.1 + k), V.tuliYdin);
  for (const k of etu) kivi(c, { ...k, tumma: '#232029' });

  // 9. etualan halkopino (40 pölkkyä, jokainen oma) ja etukivet vasemmassa alakulmassa
  for (const p of POLKUT.slice().sort((a, b) => a.y - b.y)) lohkoPyoreaPaa(c, p);
  c.strokeStyle = '#6A4020'; c.lineWidth = 1.4;
  for (const p of POLKUT) { const I = valoVoima(p.x, p.y) + 0.05; if (I < 0.07) continue; c.globalAlpha = Math.min(1, I * 2); c.beginPath(); c.arc(p.x, p.y, p.r, -0.5, 0.6); c.stroke(); }   // lämmin reunavalo oikealle
  c.globalAlpha = 1;
  for (const k of LAHIKIVET) kivi(c, { ...k, tumma: '#1A1920' });
  for (const k of ETUKIVET) kivi(c, { ...k, tumma: '#14131A' });
  c.setTransform(base);
}

// ------------------------------------------------------------------------------------------------------------------
// Kipinät: pylväs nuotiosta (kapea ja tiheä alhaalla, leviää ylöspäin, ulkoreunoilla kaartuu hitaasti alas). Puhdas aikafunktio:
// ph = musiikista (S.voima) -> elinkaaren vaihe; tuuli (0..1) ajaa kipinät oikealle (B029).
// ------------------------------------------------------------------------------------------------------------------
const KIP_V = ['#FFD070', '#FFAE3C', '#F2862E', '#B8651F', '#7A4A2A'];
function tuhkaPylvas(c, ph, fx, fy, z, tuuli, valoS) {   // harmaa tuhka nousee kipinöiden mukana ja näkyy tulen valossa
  for (let i = 0; i < 90; i++) {
    const q = (j) => hash(i * 2.71 + j * 1.43 + 133);
    const u = (((ph * (0.12 + 0.2 * q(2)) * 0.6 + q(3)) % 1) + 1) % 1, n = 1 - Math.pow(1 - u, 1.4), dir = q(7) < 0.5 ? -1 : 1;
    const x = fx + (q(6) - 0.5) * 70 * z + dir * (30 + 230 * q(8)) * z * Math.pow(n, 1.3) + tuuli * 220 * z * Math.pow(n, 1.3) + 12 * z * Math.sin(ph * 0.9 + i) * n;
    const y = fy - 30 * z - (90 + 330 * q(4)) * z * n + smooth(0.6, 1, u) * 50 * z * q(9);
    const I = valoS(x, y), a = smooth(0, 0.08, u) * (1 - smooth(0.75, 1, u)) * clamp(I * 1.6 + 0.05, 0, 0.9);
    if (a < 0.04) continue;
    const r = (2.2 + 2.6 * q(10)) * z;
    c.globalAlpha = a; c.fillStyle = seko('#4C4C54', '#BDB6B0', clamp(I * 1.4, 0, 1));
    c.save(); c.translate(x, y); c.rotate(q(11) * 6.28 + ph * 0.3 * (q(12) - 0.5)); c.beginPath(); c.ellipse(0, 0, r * 1.5, r * (0.45 + 0.4 * Math.abs(Math.sin(ph * 0.5 + i))), 0, 0, 6.283); c.fill(); c.restore();
  }
  c.globalAlpha = 1;
}
function kipinat(c, ph, fx, fy, z, tuuli) {
  const kv = (u) => { const k = clamp(u, 0, 0.999) * 4, i = Math.floor(k); return seko(KIP_V[i], KIP_V[i + 1], k - i); };
  for (let i = 0; i < 190; i++) {
    const q = (j) => hash(i * 3.37 + j * 1.77 + 41);
    const rate = 0.3 + 0.45 * q(2), u = (((ph * rate * 0.6 + q(3)) % 1) + 1) % 1;
    const korkeus = (70 + 300 * Math.pow(q(4), 1.7) + (q(5) < 0.07 ? 420 : 0)) * z;
    const dir = q(7) < 0.5 ? -1 : 1, lev = (24 + 190 * q(8)) * z;
    const pos = (uu) => {
      const n = 1 - Math.pow(1 - clamp(uu, 0, 1), 1.6), ulos = Math.pow(n, 1.5);
      const x = fx + (q(6) - 0.5) * 40 * z * (1 - 0.6 * n) + dir * lev * ulos + tuuli * 260 * z * Math.pow(n, 1.4) + 9 * z * Math.sin(ph * 1.7 + i) * n;
      const y = fy - 30 * z - korkeus * n + smooth(0.6, 1, uu) * (30 + 110 * q(9)) * z * (lev / (214 * z));   // ulkoreunat kaartuvat alas
      return [x, y];
    };
    const a = smooth(0, 0.05, u) * (1 - smooth(0.72, 1, u)), P1 = pos(u), P0 = pos(u - 0.02);
    if (a < 0.03) continue;
    const col = kv(u), r = (1.3 + 1.5 * q(10)) * z * (1 - 0.5 * smooth(0.4, 1, u));
    c.globalAlpha = a * 0.9; c.strokeStyle = col; c.lineWidth = r * 0.9; c.lineCap = 'round';
    c.beginPath(); c.moveTo(P0[0], P0[1]); c.lineTo(P1[0], P1[1]); c.stroke();
    c.globalAlpha = a * 0.22; c.fillStyle = col; c.beginPath(); c.arc(P1[0], P1[1], r * 2.6, 0, 6.283); c.fill();
    c.globalAlpha = a; c.fillStyle = col; c.beginPath(); c.arc(P1[0], P1[1], r, 0, 6.283); c.fill();
  }
  c.globalAlpha = 1;
}
// Lähikerros: epätarkkoja pehmeitä kiekkoja (bokeh), himmeitä ja lämpimiä; kulkevat hitaasti silmukoissa (sama vaihe ph)
function bokeh(c, ph, valoS) {
  for (let i = 0; i < 7; i++) {
    const q = (j) => hash(i * 4.13 + j * 1.91 + 601);
    const x = 140 + 1640 * q(1) + 130 * Math.sin(ph * 0.11 + q(2) * 6.28), y = 160 + 700 * q(3) + 85 * Math.cos(ph * 0.09 + q(4) * 6.28), r = 26 + 24 * q(5);
    const a = 0.015 + 0.26 * valoS(x, y);
    const g = c.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, `rgba(232,150,70,${(a * 0.6).toFixed(3)})`); g.addColorStop(0.55, `rgba(232,150,70,${(a * 0.5).toFixed(3)})`); g.addColorStop(1, 'rgba(232,150,70,0)');
    c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, 6.283); c.fill();
  }
}

// ------------------------------------------------------------------------------------------------------------------
// Luminanssikartta (pieni puskuri) kimalteen taustalle
// ------------------------------------------------------------------------------------------------------------------
function lumKartta(K, kam, ph) {
  const b = puskuri('sauna_lum', LUM_W, LUM_H), x = b.getContext('2d', { willReadFrequently: true });
  x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1; x.globalCompositeOperation = 'source-over'; x.filter = 'none';
  x.fillStyle = '#000'; x.fillRect(0, 0, LUM_W, LUM_H);
  x.setTransform(LUM_W / W, 0, 0, LUM_H / H, 0, 0);
  maisema(x, K, kam, ph, { pieni: true });
  x.setTransform(1, 0, 0, 1, 0, 0);
  const d = x.getImageData(0, 0, LUM_W, LUM_H).data, L = new Float32Array(LUM_W * LUM_H);
  for (let i = 0; i < L.length; i++) L[i] = (0.2126 * d[i * 4] + 0.7152 * d[i * 4 + 1] + 0.0722 * d[i * 4 + 2]) / 255;
  return (px, py) => L[clamp(Math.floor((py / H) * LUM_H), 0, LUM_H - 1) * LUM_W + clamp(Math.floor((px / W) * LUM_W), 0, LUM_W - 1)];
}

export const kortti = teeKortti({
  id: 'kuula_sauna', paletti: { tausta: '#070C1E' },
  // päävalo nuotio oikealla maan tasalla: valo tulee oikealta (kohti = suunta valoon päin), varjot vasemmalle
  valo: { kohti: [0.9, -0.1], vari: '#F28A2E', varjo: '#0C0709', heitto: [-LAHDE_PIT, 0.1], reuna: 0.5, savy: 0.1 },
  kamera: () => ({ x: 960, y: 540, zoom: 1, kehys: 0 }),
  valmistele(S) {
    const cue = (id) => { const c = S.cue(id); if (!c) throw new Error('kuula_sauna: cue puuttuu: ' + id); return c; };
    const f4 = cue('fermaatti_004'), cr = cue('cresc_aalto_009'), f6 = cue('fermaatti_006');
    const ravistukset = S.ev.iskut.filter((x) => x >= f4.alku - 0.05 && x < f4.alku + 0.05);   // 93,56 (subito_f_001)
    const laskeutuminen = (cr.loppu - cr.alku) / 2;
    const tuli = S.voima((t) => 0.25 + S.kanava('orkesteri_aanekkyys', t), { massa: 2, kitka: 1.2 });
    const kamera = (t) => {
      if (t >= f6.alku - 0.01) { const k = smooth(f6.alku, f6.loppu, t); return { cx: KUVAT[1].cx + 20 * k, cy: KUVAT[1].cy, z: KUVAT[1].z + 0.03 * k, ala: 1, tuuli: 0.1 + 0.9 * smooth(f6.alku, f6.alku + 2.5, t), t0: f6.alku }; }
      const k = smooth(cr.alku, cr.loppu, t);
      return { cx: KUVAT[0].cx + 30 * k, cy: KUVAT[0].cy, z: 1 + 0.04 * k, ala: 0, tuuli: 0.05, t0: cr.alku };
    };
    return { ravistukset, laskeutuminen, tuli, kamera };
  },
  piirra(K, t, S, Va) {
    const kam = Va.kamera(t), ph = Va.tuli.paikka(t);
    K.taso(1, (c) => {
      maisema(c, K, kam, ph);
      if (K.esine) return;                                                     // pallo piirtää oman kimalteensa ja hileensä
      const lum = lumKartta(K, kam, ph);
      // nuotion paikka kuvassa (kamera huomioiden)
      const fx = (FIRE.x - kam.cx - 960) * kam.z + 960, fy = (FIRE.y - kam.cy - 540) * kam.z + 540;
      const valoS = (x, y) => Math.exp(-(((x - fx) / (620 * kam.z)) ** 2) - (((y - fy) / (330 * kam.z)) ** 2));
      const Wf = Math.max(2600, 2 * (1920 - fx) + 120), alue = [fx - 0.5 * Wf, 0, fx + 0.5 * Wf, 1080];         // nousuvirta (rullien väli) nuotion kohdalle
      // kimalle: tausta = "kontrasti valoon nähden": tulen valopiirin ulkopuolella hiutaleet ovat tummia siluetteja (korkea arvo -> tumma levy),
      // valossa vaaleampi ja lämmin; välähdykset (valoKerroin) vain valopiirissä; kaikki hiutaleet saavat lämpimän sävyn (ei kylmänvalkoista)
      const yht = { ...AINEET.sauna, t, S, alue, ravistukset: Va.ravistukset, laskeutuminen: Va.laskeutuminen, virtaus: 0.7,
        savyt: ['#5E3820', '#4E3220', '#5E4C3E'], savyOsuus: 1,
        tausta: (x, y) => clamp(0.95 - 1.1 * valoS(x, y), 0.3, 0.95), valoKerroin: (x, y) => clamp(valoS(x, y) * 1.1 - 0.12, 0, 1), teraa: 0.97, kirkkaus: 0.8 };
      const maara = Math.round(AINEET.sauna.maara * Wf / 1920);
      kimalle(c, { ...yht, maara, syvyys: 'taka' });
      kimalle(c, { ...yht, maara, syvyys: 'keski' });
      tuhkaPylvas(c, ph, fx, fy, kam.z, kam.tuuli, valoS);
      kipinat(c, ph, fx, fy, kam.z, kam.tuuli);
      // tuhka kulkee nesteen mukana (alue liukuu hitaasti oikealle kameran leikkauksen jälkeen) ja näkyy vain tulen valossa
      const sx = kam.ala ? 30 * (t - kam.t0) : 0;
      hile(c, { t, S, laji: 'tuhka', alue: [alue[0] + sx, alue[1], alue[2] + sx, alue[3]], maara: 260, siemen: 9, mittakaava: 0.9, virtaus: 0.7, ravistukset: Va.ravistukset, valo: (x, y) => valoS(x, y) * 1.7 });
      bokeh(c, ph, valoS);
    });
  },
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
