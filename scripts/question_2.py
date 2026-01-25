#Question 2: Predictive Modeling and Scenario Analysis

# %%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

#%%
#load data
print("Loading the data...")
co2_data=pd.read_csv("../data/df5_cleaned_co2_socioeconomic.csv")

co2_data = co2_data[co2_data['country'] != 'World']

#%%
print("Split the Data")
train = co2_data[co2_data['date'] <= 2010].copy()
test  = co2_data[co2_data['date'] > 2010].copy()


#---------------------------------------------------------------------------------

#%%
#Selecting variables

target = 'CO2'

vars_to_interpolate = [
    "POPULATION",
    "AREA_KM2",
    "GDP_2015_USD",
    "ALTERNATIVE_AND_NUCLEAR_ENERGY_SHARE",
    "CO2"
]

final_features = [
    "log_POPULATION",
    "log_GDP_2015_USD",
    "log_AREA_KM2",
    "ALTERNATIVE_AND_NUCLEAR_ENERGY_SHARE"
]

#--------------------------------------------------------------------------------

#%%
#Interpolate train and test separated, it avoids the data leakage 

print("Interpolating the data...")

train[vars_to_interpolate] = (
    train
    .sort_values('date')
    .groupby('country')[vars_to_interpolate]
    .transform(lambda x: x.interpolate(method='linear')
                          .ffill()
                          .bfill()))

test[vars_to_interpolate] = (
    test
    .sort_values('date')
    .groupby('country')[vars_to_interpolate]
    .transform(lambda x: x.interpolate(method='linear')
                          .ffill()
                          .bfill()))

#%%
print("Creating log variables...")

log_vars = ["POPULATION", "AREA_KM2", "GDP_2015_USD"]

for col in log_vars:
    train[f'log_{col}'] = np.log1p(train[col])
    test[f'log_{col}']  = np.log1p(test[col])

train['log_CO2'] = np.log1p(train[target])
test['log_CO2']  = np.log1p(test[target])


#%%
#Drop the NA's
mask_train = (
    train[final_features].notna().all(axis=1) &
    train['log_CO2'].notna())

X_train = train.loc[mask_train, final_features]
y_train = train.loc[mask_train, 'log_CO2']

mask_test = (
    test[final_features].notna().all(axis=1) &
    test['log_CO2'].notna())

X_test = test.loc[mask_test, final_features]
y_test = test.loc[mask_test, 'log_CO2']

#=============================================================================================
#Model
#=============================================================================================

#%%
#Run the model
print("Runnig the model")
model = LinearRegression(
    fit_intercept=True
) 
model.fit(X_train, y_train)

#%%
coef_df = pd.DataFrame({
    "feature": X_train.columns,
    "coefficient": model.coef_
}).sort_values("coefficient", ascending=False)

intercept = model.intercept_

coef_df

#%%
coef_df.to_markdown("../outputs/q2_model_coefficient.md", index=False)

#%%
# test data
mask_test = (
    test[final_features].notna().all(axis=1) &
    test['log_CO2'].notna())

X_test = test.loc[mask_test, final_features]
y_test = test.loc[mask_test, 'log_CO2']

#%%
# Model Predictions
y_train_pred = model.predict(X_train)
y_test_pred = model.predict(X_test)

# Train Metrics
train_r2 = r2_score(y_train, y_train_pred)
train_mse = mean_squared_error(y_train, y_train_pred)
train_rmse = np.sqrt(train_mse)
train_mae = mean_absolute_error(y_train, y_train_pred)

# Test Metrics
test_r2 = r2_score(y_test, y_test_pred)
test_mse = mean_squared_error(y_test, y_test_pred)
test_rmse = np.sqrt(test_mse)
test_mae = mean_absolute_error(y_test, y_test_pred)

#%%
md_text = f"""
# Model Results

## Train Metrics

- **R2 Score:** {train_r2:.4f}
- **MSE:** {train_mse:.4f}
- **RMSE:** {train_rmse:.4f}
- **MAE:** {train_mae:.4f}

## Test Metrisc

- **R2 Score:** {test_r2:.4f}
- **MSE:** {test_mse:.4f}
- **RMSE:** {test_rmse:.4f}
- **MAE:** {test_mae:.4f}

"""
output_path = "../outputs/q2_model_metrics.md"

with open(output_path, "w", encoding="utf-8") as f:
    f.write(md_text)

#%%

# Add prediction to the original data

train_with_pred = train.loc[mask_train].copy()
train_with_pred['CO2_pred'] = np.expm1(y_train_pred)
train_with_pred['CO2_real'] = np.expm1(y_train)

test_with_pred = test.loc[mask_test].copy()
test_with_pred['CO2_pred'] = np.expm1(y_test_pred)
test_with_pred['CO2_real'] = np.expm1(y_test)

#%%
print("Creating the plots..")

countries_to_plot = ['United States', 
                     'China', 
                     'India', 
                     'Canada',
                     'Japan',
                     'Mexico']

fig, axes = plt.subplots(3, 2, figsize=(18, 15))
axes = axes.flatten()


for i, country in enumerate(countries_to_plot):
    # train data
    train_country = train_with_pred[train_with_pred['country'] == country]
    # test data
    test_country = test_with_pred[test_with_pred['country'] == country]
    
    # Plot
    axes[i].plot(train_country['date'], train_country['CO2_real'], 
                 'o-', label='Real (Train)', #color='blue',
                   alpha=0.6)
    axes[i].plot(train_country['date'], train_country['CO2_pred'], 
                 'o--', label='Predicción (Train)', #color='green', 
                 alpha=0.6)
    axes[i].plot(test_country['date'], test_country['CO2_real'], 
                 'o-', label='Real (Test)', #color='red', 
                 alpha=0.6)
    axes[i].plot(test_country['date'], test_country['CO2_pred'], 
                 'o--', label='Predicción (Test)', #color='orange', 
                 alpha=0.6)
    
    # line split
    axes[i].axvline(x=2010, color='gray', 
                    linestyle=':', 
                    linewidth=2, 
                    label='Time Split')
    
    axes[i].set_title(f'{country}', fontsize=12, fontweight='bold')
    axes[i].set_xlabel('Year')
    axes[i].set_ylabel('CO2 Emissions')
    axes[i].legend(loc='best', fontsize=8)
    axes[i].grid(True, alpha=0.3)


plt.tight_layout()
plt.savefig("../images/fig6_reg_train_test.png", dpi=300)
plt.close()


#==========================================================================
# Simulations
#==========================================================================

#%%
print("Creating sceanario where GDP increase 10% keeping the other factors constant..")

X_test_sim = X_test.copy()
gdp_original = np.expm1(X_test_sim['log_GDP_2015_USD'])

#GDP shock
gdp_sim = gdp_original * 1.10
X_test_sim['log_GDP_2015_USD'] = np.log1p(gdp_sim)


# Original Prediction
y_test_pred_base = y_test_pred

# Simulation GDP 10%
y_test_pred_sim = model.predict(X_test_sim)

# Original Scales
co2_base = np.expm1(y_test_pred_base)
co2_sim  = np.expm1(y_test_pred_sim)


#%%
impact_df = test.loc[mask_test, ['country', 'date']].copy()

impact_df['CO2_base'] = co2_base
impact_df['CO2_sim_GDP_10pct'] = co2_sim

test_sim = test.loc[mask_test, ['country', 'date']].copy()
test_sim['CO2_sim_GDP_10pct'] = co2_sim

#%%

print("Creating the plots..")

countries_to_plot = ['United States', 
                     'China', 
                     'India', 
                     'Canada',
                     'Japan',
                     'Mexico']

fig, axes = plt.subplots(3, 2, figsize=(18, 15))
axes = axes.flatten()

for i, country in enumerate(countries_to_plot):

    # Train
    train_country = train_with_pred[train_with_pred['country'] == country]
    # Test (base prediction)
    test_country = test_with_pred[test_with_pred['country'] == country]
    # Test (simulation)
    sim_country = test_sim[test_sim['country'] == country]

    # Plots
    axes[i].plot(train_country['date'], train_country['CO2_real'],
        'o-', alpha=0.6, label='Real (Train)' )
    axes[i].plot(train_country['date'], train_country['CO2_pred'],
        'o--', alpha=0.6, label='Prediction base (Train)')
    axes[i].plot(test_country['date'], test_country['CO2_real'],
        'o-', alpha=0.6, label='Real (Test)')
    axes[i].plot(test_country['date'], test_country['CO2_pred'],
        'o--', alpha=0.6, label='Prediction base (Test)')
    axes[i].plot(sim_country['date'], sim_country['CO2_sim_GDP_10pct'],
        '--', linewidth=2, label='Simulation GDP +10%')
    
    # Time split
    axes[i].axvline(x=2010, linestyle=':', linewidth=2)

    axes[i].set_title(country, fontweight='bold')
    axes[i].set_xlabel('Year')
    axes[i].set_ylabel('CO2 emissions')
    axes[i].legend(fontsize=8)
    axes[i].grid(alpha=0.3)

plt.tight_layout()
plt.savefig("../images/fig7_simulation_gdp_10pct.png", dpi=300)

#%%
impact_df_full = impact_df.merge(
    test_with_pred[['country', 'date', 'CO2_real']],
    on=['country', 'date'],
    how='left')

impact_df_full.to_csv(
    "../data/co2_gdp_simulation_test.csv",
    index=False)

print("Simulation saved at ../data/co2_gdp_simulation_test.csv")

#%%

print("""
========================================================================================================
Script 2 completed, task 2 solved.
========================================================================================================
""")