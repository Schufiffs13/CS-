# AI citation: file skeleton (function names, inputs, docstrings) generated with
# Claude (Anthropic), 20.11.2026, prompted and reviewed by Laura Niklaus.

#I used Anthropic Claude for helping with errors, structure, difficulties with f-string, and streamlit cheat sheet for slider, selectbox, number_input, metric
#i copied this one out of the lecture slides from rock, papers, scissors #what it does is you can chose your own title and like sign for your browser tap of your application.
# AI usage: Claude (Anthropic) was used as a tutor while writing this file
# (explanations of Python/Streamlit concepts, hints, help with error messages).

import streamlit as st
import finance
import pandas as pd
import data 


st.set_page_config(
    page_title ="Mergers and Acquisitions Analyser",
    page_icon =":shark:",
    layout ="wide",
)

# first titel and subtitel for steamlit
st.title("Mergers and Acquisitions Analyser")
st.header("Does the earnings of the share of the buyer rise (accretive) or fall (dilutive) after the takeover?")
st.write("""This application checks whether an acquisition increases or decreases the acquirer's earning per share (EPS). Select an acquirer and a target, 
then adjust the takeover premium and the financing mix. In addition, 
a machine learning model estimates the target's fair Price to Earning-Ratio (P/E) 
and shows whether its current share price looks cheap or expensive.""") # Description of the app what it does




#List of the companies
#list of the companies we are using for the app
#help from Anthropic Claude with import data.py and help with organizing it.
names = []
name_to_ticker = {}
for company in data.get_company_list():
    names.append(company["name"])
    name_to_ticker[company["name"]] = company["ticker"]

st.sidebar.header("Deal Parameters") # Titel for the sidebar 
acquirer_name = st.sidebar.selectbox ("Acquirer", names) #help with structure and this line of code #here is a selectbox for all the companies named in the list so you can choose one for an acquirer and on for a target.
acquirer = name_to_ticker[acquirer_name]
target_name = st.sidebar.selectbox ("Target", names, index = 1) #help for index by Anthropic Claude -->  Target starts with the 2nd company, so the default is not the same as the acquirer
target = name_to_ticker[target_name]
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
synergy = st.sidebar.number_input ("Synergies per year (USD million)", min_value = 0.0, value = 0.0)
synergy_usd = synergy * 1000000 

if acquirer == target: #if the same company is chosen twice, it shows a warning and will stop . 
    st.warning ("Please select another company for acquirer/target.")
    st.stop()

#help by Anthropic Claude -> importing finance.py and helping me installing the variable of Illia into mine.
company_start_data = data.get_company_data(acquirer)
company_end_data = data.get_company_data(target)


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

st.subheader("Calculation step by step")
calculation = {"Offer price per share": deal_results["offer_price"],"Purchase price": deal_results["purchase_price"] ,"New shares issued":deal_results["new_shares"], "Paid in shares": deal_results["stock_part"], "Paid in cash": deal_results["cash_part"], "Financing cost(after tax)": deal_results["financing_cost"], "Combined net income": deal_results["combined_income"], "Shares after the deal": deal_results["shares_after"], "Eps before": deal_results["eps_before"], "Eps after": deal_results["eps_after"]}
st.table(calculation)
