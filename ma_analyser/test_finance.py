# AI citation: this test file was generated with Claude (Anthropic) on
# 20.11.2026 and revised with Claude on 23.11.2026, prompted and reviewed by
# Laura Niklaus. It uses the same test style as the course assignments
# (unittest TestCase). All expected values were calculated by hand, the hand
# calculations are written in the comments.
# Reference: Anthropic (2026), Claude [Large language model], see README.md.
"""Automatic checks of the deal formulas in finance.py - owner: Laura.

Run with:  python test_finance.py

How it works: we use one example deal for which we know the correct results
from a calculation by hand. Each check compares the result of a function in
finance.py with the result by hand. If they differ, Python stops with an
AssertionError and shows the message of the check that failed.

The example deal (all numbers invented, easy to calculate):
    Acquirer: net income 1000, 500 shares, share price 40
    Target:   net income  200, 100 shares, share price 30
    Premium:  30 %
"""
from unittest import TestCase

from finance import acquisition_price, new_shares_issued, financing_cost
from finance import pro_forma_eps, accretion_dilution, analyse_deal
from finance import premium_sensitivity, break_even_premium

test_case = TestCase()

# The two companies as dictionaries, in the same form as data.get_company_data()
acquirer = {"net_income": 1000, "shares": 500, "price": 40}
target = {"net_income": 200, "shares": 100, "price": 30}


# ---------------------------------------------------------------------------
# Test 1: the single steps of a deal that is paid only with new shares
# ---------------------------------------------------------------------------
# By hand: price per share 30 * 1.30 = 39, total price 39 * 100 = 3900
price = acquisition_price(30, 100, 0.30)
test_case.assertAlmostEqual(price, 3900, places=2,
                            msg="The purchase price is not correct.")

# By hand: 3900 / 40 = 97.5 new shares of the acquirer
shares = new_shares_issued(3900, 40)
test_case.assertAlmostEqual(shares, 97.5, places=2,
                            msg="The number of new shares is not correct.")

# By hand: (1000 + 200) / (500 + 97.5) = 2.008
eps_after = pro_forma_eps(1000, 200, 500, 97.5)
test_case.assertAlmostEqual(eps_after, 2.008, places=3,
                            msg="The EPS after the deal is not correct.")

# By hand: EPS before = 1000 / 500 = 2.00, change = 2.008 / 2.00 - 1 = 0.004
change = accretion_dilution(2.00, 2.008)
test_case.assertAlmostEqual(change, 0.004, places=3,
                            msg="The accretion/dilution is not correct.")

print("Test 1 passed: single steps of an all-stock deal")


# ---------------------------------------------------------------------------
# Test 2: analyse_deal() must give the same results as the single steps
# ---------------------------------------------------------------------------
result = analyse_deal(acquirer, target, 0.30)
test_case.assertAlmostEqual(result["purchase_price"], 3900, places=2,
                            msg="analyse_deal: the purchase price is not correct.")
test_case.assertAlmostEqual(result["eps_after"], 2.008, places=3,
                            msg="analyse_deal: the EPS after the deal is not correct.")
test_case.assertAlmostEqual(result["accretion"], 0.004, places=3,
                            msg="analyse_deal: the accretion is not correct.")

print("Test 2 passed: analyse_deal")


# ---------------------------------------------------------------------------
# Test 3: half of the price is paid in cash (financed with new debt)
# ---------------------------------------------------------------------------
# By hand: cash part 3900 * 0.5 = 1950
#          interest after tax 1950 * 0.05 * (1 - 0.20) = 78 per year
cost = financing_cost(3900, 0.5, 0.05, 0.20)
test_case.assertAlmostEqual(cost, 78, places=2,
                            msg="The financing cost is not correct.")

# By hand: stock part 1950 / 40 = 48.75 new shares
#          income 1000 + 200 - 78 = 1122, shares 500 + 48.75 = 548.75
#          EPS after = 1122 / 548.75 = 2.0446
result = analyse_deal(acquirer, target, 0.30, stock_share=0.5,
                      interest_rate=0.05, tax_rate=0.20)
test_case.assertAlmostEqual(result["eps_after"], 2.0446, places=3,
                            msg="The EPS with 50 % cash is not correct.")

print("Test 3 passed: cash/stock mix")


# ---------------------------------------------------------------------------
# Test 4: synergies are extra profit, so the EPS must be higher with them
# ---------------------------------------------------------------------------
result_without = analyse_deal(acquirer, target, 0.30)
result_with = analyse_deal(acquirer, target, 0.30, synergies=100)
test_case.assertTrue(result_with["eps_after"] > result_without["eps_after"],
                     msg="Synergies should increase the EPS.")

print("Test 4 passed: synergies")


# ---------------------------------------------------------------------------
# Test 5: an acquirer with a loss has a negative EPS. A change in % makes no
# sense then, so the function must return None (the app shows a warning).
# ---------------------------------------------------------------------------
acquirer_with_loss = {"net_income": -100, "shares": 500, "price": 40}
result = analyse_deal(acquirer_with_loss, target, 0.30)
test_case.assertTrue(result["accretion"] is None,
                     msg="With a negative EPS the accretion should be None.")

print("Test 5 passed: negative EPS")


# ---------------------------------------------------------------------------
# Test 6: the table for the line chart (one row per premium from 0 to 100 %)
# ---------------------------------------------------------------------------
table = premium_sensitivity(acquirer, target)
column_names = list(table.columns)
test_case.assertEqual(column_names, ["premium", "accretion"],
                      msg="The table needs the columns premium and accretion.")
test_case.assertEqual(len(table), 101,
                      msg="The table needs 101 rows (0 % to 100 %).")

print("Test 6 passed: premium sensitivity")


# ---------------------------------------------------------------------------
# Test 7: break-even premium = highest premium without dilution
# ---------------------------------------------------------------------------
# By hand: an all-stock deal is not dilutive as long as the P/E paid for the
# target is not higher than the P/E of the acquirer.
#   P/E of the acquirer = 40 / 2.00 = 20
#   highest price = 20 * 200 (net income of the target) = 4000
#   market value of the target = 30 * 100 = 3000
#   highest premium = 4000 / 3000 - 1 = 0.333 (33.3 %)
break_even = break_even_premium(acquirer, target)
test_case.assertAlmostEqual(break_even, 0.333, places=3,
                            msg="The break-even premium is not correct.")

print("Test 7 passed: break-even premium")

print()
print("All tests passed. The finance module works as intended.")
