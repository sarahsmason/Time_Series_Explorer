@echo off
REM Double-click to run the Time Series Viewer inside your web browser.
REM Uses only Python's built-in web server, so nothing gets installed and no package DLLs
REM need to load (works even where Windows blocks pandas). Your CSV files stay on this computer;
REM an internet connection is needed to load the in-browser Python engine.
cd /d "%~dp0"

where py >nul 2>nul && (set "PY=py -3") || (set "PY=python")
%PY% --version >nul 2>nul
if errorlevel 1 (
  echo Python is needed to serve the page. Install it from https://www.python.org/downloads/
  pause
  exit /b 1
)

REM If an earlier copy is still running it would keep showing the old version
netstat -ano | findstr /R /C:":8765 .*LISTENING" >nul 2>nul
if not errorlevel 1 (
  echo The app is already running from another window, possibly an older copy.
  echo Close the other black window that says "Serving HTTP", then double-click this file again.
  pause
  exit /b 1
)

echo Opening http://localhost:8765 in your browser. The first load takes 20-60 seconds.
echo Close this window to stop.
start "" cmd /c "timeout /t 2 >nul & start http://localhost:8765/"
%PY% -m http.server 8765 --bind 127.0.0.1
