// Shared by all the live posters. Everything is measured in units of 1123 x 1587, which is A3 at 96 dpi.
export const W = 1123,
  H = 1587,
  TAU = Math.PI * 2;
export const { sin, cos, exp, sqrt, min, max, abs, hypot, floor, ceil, round, atan2, PI } = Math;
export const clamp = (x, a = 0, b = 1) => min(b, max(a, x)),
  mix = (a, b, u) => a + (b - a) * u;
export const ease = u => {
  u = clamp(u);
  return u * u * (3 - 2 * u);
};

/* ---- chance that can be repeated: the same seed always draws the same poster */
export const random = seed => () => {
  seed = (seed + 0x6d2b79f5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
export const noiseFrom = rnd => {
  // smooth value noise, -1 to 1
  const T = Float32Array.from({ length: 4096 }, () => rnd() * 2 - 1),
    at = (a, b) => T[(a * 57 + b * 131) & 4095];
  return (x, y) => {
    const i = floor(x),
      j = floor(y);
    let u = x - i,
      v = y - j;
    u = u * u * (3 - 2 * u);
    v = v * v * (3 - 2 * v);
    return mix(mix(at(i, j), at(i + 1, j), u), mix(at(i, j + 1), at(i + 1, j + 1), u), v);
  };
};
export const spread = (rnd, w, h, gap, ok, tries = 50000) => {
  // points at least `gap` apart, wherever ok(x, y)
  const c = gap / Math.SQRT2,
    gw = ceil(w / c),
    gh = ceil(h / c),
    grid = new Int32Array(gw * gh).fill(-1),
    P = [];
  while (tries--) {
    const x = rnd() * w,
      y = rnd() * h;
    if (!ok(x, y)) continue;
    const i = (x / c) | 0,
      j = (y / c) | 0;
    let free = true;
    for (let b = max(0, j - 2); free && b <= min(gh - 1, j + 2); b++)
      for (let a = max(0, i - 2); a <= min(gw - 1, i + 2); a++) {
        const k = grid[b * gw + a];
        if (k >= 0 && hypot(P[k][0] - x, P[k][1] - y) < gap) {
          free = false;
          break;
        }
      }
    if (free) {
      grid[j * gw + i] = P.length;
      P.push([x, y]);
    }
  }
  return P;
};

/* ---- canvas and lettering */
export const sheet = (w, h) => {
  const c = document.createElement('canvas');
  c.width = round(w);
  c.height = round(h);
  return c;
};
export const oval = (g, x, y, rx, ry = rx, a = 0) => {
  g.moveTo(x + rx * cos(a), y + rx * sin(a));
  g.ellipse(x, y, rx, ry, a, 0, TAU);
};
export const font = (g, name, size) => {
  g.font = `${size}px "Live ${name}"`;
  g.textBaseline = 'alphabetic';
};
export const fit = (g, s, name, w) => {
  font(g, name, 200);
  const m = g.measureText(s);
  return (200 * w) / (m.actualBoundingBoxLeft + m.actualBoundingBoxRight);
};
export const put = (g, s, name, size, x, y) => {
  font(g, name, size);
  g.textAlign = 'left';
  g.fillText(s, x + g.measureText(s).actualBoundingBoxLeft, y);
};
export const rise = (g, s, name, size) => {
  font(g, name, size);
  return g.measureText(s).actualBoundingBoxAscent;
};
export const small = (g, d, col, { top = 78, bottom = 1500 } = {}) => {
  // the line along the top and the lines at the foot; a film can fade them in with d.show and d.foot
  g.globalAlpha = d.show ?? 1;
  g.fillStyle = col;
  font(g, 'Hanken', 32);
  g.textAlign = 'left';
  g.fillText('Happening anyway', 50, top);
  g.textAlign = 'right';
  g.fillText(d.when, W - 50, top);
  g.textAlign = 'left';
  g.globalAlpha = d.foot ?? d.show ?? 1;
  d.lines.forEach((l, i) => g.fillText(l, 50, bottom + i * 40));
  g.textAlign = 'right';
  g.fillText('Free', W - 50, bottom + 40 * (d.lines.length - 1));
  g.textAlign = 'left';
  g.globalAlpha = 1;
};
export const inked = (w, h, q, draw) => {
  // draw lettering small and hand back how covered each cell is, 0 to 1
  const c = sheet(w / q, h / q),
    g = c.getContext('2d', { willReadFrequently: true });
  g.scale(1 / q, 1 / q);
  draw(g);
  const px = g.getImageData(0, 0, c.width, c.height).data,
    a = new Float32Array(c.width * c.height);
  for (let i = 0; i < a.length; i++) a[i] = px[i * 4 + 3] / 255;
  return {
    a,
    w: c.width,
    h: c.height,
    q,
    at: (x, y) => {
      x = (x / q) | 0;
      y = (y / q) | 0;
      return x < 0 || y < 0 || x >= c.width || y >= c.height ? 0 : a[y * c.width + x];
    },
  };
};

/* ---- shapes as fields */
export const distance = (mark, w, h) => {
  // how far every marked cell is from the nearest unmarked one (Felzenszwalb and Huttenlocher)
  const f = Float64Array.from(mark, m => (m > 0.5 ? 1e10 : 0)),
    n = max(w, h),
    v = new Int32Array(n),
    z = new Float64Array(n + 1),
    a = new Float64Array(n);
  const line = (o, step, len) => {
    for (let i = 0; i < len; i++) a[i] = f[o + i * step];
    let k = 0;
    v[0] = 0;
    z[0] = -1e20;
    z[1] = 1e20;
    for (let q = 1; q < len; q++) {
      let s = 0;
      for (;;) {
        const r = v[k];
        s = (a[q] + q * q - a[r] - r * r) / (2 * (q - r));
        if (s > z[k]) break;
        k--;
      }
      v[++k] = q;
      z[k] = s;
      z[k + 1] = 1e20;
    }
    for (let q = 0, j = 0; q < len; q++) {
      while (z[j + 1] < q) j++;
      f[o + q * step] = (q - v[j]) ** 2 + a[v[j]];
    }
  };
  for (let x = 0; x < w; x++) line(x, w, h);
  for (let y = 0; y < h; y++) line(y * w, 1, w);
  return Float32Array.from(f, sqrt);
};
// Which sides of a cell a contour crosses, for each pattern of high corners: 0 top, 1 right, 2 foot, 3 left
const CROSS = [
  [],
  [3, 0],
  [0, 1],
  [3, 1],
  [1, 2],
  [3, 0, 1, 2],
  [0, 2],
  [3, 2],
  [2, 3],
  [2, 0],
  [0, 1, 2, 3],
  [2, 1],
  [1, 3],
  [1, 0],
  [0, 3],
  [],
];
export const contours = (f, w, h, level) => {
  // closed lines along which the field equals `level` (marching squares)
  const next = new Int32Array(w * h * 2).fill(-1),
    side = (x, y, s) =>
      s === 0
        ? 2 * (y * w + x)
        : s === 1
          ? 2 * (y * w + x + 1) + 1
          : s === 2
            ? 2 * ((y + 1) * w + x)
            : 2 * (y * w + x) + 1;
  for (let y = 0; y < h - 1; y++)
    for (let x = 0; x < w - 1; x++) {
      const i = y * w + x,
        c = CROSS[(f[i] > level) + 2 * (f[i + 1] > level) + 4 * (f[i + w + 1] > level) + 8 * (f[i + w] > level)];
      for (let k = 0; k < c.length; k += 2) next[side(x, y, c[k])] = side(x, y, c[k + 1]);
    }
  const out = [],
    point = e => {
      const i = e >> 1,
        x = i % w,
        y = (i / w) | 0,
        j = e & 1 ? i + w : i + 1,
        u = (level - f[i]) / (f[j] - f[i]);
      return e & 1 ? [x, y + u] : [x + u, y];
    };
  for (let e = 0; e < next.length; e++)
    if (next[e] >= 0) {
      const P = [];
      let k = e;
      while (k >= 0 && next[k] >= 0) {
        P.push(point(k));
        const n = next[k];
        next[k] = -1;
        k = n;
      }
      if (P.length > 2) out.push(P);
    }
  return out;
};
export const path = (P, gap, closed = true) => {
  // the same line as evenly spaced points, with its length and a way to look a place up
  const Q = closed ? [...P, P[0]] : P,
    X = [],
    Y = [];
  let left = 0,
    L = 0;
  for (let i = 1; i < Q.length; i++) {
    const [x0, y0] = Q[i - 1],
      [x1, y1] = Q[i],
      l = hypot(x1 - x0, y1 - y0);
    let s = left;
    for (; s < l; s += gap) {
      X.push(mix(x0, x1, s / l));
      Y.push(mix(y0, y1, s / l));
    }
    left = s - l;
    L += l;
  }
  const n = X.length,
    at = (A, s) => {
      const u = (((s / gap) % n) + n) % n,
        i = u | 0,
        j = closed ? (i + 1) % n : min(n - 1, i + 1);
      return mix(A[i], A[j], u - i);
    };
  return { X, Y, n, length: n * gap, x: s => at(X, s), y: s => at(Y, s) };
};
export const smooth = (P, k) =>
  P.map((_, i) => {
    let x = 0,
      y = 0;
    for (let j = -k; j <= k; j++) {
      const p = P[(i + j + P.length * k) % P.length];
      x += p[0];
      y += p[1];
    }
    return [x / (2 * k + 1), y / (2 * k + 1)];
  });
export const curve = (g, P) => {
  // a closed line through points, rounded
  const n = P.length,
    mid = i => [(P[i % n][0] + P[(i + 1) % n][0]) / 2, (P[i % n][1] + P[(i + 1) % n][1]) / 2];
  g.moveTo(...mid(0));
  for (let i = 1; i <= n; i++) g.quadraticCurveTo(...P[i % n], ...mid(i));
  g.closePath();
};
export const shade = (a, b, u) => {
  const h = (c, i) => parseInt(c.slice(i, i + 2), 16);
  return `rgb(${[1, 3, 5].map(i => round(mix(h(a, i), h(b, i), clamp(u)))).join(',')})`;
};
