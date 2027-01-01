"""The sound of the films. Everything is synthesised here, with no samples or recordings, and follows what the picture did.

python3 film_sound.py wind             reads wind.json (written by film.cjs), writes wind.wav
python3 film_sound.py wind out.mp4     also joins it to wind-silent.mp4
python3 film_sound.py wind parts       shows how loud each part is instead, second by second
"""
import json, subprocess, sys
import numpy as np
from numba import njit
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

SR, SECONDS, FPS = 48000, 10, 30
N = SR * SECONDS
T = np.arange(N) / SR
TAU = 2 * np.pi
ease = lambda u: np.clip(u, 0, 1) ** 2 * (3 - 2 * np.clip(u, 0, 1))
note = lambda k: 440 * 2 ** ((k - 69) / 12)      # MIDI number to hertz
secs = lambda d: np.arange(int(d * SR)) / SR


# ---- raw material
def white(rng, n=N):
    return rng.standard_normal(n)

def pink(rng, n=N, slope=.5):
    """noise that gets quieter towards the top: slope .5 is pink, 1 is brown"""
    f = np.fft.rfftfreq(n, 1 / SR); f[0] = f[1]
    x = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) / np.maximum(f, 20) ** slope, n)
    return x / x.std()

def drift(rng, rate, n=N):
    """a slow random curve between -1 and 1 that changes about `rate` times a second"""
    k = int(n / SR * rate) + 4
    return np.interp(np.arange(n) / SR * rate, np.arange(k), rng.uniform(-1, 1, k))

def band(x, lo, hi, order=2): return sosfilt(butter(order, [lo, hi], 'band', fs=SR, output='sos'), x)
def low(x, f, order=2): return sosfilt(butter(order, f, 'low', fs=SR, output='sos'), x)
def high(x, f, order=2): return sosfilt(butter(order, f, 'high', fs=SR, output='sos'), x)
def hiss(rng, d, lo, hi):
    """d seconds of noise between two pitches, always equally strong"""
    x = band(white(rng, int(d * SR) + 2000), lo, hi)[2000:]; return x / x.std() * .25

@njit
def _svf(x, f, q):
    out, a, b = np.empty_like(x), 0., 0.
    for i in range(len(x)):
        g = np.tan(np.pi * f[i] / SR); k = 1 / q[i]; h = 1 / (1 + g * (g + k))
        v = (a + g * (x[i] - b)) * h; w = b + g * v
        a, b = 2 * v - a, 2 * w - b; out[i] = k * v
    return out

def moving(x, f, q=1.):
    """a band-pass filter whose pitch moves: f and q are numbers or curves as long as x"""
    full = lambda v: np.broadcast_to(np.asarray(v, float), x.shape).copy()
    return _svf(x.astype(float), np.clip(full(f), 20, 20000), full(q))


# ---- shapes in time
def curve(*points):
    """[second, value] points joined smoothly, for the length of the film"""
    t, v = np.array(points, float).T
    i = np.clip(np.searchsorted(t, T, 'right') - 1, 0, len(t) - 2)
    return v[i] + (v[i + 1] - v[i]) * ease((T - t[i]) / (t[i + 1] - t[i]))

def track(values, soften=.03):
    """one value per picture, as a curve"""
    x = np.interp(T * FPS, np.arange(len(values)), np.asarray(values, float)); k = max(1, int(soften * SR))
    return np.convolve(np.pad(x, (k // 2, k - k // 2 - 1), 'edge'), np.ones(k) / k, 'valid')

def bell(d, peak=.5):
    u = secs(d) / d; return np.sin(np.pi * u ** (np.log(.5) / np.log(peak))) ** 2

def pluck(d, tail, attack=.002):
    q = secs(d); return np.minimum(1, q / attack) * np.exp(-q / tail) * np.minimum(1, (d - q) / .005)

def glide(f):
    """the phase of a tone whose pitch follows f"""
    return TAU * np.cumsum(f) / SR


class Mix:
    def __init__(self):
        self.dry, self.wet, self.parts, self.part = np.zeros((N, 2)), np.zeros((N, 2)), {}, 'all'

    def add(self, x, at=0., gain=1., pan=0., wet=0.):
        """pan runs from -1 (left) to 1 (right) and may be a curve; wet is how much goes to the room"""
        i = int(round(at * SR))
        if i < 0: x = x[-i:]; pan = pan[-i:] if np.ndim(pan) else pan; i = 0
        n = min(len(x), N - i)
        if n <= 0: return
        x = x[:n] * gain
        if x.ndim == 1:
            a = (np.clip(pan[:n] if np.ndim(pan) else pan, -1, 1) + 1) * np.pi / 4
            x = np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.1
        self.dry[i:i + n] += x; self.wet[i:i + n] += x * wet
        self.parts.setdefault(self.part, np.zeros(N))[i:i + n] += x.mean(1)

    def room(self, rng, length=1.2, bright=5000, gain=1.):
        q = secs(length * 1.6)
        for c in (0, 1):
            ir = low(rng.standard_normal(len(q)), bright) * np.exp(-q * 6.9 / length) * np.minimum(1, q / .004)
            self.dry[:, c] += fftconvolve(self.wet[:, c], ir / np.sqrt((ir ** 2).sum()))[:N] * gain


# ---- instruments and voices
def tone(f, d, tail, parts=((1, 1), (2, .3), (3, .12)), attack=.003):
    """a struck or plucked note: parts are (multiple of the pitch, strength), and the high ones die first"""
    q = secs(d)
    return sum(a * np.sin(TAU * f * m * q) * np.exp(-q / (tail / m ** .7)) for m, a in parts if f * m < 18000) * np.minimum(1, q / attack) * np.minimum(1, (d - q) / .02)

MARIMBA, BELLS = ((1, 1), (3.93, .28), (9.2, .08)), ((1, 1), (2.76, .32), (5.4, .14), (8.93, .06))
BIG_BELL = ((.5, .7), (1, 1), (1.19, .75), (1.5, .35), (2, .6), (2.52, .3), (3.01, .22), (4.1, .12))

def string(rng, f, d, bright=.5):
    """a plucked string: a burst of noise going round and round a loop"""
    n = int(SR / f); loop = low(white(rng, n + 400), 1500 + 9000 * bright)[400:]; return _string(loop / np.abs(loop).max(), int(d * SR), .996) * np.minimum(1, (d - secs(d)) / .03)
@njit
def _string(loop, n, keep):
    out = np.empty(n)
    for i in range(n):
        j = i % len(loop); k = (j + 1) % len(loop); out[i] = loop[j]; loop[j] = keep * .5 * (loop[j] + loop[k])
    return out

def pad(f, d, rise=.5, fall=.8, cut=1400):
    """soft strings: seven slightly different saws, and the top taken off"""
    q = secs(d); x = sum(2 * ((f * (1 + k * .0021) * q + k * .37) % 1) - 1 for k in range(-3, 4)) / 7
    return low(x, cut) * np.clip(q / rise, 0, 1) * np.clip((d - q) / fall, 0, 1)

AH, OH, EE, OO, MM = (760, 1180, 2550), (480, 860, 2450), (310, 2150, 2900), (330, 780, 2300), (240, 900, 2200)
def voice(rng, pitch, *mouth, breath=.05, size=1.):
    """a throat and a mouth. pitch: hertz through time; mouth: (share of the time, vowel), sliding from one to the next"""
    n = len(pitch); u = np.linspace(0, 1, n); at = [m[0] for m in mouth]
    x = 2 * ((np.cumsum(pitch) / SR) % 1) - 1; x = low(x, 2600) + breath * white(rng, n); out = np.zeros(n)
    for k, (q, a) in enumerate(((7, 1), (9, .55), (11, .25))): out += a * moving(x, np.interp(u, at, [m[1][k] for m in mouth]) * size, q)
    return out / (np.abs(out).max() + 1e-9)

def thump(d=.3, f=(140, 45), tail=.09):
    q = secs(d); return np.sin(glide(f[1] + (f[0] - f[1]) * np.exp(-q / .03))) * np.exp(-q / tail) * np.minimum(1, q / .001)


# ---- the films
def wind(mix, cues, told, rng):
    gale = track([x['gale'] for x in told], .25); stir = np.array([x['stir'] for x in told])
    gust = np.clip(gale * (1 + .6 * drift(rng, .9) * (gale > .5)), 0, 2)
    for side in (-1, 1):
        mix.part = 'wind'; air = high(pink(rng), 260); f = 260 + 420 * gust ** 1.2 * (1 + .25 * drift(rng, 2.1))
        force = gust ** 1.7 * (.75 + .25 * drift(rng, 3.1))
        mix.add(moving(air, f, 1.6) * force, gain=.15, pan=side * .75)
        mix.add(moving(air, f * 2.9, 2.4) * force ** 1.3, gain=.07, pan=side * .85)
        mix.part = 'howl'; howl = np.clip(gust - .9, 0, .9) * (.55 + .45 * drift(rng, 1.1))        # the whistle round the corners of things
        mix.add(moving(pink(rng), (540 if side < 0 else 690) * (1 + .16 * drift(rng, 1.3) + .22 * (gust - 1)), 40) * howl, gain=2.6, pan=side * .5)
    mix.part = 'sheets'                                                                          # they flap as hard as they move
    for i, pan in enumerate((-.5, .5, -.45, .55)):
        v = track(stir[:, i], .05) / 560; at = .2
        while at < SECONDS - .1:
            k = float(v[int(at * SR)]); at += rng.gamma(5, 1 / 5) / (3.5 + 6 * min(k, 1.5))
            if k < .1 or at > SECONDS - .1: continue
            hit = min(1.5, k) ** 1.1 * rng.uniform(.3, 1) ** 1.6; q = secs(.2)
            thump = hiss(rng, .2, 110, 560) * np.exp(-q / .034) * np.minimum(1, q / .004)
            slap = hiss(rng, .2, 900, 5200) * np.exp(-q / rng.uniform(.006, .024)) * np.minimum(1, q / .0015)
            mix.add((thump * 1.9 + slap * min(1.3, hit)) * hit, at, 1.5, pan + rng.uniform(-.15, .15), .14)
    mix.part = 'bird'                                                                            # until it thinks better of it
    for at, f, n in ((.1, 3700, 2), (.52, 4200, 3), (1.05, 3300, 2)):
        for j in range(n):
            q = secs(.075); u = q / .075
            mix.add((np.sin(glide(f * (1 + .2 * np.sin(np.pi * u) - .08 * j))) + .2 * np.sin(glide(f * .5 * (1 + .2 * np.sin(np.pi * u))))) * np.sin(np.pi * u) ** 2, at + j * .11, .2, .1, .5)
    for j in range(13):
        q = secs(.05); mix.add(band(white(rng, len(q)), 400, 3400) * np.sin(np.pi * q / .05) ** 2, cues['leaves'] + j * .071, .6 * (1 - j / 15), .12 + j * .06, .2)
    mix.part = 'peg'; q = secs(.75)
    mix.add(np.sin(glide(430 + 130 * q + 30 * np.sin(TAU * 7 * q))) * (.5 + .5 * np.sign(np.sin(glide(46 + 30 * q)))) * bell(.75, .3), 1.62, .06, -.2, .3)
    mix.part = 'hats'
    for (_, at, speed, *_), f in zip(cues['hats'], (900, 1250, 760, 620)):
        d = min(1560 / speed, 3.1); q = secs(d); u = q / d; quick = speed > 999
        mix.add(moving(pink(rng, len(q)), f * (1.4 - .8 * ease(u)), 3.5) * bell(d, .5) * (.5 + .5 * np.sin(TAU * (5.5 if quick else 2.6) * q)), at, .8 if quick else .4, 2 * u - 1, .15)
    mix.room(rng, .5, 4000, .5)


def starlings(mix, cues, told, rng):
    mix.part = 'wings'; near = sum(np.exp(-((T - d - .25) / .5) ** 2) for d in cues['dives'])           # the rush of thousands of wings
    for side in (-1, 1):
        beat = .6 + .4 * np.sin(glide(12.5 + 2 * drift(rng, 2))) * drift(rng, 6); force = curve((0, .8), (3, .5), (10, .32)) * (1 + .5 * drift(rng, .8)) + 1.25 * near
        mix.add(moving(pink(rng), 700 + 500 * drift(rng, .7) + 900 * near, .8) * force * beat, gain=.22, pan=side * .8, wet=.15)
        mix.add(moving(white(rng), 2600 + 900 * near, .8) * force ** 1.5 * beat, gain=.03, pan=side * .7)
    mix.part = 'chatter'
    for _ in range(420):                                                                         # every one of them has something to say
        at = rng.uniform(0, 9.8); d = rng.uniform(.03, .16); q = secs(d); u = q / d; f = rng.uniform(2300, 5600)
        x = np.sin(glide(f * (1 + rng.uniform(-.35, .2) * u + .05 * np.sin(TAU * rng.uniform(15, 60) * q)))) * np.sin(np.pi * u) ** 2
        mix.add(x, at, .05 * rng.uniform(.3, 1) ** 2 * np.interp(at, [0, 1.5, 3, 10], [1.5, 1.3, .6, .75]), rng.uniform(-1, 1), .5)
    mix.part = 'falcon'
    for j in range(7):
        q = secs(.09); x = np.sign(np.sin(glide(1350 + 260 * np.sin(np.pi * q / .09)))) ; mix.add(band(x, 1700, 5200) * np.sin(np.pi * q / .09) ** .7, 1.75 + j * .135, .2, .7 - j * .08, .6)
    for d in cues['dives']:
        q = secs(1.1); u = q / 1.1; mix.add(moving(pink(rng, len(q)), 2200 * (1 - .8 * ease(u)), 2.5) * bell(1.1, .45) ** 1.5, d - .5, .55, .7 - 1.4 * u, .2)
        mix.add(thump(.5, (90, 50), .16), d + .05, .5)
    mix.part = 'strings'
    for n, g in ((38, 1), (50, .8), (57, .7), (65, .6), (69, .45), (76, .3)): mix.add(pad(note(n), 7.2, 2.2, 1.2, 1100), 2.8, .26 * g, (n % 5 - 2) * .25, .5)
    mix.room(rng, 2., 4500, .6)


def ants(mix, cues, told, rng):
    land, march = cues['falls'], cues['march']
    mix.part = 'cone'; q = secs(.5); mix.add(np.sin(glide(2100 - 1500 * (q / .5) ** 1.3 + 25 * np.sin(TAU * 7 * q))) * np.minimum(1, q / .05), land - .5, .2, .2, .2)
    mix.add(thump(.35, (210, 60), .07), land, .9); q = secs(.35); mix.add(moving(white(rng, len(q)), 1500 * np.exp(-q / .1) + 260, 1.6) * np.exp(-q / .07), land, .8, 0, .15)
    for j in range(6): q = secs(.05); mix.add(np.sin(glide(380 + 900 * q / .05)) * np.exp(-q / .015), land + .2 + j * .05 * (1 + j * .25), .13, rng.uniform(-.4, .4), .1)
    mix.part = 'scout'
    for k in range(27): mix.add(hiss(rng, .012, 2800, 8000) * np.exp(-secs(.012) / .003), cues['scout'] + k * .041, .5, .9 - k * .022, .1)
    for at, n in ((2.28, 88), (2.38, 93)): mix.add(tone(note(n), .25, .07, MARIMBA), at, .25, .2, .3)
    mix.part = 'feet'; crowd = curve((0, 0), (march - .1, 0), (4.6, 1), (7.4, .8), (10, .55))
    for side in (-1, 1): mix.add(band(white(rng), 3000, 9000) * crowd * (.5 + .5 * np.abs(np.sin(glide(10 + 2 * drift(rng, 4))))) ** 3, gain=.17, pan=side * .8)
    e = .1535; bar = 6 * e; t0 = march                                                       # When Johnny Comes Marching Home, 1863
    tune = [(-1, 1, 76)] + [(6 * b + o, d, n) for b, notes in enumerate((((0, 2, 81), (2, 1, 81), (3, 2, 81), (5, 1, 83)), ((0, 2, 84), (2, 1, 83), (3, 2, 84), (5, 1, 81)), ((0, 3, 79), (3, 3, 76)), ((0, 5, 79), (5, 1, 76)),
            ((0, 2, 81), (2, 1, 81), (3, 2, 81), (5, 1, 83)), ((0, 2, 84), (2, 1, 83), (3, 2, 84), (5, 1, 81)), ((0, 3, 84), (3, 3, 86)), ((0, 6, 88),))) for o, d, n in notes]
    mix.part = 'whistle'
    for at, d, n in tune:
        q = secs(d * e * .94); f = note(n + 12) * (1 - .05 * np.exp(-q / .018)) * (1 + .006 * np.sin(TAU * 6 * q) * np.clip(q / .2, 0, 1)); env = np.minimum(1, q / .02) * np.minimum(1, (q[-1] - q) / .03)
        mix.add((np.sin(glide(f)) + .1 * np.sin(2 * glide(f)) + .05 * band(white(rng, len(q)), 1500, 5000)) * env, t0 + at * e, .2, .12, .35)
        if at >= 24: f2 = f * (note(-3) / note(0) if n not in (81, 88) else note(-5) / note(0)); mix.add(np.sin(glide(f2)) * env, t0 + at * e, .09, -.3, .35)
    mix.part = 'band'
    roots = (45, 45, 48, 43, 45, 45, 48, 45)
    for b, r in enumerate(roots):
        for o, n in ((0, r), (3, r - 5 if b < 7 else r)):
            at = t0 + b * bar + o * e; mix.add(tone(note(n), .3, .16, ((1, 1), (2, .8), (3, .5), (4, .25)), .012), at, .48, -.1, .15); mix.add(thump(.25, (120, 52), .07), at, .6)
        for o, g in ((0, .5), (2, .35), (3, .9), (4, .3), (5, .45)) if b < 7 else ((0, 1),):
            mix.add((hiss(rng, .11, 1400, 8000) * 1.2 + .5 * np.sin(TAU * 210 * secs(.11))) * np.exp(-secs(.11) / .028), t0 + b * bar + o * e, .36 * g * min(1, .55 + b * .1), .15, .2)
    mix.room(rng, .7, 5000, .5)


def thunder(mix, cues, told, rng):
    lull = np.ones(N)
    for at, late, _ in cues['strikes']: lull *= 1 - .75 * np.clip((T - at) / .05, 0, 1) * np.clip((at + late - T) / .3, 0, 1)            # everyone holds their breath
    mix.part = 'rain'
    for side in (-1, 1): mix.add(band(white(rng), 900, 9000) * (.85 + .15 * drift(rng, 2)) * (.45 + .55 * lull), gain=.045, pan=side * .85); mix.add(low(pink(rng), 500) * lull, gain=.03, pan=side * .6)
    for _ in range(300): f = rng.uniform(900, 4200); q = secs(.03); mix.add(np.sin(glide(f * (1 + q * 9))) * np.exp(-q / .006), rng.uniform(0, 9.9), .09 * rng.uniform(.2, 1) ** 2, rng.uniform(-1, 1), .3)
    mix.part = 'count'
    for at, word in cues['count']:
        q = secs(.09); mix.add((np.sin(TAU * 900 * q) + .5 * np.sin(TAU * 2270 * q)) * np.exp(-q / .014), at, .5, 0, .5)
    mix.part = 'flash'
    for at, *_ in cues['strikes']: q = secs(.2); mix.add(hiss(rng, .2, 4000, 12000) * (rng.random(len(q)) > .93) * np.exp(-q / .07), at, .6, .2, .2)
    mix.part = 'thunder'
    for (at, late, hard), close, d in zip(cues['strikes'], (0, .45, 1), (2.6, 1.5, 2.6)):
        at += late; n = int(d * SR); q = secs(d); roll = np.zeros(n)
        for _ in range(26 if close < 1 else 34):                                                    # the sound of one part of the bolt after another
            k = int(n * rng.uniform(0, .8) ** 1.7); g = rng.uniform(.25, 1) * np.exp(-2.2 * k / n); roll[k:] += g * np.exp(-q[:n - k] / rng.uniform(.05, .22)) * np.minimum(1, q[:n - k] / (.03 - .026 * close))
        for side in (-1, 1):
            deep = low(pink(rng, n, .8), 130 + 190 * close) * 1.6; mid = band(pink(rng, n), 180, 700 + 1500 * close)
            x = np.tanh((deep + mid * (.5 + .6 * close)) * roll * (.9 + close)) ; mix.add(x * np.minimum(1, (d - q) / .6), at, (.95 if not close else .6 + .25 * close), side * .55, .5)
        if close:                                                                                  # near enough to hear the air tear
            for j in range(int(5 + 14 * close)): m = int(.05 * SR); mix.add(hiss(rng, .05, 1200, 9500) * np.exp(-secs(.05) / rng.uniform(.004, .014)), at + .2 * close * rng.random() ** 2, 2.1 * close * rng.uniform(.4, 1), rng.uniform(-.6, .6), .5)
            mix.add(thump(.6, (170, 38), .2), at, .9 * close)
    mix.room(rng, 2.6, 2600, .55)


def waggle_dance(mix, cues, told, rng):
    wag = track([x['wag'] for x in told], .05); where = (track([x['x'] for x in told]) - 561) / 420
    mix.part = 'dancer'; buzz = 2 * ((np.cumsum(262 * (1 + .012 * drift(rng, 9))) / SR) % 1) - 1                # fourteen waggles a second, each with its own buzz
    mix.add(band(buzz + .15 * white(rng), 200, 3200) * (.12 + .88 * np.clip(np.sin(glide(np.full(N, 14.))), 0, 1)) * wag, gain=.55, pan=where * .8, wet=.1)
    mix.part = 'hive'
    for k, f in enumerate((196, 208, 224, 233)): mix.add(low(2 * ((np.cumsum(f * (1 + .03 * drift(rng, 1.5))) / SR) % 1) - 1, 900) * (.6 + .4 * drift(rng, .8)), gain=.022, pan=(k - 1.5) * .5)
    b = 60 / 116; riff = (40, None, 52, 50, None, 47, 45, 43)                                       # and something to dance to
    mix.part = 'bass'
    for k in range(38):
        n = riff[k % 8]; at = k * b / 2
        if n and at < 9.5: mix.add(low(string(rng, note(n), .5, .35), 1400) * np.exp(-secs(.5) / .22), at, .8, 0, .05)
    mix.add(low(string(rng, note(40), .6, .35), 1400), 9.31, .8)
    mix.part = 'drums'
    for k in range(37):
        at = k * b / 2
        mix.add(hiss(rng, .05, 6000, 14000) * bell(.05, .3), at, .32 if k % 2 else .2, .4)
        if k % 2 == 0: mix.add(thump(.25, (150, 50), .08), at, .75 if k % 4 == 0 else .4)
        if k % 4 == 2:
            for j in range(3): mix.add(hiss(rng, .09, 900, 4200) * np.exp(-secs(.09) / .022), at + j * .011, .42, -.25, .3)
    mix.part = 'marimba'
    lick = ((0, 76), (1.5, 79), (2, 78), (3, 74), (4, 71), (5.5, 74), (6, 76))
    for loop in range(1, 5):
        for o, n in lick:
            at = (loop * 8 + o) * b / 2
            if at < 9.4: mix.add(tone(note(n), .5, .2, MARIMBA), at, .32, .3, .25); loop > 1 and mix.add(tone(note(n - 5 if n % 2 else n - 9), .4, .15, MARIMBA), at, .15, -.35, .25)
    for n in (64, 71, 76, 83): mix.add(tone(note(n), .9, .4, MARIMBA), 9.31, .28, (n - 73) * .05, .3)
    mix.part = 'flower'
    for at in cues['moves']: q = secs(.55); mix.add(np.sin(glide(300 + 420 * ease(q / .12) + 90 * np.sin(TAU * 9 * q) * np.exp(-q / .15))) * np.exp(-q / .16) * np.minimum(1, q / .005), at, .5, -.5 if at < 5 else .5, .3)
    mix.room(rng, .6, 6000, .5)


def long_shadows(mix, cues, told, rng):
    noon, pace = cues['noon'], np.pi / cues['steps']
    mix.part = 'steps'
    for i, pan, g in ((3, .6, 1), (1, .1, .6), (0, -.6, .55), (6, -.7, .4)):                          # when a foot lands in the picture, it lands here
        k0 = (np.pi / 2 - 1.7 * i) / np.pi
        for k in range(int(np.ceil(k0)) - 1, 40):
            at = ((k + .5) * np.pi - 1.7 * i) / cues['steps']
            if 0 < at < 9.8:
                q = secs(.07); mix.add((hiss(rng, .07, 1100, 5200) * np.exp(-q / .007) + .8 * np.sin(TAU * (240 + 30 * (k % 2)) * q) * np.exp(-q / .014)), at, 1.05 * g * np.interp(at, [0, 3, 4, 10], [1, 1, .6, .6]), pan, .5)
    mix.part = 'dog'
    for k in range(40): at = .1 + k * .105; k % 7 and mix.add(hiss(rng, .02, 2500, 7000) * np.exp(-secs(.02) / .004), at, .3 * (1 - k / 50), .1, .3)
    for at in (2.35, 2.62): mix.add(voice(rng, np.interp(secs(.13), [0, .03, .13], [420, 610, 330]), (0, OH), (.4, AH), (1, OH), breath=.5, size=1.2) * bell(.13, .25), at, .34, .2, .8)
    mix.part = 'birds'
    for j in range(26):
        at = rng.uniform(0, 7.5); f = rng.uniform(3000, 4700)
        for m in range(rng.integers(1, 5)): q = secs(.06); mix.add(np.sin(glide(f * (1 + .15 * np.sin(np.pi * q / .06 * 1.5)))) * np.sin(np.pi * q / .06) ** 2, at + m * .09, .05, rng.uniform(-1, 1), 1)
    swing = ((38, 1), (41, 1), (45, 1), (48, 1), (43, 1), (47, 1), (50, 1), (49, 1), (38, 1), (45, 1), (50, 1))            # a bass out for a walk, in step with them
    t0 = (np.pi * 1.5 - 1.7) / cues['steps']; mix.part = 'bass'
    for k, (n, _) in enumerate(swing):
        at = t0 + k * pace
        if at < noon - .15: mix.add(low(string(rng, note(n), .75, .4), 1700) * np.exp(-secs(.75) / .35), at, .85, -.1, .1); mix.add(hiss(rng, .05, 5000, 12000) * np.exp(-secs(.05) / .012), at + pace * (.5 if k % 2 else .66), .2, .4, .1)
    mix.part = 'vibes'
    for k, chord in ((2, (65, 69, 72, 76)), (4.66, (65, 71, 74, 77)), (6, (64, 69, 72, 77)), (8.66, (65, 69, 72, 76))):
        for j, n in enumerate(chord): x = tone(note(n), 1.5, .7, ((1, 1), (4, .12))); mix.add(x * (1 + .25 * np.sin(TAU * 5 * secs(1.5))), t0 + k * pace + j * .012, .13, .35, .4)
    mix.part = 'bell'
    for at, g in ((noon, 1), (noon + 1.3, .8)): mix.add(tone(note(62), 10 - at, 1.5, BIG_BELL, .002), at, .36 * g, 0, .6); mix.add(hiss(rng, .05, 1500, 6000) * np.exp(-secs(.05) / .008), at, .7 * g, 0, .5)
    mix.part = 'pigeons'
    for j in range(22): q = secs(.05); mix.add(hiss(rng, .05, 350, 2600) * np.sin(np.pi * q / .05) ** 2, noon + .12 + j * .055 + rng.uniform(0, .012), .7 * (1 - j / 24), -.6 + j * .06, .5)
    mix.room(rng, 1.4, 4200, .55)


def fireflies(mix, cues, told, rng):
    mix.part = 'night'
    for side, f, rate in ((-1, 4150, 2.6), (1, 4620, 3.1)):                                            # crickets, who agreed long ago
        on = np.sin(glide(np.full(N, rate))) > .1; on = np.convolve(on, np.ones(900) / 900, 'same'); mix.add(np.sin(TAU * f * T) * on * (.5 + .5 * np.sin(TAU * 31 * T)) ** 2, gain=.06, pan=side * .8, wet=.4)
        mix.add(moving(pink(rng), 420, .8) * (.6 + .4 * drift(rng, .5)), gain=.02, pan=side * .7)
    mix.part = 'flies'; scale = (62, 64, 65, 69, 72, 74, 76, 77, 81, 84, 86, 88)
    for k, x in enumerate(told):                                                                       # each one that lights up plays a note of its own
        for px, py, who in x['where'][:1] if k % 2 == 0 or rng.random() < .25 else ():
            mix.add(tone(note(scale[int(who * 97 % 1 * 12)] + 7), .6, .16, BELLS), k / FPS + rng.uniform(0, .03), .16 * rng.uniform(.5, 1) * (1 - .6 * x['order']), px / 561 - 1, .6)
    light = np.array([x['light'] for x in told]); mix.part = 'together'                                # until there is only one note to play
    hits = [k for k in range(100, 299) if light[k] > .45 and light[k] >= light[k - 1] and light[k] > light[k + 1]]
    chords = ((50, 62, 69, 72, 77), (46, 62, 65, 72, 77), (53, 60, 69, 72, 81), (48, 60, 67, 74, 79), (50, 62, 69, 77, 86))
    for k, chord in zip(hits, chords[-len(hits):]):
        at = k / FPS - .05; last = k == hits[-1]; d = min(1.5 if not last else 2, 10 - at)
        for j, n in enumerate(chord):
            mix.add(tone(note(n), d, .55, MARIMBA), at, .26 * light[k], (j - 2) * .25, .5); mix.add(tone(note(n + 12), d, .9, BELLS), at, .1 * light[k], (2 - j) * .3, .6); mix.add(pad(note(n), d, .03, d * .8, 1500), at, .13 * light[k], (j - 2) * .3, .5)
        mix.add(thump(.5, (95, 48), .17), at, .6 * light[k])
    mix.room(rng, 2.2, 6000, .7)


def yawn(mix, cues, told, rng):
    mix.part = 'clock'
    for k in range(20): q = secs(.05); f = 2100 if k % 2 else 1650; mix.add((np.sin(TAU * f * q) + .6 * np.sin(TAU * f * 1.51 * q)) * np.exp(-q / .006), .1 + k * .5, .3, -.5, .5)
    mix.part = 'speaker'; at = 0                                                                       # somebody is still presenting
    while at < 9.7:
        d = rng.uniform(.13, .3); q = secs(d); f = 128 * rng.choice([1, 1, 1.06, .94]) * (1 - .1 * q / d)
        mix.add(voice(rng, np.full(len(q), 1.) * f, (0, MM), (.45, OH), (1, MM)) * bell(d, .4), at, .2 * np.interp(at, [0, 1, 4, 10], [1.6, 1.3, .6, .5]), .4, .7); at += d + rng.choice([.03, .05, .3], p=[.5, .35, .15])
    mix.part = 'yawns'
    for k, new in enumerate(told):
        for i, x, row, lag in new:
            at = k / FPS; boss = row == 5; first = at < 1; g = 1.5 if boss else 1.25 if first else .42 if at < 7.2 else .5; pan = (x / 561 - 1) * .8
            f0 = 98 if boss else (118, 210, 250, 145, 190, 265, 132)[i % 7] * (1 + .08 * lag); d = rng.uniform(1.15, 1.6) * (1.25 if boss else 1)
            q = secs(.7); mix.add(moving(white(rng, len(q)), 500 + 900 * (q / .7), 1.6) * bell(.7, .75), at, .16 * g, pan, .3)      # in
            q = secs(d); u = q / d; f = f0 * (1.05 + .75 * np.sin(np.pi * np.minimum(1, u * 1.15) ** .6) - .35 * u) * (1 + .012 * np.sin(TAU * 5 * q))
            mix.add(voice(rng, f, (0, MM), (.18, AH), (.6, AH), (.85, OH), (1, MM), breath=.22, size=1.14 if f0 > 170 else .96) * np.sin(np.pi * u ** .7) ** .8, at + .62, .36 * g, pan, .35)       # and out
            if boss or first: q = secs(.5); mix.add(hiss(rng, .5, 300, 2200) * bell(.5, .2), at + .62 + d, .16 * g, pan, .3)
    mix.room(rng, .8, 3500, .5)


def low_tide(mix, cues, told, rng):
    sea = track([x['sea'] for x in told], .2); move = np.abs(np.gradient(sea) * SR) / 1000; up = np.clip(-np.gradient(sea) * SR / 1100, 0, 1)
    mix.part = 'sea'
    for side in (-1, 1):
        swell = .42 + .16 * drift(rng, .5) + .9 * np.clip(move, 0, 1.1) ** 1.1
        mix.add(moving(pink(rng), 260 + 900 * np.clip(move, 0, 1) + 250 * drift(rng, 2), .6) * swell, gain=.2, pan=side * .8, wet=.1); mix.add(band(white(rng), 2200, 9500) * np.clip(move, 0, 1) ** 1.5 * (.75 + .25 * drift(rng, 9)), gain=.07, pan=side * .9)
        mix.add(low(pink(rng, N, .8), 180) * (.3 + up), gain=.1, pan=side * .4)
    mix.part = 'bubbles'                                                                               # the sand drinks what is left
    for _ in range(900):
        at = 1.3 + rng.gamma(2.2, 1.0)
        if at < 9.8: q = secs(.018); f = rng.uniform(1400, 6500); mix.add(np.sin(glide(f * (1 + 14 * q))) * np.exp(-q / .004), at, .1 * rng.uniform(.2, 1) ** 2, rng.uniform(-1, 1), .15)
    mix.part = 'gulls'
    for at, f, pan, g in ((.15, 1150, -.7, .9), (.6, 1250, -.6, 1), (1.05, 1180, -.5, .8), (6.6, 1020, .8, .5), (7.05, 1100, .8, .5), (7.5, 1060, .7, .45)):
        q = secs(.38); u = q / .38; x = voice(rng, f * .5 * (1 + .55 * np.sin(np.pi * u ** .6) - .2 * u), (0, OO), (.3, AH), (1, OO), breath=.12, size=1.75) * np.sin(np.pi * u) ** .8; mix.add(x, at, .6 * g, pan, .9)
    mix.part = 'wader'; walk, pace = cues['walk'], cues['pace']
    for i in range(-2, 15):
        at = walk + i * pace; x = (70 + i * 82) / 561 - 1; q = secs(.07); mix.add(hiss(rng, .07, 500, 3200) * np.exp(-q / .012) + .7 * np.sin(glide(260 + 1500 * q)) * np.exp(-q / .02), at, .5, x, .08)
    for at in (4.62, 4.82, 5.02, 6.3, 6.46, 7.9, 8.04, 8.17, 8.29):
        q = secs(.13); u = q / .13; f = 2650 * (1 + .28 * np.sin(np.pi * u ** .7)); mix.add((np.sin(glide(f)) + .35 * np.sin(2 * glide(f))) * np.sin(np.pi * u) ** .7, at, .2, np.clip((at - 4.9) / 1.75 - .9, -.9, .9), .5)
    mix.room(rng, 1.1, 4500, .4)


def frost(mix, cues, told, rng):
    down = [bool(x['finger'] and x['finger'][2]) for x in told]; at = np.array([(x['finger'] or [0, 0])[:2] for x in told], float); speed = np.hypot(*np.gradient(at, axis=0).T) * down
    pressed, fast = track(down, .03), np.clip(track(speed, .05) / 60, 0, 1.3); px = np.clip(track(at[:, 0], .05) / 561 - 1, -1, 1)
    mix.part = 'outside'
    for side in (-1, 1): mix.add(moving(pink(rng), 380 + 120 * drift(rng, .6), 1.5) * (.6 + .4 * drift(rng, .7)), gain=.035, pan=side * .8)
    mix.part = 'squeak'; f = 950 + 650 * fast + 380 * drift(rng, 5) + 90 * drift(rng, 30)                          # a glove on cold glass sticks and slips
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1; mix.add((band(saw, 900, 6500) * np.clip(drift(rng, 9) + .55, 0, 1) * .5 + band(white(rng), 1400, 6500) * .22) * pressed * (.35 + .65 * fast), gain=.34, pan=px * .5, wet=.25)
    a, b = cues['wipes']; rub = curve((0, 0), (a - .02, 0), (a + .06, 1), (b - .05, 1), (b + .05, 0), (10, 0)); turn = np.abs(np.sin(np.pi * 3.4 * (T - a) / (b - a)))
    mix.part = 'palm'; mix.add((band(white(rng), 500, 3600) * .35 + band(2 * ((np.cumsum(430 + 320 * turn) / SR) % 1) - 1, 500, 3200) * .3 * turn ** 3) * rub * (.35 + .65 * turn), gain=.75, pan=.2, wet=.2)
    mix.part = 'ice'
    for _ in range(260): w = rng.choice([0, 1], p=[.6, .4]); q = secs(.012); mix.add(hiss(rng, .012, 3500, 13000) * np.exp(-q / .0016), rng.uniform(.3, 5.2) if w == 0 else rng.uniform(5, 9.8), .5 * rng.uniform(.1, 1) ** 2, rng.uniform(-.8, .8), .5)
    mix.part = 'snow'                                                                                  # one flake comes down a scale of its own
    for k, n in enumerate((96, 91, 88, 93, 86, 84, 88, 81, 79)): mix.add(tone(note(n), 1.1, .4, BELLS), 5.25 + k * .245, .17, -.3 + k * .08, .7)
    for n in (60, 67, 72, 76): mix.add(pad(note(n), 4.9, 1.2, 1.4, 1200), 5.1, .07, (n - 68) * .05, .5)
    for k, n in enumerate((84, 88, 91, 96)): mix.add(tone(note(n), 1.3, .6, BELLS), 8.55 + k * .14, .15, k * .15 - .2, .7)
    mix.part = 'cat'; c = cues['cat']
    q = secs(.5); u = q / .5; mix.add(voice(rng, 430 * (1 + .5 * ease(u * 1.6) - .1 * u) * (1 + .09 * np.sin(TAU * 24 * q) * (u < .45)), (0, MM), (.35, EE), (.7, AH), (1, OO), breath=.05, size=1.35) * bell(.5, .4) ** .7, c, .5, .2, .35)
    for t in cues['taps']: q = secs(.12); mix.add(np.sin(TAU * 620 * q) * np.exp(-q / .02) + .5 * np.sin(TAU * 1730 * q) * np.exp(-q / .012) + .5 * hiss(rng, .12, 300, 2000) * np.exp(-q / .008), t, .8, .3, .4)
    purr = curve((0, 0), (8.05, 0), (8.5, 1), (10, .9)); wave = np.clip(np.sin(glide(25 + 1.5 * np.sin(TAU * .55 * T))), 0, 1) ** 3; mix.add(band(pink(rng), 120, 900) * wave * purr * (.7 + .3 * np.sin(TAU * .55 * T)), gain=.5, pan=.1)
    mix.room(rng, 1.3, 7000, .5)


def eclipse(mix, cues, told, rng):
    dark = track([x['total'] for x in told], .25); ring = track([x['ring'] for x in told], .1); start, end = cues['dark']; day = 1 - dark
    mix.part = 'day'                                                                                  # insects and birds, until somebody turns the light off
    for side, f in ((-1, 5200), (1, 5900)): mix.add(band(white(rng), f - 500, f + 500, 1) * (.6 + .4 * np.sin(TAU * 38 * T)) * np.clip(1 - T / (start + .4), 0, 1) ** .7, gain=.05, pan=side * .9)
    for _ in range(64):
        at = rng.uniform(0, start) ** 1.0 * rng.uniform(.5, 1); f = rng.uniform(2300, 4600); pan = rng.uniform(-1, 1)
        for m in range(rng.integers(2, 6)): q = secs(.065); u = q / .065; mix.add(np.sin(glide(f * (1 + rng.uniform(-.2, .25) * np.sin(np.pi * u)))) * np.sin(np.pi * u) ** 2, at + m * rng.uniform(.08, .1), .09 * (1 - .75 * at / start), pan, .5)
    for at, f in ((8.75, 3100), (9.0, 3500), (9.3, 3300), (9.5, 3900)):                                     # the first one to believe it
        for m in range(2): q = secs(.07); mix.add(np.sin(glide(f * (1 + .2 * np.sin(np.pi * q / .07)))) * np.sin(np.pi * q / .07) ** 2, at + m * .09, .1, .5, .7)
    mix.part = 'wind'
    for side in (-1, 1): mix.add(moving(pink(rng), 300 + 260 * curve((0, 0), (start, 1), (6, .3), (10, .2)), 1.4) * (.2 + curve((0, 0), (start, 1), (5.5, .25), (10, .1))) * (.7 + .3 * drift(rng, 1)), gain=.12, pan=side * .8)
    mix.part = 'moon'; mix.add(pad(note(26), 3.6, 2.8, .5, 500) + .6 * pad(note(38) * 1.005, 3.6, 3, .5, 700), start - 3.2, .32, 0, .3)
    for n in (38, 45): mix.add(pad(note(n), 6.3, .8, 1.5, 480), start + .2, .17, 0, .3)
    mix.part = 'choir'
    for n, g in ((50, .8), (57, .9), (62, 1), (66, .8), (69, .7), (74, .5)):
        for k in range(2):
            d = end - start + 1.6; q = secs(d); f = note(n) * (1 + .004 * (k - .5) * 2) * (1 + .006 * np.sin(TAU * (4.7 + k * .6) * q + n)); x = voice(rng, f, (0, OO), (.45, AH), (.8, AH), (1, OO), breath=.05, size=1.1 if n > 60 else 1)
            mix.add(x * np.clip(q / 1.3, 0, 1) ** 1.5 * np.clip((d - q) / 1.5, 0, 1), start + .15, .12 * g, (k - .5) * 1.5, .9)
    mix.part = 'stars'
    for k in range(13): mix.add(tone(note(rng.choice([86, 90, 93, 98, 102])), 1.5, .6, BELLS), start + .9 + k * .28, .05, rng.uniform(-.9, .9), .9)
    mix.part = 'ring'; at = end + .05
    for j, n in enumerate((62, 69, 74, 78, 81, 86, 93)): mix.add(tone(note(n), 10 - at, 1.3, BELLS), at + j * .022, .15, (j - 3) * .25, .8); mix.add(pad(note(n), 10 - at, .12, 1., 2600), at, .075, (3 - j) * .25, .6)
    q = secs(.9); mix.add(moving(white(rng, len(q)), 1200 + 7000 * (q / .9) ** 2, 1.5) * (q / .9) ** 2.5 * np.minimum(1, (.9 - q) / .03), at - .88, .3, 0, .5)
    mix.room(rng, 3.4, 5000, .8)


def lichen(mix, cues, told, rng):
    slow = cues['slows']; u = np.clip(T / slow, 0, 1); rate = curve((0, .5), (1.4, 1), (5.2, 1), (slow + .2, .1), (10, .06))             # how fast time goes
    mix.part = 'seasons'
    for side in (-1, 1):
        year = .5 + .5 * np.sin(glide(2.1 * rate) + side * .5); mix.add(moving(pink(rng), 350 + 1700 * year, 1.1) * (.25 + .75 * year ** 2) * np.clip(rate * 1.2 - .05, 0, 1), gain=.17, pan=side * .8)
        mix.add(moving(pink(rng), 300, 1), gain=.022, pan=side * .7)
    mix.part = 'growth'
    for _ in range(620):                                                                              # thirty years of very small noises
        at = rng.beta(1.6, 1.7) * slow; q = secs(.03); f = rng.uniform(500, 2400); mix.add(np.sin(glide(f * (1 + 22 * q))) * np.exp(-q / .006), at, .12 * rng.uniform(.2, 1) ** 2, rng.uniform(-1, 1), .25)
    mix.part = 'music'; beat = np.cumsum(rate) / SR * 7.2; step = 0; shape = (50, 57, 62, 65, 69, 65, 62, 57)
    for k in range(int(beat[-1]) + 1):                                                                # the same eight notes, slowing down with everything else
        at = np.searchsorted(beat, k) / SR; r = rate[min(N - 1, int(at * SR))]; n = shape[k % 8] + (0, -4, 3, -2)[(k // 8) % 4] * (k % 8 in (0, 1, 7)) + 12
        mix.add(tone(note(n), min(2.6, 10 - at) if r < .6 else .9, .3 + .9 * (1 - r), MARIMBA if r > .3 else BELLS), at, .2 + .1 * (1 - r), (k % 8 - 3.5) * .15, .4)
    for n, g in ((38, 1), (50, .7), (57, .6), (64, .4)): mix.add(pad(note(n), 9.9, 1.5, 1.2, 800), .05, .12 * g, (n % 3 - 1) * .4, .4)
    mix.part = 'snail'
    for at, way in cues['snails']: q = secs(.6); v = q / .6; mix.add(moving(white(rng, len(q)), 900 + 2600 * np.sin(np.pi * v), 4) * bell(.6), at - .03, .55, way * (2 * v - 1), .2); mix.add(np.sin(glide(500 + 1500 * np.sin(np.pi * v))) * bell(.6), at - .03, .07, way * (2 * v - 1), .2)
    q = secs(1.1); v = q / 1.1; mix.add((moving(white(rng, len(q)), 2600 * (1 - v) ** 1.5 + 200, 4) * .5 + .1 * np.sin(glide(1100 * (1 - v) ** 1.6 + 90))) * bell(1.1, .3), 6.4, .6, -.8 + v, .2)
    for k in range(4): q = secs(.09); mix.add(moving(white(rng, len(q)), 400 + 900 * q / .09, 6) * bell(.09), 7.8 + k * .5, .4, .3, .1)
    mix.part = 'drip'; q = secs(.12); mix.add(np.sin(glide(700 + 900 * (q / .12) ** 2)) * np.exp(-q / .03), 8.95, .2, -.5, 1.2)
    mix.room(rng, 2.2, 5000, .6)


def heard(x):
    """the loudest twentieth of a second in every second, in dB, as the ear weighs it"""
    f = np.fft.rfftfreq(N, 1 / SR) ** 2 + 1e-9
    a = 12194 ** 2 * f ** 2 / ((f + 20.6 ** 2) * np.sqrt((f + 107.7 ** 2) * (f + 737.9 ** 2)) * (f + 12194 ** 2)) * 1.26
    y = (np.fft.irfft(np.fft.rfft(x) * a, N) ** 2).reshape(SECONDS, 20, -1).mean(2).max(1)
    return ' '.join(f'{v:4.0f}' for v in 10 * np.log10(y + 1e-9))

LIMIT = 'aresample=192000,alimiter=limit=0.66:level=false:attack=3:release=90,aresample=48000'

def level(name, mix, want=-14.5):
    """writes the wav, and finds the gain that makes it as loud as other videos once the limiter has caught the peaks"""
    x = mix.dry * np.minimum(1, (SECONDS - T) / .18)[:, None] * np.minimum(1, T / .012)[:, None]
    wavfile.write(f'{name}.wav', SR, np.int16(x / np.abs(x).max() * 30000)); gain = 0
    for _ in range(3):
        said = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{name}.wav', '-af', f'volume={gain}dB,{LIMIT},loudnorm=print_format=json', '-f', 'null', '-'],
                              capture_output=True, text=True).stderr
        gain += want - float(json.loads(said[said.rindex('{'):said.rindex('}') + 1])['input_i'])
    return round(gain, 2)


if __name__ == '__main__':
    name, out = (sys.argv[1:] + [None])[:2]
    mix = Mix(); told = json.load(open(f'{name}.json')); globals()[name.replace('-', '_')](mix, told['cues'], told['frames'], np.random.default_rng(7))
    if out == 'parts':
        for part, x in mix.parts.items(): print(f'{name:>13} {part:12}', heard(x))
    else:
        gain = level(name, mix)
        if out:
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{name}-silent.mp4', '-i', f'{name}.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', f'volume={gain}dB,{LIMIT}',
                            '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-t', str(SECONDS), out], check=True)
