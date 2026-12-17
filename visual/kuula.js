// kuula.js – Lasikuula: yhteinen lasi (kaari, särö), hile ja kuula esineenä hyllyllä.
// Sopimus (runs/stillit/brief.md): KUULAT, kaari, hile, saro, kuulaEsine. Kaikki piirretään Canvas2D:llä kuvan koordinaateissa
// (1920x1080 -> c on tason ctx). Ei Math.randomia eikä Datea: hash + siemenet, hiukkasen paikka on t:n puhdas funktio.
// Tyyli: litteät muodot, kova raja, valosävy + varjosävy; ei sumeita läikkiä (poikkeus: kuulan kontaktivarjo).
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
    const koko = kl === 0 ? 2.3 + 1.2 * r : kl === 1 ? 3.8 + 2.8 * r : 10 + 9 * r;   // säde 1080p-px (halkaisija ~4,6-7 / 7,6-13 / 20-38)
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
  _kimStatic.set(avain, L);
  return L;
}

const _hex2 = (h) => rgbOf(h);

export function kimalle(c, o = {}) {
  const { t = 0, S, alue = [0, 0, 1920, 1080], maara = 520, siemen = 7, syvyys = 'kaikki', virtaus = 0.7, ravistukset = [], ravistusVoima = [],
    valo = [-0.55, -0.7], savyt = [], tausta, vapaa = [], mittakaava = 1, vastus = NESTE_VAKIO.TAU, laskeutuminen = NESTE_VAKIO.LASKU,
    tahtia = 0.1, kirkkaus = 1, ravistusAmp = NESTE_VAKIO.AMP, teraa = 0.8, valoKerroin } = o;
  const [x0, y0, x1, y1] = alue, W = x1 - x0, H = y1 - y0;
  if (W <= 0 || H <= 0) return;
  const mitt = mittakaava * (H / 1080);
  // 12 % pinta-alaraja: keskimääräinen hiutale ~ pi*r^2 (kokoluokittain), katkaistaan jos ylittyy
  let n = Math.floor(maara);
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
      if (x < x0 - 40 || x > x1 + 40 || y < y0 - 40 || y > y1 + 40) continue;
      let a = smooth(0.0, 0.07, u) * smooth(1.0, 0.93, u);
      if (a < 0.02) continue;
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
      const gl = smooth(teraa - 0.06 - 0.3 * Math.min(1, myrsky), teraa + 0.1, spec) * kirkkaus * (valoKerroin ? clamp(valoKerroin(x, y), 0, 1) : 1);
      const sheen = smooth(0.5, 0.8, spec) * 0.3;
      const bgl = tausta ? clamp(tausta(x, y), 0, 1) : 0.6;
      // ---- väri: tumma/harmaa levy (vaaleaa taustaa vasten siluetti, tummaa vasten vaaleampi), välähdyksellä valkoinen
      const tint = sav.length && f.tint < 0.14 ? sav[Math.floor(f.tint / 0.14 * sav.length) % sav.length] : null;
      const tummaS = f.tumma + 18 * dif, vaaleaS = 178 + 50 * dif + 25 * sheen;
      const gr = lerp(vaaleaS, tummaS, smooth(0.35, 0.72, bgl)) + (kl === 2 ? 40 : 0);
      let br = gr, bg = gr + 2, bb = gr + 6;
      if (tint) { br = lerp(br, tint[0], 0.5); bg = lerp(bg, tint[1], 0.5); bb = lerp(bb, tint[2], 0.5); }
      const hr = tint ? lerp(255, tint[0], 0.2) : 250, hg = tint ? lerp(255, tint[1], 0.2) : 252, hb = tint ? lerp(255, tint[2], 0.2) : 255;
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
      if (spd > 140 * mitt) {
        const k2 = Math.min(0.05, 0.035 * (1 + spd / 3000));
        c.strokeStyle = `rgb(${R},${G},${B})`; c.lineWidth = Math.max(1, 1.5 * minor); c.lineCap = 'round';
        c.beginPath(); c.moveTo(x - sh[3] * k2, y - sh[4] * k2); c.lineTo(x, y); c.stroke();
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
      // vaalea reuna tummalla taustalla / valon puolella: ohut vaaleampi viiva, ei sumeaa
      if (bgl < 0.45 && gl < 0.3 && kl !== 0) { c.strokeStyle = 'rgba(200,210,224,0.55)'; c.lineWidth = Math.max(0.5, 0.5 * mitt); c.stroke(); }
      // välähdys vaalealla taustalla: ohut tumma reuna ydintä ympärille + pieni kova valoristi
      if (gl > 0.45 && bgl > 0.5) { c.strokeStyle = `rgba(28,48,84,${(0.55 * gl).toFixed(2)})`; c.lineWidth = Math.max(0.6, 0.7 * mitt); c.stroke(); }
      if (gl > 0.8 && kl !== 0 && f.tahti > 0.75) {
        const Lc = 1.5 * rad + 1.5 * mitt;
        c.globalAlpha = clamp(a, 0, 1); c.lineCap = 'butt';
        const risti = (col, lw) => { c.strokeStyle = col; c.lineWidth = lw; c.beginPath(); c.moveTo(x - Lc, y); c.lineTo(x + Lc, y); c.moveTo(x, y - Lc); c.lineTo(x, y + Lc); c.stroke(); };
        if (bgl > 0.5) risti('rgba(28,48,84,0.7)', 1.9 * mitt);
        risti('#FFFFFF', 1.0 * mitt);
      }
      pintaAla += Math.PI * rad * rad * Math.max(nz, 0.2);
      // ---- tähti: vain kirkkaimmille, harvoin
      if ((gl > 0.9 && f.tahti < tahtia && kl !== 0) || (gl > 0.97 && f.tahti < tahtia * 0.5)) {
        const Ls = Math.min(20 * mitt, (2.4 * f.koko + 2 * mitt) * (kl === 2 ? 0.7 : 1.2)) * (0.7 + 0.3 * gl);
        c.globalAlpha = clamp(a, 0, 1);
        c.fillStyle = '#FFFFFF';
        c.beginPath(); c.moveTo(x, y - Ls); c.lineTo(x + Ls * 0.16, y); c.lineTo(x, y + Ls); c.lineTo(x - Ls * 0.16, y); c.closePath(); c.fill();
        c.beginPath(); c.moveTo(x - Ls, y); c.lineTo(x, y + Ls * 0.16); c.lineTo(x + Ls, y); c.lineTo(x, y - Ls * 0.16); c.closePath(); c.fill();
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
// KAARI: lasin kaarevuus kuvan reunoilla. voima 0.35 = hento reunaviiva, 1 = suuri kaari taivaalla (K08-d)
// ------------------------------------------------------------------------------------------------------------------
export function kaari(c, o = {}) {
  const { voima = 0.35, vari = '#E4EEF8', saro: sa = 0 } = o;
  const k = smooth(0.35, 1, voima);
  const cx = lerp(940, 300, k), cy = lerp(560, 2400, k), rx = lerp(1000, 2330, k), ry = lerp(540, 2330, k);
  const vahva = voima < 0.35 ? voima / 0.35 : 1;
  const lw = lerp(2.4, 6, k);
  const [R, G, B] = rgbOf(vari);
  const piste = (th, dr = 0) => [cx + (rx - dr) * Math.cos(th), cy + (ry - dr) * Math.sin(th)];
  // alfa kaaren pituudella (s = 0..1 vasemmasta oikeaan): sivuja kohti häipyvä, ylävasemmalla kirkkain (valo vasemmalta)
  const alfa = (s) => {
    const ylaan = Math.sin(Math.PI * s);
    const taper = k > 0.5 ? 0.9 : 1 - smooth(0.78, 0.98, ylaan);   // hento kaari: sivuilla ja yläkulmissa, häipyy yläkeskellä
    const kirk = 0.6 + 0.4 * smooth(0.1, 0.3, s) * (1 - smooth(0.45, 0.85, s));
    return clamp((0.72 * taper * kirk + 0.18 * taper) * vahva * (0.75 + 0.25 * k), 0, 1);
  };
  const reuna = (dr, kerroin, leveys) => {
    const g = c.createLinearGradient(cx - rx, 0, cx + rx, 0);
    for (let i = 0; i <= 40; i++) { const s = i / 40, x = piste(Math.PI + Math.PI * s)[0]; g.addColorStop(clamp((x - (cx - rx)) / (2 * rx), 0, 1), `rgba(${R},${G},${B},${(alfa(s) * kerroin).toFixed(3)})`); }
    c.strokeStyle = g; c.lineWidth = leveys; c.lineCap = 'butt';
    c.beginPath();
    for (let i = 0; i <= 160; i++) { const q = piste(Math.PI + Math.PI * (i / 160), dr); i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]); }
    c.stroke();
  };
  c.save();
  reuna(0, 1, lw);                                   // pääviiva
  reuna(lerp(16, 34, k), k < 0.5 ? 0.5 : 0.32, lw * (k < 0.5 ? 0.6 : 0.45));           // toinen heijastus lasin sisäpinnasta (hento mutta näkyvä)
  // kirkas heijastuskaistale ylävasemmalla (lampun/kuun valo lasista)
  const hA = lerp(Math.PI * 1.17, Math.PI * 1.55, k), hB = hA + lerp(0.2, 0.12, k);
  c.globalAlpha = (k < 0.5 ? 0 : 0.5) * vahva; c.strokeStyle = '#FFFFFF'; c.lineWidth = lw * 0.8; c.lineCap = 'round';
  c.beginPath(); for (let i = 0; i <= 20; i++) { const q = piste(lerp(hA, hB, i / 20)); i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]); } c.stroke();
  c.restore();
  if (sa > 0) {
    // särö kaareen ylävasemmalle: kaaren pisteestä sisäänpäin (ellipsin sisänormaalia pitkin); "lasin korkeus" = kuvan korkeus
    const ang = lerp(Math.PI * 1.2, Math.PI * 1.49, k);
    const [px, py] = piste(ang);
    const nx = Math.cos(ang) / rx, ny = Math.sin(ang) / ry, nl = Math.hypot(nx, ny), ux = nx / nl, uy = ny / nl;   // ulkonormaali
    // lasin naarmu: ~90 px lähes suora hiusviiva, joka ylittää kaaren viistosti (~38 astetta), yksi lyhyt haara
    const tx = -rx * Math.sin(ang), ty = ry * Math.cos(ang), tl = Math.hypot(tx, ty), Tx = tx / tl, Ty = ty / tl;
    const co = Math.cos(0.66), si = Math.sin(0.66), dx = co * Tx + si * ux, dy = co * Ty + si * uy;
    const pa = [px - 42 * dx, py - 42 * dy], pb = [px + 48 * dx + 1.5 * uy, py + 48 * dy - 1.5 * ux];
    const hx0 = px - 12 * dx, hy0 = py - 12 * dy, c2 = Math.cos(0.5), s2 = Math.sin(0.5), bx = dx * c2 - dy * s2, by = dx * s2 + dy * c2;
    const lin = (ox, oy, col, lw) => { c.strokeStyle = col; c.lineWidth = lw; c.lineCap = 'round'; c.beginPath(); c.moveTo(pa[0] + ox, pa[1] + oy); c.lineTo(pa[0] * 0.5 + pb[0] * 0.5 + ox + 0.8, pa[1] * 0.5 + pb[1] * 0.5 + oy - 0.5); c.lineTo(pb[0] + ox, pb[1] + oy); c.moveTo(hx0 + ox, hy0 + oy); c.lineTo(hx0 + 24 * bx + ox, hy0 + 24 * by + oy); c.stroke(); };
    c.save(); lin(1, 1, 'rgba(6,12,22,0.7)', 1); lin(0, 0, 'rgba(244,249,255,0.95)', 1.3); c.restore();
  }
}

// ------------------------------------------------------------------------------------------------------------------
// KUULA ESINEENÄ: 25 cm lasipallo + 10 cm tumma puujalusta (d = lasin halkaisija px, jalusta 0.4 d)
// ------------------------------------------------------------------------------------------------------------------
const POLKU = (c, cx, cy, r) => { c.beginPath(); c.arc(cx, cy, r, 0, PI2); };

function pienoisHarju(c, cx, cy, r) {
  // harjanne kahden järven välissä ylhäältä viistosti: vasemmalla suuri tumma järvi, oikealla pieni kirkas järvi, välissä männikköinen harjanne
  const V = KUULAT.harju.vari, hor = cy - 0.3 * r;
  c.fillStyle = V.taivasYla; c.fillRect(cx - r, cy - r, 2 * r, r);
  c.fillStyle = V.taivas; c.fillRect(cx - r, cy - 0.7 * r, 2 * r, hor - (cy - 0.7 * r));
  c.fillStyle = V.aurinkoKehä; c.beginPath(); ellipsi(c, cx + 0.45 * r, cy - 0.58 * r, 0.22 * r, 0.22 * r); c.fill();
  c.fillStyle = V.aurinko; c.beginPath(); ellipsi(c, cx + 0.45 * r, cy - 0.58 * r, 0.14 * r, 0.14 * r); c.fill();
  // kaukometsä horisontissa (ilmaperspektiivi)
  c.fillStyle = V.kaukoMetsa2; c.beginPath(); c.moveTo(cx - r, hor + 0.02 * r); c.lineTo(cx - r, hor - 0.08 * r);
  for (let i = 0; i <= 14; i++) c.lineTo(cx - r + (2 * r * i) / 14, hor - (0.05 + 0.05 * hash(i * 2.7 + 3)) * r);
  c.lineTo(cx + r, hor + 0.02 * r); c.fill();
  // maa: kullanvihreä pohja koko alaosaan
  c.fillStyle = V.kullanvihrea; c.fillRect(cx - r, hor, 2 * r, 2 * r);
  // suuri tumma järvi vasemmalla
  c.fillStyle = V.jarviVarjo; c.beginPath(); c.moveTo(cx - r, hor + 0.02 * r); c.lineTo(cx - 0.34 * r, hor + 0.02 * r);
  c.bezierCurveTo(cx - 0.3 * r, hor + 0.3 * r, cx - 0.05 * r, cy + 0.2 * r, cx - 0.22 * r, cy + 0.5 * r);
  c.bezierCurveTo(cx - 0.26 * r, cy + 0.7 * r, cx - 0.2 * r, cy + 0.9 * r, cx - 0.24 * r, cy + r); c.lineTo(cx - r, cy + r); c.closePath(); c.fill();
  c.fillStyle = V.jarvi; c.beginPath(); c.moveTo(cx - r, hor + 0.02 * r); c.lineTo(cx - 0.34 * r, hor + 0.02 * r); c.lineTo(cx - 0.33 * r, hor + 0.1 * r); c.lineTo(cx - r, hor + 0.12 * r); c.fill();
  // pieni kirkas järvi oikealla
  c.fillStyle = V.jarviVarjo; c.beginPath(); ellipsi(c, cx + 0.55 * r, cy + 0.12 * r, 0.3 * r, 0.12 * r); c.fill();
  c.fillStyle = V.jarviValo; c.beginPath(); ellipsi(c, cx + 0.54 * r, cy + 0.1 * r, 0.27 * r, 0.1 * r); c.fill();
  c.fillStyle = V.taivas; c.beginPath(); ellipsi(c, cx + 0.46 * r, cy + 0.07 * r, 0.1 * r, 0.03 * r); c.fill();
  // harjanne: valon puoli (oikea) vaalea, varjon puoli (vasen) tumma
  c.fillStyle = V.kullanvihreaVarjo; c.beginPath(); c.moveTo(cx - 0.2 * r, hor + 0.02 * r); c.lineTo(cx + 0.14 * r, hor + 0.02 * r);
  c.lineTo(cx + 0.22 * r, cy + 0.4 * r); c.lineTo(cx + 0.34 * r, cy + r); c.lineTo(cx - 0.26 * r, cy + r); c.lineTo(cx - 0.2 * r, cy + 0.5 * r); c.lineTo(cx - 0.12 * r, cy + 0.1 * r); c.closePath(); c.fill();
  c.fillStyle = V.kullanvihreaValo; c.beginPath(); c.moveTo(cx + 0.0 * r, hor + 0.02 * r); c.lineTo(cx + 0.14 * r, hor + 0.02 * r);
  c.lineTo(cx + 0.22 * r, cy + 0.4 * r); c.lineTo(cx + 0.34 * r, cy + r); c.lineTo(cx + 0.1 * r, cy + r); c.lineTo(cx + 0.06 * r, cy + 0.4 * r); c.closePath(); c.fill();
  const manty = (x, y, h) => {
    c.fillStyle = V.manty; c.beginPath(); c.moveTo(x, y - h); c.lineTo(x + 0.26 * h, y - 0.25 * h); c.lineTo(x - 0.26 * h, y - 0.25 * h); c.fill();
    c.beginPath(); c.moveTo(x, y - 0.8 * h); c.lineTo(x + 0.32 * h, y - 0.1 * h); c.lineTo(x - 0.32 * h, y - 0.1 * h); c.fill();
    c.fillRect(x - 0.03 * h, y - 0.12 * h, 0.06 * h, 0.14 * h);
  };
  for (let i = 0; i < 9; i++) { const f = i / 8, y = lerp(hor + 0.08 * r, cy + 0.95 * r, f ** 1.2), x = cx + lerp(0.05, 0.13, f) * r + (hash(i * 3.7) - 0.5) * 0.1 * r; manty(x, y, lerp(0.1, 0.3, f) * r); }
}

function pienoisSauna(c, cx, cy, r) {
  const V = KUULAT.sauna.vari, hor = cy + 0.12 * r;
  c.fillStyle = V.taivas; c.fillRect(cx - r, cy - r, 2 * r, hor - (cy - r));
  c.fillStyle = V.taivasHorisontti; c.fillRect(cx - r, hor - 0.2 * r, 2 * r, 0.2 * r);
  // vastarannan musta metsä
  c.fillStyle = V.musta; c.beginPath(); c.moveTo(cx - r, hor);
  for (let i = 0; i <= 12; i++) { const x = cx - r + (2 * r * i) / 12; c.lineTo(x, hor - (0.1 + 0.08 * hash(i * 3.3 + 1)) * r); c.lineTo(x + 0.08 * r, hor - 0.03 * r); }
  c.lineTo(cx + r, hor); c.fill();
  // musta järvi + tulen heijastus
  c.fillStyle = V.jarvi; c.fillRect(cx - r, hor, 2 * r, r * 1.2);
  c.fillStyle = V.jarviHeijastus;
  for (let i = 0; i < 4; i++) c.fillRect(cx + (0.1 + 0.05 * i) * r, hor + (0.025 + 0.045 * i) * r, (0.5 - 0.08 * i) * r, 0.022 * r);
  c.fillStyle = '#1D1410'; c.beginPath(); c.moveTo(cx - r, cy + 0.34 * r); c.quadraticCurveTo(cx, cy + 0.26 * r, cx + r, cy + 0.36 * r); c.lineTo(cx + r, cy + r); c.lineTo(cx - r, cy + r); c.fill();
  // saunan siluetti vasemmalla: runko, harjakatto, lämmin ikkuna, valon puolen hirsiseinä
  const sx = cx - 0.78 * r, sw = 0.62 * r, sy = cy + 0.36 * r, sh = 0.38 * r;
  c.fillStyle = V.musta; c.fillRect(sx, sy - sh, sw, sh);
  c.beginPath(); c.moveTo(sx - 0.05 * r, sy - sh); c.lineTo(sx + sw / 2, sy - sh - 0.22 * r); c.lineTo(sx + sw + 0.05 * r, sy - sh); c.fill();
  c.fillStyle = V.hirsiVarjo; c.fillRect(sx + sw * 0.62, sy - sh, sw * 0.38, sh);
  c.fillStyle = V.hirsi; c.fillRect(sx + sw * 0.8, sy - sh, sw * 0.2, sh);
  c.fillStyle = V.hirsiValo; for (let i = 0; i < 5; i++) c.fillRect(sx + sw * 0.8, sy - sh + (i + 0.55) * (sh / 5), sw * 0.2, sh * 0.035);
  c.fillStyle = V.liekki; c.fillRect(sx + sw * 0.18, sy - 0.74 * sh, sw * 0.22, sh * 0.3);
  // nuotio oikealla alhaalla
  const fx = cx + 0.42 * r, fy = cy + 0.58 * r;
  c.fillStyle = V.hirsiVarjo; c.beginPath(); ellipsi(c, fx, fy + 0.05 * r, 0.3 * r, 0.07 * r); c.fill();
  c.fillStyle = V.tuli; c.beginPath(); c.moveTo(fx - 0.16 * r, fy); c.quadraticCurveTo(fx - 0.18 * r, fy - 0.2 * r, fx, fy - 0.42 * r); c.quadraticCurveTo(fx + 0.2 * r, fy - 0.18 * r, fx + 0.16 * r, fy); c.fill();
  c.fillStyle = V.liekki; c.beginPath(); c.moveTo(fx - 0.09 * r, fy); c.quadraticCurveTo(fx - 0.1 * r, fy - 0.14 * r, fx, fy - 0.28 * r); c.quadraticCurveTo(fx + 0.11 * r, fy - 0.12 * r, fx + 0.09 * r, fy); c.fill();
  c.fillStyle = V.tuliYdin; c.beginPath(); ellipsi(c, fx, fy - 0.07 * r, 0.04 * r, 0.07 * r); c.fill();
  // kipinät
  c.fillStyle = V.kipina; for (let i = 0; i < 6; i++) { c.beginPath(); ellipsi(c, fx + (hash(i * 4.1) - 0.5) * 0.4 * r + i * 0.01 * r, fy - 0.5 * r - i * 0.09 * r, 0.022 * r, 0.022 * r); c.fill(); }
}

function pienoisTunturi(c, cx, cy, r) {
  const V = KUULAT.tunturi.vari, hor = cy + 0.0 * r;
  c.fillStyle = V.taivasYla; c.fillRect(cx - r, cy - r, 2 * r, r);
  c.fillStyle = V.taivasAla; c.fillRect(cx - r, cy - 0.45 * r, 2 * r, 0.5 * r);
  // matala aurinko vasemmalla
  c.fillStyle = V.meripihkaKirkas; c.beginPath(); ellipsi(c, cx - 0.5 * r, hor - 0.12 * r, 0.2 * r, 0.2 * r); c.fill();
  // kaukotunturit (kolme kerrosta)
  const tunturi = (vari, y, amp, sd, tx) => {
    c.fillStyle = vari; c.beginPath(); c.moveTo(cx - r, hor + 0.3 * r); c.lineTo(cx - r, y);
    for (let i = 0; i <= 8; i++) { const x = cx - r + (2 * r * i) / 8; c.lineTo(x, y - amp * (0.45 + 0.55 * Math.sin(i * 1.3 + sd)) * (1 + 0.3 * Math.sin(i * 2.9 + tx))); }
    c.lineTo(cx + r, y); c.lineTo(cx + r, hor + 0.3 * r); c.fill();
  };
  tunturi(V.sininenVaalea, hor - 0.02 * r, 0.3 * r, 0.3, 1);
  tunturi(V.sininenKaukana, hor + 0.06 * r, 0.26 * r, 1.4, 2);
  tunturi(V.sininen, hor + 0.14 * r, 0.22 * r, 2.4, 3);
  // loiva rinne vasemmalta alhaalta oikealle ylös: ruska syvä oranssi ja ruoste, harvat pienet jäkälälaikut
  c.fillStyle = V.ruskaVarjo; c.beginPath(); c.moveTo(cx - r, cy + r); c.lineTo(cx - r, cy + 0.62 * r); c.quadraticCurveTo(cx, cy + 0.5 * r, cx + r, cy + 0.12 * r); c.lineTo(cx + r, cy + r); c.fill();
  c.fillStyle = V.ruska; c.beginPath(); c.moveTo(cx - r, cy + r); c.lineTo(cx - r, cy + 0.7 * r); c.quadraticCurveTo(cx, cy + 0.58 * r, cx + r, cy + 0.2 * r); c.lineTo(cx + r, cy + r); c.fill();
  c.fillStyle = V.ruoste; c.beginPath(); c.moveTo(cx - r, cy + r); c.lineTo(cx - r, cy + 0.86 * r); c.quadraticCurveTo(cx + 0.1 * r, cy + 0.74 * r, cx + r, cy + 0.38 * r); c.lineTo(cx + r, cy + r); c.fill();
  c.fillStyle = V.jakala;
  [[-0.35, 0.78, 0.07, 0.025], [0.3, 0.55, 0.06, 0.02], [0.62, 0.62, 0.08, 0.025]].forEach(([x, y, w, h]) => { c.beginPath(); ellipsi(c, cx + x * r, cy + y * r, w * r, h * r); c.fill(); });
  c.fillStyle = V.ruskaValo; [[-0.6, 0.76], [0.05, 0.64], [0.45, 0.52], [0.78, 0.4]].forEach(([x, y]) => { c.beginPath(); ellipsi(c, cx + x * r, cy + y * r, 0.04 * r, 0.025 * r); c.fill(); });
  c.fillStyle = V.ruoste; [[-0.8, 0.88], [-0.2, 0.9], [0.2, 0.78], [0.7, 0.78]].forEach(([x, y]) => { c.beginPath(); ellipsi(c, cx + x * r, cy + y * r, 0.05 * r, 0.035 * r); c.fill(); });
}

export function kuulaEsine(c, o = {}) {
  const { x, y, d, laji = 'harju', t = 0, S, saro: sa = 0, lamppu, valo } = o;
  const r = d / 2, jh = 0.4 * d;                       // jalusta 10 cm = 0.4 d
  const cx = x, cy = y - jh - r + 0.07 * d;            // pallo istuu jalustan renkaaseen
  const wood = { runko: '#2E1D12', valo: '#5B3A22', varjo: '#170E09', reuna: '#7A5232' };
  c.save();
  // kontaktivarjo hyllyllä (pehmeä)
  c.save();
  c.translate(x + 0.06 * d, y + 0.01 * d); c.scale(1, 0.16);
  const gr = c.createRadialGradient(0, 0, 0.1 * d, 0, 0, 0.62 * d);
  gr.addColorStop(0, 'rgba(8,5,10,0.62)'); gr.addColorStop(0.6, 'rgba(8,5,10,0.28)'); gr.addColorStop(1, 'rgba(8,5,10,0)');
  c.fillStyle = gr; c.beginPath(); c.arc(0, 0, 0.62 * d, 0, PI2); c.fill();
  c.restore();
  // jalusta: katkaistu kartio (tumma puu), valon puolella (vasen) vaalea sivu
  const wb = 0.62 * d, wt = 0.44 * d;
  c.fillStyle = wood.runko; c.beginPath(); c.moveTo(x - wb / 2, y); c.lineTo(x + wb / 2, y); c.lineTo(x + wt / 2, y - jh); c.lineTo(x - wt / 2, y - jh); c.closePath(); c.fill();
  c.fillStyle = wood.varjo; c.beginPath(); c.moveTo(x + wb * 0.18, y); c.lineTo(x + wb / 2, y); c.lineTo(x + wt / 2, y - jh); c.lineTo(x + wt * 0.18, y - jh); c.closePath(); c.fill();
  c.fillStyle = wood.valo; c.beginPath(); c.moveTo(x - wb / 2, y); c.lineTo(x - wb * 0.3, y); c.lineTo(x - wt * 0.3, y - jh); c.lineTo(x - wt / 2, y - jh); c.closePath(); c.fill();
  c.fillStyle = wood.reuna; c.fillRect(x - wt / 2 + 0.01 * d, y - jh, wt - 0.02 * d, Math.max(1, 0.012 * d));      // yläreunan valo
  c.fillStyle = wood.varjo; c.fillRect(x - wb / 2, y - Math.max(1, 0.03 * d), wb, Math.max(1, 0.03 * d));           // jalan reuna
  // lasipallo: sisäkuva leikataan pallon sisään
  c.save(); POLKU(c, cx, cy, r); c.clip();
  c.fillStyle = '#0E1420'; c.fillRect(cx - r, cy - r, d, d);
  if (laji === 'harju') pienoisHarju(c, cx, cy, r); else if (laji === 'sauna') pienoisSauna(c, cx, cy, r); else pienoisTunturi(c, cx, cy, r);
  // hile pienenä sisällä
  const kl = KUULAT[laji] || KUULAT.harju;
  const mit = d / 600 * 0.9;
  kl.hile.forEach((hl, k) => hile(c, { t, S, laji: hl, alue: [cx - r * 0.92, cy - r * 0.92, cx + r * 0.92, cy + r * 0.92], maara: Math.round(10 + d * 0.06), siemen: 11 + k * 5, leiju: 1,
    mittakaava: Math.max(0.22, mit), valo: valo || (() => 1) }));
  // sisäreuna: pieni tummennus kehällä (kova rengas, ei liukua)
  c.strokeStyle = 'rgba(10,16,28,0.35)'; c.lineWidth = Math.max(1.5, 0.05 * d);
  POLKU(c, cx, cy, r); c.stroke();
  c.restore();
  // hento lasin reuna
  c.strokeStyle = 'rgba(220,235,250,0.55)'; c.lineWidth = Math.max(0.9, 0.012 * d); POLKU(c, cx, cy, r - 0.5); c.stroke();
  // kaaren heijastus: kirkas kaistale ylävasemmalla sisäreunassa ja haalea vastakaari alaoikealla
  c.lineCap = 'round';
  c.strokeStyle = 'rgba(255,255,255,0.78)'; c.lineWidth = Math.max(1.4, 0.034 * d);
  c.beginPath(); c.arc(cx, cy, r * 0.88, Math.PI * 1.08, Math.PI * 1.42); c.stroke();
  c.strokeStyle = 'rgba(255,255,255,0.3)'; c.lineWidth = Math.max(1, 0.02 * d);
  c.beginPath(); c.arc(cx, cy, r * 0.88, Math.PI * 0.12, Math.PI * 0.3); c.stroke();
  // katulampun heijastuspiste ylävasemmalla
  const lp = lamppu || [cx - 0.36 * r, cy - 0.5 * r];
  c.fillStyle = '#FFFFFF'; c.beginPath(); ellipsi(c, lp[0], lp[1], Math.max(1.5, 0.022 * d), Math.max(1.5, 0.022 * d)); c.fill();
  if (sa > 0) saro(c, { x: cx, y: cy, r, vaihe: sa, valo: [-0.7, -0.7] });
  c.restore();
}



// VALMIS
// VALMIS r2
// VALMIS r3
