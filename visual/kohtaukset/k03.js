// k03 "Punkaharju · harjutie" – postikortti 3 (pääteema jousilla, teema 2 ja teeman jatko). Kirjasto: visual/kortti.js. Malli: k02.js.
// Kapea harju kahden järven välissä, hiekkatie männikön läpi, ilta-aurinko runkojen välistä. Alussa hän seisoo rannassa
// pyöränsä vieressä ja katsoo järveä; teeman jatkossa hän polkee harjutietä, kamera kulkee hänen edellään rinnalla,
// rungot vilahtavat ohi lähitasoissa; metsä aukeaa, molemmat järvet näkyvät; huipussa kamera nousee äärilaajaan.
// Käyttö: visual/index.html?kohtaus=k03
//
// ANKKURITAULUKKO (CLAUDE.md 1)
//   näkyvä asia / liike                          | cue / kanava                                   | aikavakio
//   kortti reunuksineen                           | t01 .. fermaatti_001                           | häivytys 2.2 s
//   kamera sisään -> puolikuva kasvoista          | fermaatti_001.alku -> aksentti_B_008           | eteneminen = integroitu orkesteri_aanekkyys
//   puolikuva, hidas lähestyminen                 | aksentti_B_008 -> paateema_jatko_1.alku        |   (S.voima massa 3 kitka 1.5), +6 %
//   valo lämpenee kasvoilla                       | paateema_1.alku -> paateema_jatko_1.alku       | valon sävy 0.1 -> 0.32
//   hän nousee pyörän selkään                     | paateema_jatko_1.alku -> aksentti_A_003        | –
//   kamera vetäytyy ajokuvaan (hahmo ~45 %)       | paateema_jatko_1.alku -> aksentti_A_003 + 1.6 s| smoothstep
//   ensimmäinen polkaisu, sora ropisee takarenkaasta | aksentti_A_003                              | sora 0.7 s
//   ajomatka ja poljinkierros                     | aksentti_A_003 -> fermaatti_002.alku           | matka = integroitu (0.3 + orkesteri_aanekkyys),
//                                                 |                                                |   kiihdytys 10 % / jarrutus 12 % matkasta
//   rungot vilahtavat ohi (lähitasot 0.74–0.85)   | sama matka (parallaksi)                        | –
//   valo ja varjo juoksevat hänen ylitseen        | matka (runkojen varjot tiellä ja hänessä)      | –
//   metsä aukeaa, molemmat järvet näkyvät         | aksentti_B_016 (metsän reuna ohittaa hänet)    | kamera 2.0 -> 1.45 zoom 2.5 s:ssa
//   kädet irti ohjaustangosta ja levälleen        | korkea_askel_005 -> (kädet takaisin ennen fermaatti_002) | sisään 1.2 s, takaisin 1.2 s
//   pysähtyy näköalapaikalle                      | fermaatti_002.alku                             | –
//   kamera nousee äärilaajaan                     | fermaatti_002.alku -> siirtyma1                | 0.85 zoom, 4.5 s
//   männyt huojuvat, järvien viivat               | orkesteri_aanekkyys voimana (jouset)           | S.voima massa 2 kitka 1.5 jousi 1 / massa 1.5 kitka 1
//   tukka ja takki tuulessa                       | orkesteri_aanekkyys + ajovauhti                | S.pehmea 0.3 / 1.2
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT, TOIMINNOT, sekoitaAsento, piirraPyora } from '../keho.js';

const HAIVYTYS = 2.2;
const HOR = 470, YT = 700;                                   // horisontti ja tien pinta syvyydellä 1 (kuvan y)
const HAHMO = { X: -170, korkeus: 240 };                      // alkupaikka (viitetaso) ja korkeus
const MATKA = 7000, KIIHDY = 0.1, JARRU = 0.12;               // ajomatka (viitetason px), kiihdytys- ja jarrutusosuus
const PYORA_KIERROS = 2.6 * 2 * Math.PI * 1.42 * (240 / 7.5); // poljinkierros = välitys x renkaan kehä (px)
const ZOOM = { puoli: 7.0, ajo: 2.0, auki: 1.85, laaja: 0.85 };
const VETO = 1.6, AUKI_KESTO = 2.5, NOUSU = 4.5, IRTI = 1.2, SORA = 0.7;
const AJO_X = 760;                                            // hänen paikkansa ruudulla ajon aikana (tilaa edessä)
const sekoitaVari = (a, b, k) => {   // kaksi hex-väriä -> rgb-merkkijono
  const p = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)), A = p(a), B = p(b);
  return `rgb(${A.map((v, i) => Math.round(v + (B[i] - v) * k)).join(',')})`;
};
const lz = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));

const P = {   // paletti: kulta ja kerma, järvensininen, männyn tumma vihreä, kaarna-okra, hiekka, ruoho
  tausta: '#1E2A2E',
  taivas: ['#9EBFD0', '#EEE2BD', '#F6D48C'], aurinko: '#FFF6DA', kehat: ['#FBE4A6', '#F5CB78'],
  pilvi: '#F7E6BE', pilviV: '#C7BB9F',
  kauko: '#7E9BB0', kaukoV: '#CAD0C1', saari: '#3B5468', saariValo: '#E9C26E', manty: '#22312E', mantyValo: '#D69B52',
  jarvi: ['#EED394', '#94B3C4', '#5A83A0', '#3C6587'], viivaValo: 'rgba(255,240,205,0.6)', viivaTumma: 'rgba(25,45,65,0.3)',
  runko: '#4A3A2F', runkoValo: '#D49A55',
  tie: '#D8BC86', tieV: '#B09168', sora: '#8B7352', ruoho: '#6F8046', ruohoV: '#46552F', aluskasvi: '#283827',
  kansi: '#BE9466', kansiV: '#806650', kylki: '#2C3540', tolppa: '#232B33', rako: '#6E5A48',
  kaisla: '#22302C',
};

function valmistele(S) {
  const f1 = S.cue('fermaatti_001'), b8 = S.cue('aksentti_B_008'), a3 = S.cue('aksentti_A_003'), b16 = S.cue('aksentti_B_016');
  const k5 = S.cue('korkea_askel_005'), f2 = S.cue('fermaatti_002');
  const teema = S.teemaEsiintymat('paateema').find((e) => e.id === 'paateema_1');
  const jatko = S.teemaEsiintymat('paateema_jatko').find((e) => e.id === 'paateema_jatko_1');
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const eteneminen = S.voima((t) => 0.3 + A(t), { massa: 3, kitka: 1.5 });
  const F = (t) => eteneminen.paikka(t);
  const osuus = (a, b, t) => clamp((F(t) - F(a)) / Math.max(F(b) - F(a), 1e-6), 0, 1);
  const tuuliV = S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 });
  const vaihe = S.voima((t) => 0.15 + A(t), { massa: 1.5, kitka: 1 });
  const tuuliH = S.pehmea('orkesteri_aanekkyys', 0.3, 1.2);
  // ajomatkan muoto: kiihdytys ja jarrutus (nopeusprofiili integroituna taulukoksi, normitettu 0..1)
  const N = 1000, G = new Float32Array(N + 1);
  for (let i = 1; i <= N; i++) { const p = (i - 0.5) / N; G[i] = G[i - 1] + smooth(0, KIIHDY, p) * smooth(1, 1 - JARRU, p); }
  for (let i = 0; i <= N; i++) G[i] /= G[N];
  const muoto = (p) => { const x = clamp(p, 0, 1) * N, i = Math.floor(x), f = x - i; return i >= N ? 1 : lerp(G[i], G[i + 1], f); };
  const tAjo = a3.t, tStop = f2.alku;
  const matka = (t) => MATKA * muoto(osuus(tAjo, tStop, t));
  return { f1, b8, a3, b16, k5, f2, tTeema: teema.alku, tJatko: jatko.alku, tAjo, tStop, F, osuus, tuuliV, vaihe, tuuliH, matka };
}

// pyörän keskiö (kuvan x viitetasolla) ajan funktiona; nousu pyörälle siirtää hänet satulan kohdalle
const xPyora = (V, t) => 960 + HAHMO.X + V.matka(t);
const nousuPyoralle = (V, t) => smooth(V.tJatko, V.tAjo, t);

function kamera(t, S, V) {
  const h = HAHMO.korkeus, xs = 960 + HAHMO.X;
  const xF = xs - 80 + 26, yF = YT - h * 0.8;                        // kasvot (seisoo pyörän takana)
  const kehys = 1 - smooth(V.f1.alku, V.f1.alku + HAIVYTYS, t);
  // 1) sisään puolikuvaan
  const e1 = smooth(0, 1, V.osuus(V.f1.alku, V.b8.t, t));
  let zoom = lz(1, ZOOM.puoli, e1), x = lerp(960, xF, e1), y = lerp(540, yF, e1);
  if (t > V.b8.t) zoom = ZOOM.puoli * (1 + 0.06 * V.osuus(V.b8.t, V.tJatko, t));
  // 2) vetäytyy ajokuvaan; ajossa kamera kulkee hänen edellään (hän ruudulla AJO_X); 3) nousee äärilaajaan
  if (t > V.tJatko) {
    const e2 = smooth(V.tJatko, V.tAjo + VETO, t);
    const ea = smooth(V.b16.t, V.b16.t + AUKI_KESTO, t), en = smooth(V.tStop, V.tStop + NOUSU, t);
    const za = lz(ZOOM.ajo, ZOOM.auki, ea), zr = lz(za, ZOOM.laaja, en);
    zoom = lz(ZOOM.puoli * 1.06, zr, e2);
    const xp = xPyora(V, t);
    const xa = xp + (960 - lerp(AJO_X, 960, en)) / zoom, ya = lerp(YT - h * 0.55, YT - h * 1.4, en);
    x = lerp(xF, xa, e2); y = lerp(yF, ya, e2);
  }
  return { x, y, zoom, kehys };
}

// männyn runko (lähitasot): kapeneva, valon puolella okra kaistale
function runko(c, x, yb, korkeus, lev, kal) {
  c.fillStyle = P.runko; c.beginPath();
  c.moveTo(x - lev / 2, yb); c.lineTo(x - lev * 0.3 + kal, yb - korkeus); c.lineTo(x + lev * 0.3 + kal, yb - korkeus); c.lineTo(x + lev / 2, yb); c.fill();
  c.fillStyle = P.runkoValo; c.beginPath();
  c.moveTo(x + lev * 0.18, yb); c.lineTo(x + lev * 0.12 + kal, yb - korkeus); c.lineTo(x + lev * 0.3 + kal, yb - korkeus); c.lineTo(x + lev / 2, yb); c.fill();
}

function piirra(K, t, S, V) {
  const vaihe = V.vaihe.paikka(t);
  const tuuliK = (viive) => clamp(0.15 + 1.0 * V.tuuliV.paikka(t - viive), -1, 1);
  const yS = (D) => HOR + (YT - HOR) / D;                        // maan/veden taso syvyydellä D (kuvan y)
  const s = K.s, P0 = K.P[0];
  const nakyva = (D, m = 200) => [960 + ((0 - 960) * (D - s) + (P0 - 960)) / D - m, 960 + ((1920 - 960) * (D - s) + (P0 - 960)) / D + m];
  // metsän reunat: alku (kortin oikea puoli) ja loppu, joka ohittaa hänet täsmälleen aksentti_B_016:ssa
  const kB = kamera(V.b16.t, S, V), sB = 1 - 1 / kB.zoom;
  const reuna = (D) => 960 + ((AJO_X - 960) * (D - sB) + (kB.x - 960)) / D;
  const metsaAlku = 1150;
  const metsassa = (x, D) => x > metsaAlku && x < reuna(D);
  const aurinko = [1250, 420];

  // taivas ja aurinko
  K.taso(40, (c) => {
    K.taivas(c, { kaistat: [{ y: 0, vari: P.taivas[0] }, { y: 280, vari: P.taivas[1] }, { y: 400, vari: P.taivas[2] }] });
    K.pilvi(c, { x: 500, y: 180, l: 560, k: 40, siemen: 5, vari: P.pilvi, varjo: P.pilviV });
    K.pilvi(c, { x: 1700, y: 140, l: 420, k: 32, siemen: 8, vari: P.pilvi, varjo: P.pilviV });
    K.pilvi(c, { x: 2600, y: 230, l: 500, k: 36, siemen: 12, vari: P.pilvi, varjo: P.pilviV });
  });
  K.taso(30, (c) => K.kiekko(c, { x: aurinko[0], y: aurinko[1], r: 46, vari: P.aurinko, kehat: [{ r: 2.0, vari: P.kehat[0] }, { r: 3.4, vari: P.kehat[1] }] }));

  // takajärvi (maailma): kaistat, viivat, auringon kiilto
  K.maailma(16, (c) => {
    const rajat = [[60, P.jarvi[0]], [5, P.jarvi[1]], [2.2, P.jarvi[2]], [1.3, P.jarvi[3]]];
    for (const [D, vari] of rajat) { const y = D > 50 ? K.p3(0, 0, 1e4)[1] : K.p3(0, 0, D)[1]; c.fillStyle = vari; c.fillRect(-2000, y, 6000, 4000); }
    const sx = K.nakyma(aurinko[0], aurinko[1], 30)[0];
    for (let i = 0; i < 50; i++) {
      const D = 1 / (0.04 + 0.72 * ((i + 0.5) / 50) ** 1.2);
      if (!K.nakyy(D)) continue;
      const [, y, k] = K.p3(0, 0, D), d = D - s, jakso = 3200 * Math.max(1, d);
      const pak = Math.max(1, 1.8 * k);
      for (let j = 0; j < 4; j++) {
        const hs = hash(i * 7.1 + j * 3.3);
        const X0 = jakso * hash(i * 3.7 + j * 11.1) + vaihe * (25 + 30 * hs) * (j % 2 ? 1 : -0.6);
        const X = X0 + jakso * Math.round((P0 - 960 - X0) / jakso);
        const x = K.p3(X, 0, D)[0], l = (40 + 90 * hs) * k;
        c.fillStyle = j % 2 ? P.viivaTumma : P.viivaValo; c.fillRect(x - l / 2, y - pak / 2, l, pak);
      }
      const hw = (20 + 30 / D) * Math.min(k, 3) * 0.6, hs = hash(i * 13.3);
      c.fillStyle = P.aurinko; c.globalAlpha = 0.8;
      c.fillRect(sx + (hs - 0.5) * 2 * hw + Math.sin(vaihe * 0.7 + i) * hw * 0.2 - hw * 0.3, y - pak * 0.6, hw * 0.6, pak * 1.2); c.globalAlpha = 1;
    }
  });
  // vastaranta ja saaret (Järvi-Suomi)
  K.taso(14, (c) => K.vaara(c, { x0: -3000, x1: 5000, y: yS(14) + 1, h: 46, siemen: 3, vari: P.kauko, valoVari: P.kaukoV, valo: 3, alas: 2 }));
  for (const [D, n, hh, sd] of [[8, 7, 36, 3], [4.5, 5, 64, 7]]) K.taso(D, (c) => {
    const [x0v, x1v] = nakyva(D, 600), jakso = 1500;
    for (let i = Math.floor(x0v / jakso) - 1; i <= Math.ceil(x1v / jakso); i++) {
      const xa = i * jakso + 400 * hash(i * 2.1 + sd), w = 260 + 380 * hash(i * 3.3 + sd), yb = yS(D) + 1;
      const f = (x) => smooth(xa, xa + w * 0.3, x) * smooth(xa + w, xa + w * 0.65, x);
      K.vaara(c, { x0: xa, x1: xa + w, y: yb, h: hh, vari: P.saari, valoVari: P.saariValo, valo: 2.5, profiili: f, alas: 2 });
      for (let j = 0; j < n; j++) {
        const x = xa + w * (0.15 + 0.7 * (j + 0.5) / n), hy = hh * f(x);
        if (hy < hh * 0.3) continue;
        K.manty(c, { x, y: yb - hy + 4, h: hh * (1 + hash(i * 7 + j + sd)), siemen: i * 10 + j + sd, tuuli: tuuliK(1) * 0.3, vari: P.manty, valoVari: P.saariValo, valo: 0.05 });
      }
    }
  });

  // harjun takarinne ja männiköt (kaukaa lähelle): metsässä tiheä, aukealla harva
  for (const [D, vali, korkeus, sd] of [[2.4, 70, 640, 1], [1.7, 95, 760, 2], [1.28, 120, 900, 3]]) K.taso(D, (c) => {
    const yb = yS(D) + 2;
    if (D === 2.4) K.vaara(c, { x0: -3000, x1: 14000, y: yb + 4, h: 22, siemen: 4, vari: P.ruohoV, valoVari: P.ruoho, valo: 2, alas: 40 });
    const [x0v, x1v] = nakyva(D, 300);
    for (let i = Math.floor(x0v / vali); i <= Math.ceil(x1v / vali); i++) {
      const x = i * vali + vali * 0.8 * (hash(i * 1.7 + sd) - 0.5);
      const tiheys = metsassa(x, D) ? 1 : (x < metsaAlku ? 0.12 : 0.18);
      if (hash(i * 5.3 + sd) > tiheys) continue;
      K.manty(c, { x, y: yb, h: korkeus * (0.75 + 0.35 * hash(i * 9.1 + sd)), siemen: i + sd * 100, tuuli: tuuliK(0.8) * 0.5, vari: P.manty, valoVari: P.mantyValo, runko: P.runko, valo: 0.06 });
    }
  });

  // tie (viitetaso): hiekka, sora, runkojen varjot
  K.taso(1.0001, (c) => {
    const [x0v, x1v] = nakyva(1, 100);
    c.fillStyle = P.ruohoV; c.fillRect(x0v, YT - 14, x1v - x0v, 8);
    c.fillStyle = P.tie; c.fillRect(x0v, YT - 7, x1v - x0v, 26);
    c.fillStyle = P.tieV; c.fillRect(x0v, YT + 15, x1v - x0v, 5);
    c.fillStyle = P.sora;
    for (let i = Math.floor(x0v / 23); i <= x1v / 23; i++) { const x = i * 23 + 15 * hash(i * 1.3); c.fillRect(x, YT - 4 + 18 * hash(i * 2.9), 2 + 2 * hash(i), 1.5); }
    // runkojen varjot tiellä (aurinko takaoikealla): vinot raidat metsässä
    c.fillStyle = 'rgba(46,58,68,0.32)';
    for (let i = Math.floor(x0v / 120) - 1; i <= Math.ceil(x1v / 120) + 1; i++) {
      const x = i * 120 + 96 * (hash(i * 1.7 + 3) - 0.5);
      if (!metsassa(x, 1.28) || hash(i * 5.3 + 3) > 0.9) continue;
      c.beginPath(); c.moveTo(x, YT - 7); c.lineTo(x + 26, YT - 7); c.lineTo(x - 50, YT + 19); c.lineTo(x - 82, YT + 19); c.fill();
    }
  });
  // aloituspaikka: pieni laituri etujärveen
  K.maailma(0.99, (c) => K.laituri(c, { keski: [[HAHMO.X - 330, 0.97], [HAHMO.X - 360, 0.62]], leveys: 90, korkeus: 14, kansi: P.kansi, kansiV: P.kansiV, kylki: P.kylki, tolppa: P.tolppa, rako: P.rako, lankut: 40 }));

  // Kullervo: seisoo pyöränsä takana -> nousee pyörälle -> polkee -> kädet irti -> pysähtyy
  K.taso(1, (c) => {
    const m = nousuPyoralle(V, t) * (1 - smooth(V.tStop, V.tStop + 1.8, t)), xb = xPyora(V, t), h = HAHMO.korkeus;
    const kierros = V.matka(t) / PYORA_KIERROS;
    const irti = smooth(V.k5.t - 1.0, V.k5.t, t) * (1 - smooth(V.tStop - IRTI, V.tStop, t));   // irti = 1 täsmälleen korkea_askel_005:ssä
    // valo: lämpenee teeman aikana; metsässä runkojen varjot juoksevat hänen ylitseen
    const lampo = smooth(V.tTeema, V.tJatko, t);
    const varjo = metsassa(xb, 1.28) ? smooth(0.35, 0.65, 0.5 + 0.5 * Math.sin(xb * 0.037 + 1.1)) * smooth(V.tAjo, V.tAjo + 1, t) : 0;
    K.valo.vari = sekoitaVari('#FFD58A', '#3A4A58', 0.85 * varjo);
    K.valo.savy = lerp(lerp(0.1, 0.32, lampo), 0.45, varjo);
    K.valo.reuna = lerp(0.6, 0.1, varjo);
    const w = (d) => clamp(0.25 + 0.5 * V.tuuliH(t - d) + 0.0006 * Math.max(0, V.matka(t) - V.matka(t - 0.5)), 0, 1);
    const seiso = { ...ASENNOT.tuulessa, tuuliEdesta: 0, kaanto: 0.66, nousu: 0.25 * lampo };
    const ajaa = TOIMINNOT.pyoraily(kierros % 1, { irti });
    const asento = m < 1 ? sekoitaAsento(seiso, ajaa, smooth(0.15, 0.85, m)) : ajaa;
    if (m < 0.5) {   // pyörä omana piirtona: nojaa, nousee pystyyn kun hän tarttuu siihen
      const kal = 0.1 * (1 - smooth(0, 0.5, m));
      c.save(); c.translate(xb - 1.78 * h / 7.5, YT); c.rotate(-kal); c.translate(1.78 * h / 7.5, 0);
      piirraPyora(c, { x: 0, y: 0, korkeus: h, suunta: 1, vaihe: 0 }); c.restore();
    }
    const xh = lerp(xb - 80, xb, smooth(0, 0.6, m));   // fermaatti_002: hän astuu pyörältä ja jää seisomaan sen viereen
    K.hahmo(c, { x: xh, y: YT, korkeus: h, suunta: 1, asento, tuuli: -w(0), tuuliHelma: -w(0.55), tuuliTukka: -w(0.2) });
    // sora ropisee ensimmäisestä polkaisusta
    const u = (t - V.a3.t) / SORA;
    if (u > 0 && u < 1) {
      c.fillStyle = P.sora;
      for (let i = 0; i < 18; i++) {
        const hv = hash(i * 3.1), hx = hash(i * 7.7), v = u * (0.6 + 0.4 * hv);
        const x = xb - 1.78 * h / 7.5 - 30 * v * (1 + hx), y = YT - 40 * hv * 4 * v * (1 - v) + 4;
        c.fillRect(x - 2, y - 2, 3 + 2 * hash(i), 3 + 2 * hash(i + 1));
      }
    }
  });

  // etupenger ja etujärvi: metsässä aluskasvillisuus peittää etujärven
  K.taso(0.92, (c) => {
    const [x0v, x1v] = nakyva(0.92, 200), yb = yS(0.92);
    c.fillStyle = P.ruoho; c.fillRect(x0v, yb - 6, x1v - x0v, 30);
    c.fillStyle = P.ruohoV; c.fillRect(x0v, yb + 22, x1v - x0v, 1200);
  });
  K.maailma(0.88, (c) => {
    const rajat = [[0.86, P.jarvi[2]], [0.62, P.jarvi[3]]];
    for (const [D, vari] of rajat) { if (!K.nakyy(D)) continue; const y = K.p3(0, 0, D)[1]; c.fillStyle = vari; c.fillRect(-2000, y, 6000, 4000); }
    for (let i = 0; i < 24; i++) {
      const D = lerp(0.84, 0.45, i / 24);
      if (!K.nakyy(D)) continue;
      const [, y, k] = K.p3(0, 0, D), d = D - s, jakso = 3200 * Math.max(1, d);
      for (let j = 0; j < 3; j++) {
        const hs = hash(i * 5.1 + j * 2.3), X0 = jakso * hash(i * 9.7 + j * 4.1) + vaihe * (20 + 30 * hs);
        const X = X0 + jakso * Math.round((P0 - 960 - X0) / jakso);
        const x = K.p3(X, 0, D)[0], l = (40 + 80 * hs) * k;
        c.fillStyle = j % 2 ? P.viivaTumma : P.viivaValo; c.fillRect(x - l / 2, y - 1, l, Math.max(1.2, 1.6 * k));
      }
    }
  });
  K.taso(0.8, (c) => {   // aluskasvillisuus (mustikka, katajat) metsässä
    const [x0v, x1v] = nakyva(0.8, 300), yb = yS(0.92) + 6;
    const a0 = Math.max(x0v, metsaAlku + 60), a1 = Math.min(x1v, reuna(0.8));
    if (a1 > a0) {
      // reunat loivina (ei pystysuoraa seinää): korkeus nousee 260 px:n matkalla ja laskee samoin
      const kork = (x) => smooth(a0, a0 + 260, x) * smooth(a1, a1 - 260, x);
      c.fillStyle = P.aluskasvi; c.beginPath(); c.moveTo(a0 - 40, yb + 2000); c.lineTo(a0 - 40, yb + 140);
      for (let x = a0; x <= a1; x += 30) c.lineTo(x, yb + 140 - kork(x) * (160 + 26 * hash(Math.floor(x / 30) * 1.3)));
      c.lineTo(a1 + 40, yb + 140); c.lineTo(a1 + 40, yb + 2000); c.closePath(); c.fill();
    }
  });
  // etuala äärilaajassa (fermaatti_002): harjun rinne, rantakaisla ja mäntyjen latvat peittävät etujärven alaosan
  K.taso(0.75, (c) => {
    const [x0v, x1v] = nakyva(0.75, 300), yt = 830;
    const reunaY = (x) => yt + 26 * Math.sin(x * 0.0043 + 1) + 14 * Math.sin(x * 0.011);
    c.fillStyle = P.ruohoV; c.beginPath(); c.moveTo(x0v, 3000);
    for (let x = x0v; x <= x1v; x += 40) c.lineTo(x, reunaY(x));
    c.lineTo(x1v, 3000); c.closePath(); c.fill();
    c.strokeStyle = P.ruoho; c.lineWidth = 9; c.beginPath();
    for (let x = x0v; x <= x1v; x += 40) (x === x0v ? c.moveTo(x, reunaY(x) + 3) : c.lineTo(x, reunaY(x) + 3));
    c.stroke();
    for (let i = Math.floor(x0v / 700); i <= Math.ceil(x1v / 700); i++) {
      const x = i * 700 + 200 * hash(i * 2.9 + 5);
      K.manty(c, { x, y: reunaY(x) + 330 + 100 * hash(i * 7.7), h: 340 + 90 * hash(i * 4.3), siemen: i + 300, tuuli: tuuliK(0.6) * 0.5, vari: P.manty, valoVari: P.mantyValo, runko: P.runko, valo: 0.06 });
    }
    K.kaislat(c, { x0: x0v, x1: x1v, y: yt + 70, h: 190, n: Math.round((x1v - x0v) / 28), siemen: 14, taipuma: tuuliK(0.4) * 0.6, vari: P.kaisla });
  });
  // lähirungot vilahtavat ohi
  for (const [D, vali, sd] of [[0.85, 160, 11], [0.74, 230, 17]]) K.taso(D, (c) => {
    const [x0v, x1v] = nakyva(D, 200), yb = yS(0.92) + 60;
    for (let i = Math.floor(x0v / vali); i <= Math.ceil(x1v / vali); i++) {
      const x = i * vali + vali * 0.7 * (hash(i * 2.3 + sd) - 0.5);
      if (!metsassa(x, D) || hash(i * 4.9 + sd) > 0.75) continue;
      runko(c, x, yb, 1400, 26 + 16 * hash(i * 6.1 + sd), 6 * tuuliK(0.5));
    }
  });
  K.taso(0.5, (c) => K.kaislat(c, { x0: -200, x1: 420, y: 1120, h: 240, n: 26, siemen: 4, taipuma: tuuliK(0.4) * 0.6, vari: P.kaisla }));
}

const kortti = teeKortti({
  id: 'k03', otsikko: 'Punkaharju · harjutie', paletti: P,
  valo: { kohti: [0.8, -0.45], vari: '#FFD58A', varjo: '#2E3A44', heitto: [-0.5, 0.18], reuna: 0.6, savy: 0.1 },
  horisontti: HOR, vesiraja: YT,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
