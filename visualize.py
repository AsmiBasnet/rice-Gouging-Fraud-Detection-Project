import os
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Set professional plotting style
sns.set_theme(style="whitegrid")
plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.size': 11,
    'axes.labelsize': 12,
    'axes.titlesize': 14,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10,
    'figure.titlesize': 16
})

def generate_evidence_visualizations():
    print("==================================================================")
    print("GENERATING OAG VISUAL EVIDENCE PACKAGES")
    print("==================================================================")
    
    os.makedirs("reports", exist_ok=True)
    db_path = "oag_investigation.db"
    
    conn = sqlite3.connect(db_path)
    
    # --------------------------------------------------------------------------
    # VISUALIZATION 1: gasoline PRICE TIMELINE (FAIR VS. GOUGER)
    # --------------------------------------------------------------------------
    print("[*] Generating Chart 1: Price Timeline comparison...")
    
    # Load gasoline transactions
    gasoline_query = """
    SELECT date, seller_name, price 
    FROM clean_prices 
    WHERE product_name = 'Regular Unleaded Gasoline (per gallon)'
      AND seller_name IN ('Gotham Gas Station', 'Hudson Valley Gas')
    ORDER BY date ASC
    """
    df_gas = pd.read_sql(gasoline_query, conn)
    df_gas['date'] = pd.to_datetime(df_gas['date'])
    
    # Group by date and seller to get daily averages (in case of multiple transactions)
    df_gas_daily = df_gas.groupby(['date', 'seller_name'])['price'].mean().reset_index()
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Color palette
    colors = {'Gotham Gas Station': '#E63946', 'Hudson Valley Gas': '#457B9D'}
    
    # Plot sellers
    for seller, group in df_gas_daily.groupby('seller_name'):
        ax.plot(group['date'], group['price'], label=seller, color=colors[seller], linewidth=2.5, marker='o', markersize=4)
        
    # Shaded region for State of Emergency (Feb 10 - Feb 20)
    ax.axvspan(pd.to_datetime('2026-02-10'), pd.to_datetime('2026-02-20'), 
               color='#FAD2E1', alpha=0.5, label='Declared State of Emergency\n(Winter Storm Shirley)')
    
    # Label the emergency period text
    ax.text(pd.to_datetime('2026-02-15'), 5.5, 'EMERGENCY\nWINDOW', 
            color='#A30029', fontweight='bold', fontsize=9, ha='center', va='center',
            bbox=dict(facecolor='white', alpha=0.8, boxstyle='round,pad=0.3', edgecolor='#E63946'))
    
    # Titles and Labels
    ax.set_title("OAG Price Audit: Regular Unleaded Gasoline (Jan - Mar 2026)\nTarget: Gotham Gas Station vs. Hudson Valley Gas (Fair Seller)", pad=15)
    ax.set_xlabel("Transaction Date")
    ax.set_ylabel("Retail Price per Gallon ($)")
    
    # Horizontal line for typical pre-emergency price
    ax.axhline(y=3.15, color='#1D3557', linestyle='--', alpha=0.7, label='Historical Market Average ($3.15)')
    
    # Format x axis dates
    fig.autofmt_xdate()
    ax.legend(loc='upper left', frameon=True, facecolor='white', edgecolor='#E0E0E0')
    
    # Save gasoline chart
    chart1_path = os.path.join("reports", "price_trends.png")
    plt.tight_layout()
    plt.savefig(chart1_path, dpi=300)
    plt.close()
    print(f"[*] Saved gasoline Price Timeline evidence to: {chart1_path}")
    
    # --------------------------------------------------------------------------
    # VISUALIZATION 2: TOP OFFENDING SELLERS BY CONSUMER HARM
    # --------------------------------------------------------------------------
    print("[*] Generating Chart 2: Top Offending Sellers by Consumer Harm...")
    
    harm_query = """
    SELECT seller_name, SUM(consumer_harm) AS total_harm
    FROM price_gouging_flags
    GROUP BY seller_name
    ORDER BY total_harm DESC
    LIMIT 10
    """
    df_harm = pd.read_sql(harm_query, conn)
    
    fig, ax = plt.subplots(figsize=(10, 5))
    
    # Sleek palette where worst target is highlighted
    base_color = '#457B9D'
    palette = [ '#E63946' if x == df_harm['total_harm'].max() else '#1D3557' for x in df_harm['total_harm'] ]
    
    bars = ax.barh(df_harm['seller_name'], df_harm['total_harm'], color=palette, edgecolor='none', height=0.6)
    
    # Add values at the end of bars
    for bar in bars:
        width = bar.get_width()
        ax.text(width + 50, bar.get_y() + bar.get_height()/2, f"${width:,.2f}", 
                va='center', ha='left', fontsize=10, color='#2B2D42', fontweight='bold')
        
    ax.invert_yaxis()  # top offenders at the top
    ax.set_title("OAG Investigative Targets: Top Sellers Ranked by Consumer Harm\nTotal Excess Revenue Extracted During State of Emergency", pad=15)
    ax.set_xlabel("Estimated Total Consumer Harm ($ Overcharged)")
    ax.set_ylabel("Seller Name")
    
    # Remove top and right borders for minimalist, premium design
    sns.despine(left=True, bottom=True)
    
    chart2_path = os.path.join("reports", "seller_harm.png")
    plt.tight_layout()
    plt.savefig(chart2_path, dpi=300)
    plt.close()
    print(f"[*] Saved Top Offending Sellers bar chart to: {chart2_path}")
    
    conn.close()
    print("==================================================================")
    print("VISUAL EVIDENCE PACKAGES COMPLETED SUCCESSFULLY")
    print("==================================================================")

if __name__ == "__main__":
    generate_evidence_visualizations()
