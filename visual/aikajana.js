// Aikajana: lista {kohtaus, alku, loppu, ristihaivytys_s, param?}.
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
