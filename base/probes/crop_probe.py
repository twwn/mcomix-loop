"""Probe: border_box() on synthetic scans with scanner artifacts.

Copy under test/, run alone under the gate's xvfb-run with -s -k Probe
or -k Timing (old = HEAD's image_tools), remove the copy.  Prints one line per case: the box found against the drawing,
and the cost of a call.  Not part of the suite.
"""

import random
import time
from io import BytesIO

from PIL import Image, ImageDraw, ImageFilter  # noqa: F401

from mcomix import image_tools

from . import MComixTest

SIZE = (1600, 2400)
ART = (140, 180, 1460, 2220)


def _art(page, box=ART, colour=(25, 25, 25)):
    draw = ImageDraw.Draw(page)
    left, top, right, bottom = box
    # Panels with borders and hatching, as a comic page.
    mid_y = (top + bottom) // 2
    mid_x = (left + right) // 2
    for panel in ((left, top, right, mid_y - 20), (left, mid_y + 20, mid_x - 15, bottom),
                  (mid_x + 15, mid_y + 20, right, bottom)):
        draw.rectangle(panel, outline=colour, width=5)
        for line in range(panel[1] + 30, panel[3] - 30, 45):
            draw.line((panel[0] + 40, line, panel[2] - 40, min(panel[3] - 30, line + 25)),
                      fill=colour, width=2)
    return page


def _jpeg(page, quality=80):
    data = BytesIO()
    page.save(data, 'JPEG', quality=quality)
    return Image.open(data).convert('RGB')


def clean():
    return _art(Image.new('RGB', SIZE, 'white')), ART


def specks():
    page, art = clean()
    draw = ImageDraw.Draw(page)
    rng = random.Random(3)
    for _ in range(12):
        side = rng.choice('ltrb')
        if side == 'l':
            x, y = rng.randrange(10, ART[0] - 20), rng.randrange(0, SIZE[1])
        elif side == 'r':
            x, y = rng.randrange(ART[2] + 20, SIZE[0] - 10), rng.randrange(0, SIZE[1])
        elif side == 't':
            x, y = rng.randrange(0, SIZE[0]), rng.randrange(10, ART[1] - 20)
        else:
            x, y = rng.randrange(0, SIZE[0]), rng.randrange(ART[3] + 20, SIZE[1] - 10)
        r = rng.randrange(2, 6)
        draw.ellipse((x - r, y - r, x + r, y + r), fill=(40, 40, 40))
    return page, art


def black_strip():
    page, art = clean()
    ImageDraw.Draw(page).rectangle((0, 0, 70, SIZE[1]), fill=(12, 12, 12))
    return page, art


def black_strip_top():
    page, art = clean()
    ImageDraw.Draw(page).rectangle((0, 0, SIZE[0], 60), fill=(20, 20, 20))
    return page, art


def skewed():
    paper, _ = clean()
    paper = paper.resize((SIZE[0] - 120, SIZE[1] - 120))
    scale = (SIZE[0] - 120) / SIZE[0]
    turned = paper.rotate(1.2, expand=True, fillcolor=(15, 15, 15),
                          resample=Image.Resampling.BICUBIC)
    page = Image.new('RGB', SIZE, (15, 15, 15))
    page.paste(turned, ((SIZE[0] - turned.width) // 2,
                        (SIZE[1] - turned.height) // 2))
    # The drawing's box, as turned: approximate by the scaled box,
    # widened by what the turn moves its corners.
    ox = (SIZE[0] - turned.width) // 2 + (turned.width - paper.width) // 2
    oy = (SIZE[1] - turned.height) // 2 + (turned.height - paper.height) // 2
    art = tuple(round(v * scale) for v in ART)
    art = (art[0] + ox - 25, art[1] + oy - 15, art[2] + ox + 25, art[3] + oy + 15)
    return page, art


def lid_and_edge():
    """A paper edge as a grey line, a lighter grey scanner lid beyond."""
    page = Image.new('RGB', SIZE, (200, 200, 200))
    draw = ImageDraw.Draw(page)
    draw.rectangle((40, 30, SIZE[0] - 40, SIZE[1] - 30), fill='white',
                   outline=(110, 110, 110), width=3)
    return _art(page), ART


def yellowed():
    gradient = Image.linear_gradient('L').rotate(90).resize(SIZE)
    light = Image.new('RGB', SIZE, (248, 242, 222))
    dark = Image.new('RGB', SIZE, (212, 200, 170))
    page = Image.composite(light, dark, gradient)
    return _art(page, colour=(40, 35, 30)), ART


def gutter_shadow():
    page, art = clean()
    shadow = Image.linear_gradient('L').rotate(90).resize((100, SIZE[1]))
    dark = Image.new('RGB', (100, SIZE[1]), (110, 110, 110))
    strip = Image.composite(dark, page.crop((SIZE[0] - 100, 0, SIZE[0], SIZE[1])),
                            shadow.point(lambda v: v))
    page.paste(strip, (SIZE[0] - 100, 0))
    return page, art


def noisy():
    page, art = clean()
    noise = Image.effect_noise(SIZE, 30).convert('RGB')
    page = Image.blend(page, noise, 0.25)
    return _jpeg(page, 55), art


def page_number():
    page, art = clean()
    draw = ImageDraw.Draw(page)
    draw.text((SIZE[0] // 2 - 10, 2290), '127', fill=(20, 20, 20), font_size=34)
    return page, (ART[0], ART[1], ART[2], 2290 + 34)


def full_bleed():
    page = Image.linear_gradient('L').resize(SIZE).convert('RGB')
    page = page.filter(ImageFilter.GaussianBlur(3))
    return page, (0, 0) + SIZE


def screentone_margin():
    """A grey tone that bleeds to the top edge only."""
    page, art = clean()
    tone = Image.new('RGB', (SIZE[0], ART[1] + 300), 'white')
    draw = ImageDraw.Draw(tone)
    for y in range(0, tone.height, 4):
        for x in range(0, SIZE[0], 4):
            draw.rectangle((x, y, x + 1, y + 1), fill=(60, 60, 60))
    page.paste(tone.crop((0, 0, SIZE[0], ART[1] + 300)), (0, 0))
    return page, (0, 0, SIZE[0], ART[3])


CASES = (clean, specks, black_strip, black_strip_top, skewed, lid_and_edge,
         yellowed, gutter_shadow, noisy, page_number, full_bleed,
         screentone_margin)


class CropProbe(MComixTest):

    def test_probe(self):
        for case in CASES:
            page, art = case()
            page = _jpeg(page, 85)
            pixbuf = image_tools.pil_to_pixbuf(page)
            times = []
            for _ in range(5):
                fresh = image_tools.pil_to_pixbuf(page)
                start = time.perf_counter()
                image_tools.border_box(fresh)
                times.append((time.perf_counter() - start) * 1000)
            box = image_tools.border_box(pixbuf)
            # Positive: margin kept; negative: drawing cut.
            errors = (art[0] - box[0], art[1] - box[1],
                      box[2] - art[2], box[3] - art[3])
            print('PROBE %-18s box %-24s art %-24s kept/cut %-22s %.2f ms' % (
                case.__name__, box, art, errors, min(times)), flush=True)


def dark_page():
    """A night scene with a thin white margin."""
    page = Image.new('RGB', SIZE, 'white')
    draw = ImageDraw.Draw(page)
    draw.rectangle((60, 70, SIZE[0] - 60, SIZE[1] - 70), fill=(10, 10, 20))
    rng = random.Random(5)
    for _ in range(40):
        x, y = rng.randrange(80, SIZE[0] - 80), rng.randrange(90, SIZE[1] - 90)
        draw.ellipse((x - 2, y - 2, x + 2, y + 2), fill='white')
    return page, (60, 70, SIZE[0] - 59, SIZE[1] - 69)


def corner_bleed():
    """The old test's drawing reaching the top left corner."""
    page = Image.new('RGB', SIZE, 'white')
    ImageDraw.Draw(page).rectangle((0, 0, 1480, 2250), fill='navy')
    return page, (0, 0, 1481, 2251)


def scanner_corner():
    """Pushed into the scanner's corner: black along the top and left."""
    page, art = clean()
    draw = ImageDraw.Draw(page)
    draw.rectangle((0, 0, SIZE[0], 50), fill=(10, 10, 10))
    draw.rectangle((0, 0, 45, SIZE[1]), fill=(10, 10, 10))
    return page, art
CASES = (clean, dark_page, corner_bleed, scanner_corner) + CASES[1:]


def gradient():
    return Image.linear_gradient('L').resize(SIZE).convert('RGB'), (0, 0) + SIZE


def blank_line():
    page = Image.new('RGB', SIZE, 'white')
    _art(page, (700, 1100, 900, 1200))
    return page, (0, 0) + SIZE


def light_panel():
    """A pale grey panel without a border, next to the white margin."""
    page = Image.new('RGB', SIZE, 'white')
    ImageDraw.Draw(page).rectangle(ART, fill=(205, 205, 205))
    _art(page, (ART[0] + 60, ART[1] + 60, ART[2] - 60, ART[3] - 60))
    return page, ART


CASES = CASES + (gradient, blank_line, light_panel)


class CropTiming(MComixTest):

    def test_timing(self):
        import subprocess, types
        source = subprocess.run(['git', 'show', 'HEAD:mcomix/image_tools.py'],
                                capture_output=True, text=True, check=True).stdout
        old = types.ModuleType('old_image_tools')
        old.__file__ = image_tools.__file__
        exec(compile(source, 'old_image_tools.py', 'exec'), old.__dict__)
        pages = {
            'blank 1600x2400': Image.new('RGB', SIZE, 'white'),
            'clean 1600x2400': clean()[0],
            'clean 4000x6000': clean()[0].resize((4000, 6000)),
            'clean 800x1200': clean()[0].resize((800, 1200)),
            'rgba 1600x2400': clean()[0].convert('RGBA'),
        }
        for name, page in pages.items():
            for label, module in (('old', old), ('new', image_tools)):
                times = []
                for _ in range(7):
                    pixbuf = image_tools.pil_to_pixbuf(page)
                    start = time.perf_counter()
                    module.border_box(pixbuf)
                    times.append((time.perf_counter() - start) * 1000)
                times.sort()
                print('PROBE %-16s %s best %.2f median %.2f ms' % (name, label, times[0], times[3]), flush=True)
