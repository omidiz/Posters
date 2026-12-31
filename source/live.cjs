// Writes the live posters to ../posters/happening-anyway as PNG and PDF. Needs: npm install playwright
const http = require('http'), fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..'), OUT = path.join(process.argv[2] || ROOT, 'posters/happening-anyway'), IDS = ['low-tide', 'starlings', 'thunder', 'frost', 'long-shadows', 'lichen'];
const TYPE = { '.html': 'text/html', '.js': 'text/javascript', '.woff2': 'font/woff2', '.png': 'image/png' };
const srv = http.createServer((q, r) => { const f = path.join(ROOT, path.normalize(new URL(q.url, 'http://x').pathname)); fs.readFile(f, (e, b) => { r.writeHead(e ? 404 : 200, { 'content-type': TYPE[path.extname(f)] || 'application/octet-stream' }); r.end(b); }); });
srv.listen(0, async () => {
  fs.mkdirSync(OUT, { recursive: true }); const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const work = async () => {
    while (IDS.length) {
      const id = IDS.shift(), p = await b.newPage(); await p.goto(`http://localhost:${srv.address().port}/live/print.html?id=${id}&scale=3`); await p.waitForFunction('window.done', null, { timeout: 90000 }); console.log(id, await p.evaluate('done'));
      const url = await p.evaluate(() => document.getElementById('c').toDataURL()); fs.writeFileSync(`${OUT}/${id}.png`, Buffer.from(url.split(',')[1], 'base64'));
      await p.setContent(`<style>@page{size:1123px 1587px;margin:0}body{margin:0}img{display:block;width:1123px;height:1587px}</style><img src="${url}">`); await p.waitForFunction(() => document.images[0].complete);
      await p.pdf({ path: `${OUT}/${id}.pdf`, width: '1123px', height: '1587px', printBackground: true, pageRanges: '1' }); await p.close();
    }
  };
  await Promise.all([work(), work(), work()]); await b.close(); srv.close();
});
