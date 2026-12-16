// k16 "Kylmä sauna" – versio 4 (käsikirjoitus v3, K16, §3.8; Nikon katselupalaute 7.12.: halot, kiuas ja tulenteko uusittu). Kirjasto: visual/kortti.js. Paletti ja saunan muoto K05:n talvesta (PALETIT.talvi).
// HALUAA lämmitä · TEKEE kantaa halot sylissä, laskee ne pinoon, polvistuu kiukaan sivulle, avaa luukun, työntää halot pesään pää edellä, raapaisee tikun (kahdesti, kumpikin sammuu),
// kolmas sytyttää tuohen, puhaltaa pesään, istuu taaksepäin ja lämmittää kämmeniä etäältä · ESTE tuli ei syty · TUNNE yksinäinen lämpö, helpotus.
// Ulkokuva (talvi, K05:n sauna, piippu kylmä): hän kantaa halot jälkiään pitkin ovelle, ovi aukeaa (cresc_aalto_042), kamera ajaa oviaukosta sisään (sulautus oviaukon pimeässä).
// Sisällä: kiuas on 3D-apuprojektiolla (PW): peltinen runko, saranoitu valurautaluukku (sarana vasemmalla, kahva oikealla, aukeaa sivulle), tuhkaluukku alla, päällä kivikori
// (kivet lepäävät kerroksittain toistensa ja korin reunan varassa), savupiippu. Halot ovat halkaistuja koivuhalkoja (halko(): vaalea halkaisupinta, tuohikylki mustin viiruin, päätykolmio).
// ritardando_007: tuli syttyy (liekki vain pesän sisällä; ulos tulee hehku ja kipinä); savu piipusta ja ikkunaan valo (+0..4 s, +2..6 s).
// LÄHTÖ (työlista 1, lyönti 9; ei koko ruudun pyyhkäisyä): tasanne_028: hän nousee polvelta (käsi polvella), sulkee luukun raolle, kääntyy vaiheittain ja kävelee ovelle iskuilla (aksentti_B_174/175 ym.);
// leikkaus ulos iskulla (tCut), hän astuu ovesta ja lähtee oikealle (kotiin päin); tasanne_ff_004: oven valo lankeaa hangelle (kasvaa koko lähdön ajan).
// VALONLÄHDE ulko: matala aurinko (SUN) saunan katon takana, valo oikealta ja takaa: varjot vasemmalle ja alas (heitto), seinät vastavalossa tummat, reunavalo katonharjalla. Hämärä: ei tähtiä (valkoiset pisteet ovat lumihiutaleita).
// VALONLÄHDE sisä: ei aurinkoa; vain pesän tuli ja tikku (MC): hahmo valaistu tulen puolelta, varjot tulesta poispäin lattialle ja penkin esineet seinälle; ennen tulta vain himmeä kylmä ikkuna- ja ovivalo (heikko varjo).
//
// ANKKURITAULUKKO (CLAUDE.md 1). liike | cue/kanava | muoto
//  KERROS 1 PULSSI JA RYTMI
//   askeleet (ulkona ja sisällä, askel per isku, jäljet lumeen)           | S.ev.iskut (kontakti iskun hetkellä)                       | jatkuva vaihe, 0.45 lineaarinen + 0.55 smoothstep
//   TEON VAIHEET (jokainen yksi tai useampi tahti, >= 0.6 s), rajat = iskut tArr:sta fermaatti_029:n alkuun (Bn(i)):
//     halot lattialle pinoon (kantamus laskeutuu)                        | tArr .. Bn(2) = tLay                                       | kyykky, kantamus smoothstep pinoon
//     polvistuu luukun sivulle, käsi kahvalle                            | tLay .. Bn(3) = tKnee                                      | kn smoothstep, kantapäille 0.8
//     avaa luukun kahvasta (sarana vasemmalla, kääntö 100 astetta)       | tKnee .. Bn(4) = tOpenEnd                                  | smoothstep; käsi seuraa kahvaa
//     halko 1 pesään pää edellä (käsi aukon ulkopuolella)                | tOpenEnd .. Bn(5) = tLog1                                  | nosto 0.35 s, työntö smoothstep
//     halko 2 pesään ristikkäin                                          | Bn(5) .. Bn(6) = tLog2                                     | sama
//     tuohirulla pesään (toisella kädellä)                               | Bn(6) .. Bn(7) = tTuohi                                    | smoothstep
//     tulitikkurasia taskusta, tikku rasiaan                             | Bn(7) .. Bn(9)                                             | käsi smoothstep
//   tikun raapaisu: veto taakse 0.4 s, isku, liekki syttyy              | fermaatti_029 alku (498.24), fermaatti_030 alku, fermaatti_031 alku | liekki 0.1 s
//   hengityshöyry: yksi uloshengitys per tahdin alku                    | S.ev.tahdin_alut; kanava kayratorvet voimana               | 2.8 s; katkeaa fermaattien alkuun 0.3 s
//   liekin ja kämmenten hankauksen vaihe                                | soitin.rytmi_tiheys (S.voima massa 1 kitka 2)              | amp: rytmi_tiheys 0.55..0.85
//  KERROS 2 MELODIA
//   suun aukko, kun hän laulaa (vain syttymisen jälkeen)                | soitin.kayratorvet (>0.3) + laulu_fraasit                  | tasoita 0.05/0.25 s
//   katse ylös laulaessa, pää nousee                                    | sama laulu + melodia_f0 (luotettavuus > 0.6)               | 0.2/0.6 s
//  KERROS 3 BASSO JA MAA
//   tuuli, lumi, savu piipusta, kaislat                                 | orkesteri_aanekkyys (S.voima massa 2 kitka 1.5)            | ks. K05
//   kamera: sisäänajo, työnäkymä, KASVOJEN LÄHIKUVA (pää 36 % kuvasta)  | cresc_aalto_042; polvistuminen; fermaatti_031 loppu .. ritardando_007 .. +2.6 s | integroitu orkesteri_aanekkyys (massa 3 kitka 1.5)
//   savu, ikkunan valo, oven valo, jäljet                               | ritardando_007 (+0..4, +2..6)                              | integroitu orkesteri; smoothstep (ennallaan)
//   LÄHTÖ: nousu polvelta, luukku raolle, käännös, kävely ovelle         | tasanne_028 (nousun alku); iskut (tUp1 .. tCut; askel per isku) | f smoothstep; luukku: tasanne_028+0.3 .. tPush1 (isku); käännös frontaalin kautta
//   LÄHTÖ: kamera sisällä seuraa häntä ovelle, leikkaus ulos             | iskut (tCut), integroitu orkesteri_aanekkyys               | massa 3 kitka 1.5; ei pyyhkäisyä
//   LÄHTÖ ulkona: astuu ovesta, kävelee oikealle, kamera vetäytyy laajaksi | iskut (tCut .. tasanne_ff_004), kanava orkesteri           | askel per isku
//   oven valo hangelle                                                  | tasanne_ff_004 (kasvaa tCut .. t1, integroitu orkesteri)   | alfa 1 .. 2,3x, viuhka pitenee
//   pesän tulen koko                                                    | ritardando_007 .. tasanne_027, integroitu orkesteri        | massa 3 kitka 1.5
//  KERROS 4 SOITIN
//   käyrätorvi = hänen äänensä: höyryn voima ja laulu                   | soitin.kayratorvet                                         | ks. yllä
//   tremolo = värinä: liekin värinä kasvaa                              | tremolo_ehdokas_010 + rytmi_tiheys                         | gauss-ennakko 0.5/3 s
//   jouset/puhaltimet: luukun sulkeutuminen raolleen                    | jousiaksentti 517.6 (tClose)                               | 0.9 s
//  KERROS 5 PITKÄT SÄVELET JA SISÄÄNTULOT
//   ovi aukeaa, kamera sisään                                           | cresc_aalto_042                                            | ovi 0.9 s, sulautus 1.1 s
//   tikku palaa kunnes fermaatti loppuu                                 | fermaatti_029 / _030 loppu (sammuu 0.4 s)                  | liekki pienenee, savuvana
//   fermaatti_031: kolmas tikku sytyttää tuohen, hengitys pysähtyy      | fermaatti_031 .. loppu                                     | tuohi käpertyy, pieni liekki pesän sisällä
//   puhallus pesään (kasvot 30-40 cm aukosta)                           | fermaatti_031 loppu .. ritardando_007                      | höyryvirta, hiillos kasvaa
//   tuli syttyy, valo kasvoilla, hän vetäytyy taakse                    | ritardando_007                                             | liekki 0.7 s
//   kipinäpurkaus aukosta                                               | tutti-isku (515.74)                                        | ballistiset kipinät
//   kämmenet auki kohti luukkua etäältä, hankaus                        | cresc_aalto_045 + 1.0 (jousiaksentti)                      | smoothstep
//   kämmenet suulle, uloshengitys                                       | jousiaksentti 520.4 .. 522.6 (tasanne_027 alku)            | 0.8 s
//   huivin otteen löysäys                                               | jousiaksentit 527.2, 527.35                                | 0.8 s
//   (aksentti_B ja heikot soitinkanavat: ei omaa esinettä)
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT, TOIMINNOT, sekoitaAsento, piirraKeho, kavely } from '../keho.js';
import { ILMEET, sekoita as sekoitaIlme } from '../hahmo.js';
import { PALETIT } from './k05.js';

const P = PALETIT.talvi;
const TALVI = 0.6;
const HOR = 600;
const SKYK = [[0, [38, 70, 118]], [200, [78, 112, 160]], [380, [150, 172, 202]], [520, [214, 206, 208]], [630, [240, 216, 188]], [700, [244, 226, 200]]];   // sininen hämärä, lämmin horisontti
const SKYY = [], SKY = [];
for (let y = 0; y < 700; y += 14) { let i = 0; while (SKYK[i + 1][0] <= y) i++; const [y0, c0] = SKYK[i], [y1, c1] = SKYK[i + 1], u = (y - y0) / (y1 - y0); SKYY.push(y); SKY.push(`rgb(${c0.map((v, j) => Math.round(v + (c1[j] - v) * u)).join(',')})`); }
const SUN = { x: 1330, y: 394 };                         // matala aurinko saunan katon takana
// ulkokuva
const HU = 340, HE = HU / 7.5, YG = 860, STEP_U = 2.2 * HE;
const OVI = { x: 1030, w: 70, y0: 500 };               // oven vasen reuna, leveys, yläreuna; alareuna YG
const SAUNA_X = { g0: 1010, g1: 1120, katto: 392, seina: 470 };
// sisäkuva (oma maailma, 1080p-yksiköt)
const HI = 560, HH = HI / 7.5, YF = 900, YW = 862, STEP_I = 2.2 * HH, XH = 1130;   // XH = polvistumispaikka; YW = seinän ja lattian raja
// kiuas: 3D-apuprojektio (a = leveys L-sivua pitkin, b = syvyys, z = korkeus metreinä; kamera katsoo vasemmalta edestä, L-sivu = etusivu kohti ovea)
const SO = [1190, 897], AX = [215, 10], BX = [235, -24], ZP = 320;
const PW = (a, b, z) => [SO[0] + a * AX[0] + b * BX[0], SO[1] + a * AX[1] + b * BX[1] - z * ZP];
const SW = 0.62, SD = 0.55, SZ0 = 0.07, SZ1 = 0.98;               // kiukaan mitat (m)
const DA0 = 0.14, DA1 = 0.42, DZ0 = 0.30, DZ1 = 0.58;             // tulipesän aukko L-sivulla
const MC = PW((DA0 + DA1) / 2, 0, (DZ0 + DZ1) / 2);               // aukon keskipiste
const HOLE = [PW(DA0, 0, DZ0), PW(DA1, 0, DZ0), PW(DA1, 0, DZ1), PW(DA0, 0, DZ1)];
const holeReitti = (g) => { g.beginPath(); HOLE.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); };
const LL = 0.34, LLpx = LL * Math.hypot(BX[0], BX[1]);             // halon pituus (m) ja kuvassa (syvyysakselilla)
const HOLEP = PW(0.27, 0.02, 0.43);                                 // tikun kärki tulipesän suulla
const seq1 = (keys) => { const f = seq(keys); return (t) => f(t)[0]; };
const ICD = 0.0123;                                      // sisäkuvan tason avain (kuten K05:n KORTTI_D)
const IC = { c: null };
const rgb = (a) => `rgb(${Math.round(a[0])},${Math.round(a[1])},${Math.round(a[2])})`;
const hexRgb = (h) => { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
const mix3 = (a, b, k) => a.map((x, i) => x + (b[i] - x) * k);

// epäsymmetrinen alipäästö koko aikajanalle kerran (60 Hz): puhdas aikafunktio
function tasoita(f, ta, tb, nousu, lasku) {
  const dt = 1 / 60, n = Math.ceil((tb - ta) / dt) + 2, y = new Float32Array(n);
  const au = 1 - Math.exp(-dt / Math.max(nousu, 1e-3)), ad = 1 - Math.exp(-dt / Math.max(lasku, 1e-3));
  let v = f(ta);
  for (let i = 0; i < n; i++) { const x = f(ta + i * dt); v += (x - v) * (x > v ? au : ad); y[i] = v; }
  return (t) => { const u = clamp((t - ta) / dt, 0, n - 2.001), i = Math.floor(u); return y[i] * (1 - (u - i)) + y[i + 1] * (u - i); };
}
// avainkehys: [t, ...arvot], smoothstep väleissä (nopeus nolla avaimissa: hitaat alut ja loput)
const seq = (keys) => (t) => {
  if (t <= keys[0][0]) return keys[0].slice(1);
  for (let i = 0; i < keys.length - 1; i++) {
    const a = keys[i], b = keys[i + 1];
    if (t < b[0]) { const e = smooth(a[0], b[0], t); return a.slice(1).map((v, j) => v + (b[j + 1] - v) * e); }
  }
  return keys[keys.length - 1].slice(1);
};
function pehmeaPilvi(c, x, y, rx, ry, vari, a) {
  if (a < 0.004 || rx < 1) return;
  c.save(); c.translate(x, y); c.scale(1, ry / rx);
  const g = c.createRadialGradient(0, 0, 0, 0, 0, rx);
  g.addColorStop(0, `rgba(${vari},${a})`); g.addColorStop(0.5, `rgba(${vari},${a * 0.6})`); g.addColorStop(1, `rgba(${vari},0)`);
  c.fillStyle = g; c.beginPath(); c.arc(0, 0, rx, 0, 7); c.fill(); c.restore();
}
// tykkylumikuusi: K.kuusi + lumi jokaisen kerroksen reunalla (lumi valon puolella kirkas, varjopuolella sininen)
function tykkyKuusi(c, K, o) {
  const { x, y, h, siemen = 1, vari, tuuli = 0, leveys = 0.34 } = o;
  K.kuusi(c, { x, y, h, siemen, vari, valoVari: '#E8EFF5', tuuli, leveys, valo: 0.05 });
  const n = 7 + Math.floor(hash(siemen) * 4), tw = tuuli * 0.02 * h;
  for (let i = 2; i <= n; i++) {
    const u = i / n, wr = leveys * h * 0.5 * u * (0.8 + 0.3 * hash(siemen + i)), wl = leveys * h * 0.5 * u * (0.8 + 0.3 * hash(siemen + i + 50));
    const ty = y - h + u * h * 0.92, cx = x + tw * (1 - u);
    const kuori = (a, b, k) => {
      c.beginPath(); c.moveTo(cx + a * 0.98, ty - h * 0.002); c.lineTo(cx + a * 0.45, ty - h * 0.026); c.lineTo(cx + b * 0.2, ty - h * 0.034); c.lineTo(cx + b * 0.5, ty - h * 0.024); c.lineTo(cx + b * 0.98, ty - h * 0.002);
      c.quadraticCurveTo(cx + b * 0.8, ty + h * 0.018 * k, cx + b * 0.55, ty + h * 0.006); c.quadraticCurveTo(cx + b * 0.3, ty + h * 0.02 * k, cx, ty + h * 0.008); c.quadraticCurveTo(cx + a * 0.3, ty + h * 0.022 * k, cx + a * 0.55, ty + h * 0.006); c.quadraticCurveTo(cx + a * 0.8, ty + h * 0.016 * k, cx + a * 0.98, ty - h * 0.002); c.closePath();
    };
    c.fillStyle = '#B9CADB'; kuori(-wl, wr, 1);  c.fill();
    c.fillStyle = '#F4F8FB'; kuori(-wl * 0.05, wr, 0.7); c.fill();
  }
}
// kinokset: pehmeitä lumikumpuja (valo oikealta: oikea rinne kirkas, vasen sininen)
function kinos(c, x0, y, w) {
  const n = Math.max(2, Math.round(w / 170));
  for (let i = 0; i < n; i++) {
    const hs = hash(i * 4.7 + 1), a = x0 + (w * i) / n - 40 * hs, l = w / n + 80 + 70 * hs, h = 12 + 26 * hs;
    c.fillStyle = '#BCCDDD'; c.beginPath(); c.moveTo(a, y + 4); c.bezierCurveTo(a + l * 0.2, y - h, a + l * 0.45, y - h * 1.1, a + l * 0.55, y - h * 0.9); c.bezierCurveTo(a + l * 0.8, y - h * 0.5, a + l * 0.9, y, a + l, y + 4); c.closePath(); c.fill();
    c.fillStyle = '#F5F9FB'; c.beginPath(); c.moveTo(a + l * 0.3, y - h * 0.75); c.bezierCurveTo(a + l * 0.4, y - h * 1.08, a + l * 0.5, y - h * 1.1, a + l * 0.58, y - h * 0.9); c.bezierCurveTo(a + l * 0.78, y - h * 0.5, a + l * 0.88, y - h * 0.15, a + l * 0.95, y + 2); c.bezierCurveTo(a + l * 0.8, y - h * 0.1, a + l * 0.55, y - h * 0.45, a + l * 0.3, y - h * 0.75); c.closePath(); c.fill();
  }
}
function liekki(c, x, y, w, h, sway, kerros) {      // yksi lieko: ulko-, keski- ja sisäliekki (ei punaista)
  const vari = ['#EE8F33', '#FFB84A', '#FFF0B2'];
  for (let k = 0; k < 3; k++) {
    const ww = w * (1 - 0.32 * k), hh = h * (1 - 0.3 * k), sw = sway * (1 - 0.15 * k);
    c.fillStyle = vari[k]; c.globalAlpha = kerros ?? 1;
    c.beginPath(); c.moveTo(x - ww / 2, y);
    c.bezierCurveTo(x - ww * 0.62, y - hh * 0.42, x + sw * 0.55 - ww * 0.12, y - hh * 0.78, x + sw, y - hh);
    c.bezierCurveTo(x + sw * 0.55 + ww * 0.12, y - hh * 0.78, x + ww * 0.62, y - hh * 0.42, x + ww / 2, y);
    c.closePath(); c.fill();
  }
  c.globalAlpha = 1;
}
// puupino ulkona (Niko P43/11: ei 2D-ympyröitä): halkaistut koivuhalot päät katsojaan päin (kiilan muotoinen pää, tuohikaari), pino jatkuu syvyyteen (sivu + lumen peittämä yläpinta)
const PINO = { sx: 46, sy: 24 };                         // syvyyden siirtymä kuvassa (oikealle ylös)
function puupino(c, YG) {
  const x0 = 80, x1 = 250, rivit = 5, per = 7, dy = 24, dx = (x1 - x0) / per, yT = YG - 4 - rivit * dy, { sx, sy } = PINO;
  c.fillStyle = '#3F342B'; c.fillRect(70 + sx, YG - 126 - sy, 7, 126); c.fillRect(251 + sx, YG - 126 - sy, 7, 126);                       // takatolpat
  // sivu (oikea): halkojen kyljet syvyyteen, varjossa
  for (let r = 0; r < rivit; r++) { const y = YG - 4 - r * dy; c.fillStyle = r % 2 ? '#8E8676' : '#A39A88'; c.beginPath(); c.moveTo(x1, y); c.lineTo(x1 + sx, y - sy); c.lineTo(x1 + sx, y - sy - dy + 2); c.lineTo(x1, y - dy + 2); c.closePath(); c.fill();
    c.strokeStyle = 'rgba(40,36,32,0.55)'; c.lineWidth = 1.2; for (let m = 0; m < 3; m++) { const u = 0.2 + 0.3 * m + 0.1 * hash(r * 3.1 + m); c.beginPath(); c.moveTo(x1 + sx * u, y - sy * u - 5 - 9 * hash(r + m * 2.3)); c.lineTo(x1 + sx * u + 7, y - sy * u - 9 - 9 * hash(r + m * 2.3)); c.stroke(); } }
  // päät: kiila (halkaisupinnat) + tuohikaari; jokainen eri asennossa
  c.fillStyle = '#3A322B'; c.fillRect(x0 - 3, yT + 6, x1 - x0 + 6, rivit * dy - 2);   // halkojen välit: pinon sisus on varjossa
  for (let r = 0; r < rivit; r++) for (let q = 0; q < per; q++) {
    const h1 = hash(r * 7.3 + q * 3.1), h2 = hash(r * 2.9 + q * 5.7 + 1), cx = x0 + (q + 0.5) * dx + (r % 2 ? 5 : -5) * (h1 - 0.5), cy = YG - 4 - (r + 0.5) * dy, R0 = 11.5;
    const a0 = h1 * 6.2832, kul = 1.9 + 1.5 * h2;                                                                                        // kiilan kärkikulma 110..195 astetta (neljännes tai puolikas)
    const kx = cx - 0.45 * R0 * Math.cos(a0 + kul / 2), ky = cy - 0.45 * R0 * Math.sin(a0 + kul / 2);                                    // kärki (pölkyn ydin)
    c.fillStyle = h2 > 0.5 ? '#E3D3AE' : '#D2BF96'; c.beginPath(); c.moveTo(kx, ky); c.arc(kx, ky, R0 * 1.35, a0, a0 + kul); c.closePath(); c.fill();
    c.strokeStyle = 'rgba(120,96,62,0.55)'; c.lineWidth = 1; c.beginPath(); c.arc(kx, ky, R0 * 0.55, a0 + 0.15, a0 + kul - 0.15); c.stroke(); c.beginPath(); c.arc(kx, ky, R0 * 0.95, a0 + 0.1, a0 + kul - 0.1); c.stroke();   // vuosirenkaat
    c.strokeStyle = '#F4F1E8'; c.lineWidth = 3; c.beginPath(); c.arc(kx, ky, R0 * 1.35, a0, a0 + kul); c.stroke();                         // tuohi
    c.strokeStyle = '#2B2622'; c.lineWidth = 1.4; for (let m = 0; m < 3; m++) { const am = a0 + kul * (0.2 + 0.3 * m); c.beginPath(); c.arc(kx, ky, R0 * 1.35, am, am + 0.12); c.stroke(); }   // tuohen mustat viirut
    c.strokeStyle = 'rgba(60,48,36,0.5)'; c.lineWidth = 1; c.beginPath(); c.moveTo(kx + R0 * 1.35 * Math.cos(a0), ky + R0 * 1.35 * Math.sin(a0)); c.lineTo(kx, ky); c.lineTo(kx + R0 * 1.35 * Math.cos(a0 + kul), ky + R0 * 1.35 * Math.sin(a0 + kul)); c.stroke();   // halkaisupintojen särmät
  }
  // lumi pinon päällä: yläpinta syvyyteen + etureunan paksuus
  c.fillStyle = '#C3D3E1'; c.beginPath(); c.moveTo(x0 - 14, yT + 2); c.lineTo(x1 + 12, yT + 2); c.lineTo(x1 + 12 + sx, yT + 2 - sy); c.lineTo(x1 + 12 + sx, yT + 13 - sy); c.lineTo(x1 + 12, yT + 13); c.lineTo(x0 - 14, yT + 13); c.closePath(); c.fill();
  c.fillStyle = '#EEF4F8'; c.beginPath(); c.moveTo(x0 - 14, yT + 2); c.quadraticCurveTo((x0 + x1) / 2, yT - 9, x1 + 12, yT + 2); c.lineTo(x1 + 12 + sx, yT + 2 - sy); c.quadraticCurveTo((x0 + x1) / 2 + sx, yT - 9 - sy, x0 - 14 + sx, yT + 2 - sy); c.closePath(); c.fill();
  c.fillStyle = '#55463A'; c.fillRect(70, YG - 126, 7, 126); c.fillRect(251, YG - 126, 7, 126);                                         // etutolpat
}
// halko: halkaistu koivuhalko, kolmiulotteinen kiila. Pinnat: halkaisupinta (vaalea kiila ylhäällä), tuohikylki (valkoinen, mustat viirut), päätykolmio (renkaat).
// (x, y) = keskipiste, l = pituus, r = puolipaksuus, kulma (rad), paa = +1 | -1 (kummassa päässä kolmio näkyy), s = siemen, himmea 0..1 (vastavalo)
function halko(c, x, y, l, r, kulma, paa = 1, s = 1, himmea = 0) {
  c.save(); c.translate(x, y); c.rotate(kulma); if (paa < 0) c.scale(-1, 1);
  const h = l / 2, dim = (col) => (himmea > 0 ? rgb(mix3(hexRgb(col), [34, 40, 56], himmea)) : col);
  // tuohikylki (alaosa)
  let g = c.createLinearGradient(0, -0.1 * r, 0, r); g.addColorStop(0, dim('#F4F2EC')); g.addColorStop(1, dim('#B5B2AA'));
  c.fillStyle = g; c.beginPath(); c.moveTo(-h, -0.1 * r); c.lineTo(h, -0.1 * r); c.lineTo(h, 0.7 * r); c.quadraticCurveTo(h, r, h - 0.35 * r, r); c.lineTo(-h + 0.35 * r, r); c.quadraticCurveTo(-h, r, -h, 0.7 * r); c.closePath(); c.fill();
  c.fillStyle = dim('#27231F');                                          // mustat tuohiviirut
  for (let i = 0; i < 7; i++) {
    const u = hash(s * 7.3 + i * 3.1), v = hash(s * 2.9 + i * 5.7), w = l * (0.05 + 0.09 * v), px = -h * 0.9 + l * 0.8 * u, py = 0.12 * r + 0.62 * r * hash(s + i * 1.7);
    c.fillRect(px, py, w, Math.max(1.2, r * 0.11));
  }
  g = c.createLinearGradient(0, -0.95 * r, 0, -0.1 * r); g.addColorStop(0, dim('#F6EACB')); g.addColorStop(1, dim('#DDC893'));   // halkaisupinta (vaalea kiila)
  c.fillStyle = g; c.beginPath(); c.moveTo(-h, -0.1 * r); c.lineTo(h, -0.1 * r); c.lineTo(h - 0.1 * r, -0.95 * r); c.lineTo(-h + 0.4 * r, -0.95 * r); c.closePath(); c.fill();
  c.strokeStyle = dim('#BFA46C'); c.lineWidth = Math.max(0.8, r * 0.05);
  for (let i = 0; i < 3; i++) { const yy = -0.25 * r - 0.2 * r * i; c.beginPath(); c.moveTo(-h * 0.9 + l * 0.05 * i, yy); c.lineTo(h * 0.9 - l * 0.08 * i, yy - 0.02 * r); c.stroke(); }
  // päätykolmio
  const ex = h + 0.04 * r, ax = h - 0.85 * r;
  c.beginPath(); c.moveTo(ax, -0.95 * r); c.lineTo(ex, -0.95 * r); c.lineTo(ex, 0.98 * r); c.quadraticCurveTo(ex - 0.85 * r, 0.55 * r, ax, -0.95 * r); c.closePath();
  g = c.createLinearGradient(ax, -r, ex, r); g.addColorStop(0, dim('#F7EBCD')); g.addColorStop(1, dim('#E0CB98')); c.fillStyle = g; c.fill();
  c.strokeStyle = dim('#8C7448'); c.lineWidth = Math.max(0.9, r * 0.07); c.stroke();
  c.save(); c.clip(); c.strokeStyle = dim('#B9985A'); c.lineWidth = Math.max(0.7, r * 0.05);
  for (let i = 1; i <= 3; i++) { c.beginPath(); c.arc(ex, -0.95 * r, 0.42 * r * i, 0, 7); c.stroke(); }
  c.restore();
  c.restore();
}

function tuohiRulla(g, cur) {   // tuohirulla: kääritty koivuntuohi, päässä näkyy kierre; cur 0..1 = käpertyminen ja hiiltyminen
  const k = (a, b) => rgb(mix3(a, b, cur));
  g.fillStyle = k([236, 226, 198], [44, 32, 26]); g.beginPath(); g.roundRect(-14 + 3 * cur, -5 + cur, 28 - 6 * cur, 10 - 2 * cur, 4); g.fill();
  g.fillStyle = k([34, 30, 26], [18, 12, 10]); for (const x of [-6, 1, 8]) g.fillRect(x, -3, 4 - cur, 1.4);
  g.fillStyle = k([214, 198, 160], [30, 22, 18]); g.beginPath(); g.ellipse(-14 + 3 * cur, 0, 3.6, 5, 0, 0, 7); g.fill();
  g.strokeStyle = k([120, 98, 62], [14, 10, 8]); g.lineWidth = 1.1; g.beginPath(); g.arc(-14 + 3 * cur, 0, 1.8, 0, 5); g.stroke();
}

const kehoCv = typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(64, 64) : null;
const kehoK = (h, suunta, pose) => piirraKeho(kehoCv.getContext('2d'), { x: 0, y: 0, korkeus: h, suunta, asento: pose, talvi: TALVI });

const kortti = teeKortti({
  id: 'k16', otsikko: 'Kylmä sauna', paletti: P,
  valo: { kohti: [0.88, -0.42], vari: '#FFF1D6', varjo: '#2A3A52', heitto: [-0.45, 0.22], reuna: 0.5, savy: 0.12 },
  horisontti: HOR, vesiraja: 860,
  valmistele(S) {
    const cueT = (id) => S.cue(id).t;
    const cueE = (id) => { const c = S.cue(id); return c.loppu ?? c.t + (c.kesto || 1.5); };
    const aikaId = (id) => { const c = S.cue(id); return c ? c.t : S.aikaAnkkurista(id); };
    const t0 = aikaId('kertaus_b'), t1 = aikaId('tasanne_ff_004');
    const tIn = cueT('cresc_aalto_042'), tF1 = cueT('fermaatti_029'), tF1e = cueE('fermaatti_029');
    const tTa = cueT('tasanne_025'), tF2 = cueT('fermaatti_030'), tF2e = cueE('fermaatti_030');
    const tF3 = cueT('fermaatti_031'), tF3e = cueE('fermaatti_031'), tRit = cueT('ritardando_007');
    const tLog3 = cueT('cresc_aalto_045'), tT27 = cueT('tasanne_027'), tT28 = cueT('tasanne_028');
    const tTrem = cueT('tremolo_ehdokas_010');
    const iskut = (S.ev.iskut || []).slice().sort((a, b) => a - b);
    const aksL = (S.ev.aksentit || []).filter((x) => x.selva);
    const aks = aksL.map((x) => x.t);
    const eka = (lista, a) => lista.find((x) => x >= a);
    // askeleet: sisällä kolme iskua ovelta kiukaalle, ulkona kaikki sitä ennen (jatkuva kävely oven läpi)
    const iskuI = iskut.filter((x) => x > tIn + 0.9 && x <= tF1 - 6.8);
    const iskuU = iskut.filter((x) => x > t0 - 1.6 && x <= iskuI[0]);
    const tArr = iskuI[iskuI.length - 1];
    const vaihe = (lista, t) => {          // askelvaihe: kokonaisluku kontaktilla, välissä 0.45 lineaarinen + 0.55 smoothstep (nopeus ei putoa nollaan)
      if (t <= lista[0]) return 0; if (t >= lista[lista.length - 1]) return lista.length - 1;
      let i = 0; while (lista[i + 1] <= t) i++;
      const u = (t - lista[i]) / (lista[i + 1] - lista[i]);
      return i + 0.45 * u + 0.55 * smooth(0, 1, u);
    };
    const Nu = (t) => vaihe(iskuU, t), Ni = (t) => vaihe(iskuI, t);
    const xu1 = OVI.x + 1.5 * HE, xu0 = xu1 - STEP_U * (iskuU.length - 1);   // ulkona: x iskuU[0]:ssa = xu0
    const xi0 = XH - STEP_I * (iskuI.length - 1);
    // TEON VAIHEET: iskut (tahti) tArr:sta fermaatti_029:n alkuun rajaavat vaiheet; jokainen vaihe on yksi isku tai enemmän (>= 0.6 s)
    const bt = iskut.filter((x) => x >= tArr - 0.01 && x <= tF1 + 0.01), Bn = (i) => bt[Math.min(i, bt.length - 1)];
    const tLay = Bn(2), tKnee = Bn(3), tOpenEnd = Bn(4), tLog1 = Bn(5), tLog2 = Bn(6), tTuohi = Bn(7), tBox = Bn(8), tStick = Bn(9);
    const tPalm = eka(aks, tLog3 + 1.0), tTutti = (aksL.find((x) => x.soitinlaji === 'tutti-isku' && x.t > tRit) || { t: 515.74 }).t;
    const tClose = eka(aks, 517.5), tHands = eka(aks, 520.0), tScarf = eka(aks, 527.0);
    const tPuhalla = tF3e;
    // LÄHTÖ (lyönti 9): nousu tasanne_028:ssa, luukku raolle (aksentti_B_173 .. isku), käännös, kävely iskuilla, leikkaus ulos iskulla
    const tUp0 = tT28, tUp1 = (Math.floor(eka(iskut, tT28 + 1.3) * 30) + 0.5) / 30,   // suunnan vaihto ruutujen välissä (suljin 1/60 s keskitetty ruutuun): yksikään ruutu ei sekoita ennen- ja jälkeen-tilaa
      tCut = eka(iskut, tT28 + 3.6);
    const tPush0 = cueT('aksentti_B_173'), tPush1 = eka(iskut, tT28 + 1.0);
    const iskuW = iskut.filter((x) => x >= tUp1 - 0.01 && x <= tCut + 0.01), iskuO = iskut.filter((x) => x >= tCut - 0.01 && x <= t1 + 0.01);
    const A = (t) => S.kanava('orkesteri_aanekkyys', t);
    const eteneminen = S.voima((t) => 0.3 + A(t), { massa: 3, kitka: 1.5 });
    const F = (t) => eteneminen.paikka(t);
    const osuus = (a, b, t) => clamp((F(t) - F(a)) / Math.max(F(b) - F(a), 1e-6), 0, 1);
    const kay = (t) => S.kanava('kayratorvet', t);
    const ta = t0 - 3, tb = t1 + 5;
    const horn = (t) => clamp((kay(t) - 0.3) / 0.45, 0, 1);
    const fraasit = (S.ev.laulu_fraasit || []).filter((f) => f.alku > tRit);
    const fraasiOn = (t) => (fraasit.some((f) => t >= f.alku && t <= f.loppu) ? 1 : 0);
    const kaikkiFer = [[tF1, tF1e], [tF2, tF2e], [tF3, tF3e]];
    const V = {
      t0, t1, tIn, tF1, tF1e, tF2, tF2e, tF3, tF3e, tRit, tT28, tArr, iskuI, iskuU, xu0, xu1, xi0, tLay, tKnee, tOpenEnd, tLog1, tLog2, tTuohi, tBox, tStick, tPalm, tClose, tTutti, tHands, tScarf, tPuhalla, tTa, tT27, tLog3, tUp0, tUp1, tCut, tPush0, tPush1, iskuW, iskuO,
      Nu, Ni, A, F, osuus, kay, kaikkiFer,
      savu: S.voima((t) => 0.25 + A(t), { massa: 2, kitka: 1.5 }),
      vaihe: S.voima((t) => 0.15 + A(t), { massa: 1.5, kitka: 1 }),
      tuuliV: S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 }),
      varinaV: S.voima((t) => S.kanava('rytmi_tiheys', t), { massa: 1, kitka: 2 }),
      puhPh: S.voima((t) => smooth(tPuhalla + 0.5, tPuhalla + 1.0, t) * (1 - smooth(tRit - 0.2, tRit, t)), { massa: 0.6, kitka: 2 }),
      laulu: tasoita((t) => Math.max(horn(t), 0.7 * fraasiOn(t)) * smooth(tRit + 2.0, tRit + 3.0, t), ta, tb, 0.05, 0.25),
      lauluK: tasoita((t) => Math.max(horn(t), 0.7 * fraasiOn(t)) * smooth(tRit + 2.0, tRit + 3.0, t), ta, tb, 0.4, 0.6),   // vartalon nojaus: raskas, ei hyppyä torven tulossa (F = ma)
      laululP: tasoita((t) => Math.max(horn(t), 0.7 * fraasiOn(t)) * smooth(tRit + 2.0, tRit + 3.0, t), ta, tb, 0.2, 0.6),
      tremKerroin: (t) => S.ennakoi([tTrem], t, { ennen: 0.5, jalkeen: 3.5, muoto: 'gauss' }),
    };
    V.varina = tasoita((t) => clamp((S.kanava('rytmi_tiheys', t) - 0.55) / 0.3, 0, 1) + 0.6 * V.tremKerroin(t), ta, tb, 0.3, 0.8);
    // höyry: yksi per tahdin alku, ei fermaatin aikana; voima kayratorvet
    V.puhut = (S.ev.tahdin_alut || []).filter((b) => b >= ta && b <= tb && !kaikkiFer.some(([a, e]) => b >= a - 0.05 && b <= e)).map((b) => ({ t: b, v: clamp(0.5 + 0.5 * clamp(kay(b) / 0.4, 0, 1), 0, 1) }));
    // tulen koko: tuohen liekki (fermaatti_031), hiillos (tikku + puhallus), syttyminen ritardando_007:ssä, kasvu integroidusta äänekkyydestä
    V.hiillos = (t) => 0.1 * smooth(tF2e, tF2e + 1.0, t) + 0.14 * smooth(tF3 + 0.6, tF3 + 1.4, t) + 0.28 * smooth(tPuhalla + 0.3, tPuhalla + 1.1, t);
    V.tuohiLiekki = (t) => 0.3 * smooth(tF3 + 0.8, tF3 + 1.5, t) * (1 - smooth(tRit, tRit + 0.7, t));   // tuohi käpertyy ja palaa pienellä liekillä (fermaatti_031)
    V.tuli = (t) => {
      const ign = smooth(tRit, tRit + 0.7, t), kasvu = osuus(tRit, tT27, t);
      return Math.max(V.hiillos(t) * (1 - ign), ign * (0.4 + 0.6 * kasvu));
    };
    V.tikku = (t) => {                         // 0..1 tikun liekki: syttyy raapaisun hetkellä, palaa fermaatin loppuun, sammuu 0.4 s (kolmas palaa tuohen syttymiseen asti)
      const f = (a, e) => smooth(a - 0.02, a + 0.1, t) * (1 - smooth(e - 0.35, e + 0.05, t));
      return Math.max(f(tF1, tF1e), f(tF2, tF2e), f(tF3, tF3 + 1.15));
    };
    // ---- geometria kädille (pään mittoina; ranne = ote - suunta * 0.323) ----
    const hu = (p) => [(p[0] - XH) / HH, (YF - p[1]) / HH];
    const rn = (p, ang, shape, w = 1) => { const g = hu(p), d = [Math.sin(ang * Math.PI / 180), -Math.cos(ang * Math.PI / 180)]; return [g[0] - d[0] * 0.323, g[1] - d[1] * 0.323, ang, w, shape]; };
    const kf = (keys) => (t) => {            // avainkehykset; väli 50 % lineaarinen + 50 % smoothstep (käsi ei pysähdy joka avaimessa)
      const val = (k) => (typeof k[1] === 'function' ? k[1](t) : k[1]);
      if (t <= keys[0][0]) return val(keys[0]);
      for (let i = 0; i < keys.length - 1; i++) {
        const a = keys[i], b = keys[i + 1];
        if (t < b[0]) { const u = clamp((t - a[0]) / Math.max(b[0] - a[0], 1e-6), 0, 1), e = 0.5 * u + 0.5 * smooth(0, 1, u), va = val(a), vb = val(b); return va.map((v, j) => v + (vb[j] - v) * e); }
      }
      return val(keys[keys.length - 1]);
    };
    // luukku: sarana vasemmassa reunassa (DA0), kahva oikeassa reunassa; kulma th (0 = kiinni)
    const tD0 = tKnee + 0.05, tD1 = tOpenEnd - 0.15, TH_MAX = 100, TH_RAKO = 25, TH_RAKO2 = 9;
    V.th = (t) => { const c = smooth(tClose - 0.9, tClose, t); return (1 - c) * TH_MAX * smooth(tD0, tD1, t) + c * TH_RAKO - (TH_RAKO - TH_RAKO2) * smooth(tPush0, tPush1, t); };   // lähdössä luukku painuu raolle (tPush0 .. tPush1)
    const kahva = (th) => [PW(DA0 + 0.25 * Math.cos(th * Math.PI / 180), -0.25 * Math.sin(th * Math.PI / 180) - 0.015, 0.44)];
    const HANDLE = (t) => rn(kahva(V.th(t))[0], 95 + 0.3 * (V.th(t)), 2);
    // pino lattialla (kuvakoordinaatit) ja halkojen perusasennot: [dx, dy, kulma, siemen] pinon keskipisteestä
    const PILEc = PW(0.30, -0.30, 0);
    const PINO = [[-6, -15, -0.04, 1], [14, -8, -0.08, 2], [3, -36, 0.03, 3], [-14, -28, -0.12, 4], [20, -30, 0.07, 5]];
    V.PILEc = PILEc; V.PINO = PINO;
    // halon kulku pinosta pesään: indeksit 4 (tLog1) ja 3 (tLog2); palauttaa {Pb, Pt, b0, a, z, da} (b0 != null: kulkee kiukaan akselilla)
    const IN = { 4: { a: 0.20, z: 0.36, da: 0.0, b: 0.0 }, 3: { a: 0.34, z: 0.41, da: -0.08, b: 0.02 } };
    const READY = { 4: { a: 0.24, z: 0.47, da: 0.0 }, 3: { a: 0.28, z: 0.47, da: -0.02 } };
    const seg3 = (a, b0, z, da) => ({ Pb: PW(a, b0, z), Pt: PW(a + da, b0 + LL, z), b0, a, z, da });
    const jouduPesaan = { 4: [tOpenEnd, tLog1], 3: [tLog1, tLog2] };
    V.halko = (k, t) => {                      // k = pinon indeksi; t -> segmentti tai null (ei näy)
      const ps = PINO[k], pc = [PILEc[0] + ps[0], PILEc[1] + ps[1]], dxy = LLpx / 2;
      const pileSeg = (c, ang) => ({ Pb: [c[0] - Math.cos(ang) * dxy, c[1] - Math.sin(ang) * dxy], Pt: [c[0] + Math.cos(ang) * dxy, c[1] + Math.sin(ang) * dxy], b0: null });
      const [ta0, tb0] = jouduPesaan[k] || [1e9, 1e9];
      if (t < ta0 + 0.25) return pileSeg(pc, ps[2]);
      const rd = READY[k], inn = IN[k], sRd = seg3(rd.a, -0.40, rd.z, rd.da);
      const tl = ta0 + 0.6;
      if (t < tl) {                            // nosto pinosta valmiiseen asentoon
        const u = smooth(ta0 + 0.25, tl, t), p0 = pileSeg(pc, ps[2]);
        return { Pb: [lerp(p0.Pb[0], sRd.Pb[0], u), lerp(p0.Pb[1], sRd.Pb[1], u)], Pt: [lerp(p0.Pt[0], sRd.Pt[0], u), lerp(p0.Pt[1], sRd.Pt[1], u)], b0: null };
      }
      const u = smooth(tl, tb0, t), b0 = lerp(-0.40, inn.b, u);
      return seg3(lerp(rd.a, inn.a, u), b0, lerp(rd.z, inn.z, u), lerp(rd.da, inn.da, u));
    };
    // tuohirulla: pinon päällä; tTuohi:ssa pesässä (lähellä aukkoa)
    V.tuohi = (t) => {
      const u1 = smooth(tLog2 + 0.2, tLog2 + 0.5, t), u2 = smooth(tLog2 + 0.5, tTuohi, t);
      const p0 = [PILEc[0] + 4, PILEc[1] - 52], pr = PW(0.28, -0.36, 0.5), pn = PW(0.27, 0.05, 0.47);
      const c = u2 > 0 ? [lerp(pr[0], pn[0], u2), lerp(pr[1], pn[1], u2)] : [lerp(p0[0], pr[0], u1), lerp(p0[1], pr[1], u1)];
      return { c, sisalla: t >= tTuohi - 0.01 };
    };
    // käsien raidat (ranne pään mittoina kehon origosta, kämmenen kulma, IK-paino, kämmenen muoto)
    const CE = [0.8, 4.2, 95, 1, 2], CT = [1.15, 4.5, 80, 1, 2], CEk = [1.0, 3.15, 95, 1, 2], CTk = [1.3, 3.4, 80, 1, 2];
    const LAYE = rn([PILEc[0] - 20, PILEc[1] - 38], 75, 2), LAYT = rn([PILEc[0] + 20, PILEc[1] - 40], 65, 2);
    const RESTE = [0.7, 1.9, 40, 1, 0], RESTT = [0.95, 2.0, 40, 1, 0];
    const BOXP = [XH + 0.95 * HH, 770];          // laatikko etukädessä rinnan edessä
    const dS = [Math.cos(-0.12), Math.sin(-0.12)], LS = 0.34 * HH;               // tikun suunta ja pituus (ylimitoitettu luettavuuden vuoksi)
    const sGrip = (tip) => [tip[0] - dS[0] * LS, tip[1] - dS[1] * LS];
    V.LS = LS; V.dS = dS; V.BOXP = BOXP;
    const STRIKE_BACK = [BOXP[0] - 22, BOXP[1] + 6], STRIKE_HIT = [BOXP[0] + 14, BOXP[1] - 2];
    const KE = (pt, ang = 80, sh = 2) => rn(pt, ang, sh);
    const holeE = rn(sGrip(HOLEP), 80, 2);
    const P_PALM_E = [XH + 0.4 * HH, 760], P_PALM_T = [XH + 0.65 * HH, 735];
    const palmE = rn(P_PALM_E, 128, 4), palmT = rn(P_PALM_T, 122, 4);
    const P_MOUTH = [XH - 0.55 * HH, 668];
    const cupE = rn([P_MOUTH[0] + 8, P_MOUTH[1] + 14], 150, 3), cupT = rn([P_MOUTH[0] + 22, P_MOUTH[1] + 6], 145, 3);
    const FLOORE = rn([XH + 1.15 * HH, 893], 92, 5), FLOORT = rn([XH + 1.5 * HH, 896], 92, 5);
    const SCARFE = [0.5, 3.25, 130, 1, 2];
    const POCKET = [0.5, 2.7, 100, 1, 2], BOXHOLD = rn(BOXP, 100, 2);
    const cupP = (te) => rn([HOLEP[0] - 10, HOLEP[1] + 12], 105, 3);
    V.BOXFL = [PILEc[0] + 62, PILEc[1] + 6]; V.BOXPL = [PILEc[0] - 22, PILEc[1] - 51]; V.tPick = tLog2 + 0.65;
    const kEalku = [
      [t0 - 6, CE], [tArr + 0.1, CE], [tLay, LAYE], [tLay + 0.25, LAYE],
      [tKnee, HANDLE], [tD1, HANDLE],
      [tOpenEnd + 0.25, rn([PILEc[0] + PINO[4][0] - 10, PILEc[1] + PINO[4][1] - 16], 80, 2)],
      [tOpenEnd + 0.6, (t) => { const s = V.halko(4, t); return rn([s.Pb[0] - 8, s.Pb[1] - 4], 85, 2); }],
      [tLog1, (t) => { const s = V.halko(4, t); return rn([s.Pb[0] - 9, s.Pb[1] - 3], 85, 2); }],
      [tLog1 + 0.2, (t) => { const s = V.halko(4, tLog1); return rn([s.Pb[0] - 10, s.Pb[1] - 3], 85, 2); }],
      [tLog1 + 0.55, rn([PILEc[0] + PINO[3][0] - 10, PILEc[1] + PINO[3][1] - 16], 80, 2)],
      [tLog1 + 0.9, (t) => { const s = V.halko(3, t); return rn([s.Pb[0] - 8, s.Pb[1] - 4], 85, 2); }],
      [tLog2, (t) => { const s = V.halko(3, t); return rn([s.Pb[0] - 9, s.Pb[1] - 3], 85, 2); }],
      [tLog2 + 0.4, rn([V.BOXPL[0] - 6, V.BOXPL[1] - 6], 80, 2)], [V.tPick, rn([V.BOXPL[0] - 6, V.BOXPL[1] - 6], 80, 2)],
      [tBox, KE([BOXP[0] - 6, BOXP[1] + 6], 90, 2)],
      [tStick, KE([BOXP[0] - 10, BOXP[1] - 6], 85, 2)],
      [tF1 - 0.4, KE(STRIKE_BACK, 80, 2)], [tF1, KE(STRIKE_HIT, 80, 2)],
      [tF1 + 0.6, holeE], [tF1e - 0.2, holeE],
      [tF1e + 0.1, KE([BOXP[0] - 6, BOXP[1] + 6], 90, 2)], [tF2 - 0.3, KE(STRIKE_BACK, 80, 2)], [tF2, KE(STRIKE_HIT, 80, 2)],
      [tF2 + 0.6, holeE], [tF2e - 0.2, holeE],
      [tF2e + 0.1, KE([BOXP[0] - 6, BOXP[1] + 6], 90, 2)], [tF3 - 0.3, KE(STRIKE_BACK, 80, 2)], [tF3, KE(STRIKE_HIT, 80, 2)],
      [tF3 + 0.6, holeE], [tF3 + 1.15, holeE],
      [tF3e + 0.5, FLOORE], [tRit + 0.5, FLOORE], [tRit + 1.8, RESTE],
      [tPalm - 0.1, palmE], [tClose - 1.4, palmE], [tClose - 0.9, HANDLE], [tClose, HANDLE], [tClose + 0.8, palmE],
      [tHands - 0.1, palmE], [tHands + 0.8, cupE], [tT27 - 0.3, cupE], [tT27 + 0.9, palmE],
      [tScarf - 0.6, palmE], [tScarf + 0.2, SCARFE], [tScarf + 1.0, SCARFE], [tScarf + 1.8, palmE],
    ];
    const kEvanha = kf([...kEalku, [tT28 + 10, palmE]]);          // ennen lähtöä (hahmoI0)
    // lähdössä: lähikäsi polvelle nousun tueksi (kneeG), pois ennen käännöstä
    V.kE = kf([...kEalku, [tT28, palmE], [tT28 + 0.9, (t) => V.kneeG(t)], [tUp1 - 0.7, (t) => V.kneeG(t)], [tUp1 - 0.2, (t) => V.kneeOff(t)], [tUp1 + 5, (t) => V.kneeOff(t)]]);
    const kTalku = [
      [t0 - 6, CT], [tArr + 0.1, CT], [tLay, LAYT], [tLay + 0.35, LAYT],
      [tLay + 0.9, RESTT], [tLog1 + 0.05, RESTT],
      [tLog1 + 0.45, rn([PILEc[0] + 4, PILEc[1] - 58], 70, 2)],
      [tLog2 + 0.1, rn([PILEc[0] + 4, PILEc[1] - 58], 70, 2)],
      [tLog2 + 0.5, (t) => { const c = V.tuohi(t).c; return rn([c[0] - 14, c[1] + 6], 80, 2); }],
      [tTuohi, (t) => { const c = V.tuohi(t).c; return rn([c[0] - 14, c[1] + 6], 80, 2); }],
      [tTuohi + 0.25, RESTT],
      [tBox, BOXHOLD],
      [tF1 - 0.3, BOXHOLD], [tF1 + 0.5, cupP], [tF1e - 0.2, cupP], [tF1e + 0.5, BOXHOLD],
      [tF2 - 0.3, BOXHOLD], [tF2 + 0.5, cupP], [tF2e - 0.2, cupP], [tF2e + 0.4, BOXHOLD],
      [tF3 - 0.3, BOXHOLD], [tF3 + 0.5, cupP], [tF3e - 0.35, cupP], [tF3e + 0.5, FLOORT], [tRit + 0.5, FLOORT], [tRit + 1.9, RESTT],
      [tPalm - 0.1, palmT], [tClose - 1.4, palmT], [tClose - 0.9, RESTT], [tClose + 0.8, RESTT], [tClose + 1.6, palmT],
      [tHands - 0.1, palmT], [tHands + 0.8, cupT], [tT27 - 0.3, cupT], [tT27 + 0.9, palmT],
    ];
    const kTvanha = kf([...kTalku, [tT28 + 10, palmT]]);
    // lähdössä: kaukokäsi luukun kahvalle (aksentti_B_173), painaa luukun raolle (tPush1), irtoaa
    V.kT = kf([...kTalku, [tT28, palmT], [tPush0, (t) => V.handleT(t)], [tPush1, (t) => V.handleT(t)], [tPush1 + 0.5, (t) => V.handleOff(t)], [tUp1 + 5, (t) => V.handleOff(t)]]);
    // kämmenten hankaus (lämmitellessä): vaihe rytmi_tiheydestä, amplitudi vain kun kädet ovat tulen edessä
    const ikk = (a, b, t) => smooth(a, a + 0.6, t) * (1 - smooth(b - 0.5, b, t));
    V.hankaus = (t) => ikk(tPalm + 0.9, tClose - 1.4, t) + ikk(tClose + 1.6, tHands - 0.3, t) + ikk(tT27 + 1.5, tScarf - 0.7, t) + smooth(tScarf + 2.4, tScarf + 3.0, t);
    // vartalo: eteen nojaus (0..1), kantapäille (0..1), kumartuminen puhaltamaan (0..1)
    const tPick = V.tPick;
    V.lean = seq1([
      [t0 - 6, 0.12], [tArr, 0.12], [tLay - 0.2, 0.85], [tLay + 0.4, 0.8], [tKnee, 0.5], [tOpenEnd, 0.55], [tLog1, 0.55], [tLog2, 0.55], [tLog2 + 0.4, 0.85], [tPick, 0.85], [tBox - 0.1, 0.45], [tBox, 0.35],
      [tF1 - 0.3, 0.3], [tF1 + 0.6, 0.5], [tF1e, 0.5], [tF2 - 0.3, 0.3], [tF2 + 0.6, 0.5], [tF2e, 0.5], [tF3 - 0.3, 0.3], [tF3 + 0.6, 0.5], [tF3e - 0.2, 0.5],
      [tF3e + 0.9, 0.85], [tRit - 0.1, 0.9], [tRit + 0.6, -0.15], [tRit + 1.7, 0.0], [tPalm, 0.08], [tClose - 1.0, 0.1], [tClose - 0.3, 0.45], [tClose + 0.6, 0.1], [tHands, 0.1], [tScarf, 0.0], [tT28 + 10, 0.06],
    ]);
    V.wH = seq1([[t0 - 6, 0], [tArr + 0.3, 0], [tLay, 0.45], [tKnee, 0.8], [tRit + 0.3, 0.8], [tRit + 1.8, 1.0], [tT28 + 10, 1.0]]);
    V.wB = seq1([[t0 - 6, 0], [tF3e, 0], [tF3e + 0.9, 0.22], [tRit - 0.1, 0.22], [tRit + 0.6, 0], [tT28 + 10, 0]]);
    V.startle = (t) => smooth(tRit - 0.05, tRit + 0.3, t) * (1 - smooth(tRit + 0.6, tRit + 1.8, t));    // hätkähtää taaksepäin kun tuli syttyy (ritardando_007)
    V.jann = (t) => smooth(tIn + 2, tIn + 4, t) * (1 - smooth(tRit + 1.0, tRit + 3.5, t)) - 0.3 * smooth(tPalm + 1.5, tPalm + 3.5, t);   // hartioiden jännitys -> laskevat
    // ilmeet (avain: aika, ilme); siirtymät vähintään 0.8 s
    const I = {
      vasy: sekoitaIlme('uupumus', 'suru', 0.35), kesk: ILMEET.paatos, turh: sekoitaIlme('uhma', 'raivo', 0.22),
      suru: sekoitaIlme('suru', 'tyhja', 0.4), puh: { ...ILMEET.lepo, luomiAukko: 0.4, kulmaSisa: 0.45, suuAukko: 0.3, suuLeveys: -0.75, suuKaari: 0.0, nyokkays: 0.3 },
      ihm: ILMEET.ihmetys, lampo: { ...ILMEET.lepo, luomiAukko: 0.42, kulmaSisa: 0.3, suuKaari: 0.32, katseY: 0.05, nyokkays: 0.1 },
    };
    const ik = [[t0 - 6, I.vasy], [tIn + 0.5, I.kesk], [tF1e, I.kesk], [tF1e + 0.9, I.turh], [tF2 + 0.3, I.kesk], [tF2e + 0.1, I.kesk], [tF2e + 1.0, I.turh],
      [tF3 + 0.9, I.suru], [tPuhalla + 0.1, I.suru], [tPuhalla + 0.9, I.puh], [tRit - 0.6, I.puh], [tRit + 0.3, I.ihm], [tRit + 1.1, I.ihm], [tRit + 2.0, I.lampo], [tT28 + 10, I.lampo]];
    V.ilme = (t) => {
      if (t <= ik[0][0]) return ik[0][1];
      for (let i = 0; i < ik.length - 1; i++) if (t < ik[i + 1][0]) return sekoitaIlme(ik[i][1], ik[i + 1][1], smooth(ik[i][0], ik[i + 1][0], t));
      return ik[ik.length - 1][1];
    };
    V.ovi = (t) => smooth(tIn + 0.08, tIn + 1.0, t);                    // oven aukeaminen
    V.tikkuUlos = [tF1e, tF2e];
    // tulitikkurasia ja tikut: rasia on halkopinon päällä (kulkee kantamuksen mukana), käsi nostaa sen (tPick), tikku nousee rasiasta käteen (a, d), palanut tikku pudotetaan pesään (rel) ja jää makaamaan
    V.stk = [{ a: tBox + 0.1, d: 0.5, rel: tF1e - 0.2, tf: tF1, dx: 5, dy: 28, ang: 0.5 }, { a: tF1e + 0.15, d: 0.28, rel: tF2e - 0.2, tf: tF2, dx: 16, dy: 26, ang: -0.35 }, { a: tF2e + 0.1, d: 0.28, rel: tF3 + 1.15, tf: tF3, dx: 8, dy: 18, ang: 0.2 }];
    // siirtymät ovessa ilman kaksoiskuvaa: sisään kamera ajaa pimeään oviaukkoon, musta täyttää kuvan ja sisäkuva nousee pimeästä (silmä tottuu);
    // ulos sisäkuva sulaa oviaukon lämpimään valoon, jonka läpi ulkokuva (ajettuna oviaukkoon) avautuu. Ei ristihäivytystä kahden kuvan välillä.
    const poisKaikki = (t) => 1 - smooth(tCut - 0.002, tCut, t);                // leikkaus ulos iskulla (ei pyyhkäisyä)
    V.sisaA = (t) => smooth(tIn + 1.6, tIn + 3.0, t) * poisKaikki(t);        // sisäkuva nousee mustasta (cresc_aalto_042 + 1.6..3.0)
    V.musta = (t) => smooth(tIn + 0.5, tIn + 1.2, t) * poisKaikki(t);        // pimeä oviaukko täyttää kuvan (cresc_aalto_042 + 0.5..1.2)
    // kamera sisällä: laaja -> työnäkymä -> KASVOJEN LÄHIKUVA (puhallus fermaatti_031:n lopusta ritardando_007:ään, pää >= 35 % kuvan korkeudesta) -> takaisin -> ulos tasanne_028
    const ZK = [[tArr - 0.6, 1.0], [tKnee, 1.75], [tF3e + 0.1, 1.9], [tRit - 0.1, 5.3], [tRit + 2.6, 5.3], [tRit + 4.8, 1.8], [tT27, 1.55]];
    const lnz = (z) => Math.log(z);
    const zBase = (t) => {
      if (t <= ZK[0][0]) return ZK[0][1];
      for (let i = 0; i < ZK.length - 1; i++) if (t < ZK[i + 1][0]) { const u = osuus(ZK[i][0], ZK[i + 1][0], t); return Math.exp(lerp(lnz(ZK[i][1]), lnz(ZK[i + 1][1]), u)); }
      return ZK[ZK.length - 1][1];
    };
    V.zI = (t) => { let z = zBase(t); if (t > tT28) z = Math.exp(lerp(Math.log(z), Math.log(1.05), V.eK(t))); return z; };   // lähdössä kamera vetäytyy näyttämään oven ja kiukaan (tasanne_028 .. tCut)
    V.faceW = (t) => clamp((lnz(zBase(t)) - lnz(1.9)) / (lnz(5.3) - lnz(1.9)), 0, 1);
    V.paa = (t) => { const T = V.hahmoI(t), kk = kehoK(T.h, 1, T.pose); return [T.x + kk.suuKuva[0], T.y + kk.suuKuva[1]]; };
    V.cI = (t) => {
      const e = Math.pow(osuus(tArr - 0.6, tKnee, t), 0.5);
      let x = lerp(960, 1150, e), y = lerp(540, 745, e);
      const w = V.faceW(t);
      if (w > 0.001) { const p = V.paa(t); x = lerp(x, p[0] + 0.25 * HH, w); y = lerp(y, p[1] - 0.35 * HH, w); }
      if (t > tT28) { const k = V.eK(t); x = lerp(x, 700, k); y = lerp(y, 690, k); }                  // seuraa häntä ovelle päin
      return [x, y];
    };
    // välimuisti: suun paikka (px) ajanhetkellä, tarvitaan höyryn syntypaikkaan (puhdas aikafunktio, välimuisti vain nopeuttaa)
    const cache = new Map();
    V.suu = (t) => {
      const q = Math.round(t * 30);
      if (cache.has(q)) return cache.get(q);
      const tt = q / 30, sis = tt > tIn + 1.3 && tt < tCut, T = V.hahmo(tt), sg = T.suunta ?? 1, kk = kehoK(T.h, sg, T.pose), r = { x: T.x + kk.suuKuva[0], y: T.y + kk.suuKuva[1], sis, h: T.h / 7.5, d: sg };
      cache.set(q, r); return r;
    };
    // hahmon tila: ulko (kävely haloilla), sisä (kävely, lasku, työ)
    const ilmeNyt = (t) => {
      const il = { ...V.ilme(t) };
      const l = V.laulu(t);
      il.suuAukko = (il.suuAukko || 0) + 0.8 * l * (0.75 + 0.25 * clamp((S.kanava('melodia_f0', t) - 55) / 6, 0, 1));
      il.luomiAukko = (il.luomiAukko ?? 0.5) + 0.0;
      il.katseY = (il.katseY || 0) - 0.35 * V.laululP(t);
      return il;
    };
    V.hahmoU = (t) => {                    // ulko
      const N = Nu(t), x = xu0 + STEP_U * N;
      const kav = kavely(0.5 * N);
      const ovi = smooth(tIn - 0.5, tIn + 0.15, t) * (1 - smooth(tIn + 0.4, tIn + 1.2, t));   // olkapään työntö oveen
      const pose = { ...kav, kaanto: 0.62, talvi: TALVI, s1: kav.s1 + 9 + 6 * ovi, s2: kav.s2 + 8 + 4 * ovi, kaula: kav.kaula + 5, paa: kav.paa + 7,
        ikE: [CE[0], CE[1], CE[2], 1], ikT: [CT[0], CT[1], CT[2], 1], kE: 2, kT: 2, ilme: ilmeNyt(t) };
      return { x, y: YG, h: HU, pose };
    };
    V.hahmoI0 = (t) => {                   // sisä (ennen lähtöä)
      const N = Ni(t), x = xi0 + STEP_I * N;
      const kn = 0.5 * smooth(tArr + 0.04, tLay, t) + 0.5 * smooth(tLay + 0.05, tKnee, t);
      const walk = { ...kavely(0.5 * N), kaanto: 0.62, talvi: TALVI };
      const kneel = { ...ASENNOT.polvillaan, kaanto: 0.62, talvi: TALVI, istuinLaji: 'ei' };
      const heel = { ...ASENNOT.kantapailla, kaanto: 0.62, talvi: TALVI, istuinLaji: 'ei' }, bend = { ...ASENNOT.kumartuu, kaanto: 0.62, talvi: TALVI, istuinLaji: 'ei' };
      let b = sekoitaAsento(kneel, heel, V.wH(t)); b = sekoitaAsento(walk, b, kn); b = sekoitaAsento(b, bend, V.wB(t));
      const l = V.lean(t), lu = V.lauluK(t), lp = V.laululP(t), st = V.startle(t);
      const ke = kEvanha(t), kt = kTvanha(t), hk = V.hankaus(t) * (1 - smooth(tT28 - 0.5, tT28, t));
      const ph = 16 * V.varinaV.paikka(t);
      const hx = 0.1 * hk * Math.sin(ph), hy = 0.04 * hk * Math.cos(ph);
      const pose = { ...b, talvi: TALVI, olat: (b.olat || 0) + 0.25 * V.jann(t), s1: b.s1 + 28 * l * kn + 30 * lu - 18 * st, s2: b.s2 + 44 * l * kn + 42 * lu - 24 * st, kaula: b.kaula + 14 * l * kn + 20 * lu - 8 * lp - 10 * st, paa: b.paa + 6 * l * kn + 12 * lu - 16 * lp - 14 * st,
        lx: b.lx - 0.45 * l * kn - 0.35 * lu * 0 - 0.4 * st,
        ikE: [ke[0] + hx, ke[1] + hy, ke[2], ke[3]], ikT: [kt[0] - hx, kt[1] - hy, kt[2], kt[3]], kE: ke[4], kT: kt[4], ilme: ilmeNyt(t) };
      return { x: N < iskuI.length - 1 ? x : XH, y: YF, h: HI, pose: V.kadet(pose, t) };
    };
    // ---- LÄHTÖ (työlista 1, lyönti 9): nousee polvelta käsi polvella, sulkee luukun raolle, kääntyy vaiheittain, kävelee ovelle; leikkaus ulos iskulla ----
    const stand0 = { ...kavely(0.25), vE: [0, 10, 0], vT: [0, 10, 0], jE: [0.14, 0.28, 0], jT: [-0.14, 0.28, 0], lx: 0, ly: 4.05, lk: 0, s1: 0, s2: 0, olat: 0, olkaEteen: 0.03, kaanto: 0.62, talvi: TALVI };   // nousun loppu: suora, peilisymmetrinen seisoma (suunnan vaihto ei näy), jalat yhdessä (ei jalkaa halkopinon päällä)
    let sitC = null;
    const sitPose = () => (sitC = sitC || V.hahmoI0(tUp0).pose);    // asento tasanne_028:n alussa (vakio)
    const LIN = 0.35;                                                   // lähtökävelyssä enemmän tasaista vauhtia (vähemmän kiihtyvyyttä kuin 0,45)
    const vaiheL = (lista, t) => {
      if (t <= lista[0]) return 0; if (t >= lista[lista.length - 1]) return lista.length - 1;
      let i = 0; while (lista[i + 1] <= t) i++;
      const u = (t - lista[i]) / (lista[i + 1] - lista[i]);
      return i + LIN * u + (1 - LIN) * smooth(0, 1, u);
    };
    const Nw = (t) => { const n = vaiheL(iskuW, t); return n < 1 ? 0.5 + 0.5 * n : n; };    // ensimmäinen väli: ohitusvaiheesta (0,5) kontaktiin (1)
    V.eK = (t) => smooth(0, 1, osuus(tT28, tCut, t));                 // sisäkameran eteneminen (orkesterin voima)
    V.runko = (t) => {                      // vartalo ilman käsien IK:ta ja ilmettä
      const f = clamp((t - tUp0) / (tUp1 - tUp0), 0, 1), sit = sitPose(), st = stand0;
      const tTurn = tUp0 + 0.9;
      let suunta = 1, kaanto = 0.62, p;
      if (t < tUp1) {
        kaanto = lerp(0.62, 0, smooth(tTurn, tUp1, t));                // kiertyy etuasentoon nousun lopussa (kaanto 0), suunta vaihtuu siinä
        const g = smooth(0.35, 0.95, f), ez = smooth(0.15, 0.75, f), ex = smooth(0.36, 0.62, f);
        const a = 0.6 * smooth(0, 0.3, f) * (1 - smooth(0.4, 0.8, f));   // eteenkallistus (paino polvelle)
        p = sekoitaAsento(sit, st, g); p.istuinLaji = 'ei';
        p.lx = lerp(sit.lx, st.lx, smooth(0.3, 0.8, f)) + 0.45 * a; p.ly = lerp(sit.ly, st.ly, ez);
        p.s1 = lerp(sit.s1, st.s1, g) + 30 * a; p.s2 = lerp(sit.s2, st.s2, g) + 40 * a; p.kaula = lerp(sit.kaula, st.kaula, g) + 18 * a;
        const lift = 0.12 * Math.sin(Math.PI * ex);
        p.jE = sit.jE.map((v, i) => lerp(v, st.jE[i], ex) + (i === 1 ? lift : 0)); p.jT = sit.jT.map((v, i) => lerp(v, st.jT[i], ex) + (i === 1 ? lift * 0.8 : 0));
      } else {
        suunta = -1; kaanto = lerp(0, 0.62, smooth(tUp1, tUp1 + 0.75, t));
        p = sekoitaAsento(stand0, { ...kavely(0.5 * Nw(t)), talvi: TALVI }, smooth(tUp1, tUp1 + 0.4, t));   // seisomasta kävelyyn
      }
      p.kaanto = kaanto; p.talvi = TALVI;
      return { p, suunta, x: t < tUp1 ? XH - 1.8 * HH * smooth(0.4, 1, f) : XH - 1.8 * HH - STEP_I * (Nw(t) - 0.5) };   // askel taaksepäin nousun lopussa (halkopino on edessä)
    };
    let apuT = NaN, apuK = null;
    const apu = (t) => (t === apuT ? apuK : (apuT = t, apuK = kehoK(HI, 1, { ...V.runko(t).p, ikE: [0, 0, 0, 0], ikT: [0, 0, 0, 0] })));   // luuranko ilman käsien IK:ta (polvi, olkapäät); välimuisti vain nopeuttaa
    const REACH = 1.9, KNEE0 = 0.8 * REACH;
    const pehmeaRaja = (S, W) => { const d = [W[0] - S[0], W[1] - S[1]], L = Math.hypot(d[0], d[1]); if (L <= KNEE0) return W; const L2 = KNEE0 + (REACH - KNEE0) * Math.tanh((L - KNEE0) / (REACH - KNEE0)); return [S[0] + d[0] * L2 / L, S[1] + d[1] * L2 / L]; };   // käsi ei ojennu suoraksi (IK:n neliöjuuriherkkyys)
    const rnH = (g, ang, w, sh, S) => { const W = pehmeaRaja(S, [g[0] - Math.sin(ang * Math.PI / 180) * 0.323, g[1] + Math.cos(ang * Math.PI / 180) * 0.323]); return [W[0], W[1], ang, w, sh]; };
    V.kneeG = (t) => { const k = apu(t); return rnH([k.KE[0] - 0.05, k.KE[1] + 0.2], 60, 1, 5, k.SE); };       // käsi polven päällä, sormet eteen-alas
    V.kneeOff = (t) => { const k = apu(t); return rnH([k.KE[0] - 0.05, k.KE[1] + 0.2], 60, 0, 0.3, k.SE); };
    V.handleT = (t) => { const k = apu(t), h = HANDLE(t), W = pehmeaRaja(k.ST, [h[0], h[1]]); return [W[0], W[1], h[2], h[3], h[4]]; };
    V.handleOff = (t) => { const h = V.handleT(t); return [h[0], h[1], h[2], 0, 0.3]; };
    // KÄSIASENNOT (ei rukousta: ei litteitä kämmeniä yhdessä): lämmittely tulen ääressä = TOIMINNOT.kammenet, käsiin puhallus = TOIMINNOT.kadetSuulle (kupit).
    // Raidat (palmE/palmT, cupE/cupT) jäävät pohjalle luukun kahvan ja huivin otteen ajaksi; cue-ajat ennallaan, sekoitus sekoitaAsento:lla.
    V.kadet = (pose, t) => {
      const eiIK = { ...pose, ikE: [0, 0, 0, 0], ikT: [0, 0, 0, 0] };
      const wCup = smooth(tHands - 0.2, tHands + 0.6, t) * (1 - smooth(tT27 - 1.2, tT27 - 0.8, t));
      const wKahva = smooth(tClose - 1.7, tClose - 1.2, t) * (1 - smooth(tClose + 0.7, tClose + 1.2, t));
      const wHuivi = smooth(tScarf - 1.0, tScarf - 0.5, t) * (1 - smooth(tScarf + 1.8, tScarf + 2.3, t));
      const wKam = smooth(tPalm - 0.3, tPalm + 0.2, t) * (1 - smooth(tT28 + 0.1, tT28 + 0.7, t)) * (1 - wKahva) * (1 - wHuivi) * (1 - wCup);
      let o = pose;
      if (wKam > 0.001) o = sekoitaAsento(o, TOIMINNOT.kammenet(1, { pohja: eiIK }), wKam);
      if (wCup > 0.001) o = sekoitaAsento(o, TOIMINNOT.kadetSuulle(1, { puhallus: true, lammitys: true, pohja: eiIK }), wCup);
      return o === pose ? pose : { ...o, ilme: pose.ilme };
    };
    V.hahmoI = (t) => {
      if (t <= tT28) return V.hahmoI0(t);
      const R = V.runko(t), p = R.p;
      let pose = p;
      if (t < tUp1) { const ke = V.kE(t), kt = V.kT(t); pose = { ...p, ikE: [ke[0], ke[1], ke[2], ke[3]], ikT: [kt[0], kt[1], kt[2], kt[3]], kE: ke[4], kT: kt[4] }; }
      return { x: R.x, y: YF, h: HI, suunta: R.suunta, pose: V.kadet({ ...pose, ilme: ilmeNyt(t) }, t) };
    };
    // ulkona leikkauksen jälkeen: astuu ovesta ja kävelee oikealle (kotiin päin), askel per isku
    // viimeisen kontaktin (askel-isku) jälkeen sama vauhti jatkuu tasanne_ff_004:ään asti (ei pysähdystä eikä kiihtyvyyspiikkiä)
    const Lm = iskuO.filter((x) => x < t1 - 0.3), lastO = Lm[Lm.length - 1], vL = LIN / (lastO - Lm[Lm.length - 2]);
    const NO = (t) => { const n = t < lastO ? vaiheL(Lm, t) : Lm.length - 1 + vL * (t - lastO); return n < 1 ? 0.5 + 0.5 * n : n; }, xO0 = OVI.x + 0.35 * OVI.w;
    V.xO0 = xO0; V.NO = NO; V.iskuO = Lm;
    V.heroO = (t) => {
      const N = NO(t), x = xO0 + STEP_U * (N - 0.5), kav = kavely(0.5 * N);   // alku ohitusvaiheesta (kuten sisällä)
      const pose = { ...kav, kaanto: 0.62, talvi: TALVI, s1: kav.s1 + 4, s2: kav.s2 + 5, kaula: kav.kaula + 3, paa: kav.paa + 4, ilme: ilmeNyt(t) };
      return { x, y: YG, h: HU, pose };
    };
    V.hahmo = (t) => (t >= tCut ? V.heroO(t) : t > tIn + 1.3 ? V.hahmoI(t) : V.hahmoU(t));
    return V;
  },

  kamera(t, S, V) {
    // ulko: seuraa häntä ovelle; cresc_aalto_042: ajo pimeään oviaukkoon (musta täyttää kuvan); tasanne_028: oviaukon lämpimästä valosta vetäytyy ulos laajaksi
    const ZD = 24, dX = OVI.x + OVI.w * 0.5;
    const e0 = V.osuus(V.t0, V.tIn, t);
    let zoom = lerp(1.0, 1.12, e0), x = lerp(720, 900, e0), y = 560;
    if (t > V.tIn) { const k = smooth(0, 1, V.osuus(V.tIn, V.tIn + 1.5, t)); zoom = Math.exp(lerp(Math.log(1.12), Math.log(ZD), k)); x = lerp(900, dX, k); y = lerp(560, 680, k); }
    if (t >= V.tCut) {                                  // leikkaus ulos iskulla (tCut): kamera ovella, hän astuu ulos; vetäytyy laajaksi tasanne_ff_004:ään (orkesterin voima)
      const e3 = smooth(0, 1, V.osuus(V.tCut, V.t1, t));
      zoom = Math.exp(lerp(Math.log(2.2), Math.log(1.0), e3)); x = lerp(1110, 1400, e3); y = lerp(690, 520, e3);
    }
    return { x, y, zoom, kehys: 0 };
  },

  piirra(K, t, S, V) {
    const A = V.A(t), amp = clamp((S.pehmea('orkesteri_aanekkyys', 0.6, 2.5)(t) - 0.4) / 0.4, 0, 1);
    const tuuliK = (viive) => clamp(0.15 + 1.1 * V.tuuliV.paikka(t - viive), -1, 1);
    const ph = V.vaihe.paikka(t);
    const tuli = V.tuli(t), ovi = V.ovi(t);
    const savuMaara = 0.75 * smooth(V.tRit, V.tRit + 4, t), lamp = smooth(V.tRit + 2, V.tRit + 6, t);
    const ulkoHeroNakyy = t < V.tIn + 1.3;

    // ulkokuva: joulukuun hämärä K05:n saunarannalla. Tausta: taivas, matala aurinko saunan katon takana, pilvikerrokset, kaukaiset metsät ilmaperspektiivissä;
    // keskiala: jäätynyt järvi, niemeke, tykkykuuset; etuala: kinokset ja lähikuuset (D < 1). Kaikki liike orkesterin voimasta (ph, tuuliK).
    K.taso(40, (c) => {
      K.taivas(c, { kaistat: SKY.map((v, i) => ({ y: i === 0 ? 0 : SKYY[i], vari: v })) });
      pehmeaPilvi(c, SUN.x, SUN.y + 40, 900, 330, '255,222,170', 0.55); pehmeaPilvi(c, SUN.x, SUN.y + 20, 420, 190, '255,236,196', 0.7);
    });
    K.taso(34, (c) => {                                                    // pehmeät pilvikerrokset: korkealla viileät, matalalla auringon lämmittämät
      const dx = 7 * ph;
      for (let i = 0; i < 11; i++) {
        const hs = hash(i * 3.7 + 1), hy = hash(i * 5.3 + 2), y = 120 + 410 * hy * hy * 0.5 + 40 * hs + 70 * (i % 3), x = -300 + 2700 * hash(i * 9.1) + dx * (0.5 + hs);
        const warm = clamp((y - 150) / 380, 0, 1), rx = 260 + 380 * hs, ry = 22 + 40 * hs;
        const col = mix3([120, 148, 190], [246, 206, 170], warm).map(Math.round).join(',');
        pehmeaPilvi(c, x, y, rx, ry, col, 0.42 + 0.2 * warm);
        pehmeaPilvi(c, x + rx * 0.2, y - ry * 0.35, rx * 0.6, ry * 0.7, mix3([200, 214, 232], [255, 232, 200], warm).map(Math.round).join(','), 0.4);
      }
    });
    K.taso(30, (c) => K.kiekko(c, { x: SUN.x, y: SUN.y, r: 30, vari: '#FFF4D8', kehat: [{ r: 2.0, vari: 'rgba(255,232,186,0.55)' }, { r: 3.4, vari: 'rgba(250,214,168,0.3)' }] }));
    K.taso(12, (c) => { c.beginPath(); c.rect(-4000, -3000, 9000, 3000 + 696); c.clip(); K.vaara(c, { x0: -1800, x1: 3800, y: 700, h: 62, siemen: 5, vari: '#9DB0C6', valoVari: '#E6E2E0', valo: 4, alas: 0 }); });
    K.taso(9, (c) => { c.beginPath(); c.rect(-4000, -3000, 9000, 3000 + 700); c.clip(); K.metsanreuna(c, { x0: -1800, x1: 3800, y: 700, h: 50, siemen: 11, vari: '#7E94AB', valoVari: '#E2E4E6', valo: 3, tiheys: 1.1 }); });
    K.taso(7, (c) => { c.beginPath(); c.rect(-4000, -3000, 9000, 3000 + 704); c.clip(); K.metsanreuna(c, { x0: -1800, x1: 3800, y: 704, h: 66, siemen: 3, vari: '#5E7589', valoVari: '#E1E6EA', valo: 3 }); });
    K.taso(6, (c) => {                                                     // jäätynyt järvi
      const kais = [[690, '#DCDFE4'], [708, '#C9D4E0'], [745, '#B7C8DB'], [795, '#A6BAD0'], [830, '#9AAFC8']];
      kais.forEach(([y, v], i) => { c.fillStyle = v; c.fillRect(-4000, y, 9000, (kais[i + 1] ? kais[i + 1][0] : 1000) - y + 1); });
      c.fillStyle = 'rgba(255,226,188,0.5)'; c.fillRect(-4000, 690, 9000, 8);                   // matalan auringon kajo jään reunassa
      c.fillStyle = 'rgba(70,92,120,0.22)'; c.fillRect(-4000, 704, 9000, 10);                  // vastarannan varjo jäällä
      for (let i = 0; i < 14; i++) {                                         // tuulen kuljettama pöly ja lumilaikut jäällä (tuuli: orkesterin voima)
        const hs = hash(i * 3.3), y = 722 + 120 * hash(i * 7.1), l = 90 + 240 * hs;
        const x = ((((hash(i * 11.7) * 3600 + ph * (24 + 36 * hs)) % 3600) + 3600) % 3600) - 1500;
        c.fillStyle = 'rgba(248,251,253,0.7)'; c.beginPath(); c.ellipse(x, y, l / 2, 3 + 5 * hs * (y - 690) / 160, 0, 0, 7); c.fill();
        c.fillStyle = 'rgba(70,96,128,0.28)'; c.fillRect(x - l * 0.25, y + 7 + 5 * hs, l * 0.6, 2);
      }
      c.strokeStyle = 'rgba(70,94,124,0.35)'; c.lineWidth = 1.6;                                // halkeamat
      for (let i = 0; i < 6; i++) { let x = -200 + 520 * i + 90 * hash(i), y = 752 + 70 * hash(i * 2.7); c.beginPath(); c.moveTo(x, y); for (let j = 0; j < 5; j++) { x += 40 + 40 * hash(i * 9 + j); y += (hash(i * 5 + j * 3) - 0.5) * 22; c.lineTo(x, y); } c.stroke(); }
    });
    K.taso(5, (c) => { c.beginPath(); c.rect(-4000, -3000, 9000, 3000 + 716); c.clip(); K.metsanreuna(c, { x0: -1800, x1: 3800, y: 716, h: 100, siemen: 8, vari: '#2E4456', valoVari: '#DCE7EF', valo: 4, tiheys: 0.95 });
      c.fillStyle = '#E4ECF2'; c.fillRect(-4000, 706, 9000, 12); });
    K.taso(4.2, (c) => { c.fillStyle = '#DCE6EF'; c.beginPath(); c.moveTo(-4000, 722); for (let x = -4000; x <= 5000; x += 30) c.lineTo(x, 716 + 7 * Math.sin(x * 0.011) + 4 * Math.sin(x * 0.037)); c.lineTo(5000, 722); c.closePath(); c.fill(); });
    K.taso(3, (c) => {                                                      // niemeke ja tykkykuuset keskialalla
      K.vaara(c, { x0: -700, x1: 3200, y: 800, h: 26, siemen: 2, vari: '#D3DFEA', valoVari: '#FFFFFF', valo: 4, alas: 80 });
      for (const [x, h, sn] of [[-200, 360, 4], [-40, 270, 8], [140, 430, 13], [300, 300, 6], [470, 220, 10], [620, 340, 15]]) tykkyKuusi(c, K, { x, y: 804, h, siemen: sn, vari: '#2C4254', tuuli: tuuliK(1) * 0.3 });
      // laituri: lumikattoinen, tolpat jäässä
      K.heittoVarjo(c, { x: 540, y: 850, kehys: [280, 785, 800, 880], voima: 0.6 }, (b) => { for (let x = 340; x < 760; x += 120) b.fillRect(x - 6, 806, 12, 44); b.fillRect(300, 790, 480, 20); });   // laiturin varjo jäälle (13b)
      c.fillStyle = '#4A3F34'; for (let x = 340; x < 760; x += 120) c.fillRect(x - 6, 806, 12, 44);
      c.fillStyle = '#6E5C49'; c.fillRect(300, 796, 480, 12); c.fillStyle = '#43372C'; c.fillRect(300, 806, 480, 4);
      c.fillStyle = '#EEF4F8'; c.fillRect(300, 790, 480, 8); c.fillStyle = '#B4C6D6'; c.fillRect(300, 797, 480, 2.5);
      for (let x = 340; x < 760; x += 120) { c.fillStyle = '#EEF4F8'; c.fillRect(x - 8, 802, 16, 4); }
    });
    K.taso(3.4, (c) => {                                                    // saunan katon yli näkyvät tykkykuuset (syvyys)
      for (const [x, h, sn] of [[1500, 500, 5], [1690, 420, 11], [1850, 540, 3]]) tykkyKuusi(c, K, { x, y: 790, h, siemen: sn, vari: P.metsa, tuuli: tuuliK(1) * 0.3 });
    });

    // maa, sauna, jäljet, hahmo (D = 1)
    K.taso(1, (c) => {
      c.fillStyle = '#DAE5EE'; c.fillRect(-4000, YG - 6, 9000, 1400); c.fillStyle = '#C6D6E3'; c.fillRect(-4000, YG + 60, 9000, 1400);
      c.fillStyle = '#F2F7FA'; c.fillRect(-4000, YG - 6, 9000, 4);
      c.fillStyle = 'rgba(120,150,180,0.22)'; c.beginPath(); c.ellipse(560, YG + 8, 1500, 14, 0, 0, 7); c.fill();              // tallattu polku
      for (let i = 0; i < 7; i++) { c.fillStyle = 'rgba(110,140,170,0.14)'; const hs = hash(i * 4.1); c.fillRect(-1200 + hs * 3800, YG + 30 + i * 22, 220 + 260 * hs, 3); }
      // pino ja hakkuupölkky vasemmalla
      puupino(c, YG);
      // sauna: päätyseinä (varjo), pitkä seinä, katto, piippu, ikkuna, ovi
      const { g0, g1, katto, seina } = SAUNA_X;
      c.fillStyle = P.saunaV; c.fillRect(g0, seina, g1 - g0, YG - seina);
      const gm = (g0 + g1) / 2, hA = [gm, katto + 6], e0 = [g0 - 18, seina + 8], e1 = [g1 + 18, seina + 8];   // harjakatto: harja pitkän seinän suuntaan, pääty (ovi) vasemmalla (Niko P43/1: katon geometria)
      c.beginPath(); c.moveTo(g0, seina + 2); c.lineTo(gm, katto + 18); c.lineTo(g1, seina + 2); c.closePath(); c.fillStyle = P.saunaV; c.fill();   // päätykolmio
      c.fillStyle = P.sauna; c.fillRect(g1, seina, 1500, YG - seina);
      c.fillStyle = P.saunaV; for (let i = 1; i < 6; i++) c.fillRect(g1, seina + i * (YG - seina) / 6, 1500, 2.5);
      for (let i = 1; i < 6; i++) c.fillRect(g0, seina + i * (YG - seina) / 6, g1 - g0, 2);
      c.fillStyle = P.saunaV; c.fillRect(1700, katto - 60, 34, 100); c.fillStyle = P.katto; c.fillRect(1696, katto - 68, 42, 12);   // piippu harjan takaa
      c.fillStyle = P.katto; c.beginPath(); c.moveTo(hA[0], hA[1]); c.lineTo(hA[0] + 1700, hA[1]); c.lineTo(e1[0] + 1700, e1[1]); c.lineTo(e1[0], e1[1]); c.closePath(); c.fill();   // lähempi lape (lumi)
      c.fillStyle = P.kattoV; c.fillRect(e1[0], e1[1], 1700, 13);                                                                       // räystään otsa
      c.beginPath(); c.moveTo(hA[0], hA[1]); c.lineTo(e1[0], e1[1]); c.lineTo(e1[0], e1[1] + 13); c.lineTo(hA[0], hA[1] + 15); c.closePath(); c.fill();   // päädyn räystäs, oikea lape
      c.beginPath(); c.moveTo(hA[0], hA[1]); c.lineTo(e0[0], e0[1]); c.lineTo(e0[0], e0[1] + 13); c.lineTo(hA[0], hA[1] + 15); c.closePath(); c.fill();   // päädyn räystäs, vasen lape (lape itse jää taakse)
      c.strokeStyle = P.katto; c.lineWidth = 7; c.lineCap = 'round'; c.beginPath(); c.moveTo(e0[0], e0[1] - 2); c.lineTo(hA[0], hA[1] - 2); c.stroke();   // lumi vasemman lappeen reunalla
      // vastavalo: aurinko on rakennuksen takana, joten seinät ovat varjossa (sininen tummennus, räystään alla tummin), ohut reunavalo katonharjalla auringon kohdalla
      c.fillStyle = 'rgba(28,44,72,0.4)'; c.fillRect(g0, seina + 6, g1 - g0, YG - seina - 6); c.fillRect(g1, seina + 6, 1500, YG - seina - 6);
      { const ga = c.createLinearGradient(0, seina, 0, seina + 70); ga.addColorStop(0, 'rgba(18,30,52,0.5)'); ga.addColorStop(1, 'rgba(18,30,52,0)'); c.fillStyle = ga; c.fillRect(g0, seina + 6, g1 - g0 + 1500, 70);
        const rg = c.createLinearGradient(SUN.x - 520, 0, SUN.x + 520, 0); rg.addColorStop(0, 'rgba(255,226,170,0)'); rg.addColorStop(0.5, 'rgba(255,232,180,0.95)'); rg.addColorStop(1, 'rgba(255,226,170,0)');
        c.strokeStyle = rg; c.lineWidth = 3; c.beginPath(); c.moveTo(e0[0], e0[1] - 4); c.lineTo(hA[0], hA[1] - 4); c.lineTo(hA[0] + 1700, hA[1] - 1); c.stroke(); }
      // ikkuna (lämmin valo +2..6 s ritardando_007:stä)
      const wx = 1440, wy = 565, ww = 112, wh = 88;
      c.fillStyle = lamp > 0 ? `rgb(${Math.round(lerp(35, 242, lamp))},${Math.round(lerp(44, 179, lamp))},${Math.round(lerp(54, 90, lamp))})` : P.ikkuna; c.fillRect(wx, wy, ww, wh);
      c.fillStyle = P.sauna; c.fillRect(wx + ww / 2 - 4, wy, 8, wh); c.fillRect(wx, wy + wh / 2 - 3, ww, 6);
      c.strokeStyle = P.saunaV; c.lineWidth = 5; c.strokeRect(wx, wy, ww, wh);
      // ovi: lehti kapenee saranan (oikea reuna) ympäri, takana pimeä ja pesän valo
      const lehti = 1 - ovi, dx = OVI.x, dw = OVI.w, dy = OVI.y0;
      c.fillStyle = '#10161C'; c.fillRect(dx, dy, dw, YG - dy);
      if (tuli > 0.01) { const g = c.createLinearGradient(dx, 0, dx + dw, 0); g.addColorStop(0, `rgba(242,160,72,${0.7 * tuli * ovi})`); g.addColorStop(1, `rgba(242,160,72,${0.2 * tuli * ovi})`); c.fillStyle = g; c.fillRect(dx, dy, dw, YG - dy); }
      const lw = dw * Math.max(lehti, 0.1);
      c.fillStyle = '#3B342C'; c.fillRect(dx + dw - lw, dy, lw, YG - dy);
      c.fillStyle = '#2A241E'; for (let i = 1; i < 3; i++) c.fillRect(dx + dw - lw + i * lw / 3, dy, 2, YG - dy);
      c.fillStyle = '#B8B0A0'; c.fillRect(dx + dw - lw + 6, YG - 150, 4, 22);
      c.fillStyle = '#EEF4F8'; c.fillRect(dx - 4, dy - 8, dw + 8, 8);
      kinos(c, g0 - 30, YG - 2, 1800);
      // varjo ja valot lumella
      // heittovarjot lumelle (13b): sama suunta kuin hahmolla (valo.heitto), sinertävä (valo.varjo), vain maalle; rakennus, puupino
      const lumi = (cc) => cc.rect(-4000, YG - 6, 9000, 1400);
      K.heittoVarjo(c, { x: g0, y: YG - 2, kehys: [g0 - 30, katto - 100, g1 + 1500, YG], voima: 0.55, pituus: 0.45, leike: lumi }, (b) => {
        b.beginPath(); b.moveTo(e0[0], e0[1]); b.lineTo(hA[0], hA[1]); b.lineTo(g1 + 1500, katto + 6); b.lineTo(g1 + 1500, YG); b.lineTo(g0, YG); b.lineTo(g0, e0[1]); b.closePath(); b.fill(); b.fillRect(1700, katto - 60, 34, 70);
      });
      K.heittoVarjo(c, { x: 160, y: YG, kehys: [60, YG - 140, 270, YG], voima: 0.7, leike: lumi }, (b) => { b.beginPath(); b.moveTo(70, YG); b.lineTo(70, YG - 126); b.lineTo(70 + PINO.sx, YG - 126 - PINO.sy); b.lineTo(258 + PINO.sx, YG - 126 - PINO.sy); b.lineTo(258 + PINO.sx, YG - PINO.sy); b.lineTo(258, YG); b.closePath(); b.fill(); });
      c.save(); c.globalCompositeOperation = 'lighter';
      const spK = 1 + 1.3 * V.osuus(V.tCut, V.t1, t), spL = 1 + 0.7 * V.osuus(V.tCut, V.t1, t);       // tasanne_ff_004: oven valo hangelle kasvaa lähdön ajan
      if (ovi > 0.05 && tuli > 0.02) { c.save(); c.globalAlpha = Math.min(0.85, 0.3 * tuli * ovi * spK); c.fillStyle = '#F5A850'; c.beginPath(); c.moveTo(dx, YG - 2); c.lineTo(dx + dw * 0.6, YG - 2); c.lineTo(dx - 150 * spL, YG + 44); c.lineTo(dx - 420 * spL, YG + 44); c.closePath(); c.fill(); c.restore(); }
      if (ovi > 0.05 && tuli > 0.02) { const g = c.createRadialGradient(dx - 20, YG + 6, 2, dx - 20, YG + 6, 300); g.addColorStop(0, `rgba(255,170,70,${Math.min(0.9, 0.55 * tuli * ovi * spK)})`); g.addColorStop(1, 'rgba(255,170,70,0)'); c.fillStyle = g; c.save(); c.translate(dx - 20, YG + 6); c.scale(1, 0.18); c.translate(-(dx - 20), -(YG + 6)); c.fillRect(dx - 330, YG - 300, 660, 600); c.restore(); }
      if (lamp > 0.02) {                                           // ikkunan valo lankeaa lumelle seinän edessä (kulmikas valopilari + lämmin laikku)
        c.save(); c.globalAlpha = 0.3 * lamp; c.fillStyle = '#F5B45E'; c.beginPath(); c.moveTo(wx - 10, YG - 4); c.lineTo(wx + ww + 10, YG - 4); c.lineTo(wx + ww + 150, YG + 46); c.lineTo(wx - 120, YG + 46); c.closePath(); c.fill(); c.restore();
        const gp = c.createRadialGradient(wx + ww / 2 + 20, YG + 14, 4, wx + ww / 2 + 20, YG + 14, 260); gp.addColorStop(0, `rgba(255,176,80,${0.55 * lamp})`); gp.addColorStop(1, 'rgba(255,176,80,0)');
        c.fillStyle = gp; c.save(); c.translate(wx + ww / 2 + 20, YG + 14); c.scale(1, 0.2); c.translate(-(wx + ww / 2 + 20), -(YG + 14)); c.fillRect(wx - 260, YG - 260, 660, 520); c.restore(); }
      if (lamp > 0.02) { const g = c.createRadialGradient(wx + ww / 2, wy + wh / 2, 4, wx + ww / 2, wy + wh / 2, 150); g.addColorStop(0, `rgba(255,176,80,${0.4 * lamp})`); g.addColorStop(1, 'rgba(255,176,80,0)'); c.fillStyle = g; c.fillRect(wx - 160, wy - 150, ww + 320, wh + 300); }
      c.restore();
      // jäljet: yksi per askel (kontakti iskun hetkellä)
      V.iskuU.forEach((tc, i) => {
        if (t < tc) return;
        const xa = V.xu0 + STEP_U * i + (i % 2 ? 0.9 : -0.2) * HE, ya = YG + 4 + (i % 2 ? 3 : 0);
        c.fillStyle = 'rgba(112,140,174,0.34)'; c.beginPath(); c.ellipse(xa, ya, 17, 5, 0, 0, 7); c.fill();                              // jälki: vasen reuna (poispäin valosta) varjossa
        c.fillStyle = 'rgba(255,255,255,0.55)'; c.fillRect(xa - 14, ya - 5, 30, 1.6); c.fillStyle = 'rgba(255,244,226,0.5)'; c.fillRect(xa + 8, ya + 1, 9, 1.6);   // oikea reuna valossa
      });
      V.iskuO.forEach((tc, i) => {                                 // lähtöjäljet: yksi per askel (kontakti iskun hetkellä)
        if (t < tc || i === 0) return;
        const xa = V.xO0 + STEP_U * (i - 0.5) + (i % 2 ? 0.9 : -0.2) * HE, ya = YG + 4 + (i % 2 ? 3 : 0);
        c.fillStyle = 'rgba(112,140,174,0.34)'; c.beginPath(); c.ellipse(xa, ya, 17, 5, 0, 0, 7); c.fill();
        c.fillStyle = 'rgba(255,255,255,0.55)'; c.fillRect(xa - 14, ya - 5, 30, 1.6); c.fillStyle = 'rgba(255,244,226,0.5)'; c.fillRect(xa + 8, ya + 1, 9, 1.6);
      });
      // savu piipusta (K05:n savuLiike)
      { const sx = 1717, sy = katto - 70, phS = V.savu.paikka(t), cv = hexRgb(P.savu).join(','), cs = hexRgb(P.savuV).join(',');
        if (savuMaara > 0.01) for (let i = 0; i < 30; i++) {
          const u = (((phS * 0.16 + i / 30) % 1) + 1) % 1, tw = tuuliK(0.3);
          const y = sy - 310 * u, x = sx + 10 * Math.sin(u * 5 + i * 2.1) - 190 * Math.pow(u, 1.3) * (0.35 + 0.65 * tw);
          const r = 14 + 46 * Math.sqrt(u), a = savuMaara * 0.72 * Math.min(1, u * 6) * (1 - smooth(0.55, 1, u));
          pehmeaPilvi(c, x + 3, y + 4, r, r * 0.95, cs, a * 0.7); pehmeaPilvi(c, x, y, r * 0.95, r * 0.9, cv, a);
        } }
    });
    // ulkohahmo (kävelee halot sylissä; leikataan oven tasoon: astuu pimeään oviaukkoon)
    if (ulkoHeroNakyy) K.taso(1, (c) => {
      const TT = V.hahmoU(t);
      c.save(); c.beginPath(); c.rect(-5000, -5000, OVI.x + 5000, 20000); c.clip();
      K.hahmo(c, { x: TT.x, y: TT.y, korkeus: HU, suunta: 1, asento: TT.pose, tuuli: 0.06 + 0.12 * amp, tuuliHelma: 0.05, tuuliTukka: 0.08 + 0.1 * amp, varjoAlfa: 0.5 });
      // halot sylissä: viisi halkaistua koivuhalkoa käsivarsien päällä rintaa vasten, päät näkyvät
      const kk = kehoK(HU, 1, TT.pose), E = kk.otteet.E, Tt = kk.otteet.T;
      const bx = TT.x + (E[0] + Tt[0]) / 2 + 0.25 * HE, by = TT.y + (E[1] + Tt[1]) / 2 + 0.55 * HE, sc = (0.22 * HE) / 14.4;
      [[-6, -15, -0.04, 1], [14, -8, -0.08, 2], [3, -36, 0.03, 3], [-14, -28, -0.12, 4], [20, -30, 0.07, 5]].forEach(([dx, dy, an, sd]) => halko(c, bx + dx * sc, by + dy * sc - 0.1 * HE, 1.6 * HE, 0.22 * HE, an - 0.06, 1, sd, 0.3));
      c.restore();
    });
    // lähtö: hän astuu ovesta (vasen pieli leikkaa) ja kävelee oikealle, kotiin päin
    if (t >= V.tCut) K.taso(1, (c) => {
      const TT = V.heroO(t);
      c.save(); c.beginPath(); c.rect(OVI.x, -5000, 20000, 20000); c.clip();
      K.hahmo(c, { x: TT.x, y: TT.y, korkeus: HU, suunta: 1, asento: TT.pose, tuuli: 0.06 + 0.12 * amp, tuuliHelma: 0.05, tuuliTukka: 0.08 + 0.1 * amp, varjoAlfa: 0.5 });
      c.restore();
    });
    // hengityshöyry ulkona
    K.taso(1, (c) => {
      for (const b of V.puhut) {
        const age = t - b.t; if (age < 0 || age > 2.8 || (b.t > V.tIn + 1.2 && b.t < V.tCut)) continue;
        const m = V.suu(b.t); if (m.sis) continue;
        let kill = 1; for (const [fa] of V.kaikkiFer) if (fa > b.t && t > fa) kill = Math.min(kill, 1 - smooth(fa, fa + 0.3, t));
        const r = m.h * (0.07 + 0.42 * (1 - Math.exp(-age / 1.0))), al = b.v * 0.8 * (1 - smooth(1.2, 2.8, age)) * smooth(0, 0.15, age) * kill;
        const x = m.x + m.h * (0.25 + 0.55 * age) + 0.1 * m.h * Math.sin(age * 2 + b.t), y = m.y - m.h * (0.06 + 0.22 * age);
        pehmeaPilvi(c, x, y, r * 1.5, r * 1.3, '236,242,248', al * 0.6); pehmeaPilvi(c, x - 2, y - 2, r * 0.9, r * 0.8, '250,252,255', al * 0.55);
      }
    });
    // etuala: mänty vasemmalla, lumihiutaleet
    K.taso(0.8, (c) => { for (let i = 0; i < 4; i++) { const hs = hash(i * 2.9); c.save(); c.translate(-300 + i * 900 + 200 * hs, 0); c.scale(1, 1.0); kinos(c, 0, 1000 + 40 * hs, 780); c.restore(); } });
    K.taso(0.55, (c, KK) => {                      // lähikuuset (haalenevat, kun kamera ajaa ohi): vasen alussa, oikea lopun vetäytymisessä
      const d = 0.55 - KK.s; c.globalAlpha = smooth(0.35, 0.5, d);
      tykkyKuusi(c, K, { x: -520, y: 1260, h: 1000, siemen: 21, vari: '#1F3342', tuuli: tuuliK(0.5) * 0.4, leveys: 0.4 });
      tykkyKuusi(c, K, { x: 3330, y: 1260, h: 900, siemen: 27, vari: '#1F3342', tuuli: tuuliK(0.6) * 0.4, leveys: 0.4 });
      c.globalAlpha = 1;
    });
    K.taso(0.34, (c) => { K.kaislat(c, { x0: 1560, x1: 2040, y: 1130, h: 260, n: 24, siemen: 2, taipuma: tuuliK(0.3), vari: P.kaisla }); });
    K.taso(0.6, (c) => K.lumi(c, { t: V.savu.paikka(t) * 0.8, n: 60, siemen: 4, tuuli: 0.2, nopeus: 40, koko: 3.2, vari: '#FFFFFF' }));

    // ---- sisäkuva: oma kamera, oma kanvas (valotus, kerrotaan/lisätään vain sisällä), sulautus oviaukon pimeässä ----
    const ia = V.sisaA(t), mu = V.musta(t);
    if (ia > 0.003 || mu > 0.003) {
      if (!K._sisaPatch) { const n0 = K.nakyy; K.nakyy = (D) => D === ICD || n0(D); K._sisaPatch = true; }
      K.maailma(ICD, (c) => piirraSisa(c, K, t, S, V, ia, tuli, mu));
    }
  },
  laatu: { vinjetti: 0.2 },
});

// ------------------------------------------------------------------------------------------------------------------------------
function piirraSisa(c, K, t, S, V, ia, tuli, mu) {
  const base = c.getTransform(), W = c.canvas.width, Hh = c.canvas.height;
  if (!IC.c || IC.c.width !== W || IC.c.height !== Hh) IC.c = new OffscreenCanvas(W, Hh);
  const g = IC.c.getContext('2d');
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, Hh);
  const z = V.zI(t), [cx, cy] = V.cI(t);
  const cam = (f) => { g.setTransform(base); g.translate(960, 540); const zf = 1 + (z - 1) * f; g.scale(zf, zf); g.translate(-(960 + (cx - 960) * f), -(540 + (cy - 540) * f)); };
  const tik = V.tikku(t), hiil = V.hiillos(t), tlk = V.tuohiLiekki(t);
  const varina = V.varina(t), phV = 18 * V.varinaV.paikka(t);
  const sisKylma = [178, 188, 208];
  // valo sisällä (13b): lähde on pesän tuli ja tikku (MC). Kohti = hahmosta tuleen (oikealle), heitto = tulesta poispäin (vasemmalle lattialle).
  // Varjon vahvuus kasvaa lämmönlähteen mukana; ennen tulta vain heikko, hajanainen kylmä ikkuna- ja ovivalo.
  const kl = clamp(tuli, 0, 1), kv = Math.min(kl, 0.72);   // kl: liekin koko; kv: valon määrä (ei ylivalotusta)
  const kf = kl * smooth(V.tRit, V.tRit + 0.7, t);          // varsinaisen liekin koko
  const warm = clamp(kv * 1.3 + tik * 1.1 + 0.5 * tlk, 0, 1);
  const T = V.hahmoI(t);
  const v0 = { ...K.valo };
  K.valo.kohti = [0.97, -0.12]; K.valo.vari = rgb(mix3([205, 224, 242], [255, 188, 112], clamp(kv * 1.2 + tik, 0, 1))); K.valo.varjo = '#16202E';
  K.valo.savy = 0.12 + 0.2 * clamp(kv + tik * 0.6, 0, 1); K.valo.reuna = 0.4 + 0.4 * clamp(kv + tik * 0.6, 0, 1); K.valo.heitto = [-0.85, 0.06];
  const heittoPois = (x) => [0.85 * (x < MC[0] ? -1 : 1), 0.06];   // varjo aina pesästä poispäin
  const esVarjo = (o, piirra) => { const h0 = K.valo.heitto; K.valo.heitto = heittoPois(o.x); K.heittoVarjo(g, { ...o, voima: (o.voima ?? 1) * (0.2 + 0.8 * warm) }, piirra); K.valo.heitto = h0; };
  const Q = (pts, fill, line, lw = 1.6) => { g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); if (fill) { g.fillStyle = fill; g.fill(); } if (line) { g.strokeStyle = line; g.lineWidth = lw; g.stroke(); } };
  const kehoPos = kehoK(HI, T.suunta ?? 1, T.pose), GE = [T.x + kehoPos.otteet.E[0], T.y + kehoPos.otteet.E[1]], GT = [T.x + kehoPos.otteet.T[0], T.y + kehoPos.otteet.T[1]];
  // tulitikut: rasia nousee pinon päältä käteen (tPick), siirtyy kaukokäteen (tBox), tikku nousee rasiasta käteen, palanut tikku putoaa pesään (ballistinen) ja jää makaamaan
  const boxP = (() => { const u = smooth(V.tBox - 0.1, V.tBox + 0.35, t); return [lerp(GE[0] + 3, GT[0], u), lerp(GE[1] + 4, GT[1], u)]; })();
  const stkN = V.stk.reduce((n, s, i) => (t >= s.a ? i : n), -1);
  const stkG = 2400, stkH = V.LS * 0.5 + 2;
  const stkFall = (s) => { const u = t - s.rel, uL = Math.sqrt(2 * s.dy / stkG), k = Math.min(1, u / uL); return { c: [HOLEP[0] - V.dS[0] * V.LS * 0.5 + s.dx * k, HOLEP[1] - V.dS[1] * V.LS * 0.5 + 0.5 * stkG * Math.min(u, uL) ** 2], ang: -0.12 + (s.ang + 0.12) * k }; };
  const stkLine = (c, ang, brn) => { const d = [Math.cos(ang), Math.sin(ang)], p0 = [c[0] - d[0] * stkH, c[1] - d[1] * stkH], p1 = [c[0] + d[0] * stkH, c[1] + d[1] * stkH];
    g.strokeStyle = brn ? '#3A2C20' : '#D9C594'; g.lineWidth = 3.2; g.lineCap = 'round'; g.beginPath(); g.moveTo(p0[0], p0[1]); g.lineTo(p1[0], p1[1]); g.stroke();
    g.fillStyle = brn ? '#3A2C20' : '#B0392C'; g.beginPath(); g.arc(p1[0], p1[1], 3.3, 0, 7); g.fill(); return p1; };
  const stkFlame = (tp) => { if (tik > 0.01) { liekki(g, tp[0], tp[1] - 2, 0.13 * HH * (0.7 + 0.3 * tik), 0.38 * HH * tik * (1 + 0.1 * Math.sin(phV * 3)), 2 * Math.sin(phV * 2.1), 1); V._tikkuP = [tp[0], tp[1] - 8]; } };
  V._tikkuP = null;
  // --- taustataso (parallaksi 0.78): seinä, ikkuna, penkit ---
  cam(0.78);
  g.fillStyle = '#586B80'; g.fillRect(-800, -600, 3600, 1700);
  for (let i = 0; i < 20; i++) { g.fillStyle = i % 2 ? '#516377' : '#5C6F85'; g.fillRect(-800, -300 + i * 64, 3600, 62); g.fillStyle = '#34414F'; g.fillRect(-800, -300 + i * 64 + 61, 3600, 3); }
  // ikkuna (kylmä päivänvalo)
  g.fillStyle = '#2A2118'; g.fillRect(1486, 236, 204, 184); g.fillStyle = '#A9C1D8'; g.fillRect(1498, 248, 180, 160);
  g.fillStyle = '#2A2118'; g.fillRect(1584, 248, 8, 160); g.fillRect(1498, 322, 180, 8);
  g.strokeStyle = 'rgba(255,255,255,0.55)'; g.lineWidth = 2; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(1498 + 4 + i * 14, 408); g.quadraticCurveTo(1504 + i * 14, 380, 1500 + i * 30, 352 - i * 8); g.stroke(); }
  // lauteet
  g.fillStyle = '#8A7058'; g.fillRect(1400, 540, 800, 22); g.fillStyle = '#6A5441'; g.fillRect(1400, 562, 800, 14); g.fillRect(1440, 576, 14, 200); g.fillRect(2000, 576, 14, 200);
  g.fillStyle = '#8A7058'; g.fillRect(1350, 740, 850, 20); g.fillStyle = '#6A5441'; g.fillRect(1350, 760, 850, 12); g.fillRect(1390, 772, 14, YW - 772);
  // sanko ja kauha (varjo seinälle pesästä poispäin, oikealle; vain kun tuli valaisee)
  esVarjo({ x: 1808, y: 740, kehys: [1740, 600, 1960, 760], alfa: 0.45 }, (b) => { b.fillRect(1760, 672, 96, 68); b.fillRect(1880, 706, 5, 36); b.fillRect(1873, 700, 20, 8); });
  g.fillStyle = '#6A5037'; g.fillRect(1760, 672, 96, 68); g.fillStyle = '#4C3A29'; g.fillRect(1760, 700, 96, 6); g.fillRect(1760, 724, 96, 6);
  g.strokeStyle = '#2A2118'; g.lineWidth = 3; g.beginPath(); g.moveTo(1766, 672); g.quadraticCurveTo(1808, 640, 1850, 672); g.stroke();
  g.fillStyle = '#8A7050'; g.fillRect(1880, 706, 5, 36); g.fillRect(1873, 700, 20, 8);
  // lattia: lankut kulkevat syvyyssuuntaan (sama kulma kuin kiukaan syvyysakseli), lista seinän juuressa
  cam(1.0);
  g.fillStyle = '#6A5A4A'; g.fillRect(-800, YW, 3600, 700);
  g.save(); g.beginPath(); g.rect(-800, YW, 3600, 700); g.clip();
  const sl = BX[1] / BX[0];
  for (let i = -8; i < 18; i++) { const yc = YW + 40 * i; g.fillStyle = '#4A3E33'; g.beginPath(); g.moveTo(-800, yc + sl * (-800 - 1200)); g.lineTo(2800, yc + sl * (2800 - 1200)); g.lineTo(2800, yc + sl * (2800 - 1200) + 3); g.lineTo(-800, yc + sl * (-800 - 1200) + 3); g.closePath(); g.fill(); }
  g.fillStyle = '#7F97AF'; g.globalAlpha = 0.5;   // avoimen oven valolaikku lattialla
  g.beginPath(); g.moveTo(-30, YW + 4); g.lineTo(240, YW + 4); g.lineTo(520, YW + 150); g.lineTo(-300, YW + 150); g.closePath(); g.fill();
  g.globalAlpha = 1; g.restore();
  g.fillStyle = '#2E2620'; g.fillRect(-800, YW - 3, 3600, 7);
  g.fillStyle = '#9DB6CF'; g.globalAlpha = 0.28;    // ikkunan valolaikku penkille
  g.beginPath(); g.moveTo(1560, 420); g.lineTo(1800, 540); g.lineTo(1960, 740); g.lineTo(1620, 740); g.closePath(); g.fill(); g.globalAlpha = 1;
  // ovi (avoin, takana lumi päivänvalossa)
  const dB = YW + 10;
  g.fillStyle = '#2A2118'; g.fillRect(40, 350, 20, dB - 350); g.fillRect(252, 350, 20, dB - 350); g.fillRect(40, 340, 232, 20);
  g.fillStyle = '#B7CADB'; g.fillRect(60, 360, 192, dB - 360);
  g.fillStyle = '#E9F0F4'; g.fillRect(60, dB - 140, 192, 140); g.fillStyle = '#6E8499'; g.fillRect(60, dB - 340, 192, 200); g.globalAlpha = 0.5; g.fillStyle = '#486078'; for (let i = 0; i < 6; i++) g.fillRect(60 + 12 + i * 30, dB - 370 + (i % 3) * 25, 12, 230); g.globalAlpha = 1;

  // ================= KIUAS (3D-apuprojektio PW: a = leveys, b = syvyys, z = korkeus) =================
  const z0 = SZ0, z1 = SZ1, CZ = SZ1;
  // varjo lattialla kiukaan oikealle (valo vasemmalta: avoin ovi ja pesän aukko L-sivulla)
  g.globalAlpha = 0.3 + 0.1 * warm; Q([PW(SW, 0, 0), PW(SW, SD, 0), PW(SW + 0.32, SD + 0.02, 0), PW(SW + 0.32, 0.02, 0)], '#14110E'); g.globalAlpha = 1;
  for (const a of [0.03, 0.54]) Q([PW(a, 0, 0), PW(a + 0.05, 0, 0), PW(a + 0.05, 0, z0 + 0.01), PW(a, 0, z0 + 0.01)], '#1B2128');   // jalat
  Q([PW(SW, 0, z0), PW(SW, SD, z0), PW(SW, SD, z1), PW(SW, 0, z1)], '#2D3641', '#1B222A');          // R-sivu (varjossa)
  Q([PW(0, 0, z0), PW(SW, 0, z0), PW(SW, 0, z1), PW(0, 0, z1)], '#485464', '#1B222A');              // L-sivu = etusivu (kohti ovea)
  Q([PW(0, 0, z1), PW(SW, 0, z1), PW(SW, SD, z1), PW(0, SD, z1)], '#5B6777', '#1B222A');            // yläkansi
  g.strokeStyle = '#2B3440'; g.lineWidth = 2;                                                       // saumat ja pellit
  for (const zz of [0.2, 0.9]) { g.beginPath(); g.moveTo(...PW(0, 0, zz)); g.lineTo(...PW(SW, 0, zz)); g.lineTo(...PW(SW, SD, zz)); g.stroke(); }
  g.beginPath(); g.moveTo(...PW(SW, 0.28, z0)); g.lineTo(...PW(SW, 0.28, z1)); g.stroke();
  g.fillStyle = '#6F7B8C'; for (let i = 0; i < 9; i++) for (const zz of [0.21, 0.91]) { const p = PW(0.04 + i * 0.07, 0, zz); g.beginPath(); g.arc(p[0], p[1], 1.5, 0, 7); g.fill(); }   // niitit
  g.strokeStyle = '#7C8899'; g.lineWidth = 2; g.beginPath(); g.moveTo(...PW(SW, 0, z0)); g.lineTo(...PW(SW, 0, z1)); g.stroke();   // lähin pystyreuna: valo
  // savupiippu ja kivipesä (kivet ovat korissa: pohja CZ, reunat ympärillä)
  Q([PW(0.02, SD - 0.02, CZ), PW(SW - 0.02, SD - 0.02, CZ), PW(SW - 0.02, SD - 0.02, CZ + 0.32), PW(0.02, SD - 0.02, CZ + 0.32)], '#1F262E');   // kori: takaseinä
  Q([PW(0.02, 0.02, CZ), PW(0.02, SD - 0.02, CZ), PW(0.02, SD - 0.02, CZ + 0.32), PW(0.02, 0.02, CZ + 0.32)], '#2A323C');                         // kori: vasen laita (sisäpuoli)
  { const pc = PW(0.30, SD - 0.12, CZ); g.fillStyle = '#2A323C'; g.fillRect(pc[0] - 15, -500, 30, pc[1] + 520); g.fillStyle = '#46515F'; g.fillRect(pc[0] - 15, -500, 7, pc[1] + 520); g.fillStyle = '#1B2128'; g.fillRect(pc[0] - 15, -500, 2, pc[1] + 520);
    g.fillStyle = '#3A4553'; g.fillRect(pc[0] - 19, PW(0, 0, CZ + 0.33)[1] - 8, 38, 9); }                                                       // piipun lenkki
  const SR = 0.052 * ZP;
  for (let li = 0; li < 4; li++) {                    // kivet lepäävät kerroksittain: jokainen kerros asettuu alemman kerroksen rakoihin
    const n = 5 - li, lst = [];
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) lst.push([0.09 + 0.0525 * li + 0.105 * i, 0.10 + 0.0525 * li + 0.105 * j]);
    lst.sort((p, q) => (q[1] + (SW - q[0])) - (p[1] + (SW - p[0])));
    lst.forEach(([a, b], k) => {
      const p = PW(a, b, CZ + 0.052 + 0.075 * li), sd = li * 31 + k * 7 + 3, pts = [];
      for (let m = 0; m < 8; m++) { const an = (m / 8) * Math.PI * 2 + hash(sd) * 0.6, rr = SR * (0.86 + 0.28 * hash(sd * 3 + m)); pts.push([p[0] + Math.cos(an) * rr * 1.08, p[1] + Math.sin(an) * rr * 0.92]); }
      Q(pts, ['#5D6772', '#4D5661', '#6B7580', '#454D58'][sd % 4], '#1E252D', 1.2);
      Q(pts.map(([x, y]) => [p[0] + (x - p[0]) * 0.55 - SR * 0.18, p[1] + (y - p[1]) * 0.5 - SR * 0.25]), 'rgba(190,204,222,0.16)');   // kohouma valon (vasemman) puolella
      g.fillStyle = 'rgba(14,18,24,0.3)'; g.beginPath(); g.ellipse(p[0] + SR * 0.15, p[1] + SR * 0.62, SR * 0.8, SR * 0.28, 0, 0, 7); g.fill();   // alapuolen varjo (lepää toisen päällä)
    });
  }
  Q([PW(0.02, 0.02, CZ), PW(SW - 0.02, 0.02, CZ), PW(SW - 0.02, 0.02, CZ + 0.065), PW(0.02, 0.02, CZ + 0.065)], '#5A6676', '#1B222A');   // kori: etureuna (alimmat kivet reunan takana)
  Q([PW(SW - 0.02, 0.02, CZ), PW(SW - 0.02, SD - 0.02, CZ), PW(SW - 0.02, SD - 0.02, CZ + 0.065), PW(SW - 0.02, 0.02, CZ + 0.065)], '#3A4450', '#1B222A');   // kori: oikea reuna
  // tulipesän karmi, tuhkaluukku
  const DQ = (a0, a1, zz0, zz1) => [PW(a0, 0, zz0), PW(a1, 0, zz0), PW(a1, 0, zz1), PW(a0, 0, zz1)];
  Q(DQ(DA0 - 0.025, DA1 + 0.025, DZ0 - 0.025, DZ1 + 0.025), '#242B34', '#12171C');
  Q(DQ(0.18, 0.40, 0.09, 0.19), '#37414E', '#161B21');
  g.strokeStyle = '#161B21'; g.lineWidth = 1.5; for (const zz of [0.12, 0.14, 0.16]) { g.beginPath(); g.moveTo(...PW(0.21, 0, zz)); g.lineTo(...PW(0.30, 0, zz)); g.stroke(); }
  g.fillStyle = '#8B95A3'; { const p = PW(0.36, 0, 0.14); g.fillRect(p[0] - 1.5, p[1] - 5, 3, 10); }
  // tulipesän aukko ja sen sisus (leikataan aukkoon)
  g.save(); holeReitti(g); g.clip();
  g.fillStyle = '#06080B'; g.fillRect(HOLE[0][0] - 10, HOLE[2][1] - 10, 100, 110);
  const hb = HOLE[0][1] - 4, hx0 = HOLE[0][0], hw = HOLE[1][0] - HOLE[0][0];
  { const gl = g.createLinearGradient(0, HOLE[3][1], 0, HOLE[0][1]); gl.addColorStop(0, 'rgba(8,10,14,0)'); gl.addColorStop(1, `rgba(60,34,18,${0.5 * kv})`); g.fillStyle = gl; g.fillRect(hx0 - 5, HOLE[3][1], hw + 10, HOLE[0][1] - HOLE[3][1]); }
  if (hiil > 0.01) { const a = hiil * (1 - smooth(V.tRit, V.tRit + 0.7, t)); g.fillStyle = `rgba(250,140,56,${0.8 * a * (0.8 + 0.2 * Math.sin(phV))})`; g.beginPath(); g.ellipse(hx0 + hw * 0.5, hb - 2, hw * 0.34, 5, 0, 0, 7); g.fill(); }
  const palo = 0.2 + 0.55 * kf;                                           // halot tummuvat ja hiiltyvät palaessa
  for (const k of [4, 3]) {                                              // sisään työnnetyt halot (osa halosta aukon takana näkyy aukosta)
    const ta0 = k === 4 ? V.tOpenEnd : V.tLog1; if (t < ta0 + 0.6) continue;
    const s = V.halko(k, t); if (s.b0 == null) continue;
    halko(g, (s.Pb[0] + s.Pt[0]) / 2, (s.Pb[1] + s.Pt[1]) / 2, Math.hypot(s.Pt[0] - s.Pb[0], s.Pt[1] - s.Pb[1]), 0.045 * ZP, Math.atan2(s.Pt[1] - s.Pb[1], s.Pt[0] - s.Pb[0]), -1, k, palo);
  }
  { const tu = V.tuohi(t); if (tu.sisalla) {                             // tuohi: käpertyy ja tummuu fermaatti_031:ssä, palaa
    const cur = clamp(tlk * 3.3 + kf, 0, 1), tx = tu.c[0], ty = tu.c[1];
    g.save(); g.translate(tx, ty); g.rotate(-0.1 - 0.5 * cur); tuohiRulla(g, cur);
    g.restore(); } }
  V.stk.forEach((s, i) => {                                              // palaneet tikut: putoavat pesään ja jäävät makaamaan halkojen päälle
    if (t < s.rel) return;
    const f = stkFall(s), tp = stkLine(f.c, f.ang, true);
    if (i === stkN) stkFlame(tp);
  });
  if (tlk > 0.01) { const tu = V.tuohi(t); liekki(g, tu.c[0] + 2, tu.c[1] + 2, 12 * (0.6 + tlk), 26 * (tlk / 0.3) * (1 + 0.15 * Math.sin(phV * 2)), 2 * Math.sin(phV * 1.3), clamp(tlk * 3, 0, 1)); }
  if (kf > 0.01) {
    const n = 5;
    for (let i = 0; i < n; i++) {
      const hs = hash(i * 5.7), fx = hx0 + 8 + (hw - 16) * (i + 0.5) / n, hh = Math.min(86, (20 + 62 * kf) * (0.65 + 0.5 * hs) * (1 + 0.14 * varina * Math.sin(phV * (0.8 + hs) + i * 2)));
      liekki(g, fx, hb - 2 - 6 * (i % 2), (13 + 9 * hs) * (0.5 + 0.5 * kf), hh, -4 * kf + 4 * Math.sin(phV * 0.6 + i * 1.7) * (0.4 + varina), clamp(kf * 1.6, 0, 1));
    }
  }
  const puh = smooth(V.tPuhalla + 0.5, V.tPuhalla + 1.0, t) * (1 - smooth(V.tRit - 0.2, V.tRit, t));       // puhallus: hiillos hehkuu puhalluksen tahtiin
  if (puh > 0.01) {
    const ph2 = V.puhPh.paikka(t), hr = 0.5 + 0.5 * Math.sin(ph2 * 7);
    g.fillStyle = `rgba(255,196,96,${0.55 * puh * (0.55 + 0.45 * hr)})`; g.beginPath(); g.ellipse(hx0 + hw * 0.5, hb - 3, hw * 0.3, 5.5, 0, 0, 7); g.fill();
    g.fillStyle = `rgba(255,236,170,${0.5 * puh * hr})`; g.beginPath(); g.ellipse(hx0 + hw * 0.5, hb - 3, hw * 0.16, 2.8, 0, 0, 7); g.fill();
    for (let i = 0; i < 5; i++) { const s = ((((ph2 * 0.55 + i / 5) % 1) + 1) % 1), hx = hash(i * 3.3 + 1); pehmeaPilvi(g, hx0 + hw * 0.5 + 12 * (hx - 0.4) * s, hb - 10 - 36 * s, 9 + 12 * s, 5 + 8 * s, '168,162,154', 0.3 * puh * Math.sin(Math.PI * s)); }   // tuhka pöllähtää
  }
  g.restore();
  // luukku (sarana vasemmalla, kahva oikealla reunalla): lehti kääntyy auki sivulle ja pois aukon edestä; raollaan liekin hehku näkyy raosta
  { const th = V.th(t), thr = th * Math.PI / 180, Wd = DA1 - DA0, fa = DA0 + Wd * Math.cos(thr), fb = -Wd * Math.sin(thr);
    Q([PW(DA0, 0, DZ0), PW(fa, fb, DZ0), PW(fa, fb, DZ1), PW(DA0, 0, DZ1)], th > 92 ? '#1A2027' : '#404B5A', '#10151A', 2);
    if (th < 92) { g.fillStyle = '#6F7B8C'; for (const zz of [DZ0 + 0.03, DZ1 - 0.03]) for (const f of [0.25, 0.75]) { const p = PW(DA0 + (fa - DA0) * f, fb * f, zz); g.beginPath(); g.arc(p[0], p[1], 1.6, 0, 7); g.fill(); } }
    else { g.strokeStyle = '#2B343F'; g.lineWidth = 2; g.beginPath(); g.moveTo(...PW(DA0 + (fa - DA0) * 0.15, fb * 0.15, DZ0 + 0.03)); g.lineTo(...PW(fa + (DA0 - fa) * 0.1, fb * 0.9, DZ0 + 0.03)); g.lineTo(...PW(fa + (DA0 - fa) * 0.1, fb * 0.9, DZ1 - 0.03)); g.lineTo(...PW(DA0 + (fa - DA0) * 0.15, fb * 0.15, DZ1 - 0.03)); g.stroke(); }
    g.strokeStyle = '#A3ADBA'; g.lineWidth = 4; g.lineCap = 'round'; g.beginPath(); g.moveTo(...PW(fa, fb - 0.012, 0.51)); g.lineTo(...PW(fa, fb - 0.012, 0.37)); g.stroke();      // kahva
    g.lineWidth = 2.4; g.beginPath(); g.moveTo(...PW(fa, fb - 0.012, 0.51)); g.lineTo(...PW(fa, fb, 0.51)); g.moveTo(...PW(fa, fb - 0.012, 0.37)); g.lineTo(...PW(fa, fb, 0.37)); g.stroke();
    if (th < 60 && th > 3 && kf > 0.05) { g.strokeStyle = `rgba(255,170,80,${0.7 * kf})`; g.lineWidth = 3; g.beginPath(); g.moveTo(...PW(fa, fb, DZ0)); g.lineTo(...PW(fa, fb, DZ1)); g.stroke(); }
  }
  // sisään kulkeva halko: ulkopuolinen osa aukon edessä (osa aukon takana on piirretty aukon sisään)
  for (const k of [4, 3]) {
    const ta0 = k === 4 ? V.tOpenEnd : V.tLog1, tb0 = k === 4 ? V.tLog1 : V.tLog2; if (t < ta0 + 0.25 || t > tb0 + 99) continue;
    const s = V.halko(k, t); if (s.b0 == null) continue;
    let Pe = s.Pt; if (s.b0 + LL > 0) { const f = clamp((0 - s.b0) / LL, 0, 1); Pe = PW(s.a + s.da * f, 0, s.z); }
    if (s.b0 >= 0) continue;
    halko(g, (s.Pb[0] + Pe[0]) / 2, (s.Pb[1] + Pe[1]) / 2, Math.hypot(Pe[0] - s.Pb[0], Pe[1] - s.Pb[1]), 0.045 * ZP, Math.atan2(Pe[1] - s.Pb[1], Pe[0] - s.Pb[0]), -1, k, 0);
  }
  // halkopino lattialla (sisään kulkemattomat halot) ja tuohirulla; ennen lattiaa halot ovat sylissä (kantamus laskeutuu pinoksi)
  const gm = [(GE[0] + GT[0]) / 2 + 0.2 * HH, (GE[1] + GT[1]) / 2 + 0.5 * HH], uL = smooth(V.tLay - 0.4, V.tLay, t);
  const sh = t < V.tLay ? [lerp(gm[0], V.PILEc[0], uL) - V.PILEc[0], lerp(gm[1], V.PILEc[1], uL) - V.PILEc[1]] : [0, 0];
  if (t >= V.tLay) esVarjo({ x: V.PILEc[0], y: V.PILEc[1], kehys: [V.PILEc[0] - 80, V.PILEc[1] - 70, V.PILEc[0] + 90, V.PILEc[1] + 8], alfa: 0.55, leike: (q) => q.rect(-800, YW, 3600, 700) },
    (b) => { for (const k of [0, 1, 2, 3, 4]) { const s = V.halko(k, t); if (s.b0 != null) continue; b.fillRect((s.Pb[0] + s.Pt[0]) / 2 - LLpx / 2, V.PILEc[1] - 10, LLpx, 12); } });
  for (const k of [0, 1, 2, 3, 4]) {
    const s = V.halko(k, t); if (s.b0 != null) continue;
    halko(g, (s.Pb[0] + s.Pt[0]) / 2 + sh[0], (s.Pb[1] + s.Pt[1]) / 2 + sh[1], LLpx, 0.045 * ZP, Math.atan2(s.Pt[1] - s.Pb[1], s.Pt[0] - s.Pb[0]), -1, k + 1, 0);
  }
  { const tu = V.tuohi(t); if (!tu.sisalla) { g.save(); g.translate(tu.c[0] + sh[0], tu.c[1] + sh[1]); g.rotate(-0.1); tuohiRulla(g, 0); g.restore(); } }
  // tulitikkurasia: lattialla pinon vieressä (sisäkuvan alusta tPick:iin, käsi nostaa sen), sitten kädessä (etukerros hahmon jälkeen), lopuksi lattialla
  if (t >= V.tIn + 1.6 && t < V.tPick) { const bx = V.BOXPL[0] + sh[0], by = V.BOXPL[1] + sh[1]; g.fillStyle = '#C9A55A'; g.fillRect(bx - 11, by - 6, 23, 12); g.fillStyle = '#6B4A2A'; g.fillRect(bx - 11, by - 2, 23, 3); }
  if (t >= V.tF3e + 0.35) { const bx = V.BOXFL[0], by = V.BOXFL[1]; g.fillStyle = '#C9A55A'; g.fillRect(bx - 11, by - 8, 23, 12); g.fillStyle = '#6B4A2A'; g.fillRect(bx - 11, by - 4, 23, 3); }
  // tikku (kädessä, kun se on noussut rasiasta): liekki syttyy raapaisun hetkellä; ennen sitä tikku nousee rasiasta etukerroksessa (hahmon jälkeen)
  V._stkEmerge = null;
  if (stkN >= 0 && t < V.stk[stkN].rel) {
    const s = V.stk[stkN], ue = smooth(s.a, s.a + s.d, t);
    if (ue < 1) V._stkEmerge = { grip: [lerp(boxP[0] - V.dS[0] * V.LS, GE[0], ue), lerp(boxP[1] - V.dS[1] * V.LS - 4, GE[1], ue)], brn: false };
    else {
      const tip = [GE[0] + V.dS[0] * V.LS, GE[1] + V.dS[1] * V.LS], poltettu = t >= s.tf + 0.02;
      g.strokeStyle = poltettu ? '#3A2C20' : '#D9C594'; g.lineWidth = 3.2; g.lineCap = 'round'; g.beginPath(); g.moveTo(GE[0] - 4 * V.dS[0], GE[1] - 4 * V.dS[1]); g.lineTo(tip[0], tip[1]); g.stroke();
      g.fillStyle = poltettu ? '#3A2C20' : '#B0392C'; g.beginPath(); g.arc(tip[0], tip[1], 3.3, 0, 7); g.fill();
      stkFlame(tip);
    }
  }
  // hahmo
  // hahmo omalle kanvaalle: tulen vastainen puoli (selkä, reppu) tummuu etäisyyden mukaan, tulen puoli lämpenee (valo vain pesän suulta)
  cam(1.0);
  if (!IC.h || IC.h.width !== W || IC.h.height !== Hh) IC.h = new OffscreenCanvas(W, Hh);
  const hg = IC.h.getContext('2d'), hm = g.getTransform();
  hg.setTransform(1, 0, 0, 1, 0, 0); hg.clearRect(0, 0, W, Hh); hg.setTransform(hm);
  K.hahmo(hg, { x: T.x, y: T.y, korkeus: HI, suunta: T.suunta ?? 1, asento: T.pose, tuuli: 0, tuuliHelma: 0, tuuliTukka: 0, varjoAlfa: 0.1 + 0.3 * warm });
  { const q = [hm.a * MC[0] + hm.c * MC[1] + hm.e, hm.b * MC[0] + hm.d * MC[1] + hm.f], Lz = 300 * hm.a;
    hg.setTransform(1, 0, 0, 1, 0, 0); hg.globalCompositeOperation = 'source-atop';
    const sh = hg.createLinearGradient(q[0], 0, q[0] - Lz, 0); sh.addColorStop(0, 'rgba(18,26,42,0)'); sh.addColorStop(1, `rgba(18,26,42,${0.3 + 0.35 * warm})`);
    hg.fillStyle = sh; hg.fillRect(0, 0, W, Hh);
    const wm = hg.createRadialGradient(q[0], q[1], 0, q[0], q[1], 420 * hm.a); wm.addColorStop(0, `rgba(255,170,90,${0.2 * warm})`); wm.addColorStop(1, 'rgba(255,170,90,0)');
    hg.fillStyle = wm; hg.fillRect(0, 0, W, Hh); hg.globalCompositeOperation = 'source-over'; }
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(IC.h, 0, 0); g.restore();
  // etukerros: rasia kädessä (nostettu lattialta tPick, siirtyy kaukokäteen tBox) ja tikku, joka nousee rasiasta
  if (V._stkEmerge) { const e = V._stkEmerge, c = [e.grip[0] + V.dS[0] * (V.LS * 0.5 - 2), e.grip[1] + V.dS[1] * (V.LS * 0.5 - 2)]; stkLine(c, -0.12, false); }
  if (t >= V.tPick && t < V.tF3e + 0.35) {
    g.save(); g.translate(boxP[0], boxP[1]); g.rotate(-0.15); g.fillStyle = '#C9A55A'; g.fillRect(-11, -7, 23, 15); g.fillStyle = '#6B4A2A'; g.fillRect(-11, -2, 23, 4); g.fillStyle = '#E8D7A0'; g.fillRect(-11, 5, 23, 2); g.restore();
  }
  Object.assign(K.valo, v0);
  const suu = [T.x + kehoPos.suuKuva[0], T.y + kehoPos.suuKuva[1]];
  // valot: kerrotaan viileä sisäilma, lisätään lämmin pesästä ja tikusta
  g.setTransform(base);
  g.globalCompositeOperation = 'multiply';
  g.fillStyle = rgb(mix3(sisKylma, [176, 164, 158], clamp(kv * 0.8, 0, 1))); g.fillRect(-100, -100, 2200, 1300);
  g.globalCompositeOperation = 'lighter';
  const toScr = (p) => { const m = base, zz = z, X = 960 + (p[0] - cx) * zz, Y = 540 + (p[1] - cy) * zz; return [m.a * X + m.c * Y + m.e, m.b * X + m.d * Y + m.f]; };
  const glow = (p, R, col, a) => {
    if (a < 0.004) return; const q = toScr(p), rr = R * z * base.a;
    g.save(); g.setTransform(1, 0, 0, 1, 0, 0);
    const gr = g.createRadialGradient(q[0], q[1], 0, q[0], q[1], rr); gr.addColorStop(0, `rgba(${col},${a})`); gr.addColorStop(0.4, `rgba(${col},${a * 0.45})`); gr.addColorStop(1, `rgba(${col},0)`);
    g.fillStyle = gr; g.fillRect(q[0] - rr, q[1] - rr, 2 * rr, 2 * rr); g.restore();
  };
  const fl = 1 + (0.08 + 0.18 * varina) * Math.sin(phV) * Math.sin(phV * 0.37 + 1);
  glow(MC, 480 + 600 * kv, '255,140,50', 0.34 * kv * fl);
  glow(MC, 200 + 140 * kv, '255,200,120', 0.34 * kv * fl);
  glow(PW(0.28, -0.45, 0.1), 260, '255,150,64', 0.3 * kv * fl);          // hehku lattialle aukon eteen
  const puhK = smooth(V.tPuhalla + 0.5, V.tPuhalla + 1.0, t) * (1 - smooth(V.tRit - 0.2, V.tRit, t));
  glow(MC, 150 + 60 * puhK, '255,130,50', 0.5 * hiil * (1 + 1.4 * puhK * (0.6 + 0.4 * Math.sin(18 * V.puhPh.paikka(t)))) * (1 - smooth(V.tRit, V.tRit + 0.7, t)));
  glow(MC, 130, '255,170,80', 0.45 * tlk);
  if (V._tikkuP) glow(V._tikkuP, 240, '255,190,100', 0.62 * tik);
  glow(suu, 200, '255,170,80', 0.07 * kv * fl);
  g.globalCompositeOperation = 'source-over';
  cam(1.0);
  // tikun savuvana sammuessa (tikun kärki aukon suulla)
  for (const te of V.tikkuUlos) {
    const u = t - te; if (u < 0 || u > 2.2) continue;
    for (let j = 0; j < 7; j++) { const uu = u - 0.08 * j; if (uu < 0) continue; const x = HOLEP[0] + 6 * Math.sin(uu * 4 + j) + 8 * uu, y = HOLEP[1] - 50 * uu - 8 * j * 0.3, r = 3 + 7 * uu, a = 0.5 * (1 - uu / 2.2);
      g.fillStyle = `rgba(190,200,210,${a})`; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
  }
  // kipinät: tutti-isku (ballistiset, painovoima); aukosta lentää vain kipinöitä, ei liekkiä
  { const te = V.tTutti, n = 12, v = 0.8, u = t - te;
    if (u >= 0 && u <= 1.6) for (let i = 0; i < n; i++) { const hx = hash(i * 3.1 + te), hy = hash(i * 7.7 + te * 1.7);
      const x = MC[0] - 6 - (0.15 + hx * 0.85) * 150 * v * u, y = MC[1] + 10 - (60 + 140 * hy) * v * u + 0.5 * 700 * u * u;
      g.fillStyle = `rgba(255,${190 + 40 * hx},110,${(1 - u / 1.6) * 0.95})`; g.beginPath(); g.arc(x, y, 2.0, 0, 7); g.fill(); } }
  // hengityshöyry sisällä: uloshengitys per tahdin alku; katkeaa fermaatteihin; lämmetessä vähenee
  const lampenee = 1 - 0.8 * smooth(V.tRit + 3, V.tRit + 12, t);
  for (const b of V.puhut) {
    const age = t - b.t; if (age < 0 || age > 2.8) continue;
    const m = V.suu(b.t); if (!m.sis) continue;
    let kill = 1; for (const [fa] of V.kaikkiFer) if (fa > b.t && t > fa) kill = Math.min(kill, 1 - smooth(fa, fa + 0.3, t));
    const r = m.h * (0.07 + 0.42 * (1 - Math.exp(-age / 1.0))), al = b.v * 0.8 * lampenee * (1 - V.faceW(t)) * (1 - smooth(1.2, 2.8, age)) * smooth(0, 0.15, age) * kill;
    const x = m.x + m.d * m.h * (0.25 + 0.55 * age) + 0.1 * m.h * Math.sin(age * 2 + b.t), y = m.y - m.h * (0.06 + 0.22 * age);
    pehmeaPilvi(g, x, y, r * 1.5, r * 1.3, '226,236,246', al * 0.55); pehmeaPilvi(g, x - 2, y - 2, r * 0.9, r * 0.8, '246,250,255', al * 0.5);
  }
  // puhallus pesään (etäältä): ohut, suunnattu ilmavirta -> kipinät lähtevät hiilloksesta
  if (puhK > 0.01) {
    const ph2 = V.puhPh.paikka(t), p0 = [suu[0] + 0.2 * HH, suu[1] + 0.05 * HH], p1 = [MC[0] - 30, MC[1] + 26];
    g.save(); g.lineCap = 'round'; g.setLineDash([26, 40]); g.lineDashOffset = -ph2 * 140;
    for (let k = 0; k < 3; k++) { g.globalAlpha = 0.13 * puhK; g.strokeStyle = '#E4EEF6'; g.lineWidth = 1.6 - 0.3 * k; g.beginPath(); g.moveTo(p0[0], p0[1] + (k - 1) * 3); g.quadraticCurveTo((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 + (k - 1) * 5 - 4, p1[0], p1[1] + (k - 1) * 4); g.stroke(); }
    g.restore();
    for (let i = 0; i < 7; i++) {                                                                   // kipinät lähtevät hiilloksesta: ballistiset, aloitus puhalluksen vaiheesta
      const s = ((((ph2 * 0.8 + i / 7) % 1) + 1) % 1), hx = hash(i * 5.1 + 2), hy = hash(i * 8.3 + 3), u = s * 0.9;
      const x = MC[0] - 4 - (hx * 50 + 10) * u, y = MC[1] + 24 - (60 + 90 * hy) * u + 0.5 * 420 * u * u;
      g.fillStyle = `rgba(255,${185 + 50 * hx},100,${0.9 * puhK * (1 - s)})`; g.beginPath(); g.arc(x, y, 1.9, 0, 7); g.fill();
    }
  }
  // sisäänmeno: oviaukon pimeä peittää ulkokuvan, sisäkuva nousee pimeästä; ulos mennään leikkauksella iskulla (tCut), ei pyyhkäisyä
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0);
  if (mu > 0.003) { c.globalAlpha = mu; c.fillStyle = '#05070A'; c.fillRect(0, 0, W, Hh); }          // pimeä oviaukko
  if (ia > 0.003) { c.globalAlpha = ia; c.drawImage(IC.c, 0, 0); }                                  // sisäkuva nousee pimeästä
  c.restore();
}

export const { id, frag, alusta, uniformit, laatu } = kortti;
