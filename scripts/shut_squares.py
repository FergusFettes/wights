"""Squares of 10 km of the national grid that no deer count and no wood survey is read in (docs/predictions.md 140). Written from names on the map before any value was seen; the reach of each is wide on purpose.
The nine kept pinewoods, Carrifran, Arran and Rum are shut for both; Glen Feshie for deer alone, where no year after 1973 is open."""

M = 3  # km added all round
SHUT = {  # km: west, south, east, north
    "Abernethy": (296, 808, 304, 820),
    "Glenmore": (294, 806, 302, 813),
    "Glengarry": (213, 798, 232, 804),
    "Barisdale": (185, 800, 193, 807),
    "Loch Arkaig and Glen Mallie": (198, 784, 216, 793),
    "Glen Affric": (210, 818, 232, 829),
    "Coulin": (196, 851, 205, 859),
    "Shieldaig": (179, 848, 187, 856),
    "Loch Maree": (185, 861, 205, 876),
    "Carrifran": (312, 609, 318, 616),
    "Arran": (185, 619, 207, 655),
    "Rum": (127, 786, 146, 808),
}
NO_DEER = {"Glen Feshie": (276, 783, 296, 805)}

FAR = 15  # km from a kept wood's middle, wold's rule for its maps of cover (its cover_today.yaml, whose middles these are)
MIDDLES = {(299.585, 816.8), (298.0, 810.0), (223.719, 797.812), (187.0, 804.0), (212.688, 790.408), (222.722, 824.319), (201.331, 855.391), (181.427, 853.794), (191.412, 871.326), (315.935, 613.884)}


def squares(deer=False):
    """(east // 10, north // 10) in km, every square that touches a shut place or comes within FAR of a kept wood's middle."""
    near = lambda x, y, e, n: max(x * 10 - e, 0, e - x * 10 - 10) ** 2 + max(y * 10 - n, 0, n - y * 10 - 10) ** 2 <= FAR**2  # noqa: E731
    out = {(x, y) for x in range(66) for y in range(123) if any(near(x, y, *m) for m in MIDDLES)}
    for w, s, e, n in (SHUT | (NO_DEER if deer else {})).values():
        out |= {(x, y) for x in range((w - M) // 10, (e + M) // 10 + 1) for y in range((s - M) // 10, (n + M) // 10 + 1)}
    return out


def half(x, y):
    """Which half of the wood survey a 10 km square is in, by the first figure of a hash of its corner in km: build or kept. No value enters."""
    import hashlib

    return "build" if int(hashlib.sha256(f"nwss {x * 10} {y * 10}".encode()).hexdigest()[0], 16) < 8 else "kept"
