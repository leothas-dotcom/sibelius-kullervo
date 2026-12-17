// k05 "Savusauna · elokuun ilta" – versio 5 (vedos 6: käsikirjoitus 9.3, Nikon palaute P64). Kirjasto: visual/kortti.js, kortti: visual/kohtaukset/kortti_esine.js.
// Rakennin teeSauna(M) palvelee myös k16:ta (sama rajaus talvella; talvihaara on ennallaan). Käyttö: visual/index.html?kohtaus=k05
// Miljöö, värit ja hahmon laulu ennallaan. KESÄ (vedos 6): hän on kuvassa heti jo kävelemässä -> kävelee laituria pitkin sen päähän (yksi askel per `iskut`-isku,
// askelpituus = kuljettu matka) -> istuu penkille (pizz_ehdokas_003, 0,95 s) ennen torven ensimmäistä fraasia -> LAULAA (käyrätorvi = hänen äänensä: pää ylhäällä,
// suu auki torvikanavan mukaan, rinta nousee fraasin alussa, pitkällä sävelellä keinahdus; kädet polvilla, TOIMINNOT.kadetPolvilla) -> terssin horjunta = vastarannan
// valo lämpö <-> kylmä ja pään kallistus -> subito_f = löylypilvi saunan ovesta -> neljä aksenttia = neljä laulettua aksenttia (suu, rinta, pää) -> subito_p_001: ikkunaan
// syttyy valo, hän vaikenee, pää kääntyy penkillä olevaan pyyhkeeseen (leipä ja TAITELTU pyyhe, eivät liiku) -> hän istuu loppuun asti (ei nousua, ei kääntöä) -> lähempi käsi
// laskeutuu pyyhkeen päälle fermaatti_005 .. fermaatti_006 (TOIMINNOT.kammenPintaan, normaali 'pysty'), toinen käsi polvella; ujo hymy -> pizz_ehdokas_006: pää kohoaa, katse järven yli. POISTETTU (vedos 6): kasvojen ja tukan pesu, polvistuminen, pyyheote, kuivaus, pyyhe harteilla, kohtauksen oma käsien piirto.
// Höyry ja löylypilvi ovat pehmeitä läpikuultavia kasoja (säteittäinen liukuväri), taipuvat samaan tuuleen kuin savu.
// VALO (13b, kesä): aurinko matalalla vastarannan takana oikealla (AURINKO, valo.kohti 0.88,-0.42): vastavalo, joten katsojaan päin olevat pinnat ovat varjossa ja reunavalo on oikeassa reunassa; varjot lankeavat vasemmalle alas (valo.heitto) laiturin pintaan ja rannan maahan.
// Torvikanava: S.kanava('kayratorvet'); melodia_f0 luetaan build/<data>/melodia.f32 (alusta() lataa kerran; seek pysyy puhtaana aikafunktiona).
//
// ANKKURITAULUKKO (CLAUDE.md 1). Viisi musiikkikerrosta (käsikirjoitus 3.4), jokainen liike omalla rivillään: liike | cue/kanava | muoto.
//  KERROS 1 PULSSI JA RYTMI
//   kävely laiturin päähän: yksi askel per isku, pysähtyy viimeiseen   | S.ev.iskut (t02-2.6 s .. ennen pizz_ehdokas_003), V.kavA | Hermite-käyrä (askelKayra), nopeus 0 perillä
//   jalan kärki nousee kannelta penkin edessä (V.jalkaE/T)            | S.ev.iskut, parilliset/parittomat vuorotellen | ennen .15, jälkeen .65, kosini
//   vartalon/pään käännös kaukorannan valoon                          | V.paaKall (kolmas lampo)                       | kosini
//   laulun lähikuva (zoom sisään/ulos)                                | tahdin_alut: V.tZ0..tZ3 (sisään >=1.5 s, ulos >=1 s) | smooth
//   pään nyökkäys ja jalan heilahdus laulun aikana                    | S.ev.iskut (tSing..subito_p_001)               | ennen 0.1, jälkeen 0.5 s, kosini
//   höyryn värinän taajuus ja amplitudi                               | soitin.rytmi_tiheys (integroitu vaihe, taso)   | S.voima massa 1 kitka 2; amp 0.3/0.8 s
//  KERROS 2 MELODIA
//   suun aukon leveys ja laulu                                        | soitin.kayratorvet (mitattu 93-104.5 s)        | pehmennys 0.05/0.25 s; katkeaa subito_p_001 +0.4 s
//   suun aukko nuotin korkeuden mukaan                                | melodia_f0 (MIDI), luotettavuus > 0.6          | 0.1/0.3 s
//   pää ylhäällä fraasien välissäkin                                  | soitin.kayratorvet                             | 0.35/1.3 s
//   rintakehä nousee fraasin alussa                                   | torven nousu yli 0.5 (fraasiAlut)              | ennen 0.35, jälkeen 1.3 s, kosini
//   vastarannan valo lämmin <-> kylmä, pään kallistus                 | melodia_f0 (>=58 lämmin, <=57 kylmä)           | 0.12/0.5 s ja 0.25/0.7 s
//   vastarannan valon kirkkaus + kaiku                                | soitin.kayratorvet (viive 0.6 s)               | 0.1/0.5 s
//   katse pöytään (pää kääntyy)                                       | subito_p_001 (alku)                            | smoothstep 0.8 s
//   katse kotiin päin (pää kohoaa)                                    | pizz_ehdokas_006 (V.tHome)                     | smoothstep 0.9 s
//  KERROS 3 BASSO JA MAA
//   vesi, kaislat, auringonsilta, savu piipusta                       | orkesteri_aanekkyys (voima / taso)             | S.voima massa 1.5 kitka 1; kaislat jousi
//   kamera sisään, puolikuva, vetäytyy, laaja, seuraa pöydän luo      | cresc_aalto_009 .. horn .. dim_aalto_008 .. cresc_aalto_010 .. 1. aksentti .. subito_p_001 .. fermaatti_005 | integroitu orkesteri_aanekkyys (massa 3 kitka 1.5)
//   vesi laantuu, savu suoristuu                                      | dim_aalto_009 / pudotus_001 / matala_pois_002  | S.voima + S.pehmea 0.6/2.5
//  KERROS 4 SOITIN (kuka liikkuu)
//   käyrätorvi = hän (suu, rinta, keinahdus, valo vastarannalla)      | soitin.kayratorvet                             | ks. yllä
//   höyry värisee (tremolo)                                           | soitin.rytmi_tiheys (alkaa dim_aalto_009)      | ks. kerros 1
//  KERROS 5 PITKÄT SÄVELET JA SISÄÄNTULOT
//   keinahdus eteen (joka kerta samoin)                               | fermaatit + pitkat (torvi >0.5)                | ennen 0.7, jälkeen 1.4 s, kosini
//   istuminen penkille (siirtymä 0,95 s)                              | pizz_ehdokas_003                               | smoothstep
//   löylypilvi saunan ovesta                                          | subito_f_001, subito_f_002                     | kasvu 0.9 s, häipyy 1.8..6.5 s
//   neljä laulettua aksenttia: suu, rinta, pää (V.neljaP)             | S.ev.aksentit selva, subito_f_002+1 .. subito_p_001 (103.17, 103.68, 104.08, 104.89) | ennen 0.12, jälkeen 0.45, kosini
//   rengas veteen (kaksi vuorottelevaa paikkaa)                       | pizz_ehdokas_005 (109.44), _006 (113.25)       | rengas laajenee 2 s
//   ikkunaan syttyy valo, valo veteen                                 | subito_p_001                                   | 0.35 s nousu
//   lähempi käsi laskeutuu pyyhkeen päälle penkillä (yksi tasainen liike)| fermaatti_005 (V.tReach0) .. fermaatti_006 (V.tTouch) | smoothstep, nopeus 0 kontaktissa
//   ujo hymy                                                          | fermaatti_006 .. +0.8 s                        | smoothstep
//   hän vaikenee, suu sulkeutuu                                       | subito_p_001                                   | 0.4 s
//   (tempo_epavarma_003/004, korkea_askel_009, aksentti_B_033/034: kiilto ja kaislat orkesterikanavasta, ei omaa esinettä)
//   (talvi/k16) höyry: yksi puuska per lause                          | fermaatit rajaavat lauseet; kanava keski       | puuska 2.6 s, syntyy vain kun keski > 0.25
//   (talvi/k16) savu ja ikkunan valo                                  | ritardando_007                                 | savu +0..4 s, valo +2..6 s
//   (talvi/k16) lopussa taakse laajaksi                               | tasanne_028 .. loppu                           | integroitu eteneminen
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT, TOIMINNOT, luuranko, sekoitaAsento, piirraKeho, kavely } from '../keho.js';
import { ILMEET, sekoita as sekoitaIlme } from '../hahmo.js';

const HOR = 500;
const FIG = { x: 700, h: 300 };
const H = FIG.h / 7.5;                 // pään mitta (px)
const YF = 722;                        // jalkojen y (sama molemmilla vuodenajoilla)
const DECK = YF - 1.55 * H;            // laiturin kannen yläpinta (istuinkorkeus)
const ZOOM_LAHI = (0.27 * 1080) / H;   // pää (hiuksineen) n. 40 % kuvan korkeudesta
const AURINKO = [1150, 482];
const SAUNA = { x: 1440, w: 300, h: 140, D: 3.2 };
const G_PX = 1680;                     // painovoima px/s2 (300 px = 1,75 m)
const STEP = 2.2 * H;                  // yksi askel (kavely()-sykli = kaksi askelta)
const DECK_REL = 1.62;                 // laiturin kannen korkeus istuvan hahmon jalkatasosta (pään mittoina), käden tuki nousussa
const XS = 592;                       // kesä: hän istuu penkillä laiturin päässä, jalat kannella (P38: ei jalkoja veteen)
const SEAT = 1.55;                    // penkin istuinkorkeus pään mittoina (sama kuin asennon istuin)
const ZOOM_KASVO = (0.38 * 1080) / H;  // lähikuva laulusta: pää n. 38 % kuvan korkeudesta
const ZOOM_PUOLI = 4.6;                // kesän laulukuva: puolikuva (kasvot + rinta)
// pyyhe sylissä: taiteltu pino reiden päällä (lähempi reisi: lonkka HE -> polvi KE, istuva laulu-asento kädet polvilla), reiden kulmassa; keskipiste f = 0,33 lonkasta, käsi lepää polven puolella
const LAP = (() => {
  const k = luuranko(TOIMINNOT.kadetPolvilla(1, { pohja: { ...ASENNOT.laulaa, istuinLaji: 'ei', paaAlas: 0.22 } })), A0 = k.HE, B0 = k.KE;
  const dx = B0[0] - A0[0], dy = B0[1] - A0[1], L = Math.hypot(dx, dy), n = [-dy / L, dx / L], f = 0.62, OFF = 0.1, TH = 12 / H;
  const c = [A0[0] + dx * f, A0[1] + dy * f];
  return { ang: Math.atan2(dy, dx), mid: [c[0] + n[0] * (OFF + TH / 2), c[1] + n[1] * (OFF + TH / 2)], top: [c[0] + n[0] * (OFF + TH + 0.02), c[1] + n[1] * (OFF + TH + 0.02)] };
})();
const LAMMIN = [255, 210, 122], KYLMA = [140, 196, 222];

export const PALETIT = {
  kesa: {
    tausta: '#1E2F2E',
    taivas: ['#86B0A6', '#C3D5B2', '#EBDFB4'], aurinko: '#FFF1C8', kehat: ['#F7E8B8', '#EBD79C'],
    pilvi: '#E9DDB8', pilviV: '#A9C0A8',
    vesi: ['#E0D7A4', '#A3B898', '#6F9E8E', '#487F79', '#31636A'], vesiValo: 'rgba(255,244,205,0.55)', vesiTumma: 'rgba(24,60,64,0.30)', etu: 'rgba(36,88,96,0.55)',
    metsa2: '#5E8B70', metsa2V: '#CBD8A2', metsa: '#2F5B4B', metsaV: '#B8CC8C', ranta: '#5F8F5C', rantaV: '#B7C97C',
    sauna: '#9A9B93', saunaV: '#656B66', katto: '#3A4140', kattoV: '#7D837D', ovi: '#232A29', ikkuna: '#2C3836', lasiLamin: '#2C3836',
    savu: '#EEEBDD', savuV: '#BAC2B2', kansi: '#B79C6C', kansiV: '#7C6B4B', sivu: '#5A4A3A', tolppa: '#3F3326',
    manty: '#22403A', koivu: '#F2EBDC', koivuV: '#BBB4A2', laikku: '#2A2E2C', lehti: '#4F6B3E', lehtiValo: '#A6B563',
    kaisla: '#243B34', kaisla2: '#3F5A44', rengas: 'rgba(250,244,214,0.85)', pisara: '#F4F0D8',
  },
  talvi: {
    tausta: '#20303E',
    taivas: ['#A9BCCF', '#CFDAE5', '#EFEDE6'], aurinko: '#FFF6E0', kehat: ['#F6F0E2', '#E9E8E2'],
    pilvi: '#E4E9EE', pilviV: '#A9BACB',
    vesi: ['#EFF2F2', '#D2DEE6', '#B1C4D3', '#93AABF', '#7A92AC'], vesiValo: 'rgba(255,255,255,0.65)', vesiTumma: 'rgba(60,84,112,0.30)', etu: 'rgba(0,0,0,0)',
    metsa2: '#5B7285', metsa2V: '#DDE6EC', metsa: '#2E4456', metsaV: '#C8D6DF', ranta: '#EAF0F3', rantaV: '#FFFFFF',
    sauna: '#8F959C', saunaV: '#5E666F', katto: '#F3F6F7', kattoV: '#AFC0CC', ovi: '#222B33', ikkuna: '#232C36', lasiLamin: '#232C36',
    savu: '#E9EEF2', savuV: '#B9C6D2', kansi: '#6E5C49', kansiV: '#43372C', sivu: '#3F362D', tolppa: '#2D241C',
    manty: '#243A48', koivu: '#EFEAE0', koivuV: '#B4B9BD', laikku: '#2A2E33', lehti: '#E9EEF2', lehtiValo: '#FFFFFF',
    kaisla: '#2A3947', kaisla2: '#41566A', rengas: 'rgba(255,255,255,0.8)', pisara: '#FFFFFF',
    avanto: '#141C27', avantoV: '#2B3A4F', lumi: '#F6F9FA', lumiV: '#C7D5DF', tikas: '#C9D0D4',
  },
};

// ---------------------------------------------------------------------------------------------------------------------------
// lisäkanavat: build/<data>/soitin.f32 (kayratorvet, rytmi_tiheys) ja melodia.f32 (melodia_f0, luotettavuus). Ladataan kerran alusta():ssa.
// ---------------------------------------------------------------------------------------------------------------------------
const KAN = { s: null, m: null };
async function lataaKanava(polku) {
  const m = await (await fetch(polku + '.json')).json();
  const f = new Float32Array(await (await fetch(polku + '.f32')).arrayBuffer());
  return { f, K: m.kanavia, fps: m.fps, N: m.frames, idx: new Map(m.kanavat.map((k, i) => [k.nimi, i])) };
}
async function lataaKanavat() {
  if (KAN.m) return;
  const q = new URLSearchParams(typeof location !== 'undefined' ? location.search : '');
  const dir = '/' + (q.get('data') || 'build/kullervo1').replace(/\\/g, '/').replace(/^\/+|\/+$/g, '');
  KAN.m = await lataaKanava(dir + '/melodia');
}
function lue(D, nimi, t) {
  const c = D.idx.get(nimi);
  if (c === undefined) throw new Error('tuntematon kanava: ' + nimi);
  const x = clamp(t * D.fps, 0, D.N - 1.001), i = Math.floor(x), fr = x - i;
  return D.f[i * D.K + c] * (1 - fr) + D.f[(i + 1) * D.K + c] * fr;
}
// epäsymmetrinen alipäästö koko aikajanalle kerran (60 Hz); palauttaa puhtaan aikafunktion
function tasoita(f, ta, tb, nousu, lasku) {
  const dt = 1 / 60, n = Math.ceil((tb - ta) / dt) + 2, y = new Float32Array(n);
  const au = 1 - Math.exp(-dt / Math.max(nousu, 1e-3)), ad = 1 - Math.exp(-dt / Math.max(lasku, 1e-3));
  let v = f(ta);
  for (let i = 0; i < n; i++) { const x = f(ta + i * dt); v += (x - v) * (x > v ? au : ad); y[i] = v; }
  return (t) => { const u = clamp((t - ta) / dt, 0, n - 2.001), i = Math.floor(u); return y[i] * (1 - (u - i)) + y[i + 1] * (u - i); };
}
const mix4 = (a, b, k) => a.map((x, i) => x + (b[i] - x) * k);
const rgb = (a, b, k) => `rgb(${Math.round(lerp(a[0], b[0], k))},${Math.round(lerp(a[1], b[1], k))},${Math.round(lerp(a[2], b[2], k))})`;
const hexRgb = (h) => { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
const rgba = (a, b, k, al) => `rgba(${Math.round(lerp(a[0], b[0], k))},${Math.round(lerp(a[1], b[1], k))},${Math.round(lerp(a[2], b[2], k))},${al})`;

// pehmeä läpikuultava höyry- tai savukasa: säteittäinen liukuväri (matala alfa, reunat häipyvät), vaakasuora/pystysuora venytys
// valo esinekohtaisesti auringon paikasta (13b): esine auringon vasemmalla -> varjo vasemmalle alas, oikealla -> oikealle alas, suoraan alla -> suoraan alas (kohti katsojaa).
// x = esineen kuvakoordinaatti (oletuskameralla sama kuin ruutu-x, joten ei riipu kamerasta). Palauttaa palautusfunktion; käyttö: const pala = valoPaikalle(K, x); ...; pala();
function valoPaikalle(K, x) {
  const s = clamp((AURINKO[0] - x) / 450, -1, 1), v = K.valo, vanha = { kohti: v.kohti, heitto: v.heitto };
  const l = Math.hypot(0.88 * s, -0.42);
  v.kohti = [0.88 * s / l, -0.42 / l]; v.heitto = [-0.45 * s, 0.22];
  return () => { v.kohti = vanha.kohti; v.heitto = vanha.heitto; };
}
function pehmeaPilvi(c, x, y, rx, ry, vari, a) {
  if (a < 0.004 || rx < 1) return;
  c.save(); c.translate(x, y); c.scale(1, ry / rx);
  const g = c.createRadialGradient(0, 0, 0, 0, 0, rx);
  g.addColorStop(0, `rgba(${vari},${a})`); g.addColorStop(0.5, `rgba(${vari},${a * 0.6})`); g.addColorStop(1, `rgba(${vari},0)`);
  c.fillStyle = g; c.beginPath(); c.arc(0, 0, rx, 0, 7); c.fill(); c.restore();
}

// askelkäyrä: askelten kumulatiivinen määrä N(t) jalan kontakteista F (iskut): N(F[i]) = i, nopeus jatkuva (Hermite), lopussa 0; alussa 0 (lepoAlussa) tai naapurin nopeus (kävely jo käynnissä)
function askelKayra(F, lepoAlussa) {
  const n = F.length - 1, s = F.slice(0, -1).map((x, i) => 1 / (F[i + 1] - x));
  const m = F.map((_, i) => (i === n ? 0 : i === 0 ? (lepoAlussa ? 0 : s[0]) : 0.5 * (s[i - 1] + s[i])));
  return (t) => {
    if (t <= F[0]) return 0; if (t >= F[n]) return n;
    let i = 0; while (t > F[i + 1]) i++;
    const h = F[i + 1] - F[i], u = (t - F[i]) / h, u2 = u * u, u3 = u2 * u;
    return i * (2 * u3 - 3 * u2 + 1) + h * m[i] * (u3 - 2 * u2 + u) + (i + 1) * (-2 * u3 + 3 * u2) + h * m[i + 1] * (u3 - u2);
  };
}

export function teeSauna(M) {
  const W = !!M.talvi, P = M.paletti, VR = M.vesiraja;
  const yS = (D) => HOR + (VR - HOR) / D;
  const kX = FIG.x + 0.35 * H;             // laiturin pää

  function valmistele(S) {
    const aika = (id) => { const c = S.cue(id); return c ? c.t : S.aikaAnkkurista(id); };
    const t0 = aika(M.alku), t1 = aika(M.loppu);
    const tIn = S.cue(M.sisaan).t, tLahi = S.cue(M.lahi).t;
    const A = (t) => S.kanava('orkesteri_aanekkyys', t);
    const eteneminen = S.voima((t) => 0.3 + A(t), { massa: 3, kitka: 1.5 });
    const F = (t) => eteneminen.paikka(t);
    const osuus = (a, b, t) => clamp((F(t) - F(a)) / Math.max(F(b) - F(a), 1e-6), 0, 1);
    const fermaatit = S.cuet('fermaatti').filter((c) => c.t >= t0 && c.t <= t1);
    const lauseet = []; let a = tIn;
    for (const f of fermaatit) { if (f.t > a + 0.5) lauseet.push([a, f.t]); a = f.t + (f.kesto || 1); }
    lauseet.push([a, t1]);
    const keski = S.pehmea('keski', 0.08, 0.3);
    const V = {
      t0, t1, tIn, tLahi, A, F, osuus, lauseet,
      vaihe: S.voima((t) => 0.15 + A(t), { massa: 1.5, kitka: 1 }),
      taso: S.pehmea('orkesteri_aanekkyys', 0.6, 2.5),
      tuuliV: S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 }),
      savu: S.voima((t) => 0.25 + A(t), { massa: 2, kitka: 1.5 }),
      keski, hengitys: S.pehmea('keski', 0.15, 0.5),
      keinu: (t) => S.ennakoi('cue:fermaatti', t, { ennen: 0.7, jalkeen: 1.4, muoto: 'kosini' }),
      pizz: S.cuet('pizz_ehdokas').filter((c) => c.t >= t0 && c.t <= t1),
      loylyt: W ? [] : ['subito_f_001', 'subito_f_002'].map((id) => S.cue(id)),
      tVaikenee: W ? null : S.cue('subito_p_001').t,
      tSilmat: W ? null : S.cue('fermaatti_006').t,
      tLopputaakse: W ? S.cue('tasanne_028').t : null,
      tSytty: W ? S.cue('ritardando_007').t : null,
    };
    if (!W) kesaV(S, V);
    return V;
  }

  // ---- kesän lisät: ajat cueista, kanavat torvesta ja melodiasta ----
  function kesaV(S, V) {
    const { t0, t1, tIn } = V;
    const kay = (t) => S.kanava('kayratorvet', t);
    const f0 = (t) => lue(KAN.m, 'melodia_f0', t), luot = (t) => lue(KAN.m, 'melodia_luotettavuus', t);
    const tauko = S.cue('tauko_001');
    Object.assign(V, {
      cPud: S.cue('pudotus_001').t, cTauko: tauko.t, tRit: tauko.loppu, cF3: S.cue('fermaatti_003').t,
      tSurf: S.cue('pizz_ehdokas_003').t, tIn2: S.cue('cresc_aalto_010').t, tF2: S.cue('subito_f_002').t,
      tGrab: S.cue('fermaatti_005').t, tF6: S.cue('fermaatti_006').t, tD9: S.cue('dim_aalto_009').t,
    });
    V.tH = t0;                                  // hän on kuvassa heti kohtauksen alusta, jo kävelyssä (ei korttia, ei seisomista)
    const tVaik = V.tVaikenee;
    let tSing = tIn + 2; for (let t = tIn + 0.5; t < tIn + 8; t += 1 / 120) if (kay(t) > 0.5) { tSing = t; break; }
    V.tSing = tSing;
    V.tTowel = (S.ev.tahdin_alut || []).find((x) => x >= V.tD9) ?? V.tD9 + 0.8;
    const ta = t0 - 3, tb = t1 + 5;
    const horn = (t) => clamp((kay(t) - 0.3) / 0.45, 0, 1);
    V.laulu = tasoita((t) => horn(t) * (1 - smooth(tVaik, tVaik + 0.4, t)), ta, tb, 0.05, 0.25);
    V.lauluP = tasoita((t) => horn(t) * (1 - smooth(tVaik, tVaik + 0.5, t)), ta, tb, 0.35, 1.3);   // pää pysyy ylhäällä fraasien välissä
    V.kaiku = tasoita((t) => horn(t - 0.6), ta, tb, 0.1, 0.5);
    V.nuotti = tasoita((t) => clamp((f0(t) - 55) / 6, 0, 1) * (luot(t) > 0.6 ? 1 : 0.5), ta, tb, 0.1, 0.3);
    const lampoRaw = (t) => lerp(0.35, clamp((f0(t) - 57.5) / 0.8, -1, 1), horn(t) * (luot(t) > 0.6 ? 1 : 0));
    V.lampo = tasoita(lampoRaw, ta, tb, 0.12, 0.5);
    V.paaKall = tasoita(lampoRaw, ta, tb, 0.25, 0.7);
    V.katse = (t) => smooth(tVaik + 0.05, tVaik + 0.85, t) * (1 - smooth(V.tHome, V.tHome + 0.9, t));
    // fraasien alut (torvi nousee yli 0.5): rintakehä nousee
    const alut = []; let ed = kay(tSing - 0.5) > 0.5;
    for (let t = tSing - 0.5; t < tVaik; t += 1 / 60) { const on = kay(t) > 0.5; if (on && !ed) alut.push(t); ed = on; }
    V.fraasiAlut = alut;
    V.rinta = (t) => S.ennakoi(alut, t, { ennen: 0.35, jalkeen: 1.3, muoto: 'kosini' });
    // tremolo: höyryn värinä rytmi_tiheys-kanavasta (integroitu vaihe + taso)
    const tih = (t) => S.kanava('rytmi_tiheys', t);
    V.varina = tasoita((t) => clamp((tih(t) - 0.55) / 0.3, 0, 1) * smooth(V.tD9 - 0.5, V.tD9 + 1.0, t), ta, tb, 0.3, 0.8);
    V.varinaV = S.voima(tih, { massa: 1, kitka: 2 });
    // aksentit
    const aks = (S.ev.aksentit || []).filter((x) => x.selva);
    V.tIstu0 = V.tSurf; V.tIstu1 = V.tIstu0 + 0.95;
    // 1) kävely laiturin päähän: yksi askel per `iskut`-isku (S.ev.iskut); askelpituus = kuljettu matka (STEP; kavely-vaihe = askeleet / 2); viimeisen iskun jälkeen hän pysähtyy.
    //    Jalan kontaktit F: iskut t0-2.6 s .. ennen istumista (pizz_ehdokas_003); kohtaus alkaa hänen ollessaan jo kävelyssä
    V.kavA = (S.ev.iskut || []).filter((x) => x >= t0 - 2.6 && x < V.tIstu0 - 0.3);
    V.tArr = V.kavA[V.kavA.length - 1];
    V.nAskel = V.kavA.length - 1; V.x0 = XS - STEP * V.nAskel;
    V.N1 = askelKayra(V.kavA, false);
    // 2) istuminen penkille: pizz_ehdokas_003 (V.tSurf) .. +0.95 s, ennen torven ensimmäistä fraasia; ei pesua, ei polvistumista (käsikirjoitus 9.3)
    V.nelja = aks.filter((x) => x.t > V.tF2 + 1.0 && x.t < tVaik).map((x) => x.t);
    V.pisarat = V.pizz.filter((c) => c.t > V.tIstu1).map((c) => c.t);   // pizz_ehdokas_005/006: rengas veteen (ei pisaraa tukasta; tukka ei ole märkä)
    V.neljaP = (t) => (V.nelja.length ? S.ennakoi(V.nelja, t, { ennen: 0.12, jalkeen: 0.45, muoto: 'kosini' }) : 0);   // neljä aksentoitua terssiä: laulettu aksentti (suu, rinta, käsi)
    // 4) ei nousua: hän istuu penkillä loppuun asti. subito_p_001: pää kääntyy pyyhkeeseen (V.katse); fermaatti_005 .. fermaatti_006: lähempi käsi laskeutuu pyyhkeen päälle
    //    (yksi tasainen liike, TOIMINNOT.kammenPintaan), pysyy siinä; pizz_ehdokas_006: pää kääntyy takaisin ja nousee, katse järven yli. Hymy fermaatin jälkeen.
    V.tTouch = V.tF6; V.tReach0 = V.tGrab;
    V.tHome = (V.pizz.find((c) => c.t > V.tTouch) || { t: V.tTouch + 1.4 }).t;
    V.kohde = LAP.top;            // kämmenen kohta pyyhkeen yläpinnalla rigin yksiköinä (jalkojen kohdasta, x eteen)
    // keinahdus: fermaatit + pitkät sävelet, joiden aikana torvi soi
    const keinuL = S.cuet('fermaatti').filter((c) => c.t >= t0 && c.t <= t1).map((c) => c.t);
    for (const p of S.ev.pitkat || []) {
      if (p.kesto > 2 && p.alku >= tSing && p.alku <= tVaik && kay(p.alku + 0.5) > 0.5 && !keinuL.some((x) => Math.abs(x - p.alku) < 1.0)) keinuL.push(p.alku);
    }
    V.keinuL = keinuL;
    V.keinu = (t) => S.ennakoi(keinuL.filter((x) => x >= tSing - 0.3), t, { ennen: 0.7, jalkeen: 1.4, muoto: 'kosini' });
    V.iskuL = (S.ev.iskut || []).filter((x) => x >= tSing && x <= tVaik);
    V.jalkaE = (t) => { const l = V.iskuL.filter((_, i) => i % 2 === 0); return l.length ? S.ennakoi(l, t, { ennen: 0.15, jalkeen: 0.65, muoto: 'kosini' }) : 0; };   // jalat heiluvat reunan yli vuorotellen iskuissa
    V.jalkaT = (t) => { const l = V.iskuL.filter((_, i) => i % 2 === 1); return l.length ? S.ennakoi(l, t, { ennen: 0.15, jalkeen: 0.65, muoto: 'kosini' }) : 0; };
    V.pulssi = (t) => (V.iskuL.length ? S.ennakoi(V.iskuL, t, { ennen: 0.1, jalkeen: 0.5, muoto: 'kosini' }) : 0);
    V.dabP = (t) => S.ennakoi([V.pizz[V.pizz.length - 1].t], t, { ennen: 0.35, jalkeen: 0.9, muoto: 'kosini' });
  }

  // ---- hahmon tila (kesä): paikka, suunta, asento ----
  const kehoCv = typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(64, 64) : null;
  const kehoK = (x, y, suunta, pose) => piirraKeho(kehoCv.getContext('2d'), { x: 0, y: 0, korkeus: FIG.h, suunta, asento: pose, talvi: 0 });
  const piste = (T, q) => [T.x + T.suunta * H * q[0], T.y - H * q[1]];

  const laituriMaa = (cc) => cc.rect(-900, DECK - 2, kX + 900, 10);   // laiturin kansi: varjot leikataan siihen (ei veteen)

  // istuu penkillä laiturin päässä, jalat kannella, laulaa: pää ylhäällä, suu auki torven mukaan, rinta nousee fraasin alussa; kädet polvilla (TOIMINNOT.kadetPolvilla)
  function sitPose(V, t) {
    const b = ASENNOT.laulaa, ak = V.neljaP(t), k = V.keinu(t), h = V.hengitys(t), laulu = V.laulu(t), lp = V.lauluP(t), rin = V.rinta(t), nod = V.pulssi(t), look = V.katse(t), swE = V.jalkaE(t), swT = V.jalkaT(t), pk = V.paaKall(t);
    const silmat = 1, hm = smooth(V.tHome, V.tHome + 0.9, t), sm = smooth(V.tTouch, V.tTouch + 0.8, t), re = smooth(V.tReach0, V.tTouch, t);   // silmät auki loppuun (katse järven yli)
    const p = { ...b, istuinLaji: 'ei', talvi: 0, paaAlas: 0.22,
      s1: b.s1 + 9 * k + 0.6 * h - 7 * rin * lp + 3 * ak, s2: b.s2 + 12 * k + 1.2 * h - 9 * rin * lp + 6 * ak, kaula: b.kaula - 6 + 10 * k - 3 * lp,
      paa: b.paa - 6 + 11 * k + 1.6 * nod * laulu - 7 * lp + 16 * look + 7 * ak, olat: b.olat + 0.35 * rin * lp,
      kallistus: b.kallistus - 9 + 4 * V.paaKall(t) - 3 * look, kaanto: b.kaanto - 0.34 * lp + 0.22 * pk * lp, ly: b.ly - 0.04 * h + 0.06 * rin * lp,
      ilme: { ...b.ilme, suuAukko: Math.min(1, 0.05 + 0.85 * laulu * (0.75 + 0.25 * V.nuotti(t)) + 0.25 * ak * laulu), luomiAukko: (0.3 + 0.25 * lp + 0.1 * look) * silmat + 0.02, katseX: b.ilme.katseX + 0.5 * lp - 0.9 * look, katseY: b.ilme.katseY - 0.35 * lp + 0.2 * look + 0.25 * look - 0.4 * hm, suuKaari: (b.ilme.suuKaari || 0) + 0.55 * sm, poskiJannitys: 0.35 * sm, kulmaSisa: 0.25 * sm },
      jE: [1.4 + 0.04 * nod + 0.12 * swE, 0.14 * swE, -5 * nod - 14 * swE], jT: [1.12 + 0.03 * nod + 0.12 * swT, 0.14 * swT, -4 * nod - 14 * swT] };   // jalat kannella penkin edessä; isku = kantapää pysyy, kärki nousee
    p.s2 += 3 * pk * lp; p.paa -= 6 * hm;
    // kädet polvilla rigin toiminnolla; kadetPolvilla kumartaa itse (+14/+16/+8 astetta), joten pohjasta vähennetään se: vartalo pysyy laulun asennossa (pää ylhäällä)
    const polvilla = TOIMINNOT.kadetPolvilla(1, { pohja: { ...p, s1: p.s1 - 14, s2: p.s2 - 16, kaula: p.kaula - 8 } });
    // lähempi käsi laskeutuu hitaasti avoimena kämmenenä pyyhkeen päälle viereen (kammenPintaan, vaakapinta); toinen käsi pysyy polvella
    return re > 0 ? TOIMINNOT.kammenPintaan(re, V.kohde, { normaali: 'pysty', suunta: 1, pohja: polvilla }) : polvilla;
  }

  // seisoo: perusasento hengityksellä (ei käsien tekoa)
  function standPose(V, t) {
    const b = ASENNOT.seisoo, h = V.hengitys(t);
    return { ...b, talvi: 0, kaanto: 0.62, s1: b.s1 + 0.6 * h, s2: b.s2 + 1.2 * h, ly: b.ly - 0.04 * h, ilme: { ...ILMEET.lepo, luomiAukko: 0.5, suuAukko: 0.03, katseY: 0.2 } };
  }

  // hahmon kulku: kävely laiturin päähän (iskut) -> pysähtyy, istuu penkille ennen torven fraasia, laulaa (kädet polvilla) -> subito_p_001: vaikenee, pää kääntyy pyyhkeeseen ->
  // lähempi käsi pyyhkeen päälle (fermaatti_005 .. fermaatti_006) -> pizz_ehdokas_006: katse järven yli; istuu koko ajan
  function heroTila(t0_, V) {
    const t = Math.max(t0_, V.tH);
    const yD = DECK - 2;
    if (t < V.tIstu1) {
      const N = V.N1(t), st = standPose(V, t), sit = sitPose(V, t);
      let pose = sekoitaAsento({ ...kavely(0.5 * N), kaanto: 0.62, talvi: 0 }, st, smooth(V.tArr, V.tArr + 0.6, t));   // pysähtyy viimeisessä iskussa
      pose.ilme = st.ilme;
      const e2 = smooth(V.tIstu0, V.tIstu1, t);
      if (e2 > 0) { const il = sekoitaIlme(st.ilme, sit.ilme, e2); pose = sekoitaAsento(pose, sit, e2); pose.ilme = il; }
      return { x: V.x0 + STEP * N, y: yD, suunta: 1, pose };
    }
    return { x: XS, y: yD, suunta: 1, pose: sitPose(V, t) };   // ei nousua: istuu loppuun asti
  }

  // asento talvelle (k16): ennallaan
  function asento(t, V) {
    const k = V.keinu(t), h = V.hengitys(t);
    const b = ASENNOT.laulaa;
    const lauluTaso = clamp((V.keski(t) - 0.15) / 0.5, 0, 1) * (V.tVaikenee ? 1 - smooth(V.tVaikenee, V.tVaikenee + 0.4, t) : 1);
    const silmat = V.tSilmat ? 1 - smooth(V.tSilmat + 0.8, V.tSilmat + 2.8, t) : 1;
    const ilme = { ...b.ilme, suuAukko: 0.04 + 0.38 * lauluTaso, luomiAukko: 0.3 * silmat + 0.02 };
    return { ...b, istuinLaji: 'ei', ilme, talvi: W ? 1 : 0,
      s1: b.s1 + 9 * k + 0.6 * h, s2: b.s2 + 12 * k + 1.2 * h, kaula: b.kaula + 10 * k, paa: b.paa + 11 * k, ly: b.ly - 0.04 * h };
  }
  let suuRest = null;
  function suuPaikka(ase) {
    if (suuRest) return suuRest;
    const cv = new OffscreenCanvas(64, 64);
    const k = piirraKeho(cv.getContext('2d'), { x: 0, y: 0, korkeus: FIG.h, suunta: 1, asento: ase });
    suuRest = k.suuKuva || [H * 0.9, -H * 4.3];
    return suuRest;
  }

  function kamera(t, S, V) {
    const P1 = [FIG.x + 4, YF - 4.45 * H], Pw = [1130, 540], Zw = 1.9;
    if (!W) {
      // kesä: ritualin aikana laaja (kortin takana sama näkymä), sisään kävelyyn ja kauhomiseen, puolikuva laulun aikana, vetäytyy neljän pisaran aikaan;
      // subito_p_001: laaja kuva, jossa näkyvät ikkunan valo JA penkki (leipä, pyyhe); lopussa seuraa häntä penkille
      const SY = DECK - 2, ZA = 3.0, CA = [745, 585], ZM = 2.35, CM = [XS + 70, SY - 132], ZL = ZOOM_PUOLI, PL = [XS + 4, SY - 3.9 * H];
      const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
      const nelja0 = V.nelja.length ? V.nelja[0] : V.tIn2 + 1.8;
      const eA = smooth(0, 1, V.osuus(V.tIn, V.tSing, t));
      const eB = smooth(0, 1, Math.pow(V.osuus(V.tSing, V.tLahi, t), 0.7));
      const eC = smooth(0, 1, V.osuus(V.tIn2, nelja0, t));
      let zoom = lz(1.04, ZA, eA), x = lerp(960, CA[0], eA), y = lerp(540, CA[1], eA);
      if (t > V.tSing) { zoom = lz(ZA, ZL, eB); x = lerp(CA[0], PL[0], eB); y = lerp(CA[1], PL[1], eB); }
      if (t > V.tLahi) zoom = ZL * (1 + 0.03 * V.osuus(V.tLahi, V.tIn2, t));
      if (t > V.tIn2) { const z0 = ZL * 1.03; zoom = lz(z0, ZM, eC); x = lerp(PL[0], CM[0], eC); y = lerp(PL[1], CM[1], eC); }
      if (t > nelja0) zoom = ZM * (1 + 0.04 * V.osuus(nelja0, V.t1, t));
      const eZ = smooth(V.tZ0, V.tZ1, t) * (1 - smooth(V.tZ2, V.tZ3, t));       // lähikuva kasvoista (pää >= 35 % kuvan korkeudesta) fraasin ajan: hidas sisäänajo ja ulosveto (>= 1.2 s)
      if (eZ > 0) { zoom = lz(zoom, ZOOM_KASVO, eZ); x = lerp(x, XS + 6, eZ); y = lerp(y, SY - 4.75 * H, eZ); }
      const eW = smooth(V.tVaikenee, V.tVaikenee + 1.8, t);                      // subito_p_001: ikkuna ja penkki samaan kuvaan
      if (eW > 0) { zoom = lz(zoom, 1.55, eW); x = lerp(x, 940, eW); y = lerp(y, 580, eW); }   // puolikuva: hän, penkki, pyyhe ja mökin ikkuna
      return { x, y, zoom, kehys: 0 };
    }
    const e1 = smooth(0, 1, V.osuus(V.tIn, V.tLahi, t));
    const e2 = V.osuus(V.tLahi, V.t1, t);
    let zoom = Math.exp(lerp(0, Math.log(ZOOM_LAHI), e1)), x = lerp(960, P1[0], e1), y = lerp(540, P1[1], e1);
    if (t > V.tLahi) zoom = ZOOM_LAHI * (1 + 0.03 * e2);
    if (W && t > V.tLopputaakse) {
      const e3 = smooth(0, 1, V.osuus(V.tLopputaakse, V.t1, t));
      zoom = Math.exp(lerp(Math.log(ZOOM_LAHI * 1.03), Math.log(Zw), e3)); x = lerp(P1[0], Pw[0], e3); y = lerp(P1[1], Pw[1], e3);
    }
    return { x, y, zoom, kehys: 1 - smooth(V.tIn, V.tIn + 2.2, t) };
  }

  function sauna(c, K, t, V, o) {
    const { x, w, h } = SAUNA, yb = o.yb;
    const rs = AURINKO[0] < x ? -1 : 1;   // aurinko saunan vasemmalla (-1): reunavalo vasempaan reunaan ja vasempaan lappeeseen
    const pala = W ? null : valoPaikalle(K, x);
    if (!W) K.heittoVarjo(c, { x, y: yb, voima: 0.8, kehys: [x - w / 2 - 20, yb - h - 100, x + w / 2 + 20, yb], leike: (cc) => cc.rect(-3000, yb - 1000, 9000, 1010) }, (b) => {   // heittovarjo rannan maahan (ei veteen), ennen saunaa
      b.fillRect(x - w / 2, yb - h, w, h);
      b.beginPath(); b.moveTo(x - w / 2 - 14, yb - h + 4); b.lineTo(x - w * 0.18, yb - h - 46); b.lineTo(x + w * 0.18, yb - h - 46); b.lineTo(x + w / 2 + 14, yb - h + 4); b.closePath(); b.fill();
      b.fillRect(x + w * 0.02, yb - h - 94, 28, 56);
    });
    if (pala) pala();
    // heijastus
    c.save(); c.globalAlpha = 0.22; c.fillStyle = P.saunaV; c.fillRect(x - w / 2, yb + 2, w, h * 0.5); c.restore();
    // seinä (varjopuoli vasemmalla: aurinko oikealla), ovi, ikkuna
    c.fillStyle = P.sauna; c.fillRect(x - w / 2, yb - h, w, h);
    c.fillStyle = P.saunaV; if (!W && rs < 0) c.fillRect(x + w / 2 - w * 0.18, yb - h, w * 0.18, h); else c.fillRect(x - w / 2, yb - h, w * 0.18, h);   // varjopuoli auringosta poispäin
    c.fillStyle = P.saunaV; for (let i = 1; i < 6; i++) c.fillRect(x - w / 2, yb - h + i * h / 6, w, 2);
    if (!W) {   // vastavalo: aurinko on saunan takana, katsojaan päin oleva seinä on varjossa; ohut lämmin reunavalo auringon puolella (oikea reuna)
      c.fillStyle = 'rgba(35,64,63,0.38)'; c.fillRect(x - w / 2, yb - h, w, h);
      c.fillStyle = 'rgba(255,214,140,0.7)'; c.fillRect(rs < 0 ? x - w / 2 : x + w / 2 - 3, yb - h, 3, h);
    }
    c.fillStyle = P.ovi; c.fillRect(o.ovi[0] - 17, yb - 78, 34, 78);
    const lamp = o.lamp ?? 0;
    c.fillStyle = lamp > 0 ? `rgb(${Math.round(lerp(35, 242, lamp))},${Math.round(lerp(44, 179, lamp))},${Math.round(lerp(54, 90, lamp))})` : P.ikkuna;
    c.fillRect(x + w * 0.16, yb - 98, 46, 36);
    if (lamp > 0) pehmeaPilvi(c, x + w * 0.16 + 23, yb - 80, 70, 52, '242,179,90', 0.34 * lamp);   // hehku vain kun ikkunan takana palaa valo (sisällä lamppu/tuli), pehmeä säteittäinen
    c.fillStyle = W ? P.sauna : '#6D7873'; c.fillRect(x + w * 0.16 + 21, yb - 98, 4, 36); c.fillRect(x + w * 0.16, yb - 82, 46, 3);
    // katto
    c.fillStyle = P.katto; c.beginPath(); c.moveTo(x - w / 2 - 14, yb - h + 4); c.lineTo(x - w * 0.18, yb - h - 46); c.lineTo(x + w * 0.18, yb - h - 46); c.lineTo(x + w / 2 + 14, yb - h + 4); c.closePath(); c.fill();
    c.fillStyle = P.kattoV; c.beginPath(); c.moveTo(x + w * 0.18, yb - h - 46); c.lineTo(x + w / 2 + 14, yb - h + 4); c.lineTo(x + w * 0.3, yb - h + 4); c.lineTo(x + w * 0.1, yb - h - 46); c.closePath(); c.fill();
    if (!W && rs < 0) {   // aurinko vasemmalla: vasen lappe valoisa, oikea tumma
      c.fillStyle = P.katto; c.beginPath(); c.moveTo(x + w * 0.18, yb - h - 46); c.lineTo(x + w / 2 + 14, yb - h + 4); c.lineTo(x + w * 0.3, yb - h + 4); c.lineTo(x + w * 0.1, yb - h - 46); c.closePath(); c.fill();
      c.fillStyle = P.kattoV; c.beginPath(); c.moveTo(x - w * 0.18, yb - h - 46); c.lineTo(x - w / 2 - 14, yb - h + 4); c.lineTo(x - w * 0.3 - 6, yb - h + 4); c.lineTo(x - w * 0.1, yb - h - 46); c.closePath(); c.fill();
    }
    if (!W) { c.strokeStyle = 'rgba(255,214,140,0.75)'; c.lineWidth = 2.4; c.beginPath(); if (rs < 0) { c.moveTo(x - w * 0.18, yb - h - 46); c.lineTo(x - w / 2 - 14, yb - h + 4); } else { c.moveTo(x + w * 0.18, yb - h - 46); c.lineTo(x + w / 2 + 14, yb - h + 4); } c.stroke(); }   // reunavalo katon auringon puolella
    // piippu
    c.fillStyle = P.saunaV; c.fillRect(x + w * 0.02, yb - h - 90, 22, 56);
    c.fillStyle = P.katto; c.fillRect(x + w * 0.02 - 3, yb - h - 94, 28, 7);
    return [x + w * 0.02 + 11, yb - h - 96];
  }

  function savuLiike(c, K, t, V, [sx, sy], maara, vari, varjoVari, tuuli) {
    const ph = V.savu.paikka(t), n = 26, cv = hexRgb(vari).join(','), cs = hexRgb(varjoVari).join(',');
    for (let i = 0; i < n; i++) {
      const u = (((ph * 0.16 + i / n) % 1) + 1) % 1;                     // 0 piipussa .. 1 ylhäällä
      const y = sy - 250 * u, x = sx + 8 * Math.sin(u * 5 + i * 2.1) - 80 * Math.pow(u, 1.4) * (0.35 + 0.65 * tuuli);   // taipuu tuuleen (vasemmalle, kuten löylypilvi)
      const r = 10 + 50 * Math.sqrt(u), a = maara * 0.34 * Math.min(1, u * 6) * (1 - smooth(0.45, 1, u));
      pehmeaPilvi(c, x + 3, y + 4, r, r * 0.95, cs, a * 0.7);
      pehmeaPilvi(c, x, y, r * 0.95, r * 0.9, cv, a);
    }
  }

  // rengas (pisara osuu veteen): kaksi sisäkkäistä ellipsiä laajenee ja haalistuu
  function rengas(c, X, Y, u) {
    if (u <= 0 || u > 2.4) return;
    for (let r = 0; r < 2; r++) {
      const uu = u - 0.28 * r; if (uu <= 0) continue;
      const rx = 5 + 46 * Math.pow(uu / 2.0, 0.6), a = Math.pow(Math.max(0, 1 - uu / 2.0), 1.3);
      c.strokeStyle = P.rengas; c.globalAlpha = a * (r ? 0.6 : 1); c.lineWidth = 1.8;
      c.beginPath(); c.ellipse(X, Y, rx, rx * 0.2, 0, 0, 7); c.stroke(); c.globalAlpha = 1;
    }
  }

  // leipä penkillä (alusta asti, ei liiku); pyyhe penkillä lantion vieressä kunnes hän istuu, sitten sylissä (LAP, ristihäivytys istumisen ajan)
  const LEIPA_X = XS - 3.5 * H, PYYHE_LEV = 44, PYYHE_KORKEUS = 18, PYYHE_X = XS - 1.3 * H;   // pinon oikea reuna n. 0,35 pään mittaa lantion (XS - 0,45 H) takana, matala pino; kämmen pinon keskellä oikealla
  function lahja(c, t, V, K, by) {
    const yb = by - 2, bx = LEIPA_X;
    const pg = valoPaikalle(K, bx);
    K.heittoVarjo(c, { x: bx, y: by, voima: 0.8, kehys: [bx - 40, by - 26, bx + 90, by + 2], leike: (cc) => cc.rect(-900, by - 1000, 3000, 1000) }, (b) => {   // varjo penkin pintaan
      b.beginPath(); b.ellipse(bx, yb - 6, 22, 11, 0, Math.PI, 0); b.lineTo(bx + 22, yb + 2); b.lineTo(bx - 22, yb + 2); b.closePath(); b.fill();
    });
    pg();
    // leipä (ruis): kupera ellipsi, kolme viiltoa
    c.fillStyle = '#5E3F23'; c.beginPath(); c.ellipse(bx, yb - 6, 22, 11, 0, Math.PI, 0); c.lineTo(bx + 22, yb + 2); c.lineTo(bx - 22, yb + 2); c.closePath(); c.fill();
    c.fillStyle = '#8D6137'; c.beginPath(); c.ellipse(bx - 4, yb - 8, 18, 7, 0, Math.PI, 0); c.fill();
    c.strokeStyle = '#4A2F19'; c.lineWidth = 1.6; for (let i = -1; i <= 1; i++) { c.beginPath(); c.moveTo(bx + i * 9 - 3, yb - 14); c.lineTo(bx + i * 9 + 3, yb - 2); c.stroke(); }
    const ap = 1 - smooth(V.tIstu0, V.tIstu1, t);   // ennen istumista pyyhe on penkillä lantion vieressä, istuessa sylissä (ristihäivytys)
    if (ap > 0.01) { c.save(); c.globalAlpha = ap; pyyheKasa(c, PYYHE_X, by); c.restore(); }
  }
  function pyyheKasa(c, x, y) {   // taiteltu pyyhe penkillä: neljä kerrosta (korkeus PYYHE_KORKEUS), sininen reunajuova
    c.save();
    const kerr = ['#B9B39B', '#EDE6D2', '#F4EEDC'], W2 = PYYHE_LEV / 2;
    for (let i = 0; i < 3; i++) { c.fillStyle = kerr[i]; c.fillRect(x - W2 + (i % 2) * 2, y - 6 * (i + 1), PYYHE_LEV - (i % 2) * 3, 6); }
    c.fillStyle = '#3F6AA6'; for (const yy of [y - 8, y - 16]) c.fillRect(x - W2, yy, PYYHE_LEV, 2);
    c.restore();
  }

  function piirra(K, t, S, V) {
    const tuuliK = (viive) => clamp(0.15 + 1.1 * V.tuuliV.paikka(t - viive), -1, 1);
    const vaihe = V.vaihe.paikka(t), amp = clamp((V.taso(t) - 0.4) / 0.4, 0, 1);
    // kesä: hahmon tila, vastarannan valon lämpö ja kirkkaus
    const T = W ? null : heroTila(t, V);
    const lampo = W ? 0.35 : V.lampo(t);                                   // -1 kylmä .. +1 lämmin
    const kl = (lampo + 1) / 2;                                            // 0 kylmä .. 1 lämmin
    const hehku = W ? 0 : clamp(0.3 + 0.7 * Math.max(V.laulu(t), V.kaiku(t)), 0, 1);

    // taivas, aurinko, pilvet
    K.taso(40, (c) => {
      K.taivas(c, { kaistat: [{ y: 0, vari: P.taivas[0] }, { y: 250, vari: P.taivas[1] }, { y: 400, vari: P.taivas[2] }] });
      K.pilvi(c, { x: 1500, y: 170, l: 520, k: 40, siemen: 3, vari: P.pilvi, varjo: P.pilviV });
      K.pilvi(c, { x: 320, y: 230, l: 380, k: 28, siemen: 9, vari: P.pilvi, varjo: P.pilviV });
    });
    K.taso(30, (c) => K.kiekko(c, { x: AURINKO[0], y: AURINKO[1], r: 34, vari: P.aurinko, kehat: [{ r: 1.9, vari: P.kehat[0] }, { r: 3.0, vari: P.kehat[1] }] }));

    // lampi / jää (maailma): kaistat + heijastusviivat + auringon kiiltopylväs
    K.maailma(9, (c) => {
      const rajat = [[60, P.vesi[0]], [2.4, P.vesi[1]], [1.35, P.vesi[2]], [0.75, P.vesi[3]], [0.42, P.vesi[4]]];
      for (const [D, vari] of rajat) { const y = D > 50 ? K.p3(0, 0, 1e4)[1] : K.p3(0, 0, D)[1]; c.fillStyle = vari; c.fillRect(-2000, y, 6000, 4000); }
      const sx = K.nakyma(AURINKO[0], AURINKO[1], 30)[0];
      for (let i = 0; i < 60; i++) {
        const D = 1 / (0.12 + 3.6 * ((i + 0.5) / 60) ** 1.25);
        if (!K.nakyy(D)) continue;
        const [, y, k] = K.p3(0, 0, D), pak = Math.max(1.2, 2.2 * k);
        for (let j = 0; j < 3; j++) {
          const hs = hash(i * 7.1 + j * 3.3);
          let X = -1400 + 2800 * hash(i * 3.7 + j * 11.1) + vaihe * (W ? 3 : 18 + 24 * hs) * (j % 2 ? 1 : -0.6);
          X = ((X + 1400) % 2800 + 2800) % 2800 - 1400;
          const x = K.p3(X, 0, D)[0], l = (40 + 90 * hs) * (0.55 + 0.6 * amp) * k;
          c.fillStyle = j % 2 ? P.vesiTumma : P.vesiValo; c.fillRect(x - l / 2, y - pak / 2, l, pak);
        }
        const hw = (24 + 36 / D) * Math.min(k, 3) * 0.6;
        for (let j = 0; j < 2; j++) {
          const hs = hash(i * 13.3 + j * 5.9), x = sx + (hs - 0.5) * 2 * hw + Math.sin(vaihe * (0.6 + hs) + i) * hw * 0.2;
          const l = hw * (0.3 + 0.5 * hash(i * 3 + j)) * (0.7 + 0.5 * amp);
          c.fillStyle = W ? P.aurinko : rgb(KYLMA, [255, 241, 200], kl); c.globalAlpha = W ? 0.5 : 0.8; c.fillRect(x - l / 2, y - pak * 0.6, l, pak * 1.2); c.globalAlpha = 1;
        }
      }
    });

    // vastaranta: metsä, ranta, sauna
    K.taso(7, (c) => { c.beginPath(); c.rect(-3000, -3000, 9000, 3000 + yS(7) + 3); c.clip(); K.metsanreuna(c, { x0: -600, x1: 3000, y: yS(7) + 2, h: 62, siemen: 3, vari: P.metsa2, valoVari: P.metsa2V, valo: 3 }); });
    K.taso(5, (c) => { c.beginPath(); c.rect(-3000, -3000, 9000, 3000 + yS(5) + 3); c.clip(); K.metsanreuna(c, { x0: -600, x1: 3000, y: yS(5) + 2, h: 92, siemen: 8, vari: P.metsa, valoVari: P.metsaV, valo: 3, tiheys: 0.9 }); });
    K.taso(SAUNA.D, (c) => {
      const yb = yS(SAUNA.D) + 2;
      K.vaara(c, { x0: 700, x1: 2300, y: yb + 4, h: 26, siemen: 4, vari: P.ranta, valoVari: P.rantaV, valo: 3, alas: 8 });
      if (!W) {   // vastarannan valo: terssi horjuttaa lämpimän ja kylmän välillä (melodia_f0), kirkkaus torvesta (+ kaiku)
        c.save(); c.globalAlpha = 0.5 * hehku; c.fillStyle = rgb(KYLMA, LAMMIN, kl); c.beginPath(); c.ellipse(1250, yb + 10, 250, 15, 0, 0, 7); c.fill();
        c.globalAlpha = 0.3 * hehku; c.beginPath(); c.ellipse(1250, yb + 6, 130, 8, 0, 0, 7); c.fill(); c.restore();
      }
      const valoKuusi = (tx) => (W ? () => {} : valoPaikalle(K, tx));
      if (!W) {   // heittovarjot rannan maahan ennen puita (13b): kuuset kolmioina, koivun runko ja lehtilohkot; valo puukohtaisesti auringon paikasta
        const maaR = (cc) => cc.rect(-3000, yb - 1000, 9000, 1010);
        for (const [tx, th] of [[1160, 160], [1225, 118]]) { const pv = valoPaikalle(K, tx); K.heittoVarjo(c, { x: tx, y: yb + 2, voima: 0.8, kehys: [tx - th * 0.2, yb - th - 4, tx + th * 0.2, yb + 2], leike: maaR }, (b) => { b.beginPath(); b.moveTo(tx, yb + 2 - th); b.lineTo(tx + th * 0.16, yb + 2 - th * 0.08); b.lineTo(tx - th * 0.16, yb + 2 - th * 0.08); b.closePath(); b.fill(); }); pv(); }
        const bh = 250, bk = (hash(2) - 0.5) * 0.1 * bh, btw = tuuliK(0.7) * 0.5 * 0.03 * bh, brw = bh * 0.028, bX = (u) => 1700 + bk * Math.sin(u * 2.2) + btw * u * u;
        const pvB = valoPaikalle(K, 1700);
        K.heittoVarjo(c, { x: 1700, y: yb + 2, voima: 0.8, kehys: [1700 - 90, yb - bh - 30, 1700 + 90, yb + 2], leike: maaR }, (b) => {
          b.beginPath(); b.moveTo(bX(0) - brw, yb + 2); for (let u = 0; u <= 1.001; u += 0.1) b.lineTo(bX(u) - brw * (1 - 0.7 * u), yb + 2 - u * bh); for (let u = 1; u >= -0.001; u -= 0.1) b.lineTo(bX(u) + brw * (1 - 0.7 * u), yb + 2 - u * bh); b.closePath(); b.fill();
          for (let i = 0; i < 16; i++) { const u = 0.42 + 0.58 * hash(2 * 17 + i), sd = i % 2 ? 1 : -1, l = bh * (0.07 + 0.08 * hash(2 * 19 + i)), ex = bX(u) + sd * l, ey = yb + 2 - u * bh + l * 0.55; b.beginPath(); b.ellipse(ex, ey, l * 0.32, l * 0.45, 0, 0, 7); b.fill(); }
        });
        pvB();
      }
      { const p1 = valoKuusi(1160); K.kuusi(c, { x: 1160, y: yb + 2, h: 160, siemen: 5, vari: P.metsa, valoVari: P.metsaV, tuuli: tuuliK(1) * 0.3 }); p1(); }
      { const p2 = valoKuusi(1225); K.kuusi(c, { x: 1225, y: yb + 2, h: 118, siemen: 7, vari: P.metsa, valoVari: P.metsaV, tuuli: tuuliK(1.2) * 0.3 }); p2(); }
      const p3 = valoKuusi(1700);
      K.koivu(c, { x: 1700, y: yb + 2, h: 250, siemen: 2, tuuli: tuuliK(0.7) * 0.5, runko: P.koivu, runkoV: P.koivuV, laikku: P.laikku, lehti: P.lehti, lehtiValo: P.lehtiValo }); p3();
      const lamp = W ? smooth(V.tSytty + 2, V.tSytty + 6, t) : smooth(V.tVaikenee, V.tVaikenee + 0.35, t);
      const ovi = [SAUNA.x - SAUNA.w * 0.28, 0];
      const piippu = sauna(c, K, t, V, { yb, ovi, lamp });
      if (!W) {   // seinän valotila + ikkunan valo veteen
        c.save(); c.globalAlpha = 0.16 * hehku; c.fillStyle = rgb(KYLMA, LAMMIN, kl); c.fillRect(SAUNA.x - SAUNA.w / 2 + SAUNA.w * 0.18, yb - SAUNA.h, SAUNA.w * 0.82, SAUNA.h); c.restore();
        if (lamp > 0.01) for (let i = 0; i < 5; i++) {
          const wx = SAUNA.x + SAUNA.w * 0.16 + 23 + 8 * Math.sin(vaihe * 0.9 + i * 1.7), l = 34 - 4 * i;
          c.globalAlpha = 0.5 * lamp * (1 - i * 0.14); c.fillStyle = '#F2B35A'; c.fillRect(wx - l / 2, yb + 10 + i * 9, l, 2.4);
        }
        c.globalAlpha = 1;
      }
      if (W) savuLiike(c, K, t, V, piippu, 0.7 * smooth(V.tSytty, V.tSytty + 4, t), P.savu, P.savuV, tuuliK(0.3));
      else savuLiike(c, K, t, V, piippu, 0.85, P.savu, P.savuV, tuuliK(0.3));
      // löylypilvi (subito_f): monta päällekkäistä pehmeää kasaa, nousee ja venyy ylöspäin, ohenee ja taipuu samaan tuuleen kuin piipun savu
      const cvL = hexRgb(P.savu).join(','), csL = hexRgb(P.savuV).join(',');
      for (const lc of V.loylyt) {
        const u = t - lc.t; if (u < 0 || u > 8) continue;
        for (let i = 0; i < 18; i++) {
          const ua = u - 0.045 * i; if (ua <= 0) continue;
          const hx = hash(i * 2.3 + lc.t), hy = hash(i * 5.1 + lc.t), hr = hash(i * 7.7 + lc.t), tw = tuuliK(0.2);
          const R = (16 + (46 + 20 * lc.voima) * (1 - Math.exp(-ua / 0.9))) * (0.6 + 0.7 * hr), ry = R * (1 + 0.35 * Math.min(ua, 3));
          const x = ovi[0] - 18 - (150 + 90 * hx) * (1 - Math.exp(-ua / 1.6)) * (0.5 + 0.5 * tw) - 12 * hx, y = yb - 48 - (30 + 70 * hy) * Math.pow(ua, 0.8) - 10 * ua;
          const a = 0.3 * smooth(0, 0.18, ua) * (1 - smooth(1.8, 6.5, ua)) * (0.75 + 0.25 * lc.voima);
          pehmeaPilvi(c, x + 3, y + 4, R, ry, csL, a * 0.6);
          pehmeaPilvi(c, x, y, R * 0.95, ry * 0.95, cvL, a);
        }
      }
    });

    // höyry lammen yllä: löylyn jäämät, värisevät tremolossa (rytmi_tiheys-kanavan vaihe ja taso)
    if (!W) K.taso(1.8, (c) => {
      const a0 = 0.5 * (1 - smooth(V.tF2 + 3, V.tF2 + 7, t)) * smooth(V.tF2, V.tF2 + 1, t) + 0.38 * smooth(V.tD9 - 0.5, V.tD9 + 2.5, t);
      if (a0 < 0.01) return;
      const ph = 18 * V.varinaV.paikka(t), vr = V.varina(t), yb = HOR + (VR - HOR) / 1.8, cv = hexRgb(P.savu).join(','), cs = hexRgb(P.savuV).join(',');
      for (let i = 0; i < 10; i++) {
        const hs = hash(i * 3.1 + 7), x = 980 + i * 105 + 30 * hs, y = yb + 4 + 24 * hash(i * 5.3);
        const dy = 4.5 * vr * Math.sin(ph + i * 1.9), dx = 2.5 * vr * Math.sin(ph * 0.8 + i * 2.7), a = a0 * 0.55 * (0.6 + 0.4 * hs);
        pehmeaPilvi(c, x + dx + 3, y + dy + 3, 130 + 50 * hs, 26 + 8 * hs, cs, a * 0.7);
        pehmeaPilvi(c, x + dx, y + dy, 125 + 50 * hs, 24 + 8 * hs, cv, a);
      }
      c.globalAlpha = 1;
    });

    // laituri (sivusta), lahja, Kullervo
    K.taso(1, (c) => {
      const x0 = -900;
      for (let x = x0 + 40; x < kX - 30; x += 190) {          // tolpat
        c.fillStyle = P.tolppa; c.fillRect(x - 6, DECK, 12, YF + 40 - DECK);
      }
      c.fillStyle = P.sivu; c.fillRect(x0, DECK + 6, kX - x0, 18);
      c.fillStyle = P.kansi; c.fillRect(x0, DECK - 2, kX - x0, 10);
      c.fillStyle = P.kansiV; c.fillRect(x0, DECK + 6, kX - x0, 3);
      if (W) { c.fillStyle = P.lumi; c.fillRect(x0, DECK - 6, kX - x0, 6); c.fillStyle = P.lumiV; c.fillRect(x0, DECK - 1, kX - x0, 2); }
      // laiturin pään tolppa ja köysi
      if (!W) { const pk = valoPaikalle(K, kX); K.heittoVarjo(c, { x: kX, y: DECK - 2, voima: 0.8, kehys: [kX - 40, DECK - 30, kX + 10, DECK - 2], leike: laituriMaa }, (b) => b.fillRect(kX - 9, DECK - 24, 12, 22)); pk(); }   // tolpan varjo laiturin kanteen
      c.fillStyle = P.tolppa; c.fillRect(kX - 9, DECK - 24, 12, 44);
      if (W) { c.fillStyle = P.lumi; c.fillRect(kX - 10, DECK - 30, 14, 8); }
      if (!W) {
        // istuinpenkki laiturin päässä (selkänojaton lankkupenkki): varjo kanteen, jalat, istuin
        const bx0 = XS - 4.6 * H, bx1 = XS + 0.2 * H, by = DECK - 2 - SEAT * H;
        const pb = valoPaikalle(K, XS);
        K.heittoVarjo(c, { x: XS, y: DECK - 2, voima: 0.8, kehys: [bx0 - 10, by - 6, bx1 + 10, DECK - 2], leike: laituriMaa }, (b) => { b.fillRect(bx0, by, bx1 - bx0, 9); b.fillRect(bx0 + 8, by + 6, 7, DECK - 2 - by - 6); b.fillRect(bx1 - 15, by + 6, 7, DECK - 2 - by - 6); });
        pb();
        c.fillStyle = P.tolppa; c.fillRect(bx0 + 8, by + 6, 7, DECK - 2 - by - 6); c.fillRect(bx1 - 15, by + 6, 7, DECK - 2 - by - 6); c.fillRect(bx0 + 8, DECK - 2 - 0.55 * H, bx1 - bx0 - 16, 4);
        c.fillStyle = P.sivu; c.fillRect(bx0, by + 2, bx1 - bx0, 8); c.fillStyle = P.kansi; c.fillRect(bx0, by, bx1 - bx0, 5); c.fillStyle = P.kansiV; c.fillRect(bx0, by + 5, bx1 - bx0, 2);
        lahja(c, t, V, K, by);   // leipä ja taiteltu pyyhe penkillä
      }
    });
    K.taso(1, (c) => {
      c.save();
      if (W) K.hahmo(c, { x: FIG.x, y: YF, korkeus: FIG.h, suunta: 1, asento: asento(t, V), tuuli: 0.06 + 0.12 * amp, tuuliHelma: 0.05, tuuliTukka: 0.08 + 0.1 * amp, varjoAlfa: 0 });
      else if (T) {
        // heittovarjo laiturin kanteen (maa = kannen pinta, myös istuessa; jalat reunan yli eivät heitä varjoa kanteen); ei kontaktikiekkoa veden päälle
        const ph = valoPaikalle(K, T.x);   // hahmon valo ja varjo auringon paikasta hänen x:llään (kävellessä jatkuva)
        K.heittoVarjo(c, { x: T.x, y: DECK - 2, kehys: [T.x - 330, DECK - 2 - 1.4 * FIG.h, T.x + 330, DECK - 2 + 4 * H], leike: laituriMaa }, (b) => piirraKeho(b, { x: T.x, y: T.y, korkeus: FIG.h, suunta: T.suunta, asento: T.pose, tuuli: 0, maa: false, talvi: 0, siluetti: '#000' }));
        K.hahmo(c, { x: T.x, y: T.y, korkeus: FIG.h, suunta: T.suunta, asento: T.pose, tuuli: 0.06 + 0.12 * amp, tuuliHelma: 0.05, tuuliTukka: 0.04 + 0.1 * amp, varjoAlfa: 0, kontakti: clamp(1 - (T.y - (DECK - 2)) / 8, 0, 1) });
        ph();
        // taiteltu pyyhe sylissä reiden päällä, reiden kulmassa (piirretään hahmon jälkeen: peittää takin helman; kämmen lepää pinon yläpinnalla)
        const al = smooth(V.tIstu0, V.tIstu1, t);
        if (al > 0.01) {
          const [lx, ly] = piste(T, LAP.mid);
          c.save(); c.globalAlpha = al; c.translate(lx, ly); c.rotate(-LAP.ang);
          const kerr = ['#B9B39B', '#EDE6D2', '#F4EEDC'];
          for (let i = 0; i < 3; i++) { c.fillStyle = kerr[i]; c.fillRect(-16 + (i % 2) * 1.5, 6 - 4 * (i + 1), 32 - (i % 2) * 2, 4); }
          c.fillStyle = '#3F6AA6'; c.fillRect(-16, -2, 32, 1.6);
          c.restore();
        }
      }
      c.restore();
    });
    // vesi jalkojen edessä (kesällä läpikuultava), avanto (talvella)
    K.taso(1, (c) => {
      if (!W) { c.fillStyle = P.etu; c.fillRect(-4000, VR, 9000, 3000); c.fillStyle = 'rgba(255,244,205,0.5)'; c.fillRect(FIG.x - 60, VR - 1, 190, 2); }
      else {
        c.fillStyle = P.lumiV; c.fillRect(-4000, VR - 1, 9000, 2);
        const cx = FIG.x - 150, cy = VR + 34, rx = 120, ry = 24;
        c.fillStyle = P.lumi; c.beginPath(); c.ellipse(cx, cy, rx + 14, ry + 7, 0, 0, 7); c.fill();
        c.fillStyle = P.avanto; c.beginPath(); c.ellipse(cx, cy, rx, ry, 0, 0, 7); c.fill();
        c.save(); c.beginPath(); c.ellipse(cx, cy, rx, ry, 0, 0, 7); c.clip();
        const ph = V.vaihe.paikka(t);                                   // musta vesi liikkuu jousista
        c.strokeStyle = P.avantoV; c.lineWidth = 2;
        for (let i = 0; i < 6; i++) {
          const yy = cy - ry + 5 + i * (ry * 2 - 8) / 5, dx = 18 * Math.sin(ph * 0.9 + i * 1.7) * (0.5 + amp);
          c.beginPath(); c.moveTo(cx - rx + 20 + dx, yy); c.quadraticCurveTo(cx + dx * 2, yy + 3 * Math.sin(ph + i), cx + rx - 20 + dx, yy); c.stroke();
        }
        c.restore();
        // tikkaat avantoon
        c.strokeStyle = P.tikas; c.lineWidth = 3.5;
        for (const dx of [-30, 14]) { c.beginPath(); c.moveTo(cx + dx + 20, DECK + 20); c.lineTo(cx + dx + 20, cy + 6); c.stroke(); }
        c.lineWidth = 2.5; for (let i = 0; i < 4; i++) { const yy = DECK + 40 + i * 20; c.beginPath(); c.moveTo(cx - 10, yy); c.lineTo(cx + 34, yy); c.stroke(); }
      }
    });
    // renkaat ja pisarat (pizzicatot + neljä aksenttia), höyry (talvi)
    K.taso(1, (c) => {
      if (!W) {
        // pizz_ehdokas_005/006: rengas veteen, kaksi vuorottelevaa paikkaa (lähellä laiturin päätä / kaukana, käsikirjoitus 9.2); ei pisaraa tukasta
        V.pisarat.forEach((tc, i) => { const u = t - tc; if (u > 0 && u < 2.4) rengas(c, kX + (i % 2 ? 330 : 70), VR + 6 + 4 * (i % 2), u); });
      } else {
        const m = suuPaikka(asento(t, V));
        for (const [a, b] of V.lauseet) {
          for (let b0 = a + 0.2; b0 < b - 0.1; b0 += 0.45) {
            const age = t - b0; if (age < 0 || age > 2.8) continue;
            if (V.keski(b0) < 0.25) continue;
            const r = H * (0.07 + 0.42 * (1 - Math.exp(-age / 1.0))), al = 0.75 * (1 - smooth(1.2, 2.8, age)) * smooth(0, 0.15, age);
            const x = FIG.x + m[0] + H * (0.25 + 0.55 * age) + 0.1 * H * Math.sin(age * 2 + b0), y = YF + m[1] - H * (0.06 + 0.22 * age);
            c.globalAlpha = al; c.fillStyle = P.savuV; c.beginPath(); c.ellipse(x + 1.5, y + 2, r, r * 0.85, 0, 0, 7); c.fill();
            c.fillStyle = '#F6FAFD'; c.beginPath(); c.ellipse(x, y, r * 0.96, r * 0.82, 0, 0, 7); c.fill(); c.globalAlpha = 1;
          }
        }
      }
    });
    // etuala: mänty vasemmalla, kaislat reunoissa; talvella lumihiutaleet
    K.taso(0.42, (c) => K.manty(c, { x: 60, y: 1180, h: 1300, siemen: 6, tuuli: tuuliK(0.5) * 0.5, vari: P.manty, valoVari: P.metsaV, valo: 0.04 }));
    K.taso(0.34, (c) => {
      K.kaislat(c, { x0: 1560, x1: 2020, y: 1100, h: 300, n: 30, siemen: 2, taipuma: tuuliK(0.3), vari: P.kaisla });
      K.kaislat(c, { x0: 200, x1: 520, y: 1100, h: 210, n: 20, siemen: 9, taipuma: tuuliK(0.4), vari: P.kaisla });
    });
    K.taso(0.3, (c) => K.kaislat(c, { x0: 1700, x1: 2060, y: 1110, h: 360, n: 14, siemen: 5, taipuma: tuuliK(0.2), vari: P.kaisla2, paksuus: 1.3 }));
    if (W) K.taso(0.6, (c) => K.lumi(c, { t: V.savu.paikka(t) * 0.8, n: 60, siemen: 4, tuuli: 0.2, nopeus: 40, koko: 3.2, vari: '#FFFFFF' }));
  }

  const kortti = teeKortti({
    id: M.id, otsikko: M.otsikko, paletti: P,
    valo: { kohti: [0.88, -0.42], vari: W ? '#FFF1D6' : '#FFE9B0', varjo: W ? '#2A3A52' : '#23403F', heitto: [-0.45, 0.22], reuna: 0.5, savy: W ? 0.12 : 0.14 },
    horisontti: HOR, vesiraja: VR,
    valmistele: (S) => valmistele(S), kamera, piirra,
  });
  return { ...kortti, alusta: async (S) => { if (!W) await lataaKanavat(); kortti.alusta(S); } };
}

export const kortti = teeSauna({
  id: 'k05', otsikko: 'Savusauna · elokuun ilta', talvi: 0, paletti: PALETIT.kesa, vesiraja: 700,
  alku: 't02', loppu: 't03', sisaan: 'cresc_aalto_009', lahi: 'dim_aalto_008',
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
