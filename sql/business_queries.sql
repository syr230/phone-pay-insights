-- Business Analysis SQL Queries for PhonePe Transaction Insights
-- These queries support various business use cases and analytical requirements

-- 1. CUSTOMER SEGMENTATION QUERIES

-- High-value vs Low-value transaction patterns
SELECT 
    CASE 
        WHEN avg_transaction_amount > 1000 THEN 'High Value'
        WHEN avg_transaction_amount > 500 THEN 'Medium Value'
        ELSE 'Low Value'
    END AS customer_segment,
    COUNT(*) as transaction_count,
    SUM(total_amount) as total_revenue,
    AVG(avg_transaction_amount) as segment_avg_amount
FROM (
    SELECT 
        name,
        COUNT(transaction_count) as total_transactions,
        SUM(transaction_amount) as total_amount,
        AVG(transaction_amount) as avg_transaction_amount
    FROM top_transaction 
    WHERE category = 'state'
    GROUP BY name
) segmented_data
GROUP BY customer_segment
ORDER BY total_revenue DESC;

-- 2. GEOGRAPHICAL INSIGHTS

-- State-wise transaction density and user penetration
SELECT 
    mt.state,
    SUM(mt.transaction_count) as total_transactions,
    SUM(mt.transaction_amount) as total_amount,
    SUM(mu.registered_users) as total_users,
    SUM(mu.app_opens) as total_app_opens,
    ROUND(SUM(mt.transaction_amount)::numeric / NULLIF(SUM(mu.registered_users), 0), 2) as amount_per_user,
    ROUND(SUM(mu.app_opens)::numeric / NULLIF(SUM(mu.registered_users), 0), 2) as engagement_ratio,
    COUNT(DISTINCT mt.district) as district_count
FROM map_transaction mt
LEFT JOIN map_user mu ON mt.state = mu.state AND mt.year = mu.year AND mt.quarter = mu.quarter
GROUP BY mt.state
ORDER BY total_amount DESC;

-- Top performing districts across all states
SELECT 
    state,
    district,
    SUM(transaction_count) as total_transactions,
    SUM(transaction_amount) as total_amount,
    RANK() OVER (PARTITION BY state ORDER BY SUM(transaction_amount) DESC) as state_rank,
    RANK() OVER (ORDER BY SUM(transaction_amount) DESC) as overall_rank
FROM map_transaction
WHERE district IS NOT NULL
GROUP BY state, district
ORDER BY total_amount DESC
LIMIT 50;

-- 3. TREND ANALYSIS QUERIES

-- Quarterly growth analysis with year-over-year comparison
WITH quarterly_metrics AS (
    SELECT 
        year,
        quarter,
        SUM(transaction_count) as total_transactions,
        SUM(transaction_amount) as total_amount,
        SUM(registered_users) as total_users
    FROM aggregated_transaction at
    LEFT JOIN aggregated_user au ON at.year = au.year AND at.quarter = au.quarter
    GROUP BY year, quarter
),
growth_analysis AS (
    SELECT 
        *,
        LAG(total_amount, 1) OVER (ORDER BY year, quarter) as prev_quarter_amount,
        LAG(total_amount, 4) OVER (ORDER BY year, quarter) as prev_year_amount,
        LAG(total_transactions, 1) OVER (ORDER BY year, quarter) as prev_quarter_transactions
    FROM quarterly_metrics
)
SELECT 
    year,
    quarter,
    total_transactions,
    total_amount,
    total_users,
    CASE 
        WHEN prev_quarter_amount > 0 THEN 
            ROUND(((total_amount - prev_quarter_amount) / prev_quarter_amount * 100), 2)
        ELSE NULL 
    END as qoq_growth_rate,
    CASE 
        WHEN prev_year_amount > 0 THEN 
            ROUND(((total_amount - prev_year_amount) / prev_year_amount * 100), 2)
        ELSE NULL 
    END as yoy_growth_rate,
    CASE 
        WHEN prev_quarter_transactions > 0 THEN 
            ROUND(((total_transactions - prev_quarter_transactions) / prev_quarter_transactions * 100), 2)
        ELSE NULL 
    END as transaction_growth_rate
FROM growth_analysis
ORDER BY year, quarter;

-- 4. PAYMENT CATEGORY PERFORMANCE

-- Transaction type performance with trends
SELECT 
    transaction_type,
    COUNT(*) as periods_active,
    SUM(transaction_count) as total_transactions,
    SUM(transaction_amount) as total_amount,
    AVG(transaction_amount) as avg_quarterly_amount,
    ROUND(SUM(transaction_amount) * 100.0 / SUM(SUM(transaction_amount)) OVER(), 2) as market_share_percent,
    MIN(year * 100 + quarter) as first_period,
    MAX(year * 100 + quarter) as last_period
FROM aggregated_transaction
WHERE transaction_type IS NOT NULL
GROUP BY transaction_type
ORDER BY total_amount DESC;

-- Seasonal patterns in payment categories
SELECT 
    transaction_type,
    quarter,
    AVG(transaction_amount) as avg_amount,
    AVG(transaction_count) as avg_transactions,
    STDDEV(transaction_amount) as amount_volatility
FROM aggregated_transaction
WHERE transaction_type IS NOT NULL
GROUP BY transaction_type, quarter
ORDER BY transaction_type, quarter;

-- 5. USER ENGAGEMENT ANALYSIS

-- User engagement patterns by state
SELECT 
    state,
    AVG(registered_users) as avg_users,
    AVG(app_opens) as avg_app_opens,
    ROUND(AVG(app_opens::numeric / NULLIF(registered_users, 0)), 2) as avg_engagement_ratio,
    STDDEV(app_opens::numeric / NULLIF(registered_users, 0)) as engagement_volatility,
    COUNT(*) as data_points
FROM map_user
WHERE registered_users > 0
GROUP BY state
HAVING COUNT(*) >= 4  -- At least 4 quarters of data
ORDER BY avg_engagement_ratio DESC;

-- User growth momentum analysis
WITH user_growth AS (
    SELECT 
        year,
        quarter,
        SUM(registered_users) as total_users,
        LAG(SUM(registered_users), 1) OVER (ORDER BY year, quarter) as prev_users
    FROM aggregated_user
    GROUP BY year, quarter
),
momentum_calc AS (
    SELECT 
        *,
        CASE 
            WHEN prev_users > 0 THEN 
                ROUND(((total_users - prev_users) / prev_users * 100), 2)
            ELSE NULL 
        END as growth_rate,
        LAG(CASE 
            WHEN prev_users > 0 THEN 
                ROUND(((total_users - prev_users) / prev_users * 100), 2)
            ELSE NULL 
        END, 1) OVER (ORDER BY year, quarter) as prev_growth_rate
    FROM user_growth
)
SELECT 
    year,
    quarter,
    total_users,
    growth_rate,
    prev_growth_rate,
    CASE 
        WHEN growth_rate > prev_growth_rate THEN 'Accelerating'
        WHEN growth_rate < prev_growth_rate THEN 'Decelerating'
        ELSE 'Stable'
    END as momentum
FROM momentum_calc
WHERE growth_rate IS NOT NULL
ORDER BY year, quarter;

-- 6. INSURANCE BUSINESS ANALYSIS

-- Insurance market analysis by type and geography
SELECT 
    ai.insurance_type,
    COUNT(DISTINCT ai.year * 100 + ai.quarter) as active_periods,
    SUM(ai.premium_count) as total_policies,
    SUM(ai.premium_amount) as total_premium,
    AVG(ai.premium_amount / NULLIF(ai.premium_count, 0)) as avg_premium_per_policy,
    ROUND(SUM(ai.premium_amount) * 100.0 / SUM(SUM(ai.premium_amount)) OVER(), 2) as market_share
FROM aggregated_insurance ai
WHERE ai.insurance_type IS NOT NULL
GROUP BY ai.insurance_type
ORDER BY total_premium DESC;

-- State-wise insurance penetration
SELECT 
    mi.state,
    SUM(mi.premium_count) as total_policies,
    SUM(mi.premium_amount) as total_premium,
    SUM(mu.registered_users) as total_users,
    ROUND(SUM(mi.premium_count)::numeric / NULLIF(SUM(mu.registered_users), 0) * 100, 2) as insurance_penetration_percent,
    ROUND(SUM(mi.premium_amount)::numeric / NULLIF(SUM(mu.registered_users), 0), 2) as premium_per_user
FROM map_insurance mi
LEFT JOIN map_user mu ON mi.state = mu.state AND mi.year = mu.year AND mi.quarter = mu.quarter
GROUP BY mi.state
HAVING SUM(mu.registered_users) > 0
ORDER BY insurance_penetration_percent DESC;

-- 7. FRAUD DETECTION PATTERNS

-- Identify unusual transaction patterns (potential fraud indicators)
WITH transaction_stats AS (
    SELECT 
        state,
        district,
        AVG(transaction_amount) as avg_amount,
        STDDEV(transaction_amount) as std_amount,
        AVG(transaction_count) as avg_count,
        STDDEV(transaction_count) as std_count
    FROM map_transaction
    WHERE transaction_amount > 0 AND transaction_count > 0
    GROUP BY state, district
),
anomaly_detection AS (
    SELECT 
        mt.*,
        ts.avg_amount,
        ts.std_amount,
        CASE 
            WHEN mt.transaction_amount > (ts.avg_amount + 2 * ts.std_amount) THEN 'High Amount Anomaly'
            WHEN mt.transaction_count > (ts.avg_count + 2 * ts.std_count) THEN 'High Volume Anomaly'
            ELSE 'Normal'
        END as anomaly_flag
    FROM map_transaction mt
    JOIN transaction_stats ts ON mt.state = ts.state AND mt.district = ts.district
    WHERE ts.std_amount > 0 AND ts.std_count > 0
)
SELECT 
    year,
    quarter,
    state,
    district,
    transaction_count,
    transaction_amount,
    anomaly_flag,
    ROUND((transaction_amount - avg_amount) / std_amount, 2) as amount_z_score
FROM anomaly_detection
WHERE anomaly_flag != 'Normal'
ORDER BY ABS((transaction_amount - avg_amount) / std_amount) DESC
LIMIT 100;

-- 8. COMPETITIVE BENCHMARKING

-- Market share analysis by transaction volume and value
SELECT 
    name as entity_name,
    category,
    SUM(transaction_count) as total_transactions,
    SUM(transaction_amount) as total_amount,
    ROUND(SUM(transaction_count) * 100.0 / SUM(SUM(transaction_count)) OVER(), 2) as volume_market_share,
    ROUND(SUM(transaction_amount) * 100.0 / SUM(SUM(transaction_amount)) OVER(), 2) as value_market_share,
    RANK() OVER (PARTITION BY category ORDER BY SUM(transaction_amount) DESC) as rank_by_value,
    RANK() OVER (PARTITION BY category ORDER BY SUM(transaction_count) DESC) as rank_by_volume
FROM top_transaction
GROUP BY name, category
ORDER BY category, total_amount DESC;

-- Performance comparison matrix
WITH performance_metrics AS (
    SELECT 
        tt.name,
        tt.category,
        SUM(tt.transaction_amount) as total_amount,
        SUM(tt.transaction_count) as total_transactions,
        AVG(tt.transaction_amount / NULLIF(tt.transaction_count, 0)) as avg_transaction_size,
        SUM(tu.registered_users) as total_users
    FROM top_transaction tt
    LEFT JOIN top_user tu ON tt.name = tu.name AND tt.year = tu.year AND tt.quarter = tu.quarter AND tt.category = tu.category
    GROUP BY tt.name, tt.category
)
SELECT 
    name,
    category,
    total_amount,
    total_transactions,
    total_users,
    avg_transaction_size,
    ROUND(total_amount / NULLIF(total_users, 0), 2) as revenue_per_user,
    ROUND(total_transactions::numeric / NULLIF(total_users, 0), 2) as transactions_per_user,
    NTILE(4) OVER (PARTITION BY category ORDER BY total_amount) as amount_quartile,
    NTILE(4) OVER (PARTITION BY category ORDER BY total_users) as user_quartile
FROM performance_metrics
WHERE category IN ('state', 'district')
ORDER BY category, total_amount DESC;