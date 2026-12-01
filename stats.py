import numpy as np
import json
import matplotlib.pyplot as plt


# Import data from json file
with open("data/prices_2025.json", "r") as file:
    price_data = json.load(file)


# Separate data into dates and prices
n = len(price_data)
dates = np.zeros(n, dtype="datetime64[D]")
prices = np.zeros(n)

for i, data_point in enumerate(price_data):
    dates[i] = data_point["date"]
    prices[i] = data_point["price"]


# Plot all datapoints
plt.scatter(dates, prices)
plt.savefig("data/prices_2025.png")