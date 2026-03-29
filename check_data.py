import pandas as pd
import glob
import os
import sys

# Step 1: Load events
events_path = './data/candidate/events.csv'
try:
    events = pd.read_csv(events_path)
    events['Date_parsed'] = pd.to_datetime(events['Date'], errors='coerce')
    missing_dates = events['Date_parsed'].isnull().sum()
    min_event_date = events['Date_parsed'].min().strftime('%Y-%m-%d')
    max_event_date = events['Date_parsed'].max().strftime('%Y-%m-%d')
    num_events = len(events)
    events_issues = []
    if missing_dates > 0:
        events_issues.append(f"{missing_dates} rows with missing or unparseable dates")
    if 'Date' not in events.columns or 'Event' not in events.columns:
        events_issues.append("Missing required 'Date' or 'Event' columns")
except Exception as e:
    print(f"Failed to load events.csv: {e}")
    sys.exit(1)

if not events_issues:
    events_issues = ["None"]

# Step 2: Load market data
market_dir = './data/candidate/future-days'
market_files = glob.glob(os.path.join(market_dir, '*.csv'))
market_dfs = []
for f in market_files:
    df = pd.read_csv(f)
    market_dfs.append(df)

if market_dfs:
    market_data = pd.concat(market_dfs, ignore_index=True)
    # the date might have timezone "+08:00"
    market_data['date_parsed'] = pd.to_datetime(market_data['date'], errors='coerce', utc=True).dt.tz_convert(None).dt.normalize()
    
    min_market_date = market_data['date_parsed'].min().strftime('%Y-%m-%d')
    max_market_date = market_data['date_parsed'].max().strftime('%Y-%m-%d')
    num_market_rows = len(market_data)
    num_unique_dates = market_data['date_parsed'].nunique()
    
    missing_summary = market_data.isnull().sum().to_dict()
    missing_desc = ", ".join([f"{k}: {v}" for k, v in missing_summary.items() if v > 0])
    if not missing_desc:
        missing_desc = "None"
        
    market_issues = []
    required_market_cols = ['date', 'open', 'close', 'high', 'low', 'volume']
    for col in required_market_cols:
        if col not in market_data.columns:
            market_issues.append(f"Missing column '{col}'")
            
    # Check numeric types
    for col in ['open', 'close', 'high', 'low', 'volume']:
        if col in market_data.columns and not pd.api.types.is_numeric_dtype(market_data[col]):
            market_issues.append(f"Column '{col}' is not numeric")

else:
    print("No market data found.")
    sys.exit(1)

if not market_issues:
    market_issues = ["None"]

# Step 3: Overlap Check
sufficient_count = 0
insufficient_events = []

trading_dates = set(market_data['date_parsed'].dropna())

for idx, row in events.iterrows():
    ev_date = row['Date_parsed']
    ev_desc = row.get('Event', f"Row {idx}")
    if pd.isnull(ev_date):
        insufficient_events.append(f"{ev_desc} (Invalid Date)")
        continue
        
    start = ev_date - pd.Timedelta(days=15)
    end = ev_date + pd.Timedelta(days=15)
    
    overlap = market_data[(market_data['date_parsed'] >= start) & (market_data['date_parsed'] <= end)]
    overall_start = market_data['date_parsed'].min()
    overall_end = market_data['date_parsed'].max()
    
    if ev_date < overall_start or ev_date > overall_end:
        insufficient_events.append(f"{ev_desc} (Out of range {overall_start.strftime('%Y-%m-%d')} to {overall_end.strftime('%Y-%m-%d')})")
    elif len(overlap) == 0:
        insufficient_events.append(f"{ev_desc} (No trading days within +/- 15 days)")
    else:
        sufficient_count += 1
        
print("## Phase 1: DATA LOADING & VALIDATION — Complete\n")
print(f"**Event:** All Events")
print("**Key Findings:**")
print("### events.csv")
print(f"- Rows: {num_events}")
print(f"- Date range: {min_event_date} to {max_event_date}")
print(f"- Issues: {', '.join(events_issues)}")
print("\n### market_data.csv")
print(f"- Rows: {num_market_rows}")
print(f"- Date range: {min_market_date} to {max_market_date}")
print(f"- Trading days: {num_unique_dates}")
print(f"- Missing values: {missing_desc}")
print(f"- Issues: {', '.join(market_issues)}")
print("\n### Overlap Check")
print(f"- {sufficient_count} of {num_events} events have sufficient market data coverage")
if insufficient_events:
    print("- Events with insufficient data: ")
    for ie in insufficient_events:
        print(f"  - {ie}")
else:
    print("- Events with insufficient data: None")
print("\n**Status:** Ready to proceed to Phase 2: TREND COMPUTATION")
