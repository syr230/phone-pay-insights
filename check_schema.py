"""
Quick script to check actual database schema
"""
import sys
sys.path.append('src')

from database_setup import DatabaseManager

def check_schema():
    db = DatabaseManager()
    db.connect()
    
    tables = db.get_all_tables()
    print("📋 Tables found:", tables)
    
    for table in tables:
        print(f"\n🔍 Columns in {table}:")
        q = f"""
        SELECT column_name, data_type 
        FROM information_schema.columns 
        WHERE table_name = '{table}'
        ORDER BY ordinal_position
        """
        result = db.execute_query(q)
        for _, row in result.iterrows():
            print(f"  - {row['column_name']}: {row['data_type']}")
    
    db.close()

if __name__ == "__main__":
    check_schema()