// huone.js – Lasikuula, T0 hiljainen huone: hänen maailmansa (vanha pysäkki k11) lasikuulana hyllyllä.
// VALO: yksi nimetty lähde, ikkunan kylmä yövalo vasemmalta (ikkunaa ei näy; seinälle ja hyllyn päälle putoaa vino ikkunan 2x2-valolaikku).
//   Varjot lähteestä poispäin (oikealle ja alas): kuulan varjo seinällä + lasin kaustinen, jalustan varjo hyllyn päällä.
// Kolme ikkunaa (aikajana.js, vedos 1): 219,93–228,16 (X7 loppu .. X8), 385,68–393,10 (X9 .. X10), 685,89–687,75 (X15, X16).
//
// ANKKURITAULUKKO (CLAUDE.md 1)
//   näkyvä asia / liike                                | cue / kanava                                   | aikavakio
//   hylly + kuula tärähtää (pieni, vaimenee)           | pudotus_003 (219,93)                           | 0,3 s / 0,9 s
//   pidätetty henki: pölyhiukkaset ja kuulan sisäinen aika seisovat | fermaatti_012 (222,5 .. 228,16)   | aikavauhti 0,04
//   hidas dolly kohti palloa (nopeus putoaa)           | fermaatti_012.alku                             | smoothstep 0,8 s
//   pisarat ja hiutaleet alkavat laskeutua             | cresc_kaari_004.alku (224,87)                  | vauhti 0,04 -> 1 smoothstep 2,7 s
//   X8 kamera lasin läpi (kuula täyttää kuvan)         | fermaatti_012.loppu - 2,0 -> loppu (228,16)    | smoothstep, log-zoom
//   joutsen lähestyy lasia sisältä, koko 1/syvyys      | aksentti_A_038 (385,68) -> aksentti_A_039      | vakionopeus syvyydessä
//   joutsenen siivenisku                               | S.voima(orkesteri_aanekkyys) integraali        | massa 2, kitka 1,2
//   isku: hylly tärähtää, kuula keinahtaa, höyhenrengas | aksentti_A_039 (388,02)                        | tärähdys 0,3 s, keinahdus 0,9 s
//   hiutaleet asettuvat pohjalle, joutsen poistuu       | fermaatti_027.alku (388,14) -> +3,9 s          | smoothstep
//   X10 kamera lasin läpi                              | ikkunan loppu 393,10 - 0,8                     | smoothstep, log-zoom
//   X15 ehjä pallo + särö                              | ikkunan alku 685,89 (0,3 s)                    | –
//   X15 pallo särkyy, sirut putoavat, neste valuu      | 685,89 + 0,30 = 686,19 (pyyhkäisyn loppu)       | inertia 0,08 s, g = 3 R/s2
//   X16 kamera särkyneen läpi                          | tahdin alku 686,96 -> 687,75                   | smoothstep, log-zoom
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { pallo, jalusta, kimalle, AINEET, puskuri, linssiSigma } from '../kuula.js';
import { kortti as pysakki } from './k11.js';

const PI2 = Math.PI * 2;
const BX = 960, YB = 792, DK = 400, RW = DK / 2;      // kuulan ja jalustan paikka maailmassa, lasin halkaisija
const VALO = [-0.85, -0.4];                           // suunta kohti ikkunaa
const KUULA_Y = YB - 0.36 * DK - RW + 0.06 * DK;      // lasin keskipiste (jalusta() palauttaa saman)
const PIVOT_Y = YB - 0.36 * DK;                       // lasin ja jalustan kosketuskohta
const LZ_ALL = Math.log(1500 / RW);                   // R x z = 1500 px: kuula täyttää kuvan
const IKKUNAT = [219.93, 385.68, 685.89], LOPUT = [228.16, 393.1, 687.75];   // aikajanan rajat (siirtymät X8, X10, X16)

const mid = (c) => (c.save(), c);
const ellipsi = (c, x, y, rx, ry, a = 0) => { c.beginPath(); c.ellipse(x, y, Math.max(rx, 0.01), Math.max(ry, 0.01), a, 0, PI2); };

function valmistele(S) {
  const cu = (id, fb) => { const c = S.cue(id); return c ? (c.t ?? c.alku) : fb; };
  const f12 = S.cue('fermaatti_012');
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const TA = (S.ev && S.ev.tahdin_alut) || [];
  return {
    tPud: cu('pudotus_003', 219.93), tFerm: f12 ? f12.alku : 222.5, tFermL: f12 ? f12.loppu : 228.16,
    tCresc: cu('cresc_kaari_004', 224.87),
    tSw0: cu('aksentti_A_038', 385.68), tIsku: cu('aksentti_A_039', 388.02), tAset: cu('fermaatti_027', 388.14),
    tSiru: IKKUNAT[2] + 0.30, tX16: TA.find((x) => Math.abs(x - 686.96) < 0.15) ?? 686.96,
    flap: S.voima((t) => 0.4 + A(t), { massa: 2, kitka: 1.2 }),
  };
}

// aikavauhti: 0,04 pidätetyssä hengessä, nousee 1:een cresc_kaari_004:stä (G = smoothstepin integraali)
const G = (u) => (u <= 0 ? 0 : u <= 1 ? u ** 3 - u ** 4 / 2 : 0.5 + (u - 1));
const AJAN_LEVEYS = 2.7;
function tK(t, V) {
  if (t > 300) return t;
  const a = V.tCresc;
  return t < a ? a + 0.04 * (t - a) : a + 0.04 * (t - a) + 0.96 * AJAN_LEVEYS * G((t - a) / AJAN_LEVEYS);
}
const tw = (t, V) => (t < 300 ? tK(t, V) : t * 0.15);   // pölyn aika

function lzIkkuna1(t, V) {   // hidas dolly: 0,016/s, hidastuu fermaatissa 0,005/s (smoothstep 0,8 s); sitten X8 log-zoom
  const x8a = V.tFermL - 2.0, e = Math.min(t, x8a);
  let l = 0;
  for (let s = IKKUNAT[0]; s < e;) { const ds = Math.min(0.05, e - s); l += ds * lerp(0.016, 0.005, smooth(V.tFerm - 0.4, V.tFerm + 0.4, s + ds / 2)); s += ds; }
  if (t <= x8a) return [l, 0];
  const u = clamp((t - x8a) / 2.0, 0, 1);
  return [l + 0.005 * (t - x8a) * (1 - u) ** 2 + (LZ_ALL - l) * smooth(0, 1, u), u];
}

// ---------------------------------------------------------------------------------------------------------------
function ikkunaValo(c, a) {   // vino 2x2 ikkunalaikku seinälle: yksi lähde, mullionien välit tummina
  const x0 = 330, y0 = 40, w = 250, h = 330, gap = 34, sh = 0.3;
  const g = c.createLinearGradient(0, y0, 0, y0 + 2 * h + gap);
  g.addColorStop(0, `rgba(150,186,232,${0.30 * a})`); g.addColorStop(1, `rgba(120,160,215,${0.10 * a})`);
  c.fillStyle = g; c.filter = 'blur(3px)';
  for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) {
    const px = x0 + i * (w + gap), py = y0 + j * (h + gap);
    c.beginPath(); c.moveTo(px, py); c.lineTo(px + w, py); c.lineTo(px + w + sh * h, py + h); c.lineTo(px + sh * h, py + h); c.closePath(); c.fill();
  }
  c.filter = 'none';
}

function joutsenPiirto(c, x, y, sz, suunta, kulma, kor, alfa) {   // yksinkertainen valkoinen siluetti, sivulta; kor = siiven asento -1..1
  c.save(); c.translate(x, y); c.rotate(kulma); c.scale(suunta * sz, sz); c.globalAlpha = alfa;
  const siipi = (dx, vari) => {
    c.fillStyle = vari; c.beginPath(); c.moveTo(dx + 0.32, -0.04);
    c.quadraticCurveTo(dx + 0.05, -0.55 * kor - 0.05, dx - 0.35, -1.05 * kor - 0.02);
    c.quadraticCurveTo(dx - 0.45, -0.4 * kor, dx - 0.4, -0.02); c.closePath(); c.fill();
  };
  siipi(0.1, '#B7C4D8');
  c.fillStyle = '#B9C6DA'; ellipsi(c, 0, 0.04, 0.56, 0.2, -0.12); c.fill();
  c.fillStyle = '#F4F7FB'; ellipsi(c, 0, -0.01, 0.55, 0.18, -0.12); c.fill();
  c.beginPath(); c.moveTo(-0.5, -0.03); c.lineTo(-0.95, -0.12); c.lineTo(-0.5, 0.07); c.closePath(); c.fill();
  c.strokeStyle = '#F4F7FB'; c.lineWidth = 0.1; c.lineCap = 'round';
  c.beginPath(); c.moveTo(0.45, -0.06); c.bezierCurveTo(0.7, -0.14, 0.62, -0.5, 0.8, -0.56); c.stroke();
  ellipsi(c, 0.86, -0.57, 0.09, 0.063, 0.1); c.fillStyle = '#F4F7FB'; c.fill();
  c.fillStyle = '#C8B48E'; c.beginPath(); c.moveTo(0.93, -0.595); c.lineTo(1.06, -0.56); c.lineTo(0.93, -0.545); c.closePath(); c.fill();
  siipi(0, '#F4F7FB');
  c.restore();
}

// joutsenen tila ajan funktiona: {u, v} pallon yksikköympyrässä (ruudulla), koko (siipi/R), alfa, kulma, siipi
function joutsen(t, V) {
  if (t < V.tSw0 || t > V.tIsku + 3) return null;
  const ph = V.flap.paikka(t) * PI2 * 2.0;
  const S0 = [-0.38, 0.3], T0 = [0.06, -0.04];
  if (t <= V.tIsku) {
    const u = (t - V.tSw0) / (V.tIsku - V.tSw0), d = 1 - 0.84 * u;
    return { u: lerp(S0[0], T0[0], u), v: lerp(S0[1], T0[1], u), koko: 0.09 / d, alfa: smooth(0, 0.12, u), kulma: -0.28, kor: Math.sin(ph) };
  }
  const tau = t - V.tIsku, e = smooth(0, 1.8, tau);
  return { u: T0[0] - 0.15 * e, v: T0[1] + 0.35 * e, koko: 0.56 - 0.40 * smooth(0, 1.6, tau), alfa: 1 - smooth(1.0, 2.6, tau), kulma: -0.28 + 0.9 * e, kor: Math.sin(ph) * (1 - 0.5 * smooth(0, 1.5, tau)) };
}

function huoneTausta(x, w, h) {   // pallon takana ylösalaisin: ikkuna (kirkas) ja hyllyn reuna; muu pimeää
  x.fillStyle = '#04070D'; x.fillRect(0, 0, w, h);
  x.fillStyle = '#C9DCF4'; x.fillRect(180, 120, 520, 560);
  x.fillStyle = '#04070D'; x.fillRect(180 + 250, 120, 20, 560); x.fillRect(180, 120 + 270, 520, 20);
  x.fillStyle = '#1B2740'; x.fillRect(0, 800, w, 60);
}

// sirut: renkaat x säteet iskupisteestä, normalisoitu lasin säteeseen (sama kuvio kuin kuula.js saro vaihe 3)
const SIRU_KULMAT = [0.1, 0.52, 0.95, 1.4, 1.83, 2.3, 2.72, 3.2, 3.7, 4.15, 4.6, 5.05, 5.5, 5.9], SIRU_RENKAAT = [0, 0.22, 0.52, 1.0];
const IX = -0.38, IY = -0.38;
const SIRUT = (() => {
  const hit = (ang) => { const dx = Math.cos(ang), dy = Math.sin(ang), b = IX * dx + IY * dy, cc = IX * IX + IY * IY - 1, D = Math.sqrt(Math.max(0, b * b - cc)); return -b + D; };
  const out = [], N = SIRU_KULMAT.length;
  for (let k = 0; k < N; k++) {
    const a0 = SIRU_KULMAT[k], a1 = SIRU_KULMAT[(k + 1) % N] + (k + 1 === N ? PI2 : 0);
    for (let j = 0; j < SIRU_RENKAAT.length - 1; j++) {
      const pt = (ang, f) => { const d = hit(ang) * f; return [IX + Math.cos(ang) * d, IY + Math.sin(ang) * d]; };
      const P = [pt(a0, SIRU_RENKAAT[j]), pt(a1, SIRU_RENKAAT[j]), pt(a1, SIRU_RENKAAT[j + 1]), pt(a0, SIRU_RENKAAT[j + 1])];
      const cx = P.reduce((s, p) => s + p[0], 0) / 4, cy = P.reduce((s, p) => s + p[1], 0) / 4;
      const dx = cx - IX, dy = cy - IY, l = Math.hypot(dx, dy) || 1, h1 = hash(k * 7.7 + j * 3.1 + 2), h2 = hash(k * 4.3 + j * 9.9 + 5);
      out.push({ P, cx, cy, dx: dx / l, dy: dy / l, sp: (1.5 - 0.3 * j) * (0.7 + 0.6 * h1), w: (h2 - 0.5) * 5 });
    }
  }
  return out;
})();

// ---------------------------------------------------------------------------------------------------------------
function kuva(c, t, S, V) {
  const ikk = t < 300 ? 0 : t < 600 ? 1 : 2;
  const alku = IKKUNAT[ikk], loppu = LOPUT[ikk], tk = tK(t, V), twt = tw(t, V);
  // ---- kamera ----
  let lz = 0, cx = 960, cy = 560, siirt = 0;
  if (ikk === 0) { [lz, siirt] = lzIkkuna1(t, V); cy = lerp(560, KUULA_Y, smooth(0, 1, siirt)); }
  else if (ikk === 1) {
    const xa = loppu - 0.8, e = Math.min(t, xa), u = clamp((t - xa) / 0.8, 0, 1), l0 = 0.004 * (e - alku);
    lz = l0 + (LZ_ALL - l0) * smooth(0, 1, u); siirt = u; cy = lerp(560, KUULA_Y, smooth(0, 1, u));
  } else {
    const xa = V.tX16, e = Math.min(t, xa), u = clamp((t - xa) / (loppu - xa), 0, 1), l0 = 0.004 * (e - alku);
    lz = l0 + (Math.log(3.6) - l0) * smooth(0, 1, u); siirt = u; cy = lerp(560, KUULA_Y, smooth(0, 1, u));
  }
  const z = Math.exp(lz), sx = (x) => 960 + (x - cx) * z, sy = (y) => 540 + (y - cy) * z;
  const M = () => { c.translate(960, 540); c.scale(z, z); c.translate(-cx, -cy); };
  // ---- tärähdys ja keinahdus ----
  const ev = ikk === 0 ? [[V.tPud, 0.45]] : ikk === 1 ? [[V.tIsku, 1]] : [];
  let dy = 0, th = 0;
  for (const [te, am] of ev) { const d = t - te; if (d < 0) continue; dy += am * 4 * Math.exp(-d / 0.3) * Math.sin(PI2 * 7 * d); th += am * 0.09 * Math.exp(-d / 0.9) * Math.sin(PI2 * 1.1 * d); }
  const R = RW * z, X = sx(BX), Y = sy(KUULA_Y + dy);

  // ---- seinä + valolaikku ----
  c.save(); c.setTransform(c.getTransform());
  c.fillStyle = '#070C16'; c.fillRect(-100, -100, 2120, 1280);
  c.save(); M();
  const wg = c.createLinearGradient(0, -200, 0, 1000); wg.addColorStop(0, '#0A111D'); wg.addColorStop(1, '#101A2B');
  c.fillStyle = wg; c.fillRect(-2500, -1500, 7000, 3200);
  ikkunaValo(c, 1);
  // pölyhiukkaset valossa: aika = tw (pysähtyy pidätetyssä hengessä)
  for (let i = 0; i < 70; i++) {
    const h1 = hash(i * 3.1), h2 = hash(i * 5.7 + 1), h3 = hash(i * 7.9 + 2);
    const px = 360 + h1 * 760 + 14 * Math.sin(twt * 0.35 + h3 * 6), py = 50 + ((h2 * 700 - twt * 7 * (0.4 + h3)) % 700 + 700) % 700;
    const lit = smooth(0, 0.15, (px - 330 - 0.3 * (py - 40)) / 560) * 0.9 + 0.1;
    c.globalAlpha = 0.55 * lit * (0.5 + 0.5 * Math.sin(twt * 0.8 + h1 * 20)); c.fillStyle = '#CFE0F5';
    c.beginPath(); c.arc(px, py, 1.3 + 1.4 * h3, 0, PI2); c.fill();
  }
  c.globalAlpha = 1;
  // hyllyn alla varjo seinällä (valo vasemmalta: varjo alas oikealle)
  const hg = c.createLinearGradient(0, YB + 70, 0, YB + 190); hg.addColorStop(0, 'rgba(2,4,8,0.55)'); hg.addColorStop(1, 'rgba(2,4,8,0)');
  c.fillStyle = hg; c.fillRect(-2500, YB + 70 + dy, 7000, 120);
  c.save(); c.translate(0, dy);
  // kannattimet
  c.fillStyle = '#1A110B'; for (const bx of [560, 1360]) { c.beginPath(); c.moveTo(bx - 14, YB + 62); c.lineTo(bx + 14, YB + 62); c.lineTo(bx + 14, YB + 150); c.closePath(); c.fill(); }
  // lauta: yläpinta (valon puolelta vaaleampi), etureuna, alareuna
  c.fillStyle = '#33261E'; c.fillRect(-2500, YB, 7000, 16);
  c.fillStyle = '#4A382B'; c.globalAlpha = 0.5; c.fillRect(-2500, YB, 7000, 4); c.globalAlpha = 1;
  c.fillStyle = '#1C1410'; c.fillRect(-2500, YB + 16, 7000, 46);
  c.fillStyle = '#3E2E24'; c.fillRect(-2500, YB + 16, 7000, 3);
  c.fillStyle = '#150D08'; c.fillRect(-2500, YB + 58, 7000, 4);
  // ikkunan valo hyllyn päällä
  c.fillStyle = 'rgba(160,196,240,0.30)'; c.filter = 'blur(2px)';
  c.beginPath(); c.moveTo(430, YB); c.lineTo(660, YB); c.lineTo(640, YB + 15); c.lineTo(400, YB + 15); c.closePath(); c.fill();
  c.beginPath(); c.moveTo(700, YB); c.lineTo(950, YB); c.lineTo(930, YB + 15); c.lineTo(680, YB + 15); c.closePath(); c.fill(); c.filter = 'none';
  // jalustan varjo hyllyn päällä (oikealle)
  c.fillStyle = 'rgba(2,4,8,0.5)'; c.filter = 'blur(3px)'; ellipsi(c, BX + 190, YB + 8, 150, 6); c.fill(); c.filter = 'none';
  c.restore();
  // kuulan varjo seinällä + kaustinen (lasi kokoaa valon varjon sisään); keinahdus siirtää niitä
  const sw = RW * th, sv = ikk === 2 ? 1 - smooth(V.tSiru, V.tSiru + 0.25, t) : 1;   // särkyessä varjo ja kaustinen häviävät
  c.fillStyle = `rgba(2,4,8,${0.42 * sv})`; c.filter = 'blur(9px)'; ellipsi(c, BX + 120 + sw, KUULA_Y + dy + 46, RW * 0.98, RW * 0.98); c.fill();
  c.fillStyle = `rgba(190,214,244,${0.30 * sv})`; c.filter = 'blur(4px)'; ellipsi(c, BX + 150 + sw, KUULA_Y + dy + 62, RW * 0.26, RW * 0.17, -0.3); c.fill(); c.filter = 'none';
  // jalusta
  c.save(); c.translate(0, dy);
  jalusta(c, { x: BX, y: YB + 2, d: DK, valo: VALO });
  c.restore();
  c.restore();
  // vinjetti ennen kuulaa: kuula on kuvan kirkkain ja ainoa väri
  const vg = c.createRadialGradient(960, 540, 300, 960, 540, 1250); vg.addColorStop(0, 'rgba(3,6,12,0)'); vg.addColorStop(1, 'rgba(3,6,12,0.7)');
  c.fillStyle = vg; c.fillRect(-100, -100, 2120, 1280);
  c.restore();

  // ---- kuula ----
  const pivX = sx(BX), pivY = sy(PIVOT_Y + dy);
  const riko = ikk === 2 && t >= V.tSiru;
  const jo = joutsen(t, V);
  const asettunut = ikk === 1 ? smooth(V.tAset, V.tAset + 3.9, t) : 0;
  const rav = ikk === 1 ? { ravistukset: [V.tIsku], ravistusVoima: [0.3] } : {};
  const laatu = R > 500 ? 1.4 : R > 250 ? 1.2 : 1.0;
  const kuulaO = (x, y, r, sa) => ({
    x, y, r, t: tk, S, nimi: 'huone', laatu,
    sisa: (x2) => {
      pysakki.piirraKuvaan(x2, tk, 1920, 1080, S, { x: 960, y: 560, zoom: 1, esine: true });
      if (jo) {   // joutsen sisällä: sijainti ruudun yksikköympyrässä -> linssin lähdekoordinaatit
        const rho = Math.hypot(jo.u, jo.v), sg = rho > 1e-4 ? linssiSigma(Math.min(rho, 1), 0.96) / rho : 0.746;
        joutsenPiirto(x2, 960 + jo.u * sg * 560, 600 + jo.v * sg * 560, jo.koko * 560 * Math.max(0.75, sg) * 0.62, 1, jo.kulma, jo.kor, jo.alfa);
      }
    },
    sisaKeski: [960, 600], sisaSade: 560,
    tausta: huoneTausta, taustaKeski: [960, 540], taustaSade: 900, taustaAlfa: 0.35,
    kimalle: { ...AINEET.pysakki, maara: 900, mittakaava: 1.05, siemen: 5, ...rav, kasa: { x, y: y + r * 0.62, rx: r * 0.5, ry: r * 0.18 }, asettunut, valo: [-0.6, -0.8] },
    valo: VALO, valoVari: '#D8E6F8', ymparisto: '#5A7CAB', rengas: 1.1, kuiva: true, marka: 0, saro: sa,
  });
  // pisarat (laskeutuminen): ankkuri cresc_kaari_004; paikallaan ennen sitä
  const pisarat = (x, y, r) => {
    if (ikk !== 0) return;
    const a = V.tCresc, vm = 0.12 * AJAN_LEVEYS * G((t - a) / AJAN_LEVEYS) * (t >= a ? 1 : 0);
    c.save(); c.beginPath(); c.arc(x, y, r * 0.93, 0, PI2); c.clip();
    c.strokeStyle = 'rgba(226,238,252,0.85)'; c.fillStyle = 'rgba(226,238,252,0.9)'; c.lineCap = 'round';
    for (let i = 0; i < 46; i++) {
      const aa = PI2 * hash(i * 4.17 + 1.3), rr = Math.sqrt(hash(i * 2.91 + 7.7)) * 0.9;
      const px = x + Math.cos(aa) * rr * r + Math.sin(twt * 0.3 + i) * 0.004 * r, py = y + Math.sin(aa) * rr * r + vm * r * (0.6 + 0.8 * hash(i * 6.3)) + Math.sin(twt * 0.25 + i * 2) * 0.004 * r;
      const len = r * (0.03 + 0.02 * hash(i * 1.9)), w = Math.max(1, r * 0.007);
      c.lineWidth = w; c.beginPath(); c.moveTo(px, py - len); c.lineTo(px, py); c.stroke();
      c.beginPath(); c.arc(px, py, w * 1.1, 0, PI2); c.fill();
    }
    c.restore();
  };
  const sa = ikk === 2 ? 2 : 0;
  if (!riko) {
    c.save(); c.translate(pivX, pivY); c.rotate(th); c.translate(-pivX, -pivY);
    pallo(c, kuulaO(X, Y, R, sa));
    pisarat(X, Y, R);
    if (ikk === 1 && t >= V.tIsku) {   // höyhenrengas iskukohdassa
      const tau = t - V.tIsku, rr = (0.03 + 0.22 * smooth(0, 0.55, tau)) * R, a = 0.6 * (1 - smooth(0, 0.6, tau));
      if (a > 0.01) {
        const hx = X + 0.06 * R * 1.34, hy = Y - 0.04 * R * 1.34;
        c.save(); c.beginPath(); c.arc(X, Y, R * 0.95, 0, PI2); c.clip(); c.globalAlpha = a; c.strokeStyle = '#F4F7FB'; c.lineWidth = Math.max(1, R * 0.008);
        c.beginPath(); c.arc(hx, hy, rr, 0, PI2); c.stroke();
        for (let i = 0; i < 10; i++) { const an = PI2 * i / 10 + 0.3 * hash(i), r0 = rr * 1.1, r1 = rr * (1.1 + 0.35 * hash(i * 3.3 + 1)); c.beginPath(); c.moveTo(hx + Math.cos(an) * r0, hy + Math.sin(an) * r0); c.lineTo(hx + Math.cos(an) * r1, hy + Math.sin(an) * r1); c.stroke(); }
        c.restore();
      }
    }
    c.restore();
  } else {
    // ---- särkyminen: pallo piirretään puskuriin ja jaetaan siruiksi; sisältö lähtee siruissa ----
    const dt = t - V.tSiru, bw = Math.ceil(Math.min(2 * R + 8, 2400)), b = puskuri('huone_siru', bw, bw), bx = b.getContext('2d');
    const kR = Math.min(R, (bw - 8) / 2);
    bx.setTransform(1, 0, 0, 1, 0, 0); bx.globalAlpha = 1; bx.clearRect(0, 0, bw, bw);
    pallo(bx, kuulaO(bw / 2, bw / 2, kR, 0));
    const tauI = 0.08, g = 3 * R;
    const siirtyma = (s) => s * (dt - tauI * (1 - Math.exp(-dt / tauI)));
    for (const s of SIRUT) {
      const ox = s.dx * s.sp * R, oy = s.dy * s.sp * R, ex = siirtyma(1) * ox, ey = siirtyma(1) * oy + 0.5 * g * dt * dt;
      const X0 = X + s.cx * R + ex, Y0 = Y + s.cy * R + ey;
      c.save(); c.translate(X0, Y0); c.rotate(s.w * dt);
      c.beginPath(); s.P.forEach((p, q) => ((q ? c.lineTo : c.moveTo).call(c, (p[0] - s.cx) * R, (p[1] - s.cy) * R))); c.closePath();
      c.save(); c.clip(); c.drawImage(b, -(bw / 2 + s.cx * kR) , -(bw / 2 + s.cy * kR), bw, bw); c.restore();
      c.strokeStyle = 'rgba(8,14,24,0.6)'; c.lineWidth = Math.max(1, R * 0.008); c.stroke();
      c.save(); c.translate(-R * 0.004, -R * 0.004); c.strokeStyle = 'rgba(236,246,255,0.7)'; c.lineWidth = Math.max(0.8, R * 0.004); c.stroke(); c.restore();
      c.restore();
    }
    // neste: pisaroita lähtee pohjalta ja putoaa hyllylle; lätäkkö kasvaa
    c.save(); c.fillStyle = 'rgba(150,176,214,0.75)';
    const hy = sy(YB + dy);
    for (let i = 0; i < 18; i++) {
      const h1 = hash(i * 2.3 + 1), h2 = hash(i * 5.1 + 3), y0 = Y + R * (0.3 + 0.6 * h1) , x0 = X + (h2 - 0.5) * 1.3 * R, d2 = dt - 0.05 * i * h1;
      if (d2 <= 0) continue;
      const py = Math.min(y0 + 0.5 * g * 0.7 * d2 * d2, hy);
      if (py >= hy) continue;
      ellipsi(c, x0 + (h2 - 0.5) * 0.3 * R * d2, py, R * 0.012, R * 0.028); c.fill();
    }
    const lk = smooth(0.25, 1.6, dt);
    c.fillStyle = 'rgba(120,150,196,0.4)'; ellipsi(c, X, hy + 5 * z, R * 1.2 * lk, R * 0.05 * lk); c.fill();
    c.fillStyle = 'rgba(230,240,255,0.5)'; ellipsi(c, X - R * 0.3 * lk, hy + 3 * z, R * 0.35 * lk, R * 0.012 * lk); c.fill();
    c.restore();
  }
}

export const kortti = teeKortti({
  id: 'huone', paletti: { tausta: '#070C16' }, valo: { kohti: [-0.85, -0.4] }, valmistele,
  kamera: () => ({ x: 960, y: 540, zoom: 1, kehys: 0 }),
  piirra(K, t, S, V) { K.pysyva((c) => kuva(c, t, S, V)); },
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
