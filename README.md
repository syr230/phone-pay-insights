# PhonePe Transaction Insights

## Project Overview
This project analyzes PhonePe transaction data to provide insights into payment patterns, user engagement, and geographical trends. It includes data extraction, SQL database operations, Python analysis, and an interactive Streamlit dashboard.

## Skills Developed
- Data Extraction
- SQL Proficiency
- Data Visualization
- Analytical Thinking
- Documentation
- Streamlit Development

## Domain
Finance/Payment Systems

## Project Structure
```
phonepay/
├── src/                    # Source code
│   ├── data_extraction.py  # Data extraction from GitHub
│   ├── database_setup.py   # SQL database operations
│   ├── data_analysis.py    # Python data analysis
│   └── config.py          # Configuration settings
├── sql/                    # SQL scripts
│   ├── create_tables.sql   # Database schema
│   ├── business_queries.sql # Analysis queries
│   └── sample_data.sql     # Sample data insertion
├── streamlit_app/          # Streamlit dashboard
│   ├── main.py            # Main dashboard
│   ├── pages/             # Dashboard pages
│   └── utils/             # Utility functions
├── data/                   # Data files
├── notebooks/              # Jupyter notebooks for EDA
├── docs/                   # Documentation
└── requirements.txt        # Python dependencies
```

## Business Use Cases
- Customer Segmentation
- Fraud Detection
- Geographical Insights
- Payment Performance Analysis
- User Engagement Monitoring
- Product Development Insights
- Insurance Analytics
- Marketing Optimization
- Trend Analysis
- Competitive Benchmarking

## Database Schema

### Aggregated Tables
- `aggregated_user`: User-related aggregated data
- `aggregated_transaction`: Transaction aggregated values
- `aggregated_insurance`: Insurance aggregated data

### Map Tables
- `map_user`: User mapping information
- `map_transaction`: State and district level transaction mapping
- `map_insurance`: Insurance mapping data

### Top Tables
- `top_user`: Top performing users
- `top_transaction`: Top states, districts, and pin codes
- `top_insurance`: Top insurance categories

## Quick Start

### Option 1: Automated Setup
```bash
# Run the setup script (recommended)
python setup.py

# Follow the prompts for database configuration
# Then run the complete pipeline:
python run_pipeline.py
```

### Option 2: Manual Setup

#### 1. Environment Setup
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate     # Windows
source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

#### 2. Database Configuration
```bash
# Copy environment template
copy .env.example .env    # Windows
cp .env.example .env      # Linux/Mac

# Edit .env file with your database credentials
# DB_HOST=localhost
# DB_PORT=5432
# DB_NAME=phonepe_insights
# DB_USER=postgres
# DB_PASSWORD=your_password
```

#### 3. Data Pipeline
```bash
# Extract data from GitHub repository
python src/data_extraction.py

# Setup database schema and load data
python src/database_setup.py

# Run comprehensive analysis
python src/data_analysis.py
```

#### 4. Launch Dashboard
```bash
# Start interactive Streamlit dashboard
streamlit run streamlit_app/main.py

# Access dashboard at: http://localhost:8501
```

## Technology Stack
- **Python**: Data processing and analysis
- **SQL**: Database operations (PostgreSQL/MySQL)
- **Streamlit**: Interactive dashboard
- **Pandas**: Data manipulation
- **Matplotlib/Seaborn**: Data visualization
- **Plotly**: Interactive maps
- **SQLAlchemy**: Database ORM

## Project Deliverables
1. Source code for data extraction, SQL queries, and Streamlit application
2. Comprehensive documentation
3. Interactive dashboard with visualizations
4. Analysis insights and recommendations
5. Presentation materials

## Evaluation Metrics
- Code Quality and Best Practices
- SQL Query Efficiency
- Data Visualization Effectiveness
- Insights Validity and Actionability
- Documentation Completeness

## Timeline
- Project Duration: 14 days
- Milestones:
  - Days 1-3: Data extraction and database setup
  - Days 4-7: SQL analysis and Python data processing
  - Days 8-11: Streamlit dashboard development
  - Days 12-14: Documentation and final testing

## Data Source
GitHub Repository: [PhonePe Pulse Data](https://github.com/PhonePe/pulse)

## License
This project is for educational purposes.