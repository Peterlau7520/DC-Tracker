// Smoke test: serves the folder, opens index.html in headless Chromium, checks the page drew from the spreadsheet.
// Setup once:  npm install  &&  npx playwright install chromium
// Run:         npm test
const http = require('http');
const fs = require('fs');
const path = require('path');
const {chromium} = require('playwright');

const root = path.resolve(__dirname, '..');
const TYPES = {'.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json',
  '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'};
const server = http.createServer((req, res) => {
  const rel = decodeURIComponent(req.url.split('?')[0]).replace(/^\/$/, '/index.html');
  const file = path.join(root, rel);
  if (!file.startsWith(root) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, {'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream'});
  fs.createReadStream(file).pipe(res);
});

server.listen(0, async () => {
  const browser = await chromium.launch();
  const failures = [];
  try {
    const page = await browser.newPage({viewport: {width: 1280, height: 900}});
    page.on('pageerror', (e) => failures.push('page error: ' + e.message));
    await page.goto(`http://localhost:${server.address().port}/index.html`);
    await page.waitForFunction(() => document.getElementById('ld-status').textContent.startsWith('Showing'), null, {timeout: 15000});
    await page.waitForTimeout(300);
    const r = await page.evaluate(() => ({
      status: document.getElementById('ld-status').textContent,
      states: document.querySelectorAll('#tile-map path.dcm-state').length,
      sites: document.querySelectorAll('#tile-map svg g g g').length,
      tableRows: document.querySelectorAll('[data-draw="rows"] tr').length,
      stateBars: document.querySelectorAll('#state-chart g.dcm-srow').length,
      warnings: document.getElementById('ld-warn').hidden ? [] : [...document.querySelectorAll('#ld-warn-list li')].map((li) => li.textContent),
      lede: document.querySelector('.dcm-lede').innerText
    }));
    console.log(r.status);
    console.log(r.lede);
    if (r.states !== 50) failures.push(`expected 50 state shapes, got ${r.states}`);
    if (r.tableRows < 50) failures.push(`expected 51 table rows, got ${r.tableRows}`);
    if (!r.sites) failures.push('no data center circles on the map');
    if (!r.stateBars) failures.push('by-state chart is empty');
    r.warnings.forEach((w) => console.log('spreadsheet warning:', w));
  } catch (e) {
    failures.push(e.message);
  } finally {
    await browser.close();
    server.close();
  }
  if (failures.length) { console.error('FAIL\n' + failures.join('\n')); process.exitCode = 1; } else console.log('OK');
});
