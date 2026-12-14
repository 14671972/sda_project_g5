import numpy as np
import matplotlib.pyplot as plt

from sklearn.model_selection import (train_test_split, GridSearchCV, KFold)
from sklearn.preprocessing import (PolynomialFeatures, StandardScaler)
from sklearn.pipeline import Pipeline
from sklearn.linear_model import Ridge
from sklearn.metrics import (mean_squared_error, r2_score, mean_absolute_error)

from stats import run_stats

start_train = "2025-01-01"
end_train = "2025-12-31"
start_predict = "2026-01-01"
end_predict = "2026-11-30"

dates_p_2025, dates_w_2025, prices_2025, prices_v1_2025, sunshine_2025, max_temp_2025, wind_speed_2025, permutations_2025 = run_stats(start_train, end_train)
dates_p_2026, dates_w_2026, prices_2026, prices_v1_2026, sunshine_2026, max_temp_2026, wind_speed_2026, permutations_2026 = run_stats(start_predict, end_predict)


# Create arrays for the input data and desired outcome
X_2025 = np.column_stack((sunshine_2025, max_temp_2025, wind_speed_2025))
Y_2025 = prices_v1_2025
X_2026 = np.column_stack((sunshine_2026, max_temp_2026, wind_speed_2026))
Y_2026 = prices_v1_2026

# Create polynomial regression model with ridge regression
pipeline = Pipeline([
    ("polynomial", PolynomialFeatures()),
    ("scaler", StandardScaler()),
    ("regression", Ridge())
])

# Set parameters to try for the model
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

# Defining the grid search to optimize model parameters
grid_search = GridSearchCV(
    pipeline,
    parameters,
    cv=cv,
    scoring="neg_root_mean_squared_error",
    n_jobs=-1
)

# Excecute grid search
grid_search.fit(X_2025, Y_2025)
best_model = grid_search.best_estimator_

# Temporary, later in bestandje zetten ofzo
print("Best parameters:", grid_search.best_params_)
print("Best CV RMSE:", -grid_search.best_score_)

# Use optimized model to make predictions for 2026
y_pred = best_model.predict(X_2026)

# Evaluate predictions
rmse = np.sqrt(mean_squared_error(Y_2026, y_pred))
mae = mean_absolute_error(Y_2026, y_pred)
r2 = r2_score(Y_2026, y_pred)

# Temporary, later in bestandje zetten ofzo
print("RMSE:", rmse)
print("MAE:", mae)
print("R2:", r2)

# Temporary, later in bestandje zetten ofzo
beta = best_model.named_steps["regression"].coef_
intercept = best_model.named_steps["regression"].intercept_
print("Beta coefficients:", beta)
print("Intercept:", intercept)

# Plot prediction
fig1, ax1 = plt.subplots()
ax1.plot(dates_w_2026, Y_2026)
ax1.plot(dates_w_2026, y_pred, color='red')
plt.title("Electricity price predictions for 2026")
plt.xlabel("date")
plt.ylabel(u"price (\N{euro sign}/MWh)")
plt.savefig("../data/processed/predictions_2026.png")