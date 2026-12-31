// node render.mjs [--preview] [--t=.1,.6] [scene ...]
// Films scenes from scenes.js into images/gotham/*.webp. Needs Google Chrome, plus cwebp and webpmux (brew install webp).
import puppeteer from 'puppeteer-core'; import fs from 'fs'; import os from 'os'; import path from 'path'; import http from 'http';
import { execFileSync } from 'child_process'; import { fileURLToPath } from 'url'; import { SCENES } from './scenes.js';
const D = path.dirname(fileURLToPath(import.meta.url)), OUT = path.join(D, '../../images/gotham'), PRE = process.env.PREVIEW_DIR || path.join(D, '.preview');
const args = process.argv.slice(2), preview = args.includes('--preview'), ts = (args.find((a) => a.startsWith('--t=')) || '--t=.1,.6').slice(4).split(',').map(Number);
const names = args.filter((a) => !a.startsWith('--')), CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const TYPES = { '.js': 'text/javascript', '.html': 'text/html', '.ttf': 'font/ttf', '.glsl': 'text/plain', '.jpg': 'image/jpeg', '.json': 'application/json' };
const server = http.createServer((q, r) => {
  const u = new URL(q.url, 'http://x').pathname, f = /^\/(fonts|assets)\//.test(u) ? path.join(D, '..', u) : path.join(D, u);
  if (!f.startsWith(path.dirname(D)) || !fs.existsSync(f)) return r.writeHead(404).end();
  r.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream', 'cache-control': 'no-store' }).end(fs.readFileSync(f));
});
await new Promise((ok) => server.listen(0, '127.0.0.1', ok));
const b = await puppeteer.launch({ executablePath: CHROME, headless: true, protocolTimeout: 600000, args: ['--use-angle=default', '--ignore-gpu-blocklist', '--hide-scrollbars'] });
try {
  for (const s of names.length ? names : Object.keys(SCENES)) {
    const c = { w: 1200, L: 6, n: 1, q: 42, still: 0, ...SCENES[s] }, pg = await b.newPage(), t0 = Date.now();
    let broke; const failed = new Promise((_, no) => { broke = no; }); failed.catch(() => {}); pg.on('pageerror', (e) => broke(e));
    await pg.setViewport({ width: c.w, height: c.h }); await pg.goto(`http://127.0.0.1:${server.address().port}/studio.html?s=${s}`);
    await Promise.race([failed, pg.waitForFunction('window.ready===true', { timeout: 120000 })]);
    const shot = async (p, file) => { await pg.evaluate((x) => window.at(x), p); await pg.screenshot({ path: file, optimizeForSpeed: true, clip: { x: 0, y: 0, width: c.w, height: c.h } }); };
    if (preview) { fs.mkdirSync(PRE, { recursive: true }); for (const t of c.n > 1 ? ts : [c.still]) await shot(t, path.join(PRE, `${s}-${t}.png`)); console.log('preview', s, Date.now() - t0, 'ms'); } else {
      const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'gotham-')); fs.mkdirSync(OUT, { recursive: true });
      const still = path.join(tmp, 'still.png'); await shot(c.still, still);
      if (c.jpg) execFileSync('sips', ['-s', 'format', 'jpeg', '-s', 'formatOptions', '92', still, '--out', path.join(D, c.jpg)], { stdio: 'ignore' });
      else {
        execFileSync('cwebp', ['-quiet', '-q', '82', '-m', '6', '-sharp_yuv', still, '-o', path.join(OUT, s + '-still.webp')]);
        const list = []; for (let i = 0; i < c.n; i++) { const f = path.join(tmp, `${i}.png`); await shot((c.still + i / c.n) % 1, f); const w = f.replace('.png', '.webp');
          execFileSync('cwebp', ['-quiet', '-q', String(c.q), '-m', '6', '-sharp_yuv', f, '-o', w]); list.push('-frame', w, `+${Math.round(c.L * 1000 / c.n)}+0+0+0-b`); }
        const f = path.join(OUT, s + '.webp'); execFileSync('webpmux', [...list, '-loop', '0', '-o', f], { stdio: 'ignore' }); // whole frames: img2webp's partial ones pile up blocks
        console.log(s, (fs.statSync(f).size / 1e6).toFixed(2) + ' MB', ((Date.now() - t0) / 1e3).toFixed(0) + 's');
      }
      fs.rmSync(tmp, { recursive: true });
    }
    await pg.close();
  }
} finally { await b.close(); server.close(); }
