# Posters

Two series of posters, all drawn by code.

- **Happening anyway:** six live posters for events nobody organises: low tide, starlings, thunder, frost, long shadows and lichen. They draw themselves in the browser, move, and react to the pointer.
- **Tallow Street Hall:** sixteen halftone posters and ten animated teasers for the events of a hall that doesn't exist.

**[See them in the gallery](https://omidiz.github.io/Posters/)**

<p><a href="https://omidiz.github.io/Posters/#low-tide"><img src="assets/live/low-tide.webp" width="16%" alt="low tide poster"></a>
<a href="https://omidiz.github.io/Posters/#starlings"><img src="assets/live/starlings.webp" width="16%" alt="starlings poster"></a>
<a href="https://omidiz.github.io/Posters/#thunder"><img src="assets/live/thunder.webp" width="16%" alt="thunder poster"></a>
<a href="https://omidiz.github.io/Posters/#frost"><img src="assets/live/frost.webp" width="16%" alt="frost poster"></a>
<a href="https://omidiz.github.io/Posters/#long-shadows"><img src="assets/live/long-shadows.webp" width="16%" alt="long shadows poster"></a>
<a href="https://omidiz.github.io/Posters/#lichen"><img src="assets/live/lichen.webp" width="16%" alt="lichen poster"></a></p>
<p><a href="posters/01-wax.png"><img src="assets/posters/01-wax.webp" width="12%" alt="wax poster"></a>
<a href="posters/02-sardine-supper.png"><img src="assets/posters/02-sardine-supper.webp" width="12%" alt="sardine supper poster"></a>
<a href="posters/03-late-show.png"><img src="assets/posters/03-late-show.webp" width="12%" alt="late show poster"></a>
<a href="posters/04-ripe.png"><img src="assets/posters/04-ripe.webp" width="12%" alt="ripe poster"></a>
<a href="posters/05-sunny.png"><img src="assets/posters/05-sunny.webp" width="12%" alt="sunny poster"></a>
<a href="posters/06-spiky.png"><img src="assets/posters/06-spiky.webp" width="12%" alt="spiky poster"></a>
<a href="posters/07-your-move.png"><img src="assets/posters/07-your-move.webp" width="12%" alt="your move poster"></a>
<a href="posters/08-dance-till-ten.png"><img src="assets/posters/08-dance-till-ten.webp" width="12%" alt="dance till ten poster"></a></p>
<p><a href="posters/09-loud-gig.png"><img src="assets/posters/09-loud-gig.webp" width="12%" alt="loud gig poster"></a>
<a href="posters/10-low-notes-concert.png"><img src="assets/posters/10-low-notes-concert.webp" width="12%" alt="low notes concert poster"></a>
<a href="posters/11-macbeth-theatre.png"><img src="assets/posters/11-macbeth-theatre.webp" width="12%" alt="macbeth theatre poster"></a>
<a href="posters/12-ha-ha-comedy.png"><img src="assets/posters/12-ha-ha-comedy.webp" width="12%" alt="ha ha comedy poster"></a>
<a href="posters/13-plain-talk-conference.png"><img src="assets/posters/13-plain-talk-conference.webp" width="12%" alt="plain talk conference poster"></a>
<a href="posters/14-knotty-conference.png"><img src="assets/posters/14-knotty-conference.webp" width="12%" alt="knotty conference poster"></a>
<a href="posters/15-look-exhibition.png"><img src="assets/posters/15-look-exhibition.webp" width="12%" alt="look exhibition poster"></a>
<a href="posters/16-book-fair.png"><img src="assets/posters/16-book-fair.webp" width="12%" alt="book fair poster"></a></p>

## What's here

| Folder | Contents |
|---|---|
| [`live/`](live) | The six live posters, in one JavaScript file, with their fonts |
| [`posters/`](posters) | The 16 hall posters, and the six live ones in `happening-anyway/`: A3, as PNG (3369 × 4761) and as PDF for printing |
| [`social/`](social) | Eight of the posters as a post (1080 × 1350) and a story (1080 × 1920) |
| [`teasers/`](teasers) | Ten 10-second vertical videos with sound (1080 × 1920, 30 fps), each with a cover image |
| [`source/`](source) | The code that draws all of the above |
| `index.html`, `site.js`, `data.js`, `assets/` | The gallery page and its smaller copies of the files |

## How the live posters work

Each one in [`live/live.js`](live/live.js) is a function of time, a random seed and the pointer, drawn on a canvas. The page and the print files use the same code.

| Poster | Method | Typeface |
|---|---|---|
| Low tide | Sand ripples that thicken inside the letters, like an engraving | Bodoni Moda |
| Starlings | 5,200 birds spread over one sheet that keeps folding | Instrument Serif |
| Thunder | A randomly forking bolt that splits the word along its path | Big Shoulders Display |
| Frost | Branching ice feathers, wiped away to show the room behind | Covered By Your Grace |
| Long shadows | Letters and walkers seen from above, with shadows cast from the sun's position | Syne |
| Lichen | A reaction and diffusion simulation on the graphics card, growing around the letters | Ultra |

## How the hall posters work

- **Pictures.** Each object, from the fried egg to the trefoil knot, is a shaded shape worked out in NumPy.
  [`art.py`](source/art.py) turns the shading into dots on a rotated grid, and a flat second colour is printed slightly out of line underneath.
- **Teasers.** The dots are worked out again for all 300 frames. The object moves while the dot grid stays fixed to the page, so it looks printed and not like a picture being dragged around.
- **Sound.** Every soundtrack is synthesised in NumPy: no samples or recordings. Low notes plays Bach and Sunny opens with Grieg's *Morning Mood*, both long out of copyright.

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

The `make.sh` commands rebuild the hall posters and social images, the live posters’ print files, and one teaser. The other teasers are
`spiky`, `macbeth`, `ha-ha`, `low-notes`, `look`, `loud`, `knotty`, `plain-talk`, `book-fair`.

## Good to know

The hall, dates, prices and events are invented. The hall series uses Modak and Asap Condensed. The live series uses the typefaces in the table above, with Hanken Grotesk for the small print. All are under the SIL Open Font License except Ultra, which is under the Apache License; the licences are in [`source/fonts/`](source/fonts) and [`live/fonts/`](live/fonts).
