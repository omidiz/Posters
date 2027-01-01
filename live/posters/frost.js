// Frost: written with a finger on a cold window
import { W, H, TAU, sin, cos, min, max, clamp, ease, noiseFrom, sheet, fit, put, small } from '../kit.js';

export default function frost({ rnd, d, S }) {
  const ice = sheet(W * S, H * S),
    ig = ice.getContext('2d'),
    n = noiseFrom(rnd);
  ig.scale(S, S);
  ig.fillStyle = '#c3d9e8';
  ig.fillRect(0, 0, W, H);
  ig.lineCap = 'round';
  const feather = (x, y, a, L, k) => {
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
          if (l > 4) feather(P[i][0], P[i][1], P[i][2] + s * (0.85 + rnd() * 0.16), l, k + 1);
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
      feather(x, y, rnd() * TAU, len * (0.45 + rnd() * 0.8), 0);
    }
  }
  const wipe = sheet((W / 2) * min(2, S + 0.5), (H / 2) * min(2, S + 0.5)),
    mg = wipe.getContext('2d'),
    tmp = sheet(W * S, H * S),
    tg = tmp.getContext('2d');
  mg.scale(wipe.width / W, wipe.width / W);
  mg.lineCap = 'round';
  const size = fit(mg, 'Frost', 'Finger', 1000),
    drips = [];
  let extra = [];
  put(mg, 'Frost', 'Finger', size, 56, 690);
  const px = mg.getImageData(0, 0, wipe.width, wipe.height).data,
    z = wipe.width / W;
  for (let x = 84; x < 1060; x += 26 + rnd() * 50) {
    let y = 720;
    while (y > 250 && px[(((y * z) | 0) * wipe.width + ((x * z) | 0)) * 4 + 3] < 200) y -= 2;
    if (y > 520) drips.push([x, y, 40 + rnd() ** 2 * 380, rnd()]);
  }
  return (g, t, p) => {
    const lp = p.still ? 9 : t % 17,
      wr = clamp(lp / 2.6),
      back = ease((lp - 14) / 3);
    const glow = g.createRadialGradient(600, 1080, 40, 600, 1000, 1050);
    glow.addColorStop(0, '#ffc44d');
    glow.addColorStop(0.35, '#f5842a');
    glow.addColorStop(1, '#a92c17');
    g.fillStyle = glow;
    g.fillRect(0, 0, W, H);
    g.fillStyle = '#2a0d12';
    const bl = !p.still && t % 4.3 > 4.15;
    g.save();
    g.translate(690, 1165);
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
    const lx = p.on ? clamp((p.x - 690) / 400, -1, 1) * 9 : 5 * sin(t * 0.7),
      ly = p.on ? clamp((p.y - 1165) / 400, -1, 1) * 6 : 0;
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
    mg.clearRect(0, 0, W, H);
    mg.fillStyle = mg.strokeStyle = '#000';
    mg.save();
    mg.beginPath();
    mg.rect(0, 0, 60 + 1040 * wr, H);
    mg.clip();
    put(mg, 'Frost', 'Finger', size, 56, 690);
    mg.strokeStyle = '#000';
    mg.lineWidth = 9;
    mg.lineJoin = 'round';
    mg.strokeText('Frost', 56 + mg.measureText('Frost').actualBoundingBoxLeft, 690);
    mg.restore();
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
    const c = clamp((lp - 2.8) / 1.1);
    if (c > 0) {
      mg.lineWidth = 92;
      mg.beginPath();
      for (let i = 0; i <= 120 * c; i++) {
        const a = -1.9 + (i / 120) * TAU * 3.4,
          r = 14 + i * 1.42;
        mg[i ? 'lineTo' : 'moveTo'](690 + r * cos(a) * 1.05, 1150 + r * sin(a));
      }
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
    tg.drawImage(wipe, 0, 0, tmp.width, tmp.height);
    g.drawImage(tmp, 0, 0, W, H);
    if (back > 0) {
      g.globalAlpha = back;
      g.drawImage(ice, 0, 0, W, H);
      g.globalAlpha = 1;
    }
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
}
