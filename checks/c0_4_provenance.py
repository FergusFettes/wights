"""0.4 Every function, number and table of the package has a record; the share that is assumed or fitted is reported."""

from wights import provenance

CHECK = dict(id="0.4", mark="none without a record", data=[], licence="none needed", kind="open", expected="0", levels=["full"], minutes=1)


def run(level, data):
    lacks = sum(map(len, provenance.missing().values()))
    n = provenance.shares()["constants"]
    of = sum(n.values())
    return dict(value=float(lacks), unit="without a record", passed=lacks == 0, parts=n, note=f"of {of} constants {n['prior'] / of:.0%} assumed, {n['fitted'] / of:.0%} fitted, {n['adapted'] / of:.0%} adapted, {n['published'] / of:.0%} published, {n['measured'] / of:.0%} measured")
