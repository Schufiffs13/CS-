
# AI citation: file skeleton generated with Claude (Anthropic),
# 20.11.2026, prompted and reviewed by Laura Niklaus.
# ML implementation developed with assistance from
# ChatGPT (OpenAI), 27.11.2026.

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score


def train_model(training_data):

    # Step 1: Filter companies suitable for ML
    if "usable_for_ml" in training_data.columns:
        training_data = training_data[
            training_data["usable_for_ml"] == True
        ]

    training_data = training_data.dropna(
        subset=["revenue_growth", "profit_margin", "pe"]
    )

    training_data = training_data[training_data["pe"] > 0]

    # Step 2: Define independent and dependent variables
    X = training_data[["revenue_growth", "profit_margin"]]
    y = training_data["pe"]

    # Step 3: Split data into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    # Step 4: Create and train the model
    model = LinearRegression()
    model.fit(X_train, y_train)

    # Step 5: Predict P/E ratios for test companies
    predictions = model.predict(X_test)

    # Step 6: Evaluate the model
    r2 = r2_score(y_test, predictions)

    return model, r2


def fair_value(model, company: dict) -> dict:

    # Step 1: Extract company characteristics
    X_new = pd.DataFrame([{
        "revenue_growth": company["revenue_growth"],
        "profit_margin": company["profit_margin"]
    }])

    # Step 2: Predict fair P/E
    fair_pe = float(model.predict(X_new)[0])

    # Step 3: Obtain earnings per share
    if "eps" in company:
        eps = company["eps"]
    else:
        eps = company["net_income"] / company["shares"]

    # Step 4: Validate EPS and predicted P/E
    if pd.isna(eps) or eps <= 0 or fair_pe <= 0:
        raise ValueError(
            "P/E valuation requires positive EPS and P/E."
        )

    # Step 5: Calculate fair share price
    fair_price = fair_pe * eps

    # Step 6: Return results
    return {
        "fair_pe": fair_pe,
        "fair_price": fair_price

    }
    
