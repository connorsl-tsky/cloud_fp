"""
transform.py

does preprocessing on 400_households.csv 400_products.csv and 400_transactions.csv (all downloaded from the canvas page) and outputs transactions.csv products.csv and households.csv. The output is what I loaded into the Azure SQL DB.
Use init_db.sh to load the data into a local sqlite db for testing
"""

import pandas as pd
import numpy as np

def clear_whitespace(df: pd.DataFrame):
    """
    clear whitespace from column names and values
    """
    for col in df.columns:
        temp = df[col]
        df = df.drop(columns=[col]) # drop col with whitespace
        if str(temp.dtype) == "str":
            df[col.strip()] = temp.str.strip().replace("\n","").replace("\t","")
        else:
            df[col.strip()] = temp
    return df

month_codes = {
    "JAN": 1,
    "FEB": 2,
    "MAR": 3,
    "APR": 4,
    "MAY": 5,
    "JUN": 6,
    "JUL": 7,
    "AUG": 8,
    "SEP": 9,
    "OCT": 10,
    "NOV": 11,
    "DEC": 12,
}

def month_code_to_num(month: str):
    """use above dict to convert month codes to ints"""
    return month_codes[month]

def clean_transactions(t: pd.DataFrame):
    t = clear_whitespace(t)

    # separate purchase into date, month, and year as additional (in t)
    t = t.drop(columns=["YEAR"])
    t[["DAY", "MONTH", "YEAR"]] = t["PURCHASE_"].str.split("-", expand=True)
    t = t.drop(columns=["PURCHASE_"])
    t["MONTH"] = t["MONTH"].map(month_code_to_num) # convert from 'AUG' to '8' etc.
    t["DAY"] = t["DAY"].astype(np.int64)
    t["YEAR"] = "20" + t["YEAR"] # from 18 to 2018 etc.
    t["YEAR"] = t["YEAR"].astype(np.int64)

    # only last 7 days for aug, sept, oct, nov, dec

    # august, october, december, have 31 days each and their last 7 days are between 25 - 31 (inclusive)
    aod = t[((t["MONTH"] == 8) | (t["MONTH"] == 10) | (t["MONTH"] == 12)) & (t["DAY"] >= 25)]
    # september november, have 30 days each, and last 7 days are 24-30
    sn = t[((t["MONTH"] == 9) | (t["MONTH"] == 11)) & (t["DAY"] >= 24)]

    return pd.concat([aod, sn])

# only run when file called directly to prevent unecessary stuff when transform is imported
if __name__ == "__main__":
    h = clear_whitespace(pd.read_csv("400_households.csv"))
    p = clear_whitespace(pd.read_csv("400_products.csv"))
    t = clean_transactions(pd.read_csv("400_transactions.csv"))

    h.to_csv("households.csv", index_label="HSHD_ID")
    p.to_csv("products.csv", index_label="PRODUCT_ID")
    t.to_csv("transactions.csv", index_label="TRANS_ID")
