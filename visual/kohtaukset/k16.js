// k16 "Kylmä sauna" – versio 3 (käsikirjoitus v3, K16, §3.8). Kirjasto: visual/kortti.js. Paletti ja saunan muoto K05:n talvesta (PALETIT.talvi).
// HALUAA lämmitä · TEKEE kantaa puut varovasti, raapaisee tikun (kahdesti, kumpikin sammuu), puhaltaa pesään, syöttää tulta, lämmittää käsiä, laulaa
// · ESTE tuli ei syty · TUNNE yksinäinen lämpö. Ulkokuva (talvi, K05:n sauna, piippu kylmä): hän kantaa halot jälkiään pitkin ovelle, ovi aukeaa
// (cresc_aalto_042), kamera ajaa oviaukosta sisään (sulautus oviaukon pimeässä). Sisällä sivukuva pesän ääreen; valo tulee vain ikkunasta (kylmä),
// avoimesta ovesta, tikusta ja pesän tulesta. ritardando_007: tuli syttyy; savu piipusta ja ikkunaan valo (+0..4 s, +2..6 s). tasanne_028: kamera
// vetäytyy oviaukosta ulos laajaksi: jäljet lumessa, savu, ikkunan valo, avoimesta ovesta lämmin valo.
// HUOM tuottajalle: k05.js ei exporttaa saunan piirtoa (sauna()), vain PALETIT ja teeSauna; ulkokuvan sauna on piirretty tässä K05:n muodoilla ja värein.
// VALONLÄHDE ulko: matala aurinko (SUN) saunan katon takana, valo oikealta ja takaa: varjot vasemmalle ja alas (heitto), seinät vastavalossa tummat, reunavalo katonharjalla. Hämärä: ei tähtiä (valkoiset pisteet ovat lumihiutaleita).
// VALONLÄHDE sisä: ei aurinkoa; vain pesän tuli ja tikku (MC): hahmo valaistu tulen puolelta, varjot tulesta poispäin lattialle ja penkin esineet seinälle; ennen tulta vain himmeä kylmä ikkuna- ja ovivalo (heikko varjo).
//
// ANKKURITAULUKKO (CLAUDE.md 1). liike | cue/kanava | muoto
//  KERROS 1 PULSSI JA RYTMI
//   askeleet (ulkona ja sisällä, askel per isku, jäljet lumeen)     | S.ev.iskut (kontakti iskun hetkellä)            | jatkuva vaihe, 0.45 lineaarinen + 0.55 smoothstep
//   hengityshöyry: yksi uloshengitys per tahdin alku               | S.ev.tahdin_alut; kanava kayratorvet voimana    | 2.8 s; katkeaa fermaattien alkuun 0.3 s
//   liekin ja kämmenten hankauksen vaihe                          | soitin.rytmi_tiheys (S.voima massa 1 kitka 2)    | amp: rytmi_tiheys 0.55..0.85
//   tikun raapaisu: veto taakse, isku, liekki syttyy              | fermaatti_029 alku, fermaatti_030 alku           | veto 0.4 s ennen, liekki 0.08 s
//  KERROS 2 MELODIA
//   suun aukko, kun hän laulaa (vain syttymisen jälkeen)          | soitin.kayratorvet (>0.3) + laulu_fraasit        | tasoita 0.05/0.25 s
//   katse ylös laulaessa, pää nousee                              | sama laulu + melodia_f0 (luotettavuus > 0.6)     | 0.2/0.6 s
//  KERROS 3 BASSO JA MAA
//   tuuli, lumi, savu piipusta, kaislat                           | orkesteri_aanekkyys (S.voima massa 2 kitka 1.5)  | ks. K05
//   kamera: sisäänajo, lähikuva, vetäytyminen                      | cresc_aalto_042 .. tasanne_025 (pysähtyy) .. tasanne_028 | integroitu orkesteri_aanekkyys (massa 3 kitka 1.5)
//   pesän tulen koko                                              | ritardando_007 .. tasanne_027, integroitu orkesteri | massa 3 kitka 1.5
//  KERROS 4 SOITIN
//   käyrätorvi = hänen äänensä: höyryn voima ja laulu             | soitin.kayratorvet                              | ks. yllä
//   tremolo = värinä: liekin värinä kasvaa                        | tremolo_ehdokas_010 + rytmi_tiheys               | gauss-ennakko 0.5/3 s
//   jouset/puhaltimet: puiden asettaminen                         | S.ev.aksentit (selva, jousiaksentti): e1, e2, lattialle, rasia | smoothstep, osuma aksentin hetkellä
//  KERROS 5 PITKÄT SÄVELET JA SISÄÄNTULOT
//   ovi aukeaa, kamera sisään                                      | cresc_aalto_042                                 | ovi 0.9 s, sulautus 1.1 s
//   polvistuminen pesän ääreen                                     | viimeinen sisäaskel (isku) + 0.85 s              | smoothstep
//   tikku palaa kunnes fermaatti loppuu                            | fermaatti_029 / _030 loppu (sammuu 0.4 s)        | liekki pienenee, savuvana
//   fermaatti_031: kesken teon, käsi pesässä, hengitys pysähtyy    | fermaatti_031 .. loppu                           | höyryä ei synny
//   puhallus pesään                                                | fermaatti_031 loppu .. ritardando_007             | höyryvirta, hiillos kasvaa
//   tuli syttyy, valo kasvoilla, hän vetäytyy taakse               | ritardando_007                                  | liekki 0.7 s
//   puu tulelle                                                    | cresc_aalto_045; tutti-isku (kipinät)           | smoothstep; ballistiset kipinät
//   pesän luukku raolleen                                          | jousiaksentti ritardandon aikana (517.6)         | kääntö 0.5 s
//   kämmenet suulle, uloshengitys                                  | jousiaksentti 520.4 .. 522.6 (tasanne_027 alku)  | 0.8 s
//   solmio auki (ote huiviin)                                      | jousiaksentit 527.2, 527.35                      | 0.8 s
//   kamera ulos, laaja, savu, ikkunan valo, oven valo, jäljet      | tasanne_028 ; ritardando_007 (+0..4, +2..6)      | integroitu orkesteri; smoothstep
//   (aksentti_B ja heikot soitinkanavat: ei omaa esinettä)
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT, sekoitaAsento, piirraKeho, kavely } from '../keho.js';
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
const HI = 560, HH = HI / 7.5, YF = 900, STEP_I = 2.2 * HH, XH = 1050;
const STOVE = { x: 1150, w: 290, y: 600 };
const MOUTH = { x: 1158, w: 58, y0: 632, y1: 792 };
const MC = [MOUTH.x + MOUTH.w / 2, (MOUTH.y0 + MOUTH.y1) / 2];   // pesän suun keskipiste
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
function halko(c, x, y, l, r, kulma, vari, paa) {   // pyöreä halko sivusta: kaksi sävyä, päätyrengas
  c.save(); c.translate(x, y); c.rotate(kulma);
  c.fillStyle = vari[1]; c.beginPath(); c.roundRect(-l / 2, -r, l, 2 * r, r * 0.45); c.fill();
  c.fillStyle = vari[0]; c.beginPath(); c.roundRect(-l / 2, -r, l, r * 0.95, r * 0.45); c.fill();
  if (vari[2]) { c.fillStyle = vari[2]; c.fillRect(-l / 2 + l * 0.2, -r * 0.5, l * 0.05, r * 0.5); c.fillRect(l * 0.1, -r * 0.2, l * 0.07, r * 0.5); }
  c.fillStyle = paa; c.beginPath(); c.ellipse(l / 2, 0, r * 0.38, r, 0, 0, 7); c.fill();
  c.restore();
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
    // askeleet: sisällä viimeiset kuusi iskua ennen polvistumista, ulkona kaikki sitä ennen (jatkuva kävely oven läpi)
    const iskuI = iskut.filter((x) => x > tIn + 0.9 && x <= cueT('cresc_aalto_043') - 0.6);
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
    // sisäiset tapahtumat (jousiaksentit)
    const e1 = eka(aks, tArr + 1.5), e2 = eka(aks, e1 + 1.3), eD = eka(aks, e2 + 0.9), eBox = eka(aks, eD + 0.1);
    const tStrike1 = tF1, tStrike2 = tF2;
    const tUlos = eka(aks, tF3e + 1.0);   // ei käytössä (varalla)
    const tPoke = eka(aks, 517.0), tHands = eka(aks, 520.0), tScarf = eka(aks, 527.0);
    const tTutti = (aksL.find((x) => x.soitinlaji === 'tutti-isku' && x.t > tRit) || { t: 515.74 }).t;
    const tPuhalla = tF3e;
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
      t0, t1, tIn, tF1, tF1e, tF2, tF2e, tF3, tF3e, tRit, tT28, tArr, iskuI, iskuU, xu0, xu1, xi0, e1, e2, eD, eBox, tPoke, tTutti, tHands, tScarf, tPuhalla, tTa, tT27, tLog3,
      Nu, Ni, A, F, osuus, kay, kaikkiFer,
      savu: S.voima((t) => 0.25 + A(t), { massa: 2, kitka: 1.5 }),
      vaihe: S.voima((t) => 0.15 + A(t), { massa: 1.5, kitka: 1 }),
      tuuliV: S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 }),
      varinaV: S.voima((t) => S.kanava('rytmi_tiheys', t), { massa: 1, kitka: 2 }),
      puhPh: S.voima((t) => smooth(tPuhalla, tPuhalla + 0.5, t) * (1 - smooth(tRit - 0.4, tRit, t)), { massa: 0.6, kitka: 2 }),
      laulu: tasoita((t) => Math.max(horn(t), 0.7 * fraasiOn(t)) * smooth(tRit + 2.0, tRit + 3.0, t), ta, tb, 0.05, 0.25),
      laululP: tasoita((t) => Math.max(horn(t), 0.7 * fraasiOn(t)) * smooth(tRit + 2.0, tRit + 3.0, t), ta, tb, 0.2, 0.6),
      tremKerroin: (t) => S.ennakoi([tTrem], t, { ennen: 0.5, jalkeen: 3.5, muoto: 'gauss' }),
    };
    V.varina = tasoita((t) => clamp((S.kanava('rytmi_tiheys', t) - 0.55) / 0.3, 0, 1) + 0.6 * V.tremKerroin(t), ta, tb, 0.3, 0.8);
    // höyry: yksi per tahdin alku, ei fermaatin aikana; voima kayratorvet
    V.puhut = (S.ev.tahdin_alut || []).filter((b) => b >= ta && b <= tb && !kaikkiFer.some(([a, e]) => b >= a - 0.05 && b <= e)).map((b) => ({ t: b, v: clamp(0.5 + 0.5 * clamp(kay(b) / 0.4, 0, 1), 0, 1) }));
    // tulen koko: kipinä (tikusta jäänyt), puhallus nostaa hiillosta, syttyminen ritardando_007:ssä, kasvu integroidusta äänekkyydestä
    V.hiillos = (t) => 0.1 * smooth(tF2e, tF2e + 1.0, t) + 0.28 * smooth(tPuhalla, tPuhalla + 1.0, t);
    V.tuli = (t) => {
      const ign = smooth(tRit, tRit + 0.7, t), kasvu = osuus(tRit, tT27, t);
      return Math.max(V.hiillos(t) * (1 - ign), ign * (0.4 + 0.6 * kasvu));
    };
    V.tikku = (t) => {                         // 0..1 tikun liekki: syttyy raapaisun hetkellä, palaa fermaatin loppuun, sammuu 0.4 s
      const f = (a, e) => smooth(a - 0.02, a + 0.1, t) * (1 - smooth(e - 0.35, e + 0.05, t));
      return Math.max(f(tF1, tF1e), f(tF2, tF2e));
    };
    // käsien raidat (pään mittoina, kehon origosta: x eteen, y ylös, kämmenen kulma, IK-paino, kämmenen muoto)
    const BUN = [1.1, 3.55, 60], PIL = [1.05, 1.0, 95], MI = [1.75, 2.5, 75], LEPO = [0.9, 2.05, 35];
    const cE = [0.8, 4.2, 95], cT = [1.15, 4.5, 80], cEk = [1.0, 3.15, 95], cTk = [1.3, 3.4, 80];
    const k = (t, p, w, s) => [t, p[0], p[1], p[2], w ?? 1, s ?? 2];
    V.kE = seq([
      k(t0 - 6, cE), k(tArr + 0.2, cE), k(tArr + 1.0, cEk),
      k(e1 - 1.0, BUN, 1, 2), k(e1 - 0.45, BUN, 1, 2), k(e1, MI, 1, 2), k(e1 + 0.2, MI, 1, 4), k(e1 + 0.8, BUN, 1, 3),
      k(e2 - 0.9, BUN, 1, 3), k(e2 - 0.45, BUN, 1, 2), k(e2, MI, 1, 2), k(e2 + 0.2, MI, 1, 4), k(e2 + 0.9, LEPO, 1, 1),
      k(eBox + 0.1, LEPO, 1, 1), k(eBox + 0.5, [1.55, 3.0, 70], 1, 2),                          // ote tikkuun rasiasta
      k(tStrike1 - 0.55, [1.45, 3.05, 70], 1, 2), k(tStrike1 - 0.28, [0.85, 3.15, 70], 1, 2), k(tStrike1, [1.95, 3.0, 70], 1, 2),   // veto taakse, isku
      k(tStrike1 + 0.5, [2.2, 2.6, 55], 1, 2), k(tF1e - 0.2, [2.3, 2.45, 50], 1, 2),               // tikku pesään, palaa
      k(tF1e + 0.5, [2.3, 2.45, 50], 1, 2), k(tF1e + 0.95, [1.5, 3.0, 70], 1, 2),                  // sammui; takaisin rasialle
      k(tStrike2 - 0.3, [0.85, 3.15, 70], 1, 2), k(tStrike2, [1.95, 3.0, 70], 1, 2),               // toinen isku
      k(tStrike2 + 0.5, [2.2, 2.6, 55], 1, 2), k(tF2e - 0.2, [2.3, 2.45, 50], 1, 2),
      k(tF2e + 0.5, [2.3, 2.4, 50], 1, 2), k(tF3, [2.1, 2.0, 40], 1, 1),                          // kuollut tikku roikkuu: kesken teon
      k(tF3e, [2.1, 2.0, 40], 1, 1), k(tF3e + 0.8, [1.0, 0.45, 100], 1, 5),                       // käsi lattialle tueksi, hän kumartuu puhaltamaan
      k(tRit + 0.2, [1.0, 0.45, 100], 1, 5), k(tRit + 1.0, LEPO, 1, 3),
      k(tLog3 - 0.9, PIL, 1, 2), k(tLog3 - 0.4, PIL, 1, 2), k(tLog3, MI, 1, 2), k(tLog3 + 0.2, MI, 1, 4), k(tLog3 + 0.9, [1.7, 2.7, 80], 1, 4),
      k(tTutti - 1.0, [1.7, 2.7, 80], 1, 4), k(tTutti - 0.8, PIL, 1, 2), k(tTutti - 0.3, PIL, 1, 2), k(tTutti, MI, 1, 2), k(tTutti + 0.2, MI, 1, 4), k(tTutti + 0.9, [1.7, 2.7, 80], 1, 4),
      k(tPoke - 0.6, [1.7, 2.7, 80], 1, 4), k(tPoke - 0.05, [1.95, 2.55, 70], 1, 4), k(tPoke + 0.4, [1.85, 2.55, 70], 1, 4), k(tPoke + 0.9, [1.7, 2.7, 80], 1, 4),
      k(tHands - 0.1, [1.7, 2.7, 80], 1, 4), k(tHands + 0.8, [0.9, 3.3, 75], 1, 3), k(tT27 - 0.3, [0.9, 3.3, 75], 1, 3), k(tT27 + 0.9, [1.7, 2.7, 80], 1, 4),
      k(tScarf - 0.6, [1.7, 2.7, 80], 1, 4), k(tScarf + 0.2, [0.5, 3.25, 130], 1, 2), k(tScarf + 1.0, [0.5, 3.1, 130], 1, 2), k(tScarf + 1.8, [1.7, 2.7, 80], 1, 4),
      k(tT28 + 10, [1.7, 2.7, 80], 1, 4),
    ]);
    V.kT = seq([
      k(t0 - 6, cT), k(tArr + 0.2, cT), k(tArr + 1.0, cTk),
      k(eD - 0.9, cTk, 1, 2), k(eD, [1.2, 0.95, 95], 1, 2), k(eD + 0.15, [1.2, 0.95, 95], 1, 4),    // kasa lattialle, ote auki
      k(eBox - 0.1, [1.1, 1.15, 95], 1, 2), k(eBox + 0.5, [1.55, 3.0, 70], 1, 2),                   // rasia käteen, rinnan eteen
      k(tF3e - 0.3, [1.55, 3.0, 70], 1, 2), k(tF3e + 0.6, [1.5, 0.5, 100], 1, 4),                   // rasia putoaa, käsi tueksi lattialle
      k(tRit + 0.3, [1.5, 0.5, 100], 1, 4), k(tRit + 1.3, LEPO, 1, 3),
      k(tLog3 + 0.2, [1.5, 2.6, 80], 1, 4), k(tLog3 + 1.2, [1.6, 2.9, 80], 1, 4),
      k(tHands - 0.1, [1.6, 2.9, 80], 1, 4), k(tHands + 0.8, [1.05, 3.35, 75], 1, 3), k(tT27 - 0.3, [1.05, 3.35, 75], 1, 3), k(tT27 + 0.9, [1.6, 2.9, 80], 1, 4),
      k(tT28 + 10, [1.6, 2.9, 80], 1, 4),
    ]);
    // kämmenten hankaus (lämmitellessä): vaihe rytmi_tiheydestä, amplitudi vain kun kädet ovat tulen edessä
    V.hankaus = (t) => smooth(tRit + 2.2, tRit + 3.2, t) * (1 - smooth(tTutti - 1.0, tTutti - 0.6, t)) * 1
      + smooth(tTutti + 1.0, tTutti + 1.6, t) * (1 - smooth(tPoke - 0.8, tPoke - 0.3, t))
      + smooth(tPoke + 1.1, tPoke + 1.6, t) * (1 - smooth(tHands - 0.2, tHands + 0.3, t))
      + smooth(tT27 + 0.9, tT27 + 1.5, t) * (1 - smooth(tScarf - 0.8, tScarf - 0.3, t))
      + smooth(tScarf + 1.8, tScarf + 2.4, t);
    V.lean = seq([
      [t0 - 6, 0.12], [tArr, 0.12], [tArr + 0.9, 0.22], [e1 - 0.45, 0.32], [e1, 0.4], [e2 - 0.45, 0.32], [e2, 0.42], [eD, 0.5], [eBox + 0.2, 0.3],
      [tStrike1 - 0.3, 0.3], [tStrike1 + 0.5, 0.45], [tF1e + 0.6, 0.4], [tStrike2, 0.3], [tStrike2 + 0.5, 0.46], [tF2e + 0.4, 0.42],
      [tF3 + 0.4, 0.3], [tF3e - 0.3, 0.3], [tPuhalla + 0.9, 0.85], [tRit - 0.2, 0.85], [tRit + 0.4, -0.15], [tRit + 1.4, 0.1],      // odottaa kantapäillä, kumartuu puhaltamaan, syttyy: hätkähtää taakse
      [tLog3 - 0.4, 0.4], [tLog3, 0.5], [tLog3 + 0.9, 0.1], [tTutti - 0.4, 0.4], [tTutti, 0.5], [tTutti + 0.9, 0.1],
      [tPoke - 0.2, 0.26], [tPoke + 0.5, 0.1], [tHands + 0.8, 0.0], [tT27 + 0.9, 0.08], [tScarf, 0.0], [tT28 + 10, 0.06],
    ]);
    // ilmeet (avain: aika, ilme); siirtymät vähintään 0.8 s
    const I = {
      vasy: sekoitaIlme('uupumus', 'suru', 0.35), kesk: ILMEET.paatos, turh: sekoitaIlme('uhma', 'raivo', 0.22),
      suru: sekoitaIlme('suru', 'tyhja', 0.4), puh: { ...ILMEET.lepo, luomiAukko: 0.4, kulmaSisa: 0.45, suuAukko: 0.3, suuLeveys: -0.75, suuKaari: 0.0, nyokkays: 0.3 },
      ihm: ILMEET.ihmetys, lampo: { ...ILMEET.lepo, luomiAukko: 0.42, kulmaSisa: 0.3, suuKaari: 0.32, katseY: 0.05, nyokkays: 0.1 },
    };
    const ik = [[t0 - 6, I.vasy], [tIn + 0.5, I.kesk], [tF1e, I.kesk], [tF1e + 0.9, I.turh], [tStrike2 + 0.3, I.kesk], [tF2e + 0.1, I.kesk], [tF2e + 1.0, I.turh],
      [tF3 + 0.9, I.suru], [tPuhalla + 0.1, I.suru], [tPuhalla + 0.9, I.puh], [tRit - 0.6, I.puh], [tRit + 0.3, I.ihm], [tRit + 1.1, I.ihm], [tRit + 2.0, I.lampo], [tT28 + 10, I.lampo]];
    V.ilme = (t) => {
      if (t <= ik[0][0]) return ik[0][1];
      for (let i = 0; i < ik.length - 1; i++) if (t < ik[i + 1][0]) return sekoitaIlme(ik[i][1], ik[i + 1][1], smooth(ik[i][0], ik[i + 1][0], t));
      return ik[ik.length - 1][1];
    };
    V.ovi = (t) => smooth(tIn + 0.08, tIn + 1.0, t);                    // oven aukeaminen
    V.tikkuUlos = [tF1e, tF2e];
    V.polvi = (t) => smooth(tArr + 0.04, tArr + 0.9, t);               // seisten -> polvillaan
    // siirtymät ovessa ilman kaksoiskuvaa: sisään kamera ajaa pimeään oviaukkoon, musta täyttää kuvan ja sisäkuva nousee pimeästä (silmä tottuu);
    // ulos sisäkuva sulaa oviaukon lämpimään valoon, jonka läpi ulkokuva (ajettuna oviaukkoon) avautuu. Ei ristihäivytystä kahden kuvan välillä.
    const poisKaikki = (t) => 1 - smooth(tT28 + 0.2, tT28 + 0.3, t);
    V.sisaA = (t) => smooth(tIn + 1.6, tIn + 3.0, t) * poisKaikki(t);        // sisäkuva nousee mustasta (cresc_aalto_042 + 1.6..3.0)
    V.musta = (t) => smooth(tIn + 0.5, tIn + 1.2, t) * poisKaikki(t);        // pimeä oviaukko täyttää kuvan (cresc_aalto_042 + 0.5..1.2)
    V.oviValo = (t) => smooth(tT28 - 0.6, tT28 + 0.2, t) * (1 - smooth(tT28 + 0.5, tT28 + 1.5, t));   // lämmin oviaukko (tasanne_028)
    // vartalon vaihtelu tekojen mukaan (kaikki sidottu cueihin)
    V.wH = (t) => 0.8 * smooth(tF2e + 0.2, tF2e + 1.2, t) * (1 - smooth(tF3e - 0.2, tF3e + 0.8, t))      // fermaatti_030 loppu .. 031: istahtaa kantapäille odottamaan
      + 0.6 * smooth(tLog3 + 1.4, tLog3 + 2.6, t) * (1 - smooth(tTutti - 1.6, tTutti - 0.8, t));         // lämmittelee kantapäillä (cresc_aalto_045 + 1.4 .. tutti-isku)
    V.wK = (t) => 0.3 * smooth(tF3e + 0.1, tF3e + 0.9, t) * (1 - smooth(tRit - 0.3, tRit + 0.3, t));   // kumartuu puhaltamaan, pää pesän tasolla (fermaatti_031 loppu .. ritardando_007)
    V.startle = (t) => smooth(tRit - 0.05, tRit + 0.3, t) * (1 - smooth(tRit + 0.6, tRit + 1.8, t));    // hätkähtää taaksepäin kun tuli syttyy (ritardando_007)
    V.wS = (t) => smooth(tPoke + 0.9, tPoke + 2.1, t);                                                  // istuu lattialle tulen eteen (jousiaksentti 517.x + 1.0..2.6)
    V.jann = (t) => smooth(tIn + 2, tIn + 4, t) * (1 - smooth(tRit + 1.0, tRit + 3.5, t)) - 0.3 * smooth(tPoke + 1.5, tPoke + 3.5, t);   // hartioiden jännitys -> laskevat
    // kamera sisällä: laaja -> lähikuva (pysähtyy tasanne_025) -> hitaasti taaksepäin tulen kasvaessa -> ulos tasanne_028
    V.zI = (t) => {
      let z = lerp(1.0, 1.9, Math.pow(osuus(tArr - 0.5, tTa, t), 0.5));
      if (t > tTa) z = 1.9 * (1 + 0.03 * osuus(tTa, tRit, t)) * lerp(1, 0.86, osuus(tRit, tT27, t));
      if (t > tT28 - 0.2) z *= lerp(1, 0.6, osuus(tT28 - 0.2, t1, t));
      return z;
    };
    V.cI = (t) => {
      const e = Math.pow(osuus(tArr - 0.5, tTa, t), 0.5);
      let x = lerp(960, 1080, e), y = lerp(540, 690, e);
      if (t > tRit) { const g = osuus(tRit, tT27, t); x = lerp(x, 1060, g); y = lerp(y, 650, g); }
      return [x, y];
    };
    // välimuisti: suun paikka (px) ajanhetkellä, tarvitaan höyryn syntypaikkaan (puhdas aikafunktio, välimuisti vain nopeuttaa)
    const cache = new Map();
    V.suu = (t) => {
      const q = Math.round(t * 30);
      if (cache.has(q)) return cache.get(q);
      const tt = q / 30, sis = tt > tIn + 1.3, T = V.hahmo(tt), kk = kehoK(T.h, 1, T.pose), r = { x: T.x + kk.suuKuva[0], y: T.y + kk.suuKuva[1], sis, h: T.h / 7.5 };
      cache.set(q, r); return r;
    };
    // hahmon tila: ulko (kävely haloilla), sisä (kävely, polvistuminen, työ)
    const ilmeNyt = (t, lauluOsa) => {
      const il = { ...V.ilme(t) };
      const l = V.laulu(t);
      il.suuAukko = (il.suuAukko || 0) + 0.8 * l * (0.75 + 0.25 * clamp((S.kanava('melodia_f0', t) - 55) / 6, 0, 1));
      il.luomiAukko = (il.luomiAukko ?? 0.5) + 0.0;
      il.katseY = (il.katseY || 0) - 0.35 * V.laululP(t);
      return il;
    };
    V.hahmoU = (t) => {                    // ulko
      {
        const N = Nu(t), x = xu0 + STEP_U * N;
        const kav = kavely(0.5 * N);
        const ovi = smooth(tIn - 0.5, tIn + 0.15, t) * (1 - smooth(tIn + 0.4, tIn + 1.2, t));   // olkapään työntö oveen
        const pose = { ...kav, kaanto: 0.62, talvi: TALVI, s1: kav.s1 + 9 + 6 * ovi, s2: kav.s2 + 8 + 4 * ovi, kaula: kav.kaula + 5, paa: kav.paa + 7,
          ikE: [cE[0], cE[1], cE[2], 1], ikT: [cT[0], cT[1], cT[2], 1], kE: 2, kT: 2, ilme: ilmeNyt(t) };
        return { x, y: YG, h: HU, pose };
      }
    };
    V.hahmoI = (t) => {                    // sisä
      const N = Ni(t), x = xi0 + STEP_I * N, kn = V.polvi(t);
      const walk = { ...kavely(0.5 * N), kaanto: 0.62, talvi: TALVI };
      const kneel = { ...ASENNOT.polvillaan, kaanto: 0.62, talvi: TALVI, istuinLaji: 'ei' };
      const heel = { ...ASENNOT.kantapailla, kaanto: 0.62, talvi: TALVI, istuinLaji: 'ei' }, bend = { ...ASENNOT.kumartuu, kaanto: 0.62, talvi: TALVI, istuinLaji: 'ei' }, sit = { ...ASENNOT.laulaa, lx: -0.55, ly: 0.62, s1: 8, s2: 14, kaula: 14, paa: 8, olat: 0, kallistus: 0, istuin: 0, kaanto: 0.62, talvi: TALVI, istuinLaji: 'ei', jE: ASENNOT.laulaa.jE, jT: ASENNOT.laulaa.jT };
      let b = sekoitaAsento(walk, kneel, kn); b = sekoitaAsento(b, heel, V.wH(t)); b = sekoitaAsento(b, bend, V.wK(t)); { const u = V.wS(t), hw = 0.9 * smooth(0, 0.5, u) * (1 - smooth(0.5, 1, u)); b = sekoitaAsento(sekoitaAsento(b, heel, hw), sit, smooth(0.5, 1, u)); }
      const l = V.lean(t), lu = V.laulu(t), lp = V.laululP(t), st = V.startle(t);
      const ke = V.kE(t), kt = V.kT(t), hk = V.hankaus(t) * (1 - smooth(tT28 - 0.5, tT28, t));
      const ph = 16 * V.varinaV.paikka(t);
      const hx = 0.1 * hk * Math.sin(ph), hy = 0.04 * hk * Math.cos(ph);
      const pose = { ...b, talvi: TALVI, olat: (b.olat || 0) + 0.25 * V.jann(t), s1: b.s1 + 30 * l - 18 * st, s2: b.s2 + 42 * l - 24 * st, kaula: b.kaula + 20 * l - 8 * lp - 10 * st, paa: b.paa + 12 * l - 16 * lp - 14 * st, lx: b.lx - 0.35 * l * kn - 0.4 * st - 3.0 * V.wK(t),
        ikE: [ke[0] + hx, ke[1] + hy, ke[2], ke[3]], ikT: [kt[0] - hx, kt[1] - hy, kt[2], kt[3]], kE: ke[4], kT: kt[4], ilme: ilmeNyt(t) };
      return { x, y: YF, h: HI, pose };
    };
    V.hahmo = (t) => (t > tIn + 1.3 ? V.hahmoI(t) : V.hahmoU(t));
    return V;
  },

  kamera(t, S, V) {
    // ulko: seuraa häntä ovelle; cresc_aalto_042: ajo pimeään oviaukkoon (musta täyttää kuvan); tasanne_028: oviaukon lämpimästä valosta vetäytyy ulos laajaksi
    const ZD = 24, dX = OVI.x + OVI.w * 0.5;
    const e0 = V.osuus(V.t0, V.tIn, t);
    let zoom = lerp(1.0, 1.12, e0), x = lerp(720, 900, e0), y = 560;
    if (t > V.tIn) { const k = smooth(0, 1, V.osuus(V.tIn, V.tIn + 1.5, t)); zoom = Math.exp(lerp(Math.log(1.12), Math.log(ZD), k)); x = lerp(900, dX, k); y = lerp(560, 680, k); }
    if (t > V.tT28) {                                   // ulko palaa näkyviin vasta, kun sisäkuva ja lämmin valo ovat täysin peittäneet kuvan (tT28 + 0.3)
      const e3 = smooth(0, 1, V.osuus(V.tT28 + 0.5, V.t1 - 1.5, t));
      zoom = Math.exp(lerp(Math.log(9), Math.log(1.0), e3)); x = lerp(dX, 1400, e3); y = lerp(680, 520, e3);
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
      c.fillStyle = '#55463A'; c.fillRect(70, YG - 120, 8, 120); c.fillRect(250, YG - 120, 8, 120);
      for (let r = 0; r < 4; r++) for (let q = 0; q < 6; q++) { const hh = hash(r * 7 + q * 3.1); if (r === 3 && q > 3) continue;
        c.fillStyle = hh > 0.5 ? '#CFC6B2' : '#8A7154'; c.beginPath(); c.ellipse(96 + q * 26, YG - 14 - r * 24, 11, 11, 0, 0, 7); c.fill(); c.fillStyle = '#E8DFC9'; c.beginPath(); c.ellipse(96 + q * 26, YG - 14 - r * 24, 5, 5, 0, 0, 7); c.fill(); }
      c.fillStyle = '#EEF4F8'; c.fillRect(64, YG - 134, 200, 14); c.fillStyle = '#B5C7D8'; c.fillRect(64, YG - 124, 200, 3);
      // sauna: päätyseinä (varjo), pitkä seinä, katto, piippu, ikkuna, ovi
      const { g0, g1, katto, seina } = SAUNA_X;
      c.fillStyle = P.saunaV; c.fillRect(g0, seina, g1 - g0, YG - seina);
      c.beginPath(); c.moveTo(g0, seina); c.lineTo(g1, seina - 40); c.lineTo(g1, seina); c.closePath(); c.fillStyle = P.saunaV; c.fill();
      c.fillStyle = P.sauna; c.fillRect(g1, seina, 1500, YG - seina);
      c.fillStyle = P.saunaV; for (let i = 1; i < 6; i++) c.fillRect(g1, seina + i * (YG - seina) / 6, 1500, 2.5);
      for (let i = 1; i < 6; i++) c.fillRect(g0, seina + i * (YG - seina) / 6, g1 - g0, 2);
      c.fillStyle = P.katto; c.beginPath(); c.moveTo(g0 - 22, seina + 6); c.lineTo(g1 - 20, katto + 6); c.lineTo(g1 + 1500, katto + 6); c.lineTo(g1 + 1500, seina + 6); c.closePath(); c.fill();
      c.fillStyle = P.kattoV; c.beginPath(); c.moveTo(g0 - 22, seina + 6); c.lineTo(g1 - 20, katto + 6); c.lineTo(g1 - 20, katto + 22); c.lineTo(g0 - 22, seina + 22); c.closePath(); c.fill();
      c.fillRect(g1 - 20, seina - 8, 1500, 14);
      c.fillStyle = P.saunaV; c.fillRect(1700, katto - 88, 34, 100); c.fillStyle = P.katto; c.fillRect(1696, katto - 96, 42, 12);
      // vastavalo: aurinko on rakennuksen takana, joten seinät ovat varjossa (sininen tummennus, räystään alla tummin), ohut reunavalo katonharjalla auringon kohdalla
      c.fillStyle = 'rgba(28,44,72,0.4)'; c.fillRect(g0, seina + 6, g1 - g0, YG - seina - 6); c.fillRect(g1, seina + 6, 1500, YG - seina - 6);
      { const ga = c.createLinearGradient(0, seina, 0, seina + 70); ga.addColorStop(0, 'rgba(18,30,52,0.5)'); ga.addColorStop(1, 'rgba(18,30,52,0)'); c.fillStyle = ga; c.fillRect(g0, seina + 6, g1 - g0 + 1500, 70);
        const rg = c.createLinearGradient(SUN.x - 520, 0, SUN.x + 520, 0); rg.addColorStop(0, 'rgba(255,226,170,0)'); rg.addColorStop(0.5, 'rgba(255,232,180,0.95)'); rg.addColorStop(1, 'rgba(255,226,170,0)');
        c.strokeStyle = rg; c.lineWidth = 3; c.beginPath(); c.moveTo(g0 - 22, seina + 6); c.lineTo(g1 - 20, katto + 6); c.lineTo(g1 + 1500, katto + 6); c.stroke(); }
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
        b.beginPath(); b.moveTo(g0 - 22, seina + 6); b.lineTo(g1 - 20, katto + 6); b.lineTo(g1 + 1500, katto + 6); b.lineTo(g1 + 1500, YG); b.lineTo(g0, YG); b.closePath(); b.fill(); b.fillRect(1700, katto - 88, 34, 100);
      });
      K.heittoVarjo(c, { x: 160, y: YG, kehys: [60, YG - 140, 270, YG], voima: 0.7, leike: lumi }, (b) => { b.fillRect(70, YG - 120, 8, 120); b.fillRect(250, YG - 120, 8, 120); b.fillRect(64, YG - 134, 200, 14); b.fillRect(80, YG - 120, 170, 120); });
      c.save(); c.globalCompositeOperation = 'lighter';
      if (ovi > 0.05 && tuli > 0.02) { c.save(); c.globalAlpha = 0.3 * tuli * ovi; c.fillStyle = '#F5A850'; c.beginPath(); c.moveTo(dx, YG - 2); c.lineTo(dx + dw * 0.6, YG - 2); c.lineTo(dx - 150, YG + 44); c.lineTo(dx - 420, YG + 44); c.closePath(); c.fill(); c.restore(); }
      if (ovi > 0.05 && tuli > 0.02) { const g = c.createRadialGradient(dx - 20, YG + 6, 2, dx - 20, YG + 6, 300); g.addColorStop(0, `rgba(255,170,70,${0.55 * tuli * ovi})`); g.addColorStop(1, 'rgba(255,170,70,0)'); c.fillStyle = g; c.save(); c.translate(dx - 20, YG + 6); c.scale(1, 0.18); c.translate(-(dx - 20), -(YG + 6)); c.fillRect(dx - 330, YG - 300, 660, 600); c.restore(); }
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
      // savu piipusta (K05:n savuLiike)
      { const sx = 1717, sy = katto - 98, phS = V.savu.paikka(t), cv = hexRgb(P.savu).join(','), cs = hexRgb(P.savuV).join(',');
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
      // halot sylissä
      const kk = kehoK(HU, 1, TT.pose), E = kk.otteet.E, Tt = kk.otteet.T;
      const bx = TT.x + (E[0] + Tt[0]) / 2 + 0.25 * HE, by = TT.y + (E[1] + Tt[1]) / 2 - 0.1 * HE;
      for (let i = 0; i < 4; i++) halko(c, bx + (i % 2 ? 4 : -3), by - 0.34 * HE * i + 0.45 * HE, 1.7 * HE, 0.2 * HE, -0.12 + 0.05 * i, hash(i * 3.3) > 0.5 ? ['#E6DECB', '#B9B19F', '#38332E'] : ['#9A7B58', '#6E563C', null], '#CDBB95');
      c.restore();
    });
    // hengityshöyry ulkona
    K.taso(1, (c) => {
      for (const b of V.puhut) {
        const age = t - b.t; if (age < 0 || age > 2.8 || b.t > V.tIn + 1.2) continue;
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
    const ia = V.sisaA(t), mu = V.musta(t), ov = V.oviValo(t);
    if (ia > 0.003 || mu > 0.003 || ov > 0.003) {
      if (!K._sisaPatch) { const n0 = K.nakyy; K.nakyy = (D) => D === ICD || n0(D); K._sisaPatch = true; }
      K.maailma(ICD, (c) => piirraSisa(c, K, t, S, V, ia, tuli, mu, ov));
    }
  },
  laatu: { vinjetti: 0.2 },
});

// ------------------------------------------------------------------------------------------------------------------------------
function piirraSisa(c, K, t, S, V, ia, tuli, mu, ov) {
  const base = c.getTransform(), W = c.canvas.width, Hh = c.canvas.height;
  if (!IC.c || IC.c.width !== W || IC.c.height !== Hh) IC.c = new OffscreenCanvas(W, Hh);
  const g = IC.c.getContext('2d');
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, Hh);
  const z = V.zI(t), [cx, cy] = V.cI(t);
  const cam = (f) => { g.setTransform(base); g.translate(960, 540); const zf = 1 + (z - 1) * f; g.scale(zf, zf); g.translate(-(960 + (cx - 960) * f), -(540 + (cy - 540) * f)); };
  const tik = V.tikku(t), hiil = V.hiillos(t), tulenKoko = tuli;
  const varina = V.varina(t), phV = 18 * V.varinaV.paikka(t);
  const sisKylma = [178, 188, 208];
  // valo sisällä (13b): lähde on pesän tuli ja tikku (MC). Kohti = hahmosta tuleen (oikealle), heitto = tulesta poispäin (vasemmalle lattialle).
  // Varjon vahvuus kasvaa lämmönlähteen mukana; ennen tulta vain heikko, hajanainen kylmä ikkuna- ja ovivalo.
  const kl = clamp(tuli, 0, 1), kv = Math.min(kl, 0.72);   // kl: liekin koko; kv: valon määrä (ei ylivalotusta)
  const warm = clamp(kv * 1.3 + tik * 1.1, 0, 1);
  const T = V.hahmoI(t);
  const v0 = { ...K.valo };
  K.valo.kohti = [0.97, -0.12]; K.valo.vari = rgb(mix3([205, 224, 242], [255, 188, 112], clamp(kv * 1.2 + tik, 0, 1))); K.valo.varjo = '#16202E';
  K.valo.savy = 0.12 + 0.2 * clamp(kv + tik * 0.6, 0, 1); K.valo.reuna = 0.4 + 0.4 * clamp(kv + tik * 0.6, 0, 1); K.valo.heitto = [-0.85, 0.06];
  const heittoPois = (x) => [0.85 * (x < MC[0] ? -1 : 1), 0.06];   // varjo aina pesästä poispäin
  const esVarjo = (o, piirra) => { const h0 = K.valo.heitto; K.valo.heitto = heittoPois(o.x); K.heittoVarjo(g, { ...o, voima: (o.voima ?? 1) * (0.2 + 0.8 * warm) }, piirra); K.valo.heitto = h0; };
  // --- taustataso (parallaksi 0.78): seinä, ikkuna, penkit, ovi ---
  cam(0.78);
  g.fillStyle = '#586B80'; g.fillRect(-800, -600, 3600, 1700);
  for (let i = 0; i < 20; i++) { g.fillStyle = i % 2 ? '#516377' : '#5C6F85'; g.fillRect(-800, -300 + i * 64, 3600, 62); g.fillStyle = '#34414F'; g.fillRect(-800, -300 + i * 64 + 61, 3600, 3); }
  // ikkuna (kylmä päivänvalo)
  g.fillStyle = '#2A2118'; g.fillRect(1486, 236, 204, 184); g.fillStyle = '#A9C1D8'; g.fillRect(1498, 248, 180, 160);
  g.fillStyle = '#2A2118'; g.fillRect(1584, 248, 8, 160); g.fillRect(1498, 322, 180, 8);
  g.strokeStyle = 'rgba(255,255,255,0.55)'; g.lineWidth = 2; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(1498 + 4 + i * 14, 408); g.quadraticCurveTo(1504 + i * 14, 380, 1500 + i * 30, 352 - i * 8); g.stroke(); }
  // lauteet
  g.fillStyle = '#8A7058'; g.fillRect(1400, 540, 800, 22); g.fillStyle = '#6A5441'; g.fillRect(1400, 562, 800, 14); g.fillRect(1440, 576, 14, 200); g.fillRect(2000, 576, 14, 200);
  g.fillStyle = '#8A7058'; g.fillRect(1350, 740, 850, 20); g.fillStyle = '#6A5441'; g.fillRect(1350, 760, 850, 12); g.fillRect(1390, 772, 14, 130);
  // sanko ja kauha (varjo seinälle pesästä poispäin, oikealle; vain kun tuli valaisee)
  esVarjo({ x: 1808, y: 740, kehys: [1740, 600, 1960, 760], alfa: 0.45 }, (b) => { b.fillRect(1760, 672, 96, 68); b.fillRect(1880, 706, 5, 36); b.fillRect(1873, 700, 20, 8); });
  g.fillStyle = '#6A5037'; g.fillRect(1760, 672, 96, 68); g.fillStyle = '#4C3A29'; g.fillRect(1760, 700, 96, 6); g.fillRect(1760, 724, 96, 6);
  g.strokeStyle = '#2A2118'; g.lineWidth = 3; g.beginPath(); g.moveTo(1766, 672); g.quadraticCurveTo(1808, 640, 1850, 672); g.stroke();
  g.fillStyle = '#8A7050'; g.fillRect(1880, 706, 5, 36); g.fillRect(1873, 700, 20, 8);
  // lattia (perspektiivi: lankut) ja valolaikut
  cam(1.0);
  g.fillStyle = '#6A5A4A'; g.fillRect(-800, YF, 3600, 700);
  for (let i = -6; i < 24; i++) { g.fillStyle = '#4A3E33'; g.fillRect(i * 150, YF, 3, 700); }
  g.fillStyle = '#2E2620'; g.fillRect(-800, YF, 3600, 8);
  g.fillStyle = '#7F97AF'; g.globalAlpha = 0.5;   // avoimen oven valolaikku lattialla
  g.beginPath(); g.moveTo(-30, YF); g.lineTo(240, YF); g.lineTo(520, YF + 150); g.lineTo(-300, YF + 150); g.closePath(); g.fill();
  g.fillStyle = '#9DB6CF'; g.globalAlpha = 0.28;    // ikkunan valolaikku penkille
  g.beginPath(); g.moveTo(1560, 420); g.lineTo(1800, 540); g.lineTo(1960, 740); g.lineTo(1620, 740); g.closePath(); g.fill(); g.globalAlpha = 1;
  // ovi (avoin, takana lumi päivänvalossa)
  g.fillStyle = '#2A2118'; g.fillRect(40, 350, 20, 550); g.fillRect(252, 350, 20, 550); g.fillRect(40, 340, 232, 20);
  g.fillStyle = '#B7CADB'; g.fillRect(60, 360, 192, 540);
  g.fillStyle = '#E9F0F4'; g.fillRect(60, 760, 192, 140); g.fillStyle = '#6E8499'; g.fillRect(60, 560, 192, 200); g.globalAlpha = 0.5; g.fillStyle = '#486078'; for (let i = 0; i < 6; i++) g.fillRect(60 + 12 + i * 30, 530 + (i % 3) * 25, 12, 230); g.globalAlpha = 1;
  // kiuas: runko, kivet, piippu, pesän aukko (vasen kylki), luukku
  const SX = STOVE.x, SY = STOVE.y;
  g.fillStyle = '#2A333E'; g.fillRect(1196 + 30, -200, 34, SY + 10);      // piippu
  g.fillStyle = '#3B4654'; g.fillRect(SX, SY, STOVE.w, YF - SY); g.fillStyle = '#2B3541'; g.fillRect(SX, SY, 76, YF - SY);   // vasen kylki tummempi, pesä siinä
  g.fillStyle = '#4A5766'; g.fillRect(SX + 76, SY + 14, STOVE.w - 76, 5); g.fillRect(SX + 76, YF - 40, STOVE.w - 76, 5);
  for (let i = 0; i < 16; i++) {                      // kiuaskivet: matala kumpu, särmikkäät kivet
    const hs = hash(i * 3.7 + 1), hw = hash(i * 5.3 + 2), x = SX + 22 + (STOVE.w - 44) * ((i * 0.618) % 1), edge = Math.sin(Math.PI * clamp((x - SX) / STOVE.w, 0, 1));
    const y = SY - 2 - (8 + 34 * edge) * (0.35 + 0.65 * hs), rx = 20 + 10 * hw, ry = 11 + 5 * hs;
    g.fillStyle = ['#59626D', '#48515C', '#6C757F'][i % 3]; g.beginPath(); g.moveTo(x - rx, y + ry * 0.4); g.lineTo(x - rx * 0.5, y - ry); g.lineTo(x + rx * 0.4, y - ry * 0.9); g.lineTo(x + rx, y + ry * 0.2); g.lineTo(x + rx * 0.6, y + ry); g.lineTo(x - rx * 0.7, y + ry); g.closePath(); g.fill();
  }
  g.fillStyle = '#4A5766'; g.fillRect(SX + 76, YF - 120, STOVE.w - 76, 4); g.fillStyle = '#2B3541'; g.fillRect(SX + 100, YF - 100, 120, 80); g.fillStyle = '#3B4654'; g.fillRect(SX + 104, YF - 96, 112, 72);
  g.fillStyle = '#586374'; g.fillRect(SX + 205, YF - 66, 8, 22);
  g.fillStyle = '#2B3541'; g.fillRect(SX - 6, YF - 14, STOVE.w + 12, 14);
  // pesän sisus
  g.save(); g.beginPath(); g.roundRect(MOUTH.x, MOUTH.y0, MOUTH.w, MOUTH.y1 - MOUTH.y0, 26); g.clip();
  g.fillStyle = '#0A0D12'; g.fillRect(MOUTH.x, MOUTH.y0, MOUTH.w, MOUTH.y1 - MOUTH.y0);
  // tuohi ja halot sisällä (kun asetettu)
  const kaari = (x, y) => ({ x, y });
  if (t >= V.e1) { g.fillStyle = '#E8DCC0'; g.beginPath(); g.ellipse(MC[0] + 4, MOUTH.y1 - 26, 22, 12, 0.1, 0, 7); g.fill(); g.strokeStyle = '#8D7B5A'; g.lineWidth = 2; g.beginPath(); g.ellipse(MC[0] + 4, MOUTH.y1 - 26, 12, 6, 0.1, 0, 7); g.stroke(); }
  if (t >= V.e2) halko(g, MC[0] + 2, MOUTH.y1 - 52, 70, 13, -0.12, ['#E6DECB', '#B9B19F', '#38332E'], '#CDBB95');
  if (t >= V.tLog3) halko(g, MC[0] - 2, MOUTH.y1 - 78, 66, 12, 0.1, ['#9A7B58', '#6E563C', null], '#CDBB95');
  if (t >= V.tTutti) halko(g, MC[0] + 3, MOUTH.y1 - 104, 70, 14, -0.06, ['#E6DECB', '#B9B19F', '#38332E'], '#CDBB95');
  g.restore();
  // pesän luukku: lehti kääntyy saranasta (vasen reuna); levossa auki (kapea), raolleen jousiaksentissa
  const th = lerp(82, 60, smooth(V.tPoke - 0.1, V.tPoke + 0.5, t)), lw = MOUTH.w * Math.cos(th * Math.PI / 180);
  g.fillStyle = '#12171D'; g.fillRect(MOUTH.x - 4, MOUTH.y0 - 4, 4, MOUTH.y1 - MOUTH.y0 + 8);
  // lattialla: halkopino (kasa lattialle eD:ssä) ja tulitikkurasia
  const pinoN = t < V.eD ? 0 : 3 - (t >= V.tLog3 ? 1 : 0) - (t >= V.tTutti ? 1 : 0);
  const pxl = XH + 1.15 * HH, pyl = YF - 0.22 * HH;
  const pino = (gg) => { for (let i = 0; i < pinoN; i++) halko(gg, pxl + 12 * (i % 2 ? 1 : -1) + 6, pyl - 17 * (i === 2 ? 1.9 : i % 2 ? 0 : 0.1), 66, 12, i * 0.06 - 0.05, ['#E6DECB', '#B9B19F', '#38332E'], '#CDBB95'); };
  if (pinoN > 0) esVarjo({ x: pxl, y: YF, kehys: [pxl - 60, pyl - 60, pxl + 60, YF], alfa: 0.55, leike: (cc) => cc.rect(-800, YF - 4, 3600, 700) }, pino);
  if (t >= V.tF3e + 0.4) esVarjo({ x: XH + 2.3 * HH + 12, y: YF + 4, kehys: [XH + 2.3 * HH - 6, YF - 14, XH + 2.3 * HH + 40, YF + 6], alfa: 0.5, leike: (cc) => cc.rect(-800, YF - 4, 3600, 700) }, (b) => b.fillRect(XH + 2.3 * HH, YF - 8, 24, 12));
  for (let i = 0; i < pinoN; i++) halko(g, pxl + 12 * (i % 2 ? 1 : -1) + 6, pyl - 17 * (i === 2 ? 1.9 : i % 2 ? 0 : 0.1), 66, 12, i * 0.06 - 0.05, i % 2 ? ['#9A7B58', '#6E563C', null] : ['#E6DECB', '#B9B19F', '#38332E'], '#CDBB95');
  // hahmo
  // hahmo omalle kanvaalle: tulen vastainen puoli (selkä, reppu) tummuu etäisyyden mukaan, tulen puoli lämpenee (valo vain pesän suulta)
  cam(1.0);
  if (!IC.h || IC.h.width !== W || IC.h.height !== Hh) IC.h = new OffscreenCanvas(W, Hh);
  const hg = IC.h.getContext('2d'), hm = g.getTransform();
  hg.setTransform(1, 0, 0, 1, 0, 0); hg.clearRect(0, 0, W, Hh); hg.setTransform(hm);
  K.hahmo(hg, { x: T.x, y: T.y, korkeus: HI, suunta: 1, asento: T.pose, tuuli: 0, tuuliHelma: 0, tuuliTukka: 0, varjoAlfa: 0.1 + 0.3 * warm });
  { const q = [hm.a * MC[0] + hm.c * MC[1] + hm.e, hm.b * MC[0] + hm.d * MC[1] + hm.f], Lz = 300 * hm.a;
    hg.setTransform(1, 0, 0, 1, 0, 0); hg.globalCompositeOperation = 'source-atop';
    const sh = hg.createLinearGradient(q[0], 0, q[0] - Lz, 0); sh.addColorStop(0, 'rgba(18,26,42,0)'); sh.addColorStop(1, `rgba(18,26,42,${0.3 + 0.35 * warm})`);
    hg.fillStyle = sh; hg.fillRect(0, 0, W, Hh);
    const wm = hg.createRadialGradient(q[0], q[1], 0, q[0], q[1], 420 * hm.a); wm.addColorStop(0, `rgba(255,170,90,${0.2 * warm})`); wm.addColorStop(1, 'rgba(255,170,90,0)');
    hg.fillStyle = wm; hg.fillRect(0, 0, W, Hh); hg.globalCompositeOperation = 'source-over'; }
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(IC.h, 0, 0); g.restore();
  Object.assign(K.valo, v0);
  const kk = kehoK(HI, 1, T.pose), GE = [T.x + kk.otteet.E[0], T.y + kk.otteet.E[1]], GT = [T.x + kk.otteet.T[0], T.y + kk.otteet.T[1]];
  const suu = [T.x + kk.suuKuva[0], T.y + kk.suuKuva[1]];
  // kantamus (halot kainalossa): määrä vähenee e1, e2, eD
  const bunN = t < V.e1 ? 5 : t < V.e2 ? 4 : t < V.eD ? 3 : 0;
  const bcx = (GE[0] + GT[0]) / 2 + 0.2 * HH, bcy = (GE[1] + GT[1]) / 2 + 0.1 * HH;
  for (let i = 0; i < bunN; i++) halko(g, bcx + (i % 2 ? 6 : -4), bcy + 0.3 * HH - 0.32 * HH * i * 0.9, 1.7 * HH, 0.2 * HH, -0.1 + 0.04 * i, i % 2 ? ['#9A7B58', '#6E563C', null] : ['#E6DECB', '#B9B19F', '#38332E'], '#CDBB95');
  // halo kädessä (kun tuodaan pesään): near hand ote
  const kantoE = (t >= V.e1 - 0.45 && t < V.e1 + 0.2) || (t >= V.e2 - 0.45 && t < V.e2 + 0.2);
  if (kantoE) halko(g, GE[0] + 0.4 * HH, GE[1] - 0.05 * HH, 1.05 * HH, 0.13 * HH, -0.05, t < V.e2 - 0.3 ? ['#E8DCC0', '#BFB190', null] : ['#E6DECB', '#B9B19F', '#38332E'], '#CDBB95');
  if (t >= V.eBox + 0.1 && t < V.tF3e + 0.4) {       // rasia kaukokädessä
    g.save(); g.translate(GT[0], GT[1]); g.fillStyle = '#C9A55A'; g.fillRect(-9, -7, 24, 14); g.fillStyle = '#6B4A2A'; g.fillRect(-9, -2, 24, 4); g.fillStyle = '#8A6A3A'; g.fillRect(-9, 5, 24, 2); g.restore();
  } else if (t < V.eBox + 0.1 && t >= V.eD) { g.fillStyle = '#C9A55A'; g.fillRect(pxl + 10, pyl - 3 * HH * 0.0 - 52, 24, 12); g.fillStyle = '#6B4A2A'; g.fillRect(pxl + 10, pyl - 48, 24, 3); }
  else if (t >= V.tF3e + 0.4) { g.fillStyle = '#C9A55A'; g.fillRect(XH + 2.3 * HH, YF - 8, 24, 12); }
  // tikku (kädessä) ja sen liekki
  const tikkuNak = (t >= V.eBox + 0.35 && t < V.tF1e + 0.6) || (t >= V.tF1e + 0.95 && t < V.tF2e + 0.6);
  const tPos = [GE[0] + 0.1 * HH, GE[1] - 0.05 * HH];
  if (tikkuNak) {
    const dir = [Math.cos(-0.5), Math.sin(-0.5)];
    g.strokeStyle = tik > 0.01 && t < V.tF2e + 0.4 ? '#3A2C20' : '#D9C594'; g.lineWidth = 3.2; g.lineCap = 'round'; g.beginPath(); g.moveTo(tPos[0], tPos[1]); g.lineTo(tPos[0] + dir[0] * 0.55 * HH, tPos[1] + dir[1] * 0.55 * HH); g.stroke();
    g.fillStyle = '#3A2C20'; g.beginPath(); g.arc(tPos[0] + dir[0] * 0.55 * HH, tPos[1] + dir[1] * 0.55 * HH, 4.2, 0, 7); g.fill();
    V._tikkuP = [tPos[0] + dir[0] * 0.55 * HH, tPos[1] + dir[1] * 0.55 * HH];
  } else V._tikkuP = null;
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
  const puhK = smooth(V.tPuhalla, V.tPuhalla + 0.5, t) * (1 - smooth(V.tRit - 0.4, V.tRit, t));
  glow(MC, 150 + 60 * puhK, '255,130,50', 0.5 * hiil * (1 + 1.4 * puhK * (0.6 + 0.4 * Math.sin(18 * V.puhPh.paikka(t)))) * (1 - smooth(V.tRit, V.tRit + 0.7, t)));
  if (V._tikkuP) glow(V._tikkuP, 260, '255,190,100', 0.62 * tik);
  glow(suu, 200, '255,170,80', 0.07 * kv * fl);
  g.globalCompositeOperation = 'source-over';
  // loistavat: pesän liekit (leikattu aukkoon), hiillos, tikun liekki, kipinät, luukun lehti
  cam(1.0);
  g.save(); g.beginPath(); g.roundRect(MOUTH.x, MOUTH.y0, MOUTH.w, MOUTH.y1 - MOUTH.y0, 26); g.clip();
  if (hiil > 0.01) { const a = hiil * (1 - smooth(V.tRit, V.tRit + 0.7, t)); g.fillStyle = `rgba(250,150,60,${0.8 * a * (0.8 + 0.2 * Math.sin(phV))})`; g.beginPath(); g.ellipse(MC[0] + 4, MOUTH.y1 - 30, 18, 8, 0.1, 0, 7); g.fill(); }
  const kf = kl * smooth(V.tRit, V.tRit + 0.7, t);
  if (kf > 0.01) {
    const n = 5;
    for (let i = 0; i < n; i++) {
      const hs = hash(i * 5.7), fx = MOUTH.x + 8 + (MOUTH.w - 16) * (i + 0.5) / n, hh = (40 + 105 * kf) * (0.65 + 0.5 * hs) * (1 + 0.14 * varina * Math.sin(phV * (0.8 + hs) + i * 2));
      liekki(g, fx, MOUTH.y1 - 14 - 14 * (i % 2), (22 + 14 * hs) * (0.5 + 0.5 * kf), hh, -10 * kf + 6 * Math.sin(phV * 0.6 + i * 1.7) * (0.4 + varina), clamp(kf * 1.6, 0, 1));
    }
  }
  g.restore();
  g.fillStyle = '#2E3946'; g.beginPath(); g.moveTo(MOUTH.x, MOUTH.y0); g.lineTo(MOUTH.x - lw, MOUTH.y0 + 12); g.lineTo(MOUTH.x - lw, MOUTH.y1 - 6); g.lineTo(MOUTH.x, MOUTH.y1); g.closePath(); g.fill();
  g.strokeStyle = '#3A444F'; g.lineWidth = 2; g.stroke();
  if (V._tikkuP) liekki(g, V._tikkuP[0], V._tikkuP[1], 0.22 * HH * (0.7 + 0.3 * tik), 0.62 * HH * tik * (1 + 0.1 * Math.sin(phV * 3)), 3 * Math.sin(phV * 2.1), 1);
  // tikun savuvana sammuessa
  for (const te of V.tikkuUlos) { const u = t - te; if (u > -0.1 && u < 2.2 && V._tikkuP === null) { /* tikku jo poissa */ } }
  for (const [te, i] of V.tikkuUlos.map((x, i) => [x, i])) {
    const u = t - te; if (u < 0 || u > 2.2) continue;
    const Tm = V.hahmoI(te - 0.05), km = kehoK(HI, 1, Tm.pose), base0 = [Tm.x + km.otteet.E[0] + 0.1 * HH + Math.cos(-0.5) * 0.55 * HH, Tm.y + km.otteet.E[1] - 0.05 * HH + Math.sin(-0.5) * 0.55 * HH];
    for (let j = 0; j < 7; j++) { const uu = u - 0.08 * j; if (uu < 0) continue; const x = base0[0] + 6 * Math.sin(uu * 4 + j) + 10 * uu, y = base0[1] - 60 * uu - 8 * j * 0.3, r = 3 + 7 * uu, a = 0.5 * (1 - uu / 2.2);
      g.fillStyle = `rgba(190,200,210,${a})`; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
  }
  // kipinät: tutti-isku ja luukun työntö (ballistiset, painovoima)
  for (const [te, n, v] of [[V.tTutti, 14, 1], [V.tPoke, 8, 0.6]]) {
    const u = t - te; if (u < 0 || u > 1.6) continue;
    for (let i = 0; i < n; i++) { const hx = hash(i * 3.1 + te), hy = hash(i * 7.7 + te * 1.7);
      const x = MC[0] + 10 + (hx - 0.65) * 260 * v * u, y = MC[1] + 40 - (120 + 220 * hy) * v * u + 0.5 * 700 * u * u;
      g.fillStyle = `rgba(255,${190 + 40 * hx},110,${(1 - u / 1.6) * 0.95})`; g.beginPath(); g.arc(x, y, 2.2, 0, 7); g.fill(); }
  }
  // hengityshöyry sisällä: uloshengitys per tahdin alku; katkeaa fermaatteihin; lämmetessä vähenee
  const lampenee = 1 - 0.8 * smooth(V.tRit + 3, V.tRit + 12, t);
  for (const b of V.puhut) {
    const age = t - b.t; if (age < 0 || age > 2.8) continue;
    const m = V.suu(b.t); if (!m.sis) continue;
    let kill = 1; for (const [fa] of V.kaikkiFer) if (fa > b.t && t > fa) kill = Math.min(kill, 1 - smooth(fa, fa + 0.3, t));
    const r = m.h * (0.07 + 0.42 * (1 - Math.exp(-age / 1.0))), al = b.v * 0.8 * lampenee * (1 - smooth(1.2, 2.8, age)) * smooth(0, 0.15, age) * kill;
    const x = m.x + m.h * (0.25 + 0.55 * age) + 0.1 * m.h * Math.sin(age * 2 + b.t), y = m.y - m.h * (0.06 + 0.22 * age);
    pehmeaPilvi(g, x, y, r * 1.5, r * 1.3, '226,236,246', al * 0.55); pehmeaPilvi(g, x - 2, y - 2, r * 0.9, r * 0.8, '246,250,255', al * 0.5);
  }
  // puhallus pesään: ohut, suunnattu ilmavirta (lähes näkymätön) -> hiillos hehkuu kirkkaammin, kipinät lähtevät, tuhka pöllähtää; höyryä vain häivähdys
  const puh = smooth(V.tPuhalla, V.tPuhalla + 0.5, t) * (1 - smooth(V.tRit - 0.4, V.tRit, t));
  if (puh > 0.01) {
    const ph2 = V.puhPh.paikka(t), p0 = [suu[0] + 0.2 * HH, suu[1] + 0.05 * HH], p1 = [MC[0] - 4, MC[1] + 26];
    { g.save(); g.lineCap = 'round'; g.setLineDash([26, 40]); g.lineDashOffset = -ph2 * 140;
      for (let k = 0; k < 3; k++) { g.globalAlpha = 0.13 * puh; g.strokeStyle = '#E4EEF6'; g.lineWidth = 1.6 - 0.3 * k; g.beginPath(); g.moveTo(p0[0], p0[1] + (k - 1) * 3); g.quadraticCurveTo((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 + (k - 1) * 5 - 4, p1[0], p1[1] + (k - 1) * 4); g.stroke(); }
      g.restore(); }
    pehmeaPilvi(g, p0[0] + 0.1 * HH, p0[1], HH * 0.12, HH * 0.08, '236,244,250', 0.12 * puh);   // höyryä vain häivähdys
    const hr = Math.pow(0.5 + 0.5 * Math.sin(ph2 * 7), 1);                                           // hiillos kirkastuu ja himmenee puhalluksen tahtiin
    g.save(); g.beginPath(); g.roundRect(MOUTH.x, MOUTH.y0, MOUTH.w, MOUTH.y1 - MOUTH.y0, 26); g.clip();
    g.fillStyle = `rgba(255,196,96,${0.55 * puh * (0.55 + 0.45 * hr)})`; g.beginPath(); g.ellipse(MC[0] + 4, MOUTH.y1 - 30, 15, 6.5, 0.1, 0, 7); g.fill();
    g.fillStyle = `rgba(255,236,170,${0.5 * puh * hr})`; g.beginPath(); g.ellipse(MC[0] + 5, MOUTH.y1 - 30, 8, 3.2, 0.1, 0, 7); g.fill();
    for (let i = 0; i < 5; i++) {                                                                   // tuhka pöllähtää pesän pohjalta
      const s = ((((ph2 * 0.55 + i / 5) % 1) + 1) % 1), hx = hash(i * 3.3 + 1);
      pehmeaPilvi(g, MC[0] + 4 + 16 * (hx - 0.4) * s, MOUTH.y1 - 34 - 46 * s, 10 + 14 * s, 6 + 9 * s, '168,162,154', 0.34 * puh * Math.sin(Math.PI * s));
    }
    g.restore();
    for (let i = 0; i < 9; i++) {                                                                   // kipinät lähtevät hiilloksesta: ballistiset, aloitus puhalluksen vaiheesta
      const s = ((((ph2 * 0.8 + i / 9) % 1) + 1) % 1), hx = hash(i * 5.1 + 2), hy = hash(i * 8.3 + 3), u = s * 0.9;
      const x = MC[0] + 6 + (hx - 0.3) * 70 * u + 40 * u, y = MOUTH.y1 - 34 - (90 + 120 * hy) * u + 0.5 * 420 * u * u;
      g.fillStyle = `rgba(255,${185 + 50 * hx},100,${0.9 * puh * (1 - s)})`; g.beginPath(); g.arc(x, y, 1.9, 0, 7); g.fill();
    }
  }
  // sulautus: oviaukon pimeä peittää sisäkuvan, sisäkuva häviää takaisin tasanne_028:ssa
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0);
  if (mu > 0.003) { c.globalAlpha = mu; c.fillStyle = '#05070A'; c.fillRect(0, 0, W, Hh); }          // pimeä oviaukko
  if (ia > 0.003) { c.globalAlpha = ia; c.drawImage(IC.c, 0, 0); }                                  // sisäkuva nousee pimeästä
  if (ov > 0.003) { c.globalAlpha = ov; c.fillStyle = '#9C6430'; c.fillRect(0, 0, W, Hh); }          // lämmin oviaukko (tuli); ulkokuva avautuu sen läpi
  c.restore();
}

export const { id, frag, alusta, uniformit, laatu } = kortti;
