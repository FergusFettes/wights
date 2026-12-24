# How long until deer settle the far bank of a river

A rule that gives the date without running the deer, for rivers crossed too seldom to simulate. `uv run python scripts/river_law.py PASTURE DEER CHANCE`.

**The rule.** A try is a spell with any deer on the far bank, from empty to empty. A group is three or more hinds settled there with a calf born there.

- Tries begin at a rate of 15 x deer living by the near bank x chance a year that one deer, looking at the river once, crosses.
- A try founds a group with chance `alone + (1 - alone)(1 - exp(-life x tries a year))`: the deer that came manage alone, or others join them in time.
- A try that fails lasts 14 years, one that works 9.

| pasture | alone | life, years |
|---|---|---|
| steady: every year alike | 0.165 (0.01 to 0.29) | 9.0 (5 to 15) |
| swinging: as the best stand-in fit to Rum | 0.120 (0.03 to 0.21) | 5.8 (3 to 9) |

Fitted once, to 260 herds at chances of 1e-4 to 1e-6. An earlier form failed its test and was replaced.

**The test.** 200 new herds at three chances not used in the fit; forecast and mark written before the runs. Groups founded:

| chance | pasture | herds | within | told (95 % range) | seen |
|---|---|---|---|---|---|
| 1.7e-5 | steady | 20 | 50 years | 17.4 (14 to 20) | 18 |
| 1.7e-5 | swinging | 20 | 50 | 11.9 (8 to 16) | 12 |
| 6e-6 | steady | 20 | 300 | 19.4 (18 to 20) | 20 |
| 6e-6 | swinging | 20 | 300 | 15.9 (12 to 19) | 16 |
| 5e-7 | steady | 60 | 300 | 9.6 (4 to 16) | **17** |
| 5e-7 | swinging | 60 | 300 | 5.0 (1 to 10) | 10 |

It passes: five of six inside, none beyond the 99.9 % range.

**Its known fault.** At the rarest chance it told 15 groups and 27 came, so true waits there are about half as long as told. The chance that a try works held (0.20 and 0.19 seen, 0.19 and 0.13 told); tries began 1.5 to 1.7 times too often for the 15. Below
1e-6 read the dates as late by up to two times, more if rarer still: nothing under 5e-7 was run. The rule stays as tested; this is not mended in it.

**What a user should take from it.** The spread, never one date. At 5e-7, 43 and 50 of 60 herds had founded nothing after 300 years, while the first came within decades.

**Limits**

- Made-up pasture on both banks, 5 km each, some 310 to 440 deer by the near bank. Other sizes of herd are assumed to count in proportion; not tested.
- The far bank is empty: no deer, people, wolves or stock there.
- One river, always the same. A river that opens in some months or years needs its chance averaged first, and good years in a row would shorten the wait.
- Whether calves of a year and grown daughters cross only with the mother is assumed. It made no difference found.
- The chance of drowning is assumed; no measured rate was found.
- Willingness to cross comes from Norway, where the engine's share of swims still fails its test at wide water.
- The date is of a first group. On weald's plants, with nobody joining, three hinds in calf and a calf last fifty years in 53 % of tries (35 to 70) without a grown stag and 94 % (80 to 99) with one. Where stags are rare a first lasting herd so comes up to about two times later than the first group.
