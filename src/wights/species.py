"""What a kind of animal is, as numbers. Sources and ranges are in docs/numbers.md."""

from typing import NamedTuple


class Species(NamedTuple):
    # upkeep and gut, per kg^0.75 of live weight a day
    keep_summer: float = 0.757  # MJ
    keep_winter: float = 0.50
    thrift: float = 0.375  # share of upkeep a deer with no fat does without
    thrift_fat: float = 0.06  # fat share from which it spends in full
    keep_least: float = 0.0  # MJ; no thinness takes upkeep under this
    gut: float = 59.0  # g organic matter of food with 0.45 digestible, mean over the year
    gut_swing: float = 13.0
    gut_quality: float = 0.58  # how much faster better food passes
    gut_size: float = 0.0  # power of weight, over 0.75
    young_gut: float = 1.36  # times that in the first year, back to one at two years
    bite: float = 107.0  # g organic matter that can be bitten off in a day where there is plenty
    one_day: int = 0  # 1: two feeding places in a day give half a day's biting each; 0: a whole day's each
    full: float = 920.0  # kg/ha of a food from which there is plenty
    leave: float = 20.0  # kg/ha that cannot be bitten off
    bramble: int = 0  # how leaf of bramble is taken where it is on offer: 0 not at all; 1 as twigs are; 2 beside live grass by how much there is of each, as three tame hinds did in one winter
    thin: int = 0  # what a day's biting gives on thin grass, as a share of `bite`: 0 the straight line from `leave` to `full`; 1 elk's eating rate; 2 sheep's, longer grazing counted; 3 a line from nothing through what red deer hinds ate on 701 kg/ha. 1 to 3 are of all the grass that stands, live and dead, and leave heather to the line
    half_live: float = 385.0  # kg/ha of green grass at which elk ate at half their most (thin=1)
    half_dead: float = 533.0  # the same for cured grass in autumn
    sward: float = 0.0  # live and dead grass are eaten together, bitten by all that stands, live this many times as readily as its weight; 0: each as if it stood alone
    sward_june: float = 0.0  # the same at midsummer, when live stands clear of dead; between the two by the sun. 0: as `sward` all year
    heath_days: float = 0.0  # with `sward`: share of midwinter days on which a deer goes to heath too and eats heather and grass each by its worth; none at midsummer
    twig_half: float = 5.0  # kg/ha of browse within reach at which half as much is bitten as where there is plenty
    twig_mix: float = 0.6  # weight of browse in a mixed diet, beside food of equal worth
    heath_mix: float = 0.0  # the same for heather; 0: only when better food runs out
    me: float = 15.7  # MJ per kg digested organic matter
    heat: float = 0.0576  # MJ a day per degree per kg^0.5 through the coat
    warm: float = 33.3  # degrees at which that loss is nothing
    hardy: float = 74.0  # kg; upkeep at this weight has the cold of a hill winter in it
    early: float = 0.0  # 1: takes heather before grass runs short, as sheep on a mosaic did (Milne & Grant 1987)
    vary: float = 0.06  # spread of upkeep between animals, for life: 0.04 to 0.08 in cattle
    build: float = 0.0  # spread of full grown lean weight between animals, for life, not inherited; 0.08 makes milk hinds differ as those shot on four hills (docs/predictions.md 54)
    open: float = 0.0  # 1: young stags may move off the land; 2: so may any hungry deer
    leave_fat: float = 0.04  # hungry, for that
    walk: float = 5.4e-6  # MJ per kg per m of distance from last place, there and about
    # body
    lean_j: float = 5.0  # MJ per kg lean, water and gut fill included
    fat_j: float = 39.3
    lean_eff: float = 0.2  # share of spare energy kept when laid down
    fat_eff: float = 0.5
    body_worth: float = 0.74  # MJ out of the body that spare a MJ of food
    adult_lean_f: float = 85.0  # kg, never short of food
    adult_lean_m: float = 135.0
    grow: float = 0.0045  # share of what is missing, a day
    snow_slow: float = 0.034  # feeding on the ground takes 1 + this x cm of snow as long: elk on grass, to 23 cm
    snow_dig: float = 32.5  # cm of snow at which half the pawing is given up, between red deer's 25 and elk's 40
    snow_soft: float = 3.75  # cm by which that falls away: a tenth left at 40
    shrub_tall: float = 25.0  # cm, heather and bilberry; what stands out of the snow is free
    grow_m: float = 1.0  # males' over that: they go on longer, to more
    lean_first: float = 0.95  # share of a calf's spare energy that goes to growth; less with age, and less towards winter from one year on
    fat_first: float = 0.08  # fat share below which an animal past its first year holds back growth
    lean_taper: float = 2.0
    lean_swing: float = 0.4  # at midwinter it is lower by twice this
    grown_f: float = 7.0  # years
    grown_m: float = 8.0
    fat_max: float = 0.22  # share of live weight at which appetite is gone
    teeth_age: float = 8.0
    teeth: float = 0.02  # share of intake lost a year after that
    # breeding
    rut_day: float = 285.0
    rut_sd: float = 9.0
    conceive_kg: float = 63.0  # live weight at even odds at the next line's fat
    conceive_kg_w: float = 4.0
    conceive_fat: float = 0.07
    conceive_fat_w: float = 0.02
    # Conception by Albon, Mitchell & Staines 1983: top / (1 + exp(-(live kg - at - crowd x deer per km2) / w)), a curve for hinds without a calf and one for hinds with.
    # Five hills of 1.6 to 34 deer per km2, table 3 and figs 4 and 5; carcase to live by 0.66 and 0.60, theirs. The milk curve is read off the figures. 0: the rule above; 1: theirs
    breed: float = 0.0
    yeld_at: float = 62.9
    yeld_crowd: float = 0.476
    yeld_w: float = 3.8
    yeld_top: float = 0.98
    milk_at: float = 62.6
    milk_crowd: float = 0.94
    milk_w: float = 6.7
    milk_top: float = 0.80
    crowd_m: float = 5000.0  # deer of a year and over are counted in squares of this side; the hills were 15 to 230 km2: assumed
    sire_age: float = 3.0
    gestation: int = 233
    womb_end: float = 3.4  # MJ a day at term, 5.0 in 117 kg hinds, by weight^0.75
    womb_size: float = 0.0  # power of her weight over 70 kg by which that rises: 0.75 is the source's, 0 charges every hind alike
    womb_rate: float = 0.0138  # so that it is a third of that at two thirds
    womb_kept: float = 0.18
    birth_kg: float = 6.5
    birth_least: float = 0.75  # share of that a hind with no fat gives
    milk_peak: float = 1.7  # kg a day
    milk_j: float = 6.0  # MJ per kg
    milk_fat: float = 0.09  # fat share below which a hind cuts her milk
    milk_least: float = 0.1  # share of the milk she gives however thin; 0: none when her fat is gone
    milk_eff: float = 0.62
    milk_days: int = 210
    milk_fall: float = 110.0  # days
    womb_gut: float = 0.35  # extra gut from day 210, growing from day 130
    milk_gut: float = 0.8  # extra gut at the peak
    party: int = 0  # who crosses water only with a living mother: 0 none, 1 yearlings, 2 daughters of any age too; assumed
    follow_days: int = 330
    # death, chance a day
    hunger: float = 0.04
    hunger_at: float = 0.0  # condition (fat share, less 0.4 of lean lost past the spare) at half that
    spare_lean: float = 0.8  # share of its best lean an animal can fall to unharmed
    hunger_w: float = 0.005
    lost_lean: float = 0.4  # weight of lean lost past the spare against fat
    least_lean: float = 0.55  # share of its best lean below which none lives
    refill: float = 0.6  # share of spare energy to lean while below its best lean
    refill_day: float = 0.01  # of its best lean regained in a day at most
    burn: float = 0.03  # fat share at which muscle gives a third of what is missing
    accident_f: float = 0.00006
    accident_m: float = 0.0001
    newborn: float = 0.0064  # over the first 30 days, what other summer deaths leave of Rum's 18 % of calves born 1971 to 1976
    frail: float = 0.0008  # first winter, December to April, what hunger leaves of Rum's 13 % of calves alive in autumn, the same years
    frail_at: float = 0.0  # hinds of a year and over per km2, in squares of crowd_m, at which that holds; it goes up and down with them. 0: the same at any number
    # rut of males
    rut_age: float = 5.0  # years, holding hinds
    rut_from: int = 268
    rut_to: int = 298
    rut_eat: float = 0.5
    rut_keep: float = 1.1
    # place
    range_f: float = 1128.0  # m, radius of 400 ha
    range_m: float = 1596.0  # 800 ha
    looks: int = 6  # places thought of each day
    fickle: float = 0.5  # MJ, spread of the error in judging a place
    trips_f: float = 6.4  # trips of 2 km or more a year, hinds, taken whatever the food: Norwegian build deer (docs/predictions.md 31); see TRIPS
    trips_m: float = 11.0  # stags
    trip_m: float = 2000.0  # m from home, the least
    trip_fall: float = 1.6  # chance of a trip beyond r falls as r to the power of minus this: middle 3.1 km, nine in ten within 8.4; measured 3.1 and 10.1 (hinds), 3.3 and 7.3 (stags)
    trip_most: float = 20_000.0  # m
    trip_days: float = 2.5  # mean length; measured middle 2, nine in ten 5
    drift: float = 0.002  # share of the way the centre moves to today's place
    settle: float = 200.0  # m, young home from the mother's
    leave_day: int = 790  # age of males at leaving
    leave_m: float = 3000.0  # mean distance
    # leaving for good, both sexes, at leave_day and in place of leave_m: 468 marked deer of Snillfjord, Norway (Loe and others 2009; docs/predictions.md 62)
    far: float = 0.0  # 0 off; past the edge 1: land not seen, gone if none of the four ways ends on the map; 2: comes in over the far side, as if all land round were like this land; 3: so north and south only, west and east a coast. As in the 1 km form, stays home if no way ends on land
    far_f: float = 0.10  # share of hinds
    far_m: float = 1.80  # log odds for stags at density 0 of theirs
    far_fall: float = -2.80  # and for each unit of it: 0.1 stands for empty ground, 0.9 for full
    far_full: float = 20.0  # deer of a year and over per km2 that count as full; set by the ground
    far_near: float = 8700.0  # m, the least that counts as leaving
    far_empty: float = 17_300.0  # m past that on the mean, from empty ground; no longest
    far_crowded: float = 28_300.0  # from full ground
    far_hinds: float = 1.0  # a hind's length past far_near over a stag's: none is printed; 0.06 is only just past
    far_dies: float = 0.05  # of leaving, a guess


RED_DEER = Species()
# Trips by name, for RED_DEER._replace(**TRIPS["off"]). Low and high are what single build animals did, a quarter and nine in ten of the way up;
# high was set after the test look, which gave 9.8 and 12.1. With `middle`, crossings of 500 m or more came out 1.7 to 1.8 times too many on the test animals.
TRIPS = {
    "off": {"trips_f": 0.0, "trips_m": 0.0},
    "low": {"trips_f": 1.3, "trips_m": 3.9},
    "middle": {"trips_f": 6.4, "trips_m": 11.0},
    "high": {"trips_f": 15.0, "trips_m": 18.7},
}
