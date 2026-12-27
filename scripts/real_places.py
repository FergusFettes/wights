"""The places of the test against real woods (docs/predictions.md 140): squares of 10 km of the build half with two to four squares of 5 km counted for deer, their cover of today, and what the Native Woodland Survey of Scotland found there.
uv run python scripts/real_places.py list                                              out/real/places.json: place, deer per km2 of land, seasons
$WOLD_AT/.venv/bin/python scripts/real_places.py cover                 data/raw/cover-highland/PLACE.npz, wood, felled, water, and dry and mesic grass
uv run python scripts/real_places.py survey                                            data/raw/nwss/build.json, the build half alone; a wood is where its middle is
Credit: NatureScot; Scottish Forestry; Space Intelligence; all Open Government Licence v3.0"""

import csv
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path

import numpy as np
from shut_squares import half, squares

ROOT = Path(__file__).parents[1]
OUT, COVER, SURVEY = ROOT / "out/real", ROOT / "data/raw/cover-highland", ROOT / "data/raw/nwss"
LEAST = 2  # squares of 5 km counted, of four
NWSS = "https://services9.arcgis.com/RCPJF8Z8BrfjscvL/arcgis/rest/services"
WOLD = Path(os.environ.get("WOLD_AT", "../wold"))


def places():
    return json.loads((OUT / "places.json").read_text())


def listed():
    """Each counted square's seasons are averaged first, then the squares."""
    got = defaultdict(lambda: defaultdict(list))
    for r in csv.DictReader(open(ROOT / "out/deer-density.csv")):
        w, s = int(r["west"]) // 1000, int(r["south"]) // 1000
        got[w // 10, s // 10][w, s].append((float(r["deer_km2"]), int(r["season"])))
    shut, out = squares(deer=True), {}
    for (x, y), v in sorted(got.items()):
        if len(v) >= LEAST and (x, y) not in shut and half(x, y) == "build":
            out[f"e{x * 10:03d}n{y * 10:03d}"] = dict(deer=float(np.mean([np.mean([d for d, _ in q]) for q in v.values()])), squares=len(v), seasons=sorted({s for q in v.values() for _, s in q}))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "places.json").write_text(json.dumps(out, indent=1))
    print(len(out), "places")


def cover():
    sys.path.insert(0, str(WOLD / "experiments"))
    import cover_today as c

    COVER.mkdir(parents=True, exist_ok=True)
    kinds = dict(wood=(14, 15, 16, 17), native=(14, 16, 17), felled=(18, 24), water=(1,), grass=(5, 6))  # grass: dry and mesic, where sheep are likeliest
    for name in places():
        if (COVER / f"{name}.npz").exists():
            with np.load(COVER / f"{name}.npz") as z:
                if "grass" in z:
                    continue
        x, y = int(name[1:4]) * 1000, int(name[5:]) * 1000
        box = [x, y, x + 10_000, y + 10_000]
        fine, n = c.scotland(box, "HLCM_2024_EUNIS_LEVEL2"), c.CELL // c.FINE
        share = {k: np.isin(fine, v).reshape(40, n, 40, n).mean((1, 3)).astype("f4") for k, v in kinds.items()}
        np.savez_compressed(COVER / f"{name}.npz", head=json.dumps(dict(box=box, row_0="north", source="Scotland Habitat and Land Cover Map 2024, EUNIS level 2", credit=c.SAID["credit"]["scotland"])), **share)
        print(name, " ".join(f"{k} {v.mean():.2f}" for k, v in share.items()), flush=True)


def ask(layer, **q):
    data = urllib.parse.urlencode(dict(f="json", returnGeometry="false") | q).encode()
    for again in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(f"{NWSS}/{layer}/FeatureServer/0/query", data, {"User-Agent": "Mozilla/5.0"}), timeout=120) as r:
                got = json.loads(r.read())
            if "error" not in got:
                return got
        except OSError:
            pass
        time.sleep(5 * (again + 1))
    raise OSError(f"{layer} does not answer")


def survey():
    """First where each wood's middle is and nothing else; then what was found, only for woods whose middle is in a listed place."""
    SURVEY.mkdir(parents=True, exist_ok=True)
    out = json.loads((SURVEY / "build.json").read_text()) if (SURVEY / "build.json").exists() else {}
    for name in [p for p in places() if p not in out]:
        x, y = int(name[1:4]) * 1000, int(name[5:]) * 1000
        assert half(x // 10_000, y // 10_000) == "build" and (x // 10_000, y // 10_000) not in squares()
        ids, skip = [], 0
        while True:
            got = ask("Native_Woodland_Survey_of_Scotland", where="1=1", geometry=f"{x},{y},{x + 10_000},{y + 10_000}", geometryType="esriGeometryEnvelope", inSR=27700, outSR=27700, spatialRel="esriSpatialRelIntersects",
                      outFields="OBJECTID_1", returnCentroid="true", orderByFields="OBJECTID_1", resultOffset=skip, resultRecordCount=2000)
            f = got["features"]
            ids += [v["attributes"]["OBJECTID_1"] for v in f if x <= v["centroid"]["x"] < x + 10_000 and y <= v["centroid"]["y"] < y + 10_000]
            skip += len(f)
            if not got.get("exceededTransferLimit"):
                break
        woods = {}
        for i in range(0, len(ids), 200):
            for v in ask("Native_Woodland_Survey_of_Scotland", objectIds=",".join(map(str, ids[i : i + 200])), outFields="SCPTDATA_I,TYPE,CANOPY_PCT,NATIVE_PCT,SEMINT_PCT,MATURITY,HERBIVORE,ER_NAT_PCT,HECTARES")["features"]:
                woods[v["attributes"]["SCPTDATA_I"]] = v["attributes"] | {"young": []}
        keys = list(woods)
        for i in range(0, len(keys), 100):
            skip = 0
            while True:
                got = ask("NWSS_Species_Structures", where=f"SCPTDATA_I IN ({','.join(map(str, keys[i : i + 100]))}) AND STRUCTURE LIKE '%regeneration'", outFields="SCPTDATA_I,SPECIES,STRUCTURE,STOCKING,SP_STR_PCT", orderByFields="ObjectId", resultOffset=skip, resultRecordCount=2000)
                for v in got["features"]:
                    a = v["attributes"]
                    woods[a["SCPTDATA_I"]]["young"].append([a["SPECIES"], a["STRUCTURE"], a["STOCKING"], a["SP_STR_PCT"]])
                skip += len(got["features"])
                if not got.get("exceededTransferLimit"):
                    break
        out[name] = list(woods.values())
        print(name, len(woods), "woods", flush=True)
    (SURVEY / "build.json").write_text(json.dumps(out))


if __name__ == "__main__":
    {"list": listed, "cover": cover, "survey": survey}[sys.argv[1]]()
