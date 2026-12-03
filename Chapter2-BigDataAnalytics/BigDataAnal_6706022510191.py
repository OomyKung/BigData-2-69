import pandas as pd              # pandas: load and analyse table data
import matplotlib.pyplot as plt  # matplotlib: draw the charts


# Print "name   value" lines
# title = heading text, rows = dictionary of {name: value}
def show_list(title, rows):
    print(f"\nOutput — {title}")        # \n = blank line before the heading
    for name, value in rows.items():    # go through each name/value pair
        print(f"{name:<28}{value}")     # <28 = pad the name to 28 characters so values line up


# Print a table with nice headers; formats = how each column looks
# table = pandas table, headers = column titles, formats = one pattern per column
def show_table(title, table, headers, formats):
    print(f"\nOutput — {title}")
    # reset_index() turns the row labels (e.g. Region) into a normal column
    # index=False hides the 0,1,2... row numbers
    # f.format turns a pattern such as "${:,.0f}" into a function that formats each cell
    print(table.reset_index().to_string(index=False, header=headers, formatters=[f.format for f in formats]))


# Format patterns used below:
#   {}        show as is
#   {:,}      thousands separator            12345 -> 12,345
#   {:,.0f}   separator, no decimals         1234.6 -> 1,235
#   {:.1f}    one decimal                    12.34 -> 12.3
#   {:.1%}    times 100 with a % sign        0.125 -> 12.5%


# ===== STEP 2: Load data (keep_default_na=False keeps "None" as text) =====
# parse_dates reads TransactionDate as a real date instead of text
df = pd.read_csv("dataset/retail_analytics.csv", parse_dates=["TransactionDate"], keep_default_na=False)
rows, columns = df.shape        # shape = (number of rows, number of columns)
duplicates = df.duplicated().sum()  # count rows that repeat an earlier row (only counted, not removed)

# New columns from date
df["Year"] = df["TransactionDate"].dt.year    # e.g. 2023
df["Month"] = df["TransactionDate"].dt.month  # 1 to 12
df["Quarter"] = "Q" + df["TransactionDate"].dt.quarter.astype(str)  # "Q1" to "Q4"

# Low profit = bottom 25% (1 = yes, 0 = no)
profit_q25 = df["Profit"].quantile(0.25)                   # 25% of rows have profit below this value
df["LowProfit"] = (df["Profit"] < profit_q25).astype(int)  # True/False turned into 1/0

# Print the summary of the loading step
show_list("Load and Prepare Data", {
    "Rows loaded": rows,
    "Columns": columns,
    # this counts the text "None" in PromotionType (means "no promotion"), not empty cells
    "Missing values": f'{(df["PromotionType"] == "None").sum()} (in PromotionType — "None" string, not actual NaN)',
    "Duplicate rows": duplicates,
    "Low-profit threshold": f"Profit < ${profit_q25:,.2f} (bottom 25th percentile)",
    "New derived columns": "Year, Month, Quarter, LowProfit",
})

# ===== STEP 3: Descriptive (what happened?) =====
# groupby puts rows with the same Region together; agg calculates one result per group
# each line reads: NewColumnName=("source column", "calculation")
region_stats = df.groupby("Region").agg(
    TotalRevenue=("Revenue", "sum"),
    TotalProfit=("Profit", "sum"),
    AvgMarginPct=("ProfitMarginPct", "mean"),   # mean = average
    Transactions=("TransactionID", "count"),    # count = number of sales
).sort_values("TotalRevenue", ascending=False)  # highest revenue first
show_table("Revenue & Profit by Region", region_stats,
           ["Region", "Total Revenue", "Total Profit", "Avg Margin %", "Transactions"],
           ["{}", "${:,.0f}", "${:,.0f}", "{:.1f}%", "{}"])

# Same idea, grouped by product category
cat_stats = df.groupby("ProductCategory").agg(
    TotalRevenue=("Revenue", "sum"),
    TotalUnits=("UnitsSold", "sum"),
    AvgPrice=("UnitPrice", "mean"),
).sort_values("TotalRevenue", ascending=False)
show_table("Top Product Categories by Revenue", cat_stats,
           ["Product Category", "Total Revenue", "Total Units Sold", "Avg Unit Price"],
           ["{}", "${:,.0f}", "{:,}", "${:,.2f}"])

# Headline numbers for the whole dataset
show_list("Overall Business KPIs", {
    "Total Transactions": len(df),                          # len = number of rows
    "Total Revenue": f"${df['Revenue'].sum():,.0f}",
    "Total Profit": f"${df['Profit'].sum():,.0f}",
    "Average Order Value": f"${df['Revenue'].mean():,.0f}",  # average revenue per transaction
    "Avg Profit Margin": f"{df['ProfitMarginPct'].mean():.1f}%",
    "Avg Customer Satisfaction": f"{df['SatisfactionScore'].mean():.2f} / 5.0",
    "Top Revenue Category": cat_stats.index[0],  # first row after sort
    "Top Revenue Region": region_stats.index[0],
})

# ===== STEP 4: Diagnostic (why did it happen?) =====
# Compare the averages of low-profit sales (1) against all other sales (0)
lp_stats = df.groupby("LowProfit")[
    ["Revenue", "Profit", "ProfitMarginPct", "DiscountPct", "ReturnRate", "DaysToShip"]
].mean().rename(index={0: "Normal Profit", 1: "Low Profit"})  # readable names instead of 0/1
show_table("Low-Profit vs Normal-Profit Comparison", lp_stats,
           ["Group", "Avg Revenue", "Avg Profit", "Profit Margin", "Discount %", "Return Rate", "Days to Ship"],
           ["{}", "${:,.0f}", "${:,.0f}", "{:.1f}%", "{:.1%}", "{:.1%}", "{:.1f} days"])

# How does each promotion type perform?
promo = df.groupby("PromotionType").agg(
    AvgProfit=("Profit", "mean"),
    AvgDiscount=("DiscountPct", "mean"),
    LowProfitRate=("LowProfit", "mean"),  # average of 1/0 = share of low-profit sales
    Count=("TransactionID", "count"),
).sort_values("AvgProfit", ascending=False)  # best promotion first
# rename only changes the label in this printout; promo itself stays the same
show_table("Promotion Type Analysis", promo.rename(index={"None": "None (No Promo)"}),
           ["Promotion Type", "Avg Profit", "Avg Discount", "Low-Profit Rate", "Count"],
           ["{}", "${:,.0f}", "{:.1%}", "{:.1%}", "{}"])

# Outliers (IQR method)
Q1, Q3 = df["Revenue"].quantile([0.25, 0.75])  # 25% and 75% points of revenue
IQR = Q3 - Q1                                  # spread of the middle half of the data
lower = Q1 - 1.5 * IQR                         # anything below this is unusually small
upper = Q3 + 1.5 * IQR                         # anything above this is unusually large
outliers = df[(df["Revenue"] < lower) | (df["Revenue"] > upper)]  # | means "or"
top3 = outliers["ProductCategory"].value_counts().head(3)  # 3 categories with the most outliers
show_list("Outlier Detection", {
    "IQR": f"${IQR:,.0f} (${Q3:,.0f} − ${Q1:,.0f})",
    # -lower flips the sign so the minus is printed before the $ (assumes lower is negative)
    "Lower fence": f"−${-lower:,.0f} ({(df['Revenue'] < lower).sum()} records below)",
    "Upper fence": f"${upper:,.0f}",
    "Outliers detected": f"{len(outliers)} transactions (${outliers['Revenue'].min():,.0f} – ${outliers['Revenue'].max():,.0f})",
    # join builds one line like "Name (5), Name (3), Name (2)"
    "Top outlier categories": ", ".join(f"{name} ({count})" for name, count in top3.items()),
})

# ===== STEP 5: Dashboard =====
# Each letter is one chart; "DD" means chart D is two boxes wide
# fig = the whole picture, ax["A"] ... ax["H"] = the individual charts
fig, ax = plt.subplot_mosaic("ABC;DDE;FGH", figsize=(16, 12))  # figsize = (width, height) in inches
fig.suptitle("Lab 1 — Descriptive & Diagnostic Analytics\nRetail Analytics Dataset (600 Transactions)",
             fontweight="bold")  # main title above all charts

# [::-1] flips the order so the biggest bar is on top
# Chart A: barh = horizontal bar chart
region_stats["TotalRevenue"][::-1].plot.barh(ax=ax["A"], color="#1565C0")
ax["A"].set(title="① Descriptive: Total Revenue by Region", xlabel="Revenue ($)")

# Chart B: head(6) keeps only the top 6 categories
cat_stats["TotalRevenue"].head(6)[::-1].plot.barh(ax=ax["B"], color="#0288D1")
ax["B"].set(title="② Descriptive: Revenue by Category (Top 6)", xlabel="Revenue ($)")

# Chart C: pie chart; autopct writes the percentage on each slice
# colors are used in slice order (most common label first), not matched to the label's meaning
df["SatisfactionLabel"].value_counts().plot.pie(
    ax=ax["C"], autopct="%.0f%%", colors=["#2E7D32", "#66BB6A", "#FDD835", "#EF6C00", "#C62828"])
ax["C"].set(title="③ Descriptive: Customer Satisfaction", ylabel="")  # ylabel="" removes the side text

# Chart D: pivot_table makes one row per month and one column per year (only years before 2024)
monthly = df[df["Year"] < 2024].pivot_table(index="Month", columns="Year", values="Revenue", aggfunc="sum")
monthly.plot(ax=ax["D"], marker="o", color=["#1565C0", "#E64A19"], grid=True)  # one line per year
ax["D"].set(title="④ Descriptive: Monthly Revenue Trend (2022 vs 2023)", ylabel="Revenue ($)")

# Chart E: average profit per promotion; the first color goes to the bottom (worst) bar
promo["AvgProfit"][::-1].plot.barh(ax=ax["E"], color=["#C62828"] + ["#388E3C"] * 4)  # red = worst
ax["E"].set(title="⑤ Diagnostic: Avg Profit by Promotion", xlabel="Avg Profit ($)")

# Chart F: percentage of low-profit sales in each customer segment
segment = df.groupby("CustomerSegment")["LowProfit"].mean() * 100  # * 100 turns share into %
segment.sort_values(ascending=False).plot.bar(ax=ax["F"], color="#E65100", rot=20)  # rot = tilt the labels
ax["F"].set(title="⑥ Diagnostic: Low-Profit Rate by Segment", ylabel="Low-Profit Rate (%)")

# Chart G: scatter plot, one dot per transaction
dot_colors = df["LowProfit"].map({1: "#C62828", 0: "#2E7D32"})  # red if low profit, green if not
ax["G"].scatter(df["DiscountPct"], df["Profit"], c=dot_colors, s=10, alpha=0.4)  # s = dot size, alpha = see-through
ax["G"].set(title="⑦ Diagnostic: Discount vs Profit (red = low)", xlabel="Discount %", ylabel="Profit ($)")

# Chart H: average satisfaction score for each sales channel
channel = df.groupby("Channel")["SatisfactionScore"].mean()
channel.sort_values(ascending=False).plot.bar(ax=ax["H"], color="#4A148C", rot=20)
ax["H"].set(title="⑧ Diagnostic: Avg Satisfaction by Channel", ylabel="Avg Score (1-5)", ylim=(0, 5))  # ylim = y-axis range

plt.tight_layout()  # adjust spacing so charts do not overlap
plt.show()          # open the window with the dashboard
