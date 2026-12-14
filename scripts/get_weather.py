import requests
import json
import datetime
import argparse
from zoneinfo import ZoneInfo


# Get historical weather forecasts from API
def get_weather(start_date: str, end_date: str) -> list[dict]:

    url = "https://previous-runs-api.open-meteo.com/v1/forecast"
    suffix = "_previous_day1"

    params = {
        "latitude": 52.1008,
        "longitude": 5.1774,
        "models": "knmi_harmonie_arome_europe",
        "start_date": start_date,
        "end_date": end_date,
        "timezone": "GMT",
        "wind_speed_unit": "ms",
        "hourly": (
            f"temperature_2m{suffix},"
            f"wind_speed_10m{suffix},"
            f"sunshine_duration{suffix}"
        )
    }

    result = requests.get(url, params=params, timeout=120)
    result.raise_for_status()

    return daily_weather(result.json()["hourly"], suffix)


# Compute daily statistics from hourly forecasts
def daily_weather(raw_data: dict, suffix: str) -> list[dict]:

    timezone = ZoneInfo("Europe/Amsterdam")
    days = {}

    # Group hourly forecasts by date
    for i, time in enumerate(raw_data["time"]):

        timestamp = datetime.datetime.fromisoformat(time)
        timestamp = timestamp.replace(tzinfo=datetime.timezone.utc)

        day = timestamp.astimezone(timezone).date()

        # Sunshine describes the preceding hour
        sunshine_day = (
            timestamp - datetime.timedelta(seconds=1)
        ).astimezone(timezone).date()

        for date in (day, sunshine_day):
            if date not in days:
                days[date] = {
                    "temperature": [],
                    "wind_speed": [],
                    "sunshine": []
                }

        days[day]["temperature"].append(
            raw_data[f"temperature_2m{suffix}"][i]
        )

        days[day]["wind_speed"].append(
            raw_data[f"wind_speed_10m{suffix}"][i]
        )

        days[sunshine_day]["sunshine"].append(
            raw_data[f"sunshine_duration{suffix}"][i]
        )

    weather = []

    # Calculate daily weather statistics
    for day in sorted(days):

        temperature = days[day]["temperature"]
        wind = days[day]["wind_speed"]
        sunshine = days[day]["sunshine"]

        # Account for daylight saving time
        start = datetime.datetime.combine(
            day, datetime.time.min, timezone
        )

        end = start + datetime.timedelta(days=1)

        hours = int((
            end.astimezone(datetime.timezone.utc)
            - start.astimezone(datetime.timezone.utc)
        ).total_seconds() / 3600)

        # Skip incomplete days
        if any(len(values) != hours or None in values
               for values in (temperature, wind, sunshine)):
            continue

        weather.append({
            "date": str(day),
            "temperature_min": round(min(temperature), 1),
            "temperature_max": round(max(temperature), 1),
            "wind_speed": round(sum(wind) / len(wind), 1),
            "sunshine": round(sum(sunshine) / 3600, 2)
        })

    return weather


# Read command-line arguments
parser = argparse.ArgumentParser()

parser.add_argument("--start-date", type=datetime.date.fromisoformat)
parser.add_argument("--end-date", type=datetime.date.fromisoformat)
parser.add_argument("--days", type=int)

args = parser.parse_args()


# Determine historical date range
now = datetime.datetime.now(ZoneInfo("Europe/Amsterdam"))
yesterday = now.date() - datetime.timedelta(days=1)

end_date = args.end_date or yesterday
start_date = args.start_date or (
    end_date - datetime.timedelta(days=(args.days or 365) - 1)
)


# Validate date range
if args.days is not None and (args.days < 1 or args.start_date is not None):
    parser.error("Use positive --days without --start-date")

if start_date > end_date or end_date > yesterday:
    parser.error("Invalid historical date range")

weather = get_weather(
    str(start_date - datetime.timedelta(days=1)),
    str(end_date + datetime.timedelta(days=1))
)


# Index available weather data by date
weather_by_date = {day["date"]: day for day in weather}

historical_weather = []


# Include all requested dates, even if data is missing
day = start_date

while day <= end_date:

    date = str(day)

    if date in weather_by_date:
        historical_weather.append(weather_by_date[date])
    else:
        print(f"WARNING: Missing weather data for {date}")

        historical_weather.append({
            "date": date,
            "temperature_min": None,
            "temperature_max": None,
            "wind_speed": None,
            "sunshine": None
        })

    day += datetime.timedelta(days=1)


# Save historical forecasts
with open("../data/raw/weather.json", "w") as f:
    json.dump(historical_weather, f, indent=4, allow_nan=False)