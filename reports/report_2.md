# Question 2: Predictive Modeling and Scenario Analysis
## Autor: Zaid Hernandez Solano

For this model, a regression model was estimated using panel time data. The target feature is `CO2`, which represents CO2 emissions excluding Land Use Change–induced carbon emissions. The predictive features are `log_POPULATION`, `log_GDP_2015_USD`, `log_AREA_KM2`, and `ALTERNATIVE_AND_NUCLEAR_ENERGY_SHARE`.

## Split the Data

The `train` and `test` sets were split using the year 2010:
- **Train:** from 1960 to 2009 (50 years)  
- **Test:** from 2010 to 2023 (14 years)

Approximately 80% of the years were used for training and 20% for testing. The possibility of using temporal cross-validation to obtain better simulation results was considered, but due to time constraints, it was not implemented.

## Interpolation and Imputation Data

After splitting the dataset, linear interpolation was applied to each dataset separately in order to avoid data leakage. Only after interpolation were the log variables calculated for the regression model. This preserves the original scale during interpolation and avoids imposing exponential dynamics. After that, any remaining NAs were dropped from each dataset.

These considerations are the reason why no modifications were made to the script for Question 1.

## Model Specification

The model was specified by the following equation:

$$
\log(\text{CO2}) = \log(\text{GDP_2015_USD}) + \log(\text{POPULATION}) + \log(\text{AREA_KM2}) + \text{ALTERNATIVE_AND_NUCLEAR_ENERGY_SHARE}
$$

The logic behind this specification is as follows: CO2 emissions depend on:

- Economic activity: Higher GDP implies greater economic activity, such as manufacturing, transportation, mining, and higher electricity consumption.

- Population: Larger populations consume more goods and services, leading to higher CO2 emissions from daily activities.

- Territorial extension: Larger land area allows more extensive economic activities, such as mining, establishing factories, and exploiting natural resources.

- Alternative energy sources: The use of alternative or green energy can reduce CO2 emissions compared to oil or coal. Therefore, countries with a higher share of alternative energy tend to emit less CO2.

## Coefficients and Metrics

The model coefficients were as follows:

[Model CO2 Coefficients](../outputs/q2_model_coefficient.md)

As you can see, `log_GDP_2015_USD`, `log_POPULATION`, and `log_AREA_KM2` have positive coefficients, with `log_GDP_2015_USD` being the most influential variable in the regression. These features are in log scale, as is `CO2`, so their coefficients should be interpreted as elasticities. In contrast, `ALTERNATIVE_AND_NUCLEAR_ENERGY_SHARE` is expressed as a percentage in its original scale, which is why it was not transformed.

**Interpretation of the regression coefficients**

- A 1% increase in GDP is associated with a 0.888931% increase in CO2 emissions.  
- A 1% increase in population is associated with a 0.012499% increase in CO2 emissions.  
- A 1% increase in land area is associated with a 0.00306322% increase in CO2 emissions.  
- A 1 percentage point increase in alternative energy share is associated with a 0.0114892% decrease in CO2 emissions.  

These interpretations reflect that the first three variables are in log scale, so their coefficients are elasticities, while the alternative energy share is in its original scale, giving a semi-elasticity interpretation.

**Metrics**

The model performance metrics were as follows:

![Model CO2 Metrics](../outputs/q2_model_metrics.md)

Using the latest model run:

- **Train Metrics**
    - **R² Score:** 0.8322  
    - **MSE:** 0.5806  
    - **RMSE:** 0.7620  
    - **MAE:** 0.6043  
    - **Notes:** The R² indicates that approximately 83% of the variance in log(CO2) is explained by the model on the training set. The RMSE and MAE are reasonably low, suggesting good predictive accuracy.

- **Test Metrics**
    - **R² Score:** 0.8273  
    - **MSE:** 0.5234  
    - **RMSE:** 0.7235  
    - **MAE:** 0.5903  
    - **Notes:** The test metrics are very similar to the training metrics, which indicates that the model generalizes well and there is no obvious overfitting.

Overall, the model performs well. The R² values are high but not excessively close to 1, which reduces the risk of overfitting. The similarity between training and test metrics confirms that data leakage was successfully avoided and that the model generalizes adequately. The relatively low RMSE and MAE values further support the model's good predictive performance.

## Simulation of 10% Increase in GDP

Using the latest regression, a scenario where GDP increases by 10% was simulated.  

1. Create the 10% shock in the original data:  
`gdp_sim = gdp_original * 1.10`  

2. Transform to logarithmic scale:  
`X_test_sim['log_GDP_2015_USD'] = np.log1p(gdp_sim)`  

3. Generate the prediction:  
`y_test_pred_sim = model.predict(X_test_sim)`  

4. Convert the predicted CO2 back to the original scale (million tonnes):  
`co2_sim  = np.expm1(y_test_pred_sim)`  

5. Graph the results:

![Shock GDP 10%](../images/fig7_simulation_gdp_10pct.png)


## Observations

As you can see, the impact of a 10% GDP increase results in a rise in total CO2 emissions (purple line). However, the predictions are not perfect. The model tends to underestimate CO2 emissions for the main emitting countries: USA, China, and India. For medium-emission countries, the estimates are more accurate. This may reflect a weakness in the model and suggests that it could be segmented by regions or groups of countries with similar characteristics. The possibility of exploring other modeling approaches remains open.
