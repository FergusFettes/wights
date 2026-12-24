"""4.1 Crossings of water 1 km wide or more, engine over tracks, Norwegian test animals. The number of the second and last look is written here, and not made again: the test animals are used up (docs/predictions.md 38)."""

CHECK = dict(id="4.1", mark="within twice, and the range takes in 1, at 200 m, 500 m and 1 km", data=[], licence="Zenodo 4993117, CC0", kind="spent", expected="1.95, range missing 1", levels=["full"], minutes=1)


def run(level, data):
    seen = {"200 m": (0.93, 0.72, 1.21), "500 m": (1.66, 1.16, 2.43), "1 km": (1.80, 1.11, 3.35)}
    good = all(0.5 <= v <= 2 and lo <= 1 <= hi for v, lo, hi in seen.values())
    return dict(value=seen["1 km"][0], unit="times the tracks", passed=good, parts={k: v[0] for k, v in seen.items()}, note="as looked at on 23 December, engine d0a3fa5, not run again; " + ", ".join(f"{k} {v} ({lo} to {hi})" for k, (v, lo, hi) in seen.items()))
