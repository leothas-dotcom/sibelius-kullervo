// kuula.js – Lasikuula (tyyliopas v5 §2.3, luonnos 7.1 runs/pallo/storyboard.md OPTIIKKA ja A): yhteinen koodi kaikille maailmoille.
//   KIMALLE (tuhansia litteitä hiutaleita, jatkuva virtaus, ravistus), HILE (maailman oma aine), SÄRÖ ja OPTIIKKA.
//   Lasi on kuvassa VAIN pallona esineenä ja siirtymissä (Niko 17.12. 19.53): sisäkuvissa ei lasia, kaarta eikä kupolia.
// Kaikki piirretään Canvas2D:llä kuvan koordinaateissa. Ei Math.randomia eikä Datea: hash + siemenet, kaikki on t:n puhdas funktio.
// Tyyli: litteät muodot, kova raja, valosävy + varjosävy (tyyliopas §5). Tuottaja kirjoittaa tämän tiedoston (yhteinen).
import { hash, clamp, lerp, smooth } from './kortti.js';

const PI = Math.PI, PI2 = Math.PI * 2;
const mod = (a, n) => ((a % n) + n) % n;

// ------------------------------------------------------------------------------------------------------------------
// Paletit (tyyliopas §3) ja hilelaji per kuula
// ------------------------------------------------------------------------------------------------------------------
export const KUULAT = {
  harju: {
    laji: 'harju', hile: ['siemen', 'siitepoly'], kaari: '#F2E2A4',
    vari: {
      kullanvihrea: '#B9B948', kullanvihreaValo: '#D8D66E', kullanvihreaVarjo: '#7E8B34',
      jarvi: '#3C86B6', jarviValo: '#6FB0D6', jarviVarjo: '#27618C',
      manty: '#1F4C34', mantyValo: '#2E6B49',
      taivas: '#F6E8B0', taivasYla: '#E9E6A8', aurinko: '#FFF6C8', aurinkoKehä: '#FBE08A',
      kaukoMetsa: '#7FAF9A', kaukoMetsa2: '#9CC2AC',
    },
  },
  sauna: {
    laji: 'sauna', hile: ['kipina', 'tuhka'], kaari: '#F0C890',
    vari: {
      tuli: '#F28A2E', liekki: '#FFC857', tuliYdin: '#FFE9A8', hirsi: '#7A4A2A', hirsiValo: '#A5683A', hirsiVarjo: '#3E2414',
      musta: '#0A090C', jarvi: '#0B0C12', jarviHeijastus: '#8A4A1E',
      taivas: '#2A2142', taivasHorisontti: '#51435A', kipina: '#F28A2E', tuhka: '#8A8A90',
    },
  },
  tunturi: {
    laji: 'tunturi', hile: ['lehti'], kaari: '#E8C78A',
    vari: {
      ruska: '#DA7A22', ruskaValo: '#F0A446', ruskaVarjo: '#A24E18', ruoste: '#9A4A1C',
      jakala: '#EFE8D2', jakalaVarjo: '#C4BCA4',
      meripihka: '#E7B25C', meripihkaKirkas: '#FFD27A',
      sininen: '#5F82B4', sininenVaalea: '#9DB4D6', sininenKaukana: '#7C9CC8',
      taivasYla: '#9FB9DA', taivasAla: '#F2CC8C',
    },
  },
  pysakki: {
    laji: 'pysakki', hile: ['sade'], kaari: '#DDE8F5',
    vari: {
      yo: '#0B1220', yoSininen: '#16243A', markaHarmaa: '#5A6573', markaHarmaaVaalea: '#8794A4',
      ikkunanKeltainen: '#F2C25B', lamppu: '#EAF2FF', sade: '#DDE8F5', kuu: '#D6DEE8',
    },
  },
};

// ------------------------------------------------------------------------------------------------------------------
// Värityökalut
// ------------------------------------------------------------------------------------------------------------------
const rgbOf = (h) => { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
const sekoita = (a, b, k) => {
  const A = rgbOf(a), B = rgbOf(b);
  return `rgb(${Math.round(lerp(A[0], B[0], k))},${Math.round(lerp(A[1], B[1], k))},${Math.round(lerp(A[2], B[2], k))})`;
};
const ellipsi = (c, x, y, rx, ry, a = 0) => c.ellipse(x, y, Math.max(rx, 0.01), Math.max(ry, 0.01), a, 0, PI2);

// ------------------------------------------------------------------------------------------------------------------
// Musiikkitila hileelle (muistetaan S:n mukaan): kaikki kanavat inertialla, ei nykiviä hyppyjä
// ------------------------------------------------------------------------------------------------------------------
const _tilat = new WeakMap();
function musiikki(S) {
  if (!S) return { aan: () => 0.5, ph: (t) => t, kork: () => 0.5 };
  let m = _tilat.get(S);
  if (m) return m;
  const luku = (n, t) => { try { return S.kanava(n, t); } catch (e) { return 0; } };
  const aan = S.pehmea('orkesteri_aanekkyys', 0.2, 1.5);
  // vaihe: tempon integraali (S.voima, massa + kitka); nopeus ~ tempo/100 -> vaihe kulkee suunnilleen sekunteina 100 bpm:ssä
  const tv = S.voima('tempo', { massa: 3, kitka: 1.5, kerroin: 0.015 });
  const nF = (t) => { const f = luku('melodia_f0', t), l = luku('melodia_luotettavuus', t); return f > 20 && l > 0.35 ? f * l : 0; };
  const dF = (t) => { const f = luku('melodia_f0', t), l = luku('melodia_luotettavuus', t); return f > 20 && l > 0.35 ? l : 0; };
  const num = S.pehmea(nF, 1.0, 1.0), den = S.pehmea(dF, 1.0, 1.0);
  m = {
    aan: (t) => clamp(aan(t), 0, 1),
    ph: (t) => tv.paikka(t),
    kork: (t) => { const d = den(t); if (d < 0.005) return 0.5; const r = clamp((num(t) / d - 55) / 40, 0, 1); return 0.5 + (r - 0.5) * smooth(0.01, 0.08, d); },
  };
  _tilat.set(S, m);
  return m;
}

// ------------------------------------------------------------------------------------------------------------------
// HILE
// ------------------------------------------------------------------------------------------------------------------
// Keskimääräinen pinta-ala per hiukkanen (px² @ mittakaava 1): peiton 12 % -yläraja lasketaan tästä.
const ALA = { koivunsiemen: 60, siemen: 120, siitepoly: 12, kipina: 22, tuhka: 70, lehti: 230, lumi: 40, sade: 90, lasipoly: 30, hoyhen: 150 };
const VARIT = {
  koivunsiemen: { siipi: '#F1E6C8', siipiV: '#CDB98E', runko: '#C4A46E', runkoV: '#9A7C48' },
  siemen: { runko: '#9A6E3E', siipi: '#E6CC9C', siipiV: '#B89258' },
  siitepoly: { valo: '#F6D45A', varjo: '#B8862B' },
  tuhka: { valo: '#B4B4B9', varjo: '#6C6C72' },
  lehti: { valo: '#F0A446', pohja: '#D9782B', varjo: '#A24E18', suoni: '#8A4216' },
  lumi: { valo: '#F4F8FC', varjo: '#A9BDD6' },
  sade: { valo: '#E6EEF8', varjo: '#9FB2C8' },
  lasipoly: { valo: '#E4F2F8', varjo: '#8FB4C6' },
  hoyhen: { valo: '#F2ECDD', varjo: '#B9AE98' },
};
const KIPINA = ['#FFB43C', '#F59A2B', '#D9922B', '#6A5A4A', '#4A433E'];   // oranssi -> meripihka -> tumma ruskeanharmaa tuhka (ei punaista, tyyliopas 8)

// Yhden hiukkasen rata ajan T funktiona. Palauttaa {x, y, a (kulma), u (elinkaari 0..1), vx, vy}.
function rata(laji, i, T, g) {
  const { siemen, W, H, x0, y0, m, mitt, leiju } = g;
  const q = (k) => hash(siemen * 131.7 + i * 7.13 + k * 3.31);
  const r1 = q(1), r2 = q(2), r3 = q(3), r4 = q(4), r5 = q(5);
  const ph = m.ph(T);
  const lift = (m.kork(T) - 0.5) * H * 0.2;                        // melodian korkeus nostaa koko parven
  // nesteliike: hidas laskeutuminen + silmukat + rajattu sivuheilahdus (ei vaakatuulta)
  const neste = () => {
    const marg = 40 * mitt, cyc = H + 2 * marg;
    const sink = H * (0.012 + 0.03 * r1);
    const w = (0.35 + 0.6 * r3) * (r4 < 0.5 ? -1 : 1), R = (12 + 30 * r3) * mitt, a = r5 * PI2 + w * ph;
    let cy = y0 - marg + mod(r2 * cyc + sink * ph, cyc);
    let bx = x0 + W * (0.04 + 0.92 * hash(siemen + i * 1.37)) + W * 0.025 * Math.sin(ph * 0.11 + r3 * 9);
    if (laji === 'kipina' && g.lahde) {
      // jokainen kipinä omalla kaarellaan: nousee, kaartuu sivulle (suunta ja voimakkuus satunnaisia) ja hajoaa; ei yhteistä pystyriviä
      const [lx, ly, lw] = g.lahde, u = mod(ph * 0.05 * (0.6 + 0.8 * r1) + r2, 1);
      const kork = Math.max(60, ly - y0) * (0.3 + 0.7 * r1), SW = Math.min(W, 700), dir = r4 < 0.5 ? -1 : 1, aja = SW * (0.1 + 0.5 * r5);
      const pos = (v) => { const n = 1 - Math.pow(1 - clamp(v, 0, 1), 1.5); return [lx + (r3 - 0.5) * lw * (1 - 0.5 * n) + dir * aja * Math.pow(n, 1.7) + SW * 0.07 * (r2 - 0.5) * Math.sin(PI2 * (n * 1.1 + r3)) * n, ly - kork * n - 0.12 * kork * n * n * (r3 - 0.5), n]; };
      const P0 = pos(u), P1 = pos(u - 0.05), tx = P1[0] - P0[0], ty = P1[1] - P0[1];
      return { x: P0[0], y: P0[1], a: Math.atan2(-tx, ty), u, vx: 0, vy: -1, hv: (1 - 0.7 * P0[2]) * smooth(0, 0.04, u), kr: dir };
    }
    if (laji === 'kipina') {
      const u = mod(ph * 0.05 * (0.6 + 0.8 * r1) + r2, 1);
      const uu = Math.min(u / 0.72, 1);
      const nous = 1 - Math.pow(1 - uu, 1.6);
      const lask = smooth(0.72, 1, u);
      const ox = x0 + W * (0.2 + 0.6 * r3);
      const x = ox + W * 0.05 * Math.sin(PI2 * (u * 1.25 + r4)) + W * 0.16 * (r5 - 0.5) * nous;
      const y = y0 + H * 0.97 - H * 0.88 * nous + H * 0.1 * lask - lift * 0.5;
      return { x, y, a: 0, u, vx: 0, vy: -1 };
    }
    if (laji === 'siitepoly' || laji === 'siemen' || laji === 'koivunsiemen' || laji === 'tuhka' || laji === 'lehti' || laji === 'lumi' || laji === 'lasipoly' || laji === 'hoyhen' || laji === 'sade') {
      return { x: bx + R * Math.cos(a), y: cy + R * 0.75 * Math.sin(a) - lift, a: a + (r1 - 0.5) * 3, u: 0, vx: 0, vy: 1, rot: ph * (0.4 + 0.5 * r2) + r1 * 6 };
    }
    return { x: bx, y: cy, a: 0, u: 0, vx: 0, vy: 1 };
  };
  const sade = () => {
    const v = (700 + 500 * r3) * mitt, Hc = H + 140 * mitt;
    const y = y0 - 70 * mitt + mod(r2 * Hc + v * T, Hc);
    const x = x0 + mod(r1 * W + 0.05 * (y - y0), W);
    return { x, y, a: 0, u: 0, vx: 0.05, vy: 1 };
  };
  if (laji === 'kipina') return neste();
  if (leiju >= 0.999) return neste();
  if (laji === 'sade' || laji === 'lumi' || laji === 'lasipoly') {
    const A = sade(), B = neste();
    return { ...B, x: lerp(A.x, B.x, leiju), y: lerp(A.y, B.y, leiju), a: lerp(0, B.a, leiju) };
  }
  return neste();
}

function piirraHiukkanen(c, laji, p, size, vari, a, glint, g) {
  c.save();
  c.globalAlpha = clamp(a, 0, 1);
  c.translate(p.x, p.y);
  const s = size;
  if (laji === 'koivunsiemen') {
    // koivun siemen: pieni vaaleanruskea siemen ja sen molemmin puolin kaksi läpikuultamatonta vaaleaa siipeä; kieppuu (leveys kutistuu kun kääntyy reunalleen)
    const V = VARIT.koivunsiemen, w = 0.35 + 0.65 * Math.abs(Math.cos(p.rot || 0));
    c.rotate(p.a); c.scale(w, 1);
    [-1, 1].forEach((d) => {
      c.fillStyle = V.siipiV; c.strokeStyle = '#6E5530'; c.lineWidth = Math.max(0.7, 0.35 * s); c.beginPath(); ellipsi(c, d * 3.1 * s, 0.25 * s, 2.9 * s, 3.5 * s, d * 0.25); c.fill(); c.stroke();
      c.fillStyle = V.siipi; c.beginPath(); ellipsi(c, d * 3.0 * s, -0.1 * s, 2.5 * s, 3.1 * s, d * 0.25); c.fill();
    });
    c.fillStyle = V.runkoV; c.beginPath(); ellipsi(c, 0, 0.3 * s, 1.5 * s, 2.5 * s); c.fill();
    c.fillStyle = V.runko; c.beginPath(); ellipsi(c, -0.2 * s, 0, 1.1 * s, 2.1 * s); c.fill();
  } else if (laji === 'siemen') {
    // yksinkertainen vaaleanruskea siivekäs pähkinä (vaahteran lento): pieni pähkinä ja yksi pitkä siipi, ei koi
    const V = VARIT.siemen;
    c.rotate(p.a);
    c.fillStyle = V.siipiV; c.beginPath(); c.moveTo(-0.6 * s, 0); c.bezierCurveTo(-3.6 * s, -4 * s, -3.2 * s, -10 * s, 0.8 * s, -12.5 * s); c.bezierCurveTo(3.6 * s, -9 * s, 2.4 * s, -3 * s, 0.6 * s, 0); c.closePath(); c.fill();
    c.fillStyle = V.siipi; c.beginPath(); c.moveTo(-0.2 * s, -0.5 * s); c.bezierCurveTo(-2.4 * s, -4 * s, -2.1 * s, -9 * s, 0.7 * s, -11.5 * s); c.bezierCurveTo(1.6 * s, -8 * s, 1.2 * s, -3 * s, 0.4 * s, -0.5 * s); c.closePath(); c.fill();
    c.fillStyle = V.runko; c.beginPath(); ellipsi(c, 0, 1.2 * s, 2.1 * s, 2.5 * s); c.fill();
  } else if (laji === 'siitepoly') {
    const V = VARIT.siitepoly;
    c.fillStyle = V.varjo; c.beginPath(); ellipsi(c, 0.5 * s, 0.5 * s, 1.9 * s, 1.9 * s); c.fill();
    c.fillStyle = V.valo; c.beginPath(); ellipsi(c, -0.2 * s, -0.2 * s, 1.4 * s, 1.4 * s); c.fill();
  } else if (laji === 'kipina') {
    const u = p.u, k = u * 4, ix = Math.min(3, Math.floor(k)), col = sekoita(KIPINA[ix], KIPINA[ix + 1], k - ix);
    const sz = s * 0.85 * (1.0 - 0.45 * smooth(0.5, 1, u));
    c.rotate(p.a || 0);                                       // +y osoittaa hännän suuntaan (alas, tai radan taakse)
    if (u < 0.65) {   // lyhyt, kaareva, hehkuva häntä pään takana: kirkas ja kapeneva (ei tumma kolmio)
      const tl = 12 * sz, tw = 1.3 * sz, kr = (p.kr || 1) * 2.2 * sz, hot = sekoita(col, '#FFD070', 0.45);
      c.fillStyle = hot; c.beginPath(); c.moveTo(-tw, 0); c.quadraticCurveTo(-0.4 * tw + kr, 0.55 * tl, kr * 1.4, tl); c.quadraticCurveTo(0.9 * tw + kr, 0.5 * tl, tw, 0); c.closePath(); c.fill();
    }
    c.globalAlpha *= 0.3; c.fillStyle = col; c.beginPath(); ellipsi(c, 0, 0, 3.2 * sz, 3.2 * sz); c.fill(); c.globalAlpha = clamp(a, 0, 1);
    c.fillStyle = col; c.beginPath(); ellipsi(c, 0, 0, 1.8 * sz, 1.8 * sz); c.fill();
    c.fillStyle = '#FFE9A8'; c.beginPath(); ellipsi(c, -0.2 * sz, -0.3 * sz, 0.9 * sz, 0.9 * sz); c.fill();
  } else if (laji === 'tuhka') {
    const V = VARIT.tuhka, fl = 0.4 + 0.6 * Math.abs(Math.cos(p.rot || 0));   // pehmeä vaalean harmaa soikio, kääntyy hitaasti
    c.rotate(p.a * 0.3);
    c.fillStyle = V.varjo; c.beginPath(); ellipsi(c, 0.5 * s, 0.4 * s, 4.2 * s, 2.7 * s * fl); c.fill();
    c.fillStyle = V.valo; c.beginPath(); ellipsi(c, -0.2 * s, -0.2 * s, 3.5 * s, 2.0 * s * fl); c.fill();
  } else if (laji === 'lehti') {
    const V = VARIT.lehti, f = Math.cos(p.rot), af = Math.max(0.3, Math.abs(f));
    const ry = Math.max(1.6, 5.2 * s * af);                 // paksuus vähintään noin 3 px: reunasta nähty lehti ei muutu viivaksi
    c.rotate(p.a * 0.5);
    c.fillStyle = f > 0 ? V.pohja : V.varjo; c.beginPath(); ellipsi(c, 0, 0, 11 * s, ry); c.fill();
    if (f > 0 && ry > 3) { c.fillStyle = V.valo; c.beginPath(); ellipsi(c, -1.5 * s, -0.25 * ry, 8.4 * s, 0.45 * ry); c.fill(); }
    if (ry > 3.6) { c.strokeStyle = V.suoni; c.lineWidth = Math.max(0.6, 0.9 * s); c.beginPath(); c.moveTo(-9 * s, 0); c.lineTo(8 * s, 0); c.stroke(); }
  } else if (laji === 'lumi') {
    const V = VARIT.lumi;
    c.fillStyle = V.varjo; c.beginPath(); ellipsi(c, 0.4 * s, 0.4 * s, 2.6 * s, 2.6 * s); c.fill();
    c.fillStyle = V.valo; c.beginPath(); ellipsi(c, -0.2 * s, -0.2 * s, 2.1 * s, 2.1 * s); c.fill();
  } else if (laji === 'sade') {
    const V = VARIT.sade;
    // viiru: pituus leijusta ja pysähdyksestä (sade -> pisara)
    const len = (34 + 30 * hash(p.i * 1.9)) * g.mitt * lerp(lerp(1, 0.18, g.leiju), 0.12, g.pysahdys);
    const w = Math.max(1.1, 1.9 * g.mitt);
    c.strokeStyle = V.valo; c.lineCap = 'round'; c.lineWidth = w;
    c.beginPath(); c.moveTo(0, 0); c.lineTo(-0.05 * len, -len); c.stroke();
    c.fillStyle = V.valo; c.beginPath(); ellipsi(c, 0, 0, w * 0.9, w * 1.15); c.fill();
  } else if (laji === 'lasipoly') {
    const V = VARIT.lasipoly;
    c.rotate(p.a);
    c.fillStyle = V.varjo; c.beginPath(); c.moveTo(-3.2 * s, 1.6 * s); c.lineTo(0.4 * s, -3.2 * s); c.lineTo(3.4 * s, 2 * s); c.closePath(); c.fill();
    c.fillStyle = V.valo; c.beginPath(); c.moveTo(-2.6 * s, 1 * s); c.lineTo(0.2 * s, -2.6 * s); c.lineTo(1.4 * s, 0.6 * s); c.closePath(); c.fill();
  } else if (laji === 'hoyhen') {
    const V = VARIT.hoyhen;
    c.rotate(p.a);
    c.fillStyle = V.varjo; c.beginPath(); ellipsi(c, 0, 0, 9 * s, 2.6 * s); c.fill();
    c.fillStyle = V.valo; c.beginPath(); ellipsi(c, -0.5 * s, -0.5 * s, 8 * s, 1.7 * s); c.fill();
    c.strokeStyle = V.varjo; c.lineWidth = Math.max(0.6, 0.7 * s); c.beginPath(); c.moveTo(-10 * s, 0); c.lineTo(9 * s, 0); c.stroke();
  }
  // kimallus: pieni kova nelisakarainen tähti, vain valossa
  if (glint > 0.35 && laji !== 'sade' && laji !== 'lehti' && laji !== 'koivunsiemen') {
    const L = (laji === 'siitepoly' ? 3.4 : 4.6) * s * glint;
    c.globalAlpha = clamp(a * glint, 0, 1);
    c.fillStyle = '#FFFBE8';
    c.beginPath(); c.moveTo(0, -L); c.lineTo(L * 0.22, 0); c.lineTo(0, L); c.lineTo(-L * 0.22, 0); c.closePath(); c.fill();
    c.beginPath(); c.moveTo(-L, 0); c.lineTo(0, L * 0.22); c.lineTo(L, 0); c.lineTo(0, -L * 0.22); c.closePath(); c.fill();
  } else if (glint > 0.35 && laji === 'sade') {
    c.globalAlpha = clamp(a * glint, 0, 1); c.fillStyle = '#FFFFFF'; c.beginPath(); ellipsi(c, 0, 0, 1.5 * g.mitt, 1.5 * g.mitt); c.fill();
  }
  c.restore();
}

export function hile(c, o = {}) {
  const { t = 0, S, laji = 'siemen', alue = [0, 0, 1920, 1080], maara = 60, siemen = 1, leiju = 1, pysahdys = 0, valo, vapaa = [], mittakaava = 1, tPysahdys, lahde } = o;
  const [x0, y0, x1, y1] = alue, W = x1 - x0, H = y1 - y0;
  if (W <= 0 || H <= 0) return;
  let m = musiikki(S);
  const mitt = mittakaava;
  const yhteinen = o.virtaus !== undefined;                       // sama neste kuin kimalle(): yhteinen virtausvaihe, rulla-silmukka ja ravistus
  const phiY = yhteinen ? nesteTila(t, { S, virtaus: o.virtaus, ravistukset: o.ravistukset || [] }).phi : 0;
  // peiton yläraja 12 % alueesta
  const kork = ALA[laji] || 60;
  const n = Math.max(0, Math.min(Math.floor(maara), Math.floor((0.12 * W * H) / (kork * mitt * mitt))));
  const tiheys = 0.3 + 0.7 * m.aan(t);                          // äänekkyys -> näkyvien osuus (liukuva, ei hyppyjä)
  const g = { siemen, W, H, x0, y0, m, mitt, leiju, pysahdys, lahde };
  const tF = tPysahdys === undefined ? t : tPysahdys;
  c.save();
  c.beginPath(); c.rect(x0, y0, W, H); c.clip();
  for (let i = 0; i < n; i++) {
    const q = hash(siemen * 17.3 + i * 2.17 + 0.4);
    const nak = smooth(q - 0.06, q + 0.0001 + 0.06, tiheys);   // jokaisella oma kynnys; liuku 0..1
    if (nak < 0.02) continue;
    let p = rata(laji, i, t, g);
    let uy = 0.5;
    if (yhteinen) {
      const r = rulla(i, siemen, o.alue || alue, phiY);
      p = { ...p, x: r.x, y: r.y, rot: (p.rot || 0) + phiY * (1.2 + hash(i * 1.7)), a: p.a + phiY * 0.3 };
      uy = r.u;
    }
    if (pysahdys > 0) {
      const pf = rata(laji, i, tF, g);
      p = { ...p, x: lerp(p.x, pf.x, pysahdys), y: lerp(p.y, pf.y, pysahdys) };
    }
    p.i = i;
    if (o.ravistukset && o.ravistukset.length) {
      const gg = { x0, y0, W, H, TAU: NESTE_VAKIO.TAU, LASKU: NESTE_VAKIO.LASKU, amp: NESTE_VAKIO.AMP * (H / 1080) };
      const sh = ravistusSiirto(p.x, p.y, i, t, o.ravistukset, [], gg, 1, { a: q, b: hash(i * 3.7 + siemen), sg: 1 });
      p.x += sh[0]; p.y += sh[1]; p.a += sh[2] * 0.3; if (p.rot !== undefined) p.rot += sh[2];
    }
    if (p.x < x0 - 30 || p.x > x1 + 30 || p.y < y0 - 60 || p.y > y1 + 30) continue;
    // vapaat ympyrät (kasvot, cue-kohta): ei hiukkasia, reunalla häivytys
    let vap = 1;
    for (const [fx, fy, fr] of vapaa) { const d = Math.hypot(p.x - fx, p.y - fy); vap = Math.min(vap, smooth(fr, fr * 1.25 + 8, d)); }
    if (vap < 0.02) continue;
    const lv = valo ? clamp(valo(p.x, p.y), 0, 1) : 1;
    let a = smooth(0.04, 0.45, lv) * nak * vap * (yhteinen ? smooth(0, 0.07, uy) * smooth(1, 0.93, uy) : 1);
    if (laji === 'kipina') a *= (1 - smooth(0.88, 1, p.u) * 0.9) * (p.hv === undefined ? 1 : p.hv);
    if (a < 0.03) continue;
    const kok = (0.7 + 0.6 * hash(i * 5.1 + siemen)) * mitt;
    const gl = lv > 0.5 ? Math.pow(Math.max(0, Math.sin(PI2 * (m.ph(t) * 0.22 * (0.5 + hash(i * 3.3 + 1)) + hash(i * 8.1)))), 10) * lv : 0;
    piirraHiukkanen(c, laji, p, kok, VARIT[laji], a, gl, g);
  }
  c.restore();
}

// ------------------------------------------------------------------------------------------------------------------
// NESTE JA KIMALLE: hölskytettävän lasikuulan kimalle (satoja litteitä hiutaleita, jatkuva virtaus, ravistus)
// ------------------------------------------------------------------------------------------------------------------
// Kaikki hiutaleen tila on t:n suljettu funktio (ei tilaa ruutujen välillä, ei Math.randomia):
//  - virtausvaihe PHI(t) = V * (0.35 t + 0.4 tempo-integraali + 0.8 äänekkyys-integraali (S.voima)) + ravistusten lisäys (suljettu muoto);
//    jokainen hiutale kiertää hitaasti suurta konvektiosilmukkaa (keskeltä ylös, reunoilta alas: kaksi vastakkain pyörivää rullaa)
//    + pientä pyörrettä + vajoaa hitaasti (vaihtuu reunoilla näkymättömänä).
//  - ravistus tk: pyörteinen impulssi v0(x,y), siirtymä v0*TAU*(1-exp(-dt/TAU)) * exp(-dt/LASKU): nopeus vaimenee nesteen vastuksella
//    (TAU ~1,4 s -> myrsky 3-6 s), minkä jälkeen hiutaleet palaavat hitaasti lepoon (LASKU ~9 s = "laskeutuu hitaasti"). Myös
//    pyöriminen saa potkun (hiutaleet välähtelevät myrskyssä) ja virtaus kiihtyy.
//  - kimallus: hiutaleen normaali n kiertyy kahden oman akselin ympäri; |n.H| (H = valon ja kameran puolikulma) > ~0,95 = lyhyt terävä välähdys.
const _kimStatic = new Map();
const _norm3 = (v) => { const l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; };
const _rod = (n, k, th) => {   // Rodrigues: n kierretään yksikköakselin k ympäri kulman th verran
  const c = Math.cos(th), s = Math.sin(th), d = k[0] * n[0] + k[1] * n[1] + k[2] * n[2];
  return [
    n[0] * c + (k[1] * n[2] - k[2] * n[1]) * s + k[0] * d * (1 - c),
    n[1] * c + (k[2] * n[0] - k[0] * n[2]) * s + k[1] * d * (1 - c),
    n[2] * c + (k[0] * n[1] - k[1] * n[0]) * s + k[2] * d * (1 - c),
  ];
};
const _sfaari = (a, b) => { const z = 1 - 2 * a, r = Math.sqrt(Math.max(0, 1 - z * z)), f = PI2 * b; return [r * Math.cos(f), r * Math.sin(f), z]; };

const NESTE_VAKIO = { TAU: 0.9, LASKU: 9, TAUS: 3.2, AMP: 1000 };

// Nesteen yhteinen vaihe PHI(t) (kokonaisvirtauksen kulkema matka, yksikkö ~ sekunti normaalivirtauksessa) ja myrskyn voimakkuus
export function nesteTila(t, o = {}) {
  const { S, virtaus = 0.7, ravistukset = [], vastus = NESTE_VAKIO.TAU } = o;
  let phi = 0;
  if (S) {
    const m = musiikki(S);
    const lv = _nesteVoima.get(S) || (_nesteVoima.set(S, S.voima('orkesteri_aanekkyys', { massa: 2, kitka: 1, kerroin: 0.5 })), _nesteVoima.get(S));
    phi = virtaus * (0.35 * t + 0.4 * m.ph(t) + 0.8 * lv.paikka(t));
  } else phi = virtaus * t;
  let myrsky = 0;
  for (const tk of ravistukset) {
    const dt = t - tk;
    if (dt < 0) continue;
    myrsky += Math.exp(-dt / NESTE_VAKIO.TAUS);
    phi += virtaus * 3.0 * NESTE_VAKIO.TAUS * (1 - Math.exp(-dt / NESTE_VAKIO.TAUS));   // virtaus kiihtyy ravistuksesta (suljettu integraali)
  }
  return { phi, myrsky, spinExtra: (dt) => 0 };
}
const _nesteVoima = new WeakMap();

// Ravistuksen siirtymä pisteelle (x,y): summa yli ravistusten. s = syvyyskerroin, r = hiutaleen oma satunnaisluku-olio.
function ravistusSiirto(x, y, i, t, ravistukset, voimat, g, s, rr) {
  let sx = 0, sy = 0, spin = 0, nx = 0, ny = 0;
  const { TAU, LASKU } = g;
  for (let k = 0; k < ravistukset.length; k++) {
    const dt = t - ravistukset[k];
    if (dt < 0) continue;
    const A = (voimat[k] ?? 1) * g.amp * s;
    const hk = hash(k * 91.7 + 3.3);
    // kaksi vastakkain pyörivää pyörrettä (ylös keskeltä, alas reunoilta) + hiutaleen oma suunta + nosto ylös
    const c1x = g.x0 + g.W * (0.3 + 0.1 * hash(k * 5.1)), c2x = g.x0 + g.W * (0.7 - 0.1 * hash(k * 7.7)), cy = g.y0 + g.H * (0.45 + 0.1 * hk);
    const R0 = 0.4 * g.H;
    const a1x = y - cy, a1y = -(x - c1x), l1 = Math.hypot(a1x, a1y) + R0;      // pyörre 1 (vastapäivään)
    const a2x = -(y - cy), a2y = x - c2x, l2 = Math.hypot(a2x, a2y) + R0;      // pyörre 2 (myötäpäivään)
    const w1 = Math.exp(-Math.hypot(x - c1x, y - cy) / (0.55 * g.H)), w2 = Math.exp(-Math.hypot(x - c2x, y - cy) / (0.55 * g.H));
    let vx = (a1x / l1) * w1 * 1.7 + (a2x / l2) * w2 * 1.7, vy = (a1y / l1) * w1 * 1.7 + (a2y / l2) * w2 * 1.7;
    const ang = PI2 * (rr.a + 0.37 * k), mag = 0.45 + 0.7 * rr.b;
    vx += 0.3 * mag * Math.cos(ang); vy += 0.3 * mag * Math.sin(ang) - 0.22 * (0.4 + 0.6 * rr.b);   // oma suunta + nosto
    const f = TAU * (1 - Math.exp(-dt / TAU)) * Math.exp(-dt / LASKU);
    sx += vx * A * f; sy += vy * A * f;
    const df = Math.exp(-dt / TAU) * Math.exp(-dt / LASKU) - TAU * (1 - Math.exp(-dt / TAU)) * Math.exp(-dt / LASKU) / LASKU;
    nx += vx * A * df; ny += vy * A * df;
    spin += (36 + 24 * rr.b) * (rr.sg) * TAU * (1 - Math.exp(-dt / TAU)) * s;           // pyörimispotku (rad), kasvaa ja tasaantuu
  }
  return [sx, sy, spin, nx, ny];
}

// Kimalteen rullavirtaus yhdelle hiukkaselle i (sama kaava kuin kimalle): suuri silmukka + pieni pyörre + vajoaminen. Palauttaa {x, y, u}.
function rulla(i, siemen, alue, phi) {
  const [x0, y0, x1, y1] = alue, W = x1 - x0, H = y1 - y0;
  const q = (k) => hash(siemen * 53.7 + i * 5.13 + k * 2.31);
  const puoli = q(3) < 0.5 ? -1 : 1, rho = Math.min(1.0, 0.05 + 0.97 * Math.sqrt(q(4)));
  const th = PI2 * q(13) + puoli * (0.09 + 0.11 * q(14)) * phi, pe = PI2 * q(18), we = (0.55 + 1.3 * q(16)) * (q(17) < 0.5 ? -1 : 1), Re = 20 + 30 * q(15);
  const cyc = 0.32 * H, u = ((((q(20) * cyc + (5 + 11 * q(19)) * phi) % cyc) + cyc) % cyc) / cyc;
  return {
    x: x0 + W * (puoli < 0 ? 0.27 : 0.73) + rho * W * 0.27 * Math.cos(th) + Re * Math.cos(pe + we * phi),
    y: y0 + H * 0.52 + rho * H * 0.43 * Math.sin(th) + Re * 0.8 * Math.sin(pe + we * phi) + (u - 0.5) * cyc, u,
  };
}

function kimStatic(n, siemen, alue, mitt) {
  const [x0, y0, x1, y1] = alue;
  const avain = `${n}|${siemen}|${x0}|${y0}|${x1}|${y1}|${mitt}`;
  let L = _kimStatic.get(avain);
  if (L) return L;
  const W = x1 - x0, H = y1 - y0;
  L = [];
  for (let i = 0; i < n; i++) {
    const q = (k) => hash(siemen * 131.7 + i * 7.13 + k * 3.31);
    const rc = q(1);
    const kl = rc < 0.02 ? 2 : rc < 0.52 ? 0 : 1;                  // 0 kaukana, 1 keskellä, 2 aivan edessä
    const r = q(2);
    const koko = kl === 0 ? 2.3 + 1.4 * r : kl === 1 ? 4.2 + 3.4 * r + 5 * Math.pow(r, 6) : 10 + 9 * r;   // keskiluokassa harva iso levy (muoto ja välähdys luettavissa)   // säde 1080p-px (halkaisija ~4,6-7 / 7,6-13 / 20-38)
    const puoli = q(3) < 0.5 ? -1 : 1;
    const rho = Math.min(1.0, 0.05 + 0.97 * Math.sqrt(q(4)));
    const sf = kl === 0 ? 0.65 : kl === 1 ? 1 : 1.7;               // syvyys: liikeen mittakaava (parallaksi)
    const a1 = _norm3(_sfaari(q(5), q(6))), a2 = _norm3(_sfaari(q(7), q(8))), n0 = _norm3(_sfaari(q(9), q(10)));
    L.push({
      kl, koko: koko * mitt, sf,
      cx: x0 + W * (puoli < 0 ? 0.27 : 0.73), cy: y0 + H * 0.52,
      Rx: rho * W * 0.27 * (0.92 + 0.16 * q(11)) * (kl === 2 ? 0.8 : 1), Ry: rho * H * 0.43 * (0.92 + 0.16 * q(12)),
      th0: PI2 * q(13), wb: puoli * (0.09 + 0.11 * q(14)) * (kl === 0 ? 0.8 : kl === 2 ? 1.25 : 1),
      Re: (9 + 26 * q(15)) * mitt * sf, we: (0.55 + 1.3 * q(16)) * (q(17) < 0.5 ? -1 : 1), pe: PI2 * q(18),
      vs: (5 + 11 * q(19)) * mitt * sf, us0: q(20), cyc: 0.32 * H,
      a1, a2, n0, w1: (1.8 + 3.2 * q(21)) * (q(22) < 0.5 ? -1 : 1), w2: (0.6 + 1.6 * q(23)) * (q(24) < 0.5 ? -1 : 1), p1: PI2 * q(25), p2: PI2 * q(26),
      psi: PI2 * q(27), wpsi: (q(28) - 0.5) * 2.4,
      tumma: 62 + 34 * q(29), tint: q(30), tahti: q(31), ph: q(32), nv: 5 + Math.floor(q(33) * 2.99),
      rr: { a: q(34), b: q(35), sg: q(36) < 0.5 ? -1 : 1 },
      ip: [0, 1, 2, 3, 4, 5, 6].map((k) => 0.72 + 0.4 * q(40 + k)),
    });
  }
  if (_kimStatic.size >= 24) _kimStatic.delete(_kimStatic.keys().next().value);   // rajattu (tuottaja 18.12.2026): liikkuva kuula loi joka ruudulle uuden avaimen, muisti täyttyi ja renderi jumittui
  _kimStatic.set(avain, L);
  return L;
}

const _hex2 = (h) => rgbOf(h);

export function kimalle(c, o = {}) {
  const { t = 0, S, alue = [0, 0, 1920, 1080], maara = 520, siemen = 7, syvyys = 'kaikki', virtaus = 0.7, ravistukset = [], ravistusVoima = [],
    valo = [-0.55, -0.7], savyt = [], tausta, vapaa = [], mittakaava = 1, vastus = NESTE_VAKIO.TAU, laskeutuminen = NESTE_VAKIO.LASKU,
    tahtia = 0.035, kirkkaus = 1, ravistusAmp = NESTE_VAKIO.AMP, teraa = 0.93, valoKerroin, savyOsuus = 0.14, kasa, asettunut = 0, ympyra, rakenne = 0.8 } = o;
  // rakenne 0..1: hiutaleet kasautuvat virtauksen mukana kulkeviksi verhoiksi ja vöiksi (lumisadepallon tunne stillissäkin); 0 = tasainen
  // savyOsuus: kuinka suuri osa hiutaleista saa maailman sävyn (harju kulta, T1 hopea ja sinivalkoinen; tyyliopas §3, luonnos 7.1 A8).
  // kasa {x, y, rx, ry} + asettunut 0..1: hiutaleet lepäävät pohjalla kasana (alkukuva: "hile makaa kasana pohjalla"); 1 = kaikki kasassa.
  // ympyra [cx, cy, r]: hiutaleet vain pallon sisällä (pallo esineenä).
  const [x0, y0, x1, y1] = alue, W = x1 - x0, H = y1 - y0;
  if (W <= 0 || H <= 0) return;
  const mitt = mittakaava * (H / 1080);
  // 12 % pinta-alaraja: keskimääräinen hiutale ~ pi*r^2 (kokoluokittain), katkaistaan jos ylittyy
  let n = Math.floor(maara * (1 + 2.0 * rakenne));   // verhojen väliin jää harvaa: kokonaismäärä kasvaa, näkyvä tiheys ei laske
  const L = kimStatic(n, siemen, alue, mitt);
  const tila = nesteTila(t, { S, virtaus, ravistukset, vastus });
  const phi = tila.phi, myrsky = clamp(tila.myrsky, 0, 2.5);
  const g = { x0, y0, W, H, TAU: vastus, LASKU: laskeutuminen, amp: ravistusAmp * (H / 1080) };
  // valon, kameran ja puolikulman vektorit (kamera +z kohti katsojaa; valo ylhäältä vasemmalta ja hieman edestä)
  const Lv = _norm3([valo[0], valo[1], 0.62]), Hv = _norm3([Lv[0], Lv[1], Lv[2] + 1]);
  const sav = savyt.map(_hex2);
  c.save();
  c.beginPath(); c.rect(x0, y0, W, H); c.clip();
  const luokat = syvyys === 'taka' ? [0] : syvyys === 'keski' ? [1] : syvyys === 'etu' ? [2] : [0, 1, 2];
  let pintaAla = 0;
  const ala12 = 0.12 * W * H;
  for (const kl of luokat) {
    if (kl === 2) { try { c.filter = `blur(${(1.6 * mitt).toFixed(2)}px)`; } catch (e) { /* ei tukea: kova reuna */ } }
    for (let i = 0; i < n; i++) {
      const f = L[i];
      if (f.kl !== kl) continue;
      // ---- paikka: iso silmukka + pieni pyörre + hidas vajoaminen + ravistus
      const th = f.th0 + f.wb * phi;
      const calm = 1 + 1.6 * myrsky * (f.kl === 2 ? 1.2 : 1);          // myrskyssä pyörre kasvaa
      let x = f.cx + f.Rx * Math.cos(th) + f.Re * calm * Math.cos(f.pe + f.we * phi);
      let y = f.cy + f.Ry * Math.sin(th) + f.Re * calm * 0.8 * Math.sin(f.pe + f.we * phi);
      const uraw = f.us0 * f.cyc + f.vs * phi;
      const u = (((uraw % f.cyc) + f.cyc) % f.cyc) / f.cyc;                 // vajoamisvaihe 0..1 (kierto: näkymätön reunoilla)
      y += (u - 0.5) * f.cyc;
      const sh = ravistusSiirto(x, y, i, t, ravistukset, ravistusVoima, g, f.sf, f.rr);
      x += sh[0]; y += sh[1];
      if (kasa && asettunut > 0) {   // lepopaikka kasan sisällä (alaosa painottuu), siirtymä virtauksesta kasaan
        const ka = PI2 * hash(i * 3.71 + siemen * 0.37), kr = Math.sqrt(hash(i * 5.13 + siemen * 0.91));
        const kx = kasa.x + Math.cos(ka) * kr * kasa.rx, ky = kasa.y + Math.abs(Math.sin(ka)) * kr * kasa.ry * 0.9 - kasa.ry * 0.15;
        const w = clamp(asettunut * (1.15 - 0.3 * hash(i * 1.9)), 0, 1);
        x = lerp(x, kx, w); y = lerp(y, ky, w);
      }
      if (ympyra && Math.hypot(x - ympyra[0], y - ympyra[1]) > ympyra[2] - 1.5 * f.koko) continue;
      if (x < x0 - 40 || x > x1 + 40 || y < y0 - 40 || y > y1 + 40) continue;
      let a = smooth(0.0, 0.07, u) * smooth(1.0, 0.93, u);
      if (a < 0.02) continue;
      if (rakenne > 0 && !(kasa && asettunut > 0.5)) {   // verhot: kaksi kaartuvaa aaltoa, jotka kulkevat virtauksen vaiheen (phi) mukana
        const uu = (x - x0) / W, vv = (y - y0) / H;
        const fl = 0.5 + 0.5 * Math.sin(PI2 * (2.4 * uu + 1.5 * vv) + 1.3 * phi + 3.0 * Math.sin(PI2 * (1.1 * vv - 0.6 * uu) + 0.7 * phi + siemen));
        const pito = lerp(1, lerp(0.06, 1, smooth(0.45, 0.82, fl)), rakenne);   // kapeat kaartuvat virrat: virtaus luettavissa stillistä
        if (hash(i * 7.31 + siemen * 1.7) > pito) continue;
      }
      let vap = 1;
      for (const [fx, fy, fr] of vapaa) vap = Math.min(vap, smooth(fr, fr * 1.25 + 8, Math.hypot(x - fx, y - fy)));
      if (vap < 0.02) continue;
      a *= vap;
      // ---- kierto: normaali n kahden oman akselin ympäri
      let nn = _rod(f.n0, f.a1, f.p1 + f.w1 * phi + sh[2]);
      nn = _rod(nn, f.a2, f.p2 + f.w2 * phi + sh[2] * 0.5);
      const nz = Math.abs(nn[2]);
      const spec = Math.abs(nn[0] * Hv[0] + nn[1] * Hv[1] + nn[2] * Hv[2]);
      const dif = Math.abs(nn[0] * Lv[0] + nn[1] * Lv[1] + nn[2] * Lv[2]);
      const vk = valoKerroin ? clamp(valoKerroin(x, y), 0, 1) : 1;
      const gl = smooth(teraa - 0.06 - 0.3 * Math.min(1, myrsky), teraa + 0.1, spec) * kirkkaus * vk;
      const sheen = smooth(0.5, 0.8, spec) * 0.3;
      const bgl = tausta ? clamp(tausta(x, y), 0, 1) : 0.6;
      // ---- väri: tumma/harmaa levy (vaaleaa taustaa vasten siluetti, tummaa vasten vaaleampi), välähdyksellä valkoinen
      const tint = sav.length && f.tint < savyOsuus ? sav[Math.floor(f.tint / savyOsuus * sav.length) % sav.length] : null;
      const tummaS = f.tumma + 18 * dif, vaaleaS = 178 + 50 * dif + 25 * sheen;
      // metallinen hiutale: osittain valoon kääntynyt heijastaa ympäristöä (keskisävy), vain harva on täysin tumma tai täysin kirkas
      const met = Math.pow(spec, 1.7), tumma2 = lerp(tummaS, 160 + 40 * dif, 0.8 * met);
      const gr = lerp(vaaleaS, tumma2, smooth(0.35, 0.72, bgl)) + (kl === 2 ? 40 : 0);
      let br = gr, bg = gr + 2, bb = gr + 6;
      // sävy: tumma runko saa vähän maailman sävyä, valoon kääntyvä enemmän; välähdys saa maailman värin (kulta, hopea, meripihka)
      if (tint) { const tk = lerp(0.85, 0.42, smooth(0.35, 0.72, bgl)) + 0.62 * met, w = 0.74 + 0.26 * met;   // tumma hiutale on maailman aineen tumma sävy (harju pronssi, ei noki)
        br = lerp(br, Math.min(255, tint[0] * tk), w); bg = lerp(bg, Math.min(255, tint[1] * tk), w); bb = lerp(bb, Math.min(255, tint[2] * tk), w); }
      const hr = tint ? lerp(255, tint[0], 0.55) : 246, hg = tint ? lerp(255, tint[1], 0.55) : 250, hb = tint ? lerp(255, tint[2], 0.55) : 255;
      { const vb = 0.18 + 0.82 * vk; br *= vb; bg *= vb; bb *= vb; }   // valaisematon hiutale on tumma siluetti (yö: vain tulen tai lampun valossa näkyy sävy)
      const R = Math.round(lerp(br, hr, gl)), G = Math.round(lerp(bg, hg, gl)), B = Math.round(lerp(bb, hb, gl));
      // ---- muoto: levy, projisoitu (pieni akseli normaalin suuntaan)
      const rad = f.koko * (1 + 0.28 * gl);
      const ca = nn[0], sa = nn[1], nl = Math.hypot(ca, sa) || 1, ex = ca / nl, ey = sa / nl;   // pienen akselin suunta
      const minor = Math.max(0.48, Math.pow(nz, 0.5)) * rad;                                    // reunasta nähtynä ohut viiva
      const psi = f.psi + f.wpsi * phi;
      c.globalAlpha = clamp(a * (kl === 0 ? 0.9 : kl === 1 ? 0.97 : 0.82), 0, 1);
      c.fillStyle = `rgb(${R},${G},${B})`;
      // liikeviiru myrskyssä: hiutale venyy nopeuden suuntaan (nopeus px/s, viiru 0,035 s)
      const spd = Math.hypot(sh[3], sh[4]);
      if (spd > 140 * mitt) {   // ohut lyhyt viiru (ei pillereitä): leveys alle hiutaleen pienen akselin, läpikuultava
        const k2 = Math.min(0.03, 0.02 * (1 + spd / 3000)), ga = c.globalAlpha;
        c.globalAlpha = ga * 0.55;
        c.strokeStyle = `rgb(${R},${G},${B})`; c.lineWidth = Math.max(0.7 * mitt, 0.7 * minor); c.lineCap = 'round';
        c.beginPath(); c.moveTo(x - sh[3] * k2, y - sh[4] * k2); c.lineTo(x, y); c.stroke();
        c.globalAlpha = ga;
      }
      c.beginPath();
      if (kl === 0 && rad < 3.6) {
        c.ellipse(x, y, rad, Math.max(minor, 0.45 * mitt), Math.atan2(ey, ex) + PI / 2, 0, PI2);
      } else {
        const nv = f.nv;
        for (let k = 0; k < nv; k++) {
          const ph = psi + (PI2 * k) / nv, rr = rad * f.ip[k];
          // uu pitkin isoa akselia (kohtisuoraan pientä akselia vastaan), vv pientä akselia pitkin
          const vv = Math.sin(ph) * rr, uu = Math.cos(ph) * rr;
          const mn = Math.max(0.48, Math.pow(nz, 0.5)), px = x + (-ey) * uu + ex * vv * mn, py = y + ex * uu + ey * vv * mn;
          k ? c.lineTo(px, py) : c.moveTo(px, py);
        }
        c.closePath();
      }
      c.fill();
      if (kl !== 0 && rad > 2.2 * mitt && gl < 0.6) {   // fasetti: valon puoleinen viisto, maailman värin vaalea sävy; erottaa metallilevyn mullasta
        const fk = 0.3 + 0.45 * dif + 0.35 * met, fx = x - Lv[0] * 0.28 * rad, fy = y - Lv[1] * 0.28 * rad, sk = 0.5;
        const FR = Math.round(lerp(R, hr, fk)), FG = Math.round(lerp(G, hg, fk)), FB = Math.round(lerp(B, hb, fk));
        const ga = c.globalAlpha; c.globalAlpha = ga * 0.85; c.fillStyle = `rgb(${FR},${FG},${FB})`;
        c.beginPath();
        for (let k = 0; k < 3; k++) {
          const ph = psi + 0.6 + (PI2 * k) / 3, rr = rad * sk * f.ip[k];
          const vv = Math.sin(ph) * rr, uu = Math.cos(ph) * rr, mn = Math.max(0.48, Math.pow(nz, 0.5));
          const px = fx + (-ey) * uu + ex * vv * mn, py = fy + ex * uu + ey * vv * mn;
          k ? c.lineTo(px, py) : c.moveTo(px, py);
        }
        c.closePath(); c.fill(); c.globalAlpha = ga;
      }
      // vaalea reuna tummalla taustalla / valon puolella: ohut vaaleampi viiva, ei sumeaa
      if (bgl < 0.45 && gl < 0.3 && kl !== 0) { c.strokeStyle = 'rgba(200,210,224,0.3)'; c.lineWidth = Math.max(0.5, 0.5 * mitt); c.stroke(); }
      // välähdys vaalealla taustalla: ohut tumma reuna, jotta valkoinen erottuu vaaleasta taivaasta
      if (gl > 0.45 && bgl > 0.5) { c.strokeStyle = `rgba(28,48,84,${(0.45 * gl).toFixed(2)})`; c.lineWidth = Math.max(0.5, 0.5 * mitt); c.stroke(); }
      // välähdys: pieni kirkas ydin + pehmeä valokehä (lisäävä), ei ristiä
      if (gl > 0.6) {   // pehmeä kehä hiipuu reunaan (ei rengasta, ei kuplaa) + pieni kova ydin
        const ga = c.globalAlpha, gco = c.globalCompositeOperation, hR = rad * 1.9 + 1.6 * mitt, k = (gl - 0.6) / 0.4;
        c.globalCompositeOperation = 'lighter'; c.globalAlpha = clamp(a, 0, 1);
        const gg = c.createRadialGradient(x, y, 0, x, y, hR);
        gg.addColorStop(0, `rgba(${hr | 0},${hg | 0},${hb | 0},${(0.5 * k).toFixed(3)})`); gg.addColorStop(0.35, `rgba(${hr | 0},${hg | 0},${hb | 0},${(0.14 * k).toFixed(3)})`); gg.addColorStop(1, `rgba(${hr | 0},${hg | 0},${hb | 0},0)`);
        c.fillStyle = gg; c.beginPath(); c.arc(x, y, hR, 0, PI2); c.fill();
        c.globalAlpha = clamp(a * k, 0, 1); c.fillStyle = tint ? `rgb(${lerp(255, tint[0], 0.18) | 0},${lerp(255, tint[1], 0.18) | 0},${lerp(255, tint[2], 0.18) | 0})` : '#FFFFFF';
        c.beginPath(); c.arc(x, y, Math.max(0.55 * mitt, 0.3 * rad), 0, PI2); c.fill();
        c.globalCompositeOperation = gco; c.globalAlpha = ga;
      }
      pintaAla += Math.PI * rad * rad * Math.max(nz, 0.2);
      // ---- tähti: vain kirkkaimmille, harvoin
      if ((gl > 0.9 && f.tahti < tahtia && kl !== 0) || (gl > 0.97 && f.tahti < tahtia * 0.5)) {
        const Ls = Math.min(20 * mitt, (2.4 * f.koko + 2 * mitt) * (kl === 2 ? 0.7 : 1.2)) * (0.7 + 0.3 * gl);
        c.globalAlpha = clamp(a, 0, 1);
        c.fillStyle = '#FFFFFF';
        c.beginPath(); c.moveTo(x, y - Ls); c.lineTo(x + Ls * 0.1, y); c.lineTo(x, y + Ls); c.lineTo(x - Ls * 0.1, y); c.closePath(); c.fill();
        c.beginPath(); c.moveTo(x - Ls, y); c.lineTo(x, y + Ls * 0.1); c.lineTo(x + Ls, y); c.lineTo(x, y - Ls * 0.1); c.closePath(); c.fill();
      }
    }
    if (kl === 2) { try { c.filter = 'none'; } catch (e) { /* */ } }
  }
  c.restore();
  return { pintaAla, raja: ala12 };
}

// ------------------------------------------------------------------------------------------------------------------
// SÄRÖ (kiinteä muoto, sama aina). Koordinaatit: [pitkin (sisäänpäin), sivuun] yksikkönä lasin korkeus (2r).
// ------------------------------------------------------------------------------------------------------------------
const SARO_PAA = [[0, 0], [0.012, 0.002], [0.026, -0.003], [0.04, 0.002], [0.055, 0.006], [0.07, 0.001], [0.085, 0.007], [0.1, 0.003],
  [0.118, 0.01], [0.134, 0.006], [0.152, 0.013], [0.17, 0.009], [0.19, 0.017], [0.208, 0.012], [0.228, 0.02], [0.248, 0.015], [0.27, 0.024], [0.3, 0.02]];
const SARO_HAARAT = [
  { a: 0.026, p: [[0, 0], [0.008, 0.008], [0.014, 0.017], [0.024, 0.022]] },
  { a: 0.055, p: [[0, 0], [0.01, -0.006], [0.02, -0.012], [0.034, -0.016], [0.044, -0.026]] },
  { a: 0.085, p: [[0, 0], [0.008, 0.007], [0.018, 0.012], [0.03, 0.02]] },
  { a: 0.118, p: [[0, 0], [0.009, -0.008], [0.02, -0.011], [0.032, -0.02], [0.04, -0.03]] },
  { a: 0.152, p: [[0, 0], [0.008, 0.008], [0.016, 0.018], [0.03, 0.026], [0.04, 0.036]] },
  { a: 0.19, p: [[0, 0], [0.01, -0.008], [0.022, -0.013], [0.036, -0.024]] },
  { a: 0.228, p: [[0, 0], [0.008, 0.01], [0.014, 0.022]] },
  { a: 0.27, p: [[0, 0], [0.01, -0.008], [0.02, -0.018]] },
];
const SARO_ANKKURI = -2.35;   // kulma lasin reunalla (ylävasen)
// siru-kuvio vaiheelle 3: säteet iskupisteestä
const SIRU_KULMAT = [0.1, 0.52, 0.95, 1.4, 1.83, 2.3, 2.72, 3.2, 3.7, 4.15, 4.6, 5.05, 5.5, 5.9];
const SIRU_RENKAAT = [0.0, 0.22, 0.52, 1.0];

function leikattu(pts, L) {   // polyliini katkaistaan, kun pitkin-koordinaatti ylittää L
  const out = [];
  for (let k = 0; k < pts.length; k++) {
    if (pts[k][0] <= L) out.push(pts[k]);
    else { if (k > 0) { const a = pts[k - 1], b = pts[k], f = (L - a[0]) / (b[0] - a[0]); out.push([L, lerp(a[1], b[1], f)]); } break; }
  }
  return out;
}

export function saro(c, o = {}) {
  const { x, y, r, vaihe = 1, valo = [-0.7, -0.7], kirkkaus = 0.9, haaroja = 99, paksuus = 1 } = o;
  if (!(vaihe > 0)) return;
  const hl = Math.hypot(valo[0], valo[1]) || 1, lx = valo[0] / hl, ly = valo[1] / hl;
  const w = Math.max(0.9, r * 0.0042) * paksuus;
  c.save();
  c.lineCap = 'round'; c.lineJoin = 'round';
  if (vaihe >= 3) {
    // särkynyt: sirut kiinteinä kappaleina iskupisteen ympärillä, jokainen pienesti siirtynyt ja kiertynyt
    const ix = x - r * 0.38, iy = y - r * 0.38;
    c.save(); c.beginPath(); c.arc(x, y, r, 0, PI2); c.clip();
    const rayHit = (ang) => {   // säteen ja lasin ympyrän leikkaus
      const dx = Math.cos(ang), dy = Math.sin(ang), fx = ix - x, fy = iy - y;
      const b = fx * dx + fy * dy, cc = fx * fx + fy * fy - r * r, D = Math.sqrt(Math.max(0, b * b - cc));
      return -b + D;
    };
    const N = SIRU_KULMAT.length;
    for (let k = 0; k < N; k++) {
      const a0 = SIRU_KULMAT[k], a1 = SIRU_KULMAT[(k + 1) % N] + (k + 1 === N ? PI2 : 0);
      for (let j = 0; j < SIRU_RENKAAT.length - 1; j++) {
        const f0 = SIRU_RENKAAT[j], f1 = SIRU_RENKAAT[j + 1];
        const pt = (ang, f) => { const d = rayHit(ang) * f; return [ix + Math.cos(ang) * d, iy + Math.sin(ang) * d]; };
        const P = [pt(a0, f0), pt(a1, f0), pt(a1, f1), pt(a0, f1)];
        const cx = (P[0][0] + P[2][0]) / 2, cy = (P[0][1] + P[2][1]) / 2;
        const h1 = hash(k * 7.7 + j * 3.1 + 2), h2 = hash(k * 4.3 + j * 9.9 + 5), h3 = hash(k * 2.9 + j * 1.3 + 8);
        c.save();
        c.translate(cx + (h1 - 0.5) * r * 0.03, cy + (h2 - 0.5) * r * 0.03); c.rotate((h3 - 0.5) * 0.05);
        c.beginPath(); P.forEach((p, q) => (q ? c.lineTo(p[0] - cx, p[1] - cy) : c.moveTo(p[0] - cx, p[1] - cy))); c.closePath();
        c.fillStyle = `rgba(${200 + Math.round(h1 * 40)},${222 + Math.round(h2 * 25)},240,${0.05 + 0.1 * h3})`; c.fill();
        c.strokeStyle = 'rgba(8,14,24,0.4)'; c.lineWidth = w * 1.3; c.stroke();
        // valopuolen kirkas reuna (kärjen suunta valoon päin)
        c.translate(lx * w * 0.9, ly * w * 0.9); c.strokeStyle = `rgba(236,246,255,${0.75 * kirkkaus})`; c.lineWidth = w * 0.9; c.stroke();
        c.restore();
      }
    }
    c.restore();
    c.restore();
    return;
  }
  const L = vaihe >= 2 ? 0.30 : 0.12, H2 = 2 * r;
  const ex = x + r * Math.cos(SARO_ANKKURI), ey = y + r * Math.sin(SARO_ANKKURI);
  const dx = -Math.cos(SARO_ANKKURI), dy = -Math.sin(SARO_ANKKURI), nx = -dy, ny = dx;
  const kuv = (p, off = [0, 0]) => [ex + (dx * (p[0] + off[0]) + nx * (p[1] + off[1])) * H2, ey + (dy * (p[0] + off[0]) + ny * (p[1] + off[1])) * H2];
  const polut = [leikattu(SARO_PAA, L)];
  for (const h of SARO_HAARAT.slice(0, haaroja)) {
    if (h.a >= L) continue;
    const pa = SARO_PAA.find((q) => q[0] >= h.a) || SARO_PAA[SARO_PAA.length - 1];
    const pts = leikattu(h.p.map((q) => [q[0] + h.a, q[1] + pa[1]]), L);
    if (pts.length > 1) polut.push(pts);
  }
  const viiva = (dxo, dyo, vari, lw) => {
    c.strokeStyle = vari; c.lineWidth = lw;
    for (const pts of polut) {
      c.beginPath();
      const Q = pts.map((p) => { const q = kuv([p[0], p[1] * 0.9]); return [q[0] + dxo, q[1] + dyo]; });
      c.moveTo(Q[0][0], Q[0][1]);
      for (let k = 1; k < Q.length - 1; k++) c.quadraticCurveTo(Q[k][0], Q[k][1], (Q[k][0] + Q[k + 1][0]) / 2, (Q[k][1] + Q[k + 1][1]) / 2);
      if (Q.length > 1) c.lineTo(Q[Q.length - 1][0], Q[Q.length - 1][1]);
      c.stroke();
    }
  };
  viiva(0, 0, 'rgba(8,14,24,0.55)', w * 1.0);                                          // särön varjopuoli (tumma hiusviiva)
  viiva(lx * w * 0.8, ly * w * 0.8, `rgba(246,250,255,${0.98 * kirkkaus})`, w * 0.55); // valon puolen heijastava reuna
  c.restore();
}


// ------------------------------------------------------------------------------------------------------------------
// AINEET: maailman kimalteen sävyt ja oma hile (Niko 17.12.: "jokaisella maailmalla on oma aineensa"; tyyliopas §3)
//   kimalle(c, { ...AINEET.harju, t, S, alue, ... }): savyt, savyOsuus, maara ja mittakaava ovat yhteinen lähtötaso (tuhansia pieniä
//   hiutaleita, Niko 17.12.: "Tuhansia pieniä hiutaleita kieppuu nesteessä"); hile: hile()-funktion lajit. Lähikuvassa mittakaava suuremmaksi.
// ------------------------------------------------------------------------------------------------------------------
const _KIM = { maara: 5200, mittakaava: 0.85, teraa: 0.87 };   // hiutale on iso suhteessa pienoismaailmaan (kuten oikeassa lumisadepallossa; B010 malli), muoto ja välähdys luettavissa; kriitikko 17.12.: 'harmaata soraa, kohinaa'
export const AINEET = {
  harju: { ..._KIM, savyt: ['#E9C861', '#F4DE8E', '#CFA43F'], savyOsuus: 0.8, hile: ['koivunsiemen', 'siitepoly'] },          // kultaiset hiutaleet, siemenet, siitepöly
  harjuTalvi: { ..._KIM, savyt: ['#EEF3FA', '#C9D9EE'], savyOsuus: 0.5, hile: ['lumi'] },
  sauna: { ..._KIM, savyt: ['#F2A43C', '#D98A2E', '#9A9AA0'], savyOsuus: 0.45, hile: ['kipina', 'tuhka'] },                        // kipinät ja tuhka (oranssi, ei punaista)
  saunaTalvi: { ..._KIM, savyt: ['#EEF3FA', '#F2B060'], savyOsuus: 0.4, hile: ['lumi', 'kipina'] },
  tunturi: { ..._KIM, savyt: ['#E7A24A', '#D9782B', '#EFE8D2'], savyOsuus: 0.5, hile: ['lehti'] },                                 // ruskan lehdet
  tunturiPyry: { ..._KIM, savyt: ['#EEF3FA', '#B9CBE2'], savyOsuus: 0.55, hile: ['lumi'] },
  pysakki: { ..._KIM, savyt: ['#E4EBF4', '#B8CDEA', '#F4F8FF'], savyOsuus: 0.7, hile: ['sade'] },                                  // T1 ravistunut: hopea ja sinivalkoinen + kelluvat pisarat
  lasipoly: { ..._KIM, savyt: ['#E4F2F8', '#C8DCE8'], savyOsuus: 0.6, hile: ['lasipoly'] },                                       // lasi poissa: putoaa suoraan
};

// ------------------------------------------------------------------------------------------------------------------
// OPTIIKKA (Niko 20.03: "Mieti, miten valo taittuu siinä lasin rajalla"; luonnos 7.1 OPTIIKKA O1–O5, P1–P3)
//   pallo()       pallo esineenä: linssi (O1), ylösalainen tausta (O1), heijastusrengas (O2), pisarat, särö, jalusta
//   lasinPinta()  O4: vääristymä huipussa + vesiviiva (puoli kuvaa ulkona, puoli nesteessä)
//   neste()       O5: kamera nesteessä, kapea kuvakulma avautuu, vääristymä häviää
//   snell()       P1–P3: sisältä ulos, Snellin ikkuna kuvan reunasta + peili ikkunan ulkopuolella
// Maailman kuva saadaan toisen kohtauksen kortista: `import { kortti as harju } from './kohtaukset/kuula_harju.js'` ja
//   `(x) => harju.piirraKuvaan(x, t, 1920, 1080, S, { x, y, zoom, esine: true })` (kortti.js). esine: true = kuva piirretään
//   linssiin: kohtaus jättää oman koko kuvan kimalteensa ja sisäkkäiset pallot pois (pallon kimalle piirretään pallon mittakaavassa).
// ------------------------------------------------------------------------------------------------------------------
const _P = new Map();
export function puskuri(nimi, w, h) {
  let b = _P.get(nimi);
  if (!b || b.width !== w || b.height !== h) { b = new OffscreenCanvas(w, h); _P.set(nimi, b); }
  return b;
}
// Maailma puskuriin 1920x1080-koordinaateissa (laatu = pikseleitä per 1080p-yksikkö). piirto(ctx, w, h).
export function maailmaPuskuriin(nimi, piirto, laatu = 1) {
  const w = Math.round(1920 * laatu), h = Math.round(1080 * laatu);
  const b = puskuri(nimi, w, h), x = b.getContext('2d');
  x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1; x.globalCompositeOperation = 'source-over'; x.filter = 'none';
  x.clearRect(0, 0, w, h);
  x.setTransform(laatu, 0, 0, laatu, 0, 0);
  piirto(x, 1920, 1080);
  x.setTransform(1, 0, 0, 1, 0, 0);
  return b;
}

// Linssi: ulostulon normitettu säde rho (0..1) -> lähteen normitettu säde. s < 1: keskus suurenee 1/(s/asin s), reuna puristuu kaarelle.
export const linssiSigma = (rho, s = 0.96) => Math.asin(clamp(s * rho, 0, 1)) / Math.asin(s);

// Lähdekuva ympyrään linssin läpi. Toteutus: sisäkkäiset kiekot ulkoa sisään, kullakin renkaan keskikohdan skaala (ei saumoja, ei per-pikseli).
//   lahde = puskuri (laatu px / 1080p-yks.), (lx, ly) lähteen piste 1080p-yksiköinä ympyrän keskellä, lr lähteen säde (rho = 1),
//   (cx, cy, R) ympyrä kohteessa, s linssin voima (0.2 lähes suora ... 0.995 kalansilmä), kaanna = ylösalaisin (ja peilattuna) kuten pallon läpi.
export function linssiKuva(c, lahde, o) {
  const { lx, ly, lr, cx, cy, R, s = 0.96, n = 44, kaanna = false, alfa = 1, yhdiste, laatu = 1, venyX = 1 } = o;
  if (!(R > 0.5) || !(lr > 0)) return;
  const as = Math.asin(s);
  c.save();
  c.globalAlpha *= alfa; if (yhdiste) c.globalCompositeOperation = yhdiste;
  for (let k = n; k >= 1; k--) {
    const r1 = Math.sin((PI / 2) * (k / n)), r0 = Math.sin((PI / 2) * ((k - 1) / n)), rm = 0.5 * (r0 + r1);
    const sk = rm < 1e-4 ? (R * as) / (s * lr) : (rm * R) / (linssiSigma(rm, s) * lr);
    c.save();
    c.beginPath(); c.arc(cx, cy, r1 * R + (k === n ? 0 : 0.8), 0, PI2); c.clip();
    c.translate(cx, cy); if (kaanna) c.scale(-1, -1); c.scale((sk * venyX) / laatu, sk / laatu);
    c.drawImage(lahde, -lx * laatu, -ly * laatu);
    c.restore();
  }
  c.restore();
}

// Pallon lasipinta: heijastusrengas (Fresnel: viistossa kulmassa lasi heijastaa enemmän), valon heijastus, kasvot, pisarat, särö, reuna.
//   valo [x, y] = suunta pallon keskeltä kohti päävaloa (ruudulla); ymparisto = renkaan heijastuksen väri (ulompi maailma).
function lasiPinta(c, o) {
  const { x: cx, y: cy, r: R, t = 0, valo = [-0.6, -0.8], valoVari = '#FFFFFF', ymparisto = '#3A4A66', rengas = 1, marka = 0, saro: sa = 0, kasvot, kirkkaus = 1, kuiva = false } = o;
  const vl = Math.hypot(valo[0], valo[1]) || 1, vx = valo[0] / vl, vy = valo[1] / vl, va = Math.atan2(vy, vx);
  c.save();
  // 1. heijastusrengas: kolme kovaa samankeskistä kaistaa, peittävyys kasvaa reunaa kohti (litteä tyyli, ei liukuvärimössöä)
  c.globalCompositeOperation = 'screen';
  [[0.84, 0.92, 0.10], [0.92, 0.968, 0.2], [0.968, 1.0, 0.36]].forEach(([a, b, al]) => {
    c.globalAlpha = al * rengas; c.fillStyle = ymparisto;
    c.beginPath(); c.arc(cx, cy, b * R, 0, PI2); c.arc(cx, cy, a * R, 0, PI2, true); c.fill('evenodd');
  });
  // lasin paksuus: ohut kirkas reunaviiva koko kehällä (O2 luettavissa myös yössä, kun ympäristö on tumma; kriitikko 17.12.)
  c.globalAlpha = 0.42 * rengas * kirkkaus; c.strokeStyle = '#DCE7F5'; c.lineWidth = Math.max(1.3, 0.009 * R);
  c.beginPath(); c.arc(cx, cy, 0.991 * R, 0, PI2); c.stroke();
  c.globalAlpha = 0.2 * rengas * kirkkaus; c.lineWidth = Math.max(1, 0.005 * R);
  c.beginPath(); c.arc(cx, cy, 0.955 * R, 0, PI2); c.stroke();
  // valon puolella rengas kirkkaampi: ulkoisen valon heijastus kaarena (ei pallon omaa valoa, tyyliopas §3)
  c.globalAlpha = 0.55 * rengas * kirkkaus; c.fillStyle = valoVari;
  c.beginPath(); c.arc(cx, cy, 0.985 * R, va - 0.5, va + 0.5); c.arc(cx, cy, 0.93 * R, va + 0.42, va - 0.42, true); c.closePath(); c.fill();
  // 2. hänen kasvonsa renkaassa (O2): kasvopuskuri venytetään renkaan suuntaan ja puristetaan säteen suunnassa
  if (kasvot && kasvot.kuva) {
    const ka = kasvot.kulma ?? 2.3, kr = (kasvot.sade ?? 0.86) * R, kk = (kasvot.koko ?? 0.3) * R;
    c.save(); c.globalAlpha = (kasvot.alfa ?? 0.5) * rengas;
    c.beginPath(); c.arc(cx, cy, R, 0, PI2); c.clip();
    c.translate(cx + Math.cos(ka) * kr, cy + Math.sin(ka) * kr); c.rotate(ka + PI / 2);
    c.scale(1, 0.55);
    const iw = kasvot.kuva.width, ih = kasvot.kuva.height, sk = kk / Math.max(iw, ih);
    c.drawImage(kasvot.kuva, -iw * sk / 2, -ih * sk / 2, iw * sk, ih * sk);
    c.restore();
  }
  c.globalCompositeOperation = 'source-over';
  // 3. kirkas heijastussirppi valon puolella (kova reuna) ja pieni heijastuspiste (lamppu); heikko vastaheijastus toisella puolella
  c.globalAlpha = 0.82 * kirkkaus; c.fillStyle = '#FFFFFF';
  c.beginPath(); c.arc(cx, cy, 0.9 * R, va - 0.42, va + 0.42); c.arc(cx + vx * 0.07 * R, cy + vy * 0.07 * R, 0.86 * R, va + 0.36, va - 0.36, true); c.closePath(); c.fill();
  c.beginPath(); ellipsi(c, cx + vx * 0.58 * R, cy + vy * 0.58 * R, 0.045 * R, 0.045 * R); c.fill();
  c.globalAlpha = 0.28 * kirkkaus;
  c.beginPath(); c.arc(cx, cy, 0.9 * R, va + PI - 0.3, va + PI + 0.3); c.arc(cx - vx * 0.04 * R, cy - vy * 0.04 * R, 0.88 * R, va + PI + 0.26, va + PI - 0.26, true); c.closePath(); c.fill();
  // 4. sadevesi ulkopinnalla (T1): pisarat (tumma reuna + valopiste valon puolella) ja muutama valuva noro; T0:ssa kuiva
  if (marka > 0 && !kuiva) {
    // pisara on pieni läpinäkyvä linssi: ei täytettä, vain varjopuolen ohut tumma sirppi ja valon puolen kirkas piste (pinta-ala pieni)
    const n = Math.round(70 * marka);
    for (let i = 0; i < n; i++) {
      const a = PI2 * hash(i * 4.17 + 1.3), rr = Math.sqrt(hash(i * 2.91 + 7.7)) * 0.95;
      const valu = (0.004 + 0.01 * hash(i * 6.3)) * t;                       // pisara valuu hitaasti alas
      let px = cx + Math.cos(a) * rr * R, py = cy + Math.sin(a) * rr * R + ((valu * R) % (0.25 * R));
      const dr = Math.hypot(px - cx, py - cy) / R;
      if (dr > 0.96) continue;
      const pr = Math.max(1.2, (0.004 + 0.009 * Math.pow(hash(i * 9.1), 2)) * R);
      const lit = Math.max(0.45, Math.sqrt(1 - dr * dr));                  // reunalla pisara näkyy sivusta: litistyy säteen suunnassa
      const ra = Math.atan2(py - cy, px - cx);
      c.save(); c.translate(px, py); c.rotate(ra); c.scale(lit, 1);
      c.globalAlpha = 0.12; c.fillStyle = ymparisto; c.beginPath(); c.arc(0, 0, pr, 0, PI2); c.fill();
      c.globalAlpha = 0.5; c.strokeStyle = 'rgba(6,10,18,1)'; c.lineWidth = Math.max(0.7, 0.28 * pr);
      c.beginPath(); c.arc(0, 0, pr * 0.86, va - ra + PI - 1.1, va - ra + PI + 1.1); c.stroke();
      c.restore();
      c.globalAlpha = 0.85; c.fillStyle = '#FFFFFF'; c.beginPath(); c.arc(px + vx * pr * 0.45, py + vy * pr * 0.45, Math.max(0.6, pr * 0.22), 0, PI2); c.fill();
    }
    c.lineCap = 'round';
    for (let i = 0; i < Math.round(4 * marka); i++) {
      const x0 = cx + (hash(i * 7.3 + 2) - 0.5) * 1.3 * R, ytop = cy - Math.sqrt(Math.max(0, R * R - (x0 - cx) ** 2)) * 0.9;
      const L = (0.25 + 0.35 * hash(i * 3.3)) * R, y1 = ytop + ((t * (0.05 + 0.05 * hash(i)) * R) % (1.6 * R)) - 0.2 * R;
      c.globalAlpha = 0.35; c.strokeStyle = '#DDE8F5'; c.lineWidth = Math.max(1, 0.006 * R);
      c.beginPath();
      for (let k = 0; k <= 10; k++) { const yy = y1 - L + (L * k) / 10, xx = x0 + Math.sin(yy * 0.05 + i) * 0.01 * R; if (Math.hypot(xx - cx, yy - cy) < 0.97 * R) { k ? c.lineTo(xx, yy) : c.moveTo(xx, yy); } }
      c.stroke();
    }
  }
  // 5. särö (S1–S3): hiusviiva, joka heijastaa valoa juuri tällä rajalla (luonnos 7.1 OPTIIKKA: Säröt)
  if (sa > 0) { c.globalAlpha = 1; saro(c, { x: cx, y: cy, r: R, vaihe: sa, valo: [vx, vy] }); }
  // 6. lasin reuna: ohut tumma taittumaviiva ja sen sisällä hento vaalea viiva (kova, ei hehkua)
  c.globalAlpha = 0.7; c.strokeStyle = 'rgba(6,9,16,1)'; c.lineWidth = Math.max(1.2, 0.012 * R);
  c.beginPath(); c.arc(cx, cy, R - 0.006 * R, 0, PI2); c.stroke();
  c.globalAlpha = 0.45; c.strokeStyle = '#E8F0FA'; c.lineWidth = Math.max(0.8, 0.005 * R);
  c.beginPath(); c.arc(cx, cy, R - 0.02 * R, 0, PI2); c.stroke();
  c.restore();
}

// Tumma puujalusta (tyyliopas §3: jalusta 10 cm, lasi 25 cm). x = jalustan keskikohta, y = jalustan pohja (alusta), d = lasin halkaisija.
//   Palauttaa lasin keskipisteen [cx, cy, r]. valo [x,y] = suunta kohti valoa (valon puoli vaalea).
export function jalusta(c, o) {
  const { x, y, d, valo = [-0.6, -0.8], vari = { runko: '#2E1D12', valo: '#5B3A22', varjo: '#170E09', reuna: '#7A5232' } } = o;
  const r = d / 2, jh = 0.36 * d, wb = 0.6 * d, wt = 0.42 * d, vas = valo[0] < 0;
  c.save();
  c.fillStyle = vari.runko; c.beginPath(); c.moveTo(x - wb / 2, y); c.lineTo(x + wb / 2, y); c.lineTo(x + wt / 2, y - jh); c.lineTo(x - wt / 2, y - jh); c.closePath(); c.fill();
  const s = vas ? 1 : -1;
  c.fillStyle = vari.varjo; c.beginPath(); c.moveTo(x + s * wb * 0.18, y); c.lineTo(x + s * wb / 2, y); c.lineTo(x + s * wt / 2, y - jh); c.lineTo(x + s * wt * 0.18, y - jh); c.closePath(); c.fill();
  c.fillStyle = vari.valo; c.beginPath(); c.moveTo(x - s * wb / 2, y); c.lineTo(x - s * wb * 0.3, y); c.lineTo(x - s * wt * 0.3, y - jh); c.lineTo(x - s * wt / 2, y - jh); c.closePath(); c.fill();
  c.fillStyle = vari.reuna; c.fillRect(x - wt / 2 + 0.01 * d, y - jh, wt - 0.02 * d, Math.max(1, 0.012 * d));
  c.fillStyle = vari.varjo; c.fillRect(x - wb / 2, y - Math.max(1, 0.03 * d), wb, Math.max(1, 0.03 * d));
  c.restore();
  return [x, y - jh - r + 0.06 * d, r];
}

// PALLO ESINEENÄ (O1 + O2). Kaikki koordinaatit ruudulla (nykyisen muunnoksen kuvakoordinaateissa).
//   x, y, r        lasin keskipiste ja säde
//   sisa(ctx,w,h)  sisämaailman piirto 1920x1080-koordinaatteihin (toisen kohtauksen kortti.piirraKuvaan(..., {esine: true}))
//   sisaKeski [x,y], sisaSade  mikä osa sisämaailmasta näkyy (1080p-yks.: keskipiste ja säde, joka osuu lasin reunaan)
//   tausta(ctx,w,h), taustaKeski, taustaSade, taustaAlfa  pallon takana oleva ulompi maailma: näkyy ylösalaisin ja pienenä (O1)
//   kimalle        kimalle()-asetukset pallon mittakaavassa (alue ja ympyrä lisätään); null = ei kimallusta
//   hile           [hile()-asetukset, ...] pallon sisällä (maailman oma aine pallon mittakaavassa)
//   linssi         0.2..0.99 (oletus 0.96); rengas 0..1 (O2); valo, valoVari, ymparisto, marka, kuiva, saro, kasvot: ks. lasiPinta
//   laatu          sisäpuskurin tarkkuus (1 = 1920x1080; isolle pallolle 1.5–2)
export function pallo(c, o) {
  const { x: cx, y: cy, r: R, t = 0, S, laatu = 1, nimi = 'p' } = o;
  if (!(R > 1)) return;
  c.save();
  c.beginPath(); c.arc(cx, cy, R, 0, PI2); c.clip();
  c.fillStyle = o.pohjaVari || '#0C1018'; c.fillRect(cx - R, cy - R, 2 * R, 2 * R);
  if (o.sisa) {
    const b = maailmaPuskuriin('sisa_' + nimi, o.sisa, laatu);
    const [lx, ly] = o.sisaKeski || [960, 540];
    linssiKuva(c, b, { lx, ly, lr: o.sisaSade || 520, cx, cy, R, s: o.linssi ?? 0.96, laatu });
  }
  if (o.tausta) {
    // ylösalainen tausta: vain sen valot (lamppu, ikkuna, taivaan kirkas kohta) läpäisevät; tummat osat suodatetaan mustiksi, ettei sisämaailma haalistu
    const ql = o.taustaLaatu || 0.5;
    const b0 = maailmaPuskuriin('tausta_' + nimi, o.tausta, ql);
    const b = puskuri('taustaS_' + nimi, b0.width, b0.height), bx = b.getContext('2d');
    bx.setTransform(1, 0, 0, 1, 0, 0); bx.globalAlpha = 1; bx.clearRect(0, 0, b.width, b.height);
    bx.filter = o.taustaSuodin || 'brightness(0.75) contrast(2.2)'; bx.drawImage(b0, 0, 0); bx.filter = 'none';
    const [lx, ly] = o.taustaKeski || [960, 540];
    linssiKuva(c, b, { lx, ly, lr: o.taustaSade || 900, cx, cy, R: R * 0.97, s: 0.995, kaanna: true, alfa: o.taustaAlfa ?? 0.4, yhdiste: 'screen', laatu: ql });
  }
  if (o.hile) for (const h of o.hile) hile(c, { t, S, ...h, alue: [cx - R, cy - R, cx + R, cy + R] });
  if (o.kimalle) kimalle(c, { t, S, ...o.kimalle, alue: [cx - R, cy - R, cx + R, cy + R], ympyra: [cx, cy, R] });
  c.restore();
  lasiPinta(c, { ...o, x: cx, y: cy, r: R });
}

// O4: lasin pinta. Koko kuva on lasin rajalla: vääristymä huipussa ja vesiviiva (0,2 s): yläpuoli vielä ulompaa maailmaa,
//   alapuoli nestettä hiutaleineen. ulko/sisa = piirtofunktiot (1920x1080), viiva = vesiviivan korkeus 0 (alhaalla) .. 1 (ylhäällä),
//   vaarist 0..1 = vääristymän voimakkuus, kimalle = kimalle()-asetukset koko kuvalle (suuret lähihiutaleet).
export function lasinPinta(c, o) {
  const { t = 0, S, vaarist = 1, viiva = 0.5, laatu = 0.75, aalto = 1 } = o;
  const W = 1920, H = 1080, D = Math.hypot(W, H) / 2;
  const s = lerp(0.5, 0.992, vaarist);
  // lähteen säde enintään D: muuten lähdekuva loppuu kulmissa kesken (porrastettu reuna). Suurennus tulee linssin voimasta s.
  if (o.sisa) { const b = maailmaPuskuriin('pinta_sisa', o.sisa, laatu); linssiKuva(c, b, { lx: 960, ly: 540, lr: D * 0.99, cx: 960, cy: 540, R: D, s, laatu, venyX: 1 + 0.25 * vaarist }); }
  if (o.kimalle) kimalle(c, { t, S, ...o.kimalle, alue: [0, 0, W, H] });
  const yv = (x) => H * (1 - viiva) + aalto * (14 * Math.sin(x * 0.006 + t * 3.1) + 6 * Math.sin(x * 0.017 - t * 5.3));
  if (o.ulko && viiva < 1) {
    const b = maailmaPuskuriin('pinta_ulko', o.ulko, laatu);
    c.save(); c.beginPath(); c.moveTo(0, -10); for (let x = 0; x <= W; x += 24) c.lineTo(x, yv(x)); c.lineTo(W, -10); c.closePath(); c.clip();
    linssiKuva(c, b, { lx: 960, ly: 540, lr: D * 0.99, cx: 960, cy: 540, R: D, s: Math.min(0.995, s + 0.003), laatu, venyX: 1 + 0.35 * vaarist });
    c.restore();
    // meniski: kirkas kova viiva ja sen alla tumma heijastuskaista
    c.save(); c.lineJoin = 'round';
    c.strokeStyle = 'rgba(10,16,26,0.55)'; c.lineWidth = 9; c.beginPath(); for (let x = 0; x <= W; x += 24) (x ? c.lineTo(x, yv(x) + 6) : c.moveTo(x, yv(x) + 6)); c.stroke();
    c.strokeStyle = 'rgba(236,244,255,0.95)'; c.lineWidth = 3.2; c.beginPath(); for (let x = 0; x <= W; x += 24) (x ? c.lineTo(x, yv(x)) : c.moveTo(x, yv(x))); c.stroke();
    c.restore();
  }
}

// O5: kamera nesteessä. Sisämaailma koko kuvaan, kuvakulma kapea (avaa = 0 -> zoom 1.25 ja kevyt tynnyrivääristymä, 1 -> suora kuva).
export function neste(c, o) {
  const { avaa = 1, laatu = 1 } = o;
  const b = maailmaPuskuriin('neste_sisa', o.sisa, laatu);
  const D = Math.hypot(960, 540), k = 1 - smooth(0, 1, avaa);
  linssiKuva(c, b, { lx: 960, ly: 540, lr: D / (1 + 0.25 * k), cx: 960, cy: 540, R: D, s: lerp(0.2, 0.8, k), laatu });
}

// P1–P3: sisältä ulos. Kamera nousee kohti rajaa: ulompi maailma näkyy Snellin ikkunassa (ympyrä, kalansilmä, EI ylösalaisin),
//   joka kasvaa kuvan yläreunasta; ikkunan ulkopuolella raja on peili (kokonaisheijastus), jossa sisämaailma näkyy peilikuvana.
//   sisa(ctx,w,h) = sisämaailma (sama kuva kuin ruudulla; peiliä varten), ulko(ctx,w,h) = ulompi maailma (ikkunaan),
//   peiliY = peilin alaraja kuvassa (taivaan alaosa; 0 = ei peiliä), ikkuna [x, y, r] = ikkunan keskipiste ja säde,
//   ulkoKeski, ulkoSade = mikä osa ulompaa maailmaa ikkunassa näkyy.
export function snell(c, o) {
  const { peiliY = 0, ikkuna = [960, -200, 400], laatu = 0.75, peiliAlfa = 0.85 } = o;
  const [wx, wy, wr] = ikkuna;
  if (peiliY > 0 && o.sisa) {
    const b = maailmaPuskuriin('snell_peili', o.sisa, laatu);
    c.save();
    c.beginPath(); c.rect(-10, -10, 1940, peiliY + 10); c.clip();
    c.globalAlpha = peiliAlfa;
    c.translate(0, 2 * peiliY); c.scale(1, -1);                       // peilikuva rajan yli
    c.drawImage(b, 0, 0, b.width, b.height, 0, 0, 1920, 1080);
    c.restore();
    c.save(); c.globalAlpha = 0.22; c.fillStyle = '#9FB6D2'; c.fillRect(-10, -10, 1940, peiliY + 10); c.restore();   // peilin kylmä sävy
    c.save(); c.globalAlpha = 0.8; c.strokeStyle = '#E8F0FA'; c.lineWidth = 2; c.beginPath(); c.moveTo(-10, peiliY); c.lineTo(1930, peiliY); c.stroke(); c.restore();
  }
  if (o.ulko && wr > 1) {
    const b = maailmaPuskuriin('snell_ulko', o.ulko, laatu);
    const [lx, ly] = o.ulkoKeski || [960, 540];
    c.save(); c.beginPath(); c.arc(wx, wy, wr, 0, PI2); c.clip();
    c.fillStyle = '#100C0A'; c.fillRect(wx - wr, wy - wr, 2 * wr, 2 * wr);
    linssiKuva(c, b, { lx, ly, lr: o.ulkoSade || 900, cx: wx, cy: wy, R: wr, s: 0.985, laatu });
    c.restore();
    // ikkunan reuna: kirkas kova rengas (valo taittuu rajalla) ja sen ulkopuolella tumma kaista
    c.save();
    c.globalAlpha = 0.6; c.strokeStyle = '#0A0E16'; c.lineWidth = Math.max(3, 0.03 * wr); c.beginPath(); c.arc(wx, wy, wr + Math.max(2, 0.02 * wr), 0, PI2); c.stroke();
    c.globalAlpha = 0.9; c.strokeStyle = '#F2F6FC'; c.lineWidth = Math.max(2, 0.012 * wr); c.beginPath(); c.arc(wx, wy, wr, 0, PI2); c.stroke();
    c.restore();
  }
}
