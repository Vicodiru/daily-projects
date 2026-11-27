"""Reusable cleaning function for messy tabular data."""
import pandas as pd


def clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    for col in df.select_dtypes(include=["object", "string"]):
        df[col] = df[col].str.strip()
        df[col] = df[col].str.lower() if col == "email" else df[col].str.title()
    df = df.drop_duplicates()  # after normalizing, so " ada" and "Ada" collapse
    if "signup_date" in df:
        df["signup_date"] = pd.to_datetime(df["signup_date"], errors="coerce")
    for col in df.select_dtypes(include="number"):
        df[col] = df[col].fillna(df[col].median())
    return df.dropna(subset=["email"]) if "email" in df else df


if __name__ == "__main__":
    messy = pd.DataFrame({
        "Full Name": [" ada lovelace", "ada lovelace", "alan TURING ", "grace hopper"],
        "Email": ["ada@x.com", "ada@x.com", "alan@x.com", None],
        "Signup Date": ["2025-01-05", "2025-01-05", "not a date", "2025-03-10"],
        "Age": [36, 36, None, 45],
    })
    print(clean(messy))
