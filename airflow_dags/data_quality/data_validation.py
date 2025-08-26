import pandas as pd

def run_basic_checks(df: pd.DataFrame, required_cols=None):
    required_cols = required_cols or []
    for col in required_cols:
        if df[col].isnull().any():
            raise ValueError(f"Nulls found in required column: {col}")
    if "product_id" in df.columns and df["product_id"].duplicated().mean() > 0.2:
        raise ValueError("Too many duplicate product_id values")
    return True
