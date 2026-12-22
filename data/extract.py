"""Cut the public complaint file down to what the benchmark needs.

    pip install duckdb
    unzip -p complaints.csv.zip | python data/extract.py

Source: CFPB Consumer Complaint Database, https://www.consumerfinance.gov/data-research/consumer-complaints/
Keeps closed complaints from May 2025 to September 2026 about the 13 companies with at least 4,000 complaints in
2025 that paid on more than 3% of them. Credit reporting complaints are left out."""
import duckdb

FROM, TO = "2025-05-01", "2026-09-30"

duckdb.sql(f"""
create table c as
select "Date received" as date, "Company" as company, "Product" as product, "Issue" as issue,
       coalesce("Sub-issue", '') as sub_issue,
       ("Company response to consumer" = 'Closed with monetary relief')::int as paid
from read_csv('/dev/stdin', header = true, all_varchar = true, quote = '"', escape = '"', parallel = false)
where "Company response to consumer" like 'Closed%' and "Product" not ilike '%credit report%'
  and "Date received" between '2025-01-01' and '{TO}'""")
duckdb.sql(f"""
copy (select * from c where date >= '{FROM}' and company in (
        select company from c where date < '2026-01-01' group by company
        having count(*) >= 4000 and avg(paid) > 0.03)
      order by date, company, product, issue, sub_issue, paid)
to 'data/complaints.csv.gz' (header, compression gzip)""")
print(duckdb.sql("select count(*) n, sum(paid) paid, count(distinct company) companies from 'data/complaints.csv.gz'"))
