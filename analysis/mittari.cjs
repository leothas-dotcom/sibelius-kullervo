// Mittaa soivasta äänestä vain lukuja: kaistojen voima 1 ms:n välein, 80 kaistan sointi 5 ms:n välein, puolisävelten voima 25 ms:n välein. Ääntä ei tallenneta.
function FFT(n) {
  const lg = Math.log2(n), c = new Float64Array(n / 2), s = new Float64Array(n / 2), r = new Uint32Array(n);
  for (let i = 0; i < n / 2; i++) { c[i] = Math.cos(2 * Math.PI * i / n); s[i] = Math.sin(2 * Math.PI * i / n); }
  for (let i = 0; i < n; i++) { let x = i, y = 0; for (let j = 0; j < lg; j++) { y = (y << 1) | (x & 1); x >>= 1; } r[i] = y; }
  return (re, im, inv) => {
    for (let i = 0; i < n; i++) { const j = r[i]; if (j > i) { let t = re[i]; re[i] = re[j]; re[j] = t; t = im[i]; im[i] = im[j]; im[j] = t; } }
    const g = inv ? 1 : -1;
    for (let z = 2; z <= n; z <<= 1) { const h = z >> 1, q = n / z;
      for (let i = 0; i < n; i += z) for (let k = 0; k < h; k++) {
        const wr = c[k * q], wi = g * s[k * q], a = i + k, b = a + h, xr = re[b] * wr - im[b] * wi, xi = re[b] * wi + im[b] * wr;
        re[b] = re[a] - xr; im[b] = im[a] - xi; re[a] += xr; im[a] += xi; } }
    if (inv) for (let i = 0; i < n; i++) { re[i] /= n; im[i] /= n; }
  };
}
class Lista { constructor(T) { this.T = T; this.a = new T(1 << 20); this.n = 0; } pane(v) { if (this.n === this.a.length) { const b = new this.T(this.a.length * 2); b.set(this.a); this.a = b; } this.a[this.n++] = v; } ulos() { return this.a.slice(0, this.n); } }
class Mittari {
  constructor() {
    this.SR = 48000; this.W = 2048; this.H = 240; this.P = 16384; this.PH = 1200; this.B = 32768; this.BH = 16384;
    this.f1 = FFT(this.W); this.f2 = FFT(this.P); this.f3 = FFT(this.B);
    this.w1 = Float64Array.from({ length: this.W }, (_, i) => .5 - .5 * Math.cos(2 * Math.PI * i / this.W));
    this.w2 = Float64Array.from({ length: this.P }, (_, i) => .5 - .5 * Math.cos(2 * Math.PI * i / this.P));
    this.buf = new Float32Array(1 << 17); this.alku = -this.B; this.n = this.B;      // alkuun hiljaisuutta, jotta ikkunat ovat keskitettyjä
    this.i1 = 0; this.i2 = 0; this.i3 = 0;
    const q0 = Math.floor(45 * this.W / this.SR) + 1, q1 = Math.ceil(6000 * this.W / this.SR), nq = q1 - q0, u = [];
    for (let k = 0; k < 80; k++) { const v = Math.floor(3 * Math.pow((nq - 1) / 3, k / 79) + 1e-9); if (!u.length || v > u[u.length - 1]) u.push(v); }
    this.fb = u; this.q0 = q0; this.nq = nq;
    this.kaistat = [[45, 130, 4], [130, 500, 4], [500, 2000, 4], [2000, 8000, 4], [52, 72, 3], [110, 138, 3], [1000, 1e9, 4], [0, 1e9, 0]];
    this.G = this.kaistat.map(([a, b, m]) => { const g = new Float64Array(this.B / 2 + 1); for (let k = 0; k <= this.B / 2; k++) { const f = k * this.SR / this.B;
      if (!m) g[k] = 1; else if (b > 1e8) g[k] = f <= 0 ? 0 : 1 / (1 + Math.pow(a / f, 2 * m)); else g[k] = f <= 0 ? 0 : 1 / (1 + Math.pow(Math.abs((f * f - a * b) / (f * (b - a))), 2 * m)); } return g; });
    this.voima = new Lista(Float32Array); this.sointi = new Lista(Uint16Array); this.savel = new Lista(Uint16Array);
    this.sk = []; for (let m = 28; m <= 103; m++) { const f0 = 440 * Math.pow(2, (m - 69) / 12), a = f0 * Math.pow(2, -.7 / 12), b = f0 * Math.pow(2, .7 / 12), l = []; let S = 0;
      for (let k = Math.max(1, Math.floor(a * this.P / this.SR) - 1); k <= Math.ceil(b * this.P / this.SR) + 1; k++) { const d = Math.abs(12 * Math.log2(k * this.SR / this.P / f0)), lev = Math.max(.35, 12 * Math.log2(1 + this.SR / this.P / f0)); const w = Math.exp(-.5 * (d / lev) ** 2); l.push([k, w]); S += w; } this.sk.push(l.map(([k, w]) => [k, w / S])); }
  }
  kohta(i) { return i - this.alku; }                                                       // näytteen paikka puskurissa
  pane(x) {
    if (this.n + x.length > this.buf.length) { const tarve = Math.min(this.i1 * this.H - this.W / 2, this.i2 * this.PH - this.P / 2, this.i3 * this.BH - this.B / 4), s = tarve - this.alku; this.buf.copyWithin(0, s, this.n); this.n -= s; this.alku += s; }
    this.buf.set(x, this.n); this.n += x.length; this.laske();
  }
  laske() {
    const loppu = this.alku + this.n;
    while (this.i1 * this.H + this.W / 2 <= loppu) { const o = this.i1 * this.H - this.W / 2 - this.alku, re = new Float64Array(this.W), im = new Float64Array(this.W); for (let i = 0; i < this.W; i++) re[i] = this.buf[o + i] * this.w1[i]; this.f1(re, im, false);
      const q = new Float64Array(this.nq); for (let k = 0; k < this.nq; k++) q[k] = Math.log1p(200 * Math.hypot(re[this.q0 + k], im[this.q0 + k]) / (this.W / 2));
      for (let j = 0; j < this.fb.length; j++) { const a = this.fb[j], b = j + 1 < this.fb.length ? this.fb[j + 1] : this.nq; let s = 0; for (let k = a; k < b; k++) s += q[k]; this.sointi.pane(Math.min(65535, Math.round(s / (b - a) * 8000))); } this.i1++; }
    while (this.i2 * this.PH + this.P / 2 <= loppu) { const o = this.i2 * this.PH - this.P / 2 - this.alku, re = new Float64Array(this.P), im = new Float64Array(this.P); for (let i = 0; i < this.P; i++) re[i] = this.buf[o + i] * this.w2[i]; this.f2(re, im, false);
      for (const l of this.sk) { let s = 0; for (const [k, w] of l) s += w * (re[k] * re[k] + im[k] * im[k]); this.savel.pane(Math.max(0, Math.min(65535, Math.round((10 * Math.log10(s / (this.P / 4) ** 2 + 1e-12) + 120) * 400)))); } this.i2++; }
    while (this.i3 * this.BH + 3 * this.B / 4 <= loppu) { const o = this.i3 * this.BH - this.B / 4 - this.alku, R = new Float64Array(this.B), I = new Float64Array(this.B); for (let i = 0; i < this.B; i++) R[i] = this.buf[o + i]; this.f3(R, I, false);
      const osa = this.G.map(g => { const re = new Float64Array(this.B), im = new Float64Array(this.B); for (let k = 0; k <= this.B / 2; k++) { re[k] = R[k] * g[k]; im[k] = I[k] * g[k]; const m = (this.B - k) % this.B; if (m !== k) { re[m] = R[m] * g[k]; im[m] = I[m] * g[k]; } } this.f3(re, im, true); return re; });
      this.x3 = this.x3 || new Lista(Float32Array); this.jako = this.jako || this.G.map(() => 0); this.jn = this.jn || 0;
      for (let i = this.B / 4; i < 3 * this.B / 4; i++) { for (let b = 0; b < osa.length; b++) this.jako[b] += osa[b][i] * osa[b][i]; if (++this.jn === 48) { for (let b = 0; b < osa.length; b++) { this.voima.pane(this.jako[b] / 48); this.jako[b] = 0; } this.jn = 0; } } this.i3++; }
  }
  loppu() { this.pane(new Float32Array(this.B)); return { voima: this.voima.ulos(), sointi: this.sointi.ulos(), savel: this.savel.ulos(), nk: this.kaistat.length, ns: this.fb.length, np: this.sk.length }; }
}
if (typeof module !== 'undefined') module.exports = { Mittari };
// Äänitiedostosta: node analysis/mittari.cjs build/<levytys>/soundtrack.wav build/<levytys>/mitat   (selaimessa sama luokka mittaa soiton aikana)
if (typeof require !== 'undefined' && require.main === module) {
  const fs = require('fs'), [, , src, ulos] = process.argv, m = new Mittari();
  const b = require('child_process').spawnSync('ffmpeg', ['-v', 'error', '-i', src, '-ac', '2', '-ar', '48000', '-f', 'f32le', '-'], { maxBuffer: 2 ** 31 - 1 }).stdout;
  const x = new Float32Array(b.buffer, b.byteOffset, b.length / 4), y = new Float32Array(x.length / 2);
  for (let i = 0; i < y.length; i++) y[i] = (x[2 * i] + x[2 * i + 1]) / 2;
  for (let i = 0; i < y.length; i += 4096) m.pane(y.subarray(i, i + 4096));
  const r = m.loppu();
  for (const k of ['voima', 'sointi', 'savel']) fs.writeFileSync(`${ulos}.${k}`, Buffer.from(r[k].buffer));
  fs.writeFileSync(`${ulos}.json`, JSON.stringify({ nk: r.nk, ns: r.ns, np: r.np, nayte: y.length }));
}
