# Make the files the pages load from the full-quality sources in _src/.
# usage: python3 _tools/light.py        (rebuilds what is missing or older than its source; -f rebuilds everything)
# _src/home/ keeps the best copy of every picture and clip (faces already blurred); assets/home/ gets
# smaller copies sized for how big they show on the page. Never edit those copies by hand: change the source and rerun.
import concurrent.futures as cf, os, subprocess, sys
from PIL import Image
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(D, '_src', 'home')
OUT = os.path.join(D, 'assets', 'home')
FORCE = '-f' in sys.argv
# (longest side in px or None to keep, webp quality) by kind; the first matching rule wins.
VIDEO_LONG, VIDEO_CRF = 800, 30
def rule(rel):
    name = os.path.basename(rel)
    if name.endswith('-carry.webp'): return None, 72          # robot sprite sheets: frame size is fixed by carry-data.js
    if rel == 'robots/me.webp': return 600, 80                 # shows at most ~280 px tall in draft 2's lineup
    if rel.startswith('robots/'): return None, 82
    if os.path.exists(os.path.join(SRC, rel[:-5] + '.mp4')): return VIDEO_LONG, 72   # a clip's poster
    if rel == 'img/pices-method.webp': return 1800, 80         # small lettering, read enlarged
    if rel.startswith('img/'): return 1200, 80                 # paper figures, shown up to ~600 px wide
    return 1200, 78
def stale(src, out): return FORCE or not os.path.exists(out) or os.path.getmtime(out) < max(os.path.getmtime(src), os.path.getmtime(__file__))
def picture(rel):
    src, out = os.path.join(SRC, rel), os.path.join(OUT, rel)
    if not stale(src, out): return None
    long, q = rule(rel); im = Image.open(src)
    if long and max(im.size) > long:
        k = long / max(im.size); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    im.save(out, 'WEBP', quality=q, method=6, alpha_quality=85)
    return rel
def clip(rel):
    src, out = os.path.join(SRC, rel), os.path.join(OUT, rel)
    if not stale(src, out): return None
    scale = f"scale='if(gt(iw,ih),min({VIDEO_LONG},iw),-2)':'if(gt(iw,ih),-2,min({VIDEO_LONG},ih))'"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-an', '-vf', scale, '-c:v', 'libx264', '-crf', str(VIDEO_CRF), '-preset', 'slow',
                    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], check=True)
    return rel
files = sorted(os.path.relpath(os.path.join(r, f), SRC) for r, _, fs in os.walk(SRC) for f in fs)
for d in {os.path.dirname(f) for f in files}: os.makedirs(os.path.join(OUT, d), exist_ok=True)
with cf.ThreadPoolExecutor(6) as ex:
    done = [r for r in ex.map(lambda f: clip(f) if f.endswith('.mp4') else picture(f), files) if r]
before = sum(os.path.getsize(os.path.join(SRC, f)) for f in files); after = sum(os.path.getsize(os.path.join(OUT, f)) for f in files)
print(f'{len(done)} rebuilt; sources {before // 1024} KB -> served {after // 1024} KB')
