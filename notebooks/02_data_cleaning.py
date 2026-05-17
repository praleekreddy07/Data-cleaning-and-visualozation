"""
02 - DATA CLEANING & PREPROCESSING
Clean the dirty cafe sales dataset step by step.
"""
import pandas as pd
import numpy as np
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

RAW_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "raw", "cafe_sales_dirty.csv")
CLEAN_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "cleaned")
REPORTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reports")
os.makedirs(CLEAN_DIR, exist_ok=True)
os.makedirs(REPORTS_DIR, exist_ok=True)

ACCENT = "#e94560"
DARK_BG = "#1a1a2e"
AXES_BG = "#16213e"
plt.rcParams.update({
    "figure.facecolor": DARK_BG, "axes.facecolor": AXES_BG,
    "axes.edgecolor": ACCENT, "axes.labelcolor": "#eee",
    "text.color": "#eee", "xtick.color": "#ccc", "ytick.color": "#ccc",
    "grid.color": "#333", "figure.dpi": 120, "font.size": 11,
})

def sep(title):
    print(f"\n{'='*60}\n  {title}\n{'='*60}\n")

def main():
    df = pd.read_csv(RAW_DATA)
    original_shape = df.shape
    print(f"Loaded: {original_shape[0]:,} rows x {original_shape[1]} columns")

    # ── STEP 1: Remove Duplicates ──
    sep("STEP 1: REMOVE DUPLICATES")
    before = len(df)
    df = df.drop_duplicates()
    removed = before - len(df)
    print(f"Removed {removed} duplicate rows ({removed/before*100:.2f}%)")
    print(f"Remaining: {len(df):,} rows")

    # ── STEP 2: Remove Completely Empty Rows ──
    sep("STEP 2: REMOVE EMPTY ROWS")
    cols_to_check = [c for c in df.columns if c != "Transaction ID"]
    before = len(df)
    df = df.dropna(subset=cols_to_check, how="all")
    print(f"Removed {before - len(df)} completely empty rows")

    # ── STEP 3: Clean String Columns ──
    sep("STEP 3: STANDARDIZE STRINGS")
    str_cols = ["Item", "Payment Method", "Store Location"]
    for col in str_cols:
        df[col] = df[col].astype(str).str.strip().str.title()
        df[col] = df[col].replace({"Nan": np.nan, "None": np.nan, "": np.nan})
        unique_before = df[col].nunique()
        print(f"  {col}: {unique_before} unique values after standardization")

    # ── STEP 4: Clean Price Column ──
    sep("STEP 4: CLEAN PRICE PER UNIT")
    def clean_price(val):
        if pd.isna(val): return np.nan
        s = str(val).strip().replace("$", "")
        if s.upper() == "ERROR" or s.upper() == "NAN": return np.nan
        try:
            v = float(s)
            return v if v > 0 else np.nan
        except ValueError:
            return np.nan

    df["Price Per Unit"] = df["Price Per Unit"].apply(clean_price)
    print(f"  Valid prices: {df['Price Per Unit'].notna().sum():,}")
    print(f"  Missing prices: {df['Price Per Unit'].isna().sum():,}")
    print(f"  Price range: ${df['Price Per Unit'].min():.2f} - ${df['Price Per Unit'].max():.2f}")

    # ── STEP 5: Clean Quantity Column ──
    sep("STEP 5: CLEAN QUANTITY")
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
    neg_mask = df["Quantity"] <= 0
    print(f"  Non-positive quantities: {neg_mask.sum()}")
    df.loc[neg_mask, "Quantity"] = np.nan
    print(f"  Set non-positive to NaN")

    # ── STEP 6: Parse Dates ──
    sep("STEP 6: PARSE DATES")
    def parse_date(val):
        if pd.isna(val) or str(val).strip().upper() in ("NAN","ERROR",""):
            return pd.NaT
        s = str(val).strip()
        for fmt in ["%Y-%m-%d", "%m/%d/%Y", "%B %d, %Y", "%Y/%m/%d", "%m-%d-%Y", "%d-%m-%Y"]:
            try:
                d = pd.to_datetime(s, format=fmt)
                if 2022 <= d.year <= 2025:
                    return d
            except (ValueError, TypeError):
                continue
        try:
            d = pd.to_datetime(s, dayfirst=False)
            if 2022 <= d.year <= 2025:
                return d
        except:
            pass
        return pd.NaT

    df["Date"] = df["Date"].apply(parse_date)
    print(f"  Valid dates: {df['Date'].notna().sum():,}")
    print(f"  Failed parses: {df['Date'].isna().sum():,}")
    if df["Date"].notna().any():
        print(f"  Date range: {df['Date'].min().date()} to {df['Date'].max().date()}")

    # ── STEP 7: Impute Missing Values ──
    sep("STEP 7: IMPUTE MISSING VALUES")
    # Quantity: fill with median
    qty_median = df["Quantity"].median()
    df["Quantity"] = df["Quantity"].fillna(qty_median).astype(int)
    print(f"  Quantity: filled with median={qty_median:.0f}")

    # Price: fill with median per item, fallback global median
    price_median_by_item = df.groupby("Item")["Price Per Unit"].transform("median")
    df["Price Per Unit"] = df["Price Per Unit"].fillna(price_median_by_item)
    global_price_median = df["Price Per Unit"].median()
    df["Price Per Unit"] = df["Price Per Unit"].fillna(global_price_median)
    print(f"  Price: filled per-item median, fallback global median={global_price_median:.2f}")

    # Item: fill with mode
    item_mode = df["Item"].mode()[0] if not df["Item"].mode().empty else "Unknown"
    df["Item"] = df["Item"].fillna(item_mode)
    print(f"  Item: filled with mode='{item_mode}'")

    # Payment Method: fill with mode
    pay_mode = df["Payment Method"].mode()[0] if not df["Payment Method"].mode().empty else "Unknown"
    df["Payment Method"] = df["Payment Method"].fillna(pay_mode)
    print(f"  Payment: filled with mode='{pay_mode}'")

    # Location: fill with mode
    loc_mode = df["Store Location"].mode()[0] if not df["Store Location"].mode().empty else "Unknown"
    df["Store Location"] = df["Store Location"].fillna(loc_mode)
    print(f"  Location: filled with mode='{loc_mode}'")

    # Date: fill with median date
    if df["Date"].notna().any():
        sorted_dates = df["Date"].dropna().sort_values().reset_index(drop=True)
        median_date = sorted_dates.iloc[len(sorted_dates) // 2]
        df["Date"] = df["Date"].fillna(median_date)
        print(f"  Date: filled with median={median_date.date()}")

    # ── STEP 8: Recalculate Total Amount ──
    sep("STEP 8: RECALCULATE TOTAL AMOUNT")
    df["Total Amount"] = (df["Quantity"] * df["Price Per Unit"]).round(2)
    print(f"  Recalculated Total Amount for all rows")
    print(f"  Range: ${df['Total Amount'].min():.2f} - ${df['Total Amount'].max():.2f}")

    # ── STEP 9: Outlier Detection (IQR) ──
    sep("STEP 9: OUTLIER DETECTION (IQR)")
    for col in ["Quantity", "Price Per Unit", "Total Amount"]:
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        lower = Q1 - 1.5 * IQR
        upper = Q3 + 1.5 * IQR
        outliers = ((df[col] < lower) | (df[col] > upper)).sum()
        print(f"  {col}: Q1={Q1:.2f} Q3={Q3:.2f} IQR={IQR:.2f} -> {outliers} outliers")
        df[col] = df[col].clip(lower=max(lower, 0), upper=upper)

    # ── STEP 10: Add Derived Features ──
    sep("STEP 10: DERIVED FEATURES")
    df["Month"] = df["Date"].dt.month
    df["Month Name"] = df["Date"].dt.strftime("%B")
    df["Day of Week"] = df["Date"].dt.day_name()
    df["Year"] = df["Date"].dt.year
    print(f"  Added: Month, Month Name, Day of Week, Year")

    # ── STEP 11: Reset Transaction IDs ──
    df["Transaction ID"] = range(1, len(df) + 1)

    # ── Final Summary ──
    sep("CLEANING SUMMARY")
    print(f"  Original shape:  {original_shape}")
    print(f"  Cleaned shape:   {df.shape}")
    print(f"  Rows removed:    {original_shape[0] - df.shape[0]}")
    print(f"  Columns added:   {df.shape[1] - original_shape[1]}")
    print(f"  Missing values:  {df.isnull().sum().sum()}")
    print(f"  Duplicates:      {df.duplicated().sum()}")
    print(f"\nData types:")
    print(df.dtypes.to_string())
    print(f"\nSample cleaned data:")
    print(df.head(10).to_string())

    # ── Before/After Visualization ──
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    raw = pd.read_csv(RAW_DATA)
    raw_missing = raw.isnull().sum()
    clean_missing = df.isnull().sum()

    # Use only common columns
    common_cols = [c for c in raw.columns if c in df.columns]
    x = range(len(common_cols))
    axes[0].bar(x, [raw_missing.get(c,0) for c in common_cols], color=ACCENT, alpha=0.8, label="Before")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(common_cols, rotation=45, ha="right")
    axes[0].set_title("Missing Values: BEFORE", fontweight="bold")
    axes[0].set_ylabel("Count")

    axes[1].bar(x, [clean_missing.get(c,0) for c in common_cols], color="#0f3460", alpha=0.8, label="After")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(common_cols, rotation=45, ha="right")
    axes[1].set_title("Missing Values: AFTER", fontweight="bold")
    axes[1].set_ylabel("Count")

    plt.suptitle("Data Cleaning: Before vs After", fontsize=16, fontweight="bold", color="#eee")
    plt.tight_layout()
    plt.savefig(os.path.join(REPORTS_DIR, "02_before_after.png"), dpi=150, bbox_inches="tight")
    plt.close()
    print("\nSaved: reports/02_before_after.png")

    # Save
    output = os.path.join(CLEAN_DIR, "cafe_sales_cleaned.csv")
    df.to_csv(output, index=False)
    print(f"\nSaved cleaned data: {output}")
    print(f"Next: Run 03_eda_visualization.py")

if __name__ == "__main__":
    main()
