"""
scripts/data_cleaning.py  —  Sales Performance Dashboard
Power Query equivalent cleaning pipeline in Python.
Outputs: data/clean_sales_data.csv
"""
import pandas as pd
import numpy as np
from pathlib import Path

RAW  = Path('data/raw_sales_data.csv')
OUT  = Path('data/clean_sales_data.csv')

def load(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=['Order_Date'])
    print(f"Loaded  : {df.shape[0]:,} rows × {df.shape[1]} cols")
    return df

def clean(df: pd.DataFrame) -> pd.DataFrame:
    before = len(df)
    df = df.drop_duplicates(subset='Order_ID')
    print(f"Dupes   : removed {before - len(df)}")

    df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')

    df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce')
    df = df.dropna(subset=['order_date'])

    for col in ['sales', 'profit', 'quantity', 'unit_price']:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

    for col in df.select_dtypes('object').columns:
        df[col] = df[col].str.strip()

    # Derived columns (equivalent to Power Query custom columns)
    df['year']          = df['order_date'].dt.year
    df['month']         = df['order_date'].dt.month
    df['month_name']    = df['order_date'].dt.strftime('%b')
    df['quarter']       = df['order_date'].dt.quarter.map({1:'Q1',2:'Q2',3:'Q3',4:'Q4'})
    df['profit_margin'] = (df['profit'] / df['sales'].replace(0, np.nan)).round(4)
    df['is_profitable'] = (df['profit'] > 0).astype(int)

    print(f"Nulls   :\n{df.isnull().sum()[df.isnull().sum()>0]}")
    print(f"Final   : {df.shape[0]:,} rows × {df.shape[1]} cols")
    return df

def validate(df: pd.DataFrame) -> None:
    assert df['order_id'].is_unique,          "Duplicate Order IDs found"
    assert df['sales'].ge(0).all(),           "Negative sales values"
    assert df['order_date'].notna().all(),    "Null dates remain"
    print("Validation passed ✓")

if __name__ == '__main__':
    df = load(RAW)
    df = clean(df)
    validate(df)
    df.to_csv(OUT, index=False)
    print(f"Saved   → {OUT}")
