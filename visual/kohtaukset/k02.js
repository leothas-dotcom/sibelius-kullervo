// k02 "Saimaa · heinäkuu" – versio 4 (P27: kortti vain K01:ssä, kasvokuva, pyörä seisoo, roiske laiturin päässä).
// Kullervo seisoo laiturin päässä ja HUITOO veneelle, joka soutaa poispäin selällä (soutaja ja airot iskuissa). 1a käsi laskee, hartiat
// painuvat. 1b: käsi ottaa kortin rintataskusta (näkyvä ele) ja nostaa sen pienenä kädessä; kamera ajaa sulavasti lähikuvaan hänen
// KASVOISTAAN (hän katsoo korttia, sitten nostaa katseen järvelle). 1c: kamera vetäytyy, käsi vie kortin rintataskuun näkyvästi
// (kortti ei katoa ennen kuin käsi on taskulla). Ei korttilähikuvaa, ei kortin POV:ta. aksentti_A_002: aalto lyö laiturin pään
// takaa, hän nauraa. Pyörä seisoo koko ajan laiturin kannella hänen vieressään (renkaat kannella), hän ottaa tangosta kiinni lopussa.
// V4-ANKKURIT (uudet/muuttuneet rivit)
//   kortti rintataskusta käteen, käsi nostaa    | osa 'hyppäävä osa'.alku (1b)                          | käsi taskulle tStop+0.55 .. 1b+0.1, nousu 1b+0.1 .. +1.3 s
//   kamera -> kasvokuva (zoom ~8)             | 1b+0.9 .. 1b+2.2 (sisään), pito, ulos nousu(tCE)+0.2 .. 1c+1.5 | smoothstep, log-zoom
//   käsi vie kortin rintataskuun (näkyvä)     | viimeinen sävel (1c) +0.5 .. +1.5                     | smoothstep; kortti poistuu vasta kun käsi on taskulla
//   pyörä seisoo kannella (ei fadea)           | koko kohtaus                                          | rengaskontaktit kannen leveyden sisällä (X 124..244, D 0.94)
//   T-laiturin poikkilava (X 40..370, D 1.1..0.82) | koko kohtaus                                 | pyörän ja hänen jalkansa kokonaan lankuilla; heittovarjon leike sisältää poikkilavan
//   käsi varjostaa silmiä, seuraa venettä; valuu alas | harmonia_vaihto_002 (nousu 1.0 s) .. aksentti_B_004 (lasku 2.0 s) | smoothstep; katse seuraa venettä (kaanto, vakionopeus)
//   toinen käsi rintaan/repun hihnalle         | taso_askel_006 (sisään 0.8 s, ulos 1.1..2.0 s)         | smoothstep
//   painonsiirto (torso s1)                    | veden vaihe (orkesteri_aanekkyys integraali)           | ±2.5 astetta
//   kamera: yksi ajo ulos, ei takaisin         | aksentti_A_002 - 1.4 s .. A_002                        | smoothstep 1.4 s; sen jälkeen siirto tankoon cresc_aalto_004.alku + 1.3 s
//   roiske kolminkertaistettu: pylväs vyötärölle+, pisarat kannen yli | aksentti_A_002                  | nousu 0.35 s; etukerroksen pisarat lähtevät kannen kaukoreunasta
//   aallon harja ja roiske laiturin pään takana | aksentti_A_002 (ennen 0.9 s / nousu 0.35 s)           | piirto laiturin takana (kerros 1.3 / 1.25), alkupiste D 1.4
//
// ANKKURITAULUKKO (CLAUDE.md 1)
//   näkyvä asia / liike                      | cue / kanava                                        | aikavakio
//   kortti reunuksineen, sitten sisään       | paateema_0.alku                                     | pito 1.5 s, häivytys 2.2 s
//   kamera ajaa laituria pitkin -> 45 %      | paateema_0.alku+pito .. 1c alku (viim. sävel, E4)    | eteneminen = integroitu orkesteri_aanekkyys
//   kamera pysyy 1c:ssä (hidas lähestyminen) | 1c alku .. paateema_0.loppu                          |   (S.voima massa 3, kitka 1.5, pohja 0.3),
//   kamera -> puolikuva kasvoista            | paateema_0.loppu .. cresc_aalto_003.alku             |   normitettu ankkurien väliin, smoothstep
//   puolikuva, hidas ajo                     | cresc_aalto_003.alku -> (sama integraali)            | +6 % zoom / sama matka kuin edellinen väli
//   ele 1a paino                             | teema osa 'alkuaihe'                                 | sisään 0.25+0.8 s, ulos 0.3+0.5 s
//   ele 1b nousu                             | osa 'hyppäävä osa' alku .. viimeisen sävelen alku     | sisään 0.3+0.7 s
//   ele 1c lasku                             | viimeinen sävel (E4) .. paateema_0.loppu             | sisään 0.25+0.8 s, ulos loppu+0.3..+2.5 s
//   tuuli hahmossa (helma, tukka viiveellä)  | orkesteri_aanekkyys                                 | S.pehmea 0.3 / 1.2; viive helma 0.55, tukka 0.2 s
//   veden viivojen kulku / pituus            | orkesteri_aanekkyys voimana / tasona                 | S.voima massa 1.5 kitka 1 / S.pehmea 0.6, 2.5
//   kaislat, koivun lehvät taipuvat          | orkesteri_aanekkyys (-0.5) voimana, jousi            | S.voima massa 2, kitka 1.5, jousi 1
//   veneen keinunta                          | sama veden vaihe                                     | (yllä)
//   aalto lähestyy laiturin päätä            | aksentti_A_002 (ennen)                               | 0.9 s ennen
//   roiskeverho nousee hänen eteensä, putoaa | aksentti_A_002                                       | nousu 0.35 s, koko 1.2 s
//   vene kolahtaa laituria vasten, keinahtaa | aksentti_B_002                                       | S.ennakoi kosini 0.15 / 1.0 s
//   soutajan nojaus (selkä menosuuntaan, lantiosta) | fas(t)/2 = soutujakso u (0 veto alkaa, 0.40 veto päättyy, palautus) | nojaus +0.38..-0.28 rad smoothstep, ei pystyliikettä
//   kaislatupas veneen vieressä nytkähtää    | aksentti_B_003                                      | 0.15 / 0.9 s
//   rengas nousee veteen hänen taakseen      | aksentti_B_004                                       | rengas 1.8 s cuesta
//   yksi harjun mänty huojahtaa              | aksentti_B_005 (joka 6. mänty)                       | 0.1 / 1.0 s
//   takin helma ja tukka läpsähtävät         | aksentti_B_006                                       | 0.1 / 0.6 s
//   auringonsillan kimallus sammuu / syttyy  | korkea_pois_001 / korkea_sisaan_002                  | smoothstep 0.5 s
//   reunavalo tukassa syttyy                 | korkea_askel_002                                     | 0.35 / 1.5 s
//   kameran ajo hidastuu                     | ritardando_001                                       | ajovoima -45 % 6 s:ssa
//   veden viivojen värinä laiturin juuressa  | parina_ehdokas_002 (alku..loppu)                     | 0.3 s sisään/ulos
//   (tempo_epavarma_002: ei kuvaa, mittausepävarmuus)
// --- V2 (juoni, kortti, musiikkikerrokset) ---
//   huitominen veneelle (yksi heilautus/2 iskua) | S.ev.iskut (fas(t): C1-Hermite kaikkien iskujen läpi)  | käsi alas: tStop-0.6 .. tStop+0.6 (tStop = isku >= 'hyppäävä osa'.alku - 1 s)
//   soutajan airo hankaimesta (yksi näkyvä)   | sama fas(t) / 2 (soutuPose)                          | lapa vedessä u 0..0.44, nousee pinnan yli 0.40..0.48, laskee 0.88..0.98; kädet rintaan vedossa
//   veneen eteneminen = vetojen integraali    | sama fas(t) / 2 (soutuG)                             | vauhti 0.4..1.6 x keskivauhti (12 px/s), veto kiihdyttää, palautuksessa liukuu ja hidastuu
//   rengas lavan kohtaan veteen               | fas(t)/2 = jakso + 0.44                               | laajenee ja haalistuu 1.7 jaksossa (n. 2.3 s)
//   (poistettu P27: leikkaus korttilähikuvaan; tilalla kasvokuva, ks. V4-rivit)\r\n//   leikkaus pyörän ohjaustankoon             | cresc_aalto_004.alku .. aksentti_B_006                | tulo 0.8 s, ote sulkeutuu B_006:ssa 0.35 s
//   hartiat painuvat (1a)                     | pysähdys (viimeinen juoksuisku) .. osa 'hyppäävä osa'.alku | sisään 1.0 s, ulos 0.8 s
//   leuka nousee kortin yli (1b)              | 'hyppäävä osa'.alku + 0.9 .. viimeinen sävel (1c)    | 1.5 s sisään, ulos 0.75 s
//   vene selällä ajelehtii pois               | orkesteri_aanekkyys (veden vaihe), aksentti_B_002 = keinahdus | S.voima massa 1.5 kitka 1; 0.12 / 1.1 s
//   käsivarret aukeavat tuuleen               | orkesteri_aanekkyys (V.taso) tuulikanava, tasoitettu   | S.pehmea 0.6 / 2.5
//   vilkaisu olan yli renkaaseen              | aksentti_B_004                                       | ennakoi 0.5 / 1.4 s
//   nojaa tuuleen                             | cresc_aalto_003.alku                                   | smoothstep 1.3 s
//   nauru: ilme ja pää taakse                 | aksentti_A_002 (alku) .. +2.6 s                      | ennakoi 0.05 / 2.6 s
//   olkapäiden nytkähdys nauraessa            | iskut aksentti_A_002 .. +3.2 s (yksi per isku)        | ennakoi 0.12 / 0.4 s
//   käsi tarttuu pyörän ohjaustankoon         | cresc_aalto_004.alku .. aksentti_B_006 (otteen sulkeutuminen) | smoothstep
// V2.4: 1 pulssi = juoksun askeleet + nauru-nytkähdykset (iskut) | 2 melodia = kortti ylös/alas (1b/1c) ja leuka (nousu) fraasin mukaan | 3 basso = vene ja renkaan
//   nousu (B_002, B_004) | 4 soitinryhmä: kantaja jouset 0-12 s = vesi/vene liikkuu, puhaltimet 12 s-> = hän (kortti, tuuli hahmossa) | 5 pitkät: 1c-sävel E4 = kortti viedään taskuun,
//   sisääntulo = kasvokuva (ei korttia ruudulla)
// Diskreettien tekojen väli: pisin n. 3.9 s (15.7 käsivarret aukeavat, 19.6 vilkaisu, 23.5 nojaus, 25.7 aalto); ei yli 4 s.
// VALO (13b): aurinko matalalla vasemmalla horisontin yllä (kuvassa ~ x 520, y 505; kohti [-0.85,-0.45]) = VASTAVALO; heitto [0.45,0.22] eli varjot
// lankeavat oikealle ja katsojaa kohti. Hahmo, pyörä, tolppa ja vene heittävät varjon K.heittoVarjolla; pyörä on tumma + reunavalo vasemmalla.
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT, TOIMINNOT, PYORA, sekoitaAsento, piirraPyora } from '../keho.js';
import { korttiKuvaKehoon } from './kortti_esine.js';
const IHO = '#E7B592', IHO_V = '#C48E6D', HIHA = '#3F6AA6', HIHA_V = '#2C4C80';

const PITO = 1.5, HAIVYTYS = 2.2;
const HOR = 560, VR = 720;                               // horisontti ja vesiraja syvyydellä 1 (kuvan y)
const HAHMO = { X: 220, D: 1, korkeus: 240 };            // laiturin pää (viitetaso)
const LAITURI = { korkeus: 40, leveys: 150, keski: [[236, 1.07], [-10, 0.32], [-70, 0.16]] };
const PAA = { X: 205, leveys: 330, D0: 1.1, D1: 0.82 };   // T-laiturin poikkilava pään kohdalla (X 40..370): pyörä ja hän mahtuvat kokonaan lankuille
const ZOOM = { c1: 0.45, puoli: 4.0 };                    // 1c: hahmo 45 % kuvan korkeudesta; 'puolikuva' = hän ja pyörä kokonaan kuvassa (renkaat kannella, ei pyörän katkeamista)
const ROISKE = { D: 1.4, nousu: 0.35, kesto: 1.2, vyotaro: 0.62 };    // nousu ja koko kesto (s); D = alkupiste laiturin pään takana (vesi näkyy kannen reunan yli)
const PYORA_P = { X: 196, D: 0.94, kerr: 0.85, tolppaX: 262, tolppaD: 1.03 };   // pyörä seisoo kannella (renkaiden kosketuspisteet X 124..244, kansi 118..268 syvyydellä 0.94)
const FACE = { zoom: 8, ylos: 0.9 };                      // kasvokuva: zoom ja pään korkeus (osuus hahmon korkeudesta)
const POTKU = [0.3, 4.85, 120];                           // rintatasku (hahmon omat yksiköt, ikE: x, y, kulma)

const P = {   // paletti: persikka, ruusu, luumu, munakoiso, kerma (+ koivun oliivi, repun petrooli)
  tausta: '#2B2430',
  taivas: ['#E7C3BE', '#F2C79E', '#F8DCA9'], aurinko: '#FFF3D4', kehat: ['#FBE6B6', '#F7D49E'],
  pilvi: '#F7D9B8', pilviV: '#E3AFA2',
  kauko: '#D79F92', kaukoV: '#F0BE9A', harju2: '#AC7480', harju: '#5F4662', harjuValo: '#E9A27A', manty: '#3C2F46',
  vesi: ['#F2C495', '#E0A58B', '#B0808C', '#77607E', '#574A6C'], vesiValo: 'rgba(255,236,200,0.55)', vesiTumma: 'rgba(60,40,75,0.28)',
  kansi: '#C99070', kansiV: '#8E5E5A', kylki: '#4B3547', tolppa: '#3A2B3C', rako: '#7A5250',
  vene: '#EBDDC7', veneV: '#A08A8A', veneSisa: '#5B4652',
  koivu: '#F2E8D8', koivuV: '#B9A7A2', laikku: '#2E2834', lehti: '#4A4A3E', lehtiValo: '#A08C58',
  kaisla: '#3A3343', kaisla2: '#5D5544',
  vaahto: '#F6C878', vaahtoV: '#E3A25E', vaahtoValo: '#FFF2D2',
};

// --- taustan soutaja (P47): soutujakso u = 0..1 (0 = veto alkaa/airot veteen, 0.40 = veto päättyy, sitten palautus). Selkä menosuuntaan (vene menee vasemmalle, soutaja katsoo oikealle).
const SOUTU = { UV: 0.40, UE: 0.44, R: 1.6, SIVU: 4, KUN: -13 };    // vedon pituus, nosto veden pinnalta, airon vipusuhde, hankaimen x / korkeus veneen koordinaatistossa
const nojausS = (u) => (u < SOUTU.UV ? 0.38 + (-0.28 - 0.38) * smooth(0, SOUTU.UV, u) : -0.28 + (0.38 + 0.28) * smooth(SOUTU.UV, 1, u));
const soutuPose = (u) => {
  const a = nojausS(u);
  const ext = u < SOUTU.UV ? 1 - smooth(0.12, SOUTU.UV, u) : smooth(0.42, 0.75, u);                        // kädet suorina -> rintaan (veto), sitten ulos
  const nosto = smooth(SOUTU.UV, SOUTU.UV + 0.08, u) * (1 - smooth(0.88, 0.98, u));                         // 0 = lapa vedessä, 1 = lapa pinnan yllä
  const sh = [17 * Math.sin(a), -13 - 17 * Math.cos(a)];
  const h = [sh[0] + 4 + 10 * ext, -22 + 3 * nosto];
  const p = [SOUTU.SIVU, SOUTU.KUN];
  const b = [p[0] + SOUTU.R * (p[0] - h[0]), p[1] + SOUTU.R * (p[1] - h[1])];
  return { a, ext, nosto, sh, h, p, b };
};
// veneen vauhti: veto kiihdyttää, palautuksessa vene liukuu ja hidastuu (v/vka = 0.4 + 1.2 w); G(u) = vauhdin integraali, G(1) = 1 (etenemä per jakso)
const SOUTU_G = (() => {
  const n = 400, g = [0]; let s = 0;
  for (let i = 1; i <= n; i++) { const u = (i - 0.5) / n, w = u < SOUTU.UV ? smooth(0, SOUTU.UV, u) : 1 - smooth(SOUTU.UV, 1, u); s += 0.4 + 1.2 * w; g.push(s / n); }
  const k = 1 / g[n]; return g.map((x) => x * k);
})();
const soutuG = (u) => { const f = clamp(u, 0, 1) * 400, i = Math.min(399, Math.floor(f)); return SOUTU_G[i] + (SOUTU_G[i + 1] - SOUTU_G[i]) * (f - i); };
const soutuN = (n) => { const k = Math.floor(n); return k + soutuG(n - k); };

function valmistele(S) {
  const esi = S.teemaEsiintymat('paateema').find((e) => e.id === 'paateema_0');
  const osat = esi.osat || [];
  const savelet = esi.savelet || [];
  const t1a = osat[0].alku, t1b = osat[1].alku, t1c = savelet[savelet.length - 1].aika, tLoppu = esi.loppu;
  const tC = S.cue('cresc_aalto_003').alku;
  const roiske = S.cue('aksentti_A_002');
  const ta = (id) => { const c = S.cue(id); return c.t ?? c.alku; };
  const q = { b2: ta('aksentti_B_002'), b3: ta('aksentti_B_003'), b4: ta('aksentti_B_004'), b5: ta('aksentti_B_005'), b6: ta('aksentti_B_006'),
    pois: ta('korkea_pois_001'), sis: ta('korkea_sisaan_002'), ask: ta('korkea_askel_002'), par: S.cue('parina_ehdokas_002'), rit: S.cue('ritardando_001') };
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const eteneminen = S.voima((t) => 0.3 + A(t), { massa: 3, kitka: 1.5 });
  const tuuliV = S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 });
  const vaihe = S.voima((t) => 0.15 + A(t), { massa: 1.5, kitka: 1 });
  const taso = S.pehmea('orkesteri_aanekkyys', 0.6, 2.5);
  const tuuliH = S.pehmea('orkesteri_aanekkyys', 0.3, 1.2);
  const eteneminen2 = S.voima((t) => (0.3 + A(t)) * (1 - 0.45 * smooth(q.rit.alku, q.rit.alku + 6, t)), { massa: 3, kitka: 1.5 });   // ritardando_001: ajo hidastuu
  const F = (t) => eteneminen.paikka(t), F2 = (t) => eteneminen2.paikka(t);
  const osuus = (a, b, t) => clamp((F(t) - F(a)) / Math.max(F(b) - F(a), 1e-6), 0, 1);
  // --- iskujen vaihe: fas(t) = iskujen lukumäärä (C1-Hermite kaikkien iskujen läpi, vauhti jatkuva) ---
  const bi = S.ev.iskut.filter((x) => x >= esi.alku - 3 && x <= 32);
  const bsl = bi.map((x, k) => (k === 0 ? 1 / (bi[1] - bi[0]) : k === bi.length - 1 ? 1 / (x - bi[k - 1]) : 2 / (bi[k + 1] - bi[k - 1])));
  const fas = (t) => {
    const n = bi.length;
    if (t <= bi[0]) return (t - bi[0]) * bsl[0];
    if (t >= bi[n - 1]) return n - 1 + (t - bi[n - 1]) * bsl[n - 1];
    let k = 0; while (t > bi[k + 1]) k++;
    const h = bi[k + 1] - bi[k], u = (t - bi[k]) / h, u2 = u * u, u3 = u2 * u;
    return (2 * u3 - 3 * u2 + 1) * k + (u3 - 2 * u2 + u) * h * bsl[k] + (-2 * u3 + 3 * u2) * (k + 1) + (u3 - u2) * h * bsl[k + 1];
  };
  const tStop = bi.find((x) => x >= t1b - 1.0);
  const tCE = (S.ev.tahdin_alut || []).find((x) => x >= t1b + 2.0) ?? t1b + 3;
  const naurunIskut = S.ev.iskut.filter((x) => x >= roiske.t - 0.05 && x <= roiske.t + 3.2);
  const c4 = S.cue('cresc_aalto_004'), nyk = ta('aksentti_B_006');
  const kortinIK = TOIMINNOT.kortti(1).ikE;                         // käsi kortin katselussa (hahmon yksiköt)
  const tVar = { a: ta('harmonia_vaihto_002'), b: ta('harmonia_vaihto_003'), askel: ta('taso_askel_006') };   // varjostus, käden lasku, hihnaan tarttuminen
  return { tVar, esi, t1a, t1b, t1c, tLoppu, tC, roiske, q, F, F2, osuus, tuuliV, vaihe, taso, tuuliH, tA: esi.alku,
    fas, iskuKesto: (bi[bi.length - 1] - bi[0]) / (bi.length - 1), tStop, tCE, naurunIskut, tGrab: c4.alku, tOte: nyk, kortinIK,
    tPoc0: t1c + 0.5, tPoc1: t1c + 1.5,
    tPano1: [t1a, t1a + 1.2], tOtto: [q.sis, q.sis + 1.3], tPano2: [t1c + 0.5, t1c + 1.7] };
}

// laiturin kansi polkuna (heittovarjon leike), näkymän koordinaateissa
function kansiLeikeEkr(c, K) {
  const [[Xa, Da], [Xb, Db]] = LAITURI.keski, pts = [];
  for (const sx of [1, -1]) for (let i = 0; i <= 12; i++) {
    const v = sx > 0 ? i / 12 : 1 - i / 12, D = lerp(Da, Db, v);
    if (!K.nakyy(D)) continue;
    pts.push(K.p3(lerp(Xa, Xb, v) + sx * LAITURI.leveys / 2, LAITURI.korkeus, D));
  }
  pts.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])));
  c.closePath();
  // poikkilava (T-pää)
  const h = [[1, PAA.D0], [1, PAA.D1], [-1, PAA.D1], [-1, PAA.D0]].map(([sx, D]) => K.p3(PAA.X + sx * PAA.leveys / 2, LAITURI.korkeus, D));
  h.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])));
  c.closePath();
}

// laiturin kansi polkuna hahmon tasolle (heittovarjon leike): reunat keskilinjasta, K.p3 -> K.tasolle
function kansiLeike(c, K) {
  const [[Xa, Da], [Xb, Db]] = LAITURI.keski, pts = [];
  for (const sx of [1, -1]) for (let i = 0; i <= 12; i++) {
    const v = sx > 0 ? i / 12 : 1 - i / 12, D = lerp(Da, Db, v);
    if (!K.nakyy(D)) continue;
    pts.push(K.tasolle(K.p3(lerp(Xa, Xb, v) + sx * LAITURI.leveys / 2, LAITURI.korkeus, D), HAHMO.D));
  }
  pts.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])));
  c.closePath();
}
// hahmon paikka kuvassa (sommitelma levossa): jalat laiturin kannella
const jalat = (K) => [960 + HAHMO.X, K.horisontti + (K.vesiraja - K.horisontti - LAITURI.korkeus)];

function kamera(t, S, V) {
  const h = HAHMO.korkeus, yJ = VR - LAITURI.korkeus, xJ = 960 + HAHMO.X;
  const z1 = (ZOOM.c1 * 1080) / h, z2 = z1 * 1.06, z3 = ZOOM.puoli;
  const P0 = [960, 540], P1 = [xJ - 70, yJ - h * 0.5], P3 = [xJ - 18, yJ - 128];
  const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
  const tAlku = V.tA + PITO;
  const e1 = smooth(0, 1, V.osuus(tAlku, V.t1c, t));
  const e2 = V.osuus(V.t1c, V.tLoppu, t);
  const e3 = smooth(0, 1, V.osuus(V.tLoppu, V.tC, t));
  const e4 = (V.F2(t) - V.F2(V.tC)) / Math.max(V.F(V.tC) - V.F(V.tLoppu), 1e-6);
  let zoom = lz(1, z1, e1), x = lerp(P0[0], P1[0], e1), y = lerp(P0[1], P1[1], e1);
  if (t > V.t1c) zoom = lz(z1, z2, e2);
  if (t > V.tLoppu) { zoom = lz(z2, z3, e3); x = lerp(P1[0], P3[0], e3); y = lerp(P1[1], P3[1], e3); }
  if (t > V.tC) zoom = z3 * (1 + 0.06 * clamp(e4, 0, 1.5));
  // kasvokuva (1b): sulava ajo hänen kasvoihinsa kun kortti on noussut, ulos kun leuka nousee ja kortti viedään taskuun
  const fc = smooth(V.t1b + 0.9, V.t1b + 2.2, t) * (1 - smooth(V.tCE + 0.2, V.tPoc1, t));
  if (fc > 0.0005) { zoom = lz(zoom, FACE.zoom, fc); x = lerp(x, xJ - 16, fc); y = lerp(y, yJ - h * FACE.ylos, fc); }
  // aallon iskussa kuva vetäytyy hetkeksi, jotta laiturin reuna ja vesi näkyvät (aksentti_A_002)
  // YKSI ajo ulos: smoothstep 1.4 s päättyy iskuun, kuva pysyy leveänä loppuun asti (hän, pyörä ja koko pää näkyvät; ei ajoa takaisin sisään)
  const uR = t - V.roiske.t, dip = smooth(-1.4, 0, uR);
  if (dip > 0.001) { zoom *= 1 - 0.2 * dip; y = lerp(y, yJ - 112, dip); }
  // loppu: hidas siirto (1.3 s) kohti tankoa (cresc_aalto_004.alku ->), ei zoom-muutosta
  const lo = smooth(V.tGrab, V.tGrab + 1.3, t);
  if (lo > 0.001) { x = lerp(x, xJ - 70, lo); y = lerp(y, yJ - 130, lo); }
  const kehys = 1 - smooth(tAlku, tAlku + HAIVYTYS, t);
  return { x, y, zoom, kehys };
}

const ell = (c, x, y, rx, ry, v) => { c.fillStyle = v; c.beginPath(); c.ellipse(x, y, rx, ry, 0, 0, 2 * Math.PI); c.fill(); };
// pyörä vastavalossa (valo takaa vasemmalta): tummennus + ohut reunavalo valon puolelle (saannot 13b); piirto omaan puskuriin laitepikseleinä
let BUFP = null, BUFR = null;
function pyoraVastavalossa(c, K, o) {
  const V = K.valo, m = c.getTransform(), W = c.canvas.width, H = c.canvas.height, rs = H / 1080, L = V.kohti;
  if (!BUFP || BUFP.width < W || BUFP.height < H) { BUFP = new OffscreenCanvas(W, H); BUFR = new OffscreenCanvas(W, H); }
  const b = BUFP.getContext('2d'), r = BUFR.getContext('2d');
  b.setTransform(1, 0, 0, 1, 0, 0); b.globalCompositeOperation = 'source-over'; b.globalAlpha = 1; b.clearRect(0, 0, W, H);
  b.setTransform(m); piirraPyora(b, o);
  b.setTransform(1, 0, 0, 1, 0, 0); b.globalCompositeOperation = 'source-atop'; b.globalAlpha = 0.5; b.fillStyle = V.varjo; b.fillRect(0, 0, W, H);   // vastavalo: tumma
  const rw = 2 * rs;
  r.setTransform(1, 0, 0, 1, 0, 0); r.globalCompositeOperation = 'source-over'; r.globalAlpha = 1; r.clearRect(0, 0, W, H);
  r.drawImage(BUFP, 0, 0, W, H, 0, 0, W, H);
  r.globalCompositeOperation = 'source-in'; r.fillStyle = V.vari; r.fillRect(0, 0, W, H);
  r.globalCompositeOperation = 'destination-out'; r.drawImage(BUFP, 0, 0, W, H, -L[0] * rw, -L[1] * rw, W, H);
  b.globalCompositeOperation = 'source-atop'; b.globalAlpha = 0.85; b.drawImage(BUFR, 0, 0, W, H, 0, 0, W, H);
  b.globalAlpha = 1; b.globalCompositeOperation = 'source-over';
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(BUFP, 0, 0, W, H, 0, 0, W, H); c.restore();
}
function piirra(K, t, S, V) {
  const A = (x) => S.kanava('orkesteri_aanekkyys', x);
  const vaihe = V.vaihe.paikka(t), amp = clamp((V.taso(t) - 0.4) / 0.4, 0, 1);
  const tuuliK = (viive) => clamp(0.15 + 1.1 * V.tuuliV.paikka(t - viive), -1, 1);
  const yS = (D) => K.horisontti + (K.vesiraja - K.horisontti) / D;   // vesiraja syvyydellä D (kuvan y)
  const aurinko = [520, 505];
  const Q = V.q, en = (tt, ennen = 0.15, jalkeen = 1.0) => S.ennakoi([tt], t, { ennen, jalkeen, muoto: 'kosini' });
  // auringonsillan kimallus: sammuu korkea_pois_001:ssä, syttyy korkea_sisaan_002:ssa
  const kimallus = 1 - 0.8 * smooth(Q.pois - 0.1, Q.pois + 0.4, t) * (1 - smooth(Q.sis - 0.1, Q.sis + 0.4, t)) + 0.15 * smooth(Q.sis - 0.1, Q.sis + 0.4, t);
  const parE = smooth(Q.par.alku, Q.par.alku + 0.3, t) * (1 - smooth(Q.par.loppu - 0.3, Q.par.loppu, t));

  // taivas ja aurinko
  K.taso(40, (c) => {
    K.taivas(c, { kaistat: [{ y: 0, vari: P.taivas[0] }, { y: 250, vari: P.taivas[1] }, { y: 410, vari: P.taivas[2] }] });
    K.pilvi(c, { x: 1450, y: 190, l: 520, k: 46, siemen: 3, vari: P.pilvi, varjo: P.pilviV });
    K.pilvi(c, { x: 1780, y: 300, l: 300, k: 30, siemen: 7, vari: P.pilvi, varjo: P.pilviV });
    K.pilvi(c, { x: 260, y: 150, l: 380, k: 26, siemen: 11, vari: P.pilvi, varjo: P.pilviV });
  });
  K.taso(30, (c) => K.kiekko(c, { x: aurinko[0], y: aurinko[1], r: 50, vari: P.aurinko, kehat: [{ r: 1.9, vari: P.kehat[0] }, { r: 3.1, vari: P.kehat[1] }] }));

  // järvi (maailma): kaistat syvyyksittäin + heijastusviivat + auringon kiiltopylväs
  K.maailma(9, (c) => {
    const rajat = [[60, P.vesi[0]], [2.4, P.vesi[1]], [1.35, P.vesi[2]], [0.75, P.vesi[3]], [0.42, P.vesi[4]]];
    for (const [D, vari] of rajat) { const y = D > 50 ? K.p3(0, 0, 1e4)[1] : K.p3(0, 0, D)[1]; c.fillStyle = vari; c.fillRect(-2000, y, 6000, 4000); }
    const sx = K.nakyma(aurinko[0], aurinko[1], 30)[0];
    for (let i = 0; i < 70; i++) {
      const D = 1 / (0.12 + 3.6 * ((i + 0.5) / 70) ** 1.25);   // 8 .. 0.27
      if (!K.nakyy(D)) continue;
      const [, y, k] = K.p3(0, 0, D);
      const pak = Math.max(1.2, 2.2 * k);
      for (let j = 0; j < 4; j++) {
        const hs = hash(i * 7.1 + j * 3.3);
        let X = -1400 + 2800 * hash(i * 3.7 + j * 11.1) + vaihe * (25 + 30 * hs) * (j % 2 ? 1 : -0.6);
        X = ((X + 1400) % 2800 + 2800) % 2800 - 1400;
        const x = K.p3(X, 0, D)[0], l = (40 + 90 * hs) * (0.55 + 0.6 * amp) * k;
        c.fillStyle = j % 2 ? P.vesiTumma : P.vesiValo; c.fillRect(x - l / 2, y - pak / 2, l, pak);
      }
      const hw = (26 + 40 / D) * Math.min(k, 3) * 0.6;
      for (let j = 0; j < 2; j++) {
        const hs = hash(i * 13.3 + j * 5.9);
        const x = sx + (hs - 0.5) * 2 * hw + Math.sin(vaihe * (0.6 + hs) + i) * hw * 0.2;
        const l = hw * (0.3 + 0.5 * hash(i * 3 + j)) * (0.7 + 0.5 * amp);
        c.fillStyle = P.aurinko; c.globalAlpha = 0.85 * Math.min(kimallus, 1); c.fillRect(x - l / 2, y - pak * 0.6, l * (0.6 + 0.4 * Math.min(kimallus, 1.15)), pak * 1.2); c.globalAlpha = 1;
      }
    }
  });

  // vastaranta: kaukaiset vaarat, kaksi harjua, mäntyjä
  K.taso(7, (c) => K.vaara(c, { x0: -1200, x1: 3200, y: yS(7) + 2, h: 46, siemen: 2, vari: P.kauko, valoVari: P.kaukoV, valo: 4, alas: 2 }));
  K.taso(5.5, (c) => K.vaara(c, { x0: 1000, x1: 3400, y: yS(5.5) + 2, h: 190, siemen: 5, vari: P.harju2, valoVari: P.harjuValo, valo: 3, alas: 2,
    profiili: (x) => smooth(1000, 1700, x) * (0.75 + 0.25 * Math.cos(x * 0.004)) + 0.05 }));
  K.taso(4, (c) => {
    const yb = yS(4) + 2;
    const f = (x) => 0.06 + smooth(560, 1350, x) * (0.62 + 0.22 * Math.cos(x * 0.0052 + 1) + 0.12 * Math.cos(x * 0.013));
    K.vaara(c, { x0: -2000, x1: 3400, y: yb, h: 210, vari: P.harju, valoVari: P.harjuValo, valo: 3, profiili: f, alas: 2 });
    for (let i = 0; i < 40; i++) {
      const x = 660 + i * 52 + 40 * (hash(i * 3.3) - 0.5), hh = 210 * f(x);
      if (hh < 25 || hash(i * 9.1) < 0.18) continue;                      // aukkoja harjulla
      K.manty(c, { x, y: yb - hh + 18, h: 60 + 95 * hash(i * 5.7) ** 0.7, siemen: i + 1, tuuli: tuuliK(1.0) * 0.4 + (i % 6 === 2 ? 1.2 * en(Q.b5, 0.1, 1.0) : 0), vari: P.manty, valoVari: P.harjuValo, valo: 0.05 });
    }
  });
  // harjun heijastus veteen
  K.taso(3.98, (c) => {
    const yb = yS(4) + 2;
    c.fillStyle = 'rgba(70,45,80,0.22)'; c.beginPath(); c.moveTo(400, yb);
    for (let x = 400; x <= 3400; x += 20) { const f = 0.06 + smooth(560, 1350, x) * (0.62 + 0.22 * Math.cos(x * 0.0052 + 1) + 0.12 * Math.cos(x * 0.013)); c.lineTo(x + 4 * Math.sin(vaihe * 0.8 + x * 0.05), yb + 210 * f * 0.55); }
    c.lineTo(3400, yb); c.closePath(); c.fill();
  });

  // laituri (maailma) ja aalto
  K.maailma(1.2, (c) => {
    K.laituri(c, { keski: LAITURI.keski, leveys: LAITURI.leveys, korkeus: LAITURI.korkeus, kansi: P.kansi, kansiV: P.kansiV, kylki: P.kylki, tolppa: P.tolppa, rako: P.rako, lankut: 34 });
    K.laituri(c, { keski: [[PAA.X, PAA.D0], [PAA.X, PAA.D1]], leveys: PAA.leveys, korkeus: LAITURI.korkeus, kansi: P.kansi, kansiV: P.kansiV, kylki: P.kylki, tolppa: P.tolppa, rako: P.rako, lankut: 34 });
    // rengas laiturin tolpasta veteen (aksentti_B_004): laajenee ja haalistuu 1.8 s
    const rv = (t - Q.b4) / 1.8;
    if (rv > 0 && rv < 1) {
      const [rx, ry] = K.nakyma(kamera(Q.b4, S, V).x + 330, yS(2.0), 2.0), rk = K.p3(0, 0, 2.0)[2], r = (40 + 190 * rv) * rk;
      c.strokeStyle = P.vaahtoValo; c.globalAlpha = 0.85 * (1 - rv); c.lineWidth = Math.max(2.5, 5 * rk * (1 - rv));
      c.beginPath(); c.ellipse(rx, ry, r, r * 0.16, 0, 0, 2 * Math.PI); c.stroke(); c.globalAlpha = 1;
    }
    // veden viivojen värinä laiturin juuressa (parina_ehdokas_002, 17.8 Hz -> hidastettu värinä)
    if (parE > 0) for (let i = 0; i < 7; i++) {
      const [vx, vy, vk] = K.p3(HAHMO.X + 40 + 30 * i, 0, 0.85 + 0.03 * (i % 3));
      c.fillStyle = i % 2 ? P.vesiTumma : P.vaahtoValo;
      c.fillRect(vx - 40 * vk + 4 * parE * Math.sin(t * 17.8 * 0.5 + i * 1.7), vy + 2 * vk * (i % 3), 80 * vk, Math.max(1.6, 3 * vk));
    }
  });
  // lähestyvä aalto (aksentti_A_002): vaalea harja kulkee laiturin päätä kohti, piirretään laiturin TAKANA (kerros 1.3), ei kannen päälle
  K.maailma(1.3, (c) => {
    const dt = V.roiske.t - t;
    if (dt > 0 && dt < 0.9) {
      const e = smooth(0.9, 0.5, dt), D = ROISKE.D + 0.5 * (dt / 0.9);
      const [x0, y] = K.p3(HAHMO.X - 260, 0, D), [x1] = K.p3(HAHMO.X + 140, 0, D), k = K.p3(0, 0, D)[2];
      c.globalAlpha = e; c.fillStyle = P.vaahto; c.beginPath();
      c.moveTo(x0, y); c.quadraticCurveTo((x0 + x1) / 2, y - 9 * k, x1, y); c.quadraticCurveTo((x0 + x1) / 2, y + 3 * k, x0, y); c.fill(); c.globalAlpha = 1;
    }
  });
  // vene soutaa poispäin selällä (pieni, kaukana): soutaja istuu selkä menosuuntaan (vene vasemmalle), yksi näkyvä airo hankaimesta; veto/palautus = fas(t)/2 (2 iskua per jakso);
  // vene etenee vetojen integraalina (veto kiihdyttää, palautuksessa liukuu ja hidastuu); lavan kohtaan jää rengas; aksentti_B_002 = keinahdus
  K.taso(3.2, (c) => {
    const y = yS(3.2) + 8, kolhu = en(Q.b2, 0.12, 1.1);
    const n = V.fas(t) / 2, u = n - Math.floor(n), dJ = 12 * 2 * V.iskuKesto, N0 = soutuN(V.fas(V.tA) / 2);   // dJ = etenemä per jakso (keskivauhti 12 px/s)
    const bx = 700 - dJ * (soutuN(n) - N0), yw = y + 3;
    const keinu = 0.03 * Math.sin(vaihe * 0.9) * (0.5 + amp) + 0.05 * kolhu * Math.sin(10 * (t - Q.b2));
    const ps = soutuPose(u), nojaus = ps.a;
    // veneen varjo veteen samalla heitolla (ei tummaa soikiota): runko ja soutaja siluettina
    K.heittoVarjo(c, { x: bx, y: y + 4, alfa: 0.3, kehys: [bx - 70, y - 50, bx + 70, y + 6] }, (b) => {
      b.save(); b.translate(bx, y); b.rotate(keinu); b.beginPath(); b.moveTo(-50, -3); b.quadraticCurveTo(0, 12, 50, -3); b.closePath(); b.fill();
      b.save(); b.translate(0, -16); b.rotate(nojaus); b.fillRect(-5, -19, 10, 19); b.beginPath(); b.ellipse(0, -26, 4.6, 5.2, 0, 0, 2 * Math.PI); b.fill(); b.restore(); b.restore();
    });
    // renkaat veteen: lapa nousee pinnalta jakson kohdassa UE; rengas jää veteen (maailman paikka = veneen paikka sillä hetkellä + lavan x) ja laajenee
    const pE = soutuPose(SOUTU.UE);
    for (let j = Math.floor(n) - 2; j <= Math.floor(n); j++) {
      const age = n - (j + SOUTU.UE); if (age <= 0 || age > 1.7) continue;
      const xr = 700 - dJ * (j + soutuG(SOUTU.UE) - N0) + pE.b[0], r = 2.5 + 8 * age;
      c.strokeStyle = P.vaahtoValo; c.globalAlpha = 0.85 * (1 - age / 1.7); c.lineWidth = 1.5;
      c.beginPath(); c.ellipse(xr, yw + 0.8, r, r * 0.22, 0, 0, 2 * Math.PI); c.stroke(); c.globalAlpha = 1;
    }
    // soutaja (selkä menosuuntaan = vasemmalle, kasvot oikealle): lantio kiinteä (0,-13) veneen koordinaatistossa, ylävartalo nojaa lantiosta
    c.save(); c.translate(bx, yw); c.rotate(keinu);
    c.save(); c.translate(0, -13); c.rotate(nojaus);
    const pol = (pts, vari) => { c.fillStyle = vari; c.strokeStyle = vari; c.lineWidth = 1.6; c.lineJoin = 'round'; c.beginPath(); pts.forEach(([px, py], i) => i ? c.lineTo(px, py) : c.moveTo(px, py)); c.closePath(); c.fill(); c.stroke(); };
    pol([[-4.5, 0], [4.5, 0], [6, -19], [-6, -19]], '#A8524A');
    pol([[-4.5, 0], [-2.5, 0], [-4, -19], [-6, -19]], '#C97A63');
    c.fillStyle = '#D9A27E'; c.fillRect(-1.5, -22, 3, 3);
    c.beginPath(); c.ellipse(0, -26, 4.6, 5.2, 0, 0, 2 * Math.PI); c.fill();
    c.fillStyle = '#3A3550'; c.beginPath(); c.ellipse(0, -26.6, 4.9, 4.6, 0, Math.PI, 2 * Math.PI); c.fill();
    c.beginPath(); c.ellipse(-4.6, -26.4, 2.8, 1, 0, 0, 2 * Math.PI); c.fill();
    c.restore();
    K.vene(c, { x: 0, y: 0, l: 100, keinu: 0, vari: P.vene, variV: P.veneV, sisa: P.veneSisa });
    // lähempi airo hankaimesta (piirretään rungon päälle): kahva kädessä, vipu hankaimen kautta, lapa pinnalle (veto) tai pinnan yläpuolelle (palautus)
    const { h, p, b, sh, ext } = ps, ln = (x0, y0, x1, y1, lw, vari) => { c.strokeStyle = vari; c.lineWidth = lw; c.lineCap = 'round'; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke(); };
    ln(h[0], h[1], b[0], b[1], 1.5, '#8E5E5A');
    const dx = b[0] - p[0], dy = b[1] - p[1], dl = Math.hypot(dx, dy); ln(b[0] - dx / dl * 7, b[1] - dy / dl * 7, b[0], b[1], 3.4, '#C9A58F');
    c.fillStyle = '#8E5E5A'; c.beginPath(); c.arc(p[0], p[1], 1.5, 0, 2 * Math.PI); c.fill();
    // lähempi käsivarsi olkapäästä kahvaan (kyynärpää taakse ja alas, kun käsi on rinnalla)
    const el = [(sh[0] + h[0]) / 2 - 3 * (1 - ext), (sh[1] + h[1]) / 2 + 2 + 1.5 * (1 - ext)];
    c.strokeStyle = '#A8524A'; c.lineWidth = 2.6; c.lineJoin = 'round'; c.beginPath(); c.moveTo(sh[0], sh[1] + 1); c.lineTo(el[0], el[1]); c.lineTo(h[0], h[1]); c.stroke();
    c.fillStyle = '#D9A27E'; c.beginPath(); c.arc(h[0], h[1], 1.6, 0, 2 * Math.PI); c.fill();
    c.restore();
  });

  // pieni kaislatupas veneen vieressä: nytkähtää cuessa aksentti_B_003
  K.taso(0.9, (c) => {
    const y = yS(0.9) + 4;
    K.kaislat(c, { x0: 1010, x1: 1070, y, h: 70, n: 7, siemen: 21, taipuma: 0.3 * tuuliK(0.2) + 0.9 * en(Q.b3, 0.12, 0.9), vari: P.kaisla });
  });

  // pyörä seisoo laiturin kannella hänen vieressään koko kohtauksen (ei fadea, ei siirtoa): molemmat renkaat kannen pinnalla (apuK = kannen pinta),
  // piirretään hänen EDESTÄÄN (D 0.94 < 1.0) eli hän seisoo pyörän takana ja runko ei leikkaa vartalon läpi; tolppa taustalla (D 1.03)
  const Hh = HAHMO.korkeus, apuK = (X, D) => K.p3(X, LAITURI.korkeus, D);
  const pyoraTieto = () => { const [x, y, k] = apuK(PYORA_P.X, PYORA_P.D); return { x, y, k, Hp: Hh * k * PYORA_P.kerr / 7.5 }; };
  K.maailma(PYORA_P.tolppaD, (c) => {
    const [tx, ty, tk] = apuK(PYORA_P.tolppaX, PYORA_P.tolppaD);
    K.heittoVarjo(c, { x: tx, y: ty, leike: kansiLeikeEkr, kehys: [tx - 40 * tk, ty - 160 * tk, tx + 40 * tk, ty] }, (b) => { b.fillRect(tx - 4.5 * tk, ty - 150 * tk, 9 * tk, 150 * tk); });
    c.fillStyle = P.tolppa; c.fillRect(tx - 4.5 * tk, ty - 150 * tk, 9 * tk, 150 * tk);
  });
  K.maailma(PYORA_P.D, (c) => {
    const b = pyoraTieto(), po = { x: b.x, y: b.y, korkeus: Hh * b.k * PYORA_P.kerr, suunta: -1, vaihe: 0, osa: 'kaikki' };
    K.heittoVarjo(c, { x: b.x, y: b.y, leike: kansiLeikeEkr, kehys: [b.x - 5 * b.Hp, b.y - 5 * b.Hp, b.x + 5 * b.Hp, b.y] }, (s) => { piirraPyora(s, { ...po, siluetti: '#000' }); });
    pyoraVastavalossa(c, K, po);
  });

  // Kullervo laiturin päässä: huitoo, 1a, (leikkaus 1b), leuka nousee, 1c kortti taskuun, nauru
  K.maailma(1.0, (c) => {
    const [px, py, pk] = apuK(HAHMO.X, 1.0);
    const paino = smooth(V.tStop - 0.1, V.tStop + 0.9, t) * (1 - smooth(V.t1b - 0.3, V.t1b + 0.5, t));
    const nousu = smooth(V.tCE, V.tCE + 1.2, t) * (1 - smooth(V.t1c + 0.3, V.t1c + 1.0, t));
    const lasku = smooth(V.t1c - 0.25, V.t1c + 0.8, t) * (1 - smooth(V.tLoppu + 0.3, V.tLoppu + 2.5, t));
    const w = (d) => 0.3 + 0.6 * V.tuuliH(t - d);
    const isku6 = en(Q.b6, 0.1, 0.6);
    K.valo.reuna = 0.55 + 0.35 * en(Q.ask, 0.35, 1.5);
    let pose = { ...ASENNOT.tuulessa, vT: [2, 26, 4], kE: 0.5, kT: 0.4, paino, nousu, lasku };   // rennot, puoliksi koukussa sormet ja pehmeä kaukokyynärpää (rigin seisoo-asennon 0,35 tienoilla)
    const nauru = S.ennakoi([V.roiske.t], t, { ennen: 0.05, jalkeen: 2.6, muoto: 'kosini' });
    const nytk = V.naurunIskut.length ? S.ennakoi(V.naurunIskut, t, { ennen: 0.12, jalkeen: 0.4, muoto: 'kosini' }) : 0;
    const aukeaa = clamp((V.taso(t) - 0.45) / 0.35, 0, 1) * smooth(V.tLoppu + 0.5, V.tLoppu + 2.5, t) * (1 - smooth(V.roiske.t - 0.4, V.roiske.t + 0.2, t));
    const nojaa = smooth(V.tC - 0.3, V.tC + 1.0, t) * (1 - smooth(V.roiske.t - 0.2, V.roiske.t + 0.8, t));
    if (aukeaa > 0.001) {
      const ennen = pose;
      pose = sekoitaAsento(pose, TOIMINNOT.tasapaino(1, { kallistus: 0.5 * nojaa }), 0.55 * aukeaa);
      // kaukokäsi ei suoristu tankoa kohti: pehmeä kyynärpää, rento käsi (aukeaminen näkyy lähikädessä ja kehossa)
      pose.vT = [ennen.vT[0], Math.max(ennen.vT[1], 30), ennen.vT[2]]; pose.kT = 0.4; pose.jT = ennen.jT;
    }
    // 16-23 s: tekoja, ei pysyvää asentoa: (a) käsi nousee silmille varjostamaan ja seuraa venettä (harmonia_vaihto_002), valuu hitaasti alas B_004:stä (2 s) eikä pysy paikallaan;
    // (b) vilkaisu olan yli (B_004, alla); (c) toinen käsi hakee repun hihnan (taso_askel_006) ja irtoaa; (d) katse seuraa venettä (vakionopeus) ja painonsiirto veden vaiheesta
    const sh = smooth(V.tVar.a, V.tVar.a + 1.0, t) * (1 - smooth(V.q.b4, V.q.b4 + 2.0, t));
    if (sh > 0.001) pose = sekoitaAsento(pose, TOIMINNOT.kasiSilmille(1, { pohja: pose }), sh);   // tähystys rigin toiminnolla: kämmen otsalla, sormet sivulle
    const hi = smooth(V.tVar.askel, V.tVar.askel + 0.8, t) * (1 - smooth(V.tVar.askel + 1.1, V.tVar.askel + 2.0, t));
    if (hi > 0.001) pose = sekoitaAsento(pose, { ...pose, ikT: [0.14, 5.75, 100, 1], kT: 2 }, hi);   // hihna: nivelkaari
    const seuraa = smooth(V.tLoppu + 0.5, V.tLoppu + 8.5, t) * (1 - smooth(V.roiske.t - 0.5, V.roiske.t, t));
    pose.kaanto = (pose.kaanto ?? 0.62) + 0.07 * seuraa;
    pose.s1 = (pose.s1 ?? 0) + 2.5 * Math.sin(vaihe * 0.9) * smooth(V.tLoppu + 0.5, V.tLoppu + 2.5, t);
    pose.kaanto = (pose.kaanto ?? 0.62) - 0.3 * en(Q.b4, 0.5, 1.4);
    // kortti (P61 §8): kortti liikkuu VAIN yhteisen TOIMINNOT.korttiTaskuun kautta: pano povitaskuun (K01:n kortti, paateema_0.alku +1.2 s),
    // otto (korkea_sisaan_002 +1.3 s), pano (1c-sävel E4 +0.5 +1.2 s). Välillä kortti on kädessä (katselu) tai taskussa; kohtaus ei aseta kortti-arvoa.
    const kk = smooth(V.t1b - 0.3, V.t1b + 1.0, t) * (1 - smooth(V.tPoc0 + 0.3, V.tPoc1 + 0.9, t));
    if (kk > 0.001) pose = sekoitaAsento(pose, { ...TOIMINNOT.kortti(1), nousu: pose.nousu, paino: pose.paino }, kk);
    const vPano1 = clamp((t - V.tPano1[0]) / (V.tPano1[1] - V.tPano1[0]), 0, 1);
    const vOtto = 1 - clamp((t - V.tOtto[0]) / (V.tOtto[1] - V.tOtto[0]), 0, 1);
    const vPano2 = clamp((t - V.tPano2[0]) / (V.tPano2[1] - V.tPano2[0]), 0, 1);
    const kortinPito = { pito: [V.kortinIK[0], V.kortinIK[1], V.kortinIK[2]], kulma: 26 };
    if (t < V.tPano1[1]) pose = TOIMINNOT.korttiTaskuun({ ...pose, ikE: [0, 0, 0, 0] }, vPano1, { kulma: 26 });
    else if (t >= V.tOtto[0] && t < V.tPoc1 + 1.0) pose = TOIMINNOT.korttiTaskuun({ ...pose, ikE: [0, 0, 0, 0] }, t < V.tPano2[0] ? vOtto : vPano2, kortinPito);
    // kortti katselussa kallistuu hänen katseensa suuntaan (kuva kohti häntä, ei kohti katsojaa): kierto ramppaa korttiTaskuun-vaiheiden välissä
    const kKatse = smooth(V.tOtto[1], V.tOtto[1] + 0.6, t) * (1 - smooth(V.tPano2[0] - 0.6, V.tPano2[0], t));
    if (kKatse > 0.001 && pose.kortti) pose = { ...pose, korttiKierto: (pose.korttiKierto || 0) + 38 * kKatse };
    // huitominen veneelle: käsi ylhäällä heiluu iskujen tahtiin, laskee 1a:ssa
    const vw = 1 - smooth(V.tStop - 0.6, V.tStop + 0.6, t);
    const hw = vw * smooth(V.tPano1[1], V.tPano1[1] + 0.8, t);   // huitominen alkaa vasta kun kortti on taskussa (paateema_0.alku + 1.2 s)
    if (vw > 0.001) pose = { ...pose, ilme: 'paatos' };
    if (hw > 0.001) pose = sekoitaAsento(pose, { ...pose, ikE: [0.9 + 0.8 * Math.sin(Math.PI * V.fas(t)), 7.6, 95, 1], kE: 0.4 }, hw);   // nivelkaari: käsi laskee yhtenä kaarena
    if (nauru > 0.02) {
      const A0 = ASENNOT.laulaa.ilme;
      pose = { ...pose, ilme: { ...A0, luomiAukko: lerp(0.6, 0.12, nauru), alaluomiJannitys: 0.8 * nauru, poskiJannitys: 0.9 * nauru, suuAukko: 1.0 * nauru, suuLeveys: 1.0 * nauru,
        suuKaari: 1.0 * nauru, ylahuuliNosto: 0.8 * nauru, leukaAlas: 0.3 * nauru, kulmaSisa: -0.05, kulmaUlko: 0.15 * nauru, katseY: 0, kulmaKurtistus: 0 },
        paa: pose.paa - 16 * nauru - 6 * nytk, kaula: pose.kaula - 5 * nauru, olat: (pose.olat || 0) + 0.2 * nytk * nauru };
    }
    // vapaa kaukokäsi pitää pyörän tangosta kiinni (otepiste tangon pinnalla) kunnes käsivarret aukeavat tuuleen; irtoaa nivelkaarella
    const gT = smooth(V.tPano1[1], V.tPano1[1] + 1.0, t) * (1 - smooth(V.tLoppu + 0.3, V.tLoppu + 1.6, t));
    if (gT > 0.001) {
      const b = pyoraTieto(), Hf = Hh * pk / 7.5, gx = b.x - 0.8 * b.Hp, gy = b.y - 4.7 * b.Hp;
      pose = sekoitaAsento(pose, { ...pose, ikT: [(px - gx) / Hf, (py - gy) / Hf, 84, 1], kT: 2 }, gT);
    }
    // loppu: hän kääntyy pyörään päin ja tarttuu tankoon rigin kädellä (cresc_aalto_004.alku .. aksentti_B_006): ote lasketaan pyörän kahvasta
    const ote = smooth(V.tGrab, V.tOte - 0.3, t), kiinni = smooth(V.tOte - 0.3, V.tOte + 0.05, t);
    if (ote > 0.001) {
      const b = pyoraTieto(), gx = b.x - 0.95 * b.Hp, gy = b.y - 4.72 * b.Hp, Hf = Hh * pk / 7.5;   // PYORA.kahvaE (suunta -1 -> x vasemmalle); ikE hahmon yksiköissä
      pose = { ...pose, ikE: [(px - gx) / Hf, (py - gy) / Hf, 84, ote], kE: 4.6 * kiinni, kaanto: (pose.kaanto ?? 0.62) + 0.12 * ote,
        paa: pose.paa + 9 * ote, kaula: (pose.kaula || 0) + 4 * ote, ilme: { ...pose.ilme, katseY: 0.5 * ote } };
    }
    // 1c:n lasku-muunnin suoristaa kyynärpäät (lerp -> 3): kompensoidaan, jotta vapaa kaukokäsi jää pehmeästi koukkuun (ei lukittua kyynärpäätä, sääntö 19b d)
    if (lasku > 0.001 && lasku < 0.85 && !(pose.ikT && pose.ikT[3] > 0)) pose = { ...pose, vT: [pose.vT[0], Math.max(pose.vT[1], (28 - 3 * lasku) / (1 - lasku)), pose.vT[2]] };
    pose = { ...pose, korttiKuva: korttiKuvaKehoon({ valittu: 1 }) };
    K.hahmo(c, { x: px, y: py, korkeus: Hh * pk, suunta: -1, asento: pose, tuuli: w(0), tuuliHelma: Math.min(1, w(0.55) + 0.5 * isku6), tuuliTukka: Math.min(1, w(0.2) + 0.4 * isku6),
      varjoLeike: kansiLeikeEkr });
  });

  // aallon roiske (aksentti_A_002): vettä. Aalto lyö laiturin päähän; vaahtorengas leviää vedessä, suihkut ja pisarat lentävät painovoiman mukaan
  // (y = y0 - v0*u + g*u^2/2, u = aika iskusta) ja putoavat takaisin; rengas ja pisarat häviävät laskiessaan.
  const u = t - V.roiske.t;
  if (u > 0 && u < ROISKE.kesto + 0.6) {
    const roisku = (c, kerros) => {
      const dX = (HAHMO.X + 8 - (K.P[0] - 960)) * (ROISKE.D - K.s) / (1.07 - K.s) + (K.P[0] - 960);   // sama näkölinja kuin laiturin pää (D 1.07), mutta kauempana
      const [ox, oy0, ok0] = K.p3(dX, 0, ROISKE.D);                          // vesiraja laiturin pään TAKANA (kansi peittää alaosan)
      const reuna = K.p3(dX * (PAA.D0 - K.s) / (ROISKE.D - K.s), LAITURI.korkeus, PAA.D0)[1];   // poikkilavan kaukoreunan y (sama näkölinja): etukerroksen pisarat lähtevät siitä, eivät kannen läpi
      const oy = kerros === 'taka' ? oy0 : Math.min(oy0, reuna - 2);
      const ok = ok0 * 1.25;                                                  // koko kuten ennen (kauempana -> pienempi) kompensoitu
      const g = 640 * ok, Hh2 = HAHMO.korkeus * K.p3(0, 0, 1)[2];
      const fade = 1 - smooth(ROISKE.kesto * 0.75, ROISKE.kesto + 0.6, u);
      const vaah = 'rgba(255,243,222,', varj = 'rgba(176,128,140,';
      if (kerros === 'taka') {
        // vaahtorengas vedessä: laajenee ja haalistuu
        const rv = clamp(u / 1.1, 0, 1), r = (40 + 260 * (1 - (1 - rv) ** 2)) * ok;
        c.strokeStyle = vaah + (0.7 * (1 - rv)) + ')'; c.lineWidth = Math.max(2, 6 * ok * (1 - rv)); c.beginPath(); c.ellipse(ox, oy + 6 * ok, r, r * 0.17, 0, 0, 2 * Math.PI); c.stroke();
        // vesipatsas: läpikuultava kohoava nousu iskussa (kapea, madaltuu)
        const ph = Math.sin(Math.PI * clamp(u / 0.8, 0, 1)) ** 1.3 * Hh2 * 0.78;
        if (ph > 2) { const w = 70 * ok * (0.7 + 0.3 * (1 - u)); c.fillStyle = vaah + (0.5 * fade) + ')'; c.beginPath(); c.moveTo(ox - w, oy); c.quadraticCurveTo(ox - w * 0.5, oy - ph * 0.8, ox, oy - ph); c.quadraticCurveTo(ox + w * 0.5, oy - ph * 0.8, ox + w, oy); c.closePath(); c.fill(); }
      }
      if (kerros === 'taka') for (let j = 0; j < 16; j++) {   // vaahtomassa iskukohdassa: kohoaa ja vajoaa
        const hj = hash(j * 3.1 + 70), xj = ox + (hj - 0.5) * 230 * ok, rj = (7 + 15 * hash(j * 5.3)) * ok;
        const hh = Math.sin(Math.PI * clamp(u / 0.9, 0, 1)) ** 1.2 * (40 + 80 * (1 - Math.abs(hj - 0.5) * 2)) * ok;
        c.fillStyle = vaah + (0.42 * fade) + ')'; c.beginPath(); c.arc(xj, oy - hh + rj * 0.4, rj, 0, 2 * Math.PI); c.fill();
        c.fillStyle = varj + (0.18 * fade) + ')'; c.beginPath(); c.arc(xj + rj * 0.2, oy - hh + rj * 0.9, rj * 0.7, 0, Math.PI); c.fill();
      }
      const N = kerros === 'taka' ? 90 : 28;
      for (let i = 0; i < N; i++) {
        const hs = hash(i * 1.37 + (kerros === 'taka' ? 2 : 40)), hv = hash(i * 2.91 + 5), ha = hash(i * 4.13 + 9);
        const ang = (kerros === 'taka' ? 0.5 : 0.35) + (ha - 0.5) * 2 * (kerros === 'taka' ? 0.62 : 0.5);   // 0 = pystysuoraan
        const dir = (i % 2 ? 1 : -1) * Math.sin(ang), vy0 = (kerros === 'taka' ? 470 : 430) * ok * (0.55 + 0.6 * hv) * Math.cos(ang) * 1.2;
        const vx0 = vy0 * Math.tan(ang) * (i % 2 ? 1 : -1) * 0.8, u0 = hs * 0.12, uu = u - u0;
        if (uu <= 0) continue;
        const posX = (q) => ox + (hs - 0.5) * 70 * ok + vx0 * q, posY = (q) => oy - vy0 * q + 0.5 * g * q * q;
        const x = posX(uu), y = posY(uu);
        if (y > oy + (kerros === 'taka' ? 4 : 95) * ok && uu > 0.2) continue;   // putosi veteen (etukerros: laskeutui kannelle hänen eteensä)
        const vx = vx0, vy = -vy0 + g * uu, sp = Math.hypot(vx, vy), r = (2.4 + 3.6 * hash(i * 7.3)) * ok * (kerros === 'taka' ? 1.1 : 1.6);
        const a2 = Math.atan2(vy, vx), len = r * (1 + clamp(sp / (500 * ok), 0, 0.9));
        const al = (0.4 + 0.35 * hv) * (1 - smooth(0.7, 1.0, clamp(uu / (2 * vy0 / g), 0, 1))) * fade;
        if (al < 0.02) continue;
        // pisaran häntä (läpikuultava), pää, varjopuoli alla
        if (kerros === 'taka' && hv > 0.45) {
          c.strokeStyle = vaah + (al * 0.28) + ')'; c.lineWidth = r * 1.3; c.lineCap = 'round';
          c.beginPath(); c.moveTo(posX(Math.max(0, uu - 0.1)), posY(Math.max(0, uu - 0.1))); c.lineTo(x, y); c.stroke();
        }
        c.save(); c.translate(x, y); c.rotate(a2);
        c.fillStyle = varj + (al * 0.5) + ')'; c.beginPath(); c.ellipse(0.3 * r, 0.35 * r, len, r, 0, 0, 2 * Math.PI); c.fill();
        c.fillStyle = vaah + al + ')'; c.beginPath(); c.ellipse(0, 0, len, r * 0.85, 0, 0, 2 * Math.PI); c.fill();
        c.restore();
      }
    };
    K.maailma(1.25, (c) => roisku(c, 'taka'));                                  // laiturin takana: vesi nousee pään yli, ei kannen läpi
    K.maailma(0.9, (c) => roisku(c, 'etu'));                                    // pisarat lentävät kaaressa pään yli kannelle hänen eteensä; lähtö kannen kaukoreunasta
  }

  // etuala: koivu vasemmalla, kaislat kulmissa (kehyksenä)
  K.taso(0.42, (c) => K.koivu(c, { x: 105, y: 1180, h: 1250, siemen: 4, tuuli: tuuliK(0.5) * 0.6, runko: P.koivu, runkoV: P.koivuV, laikku: P.laikku, lehti: P.lehti, lehtiValo: P.lehtiValo }));
  K.taso(0.34, (c) => {
    K.kaislat(c, { x0: 1480, x1: 2000, y: 1100, h: 300, n: 34, siemen: 2, taipuma: tuuliK(0.3), vari: P.kaisla });
    K.kaislat(c, { x0: -40, x1: 360, y: 1100, h: 230, n: 26, siemen: 9, taipuma: tuuliK(0.4), vari: P.kaisla });
  });
  K.taso(0.3, (c) => K.kaislat(c, { x0: 1620, x1: 2050, y: 1110, h: 380, n: 16, siemen: 5, taipuma: tuuliK(0.2), vari: P.kaisla2, paksuus: 1.3 }));
}

const kortti = teeKortti({
  id: 'k02', peili: true, otsikko: 'Saimaa · heinäkuu', paletti: P,
  valo: { kohti: [-0.85, -0.45], vari: '#FFD9A0', varjo: '#3A2C48', heitto: [0.45, 0.22], reuna: 0.55, savy: 0.1 },
  horisontti: HOR, vesiraja: VR,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;


