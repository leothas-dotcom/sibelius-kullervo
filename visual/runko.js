// Tyylineutraali renderöintirunko (Kullervo). WebGL2, ei kirjastoja. Sopimus: docs/tyokalut.md §5, ohje: visual/RUNKO.md.
// Julkinen: window.sceneReady / sceneError / duration / seek(t) / contextOk() / S. seek(t) on puhdas aikafunktio.
// Putki: kohtaus(kerrokset) -> RGBA16F (lineaarinen HDR) -> alinäytteiden keskiarvo (liike-epäterävyys + jitter, RGBA16F-kertymä)
//        -> [syväterävyys] -> [hehku] -> sävykäyrä -> vinjetti -> sRGB -> filmirae + dither.
import { lataa, hash1 } from './data.js';
import { GLSL_KIRJASTO } from './glsl.js';
import { aikajanat } from './aikajana.js';
import { valmistele } from './pino.js';

// ---- Kuvanlaadun parametrit (yhdessä paikassa). Kohtaus voi ylikirjoittaa: export function laatu(t, S, param) -> {osa: arvo} ----
export const LAATU = {
  alinaytteet: 8,        // ajalliset alinäytteet / ruutu (URL ?ali=N; esikatselu oletus 1)
  suljin: 0.5,           // suljinaika ruutuvälin osana: 0.5 = 180 astetta = 1/60 s (30 fps); keskitetty hetkeen t
  jitter: 1.0,           // alipikselin jitterin leveys pikseleinä (Halton + ruutukohtainen kierto); 0 = pois
  ajanJitter: 1.0,       // alinäytteen paikka sen omalla ajanjaksolla: 0 = keskellä (askelkuviot nopeassa liikkeessä), 1 = satunnaistettu (siemen = ruutu)
  hehku: { voimakkuus: 0.03, kynnys: 1.0, polvi: 0.5 },   // vain HDR-arvoille (>kynnys); 0 = pois, ohitetaan kokonaan
  dof: { paalla: false, maksimiSade: 10, naytteet: 64 },  // gCoC (etumerkillinen, 1080p-px) alfassa; maksimiSade = suurin sumeussäde 1080p-px:inä
  savy: { tila: 'neutraali', voimakkuus: 1.0, valotus: 1.0, kontrasti: 0.0 },   // tila: neutraali | agx | aces; valotus = lineaarinen kerroin
  rae: 0.010,            // filmirakeen amplitudi (sRGB 0..1); siemen = ruutunumero; sinikohinatyyppinen (ylipäästö)
  raeKoko: 1.0,          // rakeen jyvän koko 1080p-pikseleinä (skaalautuu resoluution mukana)
  dither: 1.0,           // kolmiodither, 1 = ±1/255
  vinjetti: 0.22, vinjettiAlku: 0.45, vinjettiLoppu: 1.15,
  haivytysAika: 0.6,     // tekstin sisään/ulos-häivytys (s)
};
export const JALKIKASITTELY = LAATU;   // vanha nimi
const FPS = 30;
const q = new URLSearchParams(location.search);
const MODE = q.get('mode') || 'render';
const DATA = q.get('data') || 'build/kullervo1';
const HAIV = Number(q.get('haivytys') || 0), HAIV_LOPPU = Number(q.get('loppuaika') || 0);   // render.mjs --fade-out
// URL-ohitukset (testaus): ?ali=N &suljin=0.5 &dof=1 &savy=agx|aces|neutraali &hehku=0.1 &kohtaus=<id>
const ALI = Math.max(1, Math.round(q.has('ali') ? Number(q.get('ali')) : (MODE === 'preview' ? 1 : LAATU.alinaytteet)));
if (q.has('suljin')) LAATU.suljin = Number(q.get('suljin'));
if (q.has('dof')) LAATU.dof.paalla = q.get('dof') !== '0';
if (q.has('savy')) LAATU.savy.tila = q.get('savy');
if (q.has('hehku')) LAATU.hehku.voimakkuus = Number(q.get('hehku'));
window.LAATU = LAATU;

const canvas = document.getElementById('c');
const kehys = document.getElementById('k');
const tekstiEl = document.getElementById('teksti');
let gl = null, kontekstiKadonnut = false;
window.contextOk = () => !!gl && !kontekstiKadonnut && !gl.isContextLost();

const smooth = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
const yhdista = (a, b) => {          // matala + yksi taso syvä yhdistäminen
  if (!b) return a;
  const o = { ...a };
  for (const k in b) o[k] = (b[k] && typeof b[k] === 'object' && !Array.isArray(b[k]) && a[k] && typeof a[k] === 'object') ? { ...a[k], ...b[k] } : b[k];
  return o;
};

// ---------- GL-apurit ----------
const VERT = `#version 300 es
out vec2 vUv;
void main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); vUv = p; gl_Position = vec4(p*2.0-1.0, 0.0, 1.0); }`;

function kaanna(tyyppi, src, nimi) {
  const s = gl.createShader(tyyppi);
  gl.shaderSource(s, src); gl.compileShader(s);
  if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(`shader ${nimi}: ${gl.getShaderInfoLog(s)}`);
  return s;
}
function ohjelma(frag, nimi) {
  const p = gl.createProgram();
  gl.attachShader(p, kaanna(gl.VERTEX_SHADER, VERT, nimi + '.vert'));
  gl.attachShader(p, kaanna(gl.FRAGMENT_SHADER, frag, nimi + '.frag'));
  gl.linkProgram(p);
  if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(`link ${nimi}: ${gl.getProgramInfoLog(p)}`);
  return { p, loc: new Map() };
}
function lok(o, nimi) { if (!o.loc.has(nimi)) o.loc.set(nimi, gl.getUniformLocation(o.p, nimi)); return o.loc.get(nimi); }
function aseta(o, nimi, v) {
  const l = lok(o, nimi);
  if (l === null) return;
  if (typeof v === 'number') gl.uniform1f(l, v);
  else if (typeof v === 'boolean') gl.uniform1i(l, v ? 1 : 0);
  else if (ArrayBuffer.isView(v)) gl.uniform1fv(l, v);                 // float[N]
  else if (v.length === 1) gl.uniform1f(l, v[0]);
  else if (v.length === 2) gl.uniform2f(l, v[0], v[1]);
  else if (v.length === 3) gl.uniform3f(l, v[0], v[1], v[2]);
  else if (v.length === 4) gl.uniform4f(l, v[0], v[1], v[2], v[3]);
  else throw new Error(`uniformi ${nimi}: pituus ${v.length} (käytä Float32Array float[N]:lle)`);
}
const asetaI = (o, nimi, v) => { const l = lok(o, nimi); if (l !== null) gl.uniform1i(l, v); };
const sido = (o, nimi, yksikko, tex) => { gl.activeTexture(gl.TEXTURE0 + yksikko); gl.bindTexture(gl.TEXTURE_2D, tex); asetaI(o, nimi, yksikko); };

// ---------- kohtauksen shaderit ----------
const KOHTAUS_OTSIKKO = `#version 300 es
precision highp float; precision highp int; precision highp sampler2D;
uniform float uAika; uniform vec2 uRes; uniform float uJaksoEdistyminen;
uniform float uPx;       // yhden näytön pikselin koko 1080p-yksiköissä (1080/uRes.y): 1 @1080p, 0.5 @2160p
uniform vec2 uJitter;    // alipikselin jitter (runko lisää; kohtaus saa p/uv valmiiksi jitteröitynä)
uniform vec3 uKamera;    // x,y: kameran siirto (p-yksiköt), z: zoom (1 = ei); käytä parallaksi(p, syvyys)
uniform sampler2D uEdellinen; uniform float uOnEdellinen;
in vec2 vUv; out vec4 outColor;
float gCoC = 1e9;        // kohtaus voi asettaa sumeusarvon (1080p-px) -> alfakanava (syväterävyys): + = taustaa (kaukana), - = etualaa, |arvo| = säde; 1e9 = ei muutosta
`;
const KOHTAUS_PERUSKERROS = `
vec4 kerros(vec2 p, vec2 uv){ return vec4(max(kohtaus(p, uv), 0.0), 1.0); }
`;
const KOHTAUS_LOPPU = `
void main(){
  vec2 fc = gl_FragCoord.xy + uJitter;
  vec2 uv = fc / uRes;
  vec2 p = (uv - 0.5) * vec2(uRes.x / uRes.y, 1.0) * 2.0;   // y -1..1, x -aspect..aspect
  vec4 k = kerros(p, uv);                                    // esikerrottu rgb + peitto
  k = clamp(k, 0.0, 1000.0); if (k.a != k.a) k = vec4(0.0);
  vec4 e = uOnEdellinen > 0.5 ? texelFetch(uEdellinen, ivec2(gl_FragCoord.xy), 0) : vec4(0.0);
  float a = clamp(k.a, 0.0, 1.0);
  outColor.rgb = e.rgb * (1.0 - a) + k.rgb;
  outColor.a = gCoC > 1e8 ? e.a : mix(e.a, gCoC, smoothstep(0.05, 0.35, a));   // reunan AA-pikselit saavat etualan sumeuden (terävät reunat säilyvät)
}`;

// ---------- jälkikäsittelyn shaderit ----------
const PRE = `#version 300 es
precision highp float; precision highp int; precision highp sampler2D;
in vec2 vUv; out vec4 outColor;
uint hashU(uint x){ x ^= x >> 16u; x *= 0x7feb352du; x ^= x >> 15u; x *= 0x846ca68bu; x ^= x >> 16u; return x; }
float h01(uint x){ return float(hashU(x) >> 8u) * (1.0/16777216.0); }
`;
const COMBINE_FRAG = PRE + `
uniform sampler2D uA; uniform sampler2D uB; uniform float uWa, uWb;
void main(){
  ivec2 q = ivec2(gl_FragCoord.xy); vec4 c = vec4(0.0);
  if (uWa > 0.0) c += texelFetch(uA, q, 0) * uWa;
  if (uWb > 0.0) c += texelFetch(uB, q, 0) * uWb;
  outColor = c;
}`;
// Syväterävyys: kerätty bokeh (scatter-as-gather). Näytteen vaikutus = peittääkö sen sumeusympyrä tämän pikselin; energia jaetaan alalla.
const DOF_FRAG = PRE + `
uniform sampler2D uSrc; uniform float uRmax; uniform float uSkaala; uniform int uK; uniform uint uRuutu;
void main(){
  ivec2 q = ivec2(gl_FragCoord.xy); ivec2 sz = textureSize(uSrc, 0);
  vec4 c0 = texelFetch(uSrc, q, 0);
  float cc = c0.a * uSkaala;                     // etumerkillinen: + tausta, - etuala
  float r0 = min(abs(cc), uRmax);
  float w0 = 1.0 / max(1.0, r0 * r0);
  vec3 acc = c0.rgb * w0; float ws = w0;
  float ang0 = 6.2831853 * h01(uint(q.x) + 0x9e3779b9u * uint(q.y + 1) + uRuutu * 0x85ebca6bu);
  for (int i = 0; i < 128; i++) {
    if (i >= uK) break;
    float f = (float(i) + 0.5) / float(uK);
    float r = uRmax * sqrt(f), a = ang0 + 2.39996323 * float(i);
    ivec2 qs = clamp(q + ivec2(floor(r * vec2(cos(a), sin(a)) + 0.5)), ivec2(0), sz - 1);
    vec4 s = texelFetch(uSrc, qs, 0);
    float cs = s.a * uSkaala;
    float rs = min(abs(cs), uRmax);
    float re = cs > cc ? min(rs, r0 + 1.0) : rs;   // kauempi näyte ei levitä pikselille, joka on terävämpi/lähempänä (ei taustan vuotoa terävän päälle)
    float cov = clamp(re - r + 0.5, 0.0, 1.0);
    float w = cov / max(1.0, rs * rs);
    acc += s.rgb * w; ws += w;
  }
  outColor = vec4(acc / ws, c0.a);
}`;
const BLOOM_FRAG = PRE + `
uniform sampler2D uSrc; uniform vec2 uTexel; uniform float uEnsimmainen, uKynnys, uPolvi;
vec3 th(vec3 c){
  if (uEnsimmainen < 0.5) return c;
  float m = max(c.r, max(c.g, c.b)), k = max(uPolvi, 1e-4);
  float s = clamp(m - uKynnys + k, 0.0, 2.0 * k); s = s * s / (4.0 * k);
  return c * (max(s, m - uKynnys) / max(m, 1e-4));
}
void main(){
  vec3 c = th(texture(uSrc, vUv + uTexel * vec2(-1.0, -1.0)).rgb) + th(texture(uSrc, vUv + uTexel * vec2(1.0, -1.0)).rgb)
         + th(texture(uSrc, vUv + uTexel * vec2(-1.0, 1.0)).rgb) + th(texture(uSrc, vUv + uTexel * vec2(1.0, 1.0)).rgb);
  outColor = vec4(0.25 * c, 1.0);
}`;
const FINAL_FRAG = PRE + `
uniform sampler2D uSrc; uniform sampler2D uB1, uB2, uB3, uB4;
uniform float uHehku; uniform vec2 uRes; uniform uint uRuutu;
uniform float uValotus, uHaivytys, uSavyV, uKontrasti;
uniform int uTila;
uniform float uRae, uRaeKoko, uDither, uVin, uVinA, uVinB;
vec3 toSrgb(vec3 c){ c = max(c, 0.0); return mix(c*12.92, 1.055*pow(c, vec3(1.0/2.4)) - 0.055, step(0.0031308, c)); }
// Khronos PBR Neutral: identtinen tummissa/keskisävyissä, pehmeä polvi ja desaturaatio vain yli ~0.76
vec3 neutraali(vec3 c){
  const float start = 0.76, desat = 0.15;
  float x = min(c.r, min(c.g, c.b));
  float off = x < 0.08 ? x - 6.25*x*x : 0.04;
  c -= off;
  float peak = max(c.r, max(c.g, c.b));
  if (peak < start) return c;
  const float d = 1.0 - start;
  float np = 1.0 - d*d / (peak + d - start);
  c *= np / peak;
  float g = 1.0 - 1.0 / (desat * (peak - np) + 1.0);
  return mix(c, vec3(np), g);
}
vec3 agxKontrasti(vec3 x){ vec3 x2 = x*x, x4 = x2*x2; return 15.5*x4*x2 - 40.14*x4*x + 31.96*x4 - 6.868*x2*x + 0.4298*x2 + 0.1191*x - 0.00232; }
vec3 agx(vec3 c){
  const mat3 S2R = mat3(vec3(0.6274039, 0.0690973, 0.0163914), vec3(0.3292830, 0.9195405, 0.0880133), vec3(0.0433131, 0.0113612, 0.8955953));
  const mat3 R2S = mat3(vec3(1.6604910, -0.1245505, -0.0181508), vec3(-0.5876411, 1.1328999, -0.1005789), vec3(-0.0728499, -0.0083494, 1.1187297));
  const mat3 IN = mat3(vec3(0.856627153315983, 0.137318972929847, 0.11189821299995), vec3(0.0951212405381588, 0.761241990602591, 0.0767994186031903), vec3(0.0482516061458583, 0.101439036467562, 0.811302368396859));
  const mat3 OUT = mat3(vec3(1.1271005818144368, -0.1413297634984383, -0.14132976349843826), vec3(-0.11060664309660323, 1.157823702216272, -0.11060664309660294), vec3(-0.016493938717834573, -0.016493938717834257, 1.2519364065950405));
  c = IN * (S2R * c);
  c = clamp((log2(max(c, 1e-10)) + 12.47393) / 16.500, 0.0, 1.0);
  c = OUT * agxKontrasti(c);
  c = pow(max(c, 0.0), vec3(2.2));
  return clamp(R2S * c, 0.0, 1.0);
}
vec3 aces(vec3 x){ return clamp((x*(2.51*x + 0.03)) / (x*(2.43*x + 0.59) + 0.14), 0.0, 1.0); }
vec3 savy(vec3 c){
  vec3 n = neutraali(c);
  if (uTila == 1) return mix(n, agx(c), uSavyV);
  if (uTila == 2) return mix(n, aces(c), uSavyV);
  return n;
}
float hn(ivec2 p, uint f){ return h01(uint(p.x) + 0x9e3779b9u * uint(p.y + 4096) + f * 0x85ebca6bu); }
// sinikohinatyyppinen: valkoisen kohinan ylipäästö (keskus - naapurien keskiarvo), keskihajonta = tasajakauma [-0.5, 0.5]
float sini(ivec2 p, uint f){
  float s = hn(p + ivec2(1,0), f) + hn(p - ivec2(1,0), f) + hn(p + ivec2(0,1), f) + hn(p - ivec2(0,1), f);
  return (hn(p, f) - 0.25 * s) * 0.894;
}
void main(){
  ivec2 q = ivec2(gl_FragCoord.xy);
  vec3 c = texelFetch(uSrc, q, 0).rgb;
  if (uHehku > 0.0) c += uHehku * (texture(uB1, vUv).rgb * 0.2 + texture(uB2, vUv).rgb * 0.3 + texture(uB3, vUv).rgb * 0.3 + texture(uB4, vUv).rgb * 0.2);
  c *= uValotus * uHaivytys;
  c = savy(c);
  vec2 d = (vUv - 0.5) * vec2(uRes.x / uRes.y, 1.0);
  c *= 1.0 - uVin * smoothstep(uVinA, uVinB, length(d));
  c = toSrgb(c);
  c = mix(c, c*c*(3.0 - 2.0*c), uKontrasti);
  float lum = dot(c, vec3(0.2126, 0.7152, 0.0722));
  float cell = max(1.0, floor(uRaeKoko * uRes.y / 1080.0 + 0.5));
  ivec2 qc = ivec2(floor(vec2(q) / cell));
  float rae = sini(qc, uRuutu) * 2.0 * uRae * (0.35 + 1.3 * lum * (1.0 - lum) * 2.0);   // keskisävyissä voimakkaampi
  float tri = sini(q, uRuutu ^ 0xa511e9b3u) + sini(q, uRuutu ^ 0x63d83595u);              // kolmiojakauma, ±1 LSB
  c += tri * uDither / 255.0 + rae;
  outColor = vec4(c, 1.0);
}`;

// ---------- renderöintikohteet (RGBA16F) ----------
let RT = null, RTkoko = [0, 0], tyhjaVao = null;
let combine = null, dofP = null, bloomP = null, finalP = null;
function luoRT(w, h) {
  const t = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, t);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, w, h, 0, gl.RGBA, gl.HALF_FLOAT, null);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  const f = gl.createFramebuffer();
  gl.bindFramebuffer(gl.FRAMEBUFFER, f);
  gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
  if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) throw new Error('FBO ei täydellinen');
  return { t, f, w, h };
}
const vapautaRT = (r) => { gl.deleteFramebuffer(r.f); gl.deleteTexture(r.t); };
function teeRT() {
  const w = canvas.width, h = canvas.height;
  if (RT && RTkoko[0] === w && RTkoko[1] === h) return;
  if (RT) { RT.scn.flat().forEach(vapautaRT); [RT.accum, RT.dof, ...RT.bloom].forEach(vapautaRT); }
  RT = { scn: [[luoRT(w, h), luoRT(w, h)], [luoRT(w, h), luoRT(w, h)]], accum: luoRT(w, h), dof: luoRT(w, h), bloom: [] };
  for (let i = 1; i <= 4; i++) RT.bloom.push(luoRT(Math.max(1, Math.ceil(w / 2 ** i)), Math.max(1, Math.ceil(h / 2 ** i))));
  RTkoko = [w, h];
}

// ---------- canvas-kerrokset (S.kerros) ----------
const ckerr = new Map();   // nimi -> {def, c, ctx, tex, w, h, sc}
const uNimi = (n) => 'u' + n[0].toUpperCase() + n.slice(1);
function kerrosResurssi(def) {
  let r = ckerr.get(def.nimi);
  const w = Math.max(1, Math.round(canvas.width * def.skaala)), h = Math.max(1, Math.round(canvas.height * def.skaala));
  if (r && r.w === w && r.h === h) return r;
  if (r) gl.deleteTexture(r.tex);
  const c = typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(w, h) : Object.assign(document.createElement('canvas'), { width: w, height: h });
  const tex = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, tex);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  r = { def, c, ctx: c.getContext('2d', { alpha: true }), tex, w, h, sc: h / 1080 };
  ckerr.set(def.nimi, r);
  return r;
}
// Piirtää kerroksen ajanhetkelle t ja lataa tekstuuriksi RGBA8, esikerrottu sRGB-koodattu (suodatus ei tummenna reunoja).
// SRGB8_ALPHA8 on hidas polku (CPU-lukeminen, mitattu ~14 ms/lataus 1080p vs 0.4 ms): sRGB-dekoodaus tehdään shaderissa,
// GLSL: kerrosTeksel() purkaa esikertomisen, dekoodaa lineaariseksi ja esikertoo uudelleen. Y käännetty: kanvaksen yläreuna = uv.y 1.
function paivitaKerros(r, t) {
  const { ctx, w, h, sc } = r;
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, w, h);
  ctx.save(); ctx.setTransform(sc, 0, 0, sc, 0, 0);
  r.def.piirra(ctx, t, w / sc, h / sc, sc);
  ctx.restore();
  gl.activeTexture(gl.TEXTURE15);
  gl.bindTexture(gl.TEXTURE_2D, r.tex);
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
  gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, r.c);
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
}

// ---------- tekstikerros ----------
let tekstit = [];          // staattiset: {alku, loppu, teksti, tyyppi, el}
const dyn = [];            // dynaamisten tekstien elementit (kohtauksen teksti())
const luokka = (tyyppi) => `t ${['kehys', 'opas', 'otsikko'].includes(tyyppi) ? tyyppi : 'opas'}`;
function tekstiEl_(tyyppi) {
  const el = document.createElement('div');
  el.className = luokka(tyyppi);
  tekstiEl.appendChild(el);
  return el;
}
function asetaTeksti(el, teksti, alpha) {
  if (el.textContent !== teksti) el.textContent = teksti;
  el.style.opacity = alpha <= 0.001 ? '0' : alpha.toFixed(4);
}
function tekstiKoko() {
  const r = canvas.getBoundingClientRect();
  tekstiEl.style.fontSize = (r.height / 1080).toFixed(5) + 'px';   // 1 yksikkö = 1 px 1080p:ssä
  return r;
}

// ---------- alustus ----------
let S = null, kohtaukset = new Map(), rivit = [], kesto = 0;

function resolveRivit(lista) {
  return lista.map((r) => {
    const alku = S.aikaAnkkurista(r.alku), loppu = S.aikaAnkkurista(r.loppu);
    if (!(loppu > alku)) throw new Error(`aikajana: ${r.kohtaus}: loppu <= alku (${alku}, ${loppu})`);
    return { ...r, alku, loppu, rh: r.ristihaivytys_s || 0 };
  }).sort((a, b) => a.alku - b.alku);
}
// rivin sisääntulopaino hetkellä t
const sisaan = (r, t) => (r.rh > 0 ? smooth(r.alku - r.rh / 2, r.alku + r.rh / 2, t) : (t >= r.alku ? 1 : 0));
function painot(t) {
  const v = [];
  for (let i = 0; i < rivit.length; i++) {
    const r = rivit[i], n = rivit[i + 1];
    let w = sisaan(r, t);
    if (n) w *= 1 - sisaan(n, t);
    if (t >= r.loppu + (n && n.alku <= r.loppu + 1e-6 ? n.rh / 2 : 0)) w = 0;
    if (w > 1e-4) v.push({ r, w });
  }
  return v.slice(0, 2);
}

async function alusta() {
  S = await lataa(DATA);
  window.S = S;
  kesto = S.kesto;
  window.duration = kesto;

  gl = canvas.getContext('webgl2', { antialias: false, alpha: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  if (!gl) throw new Error('WebGL2 ei saatavilla');
  canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); kontekstiKadonnut = true; });
  if (!gl.getExtension('EXT_color_buffer_float')) throw new Error('EXT_color_buffer_float puuttuu (HDR-putki vaatii RGBA16F-renderöinnin)');
  gl.getExtension('EXT_float_blend');
  tyhjaVao = gl.createVertexArray(); gl.bindVertexArray(tyhjaVao);
  combine = ohjelma(COMBINE_FRAG, 'yhdista'); dofP = ohjelma(DOF_FRAG, 'dof');
  bloomP = ohjelma(BLOOM_FRAG, 'hehku'); finalP = ohjelma(FINAL_FRAG, 'loppu');

  const ajanimi = q.get('aikajana') || 'oletus';
  const lista = q.has('kohtaus') ? [{ kohtaus: q.get('kohtaus'), alku: 'alku', loppu: 'kesto', ristihaivytys_s: 0 }] : aikajanat[ajanimi];
  if (!lista) throw new Error(`aikajanaa ei ole: ${ajanimi}`);
  rivit = resolveRivit(lista);
  window.aikajana = rivit.map((r) => ({ kohtaus: r.kohtaus, alku: r.alku, loppu: r.loppu }));
  for (const id of new Set(rivit.map((r) => r.kohtaus))) {
    const m = await import(`./kohtaukset/${id}.js`);
    if (m.piirraGL) { if (m.alusta) await m.alusta(S); kohtaukset.set(id, { m, passit: [] }); continue; }   // tasopino (pino.js): kohtaus piirtää itse
    if (!m.uniformit || !(m.frag || m.kerrokset)) throw new Error(`kohtaus ${id}: puuttuu frag/kerrokset tai uniformit`);
    if (m.alusta) await m.alusta(S);          // valinnainen: S.kerros(...) -rekisteröinnit yms.
    const passit = [];
    const tee = (src, nimi, uf, perus) => {
      try { passit.push({ o: ohjelma(KOHTAUS_OTSIKKO + GLSL_KIRJASTO + '\n#line 1\n' + src + (perus ? KOHTAUS_PERUSKERROS : '') + KOHTAUS_LOPPU, `${id}/${nimi}`), uniformit: uf, nimi }); }
      catch (e) { throw new Error(`${e.message}\n(rivinumerot: #line 1 = kerroksen frag:n 1. rivi)`); }
    };
    if (m.frag) tee(m.frag, 'perus', null, true);
    for (const k of m.kerrokset || []) tee(k.frag, k.nimi, k.uniformit || null, false);
    kohtaukset.set(id, { m, passit });
  }

  const tj = await fetch('./tekstit.json');
  const lt = tj.ok ? await tj.json() : [];
  tekstit = lt.map((x) => ({ ...x, alku: S.aikaAnkkurista(x.alku), loppu: S.aikaAnkkurista(x.loppu), el: tekstiEl_(x.tyyppi) }));
  teeRT();
}

// Piirtää yhden kohtauksen (kaikki kerrokset peräkkäin) alinäytteen ajalla ts; palauttaa tekstuurin.
function piirraKohtaus(k, j, ts, jit, param, kayt) {
  if (k.m.piirraGL) { valmistele(gl); k.m.piirraGL({ gl, ulos: RT.scn[j][0], t: ts, tr: ruutuAika, S, param, jit, W: canvas.width, H: canvas.height, vao: tyhjaVao }); return RT.scn[j][0]; }
  const u = k.m.uniformit(ts, S, param) || {};
  const kam = k.m.kamera ? k.m.kamera(ts, S, param) : (u.uKamera || [0, 0, 1]);
  const jedist = S.jakso(ts).edistyminen;
  const n = k.passit.length;
  for (let pi = 0; pi < n; pi++) {
    const ps = k.passit[pi], o = ps.o;
    const ulos = RT.scn[j][pi & 1], sisaan_ = RT.scn[j][1 - (pi & 1)];
    gl.bindFramebuffer(gl.FRAMEBUFFER, ulos.f);
    gl.viewport(0, 0, ulos.w, ulos.h);
    gl.useProgram(o.p);
    aseta(o, 'uAika', ts); aseta(o, 'uRes', [canvas.width, canvas.height]); aseta(o, 'uJaksoEdistyminen', jedist);
    aseta(o, 'uPx', 1080 / canvas.height); aseta(o, 'uJitter', jit); aseta(o, 'uKamera', kam);
    aseta(o, 'uOnEdellinen', pi > 0 ? 1 : 0);
    sido(o, 'uEdellinen', 0, sisaan_.t);
    for (const nimi in u) if (nimi !== 'uKamera') aseta(o, nimi, u[nimi]);
    if (ps.uniformit) { const u2 = ps.uniformit(ts, S, param) || {}; for (const nimi in u2) aseta(o, nimi, u2[nimi]); }
    let yks = 1;
    for (const r of kayt) { if (lok(o, uNimi(r.def.nimi)) !== null) sido(o, uNimi(r.def.nimi), yks, r.tex); yks++; }
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  return RT.scn[j][(n - 1) & 1];
}

let ruutuAika = 0;   // ruudun keskihetki (kerran per ruutu maalattavat kuvat, pino.js)
function seek(t) {
  if (!window.contextOk()) return false;
  t = Math.min(Math.max(t, 0), kesto); ruutuAika = t;
  if (MODE === 'preview') sovitaEsikatselu(); else { kehys.style.width = canvas.width + 'px'; kehys.style.height = canvas.height + 'px'; }
  teeRT();
  const ruutu = Math.round(t * FPS);
  const pw = painot(t);

  // kuvanlaadun parametrit tälle hetkelle (kohtaus voi ylikirjoittaa ajan funktiona; hallitsevin kohtaus)
  let L = LAATU;
  if (pw.length) {
    const dom = pw.reduce((a, b) => (b.w > a.w ? b : a));
    const m = kohtaukset.get(dom.r.kohtaus).m;
    if (m.laatu) L = yhdista(LAATU, m.laatu(t, S, dom.r.param));
  }

  // alinäytteiden ajat ja jitter
  const sh = L.suljin / FPS, N = Math.max(1, Math.min(ALI, L.alinayteKatto || ALI));   // kohtaus voi rajata alinäytteet (raskaat sisäkuvat, vedos 1)
  const rx = hash1(ruutu * 2 + 1), ry = hash1(ruutu * 2 + 2);
  const naytteet = [];
  for (let i = 0; i < N; i++) {
    const u = L.ajanJitter ? 0.5 + (hash1(ruutu * 64 + i + 7) - 0.5) * L.ajanJitter : 0.5;
    const ts = N === 1 ? t : t + sh * ((i + u) / N - 0.5);
    const jit = N === 1 || !L.jitter ? [0, 0] : [((halton(i + 1, 2) + rx) % 1 - 0.5) * L.jitter, ((halton(i + 1, 3) + ry) % 1 - 0.5) * L.jitter];
    naytteet.push({ ts, jit, pw: N === 1 ? pw : painot(ts) });
  }
  // käytössä olevat kanvaskerrokset (rekisterin järjestys = tekstuuriyksiköt)
  const kayt = [];
  for (const def of S.kerrokset.values()) kayt.push(kerrosResurssi(def));
  const tarvitaan = (r) => naytteet.some((n) => n.pw.some(({ r: rr }) => kohtaukset.get(rr.kohtaus).passit.some((ps) => lok(ps.o, uNimi(r.def.nimi)) !== null)));
  const kaytossa = new Map(kayt.map((r) => [r, tarvitaan(r)]));
  for (const r of kayt) if (kaytossa.get(r) && r.def.tila === 'ruutu') paivitaKerros(r, t);

  gl.disable(gl.DEPTH_TEST);
  gl.bindFramebuffer(gl.FRAMEBUFFER, RT.accum.f);
  gl.viewport(0, 0, canvas.width, canvas.height);
  gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
  for (const n of naytteet) {
    gl.disable(gl.BLEND);
    for (const r of kayt) if (kaytossa.get(r) && r.def.tila !== 'ruutu') paivitaKerros(r, n.ts);
    const tex = [];
    for (let j = 0; j < n.pw.length; j++) {
      const { r: rr } = n.pw[j];
      tex.push(piirraKohtaus(kohtaukset.get(rr.kohtaus), j, n.ts, n.jit, rr.param, kayt));
    }
    gl.bindFramebuffer(gl.FRAMEBUFFER, RT.accum.f);
    gl.viewport(0, 0, canvas.width, canvas.height);
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
    gl.useProgram(combine.p);
    sido(combine, 'uA', 0, tex[0] ? tex[0].t : RT.scn[0][0].t); sido(combine, 'uB', 1, tex[1] ? tex[1].t : RT.scn[1][0].t);
    aseta(combine, 'uWa', tex[0] ? n.pw[0].w / N : 0); aseta(combine, 'uWb', tex[1] ? n.pw[1].w / N : 0);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  gl.disable(gl.BLEND);

  // ---- jälkikäsittely ----
  let src = RT.accum;
  if (L.dof.paalla) {
    gl.bindFramebuffer(gl.FRAMEBUFFER, RT.dof.f); gl.viewport(0, 0, canvas.width, canvas.height);
    gl.useProgram(dofP.p);
    sido(dofP, 'uSrc', 0, src.t);
    aseta(dofP, 'uRmax', L.dof.maksimiSade * canvas.height / 1080); aseta(dofP, 'uSkaala', canvas.height / 1080);
    gl.uniform1i(lok(dofP, 'uK'), Math.min(128, L.dof.naytteet | 0)); gl.uniform1ui(lok(dofP, 'uRuutu'), ruutu);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    src = RT.dof;
  }
  const hv = HAIV > 0 ? Math.min(1, Math.max(0, (HAIV_LOPPU - t) / HAIV)) : 1;
  const hehku = L.hehku.voimakkuus;
  if (hehku > 0) {
    let edel = src;
    RT.bloom.forEach((b, i) => {
      gl.bindFramebuffer(gl.FRAMEBUFFER, b.f); gl.viewport(0, 0, b.w, b.h);
      gl.useProgram(bloomP.p);
      sido(bloomP, 'uSrc', 0, edel.t);
      aseta(bloomP, 'uTexel', [1 / edel.w, 1 / edel.h]);
      aseta(bloomP, 'uEnsimmainen', i === 0 ? 1 : 0); aseta(bloomP, 'uKynnys', L.hehku.kynnys); aseta(bloomP, 'uPolvi', L.hehku.polvi);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      edel = b;
    });
  }
  gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  gl.viewport(0, 0, canvas.width, canvas.height);
  gl.useProgram(finalP.p);
  sido(finalP, 'uSrc', 0, src.t);
  RT.bloom.forEach((b, i) => sido(finalP, `uB${i + 1}`, 1 + i, hehku > 0 ? b.t : src.t));
  aseta(finalP, 'uHehku', hehku > 0 ? hehku : 0);
  aseta(finalP, 'uRes', [canvas.width, canvas.height]);
  gl.uniform1ui(lok(finalP, 'uRuutu'), ruutu);
  gl.uniform1i(lok(finalP, 'uTila'), { neutraali: 0, agx: 1, aces: 2 }[L.savy.tila] ?? 0);
  aseta(finalP, 'uSavyV', L.savy.voimakkuus); aseta(finalP, 'uValotus', L.savy.valotus); aseta(finalP, 'uKontrasti', L.savy.kontrasti);
  aseta(finalP, 'uHaivytys', hv);
  aseta(finalP, 'uRae', L.rae); aseta(finalP, 'uRaeKoko', L.raeKoko); aseta(finalP, 'uDither', L.dither);
  aseta(finalP, 'uVin', L.vinjetti); aseta(finalP, 'uVinA', L.vinjettiAlku); aseta(finalP, 'uVinB', L.vinjettiLoppu);
  gl.drawArrays(gl.TRIANGLES, 0, 3);

  // tekstikerros (DOM, kanvaksen päällä)
  tekstiKoko();
  const fa = L.haivytysAika;
  for (const x of tekstit) {
    const d = x.loppu - x.alku, f = Math.min(fa, d / 2);
    const a = f > 0 ? smooth(x.alku, x.alku + f, t) * (1 - smooth(x.loppu - f, x.loppu, t)) : (t >= x.alku && t < x.loppu ? 1 : 0);
    asetaTeksti(x.el, x.teksti, a * hv);
  }
  let di = 0;
  for (const { r, w } of pw) {
    const m = kohtaukset.get(r.kohtaus).m;
    if (!m.teksti) continue;
    for (const x of m.teksti(t, S, r.param) || []) {
      if (!dyn[di]) dyn[di] = { el: tekstiEl_(x.tyyppi), tyyppi: x.tyyppi };
      if (dyn[di].tyyppi !== x.tyyppi) { dyn[di].el.className = luokka(x.tyyppi); dyn[di].tyyppi = x.tyyppi; }
      asetaTeksti(dyn[di].el, x.teksti, (x.alpha ?? 1) * w * hv);
      di++;
    }
  }
  for (; di < dyn.length; di++) asetaTeksti(dyn[di].el, dyn[di].el.textContent, 0);
  return true;
}
// GPU-synkronointi mittauksia varten (ei renderille)
window.gpuSync = () => { const b = new Uint8Array(4); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, b); return b[0]; };

// ---------- esikatselu ----------
function sovitaEsikatselu() {
  const s = Math.min(innerWidth / canvas.width, innerHeight / canvas.height);
  const w = Math.floor(canvas.width * s), h = Math.floor(canvas.height * s);
  kehys.style.width = w + 'px'; kehys.style.height = h + 'px';
  kehys.style.margin = `${Math.floor((innerHeight - h) / 2)}px ${Math.floor((innerWidth - w) / 2)}px`;
}
function kaynnistaEsikatselu() {
  const audio = new Audio(`/${DATA}/soundtrack.wav`);
  audio.preload = 'auto';
  const ohje = document.getElementById('ohje');
  ohje.style.display = 'block';
  const toista = () => audio.play().catch(() => { ohje.textContent = 'paina välilyöntiä'; });
  toista();
  addEventListener('keydown', (e) => {
    if (e.code === 'Space') { e.preventDefault(); audio.paused ? audio.play() : audio.pause(); }
    else if (e.code === 'ArrowRight') audio.currentTime = Math.min(kesto, audio.currentTime + 10);
    else if (e.code === 'ArrowLeft') audio.currentTime = Math.max(0, audio.currentTime - 10);
  });
  const silmukka = () => {
    const t = audio.currentTime;
    seek(t);
    ohje.textContent = `${t.toFixed(2)} s  ${audio.paused ? '[tauko]' : ''}  ${S.jakso(t).nimi}  ali=${ALI}`;
    requestAnimationFrame(silmukka);
  };
  requestAnimationFrame(silmukka);
}

window.seek = seek;
// Lämmittely: ajuri (D3D/ANGLE) optimoi/uudelleenkääntää shaderit ensimmäisten piirtojen aikana, mikä vaihtaa joidenkin pikselien
// viimeisen bitin (mitattu: kolme eri tulosta kolmen ensimmäisen seek-kutsun jälkeen). Lämmitetään ennen sceneReady, jotta
// sama still on tavutarkasti sama joka ajossa.
async function lammita() {
  for (let k = 0; k < 4; k++) {
    for (let i = 0; i < 3; i++) { seek(0.37 * k + i / FPS); window.gpuSync(); }
    await new Promise((r) => setTimeout(r, 150));
  }
}
alusta().then(async () => {
  if (MODE === 'preview') kaynnistaEsikatselu(); else { await lammita(); seek(0); }
  window.sceneReady = true;
}).catch((e) => { console.error(e); window.sceneError = String((e && e.stack) || e); });
