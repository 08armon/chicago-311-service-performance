"""Export tables from chicago311.duckdb to data/exports for Power BI and Excel.

fct_requests.parquet is too large for GitHub and is listed in .gitignore.
"""
from pathlib import Path

import duckdb

OUT = Path("data/exports")
OUT.mkdir(parents=True, exist_ok=True)

TABLES = {
    "dim_date": "select * from dim_date",
    "dim_community_area": "select * from dim_community_area",
    "dim_request_type": """select t.*, b.benchmark_days
                           from dim_request_type t join type_benchmarks b using (sr_type)
                           order by t.sr_type""",
    "agg_monthly_type": "select * from agg_monthly_type",
    "agg_backlog": "select * from agg_backlog",
    "agg_area_year": "select * from agg_area_year",
    "agg_city_year": "select * from agg_city_year",
}

con = duckdb.connect("chicago311.duckdb", read_only=True)
for name, query in TABLES.items():
    con.execute(f"copy ({query}) to '{(OUT / name).as_posix()}.csv' (header)")
    print(f"wrote data/exports/{name}.csv")

# Request-level table for Power BI, 2022 onward
con.execute(f"""
    copy (
        select sr_number, created_date, sr_type, community_area, origin_group,
               is_completed, is_quick_close, days_to_close, is_on_time, over_90_days, in_kpi_window
        from fct_requests
        where created_at >= date '2022-01-01'
        order by created_at
    ) to '{(OUT / 'fct_requests.parquet').as_posix()}' (format parquet)
""")
print("wrote data/exports/fct_requests.parquet")
con.close()
