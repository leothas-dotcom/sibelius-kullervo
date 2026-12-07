// k13 "Ensilumi" – postikortti 13 (teema 7, E-duuri, wow 2). Kirjasto: visual/kortti.js.
// Sama lampi kuin K12. Aurinko murtautuu pilven alta, ensilumi alkaa sataa auringossa ja kaikki kirkastuu kerralla valkokullaksi.
// Hän seisoo hiljaa ja hengittää; valo osuu tukkaan; hän ojentaa kämmenen ja hiutale jää siihen sulamatta hetkeksi.
// Jälkeen jäänyt joutsen nousee ja sen varjo kulkee hänen kasvojensa yli. Ainoa täysin levollinen ilme koko elokuvassa.
// Käyttö: visual/index.html?kohtaus=k13
//
// ANKKURITAULUKKO (CLAUDE.md 1)
//   näkyvä asia / liike                            | cue / kanava                                   | aikavakio
//   kortti reunuksineen                             | aksentti_A_039 (kohtauksen alku)                | –
//   valo: pilven varjon reuna pakenee kaukaa lähelle,| aksentti_A_039                                  | 0.9 s (kova raja, ei välähdystä)
//     kaikki kirkastuu valkokullaksi                |                                                 |
//   kamera sisään, hidas ajo häneen                 | korkea_askel_042 (1. sisäinen cue) .. tasanne_020 | häivytys 2.2 s; integroitu orkesteri
//   lähikuva: kasvot ja kämmen                      | tasanne_020 .. fermaatti_028                    | sama integraali
//   lumisade (määrä, vauhti)                        | orkesteri_aanekkyys (jouset = maa)              | S.voima massa 1 kitka 0.8
//   hengitys (hartiat, rinta)                       | korkea (korkea kaista, puhaltimet = hän)          | S.pehmea 0.6 / 1.4
//   valo osuu tukkaan (reunavalo kasvaa)            | fermaatti_027 (pitkä korkea sävel)              | nousu 1.5 s
//   sulka leijuu alas, osuu veteen renkaaksi         | korkea_askel_042 .. fermaatti_028.alku          | heilunta = integroitu orkesteri
//   hiutaleet osuvat veteen renkaiksi (pizzicatot)   | aksentti_B_129 … B_133 + subito_f_019            | rengas 1.8 s
//   kämmen ojentuu                                  | sivuteema_b_3.alku .. tasanne_020               | smooth
//   hiutale laskeutuu kämmenelle, pysyy ehjänä       | fermaatti_028.alku .. fermaatti_028.loppu        | laskeutuminen 1.2 s
//   hiutale sulaa                                   | fermaatti_028.loppu .. aksentti_A_040            |
//   joutsenen varjo kulkee kasvojen yli              | aksentti_A_040                                  | varjo 1.1 s
//   levollinen ilme (pehmeät luomet, hymyn häive)   | koko kohtaus; hymy syvenee fermaatti_028:ssa    | smooth 2 s
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { TOIMINNOT, piirraKeho } from '../keho.js';

const HAIVYTYS = 2.2;
const HOR = 520, VR = 780;
const HK = 240, HX = 260;                       // hahmo rannalla (viitetaso), kasvot vasemmalle aurinkoa kohti
const ZOOM = { keski: 2.1, lahi: 5.4 };
const VALO = 0.9;                               // valon reunan kulku kaukaa lähelle (s)

const P = {   // paletti: valkokulta (taivas, valo), lumen valkoinen, sinertävä varjo, tumma havumetsä, vaalea ruoho
  tausta: '#2E2C30',
  taivas: ['#E9DCC0', '#F3E7CC', '#FAF0DA', '#FFF7E6'], aurinko: '#FFFBF0', kehat: ['#FBEFD2', '#F5E2B8'],
  pilvi: '#CFC6B8', pilviV: '#A9A7A8', pilviReuna: '#FFF4DC',
  metsa: '#4E4F55', metsaLumi: '#F4F0E6', harju: '#8F8C90',
  vesi: ['#FBF1DC', '#EADFC6', '#CFC8B8', '#A9ABAA', '#8F9499'], kiilto: '#FFFBF0',
  lumi: '#F6F3EC', lumiV: '#BFC6CF', ruoho: '#8A7A5C',
  kaisla: '#3E3B38', sulka: '#FFFFFF', varjoJ: 'rgba(110,125,150,0.42)',
  // harmaa tila ennen valoa (K12:n lopun sävyt)
  harmaa: { taivas: ['#7D8794', '#98A0A6', '#B3B2A8', '#C7BFA9'], vesi: ['#B9B4A3', '#99A0A3', '#7D8893', '#66717D', '#56616C'], lumi: '#B9BCBC', metsa: '#3F474F', harju: '#5E6670' },
};

function valmistele(S) {
  const ta = (id) => { const c = S.cue(id); return c.t ?? c.alku; };
  const tA = ta('aksentti_A_039'), tIn = ta('korkea_askel_042'), tT20 = S.cue('tasanne_020').alku;
  const f27 = S.cue('fermaatti_027'), f28 = S.cue('fermaatti_028'), tA40 = ta('aksentti_A_040'), tLoppu = ta('subito_f_020');
  const sb = S.teemaEsiintymat('sivuteema_b').find((e) => e.id === 'sivuteema_b_3');
  const pizz = S.cuet('aksentti_B').filter((c) => c.aika > tA && c.aika < tLoppu).map((c) => c.aika).concat([ta('subito_f_019')]);
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const et = S.voima((t) => 0.3 + A(t), { massa: 3, kitka: 1.5 });
  const G = (t) => et.paikka(t);
  const osuus = (a, b, t) => clamp((G(t) - G(a)) / Math.max(G(b) - G(a), 1e-6), 0, 1);
  const lumiV = S.voima((t) => 0.5 + A(t), { massa: 1, kitka: 0.8 });
  const vaihe = S.voima((t) => 0.1 + 0.6 * A(t), { massa: 1.5, kitka: 1 });
  const hk = S.pehmea('korkea', 0.6, 1.4), hengitys = (t) => clamp(hk(t) * 1.6, 0, 1);
  return { tA, tIn, tT20, f27, f28, tA40, tLoppu, sbA: sb ? sb.alku : tA + 4.7, pizz, G, osuus, lumiV, vaihe, hengitys };
}

// hahmon asento (puhdas t:n funktio)
function asento(V, t) {
  const kv = smooth(V.sbA, V.tT20 + 1.2, t) * (1 - 0.35 * smooth(V.f28.loppu, V.tA40 + 0.6, t));
  const a = TOIMINNOT.kammen(kv);
  const hymy = smooth(V.f28.alku, V.f28.alku + 2, t);
  const h = V.hengitys(t);
  a.olat = (a.olat || 0) + 0.06 * (h - 0.5);
  a.s2 += 2 * (h - 0.5);
  a.ilme = { kulmaSisa: -0.05, kulmaUlko: 0.05, kulmaKurtistus: 0, luomiAukko: lerp(0.42, 0.34, kv), alaluomiJannitys: 0.2, katseX: 0.1,
    katseY: lerp(0.05, 0.6, kv), suuKaari: 0.08 + 0.16 * hymy, suuAukko: 0.04, poskiJannitys: 0.1 * hymy };
  return a;
}
let MITTA = null;
function luut(V, t) {   // kämmenen ja suun kohta (viitetason kuvakoordinaatit): piirretään pieneen kanvakseen näkymättä
  MITTA = MITTA || new OffscreenCanvas(4, 4).getContext('2d');
  MITTA.setTransform(1, 0, 0, 1, -5000, -5000);
  return piirraKeho(MITTA, { x: 960 + HX, y: VR, korkeus: HK, suunta: -1, asento: asento(V, t) });
}

function kamera(t, S, V) {
  const k = luut(V, t), suu = k.suuKuva || [960 + HX, VR - HK * 0.85], kam = k.otteet ? k.otteet.E : suu;
  const lz = (a, b, e) => Math.exp(lerp(Math.log(a), Math.log(b), e));
  const e1 = smooth(0, 1, V.osuus(V.tIn, V.tT20, t));
  const keski = [960 + HX - 60, VR - HK * 0.55];
  let zoom = lz(1, ZOOM.keski, e1), x = lerp(960, keski[0], e1), y = lerp(540, keski[1], e1);
  if (t > V.tT20) {
    const e = smooth(0, 1, V.osuus(V.tT20, V.f28.alku, t)), tx = (suu[0] + kam[0]) / 2 - 20, ty = (suu[1] + kam[1]) / 2 - 10;
    zoom = lz(ZOOM.keski, ZOOM.lahi, e); x = lerp(keski[0], tx, e); y = lerp(keski[1], ty, e);
    if (t > V.f28.alku) zoom = ZOOM.lahi * (1 + 0.05 * V.osuus(V.f28.alku, V.tLoppu, t));
  }
  const kehys = 1 - smooth(V.tIn, V.tIn + HAIVYTYS, t);
  return { x, y, zoom, kehys };
}

const mixV = (a, b, k) => {
  if (k <= 0) return a; if (k >= 1) return b;
  const h = (s) => [1, 3, 5].map((i) => parseInt(s.slice(i, i + 2), 16)), A = h(a), B = h(b);
  return '#' + A.map((v, i) => Math.round(lerp(v, B[i], k)).toString(16).padStart(2, '0')).join('');
};

function piirra(K, t, S, V) {
  const lv = V.lumiV.paikka(t), vaihe = V.vaihe.paikka(t);
  const yS = (D) => K.horisontti + (K.vesiraja - K.horisontti) / D;
  // valo (aksentti_A_039): pilven varjon reuna pakenee kaukaa lähelle; syvyydellä D valo syttyy, kun reuna ohittaa sen
  const u = t - V.tA, reuna = u < 0 ? 1e9 : u >= VALO ? 0 : 60 * Math.pow(1 - u / VALO, 3) + 0.2 * (1 - u / VALO);
  const lit = (D) => (D >= reuna ? 1 : 0);
  const aurinko = [430, 400];

  K.taso(100, (c) => {
    const l = lit(100), T = P.taivas.map((v, i) => mixV(P.harmaa.taivas[i], v, l));
    K.taivas(c, { kaistat: [{ y: 0, vari: T[0] }, { y: 190, vari: T[1] }, { y: 330, vari: T[2] }, { y: 440, vari: T[3] }] });
  });
  K.taso(80, (c) => {
    if (!lit(80)) return;
    K.kiekko(c, { x: aurinko[0], y: aurinko[1], r: 46, vari: P.aurinko, kehat: [{ r: 2.2, vari: P.kehat[0] }, { r: 3.6, vari: P.kehat[1] }] });
  });
  // pilvipankki, jonka alta aurinko murtautuu: alareuna hehkuu
  const pilviY = (x) => 300 + 40 * Math.sin(x * 0.004) + 30 * Math.sin(x * 0.011 + 1) - (x < 900 ? 40 * smooth(900, 300, x) : 0);
  K.taso(70, (c) => {
    const l = lit(70);
    c.fillStyle = mixV('#8A929B', P.pilvi, l); c.beginPath(); c.moveTo(-1500, -200); c.lineTo(3500, -200); c.lineTo(3500, 250);
    for (let x = 3500; x >= -1500; x -= 60) c.lineTo(x, pilviY(x));
    c.closePath(); c.fill();
    if (l) { c.strokeStyle = P.pilviReuna; c.lineWidth = 7; c.beginPath(); for (let x = -1500; x <= 1500; x += 60) (x === -1500 ? c.moveTo(x, pilviY(x)) : c.lineTo(x, pilviY(x))); c.stroke(); }
    for (const [x, y, l2, k, s] of [[1500, 120, 900, 50, 2], [2300, 200, 700, 40, 5]]) K.pilvi(c, { x, y, l: l2, k, siemen: s, vari: mixV('#9AA0A6', P.pilvi, l), varjo: mixV('#7E8790', P.pilviV, l) });
  });
  // lampi peilinä
  K.maailma(50, (c) => {
    const rajat = [[60, 0], [4.5, 1], [2.6, 2], [1.6, 3], [1.2, 4]];
    for (const [D, i] of rajat) { const y = D > 50 ? K.p3(0, 0, 1e4)[1] : K.p3(0, 0, D)[1]; c.fillStyle = mixV(P.harmaa.vesi[i], P.vesi[i], lit(D)); c.fillRect(-4000, y, 12000, 5000); }
    // vastarannan heijastus (peili) ja auringon kiiltopylväs
    const y6 = K.p3(0, 0, 6)[1], k6 = K.p3(0, 0, 6)[2];
    c.fillStyle = lit(6) ? 'rgba(90,88,96,0.35)' : 'rgba(40,48,56,0.3)'; c.beginPath(); c.moveTo(-4000, y6);
    for (let X = -12000; X <= 20000; X += 300) { const x = K.p3(X, 0, 6)[0]; c.lineTo(x, y6 + (52 + 14 * Math.sin(X * 0.002)) * k6 * 0.9); }
    c.lineTo(8000, y6); c.closePath(); c.fill();
    if (lit(5)) {
      const sx = K.nakyma(aurinko[0], aurinko[1], 80)[0];
      for (let i = 0; i < 40; i++) {
        const D = 1 / (0.17 + 0.7 * ((i + 0.5) / 40) ** 1.2); if (!K.nakyy(D)) continue;
        const [, y, k] = K.p3(0, 0, D), pak = Math.max(1.1, 1.8 * k), hw = (28 + 40 / D) * Math.min(k, 3) * 0.5;
        for (let j = 0; j < 2; j++) { const hs = hash(i * 13.3 + j * 5.9); c.fillStyle = P.kiilto; const x = sx + (hs - 0.5) * 2 * hw + Math.sin(vaihe * (0.5 + hs) + i) * hw * 0.15; c.fillRect(x - hw * 0.25, y - pak * 0.6, hw * 0.5, pak * 1.2); }
      }
    }
    // hiutaleet ja sulka osuvat veteen: renkaat (pizzicatot)
    const rengas = (X, D, tt, koko) => {
      const v = (t - tt) / 1.8; if (v <= 0 || v >= 1 || !K.nakyy(D)) return;
      const [x, y, k] = K.p3(X, 0, D), r = koko * k * (0.2 + v);
      c.strokeStyle = lit(D) ? 'rgba(255,250,236,' + (0.9 * (1 - v)).toFixed(3) + ')' : 'rgba(220,226,230,0.5)'; c.lineWidth = Math.max(0.8, 2 * k * (1 - v));
      c.beginPath(); c.ellipse(x, y, r, r * 0.13 * (1.6 / D), 0, 0, 2 * Math.PI); c.stroke();
    };
    V.pizz.forEach((tt, i) => { rengas(-500 + 1400 * hash(i * 3.3), 1.4 + 1.5 * hash(i * 7.7), tt, 70); rengas(-200 + 1200 * hash(i * 5.1), 1.6 + 1.2 * hash(i * 2.2), tt + 0.12, 45); });
    rengas(-80, 1.5, V.f28.alku, 60);   // sulka
  });
  // vastaranta: lumen peittämä havumetsä (metsanreuna rajataan horisonttiin, ettei täyttö peitä lampea)
  K.taso(7, (c) => K.vaara(c, { x0: -2500, x1: 5000, y: yS(7) + 2, h: 70, siemen: 4, vari: mixV(P.harmaa.harju, P.harju, lit(7)), valoVari: mixV(P.harmaa.harju, P.metsaLumi, lit(7)), valo: 3, alas: 2 }));
  K.taso(6, (c) => (c.beginPath(), c.rect(-9e3, -9e3, 3e4, 9e3 + yS(6) + 2), c.clip(),
    K.metsanreuna(c, { x0: -2500, x1: 5000, y: yS(6) + 2, h: 64, siemen: 9, vari: mixV(P.harmaa.metsa, P.metsa, lit(6)), valoVari: mixV(P.harmaa.metsa, P.metsaLumi, lit(6)), valo: 4, tiheys: 1.3 })));
  // lumi
  const lumi = (c, D, n, koko, siemen) => K.lumi(c, { t: lv, n, siemen, tuuli: 0.15, nopeus: 26 / D, koko, x0: -900, x1: 2900, y0: -300, y1: 1300, vari: lit(D) ? P.lumi : '#D7DBDC' });
  K.taso(4, (c) => lumi(c, 4, 260, 1.4, 3));
  // ranta: lumen peittämä ruohokaista
  K.maailma(1.1, (c) => {
    const l = lit(1.1);
    const a = K.p3(0, 0, 1.14)[1]; c.fillStyle = mixV('#8E9294', P.lumiV, l); c.fillRect(-4000, a, 12000, 3000);
    const b = K.p3(0, 0, 1.06)[1]; c.fillStyle = mixV(P.harmaa.lumi, P.lumi, l); c.fillRect(-4000, b, 12000, 3000);
    c.strokeStyle = P.ruoho; c.lineWidth = 1.3; c.beginPath();
    for (let i = 0; i < 90; i++) { const X = -1600 + 4000 * hash(i * 2.3), D = 1.03 + 0.12 * hash(i * 5.1); if (!K.nakyy(D)) continue; const [x, y, k] = K.p3(X, 0, D), h = (10 + 14 * hash(i)) * k; c.moveTo(x, y); c.lineTo(x + 2 * k, y - h); }
    c.stroke();
  });
  // sulka leijuu alas (korkea_askel_042 .. fermaatti_028.alku), heiluu jousten mukana
  K.taso(1.5, (c) => {
    const t0 = V.tIn, t1 = V.f28.alku, e = clamp((t - t0) / (t1 - t0), 0, 1);
    if (t < t0 || t > t1 + 0.6) return;
    const yW = yS(1.5), x = 880 + 70 * Math.sin(vaihe * 1.7), y = lerp(-60, yW - 4, e), a = 0.5 * Math.sin(vaihe * 1.7 + 1.2);
    c.save(); c.translate(x, y); c.rotate(a); c.fillStyle = P.sulka; c.beginPath(); c.moveTo(0, -16); c.quadraticCurveTo(9, -4, 2, 14); c.lineTo(-1, 14); c.quadraticCurveTo(-7, -2, 0, -16); c.fill();
    c.strokeStyle = '#D8D4CA'; c.lineWidth = 0.8; c.beginPath(); c.moveTo(0, -14); c.lineTo(0.5, 16); c.stroke(); c.restore();
  });

  // Kullervo rannalla
  K.taso(1, (c) => {
    const l = lit(1);
    K.valo.reuna = lerp(0.35, 1.0, l * smooth(V.f27.alku + 0.5, V.f27.alku + 2.0, t));
    K.valo.savy = lerp(0.05, 0.2, l);
    K.valo.vari = l ? '#FFE9C2' : '#C9CDD0';
    const hArgs = { x: 960 + HX, y: VR, korkeus: HK, suunta: -1, asento: asento(V, t), tuuli: 0.08, tuuliHelma: 0.05, tuuliTukka: 0.1, varjoAlfa: l ? 0.4 : 0.15, varjoPituus: l ? 1 : 0.2 };
    K.hahmo(c, hArgs);
    // hiutale kämmenellä
    const k = luut(V, t);
    if (k.otteet && t > V.f28.alku - 1.2 && t < V.tA40 + 0.8) {
      const [px, py] = k.otteet.E, d = clamp((t - (V.f28.alku - 1.2)) / 1.2, 0, 1), sulaa = 1 - smooth(V.f28.loppu, V.tA40 + 0.6, t);
      const x = px - 2 + 30 * (1 - d) * Math.sin(vaihe * 2), y = py - 6 - 80 * (1 - d), r = 3.2 * sulaa;
      if (r > 0.1) {
        c.save(); c.translate(x, y); c.rotate(0.3 + 0.4 * (1 - d)); c.strokeStyle = '#FFFFFF'; c.lineWidth = 0.7; c.lineCap = 'round'; c.beginPath();
        for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; c.moveTo(0, 0); c.lineTo(Math.cos(a) * r, Math.sin(a) * r); const m = 0.55 * r; c.moveTo(Math.cos(a) * m, Math.sin(a) * m); c.lineTo(Math.cos(a + 0.5) * m * 1.25, Math.sin(a + 0.5) * m * 1.25); }
        c.stroke(); c.restore();
      }
    }
    // joutsenen varjo (aksentti_A_040): ylhäältä nähty lentävä joutsen (kaula, siivet, pyrstö) liukuu pehmeänä varjona lumen ja kasvojen yli
    const vu = t - V.tA40;
    const joutsenVarjo = (c2, w) => {   // kulkee oikealta vasemmalle, nokka vasemmalle; siivet lyövät hitaasti
      const sl = 0.55 + 0.45 * Math.sin(vu * 5.5), wing = (sgn) => {
        c2.beginPath(); c2.moveTo(14, 0);
        c2.quadraticCurveTo(10, sgn * 40 * sl, -6, sgn * 92 * sl); c2.lineTo(-16, sgn * 86 * sl); c2.lineTo(-14, sgn * 74 * sl); c2.lineTo(-26, sgn * 70 * sl);
        c2.lineTo(-22, sgn * 52 * sl); c2.lineTo(-36, sgn * 44 * sl); c2.quadraticCurveTo(-30, sgn * 16, -34, 0); c2.closePath(); c2.fill();
      };
      c2.beginPath(); c2.ellipse(0, 0, 44 + w, 13 + w, 0, 0, 2 * Math.PI); c2.fill();
      wing(1); wing(-1);
      c2.beginPath(); c2.moveTo(40, -3); c2.lineTo(64, 0); c2.lineTo(40, 3); c2.fill();   // pyrstö
      c2.lineCap = 'round'; c2.lineJoin = 'round'; c2.lineWidth = 8 + w;
      c2.beginPath(); c2.moveTo(-40, 0); c2.bezierCurveTo(-70, -6, -92, 6, -118, 0); c2.stroke();   // kaula
      c2.beginPath(); c2.ellipse(-122, 0, 10 + w, 6 + w, 0, 0, 2 * Math.PI); c2.fill();
      c2.beginPath(); c2.moveTo(-130, -3); c2.lineTo(-146, 0); c2.lineTo(-130, 3); c2.fill();   // nokka
    };
    const SAVY = 'rgba(78,92,122,0.40)';   // litteä yksi sävy, ei sumennusta
    if (vu > -0.8 && vu < 0.9 && k.suuKuva) {
      const [sx, sy] = k.suuKuva, en = 1 - smooth(0.45, 0.9, vu), ea = smooth(-0.8, -0.45, vu), a = en * ea;
      const x = sx + 620 * (-vu / 0.6);   // iso varjo: siipi pyyhkii koko pään ja hartioiden yli
      // hahmon pintaan: source-atop piirtää vain tämän tason jo piirrettyihin pikseleihin (hän on tason ainoa sisältö), ei ilmaan
      // hahmo piirretään uudelleen apukankaalle, varjo leikataan sen pikseleihin (source-atop), tulos kankaalle: ei varjoa ilmassa
      const oc = (V.oc = V.oc || new OffscreenCanvas(c.canvas.width, c.canvas.height)), o = oc.getContext('2d');
      o.setTransform(1, 0, 0, 1, 0, 0); o.clearRect(0, 0, oc.width, oc.height); o.setTransform(c.getTransform());
      K.hahmo(o, hArgs);
      o.save(); o.globalCompositeOperation = 'source-atop'; o.globalAlpha = a; o.fillStyle = o.strokeStyle = SAVY;
      o.translate(x, sy + 60 + 10 * vu); o.scale(3.2, 3.2); joutsenVarjo(o, 0); o.restore();
      c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.drawImage(oc, 0, 0); c.restore();
      // maahan (lumi): litteä varjo hänen jalkojensa juuressa, hahmon alle, vain vesirajan alapuolelle
      c.save(); c.globalCompositeOperation = 'destination-over'; c.globalAlpha = 0.9 * a; c.fillStyle = c.strokeStyle = SAVY;
      c.beginPath(); c.rect(-3000, VR - 2, 8000, 400); c.clip();
      c.translate(x + 20, VR + 6); c.scale(0.9, 0.9 * 0.12); joutsenVarjo(c, 0); c.restore();
    }
  });
  // lähilumi ja etualan kaislat (tumma kehysmassa oikeassa alakulmassa)
  K.taso(0.8, (c) => lumi(c, 0.8, 160, 2.4, 7));
  K.taso(0.45, (c) => {
    K.kaislat(c, { x0: 1500, x1: 2300, y: 1200, h: 420, n: 30, siemen: 6, taipuma: 0.1 * Math.sin(vaihe * 0.5), vari: P.kaisla });
    K.kaislat(c, { x0: -300, x1: 200, y: 1200, h: 300, n: 18, siemen: 11, taipuma: 0.1 * Math.sin(vaihe * 0.5 + 1), vari: P.kaisla });
    lumi(c, 0.45, 50, 4, 11);
  });
}

const kortti = teeKortti({
  id: 'k13', otsikko: 'Ensilumi', paletti: P,
  valo: { kohti: [-0.9, -0.3], vari: '#FFE9C2', varjo: '#6F7C90', heitto: [0.7, 0.08], reuna: 0.5, savy: 0.18 },
  horisontti: HOR, vesiraja: VR,
  valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
