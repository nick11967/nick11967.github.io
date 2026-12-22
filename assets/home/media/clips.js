// Silent clips play while on screen. Each has its own pause button, and none autoplay under reduced motion.
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
for (const v of document.querySelectorAll('video.clip')) {
  const b = document.createElement('button');
  b.type = 'button'; b.className = 'clip-toggle';
  let wanted = !calm;
  const label = () => { b.textContent = wanted ? 'Pause' : 'Play'; b.setAttribute('aria-label', `${b.textContent}: ${v.getAttribute('aria-label')}`); };
  b.onclick = () => { wanted = !wanted; label(); wanted ? v.play() : v.pause(); };
  label(); v.after(b);
  // A clip shown whole (object-fit: contain) may not fill its box: keep the button on the picture's own corner.
  const pin = () => {
    const cs = getComputedStyle(v);
    if (cs.objectFit !== 'contain' || !v.videoWidth) return;
    const W = v.clientWidth, H = v.clientHeight, k = Math.min(W / v.videoWidth, H / v.videoHeight), w = v.videoWidth * k, h = v.videoHeight * k;
    const [px, py] = cs.objectPosition.split(' ').map(s => parseFloat(s) / 100);
    b.style.right = `calc(${(W - w) * (1 - px)}px + .6rem)`; b.style.bottom = `calc(${(H - h) * (1 - py)}px + .6rem)`;
  };
  v.addEventListener('loadedmetadata', pin); new ResizeObserver(pin).observe(v);
  new IntersectionObserver(([e]) => { if (e.isIntersecting && wanted) v.play().catch(() => {}); else v.pause(); }, {threshold: .15}).observe(v);
}
