# Red deer in numbers

Values in `src/wights/species.py`. **Measured**: read at the paper. **Secondhand**: read in a paper that quotes it. **Fitted**: moved by eye until thin herds matched weights by season (Mitchell et al. 1977, table 9)
and survival by class matched the Rum building part. **Assumed**: my guess, with a range. Food numbers are in [food.md](food.md) and were never moved.

| Name | Value | Kind | Where from, or range |
|---|---|---|---|
| `keep` | 0.47 MJ/kg^0.75 a day | fitted | 0.42 to 0.57. Penned hinds need 0.54 to 0.57 with a spread of 0.395 to 0.683 between animals (Simpson and Arman, in Mitchell 1977). Free deer should need more, not less, so this is too low and hides something, most likely food or intake set too poor |
| `keep_swing` | 0.35 | fitted | 0.10 to 0.43. Heart rate at the winter low is 60% under the summer peak (Arnold et al. 2004, abstract) |
| `gut`, `gut_swing`, `gut_quality` | 59, 13 g/kg^0.75, 0.58 | measured | Milne et al. 1978, tables 2 and 5: 38 to 46 in midwinter on hill grass, 82 in July on pellets |
| `gut_size` | 0.05 | fitted | 0 to 0.25. Gut goes with weight to the 0.9 to 1.1 (Van Soest, FAO chapter), but food also passes faster in the small |
| `me` | 15.7 MJ/kg | assumed | 15 to 16: about 19 MJ in a kg digested, 0.82 of it usable |
| `cold`, `cold_small` | 0.0005 MJ/kg^0.75 a degree at 74 kg, power 4 | **fitted, and no physics gives a power of 4** | cold 0.0003 to 0.001, power 3 to 5. It stands for everything that kills calves in winter |
| `walk` | 5.4 J/kg/m | assumed | 4 to 7, there and about |
| `lean_j`, `fat_j` | 5.0, 39.3 MJ/kg | assumed | lean 4 to 6 with water and gut fill; fat is the usual textbook figure |
| `lean_eff`, `fat_eff` | 0.3, 0.5 | fitted, assumed | 0.2 to 0.4, 0.4 to 0.6 |
| `body_worth` | 0.74 | secondhand | fasting 0.40 against upkeep 0.539 (Simpson, in Mitchell 1977) |
| `adult_lean_f`, `adult_lean_m` | 85, 135 kg | assumed | 75 to 90, 115 to 150. The best-fed hill deer in Mitchell 1977, plus some |
| `grow`, `lean_first`, `lean_taper`, `lean_swing`, `fat_first`, `grown_f`, `grown_m` | 0.0045, 0.95, 2, 0.4, 0.08, 7, 8 | fitted | how spare energy is split between growing and fattening |
| `fat_max` | 0.22 | assumed | 0.18 to 0.28 |
| `teeth_age`, `teeth` | 8 years, 0.02 a year | fitted | 0.01 to 0.04. Worn teeth: Mitchell 1977 |
| `rut_day`, `rut_sd` | 12 October, 9 days | assumed | gives births round 1 June, as on Rum |
| `conceive_kg`, `_kg_w`, `conceive_fat`, `_fat_w` | 63, 4 kg; 0.07, 0.02 | fitted | direction and fertility by age: Mitchell 1977, table 10 |
| `sire_age` | 3 years | assumed | 2 to 5 |
| `gestation` | 233 days | measured | Scott et al. 2011 |
| `womb_end`, `womb_rate` | 3.4 MJ a day, 0.0138 | measured, scaled | 1.7 to 5.0 MJ over the last third in 117 kg hinds (Scott et al. 2011), scaled by weight^0.75 |
| `womb_kept` | 0.18 | assumed | 0.13 to 0.25 |
| `birth_kg` | 6.5 kg | assumed | 6 to 7 |
| `milk_peak`, `milk_days`, `milk_fall` | 1.7 kg a day, 210, 110 days | measured, rounded | 1.4 to 2.0 at the peak for 190 to 280 days (Arman et al. 1974, abstract) |
| `milk_j`, `milk_eff` | 6.0 MJ/kg, 0.62 | secondhand, assumed | 0.55 to 0.70 |
| `milk_fat` | 0.09 | fitted | 0.05 to 0.10 |
| `milk_gut` | 0.9 | assumed | 0.4 to 1.0 |
| `follow_days` | 330 | assumed | 300 to 365 |
| `hunger`, `hunger_at`, `hunger_w`, `spare_lean` | 0.04 a day, 0, 0.005, 0.8 | fitted | 0.02 to 0.08; width 0.003 to 0.01; 0.75 to 0.85 |
| `accident_f`, `accident_m` | 2.2%, 3.6% a year | assumed | 1 to 4%, 2 to 6% |
| `newborn` | 11% in the first 30 days | fitted | 8 to 20% |
| `rut_age`, `rut_from`, `rut_to`, `rut_eat`, `rut_keep` | 5 years, 30 days, half the food, 1.1 | secondhand; the last assumed | stags lose 11 to 15% in the rut (Mitchell 1977) |
| `range_f`, `range_m` | 400, 800 ha | secondhand | Lowe 1966, in Mitchell 1977 |
| `looks`, `fickle`, `drift`, `settle` | 6, 0.5 MJ, 0.002, 200 m | assumed | 3 to 12, 0.2 to 1, 0 to 0.01, 0 to 500 m |
| `leave_day`, `leave_m` | 2.2 years, 3 km | assumed | 1 to 10 km |
