/* Cache-transition regression: use a real HTTP cache, not Playwright routing.
 * Only localhost fixtures and the localhost app are accessed.
 * GOSPEL_PLAYWRIGHT_DIR supplies a separately installed Playwright package.
 */
'use strict';
const assert = require('node:assert/strict');
const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require(process.env.GOSPEL_PLAYWRIGHT_DIR ? path.join(process.env.GOSPEL_PLAYWRIGHT_DIR, 'playwright') : 'playwright');
const root = path.resolve(__dirname, '../..');
const current = path.join(root, 'gospel-explorer');
const old = process.env.GOSPEL_LEGACY_DIR || path.join(root, 'external-data/derived-untracked/gospel-explorer/pre-reader-20261126.mshmXY/gospel-explorer');
const html = fs.readFileSync(path.join(current, 'index.html'), 'utf8');
const legacyHtml = fs.readFileSync(path.join(old, 'index.html'), 'utf8');
const legacy = new Map(['app.js', 'metrics.js'].map(name => [name, fs.readFileSync(path.join(old, name))]));
const allowed = new Set(['app.js', 'metrics.js', 'styles.css', 'vendor/d3.min.js', 'data.json']);
let phase = 'legacy';
const requests = [];
const server = http.createServer((req, res) => {
  const url = new URL(req.url, 'http://localhost');
  const name = url.pathname.slice(1);
  requests.push({ phase, url: req.url });
  if (url.pathname === '/') {
    res.writeHead(200, { 'Content-Type': 'text/html', 'Cache-Control': 'no-store' });
    // Simulate shipping the new markup/data while accidentally reusing v3 asset URLs.
    res.end(phase === 'legacy' ? legacyHtml : phase === 'fixed' ? html :
      html.replace(/((?:metrics|app)\.js)\?v=[\w-]+/g, (_, name) =>
        legacyHtml.match(new RegExp('src="(' + name.replace('.', '\\.') + '[^"]*)"'))[1])); return;
  }
  if (!allowed.has(name)) { res.writeHead(404); res.end(); return; }
  const isScript = legacy.has(name);
  const body = phase === 'legacy' && isScript ? legacy.get(name) : fs.readFileSync(path.join(phase === 'legacy' && name === 'data.json' ? old : current, name));
  res.writeHead(200, {
    'Content-Type': name.endsWith('.js') ? 'text/javascript' : name.endsWith('.css') ? 'text/css' : 'application/json',
    'Cache-Control': phase === 'legacy' && isScript ? 'public, max-age=31536000' : 'no-store',
  });
  res.end(body);
});
(async () => {
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const url = `http://127.0.0.1:${server.address().port}/`;
  const browser = await chromium.launch({ executablePath: process.env.GOSPEL_CHROME || '/opt/google/chrome/chrome', headless: true, args: ['--no-sandbox'] });
  try {
    const page = await browser.newPage();
    const errors = []; page.on('pageerror', e => errors.push(e.message));
    await page.goto(url); await page.locator('#treemap .tile').first().waitFor();
    assert.equal(await page.locator('#treemap .tile').count(), 9);
    await page.locator('#treemap .tile').filter({ hasText: 'Love & compassion' }).click();
    assert.equal(await page.locator('#treemap .tile').count(), 5);
    phase = 'unfixed';
    await page.goto('about:blank'); await page.goto(url); await page.locator('#treemap .tile').first().waitFor();
    assert.equal(await page.locator('#treemap .tile').count(), 9);
    assert(!requests.some(r => r.phase === 'unfixed' && /^\/(app|metrics)\.js/.test(r.url)), 'The cached scripts should not be fetched again');
    await page.locator('#treemap .tile').filter({ hasText: 'Love & compassion' }).click();
    assert.equal(await page.locator('#treemap .tile').count(), 4, 'New data alone already supplies four branches');
    await page.locator('#treemap [data-node="help"]').click();
    assert.equal(await page.locator('[data-related="neighbor-without-borders"]').count(), 0, 'Cached v3 code cannot render See also');
    phase = 'fixed';
    await page.goto('about:blank'); await page.goto(url); await page.locator('#treemap .tile').first().waitFor();
    assert.equal(await page.locator('#treemap .tile').count(), 9);
    await page.locator('#treemap [data-node="love"]').click();
    assert.equal(await page.locator('#treemap .tile').count(), 4);
    await page.locator('#treemap [data-node="help"]').click();
    assert.equal(await page.locator('[data-related="neighbor-without-borders"]').count(), 1);
    assert(requests.some(r => r.phase === 'fixed' && r.url.startsWith('/app.js?v=')));
    assert(requests.some(r => r.phase === 'fixed' && r.url.startsWith('/metrics.js?v=')));
    const live = await browser.newPage();
    await live.goto('http://127.0.0.1:8766/?refresh=reader-20261126');
    await live.locator('#treemap [data-node="love"]').waitFor();
    await live.locator('#treemap [data-node="love"]').click();
    assert.equal(await live.locator('#treemap .tile').count(), 4);
    assert.match(await live.locator('#map-summary').innerText(), /4 subcategories/);
    for (const resource of ['', 'app.js', 'metrics.js', 'data.json']) {
      const response = await fetch(`http://127.0.0.1:8766/${resource}`);
      assert.match(response.headers.get('cache-control') || '', /no-store/, resource || 'index');
    }
    assert.deepEqual(errors, []);
    console.log('PASS: cached v3 scripts skip See also with new data; versioned scripts restore it in the same browser cache. Live server shows four Love shelves and sends no-store.');
  } finally {
    await browser.close();
    await new Promise(resolve => server.close(resolve));
  }
})().catch(error => { console.error(error); server.close(); process.exit(1); });
