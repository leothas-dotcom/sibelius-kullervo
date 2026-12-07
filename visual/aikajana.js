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
