import matplotlib.pyplot as plt

from stats import dates_p, dates_w, prices, prices_v1, sunshine, max_temp, wind_speed, permutations

# Create plots of weather data
fig1, ax1 = plt.subplots()
ax1.scatter(dates_w, sunshine)
plt.savefig("../data/raw/sunshine_2025.png")

fig2, ax2 = plt.subplots()
ax2.scatter(dates_w, max_temp)
plt.savefig("../data/raw/max_temp_2025.png")

fig3, ax3 = plt.subplots()
ax3.scatter(dates_w, wind_speed)
plt.savefig("../data/raw/wind_speed_2025.png")

# Plot prices VS sunshine, temperature and wind
fig1, ax1 = plt.subplots()
ax1.scatter(sunshine, prices_v1)
plt.title("Daily seconds of sunshine VS electricity price")
plt.xlabel("sunshine (s)")
plt.ylabel(u"price (\N{euro sign})")
plt.savefig("../data/processed/sunshineVSprice_2025.png")

fig2, ax2 = plt.subplots()
ax2.scatter(max_temp, prices_v1)
plt.title("Daily maximum temperature VS electricity price")
plt.xlabel(u"temperature (\N{DEGREE SIGN}C)")
plt.ylabel(u"price (\N{euro sign})")
plt.savefig("../data/processed/max_tempVSprice_2025.png")

fig3, ax3 = plt.subplots()
ax3.scatter(wind_speed, prices_v1)
plt.title("Daily average wind speed VS electricity price")
plt.xlabel("wind speed (m/s)")
plt.ylabel(u"price (\N{euro sign})")
plt.savefig("../data/processed/wind_speedVSprice_2025.png")