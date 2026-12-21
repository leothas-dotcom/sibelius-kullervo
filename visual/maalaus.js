// maalaus.js – maalatut tasot (Canvas2D) tasopinon maailmoihin: puut, talo, takaseinä, maa, pöytä, posliiniperhe, lyhty, kädet.
// Jokainen funktio maalaa läpinäkyvälle pohjalle (ctx, w, h, valinnat). Värit ovat "päivänvalon" värejä: valaistus tulee pino.js:n shaderista.
// Ei satunnaisuutta: rnd(siemen). Tuottaja kirjoittaa tämän tiedoston (yhteinen).
import { rnd } from './data.js';

const PI = Math.PI;
export const rgb = (h) => { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
export const sek = (a, b, k) => { const A = rgb(a), B = rgb(b); return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * Math.min(1, Math.max(0, k))).toString(16).padStart(2, '0')).join(''); };
export const al = (h, a) => { const c = rgb(h); return `rgba(${c[0]},${c[1]},${c[2]},${a})`; };
export const lg = (c, x0, y0, x1, y1, st) => { const g = c.createLinearGradient(x0, y0, x1, y1); st.forEach(([k, v]) => g.addColorStop(k, v)); return g; };
export const rg = (c, x, y, r0, r1, st, fx = x, fy = y) => { const g = c.createRadialGradient(fx, fy, r0, x, y, r1); st.forEach(([k, v]) => g.addColorStop(k, v)); return g; };
export function polku(c, ps, kiinni = true) { c.beginPath(); ps.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]))); if (kiinni) c.closePath(); }
// pehmeä käyrä pisteiden läpi (Catmull–Rom)
export function kaari(c, ps, kiinni = true, uusi = true) {
  const n = ps.length, q = (i) => (kiinni ? ps[(i + n) % n] : ps[Math.min(n - 1, Math.max(0, i))]); if (uusi) c.beginPath(); c.moveTo(ps[0][0], ps[0][1]);
  for (let i = 0; i < (kiinni ? n : n - 1); i++) { const a = q(i - 1), b = q(i), d = q(i + 1), e = q(i + 2); c.bezierCurveTo(b[0] + (d[0] - a[0]) / 6, b[1] + (d[1] - a[1]) / 6, d[0] - (e[0] - b[0]) / 6, d[1] - (e[1] - b[1]) / 6, d[0], d[1]); }
  if (kiinni) c.closePath();
}
const LUMI = { valo: '#F6FAFF', perus: '#DCE7F6', varjo: '#9FB4D6', syva: '#7189B6' };

// lumikasa muodon päälle: pyöreä kasauma, valo ylhäältä, sininen varjo alla
export function lumipallo(c, x, y, rx, ry, kul = 0) {
  c.save(); c.translate(x, y); c.rotate(kul); c.scale(rx, ry);
  c.fillStyle = rg(c, 0, 0, 0, 1, [[0, LUMI.valo], [0.45, LUMI.perus], [0.8, LUMI.varjo], [1, LUMI.syva]], -0.15, -0.55);
  c.beginPath(); c.ellipse(0, 0, 1, 1, 0, 0, 2 * PI); c.fill(); c.restore();
}

// ---- kuusi: oksakerrokset alhaalta ylös, jokainen oksa neulasista, lumi oksien päällä ----
export function kuusi(c, w, h, o = {}) {
  const R = rnd(o.siemen ?? 1), lumi = o.lumi ?? 1, cx = w / 2, y0 = h * 0.985, y1 = h * 0.03, K = o.kapea ?? 0.42;
  const tumma = o.tumma ?? '#12302B', keski = o.keski ?? '#1F4A3E', vaalea = o.vaalea ?? '#3E7159';
  c.fillStyle = lg(c, cx - w * 0.02, 0, cx + w * 0.02, 0, [[0, '#4A3526'], [1, '#2A1D16']]); c.fillRect(cx - w * 0.018, h * 0.8, w * 0.036, h * 0.185);
  const N = 30;
  for (let i = 0; i < N; i++) {
    const u = i / (N - 1), y = y0 - h * 0.075 - (y0 - y1 - h * 0.1) * Math.pow(u, 0.94), lev = w * K * Math.pow(1 - u, 0.86) * (0.9 + 0.2 * R()) + w * 0.012;
    const n = Math.max(3, Math.round(15 * (1 - u) + 3));
    const jarj = Array.from({ length: n }, (_, j) => (j + 0.5) / n * 2 - 1).sort((a, b) => Math.abs(b) - Math.abs(a));
    for (const s0 of jarj) {
      const s = s0 + (R() - 0.5) * 0.12, L = lev * (0.45 + 0.6 * Math.abs(s)) * (0.85 + 0.3 * R()), sy = lev * (0.30 + 0.16 * R()), ex = cx + s * lev, ey = y + sy * (0.35 + 0.65 * Math.abs(s)), bx = cx + s * lev * 0.12, by = y - lev * 0.10;
      const kx = cx + s * lev * 0.62, ky = y - lev * 0.02;   // oksan kaari
      const m = Math.round(16 + 26 * (L / (w * K)));
      for (let q = 0; q < m; q++) {
        const v = (q + R()) / m, a = (1 - v) * (1 - v), b = 2 * v * (1 - v), d = v * v, px = a * bx + b * kx + d * ex, py = a * by + b * ky + d * ey;
        const ln = lev * 0.17 * (1.1 - 0.55 * v) + w * 0.006, kul = PI / 2 - s * 0.9 * (0.4 + 0.6 * v) + (R() - 0.5) * 0.9;
        c.strokeStyle = R() < 0.5 ? tumma : sek(keski, vaalea, R() * (0.3 + 0.5 * v)); c.lineWidth = w * (0.0035 + 0.003 * R()); c.globalAlpha = 0.95;
        c.beginPath(); c.moveTo(px, py); c.quadraticCurveTo(px + Math.cos(kul) * ln * 0.5, py + Math.sin(kul) * ln * 0.35, px + Math.cos(kul) * ln, py + Math.sin(kul) * ln); c.stroke();
      }
      c.globalAlpha = 1;
      if (lumi > 0 && R() < 0.93) {   // lumi oksan selässä: useita kasoja kärkeä kohti
        const mm = 4 + Math.round(3 * R());
        for (let q = 0; q < mm; q++) { const v = 0.22 + 0.76 * (q + 0.5) / mm, a = (1 - v) * (1 - v), b = 2 * v * (1 - v), d = v * v, px = a * bx + b * kx + d * ex, py = a * by + b * ky + d * ey; lumipallo(c, px + (R() - 0.5) * lev * 0.05, py - lev * 0.02, lev * (0.115 + 0.05 * R()) * lumi + 1, lev * (0.05 + 0.028 * R()) * lumi + 0.8, s * 0.42 * v + (R() - 0.5) * 0.2); }
      }
    }
  }
  if (lumi > 0) lumipallo(c, cx, y1 + h * 0.012, w * 0.02, h * 0.012);
}

// ---- koivu: valkoinen runko, riippuvat oksat; lehti 0 = paljas (kuura), 1 = kesä ----
export function koivu(c, w, h, o = {}) {
  const R = rnd(o.siemen ?? 3), lehti = o.lehti ?? 0, cx = w * 0.5, kall = o.kall ?? 0.04;
  const X = (v) => cx + Math.sin(v * 2.2 + (o.siemen ?? 3)) * w * 0.03 + v * kall * w, Y = (v) => h * 0.99 - v * h * 0.93, L = (v) => w * 0.032 * Math.pow(1 - v, 0.75) + w * 0.004;
  const oksat = [];
  for (let i = 0; i < 46; i++) { const v = 0.26 + 0.72 * (i + R()) / 46, s = i % 2 ? 1 : -1, p = w * (0.42 * Math.pow(1 - v, 0.6) + 0.07) * (0.6 + 0.5 * R()); oksat.push([v, s, p, h * (0.035 + 0.04 * R()), R()]); }
  const piirraOksa = ([v, s, p, nousu, r]) => {
    const x = X(v), y = Y(v), kx = x + s * p * 0.55, ky = y - nousu, ex = x + s * p, ey = y + h * 0.05 * (0.5 + r);
    c.strokeStyle = lehti > 0.3 ? '#5E4B3E' : '#7C6F72'; c.lineWidth = Math.max(1.2, L(v) * 0.34); c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(kx, ky, ex, ey); c.stroke();
    const n = 11; for (let j = 0; j < n; j++) {
      const u = 0.25 + 0.75 * (j + R()) / n, a = (1 - u) * (1 - u), b = 2 * u * (1 - u), d = u * u, px = a * x + b * kx + d * ex, py = a * y + b * ky + d * ey, ln = h * (0.05 + 0.075 * R()) * (1 - 0.3 * v), dx = (R() - 0.5) * w * 0.04;
      c.strokeStyle = lehti > 0.3 ? al('#4E4436', 0.7) : al('#C9D6EA', 0.8); c.lineWidth = Math.max(0.8, w * 0.0016); c.beginPath(); c.moveTo(px, py); c.quadraticCurveTo(px + dx, py + ln * 0.5, px + dx * 1.2, py + ln); c.stroke();
      const m = lehti > 0 ? Math.round(11 * lehti) : 5;
      for (let q = 0; q < m; q++) { const f = R(), lx = px + dx * f * 1.2 + (R() - 0.5) * w * 0.018, ly = py + ln * f;
        if (lehti > 0) { c.fillStyle = sek(['#5E8F2F', '#7DB23E', '#A8CF55', '#3F7430'][Math.floor(R() * 4)], '#F1E98A', 0.12 * R()); c.beginPath(); c.ellipse(lx, ly, w * 0.0085 * (0.7 + 0.6 * R()), w * 0.0055, R() * PI, 0, 2 * PI); c.fill(); }
        else { c.fillStyle = al('#EEF4FF', 0.75); c.beginPath(); c.arc(lx, ly, w * 0.0022, 0, 2 * PI); c.fill(); } }
    }
  };
  oksat.filter((x) => x[4] < 0.5).forEach(piirraOksa);
  const vas = [], oik = []; for (let i = 0; i <= 24; i++) { const v = i / 24; vas.push([X(v) - L(v), Y(v)]); oik.unshift([X(v) + L(v), Y(v)]); }
  kaari(c, [...vas, ...oik]); c.fillStyle = lg(c, cx - w * 0.04, 0, cx + w * 0.05, 0, [[0, '#FBFAF4'], [0.45, '#E9E6DE'], [1, '#9A98A2']]); c.fill();
  c.save(); c.clip(); for (let i = 0; i < 70; i++) { const v = Math.pow(R(), 1.3), x = X(v) + (R() - 0.5) * 1.6 * L(v), y = Y(v); c.fillStyle = al('#2B2627', 0.85); c.beginPath(); c.ellipse(x, y, L(v) * (0.2 + 0.7 * R()), h * 0.0018 * (1 + 3 * R() * (v < 0.15 ? 3 : 1)), 0, 0, 2 * PI); c.fill(); } c.restore();
  oksat.filter((x) => x[4] >= 0.5).forEach(piirraOksa);
}

// ---- hirsitalo kolmen neljänneksen kuvakulmassa ----
// tila: 'ihanne' | 'autio' | 'kesa'. ikkunat: [x, y, w, h] suhteessa kuvaan (talossa 0..1); valaistut ikkunat erikseen taloIkkuna()
export const TALO = { suhde: 1.0, ikkunat: [[0.165, 0.585, 0.095, 0.125], [0.315, 0.585, 0.095, 0.125], [0.575, 0.585, 0.095, 0.125], [0.795, 0.36, 0.06, 0.085]], ovi: [0.45, 0.575, 0.085, 0.215] };
const SEI = { x0: 0.10, x1: 0.70, x2: 0.915, y0: 0.50, y1: 0.80, yb2: 0.765, harjaX: 0.80, harjaY: 0.215, harjaX0: 0.20 };
export function talo(c, w, h, o = {}) {
  const T = o.tila || 'ihanne', R = rnd(77), X = (v) => v * w, Y = (v) => v * h, autio = T === 'autio', kesa = T === 'kesa', S = SEI, painuma = autio ? 0.05 : 0.008;
  const puu = autio ? ['#6E6A68', '#57534F', '#3D3A3A'] : kesa ? ['#B98A5A', '#9C6F45', '#6E4A2E'] : ['#A87B50', '#8A5F3D', '#5C3D2A'];
  // savupiippu
  const px = X(0.40), py = Y(0.245 + (autio ? 0.02 : 0)); c.fillStyle = lg(c, px, 0, px + X(0.055), 0, [[0, autio ? '#C2BCBA' : '#B0988A'], [1, autio ? '#8B8583' : '#75594E']]); c.fillRect(px, py - Y(0.12), X(0.055), Y(0.16));
  c.fillStyle = autio ? '#A39D9B' : '#8D7466'; c.fillRect(px - X(0.006), py - Y(0.128), X(0.067), Y(0.02)); if (!kesa) { lumipallo(c, px + X(0.027), py - Y(0.133), X(0.036), Y(0.016)); }
  // päätyseinä (oikea) ja etuseinä: hirret
  const paaty = [[X(S.x1), Y(S.y0)], [X(S.harjaX + 0.004), Y(S.harjaY + 0.02)], [X(S.x2), Y(S.y0 - 0.012)], [X(S.x2), Y(S.yb2)], [X(S.x1), Y(S.y1)]];
  polku(c, paaty); c.fillStyle = lg(c, X(S.x1), 0, X(S.x2), 0, [[0, puu[1]], [1, puu[2]]]); c.fill();
  c.save(); polku(c, paaty); c.clip(); for (let i = 0; i < 26; i++) { const y = Y(0.2) + i * Y(0.0245); c.strokeStyle = al('#1E1410', 0.55); c.lineWidth = h * 0.0035; c.beginPath(); c.moveTo(X(S.x1), y + Y(0.012)); c.lineTo(X(S.x2), y + Y(0.002)); c.stroke(); c.strokeStyle = al(puu[0], 0.35); c.lineWidth = h * 0.003; c.beginPath(); c.moveTo(X(S.x1), y + Y(0.0165)); c.lineTo(X(S.x2), y + Y(0.0065)); c.stroke(); } c.restore();
  const etu = [[X(S.x0), Y(S.y0 - 0.02)], [X(S.x1), Y(S.y0 - 0.02)], [X(S.x1), Y(S.y1)], [X(S.x0), Y(S.y1 - 0.004)]];
  polku(c, etu); c.fillStyle = lg(c, 0, Y(S.y0), 0, Y(S.y1), [[0, puu[1]], [0.3, puu[0]], [1, puu[1]]]); c.fill(); c.save(); polku(c, etu); c.clip();
  const nh = 13, dh = (S.y1 - S.y0 + 0.02) / nh;
  for (let i = 0; i < nh; i++) { const y = S.y0 - 0.02 + i * dh; c.fillStyle = lg(c, 0, Y(y), 0, Y(y + dh), [[0, al(puu[2], 0.65)], [0.22, al(puu[0], 0.55)], [0.6, al(puu[1], 0.2)], [1, al('#160E0A', 0.7)]]); c.fillRect(X(S.x0), Y(y), X(S.x1 - S.x0), Y(dh));
    for (let q = 0; q < 16; q++) { c.strokeStyle = al(R() < 0.5 ? '#2A1A12' : puu[0], 0.18 + 0.2 * R()); c.lineWidth = h * 0.0014; const x = S.x0 + R() * (S.x1 - S.x0), yy = y + dh * (0.25 + 0.6 * R()); c.beginPath(); c.moveTo(X(x), Y(yy)); c.lineTo(X(x + 0.03 + 0.08 * R()), Y(yy + 0.001)); c.stroke(); } }
  c.restore();
  for (let i = 0; i < nh; i++) { const y = S.y0 - 0.02 + (i + 0.5) * dh; for (const x of [S.x0 - 0.004, S.x1 + 0.002]) { const g = rg(c, X(x), Y(y), 0, Y(dh * 0.52), [[0, sek(puu[0], '#E7C79C', 0.35)], [0.6, puu[0]], [1, puu[2]]]); c.fillStyle = g; c.beginPath(); c.ellipse(X(x), Y(y), X(0.012), Y(dh * 0.5), 0, 0, 2 * PI); c.fill(); } }
  // ovi
  const [dx, dy, dw, dhh] = TALO.ovi; c.fillStyle = autio ? '#171518' : '#EADFC9'; c.fillRect(X(dx - 0.008), Y(dy - 0.01), X(dw + 0.016), Y(dhh + 0.012));
  if (autio) { c.fillStyle = '#0B0A0D'; c.fillRect(X(dx), Y(dy), X(dw), Y(dhh)); c.save(); c.translate(X(dx + 0.01), Y(dy + dhh)); c.transform(1, -0.12, 0, 1, 0, 0); c.fillStyle = '#4C4744'; c.fillRect(0, -Y(dhh * 0.94), X(dw * 0.55), Y(dhh * 0.94)); for (let i = 0; i < 4; i++) { c.fillStyle = al('#1B1818', 0.7); c.fillRect(X(dw * 0.55) * i / 4, -Y(dhh * 0.94), 2.5, Y(dhh * 0.94)); } c.restore(); }
  else { c.fillStyle = lg(c, X(dx), 0, X(dx + dw), 0, [[0, '#3F6A78'], [1, '#294A57']]); c.fillRect(X(dx), Y(dy), X(dw), Y(dhh)); for (const [a, b] of [[0.12, 0.08], [0.12, 0.54]]) { c.strokeStyle = al('#17303A', 0.8); c.lineWidth = w * 0.0022; c.strokeRect(X(dx + dw * a), Y(dy + dhh * b), X(dw * 0.76), Y(dhh * 0.36)); } c.fillStyle = '#E0B760'; c.beginPath(); c.arc(X(dx + dw * 0.86), Y(dy + dhh * 0.53), w * 0.0042, 0, 2 * PI); c.fill(); }
  // ikkunat (pimeät)
  TALO.ikkunat.forEach(([x, y, iw, ih], i) => {
    const kehys = autio ? '#837D7A' : '#F3EBDC'; c.fillStyle = kehys; c.fillRect(X(x - 0.011), Y(y - 0.013), X(iw + 0.022), Y(ih + 0.028)); c.fillStyle = al('#000000', 0.25); c.fillRect(X(x - 0.011), Y(y + ih + 0.012), X(iw + 0.022), Y(0.004));
    c.fillStyle = autio ? '#0A0C12' : lg(c, X(x), Y(y), X(x + iw), Y(y + ih), [[0, '#2B3B5C'], [0.5, '#17223B'], [1, '#0E1628']]); c.fillRect(X(x), Y(y), X(iw), Y(ih)); c.fillStyle = kehys;
    if (!autio || i !== 1) { c.fillRect(X(x + iw / 2 - 0.0028), Y(y), X(0.0056), Y(ih)); c.fillRect(X(x), Y(y + ih * 0.42), X(iw), Y(0.006)); } else { c.save(); c.translate(X(x + iw / 2), Y(y + ih / 2)); c.rotate(0.16); c.fillStyle = '#615B57'; c.fillRect(-X(iw * 0.7), -Y(0.012), X(iw * 1.4), Y(0.024)); c.rotate(-0.5); c.fillStyle = '#544F4C'; c.fillRect(-X(iw * 0.66), -Y(0.01), X(iw * 1.32), Y(0.022)); c.restore(); }
  });
  // katto: lape edessä, harja, räystäät; talvella paksu lumi
  const harja = [], rays = []; for (let i = 0; i <= 14; i++) { const u = i / 14, p = Math.sin(PI * u) * painuma * (autio ? 1 + 0.3 * Math.sin(7 * u) : 1); harja.push([X(S.harjaX0 + (S.harjaX - S.harjaX0) * u), Y(S.harjaY + p)]); rays.push([X(0.055 + (S.x1 + 0.035 - 0.055) * u), Y(S.y0 + 0.012 + p * 0.5)]); }
  const lape = [...harja, ...rays.slice().reverse()];
  c.fillStyle = al('#0D0A0C', 0.5); polku(c, rays.map(([x, y]) => [x, y + h * 0.03]).concat(rays.slice().reverse())); c.fill();
  polku(c, lape); c.fillStyle = kesa ? lg(c, 0, Y(S.harjaY), 0, Y(S.y0), [[0, '#8C7A66'], [1, '#6A5747']]) : '#8FA3C4'; c.fill();
  if (kesa) { c.save(); polku(c, lape); c.clip(); for (let i = 0; i < 15; i++) for (let q = 0; q < 44; q++) { const u = (q + (i % 2) * 0.5) / 44, v = i / 15, x = (S.harjaX0 + (S.harjaX - S.harjaX0) * u) * (1 - v) + (0.055 + (S.x1 - 0.02) * u) * v, y = S.harjaY + (S.y0 + 0.015 - S.harjaY) * v; c.fillStyle = sek('#6D5B4B', '#A58F76', R()); c.fillRect(X(x), Y(y), X(0.0155), Y(0.026)); c.fillStyle = al('#241A14', 0.45); c.fillRect(X(x), Y(y + 0.0225), X(0.0155), Y(0.0035)); } for (let i = 0; i < 90; i++) { c.fillStyle = al('#6F9440', 0.35 * R()); c.beginPath(); c.ellipse(X(0.1 + 0.65 * R()), Y(0.25 + 0.25 * R()), X(0.02 * R()), Y(0.008), 0, 0, 2 * PI); c.fill(); } c.restore(); }
  else {
    const pak = autio ? 0.055 : 0.042, yla = harja.map(([x, y], i) => [x, y - Y(pak * (0.75 + 0.18 * Math.sin(i * 1.7) + (autio ? 0.25 * Math.sin(i * 0.9) : 0)))]), ala = rays.map(([x, y], i) => [x + (i ? 0 : -X(0.012)), y + Y(0.012 + 0.010 * Math.sin(i * 2.1) + 0.006 * R())]);
    kaari(c, [...yla, ...ala.slice().reverse()]); c.fillStyle = lg(c, X(0.3), Y(S.harjaY - 0.04), X(0.38), Y(S.y0 + 0.03), [[0, LUMI.valo], [0.35, LUMI.perus], [0.82, '#B7C9E6'], [0.93, LUMI.varjo], [1, LUMI.syva]]); c.fill();
    c.save(); c.clip(); for (let i = 0; i < 26; i++) { c.fillStyle = al(R() < 0.5 ? '#FFFFFF' : '#A9BDDE', 0.16); c.beginPath(); c.ellipse(X(0.08 + 0.66 * R()), Y(0.21 + 0.28 * R()), X(0.05 + 0.08 * R()), Y(0.008 + 0.012 * R()), -0.05, 0, 2 * PI); c.fill(); } c.restore();
    for (let i = 0; i < 30; i++) { const u = R(), x = X(0.06 + (S.x1 - 0.03) * u), y = Y(S.y0 + 0.018), L = Y(0.012 + 0.05 * R() * R() * (autio ? 1.8 : 1)); c.fillStyle = lg(c, 0, y, 0, y + L, [[0, al('#DDEBFF', 0.95)], [1, al('#A9C6EE', 0.5)]]); c.beginPath(); c.moveTo(x - w * 0.0035, y); c.lineTo(x + w * 0.0035, y); c.lineTo(x, y + L); c.fill(); }
  }
  // päädyn räystäslauta ja lumi sen päällä
  const rl = (a, b, p) => { c.strokeStyle = autio ? '#6B6664' : '#EFE6D6'; c.lineWidth = w * 0.013; c.beginPath(); c.moveTo(X(a[0]), Y(a[1])); c.lineTo(X(b[0]), Y(b[1])); c.stroke(); if (!kesa) for (let i = 0; i <= 12; i++) { const u = i / 12; lumipallo(c, X(a[0] + (b[0] - a[0]) * u) + p, Y(a[1] + (b[1] - a[1]) * u) - h * 0.012, w * 0.021, h * 0.0145, Math.atan2(Y(b[1] - a[1]), X(b[0] - a[0]))); } };
  rl([S.harjaX, S.harjaY + 0.012], [S.x2 + 0.03, S.y0 + 0.016], w * 0.004); if (kesa) rl([S.harjaX, S.harjaY + 0.012], [S.x1 + 0.03, S.y0 + 0.02], 0);
  // kivijalka ja portaat
  c.fillStyle = autio ? '#4B4A50' : '#8E8A8C'; c.fillRect(X(S.x0), Y(S.y1 - 0.006), X(S.x1 - S.x0), Y(0.03));
  for (let i = 0; i < 3; i++) { const ex = 0.02 + i * 0.012, y = TALO.ovi[1] + TALO.ovi[3] + i * 0.016; c.fillStyle = lg(c, 0, Y(y), 0, Y(y + 0.017), [[0, autio ? '#7A7471' : '#B79A78'], [0.4, autio ? '#5B5653' : '#8D7152'], [1, '#30241C']]); c.fillRect(X(dx - ex), Y(y), X(dw + 2 * ex), Y(0.018)); }
  if (!kesa) { kaari(c, [[X(0.03), Y(0.87)], [X(0.10), Y(0.785)], [X(0.22), Y(0.80)], [X(0.38), Y(0.792)], [X(0.425), Y(0.835)], [X(0.55), Y(0.838)], [X(0.585), Y(0.796)], [X(0.72), Y(0.79)], [X(0.92), Y(0.765)], [X(0.985), Y(0.85)], [X(0.9), Y(0.90)], [X(0.4), Y(0.91)]]); c.fillStyle = lg(c, 0, Y(0.77), 0, Y(0.9), [[0, LUMI.valo], [0.5, LUMI.perus], [1, '#C4D3EA']]); c.fill(); }
  else for (let i = 0; i < 260; i++) { const x = 0.06 + 0.88 * R(); if (x > 0.43 && x < 0.555) continue; const y = 0.835 - 0.03 * (x > 0.7 ? (x - 0.7) * 3 : 0), L = 0.03 + 0.05 * R(); c.strokeStyle = sek('#3F6B2A', '#9CC24B', R()); c.lineWidth = w * 0.0022; c.beginPath(); c.moveTo(X(x), Y(y + 0.02)); c.quadraticCurveTo(X(x), Y(y - L * 0.5), X(x + (R() - 0.5) * 0.02), Y(y - L)); c.stroke(); }
}
// valaistu ikkuna i (sama kuva-ala kuin talo): lämmin sisus, verhot, kynttilä; reunat hehkuvat
export function taloIkkuna(c, w, h, i, o = {}) {
  const [x, y, iw, ih] = TALO.ikkunat[i], X = x * w, Y = y * h, W = iw * w, H = ih * h, k = o.kehys || '#F6E9CF';
  c.fillStyle = rg(c, X + W / 2, Y + H * 0.62, 0, H * 0.95, [[0, '#FFF3C8'], [0.35, '#FFD27C'], [0.8, '#F2A245'], [1, '#C9702B']]); c.fillRect(X, Y, W, H);
  c.fillStyle = al('#FFF0CF', 0.75); for (const s of [0, 1]) { c.beginPath(); c.moveTo(X + s * W, Y); c.quadraticCurveTo(X + W * (s ? 0.62 : 0.38), Y + H * 0.25, X + W * (s ? 0.93 : 0.07), Y + H * 0.92); c.lineTo(X + s * W, Y + H); c.fill(); }
  c.fillStyle = '#FFFBEA'; c.beginPath(); c.ellipse(X + W * 0.5, Y + H * 0.66, W * 0.035, H * 0.075, 0, 0, 2 * PI); c.fill(); c.fillStyle = '#E8D9B8'; c.fillRect(X + W * 0.475, Y + H * 0.74, W * 0.05, H * 0.26);
  c.fillStyle = k; c.fillRect(X + W / 2 - w * 0.0028, Y, w * 0.0056, H); c.fillRect(X, Y + H * 0.42, W, h * 0.006);
}

// ---- takaseinä: taivaan edessä vaarat, metsänranta, järvi; painettu kuva pallon takaseinällä ----
export function takaseina(c, w, h, o = {}) {
  const R = rnd(o.siemen ?? 5), kesa = o.kesa, V = o.vari || (kesa ? ['#A9C6D8', '#7FA9B4', '#4F8573', '#2F6249'] : ['#A9BCDD', '#8299C6', '#5C76A8', '#38527F']);
  const jarvi = o.jarvi ?? 0.80;
  for (let k = 0; k < 4; k++) {
    const y0 = h * (0.40 + 0.115 * k), a = h * (0.085 - 0.014 * k), ps = [[0, h]]; for (let i = 0; i <= 160; i++) { const x = i / 160; let y = y0 - a * (Math.sin(x * (4.1 + k) + k * 2.3) + 0.55 * Math.sin(x * (9.7 + 2 * k) + k)) ; ps.push([x * w, y]); } ps.push([w, h]);
    polku(c, ps); c.fillStyle = lg(c, 0, y0 - a, 0, y0 + h * 0.2, [[0, V[k]], [1, sek(V[k], kesa ? '#E4EFD9' : '#DCE6F6', 0.5)]]); c.fill();
    if (k >= 1) { const tih = [0, 260, 340, 420][k], kor = h * [0, 0.018, 0.034, 0.062][k]; for (let i = 0; i < tih; i++) { const x = (i + R()) / tih, idx = Math.min(159, Math.floor(x * 160)), y = ps[idx + 1][1] + h * 0.012, H = kor * (0.6 + 0.8 * R()), lv = H * 0.20; c.fillStyle = sek(V[k], kesa ? '#17382B' : '#1E3358', 0.35 + 0.25 * R()); c.beginPath(); c.moveTo(x * w, y - H); c.lineTo(x * w + lv, y + 2); c.lineTo(x * w - lv, y + 2); c.fill();
      if (!kesa && R() < 0.85) { c.strokeStyle = al('#E8F0FC', 0.55); c.lineWidth = Math.max(1, H * 0.05); for (const f of [0.35, 0.6, 0.82]) { c.beginPath(); c.moveTo(x * w - lv * f * 0.8, y - H * (1 - f)); c.lineTo(x * w + lv * f * 0.2, y - H * (1 - f) - H * 0.03); c.stroke(); } } } }
  }
  // järvi ja heijastukset
  const jy = h * jarvi, g = kesa ? [[0, '#D7E9EC'], [0.4, '#8FC0CC'], [1, '#3F8193']] : [[0, '#E9F0FB'], [0.5, '#C3D2EA'], [1, '#A3B7DA']]; c.fillStyle = lg(c, 0, jy, 0, h, g); c.fillRect(0, jy, w, h - jy);
  for (let i = 0; i < 240; i++) { const y = jy + (h - jy) * Math.pow(R(), 1.4), L = w * (0.01 + 0.05 * R()) * (0.4 + (y - jy) / (h - jy)); c.fillStyle = al(kesa ? (R() < 0.6 ? '#F4FBF4' : '#2F6E78') : (R() < 0.6 ? '#FFFFFF' : '#8FA6CF'), 0.10 + 0.25 * R()); c.fillRect(R() * w, y, L, h * 0.0022); }
}

// ---- maa ylhäältä (x0..x1 vaaka, z ylöspäin): talvi, autio tai kesä ----
export function maa(c, w, h, o = {}) {
  const R = rnd(o.siemen ?? 9), kesa = o.kesa; c.fillStyle = kesa ? '#6E9A3B' : '#E4ECF8'; c.fillRect(0, 0, w, h);
  for (let i = 0; i < (kesa ? 420 : 260); i++) { const x = R() * w, y = R() * h, r = w * (0.02 + 0.09 * R()); c.fillStyle = rg(c, x, y, 0, r, [[0, al(kesa ? ['#8DB548', '#4F7D30', '#B5C95A', '#3F6A2C'][i % 4] : ['#FFFFFF', '#B9CAE6', '#F3F7FE', '#A6BADB'][i % 4], 0.34)], [1, al('#FFFFFF', 0)]]); c.save(); c.translate(x, y); c.scale(2.2, 1); c.translate(-x, -y); c.beginPath(); c.arc(x, y, r, 0, 2 * PI); c.fill(); c.restore(); }
  if (kesa) { for (let i = 0; i < 52000; i++) { const x = R() * w, y = R() * h; c.strokeStyle = al(['#A9C85A', '#4C7A2C', '#7FA843', '#D2DB78'][i % 4], 0.5); c.lineWidth = 1.3; c.beginPath(); c.moveTo(x, y); c.lineTo(x + (R() - 0.5) * 5, y - 5 - 11 * R()); c.stroke(); } for (let i = 0; i < 2600; i++) { c.fillStyle = ['#FFFFFF', '#FFF6C9', '#F7D95B', '#C9B6F0'][Math.floor(R() * 4)]; c.beginPath(); c.arc(R() * w, R() * h, 1.6 + 2.2 * R(), 0, 2 * PI); c.fill(); } }
  else for (let i = 0; i < 900; i++) { const x = R() * w, y = R() * h; c.strokeStyle = al(R() < 0.5 ? '#FFFFFF' : '#9DB3D8', 0.16); c.lineWidth = 2 + 3 * R(); c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + w * 0.02, y - 6 * R(), x + w * (0.03 + 0.03 * R()), y + 3); c.stroke(); }
  (o.lisa || (() => {}))(c, w, h);
}
export function jalanjalki(c, x, y, L, kul, vari = '#8297C2') { c.save(); c.translate(x, y); c.rotate(kul); c.fillStyle = vari; c.globalAlpha = 0.85; c.beginPath(); c.ellipse(0, 0, L * 0.5, L * 0.21, 0, 0, 2 * PI); c.fill(); c.fillStyle = '#5F76A6'; c.globalAlpha = 0.6; c.beginPath(); c.ellipse(-L * 0.05, L * 0.04, L * 0.38, L * 0.13, 0, 0, 2 * PI); c.fill(); c.fillStyle = '#FFFFFF'; c.globalAlpha = 0.6; c.beginPath(); c.ellipse(0, -L * 0.22, L * 0.45, L * 0.06, 0, 0, 2 * PI); c.fill(); c.restore(); }

// ---- etualan kinos (kuvataso): pehmeä aalto, valo reunalla ----
export function kinos(c, w, h, o = {}) {
  const R = rnd(o.siemen ?? 2), n = 12, ps = [[0, h + 20]]; for (let i = 0; i <= n; i++) { const u = i / n, e = 1 - (1 - Math.sin(PI * u)) ** 2.2; ps.push([w * u, h * (1 - (0.72 - 0.20 * Math.sin(i * 0.95 + (o.siemen ?? 2)) - 0.08 * R()) * e)]); } ps.push([w, h + 20]);   // laskee molemmissa päissä maahan
  kaari(c, ps); c.fillStyle = lg(c, 0, h * 0.05, 0, h, [[0, LUMI.valo], [0.3, LUMI.perus], [0.75, LUMI.varjo], [1, LUMI.syva]]); c.fill(); c.save(); c.clip(); for (let i = 0; i < 40; i++) { c.fillStyle = al(i % 2 ? '#FFFFFF' : '#8CA3CC', 0.13); c.beginPath(); c.ellipse(R() * w, h * (0.4 + 0.6 * R()), w * (0.05 + 0.1 * R()), h * 0.05, 0, 0, 2 * PI); c.fill(); } c.restore();
}

// ---- pöytä, liina, lyhty ----
export function poyta(c, w, h, o = {}) {
  const kesa = o.kesa, X = (v) => v * w, Y = (v) => v * h; c.fillStyle = '#4B3222'; for (const x of [0.12, 0.82]) { c.save(); c.translate(X(x), Y(0.35)); c.fillRect(0, 0, X(0.045), Y(0.62)); c.restore(); }
  c.fillStyle = lg(c, 0, Y(0.16), 0, Y(0.78), [[0, '#F7F4EC'], [0.5, '#E2DED6'], [1, '#B3B4C2']]); c.beginPath(); c.moveTo(X(0.03), Y(0.24)); c.lineTo(X(0.97), Y(0.24)); c.lineTo(X(0.955), Y(0.70)); for (let i = 0; i <= 10; i++) { const u = 0.955 - 0.91 * i / 10; c.quadraticCurveTo(X(u + 0.045), Y(i % 2 ? 0.78 : 0.66), X(u), Y(0.72)); } c.closePath(); c.fill();
  c.strokeStyle = al('#8E94AD', 0.35); c.lineWidth = w * 0.006; for (let i = 1; i < 11; i++) { c.beginPath(); c.moveTo(X(0.04 + 0.087 * i), Y(0.29)); c.quadraticCurveTo(X(0.035 + 0.087 * i), Y(0.5), X(0.045 + 0.086 * i), Y(0.70)); c.stroke(); }
  c.fillStyle = lg(c, 0, Y(0.12), 0, Y(0.28), [[0, '#FFFFFF'], [1, '#E6E4E0']]); c.beginPath(); c.moveTo(X(0.10), Y(0.13)); c.lineTo(X(0.90), Y(0.13)); c.lineTo(X(0.975), Y(0.25)); c.lineTo(X(0.025), Y(0.25)); c.closePath(); c.fill();
  c.strokeStyle = al('#4F78B0', 0.8); c.lineWidth = h * 0.012; c.beginPath(); c.moveTo(X(0.045), Y(0.62)); c.lineTo(X(0.955), Y(0.62)); c.stroke();
  for (const [x, s] of [[0.115, 1], [0.34, 1], [0.545, 0.9], [0.735, 1]]) { c.fillStyle = '#C9D4E6'; c.beginPath(); c.ellipse(X(x), Y(0.20), X(0.052 * s), Y(0.024 * s), 0, 0, 2 * PI); c.fill(); c.fillStyle = '#FBFCFF'; c.beginPath(); c.ellipse(X(x), Y(0.192), X(0.048 * s), Y(0.021 * s), 0, 0, 2 * PI); c.fill(); c.strokeStyle = '#5C86C0'; c.lineWidth = h * 0.004; c.beginPath(); c.ellipse(X(x), Y(0.192), X(0.034 * s), Y(0.014 * s), 0, 0, 2 * PI); c.stroke(); if (!kesa) lumipallo(c, X(x), Y(0.183), X(0.028 * s), Y(0.014)); else { c.fillStyle = ['#C98A3C', '#E6C35A', '#7A3E5C', '#C98A3C'][Math.round(x * 5) % 4]; c.beginPath(); c.ellipse(X(x), Y(0.180), X(0.024 * s), Y(0.014), 0, 0, 2 * PI); c.fill(); } }
}
export function lyhty(c, w, h) {   // myrskylyhty: musta kehikko, lasi, liekki
  const X = (v) => v * w, Y = (v) => v * h; c.strokeStyle = '#2B2D33'; c.lineWidth = w * 0.035; c.beginPath(); c.arc(X(0.5), Y(0.22), X(0.2), PI, 2 * PI); c.stroke();
  c.fillStyle = '#2E3037'; c.beginPath(); c.moveTo(X(0.28), Y(0.32)); c.lineTo(X(0.72), Y(0.32)); c.lineTo(X(0.60), Y(0.20)); c.lineTo(X(0.40), Y(0.20)); c.fill();
  c.fillStyle = rg(c, X(0.5), Y(0.62), 0, X(0.36), [[0, '#FFF6D2'], [0.4, '#FFD98A'], [1, '#E89A3E']]); c.beginPath(); c.moveTo(X(0.31), Y(0.32)); c.quadraticCurveTo(X(0.18), Y(0.58), X(0.30), Y(0.84)); c.lineTo(X(0.70), Y(0.84)); c.quadraticCurveTo(X(0.82), Y(0.58), X(0.69), Y(0.32)); c.fill();
  c.fillStyle = '#FFFFF4'; c.beginPath(); c.ellipse(X(0.5), Y(0.62), X(0.055), Y(0.11), 0, 0, 2 * PI); c.fill(); c.fillStyle = '#2B2D33'; c.fillRect(X(0.26), Y(0.83), X(0.48), Y(0.10)); c.fillRect(X(0.20), Y(0.93), X(0.60), Y(0.05)); c.strokeStyle = al('#2B2D33', 0.9); c.lineWidth = w * 0.022; for (const s of [-1, 1]) { c.beginPath(); c.moveTo(X(0.5 + s * 0.20), Y(0.32)); c.quadraticCurveTo(X(0.5 + s * 0.35), Y(0.58), X(0.5 + s * 0.22), Y(0.84)); c.stroke(); }
}

// ------------------------------------------------------------------------------------------------------------------
// POSLIINIPERHE: ylävartalot pöydän takana. osa 'keho' | 'paa' (kesällä pää kääntyy omana tasonaan). Kuva-ala 900 x 1125.
// ------------------------------------------------------------------------------------------------------------------
export const PERHE = {
  isa: { tukka: '#5B5148', tukkaV: '#7E7266', takki: '#5E6B62', takkiV: '#8C9A8C', kaulus: '#E9E2D2', parta: true, lev: 1.12, kork: 0.86, iho: '#F1D9C4' },
  aiti: { tukka: '#8A5E3A', tukkaV: '#BC8B58', takki: '#3E5E8E', takkiV: '#6E90C0', kaulus: '#F6F1E6', huivi: '#EFE9DA', lev: 0.98, kork: 0.81, iho: '#F6E1D0' },
  han: { tukka: '#C99A3A', tukkaV: '#F0CD74', takki: '#2F5F93', takkiV: '#5F93C8', kaulus: '#A9A7AE', lev: 1.02, kork: 0.84, iho: '#F3D8C2', huiviK: true },
  sisko: { tukka: '#D9B566', tukkaV: '#F3DC9C', takki: '#E9E4D8', takkiV: '#FFFFFF', kaulus: '#7FA3CF', letit: true, lev: 0.74, kork: 0.66, iho: '#F9E6D8' },
};
export function posliini(c, w, h, kuka, osa = 'keho', o = {}) {
  const F = PERHE[kuka], cx = w * 0.5, s = F.lev, py = h * (1 - 0.80 * F.kork), r = w * 0.155 * (kuka === 'sisko' ? 0.98 : 1.0), kaulaY = py + r * 1.15, ol = kaulaY + r * 0.55, ow = w * 0.31 * s;
  const kiilto = (x, y, a, b, k, v = 0.55) => { c.save(); c.translate(x, y); c.rotate(k); c.scale(a, b); c.fillStyle = rg(c, 0, 0, 0, 1, [[0, `rgba(255,255,255,${v})`], [0.5, `rgba(255,255,255,${v * 0.6})`], [1, 'rgba(255,255,255,0)']]); c.beginPath(); c.arc(0, 0, 1, 0, 2 * PI); c.fill(); c.restore(); };
  if (osa === 'keho') {
    const ala = h * 0.985, runko = [[cx - r * 0.45, kaulaY - r * 0.25], [cx + r * 0.45, kaulaY - r * 0.25], [cx + ow * 0.62, ol - r * 0.02], [cx + ow * 0.98, ol + r * 0.62], [cx + ow * 1.10, h * 0.80], [cx + ow * 1.02, ala], [cx - ow * 1.02, ala], [cx - ow * 1.10, h * 0.80], [cx - ow * 0.98, ol + r * 0.62], [cx - ow * 0.62, ol - r * 0.02]];
    c.fillStyle = lg(c, cx - ow, ol, cx + ow, ol, [[0, F.takki], [0.3, F.takkiV], [0.62, F.takki], [1, sek(F.takki, '#1A2236', 0.5)]]); kaari(c, runko); c.fill();
    c.save(); kaari(c, runko); c.clip(); c.fillStyle = lg(c, 0, ol, 0, ala, [[0, 'rgba(255,255,255,0.10)'], [1, al('#101828', 0.42)]]); c.fillRect(0, 0, w, h);
    c.strokeStyle = al('#101828', 0.28); c.lineWidth = w * 0.006; for (const q of [-1, 1]) { c.beginPath(); c.moveTo(cx + q * ow * 0.60, ol + r * 1.0); c.quadraticCurveTo(cx + q * ow * 0.50, h * 0.72, cx + q * ow * 0.62, h * 0.90); c.stroke(); }
    if (kuka === 'isa') { c.fillStyle = F.kaulus; polku(c, [[cx - r * 0.34, kaulaY], [cx + r * 0.34, kaulaY], [cx, ol + r * 1.7]]); c.fill(); c.strokeStyle = al('#101828', 0.5); c.lineWidth = w * 0.007; c.beginPath(); c.moveTo(cx, ol + r * 1.7); c.lineTo(cx, ala); c.stroke(); for (const v of [0.68, 0.79, 0.9]) { c.fillStyle = '#D9B66A'; c.beginPath(); c.arc(cx + r * 0.16, h * v, w * 0.0095, 0, 2 * PI); c.fill(); } }
    if (F.huiviK) { c.fillStyle = lg(c, cx - r, 0, cx + r, 0, [[0, '#8C8A94'], [0.4, '#D3D1D6'], [1, '#6F6D78']]); c.beginPath(); c.ellipse(cx, ol + r * 0.10, r * 0.92, r * 0.42, 0, 0, 2 * PI); c.fill(); c.fillRect(cx - r * 0.42, ol + r * 0.2, r * 0.44, r * 1.7); c.strokeStyle = al('#101828', 0.5); c.lineWidth = w * 0.006; c.beginPath(); c.moveTo(cx + r * 0.16, ol + r * 0.5); c.lineTo(cx + r * 0.16, ala); c.stroke(); }
    if (kuka === 'sisko') { c.fillStyle = F.kaulus; for (let i = 0; i < 9; i++) { const u = i / 8, x = cx - r * 0.75 + 1.5 * r * u, y = ol + r * 0.42 * Math.sin(PI * u) - r * 0.05; c.beginPath(); c.arc(x, y, r * 0.16, 0, 2 * PI); c.fill(); } c.strokeStyle = '#7FA3CF'; c.lineWidth = w * 0.008; for (const v of [0.72, 0.76]) { c.beginPath(); c.moveTo(cx - ow, h * v); c.quadraticCurveTo(cx, h * (v + 0.03), cx + ow, h * v); c.stroke(); } }
    c.restore();
    // kädet lepäävät pöydän reunalla
    const kp = (q, y) => { const x = cx + q * ow * 0.42; c.fillStyle = lg(c, x - ow * 0.4, 0, x + ow * 0.4, 0, [[0, F.takki], [0.4, F.takkiV], [1, sek(F.takki, '#1A2236', 0.4)]]); kaari(c, [[cx + q * ow * 1.06, h * 0.80], [cx + q * ow * 0.98, h * 0.955], [cx + q * ow * 0.40, h * 0.975], [cx + q * ow * 0.34, h * 0.905], [cx + q * ow * 0.80, h * 0.86]]); c.fill(); const g = rg(c, cx + q * ow * 0.26, y, 0, r * 0.42, [[0, '#FFFDF9'], [0.5, F.iho], [1, sek(F.iho, '#A9788A', 0.4)]], cx + q * ow * 0.26 - r * 0.1, y - r * 0.14); c.fillStyle = g; c.beginPath(); c.ellipse(cx + q * ow * 0.26, y, r * 0.36, r * 0.19, q * 0.12, 0, 2 * PI); c.fill(); c.strokeStyle = al('#A47566', 0.45); c.lineWidth = w * 0.0032; for (let i = 0; i < 3; i++) { const fx = cx + q * ow * 0.26 - q * r * (0.08 + 0.09 * i); c.beginPath(); c.moveTo(fx, y - r * 0.06); c.lineTo(fx - q * r * 0.05, y + r * 0.13); c.stroke(); } };
    kp(-1, h * 0.945); kp(1, h * 0.945);
    if (F.huivi) { c.fillStyle = lg(c, cx - ow, 0, cx + ow, 0, [[0, '#CFC7B8'], [0.35, '#FFFDF6'], [1, '#B7B0A8']]); kaari(c, [[cx - r * 0.62, kaulaY - r * 0.05], [cx + r * 0.62, kaulaY - r * 0.05], [cx + ow * 0.94, ol + r * 0.70], [cx + ow * 0.40, ol + r * 1.05], [cx, ol + r * 1.85], [cx - ow * 0.40, ol + r * 1.05], [cx - ow * 0.94, ol + r * 0.70]]); c.fill(); c.strokeStyle = al('#4F78B0', 0.7); c.lineWidth = w * 0.006; c.beginPath(); c.moveTo(cx - ow * 0.86, ol + r * 0.66); c.quadraticCurveTo(cx - ow * 0.2, ol + r * 0.95, cx, ol + r * 1.68); c.quadraticCurveTo(cx + ow * 0.2, ol + r * 0.95, cx + ow * 0.86, ol + r * 0.66); c.stroke(); }
    c.fillStyle = lg(c, cx - r * 0.4, 0, cx + r * 0.4, 0, [[0, F.iho], [0.5, '#FFF6EE'], [1, sek(F.iho, '#94697A', 0.45)]]); c.fillRect(cx - r * 0.30, py + r * 0.6, r * 0.60, r * 0.72);
    kiilto(cx - ow * 0.55, ol + r * 0.62, r * 0.42, r * 0.16, -0.5, 0.7); kiilto(cx + ow * 0.72, h * 0.72, r * 0.10, r * 0.7, 0.05, 0.25);
    return;
  }
  // pää: x = kääntö -1..1 (piirteet siirtyvät pallon pinnalla)
  const k = o.kaanto ?? 0, dx = k * r * 0.42, sil = o.silmat ?? 1;
  if (F.letit) for (const q of [-1, 1]) for (let i = 0; i < 7; i++) { const x = cx + q * r * (0.94 + 0.10 * Math.sin(i * 0.5)), y = py + r * (0.35 + 0.27 * i); c.fillStyle = rg(c, x, y, 0, r * 0.22, [[0, F.tukkaV], [0.6, F.tukka], [1, sek(F.tukka, '#5A3B1C', 0.6)]], x - r * 0.05, y - r * 0.06); c.beginPath(); c.ellipse(x, y, r * (0.19 - 0.008 * i), r * 0.17, q * 0.3, 0, 2 * PI); c.fill(); if (i === 6) { c.fillStyle = '#7FA3CF'; c.beginPath(); c.ellipse(x, y + r * 0.18, r * 0.16, r * 0.08, 0, 0, 2 * PI); c.fill(); } }
  c.fillStyle = rg(c, cx, py, 0, r * 1.16, [[0, F.tukkaV], [0.55, F.tukka], [1, sek(F.tukka, '#1E1410', 0.55)]], cx - r * 0.35, py - r * 0.6); c.beginPath(); c.ellipse(cx, py - r * 0.06, r * 1.07, r * 1.13, 0, 0, 2 * PI); c.fill();
  if (kuka === 'aiti') { c.beginPath(); c.arc(cx - dx * 0.5, py - r * 1.10, r * 0.40, 0, 2 * PI); c.fill(); }
  const kasv = [[cx + dx * 0.6 - r * 0.78, py - r * 0.18], [cx + dx * 0.6 - r * 0.40, py - r * 0.62], [cx + dx * 0.6 + r * 0.10, py - r * 0.70], [cx + dx * 0.6 + r * 0.56, py - r * 0.52], [cx + dx * 0.6 + r * 0.80, py - r * 0.10], [cx + dx * 0.6 + r * 0.72, py + r * 0.42], [cx + dx * 0.6 + r * 0.34, py + r * 0.90], [cx + dx * 0.6 - r * 0.02, py + r * 1.0], [cx + dx * 0.6 - r * 0.36, py + r * 0.88], [cx + dx * 0.6 - r * 0.73, py + r * 0.40]];
  c.fillStyle = rg(c, cx + dx, py + r * 0.1, 0, r * 1.15, [[0, '#FFFBF6'], [0.5, F.iho], [0.88, sek(F.iho, '#C48F92', 0.35)], [1, sek(F.iho, '#7C5C80', 0.5)]], cx + dx - r * 0.28, py - r * 0.18); kaari(c, kasv); c.fill();
  const fx = cx + dx * 1.5;
  for (const q of [-1, 1]) { const ps = q < 0 ? 1 + k * 0.3 : 1 - k * 0.3, ex = fx + q * r * 0.31 * ps, ey = py + r * 0.10; c.fillStyle = al('#F2A9A0', 0.42); c.save(); c.translate(fx + q * r * 0.44 * ps, py + r * 0.40); c.scale(r * 0.2, r * 0.13); c.fillStyle = rg(c, 0, 0, 0, 1, [[0, al('#EE9C90', 0.55)], [1, al('#EE9C90', 0)]]); c.beginPath(); c.arc(0, 0, 1, 0, 2 * PI); c.fill(); c.restore();
    c.strokeStyle = '#3A2A28'; c.lineWidth = r * 0.045; if (sil > 0.5) { c.fillStyle = '#2A3550'; c.beginPath(); c.ellipse(ex + k * r * 0.05, ey, r * 0.066, r * 0.10, 0, 0, 2 * PI); c.fill(); c.fillStyle = '#FFFFFF'; c.beginPath(); c.arc(ex + k * r * 0.05 - r * 0.02, ey - r * 0.04, r * 0.024, 0, 2 * PI); c.fill(); c.beginPath(); c.arc(ex, ey + r * 0.03, r * 0.145, PI * 1.16, PI * 1.84); c.stroke(); } else { c.beginPath(); c.arc(ex, ey - r * 0.04, r * 0.13, PI * 0.15, PI * 0.85); c.stroke(); }
    c.strokeStyle = al(sek(F.tukka, '#2A1C16', 0.35), 0.85); c.lineWidth = r * 0.04; c.beginPath(); c.arc(ex, ey + r * 0.05, r * 0.32, PI * 1.28, PI * 1.72); c.stroke(); }
  c.strokeStyle = al('#B57E70', 0.65); c.lineWidth = r * 0.032; c.beginPath(); c.moveTo(fx + k * r * 0.12 - r * 0.02, py + r * 0.18); c.quadraticCurveTo(fx + k * r * 0.12 + r * 0.07, py + r * 0.36, fx + k * r * 0.10 - r * 0.03, py + r * 0.38); c.stroke();
  if (F.parta) { c.fillStyle = lg(c, 0, py + r * 0.3, 0, py + r * 1.35, [[0, F.tukka], [0.5, F.tukkaV], [1, F.tukka]]); kaari(c, [[fx - r * 0.76, py + r * 0.16], [fx - r * 0.50, py + r * 0.50], [fx - r * 0.18, py + r * 0.46], [fx, py + r * 0.50], [fx + r * 0.18, py + r * 0.46], [fx + r * 0.50, py + r * 0.50], [fx + r * 0.74, py + r * 0.16], [fx + r * 0.62, py + r * 0.92], [fx + r * 0.05, py + r * 1.36], [fx - r * 0.55, py + r * 0.94]]); c.fill(); c.strokeStyle = al('#3A302A', 0.4); c.lineWidth = r * 0.025; for (let i = -3; i <= 3; i++) { c.beginPath(); c.moveTo(fx + i * r * 0.15, py + r * 0.72); c.quadraticCurveTo(fx + i * r * 0.14, py + r * 0.95, fx + i * r * 0.09, py + r * 1.2); c.stroke(); } }
  c.strokeStyle = '#B4655E'; c.lineWidth = r * 0.055; c.beginPath(); c.arc(fx, py + r * 0.40, r * 0.24, PI * 0.24, PI * 0.76); c.stroke();
  // otsatukka
  c.fillStyle = rg(c, cx, py - r * 0.6, 0, r * 1.1, [[0, F.tukkaV], [0.6, F.tukka], [1, sek(F.tukka, '#1E1410', 0.4)]], cx - r * 0.3, py - r * 0.85);
  if (kuka === 'isa' || kuka === 'han') kaari(c, [[cx - r * 0.98, py - r * 0.05], [cx - r * 0.85, py - r * 0.75], [cx, py - r * 1.14], [cx + r * 0.85, py - r * 0.75], [cx + r * 0.98, py - r * 0.05], [cx + dx * 0.6 + r * 0.66, py - r * 0.42], [cx + dx * 0.6 + r * 0.1, py - r * 0.58], [cx + dx * 0.6 - r * 0.5, py - r * 0.46]]);
  else kaari(c, [[cx - r * 1.02, py + r * 0.18], [cx - r * 0.95, py - r * 0.6], [cx, py - r * 1.14], [cx + r * 0.95, py - r * 0.6], [cx + r * 1.02, py + r * 0.18], [cx + dx * 0.6 + r * 0.74, py - r * 0.22], [cx + dx * 0.6 + r * 0.05, py - r * 0.72], [cx + dx * 0.6 - r * 0.72, py - r * 0.22]]);
  c.fill(); kiilto(cx - r * 0.42, py - r * 0.72, r * 0.30, r * 0.13, -0.55, 0.85); kiilto(cx + dx - r * 0.46, py + r * 0.02, r * 0.10, r * 0.24, 0.2, 0.5);
}
// lumi hartioilla ja päälaella (määrä säädetään alfalla)
export function perheLumi(c, w, h, kuka) { const F = PERHE[kuka], cx = w * 0.5, py = h * (1 - 0.80 * F.kork), r = w * 0.155, ol = py + r * 1.70, ow = w * 0.31 * F.lev; for (const [a, b, d, e] of [[-0.3, 0.02, 0.42, 0.20], [0.28, 0.03, 0.40, 0.18], [0, -0.07, 0.46, 0.24]]) lumipallo(c, cx + a * r * (kuka === 'aiti' ? 0.6 : 1), py - r * ((kuka === 'aiti' ? 1.44 : 1.06) - b), r * d * (kuka === 'aiti' ? 0.7 : 1), r * e, a * 0.6); for (const q of [-1, 1]) { lumipallo(c, cx + q * ow * 0.72, ol + r * 0.22, r * 0.62, r * 0.20, q * 0.42); lumipallo(c, cx + q * ow * 0.52, ol + r * 0.04, r * 0.36, r * 0.15, q * 0.3); } }

// halkeama: haarautuva murtoviiva annetusta pisteestä; pituus 0..1. Palauttaa viivat [[x,y],...]; piirto kahdella vedolla (tumma särmä, kirkas reuna)
export function halkeamat(siemen, n = 6, o = {}) {
  const R = rnd(siemen), out = []; const haara = (x, y, a, L, tas, al0) => { const ps = [[x, y]], m = Math.max(5, Math.round(24 * L)); let k = a; for (let i = 0; i < m; i++) { k = a + (k - a) * 0.6 + (R() - 0.5) * 1.15; const d = L / m; x += Math.cos(k) * d; y += Math.sin(k) * d; ps.push([x, y]); if (tas < 2 && R() < 0.20 && i > 0) haara(x, y, k + (R() < 0.5 ? -1 : 1) * (0.5 + 0.6 * R()), L * (0.25 + 0.3 * R()) * (1 - i / m * 0.5), tas + 1, al0 + (1 - al0) * (i + 1) / m * 0.9); } out.push({ ps, tas, alku: al0 }); };
  for (let i = 0; i < n; i++) haara(o.x ?? 0, o.y ?? 0, (o.kulma ?? 0) + (o.levitys ?? 2 * PI) * ((i + 0.25 + 0.5 * R()) / n - 0.5 * (o.levitys ? 1 : 0)), (o.pituus ?? 1) * (0.6 + 0.5 * R()), 0, 0); return out;
}
// lasin särö: suorat, hieman taittuvat säteet yhdestä iskupisteestä, sivuviiltoja ja säteitä yhdistäviä kaaria (sama rakenne kuin halkeamat())
export function lasisaro(siemen, n, o = {}) {
  const R = rnd(siemen), H = [], a0 = o.a0 ?? 0, a1 = o.a1 ?? 2 * PI, L = o.pituus ?? 0.5, sateet = [];
  for (let i = 0; i < n; i++) { let a = a0 + (a1 - a0) * (i + 0.15 + 0.7 * R()) / n; const l = L * (0.6 + 0.4 * R()), m = 9, ps = [[o.x, o.y]]; for (let k = 0; k < m; k++) { a += (R() - 0.5) * 0.20; const [x, y] = ps[k]; ps.push([x + Math.cos(a) * l / m, y + Math.sin(a) * l / m]); } H.push({ ps, tas: 0, alku: 0 }); sateet.push(ps);
    for (let q = 0; q < 2; q++) { const k = 2 + Math.floor(R() * (m - 3)), b = a + (R() < 0.5 ? -1 : 1) * (0.45 + 0.5 * R()), ll = l * (0.12 + 0.22 * R()), [x, y] = ps[k]; H.push({ ps: [[x, y], [x + Math.cos(b) * ll * 0.5, y + Math.sin(b) * ll * 0.5], [x + Math.cos(b + 0.12) * ll, y + Math.sin(b + 0.12) * ll]], tas: 1, alku: k / m }); } }
  for (let i = 0; i + 1 < n; i++) for (const k of [3, 6]) if (R() < 0.62) { const p = sateet[i][k], q = sateet[i + 1][Math.max(2, k - 1 + Math.floor(R() * 2))], c = [(p[0] + q[0]) / 2 + (p[0] - o.x) * 0.06, (p[1] + q[1]) / 2 + (p[1] - o.y) * 0.06]; H.push({ ps: [p, c, q], tas: 2, alku: Math.min(0.9, k / 9 + 0.05) }); }
  return H;
}
export function piirraHalkeamat(c, H, k, sx, sy, lev, tumma = '#1B2438', vaalea = '#FFFFFF', av = 0.8) {
  for (const { ps, tas, alku } of H) { const u = Math.min(1, Math.max(0, (k - alku) / (1 - alku + 1e-6))); if (u <= 0) continue; const m = (ps.length - 1) * u, q = []; for (let i = 0; i <= Math.floor(m); i++) q.push(ps[i]); const f = m - Math.floor(m); if (f > 0 && Math.floor(m) + 1 < ps.length) { const a = ps[Math.floor(m)], b = ps[Math.floor(m) + 1]; q.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]); } if (q.length < 2) continue;
    const L = lev * [1, 0.6, 0.4][tas]; for (const [d, v, w, a] of [[0, tumma, L, 1], [L * 0.55, vaalea, L * 0.4, av]]) { c.strokeStyle = v; c.globalAlpha = a; c.lineWidth = w; c.beginPath(); q.forEach(([x, y], i) => (i ? c.lineTo(x * sx + d, y * sy + d) : c.moveTo(x * sx + d, y * sy + d))); c.stroke(); } c.globalAlpha = 1; }
}

// ------------------------------------------------------------------------------------------------------------------
// KÄDET (oma näkökulma): kuva-ala 2400 x 2000, kuulan keski (1200, 860), säde 600. osa 'taka' = sormet kuulan takana, 'etu' = peukalo, kämmen, hiha.
// ------------------------------------------------------------------------------------------------------------------
export const KADET = { w: 2400, h: 2700, cx: 1200, cy: 860, r: 600 };
export function kadet(c, osa, o = {}) {
  const K = KADET, iho = '#E9BE9C', ihoV = '#FBE0C6', ihoT = '#A66E58', ihoS = '#6E4448', pur = o.puristus ?? 0;
  const P = (a, d) => [K.cx + Math.cos(a) * d, K.cy - Math.sin(a) * d];          // napakoordinaatti kuulan keskestä (kulma rad, etäisyys px)
  const sormi = (ps, l0, l1, kynsi, tyvi = 0) => {   // sormi keskiviivasta ps ja leveyksistä; tilavuus kolmella vedolla
    const n = 26, pt = (u) => { const m = (ps.length - 1) * u, i = Math.min(ps.length - 2, Math.floor(m)), f = m - i, q = (j) => ps[Math.min(ps.length - 1, Math.max(0, j))], a = q(i - 1), b = q(i), d = q(i + 1), e = q(i + 2); return [0, 1].map((z) => 0.5 * (2 * b[z] + (d[z] - a[z]) * f + (2 * a[z] - 5 * b[z] + 4 * d[z] - e[z]) * f * f + (3 * b[z] - a[z] - 3 * d[z] + e[z]) * f * f * f)); };
    const V = [], O = []; for (let i = 0; i <= n; i++) { const u = i / n, [x, y] = pt(u), [x2, y2] = pt(Math.min(1, u + 0.01)), [x1, y1] = pt(Math.max(0, u - 0.01)), t = Math.atan2(y2 - y1, x2 - x1), L = (l0 + (l1 - l0) * u) * (1 + 0.07 * Math.exp(-(((u - 0.52) / 0.09) ** 2))) * (u > 0.88 ? Math.sqrt(Math.max(0, 1 - ((u - 0.88) / 0.12) ** 2)) * 0.98 + 0.02 : 1); V.push([x + Math.sin(t) * L, y - Math.cos(t) * L]); O.unshift([x - Math.sin(t) * L, y + Math.cos(t) * L]); }
    const muoto = () => polku(c, [...V, ...O]); c.save(); muoto(); c.clip(); c.fillStyle = iho; c.fillRect(0, 0, K.w, K.h);
    const veto = (d, L, v) => { c.strokeStyle = v; c.lineWidth = L; c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath(); for (let i = 0; i <= n; i++) { const [x, y] = pt(i / n); i ? c.lineTo(x + d[0], y + d[1]) : c.moveTo(x + d[0], y + d[1]); } c.stroke(); };
    c.filter = `blur(${l0 * 0.28}px)`; c.fillStyle = ihoT; if (!tyvi) c.fillRect(0, 0, K.w, K.h); else { const [tx, ty] = pt(0.0); c.strokeStyle = ihoT; c.lineWidth = l0 * 0.5; c.lineCap = 'butt'; for (const L of [V, O.slice().reverse()]) { c.beginPath(); L.slice(tyvi).forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.stroke(); } } veto([-l0 * 0.10, -l0 * 0.22], l0 * 1.35, iho); veto([-l0 * 0.16, -l0 * 0.42], l0 * 0.62, ihoV); c.filter = 'none'; c.restore();
    c.strokeStyle = al(ihoS, 0.55); c.lineWidth = 3.2; if (tyvi) { polku(c, V.slice(tyvi), false); c.stroke(); polku(c, O.slice(0, O.length - tyvi), false); c.stroke(); } else { muoto(); c.stroke(); }
    for (const u of [0.50, 0.545]) { const [x, y] = pt(u), [x2, y2] = pt(u + 0.01), t = Math.atan2(y2 - y, x2 - x), L = (l0 + (l1 - l0) * u) * 0.55; c.strokeStyle = al(ihoT, 0.55); c.lineWidth = 3; c.beginPath(); c.moveTo(x + Math.sin(t) * L, y - Math.cos(t) * L); c.quadraticCurveTo(x + Math.cos(t) * 7, y + Math.sin(t) * 7, x - Math.sin(t) * L, y + Math.cos(t) * L); c.stroke(); }
    if (kynsi) { const [x, y] = pt(0.885), [x2, y2] = pt(0.9), t = Math.atan2(y2 - y, x2 - x), L = l1; c.save(); c.translate(x, y); c.rotate(t); c.fillStyle = lg(c, 0, -L * 0.7, 0, L * 0.7, [[0, sek('#F7D3C4', '#FFFFFF', pur * 0.6)], [1, sek('#D9A08F', '#F3E3DC', pur * 0.6)]]); c.beginPath(); c.ellipse(L * 0.05, -L * 0.10, L * 0.86, L * 0.60, 0, 0, 2 * PI); c.fill(); c.strokeStyle = al('#8E5A50', 0.6); c.lineWidth = 2.6; c.stroke(); c.fillStyle = 'rgba(255,255,255,0.55)'; c.beginPath(); c.ellipse(L * 0.12, -L * 0.34, L * 0.46, L * 0.12, 0, 0, 2 * PI); c.fill(); c.restore(); }
  };
  for (const q of [-1, 1]) {
    c.save(); if (q > 0) { c.translate(2 * K.cx, 0); c.scale(-1, 1); }   // vasen käsi piirretään, oikea on sen peili (pieni ero kallistuksessa)
    if (q > 0) { c.translate(K.cx, K.cy); c.rotate(0.05); c.translate(-K.cx, -K.cy); }
    const A = (d) => PI + (d * PI) / 180, R = K.r;
    if (osa === 'taka') {   // neljä sormea kiertyy kuulan sivulta taakse: näkyvät reunan ulkopuolella ja himmeinä lasin läpi
      for (const [a0, a1, d, l] of [[34, -52, 34, 46], [38, -36, 44, 52], [42, -18, 48, 54], [44, 0, 46, 54]]) sormi([P(A(a0 + 12), R + d - 6), P(A(a0 * 0.55 + a1 * 0.45), R + d + 14), P(A(a1 + 12), R + d - 4), P(A(a1), R - 46)], l * 1.08, l * 0.86, false);
    } else {
      // hiha ja ranne
      const h0 = P(A(66), R * 3.0), h1 = P(A(55), R * 1.30);
      c.fillStyle = lg(c, h0[0] - 260, h0[1], h0[0] + 300, h0[1] + 60, [[0, '#16263C'], [0.4, '#33587F'], [0.62, '#24405F'], [1, '#101C2E']]); kaari(c, [[h0[0] - 330, h0[1] + 260], [h1[0] - 210, h1[1] + 70], [h1[0] - 120, h1[1] - 20], [h1[0] + 118, h1[1] + 110], [h1[0] + 190, h1[1] + 230], [h0[0] + 330, h0[1] + 420]]); c.fill(); c.save(); c.clip();
      c.strokeStyle = al('#0C1626', 0.6); c.lineWidth = 7; for (const [a, b] of [[0.18, 40], [0.42, 70], [0.7, 60]]) { c.beginPath(); c.moveTo(h1[0] - 200 - 90 * a, h1[1] + 120 + 260 * a); c.quadraticCurveTo(h1[0] - 20, h1[1] + 190 + 260 * a + b, h1[0] + 210 + 60 * a, h1[1] + 270 + 250 * a); c.stroke(); } c.restore();
      // kämmenen tyvi kuulan alla sivulla
      const kam = [P(A(70), R * 1.36), P(A(50), R * 1.36), P(A(34), R * 1.17), P(A(24), R * 1.02), P(A(33), R * 0.90), P(A(46), R * 0.86), P(A(62), R * 0.94), P(A(76), R * 1.10)];
      c.save(); kaari(c, kam); c.clip(); c.fillStyle = ihoT; c.fillRect(0, 0, K.w, K.h); c.filter = 'blur(26px)'; c.fillStyle = iho; kaari(c, kam.map(([x, y]) => [x - 12, y - 30])); c.fill(); const kk = P(A(44), R * 1.02); c.fillStyle = ihoV; c.beginPath(); c.ellipse(kk[0] - 20, kk[1] - 40, 90, 46, 0.7, 0, 2 * PI); c.fill(); c.filter = 'none'; c.restore(); c.strokeStyle = al(ihoS, 0.5); c.lineWidth = 3.2; kaari(c, kam); c.stroke();
      // hihansuu ranteen päällä
      c.fillStyle = lg(c, h1[0] - 200, h1[1], h1[0] + 200, h1[1] + 160, [[0, '#1C3350'], [0.45, '#4672A0'], [1, '#152538']]); kaari(c, [[h1[0] - 224, h1[1] + 40], [h1[0] - 150, h1[1] - 62], [h1[0] + 20, h1[1] + 6], [h1[0] + 170, h1[1] + 118], [h1[0] + 190, h1[1] + 214], [h1[0] + 60, h1[1] + 170], [h1[0] - 100, h1[1] + 96]]); c.fill(); c.strokeStyle = al('#0C1626', 0.55); c.lineWidth = 5; c.stroke();
      // peukalo lasin edessä
      c.save(); c.beginPath(); { const [kx, ky] = P(A(36), R * 1.0); c.rect(0, 0, K.w, ky + 6); } sormi([P(A(50), R * 1.10), P(A(40), R * 1.0), P(A(28), R * 0.87), P(A(13 - 3 * pur), R * 0.765), P(A(1 - 4 * pur), R * 0.71)], 92, 60, true, 9); c.restore();
    }
    c.restore();
  }
}
export function jalusta(c, w, h) {   // kuulan jalusta: tumma puu ja messinkirengas
  const X = (v) => v * w, Y = (v) => v * h; c.fillStyle = lg(c, X(0.12), 0, X(0.88), 0, [[0, '#1E120D'], [0.28, '#8B5A38'], [0.45, '#6A4028'], [1, '#160D0A']]); c.beginPath(); c.moveTo(X(0.20), Y(0.30)); c.lineTo(X(0.80), Y(0.30)); c.quadraticCurveTo(X(0.84), Y(0.62), X(0.94), Y(0.80)); c.lineTo(X(0.94), Y(0.92)); c.quadraticCurveTo(X(0.5), Y(1.02), X(0.06), Y(0.92)); c.lineTo(X(0.06), Y(0.80)); c.quadraticCurveTo(X(0.16), Y(0.62), X(0.20), Y(0.30)); c.fill();
  c.strokeStyle = al('#0E0705', 0.6); c.lineWidth = h * 0.02; c.beginPath(); c.moveTo(X(0.065), Y(0.80)); c.quadraticCurveTo(X(0.5), Y(0.92), X(0.935), Y(0.80)); c.stroke();
  c.fillStyle = lg(c, X(0.18), 0, X(0.82), 0, [[0, '#5B3F1C'], [0.25, '#FBE3A0'], [0.42, '#C2954C'], [0.8, '#7A5526'], [1, '#3C2811']]); c.beginPath(); c.moveTo(X(0.175), Y(0.10)); c.quadraticCurveTo(X(0.5), Y(0.34), X(0.825), Y(0.10)); c.lineTo(X(0.815), Y(0.30)); c.quadraticCurveTo(X(0.5), Y(0.54), X(0.185), Y(0.30)); c.closePath(); c.fill();
}

export function pohja(c, w, h, kesa) {   // kuulan pohja ulkoa katsottuna: lumi (tai nurmi) täyttää alaosan
  const R = rnd(12), ps = [[-20, h + 20], [-20, h * 0.20]]; for (let i = 0; i <= 12; i++) ps.push([w * i / 12, h * (0.17 - 0.09 * Math.sin(PI * i / 12) + 0.02 * Math.sin(i * 2.1))]); ps.push([w + 20, h * 0.2], [w + 20, h + 20]);
  kaari(c, ps); c.fillStyle = lg(c, 0, h * 0.05, 0, h, kesa ? [[0, '#8DB548'], [0.35, '#5E8A34'], [1, '#2F4F22']] : [[0, '#EAF1FB'], [0.35, '#BFD0EA'], [1, '#6F86B4']]); c.fill(); c.save(); c.clip(); for (let i = 0; i < 90; i++) { c.fillStyle = al(kesa ? ['#C9DB74', '#3F6A2C'][i % 2] : ['#FFFFFF', '#8CA3CC'][i % 2], 0.14); c.beginPath(); c.ellipse(R() * w, h * (0.1 + 0.8 * R()), w * (0.03 + 0.08 * R()), h * 0.03, 0, 0, 2 * PI); c.fill(); } c.restore();
}

export function laakso(c, w, h) {   // mäeltä nähty laakso: vaarat, metsät, jäätynyt järvi; ylhäältä päin, siksi horisontti korkealla
  const R = rnd(21), V = ['#8FA6D2', '#6F8AC0', '#566FA8', '#425A90'];
  for (let k = 0; k < 4; k++) { const y0 = h * (0.16 + 0.10 * k), a = h * (0.055 - 0.008 * k), ps = [[0, h]]; for (let i = 0; i <= 160; i++) { const x = i / 160; ps.push([x * w, y0 - a * (Math.sin(x * (3.3 + k) + k * 1.9) + 0.5 * Math.sin(x * (8.7 + 2 * k) + k * 3))]); } ps.push([w, h]); polku(c, ps); c.fillStyle = lg(c, 0, y0 - a, 0, y0 + h * 0.2, [[0, V[k]], [1, sek(V[k], '#C9D6EC', 0.35)]]); c.fill();
    const m = [120, 260, 380, 520][k], kor = h * [0.006, 0.012, 0.020, 0.030][k]; for (let i = 0; i < m; i++) { const x = (i + R()) / m, y = ps[Math.min(159, Math.floor(x * 160)) + 1][1] + h * (0.004 + 0.07 * R() * R()), H = kor * (0.6 + 0.8 * R()); c.fillStyle = sek(V[k], '#14264C', 0.4 + 0.25 * R()); c.beginPath(); c.moveTo(x * w, y - H); c.lineTo(x * w + H * 0.24, y); c.lineTo(x * w - H * 0.24, y); c.fill(); } }
  c.fillStyle = lg(c, 0, h * 0.5, 0, h, [[0, '#B9C9E6'], [1, '#93A8D0']]); c.fillRect(0, h * 0.52, w, h * 0.48);
  c.fillStyle = lg(c, 0, h * 0.50, 0, h * 0.62, [[0, '#E6EEFB'], [1, '#A6BADF']]); kaari(c, [[w * 0.16, h * 0.555], [w * 0.28, h * 0.515], [w * 0.46, h * 0.525], [w * 0.55, h * 0.56], [w * 0.47, h * 0.61], [w * 0.30, h * 0.625], [w * 0.19, h * 0.60]]); c.fill();
  for (let i = 0; i < 900; i++) { const x = R(), y = 0.52 + 0.46 * R(); if (x > 0.15 && x < 0.56 && y < 0.63) continue; const H = h * (0.018 + 0.035 * (y - 0.5)); c.fillStyle = sek('#31497F', '#152448', R()); c.beginPath(); c.moveTo(x * w, y * h - H); c.lineTo(x * w + H * 0.25, y * h); c.lineTo(x * w - H * 0.25, y * h); c.fill(); c.fillStyle = al('#E8F0FC', 0.5); c.beginPath(); c.moveTo(x * w, y * h - H); c.lineTo(x * w - H * 0.13, y * h - H * 0.45); c.lineTo(x * w + H * 0.02, y * h - H * 0.55); c.fill(); }
}
