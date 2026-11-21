
import pandas as pd

url = (
    "https://www2.census.gov/programs-surveys/popest/"
    "datasets/2020-2025/counties/totals/co-est2025-alldata.csv"
)

df = pd.read_csv(url, encoding="latin-1")

# Virginia county-level records
va = df[(df["STATE"] == 51) & (df["SUMLEV"] == 50)].copy()

# Keep county names, FIPS, and yearly population
years = range(2020, 2026)
pop_cols = [f"POPESTIMATE{year}" for year in years]

va["GEOID"] = (
    va["STATE"].astype(str).str.zfill(2)
    + va["COUNTY"].astype(str).str.zfill(3)
)

va = va[["CTYNAME", "GEOID"] + pop_cols]

va.to_csv("virginia_population_2020_2025.csv", index=False)
