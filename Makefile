# MBA portfolio: common tasks. Requires Python 3.10+ and Pillow 11.3+ (pip install -r requirements.txt)
PY ?= python3
PORT ?= 8000

.PHONY: all images build preview check serve clean-img

all: images build check          ## regenerate everything from source/

images:                          ## source/images/*.png -> site/img/*.avif|webp + data/images.json
	$(PY) scripts/optimize_images.py

build:                           ## data/*.json + templates -> site/*.html (AVIF + WebP)
	$(PY) scripts/build.py

preview:                         ## WebP-only HTML for the claude.ai artifact preview
	$(PY) scripts/build.py --no-avif

check:                           ## verify every local reference in site/ resolves
	$(PY) scripts/check.py

serve:                           ## local server at http://localhost:$(PORT) (/contact -> contact.html, like Pages)
	$(PY) scripts/serve.py $(PORT)

clean-img:                       ## delete generated images (rerun `make images` after)
	rm -f site/img/*.avif site/img/*.webp
