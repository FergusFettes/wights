"""A short film of the flock bench: 46 sheep graze, then a dog brings them to a gate.
uv run --with matplotlib python scripts/herding_film.py      out/herding/flock.mp4"""

import subprocess

import matplotlib

matplotlib.use("agg")
import matplotlib.pyplot as plt
import numpy as np
from herding import ARMS, OUT, flock

from wights.herding import RUN, WALK

N, SEED, SEES = 46, 2, 65.0
GRAZING, SKIP = 600, 4  # seconds shown grazing, one frame every SKIP; the dog's part is one frame a second

f = flock(N, SEED, ARMS["copy and run"]._replace(sees_dog=SEES))
for _ in range(1200):
    f.step()
frames = []
for t in range(GRAZING):
    f.step()
    if t % SKIP == 0:
        frames.append((f.at.copy(), f.does.copy(), None, f"grazing, {SKIP} times as fast as the dog's part"))
mid = f.at.mean(0)
f.dog, goal = mid + np.array([-75.0, 0]), mid + np.array([150.0, 0])
for _t in range(500):
    f.step(goal)
    frames.append((f.at.copy(), f.does.copy(), f.dog.copy(), "a dog brings them to the gate"))
    if np.linalg.norm(f.at.mean(0) - goal) < 10:
        break
frames += frames[-1:] * 40

fig, ax = plt.subplots(figsize=(12.8, 6.4), dpi=100, facecolor="#dfe8c8")
ax.set(xlim=(mid[0] - 85, mid[0] + 175), ylim=(mid[1] - 65, mid[1] + 65), aspect="equal")
ax.set_facecolor("#dfe8c8")
ax.axis("off")
ax.plot([goal[0]] * 2, [goal[1] - 10, goal[1] - 4], color="#5b4a36", lw=4)
ax.plot([goal[0]] * 2, [goal[1] + 4, goal[1] + 10], color="#5b4a36", lw=4)
ax.text(goal[0], goal[1] + 13, "gate", ha="center", color="#333")
ax.plot([mid[0] - 80, mid[0] - 60], [mid[1] - 58] * 2, color="#333", lw=2)
ax.text(mid[0] - 70, mid[1] - 56, "20 m", ha="center", color="#333")
kinds = [ax.plot([], [], "o", ms=6, mec="#444", mew=0.6, color=c, label=k)[0] for c, k in (("#ffffff", "grazing"), ("#f2b84b", "walking"), ("#d9542b", "running from the dog, or together"))]
(hound,) = ax.plot([], [], "^", ms=10, color="#111", label="dog")
ax.legend(loc="lower right", ncol=4, frameon=False)
words = ax.text(mid[0] - 80, mid[1] + 57, "", fontsize=14, color="#222")
fig.subplots_adjust(0, 0, 1, 1)
OUT.mkdir(parents=True, exist_ok=True)
w, h = fig.canvas.get_width_height()
pipe = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", "20", "-i", "-", "-pix_fmt", "yuv420p", "-crf", "20", str(OUT / "flock.mp4")], stdin=subprocess.PIPE)
for i, (at, does, dog, say) in enumerate(frames):
    for k, kind in zip((does < WALK, does == WALK, does == RUN), kinds, strict=True):
        kind.set_data(*at[k].T)
    hound.set_data(*([dog[0]], [dog[1]]) if dog is not None else ([], []))
    words.set_text(say)
    fig.canvas.draw()
    pipe.stdin.write(bytes(fig.canvas.buffer_rgba()))
    if i in (100, len(frames) // 2 + 20, len(frames) - 60):
        fig.savefig(OUT / f"flock-{i}.png")
pipe.stdin.close()
pipe.wait()
print(len(frames), "frames,", round(len(frames) / 20), "s")
