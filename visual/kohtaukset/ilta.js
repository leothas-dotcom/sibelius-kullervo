// kohtaukset/ilta.js – "Uudenvuodenilta" (käsikirjoitus v21), koekuvavaihe. Jokainen paikka on oma tiedostonsa visual/paikat/<nimi>.js ja vie taulukon
// kuvat = [{ id: '02b', t: 61.4, nimi: 'Vauhti', f: (S, t, tr) => ({ maailma, kam }) }, ...]. Tämä kohtaus piirtää kuvan, jonka aika on lähinnä.
// Sivu: visual/index.html?kohtaus=ilta&paikka=laituri&ali=4 (paikka pois = kaikki paikat)
import { piirraPino } from '../pino.js';
export const id = 'ilta';
export const PAIKAT = ['laituri', 'harju', 'korpi', 'suo', 'vaara', 'sula', 'talo', 'ranta'];
let K = null;
export async function alusta() {
  const p = new URLSearchParams(location.search).get('paikka'), n = p ? p.split(',') : PAIKAT; K = [];
  for (const x of n) K.push(...(await import(`../paikat/${x}.js`)).kuvat);
}
export const laatu = () => ({ hehku: { voimakkuus: 0.16, kynnys: 0.75, polvi: 0.35 }, vinjetti: 0.16, alinayteKatto: 6 });
export function piirraGL(g) {
  const q = K.reduce((a, b) => (Math.abs(b.t - g.tr) < Math.abs(a.t - g.tr) ? b : a)), { maailma, kam } = q.f(g.S, g.t, g.tr);
  piirraPino(g, maailma, kam);
}
