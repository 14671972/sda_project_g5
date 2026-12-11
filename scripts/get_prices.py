import requests
import json
import datetime


# Get day-ahead energy prices from API
def get_prices(start_date: str, end_date: str) -> list:

    url = f"https://api.energy-charts.info/v2/price?bzn=NL&start={start_date}&end={end_date}"
    result = requests.get(url)

    # Check if request was successfull
    if result.status_code != 200:
        raise Exception(f"{result.status_code}: {result.content}")

    json_result = json.loads(result.content)
    raw_data = json_result["data"]

    # Create dictionary with price for each time stamp
    prices = {}
    for item in raw_data:
        raw_timestamp = item["timestamp"]
        format = "%Y-%m-%dT%H:%M:%S%z"
        timestamp = datetime.datetime.strptime(raw_timestamp, format)
        prices[timestamp] = item["values"]["day_ahead_price"]
    return prices


# Compute the average price per day
def daily_avg_price(prices: dict) -> list[dict]:
    avg_prices = []

    date_i = list(prices)[0].date()
    sum_prices = 0
    counter = 0

    # Loop over all datapoints
    for date in prices:
        # Skip data point if there is no price data available
        if prices[date] is None:
                        continue
        # Sum the prices of all datapoints on one day and count datapoints
        if date.date() == date_i:
            sum_prices += prices[date]
            counter += 1

        else:
            # Calculate average price for previous date_i
            avg_price = sum_prices / counter
            avg_prices.append({"date": f"{date_i}", "price": avg_price})
            # Reset variables
            date_i = date.date()
            sum_prices = prices[date]
            counter = 1

    # Calculate average price for last date
    avg_price = sum_prices / counter
    avg_prices.append({"date": f"{date_i}", "price": avg_price})

    return avg_prices


# Get prices from 2025 and store in json file
start_date = "2025-01-01"
end_date = "2025-12-31"

prices_2025 = get_prices(start_date, end_date)
avg_prices_2025 = daily_avg_price(prices_2025)

with open("../data/raw/prices_2025.json", "w") as f:
    json.dump(avg_prices_2025, f)

# Get prices from 2026 and store in json file
start_date = "2026-01-01"
end_date = "2026-12-10"

prices_2026 = get_prices(start_date, end_date)
avg_prices_2026 = daily_avg_price(prices_2026)

with open("../data/raw/prices_2026.json", "w") as f:
    json.dump(avg_prices_2026, f)