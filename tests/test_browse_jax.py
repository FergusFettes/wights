"""browse on jax arrays, as weald runs it, against numpy: uv run --with jax pytest tests/test_browse_jax.py"""

import numpy as np
import pytest

from wights import browse

jax = pytest.importorskip("jax")
jnp = jax.numpy


def test_the_same_in_single_precision_and_compiled():
    rng = np.random.default_rng(1)
    names = list(browse.SCOTTISH)
    choice = np.array([browse.HAINICH[n] for n in names])
    stems, dbh, height = (rng.uniform(0, top, (40, len(names), 5)) for top in (2000, 12, 9))
    seedlings, ask = rng.uniform(0, 5000, (40, len(names))), rng.uniform(0, 1.2, 40)
    ask[:3] = 0

    def year(stems, dbh, height, seedlings, ask, choice, xp):
        on = browse.offer(stems, dbh, height, seedlings, xp=xp)
        return on, browse.effect(browse.split(ask * on.sum(-1), on, choice, xp=xp), xp=xp)

    args = (stems, dbh, height, seedlings, ask, choice)
    want, got = year(*args, np), jax.jit(lambda *a: year(*a, jnp))(*(jnp.asarray(a, jnp.float32) for a in args))
    np.testing.assert_allclose(got[0], want[0], rtol=1e-4)
    for k in want[1]:
        np.testing.assert_allclose(got[1][k], want[1][k], atol=2e-3, err_msg=k)
    assert (np.asarray(got[1]["browse_lost"])[:3] == 0).all()
