// Scroll one carry band through its trip in headless Chrome and save a strip of frames.
// usage: node _tools/film.mjs <page> <band selector> <width> <out.png dir>   (the site root served at $SITE, default http://localhost:4174/)
// With LOAD=1 it stays at the top and films the first seconds after the page opens instead.
import {spawn} from 'node:child_process';
import {mkdtempSync, writeFileSync} from 'node:fs';
import {tidy} from './tidy.mjs';
const [page, sel, width = '1360', out = '.'] = process.argv.slice(2);
const W = +width, H = W < 600 ? 760 : 850, wait = ms => new Promise(r => setTimeout(r, ms)), port = 9450 + (W % 50);
const dir = mkdtempSync('/tmp/film-'), chrome = spawn('google-chrome', ['--headless=new', '--disable-gpu', '--hide-scrollbars', `--remote-debugging-port=${port}`, `--user-data-dir=${dir}`, 'about:blank'], {stdio: 'ignore'});
try {
  for (let i = 0; i < 60; i++) { try { await fetch(`http://127.0.0.1:${port}/json/version`); break; } catch { await wait(150); } }
  const t = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, {method: 'PUT'})).json();
  const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise(r => { ws.onopen = r; });
  let id = 0; const waiting = new Map();
  ws.onmessage = m => { const j = JSON.parse(m.data); if (j.id) waiting.get(j.id)(j); };
  const send = (method, params = {}) => new Promise(r => { waiting.set(++id, r); ws.send(JSON.stringify({id, method, params})); });
  const ev = async e => (await send('Runtime.evaluate', {expression: e, awaitPromise: true, returnByValue: true})).result.result.value;
  await send('Page.enable');
  await send('Emulation.setDeviceMetricsOverride', {width: W, height: H, deviceScaleFactor: 1, mobile: W < 600});
  await send('Page.navigate', {url: `${process.env.SITE || 'http://localhost:4174/'}${page}?${Date.now()}`}); await wait(process.env.LOAD ? 300 : 3500);
  // Band bottom goes from just below the screen to where the trip ends; eight stops in between.
  const [top, bottom, max] = await ev(`(() => { const b = document.querySelector('${sel}').getBoundingClientRect(); return [b.top + scrollY, b.bottom + scrollY, document.documentElement.scrollHeight - innerHeight]; })()`);
  const from = bottom - H * 1.1, to = Math.min(max, bottom - H * .55);
  for (let k = 0; k < 8; k++) {
    const y = from + (to - from) * k / 7;
    if (process.env.LOAD) await wait(500); else { await ev(`scrollTo(0, ${y})`); await wait(1600); }
    const r = await send('Page.captureScreenshot', {format: 'png', clip: process.env.LOAD ? {x: 0, y: top, width: W, height: bottom - top, scale: 1} : {x: 0, y: Math.max(top, y), width: W, height: Math.min(bottom, y + H) - Math.max(top, y), scale: 1}, captureBeyondViewport: false});
    writeFileSync(`${out}/f${k}.png`, Buffer.from(r.result.data, 'base64'));
  }
  ws.close();
} finally { await tidy(chrome, dir); }
