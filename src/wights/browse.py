"""What passes between deer and small trees. From stems by tree and size, the browse a deer can reach; from what was eaten, the share bitten of each tree and what that does to it.
Plain arrays in and out, numpy's or, with xp=jax.numpy, jax's; knows no grower of trees. Stems (..., tree, size), trees in the caller's order. Sources: docs/deer-and-trees.md."""

import numpy as np

REACH = 2.0  # m, how high a red deer bites
CROWN = 0.7  # share of a small tree's height that carries leaves
DRY = 0.35  # dry share of a broadleaf's leaves; a needle's is 0.45
LEAF = 0.1084  # kg fresh on a stem of 1 cm in full light
LEAF_SIZE = 1.7  # power of the diameter
TWIG = 0.3  # the year's new wood, kg per kg of leaf
BITE = 0.5  # share of the year's shoots by weight that a mouth can get at
KILL = 0.05  # a year, stems that die when all their new shoots are bitten
SEEDLING_LEAF = 0.01  # kg dry on a seedling of half a metre, new wood with it
SEEDLING_POWER = 1.5  # of height over 0.5 m, on that weight: joins it to the leaf and new wood of a stem of 1 cm at 1.4 m
SEEDLING_YEARS = 6.0  # from seed to 1.3 m where nothing bites
SEEDLING_DEATH = 0.1  # a year, over that time
# Bites for the same plants on offer, birch 1: two studies that disagree, both to be run
SCOTTISH = {"birch": 1.0, "rowan": 1.9, "aspen": 1.7, "willow": 1.0, "oak": 0.8, "ash": 1.0, "elm": 1.0, "lime": 1.0, "hornbeam": 1.0, "hazel": 1.0, "beech": 1.0, "alder": 0.5, "pine": 0.5, "holly": 0.5, "yew": 0.5, "juniper": 0.5}  # fmt: skip
HAINICH = SCOTTISH | {"oak": 5.2, "ash": 2.8, "elm": 4.1, "hornbeam": 1.5, "lime": 1.2, "beech": 0.4}

# What one deer per km2 takes in a year from the trees of a square of 1 km, fitted to our own fine herds that stood at 1 to 10 (docs/predictions.md 87): kg per ha wanted where nothing grows under trees, how many times more for each 1,000 kg per ha a year of grass that does, kg per ha on offer at which finding it is half the trouble, grass's pull (small, strong), and how many times more they take on poor ground: high carries what the rule misses there. These herds eat no dwarf shrub, where deer in a Polish pine wood took nearly half their winter from it, so show low and high, never the middle alone (101)
HELD = {"low": (0.547, 4.74, 21.0, 0.191, 1.0), "middle": (0.853, 4.74, 21.0, 0.191, 1.0), "high": (1.367, 4.74, 21.0, 0.191, 1.4)}
POOR = (0.20, 0.25)  # share of open grass round about: poor ground up to the first, none past the second; on poor ground most of our bodies cannot keep 5 per km2, and what deer do there is not known
MOST = 7.5  # kg per ha a year for each deer per km2: 750 kg a deer, all that the largest eaters among ours eat of everything
PLENTY = 20.0  # kg per ha of browse past which more bramble does not make our deer eat more browse (docs/predictions.md 91)
STEPS = 8  # of Newton in split()
FLOOR = 1370.0  # kg per ha a year: the most grass measured under trees; past it the straight line above is not to be trusted


def within(height, reach=REACH, xp=np):
    """Share of a tree's leaves under the reach, its crown even from base to top: falls smoothly with height."""
    h = xp.maximum(height, 1e-6)
    base = (1 - CROWN) * h
    return xp.clip((reach - base) / (h - base), 0.0, 1.0)


def offer(stems, dbh, height, seedlings=0.0, reach=REACH, light=1.0, xp=np):
    """kg dry a year within reach and mouth, per tree (..., tree), leaf and new wood, for stems and seedlings under 1.3 m per ha."""
    leaf = (stems * within(height, reach, xp) * DRY * LEAF * light * xp.maximum(dbh, 0.0) ** LEAF_SIZE).sum(-1) * (1 + TWIG)
    return BITE * (leaf + SEEDLING_LEAF * xp.asarray(seedlings))


def seedlings_offer(seedlings, height, xp=np):
    """kg dry a year a mouth can get at, per tree (..., tree), of seedlings per ha by tree and height class (..., tree, class), at the classes' middle heights in m."""
    return BITE * SEEDLING_LEAF * (xp.asarray(seedlings) * (xp.asarray(height) / 0.5) ** SEEDLING_POWER).sum(-1)



def found(height, full, xp=np):
    """How readily a mouth finds a seedling beside one that stands clear: by its height, straight up to 1 at `full` m, where it is over the heather."""
    return xp.clip(xp.asarray(height) / full, 0.0, 1.0)


def taken(deer, on_offer, crowns, floor, grass, grass_round, rule=HELD["middle"], xp=np):
    """kg dry per ha of LAND of browse a held herd eats in a year from a square of 1 km. Water is left out of every input and of the answer: times the square's land share for kg per ha of the square.
    deer: that truly stand, per km2 of land, the same over the country round. on_offer: offer() summed over trees, kg per ha of land. crowns, grass: shares of the land under trees, and of open grassland. floor: grass, not bramble, fern or herbs, grown in a year were it not grazed on the ground under crowns, kg dry per ha of that ground; no more than FLOOR counts. grass_round: mean of grass over the land of the 5 km round about, sea and lakes not counted, for deer gather where the grass is."""
    q, more, c, pull, poor = rule
    q = q * (1 + (poor - 1) * xp.clip((POOR[1] - grass_round) / (POOR[1] - POOR[0]), 0.0, 1.0))
    here = deer * (grass + pull) / (grass_round + pull)
    eaten = on_offer * -xp.expm1(-q * (1 + more * xp.minimum(floor, FLOOR) * crowns / 1000) * here / (on_offer + c))
    return xp.minimum(eaten, MOST * here)


def counted(trees, bramble, xp=np):
    """on_offer for taken() where bramble stands beside the trees, both kg per ha of land: bramble fills up what the trees leave short of PLENTY and adds nothing past it. What is eaten is then split() over trees and bramble by all that is there.
    For our deer, which take bramble for twigs and like both alike unless split() is told otherwise; fallow eat seven to fourteen times as much of it. So this is the low end of what trees lose. The high end is the trees bitten as if no bramble stood there."""
    return xp.maximum(trees, xp.minimum(trees + bramble, PLENTY))


def known(grass_round):
    """Whether taken() can be trusted here. Where not, show low to high, no middle, and mark the square as not known."""
    return grass_round >= POOR[1]


def split(eaten, on_offer, choice, xp=np):
    """Share bitten of what each tree offers, (..., tree), when `eaten` in all was taken: 1 - exp(-choice x), x such that it adds up. Told for trees that offer nothing too: what one would lose if it stood there."""
    on_offer, choice = 1.0 * xp.asarray(on_offer), 1.0 * xp.asarray(choice)
    want = 1.0 * xp.asarray(eaten)[..., None]
    most, left = 60.0 / choice.min(), on_offer.sum(-1, keepdims=True) - want
    some = left > 0
    x, left = xp.zeros(want.shape), xp.where(some, left, 1.0)
    for _ in range(STEPS):  # Newton on the log of what is left uneaten, which bends one way only: it comes up to the answer and never passes it
        e = -xp.expm1(-choice * x)
        missing = want - (on_offer * e).sum(-1, keepdims=True)
        slope = (on_offer * choice * (1 - e)).sum(-1, keepdims=True)
        rest = left + missing  # what stands uneaten at x
        x = xp.where(some, x + rest / xp.where(slope > 0, slope, 1.0) * xp.log1p(xp.maximum(missing, 0.0) / left), x)
    return -xp.expm1(-choice * xp.where(some, xp.minimum(x, most), most)) * (want > 0)


def effect(bitten, xp=np):
    """What a year's biting does to each tree: share of growth lost by stems within reach, share of them killed, and share of seedlings that still come through to 1.3 m, each held back longer among its dangers."""
    b = xp.clip(bitten, 0.0, 1.0)
    years = SEEDLING_YEARS / (1 - xp.minimum(b, 0.98))
    return dict(browse_lost=b, browsed=KILL * b, est_scale=xp.exp(-SEEDLING_DEATH * (years - SEEDLING_YEARS)) * (1 - KILL * b) ** years)
