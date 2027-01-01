// Ants: every letter is a set of lanes, one inside the other, and the ants never stop walking round them
import {
  W,
  H,
  TAU,
  PI,
  sin,
  cos,
  sqrt,
  hypot,
  atan2,
  min,
  max,
  floor,
  round,
  clamp,
  mix,
  random,
  sheet,
  oval,
  fit,
  put,
  rise,
  small,
  inked,
  distance,
  contours,
  path,
  smooth,
  curve,
} from '../kit.js';

const INK = '#1c0e12',
  CLOTH = '#fffaf0',
  SQUARE = W / 11,
  TOP = 107,
  FOOT = TOP + 13 * SQUARE;

function ant(g, k) {
  // one ant, 26 long, facing right; k is the step it is on, 0 to 3
  const swing = [-1, 0, 1, 0][k];
  g.fillStyle = g.strokeStyle = INK;
  g.lineWidth = 1.2;
  g.lineCap = g.lineJoin = 'round';
  g.beginPath();
  for (const s of [-1, 1]) {
    for (let i = 0; i < 3; i++) {
      const x = -1.6 + i * 2.2,
        a = (i - 1) * 5 + (i % 2 ? s : -s) * swing * 1.7;
      g.moveTo(x, s * 1.3);
      g.lineTo(x + a * 0.4, s * 5.4);
      g.lineTo(x + a, s * 8.8);
    }
    g.moveTo(8, s * 1.3);
    g.lineTo(10.6, s * 3.6);
    g.lineTo(13.6, s * (2.6 + swing * 0.5));
  }
  g.stroke();
  g.beginPath();
  oval(g, -6.8, 0, 5.6, 3.8);
  oval(g, 0.4, 0, 3.5, 2.1);
  oval(g, 6.2, 0, 3.1, 2.8);
  g.fill();
}

const PUDDLE = Array.from({ length: 84 }, (_, i) => {
  const a = (i / 84) * TAU,
    r = 196 * (1 + 0.15 * sin(a * 3 + 0.7) + 0.1 * sin(a * 5 + 2.2) + 0.07 * sin(a * 8 + 1) + 0.03 * sin(a * 13));
  return [455 + r * 1.28 * cos(a), 1120 + r * 0.98 * sin(a)];
});
const inset = (P, k, x = 0, y = 0) => {
  const cx = P.reduce((a, p) => a + p[0], 0) / P.length,
    cy = P.reduce((a, p) => a + p[1], 0) / P.length;
  return P.map(([a, b]) => [cx + (a - cx) * k + x, cy + (b - cy) * k + y]);
};

function accident(g, rnd, f, part) {
  // an ice cream, dropped: f is the flavour, part is 'puddle' or 'cone' if only one of them is wanted
  const blob = (P, c) => {
      g.fillStyle = c;
      g.beginPath();
      curve(g, P);
      g.fill();
    },
    SHADOW = 'rgba(70,8,22,.26)';
  const ax = 0.79,
    ay = -0.613,
    at = (l, s) => [520 + ax * l - ay * s, 1078 + ay * l + ax * s],
    tilt = atan2(ay, ax),
    rim = (l, half, deep) => g.ellipse(...at(l, 0), deep, half, tilt, PI / 2, PI * 1.5);
  const cone = l => {
    g.beginPath();
    rim(l, 110, 24);
    g.lineTo(...at(506, -7));
    g.quadraticCurveTo(...at(518, 0), ...at(506, 7));
    g.closePath();
  };
  if (part !== 'cone') {
    blob(inset(PUDDLE, 1, 12, 17), SHADOW);
    blob(PUDDLE, f.edge);
    blob(inset(PUDDLE, 0.9, -6, -9), f.top);
  }
  if (part === 'puddle') return;
  const ball = Array.from({ length: 46 }, (_, i) => {
    const a = (i / 46) * TAU,
      r = 156 + 6 * sin(a * 9 + 1) + 5 * sin(a * 14);
    return [458 + r * cos(a), 1100 + r * sin(a)];
  });
  g.save();
  g.translate(15, 24);
  g.fillStyle = SHADOW;
  cone(96);
  g.fill();
  g.restore();
  blob(inset(ball, 1.02, 11, 15), f.deep);
  blob(ball, f.low);
  g.save();
  g.beginPath();
  curve(g, ball);
  g.clip();
  blob(inset(ball, 0.95, -22, -26), f.mid);
  blob(inset(ball, 0.6, -46, -48), f.high);
  g.restore();

  cone(96);
  g.fillStyle = '#eda955';
  g.fill();
  g.save();
  cone(96);
  g.clip();
  g.fillStyle = '#d48a38';
  g.beginPath();
  g.moveTo(...at(40, 34));
  g.lineTo(...at(520, 1));
  g.lineTo(...at(520, 60));
  g.lineTo(...at(40, 140));
  g.fill();
  g.strokeStyle = '#a95f1f';
  g.lineWidth = 5;
  g.beginPath();
  for (let i = -6; i < 18; i++)
    for (const s of [-1, 1]) {
      g.moveTo(...at(i * 38, -130 * s));
      g.lineTo(...at(i * 38 + 150, 130 * s));
    }
  g.stroke();
  g.restore();
  g.fillStyle = '#f8ca80';
  g.beginPath();
  rim(66, 120, 26);
  g.ellipse(...at(100, 0), 24, 114, tilt, PI * 1.5, PI / 2, true);
  g.closePath();
  g.fill();
  for (const [c, o] of [
    [f.deep, 7],
    [f.mid, 0],
  ]) {
    g.fillStyle = c;
    g.beginPath();
    for (let i = 0; i < 8; i++) {
      const s = -104 + i * 29,
        [x, y] = at(50 - 20 * sqrt(1 - (s / 122) ** 2) + 5 * sin(i * 5), s);
      oval(g, x + o, y + o * 0.6, 29 + 4 * sin(i * 3 + 1));
    }
    g.fill();
  }
  g.strokeStyle = '#ffffff';
  g.lineWidth = 13;
  g.lineCap = 'round';
  g.beginPath();
  g.arc(458, 1100, 120, 3.45, 4.2);
  g.stroke();
  g.beginPath();
  g.arc(458, 1100, 120, 4.46, 4.56);
  g.stroke();

  const inside = new Path2D(),
    chips = [];
  curve(inside, inset(PUDDLE, 0.84));
  g.save();
  g.setTransform(1, 0, 0, 1, 0, 0);
  for (let k = 0; chips.length < 30 && k < 1500; k++) {
    const x = 200 + rnd() * 560,
      y = 900 + rnd() * 420;
    if (
      g.isPointInPath(inside, x, y) &&
      hypot(x - 380, y - 1010) > 60 &&
      (x - 520) * ax + (y - 1078) * ay < 6 &&
      chips.every(c => hypot(c[0] - x, c[1] - y) > 46)
    )
      chips.push([x, y]);
  }
  g.restore();
  g.fillStyle = f.bits;
  for (const [x, y] of chips) {
    g.save();
    g.translate(x, y);
    g.rotate(rnd() * 3);
    g.beginPath();
    g.moveTo(-10, -5);
    g.lineTo(6, -8);
    g.lineTo(11, 3);
    g.lineTo(-3, 8);
    g.closePath();
    g.fill();
    g.restore();
  }
}

function lawn(g, bleed) {
  // what the blanket lies on; only a film is tall enough to see it
  const r = random(3);
  g.fillStyle = '#3f9a4a';
  g.fillRect(0, -bleed, W, H + 2 * bleed);
  for (const c of ['#2f8340', '#5bb35a', '#2a7438']) {
    g.strokeStyle = c;
    g.lineWidth = 5;
    g.lineCap = 'round';
    g.beginPath();
    for (let i = 0; i < 620; i++) {
      const x = r() * W,
        y = i % 2 ? -r() * bleed : H + r() * bleed;
      g.moveTo(x, y);
      g.lineTo(x + (r() - 0.5) * 26, y - 20 - r() * 26);
    }
    g.stroke();
  }
  g.fillStyle = CLOTH;
  g.fillRect(0, -96, W, 97);
  g.strokeStyle = CLOTH;
  g.lineWidth = 6;
  g.beginPath(); // the fringe
  for (let x = 7; x < W; x += 17) {
    g.moveTo(x, -92);
    g.lineTo(x + (r() - 0.5) * 9, -124);
    g.moveTo(x, H + 70);
    g.lineTo(x + (r() - 0.5) * 9, H + 106);
  }
  g.stroke();
}

const CLOTHS = [
  ['#e9363d', '#f59a94'],
  ['#2b62d6', '#95b0ea'],
  ['#16925a', '#8bc8ac'],
  ['#f0741a', '#f8ba8c'],
];
const FLAVOURS = [
  {
    edge: '#86d9b5',
    top: '#b6f2d8',
    deep: '#63b893',
    low: '#7fd3ae',
    mid: '#a4eaca',
    high: '#cbf9e5',
    bits: '#4a2419',
  }, // mint choc chip
  {
    edge: '#f3c94a',
    top: '#ffe689',
    deep: '#d79f22',
    low: '#f2c23a',
    mid: '#ffdc63',
    high: '#fff0a6',
    bits: '#e0701c',
  }, // mango
  {
    edge: '#9c8be2',
    top: '#c6baf7',
    deep: '#6f5dbd',
    low: '#8f7ddb',
    mid: '#b4a5f0',
    high: '#dad2ff',
    bits: '#3b2a7a',
  }, // blueberry
  {
    edge: '#f0dcae',
    top: '#fdf3d8',
    deep: '#c9a968',
    low: '#ecd49c',
    mid: '#fbebc4',
    high: '#fffaf0',
    bits: '#5a2f18',
  },
]; // stracciatella

export default function ants({ rnd, d, S, still, first, bleed = 0, stage = {} }) {
  const [RED, PINK] = CLOTHS[first ? 0 : (rnd() * 4) | 0],
    flavour = FLAVOURS[first ? 0 : (rnd() * 4) | 0];
  const tall = H + 2 * bleed,
    cloth = sheet(W * S, tall * S),
    c = cloth.getContext('2d');
  c.scale(S, S);
  c.translate(0, bleed);
  if (bleed) lawn(c, bleed);
  c.fillStyle = CLOTH;
  c.fillRect(0, 0, W, H);
  for (let j = 0; j < 13; j++)
    for (let i = 0; i < 11; i++)
      if (i & 1 || j & 1) {
        c.fillStyle = i & j & 1 ? RED : PINK;
        c.fillRect(i * SQUARE, TOP + j * SQUARE, SQUARE + 0.4, SQUARE + 0.4);
      }
  c.fillStyle = CLOTH;
  c.fillRect(0, FOOT, W, H - FOOT + (bleed && 74));
  c.strokeStyle = RED;
  c.lineWidth = 4;
  c.setLineDash([15, 10]);
  c.beginPath();
  c.moveTo(0, TOP - 9);
  c.lineTo(W, TOP - 9);
  c.moveTo(0, FOOT + 9);
  c.lineTo(W, FOOT + 9);
  c.stroke();
  c.setLineDash([]);
  const { falls } = stage, // in a film: when the ice cream lands, and how each ant gets to its place
    parts = {};
  if (falls)
    for (const part of ['puddle', 'cone']) {
      const q = (parts[part] = sheet(W * S, H * S)).getContext('2d');
      q.scale(S, S);
      accident(q, rnd, flavour, part);
    }
  else accident(c, rnd, flavour);

  /* lanes: contours of the letters, each a little further in than the last */
  const size = fit(c, 'Ants', 'Ranchers', 1012),
    base = 158 + rise(c, 'Ants', 'Ranchers', size),
    m = inked(W, base + 30, 2.5, g => put(g, 'Ants', 'Ranchers', size, 55, base)),
    D = distance(m.a, m.w, m.h),
    lanes = [];
  for (let k = 0; k < 9; k++)
    for (const P of contours(D, m.w, m.h, (6 + k * 13.5) / m.q)) {
      const l = path(
        smooth(
          P.map(([x, y]) => [x * m.q, y * m.q]),
          3,
        ),
        3,
      );
      if (l.length > 46)
        lanes.push({ l, n: max(2, round(l.length / 23)), v: (k % 2 ? 1 : -1) * (24 + rnd() * 10), kind: 0 });
    }
  const bez = (a, b, e, f) =>
    path(
      Array.from({ length: 41 }, (_, i) => {
        const u = i / 40,
          v = 1 - u;
        return [0, 1].map(k => v * v * v * a[k] + 3 * v * v * u * b[k] + 3 * v * u * u * e[k] + u * u * u * f[k]);
      }),
      3,
      false,
    );
  for (const B of [
    [
      [-30, 1290],
      [70, 1210],
      [120, 1350],
      [255, 1215],
    ],
    [
      [1150, 1300],
      [1010, 1390],
      [860, 1210],
      [690, 1200],
    ],
    [
      [1150, 905],
      [1040, 860],
      [1010, 770],
      [905, 785],
    ],
    [
      [205, base - 14],
      [150, base + 90],
      [300, base + 150],
      [330, 985],
    ],
  ])
    for (const s of [-1, 1]) {
      const l = bez(...B);
      lanes.push({ l, n: floor(l.length / 30), v: s * (38 + rnd() * 6), kind: 1, side: s * 9 });
    }
  const rim = path(PUDDLE, 3);
  lanes.push({ l: rim, n: floor(rim.length / 19), v: 0, kind: 2 });

  const A = [];
  for (const L of lanes)
    for (let i = 0; i < L.n; i++)
      A.push({
        L,
        s: ((i + rnd() * 0.25) * L.l.length) / L.n,
        x: 0,
        y: 0,
        a: 0,
        off: false,
        k: rnd(),
        ring: rnd() * TAU,
      });
  const k0 = min(3, max(1, S * 1.6)),
    sprite = sheet(44 * 4 * k0, 30 * k0),
    s = sprite.getContext('2d');
  for (let i = 0; i < 4; i++) {
    s.setTransform(k0, 0, 0, k0, (i * 44 + 22) * k0, 15 * k0);
    ant(s, i);
  }
  const where = (a, t) => {
    const { l, v, kind, side } = a.L,
      q = a.s + v * t,
      x = l.x(q),
      y = l.y(q);
    if (kind === 2) {
      const r = atan2(1120 - y, (455 - x) * 0.8),
        u = 7 * sin(t * 2.2 + a.ring * 9) - 4 - 16 * (a.k > 0.6);
      return [x + cos(r) * u, y + sin(r) * u, r + 0.25 * sin(t * 1.4 + a.ring * 5)];
    }
    const h = v > 0 ? 7 : -7,
      tx = l.x(q + h) - x,
      ty = l.y(q + h) - y,
      n = hypot(tx, ty) || 1;
    return hypot(tx, ty) > 60
      ? [-99, -99, 0]
      : side
        ? [x - (ty / n) * 9, y + (tx / n) * 9, atan2(ty, tx)]
        : [x, y, atan2(ty, tx)];
  };
  if (stage.comes) for (const a of A) a.way = stage.comes(a.L.kind, where(a, 5), rnd);
  const coming = (a, t) => {
    // from the edge of the blanket to its place, not quite in a straight line
    const [x0, y0, from, long] = a.way,
      at = t => {
        const [x, y] = where(a, t),
          u = (t - from) / long,
          off = 26 * sin(u * 9 + a.ring) * sin(PI * u),
          n = hypot(x - x0, y - y0) || 1;
        return [mix(x0, x, u) - (off * (y - y0)) / n, mix(y0, y, u) + (off * (x - x0)) / n];
      },
      [x, y] = at(t),
      [u, v] = at(t + 0.02);
    return [x, y, atan2(v - y, u - x)];
  };
  let last = null,
    sugar = [];

  const draw = (g, t, p) => {
    const M = g.getTransform();
    const dt = last === null ? 0 : clamp(t - last, 0, 0.1);
    last = t;
    g.drawImage(cloth, 0, -bleed, W, tall);
    if (falls && t > falls - 0.42) {
      const u = (t - falls) / 0.42,
        q = clamp((t - falls) / 0.7),
        [k, l] = [u < 0 ? 1 + 2.4 * u * u : 1 + 0.1 * Math.exp(-u * 3) * sin(u * 9), 1 - 0.8 * (1 - q) ** 3];
      for (const [part, z] of u < 0
        ? [['cone', k]]
        : [
            ['puddle', l],
            ['cone', k],
          ]) {
        g.save();
        g.translate(470, 1105);
        g.scale(z, z);
        if (u < 0) g.rotate(-1.1 * u * u);
        g.drawImage(parts[part], -470, -1105, W, H);
        g.restore();
      }
    }
    if (p.tap) sugar = [...sugar, { x: p.x, y: p.y, t }].slice(-4);
    sugar = sugar.filter(c => t - c.t < 15);
    for (const c of sugar) {
      const k = 1 - ((t - c.t) / 15) ** 3,
        h = 21 * k;
      g.save();
      g.translate(c.x, c.y);
      g.rotate(0.4);
      g.fillStyle = 'rgba(96,8,22,.3)';
      g.fillRect(-h + 5, -h + 8, h * 2, h * 2);
      g.fillStyle = '#d5e3ea';
      g.fillRect(-h, -h, h * 2, h * 2);
      g.fillStyle = '#ffffff';
      g.fillRect(-h, -h, h * 1.72, h * 1.72);
      g.restore();
    }
    const lure = sugar.map(c => [c.x, c.y, 260, 31]);
    if (p.on) lure.push([p.x, p.y, 120, 16]);
    for (const a of A) {
      if (a.way && t < a.way[2]) continue;
      const late = a.way && t < a.way[2] + a.way[3];
      let [x, y, h] = late ? coming(a, t) : where(a, t),
        busy = false;
      for (const [lx, ly, reach, r] of lure)
        if (hypot(x - lx, y - ly) < reach * (0.55 + 0.45 * a.k)) {
          const q = a.ring + t * (a.k > 0.5 ? 0.5 : -0.5),
            w = r + a.k * a.k * reach * 0.34;
          x = lx + w * cos(q);
          y = ly + w * sin(q);
          busy = true;
          break;
        }
      if (busy || a.off) {
        // off its lane: walk there, do not jump
        const dx = x - a.x,
          dy = y - a.y,
          far = hypot(dx, dy),
          go = min(far, (busy ? 210 : 130) * dt);
        a.off = busy || far > go + 0.5;
        if (far > 0.5) {
          a.x += (dx / far) * go;
          a.y += (dy / far) * go;
          const turn = atan2(dy, dx) - a.a;
          a.a += atan2(sin(turn), cos(turn)) * min(1, dt * 11);
        }
      } else {
        a.x = x;
        a.y = y;
        a.a = h;
      }
      const step = floor((t * 9 + a.k * 4) % 4);
      if (still) {
        g.save();
        g.translate(a.x, a.y);
        g.rotate(a.a);
        ant(g, step);
        g.restore();
      } else {
        const ca = cos(a.a) * M.a,
          sa = sin(a.a) * M.a;
        g.setTransform(ca, sa, -sa, ca, a.x * M.a + M.e, a.y * M.a + M.f);
        g.drawImage(sprite, step * 44 * k0, 0, 44 * k0, 30 * k0, -22, -15, 44, 30);
      }
      if (a.L.kind === 1 && a.L.v < 0) {
        g.setTransform(M);
        g.fillStyle = a.k > 0.5 ? flavour.top : '#eda955';
        g.beginPath();
        oval(g, a.x + 13 * cos(a.a), a.y + 13 * sin(a.a), 5.2);
        g.fill();
      }
    }
    g.setTransform(M);
    small(g, d, INK, { top: 70, bottom: 1502 });
  };
  return draw;
}
