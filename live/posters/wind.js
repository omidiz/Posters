// Wind: four sheets on two washing lines. A sheet is a grid of points tied to their neighbours, pulled down by
// gravity and pushed about by gusts. The letters and the shadows are then drawn through the same grid.
import {
  W,
  H,
  sin,
  cos,
  min,
  max,
  hypot,
  floor,
  round,
  clamp,
  mix,
  noiseFrom,
  random,
  oval,
  font,
  small,
  inked,
  contours,
  path,
} from '../kit.js';

const CREAM = '#fff4dc',
  RED = '#ea3b2e',
  YELLOW = '#ffd03a',
  BLUE = '#1f3fb0',
  NAVY = '#14265a',
  CLOUD = '#7ccbf8';
const GAP = 32,
  FINE = 3,
  DT = 1 / 90,
  GRAVITY = 1500,
  AIR = 5.5,
  EYE = 2100; // EYE: how far away we stand
const WASHING = [
  {
    letter: 'W',
    row: 0,
    x: 38,
    w: 612,
    h: 520,
    cloth: CREAM,
    ink: RED,
    trim: RED,
    rear: '#d9cfc4',
    shade: '#ccc6e2',
    shine: '#303030',
  },
  {
    letter: 'I',
    row: 0,
    x: 706,
    w: 378,
    h: 520,
    cloth: YELLOW,
    ink: NAVY,
    trim: CREAM,
    rear: '#dd9a1c',
    shade: '#f6cf9c',
    shine: '#102850',
  },
  {
    letter: 'N',
    row: 1,
    x: 42,
    w: 500,
    h: 520,
    cloth: RED,
    ink: CREAM,
    trim: YELLOW,
    rear: '#a81c2c',
    shade: '#d3a3bb',
    shine: '#3a2416',
  },
  {
    letter: 'D',
    row: 1,
    x: 594,
    w: 490,
    h: 520,
    cloth: BLUE,
    ink: YELLOW,
    trim: CREAM,
    rear: '#122a7c',
    shade: '#c8abc6',
    shine: '#162c44',
  },
];
const light = [-0.46, -0.5, 0.73],
  cubic = (a, b, c, d, u) => b + 0.5 * u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a)));

function sheetOf({ x, w, h }, line, air) {
  const nx = round(w / GAP) + 1,
    ny = round(h / GAP) + 1,
    n = nx * ny,
    at = new Float32Array(n * 3),
    was = new Float32Array(n * 3),
    ties = [],
    pegs = [];
  for (let i = 0; i < n; i++) {
    at[3 * i] = x + ((i % nx) / (nx - 1)) * w * 0.975;
    at[3 * i + 1] = line(at[3 * i], 0) + (floor(i / nx) / (ny - 1)) * h;
  }
  was.set(at);
  const tie = (i, j, k) =>
    ties.push([
      3 * i,
      3 * j,
      hypot((((i % nx) - (j % nx)) * w) / (nx - 1), ((floor(i / nx) - floor(j / nx)) * h) / (ny - 1)),
      k,
    ]);
  for (let j = 0; j < ny; j++)
    for (let i = 0; i < nx; i++) {
      const a = j * nx + i;
      if (i < nx - 1) tie(a, a + 1, 0.5);
      if (j < ny - 1) tie(a, a + nx, 0.5); // threads
      if (i < nx - 1 && j < ny - 1) {
        tie(a, a + nx + 1, 0.25);
        tie(a + 1, a + nx, 0.25);
      } // keep the weave square
      if (i < nx - 2) tie(a, a + 2, 0.12);
      if (j < ny - 2) tie(a, a + 2 * nx, 0.12); // a little stiffness
    }
  const m = round(w / 165);
  for (let i = 0; i <= m; i++) pegs.push(round((i * (nx - 1)) / m));
  const hang = t => {
    for (const i of pegs) {
      const a = 3 * i;
      at[a] = x + (i / (nx - 1)) * w * 0.975;
      at[a + 1] = line(at[a], t);
      at[a + 2] = 0;
    }
  };
  const blow = [0, 0, 0];

  const step = t => {
    for (let i = 0; i < n; i++) {
      const a = 3 * i,
        l = i % nx ? a - 3 : a,
        r = i % nx < nx - 1 ? a + 3 : a,
        u = i >= nx ? a - 3 * nx : a,
        d = i < n - nx ? a + 3 * nx : a;
      const ax = at[r] - at[l],
        ay = at[r + 1] - at[l + 1],
        az = at[r + 2] - at[l + 2],
        bx = at[d] - at[u],
        by = at[d + 1] - at[u + 1],
        bz = at[d + 2] - at[u + 2];
      let mx = ay * bz - az * by,
        my = az * bx - ax * bz,
        mz = ax * by - ay * bx;
      const m = hypot(mx, my, mz) || 1;
      mx /= m;
      my /= m;
      mz /= m; // which way the cloth faces
      const vx = at[a] - was[a],
        vy = at[a + 1] - was[a + 1],
        vz = at[a + 2] - was[a + 2];
      air(blow, at[a], at[a + 1], t);
      const push =
        ((blow[0] - vx / DT) * mx + (blow[1] - vy / DT) * my + (blow[2] - vz / DT) * mz) *
        AIR *
        DT *
        DT *
        (l === a || r === a || d === a ? 0.4 : 1); // hems are heavier
      was[a] = at[a];
      was[a + 1] = at[a + 1];
      was[a + 2] = at[a + 2];
      at[a] += vx * 0.996 + mx * push;
      at[a + 1] += vy * 0.996 + my * push + GRAVITY * DT * DT;
      at[a + 2] += vz * 0.996 + mz * push;
    }
    for (let k = 0; k < 5; k++) {
      for (const [a, b, rest, pull] of ties) {
        const dx = at[b] - at[a],
          dy = at[b + 1] - at[a + 1],
          dz = at[b + 2] - at[a + 2],
          s = pull * (1 - rest / (hypot(dx, dy, dz) || 1));
        at[a] += dx * s;
        at[a + 1] += dy * s;
        at[a + 2] += dz * s;
        at[b] -= dx * s;
        at[b + 1] -= dy * s;
        at[b + 2] -= dz * s;
      }
      hang(t);
    }
  };

  /* a finer grid, rounded between the points, as we see it from where we stand; `dark` is how little light each place gets, `front` is whether it faces us */
  const NX = (nx - 1) * FINE + 1,
    NY = (ny - 1) * FINE + 1,
    half = new Float32Array(NX * ny * 3),
    P = new Float32Array(NX * NY * 3),
    X = new Float32Array(NX * NY),
    Y = new Float32Array(NX * NY),
    E = NX + 2,
    dark = new Float32Array(E * (NY + 2)).fill(-9),
    front = dark.slice(),
    spare = dark.slice();
  const see = () => {
    for (let j = 0; j < ny; j++)
      for (let i = 0; i < NX; i++) {
        const k = min(nx - 2, floor(i / FINE)),
          u = i / FINE - k,
          q = o => 3 * (j * nx + clamp(k + o, 0, nx - 1)),
          a = q(-1),
          b = q(0),
          c = q(1),
          d = q(2),
          o = 3 * (j * NX + i);
        for (let s = 0; s < 3; s++) half[o + s] = cubic(at[a + s], at[b + s], at[c + s], at[d + s], u);
      }
    for (let j = 0; j < NY; j++) {
      const k = min(ny - 2, floor(j / FINE)),
        u = j / FINE - k,
        q = o => 3 * NX * clamp(k + o, 0, ny - 1),
        a = q(-1),
        b = q(0),
        c = q(1),
        d = q(2);
      for (let i = 0; i < NX * 3; i++) P[j * NX * 3 + i] = cubic(half[a + i], half[b + i], half[c + i], half[d + i], u);
    }
    for (let j = 0; j < NY; j++)
      for (let i = 0; i < NX; i++) {
        const o = j * NX + i,
          a = 3 * o,
          l = i ? a - 3 : a,
          r = i < NX - 1 ? a + 3 : a,
          u = j ? a - 3 * NX : a,
          d = j < NY - 1 ? a + 3 * NX : a,
          f = EYE / (EYE - P[a + 2]);
        X[o] = W / 2 + (P[a] - W / 2) * f;
        Y[o] = 700 + (P[a + 1] - 700) * f;
        const ax = P[r] - P[l],
          ay = P[r + 1] - P[l + 1],
          az = P[r + 2] - P[l + 2],
          bx = P[d] - P[u],
          by = P[d + 1] - P[u + 1],
          bz = P[d + 2] - P[u + 2],
          mx = ay * bz - az * by,
          my = az * bx - ax * bz,
          mz = ax * by - ay * bx;
        const m = hypot(mx, my, mz) || 1,
          k = (j + 1) * E + i + 1;
        dark[k] = -(mx * light[0] + my * light[1] + mz * light[2]) / m;
        front[k] = mz / m;
      }
    for (let k = 0; k < 4; k++) {
      const s = k & 1 ? E : 1;
      spare.set(dark);
      for (let j = 1; j <= NY; j++)
        for (let i = 1; i <= NX; i++) {
          const o = j * E + i,
            a = spare[o - s],
            b = spare[o + s];
          dark[o] = (2 * spare[o] + (a > -8 ? a : spare[o]) + (b > -8 ? b : spare[o])) / 4;
        }
    } // soften
  };
  const place = (g, u, v, first) => {
    u = clamp(u, 0, NX - 1.001);
    v = clamp(v, 0, NY - 1.001);
    const i = u | 0,
      j = v | 0,
      a = u - i,
      b = v - j,
      o = j * NX + i;
    g[first ? 'moveTo' : 'lineTo'](
      mix(mix(X[o], X[o + 1], a), mix(X[o + NX], X[o + NX + 1], a), b),
      mix(mix(Y[o], Y[o + 1], a), mix(Y[o + NX], Y[o + NX + 1], a), b),
    );
  };
  const box = (g, u0, v0, u1, v1) => {
    const k = 24,
      U = NX - 1,
      V = NY - 1;
    for (let i = 0; i <= k; i++) place(g, mix(u0, u1, i / k) * U, v0 * V, !i);
    for (let i = 1; i <= k; i++) place(g, u1 * U, mix(v0, v1, i / k) * V);
    for (let i = 1; i <= k; i++) place(g, mix(u1, u0, i / k) * U, v1 * V);
    for (let i = 1; i < k; i++) place(g, u0 * U, mix(v1, v0, i / k) * V);
    g.closePath();
  };
  const where = (g, field, level, sign = 1) => {
    // the part of the sheet where a field is above a level (or below it, if sign is -1)
    const f = sign > 0 ? field : field.map(v => (v < -8 ? -9 : -v)),
      loops = contours(f, E, NY + 2, level * sign);
    g.beginPath();
    for (const L of loops) {
      L.forEach(([a, b], i) => place(g, a - 1, b - 1, !i));
      g.closePath();
    }
    return loops.length;
  };
  const stir = () => {
    let v = 0;
    for (let i = 0; i < n * 3; i++) v += Math.abs(at[i] - was[i]);
    return v / n / DT; // how fast the cloth is moving
  };
  return {
    stir,
    step,
    see,
    place,
    box,
    where,
    dark,
    front,
    pegs: () => pegs.map(i => [at[3 * i], at[3 * i + 1]]),
    NX,
    NY,
    w,
    h,
  };
}

function printed(letter, { NX, NY, w, h }) {
  // the outline of a stencilled letter, in the sheet's own grid
  const m = inked(w, h, 1, g => {
    font(g, 'Stardos', 560);
    const a = g.measureText(letter),
      k = min((w - 128) / (a.actualBoundingBoxLeft + a.actualBoundingBoxRight), (h - 128) / a.actualBoundingBoxAscent);
    g.translate(w / 2, h / 2 + 4);
    g.scale(k, k);
    g.fillText(letter, (a.actualBoundingBoxLeft - a.actualBoundingBoxRight) / 2, a.actualBoundingBoxAscent / 2);
  });
  return contours(m.a, m.w, m.h, 0.5)
    .map(L => path(L, 3))
    .map(({ X, Y, n }) => Array.from({ length: n }, (_, i) => [(X[i] / w) * (NX - 1), (Y[i] / h) * (NY - 1)]));
}

const HATS = [
  // brim, crown, band, and the outline of the crown
  { brim: YELLOW, under: '#e0a92a', crown: YELLOW, band: RED, w: 104, top: [-54, -62, -78, 54], bow: true }, // straw boater
  { brim: '#2b2f4a', under: '#1a1d33', crown: '#2b2f4a', band: '#0f1122', w: 88, top: [-50, -44, -104, 50] }, // bowler
  { brim: '#e84a8a', under: '#b92f68', crown: '#f56aa2', band: CREAM, w: 150, top: [-46, -38, -82, 46] }, // sun hat
  { brim: '#3a2a22', under: '#241812', crown: '#3a2a22', band: RED, w: 92, top: [-60, -108, -116, 60] }, // top hat
];
function hat(g, kind, x, y, a) {
  const { brim, under, crown, band, w, top, bow } = HATS[kind];
  g.save();
  g.translate(x, y);
  g.rotate(a);
  g.fillStyle = under;
  g.beginPath();
  oval(g, 0, 8, w, 25);
  g.fill();
  g.fillStyle = brim;
  g.beginPath();
  oval(g, 0, 0, w, 25);
  g.fill();
  g.fillStyle = crown;
  g.beginPath();
  g.moveTo(-58, 0);
  g.lineTo(top[0], top[1]);
  g.quadraticCurveTo(0, top[2], top[3], top[1]);
  g.lineTo(58, 0);
  g.quadraticCurveTo(0, 17, -58, 0);
  g.fill();
  g.fillStyle = band;
  g.beginPath();
  g.moveTo(-58, 0);
  g.lineTo(-56, -27);
  g.quadraticCurveTo(0, -10, 56, -27);
  g.lineTo(58, 0);
  g.quadraticCurveTo(0, 17, -58, 0);
  g.fill();
  if (bow) {
    g.beginPath();
    g.moveTo(50, -8);
    g.quadraticCurveTo(96, -30, 138, 4);
    g.lineTo(118, 6);
    g.lineTo(126, 24);
    g.quadraticCurveTo(88, 2, 50, 4);
    g.fill();
  }
  g.restore();
}
const passing = t => {
  const u = (t * 190 + 1880) / 1900; // a different hat each time
  return [
    [
      (Math.floor(u) + 3) % 4,
      (u % 1) * 1900 - 260,
      1392 + 34 * sin(t * 1.7) - 16 * sin(t * 4.1),
      t * 1.9 + 0.6 * sin(t * 2.3),
    ],
  ];
};

export default function wind({ rnd, d, first, bleed = 0, stage = {} }) {
  const { gale = () => 1, hats = passing, lead = 0 } = stage;
  const order = first
      ? [0, 1, 2, 3]
      : [0, 1, 2, 3]
          .map(i => [rnd(), i])
          .sort((a, b) => a[0] - b[0])
          .map(a => a[1]),
    start = first ? 32 : rnd() * 200; // which cloth goes where, and which part of the day
  const n = noiseFrom(rnd),
    lines = [188, 812],
    line = r => (x, t) => lines[r] + 26 * (1 - ((x - W / 2) / 620) ** 2) + 7 * n(t * 0.7 + x * 0.002, r * 9 + 3);
  const breath = { x: 0, y: 0, vx: 0, vy: 0, on: 0 };
  const air = (out, x, y, t) => {
    // gusts travel from left to right
    const force = gale(t);
    t += start;
    const gust = 0.75 + 0.45 * n(x * 0.0011 - t * 0.62, 40 + y * 0.0006);
    out[0] = 130 * gust + 260 * n(x * 0.0016 - t * 0.7, y * 0.002 + 50);
    out[1] = 120 * n(x * 0.003 - t * 0.9, y * 0.003 + 70) - 40;
    out[2] = (40 + 700 * n(x * 0.0027 - t * 0.85, y * 0.0019 + 11)) * gust;
    if (force !== 1) for (let i = 0; i < 3; i++) out[i] *= force;
    if (breath.on > 0.01) {
      const k = breath.on * Math.exp(-(((x - breath.x) ** 2 + (y - breath.y) ** 2) / 52000));
      out[0] += breath.vx * k;
      out[1] += breath.vy * k;
      out[2] -= 1700 * k;
    }
  };
  const sheets = WASHING.map((s, i) => {
    const { cloth, ink, trim, rear, shade, shine } = WASHING[order[i]],
      c = sheetOf(s, line(s.row), air);
    return { row: s.row, cloth, ink, trim, rear, shade, shine, c, print: printed(s.letter, c) };
  });
  const clouds = Array.from({ length: 9 }, (_, i) => ({
    x: rnd() * 1700,
    y: 130 + i * 158 + rnd() * 60,
    v: 26 + rnd() * 46,
    bars: Array.from({ length: (3 + rnd() * 3) | 0 }, (_, k) => [(rnd() - 0.5) * 190, k * 27, 150 + rnd() * 250]),
  }));
  if (bleed) {
    const r = random(5); // more sky
    for (const y of [-210, -90, 1560, 1690])
      clouds.push({
        x: r() * 1700,
        y,
        v: 26 + r() * 46,
        bars: [0, 1, 2].map(k => [(r() - 0.5) * 190, k * 27, 150 + r() * 250]),
      });
  }
  for (let q = -lead; q < 0; q += DT) for (const s of sheets) s.c.step(q); // let them settle first
  let now = 0;

  const draw = (g, t, p) => {
    if (t - now > (p.still ? 60 : 0.25)) now = t - 0.02;
    breath.on = mix(breath.on, p.on ? 1 : 0, 0.25);
    if (p.on) {
      breath.vx = clamp((p.x - breath.x) * 26, -2600, 2600);
      breath.vy = clamp((p.y - breath.y) * 26, -2600, 2600);
      breath.x = p.x;
      breath.y = p.y;
    }
    for (; now < t; now += DT) for (const s of sheets) s.c.step(now);

    g.fillStyle = d.ground;
    g.fillRect(0, -bleed, W, H + 2 * bleed);
    g.fillStyle = CLOUD;
    g.beginPath();
    for (const c of clouds) {
      const x = ((c.x + c.v * t) % 1900) - 420;
      for (const [dx, dy, l] of c.bars) {
        g.moveTo(x + dx, c.y + dy);
        g.roundRect(x + dx, c.y + dy, l, 28, 14);
      }
    }
    g.fill();
    for (const r of [0, 1]) {
      g.strokeStyle = NAVY;
      g.lineWidth = 5;
      g.beginPath();
      for (let x = -10; x <= W + 20; x += 20) g.lineTo(x, line(r)(x, t));
      g.stroke();
      for (const s of sheets)
        if (s.row === r) {
          const { c } = s,
            letter = () => {
              g.beginPath();
              for (const L of s.print) {
                L.forEach(([u, v], i) => c.place(g, u, v, !i));
                g.closePath();
              }
              g.fill();
            };
          c.see();
          g.fillStyle = s.cloth;
          c.where(g, c.front, 0);
          g.fill();
          g.fillStyle = s.trim;
          g.beginPath();
          for (const u of [0.035, 0.062, 0.92, 0.947]) c.box(g, u, 0, u + 0.018, 1);
          g.fill();
          g.fillStyle = s.ink;
          letter();
          g.globalCompositeOperation = 'multiply';
          g.fillStyle = s.shade;
          for (const level of [-0.6, -0.36]) {
            c.where(g, c.dark, level);
            g.fill();
          }
          g.globalCompositeOperation = 'screen';
          g.fillStyle = s.shine;
          c.where(g, c.dark, -0.9, -1);
          g.fill();
          g.globalCompositeOperation = 'source-over';
          if (c.where(g, c.front, 0, -1)) {
            g.fillStyle = s.rear;
            g.fill();
            g.save();
            g.clip();
            g.globalAlpha = 0.22;
            g.fillStyle = s.ink;
            letter();
            g.restore();
          } // a corner folded over shows its back
          for (const [x, y] of c.pegs()) {
            g.fillStyle = '#c98a45';
            g.beginPath();
            g.roundRect(x - 8, y - 20, 16, 52, 5);
            g.fill();
            g.fillStyle = '#f2c98e';
            g.beginPath();
            g.roundRect(x - 8, y - 20, 9, 52, 4);
            g.fill();
            g.fillStyle = NAVY;
            g.fillRect(x - 8, y - 1, 16, 4);
          }
        }
    }
    for (const h of hats(t)) hat(g, ...h);
    small(g, d, NAVY);
  };
  draw.tell = t => ({ gale: gale(t), stir: sheets.map(s => s.c.stir()) }); // for the sound of the film
  return draw;
}
