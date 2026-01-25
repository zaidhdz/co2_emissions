# Previous for Question 3

import pandas as pd
import requests
from deep_translator import GoogleTranslator

#%%
translator = GoogleTranslator(source="es", target="en")

def translate_country(name_es):
    try:
        return translator.translate(name_es)
    except Exception:
        return name_es

print("""
========================================================================================================
Starting Scraping...
========================================================================================================
""")


#%%
years = [2021, 2015, 2010, 2005]

for i in years:
    url = f"https://datosmacro.expansion.com/negocios/vehiculos-en-uso?anio={i}"
    
    response = requests.get(url)
    response.raise_for_status()
    
    tables = pd.read_html(response.text, decimal=',', thousands='.')
    car_df = tables[0]
    car_df["date"] = i
    car_df.to_csv(f"../data/motor_vehicles_{i}.csv", index=False)


print("""
========================================================================================================
Scraping Ending...
========================================================================================================
""")
#%%    

print("""
========================================================================================================
Starting merge and translation...
========================================================================================================
""")


list_vars = [
    "Países",
    "Vehículos / 1000 habitantes",
    "date"]

dfs = []

for i in years:
    motor_df = pd.read_csv(f"../data/motor_vehicles_{i}.csv")
    motor_df = motor_df[list_vars]

    # Rename    
    motor_df = motor_df.rename(columns={"Países": "pais"})
    motor_df = motor_df.rename(columns={"Vehículos / 1000 habitantes": "VEHICLES_PER_1K_PEOPLE"})
    # Clean "[+]"
    motor_df["pais"] = (
        motor_df["pais"]
        .str.replace(r"\s*\[\+\]", "", regex=True)
        .str.strip()
    )    

    dfs.append(motor_df)

motor_year = pd.concat(dfs, ignore_index=True)

#%%
country_names_spanish=motor_year['pais'].unique()

country_map = {
    c: translate_country(c)
    for c in country_names_spanish
}

motor_year["country"] = motor_year["pais"].map(country_map)


#%%
motor_year.to_csv("../data/motor_vehicles.csv", index=False)

print("""
========================================================================================================
Vehicles Data saved at "../data/motor_vehicles.csv"
========================================================================================================
""")
