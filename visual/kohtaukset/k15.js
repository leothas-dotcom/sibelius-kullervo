// k15 "Jää, lumipyry" – versio 3 (käsikirjoitus v3 K15, §3.8). Kirjasto: visual/kortti.js. Teema 8 (pääteeman kertaus), t11 -> kertaus_b.
// HAN HALUAA pysya pystyssa ja suunnassa · TEKEE: puskee lumipyrya vastaan jaan yli (yksi askel per isku, askeleet jattavat jaljet hankeen),
// 1a kumarassa, 1b nostaa paan ja nakee vastarannan valon (mokin ikkuna), 1c laskee paan ja puskee · ESTE: pyry lyo (aksentti_A_043),
// jaa paukkuu hanen alta (aksentti_A_044) ja hän kaatuu polvilleen, pyry sulkee vastarannan (aksentti_A_045) ja han nousee · TUNNE: kovuus.
// Sama muotokuva kuin K02 (kamerareitti, 1a/1b/1c-eleet), kovempana. Kaantyminen ei ole: han kulkee vasemmalle koko ajan (ei peilausta).
// Asu: joulukuu, talvi 0.6 (huivi) kuten K13. Ei punaista. Kaikki koodilla.
// VALO (13b): matala talviaurinko pyryn harson takana edessä vasemmalla (kuvassa noin 520,520; valo.kohti [-0.85,-0.4]); varjot lankeavat oikealle alas (heitto [0.6,0.2]), pehmeinä (pyry) ja sinertävinä. Jäljet, kinokset, kuuset, mökki, vene ja pyörä heittävät varjon samalla säännöllä; ei tummia kiekkoja.
// Käyttö: visual/index.html?kohtaus=k15
//
// ANKKURITAULUKKO (CLAUDE.md 1; kuvan tapahtuma | cue / kanava | aikavakio)
//   -- viisi musiikkikerrosta --
//   1 PULSSI: yksi askel per isku (kavely-vaihe = integraali S.ev.iskut-Hermite)    | S.ev.iskut (tA-2.5 ..)                     | C1, alku nopeudesta jatkuva
//     askelen jalki hankeen + lumipuuska jalan juuressa                              | S.ev.iskut (kun ei polvillaan)             | jalki haipuu 7 s, puuska 0.7 s
//     uloshengityshoyry: yksi per tahdin alku, polvillaan hengitys per isku         | tahdin_alut, iskut (kun polvillaan)        | 2.0 s
//   2 MELODIA: pää/katse: kumarassa -> ylös valoon -> alas ja puskee                | paateema_alkuaihe_4 / paateema_hyppy_4.alku / .loppu | 1a 0.25+0.8 s, 1b 0.3+0.7 s, 1c 0.25+0.8 s
//   3 BASSO/maa: pyryn rintama kulkee, jään halkeaa, verho nousee                   | tasanne_023, tasanne_ff_003 (alla)         | –
//   4 SOITIN: jouset = lumi ja tuuli (orkesteri_aanekkyys); tutti = han ja maa tormaavat (aksentit A) | orkesteri_aanekkyys, kuunteluopas §6 (7:44 tutti) | S.voima / S.pehmea (alla)
//             puupuhaltimet/vaskikanavat: ei kaytossa (arvauksia)
//   5 PIDETYT: 1c pitkä lasku (leuka lukossa, puskee)                                | tasanne_023 (alku..loppu)                  | paino 0.85 -> 0.55 loppu+2.5 s
//              hän nojaa tuuleen                                                     | tasanne_ff_003 (alku..loppu)               | sisään 1.0 s, ulos 2.0 s
//   -- kamera --
//   kamera seuraa häntä, laaja -> 45 %                                               | t11+pito .. paateema_hyppy_4.loppu         | integroitu orkesteri_aanekkyys (S.voima massa 3, kitka 1.5, pohja 0.3)
//   45 % hidas lähestyminen                                                          | paateema_hyppy_4.loppu .. tasanne_023.loppu | sama integraali
//   -> puolikuva kasvoista                                                           | tasanne_023.loppu .. cresc_aalto_041.alku  | smoothstep, sama integraali
//   puolikuva, hidas ajo (+6 %)                                                      | cresc_aalto_041.alku ->                    | sama integraali
//   kamera vetäytyy näyttämään jään ja polvillaan olevan hänet                        | aksentti_A_044 (0.45 s ennen) .. aksentti_A_045 + 1..3 s | 0.55 + 2.0 s (K02:n aallon vetäytymisen malli)
//   -- cuet --
//   pyry lyö: lumirintama vaakaan hänen ylitseen; huivi ja tukka repeävät; ei väisty  | aksentti_A_043                             | rintama ylittää 1.3 s (sumuverho hahmon takana, viirut editse); tuulen lisä ennakoi 0.15/1.5 s; nojaus +0.25 s
//   jää paukkuu: halkeama hänen jalkojensa alta, kaksi haaraa, lumipöly; hän pysähtyy | aksentti_A_044                             | halkeama etenee 0.35 s, pöly 1.2 s; pysähdys + polvilleen 0.9 s
//   hän polvillaan, käsi jäällä, katse halkeamaan, sitten ylös                         | aksentti_A_044 .. aksentti_A_045            | polvilleen 0.9 s; nousu alkaa A_045 − 0.1 s, kestää 1.5 s
//   pyry sulkee vastarannan (valo kätkeytyy): lumiverho nousee                        | aksentti_A_045                             | verho nousee 2.5 s
//   vastarannan valo (mökin ikkuna) näkyy selvimmin, kun pyry heikkenee                | dim_aalto_034 (taso) -> orkesteri_aanekkyys S.pehmea 0.6 / 2.5 | verhon läpikuultavuus
//   lumipyry: tuulen voima (hiutaleiden ja viirujen vauhti, viirujen pituus)           | matala + keski_matala (sellot, kontrabassot) = S.voima | massa 0.9, kitka 1.5 (aikavakio 0.6 s); paikka = integraali
//   lumen nousu / lasku                                                                | basso_f0 (nopea 0.5 s − hidas 3 s keskiarvo) -> S.voima | massa 0.8, kitka 1.5; nousu = hiutaleet nousevat, lasku = putoavat
//   yksittäinen puuska yhdessä kohdassa (≈380×240 px, kulkee mukana)                   | aksentit (kaista matala/keski_matala, selvä, voima01 ≥ 0.6, ≥ 0.4 s välein) | alfa-impulssi, huippu +0.1 s iskusta (ennakko 0.3 s)
//   sellot hiljaa -> lumi laskeutuu rauhassa                                           | sama tuuli-S.voima (alle 0.62 -> vain pohjavoima 0.12) | –
//   lumiviirut jäällä (maailma 9), pilvet, kinosten tuisku                              | tuulen paikka (sama S.voima)               | viirut himmenevät pois ennen kopion vaihtoa (ei ponnahdusta)
//   tuuli hahmossa (helma, tukka, huivi)                                               | orkesteri_aanekkyys                         | S.pehmea 0.3 / 1.2; viive helma 0.55, tukka 0.2 s
//   puiden oksat, kinosten lumi ei liiku itse (maailma pysyy)                          | –                                           | –
//   -- korttiaihe 13 (9.6 ★): tykkykuusi kehyksenä --
//   tykkykuusi vasemmassa reunassa (kuvaruutuun lukittu etuala, hahmon takana; ei koskaan hahmon päällä) | aksentti_A_043 (kuorman putoaminen), orkesteri_aanekkyys (latvan taipuma) | kuusi on pysyvä maailma, ei ilmesty cuella
//   latva taipuu tuuleen lisää myrskyn tasolla                                       | orkesteri_aanekkyys V.taso (S.pehmea 0.6 / 2.5)         | sama kuin verho
//   yhden oksan lumikuorma irtoaa, oksa kevenee: nousee ja värähtää vaimenevasti      | aksentti_A_043 (V.puuska.t)                              | jousi 1.7 Hz, vaimennus 0.13, alkunopeus 0 (F = ma), kuorma putoaa painovoimalla g = 600 px/s², lumi pöllähtää maahan 1.1 s
//   vastarannan mökin ikkuna syttyy pehmeästi                                         | paateema_hyppy_4.alku (V.t1b)                            | 0.6 s smoothstep (hehku ja ikkunan lasi)
// Pisin väli ilman tekoa: noin 1.4 s (askel per isku; polvillaan käsi painaa jäätä, katse, hengitys per isku; nousu).
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT, TOIMINNOT, kavely, sekoitaAsento, piirraKeho, piirraPyora } from '../keho.js';
import { ILMEET, sekoita as sekoitaIlme } from '../hahmo.js';

const PITO = 1.5;
const HOR = 560, VR = 720;
const HK = 240;                                  // hahmon korkeus viitetasolla
const ASKEL = 4.4 * HK / 7.5;                    // kävelysykli (kaksi askelta) px: jalat eivät liu'u
const X0 = 70;                                   // lähtö: heti laiturin vasemmalla puolella (maailman X, D = 1)
const ZOOM = { c1: 0.45, puoli: 7.0 };
const PUUSKA = { kesto: 1.3, D: 0.97, DV: 1.03 };   // D: viirut hahmon editse; DV: sumuverho hahmon TAKANA (hahmo pysyy peittävänä, ei läpikuultava)
const HALKEAMA = { kesto: 0.35, poly: 1.2 };
const VERHO = { nousu: 2.5, pohja: 0.22, taysi: 0.78 };
const NOJA_K = { lx: 1.35, s1: 12, s2: 6, kaula: 6, paa: 4 };   // nojauksen kulmat (rigin astetta) täydellä nojauksella
const NOJA = { sisaan: 1.0, ulos: 2.0 };
const JALKI_T = 7.0, PUUSKU_T = 0.7, HOYRY_T = 2.0;
const TALVI = 0.6;
const PER = 2800;                                // jään viirujen ja kinosten toistojakso (maailman X)

function lens(c, x, y, l, h) { c.beginPath(); c.moveTo(x - l / 2, y); c.quadraticCurveTo(x, y - h, x + l / 2, y); c.quadraticCurveTo(x, y + h, x - l / 2, y); c.fill(); }   // kapeneva viiru
function viiruTuuli(c, x, y, l, h) { c.beginPath(); c.moveTo(x - l, y); c.quadraticCurveTo(x - l * 0.45, y - h * 0.15, x, y - h * 0.5); c.quadraticCurveTo(x + l * 0.04, y, x, y + h * 0.5); c.quadraticCurveTo(x - l * 0.45, y + h * 0.15, x - l, y); c.fill(); }   // koodin oikealle puhaltava juova: terävä häntä vasemmalla, pyöreä pää
// ---- LUMI = SELLOJEN TUULI (Nikon palaute 7.12.2026) ----
// Kaikki lumi (hiutaleet, viirut) on KUVARUUDUN kenttä, jonka jokaisen hiukkasen paikka on nopeuden integraali:
//   x = x0 + c·W·U(t) + e·Tc(t) + puuskat,   y = y0 + putoaminen·(t − 1,1·nosto(t))
//   U = tuulen paikka (S.voima: voima = sellojen äänekkyys, inertia ja kitka), Tc = kameran kulku kerrottuna syvyyden parallaksilla (katto 1,4),
//   nosto = sellojen sävelkorkeuden nousu/lasku (voima), puuskat = yksi pehmeä impulssi per matalan jousiaksentti, paikallinen (≈380 × 240 px).
// Kääre (mod) tapahtuu aina kuvan ulkopuolella (marginaali + viirun pituus), joten mikään ei hyppää ruudusta toiseen.
const TIHEYS = 3;                                // myrskyssä (tutti) lunta on enimmillään kolminkertaisesti: lisähiukkaset häipyvät sisään myrskyn tason mukana
const KM = 200;                                  // marginaali kuvan ulkopuolella (kääre)
const NT = 120;                                  // kameran taulukon näytetaajuus
const PUUSKA_T = { ennen: 0.3, aika: 0.4, sigX: 380, sigY: 240 };
const KENTAT = [   // laji, syvyys D (järjestys säilyy), lukumäärä (koko kenttä, ei vain näkyvä), siemen, koko/pituus/paksuus, putoaminen px/s, tuuli px/s (U=1), puuskan siirtymä px
  { id: 'lumi_kauko', laji: 'lumi', D: 3.6, n: 750, siemen: 3, koko: 1.9, pudotus: 45, tuuli: 220, puuska: 90 },
  { id: 'viiru_kauko', laji: 'viiru', D: 3.6, n: 90, siemen: 41, pit: 70, paks: 1.6, pudotus: 14, tuuli: 200, puuska: 90 },
  { id: 'viiru_keski', laji: 'viiru', D: 1.6, n: 75, nM: 300, siemen: 43, pit: 120, paks: 2.2, pudotus: 25, tuuli: 290, puuska: 150 },
  { id: 'lumi_keski', laji: 'lumi', D: 1.3, n: 250, siemen: 7, koko: 2.4, pudotus: 85, tuuli: 260, puuska: 120 },
  { id: 'viiru_lahi', laji: 'viiru', D: 0.62, n: 5, nM: 40, siemen: 45, pit: 260, paks: 3.6, pudotus: 40, tuuli: 320, puuska: 180 },
  { id: 'lumi_lahi', laji: 'lumi', D: 0.6, n: 10, nM: 70, siemen: 11, koko: 4.2, pudotus: 170, tuuli: 300, puuska: 170 },
  { id: 'viiru_etu', laji: 'viiru', D: 0.96, n: 0, nM: 50, alfa: 0.55, siemen: 47, pit: 80, paks: 1.5, pudotus: 30, tuuli: 300, puuska: 160 },   // vain myrskyssä (tutti): lumi kulkee hahmon editse
  { id: 'lumi_etu', laji: 'lumi', D: 0.95, n: 0, nM: 260, siemen: 13, koko: 2.6, pudotus: 100, tuuli: 280, puuska: 130 },
];
const nMyrsky = (L) => L.nM || L.n * TIHEYS;
function hiukkanen(L, i) {   // deterministinen hiukkasen laji (ei tilaa)
  const a = hash(L.siemen + i * 1.7), b = hash(L.siemen * 3 + i * 2.3), g = hash(i * 5.1 + L.siemen), h2 = hash(L.siemen * 7 + i * 5.1);
  const viiru = L.laji === 'viiru';
  const pit = viiru ? L.pit * (0.4 + 0.9 * h2) : 0, lmax = viiru ? pit * 1.25 * 3.5 : 0;   // viirun suurin pituus (kääre vasta kun häntäkin on poissa)
  const Px = 1920 + lmax + 2 * KM, Py = 1080 + 2 * KM;
  return { a, b, g, h2, sz: viiru ? 0 : L.koko * (0.5 + g), pit, Px, Py, c: 0.6 + 0.8 * a, e: 0.8 + 0.4 * h2,
    pud: L.pudotus * (viiru ? 0.5 + h2 : 0.6 + 0.8 * g), x0: -KM + a * Px, y0: -KM + b * Py, i };
}
const kaare = (x, p, m) => ((((x + m) % p) + p) % p) - m;
function tcArvo(V, L, t) { const T = V.tc[L.id], x = clamp((t - V.tc0) * NT, 0, T.length - 1.001), i = Math.floor(x); return lerp(T[i], T[i + 1], x - i); }
function ajoiksi(V, L, f, t) {   // hiukkasen kääreetön paikka ajassa t (nopeuden integraali)
  const U = V.tuuli.paikka(t);
  let x = f.x0 + f.c * L.tuuli * U + f.e * tcArvo(V, L, t) + 8 * Math.sin(0.9 * U * (0.8 + f.a) + f.i);
  const y = f.y0 + f.pud * (t - 1.1 * V.nosto.paikka(t)) + 6 * Math.sin(0.7 * U * (0.8 + f.g) + 1.7 * f.i);
  const w = V.pw[L.id];
  for (let k = 0; k < V.puuskat.length; k++) {
    const tau = (t - (V.puuskat[k].t - PUUSKA_T.ennen)) / PUUSKA_T.aika; if (tau <= 0) break;
    const D = tau > 14 ? 1 : 1 - (1 + tau) * Math.exp(-tau);                   // alfa-funktion integraali: nopeus alkaa nollasta (C1), huippu τ = 1
    x += w[f.i * V.puuskat.length + k] * L.puuska * V.puuskat[k].v * D;
  }
  return [x, y];
}

const P = {   // paletti: lumivalkoinen, jäänharmaa, teräksensininen varjo, musta havu, kuivan kaislan khaki
  tausta: '#0F1317',
  taivas: ['#AEBAC2', '#CFD6DA', '#E9EAE5'], aurinko: '#FFFDF6', kehat: ['#F1F1EC', '#E5E8E5'],
  pilvi: '#E6E9E7', pilviV: '#B3BCC2', pilviKerros: ['rgba(138,154,166,', 'rgba(236,238,235,', 'rgba(247,243,232,'],
  kauko: '#8A97A2', kaukoV: '#EEF1F1', harju2: '#4C5863', harju: '#232A31', harjuValo: '#F3F5F4', manty: '#161C21',
  saari: '#76848F', saariV: '#EAEFF0', saariPuu: '#3A464F', saari2: '#9AA7B1', saariPuu2: '#65727C', haze: '226,231,234',
  ikkunaValo: '255,196,110',
  jaa: ['#4A545D', '#B3BEC5', '#C6CED3', '#DAE0E2', '#EAEDEE'], viiruValo: 'rgba(255,255,255,0.75)', viiruTumma: 'rgba(132,150,168,0.2)',
  kansi: '#EDF0EF', kansiV: '#AAB4BA', kylki: '#252B31', tolppa: '#1B2025', rako: '#B9C2C7',
  vene: '#3A444E', veneV: '#252C33', veneP: '#2B3239', lumi: '#F5F7F6', lumiV: '#B7C2C8',
  kaisla: '#262B2F', kaisla2: '#716D5F', verho: '#E2E6E7', halkeama: '#3A4752',
  mokki: '#59626A', mokkiV: '#38414A', mokkiKatto: '#EDF1F1', mokkiKattoV: '#AEB8BE', mokkiNurkka: '#C5CCD0',
};

function valmistele(S) {
  const ta = (id) => { const c = S.cue(id); return c.t ?? c.alku; };
  const ala = S.teemaEsiintymat('paateema_alkuaihe').find((e) => e.id === 'paateema_alkuaihe_4');
  const hyp = S.teemaEsiintymat('paateema_hyppy').find((e) => e.id === 'paateema_hyppy_4');
  const tA = S.aikaAnkkurista('t11');
  const tKertaus = S.aikaAnkkurista('kertaus_b');
  const t1a = ala.alku, t1b = hyp.alku, t1c = hyp.loppu, tLoppu = S.cue('tasanne_023').loppu;
  const tC = S.cue('cresc_aalto_041').alku;
  const puuska = S.cue('aksentti_A_043'), jaa = S.cue('aksentti_A_044'), sulkee = S.cue('aksentti_A_045'), ff = S.cue('tasanne_ff_003');
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const eteneminen = S.voima((t) => 0.3 + A(t), { massa: 3, kitka: 1.5 });
  const tuuliV = S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 });
  const vaihe = S.voima((t) => 0.15 + A(t), { massa: 1.5, kitka: 1 });
  // lumen tuuli: voima = sellojen linja (ei omaa sellokanavaa: matala 20-150 Hz + keski_matala 150-500 Hz = sellot ja kontrabassot, kuunteluopas §6.5)
  const sello = (t) => 0.5 * (S.kanava('matala', t) + S.kanava('keski_matala', t));
  const myrskyV = (t) => clamp((A(t) - 0.84) / 0.1, 0, 1);                                                          // tutti (orkesteri_aanekkyys > 0,84): myrskyn voima (Niko P43/9: huippukohta näkyviin)
  const tuuli = S.voima((t) => 0.12 + 1.5 * Math.max(clamp((sello(t) - 0.62) / 0.28, 0, 1.15), 1.9 * myrskyV(t)), { massa: 0.9, kitka: 1.5 });     // rauhallinen 0,12 -> kova 1,85; aikavakio m/c = 0,6 s
  const bf = S.pehmea('basso_f0', 0.5, 0.5), bs = S.pehmea('basso_f0', 3, 3);                                       // sellojen/bassojen sävelkorkeus: nopea ja hidas keskiarvo
  const nosto = S.voima((t) => clamp((bf(t) - bs(t)) / 4, -1, 1), { massa: 0.8, kitka: 1.5 });                       // nousu = lumi nousee, lasku = lumi putoaa (inertia 0,5 s)
  const puuskat = [];                                                                                               // yksi puuska per matalan jousiaksentti (≥ 0,4 s välein)
  for (const a of (S.ev.aksentit || []).filter((x) => x.selva && (x.kaista === 'matala' || x.kaista === 'keski_matala') && x.voima01 >= 0.6 && x.t >= tA - 1 && x.t <= tKertaus + 1).sort((p, q) => p.t - q.t)) {
    if (!puuskat.length || a.t - puuskat[puuskat.length - 1].t >= 0.4) puuskat.push({ t: a.t, v: a.voima01, x: 260 + 1400 * hash(a.t * 7.13 + 1), y: 230 + 560 * hash(a.t * 3.77 + 2) });
  }
  const taso = S.pehmea('orkesteri_aanekkyys', 0.6, 2.5);
  const tuuliH = S.pehmea('orkesteri_aanekkyys', 0.3, 1.2);
  const myrsky = (t) => clamp((taso(t) - 0.84) / 0.1, 0, 1);                                                        // myrskyn taso 0..1 (pehmennetty äänekkyys): lumen tiheys, viirut, verho
  const F = (t) => eteneminen.paikka(t);
  const osuus = (a, b, t) => clamp((F(t) - F(a)) / Math.max(F(b) - F(a), 1e-6), 0, 1);

  // --- kävely: yksi askel per isku. fas(t) = iskujen lukumäärä (C1-Hermite kaikkien iskujen läpi, vauhti jatkuva) ---
  const bi = (S.ev.iskut || []).filter((x) => x >= tA - 2.5 && x <= tKertaus + 2.5);
  const bsl = bi.map((x, k) => (k === 0 ? 1 / (bi[1] - bi[0]) : k === bi.length - 1 ? 1 / (x - bi[k - 1]) : 2 / (bi[k + 1] - bi[k - 1])));
  const fas = (t) => {
    const n = bi.length;
    if (t <= bi[0]) return (t - bi[0]) * bsl[0];
    if (t >= bi[n - 1]) return n - 1 + (t - bi[n - 1]) * bsl[n - 1];
    let k = 0; while (t > bi[k + 1]) k++;
    const h = bi[k + 1] - bi[k], u = (t - bi[k]) / h, u2 = u * u, u3 = u2 * u;
    return (2 * u3 - 3 * u2 + 1) * k + (u3 - 2 * u2 + u) * h * bsl[k] + (-2 * u3 + 3 * u2) * (k + 1) + (u3 - u2) * h * bsl[k + 1];
  };
  // polvillaan-vaihe 0..1: halkeaman isku pysäyttää, nousu A_045:ssä
  // nousu (A_045): etujalka astuu eteen ja lukittuu jäähän, lantio nousee sen yli, takajalka astuu seuraavalla iskulla (tS) ensimmäiseksi askeleeksi; kävelysykli jatkuu siitä
  const tR0 = sulkee.t - 0.1, tF = sulkee.t + 0.45, tS = bi.find((x) => x >= sulkee.t + 1.2);
  const polvi = (t) => smooth(jaa.t, jaa.t + 0.9, t) * (1 - smooth(tR0, tS, t));
  const P3 = kavely(0.5 * fas(tS)), lock = P3.jE[0] < P3.jT[0] ? 'E' : 'T', rear = lock === 'E' ? 'T' : 'E';   // lukittu jalka = se, joka on kontaktiasennossa takana
  const XF1 = 1.55, XEND = P3['j' + lock][0];
  const xL = (t) => (t < tF ? XF1 : lerp(XF1, XEND, smooth(tF + 0.05, tS, t)));   // lukitun jalan paikka rigissä: lantio kulkee sen yli (maailmassa jalka pysyy paikallaan)
  const wF = (t) => (t < tS ? 1 - smooth(jaa.t, jaa.t + 0.9, t) : smooth(tS, tS + 0.6, t));   // kulku pysähtyy kaatuessa ja jatkuu vasta ensimmäisestä askeleesta
  // askelvaihe (sykliä): kulku kertyy vain kun ei polvillaan (inertia: vauhti hiipuu lineaarisesti polvi-vaiheen mukana)
  const NF = 120, t0 = tA - 3, tE = tKertaus + 2, n = Math.ceil((tE - t0) * NF) + 2, Ft = new Float32Array(n);
  for (let i = 1; i < n; i++) { const tt = t0 + i / NF; Ft[i] = Ft[i - 1] + 0.5 * (fas(tt) - fas(tt - 1 / NF)) * wF(tt); }
  const Fx = (t) => { const x = clamp((t - t0) * NF, 0, n - 1.001), i = Math.floor(x); return lerp(Ft[i], Ft[i + 1], x - i); };
  // nousun jälkeen jalkojen vaihe tahdistetaan takaisin iskuihin (korjaus tehdään polvillaan, kun jalat eivät näy kävelevän)
  const cEnd = 0.5 * fas(tS) - (Fx(tS) + 0.5 * fas(t0));   // täsmälleen: kontakti (vaihe n/2) osuu iskuun nousun jälkeen (tS)
  const off0 = 0.5 * fas(t0);                                          // kontaktivaihe = iskun kohta: faasi = 0,5·fas (kavely: kontakti vaiheessa 0 ja 0,5)
  const tc0 = jaa.t + 1.0, tc1 = jaa.t + 2.0;
  const faasi = (t) => (t >= tS ? 0.5 * fas(t) : Fx(t) + off0 + cEnd * smooth(tc0, tc1, t));             // jalkojen vaihe (sykliä)
  const hx = (t) => X0 - ASKEL * (Fx(t) - Fx(tA)) + (xL(t) - XF1) * HK / 7.5;                      // kuljettu matka = vaiheen integraali (jalat eivät liu'u)
  const hxc = (t) => { let s = 0; for (let k = -6; k <= 6; k++) s += hx(t + k * 0.15); return s / 13; };   // kamera: askelväreet tasoitettu
  const iskut = bi.filter((x) => x >= tA - 0.5);
  const jalkiAjat = iskut.filter((x) => polvi(x) < 0.05);
  const hengit = (S.ev.tahdin_alut || []).filter((x) => x >= tA - 1 && x <= tKertaus).concat(iskut.filter((x) => x > jaa.t + 0.4 && x < sulkee.t + 1.2)).sort((a, b) => a - b);
  // polvillaan-jakso: iskut A_044 .. A_045 jäsentävät eleet (bk[0] = A_044 kaatuminen, bk[last] = A_045 nousu)
  const bk = iskut.filter((x) => x >= jaa.t - 0.02 && x <= sulkee.t + 0.02);
  const b = (k) => bk[Math.min(k, bk.length - 1)];
  const dim = S.cue('dim_kaari_002');                                   // diminuendo: pyry heikkenee -> katse nousee valoon
  const katse = (t) => smooth(dim.alku, dim.alku + 0.9, t) * (1 - smooth(sulkee.t - 0.1, sulkee.t + 0.9, t));   // pää ylös vastarannan valoon; A_045 sulkee valon ja katse laskee nousun mukana
  const tunnusteluSiirto = [-0.2, 0.1, -0.15, 0.05];                    // käden otekohta halkeamaa pitkin per isku (kuvan x, pään mittoina)
  const kasiX = (t) => 1.05 + tunnusteluSiirto.reduce((s, d, i) => s + (d - (i ? tunnusteluSiirto[i - 1] : 0)) * smooth(b(1 + i) - 0.1, b(1 + i) + 0.45, t), 0);
  const kasiPaine = (t) => S.ennakoi([b(1), b(2), b(3), b(4)], t, { ennen: 0.15, jalkeen: 0.35, muoto: 'kosini' });
  const xShore = hx(tKertaus) - 960;                                    // vastaranta on kulkusuunnan päässä (maailman X)
  const Vo = { tR0, tF, tS, P3, lock, rear, XF1, xL, katse0: dim.alku, tA, t1a, t1b, t1c, tLoppu, tC, puuska, jaa, sulkee, ff, tKertaus, F, osuus, tuuliV, vaihe, tuuli, nosto, puuskat, taso, tuuliH, myrsky,
    fas, polvi, katse, kasiX, kasiPaine, faasi, hx, hxc, iskut, jalkiAjat, hengit, xHalk: hx(jaa.t), xShore };
  // kameran kulku kerrottuna syvyyden parallaksilla (katto 1,4) taulukkona: hiukkasten kameran aiheuttama liike on sen integraali, ei suoraan paikka
  const nc = Math.ceil((tKertaus + 4 - (tA - 4)) * NT) + 2, ka = [];
  Vo.tc0 = tA - 4; Vo.tc = {}; Vo.pw = {};
  for (let i = 0; i < nc; i++) { const k = kamera(Vo.tc0 + i / NT, S, Vo); ka.push([k.x, 1 - 1 / Math.max(k.zoom, 1e-3)]); }
  for (const L of KENTAT) {
    const T = new Float32Array(nc);
    for (let i = 1; i < nc; i++) T[i] = T[i - 1] - Math.min(1 / Math.max(L.D - ka[i][1], 0.02), 1.4) * (ka[i][0] - ka[i - 1][0]);
    Vo.tc[L.id] = T;
  }
  // puuskien paikalliset painot (jokaisella hiukkasella: kuinka lähellä puuskan keskusta se oli puuskan hetkellä; puuskat eivät muuta toisiaan)
  for (const L of KENTAT) {
    const w = new Float32Array(nMyrsky(L) * puuskat.length);
    for (let i = 0; i < nMyrsky(L); i++) {
      const f = hiukkanen(L, i);
      puuskat.forEach((g, k) => {
        const U = tuuli.paikka(g.t);
        const x = kaare(f.x0 + f.c * L.tuuli * U + f.e * tcArvo(Vo, L, g.t), f.Px, KM), y = kaare(f.y0 + f.pud * (g.t - 1.1 * nosto.paikka(g.t)), f.Py, KM);
        w[i * puuskat.length + k] = Math.exp(-(((x - g.x) / PUUSKA_T.sigX) ** 2 + ((y - g.y) / PUUSKA_T.sigY) ** 2));
      });
    }
    Vo.pw[L.id] = w;
  }
  return Vo;
}

// ---- hahmon asento: puhdas t:n funktio ----
function asento(V, t, S) {
  const a0 = kavely(V.faasi(t));
  const kn = V.polvi(t), amp = clamp((V.taso(t) - 0.4) / 0.4, 0, 1);
  const puu = S.ennakoi([V.puuska.t], t, { ennen: 0.1, jalkeen: 1.6, muoto: 'kosini' });   // lyönti: nojaa lujemmin (ei väisty)
  const noja = smooth(V.ff.alku, V.ff.alku + NOJA.sisaan, t) * (1 - smooth(V.ff.loppu, V.ff.loppu + NOJA.ulos, t));
  // pää/ylävartalo: kumarassa (1a) -> ylös valoon (1b) -> alas ja puskee (1c) -> puskee (tasanne)
  const dn = 0.45 + 0.55 * smooth(V.t1a - 0.25, V.t1a + 0.8, t) - 1.6 * smooth(V.t1b - 0.3, V.t1b + 0.7, t)
    + 1.45 * smooth(V.t1c - 0.25, V.t1c + 0.8, t) - 0.3 * smooth(V.tLoppu, V.tLoppu + 2.5, t);
  const nl = clamp(0.35 + 0.65 * amp + 0.2 * puu + 0.25 * noja, 0, 1);   // nojaus tuuleen 0..1 (katto = noin 20 astetta nilkasta, selkä ja jalat samalla linjalla; ei taittoa lantiosta)
  const askel = (1 - kn) * S.ennakoi(V.iskut, t, { ennen: 0.1, jalkeen: 0.3, muoto: 'kosini' });   // jalan isku maahan: paino putoaa iskulle, kasvaa äänekkyyden (amp) mukana
  const a = { ...a0, tuuliEdesta: 1, helmaTuuli: 1.7, talvi: TALVI };
  a.ly = a0.ly - (0.02 + 0.05 * amp) * askel;            // lantio pysyy korkealla: vain pieni paino iskulle
  a.lx = (a0.lx || 0) + NOJA_K.lx * nl;                   // lantio siirtyy eteen jalkojen yli: koko keho kallistuu suorana
  a.s1 = a0.s1 + NOJA_K.s1 * nl + 1 * dn;
  a.s2 = a0.s2 + NOJA_K.s2 * nl + 3 * dn;
  a.kaula = a0.kaula + NOJA_K.kaula * nl + 14 * dn;       // pää alas, leuka huiviin
  a.paa = a0.paa + NOJA_K.paa * nl + 20 * dn;
  a.olat = (a0.olat || 0) - 0.08 * dn;
  a.olkaEteen = (a0.olkaEteen || 0) + 0.06 * dn;
  // käsivarret: rigin kävelyn kädet kyljillä
  const kum = NOJA_K.s1 * nl;   // käden kulma on rungon suhteen: nojaus vähennetään, jotta käsi ei valu eteen
  a.vE = [0.55 * a0.vE[0] - 0.8 * kum, a0.vE[1] + 4, a0.vE[2]]; a.vT = [0.55 * a0.vT[0] - 0.8 * kum, a0.vT[1] + 4, a0.vT[2]];   // rigin kävelyn kädet, pieni heilunta
  a.kE = a0.kE; a.kT = a0.kT;
  // polvilleen: kaatuu A_044:ssa, käsi jäällä, nousee A_045:ssä
  if (kn > 0.001) {
    const k = sekoitaAsento({ ...a, ikE: [0, 0, 0, 0], ikT: [0, 0, 0, 0] }, { ...ASENNOT.polvillaan, s1: 14, s2: 18, kaula: 16, paa: 14, tuuliEdesta: 1, helmaTuuli: 1.7, talvi: TALVI }, kn);   // suoraan yhdelle polvelle: rigin polvillaan-pohja, selkä lähes pysty
    // käsi tunnustelee halkeamaa: otekohta siirtyy halkeamaa pitkin ja painaa jäätä jokaisella iskulla (A_044 .. nousu)
    Object.assign(a, k);
    // katse nousee valoon (dim_kaari_002): pää ja kaula suoristuvat, rinta aukeaa
    const ka = V.katse(t) * smooth(0.2, 0.6, kn);
    a.s2 -= 8 * ka; a.s1 -= 4 * ka;   // pään asennon määrää kasiSilmille (paaMaailmaan)
    // pyry painaa (tuulen taso) ja hengitys (hartiat nousevat iskulla): ennen käsiä, jotta kädet lasketaan lopullisen vartalon mukaan
    a.s2 += 6 * kn * clamp(V.tuuliH(t), 0, 1);
    if (kn > 0.6) a.s2 += 3.0 * kn * S.ennakoi(V.iskut, t, { ennen: 0.25, jalkeen: 0.45, muoto: 'kosini' });
    // kädet rigin toiminnoilla: lähikäsi reidellä (kadetPolvilla), kaukokäsi kämmen jäätä vasten halkeaman kohdalla (kammenPintaan; kohde liikkuu halkeamaa pitkin iskuilla)
    const rw = smooth(0.4, 0.85, kn);
    const pK = TOIMINNOT.kadetPolvilla(rw, { pohja: a });
    const pI = TOIMINNOT.kammenPintaan(rw, [V.kasiX(t), 0.36 - 0.06 * V.kasiPaine(t)], { kasi: 'T', normaali: 'pysty', pohja: pK });
    // katseen ajan lähikäsi nousee lippana silmille varjostamaan pyryä (kasiSilmille) ja laskee takaisin nousun alkaessa
    pI.kaula = lerp(pI.kaula, -10, ka); pI.paa = lerp(pI.paa, -26, ka);   // pohjan pää valmiiksi lähelle tähystysasentoa (paaMaailmaan ei yllä kauas, rajat kaula -14..28, paa -32..42)
    Object.assign(a, TOIMINNOT.kasiSilmille(ka, { kasi: 'E', pohja: pI, dbg: { f: 0.35, u: -0.22, yht: 24, lyh: 0.0, lyhK: 0.0 } }));
  }
  // nousu: jalat omilla poluillaan (ei suoraa sekoitusta ilmaan): lukittu etujalka lattiana koko nousun, takajalka astuu iskulla V.tS
  if (t > V.tR0 && t < V.tS) {
    const NK = 0.28, jk = ASENNOT.polvillaan, L = 'j' + V.lock, R = 'j' + V.rear, l0 = jk[L], r0 = jk[R], rE = V.P3[R];
    const u1 = smooth(V.tR0, V.tF, t), q = smooth(V.tS - 0.5, V.tS, t), p = smooth(V.tF + 0.05, V.tS, t);
    const xl = t < V.tF ? lerp(l0[0], V.XF1, u1) : V.xL(t);
    const yl = t < V.tF ? lerp(l0[1], NK, u1) + 0.7 * Math.sin(Math.PI * u1) : lerp(NK, V.P3[L][1], q);
    const al = t < V.tF ? lerp(l0[2], 0, u1) : lerp(0, V.P3[L][2], q);
    a[L] = [xl, yl, al];
    const u2 = smooth(V.tF + 0.25, V.tS, t);   // takajalka: päkiä jäällä, nousee ja astuu kontaktiasentoon
    a[R] = [lerp(r0[0], rE[0], u2), lerp(r0[1], rE[1], u2) + 0.9 * Math.sin(Math.PI * u2), lerp(r0[2], rE[2], u2)];
  }
  // ilme: kovuus (uhma) -> 1b ikävä valoon -> uhma; halkeaman isku = ihmetys -> polvillaan suru -> nousussa uhma
  let il = sekoitaIlme(ILMEET.uhma, ILMEET.paatos, 0.25);
  il = { ...il, luomiAukko: lerp(0.5, 0.36, smooth(V.t1a - 0.25, V.t1a + 0.8, t) * (1 - smooth(V.t1b - 0.3, V.t1b + 0.5, t))), katseY: 0.25 * dn };
  const ylos = smooth(V.t1b - 0.3, V.t1b + 0.7, t) * (1 - smooth(V.t1c - 0.25, V.t1c + 0.5, t));   // 1b: katse ylös vastarannan valoon
  il = sekoitaIlme(il, { ...ILMEET.paatos, katseY: -0.45, katseX: 0.2, luomiAukko: 0.85, kulmaSisa: 0.45, kulmaKurtistus: 0.1, suuKaari: -0.1, leuanTyonto: 0.2 }, 0.9 * ylos);
  const ihm = smooth(V.jaa.t - 0.05, V.jaa.t + 0.5, t) * (1 - smooth(V.jaa.t + 0.9, V.jaa.t + 1.8, t));
  il = sekoitaIlme(il, ILMEET.ihmetys, 0.85 * ihm);
  const suru = smooth(V.jaa.t + 0.8, V.jaa.t + 1.8, t) * (1 - smooth(V.sulkee.t - 0.5, V.sulkee.t + 0.4, t));
  il = sekoitaIlme(il, { ...ILMEET.suru, katseY: 0.35, luomiAukko: 0.35, kulmaKurtistus: 0.45 }, 0.55 * suru);
  il = sekoitaIlme(il, { ...ILMEET.paatos, katseY: -0.45, katseX: 0.2, luomiAukko: 0.85, kulmaSisa: 0.45, kulmaKurtistus: 0.1, suuKaari: -0.1, leuanTyonto: 0.2 }, 0.85 * V.katse(t) * kn);   // polvillaan: katse valoon
  const nous = smooth(V.sulkee.t - 0.4, V.sulkee.t + 0.5, t) * (1 - smooth(V.sulkee.t + 1.4, V.sulkee.t + 3.0, t));
  il = sekoitaIlme(il, { ...ILMEET.uhma, katseY: -0.2, luomiAukko: 0.62 }, 0.8 * nous);
  a.ilme = il;
  return a;
}

let MITTA = null;
function luut(V, t, S) {   // suun kohta (viitetason kuvakoordinaatit): piirretään pieneen kanvakseen näkymättä
  MITTA = MITTA || new OffscreenCanvas(4, 4).getContext('2d');
  MITTA.setTransform(1, 0, 0, 1, -5000, -5000);
  const mittari = globalThis.__nykays; globalThis.__nykays = null;   // apupiirto ei saa kirjautua nykäysmittariin hahmona (muuten "juuri" hyppää, kun höyry alkaa)
  try { return piirraKeho(MITTA, { x: 960 + V.hx(t), y: VR, korkeus: HK, suunta: -1, asento: asento(V, t, S) }); } finally { globalThis.__nykays = mittari; }
}

function kamera(t, S, V) {
  const h = HK, yJ = VR, xJ = 960 + V.hxc(t);
  const z1 = (ZOOM.c1 * 1080) / h, z2 = z1 * 1.06, z3 = ZOOM.puoli;
  const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
  const tAlku = V.tA + PITO;
  const e1 = smooth(0, 1, V.osuus(tAlku, V.t1c, t));
  const e2 = V.osuus(V.t1c, V.tLoppu, t);
  const e3 = smooth(0, 1, V.osuus(V.tLoppu, V.tC, t));
  const e4 = (V.F(t) - V.F(V.tC)) / Math.max(V.F(V.tC) - V.F(V.tLoppu), 1e-6);
  let zoom = lz(1, z1, e1), off = lerp(70, 110, e1), y = lerp(540, yJ - h * 0.5, e1);
  if (t > V.t1c) zoom = lz(z1, z2, e2);
  if (t > V.tLoppu) { zoom = lz(z2, z3, e3); off = lerp(110, 40, e3); y = lerp(yJ - h * 0.5, yJ - h * 0.78, e3); }
  if (t > V.tC) zoom = z3 * (1 + 0.06 * clamp(e4, 0, 1.5));
  // halkeama: kuva vetäytyy näyttämään jään ja hänet polvillaan (K02:n aallon vetäytymisen malli)
  const dip = smooth(V.jaa.t - 0.45, V.jaa.t + 2.4, t) * (1 - smooth(V.sulkee.t + 1.0, V.sulkee.t + 3.0, t));
  if (dip > 0.001) {
    const dipY = smooth(V.jaa.t - 0.45, V.jaa.t + 1.0, t) * (1 - smooth(V.sulkee.t + 1.0, V.sulkee.t + 3.0, t));   // kamera laskee heti hänen mukanaan, zoom vetäytyy hitaammin
    zoom *= 1 - 0.55 * dip;
    y = lerp(y, lerp(yJ - 45, yJ - 100, smooth(V.jaa.t + 1.0, V.jaa.t + 2.6, t)), Math.max(dipY, dip));
    off = lerp(off, 70, dip);
  }
  return { x: xJ - off, y, zoom, kehys: 0 };
}

function piirra(K, t, S, V) {
  const vaihe = V.vaihe.paikka(t), amp = clamp((V.taso(t) - 0.4) / 0.4, 0, 1);
  const tuuliK = (viive) => clamp(0.25 + 1.1 * V.tuuliV.paikka(t - viive), -1, 1);
  const yS = (D) => K.horisontti + (K.vesiraja - K.horisontti) / D;
  const aurinko = [520, 520];
  const ik = smooth(V.t1b, V.t1b + 0.6, t);                                          // mökin ikkuna syttyy paateema_hyppy_4:ssä (0,6 s)
  const lumiT = V.tuuli.paikka(t);                                                  // tuulen paikka (integraali): pilvet, kinosten tuisku ja jään viirut kulkevat sen mukana
  const uN = clamp(V.tuuli.vauhti(t), 0, 2.6), M = V.myrsky(t);                                      // tuulen nopeus (sellojen voima, inertialla): viirujen pituus
  const puuskaLisa = (d) => S.ennakoi([V.puuska.t], t - d, { ennen: 0.15, jalkeen: 1.5 });   // A_043: puuska
  const camX = K.P[0] - 960;
  // lumi ja viirut: kuvaruudun kenttä (K.maailma = ruutukoordinaatit), hiukkasen paikka = nopeuden integraali (ks. KENTAT)
  const kentta = (L) => K.maailma(L.D, (c) => {
    const kRaw = L.D / Math.max(L.D - K.s, 1e-3), sf = Math.min(kRaw, 8);
    const fade = L.D < 0.9 ? 1 - smooth(12, 20, kRaw) : 1;                             // lähikerros häipyy ennen kuin K.nakyy sulkee sen (ei poksahdusta)
    if (fade <= 0.003) return;
    const dtb = 1 / 60;                                                              // suljinaika: raita = paikka nyt -> paikka 1/60 s sitten
    const nM = M > 0.004 ? nMyrsky(L) : L.n;
    for (let i = 0; i < nM; i++) {
      const lisa = i < L.n ? 1 : smooth(0, 0.25, M - 0.75 * (i - L.n) / (nMyrsky(L) - L.n));   // lisähiukkanen: oma kynnys myrskyn tasolla
      if (lisa <= 0.003) continue;
      const f = hiukkanen(L, i), [x1, y1] = ajoiksi(V, L, f, t), [x0, y0] = ajoiksi(V, L, f, t - dtb);
      const x = kaare(x1, f.Px, KM), y = kaare(y1, f.Py, KM), dx = x1 - x0, dy = y1 - y0;
      if (L.laji === 'lumi') {
        const lahi = L.D < 1, r = lahi ? Math.min(f.sz * sf, 3.2) : f.sz * sf, ws = lahi ? 0 : smooth(3.5, 6.5, r);   // hahmon edessä vain teräviä pisteitä (ei läpikuultavia sumulaikkuja hahmon päällä)
        if (x < -r * 2 || x > 1920 + r * 2 || y < -r * 2 || y > 1080 + r * 2) continue;
        if (ws < 0.999) {                                                            // pieni hiutale: piste, jossa suljinraita
          c.globalAlpha = (1 - ws) * fade * lisa; c.strokeStyle = P.lumi; c.lineCap = 'round'; c.lineWidth = Math.max(1, 2 * Math.min(r, 3.2));
          c.beginPath(); c.moveTo(x - dx, y - dy); c.lineTo(x, y); c.stroke();
        }
        if (ws > 0.001) {                                                            // iso hiutale: pehmeä sumu
          const R = r * 1.5, g = c.createRadialGradient(x, y, 0, x, y, R);
          g.addColorStop(0, 'rgba(245,247,246,0.55)'); g.addColorStop(1, 'rgba(245,247,246,0)');
          c.globalAlpha = ws * fade * lisa; c.fillStyle = g; c.fillRect(x - R, y - R, 2 * R, 2 * R);
        }
      } else {                                                                       // viiru: kapeneva, pituus seuraa tuulen nopeutta
        const l = f.pit * (0.4 + 0.8 * uN) * Math.min(sf, 3.5), pk = L.paks * (0.6 + 0.8 * f.a) * Math.min(sf, 3.5);
        if (x < -20 || x - l > 1920 || y < -pk * 2 || y > 1080 + pk * 2) continue;
        c.globalAlpha = (0.5 + 0.3 * M) * (L.alfa || 1) * (0.4 + 0.6 * f.h2) * fade * lisa; c.fillStyle = P.lumi;
        c.beginPath(); c.moveTo(x - l, y + pk * 0.4); c.quadraticCurveTo(x - l * 0.3, y - pk * 0.3, x, y + pk * 0.4); c.quadraticCurveTo(x - l * 0.3, y + pk * 1.1, x - l, y + pk * 0.4); c.fill();   // kapeneva viiru
      }
    }
    c.globalAlpha = 1;
  });

  K.taso(40, (c) => {
    K.taivas(c, { kaistat: [{ y: 0, vari: P.taivas[0] }, { y: 270, vari: P.taivas[1] }, { y: 430, vari: P.taivas[2] }] });
    // pyrytaivas: pehmeitä, leveitä kerroksia (ei kupoleita); ajelehtivat tuulessa orkesterin voimalla (lumiT)
    const W = 3200;
    const kerros = (y, kork, n, siemen, sav, alfa, rxMin, rxMax, ryK, nopeus) => {
      for (let i = 0; i < n; i++) {
        const a = hash(siemen + i * 1.7), b2 = hash(siemen * 3 + i * 2.3), rx = rxMin + (rxMax - rxMin) * hash(siemen * 5 + i * 4.1);
        const x = -700 + ((((a * W + nopeus * lumiT) % W) + W) % W), yy = y + (b2 - 0.5) * kork;
        for (const xx of [x, x - W]) {
          if (xx + rx < -400 || xx - rx > 2400) continue;
          c.save(); c.translate(xx, yy); c.scale(1, ryK * (0.7 + 0.6 * hash(siemen + i * 9.1)));
          const g = c.createRadialGradient(0, 0, 0, 0, 0, rx);
          g.addColorStop(0, sav + alfa + ')'); g.addColorStop(0.55, sav + (alfa * 0.55).toFixed(3) + ')'); g.addColorStop(1, sav + '0)');
          c.fillStyle = g; c.fillRect(-rx, -rx, 2 * rx, 2 * rx); c.restore();
        }
      }
    };
    kerros(130, 150, 7, 3, P.pilviKerros[0], 0.5, 380, 700, 0.2, 5);     // ylin, raskas harmaa kerros
    kerros(250, 130, 7, 11, P.pilviKerros[1], 0.5, 380, 720, 0.16, 8);   // keskikerros, vaalea
    kerros(360, 110, 6, 19, P.pilviKerros[0], 0.3, 420, 760, 0.12, 11);  // alempi harso
    kerros(470, 70, 6, 29, P.pilviKerros[2], 0.45, 440, 780, 0.1, 14);   // matala valkoinen sumu horisontin yllä
  });
  K.taso(30, (c) => K.kiekko(c, { x: aurinko[0], y: aurinko[1], r: 30, vari: P.aurinko, kehat: [{ r: 2.2, vari: P.kehat[0] }, { r: 3.8, vari: P.kehat[1] }] }));

  // jäätynyt järvi: kaukana musta avovesi, lähempänä lumen peittämä jää; lumiviirut kulkevat tuulessa (jaksollinen maailman X:ssä)
  K.maailma(9, (c) => {
    const rajat = [[60, P.jaa[0]], [3.2, P.jaa[1]], [1.6, P.jaa[2]], [0.85, P.jaa[3]], [0.45, P.jaa[4]]];
    for (const [D, vari] of rajat) { const y = D > 50 ? K.p3(0, 0, 1e4)[1] : K.p3(0, 0, D)[1]; c.fillStyle = vari; c.fillRect(-2000, y, 6000, 4000); }
    const sx = K.nakyma(aurinko[0], aurinko[1], 30)[0];
    for (let i = 0; i < 60; i++) {
      const D = 1 / (0.31 + 3.4 * ((i + 0.5) / 60) ** 1.25);
      if (!K.nakyy(D)) continue;
      const [, y, k] = K.p3(0, 0, D);
      const pak = Math.max(1.2, 2.4 * k);
      for (let j = 0; j < 3; j++) {
        const hs = hash(i * 7.1 + j * 3.3);
        const X = -PER / 2 + PER * hash(i * 3.7 + j * 11.1) + 1.2 * lumiT * (60 + 60 * hs);   // tuulen paikka (sellot)
        const Xm = ((X + PER / 2) % PER + PER) % PER - PER / 2;
        const kier = Math.round((camX - Xm) / PER);
        const x = K.p3(Xm + PER * kier, 0, D)[0], l = (60 + 140 * hs) * (0.5 + 0.7 * amp) * k;
        const reuna = 1 - smooth(0.36 * PER, 0.5 * PER, Math.abs(camX - (Xm + PER * kier)));   // lähin kopio vaihtuu 0,5·PER:ssä: viiru himmenee pois ennen sitä (ei ponnahdusta)
        if (reuna < 0.01) continue;
        c.globalAlpha = reuna; c.fillStyle = j % 2 ? P.viiruTumma : P.viiruValo; viiruTuuli(c, x, y, l, pak * 1.5); c.globalAlpha = 1;   // tuulen ajama lumijuova: pää tuulen suuntaan, häntä taakse (ei aaltoa)
      }
    }
  });

  // vastaranta lumessa
  K.taso(7, (c) => K.vaara(c, { x0: -4000, x1: 4200, y: yS(7) + 2, h: 46, siemen: 2, vari: P.kauko, valoVari: P.kaukoV, valo: 4, alas: 2 }));
  K.taso(5.5, (c) => K.vaara(c, { x0: -3000, x1: 3400, y: yS(5.5) + 2, h: 190, siemen: 5, vari: P.harju2, valoVari: P.harjuValo, valo: 4, alas: 2,
    profiili: (x) => smooth(1000, 1700, x) * (0.75 + 0.25 * Math.cos(x * 0.004)) + 0.05 }));
  K.taso(4, (c) => {
    const yb = yS(4) + 2;
    const f = (x) => 0.06 + smooth(560, 1350, x) * (0.62 + 0.22 * Math.cos(x * 0.0052 + 1) + 0.12 * Math.cos(x * 0.013));
    K.vaara(c, { x0: -3000, x1: 3400, y: yb, h: 210, vari: P.harju, valoVari: P.harjuValo, valo: 4, profiili: f, alas: 2 });
    for (let i = 0; i < 40; i++) {
      const x = 660 + i * 52 + 40 * (hash(i * 3.3) - 0.5), hh = 210 * f(x);
      if (hh < 25 || hash(i * 9.1) < 0.18) continue;
      K.manty(c, { x, y: yb - hh + 18, h: 60 + 95 * hash(i * 5.7) ** 0.7, siemen: i + 1, tuuli: tuuliK(1.0) * 0.6, vari: P.manty, valoVari: P.harjuValo, valo: 0.05 });
    }
  });
  // vastarannan valo: kaukainen niemeke ja mökki hänen kulkusuunnassaan (vasemmalla, kulkusuunnan päässä; maailman X = hx(kertaus_b) - 960).
  // Ikkuna on pieni lämmin valo; sen hehku vahvistuu, kun pyry heikkenee (dim_aalto_034 / orkesterin taso), ja pyryverho (A_045) peittää sen.
  K.taso(6.9, (c) => {
    const D = 6.9, xc = 960 + V.xShore / D, yb = yS(D) + 2;
    const f = (x) => 0.18 + 0.82 * Math.exp(-(((x - xc) / 330) ** 2)) * (0.8 + 0.2 * Math.cos((x - xc) * 0.02));
    K.vaara(c, { x0: xc - 900, x1: xc + 900, y: yb, h: 62, vari: P.kauko, valoVari: P.kaukoV, valo: 3, alas: 2, profiili: f });
    const kuusiVarjo = (x, yy, hh) => K.heittoVarjo(c, { x, y: yy, alfa: 0.2, kehys: [x - hh * 0.2, yy - hh - 2, x + hh * 0.2, yy + 2], leike: (cc) => cc.rect(x - 800, yy - 2, 1600, 300) }, (b) => { b.beginPath(); b.moveTo(x, yy - hh); b.lineTo(x + hh * 0.17, yy); b.lineTo(x - hh * 0.17, yy); b.closePath(); b.fill(); });
    for (const [dx, hh] of [[-150, 38], [-118, 56], [-84, 42], [110, 48], [142, 66], [176, 40], [-210, 30]]) kuusiVarjo(xc + dx, yb - 62 * f(xc + dx) + 6, hh);   // heittovarjot kukkulan lumelle ennen puita ja mökkiä
    K.heittoVarjo(c, { x: xc, y: yb - 62 * f(xc) + 6, alfa: 0.2, kehys: [xc - 70, yb - 62 * f(xc) - 60, xc + 70, yb - 62 * f(xc) + 8], leike: (cc) => cc.rect(xc - 800, yb - 62 * f(xc), 1600, 300) }, (b) => {
      const gy = yb - 62 * f(xc) + 6; b.fillRect(xc - 60, gy - 50, 120, 50); b.beginPath(); b.moveTo(xc - 66, gy - 48); b.lineTo(xc, gy - 74); b.lineTo(xc + 66, gy - 48); b.closePath(); b.fill();
    });
    for (const [dx, hh] of [[-150, 38], [-118, 56], [-84, 42], [110, 48], [142, 66], [176, 40], [-210, 30]]) {
      const x = xc + dx; K.kuusi(c, { x, y: yb - 62 * f(x) + 6, h: hh, siemen: Math.abs(dx) + 3, tuuli: tuuliK(1.0) * 0.4, vari: P.saariPuu2, valoVari: P.saariV, valo: 0.05 });
    }
    const mw = 120, mh = 50, my = yb - 62 * f(xc) + 6;
    K.mokki(c, { x: xc, y: my, w: mw, h: mh, vari: P.mokki, variV: P.mokkiV, nurkka: P.mokkiNurkka, katto: P.mokkiKatto, kattoV: P.mokkiKattoV, ikkuna: false, liekki: 0 });
    { const iw = mh * 0.32, ih = mh * 0.4, ix = xc + mw * 0.2, iy = my - mh * 0.55;   // ikkuna: pimeä lasi, joka syttyy lämpimäksi (ik)
      c.fillStyle = P.mokkiNurkka; c.fillRect(ix - iw / 2 - iw * 0.1, iy - ih / 2 - iw * 0.1, iw * 1.2, ih + iw * 0.2);
      c.fillStyle = '#2B333B'; c.fillRect(ix - iw / 2, iy - ih / 2, iw, ih);
      c.globalAlpha = ik; c.fillStyle = '#C9783C'; c.fillRect(ix - iw / 2, iy - ih / 2, iw, ih); c.fillStyle = '#F2B35A'; c.fillRect(ix - iw / 2, iy - ih / 2 + ih * 0.18, iw, ih * 0.82); c.globalAlpha = 1;
      c.fillStyle = P.mokkiNurkka; c.fillRect(ix - iw * 0.04, iy - ih / 2, iw * 0.08, ih); c.fillRect(ix - iw / 2, iy - ih * 0.08, iw, ih * 0.06); }
    // ikkunan lämmin hehku: näkyy selvimmin, kun pyry heikkenee (taso matala)
    const wx = xc + mw * 0.2, wy = my - mh * 0.55, hehku = (0.42 + 0.4 * (1 - amp)) * ik;
    const g = c.createRadialGradient(wx, wy, 0, wx, wy, 46);
    g.addColorStop(0, `rgba(${P.ikkunaValo},${(0.9 * hehku).toFixed(3)})`); g.addColorStop(0.3, `rgba(${P.ikkunaValo},${(0.45 * hehku).toFixed(3)})`); g.addColorStop(1, `rgba(${P.ikkunaValo},0)`);
    c.fillStyle = g; c.beginPath(); c.arc(wx, wy, 46, 0, 6.2832); c.fill();
  });
  // ilmaperspektiivi: vaalea sumuhaarto horisontin ja kaukorannan yllä, kaksi tasoa
  for (const [D, a0] of [[6.5, 0.5], [4.8, 0.34]]) K.taso(D, (c) => {
    const y = yS(D), g = c.createLinearGradient(0, y - 170, 0, y + 70);
    g.addColorStop(0, `rgba(${P.haze},0)`); g.addColorStop(0.62, `rgba(${P.haze},${a0})`); g.addColorStop(0.85, `rgba(${P.haze},${a0 * 0.8})`); g.addColorStop(1, `rgba(${P.haze},0)`);
    c.fillStyle = g; c.fillRect(-9000, y - 170, 18000, 240);
  });
  kentta(KENTAT[0]); kentta(KENTAT[1]);
  // pyryverho vastarannan edessä: ohut koko ajan (heikkenee dim_aalto_034:ssä), aksentti_A_045 sulkee vastarannan
  K.taso(3.5, (c) => {
    const a = VERHO.pohja * (0.55 + 0.6 * amp) + 0.4 * M + (VERHO.taysi - VERHO.pohja) * smooth(V.sulkee.t, V.sulkee.t + VERHO.nousu, t);
    const g = c.createLinearGradient(0, 380, 0, 900);
    g.addColorStop(0, `rgba(226,230,231,${clamp(a, 0, 0.92)})`); g.addColorStop(0.45, `rgba(226,230,231,${clamp(a, 0, 0.92) * 0.9})`); g.addColorStop(1, 'rgba(226,230,231,0)');
    c.fillStyle = g; c.fillRect(-9000, -4000, 18000, 4900);
  });

  K.taso(6.9, (c) => {   // ikkuna: pieni kirkas lämmin piste harmaansinistä vasten (verhon ja sumun päällä); A_045 kätkee sen
    const D = 6.9, xc = 960 + V.xShore / D, yb = yS(D) + 2, f0 = 1;   // f(xc) = 0,18 + 0,82 · 1 · (0,8 + 0,2)
    const my = yb - 62 * f0 + 6, wx = xc + 120 * 0.2, wy = my - 50 * 0.55, al = ik * (1 - 0.85 * smooth(V.sulkee.t, V.sulkee.t + VERHO.nousu, t));
    const g = c.createRadialGradient(wx, wy, 0, wx, wy, 20);
    g.addColorStop(0, `rgba(255,214,140,${(0.85 * al).toFixed(3)})`); g.addColorStop(1, 'rgba(255,196,110,0)');
    c.fillStyle = g; c.beginPath(); c.arc(wx, wy, 20, 0, 6.2832); c.fill();
    c.fillStyle = `rgba(255,226,160,${al.toFixed(3)})`; c.fillRect(wx - 4, wy - 4.5, 8, 9);
  });

  // keskiala: saaria jäällä (maailman X, vaaleammat ja sinertävämmät mitä kauempana: ilmaperspektiivi); parallaksi näyttää matkan
  const saaret = (D, xs, lev, kork, vari, valoV, puu, tn) => K.taso(D, (c) => {
    const yb = yS(D) + 3;
    xs.forEach((X, i) => {
      const xc = 960 + X / D, wd = lev * (0.8 + 0.4 * hash(i * 3.3 + D));
      const f = (x) => Math.exp(-(((x - xc) / wd) ** 2)) * (0.75 + 0.25 * Math.cos((x - xc) * 0.03 + i));
      K.vaara(c, { x0: xc - wd * 2.4, x1: xc + wd * 2.4, y: yb, h: kork * (0.8 + 0.5 * hash(i * 7.7 + D)), vari, valoVari: valoV, valo: 3, alas: 2, profiili: f });
      const hh = kork * (0.8 + 0.5 * hash(i * 7.7 + D));
      for (let j = 0; j < 6; j++) {
        const x = xc + (j / 5 - 0.5) * wd * 1.5 + 12 * (hash(i * 5 + j) - 0.5), th = tn * (0.55 + 0.7 * hash(i * 11 + j * 3));
        if (f(x) < 0.25) continue;
        { const yy = yb - hh * f(x) + 4; K.heittoVarjo(c, { x, y: yy, alfa: 0.2, kehys: [x - th * 0.2, yy - th - 2, x + th * 0.2, yy + 2], leike: (cc) => cc.rect(x - 600, yy - 2, 1200, 300) }, (b) => { b.beginPath(); b.moveTo(x, yy - th); b.lineTo(x + th * 0.17, yy); b.lineTo(x - th * 0.17, yy); b.closePath(); b.fill(); }); }   // kuusen heittovarjo
        K.kuusi(c, { x, y: yb - hh * f(x) + 4, h: th, siemen: i * 9 + j + 1, tuuli: tuuliK(1.0) * 0.4, vari: puu, valoVari: valoV, valo: 0.05 });
      }
    });
  });
  saaret(3.0, [-1700, -3600, -5600], 150, 34, P.saari2, P.saariV, P.saariPuu2, 46);
  saaret(2.1, [-2100, -4700], 170, 40, P.saari, P.saariV, P.saariPuu, 62);

  // jään halkeama (aksentti_A_044): hänen jalkojensa alta selälle, kaksi haaraa
  K.maailma(1.6, (c) => {
    const u = smooth(V.jaa.t, V.jaa.t + HALKEAMA.kesto, t);
    if (u <= 0) return;
    const Xh = V.xHalk;
    const haara = (Xa, Da, Xb, Db, n, s, osa) => {
      const pts = [];
      for (let i = 0; i <= n; i++) {
        const v = i / n; if (v > osa) break;
        const D = Math.exp(lerp(Math.log(Da), Math.log(Db), v));
        // loivat epäsäännölliset mutkat (hitaat siniaallot), ei kulmikasta sahaa
        const X = lerp(Xa, Xb, v) + 38 * (Math.sin(v * 7 + s) * 0.6 + Math.sin(v * 17 + s * 2.3) * 0.28) * Math.min(1, v * 6);
        if (K.nakyy(D)) pts.push([...K.p3(X, 0, D), v]);
      }
      if (pts.length < 2) return;
      c.lineJoin = 'round'; c.lineCap = 'round';
      const lev = (q0, q1) => ((q0[2] + q1[2]) / 2) * (1 - 0.82 * Math.pow((q0[3] + q1[3]) / 2, 0.9));   // kapenee kärkeä kohti
      // jalkojen juuressa halkeama on pelkkä himmeä juova (v<0.22 häipyy), jotta kova musta viiva ei kulje hänen polvensa, säärensä ja saappaansa kohdalta ja näytä piirtyvän niiden päälle (kriitikko v7)
      const juuri = (q0, q1) => smooth(0.03, 0.24, (q0[3] + q1[3]) / 2);
      c.strokeStyle = 'rgba(255,255,255,0.55)';   // vaalea reunus ensin kaikille osille (ei katkoja)
      for (let i = 1; i < pts.length; i++) { const q0 = pts[i - 1], q1 = pts[i]; c.globalAlpha = juuri(q0, q1); c.lineWidth = Math.max(1.6, 5.2 * lev(q0, q1)); c.beginPath(); c.moveTo(q0[0], q0[1] - 1.2); c.lineTo(q1[0], q1[1] - 1.2); c.stroke(); }
      c.strokeStyle = P.halkeama;
      for (let i = 1; i < pts.length; i++) { const q0 = pts[i - 1], q1 = pts[i]; c.globalAlpha = juuri(q0, q1); c.lineWidth = Math.max(0.8, 2.6 * lev(q0, q1)); c.beginPath(); c.moveTo(q0[0], q0[1]); c.lineTo(q1[0], q1[1]); c.stroke(); }
      c.globalAlpha = 1;
    };
    haara(Xh - 20, 1.02, Xh - 1100, 3.4, 40, 1, u);
    haara(Xh + 10, 1.02, Xh + 900, 2.6, 36, 7, smooth(0.2, 1, u));
    const w = t - V.jaa.t;
    if (w < HALKEAMA.poly) {   // lumipöly nousee halkeamasta
      const a = (1 - w / HALKEAMA.poly) * 0.8;
      c.fillStyle = P.lumi; c.globalAlpha = a;
      for (let i = 0; i < 26; i++) {
        const v = hash(i * 2.9) * Math.min(1, u * 1.2), D = Math.exp(lerp(Math.log(1.02), Math.log(3.0), v));
        if (!K.nakyy(D)) continue;
        const [x, y, k] = K.p3(lerp(Xh, Xh - 1000, v), 0, D);
        const r = (3 + 4 * hash(i * 5.3)) * k * (1 + w);
        c.beginPath(); c.ellipse(x + 30 * w * k, y - 25 * w * k * (0.5 + hash(i)), r * 1.6, r, 0, 0, 6.2832); c.fill();
      }
      c.globalAlpha = 1;
    }
  });

  // vene kumollaan lumen alla rannalla (lähtöpaikka jäi taakse; laituria ei tässä kohtauksessa)
  K.taso(0.78, (c) => {
    const x = 1400, y = yS(0.78) + 6, l = 260, k = 58;
    const kolI = (u) => y - k * (0.92 - 0.5 * u ** 3);                     // kölilinja u 0 (perä) .. 1 (keula)
    K.heittoVarjo(c, { x, y: y + 2, alfa: 0.2, kehys: [x - l / 2 - 20, y - k * 1.2, x + l / 2 + 20, y + 4], leike: (cc) => cc.rect(-3000, y, 9000, 400) }, (b) => {   // veneen ja lumikinoksen heittovarjo jäälle
      b.beginPath(); b.moveTo(x - l / 2 - 8, y + 4); b.lineTo(x - l / 2 - 8, kolI(0) + 8);
      for (let i = 0; i <= 12; i++) { const u = i / 12; b.lineTo(x - l / 2 + (l - 6) * u, kolI(u) - k * 0.32 * (1 - 0.6 * u ** 2)); }
      b.lineTo(x + l / 2 + 6, y + 4); b.closePath(); b.fill();
    });
    c.fillStyle = P.vene; c.beginPath(); c.moveTo(x - l / 2, y - k * 0.05);
    c.lineTo(x - l / 2 + 6, kolI(0));
    for (let i = 1; i <= 12; i++) { const u = i / 12; c.lineTo(x - l / 2 + 6 + (l - 6) * u, kolI(u)); }
    c.quadraticCurveTo(x + l / 2 + 10, y - k * 0.2, x + l / 2 - 4, y - k * 0.12);   // keulan kaari
    c.quadraticCurveTo(x, y + k * 0.06, x - l / 2, y - k * 0.05); c.closePath(); c.fill();
    c.strokeStyle = P.veneV; c.lineWidth = 2.5;                              // laudoitus
    for (const f of [0.35, 0.62]) { c.beginPath(); c.moveTo(x - l / 2 + 4, lerp(y, kolI(0), f)); for (let i = 1; i <= 12; i++) { const u = i / 12; c.lineTo(x - l / 2 + (l - 10) * u, lerp(y - k * 0.06 * u, kolI(u), f) - 2 * u); } c.stroke(); }
    c.fillStyle = P.veneP; c.fillRect(x - l / 2, kolI(0), 8, y - kolI(0) - k * 0.05);   // peräpeili
    c.fillStyle = P.lumi; c.beginPath(); c.moveTo(x - l / 2 - 8, kolI(0) + 8);   // lumi kölin päällä ja kinos reelingin juurella
    for (let i = 0; i <= 12; i++) { const u = i / 12; c.lineTo(x - l / 2 + (l - 6) * u, kolI(u) - k * 0.32 * (1 - 0.6 * u ** 2)); }
    for (let i = 12; i >= 0; i--) { const u = i / 12; c.lineTo(x - l / 2 + (l - 6) * u, kolI(u) + 6 + 5 * Math.sin(u * 19)); }
    c.closePath(); c.fill();
    c.fillStyle = P.lumiV; c.beginPath(); c.ellipse(x - l * 0.05, y + 4, l * 0.66, 12, 0, 0, 6.2832); c.fill();
    c.fillStyle = P.lumi; c.beginPath(); c.ellipse(x - l * 0.08, y + 2, l * 0.6, 9, 0, 0, 6.2832); c.fill();
  });
  kentta(KENTAT[2]); kentta(KENTAT[3]);

  // jäljet hangessa: yksi jalanjälki per isku (kantapää kontaktissa), haipuu tuulessa; lumipuuska jalan juuressa
  K.maailma(1.02, (c) => {
    V.jalkiAjat.forEach((ts, i) => {
      const age = t - ts; if (age < 0 || age > JALKI_T) return;
      const Xf = V.hx(ts) - 1.2 * HK / 7.5 + 14, D = i % 2 ? 0.985 : 1.015;
      if (!K.nakyy(D)) return;
      const [x, y, k] = K.p3(Xf, 0, D), a = 0.62 * (1 - smooth(0, JALKI_T, age));
      // jalanjälki = painauma hangessa: varjopuoli (vasen seinämä, valosta poispäin) sininen, oikea seinämä valossa (ei tummaa soikiota)
      // kengänpohjan muoto (päkiä + kanta, kärki kulkusuuntaan vasemmalle), ei soikiota: Niko P43/7 "jäähän reikä?"
      c.save(); c.globalAlpha = a;
      const pohja = (dx, dy) => { const X = (u) => x + dx + u * 21 * k, Y = (v) => y + 1.6 * k + dy + v * 4.2 * k; c.beginPath(); c.moveTo(X(-1), Y(0)); c.bezierCurveTo(X(-1), Y(-1.1), X(-0.2), Y(-1.05), X(0.15), Y(-0.55)); c.bezierCurveTo(X(0.4), Y(-0.75), X(1), Y(-0.8), X(1), Y(0)); c.bezierCurveTo(X(1), Y(0.8), X(0.4), Y(0.75), X(0.15), Y(0.6)); c.bezierCurveTo(X(-0.2), Y(1.05), X(-1), Y(1.1), X(-1), Y(0)); c.fill(); };   // yhtenäinen pohja: leveä päkiä, kapea kaari, kanta
      c.fillStyle = 'rgba(244,246,246,0.9)'; pohja(1.6 * k, 0.9 * k);       // valon puoleinen reuna
      c.fillStyle = 'rgba(150,166,184,0.75)'; pohja(0, 0);                  // painauma
      c.restore();
      if (age < PUUSKU_T) {   // lumi sinkoaa askeleesta tuulen mukana oikealle
        const e = age / PUUSKU_T;
        c.fillStyle = P.lumi; c.globalAlpha = 0.8 * (1 - e);
        for (let j = 0; j < 5; j++) { const hj = hash(i * 5.3 + j * 1.9); c.beginPath(); c.ellipse(x + (10 + 60 * e * (0.5 + hj)) * k, y - (6 + 24 * e * (0.4 + hj)) * k, (3 + 3 * hj) * k, (2.2 + 2 * hj) * k, 0, 0, 6.2832); c.fill(); }
        c.globalAlpha = 1;
      }
    });
  });

  // Kullervo jäällä: puskee vasemmalle pyryä vastaan
  K.taso(1, (c) => {
    const x = 960 + V.hx(t), y = VR;
    const w = (d) => clamp(0.4 + 0.6 * V.tuuliH(t - d) + 0.5 * puuskaLisa(d), 0, 1);
    const kuvaa = asento(V, t, S);
    K.hahmo(c, { x, y, korkeus: HK, suunta: -1, asento: kuvaa, tuuli: w(0), tuuliHelma: w(0.55), tuuliTukka: w(0.2), varjoAlfa: 0.2 });   // pyry: pehmeä, ei musta heittovarjo (saannot 13b)
    // uloshengityshöyry: yksi per tahdin alku (polvillaan per isku). Syntyy suusta: ensin eteenpäin (ulospuhallus), sitten
    // tuuli (oikealle) ja lämpö (ylös) kuljettavat sen pään ja selän yli; häipyy. Sijainti jää maailmaan (hän kävelee pois).
    for (const tb of V.hengit) {
      const ag = t - tb; if (ag < 0 || ag > HOYRY_T) continue;
      const m0 = luut(V, tb, S).suuKuva; if (!m0) continue;
      const e = ag / HOYRY_T, al = 0.55 * Math.pow(1 - e, 1.3) * smooth(0, 0.08, e);
      for (let j = 0; j < 3; j++) {
        const ag2 = Math.max(0, ag - 0.07 * j), ex = 1 - Math.exp(-ag2 / 0.3), tu = 1 - Math.exp(-ag2 / 0.6);
        const px = m0[0] - 2 - 40 * ex + 90 * (ag2 - 0.6 * tu) + 5 * j * ag2;
        const py = m0[1] + 1 - 26 * ex - (28 + 6 * j) * ag2 * (0.85 + 0.15 * Math.sin(vaihe + j)) - 10 * ag2 * ag2, r = 4 + (9 + 4 * j) * ag2;
        const g = c.createRadialGradient(px, py, 0, px, py, r); g.addColorStop(0, 'rgba(238,242,245,' + (0.75 * al * (1 - 0.15 * j)).toFixed(3) + ')'); g.addColorStop(1, 'rgba(238,242,245,0)');
        c.fillStyle = g; c.beginPath(); c.arc(px, py, r, 0, 6.2832); c.fill();
      }
    }
  });

  // puuska (aksentti_A_043): lumirintama pyyhkäisee vaakasuoraan vasemmalta hänen ylitseen (ohut verho + viirut)
  const u = (t - V.puuska.t) / PUUSKA.kesto;
  const puuskaGeom = () => { const xJ = 960 + V.hx(t), yJ = VR, h = HK; return { xf: xJ - 650 + 1250 * u, a: smooth(-0.4, 0.05, u) * (1 - smooth(0.8, 1.3, u)), lev: 560, y0: yJ - h * 1.45, y1: yJ + 30 }; };
  if (u > -0.4 && u < 1.3) K.taso(PUUSKA.DV, (c) => {   // sumuverho hahmon takana
    const { xf, a, y0, y1 } = puuskaGeom();
    // verho: pehmeä etureuna ja häntä, päällekkäisiä sumeita pusseja (ei kulmikasta reunaa)
    for (let col = 0; col < 3; col++) for (let i = 0; i < 12; i++) {
      const hy = (i + 0.5) / 12, yy = lerp(y0, y1, hy) + 14 * Math.sin(i * 1.9 + u * 5 + col), rx = 190 + 110 * hash(i * 3.7 + col * 5.1), ry = ((y1 - y0) / 12) * (1.1 + 0.5 * hash(i * 2.3 + col));
      const cx = xf - 30 - 70 * hash(i * 3.1 + col) - col * 190 - 40 * hy;
      c.save(); c.translate(cx, yy); c.scale(1, ry / rx);
      const g = c.createRadialGradient(0, 0, 0, 0, 0, rx);
      g.addColorStop(0, `rgba(226,230,231,${(0.34 * a).toFixed(3)})`); g.addColorStop(0.6, `rgba(226,230,231,${(0.17 * a).toFixed(3)})`); g.addColorStop(1, 'rgba(226,230,231,0)');
      c.fillStyle = g; c.fillRect(-rx, -rx, 2 * rx, 2 * rx); c.restore();
    }
  });
  if (u > -0.4 && u < 1.3) K.taso(PUUSKA.DV, (c) => {   // viirut hahmon takana (hahmo pysyy peittävänä)
    const { xf, a, lev, y0, y1 } = puuskaGeom();
    c.fillStyle = P.lumi; c.globalAlpha = 0.75 * a;
    for (let i = 0; i < 200; i++) {
      const hx2 = hash(i * 1.7 + 0.3), hy = hash(i * 3.9 + 0.7);
      const x = xf + 40 - (lev + 200) * hx2 ** 0.7, yy = lerp(y0, y1, hy);
      const l = 20 + 60 * hash(i * 5.1), r = 1.5 + 2.5 * hash(i * 7.3);
      c.beginPath(); c.moveTo(x - l, yy); c.quadraticCurveTo(x - l * 0.35, yy - r * 0.9, x, yy); c.quadraticCurveTo(x - l * 0.35, yy + r * 0.5, x - l, yy); c.fill();   // kapeneva viiru
    }
    c.globalAlpha = 1;
  });

  if (u > -0.4 && u < 1.3) K.taso(PUUSKA.D, (c) => {   // hahmon editse vain yksittäisiä hiutalepisteitä (A_043: sama rintama)
    const { xf, a, lev, y0, y1 } = puuskaGeom();
    c.fillStyle = P.lumi; c.globalAlpha = 0.85 * a;
    for (let i = 0; i < 36; i++) {
      const x = xf + 40 - (lev + 200) * hash(i * 1.9 + 0.3) ** 0.7, yy = lerp(y0, y1, hash(i * 4.1 + 0.7)), r = 1.8 + 2.4 * hash(i * 7.7);
      c.beginPath(); c.arc(x, yy, r, 0, 6.2832); c.fill();
    }
    c.globalAlpha = 1;
  });

  // etuala: lumikinokset jäällä (tuulen muotoilemat, varjopuoli oikealla), toistuvat maailman X:ssä; kuivia kaisloja rannan puolella lähdössä
  const kinokset = (D, n, siemen, kork, lev) => K.maailma(D, (c) => {
    for (let tile = -1; tile <= 1; tile++) for (let i = 0; i < n; i++) {
      const X = -PER / 2 + PER * hash(siemen + i * 2.3) + PER * (tile + Math.round((camX) / PER));
      if (!K.nakyy(D)) return;
      const [x, y, k] = K.p3(X, 0, D);
      if (x < -500 || x > 2420) continue;
      const rx = (lev * (0.7 + 0.6 * hash(siemen + i * 4.1))) * k, ry = kork * (0.6 + 0.8 * hash(siemen + i * 6.7)) * k;
      K.heittoVarjo(c, { x, y: y + ry * 0.08, alfa: 0.2, kehys: [x - rx - 4, y - ry - 4, x + rx + 4, y + ry * 0.2], leike: (cc) => cc.rect(-3000, y, 9000, 400) }, (b) => { b.beginPath(); b.ellipse(x - rx * 0.1, y + ry * 0.08, rx * 0.9, ry * 0.85, 0, Math.PI, 2 * Math.PI); b.fill(); });   // kinoksen heittovarjo jäälle
      c.fillStyle = P.lumiV; c.beginPath(); c.ellipse(x + rx * 0.14, y + ry * 0.12, rx, ry, 0, Math.PI, 2 * Math.PI); c.fill();
      c.fillStyle = P.lumi; c.beginPath(); c.ellipse(x - rx * 0.1, y + ry * 0.08, rx * 0.9, ry * 0.85, 0, Math.PI, 2 * Math.PI); c.fill();
      // tuisku: tuuli nostaa lumea kinoksen harjalta ja kuljettaa sen oikealle (pituus ja määrä orkesterin voimalla, kierto lumiT)
      for (let j = 0; j < 7; j++) {
        const hj = hash(siemen + i * 3.1 + j * 1.7), ph = (((lumiT * (0.35 + 0.5 * hj) + hj * 5) % 1) + 1) % 1;
        const L = (70 + 130 * hj) * k * (0.5 + 0.8 * amp), sx = x - rx * (0.7 - 1.3 * hash(siemen + j * 2.9 + i)) + L * ph, sy = y - ry * (0.9 - 0.25 * hj) * Math.sqrt(Math.max(0, 1 - ((sx - x) / rx) ** 2)) - 3 * k - 10 * k * ph;
        c.globalAlpha = 0.6 * Math.sin(Math.PI * ph) * (0.5 + 0.5 * amp); c.fillStyle = P.lumi;
        c.beginPath(); c.moveTo(sx - L * 0.5, sy + 1.5 * k); c.quadraticCurveTo(sx - L * 0.1, sy - 2.5 * k, sx + L * 0.2, sy); c.quadraticCurveTo(sx - L * 0.1, sy + 2 * k, sx - L * 0.5, sy + 1.5 * k); c.fill();
      }
      c.globalAlpha = 1;
    }
  });
  kinokset(0.92, 5, 11, 14, 90);
  kinokset(0.85, 4, 23, 22, 140);
  K.maailma(0.85, (c) => {   // rannan kuivat kaislat lumessa lähtökohdassa (maailman X 380..700)
    for (let i = 0; i < 6; i++) {
      const X = 380 + 60 * i, [x, y, k] = K.p3(X, 0, 0.85);
      if (!K.nakyy(0.85) || x < -300 || x > 2300) continue;
      K.kaislat(c, { x0: x - 40 * k, x1: x + 40 * k, y: y + 10 * k, h: (46 + 22 * hash(i * 5.1)) * k, n: 8, siemen: 40 + i, taipuma: tuuliK(0.25 + 0.2 * hash(i)), vari: P.kaisla, paksuus: 0.9 * k });
    }
  });
  K.taso(0.7, (c) => {   // polkupyörä hangessa rannan puolella: jäi taakse
    const y = yS(0.7) + 14, x = 1700, k = 0.7;
    K.heittoVarjo(c, { x, y: y + 24, alfa: 0.2, kehys: [x - 280, y - 150, x + 280, y + 30], leike: (cc) => cc.rect(-3000, y + 20, 9000, 400) }, (b) => {   // pyörän ja kinoksen heittovarjo jäälle
      b.save(); b.translate(x, y); b.rotate(-0.12); piirraPyora(b, { x: 0, y: 0, korkeus: 240 / k, suunta: 1, vaihe: 0.3 }); b.restore();
      b.beginPath(); b.moveTo(x - 260, y + 30); b.quadraticCurveTo(x - 120, y - 110, x + 40, y - 88); b.quadraticCurveTo(x + 200, y - 70, x + 260, y + 30); b.closePath(); b.fill();
    });
    c.save(); c.translate(x, y); c.rotate(-0.12); piirraPyora(c, { x: 0, y: 0, korkeus: 240 / k, suunta: 1, vaihe: 0.3 }); c.restore();
    c.fillStyle = P.lumiV; c.beginPath(); c.moveTo(x - 260, y + 30); c.quadraticCurveTo(x - 120, y - 110, x + 40, y - 88); c.quadraticCurveTo(x + 200, y - 70, x + 260, y + 30); c.closePath(); c.fill();
    c.fillStyle = P.lumi; c.beginPath(); c.moveTo(x - 260, y + 30); c.quadraticCurveTo(x - 130, y - 116, x + 30, y - 94); c.quadraticCurveTo(x + 110, y - 82, x + 160, y - 50); c.quadraticCurveTo(x + 20, y - 44, x - 260, y + 30); c.fill();
  });
  kentta(KENTAT[7]); kentta(KENTAT[5]);
  K.taso(1.035, (c) => tykkykuusi(c, K, t, S, V));   // etualan kehys: hahmon takana (D > 1), ruudulle lukittu   // hahmon edessä vain yksittäisiä hiutaleita (viiru_etu ja viiru_lahi eivät piirry hahmon päälle)
}

// ---- tykkykuusi (korttiaihe 13): etualan kehys ruudun vasemmassa reunassa. Ruutuun lukittu (ei ohitu hahmon kävellessä), piirretään hahmon TAKANA (D > 1),
// joten se ei voi peittää häntä; leveys on mitoitettu niin, ettei se yllä hahmon alueelle. Yksi nimetty valo: aurinko ruudulla oikealla ylhäällä. ----
const TK = { x0: 140, yb: 1062, H: 1000, N: 12, g: 600, iF: 4, lumi: '#F7F6F0', lumiV: '#9DB0C4', havu: '#141B21', havuValo: '#2E3E49' };
const VS = [0.9, -0.43];   // valon suunta ruudulla (kuva on peilattu: aurinko oikealla ylhäällä)
const tonal = (c, polku, varjo, valo, w) => {
  c.save(); c.beginPath(); polku(c); c.fillStyle = valo; c.fill(); c.clip();
  c.translate(-VS[0] * w, -VS[1] * w); c.beginPath(); polku(c); c.fillStyle = varjo; c.fill(); c.restore();
};
const kumpu = (x, y, r) => (cc) => {   // lumipaakku: kupera yläpinta, hieman riippuva alapinta
  cc.moveTo(x - r * 1.15, y);
  cc.bezierCurveTo(x - r * 1.1, y - r * 1.05, x + r * 0.2, y - r * 1.3, x + r * 1.15, y - r * 0.1);
  cc.bezierCurveTo(x + r * 0.9, y + r * 0.55, x - r * 0.5, y + r * 0.6, x - r * 1.15, y);
};
const kierto = (p, R, a) => [R[0] + (p[0] - R[0]) * Math.cos(a) - (p[1] - R[1]) * Math.sin(a), R[1] + (p[0] - R[0]) * Math.sin(a) + (p[1] - R[1]) * Math.cos(a)];
function tykkykuusi(c, K, t, S, V) {
  const D = 1.035, d = D - K.s, k = D / d;
  const sf = lerp(1, 1.4, smooth(2.6, 7.0, K.zoom));                               // lähempi kuva: puu kasvaa hieman, ankkuri vasen alakulma
  const tuuli = clamp(V.taso(t), 0, 1.2);                                           // orkesterin taso (inertialla): latva taipuu tuuleen
  const tau = t - V.puuska.t;                                                       // A_043
  const phiL = 0.14, om = 2 * Math.PI * 1.7, ze = 0.13, wd = om * Math.sqrt(1 - ze * ze);
  const phi = tau < 0 ? phiL : phiL * Math.exp(-ze * om * tau) * (Math.cos(wd * tau) + (ze * om / wd) * Math.sin(wd * tau));   // kuorman poisto: lepoasento vaihtuu, alkunopeus 0
  c.save();
  c.scale(1 / k, 1 / k); c.translate(-(960 - (960 * D + (K.P[0] - 960)) / d), -(540 - (540 * D + (K.P[1] - 540)) / d));   // pura tason siirto ja skaala: ruutukoordinaatit
  c.translate(1920, 0); c.scale(-1, 1);                                              // pura kuvan peilaus: piirretään ruudulla näkyvään suuntaan
  c.translate(0, 1080); c.scale(sf, sf); c.translate(0, -1080);
  const axX = (h) => TK.x0 - (80 + 45 * tuuli) * Math.pow(h / TK.H, 2.4);
  const T = [];
  for (let i = 0; i < TK.N; i++) {
    const f = i / (TK.N - 1), h = TK.H * (0.97 - 0.88 * Math.pow(f, 0.85)), th = 62 + 30 * f, y = TK.yb - h;
    T.push({ i, f, h, y, th, xa: axX(h - th * 0.4), hw: (24 + 185 * Math.pow(f, 0.8)) * (0.92 + 0.16 * hash(i * 3.1 + 5)), dr: 14 + 34 * f });
  }
  // latva: ohut johtoranka taipuu tuulen suuntaan (vasemmalle)
  { const t0 = T[0]; c.strokeStyle = TK.havu; c.lineCap = 'round'; c.lineWidth = 9; c.beginPath(); c.moveTo(t0.xa, t0.y - t0.th); c.quadraticCurveTo(axX(TK.H * 1.0), t0.y - t0.th - 55, axX(TK.H * 1.02) - 40, t0.y - t0.th - 80); c.stroke(); }
  // runko: näkyy alimpien oksien alla
  c.fillStyle = TK.havu; c.beginPath(); c.moveTo(TK.x0 - 16, TK.yb + 20); c.lineTo(TK.x0 - 7, TK.yb - 330); c.lineTo(TK.x0 + 7, TK.yb - 330); c.lineTo(TK.x0 + 16, TK.yb + 20); c.fill();
  const pitka = (ti, s) => (ti.i === TK.iF && s === 1 ? 1.5 : 1);   // yksi pitkä oksa sojottaa muita pidemmälle: sen kuorma putoaa vapaana näkyviin
  const lumpuja = (ti, s) => (ti.f < 0.02 ? [0.3, 0.6] : [0.28, 0.55, 0.82]).map((sj, j) => ({ j, sj, r: (22 + 24 * (1 - sj)) * (0.8 + 0.6 * ti.f) * (0.8 + 0.4 * hash(ti.i * 7 + j * 3 + s)) * (pitka(ti, s) > 1 ? 1.35 : 1) }));
  const vapautuu = (ti, s, l) => ti.i === TK.iF && s === 1 && l.j >= 1;     // putoavat paakut: oksan ulompi kaksi
  for (const ti of T) for (const s of [-1, 1]) {
    const R = [ti.xa, ti.y - ti.th], Tp = [ti.xa + s * ti.hw * pitka(ti, s), ti.y + ti.dr * pitka(ti, s)], B = [ti.xa, ti.y + 10];
    const kuorma = ti.i === TK.iF && s === 1;
    c.save();
    if (kuorma) { const a = phi; c.translate(R[0], R[1]); c.rotate(a); c.translate(-R[0], -R[1]); }
    const needle = (cc) => {
      cc.moveTo(R[0], R[1]); cc.lineTo(Tp[0], Tp[1]);
      for (let q = 1; q <= 4; q++) { const u = q / 4, bx = lerp(Tp[0], B[0], u), by = lerp(Tp[1], B[1], u); cc.lineTo(bx + s * 5 * (q % 2 ? 1 : -1), by + (q % 2 ? 11 : -3)); }
      cc.lineTo(B[0], B[1]); cc.closePath();
    };
    tonal(c, needle, TK.havu, TK.havuValo, 9);
    for (const l of lumpuja(ti, s)) {
      if (kuorma && tau >= 0 && vapautuu(ti, s, l)) continue;
      const p = [lerp(R[0], Tp[0], l.sj), lerp(R[1], Tp[1], l.sj) + 0.12 * l.r];
      tonal(c, kumpu(p[0], p[1], l.r), TK.lumiV, TK.lumi, l.r * 0.5);
    }
    c.restore();
    if (s === 1) { const r = ti.hw * 0.4; tonal(c, kumpu(ti.xa, ti.y - ti.th * 0.5, r), TK.lumiV, TK.lumi, r * 0.5); }   // keskilumi rungon päällä
  }
  // lumikinos puun juurella
  const kinos = (cc) => { cc.moveTo(-80, 1120); cc.lineTo(-80, 1048); cc.bezierCurveTo(60, 1006, 180, 1002, 300, 1038); cc.bezierCurveTo(380, 1054, 470, 1062, 540, 1072); cc.lineTo(540, 1120); };
  tonal(c, kinos, '#A9B9C8', '#F1F3F2', 16);
  // putoava lumikuorma (A_043): painovoima, yksi elementti; paakut hajoavat, osuvat kinokseen ja pöllähtävät
  if (tau >= 0 && tau < 6) {
    const ti = T[TK.iF], R = [ti.xa, ti.y - ti.th], Tp = [ti.xa + ti.hw * pitka(ti, 1), ti.y + ti.dr * pitka(ti, 1)];
    for (const l of lumpuja(ti, 1).filter((q) => vapautuu(ti, 1, q))) {
      const P0 = kierto([lerp(R[0], Tp[0], l.sj), lerp(R[1], Tp[1], l.sj) + 0.12 * l.r], R, phiL);
      for (let m = 0; m < 3; m++) {
        const hs = (n) => hash(l.j * 13.1 + m * 5.7 + n);
        const x0 = P0[0] + (hs(1) - 0.5) * l.r * 1.4, y0 = P0[1] - hs(2) * l.r * 0.5, cr = l.r * (0.5 + 0.35 * hs(3)), vx = 85 + (hs(4) - 0.5) * 80;   // joustava oksa sinkoaa kuorman ulospäin
        const yG = 1030 + 12 * hs(5), tL = Math.sqrt(2 * (yG - y0) / TK.g), xL = x0 + vx * tL;
        if (tau < tL) {
          const q = (s2) => [x0 + vx * s2, y0 + 0.5 * TK.g * s2 * s2];
          for (let j = 3; j >= 1; j--) { const s2 = Math.max(0, tau - 0.05 * j), pp = q(s2); c.globalAlpha = 0.22 / j * smooth(0, 0.1, tau); c.fillStyle = TK.lumi; c.beginPath(); c.ellipse(pp[0], pp[1], cr * 0.8, cr * 0.6, 0, 0, 6.2832); c.fill(); }   // jälki
          c.globalAlpha = 1;
          const pp = q(tau), rr = cr * (1 - 0.2 * Math.min(1, tau));
          tonal(c, (cc) => cc.ellipse(pp[0], pp[1], rr * 1.1, rr * 0.85, 0, 0, 6.2832), TK.lumiV, TK.lumi, rr * 0.5);
        } else {
          const e = clamp((tau - tL) / 1.1, 0, 1);
          for (let j = 0; j < 4; j++) {   // pöllähdys: pehmeitä valkoisia pilviä leviää maata pitkin ja nousee hitaasti
            const px = xL + (hs(10 + j) - 0.5) * (30 + 150 * e), py = yG - 4 - 38 * e * (0.4 + hs(20 + j)), r = cr * (0.9 + 2.2 * e) * (0.7 + 0.5 * hs(30 + j));
            const g = c.createRadialGradient(px, py, 0, px, py, r); const al = 0.6 * Math.pow(1 - e, 1.3) * smooth(0, 0.06, tau - tL);
            g.addColorStop(0, `rgba(247,246,240,${al.toFixed(3)})`); g.addColorStop(1, 'rgba(247,246,240,0)');
            c.fillStyle = g; c.beginPath(); c.arc(px, py, r, 0, 6.2832); c.fill();
          }
          const pr = cr * 1.2 * smooth(0, 0.2, tau - tL);   // kasa jää kinokselle
          tonal(c, (cc) => cc.ellipse(xL, yG + 2, pr * 1.5, pr * 0.45, 0, 0, 6.2832), TK.lumiV, TK.lumi, pr * 0.3);
        }
      }
    }
    if (tau < 0.9) {   // oksan sinkoama hienolumi: kevyitä hiukkasia, ilmanvastus
      for (let j = 0; j < 16; j++) {
        const hj = (n) => hash(j * 4.7 + n), dr = 1 - Math.exp(-tau / 0.35), a0 = -0.3 - 2.2 * hj(1);
        const px = Tp[0] - 40 + Math.cos(a0) * (30 + 60 * hj(2)) * dr - 10 * tau, py = Tp[1] - 20 + Math.sin(a0) * (30 + 60 * hj(3)) * dr + 18 * tau * tau;
        c.globalAlpha = 0.8 * (1 - tau / 0.9) * smooth(0, 0.05, tau); c.fillStyle = TK.lumi; c.beginPath(); c.arc(px, py, 3 + 4 * hj(4), 0, 6.2832); c.fill();
      }
      c.globalAlpha = 1;
    }
  }
  c.restore();
}

export const kortti = teeKortti({
  id: 'k15', peili: true, otsikko: 'Jää, lumipyry', paletti: P,
  valo: { kohti: [-0.85, -0.4], vari: '#F7F5EE', varjo: '#2A3848', heitto: [0.6, 0.2], reuna: 0.6, savy: 0.12 },
  horisontti: HOR, vesiraja: VR,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
