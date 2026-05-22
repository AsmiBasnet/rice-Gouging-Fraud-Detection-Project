-- ==============================================================================
-- OAG CONSUMER FRAUDS & PROTECTION BUREAU
-- INVESTIGATIVE SQL SUITE - PRICE GOUGING AUDIT
-- Legal Framework: NY General Business Law Section 396-r
-- Database: oag_investigation.db
-- ==============================================================================

-- ------------------------------------------------------------------------------
-- QUERY 1: TOP OFFENDING SELLERS BY TOTAL CONSUMER HARM
-- Purpose: Identify and rank the primary targets for enforcement action. 
-- Restitution and penalties are prioritized based on the total dollar volume
-- of illicit revenue extracted from vulnerable consumers during the emergency.
-- ------------------------------------------------------------------------------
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


-- ------------------------------------------------------------------------------
-- QUERY 2: REGIONAL AUDIT OF MARKET DISRUPTION
-- Purpose: Assess which geographic regions of New York were most impacted
-- by price-gouging activities during Winter Storm Shirley. This can guide
-- field investigator deployments.
-- ------------------------------------------------------------------------------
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
    total_regional_consumer_harm DESC;


-- ------------------------------------------------------------------------------
-- QUERY 3: SEVERE OUTLIER DETECTION (Z-SCORE > 5.0)
-- Purpose: Extract transactions where the pricing was not just illegal (>10%), 
-- but represents extreme opportunistic behavior (more than 5 standard deviations
-- above the pre-emergency market median). These are prime candidates for 
-- maximum statutory penalties.
-- ------------------------------------------------------------------------------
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
    price_zscore DESC;


-- ------------------------------------------------------------------------------
-- QUERY 4: RISK PROFILE BY ESSENTIAL PRODUCT CATEGORIES
-- Purpose: Determine which categories of essential goods experienced the most
-- severe price inflation, identifying potential supply chain failures or
-- systemic market vulnerabilities.
-- ------------------------------------------------------------------------------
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
    avg_price_increase_pct DESC;


-- ------------------------------------------------------------------------------
-- QUERY 5: CID (CIVIL INVESTIGATIVE DEMAND) EVIDENCE LEDGER
-- Target: "Gotham Gas Station" (Lead Investigative Target)
-- Purpose: Generate a line-item transaction ledger showing all documented 
-- violations for a specific target. This dataset will be directly attached 
-- as 'Exhibit A' in the OAG's civil complaint or subpoena filings.
-- ------------------------------------------------------------------------------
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
    date ASC, product_name ASC;
