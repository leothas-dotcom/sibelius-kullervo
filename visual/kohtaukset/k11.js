// k11 "Linja-autopysäkki · marraskuu" – versio 3 (käsikirjoitus v3 K11, c-molli, pianissimo). Kirjasto: visual/kortti.js.
// Suon laidassa tie (kameran puolella), sen takapientareella katos (avoin etupuoli tielle, umpinainen takaseinä metsään, päädyt avoimet)
// ja katulamppu lyijyisen pilvikaton alla. RÄNTÄ SATAA KOKO KUVASSA (kaikki syvyyskerrokset, himmeänä), keiloissa (lamppu, ajovalot) se näkyy
// kirkkaampana; sama tuuli kaikkialla. Auto ajaa tiellä (oikea kaista), katoksen ja hänen edessä. Lampun keila on kortin ainoa lämmin väri (ei punaista).
// Hän tulee vasemmalta (K10:n suunta, oikealle), istuu katoksen penkille, ottaa märän kortin taskusta, kuivaa sen hihaan, pitää sitä
// lampun valossa pienenä kädessään (kortin lähikuvaa ei ole; vapautunut aika = lähikuva hänen kasvoistaan). Kaukaa tien päästä lähestyvät valot (ritardando_005).
// Hän nousee ja nostaa kätensä; linja-auto ajaa ohi pysähtymättä (aksentti_A_033), valot pyyhkivät hänen ylitseen, räntä pyörteilee
// perässä. Käsi laskee hitaasti, leuka tiukkana. Kortti taskuun, hän kävelee tien vartta samaan suuntaan kuin auto (vasemmalle).
// Käyttö: visual/index.html?kohtaus=k11
//
// ANKKURITAULUKKO (CLAUDE.md 1; viisi musiikkikerrosta käsikirjoitus 3.4)
// KERROS 1 PULSSI/RYTMI -> hänen tekonsa tahti
//   näkyvä asia / liike                               | cue / kanava                                   | aikavakio
//   sisäänkävely: yksi askel per isku, pysähtyy viim. iskuun | S.ev.iskut (fas, C1-Hermite) alku .. ritardando_005 | askel = kuljettu matka (ASKEL)
//   poistuminen: yksi askel per KAKSI iskua, nousee vauhtiin | S.ev.iskut dim_aalto_026.alku .. loppu        | vauhti nousee 1.4 s
//   kortin pyyhkäisy hihaan: yksi veto per isku       | S.ev.iskut aksentti_B_108+0.5 .. matala_askel_018-0.5 | kosini ±0.3 s
//   rytmi_tiheys (flat 0.14) / hidastukset 309.1-315.9 | ei käytetä erikseen: tahti tulee iskuista (rytmi_tiheys ~ nolla, kirjattu) |
// KERROS 2 MELODIA -> yksi korkeus: valokeila
//   lampun keilan kirkkaus (±12 %)                    | keski-kaista (ohjaus; melodia_f0 ei ole ladattu S:ään, data.js lataa vain ohjaus+soitin), pehmea 0.4/1.2 | 1.2 s
// KERROS 3 BASSO/URKUPISTE -> maa
//   pilvikatto liukuu, allikoiden kiilto              | matala (basso), S.voima massa 3 kitka 1.5; vaihe = orkesteri | integroitu
//   hänen askeleensa ja istuminen (paino)             | iskut / ritardando_005                          |
// KERROS 4 SOITIN -> kuka liikkuu
//   RÄNTÄ (tiheä kuviointi = huilut + yläjouset): määrä | puupuhaltimet + jouset_arco (soitin.f32, litteä 0.15 +- 0.03: sidottu myös tasanne_/cresc_aalto-orkesteriin) | pehmea 0.2/0.8
//   räntä vauhti (vaakasuoraan)                       | orkesteri_aanekkyys, S.voima massa 1 kitka 0.6   |
//   sara ja puiden tuuli (jouset = maa)               | orkesteri_aanekkyys (tuuliV, jousi) + jouset_arco | massa 2 kitka 1.5 jousi 1
//   hänen kasvonsa ja kätensä (ele, katse, leuka)     | cuet: B_108 kortti, A_033 käsi/leuka, B_110, dim_aalto_026 | >= 0.8-1.6 s
//   kaksi lämmintä keltaista valoa = pysäkki          | lampun keila = melodia (yllä)                    |
// KERROS 5 PIDETYT / SISÄÄNTULOT
//   kaukaiset valot ilmestyvät tien päähän (sisääntulo) | ritardando_005.alku (bussi esiin, 0.7 s)        | auto ajaa tasaista vauhtia (BUSSI.v), alku = ritardando_005
//   käsi pidetään ylhäällä (pitkät: G4 309.1-314.0, G3 311.3-314.4) | käsi ylös ..aksentti_A_033, laskee 1.6 s sen jälkeen | 0.9 s / 1.6 s
// MUUT ANKKURIT
//   kamera sisään, pitkä polttoväli hänessä           | matala_askel_017 .. cresc_kaari_006              | integroitu orkesteri
//   tila kasvaa (kamera vetäytyy)                     | cresc_kaari_006 .. ritardando_005                | sama integraali
//   istuutuu                                          | ritardando_005.alku                              | 1.4 s
//   ottaa kortin taskusta                             | aksentti_B_108                                   | 1.2 s
//   kasvojen lähikuva (kamera pysyy kasvoissa, ei kortin sisäkuvaa) | ritardando_005 .. matala_sisaan_011 (zoom lahi)  | integroitu orkesteri
//   räntä koko kuvassa (4 syvyyskerrosta, himmeä)     | soitin (puu+jouset) tiheys + orkesteri_aanekkyys vauhti | sama kuin keilassa
//   reitti: pientare (D DKAT, pilarin ja penkin edessä) -> viimeinen askel penkille; nousu -> astuu penkin edestä DKAT:iin, ulos | iskut (fas, ulosFas) / matala_sisaan_011 (nousu) | D-siirtymä viimeinen askel sisään, nousun 1.0 s ulos
//   auto tiellä, katoksen ja hänen edessä (D 0.99)     | aksentti_A_033 (nokka hänen kohdallaan), BUSSI.v    | tasainen nopeus
//   kamera väljenee keskikuvaan, hän nousee           | matala_sisaan_011 .. aksentti_A_033              | nousu 1.0 s
//   käsi ylös (tien suuntaan, kämmen auki)            | huippu täsmälleen aksentti_A_033                 | 0.9 s
//   linja-auton keula hänen kohdallaan                | aksentti_A_033 (paikka = tasainen nopeus, XH ratkaistu kameran näkymästä) | BUSSI.v
//   valot pyyhkivät hänen ylitseen (valokaista oikealta vasemmalle) | aksentti_A_033 (keulan paikka)     | seuraa keulaa
//   ilmavirta: räntä, tukka ja huivi samaan puuskaan   | aksentti_A_033 .. + bussin pituus/vauhti         | vaimenee 1.3 s
//   käännös vasemmalle (peittyy auton taakse)          | aksentti_A_033 + bussin pituus/vauhti/2          | auto peittää
//   leuka tiukkana                                    | aksentti_A_033 + 0.3 .. + 1.2                    | 0.9 s
//   kamera takaisin lähikuvaan                        | aksentti_B_110 .. dim_aalto_026                  | integroitu orkesteri
//   kortti taskuun (TOIMINNOT.korttiTaskuun 0 -> 1)    | aksentti_B_110 + 0.05 .. dim_aalto_026.alku - 0.65 | 1.3 s
//   kortti taskusta (TOIMINNOT.korttiTaskuun 1 -> 0)   | aksentti_B_108 - 0.6 .. + 0.6 (kortti näkyy vasta kun käsi on taskulla) | 1.2 s
//   kamera vetäytyy laajaksi                          | aksentti_B_111 .. matala_sisaan_012              | integroitu orkesteri
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { kavely, TOIMINNOT, sekoitaAsento, luuranko, kulmaA, ASENNOT } from '../keho.js';
import { piirraKorttiEsine, piirraKortinKadet } from './kortti_esine.js';
import { ILMEET } from '../hahmo.js';
import { pallo, AINEET } from '../kuula.js';
import { kortti as harju } from './k03.js';
import { kortti as sauna } from './k05.js';
import { kortti as tunturi } from './k07.js';
import { kortti as harjuT } from './k14.js';
import { kortti as saunaT } from './k16.js';
import { kortti as tunturiT } from './k17.js';

// ALKU (vedos 1, t < fermaatti_001.loppu = 31,86; Niko 17.12.: vanha pysäkki palautetaan, käsikirjoitus v5 K01-K02 + X1): sama yö, hän kantaa lasikuulaa
// KAHDELLA kädellä (kortti poistettu), kuulan sisällä harju (k03). Vain t < V.A.loppu; k11:n oma ikkuna 302,24-328,92 ja muut ajat eivät muutu.
// ANKKURITAULUKKO (ALKU)
//   näkyvä asia / liike                                   | cue / kanava                                         | aikavakio
//   askeleet: yksi askel per KAHTA iskua (jokainen askel iskulla; per isku matka 3400 yks., pysäkki ei mahtuisi kuvaan) | S.ev.iskut (fas, C1-Hermite) | askel = ASKEL
//   kuva avautuu: kamera lähikuvasta (kuula) laajaksi      | korkea_sisaan_001.t -> korkea_sisaan_002.t           | smoothstep, log-zoom
//   askeleet hidastuvat, pysähtyy lampun alle              | ritardando_001.alku -> ensimmäinen isku sen jälkeen  | viimeinen askel easeOut (kuutio)
//   kamera lähenee pysähtynyttä hahmoa                     | ritardando_001.alku -> cresc_aalto_004.alku          | smoothstep, log-zoom
//   kuula nousee lampun valoon                             | harmonia_vaihto_006.t -> cresc_aalto_004.alku        | smoothstep
//   keinutus + hile myrskyksi                              | iskut cresc_aalto_004.alku .. fermaatti_001.alku     | piikki 0,16 s ylös, 0,30 s alas; kimalle.ravistukset
//   kuulan nykäys (pieni)                                  | aksentti_A_002.t                                     | piikki 0,16 / 0,30 s
//   X1: kamera kuulaa kohti, kuula täyttää kuvan, sisus = k03 | fermaatti_001.alku -> .loppu                      | log-zoom (kuulan säde R^(1-e) * 1500^e)
//   räntä aaltoina (tiheys), lampun keila                  | puupuhaltimet + jouset_arco, keski (kuten ennen)     | pehmea
const ALKU_RAJA = 'fermaatti_001';

const HOR = 560, VR = 790, F = 4000, CXk = 960, CYk = 540;
const HK = 230, ASKEL = 4.4 * HK / 7.5;
const KATOS = { x0: -340, x1: 40, etu: 1.1, taka: 1.2, kork: 300 };   // katos seisoo tien TAKAPIENTAREELLA: avoin etupuoli (etu) tielle ja kameraan päin, umpinainen takaseinä (taka) metsään päin; päädyt avoimet
const LAMPPU = { X: 390, D: 1.12, kork: 640, varsi: 230 };   // lamppu katoksen oikealla puolella, pää (X=160) katoksen reunan ulkopuolella
const PENKKI = { y: 51, x0: -182, x1: 0, D: 1.18 };      // istuinkorkeus = rigin istuin 1.55 pään mittaa
const ISTUIN = { X: -150, D: 1.15, DKAT: 1.085 };   // DKAT = pientare katoksen edessä (tien ja katoksen välissä)
const TIE = { lahi: 420, kauko: -300, piennar: -900, keski: 185 };   // etäisyys auton reitistä kameraa kohti (+); tie on KAMERAN ja katoksen välissä; auto ajaa kauempana (oikea) kaistalla, keskiviiva sen kameran puolella
const BUSSI = { L: 1500, hw: 165, H: 400, v: 2100, Zc: 3950 };
const REITTI = { Xk: 1000, R: 1800, kaltevuus: 0.2 };                // kaukainen tie tulee oikealta takaa, kaartuu kaistalle
const ZOOM = { tele: 1.9, laaja: 1.12, lahi: 4.4, bussi: 1.7 };
const KORTTI_KOKO = 440;

const P = {   // paletti: lyijy, asfaltti ja katos (sinertävä harmaa), suon oliivinharmaa, räntä, katulampun lämmin (ainoa valonlähde; katoksessa ei toista lamppua)
  tausta: '#24272B',
  taivas: ['#464C53', '#575D63', '#6B7075', '#8D8F8A'],
  pilvi: '#3E444A', pilviV: '#353A40',
  metsa: '#3D454B', metsaValo: '#59616A',
  suo: ['#7E8079', '#6F6C5E', '#615D50', '#4F4C42', '#3B3A34'], vesi: '#646D74', kiilto: '#B4BBBD',
  asfaltti: '#3A3E43', asfalttiV: '#2E3236', viiva: '#B4B7B1', piennar: '#5E5B54',
  katos: '#5A6067', katosV: '#3F444A', runko: '#2B2F34', lasi: 'rgba(170,184,192,0.22)', kyltti: '#5D7795',
  lamppu: '#F3DCAA', kiila: 'rgba(236,196,130,0.22)', kiila2: 'rgba(236,196,130,0.16)',
  bussi: '#5E6C79', bussiV: '#4A5661', bussiAla: '#2E363D', raita: '#D3DBDF', raitaSin: '#2F5F8F', ikkuna: '#252C31', ikkunaSisa: '#C9BD8A', pyora: '#15181B', ajovalo: '#FFF6DC',
  keilaMaa: 'rgba(236,240,238,0.14)', keilaIlma: 'rgba(236,240,238,0.08)',
  sara: '#2C2F2D', sara2: '#454842',
};

function korttiKuva(c, w, h) {   // hahmon kädessä: sama kortti kuin sisäkuvassa (etupuoli, märkä)
  piirraKorttiEsine(c, { x: w / 2, y: h / 2, leveys: w * 0.98, kaydyt: [1, 2, 3, 4, 5], kuluma: 0.7 });
}

const hull = (pts) => {   // kupera peite (monotone chain)
  const p = pts.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lo = [], up = [];
  for (const q of p) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], q) <= 0) lo.pop(); lo.push(q); }
  for (const q of p.slice().reverse()) { while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], q) <= 0) up.pop(); up.push(q); }
  return lo.slice(0, -1).concat(up.slice(0, -1));
};
const polku2 = (c, pts) => { c.beginPath(); pts.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.closePath(); };
const taytto = (c, pts, vari) => { polku2(c, pts); c.fillStyle = vari; c.fill(); };

function valmistele(S) {
  const c = (id) => S.cue(id), ta = (id) => { const x = c(id); return x.t ?? x.alku; };
  const tA = c('dim_aalto_025').alku, tIn = ta('matala_askel_017'), tK = c('cresc_kaari_006').alku, tR = c('ritardando_005').alku;
  const tKortti = ta('aksentti_B_108'), tM = ta('matala_askel_018'), tMs = ta('matala_sisaan_011'), tBus = ta('aksentti_A_033');
  const tB110 = ta('aksentti_B_110'), tLahto = c('dim_aalto_026').alku, tB111 = ta('aksentti_B_111'), tLoppu = ta('matala_sisaan_012');
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const et = S.voima((t) => 0.3 + A(t), { massa: 3, kitka: 1.5 });
  const G = (t) => et.paikka(t);
  const osuus = (a, b, t) => clamp((G(t) - G(a)) / Math.max(G(b) - G(a), 1e-6), 0, 1);
  const tuuliV = S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 });
  const ranta = S.voima((t) => 0.35 + A(t), { massa: 1, kitka: 0.6 });
  const vaihe = S.voima((t) => 0.15 + A(t), { massa: 1.5, kitka: 1 });
  const pilvi = S.voima((t) => 0.05 + 0.6 * S.kanava('matala', t), { massa: 3, kitka: 1.5 });
  const tuuliH = S.pehmea('orkesteri_aanekkyys', 0.3, 1.2);
  const mel = S.pehmea('keski', 0.4, 1.2);
  const puu = S.pehmea('puupuhaltimet', 0.2, 0.8), jou = S.pehmea('jouset_arco', 0.2, 0.8);

  // --- iskujen vaihe: fas(t) = iskujen lukumäärä (C1-Hermite kaikkien iskujen läpi, vauhti jatkuva) ---
  const bi = S.ev.iskut.filter((x) => x >= tA - 3 && x <= tLoppu + 3);
  const bsl = bi.map((x, k) => (k === 0 ? 1 / (bi[1] - bi[0]) : k === bi.length - 1 ? 1 / (x - bi[k - 1]) : 2 / (bi[k + 1] - bi[k - 1])));
  const fas = (t) => {
    const n = bi.length;
    if (t <= bi[0]) return (t - bi[0]) * bsl[0];
    if (t >= bi[n - 1]) return n - 1 + (t - bi[n - 1]) * bsl[n - 1];
    let k = 0; while (t > bi[k + 1]) k++;
    const h = bi[k + 1] - bi[k], u = (t - bi[k]) / h, u2 = u * u, u3 = u2 * u;
    return (2 * u3 - 3 * u2 + 1) * k + (u3 - 2 * u2 + u) * h * bsl[k] + (-2 * u3 + 3 * u2) * (k + 1) + (u3 - u2) * h * bsl[k + 1];
  };
  const rate = (t) => (fas(t + 0.02) - fas(t - 0.02)) / 0.04;
  const tStop = bi.filter((x) => x <= tR + 0.05).pop();               // viimeinen isku ennen istuutumista
  // poistuminen: askelta per isku / 2, nousee vauhtiin; kuljettu askelmäärä = integraali (taulukko 120 Hz)
  const NH = 120, nU = Math.ceil((tLoppu + 1 - tLahto) * NH) + 2, uTab = new Float32Array(nU);
  { let acc = 0; for (let i = 1; i < nU; i++) { const tt = tLahto + i / NH; acc += 0.5 * rate(tt) * smooth(tLahto + 0.2, tLahto + 1.6, tt) / NH; uTab[i] = acc; } }
  const ulosFas = (t) => { const x = clamp((t - tLahto) * NH, 0, nU - 1.001), i = Math.floor(x); return uTab[i] + (uTab[i + 1] - uTab[i]) * (x - i); };
  // kortin pyyhkäisyt: iskut kuivausikkunassa
  const iskutKuiv = bi.filter((x) => x >= tKortti + 0.4 && x <= tM - 0.4);

  // --- ränti: 3D-hiukkaset (X, Y, syvyys), deterministiset ---
  const NR = 7600, rx = new Float32Array(NR), ry = new Float32Array(NR), rd = new Float32Array(NR), rv = new Float32Array(NR), rh = new Float32Array(NR);
  for (let i = 0; i < NR; i++) { rx[i] = hash(i * 1.37 + 3) * 5600; ry[i] = hash(i * 2.11 + 7) * 800; rd[i] = 0.86 + 0.98 * hash(i * 3.3 + 1) ** 1.3; rv[i] = 0.7 + 0.6 * hash(i * 5.1 + 2); rh[i] = hash(i * 7.9 + 5); }

  const V = { tA, tIn, tK, tR, tKortti, tM, tMs, tBus, tB110, tLahto, tB111, tLoppu, G, osuus, tuuliV, ranta, vaihe, pilvi, tuuliH, mel, puu, jou,
    fas, rate, tStop, ulosFas, iskutKuiv, rx, ry, rd, rv, rh };
  V.tTail = tBus + BUSSI.L / BUSSI.v;
  // --- ALKU: askelten ajat iskuista (joka toinen isku, viimeinen = ensimmäinen isku ritardando_001:n alun jälkeen) ---
  { const ISK = S.ev.iskut.filter((x) => x <= 40), tRit = c('ritardando_001').alku, tF = c(ALKU_RAJA);
    let iS = ISK.findIndex((x) => x >= tRit - 0.05); if (iS < 0) iS = ISK.length - 1;
    const st = []; for (let i = iS; i >= 0; i -= 2) st.unshift(ISK[i]);
    const hasl = st.map((x, k) => (k === 0 ? 1 / (st[1] - st[0]) : k === st.length - 1 ? 1 / (x - st[k - 1]) : 2 / (st[k + 1] - st[k - 1])));
    const fas = (t) => {
      const n = st.length;
      if (t <= st[0]) return (t - st[0]) * hasl[0];
      if (t >= st[n - 1]) return n - 1 + (t - st[n - 1]) * hasl[n - 1];
      let k = 0; while (t > st[k + 1]) k++;
      const h = st[k + 1] - st[k], u = (t - st[k]) / h, u2 = u * u, u3 = u2 * u;
      return (2 * u3 - 3 * u2 + 1) * k + (u3 - 2 * u2 + u) * h * hasl[k] + (-2 * u3 + 3 * u2) * (k + 1) + (u3 - u2) * h * hasl[k + 1];
    };
    const RAV = S.ev.iskut.filter((x) => x >= c('cresc_aalto_004').alku - 0.01 && x < c('fermaatti_001').alku - 0.01);
    V.A = { loppu: tF.loppu, tF0: tF.alku, tF1: tF.loppu, tIn: c('korkea_sisaan_001').t, tIn2: c('korkea_sisaan_002').t, tRit, tStop: st[st.length - 1], n1: st.length - 1, fas,
      tA2: c('aksentti_A_002').t, tNosto: c('harmonia_vaihto_006').t, tCr: c('cresc_aalto_004').alku, RAV };
  }
  {   // PENKKI-INSERTIT: ikkunat = aikajanan k11-ikkunat (vedos 1), tapahtumat cueista ja iskuista
    const KESA = [{ kortti: harju, aine: AINEET.harju }, { kortti: sauna, aine: AINEET.sauna }, { kortti: tunturi, aine: AINEET.tunturi }];
    const TALVI = [{ kortti: harjuT, aine: AINEET.harjuTalvi }, { kortti: saunaT, aine: AINEET.saunaTalvi }, { kortti: tunturiT, aine: AINEET.tunturiPyry }];
    const isk = (a, b) => S.ev.iskut.filter((x) => x >= a && x <= b), lahin = (x) => S.ev.iskut.reduce((m, y) => (Math.abs(y - x) < Math.abs(m - x) ? y : m));
    const tB52 = ta('aksentti_B_052'), a049 = ta('aksentti_A_049');
    V.P = [
      { a: 88.94, b: 94.4, sarja: KESA, kasi: 0, vaihto: [c('fermaatti_003').alku, c('fermaatti_003').alku + 1.0, 0, 1], rav: [c('cresc_aalto_009').alku], jaa: [ta('pudotus_001'), c('tauko_001').loppu],
        xa: ta('subito_f_001'), xaId: 1, sweep: [ta('pudotus_001'), c('fermaatti_003').alku] },
      { a: 158.62, b: 161.87, sarja: KESA, kasi: 1, vaihto: [158.62, 159.62, 1, 2], rav: [tB52], xa: tB52 + 0.1, xaId: 2 },
      { a: 177.15, b: 177.95, sarja: KESA, kasi: 2, rav: [], saro: () => 1, saroId: 2 },
      { a: 415.11, b: 424.9, sarja: TALVI, kasi: 0, rav: isk(422.4, 423.9), nosto: c('cresc_aalto_037').alku, xa: ta('aksentti_A_042'), xaId: 0 },
      { a: 480.68, b: 483.28, sarja: TALVI, kasi: 1, rav: [lahin(482.6)], xa: lahin(482.6), xaId: 1 },
      { a: 532.1, b: 536.5, sarja: TALVI, kasi: 2, rav: [lahin(534.34), lahin(535.1)], saro: () => 1, saroId: 2, xa: lahin(535.92), xaId: 2 },
      { a: 604.67, b: 605.47, sarja: TALVI, kasi: 2, rav: [], saro: (t) => 1 + smooth(a049, a049 + 0.3, t), saroId: 2 },
      { a: 685.19, b: 685.89, sarja: TALVI, kasi: 2, rav: [], saro: () => 3, saroId: 2 },
    ];
  }
  V.pattA = (s) => [V.reittiT1[0] + s, BUSSI.Zc];   // alussa tie on suora (hän kävelee kauas oikealta; kaarre vain k11:n omassa ikkunassa)
  // --- auton reitti: kaukainen suora (oikealta takaa) -> kaarre -> kaista (Z = Zc, vasemmalle) ---
  { const R = REITTI.R, a = REITTI.kaltevuus, l = Math.hypot(a, 1), u = [a / l, 1 / l], d0 = [-u[0], -u[1]];
    const cosD = d0[0] * -1, Dl = Math.acos(cosD), tl = R * Math.tan(Dl / 2);
    const Pk = [REITTI.Xk, BUSSI.Zc], T1 = [Pk[0] - tl, Pk[1]], Cc = [T1[0], T1[1] + R], arc = R * Dl;
    const T0 = [Pk[0] + u[0] * tl, Pk[1] + u[1] * tl];
    V.patt = (s) => {   // s = matka kaistan alkupisteestä T1 taaksepäin (negatiivinen = kaistalla vasemmalle)
      if (s <= 0) return [T1[0] + s, BUSSI.Zc];
      if (s <= arc) { const psi = -Math.PI / 2 + s / R; return [Cc[0] + R * Math.cos(psi), Cc[1] + R * Math.sin(psi)]; }
      return [T0[0] + u[0] * (s - arc), T0[1] + u[1] * (s - arc)];
    };
    V.reittiArc = arc; V.reittiT1 = T1;
  }
  // keula täsmälleen hänen kohdallaan aksentti_A_033:ssa: ratkaise s0 kameran näkymästä (bisektio)
  const cam = kamera(tBus, S, V), hb = hanen(V, tBus), zs = cam.zoom, ss = 1 - 1 / zs;
  const pp = (X, Y, D) => { const d = Math.max(D - ss, 1e-3); return [CXk + (X - (cam.x - CXk)) / d, CYk + ((HOR - CYk) * D + (VR - HOR - Y) - (cam.y - CYk)) / d]; };
  const xh = pp(hb.X, 0, hb.D)[0];
  let lo = -3000, hi = 6000;
  for (let i = 0; i < 60; i++) { const m = (lo + hi) / 2, q = V.patt(m); if (pp(q[0], 85, q[1] / F)[0] < xh) lo = m; else hi = m; }
  V.s0 = (lo + hi) / 2;
  return V;
}

// hänen paikkansa, tilansa ja ajoituksensa (kaikki cue- ja iskusidottuja)
function alkuHanen(V, t) {   // ALKU: askel per kaksi iskua, viimeinen askel hidastuu (kuutio easeOut) ja päättyy iskulle lampun alle
  const A = V.A, rem = Math.max(0, A.n1 - A.fas(t)), p = rem >= 1 ? rem : 2 * rem * rem - rem * rem * rem;
  const X = LAMPPU.X - LAMPPU.varsi + ASKEL * p, sykli = (A.n1 - p) / 2;
  return { X, D: ISTUIN.DKAT, kav: 1 - smooth(A.tStop - 0.05, A.tStop + 0.35, t), sykli, istuu: 0, nost: 0, kuiv: 0, e: 0, suunta: -1, leuka: 0, sisaan: 0, alku: true };
}
function hanen(V, t) {
  if (V.A && t < V.A.loppu) return alkuHanen(V, t);
  { const w = penkkiTaso(V, t); if (w) return penkkiHanen(V, t, w); }
  let X, kav, sykli;
  if (t <= V.tStop) { const st = V.fas(V.tStop) - V.fas(t); X = ISTUIN.X + ASKEL * st; /* tulee oikealta, kulkee vasemmalle: sama suunta koko kohtauksen */ sykli = V.fas(t) / 2; kav = 1; }
  else if (t < V.tLahto) { X = ISTUIN.X; sykli = V.fas(V.tStop) / 2; kav = 1 - smooth(V.tStop, V.tStop + 0.5, t); }
  else { const u = V.ulosFas(t); X = ISTUIN.X - ASKEL * u; sykli = u / 2; kav = smooth(V.tLahto, V.tLahto + 0.8, t); }
  const stepsFromSeat = Math.abs(ISTUIN.X - X) / ASKEL;
  const D = t < V.tMs ? lerp(ISTUIN.DKAT, ISTUIN.D, smooth(0.0, 1.0, 1.0 - stepsFromSeat)) : lerp(ISTUIN.D, ISTUIN.DKAT, smooth(V.tMs + 0.15, V.tMs + 1.15, t));   // sisään pilarin ja penkin editse tasolla DKAT (ne piirtyvät hänen takanaan), viimeisellä askeleella penkille (D 1.15); nousun yhteydessä (istuu laskee) astuu penkin edestä tasolle DKAT ja kävelee ulos sitä pitkin
  const istuu = smooth(V.tR, V.tR + 1.4, t) * (1 - smooth(V.tMs + 0.15, V.tMs + 1.15, t));
  const nost = smooth(V.tMs + 0.1, V.tBus - 0.6, t) * (1 - smooth(V.tTail + 0.05, V.tTail + 1.25, t));   // käsi ylös ENNEN autoa (huippu 0.6 s ennen A_033), laskee heti kun auton perä on ohi (A_033 + pituus/vauhti)
  const kuiv = smooth(V.tKortti + 0.5, V.tKortti + 0.9, t) * (1 - smooth(V.tM - 0.9, V.tM - 0.45, t));
  const tasku = smooth(V.tLahto - 1.0, V.tLahto - 0.5, t);
  const ylos = smooth(V.tKortti - 0.2, V.tKortti + 1.0, t);
  const alas = smooth(V.tMs + 0.1, V.tMs + 0.9, t);
  let e = ylos * (1 - 0.8 * alas);
  e = lerp(e, 0.85, tasku) * (1 - smooth(V.tLahto - 0.3, V.tLahto + 0.3, t));
  const suunta = -1;   // ei käännöstä: vartalon suunta sama joka ruudussa
  const leuka = smooth(V.tBus + 0.3, V.tBus + 1.2, t);
  const sisaan = 0;                                                                                       // kortin lähikuvaa ei näytetä (tuotanto P27, käsikirjoitus 3.2a)
  return { X, D, kav, sykli, istuu, nost, kuiv, e, suunta, leuka, sisaan };
}

function kasvoY(h) { return HK * (0.93 - 0.31 * h.istuu); }                // kasvojen korkeus (maailman yks.)
// kamera: viitetason piste (x, y), joka on ruudun keskellä; kohde hahmon kohdalla tasolla D: x = CX + X, y = ...
function fokus(h, Yf, johto) { return [CXk + h.X + johto, CYk + (HOR - CYk) * h.D + (VR - HOR) - Yf]; }

function alkuKamera(t, S, V) {
  const A = V.A, h = alkuHanen(V, t), lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
  const nosto = smooth(A.tNosto, A.tCr, t);
  const pallo0 = fokus(h, (0.62 - 0.04 * nosto) * HK + 18 * nosto, -32 - 11 * nosto);                         // kuulan paikka (hän katsoo vasemmalle)
  const span = h.X - (LAMPPU.X - LAMPPU.varsi) + 500, zw = clamp(1920 / span, 0.9, 1.6);
  const wx = CXk + (h.X + (LAMPPU.X - LAMPPU.varsi)) / 2, wy = 590;
  const e1 = smooth(A.tIn, A.tIn2, t), e2 = smooth(A.tRit, A.tCr, t), e3 = smooth(A.tF0, A.tF1, t);
  const yl = fokus(h, 0.52 * HK, -32)[1];   // lähikuva: kehys kuulassa ja käsissä, kasvot jäävät yläreunan yli
  let zoom = lz(11, zw, e1), x = lerp(pallo0[0], wx, e1), y = lerp(yl, wy, e1);
  zoom = lz(zoom, 6.5, e2); x = lerp(x, pallo0[0], e2); y = lerp(y, pallo0[1], e2);
  zoom = lz(zoom, 11, e3); x = lerp(x, pallo0[0], e3); y = lerp(y, pallo0[1], e3);
  return { x, y, zoom, kehys: 0 };
}
function kamera(t, S, V) {
  if (V.A && t < V.A.loppu) return alkuKamera(t, S, V);
  { const w = penkkiTaso(V, t); if (w) return penkkiKamera(t, S, V, w); }
  const h = hanen(V, t);
  const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
  const dir = h.suunta;
  const seuraa = fokus(h, kasvoY(h) * 0.5, -120);
  let zoom = 1, x = CXk, y = CYk;
  const e0 = smooth(0, 1, V.osuus(V.tIn, V.tK, t));
  zoom = lz(1, ZOOM.tele, e0); x = lerp(CXk + h.X - 520, seuraa[0], e0); y = lerp(CYk, seuraa[1], e0);
  const laaja = [CXk + 230, 560];
  if (t > V.tK) { const e = smooth(0, 1, V.osuus(V.tK, V.tR, t)); zoom = lz(ZOOM.tele, ZOOM.laaja, e); x = lerp(seuraa[0], laaja[0], e); y = lerp(seuraa[1], laaja[1], e); }
  const lahiIst = fokus({ ...h, istuu: 1, D: ISTUIN.D, X: ISTUIN.X }, kasvoY({ istuu: 1 }) - 10, -20);
  if (t > V.tR) { const e = smooth(0, 1, V.osuus(V.tR, V.tM, t)); zoom = lz(ZOOM.laaja, ZOOM.lahi, e); x = lerp(laaja[0], lahiIst[0], e); y = lerp(laaja[1], lahiIst[1] - 10, e); }
  const keski = [CXk + 50, 540];
  if (t > V.tMs) { const e = smooth(0, 1, V.osuus(V.tMs, V.tBus - 0.5, t)); zoom = lz(ZOOM.lahi, ZOOM.bussi, e); x = lerp(lahiIst[0], keski[0], e); y = lerp(lahiIst[1] - 10, keski[1], e); }
  const lahiSt = fokus({ ...h, istuu: 0, D: ISTUIN.D, X: ISTUIN.X, suunta: -1 }, kasvoY({ istuu: 0 }) - 10, 0);
  if (t > V.tB110) { const e = smooth(0, 1, V.osuus(V.tB110, V.tLahto + 0.4, t)); zoom = lz(ZOOM.bussi, ZOOM.lahi * 0.96, e); x = lerp(keski[0], lahiSt[0] - 20, e); y = lerp(keski[1], lahiSt[1] - 10, e); }
  if (t > V.tLahto) {   // jatkuva: lähtö edellisen vaiheen arvosta tLahto:ssa (ei hyppyä cuen kohdalla)
    const eL = smooth(0, 1, V.osuus(V.tB110, V.tLahto + 0.4, V.tLahto)), x0 = lerp(keski[0], lahiSt[0] - 20, eL), y0 = lerp(keski[1], lahiSt[1] - 10, eL);
    const e0b = smooth(0, 1, V.osuus(V.tLahto + 0.4, V.tB111, t)); const seur = fokus(h, kasvoY(h) - 10, -20); x = lerp(x0, seur[0], e0b); y = lerp(y0, seur[1], e0b);
  }
  if (t > V.tB111) { const e = smooth(0, 1, V.osuus(V.tB111, V.tLoppu, t)); zoom = lz(ZOOM.lahi * 0.96, 1.0, e); const seur = fokus(h, kasvoY(h) - 10, -20); x = lerp(seur[0], CXk - 420, e); y = lerp(seur[1], 560, e); }
  return { x, y, zoom, kehys: 0 };
}

// hahmon asento: kortti-asento + kuivaus + käsi ylös + kävely
const pohjaKT = (a) => a.kT || 0;
function asento(S, V, t, h) {
  let a = TOIMINNOT.kortti(h.e, { istuu: h.istuu });
  const base1 = TOIMINNOT.kortti(1, { istuu: h.istuu });
    if (h.kuiv > 0.001) {   // kuivaus: lähikäsi (kortti) hankaa kaukokäden kyynärvartta (hiha): yksi veto per isku
    const SE = [base1.ikE[0] - 1.12, base1.ikE[1] + 0.82], ST = [SE[0] + 0.86, SE[1] - 0.04];
    const vT = [48, 44, 0], dA = (g) => [Math.sin(g * Math.PI / 180), -Math.cos(g * Math.PI / 180)];
    const El = [ST[0] + 1.1 * dA(vT[0])[0], ST[1] + 1.1 * dA(vT[0])[1]], Wr = [El[0] + 0.9 * dA(vT[0] + vT[1])[0], El[1] + 0.9 * dA(vT[0] + vT[1])[1]];
    a = { ...a, vT: a.vT.map((x, i) => lerp(x, vT[i], h.kuiv)) };
    a.ikT = a.ikT.slice(); a.ikT[3] = a.ikT[3] * (1 - h.kuiv);
    const ph = S.ennakoi(V.iskutKuiv, t, { ennen: 0.3, jalkeen: 0.3, muoto: 'kosini' });
    const pos = [lerp(El[0] + 0.15, Wr[0] - 0.35, ph), lerp(El[1] + 0.02, Wr[1] + 0.02, ph) + 0.25];
    a.ikE = [lerp(a.ikE[0], pos[0], h.kuiv), lerp(a.ikE[1], pos[1], h.kuiv), lerp(a.ikE[2], 96, h.kuiv), 1];
    a.korttiKulma = lerp(a.korttiKulma || 0, 4, h.kuiv);
  }
  if (h.nost > 0.001) {   // käsi ylös: kaukokäsi, kämmen auki tien suuntaan olan korkeudella (pysäytys), kyynärpää koukussa; rigin kammenPintaan kuvitteelliseen pystypintaan
    const nn = TOIMINNOT.kammenPintaan(h.nost, [1.55, 5.5], { kasi: 'T', pohja: a });
    const kk0 = pohjaKT(a), sorm = t < V.tBus ? smooth(0.5, 1, h.nost) : 1 - smooth(V.tTail + 0.7, V.tTail + 1.4, t);   // sormet avautuvat viimeisinä käden noustessa ja rentoutuvat viimeisinä sen laskiessa
    a = { ...nn, kT: lerp(kk0, 5, sorm), kmT: undefined };
    a.s2 = (a.s2 || 0) - 3 * h.nost; a.olat = (a.olat || 0) + 0.1 * h.nost;
    a.paa = (a.paa || 0) - 8 * h.nost;
  }
  // kortti ilmestyy ja katoaa VAIN rigin TOIMINNOT.korttiTaskuun kautta: otto vaihe 1 -> 0 (B_108), pano 0 -> 1 (B_110 -> dim_aalto_026)
  const vOtto = 1 - smooth(V.tKortti - 0.6, V.tKortti + 0.6, t), vPano = smooth(V.tB110 + 0.05, V.tLahto - 0.65, t);
  const kk = luuranko(a).kE, pito = [kk.W[0], kk.W[1], kulmaA(kk.hx)];
  const pohja = { ...a, ikE: [0, 0, 0, 0], kortti: 0, kE: 0, korttiKulma: 0 };
  return { ...TOIMINNOT.korttiTaskuun(pohja, t < V.tB110 ? vOtto : vPano, { pito, kulma: a.korttiKulma || 0 }), ilme: a.ilme };
}
// Lasikuula (alku ja penkki-insertit): yksi piirtofunktio. o = {kortti (sisämaailma), aine (AINEET.*), rav, ravV, saro, e3 (X: säde R^(1-e) * RF^e), asettunut, tK, siemen, nimi}.
// Mitat 1920-koordinaateissa kerrottuna kankaan koolla (sk = pääkankaan leveys / 1920; rigin puskuri voi olla eri kokoinen, siksi sk annetaan).
function kuula(cc, S, t, X, Y, rr, sk, o) {
  const e3 = o.e3 || 0, RF = 1500 * sk;
  const R = Math.pow(rr, 1 - e3) * Math.pow(RF, e3), D = 2 * R / sk, X2 = lerp(X, 960 * sk, e3), Y2 = lerp(Y, 540 * sk, e3);
  const sisa = (x2) => {
    o.kortti.piirraKuvaan(x2, t, 1920, 1080, S, { x: 960, y: 560, zoom: 1, esine: true });
    if (e3 > 0.001) { x2.save(); x2.globalAlpha = e3; o.kortti.piirraKuvaan(x2, t, 1920, 1080, S); x2.restore(); }   // X: lopussa kohteen oma kamera: saumaton leikkaus
  };
  pallo(cc, {
    x: X2, y: Y2, r: R, t: o.tK ?? t, S, nimi: o.nimi || 'kasissa', sisa, sisaKeski: [960, lerp(600, 540, e3)], sisaSade: lerp(560, R / sk * 1.0034, e3), linssi: lerp(0.96, 0.2, e3),
    kimalle: { ...o.aine, maara: Math.round(o.aine.maara * lerp(1, 0.28 * 1920 * 1080 / (D * D), e3)), mittakaava: lerp(0.91, 0.68 * 1080 / D, e3), siemen: o.siemen ?? 3,
      kasa: { x: X2 - R * 0.1, y: Y2 + R * 0.62, rx: R * 0.5, ry: R * 0.18 }, asettunut: o.asettunut || 0, ravistukset: o.rav || [], ravistusVoima: o.ravV, valo: [-0.6, -0.8] },
    valo: [-0.6, -0.8], valoVari: '#FFE6BC', ymparisto: '#7C8EA8', rengas: 1.3 * (1 - e3), marka: 1 - e3, saro: o.saro || 0, laatu: R / sk > 250 ? 1.3 : 1.0,
  });
}
const alkuSpec = (V, t) => { const A = V.A, r0 = A.RAV[0] ?? A.tCr;
  return { kortti: harju, aine: AINEET.harju, rav: A.RAV, e3: smooth(A.tF0, A.tF1, t), asettunut: 1.6 * (1 - 0.4 * smooth(A.tNosto, r0, t)) * (1 - smooth(r0 - 0.05, r0 + 0.3, t)) }; };
// ALKU: hahmon asento (kävely + kuulaKanto, kuula nousee valoon). Rigi kutsuu piirtoa; X1:n lopulla kuula piirretään pysyvässä kerroksessa kämmenten päälle (K.pp, K.po).
function alkuAsento(S, V, t, h, K) {
  const A = V.A, hN = smooth(A.tNosto, A.tCr, t), sp = alkuSpec(V, t), sk = K.ctx.canvas.width / 1920;
  let ny = 0;   // keinutus: piikki ylös iskusta (0,16 s), alas (0,30 s); aksentti_A_002: pieni nykäys
  for (const tk of A.RAV) ny += 0.55 * smooth(tk - 0.16, tk, t) * (1 - smooth(tk, tk + 0.30, t));
  ny += 0.12 * smooth(A.tA2 - 0.16, A.tA2, t) * (1 - smooth(A.tA2, A.tA2 + 0.30, t));
  const kv = kavely(h.sykli);   // kävelyn eteen kallistus (sama kuin ennen: räntää vasten), poistuu pysähtyessä
  const pohja = sekoitaAsento({ ...kv, s1: (kv.s1 || 0) + 6 * h.kav, s2: (kv.s2 || 0) + 7 * h.kav, kaula: (kv.kaula || 0) + 6 * h.kav }, ASENNOT.seisoo, 1 - h.kav);
  const piirto = (cc, X, Y, rr) => { K.pp = [X, Y, rr]; K.po = sp; if (sp.e3 < 0.5) kuula(cc, S, t, X, Y, rr, sk, sp); };
  return { ...TOIMINNOT.kuulaKanto(1, { korkeus: hN, katse: 0.55 * (1 - hN), nosto: ny, pohja }), kuula: 1, kuulaPiirto: piirto };
}

// PENKKI-INSERTIT (vedos 1): sama pysäkki yöllä, hän istuu katoksen penkillä, penkillä kolme lasikuulaa (yksi hänen käsissään). Vain ikkunoissa V.P (aikajanan k11-ikkunat).
// ANKKURITAULUKKO (PENKKI)
//   näkyvä asia / liike                                   | cue / kanava                                         | aikavakio
//   rekan valokeila pyyhkäisee penkin yli (pehmeä kaista)  | pudotus_001.t -> fermaatti_003.alku                  | smoothstep 0,6 s
//   hile jäätyy ilmaan (kimalteen aika seisoo)             | pudotus_001.t -> tauko_001.loppu                     | aika pysähtyy, jatkuu samasta kohdasta
//   kuulan vaihto (vanha penkille, uusi käsiin)            | fermaatti_003.alku (88,94 ikk.: 89,58), ikk. alku (158,62) | 1,0 s smoothstep, kädet laskevat vaihdon ajaksi
//   keinutus + hile myrskyksi                              | cresc_aalto_009.alku 91,05; aksentti_B_052 161,35; iskut 422,54/423,14/423,78; 482,6; 534,34/535,1 | piikki 0,16 s ylös, 0,30 s alas
//   kuula valoon (nosto)                                   | cresc_aalto_037.alku 422,98                          | smoothstep 0,9 s
//   hiusviiva (saro 1) / kasvaa (2) / särkyy (3)           | dim_aalto_013.alku 177,15; 532,1 alusta; aksentti_A_049 604,77 (1 -> 2); aksentti_A_062 685,19 (3) | 0,3 s
//   X3/X5/X11/X12/X13: kuulaan                             | subito_f_001 93,59 / aksentti_B_052 161,35 / aksentti_A_042 423,93 / isku 482,6 / isku 535,92 -> ikkunan loppu | log-zoom
const PEN_SLOT = [-96, -62, -28];   // kuulien paikat penkillä (X)
const PEN_Y = 51 + 16;              // kuulan keskipiste (penkin pinta + säde)
function penkkiTaso(V, t) { return (V.P || []).find((w) => t >= w.a && t < w.b) || null; }
function penkkiHanen(V, t, w) {
  return { X: ISTUIN.X, D: ISTUIN.D, kav: 0, sykli: 0, istuu: 1, nost: 0, kuiv: 0, e: 0, suunta: -1, leuka: 0, sisaan: 0, penkki: w };
}
// kuulan tila: kasi = käsissä oleva (0..2), vaihto = [vanha, uusi, u] kun kuulia vaihdetaan
function penkkiTila(V, t, w) {
  if (!w.vaihto) return { kasi: w.kasi, vaihto: null };
  const [t0, t1, a, b] = w.vaihto, u = smooth(t0, t1, t);
  if (t < t0) return { kasi: a, vaihto: null };
  if (t >= t1) return { kasi: b, vaihto: null };
  return { kasi: null, vaihto: [a, b, u] };
}
function penkkiSpec(V, t, w, id) {
  const j = w.sarja[id], rav = w.rav, sar = w.saro ? w.saro(t) : 0, e3 = w.xa != null ? smooth(w.xa, w.b, t) : 0;
  const tK = w.jaa && t > w.jaa[0] ? (t < w.jaa[1] ? w.jaa[0] : t - (w.jaa[1] - w.jaa[0])) : t;   // jäätynyt hile: aika seisoo
  return { kortti: j.kortti, aine: j.aine, rav: w.jaa ? rav.map((x) => x - (w.jaa[1] - w.jaa[0])) : rav, saro: id === w.saroId ? sar : 0, e3: id === w.xaId ? e3 : 0, tK: w.jaa ? tK : undefined, siemen: 3 + id, nimi: 'penkki' };
}
function penkkiKamera(t, S, V, w) {
  const h = penkkiHanen(V, t, w), lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
  const e3 = w.xa != null ? smooth(w.xa, w.b, t) : 0, lift = w.nosto ? smooth(w.nosto, w.nosto + 0.9, t) : 0;
  const base = fokus(h, 0.44 * HK, 45), ball = fokus(h, 0.30 * HK + 6 * lift, -10);
  let zoom = lz(3.5, 4.2, lift), x = base[0], y = base[1];
  if (w.saro) { zoom = lz(zoom, 5.4, 1); x = ball[0]; y = ball[1] + 0.12 * HK; }   // särön ikkunat: lähikuva kuulasta ja käsistä (hiusviiva / särö luettavissa)
  zoom = lz(zoom, 11, e3); x = lerp(x, ball[0], e3); y = lerp(y, ball[1], e3);
  return { x, y, zoom, kehys: 0 };
}
function penkkiAsento(S, V, t, h, K, w) {
  const tl = penkkiTila(V, t, w), sk = K.ctx.canvas.width / 1920;
  const lift = w.nosto ? smooth(w.nosto, w.nosto + 0.9, t) : 0;
  let ny = 0;
  for (const tk of w.rav) ny += 0.55 * smooth(tk - 0.16, tk, t) * (1 - smooth(tk, tk + 0.30, t));
  if (tl.vaihto) ny -= 0.6 * Math.sin(Math.PI * tl.vaihto[2]);   // kädet laskevat penkin tasolle vaihdon ajaksi
  const ist = TOIMINNOT.kortti(0, { istuu: 1 });
  const pohja = { ...ist, kortti: 0, kE: 0, kT: 0, korttiKulma: 0, ikE: [0, 0, 0, 0], ikT: [0, 0, 0, 0] };
  const xid = w.xaId;
  const piirto = (cc, X, Y, rr) => {
    K.pp = [X, Y, rr];
    const ids = tl.vaihto ? [tl.vaihto[0], tl.vaihto[1]] : [tl.kasi];
    for (const id of ids) {
      const sp = penkkiSpec(V, t, w, id);
      let px = X, py = Y, pr = rr;
      if (tl.vaihto) {   // vanha liukuu käsistä penkille, uusi penkiltä käsiin
        const sl = [K.slot[id][0] - K.bo[0], K.slot[id][1] - K.bo[1], K.slot[id][2]], u = id === tl.vaihto[0] ? tl.vaihto[2] : 1 - tl.vaihto[2];
        px = lerp(X, sl[0], u); py = lerp(Y, sl[1], u); pr = lerp(rr, sl[2], u);
      }
      if (id === xid) K.po = { ...sp, px: X, py: Y, pr: rr };
      if (sp.e3 < 0.5) kuula(cc, S, t, px, py, pr, sk, sp);
    }
  };
  return { ...TOIMINNOT.kuulaKanto(1, { korkeus: lift, katse: 0.5 * (1 - 0.5 * lift), nosto: ny, pohja }), kuula: 1, kuulaPiirto: piirto };
}

function piirra(K, t, S, V) {
  const vaihe = V.vaihe.paikka(t), rv = V.ranta.paikka(t);
  const tuuliK = (viive) => clamp(-0.2 - 1.0 * V.tuuliV.paikka(t - viive), -1, 1);
  const yS = (D) => K.horisontti + (K.vesiraja - K.horisontti) / D;
  const quad = (c, pts, vari) => { c.fillStyle = vari; c.beginPath(); pts.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.closePath(); c.fill(); };
  const mel = clamp((V.mel(t) - 0.5) / 0.35, 0, 1), lampKirk = 0.88 + 0.24 * mel;
  const gust = smooth(V.tBus - 0.5, V.tBus + 0.3, t) * Math.exp(-Math.max(t - V.tTail, 0) / 1.3);   // ilmavirta (A_033 + auton pituus)
  const h = hanen(V, t), alku = !!h.alku, pen = h.penkki || null, uusi = alku || !!pen, pat = alku ? V.pattA : V.patt;
  K.slot = {};
  const gustBus0 = smooth(0, 1, 1 - Math.abs((t - V.tBus + 0.1) / 1.5));   // auton valojen pyyhkäisyn voimakkuus (A_033)

  // ---- auton geometria (näkymän koordinaateissa) ----
  const sB = V.s0 - BUSSI.v * (t - V.tBus), nose = V.patt(sB), ref = V.patt(sB + BUSSI.L);
  let tx = nose[0] - ref[0], tz = nose[1] - ref[1]; { const l = Math.hypot(tx, tz); tx /= l; tz /= l; }
  const tail = [nose[0] - tx * BUSSI.L, nose[1] - tz * BUSSI.L], nn = [-tz, tx];
  const Wp = (u, v, Y) => K.p3(tail[0] + tx * u + nn[0] * v, Y, (tail[1] + tz * u + nn[1] * v) / F);
  const camX = K.P[0] - CXk;
  const bussiNakyy = t >= V.tR - 0.01;
  const bAlfa = smooth(V.tR, V.tR + 0.7, t);
  const bKeila = bAlfa * smooth(V.tBus - 2.6, V.tBus - 0.5, t) * (1 - smooth(V.tTail + 0.3, V.tTail + 1.3, t));   // ajovalojen keila kirkastuu auton lähestyessä
  const noseV = Wp(BUSSI.L, 0, 85), tailV = Wp(0, 0, 85);
  const bussiPaikalla = bussiNakyy && Math.max(noseV[0], tailV[0]) > -400 && noseV[2] < 6;
  // ajovalojen keila: ilmatilavuus (peite) ja maakiila
  let keilaIlma = null, keilaMaa = null;
  if (bussiPaikalla) {
    const hw2 = BUSSI.hw - 45, Lk = 3300, Wk = 560;
    const pn = (a, b, Y) => K.p3(nose[0] + nn[0] * a + tx * b, Y, (nose[1] + nn[1] * a + tz * b) / F);
    keilaIlma = hull([pn(55, 0, 60), pn(-55, 0, 60), pn(55, 0, 120), pn(-55, 0, 120), pn(Wk, Lk, 0), pn(-Wk, Lk, 0), pn(Wk, Lk, 360), pn(-Wk, Lk, 360)].map((q) => [q[0], q[1]]));
    keilaMaa = [pn(hw2, 0, 0), pn(-hw2, 0, 0), pn(-Wk, Lk, 0), pn(Wk, Lk, 0)].map((q) => [q[0], q[1]]);
  }
  // lampun keila (näkymän polygoni)
  const vL = K.p3(LAMPPU.X - LAMPPU.varsi, LAMPPU.kork + 10, LAMPPU.D);
  const g0 = K.p3(LAMPPU.X - LAMPPU.varsi - 300, 0, 1.0), g1 = K.p3(LAMPPU.X - LAMPPU.varsi + 260, 0, 1.0);
  const keilaLamppu = [[vL[0] - 22 * vL[2], vL[1] + 8 * vL[2]], [vL[0] + 22 * vL[2], vL[1] + 8 * vL[2]], [g1[0], g1[1]], [g0[0], g0[1]]];
  const keilaF = (f) => { const cx = (g0[0] + g1[0]) / 2, cy = (g0[1] + g1[1]) / 2;   // keila kapenee kohti akselia (f = 1 reuna, pienempi = ydin)
    return [keilaLamppu[0], keilaLamppu[1], [cx + (g1[0] - cx) * f, cy + (g1[1] - cy) * f], [cx + (g0[0] - cx) * f, cy + (g0[1] - cy) * f]]; };
  // YKSI päävalo: katulamppu (pää X = LAMPPU.X - varsi, korkeus kork + 10). Katoksen sisällä ei ole toista lamppua: katto varjostaa
  // maan lampun valolta X < ROOSTE (säde lampun päästä katon etureunan ohi maahan). Varjon pituus ja suunta lasketaan hahmon X:stä.
  const LX = LAMPPU.X - LAMPPU.varsi, LY = LAMPPU.kork + 10;
  const ROOSTE = (KATOS.x1 + 20) - (LX - (KATOS.x1 + 20)) * (KATOS.kork + 30) / (LY - (KATOS.kork + 30));   // maapiste, josta alkaen katon varjo loppuu
  // ohut heittovarjo maassa (pistevalo: poispäin lampusta); kork = esineen korkeus, w = leveys
  const varjoSliver = (c, X, kork, w, D, alfa) => {
    const dl = X - LX, reach = clamp(dl * kork / (LY - kork), -1200, 1200);
    const a = K.p3(X, 0, D), b = K.p3(X + reach, 0, D); if (Math.abs(reach) < 4) return;
    const gr = c.createLinearGradient(a[0], 0, b[0], 0); gr.addColorStop(0, `rgba(20,24,28,${alfa})`); gr.addColorStop(1, 'rgba(20,24,28,0)');
    c.fillStyle = gr; c.beginPath(); c.moveTo(a[0], a[1] - 1.5 * a[2]); c.lineTo(b[0], b[1] - 0.5); c.lineTo(b[0], b[1] + 0.5); c.lineTo(a[0], a[1] + w * 0.35 * a[2]); c.closePath(); c.fill();
  };

  // katon varjo: katto estää lampun suoran valon sen alta (valo osuu katon päälle ja maahan katoksen oikealle puolelle)
  const rtL = K.p3(KATOS.x0 - 20, KATOS.kork + 30, KATOS.etu), rtR = K.p3(KATOS.x1 + 20, KATOS.kork + 30, KATOS.etu);
  const ext = (r, k) => [vL[0] + (r[0] - vL[0]) * k, vL[1] + (r[1] - vL[1]) * k];
  const klipLamppu = (c, e = 0) => { const fe = ext(rtR, 8), fl = ext(rtL, 8), varjoKiila = [[rtL[0], rtL[1]], [rtR[0], rtR[1]], [fe[0] + 3 * e, fe[1]], [fl[0] - 3 * e, fl[1]]];   // e = reunan siirto (px): pehmeä reuna kerroksilla
    c.beginPath(); c.rect(-4000, -4000, 10000, 10000); varjoKiila.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.closePath(); c.clip('evenodd'); };

  // ---- räntä: vain valokeiloissa (lamppu + auton ajovalot) ----
  const tiheys = clamp(0.62 + 0.9 * (V.puu(t) - 0.15) + 0.5 * (V.jou(t) - 0.14), 0.45, 1);
  const wake = (() => {
    const aw = smooth(V.tBus - 0.2, V.tBus + 0.6, t) * Math.exp(-Math.max(t - V.tTail, 0) / 1.3);
    if (aw < 0.002 || !bussiPaikalla) return null;
    const c0 = Wp(-120, 0, 200), nm = Wp(BUSSI.L / 2, 0, 200);
    return { aw, cx: c0[0], cy: c0[1], mx: nm[0], span: Math.abs(noseV[0] - tailV[0]) };
  })();
  const ransta = (dMin, dMax, lw, perus) => (c) => {   // perus = räntä koko kuvassa (himmeä, pimeässä tumma); keilassa sama räntä näkyy kirkkaampana
    const polys = [];
    for (const f of [1, 0.75, 0.52, 0.32]) for (const e of [-34, 0, 34]) polys.push({ p: keilaF(f), klip: true, e, vari: `rgba(255,238,200,${0.1 * lampKirk})` });   // pehmeä reuna: sisäkkäiset keilat, räntä tihenee keskustaa kohti
    if (keilaIlma) polys.push({ p: keilaIlma, vari: `rgba(232,240,246,${0.7 * bKeila})` });
    const sx = [], sy = [], sk = [], si = [];
    for (let i = 0; i < V.rx.length; i++) {
      const dp = V.rd[i]; if (dp < dMin || dp >= dMax || dp - K.s < 0.05) continue;
      if (V.rh[i] > tiheys) continue;
      const xw = alku ? camX - 2800 + ((((V.rx[i] - rv * 900 * V.rv[i] - camX) % 5600) + 5600) % 5600)   // alku: räntäkenttä kiertyy kameran ympäri (maailma on pitkä, sama hiukkasjoukko)
        : -2800 + ((((V.rx[i] - rv * 900 * V.rv[i]) % 5600) + 5600) % 5600), yw = ((((V.ry[i] - rv * 900 * 0.13 * V.rv[i]) % 800) + 800) % 800);
      const q = K.p3(xw, yw, dp);
      let x = q[0], y = q[1];
      if (wake) {   // pyörre auton perässä + ilmavirran vetämä liike auton suuntaan
        const dx = x - wake.cx, dy = y - wake.cy, r = Math.hypot(dx, dy);
        const th = 2.1 * wake.aw * Math.exp(-r / 240), cs = Math.cos(th), sn = Math.sin(th);
        x = wake.cx + dx * cs - dy * sn; y = wake.cy + dx * sn + dy * cs;
        x -= 120 * wake.aw * Math.exp(-Math.abs(x - wake.mx) / (wake.span * 0.6 + 260));
      }
      sx.push(x); sy.push(y); sk.push(q[2]); si.push(i);
    }
    c.save(); c.strokeStyle = `rgba(176,188,198,${perus})`; c.lineCap = 'round'; c.lineWidth = lw; c.beginPath();   // koko kuvan räntä: sama tuuli ja samat hiukkaset kuin keilassa
    for (let j = 0; j < sx.length; j++) { const l = (9 + 14 * V.rv[si[j]]) * Math.sqrt(sk[j]) * (0.9 + 0.3 * (rv > 0 ? 1 : 0)); c.moveTo(sx[j], sy[j]); c.lineTo(sx[j] + l, sy[j] - l * 0.13); }
    c.stroke(); c.restore();
    for (const pl of polys) {
      let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
      for (const q of pl.p) { x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[0]); y0 = Math.min(y0, q[1]); y1 = Math.max(y1, q[1]); }
      c.save(); if (pl.klip) klipLamppu(c, pl.e); polku2(c, pl.p); c.clip();
      c.strokeStyle = pl.vari; c.lineCap = 'round'; c.lineWidth = lw; c.beginPath();
      for (let j = 0; j < sx.length; j++) {
        const x = sx[j], y = sy[j]; if (x < x0 - 30 || x > x1 + 30 || y < y0 - 30 || y > y1 + 30) continue;
        const l = (9 + 14 * V.rv[si[j]]) * Math.sqrt(sk[j]) * (0.9 + 0.3 * (rv > 0 ? 1 : 0));
        c.moveTo(x, y); c.lineTo(x + l, y - l * 0.13);
      }
      c.stroke(); c.restore();
    }
  };

  // ---- taivas, pilvikatto (basso liukuu) ----
  const pl = V.pilvi.paikka(t);
  K.taso(100, (c) => {
    { const hy = K.horisontti, g = c.createLinearGradient(0, hy - 760, 0, hy + 4); g.addColorStop(0, '#20242A'); g.addColorStop(0.45, '#363C44'); g.addColorStop(0.78, '#5A6168'); g.addColorStop(0.93, '#8A8D88'); g.addColorStop(1, '#9A9B93'); c.fillStyle = g; c.fillRect(-4000, hy - 3000, 12000, 3006); }
    for (const [x, y, l, k, s] of [[300, 250, 900, 50, 2], [1300, 300, 1100, 60, 5], [800, 410, 800, 34, 8], [1700, 470, 600, 26, 11]]) K.pilvi(c, { x: x - 90 * pl * (1 + 0.1 * s), y, l, k, siemen: s, vari: P.pilvi, varjo: P.pilviV });
  });
  // ---- suo ja allikot ----
  K.maailma(50, (c) => {
    for (const [D, vari] of [[60, P.suo[0]], [4, P.suo[1]], [2, P.suo[2]], [1.3, P.suo[3]], [0.75, P.suo[4]]]) { const y = D > 50 ? K.p3(0, 0, 1e4)[1] : K.p3(0, 0, D)[1]; c.fillStyle = vari; c.fillRect(-3000, y, 9000, 5000); }
    for (let i = 0; i < 30; i++) {
      const D = 1.25 + 8 * hash(i * 3.3) ** 1.6, X = -2600 + 5200 * hash(i * 7.7), R = 200 + 500 * hash(i * 1.3);
      if (!K.nakyy(D)) continue;
      const [x, y, k] = K.p3(X, 0, D); c.fillStyle = P.vesi; c.beginPath(); c.ellipse(x, y, R * k, Math.max(0.5, R * k * (VR - HOR) / (F * D) * 6), 0, 0, 2 * Math.PI); c.fill();
      c.fillStyle = P.kiilto; c.fillRect(x - R * k * 0.4 + 10 * Math.sin(vaihe * 0.6 + i) * k, y - 0.6, R * k * 0.5, 1.2);
    }
  });
  K.taso(14, (c) => (c.beginPath(), c.rect(-9e3, -9e3, 3e4, 9e3 + yS(14) + 2), c.clip(), K.metsanreuna(c, { x0: -2000, x1: 4000, y: yS(14) + 2, h: 34, siemen: 6, vari: P.metsa, valoVari: P.metsaValo, valo: 1.5, tiheys: 1.5 })));
  K.taso(5, (c) => { for (const [x, hh, s] of [[1300, 70, 3], [1640, 64, 5], [70, 92, 7]]) K.manty(c, { x, y: yS(5) + 2, h: hh, siemen: s, tuuli: tuuliK(1) * 0.4, vari: P.metsa, valoVari: P.metsaValo }); });
  // räntä taustalla (katoksen takana; näkyy keilassa)
  K.maailma(1.46, ransta(1.2, 1.9, 1.2, 0.2));

  // ---- tie: kaista (vasen) + kaarre + kaukainen suora oikealle takaa ----
  K.maailma(1.5, (c) => {
    const reitti = [];
    const sMin = -9000, sMax = alku ? 7000 : V.s0 + BUSSI.v * (V.tBus - V.tR) + 800;
    const ss = [sMin, -3000, -1200, 0];
    if (alku) for (let s = 1200; s < sMax; s += 1200) ss.push(s);
    else {
      for (let i = 1; i <= 24; i++) ss.push(i * V.reittiArc / 24);
      for (let s = V.reittiArc + 800; s < sMax; s += 800) ss.push(s);
    }
    ss.push(sMax);
    for (const s of ss) {
      const a = pat(s - 5), b = pat(s + 5);   // a on edempänä (kohti kaistaa), b taaempana
      let dx = a[0] - b[0], dz = a[1] - b[1]; const l = Math.hypot(dx, dz); dx /= l; dz /= l;   // kulkusuunta
      reitti.push({ q: pat(s), n: [-dz, dx] });
    }
    const reuna = (off) => reitti.map((r) => { const p = K.p3(r.q[0] + r.n[0] * off, 0, (r.q[1] + r.n[1] * off) / F); return [p[0], p[1]]; });
    const kaista = (o0, o1, vari) => taytto(c, reuna(o0).concat(reuna(o1).reverse()), vari);
    kaista(TIE.piennar, TIE.kauko, P.piennar);
    kaista(TIE.lahi, TIE.kauko, P.asfaltti);
    kaista(TIE.lahi + 18, TIE.lahi, P.piennar);
    kaista(TIE.lahi + 1000, TIE.lahi + 18, '#4B4C47');      // tien kameran puoleinen pientare (märkä sora)
    // keskiviivan katkot reitin suuntaan
    for (let s = -8400; s < sMax; s += 320) {
      const pts = [];
      for (const [ds, off] of [[0, TIE.keski - 6], [170, TIE.keski - 6], [170, TIE.keski + 6], [0, TIE.keski + 6]]) {
        const q = pat(s + ds), a = pat(s + ds - 5), b = pat(s + ds + 5); let dx = a[0] - b[0], dz = a[1] - b[1]; const l = Math.hypot(dx, dz); dx /= l; dz /= l;
        const p = K.p3(q[0] + -dz * off, 0, (q[1] + dx * off) / F); pts.push([p[0], p[1]]);
      }
      if (pts.every((q) => q[0] < -200 || q[0] > 2200)) continue;
      taytto(c, pts, P.viiva);
    }
    // lampun valolammikko tiellä
    const [lx, ly, lk] = K.p3(LAMPPU.X - LAMPPU.varsi, 0, 1.0);
    { const [qx, qy, qk] = K.p3(LAMPPU.X - LAMPPU.varsi + 60, 0, LAMPPU.D);   // valolammikko kosteassa maassa + pystysuora heijastus
      c.fillStyle = `rgba(236,196,130,${0.2 * lampKirk})`; c.beginPath(); c.ellipse(qx, qy + 6 * qk, 330 * qk, 24 * qk, 0, 0, 2 * Math.PI); c.fill();
      { const [rx0, ry0, rk] = K.p3(LX, 0, LAMPPU.D);   // märkä lätäkkö lampun alla; pystyheijastus vain sen sisällä
        c.save(); c.beginPath(); c.ellipse(rx0, ry0 + 26 * rk, 150 * rk, 30 * rk, 0, 0, 2 * Math.PI); c.fillStyle = `rgba(150,158,166,${0.3 * lampKirk})`; c.fill(); c.clip();
        c.translate(rx0, ry0 + 26 * rk); c.scale(0.1, 1); const gr = c.createRadialGradient(0, 0, 0, 0, 0, 60 * rk); gr.addColorStop(0, `rgba(255,228,170,${0.6 * lampKirk})`); gr.addColorStop(1, 'rgba(250,214,150,0)');
        c.fillStyle = gr; c.fillRect(-1500 * rk, -60 * rk, 3000 * rk, 120 * rk); c.restore(); }
      for (let i = 0; i < 16; i++) {   // märän jalkakäytävän lätäköt: peilaavat taivasta ja lampun
        const D = 0.82 + 0.34 * hash(i * 4.1 + 2), X = -1700 + 3600 * hash(i * 9.3 + 1), R = 40 + 110 * hash(i * 2.7 + 5);
        const [x, y, k] = K.p3(X, 0, D); if (x < -400 || x > 2300) continue;
        const near = Math.exp(-(((x - qx) / (360 * qk)) ** 2));
        c.fillStyle = `rgba(${Math.round(112 + 120 * near)},${Math.round(122 + 80 * near)},${Math.round(130 + 10 * near)},${0.14 + 0.2 * near})`;
        c.beginPath(); c.ellipse(x, y + 3 * k, R * k, Math.max(2, R * k * 0.09), 0, 0, 2 * Math.PI); c.fill();
      }
      { const ky = K.p3(0, 0, (BUSSI.Zc - TIE.kauko) / F)[1]; c.fillStyle = '#6B6B62'; c.fillRect(-400, ky - 1, 3000, 2);   // tien takareunan reunakivi (tien ja katoksen välissä)
        const [sx0, sy0] = K.p3(KATOS.x0 - 20, 0, KATOS.etu), [sx1, , sk1] = K.p3(KATOS.x1 + 20, 0, KATOS.etu), [, sy1] = K.p3(0, 0, KATOS.taka);
        c.fillStyle = '#55564F'; c.fillRect(sx0, sy1, sx1 - sx0, sy0 - sy1 + 2 * sk1); }   // katoksen betonilaatta
    }
  });

  // ---- katos: umpinainen takaseinä (metsään päin) ja katon alapinta; päädyt avoimet, avoin etupuoli tielle ----
  K.maailma(KATOS.taka, (c) => {
    const p = (X, Y, D) => K.p3(X, Y, D);
    quad(c, [p(KATOS.x0, 0, KATOS.taka), p(KATOS.x1, 0, KATOS.taka), p(KATOS.x1, KATOS.kork, KATOS.taka), p(KATOS.x0, KATOS.kork, KATOS.taka)], '#4B5158');          // umpinainen takaseinä
    quad(c, [p(KATOS.x0 + 14, 120, KATOS.taka), p(KATOS.x1 - 14, 120, KATOS.taka), p(KATOS.x1 - 14, KATOS.kork - 30, KATOS.taka), p(KATOS.x0 + 14, KATOS.kork - 30, KATOS.taka)], '#59616A');   // himmeä ikkunaruutu
    quad(c, [p(KATOS.x0, 0, KATOS.taka), p(KATOS.x1, 0, KATOS.taka), p(KATOS.x1, 38, KATOS.taka), p(KATOS.x0, 38, KATOS.taka)], 'rgba(30,34,38,0.55)');
    quad(c, [p(KATOS.x1 - 110, 150, KATOS.taka), p(KATOS.x1 - 40, 150, KATOS.taka), p(KATOS.x1 - 40, 240, KATOS.taka), p(KATOS.x1 - 110, 240, KATOS.taka)], '#3C4249');   // aikataulukaappi, katon varjossa
    quad(c, [p(KATOS.x0 - 20, KATOS.kork, KATOS.etu), p(KATOS.x1 + 20, KATOS.kork, KATOS.etu), p(KATOS.x1 + 20, KATOS.kork, KATOS.taka), p(KATOS.x0 - 20, KATOS.kork, KATOS.taka)], P.katosV);   // katon alapinta
  });

  // ---- penkki (rigin istuinkorkeudella, selkänoja) ja katoksen oma heikko valo ----
  const Df = 1.12, Db = 1.19, P3 = (X, Y, D) => K.p3(X, Y, D), pt = (v) => [v[0], v[1]];
  K.maailma(PENKKI.D, (c) => {   // penkki: istuinlaudan yläpinta ja selkänoja ennen häntä (hän istuu laudalla D 1.15, lauta D 1.12..1.19, päättyy hänen polviensa kohdalle)
    const y = PENKKI.y;
    { // penkin varjo maahan lampun suunnasta: istuinlauta (kaistale) ja jalat; alkaa jalkojen tyvestä, haalenee pehmeästi (sade, märkä maa)
      const dl = PENKKI.x0 - LX, reach = clamp(dl * y / (LY - y), -400, 400), a0 = P3(PENKKI.x0, 0, Db), a1 = P3(PENKKI.x1, 0, Db), b0 = P3(PENKKI.x0 + reach, 0, Df), b1 = P3(PENKKI.x1 + reach, 0, Df);
      c.save(); c.globalAlpha = 0.2 * lampKirk; c.fillStyle = 'rgb(16,20,24)'; c.beginPath(); c.moveTo(a0[0], a0[1]); c.lineTo(a1[0], a1[1]); c.lineTo(b1[0], b1[1] + 3); c.lineTo(b0[0], b0[1] + 3); c.closePath(); c.fill(); c.restore();
      for (const X of [PENKKI.x0 + 15, PENKKI.x1 - 15]) varjoSliver(c, X, y, 9, Df, 0.3);
    }
    quad(c, [P3(PENKKI.x0, y, Df), P3(PENKKI.x1, y, Df), P3(PENKKI.x1, y, Db), P3(PENKKI.x0, y, Db)].map(pt), '#565C63');            // istuinlaudan yläpinta
    for (const X of [PENKKI.x1 - 15]) { const a = P3(X - 5, y - 9, Db - 0.01), b = P3(X + 5, 0, Db - 0.01); c.fillStyle = P.runko; c.fillRect(a[0], a[1], b[0] - a[0], b[1] - a[1]); }
    const q = (a2, b2, c2, d2, vari) => { const p = (X, Y) => P3(X, Y, Db); quad(c, [p(a2, b2), p(c2, b2), p(c2, d2), p(a2, d2)].map(pt), vari); };
    q(PENKKI.x1 - 50, 135, PENKKI.x1 - 40, y, '#4A4F55'); q(PENKKI.x1 - 150, 135, PENKKI.x1 - 40, 120, '#4A4F55');   // selkänoja hänen selkänsä takana (oikealla, hän katsoo vasemmalle)
  });
  K.maailma(Df, (c) => {   // istuinlaudan etureuna ja etujalat piirtyvät hänen jälkeensä: hän istuu laudalla, ei sen edessä
    const y = PENKKI.y;
    quad(c, [P3(PENKKI.x0, y, Df), P3(PENKKI.x1, y, Df), P3(PENKKI.x1, y - 9, Df), P3(PENKKI.x0, y - 9, Df)].map(pt), '#3F454B');
    for (const X of [PENKKI.x0 + 15, PENKKI.x1 - 15]) { const a = P3(X - 5, y - 9, Df + 0.01), b = P3(X + 5, 0, Df + 0.01); c.fillStyle = P.runko; c.fillRect(a[0], a[1], b[0] - a[0], b[1] - a[1]); }
  });
  K.maailma(1.125, ransta(1.1, 1.2, 1.5, 0.28));

  if (pen) K.maailma(ISTUIN.D, (c) => {   // penkin kuulat (ne, jotka eivät ole käsissä); paikat talteen kuulien vaihtoa varten
    const m = c.getTransform(), tl = penkkiTila(V, t, pen), sk = K.ctx.canvas.width / 1920;
    for (let id = 0; id < 3; id++) {
      const [x, y, k] = K.p3(PEN_SLOT[id], PEN_Y, ISTUIN.D), X = m.a * x + m.c * y + m.e, Y = m.b * x + m.d * y + m.f, rp = 16 * k * Math.hypot(m.a, m.b);
      K.slot[id] = [X, Y, rp];
      if (id === tl.kasi || (tl.vaihto && (id === tl.vaihto[0] || id === tl.vaihto[1]))) continue;
      c.save(); c.setTransform(1, 0, 0, 1, 0, 0); kuula(c, S, t, X, Y, rp, sk, { ...penkkiSpec(V, t, pen, id), asettunut: 1.6, nimi: 'penkki' + id }); c.restore();
    }
  });
  // ---- Kullervo ----
  K.taso(h.D, (c) => {
    const [x, y] = K.tasolle(K.p3(h.X, 0, h.D), h.D);
    { const m = c.getTransform(), hh = HK / h.D, kul = [[x - 0.75 * hh, y - 1.1 * hh], [x + 0.75 * hh, y - 1.1 * hh], [x - 0.75 * hh, y + 0.05 * hh], [x + 0.75 * hh, y + 0.05 * hh]].map(([px, py]) => [m.a * px + m.c * py + m.e, m.b * px + m.d * py + m.f]);
      K.bo = [Math.max(0, Math.floor(Math.min(...kul.map((q) => q[0])))), Math.max(0, Math.floor(Math.min(...kul.map((q) => q[1]))))]; }   // rigin puskurin origo pääkankaalla (kortti.js piirraHahmo): puskurin px + bo = pääkankaan px
    const as00 = uusi ? { kortti: 0 } : asento(S, V, t, h), as0kortti = as00.kortti;
    let as = alku ? { ...alkuAsento(S, V, t, h, K), talvi: 0.6, istuinLaji: 'ei' } : pen ? { ...penkkiAsento(S, V, t, h, K, pen), talvi: 0.6, istuinLaji: 'ei' } : { ...as00, korttiKuva, talvi: 0.6, istuinLaji: 'ei' };
    if (!uusi && h.kav > 0.001) {   // kävely sisään: lähikäsi pitää takin povitaskun kohdalla (kortti taskussa, räntä), rigin korttiTaskuun-asennon taskukohta (vaihe 0.56 = käsi taskulla, ei korttia); ulos kävellessä rento kävelykäsi
      const kv = kavely(h.sykli), kvT = TOIMINNOT.korttiTaskuun(kv, 0.56, { kulma: 0 });
      as = { ...sekoitaAsento(as, sekoitaAsento(kv, kvT, t < V.tLahto - 1 ? 1 : 0), h.kav), korttiKuva, talvi: 0.6, kortti: 0, istuinLaji: 'ei' };
    }
    if (!uusi && h.kav > 0.001) { as.s1 = (as.s1 || 0) + 7 * h.kav; as.s2 = (as.s2 || 0) + 9 * h.kav; as.kaula = (as.kaula || 0) + 8 * h.kav; as.paa = (as.paa || 0) + 16 * h.kav; }   // kävely: vartalo etukenoon räntää vasten, pää painuksissa
    as.kortti = !uusi && as0kortti && h.kav < 0.5 && h.sisaan < 0.5 ? 1 : 0;
    const jaa = clamp(h.leuka, 0, 1);
    const il0 = typeof as.ilme === 'object' ? as.ilme : (ILMEET[as.ilme] || ILMEET.lepo);
    const katso = clamp(h.nost * 1.4, 0, 1), eteen = h.kav > 0.5 ? 1 : 0;       // katse bussiin (käsi ylös) ja eteen kävellessä
    as.ilme = { ...il0, luomiAukko: lerp(il0.luomiAukko ?? 0.5, 0.78, Math.max(katso, eteen * 0.7)), katseY: lerp(il0.katseY ?? 0, 0, Math.max(katso, eteen)), kulmaKurtistus: lerp(0.3, 0.6, jaa), poskiJannitys: lerp(0.4, 0.85, jaa), leuanTyonto: lerp(0.35, 0.95, jaa), suuKaari: lerp(-0.3, -0.5, jaa) };
    const w = (d) => clamp(-(0.25 + 0.55 * V.tuuliH(t - d)) - 0.8 * gust, -1, 1);
    // varjo poispäin lampusta ja auton valoista: lamppu oikealla ylhäällä (X=-40), auto oikealta
    // pistevalo: varjo/korkeus = etäisyys lampun alta / (lampun korkeus - kohdan korkeus); hahmon korkeus HK -> suhde dl / (LY - HK)
    const dl = h.X - LX;
    const heittoX = clamp(dl / (LY - HK * 0.8), -1.3, 1.3) * (1 - gustBus0 * 0.8) - 0.5 * gustBus0 * bAlfa;
    const valossa = smooth(ROOSTE - 20, ROOSTE + 50, h.X);   // katon alla lampun valo ei yllä: vain pehmeä kosketusvarjo
    K.valo.heitto = [heittoX, 0.16];   // lamppu on hahmon takana (D 1.12): varjo lankeaa sivulle ja hieman kameraa kohti
    { // hahmon valo X:n funktiona: keilassa lämmin + reunavalo lampun puolelle; ulkona tumma viileä yö; katon alla tumma mutta kasvot luettavat
      const kei = (1 - smooth(200, 650, Math.abs(h.X - (LX - 20)))) * valossa, katto = (1 - valossa) * smooth(KATOS.x0 - 60, KATOS.x0 + 20, h.X);
      const mix = (a, b, u) => { const pa = [1, 3, 5].map((i) => parseInt(a.slice(i, i + 2), 16)), pb = [1, 3, 5].map((i) => parseInt(b.slice(i, i + 2), 16)); return '#' + pa.map((v, i) => Math.round(lerp(v, pb[i], u)).toString(16).padStart(2, '0')).join(''); };
      const sPuoli = dl > 0 ? 1 : -1;   // valo tulee lampun puolelta: poispäin heittovarjosta
      K.valo.kohti = [-sPuoli * 0.7, -0.72];
      K.valo.vari = mix(mix('#3A4757', '#58606B', katto), '#FFD79A', kei);
      K.valo.varjo = mix('#0D1319', '#2B3036', kei);
      K.valo.savy = lerp(lerp(0.5, 0.3, katto), 0.2, kei);
      K.valo.reuna = lerp(lerp(0.12, 0.2, katto), 0.6, kei);
    }
    // pää johtaa katseen: valoihin (oikealle, olan yli) matala_askel_018 -> nousu, seuraa autoa aksentti_A_033 ympäri; vartalo ei käänny (suunta aina h.suunta)
    { const kB = as.kaanto ?? 0.62, valoihin = smooth(V.tM, V.tMs + 0.5, t), seuraa = smooth(V.tBus - 1.3, V.tBus + 0.9, t);
      if (!uusi) as.kaanto = lerp(lerp(kB, -0.3, valoihin), kB, seuraa); }
    K.hahmo(c, { x, y, korkeus: HK / h.D, suunta: h.suunta, asento: as, tuuli: w(0), tuuliHelma: w(0.55), tuuliTukka: w(0.2), varjoAlfa: lerp(0.4, 0.5, valossa), varjoPituus: lerp(0.55, 1, valossa) });   // katon alla: märän tien ja katon heijastama pehmeä valo, lampun suunta; varjo alkaa jaloista
  });

  // ---- räntä katoksen edessä (keskitaso), auton valon pyyhkäisy hänen ja katoksen ylitse ----
  K.maailma(1.05, ransta(1.0, 1.1, 1.7, 0.32));
  K.maailma(1.09, (c) => {
    if (!bussiPaikalla) return;
    return;   // kova suorakulmainen valokaista poistettu: auton valon pyyhkäisy hoituu ajovalojen hehkulla ja keilalla
    const e = gustBus0 * bAlfa;
    const xc = (nose[0] - 500);                              // valopilkku keulan edellä
    const a = clamp(xc - 650, KATOS.x0 - 60, KATOS.x1 + 60), b = clamp(xc + 650, KATOS.x0 - 60, KATOS.x1 + 60);
    if (b - a < 8) return;
    const p = (X, Y) => K.p3(X, Y, 1.1);
    quad(c, [p(a, 0), p(b, 0), p(b, KATOS.kork + 20), p(a, KATOS.kork + 20)], `rgba(232,240,244,${0.16 * e})`);
    const a2 = clamp(xc - 300, KATOS.x0 - 60, KATOS.x1 + 60), b2 = clamp(xc + 300, KATOS.x0 - 60, KATOS.x1 + 60);
    if (b2 - a2 > 8) quad(c, [p(a2, 0), p(b2, 0), p(b2, KATOS.kork), p(a2, KATOS.kork)], `rgba(232,240,244,${0.2 * e})`);
  });

  // ---- katoksen etureuna ----
  K.maailma(KATOS.etu, (c) => {
    const p = (X, Y, D) => K.p3(X, Y, D);
    // tolppien varjot lampun paikasta laskien: oikea katostolppa (katon varjoon asti), katulampun runko (pitkä, haalea)
    c.save(); c.globalAlpha = lampKirk;
    { const w = 14; const a = K.p3(KATOS.x1, 0, KATOS.etu), reach = clamp((KATOS.x1 - LX) * KATOS.kork / (LY - KATOS.kork), -1200, 1200), b = K.p3(KATOS.x1 + reach, 0, KATOS.etu);
      const gr = c.createLinearGradient(a[0], 0, b[0], 0); gr.addColorStop(0, 'rgba(18,22,26,0.5)'); gr.addColorStop(1, 'rgba(18,22,26,0)'); c.fillStyle = gr; c.fillRect(Math.min(a[0], b[0]), a[1] - 1, Math.abs(b[0] - a[0]), 3 * a[2] + 1); }
    varjoSliver(c, LAMPPU.X, LAMPPU.kork * 0.9, 9, LAMPPU.D, 0.4);
    varjoSliver(c, KATOS.x0, KATOS.kork, 14, KATOS.etu, 0.32); varjoSliver(c, KATOS.x1 + 240, 330, 5, KATOS.etu, 0.3);   // katoksen vasen tolppa ja pysäkkikyltin tolppa: varjo lampusta poispäin, tyvestä alkaen
    c.restore();
    quad(c, [p(KATOS.x0 - 20, KATOS.kork, KATOS.etu - 0.01), p(KATOS.x1 + 20, KATOS.kork, KATOS.etu - 0.01), p(KATOS.x1 + 20, KATOS.kork + 30, KATOS.etu - 0.01), p(KATOS.x0 - 20, KATOS.kork + 30, KATOS.etu - 0.01)], P.runko);
    for (const X of [KATOS.x0, KATOS.x1]) quad(c, [p(X - 7, 0, KATOS.etu), p(X + 7, 0, KATOS.etu), p(X + 7, KATOS.kork, KATOS.etu), p(X - 7, KATOS.kork, KATOS.etu)], P.runko);
    const SX = KATOS.x1 + 240, a = p(SX, 0, KATOS.etu - 0.02), b = p(SX, 330, KATOS.etu - 0.02);   // pysäkkikyltti katoksen oikealla puolella (hän ei kävele sen kautta)
    c.fillStyle = P.runko; c.fillRect(a[0] - 2.5 * a[2], b[1], 5 * a[2], a[1] - b[1]);
    c.fillStyle = P.kyltti; c.fillRect(b[0] - 34 * b[2], b[1] - 2, 68 * b[2], 52 * b[2]);
    c.fillStyle = '#7F868C'; c.fillRect(b[0] - 22 * b[2], b[1] + 14 * b[2], 44 * b[2], 18 * b[2]); c.fillStyle = P.kyltti; c.fillRect(b[0] - 18 * b[2], b[1] + 17 * b[2], 30 * b[2], 7 * b[2]);
  });
  // ---- katulamppu ja sen valokeila ----
  K.maailma(LAMPPU.D, (c) => {
    const a = K.p3(LAMPPU.X, 0, LAMPPU.D), b = K.p3(LAMPPU.X, LAMPPU.kork, LAMPPU.D), v = K.p3(LAMPPU.X - LAMPPU.varsi, LAMPPU.kork + 10, LAMPPU.D);
    c.save(); c.globalAlpha = lampKirk;
    c.save(); klipLamppu(c); { const gr = c.createLinearGradient(0, vL[1], 0, g0[1]); gr.addColorStop(0, 'rgba(240,200,134,0.10)'); gr.addColorStop(1, 'rgba(240,200,134,0.03)'); for (const f of [1, 0.8, 0.6, 0.4, 0.22]) quad(c, keilaF(f), gr); } c.restore();
    quad(c, [[rtL[0], rtL[1] - 3], [rtR[0], rtR[1] - 3], [rtR[0], rtR[1]], [rtL[0], rtL[1]]], 'rgba(244,208,150,0.5)');
    c.restore();
    c.strokeStyle = P.runko; c.lineCap = 'butt';
    c.lineWidth = 9 * a[2]; c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]); c.stroke();
    c.lineWidth = 5 * a[2]; c.beginPath(); c.moveTo(b[0], b[1]); c.quadraticCurveTo(b[0], v[1] - 30 * v[2], v[0], v[1]); c.stroke();
    c.fillStyle = P.runko; c.beginPath(); c.ellipse(v[0], v[1], 30 * v[2], 9 * v[2], 0, 0, 2 * Math.PI); c.fill();
    c.fillStyle = P.lamppu; c.beginPath(); c.ellipse(v[0], v[1] + 6 * v[2], 22 * v[2], 5 * v[2], 0, 0, 2 * Math.PI); c.fill();
  });

  // ---- linja-auto ----
  K.maailma(0.99, (c) => {   // auto ajaa tiellä, joka on kameran ja katoksen välissä: piirretään katoksen, penkin ja hänen päälle
    if (!bussiPaikalla) return;
    const hw = BUSSI.hw, L = BUSSI.L, Hh = BUSSI.H;
    c.save();
    c.globalAlpha *= bAlfa;   // P77: auto nousee rännästä esiin ritardando_005:ssä 0,7 s (ei ponnahda)
    // ajovalojen keila (ilmatilavuus ja maa)
    c.save(); c.globalAlpha = bKeila; if (keilaIlma) { taytto(c, keilaIlma, P.keilaIlma); taytto(c, keilaMaa, P.keilaMaa); } c.restore();
    const camv = [camX - nose[0], -nose[1]];
    const visVal = (sg) => nn[0] * sg * ((camX - (tail[0] + tx * L / 2 + nn[0] * hw * sg))) + nn[1] * sg * (-(tail[1] + tz * L / 2 + nn[1] * hw * sg));
    const lahiPuoli = visVal(1) >= visVal(-1) ? 1 : -1, visSide = (sg) => sg === lahiPuoli && visVal(sg) > 0;   // vain kameraa lähempi kylki (ei kahta päällekkäistä kylkeä / rengaskaksoiskuvaa)
    const visFront = tx * (camX - nose[0]) + tz * (-nose[1]) > 0;
    const Q = (u0, u1, y0, y1, v) => [Wp(u0, v, y0), Wp(u1, v, y0), Wp(u1, v, y1), Wp(u0, v, y1)].map((q) => [q[0], q[1]]);
    const QF = (v0, v1, y0, y1) => [Wp(L, v0, y0), Wp(L, v1, y0), Wp(L, v1, y1), Wp(L, v0, y1)].map((q) => [q[0], q[1]]);
    const kuori = [];
    for (const sg of [1, -1]) {
      if (!visSide(sg)) continue;
      const v = hw * sg, shade = sg > 0 ? P.bussi : P.bussiV;
      kuori.push(Q(0, L, 28, Hh, v));
      taytto(c, Q(0, L, 28, 205, v), shade);                                   // runko vain ikkunoiden alla ja yllä: ikkunarivi (205..350) jää läpinäkyväksi
      taytto(c, Q(0, L, 350, Hh, v), shade);
      taytto(c, Q(0, L, 28, 118, v), P.bussiAla);
      taytto(c, Q(0, L, 150, 188, v), P.raita);
      taytto(c, Q(0, L, 130, 150, v), P.raitaSin);
      taytto(c, Q(0, L, Hh - 20, Hh, v), P.bussiAla);
      // ikkunarivi (tummat lasit, himmeä lämmin sisävalo) ja pilarit
      taytto(c, Q(L * 0.05, L * 0.975, 205, 350, v), 'rgba(37,44,49,0.26)');                       // läpinäkyvä lasi: hänet näkee ikkunoiden läpi
      c.save(); c.globalAlpha = 0.09 * bAlfa; taytto(c, Q(L * 0.05, L * 0.975, 205, 350, v), P.ikkunaSisa); c.restore();
      for (let i = 0; i <= 9; i++) { const u = L * 0.05 + (L * 0.925) * i / 9; taytto(c, Q(u - 7, u + 7, 205, 350, v), shade); }
      taytto(c, Q(L * 0.05, L * 0.975, 340, 352, v), shade);
      // kuljettajan lasi (oviakseli ei tällä sivulla: ovet ovat pysäkin puolella)
      // pyörät: kaarivarjo + rengas
      for (const u0 of [L * 0.17, L * 0.78]) {
        const circ = (r, n = 24, ph0 = 0) => { const o = []; for (let k = 0; k < n; k++) { const ph = ph0 + (k / n) * 2 * Math.PI; const q = Wp(u0 + r * Math.cos(ph), v, 56 + r * Math.sin(ph)); o.push([q[0], q[1]]); } return o; };
        taytto(c, circ(74), '#1E2328'); taytto(c, circ(54), P.pyora); taytto(c, circ(32), '#8A949B'); taytto(c, circ(24), '#4A535A');
        const rot = -sg * BUSSI.v * (t - V.tBus) / 54;   // pyörii ajetun matkan mukaan (BUSSI.v)
        for (let k = 0; k < 5; k++) { const ph = rot + k * 2 * Math.PI / 5, q1 = Wp(u0 + 6 * Math.cos(ph), v, 56 + 6 * Math.sin(ph)), q2 = Wp(u0 + 30 * Math.cos(ph + 0.12), v, 56 + 30 * Math.sin(ph + 0.12)), q3 = Wp(u0 + 30 * Math.cos(ph - 0.12), v, 56 + 30 * Math.sin(ph - 0.12));
          taytto(c, [[q1[0], q1[1]], [q2[0], q2[1]], [q3[0], q3[1]]], '#C3CBD0'); }
        taytto(c, circ(9), '#2A3036');
      }
    }
    if (visFront) {
      const pts = QF(-hw, hw, 28, Hh); kuori.push(pts);
      taytto(c, pts, P.bussiV);
      taytto(c, QF(-hw, hw, 28, 135), P.bussiAla);
      taytto(c, QF(-hw + 14, hw - 14, 160, 352), 'rgba(37,44,49,0.3)');
      c.save(); c.globalAlpha = 0.18; taytto(c, QF(-hw + 14, -hw * 0.2, 160, 352), '#C9D3D8'); c.restore();
      taytto(c, QF(-hw + 30, hw - 30, 362, 392), '#F3C96A');                          // määränpäänäyttö (lämmin keltainen)
      taytto(c, QF(-hw + 48, hw - 48, 372, 382), '#3C3318');
      taytto(c, QF(-hw + 14, hw - 14, 140, 150), P.raitaSin);
      taytto(c, QF(-hw * 0.5, hw * 0.5, 50, 112), '#2C3238');                       // säleikkö
      for (const sgn of [-1, 1]) { const q = Wp(L, sgn * (hw - 46), 86), r = 18 * q[2]; taytto(c, [[q[0] - 2 * r, q[1] - r], [q[0] + 2 * r, q[1] - r], [q[0] + 2 * r, q[1] + r], [q[0] - 2 * r, q[1] + r]], P.ajovalo); }
    }
    // lampun valo auton pinnalla (keilan sisällä)
    if (kuori.length) {
      c.save(); c.beginPath(); for (const q of kuori) { q.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]))); c.closePath(); } c.clip();
      const haze = clamp((nose[1] / F - 0.95) * 0.4, 0, 0.75);   // kaukana auto on usvan ja yön peitossa
      if (haze > 0.01) taytto(c, [[-500, -500], [2600, -500], [2600, 1600], [-500, 1600]], `rgba(40,45,52,${haze})`);
      c.restore();
    }
    // ajovalojen hehku
    if (visFront) {
      c.globalCompositeOperation = 'lighter';
      for (const sgn of [-1, 1]) {
        const q = Wp(L, sgn * (BUSSI.hw - 46), 86), r = 190 * q[2], gr = c.createRadialGradient(q[0], q[1], 0, q[0], q[1], r);
        gr.addColorStop(0, `rgba(255,246,222,${0.55 * bAlfa})`); gr.addColorStop(1, 'rgba(255,246,222,0)'); c.fillStyle = gr; c.fillRect(q[0] - r, q[1] - r, 2 * r, 2 * r);
      }
    }
    c.restore();
  });
  // ---- etualan räntä, sara ----
  K.maailma(0.93, ransta(0.84, 1.0, 2.4, 0.4));
  K.taso(0.62, (c) => { K.kaislat(c, { x0: -300, x1: 2300, y: 1150, h: 210, n: 90, siemen: 4, taipuma: tuuliK(0.4) - 0.5 * gust, vari: P.sara2 }); });
  K.taso(0.45, (c) => {
    K.kaislat(c, { x0: -200, x1: 520, y: 1220, h: 420, n: 40, siemen: 8, taipuma: tuuliK(0.3) - 0.5 * gust, vari: P.sara });
    K.kaislat(c, { x0: 1550, x1: 2300, y: 1220, h: 360, n: 34, siemen: 12, taipuma: tuuliK(0.35) - 0.5 * gust, vari: P.sara });
  });
  if (pen && pen.sweep && t >= pen.sweep[0] && t <= pen.sweep[1]) K.maailma(1.0, (c) => {   // rekan valokeila pyyhkäisee penkin yli (pehmeä kaista)
    const [s0, s1] = pen.sweep, u = smooth(s0, s1, t), env = Math.sin(Math.PI * clamp((t - s0) / (s1 - s0), 0, 1)), cx = lerp(420, -520, u);
    const a = K.p3(cx - 300, 0, 1.0), b = K.p3(cx + 300, 0, 1.0), top = K.p3(cx, KATOS.kork + 80, 1.0)[1];
    const g = c.createLinearGradient(a[0], 0, b[0], 0); g.addColorStop(0, 'rgba(236,240,244,0)'); g.addColorStop(0.5, `rgba(236,240,244,${0.22 * env})`); g.addColorStop(1, 'rgba(236,240,244,0)');
    c.fillStyle = g; c.fillRect(a[0], top, b[0] - a[0], a[1] - top);
  });
  if (uusi) K.pysyva((c) => {   // X: kuula (sama piirto) kämmenten päälle, kun se täyttää kuvan
    const po = K.po;
    if (!po || !K.pp) return;
    const a = smooth(0.15, 0.5, po.e3);
    if (a < 0.001) return;
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = a; kuula(c, S, t, K.pp[0] + K.bo[0], K.pp[1] + K.bo[1], K.pp[2], K.ctx.canvas.width / 1920, po); c.restore();
  });
}

export const kortti = teeKortti({
  id: 'k11', peili: true, otsikko: 'Linja-autopysäkki · marraskuu', paletti: P,
  valo: { kohti: [0.62, -0.78], vari: '#E9C690', varjo: '#2B3036', heitto: [-0.32, 0.08], reuna: 0.5, savy: 0.16 },
  horisontti: HOR, vesiraja: VR,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
