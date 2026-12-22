// kohtaukset/ilta.js – "Uudenvuodenilta" (käsikirjoitus v21, speksit docs/speksit.md): koko elokuva otoksina.
// Jokainen paikka on oma tiedostonsa visual/paikat/<nimi>.js ja vie taulukon
//   otokset = [{ id: '1A', alku: 'alku' | oppaan ankkuri | [ankkuri, siirto s], f: (S, t, tr) => ({ maailma, kam }) }, ...]
// Otos kestää seuraavan otoksen alkuun. Kaikki ajat ovat oppaan ankkureita (aika('...')); ei sekunteja koodissa.
// Sivu: visual/index.html?kohtaus=ilta&ali=4 · yksi paikka nopeammin: &paikka=laituri (muut ajat näyttävät lähimmän otoksen)
import { piirraPino } from '../pino.js';
import { lataaAjat, aika } from '../ilta.js';
export const id = 'ilta';
export const PAIKAT = ['laituri', 'harju', 'pyora', 'korpi', 'suo', 'vaara', 'sula', 'selka', 'ilmakuva', 'talo'];
let K = null;
const hetki = (a) => (a === 'alku' ? 0 : Array.isArray(a) ? aika(a[0]) + a[1] : aika(a));
export async function alusta() {
  await lataaAjat(); const p = new URLSearchParams(location.search).get('paikka'), n = p ? p.split(',') : PAIKAT; K = [];
  for (const x of n) { try { K.push(...(await import(`../paikat/${x}.js`)).otokset.map((o) => ({ ...o, paikka: x, t0: hetki(o.alku) }))); } catch (e) { if (p) throw e; console.log(`paikka ${x} puuttuu: ${e.message}`); } }
  K.sort((a, b) => a.t0 - b.t0); window.otokset = K.map((o) => [o.id, o.paikka, o.t0]);
}
export const laatu = () => ({ hehku: { voimakkuus: 0.16, kynnys: 0.75, polvi: 0.35 }, vinjetti: 0.16, alinayteKatto: 6 });
export function piirraGL(g) {
  let o = K[0]; for (const q of K) if (g.tr >= q.t0 - 1e-6) o = q;
  const { maailma, kam } = o.f(g.S, g.t, g.tr, o); piirraPino(g, maailma, kam);
}
// alkuruudun teksti 0:00–0:07 (teema_oktaavi); ainoa teksti koko elokuvassa
export function teksti(t) { const loppu = aika('teema_oktaavi'), a = Math.min(1, Math.max(0, (loppu - t) / 1.2)) * Math.min(1, Math.max(0, t / 1.0)); return a > 0 ? [{ teksti: 'Jean Sibelius  ·  Kullervo op. 7  ·  I', tyyppi: 'otsikko', alpha: a }] : []; }
