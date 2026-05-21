#  Price Gouging Detection Portal  
**Investigative Data Analytics Pipeline (ETL + SQL + Python)**

---

##  Project Overview

This project simulates how a Data Analyst at the New York State Office of the Attorney General (OAG) could identify **price gouging and fraudulent pricing behavior** during emergency situations.

Using a combination of **Python (ETL), SQL, and statistical analysis**, the system detects abnormal price increases and estimates financial harm to consumers.

The project is inspired by real-world investigative workflows used in consumer protection and economic justice cases.

---

##  Objectives

- Build a clean, reproducible **ETL pipeline**
- Create structured datasets from messy transactional data
- Detect abnormal pricing patterns using **statistical and rule-based methods**
- Support investigative analysis with **SQL queries and insights**

---

## 🛠️ Tech Stack

- Python (pandas, sqlite3)
- SQL (SQLite)
- Data Cleaning & ETL
- Basic Statistical Analysis
- Data Visualization (matplotlib)

---

##  Repository Structure
fraud-detection-project/
│
├── data/
│ └── raw_transactions.csv
│
├── reports/
│ ├── price_trends.png
│ └── seller_harm.png
│
├── etl_pipeline.py
├── fraud_detection.py
├── analysis.sql
├── visualize.py
├── README.md
---

##  ETL Pipeline (etl_pipeline.py)

The ETL pipeline processes raw transactional data and prepares it for analysis:

- Removes duplicate records
- Handles missing or inconsistent values
- Standardizes date formats
- Cleans product and seller names
- Loads cleaned data into a SQLite database

This ensures the dataset is reliable and suitable for investigative analysis.

---

##  Fraud Detection Logic (fraud_detection.py)

The system flags suspicious pricing behavior using two key methods:

### 1. Price Increase Detection
- Calculates percentage change in price over time
- Flags transactions where price increases exceed a defined threshold (e.g., 10% or higher)

### 2. Statistical Outlier Detection
- Computes Z-scores based on historical pricing
- Flags extreme deviations from normal pricing patterns

### 3. Consumer Harm Estimation
- Calculates financial impact using:
  

(Observed Price - Baseline Price) × Quantity


This helps estimate potential damages in an investigation.

---

##  SQL Analysis (analysis.sql)

Example queries used to support investigations:

```sql
-- Identify sellers with the most suspicious activity
SELECT seller_id, COUNT(*) AS flagged_cases
FROM price_flags
WHERE flag_gouging = 1
GROUP BY seller_id
ORDER BY flagged_cases DESC;

-- Regional pricing trends
SELECT region, AVG(price_change)
FROM clean_prices
GROUP BY region;
📈 Key Insights
A small number of sellers account for a large portion of suspicious pricing activity
Certain regions show higher volatility during simulated emergency periods
Specific product categories experience the most extreme price increases
📊 Visual Outputs

The project generates charts to support analysis:

Price Trends: Shows how prices change over time
Seller Harm: Ranks sellers by total estimated consumer harm

These visuals help communicate findings clearly to non-technical stakeholders.

 How to Run
1. Install dependencies
pip install pandas matplotlib
2. Run ETL pipeline
python etl_pipeline.py
3. Run fraud detection
python fraud_detection.py
4. Generate visualizations
python visualize.py
 Why This Project Matters

This project demonstrates skills directly relevant to investigative data analysis:

Cleaning and structuring messy real-world data
Building reproducible data pipelines
Applying analytical methods to detect anomalies
Communicating findings clearly through SQL and visualizations
