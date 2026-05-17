"""
Generate a synthetic 'Dirty Cafe Sales' dataset for data cleaning practice.

This script creates a CSV file with ~10,000 rows containing intentional
data quality issues: missing values, duplicates, inconsistent formatting,
bad dates, negative quantities, and whitespace padding.
"""

import pandas as pd
import numpy as np
import os
import random
from datetime import datetime, timedelta

# ─── Configuration ───────────────────────────────────────────────────────────
NUM_ROWS = 10000
MISSING_RATE = 0.12          # ~12% missing values across various columns
DUPLICATE_RATE = 0.03        # ~3% duplicate rows
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "data", "raw")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "cafe_sales_dirty.csv")

np.random.seed(42)
random.seed(42)

# ─── Reference Data ──────────────────────────────────────────────────────────

ITEMS = [
    "Espresso", "Cappuccino", "Latte", "Americano", "Mocha",
    "Hot Chocolate", "Green Tea", "Chai Latte", "Iced Coffee", "Smoothie",
    "Croissant", "Muffin", "Bagel", "Sandwich", "Salad",
    "Cookie", "Brownie", "Cheesecake", "Pancakes", "Wrap"
]

# Intentional inconsistent casing and whitespace versions
DIRTY_ITEMS = [
    " Espresso", "espresso", "ESPRESSO", "  Cappuccino", "cappuccino ",
    "LATTE", " latte", "americano", "MOCHA ", " mocha",
    " Hot Chocolate ", "green tea", "CHAI LATTE", " Iced Coffee",
    "SMOOTHIE", "croissant ", " MUFFIN", "Bagel", "sandwich", "SALAD",
    "cookie", " Brownie ", "CHEESECAKE", " pancakes", "wrap "
]

PAYMENT_METHODS = ["Cash", "Credit Card", "Debit Card", "Mobile Payment", "Gift Card"]
DIRTY_PAYMENT_METHODS = [
    "Cash", "cash", "CASH", " Cash ", "Credit Card", "credit card",
    "CREDIT CARD", "Debit Card", "debit card", "DEBIT CARD",
    "Mobile Payment", "mobile payment", "MOBILE PAYMENT",
    "Gift Card", "gift card", "GIFT CARD"
]

LOCATIONS = [
    "Downtown", "Uptown", "Midtown", "Suburb - East", "Suburb - West",
    "Airport", "Mall", "University", "Business District", "Waterfront"
]

DIRTY_LOCATIONS = [
    "Downtown", "downtown", "DOWNTOWN", " Downtown ",
    "Uptown", "uptown", " UPTOWN", "Midtown", " midtown",
    "Suburb - East", "suburb - east", "Suburb - West", "suburb - west",
    "Airport", "AIRPORT", " airport ", "Mall", "mall",
    "University", "university", "Business District", "business district",
    "Waterfront", " waterfront "
]

# Price ranges by item type
PRICE_MAP = {
    "Espresso": (3.0, 4.5), "Cappuccino": (4.0, 5.5), "Latte": (4.5, 6.0),
    "Americano": (3.0, 4.0), "Mocha": (4.5, 6.0), "Hot Chocolate": (3.5, 5.0),
    "Green Tea": (2.5, 4.0), "Chai Latte": (4.0, 5.5), "Iced Coffee": (4.0, 5.5),
    "Smoothie": (5.0, 7.5), "Croissant": (3.0, 4.5), "Muffin": (3.0, 4.0),
    "Bagel": (3.5, 5.0), "Sandwich": (6.0, 9.0), "Salad": (7.0, 10.0),
    "Cookie": (2.0, 3.5), "Brownie": (3.0, 4.5), "Cheesecake": (5.0, 7.0),
    "Pancakes": (7.0, 10.0), "Wrap": (6.0, 8.5)
}


def clean_item_name(dirty_name: str) -> str:
    """Normalize a dirty item name to look up its price range."""
    return dirty_name.strip().title()


def generate_dates(n: int) -> list:
    """Generate a mix of date formats to simulate inconsistent entry."""
    start = datetime(2023, 1, 1)
    end = datetime(2024, 12, 31)
    delta_days = (end - start).days

    formats = [
        "%Y-%m-%d",       # 2023-05-15
        "%m/%d/%Y",       # 05/15/2023
        "%d-%m-%Y",       # 15-05-2023
        "%B %d, %Y",      # May 15, 2023
        "%m-%d-%Y",       # 05-15-2023
        "%Y/%m/%d",       # 2023/05/15
    ]

    dates = []
    for _ in range(n):
        random_date = start + timedelta(days=random.randint(0, delta_days))
        fmt = random.choice(formats)
        dates.append(random_date.strftime(fmt))

    return dates


def generate_dirty_dataset() -> pd.DataFrame:
    """Generate the complete dirty dataset."""
    print("[*] Generating dirty dataset...")

    # --- Core data ---
    transaction_ids = list(range(1, NUM_ROWS + 1))
    dates = generate_dates(NUM_ROWS)
    items = [random.choice(DIRTY_ITEMS) for _ in range(NUM_ROWS)]

    quantities = []
    for _ in range(NUM_ROWS):
        q = np.random.choice(
            [1, 2, 3, 4, 5, -1, -2, 0],
            p=[0.40, 0.25, 0.15, 0.08, 0.05, 0.03, 0.02, 0.02]
        )
        quantities.append(q)

    prices = []
    for item in items:
        clean = clean_item_name(item)
        if clean in PRICE_MAP:
            low, high = PRICE_MAP[clean]
            price = round(np.random.uniform(low, high), 2)
        else:
            price = round(np.random.uniform(3.0, 8.0), 2)
        prices.append(price)

    # Some prices stored as strings with $ sign or extra spaces
    dirty_prices = []
    for p in prices:
        r = random.random()
        if r < 0.08:
            dirty_prices.append(f"${p}")
        elif r < 0.12:
            dirty_prices.append(f" {p} ")
        elif r < 0.15:
            dirty_prices.append("ERROR")
        elif r < 0.17:
            dirty_prices.append(str(-abs(p)))
        else:
            dirty_prices.append(str(p))

    payment_methods = [random.choice(DIRTY_PAYMENT_METHODS) for _ in range(NUM_ROWS)]
    locations = [random.choice(DIRTY_LOCATIONS) for _ in range(NUM_ROWS)]

    # --- Build DataFrame ---
    df = pd.DataFrame({
        "Transaction ID": transaction_ids,
        "Date": dates,
        "Item": items,
        "Quantity": quantities,
        "Price Per Unit": dirty_prices,
        "Payment Method": payment_methods,
        "Store Location": locations,
    })

    # --- Inject missing values ---
    print(f"   [!] Injecting ~{MISSING_RATE*100:.0f}% missing values...")
    columns_to_corrupt = ["Date", "Item", "Quantity", "Price Per Unit",
                          "Payment Method", "Store Location"]
    for col in columns_to_corrupt:
        mask = np.random.random(len(df)) < MISSING_RATE
        if col == "Quantity":
            df.loc[mask, col] = np.nan
        else:
            df.loc[mask, col] = np.nan

    # A few completely empty rows
    empty_indices = np.random.choice(df.index, size=15, replace=False)
    for idx in empty_indices:
        for col in columns_to_corrupt:
            df.loc[idx, col] = np.nan

    # --- Inject duplicates ---
    n_dupes = int(NUM_ROWS * DUPLICATE_RATE)
    print(f"   [+] Injecting {n_dupes} duplicate rows...")
    dupe_indices = np.random.choice(df.index, size=n_dupes, replace=False)
    dupes = df.loc[dupe_indices].copy()
    df = pd.concat([df, dupes], ignore_index=True)

    # Shuffle the entire dataset
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)

    # --- Compute Total Amount (with errors) ---
    totals = []
    for _, row in df.iterrows():
        try:
            price_str = str(row["Price Per Unit"]).strip().replace("$", "")
            price_val = float(price_str)
            qty_val = float(row["Quantity"])
            total = round(price_val * qty_val, 2)
            totals.append(total)
        except (ValueError, TypeError):
            r = random.random()
            if r < 0.5:
                totals.append(np.nan)
            else:
                totals.append("ERROR")

    df["Total Amount"] = totals

    # Reorder columns
    df = df[["Transaction ID", "Date", "Item", "Quantity", "Price Per Unit",
             "Total Amount", "Payment Method", "Store Location"]]

    print(f"   [OK] Dataset shape: {df.shape}")
    print(f"   [i] Missing values:\n{df.isnull().sum()}")

    return df


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    df = generate_dirty_dataset()
    df.to_csv(OUTPUT_FILE, index=False)
    print(f"\n[SAVED] Dirty dataset to: {OUTPUT_FILE}")
    print(f"   Total rows: {len(df)}")
    print(f"   Total columns: {len(df.columns)}")
    print(f"\n[SAMPLE] rows:")
    print(df.head(10).to_string())


if __name__ == "__main__":
    main()
