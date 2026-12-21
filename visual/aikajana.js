// Aikajana: lista {kohtaus, alku, loppu, ristihaivytys_s, param?}.
import { asetaKorttiJalki, VEDOS1 } from './kortti.js';
import { kimalle, AINEET } from './kuula.js';
// Postikortteja Suomesta (docs/kasikirjoitus.md): 21 korttia, kova vaihto kortista toiseen (uusi kortti päälle).
// Rajat ovat kohtausrajojen cue-/ankkuriaikoja (runs/kortit/, kasikirjoitus.md otsikkorivit); sekunteina, koska aikajana
// ei tunne cue-id:itä: K01 alku | K02 paateema_0 | K03 t01 | K04 siirtyma1 | K05 t02 | K06 t03 | K07 paatos | K08 pudotus_002 |
// K09 cresc_kaari_004 | K10 cresc_kaari_005 | K11 dim_aalto_025 | K12 matala_sisaan_012 | K13 aksentti_A_039 | K14 subito_f_020 |
// K15 t11 | K16 kertaus_b | K17 tasanne_ff_004 | K18 t14 | K19 subito_f_024 | K20 kooda_c | K21 hiljaisuus_008.
const R = [0, 7.1, 29.6, 72.0, 88.94, 115.4, 162.0, 188.91, 224.87, 267.98, 302.24, 328.92, 388.02, 415.11, 437.8, 484.0,
  536.5, 614.87, 672.72, 711.0, 721.89];
const nimi = (i) => 'k' + String(i + 1).padStart(2, '0');
export const aikajanat = {
  oletus: R.map((a, i) => ({ kohtaus: nimi(i), alku: i === 0 ? 'alku' : a, loppu: i === R.length - 1 ? 'kesto' : R[i + 1], ristihaivytys_s: 0 })),
};

// Lasikuula (luonnos 7.1, runs/pallo/storyboard.md AIKAJANA + SIIRTYMÄT; tuottaja 17.12.2026). Ulompi kohtaus omistaa siirtymän:
// sisäänmenon O1–O4 (ja O5 alun) piirtää se kohtaus, jossa pallo on esine; leikkaus sisäkohtaukseen siirtymän lopussa samaan kameraan.
// Rajat: X1 31,86 | X2 88,94 | X3 94,4 | X4 158,62 | X5 161,87 | I1 177,15–177,95 | X6 188,91 | X7 219,93 | X8 228,16 | X9 385,68 |
// X10 393,10 | X11 424,8 | 480,68 | X12 483,28 | 532,1 | X13 536,5 | I2 604,67–605,47 | X14 614,87 | X15 685,89 | X16 687,75.
const LK = [
  ['pysakki', 0], ['kuula_harju', 31.86], ['pysakki', 88.94], ['kuula_sauna', 94.4], ['pysakki', 158.62], ['kuula_tunturi', 161.87],
  ['pysakki', 177.15], ['kuula_tunturi', 177.95], ['pysakki', 188.91], ['huone', 219.93], ['pysakki', 228.16], ['huone', 385.68],
  ['pysakki', 393.10], ['kuula_harju', 424.8], ['pysakki', 480.68], ['kuula_sauna', 483.28], ['pysakki', 532.1], ['kuula_tunturi', 536.5],
  ['pysakki', 604.67], ['kuula_tunturi', 605.47], ['pysakki', 614.87], ['huone', 685.89], ['pysakki', 687.75],
];
aikajanat.lasikuula = LK.map(([k, a], i) => ({ kohtaus: k, alku: i === 0 ? 'alku' : a, loppu: i === LK.length - 1 ? 'kesto' : LK[i + 1][1], ristihaivytys_s: 0 }));

// ---- Vedos 1 (käsikirjoitus v5, tuottaja 17.12.2026): tarina = docs/kasikirjoitus.md; jokaiseen paikkaan paras olemassa oleva kohtaus.
// Uusi pysäkki (kuula käsissä, X1, penkki-insertit I1–I3), vanhat hyväksytyt kohtaukset k03–k21 sisämaailmoina ja hänen maailmanaan, huone (T0).
// Rajat ovat luonnoksen 7.1 siirtymäaikoja (X1–X16, I1–I3; ks. LK yllä) ja vanhojen kohtausten rajoja (R).
const V1 = [
  ['k11', 0], ['k03', 31.86], ['k11', 88.94], ['k05', 94.4], ['k06', 115.4], ['k11', 158.62], ['k07', 161.87],
  ['k11', 177.15], ['k07', 177.95], ['k08', 188.91], ['huone', 219.93], ['k09', 228.16], ['k10', 267.98], ['k11', 302.24],
  ['k12', 328.92], ['huone', 385.68], ['k13', 393.1], ['k11', 415.11], ['k14', 424.9], ['k15', 437.8], ['k11', 480.68],
  ['k16', 483.28], ['k11', 532.1], ['k17', 536.5], ['k11', 604.67], ['k17', 605.47], ['k18', 614.87], ['k19', 672.72],
  ['k11', 685.19], ['huone', 685.89], ['k19', 687.75], ['k20', 711.0], ['k21', 721.89],
];
// Kuulakohtaukset (k11:n alku ja penkki, huone) piirtävät sisäkuvia ja linssejä: alinäytteet rajataan kahteen (renderin nopeus, tuottaja 18.12.2026).
const RASKAS = (k, a) => k === 'huone' || (k === 'k11' && a !== 302.24);
aikajanat.vedos1 = V1.map(([k, a], i) => ({ kohtaus: k, alku: i === 0 ? 'alku' : a, loppu: i === V1.length - 1 ? 'kesto' : V1[i + 1][1], ristihaivytys_s: 0,
  ...(RASKAS(k, a) ? { param: { laatu: { alinayteKatto: 2 } } } : {}) }));

// Kimalle-kerros vanhojen kohtausten päälle (käsikirjoitus v5 "Kimalle"-rivit): [alku, loppu, aine (kuula.js AINEET), ravistukset (s)].
// Ravistukset ovat kuulan keinutusten ja ravistusten cue-aikoja (luonnos 7.1 D: X1 28,9/29,56/29,96; X3 92,2–93,56; X5 160,7/161,35;
// R7 subito_f_006–011; X11 422,54/423,14/423,78 ja polkaisu 467,46; X12 482,6; X13 534,34/535,1; I2 604,67; R12 672,7).
const V1_HILE = [
  [31.86, 88.94, 'harju', [28.9, 29.56, 29.96]],
  [94.4, 158.62, 'sauna', [92.4, 93.0, 93.56, 119.8]],
  [161.87, 177.15, 'tunturi', [160.7, 161.35]], [177.95, 188.91, 'tunturi', [160.7, 161.35, 177.2]],
  [188.91, 219.93, 'pysakki', [190.6, 193.4, 196.1, 202.8, 204.3, 212.6, 214.22]],
  [228.16, 385.68, 'pysakki', [214.22, 342.6, 351.0, 374.9]],
  [424.9, 480.68, 'harjuTalvi', [422.54, 423.14, 423.78, 467.46]],
  [483.28, 532.1, 'saunaTalvi', [482.6]],
  [536.5, 604.67, 'tunturiPyry', [534.34, 535.1]], [605.47, 614.87, 'tunturiPyry', [534.34, 535.1, 604.67]],
  [672.72, 685.19, 'pysakki', [672.7, 675.5, 679.2]],
];
if (VEDOS1) {
  // Nopeus (Niko 18.12.2026 "pysäytä ja nopeuta"): kimalle lasketaan kerran per ruutu (ruudun keskihetki) välimuistiin ja kopioidaan
  // jokaiseen alinäytteeseen; aiemmin se piirrettiin 8 kertaa per ruutu. Hiutaleilta jää pois liikesumeus, muuten kuva on sama.
  let puskuri = null, avainNyt = '';
  asetaKorttiJalki((ctx, t, w, h, S, def) => {
    if (!/^k\d\d$/.test(def.id)) return;   // vain vanhat kohtaukset; uudet piirtävät kimalteen itse
    const ruutu = Math.round(t * 30), tk = ruutu / 30;
    const r = V1_HILE.find(([a, b]) => tk >= a && tk < b);
    if (!r) return;
    const cw = ctx.canvas.width, ch = ctx.canvas.height, T = ctx.getTransform();
    const avain = `${ruutu}|${cw}x${ch}|${T.a},${T.b},${T.c},${T.d},${T.e},${T.f}|${def.id}|${w}`;
    if (avain !== avainNyt) {
      if (!puskuri || puskuri.width !== cw || puskuri.height !== ch) puskuri = new OffscreenCanvas(cw, ch);
      const x = puskuri.getContext('2d');
      x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, cw, ch); x.setTransform(T);
      const A = AINEET[r[2]], ox = (w - 1920) / 2;
      const o = { ...A, t: tk, S, alue: [ox, 0, ox + 1920, 1080], ravistukset: r[3], maara: Math.round(A.maara * 0.28), mittakaava: A.mittakaava * 0.8 };
      kimalle(x, { ...o, syvyys: 'taka' });
      kimalle(x, { ...o, syvyys: 'keski' });
      avainNyt = avain;
    }
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(puskuri, 0, 0); ctx.restore();
  });
}

// KOKO ELOKUVA v6 "Sisäkkäin": yksi kohtausmoduuli, jonka sisäiset rajat tulevat cueista (kohtaukset/sisakkain.js)
aikajanat.sisakkain = [{ kohtaus: 'sisakkain', alku: 'alku', loppu: 'kesto', ristihaivytys_s: 0 }];
