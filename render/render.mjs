// Renderöinti: Puppeteer kutsuu seek(t) ruutu kerrallaan ja putkittaa kuvat ffmpegille.
//   node render/render.mjs --data build/mono1 --out runs/<ajo>/renders/video.mp4
//        [--start 0] [--end 60] [--workers 3] [--fade-out 3.5] [--chunk 40] [--audio <wav>] [--gamma 0.85]
//   --fade-out S: kuva JA ääni häivytetään mustaan viimeisten S sekunnin aikana (kuva kohtauksen jälkikäsittelyssä)
//   --gamma G: toimitusgamma (keskisävyjen nosto luminanssista, musta >= 2 %, kekäleen sävy ennallaan); oletus 1 = ei muutosta
//   node render/render.mjs --data build/mono1 --stills 5,40,59 [--debug 1] [--dir output/stills]
//   --page visual/<kohtaus>/index.html valitsee kohtauksen (oletus visual/index.html; visual/ kirjoitetaan vaiheessa 8)
//   Ääniraita on oletuksena <data>/soundtrack.wav (analysis/putki.py).
// Ruudut jaetaan noin --chunk sekunnin osiin, ja työläiset ottavat osia jonosta (kohtaus on puhdas
// aikafunktio). Jokainen osa renderöidään tuoreella selaimella, jolloin selaimen ja GPU:n muisti
// vapautuu osien välillä. Epäonnistunut osa yritetään kerran uudelleen. Valmiit osat (.valmis)
// säilyvät, joten keskeytynyt ajo jatkuu samasta kohdasta. Lopuksi osat liitetään, ääni lisätään
// ja tehdään kontaktiarkki (6 x 5) itsearviointia varten.

import puppeteer from 'puppeteer';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { mkdir, writeFile, rm, readFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import path from 'node:path';
import { startServer, ROOT } from './serve.mjs';

const FPS = 30;
// Kuvan koko: oletus 1920x1080; Shortsit pystyyn: --koko 1080x1920 (13.11.2026). Kohtaus piirtää kankaan koon mukaan (uRes).
const KOKO = (() => { const i = process.argv.indexOf('--koko'); const m = i > 0 ? /^(\d+)x(\d+)$/.exec(process.argv[i + 1] || '') : null; return m ? [Number(m[1]), Number(m[2])] : [1920, 1080]; })();
const W = KOKO[0];
const H = KOKO[1];
const CLIP = { x: 0, y: 0, width: W, height: H };

function parseArgs() {
  const a = { data: 'build/mono1', out: 'output/testi.mp4', start: 0, end: null, stills: null, quality: 92,
    workers: 1, 'fade-out': 0, chunk: 40, debug: '0', dir: 'output/stills', page: 'visual/index.html', audio: null };
  const v = process.argv.slice(2);
  for (let i = 0; i < v.length; i += 2) {
    const key = v[i].replace(/^--/, '');
    const val = v[i + 1];
    if (key === 'stills') a.stills = val.split(',').map(Number);
    else if (['start', 'end', 'quality', 'workers', 'fade-out', 'chunk', 'gamma'].includes(key)) a[key] = Number(val);
    else a[key] = val;
  }
  return a;
}

function ffmpeg(argv) {
  const p = spawn(process.env.FFMPEG || 'ffmpeg', ['-y', '-v', 'error', ...argv], { stdio: ['pipe', 'inherit', 'inherit'] });
  p.stdin.on('error', (e) => console.error('ffmpeg stdin:', e.message));
  const done = once(p, 'close').then(([code]) => {
    if (code !== 0) throw new Error(`ffmpeg palautti ${code}`);
  });
  return { p, done };
}

async function openPage(browser, url) {
  const page = await browser.newPage();
  page.on('console', (m) => console.log('[sivu]', m.text()));
  page.on('pageerror', (e) => console.error('[sivu, virhe]', e.message));
  await page.goto(url);
  await page.waitForFunction('window.sceneReady === true || !!window.sceneError', { timeout: 600000 });
  const err = await page.evaluate(() => window.sceneError);
  if (err) throw new Error(err);
  if (W !== 1920 || H !== 1080) await page.evaluate((w, h) => { const c = document.getElementById('c'); c.width = w; c.height = h; c.style.width = w + 'px'; c.style.height = h + 'px'; document.body.style.margin = '0'; }, W, H);
  return page;
}

// Yksi osa: ruudut [c.i0, c.i1) -> videotiedosto (ilman ääntä). c.done laskee valmiit ruudut.
async function renderRange(page, c, quality, progress) {
  const enc = ffmpeg(['-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(FPS), '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', c.file]);
  try {
    // Kadonnut WebGL-konteksti antaa tyhjiä ruutuja ilman virhettä, joten se tarkistetaan
    // joka ruudulla ja vielä osan lopussa.
    const lost = () => new Error('WebGL-konteksti katosi');
    for (let i = c.i0; i < c.i1; i++) {
      if ((await page.evaluate((x) => window.seek(x), i / FPS)) === false) throw lost();
      const buf = await page.screenshot({ type: 'jpeg', quality, optimizeForSpeed: true, clip: CLIP });
      if (!enc.p.stdin.write(buf)) await once(enc.p.stdin, 'drain');
      c.done++;
      progress();
    }
    if (!(await page.evaluate(() => window.contextOk()))) throw lost();
  } catch (e) {
    enc.p.stdin.destroy();
    enc.p.kill();
    await enc.done.catch(() => {});
    throw e;
  }
  enc.p.stdin.end();
  await enc.done;
}

// Jokaisella työläisellä on oma selaimensa: saman selaimen taustavälilehtien piirto
// jäädytetään, jolloin kuvakaappaus jää odottamaan ruutua, jota ei tule.
// kit5: pysyvä selainprofiili työläisen paikkaa kohti (build/selainprofiili/w<k>): Chromen varjostinvälimuisti säilyy
// osasta toiseen ja ajosta toiseen, joten samaa taulua ei käännetä joka osassa uudelleen. --profiili 0 = vanha (tyhjä).
const PROFIILI = !process.argv.includes('--profiili') || process.argv[process.argv.indexOf('--profiili') + 1] !== '0';
const launch = (slot = 0) => puppeteer.launch({
  ...(PROFIILI ? { userDataDir: path.join(ROOT, 'build', 'selainprofiili', `w${slot}`) } : {}),
  headless: true,
  protocolTimeout: 900000,
  args: ['--ignore-gpu-blocklist', '--enable-gpu', '--use-angle=d3d11', '--disable-background-timer-throttling',
    '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'],
  defaultViewport: { width: W, height: H, deviceScaleFactor: 1 },
});

// Osa omalla selaimellaan; epäonnistuessa yksi uusi yritys tuoreella selaimella.
async function renderChunk(url, c, quality, progress, slot = 0) {
  for (let attempt = 1; ; attempt++) {
    const browser = await launch(slot);
    try {
      const page = await openPage(browser, url);
      await renderRange(page, c, quality, progress);
      await writeFile(`${c.file}.valmis`, '');
      return;
    } catch (e) {
      c.done = 0;
      if (attempt >= 2) throw e;
      console.error(`osa ${c.k}: ${String(e.message).split('\n')[0]}; uusi yritys`);
    } finally {
      await browser.close().catch(() => {});
    }
  }
}

const a = parseArgs();
const server = await startServer();
const browsers = [await launch()];
const pageUrl = a.page.replace(/\\/g, '/');   // --page voi sisältää kyselyn (esim. index.html?valinta=a)
const url = `${server.url}/${pageUrl}${pageUrl.includes('?') ? '&' : '?'}data=${encodeURIComponent(a.data)}&mode=render&debug=${a.debug}${a.gamma ? `&gamma=${a.gamma}` : ''}`;

try {
  if (a.nykays) {
    // NYKÄYSMITTARI (Niko 15.12.2026: "liikkeisiin sulavuutta 300 % lisää" mitataan, ei arvioida): ajaa seek(t):n joka ruudulle ilman
    // liike-epäterävyyttä, kerää hahmon nivelpisteet (keho.js:n koukku) ja laskee kiihtyvyyden (pään mittaa / ruutu²) ja paikallaanolon.
    // Tulos: <nykays>.json (ruutukohtainen data) ja <nykays>.md (pahimmat kohdat kohtauksittain).
    const page = await openPage(browsers[0], url + '&ali=1&suljin=0');
    const duration = await page.evaluate(() => window.duration);
    const jana = await page.evaluate(() => window.aikajana);
    await page.evaluate(() => {
      window.__nykRivi = null;
      globalThis.__nykays = (o, k, Hpx, s) => {
        const p = { 'juuri': [(o.x || 0) / Hpx, (o.y || 0) / Hpx] };
        const ota = (nimi, v) => { if (Array.isArray(v) && v.length === 2 && typeof v[0] === 'number' && typeof v[1] === 'number' && isFinite(v[0]) && isFinite(v[1])) p[nimi] = [v[0], v[1]]; };
        for (const n of Object.keys(k)) { if (n === 'a' || n === 'eheys' || n === 'syvT' || n === 'otteet' || n === 'suuKuva') continue;   // otteet ja suuKuva ovat kuvapisteitä, eivät pään mittoja
          const v = k[n]; ota(n, v);
          if (v && typeof v === 'object' && !Array.isArray(v)) for (const m of Object.keys(v)) if (!/^(hx|hy|fx|fy)$/.test(m)) ota(n + '.' + m, v[m]); }   // hx, hy, fx, fy ovat suuntavektoreita, eivät pisteitä
        // LEIJUNTA (P69): kenkien alin piste paikallisessa koordinaatistossa (maa = 0, pään mittoina, y ylös); sama pistejoukko kuin keho.js:n kosketusvarjo
        let maa = Infinity;
        for (const [Aa, f] of [[k.AE, k.fE], [k.AT, k.fT]]) if (Aa && f && f.fx && f.fy) for (const q of [[-0.24, -0.28], [0.8, -0.22], [0.5, -0.3]]) { const y = Aa[1] + f.fx[1] * q[0] + f.fy[1] * q[1]; if (isFinite(y) && y < maa) maa = y; }
        if (!window.__nykRivi || Hpx >= window.__nykRivi.H) window.__nykRivi = { H: Hpx, p, e: k.eheys || null, maa: isFinite(maa) ? maa : null, istuu: !!(o.istuu || (k.a && (k.a.istu > 0.5))) };   // ruudun suurin hahmo = Kullervo (ei varjo, ei mittaus)
      };
    });
    const i0 = Math.round(a.start * FPS), i1 = Math.round((a.end ?? duration) * FPS);
    const R = [];
    for (let i = i0; i < i1; i++) {
      R.push(await page.evaluate((x) => { window.__nykRivi = null; window.seek(x); return window.__nykRivi; }, i / FPS));
      if ((i - i0) % 900 === 0) console.log('nykäys: ruutu ' + (i - i0) + '/' + (i1 - i0));
    }
    const kohtaus = (t) => { const r = jana.filter((x) => t >= x.alku).pop(); return r ? r.kohtaus : '?'; };
    const raja = (t) => jana.some((x) => Math.abs(t - x.alku) < 0.2);
    const rivit = [];   // per ruutu: suurin kiihtyvyys ja sen nivel
    for (let j = 1; j < R.length - 1; j++) {
      const A = R[j - 1], B = R[j], C = R[j + 1], t = (i0 + j) / FPS;
      if (!A || !B || !C) { rivit.push({ t, k: kohtaus(t), a: null }); continue; }
      let amax = 0, nivel = '', vmax = 0;
      for (const n of Object.keys(B.p)) { if (!A.p[n] || !C.p[n]) continue;
        // nivelen paikka maailmassa pään mittoina: juuri + paikallinen (juuren oma liike mitataan nimellä 'juuri')
        const w = (X) => (n === 'juuri' ? X.p[n] : X.p[n]);
        const pa = w(A), pb = w(B), pc = w(C);
        const acc = Math.hypot(pc[0] - 2 * pb[0] + pa[0], pc[1] - 2 * pb[1] + pa[1]), v = Math.hypot(pc[0] - pb[0], pc[1] - pb[1]);
        if (acc > amax) { amax = acc; nivel = n; } if (v > vmax) vmax = v; }
      rivit.push({ t, k: kohtaus(t), a: amax, n: nivel, v: vmax, raja: raja(t), mitta: Math.abs(B.H / A.H - 1) > 0.2 || Math.abs(C.H / B.H - 1) > 0.2 });
    }
    const ok = rivit.filter((r) => r.a != null && !r.raja && !r.mitta);
    const jarj = ok.map((r) => r.a).sort((x, y) => x - y), pros = (q) => jarj[Math.min(jarj.length - 1, Math.floor(q * jarj.length))] || 0;
    const KYNNYS = 0.12;   // pään mittaa / ruutu²: tämän yli = näkyvä nykäys (hyppäys asennossa)
    const ryhmat = [];   // nykäykset: peräkkäiset ylitykset (väli < 0,3 s) yhdeksi
    for (const r of ok) { if (r.a < KYNNYS) continue; const g = ryhmat[ryhmat.length - 1];
      if (g && r.t - g.t1 < 0.3 && g.k === r.k) { g.t1 = r.t; if (r.a > g.a) { g.a = r.a; g.n = r.n; g.tm = r.t; } } else ryhmat.push({ k: r.k, t0: r.t, t1: r.t, tm: r.t, a: r.a, n: r.n }); }
    const paikallaan = [];   // kaikki nivelet ja juuri lähes liikkumatta yli 2 s
    { let alku = null; for (const r of rivit) { const hil = r.a != null && r.v < 0.004;
        if (hil && alku == null) alku = r.t; if (!hil && alku != null) { if (r.t - alku > 2) paikallaan.push({ k: kohtaus(alku), t0: alku, t1: r.t }); alku = null; } } }
    const nimet = [...new Set(jana.map((x) => x.kohtaus))];
    let md = '# Nykäysmittari\n\nRuutuja ' + rivit.length + ', hahmo näkyy ' + ok.length + ' ruudussa. Kiihtyvyys pään mittaa / ruutu²: mediaani ' + pros(0.5).toFixed(4) + ', p95 ' + pros(0.95).toFixed(4) + ', p99 ' + pros(0.99).toFixed(4) + ', suurin ' + pros(1).toFixed(3) +
      '.\nNykäyksiä (yli ' + KYNNYS + '): **' + ryhmat.length + '** · paikallaan yli 2 s: **' + paikallaan.length + '** (' + paikallaan.reduce((s, x) => s + x.t1 - x.t0, 0).toFixed(1) + ' s).\n\n| kohtaus | nykäyksiä | pahin (aika, nivel, arvo) | p95 | paikallaan yli 2 s |\n|---|---|---|---|---|\n';
    for (const k of nimet) { const g = ryhmat.filter((x) => x.k === k).sort((x, y) => y.a - x.a), o2 = ok.filter((r) => r.k === k).map((r) => r.a).sort((x, y) => x - y);
      md += '| ' + k + ' | ' + g.length + ' | ' + (g[0] ? g[0].tm.toFixed(2) + ' s, ' + g[0].n + ', ' + g[0].a.toFixed(2) : '') + ' | ' + (o2.length ? o2[Math.floor(0.95 * o2.length)].toFixed(3) : '') + ' | ' + paikallaan.filter((x) => x.k === k).map((x) => x.t0.toFixed(1) + '–' + x.t1.toFixed(1)).join(', ') + ' |\n'; }
    md += '\n## Kaikki nykäykset (pahin ensin)\n\n| kohtaus | aika | kesto | nivel | arvo |\n|---|---|---|---|---|\n' + [...ryhmat].sort((x, y) => y.a - x.a).map((g) => '| ' + g.k + ' | ' + g.tm.toFixed(2) + ' | ' + (g.t1 - g.t0 + 1 / FPS).toFixed(2) + ' | ' + g.n + ' | ' + g.a.toFixed(2) + ' |').join('\n') + '\n';
    // EHEYSMITTARI (P54): sama ajo kerää joka ruudulle keho.js:n eheystarkistuksen (luun pituus yli 2 %, kyynärpään/polven väärä taipumissuunta,
    // ranteen rajan ylitys, NaN, olkapää irti) ja kaukokyynärvarren syvyyden vaihdon ruudussa, jossa kyynärvarsi peittää runkoa tai päätä.
    // Peräkkäiset ruudut (väli alle 0,3 s, sama kohtaus ja nivel) yhdistetään yhdeksi riviksi; arvo = pahin.
    const eh = [];
    const arvoNum = (x) => (typeof x === 'number' ? Math.abs(x) : Infinity);
    for (let j = 0; j < R.length; j++) {
      const t = (i0 + j) / FPS, r = R[j];
      if (!r || !r.e || raja(t)) continue;
      const lisaa = (nivel, arvo, selite) => {
        const kh = kohtaus(t); let g = null;
        for (let q = eh.length - 1; q >= 0 && q > eh.length - 60; q--) if (eh[q].n === nivel && eh[q].k === kh) { g = eh[q]; break; }
        if (g && t - g.t1 < 0.3) { g.t1 = t; g.f++; if (arvoNum(arvo) > arvoNum(g.v)) { g.v = arvo; g.s = selite; g.tm = t; } }
        else eh.push({ k: kh, t0: t, t1: t, tm: t, n: nivel, v: arvo, s: selite, f: 1 });
      };
      for (const [nivel, arvo, selite] of r.e.l) lisaa(nivel, arvo, selite);
      const ed = R[j - 1];
      if (ed && ed.e && !raja(t - 1 / FPS) && ed.e.sy !== r.e.sy && (r.e.pk || ed.e.pk) && Math.abs(r.H / ed.H - 1) < 0.2)
        lisaa('kT.kyynarvarren syvyys', ed.e.sy + '->' + r.e.sy, 'kaukokyynärvarren syvyys vaihtui (' + (ed.e.sy ? 'edessä' : 'takana') + ' -> ' + (r.e.sy ? 'edessä' : 'takana') + ') kun se peittää runkoa tai päätä');
    }
    // KIELLETYT ELEET (saannot.md 19/19b): nimet 'ele.*' omaan osioonsa; molempien kyynärpäiden lukitus vain jos kestää yli 0,5 s
    const ele = eh.filter((g) => g.n.startsWith('ele.') && (g.n !== 'ele.kyynarpaat_lukossa' || g.f >= 0.5 * FPS));
    for (let q = eh.length - 1; q >= 0; q--) if (eh[q].n.startsWith('ele.')) eh.splice(q, 1);
    md += '\n## Kielletyt eleet\n\nLöytöjä: **' + ele.length + '** riviä. Tarkistukset: (a) ranne olkapään yläpuolella ja kyynärkulma yli 150 astetta; (b) molemmat kyynärpäät yli 170 astetta yli 0,5 s; (c) ranteet olkapään korkeudella ja kämmenet vastakkain eri suuntiin; (d) kädet taittuvat vastakkaisiin suuntiin suorassa kulmassa.\n' +
      (ele.length ? '\n| kohtaus | aika | kesto (ruutua) | tarkistus | arvo | selite |\n|---|---|---|---|---|---|\n' + ele.map((g) => '| ' + g.k + ' | ' + g.tm.toFixed(2) + ' | ' + g.f + ' | ' + g.n + ' | ' + g.v + ' | ' + g.s + ' |').join('\n') + '\n' : '\nEi löytöjä.\n');
    md += '\n## Eheys\n\nLöytöjä: **' + eh.length + '** riviä (peräkkäiset ruudut yhdistetty). Tarkistukset: luun pituuden poikkeama yli 2 %, kyynärpään/polven väärä taipumissuunta, ranteen rajan ylitys, NaN, olkapää irti rungosta, kaukokyynärvarren syvyyden vaihto ruudussa, jossa se peittää runkoa/päätä.\n' +
      (eh.length ? '\n| kohtaus | aika | kesto (ruutua) | nivel | arvo | selite |\n|---|---|---|---|---|---|\n' + eh.map((g) => '| ' + g.k + ' | ' + g.tm.toFixed(2) + ' | ' + g.f + ' | ' + g.n + ' | ' + g.v + ' | ' + g.s + ' |').join('\n') + '\n' : '\nEi löytöjä.\n');
    // LEIJUNTA (P69): kumpikaan kenkä ei koske maahan (alin piste yli 0,2 pään mittaa) yli 0,25 s. Hyppy, pyöräily ja istuminen voivat olla
    // oikeita poikkeuksia: tuottaja/kriitikko tarkistaa jokaisen rivin, ja hyväksytty poikkeus kirjataan kohtauksen ankkuritaulukkoon.
    const leij = []; { let g = null; for (let j = 0; j < R.length; j++) { const t = (i0 + j) / FPS, r = R[j];
      const irti = r && r.maa != null && r.maa > 0.2;
      if (irti) { if (!g) g = { k: kohtaus(t), t0: t, t1: t, m: r.maa }; else { g.t1 = t; g.m = Math.max(g.m, r.maa); } }
      else if (g) { if (g.t1 - g.t0 >= 0.25) leij.push(g); g = null; } } if (g && g.t1 - g.t0 >= 0.25) leij.push(g); }
    md += '\n## Leijunta\n\nLöytöjä: **' + leij.length + '** (kumpikaan kenkä ei maassa yli 0,25 s; arvo = suurin korkeus pään mittoina).\n' +
      (leij.length ? '\n| kohtaus | alku | loppu | korkeus |\n|---|---|---|---|\n' + leij.map((g) => '| ' + g.k + ' | ' + g.t0.toFixed(2) + ' | ' + g.t1.toFixed(2) + ' | ' + g.m.toFixed(2) + ' |').join('\n') + '\n' : '\nEi löytöjä.\n');
    // MITTAKAAVA (P69 "muuttuu jättiläiseksi"): hahmon pikselikoon muutos ilman leikkausta. Rivi = jakso, jossa koko muuttuu yli 15 % 2 s:ssa
    // (kameran ajo voi selittää: kriitikko vertaa taustaan). Lisäksi kohtauksittain hahmon koko min–max.
    const mk = []; { const W = Math.round(2 * FPS); for (let j = W; j < R.length; j++) { const A = R[j - W], B = R[j], t = (i0 + j) / FPS;
      if (!A || !B) continue; let leik = false; for (let q = j - W + 1; q <= j; q++) if (raja((i0 + q) / FPS) || !R[q] || !R[q - 1] || Math.abs(R[q].H / R[q - 1].H - 1) > 0.2) { leik = true; break; }
      if (leik) continue; const muutos = B.H / A.H - 1; if (Math.abs(muutos) > 0.15) { const g = mk[mk.length - 1];
        if (g && t - g.t1 < 0.5 && g.k === kohtaus(t)) { g.t1 = t; if (Math.abs(muutos) > Math.abs(g.m)) g.m = muutos; } else mk.push({ k: kohtaus(t), t0: t - 2, t1: t, m: muutos }); } } }
    const koot = nimet.map((kn) => { const hs = R.map((r, j) => (r && kohtaus((i0 + j) / FPS) === kn ? r.H * 7.5 : null)).filter((x) => x != null); return hs.length ? [kn, Math.min(...hs), Math.max(...hs)] : null; }).filter(Boolean);
    md += '\n## Mittakaava\n\nKoon muutoksia ilman leikkausta (yli 15 % / 2 s): **' + mk.length + '**.\n' +
      (mk.length ? '\n| kohtaus | alku | loppu | muutos |\n|---|---|---|---|\n' + mk.map((g) => '| ' + g.k + ' | ' + g.t0.toFixed(2) + ' | ' + g.t1.toFixed(2) + ' | ' + (100 * g.m).toFixed(0) + ' % |').join('\n') + '\n' : '\nEi löytöjä.\n') +
      '\nHahmon korkeus px (min–max) kohtauksittain: ' + koot.map(([kn, a1, b1]) => kn + ' ' + a1.toFixed(0) + '–' + b1.toFixed(0)).join(' · ') + '\n';
    const out = path.resolve(ROOT, a.nykays);
    await mkdir(path.dirname(out), { recursive: true });
    await writeFile(out + '.md', md.replace(/\\n/g, '\n'));
    await writeFile(out + '.json', JSON.stringify({ fps: FPS, kynnys: KYNNYS, jana, ryhmat, paikallaan, eheys: eh, ruudut: rivit.map((r) => [Number(r.t.toFixed(3)), r.a == null ? null : Number(r.a.toFixed(4)), r.n || '']) }));
    console.log('Nykäyksiä: ' + ryhmat.length + ', paikallaan: ' + paikallaan.length + ', eheyslöytöjä: ' + eh.length + ' -> ' + out + '.md');
  } else if (a.stills) {
    const page = await openPage(browsers[0], url);
    const dir = path.resolve(ROOT, a.dir);
    await mkdir(dir, { recursive: true });
    for (const st of a.stills) {
      const t = typeof st === 'number' ? st : st.t;
      await page.evaluate((x) => window.seek(x), t);
      const file = path.join(dir, typeof st === 'number' ? `t${t.toFixed(1).padStart(5, '0')}.png` : `${st.nimi}.png`);
      await page.screenshot({ path: file, type: 'png', clip: CLIP });
      console.log('still:', file);
    }
  } else {
    const first = await openPage(browsers[0], url);
    const duration = await first.evaluate(() => window.duration);
    await browsers.pop().close(); // vain keston selvitykseen; osat avaavat omat selaimensa
    const out = path.resolve(ROOT, a.out);
    await mkdir(path.dirname(out), { recursive: true });
    const i0 = Math.round(a.start * FPS);
    const i1 = Math.round((a.end ?? duration) * FPS);
    const dur = (i1 - i0) / FPS;
    const n = Math.max(1, a.workers);
    const m = Math.max(1, Math.round((i1 - i0) / (a.chunk * FPS)));
    const chunks = Array.from({ length: m }, (_, k) => {
      const c = { k, i0: i0 + Math.round(((i1 - i0) * k) / m), i1: i0 + Math.round(((i1 - i0) * (k + 1)) / m),
        file: out.replace(/\.mp4$/, `.osa${String(k).padStart(3, '0')}.mp4`) };
      c.done = existsSync(`${c.file}.valmis`) ? c.i1 - c.i0 : 0;
      return c;
    });
    const segs = chunks.map((c) => c.file);
    const skipped = chunks.filter((c) => c.done > 0).length;
    if (skipped) console.log(`${skipped}/${m} osaa on jo valmiina, jatketaan`);
    const started = Date.now();
    const done0 = chunks.reduce((s2, c) => s2 + c.done, 0);
    let ticks = 0;
    const progress = () => {
      ticks++;
      const done = chunks.reduce((s2, c) => s2 + c.done, 0);
      if (ticks % 300 === 0 || done === i1 - i0) {
        const rate = (done - done0) / ((Date.now() - started) / 1000);
        console.log(`ruutu ${done}/${i1 - i0}  (${rate.toFixed(1)} ruutua/s, jäljellä ~${((i1 - i0 - done) / rate / 60).toFixed(1)} min)`);
      }
    };
    const queue = chunks.filter((c) => c.done === 0);
    let next = 0;
    // kuvan häivytys mustaan: kohtaus kertoo jälkikäsittelyssä (viimeinen ruutu (i1-1)/FPS = musta)
    const urlV = a['fade-out'] > 0 ? `${url}&haivytys=${a['fade-out']}&loppuaika=${((i1 - 1) / FPS).toFixed(4)}` : url;
    await Promise.all(Array.from({ length: Math.min(n, queue.length) }, async (_, slot) => {
      while (next < queue.length) await renderChunk(urlV, queue[next++], a.quality, progress, slot);
    }));

    const list = out.replace(/\.mp4$/, '.osat.txt');
    await writeFile(list, segs.map((s) => `file '${s.replace(/\\/g, '/')}'`).join('\n'));
    // ääni samasta kohdasta kuin ensimmäinen ruutu (i0/FPS), ei pyöristämättömästä --startista
    // Ääniraita: --audio, muuten kuuntelukopio (aikojen totuus, CLAUDE.md), ei paketin
    // soundtrack.wav, joka kattaa vain paketin keston.
    const truth = path.join(ROOT, a.data, 'soundtrack.wav');   // putki.py kirjoittaa; ajan totuus
    const audioFile = a.audio ? path.resolve(ROOT, a.audio) : truth;
    if (!existsSync(audioFile)) throw new Error(`ääniraita puuttuu: ${audioFile}`);
    console.log(`ääni: ${audioFile}`);
    const audio = ['-ss', (i0 / FPS).toFixed(6), '-i', audioFile];
    const fade = a['fade-out'] > 0 ? ['-af', `afade=t=out:st=${(dur - a['fade-out']).toFixed(2)}:d=${a['fade-out']}`] : [];
    await ffmpeg(['-f', 'concat', '-safe', '0', '-i', list, ...audio, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
      ...fade, '-c:a', 'aac', '-b:a', '320k', '-t', String(dur), '-movflags', '+faststart', out]).done;
    for (const f of [...segs, ...segs.map((f2) => `${f2}.valmis`), list]) await rm(f, { force: true });

    const sheet = out.replace(/\.mp4$/, '_kontakti.jpg');
    await ffmpeg(['-i', out, '-vf', `fps=${30 / dur},scale=480:-1,tile=6x5`, '-frames:v', '1', sheet]).done;
    console.log(`Valmis: ${out}  (${((Date.now() - started) / 60000).toFixed(1)} min)`);
    console.log(`Kontaktiarkki: ${sheet}`);
  }
} finally {
  for (const b of browsers) await b.close();
  server.close();
}
