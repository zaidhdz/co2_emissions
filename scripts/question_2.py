#Question 2: Predictive Modeling and Scenario Analysis

# %%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import statsmodels.api as sm

#%%
#load data
print("Loading the data...")
co2_data=pd.read_csv("../data/df5_cleaned_co2_socioeconomic.csv")


#%%
print("Split the Data")
train = co2_data[co2_data['date'] <= 2010].copy()
test  = co2_data[co2_data['date'] > 2010].copy()

#%%
#Selecting variables

target = 'CO2'

#Variables needed in log
log_vars = [
    #"PRIMARY_ENERGY_CONSUMPTION",
    "POPULATION",
    "GDP_2015_USD"]

#Features needed for the regression
final_features = [
    #"log_PRIMARY_ENERGY_CONSUMPTION",
    "log_POPULATION",
    "log_GDP_2015_USD",
    "ALTERNATIVE_AND_NUCLEAR_ENERGY_SHARE",
    "LIFE_EXPECTANCY"]

#%%
# Create the log features for both: train and test

for col in log_vars:
    train[f'log_{col}'] = np.log1p(train[col])
    test[f'log_{col}']  = np.log1p(test[col])

train['log_CO2'] = np.log1p(train[target])
test['log_CO2']  = np.log1p(test[target])

#%%
#Interpolate train and test separated, it avoids the data leakage 

print("Interpolate the data")

train[final_features] = (
    train
    .sort_values('date')
    .groupby('country')[final_features]
    .transform(lambda x: x.interpolate(method='linear')
                          .ffill()
                          .bfill())
)

test[final_features] = (
    test
    .sort_values('date')
    .groupby('country')[final_features]
    .transform(lambda x: x.interpolate(method='linear')
                          .ffill()
                          .bfill()))

#%%
#Drop the NA's
mask_train = (
    train[final_features].notna().all(axis=1) &
    train['log_CO2'].notna())

X_train = train.loc[mask_train, final_features]
y_train = train.loc[mask_train, 'log_CO2']

#%%
#Run the model
print("Runnig the model")
X_sm = sm.add_constant(X_train)
co2_regression = sm.OLS(y_train, X_sm).fit()

#%%
summary = co2_regression.summary()

with open("../outputs/co2_reg_summary.md", "w") as f:
    f.write(summary.as_text())

print("Model summary saved at ../outputs/co2_reg_summary.md")
#%%
results_df = pd.DataFrame({
    "coef": co2_regression.params,
    "std_err": co2_regression.bse,
    "t": co2_regression.tvalues,
    "p_value": co2_regression.pvalues
})

results_df.to_markdown("../outputs/co2_reg_coefficients.md")
print("Model coeficients saved at ../outputs/co2_reg_coefficients.md")

