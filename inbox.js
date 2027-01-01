// The private page that lists the messages. The key stays in this tab and is forgotten when it closes.
const $ = id => document.getElementById(id);
let key = sessionStorage.getItem('inbox') ?? '';

async function ask(method = 'GET', data, query = '') {
  const r = await fetch('api/inbox' + query, {
    method,
    headers: { authorization: 'Bearer ' + key, ...(data && { 'content-type': 'application/json' }) },
    body: data && JSON.stringify(data),
  });
  const back = await r.json().catch(() => ({}));
  if (!r.ok) throw Object.assign(new Error(back.error ?? 'The site didn’t answer.'), { status: r.status });
  return back;
}
const el = (tag, text, more = {}) => Object.assign(document.createElement(tag), { textContent: text }, more); // textContent, so a message can't bring its own HTML
const button = (text, act) => {
  const b = el('button', text, { className: 'plain' });
  b.onclick = async () => {
    b.disabled = true;
    await act().then(load, e => ($('say').textContent = e.message));
    b.disabled = false;
  };
  return b;
};
function card(m) {
  const a = el('article', '', { className: m.seen ? 'seen' : '' }),
    from = el('p', ''),
    act = el('div', '', { className: 'do' });
  from.append(
    el('a', m.email, { href: 'mailto:' + encodeURIComponent(m.email).replace('%40', '@') }),
    ', ' +
      new Date(m.sent.replace(' ', 'T') + 'Z').toLocaleString(undefined, { dateStyle: 'long', timeStyle: 'short' }),
  );
  act.append(
    button(m.seen ? 'Mark as new' : 'Mark as read', () => ask('POST', { id: m.id, seen: !m.seen })),
    button('Delete', async () => confirm(`Delete the message from ${m.name}?`) && ask('DELETE', null, '?id=' + m.id)),
  );
  a.append(el('h2', m.name), from, el('p', m.body, { className: 'body' }), act);
  return a;
}
async function load() {
  const { messages } = await ask();
  sessionStorage.setItem('inbox', key);
  $('open').hidden = true;
  const fresh = messages.filter(m => !m.seen).length;
  $('say').textContent = messages.length ? `${messages.length} in all, ${fresh} new.` : 'No messages yet.';
  $('list').replaceChildren(...messages.map(card));
}
const shut = e => {
  sessionStorage.removeItem('inbox');
  $('open').hidden = false;
  $('list').replaceChildren();
  $('say').textContent = e.message;
};
$('open').addEventListener('submit', e => {
  e.preventDefault();
  key = $('key').value.trim();
  load().catch(shut);
});
if (key) load().catch(shut);
