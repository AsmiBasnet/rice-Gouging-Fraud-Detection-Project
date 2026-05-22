import os
import csv
import random
from datetime import datetime, timedelta

def generate_messy_dataset():
    print("Initializing synthetic messy dataset generation for OAG investigation...")
    
    # Setup directories
    os.makedirs("data", exist_ok=True)
    raw_data_path = os.path.join("data", "raw_transactions.csv")
    
    # Simulation parameters
    start_date = datetime(2026, 1, 1)
    end_date = datetime(2026, 3, 31)
    delta_days = (end_date - start_date).days + 1
    
    # State of emergency parameters (Winter Storm Shirley)
    emergency_start = datetime(2026, 2, 10)
    emergency_end = datetime(2026, 2, 20)
    
    # Product baseline configurations: (name, category, typical_price, max_qty)
    products = [
        ("Bottled Water (24-Pack)", "Beverages", 5.99, 10),
        ("N95 Respirator Mask (10-Pack)", "Medical Supplies", 14.99, 5),
        ("Infant Baby Formula (Standard)", "Baby Supplies", 28.50, 3),
        ("Portable Electric Generator (5000W)", "Hardware", 449.99, 1),
        ("Regular Unleaded Gasoline (per gallon)", "Fuel", 3.15, 20),
        ("Disinfecting Wipes (80-Count)", "Cleaning Supplies", 4.89, 8)
    ]
    
    # Sellers in NY: (id, name, region, behavior)
    # behavior: 'normal' (keeps prices fair) or 'opportunistic' (gouges during emergency)
    sellers = [
        ("SELLER_001", "Empire State Groceries", "Albany", "normal"),
        ("SELLER_002", "Upstate Medical Supply", "Albany", "normal"),
        ("SELLER_003", "Apex Supply Corp", "Albany", "opportunistic"),  # Flagged!
        ("SELLER_004", "Hudson Valley Gas", "Albany", "normal"),
        
        ("SELLER_005", "Gotham Grocery Mart", "NYC", "normal"),
        ("SELLER_006", "Metro Health & Safety", "NYC", "normal"),
        ("SELLER_007", "Empire Pharmacy", "NYC", "opportunistic"),      # Flagged!
        ("SELLER_008", "Gotham Gas Station", "NYC", "opportunistic"),    # Flagged!
        ("SELLER_009", "Big Apple Distributors", "NYC", "normal"),
        
        ("SELLER_010", "Niagara Hardware", "Buffalo", "normal"),
        ("SELLER_011", "Buffalo Essential Goods", "Buffalo", "normal"),
        ("SELLER_012", "Lake Erie Petrol", "Buffalo", "opportunistic"),  # Flagged!
        ("SELLER_013", "Erie Co. Supply Outlet", "Buffalo", "normal"),
        
        ("SELLER_014", "Genesee Valley Foods", "Rochester", "normal"),
        ("SELLER_015", "Rochester Emergency Depot", "Rochester", "normal"),
        ("SELLER_016", "Flower City Pharmacy", "Rochester", "normal"),
        ("SELLER_017", "Upstate Power & Fuel", "Rochester", "opportunistic") # Flagged!
    ]
    
    # Inconsistent capitalization mappings for dirty data simulation
    dirty_caps = {
        "Bottled Water (24-Pack)": ["bottled water (24-pack)", "BOTTLED WATER (24-PACK)", " Bottled Water (24-Pack) "],
        "N95 Respirator Mask (10-Pack)": ["n95 respirator mask (10-pack)", "N95 RESPIRATOR MASK (10-PACK)", "N95 Respirator Mask (10-pack) "],
        "Infant Baby Formula (Standard)": ["infant baby formula (standard)", "INFANT BABY FORMULA (STANDARD)", " Infant Baby Formula "],
        "Portable Electric Generator (5000W)": ["portable electric generator (5000w)", "PORTABLE ELECTRIC GENERATOR (5000W)"],
        "Regular Unleaded Gasoline (per gallon)": ["regular unleaded gasoline (per gallon)", "REGULAR UNLEADED GASOLINE", " gasoline "],
        "Disinfecting Wipes (80-Count)": ["disinfecting wipes (80-count)", "DISINFECTING WIPES (80-COUNT)"]
    }
    
    csv_headers = ["transaction_id", "date", "seller_id", "seller_name", "product_name", "product_category", "price", "quantity_sold", "region"]
    
    rows = []
    transaction_counter = 100001
    
    # We will generate about 1200 transactions
    for _ in range(1250):
        # 1. Random Date selection
        days_offset = random.randint(0, delta_days - 1)
        current_date = start_date + timedelta(days=days_offset)
        
        # Inconsistent Date Format representation
        date_format_choice = random.random()
        if date_format_choice < 0.70:
            # ISO Standard
            date_str = current_date.strftime("%Y-%m-%d")
        elif date_format_choice < 0.85:
            # US Format
            date_str = current_date.strftime("%m/%d/%Y")
        elif date_format_choice < 0.95:
            # European/Dash Format
            date_str = current_date.strftime("%d-%m-%Y")
        else:
            # Null/blank date (etl should handle this, or default it)
            date_str = ""
            
        # 2. Select Product
        product_item = random.choice(products)
        prod_name, category, typical_price, max_qty = product_item
        
        # Inject dirty text for product name
        if random.random() < 0.20:
            prod_name_formatted = random.choice(dirty_caps[prod_name])
        else:
            prod_name_formatted = prod_name
            
        # 3. Select Seller
        seller = random.choice(sellers)
        seller_id, seller_name, region, behavior = seller
        
        # 4. Quantity
        qty = random.randint(1, max_qty)
        
        # 5. Price calculation (incorporating baseline, daily variation, and gouging logic)
        daily_variation = random.uniform(-0.02, 0.03)  # Normal market fluctuation (-2% to +3%)
        base_price = typical_price * (1 + daily_variation)
        
        is_emergency = emergency_start <= current_date <= emergency_end
        
        if is_emergency and behavior == "opportunistic":
            # GOUGER! Jack up prices significantly during emergency window
            markup_multiplier = random.uniform(1.45, 3.20)  # 45% to 220% markup
            price = round(base_price * markup_multiplier, 2)
        elif is_emergency and behavior == "normal":
            # Normal response: maybe minor supply cost increase (e.g. 3% to 8%)
            emergency_cost_bump = random.uniform(1.03, 1.08)
            price = round(base_price * emergency_cost_bump, 2)
        else:
            # Normal days
            price = round(base_price, 2)
            
        # Inconsistent/dirty price data injection (missing prices)
        if random.random() < 0.02:
            price_str = ""  # Missing price! ETL must impute
        else:
            price_str = f"{price:.2f}"
            
        # Add to row list
        rows.append([
            f"TXN-{transaction_counter}",
            date_str,
            seller_id,
            seller_name,
            prod_name_formatted,
            category,
            price_str,
            str(qty),
            region
        ])
        
        transaction_counter += 1
        
    # Inject exact duplicates (~30 rows)
    for _ in range(30):
        dup_row = random.choice(rows).copy()
        # Ensure it has the same transaction ID to simulate duplicate network logs
        rows.append(dup_row)
        
    # Shuffle dataset
    random.shuffle(rows)
    
    # Write to CSV
    with open(raw_data_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(csv_headers)
        writer.writerows(rows)
        
    print(f"Dataset generated successfully at: {raw_data_path}")
    print(f"Total raw records generated: {len(rows)}")
    print(f"Simulated emergency period: {emergency_start.strftime('%Y-%m-%d')} to {emergency_end.strftime('%Y-%m-%d')}")
    
if __name__ == "__main__":
    generate_messy_dataset()
