#I used Anthropic Claude for helping with errors, structure, difficulties with f-string, and streamlit cheat sheet for slider, selectbox, number_input, metric
#i copied this one out of the lecture slides from rock, papers, scissors #what it does is you can chose your own title and like sign for your browser tap of your application.
# AI usage: Claude (Anthropic) was used as a tutor while writing this file
# (explanations of Python/Streamlit concepts, hints, help with error messages).

import streamlit as st
import finance
import data 

# Page settings: title and icon in the browser tab, wide layout.
# Structure copied from the lecture example (rock, paper, scissors).
st.set_page_config(
    page_title ="Mergers and Acquisitions Analyser",
    page_icon =":bar_chart:",
    layout ="wide",
)

# Title, subtitle and description of the app
st.title("Mergers and Acquisitions Analyser")
st.header("Do the earnings of the share of the acquirer rise (accretive) or fall (dilutive) after the takeover?")
st.write("""This application checks whether an acquisition increases or decreases the acquirer's earnings per share (EPS). Select an acquirer and a target, 
then adjust the takeover premium and the financing mix. In addition, 
a machine learning model estimates the target's fair price-to-earnings ratio (P/E) 
and shows whether its current share price looks cheap or expensive.""") # Description of the app what it does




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

st.sidebar.header("Deal Parameters") # Titel for the sidebar 
acquirer_name = st.sidebar.selectbox ("Acquirer", names) #help with structure and this line of code #here is a selectbox for all the companies named in the list so you can choose one for an acquirer and on for a target.
acquirer = name_to_ticker[acquirer_name] # translate the chosen name into the ticker (data.py needs the ticker)

target_name = st.sidebar.selectbox ("Target", names, index = 1) #help for index by Anthropic Claude -->  Target starts with the 2nd company, so the default is not the same as the acquirer
target = name_to_ticker[target_name] # same for the target

premium = st.sidebar.slider ("Takeover Premium(%)", 0, 100, 25) #slider from streamlit cheat sheet 
premium_dec = premium/100 #conversion of percentage numbers to decimal

stock_finance = st.sidebar.slider ("Stock Financing(%)", 0, 100, 50) #so you define a variable, meanwhile there is a slider with the name Stock Financing with a min value of 0 and max value of 100 and start value of 50 
stock_finance_dec = stock_finance/100   # again conversion to decimal

cash_share = 100- stock_finance # share + cash = 100% so therefore cash needs to be the rest.
cash_share_dec = 1 - stock_finance_dec #here is decimal conversion 

interest_rate = st.sidebar.number_input ("Interest rate on new debt (%)", 0.0, 20.0, 5.0, step = 0.5) #needed help from Anthropic Claude for step = 
interest_rate_dec = interest_rate/100 #conversion into decimal

tax_rate = st.sidebar.number_input ("Tax Rate (%)", 0.0 , 50.0, 20.0, step = 1.0)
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
st.metric ("Deal Effect on EPS", result)  

st.subheader("EPS before and after the deal")
eps_before = deal_results["eps_before"]
eps_after = deal_results["eps_after"]
eps_chart = {"Before": eps_before, "With Deal": eps_after}
st.bar_chart(eps_chart)

st.subheader ("Premium Sensitivity")
sensitivity = finance.premium_sensitivity(
acquirer = company_start_data,
target = company_end_data,
stock_share = stock_finance_dec,
interest_rate = interest_rate_dec,
tax_rate = tax_rate_dec,
synergies = synergy_usd)

st.line_chart(sensitivity, x = "premium", y = "accretion")
break_even = finance.break_even_premium(
acquirer = company_start_data,
target = company_end_data,
stock_share = stock_finance_dec,
interest_rate = interest_rate_dec,
tax_rate = tax_rate_dec,
synergies = synergy_usd)

#break-even premium for finance.py: highest premium where the deal is not dilutive. 
if break_even is None: 
    st.write("The deal is already dilutive at a 0% Premium.")
elif break_even == 1.0: 
    st.write("The deal stays accretive even at a 100% Premium.") 
else: 
    st.metric("Break-even premium", f"{break_even * 100:.1f}%")

st.subheader("Calculation step by step")
calculation = {"Offer price per share": deal_results["offer_price"],"Purchase price": deal_results["purchase_price"] ,"New shares issued":deal_results["new_shares"], "Paid in shares": deal_results["stock_part"], "Paid in cash": deal_results["cash_part"], "Financing cost (after tax)": deal_results["financing_cost"], "Combined net income": deal_results["combined_income"], "Shares after the deal": deal_results["shares_after"], "EPS before": deal_results["eps_before"], "EPS after": deal_results["eps_after"]}
st.table(calculation)
