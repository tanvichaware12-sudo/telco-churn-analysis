-- =============================================================
-- Telco Customer Churn Analysis  (MySQL 8)
-- Business question: Why are customers leaving, and who is at risk?
-- Input: data/telco_customer_churn_clean.csv (made by python/churn_analysis.py)
-- =============================================================

-- CREATE DATABASE IF NOT EXISTS telco_churn;
-- USE telco_churn;

-- DROP TABLE IF EXISTS customers;
-- CREATE TABLE customers (
--     customerID        VARCHAR(20) PRIMARY KEY,
--     gender            VARCHAR(10),
--     SeniorCitizen     VARCHAR(5),
--     Partner           VARCHAR(5),
--     Dependents        VARCHAR(5),
--     tenure            INT,
--     PhoneService      VARCHAR(5),
--     MultipleLines     VARCHAR(25),
--     InternetService   VARCHAR(20),
--     OnlineSecurity    VARCHAR(25),
--     OnlineBackup      VARCHAR(25),
--     DeviceProtection  VARCHAR(25),
--     TechSupport       VARCHAR(25),
--     StreamingTV       VARCHAR(25),
--     StreamingMovies   VARCHAR(25),
--     Contract          VARCHAR(20),
--     PaperlessBilling  VARCHAR(5),
--     PaymentMethod     VARCHAR(30),
--     MonthlyCharges    DECIMAL(8,2),
--     TotalCharges      DECIMAL(10,2),
--     Churn             VARCHAR(5),
--     ChurnFlag         TINYINT,
--     TenureGroup       VARCHAR(20),
--     NumServices       INT
-- );

-- Easiest way: MySQL Workbench > right-click table > Table Data Import Wizard.
-- Or (if local_infile is enabled):
-- LOAD DATA LOCAL INFILE 'data/telco_customer_churn_clean.csv'
-- INTO TABLE customers
-- FIELDS TERMINATED BY ',' ENCLOSED BY '"'
-- LINES TERMINATED BY '\n'
-- IGNORE 1 ROWS;

-- -------------------------------------------------------------
-- Q1. Overall KPIs: customers, churned, churn rate, revenue lost
-- -------------------------------------------------------------
SELECT
    COUNT(*)                                            AS total_customers,
    SUM(ChurnFlag)                                      AS churned_customers,
    ROUND(100 * AVG(ChurnFlag), 1)                      AS churn_rate_pct,
    ROUND(SUM(CASE WHEN ChurnFlag = 1 THEN MonthlyCharges END), 0) AS monthly_revenue_lost,
    ROUND(100 * SUM(CASE WHEN ChurnFlag = 1 THEN MonthlyCharges END)
              / SUM(MonthlyCharges), 1)                 AS pct_revenue_lost
FROM customers;

-- -------------------------------------------------------------
-- Q2. Churn rate by contract type
-- -------------------------------------------------------------
SELECT Contract,
       COUNT(*)                       AS customers,
       SUM(ChurnFlag)                 AS churned,
       ROUND(100 * AVG(ChurnFlag), 1) AS churn_rate_pct
FROM customers
GROUP BY Contract
ORDER BY churn_rate_pct DESC;

-- -------------------------------------------------------------
-- Q3. Churn rate by tenure group (how long they've been a customer)
-- -------------------------------------------------------------
SELECT TenureGroup,
       COUNT(*)                       AS customers,
       SUM(ChurnFlag)                 AS churned,
       ROUND(100 * AVG(ChurnFlag), 1) AS churn_rate_pct
FROM customers
GROUP BY TenureGroup
ORDER BY MIN(tenure);

-- -------------------------------------------------------------
-- Q4. Churn rate by internet service
-- -------------------------------------------------------------
SELECT InternetService,
       COUNT(*)                       AS customers,
       ROUND(100 * AVG(ChurnFlag), 1) AS churn_rate_pct,
       ROUND(AVG(MonthlyCharges), 2)  AS avg_monthly_charge
FROM customers
GROUP BY InternetService
ORDER BY churn_rate_pct DESC;

-- -------------------------------------------------------------
-- Q5. Churn rate by payment method
-- -------------------------------------------------------------
SELECT PaymentMethod,
       COUNT(*)                       AS customers,
       ROUND(100 * AVG(ChurnFlag), 1) AS churn_rate_pct
FROM customers
GROUP BY PaymentMethod
ORDER BY churn_rate_pct DESC;

-- -------------------------------------------------------------
-- Q6. Does tech support / online security reduce churn?
-- -------------------------------------------------------------
SELECT TechSupport, OnlineSecurity,
       COUNT(*)                       AS customers,
       ROUND(100 * AVG(ChurnFlag), 1) AS churn_rate_pct
FROM customers
WHERE InternetService <> 'No'
GROUP BY TechSupport, OnlineSecurity
ORDER BY churn_rate_pct DESC;

-- -------------------------------------------------------------
-- Q7. Average monthly charge: churned vs stayed
-- -------------------------------------------------------------
SELECT Churn,
       ROUND(AVG(MonthlyCharges), 2) AS avg_monthly_charge,
       ROUND(AVG(tenure), 1)         AS avg_tenure_months
FROM customers
GROUP BY Churn;

-- -------------------------------------------------------------
-- Q8. Senior citizens vs others
-- -------------------------------------------------------------
SELECT SeniorCitizen,
       COUNT(*)                       AS customers,
       ROUND(100 * AVG(ChurnFlag), 1) AS churn_rate_pct
FROM customers
GROUP BY SeniorCitizen;

-- -------------------------------------------------------------
-- Q9. Contract x Internet service (where is churn concentrated?)
-- -------------------------------------------------------------
SELECT Contract, InternetService,
       COUNT(*)                       AS customers,
       ROUND(100 * AVG(ChurnFlag), 1) AS churn_rate_pct
FROM customers
GROUP BY Contract, InternetService
HAVING COUNT(*) >= 100
ORDER BY churn_rate_pct DESC;

-- -------------------------------------------------------------
-- Q10. High-risk segment: month-to-month + fiber optic + no tech support
--      How many are STILL ACTIVE and how much revenue do they bring?
-- -------------------------------------------------------------
SELECT
    COUNT(*)                                             AS segment_customers,
    ROUND(100 * AVG(ChurnFlag), 1)                       AS segment_churn_rate_pct,
    SUM(CASE WHEN ChurnFlag = 0 THEN 1 ELSE 0 END)       AS still_active,
    ROUND(SUM(CASE WHEN ChurnFlag = 0 THEN MonthlyCharges ELSE 0 END), 0)
                                                         AS active_monthly_revenue_at_risk
FROM customers
WHERE Contract = 'Month-to-month'
  AND InternetService = 'Fiber optic'
  AND TechSupport = 'No';

-- -------------------------------------------------------------
-- Q11. (Window function) Rank payment methods by churn rate
--      within each contract type
-- -------------------------------------------------------------
WITH seg AS (
    SELECT Contract, PaymentMethod,
           COUNT(*)                       AS customers,
           ROUND(100 * AVG(ChurnFlag), 1) AS churn_rate_pct
    FROM customers
    GROUP BY Contract, PaymentMethod
)
SELECT *,
       RANK() OVER (PARTITION BY Contract ORDER BY churn_rate_pct DESC) AS risk_rank
FROM seg
ORDER BY Contract, risk_rank;

-- -------------------------------------------------------------
-- Q12. Top 10 highest-paying active customers on month-to-month
--      (priority list for the retention team)
-- -------------------------------------------------------------
SELECT customerID, tenure, InternetService, MonthlyCharges, PaymentMethod
FROM customers
WHERE ChurnFlag = 0
  AND Contract = 'Month-to-month'
ORDER BY MonthlyCharges DESC
LIMIT 10;
