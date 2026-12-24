import numpy as np
import pytest

from wights import browse


def test_reach_falls_smoothly_with_height():
    h = np.linspace(0.5, 12, 200)
    s = browse.within(h)
    assert s[0] == 1 and (np.diff(s) <= 0).all() and np.abs(np.diff(s)).max() < 0.06 and s[-1] == 0


def test_bites_add_up_and_follow_choice():
    offer, choice = np.array([[100.0, 40.0, 10.0], [0.0, 5.0, 5.0]]), np.array([1.0, 1.9, 0.4])
    b = browse.split([30.0, 4.0], offer, choice)
    assert np.allclose((b * offer).sum(-1), [30, 4], atol=1e-6)
    assert (b[:, 1] > b[:, 0]).all() and (b[:, 0] > b[:, 2]).all()
    x = -np.log1p(-b) / choice
    assert np.allclose(x, x[:, :1])


def test_nothing_eaten_nothing_bitten_and_all_eaten_all_bitten():
    offer, choice = np.array([100.0, 40.0]), np.array([1.0, 2.0])
    assert (browse.split(0.0, offer, choice) == 0).all()
    assert (browse.split(500.0, offer, choice) > 0.999).all()
    e = browse.effect(np.array([0.0, 0.5, 1.0]))
    assert e["est_scale"][0] == 1 and (np.diff(e["est_scale"]) < 0).all() and e["browsed"][2] == browse.KILL


def test_a_thicket_offers_more_than_a_tall_wood():
    thick = browse.offer(np.array([[8000.0]]), np.array([[1.3]]), np.array([[1.8]]))
    tall = browse.offer(np.array([[800.0]]), np.array([[20.0]]), np.array([[18.0]]))
    assert 150 < thick[0] < 500 and tall[0] == 0


def test_the_cases_given_out_still_hold():
    import sys
    from pathlib import Path

    root = Path(__file__).parents[1]
    sys.path.insert(0, str(root / "scripts"))
    from browse_cases import answers

    z = np.load(root / "tests/browse_cases.npz")
    got = answers({k[3:]: z[k] for k in z if k.startswith("in_")})
    for k, v in got.items():
        np.testing.assert_allclose(v, z[f"out_{k}"], rtol=1e-9, err_msg=k)
    assert (z["out_taken_low"][z["in_deer"] == 0] == 0).all()
    assert (z["out_taken_middle"] <= z["out_offer"].sum(-1)).all()


def test_water_in_a_square_changes_nothing_on_its_land():
    """Told per ha of square instead, a half-water square is bitten too little."""
    land, on, crowns, grass, round_ = 0.5, 10.0, 0.4, 0.3, 0.3
    right = browse.taken(5, on, crowns, 400, grass, round_)
    wrong = browse.taken(5, on * land, crowns * land, 400, grass * land, round_) / land
    assert right == pytest.approx(10 * -np.expm1(-0.853 * (1 + 4.74 * 0.16) * 5 / 31.0))
    assert wrong < 0.9 * right


def test_grass_under_trees_past_what_was_measured_does_not_count():
    at = lambda floor: browse.taken(1, 1e6, 0.8, floor, 0.3, 0.3)  # noqa: E731
    assert at(6000) == at(browse.FLOOR) > at(1000)


def test_only_high_takes_more_on_poor_ground():
    at = lambda k, r: float(browse.taken(1e-6, 10.0, 0.4, 400, r, r, browse.HELD[k]))  # noqa: E731
    assert at("high", 0.15) == pytest.approx(1.4 * at("high", 0.4))
    assert at("middle", 0.15) == pytest.approx(at("middle", 0.4))


def test_no_deer_eats_more_browse_than_it_eats_of_everything():
    for rule in browse.HELD.values():
        assert browse.taken(1, 1e6, 0.8, 1370, 0.15, 0.15, rule) * 100 <= 750


def test_poor_ground_is_not_known():
    assert browse.known(np.array([0.1, 0.24, 0.25, 0.6])).tolist() == [False, False, True, True]


def test_bramble_fills_up_what_trees_leave_short():
    assert browse.counted(np.array([5.0, 5.0, 60.0, 5.0]), np.array([0.0, 4.0, 900.0, 900.0])).tolist() == [5, 9, 60, browse.PLENTY]
