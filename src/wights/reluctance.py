"""What an animal will walk to avoid. One table per species, every cost in one unit: metres of level walking it would accept instead.

Some things also have a limit, in its own unit. Today a limit is a wall, which is wrong over long times: a crossing that one deer in ten
thousand makes can found a herd. Each is to become a chance that falls away and never reaches zero, with drowning.

Only dislike belongs here. The energy a thing costs is paid in fat by the engine. A track shows both together, so a measured entry has
the energy cost taken off first, and its note says how."""

from typing import NamedTuple

TAGS = ("measured", "tuned", "assumed")
LEVELS = ("low", "working", "high")
GROUPS = ("effort", "fear")  # apart, so that an animal bold with water need not be bold with people


class Reluctance(NamedTuple):
    low: float  # a bold animal
    working: float
    high: float  # a shy one
    group: str  # one of GROUPS
    per: str  # what one cost is paid for: `crossing`, or `metre` of such ground
    tag: str
    note: str

    def at(self, level: str = "working") -> float:
        if level not in LEVELS:
            raise ValueError(f"{level!r} is not one of {LEVELS}")
        return getattr(self, level)


class Limit(NamedTuple):
    low: float  # the bold animal's, as in Reluctance
    working: float
    high: float
    unit: str
    most: bool  # True: will not go over it. False: will not go under it
    tag: str
    note: str

    at = Reluctance.at

    def allows(self, value: float, level: str = "working") -> bool:
        return value <= self.at(level) if self.most else value >= self.at(level)


NEVER = float("inf")
RED_DEER = {
    "wade": Reluctance(0.0, 100.0, 500.0, "effort", "crossing", "assumed", "nobody has measured it; 100 gives the same crossings as no river (docs/predictions.md 24)"),
    "swim": Reluctance(200.0, 1000.0, NEVER, "effort", "crossing", "assumed", "nobody has measured it; decides whether paths gather at fords (docs/predictions.md 25)"),
}
RED_DEER_LIMITS = {
    "wade_depth": Limit(1.2, 0.5, 0.5, "m", True, "assumed", "none found for red deer"),
    "wade_push": Limit(1.5, 0.5, 0.5, "m2/s", True, "assumed", "depth times speed; 0.5 is a cautious value for people"),
    "swim_speed": Limit(1.2, 0.7, 0.7, "m/s", True, "assumed", "none found for red deer"),
    "swim_water": Limit(0.0, 5.0, 5.0, "C", False, "assumed", "none found for red deer; water taken to be as warm as the month's air"),
}
