# Stock Portfolio Tracker – GUI Edition

A desktop stock portfolio tracking application built with Python, Tkinter and SQLite.

## Features
- Dashboard showing current portfolio value, total invested, profit/loss and number of holdings.
- Add, update and delete stock holdings.
- Portfolio table showing quantity, purchase price, current price, invested amount, current value and profit/loss.
- Saves holdings in a local SQLite database (`portfolio.db`) so data remains after closing the app.
- Sample current prices for AAPL, TSLA, GOOGL, MSFT, AMZN, NVDA and META.

## Requirements
- Python 3.8 or newer
- Tkinter (included with most standard Windows Python installations)
- SQLite (included with Python)
- No pip installation is normally required.

## Run on Windows
1. Extract the ZIP file.
2. Open the extracted `Stock_Portfolio_Tracker_GUI` folder in VS Code.
3. Open the terminal in that folder.
4. Run:

```powershell
py -3.11 main.py
```

If your `python` command uses the correct Python installation, this also works:

```powershell
python main.py
```

## How to use
1. Enter a stock symbol, quantity, purchase price and current price.
2. Click **Add holding**.
3. To edit, select a row in the table, change the fields, and click **Update selected**.
4. To remove a row, select it and click **Delete selected**.
5. Use **Use sample current price** to fill a sample price for a supported symbol.
6. Your portfolio is saved automatically in `portfolio.db` in the project folder.

## Important
- Prices are hardcoded sample values, not live stock-market prices.
- Update current prices manually to explore profit/loss calculations.
- This is an educational project, not investment advice.
