"""Draws the favicons: the "a" from the MadeByAmar logo, white on Violet.

Reads source/brand/logo.svg, writes source/brand/favicon.svg (the master), then
site/favicon.ico (16/32/48), site/favicon-192.png and site/apple-touch-icon.png (180).
Usage: python3 scripts/favicon.py   (then `make build`)
"""
import re
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
VIOLET, WHITE = '#5700ff', '#ffffff'
GLYPH = (3, 4)          # subpaths of the logo that draw the first "a" of "amar": outline, then counter
HEIGHT = .66            # glyph height as a share of the icon
RADIUS = .22            # corner radius as a share of the icon; the iOS icon stays square, iOS rounds it
BIG = 2048


def points(path):
    """Flatten one absolute M/L/C/Z subpath to a list of points."""
    out, cur = [], None
    for cmd, args in re.findall(r'([MLCZz])([^MLCZz]*)', path):
        n = [float(x) for x in re.findall(r'-?\d*\.?\d+', args)]
        if cmd in 'ML':
            for i in range(0, len(n), 2):
                cur = (n[i], n[i + 1]); out.append(cur)
        elif cmd == 'C':
            for i in range(0, len(n), 6):
                p = [cur, *zip(n[i:i + 6:2], n[i + 1:i + 6:2])]
                for k in range(1, 25):
                    t, u = k / 24, 1 - k / 24
                    out.append(tuple(u**3 * p[0][a] + 3*u*u*t * p[1][a] + 3*u*t*t * p[2][a] + t**3 * p[3][a] for a in (0, 1)))
                cur = p[3]
    return out


logo = re.search(r' d="([^"]+)"', (ROOT / 'source/brand/logo.svg').read_text())[1]
subs = [s for s in re.split(r'(?=M)', logo) if s.strip()]
assert not re.search(r'[^MLCZz\d\s.,-]', ''.join(subs[i] for i in GLYPH)), 'logo path uses commands this script does not read'
shapes = [points(subs[i]) for i in GLYPH]
xs, ys = zip(*shapes[0])
scale = HEIGHT / (max(ys) - min(ys))
dx, dy = .5 - scale * (min(xs) + max(xs)) / 2, .5 - scale * (min(ys) + max(ys)) / 2

glyph = Image.new('L', (BIG, BIG), 0)
for s in shapes:
    one = Image.new('L', (BIG, BIG), 0)
    ImageDraw.Draw(one).polygon([((x * scale + dx) * BIG, (y * scale + dy) * BIG) for x, y in s], fill=255)
    glyph = ImageChops.difference(glyph, one)
square = Image.new('RGB', (BIG, BIG), VIOLET)
square.paste(WHITE, mask=glyph)
mask = Image.new('L', (BIG, BIG), 0)
ImageDraw.Draw(mask).rounded_rectangle((0, 0, BIG - 1, BIG - 1), RADIUS * BIG, fill=255)
rounded = square.convert('RGBA')
rounded.putalpha(mask)

size = lambda im, n: im.resize((n, n), Image.LANCZOS)
size(square, 180).save(ROOT / 'site/apple-touch-icon.png')
size(rounded, 192).save(ROOT / 'site/favicon-192.png')
size(rounded, 48).save(ROOT / 'site/favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)],
                       append_images=[size(rounded, 16), size(rounded, 32)])
(ROOT / 'source/brand/favicon.svg').write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" rx="{RADIUS*512:.0f}" fill="{VIOLET}"/>'
    f'<path fill="{WHITE}" fill-rule="evenodd" transform="translate({dx*512:.2f} {dy*512:.2f}) scale({scale*512:.4f})" d="{"".join(subs[i] for i in GLYPH).strip()}"/></svg>\n')
print('Wrote favicon.ico, favicon-192.png, apple-touch-icon.png and source/brand/favicon.svg')
