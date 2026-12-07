// Yhteinen värilaskenta: väriliemi (sävellaji -> väri) ja vyöhykkeiden värjäytyminen.
// Tyyliohje: docs/visuaalinen_tyyli.md §2 (paletti), §3 (väriliemi), §4 (mikä soi, värjää), §9 (wow-poikkeukset).
// ES-moduuli, ei riippuvuuksia; toimii selaimessa ja Nodessa. Laskenta tehdään KERRAN (laskeLiemi), jonka jälkeen
// liemi(t), vyohyke(nimi,t), villa() ja maalattu() ovat puhtaita aikafunktioita (lineaarinen interpolointi 120 Hz -sarjoista).
//
// Ankkuritaulukko (saannot 9):
// | Näkyvä asia                  | Cue / kanava                                   | Aikavakio            |
// | Liemen sävy ja moodi         | chroma_0..11, orkesteri_taso, karheus          | τ_h 6 s, μ τ 4 s     |
// | Vyöhyke maa                  | max(matala, keski_matala) · portti             | 4 s / T½ 12 s        |
// | Vyöhyke puut                 | keski · portti                                 | 2,5 s / T½ 7 s       |
// | Vyöhyke taivas               | max(korkea, kirkas) · portti                   | 1,5 s / T½ 4 s       |
//
// TUOTTAJAN PÄÄTÖS, kierros 2 (poikkeaa tyyliohjeen §3–4 luvuista):
// 1. `varmistetut` [{alku, loppu, savellaji}]: mitattu sävellaji ohittaa estimaatin välillä (sisään heti, ulos hystereesin
//    kautta; jousi pehmentää siirtymät). Varmistetulla välillä r = max(r, 0,85), jotta imeytyminen (s) ei estyisi.
//    savellaji = indeksi 0..23 tai nimi, esim. 'E-duuri', 'e-molli'.
// 2. Värjäyssyvyys: kaistaenergia normalisoidaan koko teoksen p10 -> 0, p90 -> 1 ja korotetaan potenssiin 1,6;
//    imeytyminen maa 4 / puut 2,5 / taivas 1,5 s; puoliintumisaika 12 / 7 / 4 s; haalistustermi (1 - e)^2 (ohjeessa 1 - e).
// 3. Liemen sävykulma jäädytetään, kun kroma < 0,03; muuten ab seuraa jousta suoraan (kierros 3: ei nopeusrajoitusta;
//    kaukainen vaihto kulkee harmaan kautta).
// 5. Kierros 4: `tau_imu` = vyöhykkeen imeytymisaikavakio välin ajan; välillä, jolla on tau_h, liemi kulkee napakoordinaateissa
//    (sävy lyhintä reittiä, ei harmaan kautta).
// 4. Kierros 3: varmistetuilla väleillä valinnaiset tau_h (liemen aikavakio) ja e_min (vyöhykeenergian alaraja);
//    vyöhykeenergia = painoAbs · absoluuttinen + (1 − painoAbs) · suhteellinen osuus (p10–p90, ^1,6), painoAbs 0,45.

const NASTA = 120;                       // johdettujen sarjojen näytetaajuus (Hz)
const clamp = (x, a, b) => (x < a ? a : x > b ? b : x);
const smoothstep = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

// ------------------------------------------------------------------ OKLab <-> sRGB (Ottosson, tarkat kertoimet)
export function linearToOklab([r, g, b]) {
  const l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b);
  const m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b);
  const s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
  return [
    0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
    1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
    0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s,
  ];
}
// Palauttaa lineaarisen sRGB:n; rajaa [0,1] (gamutin ulkopuolinen leikataan kanavittain).
export function oklabToLinear([L, a, b], leikkaa = true) {
  const l_ = L + 0.3963377774 * a + 0.2158037573 * b;
  const m_ = L - 0.1055613458 * a - 0.0638541728 * b;
  const s_ = L - 0.0894841775 * a - 1.2914855480 * b;
  const l = l_ * l_ * l_, m = m_ * m_ * m_, s = s_ * s_ * s_;
  const r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s;
  const g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s;
  const bb = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s;
  return leikkaa ? [clamp(r, 0, 1), clamp(g, 0, 1), clamp(bb, 0, 1)] : [r, g, bb];
}
export const oklchToOklab = (L, C, hAste) => [L, C * Math.cos(hAste * Math.PI / 180), C * Math.sin(hAste * Math.PI / 180)];
export const oklabToOklch = ([L, a, b]) => [L, Math.hypot(a, b), ((Math.atan2(b, a) * 180 / Math.PI) % 360 + 360) % 360];
export const srgbKooditus = (x) => (x <= 0.0031308 ? 12.92 * x : 1.055 * Math.pow(x, 1 / 2.4) - 0.055);
export const srgbPurku = (x) => (x <= 0.04045 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4));
export function linearToHex(lin) {
  return '#' + lin.map((v) => Math.round(clamp(srgbKooditus(clamp(v, 0, 1)), 0, 1) * 255).toString(16).padStart(2, '0')).join('').toUpperCase();
}
export const hexToLinear = (h) => [1, 3, 5].map((i) => srgbPurku(parseInt(h.slice(i, i + 2), 16) / 255));

// ------------------------------------------------------------------ §2 paletti
const PALETTI_RIVIT = [
  // avain, nro, nimi, L, C, h, hex (tyyliohjeen taulukko, vertailuun)
  ['luunvalkea', 1, 'Luunvalkea', 0.93, 0.022, 88, '#EEE7D8'],
  ['harmaaVilla', 2, 'Harmaa villa', 0.70, 0.015, 85, '#A39E94'],
  ['muste', 3, 'Muste', 0.28, 0.025, 55, '#33261D'],
  ['okra', 4, 'Okra', 0.68, 0.095, 73, '#BC8F53'],
  ['kelta', 5, 'Kelta', 0.86, 0.115, 98, '#E5D276'],
  ['punamulta', 6, 'Punamulta', 0.50, 0.115, 33, '#9A4736'],
  ['mannynvihrea', 7, 'Männynvihreä', 0.55, 0.095, 135, '#597E44'],
  ['jarvensininen', 8, 'Järvensininen', 0.60, 0.080, 250, '#5B84AE'],
  ['sinisukka', 9, 'Sinisukka', 0.47, 0.105, 285, '#565193'],
  ['ruskanRoosa', 10, 'Ruskan roosa', 0.72, 0.050, 18, '#C29999'],
  ['saastettyPunainen', 11, 'Säästetty punainen', 0.52, 0.180, 27, '#BA2B28'],
  // sävyportaat, jotka tyyliohje nimeää
  ['jarvensininenYo', 8.1, 'Järvensininen, wow 2 taivas', 0.40, 0.080, 255, '#284972'],
  ['ruskeaVesi', 11.1, 'Ruskea vesi (punaisen tummuma)', 0.38, 0.080, 42, '#65321E'],
];
export const PALETTI = {};
for (const [avain, nro, nimi, L, C, h, hex] of PALETTI_RIVIT) {
  const oklab = oklchToOklab(L, C, h);
  const lin = oklabToLinear(oklab);
  PALETTI[avain] = { nro, nimi, oklch: [L, C, h], oklab, lin, hex: linearToHex(lin), hexOhje: hex };
}

// ------------------------------------------------------------------ §3 silmukka (kvinttiympyrä)
// paikka p <-> sävelluokka (7p mod 12): C 0, G 1, D 2, A 3, E 4, H 5, Fis 6, Des 7, As 8, Es 9, B 10, F 11.
const NIMI_DUURI = ['C', 'Cis', 'D', 'Es', 'E', 'F', 'Fis', 'G', 'As', 'A', 'B', 'H'];      // indeksi = sävelluokka
const NIMI_MOLLI = ['c', 'cis', 'd', 'es', 'e', 'f', 'fis', 'g', 'gis', 'a', 'b', 'h'];
// [paikka, nimi duuri/molli, silmukan väri, liemen C, h, hex duuri D=1, hex molli D=1]
const SILMUKKA_RIVIT = [
  [0, 'C / c', 'punamulta', 0.115, 33, '#CB7361', '#9B5041'],
  [1, 'G / g', 'okra', 0.095, 73, '#B2864A', '#87612B'],
  [2, 'D / d', 'kelta', 0.115, 98, '#A28F30', '#79690C'],
  [3, 'A / a', 'järvensininen', 0.080, 250, '#6993BE', '#486C91'],
  [4, 'E / e', 'sinisukka (indigo)', 0.105, 285, '#8986CD', '#64609D'],
  [5, 'H / h', 'hämärän lila', 0.065, 312, '#9D84AC', '#745F82'],
  [6, 'Fis / fis', 'ruskan roosa', 0.060, 18, '#B18181', '#855C5D'],
  [7, 'Cis(Des) / cis', 'punaruskea', 0.075, 28, '#B97E76', '#8C5A53'],
  [8, 'As / gis', 'umbra', 0.060, 55, '#AC866C', '#82614B'],
  [9, 'Es / es', 'oliivi', 0.065, 104, '#959263', '#6E6B42'],
  [10, 'B / b', 'kuusenvihreä', 0.075, 120, '#899662', '#646F41'],
  [11, 'F / f', 'männynvihreä', 0.095, 135, '#769C60', '#537440'],
];
export const SILMUKKA = SILMUKKA_RIVIT.map(([paikka, nimi, vari, C, h, hexDuuri, hexMolli]) => ({
  paikka, savelluokka: (7 * paikka) % 12, nimi, vari, C, h,
  ab: [C * Math.cos(h * Math.PI / 180), C * Math.sin(h * Math.PI / 180)],
  hexDuuri, hexMolli,
}));
const AB_SAVELLUOKASTA = new Array(12);
for (const p of SILMUKKA) AB_SAVELLUOKASTA[p.savelluokka] = p.ab;

// Sävellaji-indeksi 0..23: 0..11 duuri (sävelluokka C..H), 12..23 molli (12 + sävelluokka).
const avainNimesta = (nimi) => { for (let k = 0; k < 24; k++) if (savellajiNimi(k) === nimi) return k; throw new Error('tuntematon sävellaji: ' + nimi); };
export const savellajiNimi = (k) => (k < 12 ? NIMI_DUURI[k] + '-duuri' : NIMI_MOLLI[k - 12] + '-molli');

// Krumhansl–Kessler
const KK_DUURI = [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88];
const KK_MOLLI = [6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17];
const KK_PROFIILIT = (() => {            // 24 kiertoa, normalisoitu (nollakeskiarvo, yksikkönormi) -> r = pistetulo
  const out = [];
  for (let k = 0; k < 24; k++) {
    const pr = k < 12 ? KK_DUURI : KK_MOLLI, tonic = k % 12;
    const v = Array.from({ length: 12 }, (_, i) => pr[(i - tonic + 12) % 12]);
    const m = v.reduce((a, b) => a + b, 0) / 12;
    const n = Math.sqrt(v.reduce((a, b) => a + (b - m) * (b - m), 0));
    out.push(v.map((x) => (x - m) / n));
  }
  return out;
})();

export const OLETUS_PARAMETRIT = {
  sigmaMenneisyys: 6, sigmaTulevaisuus: 5, katkaisuSigma: 3,     // §3.2 (ohje 4 / 1,5; viritetty, ks. runs/liemi/viritys.mjs)
  painoAla: 0.08, painoYla: 0.30,                                    // §3.1 smoothstep-rajat
  kynnysR: 0.55, kynnysEro: 0.06, kynnysAika: 2.0,                   // §3.4
  painoRaja: 0.15,                                                   // §3.4 (osuus mediaanista)
  tauH: 6, tauMu: 4, painoAbs: 0.45,                                                 // §3 siirtymä
};

const VYOHYKKEET = {
  maa: { tauIn: 4, puoliintuminen: 12, Dmax: 0.85, kanavat: ['matala', 'keski_matala'] },
  puut: { tauIn: 2.5, puoliintuminen: 7, Dmax: 0.75, kanavat: ['keski'] },
  taivas: { tauIn: 1.5, puoliintuminen: 4, Dmax: 0.65, kanavat: ['korkea', 'kirkas'] },
};
export const VYOHYKENIMET = Object.keys(VYOHYKKEET);

// ------------------------------------------------------------------ laskenta
export function laskeLiemi({ kanava, fps = 30, kesto, hiljaisuudet = [], wowPoikkeukset = [], varmistetut = [], parametrit = {} }) {
  const P = { ...OLETUS_PARAMETRIT, ...parametrit };
  const nA = Math.floor(kesto * fps) + 1;                   // analyysiruudut (lähdetaajuus)
  const NN = Math.ceil(kesto * NASTA) + 2;

  // 1. paino ja chroma lähdetaajuudella
  const w = new Float32Array(nA);
  const ch = Array.from({ length: 12 }, () => new Float32Array(nA));
  for (let i = 0; i < nA; i++) {
    const t = i / fps;
    w[i] = smoothstep(P.painoAla, P.painoYla, kanava('orkesteri_taso', t)) * (1 - kanava('karheus', t));
    for (let c = 0; c < 12; c++) ch[c][i] = kanava('chroma_' + c, t);
  }

  // 2. ikkunan rajat hiljaisuuksiin: ruudun i ikkuna on [lo, hi]; hiljaisuuden sisällä tyhjä
  const hilj = hiljaisuudet.map((h) => [h.alku, h.loppu]).sort((a, b) => a[0] - b[0]);
  const lo = new Int32Array(nA), hi = new Int32Array(nA);
  {
    let k = 0, edellinenLoppu = -1;
    for (let i = 0; i < nA; i++) {
      const t = i / fps;
      while (k < hilj.length && hilj[k][1] < t) { edellinenLoppu = hilj[k][1]; k++; }
      if (k < hilj.length && hilj[k][0] <= t) { lo[i] = 1; hi[i] = 0; continue; }       // hiljaisuuden sisällä
      lo[i] = edellinenLoppu < 0 ? 0 : Math.min(nA - 1, Math.ceil(edellinenLoppu * fps));
      hi[i] = k < hilj.length ? Math.max(0, Math.floor(hilj[k][0] * fps)) : nA - 1;
    }
  }

  // 3. epäsymmetrinen Gauss -> chroma-summa -> 24 korrelaatiota
  const rAll = new Float32Array(nA * 24), Wsum = new Float32Array(nA);
  {
    const spM = P.sigmaMenneisyys * fps, spT = P.sigmaTulevaisuus * fps;
    const nM = Math.ceil(spM * P.katkaisuSigma), nT = Math.ceil(spT * P.katkaisuSigma);
    const gM = Float64Array.from({ length: nM + 1 }, (_, d) => Math.exp(-0.5 * (d / spM) * (d / spM)));
    const gT = Float64Array.from({ length: nT + 1 }, (_, d) => Math.exp(-0.5 * (d / spT) * (d / spT)));
    const sum = new Float64Array(12);
    for (let i = 0; i < nA; i++) {
      if (lo[i] > hi[i]) continue;
      sum.fill(0);
      let W = 0;
      const a = Math.max(lo[i], i - nM), b = Math.min(hi[i], i + nT);
      for (let j = a; j <= b; j++) {
        const g = (j <= i ? gM[i - j] : gT[j - i]) * w[j];
        if (g === 0) continue;
        W += g;
        for (let c = 0; c < 12; c++) sum[c] += g * ch[c][j];
      }
      Wsum[i] = W;
      if (W <= 1e-9) continue;
      const m = sum.reduce((x, y) => x + y, 0) / 12;
      let n2 = 0;
      for (let c = 0; c < 12; c++) n2 += (sum[c] - m) * (sum[c] - m);
      const n = Math.sqrt(n2);
      if (n < 1e-12) continue;
      for (let k = 0; k < 24; k++) {
        const pr = KK_PROFIILIT[k];
        let d = 0;
        for (let c = 0; c < 12; c++) d += (sum[c] - m) * pr[c];
        rAll[i * 24 + k] = d / n;
      }
    }
  }
  const painotJono = Array.from(Wsum).filter((x) => x > 1e-9).sort((x, y) => x - y);
  const painoMediaani = painotJono.length ? painotJono[painotJono.length >> 1] : 1;

  // 4. hystereesi
  const varm = varmistetut.map((v) => ({ alku: v.alku, loppu: v.loppu, k: typeof v.savellaji === 'number' ? v.savellaji : avainNimesta(v.savellaji), tau_h: v.tau_h, e_min: v.e_min, tau_imu: v.tau_imu }));
  const keyA = new Uint8Array(nA), rA = new Float32Array(nA), sA = new Float32Array(nA);
  {
    let cur = -1, pending = -1, pendingAlku = 0, rOut = 0;
    const alkuJono = [];
    for (let i = 0; i < nA; i++) {
      const t = i / fps;
      const vv = varm.find((v) => t >= v.alku && t < v.loppu);
      if (vv) {
        cur = vv.k; pending = -1;
        rOut = Math.max(rAll[i * 24 + cur], 0.85);
      } else if (Wsum[i] >= P.painoRaja * painoMediaani && Wsum[i] > 1e-9) {
        let best = 0, rb = -2;
        for (let k = 0; k < 24; k++) if (rAll[i * 24 + k] > rb) { rb = rAll[i * 24 + k]; best = k; }
        if (cur < 0) { cur = best; pending = -1; }
        const rc = rAll[i * 24 + cur];
        if (best !== cur && rb >= P.kynnysR && rb - rc >= P.kynnysEro) {
          if (pending !== best) { pending = best; pendingAlku = t; }
          if (t - pendingAlku >= P.kynnysAika) { cur = best; pending = -1; }
        } else pending = -1;
        rOut = rAll[i * 24 + cur];
      } else pending = -1;             // liian vähän painoa: sävellaji pidetään
      if (cur < 0) alkuJono.push(i);
      keyA[i] = Math.max(cur, 0); rA[i] = rOut;
    }
    // ennen ensimmäistä päätöstä: ensimmäisen päätetyn sävellajin arvo (ei painoa -> pidetään)
    if (alkuJono.length && alkuJono.length < nA) { const k0 = keyA[alkuJono[alkuJono.length - 1] + 1]; for (const i of alkuJono) keyA[i] = k0; }
    for (let i = 0; i < nA; i++) sA[i] = smoothstep(0.50, 0.85, rA[i]);
  }

  // 5. 120 Hz: sävellaji (askel), r, s (lineaarinen)
  const keyN = new Uint8Array(NN), rN = new Float32Array(NN), sN = new Float32Array(NN);
  for (let n = 0; n < NN; n++) {
    const x = clamp(n / NASTA * fps, 0, nA - 1.001), i = Math.floor(x), f = x - i;
    keyN[n] = keyA[Math.min(nA - 1, Math.round(x))];
    rN[n] = rA[i] * (1 - f) + rA[i + 1] * f;
    sN[n] = sA[i] * (1 - f) + sA[i + 1] * f;
  }

  // 6. liemen jousi (kriittisesti vaimennettu; tarkka diskretointi) ja moodi
  const wow = wowPoikkeukset.map((x) => ({ alku: x.alku, loppu: x.loppu, tau: x.tau_h }));
  const tauH = (t) => {
    let tau = P.tauH;
    for (const x of wow) if (t >= x.alku && t < x.loppu && x.tau < tau) tau = x.tau;
    for (const v of varm) if (v.tau_h && t >= v.alku && t < v.loppu && v.tau_h < tau) tau = v.tau_h;
    return tau;
  };
  const abA = new Float32Array(NN), abB = new Float32Array(NN), muN = new Float32Array(NN);
  {
    const dt = 1 / NASTA;
    let xa = 0, xb = 0, va = 0, vb = 0, mu = keyN[0] >= 12 ? 1 : 0, mv = 0;
    const kriit = (y, v, om) => {
      const e = Math.exp(-om * dt), q = v + om * y;
      return [(y + q * dt) * e, (v - om * q * dt) * e];
    };
    // varmistetulla välillä (tau_h annettu) liemi liikkuu napakoordinaateissa: sävy lyhintä reittiä, kroma erikseen (ei harmaan kautta)
    let polar = false, pc = 0, ph = 0, pvc = 0, pvh = 0, hLast = Math.atan2(AB_SAVELLUOKASTA[keyN[0] % 12][1], AB_SAVELLUOKASTA[keyN[0] % 12][0]);
    const wrap = (d) => { while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return d; };
    for (let n = 0; n < NN; n++) {
      const k = keyN[n], tg = AB_SAVELLUOKASTA[k % 12], tm = k >= 12 ? 1 : 0;
      const om = 1 / tauH(n * dt), omM = 1 / P.tauMu;
      const tn = n * dt, nyt = varm.some((v) => v.tau_h && tn >= v.alku && tn < v.loppu);
      if (nyt) {
        if (!polar) { pc = Math.hypot(xa, xb); if (pc >= 0.03) hLast = Math.atan2(xb, xa); ph = hLast; pvc = 0; pvh = 0; polar = true; }
        const Ct = Math.hypot(tg[0], tg[1]), Ht = Math.atan2(tg[1], tg[0]);
        let q1 = kriit(pc - Ct, pvc, om); pc = Ct + q1[0]; pvc = q1[1];
        q1 = kriit(wrap(ph - Ht), pvh, om); ph = Ht + q1[0]; pvh = q1[1];
        xa = pc * Math.cos(ph); xb = pc * Math.sin(ph); va = 0; vb = 0; hLast = ph;
      } else {
        polar = false;
        let r1 = kriit(xa - tg[0], va, om); xa = tg[0] + r1[0]; va = r1[1];
        r1 = kriit(xb - tg[1], vb, om); xb = tg[1] + r1[0]; vb = r1[1];
        if (Math.hypot(xa, xb) >= 0.03) hLast = Math.atan2(xb, xa);
      }
      let r1;
      r1 = kriit(mu - tm, mv, omM); mu = tm + r1[0]; mv = r1[1];
      abA[n] = xa; abB[n] = xb; muN[n] = clamp(mu, 0, 1);
    }
    // sävykulma: jäädytys kun kroma < 0,03 (kulma ei kierry harmaassa); muuten ab sellaisenaan
    const g0 = AB_SAVELLUOKASTA[keyN[0] % 12];
    let hh = Math.atan2(g0[1], g0[0]);
    for (let n = 0; n < NN; n++) {
      const C = Math.hypot(abA[n], abB[n]);
      if (C >= 0.03) hh = Math.atan2(abB[n], abA[n]);
      abA[n] = C * Math.cos(hh); abB[n] = C * Math.sin(hh);
    }
  }

  // 7. vyöhykkeet: D' = (e s/τ_in)(D_max − D) − (ln2/T½) D (1 − e);  ab_z' = (e s/τ_in)(ab_liemi − ab_z)
  const zonet = {};
  {
    const dt = 1 / NASTA;
    const portti = new Float32Array(NN);
    for (let n = 0; n < NN; n++) portti[n] = smoothstep(0.05, 0.25, kanava('orkesteri_taso', n * dt));
    // kaistaenergia: koko teoksen p10 -> 0, p90 -> 1, sitten ^1,6
    const norm = {};
    for (const kn of new Set(Object.values(VYOHYKKEET).flatMap((v) => v.kanavat))) {
      const arr = Float32Array.from({ length: nA }, (_, i) => kanava(kn, i / fps)).sort();
      norm[kn] = [arr[Math.floor(0.10 * (nA - 1))], arr[Math.floor(0.90 * (nA - 1))]];
    }
    const energia = (kn, t) => Math.pow(clamp((kanava(kn, t) - norm[kn][0]) / Math.max(norm[kn][1] - norm[kn][0], 1e-6), 0, 1), 1.6);
    const nimet = Object.keys(VYOHYKKEET);
    const abs = {}, osuus = {};
    for (const nimi of nimet) {
      abs[nimi] = new Float32Array(NN);
      for (let n = 0; n < NN; n++) { let e = 0; for (const kn of VYOHYKKEET[nimi].kanavat) e = Math.max(e, energia(kn, n * dt)); abs[nimi][n] = e; }
    }
    for (const nimi of nimet) {
      const o = new Float32Array(NN);
      for (let n = 0; n < NN; n++) { let sum = 1e-3; for (const m of nimet) sum += abs[m][n]; o[n] = abs[nimi][n] / sum; }
      const srt = Float32Array.from(o).sort(), p10 = srt[Math.floor(0.10 * (NN - 1))], p90 = srt[Math.floor(0.90 * (NN - 1))];
      for (let n = 0; n < NN; n++) o[n] = Math.pow(clamp((o[n] - p10) / Math.max(p90 - p10, 1e-6), 0, 1), 1.6);
      osuus[nimi] = o;
    }
    for (const [nimi, v] of Object.entries(VYOHYKKEET)) {
      const D = new Float32Array(NN), za = new Float32Array(NN), zb = new Float32Array(NN), E = new Float32Array(NN);
      let d = 0, a = 0, b = 0;
      const kh = Math.LN2 / v.puoliintuminen;
      for (let n = 0; n < NN; n++) {
        const t = n * dt;
        let e = (P.painoAbs * abs[nimi][n] + (1 - P.painoAbs) * osuus[nimi][n]) * portti[n];
        for (const vv of varm) if (vv.e_min && t >= vv.alku && t < vv.loppu && e < vv.e_min) e = vv.e_min;
        let tIn = v.tauIn;
        for (const vv of varm) if (vv.tau_imu && t >= vv.alku && t < vv.loppu) tIn = vv.tau_imu;
        const imu = (e * sN[n]) / tIn;
        const dD = imu * (v.Dmax - d) - kh * d * (1 - e) * (1 - e);
        const da = imu * (abA[n] - a), db = imu * (abB[n] - b);
        d = clamp(d + dD * dt, 0, v.Dmax); a += da * dt; b += db * dt;
        D[n] = d; za[n] = a; zb[n] = b; E[n] = e;
      }
      zonet[nimi] = { D, a: za, b: zb, e: E };
    }
  }

  // ------------------------------------------------------------ puhtaat aikafunktiot
  const nayte = (arr, t) => {
    const x = clamp(t * NASTA, 0, NN - 1.001), i = Math.floor(x), f = x - i;
    return arr[i] * (1 - f) + arr[i + 1] * f;
  };
  const askel = (arr, t) => arr[clamp(Math.round(t * NASTA), 0, NN - 1)];

  function liemi(t) {
    const k = askel(keyN, t);
    return { ab: [nayte(abA, t), nayte(abB, t)], mu: nayte(muN, t), savellaji: k, nimi: savellajiNimi(k), r: nayte(rN, t), s: nayte(sN, t) };
  }
  function vyohyke(nimi, t) {
    const z = zonet[nimi];
    if (!z) throw new Error('tuntematon vyöhyke: ' + nimi);
    return { D: nayte(z.D, t), ab: [nayte(z.a, t), nayte(z.b, t)] };
  }
  // pohjaOklab = [L, a, b]; kerroin = elementin imeytymiskerroin 0,8–1,2 (S.hash1); palauttaa lineaarisen sRGB:n
  function villa(pohjaOklab, nimi, t, kerroin = 1) {
    const z = vyohyke(nimi, t), D = clamp(z.D * kerroin, 0, 1), mu = nayte(muN, t);
    const L = pohjaOklab[0] - D * (0.05 + 0.13 * mu);
    return oklabToLinear([L, (1 - D) * pohjaOklab[1] + D * z.ab[0], (1 - D) * pohjaOklab[2] + D * z.ab[1]]);
  }
  function maalattu(pohjaOklab, nimi, t, kerroin = 1) {
    const z = vyohyke(nimi, t), k = 0.25 * clamp(z.D * kerroin, 0, 1);
    return oklabToLinear([pohjaOklab[0], (1 - k) * pohjaOklab[1] + k * z.ab[0], (1 - k) * pohjaOklab[2] + k * z.ab[1]]);
  }

  return {
    liemi, vyohyke, villa, maalattu, PALETTI, SILMUKKA,
    sarjat: { nasta: NASTA, n: NN, key: keyN, r: rN, s: sN, ab: [abA, abB], mu: muN, zonet, painoMediaani },
    analyysi: { fps, key: keyA, r: rA, W: Wsum, rAll },
    parametrit: P,
  };
}
