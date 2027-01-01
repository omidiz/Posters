// Used by every function in ../functions
export const LIVE = [
  'wind',
  'starlings',
  'ants',
  'thunder',
  'waggle-dance',
  'long-shadows',
  'fireflies',
  'yawn',
  'low-tide',
  'frost',
  'eclipse',
]; // the ones that can be drawn again

export const HEADERS = {
  'cache-control': 'no-store',
  'x-content-type-options': 'nosniff',
  'referrer-policy': 'strict-origin-when-cross-origin',
  'strict-transport-security': 'max-age=31536000; includeSubDomains',
  'content-security-policy': "default-src 'none'; frame-ancestors 'none'",
};
export const json = (data, status = 200, more = {}) =>
  Response.json(data, { status, headers: { ...HEADERS, ...more } });
export const no = (status, error) => json({ error }, status);

const hex = bytes => [...new Uint8Array(bytes)].map(b => b.toString(16).padStart(2, '0')).join('');
export const hash = async text => hex(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text)));

/* ---- only this site may write, in small pieces of JSON */
export async function body(request) {
  if (request.headers.get('origin') !== new URL(request.url).origin)
    return [null, no(403, 'Please use the page itself.')];
  if (!/^application\/json\b/.test(request.headers.get('content-type') ?? ''))
    return [null, no(415, 'That isn’t JSON.')];
  const text = await request.text();
  if (text.length > 12000) return [null, no(413, 'That’s too long.')];
  try {
    const data = JSON.parse(text);
    if (data && typeof data === 'object' && !Array.isArray(data)) return [data, null];
  } catch {}
  return [null, no(400, 'That didn’t arrive in one piece. Please try again.')];
}

/* ---- messages go after a year, as the page promises, and yesterday's counts with them */
export const tidy = env =>
  env.DB.batch([
    env.DB.prepare("delete from messages where sent < datetime('now', '-1 year')"),
    env.DB.prepare("delete from visits where day < date('now')"),
  ]);

/* ---- counts what one visitor does in a day, without keeping who they are */
export async function tooMany(request, env, what, most) {
  const day = new Date().toISOString().slice(0, 10),
    who = (await hash([env.SALT, day, what, request.headers.get('cf-connecting-ip') ?? ''].join('|'))).slice(0, 32);
  const { n } = await env.DB.prepare(
    'insert into visits (who, day) values (?, ?) on conflict do update set n = n + 1 returning n',
  )
    .bind(who, day)
    .first();
  return n > most;
}
