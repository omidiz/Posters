// Happening anyway: six posters that draw themselves.
// Every poster is a function of time, a seed and the pointer, in units of 1123 x 1587 (A3 at 96 dpi),
// so the same code runs on the page and writes the print files.
export const W = 1123, H = 1587;
const TAU = Math.PI * 2, { sin, cos, exp, min, max, abs, hypot, floor, atan2 } = Math;
const clamp = (x, a = 0, b = 1) => min(b, max(a, x)), mix = (a, b, u) => a + (b - a) * u;
const ease = u => { u = clamp(u); return u * u * (3 - 2 * u); };

const FONTS = { Bodoni: 'bodoni-moda', Instrument: 'instrument-serif', Shoulders: 'big-shoulders-display', Finger: 'covered-by-your-grace', Syne: 'syne', Ultra: 'ultra', Hanken: 'hanken-grotesk' };
let fontsReady;
export const loadFonts = () => fontsReady ??= Promise.all(Object.entries(FONTS).map(async ([n, f]) => {
  const face = new FontFace('Live ' + n, `url(${new URL(`fonts/${f}.woff2`, import.meta.url)})`);
  document.fonts.add(await face.load());
}));

const random = seed => () => { seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const noiseFrom = rnd => {                                            // smooth value noise, -1 to 1
  const T = Float32Array.from({ length: 4096 }, () => rnd() * 2 - 1);
  return (x, y) => {
    const i = floor(x), j = floor(y); let u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
    const at = (a, b) => T[(a * 57 + b * 131) & 4095];
    return mix(mix(at(i, j), at(i + 1, j), u), mix(at(i, j + 1), at(i + 1, j + 1), u), v);
  };
};
const sheet = (w, h) => { const c = document.createElement('canvas'); c.width = Math.round(w); c.height = Math.round(h); return c; };
const font = (g, name, size) => { g.font = `${size}px "Live ${name}"`; g.textBaseline = 'alphabetic'; };
const fit = (g, s, name, w) => { font(g, name, 200); const m = g.measureText(s); return 200 * w / (m.actualBoundingBoxLeft + m.actualBoundingBoxRight); };
const put = (g, s, name, size, x, y) => { font(g, name, size); g.textAlign = 'left'; g.fillText(s, x + g.measureText(s).actualBoundingBoxLeft, y); };
const small = (g, d, col, { top = 78, bottom = 1500 } = {}) => {
  g.fillStyle = col; font(g, 'Hanken', 32); g.textAlign = 'left'; g.fillText('Happening anyway', 50, top); g.textAlign = 'right'; g.fillText(d.when, W - 50, top);
  g.textAlign = 'left'; d.lines.forEach((l, i) => g.fillText(l, 50, bottom + i * 40)); g.textAlign = 'right'; g.fillText('Free', W - 50, bottom + 40 * (d.lines.length - 1)); g.textAlign = 'left';
};

/* ---------------------------------------------------------------- Low tide: letters engraved in sand ripples */
function tide({ rnd, d }) {
  const n = noiseFrom(rnd), q = 2, m = sheet(W / q, H / q), mg = m.getContext('2d', { willReadFrequently: true });
  mg.scale(1 / q, 1 / q); mg.filter = 'blur(1.5px)'; put(mg, 'Low', 'Bodoni', fit(mg, 'Low', 'Bodoni', 1020), 48, 560); put(mg, 'tide', 'Bodoni', fit(mg, 'tide', 'Bodoni', 1030), 46, 1010);
  const px = mg.getImageData(0, 0, m.width, m.height).data, mw = m.width, mask = (x, y) => { x = x / q | 0; y = y / q | 0; return x < 0 || y < 0 || x >= mw || y >= m.height ? 0 : px[(y * mw + x) * 4 + 3] / 255; };
  const X = []; for (let x = -10; x <= W + 10; x += 5) X.push(x);
  const rows = []; for (let y = 128; y < H - 60; y += 10) rows.push(X.map(x => { const calm = clamp((y - 128) / 200), dy = calm * (24 * n(x * .0042, y * .0024) + 7 * n(x * .013 + 40, y * .009)); return [y + dy, 1.7 + 1.1 * n(x * .011 + 9, y * .05) + 7.1 * mask(x, y + dy)]; }));
  const edge = (x, t, k = 0) => 1235 - 95 * sin(t * .42) + 34 * n(x * .0036 + 3, t * .16 + k) + 10 * n(x * .017, t * .3 + k * 3);
  const band = (g, t, a, b, k) => { g.beginPath(); X.forEach((x, i) => g[i ? 'lineTo' : 'moveTo'](x, edge(x, t, k) + a + (b < 0 ? 0 : 7 * n(x * .03, k + 5)))); for (let i = X.length; i--;) g.lineTo(X[i], edge(X[i], t, k) + a + abs(b) * (1 + .9 * n(X[i] * .025, k * 7 + 1))); g.fill(); };
  const prints = Array.from({ length: 13 }, (_, i) => [70 + i * 82, 1092 - i * 3 + 10 * sin(i * 1.3), i % 2 ? 15 : -15]);
  return (g, t, p) => {
    g.fillStyle = '#f0bd86'; g.fillRect(0, 0, W, H); g.fillStyle = '#8a3b1c';
    for (const r of rows) {
      g.beginPath(); const up = [];
      r.forEach(([y, w], i) => { let o = 0; if (p.on) { const h = hypot(X[i] - p.x, y - p.y); if (h < 330) o = 15 * exp(-((h / 150) ** 2)) * sin(h / 13 - t * 7); } up.push(y + o); g[i ? 'lineTo' : 'moveTo'](X[i], y + o - w / 2); });
      for (let i = r.length; i--;) g.lineTo(X[i], up[i] + r[i][1] / 2); g.fill();
    }
    g.strokeStyle = '#8a3b1c'; g.lineCap = 'round'; g.lineWidth = 7;
    for (const [x, y, s] of prints) { g.save(); g.translate(x, y + s); g.rotate(1.5); g.fillStyle = '#f0bd86'; g.beginPath(); g.ellipse(0, -4, 21, 25, 0, 0, TAU); g.fill(); g.beginPath(); for (const a of [-.62, 0, .62]) { g.moveTo(0, 12); g.lineTo(24 * sin(a), 12 - 28 * cos(a)); } g.stroke(); g.restore(); }
    const lap = t - 1.6; g.globalAlpha = .28; g.fillStyle = '#5a2a1a'; g.beginPath(); X.forEach((x, i) => g[i ? 'lineTo' : 'moveTo'](x, min(edge(x, t), edge(x, lap)) - 26)); g.lineTo(W + 10, H); g.lineTo(-10, H); g.fill(); g.globalAlpha = 1;
    g.fillStyle = '#0c5f63'; g.beginPath(); X.forEach((x, i) => g[i ? 'lineTo' : 'moveTo'](x, edge(x, t))); g.lineTo(W + 10, H); g.lineTo(-10, H); g.fill();
    g.fillStyle = '#fff8ea'; band(g, t, -7, 17, 0); g.fillStyle = '#7fc4b4'; band(g, t, 44, 7, .35); g.fillStyle = '#2f8f8a'; band(g, t, 96, 8, .8); band(g, t, 158, 5, 1.3);
    small(g, d, '#8a3b1c', { bottom: -900 }); g.fillStyle = '#fff8ea'; font(g, 'Hanken', 32); d.lines.forEach((l, i) => g.fillText(l, 50, 1500 + i * 40)); g.textAlign = 'right'; g.fillText('Free', W - 50, 1540); g.textAlign = 'left';
  };
}

/* ---------------------------------------------------------------- Starlings: one folding sheet of birds */
function starlings({ rnd, d }) {
  const N = 5200, B = Array.from({ length: N }, () => ({ s: rnd() * 2 - 1, r: (rnd() + rnd() - 1), a: rnd() * TAU, j: rnd() * 34, z: .62 + rnd() * .75 }));
  const reeds = Array.from({ length: 210 }, () => { const x = rnd() * W; return [x, 26 + rnd() ** 3 * 190, (rnd() - .4) * 34]; });
  return (g, t, p) => {
    g.fillStyle = '#ffc894'; g.fillRect(0, 0, W, H); g.fillStyle = '#ff5f3a'; g.beginPath(); g.arc(770, 1085, 285, 0, TAU); g.fill();
    const fx = p.on ? p.x : 905 + 70 * sin(t * .31), fy = p.on ? p.y : 300 + 60 * sin(t * .47), T = t * .55;
    g.fillStyle = g.strokeStyle = '#21122b'; g.beginPath();
    for (const b of B) {
      const { s, r } = b, w = s * 2.5 + T * .8; let x = 455 * s + 105 * sin(r * 2.6 + T) + 60 * sin(s * 5 - T), y = 205 * sin(s * 2.4 + T * .7) + 270 * r * cos(s * 2.1 + T * .9 + .6) + 46 * sin(r * 5 + s * 4 - T * 1.7);
      x += cos(b.a + t * .8) * b.j; y += sin(b.a + t * .9) * b.j; const c = .97, k = -.24; let X = 540 + x * c - y * k, Y = 610 + x * k + y * c;
      const dx = X - fx, dy = Y - fy, h = hypot(dx, dy) + .01, u = 135 * exp(-((h / 135) ** 2)); X += dx / h * u; Y += dy / h * u;
      const z = b.z * (6.4 + 2.2 * sin(w)), f = sin(t * 13 + b.a * 5) * .75 - .15, a = .5 * sin(s * 3 + T) + (b.a - 3) * .13, ca = cos(a) * z, sa = sin(a) * z;
      g.moveTo(X - ca + sa * f, Y - sa - ca * f); g.lineTo(X + sa * .28, Y - ca * .28 * -1); g.lineTo(X + ca + sa * f, Y + sa - ca * f); g.lineTo(X - sa * .42, Y + ca * .62); g.closePath();
    }
    g.fill();
    g.save(); g.translate(fx, fy); g.rotate(p.on ? .3 : .55 + .2 * sin(t * .5)); g.fillStyle = '#d3202f'; g.beginPath(); const f = 5 * sin(t * 6); g.moveTo(0, -23); g.quadraticCurveTo(8, -12, 13, -9); g.quadraticCurveTo(38, -12 + f, 66, 19 + f); g.quadraticCurveTo(34, 8, 12, 9); g.lineTo(8, 40); g.lineTo(-8, 40); g.lineTo(-12, 9); g.quadraticCurveTo(-34, 8, -66, 19 + f); g.quadraticCurveTo(-38, -12 + f, -13, -9); g.quadraticCurveTo(-8, -12, 0, -23); g.fill(); g.restore();
    g.fillStyle = g.strokeStyle = '#21122b'; g.fillRect(0, 1168, W, H); g.lineCap = 'round';
    for (const [x, h, l] of reeds) { const s = l + 5 * sin(t * 1.1 + x * .01); g.lineWidth = 3; g.beginPath(); g.moveTo(x, 1172); g.quadraticCurveTo(x, 1172 - h * .6, x + s, 1172 - h); g.stroke(); if (h > 95) { g.lineWidth = 9; g.beginPath(); g.moveTo(x + s * .72, 1172 - h * .85); g.lineTo(x + s, 1172 - h); g.stroke(); } }
    small(g, d, '#21122b', { bottom: 4000 }); g.fillStyle = '#ffc894'; put(g, 'Starlings', 'Instrument', fit(g, 'Starlings', 'Instrument', 1023), 50, 1398); font(g, 'Hanken', 32); d.lines.forEach((l, i) => g.fillText(l, 50, 1504 + i * 40)); g.textAlign = 'right'; g.fillText('Free', W - 50, 1544); g.textAlign = 'left';
  };
}

/* ---------------------------------------------------------------- Thunder: the word is split by the bolt */
function thunder({ rnd, d, S }) {
  const word = sheet(W * S, H * S), wg = word.getContext('2d'); wg.scale(S, S); wg.fillStyle = '#cdbcff'; font(wg, 'Shoulders', 400); const m = wg.measureText('Thunder'), w0 = m.actualBoundingBoxLeft + m.actualBoundingBoxRight, h0 = m.actualBoundingBoxAscent;
  wg.save(); wg.translate(50, 1345); wg.scale(1023 / w0, 1130 / h0); wg.fillText('Thunder', m.actualBoundingBoxLeft, 0); wg.restore();
  const crack = (a, b, r) => { let P = [a, b]; for (let k = 0, amp = r; k < 5; k++, amp *= .52) { const Q = [P[0]]; for (let i = 1; i < P.length; i++) { const [x0, y0] = P[i - 1], [x1, y1] = P[i], L = hypot(x1 - x0, y1 - y0), u = .35 + rnd() * .3, o = (rnd() * 2 - 1) * amp; Q.push([mix(x0, x1, u) - (y1 - y0) / L * o, mix(y0, y1, u) + (x1 - x0) / L * o], P[i]); } P = Q; } return P; };
  const strike = () => { const main = crack([830 + rnd() * 120, -30], [300 + rnd() * 330, 1432], 210), br = []; for (let i = 5; i < 25; i += 2 + rnd() * 4 | 0) { const [x, y] = main[i], sd = rnd() < .5 ? -1 : 1, l = 150 + rnd() * 330; br.push(crack([x, y], [x + sd * l * (.55 + rnd() * .5), y + l * .8], l * .2)); } return { main, br }; };
  const ribbon = (g, P, a, b) => { g.beginPath(); const n = P.length - 1, e = [-1, 1].map(s => P.map(([x, y], i) => { const [x0, y0] = P[max(0, i - 1)], [x1, y1] = P[min(n, i + 1)], L = hypot(x1 - x0, y1 - y0), w = mix(a, b, i / n) / 2 * s; return [x - (y1 - y0) / L * w, y + (x1 - x0) / L * w]; })); e[0].forEach(([x, y], i) => g[i ? 'lineTo' : 'moveTo'](x, y)); e[1].reverse().forEach(([x, y]) => g.lineTo(x, y)); g.closePath(); g.fill(); };
  let Z = strike(), t0 = 0; const say = ['one…', 'two…', 'three…'];
  return (g, t, p) => {
    if (p.tap || t - t0 > 7) { Z = strike(); t0 = t; }
    const q = t - t0, fl = p.still ? 0 : max(exp(-q / .07), q > .13 ? .75 * exp(-(q - .13) / .1) : 0), boom = q > 3.4 ? 13 * exp(-(q - 3.4) / .35) : 0, gap = 20 + 16 * exp(-q / .2);
    g.fillStyle = fl > .32 ? '#f7f3ff' : '#25135c'; g.fillRect(0, 0, W, H);
    for (const s of [-1, 1]) { g.save(); g.beginPath(); Z.main.forEach(([x, y], i) => g[i ? 'lineTo' : 'moveTo'](x, y)); g.lineTo(Z.main.at(-1)[0], 1700); g.lineTo(s < 0 ? -200 : W + 200, 1700); g.lineTo(s < 0 ? -200 : W + 200, -60); g.closePath(); g.clip(); g.translate(s * gap * .55 + boom * sin(q * 71 + s), -s * gap * 1.5 + boom * sin(q * 93)); if (fl > .32) g.filter = 'brightness(.25)'; g.drawImage(word, 0, 0, W, H); g.restore(); }
    g.fillStyle = '#eaff3d'; for (const b of Z.br) ribbon(g, b, 17, 1); ribbon(g, Z.main, 54, 3);
    small(g, d, fl > .32 ? '#25135c' : '#eaff3d'); if (!p.still && q > .5 && q < 3.4) { g.textAlign = 'right'; g.fillText(say[min(2, (q - .5) / .97 | 0)], W - 50, 1460); g.textAlign = 'left'; }
  };
}

/* ---------------------------------------------------------------- Frost: written with a finger on a cold window */
function frost({ rnd, d, S }) {
  const ice = sheet(W * S, H * S), ig = ice.getContext('2d'), n = noiseFrom(rnd); ig.scale(S, S); ig.fillStyle = '#c3d9e8'; ig.fillRect(0, 0, W, H); ig.lineCap = 'round';
  const feather = (x, y, a, L, k) => {
    const bend = (rnd() - .5) * .9, N = max(4, L / (k ? 7 : 9) | 0), P = []; for (let i = 0; i <= N; i++) { P.push([x, y, a]); a += bend / N + n(x * .01, y * .01) * .05; x += cos(a) * L / N; y += sin(a) * L / N; }
    ig.beginPath(); P.forEach(([x, y], i) => ig[i ? 'lineTo' : 'moveTo'](x, y)); ig.lineWidth = k ? 1.5 : 3.4; ig.stroke();
    if (k < 2) for (let i = 1; i < N; i++) for (const s of [-1, 1]) { const u = i / N, l = L * (k ? .22 : .2) * (1 - u) ** .7 * (.7 + rnd() * .5) * min(1, u * 5 + .25); if (l > 4) feather(P[i][0], P[i][1], P[i][2] + s * (.85 + rnd() * .16), l, k + 1); }
  };
  for (const [col, c, len] of [['#8fb3cd', 85, 330], ['#eef7fc', 120, 300], ['#ffffff', 95, 250]]) { ig.strokeStyle = col; for (let i = 0; i < c; i++) { const e = rnd() * 4 | 0, far = rnd() < .62, x = far ? rnd() * W : [0, W, rnd() * W, rnd() * W][e], y = far ? rnd() * H : [rnd() * H, rnd() * H, 0, H][e]; feather(x, y, rnd() * TAU, len * (.45 + rnd() * .8), 0); } }
  const wipe = sheet(W / 2 * min(2, S + .5), H / 2 * min(2, S + .5)), mg = wipe.getContext('2d'), tmp = sheet(W * S, H * S), tg = tmp.getContext('2d'); mg.scale(wipe.width / W, wipe.width / W); mg.lineCap = 'round';
  const size = fit(mg, 'Frost', 'Finger', 1000), drips = []; let extra = [];
  put(mg, 'Frost', 'Finger', size, 56, 690); const px = mg.getImageData(0, 0, wipe.width, wipe.height).data, z = wipe.width / W; for (let x = 84; x < 1060; x += 26 + rnd() * 50) { let y = 720; while (y > 250 && px[((y * z | 0) * wipe.width + (x * z | 0)) * 4 + 3] < 200) y -= 2; if (y > 520) drips.push([x, y, 40 + rnd() ** 2 * 380, rnd()]); }
  return (g, t, p) => {
    const lp = p.still ? 9 : t % 17, wr = clamp(lp / 2.6), back = ease((lp - 14) / 3);
    const glow = g.createRadialGradient(600, 1080, 40, 600, 1000, 1050); glow.addColorStop(0, '#ffc44d'); glow.addColorStop(.35, '#f5842a'); glow.addColorStop(1, '#a92c17'); g.fillStyle = glow; g.fillRect(0, 0, W, H);
    g.fillStyle = '#2a0d12'; const bl = !p.still && t % 4.3 > 4.15;
    g.save(); g.translate(690, 1165); g.beginPath(); g.moveTo(-205, 330); g.bezierCurveTo(-215, 170, -150, 95, -112, 62); g.bezierCurveTo(-150, 10, -146, -60, -133, -150); g.lineTo(-62, -92); g.quadraticCurveTo(0, -110, 62, -92); g.lineTo(133, -150); g.bezierCurveTo(146, -60, 150, 10, 112, 62); g.bezierCurveTo(150, 95, 215, 170, 205, 330); g.fill();
    const lx = p.on ? clamp((p.x - 690) / 400, -1, 1) * 9 : 5 * sin(t * .7), ly = p.on ? clamp((p.y - 1165) / 400, -1, 1) * 6 : 0; for (const s of [-1, 1]) { g.fillStyle = '#ffd95c'; g.beginPath(); g.ellipse(s * 52, -14, 29, bl ? 3 : 25, s * .18, 0, TAU); g.fill(); if (!bl) { g.fillStyle = '#2a0d12'; g.beginPath(); g.ellipse(s * 52 + lx, -14 + ly, 7, 20, 0, 0, TAU); g.fill(); } } g.fillStyle = '#f08a7c'; g.beginPath(); g.moveTo(-10, 18); g.lineTo(10, 18); g.lineTo(0, 30); g.fill(); g.restore();
    mg.clearRect(0, 0, W, H); mg.fillStyle = mg.strokeStyle = '#000'; mg.save(); mg.beginPath(); mg.rect(0, 0, 60 + 1040 * wr, H); mg.clip(); put(mg, 'Frost', 'Finger', size, 56, 690); mg.strokeStyle = '#000'; mg.lineWidth = 9; mg.lineJoin = 'round'; mg.strokeText('Frost', 56 + mg.measureText('Frost').actualBoundingBoxLeft, 690); mg.restore();
    for (const [x, y, l, k] of drips) { const u = ease((lp - 1.6 - k * 2 - x / 600) / 5); if (u > 0) { mg.lineWidth = 8; mg.beginPath(); mg.moveTo(x, y - 8); mg.lineTo(x + 2, y + l * u); mg.stroke(); mg.beginPath(); mg.arc(x + 2, y + l * u, 8.5, 0, TAU); mg.fill(); } }
    const c = clamp((lp - 2.8) / 1.1); if (c > 0) { mg.lineWidth = 92; mg.beginPath(); for (let i = 0; i <= 120 * c; i++) { const a = -1.9 + i / 120 * TAU * 3.4, r = 14 + i * 1.42; mg[i ? 'lineTo' : 'moveTo'](690 + r * cos(a) * 1.05, 1150 + r * sin(a)); } mg.stroke(); }
    if (p.on) { extra.push([p.x, p.y, t]); } extra = extra.filter(e => t - e[2] < 5).slice(-240); for (let i = 1; i < extra.length; i++) { const [a, b, s] = extra[i - 1], [x, y, e] = extra[i]; if (e - s > .2) continue; mg.lineWidth = 58 * (1 - (t - e) / 5) ** .6; mg.beginPath(); mg.moveTo(a, b); mg.lineTo(x, y); mg.stroke(); }
    tg.globalCompositeOperation = 'copy'; tg.drawImage(ice, 0, 0); tg.globalCompositeOperation = 'destination-out'; tg.drawImage(wipe, 0, 0, tmp.width, tmp.height); g.drawImage(tmp, 0, 0, W, H); if (back > 0) { g.globalAlpha = back; g.drawImage(ice, 0, 0, W, H); g.globalAlpha = 1; }
    for (const [x, y, w] of [[36, 40, 292], [W - 36 - d.whenW, 40, d.whenW], [36, 1452, d.lineW], [W - 36 - 92, 1492, 92]]) { g.fillStyle = '#dcebf4'; g.fillRect(x, y, w, y > 1460 ? 60 : y > 1000 ? 100 : 56); } small(g, d, '#1b2f52', { bottom: 1494 });
  };
}

/* ---------------------------------------------------------------- Long shadows: a square seen from straight above */
const sweep = (c, tmp, dx, dy, L) => {                            // smear a shape along (dx,dy) by repeated doubling
  let a = c, b = tmp; for (let s = 1; s < L; s *= 2) { const x = b.getContext('2d'); x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = 'copy'; x.drawImage(a, 0, 0); x.globalCompositeOperation = 'source-over'; const k = min(s, L - s); x.drawImage(a, dx * k, dy * k); [a, b] = [b, a]; } return a;
};
export function shadowType({ w, h, S, lines, ink, face }) {
  const mk = () => sheet(w * S, h * S), base = mk(), bg = base.getContext('2d'); bg.scale(S, S); bg.fillStyle = ink; for (const l of lines) put(bg, ...l); const a = mk(), b = mk(), top = mk(), tg = top.getContext('2d'); tg.scale(S, S); tg.fillStyle = face; for (const l of lines) put(tg, ...l);
  return (g, ang, L) => { const dx = cos(ang), dy = sin(ang); const x = a.getContext('2d'); x.globalCompositeOperation = 'copy'; x.drawImage(base, 0, 0); const r = sweep(a, b, dx, dy, L * S), y = r.getContext('2d'); y.globalCompositeOperation = 'source-over'; for (let i = 0; i < 3; i++) y.drawImage(r, 0, 0); y.globalCompositeOperation = 'source-in'; y.fillStyle = ink; y.fillRect(0, 0, r.width, r.height); g.drawImage(r, 0, 0, w, h); return () => g.drawImage(top, 0, 0, w, h); };
}
const walker = (g, k, ph, kind) => {                                 // a side-on silhouette, feet at 0,0, head up
  const L = (x0, y0, x1, y1, x2, y2, w) => { g.lineWidth = w; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.lineTo(x2, y2); g.stroke(); }, s = sin(ph);
  g.save(); g.scale(k, k); g.lineCap = g.lineJoin = 'round';
  if (kind === 'dog') { for (const [x, q] of [[-26, 0], [-20, 2.6], [22, 1.5], [28, 4]]) { const u = sin(ph * 1.7 + q) * 9; L(x, -30, x + u * .4, -15, x + u, 0, 6); } g.lineWidth = 21; g.beginPath(); g.moveTo(-22, -38); g.lineTo(22, -39); g.stroke(); L(24, -42, 34, -56, 48, -56, 13); L(-30, -42, -44, -54, -48 + 4 * sin(ph * 4), -68, 5); g.beginPath(); g.moveTo(28, -60); g.lineTo(26, -74); g.lineTo(38, -62); g.fill(); }
  else { L(0, -92, 13 * s + 5, -48, 24 * s, 0, 15); L(0, -92, -13 * s + 5, -48, -24 * s, 0, 15); g.lineWidth = 31; g.beginPath(); g.moveTo(0, -100); g.lineTo(2, -138); g.stroke(); L(1, -145, -15 * s, -118, -22 * s + 9, -92, 10); L(1, -140, 3, -158, 4, -170, 12); g.beginPath(); g.arc(4, -176, 16, 0, TAU); g.fill(); if (kind === 'hat') { g.fillRect(-20, -189, 48, 6); g.fillRect(-9, -207, 26, 20); } else if (kind === 'coat') { g.beginPath(); g.moveTo(-15, -150); g.lineTo(18, -150); g.lineTo(30, -58); g.lineTo(-28, -58); g.fill(); } if (kind === 'brolly') { L(1, -145, 22, -140, 24, -165, 10); L(24, -165, 24, -200, 24, -228, 5); g.beginPath(); g.moveTo(-50, -205); g.quadraticCurveTo(-38, -262, 24, -264); g.quadraticCurveTo(86, -262, 98, -205); g.quadraticCurveTo(80, -218, 61, -205); g.quadraticCurveTo(42, -218, 24, -205); g.quadraticCurveTo(6, -218, -13, -205); g.quadraticCurveTo(-32, -218, -50, -205); g.fill(); } }
  g.restore();
};
function shadows({ d, S, g: g0 }) {
  const a = fit(g0, 'Long', 'Syne', 1023), b = fit(g0, 'shadows', 'Syne', 1023), type = shadowType({ w: W, h: H, S, lines: [['Long', 'Syne', a, 50, 340], ['shadows', 'Syne', b, 50, 548]], ink: '#5b46c9', face: '#ff5426' });
  const who = [['hat', 150, 915, 19, '#ff5426'], ['coat', 720, 900, -15, '#1f8f6b'], ['dog', 640, 925, -15, '#7a4a2b'], ['brolly', 905, 1115, 17, '#f2b807'], ['', 420, 890, -21, '#1f8f6b'], ['dog', 560, 1215, 26, '#2b2640'], ['coat', 130, 1185, 16, '#f2b807'], ['', 985, 850, 14, '#ff5426'], ['hat', 335, 1130, -17, '#1f8f6b']];
  return (g, t, p) => {
    const ang = p.on ? atan2(H * .42 - p.y, W / 2 - p.x) : 1.0 + .3 * sin(t * .22), L = p.on ? clamp(hypot(H * .42 - p.y, W / 2 - p.x) * .8, 60, 700) : 300;
    g.fillStyle = '#ece6f7'; g.fillRect(0, 0, W, H); g.save(); g.beginPath(); g.rect(0, 112, W, H); g.clip(); const top = type(g, ang, L); g.restore(); g.fillStyle = g.strokeStyle = '#5b46c9';
    const P = who.map(([k, x, y, v, c], i) => [k, ((x + v * t * 1.6 + 200) % (W + 400) + W + 400) % (W + 400) - 200, y + 12 * sin(t * .3 + i), v, c]), len = clamp(L / 240, .4, 2.4);
    P.forEach(([k, x, y, v], i) => { g.save(); g.translate(x, y); g.rotate(ang + Math.PI / 2); g.scale(v * cos(ang + Math.PI / 2) > 0 ? 1 : -1, 1); walker(g, len, t * 4.4 + i * 1.7, k); g.restore(); });
    top();
    P.forEach(([k, x, y, v, c], i) => { g.save(); g.translate(x, y); if (v < 0) g.scale(-1, 1); g.fillStyle = c; g.beginPath(); if (k === 'dog') { g.ellipse(-3, 0, 25, 9, 0, 0, TAU); g.fill(); g.beginPath(); g.ellipse(24, 0, 11, 8, 0, 0, TAU); g.fill(); } else if (k === 'brolly') { for (let j = 0; j < 8; j++) { g.fillStyle = j % 2 ? '#fff4c9' : c; g.beginPath(); g.moveTo(0, 0); g.arc(0, 0, 45, j * TAU / 8, (j + 1) * TAU / 8); g.fill(); } } else { const s = 13 * sin(t * 4.4 + i * 1.7); g.fillStyle = '#2b2640'; g.beginPath(); g.ellipse(s, 9, 11, 6, 0, 0, TAU); g.ellipse(-s, -9, 11, 6, 0, 0, TAU); g.fill(); g.fillStyle = c; g.beginPath(); g.ellipse(0, 0, 14, 27, 0, 0, TAU); g.fill(); g.fillStyle = k === 'hat' ? '#2b2640' : '#7a4a2b'; g.beginPath(); g.arc(2, 0, k === 'hat' ? 17 : 12.5, 0, TAU); g.fill(); if (k === 'hat') { g.fillStyle = '#4b4468'; g.beginPath(); g.arc(2, 0, 10, 0, TAU); g.fill(); } } g.restore(); });
    small(g, d, '#2b2640');
  };
}

/* ---------------------------------------------------------------- Lichen: two chemicals growing over a carved stone */
async function lichen({ d, S }) {
  const w = 562, h = 794, c = sheet(w, h), gl = c.getContext('webgl2', { preserveDrawingBuffer: true, antialias: false }); const ok = gl && gl.getExtension('EXT_color_buffer_float') && (gl.getExtension('OES_texture_float_linear') || true);
  const m = sheet(w, h), mg = m.getContext('2d'); mg.fillStyle = '#000'; mg.fillRect(0, 0, w, h); mg.scale(w / W, h / H); const s1 = fit(mg, 'Lic', 'Ultra', 1000), s2 = fit(mg, 'hen', 'Ultra', 1023), title = g => { put(g, 'Lic', 'Ultra', s1, 50, 700); put(g, 'hen', 'Ultra', s2, 50, 1300); }; mg.fillStyle = '#fff'; title(mg); mg.fillRect(0, 0, W, 112); mg.fillRect(0, 1420, W, 200);
  if (!ok) return g => { g.fillStyle = '#e8a31c'; g.fillRect(0, 0, W, H); g.fillStyle = '#2b3036'; title(g); small(g, d, '#2b3036'); };
  const VS = '#version 300 es\nin vec2 p;out vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0,1);}';
  const prog = fs => { const P = gl.createProgram(); for (const [k, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, '#version 300 es\nprecision highp float;in vec2 v;out vec4 o;uniform sampler2D a,m;uniform vec4 q;uniform vec2 z;' + fs]]) { const x = gl.createShader(k); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(x)); gl.attachShader(P, x); } gl.linkProgram(P); return { P, u: n => gl.getUniformLocation(P, n) }; };
  const step = prog(`void main(){vec2 e=1./z,c=texture(a,v).xy;vec2 l=-c+.2*(texture(a,v+vec2(e.x,0)).xy+texture(a,v-vec2(e.x,0)).xy+texture(a,v+vec2(0,e.y)).xy+texture(a,v-vec2(0,e.y)).xy)+.05*(texture(a,v+e).xy+texture(a,v-e).xy+texture(a,v+vec2(e.x,-e.y)).xy+texture(a,v+vec2(-e.x,e.y)).xy);
    float s=texture(m,vec2(v.x,1.-v.y)).r,F=.0545,K=.0620+s*.012,r=c.x*c.y*c.y;c+=vec2(l.x-r+F*(1.-c.x),.5*l.y+r-(F+K)*c.y);if(q.z>0.&&distance(v*z,q.xy)<q.z)c=vec2(1,0);o=vec4(clamp(c,0.,1.),0,1);}`);
  const show = prog(`float B(vec2 u){vec2 p=u*z-.5,f=fract(p);p=floor(p);vec2 f2=f*f,f3=f2*f,a0=(1.-3.*f+3.*f2-f3)/6.,a1=(4.-6.*f2+3.*f3)/6.,a2=(1.+3.*f+3.*f2-3.*f3)/6.,a3=f3/6.,g0=a0+a1,g1=a2+a3,h0=(p-.5+a1/g0)/z,h1=(p+1.5+a3/g1)/z;return g0.y*(g0.x*texture(a,vec2(h0.x,h0.y)).y+g1.x*texture(a,vec2(h1.x,h0.y)).y)+g1.y*(g0.x*texture(a,vec2(h0.x,h1.y)).y+g1.x*texture(a,vec2(h1.x,h1.y)).y);}
    float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
    void main(){vec2 p=v*z,e=1./z;float g=B(v),dx=B(v+vec2(e.x*1.5,0))-B(v-vec2(e.x*1.5,0)),dy=B(v+vec2(0,e.y*1.5))-B(v-vec2(0,e.y*1.5));float gr=n(p*1.1)*.5+n(p*.35)*.3+n(p*.06)*.5;
    vec3 st=mix(vec3(.17,.19,.225),vec3(.30,.325,.36),gr*.75);float r=n(p*.012+3.)*.65+n(p*.03)*.35;vec3 li=mix(vec3(.98,.56,.05),vec3(.80,.87,.62),smoothstep(.52,.58,r));li=mix(li,vec3(.95,.93,.84),smoothstep(.70,.74,r));
    float lit=clamp(.5+2.6*(dy-dx)*.8,0.,1.);li*=mix(.62,1.12,lit);float w=fwidth(g)*.8+.012,k=smoothstep(.17-w,.17+w,g);st*=1.-.45*smoothstep(.04,.16,g);o=vec4(mix(st,li,k),1);}`);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); for (const P of [step, show]) { gl.bindAttribLocation(P.P, 0, 'p'); gl.linkProgram(P.P); }
  const tex = (data, f = gl.LINEAR) => { const x = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, x); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, f], [gl.TEXTURE_MAG_FILTER, f], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); return x; };
  const start = new Float32Array(w * h * 4), im = new Image(); im.src = new URL('lichen.png', import.meta.url); await im.decode();
  const og = sheet(w, h).getContext('2d', { willReadFrequently: true }); og.drawImage(im, 0, 0); const px = og.getImageData(0, 0, w, h).data;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = (y * w + x) * 4, j = ((h - 1 - y) * w + x) * 4; start[j] = px[i] / 255; start[j + 1] = px[i + 1] / 510; }
  const half = gl.getExtension('OES_texture_float_linear') ? gl.RGBA32F : gl.RGBA16F, T = [0, 1].map(() => { const x = tex(); gl.texImage2D(gl.TEXTURE_2D, 0, half, w, h, 0, gl.RGBA, gl.FLOAT, start); const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, x, 0); return { x, f }; });
  const mt = tex(); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, m); let k = 0, hot = -99;
  const run = (n, p) => { gl.useProgram(step.P); gl.viewport(0, 0, w, h); gl.uniform1i(step.u('m'), 1); gl.uniform2f(step.u('z'), w, h); gl.uniform4f(step.u('q'), p?.on ? p.x / W * w : 0, p?.on ? h - p.y / H * h : 0, p?.on ? 13 : 0, 0); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, mt); gl.activeTexture(gl.TEXTURE0); for (let i = 0; i < n; i++) { gl.bindTexture(gl.TEXTURE_2D, T[k].x); k ^= 1; gl.bindFramebuffer(gl.FRAMEBUFFER, T[k].f); gl.drawArrays(gl.TRIANGLES, 0, 3); } };
  return (g, t, p) => {
    if (p.on) hot = t; if (t - hot < 40) run(14, p); const big = p.still && S > 1.5 ? 4 : 2; if (c.width !== w * big) { c.width = w * big; c.height = h * big; }
    gl.useProgram(show.P); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, c.width, c.height); gl.uniform2f(show.u('z'), w, h); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, T[k].x); gl.drawArrays(gl.TRIANGLES, 0, 3); g.drawImage(c, 0, 0, W, H);
    g.fillStyle = 'rgba(255,255,255,.17)'; g.save(); g.translate(4, 5); title(g); g.restore(); g.fillStyle = '#14171b'; title(g); g.save(); g.beginPath(); g.fillStyle = '#22272d'; g.translate(5, 7); g.globalCompositeOperation = 'source-atop'; title(g); g.restore(); g.globalCompositeOperation = 'source-over';
    small(g, d, '#f2eee0');
  };
}

export const posters = [
  { id: 'low-tide', name: 'Low tide', when: 'Twice a day', lines: ['Bring a bucket. Leave before', 'the sea asks for its sand back.'], ground: '#f0bd86', ink: '#8a3b1c', face: 'Live Bodoni', still: 5.2, hint: 'Touch the sand', make: tide },
  { id: 'starlings', name: 'Starlings', when: 'Dusk, all winter', lines: ['A cast of thousands, no rehearsal.', 'The falcon was not invited.'], ground: '#ffc894', ink: '#21122b', face: 'Live Instrument', still: 3.1, hint: 'Be the falcon', make: starlings },
  { id: 'thunder', name: 'Thunder', when: 'When it’s ready', lines: ['Count the seconds after the flash.', 'Every three is about a kilometre.'], ground: '#25135c', ink: '#eaff3d', face: 'Live Shoulders', still: 0, hint: 'Tap for lightning', make: thunder },
  { id: 'frost', name: 'Frost', when: 'Until about nine', lines: ['One finger is all you need.', 'Everything must go by mid-morning.'], ground: '#c3d9e8', ink: '#1b2f52', face: 'Live Finger', still: 9, hint: 'Wipe the window', make: frost },
  { id: 'long-shadows', name: 'Long shadows', when: '21 December, noon', lines: ['The shortest day has the tallest people.', 'Stand anywhere.'], ground: '#ece6f7', ink: '#5b46c9', face: 'Live Syne', still: 1.5, hint: 'Move the sun', make: shadows },
  { id: 'lichen', name: 'Lichen', when: 'Now, very slowly', lines: ['About a millimetre a year.', 'No need to hurry.'], ground: '#2e333a', ink: '#f59a1c', face: 'Live Ultra', fixed: true, still: 0, hint: 'Scratch it, it grows back', make: lichen }];

const drift = new Set(['low-tide', 'starlings', 'long-shadows']);                 // these also start from another moment for another seed

export async function mount(canvas, id, { seed = 7, scale, still = false } = {}) {
  await loadFonts();
  const d = { ...posters.find(p => p.id === id) }, g = canvas.getContext('2d'), S = scale ?? 1;
  canvas.width = Math.round(W * S); canvas.height = Math.round(H * S); font(g, 'Hanken', 32); d.whenW = g.measureText(d.when).width + 28; d.lineW = max(...d.lines.map(l => g.measureText(l).width)) + 28;
  const draw = await d.make({ rnd: random(seed), d, S, g }), p = { x: 0, y: 0, on: false, tap: false, still }, off = seed !== 7 && drift.has(id) ? seed % 977 * .37 : 0;
  return { pointer: p, frame(t) { g.setTransform(S, 0, 0, S, 0, 0); g.globalAlpha = 1; draw(g, (still ? d.still : t) + off, p); p.tap = false; } };
}
