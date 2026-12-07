// k13 "Ensilumi" – versio 4 (käsikirjoitus v3 K13, §3.8 + tuottajan korjauskierros). Kirjasto: visual/kortti.js, kortti: kortti_esine.js.
// Sama lampi kuin K12. HAN EI HALUA MITAAN (ainoa hetki, kun hän ei yritä): aurinko murtautuu (aksentti_A_039), hän nostaa kasvot valoon ja
// sitten kämmenen; pitää sitä ojossa koko pidetyn soinnun (pitkat H3). Hiutale laskeutuu kämmenelle ehjänä, pizzicatot ovat hiutaleita jotka
// putoavat veteen renkaiksi. Joutsenen varjo pyyhkii yli (aksentti_A_040), hiutale sulaa. Hän polvistuu ja koskettaa sormella rannan jäätyvää
// lätäkköä; rytmin vaihdossa (hän tajuaa joulukuun) jää halkeaa sormen alta: mihin hän koskee, se hajoaa. Pilvi palaa, valo kylmenee, lampi
// jäätyy reunoilta. Kortti (ruutu 7): lähikuvaleikkaus käsiin, peukalo siirtyy ruudusta 6 ruutuun 7; sitten hän kävelee pois.
// VARJO lasketaan auringosta ja hahmon paikasta joka ruudussa; pituus ja voimakkuus seuraavat auringon näkyvyyttä (pilven alla vain kosketusvarjo).
// Asu jatkuu: villahuivi (talvi 0.6 kuten K11) ja hengityshöyry tahdinalkujen tahtiin.
// VALONLÄHDE: matala aamuaurinko AURINKO (430,400) kuvassa vasemmalla horisontin tuntumassa; varjot lankeavat siitä poispäin (oikealle, katsojaa kohti) ja heikkenevät pilven alla (sunVis).
// Käyttö: visual/index.html?kohtaus=k13
//
// ANKKURITAULUKKO (CLAUDE.md 1)
//   kuvan tapahtuma / liike                           | cue / kanava                                      | aikavakio
//   -- viisi musiikkikerrosta --
//   1 PULSSI: hänen askeleensa kävelyssä               | tahdin_alut (aloitus) + iskut (yksi askel per isku) | Hermite, alku nopeudesta 0
//     kortin nosto, leikkaus, laskeminen, peukalo      | tahdin_alut (1. ja 2. rytmin vaihdon jälkeen)     | nosto 0.7 s ennen, peukalo 0.55 s, lasku 0.8 s
//     hengityshöyry: yksi uloshengitys per tahdin alku | tahdin_alut                                       | 2.0 s
//   2 MELODIA: hymy (epäröivä teema, ensin vähän)      | sivuteema_b_3 .. fermaatti_028                    | smooth; syvenee f28:ssa 2.2 s
//     katse/pää: aurinkoon, kämmeneen, joutsenta, jäähän | aksentti_A_039, korkea_askel_042, aksentti_A_040  | 1.4 / 2.2 / 0.7 s
//   3 BASSO/maa: pilven eteneminen, valon jäähtyminen, jään kasvu | S.voima(0.3+matala) (matalat jouset), dim_aalto_031 .. loppu; jää tasanne_021 .. loppu | massa 2 kitka 1.5
//   4 SOITIN: jouset = lumi ja tuuli (orkesteri_aanekkyys S.voima); fagotit+matalat = pilvi ja jää (yllä)
//             huilu/korkea = kiiltopylvään välke (S.pehmea korkea) ja hengitys (hartiat) | korkea              | 0.15 / 0.8 s ; 0.6 / 1.4 s
//             kayratorvet, muut_vasket: ≈0 tutissa, ei käytetä; puupuhaltimet ≈0 → teemaesiintymä sivuteema_b_3 kantaa; jouset_pizz heikko → cuet kantavat
//   5 PIDETYT: kämmen ojossa pidetyn soinnun ajan      | pitkat H3 (388.7–405.7) alku .. loppu             | nousu tIn → sbA+0.6, lasku loppu+2 s
//              reunavalo tukassa kasvaa                 | fermaatti_027                                     | 1.5 s
//   -- cuet --
//   valo: pilven varjon reuna pakenee kaukaa lähelle    | aksentti_A_039                                    | 0.9 s (kova raja)
//   tuuli, sara, vesi (kaislat nykäisevät)              | korkea_isku_ehdokas_023 (S.ennakoi), orkesteri    | gauss 1.6 s
//   kamera sisään + sulka alkaa leijua                  | korkea_askel_042 .. tasanne_020 / fermaatti_028   | integroitu orkesteri
//   hengitys / ele                                      | korkea_pois_011, korkea_askel_043, korkea_sisaan_012 (korkea-kanava) | 0.6 / 1.4 s
//   kämmen ojentuu, kamera lähikuvaan                   | tasanne_020                                       | smooth
//   hiutale kämmenelle, ehjänä; sulka veteen            | fermaatti_028 alku .. loppu                       | 1.2 s
//   hiutale putoaa veteen renkaaksi (6 kpl)             | aksentti_B_129,130,131,132,133 + subito_f_019     | putoaa 2.4 s tasaisella vauhdilla, rengas 1.8 s
//   joutsenen varjo hahmon yli, hiutale sulaa           | aksentti_A_040                                    | 1.1 s
//   kämmen laskee                                       | korkea_askel_043 / pitkat.loppu                   | 2 s
//   hän polvistuu ja koskettaa lätäkön jäätä            | aksentti_A_040+0.9 .. rytmi_vaihto-huippu         | 1.4 s alas; kosketus pysyy
//   jää halkeaa sormen alta, hän säpsähtää ja nousee    | rytmi_vaihto-kanavan huippu (rytmin vaihto 409.46)| halkeama 0.5 s; nousu 0.9 s
//   (HUOM: tuottajan pyyntö "halkeaa matala_askel_021:ssä" ristiriidassa aikavälin 406.5–409.5 kanssa: matala_askel_021 on 414.8 → sidottu rytmin vaihtoon; matala_askel_021 halkaisee kaukorannan jään)
//   pilvi etenee, aurinko peittyy, valo kylmenee        | dim_aalto_031 (tyyntyy) .. loppu, matalat jouset  | S.voima
//   lampi jäätyy reunoilta (lähi- ja kaukoranta)        | tasanne_021 .. loppu                              | S.voima
//   jään halkeama kaukorannalta                         | matala_askel_021                                  | 0.3 s
//   kamera: laaja, sisään, puoli, (leikkaus kortti), kävely | yllä olevat                                   | smooth
// Pisin väli ilman tekoa: noin 1.5 s (polvistuminen ja kosketus täyttävät jakson 406.5–409.5).
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { TOIMINNOT, ASENNOT, piirraKeho, kavely, sekoitaAsento } from '../keho.js';
import { ILMEET, sekoita as sekoitaIlme } from '../hahmo.js';
import { korttiKuvaKehoon, piirraKortinKadet, piirraKorttiEsine, ruudunKeski, KORTTI_SUHDE } from './kortti_esine.js';

const KORTTI_D = 0.0124;                        // päällyskerroksen avain (sisäkuva), kuten k07
const HOR = 520, VR = 780;
const HK = 240, HX = 260;                       // hahmo rannalla (viitetaso), kasvot vasemmalle aurinkoa kohti
const ASKEL = 4.4 * HK / 7.5;                   // kävelysykli (kaksi askelta) px: jalat eivät liu'u
const ZOOM = { keski: 2.1, lahi: 5.4, puoli: 2.7, kavely: 2.2 };
const VALO = 0.9;                               // valon reunan kulku kaukaa lähelle (s)
const AURINKO = [430, 400];
const ZS = 900, VARJO_PIT = 1.6;                // auringon etäisyys taakse (maan tasossa) ja varjon pituus korkeutta kohti
const HIUTALE_T = 2.4, RENGAS_T = 1.8, HOYRY_T = 2.0;
const RENGAS_PAIKAT = [[-40, 1.35], [110, 1.5], [-120, 1.3], [20, 1.6], [-60, 2.0], [-250, 2.8]];   // [X, D] aikajärjestyksessä
const TALVI = 0.6;                               // villahuivi (keho.js: talvi > 0.3), kuten K11

const P = {
  tausta: '#2E2C30',
  taivas: ['#E9DCC0', '#F3E7CC', '#FAF0DA', '#FFF7E6'], aurinko: '#FFFBF0', kehat: ['#FBEFD2', '#F5E2B8'],
  pilvi: '#CFC6B8', pilviV: '#A9A7A8', pilviReuna: '#FFF4DC',
  metsa: '#4E4F55', metsaLumi: '#F4F0E6', harju: '#8F8C90',
  vesi: ['#FBF1DC', '#EADFC6', '#CFC8B8', '#A9ABAA', '#8F9499'], kiilto: '#FFFBF0',
  lumi: '#F6F3EC', lumiV: '#BFC6CF', ruoho: '#8A7A5C',
  kaisla: '#3E3B38', sulka: '#FFFFFF',
  harmaa: { taivas: ['#7D8794', '#98A0A6', '#B3B2A8', '#C7BFA9'], vesi: ['#B9B4A3', '#99A0A3', '#7D8893', '#66717D', '#56616C'], lumi: '#B9BCBC', metsa: '#3F474F', harju: '#5E6670' },
};

const KORTTI_KUVA_6 = korttiKuvaKehoon({ valittu: 6, kaydyt: [1, 2, 3, 4, 5], kuluma: 0.6, vari: 'talvi' });
const KORTTI_KUVA_7 = korttiKuvaKehoon({ valittu: 7, kaydyt: [1, 2, 3, 4, 5, 6], kuluma: 0.6, vari: 'talvi' });

function valmistele(S) {
  const ta = (id) => { const c = S.cue(id); return c.t ?? c.alku; };
  const tA = ta('aksentti_A_039'), tIn = ta('korkea_askel_042'), tT20 = S.cue('tasanne_020').alku, tT21 = S.cue('tasanne_021').alku;
  const f27 = S.cue('fermaatti_027'), f28 = S.cue('fermaatti_028'), tA40 = ta('aksentti_A_040'), tLoppu = ta('subito_f_020');
  const dim = S.cue('dim_aalto_031'), tMatala = ta('matala_askel_021');
  const sb = S.teemaEsiintymat('sivuteema_b').find((e) => e.id === 'sivuteema_b_3');
  const pk = (S.ev.pitkat || []).find((p) => p.midi === 59 && p.kesto > 10 && Math.abs(p.alku - tA) < 2) || { alku: tA + 0.7, loppu: tA40 };
  const pizz = S.cuet('aksentti_B').filter((c) => c.aika > tA && c.aika < tLoppu).map((c) => c.aika).concat([ta('subito_f_019')]).sort((a, b) => a - b);
  // rytmin vaihto: rytmi_vaihto-kanavan huippu A_040:n jälkeen
  let tV = tA40, aV = -1;
  for (let x = tA40; x <= tLoppu; x += 0.02) { const a = S.kanava('rytmi_vaihto', x); if (a > aV) { aV = a; tV = x; } }
  const tahditKaikki = (S.ev.tahdin_alut || []).filter((x) => x >= tA - 0.5 && x <= tLoppu);
  const tahdit = (S.ev.tahdin_alut || []).filter((x) => x >= tV + 0.8), b1 = tahdit[0], b2 = tahdit[1], b3 = tahdit[2];
  const isk = (S.ev.iskut || []).filter((x) => x > b3 + 0.1).slice(0, 3);
  // kävelyn askelvaihe: solmut b3 (v=0) ja kolme iskua (v = 0.5 per isku); Hermite, alun tangentti 0 (inertia)
  const KT = [b3, ...isk], KV = KT.map((_, i) => 0.5 * i), n = KT.length - 1;
  const KM = KT.map((_, i) => (i === 0 ? 0 : i === n ? (KV[i] - KV[i - 1]) / (KT[i] - KT[i - 1]) : (KV[i + 1] - KV[i - 1]) / (KT[i + 1] - KT[i - 1])));
  const vk = (t) => {
    if (t <= KT[0]) return 0;
    if (t >= KT[n]) return KV[n] + KM[n] * (t - KT[n]);
    let i = 0; while (t > KT[i + 1]) i++;
    const h = KT[i + 1] - KT[i], u = (t - KT[i]) / h, u2 = u * u, u3 = u2 * u;
    return (2 * u3 - 3 * u2 + 1) * KV[i] + (u3 - 2 * u2 + u) * h * KM[i] + (-2 * u3 + 3 * u2) * KV[i + 1] + (u3 - u2) * h * KM[i + 1];
  };
  const hx = (t) => 960 + HX - vk(t) * ASKEL;
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const et = S.voima((t) => 0.3 + A(t), { massa: 3, kitka: 1.5 });
  const G = (t) => et.paikka(t);
  const osuus = (a, b, t) => clamp((G(t) - G(a)) / Math.max(G(b) - G(a), 1e-6), 0, 1);
  const pil = S.voima((t) => 0.3 + S.kanava('matala', t), { massa: 2, kitka: 1.5 });
  const osuusP = (a, b, t) => clamp((pil.paikka(t) - pil.paikka(a)) / Math.max(pil.paikka(b) - pil.paikka(a), 1e-6), 0, 1);
  const lumiV = S.voima((t) => 0.5 + A(t), { massa: 1, kitka: 0.8 });
  const vaihe = S.voima((t) => 0.1 + 0.6 * A(t), { massa: 1.5, kitka: 1 });
  const hk = S.pehmea('korkea', 0.6, 1.4), hengitys = (t) => clamp(hk(t) * 1.6, 0, 1);
  const valke = S.pehmea('korkea', 0.15, 0.8);
  return { tA, tIn, tT20, tT21, f27, f28, tA40, tLoppu, dim, tMatala, pk, sbA: sb ? sb.alku : tA + 4.7, pizz, tV, b1, b2, b3, hx, vk, G, osuus, tahditKaikki,
    piilossa: (t) => t >= b1 && t < b2,
    pilviP: (t) => osuusP(dim.alku, tLoppu, t), jaa: (t) => Math.pow(osuusP(tT21, tLoppu, t), 2), lumiV, vaihe, hengitys, valke };
}

// hahmon asento (puhdas t:n funktio)
function asento(V, t) {
  const kv = smooth(V.tIn, V.sbA + 0.6, t) * (1 - smooth(V.pk.loppu, V.pk.loppu + 2.0, t));   // kämmen ojossa pidetyn soinnun ajan
  const base = TOIMINNOT.kammen(kv);
  let a = base;
  const h = V.hengitys(t);
  const alas0 = 1 - smooth(V.tA, V.tA + 1.4, t);                                              // ennen valoa pää painuksissa
  const ylos = smooth(V.tA, V.tA + 1.4, t) * (1 - smooth(V.tIn, V.tIn + 2.2, t));              // kasvot aurinkoon, sitten kämmeneen
  const joutsen = smooth(V.tA40, V.tA40 + 0.7, t) * (1 - smooth(V.tA40 + 0.9, V.tA40 + 1.7, t));  // katse seuraa joutsenta
  a.paa = base.paa + 10 * alas0 - 14 * ylos - 12 * joutsen;
  a.kaula = base.kaula - 4 * ylos - 4 * joutsen;
  a.olat = (a.olat || 0) + 0.06 * (h - 0.5);
  a.s2 += 2 * (h - 0.5);
  // polvistuu ja koskettaa jäätä; säpsähtää ja nousee rytmin vaihdossa
  const kc = smooth(V.tA40 + 0.9, V.tA40 + 2.3, t) * (1 - smooth(V.tV + 0.05, V.tV + 1.0, t));
  if (kc > 0.001) {
    const keepIk = { ikE: a.ikE, ikT: a.ikT };
    a = sekoitaAsento(a, ASENNOT.polvi, kc);
    if (kc < 0.5) Object.assign(a, keepIk);
  }
  // kortti (ruutu 7): nousee taskusta, leikkaus käsiin b1..b2, laskee taskuun
  const kk = smooth(V.b1 - 0.9, V.b1 - 0.2, t) * (1 - smooth(V.b2 + 0.1, V.b2 + 0.9, t));
  if (kk > 0.001) {
    const kp = { ...TOIMINNOT.kortti(1), nousu: 0, paino: 0 }, keep = {};
    for (const k of ['lx', 'ly', 'lk', 'jE', 'jT', 'zT', 'zE']) keep[k] = a[k];
    a = sekoitaAsento(a, kp, kk); Object.assign(a, keep);
    a.korttiKuva = t < V.b1 ? KORTTI_KUVA_6 : KORTTI_KUVA_7;
  }
  // kävely: sama suunta kuin katse, askeleet iskuihin; kädet heiluvat selvästi vastakkain
  const w = smooth(V.b2 + 0.7, V.b3 + 0.5, t);
  if (w > 0.001) {
    a = sekoitaAsento(a, kavely(V.vk(t)), w);
    const v = 1 + 0.6 * w;
    a.vE = [a.vE[0] * v, a.vE[1], a.vE[2]]; a.vT = [a.vT[0] * v, a.vT[1], a.vT[2]];
  }
  // ilme
  const hymyA = 0.35 * smooth(V.sbA, V.f28.alku, t) + 0.65 * smooth(V.f28.alku, V.f28.alku + 2.2, t);
  const hymy = hymyA * (1 - smooth(V.tA40, V.tA40 + 1.2, t));
  let il = { ...ILMEET.lepo, kulmaSisa: -0.05, kulmaUlko: 0.05, kulmaKurtistus: 0, luomiAukko: lerp(0.42, 0.34, kv) - 0.08 * ylos, alaluomiJannitys: 0.2, katseX: 0.1,
    katseY: lerp(0.05, 0.6, kv) - 0.45 * ylos - 0.45 * joutsen + 0.5 * kc, suuKaari: 0.05 + 0.22 * hymy, suuAukko: 0.04, poskiJannitys: 0.1 + 0.25 * hymy };
  const r = smooth(V.tV - 0.05, V.tV + 0.4, t) * (1 - smooth(V.b1 - 0.3, V.b1 + 0.2, t));   // tajuaa joulukuun (halkeama)
  il = sekoitaIlme(il, ILMEET.ihmetys, 0.7 * r);
  if (kk > 0.001) il = sekoitaIlme(il, TOIMINNOT.kortti(1).ilme, kk);
  il = sekoitaIlme(il, { ...ILMEET.paatos, katseY: 0, kulmaKurtistus: 0.2, luomiAukko: 0.6, suuKaari: -0.1 }, 0.5 * w);
  a.ilme = il;
  a.talvi = TALVI;
  return a;
}
let MITTA = null;
function luut(V, t) {   // kämmenen ja suun kohta (viitetason kuvakoordinaatit): piirretään pieneen kanvakseen näkymättä
  MITTA = MITTA || new OffscreenCanvas(4, 4).getContext('2d');
  MITTA.setTransform(1, 0, 0, 1, -5000, -5000);
  return piirraKeho(MITTA, { x: V.hx(t), y: VR, korkeus: HK, suunta: -1, asento: asento(V, t) });
}

function kamera(t, S, V) {
  if (V.piilossa(t)) return { x: 960, y: 540, zoom: 1.04, kehys: 0 };          // leikkaus lähikuvaan: laaja kuva taustalla
  const k = luut(V, t), hx = V.hx(t), suu = k.suuKuva || [hx, VR - HK * 0.85], kam = k.otteet ? k.otteet.E : suu;
  const lz = (a, b, e) => Math.exp(lerp(Math.log(a), Math.log(b), e));
  const mix = (a, b, e) => ({ x: lerp(a.x, b.x, e), y: lerp(a.y, b.y, e), zoom: lz(a.zoom, b.zoom, e) });
  const mid = [(suu[0] + kam[0]) / 2, (suu[1] + kam[1]) / 2];
  const st0 = { x: 960, y: 540, zoom: 1 };
  const st1 = { x: 960 + HX - 60, y: VR - HK * 0.55, zoom: ZOOM.keski };
  const st2 = { x: mid[0] - 20, y: mid[1] - 10, zoom: ZOOM.lahi * (1 + 0.05 * V.osuus(V.f28.alku, V.tA40, t)) };
  const st3 = { x: hx - 30, y: VR - HK * 0.5, zoom: ZOOM.puoli };
  const st5 = { x: hx - 120, y: VR - HK * 0.55, zoom: ZOOM.kavely };
  let c = mix(st0, st1, smooth(0, 1, V.osuus(V.tIn, V.tT20, t)));
  c = mix(c, st2, smooth(0, 1, V.osuus(V.tT20, V.f28.alku, t)));
  c = mix(c, st3, smooth(0, 1, V.osuus(V.tA40 + 0.6, V.tV, t)));
  c = mix(c, st5, smooth(V.b2, V.b2 + 1.4, t));
  return { x: c.x, y: c.y, zoom: c.zoom, kehys: 0 };
}

const mixV = (a, b, k) => {
  if (k <= 0) return a; if (k >= 1) return b;
  const h = (s) => [1, 3, 5].map((i) => parseInt(s.slice(i, i + 2), 16)), A = h(a), B = h(b);
  return '#' + A.map((v, i) => Math.round(lerp(v, B[i], k)).toString(16).padStart(2, '0')).join('');
};
const sm = (D, e, w) => { const x = Math.log(D / e) / w; return smooth(-1, 1, x); };   // 1 kun D >> e

function lumihiutale(c, x, y, r, rot, alfa) {
  c.save(); c.translate(x, y); c.rotate(rot); c.globalAlpha = alfa; c.lineCap = 'round';
  for (const [vari, lw] of [['rgba(120,138,160,0.75)', Math.max(1.4, r * 0.34)], ['#FFFFFF', Math.max(0.8, r * 0.18)]]) {
    c.strokeStyle = vari; c.lineWidth = lw; c.beginPath();
    for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; c.moveTo(0, 0); c.lineTo(Math.cos(a) * r, Math.sin(a) * r); const m = 0.55 * r; c.moveTo(Math.cos(a) * m, Math.sin(a) * m); c.lineTo(Math.cos(a + 0.5) * m * 1.25, Math.sin(a + 0.5) * m * 1.25); }
    c.stroke();
  }
  c.restore();
}

// lumisade: valkoinen hiutale + ohut viileä ääriviiva (näkyy vaalealla taustalla); deterministinen
function omaLumi(c, o) {
  const { t, n, siemen, tuuli = 0.15, nopeus, koko, x0 = -900, x1 = 2900, y0 = -300, y1 = 1300, vari, reuna = 'rgba(112,130,152,0.6)' } = o;
  const W = x1 - x0, H = y1 - y0;
  for (let i = 0; i < n; i++) {
    const a = hash(siemen + i * 1.7), b = hash(siemen * 3 + i * 2.3), sz = koko * (0.5 + hash(i * 5.1 + siemen)), v = nopeus * (0.6 + 0.8 * a) * (sz / koko);
    const yy = y0 + ((((b * H + v * t) % H) + H) % H), xx = x0 + ((((a * W + tuuli * v * t + 12 * Math.sin(t * (0.5 + a) + i)) % W) + W) % W);
    c.beginPath(); c.arc(xx, yy, sz, 0, 6.2832); c.fillStyle = vari; c.fill(); c.strokeStyle = reuna; c.lineWidth = Math.max(0.6, sz * 0.26); c.stroke();
  }
}

// pehmeä kerroksellinen pilvi: päällekkäisiä läpikuultavia soikioita (varjopuoli alla, valo päällä), ei kupoleita
function pilviPehmea(c, o) {
  const { x, y, w, h, siemen, vari, varjo, alfa = 1 } = o, n = 10, valoV = mixV(vari, '#FFFFFF', 0.45);
  c.save();
  for (const [dy, col, sc, al] of [[h * 0.25, varjo, 1.05, 0.8], [0, vari, 0.95, 0.85], [-h * 0.22, valoV, 0.65, 0.6]]) {
    for (let i = 0; i < n; i++) {
      const u = (i + 0.5) / n, prof = Math.pow(Math.sin(Math.PI * u), 0.7), r = h * (0.5 + 0.6 * hash(siemen * 3 + i)) * (0.4 + 0.6 * prof) * sc;
      const cx = x - w / 2 + w * u + (hash(siemen + i * 1.9) - 0.5) * w * 0.06, cy = y + dy - r * 0.1 - h * 0.12 * hash(siemen * 7 + i);
      c.save(); c.translate(cx, cy); c.scale(1.9, 1);
      const g = c.createRadialGradient(0, 0, 0, 0, 0, r);
      g.addColorStop(0, col + 'ff'); g.addColorStop(0.55, col + Math.round(255 * al * alfa * 0.8).toString(16).padStart(2, '0')); g.addColorStop(1, col + '00');
      c.fillStyle = g; c.beginPath(); c.arc(0, 0, r, 0, 6.2832); c.fill(); c.restore();
    }
  }
  c.restore();
}

// huurteinen heinätuppo: ruskea korsi, valkoinen huurrekärki; juurella lumikumpu
function heinaTuppo(c, o) {
  const { x, y, w, h, n, siemen, taipuma, vari, huurre, lumi, lumiV } = o;
  c.fillStyle = lumiV; c.beginPath(); c.ellipse(x, y + h * 0.05, w * 0.62, h * 0.2, 0, 0, 6.2832); c.fill();
  c.fillStyle = lumi; c.beginPath(); c.ellipse(x, y, w * 0.58, h * 0.16, 0, 0, 6.2832); c.fill();
  c.lineCap = 'round';
  for (let i = 0; i < n; i++) {
    const a = hash(siemen + i * 1.3), b = hash(siemen * 3 + i * 2.1), bx = x + (a - 0.5) * w, hh = h * (0.45 + 0.55 * b), lean = (hash(siemen * 5 + i) - 0.5) * 0.35 * hh;
    const tx = bx + lean + taipuma * hh * 0.35, ty = y - hh, mx = bx + lean * 0.4 + taipuma * hh * 0.1, my = y - hh * 0.55;
    c.strokeStyle = vari; c.lineWidth = Math.max(1.2, h * 0.028); c.beginPath(); c.moveTo(bx, y); c.quadraticCurveTo(mx, my, tx, ty); c.stroke();
    c.strokeStyle = huurre; c.lineWidth = Math.max(1.4, h * 0.03); c.beginPath(); c.moveTo(lerp(mx, tx, 0.35), lerp(my, ty, 0.35)); c.lineTo(tx, ty); c.stroke();
  }
}

function piirra(K, t, S, V) {
  const lv = V.lumiV.paikka(t), vaihe = V.vaihe.paikka(t);
  const yS = (D) => K.horisontti + (K.vesiraja - K.horisontti) / D;
  // valo: auki (A_039) ja pilven myötä kylmenevä; lit 0..1 per syvyys
  const u = t - V.tA, reuna = u < 0 ? 1e9 : u >= VALO ? 0.2 : 60 * Math.pow(1 - u / VALO, 3) + 0.2 * (1 - u / VALO) + 0.2;
  const pP = V.pilviP(t), tummaReuna = 400 * Math.pow(0.2 / 400, pP);
  const lit = (D) => sm(D, reuna, 0.08) * (1 - sm(D, tummaReuna, 0.9));
  const pilviXL = lerp(2300, 60, pP), pilviL = 1300;
  const aurinkoNakyy = smooth(380, 640, pilviXL);                       // pilven vasen reuna ohittaa auringon
  const jaa = V.jaa(t);
  const sunVis = clamp(aurinkoNakyy * lit(80), 0, 1);                    // auringon näkyvyys: ohjaa varjon pituutta ja voimakkuutta
  const hxN = V.hx(t);
  const vAlfa = sunVis * sunVis;                                         // esinevarjojen voimakkuus = hahmon varjon voimakkuus
  const heittoXlle = (x) => { const dxs = x - AURINKO[0], nn = Math.hypot(dxs, ZS); K.valo.heitto = [VARJO_PIT * dxs / nn, VARJO_PIT * 0.32 * ZS / nn]; };   // suunta auringon ruutupaikasta esineen x:llä

  K.taso(100, (c) => {
    const l = lit(100), T = P.taivas.map((v, i) => mixV(P.harmaa.taivas[i], v, l));
    K.taivas(c, { kaistat: [{ y: 0, vari: T[0] }, { y: 190, vari: T[1] }, { y: 330, vari: T[2] }, { y: 440, vari: T[3] }] });
  });
  K.taso(80, (c) => {
    const a = lit(80) * aurinkoNakyy; if (a < 0.01) return;
    c.globalAlpha = a;
    K.kiekko(c, { x: AURINKO[0], y: AURINKO[1], r: 46, vari: P.aurinko, kehat: [{ r: 2.2, vari: P.kehat[0] }, { r: 3.6, vari: P.kehat[1] }] });
  });
  // ylin pilvikerros ja pehmeät pilvet
  const pilviY = (x) => 300 + 40 * Math.sin(x * 0.004) + 30 * Math.sin(x * 0.011 + 1) - (x < 900 ? 40 * smooth(900, 300, x) : 0);
  K.taso(70, (c) => {
    const l = lit(70);
    c.fillStyle = mixV('#8A929B', P.pilvi, l); c.beginPath(); c.moveTo(-1500, -200); c.lineTo(3500, -200); c.lineTo(3500, 250);
    for (let x = 3500; x >= -1500; x -= 60) c.lineTo(x, pilviY(x));
    c.closePath(); c.fill();
    for (const [x, y, w, h, s] of [[1500, 150, 1000, 70, 2], [2400, 230, 800, 60, 5], [250, 120, 700, 55, 9], [900, 230, 600, 45, 12]]) pilviPehmea(c, { x, y, w, h, siemen: s, vari: mixV('#9AA0A6', P.pilvi, l), varjo: mixV('#7E8790', P.pilviV, l), alfa: 0.85 });
  });
  // pilvi joka palaa ja peittää auringon (dim_aalto_031 .. loppu)
  if (pP > 0.001) K.taso(75, (c) => {
    pilviPehmea(c, { x: pilviXL + pilviL / 2, y: 392, w: pilviL, h: 150, siemen: 3, vari: '#9AA2AB', varjo: '#6F7883' });
    pilviPehmea(c, { x: pilviXL + pilviL * 0.9, y: 330, w: 800, h: 100, siemen: 8, vari: '#A3AAB2', varjo: '#78818B', alfa: 0.9 });
  });
  // kaukainen harju: ilmaperspektiivi (vaalea, sinertävä)
  K.taso(14, (c) => K.vaara(c, { x0: -2500, x1: 5000, y: yS(14) + 2, h: 90, siemen: 21, vari: mixV('#9CA7B3', '#DAD6C8', lit(14)), valoVari: mixV('#A9B3BE', '#F2ECDC', lit(14)), valo: 3, alas: 2 }));
  // lampi peilinä + jää
  K.maailma(50, (c) => {
    const rajat = [[60, 0], [4.5, 1], [2.6, 2], [1.6, 3], [1.2, 4]];
    for (const [D, i] of rajat) { const y = D > 50 ? K.p3(0, 0, 1e4)[1] : K.p3(0, 0, D)[1]; c.fillStyle = mixV(P.harmaa.vesi[i], P.vesi[i], lit(D)); c.fillRect(-4000, y, 12000, 5000); }
    const y6 = K.p3(0, 0, 6)[1], k6 = K.p3(0, 0, 6)[2];
    c.fillStyle = lit(6) > 0.5 ? 'rgba(90,88,96,0.35)' : 'rgba(40,48,56,0.3)'; c.beginPath(); c.moveTo(-4000, y6);
    for (let X = -12000; X <= 20000; X += 300) { const x = K.p3(X, 0, 6)[0]; c.lineTo(x, y6 + (52 + 14 * Math.sin(X * 0.002)) * k6 * 0.9); }
    c.lineTo(8000, y6); c.closePath(); c.fill();
    const kiiltoA = lit(5) * aurinkoNakyy;
    if (kiiltoA > 0.01) {
      const sx = K.nakyma(AURINKO[0], AURINKO[1], 80)[0], valke = 0.55 + 0.45 * clamp(V.valke(t) * 1.8, 0, 1);   // huilu = valo korkealla
      c.globalAlpha = kiiltoA * valke;
      for (let i = 0; i < 40; i++) {
        const D = 1 / (0.17 + 0.7 * ((i + 0.5) / 40) ** 1.2); if (!K.nakyy(D)) continue;
        const [, y, k] = K.p3(0, 0, D), pak = Math.max(1.1, 1.8 * k), hw = (28 + 40 / D) * Math.min(k, 3) * 0.5;
        for (let j = 0; j < 2; j++) { const hs = hash(i * 13.3 + j * 5.9); c.fillStyle = P.kiilto; const x = sx + (hs - 0.5) * 2 * hw + Math.sin(vaihe * (0.5 + hs) + i) * hw * 0.15; c.fillRect(x - hw * 0.25, y - pak * 0.6, hw * 0.5, pak * 1.2); }
      }
      c.globalAlpha = 1;
    }
    // jää kasvaa rannoilta (tasanne_021 .. loppu)
    if (jaa > 0.004) {
      const li = lit(2), vari = mixV('#B7C4D1', '#E6EEF4', li), kant = mixV('#9DB0C4', '#FFFFFF', li), dx = 110;
      const X0 = -9000, X1 = 12000;
      const lahi = (X) => 1.08 + 1.1 * jaa * (0.55 + 0.45 * hash(Math.floor((X - X0) / dx) * 1.7 + 3));
      const kauko = (X) => 6 - 2.0 * jaa * (0.55 + 0.45 * hash(Math.floor((X - X0) / dx) * 2.3 + 9));
      const pts = (Df) => { const p = []; for (let X = X0; X <= X1; X += dx) p.push(K.p3(X, 0, Df(X))); return p; };
      const taytto = (p, pohjaD) => {
        const a = K.p3(X0, 0, pohjaD), b = K.p3(X1, 0, pohjaD);
        c.fillStyle = vari; c.beginPath(); c.moveTo(a[0], a[1]); p.forEach((q) => c.lineTo(q[0], q[1])); c.lineTo(b[0], b[1]); c.closePath(); c.fill();
        c.strokeStyle = kant; c.lineJoin = 'miter'; c.lineWidth = Math.max(1.2, 2.4 * p[0][2]); c.beginPath(); p.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.stroke();
      };
      taytto(pts(lahi), 1.0);
      taytto(pts(kauko), 6);
      // kiiltojuovat jään pinnalla (lähijää)
      c.strokeStyle = mixV('#C9D6E2', '#FFFFFF', li); c.lineWidth = 1.2; c.globalAlpha = 0.7;
      for (const f of [0.35, 0.7]) { c.beginPath(); let ensin = true; for (let X = X0; X <= X1; X += dx) { const q = K.p3(X, 0, 1.08 + (lahi(X) - 1.08) * f); if (ensin) { c.moveTo(q[0], q[1]); ensin = false; } else c.lineTo(q[0], q[1]); } c.stroke(); }
      c.globalAlpha = 1;
      // halkeama kaukorannan jäällä (matala_askel_021): yksi viiva kasvaa 0.3 s:ssa
      const cu = clamp((t - V.tMatala) / 0.3, 0, 1);
      if (cu > 0) {
        const Xc = -100, pp = [[Xc, 6], [Xc + 70, 5.4], [Xc - 40, 4.9], [Xc + 50, 4.4]], m = 1 + cu * 3;
        c.strokeStyle = 'rgba(70,88,110,0.8)'; c.lineWidth = Math.max(1, 1.8 * K.p3(0, 0, 5)[2]); c.beginPath();
        for (let i = 0; i < pp.length; i++) { if (clamp(m - i, 0, 1) <= 0) break; const q = K.p3(pp[i][0], 0, pp[i][1]); i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]); }
        c.stroke();
      }
    }
    // hiutaleet ja sulka osuvat veteen: renkaat (pizzicatot)
    const rengas = (X, D, tt, koko) => {
      const v = (t - tt) / RENGAS_T; if (v <= 0 || v >= 1 || !K.nakyy(D)) return;
      const [x, y, k] = K.p3(X, 0, D), r = koko * k * (0.2 + v), a = 1 - v, li = lit(D) > 0.3;
      const el = (oy, vari, lw) => { c.strokeStyle = vari; c.lineWidth = lw; c.beginPath(); c.ellipse(x, y + oy, r, r * 0.16 * (1.6 / D), 0, 0, 2 * Math.PI); c.stroke(); };
      el(1.6 * k, 'rgba(100,114,134,' + (0.55 * a).toFixed(3) + ')', Math.max(1, 2.4 * k * a));
      el(0, li ? 'rgba(255,252,240,' + (0.95 * a).toFixed(3) + ')' : 'rgba(225,230,235,' + (0.7 * a).toFixed(3) + ')', Math.max(0.9, 2 * k * a));
    };
    V.pizz.forEach((tt, i) => { const [X, D] = RENGAS_PAIKAT[i % RENGAS_PAIKAT.length]; rengas(X, D, tt, 55); });
    rengas(-80, 1.5, V.f28.alku, 60);   // sulka
  });
  // vastaranta: lumen peittämä havumetsä, sen päällä sumuvyö (ilmaperspektiivi)
  K.taso(7, (c) => K.vaara(c, { x0: -2500, x1: 5000, y: yS(7) + 2, h: 70, siemen: 4, vari: mixV(P.harmaa.harju, P.harju, lit(7)), valoVari: mixV(P.harmaa.harju, P.metsaLumi, lit(7)), valo: 3, alas: 2 }));
  K.taso(6, (c) => {
    // metsän heittovarjo jäälle (13b): sama aurinko kuin hahmolla; matala aurinko metsän takana -> varjo kohti katsojaa, vain jään puolelle
    heittoXlle(960);
    K.heittoVarjo(c, { x: 0, y: yS(6) + 2, voima: vAlfa, alfa: 0.3, kehys: [-2500, yS(6) - 80, 5000, yS(6) + 6], leike: (cc) => cc.rect(-9e3, yS(6) + 2, 3e4, 600) },
      (b) => K.metsanreuna(b, { x0: -2500, x1: 5000, y: yS(6) + 2, h: 64, siemen: 9, vari: '#000', valoVari: '#000', valo: 0, tiheys: 1.3 }));
    c.beginPath(); c.rect(-9e3, -9e3, 3e4, 9e3 + yS(6) + 2); c.clip();
    K.metsanreuna(c, { x0: -2500, x1: 5000, y: yS(6) + 2, h: 64, siemen: 9, vari: mixV(P.harmaa.metsa, P.metsa, lit(6)), valoVari: mixV(P.harmaa.metsa, P.metsaLumi, lit(6)), valo: 4, tiheys: 1.3 });
  });
  K.taso(5.5, (c) => {
    const y1 = yS(6) + 3, g = c.createLinearGradient(0, y1 - 80, 0, y1), hv = mixV('#9AA3AD', '#F6F0E0', lit(6));
    g.addColorStop(0, hv + '00'); g.addColorStop(1, hv + '88'); c.fillStyle = g; c.fillRect(-3000, y1 - 80, 8000, 80);
  });
  // lumi kolmella syvyystasolla (kaukana, keskellä, lähellä)
  const lumi = (c, D, n, koko, siemen) => omaLumi(c, { t: lv, n, siemen, nopeus: 26 / D, koko, vari: mixV('#E6EAEC', '#FFFFFF', lit(D)) });
  K.taso(4, (c) => lumi(c, 4, 240, 2.3, 3));
  // ranta: lumen peittämä ruohokaista
  K.maailma(1.1, (c) => {
    const l = lit(1.1);
    const a = K.p3(0, 0, 1.14)[1]; c.fillStyle = mixV('#8E9294', P.lumiV, l); c.fillRect(-4000, a, 12000, 3000);
    const b = K.p3(0, 0, 1.06)[1]; c.fillStyle = mixV(P.harmaa.lumi, P.lumi, l); c.fillRect(-4000, b, 12000, 3000);
    c.strokeStyle = P.ruoho; c.lineWidth = 1.3; c.beginPath();
    for (let i = 0; i < 90; i++) { const X = -1600 + 4000 * hash(i * 2.3), D = 1.03 + 0.12 * hash(i * 5.1); if (!K.nakyy(D)) continue; const [x, y, k] = K.p3(X, 0, D), h = (10 + 14 * hash(i)) * k; c.moveTo(x, y); c.lineTo(x + 2 * k, y - h); }
    c.stroke();
  });
  K.taso(1.6, (c) => lumi(c, 1.6, 110, 3.6, 5));
  // putoavat hiutaleet (pizzicatot): tasainen vauhti, osuu veteen täsmälleen cuehetkellä
  K.maailma(1.25, (c) => {
    V.pizz.forEach((tt, i) => {
      const w = tt - t; if (w < 0 || w > HIUTALE_T) return;
      const [X, D] = RENGAS_PAIKAT[i % RENGAS_PAIKAT.length]; if (!K.nakyy(D)) return;
      const [x, y, k] = K.p3(X, 0, D), e = 1 - w / HIUTALE_T;
      lumihiutale(c, x + (1 - e) * 34 * k * Math.sin(w * 2.6 + i * 2.1), lerp(-60, y, e), 8 * k, w * 0.9 + i, 1);
    });
  });
  // sulka leijuu alas (korkea_askel_042 .. fermaatti_028.alku)
  K.taso(1.5, (c) => {
    const t0 = V.tIn, t1 = V.f28.alku, e = clamp((t - t0) / (t1 - t0), 0, 1);
    if (t < t0 || t > t1 + 0.6) return;
    const yW = yS(1.5), x = 880 + 70 * Math.sin(vaihe * 1.7), y = lerp(-60, yW - 4, e), a = 0.5 * Math.sin(vaihe * 1.7 + 1.2);
    c.save(); c.translate(x, y); c.rotate(a); c.fillStyle = P.sulka; c.beginPath(); c.moveTo(0, -16); c.quadraticCurveTo(9, -4, 2, 14); c.lineTo(-1, 14); c.quadraticCurveTo(-7, -2, 0, -16); c.fill();
    c.strokeStyle = '#D8D4CA'; c.lineWidth = 0.8; c.beginPath(); c.moveTo(0, -14); c.lineTo(0.5, 16); c.stroke(); c.restore();
  });

  // rannan lätäkkö, joka jäätyy; hän koskettaa sitä sormella ja se halkeaa rytmin vaihdossa
  const kosk = luut(V, V.tV - 0.05).otteet, kp = kosk ? kosk.T : [hxN - 52, VR];
  const pu = smooth(V.tT21, V.tV - 1.0, t);
  if (pu > 0.01) K.taso(1.02, (c) => {
    const li = lit(1.02), cx = kp[0] - 6, cy = VR + 7, rx = 82 * pu, ry = 12 * pu;
    c.fillStyle = mixV('#A9B7C6', '#DCE7F0', li); c.beginPath(); c.ellipse(cx, cy, rx, ry, 0, 0, 6.2832); c.fill();
    c.strokeStyle = mixV('#C5D2DF', '#FFFFFF', li); c.lineWidth = 2; c.stroke();
    c.strokeStyle = 'rgba(255,255,255,0.7)'; c.lineWidth = 1.2; c.beginPath(); c.moveTo(cx - rx * 0.5, cy - ry * 0.2); c.lineTo(cx + rx * 0.2, cy - ry * 0.35); c.stroke();
    const g = smooth(0, 1, clamp((t - V.tV) / 0.5, 0, 1));
    if (g > 0.001) {
      c.save(); c.beginPath(); c.ellipse(cx, cy, rx, ry, 0, 0, 6.2832); c.clip();
      c.strokeStyle = 'rgba(58,74,98,0.9)'; c.lineWidth = 1.6; c.lineJoin = 'miter'; c.beginPath();
      for (let i = 0; i < 6; i++) {
        const an = -Math.PI * 0.9 + i * (Math.PI * 1.8 / 5) + (hash(i * 4.1) - 0.5) * 0.3, L = (0.5 + 0.5 * hash(i * 2.7 + 1)) * rx * 1.05 * g;
        const mx = Math.cos(an) * L * 0.5 + (hash(i + 7) - 0.5) * 8, my = Math.sin(an) * L * 0.5 * (ry / rx) * 1.3;
        c.moveTo(kp[0] - 6, kp[1] + 4); c.lineTo(kp[0] - 6 + mx, kp[1] + 4 + my); c.lineTo(kp[0] - 6 + Math.cos(an) * L, kp[1] + 4 + Math.sin(an) * L * (ry / rx) * 1.3);
      }
      c.stroke(); c.restore();
    }
  });

  // Kullervo rannalla (piilossa kortin lähikuvan ajan)
  if (!V.piilossa(t)) K.taso(1, (c) => {
    const l = lit(1), hx = hxN;
    K.valo.reuna = lerp(0.35, 1.0, l * smooth(V.f27.alku + 0.5, V.f27.alku + 2.0, t));
    K.valo.savy = lerp(0.05, 0.2, l);
    K.valo.vari = mixV('#C9CDD0', '#FFE9C2', l);
    // varjo auringosta: suunta hahmon paikasta; pituus ja voimakkuus auringon näkyvyydestä
    const dxs = hx - AURINKO[0], nn = Math.hypot(dxs, ZS);
    K.valo.heitto = [VARJO_PIT * dxs / nn, VARJO_PIT * 0.32 * ZS / nn];
    const hArgs = { x: hx, y: VR, korkeus: HK, suunta: -1, asento: asento(V, t), tuuli: 0.08, tuuliHelma: 0.05, tuuliTukka: 0.1, varjoAlfa: 0.45 * sunVis * sunVis, varjoPituus: lerp(0.1, 1, sunVis * sunVis) };
    K.hahmo(c, hArgs);
    const k = luut(V, t);
    // hiutale kämmenellä
    if (k.otteet && t > V.f28.alku - 1.2 && t < V.tA40 + 0.8) {
      const [px, py] = k.otteet.E, d = clamp((t - (V.f28.alku - 1.2)) / 1.2, 0, 1), sulaa = 1 - smooth(V.f28.loppu, V.tA40 + 0.6, t);
      const x = px - 2 + 30 * (1 - d) * Math.sin(vaihe * 2), y = py - 6 - 80 * (1 - d), r = 3.6 * sulaa;
      if (r > 0.1) lumihiutale(c, x, y, r, 0.3 + 0.4 * (1 - d), 1);
    }
    // hengityshöyry: yksi uloshengitys per tahdin alku, syntyy suun kohdalle ja ajautuu eteen-ylös
    for (const tb of V.tahditKaikki) {
      const ag = t - tb; if (ag < 0 || ag > HOYRY_T) continue;
      const m0 = luut(V, tb).suuKuva; if (!m0) continue;
      const e = ag / HOYRY_T, al = 0.55 * (1 - e) * smooth(0, 0.12, e);
      for (let j = 0; j < 3; j++) {
        const px = m0[0] - 6 - (20 + 14 * j) * ag - 4 * j, py = m0[1] + 2 - (16 + 6 * j) * ag * (0.7 + 0.3 * Math.sin(vaihe + j)), r = 4 + (10 + 4 * j) * ag;
        const g = c.createRadialGradient(px, py, 0, px, py, r); g.addColorStop(0, 'rgba(246,248,250,' + al.toFixed(3) + ')'); g.addColorStop(1, 'rgba(246,248,250,0)');
        c.fillStyle = g; c.beginPath(); c.arc(px, py, r, 0, 6.2832); c.fill();
      }
    }
    // joutsenen varjo (aksentti_A_040)
    const vu = t - V.tA40;
    const joutsenVarjo = (c2, w) => {
      const sl = 0.55 + 0.45 * Math.sin(vu * 5.5), wing = (sgn) => {
        c2.beginPath(); c2.moveTo(14, 0);
        c2.quadraticCurveTo(10, sgn * 40 * sl, -6, sgn * 92 * sl); c2.lineTo(-16, sgn * 86 * sl); c2.lineTo(-14, sgn * 74 * sl); c2.lineTo(-26, sgn * 70 * sl);
        c2.lineTo(-22, sgn * 52 * sl); c2.lineTo(-36, sgn * 44 * sl); c2.quadraticCurveTo(-30, sgn * 16, -34, 0); c2.closePath(); c2.fill();
      };
      c2.beginPath(); c2.ellipse(0, 0, 44 + w, 13 + w, 0, 0, 2 * Math.PI); c2.fill();
      wing(1); wing(-1);
      c2.beginPath(); c2.moveTo(40, -3); c2.lineTo(64, 0); c2.lineTo(40, 3); c2.fill();
      c2.lineCap = 'round'; c2.lineJoin = 'round'; c2.lineWidth = 8 + w;
      c2.beginPath(); c2.moveTo(-40, 0); c2.bezierCurveTo(-70, -6, -92, 6, -118, 0); c2.stroke();
      c2.beginPath(); c2.ellipse(-122, 0, 10 + w, 6 + w, 0, 0, 2 * Math.PI); c2.fill();
      c2.beginPath(); c2.moveTo(-130, -3); c2.lineTo(-146, 0); c2.lineTo(-130, 3); c2.fill();
    };
    const SAVY = 'rgba(78,92,122,0.40)';
    if (vu > -0.8 && vu < 0.9 && k.suuKuva) {
      const [sx, sy] = k.suuKuva, en = 1 - smooth(0.45, 0.9, vu), ea = smooth(-0.8, -0.45, vu), a = en * ea;
      const x = sx + 620 * (-vu / 0.6);
      const oc = (V.oc = V.oc || new OffscreenCanvas(c.canvas.width, c.canvas.height)), o = oc.getContext('2d');
      o.setTransform(1, 0, 0, 1, 0, 0); o.clearRect(0, 0, oc.width, oc.height); o.setTransform(c.getTransform());
      K.hahmo(o, hArgs);
      o.save(); o.globalCompositeOperation = 'source-atop'; o.globalAlpha = a; o.fillStyle = o.strokeStyle = SAVY;
      o.translate(x, sy + 60 + 10 * vu); o.scale(3.2, 3.2); joutsenVarjo(o, 0); o.restore();
      c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.drawImage(oc, 0, 0); c.restore();
      c.save(); c.globalCompositeOperation = 'destination-over'; c.globalAlpha = 0.9 * a; c.fillStyle = c.strokeStyle = SAVY;
      c.beginPath(); c.rect(-3000, VR - 2, 8000, 400); c.clip();
      c.translate(x + 20, VR + 6); c.scale(0.9, 0.9 * 0.12); joutsenVarjo(c, 0); c.restore();
    }
  });
  // etuala: huurteisia heiniä ja lumikumpuja kahdella syvyydellä (parallaksi), lähilumi, kaislat (tumma kehysmassa)
  const heinat = (c, D, aF, rivit) => {
    const a = 1 - smooth(aF[0], aF[1], K.s); if (a < 0.01) return;
    const l = lit(D); c.globalAlpha = 1;
    for (const [x, y, w, h, n, s] of rivit) {   // huurteisten heinien heittovarjot lumelle (13b), ennen tuppoja; vain korret (lumikumpu läpinäkyvä)
      heittoXlle(x);
      K.heittoVarjo(c, { x, y, voima: vAlfa * a, alfa: 0.4, kehys: [x - w, y - h - 4, x + w * 1.1, y + h * 0.1] },
        (b) => heinaTuppo(b, { x, y, w, h, n, siemen: s, taipuma: 0.25 * Math.sin(vaihe * 0.6 + s), vari: '#000', huurre: '#000', lumi: 'rgba(0,0,0,0)', lumiV: 'rgba(0,0,0,0)' }));
    }
    c.globalAlpha = a;
    for (const [x, y, w, h, n, s] of rivit) heinaTuppo(c, { x, y, w, h, n, siemen: s, taipuma: 0.25 * Math.sin(vaihe * 0.6 + s), vari: mixV('#6C6350', P.ruoho, l), huurre: mixV('#DDE4EA', '#FFFFFF', l), lumi: mixV(P.harmaa.lumi, P.lumi, l), lumiV: mixV('#9AA3AD', P.lumiV, l) });
    c.globalAlpha = 1;
  };
  K.taso(0.9, (c) => heinat(c, 0.9, [0.45, 0.62], [[160, 1010, 260, 150, 26, 31], [560, 1060, 200, 110, 18, 32], [1650, 1020, 280, 160, 28, 33], [1900, 1075, 220, 120, 20, 34]]));
  K.taso(0.8, (c) => { const a = 1 - smooth(0.35, 0.6, K.s); if (a < 0.01) return; c.globalAlpha = a; omaLumi(c, { t: lv, n: 55, siemen: 7, nopeus: 26 / 0.8, koko: 4.6, vari: mixV('#E6EAEC', '#FFFFFF', lit(0.8)) }); });
  K.taso(0.7, (c) => heinat(c, 0.7, [0.3, 0.45], [[40, 1080, 340, 240, 30, 41], [1820, 1090, 360, 260, 32, 42]]));
  K.taso(0.45, (c) => {
    const aE = 1 - smooth(0.15, 0.33, K.s); if (aE < 0.01) return; c.globalAlpha = aE;
    const isku = S.ennakoi('cue:korkea_isku_ehdokas', t, { ennen: 0.1, jalkeen: 1.6, muoto: 'gauss' });   // tuulenpuuska A_039:n hetkellä
    K.kaislat(c, { x0: 1500, x1: 2300, y: 1200, h: 420, n: 30, siemen: 6, taipuma: 0.1 * Math.sin(vaihe * 0.5) + 0.12 * isku, vari: P.kaisla });
    K.kaislat(c, { x0: -300, x1: 200, y: 1200, h: 300, n: 18, siemen: 11, taipuma: 0.1 * Math.sin(vaihe * 0.5 + 1) + 0.12 * isku, vari: P.kaisla });
    omaLumi(c, { t: lv, n: 40, siemen: 11, nopeus: 26 / 0.45, koko: 6, vari: '#FFFFFF' });
  });

  // korttirituaali (ruutu 7): lähikuva käsistä ja kortista oikean maiseman edessä; peukalo siirtyy ruudusta 6 ruutuun 7 (b1..b2)
  if (!K._korttiPatch) { const n0 = K.nakyy; K.nakyy = (D) => D === KORTTI_D || n0(D); K._korttiPatch = true; }
  if (V.piilossa(t)) K.maailma(KORTTI_D, (c) => {
    const el = V.vaihe.paikka(t), nousuK = smooth(V.b1, V.b1 + 0.45, t), laskuK = smooth(V.b2 - 0.35, V.b2, t);
    const W = 1000, Hk = W / KORTTI_SUHDE;
    const o = { x: 960 + 5 * Math.sin(el * 2), y: 600 + (1 - nousuK) * 760 + laskuK * 780 + 3 * Math.sin(el * 1.6 + 1), leveys: W, kulma: 0.01 + 0.006 * Math.sin(el * 1.4),
      valittu: 0, kaydyt: [1, 2, 3, 4, 5, 6], kuluma: 0.6, puristus: 0, vari: 'talvi' };
    piirraKortinKadet(c, { ...o, vaihe: 'taka' });
    piirraKorttiEsine(c, o);
    const e = smooth(V.b1 + 0.25, V.b1 + 0.8, t), puri = smooth(V.b1 + 0.75, V.b1 + 0.9, t) * (1 - smooth(V.b1 + 0.9, V.b1 + 1.1, t));
    const m = W * 0.035, gap = W * 0.016, tw = (W - 2 * m - 6 * gap) / 7, th = Hk * 0.255;
    const j6 = ruudunKeski(6, W), j7 = ruudunKeski(7, W), j = [lerp(j6[0], j7[0], e), lerp(j6[1], j7[1], e)];
    c.save(); c.translate(o.x, o.y); c.rotate(o.kulma);
    const pd = W * 0.008;
    c.strokeStyle = '#FFF6DC'; c.lineWidth = Math.max(2, W * 0.0055); c.strokeRect(j[0] - tw / 2 - pd, j[1] - th / 2 - pd, tw + 2 * pd, th + 2 * pd);
    c.strokeStyle = 'rgba(240,162,74,0.9)'; c.lineWidth = Math.max(1, W * 0.0022); c.strokeRect(j[0] - tw / 2 - 2 * pd, j[1] - th / 2 - 2 * pd, tw + 4 * pd, th + 4 * pd);
    c.restore();
    // vasen peukalo levossa kirjaston piirtäjällä (oikea puoli leikataan pois), oikea peukalo tässä
    c.save(); c.beginPath(); c.rect(-4000, -4000, o.x + 4000, 8000); c.clip(); piirraKortinKadet(c, { ...o, vaihe: 'etu' }); c.restore();
    c.save(); c.translate(o.x, o.y); c.rotate(o.kulma);
    const s = 1, ry = Hk * 0.30, bx = s * (W / 2 + W * 0.012), by = ry + Hk * 0.14, pu = puri * W * 0.012;
    const px = j[0] + tw * 0.42 - s * pu, py = j[1] + th * 0.40 - pu * 0.5, dx = px - bx, dy = py - by, len = Math.hypot(dx, dy), nx = -dy / len, ny = dx / len, w0 = W * 0.052;
    const IHO = '#E7B592', IHO_V = '#C48E6D', an = Math.atan2(ny, nx);
    c.fillStyle = 'rgba(20,14,24,0.22)'; c.beginPath(); c.moveTo(bx + nx * w0 + 4, by + ny * w0 + 5); c.lineTo(px + nx * w0 * 0.6 + 4, py + ny * w0 * 0.6 + 5); c.lineTo(px - nx * w0 * 0.6 + 4, py - ny * w0 * 0.6 + 5); c.lineTo(bx - nx * w0 + 4, by - ny * w0 + 5); c.fill();
    c.fillStyle = IHO_V; c.beginPath(); c.moveTo(bx + nx * w0, by + ny * w0); c.lineTo(px + nx * w0 * 0.62, py + ny * w0 * 0.62); c.arc(px, py, w0 * 0.62, an, an + Math.PI, true); c.lineTo(bx - nx * w0, by - ny * w0); c.closePath(); c.fill();
    c.fillStyle = IHO; c.beginPath(); c.moveTo(bx + nx * w0 * 0.7, by + ny * w0 * 0.7); c.lineTo(px + nx * w0 * 0.4, py + ny * w0 * 0.4); c.arc(px - dx / len, py - dy / len, w0 * 0.42, an, an + Math.PI, true); c.lineTo(bx - nx * w0 * 0.7, by - ny * w0 * 0.7); c.closePath(); c.fill();
    c.fillStyle = '#F6DCC8'; c.beginPath(); c.ellipse(px + dx / len * w0 * 0.1, py + dy / len * w0 * 0.1, w0 * 0.34, w0 * 0.26, Math.atan2(dy, dx), 0, 2 * Math.PI); c.fill();
    c.restore();
  });
}

const kortti = teeKortti({
  id: 'k13', otsikko: 'Ensilumi', paletti: P,
  valo: { kohti: [-0.9, -0.3], vari: '#FFE9C2', varjo: '#6F7C90', heitto: [0.7, 0.08], reuna: 0.5, savy: 0.18 },
  horisontti: HOR, vesiraja: VR,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
