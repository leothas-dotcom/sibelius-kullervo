// TEKNINEN laatutestikohtaus (ei tyyliä, ei kuvakäsikirjoituksen osa): näyttää rungon kuvanlaadun ominaisuudet.
// Käyttö: ...visual/index.html?kohtaus=laatutesti&ali=8   (aikajanaa ei tarvita)
// Ankkuritaulukko (poikkeus säännöstä 8: tekninen testi; ainoat tapahtumaan sidotut asiat ovat ennakointirivit):
//   näkyvä asia                         | cue/kanava                  | aikavakio
//   ennakointirivi 1: piste -> viiva    | S.ev.iskut (lista)          | ennen 0.40 s, jälkeen 0.40 s (pehmea)
//   ennakointirivi 2: piste -> viiva    | cuet 'aksentti_A'           | ennen 0.50 s, jälkeen 0.50 s (kosini)
//   viivan hehku osumassa               | S.isku (sama lista)         | nousu 0.07 s, lasku 0.35 s
//   (liikkuvat reunat, kanvaskuvio, kamera: pelkkä kellosta pyörivä testiliike, vain tähän testiin)
// Kerrokset (taakse -> eteen): tausta (banding-kaistat + HDR-kaista, d=4) | keski (nopeat terävät reunat ja ohuet viivat, d=2) |
//   kuvio (canvas2D: vektoriteksti + ympyrä, d=1.6) | etuala (d=0.8) | ennakointi (ei parallaksia).
export const id = 'laatutesti';

export const ENNAKOINTI = {
  rivi1: { lista: 'iskut', ennen: 0.4, jalkeen: 0.4, muoto: 'pehmea' },
  rivi2: { lista: 'cue:aksentti_A', ennen: 0.5, jalkeen: 0.5, muoto: 'kosini' },
};

export const frag = /* glsl */`
vec3 kohtaus(vec2 p, vec2 uv){
  float a = uRes.x / uRes.y;
  vec2 q = parallaksi(p, 4.0);
  vec3 c = mix(srgbToLinear(vec3(0.10, 0.11, 0.16)), srgbToLinear(vec3(0.20, 0.19, 0.22)), clamp(q.y * 0.5 + 0.5, 0.0, 1.0));
  float x = clamp((p.x / a + 1.0) * 0.5, 0.0, 1.0);
  float aaw = aa();
  // banding: tumma ja vaalea sRGB-liuku (1/255-askeleet näkyvät, jos putki on huono) + HDR-kaista (lineaarinen 0..4)
  c = mix(c, srgbToLinear(vec3(mix(0.02, 0.12, x))), peitto(abs(p.y - 0.72) - 0.07, aaw));
  c = mix(c, srgbToLinear(vec3(mix(0.80, 0.98, x))), peitto(abs(p.y - 0.53) - 0.07, aaw));
  c = mix(c, vec3(4.0 * x), peitto(abs(p.y - 0.34) - 0.07, aaw));
  // punainen ja pastelli sävykäyrän testiin (vasen alareuna)
  c = mix(c, srgbToLinear(vec3(0.75, 0.10, 0.08)), peitto(sdBox(p - vec2(-1.55, -0.3), vec2(0.1, 0.1)), aaw));
  c = mix(c, srgbToLinear(vec3(0.93, 0.86, 0.78)), peitto(sdBox(p - vec2(-1.30, -0.3), vec2(0.1, 0.1)), aaw));
  c = mix(c, srgbToLinear(vec3(0.80, 0.88, 0.93)), peitto(sdBox(p - vec2(-1.05, -0.3), vec2(0.1, 0.1)), aaw));
  gCoC = 8.0;
  return c;
}`;

const KESKI = /* glsl */`
vec4 kerros(vec2 p, vec2 uv){
  float a = uRes.x / uRes.y;
  vec2 q = parallaksi(p, 2.0);
  float aaw = aa();
  vec4 r = vec4(0.0);
  // nopea laatikko (3 p/s ~ 1600 px/s @1080p): terävät reunat, liike-epäterävyys
  float bx = mod(uAika * 3.0, 2.0 * a + 0.6) - a - 0.3;
  float m = peitto(sdBox(q - vec2(bx, 0.05), vec2(0.12, 0.16)), aaw);
  r = yli(vec4(srgbToLinear(vec3(0.85, 0.80, 0.55)) * m, m), r);
  // pyörivä pinnapyörä: ohuet viivat 1, 2 ja 3 px (1080p-yksiköissä), 1.5 kierrosta/s
  vec2 w = q - vec2(1.15, 0.0);
  for (int i = 0; i < 12; i++) {
    float ang = uAika * 9.42 + float(i) * TAU / 12.0;
    float hw = px1080(0.5 * float(1 + i % 3));
    float mm = peitto(sdSegment(w, vec2(0.0), 0.42 * vec2(cos(ang), sin(ang))) - hw, aaw);
    r = yli(vec4(vec3(0.95) * mm, mm), r);
  }
  float mr = peitto(abs(length(w) - 0.42) - px1080(0.5), aaw);
  r = yli(vec4(vec3(0.95) * mr, mr), r);
  // paikallaan olevat ohuet viivat, hieman vinot (alias-testi): 1, 2, 3 px
  for (int i = 0; i < 3; i++) {
    float y = -0.62 + 0.06 * float(i);
    float ml = peitto(sdSegment(p, vec2(-1.7, y), vec2(-0.7, y + 0.05)) - px1080(0.5 * float(i + 1)), aaw);
    r = yli(vec4(vec3(0.95, 0.95, 0.85) * ml, ml), r);
  }
  gCoC = 0.0;
  return r;
}`;

const KUVIO = /* glsl */`
uniform sampler2D uKuvio;
vec4 kerros(vec2 p, vec2 uv){
  gCoC = 0.0;
  return kerrosTeksel(uKuvio, pUv(parallaksi(p, 1.6)));
}`;

const ETUALA = /* glsl */`
vec4 kerros(vec2 p, vec2 uv){
  float a = uRes.x / uRes.y;
  vec2 q = parallaksi(p, 0.8);
  float aaw = aa();
  vec4 r = vec4(0.0);
  vec3 tumma = srgbToLinear(vec3(0.05, 0.12, 0.13));
  float m1 = 0.6 * peitto(sdBox(q - vec2(1.45, 0.0), vec2(0.12, 1.2)), 0.02);   // pehmeä läpikuultava palkki
  r = yli(vec4(tumma * m1, m1), r);
  float m2 = peitto(sdBox(q - vec2(-0.45, 0.0), vec2(px1080(1.5), 1.2)), aaw);  // ohut terävä tolppa kanvaskuvion edessä
  r = yli(vec4(tumma * m2, m2), r);
  gCoC = -10.0;
  return r;
}`;

const ENNAKOINTI_KERROS = /* glsl */`
uniform float uEn1, uEn2, uIsku1, uIsku2;
vec4 kerros(vec2 p, vec2 uv){
  float aaw = aa();
  vec4 r = vec4(0.0);
  for (int k = 0; k < 2; k++) {
    float y = k == 0 ? -0.74 : -0.88;
    float e = k == 0 ? uEn1 : uEn2, hit = k == 0 ? uIsku1 : uIsku2;
    // maali: pystyviiva x = 0.9, kirkastuu iskussa (S.isku); piste lähestyy ja osuu viivaan täsmälleen tapahtuman hetkellä
    float ml = peitto(sdBox(p - vec2(0.9, y), vec2(px1080(1.5), 0.04)), aaw);
    r = yli(vec4(vec3(0.5 + 1.5 * hit) * ml, ml), r);
    float md = peitto(length(p - vec2(0.9 - 1.8 * (1.0 - e), y)) - 0.03, aaw);
    r = yli(vec4(vec3(1.0, 0.30, 0.0) * md, md), r);
  }
  gCoC = 0.0;
  return r;
}`;

export const kerrokset = [
  { nimi: 'keski', frag: KESKI },
  { nimi: 'kuvio', frag: KUVIO },
  { nimi: 'etuala', frag: ETUALA },
  { nimi: 'ennakointi', frag: ENNAKOINTI_KERROS },
];

// Canvas2D-kerros: vektoriteksti + ympyrä + 1 px:n kehys. Koordinaatit 1080p-yksiköinä (ctx on valmiiksi skaalattu).
export function alusta(S) {
  S.kerros('kuvio', (ctx, t, w, h) => {
    ctx.fillStyle = 'rgba(255,255,255,1)';
    ctx.textAlign = 'center';
    ctx.font = 'bold 76px Georgia, serif';
    ctx.fillText('Laatutesti ÄÖ aA 1080p', w / 2, 480);
    ctx.font = '30px Georgia, serif';
    ctx.fillText('vektoriteksti kahden syvyystason välissä', w / 2, 530);
    const cx = w / 2 + 420 * Math.sin(t * 1.3);
    ctx.beginPath(); ctx.arc(cx, 660, 90, 0, Math.PI * 2);
    ctx.fillStyle = 'rgba(255,170,60,0.55)'; ctx.fill();
    ctx.lineWidth = 3; ctx.strokeStyle = 'rgba(255,255,255,0.95)'; ctx.stroke();
    ctx.lineWidth = 1; ctx.strokeStyle = 'rgba(255,255,255,0.9)';
    ctx.strokeRect(w / 2 - 300, 780, 600, 50);
  }, { tila: 'ali' });
}

export function kamera(t) {
  return [0.22 * Math.sin(t * 0.9), 0.05 * Math.sin(t * 0.7), 1.0 + 0.03 * Math.sin(t * 0.5)];
}

export function uniformit(t, S) {
  const e1 = ENNAKOINTI.rivi1, e2 = ENNAKOINTI.rivi2;
  const lista2 = S.cuet('aksentti_A').length ? e2.lista : 'aksentit';
  return {
    uEn1: S.ennakoi(e1.lista, t, e1),
    uEn2: S.ennakoi(lista2, t, e2),
    uIsku1: S.isku(e1.lista, t, { nousu: 0.07, lasku: 0.35, amp: null }),
    uIsku2: S.isku(lista2, t, { nousu: 0.07, lasku: 0.35, amp: null }),
  };
}
