# Question 1: Comprehensive Data Acquisition and Preprocessing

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


## Statistics in the Data

Ideally, if the data wasn't dropped, it will contain 207 countries (2008 because the total World is included).  
The data starts at 1960 and ends in 2023. The number of features contains at least 99.

[Data summary](../outputs/r1_summary_dimension.md)

### CO2 Emissions

The CO2 emissions are the core focus of this repository. To distinguish the data about emissions, you can see the next graph, where the global emissions of CO2 are illustrated:

![Global CO2 Emissions](../images/fig1_global_co2.png)

The CO2 feature is composed of several CO2 sources. This is particularly important because it allows identifying the possible target feature for the next analysis and avoids double-counting CO2 emissions (for example, avoiding the use of cumulative CO2 data).
