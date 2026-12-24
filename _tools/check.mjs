// Open every draft in a separate headless Chrome and try what a visitor would.
// usage: node _tools/check.mjs      (the site root served at $SITE, default http://localhost:4174/; exits 1 on any problem)
import {spawn} from 'node:child_process';
import {mkdtempSync} from 'node:fs';
import {tidy} from './tidy.mjs';
const pages = process.argv.slice(2).length ? process.argv.slice(2) : ['index.html', 'conferences.html'];
const wait = ms => new Promise(r => setTimeout(r, ms));
let bad = 0;
const test = `(async () => {
  const out = [], wait = ms => new Promise(r => setTimeout(r, ms)), d = document.documentElement;
  if (d.scrollWidth > d.clientWidth) out.push('page scrolls sideways by ' + (d.scrollWidth - d.clientWidth) + ': ' + [...document.querySelectorAll('body *')].filter(e => e.getBoundingClientRect().right > d.clientWidth + 1 && !e.closest('.reel,.row,.carrier')).slice(0, 4).map(e => e.tagName + '.' + e.className).join(' '));
  // Things a visitor sees as broken layout, found in review round 6.
  scrollTo(0, 0); await wait(300);
  for (const c of document.querySelectorAll('.crew')) if (c.getBoundingClientRect().right > innerWidth + 1) out.push('first-screen robots run off the screen by ' + Math.round(c.getBoundingClientRect().right - innerWidth) + 'px');
  const who = document.querySelector('.who');
  if (who && getComputedStyle(who).position === 'sticky' && who.scrollHeight > who.clientHeight + 1) out.push('sticky side column is ' + (who.scrollHeight - who.clientHeight) + 'px taller than the screen');
  for (const a of document.querySelectorAll('a')) { if (a.closest('.reel')) continue; const r = a.getBoundingClientRect(); if (!r.width) continue; for (let p = a.parentElement; p && p !== document.body; p = p.parentElement) { const cs = getComputedStyle(p); if (cs.overflowX !== 'visible') { const q = p.getBoundingClientRect(); if (r.right > q.right + 1 || r.left < q.left - 1) out.push('link cut off: ' + a.textContent.trim()); break; } } }
  for (const list of document.querySelectorAll('.fleet ul, .off-grid, .rows')) {
    const rows = new Map();
    for (const li of list.children) { const h = li.querySelector('h3'); if (!h) continue; const top = Math.round(li.getBoundingClientRect().top), y = h.getBoundingClientRect().top - li.getBoundingClientRect().top; (rows.get(top) || rows.set(top, []).get(top)).push([h.textContent, y]); }
    for (const r of rows.values()) { const ys = r.map(x => x[1]); if (Math.max(...ys) - Math.min(...ys) > 1.5) out.push('card titles not level: ' + r.map(([t, y]) => t + ' ' + Math.round(y)).join(', ')); }
  }
  // The robot beside each carried photo is on screen.
  for (const b of document.querySelectorAll('.band[data-robot]')) {
    const cs = getComputedStyle(b), c = b.querySelector('.cargo'), right = c.offsetLeft + c.offsetWidth - 8 + cs.getPropertyValue('--stand') * cs.getPropertyValue('--ppm');
    if (!(right <= d.clientWidth)) out.push('robot ' + b.dataset.robot + ' ends at ' + Math.round(right) + ', off the screen');
  }
  // The first picture of every robot fills its box, so the row starts at one size.
  for (const f of document.querySelectorAll('.fleet .reel>figure:first-child')) {
    const m = f.firstElementChild; let w = m.naturalWidth, h = m.naturalHeight;
    if (m.tagName === 'VIDEO') { const p = new Image(); p.src = m.poster; await p.decode(); w = p.naturalWidth; h = p.naturalHeight; } else { m.loading = 'eager'; await m.decode(); w = m.naturalWidth; h = m.naturalHeight; }
    if (Math.abs(w / h - .8) > .01) out.push('first robot picture is not 4:5: ' + m.getAttribute('src') + ' ' + w + 'x' + h);
  }
  let stops = 0; for (const e of document.querySelectorAll('a,button,[tabindex]')) if (e.tabIndex >= 0 && e.getClientRects().length && !e.closest('[hidden],dialog')) { const g = e.closest('.reel>figure'); if (!g || Math.abs(g.getBoundingClientRect().left - g.parentElement.getBoundingClientRect().left) < 2) stops++; else { out.push('hidden gallery slide takes keyboard focus'); break; } }
  // While a robot carries its photo, the photo must not be cut off: either it stays inside the band, or the band lets it show past the top.
  const poke = new Set();
  for (let y = 0; y < d.scrollHeight; y += innerHeight * .2) {
    scrollTo(0, y); await wait(60);
    for (const band of document.querySelectorAll('[data-robot]')) {
      const c = band.querySelector('.cargo').getBoundingClientRect(), r = band.getBoundingClientRect();
      if (c.top < r.top - 1 && getComputedStyle(band).overflowY !== 'visible') poke.add(band.dataset.robot + ' photo cut off at the top by ' + Math.round(r.top - c.top) + 'px');
    }
  }
  out.push(...poke);
  await wait(400);
  let tried = 0;
  for (const g of document.querySelectorAll('.gal')) {
    if (!g.offsetParent) continue;
    const n = g.querySelector('.n'); if (!n || !n.textContent) continue; tried++;
    g.scrollIntoView({block: 'center', behavior: 'instant'}); await wait(60);
    const a = n.textContent; g.querySelectorAll('.gal-bar button')[1].click(); await wait(650);
    if (n.textContent === a) out.push('gallery did not move: ' + g.getAttribute('aria-label') + ' ' + a);
  }
  for (const i of document.images) if (i.complete && !i.naturalWidth) out.push('broken image ' + i.src);
  for (const a of document.querySelectorAll('a[href^="#"]')) if (!document.querySelector(a.hash)) out.push('dead link ' + a.hash);
  for (const e of document.querySelectorAll('button,a')) if (!e.textContent.trim() && !e.getAttribute('aria-label')) out.push('unnamed control ' + e.outerHTML.slice(0, 60));
  scrollTo(0, d.scrollHeight); await wait(2500);
  for (const c of document.querySelectorAll('.cargo')) if (c.style.transform) out.push('cargo still in the air: ' + c.className);
  return JSON.stringify({tried, out});
})()`;
async function run(port, page, width, height) {
  const t = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, {method: 'PUT'})).json();
  const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise(r => { ws.onopen = r; });
  let id = 0; const waiting = new Map(), errors = [];
  ws.onmessage = m => { const j = JSON.parse(m.data); if (j.id) waiting.get(j.id)(j); if (j.method === 'Runtime.exceptionThrown') errors.push('script error: ' + (j.params.exceptionDetails.exception?.description || j.params.exceptionDetails.text)); if (j.method === 'Network.responseReceived' && j.params.response.status >= 400 && !/favicon/.test(j.params.response.url)) errors.push(j.params.response.status + ' ' + j.params.response.url); };
  const send = (method, params = {}) => new Promise(r => { waiting.set(++id, r); ws.send(JSON.stringify({id, method, params})); });
  await send('Runtime.enable'); await send('Network.enable'); await send('Page.enable');
  await send('Emulation.setDeviceMetricsOverride', {width, height, deviceScaleFactor: 1, mobile: width < 600});
  await send('Page.navigate', {url: `${process.env.SITE || 'http://localhost:4174/'}${page}`}); await wait(3500);
  const r = await send('Runtime.evaluate', {expression: test, awaitPromise: true, returnByValue: true});
  const v = r.result.result.value ? JSON.parse(r.result.result.value) : {tried: 0, out: [JSON.stringify(r).slice(0, 300)]};
  const all = [...errors, ...v.out]; bad += all.length;
  console.log(`${all.length ? 'PROBLEM' : 'ok     '} ${page} at ${width}: ${v.tried} galleries`, ...all.map(x => '\n        ' + x)); ws.close();
}
// One browser per page: a tab that is not in front stops drawing, which would look like a broken gallery.
await Promise.all(pages.map(async (page, k) => {
  const dir = mkdtempSync('/tmp/check-'), port = 9333 + k, chrome = spawn('google-chrome', ['--headless=new', '--disable-gpu', `--remote-debugging-port=${port}`, `--user-data-dir=${dir}`, 'about:blank'], {stdio: 'ignore'});
  try {
    for (let i = 0; i < 60; i++) { try { await fetch(`http://127.0.0.1:${port}/json/version`); break; } catch { await wait(150); } }
    await run(port, page, 375, 760); await run(port, page, 1024, 720); await run(port, page, 1360, 850);
  } finally { await tidy(chrome, dir); }
}));
process.exit(bad ? 1 : 0);
