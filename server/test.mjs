// Checks the site's server from outside: node server/test.mjs <address> [local]
// With "local" it also writes: use that on a copy started with `wrangler pages dev dist`, never on the real site.
const [base = 'http://localhost:8788', mode] = process.argv.slice(2),
  local = mode === 'local';
let failed = 0;
const is = (what, got, want) => {
  const ok = want instanceof RegExp ? want.test(got) : got === want;
  if (!ok) failed++;
  console.log(ok ? 'ok   ' : 'FAIL ', what, ok ? '' : `: got ${JSON.stringify(got)}, wanted ${want}`);
};
const call = (path, { data, raw, ...o } = {}) =>
  fetch(base + path, {
    redirect: 'manual',
    ...o,
    ...((data || raw) && { method: o.method ?? 'POST', body: raw ?? JSON.stringify(data) }),
    headers: { ...((data || raw) && { 'content-type': 'application/json', origin: base }), ...o.headers },
  });
const status = async (what, want, path, o) => is(what, (await call(path, o)).status, want);

/* ---- pages and headers */
const home = await call('/'),
  csp = home.headers.get('content-security-policy') ?? '';
is('the page is there', home.status, 200);
is('only its own scripts run', csp, /script-src 'self' https:\/\/challenges\.cloudflare\.com;/);
is('nobody can frame it', csp, /frame-ancestors 'none'/);
is('browsers stay on https', home.headers.get('strict-transport-security') ?? '', /max-age=31536000/);
is('types are not guessed', home.headers.get('x-content-type-options'), 'nosniff');
is(
  'fonts are kept for a year',
  (await call('/assets/fonts/modak.woff2')).headers.get('cache-control'),
  'public, max-age=31536000, immutable',
);
await status('a wrong address says so', 404, '/no-such-poster');
for (const f of [
  'robots.txt',
  'sitemap.xml',
  'site.webmanifest',
  'assets/icon-512.png',
  'assets/share.jpg',
  'live/lichen-age.png',
])
  await status(f, 200, '/' + f);
for (const f of [
  'server/shared.js',
  'server/schema.sql',
  'wrangler.toml',
  '.dev.vars',
  'source/make.sh',
  '.git/config',
  'functions/api/inbox.js',
])
  await status(f + ' stays private', 404, '/' + f);

/* ---- videos in pieces */
const film = '/teasers/happening-anyway/wind.mp4',
  whole = Buffer.from(await (await call(film)).arrayBuffer()),
  piece = async range => {
    const r = await call(film, { headers: { range } });
    return [r.status, r.headers.get('content-range'), Buffer.from(await r.arrayBuffer())];
  };
for (const [range, from, to] of [
  ['bytes=0-1', 0, 1],
  ['bytes=1000000-1999999', 1000000, 1999999],
  ['bytes=-500', whole.length - 500, whole.length - 1],
  [`bytes=${whole.length - 9}-`, whole.length - 9, whole.length - 1],
  ['bytes=5-99999999999', 5, whole.length - 1],
]) {
  const [s, told, bytes] = await piece(range);
  is(
    `video ${range}`,
    `${s} ${told} ${bytes.equals(whole.subarray(from, to + 1))}`,
    `206 bytes ${from}-${to}/${whole.length} true`,
  );
}
is('a piece past the end', (await piece(`bytes=${whole.length}-`))[0], 416);
is('a piece that runs backwards', (await piece('bytes=9-2'))[0], 416);
is('nonsense gets the whole film', (await piece('bytes=a-b'))[0], 200);
await status('a film that is not there', 404, '/teasers/none.mp4');
await status('films cannot be written', 405, film, { method: 'PUT' });
is('a cover is a picture', (await call('/teasers/sunny-cover.png')).headers.get('content-type'), 'image/png');

/* ---- what the server must refuse */
await status('the database answers', 200, '/api/health');
await status('nothing else is there', 404, '/api/secrets');
await status('another site cannot write', 403, '/api/wall', {
  data: { poster: 'wind', seed: 5 },
  headers: { origin: 'https://example.com' },
});
await status('nor can a request from nowhere', 403, '/api/wall', {
  data: { poster: 'wind', seed: 5 },
  headers: { origin: '' },
});
await status('a plain form is refused', 415, '/api/wall', {
  raw: 'poster=wind',
  headers: { 'content-type': 'text/plain' },
});
for (const raw of ['{', '[]', 'null', '7']) await status(`broken JSON ${raw}`, 400, '/api/wall', { raw });
await status('too much at once', 413, '/api/wall', { raw: JSON.stringify({ poster: 'x'.repeat(13000) }) });
for (const data of [
  {},
  { poster: 'mona-lisa', seed: 5 },
  { poster: 'lichen', seed: 5 },
  { poster: 'wind', seed: '5' },
  { poster: 'wind', seed: 1.5 },
  { poster: 'wind', seed: 0 },
  { poster: 'wind', seed: 2000001 },
  { poster: "wind'; drop table wall;--", seed: 5 },
])
  await status(`no such poster ${JSON.stringify(data)}`, 400, '/api/wall', { data });
for (const q of ['x', '-1', '1.5', '0']) await status(`no such page ${q}`, 400, '/api/wall?before=' + q);
const good = { name: 'A', email: 'a@example.com', body: 'Hello there', token: 'XXXX.DUMMY.TOKEN.XXXX' };
for (const [what, more] of [
  ['no name', { name: ' ' }],
  ['a name that is an object', { name: {} }],
  ['a bad address', { email: 'a@b' }],
  ['two addresses', { email: 'a@example.com, b@example.com' }],
  ['a new line in the address', { email: 'a@example.com\nBcc:b@example.com' }],
  ['no message', { body: '' }],
  ['a very long message', { body: 'x'.repeat(4001) }],
])
  await status(`message with ${what}`, 400, '/api/message', { data: { ...good, ...more } });
await status('the inbox is locked', 401, '/api/inbox');
await status('and a wrong key does not open it', 401, '/api/inbox', { headers: { authorization: 'Bearer wrong' } });

if (!local) await status('a robot is turned away', 403, '/api/message', { data: good });
else {
  /* ---- writing, on a local copy */
  const seed = 1 + Math.floor(Math.random() * 1.9e6),
    hang = s => call('/api/wall', { data: { poster: 'wind', seed: s } });
  is('hang a poster', (await hang(seed)).status, 201);
  const twice = await hang(seed);
  is('hang it twice', `${twice.status} ${(await twice.json()).already}`, '200 true');
  const top = await (await call('/api/wall')).json();
  is('it comes first', `${top.kept[0].poster} ${top.kept[0].seed}`, `wind ${seed}`);
  const many = [];
  for (let i = 1; i <= 12; i++) many.push((await hang(seed + i)).status);
  is('a dozen a day, then no more', many.join(' '), '201 201 201 201 201 201 201 201 201 201 429 429');
  const first = await (await call('/api/wall')).json(),
    next = await (await call('/api/wall?before=' + first.kept.at(-1).id)).json();
  is('twelve to a page', first.kept.length, 12);
  is(
    'and the next page goes on',
    next.kept.every(k => k.id < first.kept.at(-1).id),
    true,
  );

  const nasty = '<img src=x onerror=alert(1)> \u{1F41C} "; drop table messages;--';
  is('a message arrives', (await call('/api/message', { data: { ...good, body: nasty } })).status, 201);
  const key = { authorization: 'Bearer local-key' },
    box = async () => (await (await call('/api/inbox', { headers: key })).json()).messages,
    got = (await box())[0];
  is('exactly as written', got.body, nasty);
  await status('it can be marked', 200, '/api/inbox', { data: { id: got.id, seen: true }, headers: key });
  is('and stays marked', (await box())[0].seen, 1);
  await status('it can be thrown away', 200, '/api/inbox?id=' + got.id, { method: 'DELETE', headers: key });
  is(
    'and is gone',
    (await box()).some(m => m.id === got.id),
    false,
  );
  const more = [];
  for (let i = 0; i < 5; i++) more.push((await call('/api/message', { data: good })).status);
  is('five messages a day', more.join(' '), '201 201 201 201 429');
  const tries = [];
  for (let i = 0; i < 20; i++)
    tries.push((await call('/api/inbox', { headers: { authorization: 'Bearer guess' + i } })).status);
  is('guessing the key stops working', tries.at(-1), 429);
}
console.log(failed ? `${failed} failed` : 'All fine');
process.exit(failed ? 1 : 0);
