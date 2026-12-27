# wights — agent instructions

Read these before changing models, parameters, or tests:
- Canonical protocol: `../wold/docs/protocol.md`
- House style: `../wold/docs/house-style.md`
- Shared cross-repo exposure ledger (maintained outside the public repository)

## Checks & tests

```sh
uv run pytest
uv run ruff check
uv run wights provenance    # regenerates docs/numbers.md from records.yaml
```

- Keep `c0_1` / `c0_2` (exact energy/mass conservation, bit-identical save/resume, order invariance) intact at all times.
- Hard physical invariants (such as the 24-hour daily bite budget `one_day`) are bugs to unit-test and fix independently — do not conflate fixing an invariant bug with calibrating or validating downstream parameters (`sward`, `thick`, `stand`, wolves).

## Data tiers (check the exposure ledger before opening anything)

- **Tier 1 (`dev-panel`, open & reusable — label results `building`):** Rum ≤1985, Norway GPS test (131 deer), Białowieża 1980, Cairngorms 2011, Colquhoun 1970 Perthshire, Mar Lodge Rao 2017 & Welch & Scott 2019, NWSS build half.
- **Tier 2 (`shut-confirmation` — DO NOT open until Tier 1 clears, upstream bugs are fixed, and candidate + analysis are frozen):**
  - **Mar Lodge Mason 2024** (hold shut while browsing rules / `liked=0.4` cap are changing)
  - **Wolves:** Jędrzejewski 2002, van Beeck Calkoen 2023
  - **Portugal 2023 diet**; **Hill sheep:** Mienna 2022, Lawrence & Wood-Gush 1988
  - **NWSS + NatureScot kept half**
- **Tier 3 (`sealed-release` — sacred, release-only):** Rum ≥1986 (`check 2.4`), Norway GPS sealed (29 deer).

## Profiles & ceremony

- Put validated upstream fixes on a named `integration` profile for development; keep the release default pinned until factorial / paired checks clear predeclared regression limits.
- Single-commit `building` probes during exploration (no binding stop-guillotines); strict two-commit pre-registered forecast → result for Tier-2/3 confirmation and default changes.
- Original verdicts stay verbatim; log revised bars/exclusions as exploratory sensitivity until tested prospectively.
