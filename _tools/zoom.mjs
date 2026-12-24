// Real mouse clicks on the large view: every way to close it, for a clip and for tall and wide pictures.
// usage: node _tools/zoom.mjs   (the site root served at $SITE, default http://localhost:4174/). Exits 1 on a failure.
import {spawn} from 'node:child_process';
import {mkdtempSync} from 'node:fs';
import {tidy} from './tidy.mjs';
const wait = ms => new Promise(r => setTimeout(r, ms));
const PAGES = [['index.html', ['#r-ur .reel video', '#dance .reel img', '#r-aloha .reel>figure:nth-child(2)>*']], ['conferences.html', ['.shots img']]];
let bad = 0;
async function run(W, H) {
  const port = 9100 + W % 400, dir = mkdtempSync('/tmp/zoom-');
  const chrome = spawn('google-chrome', ['--headless=new', '--disable-gpu', '--hide-scrollbars', `--remote-debugging-port=${port}`, `--user-data-dir=${dir}`, 'about:blank'], {stdio: 'ignore'});
  try {
    for (let i = 0; i < 60; i++) { try { await fetch(`http://127.0.0.1:${port}/json/version`); break; } catch { await wait(150); } }
    const t = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, {method: 'PUT'})).json();
    const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise(r => { ws.onopen = r; });
    let id = 0; const waiting = new Map();
    ws.onmessage = m => { const j = JSON.parse(m.data); if (j.id) waiting.get(j.id)(j); };
    const send = (method, params = {}) => new Promise(r => { waiting.set(++id, r); ws.send(JSON.stringify({id, method, params})); });
    const ev = async e => (await send('Runtime.evaluate', {expression: e, awaitPromise: true, returnByValue: true})).result.result.value;
    const click = async (x, y) => { for (const type of ['mousePressed', 'mouseReleased']) await send('Input.dispatchMouseEvent', {type, x, y, button: 'left', clickCount: 1}); await wait(250); };
    const isOpen = () => ev(`document.querySelector('.zoom').open`);
    await send('Page.enable'); await send('Emulation.setDeviceMetricsOverride', {width: W, height: H, deviceScaleFactor: 1, mobile: false});
    for (const [page, sels] of PAGES) {
      await send('Page.navigate', {url: `${process.env.SITE || 'http://localhost:4174/'}${page}?${Date.now()}`}); await wait(1500);
      for (const sel of sels) {
        const open = async () => { await ev(`document.querySelector(${JSON.stringify(sel)}).click()`); await wait(700);
          return ev(`(() => { const b = e => { const r = document.querySelector(e).getBoundingClientRect(); return {l: r.left, t: r.top, r: r.right, b: r.bottom}; }; return {m: b('.zoom-box :is(img,video)'), x: b('.zoom-close'), clip: !!document.querySelector('.zoom video')}; })()`); };
        const note = (what, ok) => { if (!ok) { bad++; console.log(`FAIL ${page} ${sel} at ${W}: ${what}`); } };
        let g = await open();
        note('close button off the screen', g.x.l >= 0 && g.x.t >= 0 && g.x.r <= W);
        note('close button away from the picture corner', Math.abs(g.x.r - g.m.r) <= 14 && Math.abs(g.x.b - g.m.t) <= 2);
        note('picture off the screen', g.m.l >= 0 && g.m.r <= W && g.m.b <= H);
        const spots = {'the picture': g => [(g.m.l + g.m.r) / 2, g.m.t + (g.m.b - g.m.t) * .3], 'left edge': g => [4, H / 2], 'below': g => [W / 2, H - 4], 'beside the picture': g => [Math.max(2, g.m.l - 8), g.m.t + 20], 'the close button': g => [(g.x.l + g.x.r) / 2, (g.x.t + g.x.b) / 2]};
        for (const [name, at] of Object.entries(spots)) { if (!await isOpen()) g = await open(); await click(...at(g)); note('click on ' + name + ' did not close it', !await isOpen()); if (await isOpen()) await ev(`document.querySelector('.zoom').close()`); }
        if (g.clip) { g = await open(); await click(g.m.l + 24, g.m.b - 30); note('the control bar closed the clip', await isOpen()); await ev(`document.querySelector('.zoom').close()`); await wait(100); }
      }
    }
    ws.close(); console.log(`done at ${W}x${H}`);
  } finally { await tidy(chrome, dir); }
}
await Promise.all([[375, 760], [1024, 768], [1360, 850]].map(([w, h]) => run(w, h)));
process.exit(bad ? 1 : 0);
