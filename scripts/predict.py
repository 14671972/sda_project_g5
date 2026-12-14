import numpy as np

from sklearn.model_selection import (train_test_split, GridSearchCV, KFold)
from sklearn.preprocessing import (PolynomialFeatures, StandardScaler)
from sklearn.pipeline import Pipeline
from sklearn.linear_model import Ridge
from sklearn.metrics import (mean_squared_error, r2_score, mean_absolute_error)
import matplotlib.pyplot as plt

from stats import prices_v1, sunshine, max_temp, wind_speed, prices_v1_2026, sunshine_2026, max_temp_2026, wind_speed_2026

# Create arrays for the input data and desired outcome
X_2025 = np.column_stack((sunshine, max_temp, wind_speed))
Y_2025 = prices_v1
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

# Temporary, verplaatsen naar plotting.py
x = range(340)
fig1, ax1 = plt.subplots()
ax1.plot(x, Y_2026)
ax1.plot(x, y_pred, color='red')
plt.savefig("../data/processed/predictions_2026.png")