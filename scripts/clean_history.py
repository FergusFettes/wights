"""A copy of main whose history can be shown: no work address, no home folder, no private folder. Changes nothing here and sends nothing.

uv run python scripts/clean_history.py NEW_DIR "Name <address>"     git-filter-repo is fetched by uvx.
Commits get new marks. Old ones named in files and messages stay as written: NEW_DIR/.git/filter-repo/commit-map says which is which.
After weald's and palimpsest's. No sealed row was ever committed here, so none is cut: the copy is searched for them, and a file at fault is named, never its rows."""

import csv
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HOME = r"/(?:Users|home)/[A-Za-z][\w.-]*"
FOLDER = r"(?:(?:~|\$HOME|\$\{HOME\})/(?:orchestrator|worldtree|wkt|tmp|\.config)|\bworldtree/personal)/(?:[\w.-]+/)*"  # goes, and the file's own name stays
SESSION = r"/private/tmp/claude-\d+/(?:[\w.-]+/)*"  # a scratch folder of one of the agents
LAST_OPEN = 1985  # Rum from the next year on is sealed (docs/rum-split.md)
TABLES = {  # every table ever held of a record that has a sealed or a shut part, and its columns
    "rum_counts_building.csv": "year,all,female,male",
    "rum_calving_1985paper.csv": "year,hinds,stags,milk_calving,yeld_calving,calf_winter_death",
    "rum_rates_building.csv": "year,birth_age3,birth_over3,calf_summer_f,calf_summer_m,calf_winter_f,calf_winter_m,yearling_f,yearling_m,prime_f,prime_m,old_f,old_m,emig_yearling_m,emig_prime_m",
    "split.csv": "id,part",  # Norway's deer: which part each is in, and nothing of where it went
    "willing.csv": "a,b",  # 1,000 draws of a fit to the build and test animals
}
OPEN = {"base_flow.csv", "basins_scotland.csv", "river_months.csv", "snow_poland_1964_66.csv", "tiree_monthly_1960_1985.csv", "mitchell1977_table9.csv", "sources.tsv", "ranges.tsv", "sheep.json"}
MADE = re.compile(r"data/coarse/\d+\.npz|tests/browse_cases\.npz|checks/results/[\d.]+\.jsonl")  # by wights' own runs


def git(at: Path, *how: str, said: bytes | None = None) -> bytes:
    return subprocess.run(["git", "-C", str(at), *how], input=said, capture_output=True, check=True).stdout


def blobs(at: Path) -> list[tuple[str, bytes]]:
    """Every file ever held: its path, and what it says."""
    paths = [row.split(" ", 1) for row in git(at, "rev-list", "--objects", "--all").decode().splitlines() if " " in row]
    raw, out, i = git(at, "cat-file", "--batch", said="\n".join(m for m, _ in paths).encode()), [], 0
    for _, path in paths:
        end = raw.index(b"\n", i)
        _, kind, size = raw[i:end].split()
        i = end + int(size) + 2
        if kind == b"blob":
            out.append((path, raw[end + 1 : i - 1]))
    return out


def people(at: Path) -> set[str]:
    tags = git(at, "for-each-ref", "--format=%(taggername) %(taggeremail)", "refs/tags").decode().splitlines()
    return set(git(at, "log", "--all", "--format=%an <%ae>%n%cn <%ce>").decode().splitlines()) | {t for t in tags if t.strip()}


def shut(path: str, text: bytes) -> str:
    """Why this file might show a sealed or shut row, told without the row; nothing if it cannot."""
    name = path.rsplit("/", 1)[-1]
    if name in TABLES:
        head, *rows = text.decode().splitlines()
        if head != TABLES[name]:
            return "other columns than those known to be open"
        if name.startswith("rum_") and any(int(r[0]) > LAST_OPEN for r in csv.reader(rows)):
            return f"a year after {LAST_OPEN}"
        if any(r.count(",") != head.count(",") for r in rows):
            return "a row longer or shorter than its columns"
        return ""
    if path.startswith("checks/results/"):
        return "a result of a sealed part" if re.search(rb'"part": ?"sealed"', text) else ""
    table = name.endswith((".csv", ".tsv", ".json", ".npz", ".npy", ".parquet", ".xlsx", ".jsonl", ".txt", ".zip", ".pdf"))
    return "a table nobody has said is open" if table and name not in OPEN and not MADE.fullmatch(path) else ""


def faults(at: Path, who: str, never: re.Pattern[bytes]) -> list[str]:
    """What must not be in the history of `at`, if any is."""
    held = blobs(at)
    out = [f"by {p}" for p in sorted(people(at) - {who})]
    out += sorted({f"address or private folder in {p}" for p, text in held if never.search(text)})
    out += sorted({f"{why}: {p}" for p, text in held if (why := shut(p, text))})
    said = git(at, "log", "--all", "--format=%h %B%x00").split(b"\0")
    return out + [f"address or private folder in the words of {m.split()[0].decode()}" for m in said if never.search(m)]


def main(new: str, who: str) -> None:
    here, new = Path(git(Path.cwd(), "rev-parse", "--show-toplevel").decode().strip()), Path(new).resolve()
    if not re.fullmatch(r".+ <\S+@\S+>", who):
        sys.exit('say who as "Name <address>"')
    if new.exists():
        sys.exit(f"{new} is there already; give a new name")
    subprocess.run(["git", "clone", "-q", "--no-local", "--single-branch", "--branch", "main", str(here), str(new)], check=True)
    git(new, "remote", "remove", "origin")
    was = people(new)
    old = sorted({p[p.index("<") + 1 : -1] for p in was} - {who[who.index("<") + 1 : -1]})
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        words = f"regex:{SESSION}==>\nregex:{HOME}==>~\nregex:{FOLDER}==>\n" + "".join(f"literal:{a}==>\n" for a in old)
        (t / "people").write_text("".join(f"{who} {p}\n" for p in sorted(was)))
        (t / "words").write_text(words)
        subprocess.run(["uvx", "git-filter-repo", "--force", "--quiet", "--preserve-commit-hashes", "--prune-empty", "never", "--mailmap", t / "people", "--replace-text", t / "words", "--replace-message", t / "words"], cwd=new, check=True)
    n = [int(git(r, "rev-list", "--count", "main")) for r in (here, new)]
    a, b = (set(git(r, "-c", "core.quotePath=off", "ls-tree", "-r", "main").decode().splitlines()) for r in (here, new))
    print(f"commits {n[0]} before, {n[1]} after; of today's files changed or left out: {', '.join(sorted(x.split(chr(9))[1] for x in a - b)) or 'none'}")
    never = re.compile("|".join([SESSION, FOLDER, HOME, *map(re.escape, old)]).encode())
    bad = faults(new, who, never)
    print("\n".join(bad) if bad else "nothing found that must not be shown")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main(*sys.argv[1:])
