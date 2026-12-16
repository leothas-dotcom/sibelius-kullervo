// k18 "Puutalokatu 6.12." – versio 6 (käsikirjoitus §9.3 K18, Nikon palaute P64). Kirjasto: kortti.js + katu.js + kortti_esine.js.
// t14 614,87 -> subito_f_024 672,72. Itsenäisyyspäivän ilta: kaksi kynttilää joka ikkunassa, paitsi kortin talossa (T4, ikkuna Wk) – se on AINOA pimeä.
// HÄN HALUAA löytää kortin talon · TEKEE: kävelee kotiin päin kortti lähikädessä rinnan korkeudella, katse korttiin ja taloon vuorotellen melodian
//   fraasien mukaan, pysähtyy T4:n eteen, nousee portaat askelin, kämmen oveen, odottaa ja kuuntelee, istuutuu portaalle ja painaa pään käsiin ·
// ESTE: talo on pimeä (ei valoa, ei savua, koskematon lumi portailla): kukaan ei ole kotona · TUNNE: toivo -> epäusko -> suru.
// Ovia ei sulje kukaan. Hän katsoo koko ajan oikealle (ei peilausta). Asu: talvi (huivi). Ei punaista. Kaikki koodilla.
// Valo (13b): kuu vasemmalta ylhäältä; etualan katulyhty on lähin ja vahvin valo valopiirissään (varjo lyhdystä poispäin), muualla kuu.
// Käyttö: visual/index.html?kohtaus=k18
//
// ANKKURITAULUKKO (näkyvä asia | cue / kanava | aikavakio)
//   askeleet kadulla (jalan kontakti = isku, askelpituus vakio ASKEL)  | S.ev.iskut 617,5 .. aksentti_A_051 (virtuaaliset iskut ennen A_050:tä) | tasainen; viimeinen askel hidastuu pysähdykseen
//   tahti nopeutuu (2 askelta/isku)                                    | kooda_aihe_2.alku .. +3 s                                    | tasainen, box 0,24 s
//   pysähtyy T4:n eteen; lumi valuu T4:n räystäältä                    | aksentti_A_051                                               | painovoima 2,2 s, pöllähdys maahan
//   ihmetys, olkapäät taakse                                           | aksentti_A_051 (-0,25 .. +1,0 s)                             | kosini
//   katse kortti <-> talo / ovi                                        | fraasi_alku_140..148, 150..154 (vuorotellen)                  | 0,7 s smoothstep
//   ikkunapari syttyy W0..W7 (hymy kasvaa)                             | aksentti_A_050, kooda_aihe_1:n 7 voimakkainta aksentti_B       | 0,5 s
//   4 askelta portaiden juurelle                                       | iskut fermaatti_042:n jälkeen (644,86 .. 649,52)              | 0,8 s askel ennen kontaktia
//   portaiden 3 askelta (jokainen nostaa juurta 9 px)                  | iskut 651,26 / 654,34 ja aksentti_B_235                       | 0,8 s
//   kämmen oveen (kammenPintaan, pystypinta)                           | kontakti täsmälleen aksentti_A_052 (ramppi -1,0 s)            | loppuhidastus; postiluukun läppä + A_052 pulssi
//   pää kallistuu ovea kohti (kuuntelee)                               | aksentti_B_237                                                | 1,0 s
//   kämmen valuu alas ovea pitkin ja irtoaa                            | aksentti_B_239 .. tasanne_pp_002                              | 3 s
//   istuutuu portaalle yhtenä liikkeenä, jalat kadulle                 | hiljaisuus_002.alku .. hiljaisuus_004.loppu                   | smoothstep 2,1 s
//   kortti povitaskuun (korttiTaskuun)                                 | hiljaisuus_005.alku .. hiljaisuus_006.alku + 0,9 s            | 1,7 s
//   pää painuu alas = ISTUU (K19:n alku)                             | hiljaisuus_006.loppu .. hiljaisuus_007.alku + 0,4             | 0,7 s
//   höyry pysähtyy joka hiljaisuudessa, lopussa hidastuu               | hiljaisuus_002–007 (AT.tau), aksentti_B_239 -> tasanne_pp_002  | hengitysaika
//   lumi, tuuli, lippu, savu, liekit                                   | orkesteri_aanekkyys (S.pehmea / S.voima)                       | integraali, 0,4–2,0 s
//   jalanjälki syntyy jalan osuessa maahan (ei portailla)              | askelvaihe = kokonaisluku                                      | painuma 0,15 s
//   hiutaleet kirkastuvat ikkunoiden ja lyhdyn keilassa                | ikkunoiden syttyminen, lyhdyn liekki                           | etäisyys (Gauss)
//   kamera: seuraa -> pysähdys -> portaat (puolikuva) -> istuutuminen -> lähikuva | A_051, fermaatti_042.loppu, tasanne_pp_002, hiljaisuus_006 | 0,8–2,2 s smoothstep
// Pisin väli ilman hänen tekoaan: noin 3 s (fermaatti_042: seisoo, katse vaihtuu fraasissa).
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


const RISE = 9;                                  // yhden portaan korkeus hahmotasossa (px); kolme porrasta = 27 (jalat 800 = kynnys)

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
    tB237: ta('aksentti_B_237'), tB3: ta('aksentti_B_239'), tPP: ta('tasanne_pp_002'), tLoppu: ta('subito_f_024'),
    tDoor: k2.alku, tB235: ta('aksentti_B_235'),
    h2: c('hiljaisuus_002'), h3: c('hiljaisuus_003'), h4: c('hiljaisuus_004'), h5: c('hiljaisuus_005'), h7: c('hiljaisuus_007'),
  };
  // ---------- kävely: yksi askel per iskut-isku; kontaktihetket = iskut, askelpituus = kuljettu matka ----------
  // W1 kadulla (virtuaaliset iskut ennen aksentti_A_050:tä samalla iskuvälillä) -> pysähdys aksentti_A_051:ssä kortin talon (T4) eteen;
  // W2 neljä askelta portaiden juurelle (iskut fermaatti_042:n jälkeen); portaat: kolme askelta (iskut ja aksentti_B_235), jokainen nostaa juurta RISE.
  const X_STOP = X_PORTAAT - 4 * ASKEL;
  const beats = S.ev.iskut.filter((x) => x >= V.tSis - 0.2 && x < V.tA051 - 0.2);
  const Tb = (beats[beats.length - 1] - beats[0]) / (beats.length - 1);
  const ct = [];                                                            // W1:n kontaktiajat: yksi per isku; kooda_aihe_2:n alusta kolme iskua kaksi askelta per isku (tahti nopeutuu)
  for (let u = beats[0] - Tb; u > V.tA - 1.6 - Tb; u -= Tb) ct.unshift(u);
  const dblEnd = beats.find((b) => b >= k2.alku + 2.9);
  beats.forEach((b, i) => { ct.push(b); const nx = beats[i + 1] ?? V.tA051; if (b >= k2.alku - 0.05 && b < dblEnd - 0.05) ct.push(0.5 * (b + nx)); });
  ct.push(V.tA051);
  const C = [];
  { const xs = new Array(ct.length); xs[ct.length - 1] = X_STOP;
    for (let i = ct.length - 2; i >= 0; i--) xs[i] = xs[i + 1] - ASKEL;       // askelpituus vakio = jalkojen heilahdus: jalat eivät liu'u
    ct.forEach((t, i) => C.push({ t, x: xs[i], r: 0, jatkuva: true })); }
  const w2 = S.ev.iskut.filter((x) => x > f42.loppu + 0.1);
  for (let k = 0; k < 4; k++) C.push({ t: w2[k], x: X_STOP + ASKEL * (k + 1), r: 0 });
  [w2[4], w2[5], V.tB235].forEach((t, k) => C.push({ t, x: X_PORTAAT + (X_ISTUIN - X_PORTAAT) * (k + 1) / 3, r: RISE * (k + 1) }));
  const n0 = ct.length - 1;                                                 // aksentti_A_051:n kontaktin indeksi (askelmäärä 0)
  V.kontaktit = C;
  // taulukko: askelmäärä, x, nousu; välillä [kontakti i-1, i]: jatkuva = tasainen (viimeinen hidastuu pysähdykseen), muuten 0.8 s askel ennen kontaktia (quintic)
  const s5 = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * x * (x * (6 * x - 15) + 10); };
  const DT = 1 / 240, tT0 = V.tA - 1.2, tT1 = V.tLoppu + 1, nT = Math.ceil((tT1 - tT0) / DT);
  const raaka = (t) => {
    let i = 1; while (i < C.length - 1 && t > C[i].t) i++;
    if (t >= C[C.length - 1].t) { const q = C[C.length - 1]; return [C.length - 1 - n0, q.x, q.r]; }
    const a = C[i - 1], b = C[i], gap = b.t - a.t;
    let m;
    if (b.jatkuva && a.jatkuva) { const u = clamp((t - a.t) / gap, 0, 1); m = i === n0 ? 1 - (1 - u) * (1 - u) : u; }
    else { const d = Math.min(0.8, gap); m = s5(b.t - d, b.t, t); }
    return [i - 1 - n0 + m, a.x + (b.x - a.x) * m, a.r + (b.r - a.r) * m];
  };
  const raw = [new Float64Array(nT + 1), new Float64Array(nT + 1), new Float64Array(nT + 1)];
  for (let i = 0; i <= nT; i++) { const q = raaka(tT0 + i * DT); raw[0][i] = q[0]; raw[1][i] = q[1]; raw[2][i] = q[2]; }
  const W = Math.round(0.24 / DT / 2), tab = raw.map((r) => { const o = new Float64Array(nT + 1), cs = new Float64Array(nT + 2); for (let i = 0; i <= nT; i++) cs[i + 1] = cs[i] + r[i];
    for (let i = 0; i <= nT; i++) { const a = Math.max(0, i - W), b = Math.min(nT, i + W); o[i] = (cs[b + 1] - cs[a]) / (b - a + 1); } return o; });
  const at = (k) => (t) => { const f = clamp((t - tT0) / DT, 0, nT - 1e-6), i = Math.floor(f); return tab[k][i] + (tab[k][i + 1] - tab[k][i]) * (f - i); };
  V.stepN = at(0); V.X = at(1); V.rise = at(2);
  V.xH = V.X; V.yH = (t) => GROUND - V.rise(t) * (1 - sm(V.ph.sit, t));   // istuessa jalat kadulle (K19/K21: origo maassa)
  V.nopeus = (t) => (V.stepN(t + 0.04) - V.stepN(t - 0.04)) / 0.08;      // askelta / s
  V.pituus = (t) => { const dn = V.stepN(t + 0.1) - V.stepN(t - 0.1); return Math.abs(dn) < 1e-4 ? ASKEL : (V.X(t + 0.1) - V.X(t - 0.1)) / dn; };   // px / askel
  // jalan kontaktihetket (askelmäärä ylittää kokonaisluvun); portailla ei jälkiä (koskematon lumi)
  V.askeleet = [];
  { const sE = (t) => V.stepN(t) + 1e-6;
    let tp = tT0, sp = sE(tT0);
    for (let t = tT0 + 1 / 120; t <= V.tPP; t += 1 / 120) {
      const sn = sE(t);
      for (let n = Math.floor(sp) + 1; n <= Math.floor(sn); n++) {
        let a = tp, b = t; for (let j = 0; j < 30; j++) { const m = 0.5 * (a + b); if (sE(m) < n) a = m; else b = m; }
        if (V.rise(b) < 1) V.askeleet.push({ n, t: b, x: V.X(b) + JALKA_DX, puoli: ((n % 2) + 2) % 2 });
      }
      tp = t; sp = sn;
    } }
  // ikkunoiden syttymishetket
  V.valoAjat = ['W0', 'W1', 'W2', 'W3', 'W4', 'W5', 'W6', 'W7'].map((id) => AT.syttyy[id]);
  // katse: kortti (0) <-> talo / ovi (1), vaihtuu melodian fraasien alussa (fraasi_alku_*): 1,0,1,0 ...
  const fr = [140, 141, 142, 143, 144, 145, 146, 147, 148, 150, 151, 152, 153, 154].map((n) => ta('fraasi_alku_' + n));
  V.katse = (t) => { let v = 0, prev = 0; fr.forEach((tf, i) => { const tg = i % 2 === 0 ? 1 : 0; v += (tg - prev) * smooth(tf - 0.35, tf + 0.35, t); prev = tg; }); return clamp(v, 0, 1); };
  // loppuvaiheet: jokainen vaihe päättyy omaan hiljaisuuteensa
  const sm = (w, t) => smooth(w[0], w[1], t);
  V.ph = {
    sit: [V.h2.alku, V.h4.loppu],                                           // istuutuminen yhtenä liikkeenä (2,1 s): hiljaisuus_002 .. hiljaisuus_004
    hands: [h6.loppu - 0.05, V.h7.alku + 0.4],
  };
  V.pocket = [V.h5.alku, h6.alku + 0.9];                                    // kortti taskuun (cue-kortti: hiljaisuus_005 .. hiljaisuus_006 + 0,9 s)
  V.f = { sit: (t) => sm(V.ph.sit, t), hands: (t) => sm(V.ph.hands, t) };
  V.pocketV = (t) => clamp((t - V.pocket[0]) / (V.pocket[1] - V.pocket[0]), 0, 1);
  // kämmen oveen täsmälleen aksentti_A_052:ssa (loppuhidastus), pysyy, valuu hitaasti alas aksentti_B_239:stä tasanne_pp_002:een, irtoaa
  V.slide = (t) => smooth(V.tB3, V.tPP, t);
  V.palm = (t) => { const u = clamp((t - (V.tA052 - 1.0)) / 1.0, 0, 1); return (1 - (1 - u) * (1 - u)) * (1 - smooth(V.tPP - 0.8, V.tPP + 0.1, t)); };
  V.listen = (t) => smooth(V.tB237 - 0.3, V.tB237 + 0.7, t);                // pää kallistuu ovea kohti kuuntelemaan
  // hengitys hidastuu ja lyhenee surun myötä (aksentti_B_239 -> loppu): hengitysaika kulkee puolella nopeudella
  const tH0 = V.tB3, hRate = (u) => 1 - 0.5 * smooth(tH0, V.tPP, u);
  V.tauH = (t) => { if (t <= tH0) return AT.tau(t); let a = AT.tau(tH0), u = tH0; while (u < t - 1e-9) { const du = Math.min(0.05, t - u); a += (AT.tau(u + du) - AT.tau(u)) * hRate(u + du / 2); u += du; } return a; };
  V.hoyryVoima = (t) => lerp(0.9, 0.45, smooth(tH0, V.tPP, t));
  return V;
}

// ---------------- asento ----------------
const KP = TOIMINNOT.kortti(1);                                           // kortti lähikädessä rinnan korkeudella (rigin toiminto)
import { ISTUU } from './k19.js';   // K19:n alkuasento = K21:n ISTUU: kohtaus päättyy täsmälleen siihen
export function asento(t, V, S, OP) {
  const liike = smooth(0.04, 0.35, V.nopeus(t));                          // vasta lähes pysähtyneenä siirrytään seisoma-asentoon (jalat eivät liu'u kävellessä)
  const amp = clamp(V.pituus(t) / ASKEL, 0.3, 1);                         // jalkojen heilahdus = askelpituus (portailla lyhyt)
  const cyc = V.stepN(t) / 2;                                              // askelvaihe = askelmäärä (kontakti = kokonaisluku)
  const walk = sekoitaAsento(ASENNOT.seisoo, kavely(cyc), liike * amp);
  let a = sekoitaAsento(walk, KP, 1);                                     // lähikäsi: kortti rinnalla; kaukokäsi kävelyn mukana (kämmen reittä kohti)
  for (const k of ['lx', 'ly', 'lk', 'jE', 'jT', 'zT', 'zE', 'vT', 'kT']) a[k] = walk[k];
  a.kortti = 1; a.zE = walk.zE;
  a.vT = ASENNOT.seisoo.vT.map((x, i) => lerp(x, walk.vT[i], 0.4));        // kaukokäsi heiluu vain kevyesti kävelyn mukana (ei huitomista)
  // katse: kortti (alas) <-> talo / ovi (eteen), melodian fraasien mukaan
  const katse = V.katse(t);
  a.paa = walk.paa + lerp(32, -4, katse);
  a.kaula = walk.kaula + lerp(6, -2, katse);
  a.s1 = walk.s1 + 2 * (1 - katse);
  a.s2 = walk.s2 + 8 * (1 - katse);
  a.olkaEteen = 0.1;
  // pysähdys aksentti_A_051:ssä: olkapäät taakse, pää ylös (hän näkee pimeän talon)
  const isk = S.ennakoi([V.tA051], t, { ennen: 0.25, jalkeen: 1.0, muoto: 'kosini' });
  a.s1 -= 9 * isk; a.s2 -= 7 * isk; a.paa -= 14 * isk; a.kaula -= 8 * isk;
  // kuuntelee: pää kallistuu ovea kohti (aksentti_B_237)
  const ls = V.listen(t) * (1 - smooth(V.tB3, V.tB3 + 1.0, t));
  a.paa += 6 * ls; a.kaula += 4 * ls;
  // T4: kämmen oveen (rigin kammenPintaan, pystypinta), kaukokäsi
  const palm = V.palm(t);
  if (palm > 0) a = TOIMINNOT.kammenPintaan(palm, OP, { kasi: 'T', normaali: 'vaaka', suunta: -1, pohja: a });
  // istuutuminen yhtenä jatkuvana liikkeenä (hiljaisuus_002 .. hiljaisuus_004, 2,1 s): rigin istuma-asento SIT (K19:n alku) kädet polvilla, jalat kadulle,
  // selkä ovesta poispäin ei käänny (suunta pysyy); kortti taskuun hiljaisuus_005 .. hiljaisuus_006 + 0,9 s; lopuksi pää painuu = K19:n alkuasento ISTUU
  const F = V.f;
  if (t >= V.ph.sit[0]) {
    let b = { ...a, ikE: [0, 0, 0, 0], ikT: [0, 0, 0, 0], kortti: 0, kE: walk.kE, kT: walk.kT, istuinLaji: 'ei' };
    b = sekoitaAsento(b, { ...ISTUU, paa: ISTUU.paa - 22, kaula: ISTUU.kaula - 14 }, F.sit(t)); b.istuinLaji = 'ei';   // istuu kädet polvilla, pää vielä ylhäällä
    a = TOIMINNOT.korttiTaskuun(b, V.pocketV(t), { kulma: 26 });
    a = sekoitaAsento(a, ISTUU, F.hands(t));                                // pää painuu alas = ISTUU
    if (F.hands(t) >= 1) a = { ...ISTUU };
  }
  // hengitys (hengitysaika tau: pysähtyy hiljaisuuksissa; lopussa hidastuu)
  const ta = V.tauH(t), hen = 0.5 - 0.5 * Math.cos(2 * Math.PI * ta / 3.4);
  a.s2 += 2.2 * hen * smooth(V.f43.loppu, V.f43.loppu + 2, t) * lerp(1, 0.5, smooth(V.tB3, V.tPP, t)) * (1 - F.hands(t));
  a.talvi = 0.6; a.tuuliEdesta = 0;
  a.ilme = ilme(t, V, S);
  return a;
}

function ilme(t, V, S) {
  const f = V.f42;
  const katse = V.katse(t);
  let e = sekoitaIlme(E.kortti, E.ikkuna, katse);
  // toivo kasvaa kuljettaessa: pieni hymy -> leveämpi hymy (kooda_aihe_2) ; A_051: katoaa
  const hope = (0.22 * smooth(V.tSis, V.tSis + 2, t) + 0.33 * smooth(V.tSis + 2, V.tDoor, t) + 0.45 * smooth(V.tDoor, V.tDoor + 1.5, t)) * (1 - smooth(V.tA051 - 0.05, V.tA051 + 0.25, t));
  e = sekoitaIlme(e, E.toivo, hope);
  e = sekoitaIlme(e, E.ihmetys, smooth(V.tA051 + 0.05, V.tA051 + 0.5, t) * (1 - smooth(f.alku - 0.3, f.alku + 0.8, t)));
  e = sekoitaIlme(e, E.epausko, 0.8 * smooth(f.alku + 0.8, f.alku + 2.2, t) * (1 - smooth(f.loppu - 0.4, f.loppu + 0.8, t)));
  // varovainen toivo kävellessä T4:lle
  e = sekoitaIlme(e, E.toivo, 0.4 * smooth(f.loppu, f.loppu + 1.5, t) * (1 - smooth(V.rit.alku + 1.5, V.rit.alku + 2.5, t)));
  // vertailu: epäusko (ikkuna pimeä), sitten vaativa ennen oven kosketusta, odotus, suru
  e = sekoitaIlme(e, E.epausko, smooth(V.rit.alku + 2.4, V.f43.alku + 0.8, t) * (1 - smooth(V.tA052 - 1.4, V.tA052 - 0.4, t)));
  e = sekoitaIlme(e, E.vaativa, smooth(V.tA052 - 1.4, V.tA052 - 0.4, t) * (1 - smooth(V.tA052 + 0.45, V.tA052 + 0.9, t)));
  e = sekoitaIlme(e, E.odotus, smooth(V.tA052 + 0.45, V.tA052 + 0.9, t) * (1 - smooth(V.tB3 - 0.1, V.tB3 + 0.6, t)));
  e = sekoitaIlme(e, E.suru, smooth(V.tB3, V.tB3 + 0.9, t));
  e = sekoitaIlme(e, E.uupumus, 0.7 * smooth(V.tB3 + 0.6, V.tPP, t));
  return e;
}

// pään likimääräinen paikka kameraa varten (kuvan koordinaatit): seisten / polvillaan / istuu
function paaP(t, V) {
  const F = V.f;
  let k = lerp(0.88, 0.86, V.katse(t));
  k = lerp(k, 0.42, F.sit(t)); k = lerp(k, 0.4, F.hands(t));
  return [V.xH(t) + HK * 0.05, V.yH(t) - HK * k + 8];
}
const heroP = (x, y, D = LIIKE_D) => [960 + (x - 960) * D, 540 + (y - 540) * D];   // piste, joka keskittää hahmotason pisteen (x, y)

function kamera(t, S, V) {
  const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
  const hx = 0.5 * (V.X(t - 0.5) + V.X(t - 1.0));
  const keskus = (x, y) => heroP(x, y);
  const yh = V.yH(t);
  const shots = [
    // alku: kamera seuraa häntä lähellä (hahmo vähintään kolmasosa kuvan korkeudesta), hän kävelee kameran vasempaan kolmannekseen
    { t0: 0, t1: 0, f: () => { const [x, y] = keskus(hx + 120, GROUND - HK * 0.45); return { z: 2.0, x, y }; } },
    // pysähdys kortin talon eteen: kamera tasaantuu hänen ja talon (räystään lumi) väliin
    { t0: V.tA051 - 1.5, t1: V.tA051 + 0.6, f: () => { const [x, y] = keskus(V.X(t) + 105, GROUND - HK * 0.5); return { z: 2.2, x, y }; } },
    // kävely portaille ja nousu: puolikuva, jalat ja portaat näkyvät
    { t0: V.f42.loppu - 0.4, t1: V.f42.loppu + 1.6, f: () => { const [x, y] = keskus(V.X(t) + 60, yh - HK * 0.5); return { z: 2.8, x, y }; } },
    // istuutuminen: kamera laskee mukana
    { t0: V.tPP - 0.5, t1: V.ph.sit[1], f: () => { const [x, y] = keskus(V.xH(t) + 25, yh - HK * lerp(0.46, 0.34, smooth(V.ph.sit[0], V.ph.sit[1], t))); return { z: lz(3.2, 3.8, smooth(V.ph.sit[0], V.ph.sit[1], t)), x, y }; } },
    // lopun lähikuva: istuva hahmo, pää käsissä, hidas ajo sisään
    { t0: V.ph.hands[0] - 0.4, t1: V.ph.hands[0] + 0.8, f: () => { const [x, y] = keskus(V.xH(t) + 22, yh - HK * 0.34); return { z: lz(4.0, 4.9, smooth(V.tPP, V.tLoppu, t)), x, y }; } },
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
    const X0 = 1215, X1 = 1295, yE = VR - KIVI - 210 + 4, yG = VR + 2, g = 1150, VAL = '#EDF2FB', VARJO = '#AEBBD8', KESKI = '#CBD6EC';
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

// kortin talon (T4) oven pinta hahmon koordinaateissa (pään mittoja hahmon origosta): kämmenen kohde oven lehdellä, valuu alas (slide); ruutukoordinaateista, joten kamera ja nousu huomioitu
function ovi4Kohde(K, t, V) {
  const ph = K.nakyma(V.xH(t), V.yH(t), HAHMO.D), Hs = (HK / 7.5) * ph[2], sl = V.slide(t);
  const pd = K.nakyma(lerp(1380, 1392, sl), VR - KIVI - lerp(108, 62, sl), 1.0);
  return [(pd[0] - ph[0]) / Hs, (ph[1] - pd[1]) / Hs];
}


function piirra(K, t, S, V) {
  const cam = kamera(t, S, V);
  lumisade(K, t, V);
  const pulssi = (u, lasku = 0.7) => (u < 0 ? 0 : (1 - Math.exp(-u / 0.05)) * Math.exp(-u / lasku));
  const ovi = 0;   // T3:n ovi ei avaudu eikä sulkeudu (Niko P64): este on pimeä talo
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
    x: V.xH(t), y: V.yH(t), D: HAHMO.D, korkeus: HK, suunta: 1, asento: asento(t, V, S, ovi4Kohde(K, t, V)),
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

function teeV(S) { return valmistele(S); }
export { teeV };   // mittauskäyttö (nopeusprofiili)

const kortti = teeKortti({
  id: 'k18', otsikko: '6.12. · kello 18', paletti: { tausta: '#0B1022' },
  valo: VALO, horisontti: HOR, vesiraja: VR,
  valmistele: teeV,
  kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
