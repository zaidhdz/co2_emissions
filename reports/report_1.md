# Question 1: Comprehensive Data Acquisition and Preprocessing
## Author: Zaid Hernandez Solano


## About the Script

The script is written with the intention of allowing the user to download the data or keep the previous file if it exists in the `data` folder.  
As you can see, the script downloads three files from World Bank data:

1. `OWID_CB_WIDEF` is the dataset about “CO2 and Greenhouse Gas Emissions”. The dataset is downloaded in wide format, which is lighter than the long version. The data is filtered to cover 1960 to 2023, despite the fact that there is earlier data, with the intention of making it comparable with the other data sources. After the process, a long version is obtained, with the indicators as variables and the year–country as rows.

2. `df2_wbdata_indicator.csv` is the data dictionary of the indicators from World Bank data. It is obtained from the World Bank API. It's useful for exploring the available series, and for using the code to call information from the API, without to explore distints World Bank dataset.

3. `df3_socio_economic` is a dataset obtained using several codes and the API. It contains many socio-economic series by country-year, with the maximum available years from 1960 to 2023. Some series are about population, GDP by sector, motor vehicles, area, etc. The series were added as the models for the exam needed them.


## Data Preprocessing

The data preprocessing was reduced:  
- Obtain tidy data (row by observation and column by variable) and clean the names of the columns.  
- The principal keys of the data are country and year.  
- For missing values, the script provides the option to drop some variables or countries. I do not recommend dropping anything, but the option is there if you need it.  
- **The data was not manipulated, extrapolated, imputed, or changed in any way that could modify the information in the dataset. The reason I decided not to touch the data was to avoid data leakage. As I could see in the exam task, some models are required, and manipulating the data before splitting train-test sets is a methodological error.**


## Data Summary

Ideally, if the data had not been dropped:

- It would contain 207 countries (2008 if the total World is included).

- The data spans from 1960 to 2023.

- The dataset contains 99 features. You can see a summary of the dataset in this Markdown file:

[Data summary](../outputs/r1_summary_dimension.md)

- Missing values account for nearly 25% of all data values:

[Missing values summary](../outputs/missing_data_summary.md)


### CO2 Emissions

The CO2 emissions are the core focus of this repository. To distinguish the different sources of emissions, the following graph illustrates global CO2 emissions:

![Global CO2 Emissions](../images/fig1_global_co2.png)

The CO2 feature is composed of several CO2 sources. This is important because it helps identify the potential target feature for the next analysis and avoids double-counting CO2 emissions (for example, using cumulative CO2 data).

CO2 including LUC (Land Use Change) accounts for emissions or removals caused by changes in forested and other land areas. This metric is useful to better quantify net CO2 emissions. However, it can be negative in some specific cases (for example, South Korea in the 1960s), which can create conflicts when applying logarithms. Moreover, the analysis focuses more on socioeconomic factors than on environmental ones.


### Relationship between variables

For this exploration, the year 2023 is used, excluding the `World`. The following graphs illustrate that there are some common patterns among the countries with the highest CO2 emissions: most of them are countries with high population, high GDP, or large territorial area. Some countries, like the USA or China, have all three characteristics, while others, like Japan or South Korea, have only some of them.

- **CO2 Emission vs Population**
![CO2 vs Population](../images/fig2_co2_population_2023.png)

- **CO2 Emission vs GDP (USD constant 2015)**
![CO2 vs GDP](../images/fig3_co2_GDP2015_2023.png)

- **CO2 Emission vs KM2**
![CO2 vs KM2](../images/fig5_co2_km2_2023.png)

The relationships are more evident when a log-log scale is used, which will be helpful to consider for the subsequent modeling.


### GDP composition

To explore possible relationships between the economic composition of the highest CO2 emitters, I created this graph using the percentage of GDP by sector (for some reason, these percentages are not available for the USA). Some interesting findings:

- Agriculture is not a major GDP activity in these countries.  
- The Services sector dominates GDP in these countries.  
- Despite the apparent relationship, we should avoid drawing false conclusions; it is well known that the Industrial sector is more polluting than the Services sector.  
- This suggests that the Industrial sector has a higher GDP-to-CO2 relationship than the Services sector.  
- Based on this information, using sector-specific composition may not be appropriate; it is recommended to use total GDP instead.

![GDP sector](../images/fig4_GDP_sectors_top_emitters2023.png)
