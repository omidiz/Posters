// Ten-second films of the live posters, for phone screens. A film is the poster itself in a taller frame, with a
// camera that moves, a hand that touches things on cue, and some staging for the poster to act out.
import {
  W,
  H,
  TAU,
  PI,
  sin,
  cos,
  exp,
  min,
  max,
  hypot,
  atan2,
  floor,
  clamp,
  mix,
  ease,
  random,
  font,
  fit,
} from './kit.js';
import { posters, loadFont } from './live.js';
import { place, songbird, glove, oystercatcher, snail, rain, snow, crystal } from './props.js';

export const FPS = 30,
  SECONDS = 10,
  WIDE = 1080,
  TALL = 1920;
const UNIT = WIDE / W,
  ABOVE = 170, // room over the poster, where phones put their own buttons; the rest goes underneath
  BLEED = 300; // how far past its top and bottom a poster has to paint
const X = W / 2;
const WHOLE = [W / 2, TALL / UNIT / 2 - ABOVE, 1]; // the camera: where it points, and how close it is

/* ---- a value that changes: [second, value], eased from one to the next */
const line =
  (...keys) =>
  t => {
    let i = 0;
    while (i < keys.length - 2 && t > keys[i + 1][0]) i++;
    const [a, x] = keys[i],
      [b, y] = keys[i + 1];
    return mix(x, y, ease((t - a) / (b - a)));
  };
/* ---- a path through [second, x, y] without corners: gives x, y, heading and speed */
const route = (...keys) => {
  const slope = (j, c) => {
    const p = keys[max(0, j - 1)],
      q = keys[min(keys.length - 1, j + 1)];
    return (q[c] - p[c]) / (q[0] - p[0]);
  };
  const at = (t, c) => {
    let i = 0;
    while (i < keys.length - 2 && t > keys[i + 1][0]) i++;
    const a = keys[i],
      b = keys[i + 1],
      h = b[0] - a[0],
      u = clamp((t - a[0]) / h),
      v = 1 - u;
    return v * v * (a[c] * (1 + 2 * u) + slope(i, c) * h * u) + u * u * (b[c] * (3 - 2 * u) - slope(i + 1, c) * h * v);
  };
  return t => {
    const dx = (at(t + 0.02, 1) - at(t - 0.02, 1)) / 0.04,
      dy = (at(t + 0.02, 2) - at(t - 0.02, 2)) / 0.04;
    return [at(t, 1), at(t, 2), atan2(dy, dx), hypot(dx, dy)];
  };
};
const camera = (keys, t) => {
  let i = 0;
  while (i < keys.length - 2 && t > keys[i + 1][0]) i++;
  const [a, x0, y0, z0] = keys[i],
    [b, x1, y1, z1] = keys[i + 1] ?? [a + 1, x0, y0, z0],
    u = ease((t - a) / (b - a)),
    z = z0 * (z1 / z0) ** u,
    v = z0 === z1 ? u : (1 / z0 - 1 / z) / (1 / z0 - 1 / z1), // so that zooming out does not swerve
    half = W / 2 / z;
  return [clamp(mix(x0, x1, v), half, W - half), mix(y0, y1, v), z];
};
const thud = (t, at, hard, fade = 0.3) => (t < at ? 0 : hard * exp(-(t - at) / fade) * sin((t - at) * 88));

/* ---- the films. cues are for film_sound.py as well, so that what you hear is what you see */
export const films = {
  wind: {
    cues: {
      leaves: 1.55, // the bird
      hats: [
        [1, 3.3, 1400, 760, 2.1], // which, when, how fast, how high up, how it spins
        [2, 4.35, 1500, 300, -2.6],
        [3, 5.1, 1350, 1130, 3.1],
        [0, 6.9, 330, 1420, 1.15],
      ],
    },
    camera: [
      [0, 690, 330, 2.5],
      [1.35, 690, 330, 2.5],
      [3.5, ...WHOLE],
    ],
    words: line([2.9, 0], [3.7, 1]),
    stage: {
      lead: 5,
      gale: line([0, 0.05], [1.2, 0.08], [1.9, 1.25], [3, 0.95], [4.2, 1.5], [6.2, 1.4], [7.8, 0.85], [10, 0.85]),
      hats: t =>
        films.wind.cues.hats.map(([kind, at, speed, y, spin]) => {
          const u = t - at;
          return [kind, -220 + u * speed, y + 60 * sin(u * 3.1) - 25 * sin(u * 7), u * spin * 2];
        }),
    },
    over(g, t) {
      const u = t - this.cues.leaves; // the only one with any sense goes early
      if (u < 0) place(g, 678, 196, 0, 1.05, songbird);
      else if (u < 1.6) {
        const [x, y] = [678 + 420 * u + 260 * u * u, 196 - 420 * u + 40 * sin(u * 9)];
        place(g, x, y, 0, 1.05, g => songbird(g, 0.5 + 0.5 * cos(u * 42)));
      }
    },
  },

  ants: {
    cues: { falls: 0.62, scout: 1.15, march: 2.6 },
    camera: [
      [0, 500, 1090, 1.75],
      [0.9, 500, 1090, 1.75],
      [1.5, 690, 1200, 3.1],
      [2.5, 660, 1180, 3.1],
      [4.5, ...WHOLE],
    ],
    words: line([7.4, 0], [8.1, 1]),
    jolt: t => thud(t, 0.62, 16, 0.14),
    stage: {
      falls: 0.62,
      comes: (kind, [x, y], rnd) => {
        // one to have a look, then the rest: first to the puddle, then the two-way traffic, then the word
        if (kind === 2 && x > 670 && !films.ants.sent) return (films.ants.sent = [905, 1330, 1.15, 1.15]);
        const side = rnd(),
          from =
            side < 0.42
              ? [-40, y + (rnd() - 0.5) * 700]
              : side < 0.84
                ? [W + 40, y + (rnd() - 0.5) * 700]
                : [rnd() * W, rnd() < 0.6 ? H + 130 : -130],
          wait = [3.5, 2.9, 2.5][kind] + rnd() * [1.7, 1.2, 0.9][kind];
        return [...from, wait, 0.5 + hypot(from[0] - x, from[1] - y) / 480];
      },
    },
  },

  'waggle-dance': {
    cues: { moves: [3.7, 6.9] },
    camera: [
      [0, X, 575, 2.15],
      [1.9, X, 575, 2.15],
      [3.5, ...WHOLE],
    ],
    taps: [
      [3.7, 205, 318],
      [6.9, 918, 268],
    ],
    words: line([2.9, 0], [3.6, 1]),
  },

  fireflies: {
    cues: { together: 5.6 },
    camera: [
      [0, 250, 1120, 2.4],
      [1.6, 300, 1060, 2.2],
      [4.4, ...WHOLE],
    ],
    words: line([4, 0], [4.8, 1]),
    stage: {
      period: t => (t < 9.27 ? 1.2 : 10), // and the last flash lasts
      phase: 2.09,
      pull: c => [7 * ease((c - 2.6) / 2.6), 0.6 * (1 - ease((c - 1.5) / 2))],
      wakes: (f, t) => ease((t - (f.free ? f.k * 2 - 0.3 : 0.8 + f.k * 2.4)) / 0.3),
    },
  },

  yawn: {
    cues: {},
    camera: [
      [0, 305, 575, 3],
      [2, 305, 575, 2.9],
      [3.5, ...WHOLE],
      [4.9, ...WHOLE],
      [5.7, W / 2, 1120, 1.75],
      [7, W / 2, 1120, 1.8],
      [7.9, ...WHOLE],
    ],
    words: line([8, 0], [8.6, 1]),
    stage: {
      starts: [
        [0.55, 2, 0.95],
        [7.25, 6, 0.42],
      ],
    },
  },

  eclipse: {
    cues: { dark: [3.3, 7.9] },
    camera: [
      [0, X, 625, 1.75],
      [2.6, X, 625, 1.55],
      [5.2, ...WHOLE],
    ],
    words: line([4.4, 0], [5.2, 1]),
    title: line([3.6, 0], [4.6, 1]),
    stage: { rough: 0.3, passes: line([0, -330], [3.5, -14], [4, -3], [7, 2], [8.1, 8.6], [10, 8.9]) },
    over(g, t, d, { now }) {
      // palms on the far bank of the Nile
      g.fillStyle = '#090408';
      g.beginPath();
      g.moveTo(-5, 1990);
      for (let x = -5; x <= W + 5; x += 8) g.lineTo(x, 1712 - 16 * sin(x * 0.006 + 1) - 7 * sin(x * 0.021));
      g.lineTo(W + 5, 1990);
      g.fill();
      for (const [x, h, k] of PALMS) place(g, x, 1712, 0, k * 0.56, g => palm(g, h, 0.02 * sin(t * 1.3 + x)));
    },
  },

  lichen: {
    cues: {
      slows: 7.2,
      snails: [
        [3, 1],
        [4.7, -1],
      ],
    },
    camera: [
      [0, 330, 560, 2.6],
      [1.2, 340, 560, 2.5],
      [5, ...WHOLE],
    ],
    words: line([1.6, 0], [2.6, 1]),
    foot: line([7.6, 0], [8.3, 1]),
    when: t => {
      const y = 1 + floor(29.99 * years(t));
      return y < 30 ? `Year ${y}` : 'Now, very slowly';
    },
    stage: { grown: t => 0.72 * years(t) ** 1.5 + 0.012 },
    over(g, t) {
      // thirty years in seven seconds, and then the present
      for (const [at, way] of this.cues.snails) {
        const u = (t - at) / 0.55;
        if (u > 0 && u < 1)
          for (let i = 0; i < 4; i++)
            ((g.globalAlpha = 0.25),
              snailAt(
                g,
                way > 0 ? -150 + 1400 * u - 34 * i : 1270 - 1400 * u + 34 * i,
                way > 0 ? 1390 : 190,
                way,
                t * 6,
              ));
      }
      g.globalAlpha = 1;
      if (t > 6.5)
        snailAt(
          g,
          -150 + 940 * (1 - (1 - clamp((t - 6.5) / 0.9)) ** 3) + 7 * max(0, t - 7.4),
          1408,
          1,
          clamp(t - 6.5, 0, 0.9) * 14 + (t - 6.5) * 0.5,
        );
    },
  },

  starlings: {
    cues: { dives: [2.75, 5.6] },
    camera: [
      [0, 430, 650, 2.5],
      [1.3, 500, 650, 2.3],
      [3, ...WHOLE],
    ],
    words: line([7.9, 0], [8.7, 1]),
    title: line([2.6, 0], [3.4, 1]),
    stage: {
      hawk: t => {
        const [x, y, heading, speed] = falcon(t),
          u = ease((t - 7.5) / 1.2),
          turn = heading + PI / 2,
          calm = 0.55 + 0.2 * sin(t * 0.5),
          off = atan2(sin(calm - turn), cos(calm - turn));
        return [
          mix(x, 905 + 70 * sin(t * 0.31), u),
          mix(y, 300 + 60 * sin(t * 0.47), u),
          turn + off * u,
          clamp((speed - 620) / 800) * (1 - u),
        ];
      },
      scare: t =>
        [0, 0.16, 0.36].map((ago, i) => {
          // they close up again only slowly behind it
          const [x, y, , fold] = films.starlings.stage.hawk(t - ago);
          return [x, y, mix(i ? 1 : 135, 250 - 45 * i, fold), mix(1, 0.7, fold), 1.6 * fold];
        }),
    },
  },

  thunder: {
    cues: {
      strikes: [
        [0.35, 3.4, 11], // when it strikes, how long the sound takes, how hard it lands
        [4.95, 1.25, 22],
        [7.35, 0.04, 40],
      ],
      count: [
        [0.85, 'one…'],
        [1.82, 'two…'],
        [2.79, 'three…'],
        [5.45, 'one…'],
      ],
    },
    camera: [
      [0, ...WHOLE],
      [3.75, W / 2, 828, 1.06],
      [4.6, ...WHOLE],
    ],
    words: line([8, 0], [8.6, 1]),
    jolt: t => films.thunder.cues.strikes.reduce((n, [at, late, hard]) => n + thud(t, at + late, hard), 0),
    stage: {
      get strikes() {
        return films.thunder.cues.strikes;
      },
    },
    over(g, t) {
      const { strikes, count } = this.cues,
        [at, late] = strikes.findLast(s => t >= s[0]) ?? [9, 9],
        q = t - at,
        lit = q > 0 && (q < 0.08 || (q > 0.13 && q < 0.215));
      rain(g, t, lit ? 'rgba(37,19,92,.5)' : 'rgba(190,172,255,.5)');
      font(g, 'Shoulders', fit(g, 'one… two… three…', 'Shoulders', 1023));
      g.fillStyle = lit ? '#25135c' : '#eaff3d';
      let x = 50;
      for (const [when, word] of count) {
        if (when < at || t < when || t > at + late + 0.25) continue;
        g.globalAlpha = clamp((at + late + 0.25 - t) / 0.25);
        g.fillText(word, x, 1570 + 30 * (1 - ease((t - when) / 0.16)));
        x += g.measureText(word + ' ').width;
      }
      g.globalAlpha = 1;
    },
  },

  'long-shadows': {
    cues: { noon: 8, steps: 4.4 },
    camera: [
      [0, 610, 1290, 1.8],
      [1.3, 640, 1290, 1.75],
      [4.3, ...WHOLE],
    ],
    words: line([2.7, 0], [3.5, 1]),
    foot: line([6.4, 0], [7.1, 1]),
    when: t => {
      const m = 8 * 60 + floor(240 * ease((t - 0.6) / 7.4));
      return m < 720 ? `21 December, ${floor(m / 60)}:${String(m % 60).padStart(2, '0')}` : '21 December, noon';
    },
    stage: {
      sun: t => {
        const u = ease((t - 0.6) / 7.4);
        return [mix(2.5, 1.1, u) + 0.008 * (t - 8) * (t > 8), mix(620, 300, u)];
      },
    },
  },

  'low-tide': {
    cues: {
      walk: 4.9,
      pace: 0.25,
      sea: [
        [0, 860],
        [0.95, -150],
        [1.15, -170],
        [4.3, 1250],
        [5.7, 1215],
        [7.4, 1262],
        [9.1, 1166],
        [10, 1172],
      ],
    },
    camera: [
      [0, ...WHOLE],
      [0.7, ...WHOLE],
      [1.5, 470, 300, 1.7],
      [1.8, 470, 320, 1.7],
      [3.5, 640, 860, 1.55],
      [4.8, ...WHOLE],
    ],
    words: line([7.9, 0], [8.6, 1]),
    stage: {
      sea: t => line(...films['low-tide'].cues.sea)(t),
      steps: t => clamp(floor((t - films['low-tide'].cues.walk) / 0.25) + 1, 0, 13),
    },
    over(g, t, d, { prints }) {
      const u = (t - this.cues.walk) / this.cues.pace;
      if (u < -3.5 || u > 15.5) return;
      const print = i =>
          prints[i]?.slice(0, 2).map((v, c) => v + (c ? prints[i][2] : 0)) ?? [70 + i * 82, 1062 + (i & 1) * 30],
        i = floor(u),
        v = ease(u - i),
        x = 70 + u * 82 + 20,
        y = 1096 - u * 3;
      const [ax, ay] = print(i),
        [bx, by] = print(i - 1),
        [cx, cy] = print(i + 1);
      const feet = [
        [ax - x, ay - y, 0],
        [mix(bx, cx, v) - x, mix(by, cy, v) - y, 34 * sin(PI * v)],
      ];
      if (i & 1) feet.reverse();
      const k = 1.22;
      place(g, x, y, 0, k, g =>
        oystercatcher(
          g,
          feet.map(([x, y, up]) => [x / k, y / k, up]),
          -5 * sin(PI * (u - i)) + 2,
        ),
      );
    },
  },

  frost: {
    cues: { writes: [0.3, 3.2], wipes: [4, 5], cat: 5.45, taps: [7.5, 7.82] },
    camera: [
      [0, 240, 560, 2.3],
      [0.5, 250, 560, 2.3],
      [3.1, 830, 560, 2.1],
      [4.2, ...WHOLE],
      [5.1, ...WHOLE],
      [6, 690, 1085, 1.9],
      [7.95, 690, 1085, 1.96],
      [8.8, ...WHOLE],
    ],
    words: line([8.7, 0], [9.2, 1]),
    stage: {
      write: t => clamp((t - 0.3) / 2.9),
      palm: t => clamp((t - 4) / 1),
      cat: line([5.3, 470], [5.75, -22], [5.95, 0]),
      look: t => (t < 5.9 ? [1100, 1500] : t < 8.2 ? flake(t) : [mix(815, 690, ease((t - 8.2) / 0.5)), 1165]),
      paw: line([7.2, 0], [7.5, 1], [7.66, 0.84], [7.82, 1], [8.1, 1], [8.5, 0]),
    },
    over(g, t, d, draw) {
      const [x, y, heading] = [...flake(t), t * 0.8];
      snow(g, t);
      if (t > 5.2 && t < 8) {
        g.strokeStyle = '#ffffff';
        place(g, x, y, heading, 1, g => crystal(g, 36 * (1 - ease((t - 7.8) / 0.18))));
      }
      if (t < 3.35) {
        const [x, y, down] = draw.finger(t),
          off = down && t > 0.3 ? 0 : 9;
        place(g, x + off + 500 * ease((0.3 - t) / 0.3), y + off + 700 * ease((0.3 - t) / 0.3), -0.5, 0.92, g =>
          glove(g, false),
        );
      } else if (t < 5.6) {
        const [px, py] = draw.palm(t),
          u = ease((t - 3.35) / 0.6),
          v = ease((t - 5.02) / 0.5);
        place(g, mix(1046, px, u) + 700 * v, mix(458, py, u) + 900 * v, -0.35, 1.06, g => glove(g, u > 0.35));
      }
    },
  },
};
const snailAt = (g, x, y, way, t) => place(g, x, y, 0, 0.9, g => (g.scale(way, 1), snail(g, t)));
const years = t => {
  const u = clamp(t / 7.2);
  return u * (2 - u) * 0.35 + 0.65 * ease(u);
};
const PALMS = [
  [96, 150, 1],
  [150, 108, 0.9],
  [232, 168, 0.95],
  [828, 120, 0.9],
  [905, 176, 1.05],
  [958, 132, 0.95],
  [1066, 96, 0.8],
];
const palm = (g, h, sway) => {
  g.strokeStyle = g.fillStyle = '#090408';
  g.lineWidth = 9;
  g.beginPath();
  g.moveTo(0, 10);
  g.quadraticCurveTo(h * 0.04, -h * 0.5, h * 0.12, -h);
  g.stroke();
  g.translate(h * 0.12, -h);
  for (let i = 0; i < 9; i++) {
    const a = -PI / 2 + (i - 4) * 0.44 + sway,
      x = 72 * cos(a),
      y = 46 * sin(a);
    g.beginPath();
    g.moveTo(0, 0);
    g.quadraticCurveTo(x * 0.55, y - 20, x, y + 26);
    g.quadraticCurveTo(x * 0.5, y + 2, 0, 6);
    g.fill();
  }
};
const falcon = route(
  [0, 1500, -500],
  [1.9, 1400, -420],
  [2.75, 740, 500],
  [3.2, 330, 960],
  [3.65, 110, 980],
  [4.3, 90, 560],
  [4.95, 400, 240],
  [5.6, 760, 520],
  [6.05, 900, 880],
  [6.5, 1040, 850],
  [7.1, 1040, 520],
  [8, 940, 320],
  [10, 905, 300],
);
const flake = t => {
  const u = clamp((t - 5.2) / 2.3);
  return [mix(560, 815, u) + 46 * sin(u * 8) * (1 - u), mix(640, 1112, u)];
};

/* ---- putting one on a canvas: frame(k) draws picture number k */
export async function shoot(canvas, id) {
  const film = films[id],
    d = { ...posters.find(p => p.id === id) },
    when = d.when,
    g = canvas.getContext('2d', { willReadFrequently: true });
  const [{ default: make }] = await Promise.all([
    import(`./posters/${id}.js`),
    loadFont('Hanken'),
    loadFont(d.face.slice(5)),
  ]);
  canvas.width = WIDE;
  canvas.height = TALL;
  font(g, 'Hanken', 32);
  d.whenW = g.measureText(d.when).width + 28;
  d.lineW = max(...d.lines.map(l => g.measureText(l).width)) + 28;
  const S = film.sharp ?? 1.5, // for what a poster draws once and keeps
    draw = await make({ rnd: random(7), d, S, g, still: false, first: true, bleed: BLEED, stage: film.stage ?? {} }),
    p = { x: 0, y: 0, on: false, tap: false, still: false },
    told = { cues: film.cues ?? {}, frames: [] }; // for the sound
  return {
    told,
    frame(k) {
      const t = k / FPS,
        [x, y, zoom] = camera(film.camera, t),
        z = UNIT * zoom,
        tap = film.taps?.find(s => Math.round(s[0] * FPS) === k),
        hand = film.hand?.(t);
      p.on = !!hand;
      p.tap = !!tap;
      if (hand || tap) [p.x, p.y] = hand ?? tap.slice(1);
      d.show = film.words?.(t) ?? 1;
      d.foot = film.foot?.(t) ?? d.show;
      d.title = film.title?.(t) ?? 1;
      d.when = film.when?.(t) ?? when;
      g.setTransform(z, 0, 0, z, WIDE / 2 - x * z, TALL / 2 - y * z + (film.jolt?.(t) ?? 0));
      g.globalAlpha = 1;
      draw(g, t, p);
      film.over?.(g, t, d, draw);
      told.frames.push(draw.tell?.(t) ?? null);
    },
  };
}
