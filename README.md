# wights

Animals as individuals on a grid, living on food that somebody else grows. So far red deer: sex, age, weight, fat, pregnancy, milk, birth and death. It knows nothing of any real place.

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

A grower of real plants takes the place of `Square`: it gives a `Food` each month, puts its own standing crop back with `herd.put_stock`, and reads `month.eaten`.

- [Design](docs/design.md), [evidence and ranges](docs/evidence.md), [numbers and sources](docs/numbers.md), [food](docs/food.md)
- [Predictions, written before each run, and what happened](docs/predictions.md)
- [A field study that would settle the winter diet](docs/field-study.md)
- [How the Rum record is split](docs/rum-split.md), [what the kept part will score](docs/kept-test.md)

```
uv run pytest
uv run python scripts/century.py century --years 100 --film
uv run python scripts/plot.py; uv run python scripts/film.py     # out/century.png, out/film.html
uv run python scripts/diet.py                                    # the diet tests
seq 0 3 | xargs -P 2 -n 1 uv run python scripts/joint.py         # 200 draws, 15 minutes on two cores
uv run python scripts/joint_report.py                            # the spread, out/spread.png
```
