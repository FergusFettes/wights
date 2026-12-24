# What must pass for deer to eat weald's trees

Nothing here is built. Today it runs one way: tree cover tells the deer how much food there is, and the trees do not feel the deer.

**weald already has the door.** Its ground contract takes `browsed` (share of stems within reach killed in the year), `browse_lost` (share of the year's growth bitten off them), each by site class and by tree, and `browse_h`, the reach, 2 m for red deer. So nothing new is asked of weald's engine.

**From the trees to the deer, at each exchange, by km2**
1. Cover, and crown by kind of tree: how much light is left for grass, herbs and bramble. In hand.
2. Food on the trees within 2 m: kg of twig and leaf by tree, summer and winter. weald holds stems by size, so it can give stems under 2 m by tree; the kg on each is wanting, and so are seedlings too small for weald to count.
3. Mast, acorns above all, and ivy and holly in winter. Wanting; left out at first.

**From the deer to the trees, for the same years**
1. How much was taken of 2, by tree: deer in the square × what each eats a year × browse's share of it × choice among trees. It becomes `browse_lost`.
2. Stems killed: `browsed`, rising with the share bitten year after year. The curve is wanting.
3. Bark of poles over 2 m: left out at first, and said.

**Choice among trees.** Bites taken for the same number of saplings on offer, birch 1, read as -ln(1 - share browsed):

| | Scottish birchwoods, red and roe deer, first two months (Kirkland et al. 2026, table 5) | Hainich, mostly roe, read against aspen = 1.7 (Ohse et al. 2017, table 4) | southern England, all deer (Harmer & Gill 2000) |
|---|---|---|---|
| birch | 1 | | as ash, 20 to 30 % browsed |
| rowan | 1.9 | | about 50 % |
| aspen | 1.7 | 1.7 | |
| willow | 1.0 | | about 50 % |
| oak | 0.8 | 5.2 | 20 to 30 % |
| ash | | 2.8 | 20 to 30 % |
| elm | | 4.1 | |
| hornbeam | | 1.5 | |
| lime | | 1.2 | |
| beech | | 0.4 | 20 to 30 % |

Oak against aspen differs sixfold between the first two. So the order is rowan, aspen, willow, elm, ash first and beech last, and no number in it is good to better than two or three times. Alder is said to be taken less than oak and ash. Nothing at hand for pine, hazel, holly, yew or juniper: assumed. More kinds in a patch, fewer bites on each.

**From bites to dead stems: few.** Browsing mostly holds a tree down.
- One year, 15 Scottish birchwoods, nine plants in ten browsed: no loss of life from it in birch, aspen or oak; browsed willow lived better (Kirkland et al. 2026).
- Every new shoot cut each June and August for five years, in shade, seedlings of 30 cm: 73 to 79 % of oak, beech and one lot of ash alive for 83 to 98 % uncut; the other ash 55 for 95; sycamore 5 and 45 for 80 (Harmer & Gill 2000, fig. 1, read by eye). That is 0.03 to 0.05 more deaths a year in oak, beech and ash, 0.14 at the worst.
- Birch under 3 m at Creag Meagaidh, 17.5 deer per km2 falling to 1.7: browsing took a mean of 10 % a year off survival and growth, 0 to 48 % by how many were browsed (Tanentzap et al. 2013). In a year 0.1 to 1.2 % of birches under 2 m grow past it.

So `browsed` = 0.05 x share of the year's growth bitten (0.03 to 0.15), and `browse_lost` = that share. What a wood loses to deer it loses by standing still in the shade and dying of that, which weald does itself.

**To hold the whole to, not to fit:** in the uplands birch and pine come back under 4 to 7 deer per km2; in lowland woods now and then at 15 to 25 (Harmer & Gill 2000, secondhand). Red deer browse 30 to 60 cm up most, and seldom over 1.6 m (Renaud et al. 2003, secondhand).

**What we do not have**
- Food on the trees by kind: no kg per stem under 2 m was found for British trees. Take weald's own leaf and new wood of those stems, and the share of it under 2 m. That leaves the share of it a deer can bite, assumed.
- Browse's share of the food in a wood. European woods: 62 % of the year's food by volume in a Czech floodplain forest, 49 to 85 % elsewhere (abstracts and secondhand). Our deer now eat almost none, which is known to be wrong.
- Patchiness. Deer gather, and a tree needs only a few quiet years to grow past 2 m. A mean over 1 km2 and a century hides both, and it is these years that let a wood come back. So the share bitten must go over year by year, drawn by the square, never as a century's mean.

**Order.** One way first, now. Then both ways on one 50 km tile, meeting every year, as the truth; then every 5, 10 and 25 years against it. Watch for the wrong tipping: a wood that opens, feeds more deer and so stays open. Whether that is real or made by the coupling is the thing to test, and a tile that ends open or closed according to how often the two meet is a fail.

**The loop belongs to palimpsest**; weald and wights each offer a part that takes fields and gives fields.
