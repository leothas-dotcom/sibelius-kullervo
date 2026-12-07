// k20 "Revontulet" (sama katu) – kooda_c, F-duuri. HÄN HALUAA päästää irti · TEKEE: kädet laskeutuvat uhmasta, nyrkit aukeavat sormi sormelta,
// hän katsoo käsiään (kämmenet ylös), nostaa katseen vihreään taivaaseen, antaa kätensä valua alas, seuraa katseella verhon kasaantumista,
// vajoaa istumaan · ESTE: ote ei herpoa heti (nyrkit pysyvät kiinni, kun kädet jo laskevat), verho vie mukanaan sen, mitä hän huusi · TUNNE: uhma -> helpotus -> ihmetys -> tyhjyys.
// Punainen (K19:n säästetty väri) on tässä vain jäännösvaloa: se kääntyy kellanvihreäksi #A6E878 accelerando_013:ssa eikä palaa.
// Ei reunusta (jatkuu K19:n kuvasta). Ei käännöksiä: hän katsoo koko ajan oikealle (ei peilausta). Kirjasto: kortti.js + katu.js.
// Käyttö: visual/index.html?kohtaus=k20
//
// VALO (saannot 13b): (1) revontulien verho taivaalla = laaja hajavalo hänen edessään oikealla (sävy punainen -> vihreä; ei teräviä varjoja),
// (2) kuu vasemmalla ylhäällä = heittovarjojen suunta (varjot oikealle alas, kaikilla samaan suuntaan), (3) kynttiläikkunat (T4/T5) oikealla
// = lämmin valo hänen kasvoillaan kun revontulet sammuvat. Vastavalossa (selkäpuoli) hän on tumma; reunavalo seuraa verhon sävyä.
//
// ANKKURITAULUKKO (CLAUDE.md 1)
//   näkyvä asia / liike                          | cue / kanava                              | aikavakio
//   kamera: K19:n puolikuva -> leveä kuva        | accelerando_013.alku .. fermaatti_049.alku +1.0 s | smoothstep, zoom logaritmisesti
//   kamera: leveä kuva -> puolikuva (K21:n alku) | pudotus_005 -0.2 s .. tauko_004.loppu        | smoothstep
//   punainen -> kellanvihreä raja valuu ylhäältä | accelerando_013 (alku .. loppu)              | raja kulkee näkyvän taivaan yli, sitten piiloon
//   lumi, katot ja talot vihreiksi               | accelerando_013 +0.8 s .. loppu +0.5 s        |
//   jalat koolle (haara-asento ei saa näyttää askeleelta) | accelerando_013.alku +0.1 .. +1.4 s  | smoothstep
//   kädet laskeutuvat uhmasta, pää alas          | accelerando_013.alku .. fermaatti_049.alku    | smoothstep (1.1 s)
//   nyrkit aukeavat: lähikäsi, kaukokäsi +0.35 s | fermaatti_049.alku +0.2 .. +1.1 s             | smoothstep
//   kämmenet ylös, katse käsissä                 | fermaatti_049 (alku .. loppu) +0.4 s          | smoothstep
//   katse nousee vihreään taivaaseen             | accelerando_013.loppu -1.3 s .. loppu         | smoothstep
//   kädet valuvat alas, kämmenet pysyvät auki    | aksentti_B_252 .. aksentti_B_253 +1.2 s       | smoothstep
//   liekit painuvat W3:ssa                       | aksentti_B_252 (korkea isku)                  | 0.9 s
//   verhon laskokset elävät (jouset)             | tremolo_ehdokas_014 (alku .. loppu) x orkesteri_aanekkyys | S.voima massa 1.5
//   verho taittuu kasaan horisonttiin, pää seuraa | aksentti_A_071                               | 0.9 s
//   verho sammuu, vihreä valo pois               | pudotus_005                                   | 0.6 s
//   hän vajoaa istumaan                          | pudotus_005 .. tauko_004.loppu                | smoothstep (ASENNOT.mattas, ei mätästä)
//   lumisade (kaksi kerrosta) ja tuuli vaimenevat                 | dim_aalto_045, subito_p_014 (orkesteri_aanekkyys S.pehmea) |
//   hengitys (olkapäät, höyry)                   | hengitysaika (pysähtyy hiljaisuuksissa)       | jakso 3.4 s
//   liekit lepattavat, lippu elää                | orkesteri_aanekkyys S.voima                    |
// Pisin väli ilman hänen tekoaan: ~1,0 s (verho kasaantuu, hän pitää katseen ylhäällä ennen A_071:ää).
import { teeKortti, clamp, lerp, smooth } from '../kortti.js';
import { ASENNOT, sekoitaAsento } from '../keho.js';
import { ILMEET, sekoita as sekoitaIlme } from '../hahmo.js';
import { piirraKatu, aikataulu, HAHMO, HOR, VR, yS, LASKOKSET, sek, valaise, PALETTI } from './katu.js';
import { UHMA } from './k19.js';

const VALO = { kohti: [-0.85, -0.35], vari: '#C9D8F0', varjo: '#2A3560', heitto: [0.5, 0.1], reuna: 0.5, savy: 0.3 };
export const ISTUU = { ...ASENNOT.mattas, istuinLaji: 'ei', ilme: 'tyhja' };

// kamera: alku = K19:n loppu, loppu = K21:n alku; keskellä leveä kuva (taivas ja hän), jossa hän on yli 30 % kuvan korkeudesta
const KAM_ALKU = { x: 1480, y: 690, z: 2.75 }, KAM_LEVEA = { x: 1439, y: 643, z: 2.0 }, KAM_LOPPU = { x: 1492, y: 696, z: 2.79 };
const il = (nimi, yli = {}) => ({ ...ILMEET[nimi], ...yli });
const E = {
  uhma: ILMEET.uhma,
  helpotus: il('lepo', { luomiAukko: 0.5, kulmaSisa: 0.3, kulmaKurtistus: 0, suuAukko: 0.16, suuKaari: -0.08, katseX: 0.1, katseY: 0.3, nyokkays: 0.2 }),
  kammenet: il('lepo', { luomiAukko: 0.34, katseY: 0.65, kulmaSisa: 0.5, kulmaUlko: -0.1, suuKaari: -0.05, suuAukko: 0.05, nyokkays: 0.35 }),
  taivas: il('ihmetys', { luomiAukko: 0.8, kulmaSisa: 0.45, kulmaUlko: 0.45, katseX: 0.3, katseY: -0.45, suuAukko: 0.14, suuLeveys: -0.2, leukaAlas: 0.15, nyokkays: -0.25 }),
  tyhja: ILMEET.tyhja,
  suru: il('suru', { luomiAukko: 0.3, katseY: 0.1 }),
  uupumus: ILMEET.uupumus,
};

function valmistele(S) {
  const c = (id) => S.cue(id), AT = aikataulu(S);
  const tA = S.aikaAnkkurista('kooda_c'), acc = c('accelerando_013'), f49 = c('fermaatti_049');
  const tA071 = c('aksentti_A_071').t, tP = c('pudotus_005').t, tau4 = c('tauko_004'), tB252 = c('aksentti_B_252').t, tB253 = c('aksentti_B_253').t;
  const trem = c('tremolo_ehdokas_014');
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const vaihe = S.voima((t) => 0.2 + A(t), { massa: 1.5, kitka: 1 });
  const lepatus = S.voima((t) => 0.6 + 2 * A(t), { massa: 0.5, kitka: 1 });
  const taso = S.pehmea('orkesteri_aanekkyys', 0.2, 1.2);
  const lumiAika = S.voima((t) => 0.3 + 1.2 * A(t), { massa: 2, kitka: 1.5 });
  return { AT, lumiAika, tA, acc, f49, tA071, tP, tau4, tB252, tB253, trem, vaihe, lepatus, taso };
}

function kamera(t, S, V) {
  const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
  const ulos = smooth(V.acc.t, V.f49.t + 1.0, t), sisaan = smooth(V.tP - 0.2, V.tau4.loppu, t);
  const aja = (a, b, k) => ({ x: lerp(a.x, b.x, k), y: lerp(a.y, b.y, k), z: lz(a.z, b.z, k) });
  const w = aja(KAM_ALKU, KAM_LEVEA, ulos);
  // hidas ajelehtiminen leveässä kuvassa (kitka, ei pysähdystä)
  const dr = smooth(V.f49.t + 1.0, V.tP, t);
  w.x += 14 * dr; w.y -= 6 * dr;
  const k = aja(w, KAM_LOPPU, sisaan);
  return { x: k.x, y: k.y, zoom: k.z, kehys: 0 };
}

function asento(t, S, V) {
  const e = (a, b) => smooth(a, b, t);
  const f = V.f49;
  // vaiheet
  const luovu = e(V.acc.t, f.t);                         // kädet alas, nyrkit kiinni
  const kamm = e(f.t, f.loppu + 0.4);                    // kädet eteen kämmenet ylös
  const nosta = e(V.acc.loppu - 1.3, V.acc.loppu);       // katse taivaalle
  const valu = e(V.tB252, V.tB253 + 1.2);                // kädet valuvat alas
  const seuraa = e(V.tA071, V.tA071 + 0.9);              // pää seuraa verhoa alas
  // uhma -> kädet riippuvat, nyrkit kiinni; jalat ja lantio pysyvät (UHMA), vain ylävartalo ja kädet liikkuvat
  // haara-asento (lähijalka eteen, kaukojalka taakse) lukeutuisi askeleeksi: jalat tulevat koolle ja lantio nousee (seisoo-jalat), kun jännitys laukeaa
  const JALAT = { lx: ASENNOT.seisoo.lx, ly: ASENNOT.seisoo.ly, lk: ASENNOT.seisoo.lk, jE: ASENNOT.seisoo.jE, jT: ASENNOT.seisoo.jT };
  const RIPPU = { ...UHMA, ...JALAT, s1: 4, s2: 8, kaula: 14, paa: 20, olkaEteen: 0.08, olat: 0.12, vE: [4, 12, 4], vT: [-4, 10, 6], kE: 1, kT: 1 };
  // kämmenet ylös edessä (kuten ASENNOT.esine, jalat leveät)
  const KAMMEN = { ...RIPPU, s1: 2, s2: 12, kaula: 20, paa: 34, olkaEteen: 0.1, olat: 0.1, vE: [30, 80, 0], vT: [22, 92, -4], zE: 9, kE: 3, kT: 3 };
  // katse ylös, kädet vielä edessä
  const YLOS = { ...KAMMEN, s1: -1, s2: 4, kaula: 6, paa: -12, vE: [26, 72, 0], vT: [18, 80, -4] };
  // kädet riippuvat auki
  const ALAS = { ...YLOS, s1: 2, s2: 6, vE: [3, 10, 4], vT: [-4, 8, 6], kE: 0, kT: 0 };
  // pää seuraa kasaantuvaa verhoa horisonttiin
  const SEURAA = { ...ALAS, s2: 10, kaula: 14, paa: 12 };
  let a = sekoitaAsento(UHMA, RIPPU, luovu);
  a = sekoitaAsento(a, KAMMEN, kamm);
  a = sekoitaAsento(a, YLOS, nosta);
  a = sekoitaAsento(a, ALAS, valu);
  a = sekoitaAsento(a, SEURAA, seuraa);
  const koolle = e(V.acc.t + 0.1, V.acc.t + 1.4);                // jalat koolle (kaukojalka liukuu hitaasti eteen, 1.3 s)
  for (const k of ['lx', 'ly', 'lk', 'jE', 'jT']) a[k] = sekoitaAsento({ [k]: UHMA[k] }, { [k]: JALAT[k] }, koolle)[k];
  // nyrkit aukeavat: lähikäsi ensin, kaukokäsi 0.35 s myöhemmin; sitten kämmen ylös (3); lopuksi riippuvat (0)
  const avE = e(f.t + 0.2, f.t + 1.1), avT = e(f.t + 0.55, f.t + 1.45), kamE = e(f.t + 1.1, f.loppu + 0.5), kamT = e(f.t + 1.45, f.loppu + 0.8);
  const kE = lerp(lerp(1, 4, avE), 3, kamE), kT = lerp(lerp(1, 4, avT), 3, kamT);
  a.kE = lerp(kE, 0, valu); a.kT = lerp(kT, 0, valu);
  // hengitys (hengitysaika pysähtyy hiljaisuuksissa): olkapäät kohoavat ja laskevat
  const hen = 0.5 - 0.5 * Math.cos(2 * Math.PI * V.AT.tau(t) / 3.4);
  a.s2 += 2.0 * hen * e(V.acc.t, V.acc.t + 1.0);
  // vajoaminen: pudotus_005 .. tauko_004.loppu
  const istu = e(V.tP, V.tau4.loppu);
  if (istu > 0) a = sekoitaAsento(a, ISTUU, istu);
  a.istuinLaji = 'ei';   // ei mätästä missään vaiheessa
  a.lasku = 0.7 * seuraa * (1 - istu);        // luopuminen (1c): olka valahtaa, polvi antaa periksi ennen vajoamista
  a.talvi = 0.6;
  a.ilme = ilme(t, V);
  return a;
}

function ilme(t, V) {
  const e = (a, b) => smooth(a, b, t), f = V.f49;
  let x = sekoitaIlme(E.uhma, E.helpotus, e(V.acc.t + 0.1, V.acc.t + 1.0));
  x = sekoitaIlme(x, E.kammenet, e(f.t - 0.2, f.t + 0.8));
  x = sekoitaIlme(x, E.taivas, e(V.acc.loppu - 1.3, V.acc.loppu - 0.3));
  x = sekoitaIlme(x, E.tyhja, e(V.tB252 + 0.3, V.tB253 + 1.2));
  x = sekoitaIlme(x, E.suru, 0.6 * e(V.tA071, V.tA071 + 0.8) * (1 - e(V.tP, V.tP + 0.5)));
  x = sekoitaIlme(x, E.uupumus, e(V.tP, V.tP + 0.9) * (1 - e(V.tau4.alku, V.tau4.loppu)));
  x = sekoitaIlme(x, E.tyhja, e(V.tau4.alku, V.tau4.loppu));
  return x;
}

// vihreä raja (y näytöllä): kulkee näkyvän taivaan (yläreuna .. kattolinja) koko accelerandon ajan, sitten nopeasti piiloon talojen taakse
function vihrea(u) {
  const y = u < 0.88 ? lerp(-70, 270, u / 0.88) : lerp(270, 900, (u - 0.88) / 0.12);
  return (y + 300) / 1200;
}

function piirra(K, t, S, V) {
  const u = clamp((t - V.acc.t) / (V.acc.loppu - V.acc.t), 0, 1);
  const gS = vihrea(u * u * (3 - 2 * u));                                  // raja valuu ylhäältä alas (inertia: smoothstep)
  const gP = smooth(V.acc.t + 0.8, V.acc.loppu + 0.5, t);                  // pintojen valo vihreäksi
  const kasaan = smooth(V.tA071, V.tA071 + 0.9, t), sammuu = smooth(V.tP, V.tP + 0.6, t);
  const valo = (1 - sammuu) * (1 - 0.4 * kasaan);
  K.valo.vari = sek(sek('#C9D8F0', '#F08070', 1 - gP), '#C9F0A0', gP * valo);
  // laskokset elävät tremolon aikana (kanava x jousi)
  const tr = smooth(V.trem.t, V.trem.t + 0.6, t) * (1 - smooth(V.trem.loppu - 0.6, V.trem.loppu, t)) * (0.4 + 0.6 * V.taso(t));
  const vp = V.vaihe.paikka(t);
  const laskos = LASKOKSET.map((_, i) => 0.34 * tr * (0.5 + 0.5 * Math.sin(vp * 1.3 + i * 1.7)));
  const T = {
    ikkunat: V.AT.ikkunat(t), liekki: V.lepatus.paikka(t), painuma: { W3: Math.max(0, t - V.tB252) < 3 ? Math.exp(-Math.max(0, t - V.tB252) / 0.9) * (t > V.tB252) : 0 },
    lippu: { tuuli: 0.3 + 0.4 * V.taso(t), vaihe: vp * 1.6, isku: 0 },
    savu: vp * 0.5, tuuli: 0.4 + 0.4 * V.taso(t),
    punainen: (1 - gP) * valo, vihrea: gP * valo * 0.55,   // vihreä valo vain osittain: talot ja lumi säilyttävät oman värinsä
    verho: { uusi: true, etu: 1, alfa: 1 - sammuu, vaihe: vp * 0.5, laskos, vihrea: gS, korkeus: 1 - 0.85 * kasaan },
    jaljet: [{ x0: V.AT.X0, x1: V.AT.X2 - 20 }],
    hoyry: { tau: V.AT.tau(t), voima: 0.8, pehmea: true },
  };
  const w = -(0.2 + 0.4 * V.taso(t));   // tuuli takaa vasemmalle: tukka ei lyö kasvoille
  T.hahmo = {
    x: HAHMO.xPortaat, y: yS(HAHMO.D), D: HAHMO.D, korkeus: HAHMO.korkeus, suunta: 1, asento: asento(t, S, V), tuuli: w,
    // litteä kahden sävyn valo (kova raja): etupuoli revontulten (sitten ikkunoiden) valossa, selkäpuoli tummana
    savyKohti: [1, -0.1], savyValo: sek(sek('#E04444', '#9FD878', gP), '#FFB45E', sammuu), savyVarjo: '#22204A', savy: lerp(0.5, 0.3, sammuu), jako: 0.012, jakoX: -1.0, jakoY: 0,
    reunaVari: sek('#FF8A78', '#C9F0A0', gP),
  };
  piirraKatu(K, t, T);
  // lumisade (jouset): kkatu.js:n lähin lumikerros (D 0.7) kasvaa kameran ajossa valtaviksi kiekoiksi, joten oma kevyempi kaksikerros
  const lv = valaise(PALETTI.lumiValo, T), lt = { t: V.lumiAika.paikka(t), tuuli: 0.3 + 0.8 * V.taso(t) };
  K.taso(1.4, (c) => K.lumi(c, { t: lt.t, n: 70, siemen: 3, tuuli: lt.tuuli, nopeus: 22, koko: 1.6, x0: -400, x1: 2400, y0: -100, y1: 1100, vari: lv }));
  K.taso(0.85, (c) => K.lumi(c, { t: lt.t, n: 30, siemen: 9, tuuli: lt.tuuli, nopeus: 34, koko: 1.3, x0: -400, x1: 2400, y0: -100, y1: 1150, vari: lv }));
}

const kortti = teeKortti({
  id: 'k20', otsikko: 'Revontulet', paletti: { tausta: '#0B1022' },
  valo: VALO, horisontti: HOR, vesiraja: VR,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
