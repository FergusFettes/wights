from pathlib import Path

import yaml

from wights import cards

ROOT = Path(__file__).parents[1] / "checks"


def test_every_check_is_listed_and_every_mark_is_said():
    listed = {i: c for card in yaml.safe_load((ROOT / "cards.yaml").read_text()).values() for i, c in card["checks"].items()}
    found = {".".join(p.stem[1:].split("_")[:2]) for p in ROOT.glob("c[0-9]*_*.py")}
    assert found <= set(listed)
    for i, c in listed.items():
        assert c["title"] and set(c["for"]) <= set("WT"), i
        assert not (i in found and (c.get("void") or c.get("parked"))), i
    assert {i for i in listed if i not in found and not listed[i].get("void") and not listed[i].get("parked")} == {f"6.{k}" for k in range(1, 6)}


def test_a_check_set_aside_prints_its_reason(capsys):
    cards.cards(ROOT, ["4.2", "4.3"], False, False)
    text = capsys.readouterr().out
    assert "VOID" in text and "PARKED" in text and "docs/parked.md" in text
