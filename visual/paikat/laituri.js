// paikat/laituri.js – LAITURI: kohtaukset 1 ja 2 (ja 6: tyhjä laituri). K02:n hyväksytty paikka uudella tasolla: talvi, peilikirkas jää, syvyys, valot horisontissa.
// Valonlähde: matala aurinko vasemmalla takana (AU). Kaikki varjot lankeavat siitä katsojaa kohti ja vähän oikealle (VARJO_L). Horisontissa oikealla kylän valot, yli 20 km päässä.
import * as I from '../ilta.js';
import { talutus, juoksu, PYORA_TALUTUS } from '../teot.js';
const { kuva, lin, ker, M, taivas, maaTaso, varjot, peilaus, manty2, kullervo, huuru, lumisade, maailma, piste, palikka, ASENNOT, TOIMINNOT, kavely, rnd } = I;
const { lg, rg, al, sek, polku } = M, PI = Math.PI;
const { aika, reitti, smooth, smoother, lerp, kohti, tuuli, hengitys, matka, KAVELY_M, JUOKSU_M } = I;
const MAA = { y0: 0, kaar: 0, kumpu: 0, zk: 0 }, KANSI = 0.42;                       // jää y = 0, laiturin kansi 0,42 m
// YKSI LAITURI, YKSI KUVASUUNTA (raati 1, 22.12.2026: T-laituri takaa ja suora laituri sivulta eivät olleet sama paikka). Laituri kulkee kuvassa vaakaan:
// järven pää vasemmalla (penkki), ranta oikealla. Kohtaukset 1 ja 2 kuvataan samasta suunnasta; hän istuu kasvot oikealle, kohti rantaa ja kaukaisia valoja.
const SIVU = [-16.1, 0, 1.0, 1.5], LANKKUJA = 100, LANKKU = (SIVU[2] - SIVU[0]) / LANKKUJA;   // x0, z0, x1, z1; lankut poikittain, 0,17 m
const TOLPAT_X = [-15.85, -12.0, -9.0, -6.0, -3.0, 0.0];   // paalupari joka kolmen metrin välein: etupaalu jäästä kanteen, takapaalu nousee kannen läpi puoli metriä (kiinnityspaalu, lumihattu)
const PENKKI = { x0: -15.95, x1: -14.70, z0: 0.735, z1: 1.135, y: KANSI + 0.40 };   // penkki laiturin suuntaan (1,25 m): hän istuu sen rannanpuoleisessa päässä kasvot oikealle, puhelin on penkillä hänen takanaan
const PUH = { x: -15.30, z: 0.935, pit: 0.1488, lev: 0.072, pak: 0.0122 };   // puhelin penkillä: pitkä sivu laiturin suuntaan, yläpää järvelle päin; mitat samat kuin rigin puhelimella (0,62 x 0,30 yks.)
const PAIKKA_Z = 0.75, PYORA_P = { x: -12.18, z: 0.80 };   // pysäköity pyörä seisoo seisontatuellaan keskellä kantta, eturengas oikealle
const RANTA = { x: 0.45 };   // rannan lumi alkaa tästä: laiturin pää (x 1,0) on lumen sisällä, kansi ja rannan polku ovat samalla tasolla
const AU = { x: -46, y: 5.6, z: 126 };
export const VARJO = { dx: 1.55, dz: -1.05, k: 0.46, vari: [0.15, 0.07, 0.22], z: 100, peh: [0.4, 0.9, 0.10] };   // harju.js käyttää tätä; laiturilla VARJO_L
const VARJO_L = { dx: 0.75, dz: -2.07, k: 0.40, vari: [0.15, 0.07, 0.22], peh: [0.35, 0.7, 0.10] };   // aurinko on matalalla takana vasemmalla (AU): pitkät varjot katsojaa kohti ja vähän oikealle
const RUSKO = { ymp: [0.60, 0.53, 0.60], yla: [0.44, 0.39, 0.40], sumuV: lin('#D9A39A'), sumu: [0.0075, 24], ala: lin('#FFD9B2'), keski: lin('#EDB49C'), tyla: lin('#9A7FAE'), tahdet: 0 };
const VIOL = { vari: '#4A3558', valoVari: '#C98A78', runko: '#3F2E4A', valo: { kohti: [-0.85, -0.45] }, lumi: '#FFF6F4', lumiP: 0.034, reuna: 0.02 };          // K02:n harjumännyt vastavalossa, ohut lumi latvoissa

// ---- maalaukset
function harju(c, w, h) {   // harju oikealla: nousee jäältä kuvan oikeaan reunaan; lumi vastavalossa
  const f = (u) => Math.pow(Math.min(1, Math.max(0, u)), 0.9), Y = (u) => h * (0.985 - 0.80 * (f(u) * (1 - 0.22 * Math.pow(u, 3)) ) - 0.012 * Math.sin(u * 19)); const ps = [[0, h]]; for (let i = 0; i <= 120; i++) ps.push([w * i / 120, Y(i / 120)]); ps.push([w, h]);
  polku(c, ps); c.fillStyle = lg(c, 0, h * 0.1, 0, h, [[0, '#FBE9EC'], [0.35, '#E2CBDD'], [1, '#B9A0C8']]); c.fill(); c.save(); c.clip(); const R = rnd(6); for (let i = 0; i < 70; i++) { const u = R(), y = Y(u) + h * (0.03 + 0.7 * R() * R()); c.fillStyle = al(i % 3 ? '#F6E2EA' : '#8E72A6', 0.16); c.beginPath(); c.ellipse(w * u, y, w * (0.015 + 0.05 * R()), h * 0.018, -0.12, 0, 2 * PI); c.fill(); } c.strokeStyle = '#FFE3D2'; c.lineWidth = h * 0.022; c.beginPath(); ps.slice(1, -1).forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y))); c.stroke(); c.restore();
}
const harjuY = (u) => 0.985 - (1 - (0.985 - 0.80 * (Math.pow(Math.min(1, Math.max(0, u)), 0.9) * (1 - 0.22 * u ** 3)) - 0.012 * Math.sin(u * 19))) >= 0 ? 1 - (0.985 - 0.80 * (Math.pow(Math.min(1, Math.max(0, u)), 0.9) * (1 - 0.22 * u ** 3)) - 0.012 * Math.sin(u * 19)) : 0;   // korkeus 0..1 kuvan alareunasta
function selanne(siemen, a, b, vari, valo, puut) { return (c, w, h) => { const R = rnd(siemen), n = 260, ps = [[0, h]]; for (let i = 0; i <= n; i++) { const u = i / n; ps.push([u * w, h * (0.96 - a * Math.sin(PI * u) ** 0.5 * (0.45 + 0.30 * Math.sin(u * 4.1 + siemen) + 0.17 * Math.sin(u * 9.7 + siemen * 2) + 0.08 * Math.sin(u * 21)))]); } ps.push([w, h]); polku(c, ps); c.fillStyle = lg(c, 0, h * (1 - a), 0, h, [[0, vari], [1, b]]); c.fill(); if (puut) { c.fillStyle = vari; for (let i = 0; i < w / (h * puut * 0.55); i++) { const x = R() * w, j = Math.floor(x / w * n), y = ps[j + 1][1] + h * 0.02, H = h * puut * (0.5 + 0.7 * R()); c.beginPath(); c.moveTo(x, y - H); c.lineTo(x + H * 0.2, y); c.lineTo(x - H * 0.2, y); c.fill(); } } }; }
function jaaKuva(c, w, h) {   // jää ylhäältä: yläreuna = horisontti. Tuuli on puhaltanut lumen laikuiksi (vaalea), välissä kirkas jää, joka peilaa taivaan
  c.fillStyle = lg(c, 0, 0, 0, h, [[0, '#F7D3A0'], [0.06, '#EDB9A2'], [0.25, '#D29CA6'], [0.6, '#A982A6'], [1, '#86709F']]); c.fillRect(0, 0, w, h); const R = rnd(17);
  const laikku = (x, y, a, b, v, o) => { const n = 14, ps = []; for (let i = 0; i < n; i++) { const k = 2 * PI * i / n, r = 0.72 + 0.38 * R(); ps.push([x + Math.cos(k) * a * r, y + Math.sin(k) * b * r * (Math.sin(k) > 0 ? 0.8 : 1)]); } c.fillStyle = al(v, o); M.kaari(c, ps); c.fill(); };
  for (let i = 0; i < 620; i++) { const u = Math.pow(R(), 0.72), y = h * u, x = R() * w, a = w * (0.012 + 0.050 * R()), b = h * (0.005 + 0.018 * R()); laikku(x + a * 0.05, y + b * 0.30, a, b, '#9C82B0', 0.30); laikku(x, y, a, b, sek('#FFF0E6', '#F1E6F5', u), 0.97); }
  { const R2 = rnd(29), X = (m) => w * (m + 140) / 280, Y = (z) => h * (104 - z) / 123, cx = X(-7.6), cy = Y(-0.3), ra = X(5.2) - cx, rb = Y(-3.9) - cy, lumi = '#F3E7F3';   // laiturin ympärillä jää on lumen peitossa (raati 6: jään tumma raita alkoi juuri laiturin varjon reunasta ja luettiin varjoksi, oikeat varjot sen päällä irtonaisiksi läiskiksi). Nyt laiturin, penkin, hänen ja pyörän varjot ovat siinä ainoat tummat asiat
    c.save(); c.translate(cx, cy); c.scale(1, rb / ra); c.fillStyle = rg(c, 0, 0, 0, ra, [[0, lumi], [0.80, lumi], [1, al(lumi, 0)]]); c.beginPath(); c.arc(0, 0, ra, 0, 2 * PI); c.fill(); c.restore();
    for (let i = 0; i < 70; i++) { const k = 2 * PI * R2(), r = 0.78 + 0.30 * R2(), x = cx + Math.cos(k) * ra * r, y = cy + Math.sin(k) * rb * r, a = ra * (0.08 + 0.14 * R2()), b = rb * (0.10 + 0.16 * R2()), n = 12, ps = []; for (let j = 0; j < n; j++) { const q = 2 * PI * j / n, rr = 0.75 + 0.35 * R2(); ps.push([x + Math.cos(q) * a * rr, y + Math.sin(q) * b * rr]); } c.fillStyle = al(lumi, 0.97); M.kaari(c, ps); c.fill(); } }
  for (let i = 0; i < 260; i++) { const y = h * (0.05 + 0.95 * R()), x = R() * w, a = w * (0.006 + 0.022 * R()); c.strokeStyle = al('#B79FC6', 0.40); c.lineWidth = 1.5 + 2.5 * R(); c.beginPath(); c.moveTo(x - a, y); c.bezierCurveTo(x - a * 0.4, y - 5, x + a * 0.4, y + 4, x + a, y - 1); c.stroke(); }
  for (let i = 0; i < 420; i++) { const y = h * Math.pow(R(), 0.8), x = R() * w, l = w * (0.002 + 0.010 * R()); c.strokeStyle = al(R() < 0.7 ? '#FFF6EC' : '#7E5F8E', 0.18 + 0.2 * R()); c.lineWidth = 1 + 1.2 * R(); c.beginPath(); c.moveTo(x, y); c.lineTo(x + l, y); c.stroke(); }
}
const lankut = (nx, poikki, o = {}) => (c, w, h) => {   // kannen lankut ylhäältä; poikki = lankut x-suuntaan. Ohut lumi: tuuli on puhdistanut keskeltä
  const R = rnd(o.siemen ?? 3); c.fillStyle = '#7A5250'; c.fillRect(0, 0, w, h); const n = nx; for (let i = 0; i < n; i++) { const a = (poikki ? h : w) * i / n, b = (poikki ? h : w) / n, r = b * 0.055, v = sek('#C99070', '#AF7763', R()); c.fillStyle = v; poikki ? c.fillRect(0, a + r, w, b - 2 * r) : c.fillRect(a + r, 0, b - 2 * r, h); for (let k = 0; k < 7; k++) { c.strokeStyle = al(R() < 0.5 ? '#8E5E5A' : '#E0AF8C', 0.35); c.lineWidth = b * 0.02; const q = a + b * (0.15 + 0.7 * R()), s = R() * 0.6; c.beginPath(); if (poikki) { c.moveTo(w * s, q); c.lineTo(w * (s + 0.4), q + b * 0.03 * (R() - 0.5)); } else { c.moveTo(q, h * s); c.lineTo(q, h * (s + 0.4)); } c.stroke(); } c.fillStyle = '#6A4648'; for (const e of [0.06, 0.94]) { c.beginPath(); poikki ? c.arc(w * e, a + b / 2, b * 0.045, 0, 2 * PI) : c.arc(a + b / 2, h * e, b * 0.045, 0, 2 * PI); c.fill(); } }
  const L0 = o.lumi ?? 0.30; for (const s of [0, 1]) { const ps = []; const m = 60; for (let i = 0; i <= m; i++) { const u = i / m, d = L0 + L0 * 0.17 * Math.sin(u * 13 + s * 2) + L0 * 0.10 * Math.sin(u * 31 + s); ps.push(poikki ? [w * (s ? 1 - d : d), h * u] : [w * u, h * (s ? 1 - d : d)]); } ps.push(poikki ? [s ? w : 0, h] : [w, s ? h : 0], poikki ? [s ? w : 0, 0] : [0, s ? h : 0]); polku(c, ps); c.fillStyle = al('#B58E9E', 0.7); c.save(); c.translate(poikki ? (s ? -w * 0.012 : w * 0.012) : 0, poikki ? 0 : (s ? -h * 0.012 : h * 0.012)); c.fill(); c.restore(); c.fillStyle = '#FFF4F4'; c.fill(); }
};
const TOLPPA = (c, w, h) => { c.fillStyle = lg(c, w * 0.22, 0, w * 0.78, 0, [[0, '#B77D6A'], [0.25, '#6A4650'], [1, '#3A2B3C']]); c.fillRect(w * 0.22, h * 0.06, w * 0.56, h * 0.94); c.fillStyle = lg(c, 0, 0, 0, h * 0.14, [[0, '#FFF4EE'], [1, '#D9B9C8']]); c.beginPath(); c.moveTo(w * 0.14, h * 0.10); c.bezierCurveTo(w * 0.16, -h * 0.02, w * 0.84, -h * 0.02, w * 0.86, h * 0.10); c.bezierCurveTo(w * 0.7, h * 0.13, w * 0.3, h * 0.13, w * 0.14, h * 0.10); c.fill(); };
function pyoraKuva(c, w, h) { const x0 = w * 0.445, y0 = h * 0.985, u = 1875 / 7.5, a = [x0 - 0.50 * u, y0 - 1.20 * u], b = [x0 - 1.02 * u, y0 - 0.03 * u];   // seisontatuki ketjuhaarukasta takaviistoon kanteen: pyörä seisoo tuellaan, ei nojaa mihinkään
  c.lineCap = 'round'; c.strokeStyle = '#23252E'; c.lineWidth = 0.075 * u; c.beginPath(); c.moveTo(...a); c.lineTo(...b); c.stroke(); c.strokeStyle = '#8A8E9C'; c.lineWidth = 0.02 * u; c.beginPath(); c.moveTo(a[0] + 3, a[1] + 8); c.lineTo(b[0] + 4, b[1] - 10); c.stroke();
  c.strokeStyle = '#23252E'; c.lineWidth = 0.07 * u; c.beginPath(); c.moveTo(b[0] - 0.10 * u, b[1]); c.lineTo(b[0] + 0.06 * u, b[1]); c.stroke();
  I.piirraPyora(c, { x: x0, y: y0, korkeus: 1875, suunta: 1, vaihe: 0.2 }); }
// kylän valot horisontissa: yhdeksän pistettä eri korkeuksilla ja himmeä kajo
export const kyla = (x, y, z, k = 1, s = 1) => [{ l: 'kehra', x, y: y + 0.6 * s, z, r: 8 * s, ry: 3.0 * s, v: [...ker(lin('#FFC27A'), 0.50 * k), 0.50 * k], pot: 2.2 }, [[-1.9, 0.10], [-1.35, 0.30], [-0.95, 0.12], [-0.4, 0.42], [-0.05, 0.16], [0.4, 0.30], [0.85, 0.10], [1.3, 0.22], [1.9, 0.08]].map(([a, b], i) => ({ l: 'kehra', x: x + a * s, y: y + b * s, z: z - 0.01, r: (0.19 + 0.05 * (i % 3)) * s, v: [3.4 * k, 2.5 * k, 1.2 * k, k], pot: 1.0 }))];
const PAALU = (c, w, h) => { c.fillStyle = lg(c, 0, 0, w, 0, [[0, '#8A5F63'], [0.3, '#4F3444'], [1, '#33233A']]); c.fillRect(w * 0.14, 0, w * 0.72, h * 0.97); c.fillStyle = lg(c, 0, h * 0.92, 0, h, [[0, '#CDB7D2'], [1, '#B49EC4']]); c.beginPath(); c.moveTo(w * 0.02, h); c.bezierCurveTo(w * 0.14, h * 0.905, w * 0.86, h * 0.905, w * 0.98, h); c.fill(); };   // juuren lumi on laiturin varjossa (raati 4: kirkkaat valkoiset napit)
const OTSA = (c, w, h) => { c.fillStyle = lg(c, 0, 0, 0, h, [[0, '#6E4A56'], [1, '#4A3042']]); c.fillRect(0, 0, w, h); c.fillStyle = '#F3DEE6'; c.beginPath(); c.moveTo(0, 0); for (let x = 0; x <= w; x += 12) c.lineTo(x, h * (0.12 + 0.07 * Math.sin(x * 0.031) + 0.05 * Math.sin(x * 0.073))); c.lineTo(w, 0); c.fill(); };
const VARJOVARI = 'rgba(70,42,96,0.44)';   // laiturin oman varjon väri jäällä: sama tummuus kuin heittovarjoilla (VARJO_L)
const SUMEA = (v, s = 26) => (c, w, h) => { const m = Math.round(s * 1.3); c.filter = `blur(${s}px)`; c.fillStyle = v; c.fillRect(m, m, w - 2 * m, h - 2 * m); c.filter = 'none'; };
// kansi: lankut poikittain, lumi vain kapeana reunana (raati 3: leveä lumireuna näytti maalta ja kansi kapealta kävelysillalta)
const kansiKuva = () => kuva('kansi_sivu3', 4096, 480, lankut(LANKKUJA, false, { lumi: 0.13 }));
// REIKÄ (raati 4: kannen kuvaan maalattu murtuma oli litteä läiskä ja kenkä jäi sen päälle). Kaksi lahoa lankkua katkeaa hänen jalkansa alla kahdesta kohdasta ja keskikappaleet
// putoavat jäälle. Reikä on oma tarkka kuvansa kannen päällä (piirretään ennen hahmoa): tumma aukko, kauempien tynkien katkenneet päät (lankun paksuus näkyy, varjon puolella),
// repaleiset reunat syiden suuntaan, yksi kappale roikkuu kauemmasta tyngästä. Jalka on reiässä: hahmosta leikataan pois se osa, joka jää lähemmän reunan taakse (reikaLeikkaus).
const RK = { z0: 0.36, z1: 1.20, mx: 0.22, px: 1100 };
const REIKA_Z = [[0.602, 1.085], [0.640, 0.945]];   // lankkujen katkeamiskohdat [lähi, kauko] (z): lankut ovat katkenneet eri mitalta, joten reiän laidat ovat lankkujen saumoja eikä reikä ole yksi suorakaide (raati 6)
const reikaReuna = (u, taka) => { const uu = Math.min(0.9999, Math.max(0, u)), k = uu < 0.5 ? 0 : 1, q = (uu * 2 - k) * 6, i = Math.floor(q), hm = (j) => (j % 2 ? 1 : 0.15) * I.hash1((taka ? 40 : 0) + k * 9 + j + 3), d = lerp(hm(i), hm(i + 1), q - i);
  return taka ? REIKA_Z[k][1] - 0.055 * d : REIKA_Z[k][0] + 0.055 * d; };   // katkeamislinjan z kahden lankun poikki (u 0..1): hampaat = säleet, jotka työntyvät reikään
function reikaKuva(c, w, h) { const P = RK.px, X = (dx) => (RK.mx + dx) * P, Y = (z) => (RK.z1 - z) * P, R = rnd(41), b = LANKKU;
  for (const k of [0, 1]) { const xa = k * b + 0.004, xb = (k + 1) * b - 0.004, n = 36, lahi = [], taka = [], zl = REIKA_Z[k][0], zt = REIKA_Z[k][1];
    for (let i = 0; i <= n; i++) { const u = (k + i / n) / 2, x = lerp(xa, xb, i / n); lahi.push([X(x), Y(reikaReuna(u, 0))]); taka.push([X(x), Y(reikaReuna(u, 1))]); }
    polku(c, [...taka, ...lahi.slice().reverse()]); c.fillStyle = lg(c, 0, Y(zt), 0, Y(zl), [[0, '#2B1932'], [0.3, '#1B1023'], [1, '#130A1A']]); c.fill();   // aukko: laiturin alla on varjo
    { const xl = X(xa + (k ? 0.030 : 0.018)), xr = X(xb - (k ? 0.020 : 0.034)), yt = Y(zt - 0.055), yb = Y(zt - (k ? 0.125 : 0.185)), xm = (xl + xr) / 2;   // katkennut kappale roikkuu kauemmasta tyngästä alas reikään, kummassakin lankussa omansa: tummuu syvemmällä
      const kp = k ? [[xl, yt], [xr, yt], [xr - 4, yb - 8], [xm + 6, yb + 7], [xl + 9, yb - 5]] : [[xl, yt], [xr, yt], [xr - 7, yb + 10], [xm + 12, yb - 16], [xm - 8, yb + 6], [xl + 10, yb - 9]];
      polku(c, kp); c.fillStyle = lg(c, 0, yt, 0, yb, [[0, '#7C5852'], [0.5, '#553842'], [1, '#2E1C2C']]); c.fill(); c.save(); polku(c, kp); c.clip(); for (let i = 0; i < 7; i++) { const x = lerp(xl, xr, R()); c.strokeStyle = al(i % 2 ? '#2A1626' : '#A07A66', 0.35); c.lineWidth = 2; c.beginPath(); c.moveTo(x, yt); c.lineTo(x + 5 * (R() - 0.5), yb); c.stroke(); } c.restore(); }
    const pohja = taka.slice().reverse().map(([x, y], i) => [x, y + P * (0.045 + 0.010 * Math.sin(i * 0.9 + k * 2) + 0.008 * R())]);   // kauempien tynkien katkenneet päät: 3 cm lankku näkyy ylhäältä noin 7 cm kaistana
    c.save(); polku(c, [...taka, ...pohja]); c.clip(); c.fillStyle = lg(c, 0, Y(zt + 0.015), 0, Y(zt - 0.095), [[0, '#B48A6C'], [0.45, '#8C6458'], [1, '#583A46']]); c.fillRect(X(xa) - 4, Y(zt + 0.055), X(xb) - X(xa) + 8, P * 0.30);
    for (let i = 0; i < 30; i++) { const x = lerp(X(xa), X(xb), R()), y0 = Y(zt + 0.025) + P * 0.07 * R(); c.strokeStyle = al(R() < 0.45 ? '#E6C8A0' : '#463042', 0.45); c.lineWidth = 1.5 + 2.5 * R(); c.beginPath(); c.moveTo(x, y0); c.lineTo(x + 3 * (R() - 0.5), y0 + P * (0.02 + 0.05 * R())); c.stroke(); } c.restore();   // katkenneet syyt pystyssä
    c.lineJoin = 'miter'; c.lineCap = 'butt'; c.strokeStyle = al('#F6E0B8', 0.9); c.lineWidth = 2.6; c.beginPath(); taka.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y))); c.stroke();   // tuore puu kauemman reunan särmässä (vastavalo)
    c.strokeStyle = al('#EBCB9C', 0.85); c.lineWidth = 2.2; c.beginPath(); lahi.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y))); c.stroke();   // lähemmän reunan särmä
    for (let i = 0; i < 6; i++) { const x = lerp(xa, xb, 0.10 + 0.80 * R()), u = (k + (x - xa) / (xb - xa)) / 2; for (const tk of [0, 1]) { const z0 = reikaReuna(u, tk), Lh = (0.05 + 0.10 * R()) * (tk ? 1 : -1); c.strokeStyle = 'rgba(54,28,46,0.6)'; c.lineWidth = 1.6 + R(); c.beginPath(); c.moveTo(X(x), Y(z0)); c.lineTo(X(x) + 4 * (R() - 0.5), Y(z0 + Lh)); c.stroke(); } } }   // halkeamat syiden suuntaan tynkiin
  // irtosäleet kannella reiän vieressä (raati 6: katkeamisesta ei jäänyt mitään näkyviin): vaaleaa tuoretta puuta, oma pieni varjo katsojaa kohti. Ei hänen askeltensa kohdalla (z 0,65–0,95)
  for (const [dx, z, kul, pit, lev] of [[-0.125, 0.50, 0.35, 0.13, 0.024], [0.40, 0.455, -0.6, 0.095, 0.020], [0.475, 1.04, 1.0, 0.11, 0.022], [0.09, 0.43, -0.15, 0.07, 0.016]]) { const L = pit * P / 2, W = lev * P / 2, ps = [[-L, -W], [L * 0.6, -W * 0.7], [L, -W * 0.1], [L * 0.7, W * 0.6], [-L * 0.8, W]];
    for (const vj of [1, 0]) { c.save(); c.translate(X(dx) + (vj ? 0.007 * P : 0), Y(z) + (vj ? 0.018 * P : 0)); c.rotate(kul); polku(c, ps); c.fillStyle = vj ? 'rgba(58,30,66,0.40)' : lg(c, 0, -W, 0, W, [[0, '#F4DFB8'], [0.6, '#D9B88E'], [1, '#A88468']]); c.fill(); if (!vj) { c.strokeStyle = 'rgba(96,62,58,0.5)'; c.lineWidth = 1.5; c.beginPath(); c.moveTo(-L * 0.7, W * 0.1); c.lineTo(L * 0.6, -W * 0.2); c.stroke(); } c.restore(); } }
}
const reikaTaso = (x, alfa = 1) => ({ l: 'maa', alfa, z: 47.5, mk: [KANSI + 0.002, 0, 0, 0], rect: [x - LANKKU - RK.mx, RK.z0, x + LANKKU + RK.mx, RK.z1], kuva: kuva('reika4', Math.round((2 * LANKKU + 2 * RK.mx) * RK.px), Math.round((RK.z1 - RK.z0) * RK.px), reikaKuva), verkko: [1, 2] });
// hahmosta pois leikattavat alueet (metriä hänen jalkojensa kohdasta ox, oy), kun jalka on reiässä: reiän vieressä kansi on ehjä, eikä sen alle näy; reiän kohdalla
// lähempi reuna peittää sen, mikä jää sen taakse (säde kamerasta reunan yli hahmon tasoon z = PAIKKA_Z). Reunan hampaat seurataan kapeina pystykaistoina.
const reikaLeikkaus = (x, kam, ox, oy) => { const hx0 = x - LANKKU, hx1 = x + LANKKU, n = 24, out = [[-3, -1.5, hx0 + 0.004 - ox, KANSI - 0.012 - oy], [hx1 - 0.004 - ox, -1.5, 3, KANSI - 0.012 - oy]];
  for (let i = 0; i < n; i++) { const xa = lerp(hx0, hx1, i / n), xb = lerp(hx0, hx1, (i + 1) / n), xm = (xa + xb) / 2, xr = kam.x + (xm - kam.x) * (0.655 - kam.z) / (PAIKKA_Z - kam.z), zr = reikaReuna((xr - hx0) / (2 * LANKKU), 0), y = kam.y + (KANSI - kam.y) * (PAIKKA_Z - kam.z) / (zr - kam.z);
    out.push([xa - ox - 0.002, -1.5, xb - ox + 0.002, y - oy]); } return out; };

// ---- maailma
export function laituriMaailma(T, t) {
  const V = T.V || RUSKO, S = T.varjo === undefined ? VARJO_L : T.varjo, H = { x: 47, y: -0.4, z: 62, w: 62, h: 14 };   // harju oikealla
  const kauas = [ { l: 'kuva', kuva: kuva('selA', 4096, 300, selanne(3, 0.80, '#D9AFA6', '#C79AA4', 0)), x: -10, y: -0.2, z: 121, w: 250, h: 9.0, sumuK: 0 }, { l: 'kuva', kuva: kuva('selB', 4096, 260, selanne(8, 0.80, '#B98A9C', '#94708F', 0.10)), x: 30, y: -0.2, z: 114, w: 190, h: 6.2, sumuK: 0 }, { l: 'kuva', kuva: kuva('selC', 4096, 200, selanne(12, 0.66, '#C39AA0', '#9A7794', 0.20)), x: -42, y: -0.15, z: 106, w: 130, h: 4.4, sumuK: 0 } ];
  const hy = (u) => H.y + H.h * harjuY(u), puu = (u, h, s, dz = 0) => manty2(s, H.x - H.w / 2 + H.w * u, hy(u) - 0.4, H.z - 0.1 + dz, h, VIOL, { sumuK: 0.45, pieni: h < 7 });
  const harjuT = [ [0.075, 3.6, 11], [0.10, 4.4, 9], [0.125, 3.8, 4], [0.17, 5.4, 12], [0.19, 4.6, 3], [0.215, 5.2, 21], [0.262, 5.8, 14], [0.285, 5.0, 5], [0.31, 6.2, 8], [0.375, 6.0, 17], [0.40, 5.2, 23], [0.585, 5.6, 17], [0.61, 6.4, 8], [0.64, 5.4, 9], [0.67, 6.6, 23], [0.70, 5.8, 12], [0.735, 6.8, 21], [0.77, 6.0, 5] ].map(([u, h, s], i) => puu(u, h, s, 0.2 + 0.01 * i));
  const isot = [puu(0.470, 11.2, 14, -0.3), puu(0.512, 10.0, 5, -0.31)];
  const harjuK = { l: 'kuva', kuva: kuva('harjuL', 2400, 580, harju), x: H.x, y: H.y, z: H.z, w: H.w, h: H.h, sumuK: 0.35, havi: [H.y, H.y + 0.5, 0, 1] };
  const saaret = [[-27, 84, 11, 1.1], [-7.5, 94, 7, 0.7]].map(([x, z, w, h], i) => [{ l: 'kuva', kuva: kuva('saari' + i, 900, 120, (c, a, b) => { c.fillStyle = lg(c, 0, 0, 0, b, [[0, '#A97F97'], [1, '#8A6A8E']]); c.beginPath(); c.moveTo(0, b); c.bezierCurveTo(a * 0.2, b * 0.1, a * 0.7, -b * 0.05, a, b); c.fill(); }), x, y: -0.08, z, w, h, sumuK: 0.4 }, [[-0.26, 3.4, 4 + i], [-0.08, 4.4, 14 + i], [0.10, 3.8, 9 + i], [0.27, 2.8, 5 + i]].map(([d, k, s], j) => manty2(s, x + d * w, h * 0.45, z - 0.05 - j * 0.01, k, VIOL, { sumuK: 0.5, pieni: 1 }))]);
  const paalu = kuva('paalu2', 90, 240, PAALU), etupaalut = TOLPAT_X.map((x) => ({ l: 'kuva', kuva: paalu, x, y: -0.01, z: -0.045, w: 0.20, h: KANSI + 0.03, til: 0.2 })), takapaalut = TOLPAT_X.map((x) => ({ l: 'kuva', kuva: paalu, x, y: -0.01, z: 1.44, w: 0.20, h: 0.27, jz: 60.5, til: 0.2 }));
  const kansi = { l: 'maa', z: 50, mk: [KANSI, 0, 0, 0], rect: SIVU, kuva: kansiKuva(), verkko: [2, 24] }, reika = T.poikki ? reikaTaso(T.poikki, T.poikkiA ?? 1) : null;
  const kylki = kuva('kylki', 8, 8, (c) => { c.fillStyle = '#573A4B'; c.fillRect(0, 0, 8, 8); }), alla = Array.from({ length: 40 }, (_, i) => ({ l: 'maa', z: 60 - 0.02 * i, mk: [0.22 + (KANSI - 0.003 - 0.22) * i / 39, 0, 0, 0], rect: SIVU, kuva: kylki, verkko: [1, 1], sumuK: 0.2 }));
  const otsa = { l: 'kuva', kuva: kuva('otsalauta', 4096, 80, OTSA), x: (SIVU[0] + SIVU[2]) / 2, y: 0.21, z: -0.001, w: SIVU[2] - SIVU[0], h: KANSI - 0.21 + 0.012 };
  const tolpat = TOLPAT_X.slice(2, -1).map((x) => ({ l: 'kuva', kuva: kuva('pollari', 200, 550, TOLPPA), x, y: KANSI - 0.004, z: 1.44, w: 0.20, h: 0.55, jaa: true, til: 0.2 }));   // takarivin paalut nousevat kannen läpi puoli metriä
  const laitVarjo = { l: 'maa', z: 99, mk: [0.002, 0, 0, 0], rect: [SIVU[0] - 0.07, -1.03, SIVU[2] + 0.37, 1.50], kuva: kuva('lvarjo4', 2048, 256, SUMEA(VARJOVARI, 14)), verkko: [1, 1] };   // laiturin oma varjo jäällä: kansi 0,42 m korkealla -> 0,87 m katsojaa kohti. Hahmon, pyörän ja paalujen varjot jatkuvat sen etureunasta
  const penkkiVarjoJaa = { l: 'maa', z: 98.9, mk: [0.003, 0, 0, 0], rect: [PENKKI.x0 + 0.61 - 0.10, PENKKI.z0 - 1.70 - 0.05, PENKKI.x1 + 0.61 + 0.10, -0.86], kuva: kuva('pvarjoJaa2', 512, 128, SUMEA(VARJOVARI, 10)), verkko: [1, 1] };
  // istuinlevyn varjo kannella penkin edessä (levy 0,40 m kannen yläpuolella -> 0,83 m katsojaa kohti, 0,30 m oikealle); kannen reunan yli menevä osa on jäällä laiturin oman varjon jatkona
  const penkkiVarjoKansi = { l: 'maa', z: 48.1, mk: [KANSI + 0.003, 0, 0, 0], rect: [PENKKI.x0 + 0.30 - 0.05, -0.06, PENKKI.x1 + 0.30 + 0.05, PENKKI.z1 - 0.83 + 0.03], kuva: kuva('pvarjoKansi', 512, 128, SUMEA('rgba(70,42,96,0.50)', 9)), verkko: [1, 1] };   // istuinlevyn varjo jäällä (levy on vaakataso: heittovarjo syntyy vain pystykuvista)
  const pyora = !T.eiPyoraa && { l: 'kuva', kuva: kuva('pyoraL', 2000, 1500, pyoraKuva), x: PYORA_P.x + 0.106, y: KANSI - 0.03, z: PYORA_P.z, w: 1.92, h: 1.44, til: 0.3, jaa: true };
  // penkki laiturin suuntaan: kaksi sivukehikkoa (jalat, sidepuu, istuinlaudan reuna) ja istuinlevy vaakatasona. Piirtojärjestys: takakehikko, levy, puhelin, hahmo, etukehikko
  const pk = PENKKI, pkW = pk.x1 - pk.x0, pkX = (pk.x0 + pk.x1) / 2, pSivu = kuva('penkkiSivu', 1250, 400, penkinSivu), sivu = (z, s) => ({ l: 'kuva', kuva: pSivu, x: pkX, y: KANSI, z, w: pkW, h: pk.y - KANSI, til: 0.1, savy: s });
  const penkki = [sivu(pk.z1, [0.80, 0.76, 0.82]), { l: 'maa', z: 0.90, mk: [pk.y, 0, 0, 0], rect: [pk.x0, pk.z0, pk.x1, pk.z1], kuva: kuva('penkkiKansi4', 1250, 400, penkinKansi), verkko: [2, 2], sumuK: 0.1 },
    T.puh && puhPenkilla(T.puh.valo ?? 0)];
  // hän istuu penkin etureunalla: hahmon taso (z 0,75) on heti etukehikon (z 0,735) takana. Istuin jää hänen taakseen; etukehikko ja lumen reuna piirretään hänen jälkeensä, ja hahmosta
  // leikataan pois se, mikä jäisi istuimen pinnan alle penkin kohdalla (ISTUU_L): takin helma ja reisi päättyvät istuinlaudan yläreunaan (raati 3: upposi penkkiin; 4: liimattu eteen; 5: penkin takana)
  const penkkiEtu = [{ l: 'kuva', kuva: kuva('penkkiLumi3', 400, 34, (c, w, h) => { c.fillStyle = lg(c, 0, 0, 0, h, [[0, '#D9C4DC'], [1, '#B9A0C6']]); c.beginPath(); c.moveTo(0, h); c.lineTo(0, h * 0.30); c.bezierCurveTo(w * 0.25, -h * 0.10, w * 0.62, h * 0.10, w, h); c.fill(); }), x: pk.x0 + 0.15, y: pk.y - 0.001, z: pk.z0 - 0.002, jz: 0.77, w: 0.30, h: 0.030 },
    { ...sivu(pk.z0), jz: 0.76 }];   // etukehikko piirretään juuri ennen häntä (hahmo 0,75): takin helma saa roikkua etulaudan yli (HELMA)
  const hahmo = (T.kull ? [T.kull].flat(9) : []).filter((q) => q?.l === 'kuva'), ven = vene(), heittajat = [tolpat, hahmo, pyora, penkki, penkkiEtu].flat(9).filter((q) => q && q.l === 'kuva');
  return maailma(V, MAA, [
    taivas(V, 130, -1.5, 78, { kajo: { x: AU.x, y: 4, r: 30, k: 0.8, v: ker(lin('#FFD59A'), 0.55) } }),
    { l: 'kehra', x: AU.x, y: AU.y + (T.auY ?? 0), z: 129.6, r: 17, v: [0.36, 0.26, 0.13, 0.5], pot: 1.6 }, { l: 'kuva', kuva: kuva('aurinko', 512, 512, (c, w) => { c.fillStyle = '#FFF6DE'; c.beginPath(); c.arc(w / 2, w / 2, w * 0.49, 0, 2 * PI); c.fill(); }), x: AU.x, y: AU.y + (T.auY ?? 0) - 4.6, z: 129.5, w: 9.2, h: 9.2, omavalo: 1, savy: [1.25, 1.2, 1.1], sumuK: 0 },
    kauas, kyla(T.kylaX ?? 12.5, 1.75, 105, (T.kylaK ?? 1.15) * (1 + 0.10 * Math.sin(t * 1.9) * Math.sin(t * 0.73)), T.kylaS ?? 1.6),
    maaTaso('laituri', [-140, -19, 140, 104], 103.5, { px: 3000, piirto: jaaKuva, verkko: [8, 40], sumuK: 0.25 }),
    peilaus([harjuK, harjuT, isot, saaret], { k: 0.22, syvyys: 9, jz: 101 }), { l: 'kuva', kuva: kuva('kiiltopylvas', 300, 1200, (c, w, h) => { const R = rnd(9); for (let i = 0; i < 150; i++) { const v = R(), y = h * v, l = w * (0.10 + 0.34 * R()) * (0.35 + 0.65 * v); c.fillStyle = al('#FFF3D0', 0.75 * (1 - 0.5 * v)); c.fillRect(w * (0.5 + (R() - 0.5) * 0.5) - l / 2, y, l, 2 + 4 * v * R()); } }), x: AU.x * 0.80, y: -26, z: 100, w: 8, h: 26, omavalo: 1, lisaava: true, savy: [0.55, 0.42, 0.26], sumuK: 0 },
    harjuK, harjuT, isot, saaret, laitVarjo, penkkiVarjoJaa, takapaalut,
    varjot(heittajat, { ...S, maa: 0, z: 98, raja: [-80, -60, 40, -0.80] }),   // varjot jäällä: jatkuvat laiturin oman varjon etureunasta katsojaa kohti
    alla, kansi, rantaTasot(), vanhatJaljet(), T.jaljet || [], ven,
    penkkiVarjoKansi, varjot(heittajat, { ...S, k: (S?.k ?? 0.4) * 1.35, maa: KANSI, z: 48, raja: [SIVU[0], SIVU[1], RANTA.x, SIVU[3]] }), reika,   // varjot kannella: eivät jatku kannen reunan yli
    varjot([hahmo, ven].flat(9), { ...S, maa: KANSI + 0.012, z: 48, raja: [RANTA.x - 0.3, 0, 30, 1.72] }),   // varjot rannan lumella laiturin tasalla
    tolpat, penkki, T.kull, penkkiEtu, pyora, etupaalut, otsa, rantaEtu(), varjot([hahmo, ven].flat(9), { ...S, maa: KANSI + 0.012, z: -2, raja: [RANTA.x - 0.75, -9, 30, 0], rajaP: 0.65 }), T.lisat,   // rajaP: kinoksen harjalla pinta kaartuu alas jäälle, varjo häipyy siihen (kova pystyraja näkyi saumana lumessa)
    I.ajolumi(T.kx ?? -12, 5, 30, T.tuuli ?? 0, T.ajo ?? 0.5, { z: 87, L: 34 }), I.ajolumi(T.kx ?? -12, -9, -1.2, T.tuuli ?? 0, (T.ajo ?? 0.5) * 0.8, { z: 86.9, L: 22 }), T.sade && lumisade(T.sade.x ?? 0, -0.2, T.sade.z ?? -6, 14, 12, T.sade.n ?? 900, { koko: 0.026, vaj: 0.31, aika: t, alfa: 0.7 }) ],
    T.pisteet || []);
}

// ---- ranta laiturin päässä oikealla. Lumi on kannen tasalla (laiturin pää jää lumen alle). Laiturin edessä (z < 0) ranta on oikeaa maata: tasopino nousee jäältä
// kannen tasalle (rinne), rantaviiva kaartuu etualalla järvelle päin ja jatkuu kuvan alareunan yli. Takana rinne nousee kohti harjua. Vene on vedetty lumelle kumolleen.
const RW = 24, RUN = 1.35, NB = 22, RX0 = 1.9;   // rinteen pituus, kerrosten määrä, kuvan vasen marginaali (m)
const penkkaY = (u) => 0.21 * smoother(0, 0.11, u) + 0.71 * Math.pow(u, 1.5) + 0.012 * Math.sin(u * 23) * smooth(0.04, 0.14, u);
function takaPenkka(c, w, h) { const R = rnd(5), ps = [[0, h]]; for (let i = 0; i <= 200; i++) { const u = i / 200; ps.push([w * u, h * (1 - penkkaY(u))]); } ps.push([w, h]); polku(c, ps); c.fillStyle = lg(c, 0, 0, 0, h, [[0, '#FFF4F2'], [0.5, '#F1DEE8'], [1, '#E4D0E2']]); c.fill(); c.save(); c.clip();
  for (let i = 0; i < 60; i++) { const u = R(), y = h * (1 - penkkaY(u) * R() * 0.9); c.fillStyle = al(i % 2 ? '#FFFFFF' : '#B99CC6', 0.14); c.beginPath(); c.ellipse(w * u, y, w * (0.012 + 0.03 * R()), h * (0.012 + 0.02 * R()), -0.10, 0, 2 * PI); c.fill(); } c.restore();
  // vastavalo: harjan reunassa kapea valoisa juova (aurinko on penkan takana vasemmalla). Ilman sitä penkan alku näytti litteältä harmaalta kiilalta (raadit 3 ja 5)
  for (const [lw, a] of [[14, 0.25], [5, 0.85]]) { c.strokeStyle = al('#FFF4E6', a); c.lineWidth = lw; c.lineJoin = 'round'; c.beginPath(); for (let i = 0; i <= 200; i++) { const u = i / 200, x = w * u, y = h * (1 - penkkaY(u)) + lw * 0.45; i ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke(); } }
// rannan lumi laiturin tasalla (z 0..1,8), kuvan yläreuna = kauempi reuna. Vasen reuna on lumen kieleke laiturin lankkujen päällä: peittävä, epäsäännöllinen (ei läpikuultavaa häivytystä)
function rantaLumi(c, w, h) { const R = rnd(23), pm = w / RW, ps = [[w + 4, -4]]; for (let i = 0; i <= 60; i++) { const u = i / 60, k = 1 - Math.pow(u, 6); ps.push([pm * (0.9 + k * (0.13 * Math.sin(u * 4.4 + 0.9) + 0.035 * Math.sin(u * 11 + 2))), h * u]); } ps.push([w + 4, h + 4]);
  c.save(); polku(c, ps); c.clip(); c.fillStyle = lg(c, 0, 0, 0, h, [[0, '#E9D7E5'], [0.45, '#F1E1EA'], [1, '#F5E7EE']]); c.fillRect(0, 0, w, h); for (let i = 0; i < 160; i++) { c.fillStyle = al(i % 2 ? '#FFFFFF' : '#C3A8CF', 0.12); c.beginPath(); c.ellipse(w * R(), h * R(), w * (0.004 + 0.012 * R()), h * (0.05 + 0.12 * R()), 0, 0, 2 * PI); c.fill(); }
  c.filter = 'blur(3px)'; c.strokeStyle = 'rgba(150,122,176,0.40)'; c.lineWidth = 7; c.beginPath(); ps.slice(1, -1).forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y))); c.stroke(); c.restore();   // kielekkeen reuna
  c.globalCompositeOperation = 'destination-out'; c.fillStyle = lg(c, 0, 0, 0, h * 0.20, [[0, 'rgba(0,0,0,1)'], [1, 'rgba(0,0,0,0)']]); c.fillRect(0, 0, w, h * 0.20); c.globalCompositeOperation = 'source-over'; }   // takana rinne jatkuu samalla värillä (ei suoraa rajaa)
// rannan lumi laiturin edessä (z -9..0), kuvan yläreuna = z 0. Vasen reuna = rantaviiva: kaartuu etualalla järvelle päin, pieniä mutkia
const rantaReuna = (v) => RX0 - 1.45 * (1 - Math.exp(-v * 5.5)) - 0.25 * v + 0.05 * Math.sin(v * 23 + 1) * smooth(0, 0.05, v) + 0.03 * Math.sin(v * 61) * smooth(0, 0.05, v);
function rantaEtuKuva(c, w, h) { const R = rnd(31), pm = w / (RW + RX0), ps = [[w + 4, -4]]; for (let i = 0; i <= 120; i++) { const v = i / 120; ps.push([pm * rantaReuna(v), h * v]); } ps.push([w + 4, h + 4]);
  c.save(); polku(c, ps); c.clip(); c.fillStyle = lg(c, 0, 0, 0, h, [[0, '#F5E7EE'], [1, '#F9EEF3']]); c.fillRect(0, 0, w, h); for (let i = 0; i < 200; i++) { c.fillStyle = al(i % 2 ? '#FFFFFF' : '#C3A8CF', 0.10); c.beginPath(); c.ellipse(w * R(), h * R(), w * (0.004 + 0.012 * R()), h * (0.02 + 0.05 * R()), 0, 0, 2 * PI); c.fill(); } c.restore(); }
const rantaTasot = () => [{ l: 'maa', z: 49.5, mk: [KANSI + 0.012, 0, 0, 0], rect: [RANTA.x - 0.9, 0, RANTA.x - 0.9 + RW, 1.80], kuva: kuva('rantalumi5', 4096, 307, rantaLumi), verkko: [8, 2], sumuK: 0.15 },
  { l: 'kuva', kuva: kuva('takapenkka2', 4096, 444, takaPenkka), x: RANTA.x - 2.3 + RW / 2, y: -0.02, z: 1.78, w: RW, h: 2.6, jz: 61, sumuK: 0.15, jaa: true }];   // jz: piirretään ennen laituria ja rannan lumitasoa (muuten sen alaosa peittäisi lumen ja varjot)
// rinne laiturin edessä: NB vaakatasoa jäältä kannen tasalle, jokainen ylempi alkaa vähän kauempaa rannasta (kupera kinos: jyrkkä juuri, pyöreä harja). Piirretään viimeisenä: se on lähimpänä katsojaa
const rinneVarjo = (i, d) => kuva('rvarjo' + i, 1024, 64, (c, w, h) => { const pm = w / 8, D = d + 0.14, ps = [[w + 4, -2]]; for (let k = 0; k <= 16; k++) { const zz = D * k / 16; ps.push([pm * rantaReuna(zz / 9), h * k / 16]); } ps.push([w + 4, h + 2]);
  c.save(); polku(c, ps); c.clip(); c.fillStyle = lg(c, 0, 0, 0, h, [[0, 'rgba(70,42,96,0.46)'], [d / D * 0.80, 'rgba(70,42,96,0.44)'], [1, 'rgba(70,42,96,0)']]); c.fillRect(0, 0, w, h); c.restore(); });
const rantaEtu = () => { const kv = kuva('rantaetu', 4096, 640, rantaEtuKuva); return Array.from({ length: NB }, (_, i) => { const v = i / (NB - 1), s = 0.5 - Math.sin(Math.asin(1 - 2 * v) / 3), x0 = RANTA.x - RX0 - RUN * (1 - s) + (0.05 * Math.sin(i * 0.75 + 0.6) + 0.025 * Math.sin(i * 1.9)) * Math.sin(PI * v), t = 0.90 + 0.10 * Math.pow(v, 0.7), y = 0.004 + (KANSI + 0.008) * v, d = (KANSI - y) * -VARJO_L.dz;
  return [{ l: 'maa', z: -1 - 0.001 * i, mk: [y, 0, 0, 0], rect: [x0, -9, x0 + RW + RX0, 0], kuva: kv, verkko: [6, 12], sumuK: 0.15, savy: [t, t * (0.97 + 0.03 * v * v), Math.min(1, t * (1.06 - 0.06 * v * v))] },
    d > 0.03 && { l: 'maa', z: -1 - 0.001 * i - 0.0005, mk: [y + 0.001, 0, 0, 0], rect: [x0, -d - 0.14, x0 + 8, 0], kuva: rinneVarjo(i, d), verkko: [1, 1], sumuK: 0.15 }]; }).flat(); };   // laiturin varjo rinteellä: jokainen kerros saa oman, kerroksen korkeuden mukaan lyhenevän kaistan

// vene: puinen soutuvene kumollaan lumella, perä vasemmalla, keula oikealla. Köli ja keularanka kaartuvat keulassa maahan, perässä suora peräpeili, limilaudat yhtyvät keulaan;
// katsojan puoli on varjossa (aurinko takana), kölin päällä vastavalon reuna, laita on lumen sisässä (kinos nousee kylkeä vasten, ei omaa ääriviivaa)
function veneKuva(c, w, h) { const pm = w / 4.2, X = (m) => (m + 0.3) * pm, Y = (m) => h * 0.86 - m * pm, R = rnd(13);
  const koli = [[-0.17, 0.07], [-0.10, 0.27], [0.03, 0.42], [0.22, 0.50], [0.5, 0.535], [1.3, 0.56], [2.1, 0.55], [2.75, 0.50], [3.15, 0.41], [3.42, 0.27], [3.58, 0.08]], kY = (x) => { for (let i = 1; i < koli.length; i++) if (x <= koli[i][0]) { const [a, b] = [koli[i - 1], koli[i]], u = (x - a[0]) / (b[0] - a[0]); return a[1] + (b[1] - a[1]) * u; } return 0.08; };
  const laita = (x) => 0.03 + 0.05 * Math.pow(Math.abs(x - 1.6) / 1.9, 2.2), runko = [...koli.map(([a, b]) => [X(a), Y(b)])]; for (let i = 20; i >= 0; i--) { const x = -0.17 + 3.75 * i / 20; runko.push([X(x), Y(laita(x) - 0.03)]); }
  M.kaari(c, runko); c.fillStyle = lg(c, 0, Y(0.56), 0, Y(0), [[0, '#8E6A6C'], [0.4, '#6C4A58'], [1, '#4A3246']]); c.fill(); c.save(); c.clip();
  for (let k = 1; k <= 4; k++) { c.strokeStyle = 'rgba(40,22,40,0.60)'; c.lineWidth = pm * 0.012; c.beginPath(); for (let i = 0; i <= 50; i++) { const x = -0.17 + 3.75 * i / 50, y = lerp(kY(x), laita(x), k / 5); i ? c.lineTo(X(x), Y(y)) : c.moveTo(X(x), Y(y)); } c.stroke(); c.strokeStyle = 'rgba(236,196,170,0.20)'; c.lineWidth = pm * 0.006; c.beginPath(); for (let i = 0; i <= 50; i++) { const x = -0.17 + 3.75 * i / 50, y = lerp(kY(x), laita(x), k / 5) - 0.014; i ? c.lineTo(X(x), Y(y)) : c.moveTo(X(x), Y(y)); } c.stroke(); }
  c.restore();
  c.strokeStyle = '#3A2636'; c.lineWidth = pm * 0.045; c.lineJoin = 'round'; c.lineCap = 'round'; c.beginPath(); koli.forEach(([a, b], i) => (i ? c.lineTo(X(a), Y(b)) : c.moveTo(X(a), Y(b)))); c.stroke();
  c.strokeStyle = '#F2C8A4'; c.lineWidth = pm * 0.010; c.beginPath(); koli.slice(2, 9).forEach(([a, b], i) => (i ? c.lineTo(X(a), Y(b + 0.022)) : c.moveTo(X(a), Y(b + 0.022)))); c.stroke();   // vastavalo kölin päällä
  { const ps = [], xa = 0.30, xb = 2.95, n = 40; for (let i = 0; i <= n; i++) { const u = i / n, x = lerp(xa, xb, u); ps.push([X(x), Y(kY(x) + 0.018 + (0.030 + 0.012 * Math.sin(u * 11 + 1) + 0.008 * Math.sin(u * 27)) * Math.pow(Math.sin(PI * u), 0.5))]); } for (let i = n; i >= 0; i--) { const x = lerp(xa, xb, i / n); ps.push([X(x), Y(kY(x) + 0.014)]); }
    polku(c, ps); c.fillStyle = lg(c, 0, Y(0.63), 0, Y(0.50), [[0, '#FFF6F2'], [1, '#DCC8DC']]); c.fill(); }   // lunta kölin päällä yhtenä ohuena kaistana (raati 4: kaksi laikkua näyttivät irtolevyiltä)
  const kin = [[0, h]]; for (let i = 0; i <= 80; i++) { const u = i / 80, x = -0.3 + 4.2 * u; kin.push([w * u, Y(0.02 + (0.10 + 0.05 * Math.sin(u * 9 + 1) + 0.03 * Math.sin(u * 27)) * Math.pow(Math.sin(PI * u), 0.45) + 0.05 * Math.exp(-(((x - 3.5) / 0.35) ** 2)) + 0.05 * Math.exp(-(((x + 0.12) / 0.30) ** 2)))]); } kin.push([w, h]);
  polku(c, kin); c.fillStyle = lg(c, 0, Y(0.18), 0, h, [[0, '#E2D2E2'], [0.32, '#DDCCDE'], [0.60, 'rgba(221,204,222,0)'], [1, 'rgba(221,204,222,0)']]); c.fill(); }   // kinos veneen katsojan puolella on veneen omassa varjossa: sama sävy kuin heittovarjolla (raati 4: valkoinen tyyny)
const vene = () => [{ l: 'kuva', kuva: kuva('rantavene7', 2310, 400, veneKuva), x: 2.75, y: KANSI - 0.09, z: 1.45, w: 4.2, h: 0.727, sumuK: 0.15, til: 0.2 }];


// penkki: istuinlevy ylhäältä (kuvan leveys = pituus laiturin suuntaan, yläreuna = kauempi laita): kolme lautaa pituussuuntaan. Järvenpuoleisessa päässä on lunta, hänen päänsä on puhdas
function penkinKansi(c, w, h) { const R = rnd(4); c.fillStyle = '#4A3038'; c.fillRect(0, 0, w, h); for (let k = 0; k < 3; k++) { const y0 = h * (k / 3 + 0.010), y1 = h * ((k + 1) / 3 - 0.010); c.fillStyle = lg(c, 0, y0, 0, y1, [[0, '#BE9076'], [1, '#A87862']]); c.fillRect(0, y0, w, y1 - y0);
    for (let i = 0; i < 12; i++) { c.strokeStyle = al(R() < 0.5 ? '#7C544A' : '#D8AE92', 0.35); c.lineWidth = 2; const y = y0 + (y1 - y0) * (0.1 + 0.8 * R()), x = w * R(), l = w * (0.15 + 0.4 * R()); c.beginPath(); c.moveTo(x, y); c.bezierCurveTo(x + l * 0.3, y + 3, x + l * 0.7, y - 3, x + l, y + 1); c.stroke(); } }
  const ps = [[0, -2]]; for (let i = 0; i <= 24; i++) { const u = i / 24; ps.push([w * (0.29 - 0.055 * Math.pow(Math.abs(2 * u - 1), 2.2) + 0.012 * Math.sin(u * 5.1 + 0.6)), h * u]); } ps.push([0, h + 2]); polku(c, ps); c.fillStyle = lg(c, 0, 0, 0, h, [[0, '#CDB8D4'], [0.35, '#EBDCE8'], [1, '#FBF0F2']]); c.fill(); c.strokeStyle = 'rgba(150,120,170,0.55)'; c.lineWidth = 5; c.beginPath(); c.moveTo(w * 0.26, 2.5); c.lineTo(2.5, 2.5); c.lineTo(2.5, h - 2.5); c.stroke(); }   // lumen kauempi reuna on varjon puolella: erottuu takana olevasta jäästä
// penkki sivulta (1,25 x 0,40 m): istuinlaudan reuna ylhäällä, kaksi jalkaa ja sidepuu
function penkinSivu(c, w, h) { c.fillStyle = lg(c, 0, 0, 0, h, [[0, '#8C6258'], [1, '#5E3E44']]); for (const u of [0.075, 0.925]) c.fillRect(w * (u - 0.030), h * 0.10, w * 0.060, h * 0.90); c.fillRect(w * 0.075, h * 0.58, w * 0.85, h * 0.10);
  c.globalCompositeOperation = 'source-atop'; c.fillStyle = 'rgba(30,14,28,0.30)'; c.fillRect(0, h * 0.10, w, h * 0.09); c.globalCompositeOperation = 'source-over';
  c.fillStyle = lg(c, 0, 0, 0, h * 0.12, [[0, '#C79A7E'], [1, '#9E7262']]); c.fillRect(0, 0, w, h * 0.115); c.fillStyle = 'rgba(255,230,205,0.5)'; c.fillRect(0, 0, w, h * 0.014); }

// PUHELIN ESINEENÄ suoraan ylhäältä (w x h = 0,072 x 0,150 m): tumma runko, ruutu; valo 0..1 = kutsu ruudulla (I.kutsukuva: sama talo kuin perillä)
function puhelinYlhaalta(c, w, h, valo) {
  c.fillStyle = '#171A26'; c.beginPath(); c.roundRect(0, 0, w, h, w * 0.15); c.fill(); c.strokeStyle = 'rgba(255,214,186,0.40)'; c.lineWidth = Math.max(1, w * 0.012); c.beginPath(); c.roundRect(w * 0.012, w * 0.012, w * 0.976, h - w * 0.024, w * 0.14); c.stroke();
  const m = w * 0.055, sw = w - 2 * m, sh = h - 2 * m; c.save(); c.beginPath(); c.roundRect(m, m, sw, sh, w * 0.10); c.clip(); c.translate(m, m);
  c.fillStyle = lg(c, 0, 0, sw, sh, [[0, '#6C5878'], [0.45, '#3A2F4C'], [1, '#1B1830']]); c.fillRect(0, 0, sw, sh); c.fillStyle = 'rgba(255,214,180,0.13)'; c.beginPath(); c.moveTo(sw * 0.10, 0); c.lineTo(sw * 0.55, 0); c.lineTo(0, sh * 0.42); c.lineTo(0, sh * 0.16); c.fill();
  if (valo > 0) { c.globalAlpha = valo; I.kutsukuva(c, sw, sh); c.globalAlpha = 1; }
  c.restore();
}
export const puhelinKuva = I.kutsukuva;   // vanha nimi: kutsu on yhteinen (ilta.js)
// PUHELIN PENKILLÄ sivukuvissa (T.puh = { valo }): yläpinta vaakatasona (ruutu ylöspäin, yläpää järvelle päin) ja syrjä katsojaan. Paikka, koko ja värit ovat samat kuin rigin
// puhelimella sillä hetkellä, kun hänen kätensä tarttuu siihen (TOIMINNOT.puhelinPenkilta): esine ei hyppää, kun se siirtyy penkiltä käteen.
const puhYla = (v) => kuva('puhYla' + v, 300, 144, (c, w, h) => { c.translate(0, h); c.rotate(-PI / 2); puhelinYlhaalta(c, h, w, v); });
const puhPenkilla = (valo) => { const r = [PUH.x - PUH.pit / 2, PUH.z - PUH.lev / 2, PUH.x + PUH.pit / 2, PUH.z + PUH.lev / 2], y = PENKKI.y + PUH.pak + 0.001;
  return [{ l: 'maa', z: 0.80, mk: [y, 0, 0, 0], rect: r, kuva: puhYla(0), verkko: [1, 1], sumuK: 0 }, valo > 0.003 && { l: 'maa', z: 0.799, mk: [y, 0, 0, 0], rect: r, kuva: puhYla(1), verkko: [1, 1], sumuK: 0, alfa: valo },
    { l: 'kuva', kuva: kuva('puhSyrja', 322, 38, (c, w, h) => { c.fillStyle = '#8E96B4'; c.beginPath(); c.roundRect(0, 0, w, h, h * 0.4); c.fill(); c.fillStyle = '#232838'; c.beginPath(); c.roundRect(6, 6, w - 12, h - 12, h * 0.3); c.fill(); }), x: PUH.x, y: PENKKI.y - 0.002, z: PUH.z - PUH.lev / 2, jz: 0.798, w: PUH.pit + 0.006, h: PUH.pak + 0.006, sumuK: 0, til: 0 }]; };
// rigin otekohta (yksiköt jaloista): puhelimen alakolmannes, levyn keskiviiva. Puhelin on penkin keskellä (z 0,935), hahmon taso penkin etureunalla (z 0,75):
// otekohta heijastetaan kamerasta hahmon tasoon, jolloin käsi osuu kuvassa puhelimeen (käsi kurkottaa syvemmälle penkille)
const PUH_OTE = (kam) => { const g = [PUH.x + PUH.pit / 2 - 0.30 * PUH.pit, PENKKI.y + 0.0068], k = kam || { x: g[0], y: g[1], z: -5 }, q = (PAIKKA_Z - k.z) / (PUH.z - k.z); return [(k.x + (g[0] - k.x) * q - PAIKKA.x) / 0.24, (k.y + (g[1] - k.y) * q - PAIKKA.y) / 0.24]; };
// 1B ESINEKUVA: penkki suoraan ylhäältä. Kuvan yläreuna = järven suunta (-x), oikea reuna = penkin kauempi laita (+z). Kuva-ala 0,60 x 0,34 m: penkin kolme lautaa pystyssä,
// molemmin puolin laiturin kansi 0,4 m alempana (lankut vaakaan, epäterävinä; katsojan puoli on penkin varjossa), ylhäällä penkin lumisen pään reuna. Puhelin makaa laudoilla.
const YLH = { xk: -15.335, kork: 0.3375 };
function penkkiYlhaalta(c, w, h, valo) {
  const P = h / YLH.kork, X = (z) => w / 2 + (z - PUH.z) * P, Y = (x) => h / 2 + (x - YLH.xk) * P, R = rnd(21), KD = 0.56, lk = LANKKU * P * KD, YD = (x) => h / 2 + (x - YLH.xk) * P * KD, xa = SIVU[0] + Math.floor((YLH.xk - YLH.kork / KD - SIVU[0]) / LANKKU) * LANKKU;
  // kansi on 0,4 m penkkiä alempana: sen lankut näkyvät pienempinä (KD) kuin penkin laudat, raot tummina, syyt näkyvissä (raati 3: sivut näyttivät litteiltä kentiltä)
  c.fillStyle = '#4A303C'; c.fillRect(0, 0, w, h); c.save(); c.filter = 'blur(3.5px)'; for (let x = xa; YD(x) < h + lk; x += LANKKU) { const y = YD(x); c.fillStyle = sek('#B8826A', '#A06E5E', R()); c.fillRect(-30, y + 5, w + 60, lk - 10); for (let i = 0; i < 9; i++) { c.strokeStyle = al(R() < 0.5 ? '#8A5A54' : '#DDB08E', 0.30); c.lineWidth = 3; const yy = y + lk * (0.15 + 0.7 * R()), xs = w * (R() * 1.2 - 0.1); c.beginPath(); c.moveTo(xs, yy); c.lineTo(xs + w * (0.08 + 0.2 * R()), yy + 3 * (R() - 0.5)); c.stroke(); } } c.restore();
  const bx0 = X(PENKKI.z0), bx1 = X(PENKKI.z1), bw = (bx1 - bx0) / 3; c.fillStyle = 'rgba(58,34,84,0.46)'; c.fillRect(0, 0, bx0 + 2, h); c.fillStyle = 'rgba(58,34,84,0.10)'; c.fillRect(bx1 - 2, 0, w, h);   // penkin varjo kannella lankeaa katsojan puolelle (kuvassa vasemmalle)
  c.fillStyle = '#3A2530'; c.fillRect(bx0, -4, bx1 - bx0, h + 8);
  for (let k = 0; k < 3; k++) { const a = bx0 + k * bw + P * 0.0028, b = bx0 + (k + 1) * bw - P * 0.0028, Q = rnd(5 + k * 4); c.save(); c.beginPath(); c.rect(a, -4, b - a, h + 8); c.clip(); c.fillStyle = lg(c, a, 0, b, 0, [[0, '#B6866A'], [0.5, '#BE8E72'], [1, '#C89A7C']]); c.fillRect(a, -4, b - a, h + 8);
    for (let i = 0; i < 70; i++) { const x = a + (b - a) * Q(), y = h * (Q() * 1.3 - 0.15), l = h * (0.12 + 0.5 * Q()); c.strokeStyle = al(Q() < 0.55 ? '#7E5448' : '#E4BA98', 0.16 + 0.22 * Q()); c.lineWidth = 1.5 + 3.5 * Q(); c.beginPath(); c.moveTo(x, y); c.bezierCurveTo(x + 7 * (Q() - 0.5), y + l * 0.3, x + 7 * (Q() - 0.5), y + l * 0.7, x + 5 * (Q() - 0.5), y + l); c.stroke(); } c.restore(); }
  c.fillStyle = 'rgba(255,224,196,0.40)'; c.fillRect(bx1 - P * 0.004, 0, P * 0.004, h);   // aurinko osuu kauempaan laitaan
  // (penkin lumi jää kuva-alan yläpuolelle: sitä ei piirretä tähän kuvaan)
  // puhelin: makaa laudoilla pystyssä kuvassa (yläpää järvelle päin), tiukka kosketusvarjo vasemmalle alas
  const pw = PUH.lev * P, ph = PUH.pit * P, cx = X(PUH.z), cy = Y(PUH.x);
  if (valo > 0) { c.save(); c.globalCompositeOperation = 'lighter'; c.fillStyle = rg(c, cx, cy, ph * 0.30, ph * 0.85, [[0, `rgba(120,140,215,${0.10 * valo})`], [0.6, `rgba(120,135,205,${0.03 * valo})`], [1, 'rgba(120,130,200,0)']]); c.fillRect(0, 0, w, h); c.restore(); }
  c.save(); c.filter = 'blur(6px)'; c.fillStyle = 'rgba(48,26,70,0.62)'; c.beginPath(); c.roundRect(cx - pw / 2 - P * 0.010, cy - ph / 2 + P * 0.004, pw, ph, pw * 0.15); c.fill(); c.restore();
  c.save(); c.translate(cx - pw / 2, cy - ph / 2); puhelinYlhaalta(c, pw, ph, valo); c.restore();
}
// ---- otokset. Ankkuritaulukko: liuku alku_viulut–klarinetti_laskee · puhelin teema_oboet · valo kasvoilla torven_painot, pois harmonia_vaihto_004, takaisin aksentti_A_002 ·
// nousu puhallinpaisutus · talutus A_jouset, pysähdys ja katse taakse A_kaari, lähtö A_syoksy · lankku aksentti_A_003 · ajolumi orkesterin voimasta (tuuli) · aurinko laskee koko ajan
const LAAJA = { x: -6.4, y: 2.5, z: -16.4, f: 0.37, sy: -0.10, kohd: 17.2, aukko: 4 }, LAHELLA = { x: -13.5, y: 1.5, z: -5.4, f: 0.37, sy: -0.04, kohd: 6.2, aukko: 4 };   // laaja kuva näyttää koko laiturin: penkki järven päässä vasemmalla, ranta oikealla
const auY = (t) => -0.055 * t, ISTUIN = { ...ASENNOT.penkilla, istuinLaji: 'ei', ilme: { ...I.ILMEET.lepo, katseY: 0.25 } };
const PAIKKA = { x: PENKKI.x1 - 0.10, y: KANSI + 0.012, z: PAIKKA_Z }, KYLA_X = 19;   // kylän valot pysyvät paikallaan maailmassa (raati 6: valot liukuivat kameran mukana harjun mäntyjen runkojen päälle); 19 = selän takana vapaalla horisontilla koko K2:n ajon ajan
// istuvasta hahmosta leikataan pois se, mikä jäisi istuinlaudan pinnan alle penkin kohdalla (dx = kuinka paljon hän on siirtynyt paikaltaan noustessaan)
// takin helma roikkuu istuinlaudan etureunan yli kolmisen senttiä (raati 6: helma katkesi viivasuoraan laudan yläreunaan ja näytti olevan laudan takana). x metreinä hänen paikastaan; reisi ei roiku
const HELMA = (x) => (x > -0.25 && x < 0.0 ? 0.032 * Math.pow(Math.sin(PI * (x + 0.25) / 0.25), 0.6) : 0);
const ISTUU_L = (dx = 0) => { const x1 = PENKKI.x1 - PAIKKA.x - dx + 0.004, y = PENKKI.y - PAIKKA.y - 0.003, n = 25, out = [[-3, -1.5, -0.25, y]];
  for (let i = 0; i < n; i++) { const xa = -0.25 + 0.25 * i / n, xb = xa + 0.25 / n; if (xa < x1) out.push([xa - 0.001, -1.5, Math.min(xb, x1) + 0.001, y - HELMA((xa + xb) / 2)]); }
  if (x1 > 0) out.push([0, -1.5, x1, y]); return out; };
const istuu = (tr, o = {}) => kullervo('lait', tr, { ...PAIKKA, asento: { ...ISTUIN, ...o.asento }, suunta: 1, leikkaa: ISTUU_L(0), iso: o.iso, omavalo: o.omavalo, korttiKuva: o.korttiKuva, avain: o.avain });
const perus = (S, t, tr) => ({ auY: auY(t), kylaX: KYLA_X, tuuli: tuuli(S).paikka(t), ajo: 0.35 + 0.18 * Math.min(1.5, tuuli(S).vauhti(t)) });
const oA = (S, t, tr) => { const k = istuu(tr), a = aika('alku_viulut'), b = aika('klarinetti_laskee') + 0.4; return { maailma: laituriMaailma({ ...perus(S, t, tr), puh: { valo: 0 }, kull: k.tasot, lisat: hengitys(k.suu, 1, t, { vali: 3.1, k: 0.9 }) }, t), kam: reitti([[a - 0.5, LAAJA], [b, LAHELLA], [b + 5, { ...LAHELLA, x: LAHELLA.x + 0.03, z: LAHELLA.z + 0.15 }]], t) }; };
// 1B: esinekuva täyttää ruudun (maalattu taso suoraan kameran edessä); ruutu syttyy 0,12 s teeman alusta. Kamera liukuu penkin yleiskuvasta kohti puhelinta (kuva-ala 0,60 -> 0,37 m)
const oB = (S, t, tr, o) => { const u = t - o.t0, k = smoother(0.12, 0.62, u), d = 1, f = 0.37, H = 2 * f * d, W = H * 16 / 9, im = (v) => kuva('penkkiYlh6_' + v, 2560, 1440, (c, w, h) => penkkiYlhaalta(c, w, h, v)), s = smooth(0, 4.3, u);
  return { maailma: maailma(RUSKO, MAA, [{ l: 'kuva', kuva: im(0), x: 0, y: -H / 2, z: d, w: W, h: H, omavalo: 1, sumuK: 0, til: 0 }, k > 0.002 && { l: 'kuva', kuva: im(1), x: 0, y: -H / 2, z: d - 0.0005, w: W, h: H, omavalo: 1, sumuK: 0, til: 0, alfa: k }]), kam: { x: 0, y: lerp(0, -(PUH.x - YLH.xk) / YLH.kork * H, s), z: lerp(0, 0.378, s), f, kohd: 1, aukko: 0 } }; };
// 1C KOKOKUVA ISTUVASTA sivulta (penkki, kansi ja puhelin näkyvät): hän kurkottaa taakse, ottaa puhelimen penkiltä ja nostaa sen katseen eteen (TOIMINNOT.puhelinPenkilta; otos alkaa
// kesken kurkotuksen), laskee reidelle harmonia_vaihto_004 (ruutu sammuu), nostaa takaisin aksentti_A_002 (ruutu syttyy), panee taskuun puhallinpaisutus. Ilta on vielä valoisa:
// ruudun valo on vain heikko viileä sävy kädessä ja kasvoissa.
const ruudunValo = (val) => (c, HK, q) => { const e = q.otteet?.E; if (!e || val < 0.01) return; const H = HK.kork * 1.5 / 7.5, x = e[0] - 0.10 * H, y = e[1] - 0.45 * H; c.save(); c.globalCompositeOperation = 'source-atop'; c.fillStyle = rg(c, x, y, 0.1 * H, 2.3 * H, [[0, `rgba(206,222,255,${0.20 * val})`], [0.45, `rgba(190,208,255,${0.09 * val})`], [1, 'rgba(180,200,255,0)']]); c.fillRect(x - 2.4 * H, y - 2.4 * H, 4.8 * H, 4.8 * H); c.restore(); };
const puhPose = (alas, val) => ({ ...TOIMINNOT.puhelin(1, { istuu: 1, alas }), istuinLaji: 'ei', puhValo: val });
const taskuPose = (uT, val) => { const a = TOIMINNOT.puhelinTaskuun({ ...puhPose(0, val), puhelin: 0 }, uT); a.istuinLaji = 'ei'; a.puhValo = val; return a; };
const C_LOPPU = 1.15;   // 1C jatkuu näin kauan puhallinpaisutuksen jälkeen: puhelin ehtii taskuun samassa kuvassa
const oC = (S, t, tr, o) => { const pois = S.cue('harmonia_vaihto_004').aika, tak = S.cue('aksentti_A_002').aika, tP = aika('puhallinpaisutus'), uP = Math.min(1, Math.max(0, 0.20 + (tr - o.t0) / 1.7)), uT = smoother(tP + 0.05, tP + C_LOPPU, tr),
    alas = smoother(pois - 0.45, pois + 0.45, tr) * (1 - smoother(tak - 0.75, tak + 0.1, tr)), val = (1 - smoother(pois - 0.15, pois + 0.15, tr) * (1 - smoother(tak - 0.12, tak, tr))) * (1 - smoother(tP, tP + 0.25, tr));
  const kam = { x: PAIKKA.x - 0.12, y: 1.22, z: lerp(-1.72, -1.54, smooth(o.t0, o.t0 + 7.3, t)), f: 0.37, sy: 0.10, kohd: 2.35, aukko: 6 };   // sy > 0: kuva-ala siirtyy alaspäin (kansi näkyy jalkojen alla)
  const a = uP < 1 ? { ...TOIMINNOT.puhelinPenkilta(uP, { ote: PUH_OTE(kam) }), istuinLaji: 'ei', puhValo: val } : uT > 0 ? taskuPose(uT, val) : puhPose(alas, val), kad = a.puhelin > 0.5 ? 1 : 0, sek2 = smoother(0.6, 1, uP), kx = a.ilme?.katseX ?? 0;
  const il = I.sekoita(I.sekoita('lepo', 'ihmetys', 0.55), I.ILMEET.orpo, smoother(pois - 0.4, pois + 1.2, tr) * 0.75); il.katseY = lerp(0.35, -0.10, alas); a.ilme = uP < 1 ? { ...I.sekoita(a.ilme, il, sek2), katseX: kx * (1 - sek2) } : il;
  const k = kullervo('lait', tr, { ...PAIKKA, asento: a, suunta: 1, iso: { k: 1.5, x: 0.10, y: 0.72 }, puhKuva: I.kutsukuva, paalle: ruudunValo(val * kad), leikkaa: ISTUU_L(0) }), p = k.E;
  return { maailma: laituriMaailma({ ...perus(S, t, tr), puh: uP < 0.47 ? { valo: val } : undefined, kull: k.tasot, lisat: [hengitys(k.suu, 1, t, { vali: 2.9, koko: 0.6, k: 0.7, alku: 0.4 })], pisteet: [piste(p[0] - 0.05, p[1] + 0.10, p[2] - 0.22, lin('#BFD0FF'), 0.35 * val * kad + 0.001, 0.30)] }, t),
    kam }; };
// 1D: puhelin on taskussa; nousu (2 s): vartalo kallistuu ensin eteen jalkojen päälle, jalat pysyvät paikoillaan, sitten hän suoristuu ja katsoo valoihin
const oD = (S, t, tr, o) => { const n = smoother(o.t0 - 0.05, o.t0 + 1.95, tr), DX = 0.20, tasku = taskuPose(1, 0), jE = tasku.jE || ASENNOT.laulaa.jE, jT = tasku.jT || ASENNOT.laulaa.jT;
  const a = I.sekoitaAsento(tasku, { ...ASENNOT.tuulessa, tuuliEdesta: 0, kaula: 2, paa: -8, jE: [jE[0] - DX / 0.24, 0.28, 0], jT: [jT[0] - DX / 0.24, 0.28, 0] }, n), noja = Math.sin(PI * n) ** 1.2; a.s1 += 34 * noja; a.s2 += 12 * noja; a.kaula -= 8 * noja; a.paa -= 14 * noja;
  a.istuinLaji = 'ei'; a.puhelin = 0; a.ilme = I.sekoita(I.ILMEET.orpo, I.ILMEET.paatos, smoother(o.t0 + 0.6, o.t0 + 2.8, tr) * 0.7);
  const k = kullervo('lait', tr, { ...PAIKKA, x: PAIKKA.x + DX * n, asento: a, suunta: 1, puhKuva: I.kutsukuva, leikkaa: ISTUU_L(DX * n) }); return { maailma: laituriMaailma({ ...perus(S, t, tr), kull: k.tasot, lisat: hengitys(k.suu, 1, t, { vali: 2.6, k: 1, alku: 0.9 }) }, t), kam: reitti([[o.t0, { x: -13.2, y: 1.75, z: -6.8, f: 0.37, sy: -0.05, kohd: 7.55, aukko: 4 }], [o.t0 + 3.3, { x: -12.9, y: 1.8, z: -7.2, f: 0.37, sy: -0.055, kohd: 7.95, aukko: 4 }]], t) }; };
// kohtaus 2: sama laituri, sama kuvasuunta. Yksi matka koko lähdölle: talutus, pysähdys ja katse taakse, lähtö, lankku katkeaa askeleen alla, ripeä talutus rantaan
// Hän kulkee pyörän takana (pyörä piirretään hänen päälleen): runko, satula ja renkaat näkyvät kokonaan, jalat näkyvät rungon läpi
const X2 = PYORA_P.x - PYORA_TALUTUS.dx * 0.24;
// Kulku: talutus, pysähdys ja katse taakse, lähtö; iskulla (aksentti_A_003) lähijalan kanta osuu lankkuun ja kaksi lankkua pettää: vauhti pysähtyy 0,2 sekunnissa, jalka on reiässä
// T_IRTI asti, sitten hän vetää sen ylös ja harppaa reiän yli (jalka laskeutuu hetkellä T_ASKEL); loppu on ripeää talutusta, ei juoksua pyörän kanssa (käsikirjoitus v22).
// Ensimmäisen talutuksen vauhtia hienosäädetään (alle 2 %) niin, että iskun hetkellä kenkä on tasan kahden lankun päällä: reikä on ne kaksi lankkua, eikä jalka liu'u reiän kohdalle.
const T_IRTI = 0.75, T_ASKEL = 1.22, ASKEL = 1.32, KENKA_K = 0.068;   // s iskusta; kävelysyklin kantaisku (yks. lantiosta eteen) ja kengän keskikohta nilkasta (m)
let M2 = null; const kulku2 = (S) => { if (M2) return M2; const tK = S.cue('aksentti_A_003').aika, a0 = aika('A_jouset') - 0.6, a1 = aika('A_kaari') - 0.9, sauma = (x) => SIVU[0] + Math.round((x - SIVU[0]) / LANKKU) * LANKKU,
    teko = (v1) => matka([[a0, v1], [a1, v1], [a1 + 1.6, 0], [aika('A_syoksy') - 0.35, 0], [tK, 0.95], [tK + 0.20, 0.10], [tK + T_IRTI, 0.10], [tK + T_ASKEL, 0.90], [aika('teema_jatko') + 2.2, 1.52], [aika('A_juoksu_2') + 0.5, 1.70]], X2);
  let v1 = 1.25, m = teko(v1); for (let i = 0; i < 3; i++) { const xk = m.x(tK) + ASKEL * 0.24 + KENKA_K; v1 += (sauma(xk) - xk) / (a1 - a0 + 0.8); m = teko(v1); }
  const xK = m.x(tK); return (M2 = Object.assign(m, { tK, xK, reika: sauma(xK + ASKEL * 0.24 + KENKA_K), x1: m.x(tK + T_ASKEL) })); };
// JÄLJET RANNAN LUMESSA (raati 6: lumessa ei ollut jälkiä). Vanhat: hän tuli laiturille oikealta pyörää taluttaen (askeleet vasemmalle, renkaan ura niiden takana).
// Uudet syntyvät hänen takanaan: askeljälki ilmestyy sillä hetkellä, kun kävelysyklin jalka laskeutuu siihen kohtaan, ja renkaan ura seuraa takarengasta 20 cm:n paloina.
const JALKI = { mk: [KANSI + 0.013, 0, 0, 0], vari: [1.0, 0.80, 0.93] };
const vanhatJaljet = () => [I.ura(RANTA.x + 0.25, 22, 0.46, { ...JALKI, z: 49.3, alfa: 0.5 }), I.jaljetPolku([[22, 0.27], [RANTA.x + 0.2, 0.27]], { ...JALKI, z: 49.2, alfa: 0.55, vali: 0.53, lev: 0.05 })];
const uudetJaljet = (xh, x1, xtaka) => { const out = [], x0 = RANTA.x + 0.25; if (xh < x0 - 0.4) return out;
  for (let x = x0; x + 0.2 <= xtaka; x += 0.2) out.push(I.ura(x, x + 0.2, 0.60, { ...JALKI, z: 49.3, alfa: 0.55 }));
  for (let j = Math.ceil((x0 - 0.39 - x1) / (KAVELY_M / 2)); x1 + j * KAVELY_M / 2 <= xh; j++) { const px = x1 + j * KAVELY_M / 2 + ASKEL * 0.24 + KENKA_K; out.push(I.jaljetPolku([[px - 0.001, 0.79], [px + 0.001, 0.79]], { ...JALKI, z: 49.2, alfa: 0.6, alku: 0, lev: j % 2 ? 0.05 : -0.05 })); }
  return out; };
const RENGAS_M = 2 * PI * 1.42 * 0.24 * 2.6;   // matka (m), jonka pyörä kulkee yhdellä kammen kierroksella: renkaan kehä 2,14 m x välitys 2,6. Renkaat pyörivät kuljetun matkan mukaan
// pyörä hahmon päälle kahdessa osassa, ja rigin kädet piirretään uudestaan kahvojen ympärille (raati 6: kahvat piirtyivät käsien päälle, sormet eivät kiertäneet kahvaa).
// Taluttaessa kammet eivät pyöri (vapaaratas): kammen asento on sama kuin penkin vieressä seisovalla pyörällä (0,2)
const pyoraPaalle = (matkaM, dx = 0) => (c, HK, q) => { const H = HK.kork / 7.5, P = (p) => [HK.w / 2 + p[0] * H, HK.jalat - p[1] * H], o = { x: HK.w / 2 + (PYORA_TALUTUS.dx + dx) * H, y: HK.jalat, korkeus: HK.kork, suunta: 1, vaihe: matkaM / RENGAS_M, kampi: 0.2 };
  const kasi = (kk, puoli) => I.piirraKasi(c, { ranne: P(kk.W), suunta: [kk.hx[0], -kk.hx[1]], H, muoto: 2, puoli });
  I.piirraPyora(c, { ...o, z1: 1.45 }); if (q?.kT) kasi(q.kT, 'T'); I.piirraPyora(c, { ...o, z0: 1.45 }); if (q?.kE) kasi(q.kE, 'E'); };
const hero2 = (S, t, tr, kam) => { const m = kulku2(S), x = m.x(tr), { tK, xK, reika, x1 } = m, va = m.v(tr), seis = tr < tK ? 1 - smooth(0.05, 0.55, va) : 0, tA = tK + T_IRTI, tL = tK + T_ASKEL,
    v0 = (xx) => (xx - xK) / KAVELY_M, v1 = (xx) => (xx - x1) / KAVELY_M,   // kävelyn vaihe: iskulla lähijalan kantaisku (vaihe 0); reiän jälkeen sama jalka laskeutuu reiän taakse hetkellä tL (taas vaihe 0)
    taakse = smoother(aika('A_kaari') + 0.5, aika('A_kaari') + 1.5, tr) * (1 - smoother(aika('A_hengahdys') - 0.9, aika('A_hengahdys') - 0.1, tr)),
    syv = smooth(tK, tK + 0.14, tr), pN = Math.min(1, Math.max(0, (tr - tA) / (tL - tA))), nousu = Math.sin(PI * smooth(0, 1, pN)), lantio = smooth(tK, tK + 0.20, tr) * (1 - smoother(tA + 0.05, tA + 0.42, tr)),
    keno = smooth(tK, tK + 0.16, tr) * (1 - smoother(tK + 0.40, tA + 0.05, tr)),   // horjahdus: ylävartalo heilahtaa eteen ohjaustangon päälle, kun jalka pettää, ja hän työntää itsensä takaisin pystyyn ennen kuin vetää jalan ylös
    vilk = smoother(tL + 0.10, tL + 0.55, tr) * (1 - smoother(tL + 1.25, tL + 1.9, tr)),   // reiän yli päästyään hän vilkaisee reikää olkansa yli ja jatkaa (raati 6: ei reaktiota)
    osu = tr > tK ? Math.exp(-(tr - tK) / 0.50) * smooth(0, 0.08, tr - tK) : 0, alasK = smooth(tK, tK + 0.18, tr) * (1 - smoother(tK + 1.0, tK + 1.7, tr)), katse = lerp(0.4, 0.2, taakse) - 1.4 * alasK;
  let a = talutus(tr < tK ? v0(x) : v1(x), { katse, putoaa: lantio, keno }); const dxP = a.pyoraDx ?? 0;   // iskulla vaihe vaihtuu kerralla (jalat ovat silloin kohtauksen ohjauksessa); lantio putoaa ja pyörä rullaa eteen käsien varassa (talutus: putoaa)
  if (seis > 0) { const s = talutus(0.25, { katse }); a = I.sekoitaAsento(a, { ...s, jE: [0.42, 0.28, 0], jT: [-0.30, 0.28, 0], ly: 4.02 }, seis); }
  if (tr >= tK && tr < tL + 0.25) { const U = (xw) => (xw - x) / 0.24, g = a;
    // lähijalka: lankut pettävät sen alla ja se menee reiästä läpi (paikka maailmassa pysyy). Hetkestä tA hän vetää sen ylös polvi korkealla, varpaat alaspäin (NOSTO), ja harppaa reiän yli
    // kävelyn omaan kantaiskuun hetkellä tL: ilmassa oleva jalka ei koskaan lepää reiän päällä kuin ehjällä pinnalla (raati 5)
    const jE = [lerp(U(reika - KENKA_K), g.jE[0], smoother(0.22, 0.96, pN)), lerp(lerp(0.35, 0.28 - UPOTUS, syv), g.jE[1], smoother(0, 0.5, pN)) + NOSTO * nousu, lerp(lerp(lerp(-22, 14, syv), 32, smooth(0, 0.3, pN)), g.jE[2], smoother(0.55, 1, pN))];
    // kaukojalka: oli iskun hetkellä takana varpaillaan; astuu heti tueksi reiän eteen ja pysyy siinä (paikka maailmassa), kunnes lähijalka on laskeutunut reiän taakse; kanta nousee harppauksessa
    const xT0 = xK - 1.30 * 0.24, xTp = xK - 0.02, st = smoother(tK + 0.02, tK + 0.30, tr), k2 = smoother(tA + 0.10, tL, tr), w3 = smoother(tL, tL + 0.22, tr);
    const jT = [lerp(U(lerp(xT0, xTp, st)), g.jT[0], w3), lerp(lerp(lerp(0.54, 0.28, st) + 0.30 * Math.sin(PI * st), 0.54, k2), g.jT[1], w3), lerp(lerp(lerp(34, 0, st), 34, k2), g.jT[2], w3)];
    a = { ...a, jE, jT }; }   // lantion putoaminen ja käsien ote kahvoista: talutus(…, { putoaa }) (teot.js)
  a.ilme = I.sekoita(I.sekoita(I.ILMEET.paatos, I.ILMEET.orpo, taakse * 0.6), I.ILMEET.ihmetys, smooth(tK, tK + 0.15, tr) * (1 - smoother(tK + 1.6, tK + 3.0, tr)));
  a.ilme = { ...a.ilme, katseX: lerp(a.ilme.katseX ?? 0, T2.katseX ?? -0.9, taakse), katseY: lerp(a.ilme.katseY ?? 0, 0.1, taakse), nyokkays: lerp(a.ilme.nyokkays ?? 0, 0, taakse) };
  if (vilk > 0) a.ilme = { ...a.ilme, katseX: lerp(a.ilme.katseX ?? 0, -0.9, vilk), katseY: lerp(a.ilme.katseY ?? 0, 0.5, vilk) };
  a.kaula += 4 * alasK; a.paa += 10 * alasK + 9 * vilk;   // katsoo jalkaansa: pää painuu selvästi alas (raati 5: ei näyttänyt reagoivan)
  a.kaanto = lerp(lerp(0.62, T2.kaanto ?? 0.05, taakse), 0.14, vilk);   // katsoo olan yli taakse: pää kääntyy niin pitkälle kuin niska antaa (kasvot katsojaan päin), silmät vasemmalle penkkiin
  const k = kullervo('lait2', tr, { x: m.x(t), y: KANSI - 0.01, z: PAIKKA_Z, asento: a, suunta: 1, paalle: pyoraPaalle(x + dxP * 0.24 - X2, dxP), leikkaa: tr > tK && tr < tL && kam ? reikaLeikkaus(reika, kam, m.x(t), KANSI - 0.01) : null }); return { k, x, a, tK, taakse, osu, v: va, reika, x1, xTaka: x + (dxP + PYORA_TALUTUS.dx - 1.78) * 0.24 }; };
const T2 = {}, UPOTUS = 0.75, NOSTO = 0.42;   // T2: koekuvien säätö (tyhjä = lopulliset arvot); UPOTUS: kuinka syvälle jalka vajoaa reikään (rigin yksikköä, 0,75 = 18 cm: kenkä jää reiän etureunan taakse); NOSTO: kuinka korkealle jalka nousee reiän yli (10 cm kävelyaskeleen päälle; 23 cm näytti polkemiselta)
const maailma2 = (S, t, tr, h, lisat = []) => laituriMaailma({ ...perus(S, t, tr), eiPyoraa: 1, kx: h.x, poikki: tr >= h.tK ? h.reika : 0, poikkiA: smooth(h.tK, h.tK + 0.10, tr), kull: h.k.tasot, jaljet: uudetJaljet(h.x, h.x1, h.xTaka), lisat: [hengitys(h.k.suu, h.taakse > 0.5 ? -1 : 1, t, { vali: 2.2, k: 1, v: h.taakse > 0.5 ? 0 : h.v }), ...lisat] }, t);
const o2A = (S, t, tr, o) => { const h = hero2(S, t, tr), xk = I.kohti(t, o.t0, 6.5); return { maailma: maailma2(S, t, tr, h), kam: { x: kulku2(S).x(t) + lerp(-0.9, 0.5, xk), y: 1.42, z: -4.6, f: 0.37, sy: -0.02, kohd: 5.3, aukko: 5 } }; };
// 2B PUOLIKUVA (reisistä ylös): hän seisoo pyörän kanssa ja katsoo taakse penkille, kääntyy takaisin ja lähtee. Kansi jää kuvan alle, tolpat jatkuvat kuvan alareunan yli.
const o2B = (S, t, tr, o) => { const h = hero2(S, t, tr); return { maailma: maailma2(S, t, tr, h), kam: { x: kulku2(S).x(o.t0) + 0.20, y: 1.74, z: lerp(-1.9, -1.8, smooth(o.t0, o.t0 + 3.4, t)), f: 0.37, sy: 0.0, kohd: 2.6, aukko: 6 } }; };
// 2C: kuva ylempää (linssin siirto, pystyviivat pysyvät pystyinä): kansi näkyy ylhäältä leveänä kaistana, jotta lankkujen katkeaminen hänen jalkansa alla (aksentti_A_003) näkyy; sitten kamera laskeutuu ja seuraa häntä rantaan
const o2C = (S, t, tr, o) => { const tK = S.cue('aksentti_A_003').aika, x0 = kulku2(S).x(tK), d = t - tK, seur = smoother(tK + 1.3, tK + 3.1, t), k = { x: lerp(x0 + 0.25, kulku2(S).x(t) + 1.2, seur), y: lerp(1.85, 1.40, seur), z: lerp(-2.9, -4.6, seur), f: 0.37, sy: lerp(0.33, -0.02, seur), kohd: lerp(3.65, 5.3, seur), aukko: 5 }, h = hero2(S, t, tr, k);
  return { maailma: maailma2(S, t, tr, h), kam: k }; };
export const otokset = [
  { id: '1A', alku: 'alku', f: oA }, { id: '1B', alku: 'teema_oboet', f: oB }, { id: '1C', alku: ['teema_oboet', 3.9], f: oC }, { id: '1D', alku: ['puhallinpaisutus', C_LOPPU], f: oD },
  { id: '2A', alku: 'A_jouset', f: o2A }, { id: '2B', alku: ['A_kaari', 1.5], f: o2B }, { id: '2C', alku: ['A_syoksy', -0.35], f: o2C },
];
