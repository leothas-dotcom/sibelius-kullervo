// Kitin esittelykuvat (kit v3): visual/kit_demo.html -> PNG. Varaa saman GPU-lukon kuin render/lukittu.mjs.
//   node render/kit_demo.mjs --demo hirsi --out runs/kit2/hirsi.png
//   node render/kit_demo.mjs --demo asennot --out runs/kit2/asennot.png
//   node render/kit_demo.mjs --demo huurre --maara 0.6 --out runs/kit2/huurre_06.png
import puppeteer from 'puppeteer';
import { mkdirSync, rmdirSync, statSync, existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { startServer } from './serve.mjs';

const a = Object.fromEntries(process.argv.slice(2).reduce((r, v, i, l) => (i % 2 ? r : [...r, [v.replace(/^--/, ''), l[i + 1]]]), []));
const juuri = join(dirname(fileURLToPath(import.meta.url)), '..');
const lukko = join(juuri, 'build', 'render.lock');
const odota = (ms) => new Promise((r) => setTimeout(r, ms));
for (;;) {
  try { mkdirSync(lukko); break; } catch (e) {
    if (e.code !== 'EEXIST') throw e;
    try { if (Date.now() - statSync(lukko).mtimeMs > 20 * 60 * 1000) { rmdirSync(lukko); continue; } } catch { continue; }
    await odota(3000);
  }
}
const vapauta = () => { try { if (existsSync(lukko)) rmdirSync(lukko); } catch { /* */ } };
const server = await startServer();
const browser = await puppeteer.launch({ headless: true, args: ['--ignore-gpu-blocklist', '--enable-gpu', '--use-angle=d3d11'], defaultViewport: { width: 1920, height: 1080 } });
try {
  const page = await browser.newPage();
  page.on('console', (m) => console.log('[sivu]', m.text()));
  const qs = Object.entries(a).filter(([k]) => k !== 'out' && k !== 'juuri').map(([k, v]) => `${k}=${encodeURIComponent(v)}`).join('&');
  await page.goto(`${server.url}/${(a.juuri || 'visual').split(String.fromCharCode(92)).join('/')}/kit_demo.html?${qs}`);
  await page.waitForFunction('window.valmis === true || !!window.virhe', { timeout: 60000 });
  const virhe = await page.evaluate(() => window.virhe);
  if (virhe) throw new Error(virhe);
  mkdirSync(dirname(a.out), { recursive: true });
  await page.screenshot({ path: a.out, clip: { x: 0, y: 0, width: 1920, height: 1080 } });
  console.log('->', a.out);
} finally { await browser.close(); server.close(); vapauta(); }
