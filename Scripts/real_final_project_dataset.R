#combining inflation rate column and adding real value columns

first_data  <- read.csv("/Users/mennayohannes/final_project_dataset.csv")
second_data <- read.csv("/Users/mennayohannes/VA_combined_inflation.csv")

infl <- unique(second_data[, c("Year", "Inflation_rate")])
infl$Inflation_rate <- as.numeric(infl$Inflation_rate)
infl <- infl[order(infl$Year), ]

infl$cpi_index <- cumprod(c(1, 1 + infl$Inflation_rate[-1] / 100))

final_data <- merge(first_data, infl[, c("Year", "Inflation_rate")], by = "Year", all.x = TRUE)
final_data <- final_data[order(final_data$FIPS, final_data$Year), ]

cpi <- infl$cpi_index[match(final_data$Year, infl$Year)]

final_data$real_zhvi                <- final_data$Yearly_average_zhvi / cpi
final_data$real_contract_total      <- final_data$Contract_Total / cpi
final_data$contract_per_capita      <- final_data$Contract_Total / final_data$Population
final_data$real_contract_per_capita <- final_data$real_contract_total / final_data$Population


final_data <- final_data[, c("FIPS", "Year", "older_pop_pct", "CTYNAME", "Population",
                             "Yearly_average_zhvi", "Contract_Total", "hous_income",
                             "Inflation_rate", "real_zhvi", "real_contract_total",
                             "contract_per_capita", "real_contract_per_capita")]
rownames(final_data) <- NULL

write.csv(final_data,"real_final_project_dataset.csv", row.names = FALSE)
