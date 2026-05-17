"""
03 - EXPLORATORY DATA ANALYSIS & VISUALIZATION
Create publication-quality visualizations from the cleaned dataset.
"""
import pandas as pd
import numpy as np
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.gridspec import GridSpec

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "cleaned", "cafe_sales_cleaned.csv")
REPORTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reports")
os.makedirs(REPORTS, exist_ok=True)

# ── Style ──
DARK_BG = "#0f0f1a"
CARD_BG = "#1a1a2e"
ACCENT = "#e94560"
ACCENT2 = "#0f3460"
ACCENT3 = "#533483"
GOLD = "#f5a623"
TEAL = "#00d2d3"
PALETTE = ["#e94560","#0f3460","#533483","#f5a623","#00d2d3","#6c5ce7","#fd79a8","#00b894","#fdcb6e","#636e72"]

plt.rcParams.update({
    "figure.facecolor": DARK_BG, "axes.facecolor": CARD_BG,
    "axes.edgecolor": "#333", "axes.labelcolor": "#ddd",
    "text.color": "#eee", "xtick.color": "#aaa", "ytick.color": "#aaa",
    "grid.color": "#222", "grid.alpha": 0.5, "figure.dpi": 130,
    "font.size": 11, "axes.titlesize": 14, "axes.labelsize": 12,
    "legend.facecolor": CARD_BG, "legend.edgecolor": "#333",
})

def save(fig, name):
    path = os.path.join(REPORTS, name)
    fig.savefig(path, dpi=160, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"  Saved: {name}")

def main():
    df = pd.read_csv(DATA, parse_dates=["Date"])
    print(f"Loaded cleaned data: {df.shape[0]:,} rows x {df.shape[1]} cols\n")

    # ═══════════════════════════════════════════════════════════════
    # 1. Monthly Revenue Trend
    # ═══════════════════════════════════════════════════════════════
    print("1. Monthly Revenue Trend")
    monthly = df.groupby(df["Date"].dt.to_period("M")).agg(
        Revenue=("Total Amount","sum"), Orders=("Transaction ID","count")
    ).reset_index()
    monthly["Date"] = monthly["Date"].dt.to_timestamp()

    fig, ax1 = plt.subplots(figsize=(14,6))
    ax1.fill_between(monthly["Date"], monthly["Revenue"], alpha=0.3, color=ACCENT)
    ax1.plot(monthly["Date"], monthly["Revenue"], color=ACCENT, linewidth=2.5, marker="o", markersize=5)
    ax1.set_title("Monthly Revenue Trend", fontsize=18, fontweight="bold", pad=20)
    ax1.set_ylabel("Revenue ($)", color=ACCENT)
    ax1.set_xlabel("")
    ax2 = ax1.twinx()
    ax2.bar(monthly["Date"], monthly["Orders"], alpha=0.2, color=TEAL, width=20)
    ax2.set_ylabel("Number of Orders", color=TEAL)
    plt.tight_layout()
    save(fig, "03_01_monthly_revenue.png")

    # ═══════════════════════════════════════════════════════════════
    # 2. Top-Selling Items
    # ═══════════════════════════════════════════════════════════════
    print("2. Top-Selling Items")
    item_sales = df.groupby("Item").agg(
        Revenue=("Total Amount","sum"), Qty=("Quantity","sum")
    ).sort_values("Revenue", ascending=True)

    fig, ax = plt.subplots(figsize=(12,8))
    colors = plt.cm.RdYlBu_r(np.linspace(0.2, 0.8, len(item_sales)))
    bars = ax.barh(item_sales.index, item_sales["Revenue"], color=colors, edgecolor="#333", linewidth=0.5)
    ax.set_title("Revenue by Item", fontsize=18, fontweight="bold", pad=20)
    ax.set_xlabel("Total Revenue ($)")
    for bar, val in zip(bars, item_sales["Revenue"]):
        ax.text(val + 50, bar.get_y() + bar.get_height()/2,
                f"${val:,.0f}", va="center", fontsize=9, color="#eee")
    plt.tight_layout()
    save(fig, "03_02_top_items.png")

    # ═══════════════════════════════════════════════════════════════
    # 3. Revenue by Store Location
    # ═══════════════════════════════════════════════════════════════
    print("3. Revenue by Store Location")
    loc_data = df.groupby("Store Location").agg(
        Revenue=("Total Amount","sum"), AvgOrder=("Total Amount","mean")
    ).sort_values("Revenue", ascending=False)

    fig, ax = plt.subplots(figsize=(12,6))
    x = range(len(loc_data))
    bars = ax.bar(x, loc_data["Revenue"], color=PALETTE[:len(loc_data)], edgecolor="#333", linewidth=0.5)
    ax.set_xticks(x)
    ax.set_xticklabels(loc_data.index, rotation=35, ha="right")
    ax.set_title("Revenue by Store Location", fontsize=18, fontweight="bold", pad=20)
    ax.set_ylabel("Total Revenue ($)")
    for bar, val in zip(bars, loc_data["Revenue"]):
        ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+100,
                f"${val:,.0f}", ha="center", fontsize=9, color="#eee")
    plt.tight_layout()
    save(fig, "03_03_location_revenue.png")

    # ═══════════════════════════════════════════════════════════════
    # 4. Payment Method Distribution
    # ═══════════════════════════════════════════════════════════════
    print("4. Payment Method Distribution")
    pay_counts = df["Payment Method"].value_counts()

    fig, ax = plt.subplots(figsize=(8,8))
    wedges, texts, autotexts = ax.pie(
        pay_counts.values, labels=pay_counts.index, autopct="%1.1f%%",
        colors=PALETTE[:len(pay_counts)], startangle=90,
        wedgeprops={"edgecolor": DARK_BG, "linewidth": 2},
        textprops={"fontsize": 11, "color": "#eee"}
    )
    centre = plt.Circle((0,0), 0.55, fc=DARK_BG)
    ax.add_patch(centre)
    ax.set_title("Payment Method Distribution", fontsize=18, fontweight="bold", pad=20)
    for t in autotexts:
        t.set_fontsize(10)
        t.set_fontweight("bold")
    plt.tight_layout()
    save(fig, "03_04_payment_donut.png")

    # ═══════════════════════════════════════════════════════════════
    # 5. Sales by Day of Week
    # ═══════════════════════════════════════════════════════════════
    print("5. Sales by Day of Week")
    dow_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    dow_data = df.groupby("Day of Week")["Total Amount"].agg(["sum","mean","count"])
    dow_data = dow_data.reindex(dow_order)

    fig, ax = plt.subplots(figsize=(12,6))
    colors_dow = [ACCENT if d in ["Saturday","Sunday"] else ACCENT2 for d in dow_order]
    bars = ax.bar(dow_order, dow_data["sum"], color=colors_dow, edgecolor="#333")
    ax.set_title("Revenue by Day of Week", fontsize=18, fontweight="bold", pad=20)
    ax.set_ylabel("Total Revenue ($)")
    for bar, val in zip(bars, dow_data["sum"]):
        ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+50,
                f"${val:,.0f}", ha="center", fontsize=9, color="#eee")
    plt.tight_layout()
    save(fig, "03_05_day_of_week.png")

    # ═══════════════════════════════════════════════════════════════
    # 6. Price Distribution
    # ═══════════════════════════════════════════════════════════════
    print("6. Price Distribution")
    fig, axes = plt.subplots(1, 2, figsize=(14,5))

    axes[0].hist(df["Price Per Unit"], bins=30, color=ACCENT, edgecolor="#333", alpha=0.8)
    axes[0].set_title("Price Per Unit Distribution", fontweight="bold")
    axes[0].set_xlabel("Price ($)")
    axes[0].set_ylabel("Frequency")

    axes[1].hist(df["Total Amount"], bins=40, color=TEAL, edgecolor="#333", alpha=0.8)
    axes[1].set_title("Total Amount Distribution", fontweight="bold")
    axes[1].set_xlabel("Total ($)")
    axes[1].set_ylabel("Frequency")

    plt.suptitle("Price Distributions", fontsize=18, fontweight="bold", color="#eee")
    plt.tight_layout()
    save(fig, "03_06_price_dist.png")

    # ═══════════════════════════════════════════════════════════════
    # 7. Correlation Heatmap
    # ═══════════════════════════════════════════════════════════════
    print("7. Correlation Heatmap")
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    # Remove IDs
    num_cols = [c for c in num_cols if "ID" not in c and "Year" not in c]
    corr = df[num_cols].corr()

    fig, ax = plt.subplots(figsize=(8,6))
    mask = np.triu(np.ones_like(corr, dtype=bool))
    sns.heatmap(corr, mask=mask, annot=True, fmt=".2f", cmap="RdYlBu_r",
                center=0, square=True, linewidths=1, linecolor="#333",
                cbar_kws={"shrink":0.8}, ax=ax,
                annot_kws={"fontsize":11, "fontweight":"bold"})
    ax.set_title("Feature Correlation Matrix", fontsize=18, fontweight="bold", pad=20)
    plt.tight_layout()
    save(fig, "03_07_correlation.png")

    # ═══════════════════════════════════════════════════════════════
    # 8. Box Plots (Outlier Analysis)
    # ═══════════════════════════════════════════════════════════════
    print("8. Box Plots")
    fig, axes = plt.subplots(1, 3, figsize=(15,5))
    for ax, col, c in zip(axes, ["Quantity","Price Per Unit","Total Amount"], [ACCENT, TEAL, GOLD]):
        bp = ax.boxplot(df[col].dropna(), patch_artist=True,
                        boxprops=dict(facecolor=c, alpha=0.6),
                        medianprops=dict(color="#fff", linewidth=2),
                        whiskerprops=dict(color="#aaa"), capprops=dict(color="#aaa"),
                        flierprops=dict(marker="o", markerfacecolor=c, markersize=4, alpha=0.5))
        ax.set_title(col, fontweight="bold")
        stats = df[col].describe()
        ax.text(0.95, 0.95, f"Mean: {stats['mean']:.1f}\nMed: {stats['50%']:.1f}",
                transform=ax.transAxes, ha="right", va="top", fontsize=9,
                bbox=dict(boxstyle="round,pad=0.3", facecolor=DARK_BG, edgecolor="#333"))
    plt.suptitle("Distribution Analysis (Box Plots)", fontsize=18, fontweight="bold", color="#eee")
    plt.tight_layout()
    save(fig, "03_08_boxplots.png")

    # ═══════════════════════════════════════════════════════════════
    # 9. Monthly Revenue Heatmap
    # ═══════════════════════════════════════════════════════════════
    print("9. Monthly Revenue Heatmap")
    df["YearMonth"] = df["Date"].dt.to_period("M")
    hm = df.pivot_table(values="Total Amount", index="Day of Week",
                         columns=df["Date"].dt.month_name(), aggfunc="mean")
    month_order = ["January","February","March","April","May","June",
                   "July","August","September","October","November","December"]
    existing_months = [m for m in month_order if m in hm.columns]
    hm = hm.reindex(columns=existing_months, index=dow_order)

    fig, ax = plt.subplots(figsize=(14,6))
    sns.heatmap(hm, annot=True, fmt=".0f", cmap="YlOrRd", linewidths=1,
                linecolor="#222", ax=ax, cbar_kws={"label":"Avg Revenue ($)", "shrink":0.8})
    ax.set_title("Average Revenue: Day of Week × Month", fontsize=18, fontweight="bold", pad=20)
    ax.set_ylabel("")
    ax.set_xlabel("")
    plt.tight_layout()
    save(fig, "03_09_revenue_heatmap.png")

    # ═══════════════════════════════════════════════════════════════
    # 10. Item Category Performance
    # ═══════════════════════════════════════════════════════════════
    print("10. Item Category Analysis")
    drinks = ["Espresso","Cappuccino","Latte","Americano","Mocha",
              "Hot Chocolate","Green Tea","Chai Latte","Iced Coffee","Smoothie"]
    df["Category"] = df["Item"].apply(lambda x: "Beverages" if x in drinks else "Food")

    cat_data = df.groupby("Category").agg(
        Revenue=("Total Amount","sum"), Orders=("Transaction ID","count"),
        AvgTicket=("Total Amount","mean")
    )

    fig, axes = plt.subplots(1, 3, figsize=(15,5))
    for ax, metric, color in zip(axes, ["Revenue","Orders","AvgTicket"], [ACCENT, TEAL, GOLD]):
        bars = ax.bar(cat_data.index, cat_data[metric], color=color, edgecolor="#333", width=0.5)
        title_map = {"Revenue":"Total Revenue ($)", "Orders":"Order Count", "AvgTicket":"Avg Ticket ($)"}
        ax.set_title(title_map[metric], fontweight="bold")
        for bar, val in zip(bars, cat_data[metric]):
            label = f"${val:,.0f}" if metric != "Orders" else f"{val:,.0f}"
            ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+bar.get_height()*0.02,
                    label, ha="center", fontsize=10, color="#eee", fontweight="bold")
    plt.suptitle("Beverages vs Food Performance", fontsize=18, fontweight="bold", color="#eee")
    plt.tight_layout()
    save(fig, "03_10_category_analysis.png")

    print(f"\nAll 10 visualizations saved to: reports/")
    print(f"Next: Run 04_dashboard.py")

if __name__ == "__main__":
    main()
