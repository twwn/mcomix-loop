"""Synthesized covers for mcomix-covers.png: synth_covers.py <outdir>.

50 covers of 480x720, ten to a row, Book-01.jpg on.  One colour field
runs over the whole sheet (hue across, lightness and chroma in waves),
so each cover's ground starts where its neighbour's ends; on each, a
geometric form in tones near its own ground, with a few accents.
numpy and Pillow; drawn at twice the size and reduced.
"""
import colorsys
import math
import os
import random
import sys

import numpy
from PIL import Image, ImageDraw, ImageFilter

COLUMNS, ROWS, W, H = 10, 5, 480, 720
SS = 2


def field(u, v):
    """The colour at (<u>, <v>) of the sheet, each 0 to 1, as arrays."""
    hue = (0.60 + 0.82 * u + 0.16 * v
           + 0.035 * numpy.sin(2 * math.pi * (1.3 * v + 0.6 * u))) % 1.0
    light = (0.47 + 0.13 * numpy.sin(2 * math.pi * (0.9 * u - 0.8 * v))
             + 0.06 * numpy.cos(2 * math.pi * (1.7 * v + 0.4 * u)))
    sat = 0.62 + 0.12 * numpy.cos(2 * math.pi * (u + v))
    # Yellow and green read lighter than blue: even them out.
    light = light - 0.05 * numpy.cos(2 * math.pi * (hue - 0.25))
    return hls(hue, light, sat)


def hls(h, l, s):
    h, l, s = numpy.broadcast_arrays(h, l, s)
    c = (1 - numpy.abs(2 * l - 1)) * s
    k = lambda n: (n + h * 12) % 12
    a = c / 2
    f = lambda n: l - a * numpy.clip(
        numpy.minimum(k(n) - 3, 9 - k(n)), -1, 1)
    return numpy.stack([f(0), f(8), f(4)], axis=-1)


def tone(u, v, dl=0.0, dh=0.0):
    """The sheet's colour at a point, lighter by <dl>, its hue by <dh>."""
    r, g, b = field(numpy.array(u), numpy.array(v))
    h, l, s = colorsys.rgb_to_hls(*map(float, (r, g, b)))
    r, g, b = colorsys.hls_to_rgb((h + dh) % 1, min(.94, max(.07, l + dl)),
                                  min(1, s * 1.05))
    return tuple(round(255 * x) for x in (r, g, b))


def circles(d, p, r):
    cx, cy = p(.5, r.uniform(.4, .6))
    for i, k in enumerate((.46, .36, .26, .16, .07)):
        q = k * W * SS
        d.ellipse((cx - q, cy - q, cx + q, cy + q),
                  fill=p.c(.10 * (-1) ** i + .05 * i))


def peaks(d, p, r):
    x, y = p(r.uniform(.3, .7), .27)
    q = .14 * W * SS
    d.ellipse((x - q, y - q, x + q, y + q), fill=p.c(.34, .04))
    for i in range(4):
        base = .48 + .12 * i
        points = [p(0, 1), p(0, base)]
        for j in range(1, 6):
            points.append(p(j / 5 - .1, base - r.uniform(.04, .16)
                            * (j % 2) + .03))
        d.polygon(points + [p(1, base), p(1, 1)], fill=p.c(.10 - .10 * i))


def triangles(d, p, r):
    n, m = 4, 6
    for i in range(n):
        for j in range(m):
            a, b = p(i / n, j / m), p((i + 1) / n, (j + 1) / m)
            c, e = p((i + 1) / n, j / m), p(i / n, (j + 1) / m)
            one, two = r.choice((((a, c, e), (c, b, e)),
                                 ((a, c, b), (a, b, e))))
            d.polygon(one, fill=p.c(r.uniform(-.16, .18)))
            d.polygon(two, fill=p.c(r.uniform(-.16, .18)))


def arcs(d, p, r):
    n, m = 2, 3
    q = W * SS / n
    for i in range(n):
        for j in range(m):
            x, y = i * q, j * q
            ox, oy = r.choice(((0, 0), (1, 0), (0, 1), (1, 1)))
            for k, f in enumerate((1, .72, .44, .18)):
                cx, cy, rad = x + ox * q, y + oy * q, f * q
                tile = Image.new('L', (int(q), int(q)), 0)
                ImageDraw.Draw(tile).ellipse(
                    (cx - x - rad, cy - y - rad, cx - x + rad, cy - y + rad),
                    fill=255)
                d._image.paste(p.c(-.13 + .12 * k if (i + j) % 2
                                   else .15 - .11 * k),
                               (int(x), int(y)), tile)


def stripes(d, p, r):
    slope = r.choice((-.5, .5))
    for i in range(-4, 12, 2):
        y = i / 8
        d.polygon((p(0, y), p(1, y + slope), p(1, y + slope + .11),
                   p(0, y + .11)), fill=p.c(r.uniform(-.14, .18)))
    x, y = p(.5, .5)
    q = .27 * W * SS
    d.ellipse((x - q, y - q, x + q, y + q), fill=p.c(.30, .03))


def waves(d, p, r):
    phase = r.uniform(0, 6)
    for i in range(7):
        y = .2 + .125 * i
        top = [p(x / 60, y + .035 * math.sin(phase + i * .9 + x / 60 * 6.28))
               for x in range(61)]
        d.polygon(top + [p(1, 1), p(0, 1)], fill=p.c(.20 - .055 * i))


def diamonds(d, p, r):
    for i in range(5):
        k = .5 - .1 * i
        d.polygon((p(.5, .5 - k), p(.5 + k, .5), p(.5, .5 + k),
                   p(.5 - k, .5)), fill=p.c((-.12, .12)[i % 2] + .03 * i))


def hexagons(d, p, r):
    q = W * SS / 5
    for row in range(-1, 9):
        for col in range(-1, 5):
            x = (col + .5 * (row % 2)) * q * 1.732
            y = row * q * 1.5
            d.polygon([(x + q * .93 * math.sin(a * math.pi / 3),
                        y + q * .93 * math.cos(a * math.pi / 3))
                       for a in range(6)], fill=p.c(r.uniform(-.15, .2)))


def rays(d, p, r):
    cx, cy = p(.5, r.choice((.36, .64)))
    n = 24
    for i in range(0, n, 2):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        far = 2 * H * SS
        d.polygon(((cx, cy), (cx + far * math.cos(a), cy + far * math.sin(a)),
                   (cx + far * math.cos(b), cy + far * math.sin(b))),
                  fill=p.c(.10))
    for q, dl in ((.24, .30), (.15, -.12)):
        q *= W * SS
        d.ellipse((cx - q, cy - q, cx + q, cy + q), fill=p.c(dl))


def towers(d, p, r):
    x, y = p(r.uniform(.25, .75), .24)
    q = .13 * W * SS
    d.ellipse((x - q, y - q, x + q, y + q), fill=p.c(.32, .03))
    for layer in range(3):
        at = 0.0
        while at < 1:
            w = r.uniform(.1, .2)
            d.rectangle((*p(at, r.uniform(.36, .52) + .15 * layer),
                         *p(min(1, at + w), 1)), fill=p.c(.07 - .1 * layer))
            at += w


FORMS = (circles, peaks, triangles, arcs, waves, stripes, diamonds,
         hexagons, rays, towers)


def cover(index):
    col, row = index % COLUMNS, index // COLUMNS
    rng = random.Random(1000 + index)
    xs = (col + (numpy.arange(W * SS) + .5) / (W * SS)) / COLUMNS
    ys = (row + (numpy.arange(H * SS) + .5) / (H * SS)) / ROWS
    u, v = numpy.meshgrid(xs, ys)
    ground = Image.fromarray(
        (numpy.clip(field(u, v), 0, 1) * 255).astype('uint8'))

    def p(x, y):
        return x * W * SS, y * H * SS
    p.c = lambda dl=0.0, dh=0.0: tone((col + .5) / COLUMNS, (row + .5) / ROWS,
                                      dl, dh)
    # Along a row and down a column no form follows itself.
    form = FORMS[(index * 3 + row * 4 + index // 20) % len(FORMS)]
    drawn = ground.copy()
    draw = ImageDraw.Draw(drawn)
    form(draw, p, rng)
    # The form's own tones follow the field too, and it fades into the
    # ground towards the edges, where the neighbours begin.
    mid = numpy.array(p.c(), float)
    shift = numpy.asarray(ground, float) - mid
    moved = numpy.clip(numpy.asarray(drawn, float) + .85 * shift
                       * (numpy.asarray(drawn) != numpy.asarray(ground)
                          ).any(axis=-1, keepdims=True), 0, 255)
    x = numpy.minimum(numpy.linspace(0, 1, W * SS),
                      numpy.linspace(1, 0, W * SS))
    y = numpy.minimum(numpy.linspace(0, 1, H * SS),
                      numpy.linspace(1, 0, H * SS)) * H / W
    edge = numpy.minimum(*numpy.meshgrid(x, y))
    keep = numpy.clip(edge / .16, 0, 1)
    keep = (keep * keep * (3 - 2 * keep))[..., None]
    out = moved * keep + numpy.asarray(ground, float) * (1 - keep)
    return Image.fromarray(out.astype('uint8')).resize(
        (W, H), Image.Resampling.LANCZOS)


if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    for index in range(COLUMNS * ROWS):
        cover(index).save(os.path.join(sys.argv[1], 'Book-%02d.jpg'
                                       % (index + 1)), quality=93)
