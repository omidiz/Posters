// The form at the foot of the page. POST {name, email, body, token}
import { json, no, body, tooMany } from '../../server/shared.js';
const clean = (x, most) =>
  typeof x === 'string'
    ? x
        .replace(/[\u0000-\u0009\u000b-\u001f\u007f]/g, '')
        .trim()
        .slice(0, most + 1)
    : '';

/* ---- asks Cloudflare Turnstile whether the token is real, new, and from this form on this site */
async function human(token, request, env) {
  if (typeof token !== 'string' || !token || token.length > 2048) return false;
  try {
    const reply = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      signal: AbortSignal.timeout(8000),
      body: JSON.stringify({
        secret: env.TURNSTILE_SECRET,
        response: token,
        remoteip: request.headers.get('cf-connecting-ip') ?? undefined,
      }),
    });
    const check = await reply.json();
    return (
      check.success === true &&
      (env.LOCAL === 'yes' || (check.action === 'message' && check.hostname === new URL(request.url).hostname))
    );
  } catch {
    return false;
  }
}

export async function onRequestPost({ request, env }) {
  const [data, refused] = await body(request);
  if (refused) return refused;
  const name = clean(data.name, 100),
    email = clean(data.email, 200),
    text = clean(data.body, 4000);
  if (!name || name.length > 100) return no(400, 'Please add your name.');
  if (email.length > 200 || !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email))
    return no(400, 'That email address doesn’t look complete.');
  if (text.length < 2) return no(400, 'The message is empty.');
  if (text.length > 4000) return no(400, 'Please keep it under 4,000 characters.');
  if (await tooMany(request, env, 'message', 5))
    return no(429, 'That’s five messages today. Please try again tomorrow.');

  if (!(await human(data.token, request, env)))
    return no(403, 'We couldn’t tell you from a robot. Please send it again.');

  await env.DB.prepare('insert into messages (name, email, body) values (?, ?, ?)').bind(name, email, text).run();
  return json({ ok: true }, 201);
}
