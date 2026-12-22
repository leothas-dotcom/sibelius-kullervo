// paikat/ilmakuva.js – ILMAKUVA (kohtaus 11 D, 7:47,5–8:02,0): sama talo kuin talo.js:ssä, nähtynä korkealta. Katsoja näkee sen, mitä hän ei näe:
// hän tulee talon vasemmalle puolelle (portti, etupiha), juhlaväki on oikealla rannassa. Maailma on oikeaa 3D:tä (maataso, talo nelikulmioina, puut pystyssä),
// kamera 34 m korkealla linssin siirrolla: pystysuorat pysyvät pystyssä ja kaikki on samassa perspektiivissä. Metrit ja järjestys kuten talo.js:ssä.
// Valot: kuu vasemmalta takaa (varjot oikealle ja katsojaa kohti, sama suunta kaikilla), nuotio (ihmisten varjot säteittäin poispäin), ikkunat, ulkotulet, raketti.
// Ankkuritaulukko (näkyvä | ankkuri/kanava | aikavakio):
//   raketti aukeaa, kultainen valo maisemaan   | lautanen_3 (= aksentti_A_044) | nousu valoon 0,08 s; kipinät putoavat ja valo hiipuu laajennus_laskee-ankkuriin
//   ulkotulet takaovelta rantaan leimahtavat   | aksentti_A_045               | yksi kerrallaan 0,12 s välein, jää; nuotio leimahtaa samalla
//   liuku oikealle                             | aksentti_A_045 → laajennus_laskee
//   kuva laajenee vähän                        | laajennus_trioli             | 4 s
//   nuotiosta kolme kipinäpurkausta            | laajennus_trioli             | triolin väli 0,45 s
//   nuotion koko ja ihmisten varjojen huojunta | orkesteri_aanekkyys          | 0,1 / 0,6 s
//   hänen juoksunsa ja jälkensä                | lautanen_3 → laajennus_laskee (yksi nopeus, hidastuu lopussa)
import * as I from '../ilta.js';
import { juoksu } from '../teot.js';
const { kuva, elava, lin, ker, M, VALO, KULTA, LAMPPU, maailma, piste, palikka, kullervo, hengitys, varjot, aika, smooth, smoother, lerp, matka, rnd, hash1, clamp, reitti } = I;
const { rg, lg, al, sek, polku } = M, PI = Math.PI;

const MAA = { y0: 0, kaar: 0, kumpu: 0, zk: 0 };
const G = { x0: -48, x1: 44, z0: -13, z1: 36 }, PX = 4096 / (G.x1 - G.x0);   // maalattu maa
const KUU = [1.10, -0.55];                                                  // kuuvarjo: siirtymä (x, z) korkeusmetriä kohti
const NUOTIO = [16.6, 3.2];
const POLKU = [[-4.0, 36], [-7.5, 24], [-10.8, 13], [-11.4, 5], [-10.9, 1.0], [-9.5, 0], [-6.8, -0.3], [-4.5, -1.5], [-3.0, -3.3], [0.2, -4.4], [4.5, -4.7], [8.0, -4.3], [10.2, -2.9], [12.2, -0.8], [12.9, 1.2], [13.8, 2.8], [15.0, 3.4]];
const SOIHDUT = [[8.2, 1.6], [9.0, 0.1], [10.1, -1.2], [11.1, -1.9], [12.3, -1.7], [13.0, -0.1], [13.3, 1.9]];
const HANEN = [[-52, 17], [-38, 11], [-27, 5.6], [-20, 2.2], [-14.2, 0.5], [-10.4, 0.05]];
// rannat: vasen jää x < xv(z) (ja z < 17), oikea jää x > xo(z)
const paloittain = (p, z) => { if (z <= p[0][0]) return p[0][1]; for (let i = 1; i < p.length; i++) if (z <= p[i][0]) return lerp(p[i - 1][1], p[i][1], (z - p[i - 1][0]) / (p[i][0] - p[i - 1][0])); return p[p.length - 1][1]; };
const RV = [[-13, -11.6], [-7, -12.6], [-2, -12.2], [3, -13.2], [8, -12.9], [12, -14.0], [15, -17.5], [17, -24], [18.5, -36], [20, -50]], RO = [[-13, 20.4], [-6, 21.9], [0, 22.7], [5, 22.2], [10, 23.4], [16, 27], [24, 32], [36, 46]];
const xv = (z) => paloittain(RV, z) + 0.35 * Math.sin(z * 0.9), xo = (z) => paloittain(RO, z) + 0.35 * Math.sin(z * 0.8 + 2);
const jaalla = (x, z) => (z < 18 && x < xv(z)) || x > xo(z);

// ---------------------------------------------------------------- puut: paikat (metsä, pihan puut, etuala) – samat varjoille ja piirrolle
const tienX = (z) => paloittain([[5, -11.4], [13, -10.8], [24, -7.5], [36, -4.0]], z);
const METSA = (() => {
  const R = rnd(41), out = [], lisaa = (x, z, h, s) => out.push({ x, z, h, s });
  for (let z = 6.8; z < 33; z += 1.55) for (let x = -47; x < 43; x += 1.75) {
    const px = x + 1.5 * (R() - 0.5), pz = z + 1.3 * (R() - 0.5), h = 2.6 + 2.6 * R(), s = 1 + Math.floor(R() * 7), r = R();
    if (jaalla(px - 0.8, pz) || jaalla(px + 0.8, pz)) continue;
    if (pz > 4 && Math.abs(px - tienX(pz)) < 2.0) continue;                    // tie
    if (px > -10.5 && px < 11 && pz < 8.6 + 1.2 * Math.sin(px)) continue;      // piha
    if (px > 9.5 && px < 23 && pz < 9.5 + 1.0 * Math.sin(px * 1.3)) continue;  // ranta-aukio
    if (pz < 16 && px < -12) continue;
    if (r < 0.07) continue;
    lisaa(px, pz, pz < 10 ? h * 0.78 : h, s);
  }
  for (const [x, z, h, s] of [[-8.4, 6.6, 3.4, 2], [9.3, 7.4, 3.1, 5], [-12.4, 9.5, 3.6, 3], [22.0, 6.8, 2.9, 6],
    [-10.9, -7.0, 2.4, 4], [-9.9, -8.3, 3.2, 1], [-12.0, -8.6, 2.0, 6], [8.9, -8.6, 2.9, 3], [10.5, -7.7, 2.2, 7], [12.0, -9.0, 3.3, 2], [19.2, -7.6, 2.6, 5], [13.6, -8.8, 2.3, 1]]) lisaa(x, z, h, s);
  return out;
})();
const AITA = Array.from({ length: 11 }, (_, i) => ({ x: 13.35 + 0.63 * i + 0.14 * (hash1(i * 3) - 0.5), z: -0.45 + 0.25 * (hash1(i * 5 + 1) - 0.5), h: 2.15 + 0.95 * hash1(i * 7 + 2), s: 1 + (i % 7) }));

const kuusiKuva = (s) => kuva('ilma_kuusi' + s, 420, 660, (c, w, H) => {
  palikka('kuusi', c, { x: w / 2, y: H * 0.985, h: H * 0.95, siemen: s + 2, vari: '#1A3150', valoVari: '#7E9BD0', leveys: 0.60, valo: 0.02 }, { kohti: [-0.6, -0.8] });
  const o = new OffscreenCanvas(w, H), m = o.getContext('2d'); m.drawImage(c.canvas, 0, 0); m.globalCompositeOperation = 'source-in'; m.fillStyle = '#E4EEFF'; m.fillRect(0, 0, w, H); m.globalCompositeOperation = 'destination-out'; m.drawImage(c.canvas, 0, H * 0.026); c.drawImage(o, 0, 0);
});
const kuusi = (q) => ({ l: 'kuva', kuva: kuusiKuva(q.s), x: q.x, y: -0.05, z: q.z, w: q.h * 0.66, h: q.h * 1.04, til: 0.15, sumuK: 1 });

// ---------------------------------------------------------------- maa: lumi, jää, rannat, tie, monien polku ja kuuvarjot, maailman koordinaateissa
function maaKuva(c, w, h) {
  const X = (x) => (x - G.x0) * PX, Z = (z) => h - (z - G.z0) * PX, R = rnd(23);
  const soikio = (x, z, a, b, v, k = 0) => { c.fillStyle = v; c.beginPath(); c.ellipse(X(x), Z(z), a * PX, b * PX, k, 0, 2 * PI); c.fill(); };
  const viiva = (ps, lev, v, sumea = 0) => { c.save(); if (sumea) c.filter = `blur(${sumea * PX}px)`; c.strokeStyle = v; c.lineWidth = lev * PX; c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath(); c.moveTo(X(ps[0][0]), Z(ps[0][1])); for (let i = 1; i < ps.length - 1; i++) c.quadraticCurveTo(X(ps[i][0]), Z(ps[i][1]), X((ps[i][0] + ps[i + 1][0]) / 2), Z((ps[i][1] + ps[i + 1][1]) / 2)); c.lineTo(X(ps[ps.length - 1][0]), Z(ps[ps.length - 1][1])); c.stroke(); c.restore(); };
  c.fillStyle = '#BCCBEA'; c.fillRect(0, 0, w, h);
  for (let i = 0; i < 1100; i++) { const x = lerp(G.x0, G.x1, R()), z = lerp(G.z0, G.z1, R()), a = 0.4 + 2.2 * R(); c.save(); c.translate(X(x), Z(z)); c.scale(1.9, 0.8); const g = c.createRadialGradient(0, 0, 0, 0, 0, a * PX * 0.7), v = R() < 0.55 ? '#E8F0FF' : '#8FA3D0'; g.addColorStop(0, al(v, 0.30)); g.addColorStop(1, al(v, 0)); c.fillStyle = g; c.beginPath(); c.arc(0, 0, a * PX * 0.7, 0, 2 * PI); c.fill(); c.restore(); }
  // metsän pohja hämärämpi
  c.save(); c.filter = `blur(${1.3 * PX}px)`; for (const q of METSA) if (q.z > 9) soikio(q.x, q.z, 1.2, 0.9, 'rgba(40,58,104,0.30)'); c.restore();
  // järven jää: musta-sininen, tuulen piirtämät lumivanat, railot
  const jaaAlue = (ps) => { c.beginPath(); ps.forEach(([x, z], i) => (i ? c.lineTo(X(x), Z(z)) : c.moveTo(X(x), Z(z)))); c.closePath(); };
  const alueet = [[[G.x0, G.z0], ...Array.from({ length: 63 }, (_, i) => { const z = G.z0 + i * 0.5; return [xv(Math.min(z, 18)), Math.min(z, 18)]; }), [G.x0, 18.5]], [[G.x1, G.z0], ...Array.from({ length: 99 }, (_, i) => [xo(G.z0 + i * 0.5), G.z0 + i * 0.5]), [G.x1, G.z1]]];
  for (const a of alueet) {
    c.save(); jaaAlue(a); c.clip(); c.fillStyle = '#34497C'; c.fillRect(0, 0, w, h);
    for (let i = 0; i < 520; i++) { const x = lerp(G.x0, G.x1, R()), z = lerp(G.z0, 19, R()), l = 1.2 + 5 * R(), b = 0.10 + 0.55 * R() * R(), v = R(); c.save(); c.translate(X(x), Z(z)); c.rotate(-0.16 + 0.05 * (R() - 0.5)); c.scale(l * PX / 2, b * PX / 2); const g = c.createRadialGradient(0, 0, 0, 0, 0, 1); const col = v < 0.62 ? '#A9BBE4' : '#1B2A57'; g.addColorStop(0, al(col, v < 0.62 ? 0.80 : 0.75)); g.addColorStop(0.6, al(col, 0.45)); g.addColorStop(1, al(col, 0)); c.fillStyle = g; c.beginPath(); c.arc(0, 0, 1, 0, 2 * PI); c.fill(); c.restore(); }
    c.strokeStyle = 'rgba(190,212,255,0.28)'; c.lineWidth = 2; for (let i = 0; i < 16; i++) { let x = lerp(G.x0, G.x1, R()), z = lerp(G.z0, 16, R()), k = (R() - 0.5) * 1.2; c.beginPath(); c.moveTo(X(x), Z(z)); for (let j = 0; j < 14; j++) { k += (R() - 0.5) * 0.6; x += Math.cos(k) * 0.7; z += Math.sin(k) * 0.7; c.lineTo(X(x), Z(z)); } c.stroke(); }
    c.restore();
  }
  // hänen reittinsä kohdalla tuulen pakkaama lumi jäällä, jotta jälkijono näkyy
  viiva(HANEN.slice(0, 5), 3.6, 'rgba(176,194,236,0.62)', 0.7); viiva(HANEN.slice(0, 5), 1.7, 'rgba(204,218,250,0.50)', 0.3);
  // rantapenkka: varjo jäälle ja valoisa lumen reuna, kaislantörröjä
  const rannat = [Array.from({ length: 63 }, (_, i) => { const z = G.z0 + i * 0.5; return [xv(Math.min(z, 18)), Math.min(z, 18)]; }), Array.from({ length: 99 }, (_, i) => [xo(G.z0 + i * 0.5), G.z0 + i * 0.5])];
  rannat.forEach((r, k) => { viiva(r.map(([x, z]) => [x + (k ? 0.45 : -0.45), z]), 0.8, 'rgba(14,24,58,0.45)', 0.18); viiva(r, 0.55, '#D9E4FB', 0.05); viiva(r.map(([x, z]) => [x + (k ? -0.45 : 0.45), z]), 0.7, 'rgba(235,243,255,0.55)', 0.2);
    for (let i = 0; i < 46; i++) { const [x, z] = r[Math.floor(R() * r.length * 0.75)]; for (let j = 0; j < 9; j++) { const a = x + (k ? 1 : -1) * (0.3 + 0.9 * R()), b = z + (R() - 0.5) * 0.9; c.strokeStyle = al(R() < 0.5 ? '#6B5A52' : '#97806A', 0.85); c.lineWidth = 2; c.beginPath(); c.moveTo(X(a), Z(b)); c.lineTo(X(a + 0.10 * R()), Z(b + 0.18 + 0.2 * R())); c.stroke(); } } });
  // aurattu tie metsästä portille
  const tie = [[-4.0, 36], [-7.5, 24], [-10.8, 13], [-11.4, 5], [-10.9, 1.0], [-9.6, 0]];
  viiva(tie, 3.0, 'rgba(240,246,255,0.80)', 0.2); viiva(tie, 1.9, 'rgba(112,132,186,0.75)', 0.08); for (const d of [-0.55, 0.55]) viiva(tie.map(([x, z]) => [x + d, z]), 0.16, 'rgba(62,80,134,0.55)', 0.02);
  // monien saappaiden polku portilta talon ympäri rantaan: leveä tallottu ura ja satoja jälkiä
  const polkuT = POLKU.slice(4);
  viiva(polkuT, 1.75, 'rgba(235,242,255,0.75)', 0.18); viiva(polkuT, 1.15, 'rgba(98,116,170,0.80)', 0.08);
  for (let i = 0; i + 1 < POLKU.length; i++) { const [x0, z0] = POLKU[i], [x1, z1] = POLKU[i + 1], L = Math.hypot(x1 - x0, z1 - z0), dx = (x1 - x0) / L, dz = (z1 - z0) / L, kul = -Math.atan2(dz, dx); for (let s = 0; s < L; s += 0.13) { const l = (R() - 0.5) * 1.35, x = x0 + dx * s - dz * l, z = z0 + dz * s + dx * l; soikio(x + 0.03, z - 0.05, 0.17, 0.085, 'rgba(240,246,255,0.75)', kul); soikio(x, z, 0.155, 0.080, 'rgba(48,62,112,0.80)', kul + (R() - 0.5) * 0.5); } }
  // tallottu aukio nuotion luona
  for (let i = 0; i < 420; i++) { const a = 2 * PI * R(), r = 3.6 * Math.sqrt(R()), x = NUOTIO[0] + Math.cos(a) * r * 1.25, z = NUOTIO[1] - 0.6 + Math.sin(a) * r * 0.85; if (jaalla(x, z)) continue; soikio(x, z, 0.15, 0.08, 'rgba(84,90,140,0.26)', R() * PI); }
  // kuuvarjot: puut (porrastettu kuusen muoto), talo, portti, aita, penkki, teline – kaikki samaan suuntaan
  const o = new OffscreenCanvas(w, h), m = o.getContext('2d'); m.fillStyle = '#000';
  const P = ([x, y, z]) => [X(x + y * KUU[0]), Z(z + y * KUU[1])];
  const muoto = (ps) => { m.beginPath(); ps.forEach((p, i) => { const [a, b] = P(p); i ? m.lineTo(a, b) : m.moveTo(a, b); }); m.closePath(); m.fill(); };
  for (const q of [...METSA, ...AITA.filter((a) => a.x < 14.5)]) { const vas = [], oik = [], n = 5; for (let i = 0; i < n; i++) { const u = i / n, y = q.h * (0.08 + 0.92 * u), r = q.h * 0.27 * (1 - u) + 0.08; vas.push([q.x - r * 0.45, y, q.z - r * 0.9], [q.x - r * 0.12, y + q.h * 0.14, q.z - r * 0.25]); oik.push([q.x + r * 0.45, y, q.z + r * 0.9], [q.x + r * 0.12, y + q.h * 0.14, q.z + r * 0.25]); } muoto([[q.x, 0, q.z], ...vas, [q.x, q.h, q.z], ...oik.reverse()]); }
  // talon varjo: seinien ja katon kärkien kupera peite
  const kar = []; for (const z of [-3, 3]) kar.push([0, 0, z], [7.2, 0, z], [-0.35, SK - 0.1, z], [7.55, SK - 0.1, z], [3.6, HY, z]);
  const kupera = (ps) => { const q = ps.map((p) => [p[0] + p[1] * KUU[0], p[2] + p[1] * KUU[1]]).sort((a, b) => a[0] - b[0] || a[1] - b[1]), r = (o2, a, b) => (a[0] - o2[0]) * (b[1] - o2[1]) - (a[1] - o2[1]) * (b[0] - o2[0]), puoli = (l) => { const s = []; for (const p of l) { while (s.length > 1 && r(s[s.length - 2], s[s.length - 1], p) <= 0) s.pop(); s.push(p); } s.pop(); return s; }; muoto([...puoli(q), ...puoli([...q].reverse())].map(([x, z]) => [x, 0, z])); };
  kupera(kar); muoto([[19.9, 0, -0.5], [20.0, 1.4, -0.5], [21.8, 1.4, -0.5], [21.9, 0, -0.5]]);
  muoto([[3.3, 5.4, -1.4], [3.9, 5.4, -1.4], [3.9, 6.6, -1.4], [3.3, 6.6, -1.4]]); muoto([[-2.4, 0, -0.95], [-1.5, 0.55, -0.95], [0, 0.55, -0.95], [0, 0, -0.95]]);
  for (const z of [1.2, -1.2]) muoto([[-9.5, 0, z - 0.15], [-9.5, 1.55, z - 0.15], [-9.5, 1.55, z + 0.15], [-9.5, 0, z + 0.15]]);
  for (const [z0, z1] of [[-9.6, -1.6], [1.6, 8.4]]) { for (let z = z0; z <= z1; z += 0.42) muoto([[-9.5, 0, z - 0.05], [-9.5, 0.6, z - 0.05], [-9.5, 0.6, z + 0.05], [-9.5, 0, z + 0.05]]); }
  c.save(); c.globalAlpha = 0.50; c.filter = 'blur(2.5px)'; m.globalCompositeOperation = 'source-in'; m.fillStyle = '#152352'; m.fillRect(0, 0, w, h); c.drawImage(o, 0, 0); c.restore();
  // kosketusvarjo talon juurella ja lumipenkat seinän vierellä
  viiva([[0, -3.08], [7.2, -3.08]], 0.40, 'rgba(235,242,255,0.95)', 0.08); viiva([[0, -3.24], [7.2, -3.24]], 0.12, 'rgba(60,78,132,0.45)', 0.06);
  // rantalaituri nuotion puolella: tästä näkee, että juhla on rannassa
  for (const [dz, v] of [[-0.22, 'rgba(14,24,58,0.55)'], [0, '#8A6660']]) { c.fillStyle = v; c.fillRect(X(21.6 + (dz ? 0.3 : 0)), Z(-2.6 + dz), 5.0 * PX, 1.5 * PX); }
  c.fillStyle = 'rgba(60,36,46,0.7)'; for (let x = 21.8; x < 26.6; x += 0.34) c.fillRect(X(x), Z(-2.6), 3, 1.5 * PX); c.fillStyle = '#E4EDFF'; c.fillRect(X(21.6), Z(-2.6), 5.0 * PX, 0.22 * PX);
  // kuun kiilto jäällä kaukana vasemmalla
  c.save(); c.globalCompositeOperation = 'lighter'; for (let i = 0; i < 110; i++) { const z = 3 + 13 * R(), x = -30 + (z - 9) * 0.55 + (R() - 0.5) * 5 * R(); if (!jaalla(x + 1, z)) continue; soikio(x, z, 0.25 + 1.0 * R(), 0.05, al('#8FB0F0', 0.16 + 0.22 * R())); } c.restore();
}

// ---------------------------------------------------------------- talo (speksit.md "TALO, mitat kaikille rakentajille"): julkisivu 6,0 m portille päin (x = 0, z -3…3),
// syvyys 7,2 m rantaan, seinä 2,7 m kivijalan 0,55 m päällä, harja julkisivun suuntainen, avoportaat ilman kattoa. Takaseinän leveä ikkuna näkyy valona lumella.
const KELT = '#E3AE4B', KELTV = '#B98432', VALK = '#F4ECE0', PUNA = '#A93A30';
const KJ = 0.55, SK = KJ + 2.7, HY = 5.5, PM = 150;
// ikkuna: (x, y) = vasen alakulma pikseleinä, a, b metreinä
const ikkuna = (c, x, y, a, b, valo) => { const W = a * PM, H = b * PM; if (!valo) { c.fillStyle = VALK; c.fillRect(x - 12, y - H - 14, W + 24, H + 26); return; } c.fillStyle = rg(c, x + W / 2, y - H * 0.4, 0, H * 0.85, [[0, '#FFF3C8'], [0.5, '#FFD27E'], [1, '#EE9A44']]); c.fillRect(x, y - H, W, H); c.fillStyle = 'rgba(255,240,215,0.6)'; for (const q of [0, 1]) { c.beginPath(); c.moveTo(x + q * W, y - H); c.quadraticCurveTo(x + W * (q ? 0.62 : 0.38), y - H * 0.7, x + W * (q ? 0.92 : 0.08), y); c.lineTo(x + q * W, y); c.fill(); } c.fillStyle = VALK; c.fillRect(x + W / 2 - 4, y - H, 8, H); c.fillRect(x, y - H * 0.64, W, 8); };
const lumipenkka = (c, w, h) => { c.fillStyle = '#F4F8FF'; c.beginPath(); c.moveTo(0, h); for (let x = 0; x <= w; x += 20) c.lineTo(x, h - (0.14 + 0.06 * Math.sin(x * 0.021) + 0.04 * Math.sin(x * 0.057)) * PM); c.lineTo(w, h); c.fill(); };
const laudat = (c, w, h, v1, v2) => { c.fillStyle = lg(c, 0, 0, w, 0, [[0, v1], [1, v2]]); c.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 0.20 * PM) { c.fillStyle = 'rgba(120,82,24,0.34)'; c.fillRect(x, 0, 4, h); c.fillStyle = 'rgba(255,232,170,0.22)'; c.fillRect(x + 4, 0, 4, h); } };
const kivijalka = (c, w, h) => { c.fillStyle = '#7E7A8A'; c.fillRect(0, h - KJ * PM, w, KJ * PM); c.fillStyle = '#A9A6B6'; for (let x = 0; x < w; x += 0.55 * PM) c.fillRect(x + 6, h - KJ * PM + 8, 0.47 * PM, KJ * PM - 24); };
// julkisivu: u = vasemmalta (z = +3) oikealle (z = -3), ovi keskellä
const JX = (m) => (3 + m) * PM, IKJ = [-2.2, -1.2, 1.2, 2.2];
function julkisivu(c, w, h) {
  const Y = (y) => h - y * PM;
  laudat(c, w, h, '#EBB852', KELT); kivijalka(c, w, h);
  c.fillStyle = VALK; for (const x of [0, w - 0.18 * PM]) c.fillRect(x, 0, 0.18 * PM, h - KJ * PM);
  for (const m of IKJ) ikkuna(c, JX(m - 0.275), Y(KJ + 0.85), 0.55, 0.95, false);
  c.fillStyle = VALK; c.fillRect(JX(-0.58), Y(KJ + 2.17), 1.16 * PM, 2.17 * PM); c.fillStyle = '#2F6670'; c.fillRect(JX(-0.45), Y(KJ + 2.05), 0.9 * PM, 2.05 * PM); c.strokeStyle = '#1E4651'; c.lineWidth = 7; c.strokeRect(JX(-0.33), Y(KJ + 0.95), 0.66 * PM, 0.75 * PM); c.fillStyle = '#D9B467'; c.beginPath(); c.arc(JX(0.30), Y(KJ + 1.05), 9, 0, 2 * PI); c.fill();
  c.fillStyle = 'rgba(70,40,30,0.35)'; c.fillRect(0, 0, w, 0.12 * PM);
  lumipenkka(c, w, h);
}
function julkisivuValo(c, w, h) {
  const Y = (y) => h - y * PM;
  for (const m of IKJ) ikkuna(c, JX(m - 0.275), Y(KJ + 0.85), 0.55, 0.95, true);
  c.fillStyle = '#FFD98A'; c.fillRect(JX(-0.28), Y(KJ + 1.88), 0.56 * PM, 0.55 * PM); c.fillStyle = '#2F6670'; c.fillRect(JX(0) - 4, Y(KJ + 1.88), 8, 0.55 * PM);
  // valosarja räystään alla ja jääpuikot
  for (let i = 0; i < 26; i++) { const x = (i + 0.5) / 26 * w, y = Y(SK - 0.20 - 0.07 * Math.abs(Math.sin(i * PI / 4))); c.fillStyle = rg(c, x, y, 0, 16, [[0, '#FFF6D0'], [0.4, '#FFD27E'], [1, 'rgba(255,190,90,0)']]); c.beginPath(); c.arc(x, y, 16, 0, 2 * PI); c.fill(); }
  c.fillStyle = 'rgba(215,232,255,0.85)'; for (let i = 0; i < 34; i++) { const x = hash1(i * 5 + 3) * w, L = (0.10 + 0.24 * hash1(i * 9)) * PM, y = Y(SK - 0.02); polku(c, [[x - 6, y], [x + 6, y], [x, y + L]]); c.fill(); }
}
// pääty (katsojaan päin, z = -3): leveys = talon syvyys 7,2 m
const PX2 = (x) => x * PM, PIKK = [1.35, 5.2];
function paaty(c, w, h) {
  const Y = (y) => h - y * PM;
  c.save(); polku(c, [[0, Y(0)], [0, Y(SK)], [w / 2, Y(HY - 0.05)], [w, Y(SK)], [w, Y(0)]]); c.clip();
  laudat(c, w, h, KELTV, '#A97A2C'); kivijalka(c, w, h);
  c.fillStyle = VALK; for (const x of [0, w - 0.18 * PM]) c.fillRect(x, Y(SK), 0.18 * PM, (SK - KJ) * PM); c.fillRect(0, Y(SK + 0.06), w, 0.10 * PM);
  for (const x of PIKK) ikkuna(c, PX2(x), Y(KJ + 0.85), 0.65, 0.95, false);
  c.restore(); lumipenkka(c, w, h);
}
function paatyValo(c, w, h) { for (const x of PIKK) ikkuna(c, PX2(x), h - (KJ + 0.85) * PM, 0.65, 0.95, true); }
function lape(oikea) { return (c, w, h) => {   // u = syvyys (vasen = katsojan puoli), v ylös räystäältä harjalle
  const R = rnd(oikea ? 7 : 3);
  c.fillStyle = oikea ? sek(PUNA, '#2A1530', 0.30) : PUNA; c.fillRect(0, 0, w, h); for (let x = 0; x < w; x += w / 24) { c.fillStyle = 'rgba(70,14,20,0.45)'; c.fillRect(x, 0, 5, h); c.fillStyle = 'rgba(255,170,130,0.28)'; c.fillRect(x + 5, 0, 4, h); }
  // paksu lumi: räystäällä ja päädyssä näkyy kaista punaista peltiä
  const ps = [[w * 0.055, 0]]; ps.push([w * 0.055, h * 0.88]); for (let i = 1; i <= 26; i++) ps.push([w * (0.055 + 0.89 * i / 26), h * (0.885 - 0.025 * Math.sin(i * 1.7) - 0.04 * R())]); ps.push([w * 0.945, 0]);
  polku(c, ps.map(([x, y]) => [x, y > 0 ? y + h * 0.025 : y])); c.fillStyle = 'rgba(60,20,40,0.45)'; c.fill();
  polku(c, ps); c.fillStyle = lg(c, 0, 0, 0, h, oikea ? [[0, '#AFBEE4'], [1, '#97A8D4']] : [[0, '#FFFFFF'], [1, '#D3DFF8']]); c.fill(); c.save(); c.clip();
  for (let i = 0; i < 60; i++) { c.fillStyle = al(i % 2 ? '#FFFFFF' : '#8FA2D0', 0.20); c.beginPath(); c.ellipse(w * R(), h * R(), w * (0.02 + 0.06 * R()), h * 0.022, 0.1 * (R() - 0.5), 0, 2 * PI); c.fill(); } c.restore();
  c.fillStyle = VALK; for (const x of [0, w * 0.986]) c.fillRect(x, 0, w * 0.014, h); c.fillRect(0, h * 0.985, w, h * 0.015);
}; }
const nelio = (nimi, kv, p, n, savy, jz, omavalo) => ({ l: 'nelio', z: jz, kuva: kv, p, n, savy, sumuK: 0, omavalo });
const yksivari = (nimi, v) => kuva(nimi, 16, 16, (c, w, h) => { c.fillStyle = v; c.fillRect(0, 0, w, h); });
function talo(t) {
  const out = [];
  // julkisivu portille päin
  const J = [[0, 0, 3], [0, 0, -3], [0, SK, 3], [0, SK, -3]], Jv = J.map(([x, y, z]) => [x - 0.01, y, z]);
  out.push(nelio('js', kuva('ilma_julkisivu', 900, Math.round(SK * PM), julkisivu), J, [-1, 0, 0], [1.10, 1.08, 1.06], 0.9, 0.18));
  out.push({ ...nelio('jv', kuva('ilma_julkisivuValo', 900, Math.round(SK * PM), julkisivuValo), Jv, [-1, 0, 0], [1.5, 1.35, 1.15], 0.89, 1), });
  // avoportaat: taso 1,5 x 1,9 m ja kolme askelmaa portille päin, ei kattoa
  const taso = (y, x0, x1, jz) => ({ l: 'maa', z: jz, mk: [y, 0, 0, 0], rect: [x0, -0.95, x1, 0.95], verkko: [1, 1], sumuK: 0, kuva: kuva('ilma_askelma', 64, 256, (c, w, h) => { c.fillStyle = '#B5917A'; c.fillRect(0, 0, w, h); c.fillStyle = '#5B4048'; c.fillRect(0, 0, w * 0.14, h); c.fillStyle = '#EEF3FF'; c.fillRect(0, 0, w, h * 0.13); c.fillRect(0, h * 0.87, w, h * 0.13); }) });
  const nousu = (x, y0, y1, jz) => nelio('no', yksivari('ilma_nousu', '#6E4C50'), [[x, y0, 0.95], [x, y0, -0.95], [x, y1, 0.95], [x, y1, -0.95]], [-1, 0, 0], [1, 1, 1], jz, 0.12);
  const d = KJ / 4;
  for (let i = 0; i < 3; i++) { const x0 = -2.40 + 0.30 * i; out.push(nousu(x0, d * i, d * (i + 1), 0.70 - 0.04 * i), taso(d * (i + 1), x0, x0 + 0.30, 0.68 - 0.04 * i)); }
  out.push(nousu(-1.5, d * 3, KJ, 0.55), taso(KJ, -1.5, 0, 0.54));
  out.push({ l: 'kuva', kuva: kuva('ilma_porrassivu', 480, 120, (c, w, h) => { const X = (x) => (x + 2.4) / 2.4 * w, Y = (y) => h - y / 0.55 * h; polku(c, [[X(-2.4), Y(0)], [X(-2.4), Y(d)], [X(-2.1), Y(d)], [X(-2.1), Y(2 * d)], [X(-1.8), Y(2 * d)], [X(-1.8), Y(3 * d)], [X(-1.5), Y(3 * d)], [X(-1.5), Y(KJ)], [X(0), Y(KJ)], [X(0), Y(0)]]); c.fillStyle = '#8A6458'; c.fill(); }), x: -1.2, y: 0, z: -0.951, jz: 0.45, w: 2.4, h: 0.55, sumuK: 0 });
  // pääty katsojaan päin ja sen ikkunat
  out.push({ l: 'kuva', kuva: kuva('ilma_paaty', Math.round(7.2 * PM), Math.round(HY * PM), paaty), x: 3.6, y: 0, z: -3, jz: 0.2, w: 7.2, h: HY, sumuK: 0, omavalo: 0.10, savy: [0.86, 0.86, 0.92] });
  out.push({ l: 'kuva', kuva: kuva('ilma_paatyValo', Math.round(7.2 * PM), Math.round(HY * PM), paatyValo), x: 3.6, y: 0, z: -3.01, jz: 0.19, w: 7.2, h: HY, sumuK: 0, omavalo: 1, savy: [1.5, 1.35, 1.15] });
  // katto: kaksi lapetta, harja julkisivun suuntainen
  const L = kuva('ilma_lapeV', 1024, 640, lape(false)), Ro = kuva('ilma_lapeO', 1024, 640, lape(true)), z0 = -3.35, z1 = 3.35, ex = 0.35, ey = SK - 0.10;
  out.push(nelio('lv', L, [[-ex, ey, z0], [-ex, ey, z1], [3.6, HY, z0], [3.6, HY, z1]], [-0.5, 0.86, 0], [1.02, 1.02, 1.05], 0.1, 0.10));
  out.push(nelio('lo', Ro, [[7.2 + ex, ey, z0], [7.2 + ex, ey, z1], [3.6, HY, z0], [3.6, HY, z1]], [0.5, 0.86, 0], [0.80, 0.80, 0.92], 0.09, 0.08));
  out.push(nelio('rl', yksivari('ilma_raystas', '#F6F9FF'), [[-ex - 0.01, ey - 0.02, z0], [-ex - 0.01, ey - 0.02, z1], [-ex - 0.01, ey + 0.14, z0], [-ex - 0.01, ey + 0.14, z1]], [-1, 0, 0], [1, 1, 1.05], 0.08, 0.35));
  out.push(nelio('hl', yksivari('ilma_harjalumi', '#F8FBFF'), [[3.45, HY - 0.02, z0], [3.45, HY - 0.02, z1], [3.75, HY - 0.02, z0], [3.75, HY - 0.02, z1]], [0, 1, 0], [1.05, 1.05, 1.08], 0.07, 0.25));
  // piippu harjalla, portilta katsottuna oikealla
  out.push({ l: 'kuva', kuva: kuva('ilma_piippu', 140, 250, (c, w, h) => { c.fillStyle = lg(c, 0, 0, w, 0, [[0, '#B5725A'], [1, '#7E4A3E']]); c.fillRect(w * 0.12, h * 0.16, w * 0.76, h * 0.84); for (let i = 0; i < 11; i++) { c.fillStyle = 'rgba(230,190,160,0.45)'; c.fillRect(w * 0.12, h * (0.2 + 0.07 * i), w * 0.76, 3); } c.fillStyle = '#6A3A34'; c.fillRect(w * 0.02, h * 0.12, w * 0.96, h * 0.07); c.fillStyle = '#F6F9FF'; c.beginPath(); c.ellipse(w * 0.5, h * 0.11, w * 0.46, h * 0.055, 0, 0, 2 * PI); c.fill(); }), x: 3.6, y: 5.36, z: -1.4, jz: 0.04, w: 0.72, h: 1.25, sumuK: 0 });
  for (let k = -3; k <= 0; k++) out.push(I.savu([3.6, 6.65, -1.4], t, Math.floor(t / 1.6) * 1.6 + k * 1.6, { kesto: 4.6, r: 0.11, k: 0.26, nousu: 0.45, tuuli: 0.35, vali: 0.2 }));
  return out;
}

// ---------------------------------------------------------------- portti, aita, takaranta
function portti() {
  const p = (z) => ({ l: 'kuva', kuva: kuva('ilma_portti', 130, 460, (c, w, h) => { c.fillStyle = lg(c, w * 0.2, 0, w * 0.8, 0, [[0, '#FFFFFF'], [0.5, VALK], [1, '#A39FB4']]); c.fillRect(w * 0.22, h * 0.10, w * 0.56, h * 0.90); c.fillRect(w * 0.08, h * 0.09, w * 0.84, h * 0.045); c.fillStyle = '#FFFFFF'; c.beginPath(); c.moveTo(w * 0.08, h * 0.095); c.bezierCurveTo(w * 0.14, -h * 0.01, w * 0.86, -h * 0.01, w * 0.92, h * 0.095); c.fill(); }), x: -9.5, y: 0, z, w: 0.54, h: 1.9, omavalo: 0.14 });
  const out = [p(1.2), p(-1.2)];
  const pikku = kuva('ilma_pinna', 40, 200, (c, w, h) => { polku(c, [[w * 0.2, h], [w * 0.2, h * 0.14], [w * 0.5, 0], [w * 0.8, h * 0.14], [w * 0.8, h]]); c.fillStyle = '#6E4C4C'; c.fill(); c.fillStyle = '#FFFFFF'; c.beginPath(); c.ellipse(w * 0.5, h * 0.08, w * 0.38, h * 0.07, 0, 0, 2 * PI); c.fill(); });
  const rima = kuva('ilma_rima', 16, 16, (c, w, h) => { c.fillStyle = '#5E4046'; c.fillRect(0, 0, w, h); });
  for (const [z0, z1] of [[-9.6, -1.6], [1.6, 8.4]]) { for (let z = z0; z <= z1 + 0.01; z += 0.42) out.push({ l: 'kuva', kuva: pikku, x: -9.5, y: 0, z, w: 0.16, h: 0.98, omavalo: 0.08 }); out.push(nelio('ri', rima, [[-9.49, 0.55, z0], [-9.49, 0.55, z1], [-9.49, 0.70, z0], [-9.49, 0.70, z1]], [1, 0, 0], [1, 1, 1], (z0 + z1) / 2 + 0.01, 0.1)); }
  return out;
}
const ihmiset = [[14.35, -0.25, 1.72, 0], [15.45, -0.40, 1.55, 1], [16.45, -0.30, 1.10, 2], [17.45, -0.40, 1.80, 3], [18.75, -0.25, 1.66, 1]];
// ihmisten varjot lumella: jaloista poispäin nuotiosta; leveys kasvaa etäisyyden myötä (pistemäinen valo)
function varjoIhmiset(tr, lep) {
  return { l: 'maa', z: 700, mk: [0.02, 0, 0, 0], rect: [8, -9, 26, 6], verkko: [1, 1], sumuK: 0, kuva: elava('ilma_varjot', 1200, 1000, Math.round(tr * 30), (c, w, h) => {
    const X = (x) => (x - 8) / 18 * w, Z = (z) => h - (z + 9) / 15 * h;
    c.filter = 'blur(2px)';
    ihmiset.forEach(([x0, z0, H, m], i) => {
      const x = x0 + 0.10 * Math.sin(tr * (0.9 + 0.17 * i) + i * 2.1), z = z0 + 0.06 * Math.sin(tr * 0.7 + i), dx = x - NUOTIO[0], dz = z - NUOTIO[1], d = Math.hypot(dx, dz), ux = dx / d, uz = dz / d, L = H * 2.75 * (1.0 + 0.35 * (1 - lep));
      // s = korkeus 0..1 jaloista päälakeen, l = sivumitta metreinä hänen omassa koossaan
      const P = (s, l) => { const lev = (1.15 + 0.45 * s) * H / 1.7; return [X(x + ux * s * L - uz * l * lev), Z(z + uz * s * L + ux * l * lev)]; };
      const kuvio = (ps) => { c.beginPath(); ps.forEach(([s, l], j) => { const [a, b] = P(s, l); j ? c.lineTo(a, b) : c.moveTo(a, b); }); c.closePath(); c.fill(); };
      c.fillStyle = 'rgba(20,16,52,0.92)';
      const haa = 0.025 * Math.sin(tr * 1.3 + i), k = m === 2 ? 1.0 : 1.0;
      for (const q of [-1, 1]) kuvio([[0, q * 0.27], [0, q * 0.09], [0.22, q * 0.08], [0.47, q * 0.01], [0.47, q * 0.20], [0.22, q * 0.22]]);
      kuvio([[0.45, -0.21 * k], [0.55, -0.17], [0.68, -0.22], [0.76, -0.28 + haa], [0.805, -0.20 + haa], [0.82, -0.07 + haa], [0.85, -0.06 + haa], [0.85, 0.06 + haa], [0.82, 0.07 + haa], [0.805, 0.20 + haa], [0.76, 0.28 + haa], [0.68, 0.22], [0.55, 0.17], [0.45, 0.21]]);
      for (const q of [-1, 1]) if (m === 3 && q > 0) kuvio([[0.77, 0.24], [0.66, 0.50], [0.90, 0.56 + haa], [0.99, 0.46 + haa], [0.93, 0.40 + haa], [0.86, 0.45], [0.70, 0.40], [0.73, 0.22]]); else kuvio([[0.77, q * 0.24], [0.62, q * 0.40], [0.43, q * 0.43], [0.42, q * 0.33], [0.60, q * 0.31], [0.72, q * 0.20]]);
      const [a, b] = P(0.915, haa * 1.4), [a2, b2] = P(1.0, haa * 1.4), lev = (1.15 + 0.45 * 0.92) * H / 1.7;
      c.beginPath(); c.ellipse(a, b, Math.hypot(a2 - a, b2 - b), 0.15 * lev * w / 18, Math.atan2(b2 - b, a2 - a), 0, 2 * PI); c.fill();
      if (m === 1) { const [p, q] = P(1.045, haa * 1.4); c.beginPath(); c.arc(p, q, 0.09 * w / 18, 0, 2 * PI); c.fill(); }
    });
    c.filter = 'none';
  }) };
}
function takaranta(t, tr, lep, syty) {
  const out = [], [fx, fz] = NUOTIO;
  out.push({ l: 'laikka', z: 750, x: fx, pz: fz - 1.4, w: 17, d: 13, v: [1.30 * lep, 0.55 * lep, 0.10 * lep, 0.68], pot: 1.2, lisa: 0.7 });
  out.push(varjoIhmiset(tr, Math.min(1, lep)));
  out.push({ l: 'kuva', kuva: kuva('ilma_halot', 300, 120, (c, w, h) => { c.lineCap = 'round'; for (const [x0, y0, x1, y1] of [[0.08, 0.86, 0.72, 0.40], [0.92, 0.86, 0.28, 0.40], [0.20, 0.92, 0.88, 0.70], [0.12, 0.66, 0.80, 0.92]]) { c.strokeStyle = '#3A2420'; c.lineWidth = 26; c.beginPath(); c.moveTo(w * x0, h * y0); c.lineTo(w * x1, h * y1); c.stroke(); c.fillStyle = '#C98A55'; c.beginPath(); c.arc(w * x0, h * y0, 12, 0, 2 * PI); c.fill(); } }), x: fx, y: -0.05, z: fz - 0.05, w: 1.9, h: 0.76, omavalo: 0.25 });
  out.push(I.liekki('im1', fx - 0.28, 0.20, fz - 0.10, 2.0 * lep, t, 1), I.liekki('im2', fx + 0.42, 0.18, fz - 0.12, 1.55 * lep, t + 3.1, 1), I.liekki('im3', fx + 0.02, 0.25, fz - 0.14, 2.45 * lep, t + 1.7, 0.85));
  out.push({ l: 'kehra', x: fx, y: 1.0, z: fz - 0.2, r: 4.2, v: [0.85 * lep, 0.40 * lep, 0.12 * lep, 0.42], pot: 2.6 });
  for (let i = 0; i < 22; i++) { const p = 1.5 + hash1(i * 3), u = ((t / p + hash1(i * 7)) % 1); out.push({ l: 'kehra', x: fx + (hash1(i * 5) - 0.5) * 1.4 + 0.9 * u, y: 1.0 + 3.2 * u, z: fz - 0.2, r: 0.075, v: [2.6, 1.4, 0.4, (1 - u) * 0.9], pot: 0.8 }); }
  // kolme kipinäpurkausta (laajennus_trioli)
  for (let j = 0; j < 3; j++) { const d = tr - aika('laajennus_trioli') - 0.45 * j; if (d < 0 || d > 1.4) continue; for (let i = 0; i < 34; i++) { const a = PI * (0.18 + 0.64 * hash1(i * 3 + j * 101)), v0 = 3.0 + 3.6 * hash1(i * 5 + j * 57), x = fx + Math.cos(a) * v0 * d * 0.7, y = 1.3 + Math.sin(a) * v0 * d - 2.6 * d * d; out.push({ l: 'kehra', x, y: Math.max(0.1, y), z: fz - 0.25, r: 0.13, v: [3.0, 1.8, 0.55, Math.max(0, 1 - d / 1.4)], pot: 0.8 }); } out.push({ l: 'kehra', x: fx, y: 1.3, z: fz - 0.26, r: 2.4, v: [1.0, 0.55, 0.18, 0.55 * Math.exp(-d / 0.18)], pot: 2 }); }
  for (const q of AITA) out.push(kuusi(q));
  // penkki ja höyryävät mukit polun vieressä
  out.push({ l: 'kuva', kuva: kuva('ilma_penkki', 640, 230, (c, w, h) => { c.fillStyle = '#5B3C3A'; c.fillRect(w * 0.08, h * 0.42, w * 0.06, h * 0.58); c.fillRect(w * 0.86, h * 0.42, w * 0.06, h * 0.58); c.fillStyle = '#9A6E58'; c.fillRect(0, h * 0.34, w, h * 0.16); c.fillStyle = '#EAF1FF'; c.fillRect(0, h * 0.30, w * 0.12, h * 0.07); for (const [x, q] of [[0.18, '#F2ECE0'], [0.34, '#5F7BB8'], [0.66, '#D9B467'], [0.80, '#C24A3E']]) { c.fillStyle = q; c.beginPath(); c.roundRect(w * x, h * 0.05, w * 0.075, h * 0.30, 6); c.fill(); } }), x: 11.55, y: 0, z: 0.35, w: 1.7, h: 0.62, omavalo: 0.12 });
  for (const x of [11.05, 11.33, 11.87, 12.1]) out.push(I.savu([x, 0.62, 0.35], t, Math.floor(t / 2.1) * 2.1 - 2.1, { kesto: 2.6, r: 0.05, k: 0.26, nousu: 0.3 }));
  // rakettiteline: kuusi sytyttämätöntä rakettia
  out.push({ l: 'kuva', kuva: kuva('ilma_teline', 620, 600, (c, w, h) => { c.lineCap = 'round'; for (let i = 0; i < 6; i++) { const x = w * (0.11 + 0.155 * i); c.strokeStyle = '#8E6A52'; c.lineWidth = 13; c.beginPath(); c.moveTo(x, h * 0.90); c.lineTo(x, h * 0.30); c.stroke(); c.fillStyle = ['#C24A3E', '#3F62B4', '#D9B03C', '#2F7E62', '#C24A3E', '#3F62B4'][i]; c.fillRect(x - 27, h * 0.14, 54, h * 0.30); c.fillStyle = '#F4ECE0'; c.fillRect(x - 27, h * 0.25, 54, h * 0.035); c.fillStyle = '#2E2838'; polku(c, [[x - 32, h * 0.14], [x + 32, h * 0.14], [x, h * 0.015]]); c.fill(); } c.strokeStyle = '#4E342E'; c.lineWidth = 30; for (const [a, b] of [[0.06, 0.01], [0.94, 0.99]]) { c.beginPath(); c.moveTo(w * a, h * 0.66); c.lineTo(w * b, h * 0.98); c.stroke(); } c.fillStyle = '#6E4C40'; c.fillRect(w * 0.02, h * 0.62, w * 0.96, h * 0.09); c.fillStyle = '#EAF1FF'; c.fillRect(w * 0.02, h * 0.61, w * 0.96, h * 0.022); }), x: 20.7, y: 0, z: -0.5, w: 2.4, h: 2.3, omavalo: 0.14 });
  out.push({ l: 'laikka', z: 690, x: 20.9, pz: -0.75, w: 2.6, d: 0.6, v: [0.04, 0.06, 0.18, 0.55], pot: 0.8 });
  // ulkotulet takaovelta rantaan: leimahtavat yksi kerrallaan (aksentti_A_045)
  SOIHDUT.forEach(([x, z], i) => { const d = syty - 0.12 * i, k = 0.55 + 0.45 * smooth(0, 0.10, d) + (d > 0 ? 0.7 * Math.exp(-d / 0.35) : 0); out.push(I.ulkotuli('is' + i, x, 0, z, 0.72, t, Math.min(1.5, k)), { l: 'laikka', z: 740 - i * 0.1, x, pz: z - 0.15, w: 2.6, d: 1.9, v: [0.95 * k, 0.50 * k, 0.16 * k, 0.34], pot: 1.6, lisa: 0.9 }); });
  return out;
}

// ---------------------------------------------------------------- hän: yksi jälkijono jään yli ja pieni juokseva hahmo sen päässä
const PIT = HANEN.slice(1).map((p, i) => Math.hypot(p[0] - HANEN[i][0], p[1] - HANEN[i][1])), KOKO = PIT.reduce((a, b) => a + b, 0);
const kohta = (s) => { let i = 0; while (i < PIT.length - 1 && s > PIT[i]) { s -= PIT[i]; i++; } const u = clamp(s / PIT[i]), a = HANEN[i], b = HANEN[i + 1]; return { x: lerp(a[0], b[0], u), z: lerp(a[1], b[1], u), dx: (b[0] - a[0]) / PIT[i], dz: (b[1] - a[1]) / PIT[i] }; };
const matkaXlle = (x) => { let s = 0; while (s < KOKO && kohta(s).x < x) s += 0.1; return s; };
let MT = null; const kulku = () => { if (MT) return MT; const t0 = aika('lautanen_3'), t1 = aika('laajennus_laskee'), T = t1 - t0, s0 = matkaXlle(-22.4), v = (KOKO - s0) / (T - 1.0); return (MT = matka([[t0, v], [t1 - 2.5, v], [t1, v * 0.2], [t1 + 9, v * 0.2]], s0)); };
let JALJET = null;
function jaljet(s, k) {
  if (!JALJET) { JALJET = []; let i = 0; for (let q = 0.4; q < KOKO; q += 0.62, i++) { const p = kohta(q), l = (i % 2 ? 0.17 : -0.17); JALJET.push({ q, x: p.x - p.dz * l, z: p.z + p.dx * l, kier: Math.atan2(p.dz, p.dx) }); } }
  const out = [];
  for (const j of JALJET) { if (j.q > s - 0.3 || j.x < -44) continue; const lampo = 0.9 * k;
    out.push({ l: 'laikka', z: 600, x: j.x + 0.03, pz: j.z - 0.07, w: 0.60, d: 0.32, kier: j.kier, v: [0.50 + 0.6 * lampo, 0.60 + 0.25 * lampo, 0.90 - 0.45 * lampo, 0.32], pot: 0.6, lisa: 0.1 }, { l: 'laikka', z: 599, x: j.x, pz: j.z, w: 0.58, d: 0.28, kier: j.kier, v: [0.004, 0.008, 0.040, 0.96], pot: 0.3 }); }
  return out;
}
function han(t, tr, a45) {
  const m = kulku(), s = m.x(tr), p = kohta(s), pt = kohta(m.x(t)), v = m.v(tr), a = juoksu(s / 1.45), katso = 1 - smoother(a45 + 2.5, a45 + 4.0, tr);
  const as = { ...a, paa: a.paa - 24 * katso, kaula: a.kaula - 9 * katso };
  const k = kullervo('ilma', tr, { x: pt.x, y: 0.02, z: pt.z, asento: as, suunta: 1, omavalo: 0.85, pit: 1.85, sumuK: 0, iso: { k: 1.9, x: 0, y: 0.95 }, savy: [1.3, 1.3, 1.3] });
  return { k, p, pt, s, v };
}

// ---------------------------------------------------------------- raketti: kultainen paju kylän puolella metsän yllä; kipinät roikkuvat ja putoavat pitkään
const RK = { x: -2.6, y: 4.6, z: 9.5, r: 6.4 };
function rakettiKuva(d) {
  return elava('ilma_paju', 1024, 1024, Math.round(d * 30), (c, w) => {
    const R = rnd(77), C = w / 2; c.globalCompositeOperation = 'lighter'; c.lineCap = 'round';
    const n = 120;
    for (let i = 0; i < n; i++) {
      const a = 2 * PI * (i + 0.6 * R()) / n, v = 0.35 + 0.65 * Math.sqrt(R()), elo = 6.5 + 8.0 * R(), vi = R(), hi = clamp(1 - d / elo); if (hi <= 0) continue;
      const pt = (q) => { const u = 1 - Math.exp(-q / 0.34); return [C + Math.cos(a) * v * u * C * 0.80 * (1 + 0.012 * q), C - C * 0.10 + Math.sin(a) * v * u * C * 0.72 + C * (0.030 * q + 0.0016 * q * q)]; };
      const hanta = Math.min(d, 0.55 + 0.55 * Math.min(d, 4)), M2 = 12;
      for (let j = 0; j < M2; j++) { const [xa, ya] = pt(Math.max(0, d - hanta * (j + 1) / M2)), [xb, yb] = pt(Math.max(0, d - hanta * j / M2)), f = 1 - j / M2; c.strokeStyle = `rgba(255,255,255,${(0.85 * f * f * Math.pow(hi, 0.6)).toFixed(3)})`; c.lineWidth = 1.4 + 3.6 * f * (0.4 + 0.6 * hi); c.beginPath(); c.moveTo(xa, ya); c.lineTo(xb, yb); c.stroke(); }
      const [hx, hy] = pt(d), tw = d < 1.0 ? 1 : 0.55 + 0.45 * Math.sin(d * (9 + 8 * vi) + i * 2.4), rr = 8 + 6 * vi;
      c.fillStyle = rg(c, hx, hy, 0, rr, [[0, `rgba(255,255,255,${hi * tw})`], [0.3, `rgba(255,255,255,${0.55 * hi * tw})`], [1, 'rgba(255,255,255,0)']]); c.beginPath(); c.arc(hx, hy, rr, 0, 2 * PI); c.fill();
    }
  });
}

// ---------------------------------------------------------------- otos
const oD = (S, t, tr, o) => {
  const t0 = o.t0, loppuT = aika('laajennus_laskee'), a45 = S.cue('aksentti_A_045').aika, tri = aika('laajennus_trioli'), d = Math.max(0, t - t0), dr = Math.max(0, tr - t0);
  const T = loppuT - t0, sammu = 1 - smoother(T - 6.5, T, d);
  const valoK = smooth(0, 0.08, d) * (0.62 * Math.exp(-d / 0.55) + 0.66 * Math.exp(-d / 12)) * (0.15 + 0.85 * sammu);
  const voima = S.pehmea ? Math.min(1.2, S.pehmea('orkesteri_aanekkyys', 0.1, 0.6)(t)) : 0.6;
  const syty = tr - a45, lep = (0.82 + 0.22 * voima) * (1 + 0.05 * Math.sin(t * 7.3) + 0.03 * Math.sin(t * 13.1)) + (syty > 0 ? 0.35 * smooth(0, 0.10, syty) * Math.exp(-syty / 0.7) : 0);
  const V0 = { ...VALO.kuu, ymp: ker(VALO.kuu.ymp, 1.18), yla: ker(VALO.kuu.yla, 1.12), sumu: [0.009, 36] }, V = I.valaiseV(V0, KULTA, 0.80 * valoK);
  const H = han(t, tr, a45);
  // kamera: liuku oikealle ankkurista A45, pieni laajennus triolista
  const liu = smoother(a45 - 1.2, loppuT + 1.5, t), laaj = smoother(tri - 0.3, tri + 4.5, t), D = lerp(34.6, 36.8, laaj) + 0.5 * smooth(t0, loppuT, t);
  const VINO = 13, xc = lerp(0.5, 2.6, liu) - 0.3 * (1 - smooth(t0, a45, t)), kam = { x: xc - VINO, y: D, z: -D, f: 0.37, sx: -VINO / (0.37 * D), sy: 1 / 0.37 - 0.20, kohd: D * 1.02, aukko: 1.6 };
  const tasot = [
    { l: 'maa', z: 900, rect: [G.x0, G.z0, G.x1, G.z1], kuva: kuva('ilma_maa', 4096, Math.round(4096 * (G.z1 - G.z0) / (G.x1 - G.x0)), maaKuva), verkko: [46, 25], sumuK: 0.7 },
    jaljet(H.s, valoK),
    METSA.map(kuusi),
    talo(t), portti(),
    I.ulkotuli('ip1', -9.8, 0, -1.95, 0.80, t, 1), I.ulkotuli('ip2', -9.8, 0, 1.95, 0.80, t, 1),
    { l: 'laikka', z: 730, x: -9.8, pz: -1.9, w: 3.0, d: 2.4, v: [0.95, 0.50, 0.16, 0.42], pot: 1.5, lisa: 0.9 }, { l: 'laikka', z: 730, x: -9.8, pz: 1.9, w: 3.0, d: 2.4, v: [0.95, 0.55, 0.20, 0.44], pot: 1.5, lisa: 0.9 },
    { l: 'laikka', z: 729, x: 3.6, pz: -4.0, w: 8.0, d: 2.6, v: [0.90, 0.55, 0.20, 0.32], pot: 1.3, lisa: 0.85 },
    { l: 'laikka', z: 729, x: -2.0, pz: -0.2, w: 4.6, d: 3.6, v: [0.95, 0.58, 0.22, 0.42], pot: 1.4, lisa: 0.9 }, { l: 'laikka', z: 728, x: 9.3, pz: 0.3, w: 5.0, d: 3.4, v: [1.0, 0.62, 0.22, 0.55], pot: 1.1, lisa: 0.85 },
    takaranta(t, tr, lep, syty),
    H.k.tasot, varjot(H.k.tasot, { dx: KUU[0], dz: KUU[1], k: 0.62, z: 598, peh: [0.6, 0.8, 0.06] }),
    hengitys(H.k.suu, 1, t, { vali: 1.3, k: 0.9, koko: 1.2, kesto: 1.4 }),
  ];
  // raketti: puhkeaa täsmälleen otoksen alussa (lautanen_3); kipinät putoavat ja sammuvat, savu jää
  const kirkas = smooth(-0.05, 0.02, dr) * sammu, K = rakettiKuva(dr);
  tasot.push(
    { l: 'kehra', x: RK.x, y: RK.y, z: RK.z + 0.1, jz: -90, r: RK.r * 2.1, v: [...ker(KULTA, 0.42 * valoK), 0.42 * Math.min(1, valoK)], pot: 2.4 },
    { l: 'kuva', kuva: K, x: RK.x, y: RK.y - RK.r, z: RK.z, jz: -100, w: 2 * RK.r, h: 2 * RK.r, omavalo: 1, lisaava: true, savy: [1.9 * kirkas, 1.30 * kirkas, 0.52 * kirkas], sumuK: 0 },
    { l: 'kehra', x: RK.x, y: RK.y + 0.6, z: RK.z - 0.1, jz: -101, r: RK.r * 0.7, v: [2.2 * Math.exp(-d / 0.2), 1.7 * Math.exp(-d / 0.2), 1.0 * Math.exp(-d / 0.2), Math.exp(-d / 0.2)], pot: 2 },
  );
  const pisteet = [
    piste(RK.x, RK.y, RK.z - 2, KULTA, 2.2 * valoK + 0.001, 15),
    piste(NUOTIO[0], 1.6, NUOTIO[1] - 0.8, lin('#FF9A40'), 2.6 * lep, 3.6),
    piste(-1.8, 1.8, -0.8, LAMPPU, 1.0, 2.6),
  ];
  return { maailma: maailma(V, MAA, tasot, pisteet), kam };
};

export const otokset = [{ id: '11D', alku: 'lautanen_3', f: oD }];
