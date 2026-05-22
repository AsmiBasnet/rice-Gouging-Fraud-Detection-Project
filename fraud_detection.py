import sqlite3
import pandas as pd
import numpy as np

def run_fraud_detection():
    print("==================================================================")
    print("STARTING OAG FRAUD & PRICE GOUGING DETECTION ENGINE")
    print("==================================================================")
    
    db_path = "oag_investigation.db"
    
    # Connect to database
    conn = sqlite3.connect(db_path)
    
    # 1. Load clean transactions and baselines
    df_prices = pd.read_sql("SELECT * FROM clean_prices", conn)
    df_baselines = pd.read_sql("SELECT * FROM product_baselines", conn)
    
    print(f"[*] Loaded {len(df_prices)} transactions and {len(df_baselines)} product baselines.")
    
    # 2. Compute pre-emergency standard deviations for statistical z-score calculations
    # Filter for transactions before the emergency (Feb 10, 2026)
    emergency_start = "2026-02-10"
    emergency_end = "2026-02-20"
    
    pre_emergency_prices = df_prices[df_prices['date'] < emergency_start]
    
    # Calculate standard deviation for each product-region combination
    std_devs = pre_emergency_prices.groupby(['product_name', 'region'])['price'].std().reset_index()
    std_devs.rename(columns={'price': 'baseline_std'}, inplace=True)
    
    # Merge baselines and standard deviations
    baseline_stats = pd.merge(df_baselines, std_devs, on=['product_name', 'region'], how='left')
    # Fill zero or missing standard deviations with a small value or 0.0 to prevent division by zero
    baseline_stats['baseline_std'] = baseline_stats['baseline_std'].fillna(0.0)
    
    # 3. Filter for transactions during the emergency period
    emergency_mask = (df_prices['date'] >= emergency_start) & (df_prices['date'] <= emergency_end)
    df_emergency = df_prices[emergency_mask].copy()
    
    print(f"[*] Identified {len(df_emergency)} transactions within the Emergency Window ({emergency_start} to {emergency_end}).")
    
    if len(df_emergency) == 0:
        print("[!] No emergency period transactions found. Fraud detection stopped.")
        conn.close()
        return
        
    # 4. Join emergency transactions with baseline statistics
    df_analysis = pd.merge(
        df_emergency,
        baseline_stats,
        on=['product_name', 'region'],
        how='left'
    )
    
    # In case there are missing baseline joins, fill with medians
    df_analysis['baseline_price'] = df_analysis['baseline_price'].fillna(df_analysis['price'])
    df_analysis['baseline_std'] = df_analysis['baseline_std'].fillna(0.0)
    
    # 5. Core Price Gouging Analytics
    # Percentage price change relative to baseline
    df_analysis['price_change_pct'] = ((df_analysis['price'] - df_analysis['baseline_price']) / df_analysis['baseline_price']) * 100.0
    
    # Z-score: Standard deviations above baseline
    def calculate_zscore(row):
        std = row['baseline_std']
        diff = row['price'] - row['baseline_price']
        if std > 0.05 and diff > 0:  # Only measure upward deviations for positive std
            return diff / std
        return 0.0
        
    df_analysis['price_zscore'] = df_analysis.apply(calculate_zscore, axis=1)
    
    # 6. Flagging Logic based on NY General Business Law § 396-r and statistics
    # GBL 396-r flag: Prohibits "unconscionably excessive" increases. NY legal history flags >10%.
    df_analysis['flag_gbl_396r'] = (df_analysis['price_change_pct'] > 10.0).astype(int)
    
    # Statistical outlier flag: Price is > 3 standard deviations above market baseline median
    df_analysis['flag_statistical_outlier'] = (df_analysis['price_zscore'] > 3.0).astype(int)
    
    # 7. Economic Harm (Consumer Harm / Restitution Amount)
    # Harm = (Actual Price - Baseline Price) * Quantity Sold (only positive overcharges count)
    df_analysis['consumer_harm'] = np.where(
        df_analysis['price'] > df_analysis['baseline_price'],
        (df_analysis['price'] - df_analysis['baseline_price']) * df_analysis['quantity_sold'],
        0.0
    )
    
    # Filter for transactions that are flagged under GBL § 396-r OR are statistical outliers
    flagged_df = df_analysis[(df_analysis['flag_gbl_396r'] == 1) | (df_analysis['flag_statistical_outlier'] == 1)].copy()
    
    # Round metrics for database storage
    flagged_df['price_change_pct'] = flagged_df['price_change_pct'].round(2)
    flagged_df['price_zscore'] = flagged_df['price_zscore'].round(2)
    flagged_df['consumer_harm'] = flagged_df['consumer_harm'].round(2)
    
    # Reorder columns for clean storage
    flagged_columns = [
        "transaction_id", "date", "seller_id", "seller_name", "product_name", 
        "product_category", "price", "baseline_price", "price_change_pct", 
        "price_zscore", "quantity_sold", "region", "flag_gbl_396r", 
        "flag_statistical_outlier", "consumer_harm"
    ]
    flagged_df = flagged_df[flagged_columns]
    
    # Save to SQLite table 'price_gouging_flags'
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS price_gouging_flags")
    conn.commit()
    
    flagged_df.to_sql("price_gouging_flags", conn, if_exists="replace", index=False)
    conn.commit()
    
    # 8. Analytical Summaries for the Inspector Report
    total_flagged = len(flagged_df)
    gbl_violations = flagged_df['flag_gbl_396r'].sum()
    statistical_outliers = flagged_df['flag_statistical_outlier'].sum()
    total_harm = flagged_df['consumer_harm'].sum()
    
    # Top offending seller
    if total_flagged > 0:
        top_offender = flagged_df.groupby('seller_name')['consumer_harm'].sum().idxmax()
        top_offender_harm = flagged_df.groupby('seller_name')['consumer_harm'].sum().max()
        top_product_cat = flagged_df.groupby('product_category')['consumer_harm'].sum().idxmax()
    else:
        top_offender = "None"
        top_offender_harm = 0.0
        top_product_cat = "None"
        
    conn.close()
    
    print("==================================================================")
    print("FRAUD DETECTION ENGINE RUN COMPLETE")
    print(f" - Evaluated {len(df_emergency)} emergency period transactions.")
    print(f" - Flagged {total_flagged} suspicious transactions violating OAG thresholds.")
    print(f"   * GBL § 396-r Legal Violations (>10% increase): {gbl_violations}")
    print(f"   * Statistical Price Outliers (>3 Std Dev): {statistical_outliers}")
    print(f" - Total Estimated Consumer Harm (Overcharges): ${total_harm:,.2f}")
    print(f" - Lead Investigative Target: {top_offender} (${top_offender_harm:,.2f} harm)")
    print(f" - Most Volatile Product Category: {top_product_cat}")
    print("==================================================================")

if __name__ == "__main__":
    run_fraud_detection()
