// k03 "Punkaharju · harjutie" – versio 5 (vedos 6, käsikirjoitus §9.3: ei taluttamista eikä pyörälle nousua; tie seuraa jousia). Kirjasto: visual/kortti.js. Malli: k02.js.
// Hän AJAA koko kohtauksen (leikkaus K02:sta): hidas poljenta (puoli kierrosta per isku) -> aksentti_A_003: kiihdytys (ensimmäinen kova polkaisu)
// -> kruisaus (yksi kierros per isku, vauhti x melodian suunta) -> kädet irti vain korkea_askel_005:n jaksossa, huuto -> jarruttaa fermaatti_002:ssa
// hitaaseen vapaarullaukseen (ROLLAUS 22 %, jatkuu kohtauksen loppuun), pysyy satulassa koko ajan (ei seisten polkemista) ja kääntää pään järvelle.
// Käyttö: visual/index.html?kohtaus=k03 (lisäys &mittaa=1 tulostaa korrelaation ja jalan ruutu-y:n melodian rinnalla konsoliin)
// VALO (13b): matala aurinko järven yllä, kaukotasolla D=30 paikassa [1250,420]; valo.kohti ja valo.heitto lasketaan joka kuvassa auringon ruutupaikasta hahmoon (piirra alku).
//
// TIE JA MAASTO: tien korkeus E(x) = H(t(x)); H(t) = 200 px * melodian kontuuri (melodia_f0, mediaani + luotettavuuspainotettu alipäästö, tau 1 s),
// koko kohtauksen täydellä amplitudilla (hidastuu vasta jarrutukseen). Kamera seuraa tietä SEURAA-osuuden verran, loput näkyy hänen nousunaan/laskuna ruudulla.
// Harjun rinteet laskevat rantaan (Z), puut ja pienet niemet ovat harjun maalla (maalla()), vesi alkaa rantaviivasta; saaret vedessä omalla syvyydellään.
//
// ANKKURITAULUKKO (CLAUDE.md 1). Viisi musiikkikerrosta (käsikirjoitus 3.4) omilla riveillään; ankkuriton liike on poistettu.
//   KERROS 1 PULSSI JA RYTMI                     | cue / kanava                                   | aikavakio
//   poljinkierros: puoli per isku alussa -> yksi per isku| S.ev.iskut; kierrokset = kuljettu matka/kehä   | tRamp ratkaistu: kokonaisia kierroksia A_003 -> tAlign
//   renkaan kehänopeus = kuljettu matka           | matka = integraali(nopeus), pyörän vaihe = matka/kehä (piirraPyora/keho) | –
//   nopeus x melodian suunta (ylämäki hitaammin)  | melodia_f0 -> kontuuri (d/dt): nousu 0.7x .. lasku 1.3x, tanh(d/0.2) | alipäästö 0.5 s; koko kohtaus
//   kiihdytys polkaisusta kruisaukseen             | aksentti_A_003 -> kierrostasaus (tRamp)         | smoothstep; hidas (0.5 kierr./isku) -> 1 kierr./isku
//   jarrutus hitaaseen rullaukseen (22 %)          | dim_aalto_006.alku -> fermaatti_002.loppu      | smoothstep; rullaus jatkuu loppuun
//   KERROS 2 MELODIA                              |
//   tien ja maaston korkeus E(x)                   | melodia_f0 + melodia_luotettavuus (kontuuri norm 0..1) | H = norm x A(x): A = HAMP koko kohtauksen, ei viivettä
//   hänen korkeutensa ruudulla                     | sama E (kamera seuraa tietä 50 %)              | –
//   rullaa (lasku): suoristuu, rento               | melodian kontuurin lasku d < -0.1..-0.28 /s    | alipäästö 0.45 s
//   katse alas -> pää nousee -> eteenpäin          | paateema_alkuaihe_2 / paateema_hyppy_2 / paateema_jatko_1 (teema-osat) | 0.9 s
//   KERROS 3 BASSO JA URKUPISTE = MAA              |
//   pöly takarenkaasta, määrä = pehmeä(matala)     | S.ev.iskut (synty) + S.kanava('matala')        | ikä 1.4 s
//   sora ropisee ensimmäisestä polkaisusta         | aksentti_A_003                                 | sora 0.7 s
//   metsä aukeaa, molemmat järvet                  | aksentti_B_016 (metsän ja etuvarvikon reuna ohittavat hänet; kortti 10) | reuna pehmeä ~1-2 s; kamera 2.0 -> 1.85 zoom 2.5 s:ssa
//   harjun etupuolen järvi: rinne tiestä rantaan (Zm) + vesi | staattinen maisema (rantaviiva D 0.99, vesi vaakasuora kuten takajärvi); paljastuu etuvarvikon (0.8) reunan ohittaessa | –
//   pilvien peilikuva MOLEMMISSA järvissä (taivas peilataan horisontin yli, 2 matalaa pilveä lisätty) | melodia_f0 -> kontuuri: aallon vaihe = 11 x norm(t), amplitudi = |d(t)| (vaihe seuraa melodian paikkaa, voima sen muutosta) | kontuuri tau 1 s
//   KERROS 4 SOITIN -> KUKA LIIKKUU                |
//   jouset: rungot, runkojen varjot, järven viivat | matka (rungot ohi) + S.pehmea('jouset_arco') (varjojen tummuus, kohtalainen) + orkesteri_aanekkyys (viivat) | 0.3 / 1.0 s
//   pasuunat/tuuba -> paino                        | EI luotettavaa kanavaa (muut_vasket, kayratorvet, puupuhaltimet mitattu ~ 0 koko 30-72 s, kuunteluopas 6.5): paino = tien nousu (melodian kontuuri) + cue aksentti_B_016 | –
//   kädet irti tangosta (korkea_askel_005:n jakso), huuto | korkea_askel_005 (irti 0.6 s, lähikäsi ensin) -> dim_aalto_006.alku (takaisin tangolle) -> tasanne_005 (huuto) | irti 0.6 s, huuto 0.25+1.0 s
//   KERROS 5 PIDETYT JA SISÄÄNTULOT                |
//   kaiku vastaa: renkaat vastarannan vedessä      | tremolo_ehdokas_001.alku..loppu, tahdin_alut   | rengas 2.6 s
//   kamera: huuto puolikuvaan                      | korkea_askel_005 .. dim_aalto_006.alku         | +120 % zoom, 1.2 s
//   pään kääntö järvelle, ilme lepoon              | fermaatti_002.alku .. loppu                    | smoothstep, jää
//   kamera nousee äärilaajaan (hahmo 27 %)         | fermaatti_002.alku -> +4.5 s                    | 1.2x zoom
//   männyt huojuvat, järvien viivat                | orkesteri_aanekkyys voimana (jouset)           | S.voima massa 2 kitka 1.5 jousi 1 / massa 1.5 kitka 1
//   tukka ja takki tuulessa                        | orkesteri_aanekkyys + ajonopeus                | S.pehmea 0.3 / 1.2
//   väri K02:n iltaruskosta päiväksi (sauma)       | orkesteri_aanekkyys integroituna t01 .. parina_ehdokas_003 (V.paiva) | palettien sekoitus ILTA -> PAIVA, smoothstep
//   tien kulma = renkaiden kosketuspisteiden väli  | E(x) (matkan funktio, ensimmäinen ohituskerta, kulma <= 0.36) | pyörän origo kosketuspisteiden välissä: molemmat renkaat tiessä
//   etualan varvikko vain alalaidassa, ei runkoja  | kamera (K.nakyma: hänen jalkansa kuvassa) + metsän reunat (aksentti_B_016) | sama kuin ennen, pehmeä reuna
//   maasto, ranta, saaret, puiden paikka           | staattinen maisema (ei omaa liikettä): liikkuu vain kameran siirtona (parallaksi D:n mukaan); korkeus = E(x) | –
// Diskreettien tekojen väli: ks. loppuraportti (pisin väli mitattu ruudusta).
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { TOIMINNOT } from '../keho.js';
import { ILMEET } from '../hahmo.js';

const HOR = 470, YT = 700;                                   // horisontti ja tien pinta syvyydellä 1 (kuvan y)
const HAHMO = { X: -170, korkeus: 240 };                      // pyörän paikka mountin hetkellä (viitetaso) ja hahmon korkeus
const H32 = HAHMO.korkeus / 7.5;                              // yksi pään mitta px:inä

const PK = 2.6 * 2 * Math.PI * 1.42 * H32;                    // matka per poljinkierros = välitys x renkaan kehä (px)
const ZOOM = { ajo: 2.0, auki: 1.85, laaja: 1.6, huuto: 2.2 };
const AUKI_KESTO = 2.5, NOUSU = 4.5, SORA = 0.7;
const HIDAS = 0.5;                                            // alun poljenta: puoli kierrosta per isku (yksi kierros joka toinen isku)
const X_A3 = 900;                                             // pyörän keskiön x aksentti_A_003:ssa (metsä alkaa 1150: sama paikka kuin ennen)
const AJO_X = 760;                                            // hänen paikkansa ruudulla ajon aikana (tilaa edessä)
const HAMP = 200, SEURAA = 0.5;                               // tien korkeuden vaihteluväli (viitetaso px) ja kuinka suuren osan siitä kamera seuraa (loput näkyy hänen nousunaan ruudulla)
const VALO_AZ = 450, VALO_PIT = 0.707, VALO_LYHENNYS = 0.36;  // auringon sivuetäisyys (px) joka vastaa 45 asteen azimuttia; varjon maapituus; pystylyhennys (heitto [-0.5, 0.18] kun azimutti 45)
const PILVET = [{ x: 500, y: 180, l: 560, k: 40, siemen: 5 }, { x: 1700, y: 140, l: 420, k: 32, siemen: 8 }, { x: 2600, y: 230, l: 500, k: 36, siemen: 12 },
  { x: 220, y: 335, l: 600, k: 24, siemen: 21 }, { x: 1750, y: 305, l: 520, k: 22, siemen: 23 }];   // taivaan pilvet (kaksi matalaa: peilikuvat osuvat takajärven kaistaan)
const PUFF = 1.4;                                            // pölyn ikä (s)
const ROLLAUS = 0.22;                                         // vapaarullauksen vauhti ajovauhdista (fermaatti_002:n jälkeen)
const sekoitaVari = (a, b, k) => {   // kaksi hex-väriä -> rgb-merkkijono
  const p = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)), A = p(a), B = p(b);
  return `rgb(${A.map((v, i) => Math.round(v + (B[i] - v) * k)).join(',')})`;
};
const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
const ilmeMix = (a, b, k) => { const A0 = typeof a === 'string' ? ILMEET[a] : a, B0 = typeof b === 'string' ? ILMEET[b] : b, o = {}; for (const key of Object.keys(A0)) o[key] = lerp(A0[key], B0[key] ?? A0[key], k); return o; };

const P = {   // paletti: kulta ja kerma, järvensininen, männyn tumma vihreä, kaarna-okra, hiekka, ruoho
  tausta: '#1E2A2E',
  taivas: ['#9EBFD0', '#EEE2BD', '#F6D48C'], aurinko: '#FFF6DA', kehat: ['#FBE4A6', '#F5CB78'],
  pilvi: '#F7E6BE', pilviV: '#C7BB9F',
  kauko: '#A6B8B6', kaukoV: '#CBD4C6', haze: '#B7C3BF', saari: '#3B5468', saariValo: '#E9C26E', manty: '#22312E', mantyValo: '#D69B52',
  jarvi: ['#CFC79D', '#94B3C4', '#5A83A0', '#3C6587'], viivaValo: 'rgba(255,240,205,0.6)', viivaTumma: 'rgba(25,45,65,0.3)',
  runko: '#4A3A2F', runkoValo: '#D49A55',
  tie: '#D8BC86', tieV: '#B09168', sora: '#8B7352', ruoho: '#6F8046', ruohoV: '#46552F', aluskasvi: '#283827',
  kansi: '#BE9466', kansiV: '#806650', kylki: '#2C3540', tolppa: '#232B33', rako: '#6E5A48',
  kaisla: '#22302C', poly: '#E6D2A6', ura: '#8A7048',
};

// Sauma K02 -> K03: paletti alkaa K02:n lopun iltaruskosta (k02.js P) ja kirkastuu päiväksi orkesterin äänekkyyden nousun mukana
// (V.paiva(t): integroitu orkesteri_aanekkyys t01 .. parina_ehdokas_003). Päivän arvot talteen; piirra kirjoittaa P:hen joka ruudulla (puhdas aikafunktio).
const hexMix = (a, b, k) => { const p = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)), A = p(a), B = p(b); return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * k).toString(16).padStart(2, '0')).join(''); };
const PAIVA = JSON.parse(JSON.stringify(P));
const ILTA_VARI = '#7A5A74';   // maan ja runkojen iltasävy (K02:n harju #5F4662 / kansi #C99070 välissä)
const ILTA = {
  taivas: ['#E7C3BE', '#F2C79E', '#F8DCA9'], aurinko: '#FFF3D4', kehat: ['#FBE6B6', '#F7D49E'], pilvi: '#F7D9B8', pilviV: '#E3AFA2',
  kauko: '#D79F92', kaukoV: '#F0BE9A', haze: '#D79F92', saari: '#5F4662', saariValo: '#E9A27A', manty: '#3C2F46', mantyValo: '#E9A27A',
  jarvi: ['#F2C495', '#E0A58B', '#B0808C', '#77607E'], kansi: '#C99070', kansiV: '#8E5E5A', kylki: '#4B3547', tolppa: '#3A2B3C', rako: '#7A5250', kaisla: '#3A3343',
};
for (const k of ['runko', 'runkoValo', 'tie', 'tieV', 'sora', 'ruoho', 'ruohoV', 'aluskasvi', 'poly', 'ura']) ILTA[k] = hexMix(PAIVA[k], ILTA_VARI, 0.5);
const asetaPaletti = (g) => {
  for (const k of Object.keys(ILTA)) P[k] = Array.isArray(ILTA[k]) ? ILTA[k].map((v, i) => hexMix(v, PAIVA[k][i], g)) : hexMix(ILTA[k], PAIVA[k], g);
};

// Melodian kontuuri: melodia_f0 (30 fps), mediaani (±0.5 s) hylkää oktaavi- ja katkovirheet, luotettavuuspainotettu kaksisuuntainen
// alipäästö (tau 1 s, ei viivettä). Palauttaa { norm(t) 0..1 (8..92 % -persentiilit), d(t) = norm:n muutosnopeus 1/s }.
function melodiaKontuuri(S, ta, tb, t1, t2) {
  const FPS = 30, win = 15, tau = 1.0, n = Math.ceil((tb - ta) * FPS) + 1, f0 = [], w = [];
  for (let i = 0; i < n; i++) { const t = ta + i / FPS; f0.push(S.kanava('melodia_f0', t)); w.push(clamp(S.kanava('melodia_luotettavuus', t), 0, 1)); }
  const med = f0.map((_, i) => {
    const v = []; for (let j = Math.max(0, i - win); j <= Math.min(n - 1, i + win); j++) if (f0[j] > 40) v.push(f0[j]);
    if (v.length < 4) return NaN; v.sort((a, b) => a - b); return v[v.length >> 1];
  });
  const wt = med.map((v, i) => (Number.isNaN(v) ? 0 : 0.25 + w[i])), a = Math.exp(-1 / (FPS * tau));
  const nF = new Float64Array(n), dF = new Float64Array(n), nB = new Float64Array(n), dB = new Float64Array(n);
  let nn = 0, dd = 0;
  for (let i = 0; i < n; i++) { nn = nn * a + (wt[i] ? wt[i] * med[i] : 0); dd = dd * a + wt[i]; nF[i] = nn; dF[i] = dd; }
  nn = 0; dd = 0;
  for (let i = n - 1; i >= 0; i--) { nn = nn * a + (wt[i] ? wt[i] * med[i] : 0); dd = dd * a + wt[i]; nB[i] = nn; dB[i] = dd; }
  const m = Array.from({ length: n }, (_, i) => (nF[i] + nB[i]) / Math.max(dF[i] + dB[i], 1e-9));
  const seg = m.slice(Math.max(0, Math.floor((t1 - ta) * FPS)), Math.min(n, Math.ceil((t2 - ta) * FPS))).sort((p, q) => p - q);
  const lo = seg[Math.floor(seg.length * 0.08)], hi = seg[Math.floor(seg.length * 0.92)];
  const norm = (t) => { const x = clamp((t - ta) * FPS, 0, n - 1.001), i = Math.floor(x); return clamp((lerp(m[i], m[i + 1], x - i) - lo) / (hi - lo), 0, 1); };
  return { norm, d: (t) => (norm(t + 0.4) - norm(t - 0.4)) / 0.8, lo, hi };
}

function valmistele(S) {
  const cu = (id) => { const c = S.cue(id); if (!c) throw new Error('k03: cue puuttuu: ' + id); return c; };
  const ta = (id) => { const c = cu(id); return c.t ?? c.alku; };
  const a3 = cu('aksentti_A_003'), b16 = cu('aksentti_B_016');
  const k5 = cu('korkea_askel_005'), f2 = cu('fermaatti_002'), par = cu('parina_ehdokas_003'), b14 = cu('aksentti_B_014');
  const dim6 = cu('dim_aalto_006'), tas5 = cu('tasanne_005'), trem = cu('tremolo_ehdokas_001');
  const osa = (laji, id) => { const e = S.teemaEsiintymat(laji).find((x) => x.id === id); if (!e) throw new Error('k03: teema puuttuu: ' + id); return e; };
  const teema = osa('paateema', 'paateema_1'), alkuaihe = osa('paateema_alkuaihe', 'paateema_alkuaihe_2');
  const hyppy = osa('paateema_hyppy', 'paateema_hyppy_2'), jatko = osa('paateema_jatko', 'paateema_jatko_1');
  const t01 = S.aikaAnkkurista('t01'), tEnd = S.aikaAnkkurista('siirtyma1') + 1;
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const eteneminen = S.voima((t) => 0.3 + A(t), { massa: 3, kitka: 1.5 });
  const F = (t) => eteneminen.paikka(t);
  const osuus = (a, b, t) => clamp((F(t) - F(a)) / Math.max(F(b) - F(a), 1e-6), 0, 1);
  const tuuliV = S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 });
  const vaihe = S.voima((t) => 0.15 + A(t), { massa: 1.5, kitka: 1 });
  const tuuliH = S.pehmea('orkesteri_aanekkyys', 0.3, 1.2);
  const matalaP = S.pehmea('matala', 0.2, 1.0);
  const jousetP = S.pehmea('jouset_arco', 0.3, 1.0);   // soitin.f32 (kohtalainen): jouset = rungot ja valojuovat

  // --- iskujen vaihe: fas(t) = iskujen lukumäärä (C1-Hermite kaikkien iskujen läpi, vauhti jatkuva) ---
  const bi = S.ev.iskut.filter((x) => x >= t01 - 3 && x <= tEnd + 3);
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

  // --- melodian kontuuri (melodia_f0 + luotettavuus): tien korkeus, vauhdin kerroin, seisten polkeminen ja rullaaminen ---
  const mk = melodiaKontuuri(S, t01 - 8, tEnd + 8, t01, tEnd - 1);
  const tasoita = (fn, tau) => {   // yksisuuntainen alipäästö 120 Hz:n taulukkona (inertia: ei nykäyksiä)
    const ta0 = t01 - 4, n = Math.ceil((tEnd + 6 - ta0) * 120), y = new Float64Array(n + 2), ka = 1 - Math.exp(-1 / (120 * tau));
    let v = fn(ta0); for (let i = 0; i <= n; i++) { v += (fn(ta0 + i / 120) - v) * ka; y[i] = v; }
    return (t) => { const x = clamp((t - ta0) * 120, 0, n - 0.001), i = Math.floor(x); return lerp(y[i], y[i + 1], x - i); };
  };
  const nousuP = tasoita((t) => smooth(0.10, 0.28, mk.d(t)), 0.45);       // melodia nousee -> tie nousee, hän polkee seisten
  const laskuP = tasoita((t) => smooth(0.10, 0.28, -mk.d(t)), 0.45);      // melodia laskee -> alamäki, hän rullaa
  const vauhtiK = tasoita((t) => 1 - 0.30 * Math.tanh(mk.d(t) / 0.2), 0.5); // nousussa hitaammin (0.7x), laskussa nopeammin (1.3x)

  // --- nopeusprofiili: hidas poljenta (HIDAS kierrosta per isku) -> kiihdytys polkaisusta (A_003) -> kruisaus (yksi kierros per isku) -> jarrutus pysähdykseen ---
  const tAlignHaku = (c) => bi.find((x) => x >= c);
  const tM = par.alku, tA3 = a3.t, tB0 = dim6.alku, tB1 = f2.loppu;
  const vProfiili = (t, tRamp) => {
    const e = smooth(tA3, tRamp, t), b = lerp(1, ROLLAUS, smooth(tB0, tB1, t));
    // melodian suunta kerroin (ylämäki hitaammin, alamäki nopeammin): alussa heti, polkaisun jälkeen kierrosten tasaus pysyy kunnes kruisaus alkaa
    const cm = lerp(lerp(vauhtiK(t), 1, smooth(tA3, tA3 + 0.6, t)), vauhtiK(t), smooth(tRamp, tRamp + 1.5, t));
    return lerp(HIDAS, 1, e) * PK * cm * rate(t) * b;
  };
  const DT = 1 / 200, t0 = t01 - 1;
  const integroi = (tRamp, tLoppu) => {
    const n = Math.ceil((tLoppu - t0) / DT), tbl = new Float64Array(n + 2);
    for (let i = 1; i <= n + 1; i++) tbl[i] = tbl[i - 1] + vProfiili(t0 + (i - 0.5) * DT, tRamp) * DT;
    return tbl;
  };
  const lue = (tbl, t) => { const x = clamp((t - t0) / DT, 0, tbl.length - 1.001), i = Math.floor(x); return lerp(tbl[i], tbl[i + 1], x - i); };
  // kokonaisia poljinkierroksia A_003:sta kruisauksen ensimmäiseen iskuun: ratkaistaan kiihdytyksen loppu (tRamp)
  let paras = { err: 9, tRamp: b14.t };
  for (let c = tA3 + 2.0; c <= tA3 + 5.2; c += 0.02) {
    const ta2 = tAlignHaku(c + 0.01); if (!ta2) break;
    const tb = integroi(c, ta2 + 0.05), n = (lue(tb, ta2) - lue(tb, tA3)) / PK, err = Math.abs(n - Math.round(n));
    if (Math.round(n) >= 2 && err < paras.err) paras = { err, tRamp: c };
  }
  const tRamp = paras.tRamp;
  const tbl = integroi(tRamp, tEnd + 0.1);
  const s = (t) => lue(tbl, t);
  const xStart = X_A3 - s(tA3);
  const X = (t) => xStart + s(t);                               // pyörän keskiön x (viitetaso)
  const vv = (t) => (s(t + 0.01) - s(t - 0.01)) / 0.02;         // nopeus px/s
  const kierros0 = -s(tA3) / PK;                                // vaihe: lähipoljin ylhäällä A_003:ssa ja joka iskussa sen jälkeen
  const kierros = (t) => kierros0 + s(t) / PK;
  // tie: korkeus H(t) = A(x) x melodian kontuuri (norm 0..1). Amplitudi A on matkan (x) funktio: kävellessä pieni (0.2 HAMP, pierun juuressa 0),
  // nousee ajoon 3000 px:n matkalla polkaisusta (A_003) ja laskee jarrutukseen mennessä; näin nousukulma pysyy loivana kun nopeus on pieni.
  // E(x) = H sillä hetkellä, kun hän on kohdassa x (x kasvaa monotonisesti, joten tie on yksiselitteinen)
  const ampX = () => HAMP;   // täysi amplitudi koko kohtauksen: matka kasvaa yhä (vapaarullaus), tie seuraa melodiaa loppuun
  // E on matkan x funktio: taulukkoon otetaan jokainen x vain ensimmäisellä ohituskerralla (seisoessa x ei toistu, joten tie ei hyppää eikä kallistu),
  // jonka jälkeen tasaväliseksi ruudukoksi, Lipschitz-rajoitin (nousukulma <= KULMA_MAX, molempiin suuntiin) ja kaksi pehmennystä (reunat pyöreiksi)
  const KULMA_MAX = 0.36, DXE = 8;
  const rawX = [], rawH = [];
  for (let t = t0; t <= tEnd + 0.2; t += 1 / 120) {
    const x = xStart + s(t);
    if (rawX.length && x <= rawX[rawX.length - 1] + 0.5) continue;
    rawX.push(x); rawH.push(ampX(x) * mk.norm(t));
  }
  const x0E = rawX[0], nE = Math.ceil((rawX[rawX.length - 1] - x0E) / DXE) + 1, hE = new Float64Array(nE);
  { let k = 0;
    for (let i = 0; i < nE; i++) { const x = x0E + i * DXE; while (k < rawX.length - 2 && rawX[k + 1] < x) k++; hE[i] = lerp(rawH[k], rawH[k + 1], clamp((x - rawX[k]) / Math.max(rawX[k + 1] - rawX[k], 1e-9), 0, 1)); }
    for (let i = 1; i < nE; i++) hE[i] = Math.min(hE[i], hE[i - 1] + KULMA_MAX * DXE);
    for (let i = nE - 2; i >= 0; i--) hE[i] = Math.min(hE[i], hE[i + 1] + KULMA_MAX * DXE);
    for (let r = 0; r < 2; r++) { const c0 = Float64Array.from(hE); for (let i = 0; i < nE; i++) { let q = 0, n = 0; for (let j = Math.max(0, i - 5); j <= Math.min(nE - 1, i + 5); j++) { q += c0[j]; n++; } hE[i] = q / n; } }
  }
  const E = (x) => { const u = clamp((x - x0E) / DXE, 0, nE - 1.001), i = Math.floor(u); return lerp(hE[i], hE[i + 1], u - i); };
  const dE = (x) => (E(x + 30) - E(x - 30)) / 60;
  const skid = () => 0;
  // pölypuuskat: yksi per isku ajon aikana + tiheämmin jarrutuksessa (0.1 s)
  const puffit = [];
  for (const x of bi) if (x >= tA3 && x < f2.alku) puffit.push(x);
  // kaiku: yksi rengas per tahti kaiku-jaksolla
  const kaiut = (S.ev.tahdin_alut || []).filter((x) => x >= trem.alku - 0.05 && x <= trem.loppu);
  if (typeof location !== 'undefined' && /mittaa/.test(location.search)) {   // mittaus: tien korkeus vs melodian kontuuri (Pearson), jaksot
    const hh = [], ms = [], dd = [];
    for (let t = t01; t <= tEnd - 1; t += 0.05) { hh.push(E(X(t))); ms.push(mk.norm(t)); dd.push(E(X(t + 0.5)) - E(X(t - 0.5))); }
    const mean = (a) => a.reduce((p, q) => p + q, 0) / a.length, r = (a, b) => { const ma = mean(a), mb = mean(b); let sxy = 0, sxx = 0, syy = 0; for (let i = 0; i < a.length; i++) { sxy += (a[i] - ma) * (b[i] - mb); sxx += (a[i] - ma) ** 2; syy += (b[i] - mb) ** 2; } return sxy / Math.sqrt(sxx * syy); };
    const dm = ms.map((_, i) => mk.d(t01 + i * 0.05));
    let maxKulma = 0; for (let x = x0E; x < x0E + (nE - 1) * DXE; x += 20) maxKulma = Math.max(maxKulma, Math.abs(dE(x)));
    const i0 = Math.round((tA3 - t01) / 0.05), i1 = Math.round((tB0 - t01) / 0.05);
    console.log(`[k03mitta] ajo-osuus (A_003..jarrutus) r = ${r(hh.slice(i0, i1), ms.slice(i0, i1)).toFixed(3)}`);
    console.log(`[k03mitta] UUSI r(tien korkeus, melodia) = ${r(hh, ms).toFixed(3)}; r(tien muutos, melodian muutos) = ${r(dd, dm).toFixed(3)}; max nousukulma = ${maxKulma.toFixed(3)}; E ${Math.min(...hh).toFixed(0)}..${Math.max(...hh).toFixed(0)} px; n=${hh.length}`);
  }
  const V = { a3, b16, k5, f2, par, b14, dim6, tas5, trem, alkuaihe, hyppy, jatko, tTeema: teema.alku, tJatko: jatko.alku,
    t01, tM, tA3, tB0, tB1, tRamp, mk, nousuP, laskuP, F, osuus, tuuliV, vaihe, tuuliH, matalaP, jousetP, fas, rate,
    paiva: (t) => smooth(0, 1, osuus(t01, tM, t)), s, X, vv, kierros, E, dE, skid, puffit, kaiut, bi };
  if (typeof location !== 'undefined' && /mittaa/.test(location.search)) {   // mittaus: hänen jalkansa y ruudulla (540 px kuvasta) vs melodian kontuuri, 0.25 s välein
    const rows = [];
    for (let t = t01; t <= tEnd - 1; t += 0.25) { const k = kamera(t, S, V), xb = V.X(t); rows.push([t.toFixed(2), mk.norm(t).toFixed(3), (540 + (YT - E(xb) - k.y) * k.zoom).toFixed(1), E(xb).toFixed(1), k.zoom.toFixed(3)].join(',')); }
    console.log('[k03ruutu-y] t,melodia,jalka_y_ruudulla,E,zoom;' + rows.join(';'));
  }
  return V;
}

function kamera(t, S, V) {
  const h = HAHMO.korkeus;
  const xp = V.X(t), yBase = YT - SEURAA * V.E(xp);   // kamera seuraa tietä vain osittain: nousu näkyy hänen korkeutenaan ruudulla
  // ajokuva: hän ruudulla AJO_X; metsän aukeaminen (B_016) -> huuto puolikuvaan -> äärilaaja (fermaatti_002)
  const ea = smooth(V.b16.t, V.b16.t + AUKI_KESTO, t), en = smooth(V.f2.alku, V.f2.alku + NOUSU, t);
  const cc = smooth(V.k5.t - 0.9, V.k5.t + 0.3, t) * (1 - smooth(V.dim6.alku - 0.1, V.dim6.alku + 0.9, t));
  const za = lz(ZOOM.ajo, ZOOM.auki, ea), zoom = lz(lz(za, ZOOM.laaja, en), lz(za, ZOOM.laaja, en) * ZOOM.huuto, cc);
  const x = xp + (960 - lerp(AJO_X, 960, en)) / zoom;
  let y = lerp(yBase - h * 0.55, yBase - h * 1.0, en);
  y = lerp(y, yBase - h * 0.74, cc);
  return { x, y, zoom, kehys: 0 };
}

// männyn runko (lähitasot): kapeneva, valon puolella okra kaistale
function runko(c, x, yb, korkeus, lev, kal) {
  c.fillStyle = P.runko; c.beginPath();
  c.moveTo(x - lev / 2, yb); c.lineTo(x - lev * 0.3 + kal, yb - korkeus); c.lineTo(x + lev * 0.3 + kal, yb - korkeus); c.lineTo(x + lev / 2, yb); c.fill();
  c.fillStyle = P.runkoValo; c.beginPath();
  c.moveTo(x + lev * 0.18, yb); c.lineTo(x + lev * 0.12 + kal, yb - korkeus); c.lineTo(x + lev * 0.3 + kal, yb - korkeus); c.lineTo(x + lev / 2, yb); c.fill();
}

// varvikko ja kivi rungon tyvessä: maa näkyy, runko ei kasva tyhjästä (Niko 7.12.: puut eivät saa kasvaa vedestä)
function tyvi(c, x, y, r, sd) {
  for (let j = 0; j < 3; j++) {
    const dx = (j - 1) * r * (0.9 + 0.5 * hash(sd * 3.7 + j * 1.9)), rr = r * (0.7 + 0.5 * hash(sd + j * 5.1));
    c.fillStyle = P.aluskasvi; c.beginPath(); c.ellipse(x + dx, y + rr * 0.1, rr * 1.5, rr * 0.55, 0, 0, 2 * Math.PI); c.fill();
    c.fillStyle = P.ruoho; c.beginPath(); c.ellipse(x + dx + rr * 0.25, y - rr * 0.16, rr * 0.95, rr * 0.3, 0, 0, 2 * Math.PI); c.fill();
  }
}

function piirra(K, t, S, V) {
  asetaPaletti(V.paiva(t));
  const vaihe = V.vaihe.paikka(t);
  const tuuliK = (viive) => clamp(0.15 + 1.0 * V.tuuliV.paikka(t - viive), -1, 1);
  const yS = (D) => HOR + (YT - HOR) / D;                        // maan/veden taso syvyydellä D (kuvan y, korkeus 0)
  const s = K.s, P0 = K.P[0];
  const nakyva = (D, m = 200) => [960 + ((0 - 960) * (D - s) + (P0 - 960)) / D - m, 960 + ((1920 - 960) * (D - s) + (P0 - 960)) / D + m];
  // metsän reunat: alku (kortin oikea puoli) ja loppu, joka ohittaa hänet täsmälleen aksentti_B_016:ssa
  const kB = kamera(V.b16.t, S, V), sB = 1 - 1 / kB.zoom;
  const reuna = (D) => 960 + ((AJO_X - 960) * (D - sB) + (kB.x - 960)) / D;
  const metsaAlku = 1150;
  const metsassa = (x, D) => x > metsaAlku && x < reuna(D);
  const aurinko = [1250, 420];
  // VALO (13b): kohti = hahmosta auringon todelliseen ruutupaikkaan (kamera huomioiden); heitto = maan tasossa auringosta poispäin
  // (suunta = auringon asema hahmoon nähden sivusuunnassa, pituus vakio, pystysuunta lyhentynyt). Jatkuva, joka kuvassa.
  {
    const xb0 = V.X(t), gy0 = YT - V.E(xb0) + V.skid(t);
    const jalat = K.nakyma(xb0, gy0, 1), rinta = K.nakyma(xb0, gy0 - HAHMO.korkeus * 0.6, 1), au = K.nakyma(aurinko[0], aurinko[1], 30);
    const kx = au[0] - rinta[0], ky = au[1] - rinta[1], kl = Math.hypot(kx, ky) || 1, az = Math.atan2(au[0] - jalat[0], VALO_AZ);
    K.valo.kohti = [kx / kl, ky / kl];
    K.valo.heitto = [-VALO_PIT * Math.sin(az), VALO_PIT * Math.cos(az) * VALO_LYHENNYS];
  }

  // --- MAASTO (maailman X = (kuvan x - 960) x D; Y = korkeus vedenpinnasta) ---
  // Harjun maa: viitetasolta (tie) taaksepäin rantaan asti. Ds(X) = maan kauimmainen syvyys kohdassa X: metsässä leveä harju, aukeella kapea
  // pientare + satunnaiset niemet. Z(X, D) = maan korkeus: tien korkeus E rinteenä alas rantaviivaan (Z = 0 vedenpinnassa). Mikään puu ei saa
  // seistä paikassa, jossa Ds < D (maalla()), ja jokaisen puun tyvi on korkeudella Z.
  const rE = [reuna(1.3), reuna(1.75), reuna(2.5)];
  const fo = (X, D, r) => { const x = 960 + X / D; return smooth(metsaAlku - 260, metsaAlku, x) * (1 - smooth(r - 360, r, x)); };
  const niemi = (X) => {
    const j = Math.round(X / 2600); if (hash(j * 7.7 + 0.3) < 0.35) return 0;
    const Xc = j * 2600 + 700 * (hash(j * 3.1) - 0.5);
    return (0.35 + 1.05 * hash(j * 5.3 + 1)) * Math.exp(-(((X - Xc) / 420) ** 2));
  };
  const Ds = (X) => 1.12 + 0.62 * fo(X, 1.3, rE[0]) + 0.62 * fo(X, 1.75, rE[1]) + 0.85 * fo(X, 2.5, rE[2]) + niemi(X);
  const Zm = (X, D) => {
    const e = V.E(X + 960);
    return D >= 1 ? e * Math.max(0, 1 - (D - 1) / Math.max(Ds(X) - 1, 0.05)) : e * clamp((D - 0.8) / 0.2, 0, 1);   // D < 1: pientareen rinne etujärveen
  };
  const maalla = (X, D) => Ds(X) > D + 0.1;
  // puun paikat syvyydellä D (tason koordinaatit): sama lista piirtoon ja varjoihin
  const puuLista = (D, vali, korkeus, sd) => {
    const [x0v, x1v] = nakyva(D, 300), out = [];
    for (let i = Math.floor(x0v / vali); i <= Math.ceil(x1v / vali); i++) {
      const x = i * vali + vali * 0.8 * (hash(i * 1.7 + sd) - 0.5), X = (x - 960) * D;
      if (hash(i * 5.3 + sd) > (metsassa(x, D) ? 1 : 0.5)) continue;
      if (!maalla(X, D)) continue;
      out.push({ i, x, X, yb: yS(D) + 2 - Zm(X, D) / D, h: korkeus * (0.75 + 0.35 * hash(i * 9.1 + sd)) });
    }
    return out;
  };

  // taivas ja aurinko
  K.taso(40, (c) => {
    K.taivas(c, { kaistat: [{ y: 0, vari: P.taivas[0] }, { y: 280, vari: P.taivas[1] }, { y: 400, vari: P.taivas[2] }] });
    for (const q of PILVET) K.pilvi(c, { ...q, vari: P.pilvi, varjo: P.pilviV });
  });
  K.taso(30, (c) => K.kiekko(c, { x: aurinko[0], y: aurinko[1], r: 46, vari: P.aurinko, kehat: [{ r: 2.0, vari: P.kehat[0] }, { r: 3.4, vari: P.kehat[1] }] }));

  // pilvien peilikuva vedessä: taivas peilataan horisontin yli (näytön tasossa), vaakakaistoittain; aallon vaihe ja amplitudi melodia_f0:n kontuurista
  const yH = K.p3(0, 0, 1e4)[1], n40 = K.nakyma(0, 0, 40), k40 = K.nakyma(1, 0, 40)[0] - n40[0];
  const peiliPilvet = (c, y0, y1, g = 1) => {   // g = pystysuuntainen venytys (etujärvi 1.55: matalalla katsojalla heijastus pitenee)
    const amp = 1.5 + 9 * smooth(0.02, 0.3, Math.abs(V.mk.d(t))), ph = 11 * V.mk.norm(t);
    for (let ys = Math.max(y0, yH); ys < y1; ys += 8) {
      const dx = amp * (0.4 + (ys - yH) / 500) * Math.sin(ys * 0.07 + ph);
      c.save(); c.beginPath(); c.rect(-400, ys, 2800, 8.5); c.clip();
      c.globalAlpha = 0.5 * (1 - 0.45 * clamp((ys - yH) / 500, 0, 1));
      c.translate(n40[0] + dx, yH * (1 + g) - g * n40[1]); c.scale(k40, -g * k40);
      for (const q of PILVET) if (Math.abs(yH + g * (yH - n40[1] - k40 * q.y) - ys) < 70 + 3 * g * q.k * k40) K.pilvi(c, { ...q, vari: P.pilvi, varjo: P.pilviV });
      c.restore();
    }
  };

  // takajärvi (maailma): kaistat, viivat, auringon kiilto
  K.maailma(16, (c) => {
    const rajat = [[60, P.jarvi[0]], [5, P.jarvi[1]], [2.2, P.jarvi[2]], [1.3, P.jarvi[3]]];
    for (const [D, vari] of rajat) { const y = D > 50 ? K.p3(0, 0, 1e4)[1] : K.p3(0, 0, D)[1]; c.fillStyle = vari; c.fillRect(-2000, y, 6000, 4000); }
    const sx = K.nakyma(aurinko[0], aurinko[1], 30)[0];
    for (let i = 0; i < 50; i++) {
      const D = 1 / (0.04 + 0.72 * ((i + 0.5) / 50) ** 1.2);
      if (!K.nakyy(D)) continue;
      const [, y, k] = K.p3(0, 0, D), d = D - s, jakso = 3200 * Math.max(1, d);
      const pak = Math.max(1, 1.8 * k);
      for (let j = 0; j < 4; j++) {
        const hs = hash(i * 7.1 + j * 3.3);
        const X0 = jakso * hash(i * 3.7 + j * 11.1) + vaihe * (25 + 30 * hs) * (j % 2 ? 1 : -0.6);
        const X = X0 + jakso * Math.round((P0 - 960 - X0) / jakso);
        const x = K.p3(X, 0, D)[0], l = (40 + 90 * hs) * k;
        c.fillStyle = j % 2 ? P.viivaTumma : P.viivaValo; c.fillRect(x - l / 2, y - pak / 2, l, pak);
      }
      const hw = (20 + 30 / D) * Math.min(k, 3) * 0.6, hs = hash(i * 13.3);
      c.fillStyle = P.aurinko; c.globalAlpha = 0.8;
      c.fillRect(sx + (hs - 0.5) * 2 * hw + Math.sin(vaihe * 0.7 + i) * hw * 0.2 - hw * 0.3, y - pak * 0.6, hw * 0.6, pak * 1.2); c.globalAlpha = 1;
    }
  });
  K.maailma(15.9, (c) => peiliPilvet(c, yH, yH + 700));
  // vastaranta (kaukainen, vaalea) ja saaret: jokainen saari on vedessä omalla syvyydellään D (rantaviiva = vedenpinnan taso y(D), vaakasuora
  // alareuna), heijastuu veteen, pienenee ja vaalenee etäisyyden mukaan; koko ja paikka maailman koordinaateissa, parallaksi = 1/(D - s)
  K.taso(14, (c) => K.vaara(c, { x0: -3000, x1: 5000, y: yS(14) + 1, h: 46, siemen: 3, vari: P.kauko, valoVari: P.kaukoV, valo: 3, alas: 2 }));
  for (const [D, sd] of [[11, 5], [8.4, 4], [6.3, 3], [4.8, 2], [3.7, 1], [2.9, 0]]) K.maailma(D, (c) => {
    const d = D - s, k = 1 / d, sp = 1700 * D, ilma = clamp((D - 2.5) / 11, 0, 0.85);
    const sx = (X) => 960 + (X - (P0 - 960)) / d, Xx = (x) => (x - 960) * d + (P0 - 960);
    const X0 = Xx(-700), X1 = Xx(2620), yb = K.p3(0, 0, D)[1];
    const vari = sekoitaVari(P.saari, P.haze, ilma), valoV = sekoitaVari(P.saariValo, P.haze, ilma), puuV = sekoitaVari(P.manty, P.haze, ilma * 0.9);
    for (let i = Math.floor(X0 / sp) - 1; i <= Math.ceil(X1 / sp); i++) {
      if (hash(i * 4.1 + sd * 9.3) > 0.5) continue;
      const Xa = i * sp + 0.4 * sp * hash(i * 2.1 + sd), W = 900 + 1300 * hash(i * 3.3 + sd), Hh = 90 + 120 * hash(i * 6.7 + sd);
      if ([0, 0.25, 0.5, 0.75, 1].some((u) => Ds(Xa + W * u) + 0.35 > D)) continue;   // vain vedessä: ei maan päällä
      const f = (X) => smooth(Xa, Xa + W * 0.3, X) * smooth(Xa + W, Xa + W * 0.65, X);
      const xa = sx(Xa), xb2 = sx(Xa + W), hp = Hh * k;
      if (xb2 < -50 || xa > 1970) continue;
      // heijastus: peilattu siluetti vedessä, haalea, vaakasuorat väreet
      c.save(); c.globalAlpha = 0.3 * (1 - 0.5 * ilma); c.fillStyle = vari; c.beginPath(); c.moveTo(xa, yb + 1);
      for (let x = xa; x <= xb2; x += 6) c.lineTo(x, yb + 1 + 0.9 * hp * f(Xx(x)));
      c.lineTo(xb2, yb + 1); c.closePath(); c.fill(); c.restore();
      c.fillStyle = 'rgba(255,246,220,0.35)';
      for (let q = 0; q < 3; q++) { const yy = yb + 1 + hp * (0.2 + 0.25 * q), ww = (xb2 - xa) * (0.5 - 0.1 * q), x0q = xa + (xb2 - xa) * (0.1 + 0.2 * hash(i * 3 + q + sd)); c.fillRect(x0q, yy, ww, Math.max(1, 6 * k)); }
      K.vaara(c, { x0: xa, x1: xb2, y: yb, h: hp, vari, valoVari: valoV, valo: 2.5, profiili: (x) => f(Xx(x)), alas: 2 });
      const n = Math.max(3, Math.round(W / 240));
      for (let j = 0; j < n; j++) {
        const X = Xa + W * (0.15 + 0.7 * (j + 0.5) / n), hy = hp * f(X);
        if (hy < hp * 0.3) continue;
        K.manty(c, { x: sx(X), y: yb - hy + Math.max(2, 16 * k), h: (380 + 330 * hash(i * 7 + j + sd)) * k, siemen: i * 10 + j + sd, tuuli: tuuliK(1) * 0.3, vari: puuV, valoVari: valoV, valo: 0.05 });
      }
    }
  });

  // maa harjun takana: kolme syvyyskaistaa (jokainen piirretään juuri ennen oman syvyytensä puita, jotta rungon tyvi on maan päällä);
  // reunat samoilla funktioilla kuin puiden paikat. Kauempi kaista on hieman vaaleampi (ilmaperspektiivi).
  const maaKaista = (Din, Dout, layer, ilma) => K.maailma(layer, (c) => {
    const dM = Math.max(Dout - s, 0.2), D0 = Din - 0.04;
    const X0 = (-200 - 960) * dM + (P0 - 960), X1 = (2120 - 960) * dM + (P0 - 960), dX = 46 * dM;
    const near = [], far = [], ranta = [];
    for (let X = Math.floor(X0 / dX) * dX; X <= X1 + dX; X += dX) {
      const dsX = Ds(X), onRanta = dsX > Din + 0.02 && dsX < Dout - 0.005, Dd = dsX <= Din + 0.02 ? D0 : clamp(dsX, Din, Dout);
      far.push(K.p3(X, Zm(X, Dd), Dd)); near.push(K.p3(X, Zm(X, D0), D0)); ranta.push(onRanta);
    }
    c.fillStyle = sekoitaVari(P.ruohoV, P.haze, ilma); c.beginPath(); c.moveTo(near[0][0], near[0][1]);
    for (const q of near) c.lineTo(q[0], q[1]);
    for (let i = far.length - 1; i >= 0; i--) c.lineTo(far[i][0], far[i][1]);
    c.closePath(); c.fill();
    // rantaviiva: vaalea reuna ja pehmeä varjo veden puolella (vain kohdissa, joissa maa päättyy veteen)
    for (let i = 0; i < far.length - 1; i++) {
      if (!ranta[i] || !ranta[i + 1]) continue;
      const k = far[i][2];
      c.strokeStyle = 'rgba(25,45,65,0.22)'; c.lineWidth = Math.max(2, 7 * k); c.beginPath(); c.moveTo(far[i][0], far[i][1] - 2 * k); c.lineTo(far[i + 1][0], far[i + 1][1] - 2 * k); c.stroke();
      c.strokeStyle = P.ruoho; c.lineWidth = Math.max(1.2, 3 * k); c.beginPath(); c.moveTo(far[i][0], far[i][1]); c.lineTo(far[i + 1][0], far[i + 1][1]); c.stroke();
    }
  });
  maaKaista(2.05, 3.4, 2.45, 0.2);
  maaKaista(1.5, 2.05, 1.75, 0.1);
  maaKaista(1.0, 1.5, 1.31, 0);

  // männiköt (kaukaa lähelle): metsässä tiheä, aukealla vain niemillä; jokaisen puun tyvi maan korkeudella Z, tyvessä varvikko
  for (const [D, vali, korkeus, sd] of [[2.4, 70, 640, 1], [1.7, 95, 760, 2], [1.28, 120, 900, 3]]) K.taso(D, (c) => {
    for (const p of puuLista(D, vali, korkeus, sd)) {
      K.manty(c, { x: p.x, y: p.yb, h: p.h, siemen: p.i + sd * 100, tuuli: tuuliK(0.8) * 0.5, vari: P.manty, valoVari: P.mantyValo, runko: P.runko, valo: 0.06 });
      tyvi(c, p.x, p.yb + 1, p.h * 0.03, p.i + sd);
    }
  });

  // tie (viitetaso): hiekka, sora, runkojen varjot; tie seuraa melodiaa (E)
  K.taso(1.0001, (c) => {
    const [x0v, x1v] = nakyva(1, 100), dx = 40, xs = Math.floor(x0v / dx) * dx, yr = (x) => YT - V.E(x);
    const kaista = (d0, d1, vari) => {
      c.fillStyle = vari; c.beginPath();
      for (let x = xs; x <= x1v + dx; x += dx) (x === xs ? c.moveTo(x, yr(x) + d0) : c.lineTo(x, yr(x) + d0));
      for (let x = Math.ceil((x1v + dx) / dx) * dx; x >= xs; x -= dx) c.lineTo(x, yr(x) + d1);
      c.closePath(); c.fill();
    };
    kaista(-14, -6, P.ruohoV); kaista(-7, 19, P.tie); kaista(15, 20, P.tieV); kaista(19, 31, P.ruoho);   // tien etupuoli: rinne ja etujärvi omassa tasossaan (1.0002)
    c.fillStyle = P.sora;
    for (let i = Math.floor(x0v / 23); i <= x1v / 23; i++) { const x = i * 23 + 15 * hash(i * 1.3); c.fillRect(x, yr(x) - 4 + 18 * hash(i * 2.9), 2 + 2 * hash(i), 1.5); }
    // pientareen pensaat ja kanervat tien takareunassa (maa näkyy tien vierellä myös aukealla)
    for (let i = Math.floor(x0v / 71); i <= x1v / 71; i++) {
      if (hash(i * 4.4 + 2) > 0.5) continue;
      const x = i * 71 + 25 * hash(i * 1.9), rr = 9 + 14 * hash(i * 6.2), y0 = yr(x) - 11;
      c.fillStyle = P.aluskasvi; c.beginPath(); c.ellipse(x, y0, rr * 1.4, rr * 0.55, 0, 0, 2 * Math.PI); c.fill();
      c.fillStyle = P.ruoho; c.beginPath(); c.ellipse(x + rr * 0.2, y0 - rr * 0.2, rr * 0.9, rr * 0.3, 0, 0, 2 * Math.PI); c.fill();
    }
    // runkojen heittovarjot (13b): sama valo (K.valo.heitto) kuin hahmolla; kaksi lähintä männikköä (D 1,7 ja 1,28), runko tyvestä (u 0..0.62),
    // tyvi tasolta D tien tasolle (K.nakyma + K.tasolle); vain tien ja ruohon päälle; tummuus = jouset (kuten ennen)
    const leike = (cc) => { cc.moveTo(xs, yr(xs) - 14); for (let x = xs; x <= x1v + dx; x += dx) cc.lineTo(x, yr(x) - 14); cc.lineTo(x1v + dx, 4000); cc.lineTo(xs, 4000); cc.closePath(); };
    for (const [D, vali, korkeus, sd] of [[1.7, 95, 760, 2], [1.28, 120, 900, 3]]) {
      if (!K.nakyy(D)) continue;
      const kk = (D / (D - s)) / (1.0001 / (1.0001 - s)), uPit = 0.62;
      for (const p of puuLista(D, vali, korkeus, sd)) {
        const [gx, yG] = K.tasolle(K.nakyma(p.x, p.yb, D), 1.0001);
        if (gx < x0v - 300 || gx > x1v + 300) continue;
        const hh = p.h * kk, rw = hh * 0.016, kal = (hash(p.i + sd * 100) - 0.5) * 0.12 * hh;
        K.heittoVarjo(c, { x: 0, y: yG, kehys: [gx - 100, yG - hh * uPit - 4, gx + 100, yG], alfa: 0.42, voima: 0.55 + 0.45 * clamp(V.jousetP(t), 0, 1), leike }, (b) => {
          b.beginPath(); b.moveTo(gx - rw, yG); b.lineTo(gx + kal * uPit - rw * 0.63, yG - hh * uPit);
          b.lineTo(gx + kal * uPit + rw * 0.63, yG - hh * uPit); b.lineTo(gx + rw, yG); b.closePath(); b.fill();
        });
      }
    }
  });
  // Kullervo ajaa koko kohtauksen (ei taluttamista, ei nousua pyörälle): hidas poljenta -> polkaisu (A_003) -> kruisaus -> kädet irti, huuto -> jarruttaa satulassa
  K.taso(1, (c) => {
    const h = HAHMO.korkeus, xb = V.X(t), xRe = xb - 1.78 * H32, xFr = xb + 2.64 * H32, E = lerp(V.E(xRe), V.E(xFr), 1.78 / 4.42), yr = YT - E + V.skid(t), kierros = V.kierros(t);
    // valo: lämpenee teeman aikana; metsässä runkojen varjot juoksevat hänen ylitseen
    const lampo = smooth(V.tTeema, V.tJatko, t);
    const varjo = metsassa(xb, 1.28) ? smooth(0.35, 0.65, 0.5 + 0.5 * Math.sin(xb * 0.037 + 1.1)) * smooth(V.tA3, V.tA3 + 1, t) : 0;
    K.valo.vari = sekoitaVari('#FFD58A', '#3A4A58', 0.85 * varjo);
    K.valo.savy = lerp(lerp(0.1, 0.32, lampo), 0.45, varjo);
    K.valo.reuna = lerp(0.6, 0.1, varjo);
    const w = (d) => clamp(0.2 + 0.35 * V.tuuliH(t - d) + 0.45 * clamp(V.vv(t - d) / (PK * 1.43), 0, 1.2), 0, 1);

    // --- voimat ja vaiheet (kaikki cuesta tai kanavasta) ---
    // kädet irti vain korkea_askel_005:n jaksossa (alku k5.t .. dim_aalto_006.alku); lähikäsi ensin, kaukokäsi 0,3 s myöhemmin
    const irtiE = smooth(V.k5.t, V.k5.t + 0.6, t) * (1 - smooth(V.dim6.alku - 1.0, V.dim6.alku - 0.2, t));
    const irtiT = smooth(V.k5.t + 0.3, V.k5.t + 0.9, t) * (1 - smooth(V.dim6.alku - 0.7, V.dim6.alku, t));
    const irti = irtiE;
    const huuto = smooth(V.k5.t - 0.15, V.k5.t + 0.35, t) * (1 - smooth(V.tas5.alku + 0.9, V.tas5.alku + 1.9, t));
    const jarru = smooth(V.f2.alku - 0.1, V.f2.alku + 0.5, t) * (1 - smooth(V.f2.loppu, V.f2.loppu + 0.7, t));
    const jarvi = smooth(V.f2.alku, V.f2.loppu, t);   // pää kääntyy järvelle (kohti katsojaa) fermaatti_002:n aikana ja jää
    const rulla = clamp(V.laskuP(t), 0, 1) * (1 - irti) * (1 - jarru);   // melodia laskee: alamäki, rullaa
    const paaMel = 4 * smooth(V.alkuaihe.alku - 1, V.alkuaihe.alku, t) - 12 * smooth(V.hyppy.alku, V.hyppy.alku + 0.9, t) + 3 * smooth(V.jatko.alku, V.jatko.alku + 0.9, t);

    // --- asento: pyörän päällä (rigin pyoraily) ---
    // kädet irti tangosta (rigin pyoraily-irti, pehmeät kyynärpäät); T-vartalo ja kaukokäden kentät otetaan myöhemmästä
    const ajaa = TOIMINNOT.pyoraily(kierros, { irti: irtiE });
    { const aT = TOIMINNOT.pyoraily(kierros, { irti: irtiT }); ajaa.ikT = aT.ikT; ajaa.vT = aT.vT; ajaa.kT = aT.kT; ajaa.kPeiliT = aT.kPeiliT; }
    ajaa.lx += -0.3 * jarru;   // istuu satulassa koko kohtauksen (ei seisten polkemista)
    ajaa.s1 += -14 * jarru - 6 * rulla;
    ajaa.s2 += -10 * jarru - 12 * rulla;
    ajaa.kaula += -8 * rulla;
    ajaa.paa += paaMel - 12 * huuto;
    ajaa.nousu = 0.6 * huuto;   // rintakehä auki
    ajaa.kaanto -= 0.45 * jarvi;   // pään kääntö (rigin kaanto: -1 profiili vasen .. 0 edestä .. 1 profiili oikea)
    ajaa.ilme = ilmeMix(ajaa.ilme, 'lepo', 0.8 * jarvi);
    if (rulla > 0.001) ajaa.ilme = ilmeMix(ajaa.ilme, 'lepo', 0.5 * rulla);
    if (huuto > 0.001) {
      const il = { ...ajaa.ilme };
      il.suuAukko = lerp(il.suuAukko, 1.0, huuto); il.suuLeveys = lerp(il.suuLeveys, -0.1, huuto); il.ylahuuliNosto = lerp(il.ylahuuliNosto ?? 0, 0.6, huuto); il.leukaAlas = lerp(il.leukaAlas ?? 0, 0.85, huuto);
      il.suuKaari = lerp(il.suuKaari, -0.05, huuto); il.luomiAukko = lerp(il.luomiAukko, 0.9, huuto); il.kulmaSisa = lerp(il.kulmaSisa, 0.3, huuto);
      ajaa.ilme = il;
    }
    const asento = { ...ajaa, poljin: kierros };

    // --- piirto: harjun kaltevuus kallistaa pyörää ja ajajaa kosketuskohdan ympäri (rigin pyörä: lähempi jalka pyörän edessä, kauempi takana) ---
    const kalt = -Math.atan((V.E(xFr) - V.E(xRe)) / (xFr - xRe));   // runko = tien kulma renkaiden kosketuspisteiden välillä
    const ho = { x: 0, y: 0, korkeus: h, suunta: 1, kontakti: 0, tuuli: -w(0), tuuliHelma: -w(0.55), tuuliTukka: -w(0.2) };
    c.save(); c.translate(xb, yr); c.rotate(kalt);
    K.hahmo(c, { ...ho, asento, varjoAlfa: 0.55 });
    c.restore();

    // sora ropisee ensimmäisestä polkaisusta (aksentti_A_003)
    const u = (t - V.a3.t) / SORA;
    if (u > 0 && u < 1) {
      c.fillStyle = P.sora;
      for (let i = 0; i < 18; i++) {
        const hv = hash(i * 3.1), hx = hash(i * 7.7), vv = u * (0.6 + 0.4 * hv);
        const x = V.X(V.a3.t) - 1.78 * H32 - 30 * vv * (1 + hx), y = YT - V.E(V.X(V.a3.t)) - 40 * hv * 4 * vv * (1 - vv) + 4;
        c.fillRect(x - 2, y - 2, 3 + 2 * hash(i), 3 + 2 * hash(i + 1));
      }
    }
    // pöly takarenkaasta: yksi puuska per isku (jarrutuksessa tiheämmin); määrä = pehmeä(matala) syntyhetkellä
    for (let i = 0; i < V.puffit.length; i++) {
      const tb = V.puffit[i], a = (t - tb) / PUFF;
      if (a <= 0 || a >= 1) continue;
      const nb = V.vv(tb) / (PK * 1.43), q = clamp(0.35 + 0.9 * V.matalaP(tb), 0, 1.2) * clamp(nb * 1.4, 0.15, 1.1);
      const xr = V.X(tb) - 1.78 * H32 + 14 * a + 10 * hash(i * 3.3), yg = YT - V.E(V.X(tb)) + V.skid(tb);
      const r = (5 + 16 * a) * (0.6 + 0.5 * q), yy = yg - 4 - 14 * Math.sqrt(a) * (0.5 + 0.7 * hash(i * 5.1)) * (0.5 + q);
      c.globalAlpha = 0.5 * q * (1 - a) * (1 - a); c.fillStyle = P.poly;
      c.beginPath(); c.ellipse(xr, yy, r * 1.3, r * 0.8, 0, 0, 2 * Math.PI); c.fill(); c.globalAlpha = 1;
    }
  });
  // kaiku vastaa: renkaat vastarannan vedessä (yksi per tahti kaiku-jaksolla)
  K.taso(5, (c) => {
    for (let i = 0; i < V.kaiut.length; i++) {
      const tb = V.kaiut[i], a = (t - tb) / 2.6;
      if (a <= 0 || a >= 1) continue;
      const kb = kamera(tb, S, V), sb = 1 - 1 / kb.zoom;
      const cx = 960 + ((1480 + 160 * i - 960) * (5 - sb) + (kb.x - 960)) / 5, cy = yS(5) + 3;
      for (let j = 0; j < 3; j++) {
        const aj = a - j * 0.14; if (aj <= 0) continue;
        const r = 18 + 230 * aj;
        c.globalAlpha = 0.85 * (1 - aj) * (1 - aj); c.strokeStyle = P.viivaValo; c.lineWidth = 3.2 * (1 - 0.5 * aj);
        c.beginPath(); c.ellipse(cx, cy, r, r * 0.13, 0, 0, 2 * Math.PI); c.stroke();
      }
      c.globalAlpha = 1;
    }
  });

  // etujärvi harjun etupuolella (kortti 10: vesi tien molemmin puolin): rinne tiestä (D 1, korkeus E) rantaan (D 0.99, korkeus max(0, E - 55): rinne ei kasva yli 55 px), vesi sen alla.
  // Piirretään ennen tietä (D 1.0002), jotta tie, hahmo ja varjot jäävät päälle. Etuvarvikko (0.8) peittää sen metsässä ja avautuu B_016:ssa.
  K.maailma(1.0002, (c) => {
    const DR = 0.99, dMin = Math.max(DR - s, 0.2), dM = Math.max(1 - s, 0.2);
    const X0 = (-200 - 960) * dMin + (P0 - 960), X1 = (2120 - 960) * dMin + (P0 - 960), dX = 46 * dM;
    const top = [], shore = [];
    for (let X = Math.floor(X0 / dX) * dX; X <= X1 + dX; X += dX) { top.push(K.p3(X, V.E(X + 960) - 12, 1)); shore.push(K.p3(X, Math.max(0, V.E(X + 960) - 55), DR)); }
    const ya = shore[0][0], yb = shore[shore.length - 1][0];
    c.save(); c.beginPath(); c.moveTo(shore[0][0], shore[0][1]);
    for (const q of shore) c.lineTo(q[0], q[1]);
    c.lineTo(yb, 4000); c.lineTo(ya, 4000); c.closePath(); c.clip();
    c.fillStyle = P.jarvi[2]; c.fillRect(ya - 50, 0, yb - ya + 100, 4000);
    const yDeep = K.p3(0, 0, 0.82)[1]; c.fillStyle = P.jarvi[3]; c.fillRect(ya - 50, yDeep, yb - ya + 100, 4000);
    peiliPilvet(c, yH, 1100, 1.55);
    for (let i = 0; i < 24; i++) {
      const D = lerp(0.91, 0.5, i / 24);
      if (!K.nakyy(D)) continue;
      const [, y, k] = K.p3(0, 0, D), d = D - s, jakso = 3200 * Math.max(1, d);
      for (let j = 0; j < 3; j++) {
        const hs = hash(i * 5.1 + j * 2.3), Xr = jakso * hash(i * 9.7 + j * 4.1) + vaihe * (20 + 30 * hs), X = Xr + jakso * Math.round((P0 - 960 - Xr) / jakso);
        const x = K.p3(X, 0, D)[0], l = (40 + 80 * hs) * k;
        c.fillStyle = j % 2 ? P.viivaTumma : P.viivaValo; c.fillRect(x - l / 2, y - 1, l, Math.max(1.2, 1.6 * k));
      }
    }
    c.restore();
    // rinne: tien reunasta rantaan (kauempi reuna = tie), rantaviiva vaalea reuna + pehmeä varjo veden puolella
    c.fillStyle = P.ruohoV; c.beginPath(); c.moveTo(top[0][0], top[0][1]);
    for (const q of top) c.lineTo(q[0], q[1]);
    for (let i = shore.length - 1; i >= 0; i--) c.lineTo(shore[i][0], shore[i][1]);
    c.closePath(); c.fill();
    c.fillStyle = P.aluskasvi; c.globalAlpha = 0.45; c.beginPath();   // rinteen tyvi tummempi (varjo veden puolella)
    for (let i = 0; i < top.length; i++) { const q = top[i], r = shore[i], m = [lerp(q[0], r[0], 0.68), lerp(q[1], r[1], 0.68)]; i ? c.lineTo(m[0], m[1]) : c.moveTo(m[0], m[1]); }
    for (let i = shore.length - 1; i >= 0; i--) c.lineTo(shore[i][0], shore[i][1]);
    c.closePath(); c.fill(); c.globalAlpha = 1;
    const kr = shore[0][2];
    c.strokeStyle = 'rgba(25,45,65,0.22)'; c.lineWidth = Math.max(2, 7 * kr); c.beginPath(); c.moveTo(shore[0][0], shore[0][1] + 3 * kr);
    for (const q of shore) c.lineTo(q[0], q[1] + 3 * kr); c.stroke();
    c.strokeStyle = P.ruoho; c.lineWidth = Math.max(1.5, 4 * kr); c.beginPath(); c.moveTo(shore[0][0], shore[0][1]);
    for (const q of shore) c.lineTo(q[0], q[1]); c.stroke();
  });
  // etualan varvikko: matala, pehmeäreunainen kaista vain kuvan alalaidassa, hänen jalkojensa (kuvassa) alapuolella; ei runkoja hänen kaistallaan
  K.taso(0.8, (c) => {
    const [x0v, x1v] = nakyva(0.8, 300);
    const a0 = Math.max(x0v, metsaAlku + 60), a1 = Math.min(x1v, reuna(0.8));
    if (a1 <= a0) return;
    const xb = V.X(t), jalka = K.nakyma(xb, YT - V.E(xb), 1)[1];
    const yT = K.tasolle([960, Math.min(jalka + 70, 1000)], 0.8)[1], yB = K.tasolle([960, 1200], 0.8)[1];
    const kork = (x) => smooth(a0, a0 + 500, x) * smooth(a1, a1 - 500, x);
    const ylos = (x) => kork(x) * (1 - 0.18 * (0.5 + 0.5 * Math.sin(x * 0.011 + 1.3) * Math.sin(x * 0.0047)));
    c.fillStyle = P.aluskasvi; c.beginPath(); c.moveTo(a0 - 40, yB); c.lineTo(a0 - 40, yB);
    const pts = []; for (let x = a0; x <= a1; x += 24) pts.push([x, lerp(yB, yT, ylos(x))]);
    for (const q of pts) c.lineTo(q[0], q[1]);
    c.lineTo(a1 + 40, yB); c.closePath(); c.fill();
    c.strokeStyle = P.ruohoV; c.lineWidth = Math.max(3, (yB - yT) * 0.05); c.lineJoin = 'round'; c.beginPath();
    pts.forEach((q, i) => (i ? c.lineTo(q[0], q[1] + c.lineWidth * 0.5) : c.moveTo(q[0], q[1] + c.lineWidth * 0.5))); c.stroke();
  });
  // etuala äärilaajassa (fermaatti_002): etujärven vastapuolen penger, rantakaisla ja mäntyjen latvat peittävät etujärven alaosan
  K.taso(0.75, (c) => {
    const [x0v, x1v] = nakyva(0.75, 300), yt = K.tasolle([960, 1005], 0.75)[1] + 120;   // kehysmassa pysyy kuvan alareunassa: etujärvi jää näkyviin
    const reunaY = (x) => yt + 26 * Math.sin(x * 0.0043 + 1) + 14 * Math.sin(x * 0.011);
    c.fillStyle = P.ruohoV; c.beginPath(); c.moveTo(x0v, 3000);
    for (let x = x0v; x <= x1v; x += 40) c.lineTo(x, reunaY(x));
    c.lineTo(x1v, 3000); c.closePath(); c.fill();
    c.strokeStyle = P.ruoho; c.lineWidth = 9; c.beginPath();
    for (let x = x0v; x <= x1v; x += 40) (x === x0v ? c.moveTo(x, reunaY(x) + 3) : c.lineTo(x, reunaY(x) + 3));
    c.stroke();
    for (let i = Math.floor(x0v / 700); i <= Math.ceil(x1v / 700); i++) {
      const x = i * 700 + 200 * hash(i * 2.9 + 5);
      K.manty(c, { x, y: reunaY(x) + 330 + 100 * hash(i * 7.7), h: 340 + 90 * hash(i * 4.3), siemen: i + 300, tuuli: tuuliK(0.6) * 0.5, vari: P.manty, valoVari: P.mantyValo, runko: P.runko, valo: 0.06 });
    }
    K.kaislat(c, { x0: x0v, x1: x1v, y: yt + 70, h: 190, n: Math.round((x1v - x0v) / 28), siemen: 14, taipuma: tuuliK(0.4) * 0.6, vari: P.kaisla });
  });
  K.taso(0.5, (c) => K.kaislat(c, { x0: -200, x1: 420, y: 1120, h: 240, n: 26, siemen: 4, taipuma: tuuliK(0.4) * 0.6, vari: P.kaisla }));
}

export const kortti = teeKortti({
  id: 'k03', otsikko: 'Punkaharju · harjutie', paletti: P,
  valo: { kohti: [0.8, -0.45], vari: '#FFD58A', varjo: '#2E3A44', heitto: [-0.5, 0.18], reuna: 0.6, savy: 0.1 },
  horisontti: HOR, vesiraja: YT,
  valmistele, kamera, piirra,
});
export const { id, frag, uniformit, laatu } = kortti;
export const alusta = (S) => kortti.alusta(S);
