# Deer at 1 km

A coarse form of the fine model, for runs of thousands of years: `src/wights/coarse.py`. Every rate in it is measured on the fine model by `scripts/coarse_fit.py` and none is fitted to field data, so it can be no truer than the fine model. Its marks were set before it was built: predictions.md 60.

**Older than today's deer.** Its rates were measured on the fine model with the calves' rates before 24 December 2026 (predictions.md 82). Until it is fitted again, nothing from it is to be quoted as today's deer.

**Whole animals, always.** Every deer is a row: age, sex and the place of its home. Births, deaths and moves are drawn for each by a keyed chance, once a year from November to November. So one hind has the luck of one hind, a herd of 500 has hardly any, and there is no size at which a rule changes. What is given up is the day: food, weight, fat, the way walked.

The first plan was counts by class in each cell. It failed: homes shift by some 100 m a year, one way, and a deer that must hop a whole kilometre or stay does too much chance wandering and too little steady going. The front came out at half speed.

**How far to trust it** (third test, unseen ground, predictions.md 60). Use it for numbers: deer per km2 lie as near a detailed run as a second detailed run does, some 5 % too many. Give a date of arrival only with half and double `drift` beside it, and say that the front runs slow: 13 % in the middle, a third on draw 39. Herds swing from year to year a fifth too little. The first km from a map's edge, so a coast too, holds too few.

**A year**

1. Room. A cell has room for so many deer, by its ground: some 50 to 60 per km2 on grassland, 10 on heath, 7 to 20 on wet ground, 11 to 18 in wood, as the fine model's herds came to be spread. Crowding is deer over room in the cell and the eight round it, sea and land off the map counting as empty. Wear is the same over the last ten years or so and within 3 km: the ground remembers. Without it herds never level off.
2. A grown stag within two cells, or no calves.
3. Deaths and calves by class, crowding and wear, shifted by the year. The year is drawn whole from those of the fine model, so all classes suffer together, with some spread added so that a year may be worse than any seen. No year remembers the last: in the fine model none does.
4. Homes shift toward better ground next door, and toward better ground within reach of a trip of 2 km or more, better meaning less grazed of late years and by enough to pay for the walk, plus what was left over in the fine model, long shifts among it. Young stags look at four places some 3 km off and take the emptiest.

**Why deer spread in the fine model.** Mostly by trips. A hind on a trip who finds fresh ground lingers, since staying costs no walk, and each day there draws her home that way by `drift`. That gives nine tenths of the front's steady going. Real hinds mostly come back from such trips (34 of 40 in Norway), and how long they linger on empty ground is not measured. So the speed of the front rests on this rule and on `drift` together.

**Passing over.** Fine to coarse keeps every animal, its age, sex, name and home: exact. The ground's memory must go over with them. Coarse to fine (`src/wights/passing.py`, in November only) ties calves to mothers and takes weight, fat and calf in the womb whole from a like deer: one of the thirty nearest by age, crowding and wear, drawn by a keyed chance. Herds passed down and straight up again fare as those left alone, in the mean; but a thin herd comes back in usual condition and so escapes a bad winter.

**Knobs:** cell size; reach of trips; `drift`, 1 as in the fine model; cells within which a stag is found; the spread added to years.

**What it tells the map.** Rows for palimpsest's national file, each written as it happens in the run and never worked out from the picture afterwards: a herd founded (first November with 20 deer in reach of each other where there were none, and the year its first hind came), a herd lost (once past 20, now none), a long move with its path, the first deer and the first herd on an island or beyond a named river. Fields: year before 1950, east, north, kind, text, path, km2. Small tries that fail are counted by century, not listed.

**Not in it yet:** events for the map; deer eating the trees (docs/deer-and-trees.md).

**Since 24 December** (predictions 61 to 63): places share years by the record of growing-season rain; water is crossed at a rate that falls with width; deer past nine age, and calving on fresh ground is capped; deer may leave home for good (`leaving=LEAVING["working"]`), off unless asked for; room may follow weald's trees (`scripts/nation_wood.py`). Small groups still last too well, a pair 92 % of the time for 68.
