# Time Series Viewer
Load a time-series CSV and see a date-aggregated chart with simple KPIs. The app runs inside your web browser on your own computer, and your data never leaves it.


## Features
<img src="Screenshot.png" alt="Time Series Viewer" width="500" align="left">
- Upload any CSV, or use the bundled sample data (U.S. retail sales, health & personal care stores).

- Auto-detects the date column and a numeric value column. The sidebar lists only date or time columns for the date and only numeric columns for the value.
  
- Date range picker and Auto / Daily / Weekly / Monthly / Quarterly / Yearly granularity. Only granularities at or coarser than how often the data is recorded are offered, so monthly data is never split into mostly-empty weeks.
  
- Aggregate each period by Sum or Average.
  
- Highlights cards: Total, average per period, Max and Min, with the period each falls in.
  
- Chart with currency formatting in USD (toggle off for non-currency data) and a dashed average line.
  
- Optional table of the filtered rows and a download of the aggregated data as CSV.

<br clear="right">

## How to run it
1. Install [Python 3.10+](https://www.python.org/downloads/) if you don't have it. It's only used for its built-in web server; no packages are installed. On Windows, tick **Add Python to PATH**.
2. On GitHub click **Code → Download ZIP** and unzip it. On Windows, unzip it to a folder that **isn't synced by OneDrive** (for example `C:\Users\<you>\Projects`).
3. Start it:
   - **Windows:** double-click `run_in_browser.bat`
   - **Mac:** double-click `run_in_browser.command` (the first time, right-click it and choose **Open**)
4. Your browser opens at **http://localhost:8765**. The first load takes 20–60 seconds while Python loads in the browser.
5. To stop, close the black command window (Windows) or the Terminal window (Mac).

## Using your own data
- The CSV needs a **header row**, at least one **date or time column** and at least one **numeric column**.
- Dates in most common formats (`2025-01-31`, `01/31/2025`, `2025-01-31 14:30`, …) are recognised. A column counts as a date column when at least 80% of its values read as dates. If no column qualifies, the app says so.
- Numbers with thousands separators (`1,234.56`) are read automatically. Values with currency symbols (`$1,234`) are treated as text, so remove the symbol first.
- If the value column's name contains "million", "billion" or "thousand", values are shown with an M / B / K suffix.
- Uploads are limited to 200 MB. Everything is processed in the browser, so very large files are slow.

## How the numbers are calculated
- **Periods** are labelled by their start: weeks start on Monday, and months, quarters and years start on the 1st.
- **Sum** adds the values in each period. **Average** averages the raw values in each period.
- **Empty periods** (no data at all) are skipped, not counted as zero.
- **Total** is the sum of all values in the selected date range (shown for Sum only).
- **Avg per period**, **Max** and **Min** are taken from the period values on the chart, not from individual rows.
- **Partial periods:** the first and last period can cover only part of their span, which makes their Sum look low. For example, the sample data ends in October 2025, so the 2025 yearly total covers 10 months.

## Limits
- One value column is charted at a time, and files with a category column (e.g. region) are summed across all categories.
- An internet connection is needed every time the app loads, to fetch the in-browser Python engine. It doesn't work offline.
- It uses port 8765, so only one copy can run at a time.
- The Mac launcher hasn't been tested yet.

## Design notes
- **Why it runs in the browser:** the app uses [stlite](https://github.com/whitphx/stlite), which runs Python and Streamlit inside the browser (WebAssembly). Nothing is installed on the computer, which avoids Windows security policies (Application Control / Smart App Control) that block compiled Python libraries such as pandas.
- **Privacy and security:** the launcher's web server only listens on your own computer (127.0.0.1), so nobody else on your network can reach it. Uploaded files are read by the browser and never sent anywhere.
- **Pinned dependency:** stlite is pinned to version **1.14.0** and loaded from the jsDelivr CDN (a public file host), in `index.html`. If that version stops being available, the app won't load. To update it, change `1.14.0` in both lines of `index.html` and test. Streamlit and pandas come bundled with stlite; Plotly is installed in the browser at start-up (the `requirements: ["plotly"]` line in `index.html`).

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
- `TimeSeriesExplorer.py`: the app (Streamlit code, run in the browser by stlite). The file name is kept from the original Time Series Explorer.
- `index.html`: loads the in-browser Python engine and starts the app. It must stay in the same folder as the other files.
- `run_in_browser.bat` / `run_in_browser.command`: launchers for Windows / Mac
- `RetailSalesHealthPersonalCare.csv`: sample data

## Data source
U.S. Census Bureau, Advance Retail Sales: Health and Personal Care Stores [RSHPCSN], retrieved from FRED, Federal Reserve Bank of St. Louis; https://fred.stlouisfed.org/series/RSHPCSN, January 1, 2026. Values are in millions of dollars.

## License
MIT License. See [LICENSE](LICENSE).

## Updates
**v2.0 (2026-12-12)**
- Runs in the browser only. Added `index.html` (loads the in-browser Python engine) and the launchers `run_in_browser.bat` (Windows) and `run_in_browser.command` (Mac).
- Removed `requirements.txt`: no Python packages are installed any more. The old `streamlit run` method is no longer supported.
- Fixed a crash with pandas 3 when using Monthly, Quarterly or Yearly granularity.
- Fixed wrong Min and Average values when Weekly or Daily granularity was used on monthly data (empty periods were counted as zero).
- Date column list now shows only date or time columns.
- Redesigned layout: renamed to Time Series Viewer, file upload moved to the top of the sidebar, KPIs in cards (Total, Avg, Max, Min), chart height lined up with the cards.
- Added Sum / Average choice, a currency on/off toggle and a CSV download of the aggregated data.

**v1.0 (2026-01-03)**
- First release as Time Series Explorer.
