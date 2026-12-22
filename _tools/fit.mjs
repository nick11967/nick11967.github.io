// How each gallery picture fits its box: share cut off by cropping, or share left empty around a whole picture.
// usage: node _tools/fit.mjs <width> <page> ...   (the site root served at $SITE, default http://localhost:4174/)
import {spawn} from 'node:child_process';
import {mkdtempSync} from 'node:fs';
import {tidy} from './tidy.mjs';
const [width, ...pages] = process.argv.slice(2);
const wait = ms => new Promise(r => setTimeout(r, ms));
const probe = `(async () => {
  for (let y = 0; y < document.documentElement.scrollHeight; y += innerHeight) { scrollTo(0, y); await new Promise(r => setTimeout(r, 120)); }
  await new Promise(r => setTimeout(r, 1500));
  const out = [];
  for (const m of document.querySelectorAll('.reel>figure>img, .reel>figure>video')) {
    const nw = m.naturalWidth || m.videoWidth, nh = m.naturalHeight || m.videoHeight, b = m.getBoundingClientRect();
    if (!nw || !b.width || !b.height) continue;
    const a = nw / nh, box = b.width / b.height, fit = getComputedStyle(m).objectFit;
    const share = fit === 'contain' ? 1 - Math.min(a / box, box / a) : 1 - Math.min(a / box, box / a);
    out.push([(m.currentSrc || m.src).split('/').pop().split('?')[0], fit, Math.round(share * 100), Math.round(b.width) + 'x' + Math.round(b.height), (a).toFixed(2), m.closest('section,li,article')?.id || '']);
  }
  return JSON.stringify(out);
})()`;
await Promise.all(pages.map(async (page, k) => {
  const dir = mkdtempSync('/tmp/fit-'), port = 9800 + k, chrome = spawn('google-chrome', ['--headless=new', '--disable-gpu', `--remote-debugging-port=${port}`, `--user-data-dir=${dir}`, 'about:blank'], {stdio: 'ignore'});
  try {
    for (let i = 0; i < 60; i++) { try { await fetch(`http://127.0.0.1:${port}/json/version`); break; } catch { await wait(150); } }
    const t = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, {method: 'PUT'})).json();
    const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise(r => { ws.onopen = r; });
    let id = 0; const waiting = new Map();
    ws.onmessage = m => { const j = JSON.parse(m.data); if (j.id) waiting.get(j.id)(j); };
    const send = (method, params = {}) => new Promise(r => { waiting.set(++id, r); ws.send(JSON.stringify({id, method, params})); });
    await send('Emulation.setDeviceMetricsOverride', {width: +width, height: 850, deviceScaleFactor: 1, mobile: width < 600});
    await send('Page.navigate', {url: `${process.env.SITE || 'http://localhost:4174/'}${page}`}); await wait(2500);
    // Load every picture, including the lazy ones and the clips' first frames.
    await send('Runtime.evaluate', {expression: `document.querySelectorAll('img').forEach(i => i.loading = 'eager'); document.querySelectorAll('video').forEach(v => { v.preload = 'metadata'; v.load(); })`});
    const r = await send('Runtime.evaluate', {expression: probe, awaitPromise: true, returnByValue: true});
    for (const row of JSON.parse(r.result.result.value)) if (row[2] >= 12) console.log(page.padEnd(22), row.join('  '));
    ws.close();
  } finally { await tidy(chrome, dir); }
}));
