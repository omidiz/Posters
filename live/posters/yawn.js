// Yawn: thirty-nine people in a meeting. One yawn starts at the back and everyone catches it from whoever sits nearby.
import {
  W,
  H,
  TAU,
  PI,
  sin,
  cos,
  min,
  max,
  hypot,
  floor,
  clamp,
  mix,
  ease,
  oval,
  font,
  fit,
  small,
  rise,
  shade,
} from '../kit.js';

const INK = '#3a1030',
  TABLE = 1404,
  LONG = 2.9; // LONG: seconds one yawn takes
const SKIN = ['#ffd6b5', '#f0b484', '#d48d57', '#a5653a', '#7a4728', '#54301f'],
  HAIR = ['#3a1030', '#2a1420', '#7a2f1d', '#d1581d', '#f3b53a', '#efe2d2', '#8d7f92'];
const CLOTHES = ['#ff6a2b', '#ffcd35', '#0f8f8c', '#fff1dc', '#e2343c', '#5d3fc0', '#2b6fe0', '#12805a'];
const open = s => (s <= 0 || s >= LONG ? 0 : min(ease(s / 0.85), ease((LONG - s) / 0.8)));
const sleepy = s => (s <= 1 || s > 11 ? 0 : min(1, (11 - s) / 3));

/* ---- hair, in head-widths: what goes behind the head, and what goes over it */
const cap = (g, w, h, line) => {
  g.beginPath();
  g.ellipse(0, -0.02, w + 0.07, h + 0.1, 0, PI + 0.24, TAU - 0.24);
  line(g, w);
  g.closePath();
  g.fill();
};
const fringe = (g, w) => {
    g.lineTo(w * 0.9, -0.36);
    g.quadraticCurveTo(0, -0.5, -w * 0.9, -0.36);
  },
  crop = (g, w) => g.bezierCurveTo(w * 0.8, -0.66, -w * 0.8, -0.66, -w, -0.26);
const parted = (g, w) => {
    g.quadraticCurveTo(w * 0.7, -0.5, -0.3, -0.86);
    g.quadraticCurveTo(-w * 0.8, -0.7, -w, -0.24);
  },
  blob = (g, ...a) => {
    g.beginPath();
    oval(g, ...a);
    g.fill();
  };
const fall = (g, w, h, end, flare) => {
  g.beginPath();
  g.ellipse(0, -0.06, w + 0.2, h + 0.16, 0, PI, TAU);
  g.lineTo(w + flare, end);
  g.quadraticCurveTo(0, end + 0.3, -w - flare, end);
  g.closePath();
  g.fill();
};
const STYLES = [
  { over: (g, w, h) => cap(g, w, h, crop) },
  { over: (g, w, h) => cap(g, w, h, parted) },
  { back: (g, w, h) => fall(g, w, h, 1.75, 0.3), over: (g, w, h) => cap(g, w, h, parted) },
  { back: (g, w, h) => fall(g, w, h, 0.8, 0.3), over: (g, w, h) => cap(g, w, h, fringe) },
  {
    back: g => {
      for (let i = 0; i < 13; i++)
        blob(g, 1.06 * cos(PI + ((i - 0.5) * PI) / 11), -0.42 + 1.02 * sin(PI + ((i - 0.5) * PI) / 11), 0.44);
      blob(g, 0, -0.5, 1.1);
    },
    over: (g, w, h) => cap(g, w, h, crop),
  },
  { back: (g, w, h) => blob(g, 0, -h - 0.34, 0.46), over: (g, w, h) => cap(g, w, h, crop) },
  {
    back: (g, w) => {
      for (const s of [-1, 1]) blob(g, s * (w + 0.28), 0.1, 0.36, 0.46);
    },
    over: (g, w, h) => cap(g, w, h, fringe),
  },
  {
    over: (g, w) => {
      for (const s of [-1, 1]) blob(g, s * (w + 0.03), -0.12, 0.17, 0.34);
    },
  },
  {
    over: (g, w, h) => {
      cap(g, w, h, crop);
      g.beginPath();
      g.moveTo(-w * 0.9, -0.62);
      g.quadraticCurveTo(-w, -h - 0.55, 0.2, -h - 0.46);
      g.quadraticCurveTo(w * 1.25, -h - 0.4, w * 0.9, -0.56);
      g.quadraticCurveTo(0.2, -h + 0.22, -w * 0.9, -0.62);
      g.fill();
    },
  },
  {
    scarf: true,
    back: (g, w, h) => {
      fall(g, w, h, 1.5, 0.26);
    },
    over: (g, w, h, o) => {
      g.beginPath();
      oval(g, 0, 0.02, w + 0.2, h + 0.22);
      g.moveTo(w * 0.82, 0.1);
      g.ellipse(0, 0.1, w * 0.82, h * 0.82 + 0.3 * o, 0, 0, TAU, true);
      g.fill();
    },
  },
  {
    hat: true,
    over: (g, w, h) => {
      g.beginPath();
      g.ellipse(0, -0.4, w + 0.13, h - 0.1, 0, PI, TAU);
      g.fill();
      g.save();
      g.globalCompositeOperation = 'source-over';
      g.fillStyle = INK;
      g.beginPath();
      g.roundRect(-w - 0.17, -0.62, 2 * w + 0.34, 0.3, 0.12);
      g.fill();
      g.restore();
    },
  },
];

function person(g, p, t, look) {
  const still = look.still;
  const s = t - p.at,
    o = open(s),
    d = sleepy(s),
    { w, h, skin, hair, top } = p,
    dim = shade(skin, INK, 0.24),
    jaw = h + 0.36 * o,
    y = 0.54 + 0.13 * o;
  g.save();
  g.translate(p.x, p.y - p.r * 0.1 * o);
  g.scale(p.r, p.r);
  g.fillStyle = hair;
  p.style.back?.(g, w, h);
  g.fillStyle = top;
  g.beginPath();
  const foot = (TABLE - p.y) / p.r + 0.3;
  g.moveTo(-1.62, foot);
  g.lineTo(-1.56, 2.2);
  g.quadraticCurveTo(-1.5, 1.62, -0.5, 1.42);
  g.lineTo(0.5, 1.42);
  g.quadraticCurveTo(1.5, 1.62, 1.56, 2.2);
  g.lineTo(1.62, foot);
  g.fill();
  if (p.stripes) {
    g.save();
    g.clip();
    g.fillStyle = p.second;
    for (let y = 1.85; y < foot; y += 0.44) g.fillRect(-2, y, 4, 0.2);
    g.restore();
  }
  g.fillStyle = p.scarf ? hair : dim;
  g.beginPath();
  g.moveTo(-0.36, 0.6);
  g.lineTo(-0.36, 1.42);
  g.quadraticCurveTo(0, p.boss ? 2.4 : 1.95, 0.36, 1.42);
  g.lineTo(0.36, 0.6);
  g.fill();
  if (p.scarf) {
    blob(g, 0, 1.3, w + 0.3, 0.66);
    g.strokeStyle = shade(hair, INK, 0.3);
    g.lineWidth = 0.06;
    g.beginPath();
    g.moveTo(-w * 0.7, 1.02);
    g.quadraticCurveTo(0.1, 1.5, w + 0.12, 1.5);
    g.moveTo(-w * 0.4, 1.3);
    g.quadraticCurveTo(0.2, 1.66, w * 0.8, 1.74);
    g.stroke();
  }
  if (p.boss) {
    // shirt, tie and lapels
    g.fillStyle = '#fff8ee';
    g.beginPath();
    g.moveTo(-0.5, 1.36);
    g.lineTo(0, 1.84);
    g.lineTo(0.5, 1.36);
    g.lineTo(0.62, 4);
    g.lineTo(-0.62, 4);
    g.fill();
    g.fillStyle = dim;
    g.beginPath();
    g.moveTo(-0.36, 1.2);
    g.lineTo(-0.36, 1.48);
    g.lineTo(0, 1.84);
    g.lineTo(0.36, 1.48);
    g.lineTo(0.36, 1.2);
    g.fill();
    g.fillStyle = '#e2343c';
    g.beginPath();
    g.moveTo(-0.15, 1.8);
    g.lineTo(0.15, 1.8);
    g.lineTo(0.11, 2.02);
    g.lineTo(0.24, 3.4);
    g.lineTo(-0.24, 3.4);
    g.lineTo(-0.11, 2.02);
    g.fill();
    g.fillStyle = shade(top, INK, 0.35);
    for (const k of [-1, 1]) {
      g.beginPath();
      g.moveTo(k * 0.5, 1.38);
      g.lineTo(k * 0.96, 1.6);
      g.lineTo(k * 0.86, 2.1);
      g.lineTo(k * 0.22, 3.3);
      g.fill();
    }
  }
  g.rotate(p.tilt * (1 - o) - 0.05 * o * p.side);
  g.fillStyle = skin;
  for (const k of [-1, 1]) if (!p.scarf) blob(g, k * w, 0.06, 0.17, 0.24);
  g.beginPath();
  g.ellipse(0, 0, w, h, 0, PI, TAU);
  g.ellipse(0, 0, w, jaw, 0, 0, PI);
  g.fill();
  g.fillStyle = 'rgba(255,72,96,.26)';
  for (const k of [-1, 1]) blob(g, k * w * 0.62, 0.34, 0.17, 0.13);
  if (p.beard) {
    g.fillStyle = hair;
    g.beginPath();
    g.ellipse(0, 0, w + 0.02, jaw + 0.05, 0, -0.06, PI + 0.06);
    g.bezierCurveTo(-w * 0.5, 0.42, -0.3, 0.2, 0, 0.26);
    g.bezierCurveTo(0.3, 0.2, w * 0.5, 0.42, w, -0.06);
    g.fill();
  }

  g.fillStyle = '#4a0d26';
  g.strokeStyle = p.beard && hair === INK ? '#f6c9b0' : '#4a0d26';
  g.lineCap = g.lineJoin = 'round';
  g.lineWidth = 0.075; // mouth
  if (o > 0.02) {
    g.beginPath();
    g.ellipse(0, y, mix(0.16, 0.37, o), mix(0.03, 0.46, o), 0, 0, TAU);
    g.fill();
    g.save();
    g.clip();
    g.fillStyle = '#ff6a7c';
    blob(g, 0, y + 0.46 * o, 0.3, 0.26 * o);
    g.fillStyle = '#fff8ee';
    g.fillRect(-0.26, y - 0.48 * o, 0.52, 0.15 * o);
    g.restore();
  } else {
    g.beginPath();
    g.moveTo(-0.2, 0.56 + 0.05 * p.mood);
    g.quadraticCurveTo(0, 0.56 - 0.1 * p.mood, 0.2, 0.56 + 0.03 * p.side);
    g.stroke();
  }
  g.strokeStyle = dim;
  g.beginPath();
  g.moveTo(0.02, 0.02 - 0.05 * o);
  g.quadraticCurveTo(0.16 * p.side, 0.25 - 0.05 * o, -0.02, 0.26 - 0.05 * o);
  g.stroke();

  const ex = w * 0.42,
    ey = -0.12 - 0.03 * o,
    close = max(o * 1.6, d * 0.56, still ? 0 : p.blink(t)),
    a = Math.atan2(look.y - p.y, look.x - p.x),
    far = look.on ? min(1, hypot(look.x - p.x, look.y - p.y) / 120) : 0; // eyes
  const px = look.on ? 0.09 * cos(a) * far : p.gaze[0],
    py = look.on ? 0.09 * sin(a) * far : p.gaze[1];
  for (const k of [-1, 1]) {
    g.strokeStyle = INK;
    g.lineWidth = 0.075;
    if (close > 0.9) {
      g.beginPath();
      g.moveTo(k * ex - 0.17, ey + 0.02 - k * 0.03 * o);
      g.quadraticCurveTo(k * ex, ey + 0.15, k * ex + 0.17, ey + 0.02 + k * 0.03 * o);
      g.stroke();
    } else {
      g.fillStyle = '#fffaf2';
      g.beginPath();
      g.ellipse(k * ex, ey, 0.19, 0.21, 0, 0, TAU);
      g.fill();
      g.save();
      g.clip();
      g.fillStyle = INK;
      blob(g, k * ex + px, ey + py + 0.05 * d, 0.1);
      g.fillStyle = shade(skin, INK, 0.12);
      g.fillRect(k * ex - 0.25, ey - 0.25, 0.5, 0.46 * close);
      g.restore();
      if (close > 0.1) {
        g.beginPath();
        g.moveTo(k * ex - 0.2, ey - 0.21 + 0.44 * close);
        g.lineTo(k * ex + 0.2, ey - 0.21 + 0.44 * close);
        g.stroke();
      }
    }
    g.strokeStyle = p.scarf || p.hat || p.bald ? INK : hair === '#efe2d2' ? '#b9a594' : hair;
    g.lineWidth = p.boss ? 0.13 : 0.085;
    const by = ey - 0.33 - 0.13 * o + 0.05 * d;
    g.beginPath();
    g.moveTo(k * (ex - 0.17), by + (p.boss ? 0.07 * (1 - o) : 0));
    g.quadraticCurveTo(k * ex, by - 0.07, k * (ex + 0.19), by + 0.05);
    g.stroke();
    if (s > 1.9 && s < 4.6) {
      g.fillStyle = '#e8fbff';
      const q = (s - 1.9) / 2.7;
      blob(g, k * (ex + 0.2), ey + 0.12 + 0.34 * q, 0.05 * min(1, 4 * (1 - q)), 0.075 * min(1, 4 * (1 - q)));
    } // and a tear
  }
  g.fillStyle = hair;
  p.style.over(g, w, h, o);
  if (p.tache) {
    g.fillStyle = hair;
    g.beginPath();
    g.moveTo(0, 0.34 - 0.04 * o);
    g.quadraticCurveTo(0.3, 0.26, 0.42, 0.5);
    g.quadraticCurveTo(0.18, 0.5, 0, 0.42);
    g.quadraticCurveTo(-0.18, 0.5, -0.42, 0.5);
    g.quadraticCurveTo(-0.3, 0.26, 0, 0.34 - 0.04 * o);
    g.fill();
  }
  if (p.glasses) {
    g.strokeStyle = p.glasses;
    g.lineWidth = 0.07;
    g.beginPath();
    oval(g, -ex, ey, 0.29);
    oval(g, ex, ey, 0.29);
    g.moveTo(-ex + 0.29, ey);
    g.lineTo(ex - 0.29, ey);
    g.stroke();
  }
  if (p.cover && o > 0.01) {
    // the polite ones
    const u = ease(o * 1.3);
    g.translate(p.side * 0.2, 0.86 + 1.9 * (1 - u));
    g.rotate(-0.24 * p.side);
    g.fillStyle = top;
    g.beginPath();
    g.roundRect(-0.3, 0.42, 0.6, 2.6, 0.2);
    g.fill();
    g.fillStyle = shade(skin, INK, 0.1);
    g.beginPath();
    g.roundRect(-0.35, -0.26, 0.7, 0.86, 0.28);
    g.fill();
    g.strokeStyle = g.fillStyle;
    g.lineWidth = 0.17;
    g.beginPath();
    for (let i = 0; i < 4; i++) {
      g.moveTo(-0.26 + i * 0.175, -0.1);
      g.lineTo(-0.27 + i * 0.18, -0.46 + 0.07 * Math.abs(i - 1.4));
    }
    g.moveTo(-p.side * 0.3, 0.25);
    g.lineTo(-p.side * 0.52, -0.02);
    g.stroke();
    g.strokeStyle = dim;
    g.lineWidth = 0.035;
    g.beginPath();
    for (let i = 1; i < 4; i++) {
      g.moveTo(-0.35 + i * 0.175, 0.06);
      g.lineTo(-0.355 + i * 0.178, -0.36);
    }
    g.stroke();
  }
  g.restore();
}

export default function yawn({ rnd, d, bleed = 0, stage = {} }) {
  const pick = a => a[(rnd() * a.length) | 0],
    P = [],
    rows = [
      [10, 596, 41, 113],
      [9, 720, 47, 126],
      [8, 858, 54, 142],
      [7, 1012, 62, 162],
    ],
    bag = [];
  let last = -1;
  const make = (x, y, r, row) => {
    if (!bag.length) for (let i = 0; i < STYLES.length; i++) bag.splice((rnd() * (bag.length + 1)) | 0, 0, i);
    let k = bag.pop();
    if (k === last) {
      bag.unshift(k);
      k = bag.pop();
    }
    last = k;
    const around = P.filter(q => hypot(q.x - x, (q.y - y) * 0.8) < r * 3.6).flatMap(q => [q.top, q.second]),
      free = CLOTHES.filter(c => !around.includes(c)),
      fresh = free.length ? free : CLOTHES;
    const style = STYLES[k],
      scarf = !!style.scarf,
      hat = !!style.hat,
      skin = pick(SKIN),
      top = pick(fresh),
      b = rnd() * 7,
      others = CLOTHES.filter(c => c !== top && !around.slice(-6).includes(c) && !(scarf && c === '#ffcd35'));
    const hair =
        scarf || hat
          ? pick(others.length ? others : ['#1c8a9c'])
          : SKIN.indexOf(skin) > 2
            ? pick([HAIR[0], HAIR[1], HAIR[1], HAIR[6]])
            : pick(HAIR),
      face = !scarf && k < 9 && k !== 2 && k !== 3 && k !== 6 && rnd();
    P.push({
      x,
      y,
      r,
      row,
      style,
      scarf,
      hat,
      bald: k === 7,
      skin,
      hair,
      top,
      ...(rnd() < 0.28 ? { stripes: true, second: pick(['#fff1dc', INK, '#ffcd35'].filter(c => c !== top)) } : {}),
      w: 0.84 + 0.14 * rnd(),
      h: 1.08 + 0.12 * rnd(),
      tilt: (rnd() - 0.5) * 0.2,
      side: rnd() < 0.5 ? -1 : 1,
      mood: rnd() * 2 - 0.7,
      gaze: [(rnd() - 0.5) * 0.16, (rnd() - 0.4) * 0.12],
      cover: rnd() < 0.3,
      glasses: rnd() < 0.26 && pick([INK, '#e2343c', '#fff1dc']),
      beard: face > 0.78,
      tache: face > 0.62 && face < 0.78,
      lag: rnd(),
      at: -99,
      blink: t => ((t * 0.31 + b) % 1.9 < 0.045 ? 1 : 0),
    });
  };
  rows.forEach(([n, y, r, gap], row) => {
    for (let i = 0; i < n; i++)
      make(W / 2 + (i - (n - 1) / 2) * gap + (rnd() - 0.5) * 12, y + (rnd() - 0.5) * 16, r * (0.95 + 0.1 * rnd()), row);
  });
  for (const x of [112, 312, 811, 1011]) make(x, 1190 + (rnd() - 0.5) * 14, 71, 4);
  Object.assign((make(W / 2, 1168, 92, 5), P.at(-1)), {
    boss: true,
    style: STYLES[1],
    scarf: false,
    hat: false,
    bald: false,
    skin: SKIN[1],
    hair: HAIR[6],
    top: '#2f45b8',
    stripes: false,
    w: 0.92,
    h: 1.14,
    tilt: 0,
    mood: 1.3,
    gaze: [0.1, -0.02],
    cover: false,
    glasses: false,
    beard: false,
    tache: true,
    blink: () => 0,
  });

  const boss = P.at(-1),
    word = 'Yaaawn';
  let begun = -99,
    size = 0,
    rest = 0,
    spots = [];
  const { starts } = stage; // in a film: [when, who, how slowly it travels]
  const spread = (from, t, slow = 1) => {
    // everyone not already yawning catches it, sooner if they are closer
    begun = t;
    let end = 0;
    for (const p of P) {
      const wait = p === from ? 0 : (hypot(p.x - from.x, (p.y - from.y) * 1.5) / 330 + 0.25 + p.lag * 0.9) * slow;
      if (t - p.at > LONG || t < p.at) {
        p.at = t + wait;
        if (p !== boss) end = max(end, p.at);
      }
    }
    if (from !== boss) boss.at = end + 0.7 * slow;
  };

  const draw = (g, t, p) => {
    if (!size) {
      size = fit(g, word, 'Oi', 1023);
      rest = rise(g, 'Y', 'Oi', size);
      font(g, 'Oi', size);
      spots = [...word].map((c, i) => g.measureText(word.slice(0, i)).width);
    }
    if (starts) {
      for (const s of starts) if (begun < s[0] && t >= s[0]) spread(P[s[1]], t, s[2]);
    } else if (p.tap)
      spread(
        P.reduce((a, b) => (hypot(b.x - p.x, b.y - p.y) < hypot(a.x - p.x, a.y - p.y) ? b : a)),
        t,
      );
    else if (t - begun > 13 || t < begun) spread(P[p.still ? 2 : (rnd() * 10) | 0], t - (p.still ? 3.3 : 0.1));
    g.fillStyle = d.ground;
    g.fillRect(0, -bleed, W, H + 2 * bleed);
    font(g, 'Oi', size);
    g.fillStyle = INK;
    spots.forEach((x, i) => {
      // the word opens wherever people under it are yawning
      const mid = 50 + x + 90;
      let a = 0,
        b = 0;
      for (const q of P) {
        const k = Math.exp(-(((q.x - mid) / 120) ** 2));
        a += k * open(t - q.at);
        b += k;
      }
      const u = clamp((a / b) * 1.9);
      g.save();
      g.translate(50 + x, 516);
      g.scale(1, mix(1.5, 392 / rest, u));
      g.fillText(word[i], 0, 0);
      g.restore();
    });
    for (const q of P) person(g, q, t, p);

    g.fillStyle = INK;
    g.fillRect(0, TABLE, W, H);
    g.fillStyle = '#5b2149';
    g.fillRect(0, TABLE, W, 12);
    small(g, d, INK, { bottom: 9999 });
    small(g, d, '#ffd3e2', { top: bleed ? 9999 : -99, bottom: 1500 });
  };
  draw.tell = t => P.flatMap((p, i) => (p.at > t - 1 / 30 && p.at <= t ? [[i, p.x, p.row, p.lag]] : [])); // for the sound of a film
  return draw;
}
