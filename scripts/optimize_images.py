#!/usr/bin/env python3
"""Make responsive AVIF + WebP variants of every image in source/images/.

Input:  source/images/<name>.png   (lossless masters, exported from Figma at 1x)
        source/images/<name>.jpg   (art-* tiles that only exist as JPEG)
Output: site/img/<name>-<width>.avif and .webp, plus data/images.json
        (original size + generated widths, read by scripts/build.py)

  python3 scripts/optimize_images.py            # all images
  python3 scripts/optimize_images.py nswp-03    # only names starting with these prefixes
Needs Pillow 11.3+ (built-in AVIF support).
"""
import json, os, pathlib, sys
from multiprocessing import Pool
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, OUT, DB = ROOT / "source/images", ROOT / "site/img", ROOT / "data/images.json"

def widths(name, w):
    """Breakpoints per image family; never upscale past the master's width."""
    if name.startswith("card-"): ws = [485, 970]
    elif name == "about-portrait": ws = [360, 720, 1080]
    elif name in ("home-hero", "texture"): ws = [720, 1080, 1440]
    elif name.startswith("og-"): ws = [1200]   # social share cards (1200x630)
    elif name.startswith("art-"): ws = sorted({min(x, w) for x in (480, 960, 1440)})   # home and case-study tiles
    else: ws = [480, 960, 1440]          # case-study slices and posters
    return [x for x in ws if x <= w] or [w]

def job(path):
    name = path.stem
    src = Image.open(path)
    im = src.convert("RGBA" if "A" in src.getbands() else "RGB")   # keep transparency (cut-out portraits)
    busy = name.startswith("exp-") or name == "card-experimental"   # noisy artwork hides artifacts
    out = {"w": im.width, "h": im.height, "sizes": []}
    for w in widths(name, im.width):
        r = im if w == im.width else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        r.save(OUT / f"{name}-{w}.avif", quality=48 if busy else 58, speed=6)
        r.save(OUT / f"{name}-{w}.webp", quality=72 if busy else 80, method=6)
        if name.startswith(("og-", "card-")) and w == max(widths(name, im.width)):   # share images also get a JPEG: some apps (LinkedIn) won't show WebP previews
            r.save(OUT / f"{name}-{w}.jpg", quality=86, optimize=True, progressive=True)
        out["sizes"].append(w)
    return name, out

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    prefixes = sys.argv[1:]
    files = sorted(p for p in (*SRC.glob("*.png"), *SRC.glob("*.jpg")) if not prefixes or p.stem.startswith(tuple(prefixes)))
    db = json.loads(DB.read_text()) if DB.exists() else {}
    with Pool(os.cpu_count()) as pool:
        db.update(dict(pool.map(job, files)))
    DB.write_text(json.dumps(dict(sorted(db.items())), indent=1) + "\n")
    print(f"Optimized {len(files)} images -> site/img/")
