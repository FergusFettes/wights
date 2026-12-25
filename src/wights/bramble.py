"""Bramble as a deer's food: the leaves of weald's own bramble, the canes left; what is eaten is gone from its live mass. Off unless Species.bramble and a grower that offers it.
docs/predictions.md 131."""

import numpy as np

LEAF = 0.5  # of a year's growth that is leaf and not cane
GUT = 1.0  # how much of it fits, against grass
WINTER = (11, 0, 1, 2, 3)  # December to April, when wild red deer were found to eat it
ELSE = 0.1  # how readily it is taken in the other months, against winter


class Thicket:
    """Keeps apart the leaf and the cane of bramble that weald holds as one mass, all kg per ha of cell."""

    leaf = None

    def standing(self, live):
        if self.leaf is None:
            self.leaf = LEAF * np.asarray(live, float)
        return self.leaf

    def bitten(self, live, stock):
        """What stands of leaf and cane once the deer have left `stock` of the leaf."""
        left = np.maximum(live - np.maximum(self.standing(live) - stock, 0), 0)
        self.leaf = np.minimum(stock, left)
        return left

    def month(self, live, grown, gone):
        """Growth of leaf and the share of leaf lost, from weald's month that began with `live`."""
        grown, loss = LEAF * grown, np.minimum(gone / np.maximum(live + grown, 1e-30), 0.95)
        self.leaf = (self.leaf + grown) * (1 - loss)
        return grown, loss


def ready(month):
    return 1.0 if month % 12 in WINTER else ELSE
