population_housing_contract <- read.csv("population_housing_contract.csv")
anyDuplicated(population_housing_contract$Yearly_average_zhvi)
anyDuplicated(population_housing_contract$Contract_Total)
population_housing_contract[!is.na(population_housing_contract$Contract_Total) & duplicated(population_housing_contract$Contract_Total),]
population_housing_contract[which(population_housing_contract$Contract_Total == 34229.03), ]
str(population_housing_contract)                           
population_housing_contract$Contract_Total <- as.numeric(gsub("[$,]", "", population_housing_contract$Contract_Total))
population_housing_contract[which(population_housing_contract$Contract_Total == 500), ]
population_housing_contract$Yearly_average_zhvi <- as.numeric(gsub("[$,]", "", population_housing_contract$Yearly_average_zhvi))
pop <- population_housing_contract$Population <- as.numeric(gsub("[$,]", "", population_housing_contract$Population))

virginia_housing_income_combined <-read.csv("Virginia_Housing_Income_Combined.csv")
str(virginia_housing_income_combined)

inflation_rate <- read.csv("inflation_rate.csv")
inflation_rate <- inflation_rate |> 
  mutate(Year = as.integer(Year))

VA_combined_inflation <- left_join(virginia_housing_income_combined, inflation_rate, by = "Year")

write.csv(VA_combined_inflation, "VA_combined_inflation.csv", row.names = FALSE)
