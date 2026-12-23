// paikat/suo.js – SUO: avosuo talviyönä kuutamossa (kohtaus 8, 4:30,7–5:03,1). Pitkospuut kulkevat kuvassa vasemmalta oikealle: kaksi lankkua poikkipuiden päällä,
// kansi 0,25 m, lankkujen alla ja vieressä tumma sula vesi ohuen jään reunustamana. Valonlähde: iso matala kuu vasemmalla takana (varjot oikealle).
// Lankut ovat sivulta piirrettyjä kappaleita, joiden yläpinta lasketaan kameran perspektiivistä, joten ne voivat notkua ja katketa.
// Ankkurit: kuu esiin fis_urkupiste · ensimmäinen lankku kaanon_fis · kävely iskuilla · loikat subito_f_014 -> alastulot tahdin iskuilla (fermaateissa tasapaino yhdellä jalalla)
// · suurin loikka subito_f_015 -> triangeli_trilli · juoksu fis_leimahdus · pilvi fis_notkahdus · keila ja halkeillut lankku aksentti_A_031 · askeleet iskuilla · katkeaminen isku_fis.
import * as I from '../ilta.js';
import { juoksu } from '../teot.js';
const { kuva, elava, lin, ker, M, VALO, taivas, kuuTaso, vaaraTaso, kuusiTaso, manty2, maaTaso, varjot, kullervo, maailma, rnd, hash1, ILMEET, sekoita, ASENNOT, kavely, sekoitaAsento, aika, smooth, smoother, lerp, clamp, pollahdys, hengitys, keila } = I;
const { lg, rg, al, polku, lumipallo } = M, PI = Math.PI, H = 1.8 / 7.5, G = 9.8;
const MAA = { y0: 0, kaar: 0, kumpu: 0, zk: 0 };
const Y = 0.25, PAKSU = 0.07, ZH = 0.13;                                   // kannen korkeus, lankun paksuus, hänen syvyytensä (etulankun keskellä)
const RIVIT = [{ z0: 0.46, z1: 0.76, jz: 0.60 }, { z0: -0.02, z1: 0.30, jz: 0.40 }];   // kauko- ja etulankku
const VARJO = { dx: 1.15, dz: -0.05, k: 0.34, vari: [0.03, 0.05, 0.14], maa: Y + 0.002, z: 0.2, peh: [0.6, 1.0, 0.12] };

// ================================================================ AIKAJANA (kerran per S): maailman x, lankkujen jaot, alastulot
let J = null;
const pehmeaK = (ps) => (t) => {   // avaimet [t, v]: suora väli, pehmennetty ±0,09 s ikkunalla
  const f = (q) => { if (q <= ps[0][0]) return ps[0][1]; const n = ps.length - 1; if (q >= ps[n][0]) return ps[n][1]; let i = 0; while (q >= ps[i + 1][0]) i++; return lerp(ps[i][1], ps[i + 1][1], (q - ps[i][0]) / (ps[i + 1][0] - ps[i][0])); };
  return (f(t - 0.09) + 2 * f(t - 0.045) + 2 * f(t) + 2 * f(t + 0.045) + f(t + 0.09)) / 8;
};
function jana(S) {
  if (J && J.S === S) return J;
  const isk = S.ev.iskut.slice().sort((a, b) => a - b), c = (n) => S.cue(n).t ?? S.cue(n).aika;
  const t0 = aika('fis_urkupiste'), tK = aika('kaanon_fis'), t14 = c('subito_f_014'), t15 = c('subito_f_015'), tLE = aika('fis_leimahdus'), tNO = aika('fis_notkahdus'), tA31 = c('aksentti_A_031'), tB = aika('isku_fis');
  const lahin = (t) => isk.reduce((m, x) => (Math.abs(x - t) < Math.abs(m - t) ? x : m), isk[0]);
  const kav = isk.filter((x) => x > tK + 0.3 && x < t14 - 0.2);                                     // 272,5 .. 275,6: paino ja askeleet
  // kävelyn vaihe (1 = sykli = kaksi askelta): kontakti iskuilla; ensimmäisellä lankulla jalka kokeilee ennen painoa
  const vaihe = pehmeaK([[t0 - 0.62, -0.5], [t0, 0], [(t0 + tK) / 2, 0.5], [tK, 1.0], [kav[0] + 0.05, 1.0], [kav[1], 1.5], ...kav.slice(2).map((t, i) => [t, 2.0 + 0.5 * i]), [t14, 2.0 + 0.5 * (kav.length - 2) + 0.35]]);
  const X0 = -3.0, xKav = (t) => X0 + vaihe(t) * I.KAVELY_M;
  // loikat: alastulot iskuilla; jalka vuorotellen; kontakti 0,14 s, jonka aikana jalka pysyy paikallaan
  const alas = isk.filter((x) => x > t14 + 0.2 && x < t15 - 0.5), TC = 0.14, DXC = 1.15 * H;
  const loikat = []; let x = xKav(t14), irti = t14;
  alas.forEach((L, i) => {
    const T = L - irti, d = clamp(2.45 * T, 0.8, 1.75), h = G * T * T / 8 * 1.05;
    const seur = alas[i + 1], vali = seur ? seur - L : 9, pito = vali > 1.0, seurT = pito ? 0.56 : vali - TC;   // fermaatti: pito yhdellä jalalla ja vasta sitten ponnistus
    const irtiU = seur ? seur - seurT : L + TC + 0.1;
    loikat.push({ t0: irti, t1: L, x0: x, x1: x + d, h, irti: irtiU, jalka: i % 2, pito });
    x += d + DXC; irti = irtiU;
  });
  const vika = loikat[loikat.length - 1], tH = lahin(aika('triangeli_trilli')), xP = vika.x1 + DXC + 0.55;   // suuren loikan ponnistuspaikka
  const iso = { t0: 2 * aika('kaanon_huippu') - tH, t1: tH, x0: xP, x1: xP + 3.0, h: 0.6 };
  // alastulon jälkeen kävely, juoksu, hidastus: nopeuksista matka
  const jat = I.matka([[tH, 0.55], [tH + 0.5, 0.15], [tH + 1.3, 0.62], [tLE - 0.35, 0.65], [tLE + 0.7, 3.5], [tNO, 3.7], [tNO + 0.5, 1.6], [tNO + 0.9, 0.0], [tNO + 1.2, 0.0]], iso.x1);
  const tS = tNO + 0.9;   // 4:57,3: hän seisoo
  // tömistävät askeleet: viimeinen (lähijalka) iskulla isku_fis
  const nf = aika('nousu_fis'), tomi = [0, 1.3, 2.0, 2.6, 3.0, 3.3, 3.6].map((d) => nf + d).concat(tB), xs = jat.x(tS);   // 4:57,8 · 4:59,1 · 4:59,8 · 5:00,4 · 5:00,8 · 5:01,1 · 5:01,4 · katkeaa 5:01,8
  const astu = tomi.map((t, i) => ({ t, x: xs + 0.45 + 0.27 * i, E: (tomi.length - 1 - i) % 2 === 0, voima: (i + 1) / tomi.length }));
  const xB = astu[astu.length - 1].x;                                                               // katkeamiskohta
  // lankkujen jaot: loikissa puolivälissä alastulojen välissä, muualla 1,9 m välein; kokeiltava lankku alkaa x = -1,75
  const rajat = [-1.75]; for (let q = -1.75 - 1.9; q > -13; q -= 1.9) rajat.push(q);
  for (let q = 0.15; q < loikat[0].x1 - 1.0; q += 1.9) rajat.push(q);
  for (let i = 0; i < loikat.length; i++) { const a = loikat[i].x1 + 0.13, b = i ? loikat[i - 1].x1 + 0.13 : a - 1.5; rajat.push((a + b) / 2); }
  rajat.push(vika.x1 + 0.85, iso.x1 - 0.95, iso.x1 + 1.15);
  const bA = xB - 1.05, bB = xB + 0.85;   // katkeava lankku
  for (let q = iso.x1 + 3.0; q < bA - 1.0; q += 1.9) rajat.push(q);
  rajat.push(bA, bB); for (let q = bB + 1.9; q < bB + 40; q += 1.9) rajat.push(q);
  rajat.sort((a, b) => a - b); const rj = rajat.filter((v, i) => !i || v - rajat[i - 1] > 0.55);
  // alastulot (lankun notko, kuura, kimallus): t, x, voima
  const osumat = [{ t: tK, x: xKav(tK) + 0.29, v: 0.25 }, ...kav.slice(0, 1).map(() => ({ t: kav[1] - 0.45, x: xKav(kav[1]) + 0.05, v: 0.7 })), ...kav.slice(1).map((t) => ({ t, x: xKav(t) + 0.27, v: 0.3 })),
    ...loikat.map((l) => ({ t: l.t1, x: l.x1 + 0.13, v: 0.75 })), { t: iso.t1, x: iso.x1 + 0.05, v: 1.6 }, ...astu.slice(0, -1).map((a) => ({ t: a.t, x: a.x, v: 0.35 + 1.7 * a.voima, voima: a.voima, tomi: 1 }))];
  // ponnahdukset: jalka lähtee, taakse jäänyt lankku ponnahtaa ja heittää kuuransa uudestaan (4:32 · 4:36,4 · 4:42,9)
  const e3 = loikat.filter((l) => l.t1 < aika('kaanon_fis_3') - 0.3).pop();
  const ponn = [{ t: kav[0] + 0.3, x: xKav(tK) + 0.29 }, { t: aika('kaanon_fis_2') + 0.4, x: loikat[0].x0 + 0.2 }, { t: aika('kaanon_fis_3'), x: e3.x1 + 0.13 }];
  return (J = { S, isk, t0, tK, t14, t15, tLE, tNO, tA31, tB, kav, vaihe, xKav, loikat, iso, jat, astu, xB, rj, bA, bB, osumat, ponn, TC, DXC, xs, tS });
}
// hänen origonsa x ja ilmakorkeus
function paikka(j, t) {
  if (t <= j.t14) return { x: j.xKav(t), y: 0 };
  if (t < j.loikat[j.loikat.length - 1].t1) {
    for (let i = 0; i < j.loikat.length; i++) { const l = j.loikat[i];
      if (t < l.t1) { if (t >= l.t0) { const u = (t - l.t0) / (l.t1 - l.t0); return { x: lerp(l.x0, l.x1, u), y: 4 * l.h * u * (1 - u), i, u, ilma: 1 }; }
        const e = j.loikat[i - 1]; const u = clamp((t - e.t1) / (e.irti - e.t1), 0, 1); return { x: e.x1 + j.DXC * (e.pito ? smoother(0, 1, u) : u), y: 0, i: i - 1, u, ilma: 0 }; } }
  }
  const v = j.loikat[j.loikat.length - 1], n = j.loikat.length - 1, iso = j.iso;
  if (t < iso.t0) { const u = clamp((t - v.t1) / (iso.t0 - v.t1), 0, 1); return { x: v.x1 + (iso.x0 - v.x1) * smoother(0, 0.75, u), y: 0, i: n, u, kyykky: 1 }; }
  if (t < iso.t1) { const u = (t - iso.t0) / (iso.t1 - iso.t0); return { x: lerp(iso.x0, iso.x1, u), y: 4 * iso.h * u * (1 - u), u, suuri: 1 }; }
  if (t < j.tS) return { x: j.jat.x(t), y: 0 };
  const A = j.astu; let x = j.xs, ed = j.tS, ex = j.xs;
  for (const a of A) { const xo = a.x - 0.26; if (t < a.t) return { x: lerp(ex, xo, smoother(ed + 0.1, a.t, t)), y: 0 }; ex = x = xo; ed = a.t; }
  return { x, y: 0 };
}
// lankun notko kohdassa x hetkellä t: iskun jousi + hänen painonsa
function notko(j, x, t) {
  let i = 0; while (i < j.rj.length - 2 && x >= j.rj[i + 1]) i++;
  const a = j.rj[i], b = j.rj[i + 1]; if (x < a || x > b) return 0;
  let d = 0; for (const o of j.osumat) { const u = t - o.t; if (u < -0.02 || u > 1.3 || o.x < a || o.x > b) continue; d += 0.052 * o.v * Math.exp(-u / 0.28) * Math.cos(u * 15) * Math.min(1, (u + 0.02) / 0.06); }
  for (const o of j.ponn) { const u = t - o.t + 0.12; if (u > 0 && u < 1.0 && o.x >= a && o.x < b) d -= 0.11 * Math.exp(-u / 0.3) * Math.sin(u * 13); }
  if (t < j.tB) { const h = paikka(j, t); if (!(h.y > 0.02) && h.x + 0.1 >= a && h.x + 0.1 < b) d += 0.014 + (t > j.tA31 ? 0.010 : 0); }
  return clamp(d, -0.085, 0.15) * Math.sin(PI * clamp((x - a) / (b - a), 0.04, 0.96)) ** 0.7;
}

// ================================================================ LANKUT: kappale piirretään etupinnan tasoon; yläpinta perspektiivistä
function kappale(nimi, kam, x0, x1, z0, z1, ya, yb, paksu, piirto, o = {}) {   // ya(u), yb: yläpinnan korkeus (u 0..1 pituudella)
  const k = (z0 - kam.z) / (z1 - kam.z), PX = (x) => kam.x + (x - kam.x) * k, PY = (y) => kam.y + (y - kam.y) * k;
  const N = 14, etu = [], taka = [];
  for (let i = 0; i <= N; i++) { const u = i / N, x = lerp(x0, x1, u), y = ya(u); etu.push([x, y]); taka.push([PX(x), PY(y)]); }
  const xs = [...etu, ...taka].map((p) => p[0]), ys = [...etu, ...taka].map((p) => p[1]);
  const bx0 = Math.min(...xs) - 0.02, bx1 = Math.max(...xs) + 0.02, by0 = Math.min(...ys) - paksu - 0.015, by1 = Math.max(...ys) + 0.015;
  const pm = o.pm ?? 190, w = Math.min(1536, Math.ceil((bx1 - bx0) * pm / 64) * 64), h = 96;
  const avain = [bx0, bx1, by0, by1, ...etu.map((p) => p[1]), ...taka.map((p) => p[0] + p[1]), o.kk ?? 0].map((v) => v.toFixed(3)).join();
  const k2 = elava('suo_' + nimi, w, h, avain, (c) => { const X = (x) => (x - bx0) / (bx1 - bx0) * w, Yc = (y) => (by1 - y) / (by1 - by0) * h; piirto(c, { etu: etu.map(([x, y]) => [X(x), Yc(y)]), taka: taka.map(([x, y]) => [X(x), Yc(y)]), t: paksu / (by1 - by0) * h, w, h }); });
  return { l: 'kuva', kuva: k2, x: (bx0 + bx1) / 2, y: by0, z: z0, jz: o.jz, w: bx1 - bx0, h: by1 - by0, sumuK: 0, omavalo: o.omavalo ?? 0.16, savy: o.savy, til: 0.15 };
}
const lankkuPiirto = (siemen, o = {}) => (c, g) => {
  const R = rnd(siemen * 17 + 5), { etu, taka, t } = g, n = etu.length - 1, harmaa = o.harmaa;
  polku(c, [...etu, ...taka.slice().reverse()]); c.fillStyle = harmaa ? '#6F717C' : '#A7A8B2'; c.fill(); c.save(); c.clip();   // yläpinta: harmaantunut puu ja ohut kuura
  for (let i = 0; i < 26; i++) { const u = R(), v = R(), j = Math.min(n - 1, Math.floor(u * n)), x = etu[j][0] + (etu[j + 1][0] - etu[j][0]) * (u * n - j), y = lerp(etu[j][1], taka[j][1], v); c.fillStyle = al(i % 3 ? '#F2F6FF' : '#565560', i % 3 ? (harmaa ? 0.16 : 0.62) : 0.4); c.beginPath(); c.ellipse(x, y, g.w * (0.02 + 0.09 * R()), (etu[j][1] - taka[j][1]) * (0.08 + 0.14 * R()) + 0.5, 0, 0, 2 * PI); c.fill(); }
  c.restore();
  polku(c, [...etu, ...etu.slice().reverse().map(([x, y]) => [x, y + t])]); c.fillStyle = harmaa ? '#3A3B48' : '#55545F'; c.fill();   // etukylki
  c.strokeStyle = harmaa ? '#22222E' : '#353442'; c.lineWidth = 1.6; for (let i = 0; i < 9; i++) { const u = R() * 0.8, j = Math.floor(u * n), y = t * (0.25 + 0.6 * R()); c.beginPath(); c.moveTo(etu[j][0], etu[j][1] + y); c.lineTo(etu[j + 2][0], etu[j + 2][1] + y); c.stroke(); }
  c.strokeStyle = '#E8F0FF'; c.lineWidth = 3; c.beginPath(); etu.forEach(([x, y], i) => (i ? c.lineTo(x, y + 1) : c.moveTo(x, y + 1))); c.stroke();   // kuurareuna
  c.fillStyle = '#2A2130'; for (const i of [1, n - 1]) { c.beginPath(); c.ellipse(etu[i][0], (etu[i][1] + taka[i][1]) / 2, 2.6, 1.6, 0, 0, 2 * PI); c.fill(); }   // naulat
  if (harmaa) {   // halkeamat: pitkät syyn suuntaiset raot yläpinnassa ja yksi hiusmurtuma poikki keskeltä
    const P = (u, v) => { const j = Math.min(n - 1, Math.floor(u * n)), f = u * n - j; return [etu[j][0] + (etu[j + 1][0] - etu[j][0]) * f, lerp(etu[j][1] + (etu[j + 1][1] - etu[j][1]) * f, taka[j][1] + (taka[j + 1][1] - taka[j][1]) * f, v)]; };
    c.strokeStyle = '#1D1B27';
    for (const [u0, u1, v0, lev] of [[0.16, 0.66, 0.34, 2.0], [0.40, 0.92, 0.68, 1.6], [0.05, 0.30, 0.74, 1.1]]) { c.lineWidth = lev; c.beginPath(); for (let i = 0; i <= 10; i++) { const [x, y] = P(lerp(u0, u1, i / 10), v0 + (i % 10 ? 0.10 * (R() - 0.5) : 0)); i ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke(); }
    c.lineWidth = 1.5; c.beginPath(); [[0.555, 1], [0.54, 0.7], [0.552, 0.36], [0.535, 0]].forEach(([u, v], i) => { const [x, y] = P(u, v); i ? c.lineTo(x, y) : c.moveTo(x, y); }); c.lineTo(P(0.54, 0)[0], P(0.54, 0)[1] + t * 0.6); c.stroke();
  }
};
const tukkiPiirto = (c, g) => {   // poikkipuu: pää eteen päin, yläpinta taaksepäin
  const { etu, taka, t } = g, n = etu.length - 1;
  polku(c, [etu[0], etu[n], taka[n], taka[0]]); c.fillStyle = '#6C6B76'; c.fill();
  polku(c, [etu[0], etu[n], [etu[n][0], etu[n][1] + t], [etu[0][0], etu[0][1] + t]]); c.fillStyle = '#4A4956'; c.fill();
  const cx = (etu[0][0] + etu[n][0]) / 2, cy = etu[0][1] + t / 2; c.strokeStyle = '#8A8894'; c.lineWidth = 1.6; for (const r of [0.32, 0.16]) { c.beginPath(); c.ellipse(cx, cy, (etu[n][0] - etu[0][0]) * r, t * r, 0, 0, 2 * PI); c.stroke(); }
  c.strokeStyle = '#DCE7FB'; c.lineWidth = 3; c.beginPath(); c.moveTo(...etu[0]); c.lineTo(...etu[n]); c.stroke();
};
function pitkokset(j, t, tr, kam, valo) {
  const out = [], alue = 0.37 * 1.9 * (ZH - kam.z) + 1.5, x0 = kam.x - alue, x1 = kam.x + alue, d = tr - (j.tB - 0.035);
  for (let i = 0; i + 1 < j.rj.length; i++) {
    const rako = (x) => (x > j.loikat[0].x0 + 0.5 && x < j.iso.x1 + 1.3 ? 0.09 : 0.022), a = j.rj[i] + rako(j.rj[i]), b = j.rj[i + 1] - rako(j.rj[i + 1]), sav = valo((a + b) / 2), poikki = Math.abs(j.rj[i] - j.bA) < 0.01;
    if (b < x0 || a > x1) continue;
    RIVIT.forEach((r, ri) => {
      const ya = (xa, xb) => (u) => Y - (ri === 1 ? notko(j, lerp(xa, xb, u), tr) : 0.3 * notko(j, lerp(xa, xb, u), tr));
      const harmaa = ri === 1 && poikki;
      if (harmaa && d >= 0) {
        // katkennut: vasen tynkä jää poikkipuulle (vähän painuneena), oikea puoli kääntyy vinoon veteen
        const k = smoother(0, 0.16, d) * (1 + 0.12 * Math.exp(-d / 0.2) * Math.cos(d * 24)), cutA = j.xB - 0.40, cutB = j.xB + 0.24;
        out.push(kappale('murtoA', kam, a, cutA, r.z0, r.z1, (u) => Y - 0.035 * k * u * u, null, PAKSU, lankkuPiirto(i, { harmaa: 1 }), { jz: r.jz, savy: sav }));
        out.push(kappale('murtoB', kam, cutB, b, r.z0, r.z1, (u) => Y - 0.23 * k * (1 - u), null, PAKSU, lankkuPiirto(i + 40, { harmaa: 1 }), { jz: r.jz, savy: sav }));
        for (const [x, s, yy] of [[cutA, 1, Y - 0.035 * k], [cutB, -1, Y - 0.23 * k]]) out.push({ l: 'kuva', kuva: kuva('suo_sirpale', 140, 110, sirpale), x: x + s * 0.035, y: yy - PAKSU - 0.004, z: r.z0 - 0.002, jz: r.jz - 0.05, w: 0.075, h: PAKSU + 0.02, peili: s < 0, sumuK: 0, omavalo: 0.3 });
        return;
      }
      out.push(kappale('l' + ri + '_' + i, kam, a, b, r.z0, r.z1, ya(a, b), null, PAKSU, lankkuPiirto(i * 2 + ri, { harmaa }), { jz: r.jz, savy: sav }));
    });
  }
  for (let i = 0; i < j.rj.length; i++) { const x = j.rj[i]; if (x < x0 || x > x1) continue; out.push(kappale('t' + i, kam, x - 0.085, x + 0.085, -0.10, 0.86, () => Y - PAKSU + 0.004, null, 0.16, tukkiPiirto, { jz: 0.75, savy: valo(x), pm: 380 }));
    out.push({ l: 'kuva', kuva: kuva('suo_heij', 64, 64, (c) => { c.fillStyle = lg(c, 0, 0, 0, 64, [[0, 'rgba(90,100,140,0.55)'], [1, 'rgba(90,100,140,0)']]); c.fillRect(10, 0, 44, 64); }), x, y: -0.13, z: -0.10, jz: 0.8, w: 0.17, h: 0.135, sumuK: 0, omavalo: 0.5, savy: valo(x) }); }
  return out;
}
const sirpale = (c, w, h) => { c.fillStyle = '#B7B2AE'; c.beginPath(); c.moveTo(0, h * 0.06); for (const [a, b] of [[0.85, 0.02], [0.35, 0.30], [0.98, 0.45], [0.30, 0.62], [0.70, 0.90], [0.0, 0.84]]) c.lineTo(w * a, h * b); c.closePath(); c.fill(); c.strokeStyle = '#5A5660'; c.lineWidth = 3; for (let i = 0; i < 4; i++) { c.beginPath(); c.moveTo(0, h * (0.16 + 0.18 * i)); c.lineTo(w * 0.45, h * (0.2 + 0.18 * i)); c.stroke(); } };

// ================================================================ MAA JA KASVILLISUUS
function hanki(c, w, h) {
  const R = rnd(21); c.fillStyle = '#C6D5F0'; c.fillRect(0, 0, w, h);
  const laikku = (x, y, rx, ry, v, a) => { c.save(); c.translate(x, y); c.scale(rx, ry); c.fillStyle = rg(c, 0, 0, 0, 1, [[0, al(v, a)], [0.65, al(v, a * 0.6)], [1, al(v, 0)]]); c.beginPath(); c.arc(0, 0, 1, 0, 2 * PI); c.fill(); c.restore(); };
  for (let i = 0; i < 1500; i++) { const x = R() * w, y = R() * h, r = 8 + 55 * R() * R(); laikku(x, y, r * 2.2, r * 0.8, R() < 0.5 ? '#FFFFFF' : '#7F9AD0', 0.34); }
  for (let i = 0; i < 260; i++) { const x = R() * w, y = R() * h, r = 4 + 12 * R(); laikku(x, y + r * 0.4, r * 2, r * 0.7, '#8E8058', 0.35); c.strokeStyle = al(R() < 0.6 ? '#A68F55' : '#6E6448', 0.75); c.lineWidth = 1.5; for (let k = 0; k < 9; k++) { c.beginPath(); c.moveTo(x + (R() - 0.5) * r * 2, y); c.lineTo(x + (R() - 0.5) * r * 3, y - r * (0.4 + R())); c.stroke(); } }
}
// sulat vesisilmät: oma terävä kuvansa maatasona
function silma(siemen) { return (c, w, h) => { const R = rnd(siemen), n = 26, ps = []; for (let i = 0; i < n; i++) { const a = 2 * PI * i / n, r = 0.60 + 0.30 * R(); ps.push([w / 2 + Math.cos(a) * w * 0.46 * r, h / 2 + Math.sin(a) * h * 0.46 * r]); } M.kaari(c, ps); c.strokeStyle = 'rgba(128,160,214,0.95)'; c.lineWidth = w * 0.11; c.stroke(); c.fillStyle = lg(c, 0, 0, 0, h, [[0, '#4A62A0'], [0.5, '#1B2A55'], [1, '#0E1836']]); c.fill(); c.strokeStyle = 'rgba(232,242,255,0.95)'; c.lineWidth = w * 0.03; c.stroke(); c.save(); c.clip(); c.fillStyle = 'rgba(160,190,240,0.30)'; for (let i = 0; i < 16; i++) c.fillRect(w * (0.15 + 0.7 * R()), h * (0.2 + 0.6 * R()), w * (0.03 + 0.09 * R()), 2); c.restore(); }; }
const SILMAT = []; { const R = rnd(77); for (let i = 0; i < 90; i++) { const x = -20 + 95 * R(), z = i % 2 ? 2.6 + 14 * R() : 10 + 55 * R(); SILMAT.push([x, z, 1.2 + 3.4 * R(), 0.8 + 2.2 * R(), i % 5]); } SILMAT.push([-6, -3.4, 2.2, 1.3, 1], [3.5, -2.9, 1.8, 1.0, 2], [12, -4.2, 2.8, 1.6, 3], [19, -2.6, 1.6, 0.9, 0], [31, -3.6, 2.4, 1.4, 4], [44, -3.0, 2.0, 1.1, 2]); }
// pitkospuiden alla kulkeva vesiura: epäsäännölliset reunat, ohut jää, paikoin kapea
const URA = 8;
const uraReuna = (x, s) => (s ? 1.22 + 0.36 * Math.sin(x * 1.13) + 0.26 * Math.sin(x * 2.9 + 1) + 0.12 * Math.sin(x * 7.1) + 0.07 * Math.sin(x * 17.3) * Math.sin(x * 2.2) + 0.04 * Math.sin(x * 37) : -0.45 - 0.28 * Math.sin(x * 0.91 + 2) - 0.20 * Math.sin(x * 2.3) - 0.09 * Math.sin(x * 6.3) - 0.06 * Math.sin(x * 14.7) * Math.sin(x * 3.1) - 0.035 * Math.sin(x * 33));   // s = 1 takareuna, 0 etureuna (z)
function ura(n) { return (c, w, h) => {
  const Z0 = -1.2, Z1 = 2.2, Yz = (z) => (Z1 - z) / (Z1 - Z0) * h, x0 = n * URA;
  const ps = [], N = 220; for (let i = 0; i <= N; i++) { const x = x0 + URA * i / N; ps.push([w * i / N, Yz(uraReuna(x, 1))]); } for (let i = N; i >= 0; i--) { const x = x0 + URA * i / N; ps.push([w * i / N, Yz(uraReuna(x, 0))]); }
  polku(c, ps); c.fillStyle = lg(c, 0, Yz(1.3), 0, Yz(-0.6), [[0, '#22345F'], [0.45, '#0A132C'], [1, '#111D3E']]); c.fill();
  for (const s of [1, 0]) { c.beginPath(); for (let i = 0; i <= N; i++) { const x = x0 + URA * i / N, y = Yz(uraReuna(x, s)) + (s ? 4 : -4); i ? c.lineTo(w * i / N, y) : c.moveTo(w * i / N, y); } c.strokeStyle = 'rgba(128,164,222,0.75)'; c.lineWidth = 11; c.stroke(); c.strokeStyle = 'rgba(236,244,255,0.95)'; c.lineWidth = 3; c.beginPath(); for (let i = 0; i <= N; i++) { const x = x0 + URA * i / N, y = Yz(uraReuna(x, s)); i ? c.lineTo(w * i / N, y) : c.moveTo(w * i / N, y); } c.stroke(); }
  c.save(); polku(c, ps); c.clip(); const R = rnd(100 + n); for (let i = 0; i < 34; i++) { c.fillStyle = al('#A9C4F4', 0.10 + 0.22 * R()); c.fillRect(R() * w, Yz(-0.4 + 1.3 * R()), 14 + 60 * R(), 1.5); } c.restore();
}; }
const HEINA = (s) => (c, w, h) => { const R = rnd(s * 7 + 1); c.lineCap = 'round'; for (let i = 0; i < 46; i++) { const x = w * (0.30 + 0.40 * R()), k = (R() - 0.5) * 1.6, L = h * (0.45 + 0.5 * R()); c.strokeStyle = ['#C9AC66', '#A88D52', '#8A7A50', '#E0CC92'][i % 4]; c.lineWidth = 3 + 2.5 * R(); c.beginPath(); c.moveTo(x, h); c.quadraticCurveTo(x + k * L * 0.2, h - L * 0.7, x + k * L * 0.55, h - L * (0.75 + 0.2 * R())); c.stroke(); } lumipallo(c, w * 0.5, h * 0.98, w * 0.30, h * 0.10); };
const MATAS = (s) => (c, w, h) => { const R = rnd(s * 11 + 3), ps = [[0, h]]; for (let i = 0; i <= 40; i++) { const u = i / 40; ps.push([w * u, h * (1 - 0.66 * Math.sin(PI * u) ** 0.7 * (0.86 + 0.14 * Math.sin(u * 13 + s)))]); } ps.push([w, h]); polku(c, ps); c.fillStyle = lg(c, w * 0.2, h * 0.3, w * 0.7, h, [[0, '#F4F8FF'], [0.45, '#D3E0F6'], [1, '#8EA6D6']]); c.fill(); c.lineCap = 'round'; for (let i = 0; i < 70; i++) { const u = 0.06 + 0.88 * R(), x = w * u, y = h * (1 - 0.66 * Math.sin(PI * u) ** 0.7 * R()), L = h * (0.10 + 0.24 * R()); c.strokeStyle = al(['#B89B5C', '#7E6C48', '#D8C48C', '#5E6A52'][i % 4], 0.9); c.lineWidth = 2.4; c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + (R() - 0.5) * L, y - L * 0.6, x + (R() - 0.5) * L * 1.8, y - L * 0.7); c.stroke(); } };
const KELO = (s) => (c, w, h) => { const R = rnd(s * 29 + 7), X = (v) => w * (0.5 + 0.05 * Math.sin(v * 4 + s) + (s % 2 ? 0.06 : -0.05) * v), Yv = (v) => h * (0.99 - 0.93 * v), L = (v) => w * (0.060 * (1 - v) + 0.014);
  const va = [], oi = []; for (let i = 0; i <= 20; i++) { const v = i / 20; va.push([X(v) - L(v), Yv(v)]); oi.unshift([X(v) + L(v), Yv(v)]); } const grad = lg(c, w * 0.42, 0, w * 0.6, 0, [[0, '#B9C2D6'], [0.45, '#7C7E92'], [1, '#43435A']]);
  c.strokeStyle = '#65667C'; c.lineCap = 'round'; for (let i = 0; i < 6; i++) { const v = 0.35 + 0.55 * R(), q = i % 2 ? 1 : -1, l = w * (0.10 + 0.22 * R()) * (1.2 - v), x = X(v), y = Yv(v); c.lineWidth = w * (0.012 + 0.014 * R()); c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + q * l * 0.6, y - h * 0.005, x + q * l, y - h * (0.02 + 0.07 * R())); c.stroke(); c.strokeStyle = '#E6EEFC'; c.lineWidth = w * 0.006; c.beginPath(); c.moveTo(x + q * l * 0.15, y - w * 0.012); c.quadraticCurveTo(x + q * l * 0.55, y - h * 0.012, x + q * l * 0.85, y - h * 0.022); c.stroke(); c.strokeStyle = '#65667C'; }
  polku(c, [...va, [X(1) - w * 0.004, Yv(1) - h * 0.03], [X(1) + w * 0.004, Yv(1) - h * 0.004], ...oi]); c.fillStyle = grad; c.fill(); c.strokeStyle = 'rgba(40,40,62,0.55)'; c.lineWidth = w * 0.006; for (let i = 0; i < 7; i++) { const v = R() * 0.85, x = X(v) + (R() - 0.3) * L(v); c.beginPath(); c.moveTo(x, Yv(v)); c.lineTo(x + w * 0.006, Yv(v + 0.08)); c.stroke(); }
  lumipallo(c, w * 0.5, h * 0.99, w * 0.19, h * 0.025);
};
const MANTYV = { vari: '#24385C', valoVari: '#8FB0E4', runko: '#3A3150', valo: { kohti: [-0.8, -0.5] }, lumi: '#E8F0FF', lumiP: 0.05, reuna: 0.02 };
// pysyvä kasvusto: harvassa, epäsäännöllisesti
const KASVIT = []; { const R = rnd(131);
  for (let i = 0; i < 260; i++) { const x = -24 + 104 * R(), z = i < 90 ? 1.7 + 8 * R() : 9 + 70 * R() * R(); KASVIT.push({ t: i % 5 < 3 ? 'matas' : 'heina', x, z, s: i % 7, w: i % 5 < 3 ? 0.6 + 1.1 * R() : 0.4 + 0.5 * R() }); }
  for (let i = 0; i < 46; i++) { const x = -22 + 100 * R(), z = i % 2 ? -1.5 - 3.2 * R() : -1.2 - 1.2 * R(); if (i % 3) KASVIT.push({ t: i % 2 ? 'matas' : 'heina', x, z, s: i % 7, w: 0.35 + 0.45 * R() }); }
  for (const [x, z, h, s] of [[-0.6, 14, 2.6, 4], [4.8, 7.5, 2.1, 9], [9.5, 24, 3.4, 5], [13.6, 11, 1.7, 14], [17.8, 34, 3.8, 8], [22.5, 8.5, 2.4, 21], [27, 18, 3.0, 12], [33.5, 6.5, 1.9, 3], [38, 28, 3.6, 17], [42.5, 10, 2.5, 23], [48, 7.8, 2.2, 11], [53, 16, 3.1, 4], [-7, 30, 3.5, 9], [31, 52, 4.2, 5], [12, 58, 4.4, 14], [57, 40, 4.0, 8]]) KASVIT.push({ t: 'manty', x, z, h, s });
  for (const [x, z, h, s] of [[2.2, 10.5, 3.2, 1], [11.8, 5.8, 2.4, 2], [20.2, 16, 4.0, 3], [25.4, 6.2, 3.0, 4], [36, 13, 3.6, 5], [43.4, 5.0, 2.7, 6], [50, 24, 4.2, 7], [-4, 22, 3.8, 8], [30, 38, 4.4, 9]]) KASVIT.push({ t: 'kelo', x, z, h, s });
  for (let i = 0; i < 90; i++) { const x = -12 + 76 * R(), edessa = i % 3 === 0; KASVIT.push({ t: i % 4 === 1 ? 'matas' : 'heina', x, z: edessa ? -0.75 - 0.35 * R() : 1.15 + 0.6 * R(), s: i % 7, w: 0.22 + 0.30 * R() }); }
  for (let i = 0; i < 70; i++) { const x = -1 + 62 * R(); KASVIT.push({ t: 'heina', x, z: -0.42 - 0.45 * R(), s: i % 7, w: 0.16 + 0.22 * R() }); }   // uran etureunan tupsut
  KASVIT.sort((a, b) => b.z - a.z); }
// metsän reuna, josta hän tulee
const KUUSET = [[-3.6, -1.55, 3.7, 3], [-5.2, -2.1, 4.4, 8], [-7.4, -1.4, 5.6, 5], [-9.8, -2.2, 4.8, 1], [-4.6, 1.9, 4.9, 6], [-6.3, 3.6, 6.4, 2], [-8.8, 2.4, 5.4, 9], [-11.5, 5, 7.0, 4], [-5.4, 8.5, 6.2, 7], [-13, 1, 6, 5], [-9.5, 12, 7.2, 3], [-16, 9, 7, 8], [-12.5, 20, 7.5, 1], [-18, 2, 6.5, 6]];

// ================================================================ TAIVAS, KUU, PILVET
const pilviKuva = (s) => (c, w, h) => { const R = rnd(s); c.filter = `blur(${Math.round(w * 0.014)}px)`;
  const tupsu = (x, y, rx, ry, v) => { c.fillStyle = v; c.beginPath(); c.ellipse(x, y, rx, ry, 0, 0, 2 * PI); c.fill(); }; const ps = [];
  for (let i = 0; i < 70; i++) { const u = R(), e = Math.sin(PI * u); ps.push([w * (0.13 + 0.74 * u), h * (0.55 + (R() - 0.5) * 0.34 * e), h * (0.07 + 0.17 * e) * (0.6 + 0.8 * R())]); }
  for (const [x, y, r] of ps) tupsu(x, y - r * 0.16, r * 1.35, r, al('#5A70AA', 0.40));   // kuun valo yläreunassa
  for (const [x, y, r] of ps) tupsu(x, y + r * 0.10, r * 1.30, r * 0.92, al('#17234A', 0.80));
  for (let i = 0; i < 26; i++) { const [x, y, r] = ps[Math.floor(R() * ps.length)]; tupsu(x + (R() - 0.5) * r, y - r * 0.2, r * 0.9, r * 0.38, al(i % 2 ? '#31467E' : '#0F1836', 0.55)); }
  c.filter = 'none'; };
// kuvaruudun kohta (px, py) syvyydellä z maailmaksi
const ruutu = (kam, px, py, z) => [kam.x + px * kam.f * (z - kam.z), kam.y + (py - (kam.sy || 0)) * kam.f * (z - kam.z)];
const sekoitaPilvi = (V, k) => ({ ...V, ymp: V.ymp.map((v) => v * (1 - 0.30 * k)), yla: V.yla.map((v) => v * (1 - 0.66 * k)), ala: V.ala.map((v) => v * (1 - 0.45 * k)), keski: V.keski.map((v) => v * (1 - 0.30 * k)), tyla: V.tyla.map((v) => v * (1 - 0.15 * k)), sumuV: V.sumuV.map((v) => v * (1 - 0.35 * k)), tahdet: V.tahdet * (1 - k) });

// ================================================================ ASENNOT
const NAURU = { ...ILMEET.paatos, suuAukko: 0.66, suuKaari: 0.9, suuLeveys: 0.55, leukaAlas: 0.34, kulmaSisa: 0.15, kulmaUlko: 0.35, kulmaKurtistus: 0, luomiAukko: 0.55, alaluomiJannitys: 0.45, poskiJannitys: 0.55, katseY: -0.1 };
const ILO = { ...ILMEET.lepo, suuKaari: 0.45, suuAukko: 0.1, poskiJannitys: 0.3, katseY: 0.1 };
const IHME = { ...sekoita('lepo', 'ihmetys', 0.75), katseY: -0.35 };
const poh = (o) => ({ ...ASENNOT.kavely_kontakti, kE: 0.35, kT: 0.35, ...o, istuinLaji: 'ei' });
const sek3 = (a, b, c, u) => (u < 0.5 ? a.map((v, i) => lerp(v, b[i], u * 2)) : b.map((v, i) => lerp(v, c[i], u * 2 - 1)));
// juoksun vastaliike: käsi taakse, kun saman puolen jalka on edessä; pieni erovinouma, etteivät nyrkit mene päällekkäin ohituksessa
function vastaKadet(a, k) {
  if (k <= 0) return a;
  const q = clamp((a.jE[0] - a.jT[0] + a.jE[1] - a.jT[1]) / 2.2, -1, 1), s = Math.sign(q) * Math.sqrt(Math.abs(q));
  return sekoitaAsento(a, { ...a, vE: [-52 * s - 10, 72, 4], vT: [52 * s + 10, 72, 4], kE: 1, kT: 1, ikE: [0, 0, 0, 0], ikT: [0, 0, 0, 0] }, k);
}
// loikka: L = alastuloja(0 = lähijalka), ilma 0|1, u vaihe
function loikka(h) {
  const { ilma, u } = h; let tuki, vapaa, ly, s1, L;
  if (!ilma) { L = h.i % 2; const e = smoother(0, 1, u);
    tuki = [lerp(0.55, -0.60, u), 0.28 + 0.22 * smooth(0.6, 1, u), lerp(-5, 35, smooth(0.5, 1, u))]; vapaa = [lerp(-1.3, 0.9, e), lerp(1.15, 1.2, e), lerp(55, -5, e)];
    ly = 3.98 - 0.52 * Math.sin(PI * Math.min(1, u * 1.15)); s1 = 8 + 8 * Math.sin(PI * u);
  } else { L = (h.i + 1) % 2;   // ilmassa: L on seuraava alastulojalka, toinen ponnisti
    tuki = sek3([0.9, 1.2, -5], [1.55, 1.05, -12], [0.55, 0.28, -5], u); vapaa = sek3([-0.60, 0.50, 35], [-1.45, 1.05, 58], [-1.3, 1.15, 55], u); ly = 3.98 + 0.12 * Math.sin(PI * u); s1 = 8 - 3 * Math.sin(PI * u);
  }
  const [jE, jT] = L === 0 ? [tuki, vapaa] : [vapaa, tuki];
  return poh({ lx: 0, ly, s1, s2: s1 + 3, jE, jT });
}
// kädet levällään: toinen eteen, toinen taakse, samalla korkeudella hieman olkalinjan alla, kyynärpäät pehmeät
const levalle = (a, k, heilu = 0) => (k <= 0 ? a : sekoitaAsento(a, { ...a, vE: [-66 + heilu, 24, 6], vT: [66 + heilu, 24, 6], kE: 0.3, kT: 0.3, ikE: [0, 0, 0, 0], ikT: [0, 0, 0, 0] }, k));
const seisoo = () => poh({ lx: -0.05, ly: 4.0, s1: 0, s2: -3, kaula: -2, paa: -10, jE: [0.45, 0.28, 0], jT: [-0.40, 0.28, 0], vE: [-10, 18, 6], vT: [10, 18, 6] });
function asentoHetki(j, t) {
  const h = paikka(j, t); let a, ilme, kaanto = 0.62;
  const vikaT = j.loikat[j.loikat.length - 1].t1;
  if (t <= j.t14 + 0.01) {                    // kävely; kokeilu ensimmäisellä lankulla
    a = { ...kavely(((j.vaihe(t) % 1) + 1) % 1), istuinLaji: 'ei' };
    const kok = smoother(j.tK - 0.25, j.tK + 0.05, t) * (1 - smoother(j.kav[0], j.kav[0] + 0.45, t));
    if (kok > 0) { const napu = Math.max(0, Math.sin(PI * clamp((t - j.tK - 0.12) / 0.30, 0, 1))), v0 = a;
      a = sekoitaAsento(v0, poh({ lx: -0.30 + 0.06 * (1 - napu), ly: 3.80, s1: 6, s2: 12, kaula: 14, paa: 20, jE: [1.2, 0.30 + 0.62 * napu, 14 - 4 * napu], jT: [-0.72, 0.28, 0], vE: [-30, 30, 6], vT: [34, 34, 4] }), kok); }
    ilme = sekoita(IHME, sekoita('lepo', 'paatos', 0.4), smoother(j.t0 + 0.9, j.tK + 0.2, t)); ilme = sekoita(ilme, ILO, smoother(j.kav[1], j.kav[1] + 1.2, t));
    const ylos = 1 - smoother(j.tK - 0.5, j.tK + 0.1, t); a.paa += -12 * ylos + 8 * smoother(j.tK - 0.3, j.tK + 0.2, t) * (1 - smoother(j.kav[1], j.kav[1] + 0.8, t)); a.kaula -= 4 * ylos;
    const irt = smoother(j.t14 - 0.55, j.t14, t);   // ennakko ensimmäiseen loikkaan
    if (irt > 0) a = sekoitaAsento(a, loikka({ ilma: 0, u: 1, i: 1 }), irt);
    a = vastaKadet(a, smoother(j.t14 - 0.7, j.t14 + 0.1, t));
  } else if (t < vikaT) {                     // loikat
    const e = j.loikat[h.i], pito = !h.ilma && e && e.pito;
    if (pito) { const q = t - e.t1, kesto = e.irti - e.t1, seis = smooth(0.02, 0.2, q) * (1 - smooth(kesto - 0.3, kesto, q));
      const perus = loikka({ ilma: 0, u: smoother(0, 1, clamp(q / kesto, 0, 1)), i: h.i });
      const tas = poh({ lx: 0, ly: 3.82, s1: 6 + 5 * Math.sin(q * 7), s2: 8 + 6 * Math.sin(q * 7), jE: h.i % 2 ? [-1.1, 1.3, 50] : [0.05, 0.28, 0], jT: h.i % 2 ? [0.05, 0.28, 0] : [-1.1, 1.3, 50] });
      a = sekoitaAsento(perus, tas, seis); }
    else a = loikka(h);
    a = vastaKadet(a, 1); ilme = sekoita(ILO, NAURU, smoother(j.t14, j.t14 + 2.6, t)); a.paa = -4; a.kaula = 4;
  } else if (t < j.iso.t1) {                   // kyykky ja suurin loikka
    const kyy = poh({ lx: 0, ly: 3.05, s1: 24, s2: 30, kaula: 2, paa: -8, jE: [0.35, 0.28, 0], jT: [-0.35, 0.28, 0], vE: [-55, 35, 6], vT: [-30, 30, 6] });
    if (t < j.iso.t0) { const u = (t - vikaT) / (j.iso.t0 - vikaT); a = sekoitaAsento(vastaKadet(loikka({ ilma: 0, u: clamp(u * 3, 0, 1), i: j.loikat.length - 1 }), 1), kyy, smoother(0.25, 0.85, u)); ilme = sekoita(NAURU, ILMEET.paatos, smoother(0.2, 0.8, u) * 0.6); }
    else { const u = h.u, lento = poh({ lx: 0, ly: 4.0, s1: -8, s2: -14, kaula: -8, paa: -16, jE: [1.25, 1.5, -5], jT: [-1.25, 1.05, 45], vE: [-68, 22, 6], vT: [64, 24, 6] });
      const lasku = poh({ lx: -0.1, ly: 3.25, s1: 16, s2: 22, kaula: 4, paa: -2, jE: [0.45, 0.28, 0], jT: [-0.40, 0.28, 0], vE: [-60, 26, 6], vT: [62, 26, 6] });
      a = sekoitaAsento(sekoitaAsento(kyy, lento, smoother(0, 0.22, u)), lasku, smoother(0.72, 1, u));
      const kiinni = smoother(0.12, 0.35, u) * (1 - smoother(0.86, 1, u)); ilme = sekoita(NAURU, { ...NAURU, luomiAukko: 0, suuAukko: 0.55, leukaAlas: 0.3 }, kiinni); }
  } else if (t < j.tS) {                       // alastulo, naurava kävely, juoksu, hidastus
    const d = t - j.iso.t1, m = ((j.jat.x(t) - j.iso.x1) / I.KAVELY_M) % 1;
    const lasku = poh({ lx: -0.1, ly: 3.25, s1: 16, s2: 22, kaula: 4, paa: -2, jE: [0.45, 0.28, 0], jT: [-0.40, 0.28, 0], vE: [-60, 26, 6], vT: [62, 26, 6] });
    const kv = { ...kavely(m < 0 ? m + 1 : m), istuinLaji: 'ei' };
    const ylos = poh({ lx: -0.05, ly: 4.0, s1: 0, s2: -3, kaula: -2, paa: -10, jE: [0.45, 0.28, 0], jT: [-0.40, 0.28, 0], vE: [-14, 30, 6], vT: [14, 30, 6] });
    a = sekoitaAsento(lasku, ylos, smoother(0.1, 0.9, d)); a.ly -= 0.25 * Math.max(0, Math.sin(PI * clamp(d / 0.45, 0, 1)));
    a = sekoitaAsento(a, kv, smoother(1.0, 1.7, d));
    a.s1 += 2 * Math.sin(d * 9) * (1 - smoother(1.2, 2.4, d)); a.s2 += 3 * Math.sin(d * 9) * (1 - smoother(1.2, 2.4, d));   // nauru hytkyttää
    const v = j.jat.v(t), juo = smoother(0.9, 2.3, v);
    if (juo > 0) { const r = juoksu(j.jat.x(t) / I.JUOKSU_M, { ilo: 1 }); a = sekoitaAsento(a, r, juo); a = vastaKadet(a, juo); }
    a = sekoitaAsento(a, seisoo(), smoother(j.tS - 0.45, j.tS, t));
    const hyy = smoother(j.tNO, j.tNO + 0.8, t);
    ilme = sekoita(NAURU, { ...sekoita('lepo', 'ihmetys', 0.5), katseY: -0.55, suuKaari: -0.05 }, hyy); ilme = sekoita(ilme, ILMEET.uhma, smoother(j.tA31 - 0.5, j.tA31 + 0.25, t));
    a.paa += -16 * hyy * (1 - smoother(j.tA31 - 0.5, j.tA31 + 0.2, t)); a.kaula -= 4 * hyy * (1 - smoother(j.tA31 - 0.5, j.tA31 + 0.2, t));
  } else {                                     // tömistys, katkeaminen
    const A = j.astu, jalka = (E) => { let x = j.xs + (E ? 0.11 : -0.096), ed = j.tS;
      for (const s of A) { if (s.E !== E) { ed = s.t; continue; } if (t >= s.t) { x = s.x; ed = s.t; continue; }
        const u = clamp((t - ed - 0.06) / (s.t - ed - 0.06), 0, 1), n = s.voima, ylos = (0.35 + 1.15 * n) * clamp((s.t - ed) / 0.7, 0.45, 1) * Math.sin(PI * Math.min(1, u / 0.78) * 0.5) * (1 - smooth(0.80, 1, u));
        return { x: lerp(x, s.x, smoother(0.05, 0.85, u)), y: ylos, k: -18 * smooth(0.3, 0.8, u) * (1 - smooth(0.85, 1, u)), u, n }; }
      return { x, y: 0, k: 0 }; };
    const E = jalka(true), T = jalka(false), rel = (q) => [(q.x - h.x) / H, 0.28 + q.y, q.k], ylh = Math.max(E.y, T.y);
    const viim = A.filter((s) => s.t <= t).pop(), isku = viim ? Math.exp(-(t - viim.t) / 0.14) * viim.voima : 0;
    const raivo = smooth(j.tA31, j.tB - 0.6, t);
    a = poh({ lx: 0, ly: 3.92 - 0.42 * isku, s1: 8 + 8 * raivo + 8 * isku, s2: 11 + 10 * raivo + 10 * isku, kaula: 14 + 4 * raivo, paa: 8 + 6 * isku, olat: 0.2 + 0.2 * raivo, jE: rel(E), jT: rel(T),
      vE: [lerp(-26, 34, smoother(0, 1, T.y > 0 ? 1 : 0)), 50 + 20 * raivo, 0], vT: [10, 60, 0], kE: 1, kT: 1 });
    const hE = smoother(0, 0.9, E.y), hT = smoother(0, 0.9, T.y); a.vE = [-14 + 44 * hT - 30 * hE - 14 * ylh * 0.2, 52 + 14 * raivo, 0]; a.vT = [-6 + 44 * hE - 26 * hT, 52 + 14 * raivo, 0];
    ilme = sekoita(ILMEET.uhma, { ...ILMEET.raivo, suuAukko: 0.3, luomiAukko: 0.45, katseY: 0.35 }, raivo);
    a = sekoitaAsento(seisoo(), a, smoother(j.tS, j.tS + 0.35, t));
    const d = t - (j.tB - 0.03);
    if (d >= 0) {                              // lähijalka polveen asti veteen, toinen polvi lankulle
      const k = smoother(0, 0.30, d), rauha = smoother(0.12, 0.55, d);
      const polvi = poh({ lx: -0.5, ly: 1.3, s1: 18, s2: 30, kaula: 18, paa: 16, olat: 0.1, jE: [0.9, -2.4, 6], jT: [-3.9, 0.35, 170], vE: [-48, 38, 8], vT: [52, 40, 8], kE: 0.2, kT: 0.2 });
      a = sekoitaAsento(a, polvi, k);
      a = sekoitaAsento(a, { ...a, s1: 40, s2: 74, kaula: 62, paa: 48, olat: 0.3, ikE: [1.55, -0.18, 96, 1], ikT: [2.3, 0.32, 92, 1], kE: 5, kT: 5, kPeiliE: 0.295, kPeiliT: 0.705 }, rauha);   // kädet tukeutuvat lankkuun, ryhti romahtaa
      ilme = sekoita(sekoita(ILMEET.raivo, ILMEET.ihmetys, smooth(0, 0.14, d)), { ...ILMEET.orpo, katseY: 0.6 }, smoother(0.35, 1.05, d));
    }
    a.zT = 0;
  }
  a.ilme = ilme; a.kaanto = kaanto; a.istuinLaji = 'ei'; a.zT = 0;
  return a;
}

// ================================================================ MAAILMA
function suoMaailma(S, t, tr, kam, o = {}) {
  const j = jana(S), h = paikka(j, t), pilvi = smoother(j.tNO - 0.15, j.tNO + 1.1, tr), avaus = smoother(j.t0 + 0.02, j.t0 + 1.02, tr);
  const V0 = VALO.kuu, V = sekoitaPilvi(sekoitaPilvi(V0, 1.0 * (1 - avaus)), pilvi);
  const front = lerp(-16, 34, smoother(j.t0 + 0.02, j.t0 + 1.15, tr)), hx = (x) => clamp((front - x) / 5 + 0.5, 0, 1), valo = (x) => { const k = tr > j.t0 + 1.3 ? 1 : hx(x); return [lerp(0.55, 1, k), lerp(0.60, 1, k), lerp(0.74, 1, k)]; };
  // hahmo
  const notk = h.y > 0.02 ? 0 : notko(j, h.x + 0.1, tr), hy = Y + h.y - notk, a = asentoHetki(j, tr), d = tr - (j.tB - 0.03), htr = paikka(j, tr);
  const lamppu = 0.35 + 0.65 * Math.max(1 - avaus, smoother(j.tNO, j.tNO + 1.0, tr));
  const k = kullervo('suo', tr, { x: h.x, y: hy, z: ZH, asento: a, suunta: 1, lamppu, kuura: 0.10, marka: d > 0 ? smooth(0, 0.3, d) : 0, iso: o.iso, omavalo: o.omavalo ?? 0.17, savy: valo(h.x), leikkaa: d > 0 ? [[-3, -3, 3, -0.235]] : undefined, tuuli: Math.min(1, 0.12 + (j.jat.v ? 0 : 0)) });
  // kuu ja pilvet (kuvaruudun paikka pysyy: kuu on kaukana)
  const ZK = 129, D = ZK - kam.z, [kx, ky] = ruutu(kam, o.kuuX ?? -0.95, o.kuuY ?? 0.50, ZK), kr = (o.kuuR ?? 0.17) * kam.f * D;
  const kuuK = lerp(0.04, 1, smoother(j.t0 + 0.05, j.t0 + 0.85, tr)) * (1 - smoother(j.tNO, j.tNO + 0.9, tr));
  const pilvet = [];
  const pv = (nimi, s, px, py, pw, ph, alfa, z = 128) => { if (alfa < 0.01) return; const [x, y] = ruutu(kam, px, py, z), W = pw * kam.f * (z - kam.z), Hh = ph * kam.f * (z - kam.z); pilvet.push({ l: 'kuva', kuva: kuva('suo_pilvi' + nimi, 1400, 420, pilviKuva(s)), x, y: y - Hh / 2, z, w: W, h: Hh, alfa, omavalo: 1, sumuK: 0 }); };
  if (pilvi > 0) { const e = smoother(j.tNO - 0.1, j.tNO + 0.95, tr); pv('B', 5, lerp(-3.0, (o.kuuX ?? -0.95), e), (o.kuuY ?? 0.50), 1.8, 0.75, Math.min(1, e * 2.5));
    for (const [i, px, py, pw, ph] of [[0, -0.4, 0.82, 3.0, 0.75], [1, 1.2, 0.55, 2.6, 0.6], [2, -1.6, 0.20, 2.2, 0.42], [3, 0.5, 0.26, 2.4, 0.40], [4, 1.7, 0.90, 2.0, 0.7]]) pv('C' + i, 11 + i, px - 1.4 * (1 - smoother(j.tNO, j.tNO + 3.5, tr)) + 0.02 * (tr - j.tNO), py, pw, ph, 0.92 * smoother(j.tNO + 0.15 * i, j.tNO + 1.6 + 0.2 * i, tr), 127.5 - i * 0.05); }
  // kaukaisuus
  const kauas = [vaaraTaso('suo_a', 25, -0.6, 122, 300, 11, { kerros: 1, siemen: 4, puut: 0.05, jyrkka: 0.20 }), vaaraTaso('suo_b', 10, -0.5, 104, 260, 6.2, { kerros: 2, siemen: 9, puut: 0.34, jyrkka: 0.07, taajuus: 1.7 })];
  // maa: hanki, sulat, vesiura
  const alue = 0.37 * 1.9 * (-kam.z + 20), maat = [maaTaso('suo_kauko', [-90, 12, 140, 103], 103.5, { px: 3000, piirto: hanki, verkko: [60, 40], timantti: 0.3, sumuK: 0.35 })];
  for (let n = Math.floor((kam.x - alue) / 24); n <= Math.floor((kam.x + alue) / 24); n++) maat.push({ l: 'maa', z: 103, rect: [n * 24, -12, (n + 1) * 24 + 0.02, 12.05], kuva: kuva('suo_hanki' + (n & 1), 2048, 2048, hanki), verkko: [24, 24], timantti: 0.7 });
  const silmat = SILMAT.filter(([x, z]) => Math.abs(x - kam.x) < 0.37 * 2.1 * (z - kam.z) + 3).map(([x, z, w, dz, s]) => ({ l: 'maa', z: 102 - 0.001 * s, mk: [0.004, 0, 0, 0], rect: [x - w / 2, z - dz / 2, x + w / 2, z + dz / 2], kuva: kuva('suo_silma' + s, 512, 320, silma(40 + s)), verkko: [2, 6], sumuK: 0.3 }));
  const urat = []; for (let n = Math.floor((kam.x - 0.37 * 2 * (2 - kam.z) - 2) / URA); n <= Math.floor((kam.x + 0.37 * 2 * (2 - kam.z) + 2) / URA); n++) urat.push({ l: 'maa', z: 101, mk: [0.008, 0, 0, 0], rect: [n * URA, -1.2, (n + 1) * URA, 2.2], kuva: kuva('suo_ura' + n, 2048, 720, ura(n)), verkko: [8, 8], sumuK: 0 });
  // kuunvalo pyyhkäisee suolle vasemmalta oikealle: varjon reuna liukuu pois
  if (tr < j.t0 + 1.35) maat.push({ l: 'maa', z: 100.5, mk: [0.012, 0, 0, 0], rect: [front - 5, -12, front + 75, 103], kuva: kuva('suo_pimea', 1024, 64, (c, w, h) => { c.fillStyle = lg(c, 0, 0, w, 0, [[0, 'rgba(4,9,30,0)'], [0.125, 'rgba(4,9,30,0.55)'], [1, 'rgba(4,9,30,0.55)']]); c.fillRect(0, 0, w, h); }), verkko: [40, 30], sumuK: 0 });
  // kasvusto
  const kasvit = KASVIT.filter((q) => q.z > kam.z + 1.2 && Math.abs(q.x - kam.x) < 0.37 * 2.0 * (q.z - kam.z) + 3).map((q) => {
    if (q.t === 'manty') return manty2(q.s, q.x, 0, q.z, q.h, MANTYV, { sumuK: 0.8, savy: valo(q.x), pieni: q.h < 2.2 });
    if (q.t === 'kelo') return { l: 'kuva', kuva: kuva('suo_kelo' + q.s, 600, 1400, KELO(q.s)), x: q.x, y: -0.03, z: q.z, w: q.h * 0.43, h: q.h, savy: valo(q.x), til: 0.3, sumuK: 0.8 };
    if (q.t === 'heina') return { l: 'kuva', kuva: kuva('suo_heina' + (q.s % 4), 300, 220, HEINA(q.s % 4)), x: q.x, y: -0.015, z: q.z, w: q.w, h: q.w * 0.73 * (q.z < 0 ? 0.75 : 1), savy: valo(q.x), til: 0.3 };
    return { l: 'kuva', kuva: kuva('suo_matas' + q.s, 600, 260, MATAS(q.s)), x: q.x, y: -0.015, z: q.z, w: q.w, h: q.w * 0.36, savy: valo(q.x), til: 0.3 };
  });
  const metsa = KUUSET.filter(([x, z]) => Math.abs(x - kam.x) < 0.37 * 2.0 * (z - kam.z) + 4).map(([x, z, hh, s]) => kuusiTaso(s, x, 0, z, hh, { savy: valo(x).map((v) => v * 0.8) }));
  // alastulot: kuurapöllähdys ja kimallukset, jotka jäävät jonoksi ja sammuvat
  const kuurat = [], sammu = 1 - smoother(j.tNO - 0.05, j.tNO + 0.6, tr);
  j.osumat.forEach((q, i) => {
    const d0 = tr - q.t; if (d0 < -0.001 || d0 > 4.5 || (q.tomi && tr > j.tB - 0.05)) return;
    if (d0 < 1.6) kuurat.push(...haalenna(q.tomi ? 0.35 : 1, pollahdys(q.x, Y + 0.015, ZH - 0.02, tr, q.t - 0.02, q.tomi ? 0.14 + 0.08 * q.v : 0.20 + 0.14 * q.v, { n: Math.round(12 + 18 * q.v), siemen: i + 3, k: q.tomi ? 0.28 : Math.min(1, 0.42 + 0.35 * q.v), yla: 0.8, kesto: q.v > 1 ? 2.6 : 1.3 })));
    if (!q.tomi && sammu > 0.01) for (let n = 0; n < Math.round(3 + 4 * q.v); n++) { const r1 = hash1(i * 31 + n * 7 + 1), r2 = hash1(i * 17 + n * 13 + 2), r3 = hash1(i * 11 + n * 5 + 3); const al0 = Math.min(1, d0 / 0.05) * Math.exp(-d0 / (1.3 + r3)) * sammu * (0.65 + 0.35 * Math.sin(tr * (7 + 5 * r2) + n * 2));
      kuurat.push(...kimalle(q.x + (r1 - 0.5) * 0.75, Y + 0.02 + 0.20 * r2 * smooth(0, 0.4, d0) * (1 - smooth(0.5, 2.0, d0)), -0.01 - 0.01 * r3, 0.011 + 0.014 * r3, al0)); }
  });
  // ponnistus: kuura nousee pilvenä jalan alta
  j.loikat.forEach((l, i) => { const d0 = tr - l.t0; if (d0 >= 0 && d0 < 1.3) kuurat.push(...pollahdys(l.x0 + 0.05, Y + 0.015, ZH - 0.02, tr, l.t0 - 0.02, 0.24, { n: 16, siemen: i + 40, k: 0.6, yla: 0.8, kesto: 1.3 })); });
  // kuura kimaltaa kaksi kertaa tahdissa: 4:30,7 alkaen hänen edessään, 4:34,2 alkaen askelten alla, 4:47,4 asti
  const k0 = aika('triangeli_2'), k1 = k0 + 3.5, k2 = aika('kaanon_huippu') + 0.3;
  j.isk.forEach((ti, i) => { const d0 = tr - ti; if (ti < k0 - 0.05 || ti > k2 || d0 < 0 || d0 > 0.6) return;
    const edessa = ti < k1 - 0.1, hx0 = paikka(j, ti).x, a0 = smooth(0, 0.04, d0) * Math.exp(-d0 / 0.2), n = edessa ? 34 : 16;
    for (let m = 0; m < n; m++) { const r1 = hash1(i * 37 + m * 7 + 5), r2 = hash1(i * 19 + m * 11 + 6), r3 = hash1(i * 23 + m * 3 + 7);
      const x = edessa ? Math.max(hx0 + 0.45, -1.7) + (m + r1) / n * 4.6 : hx0 - 0.55 + (m + r1) / n * 1.25;
      kuurat.push(...kimalle(x, Y + 0.012 + 0.03 * r2, m % 3 ? 0.02 + 0.2 * r2 : 0.5 + 0.2 * r2, 0.016 + 0.020 * r3, a0 * (0.75 + 0.5 * r3))); } });
  j.ponn.forEach((q, i) => { const d0 = tr - q.t; if (d0 < 0 || d0 > 1.4) return;
    kuurat.push(...pollahdys(q.x, Y + 0.02, ZH - 0.02, tr, q.t, 0.42, { n: 30, siemen: i + 70, k: 1, yla: 1.1, kesto: 1.4 }));
    for (let m = 0; m < 16; m++) { const r1 = hash1(i * 41 + m * 7 + 8), r2 = hash1(i * 43 + m * 11 + 9); kuurat.push(...kimalle(q.x + (r1 - 0.5) * 0.9 * (0.4 + d0), Y + 0.03 + 0.55 * r2 * Math.sin(PI * Math.min(1, d0 / 1.2)), ZH - 0.05, 0.014 + 0.012 * r1, (1 - d0 / 1.4) * sammu)); } });
  // suurimman loikan alastulo: koko lankun kuura leijuu
  const dL = tr - j.iso.t1;
  const kesto = 4.0;   // 4:51,8 asti
  if (dL > 0 && dL < kesto) for (let n = 0; n < 150; n++) { const r1 = hash1(n * 7 + 901), r2 = hash1(n * 13 + 902), r3 = hash1(n * 19 + 903), e = 1 - Math.exp(-dL / 0.45); const x = lerp(j.iso.x1, htr.x, smoother(0.3, 1.6, dL)) + (r1 - 0.5) * 2.3, y = Y + 0.02 + (0.2 + 1.9 * r2) * e - 0.025 * dL * dL * r3, al0 = (1 - 0.35 * dL / kesto) * (1 - smooth(kesto - 0.6, kesto, dL)) * (0.6 + 0.4 * Math.sin(tr * (5 + 6 * r3) + n)) * sammu; if (y > Y) kuurat.push(...kimalle(x, y, ZH, 0.009 + 0.012 * r3, al0).map((q) => ({ ...q, z: n % 6 ? ZH + 0.08 + 0.001 * n : ZH - 0.05, jz: undefined }))); }
  // juoksun kuurapyörre
  if (tr > j.tLE && tr < j.tNO + 1.2) for (let i = 0; i < 30; i++) { const te = Math.floor(tr / 0.085) * 0.085 - i * 0.085, age = tr - te; if (te < j.tLE || j.jat.v(te) < 1.6 || age > 1.5) continue; const xe = j.jat.x(te) - 0.25, f = 1 - age / 1.5;
    kuurat.push({ l: 'kehra', x: xe, y: Y + 0.08 + 0.22 * age, z: ZH + 0.05, r: 0.14 + 0.30 * age, ry: 0.10 + 0.20 * age, v: [0.78, 0.86, 1.0, 0.55 * f * f * sammu + 0.10 * f], pot: 1.5, lisa: 0.2 });
    for (let n = 0; n < 8; n++) { const q = hash1(Math.round(te / 0.085) * 7 + n * 31), ang = q * 6.28 + age * 6; kuurat.push(...kimalle(xe + Math.cos(ang) * (0.14 + 0.34 * age), Y + 0.32 + Math.sin(ang) * (0.18 + 0.30 * age), ZH - 0.05 - 0.001 * n, 0.022, f * sammu)); } }
  // katkeaminen: roiske, renkaat, tikut
  const roiske = [], bx = j.xB - 0.15;
  if (d >= 0) {
    for (let i = 0; i < 46; i++) { const r1 = hash1(i * 3 + 41), r2 = hash1(i * 5 + 42), r3 = hash1(i * 7 + 43), vx = (r1 - 0.5) * 2.4, vy = 1.1 + 2.3 * r2, x = bx + 0.12 * (r1 - 0.5) + vx * d * 0.6, y = 0.01 + vy * d - 4.9 * d * d; if (y < 0) continue; roiske.push({ l: 'kehra', x, y, z: ZH - 0.06 - 0.001 * i, r: 0.006 + 0.010 * r3, ry: 0.014 + 0.026 * r3, v: [0.50, 0.66, 1.0, 0.95], pot: 0.6, lisa: 0.25 }); }
    for (let i = 0; i < 9; i++) { const r1 = hash1(i * 11 + 5), r2 = hash1(i * 9 + 6), x = bx + (r1 - 0.5) * (0.5 + 1.8 * d), y = Y + (0.9 + 1.4 * r2) * d - 4.9 * d * d; if (y < 0.02 || d > 0.9) continue; roiske.push({ l: 'kuva', kuva: kuva('suo_tikku', 120, 26, (c, w, h) => { c.fillStyle = '#B7B4B4'; c.beginPath(); c.moveTo(0, h / 2); c.lineTo(w * 0.45, 3); c.lineTo(w, h / 2); c.lineTo(w * 0.55, h - 3); c.fill(); }), x, y, z: -0.03, w: 0.06 + 0.06 * r1, h: 0.016, kier: r2 * 6 + d * (8 - 16 * r1), kesk: [x, y], omavalo: 0.35, sumuK: 0 }); }
    const rengas = kuva('suo_rengas', 512, 512, (c, w) => { for (const [r, lev, a] of [[0.47, 9, 0.9], [0.37, 6, 0.55], [0.27, 4, 0.3]]) { c.strokeStyle = `rgba(170,200,250,${a})`; c.lineWidth = lev; c.beginPath(); c.arc(w / 2, w / 2, w * r, 0, 2 * PI); c.stroke(); } });
    for (let i = 0; i < 4; i++) { const q = d - 0.02 - 0.24 * i; if (q < 0 || q > 2.2) continue; const rr = 0.20 + 0.75 * q; let zf = -9; for (let n = -10; n <= 10; n++) zf = Math.max(zf, uraReuna(bx + rr * n / 10, 0)); roiske.push({ l: 'leima', kuva: rengas, z: 0.95 - 0.001 * i, x: bx, pz: ZH, w: rr * 2, d: Math.min(rr * 1.25, 2 * (ZH - zf - 0.08)), mk: [0.012, 0, 0, 0], alfa: 0.55 * (1 - q / 2.2) }); }
    // märkä reuna veden pinnassa säären ympärillä
    roiske.push({ l: 'kehra', x: bx + 0.02, y: 0.018, z: ZH - 0.03, r: 0.14, ry: 0.022, v: [0.60, 0.74, 1.0, 0.7 * smooth(0.04, 0.2, d)], pot: 0.8, lisa: 0.2 });
  }
  // jokaisella tömistyksellä vesi loiskahtaa lankun reunojen yli, joka kerralla korkeammalle; rengas vedessä
  j.osumat.forEach((q, i) => { const d0 = tr - q.t; if (!q.tomi || d0 < 0 || d0 > 1.0 || d >= 0) return;
    const hm = 0.45 + 0.75 * q.voima * q.voima, v0 = Math.sqrt(2 * G * hm);
    for (let m = 0; m < 44; m++) { const r1 = hash1(i * 61 + m * 3 + 1), r2 = hash1(i * 67 + m * 5 + 2), r3 = hash1(i * 71 + m * 7 + 3), s = m % 2 ? 1 : -1;
      const x = q.x + s * (0.08 + 0.30 * r1) + s * (0.2 + 0.5 * r3) * d0, y = v0 * (0.55 + 0.45 * r2) * d0 - 0.5 * G * d0 * d0; if (y < 0) continue;
      roiske.push({ l: 'kehra', x, y, z: m % 4 < 3 ? -0.07 - 0.001 * m : 0.38, r: 0.008 + 0.012 * r3, ry: 0.016 + 0.030 * r3, v: [0.72, 0.84, 1.0, 0.95], pot: 0.6, lisa: 0.3 }); }
    for (const s of [-1, 1]) roiske.push({ l: 'kehra', x: q.x + s * (0.22 + 0.4 * d0), y: 0.012, z: -0.09, r: 0.16 + 0.3 * d0, ry: 0.018, v: [0.66, 0.80, 1.0, 0.7 * (0.4 + 0.6 * q.voima) * Math.max(0, 1 - d0 / 0.8)], pot: 0.8, lisa: 0.2 }); });
  // keila: heikko kuutamossa, ainoa valo pilven alla; lankun katsominen suuntaa sen
  const kk = lamppu < 0.4 ? 0.07 : lerp(0.25, 0.95, smoother(j.tNO, j.tNO + 1.2, tr)) * (tr < j.t0 + 1.2 ? 1 - 0.7 * avaus : 1);
  const kulma = tr > j.tA31 - 0.6 ? lerp(-0.25, -0.73, smoother(j.tA31 - 0.6, j.tA31 + 0.15, tr)) : k.katse, kk2 = Math.min(kulma, tr > j.tNO ? 0.1 : 0.2), ke = keila(k.otsa, kk2, Math.min(3.6, 1.18 * (k.otsa[1] - Y) / Math.max(0.05, -Math.sin(kk2))), kk, { valo: 0.55 * pilvi });
  if (ke.tasot[1]) ke.tasot[1] = { ...ke.tasot[1], r: 0.13, v: ke.tasot[1].v.map((v) => v * 0.55) };
  // kuutamossa ei näy keilaa (lisäävä lämmin kartio näyttää sinisellä taivaalla ruskealta savulta); pimeässä se näkyy
  const yo = Math.max(1 - avaus, smoother(j.tNO, j.tNO + 1.0, tr)), maahan = smooth(0.4, 0.7, -kk2);
  if (ke.tasot[0]) ke.tasot[0] = { ...ke.tasot[0], savy: ke.tasot[0].savy.map((v) => v * yo * (1 - maahan)) };
  // lankkuun suunnattu keila: kartio lampusta valoläiskään, päättyy lankun pintaan
  if (maahan > 0.01) roiske.push(kartio(kam, k.otsa, [k.otsa[0] + (k.otsa[1] - Y) / Math.tan(-kk2), Y, ZH - 0.2], 0.40, kk * yo * maahan));
  // valoläiskä siinä, missä keila osuu lankkuun
  const osuu = kk2 < -0.4 ? smooth(0.4, 0.7, -kk2) * kk * pilvi : 0;
  if (osuu > 0.01) roiske.push({ l: 'kehra', x: k.otsa[0] + (k.otsa[1] - Y) / Math.tan(-kk2), y: Y + 0.01, z: ZH - 0.2, r: 0.55, ry: 0.065, v: [1.0, 0.84, 0.55, 0.42 * osuu], pot: 1.4, lisa: 0.5 });
  const korttiTaso = k.tasot, varj = d < 0 ? varjot(korttiTaso, { ...VARJO, k: VARJO.k * kuuK }) : [];
  const huu = hengitys(k.suu, 1, t, { vali: o.hengitys ?? (tr < j.t14 ? 2.1 : 0.95), k: 0.65, koko: o.huuru ?? 0.75, alku: j.t0 + 0.2 });
  return maailma(V, MAA, [
    taivas(V, 130, -0.5, 70, { x: kam.x, tahdet: 1 }),
    kuuK > 0.004 && kuuTaso(kx, ky, ZK, kr, kuuK), pilvet, kauas, maat, silmat, urat, kasvit, metsa, pitkokset(j, t, tr, kam, valo), varj, korttiTaso, kuurat, roiske, ke.tasot, huu, o.lisat,
  ], ke.pisteet);
}
// keila lampusta a läiskään b (puolileveys r): päät lasketaan kartion tasoon kameran perspektiivistä
function kartio(kam, a, b, r, k) {
  const z = a[2] - 0.02, q = (z - kam.z) / (b[2] - kam.z), bx = kam.x + (b[0] - kam.x) * q, by = kam.y + (b[1] - kam.y) * q, rr = r * q;
  const x0 = Math.min(a[0], bx - rr) - 0.08, x1 = Math.max(a[0], bx + rr) + 0.08, y0 = by - 0.10, y1 = a[1] + 0.10, W = 512, Hh = 512;
  const X = (x) => (x - x0) / (x1 - x0) * W, Yc = (y) => (y1 - y) / (y1 - y0) * Hh;
  const ku = elava('suo_kartio', W, Hh, [x0, x1, y0, y1, a[0], a[1], bx, by].map((v) => v.toFixed(3)).join(), (c) => {
    c.filter = 'blur(5px)'; c.fillStyle = lg(c, X(a[0]), Yc(a[1]), X(bx), Yc(by), [[0, 'rgba(255,236,190,0.85)'], [0.25, 'rgba(255,236,190,0.50)'], [1, 'rgba(255,236,190,0.34)']]);
    c.beginPath(); c.moveTo(X(a[0] - 0.015), Yc(a[1] + 0.02)); c.lineTo(X(a[0] + 0.02), Yc(a[1] - 0.005)); c.lineTo(X(bx + rr), Yc(by)); c.quadraticCurveTo(X(bx), Yc(by - 0.09), X(bx - rr), Yc(by)); c.closePath(); c.fill(); c.filter = 'none'; });
  return { l: 'kuva', kuva: ku, x: (x0 + x1) / 2, y: y0, z, w: x1 - x0, h: y1 - y0, omavalo: 1, lisaava: true, savy: ker([1, 0.90, 0.66], 0.62 * k), sumuK: 0, jarj: 6 };
}
const haalenna = (a, ts) => (a === 1 ? ts : ts.map((q) => ({ ...q, v: [q.v[0], q.v[1], q.v[2], q.v[3] * a] })));
// kimallus: kylmä kuusisakarainen kiiltopiste
const kimalle = (x, y, z, r, a) => (a < 0.03 ? [] : [{ l: 'kuva', kuva: kuva('suo_kimalle', 128, 128, (c, w) => { c.translate(w / 2, w / 2); c.fillStyle = rg(c, 0, 0, 0, w * 0.5, [[0, 'rgba(255,255,255,1)'], [0.12, 'rgba(220,235,255,0.8)'], [0.35, 'rgba(150,190,255,0.18)'], [1, 'rgba(150,190,255,0)']]); c.beginPath(); c.arc(0, 0, w * 0.5, 0, 2 * PI); c.fill(); c.fillStyle = 'rgba(235,244,255,0.95)'; for (let i = 0; i < 3; i++) { c.rotate(PI / 3); c.beginPath(); c.moveTo(-w * 0.48, 0); c.lineTo(0, -w * 0.03); c.lineTo(w * 0.48, 0); c.lineTo(0, w * 0.03); c.fill(); } }), x, y: y - r * 2, z, jz: -0.5, w: r * 4, h: r * 4, omavalo: 1, lisaava: true, alfa: Math.min(1, a), savy: [1.3, 1.45, 1.8], sumuK: 0 }]);

// ================================================================ OTOKSET
const kam = (x, y, z, sy, kohd, aukko = 4) => ({ x, y, z, f: 0.37, sy, kohd, aukko });
const tee = (f) => (S, t, tr, o) => { const j = jana(S), { kam: k, ...op } = f(j, t, tr, o); return { maailma: suoMaailma(S, t, tr, k, op), kam: k }; };
const o8A = tee((j, t) => { const u = smooth(j.t0, j.tK, t); return { kam: kam(lerp(-0.95, -0.75, u), 2.3, lerp(-7.4, -7.0, u), -0.08, 8), kuuX: -0.55, kuuY: 0.48 }; });
const o8B = tee((j, t) => ({ kam: kam(lerp(-1.25, -0.55, smooth(j.tK, j.kav[2] + 0.4, t)), 1.30, -3.75, 0.06, 3.9, 5), kuuX: -1.10, kuuY: 0.52 }));
const o8C = tee((j, t) => { const t0 = aika('kaanon_fis') + 2.25, u = smooth(t0, j.t15 - 0.5, t), z = lerp(-5.5, -4.6, smooth(j.t14 + 3, j.t15, t));
  // liuku seuraa häntä tasaisesti: keskiarvo ±0,5 s ikkunasta
  let x = 0; for (let i = -4; i <= 4; i++) x += paikka(j, t + i * 0.13).x; x /= 9;
  return { kam: kam(x + lerp(0.2, 0.7, u), 1.62, z, 0.02, ZH - z, 4), kuuX: -0.95, kuuY: 0.50 }; });
const APEX = (j) => (j.iso.x0 + j.iso.x1) / 2;
const o8D = tee((j, t) => { const x = APEX(j) + 0.95 + 0.25 * (paikka(j, Math.min(t, j.iso.t1)).x - APEX(j)); return { kam: kam(x, 0.95, -5.3, -0.27, 5.4, 3), kuuX: -0.52, kuuY: 0.36, kuuR: 0.40, omavalo: 0.34 }; });
const oLahi = tee((j, t) => { const x = paikka(j, t).x, u = smooth(j.iso.t1 + 0.9, j.iso.t1 + 2.4, t); return { kam: kam(x + lerp(0.16, 0.20, u), 1.86, lerp(-1.45, -1.55, u), 0.0, ZH + 1.55, 6), iso: { k: 2.0, x: 0.08, y: 1.45 }, kuuX: -1.10, kuuY: 0.55, omavalo: 0.26, hengitys: 1.0, huuru: 0.45 }; });
const o8E = tee((j, t) => { const x = paikka(j, t).x, u = smooth(j.iso.t1 + 0.4, j.tLE, t); return { kam: kam(x + lerp(0.30, 0.45, u), 1.32, lerp(-3.15, -3.45, u), 0.0, ZH + 3.4, 5), kuuX: -1.05, kuuY: 0.52, omavalo: 0.24, hengitys: 1.0, huuru: 0.65 }; });
const o8F = tee((j, t) => { let x = 0; for (let i = -3; i <= 3; i++) x += paikka(j, t + i * 0.2).x; x /= 7; const u = smooth(j.tLE, j.tNO + 1, t); return { kam: kam(x + lerp(0.5, 0.9, u), lerp(1.45, 1.35, u), lerp(-5.6, -4.9, u), -0.06, 5.2, 4), kuuX: -0.95, kuuY: 0.50 }; });
const lahiF = (j, t) => { const x = paikka(j, Math.min(t, j.tB)).x; return { kam: kam(lerp(x, paikka(j, j.tA31 + 0.2).x + 1.15, 0.35) + 0.45, 0.92, lerp(-3.35, -3.1, smooth(j.tA31, j.tB, t)), -0.06, 3.3, 4), kuuX: -0.95, kuuY: 0.50 }; };
export const otokset = [
  { id: '8A', alku: 'fis_urkupiste', f: o8A },
  { id: '8B', alku: 'kaanon_fis', f: o8B },
  { id: '8C', alku: ['kaanon_fis', 2.25], f: o8C },
  { id: '8D', alku: ['triangeli_trilli', -1.55], f: o8D },          // hieman ennen ponnistusta (subito_f_015)
  { id: '8Dl', alku: ['triangeli_trilli', 0.95], f: oLahi },         // lähikuva sivulta: nauravat kasvot, kuura leijuu
  { id: '8Dk', alku: ['triangeli_trilli', 2.4], f: o8E },           // kokokuva: naurava kävely lankuilla
  { id: '8E', alku: 'fis_leimahdus', f: o8F },
  { id: '8F', alku: ['fis_notkahdus', 1.35], f: tee(lahiF) },       // aksentti_A_031: keila näyttää lankun
  { id: '8G', alku: 'isku_fis', f: tee(lahiF) },
];
