# wights

Animals as individuals on a grid, living on food that somebody else grows. So far red deer: sex, age, weight, fat, pregnancy, milk, birth and death, where each goes in a day, the long trips a few take, and whether they cross a river. It knows nothing of any real place.

```python
from wights import Herd
from wights.standin import Square
from wights.start import founders

ground = Square()                                # a made-up 10 km square with seasons
herd = Herd(ground.land, ground.standing(5), seed=0, month=5)
founders(herd, 300)
for _ in range(120):
    month = herd.step(ground.food(herd.month, herd.standing))   # month.eaten, month.presence, month.deaths, month.births
```

A grower of real plants takes the place of `Square`: it gives a `Food` each month, puts its own standing crop back with `herd.put_stock`, and reads `month.eaten`. `wights.wealdplants.WealdPlants` does this with the grass and heather of [weald](https://github.com/FergusFettes/weald), pinned at fdb8344:

```
uv run --with "weald @ git+https://github.com/FergusFettes/weald@fdb8344" python scripts/rum_weald.py 0 1
```

Why a deer went where it did: `herd.step(food, tell=ident).diary` has each day the places it thought of, what each scored or why it was dropped, and its energy in and out; `diary.on(3)` gives the fourth day in words and numbers. To ask afterwards, keep a copy of `herd.state()` from the start of a month and that month's food, and call `herd.retell(state, food, ident, land, after)`: `land` as it was that month if its paths, water or ground change, and `after` the `herd.digest()` taken right after the month, by which a month that comes out otherwise is refused. The herd does the same whether asked or not.

Numbers of the animal are fields of `Species`, changed by name: `RED_DEER._replace(breed=1.0, build=0.08, womb_size=0.75)`. What is unproven is off by default.

## Tests

```
uv run pytest
uv run --with "weald @ git+https://github.com/FergusFettes/weald@fdb8344" pytest tests/test_wealdplants.py
```

Without weald the second file is skipped.

`uv run wights cards` prints how the model stands on every check there should be: pass, fail, void, parked, or not yet written. Cards 2 and 3 read runs made by `checks/rum.py`, card 5 fine runs in `out/`; a check whose runs are wanting says so. `checks/results/` is only ever added to.

## Where things are

- **Results:** [predictions, written before each run, and what happened](docs/predictions.md), the failures with the rest. [The waiting rule](docs/waiting-rule.md): when a first breeding group stands over a river seldom crossed.
- **How it stands:** `uv run wights cards`; the checks are in [checks/](checks/cards.yaml)
- **Numbers:** [every value and rule, and what kind it is](docs/numbers.md), made by `uv run wights provenance` and held to the code by a test, [evidence and ranges](docs/evidence.md), [food of the stand-in](docs/food.md)
- **Sources:** [docs/sources.tsv](docs/sources.tsv), with what each is used for and whether it was read. Data and licences: [data/README.md](data/README.md)
- **Rules of testing:** [how the Rum record is split](docs/rum-split.md), [what the kept part will score](docs/kept-test.md). Rum from 1986 on is not opened.
- **Not being worked on:** [parked questions](docs/parked.md)
- **Before a release:** [what stands in the way](docs/release-blockers.md)
- [What the loop with trees needs](docs/loop.md)
- [Design](docs/design.md); [a field study that would settle the winter diet](docs/field-study.md)

Scripts say at the top how they are run. Their output goes to `out/`, which is not in git but for a few tables, nor are fetched papers and data in `data/raw/` (`scripts/fetch.sh`).

`scripts/` holds records of what was run, kept as they ran. Many need runs, maps or tables that are not in git, and name them by these variables:

| Variable | What it names | If not set |
|---|---|---|
| `WIGHTS_CACHE` | standing places, grown and settled (`docs/arena.md`) | `~/.cache/wights` |
| `WIGHTS_OUT` | where some scripts write | `out/` |
| `WEALD_GIT`, `WEALD` | where `scripts/*.sh` take weald from, and for `arena.sh` at which commit | the public weald, its pin |
| `WOLD_AT`, `PALIMPSEST_AT`, `WEALD_AT`, `SIM_AT` | checkouts of wold, palimpsest, weald, and a private forerunner | beside this one |
| `PALIMPSEST` | a copy of palimpsest at 13d1808, for `bramble_box.sh` | must be set |
| `REPORTS` | tables read off papers, not passed on | `reports/` |
| `WEALD_RUN`, `RUN50` | a weald run of Britain; a water run of the forerunner | must be set; `run50.zarr` |
| `SLOT` | a command put before each run that waits for its turn | none: runs start at once |
| `BOX_LOGIN` | a folder with `host`, `port` and `known_hosts` of a rented machine | must be set |

`scripts/box_*.sh` ran on that machine, under `/work`. weald's history was rewritten before it was opened: commits of weald named in old text are looked up in its [docs/old-commits.txt](https://github.com/FergusFettes/weald/blob/master/docs/old-commits.txt).

## Logging an experiment

The log is the git log. A commit that states, settles or withdraws an experiment ends with a block: `Experiment:` a name kept for good, `Verdict:` forecast, adopted, off, failed, open or withdrawn, `Finding:` one line with the number and what it is held against, and `Relies-on:` and `Replaces:` where there are any. Forecast and result are two commits. A paper read or a dataset drawn on is logged the same way in the commit that uses it: `Source:` first author and year, `Read:` full, part, abstract, secondhand, data or withdrawn, `Took:` what was got, with table or page, `Used-in:` and `Link:`; an experiment names it as `source:key`. A pushed commit is never edited: a correction is a new block, in an empty commit if need be.

## What it does not do well

Rum tests the body and the winter. It is an island without wolves, woods or much culling, so it is no target for how many deer a wood holds.

On weald's plants a crowded herd still loses too many grown hinds in its worst winters: on Rum, 1974 to 1985, the worst year took 6% of hinds, here 20% or more. No wolves, people, disease or harm from inbreeding.
