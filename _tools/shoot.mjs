// Screenshot one element of a draft in headless Chrome, with motion running.
// usage: node _tools/shoot.mjs <page> <selector> <width> <out.png>   (the site root served at $SITE, default http://localhost:4174/)
import {spawn} from 'node:child_process';
import {mkdtempSync, writeFileSync} from 'node:fs';
import {tidy} from './tidy.mjs';
const [page, sel, width = '1360', out = 'shot.png'] = process.argv.slice(2);
const W = +width, wait = ms => new Promise(r => setTimeout(r, ms)), port = 9500 + Math.floor(Math.random() * 400);
const dir = mkdtempSync('/tmp/shoot-'), chrome = spawn('google-chrome', ['--headless=new', '--disable-gpu', '--hide-scrollbars', `--remote-debugging-port=${port}`, `--user-data-dir=${dir}`, 'about:blank'], {stdio: 'ignore'});
try {
  for (let i = 0; i < 60; i++) { try { await fetch(`http://127.0.0.1:${port}/json/version`); break; } catch { await wait(150); } }
  const t = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, {method: 'PUT'})).json();
  const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise(r => { ws.onopen = r; });
  let id = 0; const waiting = new Map();
  ws.onmessage = m => { const j = JSON.parse(m.data); if (j.id) waiting.get(j.id)(j); };
  const send = (method, params = {}) => new Promise(r => { waiting.set(++id, r); ws.send(JSON.stringify({id, method, params})); });
  const ev = async e => (await send('Runtime.evaluate', {expression: e, awaitPromise: true, returnByValue: true})).result.result.value;
  await send('Page.enable');
  await send('Emulation.setDeviceMetricsOverride', {width: W, height: W < 600 ? 760 : 850, deviceScaleFactor: 1, mobile: W < 600});
  await send('Page.navigate', {url: `${process.env.SITE || 'http://localhost:4174/'}${page}?${Date.now()}`}); await wait(2500);
  await ev(`document.querySelector('${sel}').scrollIntoView({block: 'start'})`); await wait(2000);
  const [x, y, w, h] = await ev(`(() => { const b = document.querySelector('${sel}').getBoundingClientRect(); return [b.left, b.top + scrollY, b.width, b.height]; })()`);
  const r = await send('Page.captureScreenshot', {format: 'png', clip: {x, y, width: w, height: Math.min(h, 1400), scale: 1}, captureBeyondViewport: true});
  writeFileSync(out, Buffer.from(r.result.data, 'base64'));
  ws.close();
} finally { await tidy(chrome, dir); }
