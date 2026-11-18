install.packages("tidyr")
library(tidyr)
library(dplyr)
install.packages("readr")
library(readr)
zhvi <- read.csv("county_zhvi_file.csv", colClasses = c(CountyFIPS = "character"))
zhvi_longer <- zhvi |> 
  pivot_longer(
    cols = X2020.01.31:X2025.12.31,
    names_to = "Date",
    values_to = "Zhvi Value"
  ) |> 
  filter(StateName == "VA")
zhvi_longer_clean <- zhvi_longer |> 
  select(RegionName, StateName, CountyFIPS, Date, `Zhvi Value`)
