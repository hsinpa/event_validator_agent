---
name: load-event-market-data
description: Load and validate event and market data CSVs. Parses dates, checks for missing values, confirms schema, and reports data quality issues. Must complete before any analysis begins
---

### Purpose
Load both CSV files into memory and confirm they are clean, complete, and compatible before any downstream analysis.

### Inputs
./data/candidate/events.csv — event log
./data/candidate/market_data.csv — OHLCV market data

### Required Outputs (all must be reported before this skill is "done")
1. Schema confirmation for both files
2. Row counts
3. Date range coverage
4. Data quality issues (if any)
5. Event-to-market overlap check

---

## Step-by-Step Instructions

### Step 1: Load events.csv

```python
import pandas as pd

events = pd.read_csv('./data/candidate/events.csv')
```

- Confirm it has at least two columns: one for Date, one for Event
- Parse the date column to `datetime64`
- Report: number of events, date range, any rows with missing/unparseable dates

**If the file fails to load or has unexpected structure:**
→ STOP. Show the first 5 rows as-is and ask the user to confirm which columns are date and description.

### Step 2: Load market_data.csv
Load all csv under folder './data/candidate/future-days'
Combine them into a single pandas.Dataframe

- Expected columns: `date`, `open`, `close`, `high`, `low`, `volume`
- Parse `date` to `datetime64`
- Confirm numeric types for OHLCV columns

### Step 3: Overlap Check

For each event date, check:
- Does the event date fall within the market data date range?
- Are there at least some trading days within ±15 days of each event?

Flag any events that have insufficient market data coverage.

### Step 4: Report to User

Format your report like this:

```
## Data Loading — Complete

### events.csv
- Rows: [N]
- Date range: [min] to [max]
- Issues: [none / list of issues]

### market_data.csv
- Rows: [N]
- Date range: [min] to [max]
- Trading days: [N unique dates]
- Missing values: [summary]
- Issues: [none / list of issues]

### Overlap Check
- [N] of [M] events have sufficient market data coverage
- Events with insufficient data: [list, if any]

→ Data looks [good / has issues]. Shall I proceed to trend computation?
```

## Do NOT
- Do NOT compute any trends, regressions, or analysis in this phase
- Do NOT search the web in this phase
- Do NOT skip reporting even if everything looks fine — always show the summary