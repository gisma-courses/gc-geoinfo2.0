/* Exports real NetLogo Web models as self-contained HTML. Requires Playwright,
   Chrome and a network connection for the NetLogo Web compiler at build time.
   Usage: node scripts/raumwelt_exportieren.cjs [raumwelt hill-climbing segregation]
   The generated models run locally without a compiler or network connection. */
const fs = require('node:fs');
const path = require('node:path');
const {spawn} = require('node:child_process');
let chromium;
try { ({chromium} = require('playwright')); }
catch { ({chromium} = require('/usr/share/nodejs/playwright')); }

(async () => {
  const folder = path.resolve(__dirname, '../content/raumkonstruktion/modelle');
  const names = process.argv.slice(2);
  if (!names.length) names.push('hill-climbing', 'segregation', 'raumwelt');
  // Connect to a separately launched Chrome. This also works with distro
  // Playwright packages whose bundled browser-cleanup dependency differs.
  const profile = fs.mkdtempSync('/tmp/gc-netlogo-export-');
  const chrome = spawn(process.env.CHROME || '/usr/bin/google-chrome',
    ['--headless=new', '--remote-debugging-port=0', '--user-data-dir=' + profile,
      '--no-first-run', '--no-sandbox', 'about:blank'], {stdio: 'ignore'});
  let browser;
  try {
    for (let i = 0; i < 80; i++) {
      try {
        const port = fs.readFileSync(path.join(profile, 'DevToolsActivePort'), 'utf8').split('\n')[0];
        browser = await chromium.connectOverCDP('http://127.0.0.1:' + port);
        break;
      } catch { await new Promise(resolve => setTimeout(resolve, 150)); }
    }
    if (!browser) throw Error('Chrome did not start');
    const page = await browser.newPage({viewport: {width: 1440, height: 1100}});
    page.on('dialog', d => d.accept('modell'));
    page.on('pageerror', e => console.error('Browser:', e.message));
    await page.goto('https://netlogoweb.org/launch#https://netlogoweb.org/assets/modelslib/Code%20Examples/Hill%20Climbing%20Example.nlogox', {waitUntil: 'domcontentloaded', timeout: 60000});
    await page.frameLocator('#model-container').locator('#netlogo-title').waitFor({timeout: 60000});
    for (const name of names) {
      await page.locator('input[type=file]').setInputFiles(path.join(folder, name + '.nlogox'));
      const title = page.frameLocator('#model-container').locator('#netlogo-title').filter({hasText: name});
      try { await title.waitFor({timeout: 60000}); }
      catch (e) {
        console.error((await page.locator('body').innerText()).slice(0, 4000));
        for (const frame of page.frames().filter(f => f.parentFrame())) console.error((await frame.locator('body').innerText()).slice(0, 4000));
        throw e;
      }
      const frame = page.frames().find(f => f.parentFrame());
      await frame.waitForFunction(() => typeof session !== 'undefined', null, {timeout: 20000});
      const problems = await frame.locator('#alert-message').allTextContents();
      if (problems.some(s => s.trim())) throw Error(problems.join('\n'));
      await frame.evaluate(() => {
        const original = URL.createObjectURL.bind(URL);
        URL.createObjectURL = blob => { window.__exportedModel = blob; return original(blob); };
      });
      await frame.getByRole('button', {name: 'HTML', exact: true}).click();
      await frame.waitForFunction(() => window.__exportedModel, null, {timeout: 60000});
      let html = await frame.evaluate(() => window.__exportedModel.text());
      if (!html.includes('<html') || html.length < 10000) throw Error('Incomplete export: ' + name);
      // The model remains usable as a standalone file. Resize messages let its
      // course iframe follow the model height; the iframe scrolls horizontally
      // on narrow screens while the course page stays within its viewport.
      fs.writeFileSync(path.join(folder, name + '.html'), html);
      console.log('EXPORTED', name, Buffer.byteLength(html), 'bytes');
    }
  } catch (e) { console.error(e); process.exitCode = 1; }
  finally { chrome.kill('SIGTERM'); process.exit(process.exitCode || 0); }
})().catch(e => { console.error(e); process.exitCode = 1; });
