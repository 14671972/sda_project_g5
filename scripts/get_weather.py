#!/usr/bin/env python3
"""Open-Meteo daily forecasts and archived 24-hour lead-time forecasts."""
import argparse
import bisect
import json
import math
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from statistics import mean
from urllib.parse import urlencode
from urllib.request import urlopen
from zoneinfo import ZoneInfo

LATITUDE = 52.1008  # De Bilt
LONGITUDE = 5.1774
MODEL = 'knmi_harmonie_arome_netherlands'
TZ = ZoneInfo('Europe/Amsterdam')
LIVE = 'https://api.open-meteo.com/v1/forecast'
HISTORY = 'https://previous-runs-api.open-meteo.com/v1/forecast'
OUT = Path(__file__).resolve().parent
VARIABLES = ('temperature_2m', 'wind_speed_10m', 'sunshine_duration')


def fetch(url, **params):
    query = dict(latitude=LATITUDE, longitude=LONGITUDE, models=MODEL,
                 timezone='GMT', wind_speed_unit='ms', **params)
    print(f'Requesting {url} ...', flush=True)
    try:
        with urlopen(url + '?' + urlencode(query), timeout=120) as response:
            return json.load(response)
    except Exception as exc:
        from urllib.error import HTTPError
        if isinstance(exc, HTTPError):
            raise RuntimeError(exc.read().decode()) from exc
        raise


def save(name, data):
    path = OUT / name
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(data, indent=4, allow_nan=False) + '\n')
    temp.replace(path)
    print(f'Saved {path}', flush=True)


def beaufort(speed):
    return bisect.bisect_right([0.3, 1.6, 3.4, 5.5, 8.0, 10.8, 13.9,
                                17.2, 20.8, 24.5, 28.5, 32.7], speed)


def daylight_seconds(day):
    # Approximate astronomical daylight using solar declination and -0.833° horizon.
    decl = math.radians(23.44) * math.sin(2 * math.pi * (284 + day.timetuple().tm_yday) / 365.2422)
    lat = math.radians(LATITUDE)
    cosine = (math.sin(math.radians(-0.833)) - math.sin(lat)*math.sin(decl)) / (math.cos(lat)*math.cos(decl))
    return 86400 * math.acos(max(-1, min(1, cosine))) / math.pi


def daily_records(data, start, end, historical):
    hourly = data['hourly']
    suffix = '_previous_day1' if historical else ''
    times = [datetime.fromisoformat(t).replace(tzinfo=timezone.utc) for t in hourly['time']]
    buckets = {}
    for i, t in enumerate(times):
        day = t.astimezone(TZ).date()
        sunshine_day = (t - timedelta(seconds=1)).astimezone(TZ).date()
        for field, target in [(VARIABLES[0], day), (VARIABLES[1], day), (VARIABLES[2], sunshine_day)]:
            if start <= target <= end:
                bucket = buckets.setdefault(target, {v: [] for v in VARIABLES})
                bucket[field].append(hourly[field + suffix][i])
    result = []
    missing = []
    day = start
    while day <= end:
        a = datetime.combine(day, datetime.min.time(), TZ).astimezone(timezone.utc)
        b = datetime.combine(day + timedelta(days=1), datetime.min.time(), TZ).astimezone(timezone.utc)
        expected = int((b-a).total_seconds()/3600)
        bucket = buckets.get(day, {})
        if any(len(bucket.get(v, [])) != expected or any(x is None or not math.isfinite(x) for x in bucket.get(v, [])) for v in VARIABLES):
            missing.append(day.isoformat())
        else:
            temp, wind, sun = (bucket[v] for v in VARIABLES)
            result.append(dict(issued_at=None if historical else datetime.now(TZ).isoformat(timespec='seconds'),
                date=day.isoformat(), sunshine=round(min(100, max(0, sum(sun)/daylight_seconds(day)*100))),
                temperature_min=round(min(temp), 1), temperature_max=round(max(temp), 1),
                wind_force=beaufort(mean(wind))))
        day += timedelta(days=1)
    if missing:
        print(f'WARNING: {len(missing)} incomplete days: {", ".join(missing)}', flush=True)
    return result


def forecast():
    day = datetime.now(TZ).date() + timedelta(days=1)
    data = fetch(LIVE, hourly=','.join(VARIABLES), forecast_days=3)
    records = daily_records(data, day, day, False)
    if not records:
        raise RuntimeError('Tomorrow forecast incomplete; existing file preserved.')
    save('forecast.json', records[0])


def history(start, end):
    days = (end - start).days + 1
    data = fetch(HISTORY, hourly=','.join(v+'_previous_day1' for v in VARIABLES),
                 start_date=(start-timedelta(days=1)).isoformat(), end_date=(end+timedelta(days=1)).isoformat())
    records = daily_records(data, start, end, True)
    if not records:
        raise RuntimeError('No complete historical forecasts; existing file preserved.')
    save('../data/raw/historical_weather_2025.json', records)
    print(f'{len(records)}/{days} complete days', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['forecast', 'history', 'all'], nargs='?', default='all')
    parser.add_argument('--days', type=int, default=None, help='Number of historical days (default: 365)')
    parser.add_argument('--start-date', type=date.fromisoformat, help='First forecast target date (YYYY-MM-DD)')
    parser.add_argument('--end-date', type=date.fromisoformat, help='Last forecast target date (YYYY-MM-DD)')
    args = parser.parse_args()
    yesterday = datetime.now(TZ).date() - timedelta(days=1)
    if args.days is not None and args.days < 1:
        parser.error('--days must be positive')
    if (args.start_date is None) != (args.end_date is None):
        parser.error('Provide both --start-date and --end-date')
    if args.start_date is not None and args.days is not None:
        parser.error('Use either --days or an explicit date range, not both')
    if args.mode == 'forecast' and any(v is not None for v in (args.days, args.start_date, args.end_date)):
        parser.error('Date range options apply to history or all mode')
    end = args.end_date or yesterday
    start = args.start_date or (end - timedelta(days=(args.days or 365)-1))
    if start > end:
        parser.error('Start date must not be after end date')
    if end > yesterday:
        parser.error('Historical end date must be yesterday or earlier')
    if args.mode in ('forecast', 'all'):
        forecast()
    if args.mode in ('history', 'all'):
        history(start, end)


if __name__ == '__main__':
    main()
