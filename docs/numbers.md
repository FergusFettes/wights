# Red deer in numbers

Values in `src/wights/species.py`. **Measured**: read at the paper. **Secondhand**: read in a paper that quotes it. **Fitted**: moved by eye until thin herds matched weights by season (Mitchell et al. 1977, table 9)
and survival by class matched the Rum building part. **Assumed**: my guess, with a range. **Upkeep, gut, biting, energy in food, cold, milk and pregnancy appetite, growth cost and calf loss are in [evidence.md](evidence.md)**, which replaced this list's first values. Food amounts are in [food.md](food.md).

| Name | Value | Kind | Where from, or range |
|---|---|---|---|
| `gut`, `gut_swing`, `gut_quality` | 59, 13 g/kg^0.75, 0.58 | measured | Milne et al. 1978, tables 2 and 5: 38 to 46 in midwinter on hill grass, 82 in July on pellets |
| `walk` | 5.4 J/kg/m | assumed | 4 to 7, there and about |
| `lean_j`, `fat_j` | 5.0, 39.3 MJ/kg | assumed | lean 4 to 6 with water and gut fill; fat is the usual textbook figure |
| `lean_eff`, `fat_eff` | 0.2, 0.5 | sourced, assumed | evidence.md; 0.4 to 0.6 |
| `body_worth` | 0.74 | secondhand | fasting 0.40 against upkeep 0.539 (Simpson, in Mitchell 1977) |
| `adult_lean_f`, `adult_lean_m` | 85, 135 kg | assumed | 75 to 90, 115 to 150. The best-fed hill deer in Mitchell 1977, plus some |
| `grow`, `lean_first`, `lean_taper`, `lean_swing`, `fat_first`, `grown_f`, `grown_m` | 0.0045, 0.95, 2, 0.4, 0.08, 7, 8 | fitted | how spare energy is split between growing and fattening |
| `fat_max` | 0.22 | assumed | 0.18 to 0.28 |
| `teeth_age`, `teeth` | 8 years, 0.02 a year | fitted | 0.01 to 0.04. Worn teeth: Mitchell 1977 |
| `rut_day`, `rut_sd` | 12 October, 9 days | assumed | gives births round 1 June, as on Rum |
| `conceive_kg`, `_kg_w`, `conceive_fat`, `_fat_w` | 63, 4 kg; 0.07, 0.02 | fitted | direction and fertility by age: Mitchell 1977, table 10. Used while `breed` is 0, the default |
| `sire_age` | 3 years | assumed | 2 to 5 |
| `gestation` | 233 days | measured | Scott et al. 2011 |
| `womb_end`, `womb_rate` | 3.4 MJ a day, 0.0138 | measured, scaled | 1.7 to 5.0 MJ over the last third in 117 kg hinds (Scott et al. 2011), scaled by weight^0.75 |
| `womb_kept` | 0.18 | assumed | 0.13 to 0.25 |
| `birth_kg` | 6.5 kg | assumed | 6 to 7 |
| `milk_peak`, `milk_days`, `milk_fall` | 1.7 kg a day, 210, 110 days | measured, rounded | 1.4 to 2.0 at the peak for 190 to 280 days (Arman et al. 1974, abstract) |
| `milk_j`, `milk_eff` | 6.0 MJ/kg, 0.62 | secondhand, assumed | 0.55 to 0.70 |
| `milk_fat` | 0.09 | fitted | 0.05 to 0.10 |
| `follow_days` | 330 | assumed | 300 to 365 |
| `hunger`, `hunger_at`, `hunger_w`, `spare_lean` | 0.04 a day, 0, 0.005, 0.8 | fitted | 0.02 to 0.08; width 0.003 to 0.01; 0.75 to 0.85 |
| `accident_f`, `accident_m` | 2.2%, 3.6% a year | assumed | 1 to 4%, 2 to 6% |
| `newborn` | 11% in the first 30 days | fitted | 8 to 20% |
| `rut_age`, `rut_from`, `rut_to`, `rut_eat`, `rut_keep` | 5 years, 30 days, half the food, 1.1 | secondhand; the last assumed | stags lose 11 to 15% in the rut (Mitchell 1977) |
| `range_f`, `range_m` | 400, 800 ha | secondhand; hinds checked | Lowe 1966, in Mitchell 1977. Half of a hind's days fall within 361 to 500 m of her month's middle, those of tracked Norwegian hinds within 359 to 447 (predictions.md 53) |
| `looks`, `fickle`, `drift`, `settle` | 6, 0.5 MJ, 0.002, 200 m | assumed | 3 to 12, 0.2 to 1, 0 to 0.01, 0 to 500 m |
| `leave_day`, `leave_m` | 2.2 years, 3 km | assumed | 1 to 10 km |
| `vary` | 0.06 | measured, in cattle | 0.04 to 0.08 (van Es 1961) |
| `trips_f`, `trips_m` | 6.4, 11.0 trips of 2 km or more a year | measured | 133 tracked Norwegian deer set aside for building. `TRIPS` has off, low, middle and high; middle is the default and gives 1.7 to 1.8 times too many wide crossings on the test animals |
| `trip_fall`, `trip_days` | 1.6, 2.5 days | measured | the same deer: middle trip 3.1 km |

## Off by default

| Name | Value when on | Kind | What it did |
|---|---|---|---|
| `breed` = 1: `yeld_*`, `milk_*` | half of hinds without a calf conceive at 62.9 + 0.476 x deer per km2 kg live, of hinds with one at 62.6 + 0.94 x; at most 0.98 and 0.80 | measured; milk hinds read off figures by eye | Albon, Mitchell & Staines 1983. Hinds left after the worst winter 0.79, not 0.55; Rum 0.94. Milk hinds breed at about half the rate of Rum's North Block. 12 of 17 draws keep the growth mark, 17 without it (predictions.md 50) |
| `crowd_m` | 5 km | assumed | the side of the square in which deer are counted for it |
| `build` | 0.08 | inferred from the weights in the same paper | each animal its own full size for life. Milk hinds then differ in weight by 0.092, on four hills by 0.08 to 0.11. Prime hinds in the worst winter gain 0.012 (54) |
| `early` = 1 | share of heather by all herbage on the pasture | measured in sheep, read by eye | Milne & Grant 1987. Two runs with it are void, for the rule was given too little of the grass (56) |
| `HEATHER` in `wealdplants.py` | growth 1770 kg/ha a year, loss 0.034 a month | measured mass; the loss follows from the two | not credited: heather shades out grass on ground where it hardly grows, and deer fall from 17.7 to 3.5 per km2 (47) |
| `party` | 1, 2 | assumed | who crosses water only with the mother (43) |

Used together, `breed=1` and `build=0.08` are the working body for tests; the defaults wait until the crash in crowded winters is understood.
