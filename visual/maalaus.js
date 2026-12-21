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
  const px = X(0.40), py = Y(0.245 + (autio ? 0.02 : 0)); c.fillStyle = lg(c, px, 0, px + X(0.055), 0, [[0, autio ? '#77706C' : '#B0988A'], [1, autio ? '#4A4544' : '#75594E']]); c.fillRect(px, py - Y(0.12), X(0.055), Y(0.16));
  c.fillStyle = autio ? '#55504E' : '#8D7466'; c.fillRect(px - X(0.006), py - Y(0.128), X(0.067), Y(0.02)); if (!kesa) { lumipallo(c, px + X(0.027), py - Y(0.133), X(0.036), Y(0.016)); }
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
  const R = rnd(o.siemen ?? 2), n = 9, ps = [[-20, h + 20], [-20, h * 0.55]]; for (let i = 0; i <= n; i++) ps.push([w * i / n, h * (0.30 + 0.22 * Math.sin(i * 1.3 + (o.siemen ?? 2)) + 0.10 * R())]); ps.push([w + 20, h * 0.5], [w + 20, h + 20]);
  kaari(c, ps); c.fillStyle = lg(c, 0, h * 0.05, 0, h, [[0, LUMI.valo], [0.3, LUMI.perus], [0.75, LUMI.varjo], [1, LUMI.syva]]); c.fill(); c.save(); c.clip(); for (let i = 0; i < 40; i++) { c.fillStyle = al(i % 2 ? '#FFFFFF' : '#8CA3CC', 0.13); c.beginPath(); c.ellipse(R() * w, h * (0.4 + 0.6 * R()), w * (0.05 + 0.1 * R()), h * 0.05, 0, 0, 2 * PI); c.fill(); } c.restore();
}

// ---- pöytä, liina, lyhty ----
export function poyta(c, w, h, o = {}) {
  const kesa = o.kesa, X = (v) => v * w, Y = (v) => v * h; c.fillStyle = '#4B3222'; for (const x of [0.12, 0.82]) { c.save(); c.translate(X(x), Y(0.35)); c.fillRect(0, 0, X(0.045), Y(0.62)); c.restore(); }
  c.fillStyle = lg(c, 0, Y(0.16), 0, Y(0.78), [[0, '#F7F4EC'], [0.5, '#E2DED6'], [1, '#B3B4C2']]); c.beginPath(); c.moveTo(X(0.03), Y(0.24)); c.lineTo(X(0.97), Y(0.24)); c.lineTo(X(0.955), Y(0.70)); for (let i = 0; i <= 10; i++) { const u = 0.955 - 0.91 * i / 10; c.quadraticCurveTo(X(u + 0.045), Y(i % 2 ? 0.78 : 0.66), X(u), Y(0.72)); } c.closePath(); c.fill();
  c.strokeStyle = al('#8E94AD', 0.35); c.lineWidth = w * 0.006; for (let i = 1; i < 11; i++) { c.beginPath(); c.moveTo(X(0.04 + 0.087 * i), Y(0.29)); c.quadraticCurveTo(X(0.035 + 0.087 * i), Y(0.5), X(0.045 + 0.086 * i), Y(0.70)); c.stroke(); }
  c.fillStyle = lg(c, 0, Y(0.12), 0, Y(0.28), [[0, '#FFFFFF'], [1, '#E6E4E0']]); c.beginPath(); c.moveTo(X(0.10), Y(0.13)); c.lineTo(X(0.90), Y(0.13)); c.lineTo(X(0.975), Y(0.25)); c.lineTo(X(0.025), Y(0.25)); c.closePath(); c.fill();
  c.strokeStyle = al('#4F78B0', 0.8); c.lineWidth = h * 0.012; c.beginPath(); c.moveTo(X(0.045), Y(0.62)); c.lineTo(X(0.955), Y(0.62)); c.stroke();
  for (const [x, s] of [[0.24, 1], [0.42, 0.8], [0.66, 0.9], [0.80, 1]]) { c.fillStyle = '#C9D4E6'; c.beginPath(); c.ellipse(X(x), Y(0.20), X(0.052 * s), Y(0.024 * s), 0, 0, 2 * PI); c.fill(); c.fillStyle = '#FBFCFF'; c.beginPath(); c.ellipse(X(x), Y(0.192), X(0.048 * s), Y(0.021 * s), 0, 0, 2 * PI); c.fill(); c.strokeStyle = '#5C86C0'; c.lineWidth = h * 0.004; c.beginPath(); c.ellipse(X(x), Y(0.192), X(0.034 * s), Y(0.014 * s), 0, 0, 2 * PI); c.stroke(); if (!kesa) lumipallo(c, X(x), Y(0.183), X(0.028 * s), Y(0.014)); else { c.fillStyle = ['#C98A3C', '#E6C35A', '#7A3E5C', '#C98A3C'][Math.round(x * 5) % 4]; c.beginPath(); c.ellipse(X(x), Y(0.180), X(0.024 * s), Y(0.014), 0, 0, 2 * PI); c.fill(); } }
}
export function lyhty(c, w, h) {   // myrskylyhty: musta kehikko, lasi, liekki
  const X = (v) => v * w, Y = (v) => v * h; c.strokeStyle = '#2B2D33'; c.lineWidth = w * 0.035; c.beginPath(); c.arc(X(0.5), Y(0.22), X(0.2), PI, 2 * PI); c.stroke();
  c.fillStyle = '#2E3037'; c.beginPath(); c.moveTo(X(0.28), Y(0.32)); c.lineTo(X(0.72), Y(0.32)); c.lineTo(X(0.60), Y(0.20)); c.lineTo(X(0.40), Y(0.20)); c.fill();
  c.fillStyle = rg(c, X(0.5), Y(0.62), 0, X(0.36), [[0, '#FFF6D2'], [0.4, '#FFD98A'], [1, '#E89A3E']]); c.beginPath(); c.moveTo(X(0.31), Y(0.32)); c.quadraticCurveTo(X(0.18), Y(0.58), X(0.30), Y(0.84)); c.lineTo(X(0.70), Y(0.84)); c.quadraticCurveTo(X(0.82), Y(0.58), X(0.69), Y(0.32)); c.fill();
  c.fillStyle = '#FFFFF4'; c.beginPath(); c.ellipse(X(0.5), Y(0.62), X(0.055), Y(0.11), 0, 0, 2 * PI); c.fill(); c.fillStyle = '#2B2D33'; c.fillRect(X(0.26), Y(0.83), X(0.48), Y(0.10)); c.fillRect(X(0.20), Y(0.93), X(0.60), Y(0.05)); c.strokeStyle = al('#2B2D33', 0.9); c.lineWidth = w * 0.022; for (const s of [-1, 1]) { c.beginPath(); c.moveTo(X(0.5 + s * 0.20), Y(0.32)); c.quadraticCurveTo(X(0.5 + s * 0.35), Y(0.58), X(0.5 + s * 0.22), Y(0.84)); c.stroke(); }
}
