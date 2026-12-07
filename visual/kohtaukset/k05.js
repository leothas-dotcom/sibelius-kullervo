// k05 "Savusauna · elokuun ilta" – postikortti 5 (sivuteema, Kullervon oma hiljainen laulu). Kirjasto: visual/kortti.js.
// Rakennin teeSauna(M) palvelee myös k16:ta (sama rajaus talvella). Käyttö: visual/index.html?kohtaus=k05
//
// ANKKURITAULUKKO (CLAUDE.md 1)
//   näkyvä asia / liike                        | cue / kanava                                   | aikavakio
//   kortti reunuksineen, sitten sisään         | cresc_aalto_009 (ensimmäinen sisäinen cue)      | häivytys 2.2 s
//   kamera kaislojen ohi lähikuvaan            | cresc_aalto_009 .. dim_aalto_008               | eteneminen = integroitu orkesteri_aanekkyys
//   kamera lähes paikallaan lähikuvassa        | dim_aalto_008 .. t03                           |   (S.voima massa 3 kitka 1.5), +3 %
//   keinahdus eteen (joka kerta samoin)        | fermaatti_003..006 (S.ennakoi, huippu cuessa)  | ennen 0.7 s, jälkeen 1.4 s, kosini
//   suun aukko = laulu                         | kanava keski (S.pehmea 0.08/0.3)               | katkeaa subito_p_001:ssä
//   hengitys (rinta nousee)                    | kanava keski                                   | S.pehmea 0.15/0.5
//   savu piipusta suoraan ylös                 | orkesteri_aanekkyys voimana (S.voima)          | massa 2, kitka 1.5
//   löylypilvi saunan ovesta lammen ylle       | subito_f_001, subito_f_002                     | kasvu tau 0.45 s, häipyy 2.5..5 s
//   pisara putoaa hiuksista / varpaista        | pizz_ehdokas (cuet) -> rengas vedessä          | pisara 0.35 s ennen cueta, rengas 1.8 s
//   vesi, kaislat, aurinkosilta liikkuvat      | orkesteri_aanekkyys (voima / taso)             | S.voima massa 1.5 kitka 1; kaislat jousi
//   hän vaikenee ja kuuntelee                  | subito_p_001                                   | suu sulkeutuu 0.4 s
//   silmät kiinni lopussa                      | fermaatti_006 (viimeinen, 8 s)                 | 0.8 s sisään, 2 s sulkeutuminen
//   (talvi/k16) höyry: yksi puuska per lause   | fermaatit rajaavat lauseet; kanava keski       | puuska 2.6 s, syntyy vain kun keski > 0.25
//   (talvi/k16) savu ja ikkunan valo           | ritardando_007                                 | savu +0..4 s, valo +2..6 s
//   (talvi/k16) lopussa taakse laajaksi        | tasanne_028 .. loppu                           | integroitu eteneminen
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT, piirraKeho } from '../keho.js';

const HOR = 500;
const FIG = { x: 700, h: 300 };
const H = FIG.h / 7.5;                 // pään mitta (px)
const SUB = 22;                        // kesällä jalat näin syvällä vedessä
const YF = 722;                        // jalkojen y (sama molemmilla vuodenajoilla)
const DECK = YF - 1.55 * H;            // laiturin kannen yläpinta (istuinkorkeus)
const ZOOM_LAHI = (0.27 * 1080) / H;   // pää (hiuksineen) n. 40 % kuvan korkeudesta
const AURINKO = [1150, 482];
const SAUNA = { x: 1440, w: 300, h: 140, D: 3.2 };

export const PALETIT = {
  kesa: {
    tausta: '#1E2F2E',
    taivas: ['#86B0A6', '#C3D5B2', '#EBDFB4'], aurinko: '#FFF1C8', kehat: ['#F7E8B8', '#EBD79C'],
    pilvi: '#E9DDB8', pilviV: '#A9C0A8',
    vesi: ['#E0D7A4', '#A3B898', '#6F9E8E', '#487F79', '#31636A'], vesiValo: 'rgba(255,244,205,0.55)', vesiTumma: 'rgba(24,60,64,0.30)', etu: 'rgba(36,88,96,0.55)',
    metsa2: '#5E8B70', metsa2V: '#CBD8A2', metsa: '#2F5B4B', metsaV: '#B8CC8C', ranta: '#5F8F5C', rantaV: '#B7C97C',
    sauna: '#9A9B93', saunaV: '#656B66', katto: '#3A4140', kattoV: '#7D837D', ovi: '#232A29', ikkuna: '#2C3836', lasiLamin: '#2C3836',
    savu: '#EEEBDD', savuV: '#BAC2B2', kansi: '#B79C6C', kansiV: '#7C6B4B', sivu: '#5A4A3A', tolppa: '#3F3326',
    manty: '#22403A', koivu: '#F2EBDC', koivuV: '#BBB4A2', laikku: '#2A2E2C', lehti: '#4F6B3E', lehtiValo: '#A6B563',
    kaisla: '#243B34', kaisla2: '#3F5A44', rengas: 'rgba(250,244,214,0.85)', pisara: '#F4F0D8',
  },
  talvi: {
    tausta: '#20303E',
    taivas: ['#A9BCCF', '#CFDAE5', '#EFEDE6'], aurinko: '#FFF6E0', kehat: ['#F6F0E2', '#E9E8E2'],
    pilvi: '#E4E9EE', pilviV: '#A9BACB',
    vesi: ['#EFF2F2', '#D2DEE6', '#B1C4D3', '#93AABF', '#7A92AC'], vesiValo: 'rgba(255,255,255,0.65)', vesiTumma: 'rgba(60,84,112,0.30)', etu: 'rgba(0,0,0,0)',
    metsa2: '#5B7285', metsa2V: '#DDE6EC', metsa: '#2E4456', metsaV: '#C8D6DF', ranta: '#EAF0F3', rantaV: '#FFFFFF',
    sauna: '#8F959C', saunaV: '#5E666F', katto: '#F3F6F7', kattoV: '#AFC0CC', ovi: '#222B33', ikkuna: '#232C36', lasiLamin: '#232C36',
    savu: '#E9EEF2', savuV: '#B9C6D2', kansi: '#6E5C49', kansiV: '#43372C', sivu: '#3F362D', tolppa: '#2D241C',
    manty: '#243A48', koivu: '#EFEAE0', koivuV: '#B4B9BD', laikku: '#2A2E33', lehti: '#E9EEF2', lehtiValo: '#FFFFFF',
    kaisla: '#2A3947', kaisla2: '#41566A', rengas: 'rgba(255,255,255,0.8)', pisara: '#FFFFFF',
    avanto: '#141C27', avantoV: '#2B3A4F', lumi: '#F6F9FA', lumiV: '#C7D5DF', tikas: '#C9D0D4',
  },
};

export function teeSauna(M) {
  const W = !!M.talvi, P = M.paletti, VR = M.vesiraja;
  const yS = (D) => HOR + (VR - HOR) / D;

  function valmistele(S) {
    const aika = (id) => { const c = S.cue(id); return c ? c.t : S.aikaAnkkurista(id); };
    const t0 = aika(M.alku), t1 = aika(M.loppu);
    const tIn = S.cue(M.sisaan).t, tLahi = S.cue(M.lahi).t;
    const A = (t) => S.kanava('orkesteri_aanekkyys', t);
    const eteneminen = S.voima((t) => 0.3 + A(t), { massa: 3, kitka: 1.5 });
    const F = (t) => eteneminen.paikka(t);
    const osuus = (a, b, t) => clamp((F(t) - F(a)) / Math.max(F(b) - F(a), 1e-6), 0, 1);
    const fermaatit = S.cuet('fermaatti').filter((c) => c.t >= t0 && c.t <= t1);
    const lauseet = []; let a = tIn;
    for (const f of fermaatit) { if (f.t > a + 0.5) lauseet.push([a, f.t]); a = f.t + (f.kesto || 1); }
    lauseet.push([a, t1]);
    const keski = S.pehmea('keski', 0.08, 0.3);
    const V = {
      t0, t1, tIn, tLahi, A, F, osuus, lauseet,
      vaihe: S.voima((t) => 0.15 + A(t), { massa: 1.5, kitka: 1 }),
      taso: S.pehmea('orkesteri_aanekkyys', 0.6, 2.5),
      tuuliV: S.voima((t) => A(t) - 0.5, { massa: 2, kitka: 1.5, jousi: 1 }),
      savu: S.voima((t) => 0.25 + A(t), { massa: 2, kitka: 1.5 }),
      keski, hengitys: S.pehmea('keski', 0.15, 0.5),
      keinu: (t) => S.ennakoi('cue:fermaatti', t, { ennen: 0.7, jalkeen: 1.4, muoto: 'kosini' }),
      pizz: S.cuet('pizz_ehdokas').filter((c) => c.t >= t0 && c.t <= t1),
      loylyt: W ? [] : ['subito_f_001', 'subito_f_002'].map((id) => S.cue(id)),
      tVaikenee: W ? null : S.cue('subito_p_001').t,
      tSilmat: W ? null : S.cue('fermaatti_006').t,
      tLopputaakse: W ? S.cue('tasanne_028').t : null,
      tSytty: W ? S.cue('ritardando_007').t : null,
    };
    return V;
  }

  function asento(t, V) {
    const k = V.keinu(t), h = V.hengitys(t);
    const b = ASENNOT.laulaa;
    const lauluTaso = clamp((V.keski(t) - 0.15) / 0.5, 0, 1) * (V.tVaikenee ? 1 - smooth(V.tVaikenee, V.tVaikenee + 0.4, t) : 1);
    const silmat = V.tSilmat ? 1 - smooth(V.tSilmat + 0.8, V.tSilmat + 2.8, t) : 1;
    const ilme = { ...b.ilme, suuAukko: 0.04 + 0.38 * lauluTaso, luomiAukko: 0.3 * silmat + 0.02 };
    return { ...b, istuinLaji: 'ei', ilme, talvi: W ? 1 : 0,
      s1: b.s1 + 9 * k + 0.6 * h, s2: b.s2 + 12 * k + 1.2 * h, kaula: b.kaula + 10 * k, paa: b.paa + 11 * k, ly: b.ly - 0.04 * h };
  }
  let suuRest = null;
  function suuPaikka(ase) {
    if (suuRest) return suuRest;
    const cv = new OffscreenCanvas(64, 64);
    const k = piirraKeho(cv.getContext('2d'), { x: 0, y: 0, korkeus: FIG.h, suunta: 1, asento: ase });
    suuRest = k.suuKuva || [H * 0.9, -H * 4.3];
    return suuRest;
  }

  function kamera(t, S, V) {
    const P1 = [FIG.x + 4, YF - 4.45 * H], Pw = [1130, 540], Zw = 1.9;
    const e1 = smooth(0, 1, V.osuus(V.tIn, V.tLahi, t));
    const e2 = V.osuus(V.tLahi, V.t1, t);
    let zoom = Math.exp(lerp(0, Math.log(ZOOM_LAHI), e1)), x = lerp(960, P1[0], e1), y = lerp(540, P1[1], e1);
    if (t > V.tLahi) zoom = ZOOM_LAHI * (1 + 0.03 * e2);
    if (W && t > V.tLopputaakse) {
      const e3 = smooth(0, 1, V.osuus(V.tLopputaakse, V.t1, t));
      zoom = Math.exp(lerp(Math.log(ZOOM_LAHI * 1.03), Math.log(Zw), e3)); x = lerp(P1[0], Pw[0], e3); y = lerp(P1[1], Pw[1], e3);
    }
    return { x, y, zoom, kehys: 1 - smooth(V.tIn, V.tIn + 2.2, t) };
  }

  function sauna(c, K, t, V, o) {
    const { x, w, h } = SAUNA, yb = o.yb;
    // heijastus
    c.save(); c.globalAlpha = 0.22; c.fillStyle = P.saunaV; c.fillRect(x - w / 2, yb + 2, w, h * 0.5); c.restore();
    // seinä (varjopuoli vasemmalla: aurinko oikealla), ovi, ikkuna
    c.fillStyle = P.sauna; c.fillRect(x - w / 2, yb - h, w, h);
    c.fillStyle = P.saunaV; c.fillRect(x - w / 2, yb - h, w * 0.18, h);
    c.fillStyle = P.saunaV; for (let i = 1; i < 6; i++) c.fillRect(x - w / 2, yb - h + i * h / 6, w, 2);
    c.fillStyle = P.ovi; c.fillRect(o.ovi[0] - 17, yb - 78, 34, 78);
    const lamp = o.lamp ?? 0;
    c.fillStyle = lamp > 0 ? `rgb(${Math.round(lerp(35, 242, lamp))},${Math.round(lerp(44, 179, lamp))},${Math.round(lerp(54, 90, lamp))})` : P.ikkuna;
    c.fillRect(x + w * 0.16, yb - 98, 46, 36);
    if (lamp > 0) { c.save(); c.globalAlpha = 0.28 * lamp; c.fillStyle = '#F2B35A'; c.beginPath(); c.ellipse(x + w * 0.16 + 23, yb - 80, 60, 46, 0, 0, 7); c.fill(); c.restore(); }
    c.fillStyle = P.sauna; c.fillRect(x + w * 0.16 + 21, yb - 98, 4, 36); c.fillRect(x + w * 0.16, yb - 82, 46, 3);
    // katto
    c.fillStyle = P.katto; c.beginPath(); c.moveTo(x - w / 2 - 14, yb - h + 4); c.lineTo(x - w * 0.18, yb - h - 46); c.lineTo(x + w * 0.18, yb - h - 46); c.lineTo(x + w / 2 + 14, yb - h + 4); c.closePath(); c.fill();
    c.fillStyle = P.kattoV; c.beginPath(); c.moveTo(x + w * 0.18, yb - h - 46); c.lineTo(x + w / 2 + 14, yb - h + 4); c.lineTo(x + w * 0.3, yb - h + 4); c.lineTo(x + w * 0.1, yb - h - 46); c.closePath(); c.fill();
    // piippu
    c.fillStyle = P.saunaV; c.fillRect(x + w * 0.02, yb - h - 90, 22, 56);
    c.fillStyle = P.katto; c.fillRect(x + w * 0.02 - 3, yb - h - 94, 28, 7);
    return [x + w * 0.02 + 11, yb - h - 96];
  }

  function savuLiike(c, K, t, V, [sx, sy], maara, vari, varjoVari) {
    const ph = V.savu.paikka(t), n = 16;
    for (let i = 0; i < n; i++) {
      const u = (((ph * 0.16 + i / n) % 1) + 1) % 1;                     // 0 piipussa .. 1 ylhäällä
      const y = sy - 230 * u, x = sx + 9 * Math.sin(u * 5 + i * 2.1) + 16 * u * V.tuuliV.paikka(t) * 0.05;
      const r = 6 + 24 * Math.sqrt(u), a = maara * Math.min(1, u * 7) * (1 - smooth(0.55, 1, u));
      if (a < 0.01) continue;
      c.globalAlpha = a; c.fillStyle = varjoVari; c.beginPath(); c.ellipse(x + 2, y + 3, r, r * 0.9, 0, 0, 7); c.fill();
      c.fillStyle = vari; c.beginPath(); c.ellipse(x - 1, y, r * 0.95, r * 0.85, 0, 0, 7); c.fill();
    }
    c.globalAlpha = 1;
  }

  function piirra(K, t, S, V) {
    const tuuliK = (viive) => clamp(0.15 + 1.1 * V.tuuliV.paikka(t - viive), -1, 1);
    const vaihe = V.vaihe.paikka(t), amp = clamp((V.taso(t) - 0.4) / 0.4, 0, 1);
    const sIn = P.sauna;

    // taivas, aurinko, pilvet
    K.taso(40, (c) => {
      K.taivas(c, { kaistat: [{ y: 0, vari: P.taivas[0] }, { y: 250, vari: P.taivas[1] }, { y: 400, vari: P.taivas[2] }] });
      K.pilvi(c, { x: 1500, y: 170, l: 520, k: 40, siemen: 3, vari: P.pilvi, varjo: P.pilviV });
      K.pilvi(c, { x: 320, y: 230, l: 380, k: 28, siemen: 9, vari: P.pilvi, varjo: P.pilviV });
    });
    K.taso(30, (c) => K.kiekko(c, { x: AURINKO[0], y: AURINKO[1], r: 34, vari: P.aurinko, kehat: [{ r: 1.9, vari: P.kehat[0] }, { r: 3.0, vari: P.kehat[1] }] }));

    // lampi / jää (maailma): kaistat + heijastusviivat + auringon kiiltopylväs
    K.maailma(9, (c) => {
      const rajat = [[60, P.vesi[0]], [2.4, P.vesi[1]], [1.35, P.vesi[2]], [0.75, P.vesi[3]], [0.42, P.vesi[4]]];
      for (const [D, vari] of rajat) { const y = D > 50 ? K.p3(0, 0, 1e4)[1] : K.p3(0, 0, D)[1]; c.fillStyle = vari; c.fillRect(-2000, y, 6000, 4000); }
      const sx = K.nakyma(AURINKO[0], AURINKO[1], 30)[0];
      for (let i = 0; i < 60; i++) {
        const D = 1 / (0.12 + 3.6 * ((i + 0.5) / 60) ** 1.25);
        if (!K.nakyy(D)) continue;
        const [, y, k] = K.p3(0, 0, D), pak = Math.max(1.2, 2.2 * k);
        for (let j = 0; j < 3; j++) {
          const hs = hash(i * 7.1 + j * 3.3);
          let X = -1400 + 2800 * hash(i * 3.7 + j * 11.1) + vaihe * (W ? 3 : 18 + 24 * hs) * (j % 2 ? 1 : -0.6);
          X = ((X + 1400) % 2800 + 2800) % 2800 - 1400;
          const x = K.p3(X, 0, D)[0], l = (40 + 90 * hs) * (0.55 + 0.6 * amp) * k;
          c.fillStyle = j % 2 ? P.vesiTumma : P.vesiValo; c.fillRect(x - l / 2, y - pak / 2, l, pak);
        }
        const hw = (24 + 36 / D) * Math.min(k, 3) * 0.6;
        for (let j = 0; j < 2; j++) {
          const hs = hash(i * 13.3 + j * 5.9), x = sx + (hs - 0.5) * 2 * hw + Math.sin(vaihe * (0.6 + hs) + i) * hw * 0.2;
          const l = hw * (0.3 + 0.5 * hash(i * 3 + j)) * (0.7 + 0.5 * amp);
          c.fillStyle = P.aurinko; c.globalAlpha = W ? 0.5 : 0.8; c.fillRect(x - l / 2, y - pak * 0.6, l, pak * 1.2); c.globalAlpha = 1;
        }
      }
    });

    // vastaranta: metsä, ranta, sauna
    K.taso(7, (c) => { c.beginPath(); c.rect(-3000, -3000, 9000, 3000 + yS(7) + 3); c.clip(); K.metsanreuna(c, { x0: -600, x1: 3000, y: yS(7) + 2, h: 62, siemen: 3, vari: P.metsa2, valoVari: P.metsa2V, valo: 3 }); });
    K.taso(5, (c) => { c.beginPath(); c.rect(-3000, -3000, 9000, 3000 + yS(5) + 3); c.clip(); K.metsanreuna(c, { x0: -600, x1: 3000, y: yS(5) + 2, h: 92, siemen: 8, vari: P.metsa, valoVari: P.metsaV, valo: 3, tiheys: 0.9 }); });
    K.taso(SAUNA.D, (c) => {
      const yb = yS(SAUNA.D) + 2;
      K.vaara(c, { x0: 700, x1: 2300, y: yb + 4, h: 26, siemen: 4, vari: P.ranta, valoVari: P.rantaV, valo: 3, alas: 8 });
      K.kuusi(c, { x: 1160, y: yb + 2, h: 160, siemen: 5, vari: P.metsa, valoVari: P.metsaV, tuuli: tuuliK(1) * 0.3 });
      K.kuusi(c, { x: 1225, y: yb + 2, h: 118, siemen: 7, vari: P.metsa, valoVari: P.metsaV, tuuli: tuuliK(1.2) * 0.3 });
      K.koivu(c, { x: 1700, y: yb + 2, h: 250, siemen: 2, tuuli: tuuliK(0.7) * 0.5, runko: P.koivu, runkoV: P.koivuV, laikku: P.laikku, lehti: P.lehti, lehtiValo: P.lehtiValo });
      const lamp = W ? smooth(V.tSytty + 2, V.tSytty + 6, t) : 0;
      const ovi = [SAUNA.x - SAUNA.w * 0.28, 0];
      const piippu = sauna(c, K, t, V, { yb, ovi, lamp });
      if (W) savuLiike(c, K, t, V, piippu, 0.7 * smooth(V.tSytty, V.tSytty + 4, t), P.savu, P.savuV);
      else savuLiike(c, K, t, V, piippu, 0.85, P.savu, P.savuV);
      // löylypilvi (subito_f): purkautuu ovesta lammen ylle (vasemmalle)
      for (const lc of V.loylyt) {
        const u = t - lc.t; if (u < 0 || u > 6) continue;
        const R = (80 + 30 * lc.voima) * (1 - Math.exp(-u / 0.45)), drift = 190 * (1 - Math.exp(-u / 1.4)), nous = 34 * u;
        const a = 0.92 * (1 - smooth(2.5, 6, u)) * smooth(0, 0.12, u);
        for (let i = 0; i < 9; i++) {
          const hx = hash(i * 2.3 + lc.t), hy = hash(i * 5.1 + lc.t);
          const x = ovi[0] - 20 - drift * (0.5 + 0.7 * hx) - R * 0.5 * hx, y = yb - 50 - nous * (0.6 + hy) - R * 0.6 * hy, r = R * (0.45 + 0.5 * hash(i * 7.7 + lc.t)) * (0.5 + 0.5 * Math.min(1, u / 0.8));
          c.globalAlpha = a; c.fillStyle = P.savuV; c.beginPath(); c.ellipse(x + 4, y + 6, r, r * 0.8, 0, 0, 7); c.fill();
          c.fillStyle = P.savu; c.beginPath(); c.ellipse(x, y, r, r * 0.8, 0, 0, 7); c.fill();
        }
        c.globalAlpha = 1;
      }
    });

    // laituri (sivusta), Kullervo laiturin päässä
    const kX = FIG.x + 0.35 * H;
    K.taso(1, (c) => {
      const x0 = -900;
      for (let x = x0 + 40; x < kX - 30; x += 190) {          // tolpat
        c.fillStyle = P.tolppa; c.fillRect(x - 6, DECK, 12, YF + 40 - DECK);
      }
      c.fillStyle = P.sivu; c.fillRect(x0, DECK + 6, kX - x0, 18);
      c.fillStyle = P.kansi; c.fillRect(x0, DECK - 2, kX - x0, 10);
      c.fillStyle = P.kansiV; c.fillRect(x0, DECK + 6, kX - x0, 3);
      if (W) { c.fillStyle = P.lumi; c.fillRect(x0, DECK - 6, kX - x0, 6); c.fillStyle = P.lumiV; c.fillRect(x0, DECK - 1, kX - x0, 2); }
      // laiturin pään tolppa ja köysi
      c.fillStyle = P.tolppa; c.fillRect(kX - 9, DECK - 24, 12, 44);
      if (W) { c.fillStyle = P.lumi; c.fillRect(kX - 10, DECK - 30, 14, 8); }
    });
    K.taso(1, (c) => {
      c.save();
      K.hahmo(c, { x: FIG.x, y: YF, korkeus: FIG.h, suunta: 1, asento: asento(t, V), tuuli: 0.06 + 0.12 * amp, tuuliHelma: 0.05, tuuliTukka: 0.08 + 0.1 * amp, varjoAlfa: 0 });
      c.restore();
    });
    // vesi jalkojen edessä (kesällä läpikuultava), avanto (talvella)
    K.taso(1, (c) => {
      if (!W) { c.fillStyle = P.etu; c.fillRect(-4000, VR, 9000, 3000); c.fillStyle = 'rgba(255,244,205,0.5)'; c.fillRect(FIG.x - 60, VR - 1, 190, 2); }
      else {
        c.fillStyle = P.lumiV; c.fillRect(-4000, VR - 1, 9000, 2);
        const cx = FIG.x - 150, cy = VR + 34, rx = 120, ry = 24;
        c.fillStyle = P.lumi; c.beginPath(); c.ellipse(cx, cy, rx + 14, ry + 7, 0, 0, 7); c.fill();
        c.fillStyle = P.avanto; c.beginPath(); c.ellipse(cx, cy, rx, ry, 0, 0, 7); c.fill();
        c.save(); c.beginPath(); c.ellipse(cx, cy, rx, ry, 0, 0, 7); c.clip();
        const ph = V.vaihe.paikka(t);                                   // musta vesi liikkuu jousista
        c.strokeStyle = P.avantoV; c.lineWidth = 2;
        for (let i = 0; i < 6; i++) {
          const yy = cy - ry + 5 + i * (ry * 2 - 8) / 5, dx = 18 * Math.sin(ph * 0.9 + i * 1.7) * (0.5 + amp);
          c.beginPath(); c.moveTo(cx - rx + 20 + dx, yy); c.quadraticCurveTo(cx + dx * 2, yy + 3 * Math.sin(ph + i), cx + rx - 20 + dx, yy); c.stroke();
        }
        c.restore();
        // tikkaat avantoon
        c.strokeStyle = P.tikas; c.lineWidth = 3.5;
        for (const dx of [-30, 14]) { c.beginPath(); c.moveTo(cx + dx + 20, DECK + 20); c.lineTo(cx + dx + 20, cy + 6); c.stroke(); }
        c.lineWidth = 2.5; for (let i = 0; i < 4; i++) { const yy = DECK + 40 + i * 20; c.beginPath(); c.moveTo(cx - 10, yy); c.lineTo(cx + 34, yy); c.stroke(); }
      }
    });
    // renkaat ja pisarat (pizzicatot), höyry (talvi)
    K.taso(1, (c) => {
      if (!W) {
        V.pizz.forEach((pc, j) => {
          const u = t - pc.t, dt = -u, hair = j % 2 === 0, X = FIG.x + (hair ? 0.8 : 1.15) * H;
          const yy = VR + 12 + 6 * (j % 3);
          if (dt > 0 && dt < 0.35) {                                 // pisara putoaa ennen cueta (kiihtyvästi)
            const e = 1 - dt / 0.35, y0 = hair ? YF - 3.4 * H : VR - 0.35 * H, y = lerp(y0, yy, e * e);
            c.fillStyle = P.pisara; c.beginPath(); c.ellipse(X, y, 2.2, 3.2 + 4 * e, 0, 0, 7); c.fill();
          }
          if (u > 0 && u < 2.4) {
            for (let r = 0; r < 2; r++) {
              const uu = u - 0.28 * r; if (uu <= 0) continue;
              const rx = 5 + 46 * Math.pow(uu / 2.0, 0.6), a = Math.pow(Math.max(0, 1 - uu / 2.0), 1.3);
              c.strokeStyle = P.rengas; c.globalAlpha = a * (r ? 0.6 : 1); c.lineWidth = 1.8;
              c.beginPath(); c.ellipse(X, yy, rx, rx * 0.2, 0, 0, 7); c.stroke(); c.globalAlpha = 1;
            }
          }
        });
      } else {
        const m = suuPaikka(asento(t, V));
        for (const [a, b] of V.lauseet) {
          for (let b0 = a + 0.2; b0 < b - 0.1; b0 += 0.45) {
            const age = t - b0; if (age < 0 || age > 2.8) continue;
            if (V.keski(b0) < 0.25) continue;
            const r = H * (0.07 + 0.42 * (1 - Math.exp(-age / 1.0))), al = 0.75 * (1 - smooth(1.2, 2.8, age)) * smooth(0, 0.15, age);
            const x = FIG.x + m[0] + H * (0.25 + 0.55 * age) + 0.1 * H * Math.sin(age * 2 + b0), y = YF + m[1] - H * (0.06 + 0.22 * age);
            c.globalAlpha = al; c.fillStyle = P.savuV; c.beginPath(); c.ellipse(x + 1.5, y + 2, r, r * 0.85, 0, 0, 7); c.fill();
            c.fillStyle = '#F6FAFD'; c.beginPath(); c.ellipse(x, y, r * 0.96, r * 0.82, 0, 0, 7); c.fill(); c.globalAlpha = 1;
          }
        }
      }
    });

    // etuala: mänty vasemmalla, kaislat reunoissa; talvella lumihiutaleet
    K.taso(0.42, (c) => K.manty(c, { x: 60, y: 1180, h: 1300, siemen: 6, tuuli: tuuliK(0.5) * 0.5, vari: P.manty, valoVari: P.metsaV, valo: 0.04 }));
    K.taso(0.34, (c) => {
      K.kaislat(c, { x0: 1560, x1: 2020, y: 1100, h: 300, n: 30, siemen: 2, taipuma: tuuliK(0.3), vari: P.kaisla });
      K.kaislat(c, { x0: 200, x1: 520, y: 1100, h: 210, n: 20, siemen: 9, taipuma: tuuliK(0.4), vari: P.kaisla });
    });
    K.taso(0.3, (c) => K.kaislat(c, { x0: 1700, x1: 2060, y: 1110, h: 360, n: 14, siemen: 5, taipuma: tuuliK(0.2), vari: P.kaisla2, paksuus: 1.3 }));
    if (W) K.taso(0.6, (c) => K.lumi(c, { t: V.savu.paikka(t) * 0.8, n: 60, siemen: 4, tuuli: 0.2, nopeus: 40, koko: 3.2, vari: '#FFFFFF' }));
  }

  const kortti = teeKortti({
    id: M.id, otsikko: M.otsikko, paletti: P,
    valo: { kohti: [0.88, -0.42], vari: W ? '#FFF1D6' : '#FFE9B0', varjo: W ? '#2A3A52' : '#23403F', heitto: [-0.45, 0.22], reuna: 0.5, savy: W ? 0.12 : 0.14 },
    horisontti: HOR, vesiraja: VR, valmistele, kamera, piirra,
  });
  return kortti;
}

const kortti = teeSauna({
  id: 'k05', otsikko: 'Savusauna · elokuun ilta', talvi: 0, paletti: PALETIT.kesa, vesiraja: 700,
  alku: 't02', loppu: 't03', sisaan: 'cresc_aalto_009', lahi: 'dim_aalto_008',
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
