"""
Telco Customer Churn Analysis
-----------------------------
Business question: Why are customers leaving, and which customers are at risk?

Steps:
  1. Load raw data
  2. Clean data (fix TotalCharges, convert types)
  3. Create new columns (tenure group, churn flag, number of services)
  4. Analyse churn by key segments
  5. Save charts + cleaned CSV (used in SQL and Power BI)

Run from the project root:  python python/churn_analysis.py
"""

import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "telco_customer_churn_raw.csv")
CLEAN = os.path.join(ROOT, "data", "telco_customer_churn_clean.csv")
IMG = os.path.join(ROOT, "images")
os.makedirs(IMG, exist_ok=True)

# ---------------------------------------------------------------
# 1. Load
# ---------------------------------------------------------------
df = pd.read_csv(RAW)
print("Raw shape:", df.shape)
print("Duplicate customer IDs:", df["customerID"].duplicated().sum())

# ---------------------------------------------------------------
# 2. Clean
# ---------------------------------------------------------------
# TotalCharges is stored as text and has blank values (" ").
df["TotalCharges"] = pd.to_numeric(df["TotalCharges"].str.strip(), errors="coerce")
blank_rows = df["TotalCharges"].isna().sum()
print("Blank TotalCharges:", blank_rows,
      "| tenure of those rows:", df.loc[df["TotalCharges"].isna(), "tenure"].unique())
# These are brand-new customers (tenure = 0) who have not been billed yet -> 0
df["TotalCharges"] = df["TotalCharges"].fillna(0)

# SeniorCitizen is 0/1 while every other yes/no column is text -> make consistent
df["SeniorCitizen"] = df["SeniorCitizen"].map({0: "No", 1: "Yes"})

# ---------------------------------------------------------------
# 3. New columns (feature engineering)
# ---------------------------------------------------------------
df["ChurnFlag"] = (df["Churn"] == "Yes").astype(int)

bins = [-1, 12, 24, 48, 72]
labels = ["0-12 months", "13-24 months", "25-48 months", "49-72 months"]
df["TenureGroup"] = pd.cut(df["tenure"], bins=bins, labels=labels)

service_cols = ["PhoneService", "MultipleLines", "InternetService", "OnlineSecurity",
                "OnlineBackup", "DeviceProtection", "TechSupport",
                "StreamingTV", "StreamingMovies"]
df["NumServices"] = df[service_cols].apply(
    lambda row: sum(v not in ("No", "No internet service", "No phone service") for v in row),
    axis=1)

df.to_csv(CLEAN, index=False)
print("Clean file saved:", CLEAN)

# ---------------------------------------------------------------
# 4. Analysis
# ---------------------------------------------------------------
def churn_by(col):
    t = (df.groupby(col, observed=True)
           .agg(customers=("ChurnFlag", "size"),
                churned=("ChurnFlag", "sum"),
                lost_monthly_revenue=("MonthlyCharges",
                                      lambda s: s[df.loc[s.index, "ChurnFlag"] == 1].sum()))
           .assign(churn_rate_pct=lambda x: (100 * x.churned / x.customers).round(1)))
    return t.sort_values("churn_rate_pct", ascending=False)

total = len(df)
churned = df["ChurnFlag"].sum()
lost_rev = df.loc[df.ChurnFlag == 1, "MonthlyCharges"].sum()
total_rev = df["MonthlyCharges"].sum()

print("\n=== KPIs ===")
print(f"Total customers         : {total}")
print(f"Churned customers       : {churned}")
print(f"Churn rate              : {100*churned/total:.1f}%")
print(f"Monthly revenue lost    : ${lost_rev:,.0f} ({100*lost_rev/total_rev:.1f}% of monthly revenue)")
print(f"Avg monthly charge churned vs stayed: "
      f"${df.loc[df.ChurnFlag==1,'MonthlyCharges'].mean():.2f} vs "
      f"${df.loc[df.ChurnFlag==0,'MonthlyCharges'].mean():.2f}")

for col in ["Contract", "TenureGroup", "InternetService", "PaymentMethod",
            "TechSupport", "OnlineSecurity", "SeniorCitizen", "PaperlessBilling",
            "NumServices"]:
    print(f"\n--- Churn by {col} ---")
    print(churn_by(col).to_string())

# High-risk segment: month-to-month + fiber optic + no tech support
risk = df[(df.Contract == "Month-to-month") &
          (df.InternetService == "Fiber optic") &
          (df.TechSupport == "No")]
print("\n=== High-risk segment (Month-to-month + Fiber optic + No tech support) ===")
print(f"Customers: {len(risk)} ({100*len(risk)/total:.1f}% of base)")
print(f"Churn rate: {100*risk.ChurnFlag.mean():.1f}%")
print(f"Share of all churners: {100*risk.ChurnFlag.sum()/churned:.1f}%")
active_risk = risk[risk.ChurnFlag == 0]
print(f"Still-active customers in this segment: {len(active_risk)} "
      f"paying ${active_risk.MonthlyCharges.sum():,.0f}/month")

# ---------------------------------------------------------------
# 5. Charts
# ---------------------------------------------------------------
BLUE, RED, GREY = "#2b6cb0", "#c53030", "#a0aec0"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False,
                     "axes.spines.right": False})

def bar_chart(col, title, fname, order=None):
    t = churn_by(col)
    if order is not None:
        t = t.reindex(order)
    avg = 100 * churned / total
    colors = [RED if v > avg else BLUE for v in t.churn_rate_pct]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    names = [str(i).replace(" (", "\n(") for i in t.index]
    bars = ax.bar(names, t.churn_rate_pct, color=colors)
    ax.axhline(avg, color=GREY, ls="--", lw=1)
    ax.text(len(t) - 0.5, avg + 1, f"Overall {avg:.1f}%", ha="right", color="#4a5568")
    for b, v in zip(bars, t.churn_rate_pct):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.8, f"{v}%", ha="center")
    ax.set_ylabel("Churn rate (%)")
    ax.set_title(title, loc="left", fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(IMG, fname), dpi=120)
    plt.close()

bar_chart("Contract", "Month-to-month customers churn the most", "01_churn_by_contract.png",
          ["Month-to-month", "One year", "Two year"])
bar_chart("TenureGroup", "New customers (first year) are most likely to leave",
          "02_churn_by_tenure.png", labels)
bar_chart("InternetService", "Fiber optic customers churn more than DSL",
          "03_churn_by_internet.png", ["Fiber optic", "DSL", "No"])
bar_chart("PaymentMethod", "Electronic check users churn the most",
          "04_churn_by_payment.png")
bar_chart("TechSupport", "Customers without tech support churn more",
          "05_churn_by_techsupport.png", ["No", "Yes", "No internet service"])

# Monthly charges distribution
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.hist(df.loc[df.ChurnFlag == 0, "MonthlyCharges"], bins=30, alpha=0.6, color=BLUE, label="Stayed")
ax.hist(df.loc[df.ChurnFlag == 1, "MonthlyCharges"], bins=30, alpha=0.7, color=RED, label="Churned")
ax.set_xlabel("Monthly charges ($)")
ax.set_ylabel("Customers")
ax.set_title("Churned customers cluster at higher monthly charges", loc="left", fontweight="bold")
ax.legend(frameon=False)
plt.tight_layout()
plt.savefig(os.path.join(IMG, "06_monthly_charges.png"), dpi=120)
plt.close()

print("\nCharts saved to", IMG)
