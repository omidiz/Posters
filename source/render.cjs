// Turns the pages in pages/ into the files in ../posters and ../social. Needs: npm install playwright
const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const D = __dirname, OUT = process.argv[2] || path.join(D, '..');
const face = (n, f, w) => `@font-face{font-family:'${n}';font-weight:${w};src:url(data:font/woff2;base64,${fs.readFileSync(`${D}/fonts/${f}.woff2`).toString('base64')})}`;
const css = face('Modak', 'modak', 400) + face('Asap Condensed', 'asap-condensed-latin-500-normal', 500) + face('Asap Condensed', 'asap-condensed-latin-700-normal', 700);
const A3 = { Main: '01-wax', Sardine: '02-sardine-supper', LateShow: '03-late-show', Ripe: '04-ripe', Sunny: '05-sunny', Spiky: '06-spiky', YourMove: '07-your-move', Dance: '08-dance-till-ten', Loud: '09-loud-gig', LowNotes: '10-low-notes-concert', Macbeth: '11-macbeth-theatre', HaHa: '12-ha-ha-comedy', PlainTalk: '13-plain-talk-conference', Knotty: '14-knotty-conference', Look: '15-look-exhibition', BookFair: '16-book-fair' };
const SOCIAL = { Loud: 'loud', LowNotes: 'low-notes', Macbeth: 'macbeth', HaHa: 'ha-ha', PlainTalk: 'plain-talk', Knotty: 'knotty', Look: 'look', BookFair: 'book-fair' };
const jobs = Object.entries(A3).map(([page, out]) => ({ page, out: `posters/${out}`, w: 1123, h: 1587, scale: 3, pdf: true }));
for (const [page, out] of Object.entries(SOCIAL)) for (const [kind, h] of [['Post', 1350], ['Story', 1920]])
  jobs.push({ page: page + kind, out: `social/${out}-${kind.toLowerCase()}`, w: 1080, h, scale: 1 });

(async () => {
  for (const d of ['posters', 'social']) fs.mkdirSync(path.join(OUT, d), { recursive: true });
  const browser = await chromium.launch();
  const work = async () => {
    while (jobs.length) {
      const j = jobs.shift(), tmp = `${D}/pages/${j.page}.print.html`;
      const body = fs.readFileSync(`${D}/pages/${j.page}.dc.html`, 'utf8').match(/<\/helmet>([\s\S]*)<\/x-dc>/)[1];
      fs.writeFileSync(tmp, `<meta charset=utf-8><style>${css}@page{size:${j.w}px ${j.h}px;margin:0}body{margin:0;-webkit-print-color-adjust:exact}</style>${body}`);
      const p = await browser.newPage({ viewport: { width: j.w, height: j.h }, deviceScaleFactor: j.scale });
      await p.goto('file://' + tmp);
      await p.evaluate(() => document.fonts.ready);
      await p.screenshot({ path: path.join(OUT, j.out + '.png') });
      if (j.pdf) await p.pdf({ path: path.join(OUT, j.out + '.pdf'), width: j.w + 'px', height: j.h + 'px', printBackground: true });
      await p.close();
      fs.unlinkSync(tmp);
    }
  };
  await Promise.all([work(), work(), work(), work()]);
  await browser.close();
})();
