import numpy as np
import matplotlib.pyplot as plt
import csv

from sklearn.model_selection import (train_test_split, GridSearchCV, KFold)
from sklearn.preprocessing import (PolynomialFeatures, StandardScaler)
from sklearn.pipeline import Pipeline
from sklearn.linear_model import Ridge
from sklearn.metrics import (mean_squared_error, r2_score, mean_absolute_error)
import statsmodels.api as sm
from scipy.stats import t

from stats import run_stats

# Define training period and prediction period
start_train = "2025-01-01"
end_train = "2025-12-31"
start_predict = "2026-01-01"
end_predict = "2026-11-30"

# Retrieve data
dates_p_2025, dates_w_2025, prices_2025, prices_v1_2025, sunshine_2025, max_temp_2025, wind_speed_2025, permutations_2025 = run_stats(start_train, end_train)
dates_p_2026, dates_w_2026, prices_2026, prices_v1_2026, sunshine_2026, max_temp_2026, wind_speed_2026, permutations_2026 = run_stats(start_predict, end_predict)


# STEP 1: TRAIN MODEL UNRESTRICTED

# Create arrays of data for training
X_2025 = np.column_stack((sunshine_2025, max_temp_2025, wind_speed_2025))
Y_2025 = prices_v1_2025

# Create polynomial regression model with ridge regression
pipeline = Pipeline([
    ("polynomial", PolynomialFeatures()),
    ("scaler", StandardScaler()),
    ("regression", Ridge())
])

# Set hyperparameters to try for the model
parameters = {
    "polynomial__degree": [1, 2, 3],
    "regression__alpha": [0.001, 0.01, 0.1, 1, 10, 100]
}

# Defining parameters for cross validation
cv = KFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

# Defining the grid search
grid_search = GridSearchCV(
    pipeline,
    parameters,
    cv=cv,
    scoring="neg_root_mean_squared_error",
    n_jobs=-1
)

# Excecute grid search to optimize hyperparameters
grid_search.fit(X_2025, Y_2025)
best_model = grid_search.best_estimator_

# Print hyperparameters used
print("Best hyperparameters:", grid_search.best_params_)
print("Best CV RMSE:", -grid_search.best_score_)

# csv file to store results
headers = ["restriction", "RMSE", "R2", "DM statistic", "p-value of DM"]
with open('../data/processed/prediction_results.csv', 'w', newline = '') as csvfile:
    writer = csv.writer(csvfile, delimiter = ',')
    writer.writerow(headers)

# Create arrays for predicting
X_2026_all = np.column_stack((sunshine_2026, max_temp_2026, wind_speed_2026))
Y_2026 = prices_v1_2026

# Use optimized model to make predictions for 2026
y_pred = best_model.predict(X_2026_all)

# Evaluate predictions
RMSE = np.sqrt(mean_squared_error(Y_2026, y_pred))
SE_unrestricted = (Y_2026 - y_pred)**2
R2 = r2_score(Y_2026, y_pred)

results = ["unrestricted", RMSE, R2, None, None]
with open('../data/processed/prediction_results.csv', 'a', newline = '') as csvfile:
    writer = csv.writer(csvfile, delimiter = ',')
    writer.writerow(results)

# Plot prediction
fig1, ax1 = plt.subplots()
ax1.plot(dates_w_2026, Y_2026)
ax1.plot(dates_w_2026, y_pred, color='red')
plt.title("Electricity price predictions for 2026")
plt.xlabel("date")
plt.ylabel(u"price (\N{euro sign}/MWh)")
plt.savefig("../data/processed/predictions_2026.png")


# STEP 2: TRAIN MODEL WITH RESTRICTION

# Fixed hyperparameters (same as unrestricted model)
parameters = {
    "polynomial__degree": [3],
    "regression__alpha": [1]
}

# Create dictionaries of arrays for restricted training and predicting
X_2025_nowind = np.column_stack((sunshine_2025, max_temp_2025))
X_2025_notemp = np.column_stack((sunshine_2025, wind_speed_2025))
X_2025_nosun = np.column_stack((max_temp_2025, wind_speed_2025))

X_2025_restricted = {"no wind": X_2025_nowind, "no temp": X_2025_notemp, "no sun": X_2025_nosun}

X_2026_nowind = np.column_stack((sunshine_2026, max_temp_2026))
X_2026_notemp = np.column_stack((sunshine_2026, wind_speed_2026))
X_2026_nosun = np.column_stack((max_temp_2026, wind_speed_2026))

X_2026_restricted = {"no wind": X_2026_nowind, "no temp": X_2026_notemp, "no sun": X_2026_nosun}

# Train and predict, leaving out 1 variable at a time
for restriction in X_2025_restricted:

    # Fit model
    grid_search.fit(X_2025_restricted[restriction], Y_2025)
    best_model = grid_search.best_estimator_

    # Make predictions for 2026
    y_pred = best_model.predict(X_2026_restricted[restriction])

    # Evaluate predictions
    RMSE = np.sqrt(mean_squared_error(Y_2026, y_pred))
    SE = (Y_2026 - y_pred)**2
    R2 = r2_score(Y_2026, y_pred)

    # Calculate difference in squared errors
    d = SE - SE_unrestricted

    # Calculate DM statistic with HAC standard errors
    model = sm.OLS(d, np.ones((len(d), 1)))

    result = model.fit(
        cov_type="HAC",
        cov_kwds={"maxlags": 7}
    )

    DM_statistic = result.tvalues[0]
    # one-sided p-value
    p_value = t.sf(DM_statistic, df=len(d) - 1)

    results = [restriction, RMSE, R2, DM_statistic, p_value]
    with open('../data/processed/prediction_results.csv', 'a', newline = '') as csvfile:
        writer = csv.writer(csvfile, delimiter = ',')
        writer.writerow(results)