"""`wights provenance [docs]`: write numbers.md and sources.tsv from the records. `wights cards [only ...]`: run the checks and print the scorecards."""

import argparse
import sys
from pathlib import Path


def main(argv=None):
    p = argparse.ArgumentParser(prog="wights")
    sub = p.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("provenance", help="every rule and number, with where it comes from; exits 1 if any has no record")
    q.add_argument("docs", nargs="?", type=Path, default=Path("docs"))
    a = p.parse_args(argv)
    if a.cmd == "provenance":
        from . import provenance

        lacks = {k: v for k, v in provenance.missing().items() if v}
        for k, v in lacks.items():
            print(f"{k}: {', '.join(v)}")
        if lacks:
            sys.exit(1)
        provenance.write(a.docs)
        for of, n in provenance.shares().items():
            print(f"{of}: " + ", ".join(f"{provenance.WORD.get(s, s)} {k}" for s, k in n.items()))
