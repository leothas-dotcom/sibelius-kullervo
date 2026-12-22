// maailmat.js – käsikirjoituksen v6 maailmat tasopinona (pino.js) maalatuista tasoista (maalaus.js): PIHA (autio | ihanne | kesä), MÄKI, SYVYYS.
// Maailma = funktio tilasta T (kohtaus laskee cueista). Hiutaleiden laki (neste) on yhteinen koko elokuvalle.
import { kuva, elava, lin, ker, sek3 } from './pino.js';
import * as M from './maalaus.js';
import { piirraKeho } from './keho.js';
import { hash1 } from './data.js';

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
// hengitys: rinta, hartiat ja pää elävät aina; tahti ja syvyys tulevat soinnista (sama nesteen kello kuin hiutaleilla)
const hengittaa = (a, tr) => { const v = N ? N.aani(tr) : 0.2, q = 1.25 * tr + (N ? 0.95 * N.aika.paikka(tr) : 0), h = Math.sin(q), H = 0.75 + 0.9 * v; return { ...a, istuinLaji: 'ei', s1: (a.s1 || 0) + 0.45 * Math.sin(q * 0.41 + 0.6), s2: (a.s2 || 0) - 1.1 * h * H, kaula: (a.kaula || 0) + 0.5 * h * H, paa: (a.paa || 0) + 0.8 * Math.sin(q * 0.5 + 1.1) * H, olat: (a.olat || 0) + 0.05 * h * H }; };
export function hahmo(nimi, tr, o) {     // o: {x, y, z, asento, suunta, tuuli, m (pituus metreinä), ...}
  const s = o.pit ?? 1.8, k = elava('h_' + nimi, HK.w, HK.h, tr, (c) => { o.tausta?.(c, HK); piirraKeho(c, { x: HK.w / 2, y: HK.jalat, korkeus: HK.kork, asento: hengittaa(o.asento, tr), suunta: o.suunta ?? 1, tuuli: o.tuuli ?? 0, talvi: o.talvi ?? 1, maa: false, alhaalta: o.alhaalta || 0 }); o.paalle?.(c, HK); });
  const pm = s / HK.kork; return { l: 'kuva', kuva: k, x: o.x, y: o.y - (HK.h - HK.jalat) * pm, z: o.z, w: HK.w * pm, h: HK.h * pm, til: o.til ?? 0.55, jaa: true, savy: o.savy, alfa: o.alfa, kier: o.kier, kesk: o.kesk, vesi: o.vesi, sumuK: o.sumuK, valo: o.valo, omavalo: o.omavalo ?? 0.055 };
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
  autio: { ymp: ker(lin('#33466F'), 0.60), yla: ker(lin('#8AA3D2'), 0.30), sumuV: lin('#131D38'), sumu: [0.03, 7], ala: ker(lin('#2B3C66'), 0.5), keski: ker(lin('#16213F'), 0.6), tyla: ker(lin('#070C1C'), 0.7), rajat: [0, 5, 13], lamppu: [0, 14, 6, 0], lamppuV: [1, 1, 1], tahdet: 0 },
  maki: { ymp: ker(lin('#3C5590'), 0.55), yla: ker(lin('#8FB0E8'), 0.38), sumuV: lin('#1C2C58'), sumu: [0.02, 8], ala: ker(lin('#4660A0'), 0.55), keski: ker(lin('#1E2F66'), 0.6), tyla: ker(lin('#0B1230'), 0.7), rajat: [-1, 4, 12], lamppu: [0, 14, 6, 0], lamppuV: [1, 1, 1], tahdet: 0.5 },
  kesa: { ymp: ker(lin('#A9CBE0'), 0.62), yla: ker(lin('#FFF0C4'), 0.95), sumuV: lin('#E9F2D8'), sumu: [0.012, 10], ala: ker(lin('#FFF3CE'), 1.05), keski: ker(lin('#BFE0E4'), 0.95), tyla: ker(lin('#6FB0D8'), 0.85), rajat: [0.5, 5, 13], lamppu: [4, 13, 6, 1], lamppuV: ker(lin('#FFF6D6'), 0.9), tahdet: 0 },
};
export function sekoitaValo(a, b, k) { if (k <= 0) return a; if (k >= 1) return b; const o = {}; for (const n in a) o[n] = Array.isArray(a[n]) ? sek3(a[n], b[n] || a[n], k) : lerp(a[n], b[n] ?? a[n], k); return o; }

const puut = [   // [laji, siemen, x, z, korkeus]
  ['k', 1, -10.6, 5.2, 11.5], ['k', 2, 9.6, 4.6, 12.0], ['k', 3, 6.6, 7.4, 8.2], ['k', 4, -7.6, 8.2, 8.6], ['k', 2, 11.8, 7.6, 9.0], ['k', 1, 3.6, 8.6, 6.2], ['k', 3, -12.0, 0.6, 9.6], ['b', 5, 7.4, 1.0, 8.6], ['b', 6, -8.2, 1.8, 7.8], ['k', 4, 11.0, -0.4, 7.6]];
// kaatuvan puun tyvi tulee näkyviin: alareuna häipyy pyöreänä, ei suorana leikkauksena
const pehmeaTyvi = (c, w, h) => { const o = new OffscreenCanvas(w, h), m = o.getContext('2d'), y0 = h * 0.72, g = m.createRadialGradient(0, 0, 0, 0, 0, 1); g.addColorStop(0, '#000'); g.addColorStop(0.80, '#000'); g.addColorStop(0.98, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0)'); m.fillStyle = '#000'; m.fillRect(0, 0, w, y0 + 1); m.translate(w / 2, y0); m.scale(w * 0.52, h * 0.275); m.fillStyle = g; m.fillRect(-1, 0, 2, 1.02); c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'destination-in'; c.drawImage(o, 0, 0, c.canvas.width, c.canvas.height); c.restore(); };
const puuKuva = (laji, s, tila, tyvi = false) => { const kesa = tila === 'kesa'; return laji === 'k' ? kuva(`kuusi${s}${kesa ? 'k' : ''}${tyvi ? 't' : ''}`, 1100, 2000, (c, w, h) => { M.kuusi(c, w, h, { siemen: s * 7, lumi: kesa ? 0 : 1, kapea: 0.38 + 0.03 * (s % 3), ...(kesa ? { tumma: '#1B4A2C', keski: '#2F6E3A', vaalea: '#7BAA4C' } : {}) }); if (tyvi) pehmeaTyvi(c, w, h); }) : kuva(`koivu${s}${kesa ? 'k' : ''}`, 1200, 2000, (c, w, h) => M.koivu(c, w, h, { siemen: s, lehti: kesa ? 1 : 0 })); };

export function pihaMaailma(T) {
  // T: {tila, valo?, talo (sävy), ikkunat [4] 0..1, lyhty 0..1, hiut: neste, hiutO, hahmot [], perhe {…}, lisat [], lamppu, kaus}
  const tila = T.tila || 'ihanne', kesa = tila === 'kesa', autio = tila === 'autio', V = T.valo || VALOT[tila], ly = T.lyhty ?? 1, ik = T.ikkunat || [1, 1, 1, 1], P = PIHA.poyta, kaj = T.kajo ?? 1;
  const lamp = lin('#FFB45C'), py = maaY(P.x, P.z), lyP = [P.x - 0.18, py + 1.10, P.z - 0.14], pyo = !T.eiPoytaa, ikS = (ik[0] + ik[1] + ik[2]) / 3;
  const valo = { ymp: V.ymp, yla: V.yla, sumuV: V.sumuV, sumu: V.sumu, pisteet: [{ p: lyP, v: ker(lamp, 2.5 * ly * kaj), r: 1.7 }, { p: [TR.x - 0.6, TR.y + 2.7, TR.z - 1.3], v: ker(lamp, 3.4 * ikS * kaj), r: 2.0 }, ...(T.pisteet || [])].slice(0, 3) };
  const tasot = [
    { l: 'taivas', z: 11.5, ala: V.ala, keski: V.keski, yla: V.tyla, rajat: V.rajat, lamppu: [...V.lamppu.slice(0, 3), V.lamppu[3] * (T.lamppu ?? 1)], lamppuV: V.lamppuV, tahdet: T.tahdet ?? V.tahdet, revo: T.revo, rengas: T.rengas },
    { l: 'kuva', kuva: kuva('takaseina' + (kesa ? 'K' : 'T'), 4096, 1536, (c, w, h) => M.takaseina(c, w, h, { kesa })), x: 0, y: -3.4, z: 11, w: 36, h: 13.5, sumuK: 0.6, savy: T.takaSavy },
    { l: 'maa', z: 10.9, rect: [-17, -12.5, 17, 9.6], kuva: T.maaKuva || kuva('maa_' + tila, 3400, 2210, (c, w, h) => M.maa(c, w, h, { kesa, lisa: T.maaLisa })), kaus: T.kaus ?? (kesa ? 0.25 : autio ? 0 : 0.22), kausV: V.yla.map((x) => x * 1.6 + 0.05), timantti: T.timantti ?? (kesa || autio ? 0 : 1), sumuK: 0.8 },
    ...puut.map(([l, s, x, z, h], i) => ({ l: 'kuva', kuva: puuKuva(l, s, tila, !!T.eiTaloa || (!!T.kaatuu && i in T.kaatuu)), x, z, y: maaY(x, z) - 0.25, w: h * (l === 'k' ? 0.55 : 0.6) * (1 - 0.42 * Math.min(1, Math.abs(T.kaatuu?.[i] || 0) / 1.42)), h, til: 0.5, kier: T.kaatuu?.[i] || 0, kesk: [x, maaY(x, z)], heil: T.taivutus ? [T.taivutus * h * 0.05 * (0.8 + 0.4 * ((s * 37 % 10) / 10)), 0] : undefined })),
    ...puut.map(([l, s, x, z, h]) => ({ l: 'laikka', z: 10.8, x, pz: z, w: h * 0.42, d: h * 0.24, v: [0.005, 0.01, 0.03, 0.42] })),
    !T.eiTaloa && { l: 'laikka', z: 10.8, x: TR.x + 0.2, pz: TR.z + 0.4, w: TR.w * 1.15, d: 5.2, v: [0.005, 0.01, 0.03, 0.5] },
    !T.eiTaloa && { l: 'kuva', kuva: kuva('talo_' + tila, 2400, 2286, (c, w, h) => M.talo(c, w, h, { tila })), x: TR.x, y: TR.y, z: TR.z, w: TR.w, h: TR.h, til: 0.25, jaa: true, savy: T.taloSavy },
    ...[0, 1, 2, 3].map((i) => ik[i] > 0.002 && { l: 'kuva', kuva: kuva('ikk' + i, 1200, 1143, (c, w, h) => M.taloIkkuna(c, w, h, i)), x: TR.x, y: TR.y, z: TR.z - 0.01, w: TR.w, h: TR.h, omavalo: 1, savy: [1.7, 1.55, 1.4], alfa: ik[i] }),
    ...[0, 1, 2, 3].map((i) => { const [x, y, z] = ikkunaPaikka(i); return { l: 'kehra', x, y, z: z - 0.05, r: 1.7, ry: 1.5, v: [...ker(lamp, 0.34 * ik[i] * kaj), 0.34 * ik[i] * kaj], pot: 2.4 }; }),
    ...[0, 1, 2].map((i) => { const [x] = ikkunaPaikka(i); return { l: 'laikka', z: 10.7, x: x - 0.1, pz: TR.z - 2.3, w: 1.9, d: 3.2, v: [...ker(lamp, 1.0), 0.42 * ik[i] * kaj], pot: 1.3, lisa: 1 }; }),
    pyo && { l: 'laikka', z: 10.75, x: P.x, pz: P.z + 0.25, w: 4.0, d: 1.9, v: [0.005, 0.01, 0.03, 0.55] },
    pyo && { l: 'laikka', z: 10.7, x: P.x + 0.1, pz: P.z - 0.4, w: 7.5, d: 5.0, v: [...ker(lamp, 0.9), 0.45 * ly * kaj], pot: 1.7, lisa: 1 },
    pyo && { l: 'kuva', kuva: kuva('poyta' + (kesa ? 'K' : 'T'), 1400, 620, (c, w, h) => M.poyta(c, w, h, { kesa })), x: P.x, y: py - 0.06, z: P.z, w: P.w, h: 1.1, til: 0.2, jaa: true },
    ...(pyo && T.perheT !== null ? perhe({ elaa: false, ...T.perheT }) : []),
    pyo && { l: 'kuva', kuva: kuva('lyhty', 300, 440, M.lyhty), x: lyP[0], y: py + 0.80, z: P.z - 0.12, w: 0.19, jarj: 5, omavalo: clamp(ly), savy: [0.35 + 1.5 * ly, 0.35 + 1.3 * ly, 0.35 + 1.1 * ly] },
    pyo && { l: 'kehra', x: lyP[0], y: lyP[1] - 0.14, z: P.z - 0.14, r: 2.0, v: [...ker(lamp, 0.55 * ly * kaj), 0.55 * ly * kaj], pot: 2.6 },
    ...[[-6.5, -8.4, 11, 2.0, 2], [5.8, -8.9, 12, 2.1, 5]].map(([x, z, w, h, s]) => !kesa && { l: 'kuva', kuva: kuva('kinos' + s, 1800, 420, (c, a, b) => M.kinos(c, a, b, { siemen: s })), x, z, y: maaY(x, z) - 1.5, w, h, jaa: true, havi: [maaY(x, z) - 0.9, maaY(x, z) - 0.15, 0, 1] }),
    ...(T.hahmot || []), ...(T.lisat || []),
  ];
  if (T.pohja > 0.003) tasot.push({ l: 'kuva', kuva: kuva('pohja' + (kesa ? 'K' : 'T'), 2000, 900, (c, w, h) => M.pohja(c, w, h, kesa)), x: 0, y: -9.4, z: -11.6, w: 30, h: 9.6, alfa: T.pohja, sumuK: 0 });
  for (const q of T.hahmot || []) tasot.push({ l: 'laikka', z: 10.65, x: q.x, pz: q.z, w: 1.5, d: 0.7, v: [0.005, 0.01, 0.03, 0.5 * (q.alfa ?? 1)] });
  if (T.sade) tasot.push({ l: 'hiutaleet', keski: [T.sadeX || 0, -1.2, -1], sade: 13, korkeus: 13, maara: 11000, koko: 0.030, aine: 0, suora: 2, siemen: 7, valke: 0, vaalea: [1, 1, 1], tumma: [0.8, 0.86, 0.95], virta: T.sade, ...(T.sadeO || {}) });
  if (T.hiut) tasot.push({ l: 'hiutaleet', keski: [0, -0.9, 0], sade: 12.0, korkeus: 14.5, maara: 15000, koko: 0.027, aine: kesa ? 2 : 1, virta: T.hiut, siemen: 1, valke: 7, vaalea: [1, 1, 1], tumma: kesa ? [0.9, 0.9, 0.85] : ker(lin('#33456F'), 0.5), ...(kesa ? { maara: 2600, koko: 0.06 } : {}), ...(T.hiutO || {}) });
  if (T.hiut && !kesa && !T.vainHile) tasot.push({ l: 'hiutaleet', keski: [0, -0.9, 0], sade: 12.0, korkeus: 14.5, maara: 9000, koko: 0.03, aine: 0, virta: T.hiut, siemen: 2, valke: 0, vaalea: [1, 1, 1], tumma: [0.75, 0.8, 0.9], ...(T.lumiO || {}) });
  return { valo, maa: MAA, tasot, linssi: T.linssi ?? [0.035, 0.0011, 0.006, 0.7] };
}
// ulkoa katsottuna sumu alkaa vasta pallon seinästä (etäisyys kameraan on suuri)
const ulkoSumu = (V, kam) => ({ ...V, sumu: [V.sumu[0], V.sumu[1] + Math.max(0, -11.5 - kam.z)] });
export const PIHA_SISUS = (teeT) => ({ keski: PIHA.keski, sade: PIHA.sade, maailma: (kam) => { const T = typeof teeT === 'function' ? teeT(kam) : teeT; return pihaMaailma({ ...T, valo: ulkoSumu(T.valo || VALOT[T.tila || 'ihanne'], kam), pohja: smooth(-12.6, -16, kam.z), linssi: null }); } });

// ------------------------------------------------------------------------------------------------------------------
// RAVISTUKSET: koko elokuvan yhteinen lista (käsikirjoitus §5, RAVISTUS-rivit). Sama lista ajaa pallon sisusta ja ulkomaailmaa.
// ------------------------------------------------------------------------------------------------------------------
const RAV_ID = [['cresc_aalto_004', 0.8], ['harmonia_vaihto_009', 0.35], ['harmonia_vaihto_012', 0.45], ['aksentti_A_006', 1.0], ['harmonia_vaihto_041', 0.8], ['subito_f_006', 0.95], ['aksentti_A_021', 0.8], ['aksentti_A_023', 0.5],
  ['subito_f_012', 0.3], ['cresc_aalto_028', 0.6], ['subito_f_018', 0.8], ['subito_f_020', 0.8], ['cresc_aalto_040', 0.6], ['fermaatti_030', 0.4], ['tasanne_ff_004', 0.7], ['tasanne_ff_005', 0.7], ['tasanne_ff_006', 0.75], ['tasanne_ff_008', 0.8], ['tasanne_ff_010', 1.0], ['sisaantulo_006', 1.0]];
let RAVl = null; export function rav(S) { if (!RAVl) RAVl = RAV_ID.map(([i, v]) => [S.cue(i).aika, v]); return RAVl; }
export const virta = (S, t, o = {}) => neste(S, t, { ravistukset: rav(S), auto: 0.3, ...o });
// vaimeneva jousi: siirtymä heilahtaa iskusta ja palaa (F = ma, suljettu ratkaisu)
export const jousi = (d, f = 1.2, tau = 0.8) => (d <= 0 ? 0 : Math.sin(2 * Math.PI * f * d) * Math.exp(-d / tau));
export const sammuu = (t, t0, tau = 0.35) => (t < t0 ? 1 : Math.exp(-(t - t0) / tau));
export const syttyy = (t, t0, tau = 0.8) => (t < t0 ? 0 : 1 - Math.exp(-(t - t0) / tau));

// ------------------------------------------------------------------------------------------------------------------
// METSÄ: loputon rivi kuusia; kamera kulkee x-suuntaan hänen rinnallaan
// ------------------------------------------------------------------------------------------------------------------
export const METSA_MAA = { y0: 0, kaar: 0, kumpu: 0.09, zk: 0 };
export function metsaMaailma(T) {
  const V = T.valo || VALOT.autio, X = T.x, tasot = [
    { l: 'taivas', z: 11.5, ala: V.ala, keski: V.keski, yla: V.tyla, rajat: V.rajat, lamppu: [0, 14, 6, 0], tahdet: 0 },
    { l: 'maa', z: 10.9, rect: [-14, -9, 52, 11], kuva: kuva('maa_metsa', 4096, 1300, (c, w, h) => M.maa(c, w, h, { siemen: 17 })), verkko: [120, 40], timantti: 0.6 } ];
  for (const [rivi, z, vali, h0, dh] of [[0, 9.5, 1.5, 9.5, 4], [1, 6.2, 2.1, 9, 3.5], [2, 3.6, 3.0, 8.5, 3], [3, 1.2, 4.6, 8, 2.6], [4, -4.7, 8.2, 4.3, 1.4]]) { const lev = (z + 10) * 0.70 + 4; for (let i = Math.floor((X - lev) / vali); i <= (X + lev) / vali; i++) { const a = hash1(i * 7 + rivi * 1000 + 5), b = hash1(i * 11 + rivi * 777), koivu = b > 0.86, x = i * vali + (a - 0.5) * vali * 0.7, h = h0 + dh * (b - 0.5), y = maaY(x, z, METSA_MAA); if (Math.abs(x - 26) < 4.5 && rivi > 2 && T.aukea) continue;
      tasot.push({ l: 'kuva', kuva: puuKuva(koivu ? 'b' : 'k', koivu ? 5 + (i & 1) : 1 + (Math.floor(a * 97) % 4), 'ihanne'), x, z: z + 0.3 * a, y: y - 0.25, w: h * (koivu ? 0.6 : 0.55), h, til: 0.5, heil: [(T.taivutus || 0) * h * 0.05 * (0.8 + 0.4 * a), 0], jaa: rivi > 2 }, { l: 'laikka', z: 10.8, x, pz: z, w: h * 0.42, d: h * 0.22, v: [0.005, 0.01, 0.03, 0.4] }); } }
  tasot.push(...(T.hahmot || []), ...(T.lisat || [])); for (const q of T.hahmot || []) tasot.push({ l: 'laikka', z: 10.65, x: q.x, pz: q.z, w: 1.5, d: 0.7, v: [0.005, 0.01, 0.03, 0.5] });
  if (T.sade) tasot.push({ l: 'hiutaleet', keski: [X, -0.6, -1], sade: 13, korkeus: 12, maara: 17000, koko: 0.032, aine: 0, suora: 2, siemen: 7, valke: 0, vaalea: [1, 1, 1], tumma: [0.8, 0.86, 0.95], virta: T.sade });
  return { valo: { ymp: V.ymp, yla: V.yla, sumuV: V.sumuV, sumu: T.sumu || V.sumu, pisteet: T.pisteet || [] }, maa: METSA_MAA, tasot: tasot.filter(Boolean), linssi: [0.035, 0.0011, 0.006, 0.7] };
}
// sade ulkona: sama ääni kuin pallossa (neste), tuuli kertymänä
export const sade = (S, t, o = {}) => { const v = virta(S, t, o); return { ...v, tuuli: -v.kierto * (o.tuuliK ?? 0.10), vajoama: v.vajoama * 1.4, ilmassa: Math.max(v.ilmassa, o.vahint ?? 0) }; };

// ------------------------------------------------------------------------------------------------------------------
// PERHE pöydän takana. T.perhe = {lumi 0..1, halki: {isa, aiti, sisko}, sirpaleet (s siskon hajoamisesta), poissa: [..], paat: {aiti: kääntö}, hanKuva: posliini-Kullervo 0|1}
// ------------------------------------------------------------------------------------------------------------------
export const PAIKAT = { isa: -1.20, aiti: -0.50, sisko: 0.14, han: 0.72 };
// ------------------------------------------------------------------------------------------------------------------
// MÄKI: sama maailma sen korkeimmalta kohdalta. Laki on (0, 0, -1); rinne laskee joka suuntaan, alla pieni laakso, pimeä talo, järvi.
// ------------------------------------------------------------------------------------------------------------------
export const MAKI = { keski: [0, 3.2, 0], sade: 12.2, maa: { y0: 0, kaar: 0.030, kumpu: 0.05, zk: -1 } };
export const makiY = (x, z) => maaY(x, z, MAKI.maa);
const mPuut = Array.from({ length: 46 }, (_, i) => { const a = hash1(i * 3 + 1), b = hash1(i * 3 + 2), z = 2.2 + 8.2 * Math.sqrt(a), x = (b * 2 - 1) * (5 + 1.5 * z), h = (1.5 + 1.1 * hash1(i * 3 + 3)) * (1.15 - 0.05 * z); return [x, z, h, i % 4 + 1]; }).filter(([x, z]) => Math.hypot(x + 0.5, z + 1) > 3.6 && !(Math.abs(x - 2.6) < 1.5 && z > 4));
export function makiMaailma(T) {
  const V = T.valo || VALOT.maki, kall = T.heil || 0;
  const tasot = [
    { l: 'taivas', z: 11.5, ala: V.ala, keski: V.keski, yla: V.tyla, rajat: V.rajat, lamppu: [0, 12, 6, V.lamppu?.[3] || 0], lamppuV: V.lamppuV || [1, 1, 1], tahdet: T.tahdet ?? 0.5, revo: T.revo, rengas: T.rengas },
    { l: 'kuva', kuva: kuva('laakso', 4096, 1536, M.laakso), x: 0, y: -9.4, z: 11, w: 34, h: 12.7, sumuK: 0.5 },
    { l: 'maa', z: 10.9, rect: [-14, -11, 14, 10.4], kuva: kuva('maa_ihanne', 3400, 2210, (c, w, h) => M.maa(c, w, h, {})), kaus: 0.18, kausV: V.yla.map((x) => x * 1.5 + 0.03), timantti: 1, sumuK: 0.7 },
    ...mPuut.map(([x, z, h, s]) => ({ l: 'kuva', kuva: puuKuva('k', s, 'ihanne'), x, z, y: makiY(x, z) - 0.06, w: h * 0.55, h, til: 0.5, heil: kall ? [kall * h * 0.10 * (0.8 + 0.4 * hash1(x * 100)), 0] : undefined })),
    { l: 'kuva', kuva: kuva('talo_autio', 2400, 2286, (c, w, h) => M.talo(c, w, h, { tila: 'autio' })), x: 2.6, y: makiY(2.6, 6.5) - 0.30, z: 6.5, w: 2.0, h: 1.9, til: 0.25 },
    ...[[-4.6, -5.2, 7, 1.5, 2], [4.4, -5.6, 7.5, 1.6, 5]].map(([x, z, w, h, s]) => ({ l: 'kuva', kuva: kuva('kinos' + s, 1800, 420, (c, a, b) => M.kinos(c, a, b, { siemen: s })), x, z, y: makiY(x, z) - 1.0, w, h, jaa: true })),
    ...(T.hahmot || []), ...(T.lisat || []) ].filter(Boolean);
  for (const q of T.hahmot || []) tasot.push({ l: 'laikka', z: 10.65, x: q.x, pz: q.z, w: 1.5, d: 0.7, v: [0.005, 0.01, 0.03, 0.45] });
  if (T.pohja > 0.003) tasot.push({ l: 'kuva', kuva: kuva('pohjaT', 2000, 900, (c, w, h) => M.pohja(c, w, h, false)), x: 0, y: -10.6, z: -11.6, w: 30, h: 9.6, alfa: T.pohja, sumuK: 0 });
  if (T.hiut) for (const [aine, maara, siemen, koko, valke, tumma] of [[1, 15000, 3, 0.026, 7, ker(lin('#33456F'), 0.6)], [0, 9000, 4, 0.028, 0, [0.75, 0.8, 0.9]]]) tasot.push({ l: 'hiutaleet', keski: [0, -3.4, 0], sade: 11.8, korkeus: 15.5, maara, koko, aine, virta: T.hiut, siemen, valke, vaalea: [1, 1, 1], tumma, ...(T.hiutO || {}) });
  return { valo: { ymp: V.ymp, yla: V.yla, sumuV: V.sumuV, sumu: V.sumu, pisteet: (T.pisteet || []).slice(0, 3) }, maa: MAKI.maa, tasot, linssi: T.linssi ?? [0.035, 0.0011, 0.006, 0.7] };
}
export const MAKI_SISUS = (T) => ({ keski: MAKI.keski, sade: MAKI.sade, maailma: (kam) => makiMaailma({ ...T, valo: ulkoSumu(T.valo || VALOT.maki, kam), pohja: smooth(-12.6, -16, kam.z), linssi: null }) });

const PW = 0.80, PH = 1.0, PY0 = 0.80;
export const paikka = (n) => [PIHA.poyta.x + PAIKAT[n], maaY(PIHA.poyta.x, PIHA.poyta.z) + PY0, PIHA.poyta.z - 0.03];
const halk = {}; const halkeama = (n) => (halk[n] ||= M.halkeamat({ isa: 41, aiti: 52, sisko: 63 }[n], n === 'aiti' ? 5 : 7, { x: 0.58, y: { isa: 0.34, aiti: 0.37, sisko: 0.50 }[n], pituus: 0.42 }));
const posKuva = (n, k, kaanto = 0, han) => {
  const key = `${Math.round(k * 60)}|${Math.round(kaanto * 80)}`;
  const p = (c, w, h) => { M.posliini(c, w, h, n, 'keho'); M.posliini(c, w, h, n, 'paa', { kaanto }); if (k > 0) { c.save(); c.globalCompositeOperation = 'source-atop'; M.piirraHalkeamat(c, halkeama(n), k, w, h, 3.6, '#2A2A38', '#FFFFFF', 0.7); c.restore(); } };
  return k > 0 || kaanto ? elava('pos_' + n, 900, 1125, key, p) : kuva('pos_' + n, 900, 1125, p);
};
export function perhe(P0, t) {
  const P = P0 || {}, out = []; for (const n of ['isa', 'aiti', 'sisko', 'han']) {
    if ((P.poissa || []).includes(n) || (n === 'han' && !P.han)) continue; const [x, y, z] = paikka(n), s = n === 'sisko' ? 0.94 : 1, huoj = P.elaa ? Math.sin((P.huoju || 0) + { isa: 0, aiti: 2, sisko: 4, han: 1 }[n]) * 0.018 : 0;
    out.push({ l: 'kuva', kuva: posKuva(n, P.halki?.[n] || 0, P.paat?.[n] || 0), x, y, z, w: PW * s, h: PH * s, til: 0.9, kiilto: P.kiilto ?? 0.35, kier: huoj, kesk: [x, y], jarj: 1, savy: P.savyt?.[n] });
    if ((P.lumi ?? 0) > 0.01) out.push({ l: 'kuva', kuva: kuva('posL_' + n, 900, 1125, (c, w, h) => M.perheLumi(c, w, h, n)), x, y, z: z - 0.001, w: PW * s, h: PH * s, til: 0.6, alfa: P.lumi, jarj: 2 });
  }
  return out;
}
// sisko hajoaa: posliinin palat lentävät (paino, ilmanvastus nesteessä) ja jäävät lumeen
let palat = null;
export function sirpaleet(d) {
  if (d <= 0) return []; const [x0, y0, z0] = paikka('sisko'), s = 0.94;
  if (!palat) { const R = (i) => { let v = Math.sin(i * 127.1 + 3.7) * 43758.5453; return v - Math.floor(v); }; palat = []; const nx = 5, ny = 7;
    const pt = (i, j) => [(i + (i > 0 && i < nx ? (R(i * 13 + j * 7) - 0.5) * 0.8 : 0)) / nx, (j + (j > 0 && j < ny ? (R(i * 5 + j * 31 + 90) - 0.5) * 0.8 : 0)) / ny];
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const q = [pt(i, j), pt(i + 1, j), pt(i + 1, j + 1), pt(i, j + 1)]; for (const tri of [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]) palat.push({ tri, i: palat.length, v: [(R(palat.length + 400) - 0.5), R(palat.length + 500), R(palat.length + 600), R(palat.length + 700)] }); } }
  return palat.map((p) => {
    const cx = (p.tri[0][0] + p.tri[1][0] + p.tri[2][0]) / 3, cy = (p.tri[0][1] + p.tri[1][1] + p.tri[2][1]) / 3, [a, b, c1, d1] = p.v, w = 900, h = 1125, sx = Math.min(...p.tri.map((q) => q[0])), ex = Math.max(...p.tri.map((q) => q[0])), sy = Math.min(...p.tri.map((q) => q[1])), ey = Math.max(...p.tri.map((q) => q[1]));
    const k = kuva('pala' + p.i, Math.max(8, Math.ceil((ex - sx) * w) + 6), Math.max(8, Math.ceil((ey - sy) * h) + 6), (c, W, H) => { c.save(); c.translate(3 - sx * w, 3 - sy * h); M.polku(c, p.tri.map((q) => [q[0] * w, q[1] * h])); c.save(); c.clip(); M.posliini(c, w, h, 'sisko', 'keho'); M.posliini(c, w, h, 'sisko', 'paa'); c.globalCompositeOperation = 'source-atop'; c.strokeStyle = '#FFFFFF'; c.lineWidth = 5; M.polku(c, p.tri.map((q) => [q[0] * w, q[1] * h])); c.stroke(); c.restore(); c.restore(); });
    const tau = 1.1, u = 1 - Math.exp(-d / tau), vx = ((cx - 0.5) * 1.9 + a * 0.9), vy = (0.9 - cy) * 1.0 + 0.35 + b * 0.8, gy = 0.62; let X = x0 + (cx - 0.5) * PW * s + vx * u, Y = y0 + (1 - cy) * PH * s + (vy + gy * tau) * u * 1.0 - gy * d; const Z = z0 - 0.02 - (0.10 + 0.75 * c1) * u, my = maaY(X, Z) + 0.03; const alas = Y < my; if (alas) Y = my;
    const td = d1 * 6 + 0, kie = (a * 9) * (1 - Math.exp(-d / 2.2)), aW = (ex - sx) * PW * s, aH = (ey - sy) * PH * s;
    return { l: 'kuva', kuva: k, x: X, y: Y - aH / 2 * (alas ? 0.35 : 1), z: Z, w: aW * (k.w / (k.w - 6)), h: aH * (k.h / (k.h - 6)) * (alas ? 0.4 : 1), kier: alas ? a : kie + td * 0, kesk: [X, Y], til: 0.3, kiilto: 0.5, jaa: false };
  });
}
// kuula esineenä portaalla tai pöydällä: jalusta + lasi + hehku. sis = {keski, sade, maailma}
export function kuulaEsine(x, y, z, r, sis, o = {}) {
  if (o.D !== undefined) o = { ...o, hehku: (o.hehku ?? 0) * smooth(2.2 * r, 8 * r, o.D) };   // hohto kameran ja lasin välissä häviää lähellä
  return [{ l: 'kuva', kuva: kuva('jalusta', 1120, 420, M.jalusta), x, y: y - 0.04 * r, z: z + 0.001, w: r * 1.87, h: r * 0.70, til: 0.2 }, { l: 'kuula', x, y: y + r * 1.34, z, r, sisus: sis, jarj: 1, ...o }, { l: 'kehra', x, y: y + r * 1.34, z: z - r * 1.02, r: r * (o.hehkuR ?? 5), v: [...ker(lin('#FFC070'), 0.5 * (o.hehku ?? 0)), 0.5 * (o.hehku ?? 0)], pot: 2.6 }].filter(Boolean);
}
// askeljäljet: polku [[t, x, z], ...] -> läikkiä, kun askel on otettu
export function jaljet(polku, t, vali = 0.62, v = [0.07, 0.11, 0.24, 0.55]) {
  const out = []; let mat = 0, seur = 0.3, puoli = 1; for (let i = 0; i + 1 < polku.length; i++) { const [t0, x0, z0] = polku[i], [t1, x1, z1] = polku[i + 1], L = Math.hypot(x1 - x0, z1 - z0); if (L < 1e-4) continue; while (seur <= mat + L) { const u = (seur - mat) / L, tt = t0 + (t1 - t0) * u; if (tt > t) return out; const dx = (x1 - x0) / L, dz = (z1 - z0) / L; out.push({ l: 'laikka', z: 10.66, x: x0 + (x1 - x0) * u - dz * 0.09 * puoli, pz: z0 + (z1 - z0) * u + dx * 0.09 * puoli, w: 0.40, d: 0.20, kier: Math.atan2(dz, dx), v, pot: 0.8 }); puoli = -puoli; seur += vali; } mat += L; }
  return out;
}
// kävely polkua pitkin tasaisin askelin: palauttaa {x, z, asento, suunta}
export function kulje(polku, t, o = {}) {
  let mat = 0, x = polku[0][1], z = polku[0][2], s = 1, k = 0; for (let i = 0; i + 1 < polku.length; i++) { const [t0, x0, z0] = polku[i], [t1, x1, z1] = polku[i + 1], L = Math.hypot(x1 - x0, z1 - z0); if (t >= t1) { mat += L; x = x1; z = z1; if (L > 0.01 && Math.abs(x1 - x0) > 0.02) s = Math.sign(x1 - x0); continue; } if (t > t0) { const T0 = t1 - t0, d = t - t0, r = Math.min(0.5, T0 / 3); const V = 1 / (T0 - r); const u = d < r ? V * d * d / (2 * r) : d > T0 - r ? 1 - V * (T0 - d) ** 2 / (2 * r) : V * (d - r / 2); x = x0 + (x1 - x0) * u; z = z0 + (z1 - z0) * u; mat += L * u; if (Math.abs(x1 - x0) > 0.02) s = Math.sign(x1 - x0); k = L > 0.01 ? Math.min(1, d / r, (T0 - d) / r) : 0; } break; }
  return { x, z, matka: mat, suunta: s, k: smooth(0, 1, k) };
}
