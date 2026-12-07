// Yhteinen GLSL ES 3.0 -kirjasto: hash, kohina (value/simplex/fbm), sdf-perusmuodot, väriavaruudet, pehmeät sekoitukset.
// Liitetään jokaisen kohtauksen fragment-shaderin alkuun. Kaikki puhtaita funktioita; kokonaislukuhash (uint) on toistettava.
export const GLSL_KIRJASTO = /* glsl */`
const float PI = 3.14159265358979;
const float TAU = 6.28318530717959;

// ---------- hash (uint-pohjainen, ei sin-hashia) ----------
uint hashU(uint x){ x ^= x >> 16u; x *= 0x7feb352du; x ^= x >> 15u; x *= 0x846ca68bu; x ^= x >> 16u; return x; }
float hash11(float p){ return float(hashU(floatBitsToUint(p))) * (1.0/4294967295.0); }
float hash21(vec2 p){ uint h = hashU(floatBitsToUint(p.x) ^ hashU(floatBitsToUint(p.y) + 0x9e3779b9u)); return float(h) * (1.0/4294967295.0); }
vec2  hash22(vec2 p){ uint h = hashU(floatBitsToUint(p.x) ^ hashU(floatBitsToUint(p.y) + 0x9e3779b9u)); return vec2(float(h & 0xffffu), float(h >> 16u)) * (1.0/65535.0); }
float hash31(vec3 p){ uint h = hashU(floatBitsToUint(p.x) ^ hashU(floatBitsToUint(p.y) ^ hashU(floatBitsToUint(p.z) + 0x85ebca6bu))); return float(h) * (1.0/4294967295.0); }
vec3  hash33(vec3 p){ uint h = hashU(floatBitsToUint(p.x) ^ hashU(floatBitsToUint(p.y) ^ hashU(floatBitsToUint(p.z) + 0x85ebca6bu)));
  return vec3(float(h & 0x3ffu), float((h >> 10u) & 0x3ffu), float(h >> 20u)) * (1.0/vec3(1023.0, 1023.0, 4095.0)); }

// ---------- pehmeät apufunktiot ----------
float smoother(float a, float b, float x){ x = clamp((x-a)/(b-a), 0.0, 1.0); return x*x*x*(x*(x*6.0-15.0)+10.0); }
float smin(float a, float b, float k){ float h = max(k-abs(a-b), 0.0)/k; return min(a,b) - h*h*k*0.25; }
float smax(float a, float b, float k){ return -smin(-a, -b, k); }
vec3  pehmeaSekoitus(vec3 a, vec3 b, float x){ x = clamp(x,0.0,1.0); return mix(a, b, x*x*(3.0-2.0*x)); }
mat2  rot2(float a){ float c = cos(a), s = sin(a); return mat2(c, -s, s, c); }

// ---------- kohina ----------
float valueNoise(vec2 p){
  vec2 i = floor(p), f = fract(p); vec2 u = f*f*f*(f*(f*6.0-15.0)+10.0);
  return mix(mix(hash21(i), hash21(i+vec2(1,0)), u.x), mix(hash21(i+vec2(0,1)), hash21(i+vec2(1,1)), u.x), u.y);
}
float valueNoise(vec3 p){
  vec3 i = floor(p), f = fract(p); vec3 u = f*f*f*(f*(f*6.0-15.0)+10.0);
  float a = mix(mix(hash31(i), hash31(i+vec3(1,0,0)), u.x), mix(hash31(i+vec3(0,1,0)), hash31(i+vec3(1,1,0)), u.x), u.y);
  float b = mix(mix(hash31(i+vec3(0,0,1)), hash31(i+vec3(1,0,1)), u.x), mix(hash31(i+vec3(0,1,1)), hash31(i+vec3(1,1,1)), u.x), u.y);
  return mix(a, b, u.z);
}
// simplex 2D (arvoalue -1..1)
float simplex(vec2 v){
  const vec4 C = vec4(0.211324865405187, 0.366025403784439, -0.577350269189626, 0.024390243902439);
  vec2 i = floor(v + dot(v, C.yy)); vec2 x0 = v - i + dot(i, C.xx);
  vec2 i1 = (x0.x > x0.y) ? vec2(1.0, 0.0) : vec2(0.0, 1.0);
  vec4 x12 = x0.xyxy + C.xxzz; x12.xy -= i1;
  vec2 g0 = hash22(i) * 2.0 - 1.0, g1 = hash22(i + i1) * 2.0 - 1.0, g2 = hash22(i + 1.0) * 2.0 - 1.0;
  vec3 m = max(0.5 - vec3(dot(x0,x0), dot(x12.xy,x12.xy), dot(x12.zw,x12.zw)), 0.0);
  m = m*m; m = m*m;
  vec3 h = vec3(dot(g0,x0), dot(g1,x12.xy), dot(g2,x12.zw));
  return 70.0 * dot(m, h) * 1.1;
}
// simplex 3D (arvoalue noin -1..1)
float simplex(vec3 v){
  const vec2 C = vec2(1.0/6.0, 1.0/3.0);
  vec3 i = floor(v + dot(v, C.yyy)); vec3 x0 = v - i + dot(i, C.xxx);
  vec3 g = step(x0.yzx, x0.xyz); vec3 l = 1.0 - g;
  vec3 i1 = min(g.xyz, l.zxy), i2 = max(g.xyz, l.zxy);
  vec3 x1 = x0 - i1 + C.xxx, x2 = x0 - i2 + C.yyy, x3 = x0 - 0.5;
  vec4 m = max(0.5 - vec4(dot(x0,x0), dot(x1,x1), dot(x2,x2), dot(x3,x3)), 0.0);
  m = m*m; m = m*m;
  vec3 g0 = hash33(i)*2.0-1.0, g1 = hash33(i+i1)*2.0-1.0, g2 = hash33(i+i2)*2.0-1.0, g3 = hash33(i+1.0)*2.0-1.0;
  return 32.0 * dot(m, vec4(dot(g0,x0), dot(g1,x1), dot(g2,x2), dot(g3,x3)));
}
float fbm(vec2 p, int oct){ float a = 0.5, s = 0.0; for(int i=0;i<8;i++){ if(i>=oct) break; s += a*valueNoise(p); p = p*2.03 + 17.1; a *= 0.5; } return s; }
float fbm(vec3 p, int oct){ float a = 0.5, s = 0.0; for(int i=0;i<8;i++){ if(i>=oct) break; s += a*valueNoise(p); p = p*2.03 + 17.1; a *= 0.5; } return s; }
float fbmSimplex(vec2 p, int oct){ float a = 0.5, s = 0.0; for(int i=0;i<8;i++){ if(i>=oct) break; s += a*simplex(p); p = p*2.03 + 17.1; a *= 0.5; } return s; }
float fbmSimplex(vec3 p, int oct){ float a = 0.5, s = 0.0; for(int i=0;i<8;i++){ if(i>=oct) break; s += a*simplex(p); p = p*2.03 + 17.1; a *= 0.5; } return s; }

// ---------- sdf-perusmuodot (etäisyys, negatiivinen sisällä) ----------
float sdCircle(vec2 p, float r){ return length(p) - r; }
float sdBox(vec2 p, vec2 b){ vec2 d = abs(p) - b; return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0); }
float sdRoundBox(vec2 p, vec2 b, float r){ return sdBox(p, b - r) - r; }
float sdSegment(vec2 p, vec2 a, vec2 b){ vec2 pa = p-a, ba = b-a; float h = clamp(dot(pa,ba)/dot(ba,ba), 0.0, 1.0); return length(pa - ba*h); }
float sdRing(vec2 p, float r, float w){ return abs(length(p) - r) - w; }
float sdTriangle(vec2 p, vec2 a, vec2 b, vec2 c){
  vec2 e0=b-a, e1=c-b, e2=a-c, v0=p-a, v1=p-b, v2=p-c;
  vec2 pq0=v0-e0*clamp(dot(v0,e0)/dot(e0,e0),0.0,1.0), pq1=v1-e1*clamp(dot(v1,e1)/dot(e1,e1),0.0,1.0), pq2=v2-e2*clamp(dot(v2,e2)/dot(e2,e2),0.0,1.0);
  float s = sign(e0.x*e2.y - e0.y*e2.x);
  vec2 d = min(min(vec2(dot(pq0,pq0), s*(v0.x*e0.y-v0.y*e0.x)), vec2(dot(pq1,pq1), s*(v1.x*e1.y-v1.y*e1.x))), vec2(dot(pq2,pq2), s*(v2.x*e2.y-v2.y*e2.x)));
  return -sqrt(d.x)*sign(d.y);
}
// sdf -> peitto (aa = reunan pehmeys kuvapisteinä; kohtaus antaa esim. 1.5/uRes.y*2.0)
float peitto(float d, float aa){ return 1.0 - smoothstep(-aa, aa, d); }

// ---------- väriavaruudet (lineaarinen sRGB <-> Oklab; kohtauksen paluuarvo on LINEAARINEN sRGB) ----------
vec3 srgbToLinear(vec3 c){ return mix(c/12.92, pow((c+0.055)/1.055, vec3(2.4)), step(0.04045, c)); }
vec3 linearToSrgb(vec3 c){ c = max(c, 0.0); return mix(c*12.92, 1.055*pow(c, vec3(1.0/2.4)) - 0.055, step(0.0031308, c)); }
vec3 linearToOklab(vec3 c){
  float l = 0.4122214708*c.r + 0.5363325363*c.g + 0.0514459929*c.b;
  float m = 0.2119034982*c.r + 0.6806995451*c.g + 0.1073969566*c.b;
  float s = 0.0883024619*c.r + 0.2817188376*c.g + 0.6299787005*c.b;
  l = pow(max(l,0.0), 1.0/3.0); m = pow(max(m,0.0), 1.0/3.0); s = pow(max(s,0.0), 1.0/3.0);
  return vec3(0.2104542553*l + 0.7936177850*m - 0.0040720468*s, 1.9779984951*l - 2.4285922050*m + 0.4505937099*s, 0.0259040371*l + 0.7827717662*m - 0.8086757660*s);
}
vec3 oklabToLinear(vec3 c){
  float l = c.x + 0.3963377774*c.y + 0.2158037573*c.z, m = c.x - 0.1055613458*c.y - 0.0638541728*c.z, s = c.x - 0.0894841775*c.y - 1.2914855480*c.z;
  l = l*l*l; m = m*m*m; s = s*s*s;
  return vec3(4.0767416621*l - 3.3077115913*m + 0.2309699292*s, -1.2684380046*l + 2.6097574011*m - 0.3413193965*s, -0.0041960863*l - 0.7034186147*m + 1.7076147010*s);
}
vec3 oklabToSrgb(vec3 c){ return linearToSrgb(oklabToLinear(c)); }
vec3 srgbToOklab(vec3 c){ return linearToOklab(srgbToLinear(c)); }
vec3 oklch(float L, float C, float hRad){ return oklabToLinear(vec3(L, C*cos(hRad), C*sin(hRad))); }   // -> lineaarinen sRGB
// sekoitus Oklabissa (a, b lineaarisia sRGB:itä) ja pehmeä versio
vec3 mixOklab(vec3 a, vec3 b, float x){ return oklabToLinear(mix(linearToOklab(a), linearToOklab(b), x)); }
vec3 mixOklabPehmea(vec3 a, vec3 b, float x){ x = clamp(x,0.0,1.0); return mixOklab(a, b, x*x*(3.0-2.0*x)); }
// sRGB-heksasta (0xRRGGBB) lineaariseksi
vec3 hex(int h){ return srgbToLinear(vec3(float((h>>16)&255), float((h>>8)&255), float(h&255))/255.0); }

// ---------- resoluutioriippumattomuus, kamera, kerrokset (runko asettaa uPx, uRes, uKamera) ----------
// p-avaruus: y -1..1 (korkeus = 2 yksikköä), joten 1080p-pikseli = 2/1080 yksikköä, näytön pikseli = 2/uRes.y.
float px1080(float n){ return n * 2.0 / 1080.0; }             // n pikseliä 1080p:ssä, p-yksiköinä (sama koko kaikilla resoluutioilla)
float aa(){ return 2.0 / uRes.y; }                            // yksi näytön pikseli p-yksiköinä: peitto(d, aa()) = terävä, mutta alias-vapaa reuna
vec2 pUv(vec2 p){ return p * 0.5 / vec2(uRes.x / uRes.y, 1.0) + 0.5; }   // p -> uv (kanvaskerroksen tekstuurikoordinaatti)
// Parallaksi: palauttaa kerroksen näytekoordinaatin. syvyys 1 = viitetaso (liikkuu täsmälleen uKamera.xy), <1 lähempänä (liikkuu enemmän),
// >1 kauempana (liikkuu vähemmän), iso = lähes paikallaan. zoom skaalautuu samoin (zoom^(1/syvyys)).
vec2 parallaksi(vec2 p, float syvyys){ float d = max(syvyys, 1e-3); return p / pow(max(uKamera.z, 1e-3), 1.0/d) + uKamera.xy / d; }
// esikerrottu "over": ylempi yli alemman
vec4 yli(vec4 ylempi, vec4 alempi){ return ylempi + alempi * (1.0 - ylempi.a); }
// kanvaskerroksen näyte: tekstuuri on RGBA8, esikerrottu sRGB-koodattu -> palauttaa lineaarisen ESIKERROTUN värin (oikea väri ja alfa)
vec4 kerrosTeksel(sampler2D s, vec2 uv){ vec4 c = texture(s, uv); vec3 l = srgbToLinear(c.rgb / max(c.a, 1e-4)); return vec4(l * c.a, c.a); }
`;
