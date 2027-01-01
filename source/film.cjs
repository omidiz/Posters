// Draws a ten-second film of a live poster, frame by frame, without sound. Needs: npm install playwright, and ffmpeg
// node film.cjs wind          writes wind-silent.mp4, and wind.json: what happened when, for film_sound.py
// node film.cjs wind sheet    writes wind-sheet.png, with 24 moments from it
const http = require('http'),
  fs = require('fs'),
  path = require('path');
const { spawn } = require('child_process');
const { chromium } = require('playwright');

const ROOT = path.join(__dirname, '..');
const TYPE = { '.html': 'text/html', '.js': 'text/javascript', '.woff2': 'font/woff2', '.png': 'image/png' };
const [id, mode] = process.argv.slice(2);
const out = name => path.join(__dirname, `${id}${name}`);

const encoder = () =>
  spawn(
    'ffmpeg',
    [
      '-y',
      '-loglevel',
      'error',
      '-f',
      'rawvideo',
      '-pix_fmt',
      'rgba',
      '-s',
      '1080x1920',
      '-r',
      '30',
      '-i',
      '-',
      '-vf',
      'scale=out_color_matrix=bt709:out_range=tv',
      '-c:v',
      'libx264',
      '-preset',
      'medium',
      '-crf',
      '17',
      '-maxrate',
      '12M',
      '-bufsize',
      '16M',
      '-pix_fmt',
      'yuv420p',
      '-colorspace',
      'bt709',
      '-color_primaries',
      'bt709',
      '-color_trc',
      'bt709',
      out('-silent.mp4'),
    ],
    { stdio: ['pipe', 'inherit', 'inherit'] },
  );

(async () => {
  const ffmpeg = mode === 'sheet' ? null : encoder();
  const server = http
    .createServer((request, reply) => {
      if (request.method === 'POST') {
        const parts = [];
        request.on('data', part => parts.push(part));
        request.on('end', () => {
          const done = () => reply.end();
          if (ffmpeg.stdin.write(Buffer.concat(parts))) done();
          else ffmpeg.stdin.once('drain', done);
        });
        return;
      }
      const file = path.join(ROOT, path.normalize(new URL(request.url, 'http://x').pathname));
      fs.readFile(file, (error, body) => {
        reply.writeHead(error ? 404 : 200, { 'content-type': TYPE[path.extname(file)] || 'application/octet-stream' });
        reply.end(body);
      });
    })
    .listen(0);
  await new Promise(done => server.once('listening', done));

  const browser = await chromium.launch({
    args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'],
  });
  const page = await browser.newPage();
  page.on('pageerror', error => console.log(id, error.message));
  await page.goto(`http://localhost:${server.address().port}/live/film.html?id=${id}&wait`);
  await page.waitForFunction('window.ready', null, { timeout: 60000 });
  if ((await page.evaluate('ready')) !== 'ok') throw new Error(await page.evaluate('ready'));

  if (mode === 'sheet') {
    const url = await page.evaluate(() => {
      const from = document.getElementById('c'),
        sheet = document.createElement('canvas'),
        g = sheet.getContext('2d');
      sheet.width = 8 * 248 - 8;
      sheet.height = 3 * 435 - 8;
      for (let k = 0, n = 0; k < 300; k++) {
        film.frame(k);
        if (k < Math.round((n * 299) / 23)) continue;
        g.drawImage(from, (n % 8) * 248, Math.floor(n / 8) * 435, 240, 427);
        n++;
      }
      return sheet.toDataURL();
    });
    fs.writeFileSync(out('-sheet.png'), Buffer.from(url.split(',')[1], 'base64'));
  } else {
    await page.evaluate(async () => {
      const g = document.getElementById('c').getContext('2d');
      let sent; // one picture travels while the next is drawn; as a Blob it goes six times as fast as plain bytes
      for (let k = 0; k < 300; k++) {
        film.frame(k);
        const picture = new Blob([g.getImageData(0, 0, 1080, 1920).data]);
        await sent;
        sent = fetch('/', { method: 'POST', body: picture });
      }
      await sent;
    });
    ffmpeg.stdin.end();
    await new Promise(done => ffmpeg.once('close', done));
    fs.writeFileSync(out('.json'), JSON.stringify(await page.evaluate(() => film.told)));
  }
  await browser.close();
  server.close();
})().catch(error => {
  console.log(id, String(error));
  process.exit(1);
});
