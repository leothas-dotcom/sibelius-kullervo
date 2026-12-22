// paikat/korpi.js – KORPI: kohtaukset 6 (F, G) ja 7 (Kallohonka). Sakea kuusikorpi talviyössä; kuusi syvyyttä: taivas, runkoseinämä usvassa (z 46),
// kuuset (z 27), rungot (z 15, 8, 3,6), hahmo (z 0), etualan mustat rungot ja kinokset.
// VALONLÄHDE (13b): vain otsalamppu (6F: sama lamppu kämmenissä). Lumi heijastaa vähän kylmää taivaan valoa (ympäristövalo).
//
// ANKKURITAULUKKO | näkyvä asia | ankkuri / cue | aikavakio
//   lamppu välähtää ja syttyy kämmenissä, kasvot valaistuvat     | torvisointu_dis               | välähdys 0,12 s, tasainen +0,55 s
//   ilme orvosta päätökseen                                      | torvisointu_dis + 1,0..2,8 s  | 1,8 s
//   lamppu otsalla, astuu metsään, keila osuu kuusiin            | viulut_hiipivat               | kävely 0,75 m/s
//   hidas sivuliuku                                              | K_kaanon                      | koko jakso
//   lumikasa putoaa takana (kaksi), vilkaisu olan yli            | K_tihenee                     | osuma cuessa ja +1,4 s; pää 0,8 s
//   keila nousee runkoa ylös, latvat pimeyteen                   | K_sellot                      | nousu 1,4 s, lasku ennen askellusta
//   askeleet, jäljet, lumi putoaa askeleen myöhässä ja lähempänä | askellus: S.ev.iskut          | yksi askel / isku
//   viimeinen mätkähdys aivan takana, jähmettyy                  | askellus_katko                | 0,2 s
//   karhunkallo keilassa, nyrkit nousevat, hiutale otsalle       | hakkaus                       | nyrkit 0,9 s; hiutale laskeutuu 2,5 s
//   nyrkit laskevat                                              | askellus_2                    | 1,2 s
//   oksan kuura välähtää, syvä nyökkäys silmät kiinni            | aksentti_A_026                | välähdys 0,6 s; nyökkäys 0,9 s
//   kulkee kallon ohi                                            | askellus_2 + 3 s              | lähtö 0,6 s
//   valorivi puiden raosta                                       | aksentti_A_027                | syttyy 0,2 s
//   pysähtyy, katsoo olan yli, mänty tumma                       | hakkaus_2                     | 0,9 s
//   huokaus, kääntyy eteenpäin                                   | hakkaus_liukuu                | huuru 2,2 s
import * as I from '../ilta.js';
import { lamppuKammenissa } from '../teot.js';
const { kuva, lin, ker, M, taivas, maaTaso, maailma, piste, kullervo, huuru, hengitys, lumisade, pollahdys, keila, jaljetPolku, ASENNOT, TOIMINNOT, kavely, sekoitaAsento, ILMEET, sekoita, rnd, hash1, aika, smooth, smoother, lerp, clamp, matka } = I;
const { lg, rg, al, sek, polku, lumipallo } = M, PI = Math.PI;

const MAA = { y0: 0, kaar: 0, kumpu: 0, zk: 0 };
const YO = { ymp: ker(lin('#4C6598'), 0.66), yla: ker(lin('#8FAAE4'), 0.40), sumuV: ker(lin('#1F3668'), 0.78), sumu: [0.034, 7], ala: ker(lin('#2F4880'), 0.66), keski: ker(lin('#182A5C'), 0.66), tyla: ker(lin('#080F2E'), 0.75), tahdet: 0.4 };
const LV = lin('#FFD49A');

// ------------------------------------------------------------------ MAALAUKSET
// lumioksa: riippuva kuusen oksa tyvestä (x0,y0) kärkeen; neulasripsu alas, lumi päällä
function oksa(c, R, x0, y0, L, s, paks, lumi = 1) {
  const ex = x0 + s * L, ey = y0 + L * (0.22 + 0.16 * R()), kx = x0 + s * L * 0.55, ky = y0 - L * 0.03;
  const P = (v) => { const a = (1 - v) ** 2, b = 2 * v * (1 - v), d = v * v; return [a * x0 + b * kx + d * ex, a * y0 + b * ky + d * ey]; };
  c.strokeStyle = '#2B2224'; c.lineCap = 'round'; c.lineWidth = paks; c.beginPath(); c.moveTo(x0, y0); c.quadraticCurveTo(kx, ky, ex, ey); c.stroke();
  for (let i = 0; i < 90; i++) { const v = 0.08 + 0.92 * R(), [px, py] = P(v), l = L * (0.09 + 0.12 * R()) * (1.15 - 0.55 * v), k = PI / 2 - s * (0.2 + 0.7 * R()) + (R() - 0.5) * 0.7; c.strokeStyle = R() < 0.55 ? '#14302F' : R() < 0.5 ? '#244A45' : '#1B3A3A'; c.lineWidth = Math.max(2, paks * 0.28); c.beginPath(); c.moveTo(px, py); c.lineTo(px + Math.cos(k) * l, py + Math.sin(k) * l); c.stroke(); }
  if (lumi) { const y1 = [], y2 = [], v0 = R() * 9; for (let i = 0; i <= 26; i++) { const v = 0.05 + 0.93 * i / 26, [px, py] = P(v), d = L * 0.075 * lumi * Math.sin(PI * Math.min(1, 0.08 + 0.9 * i / 26)) ** 0.6 * (0.72 + 0.34 * Math.sin(i * 1.25 + v0) + 0.22 * R()); y1.push([px, py - Math.max(1, d)]); y2.unshift([px, py + L * 0.012 * Math.sin(i * 2.1 + v0) + paks * 0.1]); } M.kaari(c, [...y1, ...y2]); c.fillStyle = lg(c, 0, y0 - L * 0.1, 0, ey, [[0, '#E8F0FF'], [1, '#A9BCE8']]); c.fill(); for (let i = 0; i < 22; i++) { const [px, py] = P(0.1 + 0.9 * R()); c.fillStyle = al('#DCE8FF', 0.8); c.beginPath(); c.arc(px + (R() - 0.5) * L * 0.03, py + L * 0.02 + L * 0.09 * R(), L * 0.004 + L * 0.006 * R(), 0, 2 * PI); c.fill(); } }
}
// lumi rungon juurella: epäsäännöllinen nietos, joka nousee runkoa vasten ja häipyy hankeen (ei kiekkoa)
function nietos(c, R, x, y, a, b) {
  const ps = [[x - a, y]]; for (let i = 1; i < 16; i++) { const u = i / 16 * 2 - 1; ps.push([x + u * a, y - b * Math.max(0.06, (1 - u * u) ** 1.6 * (0.8 + 0.45 * R()))]); } ps.push([x + a, y]);
  M.kaari(c, ps); c.fillStyle = lg(c, 0, y - b, 0, y, [[0, '#C4D2F0'], [0.55, 'rgba(150,170,214,0.85)'], [1, 'rgba(130,152,200,0)']]); c.fill();
}
// runkokuusi: paksu kaarnainen runko kuvan läpi ylös, kuivat tyngät alhaalla, lumiset oksat ylempänä, lumikaulus juuressa. Kuva 3,4 x 11 m
const PW = 3.4, PH = 11, pk = 200;
function runkokuusi(siemen) {
  return (c, w, h) => {
    const R = rnd(siemen * 31 + 2), m = w / PW, cx = w / 2, W = (0.15 + 0.07 * R()) * m, lev = (y) => W * (1 - 0.55 * y / PH) * (1 + 0.7 * Math.exp(-y * 7)), Y = (y) => h - y * m, kal = (R() - 0.5) * 0.25 * m, X = (y) => cx + kal * y / PH;
    const oksat = []; for (let y = 2.1 + 0.6 * R(); y < PH - 0.2; y += 0.22 + 0.3 * R()) oksat.push([y, R() < 0.5 ? -1 : 1, (0.45 + 0.9 * R()) * (1 - 0.3 * y / PH)]);
    for (const [y, s, L] of oksat.filter((_, i) => i % 2)) oksa(c, R, X(y), Y(y), L * m * 0.85, s, 0.035 * m);
    const va = [], oi = []; for (let i = 0; i <= 40; i++) { const y = PH * i / 40; va.push([X(y) - lev(y), Y(y)]); oi.unshift([X(y) + lev(y), Y(y)]); }
    polku(c, [...va, ...oi]); c.fillStyle = lg(c, cx - W, 0, cx + W, 0, [[0, '#8A7276'], [0.3, '#6A5358'], [0.7, '#45353F'], [1, '#2C2232']]); c.fill(); c.save(); c.clip();
    for (let i = 0; i < 700; i++) { const y = PH * R(), x = X(y) + (R() - 0.5) * 2 * lev(y); c.fillStyle = al(R() < 0.6 ? '#1E1620' : '#B49694', 0.30 + 0.25 * R()); c.beginPath(); c.ellipse(x, Y(y), m * 0.008 * (0.5 + R()), m * (0.025 + 0.05 * R()), 0.05, 0, 2 * PI); c.fill(); }
    for (let i = 0; i < 60; i++) { const y = PH * R() ** 1.4; c.fillStyle = al('#E4EEFF', 0.55 + 0.35 * R()); c.beginPath(); c.ellipse(X(y) - lev(y) * (0.86 + 0.14 * R()), Y(y), m * (0.012 + 0.025 * R()), m * (0.04 + 0.12 * R()), 0, 0, 2 * PI); c.fill(); }
    c.restore();
    for (let i = 0; i < 6; i++) { const y = 0.7 + 0.32 * i + 0.2 * R(), q = R() < 0.5 ? -1 : 1, L = (0.08 + 0.20 * R()) * m, x = X(y) + q * lev(y) * 0.85, ex = x + q * L, ey = Y(y) - L * (0.05 + 0.4 * R()) + L * 0.25; polku(c, [[x, Y(y) - 0.022 * m], [ex, ey], [x, Y(y) + 0.022 * m]]); c.fillStyle = '#2E2230'; c.fill(); c.strokeStyle = al('#B9CBF2', 0.75); c.lineWidth = 0.010 * m; c.beginPath(); c.moveTo(x + q * 0.02 * m, Y(y) - 0.022 * m); c.lineTo(x + q * L * 0.75, Y(y) - 0.022 * m + (ey - Y(y) + 0.022 * m) * 0.75); c.stroke(); }
    for (const [y, s, L] of oksat.filter((_, i) => !(i % 2))) oksa(c, R, X(y) + s * lev(y) * 0.6, Y(y), L * m, s, 0.045 * m);
    nietos(c, R, cx, h, lev(0) * 2.8, 0.13 * m);
  };
}
const RUNKO = [1, 2, 3, 4, 5, 6].map((s) => () => kuva('korpirunko' + s, PW * pk, PH * pk, runkokuusi(s)));
// kokonainen lumikuusi keskikauas
const KUUSI = [1, 2, 3, 4].map((s) => () => kuva('korpikuusi' + s, 700, 1500, (c, w, h) => M.kuusi(c, w, h, { siemen: s * 13, kapea: 0.40, lumi: 1.05, tumma: '#122A38', keski: '#1D3C4A', vaalea: '#356058' })));
// kaukainen runkoseinämä: toistuva kaistale 24 x 18 m
const seinama = () => kuva('korpiseina', 2048, 1536, (c, w, h) => {
  const R = rnd(77), m = w / 24;
  c.fillStyle = lg(c, 0, h * 0.35, 0, h, [[0, 'rgba(24,44,82,0)'], [0.35, 'rgba(24,44,82,0.85)'], [1, 'rgba(30,52,94,0.95)']]); c.fillRect(0, h * 0.35, w, h * 0.65);
  for (const [n, v, hh] of [[46, '#24406A', 13], [38, '#162C50', 16]]) for (let i = 0; i < n; i++) {
    const x = (i + R() * 0.9) * w / n, H = (hh * (0.55 + 0.5 * R())) * m, lv = H * (0.09 + 0.04 * R());
    for (const dx of [0, -w, w]) { const X = x + dx; c.fillStyle = v; c.fillRect(X - 0.06 * m, h - H * 0.8, 0.12 * m, H * 0.8); const ps = [[X, h - H]]; for (let k = 1; k <= 14; k++) { const u = k / 14; ps.push([X + lv * u * (1 + 0.2 * ((k * 7 + i) % 3)), h - H + H * 0.86 * u], [X + lv * u * 0.45, h - H + H * 0.86 * u + 2]); } for (let k = 14; k >= 1; k--) { const u = k / 14; ps.push([X - lv * u * 0.45, h - H + H * 0.86 * u + 2], [X - lv * u * (1 + 0.2 * ((k * 5 + i) % 3)), h - H + H * 0.86 * u]); } polku(c, ps); c.fill();
      c.strokeStyle = 'rgba(150,180,232,0.30)'; c.lineWidth = 3; for (let k = 2; k <= 13; k += 2) { const u = k / 14; c.beginPath(); c.moveTo(X - lv * u * 0.9, h - H + H * 0.86 * u - 3); c.lineTo(X - lv * u * 0.25, h - H + H * 0.86 * u - 12); c.stroke(); } }
  }
});
// etualan runko: lähes musta, kapea lumireuna
const etuRunko = (s) => kuva('korpietu' + s, 300, 2200, (c, w, h) => { const R = rnd(s + 40), ps = []; for (let i = 0; i <= 30; i++) ps.push([w * (0.30 + 0.02 * Math.sin(i * 1.3 + s)) - (i > 28 ? w * 0.07 : 0), h * i / 30]); for (let i = 30; i >= 0; i--) ps.push([w * (0.68 + 0.02 * Math.sin(i * 0.9)) + (i > 28 ? w * 0.08 : 0), h * i / 30]); polku(c, ps); c.fillStyle = '#10121F'; c.fill(); c.save(); c.clip(); for (let i = 0; i < 220; i++) { c.fillStyle = al(R() < 0.5 ? '#232A44' : '#05060C', 0.8); c.beginPath(); c.ellipse(w * (0.3 + 0.38 * R()), h * R(), w * 0.012, h * (0.008 + 0.016 * R()), 0, 0, 2 * PI); c.fill(); } for (let i = 0; i < 26; i++) { c.fillStyle = al('#B7C8EE', 0.55); c.beginPath(); c.ellipse(w * (0.30 + 0.03 * R()), h * R(), w * 0.028, h * (0.006 + 0.022 * R()), 0, 0, 2 * PI); c.fill(); } c.restore(); for (const [y, q] of [[0.30, -1], [0.57, 1]]) { c.strokeStyle = '#10121F'; c.lineWidth = w * 0.05; c.lineCap = 'round'; c.beginPath(); c.moveTo(w * (0.5 + q * 0.17), h * y); c.lineTo(w * (0.5 + q * 0.42), h * (y + 0.012)); c.stroke(); lumipallo(c, w * (0.5 + q * 0.3), h * (y - 0.003), w * 0.12, h * 0.005, q * 0.1); } nietos(c, R, w / 2, h, w * 0.49, h * 0.018); });
// puunoksa rungosta: tyvi vasemmassa reunassa (peilataan tarvittaessa)
const haara = (lumi) => kuva('korpihaara' + lumi, 700, 420, (c, w, h) => { const R = rnd(19); oksa(c, R, 6, h * 0.30, w * 0.90, 1, h * 0.06, lumi); oksa(c, R, w * 0.30, h * 0.30, w * 0.42, 1, h * 0.04, lumi); });
const kasa = () => kuva('korpimura', 300, 220, (c, w, h) => { const R = rnd(14); for (const [x, y, a, b] of [[0.50, 0.55, 0.30, 0.27], [0.33, 0.66, 0.20, 0.18], [0.68, 0.64, 0.22, 0.17], [0.55, 0.33, 0.15, 0.20]]) { const ps = []; for (let i = 0; i < 17; i++) { const k = 2 * PI * i / 17, q = 0.62 + 0.62 * R(); ps.push([w * (x + Math.cos(k) * a * q), h * (y + Math.sin(k) * b * q)]); } polku(c, ps); c.fillStyle = lg(c, 0, h * (y - b), 0, h * (y + b), [[0, '#F2F7FF'], [1, '#9AB0E0']]); c.fill(); } for (let i = 0; i < 46; i++) { c.fillStyle = al(R() < 0.6 ? '#EAF1FF' : '#B4C6EE', 0.9); c.beginPath(); c.arc(w * (0.06 + 0.88 * R()), h * (0.05 + 0.90 * R()), 1.5 + 6 * R() * R(), 0, 2 * PI); c.fill(); } });
// hanki: lumi ylhäältä, pehmeitä painanteita ja mättäitä
const hanki = (c, w, h) => { M.maa(c, w, h, { siemen: 41 }); const R = rnd(8); for (let i = 0; i < 700; i++) { const x = R() * w, y = R() * h, a = w * (0.003 + 0.008 * R()); c.fillStyle = al(i % 3 ? '#9FB0DA' : '#FFFFFF', 0.30); c.beginPath(); c.ellipse(x, y, a, a * 0.55, 0, 0, 2 * PI); c.fill(); } };

// ------------------------------------------------------------------ KALLOHONKA: mänty 1,8 x 5 m (260 px/m); tynkä kohdassa (TYNKA_X, TYNKA_Y) metreinä rungon keskeltä ja maasta
const manty = () => kuva('korpihonka', 468, 1300, (c, w, h) => {
  const R = rnd(5), m = 260, cx = w / 2, Y = (y) => h - y * m, lev = (y) => (0.19 - 0.011 * y + 0.14 * Math.exp(-y * 6)) * m, X = (y) => cx + 0.02 * m * Math.sin(y * 1.3);
  const va = [], oi = []; for (let i = 0; i <= 40; i++) { const y = 5.0 * i / 40; va.push([X(y) - lev(y), Y(y)]); oi.unshift([X(y) + lev(y), Y(y)]); }
  polku(c, [...va, ...oi]); c.fillStyle = lg(c, cx - 0.2 * m, 0, cx + 0.2 * m, 0, [[0, '#96705E'], [0.35, '#73493C'], [0.75, '#46303A'], [1, '#281C2C']]); c.fill(); c.save(); c.clip();
  for (let i = 0; i < 520; i++) { const y = 5 * R(), u = R() - 0.5, x = X(y) + u * 2 * lev(y), b = m * (0.05 + 0.13 * R()); c.strokeStyle = al('#241420', 0.45 + 0.3 * R()); c.lineCap = 'round'; c.lineWidth = m * (0.004 + 0.009 * R()) * (1 - Math.abs(u)); c.beginPath(); c.moveTo(x, Y(y)); c.quadraticCurveTo(x + (R() - 0.5) * m * 0.035, Y(y) - b / 2, x + (R() - 0.5) * m * 0.02, Y(y) - b); c.stroke(); c.strokeStyle = al('#D4A07C', 0.22); c.lineWidth = m * 0.006; c.beginPath(); c.moveTo(x - m * 0.012, Y(y)); c.lineTo(x - m * 0.012, Y(y) - b * 0.8); c.stroke(); }
  for (let i = 0; i < 24; i++) { const y = 4.4 * R() ** 1.3; c.fillStyle = al('#E6EEFF', 0.75); c.beginPath(); c.ellipse(X(y) - lev(y) * 0.94, Y(y), m * 0.016, m * (0.03 + 0.09 * R()), 0, 0, 2 * PI); c.fill(); }
  c.restore();
  oksa(c, R, X(3.2) + lev(3.2) * 0.6, Y(3.2), 0.65 * m, 1, 0.05 * m); oksa(c, R, X(3.9) - lev(3.9) * 0.6, Y(3.9), 0.6 * m, -1, 0.045 * m); oksa(c, R, X(4.4) + lev(4.4) * 0.5, Y(4.4), 0.5 * m, 1, 0.04 * m);
  nietos(c, R, cx, h, 0.60 * m, 0.15 * m);
});
// KARHUNKALLO sivulta (kuono vasemmalle), kuva 0,62 x 0,48 m (1000 px/0,62 m). Oksantynkä tulee rungolta oikealta, menee kallon takaa ja työntyy ulos silmäkuopasta.
// SILMA = silmäkuopan keskikohta kuvassa (osuus leveydestä ja korkeudesta)
const SILMA = [0.53, 0.40], KW = 0.66, KH = 0.51;
function kalloKuva(c, w, h) {
  const X = (v) => v * w / 1000, Y = (v) => v * h / 774, P = (ps) => ps.map(([a, b]) => [X(a), Y(b)]);
  const R = rnd(23), viiva = '#3A2A22';
  const tynka = (ps, lw, v) => { c.lineCap = 'round'; c.lineJoin = 'round'; c.strokeStyle = v; c.lineWidth = X(lw); c.beginPath(); ps.forEach(([a, b], i) => (i ? c.lineTo(X(a), Y(b)) : c.moveTo(X(a), Y(b)))); c.stroke(); };
  tynka([[1000, 300], [800, 292], [600, 288]], 54, '#33201E'); tynka([[1000, 284], [800, 276], [600, 274]], 16, '#7C5240');   // oksa takana: rungolta kallon taakse
  const bez = (s, l) => () => { c.beginPath(); c.moveTo(X(s[0]), Y(s[1])); for (const q of l) c.bezierCurveTo(X(q[0]), Y(q[1]), X(q[2]), Y(q[3]), X(q[4]), Y(q[5])); c.closePath(); };
  const taytto = (muoto, f, lw = 7) => { muoto(); c.fillStyle = f; c.fill(); c.strokeStyle = viiva; c.lineWidth = X(lw); c.lineJoin = 'round'; c.stroke(); };
  const rapaus = (muoto, n, x0, y0, x1, y1) => { c.save(); muoto(); c.clip(); for (let i = 0; i < n; i++) { c.fillStyle = al(['#6E5A3E', '#FFF6DE', '#8C7A52', '#5A4A3A'][i % 4], 0.10 + 0.16 * R()); c.beginPath(); c.ellipse(X(x0 + (x1 - x0) * R()), Y(y0 + (y1 - y0) * R()), X(3 + 18 * R() * R()), Y(2 + 8 * R()), R() * 3, 0, 2 * PI); c.fill(); } c.restore(); };
  const juova = (ps, lw, v = al(viiva, 0.65)) => { c.strokeStyle = v; c.lineWidth = X(lw); c.lineCap = 'round'; c.beginPath(); c.moveTo(X(ps[0]), Y(ps[1])); c.bezierCurveTo(X(ps[2]), Y(ps[3]), X(ps[4]), Y(ps[5]), X(ps[6]), Y(ps[7])); c.stroke(); };
  // alaleuka: paksu vaakaluu, takana korkea lehtimäinen lisäke ja kulmalisäke
  const leuka = bez([112, 548], [[150, 526, 220, 540, 300, 548], [420, 556, 520, 540, 600, 520], [640, 440, 680, 366, 746, 352], [800, 352, 786, 440, 806, 500], [850, 506, 872, 528, 858, 548], [826, 556, 812, 546, 796, 556], [770, 640, 660, 660, 540, 652], [400, 644, 300, 668, 200, 650], [130, 632, 106, 590, 112, 548]]);
  taytto(leuka, lg(c, 0, Y(420), 0, Y(665), [[0, '#D8C398'], [0.55, '#AE9268'], [1, '#6A5440']])); rapaus(leuka, 90, 120, 440, 840, 660);
  juova([200, 612, 360, 626, 520, 618, 690, 596], 7, al(viiva, 0.45)); juova([640, 560, 690, 520, 720, 430, 750, 400], 6, al(viiva, 0.45));
  for (const [a, b] of [[228, 596], [286, 604]]) { c.fillStyle = '#3A2A22'; c.beginPath(); c.ellipse(X(a), Y(b), X(10), Y(7), 0, 0, 2 * PI); c.fill(); }
  c.fillStyle = '#150E12'; polku(c, P([[150, 470], [610, 455], [650, 510], [560, 536], [180, 548]])); c.fill();   // hammasrakojen pimeys
  const hammas = (s, l) => taytto(bez(s, l), lg(c, 0, Y(440), 0, Y(610), [[0, '#EFE0B8'], [1, '#B49C6C']]), 5);
  // poskihampaat: leveät, nystyiset, takana; välissä aukko ennen kulmahampaita (diasteema)
  for (const [a, ww, hh] of [[380, 38, 30], [424, 52, 40], [482, 66, 44], [553, 58, 36]]) { hammas([a, 466], [[a + 2, 466 + hh * 0.7, a + ww * 0.2, 466 + hh, a + ww * 0.3, 466 + hh * 0.72], [a + ww * 0.42, 466 + hh * 0.5, a + ww * 0.5, 466 + hh * 0.55, a + ww * 0.62, 466 + hh * 0.95], [a + ww * 0.8, 466 + hh * 0.8, a + ww, 466 + hh * 0.5, a + ww, 462]]); hammas([a + 14, 548], [[a + 16, 548 - hh * 0.7, a + ww * 0.4 + 14, 548 - hh, a + ww * 0.55 + 14, 548 - hh * 0.55], [a + ww * 0.7 + 14, 548 - hh * 0.9, a + ww * 0.95 + 14, 548 - hh * 0.5, a + ww + 10, 546]]); }
  // yläkallo: karhun pitkä tukeva kuono, loiva otsa, aivokoppa, takana korkea harjanne
  const yla = bez([80, 370], [[84, 326, 116, 296, 170, 290], [260, 278, 330, 268, 390, 232], [450, 190, 520, 168, 600, 158], [720, 140, 830, 146, 910, 206], [950, 232, 978, 250, 970, 276], [930, 284, 920, 300, 914, 330], [906, 380, 880, 410, 830, 404], [780, 396, 730, 420, 680, 452], [590, 486, 470, 474, 330, 480], [240, 492, 150, 500, 108, 470], [82, 440, 78, 400, 80, 370]]);
  taytto(yla, lg(c, 0, Y(140), 0, Y(500), [[0, '#F1E3BE'], [0.4, '#D9C294'], [0.75, '#B0946A'], [1, '#7C6448']]), 8); rapaus(yla, 260, 80, 140, 970, 500);
  c.save(); yla(); c.clip(); c.fillStyle = 'rgba(70,48,34,0.36)'; polku(c, P([[610, 250], [730, 226], [850, 270], [840, 370], [720, 410], [650, 390]])); c.fill(); c.fillStyle = 'rgba(70,48,34,0.22)'; polku(c, P([[120, 430], [300, 420], [420, 440], [330, 482], [130, 486]])); c.fill(); c.restore();
  juova([600, 172, 720, 170, 850, 190, 950, 262], 6); juova([594, 184, 650, 220, 700, 240, 760, 232], 4, al(viiva, 0.5)); juova([160, 312, 250, 318, 330, 290, 400, 240], 4); juova([190, 300, 200, 360, 170, 400, 196, 452], 3); juova([120, 446, 260, 462, 420, 452, 560, 440], 4, al(viiva, 0.35)); juova([680, 168, 700, 196, 684, 216, 712, 246], 3); juova([712, 246, 740, 250, 748, 272, 770, 280], 2.5); juova([330, 276, 350, 320, 330, 350, 356, 380], 2.5, al(viiva, 0.45));
  // sierainaukko: iso, kuonon etupäässä
  taytto(bez([84, 366], [[92, 320, 130, 294, 182, 296], [190, 330, 164, 384, 116, 406], [90, 400, 82, 386, 84, 366]]), '#1C1114', 6); juova([100, 372, 130, 356, 150, 340, 172, 306], 6, '#8A7356');
  c.fillStyle = '#3A2A22'; for (const [a, b, r] of [[258, 406, 12], [300, 396, 8]]) { c.beginPath(); c.ellipse(X(a), Y(b), X(r), Y(r * 0.8), 0, 0, 2 * PI); c.fill(); }
  // silmäkuoppa: takaa osin avoin, kulmaharju ja otsalisäke päällä
  const silma = bez([436, 316], [[438, 262, 484, 226, 546, 228], [598, 232, 628, 262, 622, 300], [616, 348, 576, 392, 520, 392], [470, 390, 436, 362, 436, 316]]);
  taytto(silma, rg(c, X(538), Y(306), 0, X(115), [[0, '#030204'], [0.65, '#150D10'], [1, '#4C382A']]), 10);
  c.strokeStyle = '#EBDCB4'; c.lineWidth = X(20); c.lineCap = 'round'; c.beginPath(); c.moveTo(X(416), Y(316)); c.bezierCurveTo(X(428), Y(216), X(540), Y(182), X(642), Y(236)); c.stroke(); juova([410, 302, 436, 196, 548, 168, 654, 232], 5); juova([642, 236, 648, 260, 636, 272, 622, 268], 9, '#D9C294');
  // poskikaari: paksu luusilta silmäkuopan alta korvaan, alla rako
  c.fillStyle = 'rgba(30,18,16,0.55)'; polku(c, P([[500, 446], [640, 440], [760, 390], [820, 386], [700, 470], [580, 488]])); c.fill();
  const poski = bez([372, 408], [[450, 414, 540, 446, 628, 404], [700, 344, 780, 306, 878, 322], [894, 340, 880, 362, 854, 364], [780, 374, 736, 440, 652, 466], [560, 492, 450, 468, 372, 408]]);
  taytto(poski, lg(c, 0, Y(310), 0, Y(485), [[0, '#F4E8C6'], [0.55, '#CBB184'], [1, '#806848']]), 7); rapaus(poski, 40, 380, 320, 880, 480); juova([650, 434, 706, 390, 760, 348, 860, 340], 5, al(viiva, 0.45));
  c.fillStyle = '#1C1114'; c.beginPath(); c.ellipse(X(884), Y(292), X(15), Y(20), 0.3, 0, 2 * PI); c.fill();   // korvakäytävä
  // kulmahampaat: isot, käyrät; ylempi haljennut pituussuunnassa ja kärjestä lohjennut
  hammas([188, 468], [[180, 540, 190, 596, 222, 630], [228, 622, 222, 606, 244, 604], [262, 560, 270, 506, 262, 472]]);
  juova([224, 474, 236, 520, 212, 546, 226, 600], 6, '#2A1C16'); juova([214, 546, 232, 556, 236, 568, 250, 572], 3.5, '#2A1C16');
  hammas([160, 566], [[140, 516, 136, 470, 166, 430], [176, 470, 204, 512, 220, 560]]);
  // oksantynkä työntyy silmäkuopasta ulos: kallo riippuu siitä (tynkä kantaa kulmaharjun alta), katkaistu pää kohti katsojaa
  c.save(); silma(); c.clip(); tynka([[650, 300], [540, 286]], 70, 'rgba(0,0,0,0.6)'); c.restore();
  tynka([[610, 326], [520, 298], [430, 226], [396, 172]], 58, '#2E1D1A'); tynka([[600, 312], [524, 282], [442, 218], [408, 170]], 18, '#8A5C44'); for (let i = 0; i < 6; i++) tynka([[556 - 28 * i, 290 - 21 * i], [540 - 28 * i, 312 - 17 * i]], 5, '#1C100E');
  c.save(); c.translate(X(395), Y(168)); c.rotate(-0.55); c.fillStyle = '#D2B084'; c.strokeStyle = '#2E1D1A'; c.lineWidth = X(9); c.beginPath(); c.ellipse(0, 0, X(33), Y(17), 0, 0, 2 * PI); c.fill(); c.stroke(); c.lineWidth = X(3); c.strokeStyle = '#8A6840'; c.beginPath(); c.ellipse(0, 0, X(18), Y(9), 0, 0, 2 * PI); c.stroke(); c.restore();
  // sammal niskassa ja leuan kulmassa: tupsuja
  for (const [a, b, n, rx, ry] of [[890, 236, 130, 66, 34], [778, 596, 80, 44, 32], [556, 170, 40, 46, 12], [900, 330, 50, 22, 40]]) for (let i = 0; i < n; i++) { c.fillStyle = al(['#40592E', '#647C3A', '#2A4228', '#7E8E48'][i % 4], 0.92); const u = R() * 2 * PI, d = Math.sqrt(R()); c.beginPath(); c.ellipse(X(a + Math.cos(u) * d * rx), Y(b + Math.sin(u) * d * ry), X(4 + 7 * R()), Y(3 + 5 * R()), R() * 3, 0, 2 * PI); c.fill(); }
  // lumilakki: epätasainen kinos aivokopan päällä
  const lumi = bez([470, 186], [[492, 142, 534, 140, 570, 118], [622, 74, 682, 110, 722, 100], [790, 86, 840, 140, 882, 170], [926, 196, 930, 232, 894, 228], [870, 196, 846, 204, 820, 190], [790, 164, 744, 182, 712, 166], [660, 160, 634, 184, 592, 172], [550, 172, 512, 202, 470, 186]]);
  lumi(); c.fillStyle = lg(c, 0, Y(90), 0, Y(225), [[0, '#F6F9FF'], [0.55, '#D3E0FA'], [1, '#8EA2D0']]); c.fill();
}
const kallo = () => kuva('karhunkallo', 1000, 774, kalloKuva);
const hiutale = () => kuva('korpihiutale', 128, 128, (c, w) => { c.translate(w / 2, w / 2); c.strokeStyle = '#FFFFFF'; c.lineCap = 'round'; for (let i = 0; i < 6; i++) { c.rotate(PI / 3); c.lineWidth = 6; c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -54); c.stroke(); c.lineWidth = 4; for (const [r, l] of [[22, 16], [38, 12]]) { c.beginPath(); c.moveTo(0, -r); c.lineTo(l * 0.8, -r - l * 0.6); c.moveTo(0, -r); c.lineTo(-l * 0.8, -r - l * 0.6); c.stroke(); } } });
// pieni otsalamppu kämmenissä: panta roikkuu käsien alta (kuulaPiirto, käsien takana), runko ja linssi kämmenten päällä (oma taso)
const pantaKammenissa = (c, x, y, r) => { c.save(); c.translate(x, y + r * 0.7); c.lineCap = 'round'; const tie = () => { c.beginPath(); c.moveTo(-r * 0.9, -r * 0.55); c.bezierCurveTo(-r * 2.0, r * 2.0, r * 1.7, r * 2.6, r * 0.95, -r * 0.55); c.stroke(); }; c.strokeStyle = '#2A3458'; c.lineWidth = r * 0.52; tie(); c.strokeStyle = '#E07A34'; c.lineWidth = r * 0.12; tie(); c.restore(); };
const lamppuKuva = (v) => kuva('kamlamppu' + Math.round(v * 8), 300, 240, (c, w, h) => {
  // sama kotelo kuin hänen otsallaan (asu): pyöristetty laatikko, linssi yhdellä sivulla; kallistettu linssi ylös kohti kasvoja, panta lähtee molemmista korvakkeista
  c.translate(w * 0.5, h * 0.55); c.rotate(-0.75); const u = w / 300;
  c.fillStyle = '#2A3458'; for (const y of [-84, 62]) { c.beginPath(); c.roundRect(-58 * u, y * u, 52 * u, 22 * u, 8 * u); c.fill(); }
  c.fillStyle = lg(c, -80 * u, 0, 80 * u, 0, [[0, '#2C3554'], [1, '#67749C']]); c.beginPath(); c.roundRect(-70 * u, -66 * u, 118 * u, 132 * u, 30 * u); c.fill(); c.strokeStyle = '#141A2C'; c.lineWidth = 7; c.stroke();
  c.fillStyle = '#C4CDE2'; c.beginPath(); c.ellipse(50 * u, 0, 30 * u, 62 * u, 0, 0, 2 * PI); c.fill(); c.stroke();
  c.fillStyle = rg(c, 54 * u, 0, 0, 52 * u, [[0, sek('#8A96B8', '#FFFFF4', v)], [0.6, sek('#59648A', '#FFEBA8', v)], [1, sek('#39446A', '#F4B858', v)]]); c.beginPath(); c.ellipse(53 * u, 0, 21 * u, 48 * u, 0, 0, 2 * PI); c.fill();
  c.fillStyle = '#9AA6C8'; c.beginPath(); c.roundRect(-44 * u, -20 * u, 40 * u, 40 * u, 10 * u); c.fill();
});

// ------------------------------------------------------------------ METSÄ: rungot paikoista hash1(i); loputon x-suunnassa
// [z, väli, korkeus/koko, siemen, reuna (metsä alkaa tästä), sumu]
const KERR = [
  { z: 27, v: 1.35, s: 100, reuna: -40, kuusi: true },
  { z: 18, v: 1.9, s: 150, reuna: -5 },
  { z: 14, v: 2.6, s: 500, reuna: -3, nuori: true },
  { z: 11, v: 2.2, s: 200, reuna: -1 },
  { z: 8, v: 2.9, s: 300, reuna: 0.4 },
  { z: 6.4, v: 4.2, s: 600, reuna: 2.0, nuori: true },
  { z: 3.7, v: 3.4, s: 400, reuna: 1.9 },
];
function metsa(kam, o = {}) {
  const out = [];
  for (const L of KERR) {
    const puoli = 0.66 * (L.z - kam.z) + 3, i0 = Math.floor((kam.x - puoli) / L.v), i1 = Math.ceil((kam.x + puoli) / L.v);
    for (let i = i0; i <= i1; i++) {
      const h1 = hash1(i * 7 + L.s), h2 = hash1(i * 13 + L.s + 1), h3 = hash1(i * 29 + L.s + 2), x = (i + 0.85 * (h1 - 0.5)) * L.v, z = L.z + (h2 - 0.5) * L.z * 0.22;
      if (x < L.reuna) continue;
      if (o.aukko?.some((a) => Math.abs((x - a.x) / (0.66 * (z - a.z)) - a.u) < a.w)) continue;   // näköaukko kylän valoille: kiinteä maailmassa (ei riipu liikkuvasta kamerasta)
      if (o.vapaa && L.z < 9 && x > o.vapaa[0] && x < o.vapaa[1]) continue;
      if (L.nuori) { if (h3 > 0.8) continue; const H = 1.3 + 2.6 * h3; out.push({ l: 'kuva', kuva: KUUSI[Math.floor(h2 * 3.999)](), x, y: -0.05, z, w: H * 0.56, h: H, til: 0.5, jaa: L.z < 9, savy: [0.52, 0.60, 0.84] }); continue; }
      if (L.kuusi) { const H = 7 + 7 * h3; out.push({ l: 'kuva', kuva: KUUSI[Math.floor(h2 * 3.999)](), x, y: -0.1, z, w: H * 0.467, h: H, til: 0.5, sumuK: 1, omavalo: 0.02 }); }
      else { const k = 0.85 + 0.4 * h3; out.push({ l: 'kuva', kuva: RUNKO[Math.floor(hash1(i * 41 + L.s) * 5.999)](), x, y: -0.04, z, w: PW * k, h: PH * k, peili: h2 > 0.5, til: 0.55, sumuK: 1, jaa: L.z < 9 }); }
    }
  }
  const s0 = Math.floor((kam.x - 40) / 24);
  for (let i = s0; i < s0 + 5; i++) out.push({ l: 'kuva', kuva: seinama(), x: i * 24, y: -0.5, z: 46, w: 24.05, h: 18, sumuK: 0.5, omavalo: 0.35 });
  return out;
}
const etu = (l) => l.map(([x, z, s, w = 0.62]) => ({ l: 'kuva', kuva: etuRunko(s), x, y: -0.05, z, w, h: w * 7.33, til: 0.25, peili: s % 2 === 1, jaa: true }));

function korpiMaailma(t, kam, T = {}) {
  return maailma(YO, MAA, [
    taivas(YO, 60, -1, 34, { x: kam.x, w: 130 }),
    maaTaso('korpi', [-30, -12, 66, 50], 55, { px: 4096, piirto: hanki, verkko: [20, 30], sumuK: 0.9, timantti: 0.3, savy: [0.60, 0.66, 0.84] }),
    metsa(kam, T), T.lisat,
    lumisade(kam.x, -0.1, 1.5, 9, 7, 420, { koko: 0.016, vaj: 0.22, aika: t, alfa: 0.6 }),
  ], T.pisteet || []);
}

// ------------------------------------------------------------------ KULKU
const ASKEL = 0.53, XB = 40 * ASKEL, XSEIS = XB + 11 * ASKEL + 0.21, XS = XSEIS + 1.42, ZS = 0.62, YS = 1.55;
let B = null, BS = null;
const iskut = (S) => { if (BS !== S) { B = S.ev.iskut.filter((v) => v > aika('askellus') - 0.2 && v < aika('askellus_katko') + 0.01); BS = S; } return B; };
// x kohtauksessa 7A–7C: tasainen 0,8 m/s, sitten tasan yksi askel iskua kohti, lopuksi pysähdys jalka puolimatkassa
function kulkuX(S, t) {
  const b = iskut(S); if (t <= b[0]) return XB - 0.8 * (b[0] - t);
  for (let i = 0; i + 1 < b.length; i++) if (t < b[i + 1]) return XB + ASKEL * (i + (t - b[i]) / (b[i + 1] - b[i]));
  const n = b.length - 1, u = clamp((t - b[n]) / 0.36, 0, 1); return XB + ASKEL * n + 0.21 * (1 - (1 - u) * (1 - u));
}
const KV_ILME = sekoita(ILMEET.paatos, ILMEET.lepo, 0.35);
// hahmo metsässä: lamppu otsalla. Palauttaa tasot, keilan ja valot
function hahmo(tr, x, a, o = {}) {
  const taka = (a.kaanto ?? 0.62) < 0;
  const k = kullervo(o.nimi ?? 'korpi', tr, { x, y: -0.015, z: 0, asento: a, suunta: 1, lamppu: taka ? undefined : 1, kuura: 0.16, omavalo: o.omavalo ?? 0.27, paalle: taka ? taakseLamppu : undefined });
  if (taka) { const q = k.rig, P = [q.suu[0] + 0.66 * q.hu[0] - 0.16 * q.hf[0], q.suu[1] + 0.66 * q.hu[1] - 0.16 * q.hf[1]]; k.otsa = k.G(P); }
  return k;
}
// otsalamppu päässä, kun hän katsoo olan yli (kasvot peilautuvat, joten linssi on toisella puolella)
function taakseLamppu(c, HK, q) {
  const H = HK.kork / 7.5, f = [-q.hf[0], q.hf[1]], u = q.hu, at = (a, b) => [q.suuKuva[0] + (a * u[0] + b * f[0]) * H, q.suuKuva[1] - (a * u[1] + b * f[1]) * H], e = at(0.66, 0.16), t0 = at(0.60, -0.58), m = at(0.70, -0.20);
  c.save(); c.lineCap = 'round'; c.strokeStyle = '#20283C'; c.lineWidth = 0.085 * H; c.beginPath(); c.moveTo(...t0); c.quadraticCurveTo(...m, ...e); c.stroke(); c.translate(...e); c.rotate(Math.atan2(e[1] - m[1], e[0] - m[0])); c.fillStyle = '#39435E'; c.beginPath(); c.roundRect(-0.06 * H, -0.10 * H, 0.17 * H, 0.20 * H, 0.04 * H); c.fill(); c.fillStyle = '#FFF4CD'; c.beginPath(); c.ellipse(0.11 * H, 0, 0.045 * H, 0.085 * H, 0, 0, 2 * PI); c.fill(); c.restore();
}
// keila ja sen valot: suunta 1 oikealle, -1 vasemmalle; kulma ylös radiaaneina; z = syvyys, johon valo osuu
function valot(k, o = {}) {
  const kulma = o.kulma ?? -0.04, su = o.su ?? 1, v = o.k ?? 1, pit = o.pit ?? 6.5, a = su > 0 ? kulma : PI - kulma;
  const q = keila([k.otsa[0], k.otsa[1], k.otsa[2]], a, pit, 0.8 * v, { lev: 0.40 }), c = Math.cos(a), s = Math.sin(a), P = (d, z) => [k.otsa[0] + c * d, k.otsa[1] + s * d, z];
  const kajo = piste(k.otsa[0] + su * 0.34, k.otsa[1] - 0.04, -0.28, LV, 0.55 * v + 0.001, 0.34);
  const p1 = o.p1 || { p: P(pit * 0.40, o.z1 ?? 1.9), v: ker(LV, 2.9 * v), r: o.r1 ?? 1.7 };
  const p2 = o.p2 || { p: P(pit * 0.80, o.z2 ?? 5.6), v: ker(LV, 3.4 * v), r: o.r2 ?? 2.4 };
  // lumipöly keilassa
  return { tasot: q.tasot, pisteet: [kajo, p1, p2] };
}
const polly = (x, t, t0, siemen, r = 0.5, z = 0.25) => pollahdys(x, 0.03, z, t, t0, r, { siemen, n: 70, k: 0.5, kesto: 1.4, vari: [0.55, 0.64, 0.86] });
// lumikasa: putoaa oksalta (korkeus y0) ja osuu maahan hetkellä tosu
function pudotus(x, z, y0, t, tosu, siemen, koko = 1) {
  const kesto = Math.sqrt(2 * y0 / 9.0), d = t - (tosu - kesto), out = [];
  const osunut = t >= tosu, heil = d > 0 ? 0.10 * Math.exp(-d / 0.5) * Math.sin(Math.min(d, 3) * 9) + 0.07 * smooth(0, 0.25, d) : 0;
  if (d >= 0 && !osunut) for (let i = 0; i < 14; i++) { const q = d * hash1(siemen * 31 + i), yy = y0 - 4.5 * q * q - 0.1; out.push({ l: 'kehra', x: x + (hash1(siemen + i * 7) - 0.5) * 0.28 * koko, y: yy + 0.05, z: z - 0.015, r: 0.010 + 0.022 * hash1(i * 5 + siemen), v: [0.60, 0.70, 0.95, 0.75], pot: 0.8, lisa: 0 }); }
  if (d >= 0 && !osunut) out.push({ l: 'kuva', kuva: kasa(), x, y: y0 - 4.5 * d * d - 0.1, z: z - 0.01, w: 0.34 * koko, h: 0.23 * koko, omavalo: 0.35, kier: d * 0.8, kesk: [x, y0 - 4.5 * d * d] });
  if (osunut) out.push({ l: 'kuva', kuva: kasa(), x, y: -0.04, z, w: 0.52 * koko, h: 0.19 * koko, omavalo: 0.18, jaa: true }, polly(x, t, tosu, siemen, 0.45 * koko, z - 0.02));
  return { tasot: out, heil };
}
// oksa rungosta (tyvi xr) pudotuskohtaan xp
const haaraTaso = (xr, xp, y, z, heil, lumi = 1) => { const s = xp < xr ? -1 : 1, w = (Math.abs(xr - xp) + 0.18) / 0.9; return { l: 'kuva', kuva: haara(lumi), x: xr + s * w / 2, y: y - w * 0.6 * 0.70, z, w, h: w * 0.6, peili: s < 0, kier: s * (heil - 0.02), kesk: [xr, y], til: 0.4, omavalo: 0.08 }; };

// ------------------------------------------------------------------ 6F: lamppu syttyy kämmenissä
const o6F = (S, t, tr, o) => {
  const u = tr - o.t0, v = (u > 0.14 && u < 0.26 ? 0.8 : 0) + smoother(0.45, 0.75, u);
  const a0 = lamppuKammenissa(1), m = smoother(1.0, 2.8, u);
  const a = { ...a0, kuula: 1, kuulaPiirto: pantaKammenissa, kuulaNosto: 0.04 * smoother(1.6, 3.2, u), paa: a0.paa - 6 * m, kaula: a0.kaula - 3 * m };
  a.ilme = sekoita(sekoita(ILMEET.orpo, ILMEET.lepo, 0.25), ILMEET.paatos, m); a.ilme.katseY = lerp(0.55, 0.1, smoother(1.8, 3.0, u)); a.ilme.luomiAukko = lerp(a.ilme.luomiAukko ?? 0.6, 0.45, v * (1 - m * 0.6)); a.ilme.kaanto = 0.62;
  const k = kullervo('korpiF', tr, { x: 0, y: -0.015, z: 0, asento: a, suunta: 1, kuura: 0.16, omavalo: 0.20, iso: { k: 1.9, x: 0.1, y: 1.3 } });
  const lx = (k.E[0] + k.T[0]) / 2, ly = (k.E[1] + k.T[1]) / 2 + 0.07;
  const kam = { x: 0.26, y: 1.40, z: lerp(-2.25, -2.05, smooth(o.t0, o.t0 + 3.3, t)), f: 0.37, sy: -0.02, kohd: 2.2, aukko: 7 };
  const cone = keila([lx - 0.02, ly - 0.01, -0.02], 1.95, 0.75, 0.35 * v, { lev: 0.6 });
  const lisat = [k.tasot, { l: 'kuva', kuva: lamppuKuva(v), x: lx, y: ly - 0.085, z: -0.01, w: 0.14, h: 0.112, omavalo: 0.25 + 0.5 * v, til: 0.3 }, cone.tasot, v > 0.01 && { l: 'kehra', x: lx - 0.01, y: ly - 0.015, z: -0.08, r: 0.13, v: [...ker(LV, 0.22 * v), 0.22 * v], pot: 2.4, jarj: 9 }, v > 0.01 && { l: 'kehra', x: lx - 0.015, y: ly - 0.020, z: -0.09, r: 0.016, v: [2.2 * v, 1.9 * v, 1.3 * v, v], pot: 1.2, jarj: 9 },
    hengitys(k.suu, 1, t, { vali: 2.4, k: 0.75, koko: 0.7, alku: 0.9 })];
  return { maailma: korpiMaailma(t, kam, { lisat, pisteet: [v > 0.01 && piste(lx - 0.02, ly + 0.15, -0.30, LV, 1.35 * v, 0.36), v > 0.01 && piste(lx + 0.7, ly, 2.2, LV, 1.5 * v, 1.6)] }), kam };
};
// ------------------------------------------------------------------ 6G: lamppu otsalla, astuu metsään
const o6G = (S, t, tr, o) => {
  const X = (q) => -0.55 + 0.75 * Math.max(0, q - o.t0), x = X(t), a = kavely((X(tr) + 0.3) / I.KAVELY_M); a.ilme = sekoita(ILMEET.paatos, ILMEET.lepo, 0.2); a.s1 = (a.s1 || 0) + 3; a.s2 = (a.s2 || 0) + 3;
  const k = hahmo(tr, x, a, { nimi: 'korpiG' }), kam = { x: lerp(1.3, 1.75, smooth(o.t0, o.t0 + 2, t)), y: 1.55, z: -6.0, f: 0.37, sy: -0.03, kohd: 6.4, aukko: 5 };
  const val = valot(k, { kulma: -0.03, pit: 6.5, z1: 3.0, z2: 7.3 });
  return { maailma: korpiMaailma(t, kam, { pisteet: val.pisteet, lisat: [k.tasot, val.tasot, hengitys(k.suu, 1, t, { vali: 2.2, k: 0.8, alku: 0.3 }), jaljetKohtaan(X, o.t0 - 6, t, -0.55 + 0.3), etu([[-2.3, -1.6, 3], [5.6, -0.6, 6]])] }), kam };
};
// jäljet tasaisesti askelväleillä: jokainen ilmestyy, kun jalka on astunut siihen (x(t) kasvaa)
function jaljetKohtaan(X, t0, t, alku) {
  const out = [], x = X(t);
  for (let i = -14; i < 60; i++) { const xa = alku + i * ASKEL; if (xa > x) break; out.push(jalki(xa + 0.20, i)); }
  return out;
}
const jalki = (x, i) => jaljetPolku([[x - 0.01, 0.02], [x + 0.01, 0.02]], { alku: 0.01, lev: (i & 1 ? 1 : -1) * 0.11, w: 0.31, d: 0.17, alfa: 1, z: 54, vari: [0.10, 0.15, 0.38] });
const jaljetKulku = (x, x0 = XB - 24 * ASKEL) => { const out = []; for (let i = 0; x0 + i * ASKEL <= x + 1e-3; i++) out.push(jalki(x0 + i * ASKEL + 0.20, i)); return out; };

// ------------------------------------------------------------------ 7A: laaja sivuliuku
const o7A = (S, t, tr, o) => {
  const tk = aika('K_tihenee'), ts = aika('K_sellot'), tb = iskut(S)[0];
  const x = kulkuX(S, t), xr = kulkuX(S, tr);
  const katse = smoother(tk + 0.15, tk + 0.95, tr) * (1 - smoother(tk + 2.1, tk + 2.9, tr));
  const ylos = smoother(ts - 0.1, ts + 1.2, tr) * (1 - smoother(tb - 0.9, tb - 0.1, tr));
  const a = kavely(xr / I.KAVELY_M); a.s1 = (a.s1 || 0) + 7 + 4 * ylos; a.s2 = (a.s2 || 0) + 8 + 5 * ylos; a.paa = (a.paa || 0) - 22 * ylos - 5 * katse; a.kaula = (a.kaula || 0) - 8 * ylos;
  a.ilme = sekoita(sekoita(KV_ILME, ILMEET.ihmetys, 0.6 * katse), ILMEET.orpo, 0.5 * ylos); a.ilme.katseY = -0.7 * ylos; a.kaanto = lerp(0.62, -0.52, katse);
  const k = hahmo(tr, x, a);
  const val = valot(k, { kulma: -0.03 + 0.80 * ylos + 0.04 * Math.sin(t * 1.3), k: 1 - 0.85 * katse, pit: 6.5 + 1.5 * ylos, z1: 3.0, z2: 7.3 });
  const takaa = katse > 0.01 ? valot(k, { su: -1, k: 0.75 * katse, pit: 4.5 }) : null;
  const xk = kulkuX(S, t), kam = { x: xk + lerp(1.5, 1.0, smooth(o.t0, tb, t)), y: 1.65 + 0.5 * ylos, z: lerp(-7.6, -6.4, smooth(o.t0, tb, t)), f: 0.37, sy: -0.02 - 0.10 * ylos, kohd: lerp(7.8, 6.8, smooth(o.t0, tb, t)), aukko: 5 };
  // kaksi pudotusta takana, kumpikin omalta oksaltaan
  const p = [[kulkuX(S, tk) - 1.8, tk, 2.55, 3], [kulkuX(S, tk + 1.4) - 1.6, tk + 1.4, 2.25, 5]].map(([px, to, y0, s]) => { const d = pudotus(px, 0.55, y0, t, to, s, 2.0); const xr0 = px - 0.95; return [runkoTaso(xr0, 0.65, s), haaraTaso(xr0, px, y0 + 0.02, 0.6, d.heil), d.tasot]; });
  return { maailma: korpiMaailma(t, kam, { pisteet: takaa ? [val.pisteet[0], val.pisteet[1], takaa.pisteet[1]] : val.pisteet, lisat: [p, k.tasot, val.tasot, takaa && takaa.tasot, hengitys(k.suu, 1, t, { vali: 2.3, k: 0.8 }), jaljetKulku(x), etu([[8.6, -2.3, 2], [12.2, -2.0, 5], [18.7, -2.6, 4], [23.8, -2.0, 7]])] }), kam };
};
const runkoTaso = (x, z, s, k = 1) => ({ l: 'kuva', kuva: RUNKO[s % 6](), x, y: -0.04, z, w: PW * k * 0.8, h: PH * k * 0.8, til: 0.55, jaa: true });

// ------------------------------------------------------------------ 7B: askellus – lumi seuraa askeleen myöhässä
const o7B = (S, t, tr, o) => {
  const b = iskut(S), n = b.length - 1, x = kulkuX(S, t), xr = kulkuX(S, tr), tk = aika('askellus_katko');
  const jah = smoother(b[n] + 0.02, b[n] + 0.34, tr);
  const nP = b.filter((q) => q <= tr).length;
  // silmät sivulle jokaisen pudotuksen jälkeen, pää ei käänny
  const a = kavely(xr / I.KAVELY_M), pelko = smooth(1, 8, nP);
  a.s1 = (a.s1 || 0) + 5 + 6 * pelko - 8 * jah; a.s2 = (a.s2 || 0) + 6 + 7 * pelko - 9 * jah; a.olat = (a.olat || 0) + 0.5 * pelko; a.paa = (a.paa || 0) + 6 * pelko - 8 * jah;
  a.ilme = sekoita(sekoita(KV_ILME, ILMEET.orpo, pelko), ILMEET.ihmetys, jah); a.ilme.katseX = -0.8 * pelko * (1 - 0.3 * jah); a.ilme.luomiAukko = lerp(0.6, 0.95, jah);
  const k = hahmo(tr, x, a);
  const val = valot(k, { kulma: -0.07, pit: 5.5, z1: 2.4 });
  // pudotukset: i = 1..n, lumi osuu maahan iskulla b[i] (askelen i-1 kaiku), etäisyys hänestä kutistuu
  const putoukset = [], rungot = new Map();
  for (let i = 1; i <= n; i++) {
    const to = i < n ? b[i] : tk, u = (i - 1) / (n - 1), d = lerp(3.3, 0.48, u), px = (i < n ? XB + ASKEL * i : XSEIS) - d, y0 = 2.30 + 0.28 * hash1(i * 17);
    const p = pudotus(px, 0.42, y0, t, to, 10 + i, 0.85 + 0.35 * u);
    const solu = Math.round((px - 0.6) / 2.3), rx = solu * 2.3 + 0.6 + 0.7 * (hash1(solu * 5 + 3) - 0.5); rungot.set(solu, rx);
    const xr0 = Math.abs(rx - px) < 0.35 ? rx + (rx < px ? -0.0 : 0) : rx;
    putoukset.push(haaraTaso(xr0, px, y0 + 0.02, 0.5, p.heil), p.tasot);
  }
  const kam = { x: x - 1.7, y: 1.38, z: lerp(-4.5, -3.9, smooth(o.t0, tk, t)), f: 0.37, sy: -0.02, kohd: lerp(4.5, 3.9, smooth(o.t0, tk, t)), aukko: 5 };
  return { maailma: korpiMaailma(t, kam, { pisteet: val.pisteet, lisat: [[...rungot].map(([s, rx]) => runkoTaso(rx, 0.62, Math.abs(s * 3 + 1), 1)), putoukset, k.tasot, val.tasot, hengitys(k.suu, 1, Math.min(t, b[n] + 0.3), { vali: 1.6, k: 0.8, koko: 0.75 }), jaljetKulku(x)] }), kam };
};
// kallohonka: mänty ja kallo oksantyngässä; tynkä tulee rungosta vasemmalle ja ulos silmäkuopasta
const honka = (o = {}) => [
  { l: 'kuva', kuva: manty(), x: XS + 0.30, y: -0.03, z: ZS + 0.04, w: 1.8, h: 5.0, til: 0.55, jaa: true, savy: o.savy },
  { l: 'kuva', kuva: kallo(), x: XS + KW * (0.5 - SILMA[0]), y: YS - KH * (1 - SILMA[1]), z: ZS - 0.02, w: KW, h: KH, til: 0.35, omavalo: o.omavalo ?? 0.04, savy: o.savy },
];
// kallon yläpuolella oleva lumioksa ja sen kuura
const ylaOksa = (t, t26) => {
  const d = t - t26, v = d < 0 ? 0 : Math.min(1, d / 0.05) * Math.exp(-d / 0.3), out = [haaraTaso(XS + 0.22, XS - 0.30, 2.16, ZS - 0.03, 0.02 * v, 1)];
  if (v > 0.01) for (let i = 0; i < 26; i++) { const u = hash1(i * 3 + 1), x = XS + 0.18 - 0.55 * u, y = 2.16 - 0.14 * u * u + 0.05 * (hash1(i * 7) - 0.35) - 0.25 * d * d * hash1(i * 11), r = 0.012 + 0.030 * hash1(i * 5) ** 2; out.push({ l: 'kehra', x, y, z: ZS - 0.08, r: r * 2.2, v: [1.3 * v, 1.55 * v, 2.0 * v, 0.6 * v], pot: 2.6 }, { l: 'kehra', x, y, z: ZS - 0.09, r: r * 0.5, v: [2.4 * v, 2.6 * v, 3.0 * v, v], pot: 1.0 }); }
  return out;
};
// hiutale laskeutuu kallon otsalle (otsan piste kuvassa 0.30, 0.30)
const OTSA = [XS + KW * (0.5 - SILMA[0]) - KW / 2 + KW * 0.33, YS - KH * (1 - SILMA[1]) + KH * (1 - 0.315)];
const otsaHiutale = (t, t1) => { const u = clamp((t - (t1 - 2.4)) / 2.4, 0, 1); if (u <= 0) return []; const r = 0.024, x = OTSA[0] + 0.05 * Math.sin(u * 9) * (1 - u), y = OTSA[1] + 0.55 * (1 - u); return [{ l: 'kuva', kuva: hiutale(), x, y: y - r * (1 - 0.35 * smooth(0.85, 1, u)), z: ZS - 0.1, w: 2 * r, h: 2 * r * (1 - 0.3 * smooth(0.85, 1, u)), kier: (1 - u) * 3, kesk: [x, y], omavalo: 0.8 }, { l: 'kehra', x, y, z: ZS - 0.09, r: 0.05, v: [0.20, 0.24, 0.32, 0.3], pot: 2 }]; };
const seisonta = () => ({ ...ASENNOT.seisoo, istuinLaji: 'ei', s1: 7, s2: 8, jE: [0.75, 0.28, 0], jT: [-0.8, 0.28, 0] });
const kalloValo = (v) => ({ p: [XS - 0.12, YS + 0.05, ZS - 0.55], v: ker(LV, 1.25 * v), r: 0.75 });

// nyrkit: lähinyrkki nousee rinnan eteen, kaukokäsi puristuu nyrkkiin vartalon vierellä (ei ojennettua kättä)
const nyrkit = () => TOIMINNOT.nyrkit(1, { kasi: 'E', korkeus: 0.95, pohja: { ...seisonta(), kT: 1 } });
// ------------------------------------------------------------------ 7C: hakkaus – kallo keilassa
const o7C = (S, t, tr, o) => {
  const u = tr - o.t0, ph = XSEIS / I.KAVELY_M, m = smoother(0.0, 0.55, u), ny = smoother(0.35, 1.35, u);
  const pohja = sekoitaAsento(kavely(ph), seisonta(), m);
  const a = sekoitaAsento(pohja, nyrkit(), ny);
  a.paa = (a.paa || 0) - 2; a.ilme = sekoita(ILMEET.ihmetys, ILMEET.uhma, ny * 0.55); a.ilme.luomiAukko = 1; a.ilme.katseY = 0; a.ilme.katseX = 0;
  const k = hahmo(tr, XSEIS, a);
  const val = valot(k, { kulma: 0, pit: 4.2, z1: 1.6, r1: 1.2, p2: kalloValo(1) });
  val.pisteet[1] = { p: [XS + 0.9, 1.7, 1.6], v: ker(LV, 1.7), r: 1.5 };
  const s = smoother(o.t0 + 0.3, o.t0 + 3.9, t), kam = { x: lerp(XSEIS + 0.80, XSEIS + 0.74, s), y: lerp(1.42, 1.53, s), z: lerp(-2.75, -2.15, s), f: 0.37, sy: 0.0, kohd: lerp(2.9, 2.3, s), aukko: 6 };
  return { maailma: korpiMaailma(t, kam, { vapaa: [XS - 0.8, XS + 1.4], pisteet: val.pisteet, lisat: [honka(), ylaOksa(t, S.cue('aksentti_A_026').aika), otsaHiutale(t, o.t0 + 2.55), k.tasot, val.tasot, hengitys(k.suu, 1, Math.min(t, o.t0 + 2.6), { vali: 1.1, kesto: 1.2, k: 0.9, koko: 0.6, alku: o.t0 }), jaljetKulku(XSEIS)] }), kam };
};
// ------------------------------------------------------------------ 7D: askellus_2 – kunnioitus ja ohi
let M7 = null; const kulku7 = (S) => { const t0 = aika('askellus_2'); return (M7 ||= matka([[t0 + 2.55, 0], [t0 + 3.15, 1.12], [aika('hakkaus_2') - 0.35, 1.12], [aika('hakkaus_2') + 0.35, 0]], XSEIS)); };
const kavelija = (S, tr) => {
  const m = kulku7(S), x = m.x(tr), w = smooth(0.02, 0.6, m.v(tr));
  return { x, a: sekoitaAsento(seisonta(), kavely((XSEIS + (x - XSEIS)) / I.KAVELY_M), w), w };
};
const o7D = (S, t, tr, o) => {
  const t26 = S.cue('aksentti_A_026').aika, t0 = o.t0, m = kulku7(S);
  const alas = smoother(t0 + 0.1, t0 + 1.25, tr), nyok = smoother(t26 - 0.05, t26 + 0.75, tr) * (1 - smoother(t26 + 1.35, t26 + 2.15, tr));
  const kv = kavelija(S, tr);
  let a = sekoitaAsento(nyrkit(), seisonta(), alas);
  if (tr > t0 + 2.5) a = kv.a;
  a = { ...a, paa: (a.paa || 0) + 24 * nyok, kaula: (a.kaula || 0) + 14 * nyok, s1: (a.s1 || 0) + 7 * nyok, s2: (a.s2 || 0) + 9 * nyok };
  a.ilme = sekoita(sekoita(sekoita(ILMEET.uhma, ILMEET.ihmetys, alas), ILMEET.lepo, smoother(t26 - 0.2, t26 + 0.5, tr)), ILMEET.paatos, smoother(t26 + 1.5, t26 + 2.6, tr));
  a.ilme.luomiAukko = lerp(a.ilme.luomiAukko ?? 0.65, 0, smoother(t26 + 0.1, t26 + 0.45, tr) * (1 - smoother(t26 + 1.25, t26 + 1.6, tr)));
  const k = hahmo(tr, m.x(t), a);
  const val = valot(k, { kulma: -0.06 - 0.25 * nyok, pit: 4.2 }); val.pisteet = [val.pisteet[0], { p: [XS + 0.9, 1.7, 1.6], v: ker(LV, 1.5), r: 1.5 }, kalloValo(1 - 0.5 * smooth(m.x(t), m.x(t) + 1, XS) * 0)];
  const s = smoother(t0 + 3.0, t0 + 6.6, t);
  const kam = { x: lerp(XS - 0.34, Math.max(XS - 0.34, m.x(t) - 1.05), s), y: lerp(1.56, 1.45, s), z: lerp(-2.0, -3.3, s) - 0.05 * smooth(t0, t0 + 3, t), f: 0.37, sy: 0, kohd: lerp(2.15, 3.3, s), aukko: 6 };
  return { maailma: korpiMaailma(t, kam, { vapaa: [XS - 0.8, XS + 1.4], pisteet: val.pisteet, lisat: [honka(), ylaOksa(t, t26), otsaHiutale(t, aika('hakkaus') + 2.55), k.tasot, val.tasot, hengitys(k.suu, 1, t, { vali: 2.3, k: 0.8, koko: 0.65, alku: t0 + 0.6 }), jaljetKulku(m.x(t))] }), kam };
};
// valorivi kaukana puiden raossa: kylän tiivis, lähes vaakasuora ikkunarivi (11 pientä pistettä, ei pareja, jotteivät näytä silmiltä) ja matala kajo
const valorivi = (x, y, z, k) => (k < 0.01 ? [] : [{ l: 'kehra', x, y: y + 0.1, z: z + 0.1, r: 3.0, ry: 0.8, v: [...ker(lin('#FFB86A'), 0.30 * k), 0.30 * k], pot: 2.6 }, ...[0.06, 0.12, 0.09, 0.22, 0.10, 0.34, 0.14, 0.11, 0.20, 0.08, 0.05].map((b, i) => ({ l: 'kehra', x: x + (i - 5) * 0.30 + 0.06 * Math.sin(i * 2.7), y: y + b, z, r: 0.13 + 0.05 * (i % 3 === 0), v: [3.0 * k, 2.2 * k, 1.1 * k, k], pot: 1.0 }))]);
// ------------------------------------------------------------------ 7E: valot puiden raosta; hakkaus_2: katsoo taakse
const o7E = (S, t, tr, o) => {
  const m = kulku7(S), th = aika('hakkaus_2'), tl = aika('hakkaus_liukuu'), x = m.x(t), kv = kavelija(S, tr);
  const taakse = smoother(th + 0.05, th + 1.15, tr) * (1 - smoother(tl + 2.0, tl + 2.9, tr));
  const huok = smoother(tl - 0.1, tl + 0.5, tr) * (1 - smoother(tl + 0.7, tl + 1.8, tr));
  const oik = smoother(o.t0 + 0.05, o.t0 + 0.6, tr) * (1 - smooth(th, th + 0.5, tr));
  const a = { ...kv.a }; a.paa = (a.paa || 0) - 4 * oik + 9 * huok - 2 * taakse; a.olat = (a.olat || 0) + 0.4 * huok - 0.1; a.s1 = (a.s1 || 0) + 3 * huok; a.s2 = (a.s2 || 0) + 5 * huok;
  a.ilme = sekoita(sekoita(sekoita(ILMEET.paatos, ILMEET.ihmetys, oik * 0.7), ILMEET.orpo, smoother(th + 0.4, th + 1.4, tr)), ILMEET.paatos, smoother(tl + 2.2, tl + 3.2, tr) * 0.75);
  a.kaanto = lerp(0.62, -0.52, taakse);
  const k = hahmo(tr, x, a);
  // lamppu seuraa päätä: eteen osoittava keila sammuu kuvasta, kun pää kääntyy, ja taakse osoittava syttyy (kääntyy syvyyden kautta)
  const eteen = 1 - smooth(0.0, 0.55, taakse), ta = smooth(0.45, 1.0, taakse);
  const vE = eteen > 0.01 && valot(k, { kulma: -0.05, pit: 6.0, k: eteen, z1: 2.8, z2: 7.0 }), vT = ta > 0.01 && valot(k, { su: -1, kulma: -0.34, pit: 2.9, k: 0.9 * ta, p1: { p: [x - 1.3, 0.35, -0.45], v: ker(LV, 1.3 * ta), r: 0.9 }, p2: { p: [x - 2.4, 0.3, -0.4], v: ker(LV, 0.5 * ta), r: 0.8 } });
  const valoE = vE ? vE.pisteet : [], valoT = vT ? vT.pisteet : [], pisteet = vE && !vT ? valoE : vT && !vE ? valoT : [piste(k.otsa[0], k.otsa[1], -0.4, LV, 0.5 * (eteen + ta) + 0.05, 0.4)];
  const kaant = 4 * taakse * (1 - taakse);
  const s = smoother(o.t0, th + 1.3, t), kam = { x: m.x(t) + lerp(0.9, -1.45, s), y: 1.5, z: lerp(-4.2, -4.6, s), f: 0.37, sy: -0.03, kohd: lerp(4.2, 4.6, s), aukko: 4 };
  const d = tr - o.t0, lk = smooth(0, 0.18, d) * (1 - 0.35 * smooth(0.4, 0.7, d) + 0.35 * smooth(0.8, 1.0, d));
  const A = { x: m.x(o.t0) + 0.9, z: -4.2 }, B = { x: m.x(th + 1.3) - 1.45, z: -4.6 }, LZ = 38, LX = A.x + 0.74 * 0.66 * (LZ - A.z), LY = 1.55;
  const aukko = [A, B].map((c) => ({ ...c, u: (LX - c.x) / (0.66 * (LZ - c.z)), w: 0.085 }));
  return { maailma: korpiMaailma(t, kam, { aukko, vapaa: [XS - 0.8, XS + 1.4], pisteet, lisat: [honka({ savy: [0.42, 0.46, 0.62], omavalo: 0 }), haaraTaso(XS + 0.22, XS - 0.30, 2.16, ZS - 0.03, 0, 1), otsaHiutale(t, aika('hakkaus') + 2.55), valorivi(LX, LY, LZ, lk), k.tasot, vE && vE.tasot, vT && vT.tasot, kaant > 0.05 && { l: 'kehra', x: k.otsa[0], y: k.otsa[1], z: -0.06, r: 0.22 * kaant + 0.05, v: [1.2 * kaant, 1.0 * kaant, 0.7 * kaant, 0.8 * kaant], pot: 2.2, jarj: 9 }, hengitys(k.suu, 1, Math.min(t, tl - 0.2), { vali: 1.9, k: 0.7, koko: 0.65, alku: o.t0 }), huuru(k.suu, taakse > 0.5 ? -1 : 1, 1.2 * smooth(tl, tl + 0.3, t) * (1 - smooth(tl + 1.4, tl + 2.4, t)), { pit: 1.0 + 0.8 * smooth(tl, tl + 1.8, t) }), jaljetKulku(x)] }), kam };
};

export const otokset = [
  { id: '6F', alku: 'torvisointu_dis', f: o6F }, { id: '6G', alku: 'viulut_hiipivat', f: o6G }, { id: '7A', alku: 'K_kaanon', f: o7A },
  { id: '7B', alku: 'askellus', f: o7B }, { id: '7C', alku: 'hakkaus', f: o7C }, { id: '7D', alku: 'askellus_2', f: o7D },
  { id: '7E', alku: ['hakkaus_2', -0.55], f: o7E },
];
