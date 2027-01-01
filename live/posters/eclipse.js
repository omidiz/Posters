// Eclipse: the corona is thousands of fine lines, the way astronomers drew it before they could photograph it
import {
  W,
  H,
  TAU,
  PI,
  sin,
  cos,
  exp,
  sqrt,
  min,
  abs,
  hypot,
  floor,
  clamp,
  mix,
  ease,
  random,
  noiseFrom,
  sheet,
  oval,
  fit,
  put,
  small,
  shade,
} from '../kit.js';

const R = 300,
  X = W / 2,
  Y = 625,
  GOLD = '#ffb72b',
  MOON = R * 1.014,
  DX = -0.84,
  DY = 0.54,
  turn = a => a - TAU * floor((a + PI) / TAU);

function corona(g, rnd, n, first) {
  let streamers = [
    [-0.42, 0.34, 1.05],
    [0.16, 0.2, 0.62],
    [2.72, 0.36, 1.2],
    [3.3, 0.2, 0.6],
    [1.18, 0.2, 0.42],
    [4.25, 0.24, 0.5],
    [5.05, 0.16, 0.34],
  ]; // where, how wide, how long
  if (!first) {
    const a = rnd() * TAU;
    streamers = Array.from({ length: (6 + rnd() * 4) | 0 }, (_, i, k) => [
      a + i * 0.92 + rnd() * 0.3,
      0.16 + rnd() * 0.2,
      0.3 + rnd() ** 2 * 1.1,
    ]);
  }
  const reach = a =>
    0.2 +
    0.09 * n(a * 2.2 + 9, 1) +
    0.07 * n(a * 9, 5) +
    streamers.reduce((s, [c, w, h]) => s + h * exp(-((turn(a - c) / w) ** 2)), 0);
  const halo = g.createRadialGradient(X, Y, R * 0.98, X, Y, R * 1.5);
  halo.addColorStop(0, 'rgba(255,246,226,.95)');
  halo.addColorStop(0.1, 'rgba(255,238,208,.5)');
  halo.addColorStop(0.45, 'rgba(255,214,170,.13)');
  halo.addColorStop(1, 'rgba(255,200,150,0)');
  g.fillStyle = halo;
  g.fillRect(0, 0, W, H);
  g.lineCap = 'round';
  for (let i = 0; i < 4200; i++) {
    const a = (i / 4200) * TAU + rnd() * 0.01,
      L = R * reach(a) * (0.25 + 0.75 * rnd() ** 0.6);
    let pull = 0,
      best = 0.5;
    for (const [c, w] of streamers) {
      const q = turn(c - a);
      if (abs(q) < w * 1.5 && abs(q) < best) {
        best = abs(q);
        pull = q;
      }
    }
    let x = X + R * cos(a),
      y = Y + R * sin(a);
    for (let k = 1; k <= 5; k++) {
      const u = k / 5,
        b = a + pull * 0.62 * u ** 1.3 + 0.03 * sin(a * 31) * u,
        r = R + L * u;
      g.strokeStyle = `rgba(255,${(246 - 26 * u) | 0},${(230 - 62 * u) | 0},${0.5 * (1 - u) ** 1.25 + 0.05})`;
      g.lineWidth = 1.5 - 0.8 * u;
      g.beginPath();
      g.moveTo(x, y);
      x = X + r * cos(b);
      y = Y + r * sin(b);
      g.lineTo(x, y);
      g.stroke();
    }
  }
  const P = (a, r) => [X + r * cos(a), Y + r * sin(a)];
  g.fillStyle = '#ff4d7e';
  g.beginPath(); // flames at the edge
  for (const [a, w, h] of first
    ? [
        [0.6, 0.05, 30],
        [0.72, 0.025, 17],
        [2.2, 0.06, 38],
        [3.7, 0.035, 24],
        [5.48, 0.05, 34],
        [5.62, 0.02, 15],
        [1.62, 0.03, 14],
      ]
    : Array.from({ length: 7 }, () => [rnd() * TAU, 0.02 + rnd() * 0.04, 12 + rnd() * 26])) {
    g.moveTo(...P(a - w, R - 6));
    g.bezierCurveTo(...P(a - w * 0.9, R + h), ...P(a + w * 0.1, R + h * 1.5), ...P(a + w * 1.7, R + h * 0.55));
    g.bezierCurveTo(...P(a + w * 0.9, R + h * 0.8), ...P(a + w * 0.5, R + h * 0.3), ...P(a + w * 0.7, R - 6));
    g.closePath();
  }
  g.fill();
}

export default function eclipse({ rnd, d, S, still, first, bleed = 0, stage = {} }) {
  const n = noiseFrom(rnd),
    light = sheet(W * S, H * S),
    l = light.getContext('2d');
  l.scale(S, S);
  corona(l, rnd, n, first);
  const limb = Array.from({ length: 720 }, (_, i) => {
    const a = (i / 720) * TAU;
    return [
      a,
      MOON +
        (stage.rough ?? 1) *
          (1.5 * n(cos(a) * 16 + 40, sin(a) * 16 + 40) + 1.3 * n(cos(a) * 44 + 90, sin(a) * 44 + 90)),
    ];
  });
  const stars = Array.from({ length: 90 }, () => [
    rnd() * W,
    120 + rnd() * 1000,
    0.8 + rnd() ** 3 * 2.4,
    rnd() * TAU,
  ]).filter(([x, y]) => hypot(x - X, y - Y) > R * 1.35);
  const size = fit(l, 'Eclipse', 'Limelight', 1023);
  if (bleed)
    for (let i = 0, r = random(4); i < 24; i++)
      stars.push([r() * W, 110 - r() * bleed, 0.8 + r() ** 3 * 2.4, r() * TAU]);
  let mx = null,
    my = 0,
    last = 0,
    held = -9;

  const draw = (g, t, p) => {
    const v = (((t + 6.5) % 26) / 26) * 2 - 1,
      s = still ? 8.5 : (stage.passes?.(t) ?? 2.5 * R * v * abs(v) ** 1.5), // how far the moon is from the middle
      auto = [X + DX * s, Y + DY * s],
      dt = clamp(t - last, 0, 0.1);
    last = t;
    if (mx === null) [mx, my] = auto;
    if (p.on) held = t;
    const [tx, ty] = p.on ? [p.x, p.y] : auto,
      k = p.on ? min(1, dt * 10) : min(1, dt * (t - held < 3 ? 2.5 : 60));
    mx = still ? auto[0] : mx + (tx - mx) * k;
    my = still ? auto[1] : my + (ty - my) * k;
    const gap = hypot(mx - X, my - Y),
      total = 1 - ease((gap - 7) / 15),
      dusk = 1 - clamp((gap - 5) / (R * 0.9));
    g.fillStyle = shade('#1a1211', '#06050a', dusk);
    g.fillRect(0, -bleed, W, H + 2 * bleed);

    if (total > 0) {
      // night, with sunset all the way round the horizon
      g.globalAlpha = total;
      const glow = g.createLinearGradient(0, 1010, 0, H);
      glow.addColorStop(0, 'rgba(60,18,36,0)');
      glow.addColorStop(0.45, '#4a1630');
      glow.addColorStop(0.8, '#a5382b');
      glow.addColorStop(1, '#e8743a');
      g.fillStyle = glow;
      g.fillRect(0, 1010, W, H);
      g.fillStyle = '#fff3dc';
      g.beginPath();
      for (const [x, y, r, a] of stars) oval(g, x, y, r * (0.8 + 0.2 * sin(t * 2 + a)));
      g.fill();
      g.drawImage(light, 0, 0, W, H);
      g.globalAlpha = 1;
    }
    g.fillStyle = GOLD;
    g.beginPath();
    oval(g, X, Y, R);
    g.fill();
    g.fillStyle = total > 0 ? shade('#1a1211', '#06050a', dusk) : p.on ? '#251b19' : shade('#1a1211', '#06050a', dusk);
    g.beginPath();
    limb.forEach(([a, r], i) => g[i ? 'lineTo' : 'moveTo'](mx + r * cos(a), my + r * sin(a)));
    g.fill();

    const ring = exp(-(((gap - 8.5) / 4.5) ** 2)) * (gap > 3 ? 1 : 0); // the last bead of sun
    if (ring > 0.01) {
      const a = Math.atan2(Y - my, X - mx),
        x = X + R * cos(a),
        y = Y + R * sin(a),
        r = 210 * ring;
      g.globalCompositeOperation = 'lighter';
      const f = g.createRadialGradient(x, y, 0, x, y, r);
      f.addColorStop(0, 'rgba(255,255,255,1)');
      f.addColorStop(0.08, 'rgba(255,250,232,.95)');
      f.addColorStop(0.25, 'rgba(255,214,140,.34)');
      f.addColorStop(1, 'rgba(255,170,80,0)');
      g.fillStyle = f;
      g.beginPath();
      oval(g, x, y, r);
      g.fill();
      g.fillStyle = 'rgba(255,248,228,.9)';
      g.beginPath();
      oval(g, x, y, 21 * ring);
      for (let i = 0; i < 12; i++) {
        const b = a + (i * TAU) / 12 + 0.13,
          q = r * (i % 3 ? 0.62 : 1.35),
          w = 0.03;
        g.moveTo(x + 15 * cos(b - w * 9), y + 15 * sin(b - w * 9));
        g.lineTo(x + q * cos(b), y + q * sin(b));
        g.lineTo(x + 15 * cos(b + w * 9), y + 15 * sin(b + w * 9));
      }
      g.fill();
      g.globalCompositeOperation = 'source-over';
    }
    g.fillStyle = shade(GOLD, '#fff3dc', total);
    g.globalAlpha = d.title ?? 1;
    put(g, 'Eclipse', 'Limelight', size, 50, 1372);
    small(g, d, shade(GOLD, '#fff3dc', total));
    draw.now = { total, gap, ring };
  };
  draw.tell = () => draw.now; // for the sound of a film
  return draw;
}
