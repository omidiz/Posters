// Says whether the site can reach its database
import { json } from '../../server/shared.js';
export async function onRequestGet({ env }) {
  try {
    await env.DB.prepare('select 1 from wall limit 1').first();
    return json({ ok: true });
  } catch {
    return json({ ok: false }, 503);
  }
}
