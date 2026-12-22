// Datakerros: ohjaus.json/.f32, tapahtumat, ankkurit -> S. Kaikki johdetut kanavat lasketaan KERRAN latauksessa
// koko aikajanalle, joten S:n funktiot ovat puhtaita aikafunktioita (ei tilaa ruutujen välillä).

const NASTA = 120;   // johdettujen kanavien näytetaajuus (Hz); lähdekanavat ovat 30 fps ja interpoloidaan lineaarisesti

const clamp = (x, a, b) => (x < a ? a : x > b ? b : x);
const smooth = (x) => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };

// ---- siemenellinen satunnaisuus (ei Math.random, ei Date) ----
export function hash32(n) {            // kokonaisluku -> uint32 (lowbias32)
  let x = n >>> 0;
  x ^= x >>> 16; x = Math.imul(x, 0x7feb352d);
  x ^= x >>> 15; x = Math.imul(x, 0x846ca68b);
  x ^= x >>> 16;
  return x >>> 0;
}
export const hash1 = (n) => hash32(Math.floor(n)) / 4294967296;                       // [0,1)
export const hash2 = (a, b) => hash32((hash32(Math.floor(a)) + Math.imul(Math.floor(b) | 0, 0x9e3779b1)) >>> 0) / 4294967296;
export function rnd(siemen) {          // mulberry32; palauttaa generaattorin () => [0,1), jolla .alue(a,b), .norm()
  let s = hash32(Math.floor(siemen) + 0x6d2b79f5) >>> 0;
  const f = () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  f.alue = (a, b) => a + (b - a) * f();
  f.norm = () => Math.sqrt(-2 * Math.log(1 - f())) * Math.cos(2 * Math.PI * f());
  return f;
}

async function haeJson(url, valinn) {
  const r = await fetch(url);
  if (!r.ok) { if (valinn) return null; throw new Error(`${url}: ${r.status}`); }
  if (valinn) { try { return await r.json(); } catch { return null; } }
  return r.json();
}

export async function lataa(dataPolku) {
  const data = dataPolku.replace(/\\/g, '/').replace(/^\/+|\/+$/g, '');
  const nimi = data.split('/').pop();
  const meta = await haeJson(`/${data}/ohjaus.json`);
  const buf = await (await fetch(`/${data}/ohjaus.f32`)).arrayBuffer();
  const f32 = new Float32Array(buf);
  const K = meta.kanavia, FPS = meta.fps, N = meta.frames;
  if (f32.length !== K * N) throw new Error(`ohjaus.f32: ${f32.length} != ${K}*${N}`);
  const idx = new Map(meta.kanavat.map((k, i) => [k.nimi, i]));
  const kesto = meta.kesto_s;
  // Soitinkanavat (valinnainen, analysis/soittimet_rytmi.py): jouset_arco, jouset_pizz, puupuhaltimet, kayratorvet, muut_vasket,
  // patarummut, rytmi_*. Luetaan S.kanava(nimi, t):llä kuten ohjauskanavat. Luotettavuus: docs/hylatyt/kuunteluopas_v1.md §6.5.
  const sMeta = await haeJson(`/${data}/soitin.json`, true);
  let sF32 = null, sIdx = new Map();
  if (sMeta) {
    const r = await fetch(`/${data}/soitin.f32`);
    if (r.ok) {
      sF32 = new Float32Array(await r.arrayBuffer());
      if (sF32.length !== sMeta.kanavia * sMeta.frames) throw new Error(`soitin.f32: ${sF32.length} != ${sMeta.kanavia}*${sMeta.frames}`);
      sIdx = new Map(sMeta.kanavat.map((k, i) => [k.nimi ?? k, i]));
    }
  }
  // Melodiakanavat (valinnainen, build/<data>/melodia.*): melodia_f0, basso_f0, teema_*_lasna, fraasi_vaihe, fraasi_alku,
  // savellaji_*, urkupiste ym. Sama muoto ja sama S.kanava(nimi, t). HUOM: f0-kanavissa 0 = ei säveltä; interpolointi
  // sävelen ja nollan välillä ei ole sävelkorkeus: käytä yhdessä *_luotettavuus-kanavan kanssa.
  const mMeta = await haeJson(`/${data}/melodia.json`, true);
  let mF32 = null, mIdx = new Map();
  if (mMeta) {
    const r = await fetch(`/${data}/melodia.f32`);
    if (r.ok) {
      mF32 = new Float32Array(await r.arrayBuffer());
      if (mF32.length !== mMeta.kanavia * mMeta.frames) throw new Error(`melodia.f32: ${mF32.length} != ${mMeta.kanavia}*${mMeta.frames}`);
      mIdx = new Map(mMeta.kanavat.map((k, i) => [k.nimi ?? k, i]));
    }
  }

  // Tapahtumatiedosto: docs/tyokalut.md §3: annotations/; tehtävänannossa build/<data>/. Kokeillaan molemmat, ensin todellinen.
  const ehdokkaat = [`/annotations/tapahtumat_${nimi}.json`, `/${data}/tapahtumat_${nimi}.json`];
  let ev = null, evLahde = null;
  for (const u of ehdokkaat) { ev = await haeJson(u, true); if (ev) { evLahde = u; break; } }
  if (!ev) throw new Error(`tapahtumatiedostoa ei löytynyt: ${ehdokkaat.join(' | ')}`);

  // Ankkurit (valinnainen). Tuettu: lista tai {ankkurit|tapahtumat:[{id, t|aika|aika_s|alku|alku_s}], jaksot:[{id, nimi, alku_s|alku, loppu_s|loppu}]}.
  // Jakson id on myös ankkuri (alku) ja <id>.loppu (loppu).
  const ank = await haeJson(`/annotations/ankkurit_${nimi}.json`, true);
  const ankkurit = {};
  let jaksoLista = null;
  const aikaDe_ = (a, kentat) => { for (const k of kentat) if (typeof a[k] === 'number') return a[k]; return undefined; };
  if (ank) {
    const lista = Array.isArray(ank) ? ank : [...(ank.ankkurit || []), ...(ank.tapahtumat || [])];
    for (const a of lista) {
      const t = aikaDe_(a, ['t', 'aika', 'aika_s', 'alku', 'alku_s']);
      if (a.id != null && t !== undefined) ankkurit[a.id] = { ...a, t };
    }
    if (!Array.isArray(ank) && ank.jaksot) {
      jaksoLista = ank.jaksot.map((j) => ({ ...j, alku: aikaDe_(j, ['alku_s', 'alku']), loppu: aikaDe_(j, ['loppu_s', 'loppu']) }));
      for (const j of jaksoLista) {
        if (j.id != null && !ankkurit[j.id]) ankkurit[j.id] = { id: j.id, t: j.alku, jakso: true };
        if (j.id != null) ankkurit[j.id + '.loppu'] = { id: j.id + '.loppu', t: j.loppu, jakso: true };
      }
    }
  }
  // Cuet ja teemat (valinnaisia; puuttuva tiedosto = tyhjä). cuet: [{id, laji, t | alku/loppu, voima01, jakso}] -> normalisoidut kopiot
  // {...cue, t (= alku jos ei t), aika, voima (= voima01)}, aikajärjestyksessä; sama taulukko palautuu joka kutsulla (identiteetti).
  const cuetJson = await haeJson(`/annotations/cuet_${nimi}.json`, true);
  const teematJson = await haeJson(`/annotations/teemat_${nimi}.json`, true);
  const cueKaikki = ((cuetJson && cuetJson.cuet) || []).map((c) => {
    const aika = typeof c.t === 'number' ? c.t : c.alku;
    return { ...c, t: aika, aika, voima: c.voima01 ?? c.voima ?? 1 };
  }).filter((c) => typeof c.aika === 'number').sort((a, b) => a.aika - b.aika);
  const cueLajeittain = new Map(), cueIdt = new Map();
  for (const c of cueKaikki) { if (!cueLajeittain.has(c.laji)) cueLajeittain.set(c.laji, []); cueLajeittain.get(c.laji).push(c); cueIdt.set(c.id, c); }
  const cuet = (laji) => (laji === undefined ? cueKaikki : cueLajeittain.get(laji) || []);
  const cue = (id) => cueIdt.get(id) || null;
  const teemat = (teematJson && teematJson.teemat) || [];
  const teemaEsiintymat = (id) => {                 // [{...esiintymä, t: alku}] aikajärjestyksessä
    const x = teemat.find((tt) => tt.id === id);
    return x ? x.esiintymat.map((e) => ({ ...e, t: e.alku })).sort((a, b) => a.t - b.t) : [];
  };
  const aikaAnkkurista = (v) => {            // sekunti | ankkurin id | 'kesto' | 'alku'
    if (typeof v === 'number') return v;
    if (v === 'kesto') return kesto;
    if (v === 'alku') return 0;
    if (ankkurit[v]) return ankkurit[v].t;
    throw new Error(`tuntematon ankkuri: ${JSON.stringify(v)}`);
  };

  // ---- kanavat ----
  function kanava(nimiK, t) {
    const c = idx.get(nimiK);
    if (c === undefined) {
      const sc = sIdx.get(nimiK);
      if (sc === undefined) {
        const mc = mIdx.get(nimiK);
        if (mc === undefined) throw new Error(`tuntematon kanava: ${nimiK}`);
        const MK = mMeta.kanavia, MN = mMeta.frames;
        const mx = clamp(t * mMeta.fps, 0, MN - 1);
        const mi = Math.min(Math.floor(mx), MN - 2), mfr = mx - mi;
        return mF32[mi * MK + mc] * (1 - mfr) + mF32[(mi + 1) * MK + mc] * mfr;
      }
      const SK = sMeta.kanavia, SN = sMeta.frames;
      const sx = clamp(t * sMeta.fps, 0, SN - 1);
      const si = Math.min(Math.floor(sx), SN - 2), sfr = sx - si;
      return sF32[si * SK + sc] * (1 - sfr) + sF32[(si + 1) * SK + sc] * sfr;
    }
    const x = clamp(t * FPS, 0, N - 1);
    const i = Math.min(Math.floor(x), N - 2), fr = x - i;
    return f32[i * K + c] * (1 - fr) + f32[(i + 1) * K + c] * fr;
  }

  // ---- johdettujen kanavien näytejono (NASTA Hz, 0..kesto) ----
  const NN = Math.ceil(kesto * NASTA) + 2;
  const nayte = (arr, t) => {
    const x = clamp(t * NASTA, 0, NN - 1.001);
    const i = Math.floor(x), fr = x - i;
    return arr[i] * (1 - fr) + arr[i + 1] * fr;
  };
  const lahdeJono = (lahde) => {
    const a = new Float32Array(NN);
    for (let i = 0; i < NN; i++) a[i] = typeof lahde === 'function' ? lahde(i / NASTA) : kanava(lahde, i / NASTA);
    return a;
  };

  const vali = new Map();
  const valim = (avain, tee) => { if (!vali.has(avain)) vali.set(avain, tee()); return vali.get(avain); };

  // Epäsymmetrinen alipäästö: nopea nousu, hidas lasku. Palauttaa t => arvo (4. argumentti t antaa arvon suoraan).
  function pehmea(nimiK, nousu = 0.05, lasku = 1.0, tSuora) {
    const g = valim(`pehmea|${nimiK}|${nousu}|${lasku}`, () => {
      const x = lahdeJono(nimiK), y = new Float32Array(NN), dt = 1 / NASTA;
      const au = 1 - Math.exp(-dt / Math.max(nousu, 1e-4)), ad = 1 - Math.exp(-dt / Math.max(lasku, 1e-4));
      let v = x[0];
      for (let i = 0; i < NN; i++) { v += (x[i] - v) * (x[i] > v ? au : ad); y[i] = v; }
      return (t) => nayte(y, t);
    });
    return tSuora === undefined ? g : g(tSuora);
  }

  // F = ma. Kanava (tai funktio t => F) on VOIMA. Integroidaan vauhti (kitka: m v' = F - kitka v - jousi x) ja paikka.
  // Valinnat: massa=1, kitka=1, kerroin=1 (voiman skaala), nolla=0 (vähennetään voimasta), jousi=0 (palauttava voima).
  function voima(lahde, o = {}) {
    const { massa = 1, kitka = 1, kerroin = 1, nolla = 0, jousi = 0 } = o;
    const avain = `voima|${typeof lahde === 'function' ? 'fn' + (lahde._id ??= Math.floor(vali.size + 1000)) : lahde}|${massa}|${kitka}|${kerroin}|${nolla}|${jousi}`;
    return valim(avain, () => {
      const F = lahdeJono(lahde), V = new Float32Array(NN), X = new Float32Array(NN), dt = 1 / NASTA;
      const e = Math.exp(-kitka * dt / massa);
      let v = 0, x = 0;
      for (let i = 0; i < NN; i++) {
        const f = (F[i] - nolla) * kerroin - jousi * x;
        // tarkka ratkaisu vakiovoimalle kitkan kanssa; ilman kitkaa Newton
        const vu = kitka > 0 ? v * e + (f / kitka) * (1 - e) : v + (f / massa) * dt;
        x += 0.5 * (v + vu) * dt; v = vu;
        V[i] = v; X[i] = x;
      }
      return { vauhti: (t) => nayte(V, t), paikka: (t) => nayte(X, t) };
    });
  }

  // ---- tapahtumalistat ----
  const aikaKentat = ['t', 'alku'];
  const aikaDe = (el, kentta) => {
    if (typeof el === 'number') return el;
    if (kentta) return el[kentta];
    return el.t ?? el.alku;
  };
  const lista = (l) => (typeof l === 'string' ? (l.startsWith('cue:') ? cuet(l.slice(4)) : ev[l]) : l);   // 'cue:aksentti_A' = cuet-laji
  const jarj = new WeakMap();   // lista -> {kentta -> lajiteltu kopio + ajat}
  function lajiteltu(l, kentta) {
    let m = jarj.get(l); if (!m) jarj.set(l, (m = new Map()));
    const k = kentta || '';
    if (!m.has(k)) {
      const arr = l.slice().sort((a, b) => aikaDe(a, kentta) - aikaDe(b, kentta));
      m.set(k, { arr, ajat: Float64Array.from(arr, (e) => aikaDe(e, kentta)) });
    }
    return m.get(k);
  }
  // indeksi: viimeisen alkion, jonka aika <= t (tai -1)
  function ylaraja(ajat, t) { let a = 0, b = ajat.length; while (a < b) { const m = (a + b) >> 1; if (ajat[m] <= t) a = m + 1; else b = m; } return a - 1; }
  const viimeisin = (l, t, kentta) => { const L = lajiteltu(lista(l), kentta); const i = ylaraja(L.ajat, t); return i < 0 ? null : L.arr[i]; };
  const seuraava = (l, t, kentta) => { const L = lajiteltu(lista(l), kentta); const i = ylaraja(L.ajat, t) + 1; return i >= L.arr.length ? null : L.arr[i]; };

  // Sileä verhokäyrä tapahtumalistasta: nousu alkaa tapahtuman hetkellä (nousu >= 2 ruutua, smoothstep),
  // sitten eksponentiaalinen lasku. Tapahtumat yhdistetään max:lla. Alkion amplitudi: voima01 (jos on), muuten 1.
  // Valinnat: nousu=0.08, lasku=0.5, kentta (aikakenttä), amp (amplitudikenttä|null), suodata (alkio => bool), ennakko=0 (s, siirto ajassa taaksepäin).
  const MIN_NOUSU = 2 / FPS;
  function isku(l, t, o = {}) {
    const { nousu: n0 = 0.08, lasku = 0.5, kentta, amp, suodata, ennakko = 0 } = o;
    const nousu = Math.max(n0, MIN_NOUSU);
    const L = lajiteltu(lista(l), kentta);
    const tt = t + ennakko;
    let i = ylaraja(L.ajat, tt), v = 0;
    const alaraja = tt - nousu - lasku * 7;
    for (; i >= 0 && L.ajat[i] >= alaraja; i--) {
      const el = L.arr[i];
      if (suodata && !suodata(el)) continue;
      const a = typeof el === 'number' ? 1 : (amp === null ? 1 : (el[amp || 'voima01'] ?? 1));
      const dt = tt - L.ajat[i];
      const k = dt < nousu ? smooth(dt / nousu) : Math.exp(-(dt - nousu) / lasku);
      if (a * k > v) v = a * k;
    }
    return v;
  }

  // Ennakointi: 0..1-käyrä, joka alkaa `ennen` s ennen tapahtumaa, saavuttaa huipun 1 TÄSMÄLLEEN tapahtuman hetkellä
  // ja laskee nollaan `jalkeen` sekunnissa. Aika on liukuluku (ei ruutuihin pyöristystä), joten alinäytteen tarkka t toimii.
  // muoto: 'pehmea' (smoothstep ylös ja alas, C1 huipulla), 'kosini' (puoliaalto, C1), 'gauss' (alas: gaussinen häntä, C1).
  // Valinnat: ennen=0.3, jalkeen=0.5, muoto, kentta (aikakenttä), amp (amplitudikenttä|null; oletus null = 1), suodata.
  // Useat tapahtumat yhdistetään max:lla.
  const nousuMuoto = { pehmea: smooth, kosini: (x) => 0.5 - 0.5 * Math.cos(Math.PI * clamp(x, 0, 1)), gauss: smooth };
  const laskuMuoto = {
    pehmea: (y) => 1 - smooth(y),
    kosini: (y) => 0.5 + 0.5 * Math.cos(Math.PI * clamp(y, 0, 1)),
    gauss: (y) => (y >= 1 ? 0 : (Math.exp(-4.6 * y * y) - 0.01) / 0.99),
  };
  function ennakoi(l, t, o = {}) {
    const { ennen = 0.3, jalkeen = 0.5, muoto = 'pehmea', kentta, amp = null, suodata } = o;
    const nf = nousuMuoto[muoto] || smooth, lf = laskuMuoto[muoto] || laskuMuoto.pehmea;
    const L = lajiteltu(lista(l), kentta);
    let v = 0;
    for (let i = ylaraja(L.ajat, t - jalkeen) + 1; i < L.arr.length && L.ajat[i] <= t + ennen; i++) {
      const el = L.arr[i];
      if (suodata && !suodata(el)) continue;
      const a = typeof el === 'number' || amp === null ? 1 : (el[amp] ?? 1);
      const dt = t - L.ajat[i];
      const k = dt < 0 ? (ennen > 0 ? nf(1 + dt / ennen) : 0) : (jalkeen > 0 ? lf(dt / jalkeen) : (dt === 0 ? 1 : 0));
      if (a * k > v) v = a * k;
    }
    return v;
  }
  // Seuraava cue lajista (aika > t): {...cue, aika, voima} tai null. Ilman lajia kaikista cueista.
  const seuraavaCue = (laji, t) => seuraava(cuet(laji), t, 'aika');
  const viimeisinCue = (laji, t) => viimeisin(cuet(laji), t, 'aika');

  // Canvas-kerrokset: S.kerros('hahmo', (ctx, t, w, h, sc) => {...}, {tila: 'ali'|'ruutu', skaala: 1}).
  // ctx on valmiiksi skaalattu: koordinaatit 1080p-yksiköinä (h = 1080, w = 1080*aspect), sc = fyysisiä px / yksikkö.
  // Shaderissa: uniform sampler2D uHahmo; (u + nimen 1. kirjain isolla). Piirtofunktion on oltava puhdas t:n funktio.
  const kerrokset = new Map();
  const kerros = (nimiK, piirra, o = {}) => { kerrokset.set(nimiK, { nimi: nimiK, piirra, tila: o.tila || 'ali', skaala: o.skaala ?? 1 }); };

  // ---- jaksot ----
  let jaksot;
  if (jaksoLista && jaksoLista.length) {
    jaksot = jaksoLista.map((j, i) => ({ id: j.id ?? `j${i}`, nimi: j.nimi ?? j.id ?? `Jakso ${i + 1}`, alku: j.alku, loppu: j.loppu }));
  } else {
    // Väliaikainen varajako (ei ankkureita vielä): rajat hiljaisuuksista, vähintään 20 s välein.
    const rajat = [0];
    for (const h of ev.hiljaisuudet || []) {
      const m = (h.alku + h.loppu) / 2;
      if (h.alku > 1 && m - rajat[rajat.length - 1] >= 20 && kesto - m >= 20) rajat.push(m);
    }
    rajat.push(kesto);
    jaksot = rajat.slice(0, -1).map((a, i) => ({ id: `j${i}`, nimi: `Jakso ${i + 1} (varajako)`, alku: a, loppu: rajat[i + 1] }));
  }
  jaksot.sort((a, b) => a.alku - b.alku);
  function jakso(t) {
    let j = jaksot[0];
    for (const x of jaksot) if (x.alku <= t) j = x; else break;
    return { id: j.id, nimi: j.nimi, alku: j.alku, loppu: j.loppu, edistyminen: clamp((t - j.alku) / Math.max(j.loppu - j.alku, 1e-6), 0, 1) };
  }

  const S = {
    meta: { ...meta, paketti: nimi, tapahtumatLahde: evLahde, ankkureita: Object.keys(ankkurit).length, cueita: cueKaikki.length, johdettuNasta: NASTA },
    ev, ankkurit, jaksot, kanava, kanavat: [...meta.kanavat.map((k) => k.nimi), ...sIdx.keys(), ...mIdx.keys()],
    viimeisin, seuraava, aikaAnkkurista, jakso,
    pehmea, voima, isku, ennakoi, rnd, hash1, hash2, hash32,
    cuet, cue, seuraavaCue, viimeisinCue, teemat, teemaEsiintymat, kerros, kerrokset,
    kesto,
  };
  return S;
}
