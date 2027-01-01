// Waggle dance: how a honeybee gives directions. On the comb, straight up stands for the sun, so the angle of the
// run is the bearing of the flowers, and the longer the run, the farther they are.
import {
  W,
  H,
  TAU,
  PI,
  sin,
  cos,
  exp,
  abs,
  hypot,
  atan2,
  round,
  min,
  clamp,
  mix,
  ease,
  random,
  oval,
  font,
  fit,
  put,
  small,
} from '../kit.js';

const INK = '#1f1408',
  CREAM = '#fff4d2',
  PINK = '#ff3f8e',
  SUN = '#ff5a1c',
  X = W / 2,
  Y = 588,
  turn = a => atan2(sin(a), cos(a));

function bee(g, x, y, a, k, { wag = 0, step = 0, ghost = false } = {}) {
  // seen from above, facing along a; the head stays still while the rest swings
  g.save();
  g.translate(x, y);
  g.rotate(a);
  g.scale(k, k);
  g.lineCap = g.lineJoin = 'round';
  const body = (swing, alpha) => {
    g.save();
    g.globalAlpha *= alpha;
    g.translate(62, 0);
    g.rotate(swing);
    g.translate(-62, 0);
    g.fillStyle = INK;
    const tail = () => {
      g.beginPath();
      g.moveTo(8, -18);
      g.bezierCurveTo(-20, -48, -84, -40, -112, 0);
      g.bezierCurveTo(-84, 40, -20, 48, 8, 18);
      g.closePath();
    };
    tail();
    g.fill();
    g.save();
    tail();
    g.clip();
    g.strokeStyle = CREAM;
    g.lineWidth = 9;
    for (const u of [-12, -36, -60, -82]) {
      g.beginPath();
      g.moveTo(u - 8, -50);
      g.quadraticCurveTo(u + 9, 0, u - 8, 50);
      g.stroke();
    }
    g.restore();
    g.fillStyle = 'rgba(255,255,255,.84)';
    g.strokeStyle = INK;
    g.lineWidth = 2.4;
    for (const s of [-1, 1])
      for (const [l, w, q] of [
        [74, 25, 0.74],
        [108, 32, 0.4],
      ]) {
        g.save();
        g.translate(34, s * 15);
        g.rotate(PI - s * (q + 0.05 * sin(step * 9)));
        g.beginPath();
        g.moveTo(0, 0);
        g.bezierCurveTo(l * 0.35, -w, l, -w * 0.95, l, 0);
        g.bezierCurveTo(l, w * 0.7, l * 0.4, w * 0.6, 0, 0);
        g.fill();
        g.stroke();
        g.beginPath();
        g.moveTo(4, 0);
        g.quadraticCurveTo(l * 0.5, -w * 0.3, l * 0.84, -w * 0.2);
        g.moveTo(l * 0.4, -w * 0.2);
        g.lineTo(l * 0.7, w * 0.3);
        g.stroke();
        g.restore();
      }
    g.restore();
  };
  if (!ghost) {
    g.strokeStyle = INK;
    g.lineWidth = 5.5;
    g.beginPath();
    for (const s of [-1, 1])
      [
        [46, 0.5, 40],
        [34, -0.1, 44],
        [20, -0.62, 54],
      ].forEach(([u, lean, l], i) => {
        const q = 7 * sin(step * 8 + i * 2.1 + (s > 0 ? PI : 0));
        g.moveTo(u, s * 12);
        g.lineTo(u + l * lean * 0.5 + q * 0.4, s * (16 + l * 0.5));
        g.lineTo(u + l * lean + q, s * (14 + l * 0.86));
      });
    g.stroke();
  }
  if (wag) for (const q of [-1, -0.5, 0.5, 1]) body(q * wag, 0.24);
  body(wag ? wag * 0.96 * sin(step * 41) : 0, 1);
  g.fillStyle = '#b25a0e';
  g.beginPath();
  for (let i = 0; i < 44; i++) {
    const q = (i / 44) * TAU,
      r = i & 1 ? 29 : 33.5;
    g.lineTo(34 + r * 1.06 * cos(q), r * sin(q));
  }
  g.fill();
  g.fillStyle = '#e0892a';
  g.beginPath();
  oval(g, 37, -5, 17, 13);
  g.fill();
  g.strokeStyle = INK;
  g.lineWidth = 4.5;
  g.beginPath();
  for (const s of [-1, 1]) {
    g.moveTo(84, s * 7);
    g.quadraticCurveTo(100, s * 10, 108, s * (23 + 3 * sin(step * 5 + s)));
  }
  g.stroke();
  g.fillStyle = INK;
  g.beginPath();
  g.ellipse(74, 0, 18, 22, 0, 0, TAU);
  g.fill();
  g.fillStyle = '#8a4a14';
  g.beginPath();
  oval(g, 78, -14, 9, 6, 0.5);
  oval(g, 78, 14, 9, 6, -0.5);
  g.fill();
  g.restore();
}

function flower(g, x, y, k, a) {
  g.save();
  g.translate(x, y);
  g.rotate(a);
  g.scale(k, k);
  const petals = (r, w, c, o) => {
    g.fillStyle = c;
    g.beginPath();
    for (let i = 0; i < 9; i++) {
      const q = o + (i / 9) * TAU,
        u = cos(q),
        v = sin(q),
        P = (l, s) => [u * l - v * s, v * l + u * s];
      g.moveTo(...P(8, 0));
      g.bezierCurveTo(...P(r * 0.4, -w), ...P(r * 0.95, -w * 1.15), ...P(r, -w * 0.1));
      g.bezierCurveTo(...P(r * 0.95, w * 1.15), ...P(r * 0.4, w), ...P(8, 0));
    }
    g.fill();
  };
  petals(96, 31, '#d41f6c', 0.35);
  petals(86, 27, PINK, 0);
  petals(52, 12, '#ff8fbd', 0);
  g.fillStyle = INK;
  g.beginPath();
  oval(g, 0, 0, 25);
  g.fill();
  g.fillStyle = '#ffe14d';
  g.beginPath();
  for (let i = 0; i < 19; i++) {
    const r = 20 * (i / 19) ** 0.5;
    oval(g, r * cos(i * 2.4), r * sin(i * 2.4), 3.1);
  }
  g.fill();
  g.restore();
}

export default function waggle({ rnd, d, S, first, bleed = 0 }) {
  const tall = H + 2 * bleed;
  const comb = document.createElement('canvas');
  comb.width = round(W * S);
  comb.height = round(tall * S);
  {
    const c = comb.getContext('2d'),
      r = 43,
      w = r * 3 ** 0.5;
    c.scale(S, S);
    c.translate(0, bleed);
    c.fillStyle = '#ffd766';
    c.fillRect(0, -bleed, W, tall);
    const more = random(9),
      over = bleed ? 6 : 0; // rows of cells above and below the page
    for (let j = -1 - over; j < 27 + over; j++)
      for (let i = -1; i < 17; i++) {
        const x = (i + (j & 1) / 2) * w,
          y = j * r * 1.5,
          u = (j < -1 || j > 26 ? more : rnd)(),
          hex = k => {
            c.beginPath();
            for (let q = 0; q < 6; q++) c.lineTo(x + k * sin((q * PI) / 3), y + k * cos((q * PI) / 3));
            c.closePath();
          };
        c.lineJoin = 'round';
        hex(r - 4.5);
        c.fillStyle = u < 0.1 ? '#f5a91b' : u < 0.32 ? '#ffb927' : d.ground;
        c.fill();
        if (u < 0.1) {
          hex(r - 15);
          c.fillStyle = '#e8960f';
          c.fill();
        }
        if (u > 0.9) {
          c.strokeStyle = '#ffe08a';
          c.lineWidth = 5;
          c.lineCap = 'round';
          c.beginPath();
          c.arc(x, y, r * 0.5, 3.6, 4.5);
          c.stroke();
        }
      }
  }
  const far = f => clamp(hypot(f.x - X, f.y - Y) / 260, 0.4, 2.6),
    aim = f => atan2(f.x - X, Y - f.y); // kilometres (and so seconds), and bearing from the sun
  const way = (rnd() * 2 - 1) * 2.1,
    out = 330 + rnd() * 110;
  let plot = first
      ? { x: 918, y: 268, born: -9 }
      : { x: clamp(X + out * sin(way), 120, W - 120), y: clamp(Y - out * cos(way), 250, 840), born: -9 },
    old = null,
    a = aim(plot),
    run = far(plot),
    u = 0,
    side = 1,
    last = null,
    me = null;
  const crowd = [
    [-1.1, 352],
    [1.24, 346],
    [1.92, 338],
    [2.66, 344],
    [-2.62, 340],
    [-1.84, 346],
  ].map(([q, r]) => ({
    q: q + (rnd() - 0.5) * 0.16,
    r: r + (rnd() - 0.5) * 24,
    k: 0.78 + rnd() * 0.1,
    s: rnd() * 9,
    x: 0,
    y: 0,
    a: 0,
    new: true,
  }));
  const place = () => {
    // where the dancer is: along the run, or going back round one side or the other
    const L = mix(260, 430, clamp(run / 2.4)),
      c = cos(a),
      s = sin(a),
      at = (l, q) => [X + s * l + c * q, Y - c * l + s * q],
      R = 196;
    if (u < run) {
      const v = u / run;
      return { L, R, at, x: at(mix(-L / 2, L / 2, v), 0)[0], y: at(mix(-L / 2, L / 2, v), 0)[1], a, wag: 0.3 };
    }
    const v = ((u - run) / 1.7) * PI,
      [x, y] = at((L / 2) * cos(v), side * R * sin(v)),
      ds = (-L / 2) * sin(v),
      dq = side * R * cos(v);
    return { L, R, at, x, y, a: atan2(s * ds + c * dq, c * ds - s * dq), wag: 0 };
  };

  const draw = (g, t, p) => {
    const dt = last === null ? 0 : clamp(t - last, 0, 0.1);
    last = t;
    if (p.tap) {
      old = { ...plot, died: t };
      plot = { x: p.x, y: p.y, born: t };
    }
    if (p.still) {
      u = run * 0.8;
    } else {
      u += dt;
      if (u > run + 1.7) {
        u = 0;
        side = -side;
      }
      if (u > run || t - plot.born < 0.6) {
        a += turn(aim(plot) - a) * (1 - exp(-dt * 3.2));
      }
      if (u > run) ((run = mix(run, far(plot), 1 - exp(-dt * 4)) || far(plot)), (u = Math.max(u, run + 1e-4)));
    }
    const m = place();
    if (!me) me = { a: m.a };
    me.a += turn(m.a - me.a) * (p.still ? 1 : 1 - exp(-dt * 11));
    g.drawImage(comb, 0, -bleed, W, tall);

    g.fillStyle = SUN;
    g.beginPath();
    oval(g, X, 0, 118);
    g.fill();
    g.beginPath();
    for (let i = bleed ? -13 : 0; i < 13; i++) {
      const q = (PI * (i + 0.5)) / 13 + 0.05 * sin(t * 0.6),
        r = i & 1 ? 168 : 196,
        w = 0.062;
      g.moveTo(X + 132 * cos(q - w), 132 * sin(q - w));
      g.lineTo(X + r * cos(q), r * sin(q));
      g.lineTo(X + 132 * cos(q + w), 132 * sin(q + w));
    }
    g.fill();
    const b = aim(plot),
      R = 300;
    g.fillStyle = 'rgba(255,250,230,.5)';
    g.beginPath();
    g.moveTo(X, Y);
    g.arc(X, Y, R, -PI / 2, b - PI / 2, b < 0);
    g.closePath();
    g.fill();
    g.strokeStyle = INK;
    g.lineCap = 'round';
    g.lineWidth = 6;
    g.setLineDash([0.1, 17]);
    g.beginPath();
    g.moveTo(X, Y);
    g.lineTo(X, 214);
    g.moveTo(X, Y);
    g.lineTo(plot.x, plot.y);
    g.stroke();
    g.strokeStyle = CREAM;
    g.lineWidth = 13;
    g.setLineDash([0.1, 27]);
    g.lineDashOffset = -t * 30;
    g.beginPath();
    for (const s of [-1, 1])
      for (let i = 0; i <= 40; i++) {
        const v = (i / 40) * PI;
        g[i ? 'lineTo' : 'moveTo'](...m.at((m.L / 2) * cos(v), s * m.R * sin(v)));
      }
    g.stroke();
    g.setLineDash([]);
    g.lineDashOffset = 0;
    g.strokeStyle = PINK;
    g.lineWidth = 13;
    g.lineJoin = 'round';
    g.beginPath();
    const z = round(m.L / 19);
    for (let i = 0; i <= z; i++)
      g[i ? 'lineTo' : 'moveTo'](...m.at(mix(-m.L / 2, m.L / 2, i / z), i % z ? (i & 1 ? 15 : -15) : 0));
    g.stroke();

    if (old && t - old.died < 0.5) flower(g, old.x, old.y, 1.22 * (1 - ease((t - old.died) / 0.5)), old.x);
    const q = clamp((t - plot.born) / 0.7);
    flower(g, plot.x, plot.y, 1.22 * (q >= 1 ? 1 : 1 - (1 - q) ** 3 * cos(q * 9)), plot.x + 0.1 * sin(t * 0.8));
    for (const c of crowd) {
      // the others follow her closely, and hold on to every word
      const w = a + c.q,
        x = mix(X, m.x, 0.34) + sin(w) * c.r,
        y = mix(Y, m.y, 0.34) - cos(w) * c.r,
        h = atan2(m.x - c.x, c.y - m.y),
        v = p.still || c.new ? 1 : 1 - exp(-dt * 3);
      c.x += (x - c.x) * v;
      c.y += (y - c.y) * v;
      c.a = c.new ? atan2(m.x - x, y - m.y) : c.a + turn(h - c.a) * (1 - exp(-dt * 5));
      c.new = false;
      g.fillStyle = 'rgba(150,78,0,.26)';
      g.beginPath();
      oval(g, c.x - sin(c.a) * 22 + 7, c.y + cos(c.a) * 22 + 12, 76 * c.k, 36 * c.k, c.a - PI / 2);
      g.fill();
      bee(g, c.x, c.y, c.a - PI / 2 + 0.05 * sin(t * 3 + c.s), c.k, { step: t * 0.8 + c.s });
    }
    g.fillStyle = 'rgba(150,78,0,.28)';
    g.beginPath();
    oval(g, m.x - sin(me.a) * 30 + 12, m.y + cos(me.a) * 30 + 20, 118, 54, me.a - PI / 2);
    g.fill();
    bee(g, m.x - sin(me.a) * 20, m.y + cos(me.a) * 20, me.a - PI / 2, 1.42, { wag: m.wag, step: p.still ? 0.3 : t });

    const s1 = fit(g, 'Waggle', 'Shrikhand', 1023),
      s2 = fit(g, 'dance', 'Shrikhand', 1023);
    g.fillStyle = INK;
    put(g, 'Waggle', 'Shrikhand', s1, 50, 1150);
    put(g, 'dance', 'Shrikhand', s2, 50, 1405);
    small(g, d, INK);
    g.textAlign = 'right';
    const deg = round((abs(b) * 180) / PI);
    g.fillText(`${deg}° ${b < 0 ? 'left' : 'right'} of the sun, ${far(plot).toFixed(1)} km`, W - 50, 1500);
    g.textAlign = 'left';
    draw.now = { wag: m.wag > 0, u, run, x: m.x };
  };
  draw.tell = () => draw.now; // for the sound of a film
  return draw;
}
