                            OLS Regression Results                            
==============================================================================
Dep. Variable:                log_CO2   R-squared:                       0.862
Model:                            OLS   Adj. R-squared:                  0.862
Method:                 Least Squares   F-statistic:                 1.164e+04
Date:                Sat, 24 Jan 2026   Prob (F-statistic):               0.00
Time:                        13:19:12   Log-Likelihood:                -8077.6
No. Observations:                7431   AIC:                         1.617e+04
Df Residuals:                    7426   BIC:                         1.620e+04
Df Model:                           4                                         
Covariance Type:            nonrobust                                         
========================================================================================================
                                           coef    std err          t      P>|t|      [0.025      0.975]
--------------------------------------------------------------------------------------------------------
const                                  -19.1909      0.104   -184.915      0.000     -19.394     -18.987
log_POPULATION                           0.1934      0.009     21.761      0.000       0.176       0.211
log_GDP_2015_USD                         0.6951      0.009     78.362      0.000       0.678       0.713
ALTERNATIVE_AND_NUCLEAR_ENERGY_SHARE    -0.0151      0.001    -22.441      0.000      -0.016      -0.014
LIFE_EXPECTANCY                          0.0374      0.001     31.754      0.000       0.035       0.040
==============================================================================
Omnibus:                      193.278   Durbin-Watson:                   0.080
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              206.486
Skew:                           0.402   Prob(JB):                     1.45e-45
Kurtosis:                       2.859   Cond. No.                         892.
==============================================================================

Notes:
[1] Standard Errors assume that the covariance matrix of the errors is correctly specified.