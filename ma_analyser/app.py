#I used Anthropic Claude for helping with errors, structure, difficulties with f-string, and streamlit cheat sheet for slider, selectbox, number_input, metric
# AI usage: Claude (Anthropic) was used as a tutor while writing this file
# (explanations of Python/Streamlit concepts, hints, help with error messages).
# Written by Claude: the wording of some comments

"""M&A Analyser - Streamlit interface (owner: Flurin).

The app checks whether an acquisition increases (accretive) or decreases
(dilutive) the acquirer's earnings per share (EPS). The user selects an
acquirer, a target and the deal parameters in the sidebar. In addition, a
machine learning model estimates the target's fair P/E and fair share price.

Files used:
- data.py (Noelle): company data from data/companies.csv and ML training
  data from data/companies_extended.csv
- finance.py (Illia): deal calculation, premium sensitivity, break-even premium
- ml_model.py (Ivan): trains the regression model and estimates the fair value

Start: open the ma_analyser folder in the terminal and run: streamlit run app.py
"""
import streamlit as st
import finance
import data 
import ml_model 

# Page settings: title and icon in the browser tab, wide layout.
# Structure copied from the lecture example (rock, paper, scissors).
st.set_page_config(
    page_title ="Mergers and Acquisitions Analyser",
    page_icon =":bar_chart:",
    layout ="wide",
)

# Title, subtitle and description of the app
st.title("Mergers and Acquisitions Analyser")
st.header("Do the acquirer's earnings per share rise (accretive) or fall (dilutive) after the takeover?")
st.write("""This application checks whether an acquisition increases or decreases the acquirer's earnings per share (EPS). Select an acquirer and a target, 
then adjust the takeover premium and the financing mix. In addition, 
a machine learning model estimates the target's fair price-to-earnings ratio (P/E) 
and shows whether its current share price looks cheap or expensive.""") # Description of the app what it does
st.caption("Data: Yahoo Finance via the yfinance API. The company data set includes 60 companies and is dated 27.11.2026. The ML training data set comprises 455 S&P 500 companies and is dated 01.12.2026.")



# Build the company list for the sidebar from Noelle's data.py:
# - names: list with the full company names (shown in the dropdown)
# - name_to_ticker: dictionary that translates a name into its ticker,
#   e.g. "Apple Inc." -> "AAPL"
# Idea (dictionary) and loop structure suggested by Anthropic Claude.
names = []
name_to_ticker = {}
for company in data.get_company_list():
    names.append(company["name"])
    name_to_ticker[company["name"]] = company["ticker"]

st.sidebar.header("Deal parameters") # Title for the sidebar 
acquirer_name = st.sidebar.selectbox ("Acquirer", names) #help with structure and this line of code by Anthropic Claude #here is a selectbox for all the companies named in the list so you can choose one for an acquirer and one for a target.
acquirer = name_to_ticker[acquirer_name] # translate the chosen name into the ticker (data.py needs the ticker)

target_name = st.sidebar.selectbox ("Target", names, index = 1) #help for index by Anthropic Claude -->  Target starts with the 2nd company, so the default is not the same as the acquirer
target = name_to_ticker[target_name] # same for the target

premium = st.sidebar.slider ("Takeover premium (%)", 0, 100, 25) #slider from streamlit cheat sheet 
premium_dec = premium/100 #conversion of percentage numbers to decimal

stock_finance = st.sidebar.slider ("Stock financing (%)", 0, 100, 50) #so you define a variable, meanwhile there is a slider with the name Stock Financing with a min value of 0 and max value of 100 and start value of 50 
stock_finance_dec = stock_finance/100   # again conversion to decimal

cash_share = 100- stock_finance # share + cash = 100% so therefore cash needs to be the rest.
cash_share_dec = 1 - stock_finance_dec #here is decimal conversion 

interest_rate = st.sidebar.number_input ("Interest rate on new debt (%)", 0.0, 20.0, 5.0, step = 0.5) #needed help from Anthropic Claude for step = 
interest_rate_dec = interest_rate/100 #conversion into decimal

tax_rate = st.sidebar.number_input ("Tax rate (%)", 0.0 , 50.0, 20.0, step = 1.0)
tax_rate_dec = tax_rate/100

synergy = st.sidebar.number_input ("Synergies per year (USD million)", min_value = 0.0, value = 0.0, step = 100.0)
synergy_usd = synergy * 1000000 

if acquirer == target: #if the same company is chosen twice, it shows a warning and will stop . 
    st.warning ("Please select another company for acquirer/target.")
    st.stop()

# Get the data of the chosen companies from Noelle's data.py:
# get_company_data(ticker) returns a dictionary (net_income, shares, price, ...).
# The line with data.get_company_data(acquirer) was suggested by Anthropic Claude.
company_start_data = data.get_company_data(acquirer)
company_end_data = data.get_company_data(target)

# Calculate the deal with Illia's finance.py:
# analyse_deal returns a dictionary with all results (eps_before, eps_after, accretion, ...).
deal_results = finance.analyse_deal(    
acquirer = company_start_data,
target = company_end_data,
premium = premium_dec,
stock_share = stock_finance_dec,
interest_rate = interest_rate_dec,
tax_rate = tax_rate_dec,
synergies = synergy_usd)

accretion = deal_results["accretion"]

if accretion is None : 
    st.warning ("No result: the acquirer's earnings are zero or negative")
    st.stop()


st.write(f"{acquirer_name} acquires {target_name} with a {premium}% premium, "f"financed {stock_finance}% in stock and {cash_share}% in cash.") #help from Anthropic Claude for errors and the f-string #here i needed help as i said for the f-string but what it does is, that it takes acquirer/target and uses the chosen premium, stock_finance and cash_share and puts it into a sentence in the main area. 

if accretion >= 0: 
    result = "Accretive"
else: 
    result = "Dilutive"

st.metric ("EPS change", f"{accretion * 100:+.2f}%") # needed help with f-string and (:+.2f) (Anthropic Claude)
st.metric ("Deal effect on EPS", result)  

st.subheader("EPS before and after the deal")
eps_before = deal_results["eps_before"]
eps_after = deal_results["eps_after"]
eps_chart = {"Before": eps_before, "With deal": eps_after}
st.bar_chart(eps_chart)

st.subheader ("Premium sensitivity")
sensitivity = finance.premium_sensitivity(
acquirer = company_start_data,
target = company_end_data,
stock_share = stock_finance_dec,
interest_rate = interest_rate_dec,
tax_rate = tax_rate_dec,
synergies = synergy_usd)

sensitivity["Premium (%)"] = sensitivity["premium"]* 100
sensitivity["EPS change (%)"] = sensitivity["accretion"]* 100


st.line_chart(sensitivity, x = "Premium (%)", y = "EPS change (%)")

#break-even premium from Illia's finance.py: highest premium where the deal is not dilutive. 
break_even = finance.break_even_premium(
acquirer = company_start_data,
target = company_end_data,
stock_share = stock_finance_dec,
interest_rate = interest_rate_dec,
tax_rate = tax_rate_dec,
synergies = synergy_usd)

if break_even is None: 
    st.write("The deal is already dilutive at a 0% premium.")
elif break_even == 1.0: 
    st.write("The deal stays accretive even at a 100% premium.") 
else: 
    st.metric("Break-even premium", f"{break_even * 100:.1f}%")

#suggestion by Anthropic Claude for visability of the numbers in Calculation step by step
st.subheader("Calculation step by step")
calculation = {"Offer price per share (USD)": f"{deal_results['offer_price']:,.2f}",
               "Purchase price (USD bn)": f"{deal_results['purchase_price']/ 1000000000:,.1f}",
               "New shares issued (million)":f"{deal_results['new_shares']/1000000:,.1f}", 
               "Paid in shares (USD bn)": f"{deal_results['stock_part']/1000000000:,.1f}", 
               "Paid in cash (USD bn)": f"{deal_results['cash_part']/1000000000:,.1f}", 
               "Financing cost after tax (USD bn)": f"{deal_results['financing_cost']/1000000000:,.1f}", 
               "Combined net income (USD bn)": f"{deal_results['combined_income']/1000000000:,.1f}", 
               "Shares after the deal (million)": f"{deal_results['shares_after']/1000000:,.1f}", 
               "EPS before (USD)": f"{deal_results['eps_before']:,.2f}", 
               "EPS after (USD)": f"{deal_results['eps_after']:,.2f}"
}
st.table(calculation)


# Fair value of the target with Ivan's ml_model.py:
# train_model learns P/E from revenue growth, profit margin and sector
# fair_value returns the fair P/E and fair price (ValueError if data is missing or EPS or P/E <= 0).
# Structure with try/except explained by Anthropic Claude.
st.subheader("Fair value of the target (machine learning)")
training_data = data.get_training_data()
model, r2 = ml_model.train_model(training_data)

try: 
    valuation = ml_model.fair_value (model, company_end_data)
    fair_pe = valuation["fair_pe"]
    fair_price = valuation["fair_price"]
    current_price = company_end_data["price"]
    st.metric("Fair P/E (estimated)", f"{fair_pe:,.1f}")
    st.metric("Fair price (USD)", f"{fair_price:,.2f}")
    st.metric("Current price (USD)", f"{current_price:,.2f}")
    if fair_price > current_price: 
        st.write("Share looks cheap (undervalued)")
    else: 
        st.write("Share looks expensive (overvalued)")

    #compare the offer price (price + premium) with the model's fair price
    offer_price = deal_results['offer_price']
    st.metric("Offer price (USD)", f"{offer_price:,.2f}")
    if fair_price > offer_price: 
        st.write("The buyer pays less than the model's fair value.")
    else: 
        st.write("The buyer pays more than the model's fair value.")
except ValueError:
        st.warning("No fair value possible: data is missing, or the target's EPS or the estimated P/E is zero or negative.")

# Caption text written by Anthropic Claude
st.caption(f"Model quality (R²): {r2:,.2f}  (1 = the model explains P/E perfectly, 0 or below = it explains nothing).")