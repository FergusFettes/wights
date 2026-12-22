"""Which part of the weather drives the crashes: growth between years, or winter air."""
import sys

from crashes import life

for name, p in (("steady growth", dict(vary_growth=0.0)), ("steady air", dict(vary_air=0.0))):
    r = life({}, p, int(sys.argv[1]), 25)
    print(sys.argv[1], f"{name:14s} deer/km2 {r[0]/25:.1f} swing {r[1]:.1f} hinds {r[2]:.1f} worst prime hinds {r[3]:.2f}")
