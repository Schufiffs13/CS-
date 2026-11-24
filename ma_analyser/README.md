# M&A Analyser

**Problem:** When a company buys another company, do the shareholders of the
buyer earn more or less per share afterwards, and is the price fair?

**Solution:** A Streamlit app in which the user selects an acquirer and a
target, sets the takeover premium and the financing, and immediately sees

1. whether the deal increases (accretive) or decreases (dilutive) the
   acquirer's earnings per share (EPS), and up to which premium it pays off,
2. a "fair" P/E and share price of the target, estimated by a linear
   regression that we trained ourselves.

## How to run the app
```
pip install -r requirements.txt
streamlit run app.py
```

## Project structure
Each part of the app is in its own file, so that five people could work in
parallel. `app.py` imports the functions of the other files.

| File | Content | Owner |
|---|---|---|
| `app.py` | Streamlit interface: inputs, results, charts | Flurin |
| `finance.py` | deal calculations | Illia |
| `data.py` | collects the data via yfinance, saves and reads the CSV | Noelle |
| `ml_model.py` | linear regression for the fair P/E | Ivan |
| `test_finance.py` | automatic tests of the calculations | Laura |
| `data/companies.csv` | saved company data | Noelle |
| `requirements.txt` | Python packages the app needs | Laura |

## Functions and how the files work together
To make sure the files fit together, we agreed on the function names, their
inputs and their outputs before writing the code.

**Rules for all files**
- Percentages are always decimals: 30 % = 0.30
- All money amounts are in the same currency and unit (USD)
- A company is passed around as a dictionary with the keys
  `ticker, name, net_income, shares, price, revenue_growth, profit_margin`

**data.py**
- `fetch_and_save_data(tickers)`: collects the data via the yfinance API and saves it in `data/companies.csv`
- `get_company_list()`: list of all companies (ticker and name) for the dropdown menus
- `get_company_data(ticker)`: dictionary with the figures of one company
- `get_training_data()`: DataFrame with `ticker, pe, revenue_growth, profit_margin` for the ML model

**finance.py**
- `analyse_deal(acquirer, target, premium, stock_share, interest_rate, tax_rate, synergies)`:
  main function for `app.py`. Runs all calculation steps and returns one
  dictionary with the keys `eps_before, offer_price, purchase_price, stock_part,
  cash_part, new_shares, financing_cost, combined_income, shares_after,
  eps_after, accretion`.
  `accretion` is `None` if the acquirer's EPS is zero or negative, the app then shows a warning.
- `premium_sensitivity(...)`: DataFrame with the columns `premium, accretion` for every premium from 0 to 100 %, used for the line chart
- `break_even_premium(...)`: highest premium at which the deal is not dilutive
- Single steps, used by the functions above: `offer_price_per_share`,
  `acquisition_price`, `new_shares_issued`, `financing_cost`, `pro_forma_eps`,
  `accretion_dilution`
- `stock_share` is the part of the price paid in new shares (1.0 = only shares, 0.0 = only cash)

**ml_model.py**
- `train_model(training_data)`: returns the trained model and its R2 on the test data
- `fair_value(model, company)`: dictionary with `fair_pe` and `fair_price`

## Data
The company data is collected via the yfinance API (Yahoo Finance) with
`data.fetch_and_save_data()` and saved in `data/companies.csv`. The app reads
only from this file. This way the demo does not depend on an internet
connection, and everybody in the team calculates with the same numbers.
*(date of the data and list of companies: to be completed)*

## Testing
- **Automatic tests:** `python test_finance.py` checks the functions in
  `finance.py` with an example deal that we calculated by hand (the hand
  calculations are in the comments of the file). The tests use `unittest`
  in the same way as the course assignments.
- **Manual tests in the app:** *(scenarios and results to be completed in week 3)*

## Limitations
*(to be completed in week 3)*

## Use of generative AI
AI-generated code is cited in the source code, at the top of the file or
directly above the part concerned.
- Laura: the project structure, the function descriptions in `data.py` and
  `ml_model.py`, `test_finance.py` and the draft of this README were generated
  with Claude (Anthropic) on 20.11. and 23.11.2026 and reviewed by Laura.
- Illia (`finance.py`) and Flurin (`app.py`): see the citations in their files.
- *(Noelle, Ivan and the list of aids for the video: to be completed in week 3)*
