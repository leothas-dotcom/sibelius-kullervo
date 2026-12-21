// maailmat.js – käsikirjoituksen v6 maailmat tasopinona (pino.js) maalatuista tasoista (maalaus.js): PIHA (autio | ihanne | kesä), MÄKI, SYVYYS.
// Maailma = funktio tilasta T (kohtaus laskee cueista). Hiutaleiden laki (neste) on yhteinen koko elokuvalle.
import { kuva, elava, lin, ker, sek3 } from './pino.js';
import * as M from './maalaus.js';
import { piirraKeho } from './keho.js';

export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
export const smoother = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * x * (x * (x * 6 - 15) + 10); };
export const lerp = (a, b, k) => a + (b - a) * k;
// kamerareitti: [[t, {x,y,z,f,kohd,aukko,sx,sy,kall}], ...]; pehmeä kulku avainten välillä (Hermite, nollavauhti vain päissä)
export function reitti(av, t) {
  if (t <= av[0][0]) return { ...av[0][1] }; const n = av.length; if (t >= av[n - 1][0]) return { ...av[n - 1][1] };
  let i = 0; while (t >= av[i + 1][0]) i++;
  const [t0, a] = av[i], [t1, b] = av[i + 1], h = t1 - t0, u = (t - t0) / h, o = {};
  for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) {
    const g = (j) => { const q = av[clamp(j, 0, n - 1)][1][k]; return q ?? a[k] ?? b[k] ?? 0; };
    const v0 = g(i), v1 = g(i + 1), m0 = i > 0 ? (v1 - g(i - 1)) / (t1 - av[i - 1][0]) : 0, m1 = i + 2 < n ? (g(i + 2) - v0) / (av[i + 2][0] - t0) : 0;
    const e = (v1 - v0) / h, raj = (m) => (e * m <= 0 ? 0 : Math.abs(m) > 3 * Math.abs(e) ? 3 * e : m), M0 = i > 0 ? raj(m0) : 0, M1 = i + 2 < n ? raj(m1) : 0;   // monotoninen: ei yliheilahduksia
    const u2 = u * u, u3 = u2 * u; o[k] = (2 * u3 - 3 * u2 + 1) * v0 + (u3 - 2 * u2 + u) * h * M0 + (-2 * u3 + 3 * u2) * v1 + (u3 - u2) * h * M1;
  }
  return o;
}

// ------------------------------------------------------------------------------------------------------------------
// LUMISADEPALLON LAKI: hiutaleet ovat orkesterin ääni nesteessä (käsikirjoitus §2)
// ------------------------------------------------------------------------------------------------------------------
let N = null;
function nesteAlusta(S) {
  const aani = S.pehmea('orkesteri_aanekkyys', 0.12, 0.9);
  const vapaa = (t) => smooth(0.10, 0.28, aani(t));                        // tauossa neste seisoo
  N = { S, kierto: S.voima((t) => 0.02 + 0.34 * Math.pow(aani(t), 1.6) * vapaa(t), { massa: 1.6, kitka: 1.0 }), vaj: S.voima((t) => 0.004 + 0.045 * vapaa(t), { massa: 0.8, kitka: 1.0 }),
    spin: S.voima((t) => 0.25 + 2.6 * aani(t), { massa: 0.7, kitka: 1.0 }), aika: S.voima((t) => 0.12 + 1.1 * aani(t), { massa: 0.8, kitka: 1.0 }), aani,
    isk: [...S.cuet('subito_f').map((c) => [c.aika, c.voima]), ...S.cuet('aksentti_A').map((c) => [c.aika, c.voima * 0.8])].sort((a, b) => a[0] - b[0]) };
}
// o.ravistukset: [[t, voima], ...] kohtauksen omat (käsikirjoituksen RAVISTUS-rivit); o.lepo = pohjamäärä ilmassa; o.auto = musiikin äkilliset fortet (0..1); o.lasku = laskeutumisaika (s)
export function neste(S, t, o = {}) {
  if (!N || N.S !== S) nesteAlusta(S);
  const lista = [...(o.ravistukset || []), ...(o.auto === 0 ? [] : N.isk.map(([a, v]) => [a, v * (o.auto ?? 0.6)]))], tau = o.lasku ?? 9;
  let maassa = 1, my = 0; for (const [a, v] of lista) { const d = t - a; if (d <= 0 || d > tau * 5) continue; const n = 1 - Math.exp(-d / 0.28); maassa *= 1 - clamp(v, 0, 0.98) * n * Math.exp(-d / tau); my += v * n * Math.exp(-d / 1.7); }
  const a = N.aani(t); return { kierto: N.kierto.paikka(t) * (o.kierto ?? 1), vajoama: N.vaj.paikka(t) * (o.vajoama ?? 1), ilmassa: clamp(1 - maassa * (1 - (o.lepo ?? 0.18) - (o.aani ?? 0.35) * a), 0, 1), myrsky: Math.min(1.6, my) * (o.myrsky ?? 1), spin: N.spin.paikka(t), aika: N.aika.paikka(t), tuuli: o.tuuli || 0, nousu: o.nousu || 0 };
}
export const aani = (S, t) => { if (!N || N.S !== S) nesteAlusta(S); return N.aani(t); };

// ------------------------------------------------------------------------------------------------------------------
// HAHMO: piirretään kerran per ruutu omaan kuvaansa; seisoo tasona maailmassa
// ------------------------------------------------------------------------------------------------------------------
const HK = { w: 1500, h: 1500, jalat: 1330, kork: 1120 };   // kuvan mitat: 1,8 m = 1120 px
export function hahmo(nimi, tr, o) {     // o: {x, y, z, asento, suunta, tuuli, m (pituus metreinä), ...}
  const s = o.pit ?? 1.8, k = elava('h_' + nimi, HK.w, HK.h, tr, (c) => { o.tausta?.(c, HK); piirraKeho(c, { x: HK.w / 2, y: HK.jalat, korkeus: HK.kork, asento: o.asento, suunta: o.suunta ?? 1, tuuli: o.tuuli ?? 0, talvi: o.talvi ?? 1, maa: false, alhaalta: o.alhaalta || 0 }); o.paalle?.(c, HK); });
  const pm = s / HK.kork; return { l: 'kuva', kuva: k, x: o.x, y: o.y - (HK.h - HK.jalat) * pm, z: o.z, w: HK.w * pm, h: HK.h * pm, til: o.til ?? 0.55, jaa: true, savy: o.savy, alfa: o.alfa, kier: o.kier, kesk: o.kesk, vesi: o.vesi, sumuK: o.sumuK, valo: o.valo };
}

// ------------------------------------------------------------------------------------------------------------------
// PIHA. Kuulan sisäsäde 12 m, keski (0, 4.2, 0). Talo z 3.6, pöytä z -1.6, takaseinä z 11.
// ------------------------------------------------------------------------------------------------------------------
export const PIHA = { keski: [0, 4.2, 0], sade: 12.2, talo: { x: -2.7, z: 3.4, w: 8.4, h: 8.0, y: -1.42 }, poyta: { x: 3.3, z: -1.7, w: 3.1 } };
export const maaY = (x, z, m = MAA) => m.y0 - m.kaar * (x * x + (z - m.zk) ** 2) + m.kumpu * (Math.sin(x * 0.55 + 1.3) * Math.sin(z * 0.47 + 0.4) + 0.5 * Math.sin(x * 1.1 + z * 0.8));
export const MAA = { y0: 0, kaar: 0.0085, kumpu: 0.07, zk: 0 };
const TR = PIHA.talo; export const ikkunaPaikka = (i) => { const [x, y, w, h] = M.TALO.ikkunat[i]; return [TR.x - TR.w / 2 + (x + w / 2) * TR.w, TR.y + (1 - y - h / 2) * TR.h, TR.z]; };

// valaistukset (lineaarinen): ympäristö, valo ylhäältä, sumu, taivas
export const VALOT = {
  ihanne: { ymp: ker(lin('#4A69B4'), 0.62), yla: ker(lin('#A9C6FF'), 0.55), sumuV: lin('#5474B4'), sumu: [0.012, 9], ala: ker(lin('#F2C48E'), 0.95), keski: ker(lin('#7E97D2'), 0.62), tyla: ker(lin('#2C4588'), 0.42), rajat: [0.5, 5.2, 13], lamppu: [0, 14.5, 6.0, 1], lamppuV: ker(lin('#FFF1D2'), 0.8), tahdet: 0 },
  autio: { ymp: ker(lin('#2A3C66'), 0.42), yla: ker(lin('#7892C8'), 0.20), sumuV: lin('#131D38'), sumu: [0.03, 7], ala: ker(lin('#2B3C66'), 0.5), keski: ker(lin('#16213F'), 0.6), tyla: ker(lin('#070C1C'), 0.7), rajat: [0, 5, 13], lamppu: [0, 14, 6, 0], lamppuV: [1, 1, 1], tahdet: 0 },
  kesa: { ymp: ker(lin('#A9CBE0'), 0.62), yla: ker(lin('#FFF0C4'), 0.95), sumuV: lin('#E9F2D8'), sumu: [0.012, 10], ala: ker(lin('#FFF3CE'), 1.05), keski: ker(lin('#BFE0E4'), 0.95), tyla: ker(lin('#6FB0D8'), 0.85), rajat: [0.5, 5, 13], lamppu: [4, 13, 6, 1], lamppuV: ker(lin('#FFF6D6'), 0.9), tahdet: 0 },
};
export function sekoitaValo(a, b, k) { if (k <= 0) return a; if (k >= 1) return b; const o = {}; for (const n in a) o[n] = Array.isArray(a[n]) ? sek3(a[n], b[n] || a[n], k) : lerp(a[n], b[n] ?? a[n], k); return o; }

const puut = [   // [laji, siemen, x, z, korkeus]
  ['k', 1, -10.6, 5.2, 11.5], ['k', 2, 9.6, 4.6, 12.0], ['k', 3, 6.6, 7.4, 8.2], ['k', 4, -7.6, 8.2, 8.6], ['k', 2, 11.8, 7.6, 9.0], ['k', 1, 3.6, 8.6, 6.2], ['k', 3, -12.0, 0.6, 9.6], ['b', 5, 7.4, 1.0, 8.6], ['b', 6, -8.2, 1.8, 7.8], ['k', 4, 11.0, -0.4, 7.6]];
const puuKuva = (laji, s, tila) => { const kesa = tila === 'kesa'; return laji === 'k' ? kuva(`kuusi${s}${kesa ? 'k' : ''}`, 1100, 2000, (c, w, h) => M.kuusi(c, w, h, { siemen: s * 7, lumi: kesa ? 0 : 1, kapea: 0.38 + 0.03 * (s % 3), ...(kesa ? { tumma: '#1B4A2C', keski: '#2F6E3A', vaalea: '#7BAA4C' } : {}) })) : kuva(`koivu${s}${kesa ? 'k' : ''}`, 1200, 2000, (c, w, h) => M.koivu(c, w, h, { siemen: s, lehti: kesa ? 1 : 0 })); };

export function pihaMaailma(T) {
  // T: {tila, valo?, talo (sävy), ikkunat [4] 0..1, lyhty 0..1, hiut: neste, hiutO, hahmot [], perhe {…}, lisat [], lamppu, kaus}
  const tila = T.tila || 'ihanne', kesa = tila === 'kesa', autio = tila === 'autio', V = T.valo || VALOT[tila], ly = T.lyhty ?? 1, ik = T.ikkunat || [1, 1, 1, 1], P = PIHA.poyta, kaj = T.kajo ?? 1;
  const lamp = lin('#FFB45C'), py = maaY(P.x, P.z), lyP = [P.x + 0.15, py + 1.18, P.z - 0.1], ikS = (ik[0] + ik[1] + ik[2]) / 3;
  const valo = { ymp: V.ymp, yla: V.yla, sumuV: V.sumuV, sumu: V.sumu, pisteet: [{ p: lyP, v: ker(lamp, 5.2 * ly * kaj), r: 1.5 }, { p: [TR.x - 0.6, TR.y + 2.7, TR.z - 1.3], v: ker(lamp, 3.4 * ikS * kaj), r: 2.0 }, ...(T.pisteet || [])].slice(0, 3) };
  const tasot = [
    { l: 'taivas', z: 11.5, ala: V.ala, keski: V.keski, yla: V.tyla, rajat: V.rajat, lamppu: [...V.lamppu.slice(0, 3), V.lamppu[3] * (T.lamppu ?? 1)], lamppuV: V.lamppuV, tahdet: T.tahdet ?? V.tahdet, revo: T.revo, rengas: T.rengas },
    { l: 'kuva', kuva: kuva('takaseina' + (kesa ? 'K' : 'T'), 4096, 1536, (c, w, h) => M.takaseina(c, w, h, { kesa })), x: 0, y: -3.4, z: 11, w: 36, h: 13.5, sumuK: 0.6, savy: T.takaSavy },
    { l: 'maa', z: 10.9, rect: [-17, -12.5, 17, 9.6], kuva: T.maaKuva || kuva('maa_' + tila, 3400, 2210, (c, w, h) => M.maa(c, w, h, { kesa, lisa: T.maaLisa })), kaus: T.kaus ?? (kesa ? 0.25 : autio ? 0 : 0.22), kausV: V.yla.map((x) => x * 1.6 + 0.05), timantti: T.timantti ?? (kesa || autio ? 0 : 1), sumuK: 0.8 },
    ...puut.map(([l, s, x, z, h]) => ({ l: 'kuva', kuva: puuKuva(l, s, tila), x, z, y: maaY(x, z) - 0.25, w: h * (l === 'k' ? 0.55 : 0.6), h, til: 0.5, heil: T.taivutus ? [T.taivutus * h * 0.05 * (0.8 + 0.4 * ((s * 37 % 10) / 10)), 0] : undefined })),
    ...puut.map(([l, s, x, z, h]) => ({ l: 'laikka', z: 10.8, x, pz: z, w: h * 0.42, d: h * 0.24, v: [0.005, 0.01, 0.03, 0.42] })),
    { l: 'laikka', z: 10.8, x: TR.x + 0.2, pz: TR.z + 0.4, w: TR.w * 1.15, d: 5.2, v: [0.005, 0.01, 0.03, 0.5] },
    { l: 'kuva', kuva: kuva('talo_' + tila, 2400, 2286, (c, w, h) => M.talo(c, w, h, { tila })), x: TR.x, y: TR.y, z: TR.z, w: TR.w, h: TR.h, til: 0.25, jaa: true, savy: T.taloSavy },
    ...[0, 1, 2, 3].map((i) => ik[i] > 0.002 && { l: 'kuva', kuva: kuva('ikk' + i, 1200, 1143, (c, w, h) => M.taloIkkuna(c, w, h, i)), x: TR.x, y: TR.y, z: TR.z - 0.01, w: TR.w, h: TR.h, omavalo: 1, savy: [1.7, 1.55, 1.4], alfa: ik[i] }),
    ...[0, 1, 2, 3].map((i) => { const [x, y, z] = ikkunaPaikka(i); return { l: 'kehra', x, y, z: z - 0.05, r: 1.7, ry: 1.5, v: [...ker(lamp, 0.34 * ik[i] * kaj), 0.34 * ik[i] * kaj], pot: 2.4 }; }),
    ...[0, 1, 2].map((i) => { const [x] = ikkunaPaikka(i); return { l: 'laikka', z: 10.7, x: x - 0.1, pz: TR.z - 2.3, w: 1.9, d: 3.2, v: [...ker(lamp, 1.0), 0.42 * ik[i] * kaj], pot: 1.3, lisa: 1 }; }),
    { l: 'laikka', z: 10.75, x: P.x, pz: P.z + 0.25, w: 4.0, d: 1.9, v: [0.005, 0.01, 0.03, 0.55] },
    { l: 'laikka', z: 10.7, x: P.x + 0.1, pz: P.z - 0.4, w: 7.5, d: 5.0, v: [...ker(lamp, 0.9), 0.45 * ly * kaj], pot: 1.7, lisa: 1 },
    { l: 'kuva', kuva: kuva('poyta' + (kesa ? 'K' : 'T'), 1400, 620, (c, w, h) => M.poyta(c, w, h, { kesa })), x: P.x, y: py - 0.06, z: P.z, w: P.w, til: 0.2, jaa: true },
    { l: 'kuva', kuva: kuva('lyhty', 300, 440, M.lyhty), x: lyP[0], y: py + 0.98, z: P.z - 0.12, w: 0.30, omavalo: clamp(ly), savy: [0.35 + 1.5 * ly, 0.35 + 1.3 * ly, 0.35 + 1.1 * ly] },
    { l: 'kehra', x: lyP[0], y: lyP[1], z: P.z - 0.14, r: 2.3, v: [...ker(lamp, 0.55 * ly * kaj), 0.55 * ly * kaj], pot: 2.6 },
    ...[[-6.5, -8.4, 11, 2.0, 2], [5.8, -8.9, 12, 2.1, 5]].map(([x, z, w, h, s]) => !kesa && { l: 'kuva', kuva: kuva('kinos' + s, 1800, 420, (c, a, b) => M.kinos(c, a, b, { siemen: s })), x, z, y: maaY(x, z) - 1.5, w, h, jaa: true }),
    ...(T.hahmot || []), ...(T.lisat || []),
  ];
  for (const q of T.hahmot || []) tasot.push({ l: 'laikka', z: 10.65, x: q.x, pz: q.z, w: 1.5, d: 0.7, v: [0.005, 0.01, 0.03, 0.5 * (q.alfa ?? 1)] });
  if (T.hiut) tasot.push({ l: 'hiutaleet', keski: [0, -0.9, 0], sade: 12.0, korkeus: 14.5, maara: 15000, koko: 0.034, aine: kesa ? 2 : 1, virta: T.hiut, siemen: 1, valke: 7, vaalea: [1, 1, 1], tumma: kesa ? [0.9, 0.9, 0.85] : ker(lin('#33456F'), 0.5), ...(kesa ? { maara: 2600, koko: 0.06 } : {}), ...(T.hiutO || {}) });
  if (T.hiut && !kesa && !T.vainHile) tasot.push({ l: 'hiutaleet', keski: [0, -0.9, 0], sade: 12.0, korkeus: 14.5, maara: 9000, koko: 0.03, aine: 0, virta: T.hiut, siemen: 2, valke: 0, vaalea: [1, 1, 1], tumma: [0.75, 0.8, 0.9], ...(T.lumiO || {}) });
  return { valo, maa: MAA, tasot, linssi: T.linssi ?? [0.035, 0.0011, 0.006, 0.7] };
}
export const PIHA_SISUS = (teeT) => ({ keski: PIHA.keski, sade: PIHA.sade, maailma: (kam) => pihaMaailma(typeof teeT === 'function' ? teeT(kam) : teeT) });
