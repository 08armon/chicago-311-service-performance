"""Download population and median household income for Chicago's 77 community areas.

Source: CMAP Community Data Snapshots, 2026 release (2020-2024 American Community Survey),
table CCA_2026 on the CMAP Data Hub. CMAP estimates community-area medians from grouped
income ranges, so treat median_income as approximate.

Run from the repository folder:  python scripts/get_income.py
"""
from pathlib import Path

import pandas as pd
import requests

URL = (
    "https://services5.arcgis.com/LcMXE3TFhi1BSaCY/arcgis/rest/services/"
    "Community_Data_Snapshots_2026/FeatureServer/11/query"
)
PARAMS = {
    "where": "1=1",
    "outFields": "GEOID,GEOG,TOT_POP,MEDINC",
    "returnGeometry": "false",
    "f": "json",
}
OUT = Path("data/reference/cca_income.csv")


def main():
    r = requests.get(URL, params=PARAMS, timeout=60)
    r.raise_for_status()
    data = r.json()
    if "error" in data:
        raise RuntimeError(f"CMAP's service returned an error: {data['error']}")
    if data.get("exceededTransferLimit"):
        raise RuntimeError("CMAP's service returned only part of the table.")

    df = pd.DataFrame([f["attributes"] for f in data["features"]]).rename(
        columns={
            "GEOID": "community_area",
            "GEOG": "community_name",
            "TOT_POP": "population",
            "MEDINC": "median_income",
        }
    )
    df["community_area"] = df["community_area"].astype(int)
    df["population"] = df["population"].round().astype(int)        # CMAP's estimates can be fractional
    df["median_income"] = df["median_income"].round().astype(int)
    df = df.sort_values("community_area")[["community_area", "community_name", "population", "median_income"]]

    if len(df) != 77 or df["community_area"].tolist() != list(range(1, 78)):
        raise RuntimeError(f"Expected community areas 1 to 77, got {len(df)} rows.")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"Wrote {OUT} ({len(df)} community areas)")
    print(df.head().to_string(index=False))


if __name__ == "__main__":
    main()
