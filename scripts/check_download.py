"""Quick checks after the download: rows per year, and whether every studied request type was found.

Run from the repository folder:  python scripts/check_download.py
"""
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
"""))

print("Studied request types (a count of 0 means the name in request_types.csv doesn't match the data)")
result = con.sql(f"""
    select t.sr_type, t.short_label, count(r.sr_type) as rows
    from read_csv('{TYPES}', header = true) t
    left join raw r using (sr_type)
    group by all
    order by rows desc
""")
print(result)

missing = [row[0] for row in result.fetchall() if row[2] == 0]
print("All 12 types found." if not missing else f"NOT FOUND: {missing}")
