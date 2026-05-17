"""
01 - DATA LOADING & INITIAL INSPECTION
Load the raw dirty dataset and profile data quality issues.
"""
import pandas as pd
import numpy as np
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

RAW_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "raw", "cafe_sales_dirty.csv")
REPORTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reports")
os.makedirs(REPORTS_DIR, exist_ok=True)

# Style
plt.style.use("seaborn-v0_8-darkgrid")
sns.set_palette("husl")
DARK_BG = "#1a1a2e"
AXES_BG = "#16213e"
ACCENT = "#e94560"
plt.rcParams.update({
    "figure.facecolor": DARK_BG, "axes.facecolor": AXES_BG,
    "axes.edgecolor": ACCENT, "axes.labelcolor": "#eee",
    "text.color": "#eee", "xtick.color": "#ccc", "ytick.color": "#ccc",
    "grid.color": "#333", "figure.dpi": 120, "font.size": 11,
})

def sep(title):
    print(f"\n{'='*60}\n  {title}\n{'='*60}\n")

def main():
    sep("STEP 1: LOADING RAW DATA")
    if not os.path.exists(RAW_DATA):
        print(f"File not found: {RAW_DATA}\nRun 'python generate_dataset.py' first!")
        return
    df = pd.read_csv(RAW_DATA)
    print(f"Loaded: {df.shape[0]:,} rows x {df.shape[1]} columns")

    sep("STEP 2: FIRST LOOK")
    print(df.head().to_string())
    print("\nTail:")
    print(df.tail().to_string())

    sep("STEP 3: DATA TYPES")
    print(f"{'Column':<20} {'Dtype':<15} {'Non-Null':<10} {'Null':<8} {'Null%':<8}")
    print("-"*61)
    for col in df.columns:
        nn = df[col].notna().sum()
        nl = df[col].isna().sum()
        pct = f"{nl/len(df)*100:.1f}%"
        print(f"{col:<20} {str(df[col].dtype):<15} {nn:<10} {nl:<8} {pct:<8}")
    print(f"\nMemory: {df.memory_usage(deep=True).sum()/1024:.1f} KB")

    sep("STEP 4: MISSING VALUES")
    missing = df.isnull().sum()
    print(f"Total missing cells: {missing.sum():,} / {df.size:,} ({missing.sum()/df.size*100:.2f}%)")
    print(f"Empty rows: {df.isnull().all(axis=1).sum()}")

    # Missing values bar chart
    fig, ax = plt.subplots(figsize=(10,5))
    colors = [ACCENT if v > 0 else "#0f3460" for v in missing.values]
    bars = ax.bar(missing.index, missing.values, color=colors, edgecolor=ACCENT, linewidth=0.5)
    ax.set_title("Missing Values per Column", fontsize=16, fontweight="bold", pad=15)
    ax.set_ylabel("Count")
    plt.xticks(rotation=45, ha="right")
    for bar, val in zip(bars, missing.values):
        if val > 0:
            ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+10,
                    str(val), ha="center", va="bottom", fontsize=10, color=ACCENT, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(REPORTS_DIR, "01_missing_values_bar.png"), dpi=150, bbox_inches="tight")
    plt.close()
    print("Saved: reports/01_missing_values_bar.png")

    # Missing heatmap
    fig, ax = plt.subplots(figsize=(12,5))
    sns.heatmap(df.isnull().T, cbar=True, cmap=[AXES_BG, ACCENT], yticklabels=True, ax=ax)
    ax.set_title("Missing Values Heatmap", fontsize=16, fontweight="bold", pad=15)
    plt.tight_layout()
    plt.savefig(os.path.join(REPORTS_DIR, "01_missing_heatmap.png"), dpi=150, bbox_inches="tight")
    plt.close()
    print("Saved: reports/01_missing_heatmap.png")

    sep("STEP 5: DUPLICATES")
    dupes = df.duplicated().sum()
    print(f"Duplicate rows: {dupes} ({dupes/len(df)*100:.2f}%)")

    sep("STEP 6: UNIQUE VALUES & INCONSISTENCIES")
    for col in ["Item", "Payment Method", "Store Location"]:
        uvals = df[col].dropna().unique()
        print(f"\n{col}: {len(uvals)} unique values")
        for v in sorted(uvals, key=lambda x: str(x).lower())[:10]:
            print(f"  '{v}' -> {(df[col]==v).sum()}")
        if len(uvals)>10:
            print(f"  ... and {len(uvals)-10} more")

    sep("STEP 7: DATA QUALITY SUMMARY")
    neg_qty = pd.to_numeric(df["Quantity"], errors="coerce")
    print(f"  Negative quantities: {(neg_qty<0).sum()}")
    print(f"  Zero quantities:     {(neg_qty==0).sum()}")
    errs = 0
    for col in df.select_dtypes("object").columns:
        e = (df[col].astype(str).str.strip()=="ERROR").sum()
        if e: print(f"  'ERROR' in {col}: {e}"); errs+=e
    print(f"  Inconsistent formats: YES")
    print(f"\nNext: Run 02_data_cleaning.py")

if __name__ == "__main__":
    main()
