// k12 "Suolampi, joutsenet" – versio 3 (käsikirjoitus v3 K12, teema G-duuri). Kirjasto: visual/kortti.js + kortti_esine.js.
// Suolampi aamunkoitossa, aurinko nousee metsän takaa oikealla (sama sommitelma kuin kortin ruudussa 6). HALUAA päästä mukaan ·
// TEKEE: kävelee pitkospuiden päällä lammen reunaan, juoksee kädet levällään joutsenten alla · ESTE: ne nousevat ja
// menevät etelään, pitkospuut loppuvat · TUNNE: kaipuu. Puupuhaltimet = joutsenet (uusi teema = uusi olento): parvet nousevat
// pääteeman muunnoksen aikana; urkupiste G = lammen pinta ja horisontti pysyvät liikkumatta, kun kaikki muu kiihtyy.
// VALO: aamuaurinko SUN (1500,500) matalalla horisontissa oikealla kuvan takana (vastavalo); varjot lankeavat vasemmalle ja hieman eteen (valo.heitto [-0.6,0.1]) maalle (ranta, lankut), ei veteen; vedessä peiliheijastus.
// Ei reunusta (kehys = 0). Käyttö: visual/index.html?kohtaus=k12
//
// ANKKURITAULUKKO (CLAUDE.md 1; viisi musiikkikerrosta §3.4 omilla riveillään; puupuhaltimet/vaskikanavat ovat tuttissa ~0 (mitattu
// puupuhaltimet 0.00-0.06 koko 328-388 s), joten niiden asiat sidotaan cueihin ja soitinryhmat_kullervo1.json:n rytmin_vaihdot-listaan)
//   näkyvä asia / liike                          | cue / kanava                                    | aikavakio
//   KERROS 1 PULSSI JA RYTMI
//   kävely: askel = kuljettu matka                | integroitu orkesteri_aanekkyys (S.voima m0.8 k1), vaihe = integraali vauhti / askelen pituus | jalat eivät liu'u
//   juoksu alkaa (kiihtyy), askel tihenee         | accelerando_006.alku                             | juoksu 1.2 s (inertia: voima 0.8+A -> 1.8+1.5A)
//   askel hidastuu fermaatissa (kesken juoksun)   | fermaatti_024 / _025 / _026 (alku..loppu)        | sisään 0.5 s, ulos 0.5 s
//   joutsenten siipien lyöntitahti kiihtyy        | rytmin_vaihdot: nopea figuraatio (362.56 ..) .. paluu (366.8) ja 386.74 .. | 0.5 s reunat
//   KERROS 2 MELODIA
//   katse ja pää nousevat joutsenia kohti          | parvien nousuhetket (aksentti_B_117, B_118, B_120, B_122, korkea_askel_038, B_124, matala_askel_020) S.ennakoi | 0.4 s ennen, 1.2 s jälkeen
//   katse ylös puolikuvassa                        | fermaatti_024 (+ korkea_askel_036 kamera)         | 0.5 s
//   katse nousee vastaukseksi ensimmäiseen joutseneen | aksentti_B_116                               | 0.4 s ennen, 1.0 s jälkeen
//   KERROS 3 BASSO JA URKUPISTE = MAA
//   lammen pinta ja horisontti liikkumatta        | urkupiste G (46 tahtia, ei mitattua kanavaa: tarkoituksellinen nolla) | –
//   kaksi vaaraa metsänrajan takana + peilikuva    | ei ankkuria, maisema (staattinen sommitelma, vain kameran parallaksi; urkupiste G: pinta ja horisontti liikkumatta) | –
//   ruoho tuulessa (tuuli vastaan)              | orkesteri_aanekkyys S.voima m2 k1.5 jousi 1       | viive 0.3 s
//   tukka ja helma                                | orkesteri_aanekkyys S.pehmea 0.3 / 1.2            | viive 0.2 / 0.55 s
//   kamera sisään matalalla hänen perässään       | aksentti_B_112 .. accelerando_006 (integroitu orkesteri) | smoothstep
//   KERROS 4 SOITIN = KUKA LIIKKUU
//   joutsenet (puupuhaltimet) nousevat            | parvi 1..7: aksentti_B_117, B_118, B_120, B_122, korkea_askel_038, B_124, matala_askel_020 | porrastus 0.18 s; juoksu veden pintaa 2.2 s ennen nousua
//   viisi viimeistä joutsenta, yksi iskua kohti    | aksentti_A_034, _035, _036, _037, _038 (siivet lyövät veteen, roiske) | roiske 1.2 s
//   siipien lyönti (jouset = maa/linnut)           | integroitu orkesteri_aanekkyys S.voima m1 k0.8 + figuraatio-ikkuna | alaslyönti nopeampi kuin nosto
//   KERROS 5 PIDETYT SÄVELET JA SISÄÄNTULOT (korttia ei näytetä, käsikirjoitus 3.2a)
//   katse lammelle, joutsenille                    | aksentti_B_114, aksentti_B_115                    | 0.4 s ennen, 1.2 s jälkeen (S.ennakoi)
//   kamera puolikuvaan, parvi yli                  | korkea_askel_036 .. fermaatti_024                 | integroitu orkesteri
//   kamera erkanee leveäksi                        | fermaatti_024.loppu .. tasanne_ff_002             | integroitu orkesteri
//   hän pysähtyy lammen reunaan (pitkospuut loppuvat), katsoo perään | aksentti_A_038              | voima 0 1.5 s ennen, asento 1.2 s, kamera lähemmäs aksentti_A_037 .. A_039
//   uusi olento kuvaan: kaukainen parvi nousee     | sisaantulo_005 / korkea_askel_038 (parvi 5)       | –
//   LAUTASET (P27: "isot dramaattiset lautaset")
//   rengasaalto veteen nousevan joutsenen ponnistuskohdasta | korkea_isku_ehdokas_016 (362.58, parvi 4), _017 (373.40 -> aksentti_A_034:n joutsen), _018 (377.37, A_035), _019 (378.61, A_036), _021 (382.20, A_037), _022 (385.68, A_038); voima01 >= 0.6 | R = Rmax (1 - e^(-a/0.7)), sammuu kaiun (peruste) x 1.5 mukana
//   auringon heijastuspylväs välähtää (vain vesi)  | korkea_isku_ehdokas_016..022 (myös _020 381.06, heikko)  | S.isku nousu 0.06 s, lasku 0.4 s
//   kaislat ja ruoho painuvat                      | korkea_isku_ehdokas_016..022                      | S.isku nousu 0.1 s, lasku 0.7 s, viive 0.6 x kaislaviive
//   KIIHTYMINEN
//   hänen askeltiheytensä ja siipien tahti kasvavat | accelerando_006 (alku .. loppu 364.0)            | voimaan +1.2 / +1.0 sileästi (smoothstep), purkautuu 2 s loppun jälkeen; nopeus S.voima-integraali
//   JOUTSENTEN PAIKKA: jokainen on näkyvissä lammella (kameran näkymästä valittu paikka hetkellä tL - 2.4 s) ja juoksee 2.2 s ennen nousuaan; ei häivytyksiä
//   PITKOSPUUT: lankkujen kansi D 1.0 = hänen syvyytensä, jalkapohjat kannen korkeudella (Y 12)
// Diskreettien tekojen väli: kävely ja juoksu ovat jatkuvaa tekoa 328.9 .. 385.7; pysäytys 385.7 .. 388.0 (2.3 s) katse seuraa joutsenta.
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { kavely, TOIMINNOT, ASENNOT, sekoitaAsento, piirraKeho } from '../keho.js';
import { ILMEET } from '../hahmo.js';

const HOR = 500, VR = 770, F = 1600;
const HK = 225, ASKEL = 4.4 * HK / 7.5;
const D_H = 1.0, PIT = { D: 1.0, Y: 12 };   // pitkospuiden kansi on hänen syvyydellään (D 1.0): jalat lankulla, lankut jalkojen alla
const X0 = -700, XPIDE = 7500, XL = X0 + XPIDE;           // alku ja lammen reuna (pitkospuiden pää)
const ZOOM = { perassa: 1.7, juoksu: 1.9, puoli: 6.4, laaja: 1.15, loppu: 2.4 };
const SUN = [1500, 500];                                   // aurinko oikealla, kuten kortin ruudussa 6
let RYTMI = null;                                          // soitinryhmat_kullervo1.json (rytmin_vaihdot), ladataan alusta():ssa

const P = {   // paletti: sinertävä aamuharmaa, okra valo, tumma metsä, valkoinen joutsen, harmaa puu
  tausta: '#2A2D33',
  aurinko: '#F6EACB', hehkuV: 'rgba(246,204,166,0.35)',
  taivas: ['#5F7490', '#8497AD', '#C4B7B2', '#F1C6A3'], hehku: '#F0CAA6', pilvi: '#A6ADB2', pilviV: '#8592A0',
  metsa: '#37414B', metsaValo: '#9C8A66', harju: '#56606A',
  vaaraTaka: '#B0BAC9', vaaraTakaV: '#D5C3B8', vaaraEtu: '#6C7C93', vaaraEtuV: '#A99B8E',
  vesi: ['#E6C4A6', '#AEB0A6', '#8792A0', '#66727F', '#4D5864'], vesiValo: 'rgba(250,222,194,0.6)', vesiTumma: 'rgba(40,50,60,0.25)',
  ruoho: '#A08B5E', ruohoV: '#6B6049', ruohoValo: '#CDB27A',
  kansi: '#AFA89B', kansiV: '#857F75', kylki: '#4A4642',
  joutsen: '#F3F1EA', joutsenV: '#C3C8CB', joutsenT: '#D8D7D1', joutsenVT: '#A4AEB6', reunaV: '#F6EACB', nokka: '#24262A', nokkaT: '#D3C08E', roiske: '#F0EDE4',
  kaisla: '#2F3532', kaisla2: '#4E4A3A',
};

// joutsen litteänä julistemuotona. x,y = rungon keskipiste (px), k = skaala (px / yks), suunta 1 = oikealle.
// m = { kal: rungon kallistus (rad), e: kaulan pose 0 uinti .. 1 juoksu .. 2 lento (jatkuva), siipi: lyönnin vaihe 0..1 (0 ylhäällä),
//       avaus: siipien avaus 0..1, amp: lyönnin laajuus 0..1, jalka: juoksujalat 0..1, fl: jalkojen vaihe, nosta: lisäys jalat taakse 0..1, lift: vesiviiva rungosta (yks) }
// Siipi on kiinni hartiassa ja sen kärki kulkee sivusta nähtynä PYSTYSUORAA kaarta rungon yläpuolelta alapuolelle (ei vaakaa).
const SWAN_K = 0.8 * HK / 240;                              // joutsenen kokonaispituus (x -56 .. +184 yks = 240) = 0.8 x HK (laulujoutsen 1,5 m / hän 1,8 m)
const SIIPI_LYONTI = 0.38;                                  // alaslyönnin osuus kierrosta (alaslyönti nopeampi kuin nosto)
const siipiW = (f) => { f = ((f % 1) + 1) % 1; return f < SIIPI_LYONTI ? 0.5 - 0.5 * Math.cos(Math.PI * f / SIIPI_LYONTI) : 0.5 + 0.5 * Math.cos(Math.PI * (f - SIIPI_LYONTI) / (1 - SIIPI_LYONTI)); };
const KAULA = [   // [alku, ohjain1, ohjain2, pää(+pään keskipiste)] : uinti, juoksu, lento
  { a: [48, -6], b: [70, -20], c: [58, -60], d: [64, -92], h: [66, -96] },
  { a: [50, -6], b: [78, -18], c: [96, -36], d: [112, -50], h: [116, -52] },
  { a: [46, -4], b: [82, -7], c: [116, -10], d: [150, -12], h: [154, -12] },
];
function joutsen(c, x, y, k, m, suunta = 1) {
  c.save(); c.translate(x, y); c.scale(k * suunta, k);
  const { kal, e, siipi, avaus, amp, jalka, fl, nosta, lift, agua } = m;
  // jalat: vuorotellen veden pinnalla (askel = puoli kierrosta), lennossa taakse
  if (jalka > 0.02) {
    c.strokeStyle = P.nokka; c.fillStyle = P.nokka; c.lineWidth = 5; c.lineCap = 'round'; c.globalAlpha = jalka;
    for (let i = 0; i < 2; i++) {
      const g = (((fl + i * 0.5) % 1) + 1) % 1; let fx, fy;
      if (g < 0.6) { fx = lerp(16, -20, g / 0.6); fy = lift; } else { const s2 = (g - 0.6) / 0.4; fx = lerp(-20, 16, s2); fy = lift - 14 * Math.sin(Math.PI * s2); }
      fx = lerp(fx, -62 - 14 * i, nosta); fy = lerp(fy, 16 + 4 * i, nosta);
      c.beginPath(); c.moveTo(-8, 8); c.lineTo(fx, fy); c.stroke();
      c.beginPath(); c.moveTo(fx, fy); c.lineTo(fx + 15, fy + 1); c.lineTo(fx + 2, fy + 4); c.closePath(); c.fill();
    }
    c.globalAlpha = 1;
  }
  c.rotate(kal);
  const wing = (kauko) => {
    if (avaus < 0.02) return;
    const sh = kauko ? [14, -12] : [8, -8], L = 150 * avaus, ph = siipi + (kauko ? 0.05 : 0);
    const bt = (w) => lerp(0.45 + 0.55 * amp, -0.3 - 0.55 * amp, w);          // korotuskulma: ylös +, alas -
    const dir = (b) => [-0.3 * Math.cos(b), -Math.sin(b)];                    // sivukuvan suunta: kärki kulkee pystyssä, hieman taakse
    // veden pinta: kärki ei mene sen läpi (runko-kehyksessä y = agua pyörityksen jälkeen); alaslyönti rajataan, kärki koskettaa ja roiskahtaa
    const sk = Math.sin(kal), ck = Math.cos(kal), lim = agua - 3;
    let b1 = bt(siipiW(ph)), b2 = bt(siipiW(ph - 0.1)), d1, d2, W, T, kosk = 0;
    for (let it = 0; it < 14; it++) {
      d1 = dir(b1); d2 = dir(b2);
      W = [sh[0] + d1[0] * L * 0.46, sh[1] + d1[1] * L * 0.46]; T = [W[0] + d2[0] * L * 0.58, W[1] + d2[1] * L * 0.58];
      const yT = T[0] * sk + T[1] * ck;
      if (yT <= lim) break;
      kosk = 1; if (b1 < 0.2) b1 = b1 * 0.8 + 0.05; if (b2 < 0.2) b2 = b2 * 0.8 + 0.05;
    }
    if (kosk && !kauko) { const tx = T[0] * ck - T[1] * sk, a0 = 0.5 + 0.5 * Math.sin(2 * Math.PI * siipi);   // roiske koskettaessa
      c.save(); c.rotate(-kal); c.strokeStyle = P.roiske; c.fillStyle = P.roiske; c.lineWidth = 2.5; c.globalAlpha = 0.85;
      c.beginPath(); c.ellipse(tx, agua, 16 + 10 * a0, 3 + 2 * a0, 0, 0, 2 * Math.PI); c.stroke();
      for (let i = 0; i < 4; i++) { c.beginPath(); c.ellipse(tx + (i - 1.5) * 9, agua - 6 - 5 * ((i + 1) % 3), 2.6, 2.6, 0, 0, 2 * Math.PI); c.fill(); }
      c.restore(); }
    const wd = [W[0] - 30 * avaus, W[1] + 4], td = [T[0] - 8, T[1] + 6 * Math.sign(d2[1] || 1)], sb = [sh[0] - 34 * avaus, sh[1] + 6];
    const notch = (p, q, n) => { const o = []; for (let i = 1; i <= n; i++) { const f = i / (n + 1); o.push([lerp(p[0], q[0], f), lerp(p[1], q[1], f) + (i % 2 ? 7 : -3) * (d1[1] > 0 ? 1 : -1) * avaus]); } return o; };
    c.fillStyle = kauko ? P.joutsenVT : P.joutsenT; c.beginPath();
    c.moveTo(sh[0] + 6, sh[1]); c.lineTo(W[0] + 8, W[1]); c.lineTo(T[0], T[1]); c.lineTo(td[0], td[1]);
    for (const q of notch(td, wd, 3)) c.lineTo(q[0], q[1]);
    c.lineTo(wd[0], wd[1]);
    for (const q of notch(wd, sb, 2)) c.lineTo(q[0], q[1]);
    c.lineTo(sb[0], sb[1]); c.closePath(); c.fill();
  };
  wing(true);
  // runko
  c.fillStyle = P.joutsenVT; c.beginPath(); c.ellipse(0, 0, 56, 17, 0, 0, 2 * Math.PI); c.fill();
  c.fillStyle = P.joutsenT; c.beginPath(); c.ellipse(-4, -4, 52, 13, 0, 0, 2 * Math.PI); c.fill();
  // vastavalo: aurinko oikealla takana -> ohut reunavalo rungon yläreunaan ja kaulan valon puolelle
  c.strokeStyle = P.reunaV; c.lineWidth = 2.4; c.lineCap = 'round'; c.globalAlpha = 0.85; c.beginPath(); c.ellipse(-4, -4, 52, 13, 0, -Math.PI * 0.92, -Math.PI * 0.06); c.stroke(); c.globalAlpha = 1;
  // kaula ja pää (pose jatkuva)
  const i0 = Math.min(Math.floor(e), 1), f0 = e - i0, A0 = KAULA[i0], A1 = KAULA[i0 + 1];
  const pt = (key) => [lerp(A0[key][0], A1[key][0], f0), lerp(A0[key][1], A1[key][1], f0)];
  const na = pt('a'), nb = pt('b'), nc = pt('c'), nd = pt('d'), [hx, hy] = pt('h');
  c.strokeStyle = P.joutsenT; c.lineCap = 'round'; c.lineWidth = 13;
  c.beginPath(); c.moveTo(na[0], na[1]); c.bezierCurveTo(nb[0], nb[1], nc[0], nc[1], nd[0], nd[1]); c.stroke();
  c.strokeStyle = P.reunaV; c.lineWidth = 2.4; c.globalAlpha = 0.85; c.beginPath(); c.moveTo(na[0] + 4, na[1]); c.bezierCurveTo(nb[0] + 4, nb[1], nc[0] + 4, nc[1], nd[0] + 4, nd[1]); c.stroke(); c.globalAlpha = 1;
  c.fillStyle = P.joutsenT; c.beginPath(); c.ellipse(hx, hy, 11, 8, 0, 0, 2 * Math.PI); c.fill();
  c.strokeStyle = P.reunaV; c.lineWidth = 2; c.globalAlpha = 0.85; c.beginPath(); c.ellipse(hx, hy, 11, 8, 0, -Math.PI * 0.9, -Math.PI * 0.1); c.stroke(); c.globalAlpha = 1;
  c.fillStyle = P.nokkaT; c.beginPath(); c.moveTo(hx + 6, hy - 5); c.lineTo(hx + 16, hy - 3); c.lineTo(hx + 14, hy + 3); c.lineTo(hx + 6, hy + 4); c.fill();
  c.fillStyle = P.nokka; c.beginPath(); c.moveTo(hx + 14, hy - 3); c.lineTo(hx + 30, hy + 1); c.lineTo(hx + 14, hy + 4); c.fill();
  wing(false);
  c.restore();
}

function valmistele(S) {
  const ta = (id) => { const c = S.cue(id); return c.t ?? c.alku; };
  if (!RYTMI) throw new Error('k12: soitinryhmat_kullervo1.json ei ladattu (alusta)');
  const tA = ta('matala_sisaan_012'), tIn = ta('aksentti_B_112'), tAcc = S.cue('accelerando_006').alku;
  const f24 = S.cue('fermaatti_024'), tKa = ta('korkea_askel_036'), tFF = S.cue('tasanne_ff_002').alku, tLoppu = ta('aksentti_A_039');
  const aksA = ['aksentti_A_034', 'aksentti_A_035', 'aksentti_A_036', 'aksentti_A_037', 'aksentti_A_038'].map(ta);
  const tStop = aksA[4];
  const fer = ['fermaatti_024', 'fermaatti_025', 'fermaatti_026'].map((id) => { const c = S.cue(id); return { a: c.alku ?? c.t, l: c.loppu ?? (c.alku ?? c.t) + (c.kesto || 1.18) }; });
  // korttia ei näytetä (käsikirjoitus 3.2a); aksentti_B_114 ja _115 ovat katseen nostoja lammelle (joutsenille)
  const tB = ta('aksentti_B_114'), tUp = ta('aksentti_B_115');
  const tAccL = S.cue('accelerando_006').loppu;
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const et = S.voima((t) => 0.3 + A(t), { massa: 3, kitka: 1.5 });
  const G = (t) => et.paikka(t);
  const osuus = (a, b, t) => clamp((G(t) - G(a)) / Math.max(G(b) - G(a), 1e-6), 0, 1);
  // fermaatti: askel hidastuu (sisään 0.5 s, ulos 0.5 s); 0..1
  const hid = (t) => fer.reduce((m, f) => Math.max(m, smooth(f.a - 0.5, f.a, t) * (1 - smooth(f.l, f.l + 0.5, t))), 0);
  // kävely: voima 0.8 + A; juoksu (accelerando_006): 1.8 + 1.5 A; fermaatissa -65 %; pysähdys: voima nollaan aksentti_A_038:aan
  // accelerando_006 (alku..loppu): kiihtyvyys kasvaa sileästi loppua kohti ja purkautuu 2 s loppun jälkeen; voima, ei nopeus
  const accF = (t) => smooth(tAcc, tAccL, t) * (1 - smooth(tAccL, tAccL + 2, t));
  const kulku = S.voima((t) => (t < tAcc ? 0.8 + A(t) : 1.8 + 1.5 * A(t) + 1.2 * accF(t)) * (1 - 0.65 * hid(t)) * (1 - smooth(tStop - 1.5, tStop, t)), { massa: 0.8, kitka: 1.0 });
  // siipien lyöntitahti: rytmin_vaihdot (nopea figuraatio alkaa .. seuraava vaihto), muuten jouset (orkesteri)
  const vaihdot = RYTMI.rytmin_vaihdot.filter((v) => v.aika >= tA - 1 && v.aika <= tLoppu + 1).sort((a, b) => a.aika - b.aika);
  const figur = [];
  vaihdot.forEach((v, i) => { if (/figuraatio/.test(v.mihin)) figur.push({ a: v.aika, l: (vaihdot[i + 1] ? vaihdot[i + 1].aika : tLoppu + 2) }); });
  const fig = (t) => figur.reduce((m, f) => Math.max(m, smooth(f.a - 0.1, f.a + 0.5, t) * (1 - smooth(f.l - 0.1, f.l + 0.5, t))), 0);
  const siipi = S.voima((t) => 0.6 + A(t) + 1.0 * fig(t) + 1.0 * accF(t), { massa: 1, kitka: 0.8 });
  const tuuliV = S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 });
  const tuuliH = S.pehmea('orkesteri_aanekkyys', 0.3, 1.2);
  const parvet = [['aksentti_B_117', 5], ['aksentti_B_118', 5], ['aksentti_B_120', 4], ['aksentti_B_122', 4], ['korkea_askel_038', 4], ['aksentti_B_124', 3], ['matala_askel_020', 3]];
  const V = { tA, tIn, tAcc, tAccL, accF, tStop, tKa, f24: fer[0], fer, tFF, tLoppu, aksA, tB, tUp, G, osuus, hid, kulku, siipi, tuuliV, tuuliH, linnut: [] };
  // hänen paikkansa: vauhti integroituna (F = ma), skaalattu niin, että hän on lammen reunalla pysähtyessään (vakiokerroin: nopeus jatkuva)
  V.xK = XPIDE / Math.max(kulku.paikka(tStop + 1.5) - kulku.paikka(tA), 1e-6);
  // askelvaihe = integraali (vauhti / askelen pituus); askelen pituus kasvaa juoksussa
  const NF = 120, n = Math.ceil((tLoppu - tA) * NF) + 2, fa = new Float32Array(n);
  let acc = 0;
  for (let i = 1; i < n; i++) { const tt = tA + i / NF; acc += V.xK * kulku.vauhti(tt) / NF / (ASKEL * (1 + 0.7 * juoksuK(V, tt))); fa[i] = acc; }
  V.faasi = (t) => { const x = clamp((t - tA) * NF, 0, n - 1.001), i = Math.floor(x); return lerp(fa[i], fa[i + 1], x - i); };
  // linnut: jokainen on NÄKYVISSÄ lammella ennen nousuaan: paikka valitaan kameran näkymästä hetkellä tL - 2.4 s (ruudun x 150..1800), sama yksilö, sama paikka
  // kunnes juoksu alkaa (tL - 2.2 s); parvet kaukana (D 2..3.6), viisi viimeistä lähellä (D 1.2..1.55)
  const naytaX = (tt, D, xs) => { const c = kamera(tt, S, V), sv = 1 - 1 / c.zoom, d = Math.max(D - sv, 1e-3); return (xs - 960) * d + (c.x - 960); };
  parvet.forEach(([id, nn], p) => { const xb = 560 + 760 * hash(p * 5.1 + 0.7); for (let i = 0; i < nn; i++) { const tL = ta(id) + 0.18 * i, D = 2.0 + 1.6 * hash(p * 3.1 + i * 5.7);
    const xs = clamp(xb + (-330 + 660 * hash(p * 7.3 + i * 1.9)), 150, 1800);
    V.linnut.push({ tL, X: naytaX(tL - 2.4, D, xs), D, siemen: p * 10 + i, johtaja: i === 0 }); } });
  aksA.forEach((tL, i) => { const D = [1.2, 1.45, 1.3, 1.55, 1.35][i]; V.linnut.push({ tL, X: naytaX(tL - 2.4, D, 1050 + 150 * i), D, siemen: 100 + i, viimeinen: true, johtaja: true }); });
  // LAUTASET (symbaali-/triangeli-iskut): korkea_isku_ehdokas_016..022; voimakkaat (voima01 >= 0.6) lähettävät rengasaallon veden pintaan nousevan
  // joutsenen kohdalta (eri joutsen joka iskulle), kaikki iskut kirkastavat auringon heijastuspylvään ja painavat kaislat
  V.isk = ['016', '017', '018', '019', '020', '021', '022'].map((n) => { const c = S.cue('korkea_isku_ehdokas_' + n), m = /kaiku ([\d.]+) s/.exec(c.peruste || '');
    return { id: 'korkea_isku_ehdokas_' + n, t: c.t ?? c.alku, voima01: c.voima01 ?? 0.5, kaiku: m ? Number(m[1]) : 1 }; });
  // mitatut lyömäsoittimet (annotations/tapahtumat: triangeli, lautaset) tämän kohtauksen ikkunassa
  V.triJ = (S.ev.triangeli || []).filter((x) => x.laji === 'jakso' && x.jakso_loppu > tA && x.t < tLoppu).map((x) => ({ t: x.t, loppu: x.jakso_loppu, voima01: x.voima01 }));
  V.triI = (S.ev.triangeli || []).filter((x) => x.laji === 'isku' && x.t >= tA && x.t < tLoppu);
  V.laut = (S.ev.lautaset || []).filter((x) => x.t >= tA && x.t < tLoppu);
  const kaytetty = new Set();
  V.rengas = [];
  for (const c of V.isk.filter((x) => x.voima01 >= 0.6)) {
    const L = V.linnut.filter((x) => !kaytetty.has(x) && x.tL >= c.t - 0.3 && x.tL <= c.t + 2.6).sort((a, b) => Math.abs(a.tL - c.t) - Math.abs(b.tL - c.t))[0];
    if (!L) continue;
    kaytetty.add(L); const q = lintu(L, c.t); V.rengas.push({ ...c, X: q.X, D: q.D, L });
  }
  // katseen kohteet: parvien nousuhetket (ensimmäinen lintu kustakin) ja aksentti_B_116
  V.johtajat = V.linnut.filter((L) => L.johtaja).sort((a, b) => a.tL - b.tL);
  V.liftT = V.johtajat.map((L) => L.tL);
  V.katseT = [...parvet.map(([id]) => ta(id)), ...aksA, ta('aksentti_B_114'), ta('aksentti_B_115'), ta('aksentti_B_116')];
  return V;
}
const juoksuK = (V, t) => smooth(V.tAcc, V.tAcc + 1.2, t) * (1 - smooth(V.tStop - 1.2, V.tStop + 0.3, t));

function hanenX(V, t) {
  const k = V.kulku;
  return X0 + V.xK * (k.paikka(t) - k.paikka(V.tA));
}
// linnun paikka: juoksu veden pinnalla 2.2 s ennen nousua, sitten nousu ja kaarto hänen ylitseen etelään (oikealle, kameraa kohti)
function lintu(L, t) {
  const u = t - L.tL, r = clamp((u + 2.2) / 2.2, 0, 1), ur = Math.max(u, 0);
  // jatkuvat tilaparametrit: kaula uinti -> juoksu -> lento, rungon kallistus, siipien avaus, rungon nosto vedestä
  const e = smooth(0, 0.25, r) + smooth(0, 0.8, ur);
  const kal = lerp(0, -0.22, smooth(0.2, 1, r)) + 0.15 * smooth(0, 1.2, ur);
  const lift = 12 + 20 * smooth(0, 0.7, r);
  const o = { D: L.D, u, e, kal, lift, tila: u < -2.2 ? 0 : u < 0 ? 1 : 2, avaus: smooth(0, 0.3, r), amp: lerp(0.45, 1, smooth(0.2, 1, r)), jalka: smooth(0, 0.12, r), nosta: smooth(0, 0.8, ur) };
  if (u < -2.2) return { ...o, X: L.X, Y: 0 };
  if (u < 0) return { ...o, X: L.X + 260 * r * r, Y: 0 };       // nopeus 0 -> 236 px/s jatkuvasti
  // nousu: nopeus jatkuu juoksusta (236 px/s), nousu alkaa vaakanopeudella 0 ylöspäin ja kasvaa vähitellen
  const sn = L.viimeinen ? smooth(0, 0.8, u) : smooth(0, 1.0, u);
  return L.viimeinen
    ? { ...o, X: L.X + 260 + 236 * u + 80 * u * u, Y: (170 * u + 90 * u * u) * sn, D: Math.max(1.12, L.D - 0.05 * u) }
    : { ...o, X: L.X + 260 + 236 * u + 22 * u * u, Y: (70 * u + 30 * u * u) * sn, D: Math.max(1.12, L.D - 0.16 * u - 0.012 * u * u) };   // pysyy hänen takanaan: ei peitä päätä
}

function kamera(t, S, V) {
  const X = hanenX(V, t), xJ = 960 + X, yJ = VR - PIT.Y, hh = HK;
  const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
  const e1 = smooth(0, 1, V.osuus(V.tIn, V.tAcc, t));
  let zoom = lz(1, ZOOM.perassa, e1), x = lerp(960, xJ + 140, e1), y = lerp(540, yJ - hh * 0.55, e1);
  if (t > V.tAcc) { const e = smooth(V.tAcc, V.tAcc + 3, t); zoom = lz(ZOOM.perassa, ZOOM.juoksu, e); x = xJ + 140 + 80 * e; y = yJ - hh * 0.55 - 60 * e; }
  if (t > V.tKa) { const e = smooth(0, 1, V.osuus(V.tKa, V.f24.a, t)); zoom = lz(ZOOM.juoksu, ZOOM.puoli, e); x = lerp(xJ + 220, xJ + 20, e); y = lerp(yJ - hh * 0.55 - 60, yJ - hh * 0.8, e); }
  if (t > V.f24.l) { const e = smooth(0, 1, V.osuus(V.f24.l, V.tFF, t)); zoom = lz(ZOOM.puoli, ZOOM.laaja, e); x = lerp(xJ + 20, xJ + 300, e); y = lerp(yJ - hh * 0.8, 420, e); }
  if (t > V.tFF) { const e = V.osuus(V.tFF, V.aksA[3], t); zoom = ZOOM.laaja * (1 + 0.05 * e); x = xJ + 300 + 120 * e; y = 420; }
  if (t > V.aksA[3]) {   // viimeinen lähestyminen: kamera lähemmäs hänen kasvojaan, kun hän pysähtyy ja katsoo perään
    const e = smooth(V.aksA[3], V.tLoppu, t), z0 = ZOOM.laaja * 1.05, x0 = xJ + 420, y0 = 420;
    zoom = lz(z0, ZOOM.loppu, e); x = lerp(x0, xJ + 130, e); y = lerp(y0, yJ - hh * 0.75, e);
  }
  return { x, y, zoom, kehys: 0 };
}

const sekoitaIlme = (a, b, k) => { const o = {}; for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) o[key] = lerp(a[key] ?? 0, b[key] ?? 0, k); return o; };
const ilmeObj = (i) => (typeof i === 'string' ? ILMEET[i] : i) || {};

function piirra(K, t, S, V) {
  // lautasten iskut painavat kaislat: isku (nousu 0.1 s, lasku 0.7 s, voima01) kulkee kaislojen taipumana viiveellä (kauempana olevat vähän myöhemmin)
  const lautanen = (viive) => S.isku(V.isk, t - viive, { nousu: 0.1, lasku: 0.7 });
  const tuuliK = (viive) => clamp(-0.15 - 1.0 * V.tuuliV.paikka(t - viive) - 0.9 * lautanen(viive * 0.6), -1.4, 1);
  const yS = (D) => K.horisontti + (K.vesiraja - K.horisontti) / D;
  const aurinko = SUN;

  K.taso(100, (c) => {
    K.taivas(c, { kaistat: [{ y: 0, vari: P.taivas[0] }, { y: 230, vari: P.taivas[1] }, { y: 380, vari: P.taivas[2] }, { y: 450, vari: P.taivas[3] }] });
    for (const [x, y, l, k, s] of [[700, 160, 900, 50, 3], [1600, 260, 800, 40, 6], [2600, 200, 900, 46, 9], [-200, 300, 700, 30, 12]]) K.pilvi(c, { x, y, l, k, siemen: s, vari: P.pilvi, varjo: P.pilviV });
  });
  // aurinko nousee metsän takaa oikealla (valon lähde: valo, varjot ja heijastuspylväs lähtevät siitä)
  K.taso(70, (c) => K.kiekko(c, { x: aurinko[0], y: HOR - 28, r: 58, vari: P.aurinko, kehat: [{ r: 1.9, vari: P.hehkuV }, { r: 1.35, vari: P.hehku }] }));
  K.taso(60, (c) => { c.fillStyle = P.hehku; c.beginPath(); c.ellipse(aurinko[0], HOR + 4, 260, 46, 0, Math.PI, 2 * Math.PI); c.fill(); });
  // lampi (maailma): kaistat, heijastusviivat, okra valopylväs. URKUPISTE: pinta ei liiku (ei aikariippuvuutta), vain kamera siirtää
  const glint = S.isku(V.isk, t, { nousu: 0.06, lasku: 0.4 });
  K.maailma(50, (c) => {
    for (const [D, vari] of [[60, P.vesi[0]], [4.5, P.vesi[1]], [2.6, P.vesi[2]], [1.6, P.vesi[3]], [1.2, P.vesi[4]]]) { const y = D > 50 ? K.p3(0, 0, 1e4)[1] : K.p3(0, 0, D)[1]; c.fillStyle = vari; c.fillRect(-4000, y, 12000, 5000); }
    const sx = K.nakyma(aurinko[0], aurinko[1], 60)[0];
    for (let i = 0; i < 46; i++) {
      const D = 1 / (0.18 + 0.7 * ((i + 0.5) / 46) ** 1.2);
      if (!K.nakyy(D)) continue;
      const [, y, k] = K.p3(0, 0, D), pak = Math.max(1.1, 1.8 * k);
      for (let j = 0; j < 5; j++) {
        const hs = hash(i * 7.1 + j * 3.3);
        const X = -3000 + 6000 * hash(i * 3.7 + j * 11.1), l = (50 + 80 * hs) * k;
        // viivat toistuvat 6000 px välein kameran ympärillä: pinta on liikkumaton, vain kamera siirtää
        const kier = Math.round((K.P[0] - 960 - X) / 6000), xx = K.p3(X + 6000 * kier, 0, D)[0];
        c.fillStyle = j % 2 ? P.vesiTumma : P.vesiValo; c.fillRect(xx - l / 2, y - pak / 2, l, pak);
      }
      const hw = (30 + 40 / D) * Math.min(k, 3) * 0.5 * (1 + 0.8 * glint), hs = hash(i * 13.3);   // lautasisku (glint): heijastuspylväs välähtää, vain vedessä
      c.fillStyle = glint > 0.05 ? P.aurinko : P.hehku; c.fillRect(sx + (hs - 0.5) * 2 * hw - hw * 0.3, y - pak * (0.6 + 0.5 * glint), hw * 0.6, pak * (1.2 + glint));
    }
    // TRIANGELI (S.ev.triangeli): jakso = tiheä hento välke auringonsillassa (alkaa jakson alussa, loppuu lopussa); yksittäinen lyönti = yksi tähtimäinen välähdys. Vain vedessä (tämä taso on veden takana kaikkea muuta).
    const trEnv = V.triJ.reduce((m, j) => Math.max(m, smooth(j.t, j.t + 0.05, t) * (1 - smooth(j.loppu - 0.05, j.loppu, t))), 0);
    if (trEnv > 0.001) {
      c.fillStyle = P.aurinko;
      for (let i = 0; i < 170; i++) {
        const D = 1 / (0.18 + 0.7 * hash(i * 2.3 + 0.4) ** 1.2); if (!K.nakyy(D)) continue;
        const [, y, k] = K.p3(0, 0, D), hw = (70 + 90 / D) * Math.min(k, 3) * 0.5;
        const f = 7 + 9 * hash(i * 5.3), v = Math.max(0, Math.sin(2 * Math.PI * (f * t + hash(i * 8.9)))) ** 8;
        if (v < 0.05) continue;
        const x = sx + (hash(i * 1.7 + 0.2) - 0.5) * 2 * hw, yy = y + (hash(i * 4.1) - 0.5) * Math.max(2, 14 * k), r = (2.2 + 2.2 * hash(i * 6.1)) * Math.min(Math.max(k, 0.8), 2.2);
        c.globalAlpha = trEnv * v;
        c.fillRect(x - r * 2.2, yy - r * 0.35, r * 4.4, r * 0.7); c.fillRect(x - r * 0.35, yy - r * 1.6, r * 0.7, r * 3.2);
      }
      c.globalAlpha = 1;
    }
    // LAUTASET (S.ev.lautaset): kimallus leviää viuhkana auringonsillasta koko lammen pinnan yli (etureuna 0.3 s, hiipuu 2 s); vain vedessä, pisteinä
    const lt = V.laut.reduce((m, x) => (x.t <= t && t - x.t < 2.6 && (m === null || x.t > m.t) ? x : m), null);
    if (lt) {
      const a = t - lt.t, R = 2600 * (1 - Math.exp(-a / 0.1)), dec = 1 - smooth(0.3, 2.3, a), yH = K.p3(0, 0, 1e4)[1];
      c.fillStyle = '#FFF4D6';
      for (let i = 0; i < 480; i++) {
        const D = 1 / (0.18 + 0.7 * hash(i * 1.9 + 0.3) ** 1.2); if (!K.nakyy(D)) continue;
        const [, y, k] = K.p3(0, 0, D), X = -3000 + 6000 * hash(i * 3.3 + 0.9), kier = Math.round((K.P[0] - 960 - X) / 6000), xx = K.p3(X + 6000 * kier, 0, D)[0];
        const dist = Math.hypot(xx - sx, (y - yH) * 2.5), lit = smooth(0, 120, R - dist); if (lit < 0.01) continue;
        const edge = Math.exp(-(((R - dist) / 260) ** 2)), f = 4 + 6 * hash(i * 7.7), v = Math.max(0, Math.sin(2 * Math.PI * (f * t + hash(i * 9.1)))) ** 4;
        const al = lt.voima01 * lit * (dec * (0.25 + 0.75 * v) * (0.4 + 0.6 * hash(i * 2.7)) + 0.7 * edge * (1 - smooth(0.2, 0.6, a)));
        if (al < 0.03) continue;
        const r = (2.4 + 2.6 * hash(i * 6.1)) * Math.min(Math.max(k, 0.8), 2.2), yy = y + (hash(i * 4.4) - 0.5) * Math.max(2, 10 * k);
        c.globalAlpha = Math.min(1, al); c.fillRect(xx - r * 2.4, yy - r * 0.4, r * 4.8, r * 0.8); c.fillRect(xx - r * 0.4, yy - r * 1.7, r * 0.8, r * 3.4);
      }
      c.globalAlpha = 1;
    }
    const trI = S.isku(V.triI, t, { nousu: 0.04, lasku: 0.35 });
    if (trI > 0.02) {
      const [, y0, k0] = K.p3(0, 0, 1.5), L = 200 * Math.min(k0, 2.2) * (0.6 + 0.4 * trI);
      c.save(); c.globalAlpha = Math.min(1, trI * 1.1); c.fillStyle = P.aurinko;
      const g = c.createRadialGradient(sx, y0, 0, sx, y0, L * 0.5); g.addColorStop(0, 'rgba(255,248,226,0.9)'); g.addColorStop(1, 'rgba(255,248,226,0)'); c.fillStyle = g; c.fillRect(sx - L, y0 - L, 2 * L, 2 * L);
      c.fillStyle = '#FFF8E2';
      for (const [dx, dy, l] of [[1, 0, 1], [0, 1, 0.8], [0.7, 0.7, 0.45], [0.7, -0.7, 0.45]]) { c.save(); c.translate(sx, y0); c.rotate(Math.atan2(dy, dx)); c.beginPath(); c.moveTo(-L * l, 0); c.lineTo(0, -L * 0.06); c.lineTo(L * l, 0); c.lineTo(0, L * 0.06); c.closePath(); c.fill(); c.restore(); }
      c.restore();
    }
  });
  // KAKSI VAARAA metsänrajan takana (kortti 21): ilmaperspektiivi, takimmainen vaalea ja sininen, etummainen tummempi; pehmeät pitkät selänteet kuusihampaisella reunalla.
  // Maisemaa: vain kamera siirtää (parallaksi), ei musiikkisidontaa. Selänne madaltuu auringon kohdalla, jotta aurinko näkyy laaksossa. Peilikuva lampeen kuten metsänrajalla (pinta liikkumaton).
  const vaaraKerros = (D, h, siemen, vari, valoV, hammas, peilia) => K.taso(D, (c) => {
    const y0 = yS(D) + 2, shore = K.tasolle(K.nakyma(0, yS(4.6) + 2, 4.6), D)[1], sx = K.tasolle(K.nakyma(aurinko[0], aurinko[1], 60), D)[0];
    const prof = (x) => {
      const u = (x + 2500) / 7500; let v = 0;
      for (let i = 0; i < 3; i++) { const a = hash(siemen + i * 3.1), fr = 0.7 + i * 1.1 + a * 0.6; v += (0.6 / (i + 1)) * (0.5 + 0.5 * Math.cos((u * fr + a) * 2 * Math.PI)); }
      const kuusi = hammas * (hash(Math.floor(x / 34) + siemen * 7) * 0.7 + 0.3) * (1 - Math.abs(((x / 34) % 1) * 2 - 1));   // kuusihampaat
      return Math.max(0.02, (v / 1.1) * (1 - 0.88 * Math.exp(-(((x - sx) / 330) ** 2))) + kuusi);
    };
    const o = { x0: -2500, x1: 5000, y: y0, h, siemen, vari, valoVari: valoV, valo: 2, alas: shore - y0, profiili: prof };
    c.save(); c.beginPath(); c.rect(-9e3, -9e3, 3e4, 9e3 + shore); c.clip(); K.vaara(c, o); c.restore();
    for (let i = 0; i < 3; i++) {
      c.save(); c.beginPath(); c.rect(-9e3, shore + i * 24, 3e4, 24); c.clip();
      c.globalAlpha = peilia * (1 - 0.3 * i); c.translate(3 * Math.sin(i * 2.1 + siemen), 2 * shore); c.scale(1, -1);
      K.vaara(c, o); c.restore();
    }
  });
  vaaraKerros(24, 270, 5, P.vaaraTaka, P.vaaraTakaV, 0.03, 0.2);
  vaaraKerros(12, 120, 33, P.vaaraEtu, P.vaaraEtuV, 0.045, 0.24);
  // vastaranta: metsä, jonka latvoja okra valo koskettaa
  K.taso(6,(c) => K.vaara(c, { x0: -2500, x1: 5000, y: yS(6) + 2, h: 60, siemen: 4, vari: P.harju, valoVari: P.metsaValo, valo: 2, alas: 2 }));
  K.taso(4.6, (c) => (c.beginPath(), c.rect(-9e3, -9e3, 3e4, 9e3 + yS(4.6) + 2), c.clip(), K.metsanreuna(c, { x0: -2500, x1: 5000, y: yS(4.6) + 2, h: 70, siemen: 9, vari: P.metsa, valoVari: P.metsaValo, valo: 2.5, tiheys: 1.3 })));
  // metsänrajan PEILIKUVA tyynessä vedessä (pystypeilaus rantaviivan ympäri, kolme vaakakaistaa joilla paikallaan pysyvä väre, himmenee syvemmälle; urkupiste: pinta ei liiku)
  K.taso(4.6, (c) => {
    const y0 = yS(4.6) + 2;
    for (let i = 0; i < 3; i++) {
      c.save(); c.beginPath(); c.rect(-9e3, y0 + i * 24, 3e4, 24); c.clip();
      c.globalAlpha = 0.3 * (1 - 0.3 * i); c.translate(3 * Math.sin(i * 2.1 + 0.6), 2 * y0); c.scale(1, -1);
      K.metsanreuna(c, { x0: -2500, x1: 5000, y: y0, h: 70, siemen: 9, vari: P.metsa, valoVari: P.metsaValo, valo: 2.5, tiheys: 1.3 });
      c.restore();
    }
  });
  K.taso(4.55, (c) => { c.fillStyle = 'rgba(40,50,60,0.25)'; c.fillRect(-2500, yS(4.6) + 2, 7500, 28); });

  // joutsenet (lammella ja ilmassa) omilla syvyyksillään
  const roiske = (c, x, y, k, u) => {   // siivenlyönti veteen: kaari pisaroita ja rengas
    const v = clamp(u / 1.2, 0, 1); if (v <= 0 || v >= 1) return;
    c.globalAlpha = 1 - v; c.fillStyle = P.roiske;
    for (let i = 0; i < 12; i++) { const a = Math.PI * (0.15 + 0.7 * hash(i * 3.1)), r = 160 * k * v * (0.5 + 0.5 * hash(i * 1.7)); c.beginPath(); c.ellipse(x + Math.cos(a) * r * (i % 2 ? 1 : -1), y - Math.sin(a) * r * (1 - v) * 1.2, 4 * k, 4 * k, 0, 0, 2 * Math.PI); c.fill(); }
    c.strokeStyle = P.roiske; c.lineWidth = Math.max(1, 3 * k); c.beginPath(); c.ellipse(x, y, 120 * k * v + 20 * k, (120 * k * v + 20 * k) * 0.12, 0, 0, 2 * Math.PI); c.stroke();
    c.globalAlpha = 1;
  };
  const FLAP = 0.8;                                                         // siivenlyönnin vaihe = yksi monotoninen integraali (kierrosta)
  const vaiheL = (L, tt) => V.siipi.paikka(tt) * FLAP + hash(L.siemen) * 3;
  const pisara = (c, x, y, k, a) => { c.globalAlpha = Math.max(0, 1 - a / 0.7) * 0.9; c.fillStyle = P.roiske; c.beginPath(); c.ellipse(x, y, 3.4 * k, 3.4 * k, 0, 0, 2 * Math.PI); c.fill(); c.globalAlpha = 1; };
  for (const L of V.linnut) {
    const q = lintu(L, t);
    K.maailma(q.D, (c) => {
      if (!K.nakyy(q.D)) return;
      const [x, y, k] = K.p3(q.X, q.Y, q.D), ks = SWAN_K * k;   // oikea koko: joutsenen pituus (pyrstö-nokka, kaula ojossa 240 yks) = 0.8 x hänen pituutensa samalla syvyydellä; kauempana pienempi samassa perspektiivissä (k = 1/(D-s))
      if (y < -400 || x < -600 || x > 2600) return;
      const fl = vaiheL(L, t), yw = K.p3(q.X, 0, q.D)[1];
      const peite = 1;   // ei häivytystä: lintu on aina täysin näkyvä ja kulkee jatkuvaa rataa (syvyys D > hänen, joten hän peittää linnun, ei toisinpäin)
      c.save(); c.globalAlpha = peite;
      // peiliheijastus suoraan alle (ei heittovarjoa veteen): pystypeilaus vesiviivan ympäri, 5 kaistaa joiden vaakasiirto on paikallaan pysyvä väre (urkupiste: pinta ei liiku), himmenee syvemmälle
      if (q.tila < 2) {
        const parm = { kal: q.kal, e: q.e, siipi: fl, avaus: q.avaus, amp: q.amp, jalka: 0, fl, nosta: q.nosta, lift: q.lift, agua: q.lift + q.Y * k / ks };
        for (let i = 0; i < 5; i++) {
          c.save(); c.beginPath(); c.rect(x - 220 * ks, yw + (i * 24 + 1) * ks, 440 * ks, 25 * ks); c.clip();
          c.globalAlpha = peite * 0.22 * (1 - 0.14 * i); c.translate(2.6 * ks * Math.sin(i * 2.1 + L.siemen * 1.7), 2 * yw); c.scale(1, -1);
          joutsen(c, x, y - q.lift * ks, ks, parm, 1);
          c.restore();
        }
      }
      // jalkojen roiskeet: jäävät veteen sinne, missä jalka osui (kulkevat hitaasti taakse, putoavat)
      if (q.tila >= 1 && q.u < 0.6) {
        const rate = Math.max((fl - vaiheL(L, t - 0.05)) / 0.05, 0.3), n1 = Math.floor(fl * 2);
        for (let j = n1; j > n1 - 3; j--) {
          const tj = t - (fl * 2 - j) / (2 * rate), a = t - tj, qj = lintu(L, tj);
          if (qj.u > 0.3 || a > 0.7) continue;
          const [xj, yj, kj] = K.p3(qj.X, 0, qj.D);
          for (let i = 0; i < 4; i++) { const hv2 = hash(L.siemen * 3.7 + j * 1.3 + i); pisara(c, xj - (20 + 50 * hv2) * a * kj - 12 * i * kj, yj - Math.max(0, 110 * hv2 * a - 260 * a * a) * kj - 2 * kj, kj, a); }
        }
      }
      joutsen(c, x, y - q.lift * ks, ks, { kal: q.kal, e: q.e, siipi: fl, avaus: q.avaus, amp: q.amp, jalka: q.jalka, fl, nosta: q.nosta, lift: q.lift, agua: q.lift + q.Y * k / ks }, 1);
      if (L.viimeinen) { const [rx, ry] = K.p3(L.X + 260, 0, L.D); roiske(c, rx, ry, k * 1.4, t - L.tL); }
      c.restore();
    });
  }

  // lautasten rengasaallot: iskun hetkellä (korkea_isku_ehdokas) rengas lähtee vedessä nousevan joutsenen ponnistuskohdasta, laajenee hidastuen
  // (R = Rmax (1 - e^(-a/0.7))) ja sammuu iskun kaiun mukana; sisempi toinen rengas 0.22 s myöhemmin; valorengas auringon puolelta kirkkaampi
  for (const r of V.rengas) {
    const a = t - r.t, T = r.kaiku * 1.5 + 0.6;
    if (a < 0 || a > T) continue;
    K.maailma(r.D + 0.002, (c) => {
      if (!K.nakyy(r.D)) return;
      const [x, y, k] = K.p3(r.X, 0, r.D), al = r.voima01 * (1 - smooth(0.25, 1, a / T)) * smooth(0, 0.05, a);
      for (const [dl, sk] of [[0, 1], [0.22, 0.62]]) {
        const aa = a - dl; if (aa <= 0) continue;
        const R = (300 + 420 * r.voima01) * sk * (1 - Math.exp(-aa / 0.7)) * k, ry = R * 0.11;
        c.save(); c.globalAlpha = Math.min(1, al * (dl ? 0.7 : 1));
        c.strokeStyle = P.vesiTumma; c.lineWidth = Math.max(1, 5 * k); c.beginPath(); c.ellipse(x - 1.5 * k, y + 1.5 * k, R, ry, 0, 0, 2 * Math.PI); c.stroke();
        c.strokeStyle = P.aurinko; c.lineWidth = Math.max(1.2, 3.4 * k); c.beginPath(); c.ellipse(x, y, R, ry, 0, 0, 2 * Math.PI); c.stroke();
        c.strokeStyle = P.hehku; c.lineWidth = Math.max(1, 6 * k); c.globalAlpha *= 0.5; c.beginPath(); c.ellipse(x, y, R, ry, 0, Math.PI * 1.1, Math.PI * 1.95); c.stroke();   // valon puoli (aurinko oikealla takana)
        c.restore();
      }
    });
  }

  // ranta: ruohokaista ja pitkospuut
  const rantaY = (c, D, vari, amp, f1, f2, ph) => {   // vaihteleva rantaviiva: maailman X:n funktio, ei aikaa
    const d = Math.max(D - K.s, 1e-3), P0 = K.P[0] - 960;
    c.fillStyle = vari; c.beginPath(); c.moveTo(-100, 2000);
    for (let x = -100; x <= 2020; x += 30) { const X = (x - 960) * d + P0, [, y, k] = K.p3(X, 0, D); c.lineTo(x, y + amp * k * (Math.sin(X * f1 + ph) + 0.6 * Math.sin(X * f2 + 2 * ph) - 0.3)); }
    c.lineTo(2020, 2000); c.closePath(); c.fill();
  };
  K.maailma(1.1, (c) => {
    rantaY(c, 1.12, P.ruohoV, 9, 0.0042, 0.013, 1.0);
    rantaY(c, 1.05, P.ruoho, 7, 0.0031, 0.011, 2.3);
    const tw = tuuliK(0.5);
    // mättäät rannassa: tumma sammalmätäs ja valoreuna
    for (let i = 0; i < 110; i++) { const X = -1300 + (XPIDE + 2600) * hash(i * 1.7 + 0.3), D = 1.03 + 0.08 * hash(i * 4.1); if (!K.nakyy(D)) continue; const [x, y, k] = K.p3(X, 0, D); if (x < -120 || x > 2040) continue;
      const rx = (26 + 40 * hash(i * 2.9)) * k, ry = (7 + 9 * hash(i * 6.3)) * k, gy = y + 3 * k;
      // mätäs: kupu (ei tummaa levyä), heittovarjo vasemmalle maahan, valoreuna oikealle (aurinko)
      K.heittoVarjo(c, { x, y: gy, alfa: 0.5, kehys: [x - rx - 2, gy - ry * 1.2 - 2, x + rx + 2, gy + 2] }, (b) => { b.beginPath(); b.ellipse(x, gy, rx, ry * 1.1, 0, Math.PI, 2 * Math.PI); b.closePath(); b.fill(); });
      c.fillStyle = '#6A5D3A'; c.beginPath(); c.ellipse(x, gy, rx, ry * 1.1, 0, Math.PI, 2 * Math.PI); c.closePath(); c.fill();
      c.fillStyle = '#85774F'; c.beginPath(); c.ellipse(x + rx * 0.16, gy, rx * 0.78, ry * 0.9, 0, Math.PI, 2 * Math.PI); c.closePath(); c.fill(); }
    c.strokeStyle = P.ruohoValo; c.lineWidth = 1.4;
    c.beginPath();
    for (let i = 0; i < 520; i++) { const X = -1400 + (XPIDE + 3000) * hash(i * 2.3), D = 1.02 + 0.1 * hash(i * 5.1); if (!K.nakyy(D)) continue; const [x, y, k] = K.p3(X, 0, D); if (x < -80 || x > 2000) continue; const h = (14 + 16 * hash(i)) * k; c.moveTo(x, y); c.quadraticCurveTo(x, y - h * 0.6, x + tw * h * 0.5, y - h); }
    c.stroke();
  });
  // etuala hänen edessään (lähempänä kameraa kuin hän): heinätupsut ja kaislaryhmät koko matkalta, tummempia ja suurempia mitä lähempänä
  K.maailma(0.85, (c) => {
    const kk = K.p3(0, 0, 0.85), y0 = kk[1] + 18 * kk[2];
    K.heittoVarjo(c, { x: 0, y: y0, alfa: 0.4, kehys: [-260, y0 - 75 * kk[2], 2180, y0 + 2] }, (b) => {   // kaislojen heittovarjot maahan (sama valo kuin hahmolla), ennen kaisloja
      for (let i = 0; i < 150; i++) { const X = -1400 + (XPIDE + 2800) * (i + 0.5 * hash(i * 3.3)) / 150, [x, y, k] = K.p3(X, 0, 0.85); if (x < -200 || x > 2120) continue;
        K.kaislat(b, { x0: x - 45 * k, x1: x + 45 * k, y: y + 18 * k, h: (34 + 30 * hash(i * 5.1)) * k, n: 7, siemen: 40 + i, taipuma: tuuliK(0.25 + 0.2 * hash(i)), vari: '#5B5434', paksuus: 0.9 * k }); }
    });
    for (let i = 0; i < 150; i++) { const X = -1400 + (XPIDE + 2800) * (i + 0.5 * hash(i * 3.3)) / 150, [x, y, k] = K.p3(X, 0, 0.85); if (!K.nakyy(0.85) || x < -200 || x > 2120) continue;
      K.kaislat(c, { x0: x - 45 * k, x1: x + 45 * k, y: y + 18 * k, h: (34 + 30 * hash(i * 5.1)) * k, n: 7, siemen: 40 + i, taipuma: tuuliK(0.25 + 0.2 * hash(i)), vari: '#5B5434', paksuus: 0.9 * k }); }
  });
  K.maailma(0.6, (c) => {
    const kk = K.p3(0, 0, 0.6), y0 = kk[1] + 18 * kk[2];
    K.heittoVarjo(c, { x: 0, y: y0, alfa: 0.4, kehys: [-320, y0 - 80 * kk[2], 2240, y0 + 2] }, (b) => {
      for (let i = 0; i < 40; i++) { const X = -1500 + (XPIDE + 3000) * (i + 0.6 * hash(i * 2.1)) / 40, [x, y, k] = K.p3(X, 0, 0.6); if (x < -300 || x > 2220) continue;
        K.kaislat(b, { x0: x - 70 * k, x1: x + 70 * k, y: y + 18 * k, h: (46 + 28 * hash(i * 3.7)) * k, n: 9, siemen: 80 + i, taipuma: tuuliK(0.3 + 0.15 * hash(i)), vari: P.kaisla, paksuus: 1.0 * k }); }
    });
    for (let i = 0; i < 40; i++) { const X = -1500 + (XPIDE + 3000) * (i + 0.6 * hash(i * 2.1)) / 40, [x, y, k] = K.p3(X, 0, 0.6); if (!K.nakyy(0.6) || x < -300 || x > 2220) continue;
      K.kaislat(c, { x0: x - 70 * k, x1: x + 70 * k, y: y + 18 * k, h: (46 + 28 * hash(i * 3.7)) * k, n: 9, siemen: 80 + i, taipuma: tuuliK(0.3 + 0.15 * hash(i)), vari: P.kaisla, paksuus: 1.0 * k }); }
  });
  K.maailma(PIT.D + 0.01, (c) => {
    const d0 = PIT.D - 0.025, d1 = PIT.D + 0.025;
    for (let i = -8; i < 60; i++) {
      const Xa = i * 190, Xb = Xa + 175;
      if (Xa > XL + 150) break;
      const p = (X, Y, D) => K.p3(X, Y, D);
      const A1 = p(Xa, PIT.Y, d0), B1 = p(Xb, PIT.Y, d0), B2 = p(Xb, PIT.Y, d1), A2 = p(Xa, PIT.Y, d1), A3 = p(Xa, PIT.Y - 8, d0), B3 = p(Xb, PIT.Y - 8, d0);
      if (Math.max(A1[0], B1[0], A2[0], B2[0]) < -200 || Math.min(A1[0], B1[0], A2[0], B2[0]) > 2200) continue;
      {   // korotetun lankun heittovarjo maahan (lankku PIT.Y yli maan; varjo = jalanjälki siirrettynä valosta poispäin)
        const g1 = p(Xa, 0, d0), g2 = p(Xb, 0, d0), g3 = p(Xb, 0, d1), g4 = p(Xa, 0, d1), dx = K.valo.heitto[0] * PIT.Y * g1[2], dy = K.valo.heitto[1] * PIT.Y * g1[2];
        c.save(); c.globalCompositeOperation = 'multiply'; c.globalAlpha = 0.5; c.fillStyle = K.valo.varjo; c.translate(dx, dy);
        c.beginPath(); c.moveTo(g1[0], g1[1]); c.lineTo(g2[0], g2[1]); c.lineTo(g3[0], g3[1]); c.lineTo(g4[0], g4[1]); c.closePath(); c.fill(); c.restore();
      }
      c.fillStyle = P.kylki; c.beginPath(); c.moveTo(A1[0], A1[1]); c.lineTo(B1[0], B1[1]); c.lineTo(B3[0], B3[1]); c.lineTo(A3[0], A3[1]); c.fill();
      c.fillStyle = P.kansi; c.beginPath(); c.moveTo(A1[0], A1[1]); c.lineTo(B1[0], B1[1]); c.lineTo(B2[0], B2[1]); c.lineTo(A2[0], A2[1]); c.fill();
      const m = p((Xa + Xb) / 2, PIT.Y, PIT.D); c.strokeStyle = P.kansiV; c.lineWidth = Math.max(0.8, 1.2 * m[2]); c.beginPath(); c.moveTo(A1[0], (A1[1] + A2[1]) / 2); c.lineTo(B1[0], (B1[1] + B2[1]) / 2); c.stroke();
    }
  });

  // Kullervo
  const HA = (() => {
    const X = hanenX(V, t), x = 960 + X, y = VR - PIT.Y;
    const juoksu = juoksuK(V, t);
    const seis = smooth(V.tStop - 0.6, V.tStop + 0.6, t);
    const sykli = V.faasi(t);
    const tp = TOIMINNOT.tasapaino(1, {});
    // katse ylös: parvien nousut, aksentti_B_116 ja fermaatit (melodia = katse); lopussa katse seuraa viimeistä joutsenta
    const katse = Math.max(S.ennakoi(V.katseT, t, { ennen: 0.4, jalkeen: 1.2 }), V.hid(t), smooth(V.tStop - 0.3, V.tStop + 0.8, t));
    const kaipuu = smooth(V.tStop - 0.2, V.tStop + 1.0, t);
    let asento = kavely(sykli);
    const ilmeK = { luomiAukko: 0.6, kulmaSisa: 0.3, suuKaari: 0.1 }, ilmeJ = { luomiAukko: 0.85, kulmaSisa: 0.35, kulmaUlko: 0.4, suuAukko: 0.3, suuKaari: 0.35, katseY: -0.2, katseX: 0.2 };
    let ilme = sekoitaIlme(ilmeK, ilmeJ, juoksu);
    ilme = sekoitaIlme(ilme, { ...ilme, katseY: -0.8, luomiAukko: 0.95, kulmaSisa: 0.5 }, katse);
    ilme = sekoitaIlme(ilme, sekoitaIlme(ILMEET.orpo, ILMEET.ihmetys, 0.3), kaipuu * 0.8);
    asento = { ...asento, s1: asento.s1 + 6 * juoksu, paa: asento.paa - 12 * juoksu - 12 * katse, kaula: asento.kaula - 5 * katse, ilme };
    // KÄDET: kyljillä kävelyn/juoksun mukana (kavely-sykli) lähi- ja puolikuvassa. Kädet levälle (rigin kadetLevalle, kämmenet alas) VAIN laajassa kuvassa juoksun aikana
    // (hahmo alle noin 25 % kuvan korkeudesta: HK * zoom / 1080 < 0.25, pehmeä reuna 0.25..0.32); kämmen-lyönti = nousevan parven siipi (sama cue, sama iskuvaihe vaiheL)
    {
      let Lc = null; for (const L of V.johtajat) if (L.tL - 0.35 <= t) Lc = L;
      const env = juoksu * S.ennakoi(V.liftT, t, { ennen: 0.35, jalkeen: 3.0 }) * (1 - V.hid(t)) * (1 - smooth(V.tStop - 0.8, V.tStop, t));
      const w1 = Lc ? siipiW(vaiheL(Lc, t - 0.12)) : 0.5;
      const osuusKuvasta = HK * kamera(t, S, V).zoom / 1080, laaja = 1 - smooth(0.25, 0.32, osuusKuvasta);
      const vn = clamp(V.xK * V.kulku.vauhti(t) / 230, 0, 1);
      const lev = laaja * juoksu * (1 - V.hid(t)) * (1 - smooth(V.tStop - 0.8, V.tStop, t)) * (1 - 0.3 * env * w1);
      if (lev > 0.001) asento = { ...sekoitaAsento(asento, TOIMINNOT.kadetLevalle(1, { pohja: asento }), lev), ilme: asento.ilme };
      asento = { ...asento, s1: asento.s1 + 7 * vn * juoksu, s2: asento.s2 + 4 * vn * juoksu };
    }
    if (seis > 0) {
      // lopussa hän pysähtyy lammen reunaan ja katsoo perään: tähystys (kasiSilmille) kerran, pysyy loppuun (tLoppu)
      const pohjaL = { ...ASENNOT.leveasti, vE: ASENNOT.seisoo.vE, vT: ASENNOT.seisoo.vT, kE: ASENNOT.seisoo.kE, kT: ASENNOT.seisoo.kT, kPeiliE: 0, kPeiliT: 0, paa: -9 - 26 * katse, kaula: -2 - 10 * katse, ilme: ilmeObj(asento.ilme) };
      const tah = { ...TOIMINNOT.kasiSilmille(1, { pohja: pohjaL }), ilme: ilmeObj(asento.ilme) };
      asento = sekoitaAsento(asento, tah, seis * smooth(V.tStop + 0.2, V.tStop + 1.4, t));
      asento.ilme = ilmeObj(asento.ilme);
    }
    const vnW = clamp(V.xK * V.kulku.vauhti(t - 0.1) / 230, 0, 1) * juoksu;   // huivin pää: tuuli + vauhti (kulku = S.voima, inertia), kuten K11 talvi: 0.6
    const w = (d) => -(0.25 + 0.6 * V.tuuliH(t - d) + 0.45 * vnW);
    return { x, y, asento: { ...asento, talvi: 0.6 }, tuuli: w(0), tuuliHelma: w(0.55), tuuliTukka: w(0.2) };
  })();
  // hahmo omalla tasollaan; hänen heittovarjonsa piirretään lankkujen JÄLKEEN (taso 0.99), koska lankut (0.995) peittivät sen hahmon omassa tasossa
  K.taso(D_H, (c) => K.hahmo(c, { x: HA.x, y: HA.y, korkeus: HK, suunta: 1, asento: HA.asento, tuuli: HA.tuuli, tuuliHelma: HA.tuuliHelma, tuuliTukka: HA.tuuliTukka, varjoAlfa: 0 }));
  K.maailma(PIT.D + 0.005, (c) => {
    const hv = K.nakyma(HA.x, HA.y, D_H), g = hv[2];
    K.heittoVarjo(c, { x: hv[0], y: hv[1], alfa: 0.5, kehys: [hv[0] - 1.5 * HK * g, hv[1] - 1.1 * HK * g, hv[0] + 1.5 * HK * g, hv[1] + 6 * g], leike: (cc) => cc.rect(-600, hv[1] - 5 * g, 3200, 3000) }, (b) => {
      b.translate(hv[0], hv[1]);
      piirraKeho(b, { x: 0, y: 0, korkeus: HK * g, asento: HA.asento, suunta: 1, tuuli: HA.tuuli, tuuliHelma: HA.tuuliHelma, tuuliTukka: HA.tuuliTukka, maa: false, siluetti: K.valo.varjo });
    });
  });

  // etuala: kaislat (tumma kehysmassa alakulmissa)
  K.pysyva((c) => {   // dolly (zoom jopa 6.4) ohittaisi syvyydet 0.3-0.5 ja kaislat katoaisivat 339-369 s: kehys pysyy kuvassa koko kohtauksen
    K.heittoVarjo(c, { x: 0, y: 1180, alfa: 0.35, kehys: [-700, 760, 4300, 1182] }, (b) => {
      K.kaislat(b, { x0: -600, x1: 300, y: 1180, h: 380, n: 36, siemen: 5, taipuma: tuuliK(0.3), vari: P.kaisla });
      K.kaislat(b, { x0: 2700, x1: 4200, y: 1180, h: 360, n: 40, siemen: 9, taipuma: tuuliK(0.35), vari: P.kaisla });
    });
    K.kaislat(c, { x0: -600, x1: 300, y: 1180, h: 380, n: 36, siemen: 5, taipuma: tuuliK(0.3), vari: P.kaisla });
    K.kaislat(c, { x0: 2700, x1: 4200, y: 1180, h: 360, n: 40, siemen: 9, taipuma: tuuliK(0.35), vari: P.kaisla });
  });
  // etualan kehys: tummat kaislat alareunassa vasemmalla (maailmaan sidottu, tuuli = orkesterikanava); ei kuvan ainoa valkoinen
  K.pysyva((c) => {
    const yb = 1100;
    K.kaislat(c, { x0: -60, x1: 330, y: yb, h: 330, n: 30, siemen: 21, taipuma: tuuliK(0.3), vari: '#1F2624', paksuus: 1.5 });
    K.kaislat(c, { x0: 200, x1: 470, y: yb, h: 200, n: 14, siemen: 27, taipuma: tuuliK(0.4), vari: '#1F2624', paksuus: 1.3 });
  });
  K.pysyva((c) => {
    K.heittoVarjo(c, { x: 0, y: 1200, alfa: 0.35, kehys: [1450, 840, 2260, 1202] }, (b) => K.kaislat(b, { x0: 1500, x1: 2200, y: 1200, h: 330, n: 22, siemen: 3, taipuma: tuuliK(0.2), vari: P.kaisla2, paksuus: 1.3 }));
    K.kaislat(c, { x0: 1500, x1: 2200, y: 1200, h: 330, n: 22, siemen: 3, taipuma: tuuliK(0.2), vari: P.kaisla2, paksuus: 1.3 });
  });
}
const lerp3 = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));

const kortti = teeKortti({
  id: 'k12', otsikko: 'Suolampi, joutsenet', paletti: P,
  valo: { kohti: [0.88, -0.32], vari: '#E6CFA0', varjo: '#323A46', heitto: [-0.6, 0.1], reuna: 0.55, savy: 0.15 },
  horisontti: HOR, vesiraja: VR,
  valmistele, kamera, piirra,
});
export const { id, frag, uniformit, laatu } = kortti;
export const alusta = async (S) => {   // rytmin_vaihdot (mitatut rytmin vaihtokohdat) ladataan ennen kuin kohtaus valmistellaan
  const vast = await fetch(`/annotations/soitinryhmat_${S.meta.paketti}.json`);
  if (!vast.ok) throw new Error('k12: soitinryhmat-tiedostoa ei löytynyt');
  RYTMI = await vast.json();
  return kortti.alusta(S);
};
