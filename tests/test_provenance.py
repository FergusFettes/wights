import hashlib
import re
from pathlib import Path

import yaml

import wights
from wights import provenance

SRC, DOCS = Path(wights.__file__).parent, Path(__file__).parents[1] / "docs"
COPIED = {"provenance/walk.py": "e8add928836e5a5116a315e4ce968b95c5cc5e4dbe56ffb750f1d54f388ad506",  # wold c99804e
          "cards.py": "f57a20e732261e2181a67a16e7bdd432c078ae0fd8cc929044e4307b9b788201"}  # wold ad5c640  # fmt: skip


def test_every_number_has_a_record():
    assert not {k: v for k, v in provenance.missing().items() if v}


def test_the_docs_are_made_from_the_records(tmp_path):
    provenance.write(tmp_path)
    for f in tmp_path.iterdir():
        assert f.read_text() == (DOCS / f.name).read_text(), f"{f.name}: run `uv run wights provenance`"


def test_a_number_a_field_or_a_source_without_a_record_is_told(tmp_path, monkeypatch):
    rec = provenance.BOOK.records()
    del rec["rules"]["birth"]["numbers"][0.97], rec["constants"]["species.walk"], rec["tables"]["coarse.COST"]
    rec["rules"]["death"]["cite"] = ["nobody"]
    (tmp_path / "records.yaml").write_text(yaml.safe_dump(rec))
    monkeypatch.setattr(provenance, "BOOK", provenance.Book(**(provenance.BOOK.__dict__ | {"records_file": tmp_path / "records.yaml"})))
    got = provenance.missing()
    assert got["numbers with no record"] == ["engine.month: 0.97"] and got["defaults with no record"] == ["species.walk"]
    assert got["tables with no record"] == ["coarse.COST"] and got["cited and not listed"] == ["nobody"]


def test_shared_files_are_as_wold_has_them():
    for name, mark in COPIED.items():
        assert hashlib.sha256((SRC / name).read_bytes()).hexdigest() == mark, f"{name}: change it in wold, then copy it"


def test_no_source_is_entered_twice():
    keys = re.findall(r"(?m)^(\w+):$", (Path(provenance.__file__).parent / "sources.yaml").read_text())
    assert len(keys) == len(set(keys))
