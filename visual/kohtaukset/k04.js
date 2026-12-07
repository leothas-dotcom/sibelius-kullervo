// k04 "Pohjoiseen · elokuu" (siirtyma1 – t02, siirtymä). Juna ylittää ratasillan iltaruskossa; kamera ulkoa ikkunaan:
// hän istuu ikkunapaikalla ja katsoo postikorttia (puutalokatu, kaksi kynttilää ikkunassa). Suomi juoksee ohi kerroksina
// (pellot, koivikko, järvi, kuusikko tihenee pohjoista kohti); vastaantuleva juna lyö ikkunan ohi; jarrut; pieni asema hämärässä.
// Käyttö: visual/index.html?kohtaus=k04
//
// ANKKURITAULUKKO (cue-kortti runs/kortit/K04.md)
//   näkyvä asia / liike                               | cue / kanava                                   | aikavakio
//   kortti reunuksineen: juna ratasillalla            | siirtyma1 (ankkuri) .. matala_pois_001         | häivytys 2.2 s
//   kamera ulkoa ikkunaan (puolikuva)                 | matala_pois_001 .. aksentti_B_028              | smoothstep avainten välillä
//   junan vauhti -> kaikkien kerrosten vieritys       | S.voima((0.45 + orkesteri_aanekkyys) * (1 - ritardando_002)) | massa 2, kitka 1.1
//   kortti nousee käteen                              | aksentti_B_028 (TOIMINNOT.kortti, huippu cuessa) | 1.2 s ennen
//   kortin lähikuva (puutalokatu, 2 kynttilää)        | aksentti_B_029 .. cresc_aalto_008              |
//   kuuset tihenevät, maisema tummuu                  | maailman paikka (integroitu vauhti) / siirtyma1-jakson edistyminen |
//   vastaantuleva juna ikkunan takana                 | aksentti_A_004                                 | ohitus 0.15 s ennen .. 1.0 s jälkeen
//   kortti laskee                                     | aksentti_A_004 + 0.3 .. +1.2 s                 |
//   jarrut: vauhti -> 0                               | ritardando_002 (alku..loppu)                   |
//   nousee, kävelee ovelle (ikkunoiden takana)        | korkea_isku_ehdokas_004 (+0.6 s seisoo, +0.6..1.6 kävely) |
//   laaja laiturikuva: hän yksin laiturilla           | korkea_isku_ehdokas_004 .. dim_aalto_007        | kamera vetäytyy
//   pylväät ohi etualalla (lähin kerros)              | sama vieritys, syvyys 0.45                     |
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { TOIMINNOT, ASENNOT, kavely } from '../keho.js';

const HAIVYTYS = 2.2;
const HOR = 520, VR = 800;
const KH = 230, H = KH / 7.5;
const WX = 1010;                                   // hänen ikkunansa keskikohta (viitetaso)
const VAUNU = { l: 760, rako: 34, ala: VR - 46, yla: VR - 300, ik: { w: 124, h: 112, y: VR - 254, vali: 152 } };
const OVI = WX + 3 * VAUNU.ik.vali - 40;
const SPD = 820;                                   // px / vauhtiyksikkö viitetasolla
const LAITURI_D = 0.9, ASEMA_D = 1.8;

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
  const tA = S.aikaAnkkurista('siirtyma1'), tL = S.aikaAnkkurista('t02');
  const rit = c('ritardando_002');
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const juna = S.voima((t) => (0.45 + A(t)) * (1 - smooth(rit.alku, rit.loppu - 0.6, t)) * (t < tA - 5 ? 0 : 1), { massa: 2, kitka: 1.1 });
  const V = {
    tA, tL, rit, juna, sis: c('matala_pois_001').t, b28: c('aksentti_B_028').t, b29: c('aksentti_B_029').t, c8: c('cresc_aalto_008').alku,
    a4: c('aksentti_A_004').t, kis: c('korkea_isku_ehdokas_004').t, dim7: c('dim_aalto_007').alku,
    tuuliV: S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 }),
  };
  V.b28L = [V.b28];
  V.d0 = juna.paikka(tA); V.dL = juna.paikka(tL);
  V.avaimet = [
    [tA, 960, 540, 1], [V.sis, 960, 540, 1], [V.b28, WX - 6, VR - 196, 5.6],
    [V.b29, WX - 0.9 * H, VR - 205, 9.0], [V.c8, WX - 0.9 * H, VR - 208, 9.4], [V.a4, WX + 10, VR - 196, 5.8],
    [V.kis, WX + 20, VR - 196, 6.0], [V.dim7, 1090, 640, 1.55], [tL, 1095, 645, 1.5],
  ];
  return V;
}

function kamera(t, S, V) {
  const a = V.avaimet;
  let i = 0; while (i + 1 < a.length && a[i + 1][0] <= t) i++;
  const p = a[i], q = a[Math.min(i + 1, a.length - 1)];
  const e = q === p ? 0 : smooth(p[0], q[0], t);
  return { x: lerp(p[1], q[1], e), y: lerp(p[2], q[2], e), zoom: Math.exp(lerp(Math.log(p[3]), Math.log(q[3]), e)), kehys: 1 - smooth(V.sis, V.sis + HAIVYTYS, t) };
}

// kortin kuva: puutalokatu sinisessä hämärässä, yhdessä ikkunassa kaksi kynttilää (sama kuva kuin K18)
function korttiKuva(c, w, h) {
  c.fillStyle = '#2F4470'; c.fillRect(0, 0, w, h);
  c.fillStyle = '#E8ECF2'; c.fillRect(0, h * 0.82, w, h * 0.18);
  const talot = [[0.02, 0.36, 0.42, '#C9A060'], [0.36, 0.66, 0.5, '#9AA0A8'], [0.66, 0.98, 0.4, '#E6E0D2']];
  for (const [a, b, k, v] of talot) {
    c.fillStyle = v; c.fillRect(a * w, h * (0.82 - k), (b - a) * w, h * k);
    c.fillStyle = '#E8ECF2'; c.beginPath(); c.moveTo(a * w - 1, h * (0.82 - k)); c.lineTo((a + b) / 2 * w, h * (0.82 - k - 0.16)); c.lineTo(b * w + 1, h * (0.82 - k)); c.fill();
    c.fillStyle = '#1E2A44'; c.fillRect((a + 0.06) * w, h * (0.82 - k * 0.7), (b - a) * 0.3 * w, h * k * 0.32);
  }
  const ix = 0.44 * w, iy = h * 0.46, iw = 0.14 * w, ih = h * 0.2;
  c.fillStyle = '#F2B35A'; c.fillRect(ix, iy, iw, ih);
  c.fillStyle = '#FFE6A8'; for (const f of [0.3, 0.7]) { c.fillRect(ix + f * iw - iw * 0.05, iy + ih * 0.45, iw * 0.1, ih * 0.45); c.beginPath(); c.arc(ix + f * iw, iy + ih * 0.35, iw * 0.07, 0, 6.283); c.fill(); }
}

function piirra(K, t, S, V) {
  const d = V.juna.paikka(t) - V.d0, dL = V.dL - V.d0;          // kuljettu matka
  const pohj = clamp(d / Math.max(dL, 1e-6), 0, 1);               // pohjoiseen: 0 .. 1
  const siirto = (D) => -d * SPD / D;                              // kerroksen vieritys
  const wrap = (x, per) => ((x % per) + per) % per;
  const yS = (D) => K.horisontti + (K.vesiraja - K.horisontti) / D;
  const tuuli = clamp(V.tuuliV.paikka(t), -1, 1);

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
  if (u4 > -0.4 && u4 < 1.2) K.taso(1.15, (c) => {
    const x0 = 2400 - (u4 + 0.15) * 4200, yb = yS(1.15) - 10;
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
    c.fillStyle = P.sisa; for (let k = -6; k <= 6; k++) { const x = WX + k * VAUNU.ik.vali; c.fillRect(x - 64, VAUNU.ik.y - 4, 128, VAUNU.ik.h + 8); }
    c.fillStyle = '#4A4F57'; for (let k = -6; k <= 6; k++) { const x = WX + k * VAUNU.ik.vali + 44; c.fillRect(x - 10, VAUNU.ik.y + 40, 22, 80); }
  });
  if (st.sisalla) K.taso(1.01, (c) => K.hahmo(c, { x: st.x, y: VR - 70, korkeus: KH, suunta: st.suunta, asento: st.a, varjoAlfa: 0 }));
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
  K.taso(LAITURI_D, (c) => {
    const x = 1100 + (dL - d) * SPD / LAITURI_D;
    if (x > 3600) return;
    c.fillStyle = P.laituriV; c.fillRect(x - 1600, VR + 6, 3200, 60); c.fillStyle = P.laituri; c.fillRect(x - 1600, VR - 4, 3200, 16);
    c.fillStyle = P.pylvas; c.fillRect(x - 380, VR - 340, 8, 340); c.fillStyle = '#F1D9A0'; c.beginPath(); c.arc(x - 376, VR - 344, 10, 0, 6.283); c.fill();
  });
  if (!st.sisalla) K.taso(LAITURI_D - 0.005, (c) => K.hahmo(c, { x: st.x, y: VR - 4, korkeus: KH, suunta: st.suunta, asento: st.a, tuuli: 0.1 + 0.15 * tuuli, varjoAlfa: 0.35 }));
  // etuala: pylväät ohi (lähin kerros), lopussa pysähtyneinä
  K.taso(0.45, (c) => {
    const o = siirto(0.45);
    for (let i = Math.floor((-800 - o) / 1100); i < (3000 - o) / 1100; i++) { const x = i * 1100 + o; c.fillStyle = P.pylvas; c.fillRect(x - 14, -200, 28, 1600); c.fillRect(x - 70, 80, 140, 12); }
  });
}

// hänen tilansa: istuu ikkunassa kortti kädessä -> nousee -> kävelee ovelle (seinän takana) -> laiturilla
function hahmo(t, S, V) {
  if (t < V.kis + 1.6) {
    const ylos = S.ennakoi(V.b28L, t, { ennen: 1.2, jalkeen: 0 });
    const vaihe = t < V.b28 ? ylos : 1 - smooth(V.a4 + 0.3, V.a4 + 1.2, t);
    const nouse = smooth(V.kis, V.kis + 0.6, t), kav = smooth(V.kis + 0.6, V.kis + 1.6, t);
    let a = { ...TOIMINNOT.kortti(vaihe, { istuu: 1 - nouse }), istuinLaji: 'ei', korttiKuva };
    if (vaihe < 0.02) a.kortti = 0;
    if (kav > 0) a = { ...kavely(kav * 1.5), kortti: 0 };
    const katse = S.ennakoi([V.a4], t, { ennen: 0.15, jalkeen: 0.8 });   // vastaantuleva juna: katse nousee kortista
    a = { ...a, paa: a.paa - 22 * katse };
    return { sisalla: true, x: lerp(WX + 0.6 * H, OVI, kav), a, suunta: kav > 0 ? 1 : -1 };
  }
  return { sisalla: false, x: OVI + 0.4 * H, a: { ...ASENNOT.seisoo, paa: 10, ilme: 'tyhja' }, suunta: -1 };
}

const kortti = teeKortti({
  id: 'k04', otsikko: 'Pohjoiseen · elokuu', paletti: P,
  valo: { kohti: [-0.85, -0.35], vari: '#FFDDA0', varjo: '#2C2A40', heitto: [0.5, 0.15], reuna: 0.5, savy: 0.14 },
  horisontti: HOR, vesiraja: VR, valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
