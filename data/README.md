`rum_counts_building.csv`: deer in the North Block, read by script from fig. 1 of Coulson et al. 2004 (Ecology 85:411), good to about 3 animals. 1974 was read
by eye. Each cohort enters the figure the year after its birth, so these are taken to be animals of a year or older (assumed).

`rum_rates_building.csv`: birth rates and survival read by eye from fig. 4 of the same paper, good to about 0.02. Calf summer is birth to 1 October, calf winter is
1 October to 15 May. Emigration is the share leaving the study area in a year.

`sources.tsv`: addresses. `scripts/fetch.sh` fetches them into `raw/`, which is not in git. Some hold years after 1985: see `docs/rum-split.md` before opening any.

## Licences

In git:

| File | From | Licence |
|---|---|---|
| `rum_counts_building.csv`, `rum_rates_building.csv` | numbers read off figures of Coulson et al. 2004, Ecology | none given for the figures; look at before a release |
| `tiree_monthly_1960_1985.csv` | Met Office historic station data, Tiree | Open Government Licence |
| `norway/split.csv`, `norway/willing.csv` | made from the GPS data of 294 red deer, Zenodo 4993117 | CC0 |
| `snow_poland_1964_66.csv` | daily snow depth at six stations, winters 1964/65 and 1965/66, Institute of Meteorology and Water Management (IMGW), danepubliczne.imgw.pl, worked over into months by the librarian | terms not looked up: look at before a release |
| `river_months.csv` | wold's river network britain-280331b6: OS Terrain 50, OS Open Rivers, HadUK-Grid | Open Government Licence |
| `base_flow.csv` | made from SEPA daily flows, 32 gauges. Contains SEPA data © Scottish Environment Protection Agency and database right 2026 | Open Government Licence |
| `basins_scotland.csv` | HadUK-Grid © Met Office; British Geological Survey 1:625,000 © UKRI; gauge places from the National River Flow Archive | Open Government Licence; for gauge places look at before a release |
| the same, column `loch` | HydroLAKES v1.0, Messager et al. 2016 | CC BY 4.0 |

Only in `raw/`, never in git: `norway` (Zenodo 4993117, CC0); `n250` (N250 Kartdata © Kartverket, CC BY 4.0); `sepa` (Open Government Licence); `deercount` (Deer Count, Deer Groups; contains NatureScot information licensed under the Open Government Licence v3.0; the test part in `deercount-kept-do-not-open` stays shut); `deergroup2020` (Scottish Government, Open Government Licence); every paper and thesis in `sources.tsv`, read here and not passed on.
National River Flow Archive flows are held only in wold's `data/raw/nrfa`: not to be passed on, and deleted or fetched anew by 17 January 2027.

`../docs/sources.tsv` lists every source by author, title and what it is used for.

`rum_calving_1985paper.csv`: hinds, stags and calving of milk and yeld hinds on Rum's North Block, 1971 to 1983, 12 km2; Clutton-Brock, Major & Guinness 1985, J. Anim. Ecol. 54, table 1, read from the scan. The exam for the breeding brake: never fitted to. Its hinds differ a little from `rum_counts_building.csv`, another count.
