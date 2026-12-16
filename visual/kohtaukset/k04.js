// k04 "Pohjoiseen · elokuu" (siirtyma1 – t02, siirtymä), versio 3 (käsikirjoitus v3 K04). Miljöö, värit ja hahmon perusanimaatio ennallaan.
// Hän istuu ikkunassa ja ottaa kortin esiin, KÄÄNTÄÄ SEN ("6.12." takana), nukahtaa (pää painuu lasia kohti, kortti valuu alas),
// vastaantuleva juna lyö ohi (aksentti_A_004): hän säpsähtää ja NAPPAA kortin; jarrut; hän nousee, kävelee ovelle ja astuu yksin
// pienen aseman laiturille, jossa vain heinä ja sähkölanka värisevät (tremolo). Ei reunusta.
// Käyttö: visual/index.html?kohtaus=k04
//
// ANKKURITAULUKKO (cue-kortti runs/kortit/K04.md)
// Viisi musiikkikerrosta (käsikirjoitus 3.4):
//   1 PULSSI/RYTMI | iskut (S.ev.iskut) | kiskonsaumat: sauma on etutelin alla joka iskulla (paikka = ajettu matka, X_k = d(t_k)); vaunun keinahdus
//     (olat/pää) per isku * vauhti (ennen 0.05 s, jälkeen 0.28 s, kosini) | tahdin_alut: kortin käännös alkaa tahdin_alut-iskusta (79.2, sama hetki kuin
//     soitinryhmat-rytmin_vaihto kaksijako->nelijako) ja päättyy seuraavaan; kortti taskuun tahdin_alut-iskuun; katse ylös tahdin_alut; nojaus eteen tahdin_alut
//   2 MELODIA | (ei erillistä kuvaa: sillan aikana melodia on jousten sisällä) | katse seuraa kortin kuvaa (TOIMINNOT.kortti katseY)
//   3 BASSO/URKUPISTE = maa | matala_pois_001 (maailma alkaa liukua), pudotus_001/dim_aalto_007 (maa hiljenee) | maiseman vauhti = orkesteri_aanekkyys voimana
//   4 SOITIN | jouset = maisema juoksee kerroksina (vieritys S.voima(orkesteri_aanekkyys)); tremolo = heinä ja sähkölanka (ohjaus-kanava 'tremolo',
//     S.pehmea 0.15/0.8, vaihe S.voima-integraali, alkaa dim_aalto_007). HUOM soitin-kanavia (soitin.f32) ei ole S:ssä: data.js lataa vain ohjauksen.
//   5 PIDETYT/SISÄÄNTULOT | pitkat (Es4 77.5-80.6 pitää kortin katseen), fermaatti 89.58 (K05) | pitkä Cis5 84.4-86.7: katse ikkunasta
//   näkyvä asia / liike                               | cue / kanava                                   | aikavakio
//   kamera ulkoa ikkunaan (puolikuva)                 | matala_pois_001 .. aksentti_B_028              | smoothstep avainten välillä
//   junan vauhti -> kaikkien kerrosten vieritys       | S.voima((0.45 + orkesteri_aanekkyys) * (1 - ritardando_002)) | massa 2, kitka 1.1
//   otto: käsi povitaskulle, kortti käteen (TOIMINNOT.korttiTaskuun 1->0) | aksentti_B_027 -> aksentti_B_028 (huippu cuessa) | smoothstep 2.45 s
//   kortti pienenä kädessä, puolikuva (ei POV)         | aksentti_B_029 .. cresc_aalto_008              | kamera zoom 5.6
//   kortin KÄÄNTÖ: korttiKierto 0 -> 180 astetta (keho.js) | tahdin_alut >= B_029+0.5 .. seuraava tahdin_alut | smoothstep
//   pää painuu lasia kohti, silmät kiinni, kortti valuu | cresc_aalto_008.alku .. aksentti_A_004 - 0.3    | smoothstep
//   vastaantuleva juna ikkunan takana                 | aksentti_A_004                                 | etureuna ikkunan reunassa täsmälleen cuessa; ohitus 0.8 s ennen .. 2.6 s jälkeen (1800 px/s)
//   vastaantulevan junan valot pyyhkivät hänen yli    | aksentti_A_004 (sama sijainti kuin kirkkaat ikkunat taustalla) | kuten juna
//   säpsähdys: pää ylös, silmät auki, käsi nappaa kortin | aksentti_A_004 (ennakoi ennen 0.12, jälkeen 0.8) | uni päättyy a4-0.12..a4+0.05
//   pano: kortti povitaskuun (TOIMINNOT.korttiTaskuun 0->1) | aksentti_A_004 + 0.5 .. tahdin_alut >= A_004+1.7 (85.04; kesto 1.44 s) | smoothstep
//   katse ylös ikkunaan                               | tahdin_alut (kortti taskussa) +0.7 s           | smoothstep
//   jarrut: vauhti -> 0                               | ritardando_002 (alku..loppu)                   |
//   nojaa eteen                                       | tahdin_alut >= korkea_isku_ehdokas_004 - 1.6 .. korkea_isku_ehdokas_004 | smoothstep
//   nousu (kääntyminen kaanto-parametrilla), kävely ovelle ja laiturille samalla nopeudella (smoothstep-ramppi 0.5 s + vakio, askel = matka, ~2 askelta/s) | nousu päättyy korkea_isku_ehdokas_004:ään, kävely alkaa -0.25 s, ovi dim_aalto_007.alku +0.2 |
//   laaja laiturikuva: hän yksin laiturilla           | korkea_isku_ehdokas_004 .. dim_aalto_007        | kamera vetäytyy
//   juna lähtee liikkeelle                            | dim_aalto_007.alku (voima, ei vielä pois ruudusta: K04 päättyy pudotus_001:een) | massa 2, kitka 1.1
//   sähkölanka värisee, heinä värisee                 | tremolo-kanava * dim_aalto_007.alku .. +0.6    | S.pehmea 0.15 / 0.8; vaihe-integraali
//   pylväät ohi etualalla (lähin kerros)              | sama vieritys, syvyys 0.45                     |
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { TOIMINNOT, ASENNOT, kavely, sekoitaAsento } from '../keho.js';
import { ILMEET, sekoita as sekoitaIlme } from '../hahmo.js';
import { korttiKuvaKehoon } from './kortti_esine.js';

const HOR = 520, VR = 800;
const KH = 230, H = KH / 7.5;
const WX = 1010;                                   // hänen ikkunansa keskikohta (viitetaso)
const VAUNU = { l: 760, rako: 34, ala: VR - 46, yla: VR - 300, ik: { w: 124, h: 112, y: VR - 254, vali: 152 } };
const OVI = WX - 2.5 * VAUNU.ik.vali - 40 + VAUNU.l - 96 + 31;   // oven keskikohta (vaunun 0 ovi)
const LAHTO = 3.0;                                 // lähtövoima dim_aalto_007:stä (massa 2, kitka 1.1)
const VASTA_V = 1800;                              // vastaantulevan junan nopeus (taso 1.15, px/s)
const SPD = 820;                                   // px / vauhtiyksikkö viitetasolla
const LAITURI_D = 0.9, ASEMA_D = 1.8;
const STEP_K = 2.2 * H;                            // yksi askel (kavely()-sykli = kaksi askelta)

const P = {   // iltarusko ilman punaista: violetti, okra, kulta; juna harmaanvihreä; maisema oliivi ja kuusi
  tausta: '#1F1D2A',
  taivas: ['#6F6A8F', '#B8939A', '#E3B57E', '#F2D08E'], aurinko: '#FFF0C8', keha: ['#F6DDA2', '#EBC07F'],
  pilvi: '#E9C08E', pilviV: '#A98D93',
  kauko: '#7F7590', kaukoV: '#B59A98', pelto: '#9A8E55', peltoV: '#6F6A45', metsa: '#2D3A36', metsaValo: '#6E7A4F', jarvi: '#8E93AE',
  koivu: '#ECE4D6', koivuV: '#A9A096', laikku: '#2A2A2E', lehti: '#4E5A3A', lehtiValo: '#A39A5A',
  juna: '#5D6C69', junaV: '#3E4A48', junaValo: '#7F908B', raita: '#C7A35A', ikkunaK: '#262E2D', sisa: 'rgba(60,50,40,0.55)',
  vastaJuna: '#6A6F78', vastaIk: '#E6C989',
  silta: '#3E4246', siltaV: '#2A2D30', joki: '#7F86A6', rinne: '#4C5446', penger: '#5A574C',
  laituri: '#9B968A', laituriV: '#6A665E', asema: '#C9A060', asemaV: '#946F3E', asemaKatto: '#3F4045', valkoinen: '#EDE7DA',
  pylvas: '#22252A', hamara: 'rgba(28,32,58,1)',
};

function valmistele(S) {
  const c = (id) => S.cue(id);
  const ta = (id) => { const q = c(id); return q.t ?? q.alku; };
  const tA = S.aikaAnkkurista('siirtyma1'), tL = S.aikaAnkkurista('t02');
  const rit = c('ritardando_002'), dim7 = c('dim_aalto_007').alku;
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const juna = S.voima((t) => ((0.45 + A(t)) * (1 - smooth(rit.alku, rit.loppu - 0.6, t)) + LAHTO * smooth(dim7, dim7 + 1.2, t)) * (t < tA - 5 ? 0 : 1), { massa: 2, kitka: 1.1 });
  const tre = S.pehmea('tremolo', 0.15, 0.8);
  const tahdit = S.ev.tahdin_alut;
  const V = {
    tA, tL, rit, juna, tre, sis: c('matala_pois_001').t, b27: ta('aksentti_B_027'), b28: ta('aksentti_B_028'), b29: ta('aksentti_B_029'), c8: c('cresc_aalto_008').alku,
    a4: ta('aksentti_A_004'), kis: ta('korkea_isku_ehdokas_004'), dim7,
    tuuliV: S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 }),
    varina: S.voima((t) => 0.3 + tre(t), { massa: 1, kitka: 0.6 }),
    iskutL: S.ev.iskut.filter((x) => x >= tA - 1 && x <= tL + 1),
  };
  V.b28L = [V.b28];
  V.flip0 = tahdit.find((x) => x >= V.b29 + 0.5); V.flip1 = tahdit.find((x) => x > V.flip0 + 0.5);
  V.tasku = tahdit.find((x) => x >= V.a4 + 1.0);
  // kortti taskuun (TOIMINNOT.korttiTaskuun 0->1): a4 + 0.5 .. ensimmäinen tahdin_alut, jolloin kesto on vähintään 1.2 s
  V.panoA = V.a4 + 0.5; V.panoB = tahdit.find((x) => x >= V.panoA + 1.2);
  V.nojaa0 = Math.min(tahdit.find((x) => x >= V.kis - 1.6), V.kis - 1.7);
  // nousu ja kävely: nousu päättyy cueen kis, kävely alkaa 0.25 s ennen sitä; ovi (laiturille astuminen) = dim_aalto_007.alku + 0.2; nopeus sileä ramppi + vakio
  V.tUp0 = V.kis - 1.4; V.tUp1 = V.kis - 0.4; V.tFl = V.kis - 0.95; V.tW0 = V.kis - 0.5; V.tDoor = V.dim7 - 0.1; V.rW = 0.5;
  V.x0 = WX + 0.6 * H; V.v0 = (OVI - V.x0) / ((V.tDoor - V.tW0) - V.rW / 2);          // px/s (vakionopeus ramppin jälkeen)
  V.matka = (t) => { const u = t - V.tW0, r = V.rW; if (u <= 0) return 0; return V.v0 * (u >= r ? u - r / 2 : u * u * u / (r * r) - u * u * u * u / (2 * r * r * r)); };
  V.d0 = juna.paikka(tA); V.dL = juna.paikka(dim7);        // dL: paikka kun juna on pysähtynyt (asema ja laituri ankkuroituvat siihen)
  V.avaimet = [
    [tA, 960, 540, 1], [V.sis, 960, 540, 1], [V.b28, WX - 6, VR - 196, 5.6],
    [V.b29, WX - 6, VR - 196, 5.6], [V.c8, WX - 6, VR - 198, 5.7], [V.a4, WX + 10, VR - 196, 5.8],
    [V.kis, WX + 20, VR - 196, 6.0], [V.dim7, 1090, 640, 1.55], [tL, 1095, 645, 1.5],
  ];
  return V;
}

function kamera(t, S, V) {
  const a = V.avaimet;
  let i = 0; while (i + 1 < a.length && a[i + 1][0] <= t) i++;
  const p = a[i], q = a[Math.min(i + 1, a.length - 1)];
  const e = q === p ? 0 : smooth(p[0], q[0], t);
  return { x: lerp(p[1], q[1], e), y: lerp(p[2], q[2], e), zoom: Math.exp(lerp(Math.log(p[3]), Math.log(q[3]), e)), kehys: 0 };
}

// kortti hahmon kädessä: etupuoli (kaydyt 1-2, seuraava ruutu 3) ja takapuoli ("6.12."); käännös = leveys cos(phi), takapuoli oikein päin
// kortti hahmon kädessä: etupuoli (kaydyt 1-2, seuraava ruutu 3); käännös = keho.js:n korttiKierto (koko kortti kääntyy pystyakselin ympäri, takapuoli keho.js:stä)
const KORTTI_ETU = korttiKuvaKehoon({ kaydyt: [1, 2], valittu: 3 });

// sähkölanka: riippuva käyrä + poikittaisvärinä (perusmuoto + toinen harmoninen), ph = vaihe, amp = px
function lanka(c, xa, ya, xb, yb, sag, amp, ph) {
  for (const [vari, dy, lw] of [[P.pylvas, 0, 2.6], ['rgba(170,160,200,0.55)', -2, 1.1]]) {
    c.strokeStyle = vari; c.lineWidth = lw; c.beginPath();
    for (let i = 0; i <= 48; i++) {
      const u = i / 48, y = lerp(ya, yb, u) + sag * 4 * u * (1 - u) + dy + amp * (Math.sin(Math.PI * u) * Math.sin(ph) + 0.45 * Math.sin(2 * Math.PI * u) * Math.sin(1.7 * ph + 1.3));
      if (i) c.lineTo(lerp(xa, xb, u), y); else c.moveTo(lerp(xa, xb, u), y);
    }
    c.stroke();
  }
}

function piirra(K, t, S, V) {
  const d = V.juna.paikka(t) - V.d0, dL = V.dL - V.d0;          // kuljettu matka
  const pohj = clamp(d / Math.max(dL, 1e-6), 0, 1);               // pohjoiseen: 0 .. 1
  const siirto = (D) => -d * SPD / D;                              // kerroksen vieritys
  const wrap = (x, per) => ((x % per) + per) % per;
  const yS = (D) => K.horisontti + (K.vesiraja - K.horisontti) / D;
  const tuuli = clamp(V.tuuliV.paikka(t), -1, 1);
  const vastaX0 = (u) => 1100 - u * VASTA_V;   // junan etureuna on hänen ikkunansa oikeassa reunassa täsmälleen aksentti_A_004:ssä
  const vib = smooth(V.dim7, V.dim7 + 0.6, t) * (0.6 + 0.8 * V.tre(t)), fv = V.varina.paikka(t) * 9;   // tremolo: amplitudi ja vaihe (kanava-integraali)

  K.taso(40, (c) => {
    K.taivas(c, { kaistat: [{ y: 0, vari: P.taivas[0] }, { y: 170, vari: P.taivas[1] }, { y: 330, vari: P.taivas[2] }, { y: 440, vari: P.taivas[3] }] });
    K.pilvi(c, { x: 1350, y: 150, l: 620, k: 38, siemen: 6, vari: P.pilvi, varjo: P.pilviV });
    K.pilvi(c, { x: 360, y: 250, l: 360, k: 26, siemen: 2, vari: P.pilvi, varjo: P.pilviV });
  });
  K.taso(30, (c) => K.kiekko(c, { x: 480 - 60 * pohj, y: 505 + 25 * pohj, r: 44, vari: P.aurinko, kehat: [{ r: 2, vari: P.keha[0] }, { r: 3.3, vari: P.keha[1] }] }));
  // kaukaiset vaarat (hidas vieritys)
  K.taso(9, (c) => { const o = siirto(9); K.vaara(c, { x0: -1500, x1: 3400, y: yS(9) + 2, h: 70, vari: P.kauko, valoVari: P.kaukoV, valo: 3, alas: 3,
    profiili: (x) => 0.45 + 0.3 * Math.sin((x - o) * 0.004) + 0.2 * Math.sin((x - o) * 0.011 + 1) }); });
  // keskikerros: pellot -> koivikko -> järvi -> kuusikko (kuuset tihenevät pohjoista kohti, valinta maailman paikasta)
  K.taso(3.2, (c) => {
    const o = siirto(3.2), yb = yS(3.2);
    c.fillStyle = P.pelto; c.fillRect(-1500, yb, 5000, 2000);
    for (let i = Math.floor((-600 - o) / 90); i < (2600 - o) / 90; i++) {
      const x = i * 90 + o + 40 * hash(i), w0 = (i * 90) / (dL * SPD / 3.2 + 2000), r = hash(i * 7.7);
      if (w0 > 0.35 && w0 < 0.48) { c.fillStyle = P.jarvi; c.fillRect(x - 46, yb - 6, 94, 26); continue; }
      const kuusi = r < lerp(0.1, 0.97, clamp(w0 * 1.4, 0, 1));
      if (kuusi) K.kuusi(c, { x, y: yb + 4, h: 120 + 110 * hash(i * 3.1), siemen: i, tuuli: tuuli * 0.2, vari: P.metsa, valoVari: P.metsaValo });
      else if (r < 0.75) K.koivu(c, { x, y: yb + 4, h: 160 + 60 * hash(i * 2.3), siemen: i, tuuli: tuuli * 0.4, runko: P.koivu, runkoV: P.koivuV, laikku: P.laikku, lehti: P.lehti, lehtiValo: P.lehtiValo });
    }
  });
  // asema (okra puurakennus, valkoiset nurkkalaudat) radan takana: pysähtyy kohdalleen junan pysähtyessä
  K.taso(ASEMA_D, (c) => {
    const x = 1300 + (dL - d) * SPD / ASEMA_D, y = yS(ASEMA_D);
    if (x < -600 || x > 2600) return;
    c.fillStyle = P.asemaV; c.fillRect(x - 210, y - 150, 420, 150); c.fillStyle = P.asema; c.fillRect(x - 210, y - 150, 300, 150);
    c.fillStyle = P.valkoinen; for (const nx of [-210, 90, 204]) c.fillRect(x + nx - 5, y - 150, 10, 150);
    for (const ix of [-150, -60, 30]) { c.fillStyle = P.valkoinen; c.fillRect(ix + x - 22, y - 112, 44, 58); c.fillStyle = '#E9C47E'; c.fillRect(ix + x - 16, y - 106, 32, 46); }
    c.fillStyle = P.asemaKatto; c.beginPath(); c.moveTo(x - 240, y - 148); c.lineTo(x - 120, y - 214); c.lineTo(x + 130, y - 214); c.lineTo(x + 240, y - 148); c.closePath(); c.fill();
  });
  // hämärä tummuu pohjoista kohti (maiseman päällä, junan takana)
  K.taso(1.3, (c) => { c.globalAlpha = 0.42 * smooth(V.tA, V.tL, t); c.fillStyle = P.hamara; c.fillRect(-2000, -2000, 6000, 6000); c.globalAlpha = 1; });
  // vastaantuleva juna takaraiteella (aksentti_A_004): ohittaa ikkunan takaa
  const u4 = t - V.a4;
  if (u4 > -0.8 && u4 < 2.6) K.taso(1.15, (c) => {
    const x0 = vastaX0(u4), yb = yS(1.15) - 10;
    for (let v = 0; v < 4; v++) {
      const vx = x0 + v * 700; c.fillStyle = P.vastaJuna; c.fillRect(vx, yb - 250, 670, 230);
      c.fillStyle = P.vastaIk; for (let j = 0; j < 4; j++) c.fillRect(vx + 40 + j * 160, yb - 210, 110, 80);
    }
  });
  // silta / penger junan alla (maailman paikka: silta alussa)
  K.taso(1.0, (c) => {
    const o = siirto(1.0), y = VR;
    const sx0 = -400 + o, sx1 = 2600 + o;                       // sillan alue
    c.fillStyle = P.penger; c.fillRect(-3000, y, 9000, 400);
    // kiskonsaumat: sauma on vaunun etutelin (WX+260) alla juuri iskun hetkellä; sen jälkeen se vierii ajetun matkan mukaan
    for (const tk of V.iskutL) {
      if (Math.abs(tk - t) > 3.2) continue;
      const x = WX + 260 - (V.juna.paikka(t) - V.juna.paikka(tk)) * SPD;
      c.fillStyle = '#16181B'; c.fillRect(x - 3, y - 9, 6, 13); c.fillStyle = '#C9C3AE'; c.fillRect(x - 26, y - 9, 20, 5); c.fillRect(x + 6, y - 9, 20, 5);
    }
    if (sx1 > -500) {
      c.fillStyle = P.joki; c.fillRect(sx0, y + 4, sx1 - sx0, 600);
      c.fillStyle = P.rinne; c.fillRect(sx0 - 200, y + 120, 260, 600); c.fillRect(sx1 - 60, y + 120, 260, 600);
      c.fillStyle = P.silta; c.fillRect(sx0, y - 6, sx1 - sx0, 30);
      for (let x = sx0 + 200; x < sx1; x += 500) { c.fillStyle = P.siltaV; c.fillRect(x - 24, y + 20, 48, 600); }
    }
  });
  // vaunut (ikkuna-aukot evenodd) + sisäväri; hän ikkunassa (taso 1.01 seinän takana)
  const st = hahmo(t, S, V);
  K.taso(1.02, (c) => {   // istuimet ja sisätila ikkunoiden takana
    c.fillStyle = P.sisa; for (let k = -6; k <= 6; k++) { const x = WX + k * VAUNU.ik.vali; c.fillRect(x - 84, VAUNU.ik.y - 40, 168, VAUNU.ik.h + 80); }   // leveämpi kuin aukko: seinä rajaa, parallaksi ei paljasta reunaa
    c.fillStyle = '#4A4F57'; for (let k = -6; k <= 6; k++) { const x = WX + k * VAUNU.ik.vali + 44; c.fillRect(x - 10, VAUNU.ik.y + 40, 22, 80); }
  });
  if (t < V.tDoor + 0.05) K.taso(1.01, (c) => K.hahmo(c, { x: st.x, y: VR - 70, korkeus: KH, suunta: st.suunta, asento: st.a, varjoAlfa: 0 }));
  // vastaantulevan junan kirkkaat ikkunat valaisevat hänet (aksentti_A_004): valokaistat samoissa x-kohdissa kuin ikkunat taustalla, oikealta vasemmalle
  if (u4 > -0.8 && u4 < 2.6) K.taso(1.005, (c) => {
    const ik = VAUNU.ik, yb = yS(1.15) - 10, kar = (x, y) => K.tasolle(K.nakyma(x, y, 1.0), 1.005);
    const [wa, wy0] = kar(WX - ik.w / 2, ik.y), [wb, wy1] = kar(WX + ik.w / 2, ik.y + ik.h);
    c.save(); c.beginPath(); c.rect(wa, wy0, wb - wa, wy1 - wy0); c.clip();
    c.fillStyle = P.vastaIk; c.globalAlpha = 0.2 * smooth(-0.3, -0.05, u4) * (1 - smooth(2.2, 2.6, u4));
    const x0 = vastaX0(u4);
    for (let v = 0; v < 4; v++) for (let j = 0; j < 4; j++) {
      const xa = x0 + v * 700 + 40 + j * 160;
      const a = K.tasolle(K.nakyma(xa, yb - 170, 1.15), 1.005)[0], b = K.tasolle(K.nakyma(xa + 110, yb - 170, 1.15), 1.005)[0];
      if (b < wa - 60 || a > wb + 60) continue;
      const lean = (wy1 - wy0) * 0.25;
      c.beginPath(); c.moveTo(a + lean, wy1); c.lineTo(a, wy0); c.lineTo(b, wy0); c.lineTo(b + lean, wy1); c.closePath(); c.fill();
    }
    c.restore();
  });
  K.taso(1.0, (c) => {
    const ik = VAUNU.ik;
    c.beginPath();
    for (let v = -2; v <= 2; v++) {
      const x0 = WX - 2.5 * ik.vali + v * (VAUNU.l + VAUNU.rako) - 40;
      c.rect(x0, VAUNU.yla, VAUNU.l, VAUNU.ala - VAUNU.yla);
      for (let j = 0; j < 5; j++) { const ix = x0 + 40 + j * ik.vali + 14; c.rect(ix + ik.w, ik.y, -ik.w, ik.h); }
    }
    c.fillStyle = P.juna; c.fill('evenodd');
    for (let v = -2; v <= 2; v++) {
      const x0 = WX - 2.5 * ik.vali + v * (VAUNU.l + VAUNU.rako) - 40;
      c.fillStyle = P.junaV; c.fillRect(x0, VAUNU.ala - 60, VAUNU.l, 60);
      c.fillStyle = P.raita; c.fillRect(x0, VAUNU.ala - 74, VAUNU.l, 10);
      c.fillStyle = P.junaValo; c.fillRect(x0, VAUNU.yla, VAUNU.l, 12);
      c.fillStyle = P.ikkunaK; c.fillRect(x0 + VAUNU.l - 96, VAUNU.yla + 40, 62, VAUNU.ala - VAUNU.yla - 80);   // ovi
      c.fillStyle = '#1C1E22'; for (const bx of [80, VAUNU.l - 80]) { c.beginPath(); c.arc(x0 + bx - 30, VR - 24, 22, 0, 6.283); c.arc(x0 + bx + 30, VR - 24, 22, 0, 6.283); c.fill(); }
      for (let j = 0; j < 5; j++) {   // ikkunan kehys ja lasin heijastusjuova (liikkuu maiseman mukana)
        const ix = x0 + 40 + j * ik.vali + 14;
        c.strokeStyle = P.ikkunaK; c.lineWidth = 5; c.strokeRect(ix, ik.y, ik.w, ik.h);
        const hx = wrap(ix * 1.7 + siirto(0.7) * 0.3, ik.w * 3) - ik.w;
        c.save(); c.beginPath(); c.rect(ix, ik.y, ik.w, ik.h); c.clip(); c.globalAlpha = 0.13; c.fillStyle = '#FFF4DC';
        c.beginPath(); c.moveTo(ix + hx, ik.y + ik.h); c.lineTo(ix + hx + 30, ik.y); c.lineTo(ix + hx + 48, ik.y); c.lineTo(ix + hx + 18, ik.y + ik.h); c.fill(); c.restore();
      }
    }
  });
  // laituri junan edessä (näkyy pysähtyessä) ja hän laiturilla
  const xP = 1100 + (dL - d) * SPD / LAITURI_D;                  // laiturin keskikohta (maailma: seuraa ajettua matkaa)
  K.taso(LAITURI_D, (c) => {
    const x = xP;
    if (x > 3600) return;
    c.fillStyle = P.laituriV; c.fillRect(x - 1600, VR + 6, 3200, 60); c.fillStyle = P.laituri; c.fillRect(x - 1600, VR - 4, 3200, 16);
    // sähköpylväät ja lanka (tremolo = lanka värisee); lampun pylväs vasemmalla
    for (const px of [x - 1480, x - 380, x + 900]) { c.fillStyle = P.pylvas; c.fillRect(px - 4, VR - 340, 8, 340); c.fillRect(px - 36, VR - 322, 72, 6); }
    c.fillStyle = '#F1D9A0'; c.beginPath(); c.arc(x - 376, VR - 344, 10, 0, 6.283); c.fill();
    lanka(c, x - 1480, VR - 318, x - 380, VR - 318, 52, 5.5 * vib, fv);
    lanka(c, x - 380, VR - 318, x + 900, VR - 318, 70, 5.5 * vib, fv + 0.9);
    // heinätuppaat laiturin juurella
    for (const [x0, x1, n, sm, h] of [[x - 1300, x - 800, 40, 3, 110], [x - 600, x - 120, 46, 8, 130], [x + 240, x + 760, 46, 14, 120], [x + 900, x + 1300, 34, 21, 105]]) {
      K.kaislat(c, { x0, x1, y: VR + 92, h, n, siemen: sm, taipuma: 0.6 * vib * Math.sin(fv + sm), vari: '#4F5B34', paksuus: 1.6 });
      K.kaislat(c, { x0: x0 + 30, x1: x1 - 20, y: VR + 92, h: h * 0.7, n: Math.round(n * 0.6), siemen: sm + 40, taipuma: 0.6 * vib * Math.sin(fv * 1.13 + sm + 1.7), vari: '#8B8F4E', paksuus: 1.3 });
    }
  });
  // ULOSASTUMINEN POISTETTU (Niko P37 7.12.: "Junasta ulos astuminen on rikki. Tarvitaanko sitä?" Tuottaja: ei tarvita). Hän nousee ja kävelee ovelle ikkunoiden takana;
  // laaja kuva näyttää seisovan junan ja tyhjän laiturin, jossa heinä ja lanka värisevät. Lohko jää talteen, jos ovi rakennetaan myöhemmin kunnolla.
  const ULOS_LAITURILLE = false;
  if (ULOS_LAITURILLE && t > V.tDoor - 0.7) K.taso(LAITURI_D - 0.005, (c) => {
    // sama hahmo jatkaa laiturille: paikka ja koko ovella samat kuin sisällä (näkymäpistettä vasten), sen jälkeen laiturin maassa (jatkuva nopeus, ei hyppyä).
    // Täysin peittävä: oviaukon oikea reuna leikkaa hahmon, kunnes hän on ulkona (ei alfaa).
    const LD = LAITURI_D - 0.005, sc = (D) => K.nakyma(0, 0, D)[2], suhde = sc(1.01) / sc(LD);
    const tj = Math.min(t, V.tDoor), dj = V.matka(tj);
    const nv = K.nakyma(V.x0 + dj, VR - 70, 1.01), L0 = K.tasolle(nv, LD);             // ovipisteen paikka laiturin tasolla
    const xP0 = 1100 + (V.dL - V.juna.paikka(V.tDoor)) * SPD / LAITURI_D;
    const off = L0[0] - xP0;
    const ulos = Math.max(0, t - V.tDoor);
    const x = t <= V.tDoor ? K.tasolle(K.nakyma(V.x0 + V.matka(t), VR - 70, 1.01), LD)[0] : xP + off + V.v0 * suhde * ulos;
    const y = lerp(L0[1], VR - 4, smooth(V.tDoor, V.tDoor + 0.55, t));            // astuu alas junan lattiasta laiturille
    const ovi = K.tasolle(K.nakyma(OVI + 31, VR - 70, 1.0), LD)[0];                 // oviaukon oikea reuna (laiturin tason koordinaatti)
    c.save(); c.beginPath(); c.rect(ovi, -5000, 10000, 10000); c.clip();
    K.hahmo(c, { x, y, korkeus: KH / suhde, suunta: st.suunta, asento: st.a, tuuli: 0.1 + 0.15 * tuuli, varjoAlfa: 0.35 });
    c.restore();
  });
  // etuala: pylväät ohi (lähin kerros), lopussa pysähtyneinä
  K.taso(0.45, (c) => {
    const o = siirto(0.45);
    for (let i = Math.floor((-800 - o) / 1100); i < (3000 - o) / 1100; i++) { const x = i * 1100 + o; c.fillStyle = P.pylvas; c.fillRect(x - 14, -200, 28, 1600); c.fillRect(x - 70, 80, 140, 12); }
  });
}

// hänen tilansa: istuu ikkunassa -> ottaa kortin -> kääntää -> nukahtaa -> säpsähtää ja nappaa -> kortti taskuun -> nojaa -> nousee (kääntyy vaiheittain)
// -> kävelee ovelle (askelen pituus = kuljettu matka, nopeus sileä) -> astuu ovesta laiturille samalla nopeudella ja samalla asennolla
function hahmo(t, S, V) {
  const nojaa = smooth(V.nojaa0, V.tUp0, t), nouse = smooth(V.tUp0, V.tUp1, t);
  const vauhti = clamp(V.juna.vauhti(t), 0, 1.2);
  const jolt = S.ennakoi([V.a4], t, { ennen: 0.12, jalkeen: 0.8 });                          // säpsähdys (A-aksentti)
  const uni = smooth(V.c8, V.a4 - 0.3, t) * (1 - smooth(V.a4 - 0.12, V.a4 + 0.05, t));      // nukahtaminen, päättyy säpsähdykseen
  const vaihe = smooth(V.b27, V.b28, t) * (1 - 0.5 * uni) * (1 - smooth(V.panoA, V.panoB, t));   // pää ja katse kortille (käsi ja kortti: korttiTaskuun alla)
  const uOtto = 1 - smooth(V.b27, V.b28, t), uPano = smooth(V.panoA, V.panoB, t);          // korttiTaskuun-vaihe: otto 1 -> 0 (B_027 .. B_028), pano 0 -> 1 (A_004+0.5 .. tahdin_alut)
  const uTasku = uOtto + uPano;
  const ylos = smooth(V.tasku, V.tasku + 0.7, t);
  const keinu = S.ennakoi(V.iskutL, t, { ennen: 0.05, jalkeen: 0.28, muoto: 'kosini' }) * vauhti * (1 - nouse);   // vaunun keinahdus kiskonsaumassa
  const flip = smooth(V.flip0, V.flip1, t);
  // kortti ilmestyy ja katoaa vain korttiTaskuun kautta (käsi käy povitaskulla). Kierto: kädessä 180 * flip, pano jatkuu takapuolelta syrjälleen (86 astetta), otto syrjältä etupuolelle
  const pohja = { ...TOIMINNOT.kortti(vaihe, { istuu: 1 - nouse }), istuinLaji: 'ei' };
  const tk = TOIMINNOT.korttiTaskuun(pohja, uTasku);
  let a = { ...tk, istuinLaji: 'ei', korttiKuva: KORTTI_ETU, korttiKierto: lerp(180 * flip, 86, smooth(0.2, 0.5, uTasku)) };
  if (uTasku < 1e-6 && uni > 0) a.ikE = [a.ikE[0], a.ikE[1], a.ikE[2], a.ikE[3] * (1 - 0.5 * uni)];   // unen aikana käsi painuu (kortti valuu) kuten ennenkin
  let ilme = sekoitaIlme(a.ilme, ILMEET.uupumus, 0.8 * uni);
  ilme = sekoitaIlme(ilme, ILMEET.ihmetys, 0.85 * jolt);
  a = { ...a, ilme, s1: a.s1 + 10 * nojaa * (1 - nouse), s2: a.s2 + 8 * nojaa * (1 - nouse), kallistus: (a.kallistus || 0) + 9 * uni,
    paa: a.paa + 15 * uni - 24 * jolt - 11 * ylos * (1 - nojaa) + 1.3 * keinu, olat: (a.olat || 0) + 0.05 * keinu };
  // nousu: kädet laskeutuvat reisille (TOIMINNOT.kadetPolvilla, nykyinen asento pohjana): kämmen reittä vasten, sormet puoliksi koukussa (käden muoto 0.3 = rento, hieman nyrkkiä kohti); vartalon kulmat pysyvät kohtauksen omina
  const kh = smooth(V.tUp0 - 0.3, V.tUp0 + 0.4, t);
  if (kh > 0) { const kp = TOIMINNOT.kadetPolvilla(1, { pohja: a }); Object.assign(kp, { kE: 0.3, kT: 0.3, kmE: [0.7, 0.3, 0, 0, 0, 0], kmT: [0.7, 0.3, 0, 0, 0, 0], s1: a.s1, s2: a.s2, kaula: a.kaula, paa: a.paa, kallistus: a.kallistus, olat: a.olat }); a = { ...sekoitaAsento(a, kp, kh), ilme: a.ilme }; }
  // kääntyminen: kaanto kiertyy 0.6 -> -0.62 (katse ja vartalo ovelle) nousun aikana; suunta vaihtuu vasta kun kierto on valmis (kuvat samannäköiset)
  const suunta = t < V.tFl ? -1 : 1;
  const dist = V.matka(t), w = smooth(V.tW0, V.tW0 + 0.6, t);
  const kav = { ...kavely(dist / (2 * STEP_K)), kortti: 0 };
  if (w > 0) a = { ...sekoitaAsento(a, kav, w), kortti: 0, ilme: a.ilme };
  a.kaanto = suunta < 0 ? lerp(0.6, 0, smooth(V.tFl - 0.4, V.tFl, t)) : lerp(0, 0.62, smooth(V.tFl, V.tUp1, t));   // kiertyy etuasentoon, suunta vaihtuu siellä (ei peilausharppausta)
  return { x: V.x0 + dist, a, suunta, dist };
}

const kortti = teeKortti({
  id: 'k04', otsikko: 'Pohjoiseen · elokuu', paletti: P,
  valo: { kohti: [-0.85, -0.35], vari: '#FFDDA0', varjo: '#2C2A40', heitto: [0.5, 0.15], reuna: 0.5, savy: 0.14 },
  horisontti: HOR, vesiraja: VR, valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
