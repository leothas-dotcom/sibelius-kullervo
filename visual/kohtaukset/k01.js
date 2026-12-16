// k01 JOHDANTO (V2.2): lähikuva kahdesta kädestä, jotka pitävät "Terveisiä kotoa" -korttia (visual/kohtaukset/kortti_esine.js);
// kortin takaa aukeaa heinäkuun järvimaisema (iso järvenselkä, saaria, matala aurinko, tyhjä laituri). Ei hahmoa: maa ennen häntä.
// Kädet ja kortti ovat ruututason päällyskerros (K.maailma, D = KORTTI_D, näkyvyys ohitettu K.nakyy-kiertolla: kamera ajaa maisemaa,
// ei korttia). Maiseman cue-liikkeet säilyvät: ne näkyvät hämärän harson takaa ja kirkastuvat kun kortti laskee.
// Sama sommitelma ja kamerareitti talvena: k14.js (tämä tiedosto vie teeJarviKortti-rakentajan).
// Käyttö: visual/index.html?kohtaus=k01
// VALO: aurinko matalalla horisontissa (760, 500), valo tulee vasemmalta ylhäältä (valo.kohti); kädet ja kortti saavat valonsa harson (u) mukaan.
//
// ANKKURITAULUKKO (CLAUDE.md 1)
//   näkyvä asia / liike                          | cue / kanava                                   | aikavakio
//   kortti reunuksineen                           | alku .. aksentti_A_001                         | –
//   reunus pois, kamera reunuksen yli sisään      | aksentti_A_001 -> (accelerando_001 kesken)     | häivytys 3.0 s
//   kamera matalalla veden yllä eteenpäin         | aksentti_A_001 .. paateema_0.alku              | eteneminen = integroitu orkesteri_aanekkyys
//                                                 |                                                |   (S.voima massa 3 kitka 1.5, pohja 0.3), smoothstep
//   tyyni järvi: kiiltopylväs ehjänä, heijastukset| hiljaisuus_001 (ennen ensimmäistä maininkia)   | –
//   maininki 1 horisontista katsojaa kohti        | aksentti_A_001 -> cresc_aalto_001.loppu        | matka = kesto (geometrinen syvyys 30 -> 0.3)
//   aurinkosilta särkyy viivoiksi maininkin takana| sama (syvyys, jonka maininki on ohittanut)     | särkyminen 0.6 s
//   maininki 2 (pienempi)                         | aksentti_B_001 (voima01)                       | sama matka-aika
//   maininki 3 (pienempi)                         | cresc_aalto_002.alku (voima01)                 | sama matka-aika
//   veden viivojen kulku / pituus                 | orkesteri_aanekkyys voimana / tasona            | S.voima massa 1.5 kitka 1 / S.pehmea 0.6, 2.5
//   kaislat taipuvat                              | orkesteri_aanekkyys (-0.5) voimana + maininkien saapuminen | jousi 1; ennakoi 0.3 / 1.2 s
//   männyt saarilla huojuvat                      | sama tuulivoima                                 | viive 1.0 s
// --- V2.2 johdanto + V2.4 viisi kerrosta (kädet ja kortti) ---
//   tuuli nykäisee korttia (kierto, siirtymä)     | aksentti_A_001                                  | S.ennakoi kosini 0.12 / 1.1 s
//   peukalo puristaa ruutua 1                     | aksentti_A_001                                  | S.ennakoi kosini 0.05 / 0.6 s
//   kädet laskevat kortin alas kuvasta            | accelerando_001.alku -> ensimmäinen tahdin_alut   | smoothstep (C1); matka = kesto, ei nykäyksiä
//                                                 |   ≥ alku+2.0 s (ev.tahdin_alut)                 |
//   harso (hämärä) nousee maiseman edestä         | sama laskun vaihe u                             | 1 - smooth(0.05, 0.8, u)
//   teoksen nimi pienellä alareunassa             | sama (häipyy u = 0 .. 0.5)                      | –
//   kädet elävät (hengitys, tuuli)                | orkesteri_aanekkyys (V.tuuliV, voimana)         | S.voima massa 2 kitka 1.5 jousi 1
// V2.4: 1 pulssi: ei askelta tässä, kädet kantavat tahdin: lasku päättyy tahdin_alkuun | 2 melodia: ei melodiaa tässä, kortti ei nouse | 3 basso: maininki 1
//   (matala_askel_001 = aksentti_A_001) | 4 soitinryhmä: jouset = vesi (kantaja jouset 0-12 s) | 5 pitkät/sisääntulot: pitkä G3 (0.3-4.1 s) = kortti pysyy kädessä
// Pisin väli ilman tekoa: 0 s (kädet ovat jatkuvassa liikkeessä: nykäisy 0.5 s, lasku 3.5-5.9 s, kuva avautuu 5.9-7.1 s; hengitys koko ajan)
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { piirraKorttiEsine, piirraKortinKadet } from './kortti_esine.js';

const KORTTI_D = 0.0123;                          // päällyskerroksen avain (pienin D = piirretään viimeisenä)
const KORTTI_LEVEYS = 900, KORTTI_KESKI = [960, 440];

export const HOR = 520, VR = 760;
export const LAITURI = { korkeus: 30, leveys: 120, keski: [[330, 1.0], [520, 0.5], [600, 0.3], [640, 0.18]] };
export const HAHMO = { X: 330, D: 1.0, korkeus: 240 };
const REITTI = { zoom: 2.6, x: 1090, y: 570 };
const HAIVYTYS = 3.0;
const MAININKI = { Dkauko: 30, Dlahi: 0.3, sarky: 0.6 };
let BUFK = null;                                  // kädet+kortti omaan puskuriin (valon sävy vain niiden päälle)
// saaret: yksi määrittely sekä piirtoon että maininkiharjan katkaisuun saaren kohdalla
const SAARET = [
  { D: 8, x0: 1220, x1: 1820, h: 34, siemen: 2, mannyt: 9, heij: false, kauko: true },
  { D: 8, x0: -600, x1: 300, h: 28, siemen: 7, mannyt: 10, heij: false, kauko: true },
  { D: 4.5, x0: 120, x1: 620, h: 70, siemen: 3, mannyt: 7, heij: true },
  { D: 3.2, x0: 1350, x1: 1580, h: 52, siemen: 5, mannyt: 3, heij: true },
  { D: 2.1, x0: -500, x1: 260, h: 120, siemen: 11, mannyt: 6, heij: true },
];
let BUFH = null;
const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));

// paletti: kulta, kerma, taivaansini, syvä sini, muste (+ kallion graniitti)
const KESA = {
  tausta: '#1C2436',
  taivas: ['#A7BDCB', '#DCD5B9', '#F2D697'], aurinko: '#FFF4D8', kehat: ['#FAE6AE', '#F3CF82'],
  pilvi: '#F7E6BC', pilviV: '#C5B79E',
  kauko: '#8299AE', kaukoV: '#BCC6C2', saari2: '#4F6680', saari: '#2C3D55', saariValo: '#E5BC6C', manty: '#1D2A3B',
  vesi: ['#EBCB8C', '#A9B7B9', '#6A879F', '#41607E', '#2A4461'], vesiValo: 'rgba(255,242,210,0.6)', vesiTumma: 'rgba(18,32,52,0.32)',
  heij: 'rgba(30,45,70,0.28)', harja: '#FBEBC4', harjaV: 'rgba(22,36,58,0.35)',
  kallio: '#3E4859', kallioValo: '#C9A66A', kataja: '#1E2B33',
  kansi: '#BC9466', kansiV: '#7D6450', kylki: '#2C3344', tolppa: '#222837', rako: '#6E5A48',
  kaisla: '#1C2630', kaisla2: '#46553C',
};

// ------------------------------------------------------------------------------------------------------------------
// Rakentaja: sama järvi kesällä (k01) ja talvella (k14). opt: {id, otsikko, P, talvi, ajat(S) -> {tIn, tLoppu, mainingit,
// lisa}, hahmo(K, t, S, V) (valinnainen), lisaPiirto(K, t, S, V, apu) (valinnainen)}
// ------------------------------------------------------------------------------------------------------------------
export function teeJarviKortti(opt) {
  const P = opt.P, talvi = !!opt.talvi;
  function valmistele(S) {
    const a = opt.ajat(S);
    const A = (t) => S.kanava('orkesteri_aanekkyys', t);
    const eteneminen = S.voima((t) => 0.3 + A(t), { massa: 3, kitka: 1.5 });
    const F = (t) => eteneminen.paikka(t);
    const osuus = (t0, t1, t) => clamp((F(t) - F(t0)) / Math.max(F(t1) - F(t0), 1e-6), 0, 1);
    const tuuliV = S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 });
    const vaihe = S.voima((t) => 0.15 + A(t), { massa: 1.5, kitka: 1 });
    const taso = S.pehmea('orkesteri_aanekkyys', 0.6, 2.5);
    const lumiAika = S.voima((t) => 0.25 + A(t), { massa: 2, kitka: 2 });
    const LL = Math.log(MAININKI.Dkauko / MAININKI.Dlahi);
    // maininki j: syvyys ajan funktiona (geometrinen); ohitusaika syvyydellä D
    const mainingit = a.mainingit.map((m) => ({ ...m, ohitus: (D) => m.t0 + m.T * Math.log(MAININKI.Dkauko / D) / LL }));
    const saapuu = mainingit.map((m) => m.ohitus(0.42));
    return { ...a, F, osuus, tuuliV, vaihe, taso, lumiAika, mainingit, saapuu, LL };
  }

  function kamera(t, S, V) {
    const e = smooth(0, 1, V.osuus(V.tIn, V.tLoppu, t));
    const zoom = lz(1, REITTI.zoom, e), x = lerp(960, REITTI.x, e), y = lerp(540, REITTI.y, e);
    const kehys = 1 - smooth(V.tIn, V.tIn + HAIVYTYS, t);
    return { x, y, zoom, kehys };
  }

  function piirra(K, t, S, V) {
    const vaihe = V.vaihe.paikka(t), amp = clamp((V.taso(t) - 0.4) / 0.4, 0, 1);
    const sarky = (m, D) => smooth(m.ohitus(D), m.ohitus(D) + MAININKI.sarky, t) * Math.min(1, m.amp * 1.4);
    const rikki = (D) => { let r = 0; for (const m of V.mainingit) r = Math.max(r, sarky(m, D)); return r; };
    const nudge = S.ennakoi(V.saapuu, t, { ennen: 0.3, jalkeen: 1.2 });
    const tuuliK = (viive) => clamp(0.1 + 1.0 * V.tuuliV.paikka(t - viive) + 0.5 * nudge, -1, 1);
    const yS = (D) => K.horisontti + (K.vesiraja - K.horisontti) / D;
    const aurinko = [760, 500];
    const lumiT = V.lumiAika.paikka(t);

    // taivas ja aurinko
    K.taso(40, (c) => {
      K.taivas(c, { kaistat: [{ y: 0, vari: P.taivas[0] }, { y: 300, vari: P.taivas[1] }, { y: 440, vari: P.taivas[2] }] });
      K.pilvi(c, { x: 1480, y: 230, l: 640, k: 40, siemen: 4, vari: P.pilvi, varjo: P.pilviV });
      K.pilvi(c, { x: 330, y: 170, l: 420, k: 30, siemen: 9, vari: P.pilvi, varjo: P.pilviV });
      K.pilvi(c, { x: 1150, y: 380, l: 260, k: 18, siemen: 13, vari: P.pilvi, varjo: P.pilviV });
    });
    K.taso(30, (c) => K.kiekko(c, { x: aurinko[0], y: aurinko[1], r: talvi ? 34 : 44, vari: P.aurinko, kehat: [{ r: 2.0, vari: P.kehat[0] }, { r: 3.3, vari: P.kehat[1] }] }));

    // järvi (maailma): syvyyskaistat, viivat, aurinkosilta, maininkien harjat
    K.maailma(9, (c) => {
      const rajat = [[60, P.vesi[0]], [6, P.vesi[1]], [2.2, P.vesi[2]], [1.1, P.vesi[3]], [0.55, P.vesi[4]]];
      for (const [D, vari] of rajat) { const y = D > 50 ? K.p3(0, 0, 1e4)[1] : K.p3(0, 0, D)[1]; c.fillStyle = vari; c.fillRect(-2000, y, 6000, 4000); }
      const sx = K.nakyma(aurinko[0], aurinko[1], 30)[0];
      for (let i = 0; i < 80; i++) {
        const D = 1 / (0.04 + 3.4 * ((i + 0.5) / 80) ** 1.3);
        if (!K.nakyy(D)) continue;
        const [, y, k] = K.p3(0, 0, D), r = rikki(D);
        const pak = Math.max(1.1, 2.0 * k);
        // tuuliviivat: tyynellä lyhyitä ja harvoja, maininkien jälkeen pitkiä
        for (let j = 0; j < 4; j++) {
          const hs = hash(i * 7.1 + j * 3.3);
          let X = -1600 + 3200 * hash(i * 3.7 + j * 11.1) + vaihe * (25 + 30 * hs) * (j % 2 ? 1 : -0.6);
          X = ((X + 1600) % 3200 + 3200) % 3200 - 1600;
          const x = K.p3(X, 0, D)[0], l = (30 + 90 * hs) * (0.3 + 0.5 * r + 0.5 * amp) * k;
          c.fillStyle = j % 2 ? P.vesiTumma : P.vesiValo; c.fillRect(x - l / 2, y - pak / 2, l, pak);
        }
        // aurinkosilta: tyynellä yhtenäinen pylväs, särkyy hajanaisiksi viivoiksi
        const hw = (18 + 30 / D) * Math.min(k, 3) * 0.6 * (1 + 0.7 * r);
        const n = r < 0.5 ? 1 : 3;
        for (let j = 0; j < n; j++) {
          const hs = hash(i * 13.3 + j * 5.9);
          const kalm = hw * 0.55;
          const xr = sx + (hs - 0.5) * 2 * hw + Math.sin(vaihe * (0.6 + hs) + i) * hw * 0.25;
          const lr = hw * (0.25 + 0.45 * hash(i * 3 + j));
          const x = lerp(sx, xr, r), l = lerp(kalm * 2, lr, r);
          c.fillStyle = P.harja; c.globalAlpha = talvi ? 0.55 : 0.9; c.fillRect(x - l / 2, y - pak * 0.6, l, pak * 1.3); c.globalAlpha = 1;
        }
      }
      // maininkien harjat: vaalea harja ja tumma laakso sen edessä, koko järven levyinen
      for (const m of V.mainingit) {
        const u = (t - m.t0) / m.T;
        if (u < 0 || u > 1.05) continue;
        const D = MAININKI.Dkauko * Math.exp(-u * V.LL);
        if (!K.nakyy(D)) continue;
        const [, y, k] = K.p3(0, 0, D);
        const a = smooth(0, 0.08, u) * (1 - smooth(0.92, 1.05, u)) * m.amp;
        const th = (2.2 + 5 * k) * (0.6 + 0.6 * m.amp);
        // harja katkeaa saaren (ja peilikuvan) kohdalla, jos se on vesirajan ja peilikuvan alareunan välissä; jatkuu avovedessä
        const th2 = th * 2.2, kat = [];
        for (const I of SAARET) {
          const yb = yS(I.D) + 1;
          const yV0 = K.nakyma(I.x0, yb, I.D)[1], yV1 = K.nakyma(I.x0, yb + (I.heij ? I.h * 0.6 : 0), I.D)[1];
          if (y + th2 < yV0 || y - th * 0.5 > yV1) continue;
          kat.push([K.nakyma(I.x0, yb, I.D)[0], K.nakyma(I.x1, yb, I.D)[0]]);
        }
        let g = c, tm = null;
        if (kat.length) {
          tm = c.getTransform();
          if (!BUFH || BUFH.width !== c.canvas.width || BUFH.height !== c.canvas.height) BUFH = new OffscreenCanvas(c.canvas.width, c.canvas.height);
          g = BUFH.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.clearRect(0, 0, BUFH.width, BUFH.height); g.setTransform(tm);
        }
        const c0 = c; c = g;
        c.globalAlpha = a;
        c.fillStyle = P.harjaV; c.beginPath(); c.moveTo(-200, y + th * 0.4);
        for (let x = -200; x <= 2120; x += 40) c.lineTo(x, y + th * (2.2 + 0.6 * Math.sin(x * 0.01 + m.t0)));
        c.lineTo(2120, y + th * 0.4); c.closePath(); c.fill();
        c.fillStyle = P.harja; c.beginPath(); c.moveTo(-200, y);
        for (let x = -200; x <= 2120; x += 40) c.lineTo(x, y - th * (0.5 + 0.35 * Math.sin(x * 0.013 + m.t0 * 3)));
        for (let x = 2120; x >= -200; x -= 40) c.lineTo(x, y + th * 0.45);
        c.closePath(); c.fill();
        c.globalAlpha = 1;
        c = c0;
        if (kat.length) {
          const b = g, fw = 0.03 * 1920;
          b.globalCompositeOperation = 'destination-out';
          for (const [xa, xb] of kat) {
            const gr = b.createLinearGradient(xa - fw, 0, xb + fw, 0), w = xb - xa + 2 * fw;
            gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(fw / w, 'rgba(0,0,0,1)'); gr.addColorStop(1 - fw / w, 'rgba(0,0,0,1)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
            b.fillStyle = gr; b.fillRect(xa - fw, -4000, w, 9000);
          }
          b.globalCompositeOperation = 'source-over';
          c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(BUFH, 0, 0); c.restore();
        }
      }
      if (opt.vesiLisa) opt.vesiLisa(c, K, t, S, V);
    });

    // vastaranta ja saaret
    const saari = (D, x0, x1, h, siemen, vari, valoVari, mannyt, heij) => K.taso(D, (c) => {
      const yb = yS(D) + 1, w = x1 - x0;
      const f = (x) => smooth(x0, x0 + w * 0.3, x) * smooth(x1, x1 - w * 0.35, x) * (0.75 + 0.25 * Math.cos((x - x0) * 0.012 + siemen));
      if (heij) {   // heijastus: tyynellä selvä, maininkien jälkeen väreilevä
        const r = rikki(D);
        c.fillStyle = P.heij; c.beginPath(); c.moveTo(x0, yb);
        for (let x = x0; x <= x1; x += 10) c.lineTo(x + r * 5 * Math.sin(vaihe * 0.9 + x * 0.08), yb + h * f(x) * 0.6 * (1 - 0.3 * r));
        c.lineTo(x1, yb); c.closePath(); c.fill();
      }
      K.vaara(c, { x0, x1, y: yb, h, vari, valoVari, valo: 2.5, profiili: f, alas: 2 });
      for (let i = 0; i < mannyt; i++) {
        const x = x0 + w * (0.12 + 0.76 * (i + 0.5) / mannyt) + 12 * (hash(siemen * 5 + i) - 0.5), hh = h * f(x);
        if (hh < h * 0.25) continue;
        K.manty(c, { x, y: yb - hh + 6, h: h * (0.9 + 0.9 * hash(siemen * 3 + i)), siemen: siemen * 10 + i, tuuli: tuuliK(1.0) * 0.35, vari: P.manty, valoVari: valoVari, valo: 0.05 });
      }
    });
    K.taso(14, (c) => K.vaara(c, { x0: -2400, x1: 4400, y: yS(14) + 1, h: 40, siemen: 3, vari: P.kauko, valoVari: P.kaukoV, valo: 3, alas: 2 }));
    for (const I of SAARET) saari(I.D, I.x0, I.x1, I.h, I.siemen, I.kauko ? P.saari2 : P.saari, I.kauko ? P.kaukoV : P.saariValo, I.mannyt, I.heij);

    if (opt.lisaTaka) opt.lisaTaka(K, t, S, V, { yS, tuuliK, lumiT, vaihe });

    // laituri (tyhjä kesällä)
    K.maailma(1.02, (c) => K.laituri(c, { keski: LAITURI.keski, leveys: LAITURI.leveys, korkeus: LAITURI.korkeus, kansi: P.kansi, kansiV: P.kansiV, kylki: P.kylki, tolppa: P.tolppa, rako: P.rako, lankut: 30 }));
    if (opt.hahmo) opt.hahmo(K, t, S, V, { yS, tuuliK });

    // etuala: graniittikallio ja katajat vasemmassa alakulmassa, kaislat kulmissa
    K.taso(0.6, (c) => {
      const f = (x) => smooth(-200, 120, x) * smooth(760, 380, x) * (0.8 + 0.2 * Math.cos(x * 0.01));
      K.vaara(c, { x0: -300, x1: 800, y: yS(0.6) + 30, h: 120, vari: P.kallio, valoVari: P.kallioValo, valo: 4, profiili: f, alas: 600 });
      for (let i = 0; i < 4; i++) {
        const x = -40 + i * 90 + 30 * hash(i * 3.1);
        K.kuusi(c, { x, y: yS(0.6) + 30 - 120 * f(x) + 8, h: 70 + 50 * hash(i * 7.7), siemen: 20 + i, tuuli: tuuliK(0.6), vari: P.kataja, valoVari: P.kallioValo, leveys: 0.55, valo: 0.03 });
      }
      if (opt.kallioLisa) opt.kallioLisa(c, K, t, S, V, { yS, f });
    });
    K.taso(0.42, (c) => {
      K.kaislat(c, { x0: -60, x1: 420, y: 1100, h: 260, n: 30, siemen: 3, taipuma: tuuliK(0.4), vari: P.kaisla });
      K.kaislat(c, { x0: 1520, x1: 1980, y: 1100, h: 220, n: 26, siemen: 8, taipuma: tuuliK(0.3), vari: P.kaisla });
    });
    K.taso(0.32, (c) => K.kaislat(c, { x0: 1700, x1: 2060, y: 1110, h: 330, n: 14, siemen: 6, taipuma: tuuliK(0.2), vari: P.kaisla2, paksuus: 1.3 }));
    if (opt.lisaEtu) opt.lisaEtu(K, t, S, V, { yS, tuuliK, lumiT, vaihe });
  }

  const kortti = teeKortti({
    id: opt.id, otsikko: opt.otsikko, paletti: P, valo: opt.valo,
    horisontti: HOR, vesiraja: VR, valmistele, kamera, piirra,
  });
  return kortti;
}

const kortti = teeJarviKortti({
  id: 'k01', otsikko: 'Suomi · tuhansien järvien maa', P: KESA,
  valo: { kohti: [-0.6, -0.3], vari: '#FFE2A8', varjo: '#2A3450', heitto: [0.5, 0.18], reuna: 0.5, savy: 0.12 },
  lisaEtu(K, t, S, V) {
    // kädet ja kortti ruututasolla
    if (!K._korttiPatch) { const n0 = K.nakyy; K.nakyy = (D) => D === KORTTI_D || n0(D); K._korttiPatch = true; }
    const u = smooth(V.lasku0, V.lasku1, t);                                   // 0 = kortti kädessä, 1 = lasketttu alas (kuva-ala tyhjä)
    const sl = clamp((t - V.lasku0) / (V.lasku1 - V.lasku0), 0, 1);            // lineaarinen aika: lasku kiihtyy nollasta yhtenä liikkeenä
    if (u >= 1) return;
    const isku = S.ennakoi([V.tuuliA], t, { ennen: 0.12, jalkeen: 1.1, muoto: 'kosini' });
    const puri = S.ennakoi([V.tuuliA], t, { ennen: 0.05, jalkeen: 0.6, muoto: 'kosini' });
    const el = V.tuuliV.paikka(t);
    K.maailma(KORTTI_D, (c) => {
      const harso = 0.84 * (1 - smooth(0.05, 0.8, u));
      c.fillStyle = '#0D1524'; c.globalAlpha = harso; c.fillRect(-10, -10, 1940, 1100); c.globalAlpha = 1;
      const nosto = sl * sl;                                                    // paikka = aika^2: ei pysähdy, ulkona ennen u = 1 (kortti+kädet 1150 px alas)
      const o = { x: KORTTI_KESKI[0] + 16 * isku + 3 * Math.sin(el * 2.1), y: KORTTI_KESKI[1] - 10 * isku + 2.5 * Math.sin(el * 1.7 + 1) + nosto * 1150,
        leveys: KORTTI_LEVEYS, kulma: -0.012 + 0.055 * isku + 0.004 * Math.sin(el * 1.3), valittu: 1, puristus: puri };
      // Valo kädessä ja kortissa = sama määrä kuin maiseman harsossa (Lv = 1 - harso/0,84): ennen valoa viileä ja tumma (luettava),
      // valon noustessa lämpenee ja kirkastuu valon puolelta (valo.kohti = vasen ylä). Piirto omaan puskuriin, sävy vain niiden päälle.
      const Lv = smooth(0.05, 0.8, u);
      const m = c.getTransform();
      if (!BUFK || BUFK.width !== c.canvas.width || BUFK.height !== c.canvas.height) BUFK = new OffscreenCanvas(c.canvas.width, c.canvas.height);
      const b = BUFK.getContext('2d');
      b.setTransform(1, 0, 0, 1, 0, 0); b.globalCompositeOperation = 'source-over'; b.globalAlpha = 1; b.clearRect(0, 0, BUFK.width, BUFK.height);
      b.setTransform(m);
      piirraKortinKadet(b, { ...o, vaihe: 'taka', v3: true });
      piirraKorttiEsine(b, o);
      piirraKortinKadet(b, { ...o, vaihe: 'etu', v3: true });
      b.setTransform(1, 0, 0, 1, 0, 0); b.globalCompositeOperation = 'source-atop';
      const Lk = K.valo.kohti, R = 0.5 * KORTTI_LEVEYS * m.a;
      const px = m.a * KORTTI_KESKI[0] + m.c * KORTTI_KESKI[1] + m.e, py = m.b * KORTTI_KESKI[0] + m.d * KORTTI_KESKI[1] + m.f;
      b.globalAlpha = 0.55 * (1 - Lv); b.fillStyle = '#0D1830'; b.fillRect(0, 0, BUFK.width, BUFK.height);               // ennen valoa: viileä, tumma
      const g = b.createLinearGradient(px + Lk[0] * R, py + Lk[1] * R, px - Lk[0] * R, py - Lk[1] * R);                 // valon noustessa: lämmin valon puolelta
      g.addColorStop(0, K.valo.vari); g.addColorStop(1, K.valo.varjo);
      b.globalAlpha = 0.30 * Lv * (1 - Lv * 0.35); b.fillStyle = g; b.fillRect(0, 0, BUFK.width, BUFK.height);
      b.globalAlpha = 1; b.globalCompositeOperation = 'source-over';
      c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(BUFK, 0, 0); c.restore();
      const a =(1 - smooth(0, 0.5, u));
      c.globalAlpha = 0.9 * a; c.fillStyle = '#E8DFC8'; c.textAlign = 'center'; c.textBaseline = 'alphabetic';
      c.font = 'italic 27px Georgia, "Times New Roman", serif'; c.fillText('Jean Sibelius  ·  Kullervo, op. 7  ·  I Johdanto', 960, 1038 + nosto * 120); c.globalAlpha = 1;
    });
  },
  ajat(S) {
    const a1 = S.cue('aksentti_A_001'), c1 = S.cue('cresc_aalto_001'), b1 = S.cue('aksentti_B_001'), c2 = S.cue('cresc_aalto_002');
    const T = c1.loppu - a1.t;                                    // maininki ylittää järven: isku -> paisutuksen loppu
    const tLoppu = S.teemaEsiintymat('paateema').find((e) => e.id === 'paateema_0').alku;
    const acc = S.cue('accelerando_001');
    const lasku0 = acc.alku, lasku1 = (S.ev.tahdin_alut || []).find((x) => x >= lasku0 + 2.0) ?? lasku0 + 2.4;
    return {
      tIn: a1.t, tLoppu, tuuliA: a1.t, lasku0, lasku1,
      mainingit: [{ t0: a1.t, T, amp: 1 }, { t0: b1.t, T, amp: 0.35 + 0.5 * b1.voima }, { t0: c2.alku, T, amp: 0.35 + 0.5 * c2.voima }],
    };
  },
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
