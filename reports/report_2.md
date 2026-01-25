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

\begin{equation}
\log(\text{CO2}) = \log(\text{GDP}_{2015,\text{USD}}) + \log(\text{POPULATION}) + \log(\text{AREA}_{\text{KM}^2}) + \text{ALTERNATIVE\_AND\_NUCLEAR\_ENERGY\_SHARE}
\end{equation}


The logic behind this specification is as follows: CO2 emissions depend on:

- Economic activity: Higher GDP implies greater economic activity, such as manufacturing, transportation, mining, and higher electricity consumption.

- Population: Larger populations consume more goods and services, leading to higher CO2 emissions from daily activities.

- Territorial extension: Larger land area allows more extensive economic activities, such as mining, establishing factories, and exploiting natural resources.

- Alternative energy sources: The use of alternative or green energy can reduce CO2 emissions compared to oil or coal. Therefore, countries with a higher share of alternative energy tend to emit less CO2.

## Coefficients and Metrics

## Simulation of 10% Increase in GDP

## Interpretation

## Observations
