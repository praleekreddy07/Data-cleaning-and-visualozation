"""
04 - DASHBOARD & REPORTING
Create a combined multi-panel dashboard and export to HTML.
"""
import pandas as pd
import numpy as np
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.gridspec import GridSpec
import base64
from io import BytesIO

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "cleaned", "cafe_sales_cleaned.csv")
REPORTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reports")
os.makedirs(REPORTS, exist_ok=True)

DARK_BG = "#0f0f1a"
CARD_BG = "#1a1a2e"
ACCENT = "#e94560"
ACCENT2 = "#0f3460"
TEAL = "#00d2d3"
GOLD = "#f5a623"
PURPLE = "#533483"
PALETTE = [ACCENT, ACCENT2, PURPLE, GOLD, TEAL, "#6c5ce7", "#fd79a8", "#00b894"]

plt.rcParams.update({
    "figure.facecolor": DARK_BG, "axes.facecolor": CARD_BG,
    "axes.edgecolor": "#333", "axes.labelcolor": "#ddd",
    "text.color": "#eee", "xtick.color": "#aaa", "ytick.color": "#aaa",
    "grid.color": "#222", "grid.alpha": 0.5, "figure.dpi": 130,
    "font.size": 10, "legend.facecolor": CARD_BG, "legend.edgecolor": "#333",
})

def main():
    df = pd.read_csv(DATA, parse_dates=["Date"])
    print(f"Loaded: {df.shape[0]:,} rows\n")

    # ── Key Metrics ──
    total_rev = df["Total Amount"].sum()
    total_orders = len(df)
    avg_ticket = df["Total Amount"].mean()
    unique_items = df["Item"].nunique()
    top_item = df.groupby("Item")["Total Amount"].sum().idxmax()
    top_loc = df.groupby("Store Location")["Total Amount"].sum().idxmax()

    # ═══════════════════════════════════════════════════════════════
    # Create Multi-Panel Dashboard Figure
    # ═══════════════════════════════════════════════════════════════
    fig = plt.figure(figsize=(22, 16))
    gs = GridSpec(3, 3, figure=fig, hspace=0.35, wspace=0.3)
    fig.patch.set_facecolor(DARK_BG)

    # Title
    fig.text(0.5, 0.97, "CAFE SALES ANALYTICS DASHBOARD",
             fontsize=26, fontweight="bold", ha="center", va="top",
             color="#fff", fontstyle="normal")
    fig.text(0.5, 0.945, f"Total Revenue: ${total_rev:,.0f}  |  Orders: {total_orders:,}  |  "
             f"Avg Ticket: ${avg_ticket:.2f}  |  Top Item: {top_item}  |  Top Location: {top_loc}",
             fontsize=12, ha="center", va="top", color="#aaa")

    # ── Panel 1: Monthly Revenue Trend (top-left, spans 2 cols) ──
    ax1 = fig.add_subplot(gs[0, :2])
    monthly = df.groupby(df["Date"].dt.to_period("M"))["Total Amount"].sum().reset_index()
    monthly["Date"] = monthly["Date"].dt.to_timestamp()
    ax1.fill_between(monthly["Date"], monthly["Total Amount"], alpha=0.3, color=ACCENT)
    ax1.plot(monthly["Date"], monthly["Total Amount"], color=ACCENT, linewidth=2.5, marker="o", markersize=4)
    ax1.set_title("Monthly Revenue Trend", fontweight="bold", fontsize=13, pad=10)
    ax1.set_ylabel("Revenue ($)")
    ax1.tick_params(axis="x", rotation=30)

    # ── Panel 2: Payment Donut (top-right) ──
    ax2 = fig.add_subplot(gs[0, 2])
    pay = df["Payment Method"].value_counts()
    wedges, texts, autotexts = ax2.pie(
        pay.values, labels=pay.index, autopct="%1.1f%%",
        colors=PALETTE[:len(pay)], startangle=90,
        wedgeprops={"edgecolor": DARK_BG, "linewidth": 2},
        textprops={"fontsize": 9, "color": "#eee"})
    centre = plt.Circle((0,0), 0.55, fc=DARK_BG)
    ax2.add_patch(centre)
    ax2.set_title("Payment Methods", fontweight="bold", fontsize=13, pad=10)
    for t in autotexts:
        t.set_fontsize(8)
        t.set_fontweight("bold")

    # ── Panel 3: Top Items (middle-left) ──
    ax3 = fig.add_subplot(gs[1, 0])
    items = df.groupby("Item")["Total Amount"].sum().sort_values(ascending=True).tail(10)
    colors_items = plt.cm.RdYlBu_r(np.linspace(0.3, 0.8, len(items)))
    ax3.barh(items.index, items.values, color=colors_items, edgecolor="#333", linewidth=0.5)
    ax3.set_title("Top 10 Items by Revenue", fontweight="bold", fontsize=13, pad=10)
    ax3.set_xlabel("Revenue ($)")

    # ── Panel 4: Location Revenue (middle-center) ──
    ax4 = fig.add_subplot(gs[1, 1])
    locs = df.groupby("Store Location")["Total Amount"].sum().sort_values(ascending=False)
    ax4.bar(range(len(locs)), locs.values, color=PALETTE[:len(locs)], edgecolor="#333")
    ax4.set_xticks(range(len(locs)))
    ax4.set_xticklabels(locs.index, rotation=45, ha="right", fontsize=8)
    ax4.set_title("Revenue by Location", fontweight="bold", fontsize=13, pad=10)
    ax4.set_ylabel("Revenue ($)")

    # ── Panel 5: Day of Week (middle-right) ──
    ax5 = fig.add_subplot(gs[1, 2])
    dow_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    dow = df.groupby("Day of Week")["Total Amount"].sum().reindex(dow_order)
    colors_dow = [ACCENT if d in ["Saturday","Sunday"] else ACCENT2 for d in dow_order]
    ax5.bar(range(7), dow.values, color=colors_dow, edgecolor="#333")
    ax5.set_xticks(range(7))
    ax5.set_xticklabels(["Mon","Tue","Wed","Thu","Fri","Sat","Sun"], fontsize=9)
    ax5.set_title("Revenue by Day of Week", fontweight="bold", fontsize=13, pad=10)
    ax5.set_ylabel("Revenue ($)")

    # ── Panel 6: Heatmap (bottom-left, spans 2 cols) ──
    ax6 = fig.add_subplot(gs[2, :2])
    hm = df.pivot_table(values="Total Amount", index="Day of Week",
                         columns=df["Date"].dt.month_name(), aggfunc="mean")
    month_order = ["January","February","March","April","May","June",
                   "July","August","September","October","November","December"]
    existing = [m for m in month_order if m in hm.columns]
    hm = hm.reindex(columns=existing, index=dow_order)
    sns.heatmap(hm, annot=True, fmt=".0f", cmap="YlOrRd", linewidths=0.5,
                linecolor="#222", ax=ax6, cbar_kws={"shrink":0.7})
    ax6.set_title("Avg Revenue: Day × Month", fontweight="bold", fontsize=13, pad=10)
    ax6.set_ylabel("")

    # ── Panel 7: Category Split (bottom-right) ──
    ax7 = fig.add_subplot(gs[2, 2])
    drinks = ["Espresso","Cappuccino","Latte","Americano","Mocha",
              "Hot Chocolate","Green Tea","Chai Latte","Iced Coffee","Smoothie"]
    df["Category"] = df["Item"].apply(lambda x: "Beverages" if x in drinks else "Food")
    cat = df.groupby("Category")["Total Amount"].sum()
    ax7.pie(cat.values, labels=cat.index, autopct="%1.1f%%",
            colors=[TEAL, GOLD], startangle=90,
            wedgeprops={"edgecolor": DARK_BG, "linewidth": 2},
            textprops={"fontsize": 11, "color": "#eee"})
    ax7.set_title("Beverages vs Food", fontweight="bold", fontsize=13, pad=10)

    # ── Save Dashboard PNG ──
    dashboard_png = os.path.join(REPORTS, "dashboard.png")
    fig.savefig(dashboard_png, dpi=160, bbox_inches="tight", facecolor=DARK_BG)
    print(f"Saved: dashboard.png")

    # ── Convert to base64 for HTML ──
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=130, bbox_inches="tight", facecolor=DARK_BG)
    plt.close(fig)
    img_b64 = base64.b64encode(buf.getvalue()).decode("utf-8")

    # ═══════════════════════════════════════════════════════════════
    # Generate HTML Dashboard
    # ═══════════════════════════════════════════════════════════════
    # Collect all report images
    report_images = sorted([f for f in os.listdir(REPORTS) if f.endswith(".png") and f.startswith("03_")])
    img_sections = ""
    for img_file in report_images:
        img_path = os.path.join(REPORTS, img_file)
        with open(img_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("utf-8")
        title = img_file.replace("03_", "").replace(".png", "").replace("_", " ").title()
        # Remove leading numbers
        parts = title.split(" ", 1)
        if parts[0].isdigit() and len(parts) > 1:
            title = parts[1]
        img_sections += f"""
        <div class="chart-card">
            <h3>{title}</h3>
            <img src="data:image/png;base64,{b64}" alt="{title}">
        </div>
        """

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Cafe Sales Analytics Dashboard</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap" rel="stylesheet">
    <style>
        * {{ margin:0; padding:0; box-sizing:border-box; }}
        body {{ font-family:'Inter',sans-serif; background:{DARK_BG}; color:#eee; }}
        .header {{
            background: linear-gradient(135deg, {CARD_BG}, {ACCENT2});
            padding: 40px 20px; text-align:center;
            border-bottom: 3px solid {ACCENT};
        }}
        .header h1 {{ font-size:2.2rem; font-weight:700; letter-spacing:2px; }}
        .header p {{ color:#aaa; margin-top:8px; font-size:0.95rem; }}
        .metrics {{
            display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr));
            gap:20px; padding:30px 40px; max-width:1400px; margin:0 auto;
        }}
        .metric-card {{
            background:{CARD_BG}; border-radius:12px; padding:24px;
            text-align:center; border:1px solid #333;
            transition: transform 0.2s, box-shadow 0.2s;
        }}
        .metric-card:hover {{
            transform:translateY(-4px);
            box-shadow: 0 8px 25px rgba(233,69,96,0.3);
        }}
        .metric-card .value {{ font-size:1.8rem; font-weight:700; color:{ACCENT}; }}
        .metric-card .label {{ font-size:0.85rem; color:#888; margin-top:4px; text-transform:uppercase; letter-spacing:1px; }}
        .dashboard-img {{
            max-width:1400px; margin:30px auto; padding:0 40px; text-align:center;
        }}
        .dashboard-img img {{ width:100%; border-radius:12px; border:1px solid #333; }}
        .charts-grid {{
            display:grid; grid-template-columns:repeat(auto-fit,minmax(500px,1fr));
            gap:24px; padding:30px 40px; max-width:1400px; margin:0 auto;
        }}
        .chart-card {{
            background:{CARD_BG}; border-radius:12px; padding:20px;
            border:1px solid #333; transition: transform 0.2s;
        }}
        .chart-card:hover {{ transform:translateY(-2px); box-shadow: 0 6px 20px rgba(0,0,0,0.4); }}
        .chart-card h3 {{ font-size:1rem; color:{ACCENT}; margin-bottom:12px; }}
        .chart-card img {{ width:100%; border-radius:8px; }}
        .footer {{
            text-align:center; padding:30px; color:#555; font-size:0.8rem;
            border-top:1px solid #222; margin-top:40px;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>CAFE SALES ANALYTICS</h1>
        <p>Data Cleaning & Visualization Project — Comprehensive Dashboard</p>
    </div>
    <div class="metrics">
        <div class="metric-card">
            <div class="value">${total_rev:,.0f}</div>
            <div class="label">Total Revenue</div>
        </div>
        <div class="metric-card">
            <div class="value">{total_orders:,}</div>
            <div class="label">Total Orders</div>
        </div>
        <div class="metric-card">
            <div class="value">${avg_ticket:.2f}</div>
            <div class="label">Avg Ticket</div>
        </div>
        <div class="metric-card">
            <div class="value">{unique_items}</div>
            <div class="label">Unique Items</div>
        </div>
        <div class="metric-card">
            <div class="value">{top_item}</div>
            <div class="label">Top Item</div>
        </div>
        <div class="metric-card">
            <div class="value">{top_loc}</div>
            <div class="label">Top Location</div>
        </div>
    </div>
    <div class="dashboard-img">
        <h2 style="margin-bottom:16px;color:#fff;">Combined Dashboard</h2>
        <img src="data:image/png;base64,{img_b64}" alt="Dashboard">
    </div>
    <h2 style="text-align:center;margin:30px 0 10px;color:#fff;">Detailed Charts</h2>
    <div class="charts-grid">
        {img_sections}
    </div>
    <div class="footer">
        <p>Generated with Python • Pandas • Matplotlib • Seaborn</p>
    </div>
</body>
</html>"""

    html_path = os.path.join(REPORTS, "dashboard.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Saved: dashboard.html")
    print(f"\nDashboard complete! Open reports/dashboard.html in your browser.")

if __name__ == "__main__":
    main()
