# First draft

**Live page: https://sanh2o.github.io/canada-first-draft/**

How much do Canada's first economic figures change? Every first figure for payroll jobs and monthly GDP since 2015, against the same month a year later.

- **Jobs:** 90 of 118 months were revised up within a year, by 9,300 jobs a month on average (95% range 6,100 to 12,100). Without March 2020 to December 2021: 13,200 first, 23,100 a year later. Practically all of the average correction comes with the next monthly release.
- **GDP:** no lean. Average move +0.01 points (range -0.02 to +0.03), typical move 0.12 points.

Corrections are normal practice, not mistakes. The page shows that first counts run low, not why.

## Rebuild
The page and its tests need only Node: `node --test tests/study.test.mjs`, then `python3 -m http.server -d web`.

From the source data (Python 3, no packages):
1. Download the zips listed in `pipeline/sources.json` into `~/canadadata/raw/statcan_realtime/`. Only 36100491 and 14100331 are used (0.9 GB).
2. `pipeline/extract.sh`, then `python3 -I pipeline/revisions.py && python3 pipeline/export.py`.
3. `python3 -I tests/recount.py` recounts the headline by a separate route.

## Left out
The other three downloaded tables (payroll table 14-10-0332, current account, core inflation), provinces (these tables are Canada only), and the Labour Force Survey.

Source: Statistics Canada, tables 14-10-0331 and 36-10-0491, Statistics Canada Open Licence. This does not constitute an endorsement by Statistics Canada of this product. Code MIT, text and derived figures CC BY 4.0.
