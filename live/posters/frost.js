// Frost: written with a finger on a cold window
import {
  W,
  H,
  TAU,
  sin,
  cos,
  min,
  max,
  hypot,
  mix,
  clamp,
  ease,
  random,
  noiseFrom,
  sheet,
  oval,
  fit,
  put,
  small,
} from '../kit.js';

// the way a finger goes round the letters, one list of points for every stroke
const STROKES = [
  [84, 404, 88, 500, 112, 684],
  [98, 440, 214, 374],
  [88, 560, 250, 482],
  [306, 448, 324, 684],
  [330, 640, 334, 560, 378, 484, 438, 426],
  [498, 480, 486, 640, 524, 676, 584, 620, 594, 560, 560, 502, 512, 500],
  [798, 476, 740, 484, 656, 568, 700, 588, 800, 566, 808, 592, 736, 678],
  [908, 320, 918, 480, 936, 680],
  [862, 530, 950, 502, 1046, 458],
].map(s => {
  const P = [];
  for (let i = 0; i < s.length; i += 2) P.push([s[i], s[i + 1]]);
  return P;
});
const LIFT = 70; // between two strokes, as if it were this far
const written = (() => {
  let at = 0;
  const all = STROKES.map(P => {
    const long = P.slice(1).reduce((n, [x, y], i) => n + hypot(x - P[i][0], y - P[i][1]), 0),
      s = { P, from: at, long };
    at += long + LIFT;
    return s;
  });
  return { all, long: at - LIFT };
})();
const along = (P, far) => {
  // the first `far` units of a stroke
  const out = [P[0]];
  for (let i = 1; i < P.length && far > 0; i++) {
    const [x, y] = P[i - 1],
      l = hypot(P[i][0] - x, P[i][1] - y),
      u = min(1, far / l);
    out.push([mix(x, P[i][0], u), mix(y, P[i][1], u)]);
    far -= l;
  }
  return out;
};

export default function frost({ rnd, d, S, bleed = 0, stage = {} }) {
  const tall = H + 2 * bleed,
    ice = sheet(W * S, tall * S),
    ig = ice.getContext('2d'),
    n = noiseFrom(rnd);
  ig.scale(S, S);
  ig.translate(0, bleed);
  ig.fillStyle = '#c3d9e8';
  ig.fillRect(0, -bleed, W, tall);
  ig.lineCap = 'round';
  const feather = (x, y, a, L, k, rnd) => {
    const bend = (rnd() - 0.5) * 0.9,
      N = max(4, (L / (k ? 7 : 9)) | 0),
      P = [];
    for (let i = 0; i <= N; i++) {
      P.push([x, y, a]);
      a += bend / N + n(x * 0.01, y * 0.01) * 0.05;
      x += (cos(a) * L) / N;
      y += (sin(a) * L) / N;
    }
    ig.beginPath();
    P.forEach(([x, y], i) => ig[i ? 'lineTo' : 'moveTo'](x, y));
    ig.lineWidth = k ? 1.5 : 3.4;
    ig.stroke();
    if (k < 2)
      for (let i = 1; i < N; i++)
        for (const s of [-1, 1]) {
          const u = i / N,
            l = L * (k ? 0.22 : 0.2) * (1 - u) ** 0.7 * (0.7 + rnd() * 0.5) * min(1, u * 5 + 0.25);
          if (l > 4) feather(P[i][0], P[i][1], P[i][2] + s * (0.85 + rnd() * 0.16), l, k + 1, rnd);
        }
  };
  for (const [col, c, len] of [
    ['#8fb3cd', 85, 330],
    ['#eef7fc', 120, 300],
    ['#ffffff', 95, 250],
  ]) {
    ig.strokeStyle = col;
    for (let i = 0; i < c; i++) {
      const e = (rnd() * 4) | 0,
        far = rnd() < 0.62,
        x = far ? rnd() * W : [0, W, rnd() * W, rnd() * W][e],
        y = far ? rnd() * H : [rnd() * H, rnd() * H, 0, H][e];
      feather(x, y, rnd() * TAU, len * (0.45 + rnd() * 0.8), 0, rnd);
    }
    if (bleed) {
      const more = random(c); // and over the edges
      for (let i = 0; i < c * 0.5; i++)
        feather(
          more() * W,
          i % 2 ? -more() * bleed - 20 : H + 20 + more() * bleed,
          more() * TAU,
          len * (0.45 + more() * 0.8),
          0,
          more,
        );
    }
  }
  const wipe = sheet((W / 2) * min(2, S + 0.5), (H / 2) * min(2, S + 0.5)),
    mg = wipe.getContext('2d'),
    tmp = sheet(W * S, tall * S),
    tg = tmp.getContext('2d'),
    word = sheet(wipe.width, wipe.height);
  mg.scale(wipe.width / W, wipe.width / W);
  mg.lineCap = 'round';
  const size = fit(mg, 'Frost', 'Finger', 1000),
    drips = [];
  let extra = [];
  put(mg, 'Frost', 'Finger', size, 56, 690);
  const wg = word.getContext('2d');
  wg.scale(wipe.width / W, wipe.width / W);
  const letters = g => {
    g.save();
    put(g, 'Frost', 'Finger', size, 56, 690);
    g.lineWidth = 9;
    g.lineJoin = 'round';
    g.strokeText('Frost', 56 + g.measureText('Frost').actualBoundingBoxLeft, 690);
    g.restore();
  };
  letters(wg);
  const px = mg.getImageData(0, 0, wipe.width, wipe.height).data,
    z = wipe.width / W;
  for (let x = 84; x < 1060; x += 26 + rnd() * 50) {
    let y = 720;
    while (y > 250 && px[(((y * z) | 0) * wipe.width + ((x * z) | 0)) * 4 + 3] < 200) y -= 2;
    if (y > 520) drips.push([x, y, 40 + rnd() ** 2 * 380, rnd()]);
  }
  const {
    write = lp => clamp(lp / 2.6),
    palm = lp => clamp((lp - 2.8) / 1.1),
    look,
    cat = () => 0,
    paw = () => 0,
  } = stage;
  const finger = far => {
    // where the finger is, and whether it touches the glass
    const s = written.all.findLast(s => far >= s.from) ?? written.all[0],
      i = written.all.indexOf(s),
      next = written.all[i + 1],
      over = (far - s.from - s.long) / LIFT;
    if (over <= 0 || !next) return [...along(s.P, far - s.from).at(-1), true];
    const [a, b] = [s.P.at(-1), next.P[0]];
    return [mix(a[0], b[0], ease(over)), mix(a[1], b[1], ease(over)), false];
  };
  const palmAt = i => {
    const a = -1.9 + (i / 120) * TAU * 3.4,
      r = 14 + i * 1.42;
    return [690 + r * cos(a) * 1.05, 1150 + r * sin(a)];
  };

  const draw = (g, t, p) => {
    const lp = p.still ? 9 : t % 17,
      wr = write(lp),
      back = ease((lp - 14) / 3);
    const glow = g.createRadialGradient(600, 1080, 40, 600, 1000, 1050);
    glow.addColorStop(0, '#ffc44d');
    glow.addColorStop(0.35, '#f5842a');
    glow.addColorStop(1, '#a92c17');
    g.fillStyle = glow;
    g.fillRect(0, -bleed, W, tall);
    g.fillStyle = '#2a0d12';
    const bl = !p.still && t % 4.3 > 4.15;
    g.save();
    g.translate(690, 1165 + cat(t));
    g.beginPath();
    g.moveTo(-205, 330);
    g.bezierCurveTo(-215, 170, -150, 95, -112, 62);
    g.bezierCurveTo(-150, 10, -146, -60, -133, -150);
    g.lineTo(-62, -92);
    g.quadraticCurveTo(0, -110, 62, -92);
    g.lineTo(133, -150);
    g.bezierCurveTo(146, -60, 150, 10, 112, 62);
    g.bezierCurveTo(150, 95, 215, 170, 205, 330);
    g.fill();
    const at = look?.(t) ?? (p.on && [p.x, p.y]),
      lx = at ? clamp((at[0] - 690) / 400, -1, 1) * 9 : 5 * sin(t * 0.7),
      ly = at ? clamp((at[1] - 1165) / 400, -1, 1) * 6 : 0;
    for (const s of [-1, 1]) {
      g.fillStyle = '#ffd95c';
      g.beginPath();
      g.ellipse(s * 52, -14, 29, bl ? 3 : 25, s * 0.18, 0, TAU);
      g.fill();
      if (!bl) {
        g.fillStyle = '#2a0d12';
        g.beginPath();
        g.ellipse(s * 52 + lx, -14 + ly, 7, 20, 0, 0, TAU);
        g.fill();
      }
    }
    g.fillStyle = '#f08a7c';
    g.beginPath();
    g.moveTo(-10, 18);
    g.lineTo(10, 18);
    g.lineTo(0, 30);
    g.fill();
    g.restore();
    const up = paw(t);
    if (up > 0) {
      const [x, y] = [look(t)[0], mix(1560, look(t)[1], up)];
      g.strokeStyle = g.fillStyle = '#3a1319';
      g.lineCap = 'round';
      g.lineWidth = 84;
      g.beginPath();
      g.moveTo(x + 40, 1600);
      g.quadraticCurveTo(x + 30, y + 150, x, y + 16);
      g.stroke();
      g.beginPath();
      oval(g, x, y, 54, 50);
      g.fill();
      g.fillStyle = '#f08a7c';
      g.beginPath();
      oval(g, x, y + 16, 22, 17);
      for (const [dx, dy] of [
        [-30, -6],
        [-11, -24],
        [11, -24],
        [30, -6],
      ])
        oval(g, x + dx, y + dy, 9, 11);
      g.fill();
    }
    mg.clearRect(0, 0, W, H);
    mg.fillStyle = mg.strokeStyle = '#000';
    if (wr >= 1) letters(mg);
    else if (wr > 0) {
      // only what the finger has been over so far
      mg.save();
      mg.lineWidth = 70;
      mg.lineJoin = 'round';
      mg.beginPath();
      for (const s of written.all) {
        const far = wr * written.long - s.from;
        if (far > 0) along(s.P, far).forEach(([x, y], i) => mg[i ? 'lineTo' : 'moveTo'](x, y));
      }
      mg.stroke();
      mg.globalCompositeOperation = 'destination-in';
      mg.drawImage(word, 0, 0, W, H);
      mg.restore();
    }
    for (const [x, y, l, k] of drips) {
      const u = ease((lp - 1.6 - k * 2 - x / 600) / 5);
      if (u > 0) {
        mg.lineWidth = 8;
        mg.beginPath();
        mg.moveTo(x, y - 8);
        mg.lineTo(x + 2, y + l * u);
        mg.stroke();
        mg.beginPath();
        mg.arc(x + 2, y + l * u, 8.5, 0, TAU);
        mg.fill();
      }
    }
    const c = palm(lp);
    if (c > 0) {
      mg.lineWidth = 92;
      mg.beginPath();
      for (let i = 0; i <= 120 * c; i++) mg[i ? 'lineTo' : 'moveTo'](...palmAt(i));
      mg.stroke();
    }
    if (p.on) {
      extra.push([p.x, p.y, t]);
    }
    extra = extra.filter(e => t - e[2] < 5).slice(-240);
    for (let i = 1; i < extra.length; i++) {
      const [a, b, s] = extra[i - 1],
        [x, y, e] = extra[i];
      if (e - s > 0.2) continue;
      mg.lineWidth = 58 * (1 - (t - e) / 5) ** 0.6;
      mg.beginPath();
      mg.moveTo(a, b);
      mg.lineTo(x, y);
      mg.stroke();
    }
    tg.globalCompositeOperation = 'copy';
    tg.drawImage(ice, 0, 0);
    tg.globalCompositeOperation = 'destination-out';
    tg.drawImage(wipe, 0, bleed * S, W * S, H * S);
    g.drawImage(tmp, 0, -bleed, W, tall);
    if (back > 0) {
      g.globalAlpha = back;
      g.drawImage(ice, 0, -bleed, W, tall);
      g.globalAlpha = 1;
    }
    g.globalAlpha = d.show ?? 1;
    for (const [x, y, w] of [
      [36, 40, 292],
      [W - 36 - d.whenW, 40, d.whenW],
      [36, 1452, d.lineW],
      [W - 36 - 92, 1492, 92],
    ]) {
      g.fillStyle = '#dcebf4';
      g.fillRect(x, y, w, y > 1460 ? 60 : y > 1000 ? 100 : 56);
    }
    small(g, d, '#1b2f52', { bottom: 1494 });
  };
  draw.finger = lp => finger(write(lp) * written.long);
  draw.palm = lp => palmAt(120 * palm(lp));
  draw.tell = t => ({ finger: write(t) > 0 && write(t) < 1 ? draw.finger(t) : null, palm: palm(t) });
  return draw;
}
