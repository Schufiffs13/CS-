# AI citation: file skeleton (function names, inputs, docstrings) generated with
# Claude (Anthropic), 20.11.2026, prompted and reviewed by Laura Niklaus.
"""Streamlit interface — owner: Flurin.


Start with:  streamlit run app.py
"""
# I used Anthropic Claude for helping with errors, difficulties with f-string, and streamlit cheat sheet for slider, selectbox, number_input
import streamlit as st
#i copied this one out of the lecture slides from rock, papers, scissors #what it does is you can chose your own title and like sign for your browser tap of your application.
st.set_page_config(
    page_title ="Mergers and Acquisitions Analyser",
    page_icon =":shark:",
    layout ="centered",
)
def eps_change (premium_dec): #TODO replace this one with Illia's finance.py 
    return 0.04 - 0.12 * premium_dec #this formula is PRO FORMA

# first titel and subtitel for steamlit
st.title("Mergers and Acquisitions Analyser")
st.header("Does the earnings of the share of the buyer rise (accretive) or fall (dilutive) after the takeover?")
st.write("""This application checks whether an acquisition increases or decreases the acquirer's earning per share (EPS). Select an acquirer and a target, 
then adjust the takeover premium and the financing mix. In addition, 
a machine learning model estimates the target's fair Price to Earning-Ratio (P/E) 
and shows whether its current share price looks cheap or expensive.""") # Description of the app what it does

#List of the companies (placeholder until Data is ready)
companies = ["AAPL", "MSFT", "GOOGL", "AMZN", "NVDA"] #list of the companies we are using for the app
st.sidebar.header("Deal Parameters") # Titel for the sidebar 
acquirer = st.sidebar.selectbox ("Acquirer", companies) #help with structure and this line of code #here is a selectbox for all the companies named in the list so you can choose one for an acquirer and on for a target.
target = st.sidebar.selectbox ("Target", companies, index = 1) #help for index by Anthropic Claude -->  Target starts with the 2nd company, so the default is not the same as the acquirer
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
synergy = st.sidebar.number_input ("Synergies per year (USD)", min_value = 0.0, value = 0.0)



if acquirer == target: #if the same company is chosen twice, it shows a warning and will stop . 
    st.warning ("Please select another company for acquirer/target.")
    st.stop()

eps_change_fornow = eps_change(premium_dec)

st.write(f"{acquirer} acquires {target} with a {premium}% premium, "f"financed {stock_finance}% in stock and {cash_share}% in cash.") #help from Anthropic Claude for errors and the f-string #here i needed help as i said for the f-string but what it does is, that it takes acquirer/target and uses the chosen premium, stock_finance and cash_share and puts it into a sentence in the main area. 

if eps_change_fornow >= 0: 
    result = "Accretive"
else: 
    result = "Dilutive"

st.metric ("EPS change", f"{eps_change_fornow * 100:+.2f}%") # needed help with f-string (Anthropic Claude)
st.metric ("Deal Effect on EPS", result)