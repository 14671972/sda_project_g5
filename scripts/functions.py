import json
import numpy as np
import datetime
import argparse
import subprocess
import sys
from pathlib import Path
from sklearn.metrics import r2_score
from scipy.stats import pearsonr, spearmanrho

def json_to_arrays(path: str, keys: list[str]):
    # Import data from json file
    with open(path, "r") as file:
        data = json.load(file)

    # Separate price_data into keys
    n = len(data)
    split_data = {}

    for key in keys:
        if key == 'date':
            array = np.zeros(n, dtype="datetime64[D]")
        else:
            array = np.zeros(n)

        for i, data_point in enumerate(data):
            array[i] = data_point[key]

        split_data[key] = array

    # Return dictionary of data from file with metric as key and array of values as value
    return tuple(split_data.values())

def r_squared(x, y):
    coefs = np.polyfit(x, y, 2)
    y_pred = np.polyval(coefs, x)
    R2 = r2_score(y, y_pred)

    return R2

def pearsonr_mod(x, y):
    return pearsonr(x, y).statistic

def spearmanrho_mod(x, y):
    return spearmanrho(x, y).statistic

def permutation_test(x, y, B, statistic, SEED = 202627):

    np.random.seed(SEED)

    x = np.array(x)
    y = np.array(y)

    #calc observed correlation
    corr_obs = statistic(x,y)

    #array for storing perm corr
    permutations_corr = np.zeros(B)

    #loop over B simulations
    for i in range(B):

        #shuffle y and keep x fixed
        shuffled_y = np.random.permutation(y)

        #calc r
        corr_perm = statistic(x, shuffled_y)

        permutations_corr[i] = corr_perm
    
    #compute p-value for two sided hypothesis
    p_val = ((1 + np.sum(np.abs(permutations_corr) >= abs(corr_obs))) / (B + 1))

    return p_val, permutations_corr

def parse_dates():
    # Read command-line arguments
    parser = argparse.ArgumentParser()
    parser.add_argument("--start-date", type=datetime.date.fromisoformat, required=True)
    parser.add_argument("--end-date", type=datetime.date.fromisoformat, required=True)
    args = parser.parse_args()
    if args.start_date > args.end_date:
        parser.error("Start date must not be after end date")
    return args.start_date, args.end_date


def retrieve_data(start_date, end_date):
    for script in ("get_weather.py", "get_prices.py"):
        subprocess.run([
            sys.executable, str(Path(__file__).resolve().with_name(script)),
            "--start-date", str(start_date),
            "--end-date", str(end_date)
        ], check=True)


def remove_missing_dates(dates_p, prices, dates_w, sunshine, max_temp, wind_speed):
    # Find dates with missing weather or price data
    missing_dates = []

    for i, date in enumerate(dates_w):

        if any(value is None or np.isnan(value)
               for value in (sunshine[i], max_temp[i], wind_speed[i])):

            missing_dates.append(date)


    for i, date in enumerate(dates_p):

        if prices[i] is None or np.isnan(prices[i]):
            if date not in missing_dates:
                missing_dates.append(date)


    # Include dates absent from either dataset
    for date in np.setxor1d(dates_p, dates_w):
        if date not in missing_dates:
            missing_dates.append(date)

    # Remove missing dates from price data
    price_mask = ~np.isin(dates_p, missing_dates)

    prices_v1 = prices[price_mask]


    # Remove missing dates from weather data
    weather_mask = ~np.isin(dates_w, missing_dates)

    dates_w = dates_w[weather_mask]
    sunshine = sunshine[weather_mask]
    max_temp = max_temp[weather_mask]
    wind_speed = wind_speed[weather_mask]


    # Ensure prices follow the same date order as weather data
    price_order = {date: i for i, date in enumerate(dates_p[price_mask])}
    prices_v1 = prices_v1[[price_order[date] for date in dates_w]] if len(dates_w) else prices_v1

    # Report missing dates
    print(f"Missing data for {len(missing_dates)} dates:")

    for date in missing_dates:
        print(date)

    return prices_v1, dates_w, sunshine, max_temp, wind_speed
