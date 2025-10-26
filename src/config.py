"""
Configuration settings for PhonePe Transaction Insights project
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Database Configuration
DATABASE_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': int(os.getenv('DB_PORT', '5432')),
    'database': os.getenv('DB_NAME', 'phonepe_insights'),
    'username': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', 'postgres'),
    'sslmode': os.getenv('DB_SSLMODE', 'prefer'),
    'connect_timeout': int(os.getenv('DB_CONNECT_TIMEOUT', '10')),
}

# Helper: SQLAlchemy URL
def sqlalchemy_url() -> str:
    return (
        f"postgresql+psycopg2://{DATABASE_CONFIG['username']}:{DATABASE_CONFIG['password']}"
        f"@{DATABASE_CONFIG['host']}:{DATABASE_CONFIG['port']}/{DATABASE_CONFIG['database']}"
        f"?sslmode={DATABASE_CONFIG['sslmode']}&connect_timeout={DATABASE_CONFIG['connect_timeout']}"
    )

# GitHub Data Source
GITHUB_REPO_URL = "https://github.com/PhonePe/pulse.git"

# File Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
SQL_DIR = os.path.join(BASE_DIR, "sql")
LOGS_DIR = os.path.join(BASE_DIR, "logs")

# Streamlit Configuration
STREAMLIT_CONFIG = {
    'page_title': 'PhonePe Transaction Insights',
    'page_icon': '📱',
    'layout': 'wide',
    'initial_sidebar_state': 'expanded'
}

# Visualization Settings
PLOT_COLORS = {
    'primary': '#5d2e5d',
    'secondary': '#8b5a8c',
    'accent': '#f39c12',
    'success': '#2ecc71',
    'danger': '#e74c3c',
    'warning': '#f1c40f',
    'info': '#3498db'
}

# Data Categories
TRANSACTION_CATEGORIES = [
    'Recharge & bill payments',
    'Peer-to-peer payments',
    'Merchant payments',
    'Financial Services',
    'Others'
]

INSURANCE_CATEGORIES = [
    'Health Insurance',
    'Life Insurance',
    'Motor Insurance',
    'Travel Insurance',
    'Others'
]

# Map Configuration
INDIA_COORDINATES = {'latitude': 20.5937, 'longitude': 78.9629, 'zoom': 4}