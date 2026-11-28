
import pandas as pd
from pathlib import Path
from ml_model import train_model, fair_value


# Step 1: Load Noelle's dataset
csv_path = Path(__file__).parent / "companies.csv"
df = pd.read_csv(csv_path)


# Step 2: Train the ML model
model, r2 = train_model(df)


# Step 3: Display model performance
print("MODEL PERFORMANCE")
print("----------------------------------")
print("Intercept:", model.intercept_)
print("Revenue Growth coefficient:", model.coef_[0])
print("Profit Margin coefficient:", model.coef_[1])
print("R-squared:", r2)


# Step 4: Select a company
ticker = "ADBE"

company = df[df["ticker"] == ticker].iloc[0].to_dict()


# Step 5: Calculate fair value
result = fair_value(model, company)


# Step 6: Display company valuation
print("\nCOMPANY VALUATION")
print("----------------------------------")
print("Company:", company["name"])
print("Revenue Growth:", company["revenue_growth"])
print("Profit Margin:", company["profit_margin"])
print("EPS:", company["eps"])
print("Actual P/E:", round(company["pe"], 2))
print("Predicted P/E:", round(result["fair_pe"], 2))
print("Current Share Price:", round(company["price"], 2))
print("Implied Fair Price:", round(result["fair_price"], 2))


# Step 7: Calculate implied upside or downside
upside = result["fair_price"] / company["price"] - 1

print("Implied Upside/Downside:", round(upside * 100, 2), "%")
