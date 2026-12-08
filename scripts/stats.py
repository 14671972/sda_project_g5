import numpy as np
import json
import matplotlib.pyplot as plt
import datetime


# Import data from json file
with open("data/prices_2025.json", "r") as file:
    price_data = json.load(file)

with open("historical_weather_2025.json", "r") as file:
    weather_data = json.load(file)


# Separate price_data into dates and prices
n = len(price_data)
dates_p = np.zeros(n, dtype="datetime64[D]")
prices = np.zeros(n)

for i, data_point in enumerate(price_data):
    dates_p[i] = data_point["date"]
    prices[i] = data_point["price"]

# Separate weather_data into dates and weather features
n = len(weather_data)
dates_w = np.zeros(n, dtype="datetime64[D]")
sunshine = np.zeros(n)
max_temp = np.zeros(n)
wind_force = np.zeros(n)

for i, data_point in enumerate(weather_data):
    dates_w[i] = data_point["date"]
    sunshine[i] = data_point["sunshine"]
    max_temp[i] = data_point["temperature_max"]
    wind_force[i] = data_point["wind_force"]

# Create plots of weather data
fig1, ax1 = plt.subplots()
ax1.scatter(dates_w, sunshine)
plt.savefig("../data/raw/sunshine_2025.png")

fig2, ax2 = plt.subplots()
ax2.scatter(dates_w, max_temp)
plt.savefig("../data/raw/max_temp_2025.png")

fig3, ax3 = plt.subplots()
ax3.scatter(dates_w, wind_force)
plt.savefig("../data/raw/wind_force_2025.png")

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

# Plot prices vs temperature and sunshine
fig1, ax1 = plt.subplots()
ax1.scatter(sunshine, prices_v1)
plt.savefig("../data/processed/sunshineVSprice_2025.png")

fig2, ax2 = plt.subplots()
ax2.scatter(max_temp, prices_v1)
plt.savefig("../data/processed/max_tempVSprice_2025.png")

fig3, ax3 = plt.subplots()
ax3.scatter(wind_force, prices_v1)
plt.savefig("../data/processed/wind_forceVSprice_2025.png")