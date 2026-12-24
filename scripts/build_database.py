"""Build chicago311.duckdb from data/raw and run the tests in sql/tests."""
import sys
import time
from pathlib import Path

import duckdb

DB = "chicago311.duckdb"
SQL = Path("sql")
SUMMARY_TABLES = ["raw_requests", "stg_requests", "int_requests", "fct_requests",
                  "dim_community_area", "dim_date", "agg_monthly_type", "agg_area_year"]


def value(con, query):
    return con.execute(query).fetchall()[0][0]


def main():
    pull_date = Path("data/raw/_pulled_on.txt").read_text().strip()
    try:
        con = duckdb.connect(DB)
    except duckdb.IOException:
        sys.exit(f"{DB} is open in another process (a notebook kernel, for example). "
                 "Close that connection and run this again.")
    start = time.time()

    con.execute(
        """
        create or replace table settings as
        select date '2019-03-01' as analysis_start,   -- Jan-Feb 2019 are incomplete (system start-up)
               cast(? as date) as pull_date,
               cast(date_trunc('month', cast(? as date)) - interval 3 month as date) as kpi_cutoff
        """,
        [pull_date, pull_date],
    )
    print(f"settings: pull date {pull_date}, KPI cutoff {value(con, 'select kpi_cutoff from settings')}\n")

    for path in sorted(SQL.glob("*.sql")):
        t = time.time()
        con.execute(path.read_text())
        print(f"built   {path.stem:<24} {time.time() - t:5.1f} s")

    print()
    for table in SUMMARY_TABLES:
        print(f"{table:<22} {value(con, f'select count(*) from {table}'):>12,} rows")

    print()
    failures = 0
    for path in sorted((SQL / "tests").glob("*.sql")):
        bad = con.execute(path.read_text()).fetchall()
        if bad:
            failures += 1
            print(f"FAIL  {path.stem}  ({len(bad)} rows, first: {bad[0]})")
        else:
            print(f"PASS  {path.stem}")

    con.close()
    print(f"\nFinished in {time.time() - start:.0f} s. "
          + (f"{failures} test(s) failed." if failures else "All tests passed."))
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
