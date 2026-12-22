`rum_counts_building.csv`: deer in the North Block, read by script from fig. 1 of Coulson et al. 2004 (Ecology 85:411), good to about 3 animals. 1974 was read
by eye. Each cohort enters the figure the year after its birth, so these are taken to be animals of a year or older (assumed).

`rum_rates_building.csv`: birth rates and survival read by eye from fig. 4 of the same paper, good to about 0.02. Calf summer is birth to 1 October, calf winter is
1 October to 15 May. Emigration is the share leaving the study area in a year.

`sources.tsv`: addresses. `scripts/fetch.sh` fetches them into `raw/`, which is not in git. Some hold years after 1985: see `docs/rum-split.md` before opening any.
