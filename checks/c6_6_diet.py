"""6.6 Woody food in the diet of deer in a wood, against rumens at Białowieża in autumn and winter. The number of the one look is written here, and not made again (docs/predictions.md 69)."""

CHECK = dict(id="6.6", mark="within 0.15 in both seasons", data=[], licence="Acta Theriologica 25, open", kind="spent", expected="0.33 in autumn and 0.54 in winter against what was then unread", levels=["full"], minutes=1)


def run(level, data):
    ours, seen = {"autumn": 0.33, "winter": 0.54}, {"autumn": 0.69, "winter": 0.69}
    off = {k: abs(ours[k] - seen[k]) for k in ours}
    return dict(value=max(off.values()), unit="of the diet off, worse season", passed=max(off.values()) <= 0.15, parts=off, note="as looked at once on 24 December; " + ", ".join(f"{k} {ours[k]} for {seen[k]}" for k in ours) + "; floor and browse of the wood were guessed")
