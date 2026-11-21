# importing pandas
from pathlib import Path

import pandas as pd

# Resolve paths relative to the repo root so the script works no matter
# which folder it's run from.
ROOT = Path(__file__).resolve().parent.parent

population = pd.read_csv(ROOT / 'population_data' / 'virginia_population_2020_2025.csv')

house_pricing = pd.read_csv(ROOT / 'Housing_Price_Data' / 'yearly_cleaned_zhvi.csv')

contract = pd.read_csv(ROOT / 'Contract_Data_Sets' / 'county_totals.csv')
contract = contract[contract["County"] != 'DISTRICT OF COLUMBIA']

# Give the county ID the same name in all three tables so they can be joined
population = population.rename(columns={'GEOID': 'FIPS'})
house_pricing = house_pricing.rename(columns={'CountyFIPS': 'FIPS'})

# --- Fix FIPS codes in the contract data ---------------------------------
# These independent cities were coded with their neighboring county's FIPS.
# Put them back on their own codes so they don't get merged into the county.
city_fips_fix = {
    'LYNCHBURG CITY': 51680,
    'PETERSBURG CITY': 51730,
    'FAIRFAX CITY': 51600,
    'RICHMOND CITY': 51760,
    'HARRISONBURG CITY': 51660,
    'WILLIAMSBURG CITY': 51830,
}
fix_mask = contract['County'].isin(city_fips_fix)
contract.loc[fix_mask, 'FIPS'] = contract.loc[fix_mask, 'County'].map(city_fips_fix)

# Two FIPS codes still have two rows each, and those rows should be added together:
#   - BEDFORD CITY merged into Bedford County in 2013, so it belongs to 51019
#   - RADFORD and RADFORD CITY are the same place (51750)
contract = contract.groupby('FIPS', as_index=False)[
    ['X2020', 'X2021', 'X2022', 'X2023', 'X2024', 'X2025']
].sum()

# --- Reshape to one row per county per year ------------------------------
# Housing is already long (FIPS, Year, value). Make the other two match.
population_long = population.melt(
    id_vars=['CTYNAME', 'FIPS'],
    var_name='Year',
    value_name='Population',
)
population_long['Year'] = population_long['Year'].str.replace('POPESTIMATE', '').astype(int)

contract_long = contract.melt(
    id_vars=['FIPS'],
    var_name='Year',
    value_name='Contract_Total',
)
contract_long['Year'] = contract_long['Year'].str.replace('X', '').astype(int)

# --- Merge on county + year ----------------------------------------------
# Population is the base table (all 133 VA counties/cities, 2020-2025).
df = population_long.merge(
    house_pricing[['FIPS', 'Year', 'Yearly_average_zhvi']],
    on=['FIPS', 'Year'],
    how='left',
    validate='one_to_one',
)
df = df.merge(contract_long, on=['FIPS', 'Year'], how='left', validate='one_to_one')

# 8 localities have no rows in the contract file; their Contract_Total is NaN.
# If "not in the file" means "no contracts", uncomment the next line:
# df['Contract_Total'] = df['Contract_Total'].fillna(0)

df = df.sort_values(['FIPS', 'Year']).reset_index(drop=True)

print(df.head(12))
print(df.shape)
print(df.isna().sum())

df.to_csv(ROOT / 'Combined_Files' / 'population_housing_contract.csv', index=False)
