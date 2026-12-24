"""Download Chicago 311 service requests from the city's open data API, one CSV per month.

Run from the repository folder:  python scripts/download_311.py
Safe to stop and restart: months already saved are skipped.
"""
import io
import os
import time
from datetime import date
from pathlib import Path

import pandas as pd
import requests

URL = "https://data.cityofchicago.org/resource/v6vf-nfxy.csv"
COLUMNS = [
    "sr_number", "sr_type", "sr_short_code", "owner_department", "status", "origin",
    "created_date", "closed_date", "last_modified_date", "community_area", "ward",
    "duplicate", "legacy_record", "parent_sr_number", "latitude", "longitude",
]
SKIP_TYPES = ("311 INFORMATION ONLY CALL", "Aircraft Noise Complaint")
PAGE_SIZE = 50_000
FIRST_MONTH = date(2019, 1, 1)   # the new system started Dec 18, 2018; start with the first full month
OUT = Path("data/raw")
TOKEN = os.environ.get("SOCRATA_APP_TOKEN")   # optional; a free app token raises your rate limit


def next_month(d):
    return date(d.year + d.month // 12, d.month % 12 + 1, 1)


def get_page(where, offset):
    params = {
        "$select": ",".join(COLUMNS),
        "$where": where,
        "$order": "sr_number",
        "$limit": PAGE_SIZE,
        "$offset": offset,
    }
    headers = {"X-App-Token": TOKEN} if TOKEN else {}
    for attempt in range(5):
        try:
            r = requests.get(URL, params=params, headers=headers, timeout=180)
            if r.status_code == 200:
                return pd.read_csv(io.StringIO(r.text), dtype=str)
            print(f"  HTTP {r.status_code}, retrying in {15 * (attempt + 1)} s")
        except requests.RequestException as e:
            print(f"  {type(e).__name__}, retrying in {15 * (attempt + 1)} s")
        time.sleep(15 * (attempt + 1))
    raise RuntimeError("The API kept failing. Wait a few minutes and run the script again.")


def download_month(start):
    out = OUT / f"311_{start:%Y_%m}.csv"
    if out.exists():
        return
    end = next_month(start)
    skip = ", ".join(f"'{t}'" for t in SKIP_TYPES)
    where = (
        f"created_date >= '{start}T00:00:00' AND created_date < '{end}T00:00:00' "
        f"AND sr_type NOT IN ({skip})"
    )
    part = out.with_suffix(".part")
    offset = 0
    while True:
        df = get_page(where, offset)
        df.to_csv(part, mode="w" if offset == 0 else "a", header=offset == 0, index=False)
        offset += len(df)
        if len(df) < PAGE_SIZE:
            break
    part.rename(out)   # only complete months get the .csv name
    print(f"{start:%Y-%m}: {offset:,} rows")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    this_month = date.today().replace(day=1)   # stop before the current, unfinished month
    month = FIRST_MONTH
    while month < this_month:
        download_month(month)
        month = next_month(month)
    (OUT / "_pulled_on.txt").write_text(f"{date.today()}\n")
    print("Done. Pull date saved to data/raw/_pulled_on.txt")


if __name__ == "__main__":
    main()
