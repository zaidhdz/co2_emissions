# Question 4: Classification and Policy Implications
## Author: Zaid Hernandez Solano

## Creating the Binary Target Variable

To capture meaningful variables associated with CO2 reduction over the next 10 years, I chose to use `CO2_PER_CAPITA`. This variable accounts for population size, which helps reduce demographic bias. As a result, changes in this indicator are more likely to reflect structural policy shifts rather than effects driven by population decline or economic crises.

## Steps to Create the Binary Variable

1. Create a variable `future_year` by adding 10 years to the variable `date`.
2. Extract `future_year` and `CO2_PER_CAPITA`, and rename the last variable as `CO2_PER_CAPITA_FUTURE`.
3. Merge the future values with the present data.
4. Calculate `pct_change_10y` using a simple percentage variation.
5. If `pct_change_10y` is lower than the threshold of −15%, it is considered a significant reduction in the next 10 years, so the binary target `TARGET_REDUCE_CO2_10Y` is created.
6. Naturally, since the data only goes up to 2023, any current observation later than 2013 does not have a `TARGET_REDUCE_CO2_10Y`, so it is dropped from this dataset.

## Imputation

**Data Split**

As usual, before imputing data, splitting the dataset is required:
- 1960 to 2000 for the training set
- 2000 to 2013 for the test set

**Dropping Features**

Since there are some features with almost all values missing, I decided to drop those variables (imputation does not make much sense in these cases).

There are also several variables that could contain information from the future (such as growth rates), global shares, temperature, cumulative CO₂ values, or auxiliary information (such as the country name). All these variables were explicitly dropped.

**Imputation**

Since Random Forest models cannot handle missing values directly, the imputation was performed using the median for each training and test dataset separately


## Random Forest Model

- A Random Forest classifier with 500 decision trees was trained.
- Trees were grown without an explicit depth limit, while enforcing a minimum of 10 observations per leaf to control overfitting.
- Class imbalance was addressed using balanced class weights.

## Model Performance

[Performace Random Forest](../outputs/q4_rf_co2_metrics.md)

As you can see, the model does not have good performance:
- The recall is very low (0.101). The model only identifies 10 out of 100 cases where the country could reduce CO2 in the next 10 years.
- The precision is also low (0.522). When the model predicts a country will reduce CO2, it is correct only 52% of the time.

The model has an evident problem, probably related to imbalanced classes. It is necessary to explore different thresholds and hyperparameters.

![Confusion Matrix](../images/fig10_rf_co2_confusion_matrix.png)


## Feature Importance

![Feature Importance](../images/fig11_rf_co2_feature_importance_barh.png)


## Policy Based on Results

The model is not correctly specified yet, so making policy recommendations does not make much sense. However, if the feature importance does not change in other models with better specifications, I could say that countries with high dependence on oil are the most attractive candidates to adopt green alternatives to fossil fuels in order to make a structural change in their CO2 emissions.