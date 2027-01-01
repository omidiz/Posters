# Posters

Twenty-eight posters drawn by code, and the website they hang on.

### **[omidi-posters.pages.dev](https://omidi-posters.pages.dev/)**

[![The opening of the website: the word Posters in the lettering of the live poster beside it, which shows four sheets blowing on a washing line](.github/site.webp)](https://omidi-posters.pages.dev/)

- **Happening anyway:** twelve live posters for events nobody organises, from a windy washing day to the eclipse of August 2027. They draw themselves in the browser, move, and react to the pointer. Each one also has a ten-second film with sound.
- **Tallow Street Hall:** sixteen halftone posters and ten animated teasers for the events of a hall that doesn't exist.
- **The website:** plain JavaScript, a small server and a database. Visitors can draw a new version of a live poster and [hang it on a wall](https://omidi-posters.pages.dev/#kept) that everybody sees.

Click a poster to open it.

<p><a href="https://omidi-posters.pages.dev/#wind"><img src="assets/live/wind.webp" width="16%" alt="wind poster"></a>
<a href="https://omidi-posters.pages.dev/#starlings"><img src="assets/live/starlings.webp" width="16%" alt="starlings poster"></a>
<a href="https://omidi-posters.pages.dev/#ants"><img src="assets/live/ants.webp" width="16%" alt="ants poster"></a>
<a href="https://omidi-posters.pages.dev/#thunder"><img src="assets/live/thunder.webp" width="16%" alt="thunder poster"></a>
<a href="https://omidi-posters.pages.dev/#waggle-dance"><img src="assets/live/waggle-dance.webp" width="16%" alt="waggle dance poster"></a>
<a href="https://omidi-posters.pages.dev/#long-shadows"><img src="assets/live/long-shadows.webp" width="16%" alt="long shadows poster"></a></p>
<p><a href="https://omidi-posters.pages.dev/#fireflies"><img src="assets/live/fireflies.webp" width="16%" alt="fireflies poster"></a>
<a href="https://omidi-posters.pages.dev/#yawn"><img src="assets/live/yawn.webp" width="16%" alt="yawn poster"></a>
<a href="https://omidi-posters.pages.dev/#low-tide"><img src="assets/live/low-tide.webp" width="16%" alt="low tide poster"></a>
<a href="https://omidi-posters.pages.dev/#frost"><img src="assets/live/frost.webp" width="16%" alt="frost poster"></a>
<a href="https://omidi-posters.pages.dev/#eclipse"><img src="assets/live/eclipse.webp" width="16%" alt="eclipse poster"></a>
<a href="https://omidi-posters.pages.dev/#lichen"><img src="assets/live/lichen.webp" width="16%" alt="lichen poster"></a></p>
<p><a href="https://omidi-posters.pages.dev/#wax"><img src="assets/posters/01-wax.webp" width="12%" alt="wax poster"></a>
<a href="https://omidi-posters.pages.dev/#sardine-supper"><img src="assets/posters/02-sardine-supper.webp" width="12%" alt="sardine supper poster"></a>
<a href="https://omidi-posters.pages.dev/#late-show"><img src="assets/posters/03-late-show.webp" width="12%" alt="late show poster"></a>
<a href="https://omidi-posters.pages.dev/#ripe"><img src="assets/posters/04-ripe.webp" width="12%" alt="ripe poster"></a>
<a href="https://omidi-posters.pages.dev/#sunny"><img src="assets/posters/05-sunny.webp" width="12%" alt="sunny poster"></a>
<a href="https://omidi-posters.pages.dev/#spiky"><img src="assets/posters/06-spiky.webp" width="12%" alt="spiky poster"></a>
<a href="https://omidi-posters.pages.dev/#your-move"><img src="assets/posters/07-your-move.webp" width="12%" alt="your move poster"></a>
<a href="https://omidi-posters.pages.dev/#dance-till-ten"><img src="assets/posters/08-dance-till-ten.webp" width="12%" alt="dance till ten poster"></a></p>
<p><a href="https://omidi-posters.pages.dev/#loud-gig"><img src="assets/posters/09-loud-gig.webp" width="12%" alt="loud gig poster"></a>
<a href="https://omidi-posters.pages.dev/#low-notes-concert"><img src="assets/posters/10-low-notes-concert.webp" width="12%" alt="low notes concert poster"></a>
<a href="https://omidi-posters.pages.dev/#macbeth-theatre"><img src="assets/posters/11-macbeth-theatre.webp" width="12%" alt="macbeth theatre poster"></a>
<a href="https://omidi-posters.pages.dev/#ha-ha-comedy"><img src="assets/posters/12-ha-ha-comedy.webp" width="12%" alt="ha ha comedy poster"></a>
<a href="https://omidi-posters.pages.dev/#plain-talk-conference"><img src="assets/posters/13-plain-talk-conference.webp" width="12%" alt="plain talk conference poster"></a>
<a href="https://omidi-posters.pages.dev/#knotty-conference"><img src="assets/posters/14-knotty-conference.webp" width="12%" alt="knotty conference poster"></a>
<a href="https://omidi-posters.pages.dev/#look-exhibition"><img src="assets/posters/15-look-exhibition.webp" width="12%" alt="look exhibition poster"></a>
<a href="https://omidi-posters.pages.dev/#book-fair"><img src="assets/posters/16-book-fair.webp" width="12%" alt="book fair poster"></a></p>

## What's here

| Folder | Contents |
|---|---|
| [`live/`](live) | The twelve live posters, one JavaScript file each, with their fonts |
| [`posters/`](posters) | The 16 hall posters, and the twelve live ones in `happening-anyway/`: A3, as PNG (3369 × 4761) and as PDF for printing |
| [`social/`](social) | Eight of the posters as a post (1080 × 1350) and a story (1080 × 1920) |
| [`teasers/`](teasers) | 22 ten-second vertical videos with sound (1080 × 1920, 30 fps), each with a cover image: ten for the hall, and one for every live poster in `happening-anyway/` |
| [`source/`](source) | The code that draws all of the above |
| `index.html`, `site.js`, `data.js`, `assets/` | The gallery page and its smaller copies of the files |
| [`functions/`](functions), [`server/`](server) | The website's server: the shared wall, the message form and the videos |

## How the live posters work

Each one is a file in [`live/posters/`](live/posters) and a function of time, a random seed and the pointer, drawn on a canvas. The page and the print files use the same code. They share a small kit ([`live/kit.js`](live/kit.js)) for lettering, noise and contours, and [`live/live.js`](live/live.js) lists them and sets them going.

| Poster | Method | Typeface |
|---|---|---|
| Wind | Four sheets of cloth, simulated as points tied to their neighbours. Letters and shadows are drawn through the folds | Stardos Stencil |
| Starlings | 5,200 birds spread over one sheet that keeps folding | Instrument Serif |
| Ants | About a thousand ants walking lanes traced inside the letters, one within the other | Ranchers |
| Thunder | A randomly forking bolt that splits the word along its path | Big Shoulders Display |
| Waggle dance | A bee whose run points at the flower you plant, with the top of the comb standing for the sun | Shrikhand |
| Long shadows | Letters and walkers seen from above, with shadows cast from the sun's position | Syne |
| Fireflies | 1,200 lights that adjust to their neighbours until they flash together (Kuramoto's model) | Berkshire Swash |
| Yawn | 39 people assembled from a kit of parts, each catching the yawn from whoever sits nearby | Oi |
| Low tide | Sand ripples that thicken inside the letters, like an engraving | Bodoni Moda |
| Frost | Branching ice feathers, wiped away to show the room behind | Covered By Your Grace |
| Eclipse | A corona of 4,200 fine lines behind a rough-edged moon | Limelight |
| Lichen | A reaction and diffusion simulation on the graphics card, growing around the letters | Ultra |

### The films

A film is the same poster in a taller frame. [`live/films.js`](live/films.js) gives each one a camera that moves and a few things to act out: a gust, a falcon's route, a finger writing on the glass. [`source/film.cjs`](source/film.cjs) draws the 300 frames and notes what happened in each, such as who yawned or how many fireflies lit up. [`source/film_sound.py`](source/film_sound.py) then synthesises the sound from those notes, so what you hear is what you see. There are no samples or recordings. The ants march to *When Johnny Comes Marching Home* (1863).

The events are real, so here is where the facts on four of them come from:

- **Eclipse:** [Solar eclipse of August 2, 2027](https://en.wikipedia.org/wiki/Solar_eclipse_of_August_2,_2027)
- **Waggle dance:** [the angle](https://content.ces.ncsu.edu/honey-bee-dance-language) (NC State Extension) and [the rule of thumb for distance](https://www.sussex.ac.uk/lasi/documents/pamphlet-dancelanguage-a4-1page-2011.pdf) (University of Sussex)
- **Fireflies:** [how crowds of them fall into step](https://pmc.ncbi.nlm.nih.gov/articles/PMC8262802)
- **Yawn:** [how many people catch one](https://pmc.ncbi.nlm.nih.gov/articles/PMC9332820/)

## How the hall posters work

- **Pictures.** Each object, from the fried egg to the trefoil knot, is a shaded shape worked out in NumPy.
  [`art.py`](source/art.py) turns the shading into dots on a rotated grid, and a flat second colour is printed slightly out of line underneath.
- **Teasers.** The dots are worked out again for all 300 frames. The object moves while the dot grid stays fixed to the page, so it looks printed and not like a picture being dragged around.
- **Sound.** Every soundtrack is synthesised in NumPy: no samples or recordings. Low notes plays Bach and Sunny opens with Grieg's *Morning Mood*, both long out of copyright.

## How the website works

[![The shared wall: twelve versions of live posters, each with its name and number](.github/wall.webp)](https://omidi-posters.pages.dev/#kept)

The page is plain HTML, CSS and JavaScript with no framework. [Cloudflare Pages](https://developers.cloudflare.com/pages/) hosts it. Every push to `main` runs [`build.sh`](build.sh), which copies what visitors need into `dist/`, and puts it online.

- **The shared wall.** A live poster is fully described by its name and one number. When a visitor hangs one, [`functions/api/wall.js`](functions/api/wall.js) keeps those two in a D1 (SQLite) database, and every other visitor's browser draws the poster again from them. No pictures are uploaded, so nobody can hang anything that isn't a poster.
- **Messages.** The form goes through [`functions/api/message.js`](functions/api/message.js), which checks the text and asks [Turnstile](https://developers.cloudflare.com/turnstile/) whether a person sent it. They are read at `/inbox` with a key and deleted after a year.
- **Limits.** A dozen posters and five messages per visitor a day. Visitors are counted by a salted hash that changes daily, so no addresses are stored.
- **Videos.** iPhones ask for a video in pieces, which static hosting doesn't offer, so [`functions/teasers/`](functions/teasers) cuts them.
- **Headers.** [`_headers`](_headers) allows scripts only from the site and Turnstile, forces HTTPS and sets how long files are cached.

To run it on your own machine:

```bash
printf 'TURNSTILE_SECRET=1x0000000000000000000000000000000AA\nINBOX_KEY=local-key\nSALT=local\nLOCAL=yes\n' > .dev.vars
```

```bash
TURNSTILE_KEY=1x00000000000000000000AA ./build.sh
```

```bash
npx wrangler d1 execute posters --local --file server/schema.sql
```

```bash
npx wrangler d1 execute posters --local --file server/first.sql
```

```bash
npx wrangler pages dev dist
```

With that running, this checks the server, including what it must refuse:

```bash
node server/test.mjs http://localhost:8788 local
```

## Make them yourself

You need Python 3, Node with [Playwright](https://playwright.dev), and ffmpeg.

```bash
pip install -r source/requirements.txt
```

```bash
cd source && npm install playwright && npx playwright install chromium
```

```bash
./make.sh posters
```

```bash
./make.sh live
```

```bash
./make.sh teaser sunny
```

```bash
./make.sh film wind
```

The `make.sh` commands rebuild the hall posters and social images, the live posters’ print files, one teaser of the hall and the film of one live poster. The other teasers are
`spiky`, `macbeth`, `ha-ha`, `low-notes`, `look`, `loud`, `knotty`, `plain-talk`, `book-fair`. Films go by the name of the poster, such as `waggle-dance`.

## Good to know

The hall, its dates, prices and events are invented. The hall series uses Modak and Asap Condensed. The live series uses the typefaces in the table above, with Hanken Grotesk for the small print. All are under the SIL Open Font License except Ultra, which is under the Apache License; the licences are in [`source/fonts/`](source/fonts) and [`live/fonts/`](live/fonts).
