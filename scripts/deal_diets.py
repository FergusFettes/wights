"""Deals the measured diets into those to build on and those kept to test (docs/predictions.md 68), by a chance fixed before any was opened."""

import numpy as np

UNREAD = ("bialowieza1980", "disturbance2011", "glenbranter", "poland1967", "sexes2023")

if __name__ == "__main__":
    order = np.random.default_rng([2026, 12, 24, 68]).permutation(len(UNREAD))
    print("build:", sorted(UNREAD[i] for i in order[:2]))
    print("test:", sorted(UNREAD[i] for i in order[2:]))
