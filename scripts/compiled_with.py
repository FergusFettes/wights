"""Numba keeps a compiled function until its own file changes, and does not see a change in a file it calls. So each file that compiles in another's functions carries a mark of
that file, and a changed mark changes it too. Run after any change to a file named on the right below; tests/test_compiled.py asks for it. The way is wold's.

uv run python scripts/compiled_with.py"""

import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).parents[1]
WITH = {"src/wights/coarse.py": ("src/wights/engine.py",), "scripts/norway_engine.py": ("scripts/norway_crossings.py",)}
MARK = re.compile(r'^_COMPILED_WITH = "(\w*)"', re.M)


def want(name: str) -> str:
    return hashlib.sha256(b"".join((ROOT / f).read_bytes() for f in WITH[name])).hexdigest()[:12]


def has(name: str) -> str:
    return MARK.search((ROOT / name).read_text())[1]


if __name__ == "__main__":
    for name in WITH:
        p = ROOT / name
        p.write_text(MARK.sub(f'_COMPILED_WITH = "{want(name)}"', p.read_text()))
