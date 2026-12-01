import requests
import json
import datetime

# Get day-ahead energy prices from API
def get_prices(start_date: str, end_date: str) -> list:
    # TODO: Add check for formatting
    url = f"https://api.energy-charts.info/v2/price?bzn=NL&start={start_date}&end={end_date}"
    result = requests.get(url)
    json_result = json.loads(result.content) #TODO: add check for successful request
    raw_data = json_result["data"]
    # Create dictionary with price for each time stamp
    prices = {}
    for item in raw_data:
        raw_timestamp = item["timestamp"] # Slicing needed to remove colon from time zone?
        format = "%Y-%m-%dT%H:%M:%S%z"
        timestamp = datetime.datetime.strptime(raw_timestamp, format)
        prices[timestamp] = item["values"]["day_ahead_price"]
    return prices


# # Compute the average price per day
def daily_avg_price(prices: dict):
    avg_prices = {}

    date_i = list(prices)[0].date()
    sum_prices = 0
    counter = 0

    for date in prices:
        if date.date() == date_i:
            sum_prices += prices[date]
            counter += 1

        else:
            avg_prices[date_i] = sum_prices / counter
            date_i = date.date()
            sum_prices = prices[date]
            counter = 1

    return avg_prices