// Small characters and weather that only appear in the films. Each one is drawn round its own 0, 0.
import { W, TAU, sin, cos, min, hypot, atan2, sqrt, random, oval } from './kit.js';

export const line = (g, w, ...P) => {
  g.lineWidth = w;
  g.beginPath();
  P.forEach(([x, y], i) => g[i ? 'lineTo' : 'moveTo'](x, y));
  g.stroke();
};
export const place = (g, x, y, a, k, draw) => {
  g.save();
  g.translate(x, y);
  g.rotate(a);
  g.scale(k, k);
  g.lineCap = g.lineJoin = 'round';
  draw(g);
  g.restore();
};

/* ---- a small blue bird. wings: 0 to 1 while it flies, nothing while it sits */
export const songbird = (g, wings) => {
  g.fillStyle = '#14265a';
  g.beginPath();
  g.moveTo(-40, 4);
  g.quadraticCurveTo(-14, -2, -8, -12);
  g.quadraticCurveTo(-2, -32, 16, -34);
  g.quadraticCurveTo(30, -34, 31, -24);
  g.lineTo(42, -20);
  g.lineTo(31, -16);
  g.quadraticCurveTo(28, 8, 0, 10);
  g.quadraticCurveTo(-20, 11, -40, 4);
  g.fill();
  g.fillStyle = '#2a4390';
  g.beginPath();
  if (wings === undefined) {
    g.strokeStyle = '#14265a';
    line(g, 3, [2, 9], [2, 20]);
    line(g, 3, [9, 8], [9, 20]);
    g.beginPath();
    g.moveTo(12, -12);
    g.quadraticCurveTo(-4, -16, -26, 3);
    g.quadraticCurveTo(0, 8, 12, -12);
  } else {
    g.moveTo(14, -12);
    g.quadraticCurveTo(-4, -20 - 52 * wings, -34, -18 - 66 * wings);
    g.quadraticCurveTo(-22, -4 - 20 * wings, -8, 0);
  }
  g.fill();
  g.fillStyle = '#fff4dc';
  g.beginPath();
  oval(g, 21, -25, 3.2);
  g.fill();
};

/* ---- a red glove: one finger to write with, or the flat hand to wipe with. The fingertip, or the palm, is at 0, 0 */
export const glove = (g, flat) => {
  const red = '#e2352e',
    deep = '#b3201f';
  const arm = (x, y) => {
    g.fillStyle = '#1b2f52';
    g.beginPath();
    g.moveTo(x - 62, y + 40);
    g.lineTo(x + 62, y + 40);
    g.lineTo(x + 120, y + 1500);
    g.lineTo(x - 90, y + 1500);
    g.fill();
    g.fillStyle = '#fff1dc';
    g.beginPath();
    g.roundRect(x - 70, y, 140, 58, 20);
    g.fill();
    g.strokeStyle = '#e6cfae';
    for (let i = -2; i <= 2; i++) line(g, 5, [x + i * 25, y + 12], [x + i * 25, y + 46]);
  };
  g.strokeStyle = g.fillStyle = red;
  if (flat) {
    arm(6, 104);
    g.strokeStyle = red;
    for (const [x, y, u, v] of [
      [-44, 10, -66, -72],
      [-15, 0, -24, -100],
      [16, 0, 20, -100],
      [44, 12, 62, -74],
    ])
      line(g, 37, [x, y], [u, v]);
    g.fillStyle = red;
    g.beginPath();
    g.roundRect(-64, -24, 128, 138, 52);
    g.fill();
    line(g, 40, [-40, 62], [-104, 12]);
  } else {
    arm(44, 262);
    g.strokeStyle = g.fillStyle = red;
    g.beginPath();
    g.roundRect(-26, 118, 146, 156, 50);
    g.fill();
    line(g, 50, [0, 25], [0, 160]);
    for (const x of [46, 78, 106]) line(g, 40, [x, 142 + (x - 46) * 0.18], [x, 196]);
    g.strokeStyle = deep;
    for (const x of [26, 62, 93]) line(g, 5, [x, 132 + (x - 26) * 0.2], [x, 196]);
    line(g, 46, [-14, 232], [34, 206]);
  }
};

/* ---- an oystercatcher. feet: where its two feet are, measured from the point on the ground under its body */
export const oystercatcher = (g, feet, bob) => {
  const hip = [-4, -96 + bob],
    shin = 54,
    foot = 60;
  feet.forEach(([x, y, lift], i) => {
    g.strokeStyle = i ? '#e2503f' : '#c23a30';
    const dx = x - hip[0],
      dy = y - lift - hip[1],
      d = min(hypot(dx, dy), shin + foot - 0.5),
      turn = Math.acos((shin * shin + d * d - foot * foot) / (2 * shin * d)),
      a = atan2(dy, dx) + turn; // a bird's ankle bends backwards
    line(g, 7, hip, [hip[0] + shin * cos(a), hip[1] + shin * sin(a)], [x, y - lift]);
    const tip = lift > 4 ? 0.9 : 0;
    for (const b of [-0.35, 0.12, 0.5])
      line(g, 5, [x, y - lift], [x + 25 * cos(b + tip), y - lift + 13 * sin(b + tip)]);
  });
  g.translate(0, bob);
  g.fillStyle = '#fff8ea';
  g.beginPath();
  oval(g, -6, -132, 98, 46, -0.1);
  g.fill();
  g.fillStyle = '#2a1410';
  g.beginPath();
  g.moveTo(86, -146);
  g.bezierCurveTo(112, -160, 132, -180, 134, -204);
  g.bezierCurveTo(134, -232, 84, -236, 78, -204);
  g.bezierCurveTo(74, -184, 40, -180, 6, -178);
  g.bezierCurveTo(-60, -172, -104, -146, -142, -116);
  g.bezierCurveTo(-90, -122, -40, -126, 4, -132);
  g.bezierCurveTo(40, -136, 64, -140, 86, -146);
  g.fill();
  g.fillStyle = '#ff5a2a';
  g.beginPath();
  g.moveTo(130, -214);
  g.lineTo(226, -190);
  g.lineTo(222, -184);
  g.lineTo(131, -198);
  g.fill();
  g.beginPath();
  oval(g, 112, -211, 7);
  g.fill();
  g.fillStyle = '#2a1410';
  g.beginPath();
  oval(g, 112, -211, 3.4);
  g.fill();
};

/* ---- a snail, going right. Its foot is on 0, 0 */
export const snail = (g, t) => {
  const s = 4 * sin(t * 5);
  g.fillStyle = '#fff1cf';
  g.beginPath();
  g.moveTo(-92 - s, 0);
  g.quadraticCurveTo(-40, -20, 20, -22);
  g.quadraticCurveTo(62, -24, 70, -62);
  g.quadraticCurveTo(88, -84, 104, -62);
  g.quadraticCurveTo(112, -20, 84 + s, 0);
  g.fill();
  g.strokeStyle = '#fff1cf';
  line(g, 6, [80, -66], [84 + s, -106]);
  line(g, 6, [98, -66], [112 + s, -100]);
  g.beginPath();
  oval(g, 84 + s, -108, 7);
  oval(g, 112 + s, -102, 7);
  g.fill();
  g.fillStyle = '#7a2f6b';
  g.beginPath();
  oval(g, -8, -62, 54, 52);
  g.fill();
  g.strokeStyle = '#f7b6d3';
  g.lineWidth = 8;
  g.beginPath();
  for (let i = 0; i <= 60; i++) {
    const a = 0.9 + i * 0.235,
      r = 45 * (1 - i / 64);
    g[i ? 'lineTo' : 'moveTo'](-8 + r * cos(a), -62 + r * sin(a));
  }
  g.stroke();
};

/* ---- weather, in front of everything */
const r = random(11),
  drops = Array.from({ length: 170 }, () => [r(), r(), 0.6 + r() * 0.8]),
  flakes = Array.from({ length: 90 }, () => [r(), r(), r() ** 2, r() * TAU]);

export const rain = (g, t, colour, top = -300, tall = 2200) => {
  g.strokeStyle = colour;
  g.lineCap = 'round';
  for (const [x, y, k] of drops) {
    const v = ((y + (t * 2300 * k) / tall) % 1) * (tall + 300) - 200;
    line(g, 2.2 + 2.2 * k, [x * (W + 300) - v * 0.1, top + v], [x * (W + 300) - v * 0.1 + 11 * k, top + v - 105 * k]);
  }
};
export const snow = (g, t, top = -300, tall = 2200) => {
  g.fillStyle = '#ffffff';
  for (const [x, y, k, a] of flakes) {
    g.beginPath();
    oval(
      g,
      ((x + 0.012 * sin(t * 0.9 + a) + t * 0.006) % 1) * W,
      top + ((y + (t * (80 + 190 * k)) / tall) % 1) * tall,
      3 + 7 * k,
    );
    g.fill();
  }
};
export const crystal = (g, size) => {
  for (let i = 0; i < 6; i++) {
    const a = (i * TAU) / 6,
      at = (u, v) => [size * (u * cos(a) - v * sin(a)), size * (u * sin(a) + v * cos(a))];
    line(g, size * 0.11, [0, 0], at(1, 0));
    for (const u of [0.42, 0.7]) line(g, size * 0.09, at(u + 0.2, 0.22), at(u, 0), at(u + 0.2, -0.22));
  }
};
