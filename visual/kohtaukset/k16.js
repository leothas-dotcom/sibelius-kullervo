// k16 "Avanto" – K05:n talviversio samasta rajauksesta (rakennin teeSauna, k05.js). Ankkuritaulukko: ks. k05.js (talvirivit).
//   kortti, sisäänajo           | cresc_aalto_042 .. tasanne_025 (kamera kuten K05)
//   höyry: lause = puuska       | fermaatti_029–031 katkaisevat; kanava keski
//   keinahdus                   | fermaatti_029–031
//   avannon vesi                | orkesteri_aanekkyys voimana
//   savu, ikkunan valo          | ritardando_007 (savu heti, valo +2..6 s)
//   lopussa laajaksi            | tasanne_028 .. loppu
import { teeSauna, PALETIT } from './k05.js';

const kortti = teeSauna({
  id: 'k16', otsikko: 'Avanto', talvi: 1, paletti: PALETIT.talvi, vesiraja: 722,
  alku: 'kertaus_b', loppu: 'tasanne_ff_004', sisaan: 'cresc_aalto_042', lahi: 'tasanne_025',
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
