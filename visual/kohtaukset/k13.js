// k13 "Ensilumi" – versio 5 (käsikirjoitus v3 K13, §3.8, §3.2a + Nikon katselupalaute 7.12.). Kirjasto: visual/kortti.js, kortti: kortti_esine.js (vain kuva kädessä).
// Sama lampi kuin K12. HAN EI HALUA MITAAN (ainoa hetki, kun hän ei yritä): aurinko murtautuu (aksentti_A_039), hän nostaa kasvot valoon, ojentaa kämmenen
// ohi lipuvaa ensimmäistä hiutaletta kohti (se menee ohi), seuraa katseella, ja toinen hiutale laskeutuu kämmenelle ehjänä. Hän ELÄÄ koko pidetyn soinnun ajan:
// paino siirtyy, kämmen nousee ja kallistuu, toinen käsi nousee suojaamaan, katse käy vedessä pizzicatojen kohdalla, hymy syntyy vaiheittain, lopuksi hän
// PUHALTAA hiutaleen pois (aksentti_B_131). Joutsenen varjo pyyhkii yli (aksentti_A_040). Hän polvistuu ja koskettaa sormella rannan jäätyvää lätäkköä; rytmin
// vaihdossa jää halkeaa sormen alta. Pilvi palaa, valo kylmenee, lampi jäätyy reunoilta, hiutaleet alkavat jäädä jään päälle. Kortti (ruutu 7) on vain esine:
// hän vilkaisee sitä pienenä kädessään (~1,5 s, ei lähikuvaa, ei peukaloa, ei POV:ta; 3.2a) ja kävelee pois.
// TAUSTA LUETTAVAKSI: lampi = sinertävä pehmeä liuku horisontin hehkusta rantaan, vastarannan metsän HEIJASTUS veteen, väreet (perspektiivissä), kaislat
// vedessä heijastuksineen ja rannan lumireuna; ei vaakakaistoja.
// HIUTALE VETEEN: avoveteen osuva hiutale SULAA pintaan (pieni heikko rengas + valon välähdys); kun reunajää on kasvanut sen kohdalle, hiutale jää valkoisena.
// VALONLÄHDE: matala aamuaurinko AURINKO (430,400) kuvassa vasemmalla horisontin tuntumassa; varjot lankeavat siitä poispäin (oikealle, katsojaa kohti).
// YKSI VARJO (hahmolla): lähtee jalkapohjista poispäin auringosta, pituus ja voimakkuus seuraavat auringon näkyvyyttä (sunVis; pilven alla ei heittovarjoa),
// ja se SEURAA MAAN MUOTOA: maanVarjo() siirtää varjon sarakkeittain V.maa(x):n mukaan (penger nousee oikealle; hän kävelee rinnettä alas, jolloin varjo
// taittuu ja muuttuu jatkuvasti askelen mukana). Ei kontaktikiekkoa: kirjaston K.hahmo kontakti = 0, varjoAlfa = 0 (musta ellipsi tuli kortti.js piirraHahmo
// kohdasta "2. kontaktivarjo": oletus kontakti 0.34, ellipsin muotoinen tumma liukuma).
// Asu jatkuu: villahuivi (talvi 0.6 kuten K11) ja hengityshöyry tahdinalkujen tahtiin.
// Käyttö: visual/index.html?kohtaus=k13
//
// ANKKURITAULUKKO (CLAUDE.md 1)
//   kuvan tapahtuma / liike                           | cue / kanava                                      | aikavakio
//   -- viisi musiikkikerrosta --
//   1 PULSSI: hänen askeleensa kävelyssä               | tahdin_alut (aloitus) + iskut (yksi askel per isku) | Hermite, alku nopeudesta 0
//     kortin otto povitaskusta, vilkaisu, pano taskuun | tahdin_alut b1 -> b2 (otto), b2 -> b3 (vilkaisu), b3 -> matala_askel_021 (pano) | 1.26 s / 1.24 s / 1.61 s (TOIMINNOT.korttiTaskuun)
//     hengityshöyry: yksi uloshengitys per tahdin alku | tahdin_alut                                       | 2.0 s
//   2 MELODIA: hymy syntyy vaiheittain (0 -> 0.2 -> 0.4 -> 0.55 -> 0.78) | fermaatti_028 alku, melodia_huippu_083, cresc_kaari_007, fraasi_alku_094 | kaari 0.5..2 s
//     katse/pää: aurinkoon, ohi lipuvaan hiutaleeseen, laskeutuvaan, veteen (pizz), joutsenta, jäähän | aksentti_A_039, korkea_askel_042, korkea_pois_011, taso_askel_114, aksentti_B_129/130, aksentti_A_040 | 1.4 / 1.2 / 0.5 / 0.7 s
//     kämmen: nousee, kallistuu, tulee kasvoille        | melodia_huippu_081, korkea_pois_011, fraasi_alku_092, melodia_huippu_083, fraasi_alku_094, aksentti_B_131 | kaari (jatkuva nopeus)
//     toinen käsi nousee suojaamaan, laskee             | fermaatti_028 + 0.2 .. melodia_huippu_083; aksentti_B_131 + 0.4 | 1.2 s
//     paino siirtyy (lantio) ja lantion kallistus       | taso_askel_110, melodia_huippu_081, fraasi_alku_092/093/094, aksentti_A_040 | kaari, väli alle 3 s
//     puhallus (huulet pyöreinä, pää kallistuu)         | aksentti_B_131                                    | 0.7 s sisään, 0.65 s ulos
//   3 BASSO/maa: pilven eteneminen, valon jäähtyminen, jään kasvu | S.voima(0.3+matala) (matalat jouset), dim_aalto_031 .. loppu; jää tasanne_021 .. loppu | massa 2 kitka 1.5
//   4 SOITIN: jouset = lumi ja tuuli (orkesteri_aanekkyys S.voima); fagotit+matalat = pilvi ja jää (yllä)
//             huilu/korkea = kiiltopylvään välke (S.pehmea korkea) ja hengitys (hartiat) | korkea              | 0.15 / 0.8 s ; 0.6 / 1.4 s
//             kayratorvet, muut_vasket: ≈0 tutissa, ei käytetä; puupuhaltimet ≈0 → teemaesiintymä sivuteema_b_3 kantaa; jouset_pizz heikko → cuet kantavat
//   5 PIDETYT: kämmen ojossa pidetyn soinnun ajan      | pitkat H3 (388.7–405.7) alku .. loppu             | nousu tIn → melodia_huippu_081, lasku loppu+2 s
//              reunavalo tukassa kasvaa                 | fermaatti_027                                     | 1.5 s
//   -- cuet --
//   valo: aurinko murtautuu pilvestä, valo leviää horisontista hangelle ja veteen | lautaset 388,06 s (S.ev.lautaset) = aksentti_A_039 | 0.3 s (kova raja, VALO)
//   tuuli, sara, vesi (kaislat nykäisevät)              | korkea_isku_ehdokas_023 (S.ennakoi), orkesteri    | gauss 1.6 s
//   kamera sisään + sulka alkaa leijua                  | korkea_askel_042 .. tasanne_020 / fermaatti_028   | integroitu orkesteri
//   hengitys / ele                                      | korkea_pois_011, korkea_askel_043, korkea_sisaan_012 (korkea-kanava) | 0.6 / 1.4 s
//   1. hiutale lipuu kämmenen ohi ja jatkaa alas        | korkea_askel_042 .. korkea_pois_011 + 1.4 s       | tasainen vauhti 55 px/s
//   hiutale kämmenelle, ehjänä                          | fermaatti_028 alku (lasku 1.8 s, tasainen)        | 1.8 s
//   hiutale puhalletaan pois, sulaa ilmassa             | aksentti_B_131 .. +1.7 s                          | kiihtyvä 0 -> 1.7 s
//   VUOROTTELEVAT PIZZICATOT: A = rengas lähellä rantaa, B = rengas kaukana selällä (toisella puolella kuvaa), pieni vaalea piste + rengas, 1,2 s | S.ev.pizz_vuoro (mitattu; luokka A/B, t = näppäys) | rengas syntyy täsmälleen t:ssä, hiipuu 1,2 s; paikka siemenestä (indeksi) näppäyshetken kameralla
//   hiutaleet jäävät jään päälle valkoisina             | tasanne_021 .. loppu (jään reuna ohittaa ne)      | S.voima(matala), reunajää 2.5 s
//   sulka veteen (kelluu, pieni rengas)                 | fermaatti_028 alku                                | 1.5 s
//   joutsenen varjo hahmon yli, hiutale sulaa           | aksentti_A_040                                    | 1.1 s
//   kämmen laskee                                       | korkea_askel_043 / pitkat.loppu                   | 2 s
//   hän polvistuu ja koskettaa riitettä (reunajäätä)   | aksentti_A_040+0.9 .. rytmi_vaihto-huippu         | 1.4 s alas; kosketus pysyy
//   riite halkeaa sormen kohdalta (EI lumessa), hän säpsähtää ja nousee | rytmi_vaihto-kanavan huippu (rytmin vaihto 409.46)| halkeama 0.5 s; nousu 0.9 s
//   (HUOM: tuottajan pyyntö "halkeaa matala_askel_021:ssä" ristiriidassa aikavälin 406.5–409.5 kanssa: matala_askel_021 on 414.8 → sidottu rytmin vaihtoon; matala_askel_021 halkaisee kaukorannan jään)
//   pilvi etenee, aurinko peittyy, valo kylmenee        | dim_aalto_031 (tyyntyy) .. loppu, matalat jouset  | S.voima
//   lampi jäätyy reunoilta (lähi- ja kaukoranta)        | tasanne_021 (reunajää 2.5 s) .. loppu (matalat jouset) | S.voima
//   jään halkeama kaukorannalta                         | matala_askel_021                                  | 0.3 s
//   varjo: pituus ja voimakkuus (sunVis), seuraa maata  | aksentti_A_039 .. dim_aalto_031 (auringon näkyvyys), hahmon askelvaihe (iskut) | S.voima / Hermite
//   kamera: laaja, sisään, puoli, kävely                | yllä olevat                                       | smooth
// Pisin väli ilman tekoa: noin 1.5 s (jokaisen avainkäyrän väli on alle 3 s ja nopeus jatkuva; hengitys ja painonsiirto käyvät koko ajan).
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { TOIMINNOT, ASENNOT, piirraKeho, kavely, sekoitaAsento } from '../keho.js';
import { ILMEET, sekoita as sekoitaIlme } from '../hahmo.js';
import { korttiKuvaKehoon } from './kortti_esine.js';

const HOR = 520, VR = 780;
const HK = 240, HX = 260;                       // hahmo rannalla (viitetaso), kasvot vasemmalle aurinkoa kohti
const ASKEL = 4.4 * HK / 7.5;                   // kävelysykli (kaksi askelta) px: jalat eivät liu'u
const ZOOM = { keski: 3.1, lahi: 5.4, puoli: 2.7, kavely: 2.2 };
const VALO = 0.3;                               // valon reunan kulku kaukaa lähelle (s): lautanen (S.ev.lautaset 388,06 s) = aurinko murtautuu pilvestä, valo leviää horisontista hangelle ja veteen 0,3 s:ssa
const AURINKO = [430, 400];
const ZS = 900, VARJO_PIT = 1.6;                // auringon etäisyys taakse (maan tasossa) ja varjon pituus korkeutta kohti
const HIUTALE_T = 2.4, RENGAS_T = 1.8, HOYRY_T = 2.0;
const TALVI = 0.6;                               // villahuivi (keho.js: talvi > 0.3), kuten K11

const P = {
  tausta: '#2E2C30',
  taivas: ['#E9DCC0', '#F3E7CC', '#FAF0DA', '#FFF7E6'], aurinko: '#FFFBF0', kehat: ['#FBEFD2', '#F5E2B8'],
  pilvi: '#CFC6B8', pilviV: '#A9A7A8', pilviReuna: '#FFF4DC',
  metsa: '#4E4F55', metsaLumi: '#F4F0E6', harju: '#8F8C90',
  vesi: ['#F2E6CE', '#DAD6C6', '#B9C3C6', '#98AAB5', '#7B91A1', '#6A8194'], kiilto: '#FFFBF0',
  lumi: '#F0DEE6', lumiV: '#ADBBD8', ruoho: '#8A7A5C',   // Nikon kortti 11 (G): lumi sinistä ja vaaleaa roosaa; valkoinen vain auringon osumakohdassa
  kaisla: '#3E3B38', sulka: '#FFFFFF',
  harmaa: { taivas: ['#7D8794', '#98A0A6', '#B3B2A8', '#C7BFA9'], vesi: ['#B2B1A6', '#A3A9A6', '#96A0A4', '#7F8E99', '#6B7C89', '#5C6E7C'], lumi: '#A6AEC4', metsa: '#3F474F', harju: '#5E6670' },
};

const KORTTI_KUVA_7 = korttiKuvaKehoon({ valittu: 7, kaydyt: [1, 2, 3, 4, 5, 6], kuluma: 0.6, vari: 'talvi' });

function valmistele(S) {
  const ta = (id) => { const c = S.cue(id); return c.t ?? c.alku; };
  const tA = ta('aksentti_A_039'), tIn = ta('korkea_askel_042'), tT20 = S.cue('tasanne_020').alku, tT21 = S.cue('tasanne_021').alku;
  const f27 = S.cue('fermaatti_027'), f28 = S.cue('fermaatti_028'), tA40 = ta('aksentti_A_040'), tLoppu = ta('subito_f_020');
  const dim = S.cue('dim_aalto_031'), tMatala = ta('matala_askel_021');
  const sb = S.teemaEsiintymat('sivuteema_b').find((e) => e.id === 'sivuteema_b_3');
  const pk = (S.ev.pitkat || []).find((p) => p.midi === 59 && p.kesto > 10 && Math.abs(p.alku - tA) < 2) || { alku: tA + 0.7, loppu: tA40 };
  // vuorottelevat pizzicatot (mitattu lista S.ev.pizz_vuoro; A = iskulla -> rengas lähellä rantaa, B = iskujen välissä -> rengas kaukana); i = indeksi listassa (siemen)
  const pv = (S.ev.pizz_vuoro || []).map((x, i) => ({ ...x, i })).filter((x) => x.t >= tA && x.t < tLoppu + 0.001);
  // lautanen (S.ev.lautaset) A_039:n kohdalla: aurinko murtautuu pilvestä
  const tLaut = ((S.ev.lautaset || []).map((x) => x.t).find((x) => Math.abs(x - tA) < 0.5)) ?? tA;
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
  // alkukävely: hän tulee leveässä kuvassa kävellen ja pysähtyy täsmälleen korkea_askel_042:ssa (inertia: nopeus laskee nollaan); 2 askelta (v 0..VP)
  const VP = 1.0, sP = (t) => clamp((t - tA) / (tIn - tA), 0, 1), vPre = (t) => VP * (1 - (1 - sP(t)) * (1 - sP(t)));
  const hx = (t) => 960 + HX - vk(t) * ASKEL + ASKEL * VP * (1 - sP(t)) * (1 - sP(t));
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
  // elävyys: ankkurit melodian huipuista, fraasien alusta, tasoaskeleista ja pizzicatoista (väli aina alle 3 s)
  const c = (id) => ta(id);
  const N = { m81: c('melodia_huippu_081'), m83: c('melodia_huippu_083'), m84: c('melodia_huippu_084'), f91: c('fraasi_alku_091'), f92: c('fraasi_alku_092'), f93: c('fraasi_alku_093'), f94: c('fraasi_alku_094'),
    tPois: c('korkea_pois_011'), tSis: c('korkea_sisaan_012'), t114: c('taso_askel_114'), t110: c('taso_askel_110'), t112: c('taso_askel_112'), t113: c('taso_askel_113'),
    tB129: c('aksentti_B_129'), tB130: c('aksentti_B_130'), tB131: c('aksentti_B_131'), tB132: c('aksentti_B_132'), tCresc: S.cue('cresc_kaari_007').alku, tC36: S.cue('cresc_aalto_036').alku };
    // maan muoto: rannan penger (lumikinos) nousee oikealle; hän kävelee rinnettä alas vasemmalle (viitetaso-x -> korkeus px, + ylös)
  const maa = (x) => 20 * smooth(1010, 1290, x);
  return { tA, tIn, tT20, tT21, f27, f28, tA40, tLoppu, dim, tMatala, pk, vPre, sbA: sb ? sb.alku : tA + 4.7, pv, tLaut, tV, b1, b2, b3, hx, vk, G, osuus, tahditKaikki, N, maa, vaihe0: vaihe,
    pilviP: (t) => osuusP(dim.alku, tLoppu, t), jaa: (t) => Math.pow(osuusP(tT21, tLoppu, t), 2), lumiV, vaihe, hengitys, valke };
}

// pehmeä kaari avainten (aika, arvo) läpi: Catmull-Rom-tyyppinen, nopeus jatkuva (ei pysähdystä avaimissa); päissä tasainen
function kaari(av) {
  const n = av.length - 1;
  const m = av.map((q, i) => (i === 0 || i === n ? 0 : (av[i + 1][1] - av[i - 1][1]) / (av[i + 1][0] - av[i - 1][0])));
  return (t) => {
    if (t <= av[0][0]) return av[0][1];
    if (t >= av[n][0]) return av[n][1];
    let i = 0; while (t > av[i + 1][0]) i++;
    const h = av[i + 1][0] - av[i][0], u = (t - av[i][0]) / h, u2 = u * u, u3 = u2 * u;
    return (2 * u3 - 3 * u2 + 1) * av[i][1] + (u3 - 2 * u2 + u) * h * m[i] + (-2 * u3 + 3 * u2) * av[i + 1][1] + (u3 - u2) * h * m[i + 1];
  };
}
const ikkuna = (a, b, c, d, t) => smooth(a, b, t) * (1 - smooth(c, d, t));   // nousee a..b, laskee c..d
// elävyyden avainkäyrät (aika = cue, arvo = tavoite). Rakennetaan kerran per V.
function elava(V) {
  if (V._el) return V._el;
  const N = V.N, tl = V.tLoppu;
  const lx = kaari([[V.tA, 0], [N.t110, 0.1], [N.m81, -0.05], [N.f92, 0.1], [V.f28.alku, -0.02], [N.f93 + 0.6, -0.1], [N.m83, 0.04], [N.f94 - 0.8, 0.13], [N.tB131, -0.04], [V.tA40, -0.12], [V.tA40 + 1.6, 0], [tl, 0]]);
  const lk = kaari([[V.tA, 0], [N.t110, -2], [N.m81, 1.5], [N.f92, -2], [V.f28.alku, 1.5], [N.m83, -1.5], [N.f94, 2], [N.tB131, -1], [V.tA40 + 1.2, 1], [tl, 0]]);
  // lähikäsi (ikE): [x eteen, y ylös] päänmittoina kämmenen perusasennosta
  const hx = kaari([[V.tIn, 0], [N.m81 - 0.3, 0.1], [N.tPois - 0.3, 0.3], [N.f91 + 2.0, 0.12], [N.f92, 0.02], [V.f28.alku, 0], [N.tB129 + 0.3, -0.04], [N.m83, -0.22], [N.f94 - 1.0, -0.3], [N.tB131 - 0.2, -0.34], [N.tB131 + 0.7, -0.08], [V.tA40 + 0.5, 0], [tl, 0]]);
  const hy = kaari([[V.tIn, 0], [N.m81 - 0.3, 0.3], [N.tPois - 0.3, 0.52], [N.f91 + 2.0, 0.2], [N.f92, 0.08], [V.f28.alku, 0.04], [V.f28.alku + 0.5, -0.07], [N.m83, 0.1], [N.f94 - 1.0, 0.34], [N.tB131 - 0.2, 0.46], [N.tB131 + 0.7, 0.1], [V.tA40 + 0.5, 0], [tl, 0]]);
  const hr = kaari([[V.tIn, 0], [N.m81, -10], [N.tPois, -20], [N.f92, 6], [V.f28.alku, 0], [N.m83, 8], [N.tB131, -14], [V.tA40 + 0.5, 0], [tl, 0]]);   // kämmenen kallistus (asteina)
  // katse: + y alas; + x eteen (vasemmalle)
  const gx = kaari([[V.tA, 0.1], [V.tIn, 0.2], [N.m81, 0.5], [N.tPois, 0.7], [N.f92, 0.3], [V.f28.alku, 0.15], [N.tB129, 0.6], [N.tB129 + 0.6, 0.15], [N.tB130, 0.55], [N.tB130 + 0.6, 0.15], [N.tB131 + 0.2, 0.3], [V.tA40, 0.1], [tl, 0.1]]);
  const hymy = kaari([[V.tA, 0], [V.f28.alku - 0.2, 0], [V.f28.alku + 0.4, 0.2], [N.m83, 0.4], [N.tCresc, 0.55], [N.f94, 0.78], [N.tB131 + 0.3, 0.5], [V.tA40, 0.15], [tl, 0]]);
  return (V._el = { lx, lk, hx, hy, hr, gx, hymy });
}

// kämmen suun edessä puhallusta varten (0..1): nousee ennen aksentti_B_131:ää, laskee puhalluksen jälkeen
// hiutale lepää kämmenellä: otepiste ei seuraa kämmenen 3D-kallistusta, siirto (viitepx) mitattu stillistä
const PUH_SIIRTO = 9;
const puhSuulle = (V, t) => ikkuna(V.N.tB131 - 1.6, V.N.tB131 - 0.7, V.N.tB131 + 0.5, V.N.tB131 + 1.3, t);
// hahmon asento (puhdas t:n funktio)
function asento(V, t) {
  const N = V.N, E = elava(V);
  const kv = smooth(V.tIn + 1.0, N.m81 + 0.3, t) * (1 - smooth(V.pk.loppu, V.pk.loppu + 2.0, t));   // kämmen ojentuu kohti ensimmäistä hiutaletta, pysyy ojossa pidetyn soinnun ajan
  const base = TOIMINNOT.kammen(kv);
  let a = base;
  const h = V.hengitys(t), sw = Math.sin(V.vaihe0.paikka(t) * 1.3);                       // hengitys (korkea) ja hidas painonsiirto (orkesterin äänekkyyden integraali)
  const alas0 = 1 - smooth(V.tIn - 0.9, V.tIn + 0.2, t);   // kävellessä katse maassa, pysähdyksessä nousee                                         // ennen valoa pää painuksissa
  const ylos = smooth(V.tIn - 0.5, V.tIn + 0.5, t) * (1 - smooth(V.tIn + 1.6, V.tIn + 2.6, t));         // kasvot aurinkoon, sitten ensimmäiseen hiutaleeseen
  const joutsen = smooth(V.tA40, V.tA40 + 0.7, t) * (1 - smooth(V.tA40 + 0.9, V.tA40 + 1.7, t));  // katse seuraa joutsenta
  const lookB = ikkuna(V.tIn + 0.2, V.tIn + 1.2, N.tPois + 0.2, N.tPois + 1.2, t);        // seuraa ohi lipuvaa hiutaletta ylös
  const lookA = ikkuna(N.t114 - 0.3, N.t114 + 0.5, V.f28.alku, V.f28.alku + 0.4, t);       // seuraa laskeutuvaa hiutaletta
  const puhal = ikkuna(N.tB131 - 0.9, N.tB131 - 0.2, N.tB131 + 0.35, N.tB131 + 1.0, t);   // puhaltaa hiutaleen pois (pizzicato B_131)
  a.paa = base.paa + 10 * alas0 - 14 * ylos - 16 * lookB - 6 * lookA + 7 * puhal - 12 * joutsen + 2.5 * sw;
  a.kaula = base.kaula - 4 * ylos - 5 * lookB - 4 * joutsen + 1.5 * sw;
  a.olat = (a.olat || 0) + 0.06 * (h - 0.5);
  a.s1 += 1.5 * sw; a.s2 += 2 * (h - 0.5) + 2.5 * puhal;
  const wp = 1 - smooth(V.tIn - 0.6, V.tIn, t);   // alkukävely loppuu pysähdykseen
  if (wp > 0.001) { const keepA = { paa: a.paa, kaula: a.kaula }; a = sekoitaAsento(a, kavely(V.vPre(t)), wp); a.paa = keepA.paa; a.kaula = keepA.kaula; }
  a.lx = (a.lx || 0) + E.lx(t); a.lk = (a.lk || 0) + E.lk(t);
  if (kv > 0.01 && a.ikE) {   // kämmen elää: nousee hiutaletta kohti, tulee naamalle, kallistuu
    a.ikE = [a.ikE[0] + E.hx(t) * kv, a.ikE[1] + E.hy(t) * kv, a.ikE[2] + E.hr(t) * kv, a.ikE[3]];
  }
  // toinen käsi nousee suojaamaan hiutaletta tuulelta ja laskee, kun hän puhaltaa
  const kasi2 = ikkuna(V.f28.alku + 0.2, N.m83, N.tB131 + 0.4, N.tB131 + 1.4, t) * (1 - smooth(0.05, 0.5, puhSuulle(V, t)));   // laskee pois ennen puhallusta (ei kahta kämmentä päällekkäin)
  if (kasi2 > 0.001 && a.ikE) {   // kaukokäsi nousee kupiksi hiutalekämmenen alle ja taakse (kädet lähekkäin rinnan korkeudella); ei puolivälin asentoa: paino nousee 0 -> 1 ja kämmen avautuu
    const kt = TOIMINNOT.kammenet(kasi2, { pohja: a });   // rigin toiminto: kämmen ylös, ranne ja kyynärvarsi näkyvät; vain kaukokäden kentät, lähikäsi pysyy
    // vT mukaan: kaari() sekoittaa kaukokäden NIVELKULMAT (vT), ik-paino on 0 kunnes kasi2 = 1; ilman vT:tä käsi roikkui kunnes ik napsahti päälle yhdessä ruudussa (399.7 s, "haamukäsi")
    for (const k of ['vT', 'ikT', 'kT', 'kmT', 'kPeiliT', 'kKiertoT', 'zT', 'lyhT', 'lyhKT']) if (kt[k] !== undefined) a[k] = kt[k];
  }
  // polvistuu ja koskettaa jäätä; säpsähtää ja nousee rytmin vaihdossa
  const kc = smooth(V.tA40 + 0.9, V.tA40 + 2.3, t) * (1 - smooth(V.tV + 0.05, V.tV + 1.0, t));
  if (kc > 0.001) {
    const keepIk = { ikE: a.ikE, ikT: a.ikT };
    a = sekoitaAsento(a, ASENNOT.polvi, kc);
    if (kc < 0.5) Object.assign(a, keepIk);
  }
  // kävely: sama suunta kuin katse, askeleet iskuihin; kädet heiluvat selvästi vastakkain
  const w = smooth(V.b1 + 1.0, V.b3 + 0.5, t);
  if (w > 0.001) {
    a = sekoitaAsento(a, kavely(V.vk(t)), w);
    const v = 1 + 0.6 * w;
    // kyynärpää koukistuu heilahduksen mukana (n. 0,45 x olkakulma), kädet eivät ole suorat
    a.vE = [a.vE[0] * v, a.vE[1] + 0.45 * Math.abs(a.vE[0] * v) * w, a.vE[2]]; a.vT = [a.vT[0] * v, a.vT[1] + 0.45 * Math.abs(a.vT[0] * v) * w, a.vT[2]];
  }
  // kortti (ruutu 7): rigin TOIMINNOT.korttiTaskuun, pohjana valmis asento (kävely mukana). Otto povitaskusta 1 -> 0: b1 .. b2 (1,26 s), vilkaisu b2 .. b3 (1,24 s),
  // pano 0 -> 1: b3 .. matala_askel_021 (1,61 s). Kortti on kädessä vain, kun käsi on irti taskusta; ei lähikuvaa (3.2a).
  const kvK = 1 - smooth(V.b1, V.b2, t) + smooth(V.b3, V.tMatala, t), kk = clamp(1 - kvK, 0, 1);
  if (kvK < 0.9999) {
    const kp = TOIMINNOT.kortti(1), pa = { ...a, kaula: lerp(a.kaula, kp.kaula, kk), paa: lerp(a.paa, kp.paa, kk) };
    const keep = {};
    for (const k of ['lx', 'ly', 'lk', 'jE', 'jT', 'zT']) keep[k] = a[k];
    a = { ...TOIMINNOT.korttiTaskuun(pa, kvK), ...keep };
    a.korttiKuva = KORTTI_KUVA_7;
  }
  // kämmen nousee suun eteen ennen puhallusta (rigin kadetSuulle, puhallus), asennon lopussa jotta mikään ei kumarra päätä eleen päälle
  const sv = puhSuulle(V, t);
  if (sv > 0.001) {
    const keepT = { ikT: a.ikT, kT: a.kT, zT: a.zT };
    a = TOIMINNOT.kadetSuulle(sv, { puhallus: true, pohja: a });
    if (keepT.ikT && sv < 0.5) Object.assign(a, keepT);
  }
  // ilme: hymy syntyy vaiheittain (kämmen, hiutale, pizzicatot, paisutus), puhallus, ihmetys halkeamasta
  const hymy = E.hymy(t) * (1 - smooth(V.tA40, V.tA40 + 1.2, t));
  const katseY = lerp(0.05, 0.6, kv) - 0.45 * ylos - 0.5 * lookB - 0.3 * lookA - 0.45 * joutsen + 0.5 * kc;
  let il = { ...ILMEET.lepo, kulmaSisa: -0.05 + 0.2 * lookB, kulmaUlko: 0.05 + 0.2 * lookB, kulmaKurtistus: 0, luomiAukko: lerp(0.42, 0.34, kv) - 0.08 * ylos + 0.35 * lookB, alaluomiJannitys: 0.2, katseX: E.gx(t),
    katseY, suuKaari: 0.05 + 0.24 * hymy, suuAukko: 0.04, poskiJannitys: 0.1 + 0.28 * hymy };
  il = sekoitaIlme(il, { ...il, suuKaari: 0, suuAukko: 0.26, suuLeveys: -0.7, poskiJannitys: 0.05 }, 0.9 * puhal);   // huulet pyöreinä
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
  return piirraKeho(MITTA, { x: V.hx(t), y: VR - V.maa(V.hx(t)), korkeus: HK, suunta: -1, asento: asento(V, t) });
}

// VARJO SEURAA MAAN MUOTOA (Niko 7.12.): hahmon heittovarjo piirretään puskuriin (kirjaston heittoVarjo: sama valo ja suunta kuin muilla varjoilla)
// ja siirretään sarakkeittain pystysuunnassa maan korkeuden mukaan: rinteessä varjo taittuu rinteen mukana, tasaisella se on tasainen.
// o: {x, y (jalat), as, tuuli.., alfa, pit, maa: (x) => korkeus (px, + ylös) viitetasolla, jalka: jalkojen maan korkeus}
let VARJOPUSKURI = null;
function maanVarjo(c, K, o) {
  const m = c.getTransform(), W = c.canvas.width, H = c.canvas.height;
  if (!VARJOPUSKURI || VARJOPUSKURI.width !== W || VARJOPUSKURI.height !== H) VARJOPUSKURI = new OffscreenCanvas(W, H);
  const b = VARJOPUSKURI.getContext('2d');
  b.setTransform(1, 0, 0, 1, 0, 0); b.globalCompositeOperation = 'source-over'; b.globalAlpha = 1; b.clearRect(0, 0, W, H);
  b.setTransform(m);
  K.heittoVarjo(b, { x: o.x, y: o.y, alfa: 1, voima: o.alfa, pituus: o.pit, kehys: [o.x - 1.3 * HK, o.y - 1.3 * HK, o.x + 1.3 * HK, o.y + 6] },
    (s) => piirraKeho(s, { x: o.x, y: o.y, korkeus: HK, suunta: -1, asento: o.as, tuuli: o.tuuli, tuuliHelma: o.tuuliHelma, tuuliTukka: o.tuuliTukka, maa: false, siluetti: '#000' }));
  const sx = Math.abs(K.valo.heitto[0] * o.pit), xa = o.x - 1.2 * HK, xb = o.x + 1.2 * HK + sx * 1.3 * HK, ST = 3;
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'multiply';
  const dA = m.a * xa + m.e, dB = m.a * xb + m.e, d0 = Math.max(0, Math.floor(Math.min(dA, dB))), d1 = Math.min(W, Math.ceil(Math.max(dA, dB)));   // m.a voi olla negatiivinen (peilattu maailma): järjestä rajat
  for (let xd = d0; xd < d1; xd += ST) {
    const xw = (xd + ST / 2 - m.e) / m.a, dh = o.maa(xw) - o.jalka;
    c.drawImage(VARJOPUSKURI, xd, 0, Math.min(ST, W - xd), H, xd, -dh * m.d, Math.min(ST, W - xd), H);
  }
  c.restore();
}

function kamera(t, S, V) {
  const k = luut(V, t), hx = V.hx(t), suu = k.suuKuva || [hx, VR - HK * 0.85], kam = k.otteet ? k.otteet.E : suu;
  const lz = (a, b, e) => Math.exp(lerp(Math.log(a), Math.log(b), e));
  const mix = (a, b, e) => ({ x: lerp(a.x, b.x, e), y: lerp(a.y, b.y, e), zoom: lz(a.zoom, b.zoom, e) });
  const mid = [(suu[0] + kam[0]) / 2, (suu[1] + kam[1]) / 2];
  const st0 = { x: 960, y: 540, zoom: 1 };
  const st1 = { x: 960 + HX - 60, y: VR - HK * 0.55, zoom: ZOOM.keski * (1 + 0.12 * V.osuus(V.N.m81, V.tT20, t)) };   // ajo ei pysähdy: hidas hiipivä lähestyminen melodia_huippu_081 → tasanne_020
  const st2 = { x: mid[0] - 20, y: mid[1] - 10, zoom: ZOOM.lahi * (1 + 0.05 * V.osuus(V.f28.alku, V.tA40, t)) };
  const st3 = { x: hx - 30, y: VR - HK * 0.5, zoom: ZOOM.puoli };
  const st5 = { x: hx - 120, y: VR - HK * 0.55, zoom: ZOOM.kavely };
  let c = mix(st0, st1, smooth(V.tA + 0.3, V.N.m81, t));   // yksi hidas ajo leveästä puolikuvaan: alkaa heti ensimmäisestä iskusta
  c = mix(c, st2, smooth(0, 1, V.osuus(V.tT20, V.f28.alku, t)));
  c = mix(c, st3, smooth(0, 1, V.osuus(V.tA40 + 0.6, V.tV, t)));
  c = mix(c, st5, smooth(V.b2, V.b2 + 1.4, t));
  return { x: c.x, y: c.y, zoom: c.zoom, kehys: 0 };
}

const kamAt = (V, S, tt) => { const m = V.kamC || (V.kamC = new Map()); let r = m.get(tt); if (!r) { r = kamera(tt, S, V); m.set(tt, r); } return r; };   // kamera hetkellä tt (välimuisti)

// pizzicato-renkaan paikka (vuorotteleva A/B): kuvan paikka siemenestä näppäyshetken kameralla, muunnettu maailman X,D:ksi; hylätään jään, kaislojen ja kuvan ulkopuolinen paikka
// A: lähellä rantaa (D 1,75..), kuvan toisella laidalla (ruudun x 30..42 % ennen peilausta, koodin vasen = ruudulla oikea); B: kaukana (D 3,3..4,2), vastakkaisella laidalla (82..94 %). Välimuistissa indeksin mukaan (puhdas funktio q:sta ja kamerasta)
function pizzPaikka(V, S, q, jaaD, kaukoD) {
  const m = V.ppC || (V.ppC = new Map()); if (m.has(q.i)) return m.get(q.i);
  const A = q.luokka === 'A', kam = kamera(q.t, S, V), sB = 1 - 1 / kam.zoom;
  let res = null;
  for (let j = 0; j < 12 && !res; j++) {
    const fx = A ? 0.30 + 0.12 * hash(q.i * 3.7 + j * 1.9 + 0.3) : 0.82 + 0.12 * hash(q.i * 5.1 + j * 2.3 + 0.7);
    const D = A ? 1.75 + 0.3 * hash(q.i * 7.3 + j * 1.1 + 0.5) + 0.06 * j : 3.0 + 0.8 * hash(q.i * 4.3 + j * 1.7 + 0.9);
    const d = Math.max(D - sB, 1e-3), X = (fx * 1920 - 960) * d + (kam.x - 960);
    const sy = 540 + ((HOR - 540) * D + (VR - HOR) - (kam.y - 540)) / d;
    if (sy > 1000 || sy < 60) continue;
    const te = q.t + 1.3;
    if (A) { if (D < jaaD(X, te) + 0.12) continue; if (D < 2.4 && ((X > 320 && X < 1100) || (X > -1200 && X < -460))) continue; }
    else if (D > kaukoD(X, te) - 0.25) continue;
    res = { X, D };
  }
  m.set(q.i, res); return res;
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

// huurteinen kuusi rannalla (etualan kehys, Nikon kortti 11/7): tummat kerrokset, huurre sinistä ja vaaleaa roosaa, valkoinen vain auringon (vasemmalta) osumakohdassa; mono = yksivärinen siluetti varjolle
function huurKuusi(c, o) {
  const { x, y, h, siemen, l, mono } = o, n = 11, w0 = h * 0.17;
  const dark = mono || mixV('#3E484E', '#4E5E66', l), frostL = mono || mixV('#B9AEC4', '#FFF6F4', l), frostR = mono || mixV('#8D9FC2', '#C4B6CC', l);
  c.fillStyle = mono || '#4A3F3C'; c.fillRect(x - h * 0.016, y - h * 0.16, h * 0.032, h * 0.17);
  for (let i = 0; i < n; i++) {
    const u0 = i / n, yb = y - h * (0.1 + 0.88 * u0), yt = y - h * (0.1 + 0.88 * (i + 1.7) / n), wi = w0 * (1 - 0.86 * u0) * (0.9 + 0.2 * hash(siemen + i * 1.7));
    const pts = [[x, yt]]; const m = 6;
    for (let k = 0; k <= m; k++) { const q = k / m, dr = (k % 2 ? 0.5 : 0) * h * 0.016 + h * 0.012 * hash(siemen * 3 + i * 5 + k); pts.push([x + wi * (1 - 2 * q), yb + dr - (1 - Math.abs(1 - 2 * q)) * h * 0.012]); }
    const poly = (pp, col) => { c.fillStyle = col; c.beginPath(); pp.forEach((q, k) => (k ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.closePath(); c.fill(); };
    poly(pts, dark);
    if (!mono) {
      // huurre: kerroksen alareuna ja alempi puoli; vasen (aurinko) puoli vaalea, oikea sinertävä (seuraava kerros peittää ylemmän osan)
      const ym = yt + (yb - yt) * 0.5;
      const left = pts.filter((q, k) => k > 0 && q[0] <= x + 0.01), right = pts.filter((q, k) => k > 0 && q[0] >= x - 0.01);
      poly([[x, ym], [x - wi * 0.5, ym + (yb - yt) * 0.08], ...left.slice().reverse().map((q) => [q[0], q[1] + 0.5]), [x, yb - (yb - yt) * 0.3]], frostL);
      poly([[x, ym], [x + wi * 0.5, ym + (yb - yt) * 0.08], ...right.map((q) => [q[0], q[1] + 0.5]), [x, yb - (yb - yt) * 0.3]], frostR);
      c.strokeStyle = frostL; c.lineWidth = Math.max(1, h * 0.003); c.beginPath(); left.slice().reverse().forEach((q, k) => (k ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.stroke();
    }
  }
}

function piirra(K, t, S, V) {
  const lv = V.lumiV.paikka(t), vaihe = V.vaihe.paikka(t);
  const yS = (D) => K.horisontti + (K.vesiraja - K.horisontti) / D;
  // valo: auki (A_039) ja pilven myötä kylmenevä; lit 0..1 per syvyys
  const u = t - V.tLaut, reuna = u < 0 ? 1e9 : u >= VALO ? 0.2 : 60 * Math.pow(1 - u / VALO, 3) + 0.2 * (1 - u / VALO) + 0.2;
  const pP = V.pilviP(t), tummaReuna = 400 * Math.pow(0.2 / 400, pP);
  const lit = (D) => sm(D, reuna, 0.08) * (1 - sm(D, tummaReuna, 0.9));
  const pilviXL = lerp(2300, 60, pP), pilviL = 1300;
  const aurinkoNakyy = smooth(380, 640, pilviXL);                       // pilven vasen reuna ohittaa auringon
  const jaa = V.jaa(t);
  const sunVis = clamp(aurinkoNakyy * lit(80), 0, 1);                    // auringon näkyvyys: ohjaa varjon pituutta ja voimakkuutta
  const hxN = V.hx(t), gyN = V.maa(hxN);
  const rim = smooth(V.tT21, V.tT21 + 2.5, t);   // ohut reunajää tasanne_021:stä
  const jaaD = (X, tt) => 1.08 + (0.42 + 0.3 * smooth(V.tT21, V.tT21 + 2.5, tt) + 1.1 * V.jaa(tt)) * (0.55 + 0.45 * hash(Math.floor((X + 9000) / 110) * 1.7 + 3));   // jään reunan syvyys (X-kohdassa)
  const kaukoD = (X, tt) => 6 - (0.8 * smooth(V.tT21, V.tT21 + 2.5, tt) + 2.0 * V.jaa(tt)) * (0.55 + 0.45 * hash(Math.floor((X + 9000) / 110) * 2.3 + 9));   // kaukorannan jään reunan syvyys
  const vAlfa = sunVis * sunVis;                                        // esinevarjojen voimakkuus = hahmon varjon voimakkuus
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
    // vesi: pehmeä liuku horisontin hehkusta sinertävään rantaveteen (ei vaakakaistoja): selvästi lampi
    {
      const rajat = [[60, 0], [8, 1], [4.5, 2], [2.6, 3], [1.6, 4], [1.2, 5]], y0 = K.p3(0, 0, 1e4)[1], yB = 1400, g = c.createLinearGradient(0, y0, 0, yB);
      rajat.forEach(([D, i], j) => { const y = D > 50 ? y0 : K.nakyy(D) ? K.p3(0, 0, D)[1] : yB; g.addColorStop(clamp((y - y0) / (yB - y0), j ? 0.001 * j : 0, 1), mixV(P.harmaa.vesi[i], P.vesi[i], lit(D))); });
      c.fillStyle = g; c.fillRect(-4000, y0, 12000, yB - y0 + 200);
    }
    // väreet: lyhyitä vaaleita ja tummia viivoja, tiheys ja pituus perspektiivissä; liikkuvat hitaasti (orkesterin äänekkyyden integraali)
    for (let i = 0; i < 30; i++) {
      const D = 1.25 * Math.pow(45 / 1.25, i / 29); if (!K.nakyy(D)) continue;
      const [, y, k] = K.p3(0, 0, D); if (y > 1090) continue;
      const th = Math.max(1, 1.5 * k), li = lit(D);
      for (let j = 0; j < 16; j++) {
        const hs = hash(i * 7.3 + j * 1.9), x = 960 + (hash(i * 3.1 + j * 5.7) - 0.5) * 2600 + Math.sin(vaihe * 0.5 + i + j) * 14 * Math.min(k, 3), l = (26 + 90 * hs) * Math.min(k, 2.6);
        c.fillStyle = li > 0.5 ? 'rgba(255,250,236,0.26)' : 'rgba(225,232,238,0.2)'; c.fillRect(x - l / 2, y, l, th);
        c.fillStyle = 'rgba(52,70,88,0.16)'; c.fillRect(x - l * 0.35, y + th * 1.6, l * 0.7, th * 0.8);
      }
    }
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
    // jää kasvaa rannoilta (tasanne_021 .. loppu): ensin ohut reunajää, sitten matalien jousten mukana
    {   // riite (ohut reunajää) on rannassa alusta asti, avovesi sen vieressä (kortti 11); jäätyminen kasvattaa sitä tasanne_021:stä
      const li = lit(2), vari = mixV('#B0BCD6', '#E6E4F0', li), kant = mixV('#9DB0CC', '#FFFAF6', li), dx = 110;
      const X0 = -9000, X1 = 12000;
      const lahi = (X) => jaaD(X, t);
      const kauko = (X) => 6 - (0.8 * rim + 2.0 * jaa) * (0.55 + 0.45 * hash(Math.floor((X - X0) / dx) * 2.3 + 9));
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
      // lumihiutaleet jäävät jään päälle valkoisina: ilmestyvät, kun jääreuna ohittaa ne (tasanne_021 .. loppu)
      for (let i = 0; i < 170; i++) {
        const X = -1700 + 3600 * hash(i * 2.9 + 0.3), D = 1.12 + 2.1 * Math.pow(hash(i * 5.3 + 1.1), 1.3), e = jaaD(X, t) - D;
        if (e <= 0 || !K.nakyy(D)) continue;
        const [x, y, k] = K.p3(X, 0, D), rr = (1.6 + 2.6 * hash(i * 1.7)) * Math.min(k, 3);
        c.globalAlpha = 0.95 * smooth(0, 0.1, e); c.fillStyle = '#FFFFFF'; c.beginPath(); c.ellipse(x, y, rr, rr * 0.42, 0, 0, 6.2832); c.fill();
      }
      c.globalAlpha = 1;
      // halkeama RIITTEESSÄ hänen sormensa kohdalla (rytmi_vaihto, V.tV): lähtee kosketuskohdasta reunajään sisällä, kasvaa 0,5 s:ssa (lumessa ei halkeamia)
      const gR = smooth(0, 1, clamp((t - V.tV) / 0.5, 0, 1));
      if (gR > 0) {
        const kB = kamAt(V, S, V.tV), sB = 1 - 1 / kB.zoom, Xt = ((kp[0] - kB.x) / (1 - sB)) * (1.2 - sB) + (kB.x - 960);
        c.strokeStyle = 'rgba(58,74,104,0.9)'; c.lineWidth = Math.max(1.4, 2.2 * K.p3(0, 0, 1.3)[2]); c.lineJoin = 'miter'; c.lineCap = 'butt';
        for (let i = 0; i < 6; i++) {
          const an = (i - 2.5) * 0.5 + (hash(i * 4.1 + 2) - 0.5) * 0.3, L = (0.5 + 0.5 * hash(i * 2.7 + 1)) * gR;
          const pts2 = [[0, 0], [0.5, hash(i + 7) - 0.5], [1, 0]].map(([u, j]) => { const XX = Xt + Math.sin(an) * 230 * L * u + j * 40 * L, DD = Math.min(1.2 + Math.cos(an) * 0.3 * L * u + j * 0.03 * L, jaaD(XX, t) - 0.04); return K.p3(XX, 0, Math.max(DD, 1.16)); });
          c.beginPath(); pts2.forEach((q, k2) => (k2 ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.stroke();
        }
      }
      // halkeama kaukorannan jäällä (matala_askel_021): yksi viiva kasvaa 0.3 s:ssa
      const cu = clamp((t - V.tMatala) / 0.3, 0, 1);
      if (cu > 0) {
        const Xc = -100, pp = [[Xc, 6], [Xc + 70, 5.4], [Xc - 40, 4.9], [Xc + 50, 4.4]], m = 1 + cu * 3;
        c.strokeStyle = 'rgba(70,88,110,0.8)'; c.lineWidth = Math.max(1, 1.8 * K.p3(0, 0, 5)[2]); c.beginPath();
        for (let i = 0; i < pp.length; i++) { if (clamp(m - i, 0, 1) <= 0) break; const q = K.p3(pp[i][0], 0, pp[i][1]); i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]); }
        c.stroke();
      }
    }
    // pizzicato-hiutaleet osuvat veteen: avoveteen osuva hiutale SULAA pintaan (pieni heikko rengas + valon välähdys); jään päälle se jää valkoisena
    const osuma = (X, D, tt, koko, sulka) => {
      const a = t - tt; if (a < 0 || !K.nakyy(D)) return;
      const [x, y, k] = K.p3(X, 0, D);
      if (!sulka && D < jaaD(X, tt) - 0.02) {   // jäällä: valkoinen hiutale jää makaamaan
        c.save(); c.translate(x, y); c.scale(1, 0.36); lumihiutale(c, 0, 0, 6.5 * k, 0.7 + D, 0.95 * smooth(0, 0.15, a)); c.restore(); return;
      }
      if (a > 1.5) return;
      const m = smooth(0, 0.5, a);
      if (!sulka && m < 1) { c.save(); c.translate(x, y); c.scale(1, 0.34); lumihiutale(c, 0, 0, 7 * k * (1 - m), 0.7 + D, 1 - m); c.restore(); }
      const v = a / 1.5, r = (2.5 + 7 * v) * k * koko;
      c.strokeStyle = 'rgba(255,252,240,' + (0.3 * (1 - v)).toFixed(3) + ')'; c.lineWidth = Math.max(0.8, 1.1 * k); c.beginPath(); c.ellipse(x, y, r, r * 0.3, 0, 0, 2 * Math.PI); c.stroke();
      const gl = 1 - smooth(0, 0.35, a);
      if (gl > 0.01) { c.fillStyle = 'rgba(255,255,255,' + (0.9 * gl).toFixed(3) + ')'; c.beginPath(); c.ellipse(x, y, 2.4 * k, 1.0 * k, 0, 0, 6.2832); c.fill(); }
    };
    osuma(-80, 1.5, V.f28.alku, 1.1, true);   // sulka (kelluu)
  });
  K.maailma(5, (c) => {   // renkaat vastarannan heijastuksen ja usvan päällä (näkyvät kaukanakin)
    // VUOROTTELEVAT PIZZICATOT (S.ev.pizz_vuoro): A (iskulla) = hiutale osuu veteen lähellä rantaa, B (iskujen välissä) = rengas kaukana selällä, toisella puolella kuvaa.
    // Paikka lasketaan näppäyshetken kameralla (kuvan paikka siemenestä: A kuvan toisella, B toisella reunalla), jolloin rengas on kuvassa kaikissa kuvakooissa; maailmaan ankkuroituna.
    V.pv.forEach((q) => {
      const a = t - q.t; if (a < 0 || a > 1.25) return;
      const P0 = pizzPaikka(V, S, q, jaaD, kaukoD); if (!P0) return;
      const [x, y, k] = K.p3(P0.X, 0, P0.D); if (!K.nakyy(P0.D)) return;
      const v = clamp(a / 1.2, 0, 1), e = 1 - (1 - v) * (1 - v), vo = 0.6 + 0.4 * q.voima01, rm = q.luokka === 'A' ? 125 : 300;
      for (let j = 0; j < 2; j++) {
        if (a < 0.16 * j) continue;
        const aj = a - 0.16 * j, vj = clamp(aj / 1.1, 0, 1), ej = 1 - (1 - vj) * (1 - vj), r = (5 + rm * (j ? 0.62 : 1) * ej) * k;
        c.strokeStyle = 'rgba(255,250,238,' + (0.95 * vo * (1 - vj) * (j ? 0.7 : 1)).toFixed(3) + ')'; c.lineWidth = Math.max(q.luokka === 'A' ? 2.2 : 3, 3.4 * k * (1 - 0.4 * vj)); c.beginPath(); c.ellipse(x, y, r, r * 0.3, 0, 0, 6.2832); c.stroke();
      }
      const gl = 1 - smooth(0, 0.28, a);
      if (gl > 0.01) { c.fillStyle = 'rgba(255,255,255,' + (0.95 * gl).toFixed(3) + ')'; c.beginPath(); c.ellipse(x, y, Math.max(3, 9 * k), Math.max(1.4, 3.2 * k), 0, 0, 6.2832); c.fill(); }
    });
  });
  // kaislat rannan vedessä (heijastuksineen): lammen reuna luettavaksi
  K.maailma(1.3, (c) => {
    const l = lit(1.3);
    for (const [X0, X1, n, sd] of [[420, 1000, 22, 5], [-1100, -560, 18, 8]]) {
      const [xa, y, k] = K.p3(X0, 0, 1.3), xb = K.p3(X1, 0, 1.3)[0], h = 120 * k;
      c.save(); c.globalAlpha = 0.32; c.translate(0, 2 * y); c.scale(1, -1);
      K.kaislat(c, { x0: xa, x1: xb, y, h: h * 0.8, n, siemen: sd, taipuma: 0.08 * Math.sin(vaihe * 0.5 + sd), vari: mixV('#4A4A4C', P.kaisla, l) }); c.restore();
      K.kaislat(c, { x0: xa, x1: xb, y, h, n, siemen: sd, taipuma: 0.08 * Math.sin(vaihe * 0.5 + sd), vari: mixV('#58585A', '#4A4540', l) });
    }
  });
  // vastaranta: lumen peittämä havumetsä, sen päällä sumuvyö (ilmaperspektiivi)
  K.taso(7, (c) => K.vaara(c, { x0: -2500, x1: 5000, y: yS(7) + 2, h: 70, siemen: 4, vari: mixV(P.harmaa.harju, P.harju, lit(7)), valoVari: mixV(P.harmaa.harju, P.metsaLumi, lit(7)), valo: 3, alas: 2 }));
  K.taso(6, (c) => {
    // metsän heittovarjo jäälle (13b): sama aurinko kuin hahmolla; matala aurinko metsän takana -> varjo kohti katsojaa, vain jään puolelle
    heittoXlle(960);
    K.heittoVarjo(c, { x: 0, y: yS(6) + 2, voima: vAlfa, alfa: 0.3, kehys: [-2500, yS(6) - 80, 5000, yS(6) + 6], leike: (cc) => cc.rect(-9e3, yS(6) + 2, 3e4, 600) },
      (b) => K.metsanreuna(b, { x0: -2500, x1: 5000, y: yS(6) + 2, h: 64, siemen: 9, vari: '#000', valoVari: '#000', valo: 0, tiheys: 1.3 }));
    {   // heijastus: sama metsänreuna peilattuna veteen, vaimea; väreet katkovat sen vaakaviivoin
      const yb = yS(6) + 2;
      c.save(); c.beginPath(); c.rect(-9e3, yb, 3e4, 400); c.clip(); c.translate(0, 2 * yb); c.scale(1, -1); c.globalAlpha = 0.42;
      K.metsanreuna(c, { x0: -2500, x1: 5000, y: yb, h: 64, siemen: 9, vari: mixV('#5A6168', '#3A3F46', lit(6)), valoVari: mixV('#5A6168', '#3A3F46', lit(6)), valo: 0, tiheys: 1.3 });
      c.restore();
      const wc = mixV(P.harmaa.vesi[1], P.vesi[1], lit(6));
      for (let j = 0; j < 9; j++) for (let q = 0; q < 14; q++) { const yy = yb + 2 + j * (3 + j * 1.1) + Math.sin(vaihe * 0.4 + j) * 0.8, xx = -300 + 2500 * hash(j * 5.1 + q * 1.3 + 0.2), l = 60 + 220 * hash(j * 2.3 + q * 4.1); c.fillStyle = wc; c.globalAlpha = 0.5; c.fillRect(xx - l / 2 + Math.sin(vaihe * 0.5 + q) * 10, yy, l, 1.4 + 0.25 * j); }
      c.globalAlpha = 1;
    }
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
    const a = K.p3(0, 0, 1.14)[1]; c.fillStyle = mixV('#8A93AA', P.lumiV, l); c.fillRect(-4000, a, 12000, 3000);
    const b = K.p3(0, 0, 1.06)[1]; c.fillStyle = mixV(P.harmaa.lumi, P.lumi, l); c.fillRect(-4000, b, 12000, 3000);
    c.strokeStyle = P.ruoho; c.lineWidth = 1.3; c.beginPath();
    for (let i = 0; i < 90; i++) { const X = -1600 + 4000 * hash(i * 2.3), D = 1.03 + 0.12 * hash(i * 5.1); if (!K.nakyy(D)) continue; const [x, y, k] = K.p3(X, 0, D), h = (10 + 14 * hash(i)) * k; c.moveTo(x, y); c.lineTo(x + 2 * k, y - h); }
    c.stroke();
  });
  K.taso(1.6, (c) => lumi(c, 1.6, 110, 3.6, 5));
  // sulka leijuu alas (korkea_askel_042 .. fermaatti_028.alku)
  K.taso(1.5, (c) => {
    const t0 = V.tIn, t1 = V.f28.alku, e = clamp((t - t0) / (t1 - t0), 0, 1);
    if (t < t0 || t > t1 + 0.6) return;
    const yW = yS(1.5), x = 880 + 70 * Math.sin(vaihe * 1.7), y = lerp(-60, yW - 4, e), a = 0.5 * Math.sin(vaihe * 1.7 + 1.2);
    c.save(); c.translate(x, y); c.rotate(a); c.fillStyle = P.sulka; c.beginPath(); c.moveTo(0, -16); c.quadraticCurveTo(9, -4, 2, 14); c.lineTo(-1, 14); c.quadraticCurveTo(-7, -2, 0, -16); c.fill();
    c.strokeStyle = '#D8D4CA'; c.lineWidth = 0.8; c.beginPath(); c.moveTo(0, -14); c.lineTo(0.5, 16); c.stroke(); c.restore();
  });

  // rannan penger: lumikinos nousee oikealle (maa = V.maa); hän kävelee sen rinnettä alas jäälle päin. Varjo seuraa tätä muotoa (maanVarjo).
  K.taso(1.04, (c) => {
    const l = lit(1.04), x0 = 760, x1 = 1750, pts = [];
    for (let x = x0; x <= x1; x += 10) pts.push([x, VR - V.maa(x) + 2 * Math.sin(x * 0.045)]);
    c.fillStyle = mixV(P.harmaa.lumi, P.lumi, lit(1.06)); c.beginPath(); c.moveTo(x0, VR + 400); pts.forEach((q) => c.lineTo(q[0], q[1])); c.lineTo(x1, VR + 400); c.closePath(); c.fill();
    c.strokeStyle = mixV('#9DAAC2', '#FFFAF6', l); c.lineWidth = 2.2;   // auringon osuma: harjanteen vasen reuna vaalenee valkoiseksi
    c.lineJoin = 'round'; c.lineCap = 'round';
    for (let i = 1; i < pts.length; i++) { const hh = V.maa((pts[i][0] + pts[i - 1][0]) / 2); if (hh < 0.6) continue; c.globalAlpha = Math.min(1, hh / 6); c.beginPath(); c.moveTo(pts[i - 1][0], pts[i - 1][1] - 0.5); c.lineTo(pts[i][0], pts[i][1] - 0.5); c.stroke(); }
    c.globalAlpha = 1;
    c.strokeStyle = P.ruoho; c.lineWidth = 1.3; c.beginPath();
    for (let i = 0; i < 26; i++) { const x = x0 + 40 + (x1 - x0 - 80) * hash(i * 3.7 + 0.5), y = VR - V.maa(x) + 6 + 10 * hash(i * 1.3); c.moveTo(x, y); c.lineTo(x + 2, y - 9 - 8 * hash(i * 2.9)); }
    c.stroke();
  });
  // (rannan lumessa ei jäätä eikä halkeamia: kosketuskohta ja halkeama ovat riitteessä, ks. jään lohko)
  const kosk = luut(V, V.tV - 0.05).otteet, kp = kosk ? kosk.T : [hxN - 52, VR - gyN];

  // etualan kehys: huurteinen kuusi rannalla (koodin oikea laita = ruudun vasen), hahmon takana; heittää varjon samasta auringosta
  K.taso(1.01, (c) => {
    const x = 1700, y = VR - V.maa(x) + 8, h = 600, l = lit(1.01);
    heittoXlle(x);
    K.heittoVarjo(c, { x, y, voima: vAlfa, alfa: 0.4, kehys: [x - h * 0.3, y - h * 1.1, x + h * 1.7, y + 20] }, (b) => huurKuusi(b, { x, y, h, siemen: 61, l, mono: '#000' }));
    huurKuusi(c, { x, y, h, siemen: 61, l });
  });
  // Kullervo rannalla
  K.taso(1, (c) => {
    const l = lit(1), hx = hxN;
    K.valo.reuna = lerp(0.35, 1.0, l * smooth(V.f27.alku + 0.5, V.f27.alku + 2.0, t));
    K.valo.savy = lerp(0.05, 0.2, l);
    K.valo.vari = mixV('#C9CDD0', '#FFE9C2', l);
    // varjo auringosta: suunta hahmon paikasta; pituus ja voimakkuus auringon näkyvyydestä
    const dxs = hx - AURINKO[0], nn = Math.hypot(dxs, ZS);
    K.valo.heitto = [VARJO_PIT * dxs / nn, VARJO_PIT * 0.32 * ZS / nn];
    // YKSI varjo, joka lähtee jalkapohjista poispäin valonlähteestä AURINKO (matala aamuaurinko vasemmalla): pituus ja voimakkuus seuraavat auringon näkyvyyttä
    // (pilven alla varjo häviää), ja se seuraa maan muotoa: penkereen rinteessä se taittuu, jäällä/tasaisella se on tasainen (ei kontaktikiekkoa)
    const hArgs = { x: hx, y: VR - gyN, korkeus: HK, suunta: -1, asento: asento(V, t), tuuli: 0.08, tuuliHelma: 0.05, tuuliTukka: 0.1, varjoAlfa: 0, kontakti: 0 };
    if (sunVis > 0.05) maanVarjo(c, K, { x: hx, y: VR - gyN, as: hArgs.asento, tuuli: 0.08, tuuliHelma: 0.05, tuuliTukka: 0.1, alfa: 0.45 * sunVis * sunVis, pit: lerp(0.1, 1, sunVis * sunVis), maa: V.maa, jalka: gyN });
    K.hahmo(c, hArgs);
    const k = luut(V, t);
    // 1. hiutale lipuu kämmenen ohi (vähän sen ulottumattomiin) ja jatkaa alas: hän seuraa sitä katseella (melodia_huippu_081 .. korkea_pois_011)
    const N = V.N;
    if (k.otteet && t > V.tIn - 0.4 && t < N.tPois + 1.4) {
      const E0 = V.palmE0 || (V.palmE0 = luut(V, N.m81).otteet.E);
      const fx = E0[0] - 70 - 10 * (t - N.m81) + 18 * Math.sin(vaihe * 1.3 + 1), fy = E0[1] - 150 + 55 * (t - (N.tPois - 2.8)) / 1;
      const fa = smooth(V.tIn - 0.4, V.tIn + 0.2, t) * (1 - smooth(N.tPois + 0.2, N.tPois + 1.4, t));
      if (fa > 0.01) lumihiutale(c, fx, fy, 3.8, 0.5 + 0.5 * (t - V.tIn), fa);
    }
    // 2. hiutale laskeutuu kämmenelle ehjänä (fermaatti_028) ja pysyy siellä, kunnes hän puhaltaa sen pois (aksentti_B_131)
    if (k.otteet && t > V.f28.alku - 1.8 && t < N.tB131 + 1.7) {
      const d = clamp((t - (V.f28.alku - 1.8)) / 1.8, 0, 1), a = t - N.tB131;
      let x, y, r = 3.6, rot = 0.3 + 0.4 * (1 - d);
      if (a <= 0) { const [px, py] = k.otteet.E; x = px - 2 + 30 * (1 - d) * Math.sin(vaihe * 2); y = py - 6 + PUH_SIIRTO * puhSuulle(V, t) - 110 * (1 - d); }
      else {   // hengitys vie sen: kiihtyy ilmaan vasemmalle, nousee ja vajoaa, sulaa lopuksi
        const p0 = V.pB131 || (V.pB131 = luut(V, N.tB131).otteet.E);
        x = p0[0] - 2 - 85 * a - 50 * a * a; y = p0[1] - 6 + PUH_SIIRTO - 52 * a + 34 * a * a; rot += 2.2 * a; r = 3.6 * (1 - smooth(0.9, 1.7, a));
      }
      if (r > 0.1) lumihiutale(c, x, y, r, rot, 1);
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

}

const kortti = teeKortti({
  id: 'k13', peili: true, otsikko: 'Ensilumi', paletti: P,
  valo: { kohti: [-0.9, -0.3], vari: '#FFE9C2', varjo: '#6F7C90', heitto: [0.7, 0.08], reuna: 0.5, savy: 0.18 },
  horisontti: HOR, vesiraja: VR,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
