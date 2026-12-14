import numpy as np
import matplotlib.pyplot as plt
import csv

from functions import *

def run_stats(start_date, end_date):
    retrieve_data(start_date, end_date)

    # Convert data from API's to arrays
    dates_p, prices = json_to_arrays("../data/raw/prices.json", ["date", "price"])
    dates_w, sunshine, max_temp, wind_speed = json_to_arrays("../data/raw/weather.json", ["date", "sunshine", "temperature_max", "wind_speed"])

    # Remove dates with missing weather or price data
    prices_v1, dates_w, sunshine, max_temp, wind_speed = remove_missing_dates(
        dates_p, prices, dates_w, sunshine, max_temp, wind_speed
    )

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

    return dates_p, dates_w, prices, prices_v1, sunshine, max_temp, wind_speed, permutations


if __name__ == "__main__":
    run_stats(*parse_dates())
