// Hahmoarkki (tekniikkakoe v0): piirtaa hahmo.js:n rigin eri ilmeilla ja kulmilla.
// Ankkuritaulukko (sääntö 9): tämä on koesivu, ei kohtaus. Kaikki aika tulee seek(t):stä; ei kovakoodattua tapahtumaa
// | näkyvä asia | kanava | aikavakio |
// | arkki t=0..4 | still-valinta floor(t) | - |
// | animaatiokoe t=4..14: ilme, kääntö, tuuli | KOE: sinitesti, lopullisessa videossa ääni (S.voima) | 2 s / ilme |
import { piirraKasvot as _pk, ILMEET, sekoita, VARIT, VEDOS } from './hahmo.js';
let MODE = 'paperi';   // 'paperi' = vaalea hahmo tummalla pohjalla; 'vari' = tumma hahmo vaalealla
const piirraKasvot = (c, o) => _pk(c, { tyyli: 'vedos', vedosMassa: MODE, ...o });

const canvas = document.getElementById('c');
const ctx = canvas.getContext('2d');
window.duration = 16;
window.contextOk = () => true;
const smooth = (x) => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };

function label(text, cx, y, size = 26) {
  ctx.fillStyle = MODE === 'paperi' ? VEDOS.paperi : VEDOS.vari; ctx.font = `${size}px Georgia, serif`; ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic';
  ctx.fillText(text, cx, y);
}
function cell(x, y, w, h, fn) { ctx.save(); ctx.beginPath(); ctx.rect(x, y, w, h); ctx.clip(); fn(); ctx.restore(); }

function arkki1() {
  const nimet = ['lepo', 'orpo', 'uhma', 'raivo', 'suru', 'tyhja', 'ihmetys', 'paatos', 'uupumus'];
  const nayt = { tyhja: 'tyhjä', paatos: 'paatos' };
  nimet.forEach((n, i) => {
    const cx = (i % 3) * 640, cy = Math.floor(i / 3) * 360;
    cell(cx, cy, 640, 330, () => piirraKasvot(ctx, { x: cx + 320, y: cy + 138, koko: 235, kaanto: 0.5, kallistus: 0, ilme: ILMEET[n], siemen: 7 }));
    label(nayt[n] || n, cx + 320, cy + 352, 24);
  });
}
function arkki2() {
  const kaannot = [-1, -0.5, 0, 0.5, 1];
  kaannot.forEach((k, i) => {
    const cx = i * 384;
    cell(cx, 0, 384, 500, () => piirraKasvot(ctx, { x: cx + 192, y: 255, koko: 330, kaanto: k, ilme: ILMEET.uhma, siemen: 7 }));
    label('käännös ' + k, cx + 192, 525, 24);
  });
  const kall = [-1, 0, 1];
  kall.forEach((k, i) => {
    const cx = i * 640;
    cell(cx, 540, 640, 500, () => piirraKasvot(ctx, { x: cx + 320, y: 810, koko: 330, kaanto: 0.35, kallistus: k, ilme: ILMEET.uhma, siemen: 7 }));
    label('kallistus ' + k, cx + 320, 1065, 24);
  });
}
function koot() {
  const hs = [60, 120, 250, 600];
  let x = 150;
  hs.forEach((h) => {
    const wdt = h * 1.0 + 120;
    cell(x - wdt / 2, 0, wdt, 1080, () => piirraKasvot(ctx, { x, y: 560, koko: h, kaanto: 0.45, ilme: ILMEET.uhma, siemen: 7 }));
    label(h + ' px', x, 1050, 24);
    x += wdt / 2 + (h === 600 ? 0 : hs[hs.indexOf(h) + 1] / 2 + 60);
  });
}
function iso(nimi, kaanto, huppu = 0) {
  piirraKasvot(ctx, { x: 960, y: 600, koko: 900, kaanto, ilme: ILMEET[nimi], siemen: 7, huppu });
  label(nimi + (huppu ? ' + huppu' : ''), 200, 1040, 34);
}
const SEKV = [[0, 'lepo'], [1, 'lepo'], [3, 'orpo'], [5, 'uhma'], [7, 'raivo'], [9, 'suru'], [10, 'tyhja']];
function anim(t) {
  const tau = t - 4;
  let i = 0; while (i < SEKV.length - 2 && tau > SEKV[i + 1][0]) i++;
  const a = SEKV[i], b = SEKV[i + 1];
  const k = smooth((tau - a[0]) / (b[0] - a[0]));
  const ilme = sekoita(a[1], b[1], k);
  const kaanto = 0.55 * Math.sin(tau * 0.5);
  const tuuli = { x: 0.55 * Math.sin(tau * 1.3) + 0.25, y: 0.18 * Math.sin(tau * 0.9 + 1) };
  piirraKasvot(ctx, { x: 960, y: 600, koko: 900, kaanto, ilme, tukkaTuuli: tuuli, siemen: 7 });
  label(`${a[1]} → ${b[1]}  ${k.toFixed(2)}`, 220, 1040, 28);
}

window.seek = (t) => {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  const n = Math.floor(t);
  MODE = (n % 2 === 0 || n >= 10) ? 'paperi' : 'vari';
  if (n >= 6 && n <= 9) MODE = n <= 7 ? 'paperi' : 'vari';
  ctx.fillStyle = MODE === 'paperi' ? VEDOS.vari : VEDOS.paperi; ctx.fillRect(0, 0, 1920, 1080);
  if (n < 2) arkki1();
  else if (n < 4) koot();
  else if (n < 6) arkki2();
  else if (n === 6 || n === 8) iso('uhma', 0.45, 0);
  else if (n === 7 || n === 9) iso('orpo', 0.45, 1);
  else anim(t);
  return true;
};
window.S = {};
window.sceneReady = true;
