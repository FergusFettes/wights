"""Things that must hold whatever the numbers are. Closed energy books, shared food and storage order follow the tests in Codex's sim (test_critter_guild, test_critter_vital)."""
from pathlib import Path

import numpy as np
import pytest

from wights import RED_DEER, Food, Herd, Land
from wights.engine import EATEN, draw
from wights.standin import Square, Supply
from wights.edge import arrivals
from wights.start import founders


def herd(n=150, side=3000.0, seed=0, size=100.0, month=5, species=RED_DEER, supply=Supply()):
    sq = Square(side, size, seed, supply)
    h = Herd(sq.land, sq.standing(month), seed, month, species)
    founders(h, n, seed)
    return sq, h


def live(sq, h, months):
    return [h.step(sq.food(h.month, h.standing)) for _ in range(months)]


def flat(n=2, food=0.0, size=100.0, digest=0.7, air=20.0):
    """The same single food on every cell, put back each month."""
    land = Land(size, np.zeros((n, n)), np.ones((n, n), bool))
    f = Food(("x",), np.zeros((n, n, 1)), np.zeros(1), np.array([-1]), np.array([digest]), np.ones(1), air)
    return land, f, np.full((n, n, 1), food)


def test_books_close_to_the_last_joule_and_milligram():
    sq, h = herd()
    body, food0 = h.body_joules(), h.stock.sum(0)
    out = live(sq, h, 30)
    book = h.books()
    eaten = book.pop("eaten")
    assert body + eaten == h.body_joules() + sum(book.values())
    grown, died, taken = h.food_book
    np.testing.assert_array_equal(food0 + grown - died - taken, h.stock.sum(0))
    np.testing.assert_allclose(sum(o.eaten.sum((0, 1)) for o in out), taken / 1e6)
    assert sum(o.births for o in out) > 0 and sum(len(o.deaths) for o in out) > 0


def test_head_count():
    sq, h = herd()
    n = h.n
    out = live(sq, h, 30)
    assert h.n == n + sum(o.births for o in out) - sum(len(o.deaths) for o in out)
    assert len(set(h.a["ident"])) == h.n


def test_same_seed_same_herd_and_another_seed_another():
    a, b, c = herd(), herd(), herd(seed=1)
    for x in (a, b, c):
        live(*x, 14)
    assert a[1].digest() == b[1].digest() != c[1].digest()


def test_storage_order_does_not_matter():
    a, b = herd(), herd()
    rng = np.random.default_rng(4)
    for _ in range(26):
        b[1].reorder(rng.permutation(b[1].n))
        live(*a, 1), live(*b, 1)
    assert a[1].digest() == b[1].digest()


def test_save_and_carry_on():
    sq, h = herd()
    live(sq, h, 7)
    saved = {k: np.array(v) for k, v in h.state().items()}
    g, sq2 = Herd(sq.land, sq.standing(5)), Square(3000.0)
    g.load(saved)
    sq2.load(sq.state())
    live(sq, h, 9), live(sq2, g, 9)
    assert h.digest() == g.digest()


def test_no_food_empties_the_island():
    land, f, stock = flat()
    h = Herd(land, stock, month=5)
    founders(h, 40)
    for _ in range(12):
        h.step(f)
    assert h.n == 0 and h.books()["eaten"] == 0


def test_plenty_grows_no_faster_than_biology():
    land, f, stock = flat(3, 1e6)
    h = Herd(land, stock, month=5)
    founders(h, 60)
    seen = {}
    for _ in range(96):
        h.put_stock(stock)
        h.step(f)
        seen.update({i: (d, b) for i, d, b in zip(h.a["ident"], h.a["dam"], h.a["born"]) if d >= 0})
    by_dam = {}
    for d, b in seen.values():
        by_dam.setdefault(d, []).append(b)
    assert min(np.diff(sorted(v)).min() for v in by_dam.values() if len(v) > 1) > 300  # one calf a year at most
    assert min(min(v) - seen[d][1] for d, v in by_dam.items() if d in seen) > 430 + 230  # none before two
    assert 60 * 1.1**8 < h.n < 60 * 1.4**8


def test_nobody_breeds_alone():
    land, f, stock = flat(3, 1e6)
    h = Herd(land, stock, month=5)
    h.add([0] * 20, 5 * 365, 80, 0.1, 150, 150)
    assert sum(h.step(f).births for _ in range(24)) == 0


def test_a_poor_cell_is_shared_alike():
    land, f, stock = flat(1, 60.0)
    h = Herd(land, stock, month=5, species=RED_DEER._replace(vary=0.0))
    h.add([1] * 6, 4 * 365, 90, 0.08, 50, 50)
    h.step(f)
    assert np.ptp(h.a["fat"]) <= 1 and h.stock.min() >= 0


def test_births_come_in_early_summer():
    sq, h = herd()
    when = np.zeros(12)
    for o in live(sq, h, 36):
        when[o.month % 12] += o.births
    assert when[4:7].sum() / when.sum() > 0.95 and when.argmax() in (4, 5)


@pytest.mark.parametrize("size", [100.0, 250.0])
def test_home_range_is_near_the_size_put_in(size):
    """Area holding 95% of days on even ground, against 400 and 800 ha."""
    n = int(8000 / size)
    land, f, stock = flat(n, 1e5, size)
    h = Herd(land, stock, month=5, species=RED_DEER._replace(drift=0.0))
    h.add([0, 1], 4 * 365, 90, 0.08, 4000, 4000)
    spots = [[], []]
    for _ in range(12):
        h.step(f)
    x, s = h.a["cell"], RED_DEER
    from wights import engine
    for who, r in ((0, s.range_f), (1, s.range_m)):
        for day in range(3000):
            a, b = engine._pair(engine.draw(1, who, day, 3), engine.draw(1, who, day, 4))
            spots[who].append(np.hypot(a, b) * r / 2.4477)
        assert np.quantile(spots[who], 0.95) == pytest.approx(r, rel=0.05)
    assert len(x) == 2


def test_grazed_grass_stays_young_and_dies_back_less():
    sq = Square(1000.0, 100.0, 0, Supply(cover=(1.0, 0.0, 0.0, 0.0)))
    a, b = sq.standing(4), sq.standing(4)
    other = Square(1000.0, 100.0, 0, Supply(cover=(1.0, 0.0, 0.0, 0.0)))
    grown = [0, 0]
    for m in range(4, 9):
        fa, fb = sq.food(m, a), other.food(m, b)
        for i, (s, f) in enumerate(((a, fa), (b, fb))):
            gone = f.loss * (s + f.growth)
            grown[i] += f.growth[..., 0].mean()
            s += f.growth - gone
        b[..., 0] = np.minimum(b[..., 0], 600)
    assert (fb.digest[..., 0] > fa.digest[..., 0]).all() and (fb.loss[..., 0] <= fa.loss[..., 0]).all()
    assert 0.5 * grown[0] < grown[1] < grown[0]


def test_ungrazed_ground_grows_what_was_measured():
    sq = Square(2000.0, supply=Supply(vary_growth=0.0))
    s, grown = sq.standing(0), 0
    for m in range(12):
        f = sq.food(m, s)
        s = (s + f.growth) * (1 - f.loss) + np.eye(4)[1] * ((s + f.growth) * f.loss)[..., :1]
        grown = grown + f.growth
    np.testing.assert_allclose(grown, sq.yearly, rtol=0.05)


def test_cold_follows_the_measured_loss():
    s = RED_DEER
    loss = lambda w, t: s.heat * (s.warm - t) * w**-0.25
    assert loss(60, 5) / 0.505 == pytest.approx(1.16, abs=0.02) and loss(60, 9) < 0.505  # Semiadi et al. 1996
    assert loss(35, 5) > loss(74, 5) > loss(120, 5)


def test_wide_cells_are_refused():
    with pytest.raises(ValueError, match="too wide"):
        Land(1000.0, np.zeros((2, 2)), np.ones((2, 2), bool))


def test_eaten_index():
    assert EATEN == 0


def test_heather_taken_early_follows_the_measured_share():
    n = 5
    for grass, seen in ((250, 0.60), (500, 0.30), (800, 0.10)):
        stock = np.zeros((n, n, 2))
        stock[:] = grass, 1300
        h = Herd(Land(100.0, np.zeros((n, n)), np.ones((n, n), bool)), stock, 0, 8, RED_DEER._replace(early=1.0))
        h.add([0] * 3, 6 * 365, 76, 0.1, 250.0, 250.0)
        zero = Food(("grass", "heather"), np.zeros((n, n, 2)), np.zeros(2), np.array([-1, -1]), np.array([0.63, 0.465]), np.array([1.0, 0.75]), 12.0, 1)
        eaten = h.step(zero).eaten.sum((0, 1))
        assert eaten[1] / eaten.sum() == pytest.approx(seen, abs=0.06)


def test_growth_between_years_has_the_measured_spread():
    sq = Square(1000.0)
    made = np.array([sq.much(y) for y in range(2000)])
    assert np.log(made).std() == pytest.approx(0.21, abs=0.01)
    t = np.loadtxt(Path(__file__).parents[1] / "data/tiree_monthly_1960_1985.csv", delimiter=",", skiprows=1)
    air = {(int(r[0]), int(r[1]) - 1): (r[2] + r[3]) / 2 for r in t}
    real = [np.log(Square(1000.0, seed=s, weather=air).much(y)) for s in range(60) for y in range(1960, 1986)]
    assert np.std(real) == pytest.approx(0.21, abs=0.02)  # the warmth is not counted twice


def test_open_edge_books_leavers_and_lets_stags_in():
    s = RED_DEER._replace(open=1.0)
    sq = Square(3000.0)
    h = Herd(sq.land, sq.standing(5), 0, 5, s)
    founders(h, 300)
    left = came = 0
    for _ in range(36):
        came += arrivals(h, 25)
        d = h.step(sq.food(h.month, h.standing)).deaths
        gone = d[d[:, 2] == 3]
        assert (gone[:, 5] == 1).all()
        left += len(gone)
    assert left > 0 and came > 0


def test_upkeep_differs_between_animals_only_when_asked():
    burnt = []
    for vary in (0.0, 0.06):
        land = Land(100.0, np.zeros((5, 5)), np.ones((5, 5), bool))
        h = Herd(land, np.zeros((5, 5, 1)), 0, 6, RED_DEER._replace(vary=vary, hunger=0.0, accident_f=0.0))
        h.add([0] * 40, 6 * 365, 80, 0.2, 250.0, 250.0)
        h.step(Food(("grass",), np.zeros((5, 5, 1)), np.zeros(1), np.array([-1]), np.array([0.6]), np.array([1.0]), 15.0))
        burnt.append(h.a["fat"].std() / 1e6)
    assert burnt[1] > 3 * burnt[0]


def test_paths_as_straight_lines_change_nothing_and_a_wall_holds():
    from wights import Herd
    from wights.standin import Square
    from wights.start import founders

    def live(path, side=2000.0):
        sq = Square(side, 100.0, 1)
        sq.land.path = path
        if path is not None:
            sq.land.trips = np.zeros(path.shape, np.int64)
        h = Herd(sq.land, sq.standing(5), 1, 5)
        founders(h, 40, 1)
        for _ in range(14):
            h.step(sq.food(h.month, h.standing))
        return h

    y, x = np.divmod(np.arange(400), 20)
    line = np.hypot(100.0 * (x[:, None] - x), 100.0 * (y[:, None] - y))
    a, b = live(None), live(line)
    assert a.digest() == b.digest() and b.land.trips.sum() > 0
    walled = np.where((x[:, None] < 10) == (x < 10), line, np.inf)
    w = live(walled)
    assert w.land.trips[np.isinf(walled)].sum() == 0


def test_reluctance_table_is_whole_and_in_order():
    from wights.reluctance import GROUPS, RED_DEER, RED_DEER_LIMITS, TAGS

    for r in RED_DEER.values():
        assert r.low <= r.working <= r.high and r.per in ("crossing", "metre") and r.group in GROUPS and r.tag in TAGS and r.note
    for m in RED_DEER_LIMITS.values():
        assert m.tag in TAGS and m.note and (m.low >= m.working >= m.high if m.most else m.low <= m.working <= m.high)
    assert RED_DEER_LIMITS["swim_water"].allows(3, "low") and not RED_DEER_LIMITS["swim_water"].allows(3)


def test_water_is_as_wide_as_it_is_and_a_short_way_round_makes_it_nothing():
    from wights.engine import banks, over

    n = 80
    at = lambda r, q: r * n + q  # noqa: E731
    wet = np.zeros((n, n))
    wet[:, 40] = 30.0  # a river 30 m wide in cells of 100 m
    f = lambda w, a, b: over(w.ravel(), n, n, 100.0, a, b, 3000.0, banks(w.ravel(), n, n))  # noqa: E731
    assert f(wet, at(40, 35), at(40, 38)) == 0 and f(wet, at(40, 35), at(45, 45)) == 30
    lake = np.zeros((n, n))
    lake[:, 40:46] = 600.0
    assert f(lake, at(40, 38), at(40, 48)) == f(lake, at(40, 38), at(43, 48)) == 600
    lake[:35] = 0  # its shore is near: 5 cells up and 5 down
    assert f(lake, at(40, 38), at(40, 48)) == 0 and f(lake, at(70, 38), at(70, 48)) > 500
    slant = np.zeros((n, n))
    slant[np.arange(n), np.arange(n)] = 20.0
    assert all(f(slant, at(40 + k, 38), at(38, 40 + k)) == 20 for k in range(1, 6))


def _by_water(size, months=14, deer=80, side=2400.0, **water):
    """Deer on even ground with a river 60 m wide down the middle."""
    from wights import Herd
    from wights.reluctance import WATER
    from wights.standin import Square
    from wights.start import founders

    sq = Square(side, size, 1)
    n, mid = round(side / size), round(side / size) // 2
    sq.land.wet = np.zeros((n, n))
    sq.land.wet[:, mid] = 60.0
    sq.land.walkable[:, mid] = False
    sq.land.water = WATER._replace(months=(1.0,) * 12, **water)
    h = Herd(sq.land, sq.standing(5), 1, 5)
    founders(h, deer, 1)
    x = h.a["cell"] % n
    h.a["cell"] = np.where(x == mid, h.a["cell"] - 1, h.a["cell"])
    body, food0 = h.body_joules(), h.stock.sum(0)
    out = [h.step(sq.food(h.month, h.standing)) for _ in range(months)]
    return h, out, body, food0


def test_crossings_fall_with_reluctance_and_never_stop():
    n = [_by_water(100.0, at_200=a, drowned=0.0)[0].land.swims.sum() for a in (1.0, 0.1, 0.001)]
    assert n[0] > 4 * n[1] > 0 and n[1] > 20 * n[2] > 0


def test_drowned_deer_are_counted_and_the_books_still_close():
    from wights.engine import DROWNED

    h, out, body, food0 = _by_water(100.0, drowned=1.0)
    dead = np.concatenate([o.deaths for o in out])
    assert (dead[:, 2] == DROWNED).sum() > 0
    book = h.books()
    assert body + book.pop("eaten") == h.body_joules() + sum(book.values())


def test_crossings_do_not_depend_on_cell_size():
    fine, wide = (_by_water(s, months=8, drowned=0.0)[0].land.swims.sum() for s in (50.0, 100.0))
    assert fine == pytest.approx(wide, rel=0.2)


def test_trips_make_far_moves_and_none_without():
    from wights import Herd
    from wights.standin import Square
    from wights.start import founders

    def far(trips):
        sq = Square(9000.0, 300.0, 0)
        y, x = np.divmod(np.arange(900), 30)
        d = 300.0 * np.hypot(x[:, None] - x, y[:, None] - y)
        sq.land.path, sq.land.trips = d, np.zeros(d.shape, np.int64)
        h = Herd(sq.land, sq.standing(5), 1, 5, RED_DEER._replace(trips_f=trips, trips_m=trips))
        founders(h, 60, 1)
        h.step(sq.food(h.month, h.standing))
        return sq.land.trips[d > 4500].sum()

    assert far(0.0) == 0 < far(11.0)


def test_fast_water_never_shuts_and_is_ordered():
    from wights.reluctance import FAST

    for f in FAST.values():
        c = [f.chance(p) for p in (0.0, 0.5, 1.0, 5.0, 50.0)]
        assert c[0] == 1 and all(a > b > 0 for a, b in zip(c, c[1:], strict=False)) and f.chance(f.half) == 0.5
    assert FAST["low"].chance(2.0) > FAST["working"].chance(2.0) > FAST["high"].chance(2.0)


def test_nobody_crosses_at_no_chance_wherever_its_home_is():
    from wights import Herd
    from wights.reluctance import WATER
    from wights.standin import Square
    from wights.start import founders

    for home in (1000.0, 2550.0, 4000.0):  # on its own bank, over the water, on the far bank
        sq = Square(5000.0, 100.0, 1)
        sq.land.wet = np.zeros((50, 50))
        sq.land.wet[:, 25] = 40.0
        sq.land.walkable[:, 25] = False
        sq.land.water = WATER._replace(at_200=0.0, round_m=0.0)
        h = Herd(sq.land, sq.standing(5), 1, 5)
        founders(h, 150, 1)
        h.a["cell"] = (h.a["hy"] // 100).astype(int) * 50 + (h.a["hx"] % 2400 // 100).astype(int)
        h.a["hx"][:] = home
        for _ in range(12):
            h.step(sq.food(h.month, h.standing))
        assert sq.land.swims.sum() == 0 and (h.a["cell"] % 50 < 25).all(), home


def test_a_hind_over_the_water_from_every_stag_has_no_calf():
    from wights import Herd
    from wights.reluctance import WATER
    from wights.standin import Square
    from wights.start import founders

    born = {}
    for stags_too in (False, True):
        sq = Square(5000.0, 100.0, 1)
        sq.land.wet = np.zeros((50, 50))
        sq.land.wet[:, 25] = 40.0
        sq.land.walkable[:, 25] = False
        sq.land.water = WATER._replace(at_200=0.0, round_m=0.0)
        h = Herd(sq.land, sq.standing(5), 1, 5)
        founders(h, 150, 1)
        over = np.ones(h.n, bool) if stags_too else h.a["sex"] == 0
        h.a["hx"] = h.a["hx"] % 2300 + np.where(over, 2650, 0)
        h.a["cell"] = (h.a["hy"] // 100).astype(int) * 50 + (h.a["hx"] // 100).astype(int)
        h.a["conceived"][:], h.a["womb"][:] = -1, 0
        born[stags_too] = sum(h.step(sq.food(h.month, h.standing)).births for _ in range(16))
    assert born[False] == 0 and born[True] > 0, born


def test_the_short_cut_over_water_answers_as_the_full_search_does():
    from wights import engine
    from wights.reluctance import WATER
    from wights.standin import Square, smooth

    n, rng = 60, np.random.default_rng(0)
    sq = Square(6000.0, 100.0, 1)
    z = smooth(rng, n, 5)
    sq.land.wet = np.where(z > np.quantile(z, 0.9), 200.0, 0.0)
    dry = np.flatnonzero(sq.land.wet.ravel() == 0)
    a = rng.choice(dry, 20000)
    b = rng.choice(dry, 20000)
    close = a + rng.integers(-6, 7, 20000) * n + rng.integers(-6, 7, 20000)
    ok = (close >= 0) & (close < n * n)
    b[:15000] = np.where(ok & (sq.land.wet.ravel()[np.where(ok, close, 0)] == 0), close, b)[:15000]
    for round_m in (0.0, 1500.0):
        sq.land.water = WATER._replace(round_m=round_m)
        wet, met = sq.land.wet.ravel(), 0
        for _ in range(2):  # asked, then looked up
            for i, j in zip(a, b):
                w = engine.over(wet, n, n, 100.0, i, j, round_m, sq.land.seen()[3])
                assert engine.width(sq.land.seen(), wet, n, n, 100.0, i, j, round_m) == w
                met += w > 0
        assert met > 1000
    sq.land.wet = np.zeros((n, n))
    assert engine.width(sq.land.seen(), sq.land.wet.ravel(), n, n, 100.0, a[0], b[0], 0.0) == 0


def test_a_party_goes_over_the_water_whole_and_never_without_the_mother():
    from wights import RED_DEER, Herd
    from wights.reluctance import WATER
    from wights.standin import Square
    from wights.start import founders

    apart = {}
    for party in (0, 1, 2):
        sq = Square(5000.0, 100.0, 1)
        sq.land.wet = np.zeros((50, 50))
        sq.land.wet[:, 25] = 40.0
        sq.land.walkable[:, 25] = False
        sq.land.water = WATER._replace(at_200=0.02, fall=0.0, round_m=0.0, drowned=0.0)
        h = Herd(sq.land, sq.standing(5), 1, 5, RED_DEER._replace(party=party))
        founders(h, 150, 1)
        h.a["hx"] = h.a["hx"] % 2300
        h.a["cell"] = (h.a["hy"] // 100).astype(int) * 50 + (h.a["hx"] // 100).astype(int)
        split = both = 0
        for _ in range(48):
            h.step(sq.food(h.month, h.standing))
            at = dict(zip(h.a["ident"], h.a["cell"] % 50 > 25))
            young = (h.years < 1.9) & (h.years > 1) if party < 2 else (h.years > 1) & (h.a["sex"] == 0)
            for i in np.flatnonzero(young):
                if h.a["dam"][i] in at:
                    both += 1
                    split += at[h.a["dam"][i]] != at[h.a["ident"][i]]
        assert sq.land.swims.sum() > 50 and both > 50
        apart[party] = split / both
    assert max(apart[1], apart[2]) < 0.01 < 0.03 < apart[0], apart


def test_crowded_hinds_breed_less_by_the_named_rule():
    """Hinds of 70 kg without calves at 2 and at 13 deer per km2: Albon et al. 1983 give 0.80 and 0.54."""
    sq = Square(5000.0, 100.0, 0)
    for n, told in ((60, 0.80), (330, 0.54)):
        got = []
        for seed in range(8 if n < 100 else 3):
            h = Herd(sq.land, sq.standing(9), seed, 9, RED_DEER._replace(breed=1.0))
            founders(h, n, seed)
            kg = h.kg
            for k in ("lean", "fat", "frame"):
                h.a[k][:] = (h.a[k] * 70.0 / kg).astype(np.int64)
            h.step(sq.food(9, h.standing))
            h.step(sq.food(10, h.standing))
            got.append((h.a["conceived"][(h.a["sex"] == 0) & (h.years > 2)] >= 0).mean())
        assert abs(np.mean(got) - told) < 0.12, (n, got)


def test_animals_grow_to_their_own_size():
    """With build 0.08 the size drawn for life has mean near 1 and that spread; with 0 all are alike."""
    from wights.engine import built

    v = np.array([built(RED_DEER._replace(build=0.08), 5, i) for i in range(4000)])
    assert abs(v.mean() - 1) < 0.01 and abs(np.log(v).std() - 0.08) < 0.005
    assert built(RED_DEER, 5, 7) == 1.0


def test_all_herbage_counts_as_grass_when_heather_is_taken_early():
    """As much herbage in one green kind, in two, or half of it dead: Milne & Grant 1987 measured the whole of the pasture."""
    n, got = 10, []
    for dry, dead, wet in ((900.0, 0.0, 0.0), (450.0, 0.0, 450.0), (450.0, 450.0, 0.0)):
        stock = np.broadcast_to([dry, dead, 1500.0, wet], (n, n, 4)).copy()
        h = Herd(Land(100.0, np.zeros((n, n)), np.ones((n, n), bool)), stock, 0, 0, RED_DEER._replace(early=1.0))
        founders(h, 10, 0)
        food = Food(("grass", "dead", "heather", "wet"), np.zeros((n, n, 4)), np.zeros(4), np.array([1, -1, -1, 1]), np.array([0.63, 0.3, 0.465, 0.63]), np.array([1.0, 1.0, 0.75, 1.0]), 12.0, 2)
        e = h.step(food).eaten.sum((0, 1))
        got.append(e[2] / e.sum())
    assert np.ptp(got) < 0.06, got


def test_as_many_leave_for_good_as_were_marked_leaving():
    assert Square((3000.0, 9000.0), 100.0, 1).land.shape == (30, 90)
    sq, n = Square(3000.0, 100.0, 1), 6000
    for full, stags in ((1e9, 0.82), (1e-9, 0.33)):
        h = Herd(sq.land, sq.standing(5) * 1e3, 1, 5, RED_DEER._replace(far=1.0, far_full=full, far_dies=0.0, accident_f=0.0, accident_m=0.0, trips_f=0.0, trips_m=0.0))
        rng = np.random.default_rng(0)
        h.add(np.arange(n) % 2, 780, 70.0, 0.15, rng.uniform(0, 3000, n), rng.uniform(0, 3000, n))
        for _ in range(3):
            f = sq.food(h.month, h.standing)
            h.step(f)
        left = 1 - np.bincount(h.a["sex"][h.years > 2], minlength=2) / (n / 2)
        assert left[0] == pytest.approx(0.10, abs=0.02) and left[1] == pytest.approx(stags, abs=0.03)


def test_who_leaves_on_a_months_last_day_is_gone_or_drowned_the_next():
    """Every deer leaves on 31 July, the last day of its month."""
    n = 400
    for change in (dict(open=1.0, leave_m=1e7), dict(far=1.0, far_dies=1.0, far_f=1.0, far_m=50.0)):
        sq = Square(3000.0)
        h = Herd(sq.land, sq.standing(6) * 1e3, 1, 6, RED_DEER._replace(accident_m=0.0, trips_m=0.0, **change))
        rng = np.random.default_rng(0)
        h.add(np.ones(n, int), 600, 70.0, 0.15, rng.uniform(0, 3000, n), rng.uniform(0, 3000, n))
        late = np.array([int(60 * draw(1, int(i), 0, 46)) for i in h.a["ident"]])
        h.a["born"] = 211 - h.s.leave_day - late  # day 211 is 31 July
        gone = [h.step(sq.food(h.month, h.standing)).deaths for _ in range(2)]
        assert sum((d[:, 2] == 3).sum() for d in gone) == n
        assert h.n == 0


@pytest.mark.parametrize("willing", [None, 1.0, 1e-9])
def test_leavers_take_the_best_of_four_bearings_that_is_land_and_judge_water(willing):
    """As the 1 km form does: 2 km from the end of a strip 95 in 100 find room; a river 200 m wide 3 km out turns back all but the willing."""
    from wights.reluctance import WATER

    n, sq = 600, Square((2000.0, 60_000.0), 200.0, 1)
    if willing is not None:
        sq.land.wet = np.zeros(sq.land.shape)
        sq.land.wet[:, 25] = 200.0
        sq.land.walkable[:, 25] = False
        sq.land.water = WATER._replace(months=(1.0,) * 12, at_200=willing, drowned=0.0)
    h = Herd(sq.land, sq.standing(6) * 1e3, 1, 6, RED_DEER._replace(far=3.0, far_dies=0.0, far_f=1.0, far_m=50.0, accident_f=0.0, accident_m=0.0, trips_f=0.0, trips_m=0.0, range_f=100.0, range_m=100.0))
    h.add(np.arange(n) % 2, 600, 70.0, 0.15, 2100.0, 1100.0)
    h.a["born"] = 200 - h.s.leave_day - np.array([int(60 * draw(1, int(i), 0, 46)) for i in h.a["ident"]])
    for _ in range(2):
        h.step(sq.food(h.month, h.standing))
    assert h.n == n
    if willing != 1e-9:
        assert (h.a["hx"] != 2100).mean() == pytest.approx(0.95, abs=0.03)
    over = (h.a["hx"] > 5200).sum()
    assert over == 0 if willing == 1e-9 else over > 0.6 * n
