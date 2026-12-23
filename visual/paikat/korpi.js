// paikat/korpi.js – KORPI: kohtaukset 6 (F, G) ja 7 (Kallohonka). Sakea kuusikorpi talviyössä; kuusi syvyyttä: taivas, runkoseinämä usvassa (z 46),
// kuuset (z 27), rungot (z 15, 8, 3,6), hahmo (z 0), etualan mustat rungot ja kinokset.
// VALONLÄHDE (13b): vain otsalamppu (6F: sama lamppu kämmenissä). Lumi heijastaa vähän kylmää taivaan valoa (ympäristövalo).
//
// ANKKURITAULUKKO | näkyvä asia | ankkuri / cue | aikavakio
//   lämmittää lamppua kämmenten välissä, puhaltaa, syttyy        | torvisointu_dis               | puhallus 0..1,7 s, syttyy +1,75 s
//   vetää lampun otsalle, kädet alas                             | torvisointu_dis + 2,0..3,3 s  | 0,6 s
//   ilme orvosta päätökseen                                      | torvisointu_dis + 1,0..2,8 s  | 1,8 s
//   lamppu otsalla, astuu metsään, keila osuu kuusiin            | viulut_hiipivat               | kävely 0,75 m/s
//   hidas sivuliuku                                              | K_kaanon                      | koko jakso
//   lumikasa putoaa takana (kaksi), vilkaisu olan yli            | K_tihenee                     | osuma cuessa ja +1,4 s; pää 0,8 s
//   keila nousee runkoa ylös, latvat pimeyteen                   | K_sellot                      | nousu 1,4 s, lasku ennen askellusta
//   askeleet, jäljet, lumi putoaa askeleen myöhässä ja lähempänä | askellus: S.ev.iskut          | yksi askel / isku
//   viimeinen mätkähdys aivan takana, jähmettyy                  | askellus_katko                | 0,2 s
//   karhunkallo keilassa, nyrkit nousevat, hiutale; lähikuva +1,7 | hakkaus                       | nyrkit 0,9 s; hiutale +1,4 s
//   nyrkit laskevat                                              | askellus_2                    | 1,2 s
//   oksan kuura välähtää, syvä nyökkäys silmät kiinni            | aksentti_A_026                | välähdys 0,6 s; nyökkäys 0,9 s
//   kulkee kallon ohi                                            | askellus_2 + 3 s              | lähtö 0,6 s
//   valorivi puiden raosta                                       | aksentti_A_027                | syttyy 0,2 s
//   pysähtyy, katsoo olan yli, mänty tumma                       | hakkaus_2                     | 0,9 s
//   huokaus, hartiat laskevat, kääntyy eteenpäin (7G)            | hakkaus_liukuu (+1,0 s)       | hartiat 0,8 s
import * as I from '../ilta.js';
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
const kasa = (j = 0) => kuva('korpimura' + j, 300, 220, (c, w, h) => { const R = rnd(14 + 9 * j); for (const [x, y, a, b] of [[0.50, 0.55, 0.30, 0.27], [0.33, 0.66, 0.20, 0.18], [0.68, 0.64, 0.22, 0.17], [0.55, 0.33, 0.15, 0.20]]) { const ps = []; for (let i = 0; i < 17; i++) { const k = 2 * PI * i / 17, q = 0.62 + 0.62 * R(); ps.push([w * (x + Math.cos(k) * a * q), h * (y + Math.sin(k) * b * q)]); } polku(c, ps); c.fillStyle = lg(c, 0, h * (y - b), 0, h * (y + b), [[0, '#F2F7FF'], [1, '#9AB0E0']]); c.fill(); } for (let i = 0; i < 46; i++) { c.fillStyle = al(R() < 0.6 ? '#EAF1FF' : '#B4C6EE', 0.9); c.beginPath(); c.arc(w * (0.06 + 0.88 * R()), h * (0.05 + 0.90 * R()), 1.5 + 6 * R() * R(), 0, 2 * PI); c.fill(); } });
// hanki: lumi ylhäältä, pehmeitä painanteita ja mättäitä
const hanki = (c, w, h) => M.maa(c, w, h, { siemen: 41 });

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
// KARHUNKALLO sivulta (kuono vasemmalle): lyhyt tylppä kuono, jyrkkä otsa, pyöreä aivokoppa. Kuva 0,52 x 0,40 m; lepää oksantyngän päällä.
const KW = 0.52, KH = 0.40, KY = 1.36;   // KY: alaleuan alapinta = tyngän yläpinta
function kalloKuva(c, w, h) {
  const X = (v) => v * w / 1000, Y = (v) => v * h / 774, R = rnd(23), viiva = '#3A2A22';
  const bez = (s, l) => () => { c.beginPath(); c.moveTo(X(s[0]), Y(s[1])); for (const q of l) c.bezierCurveTo(X(q[0]), Y(q[1]), X(q[2]), Y(q[3]), X(q[4]), Y(q[5])); c.closePath(); };
  const taytto = (muoto, f, lw = 9) => { muoto(); c.fillStyle = f; c.fill(); c.strokeStyle = viiva; c.lineWidth = X(lw); c.lineJoin = 'round'; c.stroke(); };
  const juova = (ps, lw, v = al(viiva, 0.6)) => { c.strokeStyle = v; c.lineWidth = X(lw); c.lineCap = 'round'; c.beginPath(); c.moveTo(X(ps[0]), Y(ps[1])); c.bezierCurveTo(X(ps[2]), Y(ps[3]), X(ps[4]), Y(ps[5]), X(ps[6]), Y(ps[7])); c.stroke(); };
  const rapaus = (muoto, n) => { c.save(); muoto(); c.clip(); for (let i = 0; i < n; i++) { c.fillStyle = al(['#6E5A3E', '#FFF6DE', '#8C7A52', '#5A4A3A'][i % 4], 0.10 + 0.14 * R()); c.beginPath(); c.ellipse(X(1000 * R()), Y(774 * R()), X(4 + 18 * R() * R()), Y(3 + 9 * R()), R() * 3, 0, 2 * PI); c.fill(); } c.restore(); };
  const leuka = bez([150, 620], [[250, 590, 420, 610, 600, 590], [660, 520, 700, 470, 760, 480], [830, 500, 800, 580, 850, 610], [850, 660, 800, 650, 770, 690], [640, 750, 420, 740, 250, 744], [160, 730, 130, 670, 150, 620]]);
  taytto(leuka, lg(c, 0, Y(480), 0, Y(750), [[0, '#D8C398'], [0.6, '#AE9268'], [1, '#6A5440']])); rapaus(leuka, 90);
  c.fillStyle = '#150E12'; c.beginPath(); c.moveTo(X(165), Y(520)); c.lineTo(X(600), Y(520)); c.lineTo(X(580), Y(606)); c.lineTo(X(190), Y(626)); c.fill();
  const hammas = (a, b, c2, d, e, f) => taytto(() => { c.beginPath(); c.moveTo(X(a), Y(b)); c.quadraticCurveTo(X(c2), Y(d), X(e), Y(f)); c.quadraticCurveTo(X(e + 8), Y(d), X(a + 56), Y(b)); c.closePath(); }, '#E6D5AA', 6);
  for (const a of [330, 400, 470]) { hammas(a, 522, a + 6, 570, a + 28, 578); hammas(a + 34, 604, a + 40, 566, a + 60, 554); }
  const yla = bez([96, 430], [[100, 360, 160, 330, 260, 330], [330, 325, 360, 290, 380, 230], [420, 110, 560, 66, 690, 80], [860, 100, 960, 210, 946, 340], [938, 440, 870, 500, 780, 500], [700, 510, 660, 540, 560, 540], [420, 540, 260, 545, 140, 535], [94, 520, 86, 470, 96, 430]]);
  taytto(yla, lg(c, 0, Y(80), 0, Y(545), [[0, '#F1E3BE'], [0.45, '#D9C294'], [0.78, '#B0946A'], [1, '#7C6448']]), 10); rapaus(yla, 220);
  juova([420, 180, 560, 130, 760, 150, 900, 280], 6); juova([270, 345, 330, 350, 390, 320, 420, 270], 5); juova([300, 345, 300, 420, 260, 470, 280, 520], 4, al(viiva, 0.4)); juova([700, 90, 720, 140, 700, 170, 740, 220], 4);
  taytto(bez([100, 420], [[112, 372, 160, 356, 196, 366], [206, 396, 180, 440, 130, 452], [104, 450, 96, 438, 100, 420]]), '#1C1114', 7);
  taytto(bez([390, 340], [[392, 270, 440, 240, 500, 244], [570, 250, 600, 300, 590, 350], [576, 420, 520, 440, 468, 434], [412, 424, 388, 390, 390, 340]]), rg(c, X(490), Y(345), 0, X(115), [[0, '#030204'], [0.65, '#150D10'], [1, '#4C382A']]), 12);
  c.strokeStyle = '#EBDCB4'; c.lineWidth = X(24); c.lineCap = 'round'; c.beginPath(); c.moveTo(X(378), Y(330)); c.bezierCurveTo(X(392), Y(216), X(540), Y(196), X(612), Y(280)); c.stroke();
  const poski = bez([420, 462], [[520, 470, 600, 450, 660, 400], [720, 360, 800, 350, 880, 372], [880, 410, 830, 412, 780, 420], [720, 490, 640, 530, 540, 524], [480, 524, 430, 500, 420, 462]]);
  taytto(poski, lg(c, 0, Y(360), 0, Y(530), [[0, '#F4E8C6'], [0.55, '#CBB184'], [1, '#806848']]), 7);
  c.fillStyle = '#1C1114'; c.beginPath(); c.ellipse(X(850), Y(340), X(20), Y(24), 0.3, 0, 2 * PI); c.fill();
  // kulmahampaat: isot ja käyrät, ylempi haljennut
  taytto(bez([180, 515], [[176, 580, 184, 630, 220, 672], [240, 630, 252, 570, 250, 520]]), '#EADBB2', 7); juova([212, 522, 220, 560, 200, 590, 222, 650], 6, '#2A1C16');
  taytto(bez([252, 626], [[244, 570, 250, 530, 280, 490], [310, 530, 316, 580, 316, 626]]), '#DCC89C', 7);
  for (const [a, b, n, rx, ry] of [[860, 220, 90, 56, 40], [790, 690, 60, 46, 30], [900, 420, 40, 26, 40]]) for (let i = 0; i < n; i++) { c.fillStyle = al(['#40592E', '#647C3A', '#2A4228', '#7E8E48'][i % 4], 0.92); const u = R() * 2 * PI, d = Math.sqrt(R()); c.beginPath(); c.ellipse(X(a + Math.cos(u) * d * rx), Y(b + Math.sin(u) * d * ry), X(4 + 7 * R()), Y(3 + 6 * R()), R() * 3, 0, 2 * PI); c.fill(); }
  const lumi = bez([440, 132], [[470, 70, 540, 80, 580, 40], [640, 4, 710, 40, 750, 36], [830, 40, 890, 110, 900, 180], [890, 214, 850, 180, 810, 176], [760, 120, 710, 134, 660, 112], [600, 104, 560, 130, 520, 130], [490, 140, 460, 150, 440, 132]]);
  lumi(); c.fillStyle = lg(c, 0, Y(30), 0, Y(200), [[0, '#F6F9FF'], [0.55, '#D3E0FA'], [1, '#8EA2D0']]); c.fill();
}
const kallo = () => kuva('karhunkallo', 1000, 774, kalloKuva);
// katkennut oksantynkä rungosta vasemmalle: kallo lepää sen päällä. Kuva 0,70 x 0,20 m, puun yläpinta 0,06 m kuvan yläreunan alla
const tynka = () => kuva('kallotynka', 700, 200, (c) => {
  c.beginPath(); c.moveTo(700, 52); c.bezierCurveTo(520, 66, 250, 56, 36, 62); c.lineTo(30, 116); c.bezierCurveTo(250, 126, 500, 134, 700, 180); c.closePath(); c.fillStyle = lg(c, 0, 55, 0, 160, [[0, '#8A5C44'], [0.5, '#53342C'], [1, '#2A1A1C']]); c.fill();
  c.strokeStyle = al('#1C100E', 0.7); c.lineWidth = 4; for (let i = 0; i < 9; i++) { c.beginPath(); c.moveTo(60 + i * 68, 80 + (i % 3) * 12); c.lineTo(108 + i * 68, 86 + (i % 3) * 12); c.stroke(); }
  c.fillStyle = '#D2B084'; c.strokeStyle = '#2E1D1A'; c.lineWidth = 6; c.beginPath(); c.ellipse(34, 89, 16, 28, 0, 0, 2 * PI); c.fill(); c.stroke();
  c.fillStyle = '#D8E4FB'; c.beginPath(); c.moveTo(38, 62); c.bezierCurveTo(52, 40, 90, 44, 118, 61); c.closePath(); c.fill();
});
const hiutale = () => kuva('korpihiutale', 128, 128, (c, w) => { c.translate(w / 2, w / 2); c.strokeStyle = '#FFFFFF'; c.lineCap = 'round'; for (let i = 0; i < 6; i++) { c.rotate(PI / 3); c.lineWidth = 6; c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -54); c.stroke(); c.lineWidth = 4; for (const [r, l] of [[22, 16], [38, 12]]) { c.beginPath(); c.moveTo(0, -r); c.lineTo(l * 0.8, -r - l * 0.6); c.moveTo(0, -r); c.lineTo(-l * 0.8, -r - l * 0.6); c.stroke(); } } });
// pieni otsalamppu kämmenissä: panta roikkuu käsien alta
const pantaKuva = () => kuva('kampanta', 200, 200, (c) => { c.lineCap = 'round'; c.strokeStyle = '#20283C'; c.lineWidth = 17; c.beginPath(); c.moveTo(62, 14); c.bezierCurveTo(6, 190, 190, 205, 138, 14); c.stroke(); });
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
const ASKEL = 0.53, XB = 40 * ASKEL, XSEIS = XB + 11 * ASKEL + 0.21, XS = XSEIS + 1.42, ZS = 0.62;
let B = null, BS = null;
const iskut = (S) => { if (BS !== S) { B = S.ev.iskut.filter((v) => v > aika('askellus') - 0.2 && v < aika('askellus_katko') + 0.01); BS = S; } return B; };
// x kohtauksessa 7A–7C: tasainen 0,8 m/s, sitten tasan yksi askel iskua kohti, lopuksi pysähdys jalka puolimatkassa
function kulkuX(S, t) {
  const b = iskut(S); if (t <= b[0]) return XB - 0.8 * (b[0] - t);
  for (let i = 0; i + 1 < b.length; i++) if (t < b[i + 1]) return XB + ASKEL * (i + (t - b[i]) / (b[i + 1] - b[i]));
  const n = b.length - 1, u = clamp((t - b[n]) / 0.36, 0, 1); return XB + ASKEL * n + 0.21 * (1 - (1 - u) * (1 - u));
}
// kävelyn kädet: selvä vastaliike ja kädet erillään (lähikäsi hieman takana, kaukokäsi edessä)
const kadet = (a) => ({ ...a, vE: [a.vE[0] * 1.15 - 7, a.vE[1], a.vE[2]], vT: [a.vT[0] * 1.15 + 8, a.vT[1], a.vT[2]] });
const kav = (v) => kadet(kavely(v));
const KV_ILME = sekoita(ILMEET.paatos, ILMEET.lepo, 0.35);
// hahmo metsässä: lamppu otsalla. Palauttaa rigin tasot ja otsan paikan
const TAAKSE = 0.08;   // pään kääntö olan yli: enintään n. 70° vartalosta (vartalo sivuttain); katse hoitaa loput
function hahmo(tr, x, a, o = {}) {
  return kullervo(o.nimi ?? 'korpi', tr, { x, y: -0.015, z: 0, asento: a, suunta: 1, lamppu: 1, kuura: 0.16, omavalo: o.omavalo ?? 0.27 });
}
// keila ja sen valot: otsalampusta alaviistoon, päättyy hankeen valoläikkään. kulma radiaaneina (+ ylös: ei läikkää)
function valot(k, o = {}) {
  const kulma = o.kulma ?? -0.40, su = o.su ?? 1, v = o.k ?? 1, a = su > 0 ? kulma : PI - kulma;
  const jyrk = Math.max(0.24, -kulma), D = Math.max(0.4, k.otsa[1]) / Math.tan(jyrk), s = smooth(-0.24, 0.20, kulma), pit = lerp(D / Math.cos(jyrk), o.pit ?? 6.5, s), maa = v * (1 - s);
  const q = keila([k.otsa[0], k.otsa[1], k.otsa[2]], a, pit * 1.08, 0.8 * v, { lev: 0.30 });
  const kajo = piste(k.otsa[0] + su * 0.34, k.otsa[1] - 0.04, -0.28, LV, 0.55 * v + 0.001, 0.34), xl = k.otsa[0] + su * D * 0.95;
  const p1 = maa > 0.02 && { p: [xl, 0.45, k.otsa[2] - 0.15], v: ker(LV, 1.5 * maa), r: 1.0 };
  const p2 = s > 0.3 && { p: [k.otsa[0] + su * pit * 0.6 * Math.cos(kulma), k.otsa[1] + pit * 0.6 * Math.sin(kulma), 1.2], v: ker(LV, 2.4 * v * s), r: 1.8 };
  return { tasot: [q.tasot, maa > 0.02 && I.valolaikka(xl, k.otsa[2], 2.2, 1.2, 53.5, LV, 0.42 * maa)], pisteet: [kajo, p1, p2] };
}
// keila kalloon: suunnattu kallon keskelle (kuvassa sama kohta perspektiivistä riippumatta), valoläiskä luussa. Ohi kulkiessa tavallinen keila
function kalloon(k, kam, painu = 0, tar = [0, 0]) {
  const z = k.otsa[2] - 0.02, m = (z - kam.z) / (ZS - 0.02 - kam.z), tx = kam.x + (KXC - kam.x) * m + tar[0], ty = kam.y + (KY + KH * 0.55 - kam.y) * m + tar[1], dx = tx - k.otsa[0], v = smooth(0.15, 0.55, dx);
  if (v <= 0.01) return valot(k, { kulma: -0.40 - 0.2 * painu });
  const kulma = lerp(-0.40 - 0.2 * painu, Math.atan2(ty - k.otsa[1] - 0.12 * painu, dx), v), L = lerp(2.2, Math.hypot(dx, ty - k.otsa[1]), v);
  const q = keila([k.otsa[0], k.otsa[1], k.otsa[2]], kulma, L * 1.3, 0.85, { lev: 0.36 });
  return { tasot: [q.tasot, { l: 'kehra', x: KXC + 1.6 * tar[0], y: KY + KH * 0.55 + 1.6 * tar[1], z: ZS - 0.05, r: 0.34, v: [...ker(LV, 0.30 * v), 0.30 * v], pot: 2.0 }], pisteet: [piste(k.otsa[0] + 0.34, k.otsa[1] - 0.04, -0.28, LV, 0.55, 0.34), kalloValo(v)] };
}
const polly = (x, t, t0, siemen, r = 0.5, z = 0.25) => pollahdys(x, 0.03, z, t, t0, r, { siemen, n: 70, k: 0.5, kesto: 1.4, vari: [0.55, 0.64, 0.86] });
// lumi irtoaa oksalta irtonaisena pölynä (hiukkaset hajaantuvat pudotessaan) ja jää maahan kasaksi hetkellä tosu
function pudotus(x, z, y0, t, tosu, siemen, koko = 1) {
  const kesto = Math.sqrt(2 * y0 / 9.0), d = t - (tosu - kesto), out = [];
  const osunut = t >= tosu, heil = d > 0 ? 0.10 * Math.exp(-d / 0.5) * Math.sin(Math.min(d, 3) * 9) + 0.07 * smooth(0, 0.25, d) : 0;
  const H = (i, j) => hash1(siemen * 53 + i * j + 1);
  if (d >= 0) for (let i = 0; i < 64; i++) {
    const q = d - 0.20 * H(i, 7) * H(i, 7); if (q <= 0) continue;
    const yy = y0 - 4.5 * q * q * (0.75 + 0.3 * H(i, 11)) - 0.02, xx = x + (H(i, 3) - 0.5) * koko * (0.20 + 0.45 * q); if (yy < 0.03) continue;
    const iso = i < 9;
    out.push({ l: 'kehra', x: xx, y: yy, z: z - 0.015, r: (iso ? 0.05 + 0.05 * H(i, 13) : 0.008 + 0.022 * H(i, 5) ** 2) * koko, v: [0.62, 0.72, 0.95, iso ? 0.34 : 0.85], pot: iso ? 1.8 : 0.8, lisa: 0 });
  }
  if (osunut) out.push({ l: 'kuva', kuva: kasa(siemen % 3), x, y: -0.04, z, w: 0.52 * koko * (0.8 + 0.6 * H(1, 17)), h: 0.19 * koko * (0.7 + 0.6 * H(1, 19)), peili: H(1, 23) > 0.5, omavalo: 0.18, jaa: true }, polly(x, t, tosu, siemen, 0.45 * koko, z - 0.02));
  return { tasot: out, heil };
}
// oksa rungosta (tyvi xr) pudotuskohtaan xp
const haaraTaso = (xr, xp, y, z, heil, lumi = 1) => { const s = xp < xr ? -1 : 1, w = (Math.abs(xr - xp) + 0.18) / 0.9; return { l: 'kuva', kuva: haara(lumi), x: xr + s * w / 2, y: y - w * 0.6 * 0.70, z, w, h: w * 0.6, peili: s < 0, kier: s * (heil - 0.02), kesk: [xr, y], til: 0.4, omavalo: 0.08 }; };

// ------------------------------------------------------------------ 6F: lamppu syttyy kämmenissä
const o6F = (S, t, tr, o) => {
  const u = tr - o.t0, v = (u > 1.55 && u < 1.66 ? 0.8 : 0) + smoother(1.75, 1.95, u);
  const nosto = smoother(2.0, 2.6, u), alas = smoother(2.7, 3.3, u), paalla = u >= 2.6, m = smoother(1.7, 2.8, u);
  const suulle = TOIMINNOT.kadetSuulle(1, { puhallus: true, lammitys: true, dbg: { u: -0.85, f: 0.42, yht: 40 } }), otsalle = TOIMINNOT.kasiSilmille(1, { pohja: seisonta(), dbg: { u: 0.3, f: 0.2 } });
  const a = sekoitaAsento(sekoitaAsento(suulle, otsalle, nosto), seisonta(), alas);
  a.paa = (a.paa || 0) + 3 * Math.sin(u * 7.5) * (1 - smoother(1.4, 1.9, u));   // puhaltaessa pää painuu käsiin
  a.ilme = sekoita(sekoita(ILMEET.orpo, ILMEET.lepo, 0.25), ILMEET.paatos, m); a.ilme.katseY = lerp(0.55, 0.05, m); a.ilme.kaanto = 0.62;
  const k = kullervo('korpiF', tr, { x: 0, y: -0.015, z: 0, asento: a, suunta: 1, lamppu: paalla ? 1 : undefined, kuura: 0.16, omavalo: 0.20, iso: { k: 1.5, x: 0.1, y: 1.12 } });
  const kam = { x: 0.26, y: 1.40, z: lerp(-2.35, -2.15, smooth(o.t0, o.t0 + 3.3, t)), f: 0.37, sy: -0.02, kohd: 2.3, aukko: 7 };
  // lamppu on kämmenten välissä, sitten lähikäden mukana otsalle
  const w = smooth(0, 0.5, nosto), q = smooth(0.75, 1, nosto);
  const lx = lerp(lerp((k.E[0] + k.T[0]) / 2, k.E[0], w), k.otsa[0], q), ly = lerp(lerp((k.E[1] + k.T[1]) / 2 + 0.03, k.E[1] + 0.02, w), k.otsa[1], q);
  const val = paalla ? valot(k) : { tasot: [], pisteet: [] };
  const cone = keila([lx - 0.02, ly - 0.01, -0.02], 1.95, 0.6, paalla ? 0 : 0.35 * v, { lev: 0.6 });
  const lisat = [k.tasot, !paalla && [{ l: 'kuva', kuva: pantaKuva(), x: lx, y: ly - 0.14, z: -0.008, w: 0.12, h: 0.12, omavalo: 0.2, alfa: 1 - q }, { l: 'kuva', kuva: lamppuKuva(v), x: lx, y: ly - 0.056, z: -0.01, w: 0.14, h: 0.112, omavalo: 0.25 + 0.5 * v, til: 0.3 }], cone.tasot, val.tasot,
    !paalla && v > 0.01 && { l: 'kehra', x: lx - 0.01, y: ly, z: -0.08, r: 0.13, v: [...ker(LV, 0.22 * v), 0.22 * v], pot: 2.4, jarj: 9 },
    u < 1.7 ? hengitys(k.suu, 1, t, { vali: 0.75, kesto: 0.8, k: 2.2, koko: 0.8, alku: o.t0 + 0.15 }) : hengitys(k.suu, 1, t, { vali: 2.4, k: 0.75, koko: 0.6, alku: o.t0 + 2.5 })];
  return { maailma: korpiMaailma(t, kam, { lisat, pisteet: paalla ? val.pisteet : [v > 0.01 && piste(lx - 0.02, ly + 0.12, -0.30, LV, 1.35 * v, 0.36), v > 0.01 && piste(lx + 0.7, ly, 2.2, LV, 1.2 * v, 1.6)] }), kam };
};
// ------------------------------------------------------------------ 6G: lamppu otsalla, astuu metsään
const o6G = (S, t, tr, o) => {
  const x = -0.55, kv = smoother(o.t0 + 0.05, o.t0 + 1.5, tr), siir = smoother(o.t0 + 0.2, o.t0 + 1.8, t);
  const a = seisonta(); a.paa = lerp(16, -3, kv); a.kaula = (a.kaula || 0) + lerp(8, 0, kv); a.s1 += 2 * kv; a.s2 += 3 * kv; a.lx = (a.lx || 0) + 0.12 * smoother(o.t0 + 0.9, o.t0 + 2, tr);   // paino siirtyy kohti kuusia
  a.ilme = sekoita(ILMEET.paatos, ILMEET.lepo, 0.2); a.kaanto = lerp(0.95, 0.5, kv);
  const k = hahmo(tr, x, a, { nimi: 'korpiG' }), kam = { x: lerp(1.3, 1.75, smooth(o.t0, o.t0 + 2, t)), y: 1.55, z: -6.0, f: 0.37, sy: -0.03, kohd: 6.4, aukko: 5 };
  const kulma = lerp(-0.62, -0.04, siir), val = valot(k, { kulma, pit: 7 });
  return { maailma: korpiMaailma(t, kam, { pisteet: val.pisteet, lisat: [k.tasot, val.tasot, keilaPoly(k.otsa, kulma, t, smooth(o.t0 + 0.2, o.t0 + 1.2, t)), hengitys(k.suu, 1, t, { vali: 2.2, k: 0.8, alku: 0.3 }), jaljetKohtaan(() => x, o.t0, t, x - 6 * ASKEL), etu([[-2.3, -1.6, 3], [5.6, -0.6, 6]])] }), kam };
};
// hieno lumipöly keilassa: pieniä kimaltavia hiukkasia, jotka vajoavat hitaasti
const keilaPoly = (otsa, kulma, t, k) => (k < 0.01 ? [] : Array.from({ length: 150 }, (_, i) => { const d = 0.5 + 4.6 * hash1(i * 3 + 11), v = (hash1(i * 5 + 2) + 0.035 * t * (0.5 + hash1(i * 7))) % 1, sivu = (0.5 - v) * 0.30 * d, vilk = 0.25 + 0.75 * Math.sin(t * (2.5 + 2 * hash1(i * 13)) + i * 2.3) ** 2, al_ = k * vilk * (1 - d / 6);
  return { l: 'kehra', x: otsa[0] + Math.cos(kulma) * d - Math.sin(kulma) * sivu + 0.03 * Math.sin(t * 1.7 + i), y: otsa[1] + Math.sin(kulma) * d + Math.cos(kulma) * sivu, z: otsa[2] - 0.06, r: 0.010 + 0.014 * hash1(i * 17) ** 2, v: [1.9 * al_, 1.7 * al_, 1.35 * al_, al_], pot: 1.0, jarj: 8 }; }));
// jäljet tasaisesti askelväleillä: jokainen ilmestyy, kun jalka on astunut siihen (x(t) kasvaa)
function jaljetKohtaan(X, t0, t, alku) {
  const out = [], x = X(t);
  for (let i = -14; i < 60; i++) { const xa = alku + i * ASKEL; if (xa > x) break; out.push(jalki(xa + 0.20, i)); }
  return out;
}
const jalki = (x0, i) => { const x = x0 + 0.07 * (hash1(i * 19 + 40) - 0.5); return jaljetPolku([[x - 0.01, 0.02], [x + 0.01, 0.02]], { alku: 0.01, lev: (i & 1 ? 1 : -1) * (0.09 + 0.05 * hash1(i * 7 + 90)), w: 0.28 + 0.07 * hash1(i * 3 + 70), d: 0.17, alfa: 1, z: 54, vari: [0.10, 0.15, 0.38] }); };
const jaljetKulku = (x, x0 = XB - 24 * ASKEL) => { const out = []; for (let i = 0; x0 + i * ASKEL <= x + 1e-3; i++) out.push(jalki(x0 + i * ASKEL + 0.20, i)); return out; };

// ------------------------------------------------------------------ 7A: laaja sivuliuku
const o7A = (S, t, tr, o) => {
  const tk = aika('K_tihenee'), ts = aika('K_sellot'), tb = iskut(S)[0];
  const alku = (q) => kulkuX(S, q) + 0.32 * (1 - clamp((q - o.t0) / 0.8, 0, 1)) ** 2;   // ensimmäinen askel lähtee paikaltaan
  const x = alku(t), xr = alku(tr);
  const katse = smoother(tk + 0.15, tk + 0.95, tr) * (1 - smoother(tk + 2.1, tk + 2.9, tr));
  const ylos = smoother(ts - 0.1, ts + 1.2, tr) * (1 - smoother(tb - 0.9, tb - 0.1, tr));
  const a = sekoitaAsento(seisonta(), kav(xr / I.KAVELY_M), smooth(o.t0, o.t0 + 0.7, tr)); a.s1 = (a.s1 || 0) + 7 + 4 * ylos; a.s2 = (a.s2 || 0) + 8 + 5 * ylos; a.paa = (a.paa || 0) - 22 * ylos - 5 * katse; a.kaula = (a.kaula || 0) - 8 * ylos;
  a.ilme = sekoita(sekoita(KV_ILME, ILMEET.ihmetys, 0.6 * katse), ILMEET.orpo, 0.5 * ylos); a.ilme.katseY = -0.7 * ylos; a.kaanto = lerp(0.62, TAAKSE, katse); a.ilme.katseX = lerp(a.ilme.katseX ?? 0, -0.9, katse);
  const k = hahmo(tr, x, a);
  const val = valot(k, { kulma: -0.24 + 1.02 * ylos + 0.02 * Math.sin(t * 1.3), k: 1 - 0.55 * katse, pit: 8 });
  const xk = x, kam = { x: xk + lerp(1.5, 1.0, smooth(o.t0, tb, t)), y: 1.65 + 0.5 * ylos, z: lerp(-7.6, -6.4, smooth(o.t0, tb, t)), f: 0.37, sy: -0.02 - 0.10 * ylos, kohd: lerp(7.8, 6.8, smooth(o.t0, tb, t)), aukko: 5 };
  // kaksi pudotusta takana, kumpikin omalta oksaltaan
  const p = [[kulkuX(S, tk) - 1.8, tk, 2.55, 3], [kulkuX(S, tk + 1.4) - 1.6, tk + 1.4, 2.25, 5]].map(([px, to, y0, s]) => { const d = pudotus(px, 0.55, y0, t, to, s, 2.0); const xr0 = px - 0.95; return [runkoTaso(xr0, 0.65, s), haaraTaso(xr0, px, y0 + 0.02, 0.6, d.heil), d.tasot]; });
  // viisi runkoa: keila osuu (tv), ja hetkeä myöhemmin samalta rungolta varisee lumipölyä
  const valaistut = [0, 1, 2, 3, 4].map((i) => { const tv = o.t0 + 0.8 + 2.45 * i, rx = kulkuX(S, tv) + 3.0, d = rx - x, g = (1 - smooth(2.7, 3.5, d)) * smooth(0.3, 1.6, d) * (1 - ylos), z = 2.2;
    return [{ ...runkoTaso(rx, z, i + 1, 1.05), jaa: false, omavalo: 0.04 + 0.50 * g, savy: [1, 1 - 0.12 * g, 1 - 0.32 * g] }, g > 0.01 && { l: 'kehra', x: rx, y: 1.15, z: z - 0.05, r: 0.55, ry: 1.3, v: [...ker(LV, 0.34 * g), 0.34 * g], pot: 2.2 }, varisee(rx, z - 0.12, t, tv + 0.9, i + 2)]; });
  return { maailma: korpiMaailma(t, kam, { pisteet: val.pisteet, lisat: [valaistut, p, k.tasot, val.tasot, hengitys(k.suu, 1, t, { vali: 2.0, k: 1.2, koko: 1.3 }), jaljetKulku(x), etu([[8.6, -2.3, 2], [12.2, -2.0, 5], [18.7, -2.6, 4], [23.8, -2.0, 7]])] }), kam };
};
// rungolta variseva hieno lumipöly: alkaa oksista, putoaa viiruina ja haihtuu
const varisee = (x, z, t, t0, s) => { const out = []; for (let i = 0; i < 130; i++) { const H = (j) => hash1(s * 97 + i * j + j), d = t - t0 - 0.7 * H(7); if (d < 0 || d > 1.8) continue; const y = 3.0 - 0.9 * H(3) - 0.55 * d - 0.55 * d * d; if (y < 0.05) continue; const a = 0.85 * Math.min(1, d / 0.1) * (1 - d / 1.8), iso = i < 14;
  out.push({ l: 'kehra', x: x + (H(5) - 0.5) * (0.7 + 0.5 * d), y, z, r: iso ? 0.20 : 0.026 + 0.032 * H(11), ry: iso ? 0.30 : 0.085, v: [1.20 * a, 1.32 * a, 1.60 * a, (iso ? 0.50 : 1) * a], pot: iso ? 1.8 : 1.0, lisa: 0 }); } return out; };
const runkoTaso = (x, z, s, k = 1) => ({ l: 'kuva', kuva: RUNKO[s % 6](), x, y: -0.04, z, w: PW * k * 0.8, h: PH * k * 0.8, til: 0.55, jaa: true });

// ------------------------------------------------------------------ 7B: askellus – lumi seuraa askeleen myöhässä
const o7B = (S, t, tr, o) => {
  const b = iskut(S), n = b.length - 1, x = kulkuX(S, t), xr = kulkuX(S, tr), tk = aika('askellus_katko');
  const jah = smoother(b[n] + 0.02, b[n] + 0.34, tr);
  const nP = b.filter((q) => q <= tr).length;
  // silmät sivulle jokaisen pudotuksen jälkeen, pää ei käänny
  const a = kav(xr / I.KAVELY_M), pelko = smooth(1, 8, nP);
  a.s1 = (a.s1 || 0) + 5 + 6 * pelko - 8 * jah; a.s2 = (a.s2 || 0) + 6 + 7 * pelko - 9 * jah; a.olat = (a.olat || 0) + 0.5 * pelko; a.vE = [a.vE[0] - 14 * pelko, a.vE[1], a.vE[2]]; a.vT = [a.vT[0] + 8 * pelko, a.vT[1], a.vT[2]]; a.paa = (a.paa || 0) + 6 * pelko - 8 * jah;
  a.ilme = sekoita(sekoita(KV_ILME, ILMEET.orpo, pelko), ILMEET.ihmetys, jah); a.ilme.katseX = -0.8 * pelko * (1 - 0.3 * jah); a.ilme.luomiAukko = lerp(0.6, 0.95, jah);
  const k = hahmo(tr, x, a);
  const val = valot(k);
  // pudotukset: i = 1..n, lumi osuu maahan iskulla b[i] (askelen i-1 kaiku), etäisyys hänestä kutistuu
  const putoukset = [], rungot = new Map();
  for (let i = 1; i <= n; i++) {
    const to = i < n ? b[i] : tk, u = (i - 1) / (n - 1), d = lerp(3.3, 0.48, u), px = (i < n ? XB + ASKEL * i : XSEIS) - d, y0 = 2.30 + 0.28 * hash1(i * 17);
    const p = pudotus(px + (hash1(i * 31) - 0.5) * 0.3, 0.25 + 0.45 * hash1(i * 23), y0, t, to, 10 + i, i === n ? 1.6 : 0.6 + 0.8 * hash1(i * 37));
    const solu = Math.round((px - 0.6) / 2.3), rx = solu * 2.3 + 0.6 + 0.7 * (hash1(solu * 5 + 3) - 0.5); rungot.set(solu, rx);
    const xr0 = Math.abs(rx - px) < 0.35 ? rx + (rx < px ? -0.0 : 0) : rx;
    putoukset.push(haaraTaso(xr0, px, y0 + 0.02, 0.5, p.heil), p.tasot);
  }
  const kam = { x: x - 1.7, y: 1.38, z: lerp(-4.5, -3.9, smooth(o.t0, tk, t)), f: 0.37, sy: -0.02, kohd: lerp(4.5, 3.9, smooth(o.t0, tk, t)), aukko: 5 };
  return { maailma: korpiMaailma(t, kam, { pisteet: val.pisteet, lisat: [[...rungot].map(([s, rx]) => runkoTaso(rx, 0.62, Math.abs(s * 3 + 1), 1)), putoukset, k.tasot, val.tasot, hengitys(k.suu, 1, Math.min(t, b[n] + 0.3), { vali: 1.6, k: 0.8, koko: 0.75 }), jaljetKulku(x)] }), kam };
};
// kallohonka: mänty, rungosta vasemmalle katkennut oksantynkä ja kallo sen päällä rungon vieressä
const KXC = XS - 0.16;
const honka = (o = {}) => { const dx = o.dx ?? 0, z = o.z ?? ZS; return [
  { l: 'kuva', kuva: manty(), x: XS + 0.30 + dx, y: -0.03, z: z + 0.04, w: 1.8, h: 5.0 * (o.kor ?? 1), til: 0.55, jaa: true, savy: o.savy },
  { l: 'kuva', kuva: tynka(), x: XS - 0.12 + dx, y: KY - 0.14, z: z - 0.01, w: 0.70, h: 0.20, til: 0.35, omavalo: o.omavalo ?? 0.04, savy: o.savy },
  { l: 'kuva', kuva: kallo(), x: KXC + dx, y: KY - 0.012, z: z - 0.02, w: KW, h: KH, til: 0.35, omavalo: o.omavalo ?? 0.04, savy: o.savy },
]; };
// kallon yläpuolella oleva lumioksa ja sen kuura
const ylaOksa = (t, t26) => {
  const d = t - t26, v = d < 0 ? 0 : Math.min(1, d / 0.05) * Math.exp(-d / 0.3), out = [haaraTaso(XS + 0.22, XS - 0.30, 2.16, ZS - 0.03, 0.02 * v, 1)];
  if (v > 0.01) for (let i = 0; i < 26; i++) { const u = hash1(i * 3 + 1), x = XS + 0.18 - 0.55 * u, y = 2.16 - 0.14 * u * u + 0.05 * (hash1(i * 7) - 0.35) - 0.25 * d * d * hash1(i * 11), r = 0.012 + 0.030 * hash1(i * 5) ** 2; out.push({ l: 'kehra', x, y, z: ZS - 0.08, r: r * 2.2, v: [1.3 * v, 1.55 * v, 2.0 * v, 0.6 * v], pot: 2.6 }, { l: 'kehra', x, y, z: ZS - 0.09, r: r * 0.5, v: [2.4 * v, 2.6 * v, 3.0 * v, v], pot: 1.0 }); }
  return out;
};
// hiutale laskeutuu kallon otsalle (otsan piste kuvassa 0.30, 0.30)
const OTSA = [XS - 0.16 - KW / 2 + KW * 0.43, KY + KH * (1 - 0.20)];
const otsaHiutale = (t, t1) => { const u = clamp((t - (t1 - 2.4)) / 2.4, 0, 1); if (u <= 0) return []; const r = 0.024, x = OTSA[0] + 0.05 * Math.sin(u * 9) * (1 - u), y = OTSA[1] + 0.55 * (1 - u); return [{ l: 'kuva', kuva: hiutale(), x, y: y - r * (1 - 0.35 * smooth(0.85, 1, u)), z: ZS - 0.1, w: 2 * r, h: 2 * r * (1 - 0.3 * smooth(0.85, 1, u)), kier: (1 - u) * 3, kesk: [x, y], omavalo: 0.8 }, { l: 'kehra', x, y, z: ZS - 0.09, r: 0.05, v: [0.20, 0.24, 0.32, 0.3], pot: 2 }]; };
const seisonta = () => ({ ...ASENNOT.seisoo, istuinLaji: 'ei', s1: 7, s2: 8, vE: [-8, 12, 4], vT: [10, 12, 4], jE: [0.75, 0.28, 0], jT: [-0.8, 0.28, 0] });
const kalloValo = (v) => ({ p: [KXC - 0.1, KY + 0.35, ZS - 0.55], v: ker(LV, 1.25 * v), r: 0.75 });

// keilan ja pään tärinä (m kallon kohdalla): nopea ja pieni
const tarina = (t, k) => [0.07 * k * Math.sin(t * 2 * PI * 4.7 + 1.1), 0.16 * k * Math.sin(t * 2 * PI * 6.3)];   /* suurempi: tärinän pitää näkyä kallolla */

// lyhyet tiheät huurupuuskat: erottuvat suun edessä myös lampun kajoa vasten
const puuskat = (suu, su, t, t0) => { const out = []; for (let i = Math.max(0, Math.floor((t - t0) / 0.45) - 2); i <= (t - t0) / 0.45; i++) for (let j = 0; j < 5; j++) { const d = t - t0 - i * 0.45 - j * 0.04; if (d < 0 || d > 0.7) continue; const u = d / 0.7, a = 0.34 * Math.min(1, d / 0.05) * (1 - u) ** 1.3;
  out.push({ l: 'kehra', x: suu[0] + su * (0.008 + 0.12 * (1 - (1 - u) ** 2) - 0.006 * j), y: suu[1] - 0.025 + 0.03 * u + 0.012 * Math.sin(i * 5 + j * 2), z: suu[2] - 0.08 - 0.001 * j, r: 0.012 + 0.040 * u, ry: (0.012 + 0.040 * u) * 0.72, v: [0.86, 0.89, 0.98, a], pot: 1.3, lisa: 0, jarj: 10 }); } return out; };

// nyrkit: molemmat nyrkit nousevat koukussa rinnan eteen
const nyrkit = () => TOIMINNOT.nyrkit(1, { korkeus: 0.85, pohja: seisonta() });
// ------------------------------------------------------------------ 7C: hakkaus – kallo keilassa
const o7C = (S, t, tr, o) => {
  const u = tr - o.t0, ph = XSEIS / I.KAVELY_M, m = smoother(0.0, 0.55, u), ny = smoother(0.35, 1.35, u), lahi = t - o.t0 >= 1.7;
  const a = sekoitaAsento(sekoitaAsento(kav(ph), seisonta(), m), nyrkit(), ny);
  const tar = tarina(t, smooth(o.t0 + 0.1, o.t0 + 0.5, t));
  a.paa = (a.paa || 0) - 2 + 26 * tarina(tr, 1)[1]; a.ilme = sekoita(ILMEET.ihmetys, ILMEET.uhma, ny * 0.55); a.ilme.luomiAukko = 1; a.ilme.katseY = 0; a.ilme.katseX = 0;
  const k = kullervo(lahi ? 'korpiCl' : 'korpiC', tr, { x: XSEIS, y: -0.015, z: 0, asento: a, suunta: 1, lamppu: 1, kuura: 0.16, omavalo: 0.27, iso: lahi ? { k: 2.2, x: 0.1, y: 1.45 } : undefined });
  const s = smoother(o.t0 + 0.3, o.t0 + 1.7, t), q = smooth(o.t0 + 1.7, o.t0 + 3.9, t);
  const kam = lahi ? { x: XSEIS + lerp(0.30, 0.24, q), y: 1.56, z: lerp(-1.25, -1.02, q), f: 0.37, sy: 0.0, kohd: lerp(1.25, 1.02, q), aukko: 7 }
    : { x: XSEIS + 0.75, y: lerp(1.42, 1.50, s), z: lerp(-2.75, -2.35, s), f: 0.37, sy: 0.0, kohd: lerp(2.9, 2.5, s), aukko: 6 };
  const kv = kalloon(k, kam, 0, tar);
  return { maailma: korpiMaailma(t, kam, { vapaa: [XS - 0.8, XS + 1.4], pisteet: kv.pisteet, lisat: [honka(), ylaOksa(t, S.cue('aksentti_A_026').aika), otsaHiutale(t, o.t0 + 1.4), k.tasot, kv.tasot, puuskat(k.suu, 1, t, o.t0), jaljetKulku(XSEIS)] }), kam };
};
// ------------------------------------------------------------------ 7D: askellus_2 – kunnioitus ja ohi
let M7 = null; const kulku7 = (S) => { const t0 = aika('sellot_esiin'), th = aika('hakkaus_2'), tl = aika('hakkaus_liukuu'); return (M7 ||= matka([[t0, 0], [t0 + 0.4, 0.95], [th - 0.45, 0.95], [th + 0.05, 0], [tl + 1.15, 0], [tl + 1.75, 0.9], [tl + 30, 0.9]], XSEIS)); };
const kavelija = (S, tr) => {
  const m = kulku7(S), x = m.x(tr), w = smooth(0.02, 0.6, m.v(tr));
  return { x, a: sekoitaAsento(seisonta(), kav(x / I.KAVELY_M), w), w };
};
const o7D = (S, t, tr, o) => {
  const t26 = S.cue('aksentti_A_026').aika, t0 = o.t0, m = kulku7(S);
  const alas = smoother(t0 + 0.1, t0 + 1.25, tr), nyok = smoother(t26 - 0.05, t26 + 0.75, tr) * (1 - smoother(t26 + 1.35, t26 + 2.15, tr));
  const kv = kavelija(S, tr);
  const a0 = sekoitaAsento(nyrkit(), kv.a, alas), jalat = sekoitaAsento(seisonta(), kv.a, smoother(t0, t0 + 0.35, tr));
  let a = { ...a0, jE: jalat.jE, jT: jalat.jT, lx: jalat.lx, ly: jalat.ly };
  a = { ...a, paa: (a.paa || 0) + 24 * nyok, kaula: (a.kaula || 0) + 14 * nyok, s1: (a.s1 || 0) + 7 * nyok, s2: (a.s2 || 0) + 9 * nyok };
  a.ilme = sekoita(sekoita(sekoita(ILMEET.uhma, ILMEET.ihmetys, alas), ILMEET.lepo, smoother(t26 - 0.2, t26 + 0.5, tr)), ILMEET.paatos, smoother(t26 + 1.5, t26 + 2.6, tr));
  a.ilme.luomiAukko = lerp(a.ilme.luomiAukko ?? 0.65, 0, smoother(t26 + 0.1, t26 + 0.45, tr) * (1 - smoother(t26 + 1.25, t26 + 1.6, tr)));
  const k = hahmo(tr, m.x(t), a);
    const s = smoother(t0 + 1.4, t0 + 4.6, t);
  const kam = { x: lerp(XS - 0.45, m.x(t) - 1.25, s), y: lerp(1.46, 1.45, s), z: lerp(-2.6, -3.7, s), f: 0.37, sy: 0, kohd: lerp(2.5, 3.7, s), aukko: 6 };
  const kl = kalloon(k, kam, nyok);
  return { maailma: korpiMaailma(t, kam, { vapaa: [XS - 0.8, XS + 1.4], pisteet: kl.pisteet, lisat: [honka(), ylaOksa(t, t26), otsaHiutale(t, aika('hakkaus') + 1.4), k.tasot, kl.tasot, hengitys(k.suu, 1, t, { vali: 2.3, k: 0.8, koko: 0.65, alku: t0 + 0.6 }), jaljetKulku(m.x(t))] }), kam };
};
// valorivi kaukana puiden raossa: kylän tiivis, lähes vaakasuora ikkunarivi (11 pientä pistettä, ei pareja, jotteivät näytä silmiltä) ja matala kajo
const valorivi = (x, y, z, k) => (k < 0.01 ? [] : [{ l: 'kehra', x, y: y + 0.1, z: z + 0.1, r: 3.0, ry: 0.8, v: [...ker(lin('#FFB86A'), 0.30 * k), 0.30 * k], pot: 2.6 }, ...[0.06, 0.12, 0.09, 0.22, 0.10, 0.34, 0.14, 0.11, 0.20, 0.08, 0.05].map((b, i) => ({ l: 'kehra', x: x + (i - 5) * 0.30 + 0.06 * Math.sin(i * 2.7), y: y + b, z, r: 0.13 + 0.05 * (i % 3 === 0), v: [3.0 * k, 2.2 * k, 1.1 * k, k], pot: 1.0 }))]);
// ------------------------------------------------------------------ 7E: valot puiden raosta; hakkaus_2: katsoo taakse
const o7E = (S, t, tr, o) => {
  const m = kulku7(S), th = aika('hakkaus_2'), x = m.x(t), kv = kavelija(S, tr);
  const oik = smoother(o.t0 + 0.05, o.t0 + 0.6, tr);
  const a = { ...kv.a }; a.paa = (a.paa || 0) - 4 * oik; a.olat = (a.olat || 0) - 0.1;
  a.ilme = sekoita(ILMEET.paatos, ILMEET.ihmetys, oik * 0.7);
  const k = hahmo(tr, x, a);
  // yksi keila kasvojen suuntaan
  const val = valot(k);
  const s = smoother(o.t0, th + 1.3, t), kam = { x: m.x(t) + lerp(0.9, -1.45, s), y: 1.5, z: lerp(-4.2, -4.6, s), f: 0.37, sy: -0.03, kohd: lerp(4.2, 4.6, s), aukko: 4 };
  const d = tr - o.t0, lk = smooth(0, 0.18, d) * (1 - 0.35 * smooth(0.4, 0.7, d) + 0.35 * smooth(0.8, 1.0, d));
  const A = { x: m.x(o.t0) + 0.9, z: -4.2 }, B = { x: m.x(th + 1.3) - 1.45, z: -4.6 }, LZ = 38, LX = A.x + 0.74 * 0.66 * (LZ - A.z), LY = 1.55;
  const aukko = [A, B].map((c) => ({ ...c, u: (LX - c.x) / (0.66 * (LZ - c.z)), w: 0.085 }));
  return { maailma: korpiMaailma(t, kam, { aukko, vapaa: [XS - 2.6, XS + 1.4], pisteet: val.pisteet, lisat: [taustaHonka(), valorivi(LX, LY, LZ, lk), k.tasot, val.tasot, hengitys(k.suu, 1, t, { vali: 1.6, k: 1.0, koko: 0.8, alku: o.t0 }), jaljetKulku(x)] }), kam };
};

// ------------------------------------------------------------------ 7F: hakkaus_2 – katsoo taakse: mänty kaukana tummana
const taustaHonka = () => honka({ dx: 0.2, z: 6.5, kor: 1.9, savy: [0.42, 0.48, 0.70], omavalo: 0.0 });
const o7F = (S, t, tr, o) => {
  const m = kulku7(S), tl = aika('hakkaus_liukuu'), x = m.x(t);
  const var_ = 1 - smooth(tl - 0.1, tl + 0.35, t), lasku = smoother(tl - 0.05, tl + 0.8, tr), eteen = smoother(o.t0, tl, tr);
  const a = sekoitaAsento(kavelija(S, tr).a, seisonta(), smoother(o.t0, o.t0 + 0.3, tr));
  a.paa = (a.paa || 0) - 2 + 5 * eteen + 7 * lasku + 2.2 * Math.sin(tr * 2 * PI * 6.3) * var_; a.kaula = (a.kaula || 0) + 8 * eteen * (1 - lasku); a.olat = lerp(1.0, -0.4, lasku); a.s1 = (a.s1 || 0) + 5 * lasku; a.s2 = (a.s2 || 0) + 7 * lasku;
  a.ilme = sekoita(ILMEET.orpo, ILMEET.paatos, lasku * 0.6); a.kaanto = 0.5;
  const k = kullervo('korpiT', tr, { x, y: -0.015, z: 0, asento: a, suunta: -1, lamppu: 1, kuura: 0.16, omavalo: 0.27 });
  const val = valot(k, { su: -1, kulma: -0.34 - 0.06 * lasku + (0.040 * Math.sin(t * 2 * PI * 6.3) + 0.018 * Math.sin(t * 2 * PI * 4.7)) * var_ });
  const q = smooth(o.t0, o.t0 + 3, t), kam = { x: x - 1.75, y: 1.45, z: lerp(-4.5, -4.3, q), f: 0.37, sy: -0.02, kohd: 4.4, aukko: 4 };
  const huurut = var_ > 0.5 ? puuskat(k.suu, -1, t, o.t0) : hengitys(k.suu, -1, t, { vali: 2.4, k: 1.8, koko: 1.3, alku: tl + 0.1 });
  return { maailma: korpiMaailma(t, kam, { vapaa: [XS - 2.6, x + 1.5], pisteet: val.pisteet, lisat: [taustaHonka(), k.tasot, val.tasot, huurut, jaljetKulku(x)] }), kam };
};
const o7G = (S, t, tr, o) => {
  const m = kulku7(S), x = m.x(t), kv = kavelija(S, tr), a = { ...kv.a };
  a.olat = (a.olat || 0) - 0.3; a.ilme = sekoita(ILMEET.paatos, ILMEET.orpo, 0.2);
  const k = hahmo(tr, x, a, { nimi: 'korpiH' }), val = valot(k);
  const kam = { x: x - 0.9, y: 1.45, z: -4.3, f: 0.37, sy: -0.02, kohd: 4.4, aukko: 4 };
  return { maailma: korpiMaailma(t, kam, { vapaa: [XS - 2.6, x + 1.5], pisteet: val.pisteet, lisat: [taustaHonka(), k.tasot, val.tasot, hengitys(k.suu, 1, t, { vali: 1.8, k: 0.9, koko: 0.75, alku: o.t0 }), jaljetKulku(x)] }), kam };
};

export const otokset = [
  { id: '6F', alku: 'torvisointu_dis', f: o6F }, { id: '6G', alku: 'viulut_hiipivat', f: o6G }, { id: '7A', alku: 'K_kaanon', f: o7A },
  { id: '7B', alku: 'askellus', f: o7B }, { id: '7C', alku: 'hakkaus', f: o7C }, { id: '7D', alku: 'askellus_2', f: o7D },
  { id: '7E', alku: ['hakkaus_2', -0.55], f: o7E }, { id: '7F', alku: 'hakkaus_2', f: o7F }, { id: '7G', alku: ['hakkaus_liukuu', 1.0], f: o7G },
];
