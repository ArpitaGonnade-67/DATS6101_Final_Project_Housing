# importing pandas
from pathlib import Path

import pandas as pd

# Resolve paths relative to the repo root so the script works no matter
# which folder it's run from.
ROOT = Path(__file__).resolve().parent.parent

population = pd.read_csv(ROOT / 'population_data' / 'virginia_population_2020_2025.csv')

house_pricing = pd.read_csv(ROOT / 'Housing_Price_Data' / 'yearly_cleaned_zhvi.csv')

contract = pd.read_csv(ROOT / 'Contract_Data_Sets' / 'va_county_obligations_by_year_20261121.csv')
#contract = contract[contract["County"] != 'DISTRICT OF COLUMBIA']

# Give the county ID the same name in all three tables so they can be joined
population = population.rename(columns={'GEOID': 'FIPS'})
house_pricing = house_pricing.rename(columns={'CountyFIPS': 'FIPS'})
# The new contract file is already long (one row per FIPS per year), keyed on
# the real place-of-performance FIPS, and zero-filled for all 133 localities,
# so it only needs its columns renamed.
contract_long = contract.rename(columns={
    'county_fips': 'FIPS',
    'year': 'Year',
    'summed_federal_action_obligations': 'Contract_Total',
    'n_transactions': 'Contract_Count',
})

# --- Reshape to one row per county per year ------------------------------
# Housing and contracts are already long (FIPS, Year, value). Make population match.
population_long = population.melt(
    id_vars=['CTYNAME', 'FIPS'],
    var_name='Year',
    value_name='Population',
)
population_long['Year'] = population_long['Year'].str.replace('POPESTIMATE', '').astype(int)

# --- Merge on county + year ----------------------------------------------
# Population is the base table (all 133 VA counties/cities, 2020-2025).
df = population_long.merge(
    house_pricing[['FIPS', 'Year', 'Yearly_average_zhvi']],
    on=['FIPS', 'Year'],
    how='left',
    validate='one_to_one',
)
df = df.merge(contract_long, on=['FIPS', 'Year'], how='left', validate='one_to_one')

df= df.drop(columns=["Contract_Count"])

df = df.sort_values(['FIPS', 'Year']).reset_index(drop=True)

print(df.head(12))
print(df.shape)
print(df.isna().sum())

df.to_csv(ROOT / 'Combined_Files' / 'population_housing_contract_20261121.csv', index=False)
