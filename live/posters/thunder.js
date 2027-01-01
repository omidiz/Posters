// Thunder: the word is split by the bolt
import { W, H, sin, exp, min, max, hypot, mix, ease, sheet, font, small } from '../kit.js';

export default function thunder({ rnd, d, S, bleed = 0, stage = {} }) {
  const word = sheet(W * S, H * S),
    wg = word.getContext('2d');
  wg.scale(S, S);
  wg.fillStyle = '#cdbcff';
  font(wg, 'Shoulders', 400);
  const m = wg.measureText('Thunder'),
    w0 = m.actualBoundingBoxLeft + m.actualBoundingBoxRight,
    h0 = m.actualBoundingBoxAscent;
  wg.save();
  wg.translate(50, 1345);
  wg.scale(1023 / w0, 1130 / h0);
  wg.fillText('Thunder', m.actualBoundingBoxLeft, 0);
  wg.restore();
  const crack = (a, b, r) => {
    let P = [a, b];
    for (let k = 0, amp = r; k < 5; k++, amp *= 0.52) {
      const Q = [P[0]];
      for (let i = 1; i < P.length; i++) {
        const [x0, y0] = P[i - 1],
          [x1, y1] = P[i],
          L = hypot(x1 - x0, y1 - y0),
          u = 0.35 + rnd() * 0.3,
          o = (rnd() * 2 - 1) * amp;
        Q.push([mix(x0, x1, u) - ((y1 - y0) / L) * o, mix(y0, y1, u) + ((x1 - x0) / L) * o], P[i]);
      }
      P = Q;
    }
    return P;
  };
  const strike = () => {
    const main = crack([830 + rnd() * 120, -30], [300 + rnd() * 330, 1432], 210),
      br = [];
    for (let i = 5; i < 25; i += (2 + rnd() * 4) | 0) {
      const [x, y] = main[i],
        sd = rnd() < 0.5 ? -1 : 1,
        l = 150 + rnd() * 330;
      br.push(crack([x, y], [x + sd * l * (0.55 + rnd() * 0.5), y + l * 0.8], l * 0.2));
    }
    return { main, br };
  };
  const ribbon = (g, P, a, b) => {
    g.beginPath();
    const n = P.length - 1,
      e = [-1, 1].map(s =>
        P.map(([x, y], i) => {
          const [x0, y0] = P[max(0, i - 1)],
            [x1, y1] = P[min(n, i + 1)],
            L = hypot(x1 - x0, y1 - y0),
            w = (mix(a, b, i / n) / 2) * s;
          return [x - ((y1 - y0) / L) * w, y + ((x1 - x0) / L) * w];
        }),
      );
    e[0].forEach(([x, y], i) => g[i ? 'lineTo' : 'moveTo'](x, y));
    e[1].reverse().forEach(([x, y]) => g.lineTo(x, y));
    g.closePath();
    g.fill();
  };
  let Z = strike(),
    t0 = 0;
  const { strikes } = stage, // in a film: [when it strikes, how long the sound takes, how hard it lands]
    poster = Z,
    earlier = strikes?.slice(1).map(strike); // the last one is the bolt on the poster
  for (const { main } of strikes ? [Z, ...earlier] : []) main.unshift([main[0][0] + 60, -30 - bleed]);
  const say = ['one…', 'two…', 'three…'];
  return (g, t, p) => {
    let late = 3.4,
      hard = 13,
      open = 1;
    if (strikes) {
      const i = strikes.findLastIndex(s => t >= s[0]);
      [t0, late, hard] = strikes[i] ?? [1e9, 0, 0];
      Z = earlier[i] ?? poster;
      open = i < 0 ? 0 : earlier[i] ? 1 - ease((t - t0 - 0.35) / 0.5) : 1; // and the only one that stays
    } else if (p.tap || t - t0 > 7) {
      Z = strike();
      t0 = t;
    }
    const q = t - t0,
      fl = p.still || q < 0 ? 0 : max(exp(-q / 0.07), q > 0.13 ? 0.75 * exp(-(q - 0.13) / 0.1) : 0),
      boom = q > late ? hard * exp(-(q - late) / 0.35) : 0,
      gap = (20 + 16 * exp(-q / 0.2)) * open;
    g.fillStyle = fl > 0.32 ? '#f7f3ff' : '#25135c';
    g.fillRect(0, -bleed, W, H + 2 * bleed);
    if (!open) g.drawImage(word, boom * sin(q * 71), boom * sin(q * 93), W, H);
    for (const s of open ? [-1, 1] : []) {
      g.save();
      g.beginPath();
      Z.main.forEach(([x, y], i) => g[i ? 'lineTo' : 'moveTo'](x, y));
      g.lineTo(Z.main.at(-1)[0], 1700);
      g.lineTo(s < 0 ? -200 : W + 200, 1700);
      g.lineTo(s < 0 ? -200 : W + 200, -60);
      g.closePath();
      g.clip();
      g.translate(s * gap * 0.55 + boom * sin(q * 71 + s), -s * gap * 1.5 + boom * sin(q * 93));
      if (fl > 0.32) g.filter = 'brightness(.25)';
      g.drawImage(word, 0, 0, W, H);
      g.restore();
    }
    g.fillStyle = '#eaff3d';
    if (open) {
      for (const b of Z.br) ribbon(g, b, 17 * open, 1);
      ribbon(g, Z.main, 54 * open, 3);
    }
    small(g, d, fl > 0.32 ? '#25135c' : '#eaff3d');
    if (!p.still && !strikes && q > 0.5 && q < 3.4) {
      g.textAlign = 'right';
      g.fillText(say[min(2, ((q - 0.5) / 0.97) | 0)], W - 50, 1460);
      g.textAlign = 'left';
    }
  };
}
