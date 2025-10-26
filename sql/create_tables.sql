-- PhonePe Transaction Insights Database Schema
-- Creates tables for aggregated, map, and top data categories

-- Drop existing tables if needed
DROP TABLE IF EXISTS aggregated_transaction CASCADE;
DROP TABLE IF EXISTS aggregated_user CASCADE;
DROP TABLE IF EXISTS aggregated_insurance CASCADE;
DROP TABLE IF EXISTS map_transaction CASCADE;
DROP TABLE IF EXISTS map_user CASCADE;
DROP TABLE IF EXISTS map_insurance CASCADE;
DROP TABLE IF EXISTS top_transaction CASCADE;
DROP TABLE IF EXISTS top_user CASCADE;
DROP TABLE IF EXISTS top_insurance CASCADE;

-- Aggregated Transaction (by year, quarter, transaction type - NO state)
CREATE TABLE IF NOT EXISTS aggregated_transaction (
    id SERIAL PRIMARY KEY,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    transaction_type VARCHAR(100),
    transaction_count BIGINT DEFAULT 0,
    transaction_amount DECIMAL(20, 2) DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_agg_transaction UNIQUE (year, quarter, transaction_type)
);

-- Aggregated User (by year, quarter, brand - NO state)
CREATE TABLE IF NOT EXISTS aggregated_user (
    id SERIAL PRIMARY KEY,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    brand VARCHAR(100),
    registered_users BIGINT DEFAULT 0,
    app_opens BIGINT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_agg_user UNIQUE (year, quarter, brand)
);

-- Aggregated Insurance (by year, quarter, insurance type - NO state)
CREATE TABLE IF NOT EXISTS aggregated_insurance (
    id SERIAL PRIMARY KEY,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    insurance_type VARCHAR(100),
    premium_count BIGINT DEFAULT 0,
    premium_amount DECIMAL(20, 2) DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_agg_insurance UNIQUE (year, quarter, insurance_type)
);

-- Map Transaction (HAS state and district)
CREATE TABLE IF NOT EXISTS map_transaction (
    id SERIAL PRIMARY KEY,
    state VARCHAR(100) NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    district VARCHAR(100),
    transaction_count BIGINT DEFAULT 0,
    transaction_amount DECIMAL(20, 2) DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_map_transaction UNIQUE (state, year, quarter, district)
);

-- Map User (HAS state and district)
CREATE TABLE IF NOT EXISTS map_user (
    id SERIAL PRIMARY KEY,
    state VARCHAR(100) NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    district VARCHAR(100),
    registered_users BIGINT DEFAULT 0,
    app_opens BIGINT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_map_user UNIQUE (state, year, quarter, district)
);

-- Map Insurance (HAS state and district)
CREATE TABLE IF NOT EXISTS map_insurance (
    id SERIAL PRIMARY KEY,
    state VARCHAR(100) NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    district VARCHAR(100),
    premium_count BIGINT DEFAULT 0,
    premium_amount DECIMAL(20, 2) DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_map_insurance UNIQUE (state, year, quarter, district)
);

-- Top Transaction (by state/district/pincode)
CREATE TABLE IF NOT EXISTS top_transaction (
    id SERIAL PRIMARY KEY,
    state VARCHAR(100) NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    entity_type VARCHAR(20) NOT NULL, -- 'district' or 'pincode'
    entity_name VARCHAR(100) NOT NULL,
    transaction_count BIGINT DEFAULT 0,
    transaction_amount DECIMAL(20, 2) DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Top User (by state/district/pincode)
CREATE TABLE IF NOT EXISTS top_user (
    id SERIAL PRIMARY KEY,
    state VARCHAR(100) NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    entity_type VARCHAR(20) NOT NULL,
    entity_name VARCHAR(100) NOT NULL,
    registered_users BIGINT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Top Insurance (by state/district/pincode)
CREATE TABLE IF NOT EXISTS top_insurance (
    id SERIAL PRIMARY KEY,
    state VARCHAR(100) NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    entity_type VARCHAR(20) NOT NULL,
    entity_name VARCHAR(100) NOT NULL,
    premium_count BIGINT DEFAULT 0,
    premium_amount DECIMAL(20, 2) DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_agg_txn_year_quarter ON aggregated_transaction(year, quarter);
CREATE INDEX IF NOT EXISTS idx_agg_user_year_quarter ON aggregated_user(year, quarter);
CREATE INDEX IF NOT EXISTS idx_map_txn_state ON map_transaction(state, year, quarter);
CREATE INDEX IF NOT EXISTS idx_map_user_state ON map_user(state, year, quarter);
CREATE INDEX IF NOT EXISTS idx_top_txn_state ON top_transaction(state, year, quarter);
CREATE INDEX IF NOT EXISTS idx_top_user_state ON top_user(state, year, quarter);