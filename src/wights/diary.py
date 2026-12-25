"""One animal's month: the places it thought of each day and what each scored, where it went, and its energy in and out. Written by engine.month for
the one asked about; it changes nothing the herd does."""

from dataclasses import dataclass

import numpy as np

# columns in the order engine._note, _set_out and _day_end write them; words in the order of the engine's numbers
PLACE = ("cell", "why", "food", "cold", "walk", "luck", "score", "water")  # MJ as the animal expects them, what it loses below 0; water in m
WHY = ("weighed", "off the map", "not walkable", "no way there", "water refused", "over the water from its mother", "the first place itself")
SECOND = ("stayed at the first", "topped up at a second", "best heather it thought of", "away on a trip", "went with its mother")
DAY = ("start", "first", "second", "how", "mother", "kg", "fat_share", "eaten", "milk", "upkeep", "cold", "walk", "womb", "suckling", "lost", "body")


@dataclass
class Diary:
    """places: (day, first or second choice, place thought of, PLACE); the place it woke at comes first, staying the whole day at its first place last.
    On a trip the scores are what it would have gone by; none of them decided. Nor does a score decide where it went for heather.
    days: (day, DAY). Energy in MJ. Not a number where nothing was thought of, or on days it was not alive."""

    ident: int
    day: int  # of the first row, counted from year 0
    places: np.ndarray
    days: np.ndarray

    @classmethod
    def blank(cls, ident, day, days, looks):
        return cls(ident, day, np.full((days, 2, looks + 2, len(PLACE)), np.nan), np.full((days, len(DAY)), np.nan))

    def on(self, d: int) -> dict | None:
        """Day d of the month, from 0, in words and numbers; None if it was not alive."""
        if np.isnan(self.days[d, 0]):
            return None
        out = dict(zip(DAY, map(float, self.days[d])))
        for k in ("start", "first", "second", "how", "mother"):
            out[k] = int(out[k])
        out["how"] = SECOND[out["how"]]
        for z, name in enumerate(("first_choice", "second_choice")):
            rows = [dict(zip(PLACE, map(float, r))) for r in self.places[d, z] if not np.isnan(r[1])]
            for r in rows:
                r["cell"], r["why"] = int(r["cell"]), WHY[int(r["why"])]
            out[name] = rows
        return out


OFF = (-1, np.empty((0, 0, 0, 0)), np.empty((0, 0)))
