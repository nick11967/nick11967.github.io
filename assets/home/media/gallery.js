// Swipeable picture sets. <div class="gal"><div class="reel"><figure>…</figure>…</div></div>
// The reel scrolls and snaps without this script; the script adds buttons and a count.
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const arrow = d => `<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="${d}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
for (const gal of document.querySelectorAll('.gal')) {
  const reel = gal.querySelector('.reel'), items = [...reel.children], name = gal.getAttribute('aria-label') || 'pictures';
  reel.tabIndex = items.length > 1 ? 0 : -1;
  gal.classList.add('ready');
  const bar = document.createElement('div'), many = items.length > 1; bar.className = 'gal-bar';
  // A single picture gets the same bar with its arrows hidden, so every card in a row has the same layout.
  bar.innerHTML = '<span class="cap"></span>' + `<button type="button" aria-label="Previous, ${name}">${arrow('M10 3 5 8l5 5')}</button><span class="n"></span><button type="button" aria-label="Next, ${name}">${arrow('m6 3 5 5-5 5')}</button>`;
  if (!many) for (const e of bar.querySelectorAll('button,.n')) { e.style.visibility = 'hidden'; e.tabIndex = -1; }
  const cap = bar.querySelector('.cap'), count = bar.querySelector('.n');
  const at = () => Math.min(items.length - 1, Math.round(reel.scrollLeft / (reel.clientWidth || 1)));
  // Only the slide in view can take keyboard focus (its picture opens the large view; a clip also has its Pause button).
  const show = () => {
    const k = at(); cap.textContent = items[k].querySelector('figcaption')?.textContent || ''; if (many) count.textContent = `${k + 1}/${items.length}`;
    items.forEach((f, i) => f.querySelectorAll('img,video,.clip-toggle').forEach(e => { e.tabIndex = i === k ? 0 : -1; }));
  };
  setTimeout(show);  // again once clips.js has added its buttons
  if (many) {
    const go = d => reel.scrollTo({left: (at() + d + items.length) % items.length * reel.clientWidth, behavior: calm ? 'instant' : 'smooth'});
    const [prev, next] = bar.querySelectorAll('button'); prev.onclick = () => go(-1); next.onclick = () => go(1);
    reel.addEventListener('scroll', show, {passive: true}); new ResizeObserver(show).observe(reel);
  }
  gal.append(bar); show();
}

// Click (or Enter on) a picture or clip in any gallery to see it large. Esc, the close button or a click outside closes it.
const zoom = document.createElement('dialog');
zoom.className = 'zoom';
zoom.innerHTML = '<button type="button" class="zoom-close" aria-label="Close">×</button><figure></figure>';
document.body.append(zoom);
const stage = zoom.querySelector('figure');
let back = null;
const open = m => {
  back = m;
  const big = m.tagName === 'VIDEO'
    ? Object.assign(document.createElement('video'), {src: m.currentSrc || m.src, poster: m.poster, muted: true, loop: true, autoplay: !calm, controls: true, playsInline: true})
    : Object.assign(document.createElement('img'), {src: m.currentSrc || m.src, alt: m.alt});
  if (m.tagName === 'VIDEO') big.setAttribute('aria-label', m.getAttribute('aria-label') || '');
  const text = m.closest('figure').querySelector('figcaption')?.textContent || m.alt || m.getAttribute('aria-label') || '';
  stage.replaceChildren(big, Object.assign(document.createElement('figcaption'), {textContent: text}));
  zoom.showModal();
};
zoom.addEventListener('click', e => { if (e.target === zoom || e.target.closest('.zoom-close')) zoom.close(); });
zoom.addEventListener('close', () => { stage.replaceChildren(); back?.focus(); });
for (const m of document.querySelectorAll('.reel>figure>img, .reel>figure>video')) {
  m.setAttribute('role', 'button');
  if (m.tagName === 'IMG') m.setAttribute('aria-label', `Enlarge: ${m.alt}`);
  m.classList.add('zoomable');
  m.addEventListener('click', () => open(m));
  m.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(m); } });
}
