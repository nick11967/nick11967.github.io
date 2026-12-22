# Blur every head in a clip, then encode it for the web.
# usage: python blur-heads.py <source> <out.mp4> <width> <crf> <ffmpeg filter for crop/fps> [ffmpeg input args...]
# Heads come from pose keypoints, or from the top of the person box when the face is turned away.
import os, subprocess, sys
import cv2, numpy as np
from ultralytics import YOLO

src, out, width, crf, vf, *pre = sys.argv[1:]
ff = ['ffmpeg', '-loglevel', 'error', '-y']
subprocess.run(ff + pre + ['-i', src, '-an', '-vf', vf + ',format=bgr24', '-c:v', 'ffv1', out + '.src.mkv'], check=True)
cap = cv2.VideoCapture(out + '.src.mkv')
frames = []
while True:
    ok, f = cap.read()
    if not ok: break
    frames.append(f)
H, W = frames[0].shape[:2]
model = YOLO('yolo11x-pose.pt')
PAD = int(os.environ.get('PAD', 5))  # frames a head stays covered before and after each detection

def detect(f, turned):
    """Heads as (x, y, size, person box). Turned views only count when face or shoulder points are clear."""
    r = model.predict(f, imgsz=1600, conf=.12, iou=.6, verbose=False)[0]
    found = []
    if r.keypoints is None or not len(r.boxes): return found
    for box, k in zip(r.boxes.xyxy.cpu().numpy(), r.keypoints.data.cpu().numpy()):
        x0, y0, x1, y1 = box; h = y1 - y0
        face = k[:5][k[:5, 2] > (.4 if turned else .3)]; sh = k[5:7][k[5:7, 2] > .3]
        if turned and len(face) < 2 and len(sh) < 2: continue
        size = max(14, .085 * h)
        if len(sh) == 2: size = max(size, .3 * np.hypot(*(sh[0, :2] - sh[1, :2])))
        if len(face):
            c = face[:, :2].mean(0); size = max(size, .75 * np.ptp(face[:, 0]), .75 * np.ptp(face[:, 1]))
        else:
            c = np.array([sh[:, 0].mean() if len(sh) else (x0 + x1) / 2, y0 + size])
        found.append((float(c[0]), float(c[1]), float(size * 1.35), bool(len(face)), box))
    return found

# One person can stay visible: KEEP='frame:x:y:r,...' marks the middle and size of their head, joined up between frames.
# KEEP=auto keeps the largest person instead.
AUTO = os.environ.get('KEEP') == 'auto'
KEEP = [] if AUTO else [tuple(map(float, k.split(':'))) for k in os.environ.get('KEEP', '').split(',') if k]
# COVER marks someone who must stay covered even while they pass behind that person.
COVER = [[tuple(map(float, k.split(':'))) for k in path.split(',')] for path in os.environ.get('COVER', '').split(';') if path]
def along(path, i): return tuple(np.interp(i, [k[0] for k in path], [k[c] for k in path]) for c in (1, 2, 3))

heads = []
TURN = os.environ.get('TURN') == '1'      # also look for people who are upside down or sideways
SOLO = os.environ.get('SOLO') == '1'      # one person: follow the topmost head and ignore anything that jumps away from it
GROW = float(os.environ.get('GROW', 1))   # widen the covered area
everyone = [detect(f, False) for f in frames]
if AUTO:
    # Outline the largest person in every frame; the blur never touches their pixels.
    seg = YOLO('yolo11x-seg.pt'); outline = []
    for f in frames:
        m = seg.predict(f, imgsz=1280, conf=.25, classes=[0], retina_masks=True, verbose=False)[0].masks
        a = m.data.cpu().numpy().astype(np.uint8) if m is not None else np.zeros((1, H, W), np.uint8)
        outline.append(a[a.reshape(len(a), -1).sum(1).argmax()])
    # When an outline loses the head for a moment, borrow the nearest one that has it.
    top = [np.argmax(o.any(1)) for o in outline]; usual = [np.median(top[max(0, i - 8):i + 9]) for i in range(len(top))]
    whole = [i for i in range(len(top)) if top[i] - usual[i] < H * .035]
    outline = [o if i in whole else o | outline[min(whole, key=lambda j: abs(i - j))] for i, o in enumerate(outline)]
    print('borrowed an outline in', len(top) - len(whole), 'frames')
    # Their own detections would leave a halo, so drop the ones that cover the same area.
    def same(q, o):
        ys, xs = np.where(o); p = (xs.min(), ys.min(), xs.max(), ys.max()); w = min(p[2], q[2]) - max(p[0], q[0]); h = min(p[3], q[3]) - max(p[1], q[1]); area = lambda z: (z[2] - z[0]) * (z[3] - z[1])
        return w > 0 and h > 0 and w * h / (area(p) + area(q) - w * h) > .4
    everyone = [[d for d in p if not same(d[4], o)] for p, o in zip(everyone, outline)]
    print('outlined, smallest and largest share of the frame', round(min(o.mean() for o in outline), 3), round(max(o.mean() for o in outline), 3))
for n, f in enumerate(frames):
    found = everyone[n]
    if TURN:
        for rot, back in ((cv2.ROTATE_180, lambda x, y: (W - x, H - y)), (cv2.ROTATE_90_CLOCKWISE, lambda x, y: (y, H - x)), (cv2.ROTATE_90_COUNTERCLOCKWISE, lambda x, y: (W - y, x))):
            found += [(*back(x, y), s, 1, None) for x, y, s, *_ in detect(cv2.rotate(f, rot), True)]
    if KEEP:
        kx, ky, kr = along(KEEP, n); near = min(found, key=lambda d: np.hypot(d[0] - kx, d[1] - ky), default=None)
        found = [d for d in found if d is not near or np.hypot(d[0] - kx, d[1] - ky) > .8 * kr]
    heads.append([(x, y, s * GROW) for x, y, s, *_ in found])
if SOLO:
    top = [min(h, key=lambda d: d[1]) if h else None for h in heads]
    # Drop frames where something lower was mistaken for the head, then join the good ones up.
    # The camera drifts, so compare with the usual height over the surrounding six seconds.
    base = lambda i: np.percentile([t[1] for t in top[max(0, i - 90):i + 91] if t], 25)
    s0 = np.median([t[2] for t in top if t])
    good = [i for i, t in enumerate(top) if t and abs(t[1] - base(i)) < .45 * s0]
    path = [np.interp(range(len(frames)), good, [top[i][k] for i in good]) for k in range(3)]
    heads = [[(x, y, max(s, s0))] for x, y, s in zip(*path)]
    print('filled', len(frames) - len(good), 'frames')

enc = subprocess.Popen(ff + ['-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-vf', f'scale={width}:-2',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', crf, '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
for i, f in enumerate(frames):
    mask = np.zeros((H, W), np.uint8)
    for j in range(max(0, i - PAD), min(len(frames), i + PAD + 1)):
        for x, y, s in heads[j]:
            cv2.ellipse(mask, (int(x), int(y)), (int(s), int(s * 1.2)), 0, 0, 360, 255, -1)
    if KEEP:
        kx, ky, kr = along(KEEP, i); cv2.ellipse(mask, (int(kx), int(ky)), (int(kr * .8), int(kr)), 0, 0, 360, 0, -1)
        for path in COVER:
            if path[0][0] <= i <= path[-1][0]:
                cx, cy, cr = along(path, i); cv2.ellipse(mask, (int(cx), int(cy)), (int(cr), int(cr * 1.2)), 0, 0, 360, 255, -1)
        if COVER: cv2.ellipse(mask, (int(kx), int(ky)), (int(kr * .5), int(kr * .75)), 0, 0, 360, 0, -1)
    if AUTO: mask[outline[i] > 0] = 0
    # Average into coarse blocks first, so the blur can't be reversed.
    n = max(16, W // 28)
    small = cv2.resize(f, (n, n * H // W), interpolation=cv2.INTER_AREA)
    soft = cv2.GaussianBlur(cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR), (0, 0), W / 60)
    a = cv2.GaussianBlur(mask if AUTO else cv2.dilate(mask, np.ones((5, 5))), (0, 0), W / (600 if AUTO else 300))[..., None] / 255.
    enc.stdin.write((f * (1 - a) + soft * a).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
subprocess.run(['rm', out + '.src.mkv'])
subprocess.run(ff + ['-i', out, '-frames:v', '1', '-quality', '80', out[:-4] + '.webp'], check=True)
print(out, len(frames), 'frames, heads per frame', min(map(len, heads)), '-', max(map(len, heads)), 'frames with none', sum(not h for h in heads))
