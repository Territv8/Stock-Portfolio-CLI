#Gives an assortment of stocks
#Data on each stock
#   -What their company does
#   -Last few prices in a given time frame
#   -percentage growth
#   -envormental effects
#Allows you to buy and hold stocks as well as sell them
#Given a capital, it used that capital and calculate P&L

import os
import csv
import yfinance as yf
import Validate as vl

Apple = yf.Ticker('aapl')
Microsoft = yf.Ticker('msft')
Nvidia = yf.Ticker('nvda')
Amazon = yf.Ticker('amzn')
Meta = yf.Ticker('meta')

stocks = {
        'Apple':Apple,
        'Microsoft':Microsoft,
        'Nvidia':Nvidia, 
        'Amazon':Amazon, 
        'Meta':Meta
        }

base = os.path.dirname(__file__)
with open(os.path.join(base, "Capital.csv"), "r") as bal:
    reader = csv.reader(bal)
    row = list(reader)
    column = row[0]
    balances = {
        "starting_balance":float(column[0]),
        "current_balance":float(column[1]),
        "assets":float(column[2]),
        "equity":float(column[1]) + float(column[2]),
        "P&L":(float(column[1]) + float(column[2])) - float(column[0])
    }

with open(os.path.join(base, "Portfolio.csv"), "r") as port:
    reader = csv.reader(port)
    row = list(reader)
    header = row[0]
    info = row[1:]

if len(info) >= 1:
    bought = {}
    for i in info:
         stock = i[0]
         bought[stock] = {}
         for i1, i2 in enumerate(header[1:], start=1):
             bought[stock][i2] = i[i1]

def current_price(stock):
    return int(stocks[stock].history('1d')['Close'].iloc[-1])

x = 0
y = 0
z = 0
for i in bought:
    x = balances["starting_balance"]
    y -= (float(bought[i]["Bought Price"])*float(bought[i]["Quantity"]))
    z += (current_price(i)*float(bought[i]['Quantity']))
with open(os.path.join(base, "Capital.csv"), "w") as bal:
    writer = csv.writer(bal)
    y = balances["starting_balance"] + y
    for i in bought:
        if bought[i]["Sold"] == "Yes":
            y += int(bought[i]["Sold Price"])*int(bought[i]["Quantity"])
    stuff = [str(x), str(y), str(z)]
    writer.writerow(stuff)

with open(os.path.join(base, "Capital.csv"), "r") as bal:
    reader = csv.reader(bal)
    row = list(reader)
    column = row[0]
    balances = {
        "starting_balance":float(column[0]),
        "current_balance":float(column[1]),
        "assets":float(column[2]),
        "equity":float(column[1]) + float(column[2]),
        "P&L":(float(column[1]) + float(column[2])) - float(column[0])
    }

def main(command=None):
    action = {
            "Stock List":stock_list,
            "Stock Data":stock_data,
            "Buy":buy,
            "Sell":sell,
            "Balance":balance,
            "Portfolio":portfolio
            }
    if command == None:
        command = vl.validate("What would you like to do?: [Stock List] [Stock Data] [Buy] [Sell] [Balance] [Portfolio] ", action, message="Please pick one of the given options.")
    return action[command]()

def stock_list():
    for i in stocks:
        print(i)
    

def stock_data():
    company = vl.validate("Choose a company from given list. [Exit] to look back at list: ", stocks, "Exit")
    if company == "Exit":
        return main("Stock List")
    action = {
                "Company Description":stocks[company].info['longBusinessSummary'],
                "Environmental Impact":stocks[company].sustainability,
                "Price History":...
                    }
    command = vl.validate("What kind of data?: [Company Description] [Environmental Impact] [Price history] ", action, message="Please pick one of the given options.")
    if command == "Price History":
        interval = {
                        'Day':"1d",
                        "Month":"1mo",
                        "Year":"1y",
                        "10 Years":'10y',
                        'Max':'max'
                    }
        get_interval = vl.validate('Choose and interval: [Day] [Month] [Year] [10 Years] [Max] ', interval)
        print(stocks[company].history(interval[get_interval]))
    else:
        print(action[command])

def buy():
    stock = vl.validate("Pick a stock: ", stocks)
    limit = balances['current_balance']/current_price(stock)
    print(limit)
    quantity = vl.validate("How many shares: ", range(int(limit)), input_type='int')
    with open(os.path.join(base, "Portfolio.csv"), "a", newline='') as port:
        writer = csv.writer(port)
        stuff = [stock, str(current_price(stock)), quantity, "No", "..."]
        writer.writerow(stuff)
        

def sell():
    sold = vl.validate("Choose a stock to sell: ", bought, "Exit", message="Not in Portfolio")
    if sold == "Exit":
        main("Portfolio")
    amount = vl.validate("Choose a quantity: ", range(int(bought[sold]["Quantity"])+1), message="You have less than that gng", input_type="int")
    with open(os.path.join(base, "Portfolio.csv"), "r") as port:
        reader = csv.reader(port)
        row = list(reader)
        for i in row:
            if sold in i:
                e = int(i[2])
                if amount == e:
                    i[3] = "Yes"
                    i[4] = current_price(sold)
                elif amount < e:
                    i[2] = e - amount
                    temp = [i[0], i[1], str(amount), "Yes", str(current_price(sold))]
                    row.append(temp)
    with open(os.path.join(base, "Portfolio.csv"), "w", newline=None) as port1:
        writer = csv.writer(port1)
        for i in row:
            writer.writerow(i)

def balance():
    for i in balances:
        print(f"{i}: {balances[i]}")

def portfolio():
    for i in bought:
        print(f"Stock - {i}")
        for x in bought[i]:
            print(f"{x} - {bought[i][x]}")

main()