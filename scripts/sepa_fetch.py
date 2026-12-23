"""Daily mean flows of the Scottish build gauges, 1991 to 2020, one request at a time.

uv run python scripts/sepa_fetch.py     reads data/raw/sepa/stations.csv, writes data/raw/sepa/<gauge>.csv
Contains SEPA data © Scottish Environment Protection Agency and database right 2026. Open Government Licence."""

import csv
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path("data/raw/sepa")
URL = "https://timeseries.sepa.org.uk/KiWIS/KiWIS?service=kisters&type=queryServices&datasource=0&format=csv&"


def ask(**q):
    r = urllib.request.Request(URL + urllib.parse.urlencode(q), headers={"User-Agent": "research-script/1.0"})
    with urllib.request.urlopen(r, timeout=90) as f:
        return f.read().decode("utf-8")


if __name__ == "__main__":
    for s in csv.DictReader(open(HERE / "stations.csv")):
        out = HERE / f"{s['id']}.csv"
        if out.exists():
            continue
        rows = list(csv.DictReader(ask(request="getTimeseriesList", station_id=s["station_id"], returnfields="ts_id,ts_name,parametertype_name").splitlines(), delimiter=";"))
        ids = [r["ts_id"] for r in rows if r["ts_name"] == "Day.Mean" and r["parametertype_name"] == "Q"]
        if len(ids) != 1:
            print(s["id"], s["name"], "has", len(ids), "daily flow series")
            continue
        text = ask(request="getTimeseriesValues", ts_id=ids[0], **{"from": "1991-01-01", "to": "2020-12-31"}, returnfields="Timestamp,Value,Quality Code")
        if not text.startswith("#ts_id"):
            raise SystemExit(f"{s['id']}: {text[:300]}")
        out.write_text(text)
        print(s["id"], s["name"], text.count("\n"), "lines")
        time.sleep(1)
