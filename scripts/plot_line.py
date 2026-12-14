import json
import numpy as np
from sklearn.linear_model import LinearRegression
from functions import json_to_arrays
import matplotlib.pyplot as plt
from sklearn.preprocessing import PolynomialFeatures
from sklearn.pipeline import make_pipeline

# Convert data from API's to arrays
dates_p, prices = json_to_arrays("data/raw/prices_2025.json", ["date", "price"])
dates_w, sunshine, max_temp, wind_speed = json_to_arrays("data/raw/historical_weather_2025.json", ["date", "sunshine", "temperature_max", "wind_speed"])

# Temporary, hard coded indices of the missing dates
missing_dates = [218, 222, 309, 347, 348, 349, 350, 351]

# Option 1: remove dates that do not have weather data
prices_v1 = np.delete(prices, missing_dates)

resp_var = [
    ("Sunshine", sunshine),
    ("Max temperature", max_temp),
    ("Wind speed", wind_speed)
]


def model_line(X, y, model_type = "LinearRegression"):

    
    #make model
    model = LinearRegression()

    #make data work with the model
    X_reshaped = X.reshape(-1,1)

    if model_type == "LinearRegression":
        model.fit(X_reshaped, y)

    elif model_type == "PolynomialRegression":
        model = make_pipeline(
        PolynomialFeatures(degree=2),
        LinearRegression()
        )

        model.fit(X_reshaped, y)

    return model

#make the plot
def plot_model_line(X,y, model, var_name, model_name):

    #make x values, reshape as scikit needs 2d arr
    x_vals = np.linspace(min(X), max(X), 1000).reshape(-1, 1)

    #make predictions
    y_pred = model.predict(x_vals)


    plt.scatter(X, y)
    plt.plot(x_vals, y_pred, color="red", label = "Regression Line")
    plt.xlabel("X")
    plt.legend()
    plt.ylabel("prices")
    plt.title(f"{model_name}: {var_name} vs Prices")

    
    plt.savefig(f"data/processed/{var_name}_{model_name}.png")
    plt.show()