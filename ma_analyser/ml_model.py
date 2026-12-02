
# AI citation: file skeleton generated with Claude (Anthropic),
# 20.11.2026, prompted and reviewed by Laura Niklaus.
# ML implementation developed with assistance from
# ChatGPT (OpenAI), 01.12.2026.

import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline


def train_model(training_data):

    # Step 1: Filter suitable companies
    if "usable_for_ml" in training_data.columns:
        training_data = training_data[
            training_data["usable_for_ml"] == True
        ]

    training_data = training_data.dropna(
        subset=[
            "revenue_growth",
            "profit_margin",
            "sector",
            "pe"
        ]
    )

    training_data = training_data[training_data["pe"] > 0]

    # Step 2: Define independent and dependent variables
    X = training_data[
        ["revenue_growth", "profit_margin", "sector"]
    ]

    y = training_data["pe"]

    # Step 3: Split the dataset
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    # Step 4: Define numerical and categorical features
    numerical_features = [
        "revenue_growth",
        "profit_margin"
    ]

    categorical_features = ["sector"]

    # Step 5: Prepare the independent variables
    preprocessor = ColumnTransformer([
        (
            "numerical",
            "passthrough",
            numerical_features
        ),
        (
            "categorical",
            OneHotEncoder(
                drop="first",
                handle_unknown="ignore"
            ),
            categorical_features
        )
    ])

    # Step 6: Create the regression pipeline
    model = Pipeline([
        ("preprocessor", preprocessor),
        ("regression", LinearRegression())
    ])

    # Step 7: Train the model
    model.fit(X_train, y_train)

    # Step 8: Evaluate model performance
    predictions = model.predict(X_test)
    r2 = r2_score(y_test, predictions)

    return model, r2


def fair_value(model, company: dict) -> dict:

    # Step 1: Extract company characteristics
    X_new = pd.DataFrame([{
        "revenue_growth": company["revenue_growth"],
        "profit_margin": company["profit_margin"],
        "sector": company["sector"]
    }])

    if X_new.isna().any().any():
        raise ValueError("Required company data is missing.")

    # Step 2: Predict fair P/E
    fair_pe = float(model.predict(X_new)[0])

    # Step 3: Obtain earnings per share
    if "eps" in company:
        eps = company["eps"]
    else:
        shares = company["shares"]

        if not np.isfinite(shares) or shares <= 0:
            raise ValueError("Shares must be positive.")

        eps = company["net_income"] / shares

    # Step 4: Validate valuation inputs
    if (
        not np.isfinite(eps)
        or not np.isfinite(fair_pe)
        or eps <= 0
        or fair_pe <= 0
    ):
        raise ValueError(
            "P/E valuation requires positive EPS and P/E."
        )

    # Step 5: Calculate fair share price
    fair_price = fair_pe * eps

    # Step 6: Return valuation results
    return {
        "fair_pe": float(fair_pe),
        "fair_price": float(fair_price)
    }
