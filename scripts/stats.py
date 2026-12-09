import numpy as np
import datetime
import matplotlib.pyplot as plt

from functions import *

# Convert data from API's to arrays
dates_p, prices = json_to_arrays("../data/raw/prices_2025.json", ["date", "price"])
dates_w, sunshine, max_temp, wind_speed = json_to_arrays("../data/raw/historical_weather_2025.json", ["date", "sunshine", "temperature_max", "wind_speed"])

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
missing_dates = [216, 218, 308]

# Option 1: remove dates that do not have weather data
prices_v1 = np.delete(prices, missing_dates)