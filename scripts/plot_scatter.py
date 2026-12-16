import matplotlib.pyplot as plt
from functions import parse_dates
from stats import run_stats

start_date, end_date = parse_dates()

dates_p, dates_w, prices, prices_v1, sunshine, max_temp, wind_speed, permutations = run_stats(start_date, end_date)

# Create plots of weather data
fig1, ax1 = plt.subplots()
ax1.scatter(dates_w, sunshine)
plt.title(f"Daily hours of sunshine")
plt.xlabel("date")
plt.ylabel(u"sunshine (h)")
plt.savefig("../data/scatter_plots/sunshine.png")

fig2, ax2 = plt.subplots()
ax2.scatter(dates_w, max_temp)
plt.title(f"Daily maximum temperature")
plt.xlabel("date")
plt.ylabel(u"temperature (\N{DEGREE SIGN}C)")
plt.savefig("../data/scatter_plots/max_temp.png")

fig3, ax3 = plt.subplots()
ax3.scatter(dates_w, wind_speed)
plt.title(f"Daily average wind speed")
plt.xlabel("date")
plt.ylabel(u"wind speed (m/s)")
plt.savefig("../data/scatter_plots/wind_speed.png")

# Create plot of price data
fig1, ax1 = plt.subplots()
ax1.scatter(dates_p, prices)
plt.title(f"Electricity price")
plt.xlabel(u"date")
plt.ylabel(u"price (\N{euro sign}/MWh)")
plt.savefig("../data/scatter_plots/prices.png")

# Plot prices VS sunshine, temperature and wind
fig1, ax1 = plt.subplots()
ax1.scatter(sunshine, prices_v1)
plt.title(f"Daily hours of sunshine VS electricity price\n{f"(data from {start_date} to {end_date})"}")
plt.xlabel("sunshine (h)")
plt.ylabel(u"price (\N{euro sign}/MWh)")
plt.savefig("../data/scatter_plots/sunshineVSprice.png")

fig2, ax2 = plt.subplots()
ax2.scatter(max_temp, prices_v1)
plt.title(f"Daily maximum temperature VS electricity price\n{f"(data from {start_date} to {end_date})"}")
plt.xlabel(u"temperature (\N{DEGREE SIGN}C)")
plt.ylabel(u"price (\N{euro sign}/MWh)")
plt.savefig("../data/scatter_plots/max_tempVSprice.png")

fig3, ax3 = plt.subplots()
ax3.scatter(wind_speed, prices_v1)
plt.title(f"Daily average wind speed VS electricity price\n{f"(data from {start_date} to {end_date})"}")
plt.xlabel("wind speed (m/s)")
plt.ylabel(u"price (\N{euro sign}/MWh)")
plt.savefig("../data/scatter_plots/wind_speedVSprice.png")