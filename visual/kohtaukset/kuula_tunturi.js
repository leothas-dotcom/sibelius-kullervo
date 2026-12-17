// kuula_tunturi.js – Lasikuula, T2 kuula 3: tunturi RUSKASSA (A13, t=164,60) ja PYRYSSÄ (A14, t=537,80). Hän ei ole kuvassa.
// Sisäkuva (tyyliopas §2.3): koko kuva on tunturin rinne. Ei lasia, kaarta, kupolia eikä kalvoa. Kuulan oma aine: ruskan lehdet / pyryn lumi.
// AINOA valonlähde: matala aurinko oikealla edessä (kuvassa x≈1580, y≈150). Ruskassa varjot lankeavat kohti kameraa ja vasemmalle,
// pitkinä (sheari 1,35 x korkeus vasemmalle, 0,38 x korkeus alas); kallioiden oikeat reunat saavat reunavalon (aurinko takaa).
// Pyryssä aurinko on samassa suunnassa sumeana pyryn takana: ei heittovarjoa, vain pehmeä tummuma kosketuskohdassa, lumi sinistä varjossa.
// Maisema seisoo; kamera hitaasti eteenpäin, hile ja kehä elävät. Horisontti 30 % (y=324).
//
// ANKKURITAULUKKO (CLAUDE.md 1, saannot 8–9). Ei kovakoodattuja sekunteja: tila ja kamera johdetaan cueista.
//   näkyvä asia / liike                                  | cue / kanava                                            | aikavakio
//   tila: ruska (A13) vs pyry (A14)                      | pyry alkaa tasanne_ff_004.alku (536,5), muuten ruska      | suora leikkaus (X13)
//   ruskan alku / tunturin sävyt                         | harmonia_vaihto_039.t (161,87, X5) = ravistus             | ravistuksen jälki: nesteen vakiot (kuula.js)
//   ravistuksen jälki ruskassa (X5)                      | harmonia_vaihto_039.t                                    | lasku = cresc_kaari_003:n kesto / 2
//   ravistuksen jälki pyryssä (X13)                      | tasanne_ff_004.alku                                      | lasku = tasanne_ff_004:n kesto / 2
//   kehän pyöriminen laen ympäri (vastapäivään)          | S.voima(orkesteri_aanekkyys), massa 2, kitka 1,2          | inertia, ei hyppyjä
//   kehän laajeneminen ravistuksesta                     | sama ravistusaika + exp(-dt/3,2) (nesteen TAUS)          | 3,2 s
//   lehtien kieppuminen pituusakselin ympäri             | sama voimavaihe ph                                       | –
//   kääpiökoivujen lehtien huojunta                      | sama voimavaihe ph                                       | ±2 px
//   valon kirkastuminen (ruska)                          | cresc_kaari_003 (149,1–176,85), smoothstep               | mp -> ff
//   kamera: hidas eteneminen                             | ruska: cresc_kaari_003; pyry: tasanne_ff_004             | zoom 1 -> 1,05 / 1,03
//   pyryn sumun tiheys                                   | tasanne_ff_004 (alku..loppu), smoothstep                  | 0,86 -> 1
//   lähihiutaleiden (pehmeä kiekko) liike                | sama voimavaihe ph                                       | hidas silmukka
//   maisema (kivet, koivut, kallio, tunturi)             | ei liikettä                                              | –
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { KUULAT, AINEET, kimalle, hile, puskuri } from '../kuula.js';

const W = 1920, H = 1080;
const HOR = 324;                                       // horisontti 30 %
const SUN = { x: 1580, y: 150 };
const V = KUULAT.tunturi.vari;
const LUM_W = 96, LUM_H = 54;
const SHEARI = { x: -1.35, y: 0.38 };                  // varjon siirtymä / korkeus (kohti kameraa ja vasemmalle)
const HUIPPU = { x: 1450, y: 440 };                    // lakipiste: kehä pyörii tämän ympäri

const rgb = (h) => { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
const seko = (a, b, k) => {
  const A = rgb(a), B = rgb(b);
  return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * clamp(k, 0, 1)).toString(16).padStart(2, '0')).join('');
};
const poly = (c, pts) => { c.beginPath(); pts.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]))); c.closePath(); };
const sy = (y) => clamp((y - HOR) / 756, 0, 1.2);        // syvyys: 0 horisontissa, 1 alareunassa
const mitta = (y) => 0.16 + 1.25 * sy(y);                // esineen mittakaava syvyyden mukaan

// ------------------------------------------------------------------------------------------------------------------
// Kiinteä maailma
// ------------------------------------------------------------------------------------------------------------------
const kaukoY = (x) => HOR - 22 - 84 * (0.62 * Math.pow(Math.abs(Math.sin(x / 430 + 0.6)), 1.5) + 0.38 * Math.pow(Math.abs(Math.sin(x / 177 + 2.0)), 2.2));   // kaukotunturin siluetti
const keskiY = (x) => HOR + 16 + 16 * Math.sin(x / 190) + 9 * Math.sin(x / 71);                                                                           // keskimaan kumpuilu
const harjaY = (x) => 650 - 0.145 * x + 26 * Math.sin(x / 310 + 1) + 9 * Math.sin(x / 97);                                                              // lähirinteen reuna (nousee oikealle ylös)

const KIVET = [];   // kivikko rinteellä: syvyyden mukaan järjestetty
for (let i = 0; i < 40; i++) {
  const q = (j) => hash(i * 2.93 + j * 1.71 + 905);
  const x = -150 + 2250 * q(1), hy = harjaY(x), y = hy + 14 + (1090 - hy) * Math.pow(q(2), 1.25);
  const s = mitta(y), w = (55 + 120 * q(3)) * s;
  KIVET.push({ x, y, w, h: w * (0.42 + 0.38 * q(4)), s: i * 3 + 1, ruskeus: q(5) });
}
KIVET.sort((a, b) => a.y - b.y);
const ETUKIVET = [   // alareunan lohkareet (pyryssä lumeen peittyviä)
  { x: 1120, y: 1090, w: 380, h: 190, s: 211 }, { x: 1690, y: 1100, w: 300, h: 150, s: 217 }, { x: 60, y: 1096, w: 260, h: 130, s: 223 },
];
const LAIKUT = [];   // kasvillisuuslaikut (puolukka, varvut, jäkälä) rinteellä
for (let i = 0; i < 520; i++) {
  const q = (j) => hash(i * 1.97 + j * 2.31 + 3301);
  const x = -200 + 2350 * q(1), hy = harjaY(x), y = hy + 6 + (1090 - hy) * Math.pow(q(2), 1.1);
  LAIKUT.push({ x, y, w: (9 + 26 * q(3)) * mitta(y), k: q(4) });
}
const KOIVUT = [];   // kääpiökoivukasat
for (let i = 0; i < 34; i++) {
  const q = (j) => hash(i * 3.13 + j * 1.19 + 7001);
  const x = -100 + 2150 * q(1), hy = harjaY(x), y = hy + 30 + (1020 - hy) * Math.pow(q(2), 1.15);
  KOIVUT.push({ x, y, s: mitta(y) * (0.85 + 0.5 * q(3)), seed: i * 5 + 2 });
}
const ETUKOIVUT = [{ x: 1560, y: 1066, s: 2.1, seed: 901 }, { x: 1830, y: 1072, s: 1.8, seed: 907 }, { x: 760, y: 1076, s: 1.7, seed: 913 }];

// ------------------------------------------------------------------------------------------------------------------
// Piirtoapurit
// ------------------------------------------------------------------------------------------------------------------
function ulkoviiva(x, y, w, h, s) {   // lohkareen särmikäs ääriviiva: pohja (x,y), leveys w, korkeus h
  const pts = [[x - w * 0.5, y + 1]], n = 7;
  for (let k = 1; k < n; k++) {
    const a = Math.PI * (1 - k / n), r = 0.74 + 0.42 * hash(s * 3.1 + k * 1.7);
    pts.push([x + Math.cos(a) * w * 0.5 * r, y - Math.min(1, Math.sin(a) * 1.25) * h * (0.78 + 0.28 * hash(s + k))]);
  }
  pts.push([x + w * 0.5, y + 1]);
  return pts;
}
function varjoLohkare(c, pts, y0, st) {
  if (st.pyry) return;
  const sh = pts.map(([px, py]) => { const hh = Math.max(0, y0 - py); return [px + SHEARI.x * hh, y0 + SHEARI.y * hh * 0.9 + (py > y0 ? py - y0 : 0)]; });
  c.save(); c.globalAlpha = 0.5; c.fillStyle = '#26324E'; poly(c, sh); c.fill(); c.restore();
}
function lohkare(c, o, st) {
  const { x, y, w, h, s } = o, pts = ulkoviiva(x, y, w, h, s), d = sy(y), rim = Math.max(1.4, w * 0.018);
  if (st.pyry) {   // pehmeä tummuma kosketuskohdassa, ei heittovarjoa
    const g = c.createRadialGradient(x, y + 2, 0, x, y + 2, w * 0.7);
    g.addColorStop(0, 'rgba(60,78,110,0.36)'); g.addColorStop(1, 'rgba(60,78,110,0)');
    c.save(); c.translate(0, 0); c.fillStyle = g; c.beginPath(); c.ellipse(x, y + 2, w * 0.7, h * 0.22, 0, 0, 6.283); c.fill(); c.restore();
  } else varjoLohkare(c, pts, y, st);
  c.save();
  poly(c, pts); c.clip();
  if (!st.pyry) {
    c.fillStyle = V.meripihkaKirkas; c.fillRect(x - w, y - h * 1.3, w * 2, h * 1.6);                  // reunavalo: koko silhuetti ensin
    c.translate(-rim, rim * 0.85);
    const g = c.createLinearGradient(x + w * 0.35, y - h, x - w * 0.45, y + 2);
    g.addColorStop(0, seko('#FFF6DC', '#C4CEDC', d * 0.45)); g.addColorStop(0.4, seko('#E8DFC0', '#A8B8D0', d * 0.45)); g.addColorStop(1, seko('#8C8EA0', '#7C93B8', d * 0.45));
    c.fillStyle = g; poly(c, pts); c.fill();
    c.fillStyle = 'rgba(40,52,84,0.34)'; poly(c, [[x - w, y - h * 1.3], [x + w * 0.02, y - h * 1.3], [x - w * 0.12, y - h * 0.2], [x - w * 0.3, y + 2], [x - w, y + 2]]); c.fill();   // vasen tahko varjossa
    c.fillStyle = 'rgba(30,38,64,0.36)'; c.fillRect(x - w, y - h * 0.16, w * 2, h * 0.3);                                  // pohjan varjo
    for (let k = 0; k < 9; k++) {                                                                                           // jäkälälaikut (pieniä, epäsäännöllisiä)
      const qa = hash(s * 1.3 + k * 2.1), qb = hash(s * 2.7 + k * 1.1);
      c.fillStyle = k % 3 ? 'rgba(206,204,140,0.34)' : 'rgba(255,250,226,0.5)';
      c.beginPath(); c.ellipse(x + (qa - 0.5) * w * 0.8, y - h * (0.15 + 0.7 * qb), w * 0.025 * (1 + qa), w * 0.016 * (1 + qb), qa * 3, 0, 6.283); c.fill();
    }
  } else {
    const g = c.createLinearGradient(x, y - h, x, y);
    g.addColorStop(0, '#7E8EAA'); g.addColorStop(1, '#4A5972');
    c.fillStyle = g; poly(c, pts); c.fill();
    // lumi kasautunut länsipuolelle (vasen) ja päälle
    c.fillStyle = '#E8EEF7'; poly(c, [[x - w, y - h * 1.3], [x + w * 0.12, y - h * 1.3], [x + w * 0.05, y - h * 0.62], [x - w * 0.18, y - h * 0.34], [x - w * 0.3, y - h * 0.05], [x - w, y + 4]]); c.fill();
    c.fillStyle = 'rgba(143,166,200,0.75)'; poly(c, [[x - w, y - h * 0.5], [x - w * 0.2, y - h * 0.34], [x - w * 0.34, y - h * 0.02], [x - w, y + 4]]); c.fill();   // sininen varjo lumessa
  }
  c.restore();
  if (st.pyry) {   // lumipenkka kiven länsipuolella maassa
    const g = c.createRadialGradient(x - w * 0.58, y, 0, x - w * 0.58, y, w * 0.55);
    g.addColorStop(0, 'rgba(236,242,250,0.95)'); g.addColorStop(0.6, 'rgba(226,234,246,0.75)'); g.addColorStop(1, 'rgba(226,234,246,0)');
    c.fillStyle = g; c.beginPath(); c.ellipse(x - w * 0.58, y, w * 0.55, h * 0.3, 0, 0, 6.283); c.fill();
  }
}
function kallio(c, st) {   // etualan suuri jäkälän peittämä kallio vasemmassa alakulmassa
  const pts = [[-80, 1100], [-80, 905], [60, 850], [210, 830], [330, 792], [470, 804], [560, 850], [690, 884], [760, 960], [800, 1100]];
  if (!st.pyry) {
    c.save(); c.globalAlpha = 0.5; c.fillStyle = '#26324E';
    poly(c, [[470, 804], [560, 850], [690, 884], [760, 960], [800, 1100], [-80, 1100], [250, 1080], [330, 1000], [440, 940], [330, 840]]); c.restore();
    c.save(); poly(c, pts); c.clip();
    c.fillStyle = V.meripihkaKirkas; c.fillRect(-100, 770, 1000, 400);
    c.translate(-2.5, 2);
    const g = c.createLinearGradient(520, 780, 100, 1100);
    g.addColorStop(0, '#FFF0CC'); g.addColorStop(0.3, '#D9D0B4'); g.addColorStop(1, '#6C7A98');
    c.fillStyle = g; poly(c, pts); c.fill();
    c.fillStyle = 'rgba(244,226,176,0.7)'; poly(c, [[-80, 905], [60, 850], [210, 830], [330, 792], [470, 804], [560, 850], [450, 870], [300, 850], [150, 880], [-80, 940]]); c.fill();   // valaistu yläpinta
    c.fillStyle = 'rgba(44,56,92,0.42)'; poly(c, [[-80, 940], [150, 880], [300, 850], [450, 870], [560, 850], [690, 884], [760, 960], [800, 1100], [-80, 1100]]); c.fill();       // etuseinä varjossa
    c.strokeStyle = 'rgba(30,38,66,0.55)'; c.lineWidth = 2.2;
    for (const [a, b, cc, d] of [[140, 900, 190, 1060], [420, 880, 380, 1010], [600, 900, 640, 1040], [300, 930, 260, 1020]]) { c.beginPath(); c.moveTo(a, b); c.lineTo((a + cc) / 2 + 12, (b + d) / 2); c.lineTo(cc, d); c.stroke(); }   // halkeamat
    for (let k = 0; k < 40; k++) {                                                                                                                                                  // jäkälälaikut
      const qa = hash(k * 1.9 + 71), qb = hash(k * 2.7 + 33);
      c.fillStyle = k % 3 ? 'rgba(236,234,200,0.5)' : 'rgba(196,202,120,0.38)';
      c.beginPath(); c.ellipse(-20 + 800 * qa, 850 + 230 * qb, 4 + 10 * qa * qb, 3 + 5 * qb, qa * 3, 0, 6.283); c.fill();
    }
    c.restore();
  } else {
    c.save(); poly(c, pts); c.clip();
    const g = c.createLinearGradient(0, 790, 0, 1100); g.addColorStop(0, '#E6EDF7'); g.addColorStop(0.5, '#A9BBD6'); g.addColorStop(1, '#5D6E8C');
    c.fillStyle = g; poly(c, pts); c.fill();
    c.fillStyle = 'rgba(70,88,126,0.55)'; poly(c, [[560, 850], [690, 884], [760, 960], [800, 1100], [520, 1100], [560, 950]]); c.fill();
    c.restore();
  }
}
function koivu(c, o, st, ph) {   // kääpiökoivukasa: ohuet rungot ja lehdet (ruska) tai paljaat oksat ja lumi (pyry)
  const { x, y, s, seed } = o, d = sy(y);
  if (!st.pyry) {
    c.save(); c.globalAlpha = 0.45; c.fillStyle = '#26324E';
    c.beginPath(); c.moveTo(x - 30 * s, y); c.lineTo(x - 30 * s + SHEARI.x * 46 * s, y + SHEARI.y * 46 * s); c.lineTo(x + 36 * s + SHEARI.x * 46 * s, y + SHEARI.y * 40 * s); c.lineTo(x + 36 * s, y); c.fill();
    c.restore();
  } else {
    const g = c.createRadialGradient(x, y, 0, x, y, 40 * s); g.addColorStop(0, 'rgba(60,78,110,0.32)'); g.addColorStop(1, 'rgba(60,78,110,0)');
    c.fillStyle = g; c.beginPath(); c.ellipse(x, y, 40 * s, 9 * s, 0, 0, 6.283); c.fill();
  }
  const rungot = 6;
  for (let r = 0; r < rungot; r++) {
    const q = (j) => hash(seed * 2.3 + r * 1.9 + j * 0.77);
    const a = (q(1) - 0.5) * 1.5, len = (42 + 40 * q(2)) * s, ex = x + Math.sin(a) * len, ey = y - Math.cos(a) * len * (0.8 + 0.2 * q(3));
    c.strokeStyle = st.pyry ? '#3A3A46' : seko('#4A3426', '#2E3550', d * 0.4); c.lineWidth = Math.max(1, 2.1 * s);
    c.beginPath(); c.moveTo(x + (q(4) - 0.5) * 14 * s, y + 2); c.quadraticCurveTo(x + Math.sin(a) * len * 0.3 + (q(5) - 0.5) * 12 * s, y - len * 0.55, ex, ey); c.stroke();
    if (st.pyry) {
      c.fillStyle = '#E2EAF5'; c.beginPath(); c.ellipse(ex - 3 * s, ey + 2 * s, 6 * s, 2.6 * s, 0, 0, 6.283); c.fill();
      continue;
    }
    const nl = 9;
    for (let k = 0; k < nl; k++) {
      const u = 0.35 + 0.65 * (k / (nl - 1)), qq = (j) => hash(seed * 3.7 + r * 5.1 + k * 1.3 + j * 0.53);
      const lx = lerp(x, ex, u) + (qq(1) - 0.5) * 30 * s + 1.8 * Math.sin(ph * 0.9 + r + k), ly = lerp(y, ey, u) + (qq(2) - 0.5) * 20 * s - 4 * s;
      const sun = clamp(0.5 + (lx - x) / (60 * s) * 0.5 + (y - ly) / (80 * s) * 0.3, 0, 1);   // aurinko oikealta ylhäältä: oikea/yläreuna valossa
      const col = qq(3) < 0.5 ? V.ruska : (qq(3) < 0.78 ? V.meripihka : V.ruoste);
      c.fillStyle = seko(seko(col, V.ruskaVarjo, 0.55 * (1 - sun)), V.meripihkaKirkas, 0.35 * sun * sun);
      c.beginPath(); c.ellipse(lx, ly, (7.5 + 4 * qq(4)) * s, (4.4 + 2 * qq(5)) * s, qq(6) * 3.14, 0, 6.283); c.fill();
    }
  }
}

// kehän lehdet / hiutaleet: vaakakehä laen ympäri vastapäivään (ylhäältä katsoen), puhdas funktio vaiheesta ph
function kehä(c, ph, st, taka, pieni) {
  if (pieni) return;
  const N = st.pyry ? 110 : 64, cx = HUIPPU.x, cy = HUIPPU.y, laaj = st.laaj;
  for (let i = 0; i < N; i++) {
    const q = (j) => hash(i * 1.77 + j * 2.13 + 8801);
    const th = (i / N) * 6.283 + q(1) * 0.5 + ph * 0.42;   // kasvava kulma = vastapäivään ylhäältä katsoen
    const sn = Math.sin(th);
    if ((sn > 0) !== taka) continue;
    const rad = (520 + 300 * q(2)) * laaj, ry = (62 + 70 * q(3)) * laaj;
    const x = cx + Math.cos(th) * rad, y = cy - sn * ry + 26 * q(4) - 10 + 14 * Math.sin(ph * 0.7 + i);
    const s = (1.3 + 0.8 * (-sn)) * (0.9 + 0.3 * q(5));
    const ang = Math.atan2(-Math.cos(th) * ry, -sn * rad);
    c.save(); c.translate(x, y);
    if (st.pyry) {
      const r = (st.pyry && q(7) < 0.14 ? 6.5 : 3.4) * s;
      const g = c.createRadialGradient(0, 0, 0, 0, 0, r * 1.3); g.addColorStop(0, 'rgba(246,250,255,0.9)'); g.addColorStop(0.6, 'rgba(236,243,252,0.7)'); g.addColorStop(1, 'rgba(236,243,252,0)');
      c.globalAlpha = taka ? 0.6 : 0.9; c.fillStyle = g; c.beginPath(); c.arc(0, 0, r * 1.3, 0, 6.283); c.fill();
    } else {
      const rot = ph * (1.1 + q(6)) + q(8) * 6.283, f = Math.cos(rot), af = Math.max(0.3, Math.abs(f));
      const ryL = Math.max(1.8, 5.4 * s * af), col = q(9) < 0.2 ? V.jakala : (q(9) < 0.55 ? V.meripihka : V.ruska);
      c.rotate(ang * 0.55 + q(10) - 0.5); c.globalAlpha = taka ? 0.8 : 1;
      c.fillStyle = f > 0 ? seko(col, V.meripihkaKirkas, 0.3) : seko(col, V.ruskaVarjo, 0.5);
      c.beginPath(); c.ellipse(0, 0, 11 * s, ryL, 0, 0, 6.283); c.fill();
      if (ryL > 3) { c.strokeStyle = 'rgba(120,60,20,0.7)'; c.lineWidth = Math.max(0.6, 0.9 * s); c.beginPath(); c.moveTo(-9 * s, 0); c.lineTo(8 * s, 0); c.stroke(); }
    }
    c.restore();
  }
  c.globalAlpha = 1;
}
// lähikerros: suuria pehmeitä täytettyjä kiekkoja (ei reunaviivaa)
function pehmeat(c, ph, st) {
  const n = st.pyry ? 6 : 3;
  for (let i = 0; i < n; i++) {
    const q = (j) => hash(i * 4.13 + j * 1.91 + 5201);
    const x = 160 + 1600 * q(1) + 120 * Math.sin(ph * 0.1 + q(2) * 6.28), y = 220 + 640 * q(3) + 70 * Math.cos(ph * 0.08 + q(4) * 6.28), r = (st.pyry ? 70 : 52) + 55 * q(5);
    const g = c.createRadialGradient(x, y, 0, x, y, r), col = st.pyry ? '244,248,255' : '238,170,80', a = st.pyry ? 0.34 : 0.13;
    g.addColorStop(0, `rgba(${col},${a})`); g.addColorStop(0.6, `rgba(${col},${a * 0.8})`); g.addColorStop(1, `rgba(${col},0)`);
    c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, 6.283); c.fill();
  }
}

// ------------------------------------------------------------------------------------------------------------------
// Maisema
// ------------------------------------------------------------------------------------------------------------------
function sumu(c, a, y0 = 0) {   // pyryn sumu: tiheämpi ylhäällä ja kaukana
  if (a <= 0.01) return;
  const g = c.createLinearGradient(0, y0, 0, H + 60);
  g.addColorStop(0, `rgba(212,222,234,${a})`); g.addColorStop(0.5, `rgba(214,224,236,${a * 0.9})`); g.addColorStop(1, `rgba(214,224,236,${a * 0.6})`);
  c.fillStyle = g; c.fillRect(-1200, y0 - 600, 4400, H + 1800);
}
function maisema(c, K, kam, ph, st, o = {}) {
  const pieni = !!o.pieni, base = c.getTransform();
  const kerros = (f, fn) => {   // yksinkertainen parallaksi: kaukana pienempi zoom ja siirto
    c.setTransform(base);
    const z = 1 + (kam.z - 1) * f;
    c.translate(960, 540); c.scale(z, z); c.translate(-960 - kam.cx * f, -540);
    fn();
  };
  const sumuA = st.pyry ? st.sumu : 0;
  // 1. taivas + aurinko
  kerros(0.1, () => {
    const g = c.createLinearGradient(0, -200, 0, HOR + 10);
    if (st.pyry) { g.addColorStop(0, '#B4C2D4'); g.addColorStop(0.7, '#D2DCE8'); g.addColorStop(1, '#E4EAF1'); }
    else { g.addColorStop(0, '#86A6D2'); g.addColorStop(0.45, V.taivasYla); g.addColorStop(0.8, '#E3CFA4'); g.addColorStop(1, V.taivasAla); }
    c.fillStyle = g; c.fillRect(-1400, -400, 4800, HOR + 430);
    const gl = c.createRadialGradient(SUN.x, SUN.y, 0, SUN.x, SUN.y, st.pyry ? 520 : 680);
    if (st.pyry) { gl.addColorStop(0, 'rgba(255,248,230,1)'); gl.addColorStop(0.3, 'rgba(255,242,220,0.62)'); gl.addColorStop(1, 'rgba(255,240,216,0)'); }
    else { gl.addColorStop(0, 'rgba(255,236,190,0.95)'); gl.addColorStop(0.12, 'rgba(255,214,140,0.62)'); gl.addColorStop(0.4, 'rgba(255,200,120,0.2)'); gl.addColorStop(1, 'rgba(255,200,120,0)'); }
    c.fillStyle = gl; c.fillRect(-1400, -800, 4800, 1500);
    if (st.pyry) sumu(c, 0.0);
    if (!st.pyry) { c.fillStyle = '#FFF4D2'; c.beginPath(); c.arc(SUN.x, SUN.y, 30, 0, 6.283); c.fill(); }
  });
  // 2. kaukotunturi (kylmän sininen) + keskimaa
  kerros(0.2, () => {
    const k = [[-400, 1100]]; for (let x = -400; x <= 2400; x += 14) k.push([x, kaukoY(x)]); k.push([2400, 1100]);
    const g = c.createLinearGradient(-300, 0, 2300, 0);
    g.addColorStop(0, V.sininenKaukana); g.addColorStop(0.55, seko(V.sininenKaukana, V.sininenVaalea, 0.5)); g.addColorStop(1, seko(V.sininenVaalea, '#F0D6A8', 0.45));
    c.fillStyle = g; poly(c, k); c.fill();

    if (!st.pyry) {   // reunavalo kaukotunturin oikeille harjanteille
      c.strokeStyle = 'rgba(255,214,150,0.55)'; c.lineWidth = 2.2; c.beginPath();
      for (let x = 1000; x <= 2400; x += 10) (x === 1000 ? c.moveTo(x, kaukoY(x)) : c.lineTo(x, kaukoY(x))); c.stroke();
    }
    // keskimaa: vaaleanruskea hämärtyvä alanko
    const m = [[-400, 1100]]; for (let x = -400; x <= 2400; x += 14) m.push([x, keskiY(x)]); m.push([2400, 1100]);
    const gm = c.createLinearGradient(0, HOR, 0, HOR + 140);
    gm.addColorStop(0, seko('#C8A06A', V.sininenKaukana, 0.55)); gm.addColorStop(1, seko('#B8864A', V.sininenKaukana, 0.25));
    c.fillStyle = gm; poly(c, m); c.fill();
    if (!st.pyry) for (let i = 0; i < 22; i++) {   // oranssit ruskalaikut kaukana
      const q = (j) => hash(i * 2.9 + j * 1.3 + 4400), x = -300 + 2600 * q(1);
      c.fillStyle = seko(V.ruska, V.sininenKaukana, 0.55); c.globalAlpha = 0.55;
      c.beginPath(); c.ellipse(x, keskiY(x) + 12 + 70 * q(2), 70 + 90 * q(3), 8 + 10 * q(4), 0, 0, 6.283); c.fill();
    }
    c.globalAlpha = 1;
    if (st.pyry) { c.setTransform(base); sumu(c, sumuA * 0.92, HOR - 250); }
  });
  // 3. lähirinne
  kerros(0.55, () => {
    const r = [[-500, 1200]]; for (let x = -500; x <= 2500; x += 14) r.push([x, harjaY(x)]); r.push([2500, 1200]);
    const g = c.createLinearGradient(0, 370, 0, 1090);
    if (st.pyry) { g.addColorStop(0, '#D4DDEA'); g.addColorStop(0.4, '#C2CFE2'); g.addColorStop(1, '#9AAECC'); }
    else { g.addColorStop(0, seko('#B8955C', V.sininenKaukana, 0.35)); g.addColorStop(0.35, '#B08850'); g.addColorStop(1, '#5E4A38'); }
    c.fillStyle = g; poly(c, r); c.fill();
    c.save(); poly(c, r); c.clip();
    const sg = c.createRadialGradient(SUN.x - 100, harjaY(SUN.x) - 10, 0, SUN.x - 100, harjaY(SUN.x) + 80, 1100);   // matala valo hipaisee rinnettä oikealta
    if (st.pyry) { sg.addColorStop(0, 'rgba(255,250,240,0.35)'); sg.addColorStop(1, 'rgba(255,250,240,0)'); }
    else { sg.addColorStop(0, 'rgba(255,214,140,0.6)'); sg.addColorStop(0.45, 'rgba(255,200,120,0.22)'); sg.addColorStop(1, 'rgba(255,200,120,0)'); }
    c.save(); c.scale(1, 0.42); c.translate(0, (harjaY(SUN.x) + 40) * (1 / 0.42 - 1)); c.fillStyle = sg; c.fillRect(-1000, -1500, 4400, 4000); c.restore();
    for (const l of LAIKUT) {   // varvut, jäkälä, puolukka
      const d = sy(l.y);
      c.globalAlpha = st.pyry ? 0.35 : 0.42;
      if (st.pyry) c.fillStyle = l.k < 0.5 ? '#E2EAF4' : '#9FB3D0';
      else c.fillStyle = l.k < 0.34 ? seko('#9C6A34', V.sininenKaukana, 0.5 * (1 - d)) : (l.k < 0.7 ? seko('#8A7C4A', V.sininenKaukana, 0.4 * (1 - d)) : seko('#D2C292', V.sininenKaukana, 0.4 * (1 - d)));
      c.beginPath(); c.ellipse(l.x, l.y, l.w, l.w * 0.3, 0, 0, 6.283); c.fill();
    }
    c.globalAlpha = 1;
    c.restore();
    if (st.pyry) { c.setTransform(base); sumu(c, sumuA * 0.62, HOR - 100); }
  });
  // 4. kehän taka-puoli (lakia vastapäätä), sitten kivet ja koivut syvyysjärjestyksessä
  const KIVET_JARJ = [];
  for (const k of KIVET) KIVET_JARJ.push({ y: k.y, t: 'k', o: k });
  for (const k of KOIVUT) KIVET_JARJ.push({ y: k.y, t: 'b', o: k });
  KIVET_JARJ.sort((a, b) => a.y - b.y);
  kerros(0.75, () => { kehä(c, st.ph, st, true, pieni); });
  const ryhma = (f, y0, y1, sumuK) => {
    kerros(f, () => {
      for (const e of KIVET_JARJ) {
        if (e.y < y0 || e.y >= y1) continue;
        if (e.t === 'k') lohkare(c, e.o, st); else koivu(c, e.o, st, st.ph);
      }
    });
    if (st.pyry && sumuK > 0) { c.setTransform(base); sumu(c, sumuA * sumuK, HOR - 100); }
  };
  ryhma(0.7, -1e9, 560, 0.5);
  ryhma(0.85, 560, 780, 0.28);
  ryhma(1, 780, 1e9, 0);
  kerros(0.95, () => { kehä(c, st.ph, st, false, pieni); });
  // 5. etualan kallio ja alareunan lohkareet ja koivut
  kerros(1, () => {
    for (const k of ETUKIVET) lohkare(c, { ...k }, st);
    kallio(c, st);
    for (const k of ETUKOIVUT) koivu(c, k, st, st.ph);
  });
  c.setTransform(base);
}

// ------------------------------------------------------------------------------------------------------------------
// Luminanssikartta kimalteelle
// ------------------------------------------------------------------------------------------------------------------
function lumKartta(K, kam, st) {
  const b = puskuri('tunturi_lum', LUM_W, LUM_H), x = b.getContext('2d', { willReadFrequently: true });
  x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1; x.globalCompositeOperation = 'source-over'; x.filter = 'none';
  x.fillStyle = '#000'; x.fillRect(0, 0, LUM_W, LUM_H);
  x.setTransform(LUM_W / W, 0, 0, LUM_H / H, 0, 0);
  maisema(x, K, kam, st.ph, st, { pieni: true });
  x.setTransform(1, 0, 0, 1, 0, 0);
  const d = x.getImageData(0, 0, LUM_W, LUM_H).data, L = new Float32Array(LUM_W * LUM_H);
  for (let i = 0; i < L.length; i++) L[i] = (0.2126 * d[i * 4] + 0.7152 * d[i * 4 + 1] + 0.0722 * d[i * 4 + 2]) / 255;
  return (px, py) => L[clamp(Math.floor((py / H) * LUM_H), 0, LUM_H - 1) * LUM_W + clamp(Math.floor((px / W) * LUM_W), 0, LUM_W - 1)];
}

export const kortti = teeKortti({
  id: 'kuula_tunturi', paletti: { tausta: '#0B1220' },
  valo: { kohti: [0.7, -0.4], vari: '#F6C98A', varjo: '#26324E', heitto: [SHEARI.x, SHEARI.y], reuna: 0.5, savy: 0.1 },
  kamera: () => ({ x: 960, y: 540, zoom: 1, kehys: 0 }),
  valmistele(S) {
    const cue = (id) => { const c = S.cue(id); if (!c) throw new Error('kuula_tunturi: cue puuttuu: ' + id); return c; };
    const h39 = cue('harmonia_vaihto_039'), cr = cue('cresc_kaari_003'), ta = cue('tasanne_ff_004');
    const ravAika = (t0) => { const l = S.ev.iskut.filter((x) => Math.abs(x - t0) < 0.06); return l.length ? l : [t0]; };
    const ph = S.voima((t) => 0.25 + S.kanava('orkesteri_aanekkyys', t), { massa: 2, kitka: 1.2 });
    const tila = (t) => {
      const pyry = t >= ta.alku - 0.01;
      if (pyry) {
        const k = smooth(ta.alku, ta.loppu, t);
        return { pyry, rav: ravAika(ta.alku), las: (ta.loppu - ta.alku) / 2, t0: ta.alku, sumu: lerp(0.86, 1, k), cx: 40 * k, z: 1 + 0.03 * k, kirk: 0.6 };
      }
      const k = smooth(cr.alku, cr.loppu, t);
      return { pyry, rav: ravAika(h39.t), las: (cr.loppu - cr.alku) / 2, t0: h39.t, sumu: 0, cx: 50 * k, z: 1 + 0.05 * k, kirk: k };
    };
    return { ph, tila };
  },
  piirra(K, t, S, Va) {
    const T = Va.tila(t), ph = Va.ph.paikka(t);
    const dt = Math.max(0, t - T.t0), myrsky = Math.exp(-dt / 3.2);
    const st = { pyry: T.pyry, sumu: T.sumu, ph, laaj: 1 + 0.3 * myrsky + 0.12 * T.kirk };
    const kam = { cx: T.cx, z: T.z };
    K.taso(1, (c) => {
      maisema(c, K, kam, ph, st);
      if (K.esine) return;                                                    // pallo piirtää oman kimalteensa ja hileensä
      const lum = lumKartta(K, kam, st);
      const lit = (x, y) => clamp(0.3 + 0.7 * lum(x, y), 0.25, 1);
      const A = st.pyry ? AINEET.tunturiPyry : AINEET.tunturi;
      const yht = { ...A, t, S, alue: [0, 0, W, H], ravistukset: T.rav, laskeutuminen: T.las, virtaus: 0.7,
        tausta: (x, y) => (st.pyry ? 0.08 : clamp(0.9 - lum(x, y), 0.2, 0.85)), valoKerroin: st.pyry ? () => 1 : lit, teraa: 0.95, kirkkaus: 0.9, savyOsuus: 1 };
      yht.savyt = st.pyry ? ['#F2F6FC', '#C9D8EC', '#E4ECF7'] : ['#E7A24A', '#D9782B', '#EFE8D2', '#FFD27A'];
      kimalle(c, { ...yht, syvyys: 'taka', maara: Math.round(A.maara * 0.5) });
      kimalle(c, { ...yht, syvyys: 'keski', maara: Math.round(A.maara * 0.5) });
      const hy = { t, S, alue: [0, 0, W, H], virtaus: 0.7, ravistukset: T.rav, valo: lit };
      if (st.pyry) hile(c, { ...hy, laji: 'lumi', maara: 260, siemen: 3, mittakaava: 1.4 });
      else hile(c, { ...hy, laji: 'lehti', maara: 36, siemen: 4, mittakaava: 1.0 });
      pehmeat(c, ph, st);
    });
  },
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
