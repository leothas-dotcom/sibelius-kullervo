// sisakkain.js – koko elokuva (käsikirjoitus v6 "Sisäkkäin"): kohtausten järjestys ja rajat cueista; jokainen kohtaus palauttaa {maailma, kam}.
import { piirraPino } from '../pino.js';
import * as PI from './piha.js';
import * as KA from './kasissa.js';
import * as MA from './maki.js';
import * as JA from './jaa.js';
import { k20 } from './sirpaleet.js';
export const id = 'sisakkain';
let R = null;
function rajat(S) {
  const c = (i) => S.cue(i).aika; return [[0, PI.k01], [c('aksentti_A_002'), KA.k02], [c('fraasi_alku_007'), PI.k03], [c('matala_pois_001'), PI.k04], [c('pudotus_001'), PI.k05], [c('sisaantulo_001'), PI.k06], [c('harmonia_vaihto_039'), MA.k07], [c('pudotus_002'), MA.k08], [c('cresc_kaari_004'), KA.k09], [c('cresc_kaari_005'), MA.k10], [c('dim_aalto_025'), JA.k11], [c('matala_sisaan_012'), JA.k12], [c('aksentti_A_034'), JA.k13], [c('aksentti_A_039'), PI.k14], [c('subito_f_020'), KA.k15], [c('harmonia_vaihto_090'), KA.k16], [c('cresc_kaari_008'), KA.k17], [c('tasanne_ff_004'), KA.k18], [c('pudotus_004'), KA.k19], [c('subito_f_024'), k20], [c('hiljaisuus_008'), KA.k21]];
}
export const laatu = (t) => ({ hehku: { voimakkuus: 0.16, kynnys: 0.75, polvi: 0.35 }, vinjetti: 0.38, alinayteKatto: 6 });
export function piirraGL(g) {
  R ||= rajat(g.S); let f = R[0][1]; for (const [a, k] of R) if (g.tr >= a - 1e-6) f = k;
  const { maailma, kam } = f(g.S, g.t, g.tr); piirraPino(g, maailma, kam);
}
