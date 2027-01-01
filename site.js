import { shorts, films, hall } from './data.js';
import { posters, mount, loadFont, W, H } from './live/live.js';
if (location.hostname.endsWith('.github.io')) location.replace('https://omidi-posters.pages.dev/' + location.hash); // the site moved to where its server is
const $ = id => document.getElementById(id),
  calm = matchMedia('(prefers-reduced-motion: reduce)').matches,
  touch = matchMedia('(pointer: coarse)').matches;

/* ---- live posters: only the ones nearest the middle of the window run, and fewer of them if the device is slow */
const stage = new Set();
let most = touch ? 1 : 3,
  slow = 0,
  last = 0;
async function live(box, id, { seed = 7, always = false, cap = 1.25 } = {}) {
  const c = document.createElement('canvas'),
    css = box.clientWidth || 400;
  const it = await mount(c, id, {
    seed,
    still: calm,
    scale: Math.min(cap, Math.max(0.3, (css * Math.min(2, devicePixelRatio || 1)) / W)),
  });
  Object.assign(it, { c, id, seed, always, box, t0: performance.now() });
  it.frame(0);
  const at = e => {
    const b = c.getBoundingClientRect();
    it.pointer.x = ((e.clientX - b.left) / b.width) * W;
    it.pointer.y = ((e.clientY - b.top) / b.height) * H;
  };
  c.addEventListener('pointermove', e => {
    at(e);
    it.pointer.on = true;
  });
  c.addEventListener('pointerdown', e => {
    at(e);
    it.pointer.on = it.pointer.tap = true;
  });
  for (const n of ['pointerleave', 'pointercancel']) c.addEventListener(n, () => (it.pointer.on = false));
  c.addEventListener('pointerup', e => {
    if (e.pointerType !== 'mouse') it.pointer.on = false;
  });
  box.append(c);
  if (!calm) stage.add(it);
  return it;
}
const drop = it => {
  if (it) {
    stage.delete(it);
    it.c.remove();
    it.free();
  }
};
const tick = now => {
  requestAnimationFrame(tick);
  if (now - last < 30) return;
  const gap = now - last;
  last = now;
  if ($('film').open) return; // leave the machine to the video
  const modal = document.querySelector('dialog[open]'),
    mid = innerHeight / 2;
  const seen = [...stage]
    .filter(i => (modal ? modal.contains(i.c) : true))
    .map(i => {
      const b = i.c.getBoundingClientRect();
      return [
        i,
        Math.abs((b.top + b.bottom) / 2 - mid) - (i.pointer.on ? 9e3 : 0),
        b.bottom > 0 && b.top < innerHeight,
      ];
    })
    .filter(x => x[2])
    .sort((a, b) => a[1] - b[1])
    .slice(0, most);
  for (const [i] of seen) i.frame((now - i.t0) / 1000);
  slow = seen.length > 1 && gap > 55 && gap < 500 ? slow + 1 : Math.max(0, slow - 1);
  if (slow > 25 && most > 1) {
    most--;
    slow = 0;
  }
};
requestAnimationFrame(tick);

/* ---- opening: one live poster at a time, and the page takes its colours and its lettering */
let on = -1,
  lead = null,
  turn = 0,
  busy = false;
const setTitle = p => {
  const h = $('title');
  h.style.fontFamily = `"${p.face}",Modak,sans-serif`;
  h.style.fontSize = '100px';
  const w = h.firstElementChild.getBoundingClientRect().width;
  const high = getComputedStyle(h).display === 'flex' ? h.clientHeight : innerHeight * 0.5; // stacked, the title has a fixed height, so the poster under it stays put
  h.style.fontSize = Math.min((100 * h.clientWidth) / w, high) + 'px';
};
async function feature(i) {
  if (busy) return;
  busy = true;
  const p = posters[(i = (i + posters.length) % posters.length)];
  on = i;
  const next = await live($('lead'), p.id, { always: true, cap: 1.4 }).catch(() => null);
  const old = lead;
  lead = next;
  document.documentElement.style.setProperty('--hero', p.ground);
  document.documentElement.style.setProperty('--hero-ink', p.ink);
  setTitle(p);
  $('hint').textContent = calm ? '' : p.hint + '.';
  [...$('pick').children].forEach((b, j) => b.setAttribute('aria-current', j === i));
  setTimeout(() => drop(old), 450);
  $('lead').querySelector('img')?.remove();
  turn = performance.now();
  busy = false;
}
$('pick').addEventListener('click', e => {
  const b = e.target.closest('button');
  if (b) feature(+b.dataset.i);
});
setInterval(() => {
  const b = $('lead').getBoundingClientRect();
  if (
    !calm &&
    !busy &&
    !document.hidden &&
    b.bottom > 0 &&
    !lead?.pointer.on &&
    !document.querySelector('dialog[open]') &&
    performance.now() - turn > 11000
  )
    feature(on + 1);
}, 500);
addEventListener('resize', () => on >= 0 && setTitle(posters[on]));

/* ---- the whole series, all live: each poster is fetched when it comes near and let go when it is far away */
$('posters').innerHTML = posters
  .map(
    (p, i) =>
      `<article><div class="sheet" data-i="${i}" style="background:${p.ground}"><img src="assets/live/${p.id}.webp" alt="${p.name} poster" loading="lazy" width="1123" height="1587"></div><h3 style="font-family:'${p.face}',sans-serif">${p.name}</h3><p>${p.hint}.</p><button class="pill" data-open="${p.id}">Open it large</button></article>`,
  )
  .join('');
const sheets = new Map(),
  face = p => p.face.slice(5);
const near = new IntersectionObserver(
  es =>
    es.forEach(async ({ isIntersecting, target }) => {
      if (!isIntersecting || sheets.has(target)) return;
      const p = posters[target.dataset.i];
      sheets.set(target, null);
      if (calm) return loadFont(face(p)).catch(() => {});
      const it = await live(target, p.id).catch(() => null);
      if (sheets.has(target)) sheets.set(target, it);
      else drop(it);
    }),
  { rootMargin: '300px' },
);
const far = new IntersectionObserver(
  es =>
    es.forEach(({ isIntersecting, target }) => {
      if (!isIntersecting && sheets.has(target)) {
        drop(sheets.get(target));
        sheets.delete(target);
      }
    }),
  { rootMargin: '1600px' },
);
document.querySelectorAll('.sheet').forEach(s => {
  near.observe(s);
  far.observe(s);
});

/* ---- films, played in a window of their own */
for (const [id, list] of [
  ['shorts', shorts],
  ['reel', films],
])
  $(id).innerHTML = list
    .map(
      ([f, n, t]) =>
        `<article><div class="film"><img src="assets/teasers/${f}.webp" alt="" loading="lazy" width="1080" height="1920"><button data-f="${f}" aria-label="Play the ${n} film, with sound"></button><i></i></div><h3>${n}</h3><p>${t}</p></article>`,
    )
    .join('');
let now = null;
addEventListener('click', e => {
  const b = e.target.closest('[data-f]');
  if (!b) return;
  const [f, n, t] = [...shorts, ...films].find(x => x[0] === b.dataset.f),
    v = document.createElement('video');
  Object.assign(v, { src: `teasers/${f}.mp4`, controls: true, playsInline: true, poster: `assets/teasers/${f}.webp` });
  $('filmName').textContent = n;
  $('filmText').textContent = t;
  $('filmFile').href = `teasers/${f}.mp4`;
  $('film').prepend(v);
  now = v;
  $('film').showModal();
  v.play().catch(() => {});
});
$('filmShut').onclick = () => $('film').close();
$('film').addEventListener('close', () => {
  now?.pause();
  now?.remove();
  now = null;
});

/* ---- the wall: put it in order, by colour, or shuffle it */
$('grid').innerHTML = hall
  .map(
    ([f, n], i) =>
      `<button data-i="${i}" aria-label="Open the ${n} poster" style="view-transition-name:p${i}"><img src="assets/posters/${f}.webp" alt="" loading="lazy" width="1200" height="1696"></button>`,
  )
  .join('');
const arrange = how => {
  const g = $('grid'),
    b = [...g.children],
    key = { order: x => +x.dataset.i, colour: x => hall[x.dataset.i][3] }[how],
    mixd = b
      .map(x => [x, key ? key(x) : Math.random()])
      .sort((x, y) => x[1] - y[1])
      .map(x => x[0]);
  const go = () => g.append(...mixd);
  if (document.startViewTransition && !calm) document.startViewTransition(go);
  else go();
};
$('sorts').addEventListener('click', e => {
  const b = e.target.closest('button');
  if (!b) return;
  [...$('sorts').children].forEach(x => x.setAttribute('aria-pressed', x === b));
  arrange(b.dataset.how);
});
$('grid').addEventListener('click', e => {
  const b = e.target.closest('button');
  if (b) show(hall[b.dataset.i][0].slice(3));
});

/* ---- one large view for both series; its address can be shared */
const all = [...posters.map(p => p.id), ...hall.map(h => h[0].slice(3))];
let at = '',
  big = null,
  visit = 0;
async function show(id, seed = 7) {
  const me = ++visit,
    p = posters.find(x => x.id === id),
    h = hall.find(x => x[0].slice(3) === id);
  if (!p && !h) return;
  at = id;
  drop(big);
  big = null;
  const im = $('bigImg'),
    base = p ? `posters/happening-anyway/${id}` : `posters/${h[0]}`;
  im.src = p ? `assets/live/${id}.webp` : `assets/posters/${h[0]}.webp`;
  im.alt = `${p?.name ?? h[1]} poster`;
  $('bigName').textContent = p?.name ?? h[1];
  $('bigName').style.fontFamily = p ? `"${p.face}",sans-serif` : '';
  $('bigText').textContent = p ? `${p.lines.join(' ')} ${calm ? '' : p.hint + '.'}` : h[2];
  $('bigFull').href = base + '.png';
  const first = seed === 7 ? '' : ' (first version)'; // the files were made from that one
  const film = p ? 'happening-anyway/' + id : films.find(f => f[1] === h[1])?.[0];
  $('bigLinks').innerHTML =
    (film ? `<button class="pill" data-f="${film}">Play the film</button>` : '') +
    `<a href="${base}.pdf">A3 PDF for printing${first}</a><a href="${base}.png">Full-size PNG, 3369 × 4761${first}</a>` +
    (h?.[4] ? `<a href="social/${h[4]}-post.png">Social post</a><a href="social/${h[4]}-story.png">Story</a>` : '');
  $('make').hidden = !p || p.fixed;
  $('hang').hidden = seed === 7; // the first version hangs on the page already
  $('hang').disabled = false;
  $('makeSay').textContent = '';
  if (!$('big').open) $('big').showModal();
  $('big').scrollTop = 0;
  history.replaceState(null, '', '#' + id + (seed === 7 ? '' : '/' + seed));
  if (p) {
    const it = await live($('bigFull'), id, { seed, cap: 2 }).catch(() => null);
    if (me !== visit || !$('big').open) drop(it);
    else big = it;
  } else {
    const full = new Image();
    full.src = `assets/posters/full/${h[0]}.webp`;
    full
      .decode()
      .then(() => {
        if (me === visit) im.src = full.src;
      })
      .catch(() => {});
  }
}
const seedOf = text => (/^[1-9]\d{0,6}$/.test(text ?? '') && +text <= 2e6 ? +text : 7);
const step = n => show(all[(all.indexOf(at) + n + all.length) % all.length]);
$('bigFull').addEventListener('click', e => {
  if (posters.some(p => p.id === at)) e.preventDefault();
});
$('prev').onclick = () => step(-1);
$('next').onclick = () => step(1);
$('shut').onclick = () => $('big').close();
$('again').onclick = () => show(at, 8 + Math.floor(Math.random() * 1e6));
$('keep').onclick = async () => {
  const b = $('keep'),
    was = b.textContent;
  b.disabled = true;
  b.textContent = 'Drawing it…';
  await new Promise(r => setTimeout(r, 60));
  try {
    const c = document.createElement('canvas'),
      it = await mount(c, at, { seed: big?.seed ?? 7, scale: touch ? 2 : 3, still: true });
    it.frame(0);
    const blob = await new Promise(r => c.toBlob(r));
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = `${at}-${big?.seed ?? 7}.png`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 9000);
    b.textContent = was;
  } catch {
    b.textContent = 'Couldn’t save it. Try again';
  }
  b.disabled = false;
};
$('big').addEventListener('close', () => {
  visit++;
  drop(big);
  big = null;
  history.replaceState(null, '', location.pathname);
});
addEventListener('keydown', e => {
  if (!$('big').open || $('film').open) return;
  if (e.key === 'ArrowLeft') step(-1);
  if (e.key === 'ArrowRight') step(1);
});
$('posters').addEventListener('click', e => {
  const b = e.target.closest('[data-open]');
  if (b) show(b.dataset.open);
});

/* ---- the shared wall: the server keeps a name and a number for each poster, and this page draws it again from those */
const ask = async (path, data) => {
  const r = await fetch(
      'api/' + path,
      data && { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(data) },
    ),
    back = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(back.error ?? 'The site didn’t answer. Please try again in a minute.');
  return back;
};
let drawing = Promise.resolve(),
  oldest;
const hungNear = new IntersectionObserver(
  es =>
    es.forEach(({ isIntersecting, target }) => {
      if (!isIntersecting) return;
      hungNear.unobserve(target);
      const [id, seed] = target.dataset.hung.split('/'),
        c = document.createElement('canvas');
      drawing = drawing // one at a time, so the page stays quick
        .then(async () => {
          const it = await mount(c, id, {
            seed: +seed,
            still: true,
            scale: Math.min(0.5, (target.clientWidth * Math.min(2, devicePixelRatio || 1)) / W),
          });
          it.frame(0);
          target.firstElementChild.append(c);
          it.free();
          await new Promise(r => setTimeout(r, 30));
        })
        .catch(() => {});
    }),
  { rootMargin: '300px' },
);
const tile = ({ poster, seed }) => {
  const p = posters.find(x => x.id === poster),
    b = document.createElement('button');
  b.dataset.hung = `${poster}/${seed}`;
  b.innerHTML = `<span style="background:${p.ground}"></span>${p.name}<small>No. ${seed}</small>`;
  hungNear.observe(b);
  return b;
};
// empty frames keep the room free, so a link to something further down lands where it should
$('tiles').innerHTML = '<div aria-hidden="true"><span></span>&nbsp;<small>&nbsp;</small></div>'.repeat(12);
async function readWall() {
  try {
    const { kept, more } = await ask('wall' + (oldest ? '?before=' + oldest : ''));
    const tiles = kept.filter(k => posters.some(p => p.id === k.poster)).map(tile);
    if (!oldest) $('tiles').replaceChildren();
    $('tiles').append(...tiles);
    if (oldest) tiles[0]?.focus();
    oldest = kept.at(-1)?.id;
    $('older').hidden = !more;
    $('tilesSay').textContent = $('tiles').children.length
      ? ''
      : 'Nothing hangs here yet. Open a poster above, draw another and hang the first one.';
  } catch (e) {
    $('tilesSay').textContent = 'The wall can’t be reached just now.';
  }
}
$('older').onclick = readWall;
$('tiles').addEventListener('click', e => {
  const b = e.target.closest('[data-hung]');
  if (!b) return;
  const [id, seed] = b.dataset.hung.split('/');
  show(id, +seed);
});
$('hang').onclick = async () => {
  const seed = big?.seed,
    poster = at;
  if (!seed) return;
  $('hang').disabled = true;
  try {
    const { already } = await ask('wall', { poster, seed });
    if (!already) $('tiles').prepend(tile({ poster, seed }));
    $('tilesSay').textContent = '';
    if (at === poster && big?.seed === seed)
      $('makeSay').textContent = already
        ? 'Somebody hung this one before you.'
        : 'It’s on the wall. The address of this page now leads straight to it.';
  } catch (e) {
    $('hang').disabled = false;
    if (at === poster) $('makeSay').textContent = e.message;
  }
};
// read the wall only when somebody gets near it
new IntersectionObserver(
  ([e], o) => {
    if (!e.isIntersecting) return;
    o.disconnect();
    readWall();
  },
  { rootMargin: '800px' },
).observe($('kept'));

/* ---- writing to me: the robot check is fetched once somebody starts on the form */
let robot = null;
const say = (text, bad) => {
  $('sent').textContent = text;
  $('sent').classList.toggle('bad', !!bad);
};
const check = () =>
  (robot ??= new Promise((done, fail) => {
    const s = document.createElement('script');
    s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';
    s.onload = () =>
      done(
        turnstile.render('#check', {
          sitekey: $('form').dataset.key,
          action: 'message',
          theme: 'light',
          size: 'flexible',
          'error-callback': () => true,
        }),
      );
    s.onerror = () => {
      robot = null;
      s.remove();
      fail(new Error('The robot check didn’t load. Please turn off any blocker for this page and try again.'));
    };
    document.head.append(s);
  }));
$('form').addEventListener('focusin', () => check().catch(() => {}), { once: true });
$('form').addEventListener('submit', async e => {
  e.preventDefault();
  const b = $('send');
  b.disabled = true;
  say('Sending…');
  try {
    const id = await check();
    for (let n = 0; n < 40 && !turnstile.getResponse(id); n++) await new Promise(r => setTimeout(r, 250));
    const token = turnstile.getResponse(id);
    if (!token) throw new Error('Please finish the robot check above the button, then send it again.');
    const { name, email, body } = Object.fromEntries(new FormData($('form')));
    try {
      await ask('message', { name, email, body, token });
    } finally {
      turnstile.reset(id); // a token works once
    }
    $('form').reset();
    say('Thank you, it arrived.');
  } catch (e) {
    say(e.message, true);
  }
  b.disabled = false;
});

/* ---- halftone, with a light that follows the pointer */
const cv = $('dots'),
  g = cv.getContext('2d');
let lx = -0.5,
  ly = -0.6;
const draw = () => {
  const cell = +$('cell').value,
    deg = +$('turn').value,
    slip = +$('slip').value,
    S = (cv.width = cv.height = Math.min(1400, Math.round(cv.clientWidth * Math.min(2, devicePixelRatio || 1))));
  $('cellOut').textContent = cell;
  $('turnOut').textContent = deg + '°';
  $('slipOut').textContent = slip;
  const k = S / 700,
    a = (deg * Math.PI) / 180,
    c = Math.cos(a),
    s = Math.sin(a),
    R = 265,
    X = 350,
    Y = 350,
    lz = Math.sqrt(Math.max(0.05, 1 - lx * lx - ly * ly));
  g.scale(k, k);
  g.fillStyle = '#9fe3c4';
  g.fillRect(0, 0, 700, 700);
  g.fillStyle = '#ff9ccb';
  g.beginPath();
  g.arc(X + slip, Y + slip * 0.8, R, 0, 7);
  g.fill();
  g.save();
  g.beginPath();
  g.arc(X, Y, R, 0, 7);
  g.clip();
  g.fillStyle = '#2337c8';
  g.beginPath();
  const n = Math.ceil(R / cell) + 2;
  for (let i = -n; i <= n; i++)
    for (let j = -n; j <= n; j++) {
      const x = (i * c - j * s) * cell,
        y = (i * s + j * c) * cell,
        d = Math.hypot(x, y) / R;
      if (d > 1.12) continue;
      const z = Math.sqrt(Math.max(0, 1 - d * d)),
        l = Math.max(0, (lx * x) / R + (ly * y) / R + lz * z),
        r = cell * 0.74 * Math.sqrt(Math.min(1, Math.max(0, 1.02 - l * 1.12)));
      if (r > 0.4) {
        g.moveTo(X + x + r, Y + y);
        g.arc(X + x, Y + y, r, 0, 7);
      }
    }
  g.fill();
  g.restore();
};
for (const id of ['cell', 'turn', 'slip']) $(id).addEventListener('input', draw);
cv.addEventListener('pointermove', e => {
  const b = cv.getBoundingClientRect();
  lx = (((e.clientX - b.left) / b.width) * 2 - 1) * 0.95;
  ly = (((e.clientY - b.top) / b.height) * 2 - 1) * 0.95;
  const m = Math.hypot(lx, ly);
  if (m > 0.92) {
    lx *= 0.92 / m;
    ly *= 0.92 / m;
  }
  draw();
});
const ro = new ResizeObserver(draw);
ro.observe(cv);

loadFont('Syne').catch(() => {}); // the heading of the series
feature(0);
const [want, version] = location.hash.slice(1).split('/');
if (all.includes(want)) show(want, seedOf(version));
