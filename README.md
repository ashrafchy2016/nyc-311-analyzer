# NYC 311 Complaints Analyzer

Loads NYC 311 service request data into a local SQLite database and answers common questions about complaint volume, geography, timing, and agency response. Output is a set of bar charts written to `charts/`.

## Dataset

NYC Open Data — [311 Service Requests from 2010 to Present](https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2010-to-Present/erm2-nwe9). This project uses 2024 data (filter `Created Date` between `01/01/2024` and `12/31/2024` before exporting CSV).

The `data/` directory is gitignored so the raw CSV is never committed.

## Setup

Requires Python 3.9+.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## How to run

**Step 1.** Download the CSV from [NYC Open Data](https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2010-to-Present/erm2-nwe9). In the UI, click **Filter**, add a condition on `Created Date` (`is between` `01/01/2024` and `12/31/2024`), then **Export → CSV**. Save as `data/311_data.csv`.

**Step 2.** Load the CSV into SQLite:

```bash
python 01_load_to_sqlite.py
```

This streams the CSV in 100k-row chunks, keeps six relevant columns, parses dates, and writes the `complaints` table to `nyc311.db`.

**Step 3.** Run the analysis:

```bash
python 02_run_queries.py
```

This executes five SQL queries, prints each result, and writes one bar chart per question to `charts/`.

## Questions answered

1. What are the top 10 complaint types by volume?
2. How are complaints distributed across boroughs?
3. What times of day generate the most complaints?
4. Which agencies receive the most complaints?
5. What is the average resolution time (hours) for the top 10 complaint types?

## Results

![Top 10 complaint types](charts/top_complaints.png)

![Complaints by borough](charts/by_borough.png)

![Complaints by hour of day](charts/by_hour.png)

![Top 10 agencies by volume](charts/by_agency.png)

![Average resolution time for top 10 complaint types](charts/avg_resolution.png)

## Tech stack

Python, pandas, SQLite, matplotlib
