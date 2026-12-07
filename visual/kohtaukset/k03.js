// k03 "Punkaharju · harjutie" – versio 3 (käsikirjoitus K03, tuottajan brief). Kirjasto: visual/kortti.js. Malli: k02.js.
// Miljöö, värit ja hahmon perusanimaatio ennallaan. Muuttunut on se, mitä hän TEKEE: vilkaisu korttiin (ruutu 2, alle 1,5 s) ->
// taluttaa pyörää rantatieltä (yksi askel per isku) -> nousee pyörälle -> polkee (yksi poljinkierros per isku) -> nousee seisomaan
// polkimille, kun rytmi muuttuu raskaaksi (tie nousee) -> istuu -> päästää kädet irti ja huutaa, kaiku vastaa -> jarruttaa fermaatissa
// (takapyörän ura soraan) -> astuu pois pyörältä, varjostaa silmiä -> taluttaa pyörää eteenpäin. Ei reunuksia.
// Käyttö: visual/index.html?kohtaus=k03
// VALO (13b): matala aurinko järven yllä, kaukotasolla D=30 paikassa [1250,420]; valo.kohti ja valo.heitto lasketaan joka kuvassa auringon ruutupaikasta hahmoon (piirra alku).
//
// ANKKURITAULUKKO (CLAUDE.md 1). Viisi musiikkikerrosta (käsikirjoitus 3.4) omilla riveillään; ankkuriton liike on poistettu.
//   KERROS 1 PULSSI JA RYTMI                     | cue / kanava                                   | aikavakio
//   askel taluttaessa: yksi per isku              | S.ev.iskut (fas(t) = isku-lukumäärä, C1-Hermite)| askellus nousee 0.9 s
//   poljinkierros: yksi per isku (ylhäällä iskussa)| S.ev.iskut; kierrokset = kuljettu matka/kehä   | tRamp ratkaistu: kokonaisia kierroksia A_003 -> tAlign
//   renkaan kehänopeus = kuljettu matka           | matka = integraali(nopeus), pyörän vaihe = matka/kehä (piirraPyora/keho) | –
//   raskas seisten polkeminen                     | rytmin_vaihdot (soitinryhmat_kullervo1.json): nelijako -> kaksijako .. takaisin | sisään 0.9 s, ulos 0.9 s
//   kiihdytys polkaisusta kruisaukseen             | aksentti_A_003 -> aksentti_B_014 (tRamp)       | smoothstep; kävelynopeus -> iskutahti
//   jarrutus, takapyörän ura                      | dim_aalto_006.alku -> fermaatti_002.loppu      | smoothstep; ura = takapyörän todellinen reitti
//   KERROS 2 MELODIA                              |
//   katse alas -> pää nousee -> eteenpäin          | paateema_alkuaihe_2 / paateema_hyppy_2 / paateema_jatko_1 (teema-osat; melodia_f0 ei ole S-kanava) | 0.9 s
//   kortti nousee / laskee (vilkaisu)              | fermaatti_001.alku..loppu (nousu) ; laskuun isku >= loppu+0.6 .. aksentti_B_008 | smoothstep
//   KERROS 3 BASSO JA URKUPISTE = MAA              |
//   tie nousee harjuksi                            | sama kuin seisten: rytmin_vaihdot, x = integraali; harju x(vaihto 1)..x(vaihto 2), laskee korkea_askel_005:een | geometria matkassa
//   pöly takarenkaasta, määrä = pehmeä(matala)     | S.ev.iskut (synty) + S.kanava('matala')        | ikä 1.4 s
//   sora ropisee ensimmäisestä polkaisusta         | aksentti_A_003                                 | sora 0.7 s
//   metsä aukeaa, molemmat järvet                  | aksentti_B_016 (metsän reuna ohittaa hänet)    | kamera 2.0 -> 1.85 zoom 2.5 s:ssa
//   KERROS 4 SOITIN -> KUKA LIIKKUU                |
//   jouset: rungot, runkojen varjot, järven viivat | matka (rungot ohi) + S.pehmea('jouset_arco') (varjojen tummuus, kohtalainen) + orkesteri_aanekkyys (viivat) | 0.3 / 1.0 s
//   pasuunat/tuuba -> paino                        | EI luotettavaa kanavaa (muut_vasket, kayratorvet, puupuhaltimet mitattu ~ 0 koko 30-72 s, kuunteluopas 6.5): käytetään rytmin_vaihdot 1 (raskas kaksijako) ja cuea aksentti_B_016 (matala isku) | –
//   puupuhaltimet/torvet -> hänen kätensä, huuto    | korkea_askel_005 (kädet irti) -> tasanne_005 (huuto), ei luotettavaa soitinkanavaa | irti 1.0 s, huuto 0.25+1.0 s
//   KERROS 5 PIDETYT JA SISÄÄNTULOT                |
//   kaiku vastaa: renkaat vastarannan vedessä      | tremolo_ehdokas_001.alku..loppu, tahdin_alut   | rengas 2.6 s
//   käsi otsalle, katsoo kauas                     | tremolo_ehdokas_001.loppu .. korkea_askel_006  | sisään 0.9 s, ulos 0.7 s
//   kamera: huuto puolikuvaan                      | korkea_askel_005 .. dim_aalto_006.alku         | +120 % zoom, 1.2 s
//   kamera nousee äärilaajaan (hahmo 27 %)         | fermaatti_002.alku -> +4.5 s                    | 1.2x zoom
//   nousee pyörälle / astuu pois (sisään 1.1 s)    | parina_ehdokas_003.alku -> aksentti_A_003 ; fermaatti_002.loppu +1.0 s | smoothstep
//   taluttaa eteenpäin äärilaajassa                | tasanne_006.alku                               | askellus nousee 0.9 s
//   männyt huojuvat, järvien viivat                | orkesteri_aanekkyys voimana (jouset)           | S.voima massa 2 kitka 1.5 jousi 1 / massa 1.5 kitka 1
//   tukka ja takki tuulessa                        | orkesteri_aanekkyys + ajonopeus                | S.pehmea 0.3 / 1.2
// Diskreettien tekojen väli: ks. loppuraportti (pisin väli mitattu ruudusta).
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT, TOIMINNOT, sekoitaAsento, kavely } from '../keho.js';
import { ILMEET } from '../hahmo.js';
import { korttiKuvaKehoon } from './kortti_esine.js';

const HOR = 470, YT = 700;                                   // horisontti ja tien pinta syvyydellä 1 (kuvan y)
const HAHMO = { X: -170, korkeus: 240 };                      // pyörän paikka mountin hetkellä (viitetaso) ja hahmon korkeus
const H32 = HAHMO.korkeus / 7.5;                              // yksi pään mitta px:inä
const STEP = 2.2 * H32;                                       // yksi askel (kavely()-sykli: jalka kulkee +1.2 -> -1.0 pään mittaa)
const PK = 2.6 * 2 * Math.PI * 1.42 * H32;                    // matka per poljinkierros = välitys x renkaan kehä (px)
const ZOOM = { alku: 1.15, puoli: 7.0, kavely: 3.4, ajo: 2.0, auki: 1.85, laaja: 1.2, huuto: 2.2 };
const VETO = 1.6, AUKI_KESTO = 2.5, NOUSU = 4.5, SORA = 0.7, KAV_SIIRTO = 2.4, ASKEL_NOUSU = 0.9;
const AJO_X = 760;                                            // hänen paikkansa ruudulla ajon aikana (tilaa edessä)
const HARJU = 150;                                            // harjun korkeus (viitetaso px)
const VALO_AZ = 450, VALO_PIT = 0.707, VALO_LYHENNYS = 0.36;  // auringon sivuetäisyys (px) joka vastaa 45 asteen azimuttia; varjon maapituus; pystylyhennys (heitto [-0.5, 0.18] kun azimutti 45)
const PUFF = 1.4, SKID = 16;                                 // pölyn ikä (s), takapään liuku (px) jarrutuksessa
const sekoitaVari = (a, b, k) => {   // kaksi hex-väriä -> rgb-merkkijono
  const p = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)), A = p(a), B = p(b);
  return `rgb(${A.map((v, i) => Math.round(v + (B[i] - v) * k)).join(',')})`;
};
const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
const ilmeMix = (a, b, k) => { const A0 = typeof a === 'string' ? ILMEET[a] : a, B0 = typeof b === 'string' ? ILMEET[b] : b, o = {}; for (const key of Object.keys(A0)) o[key] = lerp(A0[key], B0[key] ?? A0[key], k); return o; };

// pyörän tangon otekohdat (rigin koordinaatit, origo = keskiö); samat kuin pyoraily():ssä
const RIP = TOIMINNOT.pyoraily(0, { irti: 0 });
const GRIP_E = RIP.ikE.slice(), GRIP_T = RIP.ikT.slice();
let RYTMI = null;   // soitinryhmat_kullervo1.json (rytmin_vaihdot), ladataan alusta():ssa

const P = {   // paletti: kulta ja kerma, järvensininen, männyn tumma vihreä, kaarna-okra, hiekka, ruoho
  tausta: '#1E2A2E',
  taivas: ['#9EBFD0', '#EEE2BD', '#F6D48C'], aurinko: '#FFF6DA', kehat: ['#FBE4A6', '#F5CB78'],
  pilvi: '#F7E6BE', pilviV: '#C7BB9F',
  kauko: '#7E9BB0', kaukoV: '#CAD0C1', saari: '#3B5468', saariValo: '#E9C26E', manty: '#22312E', mantyValo: '#D69B52',
  jarvi: ['#EED394', '#94B3C4', '#5A83A0', '#3C6587'], viivaValo: 'rgba(255,240,205,0.6)', viivaTumma: 'rgba(25,45,65,0.3)',
  runko: '#4A3A2F', runkoValo: '#D49A55',
  tie: '#D8BC86', tieV: '#B09168', sora: '#8B7352', ruoho: '#6F8046', ruohoV: '#46552F', aluskasvi: '#283827',
  kansi: '#BE9466', kansiV: '#806650', kylki: '#2C3540', tolppa: '#232B33', rako: '#6E5A48',
  kaisla: '#22302C', poly: '#E6D2A6', ura: '#8A7048',
};

function valmistele(S) {
  const cu = (id) => { const c = S.cue(id); if (!c) throw new Error('k03: cue puuttuu: ' + id); return c; };
  const ta = (id) => { const c = cu(id); return c.t ?? c.alku; };
  const f1 = cu('fermaatti_001'), b8 = cu('aksentti_B_008'), a3 = cu('aksentti_A_003'), b16 = cu('aksentti_B_016');
  const k5 = cu('korkea_askel_005'), f2 = cu('fermaatti_002'), par = cu('parina_ehdokas_003'), b14 = cu('aksentti_B_014');
  const dim6 = cu('dim_aalto_006'), tas5 = cu('tasanne_005'), trem = cu('tremolo_ehdokas_001'), k6 = cu('korkea_askel_006'), tas6 = cu('tasanne_006');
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

  // --- rytmin vaihdot (mitattu): nelijako -> kaksijako = raskas seisten polkeminen; seuraava vaihto = istuutuu ---
  if (!RYTMI) throw new Error('k03: soitinryhmat_kullervo1.json ei ladattu (alusta)');
  const vaihdot = RYTMI.rytmin_vaihdot;
  const v1 = vaihdot.find((v) => v.aika > a3.t && /kaksijako/.test(v.mihin));
  const v2 = vaihdot.find((v) => v.aika > v1.aika);
  const tSeiso = v1.aika, tIstu = v2.aika;

  // --- nopeusprofiili: kävely (yksi askel per isku) -> kiihdytys (kävelynopeus -> yksi kierros per isku) -> jarrutus -> kävely ---
  const tW0 = b8.t, tM = par.alku, tA3 = a3.t, tB0 = dim6.alku, tB1 = f2.loppu, tW1 = tas6.alku;
  const tDn0 = bi.find((x) => x >= f1.loppu + 0.6), tAlignHaku = (c) => bi.find((x) => x >= c);
  const vProfiili = (t, tRamp) => {
    const g1 = smooth(tW0, tW0 + ASKEL_NOUSU, t), e = smooth(tA3, tRamp, t), b = 1 - smooth(tB0, tB1, t), g2 = smooth(tW1, tW1 + ASKEL_NOUSU, t);
    return (((1 - e) * STEP + e * PK) * rate(t) * g1 * b) + STEP * rate(t) * g2;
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
  const xStart = (960 + HAHMO.X) - s(tM);
  const X = (t) => xStart + s(t);                               // pyörän keskiön x (viitetaso)
  const vv = (t) => (s(t + 0.01) - s(t - 0.01)) / 0.02;         // nopeus px/s
  const kierros0 = -s(tA3) / PK;                                // vaihe: lähipoljin ylhäällä A_003:ssa ja joka iskussa sen jälkeen
  const kierros = (t) => kierros0 + s(t) / PK;
  // harju: nousee seisten-jaksolla, laskee istumisen jälkeen korkea_askel_005:een
  const xA = X(tSeiso), xB = X(tIstu), xC = X(k5.t);
  const E = (x) => HARJU * smooth(xA, xB, x) * (1 - smooth(lerp(xB, xC, 0.3), xC, x));
  const dE = (x) => (E(x + 6) - E(x - 6)) / 12;
  const skid = (t) => SKID * smooth(f2.alku, f2.loppu, t) ** 1.5;
  // pölypuuskat: yksi per isku ajon aikana + tiheämmin jarrutuksessa (0.1 s)
  const puffit = [];
  for (const x of bi) if (x >= tA3 && x < f2.alku) puffit.push(x);
  for (let x = f2.alku; x < tB1; x += 0.1) puffit.push(x);
  // kaiku: yksi rengas per tahti kaiku-jaksolla
  const kaiut = (S.ev.tahdin_alut || []).filter((x) => x >= trem.alku - 0.05 && x <= trem.loppu);
  const brow0 = trem.loppu;
  return { f1, b8, a3, b16, k5, f2, par, b14, dim6, tas5, trem, k6, tas6, alkuaihe, hyppy, jatko, tTeema: teema.alku, tJatko: jatko.alku,
    t01, tW0, tM, tA3, tB0, tB1, tW1, tRamp, tSeiso, tIstu, tDn0, brow0, F, osuus, tuuliV, vaihe, tuuliH, matalaP, jousetP, fas, rate,
    s, X, vv, kierros, E, dE, skid, puffit, kaiut, bi };
}

function kamera(t, S, V) {
  const h = HAHMO.korkeus;
  const xp = V.X(t), yBase = YT - V.E(xp);
  const xF = xp + 26, yF = yBase - h * 0.8;                          // kasvot
  // 1) sisään puolikuvaan (vilkaisu korttiin): eteneminen = integroitu orkesteri_aanekkyys, valmis kun kortti alkaa laskea
  const e1 = smooth(0, 1, V.osuus(V.f1.alku, V.tDn0, t));
  const w1 = smooth(V.b8.t, V.b8.t + KAV_SIIRTO, t);                 // 2) vetäytyy kävelykuvaan
  let zoom = lz(lz(ZOOM.alku, ZOOM.puoli, e1), ZOOM.kavely, w1);
  let x = lerp(xp + 500, xF, e1), y = lerp(lerp(540, yF, e1), yBase - h * 0.62, w1);
  // 3) ajokuva: hän ruudulla AJO_X; 4) huuto puolikuvaan; 5) äärilaaja
  if (t > V.tM - 1) {
    const e2 = smooth(V.tM, V.tA3 + VETO, t);
    const ea = smooth(V.b16.t, V.b16.t + AUKI_KESTO, t), en = smooth(V.f2.alku, V.f2.alku + NOUSU, t);
    const cc = smooth(V.k5.t - 0.9, V.k5.t + 0.3, t) * (1 - smooth(V.dim6.alku - 0.1, V.dim6.alku + 0.9, t));
    const za = lz(ZOOM.ajo, ZOOM.auki, ea), zr = lz(lz(za, ZOOM.laaja, en), lz(za, ZOOM.laaja, en) * ZOOM.huuto, cc);
    zoom = lz(zoom, zr, e2);
    const xa = xp + (960 - lerp(AJO_X, 960, en)) / zoom;
    let ya = lerp(yBase - h * 0.55, yBase - h * 1.4, en);
    ya = lerp(ya, yBase - h * 0.74, cc);
    x = lerp(x, xa, e2); y = lerp(y, ya, e2);
  }
  return { x, y, zoom, kehys: 0 };
}

// männyn runko (lähitasot): kapeneva, valon puolella okra kaistale
function runko(c, x, yb, korkeus, lev, kal) {
  c.fillStyle = P.runko; c.beginPath();
  c.moveTo(x - lev / 2, yb); c.lineTo(x - lev * 0.3 + kal, yb - korkeus); c.lineTo(x + lev * 0.3 + kal, yb - korkeus); c.lineTo(x + lev / 2, yb); c.fill();
  c.fillStyle = P.runkoValo; c.beginPath();
  c.moveTo(x + lev * 0.18, yb); c.lineTo(x + lev * 0.12 + kal, yb - korkeus); c.lineTo(x + lev * 0.3 + kal, yb - korkeus); c.lineTo(x + lev / 2, yb); c.fill();
}

function piirra(K, t, S, V) {
  const vaihe = V.vaihe.paikka(t);
  const tuuliK = (viive) => clamp(0.15 + 1.0 * V.tuuliV.paikka(t - viive), -1, 1);
  const yS = (D) => HOR + (YT - HOR) / D;                        // maan/veden taso syvyydellä D (kuvan y)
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

  // taivas ja aurinko
  K.taso(40, (c) => {
    K.taivas(c, { kaistat: [{ y: 0, vari: P.taivas[0] }, { y: 280, vari: P.taivas[1] }, { y: 400, vari: P.taivas[2] }] });
    K.pilvi(c, { x: 500, y: 180, l: 560, k: 40, siemen: 5, vari: P.pilvi, varjo: P.pilviV });
    K.pilvi(c, { x: 1700, y: 140, l: 420, k: 32, siemen: 8, vari: P.pilvi, varjo: P.pilviV });
    K.pilvi(c, { x: 2600, y: 230, l: 500, k: 36, siemen: 12, vari: P.pilvi, varjo: P.pilviV });
  });
  K.taso(30, (c) => K.kiekko(c, { x: aurinko[0], y: aurinko[1], r: 46, vari: P.aurinko, kehat: [{ r: 2.0, vari: P.kehat[0] }, { r: 3.4, vari: P.kehat[1] }] }));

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
  // vastaranta ja saaret (Järvi-Suomi)
  K.taso(14, (c) => K.vaara(c, { x0: -3000, x1: 5000, y: yS(14) + 1, h: 46, siemen: 3, vari: P.kauko, valoVari: P.kaukoV, valo: 3, alas: 2 }));
  for (const [D, n, hh, sd] of [[8, 7, 36, 3], [4.5, 5, 64, 7]]) K.taso(D, (c) => {
    const [x0v, x1v] = nakyva(D, 600), jakso = 1500;
    for (let i = Math.floor(x0v / jakso) - 1; i <= Math.ceil(x1v / jakso); i++) {
      const xa = i * jakso + 400 * hash(i * 2.1 + sd), w = 260 + 380 * hash(i * 3.3 + sd), yb = yS(D) + 1;
      const f = (x) => smooth(xa, xa + w * 0.3, x) * smooth(xa + w, xa + w * 0.65, x);
      K.vaara(c, { x0: xa, x1: xa + w, y: yb, h: hh, vari: P.saari, valoVari: P.saariValo, valo: 2.5, profiili: f, alas: 2 });
      for (let j = 0; j < n; j++) {
        const x = xa + w * (0.15 + 0.7 * (j + 0.5) / n), hy = hh * f(x);
        if (hy < hh * 0.3) continue;
        K.manty(c, { x, y: yb - hy + 4, h: hh * (1 + hash(i * 7 + j + sd)), siemen: i * 10 + j + sd, tuuli: tuuliK(1) * 0.3, vari: P.manty, valoVari: P.saariValo, valo: 0.05 });
      }
    }
  });

  // harjun takarinne ja männiköt (kaukaa lähelle): metsässä tiheä, aukealla harva
  for (const [D, vali, korkeus, sd] of [[2.4, 70, 640, 1], [1.7, 95, 760, 2], [1.28, 120, 900, 3]]) K.taso(D, (c) => {
    const yb = yS(D) + 2;
    if (D === 2.4) K.vaara(c, { x0: -3000, x1: 14000, y: yb + 4, h: 22, siemen: 4, vari: P.ruohoV, valoVari: P.ruoho, valo: 2, alas: 40 });
    const [x0v, x1v] = nakyva(D, 300);
    for (let i = Math.floor(x0v / vali); i <= Math.ceil(x1v / vali); i++) {
      const x = i * vali + vali * 0.8 * (hash(i * 1.7 + sd) - 0.5);
      const tiheys = metsassa(x, D) ? 1 : (x < metsaAlku ? 0.12 : 0.18);
      if (hash(i * 5.3 + sd) > tiheys) continue;
      K.manty(c, { x, y: yb, h: korkeus * (0.75 + 0.35 * hash(i * 9.1 + sd)), siemen: i + sd * 100, tuuli: tuuliK(0.8) * 0.5, vari: P.manty, valoVari: P.mantyValo, runko: P.runko, valo: 0.06 });
    }
  });

  // tie (viitetaso): hiekka, sora, runkojen varjot; harju nostaa tietä (tie nousee) ja uraan piirtyy takapyörän jälki
  K.taso(1.0001, (c) => {
    const [x0v, x1v] = nakyva(1, 100), dx = 40, xs = Math.floor(x0v / dx) * dx, yr = (x) => YT - V.E(x);
    const kaista = (d0, d1, vari) => {
      c.fillStyle = vari; c.beginPath();
      for (let x = xs; x <= x1v + dx; x += dx) (x === xs ? c.moveTo(x, yr(x) + d0) : c.lineTo(x, yr(x) + d0));
      for (let x = Math.ceil((x1v + dx) / dx) * dx; x >= xs; x -= dx) c.lineTo(x, yr(x) + d1);
      c.closePath(); c.fill();
    };
    kaista(-14, -6, P.ruohoV); kaista(-7, 19, P.tie); kaista(15, 20, P.tieV); kaista(19, 900, P.ruohoV);
    c.fillStyle = P.sora;
    for (let i = Math.floor(x0v / 23); i <= x1v / 23; i++) { const x = i * 23 + 15 * hash(i * 1.3); c.fillRect(x, yr(x) - 4 + 18 * hash(i * 2.9), 2 + 2 * hash(i), 1.5); }
    // runkojen heittovarjot (13b): sama valo (K.valo.heitto) kuin hahmolla; kaksi lähintä männikköä (D 1,7 ja 1,28), runko tyvestä (u 0..0.62),
    // tyvi tasolta D tien tasolle (K.nakyma + K.tasolle); vain tien ja ruohon päälle; tummuus = jouset (kuten ennen)
    for (const [D, vali, korkeus, sd] of [[1.7, 95, 760, 2], [1.28, 120, 900, 3]]) {
      const yb = yS(D) + 2, [a0, a1] = nakyva(D, 300), kk = (D / (D - s)) / (1.0001 / (1.0001 - s)), uPit = 0.62;
      const tie1 = (xx) => K.tasolle(K.nakyma(xx, yb, D), 1.0001), yG = tie1(0)[1], pu = [];
      for (let i = Math.floor(a0 / vali); i <= Math.ceil(a1 / vali); i++) {
        const x = i * vali + vali * 0.8 * (hash(i * 1.7 + sd) - 0.5);
        if (hash(i * 5.3 + sd) > (metsassa(x, D) ? 1 : (x < metsaAlku ? 0.12 : 0.18))) continue;
        const hh = korkeus * (0.75 + 0.35 * hash(i * 9.1 + sd)) * kk, gx = tie1(x)[0];
        if (gx < -400 || gx > 5e4 || !K.nakyy(D)) continue;
        pu.push({ gx, hh, rw: hh * 0.016, kal: (hash(i + sd * 100) - 0.5) * 0.12 * hh });
      }
      if (!pu.length) continue;
      const gmin = Math.min(...pu.map((p) => p.gx)) - 80, gmax = Math.max(...pu.map((p) => p.gx)) + 80, hmax = Math.max(...pu.map((p) => p.hh)) * uPit;
      K.heittoVarjo(c, {
        x: 0, y: yG, kehys: [gmin, yG - hmax - 4, gmax, yG], alfa: 0.42, voima: 0.55 + 0.45 * clamp(V.jousetP(t), 0, 1),
        leike: (cc) => { cc.moveTo(xs, yr(xs) - 14); for (let x = xs; x <= x1v + dx; x += dx) cc.lineTo(x, yr(x) - 14); cc.lineTo(x1v + dx, 4000); cc.lineTo(xs, 4000); cc.closePath(); },
      }, (b) => {
        for (const p of pu) {
          b.beginPath(); b.moveTo(p.gx - p.rw, yG); b.lineTo(p.gx + p.kal * uPit - p.rw * 0.63, yG - p.hh * uPit);
          b.lineTo(p.gx + p.kal * uPit + p.rw * 0.63, yG - p.hh * uPit); b.lineTo(p.gx + p.rw, yG); b.closePath(); b.fill();
        }
      });
    }
    // takapyörän ura (fermaatti_002): takapyörän todellinen reitti jarrutuksen alusta tähän hetkeen
    if (t > V.f2.alku) {
      const t1 = Math.min(t, V.tB1 + 0.5), n = 40, pts = [];
      for (let i = 0; i <= n; i++) { const tt = lerp(V.f2.alku, t1, i / n), xr = V.X(tt) - 1.78 * H32; pts.push([xr, yr(xr) + 4 + V.skid(tt)]); }
      c.strokeStyle = P.ura; c.lineCap = 'round'; c.lineJoin = 'round'; c.lineWidth = 5; c.beginPath();
      pts.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.stroke();
      c.strokeStyle = P.tie; c.lineWidth = 1.6; c.beginPath();
      pts.forEach((q, i) => (i ? c.lineTo(q[0], q[1] - 2.5) : c.moveTo(q[0], q[1] - 2.5))); c.stroke();
    }
  });
  // aloituspaikka: pieni laituri etujärveen (hänen lähtöpaikkansa; hän taluttaa pyörää pois rantatieltä)
  const xLaituri = V.X(V.t01 - 1) - 960;
  K.maailma(0.99, (c) => K.laituri(c, { keski: [[xLaituri - 40, 0.97], [xLaituri - 70, 0.62]], leveys: 90, korkeus: 14, kansi: P.kansi, kansiV: P.kansiV, kylki: P.kylki, tolppa: P.tolppa, rako: P.rako, lankut: 40 }));

  // Kullervo: vilkaisu korttiin -> taluttaa -> nousee pyörälle -> polkee (seisten harjulla) -> kädet irti, huuto -> jarruttaa -> astuu pois
  K.taso(1, (c) => {
    const h = HAHMO.korkeus, xb = V.X(t), E = V.E(xb), yr = YT - E + V.skid(t), kierros = V.kierros(t), v = V.vv(t);
    const nopeus = v / (PK * 1.43);                                   // suhteellinen nopeus (1 = kruisausvauhti)
    // valo: lämpenee teeman aikana; metsässä runkojen varjot juoksevat hänen ylitseen
    const lampo = smooth(V.tTeema, V.tJatko, t);
    const varjo = metsassa(xb, 1.28) ? smooth(0.35, 0.65, 0.5 + 0.5 * Math.sin(xb * 0.037 + 1.1)) * smooth(V.tA3, V.tA3 + 1, t) : 0;
    K.valo.vari = sekoitaVari('#FFD58A', '#3A4A58', 0.85 * varjo);
    K.valo.savy = lerp(lerp(0.1, 0.32, lampo), 0.45, varjo);
    K.valo.reuna = lerp(0.6, 0.1, varjo);
    const w = (d) => clamp(0.2 + 0.35 * V.tuuliH(t - d) + 0.45 * clamp(V.vv(t - d) / (PK * 1.43), 0, 1.2), 0, 1);

    // --- voimat ja vaiheet (kaikki cuesta tai kanavasta) ---
    const m = smooth(V.tM, V.tA3, t) * (1 - smooth(V.tB1, V.tB1 + 1.0, t));                      // ajossa: nousee pyörälle / astuu pois
    const irti = smooth(V.k5.t - 1.0, V.k5.t, t) * (1 - smooth(V.dim6.alku - 0.9, V.dim6.alku + 0.2, t));   // 1 täsmälleen korkea_askel_005:ssä
    const huuto = smooth(V.k5.t - 0.15, V.k5.t + 0.35, t) * (1 - smooth(V.tas5.alku + 0.9, V.tas5.alku + 1.9, t));
    const seisten = smooth(V.tSeiso - 0.2, V.tSeiso + 0.7, t) * (1 - smooth(V.tIstu - 0.3, V.tIstu + 0.6, t));
    const jarru = smooth(V.f2.alku - 0.1, V.f2.alku + 0.5, t) * (1 - smooth(V.f2.loppu, V.f2.loppu + 0.7, t));
    const kortti = smooth(V.f1.alku, V.f1.loppu, t) * (1 - smooth(V.tDn0, V.b8.t, t));
    const otsa = smooth(V.brow0, V.brow0 + 0.9, t) * (1 - smooth(V.k6.t, V.k6.t + 0.7, t));
    const paaMel = 4 * smooth(V.alkuaihe.alku - 1, V.alkuaihe.alku, t) - 12 * smooth(V.hyppy.alku, V.hyppy.alku + 0.9, t) + 3 * smooth(V.jatko.alku, V.jatko.alku + 0.9, t);
    const askel = V.s(t) / (2 * STEP);                                                          // kavely()-vaihe: jalat eivät liu'u
    const liikkuu = clamp(v / (STEP * 1.0), 0, 1);

    // --- asento: seisoo/kävelee pyörän vieressä (kädet tangolla) ---
    const tangolla = { ikE: GRIP_E, ikT: GRIP_T, kE: 2, kT: 2, pyora: 1, poljin: kierros };
    const seiso = { ...ASENNOT.seisoo, ...tangolla, tuuliEdesta: 0, kaanto: 0.66 };
    const kavelee = { ...kavely(askel), ...tangolla, tuuliEdesta: 0, kaanto: 0.66, ly: 4.0 };
    let vieressa = sekoitaAsento(seiso, kavelee, smooth(0.0, 1.0, liikkuu));
    // vilkaisu korttiin: toinen käsi tangolla, toinen pitää korttia, katse kortissa
    if (kortti > 0.001) {
      const ka = { ...TOIMINNOT.kortti(1), ikT: GRIP_T, kT: 2, pyora: 1, poljin: kierros };
      vieressa = sekoitaAsento(vieressa, ka, kortti);
      vieressa.kortti = kortti > 0.05 ? 1 : 0; vieressa.korttiKulma = 26 * kortti; vieressa.korttiKuva = korttiKuvaKehoon({ valittu: 2 });
    }
    vieressa.paa = (vieressa.paa ?? 0) + paaMel * (1 - kortti);
    // käsi otsalle: katsoo kauas (vain kun seisoo paikallaan)
    if (otsa > 0.001) {
      const o = { ...ASENNOT.seisoo, ...tangolla, ikE: [0.62, 7.12, 78, 1], kE: 5, kaanto: 0.66, paa: 4, kaula: 10, ilme: ilmeMix('lepo', 'paatos', 0.6) };
      vieressa = sekoitaAsento(vieressa, { ...o, ikT: GRIP_T }, otsa);
    }
    // --- asento: pyörän päällä ---
    const ajaa = TOIMINNOT.pyoraily(kierros, { irti });
    const poljinFaasi = Math.sin(2 * Math.PI * kierros);
    ajaa.lx += 1.0 * seisten - 0.3 * jarru;
    ajaa.ly = lerp(ajaa.ly, 4.75, seisten);   // hartiat ylös: lantio kantaa polvet suorina alimmassa kohdassa, pomppaa jalkojen mukana
    ajaa.s1 += -7 * seisten + 5 * seisten * poljinFaasi - 14 * jarru;
    ajaa.s2 += -16 * seisten - 10 * jarru;
    ajaa.kaula += -14 * seisten;
    ajaa.paa += 4 * seisten + paaMel - 12 * huuto;
    ajaa.nousu = 0.6 * huuto;   // rintakehä auki
    ajaa.ilme = ilmeMix(ajaa.ilme, 'uhma', 0.45 * seisten);
    if (huuto > 0.001) {
      const il = { ...ajaa.ilme };
      il.suuAukko = lerp(il.suuAukko, 1.0, huuto); il.suuLeveys = lerp(il.suuLeveys, -0.1, huuto); il.ylahuuliNosto = lerp(il.ylahuuliNosto ?? 0, 0.6, huuto); il.leukaAlas = lerp(il.leukaAlas ?? 0, 0.85, huuto);
      il.suuKaari = lerp(il.suuKaari, -0.05, huuto); il.luomiAukko = lerp(il.luomiAukko, 0.9, huuto); il.kulmaSisa = lerp(il.kulmaSisa, 0.3, huuto);
      ajaa.ilme = il;
    }
    if (irti > 0.001) { ajaa.vT = [lerp(ajaa.vT[0], 80, irti), lerp(ajaa.vT[1], 8, irti), ajaa.vT[2]]; ajaa.vE = [lerp(ajaa.vE[0], -96, irti), lerp(ajaa.vE[1], 18, irti), ajaa.vE[2]]; }
    let asento = m < 0.001 ? vieressa : m > 0.999 ? ajaa : sekoitaAsento(vieressa, ajaa, smooth(0.0, 1.0, m));
    asento = { ...asento, poljin: kierros };

    // --- piirto: harjun kaltevuus kallistaa pyörää ja ajajaa kosketuskohdan ympäri ---
    const kalt = -Math.atan(V.dE(xb));
    c.save(); c.translate(xb, yr); c.rotate(kalt);
    K.hahmo(c, { x: 0, y: 0, korkeus: h, suunta: 1, asento, kontakti: 0, tuuli: -w(0), tuuliHelma: -w(0.55), tuuliTukka: -w(0.2) });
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

  // etupenger ja etujärvi: metsässä aluskasvillisuus peittää etujärven
  K.taso(0.92, (c) => {
    const [x0v, x1v] = nakyva(0.92, 200), yb = yS(0.92);
    c.fillStyle = P.ruoho; c.fillRect(x0v, yb - 6, x1v - x0v, 30);
    c.fillStyle = P.ruohoV; c.fillRect(x0v, yb + 22, x1v - x0v, 1200);
  });
  K.maailma(0.88, (c) => {
    const rajat = [[0.86, P.jarvi[2]], [0.62, P.jarvi[3]]];
    for (const [D, vari] of rajat) { if (!K.nakyy(D)) continue; const y = K.p3(0, 0, D)[1]; c.fillStyle = vari; c.fillRect(-2000, y, 6000, 4000); }
    for (let i = 0; i < 24; i++) {
      const D = lerp(0.84, 0.45, i / 24);
      if (!K.nakyy(D)) continue;
      const [, y, k] = K.p3(0, 0, D), d = D - s, jakso = 3200 * Math.max(1, d);
      for (let j = 0; j < 3; j++) {
        const hs = hash(i * 5.1 + j * 2.3), X0 = jakso * hash(i * 9.7 + j * 4.1) + vaihe * (20 + 30 * hs);
        const X = X0 + jakso * Math.round((P0 - 960 - X0) / jakso);
        const x = K.p3(X, 0, D)[0], l = (40 + 80 * hs) * k;
        c.fillStyle = j % 2 ? P.viivaTumma : P.viivaValo; c.fillRect(x - l / 2, y - 1, l, Math.max(1.2, 1.6 * k));
      }
    }
  });
  K.taso(0.8, (c) => {   // aluskasvillisuus (mustikka, katajat) metsässä
    const [x0v, x1v] = nakyva(0.8, 300), yb = yS(0.92) + 6;
    const a0 = Math.max(x0v, metsaAlku + 60), a1 = Math.min(x1v, reuna(0.8));
    if (a1 > a0) {
      // reunat loivina (ei pystysuoraa seinää): korkeus nousee 260 px:n matkalla ja laskee samoin
      const kork = (x) => smooth(a0, a0 + 260, x) * smooth(a1, a1 - 260, x);
      c.fillStyle = P.aluskasvi; c.beginPath(); c.moveTo(a0 - 40, yb + 2000); c.lineTo(a0 - 40, yb + 140);
      for (let x = a0; x <= a1; x += 30) c.lineTo(x, yb + 140 - kork(x) * (160 + 26 * hash(Math.floor(x / 30) * 1.3)));
      c.lineTo(a1 + 40, yb + 140); c.lineTo(a1 + 40, yb + 2000); c.closePath(); c.fill();
    }
  });
  // etuala äärilaajassa (fermaatti_002): harjun rinne, rantakaisla ja mäntyjen latvat peittävät etujärven alaosan
  K.taso(0.75, (c) => {
    const [x0v, x1v] = nakyva(0.75, 300), yt = 830;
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
  // lähirungot vilahtavat ohi
  for (const [D, vali, sd, tod] of [[0.85, 520, 11, 0.8], [0.74, 640, 17, 0.7]]) K.taso(D, (c) => {
    const [x0v, x1v] = nakyva(D, 200), yb = yS(0.92) + 60;
    for (let i = Math.floor(x0v / vali); i <= Math.ceil(x1v / vali); i++) {
      const x = i * vali + vali * 0.7 * (hash(i * 2.3 + sd) - 0.5);
      if (!metsassa(x, D) || hash(i * 4.9 + sd) > tod) continue;
      runko(c, x, yb, 1400, 26 + 16 * hash(i * 6.1 + sd), 6 * tuuliK(0.5));
    }
  });
  K.taso(0.5, (c) => K.kaislat(c, { x0: -200, x1: 420, y: 1120, h: 240, n: 26, siemen: 4, taipuma: tuuliK(0.4) * 0.6, vari: P.kaisla }));
}

const kortti = teeKortti({
  id: 'k03', otsikko: 'Punkaharju · harjutie', paletti: P,
  valo: { kohti: [0.8, -0.45], vari: '#FFD58A', varjo: '#2E3A44', heitto: [-0.5, 0.18], reuna: 0.6, savy: 0.1 },
  horisontti: HOR, vesiraja: YT,
  valmistele, kamera, piirra,
});
export const { id, frag, uniformit, laatu } = kortti;
export const alusta = async (S) => {   // rytmin_vaihdot (mitattu rytmin vaihtokohdat) ladataan ennen kuin kohtaus valmistellaan
  const vast = await fetch(`/annotations/soitinryhmat_${S.meta.paketti}.json`);
  if (!vast.ok) throw new Error('k03: soitinryhmat-tiedostoa ei löytynyt');
  RYTMI = await vast.json();
  return kortti.alusta(S);
};
