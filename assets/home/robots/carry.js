// A robot carries each [data-robot] band's .cargo in from the right as the band scrolls into view,
// sets it down in its place and stays beside it.
// Without this script, or with reduced motion, the cargo is simply already in place.
import data from './carry-data.js';
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const sheet = robot => new URL(`${robot}-carry.webp`, import.meta.url).href;
// Share of the trip spent walking in, then lowering the cargo; the rest is letting go and straightening up.
const IN = .55, DOWN = .8;

class Stand {
  constructor(band) {
    this.band = band;
    this.cargo = band.querySelector('.cargo');
    this.r = data[band.dataset.robot];
    this.el = document.createElement('div');
    this.el.className = 'carrier';
    this.el.setAttribute('aria-hidden', 'true');
    this.el.style.backgroundImage = `url(${sheet(band.dataset.robot)})`;
    band.append(this.el);
    this.p = this.goal = 0;
    this.forced = false;
    band.addEventListener('focusin', () => { this.forced = true; wake(); });
    this.measure();
  }
  measure() {
    const {r, band, cargo, el} = this;
    this.s = parseFloat(getComputedStyle(band).getPropertyValue('--ppm')) / r.ppm;
    this.top = band.getBoundingClientRect().top + scrollY;
    // The robot holds the cargo's right edge and stands on the band's floor, which may sit below the cargo.
    this.edge = cargo.offsetLeft + cargo.offsetWidth - 8;
    this.floor = band.clientHeight;
    this.away = band.clientWidth - this.edge + cargo.offsetWidth + 40;
    el.style.width = r.w * this.s + 'px';
    el.style.height = r.foot[1] * this.s + 'px';   // ends at the wheels, so nothing hangs over the floor line
    el.style.backgroundSize = `${r.w * r.cols * this.s}px auto`;
  }
  aim() {
    if (this.forced) { this.goal = 1; return; }
    const y = this.top + this.floor - scrollY, start = innerHeight * 1.05;
    // Bands near the end of the page can't scroll any higher, so they finish where scrolling stops.
    const lowest = this.top + this.floor - (document.documentElement.scrollHeight - innerHeight);
    this.goal = clamp((start - y) / (start - Math.max(innerHeight * .7, lowest + 8)), 0, 1);
    // A band already in view when the page opens plays its trip over a few seconds instead of at once.
    this.goal = Math.min(this.goal, (performance.now() - born - 400) / 3200);
  }
  draw() {
    const {r, s, p} = this, g = r.groups;
    const held = p < DOWN, dx = p < IN ? this.away * (1 - p / IN) : 0;
    const frame = p < IN ? this.cycle(g.carry, dx) : held ? this.within(g.place, (p - IN) / (DOWN - IN)) : this.within(g.rise, (p - DOWN) / (1 - DOWN));
    const end = r.grip[g.place[1] - 1], grip = r.grip[frame];
    const x = this.edge - end[0] * s + dx, y = this.floor - r.foot[1] * s;
    this.el.style.transform = `translate(${x}px,${y}px)`;
    this.el.style.backgroundPosition = `${-(frame % r.cols) * r.w * s}px ${-Math.floor(frame / r.cols) * r.h * s}px`;
    this.cargo.style.transform = held ? `translate(${dx + (grip[0] - end[0]) * s}px,${(grip[1] - end[1]) * s}px)` : '';
  }
  // Walking frames follow the distance covered, so the feet don't slide.
  cycle([a, b], x) {
    const n = b - a;
    if (n === 1) return a;
    return a + ((Math.floor(-x / (this.r.cycle * this.s) * n) % n) + n) % n;
  }
  within([a, b], t) { return a + Math.min(b - a - 1, Math.floor(clamp(t, 0, 1) * (b - a))); }
}

let raf, last = performance.now(), born = last, all = [];
function step(now) {
  raf = 0;
  const k = 1 - Math.exp(-(now - last) / 110); last = now;
  let busy = false;
  for (const d of all) {
    d.aim();
    const gap = d.goal - d.p;
    if (Math.abs(gap) < .0008) d.p = d.goal; else { d.p += gap * k; busy = true; }
    d.draw();
  }
  if (busy || performance.now() - born < 3800) wake();
}
function wake() { if (!raf) { if (performance.now() - last > 100) last = performance.now() - 16; raf = requestAnimationFrame(step); } }

const bands = [...document.querySelectorAll('[data-robot]')];
if (!calm) {
  await Promise.all([document.fonts.ready, ...bands.map(b => { const i = new Image(); i.src = sheet(b.dataset.robot); return new Promise(done => { i.onload = i.onerror = done; }); })]);
  all = bands.map(b => new Stand(b));
  born = last = performance.now();
  const remeasure = () => { all.forEach(d => d.measure()); wake(); };
  addEventListener('scroll', wake, {passive: true});
  addEventListener('resize', remeasure);
  addEventListener('load', remeasure);
  new ResizeObserver(remeasure).observe(document.body);
  wake();
}
