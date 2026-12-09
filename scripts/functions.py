import json
import numpy as np
import datetime

def json_to_arrays(path: str, keys: list[str]):
    # Import data from json file
    with open(path, "r") as file:
        data = json.load(file)

    # Separate price_data into keys
    n = len(data)
    split_data = {}

    for key in keys:
        if key == 'date':
            array = np.zeros(n, dtype="datetime64[D]")
        else:
            array = np.zeros(n)

        for i, data_point in enumerate(data):
            array[i] = data_point[key]

        split_data[key] = array

    # Return dictionary of data from file with metric as key and array of values as value
    return tuple(split_data.values())