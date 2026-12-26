# Every number and rule

Made by `wights provenance` from `src/wights/provenance/records.yaml` and the code. Not to be edited: a test holds it to both.

**Measured**: from data worked up here. **Published**: as the source has it. **Adapted**: changed from the source. **Fitted**: moved until herds came out like a record, or taken from the fine model's runs for the 1 km form. **Assumed**: nobody has given it, or no source was written down. Sources by key are in [sources.tsv](sources.tsv); how the food and body numbers were come by is in [evidence.md](evidence.md).

Whole numbers from 0 to 5, 10, 12, 100, 1000, a half and powers of ten inside a function are not looked for, so a rule may hold such a number unlisted. Nor is a number told twice: one already listed for a function may be used in it again for something else, and `engine.month` is long.

|  | measured | published | adapted | assumed | fitted | all |
|---|---|---|---|---|---|---|
| rules | 6 | 4 | 18 | 25 | 6 | 59 |
| constants | 12 | 38 | 45 | 74 | 22 | 191 |
| tables | 5 | 6 | 27 | 42 | 12 | 92 |

## Red deer, `species.py`

| Name | Value | What, and in what | Kind | Range | From | Note |
|---|---|---|---|---|---|---|
| `keep_summer` | 0.757 | MJ | published, read there | 0.63 to 0.80 | haggarty1998, fennessy1981 | five free hinds, doubly labelled water; low end stags fed outdoors |
| `keep_winter` | 0.5 |  | adapted, as another quotes it | 0.45 to 0.57 | simpson1978, fennessy1981, arnold2004 | 0.45 to 0.55 in chambers, 0.57 in pens; moved from 0.45 to 0.50 after seeing herds |
| `thrift` | 0.375 | share of upkeep a deer with no fat does without | adapted, as another quotes it | 0.20 to 0.45 | coughenour | elk in poor condition; added after seeing herds crash |
| `thrift_fat` | 0.06 | fat share from which it spends in full | assumed |  |  | half the fat of a good autumn |
| `keep_least` | 0.0 | MJ; no thinness takes upkeep under this | adapted, abstract only | 0, or 0.30 | arnold2004 | off; 0.30 is a free deer at its winter lowest, heart rate 60% under the summer peak, taken off keep_summer |
| `gut` | 59.0 | g organic matter of food with 0.45 digestible, mean over the year | published, read there | x 0.9 to 1.1 | milne1978 | 38 to 46 in midwinter on hill grass, 82 in July on pellets |
| `gut_swing` | 13.0 |  | published, read there | x 0.9 to 1.1 | milne1978 | same tables |
| `gut_quality` | 0.58 | how much faster better food passes | published, read there |  | milne1978 | same tables |
| `gut_size` | 0.0 | power of weight, over 0.75 | published, abstract only | -0.1 to 0.15 | webster2000 | calves ate no less for their size than adults |
| `young_gut` | 1.36 | times that in the first year, back to one at two years | adapted, abstract only | 1.0 to 1.4 | webster2000, milne1978 | two papers' intakes set against each other; added after the first herd lost every calf; the fade to two years is assumed |
| `bite` | 107.0 | g organic matter that can be bitten off in a day where there is plenty | published, as another quotes it | 95 to 125 | watkins1991, coughenour | elk, 2.7 to 3.1 % of weight a day; made a cap of its own after seeing herds |
| `one_day` | 0 | 1: two feeding places in a day give half a day's biting each; 0: a whole day's each | assumed | 0 or 1 |  | a switch: that the day is shared evenly between two places is assumed |
| `full` | 920.0 | kg/ha of a food from which there is plenty | published, as another quotes it | 600 to 1900 | wickstrom1984, hudson1986, coughenour | elk; farm deer are said to need more |
| `leave` | 20.0 | kg/ha that cannot be bitten off | assumed |  |  | stubble that cannot be bitten |
| `bramble` | 0 | how leaf of bramble is taken where it is on offer: 0 not at all; 1 as twigs are; 2 beside live grass by how much there is of each, as three tame hinds did in one winter | adapted, as another quotes it | 1 or 2 | dumont2005 | a switch, off; as grass is three tame hinds on one day of February, 0.7 to 1.1 of grass; as twig is the low end, assumed |
| `thin` | 0 | what a day's biting gives on thin grass, as a share of `bite`: 0 the straight line from `leave` to `full`; 1 elk's eating rate; 2 sheep's, longer grazing counted; 3 a line from nothing through what red deer hinds ate on 701 kg/ha. 1 to 3 are of all the grass that stands, live and dead, and leave heather to the line | published, as another quotes it | 1 to 3 | hudson1986, freer1997, heydon1993 | elk, then sheep with longer grazing as a stand-in, then red deer by a line drawn on below the thinnest measured; taken by the librarian; off |
| `half_live` | 385.0 | kg/ha of green grass at which elk ate at half their most (thin=1) | published, as another quotes it |  | hudson1986 | elk on green grass grazed down from 3000 to 200 kg/ha |
| `half_dead` | 533.0 | the same for cured grass in autumn | published, as another quotes it |  | hudson1986 | elk on cured autumn grass |
| `sward` | 0.0 | live and dead grass are eaten together, bitten by all that stands, live this many times as readily as its weight; 0: each as if it stood alone | adapted, as another quotes it | 0, or 1 to 13 | grant1985, hodgson1991, fraser1994 | a switch, off; sheep 2.6 and 3.2 in late autumn, 13 in May; red deer stags 3.1 to 7.9, May to September; cattle 1 to 4.8; none under 900 kg live per ha, none in winter. The winter end is assumed 3, between November's sheep; nobody measured it from December to February and the result hangs on it, so it is shown at 3 and at 10, neither adopted (docs/predictions.md 118, 119) |
| `sward_june` | 0.0 | the same at midsummer, when live stands clear of dead; between the two by the sun. 0: as `sward` all year | adapted, as another quotes it | 0, or 4 to 13 | grant1985, hodgson1991, fraser1994 | off; red deer stags 3.1 to 7.9 from May to September, sheep 13 in May; the slide by the sun is assumed |
| `heath_days` | 0.0 | with `sward`: share of midwinter days on which a deer goes to heath too and eats heather and grass each by its worth; none at midsummer | assumed | 0 to 1 |  | off; at 1 heather is some 0.24 of what is eaten November to May on the ground made for Rum, 0.22 measured in winter and spring (staines1978) |
| `twig_half` | 5.0 | kg/ha of browse within reach at which half as much is bitten as where there is plenty | assumed | 1 to 20 |  | a deer walks straight from plant to plant, so twigs run short only at a few kg/ha |
| `twig_mix` | 0.6 | weight of browse in a mixed diet, beside food of equal worth | fitted, read there | 0.35 to 1.0 | dzieciolowski1967 | 0.5 to 0.7 is nearest to trees and shrubs in the diet by season |
| `heath_mix` | 0.0 | the same for heather; 0: only when better food runs out | fitted, read there | 0 to 4 | cuartas2000, jayakody2011 | 0, off: with 2 or 4 herds starve; 4 meets heather in Cairngorm dung in April and the grass in two mosaic trials in June |
| `me` | 15.7 | MJ per kg digested organic matter | published, as another quotes it | 15 to 16 | afrc1993, lwin2022 | 0.0157 x digestible organic matter |
| `heat` | 0.0576 | MJ a day per degree per kg^0.5 through the coat | adapted, abstract only | x 0 to 1.3 | semiadi1996 | four young deer; 60 kg taken for their weight |
| `warm` | 33.3 | degrees at which that loss is nothing | adapted, abstract only |  | semiadi1996 | from the same comfort limit and heat |
| `hardy` | 74.0 | kg; upkeep at this weight has the cold of a hill winter in it | assumed |  | arnold2004, parker1984 | that grown deer feel no ordinary cold has sources, the weight has none; changed after seeing herds |
| `early` | 0.0 | 1: takes heather before grass runs short, as sheep on a mosaic did (Milne & Grant 1987) | adapted, as another quotes it | 0 or 1 | milne1991, milnegrant1987 | switch, off |
| `vary` | 0.06 | spread of upkeep between animals, for life: 0.04 to 0.08 in cattle | published, read there | 0.04 to 0.08 | vanes1961 | in cattle |
| `build` | 0.0 | spread of full grown lean weight between animals, for life, not inherited; 0.08 makes milk hinds differ as those shot on four hills (docs/predictions.md 54) | measured, read there | 0.08 to 0.11 when on | albon1983 | switch, off |
| `open` | 0.0 | 1: young stags may move off the land; 2: so may any hungry deer | assumed | 0, 1 or 2 |  | switch, off |
| `leave_fat` | 0.04 | hungry, for that | assumed |  |  | used only with open=2 |
| `walk` | 5.4e-06 | MJ per kg per m of distance from last place, there and about | assumed | 4 to 7 J/kg/m |  |  |
| `lean_j` | 5.0 | MJ per kg lean, water and gut fill included | assumed | 4 to 6 |  | with water and gut fill |
| `fat_j` | 39.3 |  | assumed |  |  | the usual textbook figure, none noted |
| `lean_eff` | 0.2 | share of spare energy kept when laid down | published, read there | 0.12 to 0.30 | fennessy1981, webster2000 | a kg gained costs 37 MJ in stags, 53 in calves |
| `fat_eff` | 0.5 |  | assumed | 0.4 to 0.6 |  |  |
| `body_worth` | 0.74 | MJ out of the body that spare a MJ of food | published, as another quotes it |  | simpson1978, mitchell1977 | fasting 0.40 against upkeep 0.539 |
| `adult_lean_f` | 85.0 | kg, never short of food | assumed, as another quotes it | 75 to 90 | mitchell1977 | the best-fed hill deer plus some |
| `adult_lean_m` | 135.0 |  | assumed, as another quotes it | 115 to 150 | mitchell1977 | the best-fed hill deer plus some |
| `grow` | 0.0045 | share of what is missing, a day | fitted, read there |  | mitchell1977 | until thin herds had weights by season as in table 9 |
| `snow_slow` | 0.034 | feeding on the ground takes 1 + this x cm of snow as long: elk on grass, to 23 cm | adapted, as another quotes it | 0.026 to 0.045 | robinson2011 | elk cows on grass, 0.5 to 23 cm, by the librarian; used only where snow is given |
| `snow_dig` | 32.5 | cm of snow at which half the pawing is given up, between red deer's 25 and elk's 40 | assumed, as another quotes it | 25 to 40 | schmidt1993, sweeney1984 | middle of a depth quoted for red deer and one seen in elk |
| `snow_soft` | 3.75 | cm by which that falls away: a tenth left at 40 | assumed | 1 to 8 |  | so that nine tenths paw at 25 cm and a tenth at 40 |
| `shrub_tall` | 25.0 | cm, heather and bilberry; what stands out of the snow is free | assumed | 15 to 40 |  | no depth is known for heather or bilberry; their own height, assumed |
| `grow_m` | 1.0 | males' over that: they go on longer, to more | assumed | 0.3 to 1 |  | off at 1; 0.52, with grow x0.75, fits stags shot at Glen Feshie (docs/predictions.md 104, 113) |
| `lean_first` | 0.95 | share of a calf's spare energy that goes to growth; less with age, and less towards winter from one year on | fitted, read there |  | mitchell1977 | as grow |
| `fat_first` | 0.08 | fat share below which an animal past its first year holds back growth | fitted, read there |  | mitchell1977 | as grow |
| `lean_taper` | 2.0 |  | fitted, read there |  | mitchell1977 | as grow |
| `lean_swing` | 0.4 | at midwinter it is lower by twice this | fitted, read there |  | mitchell1977 | as grow |
| `grown_f` | 7.0 | years | fitted, read there |  | mitchell1977 | as grow |
| `grown_m` | 8.0 |  | fitted, read there |  | mitchell1977 | as grow |
| `fat_max` | 0.22 | share of live weight at which appetite is gone | assumed | 0.18 to 0.28 |  |  |
| `teeth_age` | 8.0 |  | fitted, read there |  | mitchell1977 | worn teeth in it; the age and the rate until survival by class was Rum's to 1985 |
| `teeth` | 0.02 | share of intake lost a year after that | fitted, read there | 0.01 to 0.04 | mitchell1977, coulson2004 | as teeth_age |
| `rut_day` | 285.0 |  | assumed |  |  | gives births round 1 June, as on Rum |
| `rut_sd` | 9.0 |  | assumed |  |  |  |
| `conceive_kg` | 63.0 | live weight at even odds at the next line's fat | fitted, read there |  | mitchell1977 | fertility by age, table 10; used while breed is 0 |
| `conceive_kg_w` | 4.0 |  | fitted, read there |  | mitchell1977 | as conceive_kg |
| `conceive_fat` | 0.07 |  | fitted, read there |  | mitchell1977 | as conceive_kg |
| `conceive_fat_w` | 0.02 |  | fitted, read there |  | mitchell1977 | as conceive_kg |
| `breed` | 0.0 |  | published, read there | 0 or 1 | albon1983 | switch, off |
| `yeld_at` | 62.9 |  | published, read there |  | albon1983 |  |
| `yeld_crowd` | 0.476 |  | published, read there |  | albon1983 |  |
| `yeld_w` | 3.8 |  | published, read there |  | albon1983 |  |
| `yeld_top` | 0.98 |  | published, read there |  | albon1983 |  |
| `milk_at` | 62.6 |  | published, read there |  | albon1983 | read off figures by eye |
| `milk_crowd` | 0.94 |  | published, read there |  | albon1983 | read off figures by eye |
| `milk_w` | 6.7 |  | published, read there |  | albon1983 | read off figures by eye |
| `milk_top` | 0.8 |  | published, read there |  | albon1983 | read off figures by eye |
| `crowd_m` | 5000.0 | deer of a year and over are counted in squares of this side; the hills were 15 to 230 km2: assumed | assumed |  |  | the hills were 15 to 230 km2 |
| `sire_age` | 3.0 |  | assumed | 2 to 5 |  |  |
| `gestation` | 233 |  | published, read there |  | scott2011 |  |
| `womb_end` | 3.4 | MJ a day at term, 5.0 in 117 kg hinds, by weight^0.75 | adapted, read there |  | scott2011 | 5.0 MJ in 117 kg hinds scaled to one weight; charged alike to every hind whatever hers, a known fault |
| `womb_size` | 0.0 | power of her weight over 70 kg by which that rises: 0.75 is the source's, 0 charges every hind alike | published, read there | 0 or 0.75 | scott2011 | switch, off |
| `womb_rate` | 0.0138 | so that it is a third of that at two thirds | adapted, read there |  | scott2011 | 1.7 to 5.0 MJ over the last third |
| `womb_kept` | 0.18 |  | assumed | 0.13 to 0.25 |  |  |
| `birth_kg` | 6.5 |  | assumed | 6 to 7 |  |  |
| `birth_least` | 0.75 | share of that a hind with no fat gives | assumed | 0.5 to 0.9 |  | range assumed too |
| `milk_peak` | 1.7 | kg a day | published, abstract only | 1.4 to 2.0 | arman1974 |  |
| `milk_j` | 6.0 | MJ per kg | assumed |  |  | noted as secondhand, from whom was not written down |
| `milk_fat` | 0.09 | fat share below which a hind cuts her milk | fitted | 0.05 to 0.10 |  | by eye |
| `milk_least` | 0.1 | share of the milk she gives however thin; 0: none when her fat is gone | assumed | 0 to 0.3 |  | range assumed too; keeps a starved hind in milk |
| `milk_eff` | 0.62 |  | assumed | 0.55 to 0.70 |  |  |
| `milk_days` | 210 |  | published, read there | 190 to 280 | krzywinski1980, arman1974 | to the end of December in hinds in calf, the end of March at the most (Krzywinski, p. 344); no such end is told for a barren hind, whose milk lasts a year or two |
| `milk_fall` | 110.0 | days | adapted, abstract only |  | arman1974 | a curve through the peak and the length |
| `womb_gut` | 0.35 | extra gut from day 210, growing from day 130 | adapted, as another quotes it | 0 to 0.35 | asher2000, mulley2003 | 23 to 31 MJ a day between weeks 18 and 30; added after seeing herds |
| `milk_gut` | 0.8 | extra gut at the peak | adapted, as another quotes it | 0.4 to 1.0 | drew1996, mulley2003 | 49 MJ in summer against 27 in autumn; no intake in milk measured |
| `party` | 0 | who crosses water only with a living mother: 0 none, 1 yearlings, 2 daughters of any age too; assumed | assumed | 0, 1 or 2 |  | switch, off |
| `follow_days` | 330 |  | assumed | 300 to 365 |  |  |
| `hunger` | 0.04 |  | fitted, read there | 0.02 to 0.08 | coulson2004 | by eye, survival by class on Rum to 1985 |
| `hunger_at` | 0.0 | condition (fat share, less 0.4 of lean lost past the spare) at half that | fitted, read there |  | coulson2004 | as hunger |
| `spare_lean` | 0.8 | share of its best lean an animal can fall to unharmed | fitted, read there | 0.75 to 0.85 | coulson2004 | as hunger |
| `hunger_w` | 0.005 |  | fitted, read there | 0.003 to 0.01 | coulson2004 | as hunger |
| `lost_lean` | 0.4 | weight of lean lost past the spare against fat | assumed | 0.2 to 0.6 |  | range assumed too |
| `least_lean` | 0.55 | share of its best lean below which none lives | assumed | 0.50 to 0.65 |  | range assumed too |
| `refill` | 0.6 | share of spare energy to lean while below its best lean | assumed | 0.4 to 0.8 |  | range assumed too |
| `refill_day` | 0.01 | of its best lean regained in a day at most | assumed | 0.005 to 0.02 |  | range assumed too |
| `burn` | 0.03 | fat share at which muscle gives a third of what is missing | assumed | 0.015 to 0.06 |  | range assumed too |
| `accident_f` | 6e-05 |  | assumed | 1 to 4 % a year |  |  |
| `accident_m` | 0.0001 |  | assumed | 2 to 6 % a year |  |  |
| `newborn` | 0.0064 | over the first 30 days, what other summer deaths leave of Rum's 18 % of calves born 1971 to 1976 | fitted, as another quotes it | 8 to 20 % in all | guinness1978 | 0.18 of calves born 1971 to 1976 dead by the end of September, less 0.007 that die otherwise; 0.004 before (docs/predictions.md 82) |
| `frail` | 0.0008 | first winter, December to April, what hunger leaves of Rum's 13 % of calves alive in autumn, the same years | fitted, as another quotes it | 0 to 0.0016 | guinness1978 | 0.13 of those alive in autumn dead by the end of April, less 0.015 that die of hunger; 0.0015 before, by a column most likely misread (docs/predictions.md 82) |
| `frail_at` | 0.0 | hinds of a year and over per km2, in squares of crowd_m, at which that holds; it goes up and down with them. 0: the same at any number | adapted, read there | 0, or 7.1 | guinness1978, cluttonbrock1985 | off; 7.1 is the mean count of hinds, 57 to 117 on some 12 km2, in the years the calves behind frail were born, 1971 to 1976; that deaths go up in proportion is assumed, Rum has 0.08 at 7 and 0.21 at 13 |
| `rut_age` | 5.0 | years, holding hinds | assumed, as another quotes it |  | mitchell1977 |  |
| `rut_from` | 268 |  | assumed, as another quotes it |  | mitchell1977 |  |
| `rut_to` | 298 |  | assumed, as another quotes it |  | mitchell1977 |  |
| `rut_eat` | 0.5 |  | adapted, as another quotes it |  | mitchell1977 | stags lose 11 to 15 % in the rut |
| `rut_keep` | 1.1 |  | assumed |  |  |  |
| `range_f` | 1128.0 | m, radius of 400 ha | published, as another quotes it |  | lowe1966, mitchell1977 | 400 ha; fits tracked Norwegian hinds (docs/predictions.md 53) |
| `range_m` | 1596.0 | 800 ha | published, as another quotes it |  | lowe1966, mitchell1977 | 800 ha |
| `looks` | 6 | places thought of each day | assumed | 3 to 12 |  |  |
| `fickle` | 0.5 | MJ, spread of the error in judging a place | assumed | 0.2 to 1 |  |  |
| `trips_f` | 6.4 | trips of 2 km or more a year, hinds, taken whatever the food: Norwegian build deer (docs/predictions.md 31); see TRIPS | measured, read there | 1.3 to 15 | norwaygps | 133 build animals |
| `trips_m` | 11.0 | stags | measured, read there | 3.9 to 18.7 | norwaygps | 133 build animals |
| `trip_m` | 2000.0 | m from home, the least | measured, read there |  | norwaygps | what was counted as a trip |
| `trip_fall` | 1.6 | chance of a trip beyond r falls as r to the power of minus this: middle 3.1 km, nine in ten within 8.4; measured 3.1 and 10.1 (hinds), 3.3 and 7.3 (stags) | measured, read there |  | norwaygps | middle trip 3.1 km |
| `trip_most` | 20000.0 | m | assumed |  |  | a wall, 20 km |
| `trip_days` | 2.5 | mean length; measured middle 2, nine in ten 5 | measured, read there |  | norwaygps | measured middle 2, nine in ten 5 |
| `drift` | 0.002 | share of the way the centre moves to today's place | assumed | 0 to 0.01 |  |  |
| `settle` | 200.0 | m, young home from the mother's | assumed | 0 to 500 |  |  |
| `leave_day` | 790 | age of males at leaving | assumed |  |  |  |
| `leave_m` | 3000.0 | mean distance | assumed | 1000 to 10000 |  |  |
| `far` | 0.0 | 0 off; past the edge 1: land not seen, gone if none of the four ways ends on the map; 2: comes in over the far side, as if all land round were like this land; 3: so north and south only, west and east a coast. As in the 1 km form, stays home if no way ends on land | published, read there | 0 to 3 | loe2009 | switch, off |
| `far_f` | 0.1 | share of hinds | published, read there | 0.02 to 0.20 | loe2009 | figure 1b, by eye |
| `far_m` | 1.8 | log odds for stags at density 0 of theirs | adapted, read there |  | loe2009 | a line through figure 1b, by eye |
| `far_fall` | -2.8 | and for each unit of it: 0.1 stands for empty ground, 0.9 for full | adapted, read there |  | loe2009 | as far_m |
| `far_full` | 20.0 | deer of a year and over per km2 that count as full; set by the ground | assumed |  |  | deer that count as full; set by the ground where used |
| `far_near` | 8700.0 | m, the least that counts as leaving | published, read there |  | loe2009 | the least that counted as leaving |
| `far_empty` | 17300.0 | m past that on the mean, from empty ground; no longest | adapted, read there | half to whole | loe2009 | 26 km on the mean, less far_near |
| `far_crowded` | 28300.0 | from full ground | adapted, read there | half to whole | loe2009 | 37 km on the mean, less far_near |
| `far_hinds` | 1.0 | a hind's length past far_near over a stag's: none is printed; 0.06 is only just past | assumed | 0.06 to 1 | loe2009 | no length of hinds is printed; the furthest went 151 km |
| `far_dies` | 0.05 | of leaving, a guess | assumed | 0 to 0.2 |  | a guess |

## Leaving home, 1 km form, `coarse.py`

| Name | Value | What, and in what | Kind | Range | From | Note |
|---|---|---|---|---|---|---|
| `hinds` | 0.1 | share that leave | published, read there | 0.02 to 0.20 | loe2009 | as species.far_f |
| `stags` | 1.8 | log odds that a stag leaves, at density 0 of theirs | adapted, read there |  | loe2009 | as species.far_m |
| `fall` | -2.8 | and for each unit of it: 0.1 stands for empty ground, 0.9 for full | adapted, read there |  | loe2009 | as species.far_fall |
| `near` | 8.7 | km, the least that counts as leaving | published, read there |  | loe2009 | as species.far_near |
| `beyond` | (17.3, 28.3) | km past that, on the mean, from empty and from full ground; it falls away evenly and has no end | adapted, read there | half to whole | loe2009 | as species.far_empty and far_crowded |
| `hinds_far` | 1.0 | a hind's length past `near` over a stag's: none is printed; 0.06 is only just past | assumed | 0.06 to 1 | loe2009 | as species.far_hinds |
| `full` | 20.0 | crowding that counts as full | assumed |  |  |  |
| `dies` | 0.05 | of leaving | assumed | 0 to 0.2 |  | a guess |
| `bearings` | 4.0 | ways thought of, the roomiest taken; 1 is chance. Marked deer settled where there were a fifth fewer than chance gives | assumed | 1 to 4 | loe2009 | marked deer settled where there were a fifth fewer than chance gives |
| `round` | 0.0 | 1: who leaves past the north or south edge comes in at the other, as on the fine model's strip | assumed |  |  | switch for strips, off |

## Crossing water, `reluctance.py`

| Name | Value | What, and in what | Kind | Range | From | Note |
|---|---|---|---|---|---|---|
| `at_200` | 0.38 | hinds, water 200 m wide; both sexes 0.41 (0.29 to 0.55) | measured, read there | 0.29 to 0.55 | norwaygps, n250 | 131 build animals |
| `fall` | 0.21 | as width to the power of minus this (-0.02 to 0.48) | measured, read there | -0.02 to 0.48 | norwaygps, n250 | the same |
| `stags` | 1.3 | stags over hinds | measured, read there |  | norwaygps, n250 | the same |
| `months` | (0.49, 0.49, 0.49, 1.2, 1.2, 1.2, 1.2, 1.2, 1.0, 1.0, 0.65, 0.49) | hinds, each season over the year | measured, read there |  | norwaygps, n250 | the same, by season |
| `drowned` | 0.005 | a km swum. ASSUMED, 0.001 to 0.03: a track does not say who drowned | assumed | 0.001 to 0.03 |  | a track does not say who drowned |
| `round_m` | 3000.0 | a way on land no longer than this is taken instead; the rule the tracks were counted by | assumed |  |  | the rule the tracks were counted by |

## The stand-in's food, `standin.py`

| Name | Value | What, and in what | Kind | Range | From | Note |
|---|---|---|---|---|---|---|
| `grassland` | 3500.0 | kg/ha a year | published, as another quotes it | 1900 to 5000 | holland2001, toolbox | 1.9 to 4.1 t measured at Kirkton |
| `heath` | (700.0, 1300.0) | grass, heather | adapted, abstract only | 1000 to 3000 | toolbox | the split is assumed |
| `wet` | (1800.0, 200.0) |  | adapted, abstract only | 2000 to 4000 | toolbox | the split is assumed |
| `wood` | (800.0, 150.0) | grass, browse | assumed | 300 to 1500 | toolbox | dry pinewood is told at 0.1 to 0.3 t |
| `berry` | 0.0 | bilberry and cowberry under trees, kg/ha of wood a year, standing, lost and digested as heather | adapted, as another quotes it | 0 or 325 | osipov2023 | off; one pine wood in north-east Russia held 497 kg/ha of bilberry, 375 without leaves, and 264 of cowberry |
| `cover` | (0.15, 0.45, 0.3, 0.1) |  | assumed | grassland 0.05 to 0.25 |  | a made-up place |
| `pick` | 0.0 | added to the digestibility of green | assumed | -0.08 to 0.04 |  |  |
| `dead` | 0.0 | and of dead | assumed | -0.05 to 0.09 |  |  |
| `diet` | 0.0 | 1: grass is worth what hill sheep's diet was, month by month, not its live blades alone | adapted, as another quotes it | 0 or 1 | wrightnafplio | grass worth what hill sheep picked, month by month (standin.DIET) |
| `worth` | 0.0 | 1: live and dead grass are worth what WORTH has, before pick and dead are added | adapted, as another quotes it | 0 or 1 | grant1985, hodgson1991, eadie1968 | a switch, off; live and dead grass worth what was measured (standin.WORTH) |
| `heather` | 0.0 | and of heather | assumed |  |  |  |
| `bare` | 0.0 | 1: the floor under trees dies back in autumn as counted ones do; 0: as open grass does | adapted, as another quotes it | 0 or 1 | winterfloor | a switch, off; closed broadleaved woods hold 15 to 100 kg/ha of live grass, sedge and herbs in late winter, by the librarian |
| `thick` | 0.0 | 1: grass and heather are bitten at their thickness on the ground they grow on, not over the whole cell | assumed | 0 or 1 |  | a switch, off; reckoning, not a number: a food's thickness is its mass over the ground it grows on, weighed by mass where it grows on several |
| `stand` | 0.0 | 1: heather at its measured green mass on heath and wet ground and none on greens | adapted, read there | 0 or 1 | macarthur2011 | a switch, off; HEATHER on heath and wet ground; none on greens is assumed |
| `life` | 800.0 | degree-days a leaf lives | adapted, as another quotes it | 500 to 1000 | jouven2006 |  |
| `fresh` | 0.15 | digestibility lost over that life | adapted, as another quotes it |  | jouven2006 |  |
| `leaf` | 0.02244 | m2 of leaf in a g of green | adapted, as another quotes it |  | jouven2006 | 330 cm2 a g, 68 % leaf |
| `stubble` | 0.2 | layers of leaf that always remain, assumed | assumed |  |  |  |
| `mire` | True | grass of wet ground dies back in November, as on Holland's rush mire (fig. 5.13) | published, read there | 0 or 1 | holland2001 | fig. 5.13 |
| `patch` | 0.0 | spread of growth between places about 1 km across | assumed | 0 to 0.4 |  | off: at 0.21, the spread between far-off sites, it changed crashes little (docs/predictions.md 72) |
| `bramble` | 0.0 | 1: weald's bramble grows among its ground plants, and its leaf is on offer; wealdplants' real places alone | adapted, read there | 0 or 1 | weald | a switch, off; weald's ground5 |
| `by_place` | 0.0 | 1: the deer feel each cell's own air and not the mean of the land; wealdplants' real places alone | assumed | 0 or 1 |  | a switch, off |
| `snow` | 0.0 | 1: snow lies by snow.py, by cell; the same places | assumed | 0 or 1 |  | a switch, off |
| `chill` | 1.0 | degrees taken off for height | assumed |  |  | for height |
| `wind` | 4.0 | and for wind at a deer's height | adapted, abstract only | 0 to 8 | semiadi1996 | 11 km/h at a deer's height, assumed, at the paper's 2.2 degrees for 6 km/h |
| `vary_growth` | 0.21 | spread between years: 0.22 and about 0.21 near Kirkton | adapted, as another quotes it | 0.13 to 0.30 | tiley1986, holland2008, parkgrass2025, crawley2021 | few years, and error of cages in it; hay without manure in the dry lowland 0.31 to 0.49, St Kilda by eye 0.12 to 0.27 |
| `warmth` | 0.055 | the part of it that warmth over 4 degrees makes at Tiree | measured, read there |  | tiree | by the model's own rule |
| `vary_air` | 1.0 | times Tiree's | measured, read there |  | tiree |  |

## Tables

| Name | What | Value | Kind | From |
|---|---|---|---|---|
| `arena.DEER` | deer per km2 the two settled herds are held at; where the ground feeds fewer, fewer stand | in the code | assumed |  |
| `arena.SETTLE` | years of the ground plants alone, and then of each herd, before a place is kept | in the code | assumed |  |
| `arena.REACH` | m that seed falls within, as palimpsest has it | in the code | assumed, read there | palimpsest |
| `arena.CROWNS` | words of weald for its measured crowns, and the leaf over a hazel stool, as palimpsest has them | in the code | assumed, read there | weald |
| `singles.PATCH` | m2 that a stands trees stand on, weald own bench | in the code | assumed, read there | weald |
| `singles.SLOTS` | places for trees on it | in the code | assumed, read there | weald |
| `singles.HEIGHTS` | m, between the ten sizes the deer and the tables are told of; 2.0 is the reach | in the code | assumed |  |
| `singles.TODAY` | words of weald for its light, shade and crown rules, under which entry by seed was marked | in the code | assumed, read there | weald |
| `arena.ROUND_M` | m round water a deer walks sooner than swim, as palimpsest has it | in the code | assumed |  |
| `arena.TODAY` | the working body, on or off by name; its numbers are recorded under species | in the code | assumed |  |
| `arena.SAME` | wealds that live the kept woods of an older one to the last bit while their new parts are off, tried by scripts/same_wood.py | in the code | measured, read there | weald |
| `wolves.LIMITS` | the two ends of each number of a pack; those with a source stand under wolf | in the code | assumed |  |
| `wolves.FEW` | the ends that take fewest deer | in the code | assumed |  |
| `wolves.MANY` | the ends that take most | in the code | assumed |  |
| `wolves.APPETITE` | killing by appetite, least and most: kg eaten a day, share lost to others, and the deer per km2 from which all is found | in the code | adapted, as another quotes it | smith2004, vucetich2004 |
| `wolves.OLD_AT` | years from which a deer is old to a wolf | 10 | assumed |  |
| `wolves.FAT` | fat share of a deer in good order | 0.1 | assumed |  |
| `wolves.PUP_EATS` | a pup's wants by month, of a grown wolf's | in the code | assumed |  |
| `wolves.WORST` | least fed that deaths are reckoned from | 0.25 | assumed |  |
| `wolves.FOUND` | wolves that make a pack; no kinship or sex told | 2 | assumed |  |
| `homes.APART` | m; a quarter and a half of 79 hinds of the build part have winter and summer middles nearer than this (scripts/norway_seasons.py) | in the code | adapted, read there | norwaygps |
| `homes.AUTUMN` | November, counted from 0 | 10 | assumed |  |
| `homes.SPRING` | May, counted from 0 | 4 | assumed |  |
| `snow.SPREAD` | degrees; daily means within a month, central England, by wold | 2.7 | adapted, as another quotes it | wold |
| `snow.KEEPS` | leaves 0.70 from day to day within a month, by wold | 0.77 | adapted, as another quotes it | wold |
| `snow.OFF` | degrees off the month's mean | in the code | adapted, as another quotes it | wold |
| `snow.SHARE` | a day's rain over the mean day's, by its warmth, measured by wold | in the code | adapted, as another quotes it | wold |
| `snow.ALL_SNOW` | degrees, ForClim's | -1.0 | adapted, as another quotes it | wold |
| `snow.ALL_RAIN` | degrees, ForClim's | 3.0 | adapted, as another quotes it | wold |
| `snow.MELT` | mm a day per degree, open ground, mean of 12 Finnish stations (Kuusisto 1980, as wold quotes it) | 3.51 | adapted, as another quotes it | wold |
| `snow.DENSITY` | kg per m3, five Scottish stations (Spencer 2016, as wold quotes it) | 120.0 | adapted, as another quotes it | wold |
| `bramble.LEAF` | share of a year's growth: 27 g a m2 of leaf in July against 40 to 52 grown, two better soils at Meathop; ours | 0.5 | adapted, as another quotes it | taylor1980, taylor2005 |
| `bramble.GUT` | as grass, assumed | 1.0 | assumed |  |
| `bramble.ELSE` | 0.16, 0.01 and 0.16 of its share of what stood in spring, summer and autumn, 1.7 in winter | 0.1 | adapted, as another quotes it | dumont2005 |
| `flock.EWE` | kg dry a day: 65 g per kg^0.75, between 60.5 and 70.0 of ewes on autumn pasture at two heights, from a summary; at 60 kg, assumed | 1.4 | assumed |  |
| `flock.LAMB` | kg dry a day: the same at 25 kg, assumed; milk not taken off | 0.73 | assumed |  |
| `flock.LAMBS` | months with lambs, May to September | in the code | assumed |  |
| `flock.DEAD_TOO` | dead grass beside live by month: none May to September, as it stands November to March; April and October assumed | in the code | adapted, read there | armstrong1997 |
| `flock.HERBAGE` | kg/ha of grass at which heather parts were read off a figure by eye | in the code | adapted, as another quotes it | milne1991, milnegrant1987 |
| `flock.HEATHER_PART` | part of heather in what sheep ate there | in the code | adapted, as another quotes it | milne1991, milnegrant1987 |
| `engine.TRIP_MAX` | days a trip lasts at most; the tracks' trips were counted so | 15 | assumed | norwaygps |
| `coarse.TYPICAL` | a unit: full is 20 | 20.0 | assumed |  |
| `coarse.FILL` | share of room at which a cell is worth half as much | 0.1 | fitted |  |
| `coarse.SLOW` | years that ground remembers its deer | 10.0 | fitted |  |
| `coarse.WIDE` | cells whose past crowding tells | 3 | fitted |  |
| `coarse.COST` | room that must be found before staying pays for the walk | 10.0 | fitted |  |
| `coarse.FROM` | km from which shifts fall away evenly | 2.0 | assumed |  |
| `coarse.BEYOND` | km, 3.1 million deer-years of the fine model | in the code | fitted |  |
| `coarse.AGEING` | log odds lost a year past nine, 440,000 deer-years of the fine model | 0.24 | fitted |  |
| `coarse.AT` | mean age of those deer | in the code | fitted |  |
| `coarse.TOP` | most calves a hind by class, thin herds of the fine model | in the code | fitted |  |
| `coarse.LEAVING` | low, working and high | in the code | adapted, read there | loe2009 |
| `species.TRIPS` | trips by name; high was set after the test look | in the code | measured, read there | norwaygps |
| `passing.ALIKE` | like deer a body is drawn from | 30 | assumed |  |
| `reluctance.RED_DEER` | metres of walking a ford or a swim is worth | in the code | assumed |  |
| `reluctance.RED_DEER_LIMITS` | depth, push, speed and cold | in the code | assumed |  |
| `reluctance.WATER` | the defaults of Water | in the code | measured, read there | norwaygps, n250 |
| `reluctance.FAST` | what fast water does to willingness | in the code | assumed |  |
| `standin.GROW` | share of the year's growth by month; the shape from the source, the numbers assumed | in the code | adapted, read there | holland2001 |
| `standin.LOSS` | set to live and dead mass by month, table 5.7 | in the code | adapted, read there | holland2001 |
| `standin.MIRE` | fig. 5.13 | in the code | adapted, read there | holland2001 |
| `standin.WORTH` | live and dead hill grass by month: May to November from nine diets of sheep and cattle, January to March as measured, April and December assumed | in the code | adapted, as another quotes it | grant1985, hodgson1991, eadie1968 |
| `standin.DIET` | worth of grass as hill sheep picked it: February, March and May to July from the text, straight lines between assumed | in the code | adapted, as another quotes it | wrightnafplio |
| `standin.DIGEST` | grass live and dead, and heather; browse is assumed | in the code | published, as another quotes it | eadie1968, milne1978, milne1974, holland2001 |
| `standin.AIR` | monthly means 1960 to 1985 | in the code | measured, read there | tiree |
| `standin.AIR_SD` | their spread | in the code | measured, read there | tiree |
| `standin.SHELTER` | share of cold kept off by ground | in the code | assumed |  |
| `standin.FLOOR_LOSS` | the loss follows from what is counted standing in October to November and February to March | in the code | adapted, as another quotes it | winterfloor |
| `standin.FLOOR_DEAD` | dead grass standing under trees: nobody weighed it; next to none by winter, assumed | 0.9 | assumed |  |
| `standin.HEATHER` | growth and loss of wealdplants.HEATHER, on the stand-in's heath | in the code | adapted, read there | macarthur2011 |
| `wealdplants.HEATHER` | measured mass; the loss follows from it; not credited | in the code | adapted, read there | macarthur2011 |
| `wealdplants.PLACES` | wetness and base status of the three grounds | in the code | assumed |  |
| `browse.REACH` | m, how high a red deer bites; range 1.6 to 2.0; leaders safe at about 2 m; seldom over 1.6 m by Renaud 2003 | 2.0 | published, as another quotes it | harmergill2000 |
| `browse.CROWN` | share of a small trees height that carries leaves; range 0.5 to 0.9 | 0.7 | assumed |  |
| `browse.DRY` | dry share of a broadleafs leaves; a needles is 0.45; range 0.35, needles 0.45; ForClim | 0.35 | published, as another quotes it | huber2019 |
| `browse.LEAF` | kg fresh on a stem of 1 cm in full light; range 0.025 in deep shade to 0.108; ForClim, broadleaves | 0.1084 | published, as another quotes it | huber2019 |
| `browse.LEAF_SIZE` | power of the diameter; range 1.4 pine, 1.7 broadleaves; ForClim | 1.7 | published, as another quotes it | huber2019 |
| `browse.TWIG` | the years new wood, kg per kg of leaf; range 0.15 to 0.6 | 0.3 | assumed |  |
| `browse.BITE` | share of the years shoots by weight that a mouth can get at; range 0.3 to 0.8 | 0.5 | assumed |  |
| `browse.KILL` | a year, stems that die when all their new shoots are bitten; range 0.03 to 0.15; oak, beech, ash; five years, in shade, by eye off fig. 1 | 0.05 | adapted, read there | harmergill2000 |
| `browse.SEEDLING_LEAF` | kg dry on a seedling of half a metre, new wood with it; range 0.003 to 0.03 | 0.01 | assumed |  |
| `browse.SEEDLING_POWER` | of height over 0.5 m; the one power that joins our seedling of half a metre to the leaf and new wood of a stem of 1 cm at 1.4 m (docs/predictions.md 143) | 1.5 | assumed |  |
| `browse.SEEDLING_YEARS` | from seed to 1.3 m where nothing bites; range 4 to 15 | 6.0 | assumed |  |
| `browse.SEEDLING_DEATH` | a year, over that time; range 0.02 to 0.25; the clipping trial lost 0.01 to 0.05 a year uncut; Creag Meagaidh 0 to 0.25 | 0.1 | assumed |  |
| `browse.HELD` | a rule for 1 km fitted to the mean of those of our own 18 bodies that kept half their deer or more, on five grounds, by the deer that stood, one day of biting a day. low, middle, high: the 10th, 50th and 90th place of bodies and of twig_mix 0.6 and 2.0 (docs/predictions.md 87) | in the code | fitted |  |
| `browse.PLENTY` | to our own fine herds with 0, 300 and 1,000 kg per ha of bramble on two boxes (docs/predictions.md 91) | 20.0 | fitted |  |
| `browse.STEPS` | steps of a sum; six do, past them nothing changes to one part in 1e11 | 8 | assumed |  |
| `browse.MOST` | the most a deer of ours eats in a year, 380 to 750 kg by body, from the fine model (docs/predictions.md 87) | 7.5 | fitted |  |
| `browse.POOR` | the grass round about on the grounds where the rule was too low, Rannoch 0.19 and the Ladder hills 0.15, and where it was not, 0.25 and more (docs/predictions.md 87) | in the code | fitted |  |
| `browse.FLOOR` | the most grass and herbs measured under beech to mixed woods, 137 g per m2 a year (docs/predictions.md 63) | 1370.0 | published, read there | molder2014 |
| `browse.SCOTTISH` | bites for the same plants on offer, birch 1. Birch, rowan, aspen, willow and oak from 15 birchwoods; ash and beech as birch by Harmer and Gill; elm, lime, hornbeam and hazel as birch, alder and the evergreens half, assumed | in the code | adapted, read there | kirkland2026, harmergill2000 |
| `browse.HAINICH` | the same, by a beech wood with roe for the most part, tied at aspen; what it lacks is taken from the other | in the code | adapted, read there | ohse2017 |

## Rules, and the numbers written inside them

| Rule | As | Numbers | Kind | From | Note | Where |
|---|---|---|---|---|---|---|
| chance keyed by animal and day | u = hash(seed, animal, day, use); normal chances by Box and Muller | 30 shift; 27 shift; 31 shift; 11 shift; 10723151780598845931 multiplier; 13787848793156543929 multiplier; 11400714819323198485 golden-ratio step; 15111065706836454659 step by day; 64 uses a day; 9.0072e+15 2 to the 53 | published |  | SplitMix64's finisher and the golden-ratio step, public domain; no result hangs on which hash is used | `engine._mix`, `engine.draw`, `engine._pair`, `passing.child`, `herd.Herd.digest` |
| uses of chance in a month | use k of draw(seed, animal, day, k) | 32 second place over water; 33 a day on heath; 40 death; 41 young home; 42 young home; 43 rut day; 44 rut day; 45 conceives; 46 day of leaving; 47 how far; 48 which way; 51 far leaver at water; 56 birth weight; 57 birth weight; 58 sex; 60 size and upkeep; 61 size and upkeep; 62 drowns; 64 leaves; 65 dies on the way; 66 how far; 67 which way; 7919 apart for water; 104729 apart for trips | assumed |  | names of draws, no more than labels | `engine.month`, `engine.built`, `engine._trip` |
| calendar | sun = cos(2 pi (day - 172) / 365) | 365 days in a year; 172 21 June; 30 days in a month; 30.4 days in a month; 1e-15 guard against rounding up; 1e+300 no place yet | published |  | years of 365 days; midsummer on 21 June | `engine.month`, `engine._trip`, `herd.day_of`, `herd.Herd.years`, `start.founders`, `edge.arrivals`, `passing.up` |
| size of an animal for life | lean top x exp(build z) |  | measured, read there | albon1983 | spread inferred from milk hinds' weights on four hills; not inherited, which is assumed. Off by default | `engine.built` |
| water on the way | widest water on the straight way; none if a way round on land is no longer than round_m | 15 place in the store of answers; 16 place in the store; 256 place in the store | measured, read there | norwaygps, n250 | the way the tracks' crossings were counted, so the willingness holds for it | `engine.over`, `engine.nearest`, `engine.width` |
| willingness to cross | min(1, at_200 (w / 200)^-fall x stags x season) | 200.0 m at which willingness is told | measured, read there | norwaygps, n250 | 131 build animals on lakes and fjords (docs/predictions.md 27, 28); the power beyond 1 km is the line drawn on; says nothing of fast water | `engine._willing` |
| trips | a trip starts at trips a year, of length trip_m u^(-1/trip_fall), and ends each day with chance 1/trip_days |  | measured, read there | norwaygps | 133 build animals; the shapes of the two curves are choices. Taken whatever the food | `engine._trip` |
| milk through the season | peak x (0.6 to 1 over 25 days, then exp(-(age - 25)/milk_fall)), nothing past milk_days; x fat / milk_fat, never under milk_least of it; x weight / 70, at most 1.2 | 0.6 share of the peak at birth; 0.4 the rest; 25 day of the peak; 70 kg at which milk is at the table's value; 1.2 most a heavy hind gives over that; 8.0 MJ a day a calf takes beyond upkeep | adapted, abstract only | arman1974 | peak and length from the abstract; the shape, the scaling with weight and its cap are assumed. The floor keeps a starved hind in milk | `engine._milk`, `engine.month` |
| choice of food | gut filled with the food of most energy a gut share first, each up to what can be bitten |  | assumed, read there | armstrong1997 | best food first; sheep models share feeding among plants by yield and area, on purpose | `engine._feed` |
| heather before grass runs short | share of heather by herbage: 0.60 at 250 kg/ha, 0.30 at 500, 0.10 at 800, 0.04 at 1000 | 250.0 kg/ha; 500 kg/ha; 800 kg/ha; 0.6 share; 0.3 share; 0.1 share; 0.04 share | adapted, as another quotes it | milne1991, milnegrant1987 | measured in sheep, read off a figure by eye; off by default | `engine._early` |
| browse in a mixed diet | ease = browse / (browse + twig_half); part of the diet at least mix x ease / (mix x ease + the rest, each by its worth beside browse) |  | fitted, read there | dzieciolowski1967 | one number to four seasons of one Polish study, on a guessed floor of 800 kg/ha; only where the ground names a browse food, so not on open Rum | `engine._browse` |
| growth and fat | spare energy to lean up to grow (top - lean), the rest to fat; missing energy from fat, and from lean by exp(-fat share / burn) | 0.65 growth at the equinox; 0.35 more at midsummer and less at midwinter; 0.7 years at which a calf stops giving growth its full share | assumed |  | every literal here was written with the first engine and no source was noted. lean_* and grow are fitted (constants) | `engine._lay` |
| shared banks | cells joined by dry land are one ground |  | assumed |  | a hind needs a stag on her own ground | `engine.banks` |
| what fills the gut | g a gut share = gut worth x (digestible / 0.45)^gut_quality; g organic = 0.93 g dry | 0.45 digestible share at which gut is told; 0.93 organic matter in a g of dry matter | adapted, read there | milne1978 | 0.45 is the food at which `gut` is told. 0.93, organic in dry matter, was written without a source | `engine.month` |
| scaling by weight | upkeep, gut and bite by weight^0.75; cold by weight^0.5 | 0.75 power; 0.25 1 less the power; 74.0 kg at which gut_size is nothing | published, abstract only | semiadi1996 | the usual power of metabolic weight; the square root for cold is surface over depth of coat, assumed | `engine.month` |
| gut of the young, the old and the pregnant | calf grazes from day 20, in full from day 150; pregnancy from day 130 to 210; worn teeth never under 0.2 | 150 day a calf grazes in full; 20 day a calf begins; 130 days between, and the day pregnancy begins to tell; 80 days it takes to tell in full; 0.2 least share of intake with worn teeth | adapted, as another quotes it | webster2000, asher2000, mulley2003 | hinds' intake rises between weeks 18 and 30; the calf's days and the floor for old teeth are assumed | `engine.month` |
| places to feed | of `looks` places round home, normal with 95 in 100 within the range, the best for energy less cold and walk, with an error; then a second if it pays | 2.4477 standard deviations that hold 95 in 100 of a round normal; 730 days a yearling keeps to its mother at water | assumed, as another quotes it | lowe1966, mitchell1977 | only the range has a source. All hinds choose from one table of ground, none ranks above another | `engine.month` |
| death | hunger / (1 + exp((fat share - lost_lean max(0, spare_lean - lean/best) - hunger_at) / hunger_w)); 1 below least_lean of its best lean | 50.0 guard against overflow; 30 days of newborn loss; 334 1 December; 120 30 April | assumed |  | the shape, lost_lean and least_lean were written with the first engine and no source was noted; hunger_* are fitted (constants) | `engine.month` |
| conception | on her own day of the rut, 1 / (1 + exp(-x)), by weight and fat, or by weight and crowding (breed) | 430 days old at least | adapted, read there | albon1983, mitchell1977 | the default is fitted by eye, the other is measured; a hind must be 430 days old, assumed, so she can first calve at two | `engine.month` |
| birth | birth_kg x (birth_least + (1 - birth_least) min(1, fat/0.04)) x (1 + 0.08 z), 0.97 lean and 0.03 fat, cut to what the womb holds | 0.04 fat share at which it is whole; 0.08 spread between calves; 2.5 limit of that spread; 0.97 lean; 0.03 fat | assumed |  | written with the first engine; no source was noted | `engine.month` |
| leaving home | once at some 26 months; stags log odds far_m + far_fall x index, index 0.1 on empty ground and 0.9 on full; length far_near + falling-away; best of four bearings that is land | 0.1 index on empty ground; 0.8 more on full ground | adapted, read there | loe2009 | shares and stags' lengths from the paper, a hunted herd that never filled; the falling-away, the four bearings and the hinds' length are choices (docs/predictions.md 62) | `engine.month`, `coarse.step`, `coarse.Leaving.flat` |
| what pulls homes, 1 km | next door by distance^-5 x w/(w + here + COST); by trips by distance^-3.6 x (w - here)/(w + here + COST) | 5.0 fall next door; 3.6 fall of trips | fitted |  | 3.6 follows from the trips' 1.6 (r^-1.6 beyond r, over a ring, and a pull by the distance); 5 and the form were chosen for the fine model's shifts | `coarse.pulls` |
| crowding and wear, 1 km | TYPICAL x deer / room in the nine cells, land counted as at least 4 of 9; wear the same over SLOW years and WIDE cells | 9 cells | fitted |  | chosen on the fine model's building runs | `coarse.around`, `coarse.crowding`, `coarse.wear` |
| water on the way, 1 km | as in the fine model, on the 100 m shore map | 8 length of the queue over the window's cells | measured, read there | norwaygps, n250 | at most 1,582 of its 7,688 queue places were used in a million coastal moves | `coarse.water` |
| a year of a deer, 1 km | log odds of living and calving by class, log(1 + crowding), log(1 + wear) and the year; death, calf, shift, water, in that order | 6 place in a table; 7 place in a table; 8 place in a table; 9 years at which a deer is old; 11 place in a table; 11400714819323198485 as engine.draw; 1e+30 no place yet | fitted |  | rates by scripts/coarse_fit.py from five draws of the fine model on one hill's weather (Tiree 1960 to 1985). No cold, snow or browsing of its own | `coarse.step`, `passing.up` |
| shared years | a year is a chance mix of recorded years, so places go together as in the record; it picks a year of the fine model from the worst up | 4611686018427387902 a name no deer has; 4611686018427387903 a name no deer has | measured, read there | hadukgrid | growing-season rain stands for a deer's year, assumed (docs/predictions.md 60, 61) | `coarse.rank`, `coarse.spread`, `coarse.Sharing.__init__`, `coarse.Sharing.year`, `coarse.Coarse.luck` |
| one year, 1 km | deer in a cell of late years move 1/SLOW of the way to this year's | 11 cells within which a trip counts; 12 places in a table | fitted |  | defaults mate 2 cells and reach 11 km are choices | `coarse.Coarse.__init__`, `coarse.Coarse.step` |
| passing up and down | body of one of the thirty nearest in crowding, wear and 0.2 x age | 0.2 weight of a year of age against a unit of log crowding | assumed |  | tested on herds passed and left alone (docs/predictions.md 60). A thin herd comes back in usual condition | `passing.down`, `passing.told`, `passing.mothers`, `passing.bodies`, `passing.stand`, `passing.up` |
| largest cell | cells of 500 m at most | 500 m | assumed |  | a hind's range is about 1,100 m in radius | `herd.Land.__post_init__` |
| founders | ages by a falling chance of 0.16 a year, 14 at most; weights by age | 0.16 share leaving each age; 14 oldest; 0.55 hinds; 0.08 fat share; 51 kg; 67 kg; 72 kg; 76 kg; 54 kg; 70 kg; 95 kg; 105 kg; 117 kg; 6 years at which stags are full weight | adapted, read there | mitchell1977 | weights from table 8, carcase over 0.7; ages, share of hinds and fat are assumed. The start is gone after some decades | `start.founders` |
| stags from beyond an open edge | as many come in as go out from land like this | 0.06 two-year stags in a herd; 61 half the spread of leaving days and more; 67.0 kg; 0.08 fat share | assumed |  | used by one round of crash tests only | `edge.arrivals` |
| tolerances by name | low, working or high value of a table |  | assumed |  | the tables carry their own tags | `reluctance.Reluctance.at`, `reluctance.Limit.allows`, `reluctance.Water.month` |
| fast water | 1 / (1 + (push / half)^tail); drowning by push squared |  | assumed |  | no track or paper found says how red deer meet fast rivers | `reluctance.Fast.chance`, `reluctance.Fast.drowned` |
| thickness of a food for a bite | mass per ha of cell over the share of the cell it stands on; on several grounds, share = (sum of masses) squared / sum of (mass squared / share of ground) | 1e-30 guard; 1e-06 least share; 1e-09 guard | assumed |  | a deer stands in the patch it eats from; off unless Supply.thick is 1 | `standin.spread`, `standin.Square._over`, `wealdplants.thick` |
| stand-in's ground | smoothed chance cut into grassland, wet ground, heath and wood | 50 m of its finest map; 500 m over which ground is alike; 300 m over which woods are alike | assumed |  | a made-up place | `standin.smooth`, `standin.Square.__init__` |
| stand-in's grass | growth x light caught (1 - exp(-0.6 leaf)) over that of ungrazed grass; age in degree-days | 0.6 light caught by a layer of leaf; 72 months until ungrazed grass is steady | adapted, as another quotes it | jouven2006 | from the public code of another's version | `standin.Square._loss`, `standin.Square._open_loss`, `standin.Square._floor`, `standin.Square._ungrazed`, `standin.Square._growth`, `standin.Square._older` |
| stand-in's uneven places | growth x exp(patch z - patch^2 / 2), z smooth over 500 m | 500 m, how far a rich place reaches | assumed |  | False | `standin.Square.rich` |
| stand-in's weather | growth x exp(vary z); with real weather, warmth over 4 degrees gives its part | 9 September | adapted, as another quotes it | tiree, tiley1986, holland2008 | 4 degrees is the usual base for grass, no source noted | `standin.Square.year`, `standin.Square.air`, `standin.Square.much` |
| stand-in's food | digestible less with age of leaf; gut room 1, 1, 0.75 and 0.9 of grass, dead, heather and browse | 0.95 most lost in a month; 0.15 least digestible; 0.85 most digestible; 0.75 gut room of heather; 0.9 gut room of browse | assumed, read there | milne1978 | only the table of digestibility has sources; gut room and bounds were written without one | `standin.Square.food`, `standin.Square.standing` |
| stand-in food on other ground | open ground x (1 - crowns) and woodland floor x crowns, each with the growth of its kind; browse as given | 72 months until ungrazed grass is steady | assumed |  | the stand-in's own food, moved to a place given from outside; open grass under light crowns is taken as a wood's | `pasture.Pasture.__init__`, `pasture.Pasture.lay`, `pasture.Pasture._ungrazed`, `pasture.Pasture.air`, `pasture.Pasture.food` |
| weald's plants as food | weald's ground layer by month; digestible as weald says | 30 years weald's plants grow first; 2000.0 mm of rain; 1e-30 guard; 0.95 most lost in a month; 0.45 digestible where weald has none standing; 0.48 the same for bramble; 0.3 digestible dead where none stands; 0.15 least digestible; 0.85 most digestible; 0.75 gut room of heather | adapted, read there | weald | weald e6bec75; the stand-in's woods count as heath | `wealdplants.WealdPlants.__init__`, `wealdplants.WealdPlants.standing`, `wealdplants.WealdPlants.food` |
| a real place, its trees, plants and herd lived together | each January the trees tell shade, shelter and browse on offer; twelve months of plants and deer; each December the trees live the year with the share bitten of each kind | 300.0 least reach of seed in m; 1.5 the same in cells; 72 months until ungrazed twig is steady; 0.9 gut room of twig; 14 place in the draw of snow; 1e-12 guard; 1e-09 guard; 100.0 cm in a m; 10000.0 m2 in a ha | adapted, read there | weald | palimpsest's joining of deer, plants and trees, written again here; water and weather are the place's mean of about ten years under its own trees, and years differ by wights' own spreads alone | `arena.Ground.__init__`, `arena.Ground.static`, `arena.Ground.forcing`, `arena.Ground.accept`, `arena.Wood.__init__`, `arena.Wood.live`, `arena.Wood._run`, `arena.Wood._stems`, `arena.Wood.young`, `arena.Wood.seedlings`, `arena.Wood.seen`, `arena.Wood.ground_share`, `arena.Wood.marked`, `arena.Wood.mark`, `arena.Arena._by_height`, `arena.Wood.shade`, `arena.Wood.basal`, `arena.Plants.__init__`, `arena.Plants.lay`, `arena.Plants.settled`, `arena.Plants.air`, `arena.Plants.much`, `arena.Plants.bar_bracken`, `arena.Plants.freeze_bracken`, `arena.Plants._month`, `arena.Plants.standing`, `arena.Plants.food`, `arena.Arena.__init__`, `arena.Arena.greet`, `arena.Arena.part`, `arena.Arena.month`, `arena.Arena.year` |
| the arena's trees one by one | each kind of ground of a cell is one patch that speaks for all of it; stems of a size class over what the patch speaks for, whole trees by chance; every reading is times that share | 0.1 spread of growth between trees as weald benches it; 32 bits of the seed; 20261226 place in the draw | adapted, read there | weald | palimpsest's tools/rannoch/singles.py written again here for the arena; young trees enter by the seed landed at weald's low or high count, whose years and turf are inside the count | `singles.Singles.__init__`, `singles.Singles._set_down`, `singles.Singles._run`, `singles.Singles._tell`, `singles.Singles._now`, `singles.Singles.seedlings`, `singles.Singles.ground_share`, `singles.Singles._speaks`, `singles.Singles.marked`, `singles.Singles.mark`, `singles.Singles.young`, `singles.Singles.shade`, `singles.Singles.basal` |
| cold by place | the cold rule of the herd, told of the air of each cell in turn: half the day's cost at each of the two places | 0.75 weight's power, as the herd's; 0.25 weight's power, as the herd's | assumed |  | with one air for the land it is the old rule to the bit | `engine._cold` |
| two homes a deer | on the first of November and of May each deer takes up its other home, no further than APART from the last; the young under two their mother's; each home drifts in its own half-year alone | 2 years a young deer still follows its mother's homes | assumed, read there | norwaygps | off unless a run calls it; how far apart is bounded by the build animals, how homes move is the one home's drift | `homes.TwoHomes.__init__`, `homes.TwoHomes.month` |
| snow on the ground by day | days drawn round the month's mean, 0.77 of one handed to the next; snow's share of rain falls from all at -1 degree to none at 3; melt 3.51 mm a day per degree over 0 | 31 days in the longest month; 1e-09 guard; 100 cm in a m | adapted, read there | wold | off by default; wold''s rule, which at 37 stations lies a third too many days and is right in depth on hills; no drifts, no crust, no shade of trees | `snow.days`, `snow.month` |
| bramble as a food | leaf = (leaf + LEAF x growth) (1 - share lost); live mass left = live - leaf eaten; December to April as readily as twig, or part = B / (B + G worth_grass / worth_bramble) of bramble B and live grass G | 0.95 most lost in a month; 1e-30 guard; 1.0 as in winter | adapted, as another quotes it | weald, dumont2005 | off by default; canes are never eaten; winter dung of wild red deer in Slovakia held 17 % of it, February to April (Smolko 2025) | `bramble.Thicket.standing`, `bramble.Thicket.bitten`, `bramble.Thicket.month`, `bramble.ready` |
| wolves by the pack | found = wants x D / (D + half), D deer per km2 of its ground; deer drawn from there one after another by age and thinness until that is eaten; risks of death over how well fed | 11 key of a draw; 12 key of a draw and months; 50 rounds to even the grounds; 1e+06 m2 in a km2; 2.0 reach past its ground in area; 100 ha in a km2 | assumed, as another quotes it | hebblewhite2013, smith2004, nowakmyslajek2016 | the form of the kill rate is adapted from elk, the rest assumed. Off unless called. Leavers fill empty ground, on the mainland a pair from outside does. No fear, no other prey, no scavengers, no people | `wolves.Wolves.__post_init__`, `wolves.Wolves._spring`, `wolves.Wolves.month`, `wolves.Wolves._hunt` |
| a herd held at a number | once a year, at the end of October, animals taken at random, each with the same chance, until the number stands | 15485863 apart for the taking; 100 ha in a km2 | assumed |  | a stand-in for wolves and hunters; real ones choose by age, sex and place | `held.hold`, `held._take`, `held._lot`, `held._left` |
| hinds and stags shot each to a number | stags before October and hinds before December, of a year and over, until the number of each stands; the next taken by lot, weight prime for a stag of 5 years or more, 1 for all others; a shot hind's calf of the year goes with chance calf_too | 3.0 times as likely a grown stag is taken; 1.0 chance that the calf goes too; 5 years at which a stag is grown | assumed |  | no bag by sex and age is held. Both numbers left, prime (1 to 10) and calf_too (0 to 1) are settings, to be set on real bags; no place, no choice by weight, no wounding, no fear of the gun | `held.shoot` |
| sheep as a flock of a given number | each month ewes x days x (EWE + lambs x LAMB) kg, off the ground before the deer choose; heather by HEATHER_PART at the grass standing, the rest live grass, with dead by DEAD_TOO; what one food lacks is sought in the others, down to species.leave | 100 ha in a km2; 1e-09 guard; 1.0 lambs for each ewe | assumed, as another quotes it | armstrong1997, milne1991, milnegrant1987 | off unless called. How many ewes, lambs and where are settings, assumed until counts by place and year are held; spread by live grass is assumed. No browse, no hunger or death, no feed bought, no dung, and deer do not shun them | `flock.graze` |
| food on small trees | BITE x (1 + TWIG) x leaf under REACH, leaf dry = DRY x LEAF x dbh^LEAF_SIZE, the crown even over the top CROWN of the height; seedlings add SEEDLING_LEAF each, or by height x (height / 0.5)^SEEDLING_POWER where weald grows them |  | adapted, as another quotes it | huber2019 | the leaves are ForClim's, as weald holds them, made on trees and not on saplings; the even crown, the mouth's share and the seedlings are assumed. No kg under 2 m was found for British trees | `browse.within`, `browse.offer`, `browse.seedlings_offer`, `browse.found` |
| who is bitten | share bitten = 1 - exp(-choice x pressure), pressure such that it adds up to what was eaten | 60.0 bisections, and the pressure past which nothing is left | assumed |  | the usual form of bites falling at random; what is eaten of browse in all comes from the herd | `browse.split` |
| what a held herd takes from 1 km2 | eaten = offer x (1 - exp(-q (1 + more x floor x crowns / 1000) x deer (grass + pull) / (grass round about + pull) / (offer + c))) |  | fitted |  | to our own fine herds, nothing measured outside; middle 13 to 20 % low on Breckland, 32 % low on Rannoch | `browse.taken`, `browse.known`, `browse.counted` |
| grass and its dead bitten as one stand | bite of the stand = bite x (all that stands - leave) / (full - leave); live part of what is eaten = sward x live / (sward x live + dead) |  | adapted, as another quotes it | grant1985, hodgson1991 | off by default; the form is the librarian's, on nine diets | `engine._sward`, `engine._ranked` |
| thin grass by measured curves | share of a full day = B / (B + half) for elk; (1 - exp(-0.00151 B)) (1 + 0.6 exp(-1.35 (0.00112 B)^2)) for sheep; B / 1577 for red deer; live and dead together no more than the whole stand gives | 0.00151 per kg/ha; 0.6 most added by longer grazing; 1.35 its fall; 0.00112 per kg/ha; 1577.0 kg/ha at which the line through 51 g at 701 kg reaches 115 g | published, as another quotes it | hudson1986, freer1997, heydon1993 | off by default; taken by the librarian, 25 December 2026 | `engine._bitten`, `engine._thin` |
| feeding under snow | speed against bare ground = out + (1 - out) / (1 + snow_slow x cm) / (1 + exp((cm - snow_dig) / snow_soft)); out = share of the plant above the snow, none for grass |  | adapted, as another quotes it | robinson2011 | off unless snow is given; slowing measured in elk, the end of pawing and the shrubs' height assumed; walking in snow costs nothing yet | `engine.under_snow` |
| a day on heath | heather in the gut = h x worth of heather / (h x worth of heather + g x worth of grass), at least 1 - g; h and g the shares of a gut that can be bitten; on heath_days x (1 - sun) / 2 of days |  | assumed |  | off by default; no liking for either beyond what a gut of it is worth | `engine._heath` |
| what bites do | growth lost = share bitten; killed = KILL x share; seedlings through = exp(-SEEDLING_DEATH x years more) x (1 - KILL x share)^years, years = SEEDLING_YEARS / (1 - share) | 0.98 most by which a seedling is held back in a year | adapted, read there | harmergill2000, kirkland2026, tanentzap2013 | seedlings with every new shoot cut hardly thickened and died 0.03 to 0.05 a year faster; straight lines between none and all are assumed, and so is the wait of a seedling held back | `browse.effect` |
