# Data Insight Studio

Upload a CSV and explore data through a Python standard-library backend and a responsive Chart.js frontend. No Python packages are needed.

## Run

```bash
python app.py
```

Open http://localhost:5000. Requires Python 3.10 or newer. Upload a UTF-8 CSV with a header row. Files are analyzed in memory and are not saved. Limit: 5 MB / 100,000 rows.

## Features

- Column types, missing counts, unique counts, and numeric statistics.
- Data preview and chart for the first numeric column.
- CSV input validation and clear errors.
