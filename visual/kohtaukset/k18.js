// k18 "Puutalokatu 6.12." – versio 3 (käsikirjoitus v3 K18, §3.2 korttirituaali, §3.8). Kirjasto: kortti.js + katu.js + kortti_esine.js.
// t14 614,87 -> subito_f_024 672,72. Itsenäisyyspäivän ilta: kaksi kynttilää joka ikkunassa, paitsi kortin talossa (T4, ikkuna Wk).
// HÄN HALUAA löytää kortin talon · TEKEE: katsoo korttia (rituaali: kortti koholla, peukalo kotikuvan valoisaan ikkunaan), kävelee katua
//   ja vertaa korttia taloihin (katse kortista ikkunaan), nopeuttaa ja juoksee avointa ovea kohti, kortin talon ikkunan edessä vertaa
//   korttia ja oikeaa taloa rinnakkain, koputtaa, odottaa, polvistuu portaille ja painaa pään ·
// ESTE: T3:n ovi sulkeutuu juuri ennen häntä (A_051), kortin talon ikkuna on pimeä ja ovi pysyy kiinni · TUNNE: toivo -> epäusko -> suru.
// Kääntymistä ei ole: hän kulkee koko ajan oikealle (ei peilausta). Asu: talvi (huivi). Ei punaista. Kaikki koodilla.
// Käyttö: visual/index.html?kohtaus=k18
//
// ANKKURITAULUKKO (CLAUDE.md 1; kuvan tapahtuma | cue / kanava | aikavakio)
//   -- KERROS 1 PULSSI JA RYTMI --
//   kävely: yksi askel per isku (hidas: askel kahden iskun välein), askelvaihe = kuljettu matka / askelen pituus (jalat eivät liu'u)
//                                                       | S.ev.iskut aksentti_A_050 .. aksentti_A_051 (Hermite-askelkertymä) | hidas 0.5 askelta/isku; nopeutus 4 iskua + 2 iskua; juoksu 2 askelta/isku
//   nopeutus alkaa kun T3:n ovi avautuu                  | kooda_aihe_2.alku (= isku)                   | nopeutus 4 isk., sitten 2 isk.
//   jarrutus oven eteen (askel pysähtyy kontaktiin)       | aksentti_A_051 .. +0.75 s                    | Hermite, vauhti -> 0
//   toinen kävely: askel per isku, hidastuu ritardandossa | fermaatti_042.loppu (isku) .. ritardando_011 | askeleet iskuissa 643.4 .. 647.92, pysähtyy ennen fermaatti_043:a
//   hidas lähestyminen portaille (ei iskuja)              | fermaatti_043.loppu .. aksentti_A_052 - 0.5  | smoothstep, pysähtyy ennen koputusta
//   hengitys (olkapäät, höyry): hengitysaika tau          | AT.tau = kulkee kuten t, pysähtyy hiljaisuus_002–007:ssä | jakso 3.4 s
//   -- KERROS 2 MELODIA (katse / pää) --
//   katse kortista ikkunaan, ikkunapari syttyy             | aksentti_A_050 (W0), aksentti_B (W1–W7, kooda_aihe_1:n 7 voimakkainta) | ennen 0.3 s, jälkeen 1.0 s, kortti nousee mukana
//   hymy kasvaa (toivo)                                    | aksentti_A_050 .. kooda_aihe_2.alku .. +1.5 s | smoothstep
//   ihmetys: ovi sulkeutui, olkapäät kaatuvat taakse       | aksentti_A_051                               | 0.25 s ennen, 1.0 s jälkeen
//   1c: kädet valahtavat, pää painuu                       | fermaatti_042 (alku .. loppu)                | 0.9 s sisään, 1.0 s ulos
//   katse kortista ikkunaan (vertailu), epäusko            | ritardando_011.alku, fermaatti_043           | 1.2 s
//   -- KERROS 3 BASSO / MAA --
//   lumisade ja tuuli, kuusen huojunta                     | orkesteri_aanekkyys S.voima / S.pehmea       | massa 2 kitka 1.5 / 0.4–2.0 s
//   liekkien lepatus                                       | kooda_aihe_2 (väli) x orkesteri_aanekkyys    | lepatusvaihe S.voima
//   katulyhdyn liekki (etualan lyhty)                      | sama lepatusvaihe                            | amplitudi 4 %
//   -- KERROS 4 SOITIN: jouset = lumi, tuuli, lippu (orkesteri_aanekkyys); kayratorvet/pizz: ei omaa tapahtumaa; muut vain pehmeä jatkuva modulaatio
//   -- KERROS 5 PIDETYT JA SISÄÄNTULOT --
//   kortti koholla + peukalo kotikuvan ikkunaan (lähikuva) | pudotus_004 .. aksentti_A_050; tauko_003 liike; aksentti_B_208 painallus | peukalo liukuu 1.1 s tauko_003:ssa
//   kortti laskee, kuva leikkaa kadulle                    | aksentti_A_050                               | lasku 0.8 s päättyy cueen
//   ovi avautuu T3:ssa (toivon merkki)                     | kooda_aihe_2.alku                            | 0.9 s
//   hän pitää korttia koholla, nostaa katseen              | ritardando_011 .. fermaatti_043              | 1.2 s
//   kortti + oikea talo rinnakkain (lähikuva)              | fermaatti_043 (alku .. loppu)                | nousu 0.9 s päättyy A:ään, lasku päättyy loppuun
//   peukalo kortin valoisaan ikkunaan, pimeä ikkuna oikealla | fermaatti_043.alku + 0.2 .. + 1.4          | smoothstep, painallus 0.3 s
//   -- cuet --
//   ensimmäisen ikkunan kaksi kynttilää syttyy             | aksentti_A_050 (W0)                          | 0.5 s (2. liekki viiveellä)
//   kynttiläpari W1..W7 vasemmalta oikealle                | kooda_aihe_1:n 7 voimakkainta aksentti_B:tä  | 0.5 s kukin
//   T3:n ovi sulkeutuu iskussa kiinni; lumi putoaa räystäältä | aksentti_A_051                            | ovi 0.5 s ennen; lumi painovoima 2.2 s
//   hän vaipuu oven eteen: kädet, pää                      | fermaatti_042 .. +0.9 / 1.0 s                | 1c
//   hän nostaa käden koputtamaan T3:n oveen ja jättää sen kesken | fermaatti_042.alku .. loppu - 1.4 s   | nosto 0.9 s, lasku 1.0 s
//   hän koputtaa (nyrkki oveen), postiluukku kolahtaa       | aksentti_A_052                               | 0.3 s vastaliike, 0.35 s jälkeen; luukku 0.5 s
//   polvet maahan / kantapäille / pää alas                  | aksentti_B_237 / _238 / _239                 | 0.7 / 0.7 / 0.9 s
//   käsi painuu oveen (kämmen), liukuu alas                 | aksentti_B_239 + 0.8 s .. hiljaisuus_006.alku + 1.8 s | 1.6 s / 1.8 s
//   lähikuva kasvoista: poski lämmin (naapurin ikkuna) / poski sininen (kuu) | tasanne_pp_002 (alku)  | hidas ajo
//   höyry pysähtyy joka hiljaisuudessa                      | hiljaisuus_002–007 (AT.tau)                  | tau pysähtyy
//   kamera: laaja -> seuraa -> ovi -> lähikuva -> vertailu -> lähikuva -> koputus -> vajoaminen -> lähikuva | aksentti_A_050, kooda_aihe_2.alku, A_051, f_042, ritardando_011, f_043, A_052, B_237..239, tasanne_pp_002 | 0.8–2.2 s smoothstep, zoom logaritmisesti
// Pisin väli ilman hänen tekoaan: noin 3 s (fermaatti_042: käsi koholla, hold, katse korttiin; B_239 .. käsi: hengitys + pää).
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT, kavely, sekoitaAsento, TOIMINNOT } from '../keho.js';
import { ILMEET, sekoita as sekoitaIlme } from '../hahmo.js';
import { piirraKatu, aikataulu, HAHMO, HOR, VR, yS, ASKEL, TALOT } from './katu.js';
import { piirraKorttiEsine, piirraKortinKadet, korttiKuvaKehoon, ruudunKeski, KORTTI_SUHDE } from './kortti_esine.js';

const KORTTI_D = 0.0124;                         // kortin lähikuvataso (ruututaso, kirjasto ohittaa nakyy-tarkistuksen)
const VALO = { kohti: [-0.85, -0.35], vari: '#C9D8F0', varjo: '#2A3560', heitto: [0.5, 0.1], reuna: 0.45, savy: 0.3 };
const X_OVI1 = 925;                              // pysähtymiskohta T3:n oven edessä (kuvan x, syvyys HAHMO.D)
const X_PORTAAT = HAHMO.xPortaat;                // kortin talon portaat (K19 jatkaa tästä)
const PIT = 0.75;                                // jarrutus (s)
const LIIKE_D = HAHMO.D;
const GROUND = yS(HAHMO.D);                      // hahmon jalkojen y
const HK = HAHMO.korkeus;

// monotoninen Hermite-käyrä solmuista (ts, ss, ms = ds/dt); ulkopuolella lineaarinen jatko (ms)
function hermite(ts, ss, ms) {
  const n = ts.length;
  return (t) => {
    if (t <= ts[0]) return ss[0] + ms[0] * (t - ts[0]);
    if (t >= ts[n - 1]) return ss[n - 1] + ms[n - 1] * (t - ts[n - 1]);
    let k = 0; while (t > ts[k + 1]) k++;
    const h = ts[k + 1] - ts[k], u = (t - ts[k]) / h, u2 = u * u, u3 = u2 * u;
    return (2 * u3 - 3 * u2 + 1) * ss[k] + (u3 - 2 * u2 + u) * h * ms[k] + (-2 * u3 + 3 * u2) * ss[k + 1] + (u3 - u2) * h * ms[k + 1];
  };
}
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

function valmistele(S) {
  const c = (id) => S.cue(id), ta = (id) => { const q = c(id); return q.t ?? q.alku; };
  const AT = aikataulu(S);
  const k2 = S.teemaEsiintymat('kooda_aihe').find((e) => e.id === 'kooda_aihe_2');
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const sis2 = (t) => smooth(k2.alku - 0.5, k2.alku + 0.5, t) * (1 - smooth(k2.loppu - 0.5, k2.loppu + 1.5, t));
  const lepatus = S.voima((t) => 0.4 + 2.5 * sis2(t) * (0.3 + A(t)), { massa: 0.5, kitka: 1 });
  const lippuV = S.voima((t) => 0.3 + 1.2 * sis2(t) + A(t), { massa: 1, kitka: 1 });
  const lumiAika = S.voima((t) => 0.3 + 1.2 * A(t), { massa: 2, kitka: 1.5 });
  const tuuliV = S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 });
  const taso = S.pehmea('orkesteri_aanekkyys', 0.4, 2.0);
  const f42 = c('fermaatti_042'), f43 = c('fermaatti_043'), rit = c('ritardando_011'), tauko = c('tauko_003');
  const tB208 = ta('aksentti_B_208'), h6 = c('hiljaisuus_006');
  const V = {
    AT, k2, A, sis2, lepatus, lippuV, lumiAika, tuuliV, taso, f42, f43, rit, tauko, tB208, h6,
    tA: ta('pudotus_004'), tSis: ta('aksentti_A_050'), tA051: ta('aksentti_A_051'), tA052: ta('aksentti_A_052'),
    tB1: ta('aksentti_B_237'), tB2: ta('aksentti_B_238'), tB3: ta('aksentti_B_239'), tPP: ta('tasanne_pp_002'), tLoppu: ta('subito_f_024'),
    tDoor: k2.alku,
  };
  // ---------- kävely 1: yksi askel per isku ----------
  const bi = S.ev.iskut.filter((x) => x >= V.tSis - 0.2 && x <= V.tA051 + 0.2);
  const kA = bi.length - 1;
  const rr = (k) => {   // askelta per isku
    const u = kA - k;
    if (u >= 9) return 0.5;
    if (u >= 5) return lerp(0.5, 1, smooth(0, 1, (9 - u) / 4));
    if (u >= 3) return 1;
    if (u >= 1) return lerp(1, 2, smooth(0, 1, (3 - u) / 2));
    return 2;
  };
  const s1 = [0];
  for (let k = 0; k < kA; k++) { let a = 0; for (let j = 0; j < 20; j++) a += rr(k + (j + 0.5) / 20) / 20; s1.push(s1[k] + a); }
  const ts = bi.slice(), ss = s1.slice(), ms = bi.map((x, k) => rr(k) / (k === 0 ? bi[1] - bi[0] : k === kA ? bi[kA] - bi[kA - 1] : (bi[k + 1] - bi[k - 1]) / 2));
  ts.push(bi[kA] + PIT); ss.push(s1[kA] + 1.0); ms.push(0);
  const fs1 = hermite(ts, ss, ms);
  const sStop = ss[ss.length - 1];
  const X0 = X_OVI1 - sStop * ASKEL;
  // ---------- kävely 2: iskuissa, hidastuu; pysähtyy ennen fermaatti_043:a ----------
  const b2 = S.ev.iskut.filter((x) => x >= f42.loppu - 0.02 && x <= f43.alku + 0.02);   // 643.4, 644.86, 646.42, 647.92, 649.52, 651.26
  const fs2raw = hermite([b2[0], b2[1], b2[2], b2[3], b2[4]], [0, 1, 2, 3, 3.2], [0.0, 0.62, 0.58, 0.3, 0]);
  const fs2 = (t) => (t <= b2[0] ? 0 : fs2raw(t));
  // ---------- kävely 3: portaille (ei iskuja), smoothstep ----------
  const tF0 = f43.loppu, tF1 = V.tA052 - 0.5;
  const sF = (X_PORTAAT - (X_OVI1 + 3.2 * ASKEL)) / ASKEL;
  const sTot = (t) => fs1(t) + fs2(t) + sF * smooth(tF0, tF1, t);
  V.X0 = X0; V.sTot = sTot;
  V.X = (t) => X0 + ASKEL * sTot(t);
  V.nopeus = (t) => (sTot(t + 0.04) - sTot(t - 0.04)) / 0.08;      // askelta / s
  V.kA = kA; V.bi = bi;
  // ikkunoiden syttymishetket (katseen ankkurit)
  V.valoAjat = ['W0', 'W1', 'W2', 'W3', 'W4', 'W5', 'W6', 'W7'].map((id) => AT.syttyy[id]);
  // kortin lähikuva: vertailu (fermaatti_043)
  V.v0 = f43.alku - 0.9; V.v1 = f43.loppu;
  return V;
}

// ---------------- asento ----------------
const KP = TOIMINNOT.kortti(1);
const kynsi = (v) => v;
function nostoK(t, V) {   // kortti kädessä: -1 alhaalla vyötäröllä .. 0 rinnalla .. 1 silmien korkeudella
  const ylos = V.ylos(t);
  let l = 0.1 + 0.55 * ylos;
  l = lerp(l, 0.05, V.juoksu(t));                                         // juoksussa kortti lähellä vartaloa
  l = lerp(l, -1, smooth(V.tA051 - 0.1, V.tA051 + 0.9, t));               // ovi sulkeutui: käsi laskee
  l = lerp(l, 0.15, smooth(V.f42.loppu + 0.3, V.f42.loppu + 2.3, t));      // uusi toivo: kortti taas rinnalle
  l = lerp(l, 0.95, smooth(V.rit.alku + 1.0, V.rit.alku + 2.2, t));        // ritardando: kortti koholla, vertailu
  l = lerp(l, 0.1, smooth(V.f43.loppu, V.f43.loppu + 1.4, t));            // vertailu ohi
  l = lerp(l, -1, smooth(V.f43.loppu + 3.0, V.f43.loppu + 5.0, t));       // kortti alas, käsi vapaa koputukseen
  return l;
}
function asento(t, V, S) {
  const x = V.X(t), v = V.nopeus(t);
  const liike = smooth(0.05, 0.6, v);
  const cyc = (x - V.X0) / (2 * ASKEL);
  const walk = sekoitaAsento(ASENNOT.seisoo, kavely(cyc), liike);
  const jog = V.juoksu(t);
  const lift = nostoK(t, V);
  // kortti lähikädessä (IK), muu keho kävelystä
  const kp = { ...KP, ikE: [KP.ikE[0] + 0.15 * lift - 0.25 * jog, KP.ikE[1] + (lift > 0 ? 1.0 : 1.7) * lift, 160 - 14 * lift, 1] };
  let a = sekoitaAsento(walk, kp, 1);
  for (const k of ['lx', 'ly', 'lk', 'jE', 'jT', 'zT', 'zE', 'vT', 'kT']) a[k] = walk[k];
  a.kortti = 1; a.korttiKulma = 26 + 10 * lift;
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
  // T3: käsi koholla koputtamaan, jää kesken (fermaatti_042)
  const f = V.f42;
  const ovi = smooth(f.alku - 0.2, f.alku + 0.7, t) * (1 - smooth(f.loppu - 1.5, f.loppu - 0.6, t));
  // T4: koputus
  const valmis = smooth(V.tA052 - 1.5, V.tA052 - 0.7, t);
  const rap = S.ennakoi([V.tA052], t, { ennen: 0.3, jalkeen: 0.35, muoto: 'kosini' });
  const pito = smooth(V.tA052 + 0.35, V.tA052 + 0.7, t);
  let olka = lerp(walk.vT[0], 80, ovi), kyn = lerp(walk.vT[1], 34 + 6 * Math.sin(2 * Math.PI * smooth(f.alku + 0.7, f.alku + 2.4, t)), ovi), ran = lerp(walk.vT[2], 0, ovi);
  olka = lerp(olka, lerp(66, 90, rap), valmis); kyn = lerp(kyn, lerp(80, 6, rap), valmis); ran = lerp(ran, 0, valmis);
  a.vT = [olka, kyn, ran];
  a.kT = lerp(walk.kT, 1, Math.max(ovi, valmis));
  a.s1 += 6 * rap + 4 * pito * valmis;
  a.paa += 6 * rap - 4 * pito * (1 - smooth(V.tB1, V.tB1 + 0.5, t));
  // 1c: kädet valahtavat, pää painuu (fermaatti_042)
  const sad = smooth(f.alku + 1.5, f.alku + 2.4, t) * (1 - smooth(f.loppu - 0.2, f.loppu + 0.8, t));
  if (sad > 0) { a.lasku = 0.9 * sad; }
  // vajoaminen: polvet, kantapäät, pää alas (B_237 / 238 / 239); lopussa sama asento kuin K19:n alku
  const p1 = smooth(V.tB1, V.tB1 + 0.7, t), p2 = smooth(V.tB2, V.tB2 + 0.7, t), p3 = smooth(V.tB3, V.tB3 + 0.9, t);
  if (p1 > 0) a = sekoitaAsento(a, ASENNOT.polvillaan, p1);
  if (p2 > 0) a = sekoitaAsento(a, ASENNOT.kantapailla, p2);
  if (p3 > 0) a = sekoitaAsento(a, sekoitaAsento(ASENNOT.kantapailla, ASENNOT.kumartuu, 0.28), p3);
  a.kortti = t < V.tB3 + 0.9 ? 1 : 0;
  // kämmen oveen (B_239 + 0.8 s), liukuu alas (hiljaisuus_006)
  const kasi = smooth(V.tB3 + 0.8, V.tB3 + 2.4, t) * (1 - smooth(V.h6.alku, V.h6.alku + 1.8, t));
  if (kasi > 0) {
    a.ikT = [0, 0, 0, 0];
    a.vT = [lerp(a.vT[0], 112, kasi), lerp(a.vT[1], 8, kasi), lerp(a.vT[2], 0, kasi)];
    a.kT = lerp(a.kT ?? 1, 4, kasi);
    a.ikT = [0, 0, 0, 0];
  }
  // hengitys (hengitysaika tau: pysähtyy hiljaisuuksissa)
  const ta = V.AT.tau(t), hen = 0.5 - 0.5 * Math.cos(2 * Math.PI * ta / 3.4);
  a.s2 += 2.2 * hen * smooth(V.f43.loppu, V.f43.loppu + 2, t); a.paa -= 1.0 * hen * p3;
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

// pään likimääräinen paikka kameraa varten (kuvan koordinaatit): seisten / polvillaan / kantapäillä
function paaP(t, V) {
  const x = V.X(t);
  const p1 = smooth(V.tB1, V.tB1 + 0.7, t), p2 = smooth(V.tB2, V.tB2 + 0.7, t), p3 = smooth(V.tB3, V.tB3 + 0.9, t);
  const k = lerp(lerp(lerp(lerp(0.88, 0.86, V.ylos(t)), 0.6, p1), 0.47, p2), 0.42, p3);
  return [x + HK * 0.05, GROUND - HK * k + 8];
}
const heroP = (x, y, D = LIIKE_D) => [960 + (x - 960) * D, 540 + (y - 540) * D];   // piste, joka keskittää hahmotason pisteen (x, y)

function kamera(t, S, V) {
  const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
  const hx = 0.5 * (V.X(t - 0.5) + V.X(t - 1.0));
  const [phx, phy] = paaP(t, V);
  const keskus = (x, y) => heroP(x, y);
  const hp = (dx = 0, dy = 0) => { const [xx, yy] = keskus(phx + dx, phy + dy); return [xx, yy]; };
  const shots = [
    { t0: 0, t1: 0, f: () => { const e = smooth(V.tSis, V.tDoor - 1.5, t); return { z: lz(1.0, 1.06, e), x: lerp(868, 1000, e), y: 540 }; } },
    // seuraa: kamera hänen rinnallaan (hx hänen edellään viiveellä), lähemmäs ovea
    { t0: V.tDoor, t1: V.tA051 + 0.3, f: () => { const [x, y] = keskus(hx + 140, GROUND - HK * 0.55); return { z: 2.0, x, y }; } },
    // ovi sulkeutuu, käsi koholla, 1c: puolikuva ja ovi
    { t0: V.tA051 + 0.3, t1: V.f42.alku + 0.4, f: () => { const [x, y] = keskus(V.X(t) + 55, GROUND - HK * 0.5); return { z: 2.5, x, y }; } },
    // seuraa kävelyä T4:lle
    { t0: V.f42.loppu - 0.4, t1: V.f42.loppu + 1.6, f: () => { const [x, y] = keskus(hx + 130, GROUND - HK * 0.55); return { z: 2.1, x, y }; } },
    // lähikuva kasvoista: katse kortista ikkunaan (ritardando)
    { t0: V.rit.alku + 0.5, t1: V.rit.alku + 2.3, f: () => { const [x, y] = hp(8, 3); return { z: 4.6, x, y }; } },
    // kortti ja oikea talo rinnakkain (hahmo piilossa, kortti kuvan vasemmalla puolella)
    { t0: V.v0 - 0.1, t1: V.v0 + 1.0, f: () => ({ z: 1.5, x: 962, y: 650 }) },
    // lähikuva: epäusko hänen kulkiessaan portaille
    { t0: V.f43.loppu - 0.9, t1: V.f43.loppu + 1.4, f: () => { const [x, y] = hp(10, 2); return { z: 4.8, x, y }; } },
    // puolikuva: koputus
    { t0: V.tA052 - 2.2, t1: V.tA052 - 0.5, f: () => { const [x, y] = keskus(V.X(t) + 38, GROUND - HK * 0.55); return { z: 2.8, x, y }; } },
    // vajoaminen: kamera laskee mukana
    { t0: V.tB1 - 0.2, t1: V.tB3, f: () => { const [x, y] = keskus(V.X(t) + 10, GROUND - HK * lerp(0.5, 0.32, smooth(V.tB1, V.tB3, t))); return { z: 3.4, x, y }; } },
    // lähikuva kasvoista
    { t0: V.tB3 + 0.4, t1: V.tPP + 0.5, f: () => { const [x, y] = hp(2, 4); return { z: lz(6.2, 6.7, smooth(V.tPP, V.tLoppu, t)), x, y }; } },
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
  K.taso(0.78, (c) => {
    const x = 330, y0 = yS(0.78) + 6, h = 330, f = 1 + 0.04 * Math.sin(V.lepatus.paikka(t) * 5.3) + 0.02 * Math.sin(V.lepatus.paikka(t) * 11.7);
    // lämmin valolätäkkö lumella (lähde: lyhty)
    c.globalAlpha = 0.28 * f; c.fillStyle = '#F0B766'; c.beginPath(); c.ellipse(x + 20, y0 + 18, 190, 26, 0, 0, 2 * Math.PI); c.fill();
    c.globalAlpha = 0.2 * f; c.beginPath(); c.ellipse(x + 20, y0 + 18, 120, 15, 0, 0, 2 * Math.PI); c.fill(); c.globalAlpha = 1;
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

// ---------------- kortti ja oikea talo rinnakkain (ruututaso) ----------------
function vertailu(K, t, V, S) {
  const env = smooth(V.v0, V.v0 + 0.9, t) * (1 - smooth(V.v1 - 0.85, V.v1, t));
  if (env <= 0) return;
  if (!K._korttiPatch) { const n0 = K.nakyy; K.nakyy = (D) => D === KORTTI_D || n0(D); K._korttiPatch = true; }
  K.maailma(KORTTI_D, (c) => {
    const el = V.tuuliV.paikka(t), W = 860, Hk = W / KORTTI_SUHDE;
    const o = { x: 560 + 5 * Math.sin(el * 2), y: 620 + (1 - env) * 780 + 3 * Math.sin(el * 1.6 + 1), leveys: W, kulma: -0.012 + 0.006 * Math.sin(el * 1.4),
      valittu: 0, kaydyt: [1, 2, 3, 4, 5, 6, 7], kuluma: 0.7, puristus: 0, vari: 'talvi' };
    piirraKortinKadet(c, { ...o, vaihe: 'taka' });
    piirraKorttiEsine(c, { ...o, kuluma: 0 });
    c.save(); c.translate(o.x, o.y); c.rotate(o.kulma); c.beginPath(); c.roundRect(-W / 2, -Hk / 2, W, Hk, W * 0.012); c.clip();
    piirraKorttiEsine(c, { ...o, x: 0, y: 0, kulma: 0 }); c.restore();   // kuluma ja huurre vain kortin sisällä
    // vasen peukalo levossa kirjaston piirtäjällä (oikea puoli leikataan pois); oikea peukalo osoittaa kotikuvan valoisaa ikkunaa
    c.save(); c.beginPath(); c.rect(o.x - 8000, -4000, 8000, 8000); c.clip(); piirraKortinKadet(c, { ...o, vaihe: 'etu' }); c.restore();
    const e = smooth(V.f43.alku + 0.2, V.f43.alku + 1.4, t), puri = smooth(V.f43.alku + 1.5, V.f43.alku + 1.8, t) * (1 - smooth(V.f43.alku + 1.8, V.f43.alku + 2.3, t));
    const j7 = ruudunKeski(7, W), j0 = ruudunKeski(0, W);
    const ikk = [j0[0] + 0.0374 * W, j0[1] + 0.0756 * Hk];                // kotikuvan valoisa ikkuna (kortin koordinaatit)
    const maali = [ikk[0] + W * 0.04, ikk[1] + Hk * 0.14];                // peukalon kärki ikkunan alapuolelle
    const j = [lerp(j7[0], maali[0], e), lerp(j7[1], maali[1], e)];
    c.save(); c.translate(o.x, o.y); c.rotate(o.kulma);
    const s = 1, ry = Hk * 0.30, bx = s * (W / 2 + W * 0.012), by = ry + Hk * 0.14, pu = puri * W * 0.012;
    const px = j[0] - s * pu, py = j[1] - pu * 0.5, dx = px - bx, dy = py - by, len = Math.hypot(dx, dy), nx = -dy / len, ny = dx / len, w0 = W * 0.052;
    const IHO = '#E7B592', IHO_V = '#C48E6D';
    c.fillStyle = 'rgba(20,14,24,0.22)'; c.beginPath(); c.moveTo(bx + nx * w0 + 4, by + ny * w0 + 5); c.lineTo(px + nx * w0 * 0.6 + 4, py + ny * w0 * 0.6 + 5); c.lineTo(px - nx * w0 * 0.6 + 4, py - ny * w0 * 0.6 + 5); c.lineTo(bx - nx * w0 + 4, by - ny * w0 + 5); c.fill();
    c.fillStyle = IHO_V; c.beginPath(); c.moveTo(bx + nx * w0, by + ny * w0); c.lineTo(px + nx * w0 * 0.62, py + ny * w0 * 0.62); c.arc(px, py, w0 * 0.62, Math.atan2(ny, nx), Math.atan2(ny, nx) + Math.PI, true); c.lineTo(bx - nx * w0, by - ny * w0); c.closePath(); c.fill();
    c.fillStyle = IHO; c.beginPath(); c.moveTo(bx + nx * w0 * 0.7, by + ny * w0 * 0.7); c.lineTo(px + nx * w0 * 0.4, py + ny * w0 * 0.4); c.arc(px - dx / len, py - dy / len, w0 * 0.42, Math.atan2(ny, nx), Math.atan2(ny, nx) + Math.PI, true); c.lineTo(bx - nx * w0 * 0.7, by - ny * w0 * 0.7); c.closePath(); c.fill();
    c.fillStyle = '#F6DCC8'; c.beginPath(); c.ellipse(px + dx / len * w0 * 0.1, py + dy / len * w0 * 0.1, w0 * 0.34, w0 * 0.26, Math.atan2(dy, dx), 0, 2 * Math.PI); c.fill();
    c.restore();
  });
}

// ---------------- rituaali 1: lähikuva käsistä ja kortista (kortti koholla, peukalo kotikuvan ikkunaan) ----------------
function rituaali(K, t, V) {
  const env = 1 - smooth(V.tSis - 0.8, V.tSis, t);
  if (env <= 0) return;
  if (!K._korttiPatch) { const n0 = K.nakyy; K.nakyy = (D) => D === KORTTI_D || n0(D); K._korttiPatch = true; }
  K.maailma(KORTTI_D, (c) => {
    const el = V.tuuliV.paikka(t), W = 1000, Hk = W / KORTTI_SUHDE;
    const o = { x: 1000 + 5 * Math.sin(el * 2), y: 600 + (1 - env) * 780 + 3 * Math.sin(el * 1.6 + 1), leveys: W, kulma: 0.012 + 0.006 * Math.sin(el * 1.4),
      valittu: 0, kaydyt: [1, 2, 3, 4, 5, 6, 7], kuluma: 0.7, puristus: 0, vari: 'talvi' };
    piirraKortinKadet(c, { ...o, vaihe: 'taka' });
    piirraKorttiEsine(c, { ...o, kuluma: 0 });
    c.save(); c.translate(o.x, o.y); c.rotate(o.kulma); c.beginPath(); c.roundRect(-W / 2, -Hk / 2, W, Hk, W * 0.012); c.clip();
    piirraKorttiEsine(c, { ...o, x: 0, y: 0, kulma: 0 }); c.restore();
    c.save(); c.beginPath(); c.rect(o.x - 8000, -4000, 8000, 8000); c.clip(); piirraKortinKadet(c, { ...o, vaihe: 'etu' }); c.restore();
    // oikea peukalo: ruudusta 7 (tauko_003: liike jatkuu kitkalla) kotikuvan valoisan ikkunan alle; painallus aksentti_B_208:ssa
    const e = smooth(V.tauko.alku + 0.3, V.tauko.alku + 1.4, t), puri = smooth(V.tB208 - 0.1, V.tB208 + 0.15, t) * (1 - smooth(V.tB208 + 0.15, V.tB208 + 0.6, t));
    const j7 = ruudunKeski(7, W), j0 = ruudunKeski(0, W);
    const ikk = [j0[0] + 0.0374 * W, j0[1] + 0.0756 * Hk];
    const maali = [ikk[0] + W * 0.04, ikk[1] + Hk * 0.14];
    const j = [lerp(j7[0], maali[0], e), lerp(j7[1], maali[1], e)];
    c.save(); c.translate(o.x, o.y); c.rotate(o.kulma);
    const s = 1, ry = Hk * 0.30, bx = s * (W / 2 + W * 0.012), by = ry + Hk * 0.14, pu = puri * W * 0.012;
    const px = j[0] - s * pu, py = j[1] - pu * 0.5, dx = px - bx, dy = py - by, len = Math.hypot(dx, dy), nx = -dy / len, ny = dx / len, w0 = W * 0.052;
    const IHO = '#E7B592', IHO_V = '#C48E6D';
    c.fillStyle = 'rgba(20,14,24,0.22)'; c.beginPath(); c.moveTo(bx + nx * w0 + 4, by + ny * w0 + 5); c.lineTo(px + nx * w0 * 0.6 + 4, py + ny * w0 * 0.6 + 5); c.lineTo(px - nx * w0 * 0.6 + 4, py - ny * w0 * 0.6 + 5); c.lineTo(bx - nx * w0 + 4, by - ny * w0 + 5); c.fill();
    c.fillStyle = IHO_V; c.beginPath(); c.moveTo(bx + nx * w0, by + ny * w0); c.lineTo(px + nx * w0 * 0.62, py + ny * w0 * 0.62); c.arc(px, py, w0 * 0.62, Math.atan2(ny, nx), Math.atan2(ny, nx) + Math.PI, true); c.lineTo(bx - nx * w0, by - ny * w0); c.closePath(); c.fill();
    c.fillStyle = IHO; c.beginPath(); c.moveTo(bx + nx * w0 * 0.7, by + ny * w0 * 0.7); c.lineTo(px + nx * w0 * 0.4, py + ny * w0 * 0.4); c.arc(px - dx / len, py - dy / len, w0 * 0.42, Math.atan2(ny, nx), Math.atan2(ny, nx) + Math.PI, true); c.lineTo(bx - nx * w0 * 0.7, by - ny * w0 * 0.7); c.closePath(); c.fill();
    c.fillStyle = '#F6DCC8'; c.beginPath(); c.ellipse(px + dx / len * w0 * 0.1, py + dy / len * w0 * 0.1, w0 * 0.34, w0 * 0.26, Math.atan2(dy, dx), 0, 2 * Math.PI); c.fill();
    c.restore();
  });
}

function piirra(K, t, S, V) {
  const cam = kamera(t, S, V);
  const pulssi = (u, lasku = 0.7) => (u < 0 ? 0 : (1 - Math.exp(-u / 0.05)) * Math.exp(-u / lasku));
  const piilossa = (t >= V.v0 + 0.45 && t < V.v1 - 0.4) || t < V.tSis - 0.4;   // lähikuva: kortti peittää / hahmo ei kuvassa
  const ovi = smooth(V.tDoor, V.tDoor + 0.9, t) * (1 - smooth(V.tA051 - 0.5, V.tA051, t));
  const T = {
    ikkunat: V.AT.ikkunat(t), liekki: V.lepatus.paikka(t), painuma: {}, ovi, luukku: pulssi(t - V.tA052, 0.5),
    raystas: [{ talo: 'T3', u: t - V.tA051, x0: 905, x1: 985, n: 22 }],
    lippu: { tuuli: 0.22 + 0.25 * V.sis2(t) * V.taso(t), vaihe: V.lippuV.paikka(t), isku: 0 },
    savu: V.lepatus.paikka(t) * 0.3, tuuli: 0.3 + 0.5 * V.taso(t),
    lumisade: { t: V.lumiAika.paikka(t), tuuli: 0.2 + 0.8 * V.taso(t) },
    jaljet: [{ x0: V.X0, x1: V.X(t) - 20 }],
    hoyry: { tau: V.AT.tau(t), voima: 0.9, pehmea: true },
  };
  const lahi = clamp((cam.zoom - 2.6) / 2.2, 0, 1);
  const w = -(0.15 + 0.3 * V.taso(t));
  if (!piilossa) T.hahmo = {
    x: V.X(t), y: GROUND, D: HAHMO.D, korkeus: HK, suunta: 1, asento: asento(t, V, S),
    korttiKuva: korttiKuvaKehoon({ valittu: 0, kaydyt: [1, 2, 3, 4, 5, 6, 7], kuluma: 0.7, vari: 'talvi' }),
    tuuli: w, tuuliTukka: w, tuuliHelma: w, tuuliEdesta: 0,
    savyKohti: [1, -0.15], savyValo: '#FFB45E', savyVarjo: '#34477F', savy: lerp(0.22, 0.5, lahi), jako: lerp(0.15, 0.05, lahi),
  };
  piirraKatu(K, t, T);
  lyhty(K, t, V);
  vertailu(K, t, V, S);
  rituaali(K, t, V);
}

const kortti = teeKortti({
  id: 'k18', otsikko: '6.12. · kello 18', paletti: { tausta: '#0B1022' },
  valo: VALO, horisontti: HOR, vesiraja: VR,
  valmistele(S) {
    const V = valmistele(S);
    // katseen ja juoksun apufunktiot (tarvitsevat V:n)
    V.ylos = (t) => S.ennakoi(V.valoAjat, t, { ennen: 0.3, jalkeen: 1.0, muoto: 'kosini' }) * (1 - smooth(V.tA051 - 0.2, V.tA051 + 0.2, t)) * (1 - V.juoksu(t));
    V.juoksu = (t) => smooth(1.5, 2.4, V.nopeus(t)) * (1 - smooth(V.tA051 + 0.1, V.tA051 + 0.7, t));
    V.vertKatse = (t) => Math.max(S.ennakoi([V.rit.alku + 2.0, V.f43.alku + 1.5, V.tA052 - 2.2], t, { ennen: 0.5, jalkeen: 1.3, muoto: 'kosini' }) * smooth(V.f42.loppu, V.f42.loppu + 0.5, t) * (1 - smooth(V.tA052 - 0.3, V.tA052 + 0.2, t)), 0);
    return V;
  },
  kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
