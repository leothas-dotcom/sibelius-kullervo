// VEDOSKOE: ilmeen koe "elävä kaksivärivedos" (docs/konseptit.md, luku "Kantava ilme: postimerkki 1935").
// Jakso 0:26–0:52 (nousu, fermaatti, pääteeman ensiesiintymä). Ei hahmoa (tulee toiselta rakentajalta).
// Yksi painoväri (indigo) lämpimällä paperilla. Kaikki muoto on kaiverrettua viivaa: tumma väripinta + paperinvalkoiset
// viivat ja pinnat; valo = viivan paksuus/tiheys, muoto = viivan suunta. Ei liukuvärejä, ei sumeutta, ei ääriviivoja.
// Pienin viiva ja pienin väli 2,5 px 1080p:ssä (viiva()); tiheämpi viivoitus sulkeutuu umpipinnaksi tai paperiksi.
// Käyttö: visual/index.html?kohtaus=vedoskoe
//
// ANKKURITAULUKKO (saannot 9)
//   näkyvä asia / liike                       | cue / kanava                                         | aikavakio
//   viivoitus "kaivertuu" esiin (viivat        | cresc_aalto: kaksi viimeistä, jotka päättyvät ennen   | edistys = juokseva maksimi
//     pitenevät ja syvenevät), uK              |   pääteeman ensiesiintymää (nyt _003, _004); edistys  |   S.pehmea(0.05, 0.4) cuen
//                                              |   orkesteri_aanekkyys-kanavasta cuen sisällä          |   alun ja lopun tason välillä
//   veden viivojen aaltoilu (amplitudi)        | orkesteri_aanekkyys                                  | S.pehmea nousu 0.6, lasku 2.5
//   veden viivojen aaltoilu (vaihe, kulku)     | orkesteri_aanekkyys (+0.15) voimana                   | S.voima massa 1.5, kitka 1
//   kaislojen ja honkien latvojen taipuma      | orkesteri_aanekkyys (-0.55) voimana, jousi            | S.voima massa 2, kitka 1.5, jousi 1;
//                                              |                                                      |   viive kaisloilla 0.2–0.55 s, latvoilla 0.75–1.05 s
//   pilvien hidas ajelehtiminen                | sama aaltojen vaihe (tuuli)                          | (S.voima yllä)
//   liike pidättyy fermaatissa                 | cue fermaatti (alku..loppu)                           | voimat x0.3, reunat 0.2 s
//   RENGAS järven yli rannan keskeltä          | teema paateema: ensiesiintymän savelet_arvio,        | säde 2.0(1-e^(-dt/2.6)) + 0.04 dt;
//     (viivoitus paksunee ja tihenee)          |   yksi rengas / sävel; epävarma sävel 0.55x;         |   hiipuu e^(-dt/2.2); voima ~ sqrt(kesto)
//   rungon valoviilto (yksi honka)             | cue aksentti_A (honka = hash(cuen järjestysnumero))   | S.isku nousu 0.08, lasku 1.2
//   kamera liukuu oikealle                     | 0.15 + orkesteri_aanekkyys voimana                    | S.voima massa 6, kitka 2; 0.045 p/yks.
//                                              |   (nolla = pääteeman ensiesiintymän alku)            |   (~0.6 % ruudun leveydestä/s)
//   parallaksi (5 tasoa)                       | kamera                                               | taivas 9, kaukoharju 5.5, metsä 3.2,
//                                              |                                                      |   vesi 3.2→0.66 riveittäin, honkat 1.35, etuala 0.85
// Paperin kuitu on paperissa (ruudun koordinaatit, ei liiku); musteen epätasaisuus on laatassa (liikkuu tason mukana).
export const id = 'vedoskoe';

// ---------------- parametrit (aikavakiot; ajat tulevat datasta) ----------------
const KAIV = { pohja: 0.2, osuudet: [0.3, 0.5], nousu: 0.05, lasku: 0.4 };
const TUULI = { nolla: 0.55, massa: 2, kitka: 1.5, jousi: 1, dt: 0.15, n: 8 };
const AALTO = { nousu: 0.6, lasku: 2.5, nolla: 0.55, vali: 0.3, massa: 1.5, kitka: 1, pohja: 0.15 };
const KAMERA = { pohja: 0.15, massa: 6, kitka: 2, skaala: 0.045 };
const FERM = { reuna: 0.2, jaljella: 0.3 };
const RENGAS = { n: 16, matka: 2.0, tau: 2.6, jatko: 0.04, hiipuu: 2.2, nousu: 0.12, epavarma: 0.55 };
const ISKU = { nousu: 0.08, lasku: 1.2 };

const clamp = (x, a, b) => (x < a ? a : x > b ? b : x);
const smooth = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };

// ---------------- yhteinen GLSL (kaikki kerrokset) ----------------
const YHT = /* glsl */`
uniform float uK;              // kaiverrus 0..1
uniform float uTuuli[8];       // tuulen taipuma viiveillä 0, 0.15, ..., 1.05 s
uniform float uAalto, uVaihe;  // veden aaltoilun amplitudi 0..1 ja vaihe
uniform float uRengasR[16];
uniform float uRengasA[16];
uniform float uIsku0, uIsku1;  // A-aksentti, honka 0 / 1

const float VMIN = 2.5;        // pienin viiva ja väli (1080p-px)
const float Y_RANTA = -0.16;   // vastarannan vesiraja (ruudun p-yks.)
const float SYV_KAUKO = 3.2;   // vastarannan syvyys
const float Y_V = 0.059;       // veden katoamislinja (metsän takana)
const float C_V = 0.701;       // veden rivin syvyys = C_V / (Y_V - y)
const vec2 RENGAS0 = vec2(0.135, 0.9);   // renkaan origo veden tasossa (X, Z): rannan keskikohta, hahmon tuleva paikka

float sq(float x){ return x*x; }

vec3 paperiVari(vec2 p){
  vec3 c = oklch(0.94, 0.025, 1.5708);
  float k1 = valueNoise(vec2(p.x*240.0, p.y*55.0)) - 0.5;          // kuitu vaakaan
  float k2 = valueNoise(vec2(p.x*70.0 + 7.3, p.y*380.0)) - 0.5;    // kuitu pystyyn
  float pi = fbm(p*2.5 + 3.0, 3) - 0.5;                            // massan pilvisyys
  return c * (1.0 + 0.028*k1 + 0.018*k2 + 0.03*pi);
}
vec3 musteVari(){ return oklch(0.36, 0.11, 4.625); }

float tuuli(float viive){
  float x = clamp(viive / 0.15, 0.0, 6.999);
  int i = int(floor(x)); float f = x - float(i);
  return mix(uTuuli[i], uTuuli[i + 1], f);
}

// Kaiverruksen pituusmaski: viiva kasvaa siemenkohdistaan pitkin linjaa uK:n mukana; kärki kapenee.
float kaiv(float v, float n, float siemen){
  float r = valueNoise(vec2(v*2.7 + siemen*13.1, n*1.37 + siemen*5.3));
  return smoothstep(r - 0.02, r + 0.10, uK*1.15 - 0.05);
}

// Kaiverrettu viiva. u = viivakoordinaatti (keskus kun fract(u) = 0.5), sp = väli 1080p-px, T = sävy (musteen osuus),
// e = pituusmaski, q = laatan koordinaatti (reunan karheus). Palauttaa musteen peiton.
float viiva(float u, float sp, float T, float e, vec2 q){
  float s = sp / uPx;
  float wm = VMIN / uPx;
  float w = clamp(T * mix(0.55, 1.0, uK), 0.0, 1.0) * clamp(e, 0.0, 1.0) * s;
  w = w >= wm ? w : wm * smoothstep(0.4*wm, wm, w);           // ohut -> kärki kapenee pois, ei hiusviivaa
  float g = s - w;
  g = g >= wm ? g : wm * smoothstep(0.4*wm, wm, g);           // kapea väli -> umpeutuu
  w = s - g;
  float karhe = (valueNoise(q*300.0) - 0.5) * 0.35 / uPx;
  float d = abs(fract(u) - 0.5) * s + karhe;
  float dg = 0.5*s - d;
  float c = w <= g ? clamp(0.5*w - d + 0.5, 0.0, 1.0) * min(w, 1.0)
                   : 1.0 - clamp(0.5*g - dg + 0.5, 0.0, 1.0) * min(g, 1.0);
  float tih = smoothstep(2.0*wm, 2.4*wm, s);
  return mix(smoothstep(0.35, 0.65, T*e), c, tih);
}

void paalle(inout vec2 L, float m, float k){ L = vec2(m, m*k) + L*(1.0 - m); }
vec4 valmis(vec2 L, vec2 p, vec2 q){
  // painojälki laatassa: hyvin loiva musteen vaihtelu + harvat terävät paperipilkut, joihin muste ei tarttunut
  float pilkku = smoothstep(0.87, 0.90, valueNoise(q*140.0)) * smoothstep(0.70, 0.78, valueNoise(q*17.0 + 7.0));
  float tih = (0.97 + 0.03*valueNoise(q*6.0)) * (1.0 - 0.55*pilkku);
  float k = L.y * tih;
  vec3 rgb = paperiVari(p) * (L.x - k) + musteVari() * k;
  return vec4(rgb, L.x);
}

// Neulastupsu: litteä ellipsi, jonka reuna on koottu kaarista (puupiirroksen tupsu). Palauttaa etäisyyden (p-yks.).
// n = kaarien määrä, s = siemen. ulos: sisasyv = syvyys reunasta 0..1, suunta = keskeltä ulos (valoa varten).
float tupsu(vec2 q, vec2 c, vec2 r, float n, float s, out float sisasyv, out vec2 suunta){
  vec2 dd = (q - c) / r;
  dd.y *= dd.y < 0.0 ? 1.45 : 1.0;                // litteämpi alapinta
  float rr = length(dd);
  suunta = dd / max(rr, 1e-3);
  float a = atan(dd.y, dd.x) / TAU + 0.5;
  float x = a*n + fract(s*0.618);
  float k = mod(floor(x), n);
  float f = fract(x)*2.0 - 1.0;
  float kaari = (1.0 - f*f) * (0.45 + 0.55*hash11(k + s*7.0));
  float m = min(r.x, r.y);
  float d = (rr - 1.0 - 0.16*kaari) * m;
  sisasyv = clamp(-d / m, 0.0, 1.0);
  return d;
}
// Tupsun viivoitus: vaakaviivat, jotka kaartuvat tupsun yli (ei sisäkkäisiä ääriviivoja = ei ornamenttia).
// Valo vasemmalta ylhäältä: yläreuna ohut viiva, alapuoli umpeen.
float tupsuViiva(vec2 q, vec2 c, vec2 r, float sy, vec2 su, float sp, float e){
  float valo = clamp(dot(su, vec2(-0.45, 0.89)), 0.0, 1.0) * (1.0 - smoothstep(0.0, 0.8, sy));
  float u = (q.y - c.y - 0.45*r.y*sqrt(sy) + 0.12*(q.x - c.x)) / px1080(sp);
  return viiva(u, sp, 1.0 - 0.7*valo, e, q);
}

// ---- vastarannan metsä ----
float metsaVerho(float x){
  return 0.205 - 0.035*smoothstep(-1.9, -0.6, x) - 0.06*smoothstep(-0.3, 0.75, x) - 0.075*smoothstep(0.85, 1.45, x)
       + 0.018*(valueNoise(vec2(x*3.0, 1.7)) - 0.5);
}
vec2 metsa(vec2 q){
  vec2 L = vec2(0.0);
  float y0 = Y_RANTA + px1080(1.0);
  float yy = q.y - y0;
  if (yy < -px1080(2.0) || yy > 0.30) return L;
  float H = metsaVerho(q.x);
  // aluskasvi: nuori kuusikko, sahalaitainen yläreuna, pystyt valoraot
  float xi = q.x / 0.014;
  float hi = hash11(floor(xi) + 3.0);
  float saha = 1.0 - abs(fract(xi) - 0.5)*2.0;
  float Hu = H*(0.30 + 0.18*valueNoise(vec2(q.x*9.0, 2.3))) + 0.014*saha*(0.4 + hi);
  float mu = peitto(max(yy - Hu, -yy), aa()*0.7);
  float uA = q.x / px1080(6.5);
  float TA = 0.84 + 0.40*(valueNoise(vec2(q.x*60.0, q.y*7.0)) - 0.5);
  paalle(L, mu, viiva(uA, 6.5, TA, kaiv(q.y*3.0, floor(uA), 1.0), q));
  // männyt: suorat rungot vaaleaa taivasta vasten, litteät kerroksiset latvat
  float cw = 0.036;
  float ci = floor(q.x / cw);
  for (int k = -2; k <= 2; k++){
    float i = ci + float(k);
    float h1 = hash11(i*1.31 + 0.5), h2 = hash11(i*2.77 + 4.1), h3 = hash11(i*3.93 + 8.3), h4 = hash11(i*5.11 + 1.9);
    float tx = (i + 0.5 + 0.8*(h1 - 0.5))*cw;
    float Hx = metsaVerho(tx);
    if (Hx < 0.065 || h4 < 0.15) continue;
    float Ht = Hx*(0.70 + 0.42*h2);
    float rx = cw*(0.55 + 0.70*h3);
    float ry = 0.008 + 0.055*Hx*(0.6 + 0.6*h1);
    vec2 cc = vec2(tx + (h3 - 0.5)*0.012, y0 + Ht - ry*0.8);
    float rxT = tx + 0.008*(h2 - 0.5)*(yy/Ht);
    float dR = max(abs(q.x - rxT) - px1080(1.4), max(Hu*0.5 - yy, q.y - cc.y));
    paalle(L, peitto(dR, aa()*0.7) * kaiv(q.y*4.0, i, 2.0), 1.0);
    for (int m = 0; m < 3; m++){
      if (m == 1 && h2 < 0.30) continue;
      if (m == 2 && (h4 < 0.55 || Ht < 0.12)) continue;
      float sgn = h1 < 0.5 ? 1.0 : -1.0;
      vec2 c2 = m == 0 ? cc : (m == 1 ? cc + vec2(sgn*rx*0.75, -ry*1.5) : cc + vec2(-sgn*rx*0.55, -ry*2.8));
      vec2 r2 = m == 0 ? vec2(rx, ry) : (m == 1 ? vec2(rx*0.62, ry*0.8) : vec2(rx*0.5, ry*0.7));
      float sy; vec2 su;
      float dc = tupsu(q, c2, r2, 5.0 + floor(4.0*h3), i + float(m)*3.0, sy, su);
      paalle(L, peitto(dc, aa()*0.7), tupsuViiva(q, c2, r2, sy, su, 6.5, 1.0));
    }
  }
  return L;
}
// heijastukseen pelkistetty metsän ääriviiva (vesi pilkkoo sen viivoiksi)
float metsaHeijastus(vec2 q){
  float y0 = Y_RANTA + px1080(1.0);
  float yy = q.y - y0;
  float H = metsaVerho(q.x) * (0.62 + 0.30*valueNoise(vec2(q.x*16.0, 4.0)));
  return peitto(yy - H, aa()) * step(-0.01, yy);
}
`;

// ---------------- 1. peruskerros: taivas (syvyys 9) ja kaukainen harju (5.5) ----------------
export const frag = YHT + /* glsl */`
float pilviKentta(vec2 q){
  float c = 0.0;
  c = max(c, 1.0 - length((q - vec2(1.05, 0.46)) / vec2(0.58, 0.15)));
  c = max(c, 1.0 - length((q - vec2(1.38, 0.60)) / vec2(0.34, 0.15)));
  c = max(c, 1.0 - length((q - vec2(0.72, 0.40)) / vec2(0.32, 0.08)));
  c = max(c, 1.0 - length((q - vec2(-0.90, 0.80)) / vec2(0.75, 0.045)));
  c = max(c, 1.0 - length((q - vec2(-0.20, 0.90)) / vec2(0.48, 0.035)));
  return c + 0.13*(fbm(q*vec2(3.0, 6.0) + 1.0, 4) - 0.5);
}
vec3 kohtaus(vec2 p, vec2 uv){
  vec2 L = vec2(1.0, 0.0);
  vec2 q = parallaksi(p, 9.0);
  vec2 qp = q + vec2(-uVaihe*0.003, 0.0);          // pilvet ajelehtivat tuulen mukana
  float yy = q.y + 0.022*q.x*q.x;                    // loiva taivaankaari
  float u = yy / px1080(7.0);
  float Ts = 0.62*smoothstep(0.02, 1.05, q.y) * (0.72 + 0.28*smoothstep(-1.6, 0.6, q.x));   // valo vasemmalta
  float cf = pilviKentta(qp);
  float cl = pilviKentta(qp + vec2(-0.05, 0.08));    // kohti valoa: jos sekin on pilveä, ollaan varjossa
  float varjo = smoothstep(0.0, 0.3, cl) * smoothstep(0.0, 0.12, cf);
  float Tc = 0.12 + 0.55*varjo;
  float T = mix(Ts, Tc, smoothstep(-0.01, 0.01, cf));
  paalle(L, 1.0, viiva(u, 7.0, T, kaiv(q.x, floor(u), 0.0), q));
  // kaukainen harju oikealla (ilmaperspektiivi: vaalea, harva viiva)
  vec2 qr = parallaksi(p, 5.5);
  float ytop = Y_RANTA + 0.03 + 0.085*smoothstep(0.2, 1.4, qr.x)*(1.0 - 0.5*smoothstep(1.8, 2.6, qr.x))
             + 0.025*(fbm(vec2(qr.x*2.5, 0.0), 3) - 0.5);
  float mr = peitto(max(qr.y - ytop, Y_RANTA - 0.02 - qr.y), aa()*0.7);
  float ur = qr.y / px1080(6.5);
  float Tr = 0.40 + 0.10*smoothstep(0.0, 0.08, ytop - qr.y);
  paalle(L, mr, viiva(ur, 6.5, Tr, kaiv(qr.x, floor(ur), 3.0), qr));
  return valmis(L, p, q).rgb;
}`;

// ---------------- 2. vastarannan metsä (syvyys 3.2) ----------------
const KAUKO = YHT + /* glsl */`
vec4 kerros(vec2 p, vec2 uv){
  vec2 q = parallaksi(p, SYV_KAUKO);
  vec2 L = metsa(q);
  if (L.x <= 0.0) return vec4(0.0);
  return valmis(L, p, q);
}`;

// ---------------- 3. järvi (rivikohtainen syvyys) ----------------
const VESI = YHT + /* glsl */`
vec4 kerros(vec2 p, vec2 uv){
  if (p.y > Y_RANTA) return vec4(0.0);
  vec2 L = vec2(1.0, 0.0);
  float D = Y_V - p.y;
  float Z = C_V / D;                       // syvyys (parallaksiyksiköt)
  float X = p.x*Z + uKamera.x;             // maailman x
  // aallot: harjat vaakaan, kulkevat kohti katsojaa tuulen vaiheella
  float w = simplex(vec2(X*1.2 + uVaihe*0.10, Z*5.5 - uVaihe*0.55))*0.7
          + simplex(vec2(X*3.1 - uVaihe*0.07, Z*13.0 - uVaihe*1.1))*0.3;
  float a = 0.10 + 0.32*uAalto;
  // renkaat
  float Rw = length(vec2(X, Z) - RENGAS0);
  float rb = 0.0, rd = 0.0;
  for (int k = 0; k < 16; k++){
    float A = uRengasA[k];
    if (A <= 0.0) continue;
    float wk = 0.06 + 0.025*uRengasR[k];
    float x = (Rw - uRengasR[k]) / wk;
    float g = exp(-x*x);
    rb += A*g; rd += A*x*g;
  }
  // viivakoordinaatti: tihenee horisonttiin (vakioväli 6.5 px kaukana, perspektiivi lähellä)
  const float D0 = 0.382, A0 = 6.5/540.0, LAM = 0.0315;
  float uu = D < D0 ? D / A0 : D0/A0 + log(D/D0)/LAM;
  float sp = max(6.5, LAM*D*540.0);
  uu += a*w - 0.6*rd;
  float n = floor(uu);
  float T = 0.05 + 0.27*smoothstep(0.30, 1.05, D);
  // vastarannan heijastus (pelkistetty ääriviiva)
  vec2 qf = vec2(p.x + uKamera.x/SYV_KAUKO + 0.004*w*a, 2.0*Y_RANTA - p.y + 0.006*w*a);
  T = mix(T, 0.56, metsaHeijastus(qf));
  // välke: viiva paisuu ja katkeaa
  float vk = valueNoise(vec2(X*4.0 - uVaihe*0.15, n*0.93));
  T *= 0.5 + 1.0*vk;
  T += 0.6*rb;
  T *= smoothstep(Y_RANTA - px1080(1.5), Y_RANTA - px1080(3.5), p.y);   // vesirajan valkoinen viiva
  paalle(L, 1.0, viiva(uu, sp, T, kaiv(X*0.6, n, 4.0), vec2(X, Z)));
  return valmis(L, p, vec2(X, Z*0.3));
}`;

// ---------------- 4. lähemmät honkat vasemmalla (syvyys 1.35) ----------------
const HONKAT = YHT + /* glsl */`
float rungonX(float i, float h){
  float bx = i < 0.5 ? -1.32 : -0.98;
  float lean = i < 0.5 ? 0.06 : 0.035;
  return bx + lean*h + 0.022*sin(h*1.9 + i*2.0) + tuuli(0.75 + 0.15*i)*0.012*h*h;
}
const float BY = -0.70;   // tyvet etualan niemen ja kiven takana
// latvusmöhkäle j: keskus, säteet, puoli. Latva taipuu tuulessa viiveellä (korkeuden neliö).
void latvusMykky(float i, float fj, out vec2 cc, out vec2 rr, out float side){
  float yb = i < 0.5 ? 0.66 : 0.76;             // latvukset rajautuvat kuvan yläreunaan (kehys)
  float h1 = hash11(fj*3.7 + i*19.0 + 1.0), h2 = hash11(fj*5.3 + i*23.0 + 2.0), h3 = hash11(fj*7.1 + i*29.0 + 3.0);
  float cy = yb + fj*0.085 + 0.04*(h1 - 0.5);
  float hc = cy - BY;
  float leveys = 0.06 + 0.17*sin(PI*clamp((cy - yb)/0.55 + 0.25, 0.0, 1.0));
  side = mod(fj + i + floor(h2*1.6), 2.0) < 0.5 ? -1.0 : 1.0;
  float tj = tuuli(0.8 + 0.12*i + 0.03*fj)*0.010*hc*hc;
  cc = vec2(rungonX(i, hc) + side*leveys*(0.4 + 0.6*h3) + tj, cy);
  rr = vec2(0.11 + 0.06*h3, 0.055 + 0.025*h1);
}
// latvuksen massa: möhkäleet sulautettu, reuna kaarista koottu (neulastupsut). Palauttaa lähimmän möhkäleen tiedot.
float latvusMassa(vec2 q, float i, out vec2 kB, out vec2 cB, out vec2 rB){
  float d = 1e9, best = 1e9;
  kB = vec2(0.0); cB = vec2(0.0); rB = vec2(1.0);
  for (int j = 0; j < 6; j++){
    vec2 cc, rr; float side;
    latvusMykky(i, float(j), cc, rr, side);
    vec2 k = (q - cc) / rr;
    k.y *= k.y < 0.0 ? 1.4 : 1.0;
    float a = atan(k.y, k.x) / TAU + 0.5;
    float x = a*16.0 + float(j)*0.37;
    float f = fract(x)*2.0 - 1.0;
    float kaari = (1.0 - f*f) * (0.5 + 0.5*hash11(mod(floor(x), 16.0) + float(j)*17.0 + i*5.0));
    float dj = (length(k) - 1.0 - 0.10*kaari)*rr.y;
    if (dj < best){ best = dj; kB = k; cB = cc; rB = rr; }
    d = smin(d, dj, 0.02);
  }
  return d + 0.008*(valueNoise(q*40.0 + i*5.0) - 0.5);
}
vec4 kerros(vec2 p, vec2 uv){
  vec2 q = parallaksi(p, 1.35);
  if (q.x > 0.1) return vec4(0.0);
  vec2 L = vec2(0.0);
  for (int it = 0; it < 2; it++){
    float i = float(it);
    float h = q.y - BY;
    float xc = rungonX(i, h);
    float hw = (it == 0 ? 0.046 : 0.033) * (1.0 - 0.45*clamp(h/1.9, 0.0, 1.0));
    float s = (q.x - xc) / hw;
    float mR = peitto(abs(q.x - xc) - hw, aa()*0.7) * step(0.0, h);
    float T = mix(0.40, 1.0, smoothstep(-0.95, 0.25, s));
    float kuori = valueNoise(vec2(s*2.5 + i*5.0, q.y*20.0));
    T += (kuori - 0.5)*0.55*(1.0 - smoothstep(0.1, 0.8, h));     // paksu kaarnalevy alhaalla
    T = mix(T, T*0.78, smoothstep(0.5, 1.1, h));                 // ohut kaarna ylhäällä, vaaleampi
    float isku = it == 0 ? uIsku0 : uIsku1;
    T -= isku*0.95*exp(-sq((s + 0.40)/0.22));                    // A-aksentti: valoviilto
    float u = (q.x - xc) / px1080(6.5);
    paalle(L, mR, viiva(u, 6.5, T, kaiv(q.y*2.0, floor(u) + i*31.0, 5.0 + i), q));
    // kuivat oksantyngät rungon alaosassa
    for (int j = 0; j < 5; j++){
      float fj = float(j);
      float hy = 0.25 + 0.22*fj + 0.06*hash11(fj + i*11.0);
      float sd = hash11(fj*3.3 + i*7.0) < 0.5 ? -1.0 : 1.0;
      vec2 oa = vec2(rungonX(i, hy), BY + hy), ob = oa + vec2(sd*(0.05 + 0.04*hash11(fj*5.1 + i)), 0.03);
      float tO = clamp(dot(q - oa, ob - oa) / dot(ob - oa, ob - oa), 0.0, 1.0);
      float dO = sdSegment(q, oa, ob) - mix(px1080(3.5), px1080(1.6), tO);
      paalle(L, peitto(dO, aa()*0.7) * kaiv(tO, fj + i*5.0, 8.5), 1.0);
    }
    // oksat latvusmöhkäleisiin
    for (int j = 0; j < 6; j++){
      float fj = float(j);
      vec2 cc, rr; float side;
      latvusMykky(i, fj, cc, rr, side);
      float xcy = rungonX(i, cc.y - BY);
      vec2 oa = vec2(xcy, cc.y - 0.05), ob = cc + vec2(-side*rr.x*0.3, -rr.y*0.3);
      float tO = clamp(dot(q - oa, ob - oa) / dot(ob - oa, ob - oa), 0.0, 1.0);
      float dO = sdSegment(q, oa, ob) - mix(px1080(5.5), px1080(2.8), tO);
      paalle(L, peitto(dO, aa()*0.7) * kaiv(tO, fj + i*9.0, 8.0), 1.0);
    }
    // latvus: yksi yhtenäinen neulasmassa (möhkäleet sulautettu), rosoinen reuna, aukkoja taivaalle;
    // jokainen möhkäle valaistaan omana muotonaan (valo vasemmalta ylhäältä)
    vec2 kB, cB, rB; float dM = latvusMassa(q, i, kB, cB, rB);
    if (dM < 0.02){
      float sB = clamp(1.0 - length(kB), 0.0, 1.0);            // syvyys möhkäleen sisällä
      float lk = clamp(dot(normalize(kB + vec2(0.0, 0.25)), vec2(-0.5, 0.86)), 0.0, 1.0) * smoothstep(0.25, 0.85, length(kB));
      float T = 1.0 - 0.72*lk + 0.10*(valueNoise(q*30.0 + i) - 0.5);
      float uc = (q.y - cB.y - 0.35*rB.y*sqrt(sB) + 0.12*(q.x - cB.x)) / px1080(6.5);
      paalle(L, peitto(dM, aa()*0.7), viiva(uc, 6.5, T, kaiv(q.x*3.0, floor(uc) + i*13.0, 6.0), q));
    }
  }
  if (L.x <= 0.0) return vec4(0.0);
  return valmis(L, p, q);
}`;

// ---------------- 5. etuala: ranta, kivet, kaislat (syvyys 0.85) ----------------
const ETUALA = YHT + /* glsl */`
float maaRaja(float x){
  return -0.745 + 0.010*sin(x*3.3 + 1.0) + 0.012*(valueNoise(vec2(x*9.0, 0.5)) - 0.5)
       + 0.30*smoothstep(-0.30, -1.55, x) + 0.07*smoothstep(1.35, 2.3, x);
}
// Kivi: pyöreä siirtolohkare. Viivat kulkevat kiven poikki ja kaartuvat kupolin yli (muotoviivat), valopuolella
// ohuet, varjopuolella umpeen. Ei sisäkkäisiä ääriviivoja.
float kivi(vec2 q, vec2 c, vec2 r, float siemen){
  vec2 k = (q - c) / r;
  k.y *= k.y < 0.0 ? 1.6 : 1.0;
  float m = min(r.x, r.y);
  return (length(k) - 1.0)*m + 0.16*m*(fbm(q*5.0 + siemen*11.0, 3) - 0.5);
}
void kiviPiirra(vec2 q, vec2 c, vec2 r, float siemen, inout vec2 L){
  float d = kivi(q, c, r, siemen);
  if (d > 0.01) return;
  float e = 0.004;
  vec2 gr = vec2(kivi(q + vec2(e, 0.0), c, r, siemen) - d, kivi(q + vec2(0.0, e), c, r, siemen) - d) / e;
  vec2 n2 = gr / max(length(gr), 1e-4);
  float m = min(r.x, r.y);
  float hN = sqrt(clamp(-d / (0.9*m), 0.0, 1.0));           // kupolin korkeus: 0 reunalla, 1 keskellä
  vec3 N = normalize(vec3(n2*(1.0 - hN), 0.3 + hN));
  float diff = max(dot(N, normalize(vec3(-0.55, 0.65, 0.55))), 0.0);
  float T = 1.0 - 0.62*diff + 0.14*(valueNoise(q*16.0 + siemen) - 0.5);
  float u = (q.y - c.y - 0.28*r.y*hN + 0.10*(q.x - c.x)) / px1080(7.0);
  paalle(L, peitto(d + 0.004*(valueNoise(q*60.0) - 0.5), aa()*0.7),
         viiva(u, 7.0, T, kaiv(q.x*2.0, floor(u) + siemen*17.0, 7.0), q));
}
vec4 kerros(vec2 p, vec2 uv){
  vec2 q = parallaksi(p, 0.85);
  if (q.y > 0.0) return vec4(0.0);
  vec2 L = vec2(0.0);
  // ranta: vesirajassa valoreuna, syvemmällä tummempi; viivat seuraavat maan pintaa
  float g = maaRaja(q.x);
  float dm = q.y - g;
  // maa: vaalea hiekka/sora. Vesirajassa tumma märkä reuna, sitten paperia ja harvoja katkoviivoja pinnan suuntaan.
  float sy0 = -dm;
  float mw = px1080(6.0 + 16.0*valueNoise(vec2(q.x*7.0, 3.3)));          // märkä vyö, vaihteleva leveys
  float mara = 1.0 - smoothstep(mw, mw + px1080(10.0), sy0);
  float Tm = max(0.68*mara, 0.08 + 0.42*smoothstep(0.05, 0.30, sy0) + 0.3*(valueNoise(q*vec2(5.0, 14.0)) - 0.5));
  float um = (q.y - 0.75*g) / px1080(9.0);
  float nm = floor(um);
  float katko = smoothstep(0.38, 0.50, valueNoise(vec2(q.x*9.0 + nm*3.7, nm*0.61)));
  paalle(L, peitto(dm, aa()*0.7), viiva(um, 9.0, Tm, max(katko, mara)*kaiv(q.x, nm, 9.0), q));
  // kivet
  kiviPiirra(q, vec2(-1.22, -0.56), vec2(0.44, 0.20), 1.0, L);
  kiviPiirra(q, vec2(-0.58, -0.80), vec2(0.20, 0.10), 2.0, L);
  kiviPiirra(q, vec2(0.20, -0.79), vec2(0.32, 0.045), 3.0, L);   // matala laakakivi: hahmon tuleva paikka
  kiviPiirra(q, vec2(1.30, -0.80), vec2(0.33, 0.15), 4.0, L);
  kiviPiirra(q, vec2(2.08, -0.70), vec2(0.26, 0.13), 5.0, L);
  // kaislat: umpiviivaa, kapenevat kärkeen, taipuvat tuulessa viiveellä
  float wm = VMIN / uPx;
  for (int j = 0; j < 40; j++){
    float fj = float(j);
    float h1 = hash11(fj*1.9 + 0.7), h2 = hash11(fj*2.9 + 1.3), h3 = hash11(fj*4.1 + 2.1);
    vec2 b; float len;
    if (j < 18)      { b = vec2(0.58 + 0.42*h1, -0.775 - 0.03*h2); len = 0.22 + 0.30*h3; }
    else if (j < 30) { b = vec2(-0.74 + 0.20*h1, -0.715 - 0.03*h2); len = 0.18 + 0.25*h3; }
    else             { b = vec2(1.62 + 0.30*h1, -0.86 - 0.03*h2); len = 0.25 + 0.30*h3; }
    float sy = (q.y - b.y) / len;
    if (sy < 0.0 || sy > 1.0) continue;
    float viive = 0.2 + 0.25*clamp((b.x + 1.8)/3.6, 0.0, 1.0) + 0.1*h2;
    float lehti = mod(fj, 4.0) < 0.5 ? 1.0 : 0.0;                  // joka neljäs: pitkä taipuva lehti
    float bend = tuuli(viive)*(0.05 + 0.04*h1)*(1.0 + lehti);
    float lean = (h2 - 0.5)*0.07;
    float kaari = (h3 - 0.5)*0.06 + lehti*(h1 < 0.5 ? -0.10 : 0.10);
    float x = b.x + lean*sy + (kaari + bend)*sy*sy;
    float slope = (lean + 2.0*(kaari + bend)*sy) / len;
    float dpx = abs(q.x - x) / sqrt(1.0 + slope*slope) / aa();
    float kasvu = smoothstep(sy, sy + 0.12, uK*1.25 - 0.15*h1);   // kaiverrus: kasvaa tyvestä
    float w = mix(5.0 + 1.5*h3, 0.0, pow(sy, 1.2)) / uPx * kasvu;
    w = w >= wm ? w : wm*smoothstep(0.4*wm, wm, w);
    float c = clamp(0.5*w - dpx + 0.5, 0.0, 1.0)*min(w, 1.0);
    paalle(L, c, 1.0);
  }
  if (L.x <= 0.0) return vec4(0.0);
  return valmis(L, p, q);
}`;

export const kerrokset = [
  { nimi: 'kauko', frag: KAUKO },
  { nimi: 'vesi', frag: VESI },
  { nimi: 'honkat', frag: HONKAT },
  { nimi: 'etuala', frag: ETUALA },
];

// ---------------- data -> uniformit (puhtaita aikafunktioita; johdetut kerran) ----------------
let V = null;
function valmistele(S) {
  if (V && V.S === S) return V;
  const esi = S.teemaEsiintymat('paateema')[0];                     // pääteeman ensiesiintymä
  const tRef = esi.t;
  const teema = S.teemat.find((x) => x.id === 'paateema');
  const savelet = (teema.savelet_arvio || []).filter((s) => s.aika >= esi.alku && s.aika <= esi.loppu);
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
  const tuuliF = (t) => (S.kanava('orkesteri_aanekkyys', t) - TUULI.nolla) * pidata(t);
  const aaltoF = (t) => (AALTO.pohja + S.kanava('orkesteri_aanekkyys', t)) * pidata(t);
  const kameraF = (t) => (KAMERA.pohja + S.kanava('orkesteri_aanekkyys', t)) * pidata(t);
  const tuuli = S.voima(tuuliF, { massa: TUULI.massa, kitka: TUULI.kitka, jousi: TUULI.jousi });
  const vaihe = S.voima(aaltoF, { massa: AALTO.massa, kitka: AALTO.kitka });
  const kamera = S.voima(kameraF, { massa: KAMERA.massa, kitka: KAMERA.kitka });
  const taso = S.pehmea('orkesteri_aanekkyys', AALTO.nousu, AALTO.lasku);
  // kaiverrus: kaksi viimeistä cresc-aaltoa, jotka päättyvät ennen pääteeman ensiesiintymää
  const crescut = S.cuet('cresc_aalto').filter((c) => c.loppu <= tRef).slice(-2);
  const kl = S.pehmea('orkesteri_aanekkyys', KAIV.nousu, KAIV.lasku);
  const edistys = (c, t) => {
    if (t <= c.alku) return 0;
    if (t >= c.loppu) return 1;
    const l0 = kl(c.alku), l1 = kl(c.loppu);
    let m = l0;
    for (let x = c.alku; x <= t; x += 1 / 60) m = Math.max(m, kl(x));
    m = Math.max(m, kl(t));
    return clamp((m - l0) / Math.max(l1 - l0, 1e-3), 0, 1);
  };
  const osuudet = KAIV.osuudet.slice(-crescut.length);
  const kaiverrus = (t) => {
    let k = KAIV.pohja + (crescut.length ? 0 : 1 - KAIV.pohja);
    crescut.forEach((c, i) => { const e = edistys(c, t); k += osuudet[i] * e * e * (3 - 2 * e); });
    return clamp(k, 0, 1);
  };
  // A-aksentit: kumpi honka (hash cuen järjestysnumerosta)
  const aLista = S.cuet('aksentti_A');
  const puu = new Map(aLista.map((c, i) => [c, S.hash1(i * 7 + 3) < 0.5 ? 0 : 1]));
  const puu0 = (c) => puu.get(c) === 0, puu1 = (c) => puu.get(c) === 1;
  const voimaS = (s) => (s.epavarma ? RENGAS.epavarma : 1) * clamp(0.45 + 0.55 * Math.sqrt(s.kesto / 1.2), 0.4, 1);
  const renkaat = (t) => {
    const R = new Float32Array(RENGAS.n), A = new Float32Array(RENGAS.n);
    let k = 0;
    for (let i = savelet.length - 1; i >= 0 && k < RENGAS.n; i--) {
      const s = savelet[i], dt = t - s.aika;
      if (dt < 0) continue;
      const a = voimaS(s) * Math.exp(-dt / RENGAS.hiipuu) * smooth(0, RENGAS.nousu, dt);
      if (a < 0.01) { if (dt > 6 * RENGAS.hiipuu) break; continue; }
      R[k] = RENGAS.matka * (1 - Math.exp(-dt / RENGAS.tau)) + RENGAS.jatko * dt;
      A[k] = a; k++;
    }
    return { R, A };
  };
  V = { S, tRef, tuuli, vaihe, kamera, taso, kaiverrus, renkaat, puu0, puu1, crescut, savelet };
  return V;
}

export function uniformit(t, S) {
  const v = valmistele(S);
  const tu = new Float32Array(TUULI.n);
  for (let k = 0; k < TUULI.n; k++) tu[k] = v.tuuli.paikka(t - k * TUULI.dt);
  const { R, A } = v.renkaat(t);
  return {
    uK: v.kaiverrus(t),
    uTuuli: tu,
    uAalto: clamp((v.taso(t) - AALTO.nolla) / AALTO.vali, 0, 1),
    uVaihe: v.vaihe.paikka(t),
    uRengasR: R, uRengasA: A,
    uIsku0: S.isku('cue:aksentti_A', t, { nousu: ISKU.nousu, lasku: ISKU.lasku, amp: null, suodata: v.puu0 }),
    uIsku1: S.isku('cue:aksentti_A', t, { nousu: ISKU.nousu, lasku: ISKU.lasku, amp: null, suodata: v.puu1 }),
  };
}

export function kamera(t, S) {
  const v = valmistele(S);
  return [KAMERA.skaala * (v.kamera.paikka(t) - v.kamera.paikka(v.tRef)), 0, 1];
}

// Painojälki: ei vinjettiä (paperi ei tummu reunoilta), ei hehkua, hyvin hillitty rae.
export function laatu() {
  return { vinjetti: 0.0, rae: 0.004, hehku: { voimakkuus: 0 } };
}
