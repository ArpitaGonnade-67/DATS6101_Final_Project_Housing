import glob
import pandas as pd

folder = r"C:\Users\agfp0\Documents\6101ProjectData\unzipped_5_years"
# Contracts files only: the All_Assistance files lack the state column, and *.csv would also pick up this script's output
files = sorted(glob.glob(folder + r"\All_Contracts_PrimeTransactions_*.csv"))
print("Reading", len(files), "files")

cols = ["action_date", "primary_place_of_performance_state_code",
        "prime_award_transaction_place_of_performance_county_fips_code", "federal_action_obligation"]  # adjust


def read_va(f):
    d = pd.read_csv(f, usecols=cols, low_memory=False,
                    dtype={"prime_award_transaction_place_of_performance_county_fips_code": str})
    return d[d["primary_place_of_performance_state_code"] == "VA"]


df = pd.concat((read_va(f) for f in files), ignore_index=True)

print(df.head().to_string())
print("VA rows:", len(df))
print("VA rows missing county FIPS:", df["prime_award_transaction_place_of_performance_county_fips_code"].isna().sum())
print("action_date range:", df["action_date"].min(), "to", df["action_date"].max())

# Calendar year (each download file covers Jan 1 - Dec 31 of one year)
df["year"] = pd.to_datetime(df["action_date"]).dt.year

# Sum obligations by county and calendar year
agg = (
    df.groupby(["prime_award_transaction_place_of_performance_county_fips_code", "year"], as_index=False)
      .agg(summed_federal_action_obligations=("federal_action_obligation", "sum"),
           n_transactions=("federal_action_obligation", "size"))
      .rename(columns={"prime_award_transaction_place_of_performance_county_fips_code": "county_fips"})
      .sort_values(["year", "summed_federal_action_obligations"], ascending=[True, False])
)

print("\nCounty-year rows:", len(agg))
print("\nBy calendar year:")
print(agg.groupby("year").agg(counties=("county_fips", "nunique"),
                                     total_obligation=("summed_federal_action_obligations", "sum")).to_string())
print(agg.head(10).to_string(index=False))

# Fill in every VA county/independent city x year, with 0 where there were no contracts
pop = pd.read_csv(r"C:\Users\agfp0\OneDrive\Documents\GitHub\DATS6101_Final_Project_Housing\population_data\virginia_population_2020_2025.csv",
                  dtype={"GEOID": str})
all_fips = pop["GEOID"].str.zfill(5).unique()
years = range(df["year"].min(), df["year"].max() + 1)
grid = pd.MultiIndex.from_product([all_fips, years], names=["county_fips", "year"])

unmatched = set(agg["county_fips"]) - set(all_fips)
if unmatched:
    print("WARNING: contract FIPS not in population file (dropped):", sorted(unmatched))

full = (agg.set_index(["county_fips", "year"])
           .reindex(grid, fill_value=0)
           .reset_index()
           .sort_values(["county_fips", "year"]))

print("\nFull grid:", len(full), "rows (", len(all_fips), "places x", len(years), "years )")
print("Rows filled with 0:", (full["n_transactions"] == 0).sum())

full.to_csv(folder + r"\va_county_obligations_by_year.csv", index=False)