# AI citation: structure of the file suggested by Claude (Anthropic), 22.11.2026, with the code itself being corrected by Claude against major mistakes.
"""Financial logic module

Conventions:
- All percentages are decimals: 30 % = 0.30
- All money amounts in the same currency and unit as net_income in data.py (USD)
- stock_share = part of the price paid in new shares (1.0 = all-stock, 0.0 = all-cash)
- acquirer / target are the dicts returned by data.get_company_data()
  (keys used here: "net_income", "shares", "price")

Simplifications:
- no transaction fees, no purchase price allocation (PPA) amortisation
- the cash part is fully financed with new debt at interest_rate
"""
import pandas as pd


# ---------------------------------------------------------------------------
# Step 1 and 2: price paid for the target
# ---------------------------------------------------------------------------
def offer_price_per_share(target_price: float, premium: float) -> float:
    """Price offered per target share.  premium: 0.30 means 30 %."""
    return target_price * (1 + premium)


def acquisition_price(target_price: float, target_shares: float, premium: float) -> float:
    """Total price paid for the target.  premium: 0.30 means 30 %."""
    return offer_price_per_share(target_price, premium) * target_shares


# ---------------------------------------------------------------------------
# Step 3 and 4: how the price is paid (new shares vs. cash)
# ---------------------------------------------------------------------------
def new_shares_issued(purchase_price: float, acquirer_price: float,
                      stock_share: float = 1.0) -> float:
    """Number of new acquirer shares needed to pay the stock part.

    stock_share = 1.0 (default) means an all-stock deal.
    """
    stock_part = purchase_price * stock_share
    return stock_part / acquirer_price


# ---------------------------------------------------------------------------
# Step 5: cost of the cash part (interest on new debt, after tax)
# ---------------------------------------------------------------------------
def financing_cost(purchase_price: float, stock_share: float,
                   interest_rate: float, tax_rate: float) -> float:
    """Yearly after-tax interest cost of the cash part of the deal."""
    cash_part = purchase_price * (1 - stock_share)
    return cash_part * interest_rate * (1 - tax_rate)


# ---------------------------------------------------------------------------
# Step 6 and 7: earnings per share after the deal
# ---------------------------------------------------------------------------
def pro_forma_eps(acquirer_income: float, target_income: float,
                  acquirer_shares: float, new_shares: float,
                  synergies: float = 0.0, tax_rate: float = 0.0,
                  financing_cost: float = 0.0) -> float:
    """EPS of the combined company after the deal.

    combined income = acquirer + target + synergies after tax - financing cost
    The last three inputs are optional, so an all-stock deal without
    synergies works with the first four inputs only.
    """
    combined_income = (acquirer_income + target_income
                       + synergies * (1 - tax_rate) - financing_cost)
    return combined_income / (acquirer_shares + new_shares)


# ---------------------------------------------------------------------------
# Step 8: accretion / dilution
# ---------------------------------------------------------------------------
def accretion_dilution(eps_before: float, eps_after: float):
    """Change in EPS in decimal form. +0.004 = +0.4 % (accretive).

    Returns None if eps_before is zero or negative, because a % change
    is not meaningful then (the app should show a warning).
    """
    if eps_before <= 0:
        return None
    return eps_after / eps_before - 1


# ---------------------------------------------------------------------------
# Everything in one call (used by app.py for the metrics and the table)
# ---------------------------------------------------------------------------
def analyse_deal(acquirer: dict, target: dict, premium: float,
                 stock_share: float = 1.0, interest_rate: float = 0.0,
                 tax_rate: float = 0.20, synergies: float = 0.0) -> dict:
    """Run all calculation steps and return results plus intermediate values.

    Returned keys:
        eps_before, offer_price, purchase_price, stock_part, cash_part,
        new_shares, financing_cost, combined_income, shares_after,
        eps_after, accretion
    """
    eps_before = acquirer["net_income"] / acquirer["shares"]

    offer = offer_price_per_share(target["price"], premium)
    purchase = acquisition_price(target["price"], target["shares"], premium)
    new_shares = new_shares_issued(purchase, acquirer["price"], stock_share)
    fin_cost = financing_cost(purchase, stock_share, interest_rate, tax_rate)

    eps_after = pro_forma_eps(acquirer["net_income"], target["net_income"],
                              acquirer["shares"], new_shares,
                              synergies, tax_rate, fin_cost)

    combined_income = (acquirer["net_income"] + target["net_income"]
                       + synergies * (1 - tax_rate) - fin_cost)

    return {
        "eps_before": eps_before,
        "offer_price": offer,
        "purchase_price": purchase,
        "stock_part": purchase * stock_share,
        "cash_part": purchase * (1 - stock_share),
        "new_shares": new_shares,
        "financing_cost": fin_cost,
        "combined_income": combined_income,
        "shares_after": acquirer["shares"] + new_shares,
        "eps_after": eps_after,
        "accretion": accretion_dilution(eps_before, eps_after),
    }


# ---------------------------------------------------------------------------
# Premium sensitivity (line chart) and break-even premium
# ---------------------------------------------------------------------------
def premium_sensitivity(acquirer: dict, target: dict,
                        stock_share: float = 1.0, interest_rate: float = 0.0,
                        tax_rate: float = 0.20, synergies: float = 0.0):
    """Accretion/dilution for every premium from 0 % to 100 % (1 % steps).

    Returns a pandas DataFrame with the columns "premium" and "accretion"
    (both decimals), ready for st.line_chart.
    """
    premiums = []
    accretions = []
    for p in range(0, 101):
        premium = p / 100
        result = analyse_deal(acquirer, target, premium,
                              stock_share, interest_rate, tax_rate, synergies)
        premiums.append(premium)
        accretions.append(result["accretion"])
    return pd.DataFrame({"premium": premiums, "accretion": accretions})


def break_even_premium(acquirer: dict, target: dict,
                       stock_share: float = 1.0, interest_rate: float = 0.0,
                       tax_rate: float = 0.20, synergies: float = 0.0):
    """Highest premium (decimal) at which the deal is not dilutive.

    Tests premiums from 0 % to 100 % in 0.1 % steps.
    Returns None if the deal is already dilutive at 0 % premium.
    Returns 1.0 if the deal is still accretive at 100 %.
    """
    best = None
    for p in range(0, 1001):
        premium = p / 1000
        result = analyse_deal(acquirer, target, premium,
                              stock_share, interest_rate, tax_rate, synergies)
        if result["accretion"] is not None and result["accretion"] >= 0:
            best = premium
    return best
