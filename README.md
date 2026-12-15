# Time Series Explorer
Load a time-series CSV to see a chart by date with key stats. It runs in your web browser on your own computer, and your data never leaves it.

<p align="center">
  <img src="Screenshot.png" alt="Time Series Explorer" width="850">
</p>

## Features
- Upload a CSV or use the sample data (U.S. retail sales, health and personal care stores).
- Finds the date and value columns automatically. Change either one in the sidebar.
- Pick a date range and view by day, week, month, quarter or year, or let Auto choose. Only options that fit the data are shown.
- Sum or average each period.
- Highlight cards: Total, Average, Max and Min.
- Chart in USD (can be turned off) with an average line.
- View the filtered data and download the results as a CSV.

## How to run it
1. Install [Python 3.10+](https://www.python.org/downloads/) if needed. It's only used to run a small local web server. On Windows, check **Add Python to PATH**.
2. Download the repo (**Code → Download ZIP**) and unzip it to a folder that isn't synced by OneDrive.
3. Double-click `run_in_browser.bat` (Windows) or `run_in_browser.command` (Mac; the first time, right-click it and choose **Open**).
4. The app opens at http://localhost:8765. The first load takes 20–60 seconds.
5. Close the command window to stop it.

## Using your own data
- The file needs a header row, a date column and a number column.
- Common date formats work: `2025-01-31`, `01/31/2025`, `2025-01-31 14:30`.
- `1,234.56` works, but `$1,234` doesn't. Remove the `$` first.
- Column names with "million", "billion" or "thousand" get an M, B or K suffix.
- Max upload is 200 MB. Large files are slower because everything runs in the browser.

## How the numbers are calculated
- Weeks start on Monday. Months, quarters and years start on the 1st.
- Periods with no data are skipped, not counted as zero.
- Total, Average, Max and Min use the period values shown on the chart.
- The first and last periods may be partial. The sample data ends in October 2025, so 2025 covers 10 months.

## Limits
- One value column is charted at a time, and files with a category column (e.g. region) are summed across all categories.
- Needs internet each time it loads. It doesn't work offline.
- Only one copy can run at a time (port 8765).
- The Mac launcher hasn't been tested yet.

## Notes
- Python runs inside the browser using [stlite](https://github.com/whitphx/stlite), so nothing gets installed. This avoids Windows security blocks on packages like pandas.
- The local server only accepts connections from your own computer. Uploaded files aren't sent anywhere.
- The stlite version (1.14.0) is set in two lines of `index.html`. Change both to upgrade.
- To edit the app, change `TimeSeriesExplorer.py` and refresh the browser. Chart height is `CHART_HEIGHT` near the top of the file.

## Editing the app
- All app code is in `TimeSeriesExplorer.py`. Edit it, then refresh the browser tab while the launcher is running. The page always loads the current file, never a saved copy.
- Chart height is set by `CHART_HEIGHT` near the top of the file (620 pixels, set to line up with the Highlights cards).
- Spacing, sidebar width and KPI font sizes are set in the small style block near the top of the file.

## Quick troubleshooting
- **Stuck on "Loading…":** wait up to a minute on the first load, check your internet connection, and use a recent Chrome, Edge, Firefox or Safari.
- **Double-clicking `index.html` shows nothing:** that's expected. Start the app with the launcher, which serves the folder at localhost:8765.
- **"The app is already running from another window":** a copy is still running, possibly an older one. Close the other command window (Windows) or Terminal window (Mac) and start the launcher again.
- **Changes don't appear:** make sure only one launcher window is open, and that it's the one in the folder you edited.
- **Mac says the file can't be opened:** right-click `run_in_browser.command` → **Open** → **Open**.

## Files
- `TimeSeriesExplorer.py`: the app (original file name kept)
- `index.html`: starts the app in the browser; keep it with the other files
- `run_in_browser.bat` / `run_in_browser.command`: Windows / Mac launchers
- `RetailSalesHealthPersonalCare.csv`: sample data

## Data source
U.S. Census Bureau, Advance Retail Sales: Health and Personal Care Stores [RSHPCSN], retrieved from FRED, Federal Reserve Bank of St. Louis; https://fred.stlouisfed.org/series/RSHPCSN, January 1, 2026. Values are in millions of dollars.

## License
MIT License. See [LICENSE](LICENSE).

## Updates
**v2.0 (2026-12-12)**
- Runs in the browser. Added `index.html`, `run_in_browser.bat` and `run_in_browser.command`.
- Removed `requirements.txt` and the `streamlit run` option.
- Fixed a pandas 3 crash, and wrong Min and Average values on weekly or daily views of monthly data.
- Date column list shows only dates.
- New layout: renamed to Time Series Viewer, upload moved to the sidebar, KPI cards, chart height matched to the cards.
- Added Sum/Average, a currency toggle and CSV download.

**v1.0 (2026-01-03)**
- First release as Time Series Explorer.
