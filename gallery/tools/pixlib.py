"""도트 애니메이션 작품을 그리기 위한 작은 도구 모음.

모든 그림은 작은 해상도(예: 96x64)의 numpy 배열로 그리고,
마지막에 정수 배율로 키워 GIF와 스프라이트 시트로 저장한다.
"""
import math
import numpy as np
from PIL import Image, ImageDraw

TAU = 2 * math.pi

_B4 = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) + 0.5) / 16.0


def bayer(h, w):
    return np.tile(_B4, (h // 4 + 1, w // 4 + 1))[:h, :w]


def hexc(s):
    s = s.lstrip('#')
    return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def pal(*hs):
    return np.stack([hexc(h) for h in hs])


def grid(w, h):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    return xx, yy


def ramp(v, P):
    """0..1 값을 팔레트 색으로 바꾼다. 색 사이는 베이어 디더링."""
    h, w = v.shape
    n = len(P)
    x = np.clip(np.nan_to_num(v), 0, 1) * (n - 1)
    i = np.floor(x)
    f = x - i
    i = i + (f > bayer(h, w))
    return P[np.clip(i, 0, n - 1).astype(int)]


def qa(a, levels=4):
    """투명도를 몇 단계로 끊고 디더링해서 도트 느낌을 살린다."""
    h, w = a.shape
    return np.clip(np.floor(np.clip(a, 0, 1) * levels + bayer(h, w)) / levels, 0, 1)


def over(img, a, col):
    a = a[..., None]
    img[:] = img * (1 - a) + np.asarray(col, np.float32) * a


def add(img, a, col):
    img += a[..., None] * np.asarray(col, np.float32)


def vgrad(w, h, P, y0=0, y1=None):
    y1 = h if y1 is None else y1
    _, yy = grid(w, h)
    return ramp((yy - y0) / max(1, (y1 - y0 - 1)), P)


def mask(w, h, fn, scale=1):
    m = Image.new('L', (w * scale, h * scale), 0)
    fn(ImageDraw.Draw(m), scale)
    if scale > 1:
        m = m.resize((w, h), Image.BOX)
    return np.asarray(m, np.float32) / 255.0


def poly(w, h, pts):
    return mask(w, h, lambda d, s: d.polygon([(x * s, y * s) for x, y in pts], fill=255)) > 0.5


def ellipse(w, h, cx, cy, rx, ry):
    xx, yy = grid(w, h)
    return ((xx + 0.5 - cx) / max(rx, 0.01)) ** 2 + ((yy + 0.5 - cy) / max(ry, 0.01)) ** 2 <= 1.0


def disc(w, h, cx, cy, r):
    return ellipse(w, h, cx, cy, r, r)


def radial(w, h, cx, cy, r):
    xx, yy = grid(w, h)
    d = np.sqrt((xx + 0.5 - cx) ** 2 + (yy + 0.5 - cy) ** 2) / r
    return np.clip(1 - d, 0, 1)


def put(img, x, y, col, a=1.0):
    x, y = int(round(x)), int(round(y))
    h, w = img.shape[:2]
    if 0 <= x < w and 0 <= y < h:
        img[y, x] = img[y, x] * (1 - a) + np.asarray(col, np.float32) * a


def line(img, x0, y0, x1, y1, col, a=1.0):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n + 1):
        k = i / max(1, n)
        put(img, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, col, a)


def smooth_noise(w, h, cell, rng, wrapx=True):
    gw = int(math.ceil(w / cell)) + (0 if wrapx else 1)
    gh = int(math.ceil(h / cell)) + 1
    g = rng.random((gh, gw)).astype(np.float32)
    xx, yy = grid(w, h)
    gx = xx / cell
    gy = yy / cell
    x0 = np.floor(gx).astype(int)
    y0 = np.floor(gy).astype(int)
    fx = gx - x0
    fy = gy - y0
    fx = fx * fx * (3 - 2 * fx)
    fy = fy * fy * (3 - 2 * fy)
    x1 = x0 + 1
    if wrapx:
        x0 %= gw
        x1 %= gw
    else:
        x1 = np.minimum(x1, gw - 1)
    y1 = np.minimum(y0 + 1, gh - 1)
    a = g[y0, x0] * (1 - fx) + g[y0, x1] * fx
    b = g[y1, x0] * (1 - fx) + g[y1, x1] * fx
    return a * (1 - fy) + b * fy


def fbm(w, h, rng, cells=(16, 8, 4), wrapx=True):
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for c in cells:
        out += smooth_noise(w, h, c, rng, wrapx) * amp
        tot += amp
        amp *= 0.5
    return out / tot


class Stars:
    def __init__(self, rng, n, w, h, ymax=None, cols=('#ffffff', '#cfe0ff', '#fff1c8')):
        ymax = h if ymax is None else ymax
        self.s = [(rng.integers(0, w), rng.integers(0, ymax), rng.random(), rng.random(), cols[rng.integers(0, len(cols))])
                  for _ in range(n)]

    def draw(self, img, t, speed=1):
        for x, y, ph, b, c in self.s:
            k = 0.5 + 0.5 * math.cos(TAU * (t * speed + ph))
            a = (0.25 + 0.75 * k) * (0.4 + 0.6 * b)
            a = round(a * 4) / 4
            put(img, x, y, hexc(c), a)
            if b > 0.9 and k > 0.7:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    put(img, x + dx, y + dy, hexc(c), 0.35)


FONT = {
    'A': ['010', '101', '111', '101', '101'], 'B': ['110', '101', '110', '101', '110'],
    'C': ['011', '100', '100', '100', '011'], 'E': ['111', '100', '110', '100', '111'],
    'F': ['111', '100', '110', '100', '100'], 'N': ['101', '111', '111', '111', '101'],
    'O': ['010', '101', '101', '101', '010'], 'P': ['110', '101', '110', '100', '100'],
    'R': ['110', '101', '110', '101', '101'], 'Z': ['111', '001', '010', '100', '111'],
    'I': ['111', '010', '010', '010', '111'], 'S': ['011', '100', '010', '001', '110'],
    'T': ['111', '010', '010', '010', '010'], 'H': ['101', '101', '111', '101', '101'],
    'L': ['100', '100', '100', '100', '111'], 'M': ['101', '111', '111', '101', '101'],
    'D': ['110', '101', '101', '101', '110'], 'Y': ['101', '101', '010', '010', '010'],
}


def text_mask(w, h, s, x, y, vertical=False, gap=1):
    m = np.zeros((h, w), bool)
    for i, ch in enumerate(s):
        g = FONT.get(ch)
        if g is None:
            continue
        ox = x + (0 if vertical else i * (3 + gap))
        oy = y + (i * (5 + gap) if vertical else 0)
        for r, row in enumerate(g):
            for c, v in enumerate(row):
                if v == '1' and 0 <= oy + r < h and 0 <= ox + c < w:
                    m[oy + r, ox + c] = True
    return m


def save(frames, out_dir, aid, fps, target=480):
    """GIF(다운로드용, 크게)와 스프라이트 시트 PNG(3D 갤러리용, 원본 크기)를 만든다."""
    frames = [np.clip(f, 0, 255).astype(np.uint8) for f in frames]
    h, w = frames[0].shape[:2]
    n = len(frames)
    cols = max(1, math.ceil(math.sqrt(n * h / w)))
    rows = math.ceil(n / cols)
    sheet = Image.new('RGB', (cols * w, rows * h))
    for i, f in enumerate(frames):
        sheet.paste(Image.fromarray(f), ((i % cols) * w, (i // cols) * h))
    sheet.save(f'{out_dir}/{aid}_sheet.png')

    s = max(1, round(target / max(w, h)))
    stack = Image.new('RGB', (w, h * n))
    for i, f in enumerate(frames):
        stack.paste(Image.fromarray(f), (0, h * i))
    p = stack.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    gif = [Image.fromarray(f).quantize(palette=p, dither=Image.Dither.NONE).resize((w * s, h * s), Image.NEAREST)
           for f in frames]
    gif[0].save(f'{out_dir}/{aid}.gif', save_all=True, append_images=gif[1:],
                duration=round(1000 / fps), loop=0, disposal=1, optimize=False)
    return {'w': w, 'h': h, 'frames': n, 'cols': cols, 'rows': rows, 'fps': fps,
            'gifW': w * s, 'gifH': h * s}
