import numpy as np
import datetime
import matplotlib.pyplot as plt
import csv

from functions import *

# Convert data from API's to arrays
dates_p, prices = json_to_arrays("../data/raw/prices_2025.json", ["date", "price"])
dates_p_2026, prices_2026 = json_to_arrays("../data/raw/prices_2026.json", ["date", "price"])
dates_w, sunshine, max_temp, wind_speed = json_to_arrays("../data/raw/historical_weather_2025.json", ["date", "sunshine", "temperature_max", "wind_speed"])
dates_w_2026, sunshine_2026, max_temp_2026, wind_speed_2026 = json_to_arrays("../data/raw/historical_weather_2026.json", ["date", "sunshine", "temperature_max", "wind_speed"])

# Find indices of missing dates in weather data
missing_dates = []

start_date = datetime.date(2025, 1, 1)
end_date = datetime.date(2025, 12, 31)
delta = datetime.timedelta(days=1)
while (start_date <= end_date):
    if start_date not in dates_w:
        missing_dates.append(np.where(dates_p == start_date))
    start_date += delta

# Temporary, hard coded indices of the missing dates
missing_dates = [218, 222, 309, 347, 348, 349, 350, 351]
missing_dates_2026 = [95, 96, 97]

# Option 1: remove dates that do not have weather data
prices_v1 = np.delete(prices, missing_dates)
prices_v1_2026 = np.delete(prices_2026, missing_dates_2026)
sunshine_2026 = np.delete(sunshine_2026, 327)
max_temp_2026 = np.delete(max_temp_2026, 327)
wind_speed_2026 = np.delete(wind_speed_2026, 327)

# COMPUTING CORRELATIONS

# CSV file to store results
headers = ["variable", "r", "p-value of r", "rho", "p-value of rho", "R2", "p-value of R2"]
with open('../data/processed/correlation_results.csv', 'w', newline = '') as csvfile:
    writer = csv.writer(csvfile, delimiter = ',')
    writer.writerow(headers)

# Set budget
B = 1000

weather_variables = [("max_temp", max_temp), ("sunshine", sunshine), ("wind_speed", wind_speed)]
permutations = {}

for variable_name, variable in weather_variables:

    # Linear correlation
    r = pearsonr_mod(variable, prices_v1)
    p_val_r, permutations_r = permutation_test(variable, prices_v1, B, pearsonr_mod)

    # Non-linear increasing correlation
    rho = spearmanrho_mod(variable, prices_v1)
    p_val_rho, permutations_rho = permutation_test(variable, prices_v1, B, spearmanrho_mod)

    # Quadratic correlation
    R2 = r_squared(variable, prices_v1)
    p_val_R2, permutations_R2 = permutation_test(variable, prices_v1, B, r_squared)

    # Store results in CSV file
    results = [variable_name, r, p_val_r, rho, p_val_rho, R2, p_val_R2]
    with open('../data/processed/correlation_results.csv', 'a', newline = '') as csvfile:
        writer = csv.writer(csvfile, delimiter = ',')
        writer.writerow(results)

    # Store permutations in list for plotting
    permutations[variable_name] = [permutations_r, permutations_rho, permutations_R2]