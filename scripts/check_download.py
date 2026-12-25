"""Rows per year in data/raw, and a row count for each studied request type."""
from pathlib import Path

import duckdb

RAW = "data/raw/311_*.csv"
TYPES = "data/reference/request_types.csv"

files = sorted(Path("data/raw").glob("311_*.csv"))
print(f"{len(files)} monthly files, {files[0].stem[4:]} to {files[-1].stem[4:]}\n")

con = duckdb.connect()
con.execute(f"create view raw as select * from read_csv('{RAW}', header = true, all_varchar = true, union_by_name = true)")

print("Rows per year")
print(con.sql("""
    select substr(created_date, 1, 4) as year, count(*) as rows
    from raw group by 1 order by 1
""").df().to_string(index=False))

print("\nStudied request types (0 rows = name in request_types.csv not found in the data)")
result = con.sql(f"""
    select t.sr_type, t.short_label, count(r.sr_type) as rows
    from read_csv('{TYPES}', header = true) t
    left join raw r using (sr_type)
    group by all
    order by rows desc
""").df()
print(result.to_string(index=False))

missing = result.loc[result["rows"] == 0, "sr_type"].tolist()
print(f"All {len(result)} types found." if not missing else f"NOT FOUND: {missing}")
