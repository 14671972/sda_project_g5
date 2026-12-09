import json
import numpy as np
import datetime
from sklearn.metrics import r2_score
from scipy.stats import pearsonr, spearmanrho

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

def r_squared(x, y):
    coefs = np.polyfit(x, y, 2)
    y_pred = np.polyval(coefs, x)
    R2 = r2_score(y, y_pred)

    return R2

def pearsonr_mod(x, y):
    return pearsonr(x, y).statistic

def spearmanrho_mod(x, y):
    return spearmanrho(x, y).statistic

def permutation_test(x, y, B, statistic, SEED = 202627):

    np.random.seed(SEED)

    x = np.array(x)
    y = np.array(y)

    #calc observed correlation
    corr_obs = statistic(x,y)

    #array for storing perm corr
    permutations_corr = np.zeros(B)

    #loop over B simulations
    for i in range(B):

        #shuffle y and keep x fixed
        shuffled_y = np.random.permutation(y)

        #calc r
        corr_perm = statistic(x, shuffled_y)

        permutations_corr[i] = corr_perm
    
    #compute p-value for two sided hypothesis
    p_val = ((1 + np.sum(np.abs(permutations_corr) >= abs(corr_obs))) / (B + 1))

    return p_val, permutations_corr