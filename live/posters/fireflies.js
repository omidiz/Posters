// Fireflies: a thousand small clocks that nudge each other until they agree (Kuramoto's model, with neighbours counting most)
import {
  W,
  H,
  TAU,
  PI,
  sin,
  cos,
  exp,
  min,
  max,
  hypot,
  floor,
  atan2,
  clamp,
  mix,
  ease,
  noiseFrom,
  sheet,
  oval,
  fit,
  put,
  rise,
  small,
  inked,
  spread,
  shade,
} from '../kit.js';

const LAND = 1150,
  BIN = 90,
  GW = 13,
  GH = 19,
  wrap = a => a - TAU * floor((a + PI) / TAU);
const NIGHTS = [
  {
    sky: ['#0a2b2b', '#1a573f'],
    dark: ['#103f35', '#041312'],
    lit: ['#2a6a45', '#3b8f48', '#0c2b22'],
    glow: [
      [250, 255, 214],
      [228, 255, 120],
      [178, 240, 60],
      [110, 200, 50],
    ],
    off: '#4d7a3c',
    front: '#04120f',
    ink: '#dcf98a',
  },
  {
    sky: ['#0a1538', '#24508f'],
    dark: ['#173463', '#050a1c'],
    lit: ['#2f62a0', '#4b86bf', '#0e1d42'],
    glow: [
      [255, 252, 224],
      [255, 228, 120],
      [255, 190, 60],
      [230, 130, 50],
    ],
    off: '#6b6a4a',
    front: '#040817',
    ink: '#ffe59a',
  },
  {
    sky: ['#260d3c', '#8a3a63'],
    dark: ['#4c1c4e', '#12061c'],
    lit: ['#8c4468', '#b3607c', '#2a0f33'],
    glow: [
      [240, 255, 250],
      [150, 255, 222],
      [70, 230, 190],
      [60, 160, 170],
    ],
    off: '#5f6a7c',
    front: '#10041a',
    ink: '#b9ffe6',
  },
];
const CYCLE = 30,
  APART = 2.5,
  TOGETHER = 7.5; // seconds: every half minute they lose the beat for a moment, then find it again
const steps = (a, b, n) => Array.from({ length: n }, (_, i) => shade(a, b, i / (n - 1)));
const blink = a => (a < 0 ? exp(-((a / 0.22) ** 2)) : exp(-a / 1.1)); // quick to light, slower to fade

function meadow(g, rnd, n, c) {
  // drawn twice, once dark and once as the flash lights it
  const wood = (y, h, col, k) => {
    g.fillStyle = col;
    g.beginPath();
    g.moveTo(0, H);
    for (let x = 0; x <= W + 8; x += 8)
      g.lineTo(
        x,
        y -
          h * (0.55 + 0.45 * n(x * 0.004 * k, k)) -
          h * 0.5 * max(0, n(x * 0.017 * k + 20, k * 3)) -
          7 * n(x * 0.09, k * 7),
      );
    g.lineTo(W, H);
    g.fill();
  };
  wood(LAND - 20, 130, c[0], 1);
  wood(LAND + 50, 90, c[1], 1.7);
  g.fillStyle = c[2];
  g.fillRect(0, LAND + 60, W, H);
  const blade = (x, y, h, lean, w) => {
    g.beginPath();
    g.moveTo(x - w, y);
    g.quadraticCurveTo(x - w * 0.6 + lean * 0.2, y - h * 0.6, x + lean, y - h);
    g.quadraticCurveTo(x + w * 0.6 + lean * 0.25, y - h * 0.55, x + w, y);
    g.fill();
  };
  for (let k = 0; k < 3; k++) {
    g.fillStyle = c[2 + k];
    for (let i = 0; i < 260 - k * 50; i++) {
      const x = rnd() * W,
        edge = abs2((x - W / 2) / (W / 2)) * 120;
      blade(
        x,
        LAND + 130 + k * 130 + rnd() * 60,
        70 + k * 40 + rnd() * 110 + edge * (k ? 1 : 0.3),
        (rnd() - 0.5) * 90,
        3 + k * 1.6,
      );
    }
    g.fillRect(0, LAND + 130 + k * 130, W, H);
  }
}
function parsley(g, rnd, colour) {
  // cow parsley, in front of everything
  g.lineCap = 'round';
  g.strokeStyle = g.fillStyle = colour;
  for (const [x, y, h, l] of [
    [88, H, 440, 24],
    [196, H, 318, -18],
    [1030, H, 470, -30],
    [916, H, 330, 14],
    [1092, H, 292, -8],
    [318, H, 226, 12],
  ]) {
    const tx = x + l,
      ty = y - h;
    g.lineWidth = 5;
    g.beginPath();
    g.moveTo(x, y);
    g.quadraticCurveTo(x + l * 0.2, y - h * 0.6, tx, ty);
    g.stroke();
    g.lineWidth = 2.2;
    g.beginPath();
    const tips = [];
    for (let i = 0; i < 11; i++) {
      const a = -PI / 2 + (i - 5) * 0.24,
        r = h * 0.17 * (1 - 0.035 * (i - 5) ** 2 * 0.5);
      const X = tx + r * 1.25 * cos(a),
        Y = ty + r * sin(a);
      g.moveTo(tx, ty);
      g.quadraticCurveTo(tx + (X - tx) * 0.3, ty + (Y - ty) * 0.75, X, Y);
      tips.push([X, Y]);
    }
    g.stroke();
    g.beginPath();
    for (const [X, Y] of tips)
      for (let i = 0; i < 9; i++) oval(g, X + (rnd() - 0.5) * h * 0.055, Y - rnd() * h * 0.03, 2 + rnd() * 2.4);
    g.fill();
  }
}
const abs2 = x => x * x;

export default function fireflies({ rnd, d, S, still, first, bleed = 0, stage = {} }) {
  const tall = H + 2 * bleed,
    c0 = c => (c < APART ? [0, 1] : [1.6 * ease((c - APART) / (TOGETHER - APART)), 0]),
    { pull = c0, wakes = () => 1, phase = 0, period } = stage; // how hard they pull at each other, and who is up yet
  const N = NIGHTS[first ? 0 : (rnd() * 3) | 0];
  const night = sheet(W * S, tall * S),
    lit = sheet(W * S, tall * S),
    n = noiseFrom(rnd),
    seed = (rnd() * 1e9) | 0,
    again = () => {
      let a = seed;
      return () => ((a = (Math.imul(a ^ (a >>> 15), 2246822519) + 1) | 0), ((a ^ (a >>> 13)) >>> 0) / 4294967296);
    };
  let g = night.getContext('2d');
  g.scale(S, S);
  g.translate(0, bleed);
  steps(...N.sky, 6).forEach((c, i) => {
    g.fillStyle = c;
    if (!i) {
      g.fillRect(0, -bleed, W, tall);
      return;
    }
    g.beginPath();
    g.moveTo(0, H);
    for (let x = 0; x <= W + 20; x += 20) g.lineTo(x, 180 + i * 165 + 26 * n(x * 0.0035 + i * 3, i));
    g.lineTo(W, H);
    g.fill();
  });
  g.fillStyle = shade(N.sky[1], '#ffffff', 0.6);
  g.beginPath();
  for (let i = 0; i < 70; i++) oval(g, rnd() * W, 110 + rnd() * 760, 0.8 + rnd() ** 4 * 2);
  g.fill();
  meadow(g, again(), n, steps(...N.dark, 6));
  g = lit.getContext('2d');
  g.scale(S, S);
  g.translate(0, bleed);
  meadow(g, again(), n, [...steps(N.lit[0], N.lit[1], 4), ...steps(N.lit[1], N.lit[2], 3).slice(1)]);
  const near = sheet(W * S, (H + bleed - 1000) * S),
    e = near.getContext('2d');
  e.scale(S, S);
  e.translate(0, -1000);
  parsley(e, rnd, N.front);
  if (bleed) for (const x of [88, 196, 1030, 916, 1092, 318]) e.fillRect(x - 2.5, H - 2, 5, bleed + 2);
  g.globalCompositeOperation = 'destination-out';
  const fade = g.createLinearGradient(0, 1370, 0, 1480);
  fade.addColorStop(0, 'rgba(0,0,0,0)');
  fade.addColorStop(1, 'rgba(0,0,0,1)');
  g.fillStyle = fade;
  g.fillRect(0, 1370, W, H);

  const size = fit(g, 'flies', 'Berkshire', 985),
    y1 = 152 + rise(g, 'F', 'Berkshire', size),
    word = inked(W, LAND, 2, g => {
      put(g, 'Fire', 'Berkshire', size, 76, y1);
      put(g, 'flies', 'Berkshire', size, 70, y1 + size * 0.93);
    });
  const fly = (x, y, free) => ({
      x,
      y,
      free,
      a: rnd() * TAU,
      w: 1 + (rnd() + rnd() - 1) * 0.16,
      k: rnd(),
      was: [],
      on: false,
    }),
    F = spread(rnd, W, LAND, 13, (x, y) => word.at(x, y) > 0.55).map(([x, y]) => fly(x, y, false)),
    inWord = F.length;
  for (let i = 0; i < 130; i++) F.push(fly(rnd() * W, 1100 + rnd() * 300, true));
  for (const f of F) f.a += phase;
  const glow = sheet(128, 128),
    q = glow.getContext('2d'),
    f = q.createRadialGradient(64, 64, 0, 64, 64, 64);
  [
    [0, 0, 1],
    [0.1, 1, 0.95],
    [0.24, 2, 0.42],
    [0.55, 3, 0.1],
    [1, 3, 0],
  ].forEach(([at, k, a]) => f.addColorStop(at, `rgba(${N.glow[k]},${a})`));
  q.fillStyle = f;
  q.fillRect(0, 0, 128, 128);

  const C = new Float32Array(GW * GH),
    D = new Float32Array(GW * GH);
  let now = null,
    beat = TAU / 1.75,
    skip = 0, // how far a tap has moved us along the cycle
    taps = [],
    order = 0,
    mean = 0;
  const bin = f => min(GH - 1, max(0, (f.y / BIN) | 0)) * GW + min(GW - 1, max(0, (f.x / BIN) | 0));
  const tick = (dt, K, scatter) => {
    C.fill(0);
    D.fill(0);
    let gx = 0,
      gy = 0;
    for (const f of F) {
      const c = cos(f.a),
        s = sin(f.a),
        i = bin(f);
      C[i] += c;
      D[i] += s;
      if (!f.free) {
        gx += c;
        gy += s;
      }
    }
    order = hypot(gx, gy) / inWord;
    mean = atan2(gy, gx);
    for (const f of F) {
      const i = bin(f),
        c = C[i] + (C[i - 1] || 0) + (C[i + 1] || 0) + (C[i - GW] || 0) + (C[i + GW] || 0),
        s = D[i] + (D[i - 1] || 0) + (D[i + 1] || 0) + (D[i - GW] || 0) + (D[i + GW] || 0),
        l = hypot(c, s) || 1;
      const px = (0.62 * c) / l + (0.38 * gx) / inWord,
        py = (0.62 * s) / l + (0.38 * gy) / inWord,
        was = f.a;
      f.a += dt * (beat * (1 + (f.w - 1) * (1 + scatter * 6)) + K * (py * cos(f.a) - px * sin(f.a)));
      if (f.free && wrap(was) < 0 && wrap(f.a) >= 0) {
        f.was.unshift([f.x, f.y]);
        f.was.length = min(f.was.length, 6);
      }
    }
  };
  const roam = (f, t) => {
    f.x = (((f.k * 7919) % 1) * W + 150 * n(t * 0.05 + f.k * 90, f.w * 40) + W) % W;
    f.y =
      1235 + 270 * (((f.k * 104729) % 1) - 0.5) + 70 * n(t * 0.07 + f.k * 50, f.w * 70) + 10 * sin(t * 2 + f.k * 20);
  };
  const run = to => {
    if (now === null) now = to;
    for (let k = 0; now < to && k < 8; k++) {
      now += 1 / 60;
      if (period) beat = TAU / period(now);
      const c = (now + skip) % CYCLE;
      tick(1 / 60, ...pull(c));
    }
    if (to - now > 0.2) now = to;
  };
  if (still) {
    for (let i = 0; i < 60 * 26; i++) {
      if (i % 6 === 0) for (const f of F) if (f.free) roam(f, i / 60);
      tick(1 / 60, i < 120 ? 0 : 1.5, 0);
    }
    for (let i = 0; i < 400 && !(mean > 0.02 && mean < 0.2); i++) tick(1 / 60, 1.5, 0);
  }

  const draw = (g, t, p) => {
    if (!still) {
      for (const f of F) if (f.free) roam(f, t);
      run(t);
    }
    if (p.tap) {
      taps = [...taps.filter(x => t - x < 2.6), t];
      if (taps.length > 1) beat = TAU / clamp((t - taps[0]) / (taps.length - 1), 0.45, 2.4);
      for (const f of F) f.a += wrap(-f.a) * clamp(1.15 * exp(-((hypot(f.x - p.x, f.y - p.y) / 620) ** 2)) + 0.3);
      now = max(now, t);
      skip += max(0, TOGETHER - ((now + skip) % CYCLE));
    } else if (taps.length && t - taps.at(-1) > 9) {
      beat = mix(beat, TAU / 1.75, 0.01);
    }
    let m = 0;
    for (let i = 0; i < inWord; i++) m += blink(wrap(F[i].a)) * wakes(F[i], t);
    m /= inWord;
    g.drawImage(night, 0, -bleed, W, tall);
    g.globalAlpha = clamp(m * 1.15);
    g.drawImage(lit, 0, -bleed, W, tall);
    g.globalAlpha = 1;
    g.fillStyle = N.off;
    g.beginPath();
    for (let i = 0; i < inWord; i++) oval(g, F[i].x, F[i].y, 2.5);
    g.fill();
    g.globalCompositeOperation = 'lighter';
    const wash = g.createRadialGradient(540, 620, 60, 540, 620, 760);
    wash.addColorStop(0, `rgba(${N.glow[3]},${0.34 * m})`);
    wash.addColorStop(1, `rgba(${N.glow[3]},0)`);
    g.fillStyle = wash;
    g.fillRect(0, -bleed, W, tall);
    for (const f of F) {
      const v = blink(wrap(f.a)) * wakes(f, t);
      let x = f.x,
        y = f.y;
      if (!f.free) {
        x += 1.6 * sin(t * 1.3 + f.k * 40);
        y += 1.6 * cos(t * 1.1 + f.k * 70);
        if (p.on) {
          const dx = x - p.x,
            dy = y - p.y,
            h = hypot(dx, dy) + 0.1,
            u = 46 * exp(-((h / 60) ** 2));
          x += (dx / h) * u;
          y += (dy / h) * u;
        }
      }
      if (v > 0.03) {
        const r = (f.free ? 42 : 22) * (0.55 + 0.45 * v);
        g.globalAlpha = min(1, v * 1.1);
        g.drawImage(glow, x - r, y - r, r * 2, r * 2);
      }
      if (f.free)
        f.was.forEach(([a, b], i) => {
          if (i) {
            const r = 15 - i * 1.6;
            g.globalAlpha = 0.42 * (1 - i / 7);
            g.drawImage(glow, a - r, b - r, r * 2, r * 2);
          }
        });
    }
    g.globalAlpha = 1;
    g.globalCompositeOperation = 'source-over';
    g.drawImage(near, 0, 1000, W, H + bleed - 1000);
    small(g, d, N.ink);
    g.textAlign = 'right';
    g.fillText(`${Math.round(order * 100)}% in step`, W - 50, 1500);
    g.textAlign = 'left';
    draw.now = { order, mean, light: m };
  };
  draw.tell = t => {
    // for the sound of a film: who has just lit up
    const lit = F.filter(f => wakes(f, t) > 0.5 && wrap(f.a) >= 0 && wrap(f.a) < beat / 30);
    return { ...draw.now, lit: lit.length, where: lit.slice(0, 5).map(f => [f.x, f.y, f.k]) };
  };
  return draw;
}
