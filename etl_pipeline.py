import os
import pandas as pd
import sqlite3

def run_etl_pipeline():
    print("==================================================================")
    print("STARTING OAG INVESTIGATION DATA ETL PIPELINE")
    print("==================================================================")
    
    raw_data_path = os.path.join("data", "raw_transactions.csv")
    db_path = "oag_investigation.db"
    
    if not os.path.exists(raw_data_path):
        raise FileNotFoundError(f"Raw data file not found at: {raw_data_path}. Please run data_generator.py first.")
        
    # 1. Load data
    df = pd.read_csv(raw_data_path)
    total_raw_rows = len(df)
    print(f"[*] Loaded raw dataset with {total_raw_rows} records.")
    
    # 2. Deduplicate records
    df_dedup = df.drop_duplicates()
    duplicates_removed = total_raw_rows - len(df_dedup)
    print(f"[*] Removed {duplicates_removed} duplicate transaction records.")
    
    # 3. Standardize Text Casing and Values (Product Names)
    # Mapping table to standardize product names
    product_standard_mapping = {
        "bottled water": "Bottled Water (24-Pack)",
        "bottled water (24-pack)": "Bottled Water (24-Pack)",
        "n95 respirator mask": "N95 Respirator Mask (10-Pack)",
        "n95 respirator mask (10-pack)": "N95 Respirator Mask (10-Pack)",
        "infant baby formula": "Infant Baby Formula (Standard)",
        "infant baby formula (standard)": "Infant Baby Formula (Standard)",
        "baby formula": "Infant Baby Formula (Standard)",
        "portable electric generator": "Portable Electric Generator (5000W)",
        "portable electric generator (5000w)": "Portable Electric Generator (5000W)",
        "regular unleaded gasoline": "Regular Unleaded Gasoline (per gallon)",
        "regular unleaded gasoline (per gallon)": "Regular Unleaded Gasoline (per gallon)",
        "gasoline": "Regular Unleaded Gasoline (per gallon)",
        "disinfecting wipes": "Disinfecting Wipes (80-Count)",
        "disinfecting wipes (80-count)": "Disinfecting Wipes (80-Count)"
    }
    
    # Clean text (strip whitespace, lowercase)
    df_dedup = df_dedup.copy()
    df_dedup['product_name_clean'] = df_dedup['product_name'].astype(str).str.strip().str.lower()
    
    # Apply standard mapping
    def standardize_product(name):
        for key, standard_name in product_standard_mapping.items():
            if key in name:
                return standard_name
        return "Unknown Product"
        
    df_dedup['product_name'] = df_dedup['product_name_clean'].apply(standardize_product)
    df_dedup.drop(columns=['product_name_clean'], inplace=True)
    print("[*] Normalized product names and stripped whitespace.")
    
    # 4. Standardize Date formats
    # Mixed dates: some YYYY-MM-DD, some MM/DD/YYYY, some DD-MM-YYYY, some empty
    def parse_inconsistent_dates(date_val):
        if pd.isna(date_val) or str(date_val).strip() == "":
            return pd.NaT
        date_str = str(date_val).strip()
        # Try various formats
        for fmt in ('%Y-%m-%d', '%m/%d/%Y', '%d-%m-%Y'):
            try:
                return pd.to_datetime(date_str, format=fmt)
            except ValueError:
                continue
        # Fallback to general parser
        try:
            return pd.to_datetime(date_str)
        except:
            return pd.NaT

    df_dedup['date'] = df_dedup['date'].apply(parse_inconsistent_dates)
    
    # Remove records with missing dates as they are un-auditable
    invalid_dates_count = df_dedup['date'].isna().sum()
    df_dedup = df_dedup.dropna(subset=['date'])
    df_dedup['date'] = df_dedup['date'].dt.strftime('%Y-%m-%d')
    print(f"[*] Standardized dates to YYYY-MM-DD format. Dropped {invalid_dates_count} records with corrupt/missing timestamps.")
    
    # 5. Price & Quantity data types and Imputation
    df_dedup['price'] = pd.to_numeric(df_dedup['price'], errors='coerce')
    df_dedup['quantity_sold'] = pd.to_numeric(df_dedup['quantity_sold'], errors='coerce').fillna(1).astype(int)
    
    # Split data to calculate Pre-Emergency Baselines (Before Feb 10, 2026)
    # The pre-emergency median price acts as our historical market benchmark under NY GBL § 396-r
    emergency_date_cutoff = "2026-02-10"
    
    pre_emergency_mask = df_dedup['date'] < emergency_date_cutoff
    pre_emergency_data = df_dedup[pre_emergency_mask]
    
    # Calculate median baseline price per product and region
    baselines = pre_emergency_data.groupby(['product_name', 'region'])['price'].median().reset_index()
    baselines.rename(columns={'price': 'baseline_price'}, inplace=True)
    
    # Calculate overall median as fallback for cases where a region has no baseline for a product
    fallback_baselines = pre_emergency_data.groupby('product_name')['price'].median().to_dict()
    
    # Impute missing prices
    missing_prices_mask = df_dedup['price'].isna()
    missing_prices_count = missing_prices_mask.sum()
    
    if missing_prices_count > 0:
        def impute_price(row):
            if not pd.isna(row['price']):
                return row['price']
            
            # Try to get baseline for specific product and region
            match = baselines[(baselines['product_name'] == row['product_name']) & (baselines['region'] == row['region'])]
            if not match.empty:
                return match.iloc[0]['baseline_price']
            
            # Fallback to overall product baseline
            return fallback_baselines.get(row['product_name'], 0.0)
            
        df_dedup['price'] = df_dedup.apply(impute_price, axis=1)
        print(f"[*] Imputed {missing_prices_count} missing transaction prices using pre-emergency regional medians.")
    else:
        print("[*] Checked for missing prices: none found in this run.")
        
    # Re-verify that price is not empty and round to 2 decimal places
    df_dedup['price'] = df_dedup['price'].round(2)
    
    # Ensure baseline table is complete and has no nulls
    # In case there are newly introduced products, populate baselines
    for idx, row in baselines.iterrows():
        if pd.isna(row['baseline_price']):
            product = row['product_name']
            baselines.at[idx, 'baseline_price'] = fallback_baselines.get(product, 0.0)
    baselines['baseline_price'] = baselines['baseline_price'].round(2)
    
    # 6. SQLite Database Ingestion
    print(f"[*] Connecting to database: {db_path}...")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Drop tables if they exist to start fresh
    cursor.execute("DROP TABLE IF EXISTS clean_prices")
    cursor.execute("DROP TABLE IF EXISTS product_baselines")
    
    # Write Clean Prices
    df_dedup.to_sql("clean_prices", conn, if_exists="replace", index=False)
    
    # Write Product Baselines
    baselines.to_sql("product_baselines", conn, if_exists="replace", index=False)
    
    # Commit and verify counts
    conn.commit()
    
    # Get transaction counts
    cursor.execute("SELECT COUNT(*) FROM clean_prices")
    clean_count = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM product_baselines")
    baseline_count = cursor.fetchone()[0]
    
    conn.close()
    
    print("==================================================================")
    print("ETL PIPELINE COMPLETED SUCCESSFULLY")
    print(f" - Saved {clean_count} cleaned transactions to 'clean_prices' table.")
    print(f" - Saved {baseline_count} historical baselines to 'product_baselines' table.")
    print("==================================================================")

if __name__ == "__main__":
    run_etl_pipeline()
