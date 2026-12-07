// k09 "Korpi yöllä" – versio 3 (käsikirjoitus v3 K09). Kirjasto: visual/kortti.js (+ tunturi.js: hahmo, ruutuleike, kortti_esine.js: kortti).
// VALONLÄHDE (13b): vain hänen otsalamppunsa (linssi pään edessä, keila th kulkusuuntaan oikealle); rungot heittävät varjon säteittäin lampusta poispäin, hahmo on lampun takana: tumma, vain keilan takaisinheijastus kajastaa lampun puolta.
// Ikikuusikko yöllä, naavaa. Hänen otsalamppunsa keila on kuvan ainoa valo: leveä vaakasuora kiila kulkusuuntaan paljastaa rungot
// ja naavan lämpiminä väripintoina, muu on lähes musta-sinistä siluettimetsää. Haluaa oikaista metsän läpi · kulkee otsalampun
// kanssa, raivaa oksia · pöllö; runko murtuu käsiin · eksynyt. Ei reunusta (kehys = 0).
// Käyttö: visual/index.html?kohtaus=k09
//
// ANKKURITAULUKKO (CLAUDE.md 1; viisi musiikkikerrosta käsikirjoitus §3.4 omilla riveillään)
//   KERROS 1 PULSSI JA RYTMI
//   kävely: askel (paikka) ja vauhti           | integroitu orkesteri_aanekkyys (S.voima m1.2 k2), pysähdykset cueista | askelen pituus = kuljettu matka (tukijalka lukittu maahan)
//   lamppu vilkkuu, pisara naavasta per sävel  | S.ev.iskut (tahdin iskut) aksentti_B_083.t .. fermaatti_016.alku (toistuva sävel) | vilkku 0.22 s, pisara putoaa g:llä
//   pöllön siipien lyönti (ylös ja alas)       | S.ev.iskut (yksi lyönti per isku), aksentti_A_026:sta        | vaihe = iskun järjestysluku + osuus
//   KERROS 2 MELODIA
//   kaanon: keilan käänne löytää rungon        | aksentti_B-cuet (matalat iskut) K09:n sisällä                | 0.08 s ennen, 0.5 s siirtymä
//   kaanon: sama käänne viiveellä syvemmällä   | sama keilan kulma hetkellä t - TAU; TAU = aksentti_B-cuejen välien mediaani | viive mitattu cueista
//   pää nousee kuuntelemaan                    | korkea_askel_024 (keilan kulma ylös)                         | 0.4 s ennen, 1.2 s jälkeen
//   höyhen leijuu alas, keinuu iskuittain      | dim_aalto_020.alku (laskeva dynamiikka = laskeva oboekuvio; PROXY, ei omaa cueta) | putoaminen: S.voima g:llä ja kitkalla, keinunta S.ev.iskut
//   KERROS 3 BASSO JA URKUPISTE = MAA
//   hän raivaa oksan (käsi + oksan jousi)      | aksentti_B-cuet kävelyn aikana (väh. 0.7 s välein)            | käsi 0.4 s ennen, oksa S.voima-jousi
//   kävely loppuu kaatuneen rungon eteen       | aksentti_B_090 .. aksentti_B_091                              | smoothstep
//   tarttuu runkoon, keila laskee runkoon      | aksentti_B_090 .. aksentti_B_091                              | –
//   runko murtuu kahtia, säleet lentävät       | aksentti_A_027                                               | murtuma 0.12 s, säleet 0.9 s
//   päästää irti: palat putoavat, lamppu hiipuu| fermaatti_017.alku .. fermaatti_018.alku (+1.2 s)            | putoaminen 0.7 s
//   KERROS 4 SOITIN = KUKA LIIKKUU
//   naava ja oksat heiluvat (jouset = maa)     | orkesteri_aanekkyys + jouset_arco (S.kanava), S.voima         | –
//   kaksi valopistettä pimeässä (huilut, oboet)| aksentti_B_083.t (ohut tekstuuri alkaa), kirkkaus korkea + puupuhaltimet (S.pehmea) | sisään 0.8 s
//   keilan kirkkaus (korkea = puhaltimet)      | korkea S.pehmea                                              | 0.2 / 1.0
//   kortti ruutu 5 (vilkaisu, rintaa vasten)   | cresc_kaari_004.alku .. +1.5 s                               | käsi alas 0.5 s
//   otsalamppu syttyy                          | cresc_aalto_020.alku                                          | 0.25 s
//   pysähtyy ja kuuntelee, jalka ilmassa; keila hiipuu ja palaa | fermaatti_013 / _014 / _015 / _016       | sin(pi u) fermaatin sisällä, 45 %
//   kuuntelee: käsi korvalle                   | dim_aalto_018.alku .. fermaatti_013.loppu                     | 0.5 s sisään, 0.5 s ulos
//   puolikuva kasvoista lampun kajossa         | fermaatti_013 ja fermaatti_016                                | 1.5 s sisään, 0.9 s ulos
//   KERROS 5 PIDETYT SÄVELET JA SISÄÄNTULOT
//   toistuva sävel = jalka ilmassa, pysähdys   | aksentti_B_083.t .. fermaatti_016.alku                        | 0.3 / 0.5 s
//   käsi korvalle pidetyn sävelen ajan         | aksentti_B_084.t .. fermaatti_016.alku                        | 0.6 s sisään
//   keila osuu pöllöön (uusi asia kuvaan)      | aksentti_A_026 (ennen)                                        | 0.6 s
//   pöllö lentää keilan läpi kameran yli       | aksentti_A_026                                                | lento 1.5 s
//   hän säpsähtää, käsi silmien eteen          | aksentti_A_026                                                | 0.12 s ennen, 0.9 s jälkeen
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT, TOIMINNOT, kavely, sekoitaAsento } from '../keho.js';
import { ILMEET, sekoita as sekoitaKasvot } from '../hahmo.js';
import { hahmoX, ruutuLeike, ruudussa } from './tunturi.js';
import { korttiKuvaKehoon } from './kortti_esine.js';

const VILKAISU = 1.5, SYTTYY = 0.25, PUTOAA = 0.7, LENTO = 1.5, HIIPUU = 0.45, LAMPPU_HIIPUU = 1.2;
const G = 900, X0 = 700, KM = 260;            // maa (y) syvyydellä 1, alku x, px / voimayksikkö
const H = 230, Hh = H / 7.5;                                // hahmon korkeus ja pään mitta
const GP = 2600;                                            // pisaran putoamiskiihtyvyys px/s^2
const KEILA = { puoli: 0.24, pituus: 2800, perus: 0.04 };   // puolikulma (rad), pituus (ruudun px), perussuunta (vaaka, hieman alas)
const KULMAT = [0, -0.06, 0.07, -0.02, 0.05, -0.08, 0.02, 0.07, -0.04, 0.03, -0.07, 0.05, 0.0, -0.04, 0.06, -0.02, 0.04];
const PI = Math.PI;
const FAASI0 = 1.0;   // askelsyklin alkusiirto (pään mittoina): pysähdykset (toistuva sävel, fermaatit) osuvat kesken askelen, jalka ilmassa

const P = {
  tausta: '#05070F',
  taivas: ['#0A0F24', '#0F1630', '#141C3C'],
  kauko: '#0E1530', kaukoV: '#131B38', keski: '#0B1126', keskiV: '#10172E', runko: '#080C1B', runkoV: '#0E1428', naavaT: '#161E36', maa: '#090D1C', etu: '#0A1124', etuR: '#101A34',
  kaarna: '#7A5C3E', kaarnaV: '#BC9160', naava: '#D2CFA2', sammal: '#6B6A38', maaValo: '#5E5238', keila: '#F6E7C4',
  pollo: '#B49A78', polloV: '#E3CFA8', polloT: '#141A2C', silma: '#EADFC0',
  // kaiku (toinen ääni): kylmä sininen valo kaukana metsässä
  varjoV: '#05070F',
  kaiku: '#9EB8E6', kaikuKaarna: '#2E3C60', kaikuV: '#51678F', kaikuOksa: '#222E4A', kaikuNaava: '#7388B0',
  hoyhen: '#EFE6D0', hoyhenT: '#1B2238', pisara: '#DDEBF5',
};

// ---------- askelsykli: runko etenee juuri sen verran kuin tukijalan kontaktipiste siirtyy taakse (jalat eivät liu'u) ----------
const KAV = (() => {
  const rot = (a, t) => [a[0] * Math.cos(t) - a[1] * Math.sin(t), a[0] * Math.sin(t) + a[1] * Math.cos(t)];
  const kontakti = (j) => {            // jalkaterän kontaktipisteen x: kantapää (kulma <= -22), keskipohja (0), päkiä (kulma >= 24)
    const a = j[2];
    const lx = a <= 0 ? lerp(0.15, -0.24, clamp(-a / 22, 0, 1)) : lerp(0.15, 0.55, clamp(a / 24, 0, 1));
    return j[0] + rot([lx, -0.28], -a * PI / 180)[0];
  };
  const tuki = (v) => { const a = kavely(v); return kontakti(v < 0.5 ? a.jE : a.jT); };
  const N = 800, kum = new Float64Array(N + 1);
  let ed = tuki(0);
  for (let i = 1; i <= N; i++) { const k = tuki(i / N); kum[i] = kum[i - 1] + Math.max(ed - k, 0); ed = k; }
  const Lc = kum[N];                    // koko sykli (kaksi askelta) kuljettu matka pään mittoina
  // matka (pään mittoina) -> sykli 0..1
  const faasi = (sh) => {
    const c = sh / Lc, n = Math.floor(c), f = (c - n) * Lc;
    let a = 0, b = N;
    while (b - a > 1) { const m = (a + b) >> 1; if (kum[m] <= f) a = m; else b = m; }
    const u = kum[b] > kum[a] ? (f - kum[a]) / (kum[b] - kum[a]) : 0;
    return (a + u) / N;
  };
  return { faasi, Lc };
})();

function valmistele(S) {
  const t0 = S.cue('cresc_kaari_004').alku, tLoppu = S.cue('cresc_kaari_005').alku;
  const tLamppu = S.cue('cresc_aalto_020').alku, tKuuntelu = S.cue('dim_aalto_018').alku;
  const ferm = ['fermaatti_013', 'fermaatti_014', 'fermaatti_015', 'fermaatti_016'].map((id) => S.cue(id));
  const tA26 = S.cue('aksentti_A_026').t, tA27 = S.cue('aksentti_A_027').t;
  const tB90 = S.cue('aksentti_B_090').t, tB91 = S.cue('aksentti_B_091').t;
  const tB83 = S.cue('aksentti_B_083').t, tB84 = S.cue('aksentti_B_084').t;
  const tNosto = S.cue('korkea_askel_024').t, tHoyhen = S.cue('dim_aalto_020').alku;
  const f17 = S.cue('fermaatti_017').alku, f18 = S.cue('fermaatti_018').alku;
  const iskut = S.cuet('aksentti_B').filter((c) => c.aika > t0 && c.aika < tLoppu).map((c) => c.aika);
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  // toistuva sävel: tahdin iskut (S.ev.iskut) aksentti_B_083:sta fermaatti_016:n alkuun
  const tR0 = tB83, tR1 = ferm[3].alku;
  const tahdit = (S.ev.iskut || []).filter((b) => b >= tR0 - 0.02 && b < tR1);
  const toistoW = (t) => smooth(tR0 - 0.3, tR0 + 0.2, t) * (1 - smooth(tR1 - 0.2, tR1 + 0.3, t));
  const korvaW = (t) => smooth(tKuuntelu, tKuuntelu + 0.5, t) * (1 - smooth(ferm[0].loppu - 0.5, ferm[0].loppu, t))
    + smooth(tB84 - 0.6, tB84, t) * (1 - smooth(tR1 - 0.3, tR1 + 0.3, t));
  const pys = (t) => {
    let v = 0;
    for (const f of ferm) v = Math.max(v, smooth(f.alku - 0.2, f.alku + 0.3, t) * (1 - smooth(f.loppu - 0.3, f.loppu + 0.2, t)));
    v = Math.max(v, toistoW(t));
    v = Math.max(v, 1 - smooth(t0 + VILKAISU - 0.3, t0 + VILKAISU + 0.2, t));   // vilkaisu korttiin: seisoo
    return Math.max(v, smooth(tB90, tB91, t));
  };
  const eten = S.voima((t) => (0.2 + A(t)) * (1 - pys(t)), { massa: 1.2, kitka: 2 });
  const X = (t) => X0 + KM * (eten.paikka(t) - eten.paikka(t0));
  const xG = X(tB91 + 2);
  const heilu = S.voima((t) => A(t) - 0.45 + 0.35 * S.kanava('jouset_arco', t), { massa: 2, kitka: 1.2, jousi: 1.5 });
  const kirkas = S.pehmea('korkea', 0.2, 1.0);
  const puup = S.pehmea('puupuhaltimet', 0.1, 1.5);
  // kaanon: keilan kulma ajan funktiona (käänne rungosta toiseen iskuissa, pään nosto korkea_askel_024:ssä)
  const thPerus = (t) => {
    let th = KEILA.perus + KULMAT[0];
    iskut.forEach((ti, i) => { const a = KULMAT[(i + 1) % KULMAT.length], b = KULMAT[i % KULMAT.length]; th += (a - b) * smooth(ti - 0.08, ti + 0.5, t); });
    return th - 0.16 * S.ennakoi([tNosto], t, { ennen: 0.4, jalkeen: 1.2 });
  };
  // kaanon-viive: aksentti_B-cuejen välien mediaani
  const valit = iskut.slice(1).map((v, i) => v - iskut[i]).sort((a, b) => a - b);
  const TAU = valit[valit.length >> 1];
  // oksan raivaus: aksentti_B-cuet kävelyn aikana, väh. 0.7 s välein
  const nostot = []; let ed = -9;
  for (const ti of iskut) { if (ti >= tB90 - 0.1) break; if (pys(ti) > 0.3 || ti - ed < 0.7) continue; nostot.push(ti); ed = ti; }
  const oksat = nostot.map((ti, i) => ({
    ti, i, x: X(ti) + 2.45 * Hh,
    jousi: S.voima((t) => 6 * S.isku([ti], t, { nousu: 0.1, lasku: 0.25 }), { massa: 0.35, kitka: 1.4, jousi: 30 }),
  }));
  // höyhen: putoaa dim_aalto_020:n alusta; paikka = S.voima (painovoima, ilmanvastus)
  const hoyhenPutoo = S.voima((t) => 90 * smooth(tHoyhen, tHoyhen + 0.3, t), { massa: 0.4, kitka: 2.0 });
  const iskuLista = S.ev.iskut || [];
  const iskuVaihe = (t) => {           // iskun järjestysluku + osuus (jatkuva, monotoninen)
    let a = 0, b = iskuLista.length;
    while (b - a > 1) { const m = (a + b) >> 1; if (iskuLista[m] <= t) a = m; else b = m; }
    const e = iskuLista[a], n = iskuLista[a + 1] ?? e + 0.64;
    return a + clamp((t - e) / Math.max(n - e, 1e-3), 0, 1);
  };
  return { t0, tLoppu, tLamppu, ferm, tA26, tA27, tB90, tB91, tB84, f17, f18, iskut, pys, X, xG, heilu, kirkas, puup, thPerus, TAU,
    tR0, tR1, tahdit, toistoW, korvaW, nostot, oksat, tHoyhen, hoyhenPutoo, iskuVaihe };
}

function kamera(t, S, V) {
  const lz = (a, b, k) => Math.exp(lerp(Math.log(Math.max(a, 1e-3)), Math.log(Math.max(b, 1e-3)), clamp(k, 0, 1)));
  const x = V.X(t);
  let zoom = 2.2, y = G - H * 0.62, px = x + 300;
  // vilkaisu korttiin (ruutu 5): puolikuva rinnasta ja kortista
  const wC = 1 - smooth(V.t0 + VILKAISU - 0.6, V.t0 + VILKAISU, t);
  zoom = lz(zoom, 3.4, wC); y = lerp(y, G - H * 0.6, wC); px = lerp(px, x + 150, wC);
  // puolikuva kasvoista lampun kajossa: fermaatti_013 ja fermaatti_016 (sisään 1.5 s ennen, ulos 0.9 s jälkeen)
  let wF = 0;
  for (const i of [0, 3]) { const f = V.ferm[i]; wF = Math.max(wF, smooth(f.alku - 1.5, f.alku, t) * (1 - smooth(f.loppu, f.loppu + 0.9, t))); }
  zoom = lz(zoom, 5.6, wF); y = lerp(y, G - H * 0.77, wF); px = lerp(px, x + 85, wF);
  // pöllö: laajempi, jotta lento keilan läpi kameran yli näkyy
  const wO = smooth(V.tA26 - 1.4, V.tA26 - 0.3, t) * (1 - smooth(V.tA26 + 1.3, V.tA26 + 2.6, t));
  zoom = lz(zoom, 1.7, wO); y = lerp(y, G - H * 0.8, wO); px = lerp(px, x + 380, wO);
  // runko: puolilähi
  const wR = smooth(V.tB90 - 1.0, V.tB91, t);
  zoom = lz(zoom, 3.2, wR); y = lerp(y, G - H * 0.62, wR); px = lerp(px, V.xG + 90, wR);
  return { x: px, y, zoom, kehys: 0 };
}

// runko: kuusen runko, roikkuvat oksat (havumassa kiiloina) ja naava
function runko(c, o) {
  const { x, y, h, w, vari, valoVari, oksa, naava, siemen, heilu = 0, valoLeveys = 0.25 } = o;
  const X = (u) => x + (hash(siemen) - 0.5) * 0.02 * h * u;
  c.fillStyle = vari;
  c.beginPath(); c.moveTo(X(0) - w * 0.6, y); c.lineTo(X(1) - w * 0.25, y - h); c.lineTo(X(1) + w * 0.25, y - h); c.lineTo(X(0) + w * 0.6, y); c.closePath(); c.fill();
  if (valoVari) { c.fillStyle = valoVari; c.beginPath(); c.moveTo(X(0) - w * 0.6, y); c.lineTo(X(1) - w * 0.25, y - h); c.lineTo(X(1) - w * (0.25 - valoLeveys * 0.5), y - h); c.lineTo(X(0) - w * (0.6 - valoLeveys), y); c.closePath(); c.fill(); }
  for (let i = 0; i < 16; i++) {
    const u = 0.2 + 0.05 * i + 0.03 * hash(siemen * 5 + i), side = i % 2 ? 1 : -1, by = y - u * h, bx = X(u) + side * w * 0.3;
    const l = w * (1.6 + 1.8 * hash(siemen * 7 + i)) * (1.1 - 0.5 * u);
    const ex = bx + side * l, ey = by + l * 0.35;
    // roikkuva havuoksa: kapea kiila oksan alla
    c.fillStyle = oksa; c.beginPath(); c.moveTo(bx, by - w * 0.08); c.quadraticCurveTo(bx + side * l * 0.5, by - l * 0.05, ex, ey); c.lineTo(ex - side * l * 0.15, ey + l * 0.12); c.quadraticCurveTo(bx + side * l * 0.4, by + l * 0.2, bx, by + w * 0.12); c.closePath(); c.fill();
    if (hash(siemen * 11 + i) < 0.6) {
      c.strokeStyle = naava; c.lineWidth = Math.max(1.2, w * 0.045); c.lineCap = 'round';
      for (let j = 0; j < 4; j++) {
        const sx = lerp(bx, ex, 0.35 + 0.18 * j), sy = lerp(by, ey, 0.35 + 0.18 * j), nl = l * (0.4 + 0.55 * hash(siemen * 13 + i * 4 + j));
        const sw = heilu * nl * 0.25 * (0.6 + hash(i + j));
        c.beginPath(); c.moveTo(sx, sy); c.quadraticCurveTo(sx + sw * 0.5, sy + nl * 0.5, sx + sw, sy + nl); c.stroke();
      }
    }
  }
}

// pöllö: istuu (siivet kiinni) tai lentää (siivet auki); siipien kulma `lyonti` = sin(2 pi iskuvaihe): ylös ja alas
function pollo(c, o) {
  const { x, y, r, lento = 0, lyonti = 0, vari, valoVari, tumma, silma } = o;
  c.save(); c.translate(x, y);
  if (lento > 0.01) {
    const a = lyonti * 0.9 * lento;
    for (const s of [-1, 1]) {
      c.save(); c.scale(s, 1); c.rotate(-a * 0.6);
      c.fillStyle = vari; c.beginPath(); c.moveTo(r * 0.3, -r * 0.4);
      c.bezierCurveTo(r * 1.6, -r * 1.3 * lento, r * 3.4 * lento, -r * 0.6, r * 3.6 * lento, r * 0.1);
      c.bezierCurveTo(r * 2.6 * lento, r * 0.3, r * 1.2, r * 0.6, r * 0.3, r * 0.5); c.closePath(); c.fill();
      c.fillStyle = valoVari; c.beginPath(); c.moveTo(r * 0.4, r * 0.1); c.bezierCurveTo(r * 1.4, r * 0.25, r * 2.4 * lento, r * 0.15, r * 3.4 * lento, r * 0.08); c.bezierCurveTo(r * 2.4 * lento, r * 0.4, r * 1.2, r * 0.6, r * 0.35, r * 0.45); c.closePath(); c.fill();
      // höyhenpeite: kärkisulat ja selvä ääriviiva (siipi on peittävä)
      c.strokeStyle = tumma; c.lineCap = 'round'; c.lineWidth = r * 0.07;
      for (let k = 0; k < 6; k++) { const u = k / 5; c.beginPath(); c.moveTo(r * (0.9 + 1.9 * u * lento), r * (0.5 - 0.5 * u)); c.lineTo(r * (1.3 + 2.4 * u * lento) , r * (0.62 - 0.35 * u)); c.stroke(); }
      c.lineWidth = r * 0.09; c.beginPath(); c.moveTo(r * 0.3, -r * 0.4);
      c.bezierCurveTo(r * 1.6, -r * 1.3 * lento, r * 3.4 * lento, -r * 0.6, r * 3.6 * lento, r * 0.1);
      c.bezierCurveTo(r * 2.6 * lento, r * 0.3, r * 1.2, r * 0.6, r * 0.3, r * 0.5); c.closePath(); c.stroke();
      c.restore();
    }
  }
  c.fillStyle = vari; c.beginPath(); c.ellipse(0, r * 0.1, r * 0.75, r * 1.05, 0, 0, 2 * PI); c.fill();
  c.fillStyle = valoVari; c.beginPath(); c.ellipse(0, r * 0.35, r * 0.5, r * 0.7, 0, 0, 2 * PI); c.fill();
  c.fillStyle = vari; c.beginPath(); c.ellipse(0, -r * 0.95, r * 0.62, r * 0.55, 0, 0, 2 * PI); c.fill();
  c.fillStyle = valoVari; c.beginPath(); c.ellipse(0, -r * 0.92, r * 0.48, r * 0.4, 0, 0, 2 * PI); c.fill();
  c.fillStyle = silma; for (const s of [-1, 1]) { c.beginPath(); c.ellipse(s * r * 0.2, -r * 0.98, r * 0.13, r * 0.13, 0, 0, 2 * PI); c.fill(); }
  c.fillStyle = tumma; for (const s of [-1, 1]) { c.beginPath(); c.ellipse(s * r * 0.2, -r * 0.98, r * 0.06, r * 0.07, 0, 0, 2 * PI); c.fill(); }
  c.beginPath(); c.moveTo(-r * 0.05, -r * 0.82); c.lineTo(r * 0.05, -r * 0.82); c.lineTo(0, -r * 0.7); c.fill();
  c.restore();
}
// pöllön silmät kahtena valopisteenä (pimeässä ei muuta kuin nämä)
function silmat(c, x, y, r, a) {
  if (a < 0.01) return;
  for (const s of [-1, 1]) {
    c.globalAlpha = 0.16 * a; c.fillStyle = P.silma; c.beginPath(); c.ellipse(x + s * r * 0.2, y - r * 0.98, r * 0.34, r * 0.34, 0, 0, 2 * PI); c.fill();
    c.globalAlpha = a; c.beginPath(); c.ellipse(x + s * r * 0.2, y - r * 0.98, r * 0.17, r * 0.17, 0, 0, 2 * PI); c.fill();
  }
  c.globalAlpha = 1;
}

// havuoksa: juuri (rx, ry), kärki (kx, ky); `lit` = väriversio
function oksaPiirto(c, rx, ry, kx, ky, vari, naava, pit) {
  const mx = (rx + kx) / 2 + 0.28 * (ky - ry) * 0.35, my = (ry + ky) / 2 - 0.18 * Math.abs(kx - rx);
  c.strokeStyle = vari; c.lineCap = 'round';
  c.lineWidth = 9; c.beginPath(); c.moveTo(rx, ry); c.quadraticCurveTo(mx, my, lerp(rx, kx, 0.62), lerp(ry, ky, 0.62)); c.stroke();
  c.lineWidth = 4; c.beginPath(); c.moveTo(lerp(rx, kx, 0.55), lerp(ry, ky, 0.55)); c.quadraticCurveTo(lerp(mx, kx, 0.6), lerp(my, ky, 0.6), kx, ky); c.stroke();
  c.lineWidth = 2.6;
  for (let i = 0; i < 14; i++) {
    const u = 0.2 + 0.055 * i, bx = (1 - u) * (1 - u) * rx + 2 * (1 - u) * u * mx + u * u * kx, by = (1 - u) * (1 - u) * ry + 2 * (1 - u) * u * my + u * u * ky;
    const l = pit * (0.7 + 0.5 * hash(i * 3.3 + 1));
    c.beginPath(); c.moveTo(bx, by); c.lineTo(bx + 5 * (hash(i) - 0.5), by + l); c.stroke();
  }
  if (naava) { c.strokeStyle = naava; c.lineWidth = 1.6; for (let i = 0; i < 4; i++) { const u = 0.4 + 0.15 * i, bx = lerp(rx, kx, u), by = lerp(ry, ky, u) + 4; c.beginPath(); c.moveTo(bx, by); c.lineTo(bx + 3, by + pit * 1.2); c.stroke(); } }
}

// kaatunut runko: nojaa vasemmalla pystyrunkoon (A), oikealla tyvi maassa (B)
const RUNKO_A = (V) => [V.xG - 1.3 * Hh, G - 6.4 * Hh], RUNKO_B = (V) => [V.xG + 4.6 * Hh, G - 0.25 * Hh];
const MURTUMA = 0.36;   // murtumakohta A:sta B:hen (kättensä välissä)

function rungonPalat(t, V) {
  const A = RUNKO_A(V), B = RUNKO_B(V), M = [lerp(A[0], B[0], MURTUMA), lerp(A[1], B[1], MURTUMA)];
  const murt = smooth(V.tA27 - 0.02, V.tA27 + 0.12, t), uP = clamp((t - V.f17) / PUTOAA, 0, 1), pud = uP * uP;
  const k1 = 0.16 * murt + 0.9 * pud, k2 = -0.12 * murt - 0.55 * pud;
  return { A, B, M, murt, k1, k2 };
}

// runkotasot (lista lasketaan kerran): [D, n, w, s]
const TASOT = [[4, 26, 34, 5], [2.2, 18, 30, 9], [1.4, 12, 38, 13]].map(([D, n, w, s]) => {
  const lista = [];
  for (let i = 0; i < n * 3; i++) lista.push([-1500 + i * (260 / n) * 12 + 120 * hash(s + i), 1500 + 600 * hash(s * 3 + i), w * (0.7 + 0.6 * hash(s * 5 + i)), s * 10 + i]);
  return { D, lista, yb: G - (G - 640) * (1 - 1 / D) - 10 };
});

function piirra(K, t, S, V) {
  const x = V.X(t);
  const lamppu = smooth(V.tLamppu, V.tLamppu + SYTTYY, t);
  // keilan kirkkaus: puhaltimet + fermaattien hiipuminen ja paluu + vilkku per sävel + hiipuminen irti päästäessä
  let himm = 0;
  for (const f of V.ferm) if (t > f.alku && t < f.loppu) himm = Math.max(himm, Math.sin(Math.PI * (t - f.alku) / (f.loppu - f.alku)));
  const vilkku = V.toistoW(t) * S.ennakoi(V.tahdit, t, { ennen: 0.05, jalkeen: 0.22, muoto: 'gauss' });
  const hiipuu = smooth(V.f17, V.f18 + LAMPPU_HIIPUU, t);
  const I = lamppu * (0.8 + 0.2 * V.kirkas(t)) * (1 - HIIPUU * himm) * (1 - 0.85 * vilkku) * (1 - 0.65 * hiipuu);
  // vilkaisu korttiin
  const eC = 1 - smooth(V.t0 + VILKAISU - 0.5, V.t0 + VILKAISU, t);
  // keilan suunta: vaaka kulkusuuntaan, iskut kääntävät sitä vähän (rungosta toiseen)
  let th = V.thPerus(t);
  // otsalamppu: pantaan kiinnitetty lamppu otsalla (silmän yläpuolella). Keilan kärki on LAMPUN linssissä (ei silmässä);
  // pää seuraa keilan suuntaa (nyökkäys = keilan kulma), joten kun keila kääntyy, pää ja lamppu kääntyvät mukana.
  const kG = smooth(V.tB90, V.tB91, t) * (1 - smooth(V.f17, V.f18, t));
  const paa = [x + lerp(0.35, 0.75, kG) * Hh, G - lerp(6.95, 6.6, kG) * Hh];   // silmän / kasvon etureunan taso viitetasolla
  const lampPos = (al) => { const rot = (dx, dy) => [dx * Math.cos(al) - dy * Math.sin(al), dx * Math.sin(al) + dy * Math.cos(al)], f = rot(-0.02, -0.34), l = rot(0.15, -0.34); return { body: [paa[0] + f[0] * Hh, paa[1] + f[1] * Hh], lens: [paa[0] + l[0] * Hh, paa[1] + l[1] * Hh] }; };
  const o = K.nakyma(lampPos(0).lens[0], lampPos(0).lens[1], 1);   // alustava kärki tähtäystä varten
  // kortti rinnalla: keila alas korttiin
  const korttiP = K.nakyma(x + 1.55 * Hh, G - 4.9 * Hh, 1);
  th = lerp(th, Math.atan2(korttiP[1] - o[1], korttiP[0] - o[0]), eC);
  // pöllö: oksalla keilan korkeudella; keila kohdistuu siihen iskussa
  const OWL = { x: V.X(V.tR0 + 2) + 270, y: 640, D: 1.5 };   // pöllö näkyy oikealla jo toistuvan sävelen aikana (silmät)
  const uO = (t - V.tA26) / LENTO;
  const Dpollo = uO > 0 ? lerp(OWL.D, 0.05, Math.min(uO, 1) ** 1.6) : OWL.D;   // jatkuva nopeus lähdössä (ei ääretöntä alkunopeutta)
  const oP = K.nakyma(OWL.x, OWL.y, OWL.D);
  const wO = smooth(V.tA26 - 0.6, V.tA26, t) * (1 - smooth(V.tA26 + 0.4, V.tA26 + 1.4, t));
  th = lerp(th, Math.atan2(oP[1] - o[1], oP[0] - o[0]), wO);
  // runko: keila laskee murtumakohtaan
  const Rk = rungonPalat(t, V), mP = K.nakyma(Rk.M[0], Rk.M[1], 1.01);
  th = lerp(th, Math.atan2(mP[1] - o[1], mP[0] - o[0]) + 0.08, kG);
  const raja = 26 + 22 * eC;
  const nyok = V.toistoW(t) * S.ennakoi(V.tahdit, t, { ennen: 0.04, jalkeen: 0.3, muoto: 'gauss' });   // toistuva sävel: pää kääntyy asteen verran ääntä kohti
  const paaKulma = clamp((th - KEILA.perus) * 180 / Math.PI * 0.9, -raja, raja) + 2.5 * nyok + 3 * clamp(V.korvaW(t), 0, 1);   // pään nyökkäys asteina: keila = pään suunta
  const lampA = lampPos(paaKulma * Math.PI / 180), lampO = K.nakyma(lampA.lens[0], lampA.lens[1], 1);
  o[0] = lampO[0]; o[1] = lampO[1];   // kärki lampun linssiin (tähtäys th laskettu alustavasta kärjestä, ero muutama px)
  const kiila = (cc, kerroin = 1) => {
    const L = KEILA.pituus, a = KEILA.puoli * kerroin;
    cc.moveTo(o[0], o[1]); cc.lineTo(o[0] + L * Math.cos(th - a), o[1] + L * Math.sin(th - a)); cc.lineTo(o[0] + L * Math.cos(th + a), o[1] + L * Math.sin(th + a)); cc.closePath();
  };
  const heilu = clamp(V.heilu.paikka(t), -1, 1);
  const valaise = (D, f) => { if (I > 0.01) K.taso(D, (c) => { c.save(); ruutuLeike(c, K, D, (cc) => kiila(cc)); c.globalAlpha = clamp(I / (1 + 0.12 * Math.max(D - 1, 0)), 0, 1); f(c); c.restore(); }); };

  // kaiku: sama keilan käänne viiveellä TAU syvemmällä metsässä (kylmä valo)
  const tE = t - V.TAU, lampE = smooth(V.tLamppu, V.tLamppu + SYTTYY, tE);
  const thE = V.thPerus(tE);
  const IE = lampE * 0.5 * (1 - HIIPUU * 0.6 * himm) * (1 - 0.6 * hiipuu);
  const oE = [1010 + 0.55 * (V.X(tE) - x), 560];
  const kiilaE = (cc, kerroin = 1) => {
    const L = 1500, a = 0.12 * kerroin;
    cc.moveTo(oE[0], oE[1]); cc.lineTo(oE[0] + L * Math.cos(thE - a), oE[1] + L * Math.sin(thE - a)); cc.lineTo(oE[0] + L * Math.cos(thE + a), oE[1] + L * Math.sin(thE + a)); cc.closePath();
  };

  // rungon heittovarjo (13b): keilassa oleva runko pimentää taakseen (lampusta poispäin) kaistan; suunta lasketaan lampun (o) ja rungon ruutupaikasta joka hetki.
  // Latvapisteet projisoituvat säteittäin lampusta, tyvi lampun maapisteestä. Rungon lampun puoli on vaalea (runko() valoVari), vastapuoli tummuu.
  const gy = K.nakyma(0, G, 1)[1];
  const hull = (pts) => {
    pts = pts.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    const cr = (p, q, r) => (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]);
    const lo = [], up = [];
    for (const p of pts) { while (lo.length > 1 && cr(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop(); lo.push(p); }
    for (const p of pts.slice().reverse()) { while (up.length > 1 && cr(up[up.length - 2], up[up.length - 1], p) <= 0) up.pop(); up.push(p); }
    return lo.slice(0, -1).concat(up.slice(0, -1));
  };
  const runkoVarjot = (D, lista, yb) => {
    if (I <= 0.01) return;
    K.taso(D, (c) => {
      c.save(); ruutuLeike(c, K, D, (cc) => kiila(cc));
      ruudussa(c, K, D, (cc) => {
        cc.globalCompositeOperation = 'multiply'; cc.fillStyle = P.varjoV;
        const poly = (pts) => { cc.beginPath(); pts.forEach((p, i) => (i ? cc.lineTo(p[0], p[1]) : cc.moveTo(p[0], p[1]))); cc.closePath(); cc.fill(); };
        for (const [rx, h, rw, sm] of lista) {
          const [xs, ys, sc] = K.nakyma(rx, yb + 20 * hash(sm), D);
          if (xs < o[0] + 30 || xs > 2500 || ys < 0 || ys - h * sc > 1080) continue;
          const bw = 0.6 * rw * sc, tw = 0.25 * rw * sc, top = ys - h * sc;
          const R = [[xs - tw, top], [xs + tw, top], [xs + bw, ys], [xs - bw, ys]];
          // varjokaistan pituus ~ 2,6 rungon leveyttä (lähellä lamppua lyhyt, kaukana pidempi säteittäinen levennys)
          const tK = clamp(2.6 * bw / Math.max(xs - o[0], 80), 0.04, 0.6);
          for (const [k, a] of [[1, 0.26], [0.62, 0.26], [0.3, 0.26]]) {
            cc.globalAlpha = a * clamp(I, 0, 1);
            const t = tK * k, S2 = R.map(([px, py], i) => [px + t * (px - o[0]), py + t * (py - (i < 2 ? o[1] : gy))]);
            poly(hull(R.concat(S2)));
          }
          // rungon vastapuoli (lampusta poispäin) tummuu
          cc.globalAlpha = 0.55 * clamp(I, 0, 1);
          poly([[xs + tw * 0.1, top], [xs + tw, top], [xs + bw, ys], [xs + bw * 0.1, ys]]);
        }
      });
      c.restore();
    });
  };

  // taivas latvojen välissä ja kaukainen kuusiseinä
  K.taso(30, (c) => K.taivas(c, { kaistat: [{ y: 0, vari: P.taivas[0] }, { y: 200, vari: P.taivas[1] }, { y: 380, vari: P.taivas[2] }] }));
  K.taso(8, (c) => K.metsanreuna(c, { x0: -2000, x1: 6000, y: 760, h: 520, siemen: 3, vari: P.kauko, valoVari: P.kaukoV, valo: 3, tiheys: 1.6 }));
  // runkotasot: pimeä siluetti + keilassa lämmin väripinta
  for (const { D, lista, yb } of TASOT) {
    K.taso(D, (c) => { for (const [rx, h, rw, sm] of lista) runko(c, { x: rx, y: yb + 20 * hash(sm), h, w: rw, vari: D > 3 ? P.keski : P.runko, valoVari: D > 3 ? P.keskiV : P.runkoV, oksa: D > 3 ? P.keski : P.runko, naava: P.naavaT, siemen: sm, heilu }); });
    valaise(D, (c) => { for (const [rx, h, rw, sm] of lista) runko(c, { x: rx, y: yb + 20 * hash(sm), h, w: rw, vari: P.kaarna, valoVari: P.kaarnaV, oksa: P.sammal, naava: P.naava, siemen: sm, heilu, valoLeveys: 0.5 }); });
    runkoVarjot(D, lista, yb);
  }
  // kaiku: kaukaiset rungot kylmässä valossa vain kaiun keilassa
  if (IE > 0.01) {
    const T4 = TASOT[0];
    K.taso(4, (c) => {
      c.save(); ruutuLeike(c, K, 4, (cc) => kiilaE(cc)); c.globalAlpha = clamp(IE, 0, 1);
      for (const [rx, h, rw, sm] of T4.lista) runko(c, { x: rx, y: T4.yb + 20 * hash(sm), h, w: rw, vari: P.kaikuKaarna, valoVari: P.kaikuV, oksa: P.kaikuOksa, naava: P.kaikuNaava, siemen: sm, heilu, valoLeveys: 0.35 });
      c.restore();
    });
  }
  // pöllön runko ja oksa
  const owlRunko = (c, vari, valoVari, oksa, naava) => {
    runko(c, { x: OWL.x - 40, y: G - (G - 640) * (1 - 1 / OWL.D), h: 1500, w: 40, vari, valoVari, oksa, naava, siemen: 77, heilu });
    c.strokeStyle = vari; c.lineWidth = 7; c.beginPath(); c.moveTo(OWL.x - 40, OWL.y + 26); c.lineTo(OWL.x + 60, OWL.y + 34); c.stroke();
  };
  K.taso(OWL.D + 0.001, (c) => owlRunko(c, P.runko, P.runkoV, P.runko, P.naavaT));
  valaise(OWL.D + 0.001, (c) => owlRunko(c, P.kaarna, P.kaarnaV, P.sammal, P.naava));
  // maa (polku) ja sen valaistu osa
  const maaPolku = (c) => { c.beginPath(); c.moveTo(-3000, 3000); for (let xx = -3000; xx <= 9000; xx += 40) c.lineTo(xx, G - 8 + 6 * Math.sin(xx * 0.01)); c.lineTo(9000, 3000); c.closePath(); };
  K.taso(1.02, (c) => { maaPolku(c); c.fillStyle = P.maa; c.fill(); });
  valaise(1.02, (c) => { maaPolku(c); c.fillStyle = P.maaValo; c.fill(); c.fillStyle = P.sammal; for (let i = 0; i < 160; i++) { const xx = -1000 + i * 60 + 30 * hash(i); c.beginPath(); c.ellipse(xx, G + 8 + 60 * hash(i * 3), 20 + 30 * hash(i * 5), 4, 0, 0, 2 * Math.PI); c.fill(); } });

  // kaatunut runko (hahmon takana, kädet sen päällä); keilassa lämmin
  K.taso(1.01, (c) => {
    const R = Rk, lev = 0.75 * Hh;
    const pala = (p0, p1, piv, k, vari, valoVari) => {
      c.save(); c.translate(piv[0], piv[1]); c.rotate(k); c.translate(-piv[0], -piv[1]);
      const dx = p1[0] - p0[0], dy = p1[1] - p0[1], l = Math.hypot(dx, dy), nx = -dy / l * lev / 2, ny = dx / l * lev / 2;
      c.fillStyle = vari; c.beginPath(); c.moveTo(p0[0] + nx, p0[1] + ny); c.lineTo(p1[0] + nx, p1[1] + ny); c.lineTo(p1[0] - nx, p1[1] - ny); c.lineTo(p0[0] - nx, p0[1] - ny); c.closePath(); c.fill();
      c.fillStyle = valoVari; c.beginPath(); c.moveTo(p0[0] - nx, p0[1] - ny); c.lineTo(p1[0] - nx, p1[1] - ny); c.lineTo(p1[0] - nx * 0.3, p1[1] - ny * 0.3); c.lineTo(p0[0] - nx * 0.3, p0[1] - ny * 0.3); c.closePath(); c.fill();
      c.restore();
    };
    const lit = I * kG > 0.2 || I > 0.3 && t > V.tB90 - 1;
    const [v1, v2] = lit ? [P.kaarna, P.kaarnaV] : [P.runko, P.runkoV];
    if (R.murt < 0.5) pala(R.A, R.B, R.A, 0, v1, v2);
    else { pala(R.A, R.M, R.A, R.k1, v1, v2); pala(R.M, R.B, R.B, R.k2, v1, v2); }
    const u = t - V.tA27;
    if (u > 0 && u < 0.9) for (let i = 0; i < 14; i++) {
      const hv = hash(i * 2.9), vx = (hash(i * 4.1) - 0.5) * 520, vy = -260 - 380 * hv;
      const sx = R.M[0] + vx * u, sy = R.M[1] + vy * u + 900 * u * u;
      c.save(); c.translate(sx, sy); c.rotate(u * 12 * (hv - 0.5)); c.globalAlpha = 1 - u / 0.9; c.fillStyle = P.naava; c.fillRect(-6, -1.5, 12, 3); c.restore();
    }
  });

  // oksat, jotka hän raivaa (maailmassa kiinni; käsi työntää kärkeä, jousi palauttaa): [juuri, kärki lepo, kulma]
  const puskut = V.oksat.map((ok) => {
    const rx = ok.x, ry = G - 9.0 * Hh, kx0 = ok.x - 1.05 * Hh, ky0 = G - 6.2 * Hh;
    const fi = clamp(3.4 * ok.jousi.paikka(t), -1.3, 1.3);
    const dx = kx0 - rx, dy = ky0 - ry;
    const kx = rx + dx * Math.cos(fi) + dy * Math.sin(fi), ky = ry - dx * Math.sin(fi) + dy * Math.cos(fi);
    return { rx, ry, kx, ky, kx0, ky0, w: S.ennakoi([ok.ti], t, { ennen: 0.4, jalkeen: 0.5 }), E: ok.i % 2 === 0 };
  });
  K.taso(1.003, (c) => {
    for (const p of puskut) {
      if (p.rx < x - 600 || p.rx > x + 900) continue;
      oksaPiirto(c, p.rx, p.ry, p.kx, p.ky, '#142040', null, 34);
    }
    // naavan pisara per sävel (toistuva sävel): naavan säie ja sen kärki keilassa
    const xs = V.xH0, ys = G - 7.5 * Hh;
    c.strokeStyle = P.naavaT; c.lineWidth = 3; c.lineCap = 'round'; c.beginPath(); c.moveTo(xs, G - 15 * Hh); c.lineTo(xs, ys); c.stroke();
  });
  if (I > 0.01) K.taso(1.003, (c) => {
    c.save(); ruutuLeike(c, K, 1.003, (cc) => kiila(cc, 2.2)); c.globalAlpha = clamp(I, 0, 1);   // lähellä lampun hajavalo on leveämpi
    for (const p of puskut) {
      if (p.rx < x - 600 || p.rx > x + 900) continue;
      oksaPiirto(c, p.rx, p.ry, p.kx, p.ky, P.sammal, P.naava, 34);
    }
    c.restore();
  });

  // Kullervo
  K.taso(1, (c, KK) => {
    const v = KAV.faasi((x - X0) / Hh + FAASI0);
    const pys = V.pys(t);
    const ilmeKavely = { ...ILMEET.paatos, katseY: -0.05, luomiAukko: 0.6 };
    // kävely -> seisoo, kun hän pysähtyy rungon eteen (aksentti_B_090..091); loppuun asti seisoo, ei jäädy kävelyasentoon
    let a = { ...sekoitaAsento(kavely(v), ASENNOT.seisoo, smooth(V.tB90, V.tB91, t)), ilme: ilmeKavely };
    // kortti rinnalla (ruutu 5), vilkaisu: lähikäsi kortilla IK:lla, katse kortissa
    if (eC > 0.001) {
      const kt = TOIMINNOT.kortti(1);
      a = mixIk(a, 'ikE', [kt.ikE[0], kt.ikE[1], kt.ikE[2]], eC);
      a = { ...a, kE: lerp(a.kE, kt.kE, eC), kaula: lerp(a.kaula, a.kaula + 8, eC), kortti: eC > 0.5 ? 1 : 0, korttiKulma: 26 * eC,
        korttiKuva: korttiKuvaKehoon({ valittu: 5, kaydyt: [1, 2, 3, 4], kuluma: 0.45 }) };
    }
    // kuuntelee: lähikäsi nousee eteen kämmen auki (hys)
    const wKorva = clamp(V.korvaW(t), 0, 1);
    if (wKorva > 0.001) { a = mixIk(a, 'ikE', [0.55, 6.4, 60], wKorva); a = { ...a, kE: lerp(a.kE, 4, wKorva) }; }
    // oksan raivaus: käsi oksan kärjessä
    for (const p of puskut) {
      if (p.w < 0.001) continue;
      const dxp = p.kx - p.kx0, dyp = p.ky - p.ky0, kk = Math.min(1, 0.9 * Hh / Math.max(Math.hypot(dxp, dyp), 1e-3));   // käsi seuraa oksan kärkeä, mutta vain ulottuvilla
      const hx = (p.kx0 + dxp * kk - x) / Hh, hy = (G - (p.ky0 + dyp * kk)) / Hh;
      a = mixIk(a, p.E ? 'ikE' : 'ikT', [hx, hy, 95], p.w);
      a = { ...a, [p.E ? 'kE' : 'kT']: lerp(p.E ? a.kE : a.kT, 2, p.w) };
      if (!p.E && p.w > 0.5) a = { ...a, zT: 8 };
    }
    // pöllön lähtö: säpsähdys, käsi silmien eteen, pää taakse
    const sp = S.ennakoi([V.tA26], t, { ennen: 0.15, jalkeen: 1.2, muoto: 'pehmea' });
    if (sp > 0.001) { a = mixIk(a, 'ikE', [1.15, 6.7, 100], sp); a = { ...a, kE: lerp(a.kE, 4, sp), s1: a.s1 - 6 * sp, s2: a.s2 - 4 * sp }; }
    // runkoon tarttuminen
    if (kG > 0.001) {
      const R = Rk;
      const yL = (xx) => R.A[1] + (R.B[1] - R.A[1]) * (xx - R.A[0]) / (R.B[0] - R.A[0]);
      const ote = (dx) => [dx, (G - yL(x + dx * Hh)) / Hh];
      const jannite = smooth(V.tB91, V.tA27, t) * (1 - smooth(V.tA27, V.tA27 + 0.4, t));
      const [eX, eY] = ote(1.15), [tX, tY] = ote(0.5);
      const tart = { ...ASENNOT.tarttuu, oksa: 0, ikE: [eX, eY + 0.1 * R.murt, 112, 1], ikT: [tX, tY, 112, 1], s1: ASENNOT.tarttuu.s1 + 6 * jannite, kortti: 0 };
      a = sekoitaAsento(a, tart, kG);
    }
    // ilme: kävely -> kuuntelee (pysähdys) -> hämmästys (pöllö) -> uhma/raivo (runko)
    let ilme = sekoitaKasvot(ilmeKavely, sekoitaKasvot(ILMEET.paatos, ILMEET.ihmetys, 0.45), pys * (1 - kG));
    ilme = sekoitaKasvot(ilme, ILMEET.ihmetys, 0.8 * sp);
    ilme = sekoitaKasvot(ilme, sekoitaKasvot(ILMEET.uhma, ILMEET.raivo, smooth(V.tB91, V.tA27, t) * (1 - smooth(V.tA27, V.tA27 + 0.4, t))), kG);
    if (eC > 0.001) ilme = { ...sekoitaKasvot(ilme, { ...ILMEET.lepo, luomiAukko: 0.4, katseY: 0.6, kulmaSisa: 0.35, suuKaari: -0.1 }, eC) };
    ilme = sekoitaKasvot(ilme, ILMEET.tyhja, smooth(V.f18, V.f18 + 0.8, t));
    a = { ...a, ilme, lasku: 0.9 * smooth(V.f18, V.f18 + 1.0, t), paa: (a.paa || 0) + paaKulma - 9 * sp };   // fermaatti_018: kädet laskeutuvat, seisoo
    // hahmon valo (13b): ainoa valo lähtee hänestä poispäin -> hahmo viileä ja tumma; vain keilan takaisinheijastus kajastaa lampun puolta (edessä); ei heittovarjoa omasta lampusta
    const v0 = { ...K.valo }, iL = clamp(I, 0, 1);
    const mixH = (p, q, u) => { const ca = [1, 3, 5].map((i) => parseInt(p.slice(i, i + 2), 16)), cb = [1, 3, 5].map((i) => parseInt(q.slice(i, i + 2), 16)); return '#' + ca.map((v, i) => Math.round(lerp(v, cb[i], u)).toString(16).padStart(2, '0')).join(''); };
    K.valo.kohti = [0.95, -0.1]; K.valo.vari = mixH('#2A3656', '#6E5A3A', iL); K.valo.varjo = '#0A1022';
    K.valo.savy = 0.8; K.valo.reuna = 0.25 + 0.4 * iL;
    hahmoX(c, KK, { x, y: G, korkeus: H, suunta: 1, asento: a, varjoAlfa: 0 });
    Object.assign(K.valo, v0);
    {   // panta pään ympäri + lamppu otsalla (näkyy aina; linssi hohtaa vasta kun lamppu syttyy)
      const [bx, by] = lampA.body, [lx, ly] = lampA.lens, al = paaKulma * Math.PI / 180;
      c.save(); c.strokeStyle = '#1B2236'; c.lineCap = 'round'; c.lineWidth = 0.085 * Hh;
      c.beginPath(); c.moveTo(bx, by + 0.02 * Hh); c.quadraticCurveTo(bx - 0.35 * Hh, by - 0.02 * Hh, bx - 0.68 * Hh, by + 0.2 * Hh); c.stroke();
      c.translate(bx + 0.06 * Hh * Math.cos(al), by + 0.06 * Hh * Math.sin(al)); c.rotate(al);
      c.fillStyle = '#2A3144'; c.beginPath(); c.roundRect(-0.11 * Hh, -0.09 * Hh, 0.24 * Hh, 0.18 * Hh, 0.04 * Hh); c.fill();
      c.fillStyle = '#4A5470'; c.fillRect(-0.11 * Hh, -0.09 * Hh, 0.24 * Hh, 0.03 * Hh);
      c.restore();
      const kirk = lamppu * (1 - 0.85 * vilkku) * (1 - 0.65 * hiipuu);
      c.fillStyle = P.keila; c.globalAlpha = 0.25 * kirk; c.beginPath(); c.ellipse(lx, ly, 0.3 * Hh, 0.3 * Hh, 0, 0, 2 * Math.PI); c.fill();
      c.globalAlpha = 0.25 + 0.75 * kirk; c.beginPath(); c.ellipse(lx, ly, 0.075 * Hh, 0.075 * Hh, 0, 0, 2 * Math.PI); c.fill(); c.globalAlpha = 1;
    }
  });

  // keila itse: kerroksittainen läpikuultava kiila (porrastettu, ei liukuväriä) ja pöly keilassa
  if (I > 0.01) K.taso(0.98, (c) => ruudussa(c, K, 0.98, (cc) => {
    for (const [k, a] of [[1, 0.09], [0.62, 0.09], [0.3, 0.12]]) { cc.globalAlpha = a * I; cc.fillStyle = P.keila; cc.beginPath(); kiila(cc, k); cc.fill(); }
    cc.save(); cc.beginPath(); kiila(cc); cc.clip(); cc.globalAlpha = 0.55 * I; cc.fillStyle = P.keila;
    for (let i = 0; i < 80; i++) { const d = 80 + 1500 * hash(i * 3.3), aa = th + (hash(i * 5.7) - 0.5) * 2 * KEILA.puoli; cc.fillRect(o[0] + d * Math.cos(aa) + 8 * Math.sin(heilu * 3 + i), o[1] + d * Math.sin(aa) + 6 * Math.sin(heilu * 2 + i * 2), 2, 2); }
    cc.restore();
  }));
  // kaiku: kylmä keila kaukana (kerroksittain, ei liukuväriä) ja linssi
  if (IE > 0.01) K.taso(3.2, (c) => ruudussa(c, K, 3.2, (cc) => {
    for (const [k, a] of [[1, 0.07], [0.6, 0.08]]) { cc.globalAlpha = a * IE; cc.fillStyle = P.kaiku; cc.beginPath(); kiilaE(cc, k); cc.fill(); }
    cc.globalAlpha = 0.25 * IE; cc.fillStyle = P.kaiku; cc.beginPath(); cc.ellipse(oE[0], oE[1], 14, 14, 0, 0, 2 * PI); cc.fill();
    cc.globalAlpha = 0.9 * IE; cc.beginPath(); cc.ellipse(oE[0], oE[1], 4, 4, 0, 0, 2 * PI); cc.fill(); cc.globalAlpha = 1;
  }));

  // naavan pisarat: yksi per sävel (S.ev.iskut), putoavat g:llä; keilassa kirkkaat
  if (V.tahdit.length) {
    const b = V.tahdit, xs = V.xH0, ys = G - 7.5 * Hh;
    let i = -1; for (let j = 0; j < b.length; j++) if (b[j] <= t) i = j; else break;
    const kasvuAlku = i >= 0 ? b[i] : b[0] - 0.64, kasvuLoppu = i + 1 < b.length ? b[i + 1] : b[b.length - 1] + 0.64;
    const kasvu = V.toistoW(t) > 0.01 ? smooth(kasvuAlku + 0.15, kasvuLoppu, t) : 0;
    const pudotus = i >= 0 ? t - b[i] : -1;
    const yP = ys + 0.5 * GP * pudotus * pudotus;
    K.taso(0.99, (c) => {
      const w = V.toistoW(t);
      if (w < 0.01) return;
      c.fillStyle = P.pisara;
      c.globalAlpha = 0.9 * w * clamp(I * 1.2, 0, 1); c.beginPath(); c.ellipse(xs, ys + 4 * kasvu, 2 + 3 * kasvu, 2 + 4 * kasvu, 0, 0, 2 * PI); c.fill();
      if (pudotus >= 0 && yP < G + 4) { c.globalAlpha = 0.85 * w; c.beginPath(); c.ellipse(xs, yP, 2.6, 4.2 + 0.0012 * GP * pudotus * 0.4, 0, 0, 2 * PI); c.fill(); }
      else if (pudotus >= 0 && pudotus < 0.75) {   // pisara osuu maahan: rengas leviää
        const tl = pudotus - Math.sqrt(2 * (G + 4 - ys) / GP), r = 4 + 40 * tl;
        if (tl > 0 && tl < 0.4) { c.globalAlpha = 0.5 * (1 - tl / 0.4) * w; c.strokeStyle = P.pisara; c.lineWidth = 1.5; c.beginPath(); c.ellipse(xs, G + 4, r, r * 0.22, 0, 0, 2 * PI); c.stroke(); }
      }
      c.globalAlpha = 1;
    });
  }

  // höyhen: leijuu alas laskevan kuvion aikana (dim_aalto_020), keinuu iskuittain
  if (t > V.tHoyhen - 0.1) {
    const fy = G - 11.4 * Hh + V.hoyhenPutoo.paikka(t);
    const ph = V.iskuVaihe(t), sway = 38 * Math.sin(PI * ph), rot = 0.9 * Math.cos(PI * ph);
    const fx = V.xG + 1.6 * Hh + sway;
    const hoyhen = (c, vari, valo) => {
      c.save(); c.translate(fx, fy); c.rotate(rot - 0.5);
      c.strokeStyle = valo; c.lineWidth = 1.6; c.lineCap = 'round'; c.beginPath(); c.moveTo(-18, 0); c.lineTo(20, 0); c.stroke();
      c.fillStyle = vari; c.beginPath(); c.moveTo(-16, 0); c.bezierCurveTo(-8, -9, 10, -9, 20, -1); c.bezierCurveTo(10, 6, -8, 6, -16, 0); c.closePath(); c.fill();
      c.fillStyle = valo; c.beginPath(); c.moveTo(-16, 0); c.bezierCurveTo(-8, -3, 10, -4, 20, -1); c.lineTo(20, -0.5); c.bezierCurveTo(8, 0.5, -8, 1, -16, 0); c.fill();
      c.restore();
    };
    K.taso(0.985, (c) => { c.globalAlpha = 0.35; hoyhen(c, P.hoyhenT, '#2C3556'); c.globalAlpha = 1; });
    if (I > 0.01) K.taso(0.985, (c) => { c.save(); ruutuLeike(c, K, 0.985, (cc) => kiila(cc)); c.globalAlpha = clamp(I, 0, 1); hoyhen(c, P.hoyhen, '#BFB08C'); c.restore(); });
  }

  // pöllö: silmät kahtena valopisteenä (pimeässä), keilan osuessa runko tulee näkyviin; lentää keilan läpi kohti kameraa ja sen yli
  const silmaA = Math.max(smooth(V.tR0, V.tR0 + 0.8, t) * clamp(0.55 + 0.3 * V.kirkas(t) + 0.7 * V.puup(t), 0, 1), 0);
  if (uO < 1 && K.nakyy(Dpollo)) {
    const lento = smooth(0, 0.12, uO), yy = OWL.y - (uO > 0 ? 390 * uO * uO : 0), xx = OWL.x + (uO > 0 ? -260 * uO * uO : 0);
    const lyonti = Math.sin(2 * PI * V.iskuVaihe(t)), runkoA = smooth(V.tA26 - 0.6, V.tA26 - 0.2, t);
    K.taso(Dpollo, (c) => {
      if (runkoA > 0.01) {
        c.save(); c.globalAlpha = runkoA;
        pollo(c, { x: xx, y: yy, r: 26, lento, lyonti, vari: '#262D4A', valoVari: '#343C5E', tumma: '#0A0E1C', silma: P.polloT });
        c.restore();
        if (I > 0.01) { c.save(); ruutuLeike(c, K, Dpollo, (cc) => kiila(cc)); c.globalAlpha = runkoA * clamp(I, 0, 1); pollo(c, { x: xx, y: yy, r: 26, lento, lyonti, vari: P.pollo, valoVari: P.polloV, tumma: P.polloT, silma: P.silma }); c.restore(); }
      }
      silmat(c, xx, yy, 26, uO > 0 ? 1 : silmaA);
    });
  }

  // etuala: lähimmät rungot kehyksenä (pimeät)
  // (häipyvät, kun osuisivat hahmon eteen: yksikään etuala-runko ei peitä häntä)
  const hx = K.nakyma(x + 0.4 * Hh, G - 4 * Hh, 1)[0];
  const etuA = (xx, D) => smooth(140, 560, Math.abs(K.nakyma(xx, 540, D)[0] - hx));
  K.taso(0.64, (c) => { for (let i = 0; i < 8; i++) { const xx = -600 + i * 900 + 200 * hash(i * 7); const ea = etuA(xx, 0.64); c.globalAlpha = 0.4 * ea; runko(c, { x: xx, y: 1150, h: 2200, w: 12, vari: P.etuR, oksa: P.etuR, naava: P.naavaT, siemen: 300 + i, heilu }); c.globalAlpha = ea; runko(c, { x: xx, y: 1150, h: 2200, w: 9, vari: P.etu, oksa: P.etu, naava: P.naavaT, siemen: 300 + i, heilu }); } c.globalAlpha = 1; });
  K.taso(0.48, (c) => { for (let i = 0; i < 5; i++) { const xx = -300 + i * 1500 + 300 * hash(i * 9); const ea = etuA(xx, 0.48); c.globalAlpha = 0.4 * ea; runko(c, { x: xx, y: 1250, h: 2400, w: 18, vari: P.etuR, oksa: P.etuR, naava: P.naavaT, siemen: 400 + i, heilu }); c.globalAlpha = 0.85 * ea; runko(c, { x: xx, y: 1250, h: 2400, w: 13, vari: P.etu, oksa: P.etu, naava: P.naavaT, siemen: 400 + i, heilu }); } c.globalAlpha = 1; });
}

// IK-kohteen sekoitus: ensimmäinen päällekkäisyys ottaa kohteen sellaisenaan painolla w, seuraava sekoittaa sijainnin
function mixIk(a, key, p, w) {
  if (w <= 0.001) return a;
  const c = a[key], w0 = c[3];
  if (w0 <= 0.001) return { ...a, [key]: [p[0], p[1], p[2], w] };
  return { ...a, [key]: [lerp(c[0], p[0], w), lerp(c[1], p[1], w), lerp(c[2], p[2], w), lerp(w0, 1, w)] };
}

const kortti = teeKortti({
  id: 'k09', otsikko: 'Korpi · lokakuu', paletti: P,
  valo: { kohti: [0.85, -0.2], vari: '#F0DDB4', varjo: '#04060D', heitto: [-0.3, 0.05], reuna: 0.6, savy: 0.5 },
  horisontti: 640, vesiraja: G,
  valmistele(S) { const V = valmistele(S); V.xH0 = V.X(V.tR0 + 1.0) + 4.4 * Hh; return V; },
  kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
