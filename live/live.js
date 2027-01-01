// Happening anyway: posters that draw themselves.
// Each one lives in its own file under posters/ and is a function of time, a random seed and the pointer,
// so the same code runs on the page and writes the print files. This file lists them and sets them going.
import { W, H, max, font, random } from './kit.js';
export { W, H };

const FONTS = {
  Hanken: 'hanken-grotesk',
  Bodoni: 'bodoni-moda',
  Instrument: 'instrument-serif',
  Shoulders: 'big-shoulders-display',
  Finger: 'covered-by-your-grace',
  Syne: 'syne',
  Ultra: 'ultra',
  Stardos: 'stardos-stencil',
  Ranchers: 'ranchers',
  Berkshire: 'berkshire-swash',
  Oi: 'oi',
  Shrikhand: 'shrikhand',
  Limelight: 'limelight',
};
const loading = {};
export const loadFont = name =>
  (loading[name] ??= new FontFace('Live ' + name, `url(${new URL(`fonts/${FONTS[name]}.woff2`, import.meta.url)})`)
    .load()
    .then(f => {
      document.fonts.add(f);
    }));

export const posters = [
  {
    id: 'wind',
    name: 'Wind',
    when: 'Washing days, mostly',
    lines: ['Hold on to something.', 'Hats are at your own risk.'],
    ground: '#55b9f3',
    ink: '#14265a',
    face: 'Live Stardos',
    still: 6,
    hint: 'Blow on the washing',
  },
  {
    id: 'starlings',
    name: 'Starlings',
    when: 'Dusk, all winter',
    lines: ['A cast of thousands, no rehearsal.', 'The falcon was not invited.'],
    ground: '#ffc894',
    ink: '#21122b',
    face: 'Live Instrument',
    still: 3.1,
    hint: 'Be the falcon',
  },
  {
    id: 'ants',
    name: 'Ants',
    when: 'Any picnic',
    lines: ['Invited by the ice cream.', 'Bringing a few thousand friends.'],
    ground: '#e9363d',
    ink: '#fff8ef',
    face: 'Live Ranchers',
    still: 8,
    hint: 'Drop some sugar',
  },
  {
    id: 'thunder',
    name: 'Thunder',
    when: 'When it’s ready',
    lines: ['Count the seconds after the flash.', 'Every three is about a kilometre.'],
    ground: '#25135c',
    ink: '#eaff3d',
    face: 'Live Shoulders',
    still: 0,
    hint: 'Tap for lightning',
  },
  {
    id: 'waggle-dance',
    name: 'Waggle dance',
    when: 'Sunny days, ten to four',
    lines: ['Straight up means towards the sun.', 'One second is about a kilometre.'],
    ground: '#ffc02e',
    ink: '#1f1408',
    face: 'Live Shrikhand',
    still: 3.1,
    hint: 'Plant a flower',
  },
  {
    id: 'long-shadows',
    name: 'Long shadows',
    when: '21 December, noon',
    lines: ['The shortest day has the tallest people.', 'Stand anywhere.'],
    ground: '#ece6f7',
    ink: '#5b46c9',
    face: 'Live Syne',
    still: 1.5,
    hint: 'Move the sun',
  },
  {
    id: 'fireflies',
    name: 'Fireflies',
    when: 'June, after dark',
    lines: ['At first they all disagree.', 'Give them a minute.'],
    ground: '#0c2f2b',
    ink: '#cdf651',
    face: 'Live Berkshire',
    still: 0,
    hint: 'Tap a beat, they’ll follow',
  },
  {
    id: 'yawn',
    name: 'Yawn',
    when: 'Any meeting after two',
    lines: ['Starts at the back, reaches the boss.', 'You may already have it.'],
    ground: '#ffb3cf',
    ink: '#3a1030',
    face: 'Live Oi',
    still: 4.6,
    hint: 'Start one',
  },
  {
    id: 'low-tide',
    name: 'Low tide',
    when: 'Twice a day',
    lines: ['Bring a bucket. Leave before', 'the sea asks for its sand back.'],
    ground: '#f0bd86',
    ink: '#8a3b1c',
    face: 'Live Bodoni',
    still: 5.2,
    hint: 'Touch the sand',
  },
  {
    id: 'frost',
    name: 'Frost',
    when: 'Until about nine',
    lines: ['One finger is all you need.', 'Everything must go by mid-morning.'],
    ground: '#c3d9e8',
    ink: '#1b2f52',
    face: 'Live Finger',
    still: 9,
    hint: 'Wipe the window',
  },
  {
    id: 'eclipse',
    name: 'Eclipse',
    when: '2 August 2027',
    lines: ['Wear the glasses. Then six minutes', 'of night, if you’re near Luxor.'],
    ground: '#0b0809',
    ink: '#ffb72b',
    face: 'Live Limelight',
    still: 0,
    hint: 'Move the moon',
  },
  {
    id: 'lichen',
    name: 'Lichen',
    when: 'Now, very slowly',
    lines: ['About a millimetre a year.', 'No need to hurry.'],
    ground: '#2e333a',
    ink: '#f59a1c',
    face: 'Live Ultra',
    fixed: true,
    still: 0,
    hint: 'Scratch it, it grows back',
  },
];

const drift = new Set(['low-tide', 'starlings', 'long-shadows', 'ants', 'yawn']); // for another seed, these also start from another moment

export async function mount(canvas, id, { seed = 7, scale: S = 1, still = false } = {}) {
  const d = { ...posters.find(p => p.id === id) },
    g = canvas.getContext('2d');
  const [{ default: make }] = await Promise.all([
    import(`./posters/${id}.js`),
    loadFont('Hanken'),
    loadFont(d.face.slice(5)),
  ]);
  canvas.width = Math.round(W * S);
  canvas.height = Math.round(H * S);
  font(g, 'Hanken', 32);
  d.whenW = g.measureText(d.when).width + 28;
  d.lineW = max(...d.lines.map(l => g.measureText(l).width)) + 28;
  const draw = await make({ rnd: random(seed), d, S, g, still, first: seed === 7 }),
    p = { x: 0, y: 0, on: false, tap: false, still },
    off = seed !== 7 && drift.has(id) ? (seed % 977) * 0.37 : 0;
  return {
    pointer: p,
    free: () => draw.free?.(),
    frame(t) {
      g.setTransform(S, 0, 0, S, 0, 0);
      g.globalAlpha = 1;
      draw(g, (still ? d.still : t) + off, p);
      p.tap = false;
    },
  };
}
