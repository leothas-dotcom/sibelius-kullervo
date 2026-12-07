// MAAILMA3D – koekohtaus (P10): aito 3D-maailma maalatulla tyylillä, kamera kulkee maaston sisään. Jakso 0:26–0:52.
// Käyttö: visual/index.html?kohtaus=maailma3d   (OSA 1: kamera + maailma; hahmon kiinnitys ja ääniankkurit tulevat osassa 2)
//
// TEKNIIKKA: kaikki yhdessä fragment-shaderissa, säteenkulku (ei kirjastoja, ei geometriaa):
//   - maasto = korkeuskenttä (ranta, silokalliot, kumpareet, kaukaiset vaarat), säteenkulku + puolitus;
//   - järvi = taso y = 0, heijastus = toinen säde (sama koodi, "pomppu"-silmukka), väreily normaalina;
//   - männyt = 2D-ruudukko (8 m solut) jota säde käy läpi DDA:lla; jokaisessa solussa enintään yksi mänty, joka mahtuu
//     soluunsa, joten ensimmäinen osuma on lähin; puun muoto SDF:nä (runko, oksat, latvuslevyt) paikallisella kululla
//     rajaavan sylinterin sisällä. Kaukana (> PUU_KAUAS) metsä on korkeuskentän latvuskerros (LOD);
//   - maalaus: litteä perusväri + yksi varjopinta (N·L kynnys) + kylmä taivasvalo; ilmaperspektiivi ja matala usva
//     analyyttisenä korkeussumuna; ääriviiva toisessa passissa käänteissyvyyden (1/viewZ, tasolle lineaarinen)
//     poikkeamasta lähemmällä puolella reunaa; syvyys kulkee passista toiseen alfakanavassa (gCoC, dof pois).
//
// KAMERAN RAJAPINTA (muut kohtaukset: import { teeKamerapolku, kameraUniformit, KAMERA_GLSL, projisoi } from './maailma3d.js'):
//   const kam = teeKamerapolku(S, {
//     alku, loppu,            // aikaviite: sekunti | ankkurin id | cue-id | 'cue-id.loppu' | 'teema:<id>#<n>' (+ '.loppu')
//     avaimet: [{ paikka:[x,y,z], katse:[x,y,z], polttovali: mm (36x24-kenno), vauhti: suhteellinen vauhti tässä kohdassa }],
//     voima: { kanava, pohja, nolla, kerroin, massa, kitka, alkuReuna, loppuReuna, pidata: t => 0..1 } });
//   kam.tila(t) -> { paikka, katse, eteen, oikea, ylos, polttovali, fovY, fokus (= 1/tan(fovY/2)), u (0..1) }
//   Paikka kulkee keskeisen Catmull-Romin pitkin avainten läpi. Edistys u(t) = X(t)-X(alku) / X(loppu)-X(alku), missä
//   X = S.voima(F).paikka, F = max(0, pohja + kerroin*(kanava - nolla)) * pidata * reunaikkuna: ääni on voima (F = ma),
//   kamera lähtee levosta alussa ja saapuu täsmälleen loppuviitteeseen. Avaimen `vauhti` jakaa matkan: kaaren pituus
//   painotetaan 1/vauhti (korkealla nopeasti, runkojen välissä hitaasti); vauhti on paikan funktio, joten nopeus on jatkuva.
//   Ei rullaa (ylös = maailman y). kameraUniformit(kam.tila(t)) -> {uKamPos, uKamX, uKamY, uKamZ, uFokus}; GLSL:ssä
//   KAMERA_GLSL antaa uniformit ja sade(p) (p = rungon p-koordinaatti). projisoi(tila, [x,y,z], w, h) -> kanvaspiste.
//   window.camProbe(t) asetetaan (render/camcheck.mjs).
//
// ANKKURITAULUKKO (saannot 9; OSA 1: vain kamera)
//   näkyvä asia / liike        | cue / kanava                                     | aikavakio
//   kameran kulku polkua pitkin | alku cue aksentti_A_002, loppu tasanne_004.loppu | S.voima massa 6, kitka 2 (τ 3 s);
//                               | voima orkesteri_aanekkyys (pohja .12, nolla .55,  |   alkureuna 1,5 s, loppureuna 4 s
//                               |   kerroin 1.6); fermaatti_001: voima x0.3        |
//   (tuuli, väreily, sumun tiheys ja valon voima ovat osassa 1 vakioita: ei liikettä ilman ankkuria)
export const id = 'maailma3d';

const clamp = (x, a, b) => (x < a ? a : x > b ? b : x);
const smooth = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };

// ---------------------------------------------------------------- vektorit
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = (a) => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const neg = (a) => [-a[0], -a[1], -a[2]];

// ---------------------------------------------------------------- aikaviitteet
export function aikaViite(S, v) {
  if (typeof v === 'number') return v;
  const loppu = v.endsWith('.loppu');
  const id0 = loppu ? v.slice(0, -6) : v;
  if (id0.startsWith('teema:')) {
    const [tid, n] = id0.slice(6).split('#');
    const e = S.teemaEsiintymat(tid)[Number(n || 0)];
    if (!e) throw new Error(`teemaa ei löydy: ${v}`);
    return loppu ? e.loppu : e.alku;
  }
  const c = S.cue(id0);
  if (c) return loppu ? (c.loppu ?? c.t) : c.t;
  return S.aikaAnkkurista(v);
}

// ---------------------------------------------------------------- kamerapolku
function crSegmentti(P, i, u) {   // keskeinen Catmull-Rom (Barry–Goldman), solmut paikan (3 ensimmäistä komponenttia) mukaan
  const n = P.length;
  const p0 = i > 0 ? P[i - 1] : P[0].map((x, k) => 2 * x - P[1][k]);
  const p1 = P[i], p2 = P[i + 1];
  const p3 = i + 2 < n ? P[i + 2] : P[n - 1].map((x, k) => 2 * x - P[n - 2][k]);
  const dk = (a, b) => Math.max(Math.sqrt(Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2])), 1e-4);
  const t0 = 0, t1 = t0 + dk(p0, p1), t2 = t1 + dk(p1, p2), t3 = t2 + dk(p2, p3);
  const t = t1 + u * (t2 - t1);
  const L = (a, b, ta, tb) => a.map((x, k) => ((tb - t) * x + (t - ta) * b[k]) / (tb - ta));
  const A1 = L(p0, p1, t0, t1), A2 = L(p1, p2, t1, t2), A3 = L(p2, p3, t2, t3);
  return L(L(A1, A2, t0, t2), L(A2, A3, t1, t3), t1, t2);
}
export function kameraKannat(paikka, katse, polttovali) {
  const eteen = norm(sub(katse, paikka));
  const oikea = norm(cross([0, 1, 0], eteen));   // ruudun oikea (x oikealle, y ylös, z eteen)
  const ylos = cross(eteen, oikea);
  const fovY = 2 * Math.atan(12 / polttovali);
  return { paikka, katse, eteen, oikea, ylos, polttovali, fovY, fokus: 1 / Math.tan(fovY / 2) };
}
export function teeKamerapolku(S, o) {
  const t0 = aikaViite(S, o.alku), t1 = aikaViite(S, o.loppu);
  const av = o.avaimet.map((k) => [...k.paikka, ...k.katse, k.polttovali ?? 35, k.vauhti ?? 1]);
  const M = 400, n = av.length, nayt = [];
  for (let i = 0; i < n - 1; i++) for (let j = 0; j < M; j++) nayt.push(crSegmentti(av, i, j / M));
  nayt.push(av[n - 1]);
  const N = nayt.length, sig = new Float64Array(N), pit = new Float64Array(N);
  for (let i = 1; i < N; i++) {
    const a = nayt[i - 1], b = nayt[i];
    const ds = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
    pit[i] = pit[i - 1] + ds;
    sig[i] = sig[i - 1] + ds / Math.max(0.03, 0.5 * (a[7] + b[7]));
  }
  const vo = o.voima || {};
  const { kanava = 'orkesteri_aanekkyys', pohja = 0.15, nolla = 0, kerroin = 1, massa = 6, kitka = 2,
    alkuReuna = 1.5, loppuReuna = 4, pidata = () => 1 } = vo;
  const ikkuna = (t) => smooth(t0, t0 + alkuReuna, t) * (1 - smooth(t1 - loppuReuna, t1, t));
  const F = (t) => Math.max(0, pohja + kerroin * (S.kanava(kanava, t) - nolla)) * pidata(t) * ikkuna(t);
  const X = S.voima(F, { massa, kitka });
  const x0 = X.paikka(t0), x1 = X.paikka(t1);
  const edistys = (t) => clamp((X.paikka(t) - x0) / Math.max(x1 - x0, 1e-9), 0, 1);
  const kohta = (u) => {
    const s = u * sig[N - 1];
    let a = 0, b = N - 1;
    while (b - a > 1) { const m = (a + b) >> 1; if (sig[m] <= s) a = m; else b = m; }
    const f = (s - sig[a]) / Math.max(sig[b] - sig[a], 1e-12);
    return nayt[a].map((x, k) => x + (nayt[b][k] - x) * f);
  };
  const tila = (t) => {
    const u = edistys(t), v = kohta(u);
    return { ...kameraKannat(v.slice(0, 3), v.slice(3, 6), v[6]), u };
  };
  // avainten saapumishetket (raportointiin): u, jolla sig = avaimen kohta
  const avainU = Array.from({ length: n }, (_, i) => sig[Math.min(i * M, N - 1)] / sig[N - 1]);
  const uAika = (u) => { let a = t0, b = t1; for (let k = 0; k < 40; k++) { const m = 0.5 * (a + b); if (edistys(m) < u) a = m; else b = m; } return 0.5 * (a + b); };
  return { tila, t0, t1, pituus: pit[N - 1], nayt, avainAjat: avainU.map(uAika) };
}
export const kameraUniformit = (k) => ({ uKamPos: k.paikka, uKamX: k.oikea, uKamY: k.ylos, uKamZ: k.eteen, uFokus: k.fokus });
// maailman piste -> kanvaspiste (1080p-yksiköt, y alas) ja mittakaava (px / m); null jos kameran takana
export function projisoi(k, P, w = 1920, h = 1080) {
  const v = sub(P, k.paikka), z = dot(v, k.eteen);
  if (z < 0.2) return null;
  const s = k.fokus * (h / 2) / z;
  return { x: w / 2 + dot(v, k.oikea) * s, y: h / 2 - dot(v, k.ylos) * s, skaala: s, viewZ: z };
}
function kvaternio(c0, c1, c2) {   // sarakkeet -> [x,y,z,w]
  const [m00, m10, m20] = c0, [m01, m11, m21] = c1, [m02, m12, m22] = c2;
  const tr = m00 + m11 + m22;
  if (tr > 0) { const s = Math.sqrt(tr + 1) * 2; return [(m21 - m12) / s, (m02 - m20) / s, (m10 - m01) / s, 0.25 * s]; }
  if (m00 > m11 && m00 > m22) { const s = Math.sqrt(1 + m00 - m11 - m22) * 2; return [0.25 * s, (m01 + m10) / s, (m02 + m20) / s, (m21 - m12) / s]; }
  if (m11 > m22) { const s = Math.sqrt(1 + m11 - m00 - m22) * 2; return [(m01 + m10) / s, 0.25 * s, (m12 + m21) / s, (m02 - m20) / s]; }
  const s = Math.sqrt(1 + m22 - m00 - m11) * 2; return [(m02 + m20) / s, (m12 + m21) / s, 0.25 * s, (m10 - m01) / s];
}
export const kameraKoetin = (kamF, nimi) => (t) => {
  const k = kamF(t);
  return { q: kvaternio(neg(k.oikea), k.ylos, neg(k.eteen)), p: k.paikka, shot: nimi, cut: 0, trans: false };
};
export const KAMERA_GLSL = /* glsl */`
uniform vec3 uKamPos, uKamX, uKamY, uKamZ;
uniform float uFokus;
vec3 sade(vec2 p){ return normalize(uKamZ*uFokus + uKamX*p.x + uKamY*p.y); }
`;

// ---------------------------------------------------------------- maasto JS:ssä (sama kuin GLSL; float32-hash)
const F32 = new Float32Array(1), U32 = new Uint32Array(F32.buffer);
const fb = (x) => { F32[0] = x; return U32[0]; };
const fr = Math.fround;
const hashU = (x) => { x >>>= 0; x ^= x >>> 16; x = Math.imul(x, 0x7feb352d) >>> 0; x ^= x >>> 15; x = Math.imul(x, 0x846ca68b) >>> 0; x ^= x >>> 16; return x >>> 0; };
const h21 = (x, y) => hashU((fb(x) ^ hashU((fb(y) + 0x9e3779b9) >>> 0)) >>> 0) / 4294967295;
function vn(x, y) {
  const ix = Math.floor(x), iy = Math.floor(y), fx = x - ix, fy = y - iy;
  const ux = fx * fx * fx * (fx * (fx * 6 - 15) + 10), uy = fy * fy * fy * (fy * (fy * 6 - 15) + 10);
  const a = h21(ix, iy), b = h21(ix + 1, iy), c = h21(ix, iy + 1), d = h21(ix + 1, iy + 1);
  const ab = a + (b - a) * ux, cd = c + (d - c) * ux;
  return ab + (cd - ab) * uy;
}
function fbm2(x, y, oct) { let a = 0.5, s = 0; for (let i = 0; i < oct; i++) { s += a * vn(x, y); x = fr(fr(x * fr(2.03)) + fr(17.1)); y = fr(fr(y * fr(2.03)) + fr(17.1)); a *= 0.5; } return s; }
const sstep = (a, b, x) => smooth(a, b, x);
const rantaZ = (x) => 10 * (Math.sin(0.013 * x + 0.7) - 0.6442) + 6 * (Math.sin(0.041 * x + 2.1) - 0.8632)
  - 120 * Math.exp(-(((x + 200) / 85) ** 2)) + 70 * sstep(90, 300, x);
function segEt(px, pz, ax, az, bx, bz) {
  const vx = px - ax, vz = pz - az, wx = bx - ax, wz = bz - az;
  const h = clamp((vx * wx + vz * wz) / (wx * wx + wz * wz), 0, 1);
  return Math.hypot(vx - wx * h, vz - wz * h);
}

// ---------------------------------------------------------------- maailman asettelu
const KAYTAVA = [-3.5, -14, -0.6, 14, 1.0, 34];       // kameran käytävä rannasta aukiolle (xz-murtoviiva): ei ruudukkopuita
const AUKIO = { x: 3.0, z: 46.0, r: 7.0 };            // hahmon tuleva paikka (osa 2)
const kaytavaEt = (x, z) => Math.min(segEt(x, z, KAYTAVA[0], KAYTAVA[1], KAYTAVA[2], KAYTAVA[3]), segEt(x, z, KAYTAVA[2], KAYTAVA[3], KAYTAVA[4], KAYTAVA[5]));
function maastoRaaka(x, z) {
  const d = z - rantaZ(x);
  let h = -6 + 7.2 * sstep(-35, 10, d) + 0.035 * clamp(d, 0, 400);
  const km = sstep(-16, -3, d) * (1 - sstep(22, 55, d));
  const kay = sstep(1.5, 6, kaytavaEt(x, z));
  const k = vn(fr(fr(x * fr(0.045)) + fr(3.1)), fr(fr(z * fr(0.045)) + fr(3.1)));
  h += km * 3.4 * sstep(0.38, 0.86, k) * (0.3 + 0.7 * kay);
  h += (fbm2(fr(fr(x * fr(0.009)) + 7), fr(fr(z * fr(0.009)) + 7), 3) - 0.5) * 9 * sstep(5, 90, d);
  h += sstep(380, 1100, z) * (30 + 120 * fbm2(fr(fr(x * fr(0.0011)) + fr(1.7)), fr(fr(z * fr(0.0011)) + fr(1.7)), 3));
  return h;
}
AUKIO.y = maastoRaaka(AUKIO.x, AUKIO.z);
function maasto(x, z) {
  const h = maastoRaaka(x, z);
  const a = Math.hypot(x - AUKIO.x, z - AUKIO.z);
  return h + (AUKIO.y - h) * sstep(AUKIO.r * 1.25, AUKIO.r * 0.5, a);
}
// sankarimännyt käytävän varrella: [x, z, korkeus, latvuksen leveys, kallistus x, kallistus z]
const SANKARIT = [
  [-2.9, 15, 20, 1.45, 0.5, -0.3],
  [2.7, 22, 22, 1.55, -0.4, 0.4],
  [-4.8, 28, 18, 1.35, -0.6, 0.2],
  [5.4, 33, 19, 1.4, 0.5, 0.5],
  [-8.0, 4.0, 14, 1.6, -1.2, -2.6],   // rantamänty kalliolla, kallistuu järvelle
  [9.0, 9.0, 17, 1.5, 0.8, -1.0],
];

// kamera: avainten korkeus maasta (maa) tai absoluuttinen (y)
const POLKU = {
  alku: 'aksentti_A_002',          // A-aksentti juuri ennen 0:26: kamera lähtee levosta
  loppu: 'tasanne_004.loppu',      // pääteeman tasanne päättyy: kamera asettuu aukiolle
  voima: { kanava: 'orkesteri_aanekkyys', pohja: 0.12, nolla: 0.55, kerroin: 1.6, massa: 6, kitka: 2, alkuReuna: 1.5, loppuReuna: 4 },
  avaimet: [
    { xz: [-38, -245], y: 44, katse: [14, 2, 90], polttovali: 30, vauhti: 1.0 },
    { xz: [-22, -135], y: 21, katse: [8, 2, 75], polttovali: 30, vauhti: 0.75 },
    { xz: [-8, -42], y: 5.5, katse: [3, 3, 60], polttovali: 28, vauhti: 0.42 },
    { xz: [-3.0, -2], maa: 2.0, katse: [1.5, 3.2, 60], polttovali: 26, vauhti: 0.22 },
    { xz: [-0.4, 18], maa: 1.85, katse: [1.0, 2.6, 60], polttovali: 26, vauhti: 0.15 },
    { xz: [1.0, 33], maa: 1.7, katse: [-1.0, AUKIO.y + 1.6, 56], polttovali: 30, vauhti: 0.10 },
  ],
};
const FERM = { reuna: 0.2, jaljella: 0.3 };

// ---------------------------------------------------------------- GLSL
const YHT = KAMERA_GLSL + /* glsl */`
uniform float uVesiVaihe, uVesiA, uSumu, uValo;
uniform vec3 uSavy;            // OKLab a, b (perusmusteen ja taivasvalon sävy; myöhemmin liemi.js), voimakkuus
uniform vec4 uAukio;           // aukion keskus x, maan taso y, z, säde
uniform float uSankari[48];    // 6 x (x, y, z, korkeus, leveys, kallistus x, kallistus z, siemen)
uniform float uKaytava[6];

const vec3 VALO = vec3(-0.684, 0.2516, 0.684);   // lämmin horisonttivalo edestä vasemmalta, matalalla
const float FAR = 6000.0;
const float YMAX = 170.0;
const float YTOP = 62.0;
const float SOLU = 8.0;
const float JIT = 0.8;
const float PUU_KAUAS = 430.0;

float sq(float x){ return x*x; }
vec3 okl(float L, float C, float hAste){ return oklch(L, C, hAste*0.01745329); }
vec3 savyOk(float L, float k){ return oklabToLinear(vec3(L, uSavy.x*k, uSavy.y*k)); }

vec3 ymparisto(){ return savyOk(0.80, 1.1); }     // kylmä taivasvalo: varjopinta
vec3 lampo(){ return okl(0.70, 0.12, 60.0); }     // lämmin horisonttivalo
vec3 muste(){ return savyOk(0.26, 1.2); }

vec3 taivasPohja(vec3 rd){
  float e = clamp(rd.y, 0.0, 1.0);
  vec3 c = mix(savyOk(0.88, 0.35), savyOk(0.79, 0.95), smoothstep(0.0, 0.16, e));
  c = mix(c, savyOk(0.64, 1.5), smoothstep(0.14, 0.9, e));
  vec2 rz = rd.xz / max(length(rd.xz), 1e-4);
  float az = 0.5 + 0.5*dot(rz, normalize(VALO.xz));
  float g2 = pow(az, 2.5) * exp(-e/0.26);
  float g1 = pow(az, 8.0) * exp(-e/0.07);
  c = mix(c, okl(0.80, 0.065, 18.0), clamp(0.65*g2*uValo, 0.0, 0.8));
  c = mix(c, okl(0.92, 0.115, 78.0), clamp(1.1*g1*uValo, 0.0, 0.95));
  return c;
}
vec3 taivas(vec3 rd){
  vec3 c = taivasPohja(rd);
  if (rd.y > 0.01) {                       // litteät kerrospilvet (kaksi sävyä)
    vec2 q = rd.xz / rd.y;
    float n = fbm(vec2(q.x*0.45, q.y*1.9) + 4.0, 4);
    float m = smoothstep(0.585, 0.6, n) * smoothstep(0.012, 0.05, rd.y) * (1.0 - smoothstep(0.25, 0.6, rd.y));
    float n2 = fbm(vec2(q.x*0.45, q.y*1.9 + 0.06) + 4.0, 4);
    vec2 rz = rd.xz / max(length(rd.xz), 1e-4);
    float az = 0.5 + 0.5*dot(rz, normalize(VALO.xz));
    vec3 runko = mix(savyOk(0.70, 1.3), okl(0.76, 0.07, 30.0), pow(az, 3.0)*uValo);
    vec3 reuna = mix(savyOk(0.86, 0.6), okl(0.93, 0.10, 70.0), pow(az, 3.0)*uValo);
    vec3 pc = mix(runko, reuna, smoothstep(0.585, 0.6, n) * (1.0 - smoothstep(0.59, 0.605, n2)));
    c = mix(c, pc, m*0.9);
  }
  return c;
}
vec3 sumuVari(vec3 rd){
  vec3 c = taivasPohja(normalize(vec3(rd.x, 0.02 + 0.25*max(rd.y, 0.0), rd.z)));
  return mix(c, savyOk(0.90, 0.3), 0.25);
}
// läpäisy: ilmaperspektiivi + matala usva (tiheys exp(-y/HF)) analyyttisesti
float lapaisy(vec3 ro, vec3 rd, float t){
  float rg = 0.00020*uSumu;
  float r0 = 0.0065*uSumu;
  const float HF = 8.0;
  float k = rd.y/HF;
  float a = exp(-max(ro.y, 0.0)/HF);
  float I = abs(k) > 1e-5 ? a*(1.0 - exp(-k*t))/k : a*t;
  return exp(-(rg*t + r0*I));
}

// ---------- maasto ----------
float rantaZ(float x){
  return 10.0*(sin(0.013*x + 0.7) - 0.6442) + 6.0*(sin(0.041*x + 2.1) - 0.8632)
       - 120.0*exp(-sq((x + 200.0)/85.0)) + 70.0*smoothstep(90.0, 300.0, x);
}
float kaytavaEt(vec2 q){
  vec2 a = vec2(uKaytava[0], uKaytava[1]), b = vec2(uKaytava[2], uKaytava[3]), c = vec2(uKaytava[4], uKaytava[5]);
  return min(sdSegment(q, a, b), sdSegment(q, b, c));
}
float kallioK(vec2 q){ return valueNoise(q*0.045 + 3.1); }
float maasto(vec2 q){
  float d = q.y - rantaZ(q.x);
  float h = -6.0 + 7.2*smoothstep(-35.0, 10.0, d) + 0.035*clamp(d, 0.0, 400.0);
  float km = smoothstep(-16.0, -3.0, d) * (1.0 - smoothstep(22.0, 55.0, d));
  float kay = smoothstep(1.5, 6.0, kaytavaEt(q));
  h += km * 3.4*smoothstep(0.38, 0.86, kallioK(q)) * (0.3 + 0.7*kay);
  h += (fbm(q*0.009 + 7.0, 3) - 0.5) * 9.0 * smoothstep(5.0, 90.0, d);
  h += smoothstep(380.0, 1100.0, q.y) * (30.0 + 120.0*fbm(q*0.0011 + 1.7, 3));
  float a = length(q - uAukio.xz);
  return mix(h, uAukio.y, 1.0 - smoothstep(uAukio.w*0.5, uAukio.w*1.25, a));
}
float metsaMaski(vec2 q){
  float d = q.y - rantaZ(q.x);
  return smoothstep(4.0, 16.0, d);
}
// kaukainen metsä latvuskerroksena (LOD): kasvaa näkyviin PUU_KAUAS-rajalla
float latvus(vec2 q){
  float w = smoothstep(0.62*PUU_KAUAS, PUU_KAUAS, length(q - uKamPos.xz));
  if (w <= 0.0) return 0.0;
  float k = valueNoise(q*0.19);
  return w * metsaMaski(q) * (10.0 + 8.0*k*k);
}
float maastoL(vec2 q){ return maasto(q) + latvus(q); }

float marssi(vec3 ro, vec3 rd, float tmax, int nmax){
  float t = 0.0, tp = 0.0;
  if (ro.y > YMAX) { if (rd.y >= 0.0) return 1e9; t = (ro.y - YMAX)/(-rd.y); tp = t; }
  for (int i = 0; i < 260; i++){
    if (i >= nmax || t > tmax) break;
    vec3 p = ro + rd*t;
    if (p.y > YMAX && rd.y > 0.0) return 1e9;
    float h = p.y - maastoL(p.xz);
    if (h < 0.0) {
      float a = tp, b = t;
      for (int j = 0; j < 7; j++){ float m = 0.5*(a + b); vec3 pm = ro + rd*m; if (pm.y < maastoL(pm.xz)) b = m; else a = m; }
      return 0.5*(a + b);
    }
    tp = t;
    t += max(h*0.45, 0.02 + 0.022*t);
  }
  return 1e9;
}

// ---------- männyt ----------
float sdEllipsoidi(vec3 p, vec3 r){ float k0 = length(p/r); float k1 = length(p/(r*r)); return k0*(k0 - 1.0)/max(k1, 1e-6); }
float sdKapseli(vec3 p, vec3 a, vec3 b, float r){ vec3 pa = p - a, ba = b - a; float h = clamp(dot(pa, ba)/dot(ba, ba), 0.0, 1.0); return length(pa - ba*h) - r; }
// q suhteessa tyveen; h korkeus; lev latvuksen mittakaava (m); kal latvan siirtymä (m). m: 3 runko, 4 latvus, 7 oksa
float sdManty(vec3 q, float h, float s, float lev, vec2 kal, out float m){
  float yn = clamp(q.y/h, 0.0, 1.0);
  vec2 off = kal*yn*yn;
  float r = mix(0.26, 0.085, sqrt(yn)) * (h/20.0);
  float dR = length(q.xz - off) - r;
  dR = max(dR, max(-q.y - 1.5, q.y - 0.95*h));
  float dC = 1e9, dO = 1e9;
  for (int k = 0; k < 6; k++){
    float fk = float(k);
    vec3 hk = hash33(vec3(s*7.31, fk*1.7, 4.1));
    float yk = h*(0.63 + 0.064*fk + 0.035*(hk.x - 0.5));
    float ynk = yk/h;
    vec2 offk = kal*ynk*ynk;
    float a = s*TAU + fk*2.39996;
    float rho = k == 5 ? 0.15*lev : (0.38 + 0.62*hk.y)*lev;
    vec3 c = vec3(offk.x + cos(a)*rho, yk, offk.y + sin(a)*rho);
    vec3 rr = vec3(0.85 + 0.45*hk.z, 0.36 + 0.16*hk.x, 0.85 + 0.45*hk.y) * lev * (k == 5 ? 0.8 : 1.0);
    vec3 pq = q - c;
    float de = sdEllipsoidi(pq, rr);
    float ang = atan(pq.z, pq.x);
    de += 0.09*lev*(0.5 + 0.5*sin(ang*7.0 + fk*3.1 + s*11.0));          // rosoinen reuna: neulastupsut
    dC = smin(dC, de, 0.3*lev);
    if (k < 5) dO = min(dO, sdKapseli(q, vec3(offk.x, yk - 0.8*lev, offk.y), c - vec3(0.0, 0.12*lev, 0.0), 0.055*h/20.0));
  }
  m = 3.0;
  float d = dR;
  if (dO < d) { d = dO; m = 7.0; }
  if (dC < d) { d = dC; m = 4.0; }
  return d;
}
bool puuSolu(vec2 c, out vec4 B, out float s, out float lev, out vec2 kal){
  s = hash21(c + vec2(7.13, 1.7));
  vec2 xz = (c + 0.5)*SOLU + (hash22(c + 0.37) - 0.5)*2.0*JIT;
  B = vec4(0.0); lev = 1.0; kal = vec2(0.0);
  float d = xz.y - rantaZ(xz.x);
  if (d < 3.0) return false;
  if (s > mix(0.40, 0.72, smoothstep(6.0, 60.0, d))) return false;
  if (kaytavaEt(xz) < 2.9) return false;
  if (length(xz - uAukio.xz) < uAukio.w + 1.5) return false;
  for (int j = 0; j < 6; j++) if (length(xz - vec2(uSankari[j*8], uSankari[j*8 + 2])) < 4.5) return false;
  float s3 = hash21(c + vec2(1.9, 5.5));
  lev = mix(0.8, 1.0, hash21(c + 2.2));
  kal = (hash22(c + 4.4) - 0.5)*0.8;
  B = vec4(xz.x, maasto(xz), xz.y, mix(14.0, 22.0, s3));
  return true;
}
bool testaaPuu(vec3 ro, vec3 rd, vec4 B, float s, float lev, vec2 kal, float R, float tmin, float tmax, float pk, float tOff,
               out float tH, out vec3 nH, out float mH, out float ynH){
  vec3 oc = ro - B.xyz;
  float a = dot(rd.xz, rd.xz);
  if (a < 1e-8) return false;
  float b = dot(oc.xz, rd.xz);
  float cc = dot(oc.xz, oc.xz) - R*R;
  float disc = b*b - a*cc;
  if (disc < 0.0) return false;
  float sd = sqrt(disc);
  float ta = (-b - sd)/a, tb = (-b + sd)/a;
  float y0 = -1.5, y1 = B.w + 1.2;
  if (abs(rd.y) > 1e-6) { float u0 = (y0 - oc.y)/rd.y, u1 = (y1 - oc.y)/rd.y; ta = max(ta, min(u0, u1)); tb = min(tb, max(u0, u1)); }
  else if (oc.y < y0 || oc.y > y1) return false;
  ta = max(ta, tmin); tb = min(tb, tmax);
  if (ta >= tb) return false;
  float t = ta;
  for (int i = 0; i < 64; i++){
    vec3 q = oc + rd*t;
    float m;
    float d = sdManty(q, B.w, s, lev, kal, m);
    float eps = max(0.45*pk*(t + tOff), 0.002);
    if (d < eps) {
      tH = t; mH = m; ynH = q.y/B.w;
      vec3 n = vec3(0.0);
      float e = max(eps, 0.004);
      for (int k = 0; k < 4; k++){
        vec3 kk = vec3(float(((k + 3) >> 1) & 1), float((k >> 1) & 1), float(k & 1))*2.0 - 1.0;
        float mm;
        n += kk*sdManty(q + kk*e, B.w, s, lev, kal, mm);
      }
      nH = normalize(n);
      return true;
    }
    t += d*0.72;
    if (t > tb) return false;
  }
  return false;
}
// sankarit (6) + ruudukko DDA:lla; palauttaa lähimmän männyn
bool puut(vec3 ro, vec3 rd, float tmax, int nmax, float pk, float tOff, out float tH, out vec3 nH, out float mH, out float ynH, out float sH){
  tH = 1e9; bool osui = false;
  float t0 = 0.0, t1 = min(tmax, PUU_KAUAS);
  if (ro.y > YTOP) { if (rd.y >= 0.0) return false; t0 = (ro.y - YTOP)/(-rd.y); }
  if (rd.y > 0.0) t1 = min(t1, (YTOP - ro.y)/rd.y);
  if (t0 >= t1) return false;
  vec2 dd = rd.xz;
  dd.x = abs(dd.x) < 1e-6 ? 1e-6 : dd.x; dd.y = abs(dd.y) < 1e-6 ? 1e-6 : dd.y;
  vec2 c = floor((ro.xz + rd.xz*t0)/SOLU);
  vec2 st = sign(dd);
  vec2 tD = abs(SOLU/dd);
  vec2 tN = ((c + max(st, 0.0))*SOLU - ro.xz)/dd;
  for (int i = 0; i < 6 + 180; i++){
    bool sankari = i < 6;
    vec4 B; float s, lev, R; vec2 kal; bool ok;
    if (sankari) {
      int j = i*8;
      B = vec4(uSankari[j], uSankari[j + 1], uSankari[j + 2], uSankari[j + 3]);
      lev = uSankari[j + 4]; kal = vec2(uSankari[j + 5], uSankari[j + 6]); s = uSankari[j + 7];
      R = 2.4*lev + length(kal) + 0.3;
      ok = B.w > 0.0;
    } else {
      if (i - 6 >= nmax) break;
      ok = puuSolu(c, B, s, lev, kal);
      R = 3.2;
    }
    float tl, ml, yl; vec3 nl;
    if (ok && testaaPuu(ro, rd, B, s, lev, kal, R, t0, min(t1, tH), pk, tOff, tl, nl, ml, yl)) {
      tH = tl; nH = nl; mH = ml; ynH = yl; sH = s; osui = true;
      if (!sankari) break;
    }
    if (!sankari) {
      float tE = min(tN.x, tN.y);
      if (tE > min(t1, tH)) break;
      if (tN.x < tN.y) { c.x += st.x; tN.x += tD.x; } else { c.y += st.y; tN.y += tD.y; }
    }
  }
  return osui;
}

// ---------- maalaus ----------
// litteä perusväri + yksi varjopinta: kylmä taivasvalo aina, lämmin valo vain valoa kohti olevilla pinnoilla
vec3 valaise(vec3 base, vec3 n, float varjo){
  float lit = smoothstep(0.04, 0.12, dot(n, VALO)) * (1.0 - varjo);
  return base * (ymparisto() + lampo()*uValo*0.75*lit);
}
vec3 maaVari(vec3 p, vec3 n){
  float d = p.z - rantaZ(p.x);
  if (latvus(p.xz) > 2.0) return okl(0.40, 0.055, 150.0);            // kaukainen metsä
  float km = smoothstep(-16.0, -3.0, d) * (1.0 - smoothstep(22.0, 55.0, d));
  float kal = km*smoothstep(0.38, 0.86, kallioK(p.xz));
  vec3 kanerva = okl(0.52, 0.05, 22.0), puolukka = okl(0.55, 0.06, 128.0);
  vec3 g = mix(kanerva, puolukka, smoothstep(0.42, 0.58, valueNoise(p.xz*0.11 + 9.0)));
  vec3 graniitti = mix(okl(0.71, 0.024, 38.0), okl(0.80, 0.03, 112.0), smoothstep(0.56, 0.62, valueNoise(p.xz*0.3)) * smoothstep(0.7, 0.95, n.y));
  vec3 c = mix(g, graniitti, smoothstep(0.25, 0.45, kal + 0.6*(1.0 - smoothstep(0.4, 1.2, p.y))*km));
  c = mix(c, okl(0.50, 0.02, 50.0), 1.0 - smoothstep(0.15, 0.45, p.y));      // märkä rantakaista
  float a = length(p.xz - uAukio.xz);
  c = mix(c, okl(0.70, 0.06, 92.0), 1.0 - smoothstep(uAukio.w*0.6, uAukio.w*1.1, a));   // aukion kuiva heinä
  return c;
}
vec3 puuVari(float m, float yn, float s){
  if (m < 3.5) return mix(okl(0.43, 0.03, 48.0), okl(0.64, 0.105, 58.0), smoothstep(0.25, 0.45, yn + 0.06*(s - 0.5)));
  if (m < 4.5) return okl(0.50 + 0.05*(s - 0.5), 0.085, 132.0);
  return okl(0.38, 0.04, 45.0);
}
float aallot(vec2 q){
  float ph = uVesiVaihe;
  return valueNoise(vec2(q.x*0.07, q.y*0.6 - ph*0.35)) + 0.5*valueNoise(vec2(q.x*0.16 + 3.0, q.y*1.4 - ph*0.8));
}
`;

// ---------------- 1. peruskerros: koko maailma (taivas, maasto, järvi heijastuksineen, männyt, sumu) ----------------
export const frag = YHT + /* glsl */`
vec3 kohtaus(vec2 p, vec2 uv){
  vec3 ro = uKamPos, rd = sade(p);
  float cz = dot(rd, uKamZ);
  float pk = 2.0/(uFokus*uRes.y);
  vec3 col = vec3(0.0), kerr = vec3(1.0);
  float syv = 0.0, hRaja = 1e3, tOff = 0.0;
  for (int b = 0; b < 2; b++){
    float tW = (b == 0 && rd.y < 0.0 && ro.y > 0.0) ? -ro.y/rd.y : 1e9;
    float tLim = min(tW, FAR);
    float tP, mP, yP, sP; vec3 nP;
    bool puu = puut(ro, rd, tLim, b == 0 ? 150 : 50, pk, tOff, tP, nP, mP, yP, sP);
    float tM = marssi(ro, rd, puu ? tP : tLim, b == 0 ? 240 : 120);
    int laji = 0; float t = 1e9;
    if (tM < 1e8 && (!puu || tM < tP)) { laji = 1; t = tM; }
    else if (puu) { laji = 2; t = tP; }
    else if (tW < 1e8) { laji = 3; t = tW; }
    if (laji == 0) { col += kerr*taivas(rd); break; }
    vec3 pos = ro + rd*t;
    float T = lapaisy(ro, rd, t);
    col += kerr*(1.0 - T)*sumuVari(rd);
    kerr *= T;
    if (b == 0) syv = 1.0/(t*cz);
    if (laji == 3) {
      float A = uVesiA*exp(-t/160.0);
      float e = 0.05;
      float h0 = aallot(pos.xz), hx = aallot(pos.xz + vec2(e, 0.0)), hz = aallot(pos.xz + vec2(0.0, e));
      vec3 n = normalize(vec3((h0 - hx)/e*A, 1.0, (h0 - hz)/e*A));
      float syvyys = -maasto(pos.xz);
      if (b == 0) hRaja = -syvyys;
      float ct = clamp(-dot(rd, n), 0.0, 1.0);
      float Fr = mix(0.28, 1.0, pow(1.0 - ct, 3.0));
      vec3 syva = savyOk(0.40, 1.3);
      vec3 matala = mix(okl(0.55, 0.03, 60.0)*ymparisto(), syva, smoothstep(0.0, 1.4, syvyys));
      col += kerr*(1.0 - Fr)*matala;
      kerr *= Fr*0.92;
      vec3 r = reflect(rd, n); r.y = max(r.y, 0.004);
      ro = pos + vec3(0.0, 0.02, 0.0); rd = normalize(r); tOff = t;
      continue;
    }
    vec3 c;
    if (laji == 1) {
      float e = max(0.03, 0.0012*(t + tOff));
      float h0 = maastoL(pos.xz);
      vec3 n = normalize(vec3(h0 - maastoL(pos.xz + vec2(e, 0.0)), e, h0 - maastoL(pos.xz + vec2(0.0, e))));
      if (b == 0) hRaja = pos.y;
      c = valaise(maaVari(pos, n), n, 0.0);
    } else {
      c = valaise(puuVari(mP, yP, sP), nP, 0.0);
    }
    col += kerr*c;
    break;
  }
  // rantaviiva: ohut muste vesirajassa (maaston korkeuden nollakohta ruudulla)
  float fw = fwidth(hRaja);
  float rv = hRaja < 999.0 ? 1.0 - smoothstep(0.7, 1.7, abs(hRaja)/max(fw, 1e-5)*uPx) : 0.0;
  col = mix(col, mix(muste(), col, 0.35), rv*0.8);
  gCoC = syv;                 // käänteissyvyys alfaan ääriviivapassia varten (dof pois)
  return col;
}`;

// ---------------- 2. ääriviiva: käänteissyvyyden poikkeama reunan lähemmällä puolella ----------------
const VIIVA = YHT + /* glsl */`
vec4 kerros(vec2 p, vec2 uv){
  ivec2 ic = ivec2(gl_FragCoord.xy);
  float zc = texelFetch(uEdellinen, ic, 0).a;
  if (zc <= 0.0) return vec4(0.0);
  float D = 1.0/zc;
  float r = clamp(14.0/D, 1.0, 3.2)/uPx;           // viivan leveys: etuala ~3 px, kaukana 1 px (1080p)
  vec2 tx = 1.0/uRes, c0 = (vec2(ic) + 0.5)*tx;
  float reuna = 0.0;
  for (int i = 0; i < 4; i++){
    vec2 su = i == 0 ? vec2(1.0, 0.0) : (i == 1 ? vec2(0.0, 1.0) : (i == 2 ? vec2(0.7071, 0.7071) : vec2(0.7071, -0.7071)));
    vec2 o = su*r*tx;
    float a1 = texture(uEdellinen, c0 + o).a, a2 = texture(uEdellinen, c0 - o).a;
    reuna = max(reuna, smoothstep(0.05, 0.14, (zc - 0.5*(a1 + a2))/zc));
  }
  vec3 rd = sade(p);
  float T = lapaisy(uKamPos, rd, D/max(dot(rd, uKamZ), 1e-3));
  float L = reuna*mix(0.12, 0.9, T);
  return vec4(muste()*L, L);
}`;

export const kerrokset = [{ nimi: 'viiva', frag: VIIVA }];

// ---------------------------------------------------------------- data -> uniformit
let V = null;
function valmistele(S) {
  if (V && V.S === S) return V;
  const fermaatit = S.cuet('fermaatti');
  const ferm = (t) => {
    let v = 0;
    for (const f of fermaatit) {
      if (t < f.alku - FERM.reuna || t > f.loppu + FERM.reuna) continue;
      v = Math.max(v, smooth(f.alku - FERM.reuna, f.alku, t) * (1 - smooth(f.loppu, f.loppu + FERM.reuna, t)));
    }
    return v;
  };
  const pidata = (t) => 1 - (1 - FERM.jaljella) * ferm(t);
  const avaimet = POLKU.avaimet.map((k) => ({
    paikka: [k.xz[0], k.maa !== undefined ? maasto(k.xz[0], k.xz[1]) + k.maa : k.y, k.xz[1]],
    katse: k.katse, polttovali: k.polttovali, vauhti: k.vauhti,
  }));
  const kam = teeKamerapolku(S, { alku: POLKU.alku, loppu: POLKU.loppu, avaimet, voima: { ...POLKU.voima, pidata } });
  // tarkistukset: maavara ja kääntönopeus (tulostuu renderin lokiin)
  let maavara = 1e9, kaanto = 0, kaantoT = 0;
  for (const v of kam.nayt) maavara = Math.min(maavara, v[1] - Math.max(0, maasto(v[0], v[2])));
  for (let t = kam.t0; t < kam.t1; t += 1 / 30) {
    const a = kam.tila(t).eteen, b = kam.tila(t + 1 / 30).eteen;
    const deg = Math.acos(clamp(dot(a, b), -1, 1)) * 180 / Math.PI * 30;
    if (deg > kaanto) { kaanto = deg; kaantoT = t; }
  }
  console.log(`maailma3d: polku ${kam.pituus.toFixed(1)} m, ${kam.t0.toFixed(2)}-${kam.t1.toFixed(2)} s, avainten ajat ${kam.avainAjat.map((x) => x.toFixed(1)).join(' ')}, maavara min ${maavara.toFixed(2)} m, kääntö max ${kaanto.toFixed(2)} °/s @ ${kaantoT.toFixed(2)}`);
  const sankarit = new Float32Array(48);
  SANKARIT.forEach(([x, z, h, lev, kx, kz], i) => sankarit.set([x, maasto(x, z), z, h, lev, kx, kz, 0.13 + 0.17 * i], i * 8));
  V = { S, kam, sankarit };
  return V;
}

const SAVY = { C: 0.05, h: 250 };   // kylmä sininen hämärä; osassa 2 liemi.js
export function uniformit(t, S) {
  const v = valmistele(S);
  const k = v.kam.tila(t);
  return {
    ...kameraUniformit(k),
    uVesiVaihe: 0, uVesiA: 0.06, uSumu: 1.0, uValo: 1.0,
    uSavy: [SAVY.C * Math.cos(SAVY.h * Math.PI / 180), SAVY.C * Math.sin(SAVY.h * Math.PI / 180), 1],
    uAukio: [AUKIO.x, AUKIO.y, AUKIO.z, AUKIO.r],
    uSankari: v.sankarit,
    uKaytava: new Float32Array(KAYTAVA),
  };
}

export function alusta(S) {
  const v = valmistele(S);
  window.camProbe = kameraKoetin(v.kam.tila, id);
}

export function laatu() {
  return { vinjetti: 0.16, rae: 0.006, hehku: { voimakkuus: 0 } };
}
