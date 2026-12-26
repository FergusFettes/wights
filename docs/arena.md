# Standing places

`arena("rannoch")` gives a real 10 km square with weald's trees and ground plants and a settled herd, ready for its next month. Use it for any experiment about deer on ground; `standin.Square` stays for unit tests.

```python
from wights.arena import arena
a = arena("lakes", "low", seed=2, browsing="high")   # herd settled at 2 per km2, high picking among young trees
row = a.year(held=5)                                  # a year, at most 5 per km2 left each autumn; None: none taken
a.month(held=5); a.herd; a.plants; a.wood             # or a month at a time, or your own loop with wood=False
```

Run with `scripts/arena.sh FILE ...`: it brings the weald that grew the trees.

| | |
|---|---|
| Places | lakes, humber, breckland, rannoch: 10 km, the corners palimpsest's tools/shock.py has; arran: the whole island, 22 by 34 km with its sea, some 430 km2 of land; breckwide: 30 km about breckland |
| Cells | 250 m |
| Trees | wild wood, 600 years from bare ground, weald 9c55802 on its measured crowns (`crowns=crowded`, hazel's leaf 16.6), seed falling within 1,500 m. For another weald: move the commit in `scripts/arena.sh`, move the kept files away, and grow again with `scripts/arena_all.sh PLACE 1 2 3` |
| Ground plants | weald's simple layer, by month, 30 years in the trees' light before any deer |
| Water, warmth | the mean of about ten years under these trees, from wold through palimpsest. Years differ by wights' own spreads of warmth and growth, so there is no drought in it |
| Herds | "low": 30 years at 2 per km2; "high": grown up from it for 30 more, at most 10; the trees still. **On this ground fewer than 10 can live**, by seed: Arran about 1, Rannoch 0.6 to 3, Breckland, breckwide and Lakes 2 to 4, Humber 3 to 5. Part of that is our deer's own fault: few deer grow only 7 to 12 % a year here (124) |
| Kept | `~/.cache/wights/arena`, never in git |
| Refused | a herd made by other wights code, or on another wood; a wood grown by another weald |

The kept woods in palimpsest's runs/starts were grown by weald 1ac7753 and palimpsest itself refuses them now, so these were grown afresh by the same recipe, a minute each.

**It is wild wood, not today's Britain**: nearly all of each square is under trees, where today an eighth is. Say so with every number. The other lines that go with a herd (docs/loop.md) hold here too: two days' biting, and low picking that may not be low enough where bramble stands.

**The clock** (laptop, 2 cores): 10 km, a year with living trees 0.4 s. Arran, trees and plants with 2,000 deer let go 1.9 s, with 8,000 3.2 s (of it the deer 1.0 and 2.4), the trees' own year on top: thirty years of about 500 deer took 40 s in all.
