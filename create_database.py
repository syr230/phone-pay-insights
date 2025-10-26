"""
Create the phonepe_insights database if it doesn't exist
"""
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import os
from dotenv import load_dotenv

load_dotenv()

def create_database():
    """Create the phonepe_insights database"""
    try:
        # Connect to default 'postgres' database
        conn = psycopg2.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            port=os.getenv('DB_PORT', '5432'),
            database='postgres',  # Connect to default database
            user=os.getenv('DB_USER', 'postgres'),
            password=os.getenv('DB_PASSWORD', 'postgres')
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # Check if database exists
        cursor.execute("SELECT 1 FROM pg_database WHERE datname='phonepe_insights'")
        exists = cursor.fetchone()
        
        if exists:
            print("✅ Database 'phonepe_insights' already exists")
        else:
            # Create database
            cursor.execute("CREATE DATABASE phonepe_insights")
            print("✅ Database 'phonepe_insights' created successfully")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error creating database: {e}")
        return False
    
    return True

if __name__ == "__main__":
    if create_database():
        print("\n🎉 Database setup complete!")
        print("Next steps:")
        print("1. Run: python src/database_setup.py (to create tables)")
        print("2. Run: python src/data_extraction.py (to load data)")
        print("3. Run: streamlit run streamlit_app/main.py (to launch dashboard)")
    else:
        print("\n❌ Database creation failed. Please check your PostgreSQL connection.")