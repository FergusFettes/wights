"""Tables of every rule and number, joined to the live code: `wights provenance`. `missing` lists what has no record. The walk itself is walk.py, copied from wold."""

import ast
import math
from pathlib import Path

import yaml

from ..coarse import Leaving
from ..reluctance import Water
from ..species import Species
from ..standin import Supply
from ..wolves import Ways
from .walk import STATUSES, Book

HERE = Path(__file__).parent
MODULES = ("engine", "species", "coarse", "passing", "reluctance", "herd", "start", "edge", "standin", "wealdplants", "browse", "pasture", "held", "flock", "arena", "singles", "wolves", "bramble", "snow", "homes")
# Names, indices, and copies of recorded numbers.
NOT_RULES = {
    "engine": {"ACCIDENT", "NEWBORN", "HUNGER", "LEFT", "DROWNED", "CAUSES", "EATEN", "KEEP", "COLD", "WALK", "WOMB_HEAT", "MILK_HEAT", "LAID_HEAT", "DEAD", "BOOK",
               "WEIGHED", "OFF_MAP", "NOT_WALKABLE", "NO_WAY", "REFUSED", "BOUND", "SAME", "STAYED", "TOPPED", "HEATHER", "TRIP", "FOLLOWED"},
    "species": {"RED_DEER"},
    "coarse": {"_COMPILED_WITH", "CLASS", "FINE", "PARTS", "LIVE", "CALVE", "SEX", "SHIFT", "SWIM", "SINK", "TAIL", "GO", "HOW_FAR", "ROAD", "LOOK", "RING"},
    "passing": {"BODY"}, "reluctance": {"TAGS", "LEVELS", "GROUPS", "NEVER"}, "herd": {"MONTH_DAYS", "FIRST_DAY", "COLS", "MG", "SEEN"},
    "standin": {"KINDS", "GROUNDS"}, "wealdplants": {"KINDS"}, "arena": {"HOME", "PLACES", "KINDS", "BROWSE", "EATERS", "NOVEMBER", "DECEMBER", "CODE"}, "bramble": {"WINTER"}, "wolves": {"MAY", "NOVEMBER", "APRIL", "TO_NOVEMBER"},
}  # fmt: skip
# Classes whose defaults are numbers of the model: by module, and the name their fields go by in records.yaml.
FIELDS = {"species.Species": ("species", Species._field_defaults), "coarse.Leaving": ("leaving", Leaving._field_defaults), "reluctance.Water": ("water", Water._field_defaults),
          "wolves.Ways": ("wolf", {k: f.default for k, f in Ways.__dataclass_fields__.items()}), "standin.Supply": ("supply", {k: f.default for k, f in Supply.__dataclass_fields__.items()})}  # fmt: skip


def _given():
    rec, out = yaml.safe_load((HERE / "records.yaml").read_text())["constants"], {}
    for table, (short, values) in FIELDS.items():
        out[table] = {}
        for k, v in values.items():
            r = rec.get(f"{short}.{k}", {})
            text = ": ".join(filter(None, (", ".join(r.get("cite", ())), r.get("how", "")))) or "no note"
            out[table][f"{short}.{k}"] = v, f"prior: {text}" if r.get("status") == "prior" else text
    return out


BOOK = Book("wights", MODULES, HERE / "records.yaml", not_rules=NOT_RULES, given=_given(), text_only=frozenset({"wealdplants", "arena", "singles"}), statuses=(*STATUSES, "fitted"))


def sources() -> dict:
    return yaml.safe_load((HERE / "sources.yaml").read_text())


def missing() -> dict[str, list]:
    """What wold's walk finds, and what it cannot see."""
    rec, known = BOOK.records(), sources()
    bare = [f"{m}.{c.name}" for m in MODULES for c in BOOK.text(m) if isinstance(c, ast.ClassDef)
            for n in c.body if isinstance(n, ast.AnnAssign) and n.value is not None and any(isinstance(x, ast.Constant) and type(x.value) in (int, float) for x in ast.walk(n.value))]  # fmt: skip
    return BOOK.missing() | {
        "defaults with no record": sorted(f"{short}.{k}" for short, values in FIELDS.values() for k in values if f"{short}.{k}" not in rec["constants"]),
        "classes with numbers, not in FIELDS": sorted(set(bare) - set(FIELDS) - {"herd.Food", "herd.Land", "wolves.Pack", "wolves.Wolves"}),
        "cited and not listed": sorted({k for part in ("rules", "constants", "tables") for name, r in rec[part].items() if name != "default_read" for k in r["cite"]} - set(known)),
        "texts broken by a comma, to be quoted": sorted(f"{name}: {n}" for name, r in rec["rules"].items() for n in r.get("numbers", {}) if isinstance(n, str)),
        "read, and no source to read": sorted(name for part in ("rules", "constants", "tables") for name, r in rec[part].items() if name != "default_read" and r["read"] != "none" and not r["cite"]),
    }  # fmt: skip


WORD = {"prior": "assumed"}
SAID = {"source": "read there", "secondhand": "as another quotes it", "unread": "abstract only", "none": ""}


def shares() -> dict[str, dict[str, int]]:
    return {r["of"]: {s: r[s] for s in BOOK.statuses} for r in BOOK.tables()["count"]}


def _meant(table: str) -> dict[str, str]:
    """What each field of a class is, and its unit: the comment at the end of its line."""
    module, _, name = table.partition(".")
    text = Path(BOOK.module(module).__file__).read_text().splitlines()
    body = next(c for c in BOOK.text(module) if isinstance(c, ast.ClassDef) and c.name == name).body
    return {n.target.id: text[n.end_lineno - 1][n.end_col_offset :].strip().removeprefix("#").strip() for n in body if isinstance(n, ast.AnnAssign)}


def numbers() -> str:
    """docs/numbers.md"""
    rec, cell = BOOK.records(), lambda v: str(v).replace("|", "\\|").replace("\n", " ")
    kind = lambda r: f"{WORD.get(r['status'], r['status'])}{', ' + SAID[r['read']] if SAID[r['read']] and r['cite'] else ''}"  # noqa: E731
    table = lambda head, rows: ["| " + " | ".join(head) + " |", "|" + "---|" * len(head), *("| " + " | ".join(map(cell, r)) + " |" for r in rows), ""]  # noqa: E731
    many = shares()
    out = ["# Every number and rule", "", "Made by `wights provenance` from `src/wights/provenance/records.yaml` and the code. Not to be edited: a test holds it to both.", "",
           "**Measured**: from data worked up here. **Published**: as the source has it. **Adapted**: changed from the source. **Fitted**: moved until herds came out like a record, or taken from the fine model's runs for the 1 km form. "
           "**Assumed**: nobody has given it, or no source was written down. Sources by key are in [sources.tsv](sources.tsv); how the food and body numbers were come by is in [evidence.md](evidence.md).", "",
           "Whole numbers from 0 to 5, 10, 12, 100, 1000, a half and powers of ten inside a function are not looked for, so a rule may hold such a number unlisted. Nor is a number told twice: one already listed for a function may be used in it again for something else, and `engine.month` is long.", "",
           *table(["", *(WORD.get(s, s) for s in BOOK.statuses), "all"], [[of, *n.values(), sum(n.values())] for of, n in many.items()])]  # fmt: skip
    for title, short in (("Red deer, `species.py`", "species"), ("Leaving home, 1 km form, `coarse.py`", "leaving"), ("Crossing water, `reluctance.py`", "water"), ("The stand-in's food, `standin.py`", "supply")):
        at, values = next((t, v) for t, (s, v) in FIELDS.items() if s == short)
        meant = _meant(at)
        out += [f"## {title}", "", *table(["Name", "Value", "What, and in what", "Kind", "Range", "From", "Note"],
                [[f"`{k}`", v, meant[k], kind(r := rec["constants"][f"{short}.{k}"]), r["range"], ", ".join(r["cite"]), r["how"]] for k, v in values.items()])]  # fmt: skip
    held = BOOK.module_tables()
    out += ["## Tables", "", *table(["Name", "What", "Value", "Kind", "From"], [[f"`{k}`", r["what"], held[k] if isinstance(held[k], (int, float)) else "in the code", kind(r), ", ".join(r["cite"])] for k, r in rec["tables"].items()])]
    out += ["## Rules, and the numbers written inside them", "", *table(["Rule", "As", "Numbers", "Kind", "From", "Note", "Where"],
            [[k, r["equation"], "; ".join(f"{n if isinstance(n, int) or math.log10(abs(n)) < 6 else format(n, 'g')} {w}" for n, w in r.get("numbers", {}).items()), kind(r), ", ".join(r["cite"]), r["how"],
              ", ".join(f"`{c}`" for c in r["code"])] for k, r in rec["rules"].items()])]  # fmt: skip
    return "\n".join(out).rstrip() + "\n"


def bibliography() -> str:
    """docs/sources.tsv"""
    rec, used = BOOK.records(), {}
    for part in ("constants", "tables", "rules"):
        for name, r in rec[part].items():
            for k in r["cite"] if name != "default_read" else ():
                used.setdefault(k, []).append(name)
    head = ("key", "authors", "year", "title", "DOI or URL", "read", "used for", "stands behind")
    return "\n".join("\t".join(r) for r in [head, *((k, *(str(s.get(f, "")) for f in ("authors", "year", "title", "link", "read", "used")), ", ".join(used.get(k, []))) for k, s in sources().items())]) + "\n"


def write(docs: Path) -> None:
    (docs / "numbers.md").write_text(numbers())
    (docs / "sources.tsv").write_text(bibliography())
