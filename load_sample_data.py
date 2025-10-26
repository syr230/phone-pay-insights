"""
Load sample data into database for testing
"""
import sys
sys.path.append('src')

import pandas as pd
from sqlalchemy import text
from database_setup import DatabaseManager

def load_sample_data():
    db = DatabaseManager()
    db.connect()
    
    # Drop dependent views and tables with CASCADE
    print("🗑️  Dropping existing tables and views...")
    with db.engine.begin() as conn:
        # Drop views first
        conn.execute(text("DROP VIEW IF EXISTS v_transaction_summary CASCADE"))
        conn.execute(text("DROP VIEW IF EXISTS v_user_summary CASCADE"))
        conn.execute(text("DROP VIEW IF EXISTS v_insurance_summary CASCADE"))
        
        # Drop tables with CASCADE (will drop any remaining dependent objects)
        tables_to_drop = [
            'aggregated_transaction',
            'aggregated_user',
            'aggregated_insurance',
            'map_transaction',
            'map_user',
            'map_insurance',
            'top_transaction',
            'top_user',
            'top_insurance'
        ]
        
        for table in tables_to_drop:
            conn.execute(text(f"DROP TABLE IF EXISTS {table} CASCADE"))
    
    print("✅ Cleanup complete\n")
    
    # Recreate schema
    print("🏗️  Creating fresh schema...")
    db.create_database_schema()
    
    # Sample aggregated transactions
    print("📊 Loading aggregated transactions...")
    agg_txn = pd.DataFrame({
        'year': [2023, 2023, 2023, 2024] * 3,
        'quarter': [1, 2, 3, 1] * 3,
        'transaction_type': ['Peer-to-peer'] * 4 + ['Merchant'] * 4 + ['Recharge'] * 4,
        'transaction_count': [1000000, 1200000, 1500000, 1800000] * 3,
        'transaction_amount': [50000000, 60000000, 75000000, 90000000] * 3,
    })
    db.insert_dataframe(agg_txn, 'aggregated_transaction', if_exists='append')
    
    # Sample map transactions (with state)
    print("🗺️  Loading map transactions...")
    map_txn = pd.DataFrame({
        'state': ['Karnataka', 'Maharashtra', 'Tamil Nadu', 'Delhi', 'Telangana'] * 8,
        'year': [2023] * 20 + [2024] * 20,
        'quarter': ([1] * 5 + [2] * 5 + [3] * 5 + [4] * 5) * 2,
        'district': ['Bangalore', 'Mumbai', 'Chennai', 'Central Delhi', 'Hyderabad'] * 8,
        'transaction_count': [500000, 600000, 450000, 400000, 550000] * 8,
        'transaction_amount': [25000000, 30000000, 22500000, 20000000, 27500000] * 8,
    })
    db.insert_dataframe(map_txn, 'map_transaction', if_exists='append')
    
    # Sample users
    print("👥 Loading aggregated users...")
    agg_user = pd.DataFrame({
        'year': [2023, 2023, 2023, 2024] * 2,
        'quarter': [1, 2, 3, 1] * 2,
        'brand': ['Samsung'] * 4 + ['Xiaomi'] * 4,
        'registered_users': [5000000, 5500000, 6000000, 6500000] * 2,
        'app_opens': [100000000, 110000000, 120000000, 130000000] * 2,
    })
    db.insert_dataframe(agg_user, 'aggregated_user', if_exists='append')
    
    # Sample insurance data
    print("🏥 Loading insurance data...")
    agg_insurance = pd.DataFrame({
        'year': [2023, 2023, 2024] * 2,
        'quarter': [1, 2, 1] * 2,
        'insurance_type': ['Health'] * 3 + ['Life'] * 3,
        'premium_count': [100000, 120000, 150000] * 2,
        'premium_amount': [5000000, 6000000, 7500000] * 2,
    })
    db.insert_dataframe(agg_insurance, 'aggregated_insurance', if_exists='append')
    
    print("\n✅ Sample data loaded successfully!")
    
    # Verify
    print("\n📊 Data counts:")
    for table in ['aggregated_transaction', 'map_transaction', 'aggregated_user', 'aggregated_insurance']:
        info = db.get_table_info(table)
        print(f"  {table}: {info['row_count']} rows")
    
    # Test summary query
    print("\n🔍 Testing summary query...")
    from database_setup import BusinessQueryExecutor
    bq = BusinessQueryExecutor(db)
    summary = bq.get_summary_data()
    print(f"  Total Transactions: {summary.get('total_transactions', 0):,}")
    print(f"  Total Amount: ₹{summary.get('total_amount', 0):,.2f}")
    print(f"  Total Users: {summary.get('total_users', 0):,}")
    print(f"  Total States: {summary.get('total_states', 0)}")
    
    db.close()
    print("\n🎉 All done! You can now run the dashboard:")
    print("   streamlit run streamlit_app/main.py")

if __name__ == "__main__":
    load_sample_data()