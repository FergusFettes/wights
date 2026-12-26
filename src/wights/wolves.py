"""Wolves by the pack: each has its ground, its number, its pups and its leavers, and takes deer from those that live on its ground by age and condition. No chase, no fear, no other prey.
Off unless called: once a month, before the deer feed. Numbers and their two ends are in LIMITS; docs/wolves.md."""

from dataclasses import dataclass, field

import numpy as np

from .held import _take
from .herd import MONTH_DAYS, Herd


@dataclass(frozen=True)
class Ways:
    ground: float = 200.0  # km2 of land to a pack
    eats: float = 3.3  # kg of deer a grown wolf wants a day
    half: float = 0.7  # deer per km2 at which it gets half of that
    edible: float = 0.7  # share of a deer's live weight that wolves eat
    calf: float = 3.5  # how many times as likely a calf is taken as a deer in its prime
    old: float = 3.5  # the same for one of ten years and more
    thin: float = 3.0  # the same for one with no fat, beside one with FAT
    litter: float = 5.1  # pups in May
    pups_live: float = 0.5  # of them, by the end of November, where the pack is fed
    lives: float = 0.80  # a grown wolf's chance of a year, where fed
    leaves: float = 0.5  # of the young after their first winter; the rest go a year later, but for those who fill the pair
    plenty: float = 0.0  # deer per km2 from which a pack finds all it wants, and `half` rules only below; 0: `half` rules everywhere
    lost: float = 0.0  # share of the meat that ravens, foxes and others take, killed for on top


LIMITS = {"ground": (120.0, 350.0), "eats": (2.4, 5.0), "half": (0.2, 1.5), "calf": (2.0, 6.0), "old": (1.5, 6.0), "thin": (1.0, 8.0), "litter": (4.0, 6.0), "pups_live": (0.3, 0.7), "lives": (0.67, 0.90), "leaves": (0.3, 0.8)}
FEW = {"ground": 350.0, "eats": 2.4, "half": 1.5}  # the end that takes fewest deer, and the end that takes most
MANY = {"ground": 120.0, "eats": 5.0, "half": 0.2}
OLD_AT, FAT = 10, 0.10  # years; fat share of a deer in good order
# killing by appetite (161): what a wolf needs a day, and what others take of it
APPETITE = {"least": {"plenty": 3.0, "eats": 2.4, "lost": 0.17}, "most": {"plenty": 3.0, "eats": 5.0, "lost": 0.37}}
MAY, NOVEMBER, APRIL = 4, 10, 3
TO_NOVEMBER = 6  # months from a pup's first to the end of November
PUP_EATS = np.array([1.0, 1.0, 1.0, 1.0, 0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.0, 1.0])  # of a grown wolf's wants, by month; those of last May are pups till April
WORST = 0.25  # least fed that deaths are reckoned from
FOUND = 2  # wolves that make a new pack


@dataclass
class Pack:
    x: float  # m, the middle of its ground
    y: float
    old: int = FOUND  # the pair
    young: int = 0  # born last year and still here
    pups: int = 0  # born this year
    owed: float = 0.0  # kg still wanted, or eaten ahead when below 0

    @property
    def n(self):
        return self.old + self.young + self.pups


@dataclass
class Wolves:
    """Packs on a herd's land. closed: an island, where empty ground is filled only by leavers from its own packs; else a pair comes from outside to empty ground each spring."""

    herd: Herd
    seed: int = 0
    ways: Ways = Ways()
    closed: bool = False
    packs: list = field(default_factory=list)
    fed: float = 1.0
    took: dict = field(default_factory=lambda: dict(calves=0, prime=0, old=0))

    def __post_init__(self):
        land = self.herd.land
        ok = np.flatnonzero(np.asarray(land.walkable).ravel())
        self.km2 = len(ok) * self.herd.ha / 100
        self.room = max(1, round(self.km2 / self.ways.ground))
        self.at = np.stack([ok % land.shape[1], ok // land.shape[1]], 1) * land.size + land.size / 2
        # grounds of like size: middles moved to the middle of what lies nearest them
        rng = np.random.default_rng([self.seed, 11])
        mid = self.at[rng.choice(len(self.at), self.room, replace=False)]
        for _ in range(50):
            near = ((self.at[:, None] - mid[None]) ** 2).sum(-1).argmin(1)
            mid = np.array([self.at[near == k].mean(0) if (near == k).any() else mid[k] for k in range(self.room)])
        self.mid = mid
        self.share = min(1.0, self.km2 / self.room / self.ways.ground)  # of its ground that is on this map: a box smaller than a pack's ground feeds that much of a pack
        if not self.packs:
            self.packs = [Pack(*m, old=FOUND, young=FOUND) for m in mid]

    @property
    def n(self):
        return sum(p.n for p in self.packs)

    def _spring(self, rng):
        """April and May: leavers go and fill empty ground; each pack with a pair has its pups."""
        w, leavers = self.ways, 0
        for p in self.packs:
            stay = min(p.young, max(FOUND - p.old, 0))
            go = rng.binomial(p.pups, w.leaves)
            leavers += p.young - stay + go
            p.old, p.young, p.pups = p.old + stay, p.pups - go, 0
        for p in self.packs:  # a lone parent finds another
            if p.old < FOUND and leavers:
                p.old, leavers = p.old + 1, leavers - 1
        self.packs = [p for p in self.packs if p.n]
        for m in self.mid:
            if any(p.x == m[0] and p.y == m[1] for p in self.packs):
                continue
            if leavers >= FOUND or not self.closed:
                leavers = max(leavers - FOUND, 0)
                self.packs.append(Pack(*m))

    def month(self) -> int:
        """Wolves live the herd's coming month: they breed and die, and the deer they kill are gone before it feeds. Returns how many."""
        h, w = self.herd, self.ways
        m = h.month % 12
        rng = np.random.default_rng([self.seed, 12, h.month])
        if m == APRIL:
            self._spring(rng)
        if m == MAY:
            for p in self.packs:
                p.pups = rng.poisson(w.litter) if p.old >= FOUND else 0
        killed = self._hunt(rng, m)
        for p, fed in zip(self.packs, self.each):
            short = 1 / max(fed, WORST)  # hunger makes every risk that much greater
            p.old, p.young = (rng.binomial(k, w.lives ** (short / 12)) for k in (p.old, p.young))
            first = w.pups_live ** (1 / TO_NOVEMBER) if MAY < m <= NOVEMBER else w.lives ** (1 / 12)
            p.pups = rng.binomial(p.pups, first**short)
        self.packs = [p for p in self.packs if p.n]
        return killed

    def _hunt(self, rng, m) -> int:
        h, w = self.herd, self.ways
        self.each = []
        if not self.packs or not h.n:
            self.each = [0.0] * len(self.packs)
            self.fed = 0.0
            return 0
        cell, size = h.a["cell"], h.land.size
        x, y = (cell % h.land.shape[1] + 0.5) * size, (cell // h.land.shape[1] + 0.5) * size
        far = np.stack([(x - p.x) ** 2 + (y - p.y) ** 2 for p in self.packs])
        home, reach = far.argmin(0), 2 * (w.ground * 1e6 / np.pi)  # m2: on empty ground beside its own a pack hunts out to 1.4 times its radius
        near = far.min(0) <= reach
        years, kg = h.years, h.kg
        weight = np.where(years < 1, w.calf, np.where(years >= OLD_AT, w.old, 1.0)) * w.thin ** np.clip(1 - h.fat_share / FAT, 0, 1)
        gone = []
        for k, p in enumerate(self.packs):
            here = np.flatnonzero((home == k) & near)
            wants = (p.old + p.young + PUP_EATS[m] * p.pups) * w.eats * MONTH_DAYS[m] * self.share
            per_km2 = len(here) / (w.ground * self.share)
            finds = wants * min(per_km2 / (per_km2 + w.half) * (1 + w.half / w.plenty if w.plenty else 1.0), 1.0)
            p.owed += finds
            if len(here):
                order = here[np.argsort(-np.log(1 - rng.random(len(here))) / weight[here])]  # drawn one after another, each by its weight among those left
                for i in order:
                    if p.owed <= 0:
                        break
                    gone.append(i)
                    p.owed -= kg[i] * w.edible * (1 - w.lost)  # the last one feeds them into the next month
            p.owed = min(p.owed, finds)  # hunger past a month's finds is not made good later
            self.each.append((finds - max(p.owed, 0.0)) / wants if wants else 1.0)
        self.fed = float(np.mean(self.each))
        if gone:
            gone = np.sort(np.array(gone))
            for name, on in (("calves", years[gone] < 1), ("old", years[gone] >= OLD_AT)):
                self.took[name] += int(on.sum())
            self.took["prime"] += int(((years[gone] >= 1) & (years[gone] < OLD_AT)).sum())
            _take(h, gone)
        return len(gone)
