// seek(t):n puhtaus: sama ruutu eri järjestyksessä piirrettynä -> samat pikselit (md5). Tila ruutujen välillä näkyy tässä.
//   node render/puhdas.mjs [--data build/mono1] [--page "visual/index.html?taulu=m1_aisakello"] [--t 75,185,30]
// Ajaa ajat järjestyksessä t1, t2, ..., tn, t1, tn ja vertaa ensimmäistä ja viimeistä toistoa.
import puppeteer from 'puppeteer';
import { createHash } from 'node:crypto';
import { startServer } from './serve.mjs';

const a = Object.fromEntries(process.argv.slice(2).reduce((r, v, i, l) => (i % 2 ? r : [...r, [v.replace(/^--/, ''), l[i + 1]]]), []));
const data = a.data || 'build/mono1', page0 = (a.page || 'visual/index.html').split('\\').join('/');
const ajat = (a.t || '75,185,30').split(',').map(Number);
const server = await startServer();
const browser = await puppeteer.launch({ headless: true, args: ['--ignore-gpu-blocklist', '--enable-gpu', '--use-angle=d3d11'], defaultViewport: { width: 1920, height: 1080 } });
try {
  const page = await browser.newPage();
  await page.goto(`${server.url}/${page0}${page0.includes('?') ? '&' : '?'}data=${encodeURIComponent(data)}&mode=render`);
  await page.waitForFunction('window.sceneReady === true || !!window.sceneError', { timeout: 600000 });
  const h = async (t) => { await page.evaluate((x) => window.seek(x), t); const b = await page.screenshot({ type: 'png', clip: { x: 0, y: 0, width: 1920, height: 1080 } }); return createHash('md5').update(b).digest('hex'); };
  const tulos = [];
  for (const t of [...ajat, ajat[0], ajat[ajat.length - 1]]) tulos.push([t, await h(t)]);
  const n = ajat.length;
  const ok = tulos[0][1] === tulos[n][1] && tulos[n - 1][1] === tulos[n + 1][1];
  console.log(tulos.map(([t, x]) => `${t}: ${x}`).join('\n'));
  console.log(ok ? 'PUHDAS: samat pikselit järjestyksestä riippumatta' : 'EI PUHDAS: ruutu riippuu edellisistä');
  process.exitCode = ok ? 0 : 1;
} finally { await browser.close(); server.close(); }
