// usage: node render.cjs <outDir> <fps> [t1,t2,...]   (explicit times = preview mode)
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const root = __dirname, [, , outDir, fpsArg, times] = process.argv;
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': mime[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(0);
(async () => {
  const port = srv.address().port; fs.mkdirSync(outDir, { recursive: true });
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('console', (m) => m.type() === 'error' && console.log('PAGE:', m.text())); p.on('pageerror', (e) => console.log('PAGEERR:', e.message));
  await p.goto(`http://127.0.0.1:${port}/scene.html`); await p.waitForFunction('window.ready === true', null, { timeout: 120000 });
  const fps = +fpsArg; const list = times ? times.split(',').map(Number) : Array.from({ length: Math.round(20 * fps) }, (_, i) => i / fps);
  const t0 = Date.now();
  for (let i = 0; i < list.length; i++) {
    await p.evaluate((t) => window.setTime(t), list[i]);
    await p.screenshot({ path: path.join(outDir, times ? `t${list[i]}.jpg` : `f${String(i).padStart(4, '0')}.jpg`), type: 'jpeg', quality: 94 });
    if (i % 30 === 0) console.log(`frame ${i}/${list.length} ${((Date.now() - t0) / (i + 1) / 1000).toFixed(2)}s/frame`);
  }
  await b.close(); srv.close();
})();
