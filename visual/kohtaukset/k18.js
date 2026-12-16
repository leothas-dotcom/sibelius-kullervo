// k18 "Puutalokatu 6.12." – versio 4 (käsikirjoitus v3 K18, §3.2a: kortti vain pienenä esineenä kädessä, ei lähikuvaa; Nikon katselupalaute 7.12.). Kirjasto: kortti.js + katu.js + kortti_esine.js.
// t14 614,87 -> subito_f_024 672,72. Itsenäisyyspäivän ilta: kaksi kynttilää joka ikkunassa, paitsi kortin talossa (T4, ikkuna Wk).
// HÄN HALUAA löytää kortin talon · TEKEE: katsoo kädessään olevaa korttia, kävelee katua
//   ja vertaa korttia taloihin (katse kortista ikkunaan), nopeuttaa ja juoksee avointa ovea kohti, kortin talon ikkunan edessä vertaa
//   korttia ja oikeaa taloa rinnakkain, koputtaa, odottaa, polvistuu portaille ja painaa pään ·
// ESTE: T3:n ovi sulkeutuu juuri ennen häntä (A_051), kortin talon ikkuna on pimeä ja ovi pysyy kiinni · TUNNE: toivo -> epäusko -> suru.
// Kääntymistä ei ole: hän katsoo koko ajan oikealle (ovea kohti), suunta ei vaihdu missään ruudussa (ei peilausta). Asu: talvi (huivi). Ei punaista. Kaikki koodilla.
// Valo (13b): kuu vasemmalta ylhäältä; etualan katulyhty on lähin ja vahvin valo: lyhdyn valopiirissä hahmon varjo lankeaa lyhdystä poispäin (pituus kasvaa etäisyyden mukaan), lyhdyn puoli saa lämpimän reunan; vaihto jatkuva etäisyyden funktiona.
// Käyttö: visual/index.html?kohtaus=k18
//
// ANKKURITAULUKKO (CLAUDE.md 1; kuvan tapahtuma | cue / kanava | aikavakio)
//   -- KERROS 1 PULSSI JA RYTMI --
//   kävely 1: nopeusprofiili (askelta/s) -> askelmäärä integraalina -> x; askelvaihe = askelmäärä (jalka osuu maahan kokonaisluvuilla, ei liu'u)
//                                                       | S.ev.iskut aksentti_A_050 .. aksentti_A_051 (iskuväli Tb) | hidas 0.5/Tb; kiihtyy iskuista bi[kA-9..kA-5] (1/Tb) ja bi[kA-3..kA-1] (2/Tb) quintic-käyrällä
//   nopeutus alkaa kun T3:n ovi avautuu                  | kooda_aihe_2.alku (= isku bi[kA-9])           | 3.0 s + 1.5 s (quintic: nopeus ja kiihtyvyys jatkuvia)
//   jarrutus oven eteen, pysähtyy kontaktiin             | aksentti_A_051 - 0.35 .. + 0.95 s            | quintic 1.3 s, vauhti -> 0 (max 205 px/s2)
//   toinen kävely: 3 askelta, hidastuu ritardandossa     | fermaatti_042.loppu .. fermaatti_043.alku    | quintic 7.9 s; sitten tarkastelu paikallaan (katse kortista ikkunaan)
//   kolmas kävely portaille: 5 askelta                   | fermaatti_043.loppu .. aksentti_A_052 - 0.5  | quintic, pysähtyy ennen koputusta
//   hengitys (olkapäät, höyry): hengitysaika tau          | AT.tau = kulkee kuten t, pysähtyy hiljaisuus_002–007:ssä | jakso 3.4 s
//   -- KERROS 2 MELODIA (katse / pää) --
//   katse kortista ikkunaan, ikkunapari syttyy             | aksentti_A_050 (W0), aksentti_B (W1–W7, kooda_aihe_1:n 7 voimakkainta) | ennen 0.3 s, jälkeen 1.0 s, kortti nousee mukana
//   hymy kasvaa (toivo)                                    | aksentti_A_050 .. kooda_aihe_2.alku .. +1.5 s | smoothstep
//   ihmetys: ovi sulkeutui, olkapäät kaatuvat taakse       | aksentti_A_051                               | 0.25 s ennen, 1.0 s jälkeen
//   1c: kädet valahtavat, pää painuu                       | fermaatti_042 (alku .. loppu)                | 0.9 s sisään, 1.0 s ulos
//   katse kortista ikkunaan (vertailu), epäusko            | ritardando_011.alku, fermaatti_043           | 1.2 s
//   -- KERROS 3 BASSO / MAA --
//   tuuli: lumi, hiutaleiden sivuhuojunta, hahmon tukka    | orkesteri_aanekkyys S.pehmea (taso) / S.voima (lumiAika) | integraali; pehmennys 0.4–2.0 s; 5 syvyystasoa, parallaksi kameran kuljetusta matkaa
//   jalanjälki syntyy jalan osuessa maahan                | askelvaihe = askelmäärä (kokonaisluku = kontakti)  | painuma 0.15 s; vasen/oikea vuorotellen; valo kuu/lyhty (etäisyys)
//   hiutaleet kirkastuvat ikkunoiden ja lyhdyn keilassa     | ikkunoiden syttyminen (aksentti_A_050, aksentti_B) + lyhdyn liekki | etäisyys valonlähteestä (Gauss)
//   liekkien lepatus                                       | kooda_aihe_2 (väli) x orkesteri_aanekkyys    | lepatusvaihe S.voima
//   katulyhdyn liekki (etualan lyhty)                      | sama lepatusvaihe                            | amplitudi 4 %
//   -- KERROS 4 SOITIN: jouset = lumi, tuuli, lippu (orkesteri_aanekkyys); kayratorvet/pizz: ei omaa tapahtumaa; muut vain pehmeä jatkuva modulaatio
//   -- KERROS 5 PIDETYT JA SISÄÄNTULOT --
//   ovi avautuu T3:ssa (toivon merkki)                     | kooda_aihe_2.alku                            | 0.9 s
//   hän pitää pientä korttia kädessään koholla, vertaa taloon (puolikuva) | ritardando_011 .. fermaatti_043 | 1.2 s
//   -- cuet --
//   ensimmäisen ikkunan kaksi kynttilää syttyy             | aksentti_A_050 (W0)                          | 0.5 s (2. liekki viiveellä)
//   kynttiläpari W1..W7 vasemmalta oikealle                | kooda_aihe_1:n 7 voimakkainta aksentti_B:tä  | 0.5 s kukin
//   T3:n ovi sulkeutuu iskussa kiinni; lumi putoaa räystäältä | aksentti_A_051                            | ovi 0.5 s ennen; lumi painovoima 2.2 s
//   hän vaipuu oven eteen: kädet, pää                      | fermaatti_042 .. +0.9 / 1.0 s                | 1c
//   kortti taskuun (TOIMINNOT.korttiTaskuun, vaihe 0..1)    | aksentti_B_235 .. aksentti_B_236 (-0.6 / +0.5 s) | 1.83 s
//   vapaa käsi kurottaa T3:n oveen, kämmen osuu litteänä (IK, kontakti 0 px) | aksentti_A_051 - 0.45 .. + 0.15 | quintic; pysyy puussa; liuku alas fermaatti_042.loppu - 3.3 .. - 1.0, irtoaa - 1.0 .. - 0.05
//   hän koputtaa (nyrkki oveen), postiluukku kolahtaa       | aksentti_A_052                               | 0.3 s vastaliike, 0.35 s jälkeen; luukku 0.5 s
//   polvet maahan / kantapäille / pää alas                  | aksentti_B_237 / _238 / _239                 | 0.7 / 0.7 / 0.9 s
//   kämmen oveen / otsa oveen / käsi liukuu alas           | hiljaisuus_002 / _003 / _004                 | kukin päättyy hiljaisuuden alkuun, inertia
//   polvet pettävät, vajoaa oven viertä (ei käänny)        | hiljaisuus_004.loppu .. hiljaisuus_005.loppu | smoothstep 0.8 s
//   istuu ylimmälle portaalle samaan suuntaan, selkä kumara | hiljaisuus_005.loppu .. hiljaisuus_006.alku + 0.9 | 0.9 s
//   pää käsiin: kämmenet kasvoilla, kyynärpäät polvilla     | hiljaisuus_006.loppu .. hiljaisuus_007.alku + 0.4 | 0.7 s
//   lumi putoaa räystäältä (pyöreät lohkareet)              | aksentti_A_051                               | painovoima, hajoaa ilmassa
//   valo lyhdyn luona: varjon suunta, pituus, lämmin reuna  | lyhdyn ja hahmon etäisyys (hahmon x = kuljettu matka, iskuissa) | jatkuva
//   lähikuva kasvoista: poski lämmin (naapurin ikkuna) / poski sininen (kuu) | tasanne_pp_002 (alku)  | hidas ajo
//   höyry pysähtyy joka hiljaisuudessa, lopussa hidastuu ja lyhenee | hiljaisuus_002–007 (AT.tau)         | tau pysähtyy; B_239:stä hengitys 0.5x nopeus, voima 0.9 -> 0.45
//   kamera: laaja -> seuraa -> ovi -> lähikuva -> vertailu -> lähikuva -> koputus -> vajoaminen -> ovi (h2..h4) -> istuutuminen (h5..h6) -> lähikuva | aksentti_A_050, kooda_aihe_2.alku, A_051, f_042, ritardando_011, f_043, A_052, B_237..239, hiljaisuus_002..007, tasanne_pp_002 | 0.8–2.2 s smoothstep, zoom logaritmisesti
// Pisin väli ilman hänen tekoaan: noin 3 s (fermaatti_042: käsi koholla, hold, katse korttiin; B_239 .. käsi: hengitys + pää).
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT, kavely, sekoitaAsento, TOIMINNOT } from '../keho.js';
import { ILMEET, sekoita as sekoitaIlme } from '../hahmo.js';
import { piirraKatu, aikataulu, HAHMO, HOR, VR, KIVI, yS, ASKEL, TALOT, IKKUNAT, JALJET_D } from './katu.js';
import { korttiKuvaKehoon } from './kortti_esine.js';   // vain kädessä pidettävä pieni kortti (§3.2a: ei lähikuvaa, POV:ta, peukaloa)

const VALO = { kohti: [-0.85, -0.35], vari: '#C9D8F0', varjo: '#2A3560', heitto: [0.5, 0.1], reuna: 0.45, savy: 0.3 };
const X_OVI1 = 925;                              // pysähtymiskohta T3:n oven edessä (kuvan x, syvyys HAHMO.D)
const X_PORTAAT = HAHMO.xPortaat;
const X_ISTUIN = 1385;                           // istumapaikka ylimmällä portaalla (hahmotason x, hahmon origo; kasvot oveen päin; K19 jatkaa tästä)
const JALKA_DX = 34;                             // jalanjäljen keskikohta hahmon x:stä kontaktihetkellä (1.4 pään mittaa eteen)
const LIIKE_D = HAHMO.D;
const GROUND = yS(HAHMO.D);                      // hahmon jalkojen y
const HK = HAHMO.korkeus;

const il = (nimi, yli = {}) => ({ ...ILMEET[nimi], ...yli });
const E = {   // ilmeet (hahmo.js ILMEET + säädöt)
  kortti: il('lepo', { luomiAukko: 0.38, katseX: 0.1, katseY: 0.6, kulmaSisa: 0.3, suuKaari: 0.0, nyokkays: 0.3 }),
  ikkuna: il('lepo', { luomiAukko: 0.78, katseX: 0.3, katseY: -0.35, kulmaSisa: 0.35, kulmaUlko: 0.1, suuKaari: 0.15, nyokkays: -0.1 }),
  toivo: il('lepo', { luomiAukko: 0.8, katseX: 0.3, katseY: -0.25, kulmaSisa: 0.45, kulmaUlko: 0.35, suuKaari: 0.7, suuAukko: 0.1, suuLeveys: 0.35, poskiJannitys: 0.55, nyokkays: -0.2 }),
  ihmetys: ILMEET.ihmetys,
  suru: ILMEET.suru,
  epausko: il('ihmetys', { luomiAukko: 0.85, kulmaSisa: 0.85, kulmaUlko: 0.2, suuKaari: -0.35, suuAukko: 0.1, suuLeveys: -0.2, katseY: -0.15, nyokkays: 0.1 }),
  vaativa: il('paatos', { kulmaSisa: 0.5, kulmaUlko: -0.1, luomiAukko: 0.8, suuKaari: -0.3, suuAukko: 0.0, katseY: -0.15, leuanTyonto: 0.5 }),
  odotus: il('lepo', { luomiAukko: 0.88, kulmaSisa: 0.7, kulmaUlko: 0.1, suuKaari: -0.15, suuAukko: 0.07, katseX: 0.35, katseY: -0.1, nyokkays: -0.1 }),
  uupumus: ILMEET.uupumus,
};

const s5 = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * x * (x * (6 * x - 15) + 10); };   // quintic: nopeus ja kiihtyvyys jatkuvia päistä

function valmistele(S) {
  const c = (id) => S.cue(id), ta = (id) => { const q = c(id); return q.t ?? q.alku; };
  const AT = aikataulu(S);
  const k2 = S.teemaEsiintymat('kooda_aihe').find((e) => e.id === 'kooda_aihe_2');
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const sis2 = (t) => smooth(k2.alku - 0.5, k2.alku + 0.5, t) * (1 - smooth(k2.loppu - 0.5, k2.loppu + 1.5, t));
  const lepatus = S.voima((t) => 0.4 + 2.5 * sis2(t) * (0.3 + A(t)), { massa: 0.5, kitka: 1 });
  const lippuV = S.voima((t) => 0.3 + 1.2 * sis2(t) + A(t), { massa: 1, kitka: 1 });
  const lumiAika = S.voima((t) => 0.3 + 1.2 * A(t), { massa: 2, kitka: 1.5 });
  const taso = S.pehmea('orkesteri_aanekkyys', 0.4, 2.0);
  const f42 = c('fermaatti_042'), f43 = c('fermaatti_043'), rit = c('ritardando_011');
  const h6 = c('hiljaisuus_006');
  const V = {
    AT, k2, A, sis2, lepatus, lippuV, lumiAika, taso, f42, f43, rit, h6,
    tA: ta('pudotus_004'), tSis: ta('aksentti_A_050'), tA051: ta('aksentti_A_051'), tA052: ta('aksentti_A_052'),
    tB1: ta('aksentti_B_237'), tB2: ta('aksentti_B_238'), tB3: ta('aksentti_B_239'), tPP: ta('tasanne_pp_002'), tLoppu: ta('subito_f_024'),
    tDoor: k2.alku,
    tB235: ta('aksentti_B_235'), tB236: ta('aksentti_B_236'),
    h2: c('hiljaisuus_002'), h3: c('hiljaisuus_003'), h4: c('hiljaisuus_004'), h5: c('hiljaisuus_005'), h7: c('hiljaisuus_007'),
  };
  // loppuvaiheet: jokainen vaihe päättyy omaan hiljaisuuteensa (liike vaimenee inertialla hiljaisuuden alussa)
  V.ph = {
    palm: [V.h2.alku - 0.8, V.h2.alku + 0.1], fore: [V.h2.loppu - 0.05, V.h3.alku + 0.15], slide: [V.h3.loppu - 0.05, V.h4.alku + 0.2],
    turnA: [V.h4.loppu - 0.1, V.h5.loppu - 0.05], turnB: [V.h5.loppu, h6.alku + 0.9], hands: [h6.loppu - 0.05, V.h7.alku + 0.4],
  };
  V.pocket = [V.tB235 - 0.6, V.tB236 + 0.5];   // kortti taskuun (aksentti_B_235 .. _236)
  // ---------- kävely: nopeusprofiili (askelta/s) -> askelmäärä integraalina -> paikka; ei nopeushyppyjä ----------
  // Askelvaihe = askelmäärä (jalka osuu maahan jokaisella kokonaisluvulla), askelpituus kiinteä: jalat eivät liu'u.
  // 1) kävely 1: hidas (0.5 askelta/isku) -> 1/isku (alkaa kun T3:n ovi avautuu) -> 2/isku (juoksu); jarrutus oven eteen A_051:n ympärillä
  const bi = S.ev.iskut.filter((x) => x >= V.tSis - 0.2 && x <= V.tA051 + 0.2);
  const kA = bi.length - 1, Tb = (bi[kA] - bi[0]) / kA;                   // iskuväli (s)
  const vA = 0.5 / Tb, vB = 1.0 / Tb, vC = 2.0 / Tb;                      // askelta/s
  const r1 = [bi[kA - 9], bi[kA - 5]], r2 = [bi[kA - 3], bi[kA - 1]];     // kiihdytykset iskuista (4 iskua, 2 iskua)
  const tb0 = V.tA051 - 0.35, tb1 = V.tA051 + 0.95;                        // jarrutus: ovi alkaa sulkeutua .. pysähdys kontaktiin
  const v1 = (t) => (vA + (vB - vA) * s5(r1[0], r1[1], t) + (vC - vB) * s5(r2[0], r2[1], t)) * (1 - s5(tb0, tb1, t));
  const DT = 1 / 240, tT0 = V.tSis - 30, nT = Math.ceil((tb1 + 1 - tT0) / DT), cum = new Float64Array(nT + 1);
  for (let i = 1; i <= nT; i++) cum[i] = cum[i - 1] + 0.5 * (v1(tT0 + (i - 1) * DT) + v1(tT0 + i * DT)) * DT;
  const N1 = cum[nT];
  const s1 = (t) => { const f = (t - tT0) / DT; if (f <= 0) return vA * (t - tT0) - N1; if (f >= nT) return 0; const i = Math.floor(f); return cum[i] + (cum[i + 1] - cum[i]) * (f - i) - N1; };   // päättyy kokonaislukuun (0)
  // 2) kävely 2: kolme askelta fermaatti_042:n lopusta fermaatti_043:n alkuun (hidastuu ritardandossa), sitten tarkastelu paikallaan
  //    vertailussa (fermaatti_043) yksi askel taakse: f43.alku + 0.45 .. + 1.5, jotta talo näkyy räystääseen asti
  V.tBack = [f43.alku + 0.45, f43.alku + 1.5];
  const s2 = (t) => 3 * s5(f42.loppu, f43.alku, t) - s5(V.tBack[0], V.tBack[1], t);
  // 3) kävely 3: kuusi askelta portaille fermaatti_043:n lopusta koputusta edeltävään hetkeen
  const tF0 = f43.loppu, tF1 = V.tA052 - 0.5;
  const L3 = (X_PORTAAT - (X_OVI1 + 2 * ASKEL)) / 6;                       // askelpituus portaille (hieman lyhyempi kuin ASKEL)
  const s3 = (t) => 6 * s5(tF0, tF1, t);
  V.X0 = X_OVI1 + ASKEL * s1(tT0);
  V.stepN = (t) => s1(t) + s2(t) + s3(t);                                 // askelmäärä (jalan kontakti = kokonaisluku)
  V.X = (t) => X_OVI1 + ASKEL * (s1(t) + s2(t)) + L3 * s3(t);
  V.nopeus = (t) => (V.stepN(t + 0.04) - V.stepN(t - 0.04)) / 0.08;      // askelta / s
  V.kA = kA; V.bi = bi;
  // jalan kontaktihetket: jokainen jälki syntyy kun jalka osuu maahan (stepN ylittää kokonaisluvun; parillinen = lähijalka, pariton = kaukojalka)
  V.askeleet = [];
  { const sE = (t) => V.stepN(t) + 1e-6, sD = (t) => V.stepN(t) - 1e-6;                                   // epsilon: levossa liukuluvun virhe ei tee väärää ylitystä
    let tp = tT0, sp = sE(tT0), spD = sD(tT0); const tEnd = V.tPP;
    for (let t = tT0 + 1 / 120; t <= tEnd; t += 1 / 120) {
      const sn = sE(t), snD = sD(t);
      for (let n = Math.floor(sp) + 1; n <= Math.floor(sn); n++) {        // eteenpäin: etujalka osuu maahan eteen
        let a = tp, b = t; for (let j = 0; j < 30; j++) { const m = 0.5 * (a + b); if (sE(m) < n) a = m; else b = m; }
        V.askeleet.push({ n, t: b, x: V.X(b) + JALKA_DX, puoli: ((n % 2) + 2) % 2 });
      }
      for (let n = Math.ceil(spD) - 1; n >= Math.floor(snD) + 1; n--) {   // taaksepäin: takajalka osuu maahan kun askelvaihe saavuttaa kokonaisluvun alhaalta
        if (!(snD < n && n <= spD)) continue;
        let a = tp, b = t; for (let j = 0; j < 30; j++) { const m = 0.5 * (a + b); if (sD(m) >= n) a = m; else b = m; }
        V.askeleet.push({ n, t: b, x: V.X(b) + JALKA_DX - ASKEL, puoli: ((n % 2) + 2) % 2 });
      }
      tp = t; sp = sn; spD = snD;
    } }
  V.askeleet.sort((p, q) => p.t - q.t);
  // ikkunoiden syttymishetket (katseen ankkurit)
  V.valoAjat = ['W0', 'W1', 'W2', 'W3', 'W4', 'W5', 'W6', 'W7'].map((id) => AT.syttyy[id]);
  // loppuvaiheiden mitat (0..1)
  const sm = (w, t) => smooth(w[0], w[1], t), ph = V.ph;
  V.f = {
    palm: (t) => sm(ph.palm, t), fore: (t) => sm(ph.fore, t), slide: (t) => sm(ph.slide, t),
    tA: (t) => sm(ph.turnA, t), tB: (t) => sm(ph.turnB, t), hands: (t) => sm(ph.hands, t),
  };
  // hahmon x: polvet siirtyvät oven luo (otsa oveen; liuku h2.alku .. h3.alku + 0.4: pehmeä, ei nykäystä), sitten istumapaikalle ylimmälle portaalle
  V.xH = (t) => V.X(t) + 28 * smooth(V.h2.alku, V.h3.alku + 0.4, t) + (X_ISTUIN - (X_PORTAAT + 28)) * V.f.tB(t);
  // kääntyminen OVEEN päin (selin-asento, 0..1): T3: jarrutuksen jälkeen oveen (0.8 s), takaisin kadulle ennen f42.loppu:n kävelyä;
  // T4: portaille tulon lopussa ovea kohti, koputuksen jälkeen takaisin (aksentti_B_237 aikaan)
  V.kaantyma = (t) => smooth(tb1, tb1 + 0.8, t) - smooth(f42.loppu - 0.8, f42.loppu - 0.1, t) + smooth(tF1 - 0.8, tF1 - 0.2, t) - smooth(V.tA052 + 0.35, V.tA052 + 0.9, t);
  V.dir = () => 1;                                                // hän ei käänny: katse oveen päin koko ajan
  // hengitys hidastuu ja lyhenee surun myötä (aksentti_B_239 -> loppu): hengitysaika kulkee puolella nopeudella
  const tH0 = V.tB3, hRate = (u) => 1 - 0.5 * smooth(tH0, V.tPP, u);
  V.tauH = (t) => { if (t <= tH0) return AT.tau(t); let a = AT.tau(tH0), u = tH0; while (u < t - 1e-9) { const du = Math.min(0.05, t - u); a += (AT.tau(u + du) - AT.tau(u)) * hRate(u + du / 2); u += du; } return a; };
  V.hoyryVoima = (t) => lerp(0.9, 0.45, smooth(tH0, V.tPP, t));
  return V;
}

// ---------------- asento ----------------
const KP = TOIMINNOT.kortti(1);
const kynsi = (v) => v;
const SORMET_KEVYT = 0.25;   // käsimuoto 0 = rento (kevyesti koukussa)
const KORTTI_RINTA = -0.15;   // kortti rinnan korkeudella (käsikirjoitus: rinnalle), ei leuan korkeudella
function nostoK(t, V) {   // kortti kädessä: -1 alhaalla vyötäröllä .. 0 rinnalla .. 1 silmien korkeudella
  const ylos = V.ylos(t);
  let l = 0.1 + 0.55 * ylos;
  l = lerp(l, 0.05, V.juoksu(t));                                         // juoksussa kortti lähellä vartaloa
  l = lerp(l, -1, smooth(V.tA051 - 0.1, V.tA051 + 0.9, t));               // ovi sulkeutui: käsi laskee
  l = lerp(l, KORTTI_RINTA, smooth(V.f42.loppu + 0.3, V.f42.loppu + 2.3, t));      // uusi toivo: kortti taas rinnalle
  l = lerp(l, KORTTI_RINTA, smooth(V.rit.alku + 1.0, V.rit.alku + 2.2, t));        // ritardando: kortti pidetään rinnan korkeudella (ei suun), vertailu katseella
  l = lerp(l, KORTTI_RINTA - 0.05, smooth(V.f43.alku + 1.5, V.f43.alku + 2.3, t));        // vertailu ohi: kortti laskee askeleen taakse jälkeen
  return l;
}
function asento(t, V, S, OK, OP) {
  const v = V.nopeus(t);
  const liike = smooth(0.04, 0.35, v);                                    // vasta lähes pysähtyneenä siirrytään seisoma-asentoon (jalat eivät liu'u kävellessä)
  const cyc = V.stepN(t) / 2;                                              // askelvaihe = askelmäärä (kontakti = kokonaisluku)
  const walk = sekoitaAsento(ASENNOT.seisoo, kavely(cyc), liike);
  const jog = V.juoksu(t);
  const lift = nostoK(t, V);
  // kortti lähikädessä (IK), muu keho kävelystä
  const kp = { ...KP, ikE: [KP.ikE[0] + 0.15 * lift - 0.25 * jog, KP.ikE[1] + (lift > 0 ? 1.0 : 1.7) * lift, 160 - 14 * lift, 1] };
  let a = sekoitaAsento(walk, kp, 1);
  for (const k of ['lx', 'ly', 'lk', 'jE', 'jT', 'zT', 'zE', 'vT', 'kT']) a[k] = walk[k];
  a.kortti = 1; a.korttiKulma = 26 + 10 * lift; a.zE = walk.zE;
  // katse: kortti (alas) <-> ikkuna/talo (eteen ylös)
  const ylos = V.ylos(t), vert = V.vertKatse(t);
  const katse = Math.max(ylos, vert);
  a.paa = walk.paa + lerp(32, -4, katse);
  a.kaula = walk.kaula + lerp(6, -2, katse);
  a.s1 = walk.s1 + 7 * jog + 2 * (1 - katse);
  a.s2 = walk.s2 + 4 * jog + 8 * (1 - katse);
  a.olkaEteen = 0.1;
  // ihmetys: A_051 olkapäät taakse, pää ylös
  const isk = S.ennakoi([V.tA051], t, { ennen: 0.25, jalkeen: 1.0, muoto: 'kosini' });
  a.s1 -= 9 * isk; a.s2 -= 7 * isk; a.paa -= 14 * isk; a.kaula -= 8 * isk;
  // kortti viedään näkyvästi povitaskuun (rigin toiminto; vaihe 0 = kortti rinnan edessä .. 1 = taskussa, käsi palannut): aksentti_B_235 .. aksentti_B_236
  if (t >= V.pocket[0]) {
    const vaihe = clamp((t - V.pocket[0]) / (V.pocket[1] - V.pocket[0]), 0, 1);
    a = TOIMINNOT.korttiTaskuun({ ...a, ikE: [0, 0, 0, 0], kE: walk.kE, kortti: 0 }, vaihe, { pito: kp.ikE, kulma: 26 + 10 * lift });
  }
  // T3: vapaa käsi kurottaa sulkeutuvaa ovea kohti, kämmen osuu litteänä oven lehteen (A_051 + 0.15 s), pysyy puussa koko fermaatti_042:n,
  //     liukuu ovea pitkin alas (f42.loppu - 3.0 .. - 1.2) ja irtoaa (- 1.0 .. - 0.05); IK-kohde on oven pinnassa (OK = ruutukoordinaateista laskettu, kontakti 0 px)
  const f = V.f42;
  // T4: koputus
  const valmis = smooth(V.tA052 - 1.5, V.tA052 - 0.7, t);
  const rap = S.ennakoi([V.tA052], t, { ennen: 0.3, jalkeen: 0.35, muoto: 'kosini' });
  const pito = smooth(V.tA052 + 0.35, V.tA052 + 0.7, t);
  const palmW = s5(V.tA051 - 0.45, V.tA051 + 0.15, t) * (1 - s5(f.loppu - 1.0, f.loppu - 0.05, t));   // 0 = vapaa käsi kävelyssä .. 1 = kämmen oven pinnassa
  const olka = lerp(walk.vT[0], 66, valmis), kyn = lerp(walk.vT[1], lerp(80, 6, rap), valmis), ran = lerp(walk.vT[2], 0, valmis);
  a.vT = [olka, kyn, ran];
  if (palmW > 0 && OK) a.ikT = [OK.x, OK.y, OK.ang, palmW];
  a.kT = lerp(lerp(walk.kT, 5, smooth(0, 0.6, palmW) * (1 - valmis)), 1, valmis);
  a.s1 += 6 * rap + 4 * pito * valmis;
  a.paa += 6 * rap - 4 * pito * (1 - smooth(V.tB1, V.tB1 + 0.5, t));
  // 1c: kädet valahtavat, pää painuu (fermaatti_042)
  const sad = smooth(f.alku + 1.5, f.alku + 2.4, t) * (1 - smooth(f.loppu - 0.2, f.loppu + 0.8, t));
  if (sad > 0) { a.lasku = 0.9 * sad; }
  // vajoaminen: polvet, kantapäät, pää alas (B_237 / 238 / 239); sen jälkeen vaiheittain, kukin omaan hiljaisuuteensa:
  //   kämmen oveen (h2) -> otsa oveen (h3) -> käsi liukuu alas (h4) -> kääntyy (h5) -> istuu portaalle selin oveen (h6) -> pää käsiin (h7)
  const p1 = smooth(V.tB1, V.tB1 + 0.7, t), p2 = smooth(V.tB2, V.tB2 + 0.7, t), p3 = smooth(V.tB3, V.tB3 + 0.9, t);
  if (p1 > 0) a = sekoitaAsento(a, ASENNOT.polvillaan, p1);
  if (p2 > 0) a = sekoitaAsento(a, ASENNOT.kantapailla, p2);
  if (p3 > 0) a = sekoitaAsento(a, sekoitaAsento(ASENNOT.kantapailla, ASENNOT.kumartuu, 0.28), p3);
  if (p3 > 0) { a.kE = lerp(a.kE ?? 0, SORMET_KEVYT, p3); a.kT = lerp(a.kT ?? 0, SORMET_KEVYT, p3); }   // kädet portaalla: sormet kevyesti koukussa (ei nyrkki, ei jäykät suorat)
  const F = V.f, fPalm = F.palm(t), fFore = F.fore(t), fSl = F.slide(t), fTA = F.tA(t), fTB = F.tB(t), fH = F.hands(t);
  const bow = a;                                                  // kumartunut kantapääasento
  // otsa oveen: nousee polvilleen ja nojaa eteen
  const nojaa = Math.max(fFore, fPalm) * (1 - fSl);   // kurottaa oveen vartalo edellä (ei suoralla kädellä kantapäiltä)
  if (nojaa > 0) {
    const lean = { ...ASENNOT.polvillaan, s1: 26, s2: 46, kaula: 26, paa: 30, olat: 0.2 };
    a = sekoitaAsento(a, lean, 0.85 * nojaa);
  }
  // käsi: kämmen oveen (palm), liukuu alas (slide)
  const ovea = fPalm * (1 - fSl);
  if (fPalm > 0) {   // kämmen litteänä oven lehteen (rigin kammenPintaan), sitten käsi valuu alas (FK) kun se liukuu
    const pinta = TOIMINNOT.kammenPintaan(fPalm, OP, { kasi: 'T', normaali: 'vaaka', suunta: -1, pohja: a });
    const valuu = { ...a, vT: [38, 14, 0], kT: 4, ikT: [0, 0, 0, 0] };
    a = sekoitaAsento(pinta, valuu, fSl);
  }
  // vajoaminen (h5): polvet pettävät, hän valuu oven viertä alas samaan suuntaan katsoen (ei käännöstä); käsi laahaa ovea pitkin
  a.selin = 0;
  if (fTA > 0) {
    const slump = { ...ASENNOT.kantapailla, s1: 30, s2: 54, kaula: 40, paa: 38, olat: 0.15, kaanto: a.kaanto, vE: [20, 16, 2], vT: [34, 12, 2], kE: 0, kT: 3, ikE: [0, 0, 0, 0], ikT: [0, 0, 0, 0] };
    a = sekoitaAsento(a, slump, fTA);
  }
  // istuutuminen (h6): ylimmälle portaalle, kasvot yhä oveen päin, selkä kumarassa, kädet polvien päällä
  if (fTB > 0) {
    const sit = { ...ASENNOT.mattas, istuinLaji: 'ei', s1: 26, s2: 48, kaula: 62, paa: 38, kaanto: a.kaanto, ikE: [0, 0, 0, 0], ikT: [0, 0, 0, 0] };
    const xs = a;
    a = sekoitaAsento(xs, sit, fTB); a.istuinLaji = 'ei'; a.selin = 0;
  }
  if (fH > 0) {   // pää käsiin (h7): kämmenet kasvoilla ja otsalla, kyynärpäät polvilla, hartiat lysyssä; mikään käsi ei nouse pään yläpuolelle
    a.s1 += 8 * fH; a.s2 += 12 * fH; a.kaula += 8 * fH; a.paa += 12 * fH; a.olat = lerp(a.olat ?? 0, 0, fH);
    a.ikE = [1.95, 3.0, 150, fH]; a.ikT = [1.85, 3.3, 125, fH];
    a.kE = lerp(a.kE ?? 0, 4, fH); a.kT = lerp(a.kT ?? 0, 4, fH);
  }
  // hengitys (hengitysaika tau: pysähtyy hiljaisuuksissa; lopussa hidastuu)
  const ta = V.tauH(t), hen = 0.5 - 0.5 * Math.cos(2 * Math.PI * ta / 3.4);
  a.s2 += 2.2 * hen * smooth(V.f43.loppu, V.f43.loppu + 2, t) * lerp(1, 0.5, smooth(V.tB3, V.tPP, t)); a.paa -= 1.0 * hen * p3 * (1 - fH);
  a.talvi = 0.6; a.tuuliEdesta = 0;
  a.ilme = ilme(t, V, S);
  return a;
}

function ilme(t, V, S) {
  const f = V.f42, f3 = V.f43;
  const ylos = V.ylos(t), vert = V.vertKatse(t);
  let e = sekoitaIlme(E.kortti, E.ikkuna, Math.max(ylos, vert));
  // toivo kasvaa: pieni hymy -> ovi avautuu -> leveä hymy; A_051: katoaa
  const hope = (0.22 * smooth(V.tSis, V.tSis + 2, t) + 0.33 * smooth(V.tSis + 2, V.tDoor, t) + 0.45 * smooth(V.tDoor, V.tDoor + 1.5, t)) * (1 - smooth(V.tA051 - 0.05, V.tA051 + 0.25, t));
  e = sekoitaIlme(e, E.toivo, hope);
  e = sekoitaIlme(e, E.ihmetys, smooth(V.tA051 + 0.05, V.tA051 + 0.5, t) * (1 - smooth(f.alku - 0.3, f.alku + 0.8, t)));
  e = sekoitaIlme(e, E.suru, 0.8 * smooth(f.alku + 0.8, f.alku + 2.2, t) * (1 - smooth(f.loppu - 0.4, f.loppu + 0.8, t)));
  // uusi, varovainen toivo kävellessä T4:lle
  e = sekoitaIlme(e, E.toivo, 0.4 * smooth(f.loppu, f.loppu + 1.5, t) * (1 - smooth(V.rit.alku + 1.5, V.rit.alku + 2.5, t)));
  // vertailu: tarkka katse, sitten epäusko (ikkuna pimeä)
  e = sekoitaIlme(e, E.epausko, smooth(V.rit.alku + 2.4, V.f43.alku + 0.8, t) * (1 - smooth(V.tA052 - 1.4, V.tA052 - 0.4, t)));
  e = sekoitaIlme(e, E.vaativa, smooth(V.tA052 - 1.4, V.tA052 - 0.4, t) * (1 - smooth(V.tA052 + 0.45, V.tA052 + 0.9, t)));
  e = sekoitaIlme(e, E.odotus, smooth(V.tA052 + 0.45, V.tA052 + 0.9, t) * (1 - smooth(V.tB1 - 0.1, V.tB1 + 0.6, t)));
  e = sekoitaIlme(e, E.suru, smooth(V.tB1, V.tB1 + 0.9, t));
  e = sekoitaIlme(e, E.uupumus, 0.7 * smooth(V.tB3 + 0.6, V.tPP, t));
  return e;
}

// pään likimääräinen paikka kameraa varten (kuvan koordinaatit): seisten / polvillaan / nojaa / istuu
function paaP(t, V) {
  const x = V.xH(t), d = V.dir(t);
  const p1 = smooth(V.tB1, V.tB1 + 0.7, t), p2 = smooth(V.tB2, V.tB2 + 0.7, t), p3 = smooth(V.tB3, V.tB3 + 0.9, t);
  let k = lerp(lerp(lerp(lerp(0.88, 0.86, V.ylos(t)), 0.6, p1), 0.47, p2), 0.42, p3);
  const nojaa = V.f.fore(t) * (1 - V.f.slide(t));
  k = lerp(k, 0.56, nojaa); k = lerp(k, 0.42, V.f.tA(t) * (1 - V.f.tB(t))); k = lerp(k, 0.5, V.f.tB(t)); k = lerp(k, 0.4, V.f.hands(t));
  return [x + d * HK * 0.05 + 20 * nojaa, GROUND - HK * k + 8];
}
const heroP = (x, y, D = LIIKE_D) => [960 + (x - 960) * D, 540 + (y - 540) * D];   // piste, joka keskittää hahmotason pisteen (x, y)

function kamera(t, S, V) {
  const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
  const hx = 0.5 * (V.X(t - 0.5) + V.X(t - 1.0));
  const [phx, phy] = paaP(t, V);
  const keskus = (x, y) => heroP(x, y);
  const hp = (dx = 0, dy = 0) => { const [xx, yy] = keskus(phx + dx, phy + dy); return [xx, yy]; };
  const shots = [
    // alku: kamera seuraa häntä lähellä (hahmo vähintään kolmasosa kuvan korkeudesta), hän kävelee kameran vasempaan kolmannekseen
    { t0: 0, t1: 0, f: () => { const [x, y] = keskus(hx + 120, GROUND - HK * 0.45); return { z: 2.0, x, y }; } },
    // seuraa: kamera hänen rinnallaan (hx hänen edellään viiveellä), lähemmäs ovea
    { t0: V.tDoor, t1: V.tA051 + 0.3, f: () => { const [x, y] = keskus(hx + 140, GROUND - HK * 0.55); return { z: 2.0, x, y }; } },
    // ovi sulkeutuu, käsi koholla, 1c: puolikuva ja ovi
    { t0: V.tA051 + 0.3, t1: V.f42.alku + 0.4, f: () => { const [x, y] = keskus(V.X(t) + 55, GROUND - HK * 0.5); return { z: 2.5, x, y }; } },
    // seuraa kävelyä T4:lle
    { t0: V.f42.loppu - 0.4, t1: V.f42.loppu + 1.6, f: () => { const [x, y] = keskus(hx + 130, GROUND - HK * 0.55); return { z: 2.1, x, y }; } },
    // lähikuva kasvoista: katse kortista ikkunaan (ritardando)
    { t0: V.rit.alku + 0.5, t1: V.rit.alku + 2.3, f: () => { const [x, y] = hp(8, 3); return { z: 4.6, x, y }; } },
    // vertailu puolikuvassa (§3.2a): hän pitää pientä korttia kädessään kortin talon vieressä; kamera hänen edellään, talo oikealla
    { t0: V.f43.alku - 1.4, t1: V.f43.alku + 0.4, f: () => { const [x, y] = keskus(V.X(t) + 170, GROUND - HK * 0.55); return { z: 2.1, x, y }; } },
    // lähikuva: epäusko hänen kulkiessaan portaille
    { t0: V.f43.loppu - 0.9, t1: V.f43.loppu + 1.4, f: () => { const [x, y] = hp(10, 2); return { z: 4.8, x, y }; } },
    // puolikuva: koputus
    { t0: V.tA052 - 2.2, t1: V.tA052 - 0.5, f: () => { const [x, y] = keskus(V.X(t) + 38, GROUND - HK * 0.55); return { z: 2.8, x, y }; } },
    // vajoaminen: kamera laskee mukana
    { t0: V.tB1 - 0.2, t1: V.tB3, f: () => { const [x, y] = keskus(V.X(t) + 10, GROUND - HK * lerp(0.5, 0.32, smooth(V.tB1, V.tB3, t))); return { z: 3.4, x, y }; } },
    // oven ja hahmon puolikuva: kämmen, otsa, käsi liukuu (vaiheet h2..h4); kamera ei käänny
    { t0: V.tB3 + 0.6, t1: V.ph.palm[0] + 0.4, f: () => { const [x, y] = keskus(V.xH(t) + 28, GROUND - HK * 0.36); return { z: 3.5, x, y }; } },
    // vajoaminen ja istuutuminen: kamera siirtyy portaille (ei käänny)
    { t0: V.ph.turnA[0] - 0.3, t1: V.ph.turnB[1], f: () => { const [x, y] = keskus(V.xH(t) + 14, GROUND - HK * 0.34); return { z: 3.8, x, y }; } },
    // lopun lähikuva: istuva hahmo, pää käsissä, hidas ajo sisään
    { t0: V.ph.hands[0] - 0.4, t1: V.ph.hands[0] + 0.8, f: () => { const [x, y] = keskus(V.xH(t) + 22, GROUND - HK * 0.34); return { z: lz(4.0, 4.9, smooth(V.tPP, V.tLoppu, t)), x, y }; } },
  ];
  let cam = shots[0].f();
  for (let i = 1; i < shots.length; i++) {
    const sh = shots[i], e = smooth(sh.t0, sh.t1, t);
    if (e <= 0) continue;
    const c2 = sh.f();
    cam = { z: lz(cam.z, c2.z, e), x: lerp(cam.x, c2.x, e), y: lerp(cam.y, c2.y, e) };
  }
  return { x: cam.x, y: cam.y, zoom: cam.z, kehys: 0 };
}

// ---------------- etualan katulyhty (oma taso; valonlähde: lyhdyn liekki) ----------------
function lyhty(K, t, V) {
  K.taso(0.97, (c) => {
    const x = 330, y0 = yS(0.97) + 6, h = 250, f = 1 + 0.04 * Math.sin(V.lepatus.paikka(t) * 5.3) + 0.02 * Math.sin(V.lepatus.paikka(t) * 11.7);
    // lämmin valolätäkkö lumella (lähde: lyhty)
    // kuun varjo (haalea, lyhdyn oma valo peittää): tolppa ei heitä varjoa omasta valostaan; vain kuun heikko varjo oikealle
    c.fillStyle = 'rgba(16,26,66,0.14)'; c.beginPath(); c.moveTo(x - 5, y0); c.lineTo(x + 5, y0); c.lineTo(x + h * 0.55 + 4, y0 + 20); c.lineTo(x + h * 0.55 - 2, y0 + 20); c.closePath(); c.fill();
    // lämmin valoympyrä lumella suoraan lyhdyn alla (lähde: lyhdyn liekki)
    c.globalAlpha = 0.26 * f; c.fillStyle = '#F0B766'; c.beginPath(); c.ellipse(x, y0 + 14, 170, 24, 0, 0, 2 * Math.PI); c.fill();
    c.globalAlpha = 0.2 * f; c.beginPath(); c.ellipse(x, y0 + 14, 105, 14, 0, 0, 2 * Math.PI); c.fill(); c.globalAlpha = 1;
    // tolppa
    c.fillStyle = '#10172E'; c.fillRect(x - 5, y0 - h, 10, h); c.fillRect(x - 14, y0 - 12, 28, 12); c.fillRect(x - 9, y0 - 24, 18, 12);
    c.fillRect(x - 20, y0 - h - 6, 40, 8);
    // lyhty: kehys, lasi, liekki
    const ly = y0 - h - 6;
    c.fillStyle = '#10172E'; c.beginPath(); c.moveTo(x - 24, ly); c.lineTo(x + 24, ly); c.lineTo(x + 16, ly - 14); c.lineTo(x - 16, ly - 14); c.closePath(); c.fill();
    c.fillRect(x - 3, ly - 22, 6, 9);
    c.fillStyle = '#F7C46A'; c.fillRect(x - 17, ly - 64 + 14, 34, 50); c.fillStyle = '#FFF0C0'; c.fillRect(x - 9, ly - 50 + 14, 18, 30);
    c.fillStyle = '#10172E'; c.fillRect(x - 18, ly - 65 + 14, 36, 4); c.fillRect(x - 18, ly - 15 + 14, 36, 4); c.fillRect(x - 1.5, ly - 64 + 14, 3, 50);
    // hehku (ilmassa): vain lyhdyn ympärillä
    const g = c.createRadialGradient(x, ly - 28 + 14, 4, x, ly - 28 + 14, 170 * f);
    g.addColorStop(0, 'rgba(255,214,130,0.5)'); g.addColorStop(0.35, 'rgba(255,200,110,0.18)'); g.addColorStop(1, 'rgba(255,200,110,0)');
    c.fillStyle = g; c.beginPath(); c.arc(x, ly - 28 + 14, 170 * f, 0, 2 * Math.PI); c.fill();
  });
}


// ---------------- raystaslumi (aksentti_A_051): yksi kuorma luisuu raystaalta laattana, hajoaa ilmassa ja pollahtaa hankeen ----------------
// hahmotaso D 1 (talojen taso); kuun valo vasemmalta ylhaalta: vasen/yla vaalea, oikea/ala varjo. Painovoima, ei kovia palloja.
function lumikuorma(K, t, V) {
  const u = t - V.tA051;
  if (u < 0) return;
  K.taso(1.0, (c) => {
    const X0 = 905, X1 = 985, yE = VR - KIVI - 205 + 4, yG = VR + 2, g = 1150, VAL = '#EDF2FB', VARJO = '#AEBBD8', KESKI = '#CBD6EC';
    const poly = (pts, v, a = 1) => { c.globalAlpha = a; c.fillStyle = v; c.beginPath(); pts.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.closePath(); c.fill(); c.globalAlpha = 1; };
    const lahde = (cx, cy, r, a) => { const gr = c.createRadialGradient(cx, cy, 0, cx, cy, r); gr.addColorStop(0, 'rgba(226,236,252,' + a + ')'); gr.addColorStop(1, 'rgba(226,236,252,0)'); c.fillStyle = gr; c.beginPath(); c.arc(cx, cy, r, 0, 2 * Math.PI); c.fill(); };
    const ub = 0.3;
    const yAt = (uu) => yE + 0.5 * g * uu * uu;
    // pehmeä pyöreä lohkare: suljettu kaareva reuna (ei kulmia), valo vasemmalta ylhäältä -> varjo oikealle alas
    const pehmeaReuna = (pts) => { const n = pts.length, mid = (p, q) => [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]; let m0 = mid(pts[n - 1], pts[0]); c.moveTo(m0[0], m0[1]); for (let i = 0; i < n; i++) { const m1 = mid(pts[i], pts[(i + 1) % n]); c.quadraticCurveTo(pts[i][0], pts[i][1], m1[0], m1[1]); } c.closePath(); };
    const pallero = (w, h, pts, ka) => {
      c.fillStyle = VAL; c.beginPath(); pehmeaReuna(pts); c.fill();
      c.save(); c.beginPath(); pehmeaReuna(pts); c.clip();
      const gr = c.createRadialGradient(w * 0.28, h * 0.32, Math.min(w, h) * 0.1, w * 0.1, h * 0.1, Math.max(w, h) * 0.75);
      gr.addColorStop(0, 'rgba(174,187,216,0)'); gr.addColorStop(0.55, 'rgba(174,187,216,' + 0.5 * ka + ')'); gr.addColorStop(1, 'rgba(174,187,216,' + 0.9 * ka + ')');
      c.fillStyle = gr; c.fillRect(-w, -h, 2 * w, 2 * h); c.restore();
    };
    const kuoma = (cx, cy, w, h, rot, sig) => {
      c.save(); c.translate(cx, cy); c.rotate(rot);
      const pts = []; const n = 10;
      for (let i = 0; i < n; i++) { const a = 2 * Math.PI * i / n; pts.push([Math.cos(a) * w / 2 * (0.88 + 0.2 * hash(sig + i)), Math.sin(a) * h / 2 * (0.88 + 0.2 * hash(sig + i * 1.7))]); }
      pallero(w, h, pts, 1);
      c.restore();
    };
    if (u < ub) {
      const y = yAt(u), rot = 0.28 * u * u / (ub * ub), cx = (X0 + X1) / 2 + 6 * u;
      c.save(); c.translate(cx, y); c.rotate(rot);
      const sp = []; for (let i = 0; i < 12; i++) { const a = 2 * Math.PI * i / 12; sp.push([Math.cos(a) * 43 * (0.94 + 0.1 * hash(70 + i)), Math.sin(a) * 11 * (0.9 + 0.2 * hash(80 + i))]); }
      pallero(86, 22, sp, 1);
      c.restore();
    } else {
      const v0 = g * ub, y0 = yAt(ub);
      const N = 6;
      for (let i = 0; i < N; i++) {
        const sg = 10 + i * 3.3, dx = (i - (N - 1) / 2) * 15, vx = (i - (N - 1) / 2) * 34 + 14 * (hash(sg) - 0.5), vy = v0 * (0.85 + 0.25 * hash(sg + 2)), w0 = 28 + 16 * hash(sg + 4), h0 = 16 + 10 * hash(sg + 5);
        const ug = ub + (-vy + Math.sqrt(vy * vy + 2 * g * (yG - y0))) / g;
        const uu = Math.min(u, ug) - ub, cx = (X0 + X1) / 2 + dx + vx * uu, cy = y0 + vy * uu + 0.5 * g * uu * uu;
        const shr = lerp(1, 0.55, clamp(uu / 0.35, 0, 1));
        if (u < ug) {
          const rot = (hash(sg + 6) - 0.5) * 4 * uu + 0.2 * (i - 2.5);
          for (let k = 1; k <= 4; k++) { const ut = Math.max(0, uu - k * 0.045); lahde(cx - vx * (uu - ut) * 0.9, y0 + vy * ut + 0.5 * g * ut * ut - 4 * k, 14 + 3 * k, 0.16 * (1 - k / 5)); }
          kuoma(cx, cy, w0 * shr, h0 * shr, rot, sg);
        } else {
          const q = (u - ug) / 1.0, ex = (X0 + X1) / 2 + dx + vx * (ug - ub);
          if (q < 1) {
            for (let k = 0; k < 3; k++) lahde(ex + (k - 1) * 14 * q + vx * 0.08 * q, yG - 6 - 34 * q * (0.6 + 0.3 * k) - 4 * k, 16 + 44 * q * (0.8 + 0.25 * k), 0.42 * Math.pow(1 - q, 1.5));
            for (let k = 0; k < 5; k++) { const a = hash(sg + k * 3.1) * 2 * Math.PI, sp = 60 + 90 * hash(sg + k), tt = q * 0.9; c.globalAlpha = 0.7 * (1 - q); c.fillStyle = VAL; c.fillRect(ex + Math.cos(a) * sp * tt * 0.7 - 1, yG - 6 - Math.abs(Math.sin(a)) * sp * tt + 0.5 * 300 * tt * tt - 1, 2.4, 2.4); c.globalAlpha = 1; }
          }
          const m = smooth(0, 0.35, u - ug);
          poly([[ex - w0 * 0.6, yG + 4], [ex - w0 * 0.35, yG + 4 - 7 * m * shr], [ex, yG + 4 - 10 * m * shr], [ex + w0 * 0.4, yG + 4 - 6 * m * shr], [ex + w0 * 0.65, yG + 4]], VAL);
          poly([[ex + w0 * 0.1, yG + 4 - 8 * m], [ex + w0 * 0.4, yG + 4 - 6 * m], [ex + w0 * 0.65, yG + 4], [ex + w0 * 0.1, yG + 4]], VARJO, 0.7);
        }
      }
    }
  });
}

// valo lyhdyn luona (13b): lyhty (D 0.97, x 330) on lähin ja vahvin valo valopiirissään; hahmon varjo lankeaa lyhdystä poispäin, pituus kasvaa
// etäisyyden mukaan, lyhdyn puoli saa lämpimän reunan. Valopiirin ulkopuolella kuu (VALO). Vaihto jatkuva etäisyyden funktiona.
const LYHTY_X = 330, LYHTY_KORK = 1.55;   // lyhdyn x (D 0.97) ja liekin korkeus hahmon korkeuksina
const hexRgb = (h) => { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
const sekoitaVari = (a, b, k) => { const p = hexRgb(a), q = hexRgb(b); return `rgb(${Math.round(lerp(p[0], q[0], k))},${Math.round(lerp(p[1], q[1], k))},${Math.round(lerp(p[2], q[2], k))})`; };
function lyhdynValo(K, t, V) {
  const pl = K.nakyma(LYHTY_X, 0, 0.97), ph = K.nakyma(V.xH(t), 0, HAHMO.D);   // ruutupaikat kameran jälkeen
  const dn = (ph[0] - pl[0]) / (HK * ph[2]);                                   // hahmo lyhdyn oikealla (+) / vasemmalla (-), hahmon korkeuksina
  const w = 1 - smooth(0.8, 3.2, Math.abs(dn));                                // valopiirin voimakkuus 0..1
  const sx = clamp(dn / LYHTY_KORK, -1.4, 1.4);                                // varjon vaakasiirtymä per korkeusyksikkö: lyhdystä poispäin
  const sy = 0.1 + 0.22 * Math.max(0, 1 - 2 * Math.abs(sx));                   // suoraan lyhdyn alla varjo lankeaa lähemmäs katsojaa
  const kx = -dn, ky = -(LYHTY_KORK - 0.5), kl = Math.hypot(kx, ky);
  return { w, dn, heitto: [lerp(VALO.heitto[0], sx, w), lerp(VALO.heitto[1], sy, w)],
    kohti: [lerp(VALO.kohti[0], kx / kl, w), lerp(VALO.kohti[1], ky / kl, w)] };
}

// valo jalanjäljen kohdalla (lyhty D 0.97, x 330 lähin ja vahvin valo valopiirissään; muualla kuu): kohti = suunta valoa kohti (ruudun suunta), w = lyhdyn osuus
function jalanValo(K, x) {
  const pl = K.nakyma(LYHTY_X, 0, 0.97), pp = K.nakyma(x, 0, HAHMO.D);
  const dn = (pp[0] - pl[0]) / (HK * pp[2]), w = 1 - smooth(0.8, 3.2, Math.abs(dn));
  const lx = -clamp(dn / 1.2, -1, 1), ly = -0.6, ll = Math.hypot(lx, ly);
  const k = [lerp(VALO.kohti[0], lx / ll, w), lerp(VALO.kohti[1], ly / ll, w)], kl = Math.hypot(k[0], k[1]);
  return { kohti: [k[0] / kl, k[1] / kl], w };
}

// ---------------- lumisade: viisi syvyystasoa, tuuli yhdestä kanavasta (orkesteri_aanekkyys) ----------------
// Vikoja vanhassa (K.lumi): (1) x = a*W + tuuli*v*t, eli tuulen muuttuessa jokaisen hiutaleen paikka hyppäsi (tuuli kerrottuna koko ajalla);
// (2) putoamisnopeus ja huojunta kulkivat äänekkyyden mukaan; (3) vain kaksi tasoa, lähin D 0.7 katosi kun kamera lähestyi (D < zoom);
// (4) hiutaleet eivät reagoineet valoon eivätkä kameran liikkeeseen (ei parallaksia). Nyt: hiutale = (siemen, taso); paikka =
// kiinteä pohja + putoaminen (vakio) + tuulen integraali (inertia) - kameran kuljettu matka x tason parallaksi; sivuhuojunta vaiheella lumiAika.
const LUMITASOT = [
  { r: 4.0, D: 1.5, n: 230, rad: 0.9, vf: 34, tuuli: 0.55, a: 0.55 },        // kaukana, talojen takana: pieniä ja hitaita
  { r: 2.2, D: 1.15, n: 160, rad: 1.3, vf: 52, tuuli: 0.7, a: 0.65 },
  { r: 1.35, D: 0.96, n: 110, rad: 1.9, vf: 78, tuuli: 0.85, a: 0.78, valo: 1 },   // talojen edessä, hahmon takana
  { r: 0.62, dh: 0.6, n: 66, rad: 2.8, vf: 115, tuuli: 1.0, a: 0.85, valo: 1 },    // hahmon edessä
  { r: 0.38, dh: 0.35, n: 24, rad: 5.2, vf: 175, tuuli: 1.15, a: 0.5, valo: 1, pehmea: 1 },   // lähimpänä: isoja, pehmeitä, nopeita
];
const LTILE_W = 2400, LTILE_H = 1400;
function lumiTaulu(V) {   // kameran kuljettu matka ja tuulen integraali (puhtaita t:n funktioita, taulukoitu kerran)
  if (V._lumiT) return V._lumiT;
  const t0 = V.tSis - 4, dt = 1 / 60, n = Math.ceil((V.tLoppu + 1 - t0) / dt);
  const cx = LUMITASOT.map(() => new Float64Array(n + 1)), cy = LUMITASOT.map(() => new Float64Array(n + 1)), wi = new Float64Array(n + 1);
  let prev = kamera(t0, null, V);
  for (let i = 1; i <= n; i++) {
    const t = t0 + i * dt, cm = kamera(t, null, V), s = 1 - 1 / cm.zoom, dh = Math.max(HAHMO.D - s, 0.06);
    LUMITASOT.forEach((L, j) => { const g = Math.min(1 / L.r, 1.8) / dh; cx[j][i] = cx[j][i - 1] + g * (cm.x - prev.x); cy[j][i] = cy[j][i - 1] + g * (cm.y - prev.y); });
    wi[i] = wi[i - 1] + (0.3 + 0.5 * V.taso(t)) * dt;
    prev = cm;
  }
  V._lumiT = { t0, dt, n, cx, cy, wi };
  return V._lumiT;
}
function lumisade(K, t, V) {
  const T = lumiTaulu(V), f = clamp((t - T.t0) / T.dt, 0, T.n - 1e-6), i = Math.floor(f), u = f - i, ip = (a) => a[i] + (a[i + 1] - a[i]) * u;
  const W = ip(T.wi), ph = V.lumiAika.paikka(t);
  // valonlähteet ruutukoordinaateissa: palavat ikkunat (talojen taso D 1) ja etualan lyhty
  const lah = [];
  const pa = V.AT.ikkunat(t), sc1 = K.nakyma(0, 0, 1)[2];
  for (const I of IKKUNAT) { const p = pa[I.id] ? pa[I.id].pala : 0; if (p > 0.02) { const q = K.nakyma(I.x, I.yAla - 46, 1); lah.push([q[0], q[1], p, 210 * sc1, 0]); } }
  { const q = K.nakyma(LYHTY_X, yS(0.97) - 264, 0.97); lah.push([q[0], q[1], 0.95, 230 * q[2], 1]); }
  LUMITASOT.forEach((L, j) => {
    const D = L.dh ? K.s + L.dh * (HAHMO.D - K.s) : L.D;
    if (!K.nakyy(D)) return;
    K.maailma(D, (c) => {
      c.save();
      for (let k = 0; k < L.n; k++) {
        const h1 = hash(k * 1.37 + j * 41.7), h2 = hash(k * 2.91 + j * 13.3 + 5), h3 = hash(k * 4.13 + j * 7.9 + 9), vf = L.vf * (0.8 + 0.4 * h3);
        const sway = (4 + 7 * h3) * Math.sin(1.9 * ph + 6.28 * h1 * 3);
        let x = h1 * LTILE_W + 55 * L.tuuli * W - ip(T.cx[j]) + sway, y = h2 * LTILE_H + vf * t - ip(T.cy[j]);
        x = ((x % LTILE_W) + LTILE_W) % LTILE_W - 240; y = ((y % LTILE_H) + LTILE_H) % LTILE_H - 160;
        if (x < -20 || x > 1940 || y < -20 || y > 1100) continue;
        let b = 0;
        for (const q of lah) { if (q[4] === 0 && !L.valo) continue; const dx = x - q[0], dy = y - q[1], r2 = (dx * dx + dy * dy) / (q[3] * q[3]); if (r2 < 4) b += q[2] * Math.exp(-2.2 * r2); }
        b = Math.min(b, 1);
        const rad = L.rad * (0.7 + 0.6 * h2) * (1 + 0.25 * b), a = Math.min(1, L.a * (0.8 + 0.4 * h1) + 0.4 * b);
        const col = b > 0.02 ? `rgb(${Math.round(lerp(196, 255, b))},${Math.round(lerp(210, 232, b))},${Math.round(lerp(236, 176, b))})` : '#C4D2EC';
        if (L.pehmea) { c.globalAlpha = a * 0.35; c.fillStyle = col; c.beginPath(); c.arc(x, y, rad * 1.9, 0, 6.2832); c.fill(); }
        c.globalAlpha = a; c.fillStyle = col; c.beginPath(); c.arc(x, y, rad, 0, 6.2832); c.fill();
      }
      c.restore();
    });
  });
}

// T3:n oven pinta hahmon IK-koordinaateissa (pään mittoja hahmon origosta; ruutukoordinaateista, joten parallaksi ja kamera huomioitu: kontakti 0 px)
function ovenKohde(K, t, V) {
  const f = V.f42, ph = K.nakyma(V.xH(t), GROUND, HAHMO.D), Hs = (HK / 7.5) * ph[2];
  const slide = s5(f.loppu - 3.3, f.loppu - 1.0, t);                 // käsi liukuu ovea pitkin alas
  const yw = VR - KIVI - 150 * lerp(0.6, 0.34, slide), pd = K.nakyma(lerp(936, 952, slide), yw, 1.0);   // oven lehti: x 913..977, korkeus 150
  return { x: (pd[0] - ph[0]) / Hs, y: (ph[1] - pd[1]) / Hs, ang: lerp(150, 125, slide) };
}

// kortin talon (T4) oven pinta hahmon koordinaateissa (pään mittoja hahmon origosta): kämmenen kohde oven lehdellä, liukuu alas (slide)
function ovi4Kohde(K, t, V) {
  const ph = K.nakyma(V.xH(t), GROUND, HAHMO.D), Hs = (HK / 7.5) * ph[2], sl = V.f.slide(t);
  const pd = K.nakyma(lerp(1376, 1392, sl), VR - KIVI - 150 * lerp(0.3, 0.12, sl), 1.0);
  return [(pd[0] - ph[0]) / Hs, (ph[1] - pd[1]) / Hs];
}

function piirra(K, t, S, V) {
  const cam = kamera(t, S, V);
  lumisade(K, t, V);
  const pulssi = (u, lasku = 0.7) => (u < 0 ? 0 : (1 - Math.exp(-u / 0.05)) * Math.exp(-u / lasku));
  const ovi = smooth(V.tDoor, V.tDoor + 0.9, t) * (1 - smooth(V.tA051 - 0.5, V.tA051, t));
  const T = {
    ikkunat: V.AT.ikkunat(t), liekki: V.lepatus.paikka(t), painuma: {}, ovi, luukku: pulssi(t - V.tA052, 0.5),
    raystas: [],
    lippu: { tuuli: 0.22 + 0.25 * V.sis2(t) * V.taso(t), vaihe: V.lippuV.paikka(t), isku: 0 },
    savu: V.lepatus.paikka(t) * 0.3, tuuli: 0.3 + 0.5 * V.taso(t),
    jaljet: [{ askeleet: V.askeleet.filter((a) => a.t <= t).map((a) => ({ x: a.x, puoli: a.puoli, u: clamp((t - a.t) / 0.15, 0, 1) })), valo: (x) => jalanValo(K, x) }],
    hoyry: { tau: V.tauH(t), voima: V.hoyryVoima(t), pehmea: true },
  };
  const lahi = clamp((cam.zoom - 2.6) / 2.2, 0, 1);
  const w = clamp(0.5 * (0.3 + 0.5 * V.taso(t)) - 0.5 * clamp(V.nopeus(t) / 2.0, 0, 1.2), -1, 1);   // tuuli (sama kanava kuin lumi, lippu, savu: oikealle) miinus kävelyn vastatuuli
  T.hahmo = {
    x: V.xH(t), y: GROUND, D: HAHMO.D, korkeus: HK, suunta: V.dir(t), asento: asento(t, V, S, ovenKohde(K, t, V), ovi4Kohde(K, t, V)),
    kontakti: 0,                                    // ei tummaa ellipsiä jalkojen alle (13b): varjo vain nimetystä valonlähteestä (kuu / lyhty) heittovarjona
    korttiKuva: korttiKuvaKehoon({ valittu: 0, kaydyt: [1, 2, 3, 4, 5, 6, 7], kuluma: 0.7, vari: 'talvi' }),
    tuuli: w, tuuliTukka: w, tuuliHelma: w, tuuliEdesta: 0,
    // valo on looginen: kuu ylhäällä vasemmalla -> kuun viileä valo vasemmalta; ei lämmintä hehkua ilman lähdettä
    savyKohti: [-1, -0.45], savyValo: '#B4C8EE', savyVarjo: '#2C3A6A', savy: lerp(0.2, 0.34, lahi), jako: lerp(0.2, 0.08, lahi),
  };
  // etualan lyhty ja räystäslumi piirretään hahmon taakse (juuri ennen hahmotasoa)
  const taso0 = K.taso;
  const LV = lyhdynValo(K, t, V);
  if (T.hahmo) {
    T.hahmo.savyKohti = LV.kohti; T.hahmo.savyValo = sekoitaVari('#B4C8EE', '#FFC27A', 0.9 * LV.w); T.hahmo.savy += 0.14 * LV.w;
  }
  K.taso = function (D, f) {
    if (D === HAHMO.D) {   // hahmon taso: lyhdyn ja kuun valo etäisyyden mukaan (piirto on lykätty, joten asetus tehdään piirtofunktion sisällä ja palautetaan sen jälkeen)
      taso0.call(K, D, (c, KK) => {
        const v = K.valo, vanha = { kohti: v.kohti, heitto: v.heitto, vari: v.vari, reuna: v.reuna };
        v.kohti = LV.kohti; v.heitto = LV.heitto; v.vari = sekoitaVari(VALO.vari, '#FFCB80', 0.92 * LV.w); v.reuna = lerp(VALO.reuna, 0.9, LV.w);
        try { f(c, KK); } finally { Object.assign(v, vanha); }
      });
    } else taso0.call(K, D, f);
    if (D === JALJET_D) { lyhty(K, t, V); lumikuorma(K, t, V); }   // jälkitason jälkeen: talojen (D 1) päälle, hahmon taakse
  };
  try { piirraKatu(K, t, T); } finally { K.taso = taso0; }
}

function teeV(S) {
  const V = valmistele(S);
  // katseen ja juoksun apufunktiot (tarvitsevat V:n)
  V.ylos = (t) => S.ennakoi(V.valoAjat, t, { ennen: 0.3, jalkeen: 1.0, muoto: 'kosini' }) * (1 - smooth(V.tA051 - 0.2, V.tA051 + 0.2, t)) * (1 - V.juoksu(t));
  V.juoksu = (t) => smooth(1.5, 2.4, V.nopeus(t)) * (1 - smooth(V.tA051 + 0.1, V.tA051 + 0.7, t));
  const kIsk = S.ev.iskut.filter((x) => x >= V.rit.alku + 0.5 && x <= V.f43.alku + 0.1);   // iskut vertailun aikana
  V.vertKatse = (t) => Math.max(S.ennakoi([...kIsk.slice(-3), V.f43.alku + 0.9, V.tA052 - 2.2], t, { ennen: 0.4, jalkeen: 0.9, muoto: 'kosini' }) * smooth(V.f42.loppu, V.f42.loppu + 0.5, t) * (1 - smooth(V.tA052 - 0.3, V.tA052 + 0.2, t)), 0);
  return V;
}
export { teeV };   // mittauskäyttö (nopeusprofiili)

const kortti = teeKortti({
  id: 'k18', otsikko: '6.12. · kello 18', paletti: { tausta: '#0B1022' },
  valo: VALO, horisontti: HOR, vesiraja: VR,
  valmistele: teeV,
  kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
