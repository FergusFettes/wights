"""`wights provenance [docs]`: write numbers.md and sources.tsv from the records. `wights cards [only ...]`: run the checks and print the scorecards."""

import argparse
import sys
from pathlib import Path


def main(argv=None):
    p = argparse.ArgumentParser(prog="wights")
    sub = p.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("provenance", help="every rule and number, with where it comes from; exits 1 if any has no record")
    q.add_argument("docs", nargs="?", type=Path, default=Path("docs"))
    k = sub.add_parser("cards", help="run the checks and print the scorecards")
    k.add_argument("only", nargs="*", help="cards or checks, such as 2 or 2.1; all if left out")
    k.add_argument("--checks", type=Path, default=Path("checks"))
    k.add_argument("--slow", action="store_true", help="run those over a minute too")
    k.add_argument("--no-save", action="store_true")
    a = p.parse_args(argv)
    if a.cmd == "cards":
        from .cards import cards

        sys.exit(cards(a.checks.resolve(), a.only, a.slow, not a.no_save))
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
