# ISM2411 Lab 15 - Aggregate & Chart: Capstone Warm-up
# Sydney Green
# Run with: python3 aggregate.py
#
# Self-Assessment
# 1. Key finding in 10 seconds? Q1 (sorted bars, top region labeled with its dollar value) and Q4 (sorted horizontal
#    bars) pass that test because the sort order shows the ranking immediately. Q2 mostly passes (markers + a dashed
#    average line show which months are above or below normal), but the title only says "Monthly Revenue" and a
#    stranger would have to hunt for the peak, so I would change the title to state the finding and annotate the peak
#    month. Q3 is the weakest: a histogram needs a second to read, and it needs median/mean lines drawn on it
#    (I added them) so the "mean is pulled right of the median" point is visible without reading any text.
# 2. Findings as numbers with context (the numbers come from the printed output of this script):
#    Q1: The South drove $608,438 in revenue, which is 29% above the average region total of $472,904 (average
#        across the 4 named regions; 'Unknown' excluded because it is a cleaning label, not a real region).
#    Q2: December was the peak month at $204,013, which is 26.8% above the monthly average of $160,922.
#    Q3: The median order was $145 and the mean was $413, so the mean is about 2.8x the median because a few very
#        large orders (up to $15,444) pull it right.
# 3. What felt unclear: the negative revenue rows (returns) from Lab 14. I kept them because they are real money going
#    back out, which means "revenue" here is really net revenue, but it makes the left tail of the histogram and
#    some totals harder to explain. I also was unsure whether the 'Unknown' region should appear in Q1. I kept it in
#    the chart (dropping it would hide money) but excluded it from the "average region" comparison. For the capstone
#    I want to decide these rules early and write them down.

import pandas as pd
import matplotlib

matplotlib.use("Agg")  # save PNGs without opening windows
import matplotlib.pyplot as plt
import seaborn as sns

df = pd.read_csv("data/clean_sales.csv")
# parse the date first so .dt works (read_csv gives plain text)
df["order_date"] = pd.to_datetime(df["order_date"])
print(f"Loaded {len(df):,} rows\n")

BLUE = "#2a6f97"
GREY = "#b8c0c8"
ORANGE = "#e07a1f"


# =====================================================================
# Q1: Revenue by region
# Business question: Which region brings in the most revenue?
# =====================================================================
region_rev = (
    df.groupby("region")["revenue"].sum().reset_index().sort_values("revenue", ascending=False)
)
print("--- Q1: Revenue by region ---")
print(region_rev, "\n")

fig, ax = plt.subplots(figsize=(8, 5))
# top region in a strong color, the rest muted, so the answer stands out
colors = [BLUE if i == 0 else GREY for i in range(len(region_rev))]
bars = ax.bar(region_rev["region"], region_rev["revenue"], color=colors)
ax.bar_label(bars, labels=[f"${v:,.0f}" for v in region_rev["revenue"]], padding=3)
ax.set_title("Total Revenue by Region (2025)")
ax.set_xlabel("Region")
ax.set_ylabel("Total Revenue ($)")
ax.yaxis.set_major_formatter(lambda v, _: f"${v/1e6:.1f}M")
ax.set_ylim(0, region_rev["revenue"].max() * 1.12)
fig.tight_layout()
fig.savefig("charts/q1_revenue_by_region.png", dpi=150)
plt.close(fig)

named = region_rev[region_rev["region"] != "Unknown"]
top = named.iloc[0]
avg_region = named["revenue"].mean()
print(
    f"Q1 finding: {top['region']} is the top region at ${top['revenue']:,.0f}, "
    f"{(top['revenue'] / avg_region - 1) * 100:.0f}% above the average region (${avg_region:,.0f}).\n"
)
# Q1 sentence: The South is the top region with $608,438 in revenue.


# =====================================================================
# Q2: Monthly revenue trend
# Business question: When during the year is revenue strongest?
# =====================================================================
df["month"] = df["order_date"].dt.month
monthly = df.groupby("month")["revenue"].sum().reset_index()
print("--- Q2: Monthly revenue ---")
print(monthly, "\n")

fig, ax = plt.subplots(figsize=(9, 5))
ax.plot(monthly["month"], monthly["revenue"], marker="o", color=BLUE, linewidth=2)
avg_month = monthly["revenue"].mean()
ax.axhline(avg_month, color=ORANGE, linestyle="--", label=f"Monthly average (${avg_month:,.0f})")
ax.set_xticks(range(1, 13))
ax.set_xticklabels(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
ax.set_title("Monthly Revenue, 2025")
ax.set_xlabel("Month")
ax.set_ylabel("Total Revenue ($)")
ax.yaxis.set_major_formatter(lambda v, _: f"${v/1000:,.0f}K")
ax.legend()
fig.tight_layout()
fig.savefig("charts/q2_monthly_trend.png", dpi=150)
plt.close(fig)

peak = monthly.loc[monthly["revenue"].idxmax()]
print(
    f"Q2 finding: Month {int(peak['month'])} was the peak at ${peak['revenue']:,.0f}, "
    f"{(peak['revenue'] / avg_month - 1) * 100:.1f}% above the monthly average (${avg_month:,.0f}).\n"
)
# Q2 sentence: December was the peak month ($204,013), 26.8% above the average month.


# =====================================================================
# Q3: Order size distribution
# Business question: What does a typical order look like, and are there big outliers?
# =====================================================================
median_order = df["revenue"].median()
mean_order = df["revenue"].mean()
print("--- Q3: Order size ---")
print(f"Median order: ${median_order:,.2f}")
print(f"Mean order:   ${mean_order:,.2f}\n")

fig, ax = plt.subplots(figsize=(8, 5))
ax.hist(df["revenue"], bins=20, color=BLUE, edgecolor="white")
ax.axvline(median_order, color=ORANGE, linestyle="--", label=f"Median (${median_order:,.0f})")
ax.axvline(mean_order, color="black", linestyle=":", label=f"Mean (${mean_order:,.0f})")
ax.set_title("Distribution of Order Size (Revenue per Order)")
ax.set_xlabel("Order Revenue ($)")
ax.set_ylabel("Number of Orders")
ax.legend()
fig.tight_layout()
fig.savefig("charts/q3_order_distribution.png", dpi=150)
plt.close(fig)
# Q3 sentence: The distribution is strongly right-skewed (mean > median because a few very large orders pull the
# mean up), so an analyst should report the median as the "typical" order and use the mean only for total-revenue math.


# =====================================================================
# Q4: Custom question
# Business question: Which product categories drive the most revenue, and should we be
# prioritizing any of them for inventory and marketing?
# Chart choice: a horizontal bar chart, because I am comparing a total across 8 categories (categorical comparison)
# and the category names are long, which would overlap on a vertical axis. Sorted so the ranking reads top to bottom.
# A pie chart would be harder to compare across 8 slices.
# =====================================================================
cat_rev = df.groupby("product_category")["revenue"].sum().sort_values(ascending=True)
print("--- Q4: Revenue by product category ---")
print(cat_rev.sort_values(ascending=False), "\n")

fig, ax = plt.subplots(figsize=(8, 5.5))
colors = [BLUE if i >= len(cat_rev) - 3 else GREY for i in range(len(cat_rev))]  # highlight top 3
bars = ax.barh(cat_rev.index, cat_rev.values, color=colors)
ax.bar_label(bars, labels=[f"${v:,.0f}" for v in cat_rev.values], padding=3)
ax.set_title("Total Revenue by Product Category (Top 3 Highlighted)")
ax.set_xlabel("Total Revenue ($)")
ax.set_ylabel("Product Category")
ax.xaxis.set_major_formatter(lambda v, _: f"${v/1e6:.1f}M")
ax.set_xlim(0, cat_rev.max() * 1.15)
fig.tight_layout()
fig.savefig("charts/q4_custom.png", dpi=150)
plt.close(fig)

top3 = cat_rev.sort_values(ascending=False).head(3)
print(f"Q4 finding: top 3 categories ({', '.join(top3.index)}) make up {top3.sum() / cat_rev.sum() * 100:.0f}% of revenue.\n")


# =====================================================================
# Exercise 5: Seaborn version of Q1
# =====================================================================
fig, ax = plt.subplots(figsize=(8, 5))
sns.barplot(data=region_rev, x="region", y="revenue", color=BLUE, ax=ax)
ax.set_title("Total Revenue by Region (Seaborn)")
ax.set_xlabel("Region")
ax.set_ylabel("Total Revenue ($)")
fig.tight_layout()
fig.savefig("charts/q1_seaborn_version.png", dpi=150)
plt.close(fig)
# Seaborn difference: sns.barplot took the DataFrame and column names directly (data=, x=, y=), so there was no
# separate color list or bar loop, and the default styling (clean grid, nicer fonts) looked more polished with less
# code. The tradeoff is that highlighting just the top bar, adding dollar labels, and formatting the axis still
# needed matplotlib calls, so Seaborn saves code for the basic chart but not for custom touches.


# =====================================================================
# Exercise 6: Multiple aggregations with .agg()
# Business question: Which region has the most orders, and which has the highest average order value?
# =====================================================================
region_stats = df.groupby("region").agg(
    total_revenue=("revenue", "sum"),
    order_count=("order_id", "count"),
).reset_index()
region_stats["avg_order_value"] = region_stats["total_revenue"] / region_stats["order_count"]
print("--- Exercise 6: Region stats ---")
print(region_stats.sort_values("total_revenue", ascending=False).to_string(index=False), "\n")

most_orders = region_stats.loc[region_stats["order_count"].idxmax(), "region"]
best_aov = region_stats.loc[region_stats["avg_order_value"].idxmax(), "region"]
print(f"Most orders: {most_orders}. Highest average order value: {best_aov}.")
# Answer: South has the most orders (1,457), but North has the highest average order value ($458.74), so the
# region with the most orders is not the one with the biggest orders. Both columns are worth reading together.
