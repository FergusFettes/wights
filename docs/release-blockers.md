# What stands between wights and a release

Checked on 27 December 2026, over that day's files and the whole history of main, the only branch. Licence pages were read that day. This is a reading, not legal advice. Nothing was rewritten in place, pushed or published.

## Must be settled first

### 1. The history

- **Addresses:** 538 of the first 540 commits have a work address as author and committer, the rest a personal one.
- **Private folders:** `~/orchestrator`, `~/worldtree`, `~/wkt`, `~/tmp` and a login folder in old scripts, and one in the words of a commit. No home folder by name.
- **Sealed data:** none, today or ever. No table of Rum has a year after 1985; Norway's table of 294 deer has their names and parts and nothing else. Looked for by checks that name the file at fault and never a row.
- **Secrets:** none found by pattern: keys, tokens, passwords, addresses of machines.
- **Large files:** none. The largest is `docs/predictions.md`, 529 KB.
- **Inside talk:** some 33 lines of commit messages name the librarian and 7 the orchestrator. The cleaner leaves them.

**The cleaner is `scripts/clean_history.py`.** It copies main to a new folder and changes nothing here. Tried on 27 December 2026 into a scratch folder: every commit kept, one author, today's files unchanged, nothing found afterwards.

```
uv run python scripts/clean_history.py ../wights-clean "Fergus Fettes <18656755+FergusFettes@users.noreply.github.com>"
```

Nothing else blocks it. No code was found that was copied or translated from a GPL or unlicensed source: `snow.py`, `provenance/walk.py` and `cards.py` are from wold (Apache-2.0), and the one outside program whose code was read, Y. Chemin's ModVege, is under the Unlicense.

## Should be mended

### 2. The protocol was not public

`AGENTS.md` sends its reader to `../wold/docs/protocol.md`. That file was only in wold's local main, as was f5c5b21, which `tests/test_provenance.py` names as the source of `walk.py`. Both were pushed on 27 December 2026.

### 3. Kept runs go stale

`checks/rum.py` marks its runs with a hash of eight files' text, and `wights.arena` its settled herds with a hash of ten files' code, docstrings included. `checks/rum.py` and `wealdplants.py` had private folders in their words, so their marks have changed. Runs and places kept on another machine will be asked for again or refused; there are none on this one. The scores already in `checks/results/` stand.

Standing places also name the weald that grew them by its old commit id, and `arena.SAME` knows only old ids. Under the public weald a kept place is refused until the new ids are added there; `docs/old-commits.txt` in weald pairs them.

### 4. Old pins stay as written

Today's scripts take weald from its public address at the new ids of the same commits; the code under `src/` is the same at all four, but for words in one records file. Older commits, and old text in `docs/predictions.md`, name weald's and wights' old ids, which cannot be fetched; `docs/old-commits.txt` pairs wights' old ids with the new.

### 5. One test fails against a newer weald

`test_ungrazed_months_match_wealds_own_run` fails with weald 146bcce, the pin of `scripts/arena.sh`, and passes with fdb8344, the pin in the README. It did so before today's changes.

Some tests can fail when pytest-xdist splits the suite, by test or by file: `checks/card5.py` sets numba's thread count as it is imported, and a numba test later in the same process then refuses ("Cannot set NUMBA_NUM_THREADS"). Whether it happens depends on which files share a process. Run in one process, or run the failed files again by themselves.

### 6. Names only we understand

- "The librarian" and "orch" in `docs/sources.tsv`, `docs/numbers.md`, `docs/predictions.md` and the records, with notes nobody else can open (`snow-and-grazing-1.md`, `winter-food-1.md` and others).
- `scripts/`: some 170 records of what was run. They name no private folder now, but many need runs or tables that are not in git, and `box_*.sh` a rented machine. `README.md` says so and lists the variables.

## Settled, with nothing to ask

- **Every data file** has its origin, licence and credit in `data/README.md`, held by `tests/test_data_listed.py`. Open: Met Office, SEPA, BGS, Ordnance Survey and Scottish Government (OGL v3.0), Norway's deer (CC0), HydroLAKES (CC BY 4.0), Polish snow (free with two set credits, both given).
- **Rum and Mitchell's weights** are 12 or 13 years and 28 numbers read out of published figures and tables: facts, cited, with no picture or text copied.
- **`data/basins_scotland.csv`:** the National River Flow Archive does not let its data be passed on. Only its gauge numbers are here; the basins are wold's own, and the values come from open maps.
- **`out/real/sheep.json` and `out/herding/second/flock.mp4`** stay: `scripts/real_woods.py` and `real_tell.py` read the first, which is open data worked over; the second is a 265 KB film of our own run.
- **The three Rum files** in `data/` and `checks/data/` are the same to the byte. Both are read, so both stay.

## What a stranger gets

- `uv sync`, `uv run pytest` and the README's first example work from a fresh clone with nothing else. The tests that need weald are left out without it.
- With the public weald, `tests/test_wealdplants.py` and `scripts/rum_weald.py` run. Tests of standing places are left out: a place has to be grown first, with palimpsest and raw maps.
- `uv run wights cards` runs. Cards 2.1, 2.2, 2.3, 3.1, 3.2, 5.1 and 5.2 need runs that are not in git, and say which are missing. It adds a line to `checks/results/0.4.jsonl`, so the checkout is then no longer clean.
- `.github/workflows/quick.yaml` lints and runs the fast tests each night after a day with commits.

## Done on 27 December 2026

- Author and licence file in `pyproject.toml`; lint rules, a pre-commit file and a workflow, as weald has them. Old scripts are exempt, not rewritten.
- Private folders are out of today's files. Outside files are named by variables, listed in `README.md`.
- The list of data, the test that holds it, and the cleaner.

## On the day

1. Push wold's main (item 2).
2. `git bundle create ../wights-before-clean.bundle --all`, and `git bundle verify` it.
3. Run the cleaner; it must say "nothing found that must not be shown". Run the tests in the copy.
4. Copy `.git/filter-repo/commit-map` to `docs/old-commits.txt` in the copy, and commit it as the public author: `git config user.email` there first.
5. Rename the GitHub repository to `wights-archive` and keep it private. Push the copy to a new `wights`. A force-push over the old one will not do: GitHub goes on serving old commits by their marks.
6. Set the new repository public, and run the `quick` workflow once by hand.
7. In palimpsest, point `wights` at `https://github.com/FergusFettes/wights` and the new id of `2fa543e40463d4d582cafb8fa8ad8a1f2fdc2f3e`, from the commit map. Then `uv lock`, and its tests about deer. Main is over a hundred commits on from that pin: moving further is another change, to be tested as one.
8. Every other clone must be cloned afresh. One push from an old clone brings the old history back.

## Yours alone

Whether to publish, under which name, and with which history.
