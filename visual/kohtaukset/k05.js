// k05 "Savusauna · elokuun ilta" – versio 4 (käsikirjoitus v3, K05). Kirjasto: visual/kortti.js, kortti: visual/kohtaukset/kortti_esine.js.
// Rakennin teeSauna(M) palvelee myös k16:ta (sama rajaus talvella; talvihaara on ennallaan). Käyttö: visual/index.html?kohtaus=k05
// Miljöö, värit ja hahmon perusanimaatio ennallaan. Kesä (P27: ei korttia lainkaan, ei nopeutettua kävelyä): hän on kuvassa heti jo kävelemässä ->
// kävelee laiturin päähän (vakionopeus, askel = matka) -> polvistuu, kauhoo vettä kasvoille kahdesti ja pudistaa päätä -> istuu reunalle jalat reunan yli ->
// LAULAA (käyrätorvi = hänen äänensä: pää ylhäällä, suu auki torvikanavan mukaan, rinta nousee fraasin alussa, pitkällä sävelellä keinahdus) ->
// terssin horjunta = vastarannan valo lämpö <-> kylmä ja pään kallistus -> subito_f = löylypilvi saunan ovesta -> neljä aksenttia = neljä
// pisaraa märästä tukasta veteen ja neljä rengasta -> subito_p_001: ikkunaan syttyy valo, hän vaikenee, kääntää päänsä ja näkee penkin (leipä,
// pyyhe; ne ovat selän takana alusta asti) -> nousee, kävelee penkille (askel per jousiaksentti), ottaa pyyhkeen varovasti (fermaatti_005),
// tremolo = höyry värisee. Höyry ja löylypilvi ovat pehmeitä läpikuultavia kasoja (säteittäinen liukuväri), taipuvat samaan tuuleen kuin savu.
// VALO (13b, kesä): aurinko matalalla vastarannan takana oikealla (AURINKO, valo.kohti 0.88,-0.42): vastavalo, joten katsojaan päin olevat pinnat ovat varjossa ja reunavalo on oikeassa reunassa; varjot lankeavat vasemmalle alas (valo.heitto) laiturin pintaan ja rannan maahan.
// Torvikanava: S.kanava('kayratorvet'); melodia_f0 luetaan build/<data>/melodia.f32 (alusta() lataa kerran; seek pysyy puhtaana aikafunktiona).
//
// ANKKURITAULUKKO (CLAUDE.md 1). Viisi musiikkikerrosta (käsikirjoitus 3.4), jokainen liike omalla rivillään: liike | cue/kanava | muoto.
//  KERROS 1 PULSSI JA RYTMI
//   jalan kärki nousee kannelta penkin edessä (V.jalkaE/T; P38: istuu penkillä) | S.ev.iskut, parilliset/parittomat vuorotellen | ennen .15, jälkeen .65, kosini
//   vapaan käden ele polvelta (g)                                | soitin melodia_f0 (V.nuotti) + laulun fraasi  | smooth(0.25,0.55)
//   vartalon/pään käännös kaukorannan valoon                     | V.paaKall (kolmas lampo)                       | kosini
//   laulun lähikuva (zoom sisään/ulos)                           | tahdin_alut: V.tZ0..tZ3 (sisään >=1.5 s, ulos >=1 s) | smooth
//   nousun käännös (suunta flip frontaalissa)                    | V.tTurn = nousun keskikohta (tNousu0..1)       | kaanto -> 0 -> kaanto
//   pyyhe: kädet -> pää (CAP) -> hartiat (STOLE)                 | V.tUp0, tF6, tDr0, tDr1 (aksentti/fermaatti-cuet) | smooth-morfi
//   kävely laiturin päähän (kohtaus alkaa kävelystä; vakionopeus + smoothstep-hidastus, askel = matka, 3 askelta) | t02 (alku) .. jousiaksentti pizz_ehdokas_002:n jälkeen (91.01) | ramppi 0.6 s
//   pään nyökkäys ja jalan heilahdus laulun aikana              | S.ev.iskut (tSing..subito_p_001)            | ennen 0.1, jälkeen 0.5 s, kosini
//   höyryn värinän taajuus ja amplitudi                         | soitin.rytmi_tiheys (integroitu vaihe, taso)| S.voima massa 1 kitka 2; amp 0.3/0.8 s
//   kävely penkille (3 askelta, yksi sileä smoothstep-nopeus, huippu n. 2 askelta/s) | nousun kääntö valmis (subito_p_001 +0.82) .. fermaatti_005 -0.5 s | smoothstep 2.25 s
//   pyyhe: ote, toinen käsi mukaan, nosto päähän, hankaus, harteille | fermaatti_005 (ote), +0.35..+1.15 (kaukokäsi), fermaatti_006-1.4..fermaatti_006 (nosto), jousiaksentti >fermaatti_006 (hankaus alkaa; vaihe = 34 x rytmi_tiheys-integraali), pizz_ehdokas_006..+1.15 (harteille) | smoothstep; kangas viivästyy kädestä 0.16 s
//  KERROS 2 MELODIA
//   suun aukon leveys ja laulu                                  | soitin.kayratorvet (mitattu 93-104.5 s)     | pehmennys 0.05/0.25 s; katkeaa subito_p_001 +0.4 s
//   suun aukko nuotin korkeuden mukaan                          | melodia_f0 (MIDI), luotettavuus > 0.6       | 0.1/0.3 s
//   pää ylhäällä fraasien välissäkin                            | soitin.kayratorvet                          | 0.35/1.3 s
//   rintakehä nousee fraasin alussa                             | torven nousu yli 0.5 (fraasiAlut)           | ennen 0.35, jälkeen 1.3 s, kosini
//   vastarannan valo lämmin <-> kylmä, pään kallistus           | melodia_f0 (>=58 lämmin, <=57 kylmä)        | 0.12/0.5 s ja 0.25/0.7 s
//   vastarannan valon kirkkaus + kaiku                          | soitin.kayratorvet (viive 0.6 s)            | 0.1/0.5 s
//   katse penkille (pää kääntyy)                                | subito_p_001 (alku)                         | smoothstep 0.8 s
//  KERROS 3 BASSO JA MAA
//   vesi, kaislat, auringonsilta, savu piipusta                 | orkesteri_aanekkyys (voima / taso)          | S.voima massa 1.5 kitka 1; kaislat jousi
//   kamera sisään, puolikuva, vetäytyy, laaja, seuraa penkille  | cresc_aalto_009 .. horn .. dim_aalto_008 .. cresc_aalto_010 .. 1. aksentti .. subito_p_001 .. fermaatti_005 | integroitu orkesteri_aanekkyys (massa 3 kitka 1.5)
//   vesi laantuu, savu suoristuu                                | dim_aalto_009 / pudotus_001 / matala_pois_002 | S.voima + S.pehmea 0.6/2.5
//  KERROS 4 SOITIN (kuka liikkuu)
//   käyrätorvi = hän (suu, rinta, keinahdus, valo vastarannalla)| soitin.kayratorvet                          | ks. yllä
//   kämmenet kupiksi veteen, nosto kasvoille, pesu (yksi veto), tippuu kämmenistä ja leuasta | pizz_ehdokas_003 (vedessä), jousiaksentti 92.33 (kasvoilla), 92.95 (pudistus); tipat nostovälin ja pesuvälin jakopisteissä | smoothstep >= 0.6 s
//   päänpudistus + pisarat lentävät tukasta | jousiaksentti 92.95 | vaimeneva värähtely 2.3 Hz, ballistiset pisarat g=1680
//   hiusten sipaisu (yksi, fraasien välissä)                    | S.ev.aksentit vaski-sforzato 96.79 (torvi hiljenee +0.2 s) | ennen 0.18, jälkeen 0.5 s
//   höyry värisee (tremolo)                                     | soitin.rytmi_tiheys (alkaa dim_aalto_009)   | ks. kerros 1
//  KERROS 5 PITKÄT SÄVELET JA SISÄÄNTULOT
//   keinahdus eteen (joka kerta samoin)                         | fermaatit + pitkat (torvi >0.5)             | ennen 0.7, jälkeen 1.4 s, kosini
//   polvistuminen (kävely hidastuu, polvi maahan) ja istumaan meno | jousiaksentti 91.01 .. pizz_ehdokas_003 (polvi maassa); istuminen jousiaksentti 92.95 +0.1 .. +0.95 | smoothstep
//   löylypilvi saunan ovesta                                    | subito_f_001, subito_f_002                  | kasvu 0.9 s, häipyy 1.8..6.5 s
//   neljä laulettua aksenttia: suu, rinta, pää, käsi (V.neljaP)  | S.ev.aksentit selva, subito_f_002+1 .. subito_p_001 (103.17, 103.68, 104.08, 104.89) | ennen 0.12, jälkeen 0.45, kosini
//   pisara + rengas (tai roiske laiturille)                     | pizz_ehdokas_005 (109.44), _006 (113.25)    | kuten yllä
//   ikkunaan syttyy valo, valo veteen                           | subito_p_001                                | 0.35 s nousu
//   nousu istumasta (paino eteen, käsi tukee, jalat laiturin kannelle, ojentuu) | subito_p_001 -0.25 s .. cb[0] (1. paluuaskeleen jousiaksentti) -0.15 s | smooth-vaiheet, 1.2 s
//   kääntyminen (kaanto kiertyy nousun aikana, suunta vaihtuu 90 % kohdalla)    | sama väli, 0.15..0.9 osuus; kävelysekoitus sen jälkeen cb[0]-0.1 s:ään | smooth
//   ensimmäinen askel paluukävelyssä                                            | jousiaksentti cb[0] (106.72)                    | smooth 0.3 s ennen kontaktia
//   hän vaikenee, suu sulkeutuu                                 | subito_p_001                                | 0.4 s
//   silmät kiinni lopussa                                       | fermaatti_006 (8 s)                         | 0.8 s sisään, 2 s sulkeutuminen
//   (tempo_epavarma_003/004, korkea_askel_009, aksentti_B_033/034: kiilto ja kaislat orkesterikanavasta, ei omaa esinettä)
//   (talvi/k16) höyry: yksi puuska per lause                    | fermaatit rajaavat lauseet; kanava keski    | puuska 2.6 s, syntyy vain kun keski > 0.25
//   (talvi/k16) savu ja ikkunan valo                            | ritardando_007                              | savu +0..4 s, valo +2..6 s
//   (talvi/k16) lopussa taakse laajaksi                         | tasanne_028 .. loppu                        | integroitu eteneminen
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT, sekoitaAsento, piirraKeho, kavely, KEHOVARIT, piirraKasi as kehoKasi } from '../keho.js';
import { ILMEET } from '../hahmo.js';

const HOR = 500;
const FIG = { x: 700, h: 300 };
const H = FIG.h / 7.5;                 // pään mitta (px)
const YF = 722;                        // jalkojen y (sama molemmilla vuodenajoilla)
const DECK = YF - 1.55 * H;            // laiturin kannen yläpinta (istuinkorkeus)
const ZOOM_LAHI = (0.27 * 1080) / H;   // pää (hiuksineen) n. 40 % kuvan korkeudesta
const AURINKO = [1150, 482];
const SAUNA = { x: 1440, w: 300, h: 140, D: 3.2 };
const G_PX = 1680;                     // painovoima px/s2 (300 px = 1,75 m)
const GX = 360;                        // lahjan (penkki, leipä, pyyhe) paikka laiturin tyvellä (hänen selkänsä takana)
const BENCH = 2.0;                     // penkin korkeus pään mittoina
const STEP = 2.2 * H;                  // yksi askel (kavely()-sykli = kaksi askelta)
const DECK_REL = 1.62;                 // laiturin kannen korkeus istuvan hahmon jalkatasosta (pään mittoina), käden tuki nousussa
const XE = 672;                       // polvistumispaikka laiturin päässä
const XS = 592;                       // kesä: hän istuu penkillä laiturin päässä, jalat kannella (P38: ei jalkoja veteen)
const SEAT = 1.55;                    // penkin istuinkorkeus pään mittoina (sama kuin asennon istuin)
const ZOOM_KASVO = (0.38 * 1080) / H;  // lähikuva laulusta: pää n. 38 % kuvan korkeudesta
const ZOOM_PUOLI = 4.6;                // kesän laulukuva: puolikuva (kasvot + rinta)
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
    V.katse = (t) => smooth(tVaik + 0.05, tVaik + 0.85, t);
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
    const jouset = aks.filter((x) => x.soitinlaji === 'jousiaksentti').map((x) => x.t);
    // 1) kävely laiturin päähän: kohtaus alkaa hänen ollessaan jo kävelyssä; vakionopeus + sileä hidastus (smoothstep-ramppi) perille pizz_ehdokas_002:ta seuraavaan jousiaksenttiin;
    //    askelen pituus = kuljettu matka (kavely-vaihe = matka / askel), ei liukumista
    V.tArr = jouset.find((x) => x > V.pizz[0].t + 0.1) ?? V.tSurf - 0.6;
    V.nAskel = 3; V.x0 = XE - STEP * V.nAskel; V.rOut = 0.6;
    const totW = (V.tArr - t0) - V.rOut / 2;
    V.prof = (t) => {
      const u = clamp(t, t0, V.tArr) - t0, r = V.rOut, d = (V.tArr - r) - t0;
      const w = u - d; const s0 = u <= d ? u : d + (w - (w * w * w / (r * r) - w * w * w * w / (2 * r * r * r)));
      return clamp(s0 / totW, 0, 1);
    };
    V.N1 = (t) => V.nAskel * V.prof(t);
    V.vKavely = (STEP * V.nAskel) / totW;     // px/s vakiovaiheessa (mittaus)
    // 2) yksi kunnon kauhaisu: polvi laskeutuu pizz_ehdokas_003:ssa ja kädet kupissa veteen; nosto kasvoille jousiaksentissa (a1); kasvojen pesu a1..tPud; päänpudistus tPud
    const kk = jouset.filter((x) => x > V.tSurf + 0.3 && x < tSing - 0.2);
    V.kauhat = kk.slice(0, 1); V.tPud = kk.length > 2 ? kk[2] : kk[kk.length - 1] + 0.3;
    V.tIstu0 = V.tPud + 0.1; V.tIstu1 = V.tIstu0 + 0.85;
    // kämmenten korkeus: 0 lepo, 1 vedessä (polvi alhaalla), 2 kasvoilla; laskeutuminen ja nosto vähintään 0.5 s
    const [a1] = V.kauhat;
    const avaimet = [[V.tArr, 0], [V.tSurf, 1], [a1, 2], [V.tPud, 2], [V.tPud + 0.6, 0]];
    V.kauho = (t) => {
      if (t <= avaimet[0][0]) return 0; if (t >= avaimet[avaimet.length - 1][0]) return 0;
      for (let i = 0; i < avaimet.length - 1; i++) { const [ta0, h0] = avaimet[i], [tb0, h1] = avaimet[i + 1]; if (t < tb0) return lerp(h0, h1, smooth(ta0, tb0, t)); }
      return 0;
    };
    V.hankaus = (t) => Math.sin(2 * Math.PI * clamp((t - a1) / (V.tPud - a1), 0, 1)) * smooth(a1, a1 + 0.1, t) * (1 - smooth(V.tPud - 0.1, V.tPud, t));   // kasvojen pesu: yksi edestakainen veto
    // valuva vesi: kämmenistä nostovälillä, leuasta pesun aikana ja sen jälkeen (jakopisteet cue-välien suhteina), tukasta pudistuksessa
    V.tipat = [
      ...[0.4, 0.55, 0.7, 0.85].map((f) => ({ t: V.tSurf + (a1 - V.tSurf) * f, lahde: 'kasi' })),
      ...[0.3, 0.65].map((f) => ({ t: a1 + (V.tPud - a1) * f, lahde: 'leuka' })),
      { t: V.tPud + 0.4 * (V.tIstu1 - V.tPud), lahde: 'leuka' },
    ];
    V.roiskeet = [{ t: V.tPud, laji: 1 }];
    V.pudotus = (t) => { const u = t - V.tPud; return u < -0.1 ? 0 : smooth(-0.1, 0.05, u) * Math.exp(-Math.max(u, 0) / 0.45) * Math.sin(2 * Math.PI * 2.3 * Math.max(u, 0)); };
    // 3) hiustenkuivaus: vaski-sforzato vain fraasien välissä (torvi vaikenee +0.2 s päästä)
    V.huisk = aks.filter((x) => x.soitinlaji === 'vaski-sforzato' && x.t > tSing + 0.5 && x.t < tVaik && kay(x.t + 0.2) < 0.5).map((x) => x.t).slice(0, 1);
    V.huiskuP = (t) => S.ennakoi(V.huisk, t, { ennen: 0.18, jalkeen: 0.5, muoto: 'kosini' });
    V.huiskuW = (t) => V.huisk.reduce((m, x) => Math.max(m, smooth(x - 0.45, x - 0.1, t) * (1 - smooth(x + 0.15, x + 0.55, t))), 0);
    V.nelja = aks.filter((x) => x.t > V.tF2 + 1.0 && x.t < tVaik).map((x) => x.t);
    V.markaa = (t) => smooth(a1 - 0.05, a1 + 0.35, t) * (1 - 0.15 * V.huisk.reduce((s, x) => s + smooth(x - 0.1, x + 0.5, t), 0) - 0.25 * smooth(V.tGrab + 0.5, V.tF6, t));
    // pisarat märästä tukasta (kauhaisujen jälkeen): pizz_ehdokas-cuet ja neljä aksenttia
    V.pisarat = V.pizz.filter((c) => c.t > V.tPud + 0.3).map((c) => c.t);
    V.neljaP = (t) => (V.nelja.length ? S.ennakoi(V.nelja, t, { ennen: 0.12, jalkeen: 0.45, muoto: 'kosini' }) : 0);   // neljä aksentoitua terssiä: laulettu aksentti (suu, rinta, käsi)
    // 4) paluukävely penkille: nousu (subito_p_001 -0.25 s .. +0.95 s), kääntyminen nousun aikana, sitten yksi sileä kävely (smoothstep-nopeus) perille fermaatti_005 -0.5 s;
    //    askelen pituus = kuljettu matka (3 askelta), ei jousiaksenttiin sidottuja askelia (väli 1.3 s / 0.4 s oli nykivä)
    V.tNousu0 = tVaik - 0.25; V.tNousu1 = tVaik + 0.95;
    V.tTurn = V.tNousu0 + 0.5 * (V.tNousu1 - V.tNousu0);          // suunnan vaihto vasta kun vartalo on kiertynyt etuasentoon (kaanto 0): peilaus ei näy
    { const th = (S.ev.tahdin_alut || []); V.tZ0 = th.find((x) => x > tSing + 2.5) ?? tSing + 3; V.tZ1 = th.find((x) => x > V.tZ0 + 1.5) ?? V.tZ0 + 1.8; V.tZ2 = th.find((x) => x > V.tZ1 + 2.0) ?? V.tZ1 + 2.5; V.tZ3 = th.find((x) => x > V.tZ2 + 1.0) ?? V.tZ2 + 1.3; }   // lähikuva: sisään tZ0..tZ1, ulos tZ2..tZ3
    V.tKaanto = V.tNousu0 + 0.9 * (V.tNousu1 - V.tNousu0);       // suunnan vaihto (kaanto on silloin jo kiertynyt)
    V.tB0 = V.tKaanto; V.tB1 = V.tGrab - 0.5;
    V.nB = 2; V.Nb = (t) => V.nB * smooth(V.tB0, V.tB1, t);
    V.xPaluu = (t) => XS - STEP * V.Nb(t);
    V.xe = XS - STEP * V.nB;
    // pyyhe: ote fermaatti_005:ssä, toinen käsi mukaan, nosto päälle fermaatti_006:een, hankaus jousiaksentista tremolon vaiheella, harteille pizz_ehdokas_006:sta
    V.tChest = V.tGrab + 0.6; V.tFar0 = V.tGrab + 0.35; V.tFar1 = V.tGrab + 1.15;
    V.tUp0 = V.tF6 - 1.4;
    V.tRub0 = jouset.find((x) => x > V.tF6) ?? V.tF6 + 0.12;
    V.tDr0 = (V.pizz.find((c) => c.t > V.tF6 + 0.5) || { t: V.tF6 + 1.4 }).t; V.tDr1 = V.tDr0 + 1.15;
    V.rubAmp = (t) => smooth(V.tRub0, V.tRub0 + 0.4, t) * (1 - smooth(V.tDr0 - 0.3, V.tDr0 + 0.3, t));
    V.rubPh = (t) => 34 * V.varinaV.paikka(t);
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

  const BENTOP = DECK - 2 - BENCH * H;     // penkin tason y
  const laituriMaa = (cc) => cc.rect(-900, DECK - 2, kX + 900, 10);   // laiturin kansi: varjot leikataan siihen (ei veteen)

  function seisoPose() { return { ...ASENNOT.seisoo, kaanto: 0.62, talvi: 0 }; }

  // polvistuu laiturin päähän ja kauhoo vettä kasvoille: kämmenet lepo (0) -> vedessä (1) -> kasvoilla (2) avainten mukaan (V.kauho)
  function polviPose(V, t) {
    const b = ASENNOT.polvillaan, h = V.kauho(t), dip = h <= 1 ? h : 2 - h, up = clamp(h - 1, 0, 1), pd = V.pudotus(t);
    const mx = (a, c, k) => a.map((x, i) => x + (c[i] - x) * k);
    const pick = (r, d, f) => (h <= 1 ? mx(r, d, h) : mx(d, f, h - 1));
    return { ...b, kaanto: 0.62, istuinLaji: 'ei', talvi: 0,
      s1: b.s1 + 52 * dip + 5 * pd, s2: b.s2 + 58 * dip, kaula: b.kaula + 24 * dip - 8 * up, paa: b.paa + 10 * dip + 6 * up + 4 * Math.abs(pd), kallistus: 16 * pd,
      ilme: { ...ILMEET.lepo, luomiAukko: 0.5 - 0.42 * up * smooth(V.kauhat[0] - 0.3, V.kauhat[0], t) + 0.02, suuAukko: 0.03 },
      ikE: pick([0.6, 2.1, 62, 1], [1.75, -0.65, 85, 1], [0.95, 3.85 + 0.3 * V.hankaus(t), 70, 1]), ikT: pick([0.95, 1.95, 62, 1], [2.0, -0.75, 85, 1], [1.2, 3.7 + 0.3 * V.hankaus(t), 70, 1]), kE: 3.2, kT: 3.2 };
  }

  // istuu laiturin päässä, jalat reunan yli (kengät vedenpinnan yläpuolella), laulaa: pää ylhäällä, suu auki torven mukaan, rinta nousee fraasin alussa
  function sitPose(V, t) {
    const b = ASENNOT.laulaa, ak = V.neljaP(t), k = V.keinu(t), h = V.hengitys(t), laulu = V.laulu(t), lp = V.lauluP(t), rin = V.rinta(t), nod = V.pulssi(t), look = V.katse(t), swE = V.jalkaE(t), swT = V.jalkaT(t), pk = V.paaKall(t);
    const silmat = 1 - smooth(V.tSilmat + 0.8, V.tSilmat + 2.8, t);
    const p = { ...b, istuinLaji: 'ei', talvi: 0, paaAlas: 0.22,
      s1: b.s1 + 9 * k + 0.6 * h - 7 * rin * lp + 3 * ak, s2: b.s2 + 12 * k + 1.2 * h - 9 * rin * lp + 6 * ak, kaula: b.kaula - 6 + 10 * k - 3 * lp,
      paa: b.paa - 6 + 11 * k + 1.6 * nod * laulu - 7 * lp + 8 * look + 7 * ak, olat: b.olat + 0.35 * rin * lp,
      kallistus: b.kallistus - 9 + 4 * V.paaKall(t) - 3 * look, kaanto: b.kaanto - 0.34 * lp - 0.5 * look + 0.22 * pk * lp, ly: b.ly - 0.04 * h + 0.06 * rin * lp,
      ilme: { ...b.ilme, suuAukko: Math.min(1, 0.05 + 0.85 * laulu * (0.75 + 0.25 * V.nuotti(t)) + 0.25 * ak * laulu), luomiAukko: (0.3 + 0.25 * lp + 0.1 * look) * silmat + 0.02, katseX: b.ilme.katseX + 0.5 * lp - 0.9 * look, katseY: b.ilme.katseY - 0.35 * lp + 0.2 * look },
      jE: [1.4 + 0.04 * nod + 0.12 * swE, 0.14 * swE, -5 * nod - 14 * swE], jT: [1.12 + 0.03 * nod + 0.12 * swT, 0.14 * swT, -4 * nod - 14 * swT] };   // jalat kannella penkin edessä; isku = kantapää pysyy, kärki nousee
    // kädet polvilla; hiustenkuivaus fraasien välissä
    let ik = [1.12, 2.22, 78, 1], kE = 0; p.ikT = [0.95, 2.16, 78, 1];   // kädet polvilla
    const rW = V.huiskuW(t);
    const g = lp * (1 - rW) * smooth(0.25, 0.55, V.nuotti(t) + 0.2);                  // vapaa käsi irti polvelta: korkeus = melodia_f0 (nuotti), vain laulun aikana
    if (g > 0.001) { ik = mix4(ik, [1.05 + 0.05 * V.nuotti(t), 2.3 + 0.3 * V.nuotti(t) + 0.15 * ak, 80, 1], g); kE = 0; }   // käsi nousee polvelta rennosti melodian mukana (ei ojennettua kämmentä)
    p.s2 += 3 * pk * lp;
    if (rW > 0.001) { const pl = V.huiskuP(t); ik = mix4(ik, [0.55 - 0.85 * pl, 4.8 + 0.1 * pl, 30 + 40 * pl, 1], rW); kE = 4 * rW; }
    p.ikE = ik; p.kE = kE;
    return p;
  }

  // seisoo penkin luona (selin järveen): kurottuu pyyhkeeseen (fermaatti_005), nostaa sen kahdella kädellä, kuivaa tukkaa hankaavin liikkein, jättää sen harteille
  function ulottu(V) {
    return (t) => smooth(V.tGrab - 0.55, V.tGrab - 0.05, t);
  }
  function standPose(V, t) {
    const b = ASENNOT.seisoo, silmat = 1 - smooth(V.tSilmat + 0.8, V.tSilmat + 2.8, t), reach = V.ulotu(t), h = V.hengitys(t);
    const lean = reach * (1 - smooth(V.tGrab + 0.2, V.tGrab + 1.2, t));
    const rub = V.rubAmp(t), rs = Math.sin(V.rubPh(t)), rc = Math.cos(V.rubPh(t));
    const kuiva = smooth(V.tUp0, V.tF6, t) * (1 - smooth(V.tDr0, V.tDr1, t));          // hän kumartuu hieman tukkaa kuivatessaan
    const p = { ...b, talvi: 0, s1: b.s1 + 26 * lean + 3 * kuiva + 0.6 * h, s2: b.s2 + 28 * lean + 9 * kuiva * (1 + 0.1 * rs * rub) + 1.2 * h, kaula: b.kaula + 6 * lean + 1 * kuiva,
      paa: b.paa + 4 * lean + 1 * kuiva + 3 * rub * rs, ly: b.ly - 0.04 * h,
      ilme: { ...ILMEET.lepo, luomiAukko: 0.5 * silmat + 0.02, suuAukko: 0.03, katseY: 0.2 } };
    if (reach < 0.001) return p;
    const k0 = kehoK(0, 0, 1, p), hd = (f, u) => [k0.N[0] + k0.hf[0] * f + k0.hu[0] * u, k0.N[1] + k0.hf[1] * f + k0.hu[1] * u];
    const bench = [(V.xe - (GX + 30)) / H, (DECK - 2 - (BENTOP - 8)) / H, -115];
    const chE = [1.15, 4.75, 75], chT = [0.2, 4.6, 70];
    const hE = hd(0.0, 0.2), hT = hd(-0.6, 0.25), drE = [1.0, 4.2, 70], drT = [0.45, 4.15, 70];
    const hankE = [0.32 * rs * k0.hf[0] + 0.1 * rc * k0.hu[0], 0.32 * rs * k0.hf[1] + 0.1 * rc * k0.hu[1]];
    const mixv = (a, c, k) => a.map((x, i) => lerp(x, c[i], k));
    const sC = smooth(V.tGrab, V.tChest, t), sH = smooth(V.tUp0, V.tF6, t), sD = smooth(V.tDr0, V.tDr1, t);
    // lähikäsi: penkki -> rinta -> pää (hankaus) -> rinta (harteille)
    let e = mixv(bench, chE, sC); e = mixv(e, [hE[0] + rub * hankE[0], hE[1] + rub * hankE[1], 170], sH); e = mixv(e, drE, sD);
    // kaukokäsi liittyy rintaan fermaatti_005:n jälkeen, sitten samaan tapaan
    let f = mixv(chT, [hT[0] - rub * hankE[0], hT[1] - rub * hankE[1], 190], sH); f = mixv(f, drT, sD);
    const wT = smooth(V.tFar0, V.tFar1, t);
    p.ikE = [e[0], e[1], e[2], reach]; p.kE = lerp(4, 2, smooth(V.tGrab - 0.25, V.tGrab + 0.05, t));
    p.ikT = [f[0], f[1], f[2], wT]; p.kT = lerp(0.3, 2, wT);
    return p;
  }

  // hahmon kulku: kävely laiturin päähän (vakionopeus + sileä hidastus, askel = matka) -> polvistuu, kauhoo, pesee kasvot, pudistaa päätä -> istuu, laulaa -> nousee,
  // kääntyy, kävelee penkille (sileä nopeus, askel = matka) -> pyyhe
  function heroTila(t0_, V) {
    const t = Math.max(t0_, V.tH);
    const yD = DECK - 2;
    if (t < V.tIstu1) {
      const N = V.N1(t), x = V.x0 + STEP * N;
      let pose = { ...kavely(0.5 * N), kaanto: 0.62, talvi: 0 };
      pose = sekoitaAsento(pose, polviPose(V, t), smooth(V.tArr - 0.15, V.tSurf, t));          // polvistuminen: kävely hidastuu perille, polvi laskeutuu pizz_ehdokas_003:ssa
      const e2 = smooth(V.tIstu0, V.tIstu1, t);
      if (e2 > 0) pose = sekoitaAsento(pose, sitPose(V, t), e2);
      return { x: lerp(x, XS, e2), y: yD, suunta: 1, pose };
    }
    if (t < V.tNousu0) return { x: XS, y: yD, suunta: 1, pose: sitPose(V, t) };
    if (t < V.tNousu1) {                                          // nousu: paino eteen, käsi tukee, jalat alle, ojentuu; kääntyminen kesken nousun
      const f = clamp((t - V.tNousu0) / (V.tNousu1 - V.tNousu0), 0, 1);
      const sit = sitPose(V, t), st = standPose(V, t);
      const g = smooth(0.35, 0.95, f), ey = smooth(0.15, 0.5, f), ex = smooth(0.36, 0.62, f), ez = smooth(0.15, 0.75, f);
      const a = 0.6 * smooth(0, 0.3, f) * (1 - smooth(0.4, 0.8, f));   // eteenkallistus
      const p = sekoitaAsento(sit, st, g); p.istuinLaji = 'ei';      // (merkkijonon sekoitus toi mättään näkyviin = 'haamu')
      p.lx = lerp(sit.lx, st.lx, smooth(0.3, 0.8, f)) + 0.45 * a;
      p.ly = lerp(sit.ly, st.ly, ez);
      p.s1 = lerp(sit.s1, st.s1, g) + 30 * a; p.s2 = lerp(sit.s2, st.s2, g) + 40 * a; p.kaula = lerp(sit.kaula, st.kaula, g) + 18 * a;
      const lift = 0.12 * Math.sin(Math.PI * ex);                  // jalat ovat jo kannella: vedetään alle (pieni nosto)
      p.jE = sit.jE.map((v, i) => lerp(v, st.jE[i], ex) + (i === 1 ? lift : 0) ); p.jT = sit.jT.map((v, i) => lerp(v, st.jT[i], ex) + (i === 1 ? lift * 0.8 : 0) );
      // lähikäsi tukee laiturin kanteen (kansi pysyy paikallaan: kämmenen y laskee kehon noustessa), irtoaa kun jalat ovat alla
      const tuki = [-0.2, SEAT + 0.08, 0, 1], rel = smooth(0.4, 0.62, f);
      p.ikE = mix4(mix4(sit.ikE, tuki, smooth(0, 0.3, f)), st.ikE, rel); p.kE = lerp(sit.kE, st.kE, rel);
            if (t < V.tTurn) return { x: V.xPaluu(t), y: yD, suunta: 1, pose: { ...p, kaanto: lerp(sit.kaanto, 0, smooth(V.tNousu0 + 0.05, V.tTurn, t)) } };   // kiertyy etuasentoon
      const w = smooth(V.tKaanto, V.tKaanto + 0.6, t);                // suunta vaihtuu etuasennossa (kaanto 0): ei peilausharppausta, ei haamua
      return { x: V.xPaluu(t), y: yD, suunta: -1, pose: { ...sekoitaAsento(p, { ...kavely(0.5 * V.Nb(t)), talvi: 0 }, w), kaanto: lerp(0, 0.62, smooth(V.tTurn, V.tNousu1, t)) } };
    }
    const N = V.Nb(t);
    const w = smooth(V.tKaanto, V.tKaanto + 0.6, t) * (1 - smooth(V.tB1 - 0.1, V.tB1 + 0.45, t));
    const st = standPose(V, t);
    return { x: V.xPaluu(t), y: yD, suunta: -1, pose: { ...sekoitaAsento(st, { ...kavely(0.5 * N), talvi: 0 }, w), kaanto: 0.62, ilme: st.ilme } };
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
      if (eW > 0) { zoom = lz(zoom, 1.5, eW); x = lerp(x, 935, eW); y = lerp(y, 590, eW); }
      const eF = smooth(V.tGrab - 1.2, V.tGrab + 2.4, t);                        // seuraa häntä penkille
      if (eF > 0) { zoom = lz(zoom, 2.3, eF); x = lerp(x, V.xe + 150, eF); y = lerp(y, 500, eF); }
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

  // pisara: lähtee tukasta (hiuspiste sillä hetkellä), putoaa painovoimalla niin, että osuu veteen täsmälleen cuen hetkellä
  function pisaraRata(V, tc) {
    const hiusPiste = (tt) => {
      const T = heroTila(tt, V) || heroTila(V.tRit + 0.3, V);
      const k = kehoK(T.x, T.y, T.suunta, T.pose);
      return piste(T, [k.N[0] + k.hu[0] * 0.7 + k.hf[0] * 0.3, k.N[1] + k.hu[1] * 0.7 + k.hf[1] * 0.3]);
    };
    const p0 = hiusPiste(tc - 0.25), pier = p0[0] < kX - 6, yw = pier ? DECK - 2 : VR + 6, tf = Math.sqrt(2 * Math.max(10, yw - p0[1]) / G_PX);
    const ts = tc - tf, sp = hiusPiste(ts), h = Math.max(6, yw - sp[1]);
    return { ts, x: pier ? sp[0] : Math.max(sp[0], kX + 12), y0: sp[1], h, tf: tc - ts, yw, pier };
  }

  function lahja(c, t, V, K) {    // penkki laiturin tyvellä: leipä ja pyyhe (hänen selkänsä takana alusta asti)
    const top = BENTOP, yb = top - 5;
    const pg = valoPaikalle(K, GX);
    K.heittoVarjo(c, { x: GX, y: DECK - 2, voima: 0.8, kehys: [GX - 60, top - 14, GX + 60, DECK - 2], leike: laituriMaa }, (b) => {   // penkin varjo laiturin kanteen (ei veteen), ennen penkkiä
      b.fillRect(GX - 52, top - 3, 104, 11); b.fillRect(GX - 42, top + 4, 6, DECK - 2 - top - 4); b.fillRect(GX + 36, top + 4, 6, DECK - 2 - top - 4);
      b.beginPath(); b.ellipse(GX - 16, yb - 6, 22, 11, 0, Math.PI, 0); b.lineTo(GX + 6, yb + 2); b.lineTo(GX - 38, yb + 2); b.closePath(); b.fill();
    });
    pg();
    c.fillStyle = P.tolppa; c.fillRect(GX - 42, top + 4, 6, DECK - 2 - top - 4); c.fillRect(GX + 36, top + 4, 6, DECK - 2 - top - 4);
    c.fillRect(GX - 42, DECK - 2 - 0.7 * H, 84, 4);
    c.fillStyle = P.sivu; c.fillRect(GX - 52, top, 104, 8); c.fillStyle = P.kansi; c.fillRect(GX - 52, top - 3, 104, 5); c.fillStyle = P.kansiV; c.fillRect(GX - 52, top + 4, 104, 2);
    // leipä (ruis): kupera ellipsi, kolme viiltoa
    const bx = GX - 16;
    c.fillStyle = '#5E3F23'; c.beginPath(); c.ellipse(bx, yb - 6, 22, 11, 0, Math.PI, 0); c.lineTo(bx + 22, yb + 2); c.lineTo(bx - 22, yb + 2); c.closePath(); c.fill();
    c.fillStyle = '#8D6137'; c.beginPath(); c.ellipse(bx - 4, yb - 8, 18, 7, 0, Math.PI, 0); c.fill();
    c.strokeStyle = '#4A2F19'; c.lineWidth = 1.6; for (let i = -1; i <= 1; i++) { c.beginPath(); c.moveTo(bx + i * 9 - 3, yb - 14); c.lineTo(bx + i * 9 + 3, yb - 2); c.stroke(); }
  }
  function pyyheKasa(c, x, y) {   // taiteltu pyyhe penkillä: kolme kerrosta, sininen reunajuova, pää roikkuu penkin reunan yli (painovoima, laskos)
    const yt = y, xr = GX + 52;     // y = penkin pinta
    c.save();
    c.fillStyle = '#B9B39B'; c.beginPath(); c.moveTo(x - 20, yt); c.lineTo(xr, yt); c.quadraticCurveTo(xr + 7, yt + 2, xr + 6, yt + 16); c.quadraticCurveTo(xr + 2, yt + 22, xr - 3, yt + 20); c.lineTo(xr - 4, yt + 6); c.lineTo(x - 20, yt + 2); c.closePath(); c.fill();
    c.fillStyle = '#EDE6D2'; c.fillRect(x - 20, yt - 5, xr - x + 20, 5);
    c.fillStyle = '#E2DAC3'; c.fillRect(x - 17, yt - 9, xr - x + 12, 4);
    c.fillStyle = '#F4EEDC'; c.fillRect(x - 14, yt - 12, xr - x + 4, 3);
    c.fillStyle = '#3F6AA6'; c.fillRect(x - 20, yt - 4, xr - x + 20, 2.2); c.fillRect(xr - 6, yt + 6, 11, 2.2);
    c.restore();
  }

  // pyyhe kädessä / päässä / harteilla: kangas, jonka muoto seuraa käsiä (roikkuu painon mukaan), muuttuu päälle vedettäväksi ja lopuksi harteille.
  // Kolme avainmuotoa 12 pisteellä: HB (käsistä roikkuva), CAP (pään päällä), STOLE (harteilla); morffaus cue-aikojen mukaan.
  const HB_HEM = [6, 7, 8, 9, 10];
  const PEILI_E = 1;
  // pään päällä: tukan päällä ja niskaan (otsa ja silmät vapaina); harteilla: niskan ympäri, kaksi päätä rinnan edessä
  const CAPQ = [[0.38, 0.88], [0.3, 1.12], [0.0, 1.25], [-0.4, 1.2], [-0.72, 0.9], [-0.85, 0.3], [-0.88, -0.55], [-0.7, -0.78], [-0.5, -0.82], [-0.32, -0.7], [-0.28, -0.3], [-0.2, 0.35]];
  const STOQ = [[-0.55, 0.05], [-0.25, 0.28], [0.15, 0.3], [0.5, 0.1], [0.72, -0.7], [0.82, -1.5], [0.86, -2.2], [0.7, -2.3], [0.55, -2.25], [0.42, -2.3], [0.3, -2.2], [0.12, -0.3]];
  const STO2 = [[0.42, 0.02], [0.7, -0.5], [0.95, -1.5], [1.0, -2.0], [0.84, -2.1], [0.66, -2.05], [0.52, -1.4]];   // toinen pää (kaukopuoli), kasvaa niskasta
  // käsi (kehon värit, ääriviiva): kämmen + neljä sormea + peukalo; d = sormien suunta (px)
  function piirraKasi(c, G, d, spread) {
    const n = [-d[1], d[0]], iho = KEHOVARIT.iho, rot = (v, a) => [v[0] * Math.cos(a) - v[1] * Math.sin(a), v[0] * Math.sin(a) + v[1] * Math.cos(a)];
    const seg = [];
    seg.push([G[0] - d[0] * 0.14 * H, G[1] - d[1] * 0.14 * H, G[0] + d[0] * 0.13 * H, G[1] + d[1] * 0.13 * H, 0.34 * H]);
    for (let i = -1.5; i <= 1.5; i += 1) {
      const b0 = [G[0] + d[0] * 0.1 * H + n[0] * i * 0.085 * H, G[1] + d[1] * 0.1 * H + n[1] * i * 0.085 * H], dv = rot(d, i * spread), L = (0.3 - 0.03 * Math.abs(i - 0.2)) * H;
      seg.push([b0[0], b0[1], b0[0] + dv[0] * L, b0[1] + dv[1] * L, 0.075 * H]);
    }
    const tb = [G[0] + n[0] * 0.15 * H, G[1] + n[1] * 0.15 * H], tv = rot(d, 1.0);
    seg.push([tb[0], tb[1], tb[0] + tv[0] * 0.22 * H, tb[1] + tv[1] * 0.22 * H, 0.08 * H]);
    c.save(); c.lineCap = 'round';
    for (const [col, ex] of [['rgba(60,40,30,0.9)', 0.035 * H], [iho, 0]]) { c.strokeStyle = col; for (const [x0, y0, x1, y1, w] of seg) { c.lineWidth = w + ex; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke(); } }
    c.restore();
  }
  function pyyheKangas(c, T, V, t, tuuli) {
    const k = kehoK(T.x, T.y, T.suunta, T.pose);
    const fist = (kk) => piste(T, [kk.W[0] + kk.hx[0] * 0.25, kk.W[1] + kk.hx[1] * 0.25]);
    const dir = (kk) => { const dx = T.suunta * kk.hx[0], dy = -kk.hx[1], l = Math.hypot(dx, dy) || 1; return [dx / l, dy / l]; };
    const G1 = fist(k.kE), G2r = fist(k.kT);
    const wFar = smooth(V.tFar0, V.tFar1, t), sg = T.suunta;
    const G2 = [lerp(G1[0] - sg * 0.55 * H, G2r[0], wFar), lerp(G1[1] + 0.1 * H, G2r[1], wFar)];
    // painon viive: kangas jää käden liikkeestä jälkeen
    const Tp = heroTila(t - 0.16, V), kp = kehoK(Tp.x, Tp.y, Tp.suunta, Tp.pose), G1p = piste(Tp, [kp.kE.W[0] + kp.kE.hx[0] * 0.25, kp.kE.W[1] + kp.kE.hx[1] * 0.25]);
    const sw = clamp((G1p[0] - G1[0]) * 1.4, -0.7 * H, 0.7 * H) + 0.1 * H * tuuli;
    const rub = V.rubAmp(t), ph = V.rubPh(t);
    const L = 2.5 * H, mid = [(G1[0] + G2[0]) / 2, (G1[1] + G2[1]) / 2], wd = Math.hypot(G2[0] - G1[0], G2[1] - G1[1]);
    let ax = (G2[0] - G1[0]), ay = (G2[1] - G1[1]); const al = Math.hypot(ax, ay) || 1; ax /= al; ay /= al;
    const hw = Math.max(wd / 2, 0.62 * H), BL = [mid[0] - ax * hw + sw, mid[1] - ay * hw + L], BR = [mid[0] + ax * hw + sw, mid[1] + ay * hw + L];
    const wave = (u) => (0.05 * H + 0.1 * H * rub) * Math.sin(2 * Math.PI * u * 1.3 + ph * 0.6 + 1.7);
    const sag = 0.14 * wd, top = (u) => [lerp(G1[0], G2[0], u), lerp(G1[1], G2[1], u) + sag * Math.sin(Math.PI * u)];
    const HB = [G1, top(0.25), top(0.5), top(0.75), G2, [lerp(G2[0], BR[0], 0.5) + 0.04 * H, lerp(G2[1], BR[1], 0.5)], BR,
      ...[0.25, 0.5, 0.75].map((u) => [lerp(BR[0], BL[0], u), lerp(BR[1], BL[1], u) + wave(u)]), BL, [lerp(G1[0], BL[0], 0.5) - 0.04 * H, lerp(G1[1], BL[1], 0.5)]];
    const nk = k.N, hf = k.hf, hu = k.hu, rb = 0.1 * rub * Math.sin(ph);
    const CAP = CAPQ.map(([f, u]) => piste(T, [nk[0] + hf[0] * (f + rb) + hu[0] * u, nk[1] + hf[1] * (f + rb) + hu[1] * u]));
    for (let i = 5; i <= 10; i++) { const m = (i - 4) / 6; CAP[i][0] += (0.5 * sw + 0.1 * H * rub * Math.sin(ph * 0.8 + i)) * m; CAP[i][1] += 0.05 * H * rub * Math.cos(ph * 0.8 + i) * m; }
    const STO = STOQ.map(([x, y]) => piste(T, [nk[0] + x, nk[1] + y]));
    const wCap = smooth(V.tUp0 + 0.3, V.tF6, t), wSt = smooth(V.tDr0 + 0.2, V.tDr1, t);
    const mix2 = (A, B, w) => A.map((p, i) => [lerp(p[0], B[i][0], w), lerp(p[1], B[i][1], w)]);
    const poly = mix2(mix2(HB, CAP, wCap), STO, wSt);
    for (let i = 5; i <= 10; i++) poly[i][0] += (0.5 * sw + 0.03 * H * tuuli) * wSt * (i - 4) / 6;     // helmat heiluvat painon mukaan
    const sm = (P) => { const n = P.length, md = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; c.beginPath(); const m0 = md(P[n - 1], P[0]); c.moveTo(m0[0], m0[1]); for (let i = 0; i < n; i++) { const m1 = md(P[i], P[(i + 1) % n]); c.quadraticCurveTo(P[i][0], P[i][1], m1[0], m1[1]); } c.closePath(); };
    const kangasPala = (P, hem, folds) => {
      const yMin = Math.min(...P.map((q) => q[1])), yMax = Math.max(...P.map((q) => q[1]));
      c.save();
      const gr = c.createLinearGradient(0, yMin, 0, yMax); gr.addColorStop(0, '#F4EEDC'); gr.addColorStop(1, '#CFC7AF');
      sm(P); c.fillStyle = gr; c.fill(); c.lineWidth = 1.6; c.strokeStyle = 'rgba(70,62,48,0.8)'; c.stroke();
      c.save(); sm(P); c.clip();
      c.strokeStyle = 'rgba(120,110,88,0.35)'; c.lineWidth = 2;
      for (const [a, b] of folds) { c.beginPath(); c.moveTo(a[0], a[1]); c.quadraticCurveTo((a[0] + b[0]) / 2 + 4, (a[1] + b[1]) / 2, b[0], b[1]); c.stroke(); }
      const cx0 = P.reduce((s0, q) => s0 + q[0], 0) / P.length, cy0 = P.reduce((s0, q) => s0 + q[1], 0) / P.length;
      for (const [ins, lw] of [[0.1, 0.2 * H], [0.28, 0.07 * H]]) {
        c.strokeStyle = '#3F6AA6'; c.lineWidth = lw; c.beginPath();
        hem.forEach((i, n) => { const q = P[i], r = [lerp(q[0], cx0, ins), lerp(q[1], cy0, ins)]; if (n) c.lineTo(r[0], r[1]); else c.moveTo(r[0], r[1]); }); c.stroke();
      }
      c.restore(); c.restore();
    };
    // toinen pää (harteilla): kasvaa niskasta, piirretään ensin (taakse)
    if (wSt > 0.01) {
      const n0 = piste(T, [nk[0] + STO2[0][0], nk[1] + STO2[0][1]]);
      const P2 = STO2.map(([x, y], i) => { const q = piste(T, [nk[0] + x, nk[1] + y]); const r = [lerp(n0[0], q[0], wSt), lerp(n0[1], q[1], wSt)]; if (i >= 3) r[0] += (0.5 * sw + 0.03 * H * tuuli) * wSt * 0.8; return r; });
      kangasPala(P2, [3, 4, 5], [[P2[0], P2[3]], [P2[1], P2[4]]]);
    }
    const folds = [0.25, 0.5, 0.75].map((u) => [[lerp(poly[0][0], poly[4][0], u), lerp(poly[0][1], poly[4][1], u)], [lerp(poly[10][0], poly[6][0], u), lerp(poly[10][1], poly[6][1], u)]]);
    kangasPala(poly, HB_HEM, folds);
    // kädet kankaan päällä (kämmen ja sormet)
    // kädet kankaan päällä: hahmon oma käsi (keho.js), ote; peukalot vastakkaisilla puolilla (P39)
    const ranne = (kk) => piste(T, [kk.W[0], kk.W[1]]);
    kehoKasi(c, { ranne: ranne(k.kE), suunta: dir(k.kE), H, peili: PEILI_E * sg, ote: 0.8 });
    if (wFar > 0.5) kehoKasi(c, { ranne: ranne(k.kT), suunta: dir(k.kT), H, peili: -PEILI_E * sg, ote: 0.8 });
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
        const bx0 = XS - 2.45 * H, bx1 = XS + 0.2 * H, by = DECK - 2 - SEAT * H;
        const pb = valoPaikalle(K, XS);
        K.heittoVarjo(c, { x: XS, y: DECK - 2, voima: 0.8, kehys: [bx0 - 10, by - 6, bx1 + 10, DECK - 2], leike: laituriMaa }, (b) => { b.fillRect(bx0, by, bx1 - bx0, 9); b.fillRect(bx0 + 8, by + 6, 7, DECK - 2 - by - 6); b.fillRect(bx1 - 15, by + 6, 7, DECK - 2 - by - 6); });
        pb();
        c.fillStyle = P.tolppa; c.fillRect(bx0 + 8, by + 6, 7, DECK - 2 - by - 6); c.fillRect(bx1 - 15, by + 6, 7, DECK - 2 - by - 6); c.fillRect(bx0 + 8, DECK - 2 - 0.55 * H, bx1 - bx0 - 16, 4);
        c.fillStyle = P.sivu; c.fillRect(bx0, by + 2, bx1 - bx0, 8); c.fillStyle = P.kansi; c.fillRect(bx0, by, bx1 - bx0, 5); c.fillStyle = P.kansiV; c.fillRect(bx0, by + 5, bx1 - bx0, 2);
        lahja(c, t, V, K);
        if (t < V.tGrab - 0.02) pyyheKasa(c, GX + 12, BENTOP - 3);
      }
    });
    K.taso(1, (c) => {
      c.save();
      if (W) K.hahmo(c, { x: FIG.x, y: YF, korkeus: FIG.h, suunta: 1, asento: asento(t, V), tuuli: 0.06 + 0.12 * amp, tuuliHelma: 0.05, tuuliTukka: 0.08 + 0.1 * amp, varjoAlfa: 0 });
      else if (T) {
        const kuiva = 1 - 0.85 * V.markaa(t);
        // heittovarjo laiturin kanteen (maa = kannen pinta, myös istuessa; jalat reunan yli eivät heitä varjoa kanteen); ei kontaktikiekkoa veden päälle
        const ph = valoPaikalle(K, T.x);   // hahmon valo ja varjo auringon paikasta hänen x:llään (kävellessä jatkuva)
        K.heittoVarjo(c, { x: T.x, y: DECK - 2, kehys: [T.x - 330, DECK - 2 - 1.4 * FIG.h, T.x + 330, DECK - 2 + 4 * H], leike: laituriMaa }, (b) => piirraKeho(b, { x: T.x, y: T.y, korkeus: FIG.h, suunta: T.suunta, asento: T.pose, tuuli: 0, maa: false, talvi: 0, siluetti: '#000' }));
        K.hahmo(c, { x: T.x, y: T.y, korkeus: FIG.h, suunta: T.suunta, asento: T.pose, tuuli: 0.06 + 0.12 * amp, tuuliHelma: 0.05, tuuliTukka: (0.04 + 0.1 * amp) * (0.15 + 0.85 * kuiva) + 0.22 * smooth(V.tUp0, V.tDr0, t), varjoAlfa: 0, kontakti: clamp(1 - (T.y - (DECK - 2)) / 8, 0, 1) });
        ph();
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
        V.pisarat.forEach((tc) => {
          const u = t - tc, yy = VR + 6;
          if (t > tc - 1.0 && t < tc) {
            const R = pisaraRata(V, tc), dt = t - R.ts;
            if (dt > 0) {
              const e = Math.min(1, dt / R.tf), y = R.y0 + (R.yw - R.y0) * e * e;       // vakiokiihtyvyys (painovoima), osuu cuen hetkellä
              c.fillStyle = P.pisara; c.beginPath(); c.ellipse(R.x, y, 2.2, 3.4 + 4 * e, 0, 0, 7); c.fill();
            }
          }
          if (u > 0 && u < 2.4) {
            const R = pisaraRata(V, tc);
            if (!R.pier) rengas(c, R.x, yy + 4 * ((Math.round(tc * 10)) % 3), u);
            else if (u < 0.5) { c.fillStyle = P.pisara; c.globalAlpha = 1 - u / 0.5; for (const d of [-1, 1]) c.fillRect(R.x + d * (3 + 14 * u) - 1, R.yw - 2 - 14 * u * (1 - u), 2, 2.4); c.globalAlpha = 1; }
          }
        });
        // valuva vesi: kämmenistä (kauhaisun nosto), leuasta (pesun aikana ja sen jälkeen); kaikki putoavat suoraan alas painovoimalla (g) laiturille tai veteen
        const lahdePiste = (T0, k0, lahde) => {
          if (lahde === 'kasi') { const kk = k0.kE; return piste(T0, [kk.W[0] + kk.hx[0] * 0.3, kk.W[1] + kk.hx[1] * 0.3 - 0.15]); }
          if (lahde === 'leuka') return piste(T0, [k0.N[0] + k0.hf[0] * 0.3 + k0.hu[0] * 0.1, k0.N[1] + k0.hf[1] * 0.3 + k0.hu[1] * 0.1]);
          return piste(T0, [k0.N[0] + k0.hu[0] * 0.75 + k0.hf[0] * 0.05, k0.N[1] + k0.hu[1] * 0.75 + k0.hf[1] * 0.05]);
        };
        for (const r of V.tipat) {
          const u = t - r.t; if (u < 0 || u > 1.2) continue;
          const T0 = heroTila(r.t, V), k0 = kehoK(T0.x, T0.y, T0.suunta, T0.pose), o = lahdePiste(T0, k0, r.lahde);
          const gy = o[0] > kX ? VR + 6 : DECK - 2, y = o[1] + 0.5 * G_PX * u * u;
          if (y > gy) { const v = u - Math.sqrt(2 * Math.max(gy - o[1], 1) / G_PX); if (v > 0 && v < 0.35 && gy === DECK - 2) { c.fillStyle = P.pisara; c.globalAlpha = 0.8 * (1 - v / 0.35); for (const d of [-1, 1]) c.fillRect(o[0] + d * (2 + 20 * v) - 1, gy - 2 - 9 * v * (1 - v / 0.35), 2, 2.4); c.globalAlpha = 1; } continue; }
          c.fillStyle = P.pisara; c.globalAlpha = 0.9; c.beginPath(); c.ellipse(o[0] + 3 * u, y, 2, 2.6 + 0.004 * G_PX * u, 0, 0, 7); c.fill(); c.globalAlpha = 1;
        }
        // päänpudistus (jousiaksentti tPud): pisarat lentävät tukasta sivuille ja putoavat
        for (const r of V.roiskeet) {
          const u = t - r.t; if (u < 0 || u > 1.3) continue;
          const T0 = heroTila(r.t, V), k0 = kehoK(T0.x, T0.y, T0.suunta, T0.pose), o = lahdePiste(T0, k0, 'tukka');
          for (let i = 0; i < 10; i++) {
            const hx = hash(i * 3.1 + r.t), hy = hash(i * 7.7 + r.t * 1.7);
            const vx = (hx - 0.5) * 520, vy = -(40 + 220 * hy) * 0.7;
            const x = o[0] + vx * u, y = o[1] + vy * u + 0.5 * G_PX * u * u, gy = x > kX ? VR + 6 : DECK - 2;
            if (y > gy) continue;
            c.fillStyle = P.pisara; c.globalAlpha = 0.9; c.beginPath(); c.ellipse(x, y, 2, 2.6 + 0.004 * Math.abs(vy + G_PX * u), 0, 0, 7); c.fill(); c.globalAlpha = 1;
          }
        }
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
    // pyyhe kädessä, päässä ja harteilla (fermaatti_005 -> kohtauksen loppu)
    if (!W && T && t >= V.tGrab - 0.02) K.taso(1, (c) => pyyheKangas(c, T, V, t, tuuliK(0.3)));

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
    valmistele: (S) => { const V = valmistele(S); if (!W) V.ulotu = ulottu(V); return V; }, kamera, piirra,
  });
  return { ...kortti, alusta: async (S) => { if (!W) await lataaKanavat(); kortti.alusta(S); } };
}

const kortti = teeSauna({
  id: 'k05', otsikko: 'Savusauna · elokuun ilta', talvi: 0, paletti: PALETIT.kesa, vesiraja: 700,
  alku: 't02', loppu: 't03', sisaan: 'cresc_aalto_009', lahi: 'dim_aalto_008',
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
