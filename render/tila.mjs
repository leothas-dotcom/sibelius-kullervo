// Kohtauksen tila ruuduittain JSONiksi (mittareille, render/mittaa.py kekale | nyki | jalat): window.tila(t) jokaiselle ruudulle.
//   node render/tila.mjs --data build/mono1 --start 55 --end 80 --out runs/perusta/koira_tila.json [--page visual/index.html?taulu=...]
//   --liike 1: window.liike(t) (kit4: kaikki rekisteröidyt liikkuvat asiat: Paavon nivelet, kamera, säikeen pää, kerrokset,
//              taulun omat liikkuvat; tukijalka) -> mittaa.py nyki / jalat. --askel N: joka N:s ruutu (oletus 1).
//   Tulostaa myös sivun valmistumisajan (page-ready, ms); --lataus 1: vaiheittain ja tauluittain (kit5 window.latausAjat).
import puppeteer from 'puppeteer';
import { writeFile } from 'node:fs/promises';
import { startServer } from './serve.mjs';

const a = Object.fromEntries(process.argv.slice(2).reduce((r, v, i, l) => (i % 2 ? r : [...r, [v.replace(/^--/, ''), l[i + 1]]]), []));
const data = a.data || 'build/mono1', page0 = (a.page || 'visual/index.html').split('\\').join('/');
const server = await startServer();
// kit5: pysyvä selainprofiili (Chromen varjostinvälimuisti säilyy ajosta toiseen); --profiili 0 = tyhjä
const PROF = a.profiili === '0' ? {} : { userDataDir: 'build/selainprofiili/tila' };
const browser = await puppeteer.launch({ headless: true, protocolTimeout: 1800000, ...PROF, args: ['--ignore-gpu-blocklist', '--enable-gpu', '--use-angle=d3d11'] });
try {
  const page = await browser.newPage();
  page.on('pageerror', (e) => console.error('[sivu, virhe]', e.message));
  const t0 = Date.now();
  await page.goto(`${server.url}/${page0}${page0.includes('?') ? '&' : '?'}data=${encodeURIComponent(data)}&mode=render`);
  await page.waitForFunction('window.sceneReady === true || !!window.sceneError', { timeout: 900000 });
  const valmis = Date.now() - t0;
  { const virhe = await page.evaluate(() => window.sceneError); if (virhe) throw new Error('kohtaus ei latautunut: ' + virhe); }
  if (a.lataus === '1') {
    const LA = await page.evaluate(() => window.latausAjat || null);
    if (LA) { console.log(`lataus: sivu ${LA.sivu} ms, kohtaus ${LA.yht} ms`); for (const [k, v] of LA.vaiheet) console.log(`  ${k.padEnd(34)} ${v} ms`);
      const T = Object.entries(LA.taulut).sort((x, y) => ((y[1].kaannos || 0) + (y[1].valmistele || 0)) - ((x[1].kaannos || 0) + (x[1].valmistele || 0)));
      for (const [id, v] of T.slice(0, 40)) console.log(`  ${id.padEnd(22)} valmistele ${String(v.valmistele ?? '-').padStart(6)} ms  käännös ${String(v.kaannos ?? '-').padStart(6)} ms${v.odotus !== undefined ? `  odotus ${v.odotus} ms` : ''}`); }
  }
  const liike = a.liike === '1', askel = Math.max(1, Number(a.askel || 1));
  const dur = await page.evaluate(() => window.duration);
  const s = Number(a.start ?? 0), e = Math.min(Number(a.end ?? dur), dur);
  const out = [];
  // paloissa (ei yhtä valtavaa evaluatea)
  for (let i0 = Math.round(s * 30); i0 < Math.round(e * 30); i0 += 3000) {
    const i1 = Math.min(Math.round(e * 30), i0 + 3000);
    const osa = await page.evaluate((i0, i1, liike, askel) => { const r = []; for (let i = i0; i < i1; i += askel) r.push(liike ? window.liike(i / 30) : window.tila(i / 30)); return r; }, i0, i1, liike, askel);
    out.push(...osa);
  }
  await writeFile(a.out, JSON.stringify(liike ? { valmis_ms: valmis, askel, ruudut: out } : out));
  console.log(`${out.length} ruutua -> ${a.out}  (sivu valmis ${valmis} ms)`);
} finally { await browser.close(); server.close(); }
