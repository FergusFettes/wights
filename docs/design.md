# wights: design

Animals as individuals on a grid, living on food that somebody else grows. Red deer first. Nothing here knows about Britain, weald, wold or palimpsest.

## State of one animal

| | |
|---|---|
| Identity | id, mother, sex, day of birth |
| Body | lean and fat, in whole joules. Largest lean so far, which it can regain faster than it can grow |
| Breeding | day of conception, energy laid down in the womb, calf at foot |
| Place | centre of its home range in metres, today's cell |

Live weight = lean + fat (gut fill is inside lean). Food is counted in whole milligrams and energy in whole joules, so the books close exactly, not nearly.

## A day

1. Food grows and dies back.
2. Each animal picks today's place: the best of a few drawn from its home range and the one it stands on, by expected food less cost of cold and walking. If topping up at a second pays, it does. Calves go with their mothers.
3. Everyone asks for food at the same moment. The best food is eaten first, as far as it can be found, until the gut is full. If a cell is asked for too much, everyone there gets the same share.
4. Energy: keep, cold, walking, womb, milk. What is left becomes lean and fat. What is missing comes from fat, and from lean as fat runs out.
5. Deaths: accident, newborn loss, and hunger, whose daily chance rises smoothly as fat falls.
6. By date: rut and conception in October, births around 1 June, young stags leaving in their third summer.

Every choice uses the state at the start of its step, and every draw is a hash of seed, animal and day. So the order animals are stored in cannot matter.

## What each rule rests on

Every number, with its range, is in [evidence.md](evidence.md) and [numbers.md](numbers.md).

| Rule | Value | Source |
|---|---|---|
| Upkeep | 0.757 MJ/kg^0.75 a day in summer, 0.50 in winter, down to 0.625 of that in a deer with no fat | Haggarty et al. 1998; Simpson 1978; Coughenour |
| Cold | what a small body loses beyond a 74 kg hind's loss | Semiadi et al. 1996 |
| Biting | up to 107 g organic matter/kg^0.75 a day, in line with standing food to 920 kg/ha; the gut may hold less | elk, in Coughenour |
| Growing or fattening | calves grow first; past a year, growth waits for fat and slows towards winter | fitted to weights and fat by season |
| Gut limit | 38 to 46 g organic matter/kg^0.75 in midwinter on hill grass, 82 in July; 1.36 times that in calves, 1.8 at peak milk, 1.35 late in pregnancy | Milne 1978; Webster 2000; Drew and Asher, in Mulley 2003 |
| Energy in digested food | 15.7 MJ/kg | AFRC 1993, in Lwin et al. 2022 |
| Womb | 1.1 to 3.4 MJ a day over the last third, 233 days | Scott et al. 2011, scaled from 117 kg hinds |
| Milk | peak 1.7 kg a day for 210 days, 6.0 MJ/kg, cut when the hind is below 9% fat | Arman et al. 1974, abstract; the cut is fitted |
| Conception | rises with weight and fat | direction Mitchell et al. 1977; numbers fitted |
| Weights and fat to check against | by class and season | Mitchell et al. 1977, tables 8 and 9 |
| Old age | worn teeth cut intake from about 8 years, few pass 20 | Mitchell et al. 1977; slope assumed |
| Rut | stags of five and more eat half for 30 days; in life they lose 11 to 15% | same |
| Home range | hinds 400 ha, stags 800 ha on Rum | Lowe 1966, in Mitchell et al. 1977 |
| Hunger and death | daily chance rises smoothly as fat nears nothing, and with lean lost past a fifth | assumed shape, fitted on the Rum building part |
| Leaving | young stags move a few km | assumed, 1 to 10 km |

**Movement is put in, not predicted.** A home range of the right size is an input. What the model predicts is which part of it is used, and when.
Distances are in metres. The rule should hold where a cell is well under a hind's range (radius 1.1 km): 100 and 250 m, not 1 km.

## What comes in

**Kinds**, one row each: name, taxon or group, lowest and highest height in m, palatability. A sapling is a kind with a species and a height band, so grass and birch are handled alike.

| Field | Unit | Shape |
|---|---|---|
| `stock` | kg dry matter per ha of cell, belongs to the grower. Taken afresh at each exchange, with a working copy in between | cell, kind |
| `growth` | kg dry matter per ha of cell in the month | month, cell, kind |
| `loss` | share of the standing stock lost in the month | cell, kind |
| `into` | which kind the loss becomes, or none | kind |
| `digest` | digestible share of organic matter | cell, kind |
| `air` | degrees C as a deer feels it in the open, wind counted | month |
| `shelter` | share of the cold kept off, 0 to 1 | cell |
| `walkable` | yes or no | cell |

Green grass dying back becomes dead grass, which is still food but poor. That split matters most: in winter it is the green share that deer compete for.

## What goes out

- `eaten`: kg dry matter by month, cell and kind. For browse the kind gives species and height band, so `eaten / offered` is the share weald's `Runner.clear(area, taxa, heights)`
  or `est_scale` wants. Browsing does not kill a sapling by itself; that rule belongs to weald.
- `presence`: animal-days by month and cell, for dung, trampling and wolves.
- Animals: position, sex, age, weight, fat. Births and deaths with day, cell, age and cause, and the energy left in each body.

## Room for later

A species is a table of numbers, not code. Animals carry a group number, unused now, so a pack or a camp with a store can own things. A death is an event with
a cell, whoever causes it.

Time is whole months of fixed length, 365 days a year, month 0 in January. However a span is cut, the result is the same to the bit, and so is save, load and carry on.

## Not done, on purpose

Grazed grass stays younger, greener and dies back less, in the stand-in only; weald will take that over.

Stags do not travel to the rut. Hinds never lack a stag while one of three years or more stands on the same piece of ground, water parting the pieces. No disease, no salt or protein, no learning of new ground beyond a slow drift of the
home centre. Grazing does not change how grass grows next month; the supplier decides that from `eaten`.

## weald's plants as food (`wealdplants.py`, weald e6bec75)

`runner.ground_month(state, m, tas_m) -> state, table`: one month of its ground layer; deer graze; `set_ground` gives back what is left. Months 0 to 11 in order, then the tree year, which does not step the ground again. Tree floor light is a year behind; kinds arrive at m = 0; the trees' establishment factor is summed by month, so grazing helps seedlings the same year.
Dead heather and bracken are not eaten. `scripts/wealdground.py` is the older form, kept only for its old rounds. Growth differs between years as in the stand-in, through weald's `much`.

weald 3a3e412 takes browsing by class and species: stems killed, growth eaten, and the reach of the animal. wights does not send any yet, and stays on e6bec75.

## Asked for and refused

Hall et al. 2023 at oro.open.ac.uk/93412, and wiley.com: refused.
Mattiello et al. 2009 (spread of fat between deer) at air.unimi.it: refused. Ford & Wilson 1993 (grass on a hill in north-east Scotland by month), Clutton-Brock, Albon & Guinness 1982 and Mitchell, McCowan & Nicholson 1976: no open copy found.

## wold's national store, when deer first use it

Take gb-01851de. Its floodplains carry 2.2 flood days a year, where gb-d2f7cd1 carries 10: never compare runs across the two without setting that alike (wold, 23 December 2026).

## Shared with weald, wold and palimpsest

- The library takes fields and gives fields, and imports none of the others; palimpsest owns the loop and the clock. `wealdplants.py` alone knows weald: an adapter nothing else in the package imports, so wights runs without weald.
- Chance in the fine model is keyed by seed, animal, day and use (`engine.draw`). A coarse form keys it by seed, year, national cell and process, by the rule and test numbers weald writes, so that a tile or another order of work gives the same arrivals.
- Cells are on the national grid, in metres, row 0 north. The made-up squares here have no place on it.

## Counts and culls of today's deer: what is kept aside

Decided 24 December 2026, before any count by group was seen. Of every deer management group counted twice or more, the latest count is a test: a script takes it out of the table before anyone reads it, and it is asked once. Earlier counts may start a run. National totals of deer shot, by year, sex and calves, are for building. Shooting in groups goes with the counts: seasons after a group's last open count are kept aside with it.

Done the same day, by place, as the layer has no group names: `scripts/deer_counts_split.py 2018` keeps aside every count from the season 2018-2019 on, and in each 5 km square counted in two seasons or more its latest season before that too. The year was chosen from the number of counts a season, no number of deer seen. So a building count can miss some squares of its area: read it per square, never as a total for a glen. The kept part and the packages as fetched lie in `data/raw/deercount-kept-do-not-open`.

## What in the engine is red deer and not animal

A list, for the day a second kind is wanted. Most of `species.py` is a red deer's value of something every grazer has. What follows is in the form of the code, so that a new set of numbers would not change it.

| In `engine.py` | Red deer | Another animal |
|---|---|---|
| One calf a birth, one calf at foot | `calf` holds one row | roe have two, a wolf five or six: rows for a litter |
| Pregnant from mating to birth, cost rising by one exponent over `gestation` | 233 days | roe carry the egg asleep from August to January |
| One rut a year, each hind on one day; no second try | October | returns to heat, or no fixed season |
| Any stag of `sire_age` on the same bank will do | harem breeder at high number | pairs, packs, holders of ground |
| Stags fast and burn more in the rut | `rut_eat`, `rut_keep` | not in most |
| Young stags leave in their third summer, hinds stay by the mother; leaving for good at 26 months, fewer as it fills | from Norway | roe leave at one year, wolves at one to three, both sexes |
| A calf goes where its mother goes from birth to `follow_days` | 330 days, lying out not told apart | fawns lie hidden; pups stay at a den |
| Milk by one curve from birth, food from day 20, full gut at 150 | 210 days | other lengths, other weaning |
| Homes overlap, none is defended, no herd or rank | hinds on a hill | territory in roe bucks and wolves |
| Food is standing plants, bitten in line with what stands, gut-bound by digestibility | grazer and browser on grass | roe choose more finely; a wolf's food is another row of the table |
| Stags are led by the same rule as hinds, with a wider home and other growth | `range_m`, `grown_m`, `adult_lean_m` | near alike in roe |
| Cold bites only below a 74 kg body's loss | `hardy` | small bodies need their own |
| Swimming by width, depth, speed and cold | Norwegian red deer | nothing known here for others |
| Conception by weight and crowding | five Scottish hills (`breed`) | red deer only |
| Hunger, accident and newborn deaths; nobody eats a deer | | wolves need a kill, on both sides |

Not bound to red deer: the books of joules and milligrams, the keyed draws, sharing a cell's food, fat and lean as stores, walking and its cost, water and banks, months and stopping.
