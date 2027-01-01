// Writes the live posters to ../posters/happening-anyway as PNG and PDF, 3369 x 4761. Needs: npm install playwright
// node live.cjs [folder to write to] [names, separated by commas; all of them if left out]
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');

const ROOT = path.join(__dirname, '..');
const OUT = path.join(process.argv[2] || ROOT, 'posters/happening-anyway');
const TYPE = { '.html': 'text/html', '.js': 'text/javascript', '.woff2': 'font/woff2', '.png': 'image/png' };

const server = http.createServer((request, reply) => {
  const file = path.join(ROOT, path.normalize(new URL(request.url, 'http://x').pathname));
  fs.readFile(file, (error, body) => {
    reply.writeHead(error ? 404 : 200, { 'content-type': TYPE[path.extname(file)] || 'application/octet-stream' });
    reply.end(body);
  });
});

async function print(browser, base, id) {
  const page = await browser.newPage();
  await page.goto(`${base}/live/print.html?id=${id}&scale=3`);
  await page.waitForFunction('window.done', null, { timeout: 90000 });
  console.log(id, await page.evaluate('done'));
  const url = await page.evaluate(() => document.getElementById('c').toDataURL());
  fs.writeFileSync(`${OUT}/${id}.png`, Buffer.from(url.split(',')[1], 'base64'));
  await page.setContent(`<style>@page{size:1123px 1587px;margin:0}body{margin:0}img{display:block;width:1123px;height:1587px}</style><img src="${url}">`);
  await page.waitForFunction(() => document.images[0].complete);
  await page.pdf({ path: `${OUT}/${id}.pdf`, width: '1123px', height: '1587px', printBackground: true, pageRanges: '1' });
  await page.close();
}

server.listen(0, async () => {
  const base = `http://localhost:${server.address().port}`;
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const first = await browser.newPage();
  await first.goto(`${base}/live/print.html`);
  const all = await first.evaluate(() => import('./live.js').then(live => live.posters.map(poster => poster.id)));
  const queue = process.argv[3] ? process.argv[3].split(',') : all;
  const work = async () => {
    while (queue.length) await print(browser, base, queue.shift());
  };
  await Promise.all([work(), work(), work()]);
  await browser.close();
  server.close();
});
