import pandas as pd

tickers = ["AMZN", "GOOGL", "NVDA", "INTC", "MSFT"]

from sqlalchemy import create_engine

import os
DB_URL = os.environ["DB_URL"]
engine = create_engine(DB_URL)

def fetch_prices(ticker):

    url = f"https://stooq.com/q/d/l/?s={ticker}.us&i=d"
    try:
        max_date = pd.read_sql(
    "SELECT MAX([date]) AS MaxDate FROM dbo.stock_prices WHERE ticker = %s",
    con=engine,
    params=(ticker.upper(),))["MaxDate"].iloc[0]
    except Exception as e:
        print(e)
        max_date = None
    df = pd.read_csv(url)
    df.columns = [c.lower() for c in df.columns]
    df["date"] = pd.to_datetime(df['date'])
    df["ticker"] = ticker.upper()
    df = df[["ticker", "date", "open", "high", "low", "close", "volume"]]
    if max_date is not None and pd.notna(max_date):
        df = df[df["date"] > max_date]
    print(ticker, len(df))
    return df

df = pd.concat([fetch_prices(ticker) for ticker in tickers], ignore_index=True)
print(df.head())

if not df.empty:
    df.to_sql("stock_prices", con=engine, if_exists="append", index=False)


