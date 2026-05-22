# ⚖️ Price Gouging Detection Portal: Investigative Data Analytics under NY GBL § 396-r

**An End-to-End Ingestion, ETL, and Statistical Flagging Pipeline for the Consumer Frauds & Protection Bureau**

---

## 🧠 Project Story & Executive Summary

During an abnormal market disruption—such as extreme weather events, public health crises, or power grid failures—unscrupulous merchants may exploit vulnerable communities by dramatically spiking the costs of essential goods. 

This project simulates how a **Data Analyst** in the **New York State Office of the Attorney General (OAG)** can systematically detect pricing anomalies and price-gouging patterns using consumer transactional datasets. 

Instead of a generic data analysis project, this system is custom-engineered to align with **New York State General Business Law § 396-r**. Under this statute, merchants are prohibited from charging "unconscionably excessive" prices for essential consumer goods (food, water, gasoline, medical supplies, hardware) during a declared State of Emergency. 
*   **The Legal Threshold:** A price increase **greater than 10%** over the historical pre-emergency baseline is flagged as a key indicator of a statutory violation.
*   **The Statistical Rigor:** The system calculates a **Z-Score** relative to pre-emergency price noise to isolate true predatory pricing from normal market volatility.
*   **The Restitution Metric:** The pipeline calculates **Excess Revenue (Consumer Harm)**, giving OAG lawyers the exact dollar amount needed for civil restitution and statutory penalties.

---

## 🛠️ System Architecture & Data Flow

This project is built using a clean, modular structure. Below is the workflow diagram mapping the ingestion, cleaning, database-modeling, analysis, and dashboard generation phases:

```mermaid
graph TD
    A[data_generator.py<br/>Generates Raw Messy CSV] -->|raw_transactions.csv| B[etl_pipeline.py<br/>Deduplication / Date Std / Price Imputation]
    B -->|Ingests clean records & baseline medians| C[(oag_investigation.db<br/>SQLite Database)]
    C -->|Reads tables: clean_prices & product_baselines| D[fraud_detection.py<br/>GBL § 396-r Flag / Z-Score / Harm Calculator]
    D -->|Writes flagged transactions| E[(price_gouging_flags table)]
    E -->|Queries evidence| F[analysis.sql<br/>Investigative Queries]
    E -->|Renders charts| G[visualize.py<br/>Matplotlib Evidence Charts]
    E -->|Serves UI| H[app.py<br/>Streamlit Interactive Dashboard]
    G -->|reports/price_trends.png & reports/seller_harm.png| H
```

---

## 📁 Repository Structure

```text
newyork/
│
├── data/
│   └── raw_transactions.csv          # Raw generated data with duplicates, missing values & anomalies
│
├── reports/
│   ├── price_trends.png              # Line chart: Gasoline price spikes (Gotham Gas vs. Fair Seller)
│   └── seller_harm.png               # Horizontal bar: Top sellers ranked by total overcharge ($)
│
├── data_generator.py                 # Injects dirty transactional records & emergency spikes
├── etl_pipeline.py                   # Data Ingestion, cleaning, median price imputation & DB writing
├── fraud_detection.py                # Core flagging engine (NY GBL § 396-r >10% & Z-Score >3.0 rules)
├── analysis.sql                      # Production-ready SQLite investigative queries
├── visualize.py                      # Renders publication-quality PNG charts for litigation reports
├── app.py                            # Streamlit Investigator Dashboard (Interactive UI & SQL sandbox)
├── requirements.txt                  # System dependencies
└── README.md                         # This file
```

---

## 🐍 Data Engineering & ETL Pipeline (`etl_pipeline.py`)

Raw consumer transaction logs are rarely pristine. The ETL pipeline implements defensive programming and data standardisation to ensure the evidence is court-admissible:

1.  **Deduplication:** Identifies and purges duplicate transactional rows (representing network retry logs or receipt printing glitches).
2.  **Product Casing & Whitespace Standardisation:** Cleans trailing spaces and inconsistent capitalizations (e.g. `"  gasoline "` and `"REGULAR UNLEADED GASOLINE"` are mapped to `"Regular Unleaded Gasoline (per gallon)"`).
3.  **Mixed-Date Parsing:** Handles mixed transaction timestamp representations (ISO `YYYY-MM-DD`, US `MM/DD/YYYY`, and European `DD-MM-YYYY`) and drops transactions with missing/corrupted dates.
4.  **Baseline Median Price Calculation:** Separates the timeline. Records prior to the declared **State of Emergency (Feb 10, 2026)** are grouped by `product_name` and `region` to compute the **historical fair median baseline**.
5.  **Scientific Price Imputation:** Missing price values in the receipt log are filled using the median historical baseline price for that specific product in that specific region, maintaining dataset integrity without introducing bias.

---

## 🚨 Fraud & Price Gouging Detection Logic (`fraud_detection.py`)

Once the transaction database is cleaned, the analytical engine applies two key detection metrics to transactions falling within the declared **State of Emergency (Feb 10 – Feb 20, 2026)**:

### 1. Statutory Violation Flag (`flag_gbl_396r`)
Under **NY General Business Law § 396-r**, pricing is evaluated relative to the pre-emergency baseline:
$$\text{Price Increase \%} = \frac{\text{Retail Price} - \text{Baseline Price}}{\text{Baseline Price}} \times 100.0$$
If $\text{Price Increase \%} > 10.0\%$, the record is flagged as a statutory violation (`flag_gbl_396r = 1`).

### 2. Statistical Outlier Flag (`flag_statistical_outlier`)
To verify that price changes represent abnormal hikes rather than normal pricing noise, the engine calculates the standard deviation of pre-emergency prices ($\sigma$) and computes a Z-score:
$$\text{Z-Score} = \frac{\text{Retail Price} - \text{Baseline Price}}{\sigma}$$
If $\text{Z-Score} > 3.0$ (representing pricing outside the 99.7% normal distribution), the record is flagged as a statistical outlier (`flag_statistical_outlier = 1`).

### 3. Economic Harm / Restitution Amount (`consumer_harm`)
The financial damage inflicted upon New Yorkers is calculated line-by-line:
$$\text{Consumer Harm} = (\text{Retail Price} - \text{Baseline Price}) \times \text{Quantity Sold}$$
The sum of this value is stored as a vital metric for restitution claims in court.

---

## 📈 Key Investigative Findings

Running the engine on our simulated New York market dataset (Winter Storm Shirley declared from Feb 10 – Feb 20, 2026) revealed severe market manipulation:

*   **Total Emergency Transactions Evaluated:** 137
*   **Flagged Violations:** 102 transactions met the statutory or statistical gouging criteria.
    *   **GBL § 396-r Statutory Violations (>10% Increase):** 49 violations
    *   **Statistical Outliers (>3 Std Dev Above Baseline):** 90 violations
*   **Total Estimated Consumer Harm:** **$7,759.17** in excess revenue extracted during the 11-day storm.
*   **Primary Enforcement Target:** **Gotham Gas Station** (responsible for **$2,563.97** in direct consumer harm).
*   **Most Volatile Product Category:** **Hardware** (representing Portable Generators, which saw average price increases of **167%** from bad actors during storm electricity blackouts).

---

## 📊 Visual Evidence Figures

The system generates publication-ready visualizations saved under `reports/` to accompany litigation briefs:

### Figure 1: Gasoline Price Timeline (Target Audit)
This plot illustrates the predatory pricing of **Gotham Gas Station** compared to the fair pricing of **Hudson Valley Gas**. During the 11-day emergency window (shaded in red), Gotham Gas spiked prices by over 100%, returning to the baseline immediately after the crisis passed.

![Regular Gasoline Price Spikes Timeline](reports/price_trends.png)

### Figure 2: Top Offending Merchants Ranked by Harm
A horizontal bar chart compiling total consumer harm ($ amount overcharged) across New York State, isolating the primary targets for civil subpoena service.

![Top Offending Sellers by Consumer Harm](reports/seller_harm.png)

---

## 🚀 How to Run the Pipeline and Launch the Portal

### Prerequisites
Make sure you have Python 3.8+ installed.

### 1. Install Dependencies
Install all required libraries using the package manager:
```bash
pip install -r requirements.txt
```

### 2. Generate the Raw Dataset
Create the initial simulated "messy" transactional dataset:
```bash
python data_generator.py
```
*Creates `data/raw_transactions.csv` containing 1,280 transactions.*

### 3. Run the ETL Pipeline
Deduplicate, clean, impute, and ingest raw data into the SQLite database:
```bash
python etl_pipeline.py
```
*Creates `oag_investigation.db` with standard tables `clean_prices` and `product_baselines`.*

### 4. Run the Fraud Flag Engine
Apply NY legal thresholds and calculate consumer harm:
```bash
python fraud_detection.py
```
*Fills `price_gouging_flags` table inside the database.*

### 5. Generate Visual Evidence
Render high-resolution analysis charts for OAG briefs:
```bash
python visualize.py
```
*Saves `price_trends.png` and `seller_harm.png` inside the `reports/` folder.*

### 6. Launch the Streamlit Investigator Portal
Launch the premium interactive dashboard containing metrics, a target search lookup, downloadable subpoenas, and an **SQL Sandbox console**:
```bash
streamlit run app.py
```

---

## 🧑‍💻 Sample SQL Investigative Queries (`analysis.sql`)

Below is a sneak peek at the production-ready queries written for OAG investigators. These are fully executable inside the **SQL Sandbox** tab in the Streamlit app:

```sql
-- Target Identification: Find the top sellers who caused the most consumer harm
SELECT 
    seller_id,
    seller_name,
    region,
    COUNT(transaction_id) AS total_flagged_transactions,
    SUM(quantity_sold) AS total_items_sold_at_gouged_price,
    ROUND(SUM(consumer_harm), 2) AS total_estimated_consumer_harm,
    ROUND(AVG(price_change_pct), 1) AS average_markup_pct
FROM 
    price_gouging_flags
GROUP BY 
    seller_id, seller_name, region
ORDER BY 
    total_estimated_consumer_harm DESC;
```
