# Data Insight Studio

Upload a CSV and explore data through a Flask and pandas backend and a responsive Chart.js frontend.

## Run

```bash
python -m venv .venv
# Activate the virtual environment for your shell
pip install -r requirements.txt
python app.py
```

Open http://localhost:5000. Upload a CSV with a header row. Files are analyzed in memory and are not saved. Limit: 5 MB / 100,000 rows.

## Features

- Column types, missing counts, unique counts, and numeric statistics.
- Data preview and chart for the first numeric column.
- CSV input validation and clear errors.
