"""Animals as individuals on a landscape someone else grows."""

from .flock import Grazed, graze
from .held import hold, shoot
from .herd import Food, Herd, Land, Month
from .species import RED_DEER, TRIPS, Species

__all__ = ["Food", "Grazed", "Herd", "Land", "Month", "RED_DEER", "Species", "TRIPS", "graze", "hold", "shoot"]
