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


class Water(NamedTuple):
    """The chance that a deer takes up a place it thinks of across water, where no way round on land is short. It falls with width and never
    reaches zero. Measured on 131 red deer of the Norwegian fjords (Zenodo 4993117, build animals; docs/predictions.md 27 and 28): lakes and sea more
    than rivers, so it says nothing of fast water."""

    at_200: float = 0.38  # hinds, water 200 m wide; both sexes 0.41 (0.29 to 0.55)
    fall: float = 0.21  # as width to the power of minus this (-0.02 to 0.48)
    stags: float = 1.3  # stags over hinds
    months: tuple = (0.49, 0.49, 0.49, 1.2, 1.2, 1.2, 1.2, 1.2, 1.0, 1.0, 0.65, 0.49)  # hinds, each season over the year
    drowned: float = 0.005  # a km swum. ASSUMED, 0.001 to 0.03: a track does not say who drowned
    round_m: float = 3000.0  # a way on land no longer than this is taken instead; the rule the tracks were counted by

    def month(self, m: int) -> tuple:
        return float(self.at_200), float(self.fall), float(self.stags), float(self.months[m % 12]), float(self.drowned), float(self.round_m)


WATER = Water()


class Fast(NamedTuple):
    """What fast or deep water does to the willingness of `Water`: half at `half`, then falling as a power, so never nothing. All ASSUMED: no track or
    paper found says how red deer meet fast rivers. The tail is what decides rare crossings, and is the least known of all."""

    half: float  # depth times speed, m2/s, at which half would still go
    tail: float  # power it falls by beyond
    drown: float  # chance of drowning in one crossing at `half`; grows as the square of depth times speed

    def chance(self, push: float) -> float:
        return 1.0 / (1.0 + (push / self.half) ** self.tail)

    def drowned(self, push: float) -> float:
        return min(1.0, self.drown * (push / self.half) ** 2)


FAST = {"low": Fast(1.5, 2.0, 0.0002), "working": Fast(0.5, 4.0, 0.001), "high": Fast(0.5, 8.0, 0.01)}  # bold, working, shy
