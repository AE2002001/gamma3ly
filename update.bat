@echo off
rem Pull fresh in-stock prices from the stores, then rebuild the page data.
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
python scrape.py
python parts.py
echo.
echo Done. Open docs\index.html (or run the "pc-builder" preview).
echo To put the new prices on the website too: git add docs/data.js ^& git commit -m prices ^& git push
