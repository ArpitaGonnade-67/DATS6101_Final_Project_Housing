data_age <- read.csv("Combined_Files/Virginia_Housing_Income_Combined.csv")

current_combined <- read.csv("population_data/virginia_older_pop_pct_20261125.csv")

merged <- merge(
  current_combined,
  data_age,
  by.x = c("FIPS", "year"),
  by.y = c("FIPS", "Year"),
  all.x = TRUE
)

write.csv(merged, "Combined_Files/combined_file_20261201.csv", row.names = FALSE)