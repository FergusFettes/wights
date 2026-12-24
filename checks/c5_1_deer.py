"""5.1 Deer per km2 over the second fifty years: the 1 km form against ten fine runs, five grounds twice over. The marks are those written before the third test; those grounds have been looked at."""

from pathlib import Path

from card5 import ROOT, beside

CHECK = dict(id="5.1", mark="no further off than one fine run from its twin", data=[], licence="our own runs", kind="spent", expected="0.075 against 0.076", levels=["full"], minutes=1)


def run(level, data):
    if not Path(ROOT / "out/spread/twin_0.npz").exists():
        raise FileNotFoundError("fine runs out/spread/third_* and twin_* (scripts/spread.py)")
    off, bar, whole = beside(0)
    return dict(value=off, unit="log, rms", passed=off <= bar, parts={"one fine run from its twin": bar}, n=10, note=f"twins {bar:.3f} apart; on the whole {whole:+.0%}")
