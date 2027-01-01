"""Grow the lichen on its stone (Gray-Scott reaction and diffusion) and save the result for live/posters/lichen.js to carry on from."""
import io, os, numpy as np
from numba import njit, prange
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
W, H, w, h = 1123, 1587, 562, 794
live = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'live')
f = TTFont(f'{live}/fonts/ultra.woff2'); f.flavor = None; b = io.BytesIO(); f.save(b)
face = lambda s: ImageFont.truetype(io.BytesIO(b.getvalue()), s)
m = Image.new('L', (W, H)); d = ImageDraw.Draw(m); big = face(2000)
for s, width, y in (('Lic', 1000, 700), ('hen', 1023, 1300)):
    x0, _, x1, _ = big.getbbox(s, anchor='ls'); size = round(2000 * width / (x1 - x0)); g = face(size); d.text((50 - g.getbbox(s, anchor='ls')[0], y), s, 255, g, anchor='ls')
d.rectangle((0, 0, W, 112), 255); d.rectangle((0, 1420, W, H), 255)
mask = np.asarray(m.resize((w, h), 1)).astype(np.float32) / 255

@njit(parallel=True, fastmath=True)
def grow(a, b, mask, n):
    for _ in range(n):
        A, B = a.copy(), b.copy()
        for y in prange(h):
            u, v = max(y - 1, 0), min(y + 1, h - 1)
            for x in range(w):
                l, r = max(x - 1, 0), min(x + 1, w - 1); p, q = A[y, x], B[y, x]
                la = .2 * (A[u, x] + A[v, x] + A[y, l] + A[y, r]) + .05 * (A[u, l] + A[u, r] + A[v, l] + A[v, r]) - p
                lb = .2 * (B[u, x] + B[v, x] + B[y, l] + B[y, r]) + .05 * (B[u, l] + B[u, r] + B[v, l] + B[v, r]) - q
                k = p * q * q; a[y, x] = p + la - k + .0545 * (1 - p); b[y, x] = q + .5 * lb + k - (.1165 + .012 * mask[y, x]) * q

rng = np.random.default_rng(11); a = np.ones((h, w), np.float32); c = np.zeros((h, w), np.float32); yy, xx = np.mgrid[:h, :w]
for _ in range(150):
    x, y, r = rng.integers(w), rng.integers(h), rng.uniform(3, 8)
    if mask[y, x] < .1: c[(xx - x) ** 2 + (yy - y) ** 2 < r * r] = .6
age = np.full((h, w), 255, np.uint8)                       # when each spot appeared, for the film
for i in range(180): grow(a, c, mask, 50); age[(c > .17) & (age == 255)] = i
Image.fromarray(np.uint8(np.clip(np.stack([a, c * 2, a * 0], 2), 0, 1) * 255)).save(f'{live}/lichen.png', optimize=True)
Image.fromarray(age).save(f'{live}/lichen-age.png', optimize=True)
print('coverage', round(float((c > .17).mean()), 2))
