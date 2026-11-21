# Read the dataset
data <- read.csv("/Users/arpitagonnade/Arpita_study_materials/Data_science/DS_project/dataset/County_zhvi_uc_sfrcondo_tier_0.33_0.67_sm_sa_month.csv")
data

# Filter records for Virginia
virginia_data <- data[data$State == "VA", ]

# Check number of rows
nrow(virginia_data)

# Save filtered dataset
write.csv(virginia_data, "/Users/arpitagonnade/Arpita_study_materials/Data_science/DS_project/dataset/virginia_data.csv", row.names = FALSE)