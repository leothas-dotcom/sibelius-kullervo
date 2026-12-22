// pino.js – TASOPINO (käsikirjoitus v6 "Sisäkkäin", tuottaja 22.12.2026): maailma on pino maalattuja tasoja eri syvyyksillä, kaareva maa,
// näytönohjaimella lasketut hiutaleet ja lasikuula, jonka sisällä on toinen samanlainen maailma. Sama kamera ajaa ulkoa lasin läpi sisään ilman
// leikkausta, koska sisämaailman kamera lasketaan ulkokameran geometriasta (sama polttoväli, skaalatut koordinaatit).
// Ei 3D-malleja: kaikki näkyvä on Canvas2D:llä maalattu kerran (tarkka, mipmapit = syväterävyys halvalla) tai kerran per ruutu (hahmo).
//
// Koordinaatit: x oikealle, y ylös, z syvyyteen (kamera katsoo +z). Yksikkö = metri maailman omassa mitassa.
// Kamera: {x, y, z, f = tan(pystykulma/2), sx, sy = linssin siirto (p-yksikköä), kall = kallistus (rad), kohd = tarkennusetäisyys, aukko = sumeuden enimmäissäde px 1080p}
// Taso (esine): {l: laji, z, ...}. Lajit: taivas | maa | kuva | kehra | laikka | hiutaleet | kuula | oma. Piirto z suurimmasta pienimpään.
import { GLSL_KIRJASTO } from './glsl.js';

const V3 = '#version 300 es\nprecision highp float; precision highp int; precision highp sampler2D;\n';
const PROJ = `
uniform vec3 uK; uniform vec4 uKf;   // kamera xyz; f, sx, sy, kall
uniform vec2 uAsp; uniform vec2 uJit;   // aspekti, 1/korkeus; jitter (p)
vec4 proj(vec3 P){
  vec3 r = P - uK; float z = r.z;
  vec2 q = r.xy / uKf.x; float c = cos(uKf.w), s = sin(uKf.w);
  q = vec2(c*q.x - s*q.y, s*q.x + c*q.y) + (uKf.yz + uJit) * z;
  return vec4(q.x / uAsp.x, q.y, z - 0.04, z);
}
`;
const VALO = `
uniform vec3 uYmp, uYla;                              // ympäristövalo, valo ylhäältä
uniform vec3 uPp[3]; uniform vec3 uPv[3]; uniform float uPr[3];   // pistevalot
uniform vec3 uSumuV; uniform vec2 uSumu;             // sumun väri; tiheys, alku (etäisyys kamerasta)
vec3 valaise(vec3 a, vec3 P, vec3 N){
  vec3 e = uYmp + uYla * (0.55 + 0.45 * N.y);
  for (int i = 0; i < 3; i++) { if (uPr[i] <= 0.0) continue; vec3 d = uPp[i] - P; float q = 1.0 / (1.0 + dot(d, d) / (uPr[i] * uPr[i])); e += uPv[i] * q * q * (0.35 + 0.65 * max(dot(N, normalize(d + 1e-4)), 0.0)); }
  return a * e;
}
vec3 sumuta(vec3 c, float d, float k){ return mix(c, uSumuV, (1.0 - exp(-uSumu.x * max(d - uSumu.y, 0.0))) * k); }
float cocPx(float z, vec2 K){ return K.y * abs(z - K.x) / max(z, 0.05); }
// valon väreily vedessä (kaustiikka): kaksi harjanteista kohinaa, joiden minimi piirtää ohuet valoviivat
float kaustiikka(vec2 x, float t){
  float a = 1.0 - abs(simplex(vec3(x * 0.55, t * 0.16))), b = 1.0 - abs(simplex(vec3(x * 0.62 + 7.3, 4.0 - t * 0.13)));
  return pow(clamp(min(a, b), 0.0, 1.0), 7.0) * 2.4;
}
`;

// ---- shaderit ----
const KUVA_V = V3 + PROJ + `
uniform vec4 uRect; uniform float uZ; uniform float uKier; uniform vec2 uKesk; uniform vec2 uHeil;
out vec2 vU; out vec3 vP;
void main(){
  vec2 k = vec2(gl_VertexID & 1, gl_VertexID >> 1);
  vec2 q = mix(uRect.xy, uRect.zw, k); vU = k;
  float c = cos(uKier), s = sin(uKier); q -= uKesk; q = vec2(c*q.x - s*q.y, s*q.x + c*q.y) + uKesk;
  q.x += uHeil.x * k.y * k.y; q.y += uHeil.y * k.y;
  vP = vec3(q, uZ); gl_Position = proj(vP);
}`;
const KUVA_F = V3 + GLSL_KIRJASTO.replace(/float px1080[\s\S]*?vec4 yli/, 'vec4 yli') + VALO + `
uniform sampler2D uT; uniform vec2 uTk; uniform vec3 uKam; uniform vec2 uKoh; uniform float uHpx, uT0;
uniform vec4 uSavy; uniform vec4 uHehkuV; uniform float uOmavalo, uTil, uSumuK, uKiilto, uVesi, uPeili; uniform vec4 uHavi;
in vec2 vU; in vec3 vP; out vec4 o;
vec4 nayte(vec2 u, float lod, float r){
  vec4 c = textureLod(uT, u, lod);
  if (r > 0.6) { vec2 d = r / uTk; c = c * 0.28 + 0.18 * (textureLod(uT, u + d * vec2(0.92, 0.38), lod) + textureLod(uT, u + d * vec2(-0.38, 0.92), lod) + textureLod(uT, u + d * vec2(-0.92, -0.38), lod) + textureLod(uT, u + d * vec2(0.38, -0.92), lod)); }
  return c;
}
void main(){
  vec2 u = vU; float z = vP.z - uKam.z;
  if (uVesi > 0.0) u += uVesi * vec2(simplex(vec3(vP.xy * 0.45, uT0 * 0.35)), simplex(vec3(vP.yx * 0.5 + 9.0, uT0 * 0.3))) * 0.01;
  vec2 g = fwidth(vU) * uTk; float tpp = max(max(g.x, g.y), 1e-3);
  float coc = cocPx(z, uKoh) * uHpx / 1080.0;
  float lod = log2(max(tpp * max(coc * 0.75, 1.0), 1.0));
  vec4 c = nayte(u, lod, coc * tpp * 0.55);
  if (c.a < 0.003) discard;
  vec3 a = srgbToLinear(clamp(c.rgb / c.a, 0.0, 1.0));
  vec3 N = vec3(0.0, 0.0, -1.0);
  if (uTil > 0.0) {
    float L = log2(uTk.y) - 5.2; vec2 d = exp2(L) / uTk;
    vec2 gr = vec2(textureLod(uT, u - vec2(d.x, 0.0), L).a - textureLod(uT, u + vec2(d.x, 0.0), L).a, textureLod(uT, u - vec2(0.0, d.y), L).a - textureLod(uT, u + vec2(0.0, d.y), L).a);
    N = normalize(vec3(gr * uTil * 2.0, -1.0));
  }
  vec3 v = valaise(a, vP, N);
  if (uKiilto > 0.0) { vec3 H = normalize(vec3(-0.35, 0.75, -1.0)); v += uKiilto * pow(max(dot(N, H), 0.0), 40.0) * (uYla + uPv[0] * 0.4 + 0.1); }
  v = mix(v, a, uOmavalo);
  v = v * uSavy.rgb + uHehkuV.rgb * uHehkuV.a * a;
  v = sumuta(v, z, uSumuK);
  float al = c.a * uSavy.a;
  if (uHavi.w > 0.0) al *= mix(1.0, smoothstep(uHavi.x, uHavi.y, vP.y), uHavi.w);
  o = vec4(v * al, al);
}`;
// kaareva maa: verkko x–z-tasossa; korkeus maa(x,z); tekstuuri ylhäältä (x0..x1, z0..z1)
const MAA_KORK = `
uniform vec4 uMk;   // y0, kaarevuus, kumpujen korkeus, keskipisteen z
float maaY(vec2 q){ vec2 d = vec2(q.x, q.y - uMk.w); return uMk.x - uMk.y * dot(d, d) + uMk.z * (sin(q.x*0.55 + 1.3)*sin(q.y*0.47 + 0.4) + 0.5*sin(q.x*1.1 + q.y*0.8)); }
`;
const MAA_V = V3 + PROJ + MAA_KORK + `
uniform vec4 uRect; uniform ivec2 uN;
out vec2 vU; out vec3 vP; out vec3 vN;
void main(){
  int sol = gl_VertexID / 6, k = gl_VertexID % 6; ivec2 c = ivec2(sol % uN.x, uN.y - 1 - sol / uN.x);
  ivec2 o2 = k == 0 ? ivec2(0,0) : k == 1 || k == 3 ? ivec2(1,0) : k == 2 || k == 5 ? ivec2(0,1) : ivec2(1,1);
  vU = vec2(c + o2) / vec2(uN); vec2 q = mix(uRect.xy, uRect.zw, vU);
  float h = maaY(q), e = 0.05; vN = normalize(vec3(h - maaY(q + vec2(e,0)), e, h - maaY(q + vec2(0,e))));
  vP = vec3(q.x, h, q.y); gl_Position = proj(vP);
}`;
// nelio: kuva mielivaltaisessa nelikulmiossa (sivuseinä, kaatuva ovi, katon lape): kulmat p00, p10, p01, p11 (u vaaka, v pysty)
const NELIO_V = V3 + PROJ + `
uniform vec3 uKul[4]; uniform vec3 uNor; out vec2 vU; out vec3 vP; out vec3 vN;
void main(){ int sol = gl_VertexID / 6, k = gl_VertexID % 6; ivec2 c = ivec2(sol % 10, sol / 10); ivec2 o2 = k == 0 ? ivec2(0,0) : k == 1 || k == 3 ? ivec2(1,0) : k == 2 || k == 5 ? ivec2(0,1) : ivec2(1,1);
  vU = vec2(c + o2) / 10.0; vP = mix(mix(uKul[0], uKul[1], vU.x), mix(uKul[2], uKul[3], vU.x), vU.y); vN = uNor; gl_Position = proj(vP); }`;
const MAA_F = V3 + GLSL_KIRJASTO.replace(/float px1080[\s\S]*?vec4 yli/, 'vec4 yli') + VALO + `
uniform sampler2D uT; uniform vec2 uTk; uniform vec3 uKam; uniform vec2 uKoh; uniform float uHpx, uT0;
uniform vec4 uSavy; uniform float uKaus, uTimantti, uSumuK, uJaa; uniform vec3 uKausV;
in vec2 vU; in vec3 vP; in vec3 vN; out vec4 o;
void main(){
  float z = vP.z - uKam.z; if (z < 0.05) discard;
  vec2 dx = dFdx(vU) * uTk, dy = dFdy(vU) * uTk; float tpp = max(sqrt(max(dot(dx,dx), dot(dy,dy))) * 0.6, 1e-3);
  float coc = cocPx(z, uKoh) * uHpx / 1080.0;
  vec4 c = textureLod(uT, vU, log2(max(tpp * max(coc * 0.8, 1.0), 1.0)));
  if (c.a < 0.003) discard;
  vec3 a = srgbToLinear(clamp(c.rgb / c.a, 0.0, 1.0)), v = valaise(a, vP, vN);
  if (uKaus > 0.0) v += uKaus * kaustiikka(vP.xz * 1.6, uT0) * uKausV * a;
  if (uTimantti > 0.0) {   // lumen omat kiteet: näkyvät vain terävyysalueella, kirkkaus riippuu katselukulmasta
    vec2 s = vP.xz * 26.0; vec2 i = floor(s); float h = hash21(i), g = hash21(i + 71.0);
    float d = length(fract(s) - vec2(0.3 + 0.4 * h, 0.3 + 0.4 * g)); float w = pow(0.5 + 0.5 * sin(h * 80.0 + (uKam.x * 3.0 + uKam.y * 2.0 + uT0 * 0.25) * (1.0 + 2.0 * g)), 40.0);
    float px = length(fwidth(s)); v += uTimantti * w * step(0.86, g) * smoothstep(0.32 + px, 0.05, d) * exp(-coc * 0.5) * clamp(1.4 - px, 0.0, 1.0) * (uYla * 3.0 + uPv[0] * 1.2 / (1.0 + dot(uPp[0] - vP, uPp[0] - vP) * 0.1));
  }
  v = sumuta(v * uSavy.rgb, z, uSumuK); float al = c.a * uSavy.a;
  o = vec4(v * al, al);
}`;
// taivas: takaseinän maalaus tasolla z (väri korkeuden mukaan, valo ylhäältä keskeltä, tähdet, revontulet, pinnan renkaat)
const TAIVAS_F = V3 + GLSL_KIRJASTO.replace(/float px1080[\s\S]*?vec4 yli/, 'vec4 yli') + `
uniform vec3 uKam; uniform vec4 uKf2; uniform vec2 uAsp; uniform vec2 uJit; uniform float uZ, uT0;
uniform vec3 uA, uB, uC; uniform vec3 uRaj;   // ala, keski, ylä; korkeudet
uniform vec4 uLamppu; uniform vec3 uLamppuV; uniform float uTahdet; uniform vec4 uRevo; uniform vec4 uRengas;
in vec2 vUv; out vec4 o;
void main(){
  vec2 p = (vUv * 2.0 - 1.0) * vec2(uAsp.x, 1.0) - uKf2.yz - uJit; float c = cos(uKf2.w), s = sin(uKf2.w); p = vec2(c*p.x + s*p.y, -s*p.x + c*p.y);
  vec2 W = uKam.xy + p * uKf2.x * (uZ - uKam.z);
  vec3 v = mix(uA, uB, smoothstep(uRaj.x, uRaj.y, W.y)); v = mix(v, uC, smoothstep(uRaj.y, uRaj.z, W.y)); float ren = 0.0;
  if (uRengas.w > 0.0) { float d = length(W - uRengas.xy) - uRengas.z; ren = (exp(-d*d*9.0) + 0.5*exp(-(d+1.1)*(d+1.1)*14.0) + 0.25*exp(-(d+2.0)*(d+2.0)*18.0)) * uRengas.w; W += normalize(W - uRengas.xy + 1e-3) * ren * 0.7; }
  if (uTahdet > 0.0) { vec2 g = W * 2.2, i = floor(g); float h = hash21(i); vec2 q = fract(g) - 0.2 - 0.6 * hash22(i + 3.0); v += uTahdet * step(0.72, h) * smoothstep(0.075, 0.0, length(q)) * (0.4 + 2.2 * (h - 0.72) / 0.28) * smoothstep(uRaj.x, uRaj.y + 2.0, W.y) * vec3(0.8, 0.9, 1.0); }
  if (uRevo.w > 0.0) {
    float x = W.x * 0.16 + simplex(vec2(W.x * 0.07, uT0 * 0.05)) * 0.9, k = 0.0;
    for (int i = 0; i < 3; i++) { float fi = float(i); float y0 = 4.0 + 1.6 * fi + 1.5 * simplex(vec2(x * (0.7 + 0.2 * fi) + fi * 5.0, uT0 * 0.07 + fi)); float h = W.y - y0; k += smoothstep(-0.1, 1.1, h) * exp(-h * (0.42 - 0.08 * fi)) * (0.55 + 0.45 * simplex(vec2(W.x * 1.5 + fi * 9.0, uT0 * 0.22))) * (0.8 - 0.2 * fi); }
    v += uRevo.w * k * mix(uRevo.rgb, uRevo.bgr, smoothstep(5.0, 11.0, W.y) * 0.6);
  }
  v = v * (1.0 + 2.2 * ren) + 0.055 * ren * vec3(0.55, 0.8, 1.0);
  float d = length((W - uLamppu.xy) * vec2(0.8, 1.0)); v += uLamppuV * uLamppu.w * (exp(-d*d / (uLamppu.z * uLamppu.z)) + 0.35 * exp(-d / uLamppu.z));
  o = vec4(max(v, 0.0), 1.0);
}`;
// kehrä (lisäävä valo) ja läikkä (maassa makaava varjo tai valo)
const KEHRA_F = V3 + `
uniform vec4 uVari; uniform float uPot, uLisa; in vec2 vU; in vec3 vP; out vec4 o;
void main(){ float d = length(vU * 2.0 - 1.0); float a = pow(max(1.0 - d, 0.0), uPot) * uVari.a; o = vec4(uVari.rgb * a, a * (1.0 - uLisa)); }`;
// heittovarjo: esineen oma kuva kaadettuna maahan valosta poispäin (uSuunta = siirtymä x,z metriä kohti korkeutta); terävä juuressa, pehmenee ylöspäin
// raja [x0, z0, x1, z1]: varjo piirtyy vain tämän alueen sisään (esim. laiturin kansi: varjo ei jatku kannen reunan yli ilmaan)
// rajaP (m): rajan vasen reuna x0 häivytetään tällä matkalla (pinta kaartuu siinä pois, esim. kinoksen harja); 0 = kova reuna
const HEITTO_V = V3 + PROJ + `
uniform vec4 uRect; uniform float uZ, uMaaY; uniform vec2 uSuunta; out vec2 vU; out float vK; out vec2 vW;
void main(){ int sol = gl_VertexID / 6, k = gl_VertexID % 6; ivec2 c = ivec2(sol % 4, sol / 4); ivec2 o2 = k == 0 ? ivec2(0,0) : k == 1 || k == 3 ? ivec2(1,0) : k == 2 || k == 5 ? ivec2(0,1) : ivec2(1,1);
  vU = vec2(c + o2) / vec2(4.0, 16.0); vec2 q = mix(uRect.xy, uRect.zw, vU); float h = max(q.y - uMaaY, 0.0); vK = h;
  vW = vec2(q.x + h * uSuunta.x, uZ + h * uSuunta.y); gl_Position = proj(vec3(vW.x, uMaaY + 0.004, vW.y)); }`;
const HEITTO_F = V3 + `
uniform sampler2D uT; uniform vec2 uTk; uniform vec4 uVari; uniform vec3 uPeh; uniform vec4 uRect; uniform vec4 uRaja; uniform float uRajaP; uniform float uMaaY; in vec2 vU; in float vK; in vec2 vW; out vec4 o;
void main(){ if (mix(uRect.y, uRect.w, vU.y) < uMaaY - 0.02) discard; if (uRaja.z > uRaja.x && (vW.x < uRaja.x || vW.x > uRaja.z || vW.y < uRaja.y || vW.y > uRaja.w)) discard; vec2 g = fwidth(vU) * uTk; float lod = max(log2(max(max(g.x, g.y), 1.0)), uPeh.x + uPeh.y * vK);
  float r = exp2(lod) * 0.7; vec2 d = r / uTk; float a = 0.28 * textureLod(uT, vU, lod).a + 0.18 * (textureLod(uT, vU + d * vec2(0.9, 0.4), lod).a + textureLod(uT, vU + d * vec2(-0.4, 0.9), lod).a + textureLod(uT, vU + d * vec2(-0.9, -0.4), lod).a + textureLod(uT, vU + d * vec2(0.4, -0.9), lod).a);
  a *= uVari.a * exp(-vK * uPeh.z); if (uRajaP > 0.0) a *= smoothstep(uRaja.x, uRaja.x + uRajaP, vW.x); o = vec4(uVari.rgb * a, a); }`;
const LEIMA_F = V3 + `
uniform sampler2D uT; uniform vec2 uTk; uniform vec4 uVari; in vec2 vU; in vec3 vP; out vec4 o;
void main(){ vec2 g = fwidth(vU) * uTk; vec4 c = textureLod(uT, vU, log2(max(max(g.x, g.y) * 0.75, 1.0))); o = vec4(c.rgb * uVari.rgb, c.a) * uVari.a; }`;
const LAIKKA_V = V3 + PROJ + MAA_KORK + `
uniform vec4 uRect; uniform float uKier; out vec2 vU; out vec3 vP;
void main(){ int sol = gl_VertexID / 6, k = gl_VertexID % 6; ivec2 c = ivec2(sol % 6, sol / 6); ivec2 o2 = k == 0 ? ivec2(0,0) : k == 1 || k == 3 ? ivec2(1,0) : k == 2 || k == 5 ? ivec2(0,1) : ivec2(1,1);
  vU = vec2(c + o2) / 6.0; vec2 q = (vU - 0.5) * uRect.zw; float a = cos(uKier), s = sin(uKier); q = vec2(a*q.x - s*q.y, s*q.x + a*q.y) + uRect.xy;
  vP = vec3(q.x, maaY(q) + 0.01, q.y); gl_Position = proj(vP); }`;
// hiutaleet: sijainti ja asento lasketaan kokonaan siemenestä ja ajan kertymistä (puhdas funktio)
const HIUT_V = V3 + GLSL_KIRJASTO.replace(/float px1080[\s\S]*?vec4 yli/, 'vec4 yli') + PROJ + `
uniform vec4 uTila;    // keski x, y0, keski z, säde
uniform vec4 uTila2;   // korkeus, koko, siemen, suora sade 0..1
uniform vec4 uVirta;   // kiertokulma, vajoama, ilmassa 0..1, myrsky
uniform vec4 uVirta2;  // spin, tuuli x, nousuvirta, hajonta aika
uniform vec2 uZv; uniform vec2 uKoh; uniform float uHpx; uniform int uAine;
uniform vec3 uVaalea, uTumma; uniform vec3 uPp[3]; uniform vec3 uPv[3]; uniform float uPr[3]; uniform vec3 uYmp, uYla; uniform float uValke;
out vec2 vQ; flat out vec4 vV; flat out vec3 vM; flat out float vP1;
void main(){
  uint id = uint(gl_InstanceID) + uint(uTila2.z) * 100003u;
  uint a = hashU(id * 3u + 1u), b = hashU(a + 17u), c = hashU(b + 31u), d = hashU(c + 43u);
  float h1 = float(a & 0xffffu)/65535.0, h2 = float(a >> 16u)/65535.0, h3 = float(b & 0xffffu)/65535.0, h4 = float(b >> 16u)/65535.0;
  float h5 = float(c & 0xffffu)/65535.0, h6 = float(c >> 16u)/65535.0, h7 = float(d & 0xffffu)/65535.0, h8 = float(d >> 16u)/65535.0;
  float H = uTila2.x, R = uTila.w;
  float r = R * sqrt(h1), om = 1.0 / (0.35 + 0.9 * r / R);
  float yb = fract(h3 - uVirta.y * (0.65 + 0.7 * h5));
  float nosto = smoothstep(h4 * 0.92, h4 * 0.92 + 0.10, uVirta.z);
  float th = 6.2831853 * h2 + uVirta.x * om * (0.85 + 0.3 * h6) * (1.0 - min(uTila2.w, 1.0));
  r *= 1.0 + 0.10 * sin(uVirta2.w * (0.3 + 0.4 * h7) + h8 * 6.28);
  vec3 P = vec3(uTila.x + r * cos(th), uTila.y + H * yb * nosto, uTila.z + r * sin(th));
  bool laat = uTila2.w > 1.5; float reunaL = 1.0;   // laatikko: maailmaan kiinnitetty sade, tuuli = kertymä leveyksinä
  if (laat) { float ux = fract(h2 + uVirta2.y * (0.7 + 0.6 * h6) - uTila.x / (2.0 * R)); P.x = uTila.x + R * (ux * 2.0 - 1.0); P.z = uTila.z + R * (h1 * 2.0 - 1.0); reunaL = smoothstep(0.5, 0.46, abs(ux - 0.5)); }
  float w = uVirta2.w;
  P.x += 0.22 * sin(w * (0.6 + 0.8 * h6) + h7 * 6.28) * nosto; P.z += 0.18 * cos(w * (0.5 + 0.7 * h5) + h8 * 6.28) * nosto;
  P += uVirta.w * nosto * vec3(sin(P.y * 0.9 + w * 1.7 + h7 * 2.0), 0.8 * sin(P.x * 0.7 + w * 1.3 + h6 * 3.0), cos(P.y * 0.8 + w * 1.5 + h5 * 2.0));
  if (!laat) P.x += uVirta2.y * (1.0 - yb); P.y += uVirta2.z * nosto * h6; P.y = max(P.y, uTila.y);
  float z = P.z - uK.z;
  float elo = smoothstep(0.0, 0.06, yb * nosto) * smoothstep(1.0, 0.9, yb) * reunaL;
  if (P.z < uZv.x || P.z >= uZv.y || z < 0.12 || elo < 0.004) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; }
  // asento: litteä levy, joka pyörii virran mukana; leveys = kallistus, välähdys kun normaali osuu valon ja katseen puoliväliin
  float f1 = h7 * 6.28 + uVirta2.x * (0.6 + 1.8 * h8), f2 = h6 * 6.28 + uVirta2.x * (0.4 + 1.3 * h5);
  vec3 n = vec3(sin(f1) * cos(f2), sin(f2), cos(f1) * cos(f2));
  float lev = 0.22 + 0.78 * abs(n.z), kul = f2 * 0.7 + h5 * 6.28;
  float koko = uTila2.y * (0.45 + 1.5 * h8 * h8 * h8 + 0.4 * h5);
  float coc = uKoh.y * abs(z - uKoh.x) / z * 2.0 / 1080.0;           // p-yksikköä
  float sp = koko / (uKf.x * z), pienin = 1.1 * 2.0 / uHpx;
  float sr = sqrt(sp * sp + coc * coc); float ala = (sp * sp) / (sr * sr);
  float s2 = max(sr, pienin); ala *= (sr * sr) / (s2 * s2); ala *= 1.0 / (1.0 + pow(s2 / 0.030, 3.0));
  vec2 k = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 2.0 - 1.0; vQ = k * 1.25;
  float terava = clamp(sp / sr, 0.0, 1.0); float lv = mix(1.0, lev, terava);
  if (uAine == 0) lv = mix(1.0, 0.75 + 0.25 * lev, terava);
  if (uAine == 2 || uAine == 4) lv = 1.0;
  vec2 q = vec2(k.x * lv, k.y) * s2 * 1.25; float ck = cos(kul), sk = sin(kul); q = vec2(ck*q.x - sk*q.y, sk*q.x + ck*q.y);
  vec4 G = proj(P); G.xy += q * G.w * vec2(1.0 / uAsp.x, 1.0); gl_Position = G;
  vec3 e = uYmp + uYla * 1.2;
  for (int i = 0; i < 3; i++) { if (uPr[i] <= 0.0) continue; vec3 dd = uPp[i] - P; float qq = 1.0 / (1.0 + dot(dd, dd) / (uPr[i] * uPr[i])); e += uPv[i] * qq * qq * 1.6; }
  float kirk = abs(dot(n, normalize(vec3(0.25 * (h1 - 0.5), 0.72, -0.69))));
  float val = pow(kirk, 28.0) * uValke;
  vec3 vari = mix(uTumma, uVaalea, uAine == 1 ? smoothstep(0.25, 0.8, kirk) : 0.75 + 0.25 * kirk);
  vV = vec4(vari * e, clamp(ala * 1.35, 0.0, 1.0) * elo); vM = (uVaalea * e + 0.15 * uVaalea) * val; vP1 = terava;
}`;
const HIUT_F = V3 + `
uniform int uAine; uniform float uPeittoH; in vec2 vQ; flat in vec4 vV; flat in vec3 vM; flat in float vP1; out vec4 o;
void main(){
  float d = length(vQ), a;
  if (uAine == 1) { float hx = max(abs(vQ.x) * 0.866 + abs(vQ.y) * 0.5, abs(vQ.y)); d = mix(d, hx, vP1); }
  if (uAine == 2) {   // siemenhaituva: säteet ja varsi
    float an = atan(vQ.y, vQ.x); float sade = abs(fract(an * 11.0 / 6.2831853) - 0.5) * 2.0; float haja = smoothstep(0.75, 1.0, sade) * smoothstep(1.0, 0.75, d) * 0.85 + smoothstep(0.16, 0.08, d);
    a = mix(smoothstep(1.0, 0.0, d), haja, smoothstep(0.5, 0.95, vP1));
  } else if (uAine == 4) {   // kupla: ohut kehä ja kiilto
    float keh = smoothstep(0.22, 0.0, abs(d - 0.82)) * 0.8 + 0.10 * smoothstep(1.0, 0.8, d) + smoothstep(0.24, 0.05, length(vQ - vec2(-0.32, 0.36)));
    a = mix(smoothstep(1.05, 0.3, d) * 0.4, keh, smoothstep(0.3, 0.9, vP1));
  } else if (uAine == 5) {   // lasinsiru: kolmio, kirkas särmä
    float tr = max(max(dot(vQ, vec2(0.0, -1.0)), dot(vQ, vec2(0.866, 0.5))), dot(vQ, vec2(-0.866, 0.5))) * 1.9; a = mix(smoothstep(1.0, 0.0, d), (1.0 - smoothstep(0.90, 1.0, tr)) * (0.35 + 0.65 * smoothstep(0.55, 0.92, tr)), smoothstep(0.3, 0.9, vP1));
  } else a = 1.0 - smoothstep(mix(0.35, 0.82, vP1), 1.0, d);
  a *= vV.a * uPeittoH; if (a < 0.002) discard;
  o = vec4(vV.rgb * a + vM * a, a);
}`;
// lasikuula: sisämaailma luetaan linssin läpi vääristettynä; reuna, heijastukset, halkeama
const KUULA_V = V3 + `uniform vec4 uKe; uniform vec2 uAsp; uniform vec2 uJit; out vec2 vP;
void main(){ vec2 k = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 2.0 - 1.0; vP = uKe.xy + k * min(uKe.z * 1.03, 1e3); vP = clamp(vP, vec2(-uAsp.x, -1.0) * 1.02, vec2(uAsp.x, 1.0) * 1.02); gl_Position = vec4(vP / vec2(uAsp.x, 1.0), 0.0, 1.0); }`;
const KUULA_F = V3 + GLSL_KIRJASTO.replace(/float px1080[\s\S]*?vec4 yli/, 'vec4 yli') + `
uniform sampler2D uSis, uSaro; uniform vec4 uKe; uniform vec2 uAsp; uniform vec4 uLasi; uniform vec3 uEnvY, uEnvA, uKiiltoV; uniform float uHpx, uKall, uSaroK, uT0, uRaot;
in vec2 vP; out vec4 o;
vec3 sis(vec2 q){ vec2 p = uKe.xy + q * uKe.z; return texture(uSis, p / vec2(uAsp.x, 1.0) * 0.5 + 0.5).rgb; }
void main(){
  vec2 q = (vP - uKe.xy) / uKe.z; float r = length(q), aa = 1.5 * 2.0 / uHpx / uKe.z;
  float a = 1.0 - smoothstep(1.0 - aa, 1.0 + aa, r); if (a <= 0.0) discard;
  r = min(r, 0.9999); float cz = sqrt(1.0 - r * r), k = uLasi.x;
  float m = 0.70, w = mix(1.0, m + (1.0 - m) * r * r * r, k);
  vec2 off = vec2(0.0); vec3 kir = vec3(0.0);
  if (uSaroK > 0.0) {   // halkeama taittaa valoa: pieni siirros ja kirkas särmä
    float cc = cos(uKall), ss = sin(uKall); vec2 u = vec2(cc*q.x + ss*q.y, -ss*q.x + cc*q.y) * 0.5 + 0.5; vec4 s = texture(uSaro, u);
    off = (s.rg - 0.5) * 0.10 * s.a * uSaroK; kir = vec3(0.75, 0.88, 1.0) * s.b * s.a * uSaroK;
  }
  float ca = 0.012 * k * r * r * r * r;
  vec3 c = vec3(sis(q * (w - ca) + off).r, sis(q * w + off).g, sis(q * (w + ca) + off).b);
  float fr = pow(1.0 - cz, 3.2);
  c *= mix(1.0, 0.16 + 0.84 * smoothstep(0.0, 0.42, cz), k * uLasi.y);
  vec3 env = mix(uEnvA, uEnvY, smoothstep(-0.9, 0.9, q.y));
  vec3 l = env * fr * 0.9;
  float reuna = smoothstep(0.93, 0.985, r) * smoothstep(1.0, 0.985, r); l += env * reuna * 0.8;
  // ikkunan muotoinen heijastus ylävasemmalla ja vastakkainen sirppi (valo kulkee nesteen läpi)
  vec2 h = q - vec2(-0.42, 0.50); h = mat2(0.80, 0.60, -0.60, 0.80) * h; float ik = smoothstep(0.25, 0.17, abs(h.x)) * smoothstep(0.115, 0.055, abs(h.y + h.x * h.x * 0.8)); l += uKiiltoV * ik * 0.42;
  float si = smoothstep(0.80, 0.90, r) * smoothstep(0.985, 0.93, r) * smoothstep(0.35, 0.95, dot(q / max(r, 1e-3), normalize(vec2(0.45, -0.9)))); l += uKiiltoV * si * 0.28;
  c += l * uLasi.z + kir;
  c = mix(c, vec3(0.0), uRaot);
  o = vec4(c * a, a) * uLasi.w;
}`;
// lasin sirpale: kupera monikulmio avaruudessa. uTila 0 = aukko toiseen maailmaan (kuva luetaan ruudun kohdasta), 1 = kiinni jäänyt kuva (liikkuu sirpaleen mukana), 2 = särmä (paksuus), 3 = tyhjä lasi
const SIRP_V = V3 + PROJ + `uniform vec3 uV[8]; uniform vec2 uQ[8]; uniform vec2 uS[8]; out vec2 vQ; out vec2 vS; void main(){ vQ = uQ[gl_VertexID]; vS = uS[gl_VertexID]; gl_Position = proj(uV[gl_VertexID]); }`;
const SIRP_F = V3 + `
uniform sampler2D uSis; uniform vec2 uAsp; uniform vec2 uQ[8]; uniform int uN, uTila; uniform float uFas, uSuih, uKoko, uAlfa; uniform vec3 uReunaV, uKiiltoV, uSavy3; in vec2 vQ; in vec2 vS; out vec4 o;
void main(){
  float d = 1e3; vec2 n = vec2(0.0); for (int i = 0; i < uN; i++) { vec2 a = uQ[i], b = uQ[i + 1 == uN ? 0 : i + 1], e = normalize(b - a), m = vec2(-e.y, e.x); float dd = dot(vQ - a, m); if (dd < d) { d = dd; n = m; } }
  float fw = length(fwidth(vQ)), al = smoothstep(0.0, fw, d), b = 1.0 - smoothstep(0.0, uFas, d), l = 0.5 + 0.5 * dot(n, vec2(0.50, -0.866)); l *= l;
  if (uTila == 2) { al *= uAlfa * (0.10 + 0.90 * b); o = vec4(uReunaV * (0.10 + 0.45 * l) * al, al); return; }
  vec2 uv = uTila == 1 ? vS / vec2(uAsp.x, 1.0) * 0.5 + 0.5 : gl_FragCoord.xy * uAsp.y / vec2(uAsp.x, 1.0); vec2 off = n * b * 0.022 / vec2(uAsp.x, 1.0);
  float s = dot(vQ, vec2(0.86, 0.50)) / uKoko - uSuih, g = 0.7 * exp(-s * s * 26.0) + 0.45 * exp(-(s - 0.34) * (s - 0.34) * 160.0);
  vec3 re = uReunaV * (b * (0.06 + 0.50 * l) + smoothstep(uFas * 0.30, 0.0, d) * (0.25 + 0.75 * l)) + uKiiltoV * g;
  if (uTila == 3) { float a = al * uAlfa * clamp(0.16 + 0.55 * b + 0.8 * g, 0.0, 1.0); o = vec4((uSavy3 * 0.5 + re) * a, a); return; }
  vec3 c = vec3(texture(uSis, uv + off * 1.12).r, texture(uSis, uv + off).g, texture(uSis, uv + off * 0.88).b) * uSavy3 * (1.0 - 0.45 * b) + re;
  al *= uAlfa; o = vec4(c * al, al);
}`;
// loppupiirto: pieni linssin kupera vääristymä ja nesteen väreily koko kuvaan (sisällä oleminen ilman näkyvää lasia)
const LINSSI_F = V3 + GLSL_KIRJASTO.replace(/float px1080[\s\S]*?vec4 yli/, 'vec4 yli') + `
uniform sampler2D uSis; uniform vec2 uAsp; uniform vec4 uL; uniform float uT0; in vec2 vUv; out vec4 o;   // kupera, väreily, reunan värihaje, reunan pehmeys
void main(){
  vec2 p = (vUv * 2.0 - 1.0) * vec2(uAsp.x, 1.0); float r2 = dot(p, p) / (uAsp.x * uAsp.x + 1.0);
  if (uL.y > 0.0) p += uL.y * vec2(simplex(vec3(p * 1.3, uT0 * 0.4)), simplex(vec3(p.yx * 1.4 + 5.0, uT0 * 0.36)));
  vec2 q = p * (1.0 - uL.x + uL.x * r2) ;
  vec2 sk = 0.5 / vec2(uAsp.x, 1.0); float ca = uL.z * r2;
  vec3 c = vec3(texture(uSis, q * (1.0 - ca) * sk + 0.5).r, texture(uSis, q * sk + 0.5).g, texture(uSis, q * (1.0 + ca) * sk + 0.5).b);
  if (uL.w > 0.0) { float b = uL.w * smoothstep(0.35, 1.0, r2) * 0.012; vec3 s = c; for (int i = 0; i < 8; i++) { float an = float(i) * 0.7853982 + 0.3; s += texture(uSis, q * sk + 0.5 + b * vec2(cos(an) / uAsp.x, sin(an))).rgb; } c = s / 9.0; }
  o = vec4(c, 1.0);
}`;
const KOKO_V = V3 + `out vec2 vUv; void main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); vUv = p; gl_Position = vec4(p*2.0-1.0, 0.0, 1.0); }`;

// ---- tila ----
let gl = null, vao = null, P = null, aniso = null, W = 0, H = 0;
const RTt = [];                       // taso -> kohde
const kuvat = new Map();              // nimi -> {tex, w, h}
const elavat = new Map();             // nimi -> {c, ctx, tex, w, h, avain}
function ohj(v, f, nimi) {
  const k = (t, s) => { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error(`pino ${nimi}: ${gl.getShaderInfoLog(x)}`); return x; };
  const p = gl.createProgram(); gl.attachShader(p, k(gl.VERTEX_SHADER, v)); gl.attachShader(p, k(gl.FRAGMENT_SHADER, f)); gl.linkProgram(p);
  if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(`pino link ${nimi}: ${gl.getProgramInfoLog(p)}`);
  const u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
  for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(p, i); const nn = a.name.replace(/\[0\]$/, ''); u[nn] = { l: gl.getUniformLocation(p, a.name), t: a.type, n: a.size }; }
  return { p, u };
}
function aseta(o, nimi, v) {
  const x = o.u[nimi]; if (!x || v === undefined) return;
  if (x.t === gl.FLOAT) x.n > 1 ? gl.uniform1fv(x.l, v) : gl.uniform1f(x.l, v);
  else if (x.t === gl.FLOAT_VEC2) gl.uniform2fv(x.l, v); else if (x.t === gl.FLOAT_VEC3) gl.uniform3fv(x.l, v); else if (x.t === gl.FLOAT_VEC4) gl.uniform4fv(x.l, v);
  else if (x.t === gl.INT || x.t === gl.SAMPLER_2D) gl.uniform1i(x.l, v); else if (x.t === gl.INT_VEC2) gl.uniform2iv(x.l, v);
}
function alustaGL(g) {
  if (gl === g && P) return;
  gl = g; vao = gl.createVertexArray(); aniso = gl.getExtension('EXT_texture_filter_anisotropic');
  P = { kuva: ohj(KUVA_V, KUVA_F, 'kuva'), maa: ohj(MAA_V, MAA_F, 'maa'), taivas: ohj(KOKO_V, TAIVAS_F, 'taivas'), kehra: ohj(KUVA_V, KEHRA_F, 'kehra'), laikka: ohj(LAIKKA_V, KEHRA_F, 'laikka'),
    hiut: ohj(HIUT_V, HIUT_F, 'hiutaleet'), kuula: ohj(KUULA_V, KUULA_F, 'kuula'), linssi: ohj(KOKO_V, LINSSI_F, 'linssi'), sirp: ohj(SIRP_V, SIRP_F, 'sirpale'), heitto: ohj(HEITTO_V, HEITTO_F, 'heitto'), leima: ohj(LAIKKA_V, LEIMA_F, 'leima'), nelio: ohj(NELIO_V, MAA_F, 'nelio') };
}
function kohde(taso) {
  let r = RTt[taso]; if (r && r.w === W && r.h === H) return r;
  if (r) { gl.deleteTexture(r.t); gl.deleteFramebuffer(r.f); }
  const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, W, H, 0, gl.RGBA, gl.HALF_FLOAT, null);
  for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b);
  const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
  return (RTt[taso] = { t, f, w: W, h: H });
}
function lataaTex(tex, c) {
  gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex);
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, c);
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
  gl.generateMipmap(gl.TEXTURE_2D);
}
function uusiTex() {
  const tex = gl.createTexture(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  if (aniso) gl.texParameterf(gl.TEXTURE_2D, aniso.TEXTURE_MAX_ANISOTROPY_EXT, 8);
  return tex;
}
// Kuva, joka maalataan kerran: piirto(ctx, w, h). Kutsutaan piirron aikana; tulos muistissa nimen mukaan.
export function kuva(nimi, w, h, piirto) {
  let k = kuvat.get(nimi); if (k) return k;
  const c = new OffscreenCanvas(w, h), x = c.getContext('2d'); x.lineCap = 'round'; x.lineJoin = 'round'; piirto(x, w, h);
  k = { tex: uusiTex(), w, h }; lataaTex(k.tex, c); kuvat.set(nimi, k); return k;
}
// Kuva, joka maalataan uudelleen, kun avain muuttuu (esim. ruudun numero tai halkeaman pituus).
export function elava(nimi, w, h, avain, piirto) {
  let k = elavat.get(nimi);
  if (!k || k.w !== w || k.h !== h) { const c = new OffscreenCanvas(w, h); k = { c, ctx: c.getContext('2d'), tex: uusiTex(), w, h, avain: null }; elavat.set(nimi, k); }
  if (k.avain !== avain) { const x = k.ctx; x.setTransform(1, 0, 0, 1, 0, 0); x.lineCap = 'round'; x.lineJoin = 'round'; x.globalAlpha = 1; x.globalCompositeOperation = 'source-over'; x.clearRect(0, 0, w, h); x.save(); piirto(x, w, h); x.restore(); lataaTex(k.tex, k.c); k.avain = avain; }
  return k;
}
export const lin = (h) => { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }); };
export const ker = (v, k) => v.map((x) => x * k);
export const sek3 = (a, b, k) => a.map((x, i) => x + (b[i] - x) * k);

// Sisämaailman kamera ulkokamerasta: kuula {x,y,z,r,kall,katso:[ax,ay]}, sisus {keski:[x,y,z], sade}
export function sisaKamera(kam, q, sis) {
  const s = q.r / sis.sade, a = q.kall || 0, c = Math.cos(a), si = Math.sin(a);
  const dx = q.x - kam.x, dy = q.y - kam.y, dz = q.z - kam.z;
  const lx = (c * dx + si * dy) / s, ly = (-si * dx + c * dy) / s, D = dz / s;
  const [ax, ay] = q.katso || [0, 0];             // katselukulman muutos: kamera siirtyy sivulle, keskipiste pysyy paikallaan
  const ox = Math.tan(ax) * D, oy = Math.tan(ay) * D, ro = (kam.kall || 0) + a, cr = Math.cos(ro), sr = Math.sin(ro);
  const kx = ox / (D * kam.f), ky = oy / (D * kam.f);
  return { ...kam, x: sis.keski[0] - lx + ox, y: sis.keski[1] - ly + oy, z: sis.keski[2] - D, kall: ro, sx: (kam.sx || 0) + cr * kx - sr * ky, sy: (kam.sy || 0) + sr * kx + cr * ky, kohd: kam.kohd / s };
}
export function projisoi(kam, p) {      // -> [px, py, z] (p-yksikköä)
  const z = p[2] - kam.z, x = (p[0] - kam.x) / (kam.f * z), y = (p[1] - kam.y) / (kam.f * z), c = Math.cos(kam.kall || 0), s = Math.sin(kam.kall || 0);
  return [c * x - s * y + (kam.sx || 0), s * x + c * y + (kam.sy || 0), z];
}

let nyt = null;    // {jit, t}
function kameraU(o, k) {
  aseta(o, 'uK', [k.x, k.y, k.z]); aseta(o, 'uKam', [k.x, k.y, k.z]); const kf = [k.f, k.sx || 0, k.sy || 0, k.kall || 0]; aseta(o, 'uKf', kf); aseta(o, 'uKf2', kf);
  aseta(o, 'uAsp', [W / H, 1 / H]); aseta(o, 'uJit', nyt.jit); aseta(o, 'uKoh', [k.kohd ?? 10, k.aukko ?? 0]); aseta(o, 'uHpx', H); aseta(o, 'uT0', nyt.t);
}
function valoU(o, v) {
  aseta(o, 'uYmp', v.ymp || [0.3, 0.3, 0.3]); aseta(o, 'uYla', v.yla || [0.5, 0.5, 0.5]);
  const p = v.pisteet || [], pp = [], pv = [], pr = []; for (let i = 0; i < 3; i++) { const q = p[i]; pp.push(...(q ? q.p : [0, 0, 0])); pv.push(...(q ? q.v : [0, 0, 0])); pr.push(q ? q.r : 0); }
  aseta(o, 'uPp', pp); aseta(o, 'uPv', pv); aseta(o, 'uPr', pr); aseta(o, 'uSumuV', v.sumuV || [0, 0, 0]); aseta(o, 'uSumu', v.sumu || [0, 10]);
}
const tex0 = (o, nimi, tex, y = 0) => { gl.activeTexture(gl.TEXTURE0 + y); gl.bindTexture(gl.TEXTURE_2D, tex); aseta(o, nimi, y); };

// maailma: {valo, maa: {y0, kaar, kumpu, zk}, tasot: [...], linssi}
function piirraMaailma(m, kam, syv) {
  const tasot = m.tasot.filter(Boolean).slice().sort((a, b) => (b.jz ?? b.z ?? 0) - (a.jz ?? a.z ?? 0) || (a.jarj || 0) - (b.jarj || 0));   // jz = piirtojärjestys, jos eri kuin syvyys z
  // sisämaailmat ensin omaan kohteeseensa (yksi kuula per maailma)
  for (const q of tasot) if (q.l === 'kuula' && syv < 6) {
    const [cx, cy, z] = projisoi(kam, [q.x, q.y, q.z]); if (z <= 0.001) continue;
    const d = Math.hypot(q.x - kam.x, q.y - kam.y, z), R = d > q.r * 1.0005 ? q.r / (kam.f * Math.sqrt(d * d - q.r * q.r)) : 1e3; q._k = [cx, cy, R, d / q.r];
    const asp = W / H; if (cx + R < -asp || cx - R > asp || cy + R < -1 || cy - R > 1 || R < 0.004) { q._k = null; continue; }
    const sk = sisaKamera(kam, q, q.sisus); const sm = q.sisus.maailma(sk);
    if (sm) piirraMaailma(sm, sk, syv + 1); else { const r = kohde(syv + 1); gl.bindFramebuffer(gl.FRAMEBUFFER, r.f); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT); }
  }
  const r = kohde(syv); gl.bindFramebuffer(gl.FRAMEBUFFER, r.f); gl.viewport(0, 0, W, H); gl.disable(gl.BLEND); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT);
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  const hiut = tasot.filter((q) => q.l === 'hiutaleet'), muut = tasot.filter((q) => q.l !== 'hiutaleet');
  const mk = m.maa ? [m.maa.y0 ?? 0, m.maa.kaar ?? 0.006, m.maa.kumpu ?? 0.05, m.maa.zk ?? 0] : [0, 0, 0, 0];
  let zEd = 1e9;
  const sataa = (a, b) => { for (const h of hiut) piirraHiutaleet(h, m, kam, a, b); };
  for (const q of muut) {
    const zq = q.jz ?? q.z ?? 0;
    if (q.jaa && zEd - zq > 0.02) { sataa(zq, zEd); zEd = zq; }
    piirraTaso(q, m, kam, mk, syv);
  }
  sataa(-1e9, zEd);
}
function piirraTaso(q, m, kam, mk, syv) {
  const v = m.valo;
  if (q.l === 'kuva') {
    const k = q.kuva; if (!k || (q.alfa ?? 1) <= 0.002) return; const o = P.kuva; gl.useProgram(o.p); kameraU(o, kam); valoU(o, q.valo || v);
    const w = q.w, h = q.h ?? (q.w * k.h / k.w), x0 = q.x - w * (q.ax ?? 0.5), y0 = q.y - h * (q.ay ?? 0);
    aseta(o, 'uRect', q.peili ? [x0 + w, y0, x0, y0 + h] : [x0, y0, x0 + w, y0 + h]); aseta(o, 'uZ', q.z); aseta(o, 'uKier', q.kier || 0); aseta(o, 'uKesk', q.kesk || [q.x, q.y]); aseta(o, 'uHeil', q.heil || [0, 0]);
    tex0(o, 'uT', k.tex); aseta(o, 'uTk', [k.w, k.h]); const s = q.savy || [1, 1, 1]; aseta(o, 'uSavy', [s[0], s[1], s[2], q.alfa ?? 1]); aseta(o, 'uHehkuV', q.hehku || [0, 0, 0, 0]);
    aseta(o, 'uOmavalo', q.omavalo || 0); aseta(o, 'uTil', q.til ?? 0); aseta(o, 'uSumuK', q.sumuK ?? 1); aseta(o, 'uKiilto', q.kiilto || 0); aseta(o, 'uVesi', q.vesi || 0); aseta(o, 'uHavi', q.havi || [0, 0, 0, 0]);
    if (q.lisaava) gl.blendFunc(gl.ONE, gl.ONE); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); if (q.lisaava) gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  } else if (q.l === 'maa') {
    const k = q.kuva, o = P.maa; gl.useProgram(o.p); kameraU(o, kam); valoU(o, q.valo || v); aseta(o, 'uMk', q.mk || mk);
    const n = q.verkko || [56, 56]; aseta(o, 'uRect', q.rect); aseta(o, 'uN', n); tex0(o, 'uT', k.tex); aseta(o, 'uTk', [k.w, k.h]); const s = q.savy || [1, 1, 1]; aseta(o, 'uSavy', [s[0], s[1], s[2], q.alfa ?? 1]);
    aseta(o, 'uKaus', q.kaus || 0); aseta(o, 'uKausV', q.kausV || [1, 1, 1]); aseta(o, 'uTimantti', q.timantti || 0); aseta(o, 'uSumuK', q.sumuK ?? 1); gl.drawArrays(gl.TRIANGLES, 0, n[0] * n[1] * 6);
  } else if (q.l === 'taivas') {
    const o = P.taivas; gl.useProgram(o.p); kameraU(o, kam); aseta(o, 'uZ', q.z); aseta(o, 'uA', q.ala); aseta(o, 'uB', q.keski); aseta(o, 'uC', q.yla); aseta(o, 'uRaj', q.rajat || [0, 4, 11]);
    aseta(o, 'uLamppu', q.lamppu || [0, 10, 4, 0]); aseta(o, 'uLamppuV', q.lamppuV || [1, 1, 1]); aseta(o, 'uTahdet', q.tahdet || 0); aseta(o, 'uRevo', q.revo || [0, 0, 0, 0]); aseta(o, 'uRengas', q.rengas || [0, 0, 0, 0]);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  } else if (q.l === 'kehra') {
    if (!(q.v[3] > 0.001)) return; const o = P.kehra; gl.useProgram(o.p); kameraU(o, kam); const rx = q.r, ry = q.ry ?? q.r; aseta(o, 'uRect', [q.x - rx, q.y - ry, q.x + rx, q.y + ry]); aseta(o, 'uZ', q.z); aseta(o, 'uKier', q.kier || 0); aseta(o, 'uKesk', [q.x, q.y]); aseta(o, 'uHeil', [0, 0]);
    aseta(o, 'uVari', q.v); aseta(o, 'uPot', q.pot ?? 2); aseta(o, 'uLisa', q.lisa ?? 1); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  } else if (q.l === 'nelio') {   // {p: [[x,y,z] x 4], n: normaali, kuva, savy, alfa, valo}
    const k = q.kuva, o = P.nelio; if (!k || (q.alfa ?? 1) < 0.004) return; gl.useProgram(o.p); kameraU(o, kam); valoU(o, q.valo || v); aseta(o, 'uKul', q.p.flat()); aseta(o, 'uNor', q.n || [0, 1, 0]); tex0(o, 'uT', k.tex); aseta(o, 'uTk', [k.w, k.h]); const s = q.savy || [1, 1, 1]; aseta(o, 'uSavy', [s[0], s[1], s[2], q.alfa ?? 1]);
    aseta(o, 'uKaus', 0); aseta(o, 'uKausV', [0, 0, 0]); aseta(o, 'uTimantti', 0); aseta(o, 'uSumuK', q.sumuK ?? 0); gl.drawArrays(gl.TRIANGLES, 0, 600);
  } else if (q.l === 'leima') {   // kuva maassa kierrettynä: x, pz keskikohta, w (pituus kulkusuuntaan), d (leveys), kier
    if ((q.alfa ?? 1) < 0.004) return; const o = P.leima; gl.useProgram(o.p); kameraU(o, kam); aseta(o, 'uMk', q.mk || mk); aseta(o, 'uRect', [q.x, q.pz, q.w, q.d]); aseta(o, 'uKier', q.kier || 0); tex0(o, 'uT', q.kuva.tex); aseta(o, 'uTk', [q.kuva.w, q.kuva.h]); aseta(o, 'uVari', [...(q.vari || [1, 1, 1]), q.alfa ?? 1]); gl.drawArrays(gl.TRIANGLES, 0, 216);
  } else if (q.l === 'heitto') {
    if (!(q.v[3] > 0.001)) return; const o = P.heitto, k = q.kuva; gl.useProgram(o.p); kameraU(o, kam); const x0 = q.x - q.w * (q.ax ?? 0.5); aseta(o, 'uRect', q.peili ? [x0 + q.w, q.y, x0, q.y + q.h] : [x0, q.y, x0 + q.w, q.y + q.h]); aseta(o, 'uZ', q.pz); aseta(o, 'uMaaY', q.maa ?? 0); aseta(o, 'uSuunta', q.suunta);
    tex0(o, 'uT', k.tex); aseta(o, 'uTk', [k.w, k.h]); aseta(o, 'uVari', q.v); aseta(o, 'uPeh', q.peh || [1.0, 1.2, 0.12]); aseta(o, 'uRaja', q.raja || [0, 0, 0, 0]); aseta(o, 'uRajaP', q.rajaP || 0); gl.drawArrays(gl.TRIANGLES, 0, 384);
  } else if (q.l === 'laikka') {
    if (!(q.v[3] > 0.001)) return; const o = P.laikka; gl.useProgram(o.p); kameraU(o, kam); aseta(o, 'uMk', q.mk || mk); aseta(o, 'uRect', [q.x, q.pz ?? q.z, q.w, q.d]); aseta(o, 'uKier', q.kier || 0); aseta(o, 'uVari', q.v); aseta(o, 'uPot', q.pot ?? 1.2); aseta(o, 'uLisa', q.lisa ?? 0); gl.drawArrays(gl.TRIANGLES, 0, 216);
  } else if (q.l === 'kuula') {
    if (!q._k) return; const o = P.kuula, [cx, cy, R, d] = q._k; gl.useProgram(o.p); aseta(o, 'uAsp', [W / H, 1 / H]); aseta(o, 'uJit', nyt.jit); aseta(o, 'uKe', [cx, cy, R, d]); aseta(o, 'uHpx', H); aseta(o, 'uT0', nyt.t);
    const e = Math.min(1, Math.max(0, (d - 1.02) / 1.3)), k = e * e * (3 - 2 * e); aseta(o, 'uLasi', [k * (q.linssi ?? 1), q.reuna ?? 1, (q.heijastus ?? 1) * Math.min(1, k * 1.6), q.alfa ?? 1]);
    aseta(o, 'uEnvY', q.envY || [0.10, 0.14, 0.24]); aseta(o, 'uEnvA', q.envA || [0.02, 0.03, 0.05]); aseta(o, 'uKiiltoV', q.kiiltoV || [0.5, 0.62, 0.85]); aseta(o, 'uKall', (kam.kall || 0) + (q.kall || 0)); aseta(o, 'uRaot', q.pimea || 0);
    tex0(o, 'uSis', RTt[syv + 1].t); const s = q.saro; aseta(o, 'uSaroK', s ? (q.saroK ?? 1) : 0); tex0(o, 'uSaro', s ? s.tex : RTt[syv + 1].t, 1); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  } else if (q.l === 'sirpale') piirraSirpale(q, kam, syv);
  else if (q.l === 'pirstale') { const s = q.sisus; piirraMaailma(s.maailma, s.kam, syv + 1); takaisin(syv); for (const p of q.palat) lasi(p, p.v, kam, syv, 1, p.s); }
  else if (q.l === 'oma') q.piirra(gl, { kam, m, W, H, aseta, tex0, kameraU, valoU, P });
}
const takaisin = (syv) => { gl.bindFramebuffer(gl.FRAMEBUFFER, RTt[syv].f); gl.viewport(0, 0, W, H); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); };
// sirpaleen paikallinen piste -> maailma: kierto omassa tasossa (kier), kallistus (nyok), kääntö pystyakselin ympäri (yaw)
export function sirpalePiste(q, [u, v, w = 0]) { const c = Math.cos(q.kier || 0), s = Math.sin(q.kier || 0), cn = Math.cos(q.nyok || 0), sn = Math.sin(q.nyok || 0), cy = Math.cos(q.yaw || 0), sy = Math.sin(q.yaw || 0); const a = c * u - s * v, b0 = s * u + c * v, b = cn * b0 - sn * w, z = sn * b0 + cn * w; return [q.x + cy * a + sy * z, q.y + b, q.z - sy * a + cy * z]; }
function lasi(q, v, kam, syv, tila, s) {
  if (v.some((p) => p[2] - kam.z < 0.12)) return; const o = P.sirp; gl.useProgram(o.p); kameraU(o, kam); const n = v.length, tay = (a, k) => { const r = a.flat(); while (r.length < 8 * k) r.push(0); return r; };
  aseta(o, 'uV', tay(v, 3)); aseta(o, 'uQ', tay(q.pts, 2)); aseta(o, 'uS', tay(s || q.pts, 2)); aseta(o, 'uN', n); aseta(o, 'uTila', tila); aseta(o, 'uFas', q.fas ?? 0.12); aseta(o, 'uSuih', q.suih ?? 9); aseta(o, 'uKoko', q.koko ?? 2); aseta(o, 'uAlfa', q.alfa ?? 1);
  aseta(o, 'uReunaV', q.reunaV || [0.6, 0.7, 0.9]); aseta(o, 'uKiiltoV', q.kiiltoV || [0.2, 0.2, 0.25]); aseta(o, 'uSavy3', q.savy || [1, 1, 1]); tex0(o, 'uSis', RTt[tila === 0 || tila === 1 ? syv + 1 : 0] && tila < 2 ? RTt[syv + 1].t : tyhjaTex()); gl.drawArrays(gl.TRIANGLE_FAN, 0, n);
}
let tyhja = null; function tyhjaTex() { if (!tyhja) { tyhja = gl.createTexture(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tyhja); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([0, 0, 0, 255])); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); } return tyhja; }
function piirraSirpale(q, kam, syv) {
  const v = q.pts.map((p) => sirpalePiste(q, p)), pr = v.map((p) => projisoi(kam, p)), asp = W / H; if (pr.some((p) => p[2] < 0.12)) return;
  if (pr.every((p) => p[0] < -asp) || pr.every((p) => p[0] > asp) || pr.every((p) => p[1] < -1) || pr.every((p) => p[1] > 1)) return;
  if (q.sisus) { const sk = sisaKamera(kam, { x: q.x, y: q.y, z: q.z, r: q.r ?? 1, kall: 0 }, q.sisus), sm = q.sisus.maailma(sk), raja = q.sisus.keski[2] + (q.lahin ?? -1.5); piirraMaailma({ ...sm, tasot: sm.tasot.filter((x) => x && (x.l === 'hiutaleet' || (x.z ?? 0) > raja)) }, sk, syv + 1); takaisin(syv); }
  if (q.paksuus) lasi({ ...q }, q.pts.map((p) => sirpalePiste(q, [p[0], p[1], q.paksuus])), kam, syv, 2);
  lasi(q, v, kam, syv, q.sisus ? 0 : 3);
}
function piirraHiutaleet(h, m, kam, z0, z1) {
  const n = Math.round(h.maara || 0); if (n < 1 || (h.alfa ?? 1) <= 0.002) return;
  const o = P.hiut; gl.useProgram(o.p); kameraU(o, kam); valoU(o, h.valo || m.valo); const [x, y, z] = h.keski || [0, 0, 0], v = h.virta;
  aseta(o, 'uTila', [x, y, z, h.sade]); aseta(o, 'uTila2', [h.korkeus, h.koko, h.siemen || 1, h.suora || 0]); aseta(o, 'uVirta', [v.kierto, v.vajoama, v.ilmassa, v.myrsky]); aseta(o, 'uVirta2', [v.spin, v.tuuli || 0, v.nousu || 0, v.aika]);
  aseta(o, 'uZv', [z0, z1]); aseta(o, 'uAine', h.aine ?? 1); aseta(o, 'uVaalea', h.vaalea || [1, 1, 1]); aseta(o, 'uTumma', h.tumma || [0.05, 0.06, 0.08]); aseta(o, 'uValke', h.valke ?? 5); aseta(o, 'uPeittoH', h.alfa ?? 1);
  if (h.lisaava) gl.blendFunc(gl.ONE, gl.ONE); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, n); if (h.lisaava) gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
}

// Kohtauksen piirto: g = rungon antama {gl, ulos, t, jit, W, H}; maailma ja kamera
export function piirraPino(g, maailma, kam) {
  alustaGL(g.gl); W = g.W; H = g.H; gl.bindVertexArray(vao); gl.disable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE); gl.disable(gl.SCISSOR_TEST);
  nyt = { t: g.t, jit: [g.jit[0] * 2 / H, g.jit[1] * 2 / H] };
  piirraMaailma(maailma, kam, 0);
  gl.disable(gl.BLEND); gl.bindFramebuffer(gl.FRAMEBUFFER, g.ulos.f); gl.viewport(0, 0, W, H); const o = P.linssi; gl.useProgram(o.p); aseta(o, 'uAsp', [W / H, 1 / H]); aseta(o, 'uT0', g.t); aseta(o, 'uL', maailma.linssi || [0, 0, 0, 0]); tex0(o, 'uSis', RTt[0].t); gl.drawArrays(gl.TRIANGLES, 0, 3);
  gl.bindVertexArray(g.vao);
}
export const valmistele = (g) => alustaGL(g);
