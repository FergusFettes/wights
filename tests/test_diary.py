"""One animal's days written down: the herd does the same, the energy closes, and the places tell why it went there."""

from dataclasses import replace

import numpy as np
import pytest

from wights import RED_DEER, Herd
from wights.diary import DAY, PLACE, SECOND, WHY
from wights.reluctance import WATER
from wights.standin import Square
from wights.start import founders

WORKING = RED_DEER._replace(breed=1.0, build=0.08, womb_size=0.75, twig_mix=0.6)
P, D = {k: i for i, k in enumerate(PLACE)}, {k: i for i, k in enumerate(DAY)}


def made(species=WORKING, river=False, seed=2):
    sq = Square(4000.0, 100.0, seed)
    if river:
        sq.land.wet = np.zeros((40, 40))
        sq.land.wet[:, 20] = 60.0
        sq.land.walkable[:, 20] = False
        sq.land.water = WATER._replace(at_200=0.1, fall=0.0, round_m=0.0)
    h = Herd(sq.land, sq.standing(5), seed, 5, species)
    founders(h, 80, seed)
    return sq, h


def lived(sq, h, months):
    for _ in range(months):
        h.step(sq.food(h.month, h.standing))


@pytest.mark.parametrize("species, river", [(WORKING, False), (WORKING._replace(party=1), True), (WORKING._replace(trips_f=60, trips_m=60), False),
                                            (WORKING._replace(one_day=1, sward=3, heath_days=1, keep_least=0.3), False)])  # fmt: skip
def test_every_day_adds_up_and_the_herd_does_the_same(species, river):
    (sq, h), (sq2, g) = made(species, river), made(species, river)
    seen, hows = set(), set()
    for t in range(16):
        ids = h.a["ident"][np.argsort(h.a["born"])]
        who = int(ids[-1 - t % 3] if t % 2 else ids[t % len(ids)])
        size = lambda x: {int(i): v for i, v in zip(x.a["ident"], x.a["lean"] + x.a["fat"])}  # noqa: E731, B023
        before = size(h)[who]
        o = h.step(sq.food(h.month, h.standing), tell=who)
        g.step(sq2.food(g.month, g.standing))
        days, places = o.diary.days, o.diary.places
        lives = ~np.isnan(days[:, 0])
        v = {k: days[lives, i] for k, i in D.items()}
        np.testing.assert_allclose(v["eaten"] + v["milk"] - v["upkeep"] - v["cold"] - v["walk"] - v["womb"] - v["suckling"] - v["lost"], v["body"], atol=1e-6)
        if who in size(h):
            assert lives.all() and (size(h)[who] - before) / 1e6 == pytest.approx(v["body"].sum(), abs=1e-4)
        for d in np.flatnonzero(lives):
            how, one, two = SECOND[int(days[d, D["how"]])], places[d, 0], places[d, 1]
            hows.add(how)
            if how == "went with its mother":
                assert days[d, D["mother"]] >= 0 and np.isnan(one).all() and np.isnan(two).all()
                continue
            seen |= {WHY[int(w)] for w in one[:-1, P["why"]]}
            assert np.isnan(one[-1]).all() and one[0, P["cell"]] == days[d, D["start"]]
            for r in (*one, *two):
                if r[P["why"]] == 0:
                    assert r[P["food"]] + r[P["cold"]] + r[P["walk"]] + r[P["luck"]] == pytest.approx(r[P["score"]], abs=1e-9)
            if how != "away on a trip":
                assert one[np.nanargmax(one[:, P["score"]]), P["cell"]] == days[d, D["first"]]
                if how != "best heather it thought of":
                    assert two[np.nanargmax(two[:, P["score"]]), P["cell"]] == days[d, D["second"]]
            assert o.diary.on(d)["how"] == how
    assert h.digest() == g.digest()
    np.testing.assert_array_equal(sq.land.swims, sq2.land.swims)
    assert {"stayed at the first", "topped up at a second"} <= hows and (species.one_day or "went with its mother" in hows)
    assert "off the map" in seen and (not river or {"water refused", "not walkable"} <= seen)
    assert not species.trips_f or "away on a trip" in hows
    assert not species.heath_days or "best heather it thought of" in hows


def test_a_month_lived_over_is_the_same_month():
    sq, h = made(river=True)
    lived(sq, h, 5)
    state, food, who = {k: np.array(v) for k, v in h.state().items()}, sq.food(h.month, h.standing), int(h.a["ident"][7])
    o = h.step(food, tell=who)
    lived(sq, h, 2)
    now, swims = h.digest(), sq.land.swims.copy()
    again = h.retell(state, food, who)
    for k in ("days", "places"):
        np.testing.assert_array_equal(getattr(again.diary, k), getattr(o.diary, k))
    np.testing.assert_array_equal(again.eaten, o.eaten)
    assert h.digest() == now and (sq.land.swims == swims).all()


def test_a_month_on_other_paths_is_refused_unless_its_own_land_is_given():
    sq, h = made()
    y, x = np.divmod(np.arange(1600), 40)
    straight = 100 * np.hypot(y[:, None] - y, x[:, None] - x)
    sq.land.path, sq.land.trips = straight, np.zeros((1600, 1600), np.int64)
    lived(sq, h, 3)
    state, food, who = {k: np.array(v) for k, v in h.state().items()}, sq.food(h.month, h.standing), int(h.a["ident"][7])
    then = replace(h.land)
    o = h.step(food, tell=who)
    after = h.digest()
    h.land.path = 3 * straight
    with pytest.raises(ValueError, match="not the month that was lived"):
        h.retell(state, food, who, after=after)
    trips = then.trips.copy()
    again = h.retell(state, food, who, land=then, after=after)
    np.testing.assert_array_equal(again.diary.days, o.diary.days)
    np.testing.assert_array_equal(again.diary.places, o.diary.places)
    assert (then.trips == trips).all()
