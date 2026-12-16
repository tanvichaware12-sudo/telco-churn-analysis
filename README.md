# 📉 Telco Customer Churn Analysis
![Dashboard Page 1](images/dashboard_page1.png.png)
![Dashboard Page 2](images/dashboard_page2.png.png)

**Tools:** Excel · SQL (MySQL) · Python (pandas, matplotlib) · Power BI
**Dataset:** [IBM Telco Customer Churn](https://www.kaggle.com/datasets/blastchar/telco-customer-churn): 7,043 customers, 21 columns

## 🎯 Business Problem
A telecom company is losing customers. Management wants to know:
1. **How big is the problem?** (churn rate, revenue lost)
2. **Which customers are leaving, and why?**
3. **Who is at risk right now, and what should we do?**

## 📌 Key Results
| KPI | Value |
|---|---|
| Total customers | 7,043 |
| Churned customers | 1,869 |
| **Churn rate** | **26.5%** |
| Monthly revenue lost to churn | **$139,131 (30.5% of monthly revenue)** |

## 🔍 Key Insights
1. **Contract type is the biggest driver.** Month-to-month customers churn at **42.7%**, compared with **11.3%** for one-year and **2.8%** for two-year contracts. Month-to-month customers make up **89%** of all churners (1,655 of 1,869).
2. **The first year is the danger zone.** Customers in their first 12 months churn at **47.4%**. After 4 years, churn drops to **9.5%**.
3. **Fiber optic customers churn more (41.9% vs 19.0% for DSL)** even though they pay the most (avg $91.50/month). This points to a price or quality problem.
4. **Support services reduce churn.** Customers with neither tech support nor online security churn at **49.0%**. Customers with both churn at only **9.0%**.
5. **Electronic check users churn at 45.3%**, about 3× more than customers on automatic card payments (15.2%).
6. **High-risk segment:** Month-to-month + Fiber optic + No tech support is **25.5% of customers** but **55.3% of all churners** (57.5% churn rate). **763 of them are still active, worth $65,381/month.**

## 💡 Recommendations
| # | Action | Why |
|---|---|---|
| 1 | Offer a discount or bonus for moving from month-to-month to a 1-year contract | Churn drops from 42.7% → 11.3% |
| 2 | Run a "first 12 months" onboarding program (welcome call, check-ins at 1, 3 and 6 months) | 47.4% churn in year one |
| 3 | Bundle free tech support or online security for 3 months for fiber customers | Customers with both services churn at 9% vs 49% |
| 4 | Encourage auto-pay with a small incentive | Auto-pay churn is ~15–17% vs 45% for e-check |
| 5 | Give the retention team the 763 active high-risk customers as a priority call list | $65K/month of revenue at risk |

## 📊 Charts
| | |
|---|---|
| ![](images/01_churn_by_contract.png) | ![](images/02_churn_by_tenure.png) |
| ![](images/03_churn_by_internet.png) | ![](images/04_churn_by_payment.png) |
| ![](images/05_churn_by_techsupport.png) | ![](images/06_monthly_charges.png) |

<!-- After building the dashboard, add: ![Dashboard](images/dashboard.png) -->

## 🛠️ Process
1. **Data cleaning (Python):** `TotalCharges` was stored as text and had 11 blank values. All 11 were brand-new customers (tenure = 0) who had not been billed yet, so I filled them with 0. I converted `SeniorCitizen` from 0/1 to Yes/No to match the other columns. I checked for duplicate customer IDs and found none.
2. **Feature engineering:** I created `ChurnFlag` (1/0), `TenureGroup` (4 buckets) and `NumServices` (count of subscribed services).
3. **SQL analysis:** I wrote 12 business queries using GROUP BY, CASE WHEN, HAVING, a CTE and a window function (`RANK() OVER`).
4. **Visualization:** I made charts with matplotlib and built a one-page Power BI dashboard with DAX measures.

## 📁 Project Structure
```
telco-churn-analysis/
├── data/
│   ├── telco_customer_churn_raw.csv     # original dataset
│   └── telco_customer_churn_clean.csv   # cleaned data
├── python/churn_analysis.py             # cleaning + analysis + charts
├── sql/churn_analysis.sql               # 12 business queries (MySQL)
├── powerbi/                             # Power BI dashboard
├── images/                              # charts + dashboard screenshots
└── README.md
```

## ▶️ How to Run
```bash
pip install pandas matplotlib
python python/churn_analysis.py
```
Then import `data/telco_customer_churn_clean.csv` into MySQL and run `sql/churn_analysis.sql`.

## ⚠️ Limitations
- The data is a single snapshot, so we can't see *when* each customer left or track trends over time.
- The analysis shows **association, not causation**. For example, fiber customers may churn because of price, service quality or competitor offers; the data can't tell us which.
- Next step: build a churn prediction model (logistic regression) to score every active customer.
