"""Make the link preview card and the tab icons from card.html and icon.html.
usage: python3 _tools/share/make.py   (needs google-chrome and Pillow)"""
import pathlib, subprocess, tempfile
from PIL import Image, ImageDraw

here = pathlib.Path(__file__).resolve().parent
root = here.parents[1]
out = root / 'assets/home/share'
out.mkdir(parents=True, exist_ok=True)

def shot(page, w, h):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files',
                        f'--user-data-dir={t}/profile', '--virtual-time-budget=6000', f'--window-size={w},{h}',
                        f'--screenshot={t}/shot.png', (here / page).as_uri()], check=True, stderr=subprocess.DEVNULL, timeout=50)
        return Image.open(f'{t}/shot.png').convert('RGB').crop((0, 0, w, h))

shot('card.html', 1200, 630).save(out / 'card.jpg', quality=88, optimize=True, progressive=True)

square = shot('icon.html', 512, 512)
square.resize((180, 180), Image.LANCZOS).save(out / 'apple-touch-icon.png', optimize=True)   # iOS rounds it itself
mask = Image.new('L', (2048, 2048))
ImageDraw.Draw(mask).rounded_rectangle((0, 0, 2047, 2047), 400, fill=255)
icon = square.copy()
icon.putalpha(mask.resize((512, 512), Image.LANCZOS))
icon.resize((192, 192), Image.LANCZOS).save(out / 'icon-192.png', optimize=True)
icon.save(root / 'favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)])
