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
| `data/companies.csv` | saved company data (table) | Noelle |
| `ml_model.py` | linear regression for the fair P/E | Ivan |
| `test_ml.py` | script that trains the model and prints the result for one company | Ivan |
| `test_finance.py` | automatic tests of the calculations | Laura |
| `requirements.txt` | Python packages the app needs | Laura |

*Status 27.11.2026: `data.py`, `finance.py` and `ml_model.py` work together
(checked with all 60 companies). `app.py` does not call the other files yet.
The notebook and the SQLite database of 21.11. were replaced by `data.py` and
the new CSV and are no longer in this folder (to be confirmed by Noelle).*

## Functions and how the files work together
To make sure the files fit together, we agreed on the function names, their
inputs and their outputs before writing the code.

**Rules for all files**
- Percentages are always decimals: 30 % = 0.30
- All money amounts are in US dollars (whole dollars, not millions), and the
  number of shares is the plain number of shares
- A company is passed around as a dictionary with the keys
  `ticker, name, net_income, shares, price, revenue_growth, profit_margin`

**data.py**
- `fetch_and_save_data(tickers)`: collects the data via the yfinance API and saves it in `data/companies.csv`
- `get_company_list()`: list of all companies (ticker and name) for the dropdown menus
- `get_company_data(ticker)`: dictionary with the figures of one company (`None` if the ticker is not in the table)
- `get_training_data()`: DataFrame with `ticker, pe, revenue_growth, profit_margin` for the ML model
- `TICKERS` and `DEMO_PAIRS`: the list of the 60 companies and six example deals for the demo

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
- `fair_value(model, company)`: dictionary with `fair_pe` and `fair_price`.
  It stops with a `ValueError` if the EPS or the estimated P/E is zero or
  negative, so `app.py` has to catch this case.

## Data
The company data is collected via the yfinance API (Yahoo Finance) with
`data.fetch_and_save_data()` and saved in `data/companies.csv`. The app reads
only from this file. This way the demo does not depend on an internet
connection, and everybody in the team calculates with the same numbers.

- Date of the data: 27.11.2026 (collected by Noelle)
- 60 companies of the S&P 500 from 11 sectors (list `TICKERS` in `data.py`)
- Columns: `ticker, name, sector, price, shares, net_income, eps, pe,
  revenue_growth, profit_margin, fetch_date, usable_for_ml`
- `shares` is Yahoo's field `impliedSharesOutstanding`, which counts all share
  classes of a company (needed e.g. for Alphabet)
- `usable_for_ml` marks the companies that are used to train the ML model:
  the P/E must be below 100 (58 of the 60 companies)
- Data check in `fetch_and_save_data`: net income divided by the number of
  shares is compared with the EPS reported by Yahoo. On 27.11.2026 no company
  differed by more than 10 %.

*Open point (27.11.2026): the final date of the data is still to be decided,
because every new download changes all numbers.*

## Testing
- **Automatic tests:** `python test_finance.py` checks the functions in
  `finance.py` with an example deal that we calculated by hand (the hand
  calculations are in the comments of the file). The tests use `unittest`
  in the same way as the course assignments.
- `python test_ml.py` (Ivan): trains the model and prints R2 and the fair value
  of one company. *(Status 27.11.2026: the script looks for `companies.csv`
  next to itself and has to be adjusted to `data/companies.csv`.)*
- **Check of the whole chain (27.11.2026):** the functions of `data.py`,
  `finance.py` and `ml_model.py` were run together for all 60 companies and
  all 3540 possible deals without errors. This check was done with Claude,
  see "Use of generative AI".
- **Manual tests in the app:** *(scenarios and results to be completed in week 3)*

## Limitations
*(to be completed in week 3, notes so far)*
- The data is a snapshot of one day (27.11.2026), share prices change daily.
- The app calculates EPS as net income divided by the number of shares. This
  differs slightly from the EPS reported by Yahoo (up to about 6 % in our
  data of 27.11.2026).
- There is no company with a loss in the data of 27.11.2026. If the acquirer
  made a loss, the change of EPS in % could not be calculated (`accretion` is
  `None`), and `fair_value` stops with an error for a company with a loss.
- ML model *(status 27.11.2026, to be completed by Ivan)*: with the data of
  27.11.2026 the R2 on the test companies is slightly negative (about -0.04).
  Revenue growth and profit margin alone explain the P/E only weakly, so the
  fair prices are rough estimates.

## Use of generative AI
We followed the HSG guidelines "Writing with AI" and slides 9 and 10 of the
project task. AI-generated code is cited in the source code, at the top of
the file or directly above the part concerned.

**AI-generated content in this submission**
- Laura: the project structure (function names, inputs and outputs in
  `data.py` and `ml_model.py`, and the function descriptions in `data.py`),
  `test_finance.py`, the team note `00_READ_ME_FIRST.txt` and the draft of
  this README were generated with Claude (Anthropic, 2026) on
  20.11., 23.11., 25.11. and 27.11.2026 and reviewed by Laura. The prompts and
  answers are documented in the chat history.
- Illia (`finance.py`) and Flurin (`app.py`): see the citations in their files.
- Noelle (`data.py`): the code inside the functions was written by Noelle with
  Claude as an aid (explanations). Code that goes beyond the lectures was
  generated by Claude and is marked `[Claude]` in the file, see the citation
  at the top of the file.
- Ivan (`ml_model.py`): the ML implementation was developed with assistance
  from ChatGPT (OpenAI) on 27.11.2026, see the citation in his file.
  *(`test_ml.py` has no AI note yet: to be completed by Ivan)*

**List of aids** (also shown in the video)

| Aid / Tool | Used by | Purpose |
|---|---|---|
| Claude (Anthropic) | Laura | understanding the task and the finance concept, planning the project structure, checking that the files of the team fit together, checking the delivered data and files on 25.11. and 27.11.2026 (missing values, consistency of the figures, trial calculation of the demo deals with `finance.py`, trial run of a regression, test of the whole chain data, calculation and model), wording of team messages |
| Claude (Anthropic) | Illia | structure of `finance.py` and correction of mistakes in the code *(from the citation in his file, to be confirmed by Illia)* |
| Claude (Anthropic) | Flurin | help with the structure and with single lines of `app.py` (index of the selectbox, `step`, f-string) and with errors *(from the comments in his file, to be confirmed by Flurin)* |
| Streamlit cheat sheet | Flurin | slider in `app.py` *(from the comment in his file, to be confirmed by Flurin)* |
| Claude (Anthropic) | Noelle | explanations while writing `data.py`, and the code that goes beyond the lectures (marked `[Claude]`) *(from the citation in her file, to be confirmed by Noelle)* |
| ChatGPT (OpenAI) | Ivan | implementation of the ML model in `ml_model.py` *(from the citation in his file, purpose to be confirmed by Ivan)* |
| *(further aids: to be completed in week 3)* | | |

**References**

Anthropic. (2026). *Claude* (Opus 5.5, Sonnet 5.5 and Fable 5.2) [Large language model]. https://claude.ai

OpenAI. (2026). *ChatGPT* [Large language model]. https://chatgpt.com

*(The Claude versions are the ones used by Laura. Versions used by the other
members and the ChatGPT version used by Ivan: to be completed.)*
