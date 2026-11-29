// Phone check: page width 390, every box that scrolls sideways, SVG figure shots in light and dark.
// usage: node phone.mjs <out-dir-or-""> <page URL>   (serve the site over HTTP first: python3 -m http.server)
// needs puppeteer-core from the browser-use skill's setup (~/.cache/browser-use) and Firefox
const {default: puppeteer} = await import(`${process.env.HOME}/.cache/browser-use/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js`);
const OUT = process.argv[2];
const URL = process.argv[3];
const slug = URL.replace(/\/$/, '').split('/').pop();
const b = await puppeteer.launch({browser: 'firefox', executablePath: '/Applications/Firefox.app/Contents/MacOS/firefox', headless: true});
const wait = ms => new Promise(res => setTimeout(res, ms));
for (const dark of [false, true]) {
  const p = await b.newPage();
  const logs = [];
  p.on('pageerror', e => logs.push('pageerror: ' + e.message));
  p.on('console', m => { if (/error/.test(m.type())) logs.push(m.text()); });
  await p.setViewport({width: 390, height: 844});
  await p.goto(URL, {waitUntil: 'load'});
  if (dark) { await p.evaluate(() => localStorage.setItem('y3f-theme', 'dark')); await p.reload({waitUntil: 'load'}); }
  await wait(1500);
  await p.evaluate(() => document.querySelectorAll('details').forEach(d => { d.open = true; }));
  await wait(600);
  const res = await p.evaluate(() => {
    const out = [];
    document.querySelectorAll('body *').forEach(e => {
      if (!e.offsetParent || e.closest('.ra-player')) return;
      const cs = getComputedStyle(e);
      if (!/(auto|scroll)/.test(cs.overflowX)) return;
      if (e.scrollWidth > e.clientWidth + 2) {
        const sec = e.closest('section, [id]');
        out.push(`${sec ? sec.id : '?'} | ${e.className || e.tagName} ${e.scrollWidth}>${e.clientWidth} | ${e.textContent.replace(/\s+/g, ' ').slice(0, 60)}`);
      }
    });
    return {out, wide: document.documentElement.scrollWidth > innerWidth + 1, svgs: document.querySelectorAll('figure.fig-svg').length};
  });
  console.log(JSON.stringify({dark, wide: res.wide, svgs: res.svgs, logs}));
  res.out.forEach(r => console.log('  overflow:', r));
  if (OUT) {
    const figs = await p.$$('figure.fig-svg');
    for (let i = 0; i < figs.length; i++) await figs[i].screenshot({path: `${OUT}/${slug}-svg${i + 1}${dark ? '-dark' : ''}.png`});
  }
  await p.close();
}
await b.close();
