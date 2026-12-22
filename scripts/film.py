"""A page that plays the century run: deer on the ground, month by month. out/film.html"""
import base64
import json

import numpy as np

z = np.load("out/century.npz", allow_pickle=True)
size, cover = float(z["size"]), z["cover"]
n = cover.shape[0]
frames = []
for month, hx, hy, cell, sex, years, fat in z["film"]:
    rng = np.random.default_rng(1)
    x = (cell % n + rng.random(len(cell))) * size; y = (cell // n + rng.random(len(cell))) * size
    kind = np.where(years < 1, 2, sex).astype(np.uint8)
    q = np.zeros((len(cell), 5), np.uint8)
    for j, v in ((0, x), (2, y)):
        w = np.clip(v / (n * size) * 65535, 0, 65535).astype(np.uint16); q[:, j] = w & 255; q[:, j + 1] = w >> 8
    q[:, 4] = kind | (np.clip(fat * 400, 0, 63).astype(np.uint8) << 2)
    frames.append({"m": int(month), "n": int(len(cell)), "d": base64.b64encode(q.tobytes()).decode()})
ground = base64.b64encode((cover * 255).astype(np.uint8).tobytes()).decode()
page = open("scripts/film.template.html").read()
open("out/film.html", "w").write(page.replace("/*DATA*/null", json.dumps({"cells": n, "km": n * size / 1000, "ground": ground, "frames": frames})))
print(len(frames), "frames")
