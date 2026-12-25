"""Compiled code is made anew when what it calls in another file changes."""

import ast
import runpy
from pathlib import Path

MARKS = runpy.run_path(str(Path(__file__).parents[1] / "scripts/compiled_with.py"))
ROOT = MARKS["ROOT"]


def jitted(path):
    """Names of a file's compiled functions, and all names those use."""
    fns = [n for n in ast.parse(path.read_text()).body if isinstance(n, ast.FunctionDef) and any("njit" in ast.dump(d) for d in n.decorator_list)]
    return {f.name for f in fns}, {x.id for f in fns for x in ast.walk(f) if isinstance(x, ast.Name)}


def test_marks_are_fresh():
    assert all(MARKS["has"](f) == MARKS["want"](f) for f in MARKS["WITH"]), "run scripts/compiled_with.py"


def test_every_file_that_compiles_in_anothers_functions_has_a_mark():
    files = [p for d in ("src/wights", "scripts", "checks") for p in (ROOT / d).glob("*.py")]
    made = {p.stem: jitted(p) for p in files}
    calls = set()
    for p in files:
        for n in ast.walk(ast.parse(p.read_text())):
            other = (n.module or "").split(".")[-1] if isinstance(n, ast.ImportFrom) else ""
            if other in made and other != p.stem and made[p.stem][1] & made[other][0] & {a.asname or a.name for a in n.names}:
                calls.add((str(p.relative_to(ROOT)), other))
    assert calls == {(f, Path(g).stem) for f, on in MARKS["WITH"].items() for g in on}
