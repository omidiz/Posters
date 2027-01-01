// Starlings: one folding sheet of birds
import { W, H, TAU, sin, cos, exp, min, max, hypot, font, fit, put, small } from '../kit.js';

export default function starlings({ rnd, d, bleed = 0, stage = {} }) {
  const perch = (t, p) =>
      p.on ? [p.x, p.y, 0.3] : [905 + 70 * sin(t * 0.31), 300 + 60 * sin(t * 0.47), 0.55 + 0.2 * sin(t * 0.5)],
    { hawk = perch, scare = (t, x, y) => [[x, y, 135]] } = stage; // the falcon, and the places the birds keep away from
  const N = 5200,
    B = Array.from({ length: N }, () => ({
      s: rnd() * 2 - 1,
      r: rnd() + rnd() - 1,
      a: rnd() * TAU,
      j: rnd() * 34,
      z: 0.62 + rnd() * 0.75,
    }));
  const reeds = Array.from({ length: 210 }, () => {
    const x = rnd() * W;
    return [x, 26 + rnd() ** 3 * 190, (rnd() - 0.4) * 34];
  });
  const PLOT = 110,
    across = Math.ceil(W / PLOT),
    plots = Array.from({ length: across * Math.ceil(H / PLOT) }, () => []); // birds sorted by where they are

  return (g, t, p) => {
    g.fillStyle = '#ffc894';
    g.fillRect(0, -bleed, W, H + 2 * bleed);
    g.fillStyle = '#ff5f3a';
    g.beginPath();
    g.arc(770, 1085, 285, 0, TAU);
    g.fill();
    const [fx, fy, turn, fold = 0] = hawk(t, p),
      near = scare(t, fx, fy),
      T = t * 0.55;
    g.fillStyle = g.strokeStyle = '#21122b';
    for (const plot of plots) plot.length = 0;
    for (const b of B) {
      const { s, r } = b,
        w = s * 2.5 + T * 0.8;
      let x = 455 * s + 105 * sin(r * 2.6 + T) + 60 * sin(s * 5 - T),
        y = 205 * sin(s * 2.4 + T * 0.7) + 270 * r * cos(s * 2.1 + T * 0.9 + 0.6) + 46 * sin(r * 5 + s * 4 - T * 1.7);
      x += cos(b.a + t * 0.8) * b.j;
      y += sin(b.a + t * 0.9) * b.j;
      const c = 0.97,
        k = -0.24;
      let X = 540 + x * c - y * k,
        Y = 610 + x * k + y * c;
      for (const [hx, hy, far, push = 1, soft = 0] of near) {
        const dx = X - hx,
          dy = Y - hy,
          h = hypot(dx, dy) + 0.01,
          u = far * push * exp(-(((h + soft * b.j) / far) ** 2));
        X += (dx / h) * u;
        Y += (dy / h) * u;
      }
      const z = b.z * (6.4 + 2.2 * sin(w)),
        f = sin(t * 13 + b.a * 5) * 0.75 - 0.15,
        a = 0.5 * sin(s * 3 + T) + (b.a - 3) * 0.13,
        ca = cos(a) * z,
        sa = sin(a) * z;
      const at = p.still
        ? 0
        : max(0, min(across - 1, (X / PLOT) | 0)) + across * max(0, min(plots.length / across - 1, (Y / PLOT) | 0));
      plots[at].push(X, Y, ca, sa, f);
    }
    // many small shapes fill far faster than one enormous one
    for (const q of plots) {
      if (!q.length) continue;
      g.beginPath();
      for (let i = 0; i < q.length; i += 5) {
        const [X, Y, ca, sa, f] = [q[i], q[i + 1], q[i + 2], q[i + 3], q[i + 4]];
        g.moveTo(X - ca + sa * f, Y - sa - ca * f);
        g.lineTo(X + sa * 0.28, Y + ca * 0.28);
        g.lineTo(X + ca + sa * f, Y + sa - ca * f);
        g.lineTo(X - sa * 0.42, Y + ca * 0.62);
        g.closePath();
      }
      g.fill();
    }
    g.save();
    g.translate(fx, fy);
    g.rotate(turn);
    if (fold) g.scale(1 - 0.55 * fold, 1 + 0.15 * fold);
    g.fillStyle = '#d3202f';
    g.beginPath();
    const f = 5 * sin(t * 6);
    g.moveTo(0, -23);
    g.quadraticCurveTo(8, -12, 13, -9);
    g.quadraticCurveTo(38, -12 + f, 66, 19 + f);
    g.quadraticCurveTo(34, 8, 12, 9);
    g.lineTo(8, 40);
    g.lineTo(-8, 40);
    g.lineTo(-12, 9);
    g.quadraticCurveTo(-34, 8, -66, 19 + f);
    g.quadraticCurveTo(-38, -12 + f, -13, -9);
    g.quadraticCurveTo(-8, -12, 0, -23);
    g.fill();
    g.restore();
    g.fillStyle = g.strokeStyle = '#21122b';
    g.fillRect(0, 1168, W, H);
    g.lineCap = 'round';
    for (const [x, h, l] of reeds) {
      const s = l + 5 * sin(t * 1.1 + x * 0.01);
      g.lineWidth = 3;
      g.beginPath();
      g.moveTo(x, 1172);
      g.quadraticCurveTo(x, 1172 - h * 0.6, x + s, 1172 - h);
      g.stroke();
      if (h > 95) {
        g.lineWidth = 9;
        g.beginPath();
        g.moveTo(x + s * 0.72, 1172 - h * 0.85);
        g.lineTo(x + s, 1172 - h);
        g.stroke();
      }
    }
    small(g, d, '#21122b', { bottom: 4000 });
    g.fillStyle = '#ffc894';
    g.globalAlpha = d.title ?? 1;
    put(g, 'Starlings', 'Instrument', fit(g, 'Starlings', 'Instrument', 1023), 50, 1398);
    g.globalAlpha = d.show ?? 1;
    font(g, 'Hanken', 32);
    d.lines.forEach((l, i) => g.fillText(l, 50, 1504 + i * 40));
    g.textAlign = 'right';
    g.fillText('Free', W - 50, 1544);
    g.textAlign = 'left';
    g.globalAlpha = 1;
  };
}
