import os
import sqlite3
import pandas as pd
import streamlit as st

# Set Streamlit Page Configuration
st.set_page_config(
    page_title="OAG Price Gouging Investigative Portal",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling for Premium Aesthetics
st.markdown("""
    <style>
    .main {
        background-color: #F8F9FA;
    }
    .metric-card {
        background-color: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
        border-left: 5px solid #E63946;
        margin-bottom: 20px;
    }
    .header-style {
        color: #1D3557;
        font-family: 'Inter', sans-serif;
    }
    </style>
""", unsafe_allow_html=True)

# Database Connection Helper
def get_db_connection():
    return sqlite3.connect("oag_investigation.db")

# Ingest data from DB
@st.cache_data
def load_summary_metrics():
    conn = get_db_connection()
    try:
        # Load total harm and flag counts
        metrics_df = pd.read_sql("""
            SELECT 
                COUNT(*) as total_flags, 
                SUM(consumer_harm) as total_harm 
            FROM price_gouging_flags
        """, conn)
        
        # Load lead target
        target_df = pd.read_sql("""
            SELECT seller_name, SUM(consumer_harm) as total_harm
            FROM price_gouging_flags
            GROUP BY seller_name
            ORDER BY total_harm DESC
            LIMIT 1
        """, conn)
        
        total_flags = metrics_df.iloc[0]['total_flags']
        total_harm = metrics_df.iloc[0]['total_harm']
        lead_target = target_df.iloc[0]['seller_name'] if not target_df.empty else "N/A"
        lead_target_harm = target_df.iloc[0]['total_harm'] if not target_df.empty else 0.0
        
        return total_flags, total_harm, lead_target, lead_target_harm
    except Exception as e:
        st.error(f"Error loading metrics: {e}")
        return 0, 0.0, "Error", 0.0
    finally:
        conn.close()

# Main Application Title & Logo
st.markdown("<h1 style='text-align: center; color: #1D3557;'>⚖️ New York State Office of the Attorney General</h1>", unsafe_allow_html=True)
st.markdown("<h3 style='text-align: center; color: #457B9D; font-weight: normal; margin-top:-10px;'>Consumer Frauds & Protection Bureau — Price Gouging Investigative Portal</h3>", unsafe_allow_html=True)
st.markdown("---")

# Load metrics
total_flags, total_harm, lead_target, lead_target_harm = load_summary_metrics()

# Sidebar Setup
st.sidebar.markdown("<h2 style='color:#1D3557;'>⚖️ Bureau Information</h2>", unsafe_allow_html=True)
st.sidebar.info("""
**Legal Mandate:**  
NY General Business Law § 396-r prohibits merchants from charging "unconscionably excessive" prices for essential consumer goods during market disruptions.

**Winter Storm Shirley:**  
*   **Emergency Period:** Feb 10 – Feb 20, 2026
*   **Baseline Period:** Jan 1 – Feb 9, 2026
*   **Legal Violation Threshold:** Price increase **> 10.0%**
*   **Statistical Outlier Threshold:** Price **> 3.0 Standard Deviations** above pre-emergency regional baseline
""")

st.sidebar.markdown("---")
st.sidebar.markdown("**Lead Analyst Workspace**  \n*Consumer Protection Division*")

# Top Level KPIs Row
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
        <div class="metric-card">
            <h4 style='margin:0; color:#555;'>TOTAL FLAGGED VIOLATIONS</h4>
            <h2 style='margin:10px 0 0 0; color:#E63946; font-size: 32px;'>{total_flags}</h2>
            <p style='margin:0; color:#777; font-size:12px;'>GBL § 396-r / Outlier criteria met</p>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
        <div class="metric-card" style="border-left-color: #1D3557;">
            <h4 style='margin:0; color:#555;'>ESTIMATED CONSUMER HARM</h4>
            <h2 style='margin:10px 0 0 0; color:#1D3557; font-size: 32px;'>${total_harm:,.2f}</h2>
            <p style='margin:0; color:#777; font-size:12px;'>Direct economic overcharge damages</p>
        </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
        <div class="metric-card" style="border-left-color: #457B9D;">
            <h4 style='margin:0; color:#555;'>PRIMARY ENFORCEMENT TARGET</h4>
            <h2 style='margin:10px 0 0 0; color:#457B9D; font-size: 24px;'>{lead_target}</h2>
            <p style='margin:5px 0 0 0; color:#777; font-size:12px;'>Accountable for <b>${lead_target_harm:,.2f}</b> in harm</p>
        </div>
    """, unsafe_allow_html=True)

# Tabs setup
tab1, tab2, tab3 = st.tabs(["📊 Executive Analytics", "🕵️ Subpoena & Target Audit", "🗄️ SQL Query Sandbox"])

# ------------------------------------------------------------------------------
# TAB 1: EXECUTIVE ANALYTICS
# ------------------------------------------------------------------------------
with tab1:
    st.markdown("### 📊 Market Disruption & Evidence Overview")
    st.write("""
    This panel displays verified visual evidence generated from transaction audits across New York. 
    The price hikes coincide precisely with **Winter Storm Shirley (Feb 10 – Feb 20, 2026)**, proving opportunistic price-gouging.
    """)
    
    col_img1, col_img2 = st.columns(2)
    
    with col_img1:
        st.markdown("#### Gasoline Price Spikes Timeline")
        if os.path.exists("reports/price_trends.png"):
            st.image("reports/price_trends.png", use_container_width=True, 
                     caption="Daily price per gallon: Gotham Gas Station vs. Hudson Valley Gas (Fair Seller). Shaded region is the Emergency Period.")
        else:
            st.warning("Price trend chart not found. Run `visualize.py` to generate evidence.")
            
    with col_img2:
        st.markdown("#### Consumer Harm by Offending Merchant")
        if os.path.exists("reports/seller_harm.png"):
            st.image("reports/seller_harm.png", use_container_width=True, 
                     caption="Top 10 merchants in New York ranked by total excess revenue ($ overcharged) extracted from consumers during the emergency.")
        else:
            st.warning("Offending sellers chart not found. Run `visualize.py` to generate evidence.")

# ------------------------------------------------------------------------------
# TAB 2: SUBPOENA & TARGET AUDIT
# ------------------------------------------------------------------------------
with tab2:
    st.markdown("### 🕵️ Subpoena Lookup & Evidence Exporter")
    st.write("Select a seller below to inspect their full transaction history and generate a ready-to-file transaction ledger.")
    
    conn = get_db_connection()
    sellers_df = pd.read_sql("SELECT DISTINCT seller_name FROM clean_prices ORDER BY seller_name ASC", conn)
    conn.close()
    
    selected_seller = st.selectbox("Select Seller to Investigate:", sellers_df['seller_name'])
    
    if selected_seller:
        conn = get_db_connection()
        # Get seller transactions
        seller_tx_df = pd.read_sql(f"""
            SELECT date, product_name, price, quantity_sold, region
            FROM clean_prices
            WHERE seller_name = ?
            ORDER BY date ASC
        """, conn, params=(selected_seller,))
        
        # Get flagged transactions
        seller_flags_df = pd.read_sql(f"""
            SELECT date, product_name, price, baseline_price, price_change_pct, price_zscore, quantity_sold, consumer_harm
            FROM price_gouging_flags
            WHERE seller_name = ?
            ORDER BY date ASC
        """, conn, params=(selected_seller,))
        
        conn.close()
        
        total_tx = len(seller_tx_df)
        total_flags_seller = len(seller_flags_df)
        violation_rate = (total_flags_seller / total_tx * 100.0) if total_tx > 0 else 0.0
        seller_harm_sum = seller_flags_df['consumer_harm'].sum() if total_flags_seller > 0 else 0.0
        
        # Display Seller Specific Metrics
        s_col1, s_col2, s_col3, s_col4 = st.columns(4)
        s_col1.metric("Total Transactions Audited", total_tx)
        s_col2.metric("Flagged Violations", total_flags_seller, delta=total_flags_seller, delta_color="inverse")
        s_col3.metric("Violation Rate", f"{violation_rate:.1f}%")
        s_col4.metric("Total Consumer Harm", f"${seller_harm_sum:,.2f}")
        
        # Render a simple interactive chart for this seller
        st.markdown(f"#### Pricing Trend Audit for {selected_seller}")
        
        # Prepare pricing trend df
        chart_data = seller_tx_df.copy()
        chart_data['date'] = pd.to_datetime(chart_data['date'])
        
        # Display simple line chart using Streamlit native line_chart
        chart_pivot = chart_data.pivot_table(index='date', columns='product_name', values='price', aggfunc='mean')
        st.line_chart(chart_pivot)
        
        # Display evidence table
        st.markdown("#### Evidence Exhibit A: Documented Price Gouging Transactions")
        st.write("Below are the line-item receipts that violated NY General Business Law § 396-r during the emergency window.")
        
        if total_flags_seller > 0:
            # Highlight flag triggers
            st.dataframe(seller_flags_df.style.format({
                'price': '${:.2f}',
                'baseline_price': '${:.2f}',
                'price_change_pct': '{:.1f}%',
                'price_zscore': '{:.2f}',
                'consumer_harm': '${:.2f}'
            }), use_container_width=True)
            
            # Download CSV Button
            csv_data = seller_flags_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label=f"📥 Download Evidence Ledger for {selected_seller} (CSV)",
                data=csv_data,
                file_name=f"{selected_seller.lower().replace(' ', '_')}_evidence_exhibit_a.csv",
                mime="text/csv"
            )
        else:
            st.success("No statutory or statistical price-gouging violations identified for this merchant.")

# ------------------------------------------------------------------------------
# TAB 3: SQL QUERY SANDBOX
# ------------------------------------------------------------------------------
with tab3:
    st.markdown("### 🗄️ Bureau SQL Sandbox & Command Console")
    st.write("Inspect the analytical SQL code written for OAG reports, or write and execute custom database queries in real-time.")
    
    # Pre-defined OAG queries
    oag_queries = {
        "1. Top Offending Sellers (by Consumer Harm)": """-- Top sellers ranked by total overcharges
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
    total_estimated_consumer_harm DESC;""",
        
        "2. Regional Audit of Market Disruption": """-- Regional breakdown of price gouging intensity
SELECT 
    region,
    COUNT(DISTINCT seller_id) AS active_gouging_sellers,
    COUNT(transaction_id) AS flagged_transaction_count,
    ROUND(SUM(consumer_harm), 2) AS total_regional_consumer_harm,
    ROUND(AVG(price_change_pct), 1) AS average_regional_markup_pct
FROM 
    price_gouging_flags
GROUP BY 
    region
ORDER BY 
    total_regional_consumer_harm DESC;""",
        
        "3. Severe Outlier Detection (Z-Score > 5.0)": """-- Severe violations (Z-Score >= 5.0)
SELECT 
    transaction_id,
    date,
    seller_name,
    region,
    product_name,
    price AS selling_price,
    baseline_price,
    ROUND(price_change_pct, 1) AS markup_pct,
    price_zscore AS standard_deviations_above_median
FROM 
    price_gouging_flags
WHERE 
    price_zscore >= 5.0
ORDER BY 
    price_zscore DESC;""",
        
        "4. Risk Profile by Essential Product Categories": """-- Volatility ranking by product category
SELECT 
    product_category,
    COUNT(transaction_id) AS flagged_transactions,
    ROUND(AVG(price_change_pct), 1) AS avg_price_increase_pct,
    ROUND(MAX(price_change_pct), 1) AS max_price_increase_pct,
    ROUND(SUM(consumer_harm), 2) AS total_category_harm
FROM 
    price_gouging_flags
GROUP BY 
    product_category
ORDER BY 
    avg_price_increase_pct DESC;""",
        
        "5. Subpoena Ledger - Gotham Gas Station": """-- Exhibit A transaction ledger for primary target
SELECT 
    transaction_id,
    date,
    product_name,
    quantity_sold,
    baseline_price AS historical_fair_price,
    price AS gouged_price_charged,
    ROUND(price_change_pct, 1) AS markup_pct,
    ROUND(consumer_harm, 2) AS consumer_overcharge
FROM 
    price_gouging_flags
WHERE 
    seller_name = 'Gotham Gas Station'
ORDER BY 
    date ASC, product_name ASC;"""
    }
    
    selected_query_label = st.selectbox("Select Pre-Defined Investigative Query:", list(oag_queries.keys()))
    
    # Text area for query editing/execution
    sql_query = st.text_area("SQL Editor (Make changes or run raw queries here):", 
                             oag_queries[selected_query_label], height=220)
    
    if st.button("⚡ Execute SQL Query"):
        conn = get_db_connection()
        try:
            results_df = pd.read_sql(sql_query, conn)
            st.success(f"Query returned {len(results_df)} records.")
            st.dataframe(results_df, use_container_width=True)
        except Exception as e:
            st.error(f"SQL Error: {e}")
        finally:
            conn.close()
