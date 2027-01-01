// Low tide: letters engraved in sand ripples
import { W, H, TAU, sin, cos, exp, min, abs, hypot, clamp, noiseFrom, sheet, font, fit, put, small } from '../kit.js';

export default function tide({ rnd, d, bleed = 0, stage = {} }) {
  const { sea = t => 1235 - 95 * sin(t * 0.42), steps = () => 13 } = stage; // the water's edge, and how many footprints there are
  const n = noiseFrom(rnd),
    q = 2,
    m = sheet(W / q, H / q),
    mg = m.getContext('2d', { willReadFrequently: true });
  mg.scale(1 / q, 1 / q);
  mg.filter = 'blur(1.5px)';
  put(mg, 'Low', 'Bodoni', fit(mg, 'Low', 'Bodoni', 1020), 48, 560);
  put(mg, 'tide', 'Bodoni', fit(mg, 'tide', 'Bodoni', 1030), 46, 1010);
  const px = mg.getImageData(0, 0, m.width, m.height).data,
    mw = m.width,
    mask = (x, y) => {
      x = (x / q) | 0;
      y = (y / q) | 0;
      return x < 0 || y < 0 || x >= mw || y >= m.height ? 0 : px[(y * mw + x) * 4 + 3] / 255;
    };
  const X = [];
  for (let x = -10; x <= W + 10; x += 5) X.push(x);
  const rows = [];
  for (let y = 128; y < H - 60; y += 10)
    rows.push(
      X.map(x => {
        const calm = clamp((y - 128) / 200),
          dy = calm * (24 * n(x * 0.0042, y * 0.0024) + 7 * n(x * 0.013 + 40, y * 0.009));
        return [y + dy, 1.7 + 1.1 * n(x * 0.011 + 9, y * 0.05) + 7.1 * mask(x, y + dy)];
      }),
    );
  const edge = (x, t, k = 0) => sea(t) + 34 * n(x * 0.0036 + 3, t * 0.16 + k) + 10 * n(x * 0.017, t * 0.3 + k * 3);
  const band = (g, t, a, b, k) => {
    g.beginPath();
    X.forEach((x, i) => g[i ? 'lineTo' : 'moveTo'](x, edge(x, t, k) + a + (b < 0 ? 0 : 7 * n(x * 0.03, k + 5))));
    for (let i = X.length; i--;) g.lineTo(X[i], edge(X[i], t, k) + a + abs(b) * (1 + 0.9 * n(X[i] * 0.025, k * 7 + 1)));
    g.fill();
  };
  const prints = Array.from({ length: 13 }, (_, i) => [
    70 + i * 82,
    1092 - i * 3 + 10 * sin(i * 1.3),
    i % 2 ? 15 : -15,
  ]);
  const draw = (g, t, p) => {
    g.fillStyle = '#f0bd86';
    g.fillRect(0, -bleed, W, H + 2 * bleed);
    g.fillStyle = '#8a3b1c';
    for (const r of rows) {
      g.beginPath();
      const up = [];
      r.forEach(([y, w], i) => {
        let o = 0;
        if (p.on) {
          const h = hypot(X[i] - p.x, y - p.y);
          if (h < 330) o = 15 * exp(-((h / 150) ** 2)) * sin(h / 13 - t * 7);
        }
        up.push(y + o);
        g[i ? 'lineTo' : 'moveTo'](X[i], y + o - w / 2);
      });
      for (let i = r.length; i--;) g.lineTo(X[i], up[i] + r[i][1] / 2);
      g.fill();
    }
    g.strokeStyle = '#8a3b1c';
    g.lineCap = 'round';
    g.lineWidth = 7;
    for (const [x, y, s] of prints.slice(0, steps(t))) {
      g.save();
      g.translate(x, y + s);
      g.rotate(1.5);
      g.fillStyle = '#f0bd86';
      g.beginPath();
      g.ellipse(0, -4, 21, 25, 0, 0, TAU);
      g.fill();
      g.beginPath();
      for (const a of [-0.62, 0, 0.62]) {
        g.moveTo(0, 12);
        g.lineTo(24 * sin(a), 12 - 28 * cos(a));
      }
      g.stroke();
      g.restore();
    }
    const lap = t - 1.6;
    g.globalAlpha = 0.28;
    g.fillStyle = '#5a2a1a';
    g.beginPath();
    X.forEach((x, i) => g[i ? 'lineTo' : 'moveTo'](x, min(edge(x, t), edge(x, lap)) - 26));
    g.lineTo(W + 10, H + bleed);
    g.lineTo(-10, H + bleed);
    g.fill();
    g.globalAlpha = 1;
    g.fillStyle = '#0c5f63';
    g.beginPath();
    X.forEach((x, i) => g[i ? 'lineTo' : 'moveTo'](x, edge(x, t)));
    g.lineTo(W + 10, H + bleed);
    g.lineTo(-10, H + bleed);
    g.fill();
    g.fillStyle = '#fff8ea';
    band(g, t, -7, 17, 0);
    g.fillStyle = '#7fc4b4';
    band(g, t, 44, 7, 0.35);
    g.fillStyle = '#2f8f8a';
    band(g, t, 96, 8, 0.8);
    band(g, t, 158, 5, 1.3);
    small(g, d, '#8a3b1c', { bottom: -900 });
    g.globalAlpha = d.show ?? 1;
    g.fillStyle = '#fff8ea';
    font(g, 'Hanken', 32);
    d.lines.forEach((l, i) => g.fillText(l, 50, 1500 + i * 40));
    g.textAlign = 'right';
    g.fillText('Free', W - 50, 1540);
    g.textAlign = 'left';
    g.globalAlpha = 1;
  };
  draw.prints = prints;
  draw.tell = t => ({ sea: sea(t) });
  return draw;
}
