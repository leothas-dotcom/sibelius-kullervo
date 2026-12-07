// Kehoarkki (koesivu, ei kohtaus): keho.js:n asennot stilleinä. Ankkuritaulukko (sääntö 9): ei ääntä, ei liikettä.
// | näkyvä asia | kanava | aikavakio |
// | arkki | still-valinta floor(t) | - |
// t: 0 = A asennot väreissä, 1 = C siluetit, 2 = D kävely 16 väliruutua, 3 = E koot 150/300/700, 4 = F tuuli -1/0/+1,
//    5 = pääteema pystyssä tuulessa: perus / 1a / 1b / 1c, 6 = B laulaa (puolikuva), 7 = C tarttuu (puolikuva),
//    8 = D leveästi alhaalta, 9 = E painuu maahan (sarja), 10 = uusien asentojen siluetit, 11 = A + luuranko,
//    12 = ylävartalo isona (asennot 2 ja 6 vyötäröstä ylös), 17 = moderni asu neljässä asennossa, 18 = sama talvella
//    (ympyrä = palautettu suun kohta)
//    k7 toiminta-asennot, kaksi vaihetta vierekkäin: 19 pyöräily, 20 kirves, 21 soutu, 22 tasapaino, 23 kämmen, 24 kortti,
//    25 pyöräilyn poljinkierros 8 vaihetta pienenä + pyörä ilman ajajaa
//    26 käsiarkki (v3): muodot 0..6 + kynäote neljästä suunnasta, 27 sama pienenä hahmon koossa, 28-30 kirjoitus (K21) vaiheittain
import { piirraKeho, ASENNOT, kavely, KEHOVARIT, TOIMINNOT, piirraPyora, piirraKasi, kirjoitusRivit } from './keho.js';

const canvas = document.getElementById('c');
const ctx = canvas.getContext('2d');
window.duration = 32;
window.contextOk = () => true;
const TAUSTA = KEHOVARIT.tausta, MUSTE = KEHOVARIT.viiva;

function label(text, cx, y, size = 24) {
  ctx.fillStyle = MUSTE; ctx.font = `${size}px Georgia, serif`; ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic';
  ctx.fillText(text, cx, y);
}
const LISTA = [
  ['seisoo', '1 lepo'], ['kavely', '2 kävely'], ['torvi', '3 torvi'], ['mattas', '4 mättäällä'],
  ['esine', '5 esine'], ['uhma', '6 uhma'], ['polvi', '9 polvistuu'], ['selin', '10 selin, kauas'],
];
const TUULI = { uhma: -0.8 };
const kehys = (x0, y0, w, h, f) => { ctx.save(); ctx.beginPath(); ctx.rect(x0, y0, w, h); ctx.clip(); f(); ctx.restore(); };

function arkkiA(opt = {}) {
  LISTA.forEach(([n, t], i) => {
    const col = i % 4, row = Math.floor(i / 4);
    const cx = 230 + col * 480, gy = 480 + row * 520;
    piirraKeho(ctx, { x: cx, y: gy, korkeus: 400, asento: ASENNOT[n], suunta: 1, tuuli: TUULI[n] || 0, ...opt });
    label(t, cx + 40, gy + 46);
  });
}
function arkkiD() {
  for (let i = 0; i < 16; i++) {
    const col = i % 8, row = Math.floor(i / 8);
    const cx = 110 + col * 235, gy = 480 + row * 520;
    piirraKeho(ctx, { x: cx, y: gy, korkeus: 400, asento: kavely(i / 16), suunta: 1 });
    label(`${i}/16` + (i % 2 === 0 ? ' avain' : ''), cx + 10, gy + 46, 20);
  }
}
function arkkiE() {
  const gy = 1000;
  piirraKeho(ctx, { x: 200, y: gy, korkeus: 150, asento: ASENNOT.torvi, suunta: 1 });
  label('150 px', 230, gy + 50);
  piirraKeho(ctx, { x: 520, y: gy, korkeus: 300, asento: ASENNOT.torvi, suunta: 1 });
  label('300 px', 560, gy + 50);
  piirraKeho(ctx, { x: 1150, y: gy, korkeus: 700, asento: ASENNOT.torvi, suunta: 1 });
  label('700 px', 1200, gy + 50);
  piirraKeho(ctx, { x: 1700, y: gy, korkeus: 300, asento: ASENNOT.torvi, suunta: -1 });
  label('300 px, suunta -1', 1680, gy + 50);
}
function arkkiF() {
  [-1, 0, 1].forEach((w, i) => {
    const cx = 330 + i * 620, gy = 980;
    piirraKeho(ctx, { x: cx, y: gy, korkeus: 680, asento: ASENNOT.uhma, suunta: 1, tuuli: w });
    label('tuuli ' + w, cx + 40, gy + 60, 28);
  });
}
function arkkiPaateema(opt = {}) {
  const P = ASENNOT.pystytuuli;
  const vaiheet = [[P, 'A perus'], [{ ...P, painuu: 1 }, '1a painuu'], [{ ...P, avautuu: 1 }, '1b avautuu'], [{ ...P, pienenee: 1 }, '1c pienenee']];
  vaiheet.forEach(([a, t], i) => {
    const cx = 250 + i * 470, gy = 960;
    piirraKeho(ctx, { x: cx, y: gy, korkeus: 760, asento: a, suunta: 1, tuuli: 0.7, ...opt });
    label(t, cx + 40, gy + 60, 28);
  });
}
// pääteema tuulessa: perus / 1a paino / 1b nousu / 1c lasku, tuuli 0,6 edestä
const TV = ['perus', '1a paino', '1b nousu', '1c lasku'];
const tuulessaVaiheet = () => { const P = ASENNOT.tuulessa; return [P, { ...P, paino: 1 }, { ...P, nousu: 1 }, { ...P, lasku: 1 }]; };
function arkkiTuulessa(opt = {}) {   // neljä isoa kokovartalokuvaa
  tuulessaVaiheet().forEach((a, i) => {
    const cx = 250 + i * 475, gy = 1000;
    piirraKeho(ctx, { x: cx, y: gy, korkeus: 920, asento: a, suunta: 1, tuuli: 0.6, ...opt });
    label(TV[i], cx + 20, 50, 28);
  });
}
function arkkiTuulessaPuoli() {   // samat vyötäröstä ylös
  const kor = 1600, H = kor / 7.5;
  tuulessaVaiheet().forEach((a, i) => {
    kehys(i * 480, 0, 477, 1080, () => piirraKeho(ctx, { x: 235 + i * 480 - (i === 1 ? 50 : 0), y: 1060 + 4.2 * H, korkeus: kor, asento: a, suunta: 1, tuuli: 0.6 }));
    label(TV[i], 90 + i * 480, 50, 26);
    if (i) { ctx.fillStyle = MUSTE; ctx.fillRect(i * 480 - 3, 0, 3, 1080); }
  });
}
function arkkiTuulessaPieni() {   // luettavuus pienenä: 200 px ja siluetit 200 px
  tuulessaVaiheet().forEach((a, i) => {
    piirraKeho(ctx, { x: 300 + i * 420, y: 420, korkeus: 200, asento: a, suunta: 1, tuuli: 0.6 });
    piirraKeho(ctx, { x: 300 + i * 420, y: 820, korkeus: 200, asento: a, suunta: 1, tuuli: 0.6, siluetti: '#111' });
    label(TV[i], 320 + i * 420, 900, 24);
  });
}
// puolikuva: vasemmalla iso rajaus vyötäröstä ylös, oikealla sama asento kokonaan pienenä
function arkkiPuolikuva(nimi, otsikko, vyotaro, tuuli = 0) {
  const a = ASENNOT[nimi], kor = 1800, H = kor / 7.5;
  kehys(0, 0, 1300, 1080, () => {
    piirraKeho(ctx, { x: 560, y: 1080 + vyotaro * H, korkeus: kor, asento: a, suunta: 1, tuuli });
  });
  ctx.fillStyle = MUSTE; ctx.fillRect(1300, 0, 3, 1080);
  piirraKeho(ctx, { x: 1560, y: 900, korkeus: 520, asento: a, suunta: 1, tuuli });
  label(otsikko, 1600, 980, 28);
}
function arkkiLeveasti() {
  const a = ASENNOT.leveasti;
  kehys(0, 0, 1300, 1080, () => {
    piirraKeho(ctx, { x: 640, y: 1130, korkeus: 1250, asento: a, suunta: 1, tuuli: 0.5, alhaalta: 0.45 });
  });
  ctx.fillStyle = MUSTE; ctx.fillRect(1300, 0, 3, 1080);
  piirraKeho(ctx, { x: 1600, y: 900, korkeus: 520, asento: a, suunta: 1, tuuli: 0.5 });
  label('D leveästi (oikealla ilman alakulmaa)', 1610, 980, 24);
}
function arkkiPainuu(opt = {}) {
  [['polvillaan', 'E1 polvistuu'], ['kantapailla', 'E2 kantapäillä'], ['kumartuu', 'E3 kumartuu']].forEach(([n, t], i) => {
    const cx = 330 + i * 620, gy = 900;
    piirraKeho(ctx, { x: cx, y: gy, korkeus: 760, asento: ASENNOT[n], suunta: 1, ...opt });
    label(t, cx + 40, gy + 70, 28);
  });
}
// ylävartalon lähikuva: asennot 2 ja 6 vyötäröstä ylös (rajaus noin 750 px korkea)
function arkkiYlavartalo() {
  const kor = 1700, H = kor / 7.5;
  [['kavely', '2 kävely', 0], ['uhma', '6 uhma', TUULI.uhma]].forEach(([n, t, w], i) => {
    kehys(i * 960, 0, 957, 1080, () => piirraKeho(ctx, { x: 400 + i * 960, y: 1060 + 4.2 * H, korkeus: kor, asento: ASENNOT[n], suunta: 1, tuuli: w }));
    label(t, 120 + i * 960, 60, 28);
  });
  ctx.fillStyle = MUSTE; ctx.fillRect(957, 0, 3, 1080);
}
// jalkojen lähikuva: asennot 2, 4 ja 9 vyötäröstä alas
function arkkiJalat() {
  const gy = 1040;
  [['kavely', '2 kävely', 1500, 4.3, 10], ['mattas', '4 mättäällä', 1250, 3.0, -40], ['polvi', '9 polvistuu', 1050, 3.0, -30]].forEach(([n, t, kor, vy, dx], i) => {
    const H = kor / 7.5, y0 = gy - vy * H;
    kehys(i * 640, y0, 637, 1080 - y0, () => piirraKeho(ctx, { x: 320 + i * 640 + dx, y: gy, korkeus: kor, asento: ASENNOT[n], suunta: 1 }));
    label(t, 110 + i * 640, 50, 28);
  });
  ctx.fillStyle = MUSTE; ctx.fillRect(637, 0, 3, 1080); ctx.fillRect(1277, 0, 3, 1080);
}
function arkkiUudetSiluetit() {
  const S = { siluetti: '#111' }, P = ASENNOT.pystytuuli;
  const r = [[P, 0.7], [{ ...P, painuu: 1 }, 0.7], [{ ...P, avautuu: 1 }, 0.7], [{ ...P, pienenee: 1 }, 0.7],
    [ASENNOT.laulaa, 0], [ASENNOT.tarttuu, 0], [ASENNOT.leveasti, 0.5]];
  r.forEach(([a, w], i) => piirraKeho(ctx, { x: 150 + i * 265, y: 470, korkeus: 380, asento: a, suunta: 1, tuuli: w, ...S }));
  ['polvillaan', 'kantapailla', 'kumartuu'].forEach((n, i) => piirraKeho(ctx, { x: 300 + i * 560, y: 1000, korkeus: 380, asento: ASENNOT[n], suunta: 1, ...S }));
}

// k6 moderni asu: tuulessa perus / kävelee / istuu ja laulaa / leveä asento alhaalta (talvi = 0 tai 1)
function arkkiModerni(talvi = 0) {
  const r = [[ASENNOT.tuulessa, 'tuulessa', 0.6, 0], [kavely(0.1), 'kävelee', 0, 0], [ASENNOT.laulaa, 'istuu ja laulaa', 0, 0], [ASENNOT.leveasti, 'leveästi alhaalta', 0.5, 0.45]];
  r.forEach(([a, t, w, al], i) => {
    const cx = 230 + i * 480 - (i === 2 ? 40 : 0);
    kehys(i * 480, 0, 477, 1080, () => {
      const kk = piirraKeho(ctx, { x: cx, y: 1000, korkeus: al ? 820 : 880, asento: a, suunta: 1, tuuli: w, alhaalta: al, talvi });
      if (talvi && kk.suuKuva) { ctx.strokeStyle = MUSTE; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(kk.suuKuva[0], kk.suuKuva[1], 8, 0, 2 * Math.PI); ctx.stroke(); }
    });
    label(t + (talvi ? ' (talvi)' : ''), 240 + i * 480, 50, 26);
    if (i) { ctx.fillStyle = MUSTE; ctx.fillRect(i * 480 - 3, 0, 3, 1080); }
  });
}

// k7: toiminta-asennot. r = [[asento, otsikko, x, lisävalinnat]], kokokuva korkeus kor, maa y 1000
function arkkiToiminta(r, kor = 820) {
  r.forEach(([a, t, cx, lisa = {}]) => {
    const kk = piirraKeho(ctx, { x: cx, y: 1000, korkeus: kor, asento: a, suunta: 1, ...lisa });
    for (const p of [kk.otteet.E, kk.otteet.T]) { ctx.strokeStyle = '#B03A2E'; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.arc(p[0], p[1], 5, 0, 2 * Math.PI); ctx.stroke(); }
    label(t, cx, 50, 26);
  });
}
const T = TOIMINNOT;
function arkkiPyoraily() {
  arkkiToiminta([[T.pyoraily(0), 'pyöräily vaihe 0', 520], [T.pyoraily(0.3, { irti: 1 }), 'pyöräily vaihe 0,3, irti 1', 1400]], 720);
}
function arkkiPoljin() {
  for (let i = 0; i < 8; i++) {
    piirraKeho(ctx, { x: 130 + i * 228, y: 460, korkeus: 300, asento: T.pyoraily(i / 8), suunta: 1 });
    label(`${i}/8`, 130 + i * 228, 500, 20);
  }
  piirraPyora(ctx, { x: 500, y: 980, korkeus: 400, vaihe: 0.2 });
  label('piirraPyora (ei ajajaa)', 520, 1040, 22);
  piirraKeho(ctx, { x: 1400, y: 980, korkeus: 400, asento: T.pyoraily(0.6, { irti: 0.5 }), suunta: -1 });
  label('suunta -1, irti 0,5', 1400, 1040, 22);
}
// käsiarkki: sarakkeet = muodot 0..6 + kynäote, rivit = lähikäsi (oikea) kämmenselkä / pikkusormen puoli / peukalon puoli / kämmen
function arkkiKadet(Hk) {
  const nimet = ['0 rento', '1 nyrkki', '2 ote', '3 kantaa', '4 auki', '5 lattea', '6 sormenpäät', 'kynäote'];
  const rivit = [[0, 'kämmenselkä (kierto 0)'], [-90, 'pikkusormen puoli (-90)'], [-60, 'kirjoitus (-60)'], [90, 'peukalon puoli (90)'], [180, 'kämmen (180)']];
  rivit.forEach(([kierto, rn], r) => {
    nimet.forEach((nm, i) => {
      const x = 60 + i * 232, y = 150 + r * 200;
      piirraKasi(ctx, { ranne: [x, y], suunta: [1, 0], H: Hk, muoto: i < 7 ? i : 0, kyna: i === 7 ? 1 : 0, kierto, puoli: 'E' });
      if (r === 0) label(nm, x + 80, 40, 20);
    });
    label(rn, 1790, 150 + r * 200 + 70, 15);
  });
}
function korttiKuvaArkki(rivi) {
  return (cx, w, h) => {
    cx.fillStyle = '#F5F0E6'; cx.fillRect(0, 0, w, h);
    cx.strokeStyle = 'rgba(70,86,128,0.7)'; cx.lineWidth = Math.max(0.8, h * 0.035); cx.lineCap = 'round'; cx.lineJoin = 'round';
    for (const pts of kirjoitusRivit(rivi)) { cx.beginPath(); pts.forEach(([u, v], i) => { const xx = u * w, yy = (1 - v) * h; if (i) cx.lineTo(xx, yy); else cx.moveTo(xx, yy); }); cx.stroke(); }
  };
}
function arkkiKirjoitus(r, kor = 900, y0 = 1040) {
  r.forEach(([p, t, cx]) => {
    piirraKeho(ctx, { x: cx, y: y0, korkeus: kor, asento: TOIMINNOT.kirjoitus(p), suunta: 1, talvi: 1, korttiKuva: korttiKuvaArkki(p.rivi || 0) });
    label(t, cx + 60, 40, 22);
  });
}
window.seek = (t) => {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  const n = Math.floor(t);
  ctx.fillStyle = TAUSTA; ctx.fillRect(0, 0, 1920, 1080);
  if (n === 0) arkkiA();
  else if (n === 1) arkkiA({ siluetti: '#111' });
  else if (n === 2) arkkiD();
  else if (n === 3) arkkiE();
  else if (n === 4) arkkiF();
  else if (n === 5) arkkiPaateema();
  else if (n === 6) arkkiPuolikuva('laulaa', 'B laulaa itsekseen', 2.25);
  else if (n === 7) arkkiPuolikuva('tarttuu', 'C tarttuu ja puristaa', 4.1);
  else if (n === 8) arkkiLeveasti();
  else if (n === 9) arkkiPainuu();
  else if (n === 10) arkkiUudetSiluetit();
  else if (n === 12) arkkiYlavartalo();
  else if (n === 13) arkkiJalat();
  else if (n === 14) arkkiTuulessa();
  else if (n === 15) arkkiTuulessaPuoli();
  else if (n === 16) arkkiTuulessaPieni();
  else if (n === 17) arkkiModerni(0);
  else if (n === 18) arkkiModerni(1);
  else if (n === 19) arkkiPyoraily();
  else if (n === 20) arkkiToiminta([[T.kirves(0), 'kirves vaihe 0', 520], [T.kirves(1), 'kirves vaihe 1', 1100], [T.kirves(0.55, { katkennut: 1 }), 'vaihe 0,55, katkennut', 1600]], 760);
  else if (n === 21) arkkiToiminta([[T.soutu(0), 'soutu vaihe 0 (otto)', 520], [T.soutu(1), 'soutu vaihe 1 (veto lopussa)', 1400]]);
  else if (n === 22) arkkiToiminta([[T.tasapaino(1, { kallistus: -0.6 }), 'tasapaino 1, kallistus -0,6', 520], [T.tasapaino(1, { kallistus: 0.7, yksijalka: 1 }), 'kallistus 0,7, yksijalka 1', 1400]]);
  else if (n === 23) arkkiToiminta([[T.kammen(0.4), 'kämmen vaihe 0,4', 620], [T.kammen(1), 'kämmen vaihe 1', 1300]]);
  else if (n === 24) arkkiToiminta([[T.kortti(1), 'kortti seisoo', 520], [T.kortti(1, { istuu: 1 }), 'kortti istuu', 1400]]);
  else if (n === 25) arkkiPoljin();
  else if (n === 26) arkkiKadet(190);
  else if (n === 27) arkkiKadet(46);
  else if (n === 28) arkkiKirjoitus([[{ esiin: 0 }, 'esiin 0', 180], [{ esiin: 0.42 }, 'esiin 0,42 (povi)', 620], [{ esiin: 0.75 }, 'esiin 0,75', 1060], [{ esiin: 1, kyna: 0 }, 'esiin 1', 1500]], 700, 1000);
  else if (n === 29) arkkiKirjoitus([[{ kyna: 0.45 }, 'kynä 0,45 (tasku)', 180], [{ kyna: 0.75 }, 'kynä 0,75', 620], [{ kyna: 1, rivi: 0.1 }, 'rivi 0,1', 1060], [{ kyna: 1, rivi: 2.7 }, 'rivi 2,7', 1500]], 700, 1000);
  else if (n === 30) arkkiKirjoitus([[{ rivi: 1.4 }, 'kirjoittaa, rivi 1,4', 200], [{ rivi: 3.2, katse: 1, irti: 1 }, 'katse ylös, kärki irti', 1150]], 1300, 1250);
  else if (n === 31) arkkiKirjoitus([[{ rivi: 4.6, pois: 0.5 }, 'pois 0,5 (tasku)', 180], [{ rivi: 4.6, pois: 0.8 }, 'pois 0,8', 620], [{ rivi: 4.6, pois: 1 }, 'pois 1', 1060], [{ rivi: 0.6 }, 'rivi 0,6', 1500]], 700, 1000);
  else arkkiA({ luut: true });
  return true;
};
window.S = {};
window.sceneReady = true;
