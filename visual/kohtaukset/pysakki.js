// pysakki.js – Lasikuula, T1 pysäkki. TÄMÄ VAIHE: T1 tyyni sateessa, avautuminen 6,8–10,9 s (kortit B002 8,10 ja A03 10,50).
//   Muut T1-tilat (B001 lähikuva, X1:n vaiheet, penkin kuulat, ravistunut, lasi poissa) tulevat myöhemmin.
//   Export kortti: muut kohtaukset piirtävät tämän maailman lasikuulan sisään: kortti.piirraKuvaan(...{ esine: true }).
//
// MAAILMA (2027, sateinen yö): märkä asfaltti, katulamppu (kylmä LED, päävalo), myymälä + keltainen ikkuna, pysäkkikatos + penkki +
//   pysäkkitolppa, tie kaartaa metsään, tuulivoimaloiden valkoiset vilkut ja LED-pisteet horisontissa, kaukainen auto.
// VALO: yksi päälähde katulamppu (5 m, vasemmalla ylhäällä, hänen vasemmalla puolellaan); varjot lampusta poispäin oikealle, pehmeitä
//   (sade). Ikkuna on heikko keltainen pinta, ei heitä varjoa. Yön tummennus = multiply-kerros, jossa lampun kartio on reikä.
// KAMERA: avautuminen korkea_sisaan_001 (6,75) -> korkea_sisaan_002 (10,88): vetäytyy 3 m (zoom 1,9 -> 1) ja nousee 1,5 m (pää -> 3 m
//   korkeus), smoothstep (inertia molemmissa päissä); seuraa häntä (P.x = hänen x + johtomatka -> 960). Ei pyöritystä.
//
// ANKKURITAULUKKO (CLAUDE.md 1, saannot B 8–9)
//   näkyvä asia / liike                                   | cue / kanava                                      | aikavakio
//   askeleet (kavely-vaihe, kontaktit)                    | ev.iskut 7,28 / 7,96 / 8,68 ... (1 isku = 1 askel) | vaihe lineaarinen iskujen välillä
//   hänen maailmankohtansa X(t)                           | sama vaihe x 0,587 x pituus (rigin askelmitta)    | ei liukua: jalka-askel = maa
//   kuula käsissä (nosto/kanto)                           | kavely + kuulaKanto, katse 0,55 (pää painuu 1a)   | vakio (ei nostoa tässä otoksessa)
//   kuulan hile makaa kasana pohjalla                     | asettunut 1 (alkukortti: ei virtausta)            | –
//   kamera vetäytyy ja nousee                             | korkea_sisaan_001 (6,75) -> korkea_sisaan_002 (10,88) | smoothstep 4,1 s
//   sade: tiheys                                          | S.pehmea('orkesteri_aanekkyys', 0,4, 1,6)         | nousu 0,4 s / lasku 1,6 s
//   sade: putoamisnopeus 9 m/s                            | fysikaalinen vakio (ei musiikkiliike), vain kartiossa | –
//   lampun halo hengittää (säde)                          | sama pehmennetty äänekkyys                         | sama
//   tuulivoimaloiden valkoiset vilkut                     | ev.tahdin_alut (5,88 / 8,68 / 11,36), S.ennakoi    | ennen 0,10 s, jälkeen 0,45 s
//   tuulivoimaloiden roottori                             | S.voima(orkesteri_aanekkyys) integraali            | massa 6, kitka 3 (hidas)
//   auto ajaa metsästä tietä pitkin kohti kameraa         | korkea_sisaan_001 (6,75) -> korkea_sisaan_002     | lineaarinen matka-aika (log D)
//   hänen heittovarjonsa pituus                           | hänen x (lampusta poispäin), pehmeä (alfa 0,3)     | geometria, ei aikaa
//   lätäköiden heijastukset (lamppu, ikkuna)              | lampun/ikkunan paikka (ei omaa liikettä)           | –
//   --- B003 (10,88 -> 15,7), B004 (15,7 -> 25,72), B005 (25,72 -> 27,75): T1 tyynen jatko, sama maailma, kamera seuraa häntä ---
//   hänen x(t): pysähtyy katokselle                        | iskut (askeleet); viimeinen isku ennen aksentti_A_002 (25,72) = pysähdys | vaihe x askelmitta, jalka maassa
//   B003 leuka ja katse nousevat (teema 1b)                | teemaEsiintymat('paateema_hyppy')[0] alku..loppu (10,5-14,2), huippu 19 % | smoothstep 0,5 s ylös, 1,0 s alas
//   B003/B004 vaihe lampun jälkeen: toinen lamppu          | lampun siirto 1150 px kun t >= B004-raja (temaEsiintymä paateema.loppu 15,7) | leikkaus
//   B004 askeleet ovat iskuja, katse alas (raskaus)        | ev.iskut (16,12 / 16,82 ...), accelerando_001 (3,5-21,0) ja ritardando_001 (24,47) | –
//   B004 ikkunan valopolku lätäkössä                       | tahdin_alut 22,18 (S.ennakoi): polku kirkastuu tahdissa | ennen 0,1 s, jälkeen 0,6 s
//   B005 pää kääntyy tielle, katse tyhjään tiehen, takaisin | aksentti_A_002 (25,72): +0,8 s kääntö, hold 0,4 s (26,5-26,9), +0,8 s paluu (26,9-27,7) | smoothstep
//   --- B001 alkukuva (t < 6,75) ja X1 (27,75 -> 31,86): lähikuvat, kuva K.pysyva-kerroksessa, hahmo suurennettuna (kädet ja kuula) ---
//   alkukortti (ainoa teksti), alpha 0,8                  | korkea_sisaan_001 (6,75)                           | sisään 0,3-1,0 s, sammuu 6,75 -> 7,1 (0,35 s)
//   B001 askeleet / taustan bokeh-valot liikkuvat         | ev.iskut (sama vaihe kuin avautumisessa)           | lineaarinen iskujen välillä
//   B001 hahmon valo kirkastuu (kartio)                   | aksentti_A_001 (0,5) -> cresc_aalto_001.loppu (4,3) | smoothstep
//   B001 yksi hiutale välähtää pohjakasassa               | cresc_aalto_001.loppu (4,3)                        | nousu 0,05 s, lasku 0,3 s
//   B001 sade tihenee                                     | S.pehmea('orkesteri_aanekkyys') (sama kuin avautumisessa) | –
//   B006 nosto (kuulaKanto.korkeus 0 -> 1), kuvakehys seuraa | harmonia_vaihto_006 (27,75) -> cresc_aalto_004.alku (28,54) | smoothstep; seuranta 0,8
//   B007 keinutus (nosto-parametri) ja hileen nousu       | ev.iskut 28,9 / 29,56 / 29,96 (cresc_aalto_004.alku .. fermaatti_001.alku) | piikki 0,16 s ylös, 0,3 s alas
//   myrsky (ravistukset)                                  | samat iskut -> kimalle.ravistukset                  | nesteTila (TAUS)
//   X1 O3 kamera työntyy kuulaan, kuula kasvaa            | fermaatti_001.alku - 0,42 -> alku + 0,38           | smoothstep, log-mittakaava
//   X1 O4 lasin pinta, vääristymä huipussa                | fermaatti_001.alku + 0,38 -> loppu - 0,30          | huippu vesiviivalla
//   X1 vesiviiva                                          | taso_askel_010 (31,39) +- 0,10 s                   | smoothstep
//   X1 O5 neste, kuvakulma avautuu                        | fermaatti_001.loppu - 0,30 -> + 0,20 s             | smoothstep
//   MUU: ikkuna, katos, penkki, tolppa, katu, tie, metsä  | staattisia esineitä (kamera tuo parallaksin)       | –
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { TOIMINNOT, kavely, ASENNOT, sekoitaAsento } from '../keho.js';
import { ILMEET } from '../hahmo.js';
import { pallo, AINEET, lasinPinta, neste, kimalle } from '../kuula.js';
import { kortti as harju } from './kuula_harju.js';

const PI2 = Math.PI * 2;
const HOR = 324, GY = 820;                 // horisontti (30 %) ja maa syvyydellä 1 (jalat)
const PPM = 170;                           // px / m syvyydellä 1
const HERO = 1.8 * PPM;                    // hahmon korkeus syvyydellä 1
const MD = 0.114;                          // syvyys D per maametri (D ~ etäisyys)
const NIGHT = [0.40, 0.48, 0.64];          // yön tummennus (multiply); sävyt "ylös" -> ennen tummennusta
const T_NOPEUS = 0.587 * HERO;             // maa per kävelysykli (2 askelta): 2 x 2,2 pään mittaa (rigin kontaktiasento)
const HERO_X_10_5 = 700;                   // hänen paikkansa t = 10,5 (A03: lampun kartiossa)

const LAMP = { poleX: 0, headX: 115, D: 1.25, H: 3.1 * PPM, R: 3.6 * PPM, RD: 3.6 * MD };
const KAUPPA = { xs0: 1180, xs1: 1560, D: 1.7, k: 2.7 * PPM };                 // seinä (kuvan x neutraalissa kamerassa)
const IKKUNA = { xs0: 1215, xs1: 1425, y0: 0.8 * PPM, y1: 2.2 * PPM };
const KATOS = { xs0: 1470, xs1: 1860, D: 1.2, k: 2.6 * PPM };
const TOLPPA = { xs: 1445, D: 1.12, k: 2.8 * PPM };
const TIE_X = (D) => 790 - 1500 / D;       // tien keskilinja (kuvan x neutraalissa kamerassa)
const TIE_W = 330;                          // tien puolileveys (px syvyydellä 1)

// ---------------------------------------------------------------------------------------------------------------
const rgb = (h) => { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
const hex = ([r, g, b]) => '#' + [r, g, b].map((v) => Math.round(clamp(v, 0, 255)).toString(16).padStart(2, '0')).join('');
const ylos = (h) => { const c = rgb(h); return hex(c.map((v, i) => v / NIGHT[i])); };        // värin lopputulos tummennuksen jälkeen
const miksaa = (a, b, k) => { const A = rgb(a), B = rgb(b); return hex(A.map((v, i) => lerp(v, B[i], k))); };
const polku = (c, pts) => { c.beginPath(); pts.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]))); c.closePath(); };
const fract = (x) => x - Math.floor(x);

function kuori(pts) {                       // kupera kuori (monotone chain)
  const P = pts.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]), cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const alas = [], yla = [];
  for (const p of P) { while (alas.length >= 2 && cr(alas[alas.length - 2], alas[alas.length - 1], p) <= 0) alas.pop(); alas.push(p); }
  for (let i = P.length - 1; i >= 0; i--) { const p = P[i]; while (yla.length >= 2 && cr(yla[yla.length - 2], yla[yla.length - 1], p) <= 0) yla.pop(); yla.push(p); }
  return alas.slice(0, -1).concat(yla.slice(0, -1));
}

let BUFN = null;
function puskuri(c, piirra) {               // ruudun kokoinen apupuskuri, sama muunnos kuin c:llä
  const W = c.canvas.width, H = c.canvas.height;
  if (!BUFN || BUFN.width !== W || BUFN.height !== H) BUFN = new OffscreenCanvas(W, H);
  const b = BUFN.getContext('2d');
  b.setTransform(1, 0, 0, 1, 0, 0); b.globalCompositeOperation = 'source-over'; b.globalAlpha = 1; b.clearRect(0, 0, W, H);
  b.setTransform(c.getTransform()); piirra(b); b.setTransform(1, 0, 0, 1, 0, 0);
  return BUFN;
}

// ---------------------------------------------------------------------------------------------------------------
// Maailman geometria: kuvan x neutraalissa kamerassa (P = 960, s = 0) -> maailman X syvyydellä D
const WX = (xs, D) => 960 + (xs - 960) * D;
const maaY = (D) => HOR + (GY - HOR) / D;

// ---------------------------------------------------------------------------------------------------------------
// Palikat (umpinaisia, valosävy + varjosävy; kaikki piirretään maailmatasossa K.p3-projektiolla)
// ---------------------------------------------------------------------------------------------------------------
function katulamppu(c, K, P, lit) {
  const [bx, by, sc] = P(LAMP.poleX, 0, LAMP.D), [tx, ty] = P(LAMP.poleX, LAMP.H, LAMP.D), [hx, hy] = P(LAMP.headX, LAMP.H + 12, LAMP.D);
  const w0 = 11 * sc, w1 = 6.5 * sc;
  // runko: varjosävy (tumma) + valon puolen reuna (oikea, koska lamppu on rungon oikealla)
  polku(c, [[bx - w0, by], [bx + w0, by], [tx + w1, ty], [tx - w1, ty]]); c.fillStyle = ylos('#0C121B'); c.fill();
  polku(c, [[bx + w0 * 0.35, by], [bx + w0, by], [tx + w1, ty], [tx + w1 * 0.35, ty]]); c.fillStyle = ylos('#27344A'); c.fill();
  // jalkalevy
  c.fillStyle = ylos('#0C121B'); c.fillRect(bx - w0 * 1.7, by - 12 * sc, w0 * 3.4, 12 * sc);
  c.fillStyle = ylos('#27344A'); c.fillRect(bx - w0 * 1.7, by - 12 * sc, w0 * 3.4, 3 * sc);
  // varsi (kaareva) ja valaisinkotelo
  c.strokeStyle = ylos('#0C121B'); c.lineWidth = 8 * sc; c.lineCap = 'round';
  c.beginPath(); c.moveTo(tx, ty + 6 * sc); c.quadraticCurveTo(tx + 14 * sc, ty - 16 * sc, hx - 38 * sc, hy + 2 * sc); c.stroke();
  const kw = 95 * sc, kh = 15 * sc;
  polku(c, [[hx - kw / 2, hy - kh * 0.2], [hx + kw / 2, hy - kh * 0.2], [hx + kw * 0.44, hy + kh], [hx - kw * 0.44, hy + kh]]);
  c.fillStyle = ylos('#1A2433'); c.fill();
  polku(c, [[hx - kw / 2, hy - kh * 0.2], [hx + kw / 2, hy - kh * 0.2], [hx + kw / 2, hy + kh * 0.12], [hx - kw / 2, hy + kh * 0.12]]);
  c.fillStyle = ylos('#2E3C54'); c.fill();
}

function pysakkikatos(c, K, P) {
  const D = KATOS.D, X0 = WX(KATOS.xs0, D), X1 = WX(KATOS.xs1, D), k = KATOS.k;
  const A = (X, Y) => P(X, Y, D);
  const [a0x, a0y] = A(X0, 0), [a1x, a1y] = A(X1, 0), [b0x, b0y] = A(X0, k), [b1x, b1y] = A(X1, k), sc = A(X0, 0)[2];
  const rk = 16 * sc;
  // takaseinä (umpinainen paneeli) ja seinän valopinta
  c.fillStyle = ylos('#16202F'); c.fillRect(a0x, b0y + rk, a1x - a0x, a0y - b0y - rk);
  c.fillStyle = ylos('#1E2B3F'); c.fillRect(a0x, b0y + rk, a1x - a0x, (a0y - b0y) * 0.12);
  // vasen päätypaneeli (umpinainen, kapea)
  const sx = 22 * sc;
  c.fillStyle = ylos('#101926'); c.fillRect(a0x - sx, b0y + rk, sx, a0y - b0y - rk);
  c.fillStyle = ylos('#2A3A55'); c.fillRect(a0x - sx, b0y + rk, sx * 0.25, a0y - b0y - rk);
  // penkki katoksen sisällä (varjossa): istuin + selkänoja + jalat
  const by0 = 0.45 * PPM, bx0 = WX(KATOS.xs0 + 40, D), bx1 = WX(KATOS.xs1 - 70, D);
  const [i0x, i0y] = A(bx0, by0), [i1x, i1y] = A(bx1, by0);
  const bt = 11 * sc;
  c.fillStyle = ylos('#0C1119'); c.fillRect(i0x, i0y, i1x - i0x, bt);
  c.fillStyle = ylos('#2A2F38'); c.fillRect(i0x, i0y, i1x - i0x, bt * 0.35);
  for (const bx of [bx0 + 25, bx1 - 25]) { const [lx, ly] = A(bx, 0); c.fillStyle = ylos('#0C1119'); c.fillRect(lx - 4 * sc, i0y + bt, 8 * sc, ly - i0y - bt); }
  const [r0x, r0y] = A(bx0, by0 + 0.5 * PPM);
  c.fillStyle = ylos('#0C1119'); c.fillRect(r0x, r0y, i1x - i0x, 0.22 * PPM * sc * 0.8);
  c.fillStyle = ylos('#232A35'); c.fillRect(r0x, r0y, i1x - i0x, 3 * sc);
  // pystytolpat
  for (const [px, ph] of [[X0, k], [X1, k]]) {
    const [lx, ly] = A(px, 0), [ux, uy] = A(px, ph);
    c.fillStyle = ylos('#101926'); c.fillRect(lx - 7 * sc, uy, 14 * sc, ly - uy);
    c.fillStyle = ylos('#2E3F5C'); c.fillRect(lx - 7 * sc, uy, 4 * sc, ly - uy);
  }
  // katto: paksu laatta, ylä- ja alasävy, valoreuna vasemmalla (lamppu)
  const ox = 34 * sc;
  polku(c, [[b0x - ox, b0y + rk * 1.1], [b1x + ox, b1y + rk * 1.1], [b1x + ox, b1y - 4 * sc], [b0x - ox, b0y - 4 * sc]]); c.fillStyle = ylos('#101822'); c.fill();
  c.fillStyle = ylos('#34445F'); c.fillRect(b0x - ox, b0y - 4 * sc, (b1x - b0x) + 2 * ox, 5 * sc);
  c.fillStyle = ylos('#1B2536'); c.fillRect(b0x - ox, b0y + rk * 0.6, (b1x - b0x) + 2 * ox, rk * 0.5);
}

function pysakkitolppa(c, K, P) {
  const D = TOLPPA.D, X = WX(TOLPPA.xs, D);
  const [bx, by, sc] = P(X, 0, D), [tx, ty] = P(X, TOLPPA.k, D);
  c.fillStyle = ylos('#0F1722'); c.fillRect(bx - 4.5 * sc, ty, 9 * sc, by - ty);
  c.fillStyle = ylos('#2E3F5C'); c.fillRect(bx - 4.5 * sc, ty, 2.5 * sc, by - ty);
  c.fillStyle = ylos('#0F1722'); c.fillRect(bx - 12 * sc, by - 6 * sc, 24 * sc, 6 * sc);
  // tyhjä lippu (ei tekstiä): umpinainen levy
  const fw = 44 * sc, fh = 60 * sc;
  c.fillStyle = ylos('#1B4560'); c.fillRect(tx - fw / 2, ty - 4 * sc, fw, fh);
  c.fillStyle = ylos('#2C6C90'); c.fillRect(tx - fw / 2, ty - 4 * sc, fw * 0.16, fh);
  c.strokeStyle = ylos('#8CB4C8'); c.lineWidth = 2 * sc; c.strokeRect(tx - fw / 2 + 4 * sc, ty, fw - 8 * sc, fh - 8 * sc);
}

function kauppa(c, K, P) {
  const D = KAUPPA.D, X0 = WX(KAUPPA.xs0, D), X1 = WX(KAUPPA.xs1 + 700, D), k = KAUPPA.k;
  const [a0x, a0y, sc] = P(X0, 0, D), [a1x] = P(X1, 0, D), [, b0y] = P(X0, k, D);
  // seinä: varjosävy, ylhäällä valosävy (lampun hento reuna); jalkalista
  c.fillStyle = '#2E3C58'; c.fillRect(a0x, b0y, a1x - a0x, a0y - b0y);
  c.fillStyle = '#3A4A6A'; c.fillRect(a0x, b0y, a1x - a0x, (a0y - b0y) * 0.07);
  c.fillStyle = '#1E2940'; c.fillRect(a0x, a0y - 0.25 * PPM * sc, a1x - a0x, 0.25 * PPM * sc);
  // pystysaumat (levytys)
  c.fillStyle = '#26334C';
  for (let xs = KAUPPA.xs0 + 80; xs < 2600; xs += 160) { const [lx] = P(WX(xs, D), 0, D); c.fillRect(lx, b0y + 6 * sc, 2.5 * sc, a0y - b0y - 6 * sc); }
  // katto: ylhäällä ohut reunalista (valoreuna) + räystäs
  c.fillStyle = '#4A5C80'; c.fillRect(a0x - 10 * sc, b0y - 7 * sc, a1x - a0x + 20 * sc, 9 * sc);
  c.fillStyle = '#18233A'; c.fillRect(a0x - 10 * sc, b0y + 2 * sc, a1x - a0x + 20 * sc, 10 * sc);
  // sulkeutunut ovi oikealla (tummempi levy)
  const dx0 = WX(1930, D), dx1 = WX(2130, D);
  const [d0x] = P(dx0, 0, D), [d1x] = P(dx1, 0, D), [, d0y] = P(dx0, 2.1 * PPM, D);
  c.fillStyle = '#1E2940'; c.fillRect(d0x, d0y, d1x - d0x, a0y - d0y);
  // ikkunan reunus (kehys, valo piirretään myöhemmin)
  const w0 = WX(IKKUNA.xs0, D), w1 = WX(IKKUNA.xs1, D);
  const [ix0, iy0] = P(w0, IKKUNA.y1, D), [ix1, iy1] = P(w1, IKKUNA.y0, D);
  c.fillStyle = '#1A2438'; c.fillRect(ix0 - 9 * sc, iy0 - 9 * sc, ix1 - ix0 + 18 * sc, iy1 - iy0 + 18 * sc);
  c.fillStyle = '#4A5C80'; c.fillRect(ix0 - 9 * sc, iy1 + 3 * sc, ix1 - ix0 + 18 * sc, 6 * sc);          // ikkunalauta, valoreuna
}

function ikkunaValo(c, K, P) {              // lämmin, himmeä myymälän ikkuna (emissiivinen): hehku seinällä, sisällä hyllyjen siluetit, valo hiipuu reunoille
  const D = KAUPPA.D, w0 = WX(IKKUNA.xs0, D), w1 = WX(IKKUNA.xs1, D);
  const [x0, y0, sc] = P(w0, IKKUNA.y1, D), [x1, y1] = P(w1, IKKUNA.y0, D), W = x1 - x0, H = y1 - y0, cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
  c.save();
  c.globalCompositeOperation = 'screen';                    // heikko hehku seinällä ikkunan ympärillä
  c.save(); c.translate(cx, cy); c.scale(1, H / W);
  const hg = c.createRadialGradient(0, 0, W * 0.3, 0, 0, W * 1.1);
  [[0, 0.16], [0.4, 0.07], [1, 0]].forEach(([f, a]) => hg.addColorStop(f, `rgba(200,120,50,${a})`));
  c.fillStyle = hg; c.fillRect(-W * 1.1, -W * 1.1, W * 2.2, W * 2.2); c.restore();
  c.globalCompositeOperation = 'source-over'; c.globalAlpha = 0.72;
  c.save(); c.beginPath(); c.rect(x0, y0, W, H); c.clip();
  c.fillStyle = '#2A1707'; c.fillRect(x0, y0, W, H);
  c.save(); c.translate(cx, cy); c.scale(1, H / W);
  const g = c.createRadialGradient(0, -W * 0.08, 0, 0, 0, W * 0.75);
  [[0, '#B8793A'], [0.45, '#8E5A28'], [1, '#2E1A0A']].forEach(([f, k]) => g.addColorStop(f, k));
  c.fillStyle = g; c.fillRect(-W, -W, 2 * W, 2 * W); c.restore();
  // hyllyt ja tavarat: tummat siluetit (ei tekstiä)
  c.fillStyle = 'rgba(28,14,6,0.78)';
  const hylly = [0.3, 0.58, 0.86];
  for (const f of hylly) c.fillRect(x0, y0 + H * f, W, 3.5 * sc);
  hylly.forEach((f, r) => {
    let xx = x0 + 6 * sc, i = 0; const yb = y0 + H * f;
    while (xx < x1 - 12 * sc) {
      const tyyppi = hash(r * 13 + i * 3.3), uu = hash(r * 17 + i * 2.9);
      if (tyyppi < 0.4) { const bw = (16 + 18 * uu) * sc, bh = (0.09 + 0.07 * hash(i + r)) * H; c.fillRect(xx, yb - bh, bw, bh); xx += bw + 3 * sc; }          // pakkaus
      else if (tyyppi < 0.75) { const bw = (9 + 5 * uu) * sc, bh = (0.13 + 0.07 * hash(i * 2 + r)) * H; c.fillRect(xx, yb - bh * 0.78, bw, bh * 0.78); c.fillRect(xx + bw * 0.32, yb - bh, bw * 0.36, bh * 0.22); xx += bw + 3 * sc; }   // pullo
      else { const bw = (13 + 4 * uu) * sc, bh = 0.06 * H; c.fillRect(xx, yb - bh, bw, bh); c.fillRect(xx, yb - 2 * bh - 2 * sc, bw, bh); xx += bw + 3 * sc; }   // purkit
      i++;
    }
  });
  c.fillRect(x0 + W * 0.5 - 2.5 * sc, y0, 5 * sc, H);
  c.restore();
  c.restore();
}

function tuulivoimala(c, K, P, o, kulma, vilkku) {
  const [bx, by, sc] = P(o.X, 0, o.D), kk = 95 * PPM * o.k * sc / (PPM * 1);   // tornin korkeus 95 m
  const hh = 95 * o.k * PPM * sc / 1, ty = by - hh;
  const vari = ylos('#0B1220');
  c.fillStyle = vari;
  polku(c, [[bx - 2.4 * 2.2 * o.k * sc * 0.8, by], [bx + 2.4 * 2.2 * o.k * sc * 0.8, by], [bx + 0.9 * o.k * sc, ty], [bx - 0.9 * o.k * sc, ty]]); c.fill();
  c.beginPath(); c.arc(bx, ty, 1.7 * o.k * sc, 0, PI2); c.fill();
  c.strokeStyle = vari; c.lineCap = 'round';
  for (let b = 0; b < 3; b++) {
    const a = kulma + b * PI2 / 3, L = 45 * PPM * o.k * sc;
    c.lineWidth = Math.max(0.9, 1.5 * o.k * sc * 1.8); c.beginPath(); c.moveTo(bx, ty); c.lineTo(bx + Math.cos(a) * L, ty + Math.sin(a) * L); c.stroke();
  }
  return [bx + 1.4 * o.k * sc, ty - 2.2 * o.k * sc, sc];
}

function auto(c, K, P, X, D) {              // umpinainen tumma auto, ei kuljettajaa; ajovalot vastaan (kohti kameraa)
  const [x, y, sc] = P(X, 0, D), m = PPM * sc;
  const w = 1.8 * m, h = 1.45 * m;
  c.fillStyle = ylos('#0A0F18');
  c.beginPath(); c.moveTo(x - w / 2, y - 0.25 * m); c.lineTo(x - w / 2, y - 0.8 * m);
  c.quadraticCurveTo(x - w * 0.46, y - h * 0.98, x - w * 0.32, y - h); c.lineTo(x + w * 0.32, y - h);
  c.quadraticCurveTo(x + w * 0.46, y - h * 0.98, x + w / 2, y - 0.8 * m); c.lineTo(x + w / 2, y - 0.25 * m); c.closePath(); c.fill();
  c.fillStyle = ylos('#1E2A3C'); c.fillRect(x - w * 0.3, y - h, w * 0.6, 3 * sc);                        // kattolinja, valoreuna
  c.fillStyle = ylos('#05080E'); c.fillRect(x - w / 2 + 3 * sc, y - 0.3 * m, w * 0.2, 0.3 * m); c.fillRect(x + w * 0.3 - 3 * sc, y - 0.3 * m, w * 0.2, 0.3 * m);   // renkaat
  return { x, y, sc, m, w };
}

// ---------------------------------------------------------------------------------------------------------------
// Kohtaus
// ---------------------------------------------------------------------------------------------------------------
function valmistele(S) {
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const ISK = S.ev.iskut;
  let i0 = 0; for (let i = 0; i < ISK.length; i++) if (Math.abs(ISK[i] - 7.28) < Math.abs(ISK[i0] - 7.28)) i0 = i;
  const vaihe = (t) => {                                     // kävelyvaihe: 1 isku = 1 askel = 0,5 sykliä; kontakti iskulla
    let lo = 0, hi = ISK.length - 1;
    while (hi - lo > 1) { const m = (lo + hi) >> 1; if (ISK[m] <= t) lo = m; else hi = m; }
    return (lo - i0 + clamp((t - ISK[lo]) / (ISK[lo + 1] - ISK[lo]), 0, 1)) * 0.5;
  };
  const x0 = HERO_X_10_5 - T_NOPEUS * vaihe(10.5);
  const heroX = (t) => x0 + T_NOPEUS * vaihe(t);
  const tIn = S.cue('korkea_sisaan_001').t, tOut = S.cue('korkea_sisaan_002').t;
  const cu = (id) => S.cue(id);
  const tB5 = cu('aksentti_A_002').t, tB4 = S.teemaEsiintymat('paateema')[0].loppu;
  const hyppy = S.teemaEsiintymat('paateema_hyppy')[0];
  let iS = 0; for (let i = 0; i < ISK.length; i++) if (ISK[i] <= tB5 + 0.01) iS = i;                      // viimeinen isku ennen pysähdystä (25,54)
  const tStop = ISK[iS], XSTOP = 1590;
  const TA = S.ev.tahdin_alut || [], tRit = cu('ritardando_001').alku, tPolku = TA.filter((x) => x <= tRit - 1.0).pop() ?? tRit - 2.3;   // B004: ikkunan valopolku kirkastuu tahdin alussa (22,18)
  const heroB = (t) => XSTOP + T_NOPEUS * (vaihe(Math.min(t, tStop)) - vaihe(tStop));                     // jalat maassa: tulo katokselle
  const tNosto = cu('harmonia_vaihto_006').t, tNosto1 = cu('cresc_aalto_004').t, fA = cu('fermaatti_001').t, fB = cu('fermaatti_001').loppu;
  const RAV = ISK.filter((x) => x >= tNosto1 - 0.01 && x < fA - 0.01);                // keinutuksen iskut 28,9 / 29,56 / 29,96
  return {
    ISK, tPolku, vaihe, heroX, heroB, tB4, tB5, tStop, hyppy, tIn, tOut, RAV, tNosto, tNosto1, fA, fB,
    tAks: cu('aksentti_A_001').t, tKrk: cu('cresc_aalto_001').loppu, tVesi: cu('taso_askel_010').t,
    tO3: fA - 0.42, tO4: fA + 0.38, tO5: fB - 0.30,
    taso: S.pehmea('orkesteri_aanekkyys', 0.4, 1.6),
    roottori: S.voima((t) => 0.15 + A(t), { massa: 6, kitka: 3 }),
  };
}

function kamera(t, S, V) {
  if (t >= V.tOut && t < V.tNosto) {                         // B003 PK sivuttaisajo / B004 KO viistosti, kamera kulkee edellä / B005 KO sivusta
    const hx = V.heroB(t);
    if (t < V.tB4) return { x: hx + 190, y: 650, zoom: 1.6, kehys: 0 };
    if (t < V.tB5) return { x: hx + 40, y: 650, zoom: 2.2, kehys: 0 };
    return { x: hx + 120, y: 645, zoom: 2.5, kehys: 0 };
  }
  const u = smooth(V.tIn, V.tOut, t);
  const s = lerp(0.474, 0, u);                               // vetäytyy 3 m: s = 1 - 1/zoom
  const x = lerp(V.heroX(t) + 150, 960, u);
  return { x, y: lerp(680, 540, u), zoom: 1 / (1 - s), kehys: 0 };
}

function piirra(K, t, S, V) {
  if (t < V.tIn || t >= V.tNosto) { lahikuva(K, t, S, V); return; }
  const lOff = t >= V.tB4 ? 1150 : (t >= V.tOut ? V.heroB(lerp(V.hyppy.alku, V.hyppy.loppu, 0.19)) + 0.18 * LAMP.R - 115 : 0);   // B003: valopiirin reuna on hänen kohdallaan teeman 1b hypyn kohdalla (11,2): hän astuu valoon                         // B004-B005: kadun toinen lamppu hänen kohdallaan (päävalo)
  LAMP.poleX = lOff; LAMP.headX = 115 + lOff;
  const P = (X, Y, D) => K.p3(X - 960, Y, D);
  const taso = V.taso(t);
  const yH = P(0, 0, 400)[1];                                // horisontti ruudulla
  const tahti = S.ennakoi('tahdin_alut', t, { ennen: 0.10, jalkeen: 0.45, muoto: 'pehmea' });

  // lampun geometria ruudulla (kartio = pää + lattialaikku)
  const [hX, hY, hSc] = P(LAMP.headX, LAMP.H, LAMP.D);
  const allas = (sk) => { const pts = []; for (let i = 0; i < 40; i++) { const a = PI2 * i / 40; const q = P(LAMP.headX + LAMP.R * sk * Math.cos(a), 0, LAMP.D + LAMP.RD * sk * Math.sin(a)); pts.push([q[0], q[1]]); } return pts; };
  const kartio = (sk) => kuori([[hX, hY], ...allas(sk)]);
  // pehmeä valotilavuus: kartio (gradientti lampusta alas) + lattialaikku (säteittäinen gradientti), reunat sumennettu; aTop/aPohja = voimakkuus lampun alla / maassa
  const kartioMaski = (g, aTop, aMaa, vari, kiilto) => {
    const col = (a) => (vari ? `rgba(${rgb(vari).join(',')},${a})` : `rgba(0,0,0,${a})`);
    const [bx, by] = P(LAMP.headX, 0, 1.08), ap = allas(1), ys = ap.map((p) => p[1]), xs = ap.map((p) => p[0]);
    const rx = (Math.max(...xs) - Math.min(...xs)) / 2, ry = (Math.max(...ys) - Math.min(...ys)) / 2;   // lattialaikku: keskipiste lampun alla maassa
    g.save(); g.filter = 'blur(' + Math.round(10 * hSc + 6) + 'px)';
    // kartio: kapea yläpää valaisimessa, leveä alapää maassa (vain valaisimen ja maan välissä)
    const lg = g.createLinearGradient(0, hY, 0, by);
    [[0, aTop], [0.6, aTop * 0.6], [1, aTop * 0.3]].forEach(([f, a]) => lg.addColorStop(f, col(a)));
    polku(g, [[hX - 26 * hSc, hY + 10 * hSc], [hX + 26 * hSc, hY + 10 * hSc], [bx + rx * 0.42, by], [bx - rx * 0.42, by]]); g.fillStyle = lg; g.fill();
    // lattialaikku: yksi pehmeä ellipsi, kirkkain lampun alla, hiipuu reunaa kohti
    g.translate(bx, by); g.scale(1, ry / rx);
    const rg = g.createRadialGradient(0, 0, 0, 0, 0, rx);
    [[0, aMaa], [0.45, aMaa * 0.8], [0.75, aMaa * 0.4], [1, 0]].forEach(([f, a]) => rg.addColorStop(f, col(Math.min(a, 1))));
    g.fillStyle = rg; g.beginPath(); g.arc(0, 0, rx, 0, PI2); g.fill();
    g.restore();
  };
  // ---- 1. taivas, pilvet, tuulivoimalat (D 400 -> kaukana) ----
  K.maailma(400, (c) => {
    const ala = ylos('#0A1322'), valoS = ylos('#17284A');                   // yksi tumma sävy + matala pehmeä valosaaste horisontin yllä (sileä gradientti, ei kaistoja)
    c.fillStyle = ala; c.fillRect(-600, -1500, 3200, yH + 1504);
    const g = c.createLinearGradient(0, yH - 170, 0, yH + 4);
    for (let i = 0; i <= 10; i++) { const f = i / 10; g.addColorStop(f, miksaa(ala, valoS, f * f * f)); }
    c.fillStyle = g; c.fillRect(-600, yH - 170, 3200, 174);
  });
  K.maailma(300, (c) => {                                   // tuulivoimalat (tornit ja lavat), vilkut piirretään emissiivisinä
    const kulma = V.roottori.paikka(t) * 0.7;
    TURBIINIT.forEach((o, i) => tuulivoimala(c, K, P, { X: WX(o.xs, o.D), D: o.D, k: o.k }, kulma + i * 1.3));
  });
  // ---- 2. kaukainen metsä (D 40) ja maa ----
  K.maailma(40, (c) => {
    K.metsanreuna(c, { x0: -300, x1: 740, y: yH + 12, h: 62, siemen: 5, vari: ylos('#0B1520'), valoVari: ylos('#101C2A'), valo: 0, tiheys: 1.4 });
    K.metsanreuna(c, { x0: 860, x1: 2300, y: yH + 12, h: 74, siemen: 9, vari: ylos('#0B1520'), valoVari: ylos('#101C2A'), valo: 0, tiheys: 1.4 });
  });
  K.maailma(30, (c) => {                                    // maa horisontista alas: märkä asfaltti (tumma, hento taivasheijastus horisontissa)
    c.fillStyle = '#222B3C'; c.fillRect(-200, yH, 2400, 2000);
    c.fillStyle = '#3A4A6C'; c.fillRect(-200, yH, 2400, 5); c.fillStyle = '#334262'; c.fillRect(-200, yH + 5, 2400, 9);
  });
  K.maailma(28, (c) => {                                    // tie: kaartaa oikealle metsään
    const vas = [], oik = [], keski = [];
    for (let i = 0; i <= 28; i++) {
      const D = 1.8 * Math.pow(60 / 1.8, i / 28), xc = TIE_X(D), w = TIE_W / D;
      const [lx, ly] = P(WX(xc - w, D), 0, D), [rx] = P(WX(xc + w, D), 0, D), [cx] = P(WX(xc, D), 0, D);
      vas.push([lx, ly]); oik.push([rx, ly]); keski.push([cx, ly, D]);
    }
    polku(c, [...vas, ...oik.slice().reverse()]); c.fillStyle = '#273146'; c.fill();
    // reunaviivat (märkä valkoinen, himmeä) ja katkoviiva
    c.strokeStyle = '#51617F'; c.lineWidth = 2.5; c.lineCap = 'butt';
    for (const r of [vas, oik]) { c.beginPath(); r.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]))); c.stroke(); }
    c.fillStyle = '#5C6C8C';
    for (let j = 0; j < 22; j++) {
      const D0 = 1.8 * Math.pow(1.45, j), D1 = D0 * 1.12;
      const a = P(WX(TIE_X(D0), D0), 0, D0), b = P(WX(TIE_X(D1), D1), 0, D1);
      polku(c, [[a[0] - 5 * a[2], a[1]], [a[0] + 5 * a[2], a[1]], [b[0] + 5 * b[2], b[1]], [b[0] - 5 * b[2], b[1]]]); c.fill();
    }
  });
  // reunametsä tien oikealla puolella ja vasemmalla (yksittäiset puut, ilmaperspektiivi)
  K.maailma(14, (c) => {
    const yG = P(0, 0, 14)[1], sc = 1 / Math.max(14 - K.s, 1e-3);
    for (let i = 0; i < 26; i++) {
      const xs = -200 + i * 92 + hash(i * 3.3) * 40; if (xs > 960 && xs < 1230) continue; if (xs > 1230 && hash(i) < 0.35) continue;
      const [x] = P(WX(xs, 14), 0, 14), h = (150 + 130 * hash(i * 7.7)) * sc * 0.92;
      (hash(i * 5.1) < 0.65 ? K.kuusi : K.manty)(c, { x, y: yG + 4, h, siemen: i + 2, vari: ylos('#0D1A22'), valoVari: ylos('#122230'), valo: 0.02, runko: ylos('#0D1A22') });
    }
  });
  // ---- 3. auto kaukana tiellä ----
  const autoU = clamp((t - V.tIn) / (V.tOut - V.tIn), 0, 1);                  // matka-aika kahden cuen välillä (log D)
  const autoD = Math.exp(lerp(Math.log(14), Math.log(5.2), autoU)), autoX = WX(TIE_X(autoD) + TIE_W / autoD * 0.45, autoD);
  K.maailma(8, (c) => { if (autoU > 0) auto(c, K, P, autoX, autoD); });
  // ---- 4. jalkakäytävä, kauppa, katos, tolppa ----
  K.maailma(1.9, (c) => {
    const D0 = 1.18, D1 = 1.72;
    const q = (X, D) => P(X, 0, D);
    polku(c, [q(-3000, D1), q(5000, D1), q(5000, D0), q(-3000, D0)]); c.fillStyle = '#2D3850'; c.fill();
    polku(c, [q(-3000, D0 + 0.012), q(5000, D0 + 0.012), q(5000, D0), q(-3000, D0)]); c.fillStyle = '#4C5C7C'; c.fill();   // reunakivi
  });
  K.maailma(1.7, (c) => kauppa(c, K, P));
  K.maailma(1.3, (c) => {                                   // katos + penkki (+ tolppa)
    pysakkikatos(c, K, P);
  });
  K.maailma(1.12, (c) => pysakkitolppa(c, K, P));
  K.maailma(1.1, (c) => katulamppu(c, K, P));
  // lätäköt maassa (tumma vesi, heijastukset emissiivisessä kerroksessa)
  const LATAKOT = [{ X: 260, D: 0.92, rx: 170, rd: 0.04 }, { X: 700, D: 0.86, rx: 90, rd: 0.04 }, { X: 1060, D: 0.82, rx: 120, rd: 0.05 }, { X: 380, D: 0.72, rx: 110, rd: 0.035 }, { X: 1300, D: 0.95, rx: 100, rd: 0.04 }, { X: 540, D: 1.04, rx: 120, rd: 0.05 }, { X: 1440, D: 0.74, rx: 260, rd: 0.07 }];
  const lataku = (o) => { const pts = []; for (let i = 0; i < 36; i++) { const a = PI2 * i / 36, w = 1 + 0.16 * Math.sin(a * 3 + o.X * 0.013) + 0.1 * Math.sin(a * 5 + o.D * 7) + 0.06 * Math.sin(a * 8 + o.X), q = P(o.X + o.rx * w * Math.cos(a), 0, o.D + o.rd * w * Math.sin(a)); pts.push([q[0], q[1]]); } return pts; };
  const lataPolku = (c) => { c.beginPath(); for (const o of LATAKOT) lataku(o).forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]))); };   // kaikki lätäköt yhtenä alueena (ei päällekkäisyysvikaa)
  K.maailma(1.06, (c) => {                                  // lätäkkö = taivaan tumma peili
    lataPolku(c); c.fillStyle = '#04070E'; c.fill();
    c.save(); lataPolku(c); c.clip();
    const yy = LATAKOT.map((o) => lataku(o)).flat().map((p) => p[1]), y0 = Math.min(...yy), y1 = Math.max(...yy);
    const g = c.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, '#101C34'); g.addColorStop(0.5, '#080F1E'); g.addColorStop(1, '#04070E');
    c.fillStyle = g; c.fillRect(-500, y0, 3000, y1 - y0); c.restore();
    if (t >= V.tOut) {                                                                            // B004: pitkänomainen lätäkkö hänen edessään, ikkunan keltainen valopolku katkeilee sadepisaroiden renkaista
      const Xc = V.heroB(V.tPolku) + 330, pts = [];
      for (let i = 0; i < 40; i++) { const a2 = PI2 * i / 40, w2 = 1 + 0.12 * Math.sin(a2 * 3 + 1) + 0.08 * Math.sin(a2 * 7), q = P(Xc + 360 * w2 * Math.cos(a2), 0, 0.96 + 0.05 * w2 * Math.sin(a2)); pts.push(q); }
      const px = pts.map((q) => q[0]), py = pts.map((q) => q[1]), x0p = Math.min(...px), x1p = Math.max(...px), y0p = Math.min(...py), y1p = Math.max(...py);
      c.save(); c.filter = 'blur(2px)'; c.beginPath(); pts.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.closePath(); c.fillStyle = '#02040A'; c.fill(); c.filter = 'none'; c.clip();
      const tk = 0.55 + 0.45 * tahti, [fx] = P(V.heroB(V.tPolku) + 200, 0, 1.0);                       // valopolku: pystysuora keltainen viiru ikkunan peilikuvasta hänen jalkojensa luo
      const vg = c.createLinearGradient(0, y0p, 0, y1p); vg.addColorStop(0, `rgba(255,205,110,${0.95 * tk})`); vg.addColorStop(0.6, `rgba(255,185,90,${0.6 * tk})`); vg.addColorStop(1, `rgba(235,150,60,${0.15 * tk})`);
      c.globalCompositeOperation = 'lighter'; c.fillStyle = vg; c.filter = 'blur(2px)';
      for (let i = 0; i < 5; i++) { const w2 = 22 + 14 * hash(i * 3.7), dx = (hash(i * 9.1) - 0.5) * 40 * (i / 4), ya = lerp(y0p, y1p, i / 5), hh = (y1p - y0p) / 5 * (0.7 + 0.3 * hash(i * 5.3)); c.beginPath(); c.ellipse(fx + dx, ya + hh / 2, w2 / 2, hh / 2, 0, 0, PI2); c.fill(); }
      c.filter = 'none'; c.globalCompositeOperation = 'destination-out'; c.lineWidth = 3;
      for (let i = 0; i < 7; i++) {                                                                // sadepisaroiden renkaat katkovat polun
        const ph = (hash(i * 6.1) + t * (0.5 + 0.2 * hash(i * 3.3))) % 1, rx2 = (6 + 46 * ph) * (0.8 + 0.4 * hash(i)), cxp = lerp(x0p, x1p, 0.1 + 0.8 * hash(i * 8.3)), cyp = lerp(y0p, y1p, 0.2 + 0.6 * hash(i * 1.7));
        c.strokeStyle = `rgba(0,0,0,${0.9 * (1 - ph)})`; c.beginPath(); c.ellipse(cxp, cyp, rx2, rx2 * 0.22, 0, 0, PI2); c.stroke();
      }
      c.restore();
    }
  });

  // ---- 5. hän ja kuula käsissä (D = 1) ----
  K.maailma(1.0, (c) => {
    const jatko = t >= V.tOut;
    const hx = jatko ? V.heroB(t) : V.heroX(t), v = V.vaihe(jatko ? Math.min(t, V.tStop) : t);
    const [x, y, sc] = P(hx, 0, 1.0);
    const dxm = (hx - LAMP.headX) / PPM, pit = clamp(dxm / 1.4, 0.12, 1.3);   // varjon pituus: (etäisyys lampusta) / (lampun korkeus - hänen pituutensa)
    const piirto = (cc, X, Y, rr) => { cc.save(); cc.globalCompositeOperation = 'screen'; const wg = cc.createRadialGradient(X, Y, 0, X, Y, rr * 2.1); wg.addColorStop(0, 'rgba(255,226,160,0.5)'); wg.addColorStop(0.4, 'rgba(255,214,140,0.16)'); wg.addColorStop(1, 'rgba(255,214,140,0)'); cc.fillStyle = wg; cc.fillRect(X - rr * 2.2, Y - rr * 2.2, rr * 4.4, rr * 4.4); cc.restore();
    pallo(cc, {
      x: X, y: Y, r: rr, t, S, nimi: 'kasissa',
      sisa: (x2) => harju.piirraKuvaan(x2, t, 1920, 1080, S, { x: 960, y: 560, zoom: 1, esine: true }), sisaKeski: [960, 600], sisaSade: 560,
      kimalle: { ...AINEET.harju, mittakaava: 0.91, siemen: 3, kasa: { x: X - rr * 0.1, y: Y + rr * 0.62, rx: rr * 0.5, ry: rr * 0.18 }, asettunut: 1.6 },
      valo: [-0.6, -0.8], valoVari: '#EAF2FF', ymparisto: '#8FB0E0', rengas: jatko ? 1.4 : 1, marka: 1, laatu: rr > 90 ? 1.2 : rr > 30 ? 0.8 : 0.55,
    }); if (rr > 12) { rengasYlos(cc, X, Y, rr, t); lasiPisarat(cc, X, Y, rr, t); } };
    let kehoKaanto = null, pohja = kavely(v), katse = 0.55, paaKaanto = 0, nousu = 0, ilme = 'lepo', katseX = 0.1, katseY = 0;
    if (jatko) {
      const h0 = V.hyppy.alku, h1 = V.hyppy.loppu, hc = lerp(h0, h1, 0.19);             // hyppäävä motiivi: leuka ja katse nousevat hetkeksi
      if (t < V.tB4) nousu = smooth(hc - 0.5, hc, t) * (1 - smooth(hc + 0.4, hc + 1.4, t));
      if (t >= V.tB4 && t < V.tB5) { katse = 0.9; kehoKaanto = 0.12; }                  // raskaat askeleet: pää painuu; viistosti edestä (runko kääntyy kameraan)
      if (t >= V.tB5) {
        pohja = sekoitaAsento(kavely(v), ASENNOT.seisoo, smooth(V.tStop - 0.05, V.tStop + 0.35, t));
        const a0 = V.tB5, kaantyy = smooth(a0, a0 + 0.8, t) * (1 - smooth(a0 + 1.2, a0 + 2.0, t));   // 25,7-26,5 tielle, 26,5-26,9 pito, 26,9-27,7 takaisin kuulaan
        paaKaanto = kaantyy; katse = 0.55 * (1 - kaantyy);
        katseX = lerp(0.1, 0.9, kaantyy);
      }
    }
    const as = TOIMINNOT.kuulaKanto(1, { korkeus: 0.25, katse, pohja });
    if (nousu > 0) { as.paa -= 38 * nousu; as.kaula -= 14 * nousu; as.ilme = { ...ILMEET.lepo, katseY: -1.0 * nousu, nyokkays: 0.05 - 0.4 * nousu }; }
    if (kehoKaanto != null) as.kaanto = kehoKaanto;
    if (paaKaanto > 0) { as.kaanto = lerp(as.kaanto ?? 0.6, 0.86, paaKaanto); as.paa -= 6 * paaKaanto; as.ilme = { ...ILMEET.lepo, katseX: katseX }; }
    K.hahmo(c, {
      x, y, korkeus: HERO * sc, suunta: 1, varjoAlfa: 0.16, varjoPituus: pit,
      asento: { ...as, kuula: 1, kuulaPiirto: piirto },
    });
  });

  // ---- 6. yön tummennus: multiply-kerros, lampun kartio on reikä ----
  K.maailma(0.95, (c) => {
    const b = puskuri(c, (g) => {
      g.fillStyle = hex(NIGHT.map((v) => v * 255)); g.fillRect(-500, -500, 3000, 2200);
      g.globalCompositeOperation = 'destination-out';
      kartioMaski(g, 0.55, 0.9);
      // ikkunan hento valoalue jalkakäytävällä
      g.globalAlpha = 0.12;
      const D = KAUPPA.D, q = (xs, Dd) => P(WX(xs, Dd), 0, Dd);
      polku(g, [q(IKKUNA.xs0 - 40, D), q(IKKUNA.xs1 + 40, D), q(IKKUNA.xs1 + 130, 1.22), q(IKKUNA.xs0 - 130, 1.22)]); g.fill();
      polku(g, [q(IKKUNA.xs0, D), q(IKKUNA.xs1, D), q(IKKUNA.xs1 + 60, 1.4), q(IKKUNA.xs0 - 60, 1.4)]); g.fill();
      g.globalAlpha = 1;
    });
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'multiply'; c.drawImage(b, 0, 0); c.restore();
  });

  // ---- 7. emissiiviset: lamppu, ikkuna, vilkut, kartion valo, heijastukset, lätäköt ----
  K.maailma(0.9, (c) => {
    c.save();
    // kartion valo ilmassa: yksi pehmeä tilavuus (kirkkain lampun alla, hiipuu pituuden ja reunojen suuntaan) ja yksi pehmeä lattialaikku
    c.globalCompositeOperation = 'screen';
    kartioMaski(c, 0.1, 0.2, '#C8DCFF');
    c.restore();
    // ikkunan valo (katos peittää sen, kun kamera katsoo katoksen läpi: puskurissa katoksen suorakaide pois)
    {
      const kd = KATOS.D, [e0x, e0y] = P(WX(KATOS.xs0, kd), 0, kd), [e1x] = P(WX(KATOS.xs1, kd), 0, kd), [, e2y, esc] = P(WX(KATOS.xs0, kd), KATOS.k, kd);
      const bw = puskuri(c, (g) => { ikkunaValo(g, K, P); g.globalCompositeOperation = 'destination-out'; g.fillStyle = '#000'; g.fillRect(e0x - 22 * esc, e2y, e1x - e0x + 22 * esc, e0y - e2y); });
      c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1 - smooth(V.tB5 - 0.8, V.tB5 - 0.2, t); c.drawImage(bw, 0, 0); c.restore();   // B005: ikkuna jää katoksen taakse, ei hahmon päälle
    }
    // lamppu: kirkas LED-levy ja halo (säde hengittää äänekkyyden mukana)
    const hs = hSc * (1 + 0.08 * taso);
    c.save(); c.globalCompositeOperation = 'screen';
    { const rr = 110 * hs, g = c.createRadialGradient(hX, hY + 8 * hs, 0, hX, hY + 8 * hs, rr); [[0, 0.4], [0.2, 0.2], [0.5, 0.06], [1, 0]].forEach(([f, a]) => g.addColorStop(f, `rgba(207,224,255,${a})`)); c.fillStyle = g; c.fillRect(hX - rr, hY + 8 * hs - rr, 2 * rr, 2 * rr); }
    c.restore();
    c.fillStyle = '#F4F8FF'; c.fillRect(hX - 38 * hSc, hY + 11 * hSc, 76 * hSc, 5 * hSc);
    // lätäköiden heijastukset: lamppu (pystysuora kaista), ikkuna (keltainen)
    const [wxA] = P(WX(IKKUNA.xs0, KAUPPA.D), 0, KAUPPA.D), [wxB] = P(WX(IKKUNA.xs1, KAUPPA.D), 0, KAUPPA.D);
    {
      const yy = LATAKOT.map((o) => lataku(o)).flat().map((p) => p[1]), y0 = Math.min(...yy), y1 = Math.max(...yy);
      c.save(); lataPolku(c); c.clip(); c.globalCompositeOperation = 'screen';
      const juova = (xc, lev, rgb, a) => {                     // pehmeä pystyjuova: vaakasuunnassa kellokäyrä, alaspäin hiipuva
        const g = c.createLinearGradient(xc - lev, 0, xc + lev, 0);
        [[0, 0], [0.3, 0.35], [0.5, 1], [0.7, 0.35], [1, 0]].forEach(([f, k]) => g.addColorStop(f, `rgba(${rgb},${a * k})`));
        c.fillStyle = g; const N = 16; for (let j = 0; j < N; j++) { const f = (j + 0.5) / N; c.globalAlpha = Math.sin(Math.PI * f) * (1 - 0.5 * f); c.fillRect(xc - lev, y0 + (y1 - y0) * j / N, 2 * lev, (y1 - y0) / N + 1); } c.globalAlpha = 1;
      };
      juova(hX, 20 * hSc, '214,230,255', 0.55);                 // lampun heijastus: kapea pystyjuova
      const wm = (wxA + wxB) / 2, ww = (wxB - wxA);
      juova(wm, ww * 0.3, '250,205,110', 0.22);                 // ikkunan heijastus: pehmeä keltainen juova
      c.restore();
      // sadepisaroiden renkaat lätäköissä valokartion sisällä: rengas syntyy ja laajenee ajan funktiona; tiheys = sateen tiheys (äänekkyys)
      c.save(); lataPolku(c); c.clip(); c.globalCompositeOperation = 'screen'; c.lineWidth = 1.4;
      for (let i = 0; i < 70; i++) {
        if (hash(i * 4.3 + 0.5) > tiheys * 0.9) continue;
        const o = LATAKOT[i % LATAKOT.length], per = 0.7 + 0.5 * hash(i * 1.7), ph = fract(t / per + hash(i * 6.1));
        const a = PI2 * hash(i * 2.2), rr = Math.sqrt(hash(i * 3.3 + 1));
        const X = o.X + o.rx * 0.8 * rr * Math.cos(a), D = o.D + o.rd * 0.8 * rr * Math.sin(a);
        const dl = Math.hypot(X - LAMP.headX, (D - LAMP.D) / MD * PPM) / LAMP.R, tehoR = 1 - dl;       // kartion sisällä
        if (tehoR <= 0.05) continue;
        const [qx, qy, qs] = P(X, 0, D), qy2 = P(X, 0, D + MD)[1];
        const rx = ph * 0.3 * PPM * qs, ry = rx * Math.abs(qy2 - qy) / (PPM * qs);
        c.globalAlpha = 0.5 * tehoR * Math.pow(1 - ph, 1.6); c.strokeStyle = '#DCE9FF';
        c.beginPath(); c.ellipse(qx, qy, Math.max(rx, 0.5), Math.max(ry, 0.3), 0, 0, PI2); c.stroke();
      }
      c.restore();
    }
    // auton ajovalot (valkoiset pisteet) ja himmeä valokiila tiellä
    if (autoU > 0) {
      const [ax, ay, asc] = P(autoX, 0, autoD), m = PPM * asc;
      c.save(); c.globalCompositeOperation = 'screen';
      polku(c, [[ax - 0.5 * m, ay - 0.5 * m], [ax + 0.5 * m, ay - 0.5 * m], [ax + 1.9 * m, ay + 0.9 * m], [ax - 1.9 * m, ay + 0.9 * m]]); c.globalAlpha = 0.07; c.fillStyle = '#DCE8FF'; c.fill();
      c.globalAlpha = 0.9; c.fillStyle = '#F4F8FF';
      for (const dx of [-0.62, 0.62]) { c.beginPath(); c.arc(ax + dx * m, ay - 0.55 * m, Math.max(1.3, 0.1 * m), 0, PI2); c.fill(); }
      c.restore();
    }
    // tuulivoimaloiden vilkut (valkoinen, tahdissa) ja LED-pisteet horisontissa
    TURBIINIT.forEach((o, i) => {
      const kulma = V.roottori.paikka(t) * 0.7 + i * 1.3; void kulma;
      const [bx, by, sc] = P(WX(o.xs, o.D), 0, o.D), ty = by - 95 * o.k * PPM * sc;
      const a = 0.28 + 0.72 * tahti;
      c.save(); c.globalCompositeOperation = 'screen';
      c.globalAlpha = 0.2 * a; c.fillStyle = '#F4F8FF'; c.beginPath(); c.arc(bx + 1.4 * o.k * sc, ty - 3 * o.k * sc, 4 + 5 * tahti, 0, PI2); c.fill();
      c.globalAlpha = Math.min(1, a + 0.15); c.beginPath(); c.arc(bx + 1.4 * o.k * sc, ty - 3 * o.k * sc, 1.9 + 0.8 * tahti, 0, PI2); c.fill();
      c.restore();
    });
    for (let i = 0; i < 9; i++) {
      const xs = 80 + 1900 * hash(i * 3.7 + 1), D = 220 + 200 * hash(i * 1.9), [px, py] = P(WX(xs, D), 0, D);
      c.fillStyle = i % 3 === 0 ? '#E9C070' : '#DCE8FF'; c.globalAlpha = 0.85; c.fillRect(px - 1, py - 1.6, 2.2, 2.2); c.globalAlpha = 1;
    }
  });

  // ---- 8. sade: näkyy vain valokartiossa (D >= 0,9 tässä, lähimmät pysyvässä kerroksessa) ----
  const sadeN = 800, tiheys = clamp(0.4 + 0.5 * taso, 0.3, 0.8);
  const sadePiirto = (c, lahi) => {
    c.save(); c.globalCompositeOperation = 'screen'; c.lineCap = 'round';
    const v = 9 * PPM;
    for (let i = 0; i < sadeN; i++) {
      if (hash(i * 7.13) > tiheys) continue;
      const a = PI2 * hash(i * 1.31 + 0.7), rr = Math.sqrt(hash(i * 2.77 + 3.1));
      const X = LAMP.headX + rr * Math.cos(a) * LAMP.R, D = LAMP.D + rr * Math.sin(a) * LAMP.RD;
      if ((D < 0.92) !== lahi) continue;
      if (lahi && hash(i * 3.9) > 0.45) continue;
      const Y = LAMP.H * (1 - fract(hash(i * 5.3) + t * v / LAMP.H * (0.9 + 0.2 * hash(i * 9.9))));
      const f = 1 - Y / LAMP.H, e = smooth(0, 0.16, f - rr);
      if (e <= 0.001) continue;
      const q0 = P(X, Y, D), q1 = P(X, Y + 26, D), sc = q0[2];
      if (lahi) { c.globalAlpha = 0.07 * e; c.strokeStyle = '#DCE9FF'; c.lineWidth = 6 * sc; c.beginPath(); c.moveTo(q0[0], q0[1]); c.lineTo(q1[0], q1[1]); c.stroke(); }
      c.globalAlpha = (lahi ? 0.28 : 0.45) * e * (1 - 0.45 * rr); c.strokeStyle = '#E6F0FF'; c.lineWidth = Math.max(0.8, (lahi ? 2.0 : 1.0) * sc);
      c.beginPath(); c.moveTo(q0[0], q0[1]); c.lineTo(q1[0], q1[1]); c.stroke();
    }
    c.restore();
  };
  K.maailma(0.85, (c) => sadePiirto(c, false));
  K.pysyva((c) => sadePiirto(c, true));
}

const TURBIINIT = [{ xs: 240, D: 210, k: 1.25 }, { xs: 470, D: 300, k: 1.2 }, { xs: 700, D: 380, k: 1.15 }, { xs: 1700, D: 340, k: 1.2 }, { xs: 1880, D: 250, k: 1.3 }];

function kuulaTausta(c, w, h) {             // pallon takana ylösalaisin kuvautuva ulompi maailma: vain valot läpäisevät (lamppu, tie, ikkuna)
  c.fillStyle = '#060A12'; c.fillRect(0, 0, w, h);
  c.fillStyle = '#2A3850'; c.beginPath(); c.moveTo(640, 1080); c.lineTo(1160, 1080); c.lineTo(1020, 470); c.lineTo(900, 470); c.closePath(); c.fill();
    c.fillStyle = 'rgba(214,230,255,0.25)'; c.beginPath(); c.arc(430, 170, 150, 0, PI2); c.fill();
  c.fillStyle = 'rgba(214,230,255,0.4)'; c.beginPath(); c.arc(430, 170, 80, 0, PI2); c.fill();
  c.fillStyle = '#F2F8FF'; c.beginPath(); c.arc(430, 170, 40, 0, PI2); c.fill();
}

export const kortti = teeKortti({
  id: 'pysakki', paletti: { tausta: '#060A14' },
  valo: { kohti: [-0.6, -0.8], vari: '#EAF2FF', varjo: '#04070E', heitto: [1.0, 0.12], reuna: 0.7, savy: 0.25 },
  horisontti: HOR, vesiraja: GY, valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;

// ---------------------------------------------------------------------------------------------------------------
// Lähikuvat: B001 (alkukuva), B006-B007 (nosto ja keinutus), B008-B010 (X1: O3 lähestyminen, O4 lasin pinta, O5 neste)
// ---------------------------------------------------------------------------------------------------------------
export function teksti(t, S) {              // alkukortti: videon ainoa teksti; sammuu cuella korkea_sisaan_001 (6,75 -> 7,1)
  const tIn = S.cue('korkea_sisaan_001').t, a = 0.8 * smooth(0.3, 1.0, t) * (1 - smooth(tIn, tIn + 0.35, t));
  return a > 0.001 ? [{ tyyppi: 'opas', teksti: 'JEAN SIBELIUS \u00B7 KULLERVO OP. 7 \u00B7 I', alpha: a }] : [];
}

let KASVO = null;
function kasvoKuva() {                      // hänen kasvonsa heijastuksena: pehmeä vaalea siluetti (ei yksityiskohtia), tekee O2:n renkaan
  if (KASVO) return KASVO;
  const b = new OffscreenCanvas(160, 200), g = b.getContext('2d');
  g.filter = 'blur(5px)';
  g.fillStyle = '#C9A98E'; g.beginPath(); g.ellipse(80, 108, 40, 56, 0, 0, PI2); g.fill();
  g.fillStyle = '#D8BC70'; g.beginPath(); g.ellipse(80, 70, 46, 38, 0, Math.PI, PI2); g.fill();
  g.fillStyle = '#3B2C28'; g.beginPath(); g.ellipse(64, 104, 5, 3, 0, 0, PI2); g.ellipse(98, 104, 5, 3, 0, 0, PI2); g.fill();
  return (KASVO = b);
}

function ulkoKuva(t) {                      // pysäkin oma ulompi maailma ILMAN häntä: lamppu, valokartio (alas), märän tien valolaikku, sade (pallon läpi ylösalaisin)
  return (c, w, h) => {
    const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#0A1424'); g.addColorStop(0.55, '#101C30'); g.addColorStop(0.6, '#1B2A42'); g.addColorStop(1, '#0B121E');
    c.fillStyle = g; c.fillRect(0, 0, w, h);
    const lx = 0.5 * w, ly = 0.3 * h, my = 0.78 * h;
    c.save(); c.globalCompositeOperation = 'screen';
    const kg = c.createLinearGradient(0, ly, 0, my); kg.addColorStop(0, 'rgba(180,208,255,0.2)'); kg.addColorStop(1, 'rgba(180,208,255,0.03)');
    c.filter = 'blur(18px)'; c.fillStyle = kg; c.beginPath(); c.moveTo(lx - 24, ly + 10); c.lineTo(lx + 24, ly + 10); c.lineTo(lx + 0.2 * w, my); c.lineTo(lx - 0.2 * w, my); c.closePath(); c.fill(); c.filter = 'none';
    c.save(); c.translate(lx, my); c.scale(1, 0.22);                                              // märän tien valolaikku (pallon yläosassa ylösalaisin)
    const pg = c.createRadialGradient(0, 0, 0, 0, 0, 0.26 * w); pg.addColorStop(0, 'rgba(200,222,255,0.4)'); pg.addColorStop(0.5, 'rgba(170,200,250,0.14)'); pg.addColorStop(1, 'rgba(170,200,250,0)');
    c.fillStyle = pg; c.fillRect(-0.26 * w, -0.26 * w, 0.52 * w, 0.52 * w); c.restore();
    c.lineCap = 'round'; c.strokeStyle = '#E4EEFF';
    for (let i = 0; i < 300; i++) {                         // sade suoraan alas kartiossa (pallon läpi ylösalaisin: nousee ylöspäin)
      const yy = ly + ((hash(i * 5.7) + t * (0.9 + 0.3 * hash(i * 9.1))) % 1) * (my - ly), fr = (yy - ly) / (my - ly);
      const x = lx + (hash(i * 3.1) - 0.5) * (0.04 * w + 0.4 * w * fr);
      c.globalAlpha = 0.5 * (1 - Math.abs(x - lx) / (0.02 * w + 0.2 * w * fr)); if (c.globalAlpha <= 0.02) continue; c.lineWidth = 2 + 2 * hash(i * 2.2);
      c.beginPath(); c.moveTo(x, yy); c.lineTo(x, yy + 42); c.stroke();
    }
    c.restore();
    c.save(); c.globalCompositeOperation = 'screen';
    const lg = c.createRadialGradient(lx, ly, 0, lx, ly, 110);
    [[0, 1], [0.1, 0.8], [0.3, 0.25], [0.6, 0.06], [1, 0]].forEach(([f, a]) => lg.addColorStop(f, `rgba(236,244,255,${a})`));
    c.fillStyle = lg; c.fillRect(lx - 110, ly - 110, 220, 220);
    c.restore();
    c.fillStyle = '#F6FAFF'; c.fillRect(lx - 30, ly - 3, 60, 7);
  };
}

// lasin pinta pallon päällä: sadepisarat (isot, valon puolella piste) ja valumat; lampun pieni peiliheijastus (pystykaista) valon puolella
function lasiPisarat(cc, X, Y, rr, t) {
  cc.save(); cc.beginPath(); cc.arc(X, Y, rr * 0.97, 0, PI2); cc.clip();
  for (let i = 0; i < 16; i++) {
    const a = PI2 * hash(i * 4.7 + 1.1), d = Math.sqrt(hash(i * 2.3 + 5.5)) * 0.82, pr = rr * (0.022 + 0.05 * Math.pow(hash(i * 7.7), 2));
    const px = X + Math.cos(a) * d * rr, py = Y + Math.sin(a) * d * rr;
    cc.globalAlpha = 0.5; cc.strokeStyle = '#06101C'; cc.lineWidth = Math.max(1, pr * 0.2); cc.beginPath(); cc.arc(px, py, pr, 0.3, 2.9); cc.stroke();
    cc.globalAlpha = 0.16; cc.fillStyle = '#B8D0F0'; cc.beginPath(); cc.arc(px, py, pr, 0, PI2); cc.fill();
    cc.globalAlpha = 0.9; cc.fillStyle = '#FFFFFF'; cc.beginPath(); cc.arc(px - pr * 0.38, py - pr * 0.4, Math.max(1.3, pr * 0.22), 0, PI2); cc.fill();
  }
  for (let i = 0; i < 3; i++) {                              // valumat: pitkä kapea noro alaspäin, alapäässä pisara
    const x = X + (hash(i * 9.3 + 2) - 0.5) * 1.1 * rr, y0 = Y - rr * (0.7 - 0.5 * hash(i * 1.9)), L = rr * (0.3 + 0.35 * hash(i * 6.1)), yl = y0 + L * (0.6 + 0.4 * Math.sin(t * 0.3 + i));
    cc.globalAlpha = 0.28; cc.strokeStyle = '#C8DCF8'; cc.lineWidth = Math.max(1.5, rr * 0.012); cc.lineCap = 'round'; cc.beginPath(); cc.moveTo(x, y0); cc.lineTo(x, yl); cc.stroke();
    cc.globalAlpha = 0.5; cc.beginPath(); cc.arc(x, yl, Math.max(2, rr * 0.02), 0, PI2); cc.fillStyle = '#E4EEFF'; cc.fill();
  }
  const lx = X - rr * 0.62, ly = Y - rr * 0.52;              // lampun peiliheijastus lasin pinnalla: pieni valopää ja kartio alas
  cc.globalAlpha = 0.95; cc.fillStyle = '#FFFFFF'; cc.fillRect(lx - rr * 0.07, ly - rr * 0.012, rr * 0.14, Math.max(2, rr * 0.022));
  cc.globalAlpha = 0.28; cc.beginPath(); cc.moveTo(lx - rr * 0.035, ly + rr * 0.02); cc.lineTo(lx + rr * 0.035, ly + rr * 0.02); cc.lineTo(lx + rr * 0.08, ly + rr * 0.16); cc.lineTo(lx - rr * 0.08, ly + rr * 0.16); cc.closePath(); cc.fill();
  cc.restore();
}

// O1: ulompi katu ylösalaisin pallon REUNAVYÖHYKKEESSÄ, peittävänä (source-over): tumma katu, alfa kasvaa reunaa kohti (0,15 -> 0,85);
// kirkkaita vain pieni ylösalainen lamppu + kartio (lighter) ja märän tien kapea valokaista. Lamppu vastakkaisella puolella kuin oikea lamppu (linssi kääntää).
function rengasYlos(cc, X, Y, rr, t) {
  cc.save(); cc.beginPath(); cc.arc(X, Y, rr * 0.985, 0, PI2); cc.clip();
  const g = cc.createRadialGradient(X, Y, rr * 0.74, X, Y, rr);
  g.addColorStop(0, 'rgba(4,8,18,0)'); g.addColorStop(0.3, 'rgba(4,8,18,0.15)'); g.addColorStop(0.75, 'rgba(5,10,22,0.55)'); g.addColorStop(1, 'rgba(5,10,22,0.85)');
  cc.fillStyle = g; cc.fillRect(X - rr, Y - rr, 2 * rr, 2 * rr);
  const a = 0.42, lx = X + Math.cos(a) * rr * 0.84, ly = Y + Math.sin(a) * rr * 0.84;          // lamppu oikealla hieman keskilinjan alapuolella (todellinen lamppu on vasemmalla ylhäällä)
  cc.globalCompositeOperation = 'lighter';
  const kl = rr * 0.36, kg = cc.createLinearGradient(0, ly, 0, ly - kl);                       // kartio osoittaa ylös
  kg.addColorStop(0, 'rgba(170,200,255,0.75)'); kg.addColorStop(1, 'rgba(150,185,240,0)');
  cc.fillStyle = kg; cc.beginPath(); cc.moveTo(lx - rr * 0.015, ly); cc.lineTo(lx + rr * 0.015, ly); cc.lineTo(lx + rr * 0.1, ly - kl); cc.lineTo(lx - rr * 0.1, ly - kl); cc.closePath(); cc.fill();
  cc.strokeStyle = 'rgba(225,238,255,0.8)'; cc.lineCap = 'round'; cc.lineWidth = Math.max(1, rr * 0.006);
  for (let i = 0; i < 9; i++) {                                                                // sade nousee kartiossa
    const f = (hash(i * 5.7) + t * (0.6 + 0.3 * hash(i * 9.1))) % 1, y = ly - f * kl, x = lx + (hash(i * 3.1) - 0.5) * 2 * rr * (0.012 + 0.08 * f);
    cc.beginPath(); cc.moveTo(x, y); cc.lineTo(x, y - rr * 0.03); cc.stroke();
  }
  cc.save(); cc.translate(lx, ly - kl - rr * 0.03); cc.scale(1, 0.25);                         // märän tien valokaista kartion yläpäässä
  const pg = cc.createRadialGradient(0, 0, 0, 0, 0, rr * 0.17); pg.addColorStop(0, 'rgba(170,200,255,0.6)'); pg.addColorStop(1, 'rgba(170,200,255,0)');
  cc.fillStyle = pg; cc.fillRect(-rr * 0.17, -rr * 0.17, rr * 0.34, rr * 0.34); cc.restore();
  const lg = cc.createRadialGradient(lx, ly, 0, lx, ly, rr * 0.2); lg.addColorStop(0, 'rgba(255,255,255,1)'); lg.addColorStop(0.3, 'rgba(225,238,255,0.7)'); lg.addColorStop(1, 'rgba(200,220,255,0)');
  cc.fillStyle = lg; cc.fillRect(lx - rr * 0.2, ly - rr * 0.2, rr * 0.4, rr * 0.4);
  cc.fillStyle = '#fff'; cc.fillRect(lx - rr * 0.05, ly - rr * 0.012, rr * 0.1, Math.max(2, rr * 0.024));
  cc.restore();
}

function lahikuva(K, t, S, V) {
  const taso = V.taso(t), ulko = ulkoKuva(t);
  const sisa = (x2) => harju.piirraKuvaan(x2, t, 1920, 1080, S, { x: 960, y: 560, zoom: 1, esine: true });
  const sisaR = (x2) => harju.piirraKuvaan(x2, t, 1920, 1080, S, { x: 960, y: 560, zoom: 1 });   // sisämaailma ilman esine-tilaa (O4-O5: seuraava kuva)
  const alku = t < V.tIn;
  const x1 = t >= V.tO4;
  // kuulan ja käsien tila
  const h = alku ? 0 : smooth(V.tNosto, V.tNosto1, t);                                          // nosto 0 -> 1
  let ny = 0;                                                                                    // keinutus: piikki ylös iskusta (0,16 s), alas (0,30 s)
  for (const tk of V.RAV) ny += 0.55 * smooth(tk - 0.16, tk, t) * (1 - smooth(tk, tk + 0.30, t));
  const KOKO0 = alku ? 3800 : 4284;                                                              // hahmon korkeus px (kuula 0,52/7,5 x korkeus)
  const zoomT = smooth(V.tO3, V.tO4, t);                                                         // O3: kamera työntyy kuulaan, mittakaava log
  const Z = x1 ? Math.exp(Math.log(1100 / (0.52 / 7.5 * KOKO0)) * 1) : Math.exp(Math.log(1100 / (0.52 / 7.5 * KOKO0)) * zoomT);
  const H = KOKO0 * Z, u = H / 7.5;
  // kuulan kohde ruudulla; nosto ja keinutus seurataan (kuvakehys seuraa 0,8)
  const seuranta = 0.8;
  const dBy = (h - 1) * 0.6 + ny, dBx = (h - 1) * 0.2;                                           // kuulan siirtymä rigin yksiköissä viitteeseen (h = 1, ny = 0)
  const kuvaY = lerp(alku ? 560 : 380, 540, zoomT), kuvaX = 960;
  const ph = V.vaihe(t);
  const pohja = alku ? kavely(ph) : ASENNOT.seisoo;
  const KUULA_DX = alku ? 0.1375 : 0.0868, KUULA_DY = alku ? -0.6977 : -0.7194;                                                    // kuulan keskipiste jalkapisteestä hahmon korkeuksina (kalibroitu)
  const fx = kuvaX + (1 - seuranta) * dBx * u - KUULA_DX * H - dBx * u;
  const fy = kuvaY - (1 - seuranta) * dBy * u - KUULA_DY * H + dBy * u;
  // valo hahmoon: kartio kirkastuu 0,5 -> 4,3 s (alkukuva), muuten lampun valossa
  const kirk = alku ? lerp(0.25, 1, smooth(V.tAks, V.tKrk, t)) : 1;
  const asetettu = 1.6 * (1 - 0.4 * smooth(V.tNosto, V.RAV[0] ?? V.tNosto1, t)) * (1 - smooth((V.RAV[0] ?? V.tNosto1) - 0.05, (V.RAV[0] ?? V.tNosto1) + 0.3, t));
  const valahdys = alku ? smooth(V.tKrk - 0.05, V.tKrk, t) * (1 - smooth(V.tKrk, V.tKrk + 0.3, t)) : 0;
  const kasvot = alku ? undefined : { kuva: kasvoKuva(), kulma: 2.35, sade: 0.82, koko: 0.5, alfa: 0.95 };

  K.pysyva((c) => {
    const W = 1920, HH = 1080;
    if (t >= V.tO4) {
      const eroaa = t >= V.tO5;
      const vaarist = lerp(0.6, 1, smooth(V.tO4, V.tVesi, t)) * (1 - 0.35 * smooth(V.tVesi + 0.1, V.tO5, t));
      const kim = { ...AINEET.harju, maara: 14000, mittakaava: 1.1, siemen: 7, ravistukset: V.RAV, valo: [-0.6, -0.8] };
      if (!eroaa) lasinO4(c, { t, S, sisa: sisaR, ulko, viiva: smooth(V.tVesi - 0.1, V.tVesi + 0.1, t), vaarist, kimalle: kim, tVesi: V.tVesi });
      else {
        const av = smooth(V.tO5, V.tO5 + 0.2, t), nb = lasinPuskuri(c, (b) => neste(b, { sisa: sisaR, avaa: av }));
        c.save(); c.setTransform(1, 0, 0, 1, 0, 0); try { c.filter = `blur(${Math.round(14 * m0(c) * (1 - 0.5 * av))}px)`; } catch (e) { /* */ } c.drawImage(nb, 0, 0); c.filter = 'none'; c.restore();
        c.save(); c.globalAlpha = 0.5 * (1 - 0.35 * av); c.fillStyle = '#3F5878'; c.fillRect(0, 0, W, HH); c.restore();                // nesteen siniharmaa: harju vain aavistuksena
        kimalle(c, { t, S, ...kim, alue: [0, 0, W, HH] });
        kimalle(c, { t, S, ...kim, siemen: 11, maara: 70, mittakaava: 3.4, syvyys: 'etu', alue: [0, 0, W, HH] });                    // 4-8 isoa sumeaa lähihiutaletta
      }
      return;
    }
    // ---- tausta: yö, märkä asfaltti, sumeat lampun valoympyrät (bokeh), sade ----
    c.save();
    const g = c.createLinearGradient(0, 0, 0, HH); g.addColorStop(0, '#060B16'); g.addColorStop(0.55, '#0B1424'); g.addColorStop(0.7, '#132036'); g.addColorStop(1, '#0A101C');
    c.fillStyle = g; c.fillRect(0, 0, W, HH);
    const paral = alku ? V.vaihe(t) * 0.587 * 306 * 12.4 * 0.16 : 0;                              // tausta liukuu vastakkaiseen suuntaan hänen askeleidensa mukana
    c.globalCompositeOperation = 'screen';
    for (let i = -1; i < 4; i++) {
      const bx = 330 + i * 880 - (paral % 880), by = 230 + 60 * hash(i * 2.7 + 1), br = 70 + 40 * hash(i * 1.9);   // pehmeä bokeh: kirkas ydin, hiipuva reuna
      const bg = c.createRadialGradient(bx, by, 0, bx, by, br);
      bg.addColorStop(0, 'rgba(245,250,255,0.95)'); bg.addColorStop(0.2, 'rgba(225,238,255,0.6)'); bg.addColorStop(0.6, 'rgba(190,212,255,0.16)'); bg.addColorStop(1, 'rgba(190,212,255,0)');
      c.fillStyle = bg; c.fillRect(bx - br, by - br, 2 * br, 2 * br);
      c.save(); c.translate(bx, 860); c.scale(0.16, 1);                                           // märän asfaltin heijastus: pehmeä pystysuuntainen ellipsi
      const rg = c.createRadialGradient(0, 0, 0, 0, 0, 380); rg.addColorStop(0, 'rgba(170,200,255,0.16)'); rg.addColorStop(1, 'rgba(170,200,255,0)');
      c.fillStyle = rg; c.fillRect(-380, -380, 760, 760); c.restore();
    }
    c.restore();
    // sade: sumeat paksut lähivirut ja ohuet terävät, suoraan alas; tihenee äänekkyyden mukana
    const tih = clamp(0.35 + 0.55 * taso, 0.3, 0.9);
    c.save(); c.globalCompositeOperation = 'screen'; c.lineCap = 'round'; c.strokeStyle = '#DCE9FF';
    for (let i = 0; i < 420; i++) {
      if (hash(i * 7.13) > tih) continue;
      const near = hash(i * 3.3) < 0.18, v = near ? 1.9 : 1.1, len = near ? 190 : 80;
      const x = hash(i * 1.7) * 2100 - 90, y = ((hash(i * 5.3) + t * v * (0.9 + 0.2 * hash(i * 9.9))) % 1) * (HH + len) - len;
      c.globalAlpha = near ? 0.10 : 0.22; c.lineWidth = near ? 9 : 1.6;
      if (near) c.filter = 'blur(4px)';
      c.beginPath(); c.moveTo(x, y); c.lineTo(x, y + len); c.stroke();
      if (near) c.filter = 'none';
    }
    c.restore();
    // ---- hahmo ja kuula ----
    const pii = puskuri(c, (b) => {
      b.save();
      const piirto = (cc, X, Y, rr) => {
        if (location.search.includes('kalib')) console.log('KUULA', t.toFixed(2), X.toFixed(1), Y.toFixed(1), rr.toFixed(1));
        pallo(cc, {
          x: X, y: Y, r: rr, t, S, nimi: 'kasissa',
          sisa, sisaKeski: [960, 600], sisaSade: 560, 
          kimalle: { ...AINEET.harju, mittakaava: 0.91, siemen: 3, kasa: { x: X - (alku ? 0.3 : 0.1) * rr, y: Y + (alku ? 0.45 : 0.72) * rr, rx: rr * (alku ? 0.45 : 0.5), ry: rr * (alku ? 0.2 : 0.15) }, asettunut: asetettu, ravistukset: V.RAV, valo: [-0.6, -0.8] },
          valo: [-0.6, -0.8], valoVari: '#EAF2FF', ymparisto: '#8FB0E0', rengas: 1.5, marka: 1, kasvot, laatu: rr > 250 ? 1.3 : 1.0,
        });
        rengasYlos(cc, X, Y, rr, t);
        lasiPisarat(cc, X, Y, rr, t);
        if (valahdys > 0.01) {                                                                   // yksi hiutale välähtää pohjakasassa (ensimmäinen kimallus)
          const fxp = X - rr * 0.3, fyp = Y + rr * 0.45;
          cc.save(); cc.beginPath(); cc.arc(X, Y, rr, 0, PI2); cc.clip(); cc.globalCompositeOperation = 'lighter';
          const gg = cc.createRadialGradient(fxp, fyp, 0, fxp, fyp, rr * 0.09 * valahdys + 2);
          gg.addColorStop(0, `rgba(255,248,215,${0.95 * valahdys})`); gg.addColorStop(1, 'rgba(255,240,190,0)');
          cc.fillStyle = gg; cc.fillRect(fxp - rr * 0.15, fyp - rr * 0.15, rr * 0.3, rr * 0.3);
          cc.fillStyle = `rgba(255,255,255,${valahdys})`; const L = rr * 0.11 * valahdys + 1;
          cc.beginPath(); cc.moveTo(fxp, fyp - L); cc.lineTo(fxp + L * 0.09, fyp); cc.lineTo(fxp, fyp + L); cc.lineTo(fxp - L * 0.09, fyp); cc.closePath(); cc.fill();
          cc.beginPath(); cc.moveTo(fxp - L, fyp); cc.lineTo(fxp, fyp + L * 0.09); cc.lineTo(fxp + L, fyp); cc.lineTo(fxp, fyp - L * 0.09); cc.closePath(); cc.fill();
          cc.restore();
        }
      };
      K.hahmo(b, { x: fx, y: fy, korkeus: H, suunta: 1, varjoAlfa: 0, varjoPituus: 0,
        asento: { ...TOIMINNOT.kuulaKanto(1, { korkeus: h, katse: 0.55, nosto: ny, pohja }), kuula: 1, kuulaPiirto: piirto } });
      b.restore();
      // valo hahmoon (lampun kartio): pimeys vasemmalta ylhäältä kirkkaaksi, oikea alareuna jää hämärämmäksi
      b.globalCompositeOperation = 'source-atop';
      const dg = b.createLinearGradient(0, 0, W, HH);
      dg.addColorStop(0, `rgba(3,6,14,${(0.55 * (1 - kirk)).toFixed(3)})`); dg.addColorStop(1, `rgba(3,6,14,${(0.15 + 0.7 * (1 - kirk)).toFixed(3)})`);
      b.fillStyle = dg; b.fillRect(0, 0, W, HH);
      b.globalCompositeOperation = 'source-over';
    });
    c.drawImage(pii, 0, 0);
    {                                                                                          // lampun ohut kylmä reunavalo (lamppu takana ylhäällä vasemmalla): hihassa, käsissä, reppussa
      const m = c.getTransform(), W2 = pii.width, H2 = pii.height;
      if (!lahikuva.r || lahikuva.r.width !== W2 || lahikuva.r.height !== H2) lahikuva.r = new OffscreenCanvas(W2, H2);
      const r = lahikuva.r.getContext('2d'), d = Math.max(2, 7 * m.a * Z);
      r.setTransform(1, 0, 0, 1, 0, 0); r.globalCompositeOperation = 'source-over'; r.globalAlpha = 1; r.clearRect(0, 0, W2, H2);
      r.drawImage(pii, 0, 0); r.globalCompositeOperation = 'destination-out'; r.drawImage(pii, d, d);
      r.globalCompositeOperation = 'source-in'; r.fillStyle = '#C4DBFF'; r.fillRect(0, 0, W2, H2);
      c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'screen'; c.globalAlpha = 0.55 * (alku ? kirk : 1); c.drawImage(lahikuva.r, 0, 0); c.restore();
    }
    // pehmeä lampun valo ylävasemmalta (ei heitä varjoa)
    c.save(); c.globalCompositeOperation = 'screen';
    const lg = c.createRadialGradient(0, 0, 0, 0, 0, 1400); lg.addColorStop(0, `rgba(170,200,255,${(0.10 * kirk).toFixed(3)})`); lg.addColorStop(1, 'rgba(170,200,255,0)');
    c.fillStyle = lg; c.fillRect(0, 0, W, HH); c.restore();
    c.restore();
  });
}

function kuulaTausta2(ulko) { return ulko; }

// O4: lasin pinta. lasinPinta() + vesiviivan lähellä kuva venyy viivan molemmin puolin (vääristymä huipussa), lasin pinnalla pisaroita ja valumaa,
// sadeviirut venyvät viivaa kohti (ylhäällä) ja muuttuvat sen alla hiutaleiksi (kimalle, sama tiheys kuin myrskyssä).
function lasinPuskuri(c, piirra) {
  const W = c.canvas.width, H = c.canvas.height;
  if (!lasinPuskuri.b || lasinPuskuri.b.width !== W || lasinPuskuri.b.height !== H) lasinPuskuri.b = new OffscreenCanvas(W, H);
  const b = lasinPuskuri.b.getContext('2d');
  b.setTransform(1, 0, 0, 1, 0, 0); b.globalCompositeOperation = 'source-over'; b.globalAlpha = 1; b.filter = 'none'; b.clearRect(0, 0, W, H);
  b.setTransform(c.getTransform()); piirra(b); b.setTransform(1, 0, 0, 1, 0, 0);
  return lasinPuskuri.b;
}
const m0 = (c) => c.getTransform().a;
function lasinO4(c, o) {
  const { t, viiva, vaarist, tVesi } = o, W = 1920, H = 1080, m = c.getTransform();
  const yv = (x) => H * (1 - viiva) + (14 * Math.sin(x * 0.006 + t * 3.1) + 6 * Math.sin(x * 0.017 - t * 5.3));
  const buf = lasinPuskuri(c, (b) => lasinPinta(b, o));
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(buf, 0, 0); c.restore();
  const tulo = smooth(0.45, 0.0, Math.abs(t - tVesi));                      // venytys huipussa vesiviivan hetkellä
  const KS = 6, D = 130, N = 18, k = (v) => m.a * v;                       // viipaleen leveys, venytysalue (px), kaistoja per puoli
  if (tulo > 0.01 && viiva > 0.02 && viiva < 0.98) {
    const kerroin = 1.25 + 0.4 * vaarist * tulo;                             // lähdealue kutistetaan: kuva venyy viivan ympärillä
    for (let x = 0; x < W; x += KS) {
      const y0 = yv(x + KS / 2);
      for (const sg of [-1, 1]) {
        for (let i = 0; i < N; i++) {
          const d0 = D * i / N, d1 = D * (i + 1) / N;                        // kohdealue (etäisyys viivasta)
          const s0 = D * Math.pow(d0 / D, kerroin), s1 = D * Math.pow(d1 / D, kerroin);   // lähde: viivan lähellä kutistunut
          const sy = sg < 0 ? y0 - s1 : y0 + s0, dy = sg < 0 ? y0 - d1 : y0 + d0;
          c.globalAlpha = smooth(0, 0.3, (D - d0) / D);              // sulautuu reunoilla
          c.drawImage(buf, k(x) + m.e, k(sy) + m.f, k(KS), Math.max(1, k(s1 - s0)), x, dy, KS + 0.5, d1 - d0 + 0.5);
        }
      }
    }
    c.globalAlpha = 1;
  }
  if (viiva > 0.02 && viiva < 0.98) {                                        // neste sinistää ja pehmentää alaosan; viivan kohdalla paksu taittuva kaista (meniski)
    c.save();
    c.beginPath(); c.moveTo(0, H + 5); for (let x = 0; x <= W; x += 20) c.lineTo(x, yv(x)); c.lineTo(W, H + 5); c.closePath();
    const ng = c.createLinearGradient(0, H * (1 - viiva), 0, H); ng.addColorStop(0, 'rgba(40,90,150,0.42)'); ng.addColorStop(1, 'rgba(30,70,130,0.26)');
    c.fillStyle = ng; c.fill();
    for (const [lw, col] of [[56, 'rgba(170,205,245,0.16)'], [26, 'rgba(215,235,255,0.3)'], [8, 'rgba(250,253,255,0.6)']]) { c.strokeStyle = col; c.lineWidth = lw; c.lineJoin = 'round'; c.beginPath(); for (let x = 0; x <= W; x += 16) (x ? c.lineTo(x, yv(x) + 6) : c.moveTo(x, yv(x) + 6)); c.stroke(); }
    c.strokeStyle = 'rgba(6,14,30,0.5)'; c.lineWidth = 4; c.beginPath(); for (let x = 0; x <= W; x += 16) (x ? c.lineTo(x, yv(x) + 34) : c.moveTo(x, yv(x) + 34)); c.stroke();
    c.restore();
  }
  // sadeviirut venyvät viivaa kohti (ylhäällä)
  c.save(); c.lineCap = 'round'; c.globalCompositeOperation = 'screen'; c.strokeStyle = '#DCE9FF';
  for (let i = 0; i < 150; i++) {
    const x = hash(i * 2.9 + 1) * W, yl = yv(x), ph = (hash(i * 4.1) + t * (1.4 + hash(i * 6.2))) % 1, y = ph * yl;
    const yak = smooth(0, 1, y / yl), len = 20 + 190 * yak * yak;
    c.globalAlpha = 0.5 * (1 - 0.6 * yak) * tulo + 0.1; c.lineWidth = 1.5 + 3 * yak;
    const y1 = Math.min(y + len, yl - 2); if (y1 <= y) continue;
    c.beginPath(); c.moveTo(x, y); c.lineTo(x, y1); c.stroke();
  }
  c.restore();
  // lasin pinnalla pisaroita ja valumaa (sama pinta kuin pallon pisarat, suurennettuna)
  c.save();
  for (let i = 0; i < 46; i++) {
    const px = hash(i * 3.7 + 2) * W, py0 = hash(i * 5.9 + 4) * H, valu = ((0.02 + 0.05 * hash(i * 8.1)) * (t - tVesi + 1.2) * 400) % 160, py = py0 + valu, pr = 5 + 20 * Math.pow(hash(i * 1.3), 2);
    const kv = 1 + 1.3 * smooth(200, 0, Math.abs(py - yv(px))); c.save(); c.translate(px, py); c.scale(1 / Math.sqrt(kv), kv); c.translate(-px, -py);   // pisarat venyvät viivaa lähestyessä
    c.globalAlpha = 0.2; c.fillStyle = '#9FB8DC'; c.beginPath(); c.moveTo(px - pr * 0.28, py); c.lineTo(px + pr * 0.28, py); c.lineTo(px, py - valu - pr); c.closePath(); c.fill();
    c.globalAlpha = 0.5; c.strokeStyle = '#0A1220'; c.lineWidth = Math.max(1, pr * 0.18); c.beginPath(); c.arc(px, py, pr, 0.25, 2.9); c.stroke();
    c.globalAlpha = 0.85; c.fillStyle = '#FFFFFF'; c.beginPath(); c.arc(px - pr * 0.4, py - pr * 0.4, Math.max(1.5, pr * 0.22), 0, PI2); c.fill();
    c.restore();
    c.globalAlpha = 0.14; c.fillStyle = '#C8DCFF'; c.beginPath(); c.arc(px, py, pr, 0, PI2); c.fill();
  }
  c.restore();
}
