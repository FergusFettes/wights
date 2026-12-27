"""Every data file in the repository is named, with its licence, in data/README.md."""

import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
CODE = {".py", ".md", ".sh", ".toml", ".lock", ".yml", ".yaml", ".html"}  # .yaml: checks and records, which give a source to every value
PLAIN = {"LICENSE", ".gitignore", ".python-version"}


def _unlisted(files, page):
    """Files that are neither code nor named in the page, by path or by a folder ending in /."""
    named = set(re.findall(r"`([^`\s]+)`", page))
    folders = tuple(n for n in named if n.endswith("/") and n not in ("data/", "checks/data/"))
    data = [f for f in files if Path(f).suffix not in CODE and Path(f).name not in PLAIN]
    return [f for f in data if f not in named and not f.startswith(folders)]


def test_every_data_file_is_listed_with_its_licence():
    git = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z", "--cached", "--others", "--exclude-standard"], capture_output=True, text=True)
    if git.returncode:
        pytest.skip("not a git checkout")
    left = _unlisted([f for f in git.stdout.split("\0") if f and (ROOT / f).exists()], (ROOT / "data/README.md").read_text(encoding="utf-8"))
    assert not left, f"say where these are from and under what licence, in data/README.md: {left}"


def test_an_unlisted_file_is_caught():
    page = "`data/a.csv` `out/x/` `data/`"
    assert _unlisted(["data/a.csv", "out/x/b.csv", "src/c.py"], page) == []
    assert _unlisted(["data/new.csv", "checks/data/a.csv", "out/new.mp4"], page) == ["data/new.csv", "checks/data/a.csv", "out/new.mp4"]
