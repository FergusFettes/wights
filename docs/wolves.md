# Wolves by the pack

**Not adopted (docs/predictions.md 124).** On today's deer they die out or leave no deer, for our deer when few grow too slowly in wild wood. Do not show them.

Off unless called. A pack has its ground, a pair, last year's young and this year's pups. Each month it wants so much meat and finds a share of it that falls as deer on its ground grow few; the deer are drawn from those that live there, calves, the old and the thin first, and are gone before the herd feeds. Hunger makes every risk of death greater. In April half of the yearlings and all of the two-year-olds leave, but for those who fill a pair; leavers settle empty ground. On an island (`closed=True`) nobody else comes; on the mainland a pair from outside takes empty ground each spring.

```python
from wights.arena import arena
from wights.wolves import FEW, MANY, Ways, Wolves
a = arena("arran")
w = Wolves(a.herd, seed=1, closed=True)      # ways=Ways(**FEW) or Ways(**MANY) for the two ends
row = a.year(first=w.month)
```

Numbers, their sources and ends: docs/numbers.md under `wolf`. Three have a source for the number itself (kg eaten, pups in May, pups alive in November); the rest are adapted or assumed, and most come from elk in America.

**Left out:** fear, which may move deer off young trees without killing any; other prey; scavengers; kinship and sex of wolves; war between packs; people. A square smaller than a pack's ground feeds only that share of a pack: use arran or breckwide for whole ones.
