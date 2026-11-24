# AI citation: the structure of this file (function names, inputs, outputs and
# the descriptions) was generated with Claude (Anthropic) on 20.11.2026 and
# revised with Claude on 23.11.2026, prompted and reviewed by Laura Niklaus.
# The code inside the functions is written by the owner of this file.
"""Data module - owner: Noelle (& Illia).

How the data flows in our project:
1. fetch_and_save_data() collects the figures via the yfinance API and saves
   them in the file data/companies.csv. We run this once before the demo.
2. All other functions only READ from data/companies.csv.

Because of step 2 the app does not need an internet connection during the
demo (team decision, 23.11.2026). Step 1 is the part that shows that our
data comes from an API.

Rules:
- Percentages are decimals: 5 % = 0.05
- All money amounts are in the same currency and unit (USD)
"""


def fetch_and_save_data(tickers):
    """Collect the figures of all companies via yfinance and save them as CSV.

    Input:  tickers = list of ticker symbols, e.g. ["AAPL", "MSFT"]
    Output: nothing is returned, the file data/companies.csv is written
    """
    # Add your code here


def get_company_list():
    """Return all available companies for the dropdown menus in app.py.

    Output: list of dictionaries, one per company, e.g.
            [{"ticker": "AAPL", "name": "Apple"}, {"ticker": "MSFT", "name": "Microsoft"}]
    """
    companies = None
    # Add your code here (read data/companies.csv)

    return companies


def get_company_data(ticker):
    """Return the key figures of ONE company.

    Input:  ticker = ticker symbol as a string, e.g. "AAPL"
    Output: dictionary with exactly these keys:
            "ticker"          ticker symbol
            "name"            company name
            "net_income"      yearly net profit
            "shares"          number of shares outstanding
            "price"           current share price
            "revenue_growth"  e.g. 0.05 for 5 %
            "profit_margin"   e.g. 0.12 for 12 %
    """
    company = None
    # Add your code here (read data/companies.csv and pick the row of the ticker)

    return company


def get_training_data():
    """Return the data of 50-80 companies for training the ML model.

    Output: pandas DataFrame with the columns
            ticker, pe, revenue_growth, profit_margin
    """
    training_data = None
    # Add your code here

    return training_data
