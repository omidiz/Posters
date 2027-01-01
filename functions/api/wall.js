// The wall of kept posters. GET ?before=<id> reads it, newest first; POST {poster, seed} hangs one more.
import { LIVE, json, no, body, tidy, tooMany } from '../../server/shared.js';
const PAGE = 12;

export async function onRequestGet({ request, env, waitUntil }) {
  const before = Number(new URL(request.url).searchParams.get('before') ?? Number.MAX_SAFE_INTEGER);
  if (!Number.isSafeInteger(before) || before < 1) return no(400, 'There’s no such page.');
  waitUntil(tidy(env));
  const { results } = await env.DB.prepare(
    'select id, poster, seed, hung from wall where id < ? order by id desc limit ?',
  )
    .bind(before, PAGE + 1)
    .all();
  return json({ kept: results.slice(0, PAGE), more: results.length > PAGE });
}

export async function onRequestPost({ request, env }) {
  const [data, refused] = await body(request);
  if (refused) return refused;
  const { poster, seed } = data;
  if (!LIVE.includes(poster) || !Number.isInteger(seed) || seed < 1 || seed > 2000000)
    return no(400, 'There’s no such poster.');
  if (await tooMany(request, env, 'wall', 12)) return no(429, 'That’s a dozen today. Come back tomorrow for more.');
  const row = await env.DB.prepare('insert into wall (poster, seed) values (?, ?) on conflict do nothing returning id')
    .bind(poster, seed)
    .first();
  return json({ ok: true, already: !row }, row ? 201 : 200);
}
