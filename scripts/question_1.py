#Question 1: Comprehensive Data Acquisition and Preprocessing

# %%
import pandas as pd
import numpy as np
from pathlib import Path
import urllib.request
import wbdata
import matplotlib.pyplot as plt

#========================================================================================================
# CO2 Emissions Data from World Bank
#========================================================================================================

#%%
#checking if the file exists
ruta_1 = Path("../data/OWID_CB_WIDEF.csv")
if ruta_1.exists():
    input_download = input("OWID_CB_WIDEF.csv already exist, do you want to download it again?(y/n):")
else:
    input_download = input("OWID_CB_WIDEF.csv does not exist, do you want to download it?(y/n):")

if input_download in ["y","yes"]:
    print("Downloading...")
    url = "https://data360files.worldbank.org/data360-data/data/OWID_CB/OWID_CB_WIDEF.csv"
    urllib.request.urlretrieve(url, ruta_1)
    print("Download completed.")
elif input_download in ["n","no"]:
    print("Download cancelled.")
else:
    print("Invalid option. Please enter y or n.")

# %%
#loading the data
co2_data = pd.read_csv(ruta_1)

# %%

#getting the year columns

cols_to_drop = [
    col for col in co2_data.columns
    if col.isdigit() and 1750 <= int(col) <= 1959]

co2_data = co2_data.drop(columns=cols_to_drop)

years = [str(y) for y in range(1960, 2024)]


#%%

#working with INDICATOR column wich contains the variable names
co2_data['INDICATOR'] = co2_data['INDICATOR'].str.replace('OWID_CB_', '', regex=False)

co2_ts = co2_data[['REF_AREA_LABEL', 'INDICATOR'] + years] 

#melting the dataframe to long format
co2_long = co2_ts.melt(
    id_vars=['REF_AREA_LABEL', 'INDICATOR'],
    value_vars=years,
    var_name='date',
    value_name='value'
)

#pivoting the dataframe to have indicators as columns
co2_final = co2_long.pivot_table(
    index=['REF_AREA_LABEL', 'date'],
    columns='INDICATOR',
    values='value'
).reset_index()

#%%

#writing the final dataframe to a csv file
co2_final = co2_final.rename(columns={'REF_AREA_LABEL': 'country'})
co2_final['date']=co2_final['date'].astype(int)
co2_final.to_csv("../data/df1_co2_emissions_cleaned.csv", index=False)

# ========================================================================================================
# Socio-economic and demographic indicators
# ========================================================================================================

#%%
ruta_3 = Path("../data/df2_wbdata_indicator.csv")
if ruta_3.exists():
    download_dictionary = input("df2_wbdata_indicator.csv already exist, do you want to download it again?(y/n):")
else:
    download_dictionary = input("df2_wbdata_indicator.csv does not exist, do you want to download it?(y/n):")
if download_dictionary in ["y","yes"]:
    print("Downloading...")
    names_inds = wbdata.get_indicators()
    names_inds = pd.DataFrame(names_inds)
    names_inds.to_csv("../data/df2_wbdata_indicator.csv", index=False)
    print("Download completed.")
elif download_dictionary in ["n","no"]:
    print("Download cancelled.")
else:
    print("Invalid option. Please enter y or n.")

#%%

ruta_2 = Path("../data/df3_socio_economic.csv")
if ruta_2.exists():
    download_socioeconomic = input("df3_socio_economic.csv already exist, do you want to download it again?(y/n):")
else:
    download_socioeconomic = input("df3_socio_economic.csv does not exist, do you want to download it?(y/n):")
if download_socioeconomic in ["y","yes"]:
    print("Downloading...")
    indicators = {
    "NY.GDP.MKTP.KD": "GDP_2015_USD",
    "SP.URB.TOTL":"URBAN_POPULATION_TOTAL",
    "SP.URB.TOTL.IN.ZS":"URBAN_POPULATION_SHARE",
    "SP.RUR.TOTL": "RURAL_POPULATION_TOTAL",
    "SP.RUR.TOTL.ZS": "RURAL_POPULATION_SHARE",
    "EG.USE.COMM.CL.ZS": "ALTERNATIVE_AND_NUCLEAR_ENERGY_SHARE",
    "NV.AGR.TOTL.ZS": "AGRICULTURE_SHARE_GDP",
    "NV.AGR.TOTL.KD": "AGRICULTURE_2015_USD",
    "NV.IND.TOTL.ZS":"INDUSTRY_SHARE_GDP",
    "NV.IND.TOTL.KD": "INDUSTRY_2015_USD",
    "NV.IND.MANF.ZS": "MANUFACTURING_SHARE_GDP",
    "NV.IND.MANF.KD": "MANUFACTURING_2015_USD",
    "NV.SRV.TOTL.ZS":"SERVICES_SHARE_GDP",
    "NV.SRV.TOTL.KD": "SERVICES_2015_USD",
    "SP.DYN.LE00.IN": "LIFE_EXPECTANCY",
    "SE.SCH.LIFE": "SCHOOL_EXPECTANCY_YEARS",
    "NY.GDP.PCAP.KD":"GDP_PER_CAPITA_CONSTANT_2015_USD",
    "IS.VEH.NVEH.P3": "MOTOR_VEHICLES_PER_1OOO_PEOPLE", #Motor vehicles (per 1,000 people)
    "IS.VEH.PCAR.P3": "PASSENGER_CAR_PER_1000_PEOPLE", #Passenger cars (per 1,000 people)
    "IS.VEH.ROAD.K1": "VEHICLES_PER_KM_ROAD", #Vehicles (per km of road)
    "AG.SRF.TOTL.K2": "AREA_KM2"
    }

    data = wbdata.get_dataframe(
        indicators,
        country="all",
        date=("1960", "2023"))
    
    socio_economic_data = data.reset_index()

    socio_economic_data.to_csv("../data/df3_socio_economic.csv", index=False)

    print("Download completed.")

elif download_socioeconomic in ["n","no"]:
    print("Download cancelled.")
else:
    print("Invalid option. Please enter y or n.")


#%%Merging socio-economic data with co2 emissions data

socio_economic_data = pd.read_csv("../data/df3_socio_economic.csv")

print("Merging socio-economic data with CO2 emissions data...")

data_final = co2_final.merge(
    socio_economic_data,
    on=['country', 'date'],
    how='left'
)

#%%
data_final.to_csv("../data/df4_merge_co2_socioeconomic.csv", index=False)
print("Merging completed. The final data is saved as df4_merge_co2_socioeconomic.csv")

# ========================================================================================================
# Cleaning and exploration
# ========================================================================================================

#%%
print("Beginning cleaning and exploration...")
# Checking for missing data
print("""
========================================================================================================
Countries with most missing values
========================================================================================================
""")
missing_data=data_final.groupby('country').apply(lambda x: x.isna().sum())
total_na_countries = missing_data.sum(axis=1).sort_values(ascending=False)
print(total_na_countries.head(20))

drop_country=input("Do you want to drop the n top countries with most missing values? (y/n): ")

if drop_country in ["y","yes"]:
    n = int(input("Enter the number of top countries to drop: "))
    countries_to_drop = total_na_countries.head(n).index.tolist()
    data_final = data_final[~data_final['country'].isin(countries_to_drop)]
    print(f"Dropped top {n} countries with most missing values.")
elif drop_country in ["n","no"]:
    print("No countries were dropped.")
else:
    print("Invalid option. Please enter y or n.")

print("""
========================================================================================================
Variables with most missing values
========================================================================================================
""")
missing_data=data_final.groupby('country').apply(lambda x: x.isna().sum())
total_na_vars = missing_data.sum(axis=0).sort_values(ascending=False)
print(total_na_vars.head(20))

drop_variable=input("Do you want to drop the n top variables with most missing values? (y/n): ")
if drop_variable in ["y","yes"]:
    n = int(input("Enter the number of top variables to drop: "))
    variables_to_drop = total_na_vars.head(n).index.tolist()
    data_final = data_final.drop(columns=variables_to_drop)
    print(f"Dropped top {n} variables with most missing values.")
elif drop_variable in ["n","no"]:
    print("No variables were dropped.")
else:
    print("Invalid option. Please enter y or n.")


#%%


print("""
========================================================================================================
Final countries and variables with most missing values
========================================================================================================
""")
#Getting the final NAs
missing_data = data_final.groupby('country').apply(lambda x: x.isna().sum())
total_na_vars = missing_data.sum(axis=0).sort_values(ascending=False)
total_na_countries = missing_data.sum(axis=1).sort_values(ascending=False)
total_na_dataset = data_final.isna().sum().sum()

n_obs = data_final.shape[0]
n_vars = data_final.shape[1]
total_values = n_obs * n_vars

# Saving
with open("../outputs/missing_data_summary.md", "w") as f:
    # Top 20 features
    f.write("## Features with most NAs\n\n")
    f.write(total_na_vars.head(20).to_markdown())
    # Top 20 countries
    f.write("\n\n## Countries with most NAs\n\n")
    f.write(total_na_countries.head(20).to_markdown())
    # Total missing values
    f.write("\n\n## Total Missing values in the dataset:\n\n")
    f.write(str(total_na_dataset))
    # Relation missing / total values
    f.write("\n\n## Relation missing values / total values\n\n")
    f.write(f"{total_na_dataset} / {total_values}\n\n")
    f.write(f"{(total_na_dataset/total_values)*100:.2f}%\n")

print("-------------------------------------------------------------------------------------------------")
print("Final Missing Values:")
print("-------------------------------------------------------------------------------------------------")
print(total_na_vars.head(20)) 
print(total_na_countries.head(20))
print(f"Total Missing values in the dataset: {total_na_dataset}")
print(f"Relation missing values / total values: {(total_na_dataset/total_values)*100:.2f}%")

#%%
print("""
========================================================================================================
Creating the data summary
========================================================================================================
""")


total_na_dataset = data_final.isna().sum().sum()
n_countries = data_final['country'].nunique()
start_year = data_final['date'].min()
end_year = data_final['date'].max()

summary_dim = {
    "Rows": n_obs,
    "Variables": n_vars,
    "Countries": n_countries,
    "Start year": start_year,
    "End year": end_year,
    "Total values": n_obs * n_vars,
    "Missing values": total_na_dataset
}

summary_dim_df = (
    pd.DataFrame.from_dict(summary_dim, orient='index', columns=['Value'])
    .rename_axis("Characteristic")
    .reset_index()
)

summary_dim_df.to_markdown("../outputs/r1_summary_dimension.md", index=False)


#%%
world = (
    data_final
    .query("country == 'World'")
    .sort_values("date")
    .copy())
world['date'] = world['date'].astype(int)


#%%

variables = [
    'CO2',
    'CO2_INCLUDING_LUC',
    'COAL_CO2',
    'OIL_CO2',
    'OTHER_INDUSTRY_CO2', 
    'CEMENT_CO2',
    'FLARING_CO2',
    'GAS_CO2'
]

plt.figure(figsize=(10, 6))

for var in variables:
    plt.plot(world['date'], world[var], label=var)

plt.xlabel("Year")
plt.ylabel("Emissions C02 (Million Tonnes)")
plt.title("Global CO2 emissions by source")
plt.legend(fontsize=8, loc='upper left')
plt.tight_layout()
plt.savefig("../images/fig1_global_co2.png", dpi=300)
plt.close()


#%%
data_2023 = data_final[
    (data_final['date'] == 2023) &
    (data_final['country'] != 'World') ]

top_countries_co2 = data_2023.groupby('country')['CO2'].sum().sort_values(ascending=False).head(10)
top_data = data_2023[data_2023['country'].isin(top_countries_co2.index)]

#%%

fig, axes = plt.subplots(1, 2, figsize=(12, 5))

ax = axes[0]

ax.scatter(
    data_2023['POPULATION'],
    data_2023['CO2'],
    alpha=0.6,
    color="green",
    label="Other countries"
)

ax.scatter(
    top_data['POPULATION'],
    top_data['CO2'],
    color="red",
    label="Top 10 emitters"
)

for _, row in top_data.iterrows():
    ax.text(
        row['POPULATION'],
        row['CO2'],
        row['country'],
        fontsize=8
    )

ax.set_xlabel("Population")
ax.set_ylabel("CO2 emissions")
ax.set_title("Standard scale")


ax = axes[1]

ax.scatter(
    data_2023['POPULATION'],
    data_2023['CO2'],
    alpha=0.6,
    color="green",
    label="Other countries"
)

ax.scatter(
    top_data['POPULATION'],
    top_data['CO2'],
    color="red",
    label="Top 10 emitters"
)

for _, row in top_data.iterrows():
    ax.text(
        row['POPULATION'] * 1.1,
        row['CO2'] * 1.1,
        row['country'],
        fontsize=8
    )

ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlabel("Population (log scale)")
ax.set_ylabel("CO2 emissions (log scale)")
ax.set_title("Log–log scale")
ax.legend()

plt.savefig("../images/fig2_co2_population_2023.png", dpi=300)
plt.close()


#%%

fig, axes = plt.subplots(1, 2, figsize=(12, 5))

ax = axes[0]

ax.scatter(
    data_2023['GDP_2015_USD'],
    data_2023['CO2'],
    alpha=0.5,
    color="green",
    label="Other countries"
)

ax.scatter(
    top_data['GDP_2015_USD'],
    top_data['CO2'],
    color="red",
    label="Top 10 emitters"
)

for _, row in top_data.iterrows():
    ax.text(
        row['GDP_2015_USD'],
        row['CO2'],
        row['country'],
        fontsize=8
    )

ax.set_xlabel("GDP_2015_USD")
ax.set_ylabel("CO2 emissions")
ax.set_title("Standard scale")


ax = axes[1]

ax.scatter(
    data_2023['GDP_2015_USD'],
    data_2023['CO2'],
    alpha=0.5,
    color="green",
    label="Other countries"
)

ax.scatter(
    top_data['GDP_2015_USD'],
    top_data['CO2'],
    color="red",
    label="Top 10 emitters"
)

for _, row in top_data.iterrows():
    ax.text(
        row['GDP_2015_USD'] * 1.1,
        row['CO2'] * 1.1,
        row['country'],
        fontsize=8
    )

ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlabel("GDP_2015_USD (log scale)")
ax.set_ylabel("CO2 emissions (log scale)")
ax.set_title("Log–log scale")
ax.legend()

plt.savefig("../images/fig3_co2_GDP2015_2023.png", dpi=300)
plt.close()


#%%
countries_sector = top_data[[ 'country',
    'AGRICULTURE_2015_USD',
    'INDUSTRY_2015_USD',
    'SERVICES_2015_USD',
    'GDP_2015_USD'
]]

countries_sector['GDP_from_sectors'] = (
    countries_sector['AGRICULTURE_2015_USD'] +
    countries_sector['INDUSTRY_2015_USD'] +
    countries_sector['SERVICES_2015_USD']
)

countries_sector['sector_share_sum'] = (countries_sector['GDP_from_sectors']
) / top_data['GDP_2015_USD']

#%%
plot_data = (
    countries_sector
    .set_index('country')
    [['AGRICULTURE_2015_USD', 'INDUSTRY_2015_USD', 'SERVICES_2015_USD']]
)

plot_data = plot_data.loc[
    countries_sector
    .sort_values('GDP_2015_USD', ascending=False)['country']
]

fig, ax = plt.subplots(figsize=(10, 6))

ax.bar(
    plot_data.index,
    plot_data['AGRICULTURE_2015_USD'],
    label='Agriculture'
)

ax.bar(
    plot_data.index,
    plot_data['INDUSTRY_2015_USD'],
    bottom=plot_data['AGRICULTURE_2015_USD'],
    label='Industry'
)

ax.bar(
    plot_data.index,
    plot_data['SERVICES_2015_USD'],
    bottom=(
        plot_data['AGRICULTURE_2015_USD'] +
        plot_data['INDUSTRY_2015_USD']
    ),
    label='Services'
)

ax.plot(
    plot_data.index,
    countries_sector.set_index('country').loc[plot_data.index, 'GDP_2015_USD'],
    color='black',
    marker='o',
    linestyle='--',
    label='Total GDP'
)

ax.legend()


ax.set_ylabel("GDP by sector (2015 USD)")
ax.set_title("Top CO2 emitters: Sectoral composition of GDP")

plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig("../images/fig4_GDP_sectors_top_emitters2023.png", dpi=300)
plt.close()


#%%

fig, axes = plt.subplots(1, 2, figsize=(12, 5))

ax = axes[0]

ax.scatter(
    data_2023['AREA_KM2'],
    data_2023['CO2'],
    alpha=0.5,
    color="green",
    label="Other countries"
)

ax.scatter(
    top_data['AREA_KM2'],
    top_data['CO2'],
    color="red",
    label="Top 10 emitters"
)

for _, row in top_data.iterrows():
    ax.text(
        row['AREA_KM2'],
        row['CO2'],
        row['country'],
        fontsize=8
    )

ax.set_xlabel("AREA_KM2")
ax.set_ylabel("CO2 emissions")
ax.set_title("Standard scale")


ax = axes[1]

ax.scatter(
    data_2023['AREA_KM2'],
    data_2023['CO2'],
    alpha=0.5,
    color="green",
    label="Other countries"
)

ax.scatter(
    top_data['AREA_KM2'],
    top_data['CO2'],
    color="red",
    label="Top 10 emitters"
)

for _, row in top_data.iterrows():
    ax.text(
        row['AREA_KM2'] * 1.1,
        row['CO2'] * 1.1,
        row['country'],
        fontsize=8
    )

ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlabel("AREA_KM2 (log scale)")
ax.set_ylabel("CO2 emissions (log scale)")
ax.set_title("Log–log scale")
ax.legend()

plt.savefig("../images/fig5_co2_km2_2023.png", dpi=300)
plt.close()


#%%
print("""
========================================================================================================
Saving the cleaned final data
========================================================================================================
""")
# Saving the cleaned final data
data_final.to_csv("../data/df5_cleaned_co2_socioeconomic.csv", index=False)
#%%
print("Script 1 completed, task 1 solved.")