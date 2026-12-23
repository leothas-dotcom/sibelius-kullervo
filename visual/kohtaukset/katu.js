// katu.js – K18–K21 yhteinen puutalokatu (6.12. ilta). Ei kohtaus itse: k18.js … k21.js kutsuvat piirraKatu(K, t, T).
// Kaikki näkyvä on parametreissa T (tila), jonka kohtaus laskee cueista; tämä tiedosto vain piirtää. Ei Math.randomia.
// Sommitelma levossa 1920 x 1080; talorivi syvyydellä 1 (kasvot kameraan), katu edessä (K.maailma), takarivi ja taivas takana.
// P77 RINNEKYLÄ (taustakerros D 1,35, korttiaihe 14-16, käsikirjoitus 9.6 K18; piirretään ennen kadun taloja, ei koske niihin):
// näkyvä asia                                  | cue / kanava                                                      | aikavakio
// taustaikkunat syttyvät (10 taloa, 15 ikkunaa)| T.ikkunat[Wn].pala = aikataulu(S): aksentti_A_050 (W0), aksentti_B_210–219 (W1–W7) | smoothstep 0,5 s
// taustaikkunat sammuvat K21:ssä                | sama pala: aksentti_A_072–077 (W5 ei käytetä, lapsen ikkuna jää omaksi)          | smoothstep 0,35 s
// savu taustan piipuista (kaikki 10 taloa)     | S.pehmea('jouset_arco') -> S.voima (jouset = maa, tuuli)          | nousu 0,5 s / lasku 2,0 s; massa 2, kitka 1,5 -> noin 1,3 s
// savun sivuvire                               | T.tuuli (sama kuin kadun talojen savu)                            | kohtauksen oma
// rinteen lumi, talot, katot, kuuset            | staattinen sommitelma (ei liikettä, ei ääniankkuria; parallaksi kameran liikkeestä D 1,35) | –
import { clamp, lerp, smooth, hash, palikka } from '../kortti.js';
import { piirraKeho } from '../keho.js';

export const HOR = 600, VR = 830;                                  // horisontti ja talojen maaraja syvyydellä 1
export const yS = (D) => HOR + (VR - HOR) / D;                      // maan y syvyydellä D (kuvan y)
export const HAHMO = { D: 0.92, korkeus: 125, xPortaat: 1335 };     // kävelysyvyys, korkeus kuvassa (D 0.92), paikka portailla   // P73: 184 -> 125: seinä 200 px ≈ 3 m, joten 1,8 m mies ≈ 120 px (oli jättiläinen talojen rinnalla)
export const KIVI = 30;                                             // kivijalka (px)

// talot vasemmalta oikealle: x keskikohta, w leveys, h seinä, r katon korkeus, laji (väriperhe), ikkunat [id, x], ovi x
export const TALOT = [
  { id: 'T0', x: -330, w: 400, h: 150, r: 110, laji: 'harmaa', ikkunat: [], aitta: true },
  { id: 'T1', x: 120, w: 340, h: 200, r: 120, laji: 'okra', ikkunat: [['W0', 45], ['W1', 195]], ovi: 120 },
  { id: 'T2', x: 505, w: 330, h: 190, r: 118, laji: 'valkoinen', ikkunat: [['W2', 425], ['W3', 585]], ovi: 505 },
  { id: 'T3', x: 875, w: 330, h: 205, r: 125, laji: 'sininen', ikkunat: [['W4', 805]], ovi: 945 },
  { id: 'T4', x: 1265, w: 380, h: 210, r: 128, laji: 'valkoinen2', ikkunat: [['Wk', 1165]], ovi: 1385, kortin: true },
  { id: 'T5', x: 1690, w: 400, h: 200, r: 122, laji: 'okra', ikkunat: [['W5', 1575], ['W6', 1700], ['W7', 1815]] },
  { id: 'T6', x: 2120, w: 380, h: 150, r: 105, laji: 'harmaa', ikkunat: [], aitta: true },
];
export const IKKUNA = { w: 60, h: 92 };
export const LAPSI = 'W5';
export const IKKUNAT = TALOT.flatMap((T) => T.ikkunat.map(([id, x]) => ({ id, x, talo: T.id, yAla: VR - KIVI - T.h * 0.32 })));
export const LIPPU = { x: 1045, D: 1.06, yHuippu: 250, pituus: 168, korkeus: 103 };
// kortin talon postiluukku: oven KESKELLÄ (oven keskilinja 1385; levyn keskipiste = POSTILUUKKU + (4, -2)), vyötärön korkeudella (noin 1,0-1,1 m: 0,51 oven korkeudesta maasta)
// mitat samassa mittakaavassa kuin ovi (0,9 m x 2,0 m = 64 x 150 px): luukku 25 cm = 18 px (0,28 oven leveydestä), korkeus 6,5 cm = 5 px
export const POSTILUUKKU = { x: 1381, y: VR - KIVI - 75 };
export const LUUKKU_MITAT = { w: 18, h: 5 };

// ---------------- värit ----------------
const P = {
  taivas: ['#0F1838', '#16224A', '#1F2F5E', '#2A3F73', '#35508A'],
  kuu: '#E6ECF4', kuuKeha: ['#24386B', '#2C447A'],
  tahti: '#DCE4F2',
  kauko: '#22325F', kirkko: '#1E2C55', puu: '#1A264A', takarivi: '#26365F', takariviLumi: '#7E93BE',
  lumi: '#C7D3E8', lumiV: '#97A8CB', lumiT: '#7E90B8', lumiValo: '#E2EAF6',
  katto: '#262E4E', kattoV: '#1B213A',
  kivi: '#3C4363', kiviV: '#2C3250',
  okra: '#B39257', okraV: '#8A6F45', valkoinen: '#B9C1D2', valkoinenV: '#8F99B0', valkoinen2: '#A9B3C8', valkoinen2V: '#838DA6',
  sininen: '#6C84AE', sininenV: '#4F6590', harmaa: '#7D8396', harmaaV: '#5F6578',
  nurkka: '#D5DBE6', ovi: '#3B4466', oviV: '#2B3250', messinki: '#C2A15E',
  lasi: '#141D3A', lasiH: '#2A3866', verho: '#2A3558',
  lampo: '#F0A24A', lampoY: '#F7C46A', liekki: '#FFE7A0', liekkiY: '#FFF8E2', kynttila: '#F4EEE0', verhoL: '#F6D9A0', kajo: '#F3B460',
  aita: '#9DA9C2', aitaV: '#707C98', etu: '#0E1428', etuV: '#141B33',
  lippuValk: '#E9EEF5', lippuValkV: '#BAC5D8', lippuSin: '#1F4C9A', lippuSinV: '#173A78', tanko: '#C8CEDB',
  lanka: '#0B1024', tolppa: '#1A2140',
  savu: '#5A6C98', hoyry: '#DDE6F3', jalki: '#8C9DC4', jalkiV: '#6F81AA',
  punainen: '#BA2B28', punaV: '#E0574A', punaT: '#7C1F2E', punaK: '#F08A6E',
  vihrea: '#A6E878', vihreaV: '#D8F7A8', vihreaT: '#4E8A4A',
  siluetti: '#3A2A22',
};
export const PALETTI = P;

// hex <-> rgb, sekoitus, valaistus (punainen/vihreä valo pinnalla: perussävy kerrottuna valolla + pieni lisä)
const rgb = (h) => { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
const hex = (c) => '#' + c.map((v) => clamp(Math.round(v), 0, 255).toString(16).padStart(2, '0')).join('');
export const sek = (a, b, k) => { if (k <= 0) return a; if (k >= 1) return b; const A = rgb(a), B = rgb(b); return hex(A.map((v, i) => v + (B[i] - v) * k)); };
// Taivaan väri (laji 'taivas') käyttää vanhaa kaavaa; muut pinnat uutta: vaalea pinta saa valoa (punainen/vihreä kerroin),
// tumma pinta pysyy viileänä (violetti varjosävy), joten valööri säilyy eikä kuva tasoitu yhdeksi pinkiksi.
function valaise(h, T, laji) {
  const v = valaise0(h, T, laji), y = T.yo || 0;   // T.yo 0..1: yö, pinnat tummenevat ja sinertyvät (taivas ja valonlähteet eivät)
  return y > 0 && laji !== 'taivas' ? hex(rgb(v).map((q, i) => q * (1 - clamp(y, 0, 1) * [0.46, 0.4, 0.28][i]))) : v;
}
function valaise0(h, T, laji) {
  const r = T.punainen || 0, g = T.vihrea || 0;
  if (r <= 0 && g <= 0) return h;
  const c = rgb(h), lum = (0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]) / 255;
  if (laji === 'taivas') {
    const lit = (L) => { const l = rgb(L); return hex(c.map((v, i) => v * (0.35 + 0.65 * l[i] / 255) + 0.4 * l[i] * lum)); };
    let o = h;
    if (r > 0) o = sek(o, lit(P.punainen), r);
    if (g > 0) o = sek(o, lit(P.vihrea), g);
    return o;
  }
  const w = smooth(0.42, 0.86, lum);                                   // 0 = varjopinta, 1 = valopinta
  const mix3 = (a, b) => a.map((v, i) => lerp(v, b[i], w));
  let o = h;
  if (r > 0) { const M = mix3([0.80, 0.64, 0.88], [1.0, 0.60, 0.66]); o = sek(o, hex(c.map((v, i) => v * M[i] + (i === 0 ? 26 * w : 0))), clamp(r, 0, 1)); }
  if (g > 0) { const M = mix3([0.70, 0.88, 0.86], [0.82, 1.0, 0.70]); o = sek(o, hex(rgb(o).map((v, i) => v * M[i] + (i === 1 ? 22 * w : 0))), clamp(g, 0, 1)); }
  return o;
}
const punaVoima = (T) => Math.max(T.punainen || 0, T.vihrea || 0);        // yläpinnan valo-/varjokerrosten voimakkuus
const valoSavy = (T) => ((T.vihrea || 0) > (T.punainen || 0) ? { valo: '255,240,170', varjo: '30,44,74' } : { valo: '255,170,150', varjo: '38,22,70' });

// ---------------- palikat ----------------
function suorak(c, x, y, w, h, v) { c.fillStyle = v; c.fillRect(x, y, w, h); }
function polku(c, pts, v, a = 1) { c.beginPath(); pts.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.closePath(); c.globalAlpha = a; c.fillStyle = v; c.fill(); c.globalAlpha = 1; }

// lumikerros katolla: yläreuna harjaa pitkin, alareuna aaltoileva räystään yli
function kattoLumi(c, x0, x1, yH, yR, T, siemen) {
  const v = valaise(P.lumi, T), vV = valaise(P.lumiV, T);
  c.beginPath(); c.moveTo(x0 + 10, yH - 4); c.lineTo(x1 - 10, yH - 4);
  const n = 14;
  for (let i = n; i >= 0; i--) { const x = lerp(x0 - 12, x1 + 12, i / n); c.lineTo(x, yR + 6 + 7 * hash(siemen * 7 + i) + (i % 3 === 0 ? 6 : 0)); }
  c.closePath(); c.fillStyle = v; c.fill();
  // varjoreuna räystään alla
  c.beginPath();
  for (let i = 0; i <= n; i++) { const x = lerp(x0 - 12, x1 + 12, i / n); c.lineTo(x, yR + 6 + 7 * hash(siemen * 7 + i) + (i % 3 === 0 ? 6 : 0)); }
  for (let i = n; i >= 0; i--) { const x = lerp(x0 - 12, x1 + 12, i / n); c.lineTo(x, yR - 2 + 4 * hash(siemen * 3 + i)); }
  c.closePath(); c.fillStyle = vV; c.fill();
  const s = punaVoima(T);
  if (s > 0) {   // taivaan hajavalo: harjalla valoa, räystään alla syvä varjo (liukuma), tasainen pinkki pois
    const sv = valoSavy(T), W = x1 - x0;
    c.save(); c.beginPath(); c.moveTo(x0 + 10, yH - 4); c.lineTo(x1 - 10, yH - 4);
    for (let i = n; i >= 0; i--) { const x = lerp(x0 - 12, x1 + 12, i / n); c.lineTo(x, yR + 6 + 7 * hash(siemen * 7 + i) + (i % 3 === 0 ? 6 : 0)); }
    c.closePath(); c.clip();
    const gy = c.createLinearGradient(0, yH - 4, 0, yR + 12);
    gy.addColorStop(0, `rgba(${sv.valo},${0.34 * s})`); gy.addColorStop(0.35, `rgba(${sv.valo},${0.06 * s})`);
    gy.addColorStop(0.72, `rgba(${sv.varjo},${0.22 * s})`); gy.addColorStop(1, `rgba(${sv.varjo},${0.62 * s})`);
    c.fillStyle = gy; c.fillRect(x0 - 20, yH - 6, W + 40, yR - yH + 30);
    // sivusuunnassa: pehmeä tummuma kattopinnan reunoilla (katon sivut kääntyvät pois taivaasta)
    const gx = c.createLinearGradient(x0, 0, x1, 0);
    gx.addColorStop(0, `rgba(${sv.varjo},${0.3 * s})`); gx.addColorStop(0.16, `rgba(${sv.varjo},0)`); gx.addColorStop(0.84, `rgba(${sv.varjo},0)`); gx.addColorStop(1, `rgba(${sv.varjo},${0.3 * s})`);
    c.fillStyle = gx; c.fillRect(x0 - 20, yH - 6, W + 40, yR - yH + 30);
    c.restore();
  }
}

function ikkuna(c, x, yAla, I, T) {
  const { w, h } = IKKUNA, y0 = yAla - h, pala = clamp(I.pala || 0, 0, 1);
  const kehys = valaise(P.nurkka, T);
  // kajo seinällä (litteät portaat)
  if (pala > 0 && I.kajo) for (const [m, a] of [[1.6, 0.14]]) { c.globalAlpha = a * pala; c.fillStyle = P.kajo; c.beginPath(); c.roundRect(x - w * m / 2, y0 + h / 2 - h * m * 0.5, w * m, h * m, 18); c.fill(); }
  c.globalAlpha = 1;
  suorak(c, x - w / 2 - 7, y0 - 9, w + 14, h + 16, kehys);
  suorak(c, x - w / 2 - 11, yAla + 3, w + 22, 7, kehys);                       // ikkunalauta
  suorak(c, x - w / 2, y0, w, h, P.lasi);
  if (pala < 1) { c.globalAlpha = 1 - pala; polku(c, [[x - w / 2, y0 + h * 0.55], [x - w / 2 + w * 0.5, y0], [x - w / 2 + w * 0.72, y0], [x - w / 2, y0 + h * 0.82]], valaise(P.lasiH, T), 1 - pala); c.globalAlpha = 1; }
  if (pala > 0) {
    c.globalAlpha = pala; suorak(c, x - w / 2, y0, w, h, P.lampo); suorak(c, x - w / 2, y0, w, h * 0.55, P.lampoY);
    // verhot sivuilla
    polku(c, [[x - w / 2, y0], [x - w / 2 + w * 0.2, y0], [x - w / 2 + w * 0.1, y0 + h], [x - w / 2, y0 + h]], P.verhoL, pala);
    polku(c, [[x + w / 2, y0], [x + w / 2 - w * 0.2, y0], [x + w / 2 - w * 0.1, y0 + h], [x + w / 2, y0 + h]], P.verhoL, pala);
    c.globalAlpha = 1;
  }
  // lapsen siluetti (vain lapsen ikkuna): pää ja hartiat lasin alaosassa, käsi nousee
  if (I.lapsi && I.lapsi.nakyy > 0) {
    const u = I.lapsi.nakyy, kasi = I.lapsi.kasi || 0, cx = x - 10.5, base = yAla, nous = 1 - (1 - u) * (1 - u);
    c.save(); c.beginPath(); c.rect(x - w / 2, y0, w, h); c.clip();
    // P76: lapsi on tumma siluetti (Niko 16.12.: siluetti on oikea ratkaisu; aiempi 'oikea pieni hahmo' -tulkinta hylätty): tukka, kasvot, villapaita, käsi sormineen; huoneen valo tulee takaa ja sivulta (lämmin reunavalo)
    const hy = base - 47 * nous, SIL = '#1E1A24', iho = SIL, ihoV = SIL, tukka = SIL, paita = SIL, paitaV = SIL;   // P76 (Niko): siluetti kynttilän valoa vasten, ei kasvoja
    // hartiat ja villapaita
    c.fillStyle = paita; c.beginPath(); c.moveTo(cx - 18, base + 2); c.quadraticCurveTo(cx - 17, hy + 13, cx - 5, hy + 10); c.lineTo(cx + 5, hy + 10); c.quadraticCurveTo(cx + 17, hy + 13, cx + 18, base + 2); c.closePath(); c.fill();
    c.fillStyle = paitaV; c.beginPath(); c.moveTo(cx - 18, base + 2); c.quadraticCurveTo(cx - 17, hy + 13, cx - 5, hy + 10); c.lineTo(cx - 2, hy + 13); c.quadraticCurveTo(cx - 11, hy + 17, cx - 11, base + 2); c.closePath(); c.fill();
    // P76 poistettu (siluetti): c.strokeStyle = '#E9D9B4'; c.lineWidth = 1.6; c.beginPath();
    // kaula ja pää (kasvot katsojaan päin, hieman oikealle = häntä kohti)
    c.fillStyle = ihoV; c.fillRect(cx - 3, hy + 6, 6, 6);
    c.fillStyle = iho; c.beginPath(); c.moveTo(cx - 8, hy - 3); c.bezierCurveTo(cx - 8.5, hy + 5, cx - 4.5, hy + 10, cx + 0.5, hy + 10); c.bezierCurveTo(cx + 5.5, hy + 10, cx + 8.5, hy + 5, cx + 8, hy - 3); c.bezierCurveTo(cx + 8, hy - 10, cx - 8, hy - 10, cx - 8, hy - 3); c.closePath(); c.fill();
    c.fillStyle = ihoV; c.beginPath(); c.moveTo(cx - 8, hy - 3); c.bezierCurveTo(cx - 8.5, hy + 5, cx - 4.5, hy + 10, cx + 0.5, hy + 10); c.bezierCurveTo(cx - 3.5, hy + 7, cx - 5.5, hy + 2, cx - 5.5, hy - 3); c.closePath(); c.fill();   // varjopuoli
    c.fillStyle = tukka; c.beginPath(); c.moveTo(cx - 8.6, hy - 1); c.bezierCurveTo(cx - 10.5, hy - 13, cx + 10.5, hy - 13, cx + 8.6, hy - 1); c.bezierCurveTo(cx + 6.5, hy - 5.5, cx + 2, hy - 6.5, cx - 1, hy - 5); c.bezierCurveTo(cx - 4, hy - 6.5, cx - 7, hy - 4.5, cx - 8.6, hy - 1); c.closePath(); c.fill();   // otsatukka
    // P76 poistettu (siluetti): c.fillStyle = '#2A211C'; c.beginPath(); c.ellipse(cx - 2.4, 
    // P76 poistettu (siluetti): c.strokeStyle = '#8A5644'; c.lineWidth = 0.9; c.lineCap = 'r
    // P76 poistettu (siluetti): c.strokeStyle = '#4A3326'; c.lineWidth = 0.8; c.beginPath();
    c.strokeStyle = 'rgba(255,214,150,0.8)'; c.lineWidth = 1.1; c.beginPath(); c.moveTo(cx + 8, hy - 4); c.bezierCurveTo(cx + 8.6, hy + 4, cx + 6, hy + 8.5, cx + 2.5, hy + 9.8); c.stroke();   // huoneen lämmin reunavalo poskella
    if (kasi > 0) {   // käsivarsi nousee olalta (hiha), kämmen auki katsojaan päin: neljä sormea ja peukalo
      const a = lerp(2.7, 1.85, kasi), ox = cx + 13, oy = hy + 15, ux = Math.sin(a), uy = -Math.cos(a), ex = ox + 17 * ux, ey = oy + 17 * uy, nx = -uy, ny = ux;   // a = kulma pystystä: sivulta ylös
      c.fillStyle = paita; c.beginPath(); c.moveTo(ox - nx * 4.2, oy - ny * 4.2); c.lineTo(ex - nx * 3, ey - ny * 3); c.lineTo(ex + nx * 3, ey + ny * 3); c.lineTo(ox + nx * 4.2, oy + ny * 4.2); c.closePath(); c.fill();
      c.fillStyle = SIL; c.beginPath(); c.moveTo(ex - nx * 3.3, ey - ny * 3.3); c.lineTo(ex - nx * 3.3 + ux * 2, ey - ny * 3.3 + uy * 2); c.lineTo(ex + nx * 3.3 + ux * 2, ey + ny * 3.3 + uy * 2); c.lineTo(ex + nx * 3.3, ey + ny * 3.3); c.closePath(); c.fill();   // resori
      const kx = ex + ux * 5.5, ky = ey + uy * 5.5;                                                                                   // kämmenen keskipiste
      c.fillStyle = iho; c.beginPath(); c.ellipse(kx, ky, 3.6, 4.1, Math.atan2(uy, ux) + Math.PI / 2, 0, 6.2832); c.fill();
      c.strokeStyle = iho; c.lineCap = 'round'; c.lineWidth = 1.7;
      for (let f = 0; f < 4; f++) { const o = (f - 1.5) * 1.75, fl = 5.2 - 0.9 * Math.abs(f - 1.3), sp = (f - 1.5) * 0.12; c.beginPath(); c.moveTo(kx + ux * 3 + nx * o, ky + uy * 3 + ny * o); c.lineTo(kx + ux * (3 + fl) + nx * (o + sp), ky + uy * (3 + fl) + ny * (o + sp)); c.stroke(); }
      c.lineWidth = 1.9; c.beginPath(); c.moveTo(kx - nx * 3 - ux * 0.5, ky - ny * 3 - uy * 0.5); c.lineTo(kx - nx * 6 + ux * 1.6, ky - ny * 6 + uy * 1.6); c.stroke();   // peukalo (pään puolella)
    }
    c.restore();
  }
  // puitteet (T-ikkuna)
  suorak(c, x - 2.5, y0, 5, h, kehys); suorak(c, x - w / 2, y0 + h * 0.36, w, 4.5, kehys);
  if (I.lumilauta) {   // pimeän talon ikkuna: lumi ikkunalaudalla (paksu, koskematon penkka, nousee lasin alareunaan) ja kehyksen päällä
    const lv = valaise(P.lumi, T), lvV = valaise(P.lumiV, T), lvH = valaise(P.lumiValo, T), xa = x - w / 2 - 11, xb = x + w / 2 + 11, yt = yAla + 4;
    c.fillStyle = lv; c.beginPath(); c.moveTo(xa - 2, yt); c.bezierCurveTo(xa + 2, yt - 14, x - w * 0.3, yt - 22, x - w * 0.1, yt - 20); c.bezierCurveTo(x + w * 0.15, yt - 24, xb - 8, yt - 16, xb + 2, yt); c.closePath(); c.fill();
    c.fillStyle = lvV; c.beginPath(); c.moveTo(xa - 2, yt); c.bezierCurveTo(xa + 4, yt - 6, x, yt - 9, xb - 2, yt - 4); c.lineTo(xb + 2, yt); c.closePath(); c.fill();
    c.fillStyle = lvH; c.beginPath(); c.ellipse(x - w * 0.1, yt - 19, w * 0.22, 2.4, 0, 0, 6.2832); c.fill();
    c.fillStyle = lv; c.beginPath(); c.roundRect(x - w / 2 - 7, y0 - 14, w + 14, 6, 3); c.fill();   // lunta kehyksen päällä
  }
  // kynttilät ikkunalaudalla: kaksi, liekit (lepatus = liekki, painuma = isku)
  if (pala > 0 && (T.kynttilat ?? 1)) {   // T.kynttilat = 0: vain lämmin valo ja verhot
    for (const [i, dx] of [[0, -0.27], [1, 0.27]]) {
      const syt = clamp(pala * 2 - i * 0.6, 0, 1);
      if (syt <= 0) continue;
      const kx = x + dx * w, ky = yAla - 2, kh = 26, kw = 6;
      suorak(c, kx - 9, ky - 4, 18, 5, '#E9D9B8');
      suorak(c, kx - kw / 2, ky - kh, kw, kh, P.kynttila);
      const lep = Math.sin((I.liekki || 0) * (5.3 + i * 1.7) + i * 2) * 0.12 + Math.sin((I.liekki || 0) * 11.1 + i) * 0.06;
      const pain = I.painuma || 0, lh = 13 * syt * (1 + lep) * (1 - 0.45 * pain), kal = (lep * 0.6 + 0.9 * pain) * 6;
      const fy = ky - kh - 1;
      c.globalAlpha = 0.35 * syt; c.fillStyle = P.liekkiY; c.beginPath(); c.ellipse(kx + kal * 0.5, fy - lh * 0.5, 10, 12, 0, 0, 2 * Math.PI); c.fill(); c.globalAlpha = 1;
      c.fillStyle = P.liekki; c.beginPath(); c.moveTo(kx + kal, fy - lh * 1.5); c.quadraticCurveTo(kx + 5.5, fy - lh * 0.35, kx, fy + 1); c.quadraticCurveTo(kx - 5.5, fy - lh * 0.35, kx + kal, fy - lh * 1.5); c.fill();
      c.fillStyle = P.liekkiY; c.beginPath(); c.ellipse(kx + kal * 0.3, fy - lh * 0.35, 2.2, lh * 0.35, 0, 0, 2 * Math.PI); c.fill();
    }
  }
}

const KATTO_MAX = 0.4;   // katon näkyvä korkeus enintään tämä osuus seinästä (talot nähdään kadulta, ei ylhäältä)
// T.talot = { id: { laji } }: talon väri otoksesta käsin (muutkin TALOT-kentät saa korvata)
const talotiedot = (H, T) => (T.talot?.[H.id] ? { ...H, ...T.talot[H.id] } : H);

// räystään alla riippuva valosarja: johto kaarina, 13 pientä lamppua; k = kirkkaus
function valosarja(c, x0, x1, y, k) {
  const n = 4, lev = (x1 - x0 - 12) / n, pt = (i, u) => [x0 + 6 + lev * (i + u), y + 4 * 12 * u * (1 - u)];
  c.strokeStyle = '#12162C'; c.lineWidth = 1.4; c.beginPath();
  for (let i = 0; i < n; i++) for (let j = 0; j <= 12; j++) { const q = pt(i, j / 12); j || i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]); }
  c.stroke();
  for (let l = 0; l < 13; l++) {
    const u = (l / 12) * n, i = Math.min(n - 1, Math.floor(u)), [x, yy] = pt(i, u - i), ly = yy + 4;
    const g = c.createRadialGradient(x, ly, 0, x, ly, 12); g.addColorStop(0, `rgba(255,196,110,${0.6 * k})`); g.addColorStop(1, 'rgba(255,196,110,0)');
    c.fillStyle = g; c.fillRect(x - 12, ly - 12, 24, 24);
    c.fillStyle = sek('#5A4A38', '#FFE9B0', k); c.beginPath(); c.ellipse(x, ly, 2.6, 3.4, 0, 0, 6.2832); c.fill();
  }
}

function talo(c, H, T) {
  const yM = VR, yK = VR - KIVI, yR = yK - H.h, yH = yR - Math.min(H.r, KATTO_MAX * H.h), x0 = H.x - H.w / 2, x1 = H.x + H.w / 2;
  const TS = T, Tw = { ...T, punainen: (T.punainen || 0) * 0.3, vihrea: (T.vihrea || 0) * 0.3 }; T = Tw;   // pystypinnat: oma väri, vain vähän taivaan valoa
  const sein = valaise(P[H.laji], T), seinV = valaise(P[H.laji + 'V'], T);
  suorak(c, x0 - 4, yK, H.w + 8, KIVI, valaise(P.kivi, T));
  suorak(c, x0 - 4, yK, H.w + 8, 6, valaise(P.kiviV, T));
  suorak(c, x0, yR, H.w, H.h, sein);
  // vaakapanelointi: ohuet varjoviivat
  c.fillStyle = seinV; for (let y = yR + 14; y < yK; y += 13) c.fillRect(x0, y, H.w, 1.6);
  // räystään varjo seinällä
  suorak(c, x0, yR, H.w, 16, seinV);
  const sp = punaVoima(TS);
  if (sp > 0) {   // räystään varjo seinällä ja okkluusio juurella (liukuma), seinä yleisesti tummempi kuin katto
    const sv = valoSavy(TS), gw = c.createLinearGradient(0, yR, 0, yK);
    gw.addColorStop(0, `rgba(${sv.varjo},${0.62 * sp})`); gw.addColorStop(0.2, `rgba(${sv.varjo},${0.3 * sp})`); gw.addColorStop(0.6, `rgba(${sv.varjo},${0.12 * sp})`); gw.addColorStop(1, `rgba(${sv.varjo},${0.4 * sp})`);
    c.fillStyle = gw; c.fillRect(x0, yR, H.w, H.h);
  }
  // nurkkalaudat ja otsalauta
  const nk = valaise(P.nurkka, T);
  suorak(c, x0 - 3, yR, 11, H.h, nk); suorak(c, x1 - 8, yR, 11, H.h, nk);
  // katto (pitkä sivu kadulle): puolisuunnikas, räystäs yli
  T = TS;
  polku(c, [[x0 - 18, yR + 4], [x0 + 20, yH], [x1 - 20, yH], [x1 + 18, yR + 4]], valaise(P.katto, T));
  suorak(c, x0 - 18, yR, H.w + 36, 6, valaise(P.kattoV, T));
  kattoLumi(c, x0, x1, yH, yR, T, H.x * 0.01);
  // savupiippu ja savu
  if (!H.aitta) {
    const px = H.x + H.w * 0.18, py = yH + 8;
    suorak(c, px - 13, py - 42, 26, 50, valaise(P.kivi, T)); suorak(c, px - 16, py - 46, 32, 8, valaise(P.lumi, T));
    const s = T.savu || 0;
    if (H.kortin) {   // kortin talo on AINOA pimeä ja tyhjä: ei savua, piipun päällä paksu koskematon lumilakki
      c.fillStyle = valaise(P.lumi, T); c.beginPath(); c.moveTo(px - 19, py - 36); c.quadraticCurveTo(px - 14, py - 62, px, py - 58); c.quadraticCurveTo(px + 15, py - 62, px + 19, py - 36); c.closePath(); c.fill();
      c.fillStyle = valaise(P.lumiV, T); c.beginPath(); c.moveTo(px + 19, py - 36); c.quadraticCurveTo(px + 15, py - 58, px + 4, py - 58); c.quadraticCurveTo(px + 11, py - 46, px + 8, py - 36); c.closePath(); c.fill();
    }
    const vSavu = Math.max(punaVoima(TS), TS.verho && TS.verho.alfa > 0 ? TS.verho.alfa : 0);
    if (H.kortin) { /* ei savua */ } else if (vSavu > 0) {   // verho päällä: pehmeä, tuulen venyttämä huntu (radiaaligradientit, ei erillisiä kiekkoja), yläreuna värjäytyy verhon valosta
      const vs = valoSavy(TS), tuu = T.tuuli ?? 0.6, rc = rgb(valaise(P.savu, T));
      for (let i = 0; i < 14; i++) {
        const u = ((s * 0.22 + i / 14 + hash(H.x + i)) % 1);
        const sx = px + u * 100 * tuu + 6 * Math.sin(u * 6 + i), sy = py - 50 - u * 130, r = 12 + 34 * u;
        const a = 0.3 * Math.min(1, u * 6) * (1 - u) * (1 - u);
        c.save(); c.translate(sx, sy); c.scale(1 + 1.6 * tuu * u, 0.7);
        const g = c.createRadialGradient(0, 0, 0, 0, 0, r);
        g.addColorStop(0, `rgba(${rc[0]},${rc[1]},${rc[2]},${a})`); g.addColorStop(1, `rgba(${rc[0]},${rc[1]},${rc[2]},0)`);
        c.fillStyle = g; c.fillRect(-r, -r, 2 * r, 2 * r);
        const g2 = c.createRadialGradient(0, -r * 0.45, 0, 0, -r * 0.45, r * 0.8);   // verhon valo yläreunassa
        g2.addColorStop(0, `rgba(${vs.valo},${a * 0.9 * vSavu})`); g2.addColorStop(1, `rgba(${vs.valo},0)`);
        c.fillStyle = g2; c.fillRect(-r, -r * 1.3, 2 * r, 2 * r);
        c.restore();
      }
    } else for (let i = 0; i < 6; i++) {
      const u = ((s * 0.22 + i / 6 + hash(H.x + i)) % 1);
      const sx = px + u * 90 * (T.tuuli ?? 0.6) + 6 * Math.sin(u * 6 + i), sy = py - 50 - u * 150, r = 10 + 26 * u;
      c.globalAlpha = 0.35 * (1 - u); c.fillStyle = valaise(P.savu, T); c.beginPath(); c.ellipse(sx, sy, r, r * 0.7, 0, 0, 2 * Math.PI); c.fill();
    }
    c.globalAlpha = 1;
  } else {
    // aitta: pystylaudoitus ja leveä ovi
    c.fillStyle = seinV; for (let x = x0 + 16; x < x1 - 10; x += 22) c.fillRect(x, yR + 16, 2, H.h - 16);
    suorak(c, H.x - 40, yR + 40, 80, H.h - 40, valaise(P.ovi, T));
  }
  for (const [id, x] of H.ikkunat) ikkuna(c, x, yK - H.h * 0.32, { ...(T.ikkunat?.[id] || {}), liekki: T.liekki, painuma: T.painuma?.[id] || 0, lapsi: id === LAPSI ? T.lapsi : null, lumilauta: !!H.kortin }, Tw);
  if (H.ovi) ovi(c, H, Tw);
  const vs = TS.valosarja?.[H.id];
  if (vs != null) valosarja(c, x0, x1, yR + 21, clamp(vs, 0, 1));
}

function ovi(c, H, T) {
  const x = H.ovi, w = 64, h = 150, yK = VR - KIVI, y0 = yK - h;
  const auki = clamp(Math.max(T.ovet?.[H.id] ?? 0, H.id === 'T3' ? T.ovi ?? 0 : 0), 0, 1);
  suorak(c, x - w / 2 - 8, y0 - 10, w + 16, h + 10, valaise(P.nurkka, T));
  if (auki > 0) { suorak(c, x - w / 2, y0, w, h, P.lampo); suorak(c, x - w / 2, y0, w, h * 0.4, P.lampoY); }
  const heilu = auki > 0 ? T.oviHeilu?.[H.id] ?? 0 : 0;
  const lw = clamp(w * (1 - 0.82 * auki) + w * 0.5 * Math.sin(heilu), 6, w);   // oven lehti kääntyy sisään saranalta (vasen); T.oviHeilu (rad) heiluttaa auki olevaa lehteä
  const vino = auki > 0 ? clamp(T.oviVino?.[H.id] ?? 0, 0, 1) : 0;   // T.oviVino: murrettu ovi (yläsarana irti, lehti vinossa, säleet lukon puolella)
  if (vino > 0) vinoOvi(c, x, y0, w, h, lerp(lw, Math.max(lw, w * 0.44), vino), vino * clamp(8 + 12 * heilu, 6, 10) * Math.PI / 180, vino, T);
  else suorak(c, x - w / 2, y0, lw, h, valaise(P.ovi, T));
  if (auki > 0 && !vino) suorak(c, x - w / 2 + lw - 3, y0, 3, h, valaise(P.oviV, T));
  if (lw > 20 && !vino) {
    c.strokeStyle = valaise(P.oviV, T); c.lineWidth = 3;
    c.strokeRect(x - w / 2 + lw * 0.14, y0 + 12, lw * 0.72, h * 0.36); c.strokeRect(x - w / 2 + lw * 0.14, y0 + h * 0.52, lw * 0.72, h * 0.4);
  }
  if (H.kortin && T.luukku !== false && auki <= 0) {   // postiluukku messinkiä: oven keskellä, vyötärön korkeudella, oikeassa koossa (18 x 5 px: 25 x 6,5 cm), sama esine joka kuvakoossa
    const lx = POSTILUUKKU.x + 4, ly = POSTILUUKKU.y - 2, LW = LUUKKU_MITAT.w, LHt = LUUKKU_MITAT.h;
    const lg = c.createLinearGradient(lx - LW / 2, ly - LHt / 2, lx + LW / 2, ly + LHt / 2);
    lg.addColorStop(0, '#D9BC72'); lg.addColorStop(0.5, '#BFA05A'); lg.addColorStop(1, '#8F7440');
    c.fillStyle = lg; c.fillRect(lx - LW / 2, ly - LHt / 2, LW, LHt);
    const lapa = clamp(T.luukku || 0, 0, 1), aw = LW * 0.76, ah = LHt * 0.52;
    suorak(c, lx - aw / 2, ly - ah / 2, aw, ah, '#10142A');
    suorak(c, lx - aw / 2, ly - ah / 2, aw, ah * (1 - 0.86 * lapa), '#C5A760');
    suorak(c, lx - aw / 2, ly - ah / 2, aw, 0.7, '#7A6334');
  }
  if (!auki) { c.fillStyle = P.messinki; c.beginPath(); c.arc(x + w / 2 - 10, y0 + h * 0.52, 3.5, 0, 6.3); c.fill(); }
}

// murrettu ovi: lehti kallistuu kulman a verran alakulma kynnyksellä, ylempi sarana repeytynyt, lukon puolen karmi säleinä
function vinoOvi(c, x, y0, w, h, lw, a, k, T) {
  const x0 = x - w / 2, yK = y0 + h, hh = h - 10;
  c.save(); c.translate(x0 + 1, yK - lw * Math.sin(a)); c.rotate(a);
  suorak(c, 0, -hh, lw, hh, valaise(P.ovi, T));
  suorak(c, lw - 4, -hh, 4, hh, valaise(P.oviV, T));
  c.strokeStyle = valaise(P.oviV, T); c.lineWidth = 3;
  c.strokeRect(lw * 0.16, -hh + 12, lw * 0.62, hh * 0.36); c.strokeRect(lw * 0.16, -hh * 0.48, lw * 0.62, hh * 0.4);
  c.fillStyle = P.messinki; c.beginPath(); c.arc(lw - 9, -hh * 0.47, 3, 0, 6.3); c.fill();
  suorak(c, 0, -hh + 16, 7, 9, '#1A1E30'); suorak(c, 0, -30, 6, 10, '#1A1E30');   // lehden saranalevyt
  c.restore();
  c.globalAlpha = k;
  suorak(c, x0 - 6, y0 + 4, 6, 9, '#1A1E30'); suorak(c, x0 - 1, y0 + 6, 4, 3, '#1A1E30');   // irti repeytynyt yläsarana karmissa
  const xr = x0 + w, ly = y0 + h * 0.52;
  polku(c, [[xr, ly - 24], [xr + 4, ly - 13], [xr + 2, ly - 8], [xr + 6, ly + 3], [xr + 2, ly + 7], [xr + 4, ly + 17], [xr, ly + 25], [xr - 1, ly + 6]], '#5C4330', k);   // lohjennut kohta karmissa
  // säleet: ohuita, eripituisia, syyn suuntaisesti repeytyneitä (tyvi karmissa, kärki irti)
  for (const [bx, by, tx, ty, lev] of [[3, -12, -9, -27, 2.6], [1, -4, -5, -13, 1.6], [2, 6, -14, 1, 2.2], [3, 9, -3, 26, 2.8], [5, -16, 9, -30, 1.8], [4, 17, 10, 27, 1.4]])
    polku(c, [[xr + bx - lev / 2, ly + by], [xr + tx, ly + ty], [xr + bx + lev / 2, ly + by + 1.5]], '#E3C28C', k);
  for (const [dx, dy, pit, kulma] of [[-19, -2, 12, -0.2], [-9, -1, 6, 0.5], [-33, -3, 5, -0.6]]) { const px = xr + dx, py = yK + dy; polku(c, [[px, py - 0.8], [px + pit * Math.cos(kulma), py + pit * Math.sin(kulma) * 0.4], [px + 0.5, py + 1.2]], '#D9B47C', k); }   // säleet kynnyksellä
  c.globalAlpha = 1;
}

// portaat oven edessä (syvyys 0.97): kolme askelmaa. tila 'pimea' = kortin talo: paksu, koskematon lumi portailla ja oven edessä, ei jälkiä;
// tila 'lapio' = asuttu talo: lapioidut portaat (paljas kivi, vain ohut lumireuna) ja portailta kadulle johtava lapioitu polku jalanjälkineen
function portaat(c, x, T, tila, K) {
  const pimea = tila === 'pimea';
  for (let i = 0; i < 3; i++) {
    const w = 96 + 22 * i, yt = VR - KIVI + 10 * i + 2, h = 11;
    suorak(c, x - w / 2, yt, w, h + (i === 2 ? 6 : 0), valaise(P.kiviV, T));
    if (pimea) {   // paksu pyöreä lumipatja askelman päällä ja etureunan yli
      c.fillStyle = valaise(P.lumi, T); c.beginPath(); c.roundRect(x - w / 2 - 5, yt - 5, w + 10, 13, 6); c.fill();
      c.fillStyle = valaise(P.lumiV, T); c.beginPath(); c.roundRect(x - w / 2 - 3, yt + 2, w + 6, 6, 3); c.fill();
      c.fillStyle = valaise(P.lumiValo, T); c.beginPath(); c.roundRect(x - w / 2 + 6, yt - 5, w - 12, 3, 1.5); c.fill();
    } else {
      suorak(c, x - w / 2, yt - 1, w, 3, valaise(P.lumi, T));
    }
  }
  if (pimea) {   // lumipenkat portaiden sivuilla ja kinos oven juurella (koskematon)
    const lv = valaise(P.lumi, T), lvV = valaise(P.lumiV, T);
    for (const sx of [-1, 1]) {
      c.fillStyle = lv; c.beginPath(); c.moveTo(x + sx * 40, VR - KIVI + 2); c.bezierCurveTo(x + sx * 46, VR - KIVI - 14, x + sx * 66, VR - KIVI - 8, x + sx * 84, VR - KIVI + 24); c.lineTo(x + sx * 84, VR - KIVI + 34); c.lineTo(x + sx * 40, VR - KIVI + 34); c.closePath(); c.fill();
    }
    c.fillStyle = valaise(P.lumiValo, T); c.beginPath(); c.moveTo(x - 34, VR - KIVI + 2); c.bezierCurveTo(x - 28, VR - KIVI - 10, x + 28, VR - KIVI - 10, x + 34, VR - KIVI + 2); c.closePath(); c.fill();
    c.fillStyle = lvV; c.beginPath(); c.moveTo(x + 34, VR - KIVI + 2); c.bezierCurveTo(x + 30, VR - KIVI - 7, x + 18, VR - KIVI - 9, x + 10, VR - KIVI - 8); c.lineTo(x + 20, VR - KIVI + 2); c.closePath(); c.fill();
    return;
  }
  // lapioitu polku: portaiden juuresta katua kohti (kaksi lumipenkkaa reunoilla, keskellä paljas tamppautunut pinta)
  const y0 = VR - KIVI + 36, y1 = VR - KIVI + 111;
  c.fillStyle = valaise(P.lumiV, T); c.beginPath(); c.moveTo(x - 38, y0); c.lineTo(x + 38, y0); c.lineTo(x + 60, y1); c.lineTo(x - 60, y1); c.closePath(); c.fill();
  c.strokeStyle = valaise(P.lumiValo, T); c.lineWidth = 3; c.beginPath(); c.moveTo(x - 38, y0); c.lineTo(x - 60, y1); c.moveTo(x + 38, y0); c.lineTo(x + 60, y1); c.stroke();
  const l = (K && K.valo ? K.valo.kohti : [-0.85, -0.35]);
  if (T.polkujaljet ?? 1) [[x - 7, y0 + 28, 1.62], [x + 7, y0 + 46, 1.52], [x - 8, y0 + 64, 1.62]].forEach(([px, py, rot]) => jalki(c, T, px, py, rot, l, 1, 0));
}

// avoimesta ovesta lankeava lämmin valokiila portaille ja kadun lumelle
function oviKiila(c, x, k) {
  const y0 = VR - KIVI, y1 = y0 + 118;
  c.save(); c.filter = 'blur(7px)';   // pehmeät reunat
  for (const [a, b, al] of [[30, 92, 0.34], [24, 66, 0.3]]) {
    const g = c.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, `rgba(255,206,122,${(al + 0.16) * k})`); g.addColorStop(0.5, `rgba(255,196,104,${al * k})`); g.addColorStop(1, 'rgba(255,190,100,0)');
    c.fillStyle = g; c.beginPath(); c.moveTo(x - a, y0); c.lineTo(x + a, y0); c.lineTo(x + b, y1); c.lineTo(x - b, y1); c.closePath(); c.fill();
  }
  c.restore();
}

// lippu: (u, v) -> taipunut paikka; tuuli 0 = riippuu, 1 = suorana; vaihe = aallon kulku; isku = paukahdus suoraksi
function lippu(c, T) {
  const L = T.lippu || { tuuli: 0.3, vaihe: 0, isku: 0 }, { x, yHuippu: y, pituus, korkeus } = LIPPU;
  suorak(c, x - 3.5, y - 10, 7, VR - y + 10, valaise(P.tanko, T));
  c.fillStyle = valaise(P.tanko, T); c.beginPath(); c.arc(x, y - 12, 6, 0, 6.3); c.fill();
  const tuuli = clamp(L.tuuli + 0.7 * L.isku, 0, 1), kulma = lerp(1.25, 0.08, tuuli);   // radiaania pystystä alaspäin -> vaaka
  const amp = lerp(4, 14, tuuli) * (1 - 0.6 * L.isku);
  const pt = (u, v) => {
    const ax = Math.sin(Math.PI / 2 - kulma + 0.0001), ay = Math.cos(Math.PI / 2 - kulma);   // pituussuunta
    const aal = amp * u * Math.sin(u * 7 - L.vaihe * 6.0);
    const bx = -ay, by = ax;                                                              // poikkisuunta
    return [x + 3 + ax * u * pituus + bx * (v * korkeus) * 0 + (-by) * 0 + aal * -ay, y + ay * u * pituus + v * korkeus + aal * ax + u * u * lerp(30, 6, tuuli)];
  };
  const alue = (u0, u1, v0, v1, vari) => {
    const pts = [];
    for (let i = 0; i <= 10; i++) pts.push(pt(lerp(u0, u1, i / 10), v0));
    for (let i = 10; i >= 0; i--) pts.push(pt(lerp(u0, u1, i / 10), v1));
    polku(c, pts, vari);
  };
  alue(0, 1, 0, 1, valaise(P.lippuValk, T));
  for (let j = 0; j < 4; j++) alue(j / 4, j / 4 + 0.12, 0, 1, valaise(P.lippuValkV, T));                // laskosten varjot
  alue(5 / 18, 8 / 18, 0, 1, valaise(P.lippuSin, T));
  alue(0, 1, 4 / 11, 7 / 11, valaise(P.lippuSin, T));
}

// sähkölangat tolpasta tolppaan; amp/vaihe = värähdys
function langat(c, T) {
  const L = T.langat || [];
  const tol = [[-260, 1.0], [2180, 1.0]];
  for (const [x] of tol) { suorak(c, x - 7, 150, 14, VR - 150, P.tolppa); suorak(c, x - 40, 170, 80, 8, P.tolppa); }
  for (let j = 0; j < 2; j++) {
    const a = L[j] || { amp: 0, vaihe: 0 }, xa = -260 + (j ? 30 : -30), xb = 2180 + (j ? 30 : -30), ya = 174, roikko = 120 + 25 * j;
    c.strokeStyle = P.lanka; c.lineWidth = 2.2; c.beginPath();
    for (let i = 0; i <= 60; i++) { const u = i / 60, x = lerp(xa, xb, u); const y = ya + 4 * roikko * u * (1 - u) + a.amp * Math.sin(Math.PI * u * 3) * Math.sin(a.vaihe); i ? c.lineTo(x, y) : c.moveTo(x, y); }
    c.stroke();
  }
}

// revontuliverho taivastasolla: nauhat (pohjaviiva + säteet), laskokset, rintama (etu 0..1 horisontista ylös), väri r->g
const NAUHAT = [
  { y: 470, a: 60, f: 0.0042, ph: 0.3, L: 300, k: 0 },
  { y: 360, a: 80, f: 0.0031, ph: 1.9, L: 360, k: 1 },
  { y: 240, a: 70, f: 0.0037, ph: 3.1, L: 320, k: 2 },
  { y: 130, a: 55, f: 0.0026, ph: 4.4, L: 260, k: 3 },
];
export const LASKOKSET = NAUHAT.flatMap((N, i) => [0, 1, 2].map((j) => ({ nauha: i, x: 260 + 620 * j + 210 * i + 120 * hash(i * 3 + j) })));
function verho(c, T) {
  const V = T.verho; if (!V || V.alfa <= 0) return;
  const etuY = lerp(760, -260, clamp(V.etu, 0, 1));                    // rintaman y: horisontista taivaan yli
  const g = clamp(V.vihrea || 0, 0, 1), rajaY = lerp(-300, 900, g);   // vihreä valuu ylhäältä alas: rajaY:n yläpuolella vihreä
  const kork = V.korkeus ?? 1;
  c.save(); c.beginPath(); c.rect(-3000, etuY, 9000, 4000); c.clip();
  c.globalAlpha = clamp(V.alfa, 0, 1);
  for (let n = NAUHAT.length - 1; n >= 0; n--) {
    const N = NAUHAT[n];
    const lask = LASKOKSET.map((q, i) => ({ ...q, i })).filter((q) => q.nauha === n);
    const pohja = (x) => {
      let y = N.y + N.a * Math.sin(x * N.f + N.ph + V.vaihe * (0.6 + 0.2 * n)) + 18 * Math.sin(x * N.f * 3.1 + V.vaihe * 1.3 + n);
      for (const q of lask) { const p = V.laskos?.[q.i] || 0; y += p * 90 * Math.exp(-(((x - q.x) / 70) ** 2)); }
      return y * kork + (1 - kork) * 700;
    };
    const L = N.L * kork;
    const vari = (base) => (g <= 0 ? base : sek(base, { [P.punainen]: P.vihrea, [P.punaV]: P.vihreaV, [P.punaT]: P.vihreaT, [P.punaK]: P.vihreaV }[base], 1));
    const kerros = (y0f, y1f, vr, alfa, vihreana) => {
      const pts = [], st = 16;
      for (let x = -400; x <= 2320; x += st) pts.push([x, pohja(x) - L * y0f * (0.75 + 0.5 * hash(Math.floor(x / 48) + n * 17))]);
      for (let x = 2320; x >= -400; x -= st) pts.push([x, pohja(x) - L * y1f * (0.7 + 0.6 * hash(Math.floor(x / 32) + n * 31))]);
      c.globalAlpha = alfa * V.alfa; polku(c, pts, vihreana ? vari(vr) : vr, alfa * V.alfa);
    };
    // kaksi väripassia: punainen kaikkialla rajaY:n alapuolella, vihreä yläpuolella
    for (const vihreana of [false, true]) {
      if (vihreana && g <= 0) continue;
      c.save(); c.beginPath(); vihreana ? c.rect(-3000, -3000, 9000, rajaY + 3000) : c.rect(-3000, rajaY, 9000, 9000); c.clip();
      kerros(1.0, 0.0, P.punaT, 0.55, vihreana);
      kerros(0.55, 0.0, P.punainen, 0.85, vihreana);
      kerros(0.14, -0.02, P.punaV, 0.95, vihreana);
      // säteet: kapeat pystyjuovat alareunasta ylös
      c.globalAlpha = 0.4 * V.alfa; c.fillStyle = vihreana ? P.vihreaV : P.punaK;
      for (let i = 0; i < 34; i++) {   // säteet: kapeat kiilat alareunasta ylös
        const x = -300 + i * 72 + 30 * hash(i + n * 7), l = L * (0.45 + 0.55 * hash(i * 3.3 + n)), y = pohja(x), lw = 4 + 5 * hash(i * 1.7 + n);
        c.beginPath(); c.moveTo(x - lw, y + 2); c.lineTo(x + lw, y + 2); c.lineTo(x + 0.5, y - l); c.closePath(); c.fill();
      }
      // laskosten kirkkaat taitteet
      for (const q of lask) {
        const p = V.laskos?.[q.i] || 0, y = pohja(q.x);
        c.globalAlpha = (0.55 + 0.45 * p) * V.alfa;
        polku(c, [[q.x - 10, y + 4], [q.x + 12, y + 4], [q.x + 6, y - L * (0.8 + 0.3 * p)], [q.x - 4, y - L * (0.8 + 0.3 * p)]], vihreana ? P.vihreaV : P.punaK, (0.55 + 0.45 * p) * V.alfa);
      }
      c.restore();
    }
  }
  c.globalAlpha = 1;
  c.restore();
  // repeävä rintama: kirkas rosoinen reuna (vain rintaman liikkuessa)
  if (V.etu > 0 && V.etu < 1) {
    const pts = [];
    for (let x = -400; x <= 2320; x += 40) pts.push([x, etuY + 10 * hash(x * 0.37)]);
    for (let x = 2320; x >= -400; x -= 40) pts.push([x, etuY + 26 + 30 * hash(x * 0.91)]);
    polku(c, pts, P.punaV, 0.9 * (1 - V.etu));
  }
}

// Revontulet: 4 kaarevaa S-nauhaa eri korkeuksilla ja syvyyksillä (indeksi 0 = etumainen/suurin, 3 = takimmainen/pienin ja himmein; sama indeksi kuin LASKOKSET.nauha).
// Nauha = alareunan käyrä (S-muoto: perusaalto + toinen harmoninen) + pystysäteet, jotka kallistuvat käyrän normaalin suuntaan; alareuna kirkkain, yläreuna häipyy; pää- ja hännänpäät ohenevat.
// Käyttö: T.verho.uusi = true. Parametrit: etu, alfa, vaihe (aallon vaihe, jouset_arco-voimasta), jouset (0..1 aallon laajuus, S.pehmea jouset_arco), laskos[] (iskut: nauha kirkastuu), vihrea, korkeus.
const VERHOT = [   // taivas näkyy vain y < ~230 (talot ja rinne peittävät loput): nauhat ovat siinä kaistassa, alareunat 235 .. 70
  { y: 238, a: 50, lam: 1050, ph: 3.1, vs: 0.7, L: 125, xa: -350, xb: 2350, d: 1.0, s: 1.0 },
  { y: 178, a: 44, lam: 950, ph: 0.9, vs: 1.0, L: 105, xa: 60, xb: 1900, d: 0.82, s: 0.85 },
  { y: 122, a: 32, lam: 850, ph: 4.0, vs: 0.8, L: 82, xa: -350, xb: 1500, d: 0.66, s: 0.7 },
  { y: 72, a: 20, lam: 760, ph: 2.1, vs: 0.55, L: 62, xa: 600, xb: 2350, d: 0.5, s: 0.55 },
];
const vn = (x) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return lerp(hash(i), hash(i + 1), u); };
function verhot(c, T) {
  const V = T.verho; if (!V || V.alfa <= 0) return;
  const etuY = lerp(760, -260, clamp(V.etu, 0, 1));
  const g = clamp(V.vihrea || 0, 0, 1), rajaY = lerp(-300, 900, g);
  const kork = V.korkeus ?? 1, jo = V.jouset ?? 0.5, ve = V.vaihe;
  // punainen -> vihreä: pehmeä rajavyöhyke (S px) jaettuna kaistoihin, joissa punaisen ja vihreän paino vaihtuu
  const S = 110, KA = 5, kaistat = [];
  if (g <= 0) kaistat.push({ y0: -3000, y1: 6000, pu: 1, vi: 0 });
  else {
    kaistat.push({ y0: -3000, y1: rajaY - S, pu: 0, vi: 1 }, { y0: rajaY + S, y1: 6000, pu: 1, vi: 0 });
    for (let k = 0; k < KA; k++) { const u = (k + 0.5) / KA; kaistat.push({ y0: rajaY - S + (2 * S * k) / KA, y1: rajaY - S + (2 * S * (k + 1)) / KA + 0.5, pu: u, vi: 1 - u }); }
  }
  const rg = (h, a) => { const q = rgb(h); return `rgba(${q[0]},${q[1]},${q[2]},${a})`; };
  c.save(); c.beginPath(); c.rect(-3000, etuY, 9000, 4000); c.clip();
  for (let n = VERHOT.length - 1; n >= 0; n--) {
    const N = VERHOT[n], L = N.L * kork, amp = N.a * N.s * (0.75 + 0.5 * jo);
    const lask = LASKOKSET.map((q, i) => ({ ...q, i })).filter((q) => q.nauha === n).map((q, j) => ({ ...q, p: V.laskos?.[q.i] || 0, x: lerp(N.xa, N.xb, (j + 0.5) / 3) }));
    const boost = Math.max(0, ...lask.map((q) => q.p));   // isku: koko nauha kirkastuu (pehmeä pulssi), taustan himmeämmät nauhat enemmän
    const kirk = 1 + boost * (0.9 + 0.5 * (1 - N.d));
    const pohja = (x) => {
      const ph = N.ph + ve * N.vs * 0.5;
      let y = N.y + amp * Math.sin((2 * Math.PI * x) / N.lam + ph) + 0.4 * amp * Math.sin((2 * Math.PI * x) / (N.lam * 0.43) + 1.6 * ph + n);
      for (const q of lask) y -= q.p * 55 * N.s * Math.exp(-(((x - q.x) / 160) ** 2));
      return y * kork + (1 - kork) * 700;
    };
    const ramp = (N.xb - N.xa) * 0.3;
    const env = (x) => smooth(N.xa, N.xa + ramp, x) * (1 - smooth(N.xb - ramp, N.xb, x));
    const sade = (x, w, len, a, gr) => {
      const y = pohja(x), m = (pohja(x + 5) - pohja(x - 5)) / 10;
      c.save(); c.translate(x, y); c.rotate(0.9 * Math.atan(m)); c.scale(1, len); c.globalAlpha = clamp(a, 0, 1) * V.alfa; c.fillStyle = gr; c.fillRect(-w / 2, -1, w, 1.04); c.restore();
    };
    for (const kn of kaistat) {
      c.save(); c.beginPath(); c.rect(-3000, kn.y0, 9000, kn.y1 - kn.y0); c.clip();
      for (const [vari, paino] of [[0, kn.pu], [1, kn.vi]]) {
        if (paino <= 0.001) continue;
        const R = vari === 0 ? { T: P.punaT, M: P.punainen, V: P.punaV, K: P.punaK } : { T: P.vihreaT, M: P.vihrea, V: P.vihreaV, K: P.vihreaV };
        const gb = c.createLinearGradient(0, -1, 0, 0.04);
        gb.addColorStop(0, rg(R.T, 0)); gb.addColorStop(0.3, rg(R.T, 0.3)); gb.addColorStop(0.65, rg(R.M, 0.6)); gb.addColorStop(0.92, rg(R.V, 0.8)); gb.addColorStop(0.985, rg(R.V, 0.9)); gb.addColorStop(1, rg(R.V, 0));
        const gs = c.createLinearGradient(0, -1, 0, 0.04);
        gs.addColorStop(0, rg(R.M, 0)); gs.addColorStop(0.5, rg(R.M, 0.14)); gs.addColorStop(0.88, rg(R.K, 0.4)); gs.addColorStop(0.985, rg(R.K, 0.55)); gs.addColorStop(1, rg(R.K, 0));
        for (let x = Math.max(-300, N.xa); x <= Math.min(2250, N.xb); x += 9) {   // runko: leveä pehmeä säde
          const e = env(x); if (e < 0.02) continue;
          const a = (0.35 + 0.65 * vn(x * 0.0085 + n * 7.3 - ve * 0.2)) * e * N.d * kirk * paino;
          sade(x, 30 * N.s, L * (0.4 + 0.75 * e) * (0.65 + 0.5 * vn(x * 0.0037 + n * 3.7 + ve * 0.15)), a, gb);
        }
        for (let x = Math.max(-300, N.xa); x <= Math.min(2250, N.xb); x += 8) {   // ohuet kirkkaat säteet
          const e = env(x); if (e < 0.05) continue;
          const k = vn(x * 0.06 + n * 5.1 + ve * 0.3), a = (k - 0.35) * 1.3 * e * N.d * kirk * paino;
          if (a <= 0.03) continue;
          sade(x, 5 * N.s, L * (0.4 + 0.55 * vn(x * 0.023 + n * 2.3 - ve * 0.25)) * (0.5 + 0.7 * e), a, gs);
        }
      }
      c.restore();
    }
  }
  c.restore();
  if (V.etu > 0 && V.etu < 1) {   // repeävä rintama: pehmeä kirkas vyöhyke (ei rosoreunaa)
    const a = 0.8 * (1 - V.etu), gg = c.createLinearGradient(0, etuY - 40, 0, etuY + 110);
    gg.addColorStop(0, rg(P.punaV, 0)); gg.addColorStop(0.3, rg(P.punaV, 0.7 * a)); gg.addColorStop(0.45, rg(P.punaK, a)); gg.addColorStop(1, rg(P.punaV, 0));
    c.save(); c.fillStyle = gg; c.fillRect(-3000, etuY - 40, 9000, 150); c.restore();
  }
}

// ---------------- hahmo (kortti.js:n hahmo + talvi + kahden valon jako kasvoilla + suun paikka hengitykselle) ----------------
let BUF = null, BUF2 = null;
const puskuri = (b, w, h) => { if (!b || b.width < w || b.height < h) b = new OffscreenCanvas(Math.max(w, b ? b.width : 0), Math.max(h, b ? b.height : 0)); return b; };
export function hahmo(c, o, K) {
  const { x, y, korkeus: h, suunta = 1 } = o, V = K.valo;
  const m = c.getTransform(), W = c.canvas.width, Hh = c.canvas.height, rs = Hh / 1080;
  const sc = Math.sqrt(Math.abs(m.a * m.d - m.b * m.c)), k1 = sc / rs;
  const fx = m.a * x + m.c * y + m.e, fy = m.b * x + m.d * y + m.f;
  const R = [m.a / sc * rs, m.b / sc * rs, m.c / sc * rs, m.d / sc * rs];
  const nt = (cc, ox, oy) => cc.setTransform(R[0], R[1], R[2], R[3], fx - ox, fy - oy);
  const ko = { x: 0, y: 0, korkeus: h * k1, asento: o.asento, suunta, tuuli: o.tuuli ?? 0, tuuliHelma: o.tuuliHelma, tuuliTukka: o.tuuliTukka, maa: false, talvi: 1, alhaalta: o.alhaalta || 0, korttiKuva: o.korttiKuva };
  const sx = V.heitto[0], sy = V.heitto[1];
  if (o.varjo !== false) {
    c.save(); c.globalCompositeOperation = 'multiply'; c.globalAlpha = o.varjoAlfa ?? 0.4;
    nt(c, 0, 0); c.transform(1, 0, -sx, -sy, 0, 0); piirraKeho(c, { ...ko, siluetti: V.varjo }); c.restore();
    // pehmeä kontaktitummennus (ei kovaa kiekkoa: sääntö 13b), sama kuin kortti.js piirraHahmo
    const ka = (o.kontakti ?? 1) * 0.34;
    if (ka > 0.005) {
      c.save(); c.globalCompositeOperation = 'multiply'; c.globalAlpha = ka;
      c.translate(x + sx * h * 0.03, y + h * 0.003); c.scale(1, 0.16);
      const kr = h * 0.12, kg = c.createRadialGradient(0, 0, 0, 0, 0, kr);
      kg.addColorStop(0, V.varjo); kg.addColorStop(0.45, V.varjo); kg.addColorStop(1, 'rgba(255,255,255,0)');
      c.fillStyle = kg; c.beginPath(); c.arc(0, 0, kr, 0, 2 * Math.PI); c.fill(); c.restore();
    }
  }
  const kul = [[x - 0.8 * h, y - 1.15 * h], [x + 0.8 * h, y - 1.15 * h], [x - 0.8 * h, y + 0.05 * h], [x + 0.8 * h, y + 0.05 * h]].map(([px, py]) => [m.a * px + m.c * py + m.e, m.b * px + m.d * py + m.f]);
  const bx = Math.max(0, Math.floor(Math.min(...kul.map((q) => q[0])))), by = Math.max(0, Math.floor(Math.min(...kul.map((q) => q[1]))));
  const ex = Math.min(W, Math.ceil(Math.max(...kul.map((q) => q[0])))), ey = Math.min(Hh, Math.ceil(Math.max(...kul.map((q) => q[1]))));
  if (ex <= bx || ey <= by) return null;
  const bw = ex - bx, bh = ey - by;
  BUF = puskuri(BUF, bw, bh); BUF2 = puskuri(BUF2, bw, bh);
  const b = BUF.getContext('2d'), r = BUF2.getContext('2d');
  b.setTransform(1, 0, 0, 1, 0, 0); b.clearRect(0, 0, bw + 2, bh + 2);
  nt(b, bx, by);
  const k = piirraKeho(b, ko);
  // suu laitepikseleinä (puskurissa) ja tason koordinaateissa
  const sk = k && k.suuKuva ? k.suuKuva : [0, -h * k1 * 0.9];
  const sD = [R[0] * sk[0] + R[2] * sk[1] + fx - bx, R[1] * sk[0] + R[3] * sk[1] + fy - by];
  const inv = m.inverse(), sL = inv.transformPoint({ x: sD[0] + bx, y: sD[1] + by });
  // valon sävy: kova jako pään läpi (jako 0..1 = siirtymän leveys), keskipiste suun takana
  b.setTransform(1, 0, 0, 1, 0, 0); b.globalCompositeOperation = 'source-atop';
  const L = o.savyKohti || V.kohti, Hp = h * sc / 7.5, cx = sD[0] + suunta * Hp * (o.jakoX ?? 0.2), cy = sD[1] + Hp * (o.jakoY ?? -0.35), Rr = Hp * 1.2, j = o.jako ?? 0.08;
  const g = b.createLinearGradient(cx - L[0] * Rr, cy - L[1] * Rr, cx + L[0] * Rr, cy + L[1] * Rr);
  g.addColorStop(0, o.savyVarjo || V.varjo); g.addColorStop(clamp(0.5 - j, 0, 1), o.savyVarjo || V.varjo); g.addColorStop(clamp(0.5 + j, 0, 1), o.savyValo || V.vari); g.addColorStop(1, o.savyValo || V.vari);
  b.globalAlpha = o.savy ?? V.savy; b.fillStyle = g; b.fillRect(0, 0, bw, bh); b.globalAlpha = 1;
  const rw = clamp(h * sc * 0.004, 1.0 * rs, 2.5 * rs), Lr = V.kohti;
  r.setTransform(1, 0, 0, 1, 0, 0); r.globalCompositeOperation = 'source-over'; r.clearRect(0, 0, bw + 2, bh + 2);
  r.drawImage(BUF, 0, 0); r.globalCompositeOperation = 'source-in'; r.fillStyle = o.reunaVari || V.vari; r.fillRect(0, 0, bw, bh);
  r.globalCompositeOperation = 'destination-out'; r.drawImage(BUF, -Lr[0] * rw, -Lr[1] * rw);
  b.globalCompositeOperation = 'source-atop'; b.globalAlpha = V.reuna; b.drawImage(BUF2, 0, 0); b.globalAlpha = 1; b.globalCompositeOperation = 'source-over';
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(BUF, 0, 0, bw, bh, bx, by, bw, bh); c.restore();
  return { suu: [sL.x, sL.y], k };
}

// huudon höyry (K19): pitkä voimakas puhallus suusta eteen-ylös: suun aukeamisesta (osan huippu - 0,3 s) tasanteen loppuun, jatkuva suihku pieniä pehmeitä puhalluksia,
// jokainen elää 1,2 s (leviää ja haihtuu). Ajat cueista: tasanne_ff_011 ja sen suurin huippu (S.ev.huiput), samat kuin k19.js:n V.tPk / V.tE.
let HUUTO = null, HUUTO_S = null;
function huuto(t) {
  const S = ATS; if (!S) return null;
  if (HUUTO_S !== S) {
    HUUTO_S = S; HUUTO = null;
    const ff = S.cue('tasanne_ff_011'), hk = (S.ev.huiput || []).filter((h) => h.t >= ff.alku && h.t <= ff.loppu && h.taso > 0.95);
    if (hk.length) { const tPk = hk.reduce((m, h) => (h.taso > m.taso ? h : m), hk[0]).t; HUUTO = { a: tPk - 0.3, tPk, E: ff.loppu }; }
  }
  return HUUTO;
}
const huutoEnv = (H, t) => smooth(H.a, H.tPk, t) * (1 - smooth(H.E - 0.9, H.E, t));
function huutoHoyry(c, suu, t, suunta, h, H) {
  const ELI = 1.2, VALI = 0.1, vari = '#FFF1F4', q = rgb(vari), ang = 0.3;       // ang: suihku nousee ~30 astetta (pää taakse)
  for (let j = Math.floor((t - ELI - H.a) / VALI); j <= Math.floor((t - H.a) / VALI); j++) {
    const te = H.a + j * VALI, age = t - te, u = age / ELI, env = huutoEnv(H, te + 0.3);
    if (j < 0 || u <= 0 || u >= 1 || env < 0.04) continue;
    const Hh = h / 7.5, e = 1 - (1 - u) ** 2, d = Hh * (0.03 + 1.05 * e), px = suu[0] + suunta * Math.cos(ang) * d, py = suu[1] - Math.sin(ang) * d - Hh * 0.12 * u * u;   // mitat pään korkeuden (Hh) osina
    const r = Hh * (0.05 + 0.3 * e), a = 0.75 * env * Math.min(1, u * 8) * (1 - u) ** 1.2;
    c.save(); c.translate(px, py); c.scale(1.35, 0.85);
    const g = c.createRadialGradient(0, 0, 0, 0, 0, r);
    g.addColorStop(0, `rgba(${q[0]},${q[1]},${q[2]},${a})`); g.addColorStop(0.55, `rgba(${q[0]},${q[1]},${q[2]},${a * 0.5})`); g.addColorStop(1, `rgba(${q[0]},${q[1]},${q[2]},0)`);
    c.fillStyle = g; c.fillRect(-r, -r, 2 * r, 2 * r); c.restore();
  }
}

// hengityksen höyry: tau = "hengitysaika" (pysähtyy hiljaisuuksissa); puhallus jakson välein suusta eteen ja ylös
export function hoyry(c, suu, tau, suunta, h, voima = 1, vari = P.hoyry, pehmea = false) {
  const JAKSO = 3.4, ELINAIKA = 2.6;
  if (PIENI_HOYRY && pehmea) return pieniHoyry(c, suu, tau, suunta, h, voima, vari);
  for (let n = Math.floor(tau / JAKSO) - 1; n <= Math.floor(tau / JAKSO); n++) {
    const u = (tau - n * JAKSO) / ELINAIKA;
    if (u <= 0 || u >= 1) continue;
    const e = 1 - (1 - u) ** 2, r = h * (0.02 + 0.07 * e);
    for (let i = 0; i < 3; i++) {
      const dx = suunta * h * (0.04 + 0.16 * e) + i * suunta * r * 0.6, dy = -h * 0.05 * e - i * r * 0.3;
      if (pehmea) {   // k19b: pehmeä pilvi (säteittäinen häivytys), ei kovareunaista soikiota
        const px = suu[0] + dx, py = suu[1] + dy, rr = r * 1.5 * (1 - i * 0.2), a = 0.5 * voima * (1 - u) * (1 - i * 0.25), gg = c.createRadialGradient(px, py, 0, px, py, rr);
        const rg = rgb(vari); gg.addColorStop(0, `rgba(${rg[0]},${rg[1]},${rg[2]},${a})`); gg.addColorStop(1, `rgba(${rg[0]},${rg[1]},${rg[2]},0)`);
        c.globalAlpha = 1; c.fillStyle = gg; c.beginPath(); c.arc(px, py, rr, 0, 2 * Math.PI); c.fill(); continue;
      }
      c.globalAlpha = 0.5 * voima * (1 - u) * (1 - i * 0.25); c.fillStyle = vari;
      c.beginPath(); c.ellipse(suu[0] + dx, suu[1] + dy, r * (1 - i * 0.2), r * 0.72 * (1 - i * 0.2), 0, 0, 2 * Math.PI); c.fill();
    }
  }
  c.globalAlpha = 1;
}

// pieni puuska (T.pieniHoyry): ketju pehmeitä pilviä suun kohdalta eteenpäin, kasvaa vähän ja haihtuu
let PIENI_HOYRY = 0;
function pieniHoyry(c, suu, tau, suunta, h, voima, vari) {
  const JAKSO = 3.4, ELI = 1.7, q = rgb(vari), rgba = (a) => `rgba(${q[0]},${q[1]},${q[2]},${clamp(a, 0, 1)})`;
  for (let n = Math.floor(tau / JAKSO) - 1; n <= Math.floor(tau / JAKSO); n++) {
    const u = (tau - n * JAKSO) / ELI;
    if (u <= 0 || u >= 1) continue;
    const e = 1 - (1 - u) ** 2, a = 0.42 * voima * (1 - u) ** 1.4 * Math.min(1, u * 7);
    for (let i = 0; i < 4; i++) {
      const f = i / 3, d = h * (0.004 + 0.085 * e * f), r = h * (0.008 + (0.01 + 0.018 * f) * e), px = suu[0] + suunta * d, py = suu[1] - h * 0.022 * e * f * f;
      const g = c.createRadialGradient(px, py, 0, px, py, r);
      g.addColorStop(0, rgba(a * (1 - 0.35 * f))); g.addColorStop(1, rgba(0));
      c.fillStyle = g; c.fillRect(px - r, py - r, 2 * r, 2 * r);
    }
  }
}

// jalanjäljet lumessa. polut: [{x0, x1}] = jäljet tasavälein (ASKEL), vuorotellen vasen/oikea kulkulinjan eri puolin;
// tai [{askeleet: [{x, puoli (0 lähijalka, 1 kaukojalka), u (0..1 painauman syvyys: jälki syntyy kun jalka osuu maahan)}], valo: (x) => ({kohti, w})}].
// Lisäksi [{polku: true, x0, x1, siemen?, kulkijoita?, koko?}] = monien kulkijoiden tallaama epäsäännöllinen polku (noin 1,2 m kaista). T.jalkaKoko = muiden jälkien koko (1 = vanha).
// Jälki = kengänpohjan muotoinen painauma (kantapää, kaari, päkiä, kärki kulkusuuntaan), perspektiivissä litistynyt:
// varjoseinämä valonlähteen puolella, vaalea seinämä ja reuna vastapuolella (valonlähde: kuu = K.valo.kohti, lyhty p.valo:lla).
export const ASKEL = HAHMO.korkeus * 0.29;
export const JALJET_D = HAHMO.D + 0.0003;      // jälkitaso: hahmon tason takana, ei samaa D:tä (K19/K20 kääräisevät hahmon tason)
const JALKA_L = 33, JALKA_W = 14, LITISTYS = 0.46;                          // pituus, leveys (maatason px), perspektiivin litistys (y)
const JALKA_TAKA = -2, JALKA_ETU = 13;                                      // vasen/oikea: y kävelylinjasta (yS(HAHMO.D)); takajalka ei saa nousta kivijalalle zoomatessakaan
// saappaan jälki: pohja (päkiä + kärki) ja sitä kapeampi kanta, välissä kapea holvi; u-koordinaatti kantapäästä (-0.5) kärkeen (+0.5)
const POHJA = [[-0.14, 0.34], [0.02, 0.4], [0.2, 0.52], [0.36, 0.47], [0.47, 0.3], [0.5, 0]];
const KANTA = [[-0.5, 0], [-0.48, 0.3], [-0.38, 0.41], [-0.24, 0.39], [-0.2, 0.3], [-0.2, 0]];
const peili = (q) => [...q, ...q.slice().reverse().map(([a, w]) => [a, -w])];
const JALKA_OSAT = [peili([[-0.15, 0], ...POHJA]), peili(KANTA)];
function jalki(c, T, x, y, rot, l, u, lampo, koko = 1) {
  const cr = Math.cos(rot), sr = Math.sin(rot), mid = (p, r) => [(p[0] + r[0]) / 2, (p[1] + r[1]) / 2];
  const muoto = (ox, oy, k = 1) => {   // pohja ja kanta pehmeinä suljettuina muotoina (siirros ox, oy, suurennus k)
    c.beginPath();
    for (const osa of JALKA_OSAT) {
      const q = osa.map(([a, w]) => { const A = a * JALKA_L * koko * k, B = w * JALKA_W * koko * k; return [x + ox + A * cr - B * sr, y + oy + (A * sr + B * cr) * LITISTYS]; }), n = q.length, m0 = mid(q[n - 1], q[0]);
      c.moveTo(m0[0], m0[1]);
      for (let i = 0; i < n; i++) { const m1 = mid(q[i], q[(i + 1) % n]); c.quadraticCurveTo(q[i][0], q[i][1], m1[0], m1[1]); }
      c.closePath();
    }
  };
  const V = (a) => valaise(lampo > 0 ? sek(a, '#FFD9A0', 0.5 * lampo) : a, T);
  const reunus = V(P.lumiValo), pinta = V(sek(P.lumiT, '#4C619A', 0.45)), syva = V(sek(P.lumiT, '#34477C', 0.75));
  const a0 = c.globalAlpha;
  c.globalAlpha = a0 * 0.95 * u; c.fillStyle = reunus; muoto(l[0] * 1.6 * koko, l[1] * 1.3 * koko); c.fill();      // ohut vaalea reunus valon puolella
  c.globalAlpha = a0 * 0.28 * u; c.fillStyle = pinta; muoto(0, 0, 1.14); c.fill();                    // pehmeä reuna
  c.globalAlpha = a0 * 0.9 * u; muoto(0, 0); c.fill();
  c.save(); c.clip();                                                                                 // syvin kohta valon puoleisen seinämän varjossa
  c.globalAlpha = a0 * 0.8 * u; c.fillStyle = syva; muoto(0, 0); c.fill();
  c.globalAlpha = a0 * u; c.fillStyle = pinta; muoto(-l[0] * 2.2 * koko, -l[1] * 1.8 * koko); c.fill();
  c.restore(); c.globalAlpha = a0;
}
function jaljet(c, polut, T, K) {
  const y0 = yS(HAHMO.D), kuu = (K && K.valo ? K.valo.kohti : [-0.85, -0.35]);
  const poly = [];
  const koko = T.jalkaKoko ?? 1;
  for (const p of polut || []) {
    if (p.polku) { poly.push(...tallattuPolku(p)); continue; }
    if (p.askeleet) { for (const a of p.askeleet) poly.push({ x: a.x, puoli: a.puoli, u: a.u ?? 1, valo: p.valo, s: p.suunta || 1 }); continue; }
    const a = Math.min(p.x0, p.x1), b = Math.max(p.x0, p.x1), s = p.suunta || (p.x1 >= p.x0 ? 1 : -1);
    for (let x = Math.ceil(a / ASKEL) * ASKEL; x <= b; x += ASKEL) poly.push({ x, puoli: Math.round(x / ASKEL) & 1, u: 1, s });
  }
  for (const a of poly) {
    const v = a.valo ? a.valo(a.x) : { kohti: kuu, w: 0 };
    // vuorotellen kulkulinjan eri puolilla (lähijalka alempana kuvassa), kärki kulkusuuntaan ja hieman ulospäin; portaiden (alareuna 839) ja kivijalan alapuolella
    const rot = (a.s < 0 ? Math.PI : 0) + (a.puoli ? -0.08 : 0.08) * a.s;
    if (a.dy !== undefined) { jalki(c, T, a.x, y0 + 10 + a.dy, a.rot, v.kohti, a.u, v.w, a.koko); continue; }
    jalki(c, T, a.x, y0 + 5.5 + ((a.puoli ? JALKA_TAKA : JALKA_ETU) - 5.5) * koko, rot, v.kohti, a.u, v.w, koko);
  }
}
function tallattuPolku(p) {
  const a = Math.min(p.x0, p.x1), b = Math.max(p.x0, p.x1), sie = p.siemen || 0, n = p.kulkijoita ?? 6, out = [];
  for (let w = 0; w < n; w++) {
    const H = (q) => hash(sie + w * 17.31 + q), taakse = H(1.7) < 0.5, kaista = ((w + H(2.9)) / n - 0.5) * 32, askel = 36 + 20 * H(3.3);
    for (let i = 0, x = a + H(4.1) * askel * 2; x <= b; i++) {
      const q = 10 + i * 5.77, dy = clamp(kaista + 8 * Math.sin(x * (0.008 + 0.008 * H(5.5)) + 6 * H(6.1)) + 5 * (H(q) - 0.5) + (i & 1 ? -3 : 3), -20, 20);
      if (H(q + 1.1) > 0.1) out.push({ x, dy, rot: (taakse ? Math.PI : 0) + (H(q + 2.2) - 0.5) * 0.55, u: 0.45 + 0.55 * H(q + 3.3), koko: p.koko ?? 0.6, puoli: i & 1, valo: p.valo });
      x += askel * (0.7 + 0.65 * H(q + 4.4));
    }
  }
  return out.sort((q, r) => q.dy - r.dy);
}

// räystäslumi (K19: katto-iskut): YKSI yhtenäinen lumilaatta irtoaa räystään lumireunasta (reunaan jää lovi), putoaa painovoimalla suoraan alas,
// hajoaa maahan osuessaan matalaksi pehmeäksi pöllähdykseksi (laskeutuu ~0,8 s) ja jättää pienen kasan seinän viereen.
// u = aika iskusta (s); x0..x1 = räystään kohta; yR = räystään y; yMaa = maa; laji = talon väriperhe (loven väri = seinän varjo). Ei palloja, ei leijuvia pisteitä.
function putoavaLumi(c, x0, x1, yR, u, n, T, yMaa, laji) {
  if (u < 0) return;
  const xs = lerp(x0 + 60, x1 - 60, 0.25 + 0.5 * hash(x0 * 0.37 + 1.7)), W = Math.min(74, (x1 - x0) * 0.24), Ht = 15, G = 1500, tR = 0.06;
  const y0 = yR + 4, yL = yMaa - Ht / 2 - 1;                                    // laatan keskipiste: reunalla / maahan osuessa
  const tM = tR + Math.sqrt(2 * (yL - y0) / G);                                  // osumahetki (s iskusta)
  const lumi = valaise(P.lumi, T), lumiV = valaise(P.lumiV, T), lumiH = valaise(P.lumiValo, T);
  // lovi räystään lumireunassa (jää kasvamaan loppuun asti)
  c.fillStyle = valaise(P[laji + 'V'] || P.harmaaV, T);
  c.beginPath(); c.moveTo(xs - W / 2 - 3, yR - 1); c.lineTo(xs + W / 2 + 3, yR - 1); c.lineTo(xs + W / 2 - 2, yR + 12); c.lineTo(xs + W / 4, yR + 20); c.lineTo(xs - W / 5, yR + 15); c.lineTo(xs - W / 2 + 3, yR + 21); c.closePath(); c.fill();
  c.fillStyle = valaise(P.lumiT, T); c.fillRect(xs - W / 2 - 3, yR - 1, W + 6, 2.5);
  if (u < tM) {   // laatta: lähtee levosta (v = 0), tasainen painovoima, vähän kallistuu ulospäin
    const v = Math.max(0, u - tR), y = y0 + 0.5 * G * v * v, rot = 0.12 * Math.min(1, v / (tM - tR)) ** 2;
    c.save(); c.translate(xs, y); c.rotate(rot);
    c.fillStyle = lumi; c.beginPath(); c.roundRect(-W / 2, -Ht / 2, W, Ht, 5); c.fill();
    c.fillStyle = lumiV; c.beginPath(); c.roundRect(-W / 2 + 2, Ht * 0.12, W - 2, Ht * 0.38, 4); c.fill();
    c.fillStyle = lumiH; c.beginPath(); c.roundRect(-W / 2 + 3, -Ht / 2 + 1.5, W * 0.7, 3.5, 2); c.fill();
    c.restore();
    return;
  }
  const e = clamp((u - tM) / 0.8, 0, 1), k = 1 - (1 - clamp((u - tM) / 0.15, 0, 1)) ** 2;
  // kasa seinän viereen (jää)
  const pw = W * 0.62 * (0.8 + 0.2 * k), ph = 11 * k;
  c.fillStyle = lumi; c.beginPath(); c.moveTo(xs - pw, yMaa); c.quadraticCurveTo(xs - pw * 0.5, yMaa - ph * 1.1, xs - pw * 0.1, yMaa - ph); c.quadraticCurveTo(xs + pw * 0.45, yMaa - ph * 1.25, xs + pw, yMaa); c.closePath(); c.fill();
  c.fillStyle = lumiV; c.beginPath(); c.moveTo(xs + pw * 0.2, yMaa - ph * 0.9); c.quadraticCurveTo(xs + pw * 0.55, yMaa - ph * 1.1, xs + pw, yMaa); c.lineTo(xs + pw * 0.3, yMaa); c.closePath(); c.fill();
  // pöllähdys: pehmeä matala lumipilvi, nousee nopeasti ja laskeutuu
  if (e < 1) {
    const rg = (a) => { const q = rgb(lumiH); return `rgba(${q[0]},${q[1]},${q[2]},${a})`; };
    for (let i = 0; i < 5; i++) {
      const sp = (i - 2) * 0.5 + 0.12 * (hash(i * 3.3 + x0) - 0.5), ee = 1 - (1 - e) ** 2;
      const cx = xs + sp * W * (0.5 + 1.1 * ee), cy = yMaa - 5 - 15 * Math.sin(Math.PI * Math.min(1, e * 1.15) ** 0.6) * (1 - 0.3 * Math.abs(sp)), r = 26 + 30 * ee, a = 0.85 * (1 - e) ** 1.3;
      c.save(); c.translate(cx, cy); c.scale(1.7, 0.62);
      const g = c.createRadialGradient(0, 0, 0, 0, 0, r); g.addColorStop(0, rg(a)); g.addColorStop(0.6, rg(a * 0.45)); g.addColorStop(1, rg(0));
      c.fillStyle = g; c.fillRect(-r, -r, 2 * r, 2 * r); c.restore();
    }
  }
}

// irtonainen räystäslumi (T.irtolumi): pieniä paakkuja ja pölyä, ei laattaa eikä lovea; paakut jäävät maahan (oven kohdalla kynnykselle)
function irtoLumi(c, x0, x1, yR, u, T, yMaa, ovi) {
  if (u < 0) return;
  const xs = lerp(x0 + 60, x1 - 60, 0.25 + 0.5 * hash(x0 * 0.37 + 1.7)), W = Math.min(74, (x1 - x0) * 0.24);
  const lumi = valaise(P.lumi, T), lumiV = valaise(P.lumiV, T), q = rgb(valaise(P.lumiValo, T)), rg = (a) => `rgba(${q[0]},${q[1]},${q[2]},${a})`;
  const puuska = (px, py, r, a) => { const g = c.createRadialGradient(px, py, 0, px, py, r); g.addColorStop(0, rg(a)); g.addColorStop(1, rg(0)); c.fillStyle = g; c.fillRect(px - r, py - r, 2 * r, 2 * r); };
  for (let i = 0; i < 12; i++) {   // pöly: jää paakkujen jälkeen ja haihtuu
    const H = (k) => hash(x0 * 0.11 + i * 7.9 + k), v = u - 0.35 * H(1), e = v / (0.8 + 0.6 * H(2));
    if (v <= 0 || e >= 1) continue;
    puuska(xs + (H(3) - 0.5) * W * (1 + e), Math.min(yMaa - 6, yR + 8 + 260 * v * v + 60 * v * H(4)), 4 + 16 * e, 0.6 * (1 - e) * Math.min(1, v * 10));
  }
  for (let i = 0; i < 24; i++) {
    const H = (k) => hash(x0 * 0.23 + i * 13.7 + k), v = u - 0.4 * H(1) * H(1);
    if (v <= 0) continue;
    const r = 1.6 + 5 * H(2) ** 2, G = 1100 + 500 * H(3), y00 = yR + 2 + 7 * H(4), px0 = xs + (H(5) - 0.5) * W * 1.1, vx = (H(6) - 0.5) * 40;
    const pohja = (ovi != null && Math.abs(px0 - ovi) < 52 ? VR - KIVI - 1 : yMaa - 1 + 5 * H(7)) - r * 0.6, tm = Math.sqrt(Math.max(0, 2 * (pohja - y00) / G));
    const t = Math.min(v, tm), px = px0 + vx * t, py = y00 + 0.5 * G * t * t, litt = v >= tm ? 0.6 : 1 + 0.35 * Math.min(1, v * 3);
    c.fillStyle = H(8) < 0.3 ? lumiV : lumi; c.beginPath();
    for (let j = 0; j < 7; j++) { const an = 6.2832 * j / 7 + 6 * H(9), rr = r * (0.65 + 0.6 * H(10 + j)); c.lineTo(px + Math.cos(an) * rr * (v >= tm ? 1.3 : 1), py + Math.sin(an) * rr * litt); }
    c.closePath(); c.fill();
    if (v >= tm && v - tm < 0.45) { const e = (v - tm) / 0.45; puuska(px, pohja, r + 10 * e, 0.45 * (1 - e)); }
  }
}

// ---------------- rinnekylä (taustakerros) ----------------
// Kolme lumikaistaa porrastuu loivasti nousevaksi rinteeksi (oikealta vasemmalle nouseva, kaukana vaaleampi sumu); jokainen talo seisoo oman kaistansa yläreunalla
// (kivijalka + lumikinos juurella). Talo = pääty- tai pitkä sivu kohti katsojaa, katto lumessa, piippu ja savu. Mittakaava s < 1 = pienempi, kauempana.
const HAZE = '#2A3F73';
// s = mittakaava (kaukana pienempi), k = sumun määrä
const RINNE_RIVIT = [{ B: 374, k: 0.5, s: 0.6 }, { B: 414, k: 0.3, s: 0.74 }, { B: 452, k: 0.12, s: 0.9 }];
const rinneY = (r, x) => RINNE_RIVIT[r].B + 0.02 * (x - 900) + 7 * Math.sin(x * 0.004 + r * 2.1) + 3 * Math.sin(x * 0.011 + r)
  + (r === 0 ? 70 * Math.exp(-(((x - 1560) / 85) ** 2)) : 0);   // kaukorinteessä notko, josta kirkko (1536–1584) nousee esiin eikä vain ristin kärki
// x, r = kaista (0 kaukana), tyyppi: p = päätykuva, l = pitkä sivu; ikk: [dx, ikkunan id tai null]. Kaikki suoraan edestä.
const RINNE_TALOT = [
  { x: -90, r: 1, tyyppi: 'l', laji: 'harmaa', ikk: [[-34, null], [34, 'W0']] },
  { x: 140, r: 0, tyyppi: 'p', laji: 'okra', ikk: [[-22, 'W0'], [22, null]] },
  { x: 330, r: 1, tyyppi: 'l', laji: 'valkoinen', ikk: [[-38, 'W1'], [0, null], [38, 'W1']] },
  { x: 440, r: 2, tyyppi: 'p', laji: 'harmaa', ikk: [[0, 'W2']] },
  { x: 560, r: 0, tyyppi: 'p', laji: 'sininen', ikk: [[-22, 'W2'], [22, null]] },
  { x: 745, r: 1, tyyppi: 'p', laji: 'okra', ikk: [[-22, null], [22, 'W3']] },
  { x: 940, r: 0, tyyppi: 'l', laji: 'harmaa', ikk: [[-38, null], [0, 'W4'], [38, null]] },
  { x: 1325, r: 1, tyyppi: 'p', laji: 'sininen', ikk: [[-22, 'W6'], [22, null]] },
  { x: 1450, r: 0, tyyppi: 'p', laji: 'valkoinen', ikk: [[-22, null], [22, 'W7']] },
  { x: 1700, r: 1, tyyppi: 'l', laji: 'okra', ikk: [[-40, 'W6'], [0, null], [40, 'W7']] },
  { x: 1880, r: 0, tyyppi: 'p', laji: 'harmaa', ikk: [[0, 'W7']] },
];
const RINNE_PUUT = [[255, 0, 48], [728, 0, 40], [1190, 0, 52], [30, 1, 62], [545, 1, 56], [1010, 1, 66], [1520, 1, 60]];   // x, kaista, korkeus (kuusi, ei talon kohdalla, ei kirkon 1536–1584 päällä)

let RSAVU_S = null, RSAVU_V = null;
function rinneSavuVaihe(t, T) {
  const S = ATS; if (!S) return (T.savu || 0) * 0.3;
  if (RSAVU_S !== S) { RSAVU_S = S; const p = S.pehmea('jouset_arco', 0.5, 2.0); RSAVU_V = S.voima((tt) => 0.1 + 0.5 * p(tt), { massa: 2, kitka: 1.5 }); }
  return RSAVU_V.paikka(t) * 0.4;
}

function rinneIkkuna(c, x, y, id, T, Tw) {
  const pala = id ? clamp(T.ikkunat?.[id]?.pala || 0, 0, 1) : 0, w = 15, h = 18;
  if (pala > 0) {   // pieni lämmin kajo seinällä (litteä, ei kynttilää)
    c.globalAlpha = 0.14 * pala; c.fillStyle = P.kajo; c.beginPath(); c.ellipse(x, y + h / 2, w * 1.25, h * 0.95, 0, 0, 6.2832); c.fill(); c.globalAlpha = 1;
  }
  suorak(c, x - w / 2 - 2, y - 2, w + 4, h + 4, valaise(sek(P.nurkka, HAZE, 0.3), Tw));
  suorak(c, x - w / 2, y, w, h, P.lasi);
  if (pala > 0) { c.globalAlpha = pala; suorak(c, x - w / 2, y, w, h, P.lampo); suorak(c, x - w / 2, y, w, h * 0.5, P.lampoY); c.globalAlpha = 1; }
  suorak(c, x - 0.8, y, 1.6, h, valaise(sek(P.nurkka, HAZE, 0.3), Tw));
}

// pieni talo suoraan edestä; alareuna rinteen pinnalla (alimman kohdan mukaan, ettei kumpikaan nurkka jää ilmaan)
function rinneTalo(c, H, T, Tw, vaihe) {
  const { k, s } = RINNE_RIVIT[H.r], pty = H.tyyppi === 'p', w = pty ? 108 : 150, h = 48, rr = pty ? 34 : 28;
  const yb = Math.max(rinneY(H.r, H.x - s * w / 2), rinneY(H.r, H.x), rinneY(H.r, H.x + s * w / 2)) + 2;
  const wall = valaise(sek(P[H.laji], HAZE, 0.22 + k * 0.6), Tw), wallV = valaise(sek(P[H.laji + 'V'], HAZE, 0.22 + k * 0.6), Tw);
  const lumi = valaise(sek(P.lumi, HAZE, 0.1 + k * 0.6), T), lumiV = valaise(sek(P.lumiV, HAZE, 0.1 + k * 0.6), T), katto = valaise(sek(P.katto, HAZE, 0.2 + k * 0.4), T);
  const kivi = valaise(sek(P.kivi, HAZE, 0.2 + k * 0.5), Tw);
  const px0 = pty ? w * 0.24 : -w * 0.24, py0 = pty ? -h - rr * 0.45 : -h - rr;   // piipun juuri
  c.save(); c.translate(H.x, yb); c.scale(s, s);
  suorak(c, px0 - 5, py0 - 12, 10, 18, kivi); suorak(c, px0 - 7, py0 - 15, 14, 4, lumi);
  suorak(c, -w / 2, -h, w, h, wall);
  suorak(c, -w / 2 - 2, -7, w + 4, 7, kivi);
  if (pty) {
    polku(c, [[-w / 2, -h + 1], [0, -h - rr], [w / 2, -h + 1]], wall);
    polku(c, [[-w / 2 - 10, -h + 3], [0, -h - rr - 2], [w / 2 + 10, -h + 3], [w / 2 + 6, -h + 8], [0, -h - rr + 8], [-w / 2 - 6, -h + 8]], katto);
    polku(c, [[-w / 2 - 11, -h + 2], [0, -h - rr - 5], [w / 2 + 11, -h + 2], [w / 2 + 8, -h + 4], [0, -h - rr + 3], [-w / 2 - 8, -h + 4]], lumi);
  } else {
    polku(c, [[-w / 2 - 9, -h + 3], [-w / 2 + 16, -h - rr], [w / 2 - 16, -h - rr], [w / 2 + 9, -h + 3]], katto);
    polku(c, [[-w / 2 - 8, -h], [-w / 2 + 16, -h - rr - 2], [w / 2 - 16, -h - rr - 2], [w / 2 + 8, -h], [w / 2 + 1, -h - 5], [-w / 2 - 1, -h - 5]], lumi);
    polku(c, [[-w / 2 - 8, -h], [-w / 2 - 1, -h - 5], [w / 2 + 1, -h - 5], [w / 2 + 8, -h]], lumiV);
  }
  if (!pty) suorak(c, -w / 2, -h + 3, w, 5, wallV);
  H.ikk.forEach(([dx, id]) => rinneIkkuna(c, dx, -h * 0.72, id, T, Tw));
  // lumikinos talon juurella (talo seisoo lumessa)
  const bw = w / 2 + 14;
  c.fillStyle = lumi; c.beginPath(); c.moveTo(-bw, 4); c.quadraticCurveTo(-bw * 0.55, -8, -bw * 0.1, -4); c.quadraticCurveTo(bw * 0.4, -9, bw, 4); c.closePath(); c.fill();
  c.restore();
  // savu: pehmeät hitaat puhallukset piipun yläpuolella, tuuli oikealle
  const px = H.x + s * px0, py = yb + s * (py0 - 15), tuu = T.tuuli ?? 0.6, rc = rgb(valaise(sek(P.savu, P.hoyry, 0.12), T));
  for (let i = 0; i < 5; i++) {
    const u = (vaihe + i / 5 + hash(H.x * 0.13 + i)) % 1, a = 0.45 * Math.min(1, u * 5) * (1 - u) * (1 - u);
    const sx = px + u * 34 * tuu * s + 3 * Math.sin(u * 6 + i + H.x), sy = py - 3 - u * 52 * s, r = (4 + 12 * u) * s;
    c.save(); c.translate(sx, sy); c.scale(1 + 0.9 * tuu * u, 0.8);
    const g = c.createRadialGradient(0, 0, 0, 0, 0, r);
    g.addColorStop(0, `rgba(${rc[0]},${rc[1]},${rc[2]},${a})`); g.addColorStop(1, `rgba(${rc[0]},${rc[1]},${rc[2]},0)`);
    c.fillStyle = g; c.fillRect(-r, -r, 2 * r, 2 * r); c.restore();
  }
}

function rinneKyla(c, K, T, t) {
  const Tw = { ...T, punainen: (T.punainen || 0) * 0.3, vihrea: (T.vihrea || 0) * 0.3 };
  const vaihe = rinneSavuVaihe(t, T);
  for (let r = 0; r < 3; r++) {
    const k = RINNE_RIVIT[r].k, vari = valaise(sek(P.lumiV, HAZE, k), T), harja = valaise(sek(P.lumi, HAZE, k * 0.8), T);
    const reuna = (x) => rinneY(r, x);
    c.beginPath(); c.moveTo(-700, 860); for (let x = -700; x <= 2700; x += 40) c.lineTo(x, reuna(x)); c.lineTo(2700, 860); c.closePath(); c.fillStyle = vari; c.fill();
    c.beginPath(); for (let x = -700; x <= 2700; x += 40) c.lineTo(x, reuna(x)); for (let x = 2700; x >= -700; x -= 40) c.lineTo(x, reuna(x) + 5 + 2 * Math.sin(x * 0.03)); c.closePath(); c.fillStyle = harja; c.fill();   // kuun valo kaistan harjalla
    for (const [x, rr, h] of RINNE_PUUT) if (rr === r) K.kuusi(c, { x, y: reuna(x) + 3, h, siemen: x * 0.01 + 3, vari: valaise(sek(P.puu, HAZE, 0.25), T), valoVari: valaise(sek('#2A3A66', HAZE, 0.2), T), leveys: 0.45 });
    if (T.rinnetalot !== 0) for (const H of RINNE_TALOT) if (H.r === r) rinneTalo(c, H, T, Tw, vaihe);   /* rinnetalot:0 = rinteessä vain lumi ja kuuset */
  }
}

// ---------------- koko katu ----------------
// T: {ikkunat:{id:{pala}}, painuma:{id}, liekki, lapsi, ovi, luukku, raystas:[{talo,u}], lippu, langat, punainen, vihrea, verho,
//     savu, tuuli, lumisade:{t, tuuli, maara}, jaljet:[...], hahmo:{...}, hoyry:{tau, voima}, kortinPudotus, tahdet}
// Kytkimet (oletus = vanha käytös): kynttilat:0 ei kynttilöitä; lippu:0 ei lippua eikä tankoa; langat:0 ei lankoja eikä tolppia; luukku:false ei postiluukkua;
//     polkujaljet:0 ei polun kiinteitä jälkiä; ovet:{talo:k 0..1} ovi auki; oviHeilu:{talo:rad}; oviValo:{talo:k} valokiila ovelta; valosarja:{talo:k}; talot:{talo:{laji}}
// Murrettu ovi ja yö: oviVino:{talo:k}; yo 0..1; irtolumi:1 (paakut ja pöly); pehmeaValo:1 (ikkunaläikkä); pieniHoyry:1 (koskee myös hoyry(..., pehmea)); jalkaKoko; etupenkka:0
export function piirraKatu(K, t, T) {
  PIENI_HOYRY = T.pieniHoyry || 0;
  // taivas, kuu, tähdet
  K.taso(40, (c) => {
    const kai = P.taivas.map((v, i) => ({ y: [0, 150, 300, 430, 540][i] - 200 * (i === 0), vari: valaise(v, { punainen: (T.punainen || 0) * 0.45, vihrea: (T.vihrea || 0) * 0.45 }, 'taivas') }));
    K.taivas(c, { kaistat: kai });
    K.tahdet(c, { n: 160, siemen: 4, x0: -300, x1: 2220, y0: -250, y1: 560, vari: P.tahti, tuike: T.tuike || 0 });
  });
  K.taso(32, (c) => {
    // verho himmentää kuun tasaisesti (sama arvo kuin verhon voimakkuus); kuu jää verhon taakse pehmeäksi valoksi, kehä häipyy
    const vk = clamp(Math.max(punaVoima(T), T.verho && T.verho.alfa > 0 ? T.verho.alfa : 0), 0, 1);
    if (vk <= 0) { K.kiekko(c, { x: 330, y: 160, r: 30, vari: P.kuu, kehat: [{ r: 3.2, vari: P.kuuKeha[0] }, { r: 2.0, vari: P.kuuKeha[1] }] }); return; }
    const h = 1 - vk, q = rgb(P.kuu), a0 = c.globalAlpha;
    if (h > 0.01) {
      c.globalAlpha = a0 * h * h; K.kiekko(c, { x: 330, y: 160, r: 30, vari: P.kuu, kehat: [{ r: 3.2, vari: P.kuuKeha[0] }, { r: 2.0, vari: P.kuuKeha[1] }] });
    }
    const g = c.createRadialGradient(330, 160, 0, 330, 160, 70);
    g.addColorStop(0, `rgba(${q[0]},${q[1]},${q[2]},${0.5 * vk})`); g.addColorStop(0.4, `rgba(${q[0]},${q[1]},${q[2]},${0.22 * vk})`); g.addColorStop(1, `rgba(${q[0]},${q[1]},${q[2]},0)`);
    c.globalAlpha = a0; c.fillStyle = g; c.fillRect(230, 60, 200, 200);
  });
  K.taso(30, (c) => (T.verho && T.verho.uusi ? verhot : verho)(c, T));
  // kaukainen metsä ja kirkontorni
  K.taso(8, (c) => K.metsanreuna(c, { x0: -1500, x1: 3400, y: yS(8) + 4, h: 70, siemen: 3, vari: valaise(P.kauko, T), valoVari: valaise('#2C3E72', T), valo: 3 }));
  K.taso(4.5, (c) => {
    const x = 1560, y = yS(4.5) + 2, v = valaise(P.kirkko, T);
    suorak(c, x - 60, y - 120, 120, 130, v); polku(c, [[x - 70, y - 118], [x, y - 175], [x + 70, y - 118]], v);
    suorak(c, x - 24, y - 260, 48, 150, v); polku(c, [[x - 30, y - 258], [x, y - 380], [x + 30, y - 258]], v);
    suorak(c, x - 2, y - 405, 4, 30, v); suorak(c, x - 10, y - 396, 20, 4, v);
    c.fillStyle = valaise(P.takariviLumi, T); polku(c, [[x - 70, y - 118], [x, y - 175], [x + 8, y - 170], [x - 58, y - 116]], valaise(P.takariviLumi, T), 0.8);
  });
  // puut takapihoilla
  K.taso(2.6, (c) => {
    if (T.takapuut === 0) return;   /* takapuut:0 = ei puita talojen takana (näyttivät kasvavan kattojen läpi) */
    for (let i = 0; i < 14; i++) {
      const x = -500 + i * 210 + 80 * hash(i * 2.3), y = yS(2.6) + 4;
      if (hash(i * 5.1) < 0.55) K.kuusi(c, { x, y, h: 170 + 90 * hash(i), siemen: i + 2, vari: valaise(P.puu, T), valoVari: valaise('#2A3A66', T), leveys: 0.36 });
      else { c.strokeStyle = valaise(P.puu, T); c.lineWidth = 5; const hh = 200 + 80 * hash(i * 3); c.beginPath(); c.moveTo(x, y); c.lineTo(x + 6, y - hh); c.stroke();
        c.lineWidth = 2; for (let j = 0; j < 9; j++) { const u = 0.35 + 0.6 * j / 9, sx = j % 2 ? 1 : -1; c.beginPath(); c.moveTo(x + 6 * u, y - hh * u); c.quadraticCurveTo(x + sx * 40, y - hh * u - 30, x + sx * (55 + 20 * hash(j + i)), y - hh * u - 10); c.stroke(); } }
    }
  });
  // rinnekylä: pieniä taloja porrastettuina rinteeseen kadun talojen yläpuolella ja takana (P77); ennen kadun taloja, langat ja lippu sen edessä
  K.taso(1.35, (c, KK) => rinneKyla(c, KK, T, t));
  // takarivin katot ja piha (lumi)
  K.taso(1.7, (c) => {
    const y = yS(1.7) + 2;
    suorak(c, -1500, y, 5000, 600, valaise(P.lumiV, T));
    for (let i = 0; i < 12; i++) {
      const x = -700 + i * 290 + 60 * hash(i * 4.1), w = 230 + 60 * hash(i), hh = 90 + 30 * hash(i * 2), r = 70;
      suorak(c, x - w / 2, y - hh, w, hh, valaise(P.takarivi, T));
      polku(c, [[x - w / 2 - 10, y - hh], [x - w / 2 + 25, y - hh - r], [x + w / 2 - 25, y - hh - r], [x + w / 2 + 10, y - hh]], valaise(P.takarivi, T));
      polku(c, [[x - w / 2 - 10, y - hh + 2], [x - w / 2 + 25, y - hh - r], [x + w / 2 - 25, y - hh - r], [x + w / 2 + 10, y - hh + 2], [x + w / 2 - 6, y - hh + 10], [x - w / 2 + 6, y - hh + 8]], valaise(P.takariviLumi, T));
    }
  });
  // sähkölangat ja tolpat
  if (T.langat !== 0 && T.langat !== false) K.taso(1.25, (c) => langat(c, T));
  // lipputanko ja lippu
  if (T.lippu !== 0 && T.lippu !== false) K.taso(LIPPU.D, (c) => lippu(c, T));
  // aidat talojen välissä
  K.taso(1.01, (c) => {
    for (let i = 0; i + 1 < TALOT.length; i++) {
      const a = TALOT[i].x + TALOT[i].w / 2, b = TALOT[i + 1].x - TALOT[i + 1].w / 2, y = VR;
      for (let x = a + 6; x < b - 4; x += 15) { suorak(c, x, y - 62, 9, 62, valaise(P.aita, T)); suorak(c, x, y - 66, 9, 6, valaise(P.lumi, T)); }
      suorak(c, a, y - 46, b - a, 6, valaise(P.aitaV, T));
    }
  });
  // talot
  K.taso(1, (c) => {
    for (const H of TALOT) talo(c, talotiedot(H, T), T);
    for (const r of T.raystas || []) { const H = talotiedot(TALOT.find((q) => q.id === r.talo), T); const a = r.x0 ?? H.x - H.w / 2, b = r.x1 ?? H.x + H.w / 2, yR = VR - KIVI - H.h + 4;
      if (T.irtolumi) irtoLumi(c, a, b, yR, r.u, T, VR + 6, H.ovi); else putoavaLumi(c, a, b, yR, r.u, r.n || 26, T, VR + 6, H.laji); }
  });
  // kadun lumi (maailma): jalkakäytävä, penkka, ajourat, ikkunoiden valo lumella, jäljet
  K.maailma(0.999, (c) => {
    const kaistat = [[1.0, P.lumi], [0.97, P.lumiValo], [0.955, P.lumi], [0.8, P.lumiV], [0.74, P.lumi], [0.6, P.lumiV], [0.52, P.lumi]];
    for (const [D, v] of kaistat) { if (!K.nakyy(D)) continue; const y = K.p3(0, 0, D)[1]; suorak(c, -3000, y, 9000, 4000, valaise(v, T)); }
    // taivaan valossa: lumi vaalenee kaukaa kohti taivasta ja tummuu talojen juurella (okkluusio), ei tasaista pesua
    const sp = punaVoima(T);
    if (sp > 0) {
      const sv = valoSavy(T), yH = K.p3(0, 0, 1.0)[1], yE = K.p3(0, 0, 0.9)[1], yN = K.p3(0, 0, 0.7)[1];
      const gl = c.createLinearGradient(0, yH, 0, yN);
      gl.addColorStop(0, `rgba(${sv.varjo},${0.45 * sp})`); gl.addColorStop(0.14, `rgba(${sv.varjo},${0.16 * sp})`); gl.addColorStop(0.3, `rgba(${sv.varjo},0)`); gl.addColorStop(0.55, `rgba(${sv.valo},${0.1 * sp})`); gl.addColorStop(1, `rgba(${sv.valo},${0.16 * sp})`);
      c.fillStyle = gl; c.fillRect(-3000, yH - 4, 9000, yN - yH + 600);
      for (const H of TALOT) {   // talojen juuren varjo katua vasten (pehmeä, ei kiekkoa)
        const a = K.p3(H.x - H.w / 2 - 960 - 10, 0, 1.0), b = K.p3(H.x + H.w / 2 - 960 + 10, 0, 1.0), gg = c.createLinearGradient(0, a[1], 0, yE + (yE - yH) * 0.6);
        gg.addColorStop(0, `rgba(${sv.varjo},${0.7 * sp})`); gg.addColorStop(1, `rgba(${sv.varjo},0)`);
        c.fillStyle = gg; c.fillRect(a[0], a[1] - 2, b[0] - a[0], (yE - yH) * 1.6 + 2);
      }
    }
    // ikkunoiden valo lumella (puolisuunnikas jalkakäytävälle)
    for (const I of IKKUNAT) {
      const pala = T.ikkunat?.[I.id]?.pala || 0; if (pala <= 0) continue;
      if (T.pehmeaValo) {   // pehmeä soikea valoläikkä ikkunan kohdalla (puoli ikkunaa leveämpi)
        const xm = K.p3(I.x - 960, 0, 1.0)[0], ym = K.p3(0, 0, 0.945)[1], rx = 104, gg = c.createRadialGradient(0, 0, 0, 0, 0, rx);
        gg.addColorStop(0, `rgba(255,190,96,${0.34 * pala})`); gg.addColorStop(0.55, `rgba(247,168,80,${0.19 * pala})`); gg.addColorStop(1, 'rgba(240,160,70,0)');
        c.save(); c.translate(xm, ym); c.scale(1, 0.23); c.fillStyle = gg; c.fillRect(-rx, -rx, 2 * rx, 2 * rx); c.restore();
        continue;
      }
      const X = I.x - 960, a = K.p3(X - 36, 0, 0.995), b = K.p3(X + 36, 0, 0.995), cc = K.p3(X + 80, 0, 0.9), d = K.p3(X - 80, 0, 0.9);
      if (sp > 0) {   // punaisen taivaan alla lämmin valolaikku pehmeänä (kirkkain ikkunan edessä, haipuu katua kohti)
        const xm = (a[0] + b[0]) / 2, rx = Math.abs(d[0] - cc[0]) * 0.62, ry = Math.abs(cc[1] - a[1]) * 1.15, gg = c.createRadialGradient(xm, a[1], 0, xm, a[1], rx);
        c.save(); c.translate(0, a[1]); c.scale(1, ry / rx); c.translate(0, -a[1]);
        gg.addColorStop(0, `rgba(255,190,96,${0.62 * pala})`); gg.addColorStop(0.55, `rgba(247,164,74,${0.3 * pala})`); gg.addColorStop(1, 'rgba(240,160,70,0)');
        c.fillStyle = gg; c.fillRect(xm - rx, a[1], rx * 2, rx); c.restore();
        continue;
      }
      polku(c, [a, b, cc, d], P.kajo, 0.32 * pala);
    }
    if (T.ovi > 0) { const X = 945 - 960; polku(c, [K.p3(X - 30, 0, 0.99), K.p3(X + 30, 0, 0.99), K.p3(X + 90, 0, 0.88), K.p3(X - 50, 0, 0.88)], P.kajo, 0.4 * T.ovi); }
  });
  // portaat (T3 ja kortin talo)
  K.taso(0.965, (c, KK) => {
    for (const B of TALOT) {
      if (!B.ovi) continue;
      const H = talotiedot(B, T), v = T.oviValo?.[H.id] || 0;
      portaat(c, H.ovi, T, H.kortin ? 'pimea' : 'lapio', KK);
      if (v > 0) oviKiila(c, H.ovi, clamp(v, 0, 1));
    }
  });
  K.taso(JALJET_D, (c) => jaljet(c, T.jaljet, T, K));   // hahmon syvyydellä (juuri hahmon takana): jälki pysyy jalan alla kameran liikkuessa
  // lumisade (jouset): kaksi syvyyttä
  if (T.lumisade) {
    K.taso(1.4, (c) => K.lumi(c, { t: T.lumisade.t, n: 70, siemen: 3, tuuli: T.lumisade.tuuli, tuuliMatka: T.lumisade.tuuliMatka, nopeus: 22, koko: 1.6, x0: -400, x1: 2400, y0: -100, y1: 1100, vari: valaise(P.lumiValo, T) }));
  }
  // Kullervo (tai sitten ei)
  if (T.hahmo) {
    const Hm = T.hahmo;
    K.taso(Hm.D ?? HAHMO.D, (c, KK) => {
      const r = hahmo(c, Hm, KK);
      if (r && T.hoyry) {
        const sd = Hm.suunta || 1, hP = Hm.korkeus / 7.5, sm = [r.suu[0] - sd * 0.1 * hP, r.suu[1] + 0.27 * hP];   // r.suu on suun yläpuolella (nenän korkeudella): lähtö suun aukkoon, huulten eteen
        const HH = huuto(t), he = HH ? huutoEnv(HH, t) : 0;           // huudon aikana tavallinen hengitys väistyy huudon puhalluksen tieltä
        hoyry(c, sm, T.hoyry.tau, Hm.suunta || 1, Hm.korkeus, (T.hoyry.voima ?? 1) * (1 - he), undefined, T.hoyry.pehmea);
        if (HH && t > HH.a - 0.2 && t < HH.E + 1.4) huutoHoyry(c, sm, t, Hm.suunta || 1, Hm.korkeus, HH);
      }
      if (Hm.kortinPudotus != null && Hm.kortinPudotus >= 0 && Hm.kortinPudotus < 0.5) {   // kortti liukuu luukkuun
        const u = Hm.kortinPudotus / 0.5, s = (1 / (Hm.D ?? HAHMO.D));
        const x = POSTILUUKKU.x - 6, y = POSTILUUKKU.y;   // tason koordinaateissa ~ (syvyysero pieni)
        c.fillStyle = '#F4F0E6'; c.globalAlpha = 1 - u; c.fillRect(x - 12 * (1 - u), y - 10 * (1 - u) * s, 24 * (1 - u), 14 * (1 - u)); c.globalAlpha = 1;
      }
    });
  }
  if (T.lumisade) K.taso(0.7, (c) => K.lumi(c, { t: T.lumisade.t, n: 45, siemen: 9, tuuli: T.lumisade.tuuli, tuuliMatka: T.lumisade.tuuliMatka, nopeus: 34, koko: 2.4, x0: -400, x1: 2400, y0: -100, y1: 1150, vari: valaise(P.lumiValo, T) }));
  // etuala: lumipenkka ja tumma kuusi vasemmassa reunassa (kehysmassa); T.etupenkka = 0 jättää penkan pois
  if (T.etupenkka !== 0) K.taso(0.5, (c) => {
    const y = yS(0.5) + 30, v = valaise(P.lumiV, T);
    c.beginPath(); c.moveTo(-600, 1400); for (let x = -600; x <= 2600; x += 40) c.lineTo(x, y + 26 * Math.sin(x * 0.006 + 1) + 14 * Math.sin(x * 0.017)); c.lineTo(2600, 1400); c.closePath(); c.fillStyle = v; c.fill();
    const sb = punaVoima(T);
    if (sb > 0) {   // penkka: taivasta kohti vaaleampi reuna, alaspäin syvenevä varjo
      const sv = valoSavy(T), gb = c.createLinearGradient(0, y - 40, 0, y + 420);
      gb.addColorStop(0, `rgba(${sv.valo},${0.16 * sb})`); gb.addColorStop(0.35, `rgba(${sv.varjo},${0.1 * sb})`); gb.addColorStop(1, `rgba(${sv.varjo},${0.5 * sb})`);
      c.save(); c.beginPath(); c.moveTo(-600, 1400); for (let x = -600; x <= 2600; x += 40) c.lineTo(x, y + 26 * Math.sin(x * 0.006 + 1) + 14 * Math.sin(x * 0.017)); c.lineTo(2600, 1400); c.closePath(); c.clip();
      c.fillStyle = gb; c.fillRect(-600, y - 40, 3200, 1500); c.restore();
    }
    if (sb > 0) { const sv = valoSavy(T), gb = c.createLinearGradient(0, y - 40, 0, y + 420); gb.addColorStop(0, `rgba(${sv.valo},${0.16 * sb})`); gb.addColorStop(0.35, `rgba(${sv.varjo},${0.1 * sb})`); gb.addColorStop(1, `rgba(${sv.varjo},${0.5 * sb})`); c.fillStyle = gb; c.fillRect(-600, y - 40, 3200, 1500); }
    c.beginPath(); for (let x = -600; x <= 2600; x += 40) c.lineTo(x, y + 26 * Math.sin(x * 0.006 + 1) + 14 * Math.sin(x * 0.017)); for (let x = 2600; x >= -600; x -= 40) c.lineTo(x, y + 8 + 26 * Math.sin(x * 0.006 + 1) + 14 * Math.sin(x * 0.017)); c.closePath(); c.fillStyle = valaise(P.lumiValo, T); c.fill();
  });
  K.taso(0.36, (c) => K.kuusi(c, { x: -120, y: 1500, h: 1700, siemen: 5, tuuli: (T.tuuli ?? 0.5) * 0.3, vari: P.etu, valoVari: P.etuV, leveys: 0.42, valo: 0.01 }));
}

// ---------------- yli reunan (K21 loppu): piirtää leikkeen ulkopuolelle kortin koordinaateissa ----------------
// Kutsu piirra-funktion lopussa; rekisteröi lähimmän tason, purkaa kortin leikkeen ja palauttaa pinon tasapainoon.
export function yliReunan(K, kehysA, f) {
  K.taso(K.s + 0.0201 + 1e-4, (c) => {
    c.restore(); c.restore();
    c.save();
    const cs = lerp(1, 0.78, kehysA), rot = -0.012 * kehysA, ox = (K.w - 1920) / 2;
    c.translate(ox + 960, 540); c.rotate(rot); c.scale(cs, cs); c.translate(-960, -540);
    f(c);
    c.restore();
    c.save(); c.save();
  });
}
export { jaljet as piirraJaljet, valaise };

// ---------------- yhteinen aikataulu K18–K21 (cueista; muistetaan S:n mukaan) ----------------
// Ikkunat syttyvät K18:ssa (aksentti_A_050 + kooda_aihe_1:n seitsemän voimakkainta aksentti_B:tä, vasemmalta oikealle)
// ja sammuvat K21:ssä (aksentti_A_072–077 yksi kerrallaan; aksentti_A_078 viimeinen; lapsen ikkuna jää).
export const SYTTYMISJARJESTYS = ['W0', 'W1', 'W2', 'W3', 'W4', 'W5', 'W6', 'W7'];
export const SAMMUMISJARJESTYS = ['W3', 'W4', 'W7', 'W6', 'W2', 'W1', 'W0'];   // kameran näkymän mukaan (K21 ankkuritaulukko)
const SYTTYY_S = 0.5, SAMMUU_S = 0.35;
let AT = null, ATS = null;
export function aikataulu(S) {
  if (ATS === S) return AT;
  const c = (id) => S.cue(id);
  const k1 = S.teemaEsiintymat('kooda_aihe').find((e) => e.id === 'kooda_aihe_1');
  const bt = S.cuet('aksentti_B').filter((q) => q.t >= k1.alku && q.t <= k1.loppu).sort((a, b) => b.voima - a.voima).slice(0, 7).sort((a, b) => a.t - b.t);
  const syttyy = {}; SYTTYMISJARJESTYS.forEach((id, i) => { syttyy[id] = i === 0 ? c('aksentti_A_050').t : bt[i - 1].t; });
  const sammuu = {}; SAMMUMISJARJESTYS.forEach((id, i) => { sammuu[id] = c('aksentti_A_0' + (72 + i)).t; });
  const hiljaisuudet = S.cuet('hiljaisuus').map((q) => [q.t, q.loppu ?? q.t + (q.pituus_s || 0)]);
  // hengitysaika: kulkee kuten t, mutta pysähtyy jokaisessa hiljaisuudessa
  const tau = (t) => { let v = t; for (const [a, b] of hiljaisuudet) v -= clamp(t, a, b) - a; return v; };
  const ikkunat = (t) => {
    const o = {};
    for (const id of SYTTYMISJARJESTYS) {
      const on = smooth(syttyy[id], syttyy[id] + SYTTYY_S, t), off = sammuu[id] ? smooth(sammuu[id], sammuu[id] + SAMMUU_S, t) : 0;
      o[id] = { pala: on * (1 - off) };
    }
    return o;
  };
  // K18: kävely x(t): integroitu äänekkyys (pohja 0.35) normitettuna ankkureihin; pysähdys oven luona
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const tA051 = c('aksentti_A_051').t, f42 = c('fermaatti_042'), tA052 = c('aksentti_A_052').t, t0 = c('pudotus_004').t;
  const seis = (t) => 1 - smooth(tA051 - 0.6, tA051 + 0.2, t) * (1 - smooth(f42.t + 0.8, f42.t + 2.0, t));
  const w = S.voima((t) => (0.35 + A(t)) * seis(t) * (1 - smooth(tA052 - 1.2, tA052, t)), { massa: 0.6, kitka: 1.2 });
  const F = (t) => w.paikka(t);
  const X0 = -330, X1 = 790, X2 = HAHMO.xPortaat;
  const kavelyX = (t) => {
    if (t <= tA051) return lerp(X0, X1, (F(t) - F(t0)) / (F(tA051) - F(t0)));
    return lerp(X1, X2, clamp((F(t) - F(tA051)) / (F(tA052) - F(tA051)), 0, 1));
  };
  const kavelyNopeus = (t) => (kavelyX(t + 0.05) - kavelyX(t - 0.05)) / 0.1;
  // K21: poistuminen: alkaa dim_aalto_048, tasainen kävely kitkalla liikkeelle
  const tLahto = c('dim_aalto_048').t, TAU21 = 0.8, tYli = c('aksentti_A_077').t;
  const V21 = (1920 + 0.04 * 1920 / 2 - X2) / ((tYli - tLahto) - TAU21 * (1 - Math.exp(-(tYli - tLahto) / TAU21)));   // k21b: keskellä reunusta tasan aksentti_A_077:ssä
  const poistuX = (t) => { const u = Math.max(0, t - tLahto); return X2 + V21 * (u - TAU21 * (1 - Math.exp(-u / TAU21))); };
  AT = { syttyy, sammuu, tau, ikkunat, kavelyX, kavelyNopeus, poistuX, tLahto, tA051, tA052, X0, X2 };
  ATS = S;
  return AT;
}

// ---------------- raitti kuvana (puhelimen kutsu) ----------------
// Sama piirraKatu ilman kameraa, parallaksia ja kehystä: rajaus o.x0..x1 / o.y0..y1 (sommitelman yksiköt) peittää alueen w x h mittasuhde säilyttäen.
// Piirretään ensin omaan kuvaan kohteen pikselitarkkuudella, joten kutsujan globalAlpha pätee koko kuvaan.
export function raittiKuvaksi(c, w, h, T, o = {}) {
  const { x0 = -400, x1 = 2400, y0 = 0, y1 = 1080 } = o;
  const m = c.getTransform(), res = Math.max(1, Math.hypot(m.a, m.b));
  const kuva = new OffscreenCanvas(Math.ceil(w * res), Math.ceil(h * res)), g = kuva.getContext('2d');
  const valo = { kohti: [-0.92, -0.39], vari: '#C9D8F0', varjo: '#2A3560', heitto: [0.5, 0.1], reuna: 0.45, savy: 0.3 };
  const tasot = [], taso = (D, f) => tasot.push({ D, f, i: tasot.length });
  const K = { valo, taso, maailma: taso, nakyy: () => true, p3: (X, Y, D) => [960 + X / D, 540 + ((HOR - 540) * D + (VR - HOR - Y)) / D, 1 / D] };
  for (const n of ['taivas', 'tahdet', 'kiekko', 'metsanreuna', 'kuusi', 'lumi']) K[n] = (cc, oo) => palikka(n, cc, oo, valo);
  piirraKatu(K, 0, T);
  tasot.sort((a, b) => (b.D - a.D) || (a.i - b.i));
  const s = Math.max(kuva.width / (x1 - x0), kuva.height / (y1 - y0));
  g.setTransform(s, 0, 0, s, kuva.width / 2 - s * (x0 + x1) / 2, kuva.height / 2 - s * (y0 + y1) / 2);
  for (const L of tasot) { g.save(); L.f(g, K); g.restore(); }
  c.drawImage(kuva, 0, 0, w, h);
}
