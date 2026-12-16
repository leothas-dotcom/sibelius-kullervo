// k10 "Aapasuo, pitkospuut · marraskuu" – versio 4 (käsikirjoitus v3, K10). Kirjasto: visual/kortti.js, kortti: kortti_esine.js.
// Harmaa aapasuo aamuhämärässä, pitkospuut katoavat sumuun oikealla, kitumäntyjä. Miljöö ja värit pysyvät; muuttuu se, mitä hän TEKEE:
// hän tasapainoilee lankulta lankulle, askel iskuun (iskut), kädet sivuilla; jokainen subito_f pettää yhden lankun eri tavalla;
// fermaateissa jalka on ilmassa ja hän koettaa seuraavaa lankkua varpaalla; viimeisessä (fermaatti_023) lankku katkeaa, hän putoaa
// polvia myöten suohon ja vetää itsensä käsillään ylös seuraavalle lankulle; kortti kastuu. Urkupiste (fis) = suon pinta mustaksi
// ja täysin tasaiseksi horisonttiin; kaanon = hänen peilikuvansa vedessä puoli askelta (puoli iskuväliä) jäljessä. Ei komediaa.
// VALO/VESI: ei näkyvää aurinkoa; aamuvalo hajanaista oikealta horisontin vaaleasta kaistasta (valo.kohti oikealle) -> allikot peilaavat taivaan, ei sun-siltaa.
// Käyttö: visual/index.html?kohtaus=k10
//
// ANKKURITAULUKKO (CLAUDE.md 1, saannot §9). Viisi musiikkikerrosta (käsikirjoitus §3.4) kukin omalla rivillään:
//   KERROS 1 PULSSI JA RYTMI -> teon tahti
//     hänen askeleensa: yksi askel per isku                 | tapahtumat.iskut (S.ev.iskut) välillä, laskeutuminen TÄSMÄLLEEN iskulle | askel = iskuväli
//     askel hidastuu ja painuu (iskuväli 0,62 -> 1,24 s)    | rytmi_jaksot: kaksijako -> nelijako 284.12 (iskut harvenevat itsestään) | iskuväli
//     alku ennen ensimmäistä iskua (ei iskuja)              | orkesteri_aanekkyys integraali (eteneminen) cresc_aalto_025:ssä       | massa 3 kitka 1.5
//     vetäisy ylös suosta: yksi vetäisy per isku            | iskut fermaatti_023.loppu jälkeen (3 kpl), regrasp 0.3 s              | nousu 0.55 s ennen iskua
//     käsi taskuun / kortti ylös                            | seuraavat kaksi iskua vetäisyjen jälkeen                              | 0.35 s / 0.6 s
//   KERROS 2 MELODIA -> yksi korkeus: hänen katseensa ja päänsä
//     katse alas lankkuun, nousee fermaatissa/melodialla    | laulu_f0 portitettuna laulu_soi:lla (S.pehmea) + fermaatit            | 0.1 s / 0.6 s
//   KERROS 3 BASSO JA URKUPISTE -> maa: suon musta pinta
//     suon pinta mustaksi, täysin tasaiseksi, ei väreitä    | pitkat (Fis2 midi 42, 271.3–297.1) yhdistettynä (urkupiste)           | sisään 1.8 s, ulos 2.5 s
//     peilikuva vedessä (kaanon), viive puoli iskuväliä     | urkupiste + iskut: viive = 0.5 * (ympäröivien iskujen väli)           | 0.25–0.7 s
//     vesi ei väre muuten kuin cuessa: rengas vedessä       | subito_f_012–017 (lankun kohdalle), matala_askel_016 (koko pinta)     | rengas leviää 1.4 s
//   KERROS 4 SOITIN -> kuka liikkuu
//     sara, sumu, allikoiden väre (jouset = maa)            | jouset_arco (S.pehmea) + orkesteri_aanekkyys (jouset ≈ 0 tutissa)     | 0.3 s / 1.2 s
//     kasvot, kädet (puhaltimet = kasvot ja kädet)          | puupuhaltimet (S.pehmea) -> kulmat; korkea_askel/korkea_sisaan -> hengähdys | 0.1 s / 0.5 s
//     askeleen paino (pasuunat, tuuba = paino)              | muut_vasket (S.pehmea): lantio painuu, lankku joustaa                | 0.05 s / 0.4 s
//     kaukainen sumun nousu (käyrätorvi = kaukaisuus)       | kayratorvet (S.pehmea) -> kaukaisen sumun tiheys                      | 0.3 s / 1.5 s
//   KERROS 5 PIDETYT SÄVELET JA SISÄÄNTULOT
//     kädet levällään pidetysti                             | pitkat (A4, midi 69) pidetyn sävelen ajan                             | 0.6 s sisään, 0.5 s ulos
//     sisääntulot: ei yhtään tässä jaksossa (sisaantulot tyhjä K10:ssä) -> ei uutta asiaa kuvaan
//   CUET (jokaisella oma vastaanottaja, kortti runs/kortit/K10.md)
//     kamera sisään, nousee kuusten latvojen ohi            | aksentti_B_093 .. subito_f_012                                         | 2.5 s
//     lankku 1 halkeaa (halkeama poikki, vesi raosta)       | subito_f_012 (+ aksentti_A_028 sama isku)                              | asettuu 0.25 s
//     lankku 2 keikahtaa pituusakselilla                    | subito_f_013 (+ aksentti_A_029)                                        | 0.25 s
//     lankku 3 uppoaa hänen painostaan                      | subito_f_014                                                           | 0.35 s
//     lankku 4 ponnahtaa (vipu, kaukopää ylös)              | subito_f_015 (+ aksentti_A_030)                                        | jousi, yksi ylitys
//     lankku 5 katkeaa keskeltä V:ksi, hän putoaa polviin   | subito_f_016 (+ aksentti_A_031, matala_askel_016)                      | putoaminen 0.35 s
//     lankku 6 irtoaa ja lähtee kellumaan (hän astuu pois)  | subito_f_017 (+ aksentti_A_032)                                        | 0.6 s
//     musta vesi nousee raosta + allikko leviää             | sama subito_f joka kerta                                               | nousu 1.2 s, leviäminen 1.5 s
//     horjahdus (vaimennettu jousi, suunta lankun tavasta)  | subito_f: impulssi                                                     | S.voima massa 1, kitka 2.6, jousi 9
//     jalka ilmassa, varvas koettaa seuraavaa lankkua       | fermaatti_019–023 (alku..loppu; kosketukset 30 % ja 65 % kestosta)     | nousu 0.45 s, lasku 0.22 s
//     puolikuva kasvoista (ponnistus)                       | fermaatti_021 alku .. fermaatti_022 loppu; ponnistus: fermaatti_023.loppu .. 3. vetäisy | 1.4 s
//     kamera laskee lankkujen tasalle                       | fermaatti_022.loppu .. subito_f_015                                    | smooth
//     roiskeet putoavat (g = 9,8 m/s2 pään mitoissa)        | subito_f_012–017, matala_askel_016, vetäisyjen iskut                   | ballistinen
//     kortti taskusta, vesi valuu, enintään 1,5 s           | iskut (kortti ylös), tippojen väli = iskuväli / 8, 14 tippaa           | g
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { kavely, TOIMINNOT, ASENNOT, sekoitaAsento } from '../keho.js';
import { ILMEET, sekoita as sekoitaIlme } from '../hahmo.js';
import { korttiKuvaKehoon } from './kortti_esine.js';

const HOR = 470, VR = 760, F = 1100;                     // horisontti, maa syvyydellä 1; syvyysyksikkö maailman yksikköinä
const HK = 215;                                          // hahmon korkeus (viitetaso)
const LEV = 40, PAK = 8, YK = 20;                        // lankun leveys, paksuus, kannen korkeus
const ASKEL = 4.4 * HK / 7.5;                            // kävelysyklin (2 askelta) pituus
const STEP = ASKEL / 2;                                  // yksi askel (u-yksikköä)
const PAA = HK / 7.5;                                    // pään mitta
const ZOOM = { laaja: 1.35, kulku: 2.1, puoli: 3.8, matala: 3.4, ponnistus: 5.0, loppu: 4.0 };   // jalat tai kädet aina rajauksessa (Niko 7.12.)
const POLKU = [[-2600, 0.50], [420, 1.05], [640, 1.3], [820, 2.0], [1000, 3.5], [1180, 6], [1350, 10], [1500, 17]];   // kulkee vinosti syvyyteen: lankut kapenevat
const TYYPIT = ['halkeaa', 'keikahtaa', 'uppoaa', 'ponnahtaa', 'katkeaa', 'kelluu'];
const HORJ = [-0.8, 1, 0.7, -1, 0.9, -0.6];              // horjahduksen suunta (+ eteen) lankun tavan mukaan
const ENN = { 4: 0.2, 5: 0.15 };                         // iskun ennakko: katkeava (5.) ja hajoava (6.) lankku alkaa antaa myöden niin, että murtuma näkyy iskun hetkellä
const SYVYYS = 1.9;                                      // putoaminen polviin: päämittoja
const G_PAA = 42;                                        // putoamiskiihtyvyys pään mitoissa (9,8 m/s2, pää 0,23 m)
const MUSTA = ['#4A5058', '#2F353B', '#232A2F', '#191E22', '#121518'];   // urkupisteen litteä pinta, kaistoittain

const P = {   // paletti: lyijynharmaa taivas, sinertävä metsä, suon okranharmaa, musta vesi, vaalea harmaa puu
  tausta: '#2A2E33',
  taivas: ['#7F8893', '#9AA2AB', '#B9BDBD', '#D3CBB9'],
  metsa: '#5C6670', metsaValo: '#7C868E', metsa2: '#46505A',
  sumu: 'rgba(200,203,201,0.62)', sumu2: 'rgba(214,214,208,0.5)',
  suo: ['#A3A49C', '#938F7E', '#837D6A', '#726C5A', '#625C4C'],
  sara: '#B3A786', saraV: '#565142', vesi: '#1C2125', vesiKiilto: '#97A0A6', vesiValo: 'rgba(225,222,210,0.55)',
  kansi: '#B4AEA2', kansiV: '#8C867C', kylki: '#6B655D', poikki: '#3A3632', rako: '#26231F',
  manty: '#333837', mantyValo: '#727A75', kuusi: '#252B2A', kuusiValo: '#46504C',
};

// polku (X, Z = D*F) uudelleennäytteistettynä tasavälein: s -> [X, Z, suuntaX, suuntaZ]
function teePolku() {
  const q = POLKU.map(([x, d]) => [x, d * F]), pit = [0];
  for (let i = 1; i < q.length; i++) pit.push(pit[i - 1] + Math.hypot(q[i][0] - q[i - 1][0], q[i][1] - q[i - 1][1]));
  const kohta = (u) => {
    let i = 1; while (i < q.length - 1 && pit[i] < u) i++;
    const k = clamp((u - pit[i - 1]) / (pit[i] - pit[i - 1]), 0, 1), a = q[i - 1], b = q[i];
    const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz);
    return [lerp(a[0], b[0], k), lerp(a[1], b[1], k), dx / l, dz / l];
  };
  return { kohta, pituus: pit[pit.length - 1] };
}
const PL = teePolku();
const Xu = (u) => PL.kohta(u)[0], Du = (u) => PL.kohta(u)[1] / F;

const lerpVari = (a, b, k) => {
  const h = (s) => [1, 3, 5].map((i) => parseInt(s.slice(i, i + 2), 16));
  const A = h(a), B = h(b);
  return '#' + A.map((v, i) => Math.round(lerp(v, B[i], k)).toString(16).padStart(2, '0')).join('');
};
const mixIlme = (a, b, k) => sekoitaIlme(a, b, clamp(k, 0, 1));

function valmistele(S) {
  const tA = S.cue('cresc_kaari_005').alku, tLoppu = S.cue('dim_aalto_025').alku, tIn = S.cue('aksentti_B_093').t;
  const sf = ['012', '013', '014', '015', '016', '017'].map((n) => S.cue('subito_f_' + n).t);
  const ferm = ['019', '020', '021', '022', '023'].map((n) => S.cue('fermaatti_' + n));
  const matalaAskel = S.cue('matala_askel_016').t;
  const fe = (t) => ferm.reduce((m, f) => Math.max(m, smooth(f.alku - 0.15, f.alku + 0.1, t) * (1 - smooth(f.loppu - 0.1, f.loppu + 0.25, t))), 0);
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const eteneminen = S.voima((t) => 0.3 + A(t), { massa: 3, kitka: 1.5 });
  const G = (t) => eteneminen.paikka(t);
  const iskut = (S.ev.iskut || []).slice().sort((a, b) => a - b);
  const valissa = (a, b, min = 0.45) => iskut.filter((x) => x > a + min && x < b - 0.05);

  // ---- askeleet: jalka laskeutuu iskulle (tai cuelle); z = askelmäärä (jatkuva), askel = 1 ----
  const gInv = (tavoite) => { for (let t = tA; t < sf[0]; t += 1 / 120) if (G(t) >= tavoite) return t; return sf[0]; };
  const g0 = G(tA), g1 = G(sf[0]);
  const ff = [tA, gInv(g0 + (g1 - g0) / 3), gInv(g0 + 2 * (g1 - g0) / 3), sf[0], sf[1]];
  ff.push(...valissa(sf[1], ferm[1].alku), sf[2]);
  ff.push(...valissa(sf[2], ferm[2].alku), ferm[2].loppu);
  ff.push(...valissa(ferm[2].loppu, ferm[3].alku), ferm[3].loppu);
  ff.push(...valissa(ferm[3].loppu, sf[3], 0.45).filter((x) => x < sf[3] - 0.45), sf[3]);
  ff.push(...valissa(sf[3], ferm[4].alku), sf[4]);
  const holdPer = new Map([[sf[1], ferm[0]], [sf[2], ferm[1]], [ferm[2].loppu, ferm[2]], [ferm[3].loppu, ferm[3]], [sf[4], ferm[4]]]);
  const idx = (t) => ff.indexOf(t);
  const z = sf.map((t) => idx(t));          // z[i] = askelindeksi jossa subito i laskeutuu (i = 0..4); 5 asetetaan alla
  const z4 = z[4];
  const zEnd = z4 + 3.9;                    // viimeinen askel lankulle 6
  z[5] = zEnd;

  // ---- vetäisyt suosta ----
  const jalkeen = iskut.filter((x) => x > ferm[4].loppu + 0.3 && x < sf[5] - 0.05);   // 298.42 299.10 299.76 300.40 301.10
  const hv = jalkeen.slice(0, 3), bTasku = jalkeen[3], bKortti = jalkeen[4];
  const tasoitus = iskut.filter((x) => x > sf[5] + 0.3)[0];

  // askelprofiili: s 0..1 askeleen sisällä; pitoaskel (fermaatti): jalka nousee ilmaan, pysyy, laskeutuu cuelle
  const askelS = (j, t) => {
    const T0 = ff[j], T1 = ff[j + 1], dur = T1 - T0, x = clamp((t - T0) / dur, 0, 1), h = holdPer.get(T1);
    if (h) {
      const tR = Math.min(Math.max(h.alku, T0 + 0.45), T1 - 0.7), tD = T1 - 0.22;
      const s = t < tR ? 0.75 * smooth(T0, tR, t) : t < tD ? 0.75 : 0.75 + 0.25 * smooth(tD, T1, t);
      return { s, hold: smooth(tR - 0.1, tR + 0.1, t) * (1 - smooth(tD - 0.1, tD, t)), tR, tD, ferm: h };
    }
    const slow = dur > 0.9;
    return { s: slow ? smooth(0, 1, x) : lerp(x, smooth(0, 1, x), 0.4), hold: 0 };
  };
  const askelHaku = (t) => { let j = 0; while (j < ff.length - 2 && t >= ff[j + 1]) j++; return j; };

  // ---- urkupiste: pitkat Fis2, yhdistetty (aukot <= 7 s), vain tämän jakson osa ----
  const fis = (S.ev.pitkat || []).filter((p) => p.midi % 12 === 6 && p.midi <= 54 && p.loppu > tA - 20 && p.alku < tLoppu - 4).sort((a, b) => a.alku - b.alku);
  const urkuV = [];
  for (const p of fis) { const l = urkuV[urkuV.length - 1]; if (l && p.alku - l[1] <= 7) l[1] = Math.max(l[1], p.loppu); else urkuV.push([p.alku, p.loppu]); }
  const urku = (t) => urkuV.reduce((m, [a, b]) => Math.max(m, smooth(a - 0.3, a + 1.8, t) * (1 - smooth(b, b + 2.5, t))), 0);
  const a4 = (S.ev.pitkat || []).filter((p) => p.midi === 69 && p.loppu > tA - 5 && p.alku < tLoppu + 2);
  // pidetyn sävelen loppu ja seuraava fermaatti: kädet eivät romahda välissä, vaan pysyvät ylhäällä fermaatin alkuun (ennakko 0,3 s: pito päättyy vasta fermaatin jälkeen)
  const a4Loppu = (p) => { const f = ferm.find((q) => q.alku >= p.loppu - 0.3 && q.alku - p.loppu < 0.6); return f ? f.alku + 0.3 : p.loppu; };
  const pidetty = (t) => a4.reduce((m, p) => Math.max(m, smooth(p.alku, p.alku + 0.6, t) * (1 - smooth(a4Loppu(p) - 0.3, a4Loppu(p) + 0.2, t))), 0);

  // ---- viive (kaanon): puoli iskuväliä ----
  const viive = (t) => {
    let i = 0; while (i < iskut.length && iskut[i] <= t) i++;
    const a = iskut[i - 1] ?? (iskut[0] - 0.62), b = iskut[i] ?? (a + 0.62);
    return clamp(0.5 * (b - a), 0.25, 0.7);
  };

  // ---- soitin- ja ohjauskanavat ----
  const jouset = S.pehmea('jouset_arco', 0.3, 1.2), puhaltimet = S.pehmea('puupuhaltimet', 0.1, 0.5), torvet = S.pehmea('kayratorvet', 0.3, 1.5);
  const vasket = S.pehmea('muut_vasket', 0.05, 0.4), lauluSoi = S.pehmea('laulu_soi', 0.1, 0.6);
  const gasp = (t) => Math.max(S.ennakoi('cue:korkea_askel', t, { ennen: 0.12, jalkeen: 0.5 }), S.ennakoi('cue:korkea_sisaan', t, { ennen: 0.12, jalkeen: 0.5 }));
  const impulssi = (t) => { let f = 0; for (let i = 0; i < sf.length; i++) { const d = t - sf[i]; if (d > 0 && d < 0.3) f += HORJ[i] * 22 * Math.sin(Math.PI * d / 0.3); } return f; };
  const horj = S.voima(impulssi, { massa: 1, kitka: 2.6, jousi: 9 });
  const tuuliV = S.voima((t) => A(t) - 0.5 + 0.6 * jouset(t), { massa: 2, kitka: 1.5, jousi: 1 });
  const vaihe = S.voima((t) => 0.15 + A(t) + 0.5 * jouset(t), { massa: 1.5, kitka: 1 });
  const tuuliH = S.pehmea('orkesteri_aanekkyys', 0.3, 1.2);
  const ost = (t) => S.ennakoi(sf, t, { ennen: 0.1, jalkeen: 2.5 });

  // ---- lankut (u-yksiköissä): pettävät + täytelankut ----
  // u = U0 + z * STEP; U0 niin, että viimeinen askel päättyy suoran osuuden loppupuolelle
  const U0 = 2700 - zEnd * STEP;
  const uz = (zz) => U0 + zz * STEP;
  const petta = [[z[0] - 2.0, z[0] + 0.5], [z[0] + 0.5, z[0] + 3.5], [z[2] - 1.5, z[2] + 1.5], [z[3] - 0.5, z[3] + 2.5], [z[4] - 1.5, z[4] + 1.5], [z4 + 1.5, z4 + 3.2]];
  const lankut = petta.map(([a, b], i) => ({ a: uz(a), b: uz(b), i }));
  const taytto = (a, b) => { const n = Math.max(1, Math.round((b - a) / 3)), w = (b - a) / n; for (let k = 0; k < n; k++) lankut.push({ a: uz(a + k * w), b: uz(a + (k + 1) * w), i: -1 }); };
  taytto(-10, petta[0][0]);
  for (let i = 1; i < petta.length; i++) if (petta[i][0] > petta[i - 1][1] + 1e-6) taytto(petta[i - 1][1], petta[i][0]);
  taytto(petta[5][1], (PL.pituus - 40 - U0) / STEP);
  lankut.sort((p, q) => p.a - q.a);

  // ---- ankkurit kameralle ja ponnistukselle ----
  const tPonn0 = ferm[4].loppu, tPonn1 = (hv[2] ?? sf[4] + 2) + 0.3;

  const V = { tA, tLoppu, tIn, sf, ferm, fe, G, ff, askelS, askelHaku, holdPer, z, z4, zEnd, hv, bTasku, bKortti, tasoitus, urku, urkuV, pidetty, viive, jouset, puhaltimet, torvet, vasket, lauluSoi, gasp,
    horj, tuuliV, vaihe, tuuliH, ost, lankut, U0, uz, matalaAskel, iskut, tPonn0, tPonn1 };
  V.H = (t) => hahmoTila(S, V, t);
  return V;
}

// ---------------------------------------------------------------------------------------------------------------------------
// Hahmon tila ajan funktiona: paikka, asento, upotus, kortti
// ---------------------------------------------------------------------------------------------------------------------------
function hahmoTila(S, V, t) {
  const { ff, sf, ferm, z4, zEnd, hv } = V;
  const kad = clamp(0.4 + 0.6 * Math.max(V.pidetty(t), V.ost(t) * 0.9, V.fe(t) * 0.8), 0, 1);
  const paino0 = V.vasket(t);
  const kal = clamp(V.horj.paikka(t) * 0.55, -1, 1);
  const tp0 = TOIMINNOT.tasapaino(kad, { kallistus: 0 }), tp = TOIMINNOT.tasapaino(kad, { kallistus: kal });
  const lisaa = (k, a) => ({ lx: a.lx + tp.lx - tp0.lx, lk: a.lk + tp.lk - tp0.lk, s1: a.s1 + tp.s1 - tp0.s1, s2: a.s2 + tp.s2 - tp0.s2, kaula: a.kaula + tp.kaula - tp0.kaula, paa: a.paa + tp.paa - tp0.paa, kallistus: tp.kallistus });
  // punnitus: kyynärpäät joustavat ja ranteet seuraavat tasapainoa (tuuliV = jouset + äänekkyys, horj = subito-impulssit, paino = vaskien paino); vastakkaisvaiheessa
  const pun = clamp(0.6 * V.tuuliV.paikka(t) + 0.8 * kal, -1, 1);
  const kasivarret = {
    vE: [tp.vE[0], tp.vE[1] + 10 + 9 * pun + 6 * paino0, tp.vE[2] + 7 * pun], vT: [tp.vT[0], tp.vT[1] + 12 - 9 * pun + 6 * paino0, tp.vT[2] - 7 * pun],
    kE: tp.kE, kT: tp.kT, olat: tp.olat };
  const paino = paino0;
  const fall = (tau) => (tau <= 0 ? 0 : 1 - Math.exp(-tau / 0.14) * (1 + tau / 0.14));
  const t4 = sf[4] - 0.1;   // putoaminen alkaa hieman ennen iskua: murtuma on näkyvissä iskun hetkellä

  let zz, v, a, sink = 0, headH = 6.7, kortti = 0, kortinKuluma = 0, hover = 0, vaihe_ = 'kavely', kneel = 0, effort = 0;
  // vetäisyt: nousu 0.55 s ennen iskua, regrasp iskun jälkeen
  const pk = hv.map((b) => smooth(b - 0.55, b, t));
  const rg = hv.map((b, k) => (k < 2 ? smooth(b + 0.1, b + 0.4, t) : 0));
  const heaveP = pk.reduce((s, p) => s + p, 0) / 3;
  const ponn = Math.max(...hv.map((b) => smooth(b - 0.5, b, t) * (1 - smooth(b, b + 0.45, t))), 0);

  if (t < t4) {
    // ---- kävely / tasapainoilu lankuilla ----
    const j = V.askelHaku(t), as = V.askelS(j, t);
    zz = t <= ff[0] ? 0 : j + as.s;
    v = zz / 2;
    const kav = kavely(v);
    a = { ...kav, ...kasivarret, ...lisaa(0, kav) };
    a.ly -= 0.14 * paino;
    // pitoaskel: varvas koettaa seuraavaa lankkua (kaksi kosketusta fermaatin kestosta)
    if (as.hold > 0 && as.ferm) {
      const f = as.ferm, lo = as.tR, hi = as.tD, tap = (c) => { const x = (t - (lo + c * (hi - lo))) / 0.16; return Math.exp(-x * x); };
      const dip = clamp(Math.max(tap(0.3), tap(0.68)), 0, 1) * as.hold;
      const sw = j % 2 === 0 ? 'jT' : 'jE';
      a[sw] = sekoitaAsento({ j: sekoitaAsento({ j: a[sw] }, { j: [1.2, 1.0, 6] }, 0.85 * as.hold).j }, { j: [1.1, 0.5, 34] }, dip).j;
      hover = as.hold;
    }
  } else {
    // ---- putoaminen suohon ja ylösveto (t >= subito_f_016) ----
    const tau = t - t4;
    const d0 = SYVYYS * fall(tau);
    const dd = [0.5, 0.6, 0.8];
    let d = d0;
    for (let k = 0; k < 3; k++) {
      d -= dd[k] * pk[k];
      d += 0.12 * dd[k] * (smooth(hv[k], hv[k] + 0.12, t) - smooth(hv[k] + 0.12, hv[k] + 0.55, t));   // suo imaisee takaisin
    }
    sink = Math.max(d, 0);
    zz = z4 + 0.8 * pk.reduce((s, p) => s + p, 0);
    const RB = 2.7;
    const reach = Math.max(RB - 1.76 * pk.reduce((s, p, k) => s + p * (1 - rg[k]), 0), 0.9);
    const ikW = smooth(t4 + 0.3, t4 + 0.7, t) * (1 - smooth(hv[2] + 0.1, hv[2] + 0.5, t));
    kneel = smooth(hv[1] + 0.2, hv[2] + 0.05, t);
    // ylösvedon asento: etukenossa, kädet lankulla edessä (kynnet ylös, kämmen alas)
    const lean = clamp(smooth(t4 + 0.15, t4 + 0.8, t) * 0.6 + heaveP * 1.2, 0, 1);
    const crawl = {
      ...ASENNOT.seisoo, ...kasivarret,
      lx: lerp(-0.1, -0.7, lean), ly: clamp(sink + lerp(2.15, 1.5, lean), 1.6, 4.05), lk: -2, s1: lerp(2, 52, lean), s2: lerp(8, 74, lean), kaula: lerp(14, 40, lean), paa: lerp(6, -6, lean),
      olat: lerp(0.22, 0.05, lean), olkaEteen: lerp(0.1, 0.12, lean),
      ikE: [reach, sink + 0.7, 84, ikW], ikT: [reach + 0.5, sink + 0.7, 84, ikW], kE: lerp(tp.kE, 4, ikW), kT: lerp(tp.kT, 4, ikW),
    };
    // polvillaan lankulla: kädet reiden päällä, taskukäsi lonkalle
    const polvilla = { ...ASENNOT.polvillaan, vE: [-6, 60, 8], vT: [6, 28, 6], ikE: [0, 0, 0, 0], ikT: [0, 0, 0, 0] };
    const pocket = smooth(V.bTasku - 0.35, V.bTasku, t);
    const polviP = { ...polvilla, vE: [lerp(-6, -10, pocket), lerp(60, 78, pocket), 10], s1: polvilla.s1 + 4 * pocket, paa: polvilla.paa - 8 * pocket };
    const kn = sekoitaAsento(crawl, polviP, kneel);
    // nouseminen: polviltaan seisomaan ja askel lankulle 6 (kortti kädessä)
    const nousu = smooth(V.bKortti - 0.35, V.bKortti + 0.3, t);
    // kortti on jo povitaskussa (käsikirjoitus 7.10): käsi painaa taskua, korttia ei näytetä (korttiTaskuun vaihe 0.58 = käsi taskulla, tyhjä)
    // taskukäsi: vaihe 0.58 = käsi taskulla; kun kortti on taskussa ja jalka lähtee lankulle, tyhjä käsi palaa kävelyn asentoon (korttiTaskuun vaihe 0.58..1, bKortti .. tasoitus)
    const kVaihe = 0.58 + 0.42 * smooth(V.bKortti, V.tasoitus, t);
    const seisKortti = TOIMINNOT.korttiTaskuun({ ...ASENNOT.seisoo }, kVaihe);   // kaukokäsi roikkuu rennosti (ei levällä)
    const askelP = smooth(sf[5] - 0.5, sf[5], t);
    const vF = (4 + askelP) / 2;     // jalan laskeutuminen lankulle 6 iskulle (parillinen askel)
    const kavF = kavely(vF);
    const seisoKav = sekoitaAsento(seisKortti, TOIMINNOT.korttiTaskuun(kavF, kVaihe), smooth(sf[5] - 0.55, sf[5] - 0.2, t));
    a = sekoitaAsento(kn, seisoKav, nousu);
    if (t > sf[5]) {   // seuraava askel sileästi (jatkuu K11:een): kädet kävelyn heilahduksessa, taskukäsi palaa
      const s2 = clamp((t - sf[5]) / Math.max(V.tasoitus - sf[5], 0.5), 0, 1), kav2 = kavely((5 + smooth(0, 1, s2)) / 2);
      a = TOIMINNOT.korttiTaskuun(kav2, kVaihe);
      zz = zEnd + smooth(0, 1, s2);
    } else {
      zz = zz + (V.bTasku ? 0.3 * smooth(V.bKortti - 0.2, sf[5] - 0.5, t) : 0);
      zz = lerp(zz, zEnd, askelP);
    }
    kortti = 0;   // korttia ei näytetä
    v = zz / 2;
    headH = lerp(lerp(6.7 - sink - 2.6 * lean, 4.9, kneel), 6.7, nousu);
    effort = Math.max(ponn, 0.55 * smooth(t4 + 0.2, t4 + 0.5, t) * (1 - smooth(hv[2] + 0.2, hv[2] + 0.8, t)));
    vaihe_ = 'ylos';
  }

  // ---- ilme: katse alas lankkuun; fermaatissa seuraavaan lankkuun; ponnistus; melodia nostaa katseen ----
  const fe_ = V.fe(t), gate = V.lauluSoi(t), f0 = S.kanava('laulu_f0', t);
  let il = { ...tp.ilme, katseY: lerp(0.55, 0.8, fe_), luomiAukko: lerp(0.6, 0.45, fe_), kulmaSisa: 0.35 + 0.3 * V.ost(t) };
  il.katseY -= 0.55 * gate * clamp((f0 - 60) / 12, -1, 1);
  il.kulmaKurtistus = (il.kulmaKurtistus || 0) + 0.45 * V.puhaltimet(t);
  const g = V.gasp(t);
  il.suuAukko = (il.suuAukko || 0) + 0.3 * g; il.leukaAlas = (il.leukaAlas || 0) + 0.15 * g;
  const ponnIlme = mixIlme(ILMEET.uhma, ILMEET.raivo, 0.45);
  il = mixIlme(il, { ...ponnIlme, luomiAukko: 0.42, katseY: 0.3 }, effort);
  a = { ...a, ilme: il };
  if (kortti > 0) a = { ...a, korttiKuva: KORTTI_KUVA };
  return { z: zz, u: V.U0 + zz * STEP, asento: a, sink, headH, kortti, hover, kneel, effort, vaihe: vaihe_, kad };
}

const KORTTI_BASE = korttiKuvaKehoon({ valittu: 5, kaydyt: [1, 2, 3, 4], kuluma: 0.72 });
const KORTTI_KUVA = (cx, lev, kork) => {   // kortti märkä: tummempi, kosteus alariviin
  KORTTI_BASE(cx, lev, kork);
  cx.fillStyle = 'rgba(52,68,96,0.34)'; cx.fillRect(0, kork * 0.3, lev, kork * 0.7);
  cx.fillStyle = 'rgba(52,68,96,0.18)'; cx.fillRect(0, 0, lev, kork * 0.3);
};

// lankun muodonmuutos: e = asettumisen osuus (0..1), s = paikka pituudella 0..1, j = 0 lähilankku / 1 kaukolankku, k = pituus suhteessa 3 askeleeseen
function asettuu(tau, tyyppi) {
  if (tau <= 0) return 0;
  if (tyyppi === 'ponnahtaa') return 1 - Math.exp(-tau / 0.16) * Math.cos(tau * 5.5);          // jousilauta: yksi ylitys
  const T = tyyppi === 'uppoaa' ? 0.35 : tyyppi === 'kelluu' ? 0.45 : tyyppi === 'katkeaa' ? 0.14 : 0.25;
  return 1 - Math.exp(-tau / T) * (1 + tau / T);                                              // kriittinen vaimennus
}
function muoto(tyyppi, e, s, j, k = 1, pc = 0) {
  switch (tyyppi) {
    case 'halkeaa': return { dy: -4 * e - (j ? 0 : 3 * e), dn: (j ? 8 : -8) * e };
    case 'keikahtaa': return { dy: (j ? 7 : -15) * e + (s - 0.5) * -10 * e, dn: 0 };
    case 'uppoaa': return { dy: -17 * e + 2 * Math.sin(s * 3 + j) * e, dn: 0 };
    case 'ponnahtaa': return { dy: (s - 0.62) * 62 * e * k, dn: 0 };
    case 'katkeaa': return { dy: -17 * e * (1 - Math.abs(2 * s - 1)), dn: 0 };
    case 'kelluu': {   // lankku 6 hajoaa neljäksi palaksi: palat sinkoutuvat eri suuntiin ja jäävät kellumaan
      const q = [[-0.7, 0.5, -0.5], [1.0, -0.4, 0.8], [-0.4, 0.9, -1.0], [0.8, -0.8, 0.6]][pc] || [0, 0, 0], pop = Math.sin(Math.PI * Math.min(e, 1));
      return { dy: -6 * e + (3 + 5 * Math.abs(q[0])) * pop, dn: 0, dz: (36 + 30 * q[0]) * e, du: 48 * q[1] * e, kierto: 0.45 * q[2] * e };
    }
    default: return { dy: 0, dn: 0 };
  }
}
const lankkuLoyda = (V, u) => { const L = V.lankut; let a = 0, b = L.length - 1; while (a < b) { const m = (a + b + 1) >> 1; if (L[m].a <= u) a = m; else b = m - 1; } return L[a]; };
// pinnan korkeus hänen kohdallaan (kahden lankun keskiarvo)
function pinta(V, t, u) {
  const pl = lankkuLoyda(V, u);
  if (!pl || pl.i < 0 || u > pl.b) return YK;
  const ty = TYYPIT[pl.i], e = asettuu(t - V.sf[pl.i] + (ENN[pl.i] || 0), ty), s = (u - pl.a) / (pl.b - pl.a), k = (pl.b - pl.a) / (3 * STEP);
  return YK + 0.5 * (muoto(ty, e, s, 0, k).dy + muoto(ty, e, s, 1, k).dy);
}

function kamera(t, S, V) {
  // Dolly-kamera (K.p3: mittakaava hahmon syvyydellä = 1 / (D - s)): lasketaan zoom niin, että hahmon kuvakoko on haluttu (zs) riippumatta siitä,
  // missä kohdassa vinoon kulkeva polku hän on; paikat ovat hahmon korkeuden (HK) osia: x = oikealle, y = ylös jaloista.
  const h = V.H(t), uh = h.u, X = Xu(uh), D = Du(uh), yRef = 540 + (HOR - 540) * D + (VR - HOR - pinta(V, t, uh));
  const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
  const f22 = V.ferm[3].loppu, f21 = V.ferm[2].alku;
  const e1 = smooth(V.tIn, V.sf[0], t);
  const e2 = smooth(V.sf[2] + 0.3, f21, t);
  const e3 = smooth(f22, V.sf[3], t);
  const e4 = smooth(V.sf[3], V.sf[4] - 1.0, t);
  // asemat [x, y] (HK:n osia): laaja (kamera nousee, ajaa sisään), kulku (rinnalla), koko vartalo (jalat mukana), matala (lankkujen tasalla), ponnistus
  const pL = [1.95, 1.12], pK = [0.7, 0.1], pP = [-0.05, 0.42], pM = [0.5, 0.34];
  let zs = lz(1, ZOOM.laaja, e1), x = pL[0], y = lerp(1.02, pL[1], e1);
  if (t > V.sf[0]) { const k = smooth(V.sf[0], V.sf[0] + 3.5, t); zs = lz(ZOOM.laaja, ZOOM.kulku, k); x = lerp(pL[0], pK[0], k); y = lerp(pL[1], pK[1], k); }
  if (t > V.sf[2]) { zs = lz(ZOOM.kulku, ZOOM.puoli, e2); x = lerp(pK[0], pP[0], e2); y = lerp(pK[1], pP[1], e2); }
  if (t > f22) { zs = lz(ZOOM.puoli, ZOOM.matala, e3); x = lerp(pP[0], pM[0], e3); y = lerp(pP[1], pM[1], e3); }
  if (t > V.sf[3]) zs = ZOOM.matala * (1 + 0.12 * e4);
  if (t > V.tPonn0) {   // ponnistus: pää, kädet ja lankku samassa kuvassa hänen noustessaan, sitten takaisin lankkujen tasalle
    const ein = smooth(V.tPonn0, V.hv[0], t), eout = smooth(V.tPonn1, V.bKortti + 0.4, t);
    const hy = ((h.headH * 0.98 - h.sink) / 7.5 - 0.18) / 2 - 0.05;
    const zA = lz(ZOOM.matala * 1.12, ZOOM.ponnistus, ein), zB = lz(ZOOM.ponnistus, ZOOM.loppu, eout);
    zs = eout > 0 ? zB : zA; x = lerp(pM[0], 0.2, ein); y = eout > 0 ? lerp(hy, 0.5, eout) : lerp(pM[1], hy, ein);
  }
  const zoom = 1 / (1 - D + 1 / zs);
  return { x: 960 + X + x * HK, y: yRef - y * HK, zoom, kehys: 0 };
}

function piirra(K, t, S, V) {
  const vaihe = V.vaihe.paikka(t);
  const urku = V.urku(t);
  const tuuliK = (viive) => clamp(0.1 + 1.0 * V.tuuliV.paikka(t - viive), -1, 1);
  const yS = (D) => K.horisontti + (K.vesiraja - K.horisontti) / D;
  const p3z = (X, Y, Z) => K.p3(X, Y, Z / F);
  const allikko = (c, X, D, R, vari) => {   // litteä ellipsi maan tasossa
    if (!K.nakyy(D)) return;
    const [x, y, k] = K.p3(X, 0, D), ry = R * k * (VR - HOR) / (F * D);
    c.fillStyle = vari; c.beginPath(); c.ellipse(x, y, Math.max(R * k, 0.1), Math.max(ry, 0.1), 0, 0, 2 * Math.PI); c.fill();
  };
  const vesiAllas = (c, px, py, rx, ry, alfa = 1) => {   // vesi peilaa taivasta (ei litteää mustaa kiekkoa): kaukoreuna vaalea, lähireuna tumma
    c.save(); c.globalAlpha = alfa; c.beginPath(); c.ellipse(px, py, rx, ry, 0, 0, 2 * Math.PI); c.clip();
    const g = c.createLinearGradient(0, py - ry, 0, py + ry);
    g.addColorStop(0, lerpVari(P.taivas[3], P.vesi, 0.5)); g.addColorStop(0.55, lerpVari(P.taivas[2], P.vesi, 0.62)); g.addColorStop(1, lerpVari(P.taivas[1], P.vesi, 0.72));
    c.fillStyle = g; c.fillRect(px - rx, py - ry, 2 * rx, 2 * ry); c.restore();
  };
  const rengas = (c, X, D, R, vari, lw) => {
    if (!K.nakyy(D)) return;
    const [x, y, k] = K.p3(X, 0, D), ry = R * k * (VR - HOR) / (F * D);
    c.strokeStyle = vari; c.lineWidth = lw; c.beginPath(); c.ellipse(x, y, Math.max(R * k, 0.1), Math.max(ry, 0.1), 0, 0, 2 * Math.PI); c.stroke();
  };
  const hh = V.H(t), uh = hh.u, Dh = Du(uh), Xh = Xu(uh);

  // taivas: lyijy ylhäällä, aamun vaalea okranharmaa kaista horisontissa (valo oikealla)
  K.taso(100, (c) => {
    K.taivas(c, { kaistat: [{ y: 0, vari: P.taivas[0] }, { y: 190, vari: P.taivas[1] }, { y: 330, vari: P.taivas[2] }, { y: 420, vari: P.taivas[3] }] });
    K.pilvi(c, { x: 520, y: 150, l: 760, k: 44, siemen: 4, vari: '#A3AAB1', varjo: '#8A929C' });
    K.pilvi(c, { x: 1500, y: 270, l: 900, k: 34, siemen: 9, vari: '#C6C8C5', varjo: '#ABB1B5' });
    K.pilvi(c, { x: 260, y: 380, l: 600, k: 22, siemen: 13, vari: '#DDD6C6', varjo: '#C3C2BA' });
  });
  // suon pinta (maailma): kaistat syvyyksittäin; urkupisteessä litteä musta pinta (ei väreitä), allikot ja niiden väre muuten
  K.maailma(50, (c) => {
    const rajat = [[60, P.suo[0]], [5, P.suo[1]], [2.4, P.suo[2]], [1.3, P.suo[3]], [0.7, P.suo[4]]];
    rajat.forEach(([D, vari], bi) => { const y = D > 50 ? K.p3(0, 0, 1e4)[1] : K.p3(0, 0, D)[1]; c.fillStyle = urku > 0.001 ? lerpVari(vari, MUSTA[bi], urku) : vari; c.fillRect(-3000, y, 9000, 5000); });
    for (let i = 0; i < 46; i++) {
      const D = 0.55 + 9 * hash(i * 3.17) ** 1.7, X = -2400 + 4800 * hash(i * 7.31), R = (60 + 260 * hash(i * 1.9)) * (0.6 + 0.25 * D);
      if (urku > 0.999) continue;
      allikko(c, X, D, R, P.vesi);
      if (K.nakyy(D)) {   // veden pinta = taivaan pystypeilaus (hieman tummennettuna): kaukoreuna heijastaa horisontin vaaleaa kaistaa, lähireuna ylempää taivasta; kaukorannan metsä tumma, pehmeä reuna, väre jousten (vaihe) mukana
        const [px, py, pk] = K.p3(X, 0, D), rx = Math.max(R * pk, 0.1), ry = Math.max(R * pk * (VR - HOR) / (F * D), 0.1);
        c.save(); c.globalAlpha = 1 - urku; c.beginPath(); c.ellipse(px, py, rx, ry, 0, 0, 2 * Math.PI); c.clip();
        const gs = c.createLinearGradient(0, py - ry, 0, py + ry);
        gs.addColorStop(0, lerpVari(P.taivas[3], P.vesi, 0.36)); gs.addColorStop(0.55, lerpVari(P.taivas[2], P.vesi, 0.44)); gs.addColorStop(1, lerpVari(P.taivas[1], P.vesi, 0.52));
        c.fillStyle = gs; c.fillRect(px - rx, py - ry, 2 * rx, 2 * ry);
        const gm = c.createLinearGradient(0, py - ry, 0, py + ry * 0.2); gm.addColorStop(0, lerpVari(P.metsa2, P.vesi, 0.45)); gm.addColorStop(1, 'rgba(37,43,48,0)');
        c.fillStyle = gm; c.beginPath(); c.moveTo(px - rx, py - ry);
        for (let j = 0; j <= 16; j++) c.lineTo(px - rx + 2 * rx * j / 16 + 1.6 * pk * Math.sin(vaihe * 0.9 + j * 1.3 + i), py - ry + ry * (0.3 + 0.5 * hash(i * 3.1 + j * 1.7)) * (j % 2 ? 1 : 0.55));
        c.lineTo(px + rx, py - ry); c.closePath(); c.fill();
        c.restore();
      }
      // taivaan heijastus allikossa: vaalea viiva, väre kulkee jousten mukana (urkupisteessä pinta on tasainen)
      if (!K.nakyy(D)) continue;
      const [x, y, k] = K.p3(X + 18 * Math.sin(vaihe * 0.7 + i), 0, D), l = R * k * (0.5 + 0.3 * Math.sin(vaihe * 0.5 + i * 1.3));
      c.globalAlpha = 1 - urku; c.fillStyle = P.vesiKiilto; c.fillRect(x - l * 0.6, y - Math.max(1, 1.5 * k) * 0.5, l, Math.max(1, 1.5 * k)); c.globalAlpha = 1;
    }
    // sara: tupsut maan tasossa (tuuli = jouset)
    const tw = tuuliK(0.6);
    c.globalAlpha = 1 - urku;
    for (let i = 0; i < 130; i++) {
      const D = 0.6 + 5 * hash(i * 5.3) ** 1.5, X = -2200 + 4400 * hash(i * 2.9);
      if (!K.nakyy(D)) continue;
      const [x, y, k] = K.p3(X, 0, D), h = (16 + 22 * hash(i * 8.1)) * k;
      c.strokeStyle = hash(i * 4.4) > 0.4 ? P.sara : P.saraV; c.lineWidth = Math.max(0.8, 1.6 * k);
      c.beginPath();
      for (let j = -2; j <= 2; j++) { c.moveTo(x + j * 2.2 * k, y); c.quadraticCurveTo(x + j * 3 * k, y - h * 0.6, x + j * 5 * k + tw * h * 0.35, y - h + Math.abs(tw) * h * 0.1); }
      c.stroke();
    }
    c.globalAlpha = 1;
    // renkaat vedessä: cuessa yksi rengas (subito_f lankun kohdalle, matala_askel_016 koko pinnalle, vetäisyjen iskut)
    const rengasLista = [];
    V.sf.forEach((ts, i) => { const pl = V.lankut.find((q) => q.i === i); const um = i === 4 ? V.H(ts).u : (pl.a + pl.b) / 2; rengasLista.push([ts, Xu(um), Du(um), i === 4 ? 1.0 : 0.6]); });
    const u4 = V.H(V.sf[4]).u;
    rengasLista.push([V.matalaAskel, Xu(u4), Du(u4), 1.5]);
    V.hv.forEach((b) => { const ub = V.H(b).u; rengasLista.push([b, Xu(ub), Du(ub), 0.55]); });
    for (const [ts, X, D, voima] of rengasLista) {
      const tau = t - ts;
      if (tau < 0 || tau > 2.4) continue;
      for (let r = 0; r < 2; r++) {
        const ta = tau - 0.28 * r; if (ta < 0) continue;
        const R = (30 + 300 * voima * (1 - Math.exp(-ta / 0.8))), a = 0.65 * Math.exp(-ta / 0.9) * (r ? 0.6 : 1) * (0.35 + 0.65 * urku);
        rengas(c, X, D, R, `rgba(185,195,200,${a})`, Math.max(1.2, 2.2 * K.p3(X, 0, D)[2]));
      }
    }
  });
  // kaukainen metsä horisontissa, sumu sen edessä
  K.taso(12, (c) => (c.beginPath(), c.rect(-9e3, -9e3, 3e4, 9e3 + yS(12) + 2), c.clip(), K.metsanreuna(c, { x0: -1800, x1: 3800, y: yS(12) + 2, h: 42, siemen: 3, vari: P.metsa, valoVari: P.metsaValo, valo: 2, tiheys: 1.4 })));
  const torvi = V.torvet(t);
  K.taso(9, (c) => { c.fillStyle = P.sumu2; c.globalAlpha = clamp(0.8 + 0.35 * torvi, 0, 1); const y = yS(9); c.beginPath(); c.moveTo(-1500, y + 30); for (let x = -1500; x <= 3500; x += 40) c.lineTo(x, y - 14 - 8 * Math.sin(x * 0.004 + vaihe * 0.15)); c.lineTo(3500, y + 30); c.fill(); c.globalAlpha = 1; });
  K.taso(7, (c) => (c.beginPath(), c.rect(-9e3, -9e3, 3e4, 9e3 + yS(7) + 2), c.clip(), K.metsanreuna(c, { x0: -1800, x1: 900, y: yS(7) + 2, h: 70, siemen: 8, vari: P.metsa2, valoVari: P.metsaValo, valo: 2, tiheys: 1.2 })));
  // kitumännyt kaukana
  K.taso(6, (c) => { for (const [x, h, s] of [[160, 90, 1], [420, 70, 2], [1640, 85, 3], [1790, 60, 4], [2050, 95, 5]]) K.manty(c, { x, y: yS(6) + 2, h, siemen: s, tuuli: tuuliK(1.0) * 0.5, vari: P.manty, valoVari: P.mantyValo }); });

  // hahmon piirto (sama funktio hahmolle ja peilikuvalle)
  const hahmoPiirto = (c, tila, flipY, alfa) => {
    const u = tila.u, D = Du(u), X = Xu(u), pk = pinta(V, flipY === undefined ? t : t, u);
    const [x, y, k] = K.p3(X, pk, D), korkeus = HK * k, Hpx = korkeus / 7.5;
    const w = (d) => 0.25 + 0.5 * V.tuuliH(t - d);
    const ylos = tila.sink * Hpx;
    c.save();
    if (flipY !== undefined) {   // peilikuva: peilataan veden pinnan (Y = 0) suhteen
      const yw = K.p3(X, 0, D)[1];
      c.translate(0, 2 * yw); c.scale(1, -1); c.globalAlpha = alfa;
    }
    if (tila.sink > 0.001 && flipY === undefined) { c.beginPath(); c.rect(-1e5, -1e5, 2e5, 1e5 + y + 6 * k); c.clip(); }
    K.hahmo(c, { x, y: y + ylos, korkeus, suunta: 1, asento: tila.asento, tuuli: w(0), tuuliHelma: w(0.55), tuuliTukka: w(0.2), varjoAlfa: flipY === undefined ? 0.4 : 0 });
    c.restore();
    return { x, y, k, Hpx };
  };

  // pitkospuut: syvyysryhmissä (sumu kerrosten välissä); kaukaiset osat haalistuvat portaittain sumun sävyyn
  const lankut = (Dmin, Dmax, peili) => (c) => {
    if (peili && urku > 0.02 && Dh >= Dmin && Dh < Dmax) {   // kaanon: peilikuva vedessä, puoli iskuväliä jäljessä
      const tt = t - V.viive(t);
      hahmoPiirto(c, V.H(tt), 'peili', 0.5 * urku);
    }
    for (let k = V.lankut.length - 1; k >= 0; k--) {
      const pl = V.lankut[k], len = pl.b - pl.a, um = (pl.a + pl.b) / 2, Dm = Du(um);
      if (Dm < Dmin || Dm >= Dmax || !K.nakyy(Dm - 0.05)) continue;
      const ty = pl.i >= 0 ? TYYPIT[pl.i] : null, tau = ty ? t - V.sf[pl.i] + (ENN[pl.i] || 0) : -1, e = ty ? asettuu(tau, ty) : 0, kk = len / (3 * STEP);
      const haalea = Dm > 6 ? 0.8 : Dm > 3.4 ? 0.55 : Dm > 1.9 ? 0.25 : 0;
      // allikko leviää pettäneen lankun alle
      if (ty && tau > 0) { const [Xm, Zm] = PL.kohta(um), Ra = 0.35 * 3 * STEP + 0.55 * 3 * STEP * smooth(0, 1.5, tau); if (K.nakyy(Zm / F)) { const [ax, ay, ak] = K.p3(Xm, 0, Zm / F); vesiAllas(c, ax, ay, Math.max(Ra * ak, 0.1), Math.max(Ra * ak * (VR - HOR) / Zm, 0.1), Math.min(1, 0.9 * smooth(0, 0.6, tau)) * (1 - 0.85 * urku)); } }
      // ---- pitkospuut: kaksi pitkittäistä lankkua poikkipuiden (aluspuiden) päällä; harmaantunut puu, jatkokset limittäin ----
      const edT = k > 0 && V.lankut[k - 1].i < 0, seurT = k < V.lankut.length - 1 && V.lankut[k + 1].i < 0;
      const HS = YK - PAK, SW = LEV + 17;   // aluspuun korkeus ja puolipituus (työntyy lankkujen sivuille)
      const piste = (s, a, b, Y) => { const [X0, Z0, dx, dz] = PL.kohta(pl.a + s * len); return p3z(X0 + dx * a - dz * b, Y, Z0 + dz * a + dx * b); };
      const vari = (a) => (haalea ? lerpVari(a, '#BFC2BF', haalea) : a);
      // heittovarjo suolle (valo oikealta -> varjo vasemmalle), vain ehjät lankut
      if (!ty || e < 0.02) {
        const g = [piste(0, 0, -LEV - 5, 0), piste(1, 0, -LEV - 5, 0), piste(1, 0, LEV + 5, 0), piste(0, 0, LEV + 5, 0)], sk = g[0][2];
        c.save(); c.globalCompositeOperation = 'multiply'; c.globalAlpha = 0.42; c.fillStyle = '#363D47'; c.translate(K.valo.heitto[0] * YK * sk, K.valo.heitto[1] * YK * sk);
        c.beginPath(); g.forEach((q, ii) => (ii ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.closePath(); c.fill(); c.restore();
      }
      // aluspuut jatkoksilla ja keskellä (maassa, eivät liiku)
      for (const s of (k === V.lankut.length - 1 ? [0, 0.5, 1] : [0, 0.5])) {
        const Hh = 8, cs = [[-Hh, -SW], [Hh, -SW], [Hh, SW], [-Hh, SW]], fs = [];
        const quad = (pts, col) => fs.push({ pts, col, z: pts.reduce((m, q) => m + q[3], 0) / 4 });
        const P3 = (a, b, Y) => { const q = piste(s, a, b, Y); const [, Z0, dx, dz] = PL.kohta(pl.a + s * len); return [q[0], q[1], q[2], Z0 + dz * a + dx * b + Y * 0.001]; };
        for (let m = 0; m < 4; m++) { const A = cs[m], B = cs[(m + 1) % 4]; quad([P3(A[0], A[1], 0), P3(B[0], B[1], 0), P3(B[0], B[1], HS), P3(A[0], A[1], HS)], m % 2 ? '#3A3631' : '#48433D'); }
        fs.sort((p, q) => q.z - p.z);
        for (const f of fs) { c.fillStyle = vari(f.col); c.beginPath(); f.pts.forEach((q, ii) => (ii ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.closePath(); c.fill(); }
        const top = cs.map(([a, b]) => P3(a, b, HS)); c.fillStyle = vari('#47423C'); c.beginPath(); top.forEach((q, ii) => (ii ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.closePath(); c.fill();
      }
      const osat = ty === 'katkeaa' ? [[0.02, 0.47], [0.53, 0.98]] : ty === 'kelluu' ? [[0.02, 0.25], [0.27, 0.5], [0.52, 0.75], [0.77, 0.98]] : [[0.02, 0.98]];
      for (const j of [1, 0]) for (const [pc, [s00, s11]] of osat.entries()) {
        // jatkokset limittäin: lähempi lankku (j = 0) jatkuu täyttölankkujen ketjussa puolen lankun verran siirrettynä
        let s0 = s00, s1 = s11;
        // (Niko P43/14: limitetty jatkos piirtyi naapurilankun päälle epäloogisesti -> molemmat lankut päättyvät samalle aluspuulle)
        const ohut = ty === 'halkeaa' && j === 0 && e > 0.02;
        const kaistat = ohut ? [[-0.5, -0.04], [0.04, 0.5]] : [[-0.5, 0.5]];
        for (const [w0, w1] of kaistat) {
          const pts = (Y0, w) => {   // kannen reuna w (-0.5 lähi .. 0.5 kauko) pituudelta s0..s1
            const o = [];
            for (let m = 0; m <= 6; m++) {
              const s = lerp(s0, s1, m / 6), mu = ty ? muoto(ty, e, Math.min(Math.max(s, 0), 1), j, kk, pc) : { dy: 0, dn: 0 };
              const [X0, Z0, dx, dz] = PL.kohta(pl.a + s * len + (mu.du || 0));
              let nx = -dz, nz = dx, X = X0, Z = Z0;
              if (mu.dz) { Z += mu.dz; const kr = mu.kierto * (s - 0.5) * len; X += kr * nx * 0.5; Z += kr * nz * 0.5; }
              const off = (j ? 1 : -1) * (LEV * 0.5 + 5) + w * LEV + (ohut ? Math.sign(w) * (mu.dn || 0) : (mu.dn || 0));
              const bob = ty === 'kelluu' ? 1.5 * Math.sin(vaihe * 1.3 + s * 2 + pc) * e : 0;
              o.push(p3z(X + nx * off, Y0 + mu.dy + bob, Z + nz * off));
            }
            return o;
          };
          const lahi = pts(YK, w0), kauko = pts(YK, w1), ala = pts(YK - PAK, w0);
          const ru = hash(pl.a * 0.0137 + j * 3.1 + pc * 1.3), puu = lerpVari(P.kansi, '#8F8A80', 0.15 + 0.5 * ru), puuV = lerpVari(P.kansiV, '#6E695F', 0.15 + 0.5 * ru);
          c.fillStyle = vari(P.kylki); c.beginPath(); lahi.forEach((q, ii) => (ii ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); for (let ii = ala.length - 1; ii >= 0; ii--) c.lineTo(ala[ii][0], ala[ii][1]); c.fill();
          c.fillStyle = vari(j ? puuV : puu); c.beginPath(); lahi.forEach((q, ii) => (ii ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); for (let ii = kauko.length - 1; ii >= 0; ii--) c.lineTo(kauko[ii][0], kauko[ii][1]); c.fill();
          // syyt (pituussuunnassa), kolmas jatkosaumassa ja naulat aluspuiden kohdalla
          const sk = lahi[0][2], lw = Math.max(0.6, 1.0 * sk);
          c.strokeStyle = 'rgba(60,56,50,0.32)'; c.lineWidth = lw;
          for (const f of [0.3, 0.68]) { c.beginPath(); lahi.forEach((q, ii) => { const r = kauko[ii]; const x = lerp(q[0], r[0], f), y = lerp(q[1], r[1], f); ii ? c.lineTo(x, y) : c.moveTo(x, y); }); c.stroke(); }
          c.strokeStyle = 'rgba(38,35,31,0.75)'; c.lineWidth = Math.max(0.8, 1.4 * sk); c.beginPath(); c.moveTo(lahi[0][0], lahi[0][1]); c.lineTo(kauko[0][0], kauko[0][1]); c.stroke();
          c.fillStyle = 'rgba(40,36,32,0.8)';
          for (const m of [0.5, ohut ? 0.5 : 5.5]) { const i0 = Math.floor(m), q = lahi[i0], r = kauko[i0]; c.beginPath(); c.arc((q[0] + r[0]) / 2, (q[1] + r[1]) / 2, Math.max(0.8, 1.6 * sk), 0, 2 * Math.PI); c.fill(); }
          // musta vesi nousee raosta kannen päälle (pettänyt lankku)
          if (ty && tau > 0) {
            const nous = smooth(0, 1.2, tau), lev = 0.12 + 0.42 * smooth(0, 1.5, tau), sk2 = ty === 'ponnahtaa' ? 0.1 : ty === 'katkeaa' ? 0.5 : 0.45;
            const sel = (arr) => arr.filter((_, ii) => Math.abs(lerp(s0, s1, ii / 6) - sk2) <= lev + 0.09);
            const a1 = sel(lahi), a2 = sel(kauko);
            if (a1.length > 1) {
              c.globalAlpha = 0.9 * nous; c.fillStyle = P.vesi; c.beginPath(); a1.forEach((q, ii) => (ii ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); for (let ii = a2.length - 1; ii >= 0; ii--) c.lineTo(a2[ii][0], a2[ii][1]); c.fill();
              c.strokeStyle = P.vesiValo; c.lineWidth = Math.max(0.8, 1.4 * a1[0][2]); c.beginPath(); a2.forEach((q, ii) => (ii ? c.lineTo(q[0], q[1] + 1.5 * q[2]) : c.moveTo(q[0], q[1] + 1.5 * q[2]))); c.stroke();
              c.globalAlpha = 1;
            }
          }
        }
      }
    }
  };
  K.maailma(8, lankut(6, 99, false));
  K.taso(5.8, (c) => { c.fillStyle = P.sumu; const y = yS(5.8); c.beginPath(); c.moveTo(-1500, y + 40); for (let x = -1500; x <= 3500; x += 40) c.lineTo(x + 30 * Math.sin(vaihe * 0.1), y - 22 - 10 * Math.sin(x * 0.006 + 1 + vaihe * 0.12)); c.lineTo(3500, y + 40); c.fill(); });
  K.maailma(3.4, lankut(3.4, 6, false));
  K.taso(3.3, (c) => { for (const [x, h, s] of [[90, 170, 7], [1730, 150, 8], [1960, 210, 9]]) K.manty(c, { x, y: yS(3.3) + 2, h, siemen: s, tuuli: tuuliK(0.8) * 0.5, vari: P.manty, valoVari: P.mantyValo }); });
  K.taso(3.0, (c) => { c.fillStyle = P.sumu2; const y = yS(3.0); c.beginPath(); c.moveTo(-1500, y + 50); for (let x = -1500; x <= 3500; x += 40) c.lineTo(x - 40 * Math.sin(vaihe * 0.08), y - 12 - 9 * Math.sin(x * 0.005 + 2 + vaihe * 0.1)); c.lineTo(3500, y + 50); c.fill(); });
  K.maailma(1.9, lankut(1.9, 3.4, false));
  K.taso(1.85, (c) => K.manty(c, { x: 1680, y: yS(1.85) + 2, h: 300, siemen: 12, tuuli: tuuliK(0.6) * 0.5, vari: P.manty, valoVari: P.mantyValo }));
  K.maailma(Dh + 0.01, lankut(0, 1.9, true));   // lankut hänen syvyydellään: jalat lankuilla

  // Kullervo pitkospuilla
  K.taso(Dh - 0.001, (c) => {
    const [x, y] = K.tasolle(K.p3(Xh, pinta(V, t, uh), Dh), Dh);
    const korkeus = HK / Dh, Hpx = korkeus / 7.5;
    const w = (d) => 0.25 + 0.5 * V.tuuliH(t - d);
    c.save();
    if (hh.sink > 0.001) { c.beginPath(); c.rect(-1e5, -1e5, 2e5, 1e5 + y + 6 / Dh); c.clip(); }
    K.hahmo(c, { x, y: y + hh.sink * Hpx, korkeus, suunta: 1, asento: hh.asento, tuuli: w(0), tuuliHelma: w(0.55), tuuliTukka: w(0.2), varjoAlfa: 0.4 });
    c.restore();
    // vesi sulkeutuu hänen ympärille (polvia myöten suossa): litteä tumma allas ja kiiltoviiva leikkausreunalla
    if (hh.sink > 0.001) {
      const lev = Hpx * 3.4, ry = Hpx * 0.55 * Math.min(1, hh.sink * 1.5);
      vesiAllas(c, x + Hpx * 0.1, y + 3 / Dh, lev, ry, 0.95);
      c.strokeStyle = P.vesiKiilto; c.globalAlpha = 0.55; c.lineWidth = Math.max(1, Hpx * 0.07);
      c.beginPath(); c.ellipse(x + Hpx * 0.1, y + 3 / Dh, lev * 0.92, ry * 0.8, 0, 0.1 * Math.PI, 0.9 * Math.PI); c.stroke(); c.globalAlpha = 1;
    }
  });

  // roiskeet (ballistiset, g = 9,8 m/s2 pään mitoissa) ja kortista valuva vesi: lähimpänä kameraa, hahmon päällä
  K.maailma(0.93, (c) => {
    const [px0, py0, k0] = K.p3(Xh, pinta(V, t, uh), Dh), Hpx = HK * k0 / 7.5;
    const pisara = (x, y, r, a, vx = 0, vy = 1, pit = 0) => {   // pisara: lyhyt viiru liikesuuntaan (kaareva rata, ei kuplia)
      c.globalAlpha = a; c.strokeStyle = '#C3CFD6'; c.fillStyle = '#C3CFD6'; c.lineCap = 'round'; c.lineWidth = Math.max(r * 1.4, 1);
      const l = Math.hypot(vx, vy) || 1;
      c.beginPath(); c.moveTo(x - (vx / l) * pit, y - (vy / l) * pit); c.lineTo(x, y); c.stroke();
      c.beginPath(); c.arc(x, y, Math.max(r * 0.8, 0.7), 0, 2 * Math.PI); c.fill(); c.globalAlpha = 1;
    };
    const roiske = (ts, X, D, Y0, n, siemen, v0, leveys) => {
      const tau = t - ts; if (tau < 0 || tau > 1.4) return;
      const [, , kk] = K.p3(X, 0, D), g = G_PAA * PAA;
      for (let i = 0; i < n; i++) {
        const vx = (hash(siemen + i * 1.7) - 0.5) * 2 * leveys, vy = v0 * (0.45 + 0.75 * hash(siemen * 3 + i * 2.3));
        const Y = Y0 + vy * tau - 0.5 * g * tau * tau;
        if (Y < 0) continue;
        const dx0 = (hash(siemen + i) - 0.5) * 30, Yp = Y0 + vy * (tau - 0.04) - 0.5 * g * (tau - 0.04) ** 2;
        const [x, y] = K.p3(X + vx * tau + dx0, Y, D), [xp, yp] = K.p3(X + vx * (tau - 0.04) + dx0, Math.max(Yp, 0), D);
        pisara(x, y, (1.6 + 1.8 * hash(i * 5.1 + siemen)) * kk, clamp(1 - tau / 1.4, 0, 1) ** 0.5, x - xp, y - yp, Math.hypot(x - xp, y - yp) * 1.2);
      }
    };
    // lankun raosta: pieni roiske per subito; putoaminen: iso roiske; vetäisyt: vesi valuu vaatteista
    V.sf.forEach((ts, i) => { if (i === 4) return; const pl = V.lankut.find((q) => q.i === i), um = (pl.a + pl.b) / 2; roiske(ts, Xu(um), Du(um), YK, 6, 11 + i * 7, 330, 90); });
    const u4 = V.H(V.sf[4]).u;
    roiske(V.sf[4], Xu(u4), Du(u4), YK, 22, 61, 420, 160);
    roiske(V.matalaAskel, Xu(u4), Du(u4), 0, 10, 83, 300, 140);
    V.hv.forEach((b, k) => { const ub = V.H(b).u; roiske(b, Xu(ub), Du(ub), YK + 12, 8, 101 + k * 13, 260, 100); });
    // kortti: vesi valuu (enintään 1,5 s): 14 tippaa, väli = iskuväli / 8
    if (hh.kortti > 0.02) {
      const ib = V.iskut.filter((x) => x > V.bKortti)[0] - V.bKortti, vali = ib / 8;
      const sx = px0 + Hpx * 2.15, sy = py0 - Hpx * (hh.headH - 1.9);
      for (let i = 0; i < 14; i++) {
        const tau = t - (V.bKortti + 0.3 + i * vali); if (tau < 0 || tau > 0.9) continue;
        const dx = (hash(i * 3.3) - 0.5) * Hpx * 0.8, y = sy + 0.5 * G_PAA * Hpx * tau * tau;
        if (y > py0 + Hpx * 0.2) continue;
        pisara(sx + dx, y + Hpx * 0.4, Hpx * 0.06, 0.95, 0, 1, Hpx * (0.12 + 0.5 * G_PAA * tau * 0.02));
      }
    }
  });

  // etuala: kitumänty oikealla, kuusten latvat alhaalla (kamera nousee niiden ohi)
  K.taso(0.72, (c) => K.manty(c, { x: 1830, y: 1250, h: 900, siemen: 21, tuuli: tuuliK(0.4) * 0.5, vari: P.manty, valoVari: P.mantyValo }));
  K.taso(0.4, (c) => {
    K.kuusi(c, { x: 120, y: 1700, h: 900, siemen: 3, tuuli: tuuliK(0.3), vari: P.kuusi, valoVari: P.kuusiValo, leveys: 0.36 });
    K.kuusi(c, { x: 1640, y: 1820, h: 820, siemen: 6, tuuli: tuuliK(0.35), vari: P.kuusi, valoVari: P.kuusiValo, leveys: 0.34 });
    K.kuusi(c, { x: -60, y: 1560, h: 760, siemen: 9, tuuli: tuuliK(0.25), vari: P.kuusi, valoVari: P.kuusiValo });
  });
}

const kortti = teeKortti({
  id: 'k10', otsikko: 'Pitkospuut · marraskuu', paletti: P,
  valo: { kohti: [0.92, -0.38], vari: '#E2DACA', varjo: '#363D47', heitto: [-0.55, 0.1], reuna: 0.45, savy: 0.14 },
  horisontti: HOR, vesiraja: VR,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
