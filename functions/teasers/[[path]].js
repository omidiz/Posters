// Videos in pieces. Static files come whole or not at all, and iPhones refuse to play a video that can't be asked for in parts.
export async function onRequest({ request, env }) {
  const url = new URL(request.url),
    asked = request.headers.get('range');
  if (!url.pathname.endsWith('.mp4')) return env.ASSETS.fetch(request);
  if (request.method !== 'GET' && request.method !== 'HEAD')
    return new Response(null, { status: 405, headers: { allow: 'GET, HEAD' } });
  const file = await env.ASSETS.fetch(new Request(url, { headers: { 'accept-encoding': 'identity' } }));
  if (!file.ok || !/^video\//.test(file.headers.get('content-type') ?? ''))
    return new Response('Not found', { status: 404 });

  const headers = new Headers({
    'content-type': 'video/mp4',
    'accept-ranges': 'bytes',
    'cache-control': 'public, max-age=86400',
    'x-content-type-options': 'nosniff',
    etag: file.headers.get('etag') ?? '',
  });
  let stream = file.body,
    size = Number(file.headers.get('content-length'));
  if (!size) {
    const all = await file.arrayBuffer();
    [stream, size] = [new Blob([all]).stream(), all.byteLength];
  }
  const reply = (body, status) => new Response(request.method === 'HEAD' ? null : body, { status, headers });
  const m = /^bytes=(\d*)-(\d*)$/.exec(asked ?? '');
  if (!m || (!m[1] && !m[2])) {
    headers.set('content-length', size);
    return reply(stream.pipeThrough(new FixedLengthStream(size)), 200);
  }
  const from = m[1] ? Number(m[1]) : Math.max(0, size - Number(m[2])),
    to = m[1] && m[2] ? Math.min(Number(m[2]), size - 1) : size - 1;
  if (from > to || from >= size) {
    headers.set('content-range', `bytes */${size}`);
    await stream.cancel();
    return new Response(null, { status: 416, headers });
  }
  headers.set('content-range', `bytes ${from}-${to}/${size}`);
  headers.set('content-length', to - from + 1);
  if (request.method === 'HEAD') return reply(null, 206);

  const { readable, writable } = new FixedLengthStream(to - from + 1),
    reader = stream.getReader(),
    writer = writable.getWriter();
  (async () => {
    for (let at = 0; at <= to;) {
      const { done, value } = await reader.read();
      if (done) break;
      const end = at + value.byteLength;
      if (end > from)
        await writer.write(value.subarray(Math.max(0, from - at), Math.min(value.byteLength, to + 1 - at)));
      at = end;
    }
    await writer.close();
    await reader.cancel();
  })().catch(() => reader.cancel().catch(() => {})); // the viewer closed the window
  return reply(readable, 206);
}
