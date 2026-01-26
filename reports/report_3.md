# Question 3: Fermi Problem and Sensitivity Analysis
## Author: Zaid Hernandez Solano

## Define a New Target Feature
The target for this exercise was not the total CO2 emissions, but the CO2 emissions coming from oil. The main assumption is that vehicle use affects total CO2 emissions primarily through the emissions originating from oil. This changes the problem compared to the previous model and allows the introduction of the number of vehicles as a predictive feature.


## Adding New Data about Vehicles

Since there is no direct indicator for the number of motor vehicles in the World Bank database, I decided to create the variable using the "Motor Vehicles per 1,000 people" rate.

### Scraping Data from "Datosmacro.com"

Although the "Motor Vehicles per 1,000 people" indicator is included in the World Bank database, as the reader can notice in Report 1, it is one of the most incomplete indicators in the dataset. Therefore, I decided to use some tables I found on the website: [DatosMacro - Vehículos en uso](https://datosmacro.expansion.com/negocios/vehiculos-en-uso).

I used the script [question_3_scraping_previous.py](../scripts/question_3_scraping_previous.py) to scrape the website and obtain data that could be useful for constructing the `VEHICLES_TOTAL` feature.

The script searches the years 2005 to 2022 to obtain the "Motor Vehicles per 1,000 people" rate for some countries. The script saves a `.csv` file for each scraped page and then combines the data into a single file. Since the website is in Spanish, a translation function is applied to translate the country names, and the data is then merged with the World Bank dataset using a left join.

The data is merged giving priority to the World Bank data when it exists. I made some visual comparisons between the DatosMacro data and the World Bank data, and they appear to be consistent. Although DatosMacro is not a formal data source like the World Bank, I believe it can be useful for this exercise. In other words, it seems to provide a more objective estimate than simply using the mean of the very limited World Bank data.

## Data Splitting

The data were split using the same criteria as the previous exercise.  

- **Train:** from 1960 to 2009 (50 years)  
- **Test:** from 2010 to 2023 (14 years)  

Approximately 80% of the years were used for training and 20% for testing.

## Interpolating Vehicles Data (Assumptions)

After Spliting the data begins the process of interpolate data separated:

1. Interpolate all the features by country using a linear method. This helps fill the missing years within each country's series.

2. Only for the training set, fill the missing values in `IMPUTED_VEHICLES_1K_PEOPLE` with the annual mean. This is useful for cases where there are no observations for some countries.

3. Since the Train and Test sets are treated separately, there are cases where the Test set has no observations for some countries that would allow interpolation. In those cases, the last available value from the Train set is used to fill the country's years in the Test set. This does not create data leakage, since the Test data are not used to interpolate the Train set.

4. With the complete country-year series of `IMPUTED_VEHICLES_1K_PEOPLE`, it is possible to create the `VEHICLES_TOTAL` variable. To do this, divide `POPULATION` by 1,000 and then multiply by `IMPUTED_VEHICLES_1K_PEOPLE`.

5. The process continues by creating the log-transformed variables and dropping any remaining missing values.

## Model Oil CO2 

The model was specified by the following equation:

$$
\log(\text{CO2}) = \log(\text{GDP\_2015\_USD}) + \log(\text{VEHICLES\_TOTAL}) + \log(\text{AREA\_KM2}) + \text{ALTERNATIVE\_AND\_NUCLEAR\_ENERGY\_SHARE}
$$

The signs of the coefficients remain consistent with the previous analysis: GDP, total vehicles, and area in KM² increase CO2 emissions, while alternative energies reduce them.  

The coefficients are as follows:  

[Model Oil CO2 Coefficients](../outputs/q3_model_coefficient.md)  

Regarding the model's performance, the results are as follows:  

[Model CO2 Metrics](../outputs/q3_model_metrics.md)  

The performance metrics are slightly lower than those of the model in Report 2, but they still appear reasonable without signs of overfitting.


## Simulation of Adoption of Electric Vehicles by 50% of the Population

For this analysis, we assume that `VEHICLES_TOTAL` decreases by 50% due to the adoption of electric vehicles. This does not mean that 50% of people acquire electric vehicles, rather, it assumes that `IMPUTED_VEHICLES_1K_PEOPLE` is reduced by half, which in turn affects `VEHICLES_TOTAL`. This allows us to simulate the impact on CO2 emissions from oil.  

Another assumption in this analysis is that the use of electric vehicles does not increase CO2 emissions through other channels (for example, in some countries, electricity production could be based on coal or other high-emission energy sources).


**Simulation on Oil CO2**

Assuming a 50% reduction in vehicles, the model shows a decrease in CO2 emissions from oil compared to the baseline prediction.  

![Shock Oil CO2 -50% Vehicles](../images/fig8_simulation_electric_vehicles.png)

**Simulation on Total CO2 Emissions**

Using the simulation data, it is possible to observe the impact on total CO2 emissions. The calculation is as follows:  
`CO2_TOTAL_SIMULATION`=`CO2_TOTAL`-`OIL_CO2`+`OIL_CO2_SIMULATION`

The resulting graph shows:  

![Shock Total CO2 -50% Vehicles](../images/fig9_simulation_co2_total_impact.png)

The reduction is not uniform across countries, some countries depend less on oil as an energy source check the 2023 reduction:

[Impact in Total CO2 by EV](../outputs/q3_vehicle_reduction_tables.md)

## Results and Potential Limitations

Based on the results, we could conclude:

- The method to estimate the total number of vehicles in the countries seems plausible.
- The model specification may have problems estimating Oil CO2 emissions in countries such as the USA or India; the model tends to underestimate.
- As a consequence of the previous point, the total CO2 emissions could appear very reduced as a result of Electric Vehicle adoption, not because the reduction is very effective, but because the model tends to underestimate.
- Countries where CO2 emissions mainly depend on sources such as coal, like China, do not seem to be affected by the impact of Electric Vehicles.
- In any case, models by region or by country could be more effective than this pooled regression.


