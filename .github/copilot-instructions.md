# Copilot Instructions for PhonePe Transaction Insights Dashboard

## Project Overview
A production-ready data analytics and visualization platform for PhonePe Pulse transaction data.

**Tech Stack:**
- Backend: Python 3.8+, PostgreSQL 13+
- Web Framework: Streamlit
- Data Processing: Pandas, NumPy, SQLAlchemy
- Visualization: Plotly, Matplotlib, Seaborn

## Project Structure
```
phonepay/
├── src/                      # Core application logic
│   ├── config.py            # Configuration & environment variables
│   ├── database_setup.py    # Database manager & query executor
│   ├── data_extraction.py   # PhonePe Pulse data extraction
│   └── data_analysis.py     # Analytics & insights generation
├── streamlit_app/           # Streamlit dashboard
│   └── main.py              # Main dashboard application
├── sql/                     # Database schemas
│   └── create_tables.sql    # Table definitions
├── notebooks/               # Jupyter notebooks for EDA
├── .github/                 # GitHub configuration
│   └── copilot-instructions.md
├── .env.example             # Environment template
├── requirements.txt         # Python dependencies
└── README.md               # Project documentation
```

## Development Guidelines

### Code Style
- Follow PEP 8 for Python code
- Use type hints where applicable
- Document functions with docstrings
- Keep functions focused and modular

### Database Conventions
- Use snake_case for table/column names
- Always use COALESCE in aggregation queries to avoid NULLs
- Add indexes for frequently queried columns
- Use transactions for data modifications

### Streamlit Best Practices
- Use `@st.cache_data` for expensive operations
- Implement proper error handling with try/except
- Provide user-friendly error messages
- Use safe formatters for numeric display (handle None/NaN)

### Adding New Features
1. Define SQL queries in `BusinessQueryExecutor` class
2. Add data loading in `load_data()` function
3. Implement UI in appropriate analysis section
4. Add error handling and empty state checks
5. Update README.md with new functionality

### Testing
- Test database connections before deploying
- Verify queries return expected data types
- Check dashboard renders correctly with empty/null data
- Test all analysis sections independently

## Common Tasks

### Adding a New Analysis Module
```python
# 1. Add query method to BusinessQueryExecutor
def get_new_analysis(self) -> pd.DataFrame:
    q = "SELECT ... FROM table WHERE ..."
    return self.db.execute_query(q)

# 2. Load data in main.py
data = {
    'new_analysis': executor.get_new_analysis()
}

# 3. Add UI section
elif analysis_type == "New Analysis":
    st.header("New Analysis")
    if not filtered_data['new_analysis'].empty:
        # Render charts/tables
```

### Troubleshooting
- **Connection errors**: Check .env credentials, verify PostgreSQL is running
- **Import errors**: Ensure all dependencies in requirements.txt
- **Query errors**: Verify table/column names, check for NULL handling
- **Display errors**: Use safe formatters (`fmt_int`, `fmt_money`) for all numbers

## Environment Setup
```bash
# Clone & setup
git clone <repo-url>
cd phonepe-insights
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt

# Configure
copy .env.example .env
# Edit .env with your DB credentials

# Initialize database
python src/database_setup.py
python load_sample_data.py  # Optional: load test data

# Run dashboard
streamlit run streamlit_app/main.py
```

## Deployment Checklist
- [ ] All dependencies listed in requirements.txt
- [ ] .env added to .gitignore
- [ ] Database credentials secured
- [ ] Error handling implemented
- [ ] README.md updated
- [ ] Sample data script tested
- [ ] All analysis sections functional

---

**For questions or contributions, see README.md or create an issue.**
