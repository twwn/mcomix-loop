"""Probe: border_box() against HEAD's on 300 random scans (seed 11).

Copy under test/, run alone under the gate's xvfb-run with -s; SAVE=<dir>
writes the pages where the tree cuts more drawing than HEAD.  Most such
pages are 1-px lines that average into the paper, or a frame drawn on
the page edge, which looks like the paper's own edge."""

import random
import subprocess
import types
from io import BytesIO

from PIL import Image, ImageDraw

from mcomix import image_tools

from . import MComixTest


def _old():
    source = subprocess.run(['git', 'show', 'HEAD:mcomix/image_tools.py'],
                            capture_output=True, text=True, check=True).stdout
    module = types.ModuleType('old_image_tools')
    module.__file__ = image_tools.__file__
    exec(compile(source, 'old_image_tools.py', 'exec'), module.__dict__)
    return module


def _page(rng):
    width = rng.randrange(800, 2600)
    height = int(width * rng.uniform(1.2, 1.6))
    dark = rng.random() < 0.15
    paper = (rng.randrange(0, 40),) * 3 if dark else tuple(
        rng.randrange(225, 256) for _ in range(3))
    ink = (rng.randrange(200, 256),) * 3 if dark else (rng.randrange(0, 60),) * 3
    page = Image.new('RGB', (width, height), paper)
    draw = ImageDraw.Draw(page)
    sides = []
    for side, length in zip('ltrb', (width, height, width, height)):
        sides.append(0 if rng.random() < 0.12 else int(length * rng.uniform(0.02, 0.14)))
    art = [sides[0], sides[1], width - sides[2], height - sides[3]]
    kind = rng.choice(('panels', 'fill', 'lines'))
    if kind == 'fill':
        draw.rectangle((art[0], art[1], art[2] - 1, art[3] - 1),
                       fill=tuple(rng.randrange(0, 256) for _ in range(3)))
        for _ in range(30):
            x, y = rng.randrange(art[0], art[2]), rng.randrange(art[1], art[3])
            draw.ellipse((x - 20, y - 20, x + 20, y + 20), fill=ink)
    else:
        draw.rectangle((art[0], art[1], art[2] - 1, art[3] - 1), outline=ink,
                       width=rng.randrange(2, 7) if kind == 'panels' else 1)
        for _ in range(rng.randrange(5, 40)):
            x0, y0 = rng.randrange(art[0], art[2]), rng.randrange(art[1], art[3])
            x1, y1 = rng.randrange(art[0], art[2]), rng.randrange(art[1], art[3])
            draw.line((x0, y0, x1, y1), fill=ink, width=rng.randrange(1, 5))
    artifacts = []
    if rng.random() < 0.4:
        artifacts.append('specks')
        for _ in range(rng.randrange(1, 15)):
            x, y = rng.randrange(width), rng.randrange(height)
            if art[0] - 15 < x < art[2] + 15 and art[1] - 15 < y < art[3] + 15:
                continue
            r = rng.randrange(1, 5)
            draw.ellipse((x - r, y - r, x + r, y + r), fill=ink)
    if rng.random() < 0.3:
        artifacts.append('strip')
        colour = (rng.randrange(0, 70),) * 3
        for side in rng.sample('ltrb', rng.randrange(1, 3)):
            depth = int(rng.uniform(0.005, 0.6) * sides['ltrb'.index(side)])
            if not depth:
                continue
            box = {'l': (0, 0, depth, height), 't': (0, 0, width, depth),
                   'r': (width - depth, 0, width, height),
                   'b': (0, height - depth, width, height)}[side]
            draw.rectangle(box, fill=colour)
    if rng.random() < 0.3:
        artifacts.append('noise')
        page = Image.blend(page, Image.effect_noise((width, height), 40).convert('RGB'), 0.2)
    data = BytesIO()
    page.save(data, 'JPEG', quality=rng.randrange(40, 95))
    return Image.open(data).convert('RGB'), art, kind, artifacts


class CropFuzz(MComixTest):

    def test_fuzz(self):
        old = _old()
        rng = random.Random(11)
        tally = {'old': [0, 0, 0, 0], 'new': [0, 0, 0, 0]}
        import os
        for case in range(300):
            page, art, kind, artifacts = _page(rng)
            block = max(1, min(page.size) // 400)
            seen = {}
            for name, module in (('old', old), ('new', image_tools)):
                box = module.border_box(image_tools.pil_to_pixbuf(page))
                errors = (art[0] - box[0], art[1] - box[1],
                          box[2] - art[2], box[3] - art[3])
                cut = [e for e in errors if e < -2 * block]
                kept = sum(max(0, e - 2 * block) for e in errors)
                tally[name][0] += bool(cut)
                tally[name][1] += kept
                tally[name][2] += box == (0, 0) + page.size
                tally[name][3] -= sum(cut)
                seen[name] = (-sum(cut), box)
            if seen['new'][0] > seen['old'][0] + 30:
                print('PROBE WORSE', case, kind, artifacts, page.size, art, seen, flush=True)
                if os.environ.get('SAVE'):
                    page.save(os.path.join(os.environ['SAVE'], 'case%d.jpg' % case))
        for name, (cuts, kept, whole, px) in tally.items():
            print('PROBE', name, 'pages cutting the drawing', cuts, 'px cut', px,
                  'margin px kept', kept, 'left whole', whole, flush=True)
