// Testikohtaus: todistaa putken. Ruma saa olla. Ei tyylin lähtökohta.
export const id = 'testi';

export const frag = /* glsl */`
uniform float uTaso;          // pehmennetty äänekkyys
uniform float uChroma[12];    // sävelluokat C..H
uniform vec2  uPiste;         // F=ma-pisteen paikka (x: kertymä mod 1, y: vauhti)
uniform float uIsku;          // isku-verhokäyrä
uniform float uSavy;          // param.sävy

vec3 kohtaus(vec2 p, vec2 uv){
  vec3 c = oklch(0.12 + 0.55*uTaso, 0.05 + 0.08*uTaso, 4.0 + 6.2831*uSavy + 2.0*uJaksoEdistyminen);
  c += 0.02 * fbm(vec3(p*3.0, uAika*0.1), 4);
  // 12 palkkia
  float bx = (uv.x - 0.1) / 0.8 * 12.0;
  if (bx > 0.0 && bx < 12.0) {
    int k = int(floor(bx));
    float h = uChroma[k] * 0.35;
    float fx = abs(fract(bx) - 0.5);
    if (fx < 0.4 && uv.y < 0.08 + h && uv.y > 0.08) c = oklch(0.8, 0.12, float(k)/12.0*6.2831);
  }
  // F=ma-piste
  vec2 q = vec2(fract(uPiste.x) * 2.0 - 1.0, 0.0) * vec2(uRes.x/uRes.y, 1.0) * 0.9;
  float d = sdCircle(p - vec2(q.x, 0.2 + 0.5*uPiste.y), 0.03 + 0.05*uIsku);
  c = mix(c, vec3(1.0, 0.9, 0.7), peitto(d, 2.0/uRes.y));
  return c;
}
`;

export function uniformit(t, S, param = {}) {
  const chroma = new Float32Array(12);
  for (let i = 0; i < 12; i++) chroma[i] = S.kanava('chroma_' + i, t);
  const f = S.voima('isku', { massa: 1, kitka: 2, kerroin: 1.5 });
  return {
    uTaso: S.pehmea('orkesteri_aanekkyys', 0.05, 1.5)(t),
    uChroma: chroma,
    uPiste: [f.paikka(t), Math.min(f.vauhti(t), 1.0)],
    uIsku: S.isku(S.ev.aksentit, t, { nousu: 0.07, lasku: 0.35, suodata: (e) => e.selva }),
    uSavy: param.sävy ?? 0,
  };
}

// Dynaaminen teksti: jakson nimi (tekstikerros piirtää; alpha 0..1)
export function teksti(t, S) {
  const j = S.jakso(t);
  return [{ teksti: `${j.nimi}  ·  ${(j.edistyminen * 100).toFixed(0)} %`, tyyppi: 'otsikko', alpha: 1 }];
}
