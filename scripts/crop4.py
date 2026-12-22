"""Fig. 4 of Coulson et al. 2004: keep each panel up to 1985 only, then join them side by side."""
from PIL import Image
im = Image.open("p7-000.png").convert("L"); w, h = im.size
cuts = [(0.02, 0.171), (0.36, 0.509), (0.70, 0.847)]
parts = [im.crop((int(a * w), int(0.1 * h), int(b * w), h)) for a, b in cuts]
out = Image.new("L", (sum(p.width for p in parts) + 80, parts[0].height), 128); x = 0
for p in parts: out.paste(p, (x, 0)); x += p.width + 40
out.save("fig4-early.png"); print(out.size)
