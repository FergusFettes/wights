"""Crop a fraction box (x0 y0 x1 y1) of an image, so that a figure holding both spans can be cut before it is seen."""
import sys
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
src, dst, *b = sys.argv[1:]
im = Image.open(src).convert("L"); w, h = im.size; x0, y0, x1, y1 = map(float, b)
im = im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))
if im.width > 1400: im = im.resize((1400, int(im.height * 1400 / im.width)))
im.save(dst); print(im.size)
