import json
import csv
import numpy as np
from scipy.stats import t, f

"""Run this first:
python get_prices.py --start-date 2025-01-01 --end-date 2025-12-31
python get_weather.py --start-date 2025-01-01 --end-date 2025-12-31"""

# FUNCTIONS
# Import data 
def json_to_arrays(path, keys):
    with open(path, "r") as file:
        data = json.load(file)

    arrays = []
    for key in keys:
        values = []
        for data_point in data:
            value = data_point[key]
            # Missing values are stored as null in the json file, use NaN instead
            if value is None and key != "date":
                value = np.nan
            values.append(value)
        arrays.append(np.array(values))

    return arrays


# Keep only the days with price and weather
def align_by_date(dates_p, prices, dates_w, weather_variables):
    keep_p = []
    keep_w = []

    for i in range(len(dates_p)):
        for j in range(len(dates_w)):
            if dates_p[i] == dates_w[j]:

                # Check if the price or one of the weather values is missing
                missing = np.isnan(prices[i])
                for variable in weather_variables:
                    if np.isnan(variable[j]):
                        missing = True

                if not missing:
                    keep_p.append(i)
                    keep_w.append(j)

    aligned_weather = []
    for variable in weather_variables:
        aligned_weather.append(variable[keep_w])

    return dates_p[keep_p], prices[keep_p], aligned_weather


# Put a column of the constant
def design_matrix(columns):
    n = len(columns[0])
    X = np.ones((n, 1))

    for column in columns:
        X = np.column_stack((X, column))

    return X


# Ordinary least squares
def ols_fit(X, y):
    n = X.shape[0]
    k = X.shape[1]

    # beta = (X'X)^-1 X'y
    XtX_inv = np.linalg.inv(X.T @ X)
    beta = XtX_inv @ X.T @ y

    fitted = X @ beta
    residuals = y - fitted

    SSR = np.sum(residuals ** 2)            # unexplained variation
    SST = np.sum((y - np.mean(y)) ** 2)     # total var
    R2 = 1 - SSR / SST

    # Standard errors, t-statistics and p-values of each coefficient
    sigma2 = SSR / (n - k)
    se = np.sqrt(np.diag(sigma2 * XtX_inv))
    t_stat = beta / se
    p_val = 2 * t.sf(np.abs(t_stat), n - k)

    fit = {"beta": beta, "se": se, "t": t_stat, "p": p_val,
           "fitted": fitted, "residuals": residuals,
           "SSR": SSR, "SST": SST, "R2": R2, "n": n, "k": k}

    return fit


# F-test
def f_test(fit_restricted, fit_full):
    q = fit_full["k"] - fit_restricted["k"]     # number of coefficients
    df_resid = fit_full["n"] - fit_full["k"]

    F = ((fit_restricted["SSR"] - fit_full["SSR"]) / q) / (fit_full["SSR"] / df_resid)
    p_val = f.sf(F, q, df_resid)

    return F, p_val, q, df_resid

# Autocorrelation of the residuals for lags 1 ... nlags
def acf(residuals, nlags):
    e = residuals - np.mean(residuals)
    autocorr = np.zeros(nlags)

    for lag in range(1, nlags + 1):
        autocorr[lag - 1] = np.sum(e[lag:] * e[:-lag]) / np.sum(e ** 2)

    return autocorr


# Print a table of coefficients
def print_model(name, fit, variable_names):
    print(f"\n=== {name} ===   R2 = {fit['R2']:.3f}")
    print(f"{'variable':<12}{'beta':>10}{'se':>10}{'t':>9}{'p':>11}")
    for i in range(len(variable_names)):
        print(f"{variable_names[i]:<12}{fit['beta'][i]:>10.3f}{fit['se'][i]:>10.3f}"
              f"{fit['t'][i]:>9.2f}{fit['p'][i]:>11.2e}")


# ---------------------------------------------------------------
# LOAD DATA
# ---------------------------------------------------------------

keys_weather = ["date", "sunshine", "temperature_max", "wind_speed"]

dates_p, prices = json_to_arrays("../data/raw/prices.json", ["date", "price"])
dates_w, sunshine, max_temp, wind_speed = json_to_arrays("../data/raw/weather.json", keys_weather)
dates, Y_2025, weather = align_by_date(dates_p, prices, dates_w, [sunshine, max_temp, wind_speed])
sunshine, max_temp, wind_speed = weather

n = len(Y_2025)
print(f"Days used (2025): {n}")

# Explanatory variables (sunshine in hours)
wind = wind_speed
sun = sunshine / 3600
temp = max_temp

# Centered variables
wind_c = wind - np.mean(wind)
sun_c = sun - np.mean(sun)
temp_c = temp - np.mean(temp)

# stored F-test results
headers = ["test", "F", "df1", "df2", "p-value"]
with open("../data/processed/f_tests.csv", "w", newline = "") as csvfile:
    writer = csv.writer(csvfile, delimiter = ",")
    writer.writerow(headers)


def save_f_test(test_name, F, p_val, q, df_resid):
    print(f"{test_name}: F({q}, {df_resid}) = {F:.2f}, p = {p_val:.2e}")
    with open("../data/processed/f_tests.csv", "a", newline = "") as csvfile:
        writer = csv.writer(csvfile, delimiter = ",")
        writer.writerow([test_name, F, q, df_resid, p_val])


# TEST 1: MULTIPLE REGRESSION with ANOVA table
# price = b0 + b1*wind + b2*sun + b3*temp + error

fit_0 = ols_fit(np.ones((n, 1)), Y_2025)                  # constant only
fit_1 = ols_fit(design_matrix([wind, sun, temp]), Y_2025)

print_model("Model 1: wind + sun + temp", fit_1, ["constant", "wind", "sun", "temp"])

# Overall F-test: are wind, sun and temp together useful?
F, p_val, q, df_resid = f_test(fit_0, fit_1)
save_f_test("overall (wind, sun, temp)", F, p_val, q, df_resid)

# ANOVA table: add the variables one at a time and see how much variation each one explains
print("\nANOVA table (variables added in this order)")
print(f"{'source':<10}{'SS':>12}{'df':>6}{'F':>10}{'p':>11}")

df_resid = n - fit_1["k"]
MSE = fit_1["SSR"] / df_resid
fit_previous = fit_0
columns_so_far = []

for name, column in [("wind", wind), ("sun", sun), ("temp", temp)]:
    columns_so_far.append(column)
    fit_step = ols_fit(design_matrix(columns_so_far), Y_2025)

    SS = fit_previous["SSR"] - fit_step["SSR"]
    F_step = SS / MSE
    p_step = f.sf(F_step, 1, df_resid)
    print(f"{name:<10}{SS:>12.0f}{1:>6}{F_step:>10.2f}{p_step:>11.2e}")

    fit_previous = fit_step

print(f"{'residual':<10}{fit_1['SSR']:>12.0f}{df_resid:>6}")
print(f"{'total':<10}{fit_1['SST']:>12.0f}{n - 1:>6}")


# TEST 2: F-TESTS FOR REMOVING ONE VARIABLE
# REMOVING ONE VARIABLE

all_variables = [("wind", wind), ("sun", sun), ("temp", temp)]

for name, column in all_variables:
    other_columns = []
    for other_name, other_column in all_variables:
        if other_name != name:
            other_columns.append(other_column)

    fit_without = ols_fit(design_matrix(other_columns), Y_2025)
    F, p_val, q, df_resid = f_test(fit_without, fit_1)
    print(f"  R2 without {name}: {fit_without['R2']:.3f} (with: {fit_1['R2']:.3f})")
    save_f_test(f"remove {name}", F, p_val, q, df_resid)


# TEST 3: INTERACTION VARIABLLE WIND x SUN
wind_x_sun = wind_c * sun_c

fit_1c = ols_fit(design_matrix([wind_c, sun_c, temp_c]), Y_2025)     # model 1, centered
fit_2 = ols_fit(design_matrix([wind_c, sun_c, temp_c, wind_x_sun]), Y_2025)

print_model("Model 2: + wind x sun", fit_2, ["constant", "wind_c", "sun_c", "temp_c", "wind x sun"])

F, p_val, q, df_resid = f_test(fit_1c, fit_2)
save_f_test("add wind x sun", F, p_val, q, df_resid)


# TEST 4: U-SHAPE IN TEMPERATURE (squared term)
temp_c2 = temp_c ** 2

fit_3 = ols_fit(design_matrix([wind_c, sun_c, temp_c, wind_x_sun, temp_c2]), Y_2025)
names_3 = ["constant", "wind_c", "sun_c", "temp_c", "wind x sun", "temp_c^2"]

print_model("Model 3: + temp^2", fit_3, names_3)

F, p_val, q, df_resid = f_test(fit_2, fit_3)
save_f_test("add temp^2", F, p_val, q, df_resid)

# TEST 5: RESIDUALS AND AUTOCORRELATION (model 3)
residuals = fit_3["residuals"]

autocorr = acf(residuals, 21)

print("Residuals of model 3:")
print(f"Autocorrelation lag 1 to 7: {np.round(autocorr[:7], 2)}")