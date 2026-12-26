from datetime import date
from pathlib import Path

import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt

STARTING_BALANCE = 100_000.0

BASE_DIR = Path(__file__).parent
TRADES_FILE = BASE_DIR / "Trades.csv"
EQUITY_FILE = BASE_DIR / "Equity_History.csv"

STOCKS = {
        'Apple':'aapl',
        'Microsoft':'msft',
        'Nvidia':'nvda', 
        'Amazon':'amzn', 
        'Meta':'meta'
}

PERIODS = {
    "Day": "1d",
    "Month": "1mo",
    "Year": "1y",
    "10 Years": "10y",
    "Max": "max",
}

def has_data(path):
    return path.exists() and path.stat().st_size > 0

def getPrice(name):
    history = yf.Ticker(name).history(period='1d')
    if not history.empty:
        return history['Close'].iloc[-1]

def loadLog():
    if TRADES_FILE.exists() and TRADES_FILE.stat().st_size > 0:
        return pd.read_csv(TRADES_FILE)
    return pd.DataFrame({
        'Date':pd.Series(dtype='object'),
        'Stock':pd.Series(dtype='object'),
        'Qty':pd.Series(dtype='int64'),
        'Side':pd.Series(dtype='object'),
        'Price':pd.Series(dtype='float64')
    })

def addTrade(Stock, Side, Qty, Price):
    row = pd.DataFrame([[date.today().isoformat(), Stock, Qty, Side, Price]],
                       columns=["Date", "Stock", 'Qty', 'Side', "Price"])
    row.to_csv(TRADES_FILE, mode='a', header=not has_data(TRADES_FILE), index=False)

def sign(log):
    return log['Side'].map({'Sell': -1, 'Buy': 1})

def getHoldings(log):
    held = (log['Qty']*sign(log)).groupby(log['Stock']).sum()
    return held[held > 0]

def getCash(log):
    return STARTING_BALANCE - (log['Qty']*log['Price']*sign(log)).sum()

def getAssets(holdings):
    return sum(getPrice(Stock) * qty for Stock, qty in holdings.items())

def EquityTracker(cash, assets, equity):
    row = pd.DataFrame([[date.today().isoformat(), cash, assets, equity]], columns=["Date", "Cash", "Assets", "Equity"])
    row.to_csv(EQUITY_FILE, mode="a", header=not has_data(EQUITY_FILE), index=False)
    history = pd.read_csv(EQUITY_FILE)
    return history.drop_duplicates(subset="Date", keep="last")

def askStock():
    name = input('Pick a stock: ').strip().title()
    if name not in STOCKS.keys():
        print(f'{name} isnt available')
        return None
    return STOCKS[name]

def askQty(limit):
    quantity = int(input(f'You can trade up to {limit} shares. How many? '))
    if not 1 <= quantity <= limit:
        print("Boiii you can't afford that")
        return None
    return quantity

def stockList():
    for i in STOCKS:
        print(i)

def stockData():
    name = askStock()
    if name is None:
        return
    ticker = yf.Ticker(name)
    choice = input("What kind of data? [Description] [Environmental Impact] [Price History] ").strip().title()

    if choice == 'Description':
        print(ticker.info.get('longBusinessSummary', 'Summary not available'))
    elif choice == 'Environmental Impact':
        print(ticker.sustainability)
    elif choice == 'Price History':
        time_frame = input('Choose a timeframe: [Day] [Month] [Year] [10 Years] [Max] ').strip().title()
        if time_frame not in PERIODS:
            print('Idk ngl')
            return
        history = ticker.history(period=PERIODS[time_frame])
        print(history)
        average = (history['High'] + history['Low']) / 2
        average.plot(kind='line', title=f"{name} price over {time_frame}")
        plt.show()
    else:
        print('Pick one of the options duh')

def buy():
    stock = askStock()
    if stock is None:
        return
    price = getPrice(stock)
    cash = getCash(loadLog())
    max_shares = int(cash // price)
    if max_shares < 1:
        print(f"Not enough cash. {stock} costs ${price:,.2f} and you have ${cash:,.2f}.")
        return
    print(f"{stock} is ${price:,.2f} per share.")
    quantity = askQty(max_shares)
    if quantity is None:
        return
    addTrade(stock, "Buy", quantity, price)
    print(f"Bought {quantity} {stock} at ${price:,.2f}.")

def sell():
    stock = askStock()
    if stock is None:
        return
    owned = getHoldings(loadLog()).get(stock, 0)
    if owned < 1:
        print(f"You don't own any {stock}.")
        return
    price = getPrice(stock)
    print(f"{stock} is ${price:,.2f} per share.")
    quantity = askQty(int(owned))
    if quantity is None:
        return
    addTrade(stock, "Sell", quantity, price)
    print(f"Sold {quantity} {stock} at ${price:,.2f}.")

def show_portfolio():
    log = loadLog()
    holdings = getHoldings(log)
    if holdings.empty:
        print("You don't own any stocks yet.")
        return
    table = pd.DataFrame({
        "Shares": holdings,
        "Price": [getPrice(s) for s in holdings.index],
    })
    table["Value"] = table["Shares"] * table["Price"]
    print(table.round(2))


def balance():
    log = loadLog()
    cash = getCash(log)
    assets = getAssets(getHoldings(log))
    equity = cash + assets

    print(f"Starting balance: ${STARTING_BALANCE:,.2f}")
    print(f"Cash:             ${cash:,.2f}")
    print(f"Assets:           ${assets:,.2f}")
    print(f"Equity:           ${equity:,.2f}")
    print(f"Profit/Loss:      ${equity - STARTING_BALANCE:,.2f}")

    history = EquityTracker(cash, assets, equity)
    history["Date"] = pd.to_datetime(history["Date"])
    history.set_index("Date")["Equity"].plot(marker="o", title="Equity over time")
    plt.ylabel("Dollars")
    plt.show()

def main():
    commands = {
        "Stock List": stockList,
        "Stock Data": stockData,
        "Buy": buy,
        "Sell": sell,
        "Portfolio": show_portfolio,
        "Balance": balance,
    }
    options = " ".join(f"[{name}]" for name in commands) + " [Quit]"
    while True:
        command = input(f"\nWhat would you like to do? {options} ").strip().title()
        if command == "Quit":
            break
        if command not in commands:
            print("Unknown command.")
            continue
        try:
            commands[command]()
        except Exception as error:  # e.g. no internet connection
            print(f"Something went wrong: {error}")

main()