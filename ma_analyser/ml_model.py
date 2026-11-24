# AI citation: the structure of this file (function names, inputs, outputs and
# the descriptions) was generated with Claude (Anthropic) on 20.11.2026 and
# revised with Claude on 23.11.2026, prompted and reviewed by Laura Niklaus.
# The code inside the functions is written by the owner of this file.
"""Machine learning module - owner: Ivan.

Idea: companies that grow faster and are more profitable usually have a
higher P/E. We train a linear regression that explains the P/E with
revenue growth and profit margin, and use it to estimate a "fair" P/E
for the target company.
"""


def train_model(training_data):
    """Train the linear regression and measure how good it is.

    Input:  training_data = DataFrame from data.get_training_data()
    Steps:  split the data (80 % for training, 20 % for testing),
            train the model on the training part,
            calculate R2 on the test part
    Output: the trained model and the R2 value
    """
    model = None
    r2 = None
    # Add your code here

    return model, r2


def fair_value(model, company):
    """Estimate the fair P/E and the fair share price of one company.

    Input:  model   = trained model from train_model()
            company = dictionary from data.get_company_data()
    Output: dictionary with the keys "fair_pe" and "fair_price"
            (fair_price = fair_pe * earnings per share)
    """
    result = None
    # Add your code here

    return result
