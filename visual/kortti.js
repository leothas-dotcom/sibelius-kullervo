// kortti.js – "Postikortteja Suomesta": yhteinen korttikirjasto (Canvas2D-kuvitus yhdessä kanvaskerroksessa + paperi shaderissa).
// Kohtaus = data + piirtofunktio. Ks. visual/KORTTI.md. Ei Math.randomia, ei Datea: kaikki on t:n ja parametrien puhdas funktio.
import { piirraKeho } from './keho.js';

const { sin, cos, exp, log, sqrt, min, max, abs, PI, floor, hypot } = Math;
export const clamp = (x, a, b) => (x < a ? a : x > b ? b : x);
export const lerp = (a, b, k) => a + (b - a) * k;
export const smooth = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
export const hash = (n) => { const x = sin(n * 12.9898 + 78.233) * 43758.5453; return x - floor(x); };   // deterministinen 0..1

const KUVA_W = 1920, KUVA_H = 1080, CX = KUVA_W / 2, CY = KUVA_H / 2;   // sommittelun koordinaatisto (1080p-yksiköt)
const KEHYS = { skaala: 0.78, reuna: 0.04, kierto: -0.012, paperi: '#F5F0E6', teksti: '#6A5F55', varjo: 'rgba(10,6,12,0.45)' };

// ------------------------------------------------------------------------------------------------------------------
// teeKortti: palauttaa rungon exportit {id, frag, alusta, uniformit, laatu}
//   id, otsikko ('Saimaa · heinäkuu'), paletti {tausta, ...}, valo {kohti:[x,y] (kohti valoa, ruudun suunta), vari, varjo,
//   heitto:[x,y] (heittovarjo korkeusyksikköä kohti), reuna 0..1 (reunavalo), savy 0..1}, horisontti (kuvan y), vesiraja (y syvyydellä 1),
//   valmistele(S) -> V (johdetut funktiot kerran), kamera(t,S,V) -> {x, y, zoom, kehys}, piirra(K, t, S, V), laatu (olio)
// ------------------------------------------------------------------------------------------------------------------
export function teeKortti(def) {
  const nimi = 'kortti_' + def.id;
  const uNimi = 'u' + nimi[0].toUpperCase() + nimi.slice(1);
  let V = null, VS = null;
  const valm = (S) => { if (VS !== S) { V = def.valmistele ? def.valmistele(S) : {}; VS = S; } return V; };
  const frag = /* glsl */`
uniform sampler2D ${uNimi};
uniform vec3 uTausta;
uniform float uPaperi;
vec3 kohtaus(vec2 p, vec2 uv){
  vec4 k = kerrosTeksel(${uNimi}, uv);
  vec3 c = k.rgb + uTausta * (1.0 - k.a);
  // paperin tuntu: hieno kuitu ja painojäljen loiva vaihtelu (ruudun koordinaateissa, deterministinen)
  float k1 = valueNoise(vec2(p.x*260.0, p.y*60.0)) - 0.5;
  float k2 = valueNoise(vec2(p.x*80.0 + 3.1, p.y*420.0)) - 0.5;
  float pi = valueNoise(p*3.0 + 5.0) - 0.5;
  return c * (1.0 + uPaperi*(0.030*k1 + 0.020*k2 + 0.035*pi));
}`;
  const tausta = hex2lin(def.paletti.tausta || '#2A2530');
  function alusta(S) {
    S.kerros(nimi, (ctx, t, w, h) => piirraKortti(ctx, t, w, h, S, def, valm(S)), { tila: def.tila || 'ali', skaala: def.skaala ?? 1 });
  }
  const uniformit = () => ({ uTausta: tausta, uPaperi: def.paperi ?? 1 });
  const laatu = (t, S, param) => ({ vinjetti: 0.12, rae: 0.012, hehku: { voimakkuus: 0 }, ...(def.laatu || {}), ...((param && param.laatu) || {}) });   // aikajanan rivi voi tarkentaa (param.laatu)
  // Lasikuula (tuottaja 17.12.2026): kohtauksen maailma toisen kohtauksen pallon sisälle tai siirtymään. kam = {x, y, zoom, esine}
  // ohittaa kohtauksen oman kameran; esine: true -> K.esine (kohtaus jättää koko kuvan kimalteen ja sisäkkäiset pallot pois).
  // Vedos 1 (nopeus, tuottaja 18.12.2026): sisäkuva piirretään kerran per ruutu (ruudun keskihetki) välimuistiin ja kopioidaan
  // jokaiseen alinäytteeseen. Avain: ruutu, kamera, puskurin koko ja muunnos; muuttuva kamera (siirtymä) piirtää joka kerta uudelleen.
  const sisaVarasto = new Map();
  const piirraKuvaan = (ctx, t, w, h, S, kam) => {
    if (!VEDOS1 || typeof OffscreenCanvas === 'undefined') return piirraKortti(ctx, t, w, h, S, def, valm(S), kam);
    const ruutu = Math.round(t * 30), cw = ctx.canvas.width, ch = ctx.canvas.height, T = ctx.getTransform();
    const paikka = `${JSON.stringify(kam || {})}|${cw}x${ch}|${w}x${h}|${T.a},${T.b},${T.c},${T.d},${T.e},${T.f}`;
    let v = sisaVarasto.get(paikka);
    if (!v) {
      if (sisaVarasto.size >= 6) sisaVarasto.delete(sisaVarasto.keys().next().value);
      v = { c: new OffscreenCanvas(cw, ch), ruutu: null };
      sisaVarasto.set(paikka, v);
    }
    if (v.ruutu !== ruutu) {
      const x = v.c.getContext('2d');
      x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, cw, ch); x.setTransform(T);
      piirraKortti(x, ruutu / 30, w, h, S, def, valm(S), kam);
      v.ruutu = ruutu;
    }
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(v.c, 0, 0); ctx.restore();
  };
  return { id: def.id, frag, alusta, uniformit, laatu, piirraKuvaan, def };
}

function hex2lin(h) {
  const n = parseInt(h.slice(1), 16), c = [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((v) => v / 255);
  return c.map((v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
}

// ------------------------------------------------------------------------------------------------------------------
// Yhden ruudun piirto
// ------------------------------------------------------------------------------------------------------------------
let mittari = { n: 0, ms: 0 };
// Jälkikerros (tuottaja 17.12.2026, vedos 1): aikajana voi piirtää koko kuvan kerroksen (kimalle) kohtauksen päälle; ei pallon sisällä (kamOhitus).
let JALKI = null;
export function asetaKorttiJalki(f) { JALKI = f; }
export const VEDOS1 = typeof location !== 'undefined' && /[?&]aikajana=vedos1/.test(location.search);
const MITTAA = typeof location !== 'undefined' && /[?&]mittaa=1/.test(location.search);   // ?mittaa=1: piirtoaika konsoliin
export const kortinMittari = () => mittari;
function piirraKortti(ctx, t, w, h, S, def, V, kamOhitus) {
  const t0 = performance.now();
  const kam = kamOhitus ? { kehys: 0, ...kamOhitus } : def.kamera ? def.kamera(t, S, V) : { x: CX, y: CY, zoom: 1, kehys: 0 };
  const K = teeK(ctx, w, h, def, kam);
  K.esine = !!(kamOhitus && kamOhitus.esine);
  K.kam = kam;
  def.piirra(K, t, S, V);
  K._suorita();
  if (JALKI && !kamOhitus) JALKI(ctx, t, w, h, S, def);
  mittari.n++; mittari.ms += performance.now() - t0;
  if (typeof window !== 'undefined') window.korttiMs = mittari.ms / mittari.n;
  if (MITTAA && mittari.n % 8 === 0) console.log(`[kortti] ${def.id}: ${(mittari.ms / mittari.n).toFixed(1)} ms/piirto (${mittari.n} piirtoa)`);
}

const REUNUS_SALLITTU = new Set(['k21']);
function teeK(ctx, w, h, def, kam) {
  const valo = { kohti: [-0.8, -0.6], vari: '#FFE7B8', varjo: '#2E2440', heitto: [0.5, 0.2], reuna: 0.6, savy: 0.3, ...(def.valo || {}) };
  { const l = hypot(valo.kohti[0], valo.kohti[1]) || 1; valo.kohti = [valo.kohti[0] / l, valo.kohti[1] / l]; }
  const zoom = max(kam.zoom ?? 1, 1e-3), s = 1 - 1 / zoom;              // dolly: s = matka viitetasoa (syvyys 1) kohti
  const P = [kam.x ?? CX, kam.y ?? CY];                                  // viitetason piste, joka on ruudun keskellä
  const ox = (w - KUVA_W) / 2;                                           // muu kuvasuhde: sommitelma keskelle
  // P20 (Niko 7.12.2026): kohtaukset eivät ala postikortteina. Reunus on sallittu vain kohtauksissa, jotka on nimetty tässä (K21:n loppu).
  const REUNUS = REUNUS_SALLITTU.has(def.id) && !VEDOS1;   // vedos 1 (Lasikuula): ei postikortin reunusta missään
  let kehysA = REUNUS ? clamp(kam.kehys ?? 0, 0, 1) : 0;
  const tasot = [];
  const yh = def.horisontti ?? 540, yw = def.vesiraja ?? 720;
  const K = {
    ctx, w, h, t: 0, valo, paletti: def.paletti, zoom, s, P, horisontti: yh, vesiraja: yw,
    kehys(a) { if (REUNUS) kehysA = clamp(a, 0, 1); },
    // taso: piirrä kuvan koordinaateissa (sommitelma levossa) syvyydelle D (1 = viitetaso, >1 kauempana, <1 lähempänä)
    taso(D, f, o) { tasot.push({ D, f, i: tasot.length, eiHaivy: !!(o && o.eiHaivy) }); },   // o.eiHaivy: lähikuvan hahmo, jota kamera ei ohita (D - s pysyy > 0.02): ei P73-häivytystä, muuten hahmo on läpikuultava
    // maailma: 3D-piste (X sivulle, Y korkeus vedestä, D syvyys) -> kuvan piste kameran jälkeen; f piirtää K.p3:lla
    maailma(D, f) { tasot.push({ D, f, i: tasot.length, maailma: true }); },
    // pysyvä etuala: piirretään viimeisenä kuvan koordinaateissa, kamera ei ohita eikä häivytä sitä (kehystävät kaislat/oksat, jotka eivät saa ilmestyä tai kadota dollyssa)
    pysyva(f) { tasot.push({ D: -1, f, i: tasot.length, maailma: true, pysyva: true }); },
    p3(X, Y, D) {
      const d = max(D - s, 1e-3);
      return [CX + (X - (P[0] - CX)) / d, CY + ((yh - CY) * D + (yw - yh - Y) - (P[1] - CY)) / d, 1 / d];
    },
    // kuvan piste syvyydellä D -> näkymän piste (kameran jälkeen) ja skaala
    nakyma(x, y, D) { const d = max(D - s, 1e-3); return [CX + ((x - CX) * D - (P[0] - CX)) / d, CY + ((y - CY) * D - (P[1] - CY)) / d, D / d]; },
    nakyy(D) { return D - s > 0.02; },
    // näkymän piste (esim. K.p3:n tulos) -> syvyyden D tason kuvakoordinaatit (nakyma-funktion käänteis)
    tasolle(v, D) { const d = D - s; return [CX + ((v[0] - CX) * d + (P[0] - CX)) / D, CY + ((v[1] - CY) * d + (P[1] - CY)) / D]; },
    _suorita() {
      const cs = lerp(1, KEHYS.skaala, kehysA), rot = KEHYS.kierto * kehysA;
      const pohja = () => { ctx.translate(ox + CX, CY); ctx.rotate(rot); ctx.scale(cs, cs); ctx.translate(-CX, -CY); };
      ctx.save();
      // kortti: paperireunus ja varjo
      if (kehysA > 0.001) {
        ctx.save(); pohja();
        const b = KEHYS.reuna * KUVA_W;
        ctx.shadowColor = KEHYS.varjo; ctx.shadowBlur = 28 * cs; ctx.shadowOffsetX = 10 * cs * valo.heitto[0] / 0.5; ctx.shadowOffsetY = 14 * cs;
        ctx.fillStyle = KEHYS.paperi; ctx.fillRect(-b, -b, KUVA_W + 2 * b, KUVA_H + 2 * b);
        ctx.shadowColor = 'transparent';
        ctx.fillStyle = KEHYS.teksti; ctx.font = `italic ${Math.round(b * 0.46)}px Georgia, 'Times New Roman', serif`;
        ctx.textBaseline = 'alphabetic'; ctx.textAlign = 'left';
        if (def.otsikko) ctx.fillText(def.otsikko, 0, KUVA_H + b * 0.7);
        ctx.restore();
      }
      pohja();
      ctx.beginPath(); ctx.rect(0, 0, KUVA_W, KUVA_H); ctx.clip();
      if (def.peili) { ctx.translate(KUVA_W, 0); ctx.scale(-1, 1); }   // koko kortin kuva peilattuna (kulkusuunta kotiin päin, kasikirjoitus 6.0 kohta 2); kehys ja kuvateksti eivät peilaudu
      tasot.sort((a, b) => (b.D - a.D) || (a.i - b.i));
      for (const L of tasot) {
        if (!L.pysyva && !K.nakyy(L.D)) continue;
        ctx.save();
        if (L.D < 1 && !L.pysyva && !L.eiHaivy) ctx.globalAlpha *= smooth(0.02, 0.14, L.D - s);   // P73: kameran ohittama etualan kerros häipyy, ei ponnahda pois
        if (!L.maailma) {
          const d = L.D - s, k = L.D / d;
          ctx.translate(CX - (CX * L.D + (P[0] - CX)) / d, CY - (CY * L.D + (P[1] - CY)) / d);
          ctx.scale(k, k);
        }
        L.f(ctx, K);
        ctx.restore();
      }
      ctx.restore();
    },
  };
  // palikat sidottuna K:hon (valo)
  for (const [n, f] of Object.entries(PALIKAT)) K[n] = (c, o) => f(c, o || {}, K);
  K.heittoVarjo = (c, o, piirra) => heittoVarjo(c, piirra ? { ...(o || {}), piirra } : (o || {}), K);
  return K;
}

// ------------------------------------------------------------------------------------------------------------------
// Apurit
// ------------------------------------------------------------------------------------------------------------------
// kaksi sävyä: muoto valon sävyllä, päälle sama muoto varjon puolelle siirrettynä pohjasävyllä (leikattu) -> valoreuna valon puolelle
function kaksiSavy(c, K, polku, vari, valoVari, leveys) {
  const L = K.valo.kohti;
  c.save();
  c.beginPath(); polku(c); c.fillStyle = valoVari || vari; c.fill();
  if (valoVari && leveys > 0) {
    c.clip();
    c.translate(-L[0] * leveys, -L[1] * leveys);
    c.beginPath(); polku(c); c.fillStyle = vari; c.fill();
  }
  c.restore();
}
function ellipsi(c, x, y, rx, ry, a = 0) { c.ellipse(x, y, max(rx, 0.01), max(ry, 0.01), a, 0, 2 * PI); }
// litteä latvuslohko: alapinta suora-ish, yläpinta kaari
function lohko(c, x, y, rx, ry, kal = 0) {
  c.moveTo(x - rx, y);
  c.bezierCurveTo(x - rx * 0.9, y - ry * 1.25 + kal * rx, x + rx * 0.9, y - ry * 1.25 - kal * rx, x + rx, y);
  c.bezierCurveTo(x + rx * 0.6, y + ry * 0.45, x - rx * 0.6, y + ry * 0.45, x - rx, y);
}

// ------------------------------------------------------------------------------------------------------------------
// Palikat. Kaikki: c = ctx, o = parametrit, K = kortti (valo, paletti). Koordinaatit = nykyisen tason kuvakoordinaatit.
// ------------------------------------------------------------------------------------------------------------------
const PALIKAT = {
  // taivas leveinä kaistoina: kaistat [{y, vari}] ylhäältä alas (y = kaistan yläreuna)
  taivas(c, o) {
    const k = o.kaistat || [];
    for (let i = 0; i < k.length; i++) {
      const y0 = i === 0 ? -4000 : k[i].y, y1 = i + 1 < k.length ? k[i + 1].y : (o.y1 ?? 5000);
      c.fillStyle = k[i].vari; c.fillRect(-4000, y0, 12000, y1 - y0 + 1);
    }
  },
  // aurinko/kuu kiekkona, kehät litteinä renkaina (suurin ensin)
  kiekko(c, o) {
    for (const r of (o.kehat || []).slice().sort((a, b) => b.r - a.r)) { c.beginPath(); ellipsi(c, o.x, o.y, o.r * r.r, o.r * r.r); c.fillStyle = r.vari; c.fill(); }
    c.beginPath(); ellipsi(c, o.x, o.y, o.r, o.r); c.fillStyle = o.vari; c.fill();
  },
  // pilvi: litteä pitkä muoto, yläreunassa muutama kumpu, alareuna suora; alaosa varjosävyllä
  pilvi(c, o, K) {
    const { x, y, l = 300, k = 40, siemen = 1, vari = '#fff', varjo } = o;
    const polku = (cc) => {
      cc.moveTo(x - l / 2, y);
      const n = 3 + floor(hash(siemen) * 3);
      let px = x - l / 2;
      for (let i = 0; i < n; i++) {
        const nx = x - l / 2 + (l * (i + 1)) / n, hh = k * (0.45 + 0.55 * hash(siemen * 7 + i)) * (i === 0 || i === n - 1 ? 0.6 : 1);
        cc.bezierCurveTo(px, y - hh * 1.3, nx, y - hh * 1.3, nx, y);
        px = nx;
      }
      cc.closePath();
    };
    kaksiSavy(c, K, polku, varjo || vari, vari, k * 0.35);
  },
  // vaara/harju: pehmeä selänne x0..x1, pohja y, korkeus h; täyttö alas. valo = valoreunan leveys
  vaara(c, o, K) {
    const { x0 = -500, x1 = 2400, y, h = 100, siemen = 1, vari, valoVari, valo = 6, profiili, alas = 3000 } = o;
    const f = profiili || ((x) => {
      const u = (x - x0) / (x1 - x0);
      let v = 0;
      for (let i = 0; i < 3; i++) { const a = hash(siemen + i * 3.1), fr = 1 + i * 1.7 + a; v += (0.6 / (i + 1)) * (0.5 + 0.5 * cos((u * fr + a) * 2 * PI)); }
      return v / 1.1;
    });
    const polku = (cc) => {
      cc.moveTo(x0, y + alas); cc.lineTo(x0, y - h * f(x0));
      for (let x = x0; x <= x1; x += 12) cc.lineTo(x, y - h * f(x));
      cc.lineTo(x1, y - h * f(x1)); cc.lineTo(x1, y + alas); cc.closePath();
    };
    kaksiSavy(c, K, polku, vari, valoVari, valo);
    return f;
  },
  // mänty: pitkä hieman kaartuva runko, latva muutamana litteänä, epäsäännöllisenä lohkona (kaksi päällekkäistä linssiä)
  manty(c, o, K) {
    const { x, y, h, siemen = 1, tuuli = 0, vari = '#222', valoVari, runko = vari, valo = 0.05 } = o;
    const kal = (hash(siemen) - 0.5) * 0.12 * h, tw = tuuli * 0.035 * h, kaari = (hash(siemen * 2.1) - 0.5) * 0.06 * h;
    const X = (u) => x + kal * u + kaari * sin(u * PI) + tw * u * u;   // u = 0 tyvi .. 1 latva
    const rw = h * 0.016;
    c.fillStyle = runko; c.beginPath();
    c.moveTo(X(0) - rw, y);
    for (let u = 0.2; u <= 0.96; u += 0.19) c.lineTo(X(u) - rw * (1 - 0.6 * u), y - u * h);
    for (let u = 0.96; u >= 0; u -= 0.19) c.lineTo(X(u) + rw * (1 - 0.6 * u), y - u * h);
    c.lineTo(X(0) + rw, y); c.fill();
    const n = 3 + floor(hash(siemen * 3.3) * 3), ala = 0.5 + 0.2 * hash(siemen * 4.4);
    for (let i = 0; i < n; i++) {
      const u = ala + (0.97 - ala) * (i / max(n - 1, 1)) + 0.03 * (hash(siemen * 5 + i) - 0.5);
      const ylin = i === n - 1;
      const side = ylin ? (hash(siemen * 6) - 0.5) * 0.4 : (i % 2 ? 1 : -1) * (0.25 + 0.45 * hash(siemen * 9 + i));
      const rx = h * (0.11 + 0.09 * hash(siemen * 11 + i)) * (ylin ? 1.35 : 1) * (0.75 + 0.35 * u);
      const ry = rx * (0.36 + 0.14 * hash(siemen * 13 + i));
      const cx = X(u) + side * rx * 0.75, cy = y - u * h;
      if (!ylin) { c.strokeStyle = runko; c.lineWidth = rw * 0.7; c.beginPath(); c.moveTo(X(u - 0.05), cy + ry * 0.8); c.quadraticCurveTo(X(u) + side * rx * 0.3, cy + ry * 0.4, cx, cy); c.stroke(); }
      const d2 = (hash(siemen * 17 + i) - 0.5) * rx * 0.7;
      kaksiSavy(c, K, (cc) => { lohko(cc, cx, cy, rx, ry, tuuli * 0.05); lohko(cc, cx + d2, cy - ry * 0.55, rx * 0.62, ry * 0.85, tuuli * 0.05); }, vari, valoVari, valo * h * 0.4);
    }
  },
  // kuusi: kapea kärkevä, sahalaitaiset kerrokset
  kuusi(c, o, K) {
    const { x, y, h, siemen = 1, tuuli = 0, vari = '#222', valoVari, leveys = 0.32, valo = 0.04 } = o;
    const n = 7 + floor(hash(siemen) * 4), tw = tuuli * 0.02 * h;
    const polku = (cc) => {
      cc.moveTo(x + tw, y - h);
      for (let i = 1; i <= n; i++) { const u = i / n, wd = leveys * h * 0.5 * u * (0.8 + 0.3 * hash(siemen + i)); cc.lineTo(x + wd + tw * (1 - u), y - h + u * h * 0.92); cc.lineTo(x + wd * 0.45 + tw * (1 - u), y - h + u * h * 0.92 - h * 0.02); }
      cc.lineTo(x + h * 0.02, y); cc.lineTo(x - h * 0.02, y);
      for (let i = n; i >= 1; i--) { const u = i / n, wd = leveys * h * 0.5 * u * (0.8 + 0.3 * hash(siemen + i + 50)); cc.lineTo(x - wd * 0.45 + tw * (1 - u), y - h + u * h * 0.92 - h * 0.02); cc.lineTo(x - wd + tw * (1 - u), y - h + u * h * 0.92); }
      cc.closePath();
    };
    kaksiSavy(c, K, polku, vari, valoVari, valo * h);
  },
  // koivu: valkoinen runko, mustat laikut, riippuva latvus lohkoina
  koivu(c, o, K) {
    const { x, y, h, siemen = 1, tuuli = 0, runko = '#F2EBDD', runkoV = '#B9AEA0', laikku = '#2A2630', lehti = '#3E4A3A', lehtiValo = '#7D8A55' } = o;
    const kal = (hash(siemen) - 0.5) * 0.1 * h, tw = tuuli * 0.03 * h;
    const X = (u) => x + kal * sin(u * 2.2) + tw * u * u;
    const rw = h * 0.028;
    const polku = (cc) => { cc.moveTo(X(0) - rw, y); for (let u = 0; u <= 1.001; u += 0.1) cc.lineTo(X(u) - rw * (1 - 0.7 * u), y - u * h); for (let u = 1; u >= -0.001; u -= 0.1) cc.lineTo(X(u) + rw * (1 - 0.7 * u), y - u * h); cc.closePath(); };
    kaksiSavy(c, K, polku, runkoV, runko, rw * 0.9);
    c.fillStyle = laikku;
    for (let i = 0; i < 16; i++) {
      const u = 0.05 + 0.85 * hash(siemen * 3 + i), ww = rw * (0.5 + 0.9 * hash(siemen * 5 + i)) * (1 - 0.6 * u);
      const yy = y - u * h, xx = X(u) + (hash(siemen * 7 + i) - 0.5) * rw;
      c.fillRect(xx - ww / 2, yy, ww, max(1.2, h * 0.006 * (0.5 + hash(i + siemen))));
    }
    // riippuvat oksat ja lehtilohkot
    for (let i = 0; i < 16; i++) {
      const u = 0.42 + 0.58 * hash(siemen * 17 + i), side = i % 2 ? 1 : -1;
      const bx = X(u), by = y - u * h, l = h * (0.07 + 0.08 * hash(siemen * 19 + i));
      const ex = bx + side * l + tuuli * l * 0.4, ey = by + l * 0.55;
      c.strokeStyle = laikku; c.lineWidth = max(1, rw * 0.18); c.beginPath(); c.moveTo(bx, by); c.quadraticCurveTo(bx + side * l * 0.6, by - l * 0.25, ex, ey); c.stroke();
      kaksiSavy(c, K, (cc) => { cc.moveTo(ex, ey - l * 0.45); cc.quadraticCurveTo(ex + l * 0.32, ey + l * 0.05, ex, ey + l * 0.42); cc.quadraticCurveTo(ex - l * 0.32, ey + l * 0.05, ex, ey - l * 0.45); }, lehti, lehtiValo, l * 0.1);
    }
  },
  // metsänreuna massana: yläreuna kuusenkärjistä ja männyn kupuista, täyttö alas
  metsanreuna(c, o, K) {
    const { x0, x1, y, h, siemen = 1, vari, valoVari, valo = 4, tiheys = 1 } = o;
    const polku = (cc) => {
      cc.moveTo(x0, y + 3000); cc.lineTo(x0, y);
      let x = x0, i = 0;
      while (x < x1) {
        const a = hash(siemen * 31 + i), ww = h * (0.18 + 0.22 * hash(siemen * 37 + i)) / tiheys, hh = h * (0.55 + 0.45 * a);
        if (hash(siemen * 41 + i) < 0.7) { cc.lineTo(x + ww * 0.5, y - hh); cc.lineTo(x + ww, y - hh * 0.55); }
        else { cc.quadraticCurveTo(x + ww * 0.5, y - hh * 1.15, x + ww, y - hh * 0.6); }
        x += ww; i++;
      }
      cc.lineTo(x1, y); cc.lineTo(x1, y + 3000); cc.closePath();
    };
    kaksiSavy(c, K, polku, vari, valoVari, valo);
  },
  // järvi: tasainen pinta kaistoina (kaistat [{y, vari}]) + vaakasuorat heijastusviivat; vaihe siirtää, amp pidentää
  jarvi(c, o) {
    const { y0, y1 = 3000, kaistat = [], viivat = 60, vaihe = 0, amp = 0.5, siemen = 1, vari = 'rgba(255,255,255,0.35)', kiilto, x0 = -1500, x1 = 3400 } = o;
    for (let i = 0; i < kaistat.length; i++) { const a = kaistat[i].y, b = i + 1 < kaistat.length ? kaistat[i + 1].y : y1; c.fillStyle = kaistat[i].vari; c.fillRect(x0, a, x1 - x0, b - a + 1); }
    for (let i = 0; i < viivat; i++) {
      const u = (i + 0.5) / viivat, yy = y0 + (y1 - y0) * u * u;               // tihenee horisonttiin
      const pak = 1 + 5 * u * u;
      const n = 2 + floor(hash(siemen + i) * 3);
      for (let j = 0; j < n; j++) {
        const hs = hash(siemen * 3 + i * 7 + j);
        let xx = x0 + (x1 - x0) * hash(siemen * 5 + i * 11 + j) + vaihe * (20 + 40 * hs) * (0.4 + u);
        xx = x0 + (((xx - x0) % (x1 - x0)) + (x1 - x0)) % (x1 - x0);
        const l = (30 + 120 * hs) * (0.5 + amp) * (0.4 + u);
        c.fillStyle = vari; c.fillRect(xx - l / 2, yy - pak / 2, l, pak);
      }
      if (kiilto) {   // valon kiiltopylväs: lyhyet vaaleat viivat valon alla
        const hw = kiilto.leveys * (0.5 + 1.2 * u), m = 2 + floor(hash(siemen * 9 + i) * 2);
        for (let j = 0; j < m; j++) {
          const hs = hash(siemen * 13 + i * 5 + j);
          const xx = kiilto.x + (hs - 0.5) * 2 * hw + sin(vaihe * (0.7 + hs) + i) * hw * 0.15;
          const l = hw * (0.25 + 0.5 * hash(i * 3 + j)) * (0.6 + 0.6 * amp);
          c.fillStyle = kiilto.vari; c.fillRect(xx - l / 2, yy - pak * 0.6, l, pak * 1.2);
        }
      }
    }
  },
  // lumi: hiutaleet siemenestä ja ajasta (deterministinen). t = aika (s), tuuli = sivuttaisvauhti (VAIN VAKIO: tuuli * t hyppää, jos tuuli muuttuu).
  // Muuttuva tuuli annetaan kuljettuna matkana tuuliMatka = tuulen integraali (S.voima(...).paikka(t)); silloin tuuli-kenttää ei käytetä.
  lumi(c, o) {
    const { t = 0, n = 200, siemen = 1, tuuli = 0, tuuliMatka = null, nopeus = 60, x0 = 0, x1 = KUVA_W, y0 = 0, y1 = KUVA_H, koko = 3, vari = '#fff' } = o;
    c.fillStyle = vari;
    const W = x1 - x0, H = y1 - y0;
    for (let i = 0; i < n; i++) {
      const a = hash(siemen + i * 1.7), b = hash(siemen * 3 + i * 2.3), sz = koko * (0.5 + hash(i * 5.1 + siemen));
      const v = nopeus * (0.6 + 0.8 * a) * (sz / koko);
      const yy = y0 + ((((b * H + v * t) % H) + H) % H);
      const xx = x0 + ((((a * W + (tuuliMatka == null ? tuuli * v * t : v * tuuliMatka) + 12 * sin(t * (0.5 + a) + i)) % W) + W) % W);
      c.beginPath(); ellipsi(c, xx, yy, sz, sz); c.fill();
    }
  },
  // tähdet: pisteinä ja muutama nelisakarainen; tuike = 0..1 parametri
  tahdet(c, o) {
    const { n = 120, siemen = 1, x0 = 0, x1 = KUVA_W, y0 = 0, y1 = 500, vari = '#fff', tuike = 0 } = o;
    c.fillStyle = vari;
    for (let i = 0; i < n; i++) {
      const x = x0 + (x1 - x0) * hash(siemen + i * 3.1), y = y0 + (y1 - y0) * hash(siemen * 7 + i * 1.3) ** 1.4, r = 0.8 + 1.8 * hash(i * 9.7 + siemen) ** 3;
      const k = 1 - tuike * 0.5 * (0.5 + 0.5 * sin(i * 2.3 + tuike * 7));
      if (r > 2.2) { c.beginPath(); c.moveTo(x, y - r * 2.5 * k); c.lineTo(x + r * 0.5, y); c.lineTo(x, y + r * 2.5 * k); c.lineTo(x - r * 0.5, y); c.closePath(); c.fill(); c.beginPath(); c.moveTo(x - r * 2 * k, y); c.lineTo(x, y + r * 0.45); c.lineTo(x + r * 2 * k, y); c.lineTo(x, y - r * 0.45); c.fill(); }
      else { c.beginPath(); ellipsi(c, x, y, r * k, r * k); c.fill(); }
    }
  },
  // ikkuna, jossa kaksi kynttilää. liekki 0..1 = liekin lepatus (parametrista)
  ikkuna(c, o) {
    const { x, y, w = 80, h = 100, kehys = '#F2EBDD', lasi = '#F2B35A', lasiV = '#C9783C', kynttila = '#FBF3E2', liekki = 0, valo = '#FFE6A8' } = o;
    c.fillStyle = kehys; c.fillRect(x - w / 2 - w * 0.1, y - h / 2 - w * 0.1, w * 1.2, h + w * 0.2);
    c.fillStyle = lasiV; c.fillRect(x - w / 2, y - h / 2, w, h);
    c.fillStyle = lasi; c.fillRect(x - w / 2, y - h / 2 + h * 0.18, w, h * 0.82);
    for (const dx of [-0.22, 0.22]) {
      const kx = x + dx * w, ky = y + h * 0.28, kh = h * 0.26, kw = w * 0.07;
      c.fillStyle = valo; c.beginPath(); ellipsi(c, kx, ky - kh - h * 0.06, w * 0.16, h * 0.16); c.globalAlpha = 0.45; c.fill(); c.globalAlpha = 1;
      c.fillStyle = kynttila; c.fillRect(kx - kw / 2, ky - kh, kw, kh);
      const lh = h * (0.09 + 0.02 * liekki * sin(dx * 40));
      c.fillStyle = valo; c.beginPath(); c.moveTo(kx, ky - kh - lh * 1.4); c.quadraticCurveTo(kx + kw * 0.9, ky - kh - lh * 0.3, kx, ky - kh); c.quadraticCurveTo(kx - kw * 0.9, ky - kh - lh * 0.3, kx, ky - kh - lh * 1.4); c.fill();
    }
    c.fillStyle = kehys; c.fillRect(x - w * 0.04, y - h / 2, w * 0.08, h); c.fillRect(x - w / 2, y - h * 0.08, w, h * 0.06);
  },
  // punamultamökki: x,y = tyven keskikohta, w leveys, h seinän korkeus
  mokki(c, o, K) {
    const { x, y, w = 300, h = 140, vari = '#9E3B2E', variV = '#6E2621', nurkka = '#F2EBDD', katto = '#3B3340', kattoV = '#26212B', ikkuna = true, liekki = 0 } = o;
    const L = K.valo.kohti, vasenValossa = L[0] < 0;
    const sw = w * 0.32;   // päätyseinä (3/4-kuva)
    const px = vasenValossa ? x - w / 2 : x + w / 2 - sw;
    // pitkä seinä ja pääty
    c.fillStyle = vasenValossa ? variV : vari; c.fillRect(x - w / 2 + (vasenValossa ? sw : 0), y - h, w - sw, h);
    c.fillStyle = vasenValossa ? vari : variV; c.fillRect(px, y - h, sw, h);
    // pääty (kolmio)
    c.beginPath(); c.moveTo(px, y - h); c.lineTo(px + sw / 2, y - h - sw * 0.55); c.lineTo(px + sw, y - h); c.closePath(); c.fill();
    // katto
    const kx0 = vasenValossa ? px + sw / 2 : x - w / 2 - 6, kx1 = vasenValossa ? x + w / 2 + 6 : px + sw / 2;
    c.fillStyle = katto; c.beginPath();
    if (vasenValossa) { c.moveTo(px + sw / 2, y - h - sw * 0.55); c.lineTo(kx1, y - h - sw * 0.55); c.lineTo(kx1 + 8, y - h + 4); c.lineTo(px + sw, y - h + 4); }
    else { c.moveTo(px + sw / 2, y - h - sw * 0.55); c.lineTo(kx0, y - h - sw * 0.55); c.lineTo(kx0 - 8, y - h + 4); c.lineTo(px, y - h + 4); }
    c.closePath(); c.fill();
    c.strokeStyle = kattoV; c.lineWidth = 5; c.beginPath(); c.moveTo(px - 4, y - h + 3); c.lineTo(px + sw / 2, y - h - sw * 0.55 - 3); c.lineTo(px + sw + 4, y - h + 3); c.stroke();
    // valkoiset nurkkalaudat
    c.fillStyle = nurkka;
    for (const nx of [x - w / 2, px, px + sw, x + w / 2]) c.fillRect(nx - 4, y - h, 8, h);
    if (ikkuna) PALIKAT.ikkuna(c, { x: vasenValossa ? x + w * 0.2 : x - w * 0.2, y: y - h * 0.55, w: h * 0.32, h: h * 0.4, liekki }, K);
  },
  // vene (soutuvene sivulta 3/4): x,y = vesirajan keskikohta, l pituus, keinu = kallistus (rad), suunta 1/-1
  vene(c, o, K) {
    const { x, y, l = 200, keinu = 0, vari = '#E9DCC6', variV = '#8E5B49', sisa = '#5B3B3A', heijastus = 'rgba(40,20,40,0.25)' } = o;
    const k = l * 0.16;
    c.save(); c.translate(x, y); c.rotate(keinu);
    // heijastus
    c.fillStyle = heijastus; c.beginPath(); c.moveTo(-l / 2, 0); c.quadraticCurveTo(0, k * 1.4, l / 2, 0); c.closePath(); c.fill();
    // sisäpuoli (näkyy reunan yli)
    c.fillStyle = sisa; c.beginPath(); c.moveTo(-l * 0.48, -k * 0.95); c.quadraticCurveTo(0, -k * 1.45, l * 0.5, -k * 1.05); c.quadraticCurveTo(0, -k * 0.65, -l * 0.48, -k * 0.95); c.fill();
    // kylki: ylä ja alasävy
    const kylki = (cc) => { cc.moveTo(-l * 0.5, -k * 0.95); cc.quadraticCurveTo(0, -k * 0.6, l * 0.52, -k * 1.1); cc.quadraticCurveTo(l * 0.42, 0, l * 0.2, 0); cc.lineTo(-l * 0.38, 0); cc.quadraticCurveTo(-l * 0.48, -k * 0.3, -l * 0.5, -k * 0.95); };
    kaksiSavy(c, K, kylki, variV, vari, k * 0.6);
    c.fillStyle = sisa; c.fillRect(-l * 0.1, -k * 1.05, l * 0.04, k * 0.25);
    c.restore();
  },
  // laituri 3D:nä (kutsu K.maailma-tasossa): keski [[X, D], ...] kaukaa lähelle, leveys (X-yks.), korkeus vedestä, lankkuja per syvyysyksikkö
  laituri(c, o, K) {
    const { keski, leveys = 90, korkeus = 22, kansi = '#C98B5A', kansiV = '#8A5A44', kylki = '#4A3440', tolppa = '#3A2A36', rako = '#6B4640', lankut = 30, heijastus = 'rgba(40,20,40,0.35)' } = o;
    const seg = [];
    for (let i = 0; i + 1 < keski.length; i++) {
      const [Xa, Da] = keski[i], [Xb, Db] = keski[i + 1];
      const n = max(2, Math.ceil(abs(Da - Db) * 40));
      for (let j = 0; j < n; j++) { const u0 = j / n, u1 = (j + 1) / n; seg.push([lerp(Xa, Xb, u0), lerp(Da, Db, u0), lerp(Xa, Xb, u1), lerp(Da, Db, u1)]); }
    }
    const nak = (D) => K.nakyy(D);
    // tolpat ja niiden heijastus (kaukaa lähelle)
    for (const [Xa, Da] of keski.length ? seg.map((q) => [q[0], q[1]]).filter((_, i) => i % 6 === 0) : []) {
      if (!nak(Da)) continue;
      for (const sx of [-0.45, 0.45]) {
        const a = K.p3(Xa + sx * leveys, korkeus, Da), b = K.p3(Xa + sx * leveys, -korkeus * 1.2, Da), wd = 5 * a[2];
        c.fillStyle = heijastus; c.fillRect(b[0] - wd / 2, K.p3(0, 0, Da)[1], wd, (b[1] - K.p3(0, 0, Da)[1]));
        c.fillStyle = tolppa; c.fillRect(a[0] - wd / 2, a[1], wd, K.p3(0, 0, Da)[1] - a[1]);
      }
    }
    for (const [Xa, Da, Xb, Db] of seg) {
      if (!nak(Db)) continue;
      const pa = (sx, Y, X, D) => K.p3(X + sx * leveys / 2, Y, D);
      // kylki (katsojaa kohti oleva reuna: oikea tai vasen sen mukaan, kumpi näkyy)
      const a1 = pa(1, korkeus, Xa, Da), b1 = pa(1, korkeus, Xb, Db), a2 = pa(-1, korkeus, Xa, Da), b2 = pa(-1, korkeus, Xb, Db);
      const ka = pa(1, korkeus * 0.35, Xa, Da), kb = pa(1, korkeus * 0.35, Xb, Db);
      c.fillStyle = kylki; c.beginPath(); c.moveTo(a1[0], a1[1]); c.lineTo(b1[0], b1[1]); c.lineTo(kb[0], kb[1]); c.lineTo(ka[0], ka[1]); c.closePath(); c.fill();
      const ka2 = pa(-1, korkeus * 0.35, Xa, Da), kb2 = pa(-1, korkeus * 0.35, Xb, Db);
      c.beginPath(); c.moveTo(a2[0], a2[1]); c.lineTo(b2[0], b2[1]); c.lineTo(kb2[0], kb2[1]); c.lineTo(ka2[0], ka2[1]); c.closePath(); c.fill();
      // kansi
      c.fillStyle = kansi; c.beginPath(); c.moveTo(a1[0], a1[1]); c.lineTo(b1[0], b1[1]); c.lineTo(b2[0], b2[1]); c.lineTo(a2[0], a2[1]); c.closePath(); c.fill();
      // varjopuoli kannen reunassa (valoa vastaan)
      const L = K.valo.kohti, vr = L[0] < 0 ? 1 : -1;
      const v1 = pa(vr, korkeus, Xa, Da), v2 = pa(vr, korkeus, Xb, Db), v3 = pa(vr * 0.72, korkeus, Xb, Db), v4 = pa(vr * 0.72, korkeus, Xa, Da);
      c.fillStyle = kansiV; c.beginPath(); c.moveTo(v1[0], v1[1]); c.lineTo(v2[0], v2[1]); c.lineTo(v3[0], v3[1]); c.lineTo(v4[0], v4[1]); c.closePath(); c.fill();
    }
    // lankkujen raot (vakioväli syvyydessä)
    c.strokeStyle = rako;
    for (const [Xa, Da, Xb, Db] of seg) {
      const k0 = Math.ceil(Db * lankut), k1 = floor(Da * lankut);
      for (let kk = k0; kk <= k1; kk++) {
        const D = kk / lankut; if (!nak(D)) continue;
        const u = (Da - D) / (Da - Db), X = lerp(Xa, Xb, u);
        const p1 = K.p3(X - leveys / 2, korkeus, D), p2 = K.p3(X + leveys / 2, korkeus, D);
        c.lineWidth = max(0.6, 1.2 * p1[2]); c.beginPath(); c.moveTo(p1[0], p1[1]); c.lineTo(p2[0], p2[1]); c.stroke();
      }
    }
  },
  // kaislat: n kortta tyvilinjalla x0..x1 (y), korkeus h; taipuma -1..1 (tuuli), vari
  kaislat(c, o) {
    const { x0, x1, y, h, n = 30, siemen = 1, taipuma = 0, vari = '#222', paksuus = 1 } = o;
    c.fillStyle = vari;
    for (let i = 0; i < n; i++) {
      const a = hash(siemen + i * 1.3), b = hash(siemen * 3 + i * 2.1), cc = hash(siemen * 5 + i * 0.7);
      const bx = x0 + (x1 - x0) * a, hh = h * (0.45 + 0.55 * b), lean = (cc - 0.5) * 0.25 * hh;
      const bend = taipuma * hh * (0.25 + 0.2 * cc) * (0.8 + 0.4 * b);
      const tx = bx + lean + bend, ty = y - hh + abs(bend) * 0.25;
      const w = h * 0.012 * paksuus * (0.7 + 0.6 * b);
      c.beginPath(); c.moveTo(bx - w, y); c.quadraticCurveTo(bx + lean * 0.4 - w * 0.6, y - hh * 0.55, tx, ty); c.quadraticCurveTo(bx + lean * 0.4 + w * 0.6, y - hh * 0.55, bx + w, y); c.closePath(); c.fill();
      if (i % 5 === 0) { const mx = bx + (lean + bend) * 0.78, my = y - hh * 0.78 + abs(bend) * 0.15; c.beginPath(); ellipsi(c, mx, my, w * 1.6, hh * 0.07, (lean + bend) / hh * 0.8); c.fill(); }
    }
  },
  // hahmo: keho.js + kontaktivarjo + heittovarjo valon suuntaan + valon sävy ja reunavalo. Piirrä K.taso(D)-tason sisällä.
  hahmo(c, o, K) { piirraHahmo(c, o, K); },
};

// ------------------------------------------------------------------------------------------------------------------
// Esinevarjo (13b): sama heittogeometria kuin hahmolla. K.heittoVarjo(c, {x, y, alfa, voima, pituus, leike, kehys}, piirra)
// ------------------------------------------------------------------------------------------------------------------
let BUFV = null;
function heittoVarjo(c, o, K) {
  const V = K.valo, piirra = o.piirra;
  const pit = o.pituus ?? 1, sx = V.heitto[0] * pit, sy = V.heitto[1] * pit;
  const a = (o.alfa ?? 0.55) * (o.voima ?? 1);
  if (typeof piirra !== 'function' || a <= 0.001 || (!sx && !sy)) return;
  const W = c.canvas.width, H = c.canvas.height, m = c.getTransform();
  if (!BUFV || BUFV.width < W || BUFV.height < H) BUFV = new OffscreenCanvas(Math.max(W, BUFV ? BUFV.width : 0), Math.max(H, BUFV ? BUFV.height : 0));
  // rajaus laitepikseleinä (valinnainen kehys = siluetin laatikko tason koordinaateissa [x0,y0,x1,y1]); muuten koko ruutu
  let bx = 0, by = 0, bw = W, bh = H;
  if (o.kehys) {
    const [x0, y0, x1, y1] = o.kehys, pts = [];
    for (const X of [x0, x1]) for (const Y of [y0, y1]) { pts.push([X, Y], [X - sx * (Y - o.y), o.y - sy * (Y - o.y)]); }
    const dv = pts.map(([X, Y]) => [m.a * X + m.c * Y + m.e, m.b * X + m.d * Y + m.f]);
    bx = Math.max(0, Math.floor(Math.min(...dv.map((q) => q[0])) - 3)); by = Math.max(0, Math.floor(Math.min(...dv.map((q) => q[1])) - 3));
    bw = Math.min(W, Math.ceil(Math.max(...dv.map((q) => q[0])) + 3)) - bx; bh = Math.min(H, Math.ceil(Math.max(...dv.map((q) => q[1])) + 3)) - by;
    if (bw <= 0 || bh <= 0) return;
  }
  const b = BUFV.getContext('2d');
  b.setTransform(1, 0, 0, 1, 0, 0); b.globalCompositeOperation = 'source-over'; b.globalAlpha = 1; b.clearRect(bx, by, bw, bh);
  b.save(); b.beginPath(); b.rect(bx, by, bw, bh); b.clip();
  b.setTransform(m); b.translate(o.x, o.y); b.transform(1, 0, -sx, -sy, 0, 0); b.translate(-o.x, -o.y);   // sama leikkaus kuin hahmolla (piirraHahmo kohta 1)
  piirra(b, K);
  b.restore();
  b.setTransform(1, 0, 0, 1, 0, 0); b.globalAlpha = 1; b.globalCompositeOperation = 'source-in'; b.fillStyle = V.varjo; b.fillRect(bx, by, bw, bh);
  b.globalCompositeOperation = 'source-over';
  c.save();
  if (o.leike) { c.beginPath(); o.leike(c, K); c.clip(); }
  c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'multiply'; c.globalAlpha = a;
  c.drawImage(BUFV, bx, by, bw, bh, bx, by, bw, bh);
  c.restore();
}

// ------------------------------------------------------------------------------------------------------------------
// Hahmo
// ------------------------------------------------------------------------------------------------------------------
let BUF = null, BUF2 = null;
const puskuri = (b, w, h) => { if (!b || b.width < w || b.height < h) b = new OffscreenCanvas(max(w, b ? b.width : 0), max(h, b ? b.height : 0)); return b; };
function piirraHahmo(c, o, K) {
  const { x, y, korkeus: h, suunta = 1, reppu = false } = o;   // reppu: keho.js:n moderni asu piirtää omansa
  const V = K.valo;
  // Keho piirretään TODELLISESSA ruutukoossaan (1080p-px): viivat, LOD ja kasvojen yksityiskohdat eivät skaalaudu zoomin mukana.
  const m = c.getTransform(), W = c.canvas.width, H = c.canvas.height, rs = H / 1080;
  const sc = sqrt(abs(m.a * m.d - m.b * m.c)), k1 = sc / rs;                     // tason skaala 1080p-px:inä
  const fx = m.a * x + m.c * y + m.e, fy = m.b * x + m.d * y + m.f;               // jalat laitepikseleinä
  const nt = (cc, ox, oy) => cc.setTransform((m.a / sc) * rs, (m.b / sc) * rs, (m.c / sc) * rs, (m.d / sc) * rs, fx - ox, fy - oy);
  const ko = { x: 0, y: 0, korkeus: h * k1, asento: o.asento, suunta, tuuli: o.tuuli ?? 0, tuuliHelma: o.tuuliHelma, tuuliTukka: o.tuuliTukka, maa: false };
  // 1. heittovarjo: siluetti leikattuna valon suuntaan (maan tasossa), multiply; valinnainen leike (alusta) ja pituus
  const pit = o.varjoPituus ?? 1, sx = V.heitto[0] * pit, sy = V.heitto[1] * pit;
  c.save();
  if (o.varjoLeike) { c.beginPath(); o.varjoLeike(c, K); c.clip(); }
  c.globalCompositeOperation = 'multiply'; c.globalAlpha = o.varjoAlfa ?? 0.55;
  nt(c, 0, 0); c.transform(1, 0, -sx, -sy, 0, 0);
  piirraKeho(c, { ...ko, siluetti: V.varjo });
  c.restore();
  // 2. kontaktivarjo
  // (Niko 7.12., P26: "musta pallo" hänen allaan pois.) Kontaktivarjo on vain pehmeä tummentuma siinä, missä jalat peittävät
  // taivaan valon maasta: reunaton liukuma, joka sulaa heittovarjon tyveen. Ei kovaa kiekkoa. o.kontakti 0..1 (0 = ilmassa).
  const ka = (o.kontakti ?? 0) * 0.34;   // oletus 0 (Niko P27: ei tummaa ellipsiä hahmon alla); kohtaus voi pyytää erikseen
  if (ka > 0.005) {
    c.save(); c.globalCompositeOperation = 'multiply'; c.globalAlpha = ka;
    c.translate(x + sx * h * 0.03, y + h * 0.003); c.scale(1, 0.16);
    const kr = h * 0.12, kg = c.createRadialGradient(0, 0, 0, 0, 0, kr);
    kg.addColorStop(0, V.varjo); kg.addColorStop(0.45, V.varjo); kg.addColorStop(1, 'rgba(255,255,255,0)');
    c.fillStyle = kg; c.beginPath(); c.arc(0, 0, kr, 0, 2 * PI); c.fill(); c.restore();
  }
  // 3. hahmo omaan puskuriin (laitepikseleinä, rajattuna)
  const kul = [[x - 0.75 * h, y - 1.1 * h], [x + 0.75 * h, y - 1.1 * h], [x - 0.75 * h, y + 0.05 * h], [x + 0.75 * h, y + 0.05 * h]].map(([px, py]) => [m.a * px + m.c * py + m.e, m.b * px + m.d * py + m.f]);
  const bx = max(0, floor(min(...kul.map((q) => q[0])))), by = max(0, floor(min(...kul.map((q) => q[1]))));
  const ex = min(W, Math.ceil(max(...kul.map((q) => q[0])))), ey = min(H, Math.ceil(max(...kul.map((q) => q[1]))));
  if (ex <= bx || ey <= by) return;
  const bw = ex - bx, bh = ey - by;
  BUF = puskuri(BUF, bw, bh); BUF2 = puskuri(BUF2, bw, bh);
  const b = BUF.getContext('2d'), r = BUF2.getContext('2d');
  b.setTransform(1, 0, 0, 1, 0, 0); b.clearRect(0, 0, bw + 2, bh + 2);
  nt(b, bx, by);
  const k = piirraKeho(b, ko);
  if (reppu && k) piirraReppu(b, k, ko, o.reppuVari || ['#3F5A6B', '#283B48', '#1E2A33']);
  // 4. valon sävy: valon puoli lämmin, varjon puoli valon varjoväri (kevyt), vain hahmon päällä
  b.setTransform(1, 0, 0, 1, 0, 0);
  b.globalCompositeOperation = 'source-atop';
  const L = V.kohti, cxp = bw / 2, cyp = bh / 2, R = max(bw, bh) / 2;
  const g = b.createLinearGradient(cxp + L[0] * R * 0.4, cyp + L[1] * R * 0.4, cxp - L[0] * R * 0.4, cyp - L[1] * R * 0.4);
  g.addColorStop(0, V.vari); g.addColorStop(1, V.varjo);
  b.globalAlpha = V.savy; b.fillStyle = g; b.fillRect(0, 0, bw, bh);
  b.globalAlpha = 1;
  // 5. reunavalo valon puolelle: maski miinus valoa kohti siirretty maski
  const rw = clamp(h * sc * 0.004, 1.0 * rs, 2.5 * rs);            // reunavalo enintään 2,5 px (1080p) zoomista riippumatta
  r.setTransform(1, 0, 0, 1, 0, 0); r.globalCompositeOperation = 'source-over'; r.clearRect(0, 0, bw + 2, bh + 2);
  r.drawImage(BUF, 0, 0);
  r.globalCompositeOperation = 'source-in'; r.fillStyle = V.vari; r.fillRect(0, 0, bw, bh);
  r.globalCompositeOperation = 'destination-out'; r.drawImage(BUF, -L[0] * rw, -L[1] * rw);
  b.globalCompositeOperation = 'source-atop'; b.globalAlpha = V.reuna; b.drawImage(BUF2, 0, 0);
  b.globalAlpha = 1; b.globalCompositeOperation = 'source-over';
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(BUF, 0, 0, bw, bh, bx, by, bw, bh); c.restore();
}
// reppu selässä (keho.js:n luurangon pisteistä): laukku rungon taakse, olkahihna eteen
function piirraReppu(b, k, o, [vari, variV, hihna]) {
  const Hpx = o.korkeus / 7.5, s = o.suunta === -1 ? -1 : 1;
  const Pt = (q) => [o.x + s * Hpx * q[0], o.y - Hpx * q[1]];
  const C = (x, y) => Pt(k.C(x, y));
  const muoto = (pts) => { b.beginPath(); pts.forEach((q, i) => (i ? b.lineTo(q[0], q[1]) : b.moveTo(q[0], q[1]))); b.closePath(); };
  b.save();
  b.globalCompositeOperation = 'destination-over';
  muoto([C(-0.35, -0.05), C(-0.95, -0.15), C(-1.08, -0.7), C(-1.02, -1.45), C(-0.35, -1.5)]); b.fillStyle = vari; b.fill();
  muoto([C(-0.6, -0.1), C(-0.95, -0.15), C(-1.08, -0.7), C(-1.02, -1.45), C(-0.7, -1.48)]); b.fillStyle = variV; b.fill();
  b.globalCompositeOperation = 'source-over';
  const a = C(-0.32, -0.02), m = C(0.05, -0.45), e = C(0.12, -1.05);
  b.strokeStyle = hihna; b.lineWidth = Hpx * 0.13; b.lineCap = 'round';
  b.beginPath(); b.moveTo(a[0], a[1]); b.quadraticCurveTo(m[0], m[1], e[0], e[1]); b.stroke();
  b.restore();
}

// Samat hyväksytyt piirrokset muualle (ilta.js, tasopino): palikka(nimi, ctx, parametrit, valo)
export const palikka = (nimi, c, o, valo = {}) => PALIKAT[nimi](c, o || {}, { valo: { kohti: [-0.8, -0.6], vari: '#FFE7B8', varjo: '#2E2440', heitto: [0.5, 0.2], reuna: 0.6, savy: 0.3, ...valo } });
