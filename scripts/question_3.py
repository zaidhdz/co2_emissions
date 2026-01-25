#Question 3: Predictive Modeling and Scenario Analysis

# %%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score


#====================================================================================
# Merging Data
#====================================================================================
#%%

#load data
print("Loading the data...")
co2_data=pd.read_csv("../data/df5_cleaned_co2_socioeconomic.csv")
co2_data = co2_data[co2_data['country'] != 'World']

motor_vehicles=pd.read_csv("../data/motor_vehicles.csv")
motor_vehicles = motor_vehicles.drop(columns=['pais'])

#%%
co2_vehicles=co2_data.merge(
    motor_vehicles,
    on=['country', 'date'], how='left')

co2_vehicles['IMPUTED_VEHICLES_1K_PEOPLE'] = (
    co2_vehicles['MOTOR_VEHICLES_PER_1OOO_PEOPLE'].combine_first(co2_vehicles['VEHICLES_PER_1K_PEOPLE']))
#%%
print("Split the Data")
train = co2_vehicles[co2_vehicles['date'] <= 2010].copy()
test  = co2_vehicles[co2_vehicles['date'] > 2010].copy()

#%%
#Selecting variables
target = 'OIL_CO2'

features = [
    #"POPULATION",
    "GDP_2015_USD",
    "IMPUTED_VEHICLES_1K_PEOPLE",
    "ALTERNATIVE_AND_NUCLEAR_ENERGY_SHARE",
    #"URBAN_POPULATION_SHARE"
    'AREA_KM2'
    ]


#Variables needed in log
log_vars = [
    #"POPULATION",
    "GDP_2015_USD",
    "VEHICLES_TOTAL",
    "AREA_KM2"
    ]

#Features needed for the regression
final_features = [
    #"log_POPULATION",
    "log_GDP_2015_USD",
    "log_VEHICLES_TOTAL",
    #"log_SERVICES_2015_USD",
    "ALTERNATIVE_AND_NUCLEAR_ENERGY_SHARE",
    "log_AREA_KM2"
    ]



#%%
print("Interpolate and imputated data")

train[features] = (
    train
    .sort_values('date')
    .groupby('country')[features]
    .transform(lambda x: x.interpolate(method='linear')
                          .ffill()
                          .bfill())
)

test[features] = (
    test
    .sort_values('date')
    .groupby('country')[features]
    .transform(lambda x: x.interpolate(method='linear')
                          .ffill()
                          .bfill()))

#%%

year_mean_train = (
    train
    .groupby('date')['IMPUTED_VEHICLES_1K_PEOPLE']
    .mean()
    .sort_index()
)

def impute_from_last_train_year(year):
    past_years = year_mean_train.loc[year_mean_train.index <= year]
    return past_years.iloc[-1]

# Train
train['IMPUTED_VEHICLES_1K_PEOPLE'] = (
    train['IMPUTED_VEHICLES_1K_PEOPLE']
    .fillna(train['date'].map(year_mean_train))
)

# Test
test['IMPUTED_VEHICLES_1K_PEOPLE'] = (
    test['IMPUTED_VEHICLES_1K_PEOPLE']
    .fillna(test['date'].apply(impute_from_last_train_year))
)

#%%
for df in [train, test]:
    df['VEHICLES_TOTAL'] = (
        df['POPULATION'] / 1000) * df['IMPUTED_VEHICLES_1K_PEOPLE']
    

#%%
for col in log_vars:
    train[f'log_{col}'] = np.log1p(train[col])
    test[f'log_{col}']  = np.log1p(test[col])

train['log_OIL_CO2'] = np.log1p(train[target])
test['log_OIL_CO2']  = np.log1p(test[target])

#%%
#Drop the NA's
mask_train = (
    train[final_features].notna().all(axis=1) &
    train['log_OIL_CO2'].notna())

X_train = train.loc[mask_train, final_features]
y_train = train.loc[mask_train, 'log_OIL_CO2']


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
coef_df.to_markdown("../outputs/q3_model_coefficient.md", index=False)


#%%
# test data
mask_test = (
    test[final_features].notna().all(axis=1) &
    test['log_OIL_CO2'].notna())

X_test = test.loc[mask_test, final_features]
y_test = test.loc[mask_test, 'log_OIL_CO2']

mask_train = (
    train[final_features].notna().all(axis=1) &
    train['log_OIL_CO2'].notna()
)

X_train = train.loc[mask_train, final_features]
y_train = train.loc[mask_train, 'log_OIL_CO2']

X_train = X_train[final_features]
X_test  = X_test[final_features]


#%%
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

## Test Metrics

- **R2 Score:** {test_r2:.4f}
- **MSE:** {test_mse:.4f}
- **RMSE:** {test_rmse:.4f}
- **MAE:** {test_mae:.4f}

"""
output_path = "../outputs/q3_model_metrics.md"
with open(output_path, "w", encoding="utf-8") as f:
    f.write(md_text)


#==========================================================================
# Simulations
#==========================================================================

#%%
# Add prediction to the original data

train_with_pred = train.loc[mask_train].copy()
train_with_pred['OIL_CO2_pred'] = np.expm1(y_train_pred)
train_with_pred['OIL_CO2_real'] = np.expm1(y_train)

test_with_pred = test.loc[mask_test].copy()
test_with_pred['OIL_CO2_pred'] = np.expm1(y_test_pred)
test_with_pred['OIL_CO2_real'] = np.expm1(y_test)


#%%

print("Creating scenario: vehicles reduced by 50%")

X_test_sim = X_test.copy()

veh_original = np.expm1(X_test_sim['log_VEHICLES_TOTAL'])
veh_sim = veh_original * 0.5

X_test_sim['log_VEHICLES_TOTAL'] = np.log1p(veh_sim)

y_test_pred_base = model.predict(X_test)
y_test_pred_sim  = model.predict(X_test_sim)

co2_base = np.expm1(y_test_pred_base)
co2_sim  = np.expm1(y_test_pred_sim)

test_sim = test.loc[mask_test, ['country', 'date']].copy()
test_sim['OIL_CO2_sim_VEHICLES_50pct'] = co2_sim


#%%
impact_df = test.loc[mask_test, ['country', 'date']].copy()

impact_df['OIL_CO2_base'] = co2_base
impact_df['OIL_CO2_sim_vehicles_50pct'] = co2_sim

print("""
========================================================================================================
OIL CO2 Simulation
========================================================================================================
""")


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
    axes[i].plot(train_country['date'], train_country['OIL_CO2_real'],
        'o-', alpha=0.4, label='Real (Train)' )
    axes[i].plot(train_country['date'], train_country['OIL_CO2_pred'],
        'o--', alpha=0.4, label='Prediction base (Train)')
    axes[i].plot(test_country['date'], test_country['OIL_CO2_real'],
        'o-', label='Real (Test)')
    axes[i].plot(test_country['date'], test_country['OIL_CO2_pred'],
        'o--', label='Prediction base (Test)')
    axes[i].plot(sim_country['date'], sim_country['OIL_CO2_sim_VEHICLES_50pct'],
        '--', linewidth=2, label='Simulation VEHICLES -50%')
    
    # Time split
    axes[i].axvline(x=2010, linestyle=':', linewidth=2)

    axes[i].set_title(country, fontweight='bold')
    axes[i].set_xlabel('Year')
    axes[i].set_ylabel('Oil CO2 emissions')
    axes[i].legend(fontsize=8)
    axes[i].grid(alpha=0.3)

plt.tight_layout()
plt.savefig("../images/fig8_simulation_electric_vehicles.png", dpi=300)


print("""
========================================================================================================
TOTAL CO2 Simulation
========================================================================================================
""")


#%%
test_sim = test.loc[mask_test, ['country', 'date', 'CO2', 'OIL_CO2']].copy()
test_sim['OIL_CO2_sim_vehicles_50pct'] = co2_sim

# Sceanrio Simulation
# CO2_total_shock = CO2_total_real - OIL_CO2_real + OIL_CO2_simulado
test_sim['CO2_total_shock'] = (
    test_sim['CO2']
    - test_sim['OIL_CO2'] 
    + test_sim['OIL_CO2_sim_vehicles_50pct']
)

#%%
print("Creating the plots for CO2 TOTAL impact..")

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
    # Test
    test_country = test_with_pred[test_with_pred['country'] == country]
    # Simulation
    sim_country = test_sim[test_sim['country'] == country]
    
    # Plots
    axes[i].plot(train_country['date'], train_country['CO2'],
             'o-', alpha=0.5, label='CO2 total histórico (Train)', 
             linewidth=2)
    axes[i].plot(test_country['date'], test_country['CO2'],
             'o-', label='CO2 total real (Test)', linewidth=2)
    axes[i].plot(sim_country['date'], sim_country['CO2_total_shock'],
             'o--', linewidth=2, label='CO2 total – vehicles -50%')
    
    axes[i].axvline(x=2010, linestyle=':', linewidth=2, color='black', alpha=0.5)
    
    axes[i].set_title(country, fontweight='bold', fontsize=12)
    axes[i].set_xlabel('Year')
    axes[i].set_ylabel('CO2 emissions (total)')
    axes[i].legend(fontsize=9)
    axes[i].grid(alpha=0.3)

plt.tight_layout()
plt.savefig("../images/fig9_simulation_co2_total_impact.png", dpi=300)


#%%

year_to_analyze = 2023

impact_year = impact_df[impact_df['date'] == year_to_analyze]
test_year = test_sim[test_sim['date'] == year_to_analyze]

reduction_df = pd.DataFrame({
    'Country': impact_year['country'],
    'Total_CO2_Observed': test_year['CO2'],
    'Total_CO2_EV_shock': test_year['CO2_total_shock'],
    'Total_CO2_Reduction': test_year['CO2'] - test_year['CO2_total_shock'],
    'Var %': ((test_year['CO2'] - test_year['CO2_total_shock']) / test_year['CO2']) * 100
})

#%%
reduction_df = reduction_df.groupby('Country').sum().reset_index()

# Top 10 countries
top_total = reduction_df.sort_values('Total_CO2_Reduction', ascending=False).head(10)

# Guardar en Markdown
with open("../outputs/q3_vehicle_reduction_tables.md", "w") as f:
    f.write("\n\n## Top 10 Total CO2 Reduction 2023\n\n")
    f.write(top_total.to_markdown(index=False))

print("""
========================================================================================================
Script 3 completed, task 3 solved.
========================================================================================================
""")