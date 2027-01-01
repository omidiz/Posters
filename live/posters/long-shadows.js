// Long shadows: a square seen from straight above
import { W, H, TAU, sin, cos, min, hypot, atan2, clamp, sheet, fit, put, small } from '../kit.js';

const sweep = (c, tmp, dx, dy, L) => {
  // smear a shape along (dx,dy) by repeated doubling
  let a = c,
    b = tmp;
  for (let s = 1; s < L; s *= 2) {
    const x = b.getContext('2d');
    x.setTransform(1, 0, 0, 1, 0, 0);
    x.globalCompositeOperation = 'copy';
    x.drawImage(a, 0, 0);
    x.globalCompositeOperation = 'source-over';
    const k = min(s, L - s);
    x.drawImage(a, dx * k, dy * k);
    [a, b] = [b, a];
  }
  return a;
};
function shadowType({ w, h, S, lines, ink, face }) {
  const mk = () => sheet(w * S, h * S),
    base = mk(),
    bg = base.getContext('2d');
  bg.scale(S, S);
  bg.fillStyle = ink;
  for (const l of lines) put(bg, ...l);
  const a = mk(),
    b = mk(),
    top = mk(),
    tg = top.getContext('2d');
  tg.scale(S, S);
  tg.fillStyle = face;
  for (const l of lines) put(tg, ...l);
  return (g, ang, L) => {
    const dx = cos(ang),
      dy = sin(ang);
    const x = a.getContext('2d');
    x.globalCompositeOperation = 'copy';
    x.drawImage(base, 0, 0);
    const r = sweep(a, b, dx, dy, L * S),
      y = r.getContext('2d');
    y.globalCompositeOperation = 'source-over';
    for (let i = 0; i < 3; i++) y.drawImage(r, 0, 0);
    y.globalCompositeOperation = 'source-in';
    y.fillStyle = ink;
    y.fillRect(0, 0, r.width, r.height);
    g.drawImage(r, 0, 0, w, h);
    return () => g.drawImage(top, 0, 0, w, h);
  };
}
const walker = (g, k, ph, kind) => {
  // a side-on silhouette, feet at 0,0, head up
  const L = (x0, y0, x1, y1, x2, y2, w) => {
      g.lineWidth = w;
      g.beginPath();
      g.moveTo(x0, y0);
      g.lineTo(x1, y1);
      g.lineTo(x2, y2);
      g.stroke();
    },
    s = sin(ph);
  g.save();
  g.scale(k, k);
  g.lineCap = g.lineJoin = 'round';
  if (kind === 'dog') {
    for (const [x, q] of [
      [-26, 0],
      [-20, 2.6],
      [22, 1.5],
      [28, 4],
    ]) {
      const u = sin(ph * 1.7 + q) * 9;
      L(x, -30, x + u * 0.4, -15, x + u, 0, 6);
    }
    g.lineWidth = 21;
    g.beginPath();
    g.moveTo(-22, -38);
    g.lineTo(22, -39);
    g.stroke();
    L(24, -42, 34, -56, 48, -56, 13);
    L(-30, -42, -44, -54, -48 + 4 * sin(ph * 4), -68, 5);
    g.beginPath();
    g.moveTo(28, -60);
    g.lineTo(26, -74);
    g.lineTo(38, -62);
    g.fill();
  } else {
    L(0, -92, 13 * s + 5, -48, 24 * s, 0, 15);
    L(0, -92, -13 * s + 5, -48, -24 * s, 0, 15);
    g.lineWidth = 31;
    g.beginPath();
    g.moveTo(0, -100);
    g.lineTo(2, -138);
    g.stroke();
    L(1, -145, -15 * s, -118, -22 * s + 9, -92, 10);
    L(1, -140, 3, -158, 4, -170, 12);
    g.beginPath();
    g.arc(4, -176, 16, 0, TAU);
    g.fill();
    if (kind === 'hat') {
      g.fillRect(-20, -189, 48, 6);
      g.fillRect(-9, -207, 26, 20);
    } else if (kind === 'coat') {
      g.beginPath();
      g.moveTo(-15, -150);
      g.lineTo(18, -150);
      g.lineTo(30, -58);
      g.lineTo(-28, -58);
      g.fill();
    }
    if (kind === 'brolly') {
      L(1, -145, 22, -140, 24, -165, 10);
      L(24, -165, 24, -200, 24, -228, 5);
      g.beginPath();
      g.moveTo(-50, -205);
      g.quadraticCurveTo(-38, -262, 24, -264);
      g.quadraticCurveTo(86, -262, 98, -205);
      g.quadraticCurveTo(80, -218, 61, -205);
      g.quadraticCurveTo(42, -218, 24, -205);
      g.quadraticCurveTo(6, -218, -13, -205);
      g.quadraticCurveTo(-32, -218, -50, -205);
      g.fill();
    }
  }
  g.restore();
};
export default function shadows({ d, S, g: g0, bleed = 0, stage = {} }) {
  const a = fit(g0, 'Long', 'Syne', 1023),
    b = fit(g0, 'shadows', 'Syne', 1023),
    type = shadowType({
      w: W,
      h: H,
      S,
      lines: [
        ['Long', 'Syne', a, 50, 340],
        ['shadows', 'Syne', b, 50, 548],
      ],
      ink: '#5b46c9',
      face: '#ff5426',
    });
  const who = [
    ['hat', 150, 915, 19, '#ff5426'],
    ['coat', 720, 900, -15, '#1f8f6b'],
    ['dog', 640, 925, -15, '#7a4a2b'],
    ['brolly', 905, 1115, 17, '#f2b807'],
    ['', 420, 890, -21, '#1f8f6b'],
    ['dog', 560, 1215, 26, '#2b2640'],
    ['coat', 130, 1185, 16, '#f2b807'],
    ['', 985, 850, 14, '#ff5426'],
    ['hat', 335, 1130, -17, '#1f8f6b'],
  ];
  // which way the shadows fall, and how long the one of a tall letter is
  const pointed = (t, p) =>
      p.on
        ? [atan2(H * 0.42 - p.y, W / 2 - p.x), clamp(hypot(H * 0.42 - p.y, W / 2 - p.x) * 0.8, 60, 700)]
        : [1.0 + 0.3 * sin(t * 0.22), 300],
    { sun = pointed } = stage;
  return (g, t, p) => {
    const [ang, L] = sun(t, p);
    g.fillStyle = '#ece6f7';
    g.fillRect(0, -bleed, W, H + 2 * bleed);
    g.save();
    g.beginPath();
    g.rect(0, 112, W, H);
    g.clip();
    const top = type(g, ang, L);
    g.restore();
    g.fillStyle = g.strokeStyle = '#5b46c9';
    const P = who.map(([k, x, y, v, c], i) => [
        k,
        ((((x + v * t * 1.6 + 200) % (W + 400)) + W + 400) % (W + 400)) - 200,
        y + 12 * sin(t * 0.3 + i),
        v,
        c,
      ]),
      len = clamp(L / 240, 0.4, 2.4);
    P.forEach(([k, x, y, v], i) => {
      g.save();
      g.translate(x, y);
      g.rotate(ang + Math.PI / 2);
      g.scale(v * cos(ang + Math.PI / 2) > 0 ? 1 : -1, 1);
      walker(g, len, t * 4.4 + i * 1.7, k);
      g.restore();
    });
    top();
    P.forEach(([k, x, y, v, c], i) => {
      g.save();
      g.translate(x, y);
      if (v < 0) g.scale(-1, 1);
      g.fillStyle = c;
      g.beginPath();
      if (k === 'dog') {
        g.ellipse(-3, 0, 25, 9, 0, 0, TAU);
        g.fill();
        g.beginPath();
        g.ellipse(24, 0, 11, 8, 0, 0, TAU);
        g.fill();
      } else if (k === 'brolly') {
        for (let j = 0; j < 8; j++) {
          g.fillStyle = j % 2 ? '#fff4c9' : c;
          g.beginPath();
          g.moveTo(0, 0);
          g.arc(0, 0, 45, (j * TAU) / 8, ((j + 1) * TAU) / 8);
          g.fill();
        }
      } else {
        const s = 13 * sin(t * 4.4 + i * 1.7);
        g.fillStyle = '#2b2640';
        g.beginPath();
        g.ellipse(s, 9, 11, 6, 0, 0, TAU);
        g.ellipse(-s, -9, 11, 6, 0, 0, TAU);
        g.fill();
        g.fillStyle = c;
        g.beginPath();
        g.ellipse(0, 0, 14, 27, 0, 0, TAU);
        g.fill();
        g.fillStyle = k === 'hat' ? '#2b2640' : '#7a4a2b';
        g.beginPath();
        g.arc(2, 0, k === 'hat' ? 17 : 12.5, 0, TAU);
        g.fill();
        if (k === 'hat') {
          g.fillStyle = '#4b4468';
          g.beginPath();
          g.arc(2, 0, 10, 0, TAU);
          g.fill();
        }
      }
      g.restore();
    });
    small(g, d, '#2b2640');
  };
}
