#Question 4: Classification and Policy Implications

#%%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import ConfusionMatrixDisplay
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix)



#%%
#load data
print("Loading the data...")
co2_data=pd.read_csv("../data/df5_cleaned_co2_socioeconomic.csv")

#%%
print("""
========================================================================================================
Creating the binary target variable
========================================================================================================
""")

target_dataset = co2_data.copy()
target_dataset['date'] = pd.to_numeric(target_dataset['date'])
target_dataset = target_dataset.sort_values(['country', 'date']).reset_index(drop=True)



#%%
YEARS_AHEAD = 10
REDUCTION_THRESHOLD = 0.15 

print(f"""
--------------------------------------------------------------
YEARS_AHEAD: {YEARS_AHEAD} years
REDUCTION_THRESHOLD: {REDUCTION_THRESHOLD}%
--------------------------------------------------------------
""")

#Year in the next decade
target_dataset['future_year'] = target_dataset['date'] + YEARS_AHEAD

#Extract the future data
future = target_dataset[['country', 'date', 'CO2_PER_CAPITA']].copy()
future.columns = ['country', 'future_year', 'CO2_PER_CAPITA_FUTURE']

#%%

#Mege the present with the future 
target_dataset = target_dataset.merge(
    future,
    on=['country', 'future_year'],
    how='left')


#%%
target_dataset['pct_change_10y'] = (
    (target_dataset['CO2_PER_CAPITA_FUTURE'] - target_dataset['CO2_PER_CAPITA']) /
    target_dataset['CO2_PER_CAPITA'])

#Avoid infinite pct
target_dataset.loc[target_dataset['CO2_PER_CAPITA'] <= 0, 'pct_change_10y'] = np.nan


#%%
print('Creating the binary target based on the Reduction Treshold...')

target_dataset['TARGET_REDUCE_CO2_10Y'] = (
    (target_dataset['pct_change_10y'] <= -REDUCTION_THRESHOLD) &
    (target_dataset['CO2_PER_CAPITA_FUTURE'].notna())).astype(int)


#%%
#Drop Missing Future Data
dataset_model = target_dataset[target_dataset['CO2_PER_CAPITA_FUTURE'].notna()].copy()

print("Target Distribution:")
print(dataset_model['TARGET_REDUCE_CO2_10Y'].value_counts())
print(f"\nProportion Class 1: {dataset_model['TARGET_REDUCE_CO2_10Y'].mean():.2%}")


#%%
print("""
--------------------------------------------------------------
Save the Dataset with the Binary Target...
--------------------------------------------------------------
""")

dataset_model.to_csv("../data/df6_co2_binary_target.csv", index=False)


#%%
print("""
========================================================================================================
Begin the model classification: Random Forest
========================================================================================================
""")

TRAIN_END_YEAR = 2000

train = dataset_model[dataset_model['date'] <= TRAIN_END_YEAR].copy()
test  = dataset_model[dataset_model['date'] >  TRAIN_END_YEAR].copy()


#%%
leakage_excluded = [
    # Auxiliar
    'country', 'date', 'future_year',
    'CO2_PER_CAPITA_FUTURE', 'pct_change_10y',
    'TARGET_REDUCE_CO2_10Y',

    # Growth
    'CO2_GROWTH_ABS', 'CO2_GROWTH_PRCT',
    'CO2_INCLUDING_LUC_GROWTH_ABS', 'CO2_INCLUDING_LUC_GROWTH_PRCT',

    # cumulative
    'CUMULATIVE_CEMENT_CO2', 'CUMULATIVE_CO2',
    'CUMULATIVE_CO2_INCLUDING_LUC', 'CUMULATIVE_COAL_CO2',
    'CUMULATIVE_FLARING_CO2', 'CUMULATIVE_GAS_CO2',
    'CUMULATIVE_LUC_CO2', 'CUMULATIVE_OIL_CO2',
    'CUMULATIVE_OTHER_CO2',

    # related to the target
    'CO2', 'CO2_PER_CAPITA',
    'CO2_INCLUDING_LUC', 'CO2_INCLUDING_LUC_PER_CAPITA',

    # climate impact variables
    'SHARE_OF_TEMPERATURE_CHANGE_FROM_GHG',
    'TEMPERATURE_CHANGE_FROM_CH4',
    'TEMPERATURE_CHANGE_FROM_CO2',
    'TEMPERATURE_CHANGE_FROM_GHG',
    'TEMPERATURE_CHANGE_FROM_N2O',

    # global share variables
    'SHARE_GLOBAL_CEMENT_CO2', 'SHARE_GLOBAL_CO2',
    'SHARE_GLOBAL_CO2_INCLUDING_LUC', 'SHARE_GLOBAL_COAL_CO2',
    'SHARE_GLOBAL_CUMULATIVE_CEMENT_CO2',
    'SHARE_GLOBAL_CUMULATIVE_CO2',
    'SHARE_GLOBAL_CUMULATIVE_CO2_INCLUDING_LUC',
    'SHARE_GLOBAL_CUMULATIVE_COAL_CO2',
    'SHARE_GLOBAL_CUMULATIVE_FLARING_CO2',
    'SHARE_GLOBAL_CUMULATIVE_GAS_CO2',
    'SHARE_GLOBAL_CUMULATIVE_LUC_CO2',
    'SHARE_GLOBAL_CUMULATIVE_OIL_CO2',
    'SHARE_GLOBAL_CUMULATIVE_OTHER_CO2',
    'SHARE_GLOBAL_FLARING_CO2', 'SHARE_GLOBAL_GAS_CO2',
    'SHARE_GLOBAL_LUC_CO2', 'SHARE_GLOBAL_OIL_CO2',
    'SHARE_GLOBAL_OTHER_CO2'
]

#%%
#Drop the vars with more missing values

missing_share = train.isna().mean().sort_values(ascending=False)
top10_missing_vars = missing_share.head(15).index.tolist()
train = train.drop(columns=top10_missing_vars)
test = test.drop(columns=top10_missing_vars)

#%%
#Drop leakage and excluded feature
X_train = train.drop(
    columns=[c for c in leakage_excluded if c in train.columns])
y_train = train['TARGET_REDUCE_CO2_10Y']


X_test = test.drop(
    columns=[c for c in leakage_excluded if c in test.columns])
y_test = test['TARGET_REDUCE_CO2_10Y']


#%%

assert list(X_train.columns) == list(X_test.columns)
print("Train:", X_train.shape, y_train.shape)
print("Test :", X_test.shape, y_test.shape)


#%%

print("""
--------------------------------------------------------------
Impute using median
--------------------------------------------------------------
""")

imputer = SimpleImputer(strategy='median')

X_train_imputed = pd.DataFrame(
    imputer.fit_transform(X_train),
    columns=X_train.columns,
    index=X_train.index)


X_test_imputed = pd.DataFrame(
    imputer.transform(X_test),
    columns=X_test.columns,
    index=X_test.index)

#%%

print("""
Trainnig Model...
""")

co2_rf = RandomForestClassifier(
    n_estimators=500,
    max_depth=None,
    min_samples_leaf=5,
    random_state=1234,
    n_jobs=-1,
    class_weight='balanced')



co2_rf.fit(X_train_imputed, y_train)


#%%

#Creating the predictions

y_train_pred = co2_rf.predict(X_train_imputed)
y_test_pred = co2_rf.predict(X_test_imputed)

#Prob
y_test_proba = co2_rf.predict_proba(X_test_imputed)[:, 1]

#%%
# Compute metrics
accuracy  = accuracy_score(y_test, y_test_pred)
precision = precision_score(y_test, y_test_pred)
recall    = recall_score(y_test, y_test_pred)
f1        = f1_score(y_test, y_test_pred)
roc_auc   = roc_auc_score(y_test, y_test_proba)
cm        = confusion_matrix(y_test, y_test_pred)

#%%

metrics_rf_co2 = f"""
## Model Performance 

    -Accuracy: {accuracy:.3f}
    -Precision: {precision:.3f}
    -Recall: {recall:.3f}
    -F1-score: {f1:.3f}
    -ROC-AUC: {roc_auc:.3f}"""

with open("../outputs/q4_rf_co2_metrics.md", "w") as f:
    f.write(metrics_rf_co2)



#%%

# Crear figura
plt.figure(figsize=(5, 5))

# Plot confusion matrix
disp = ConfusionMatrixDisplay(
    confusion_matrix=confusion_matrix(y_test, y_test_pred),
    display_labels=["No reduction", "Reduction"]
)

disp.plot(cmap="Reds", values_format="d")
plt.title("Reducion Next Decade: Confusion Matrix")
plt.tight_layout()

# Guardar figura
plt.savefig("../images/fig10_rf_co2_confusion_matrix.png", dpi=300)
plt.close()

#%%
#print('Feature Importance...')

importances = pd.Series(
    co2_rf.feature_importances_,
    index=X_train_imputed.columns).sort_values(ascending=False)

#%%
top20 = importances.head(20)

# Crear figura
plt.figure(figsize=(8, 6))
plt.barh(top20.index[::-1], top20.values[::-1])
plt.xlabel("Feature Importance")
plt.title("Reducion Next Decade: Top 20 Feature Importances")
plt.tight_layout()

# Guardar figura
plt.savefig("../images/fig11_rf_co2_feature_importance_barh.png", dpi=300)
plt.close()

print("""
========================================================================================================
Script 4 completed, task 4 with issues.
========================================================================================================
""")