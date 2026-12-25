# Deer and trees: what the loop needs

wights gives the deer, a grower gives the trees, and a third holds the loop. All arrays are plain numpy, by cell (row 0 north), then by kind of tree, then by size class. A year runs from January.

| | what | unit | shape | how often |
|---|---|---|---|---|
| takes | stems, by kind and size | per ha of cell | cell, tree, size | a year |
| | their dbh and height, mean of the class | cm, m | the same | a year |
| | recruits before deer: those entering at 1.3 m, over last year's `est_scale` | per ha of cell a year | cell, tree | a year |
| | crown cover | share of cell | cell | a year |
| | open ground: grassland, heath, wet, as if bare of trees | shares of cell | cell | once |
| | air | C, mean by month | 12 | a year |
| gives | `browse_lost`: growth bitten off stems within reach | share | cell, tree | a year |
| | `browsed`: stems within reach killed | share | cell, tree | a year |
| | `est_scale`: seedlings that still come through to 1.3 m; multiply it in | share | cell, tree | a year |
| | deer by cell, sex and age; eaten by cell and food | head; kg dry | `herd.a`; cell, food | a month |

**The year.** Trees and deer live year Y side by side, each on what the other was at the end of Y - 1:

```python
import numpy as np
from wights import RED_DEER, Herd, browse, hold
from wights.herd import Land
from wights.pasture import Pasture
from wights.start import founders

TREES = ("birch", "oak", "pine")
choice = [browse.SCOTTISH[t] for t in TREES]  # and again with browse.HAINICH
body = RED_DEER._replace(breed=1.0, build=0.08, womb_size=0.75, twig_mix=0.6)  # and again with 2.0


def begin(ny, nx, cell_m, deer, seed=0):
    land = Land(cell_m, np.zeros((ny, nx)), np.ones((ny, nx), bool))
    pasture = Pasture(land, grassland=0.3, heath=0.4, wet=0.3, seed=seed)
    herd = Herd(land, pasture.standing(0), seed, species=body)
    founders(herd, deer, seed=seed)
    return pasture, herd


def deer_year(pasture, herd, stems, dbh, height, recruits, crowns, held=None):
    offer = browse.offer(stems, dbh, height, seedlings=recruits * browse.SEEDLING_YEARS)
    pasture.lay(crowns, offer.sum(-1))
    eaten = np.zeros(crowns.shape)
    for m in range(12):
        if held is not None and m == 10:  # the end of October
            hold(herd, held)
        eaten += herd.step(pasture.food(herd.month, herd.standing)).eaten[..., 3] / herd.ha
    return browse.effect(browse.split(eaten, offer, choice)), eaten, offer
```

**To hold to.** Cells of 50 to 200 m; past 500 m wights refuses. `Food.twig` must name the browse, as `Pasture` does, or deer leave trees alone. Between two calls of `lay` the herd keeps what stands. More can be eaten in a year than was offered in it, by what stood over; the share bitten is then 1. A cell that is part sea or lake: give stems, crowns and open ground as shares of the whole cell.

**Run each of these, and tell what turns on it:** the choice table (Scottish, Hainich), `twig_mix` (0.6, 2.0), and several bodies (`checks/bodies.py`). Bodies differ most. Leave `heath_mix` at 0: with it on, herds starve (docs/predictions.md 70). Without it deer take almost no heather, so nothing may be said yet of what they do to it.

**The two meet rightly when** (`tests/test_loop.py` does the first four on a toy wood; the loop should do them on weald)

1. with no deer, the trees are the same to the bit as the grower alone;
2. nothing is bitten that was not eaten: share x offer, summed over trees, is the kg eaten in each cell, but where the share is 1;
3. more deer let go, less growth and fewer seedlings through, for every kind of tree;
4. stopped after any year and gone on with, the same to the bit;
5. meeting every year against every 5, 10 and 25: stems past 2 m within a tenth. The longest that holds is what a long run may use;
6. told, never fitted: upland birch and pine come back at under 4 to 7 deer per km2, and lowland woods now and then at 15 to 25 (Harmer & Gill 2000).

**Held herds.** `held` is deer per km2. Each autumn animals are taken at random, all ages and both sexes alike, until that number stands: a stand-in for wolves and hunters. It takes and never adds, and counts over the whole land given, not cell by cell. Begin here, at 0, 2, 5 and 10, starting from at least the number held. Above 10 the faults of a herd at its limit come back. Even so a poor grass year can take a tenth to a quarter of the herd, and hinds calve too seldom: say nothing of how many deer could be shot (docs/predictions.md 74). With the calves' new rates: predictions.md 84. Our deer can bite off two days' worth of grass in a day, which hides a fault in what short grass gives them and adds up to a quarter to the browse they take (81, 85): say so wherever a herd is shown.

**Shot herds.** `shoot(herd, stags=..)` before October and `shoot(herd, hinds=..)` before December take each sex, a year old and over, down to a number per km2; calves go with their mothers. For the trees it does what `held` does at the same number, within 2 % (docs/predictions.md 122); use it when hinds and stags are counted apart or the ages are shown. The number left, `prime` and `calf_too` are assumed until real bags are held: say so.

**Sheep.** `graze(herd, ewes)` lets a flock of a given number per km2 eat for the month, off the same grass and heather, before the deer choose. Call it first each month, then ask the grower for its food, then `herd.step` (for a diary, keep `state()` after the sheep have eaten); give the grower's `KINDS` as `names` where they are weald's. Not called, nothing changes. The number is a setting and assumed: say so. The flock does not starve or breed; `short` is what it lacked. It takes no browse, which real sheep do, so with sheep the trees lose more than is told (docs/second-mouth.md).

**At 1 km, without animals.** `browse.taken` says what a held herd eats from the trees of a square in a year, `split` and `effect` what that does. It asks for the grass that grows under the trees and for the deer that truly stand. Run low, middle and high: at 5 deer they hold about three in four of our bodies on lowland ground, and the middle is within a tenth there. Where open grass covers a fifth of the country or less (Rannoch, the Ladder hills) the middle is a quarter to a third too low and most of our bodies cannot keep 5 per km2: `browse.known` says no for such squares, and a map must show it (predictions.md 87). **Where bramble stands thick, low may not be low enough:** in winter red deer may take it as readily as grass and leave the trees, where ours take it as twig. Say so beside every run with deer there (docs/predictions.md 121).

**Crashes.** One poor grass year can take most of a herd at its limit: growth at 0.6 of the usual kills 0.64 to 0.70 with the working body (`breed=1, build=0.08, womb_size=0.75`) and 0.90 to 0.92 with the default one (docs/predictions.md 71). Use the working body, and do not read what trees do in the years after a crash as an effect of deer.
