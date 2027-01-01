// Reading the messages, for whoever has the key. GET lists them; POST {id, seen} marks one; DELETE ?id=<id> throws one away.
import { json, no, hash, body, tooMany } from '../../server/shared.js';

export async function onRequest({ request, env }) {
  const given = (request.headers.get('authorization') ?? '').replace(/^Bearer /, ''),
    [a, b] = await Promise.all([hash(given), hash(env.INBOX_KEY ?? crypto.randomUUID())]); // compare hashes, so the time it takes says nothing
  if (!given || a !== b)
    return (await tooMany(request, env, 'inbox', 20))
      ? no(429, 'Too many tries. Come back tomorrow.')
      : no(401, 'That’s not the key.');

  if (request.method === 'GET') {
    const { results } = await env.DB.prepare(
      'select id, name, email, body, sent, seen from messages order by id desc limit 200',
    ).all();
    return json({ messages: results });
  }
  if (request.method === 'POST') {
    const [data, refused] = await body(request);
    if (refused) return refused;
    if (!Number.isInteger(data.id)) return no(400, 'Which one?');
    await env.DB.prepare('update messages set seen = ? where id = ?')
      .bind(data.seen ? 1 : 0, data.id)
      .run();
    return json({ ok: true });
  }
  if (request.method === 'DELETE') {
    const id = Number(new URL(request.url).searchParams.get('id'));
    if (!Number.isInteger(id) || id < 1) return no(400, 'Which one?');
    await env.DB.prepare('delete from messages where id = ?').bind(id).run();
    return json({ ok: true });
  }
  return no(405, 'Not like that.');
}
