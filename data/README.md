# Data in wights: origins, licences, credits

A new data file needs a line here: `tests/test_data_listed.py` fails without one.

wights' code is under Apache-2.0 (`LICENSE`). The data taken from others are not: each keeps its own licence, given here. Where a licence asks for a credit, the credit is the line in quotes. Licence pages were read on 27 December 2026.

## From others

| File | From | Licence | Credit |
|---|---|---|---|
| `data/tiree_monthly_1960_1985.csv` | Met Office, [historic station data](https://www.metoffice.gov.uk/research/climate/maps-and-data/historic-station-data), Tiree, 1960 to 1985 | Open Government Licence v3.0 | "Contains public sector information licensed under the Open Government Licence v3.0." © Crown copyright, Met Office |
| `data/norway/split.csv`, `data/norway/willing.csv` | Made from Bischof, R. et al. (2012) *Data from: A migratory northern ungulate in the pursuit of spring: jumping or surfing the green wave?* Dryad, https://doi.org/10.5061/dryad.3hr2c, also Zenodo 4993117. The first is the 294 deer's names and the part each was dealt to, with nothing of where they went; the second 1,000 draws of a fit to animals of the open parts | CC0 1.0 | none asked; please cite it |
| `data/snow_poland_1964_66.csv` | Daily snow depth at six stations, winters 1964/65 and 1965/66, worked over into months. Institute of Meteorology and Water Management, https://danepubliczne.imgw.pl | [IMGW-PIB's terms](https://danepubliczne.imgw.pl/pl/regulations): free to use, with both credits | "Źródłem pochodzenia danych jest Instytut Meteorologii i Gospodarki Wodnej – Państwowy Instytut Badawczy." "Dane Instytutu Meteorologii i Gospodarki Wodnej – Państwowego Instytutu Badawczego zostały przetworzone." (The source of the data is IMGW-PIB; its data have been processed.) |
| `data/base_flow.csv` | Worked out from [SEPA](https://timeseriesdoc.sepa.org.uk/)'s daily flows at 32 gauges | Open Government Licence v3.0 | "Contains SEPA data © Scottish Environment Protection Agency and database right 2026." |
| `data/basins_scotland.csv` | Means over the ground that drains to each gauge, as wold routes it: rain and cold from HadUK-Grid 1.3.2, rock and drift from BGS Geology 625K, lochs from HydroLAKES v1.0. No flow is in it. Gauges are named by their National River Flow Archive numbers, and nothing else is the archive's | Open Government Licence v3.0; HydroLAKES CC BY 4.0 | "Contains public sector information licensed under the Open Government Licence v3.0." Met Office; Hollis, D. et al. 2019, *Geoscience Data Journal* 6:151-159. "Contains British Geological Survey materials © UKRI 2026." Messager, M. L. et al. 2016, *Nature Communications* 7:13603. "Data from the UK National River Flow Archive." |
| `data/river_months.csv` | Depth, speed and flow of two rivers by month, from wold's network of rivers britain-280331b6: OS Terrain 50, OS Open Rivers, HadUK-Grid | Open Government Licence v3.0 | "Contains OS data © Crown copyright and database right 2026." Met Office, as above |
| `out/real/sheep.json` | Ewes and sheep per km2 of 10 km squares, worked out from the Scottish Government's June Agricultural Census 2023 and its map of agricultural parishes, by `scripts/sheep_density.py` | Open Government Licence v3.0 | "Contains public sector information licensed under the Open Government Licence v3.0." "Copyright Scottish Government, contains Ordnance Survey data © Crown copyright and database right 2026." |

## Numbers read out of papers

Facts, taken by us from a printed table or measured off a figure. No text, table or picture is copied. Please cite the papers.

| File | From |
|---|---|
| `data/rum_counts_building.csv`, `checks/data/rum_counts_building.csv` | Deer in Rum's North Block, 1974 to 1985: read by script off fig. 1 of Coulson, T. et al. 2004, *Ecology* 85:411-422, https://doi.org/10.1890/03-0009, good to about 3 animals; 1974 by eye. Each cohort enters the figure the year after its birth, so these are taken to be animals of a year or older (assumed) |
| `data/rum_rates_building.csv`, `checks/data/rum_rates_building.csv` | Birth rates and survival, by eye off fig. 4 of the same paper, good to about 0.02. Calf summer is birth to 1 October, calf winter 1 October to 15 May. Emigration is the share leaving the study area in a year |
| `data/rum_calving_1985paper.csv`, `checks/data/rum_calving_1985paper.csv` | Hinds, stags and calving of milk and yeld hinds in the North Block, 1971 to 1983, 12 km2: table 1 of Clutton-Brock, T. H., Major, M. & Guinness, F. E. 1985, *J. Anim. Ecol.* 54, https://doi.org/10.2307/4381. The exam for the breeding brake: never fitted to. Its hinds differ a little from `rum_counts_building.csv`, another count |
| `checks/data/mitchell1977_table9.csv` | Weights by class and season: table 9 of Mitchell, B., Staines, B. W. & Welch, D. 1977, *Ecology of red deer*, https://nora.nerc.ac.uk/id/eprint/5137/ |

The files of `checks/data/` that are also in `data/` are the same to the byte: checks read theirs, scripts the other. Rum from 1986 on is in no file here: see `docs/rum-split.md`.

## wights' own, under Apache-2.0

- **Rates of the 1 km deer**, fitted to the fine model's runs by `scripts/coarse_fit.py`: `data/coarse/`.
- **Made-up cases with answers, for a test:** `tests/browse_cases.npz`, by `scripts/browse_cases.py`.
- **Results of checks:** `checks/results/`.
- **Tables and a film of the sheep benches:** `out/hefts/`, `out/herding/`. The film is drawn from a run by `scripts/herding_film.py`.
- **Lists of sources and ranges:** `data/sources.tsv`, `docs/sources.tsv`, `docs/ranges.tsv`.
- **Commit ids from before the history was cleaned:** `docs/old-commits.txt`, old beside new.

## Fetched, never in git

`data/sources.tsv` holds addresses; `scripts/fetch.sh` fetches them into `data/raw/`. Some hold years after 1985: see `docs/rum-split.md` before opening any.

`norway` (CC0); `n250` (N250 Kartdata © Kartverket, CC BY 4.0); `sepa` (Open Government Licence); `deercount` (Deer Count, Deer Groups; contains NatureScot information licensed under the Open Government Licence v3.0; the test part in `deercount-kept-do-not-open` stays shut); `deergroup2020` (Scottish Government, Open Government Licence); every paper and thesis in `data/sources.tsv`, read here and not passed on.
National River Flow Archive flows are held only in wold's `data/raw/nrfa`: not to be passed on, and deleted or fetched anew by 17 January 2027.

`docs/sources.tsv` lists every source by author, title and what it is used for.
