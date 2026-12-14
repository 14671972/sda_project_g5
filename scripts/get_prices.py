import requests
import json
import datetime
import argparse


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

    if not prices:
        return avg_prices

    date_i = list(prices)[0].date()
    sum_prices = 0
    counter = 0

    # Loop over all datapoints
    for date in prices:

        # Sum the prices of all datapoints on one day and count datapoints
        if date.date() == date_i:
            if sum_prices is None or prices[date] is None:
                sum_prices = None
            else:
                sum_prices += prices[date]
            counter += 1

        else:
            # Calculate average price for previous date_i
            avg_price = sum_prices / counter if sum_prices is not None else None
            avg_prices.append({"date": f"{date_i}", "price": avg_price})
            # Reset variables
            date_i = date.date()
            sum_prices = prices[date]
            counter = 1

    # Calculate average price for last date
    avg_price = sum_prices / counter if sum_prices is not None else None
    avg_prices.append({"date": f"{date_i}", "price": avg_price})

    return avg_prices


# Read command-line arguments
parser = argparse.ArgumentParser()
parser.add_argument("--start-date", default="2025-01-01")
parser.add_argument("--end-date", default="2025-12-31")
args = parser.parse_args()

# Get prices for the requested date range and store in json file
start_date = args.start_date
end_date = args.end_date

prices_2025 = get_prices(start_date, end_date)
avg_prices_2025 = daily_avg_price(prices_2025)

# Index available prices by date
prices_by_date = {day["date"]: day for day in avg_prices_2025}

historical_prices = []


# Include all requested dates, even if data is missing
day = datetime.date.fromisoformat(start_date)

while day <= datetime.date.fromisoformat(end_date):

    date = str(day)

    if date in prices_by_date and prices_by_date[date]["price"] is not None:
        historical_prices.append(prices_by_date[date])
    else:
        print(f"WARNING: Missing price data for {date}")

        historical_prices.append({
            "date": date,
            "price": None
        })

    day += datetime.timedelta(days=1)


# Save historical prices
with open("../data/raw/prices.json", "w") as f:
    json.dump(historical_prices, f, indent=4, allow_nan=False)
