"""
Main Streamlit Dashboard for PhonePe Transaction Insights
Interactive web application for exploring PhonePe transaction data
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
import sys
import os
from datetime import datetime, timedelta

# Add src directory to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from database_setup import DatabaseManager, BusinessQueryExecutor
from config import STREAMLIT_CONFIG, PLOT_COLORS, INDIA_COORDINATES

# Page configuration
st.set_page_config(
    page_title=STREAMLIT_CONFIG['page_title'],
    page_icon=STREAMLIT_CONFIG['page_icon'],
    layout=STREAMLIT_CONFIG['layout'],
    initial_sidebar_state=STREAMLIT_CONFIG['initial_sidebar_state']
)

# Custom CSS for better styling
st.markdown("""
<style>
.main-header {
    font-size: 3rem;
    font-weight: bold;
    color: #5d2e5d;
    text-align: center;
    margin-bottom: 2rem;
}
.metric-card {
    background-color: #f0f2f6;
    padding: 1rem;
    border-radius: 10px;
    border-left: 5px solid #5d2e5d;
}
.insight-box {
    background-color: #e8f4fd;
    padding: 1rem;
    border-radius: 10px;
    border-left: 5px solid #3498db;
    margin: 1rem 0;
}
.sidebar-content {
    background-color: #f8f9fa;
    padding: 1rem;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

def _to_number(val, default=0.0):
    try:
        if val is None:
            return default
        if isinstance(val, (int, float)):
            return float(val)
        s = str(val).strip()
        if s == "" or s.lower() == "none":
            return default
        return float(s)
    except Exception:
        return default

def fmt_int(val, default=0):
    return f"{int(round(_to_number(val, default))):,}"

def fmt_money(val, default=0.0, decimals=2):
    return f"{_to_number(val, default):,.{decimals}f}"

@st.cache_data
def load_data():
    """Load all data from database with proper error handling"""
    try:
        db_manager = DatabaseManager()
        executor = BusinessQueryExecutor(db_manager)
        
        data = {
            'transaction_trends': executor.get_transaction_trends(2018, 2024),
            'user_trends': executor.get_user_trends(2018, 2024),
            'insurance_trends': executor.get_insurance_trends(2018, 2024),
            'top_states': executor.get_top_states_by_transactions(25),
            'state_wise': executor.get_state_wise_data(),
            'growth_analysis': executor.get_growth_analysis(2018, 2024),
            'transaction_by_type': executor.get_transaction_by_type(2018, 2024),
        }
        
        db_manager.close()
        return data
        
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return None

@st.cache_data
def load_executive_summary():
    """Load executive summary metrics (robust, with COALESCE)"""
    try:
        db_manager = DatabaseManager()

        summary_query = """
        SELECT 
            COALESCE((SELECT SUM(transaction_count) FROM aggregated_transaction), 0) AS total_transactions,
            COALESCE((SELECT SUM(transaction_amount) FROM aggregated_transaction), 0) AS total_amount,
            COALESCE((SELECT SUM(registered_users) FROM aggregated_user), 0) AS total_users,
            COALESCE((SELECT SUM(app_opens) FROM aggregated_user), 0) AS total_app_opens,
            -- Try map_transaction for geo coverage; if missing/empty, these will be 0 and we’ll fill from data later
            COALESCE((SELECT COUNT(DISTINCT state) FROM map_transaction), 0) AS total_states,
            COALESCE((SELECT COUNT(DISTINCT district) FROM map_transaction WHERE district IS NOT NULL), 0) AS total_districts,
            COALESCE((SELECT SUM(premium_count) FROM aggregated_insurance), 0) AS total_policies,
            COALESCE((SELECT SUM(premium_amount) FROM aggregated_insurance), 0) AS total_premium
        """
        result = db_manager.execute_query(summary_query)
        db_manager.close()

        if not result.empty:
            return {k: (0 if pd.isna(v) else v) for k, v in result.iloc[0].to_dict().items()}
        return {}
    except Exception as e:
        st.error(f"Error loading summary: {e}")
        return {}

# Safe number formatting helpers
def _to_number(val, default=0):
    try:
        if val is None:
            return default
        if isinstance(val, (int, float)):
            return val
        s = str(val).strip()
        if s == "" or s.lower() == "none":
            return default
        return float(s)
    except Exception:
        return default

def fmt_int(val, default=0):
    return f"{int(round(_to_number(val, default))):,}"

def fmt_money(val, default=0.0, decimals=2):
    return f"{_to_number(val, default):,.{decimals}f}"

def fmt_float(val, default=0.0, decimals=2):
    return fmt_money(val, default, decimals)

def _build_summary_fallback_from_data(data: dict) -> dict:
    """Fallback summary computed from already loaded dataframes"""
    fallback = {
        'total_transactions': 0,
        'total_amount': 0.0,
        'total_users': 0,
        'total_app_opens': 0,
        'total_states': 0,
        'total_districts': 0,
        'total_policies': 0,
        'total_premium': 0.0,
    }

    # Transactions
    df_tx = data.get('transaction_trends')
    if isinstance(df_tx, pd.DataFrame) and not df_tx.empty:
        if 'total_transactions' in df_tx.columns:
            fallback['total_transactions'] = int(df_tx['total_transactions'].sum())
        if 'total_amount' in df_tx.columns:
            fallback['total_amount'] = float(df_tx['total_amount'].sum())

    # Users
    df_users = data.get('user_trends')
    if isinstance(df_users, pd.DataFrame) and not df_users.empty:
        # registered users tend to be cumulative; take max for sanity
        if 'total_registered_users' in df_users.columns:
            fallback['total_users'] = int(df_users['total_registered_users'].max())
        if 'total_app_opens' in df_users.columns:
            fallback['total_app_opens'] = int(df_users['total_app_opens'].sum())

    # Geo coverage
    df_states = data.get('top_states')
    if isinstance(df_states, pd.DataFrame) and not df_states.empty:
        if 'state_name' in df_states.columns:
            fallback['total_states'] = int(df_states['state_name'].nunique())
        elif 'state' in df_states.columns:
            fallback['total_states'] = int(df_states['state'].nunique())
        # districts usually come from map tables; leave 0 if not available

    # Insurance
    df_ins = data.get('insurance_trends')
    if isinstance(df_ins, pd.DataFrame) and not df_ins.empty:
        if 'total_policies' in df_ins.columns:
            fallback['total_policies'] = int(df_ins['total_policies'].sum())
        if 'total_premium_amount' in df_ins.columns:
            fallback['total_premium'] = float(df_ins['total_premium_amount'].sum())

    return fallback

def create_transaction_trends_chart(df: pd.DataFrame):
    """Simple transaction trends chart: transactions (bar) and amount (line)."""
    if df is None or df.empty:
        return go.Figure()
    # Ensure period column
    df = df.copy()
    if 'period' not in df.columns:
        df['period'] = df['year'].astype(str) + '-Q' + df['quarter'].astype(str)
    grouped = df.groupby('period').agg({'total_transactions': 'sum', 'total_amount': 'sum'}).reset_index()
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Bar(x=grouped['period'], y=grouped['total_transactions'], name='Transactions',
               marker_color=PLOT_COLORS.get('primary', '#636EFA')),
        secondary_y=False
    )
    fig.add_trace(
        go.Scatter(x=grouped['period'], y=grouped['total_amount'], name='Amount (₹)',
                   mode='lines+markers', line=dict(color=PLOT_COLORS.get('secondary', '#EF553B'), width=3)),
        secondary_y=True
    )
    fig.update_layout(title="Transaction Trends", xaxis_title="Period", height=450, hovermode='x unified')
    fig.update_yaxes(title_text="Transactions", secondary_y=False)
    fig.update_yaxes(title_text="Amount (₹)", secondary_y=True)
    return fig

def create_transaction_type_distribution(df: pd.DataFrame):
    """Pie chart / donut for transaction types by amount."""
    if df is None or df.empty or 'transaction_type' not in df.columns:
        return go.Figure()
    grouped = df.groupby('transaction_type').agg({'total_amount': 'sum'}).reset_index()
    fig = go.Figure(data=[go.Pie(labels=grouped['transaction_type'], values=grouped['total_amount'], hole=0.4)])
    fig.update_layout(title="Transaction Amount Share by Type", height=400)
    return fig

def create_geographic_distribution_chart(df: pd.DataFrame):
    """Simple bar chart showing top states by amount; fallback when geojson is not available."""
    if df is None or df.empty:
        return go.Figure()
    df = df.copy()
    name_col = 'state_name' if 'state_name' in df.columns else ('state' if 'state' in df.columns else None)
    if name_col is None:
        return go.Figure()
    grouped = df.groupby(name_col).agg({'total_amount': 'sum'}).reset_index().sort_values('total_amount', ascending=False)
    fig = px.bar(grouped.head(20), x=name_col, y='total_amount', color='total_amount', color_continuous_scale='Blues')
    fig.update_layout(title="Top States by Transaction Amount", xaxis_title="State", yaxis_title="Amount (₹)", height=500)
    return fig

def create_user_engagement_chart(df: pd.DataFrame):
    """Line chart for registered users and app opens over time."""
    if df is None or df.empty:
        return go.Figure()
    df = df.copy()
    if 'period' not in df.columns:
        df['period'] = df['year'].astype(str) + '-Q' + df['quarter'].astype(str)
    fig = go.Figure()
    if 'total_registered_users' in df.columns:
        fig.add_trace(go.Scatter(x=df['period'], y=df['total_registered_users'], mode='lines+markers',
                                 name='Registered Users', line=dict(color=PLOT_COLORS.get('primary', '#636EFA'))))
    if 'total_app_opens' in df.columns:
        fig.add_trace(go.Scatter(x=df['period'], y=df['total_app_opens'], mode='lines+markers',
                                 name='App Opens', line=dict(color=PLOT_COLORS.get('info', '#00CC96'))))
    fig.update_layout(title="User Engagement Over Time", xaxis_title="Period", yaxis_title="Count", height=450, hovermode='x unified')
    return fig

def create_insurance_trends_chart(df: pd.DataFrame):
    """Line chart for insurance policies and premium amounts."""
    if df is None or df.empty:
        return go.Figure()
    df = df.copy()
    if 'period' not in df.columns:
        df['period'] = df['year'].astype(str) + '-Q' + df['quarter'].astype(str)
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    if 'total_policies' in df.columns:
        fig.add_trace(go.Bar(x=df['period'], y=df['total_policies'], name='Policies', marker_color=PLOT_COLORS.get('primary', '#636EFA')), secondary_y=False)
    if 'total_premium_amount' in df.columns:
        fig.add_trace(go.Scatter(x=df['period'], y=df['total_premium_amount'], name='Premium Amount (₹)', mode='lines+markers', line=dict(color=PLOT_COLORS.get('secondary', '#EF553B'))), secondary_y=True)
    fig.update_layout(title="Insurance Trends", xaxis_title="Period", height=450, hovermode='x unified')
    fig.update_yaxes(title_text="Policies", secondary_y=False)
    fig.update_yaxes(title_text="Premium Amount (₹)", secondary_y=True)
    return fig

def main():
    """Main Streamlit application"""
    # Header
    st.markdown('<h1 class="main-header">📱 PhonePe Transaction Insights Dashboard</h1>', unsafe_allow_html=True)

    # Load data
    with st.spinner("Loading data..."):
        data = load_data()
        summary = load_executive_summary()

    # Fallback summary if DB returns empty/zeros
    fallback = _build_summary_fallback_from_data(data)
    merged_summary = dict(fallback)
    merged_summary.update({k: v for k, v in (summary or {}).items() if v not in [None, 0, 0.0]})

    # Use merged_summary going forward
    summary = merged_summary

    if not data:
        st.error("Unable to load data. Please check database connection.")
        return

    # Sidebar filters
    st.sidebar.markdown('<div class="sidebar-content">', unsafe_allow_html=True)
    st.sidebar.header("🔧 Dashboard Controls")
    
    # Date range filter (if applicable)
    if not data['transaction_trends'].empty:
        years = sorted(data['transaction_trends']['year'].unique())
        selected_years = st.sidebar.multiselect(
            "Select Years", 
            years, 
            default=years[-3:] if len(years) >= 3 else years
        )
        
        quarters = [1, 2, 3, 4]
        selected_quarters = st.sidebar.multiselect(
            "Select Quarters",
            quarters,
            default=quarters
        )
    else:
        selected_years = []
        selected_quarters = []
    
    # Analysis type
    analysis_type = st.sidebar.selectbox(
        "Select Analysis View",
        ["Executive Summary", "Transaction Analysis", "Geographic Analysis", 
         "User Engagement", "Insurance Business", "Growth Analysis"]
    )
    
    st.sidebar.markdown('</div>', unsafe_allow_html=True)
    
    # Filter data based on selections
    filtered_data = {}
    for key, df in data.items():
        if not df.empty and 'year' in df.columns:
            filtered_df = df[
                (df['year'].isin(selected_years)) & 
                (df['quarter'].isin(selected_quarters))
            ] if selected_years and selected_quarters else df
            filtered_data[key] = filtered_df
        else:
            filtered_data[key] = df
    
    # Executive Summary Dashboard
    if analysis_type == "Executive Summary":
        st.header("📊 Executive Summary")

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Transactions", fmt_int(summary.get('total_transactions', 0)))
        with col2:
            # Show in billions for readability
            st.metric("Total Amount", f"₹{fmt_float(summary.get('total_amount', 0.0)/1e9, 0)}B")
        with col3:
            st.metric("Registered Users", fmt_int(summary.get('total_users', 0)))
        with col4:
            st.metric(
                "Geographic Coverage",
                f"{int(summary.get('total_states', 0))} States, {int(summary.get('total_districts', 0))} Districts",
            )

        col5, col6, col7, col8 = st.columns(4)
        with col5:
            tx = summary.get('total_transactions', 0) or 1
            avg_transaction = (summary.get('total_amount', 0.0) or 0.0) / max(tx, 1)
            st.metric("Avg Transaction Size", f"₹{fmt_float(avg_transaction, 0, 2)}")
        with col6:
            users = summary.get('total_users', 0) or 1
            engagement_ratio = (summary.get('total_app_opens', 0) or 0) / max(users, 1)
            st.metric("User Engagement", f"{fmt_float(engagement_ratio, 0, 1)}x")
        with col7:
            st.metric("Insurance Policies", fmt_int(summary.get('total_policies', 0)))
        with col8:
            st.metric("Insurance Premium", f"₹{fmt_float((summary.get('total_premium', 0.0) or 0.0)/1e9, 0)}B")

        # Visualizations
        st.subheader("📈 Key Trends")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if not filtered_data['transaction_trends'].empty:
                fig_trends = create_transaction_trends_chart(filtered_data['transaction_trends'])
                st.plotly_chart(fig_trends, use_container_width=True)
        
        with col2:
            if not filtered_data['transaction_trends'].empty:
                fig_types = create_transaction_type_distribution(filtered_data['transaction_trends'])
                st.plotly_chart(fig_types, use_container_width=True)
    
    # Transaction Analysis
    elif analysis_type == "Transaction Analysis":
        st.header("💳 Transaction Analysis")
        
        if not filtered_data['transaction_trends'].empty:
            # Overview metrics
            total_transactions = filtered_data['transaction_trends']['total_transactions'].sum()
            total_amount = filtered_data['transaction_trends']['total_amount'].sum()
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Transactions in Period", f"{total_transactions:,}")
            with col2:
                st.metric("Amount in Period", f"₹{total_amount/1e9:.2f}B")
            with col3:
                avg_per_transaction = total_amount / max(total_transactions, 1)
                st.metric("Avg per Transaction", f"₹{avg_per_transaction:.2f}")
            
            # Trend chart
            fig_trends = create_transaction_trends_chart(filtered_data['transaction_trends'])
            st.plotly_chart(fig_trends, use_container_width=True)
            
            # Transaction type analysis
            st.subheader("Payment Method Performance")
            
            type_performance = filtered_data['transaction_trends'].groupby('transaction_type').agg({
                'total_transactions': 'sum',
                'total_amount': 'sum'
            }).reset_index()
            type_performance['avg_transaction_size'] = type_performance['total_amount'] / type_performance['total_transactions']
            type_performance = type_performance.sort_values('total_amount', ascending=False)
            
            st.dataframe(
                type_performance.round(2),
                use_container_width=True,
                hide_index=True
            )
            
            # Distribution chart
            fig_distribution = create_transaction_type_distribution(filtered_data['transaction_trends'])
            st.plotly_chart(fig_distribution, use_container_width=True)
    
    # Geographic Analysis
    elif analysis_type == "Geographic Analysis":
        st.header("🗺️ Geographic Analysis")
        
        if not filtered_data['top_states'].empty:
            # State performance metrics
            top_5_states = filtered_data['top_states'].head(5)
            
            st.subheader("Top Performing States")
            for i, (_, state) in enumerate(top_5_states.iterrows()):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric(f"#{i+1} {state['state_name']}", f"₹{state['total_amount']/1e9:.2f}B")
                with col2:
                    st.metric("Transactions", f"{state['total_transactions']:,}")
                with col3:
                    avg_size = state['total_amount'] / max(state['total_transactions'], 1)
                    st.metric("Avg Size", f"₹{avg_size:.2f}")
            
            # Geographic distribution chart
            fig_geo = create_geographic_distribution_chart(filtered_data['top_states'])
            st.plotly_chart(fig_geo, use_container_width=True)
            
            # State performance comparison
            if not filtered_data['state_performance'].empty:
                st.subheader("State Performance Analysis")
                
                fig_scatter = go.Figure()
                fig_scatter.add_trace(go.Scatter(
                    x=filtered_data['state_performance']['total_users'],
                    y=filtered_data['state_performance']['engagement_ratio'],
                    mode='markers',
                    marker=dict(
                        size=filtered_data['state_performance']['total_app_opens']/1000,
                        color=PLOT_COLORS['primary'],
                        opacity=0.7,
                        sizemode='diameter',
                        sizeref=2.*max(filtered_data['state_performance']['total_app_opens']/1000)/(40.**2),
                        sizemin=4
                    ),
                    text=filtered_data['state_performance']['state'],
                    hovertemplate='<b>%{text}</b><br>Users: %{x:,}<br>Engagement: %{y:.2f}<extra></extra>'
                ))
                
                fig_scatter.update_layout(
                    title="User Base vs Engagement by State",
                    xaxis_title="Total Registered Users",
                    yaxis_title="Engagement Ratio (App Opens / Users)",
                    height=500
                )
                
                st.plotly_chart(fig_scatter, use_container_width=True)
    
    # User Engagement Analysis
    elif analysis_type == "User Engagement":
        st.header("👥 User Engagement Analysis")
        
        if not filtered_data['user_trends'].empty:
            # Calculate growth metrics
            latest_users = filtered_data['user_trends'].iloc[-1]['total_registered_users']
            latest_opens = filtered_data['user_trends'].iloc[-1]['total_app_opens']
            engagement_ratio = latest_opens / max(latest_users, 1)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Current Users", f"{latest_users:,}")
            with col2:
                st.metric("Current App Opens", f"{latest_opens:,}")
            with col3:
                st.metric("Engagement Ratio", f"{engagement_ratio:.1f}x")
            
            # User engagement chart
            fig_engagement = create_user_engagement_chart(filtered_data['user_trends'])
            st.plotly_chart(fig_engagement, use_container_width=True)
            
            # Growth analysis
            if len(filtered_data['user_trends']) > 1:
                filtered_data['user_trends']['user_growth'] = filtered_data['user_trends']['total_registered_users'].pct_change() * 100
                filtered_data['user_trends']['opens_growth'] = filtered_data['user_trends']['total_app_opens'].pct_change() * 100
                
                st.subheader("Growth Rate Analysis")
                
                recent_data = filtered_data['user_trends'].tail(8)  # Last 8 quarters
                recent_data['period'] = recent_data['year'].astype(str) + '-Q' + recent_data['quarter'].astype(str)
                
                fig_growth = go.Figure()
                
                fig_growth.add_trace(go.Bar(
                    x=recent_data['period'],
                    y=recent_data['user_growth'],
                    name='User Growth %',
                    marker_color=PLOT_COLORS['success']
                ))
                
                fig_growth.add_trace(go.Bar(
                    x=recent_data['period'],
                    y=recent_data['opens_growth'],
                    name='App Opens Growth %',
                    marker_color=PLOT_COLORS['info']
                ))
                
                fig_growth.update_layout(
                    title="Quarter-over-Quarter Growth Rates",
                    xaxis_title="Period",
                    yaxis_title="Growth Rate (%)",
                    barmode='group',
                    height=400
                )
                
                st.plotly_chart(fig_growth, use_container_width=True)
    
    # Insurance Business Analysis
    elif analysis_type == "Insurance Business":
        st.header("🛡️ Insurance Business Analysis")
        
        if not filtered_data['insurance_trends'].empty:
            # Insurance metrics
            total_policies = filtered_data['insurance_trends']['total_policies'].sum()
            total_premium = filtered_data['insurance_trends']['total_premium_amount'].sum()
            avg_premium = total_premium / max(total_policies, 1)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Policies", fmt_int(total_policies))
            with col2:
                st.metric("Total Premium", f"₹{fmt_float(total_premium/1e9, 0)}B")
            with col3:
                st.metric("Avg Premium/Policy", f"₹{avg_premium:.2f}")
            
            # Insurance trends chart
            fig_insurance = create_insurance_trends_chart(filtered_data['insurance_trends'])
            st.plotly_chart(fig_insurance, use_container_width=True)
            
            # Insurance type analysis
            st.subheader("Insurance Product Performance")
            
            type_analysis = filtered_data['insurance_trends'].groupby('insurance_type').agg({
                'total_policies': 'sum',
                'total_premium_amount': 'sum'
            }).reset_index()
            type_analysis['avg_premium_per_policy'] = type_analysis['total_premium_amount'] / type_analysis['total_policies']
            type_analysis['market_share'] = (type_analysis['total_premium_amount'] / type_analysis['total_premium_amount'].sum()) * 100
            
            st.dataframe(
                type_analysis.round(2),
                use_container_width=True,
                hide_index=True
            )
    
    # Growth Analysis
    elif analysis_type == "Growth Analysis":
        st.header("📈 Growth Analysis")
        
        if filtered_data is None or 'growth_analysis' not in filtered_data:
            st.warning("Growth analysis data not available")
            return
        
        growth_data = filtered_data.get('growth_analysis')
        
        if growth_data is None or growth_data.empty:
            st.info("No growth data available for the selected period. Try loading sample data.")
            return
        
        # Display growth metrics
        st.subheader("📊 Quarter-over-Quarter (QoQ) Growth")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Latest QoQ transaction growth
            if not growth_data.empty:
                latest_qoq_txn = growth_data.iloc[-1]['qoq_txn_growth'] if 'qoq_txn_growth' in growth_data.columns else 0
                latest_qoq_amt = growth_data.iloc[-1]['qoq_amount_growth'] if 'qoq_amount_growth' in growth_data.columns else 0
                
                st.metric(
                    "Latest QoQ Transaction Growth",
                    f"{latest_qoq_txn:.2f}%",
                    delta=f"{latest_qoq_txn:.2f}%" if latest_qoq_txn != 0 else None
                )
        
        with col2:
            st.metric(
                "Latest QoQ Amount Growth",
                f"{latest_qoq_amt:.2f}%",
                delta=f"{latest_qoq_amt:.2f}%" if latest_qoq_amt != 0 else None
            )
        
        # QoQ Growth Chart
        if 'qoq_txn_growth' in growth_data.columns and 'qoq_amount_growth' in growth_data.columns:
            fig_qoq = go.Figure()
            
            growth_data['period'] = growth_data['year'].astype(str) + '-Q' + growth_data['quarter'].astype(str)
            
            fig_qoq.add_trace(go.Scatter(
                x=growth_data['period'],
                y=growth_data['qoq_txn_growth'],
                mode='lines+markers',
                name='Transaction Count Growth %',
                line=dict(color=PLOT_COLORS['primary'], width=3)
            ))
            
            fig_qoq.add_trace(go.Scatter(
                x=growth_data['period'],
                y=growth_data['qoq_amount_growth'],
                mode='lines+markers',
                name='Transaction Amount Growth %',
                line=dict(color=PLOT_COLORS['accent'], width=3)
            ))
            
            fig_qoq.update_layout(
                title="Quarter-over-Quarter Growth Trends",
                xaxis_title="Period",
                yaxis_title="Growth %",
                hovermode='x unified'
            )
            
            st.plotly_chart(fig_qoq, use_container_width=True)
        
        # YoY Growth
        st.subheader("📊 Year-over-Year (YoY) Growth")
        
        col3, col4 = st.columns(2)
        
        with col3:
            if not growth_data.empty:
                latest_yoy_txn = growth_data.iloc[-1]['yoy_txn_growth'] if 'yoy_txn_growth' in growth_data.columns else 0
                latest_yoy_amt = growth_data.iloc[-1]['yoy_amount_growth'] if 'yoy_amount_growth' in growth_data.columns else 0
                
                st.metric(
                    "Latest YoY Transaction Growth",
                    f"{latest_yoy_txn:.2f}%",
                    delta=f"{latest_yoy_txn:.2f}%" if latest_yoy_txn != 0 else None
                )
        
        with col4:
            st.metric(
                "Latest YoY Amount Growth",
                f"{latest_yoy_amt:.2f}%",
                delta=f"{latest_yoy_amt:.2f}%" if latest_yoy_amt != 0 else None
            )
        
        # YoY Growth Chart
        if 'yoy_txn_growth' in growth_data.columns and 'yoy_amount_growth' in growth_data.columns:
            fig_yoy = go.Figure()
            
            fig_yoy.add_trace(go.Bar(
                x=growth_data['period'],
                y=growth_data['yoy_txn_growth'],
                name='Transaction Count YoY %',
                marker_color=PLOT_COLORS['success']
            ))
            
            fig_yoy.add_trace(go.Bar(
                x=growth_data['period'],
                y=growth_data['yoy_amount_growth'],
                name='Transaction Amount YoY %',
                marker_color=PLOT_COLORS['info']
            ))
            
            fig_yoy.update_layout(
                title="Year-over-Year Growth Trends",
                xaxis_title="Period",
                yaxis_title="Growth %",
                barmode='group',
                hovermode='x unified'
            )
            
            st.plotly_chart(fig_yoy, use_container_width=True)
        
        # Growth Summary Table
        st.subheader("📋 Detailed Growth Metrics")
        
        if not growth_data.empty:
            display_df = growth_data[['year', 'quarter', 'transaction_count', 'transaction_amount', 
                                     'qoq_txn_growth', 'qoq_amount_growth', 
                                     'yoy_txn_growth', 'yoy_amount_growth']].copy()
            
            # Format numbers
            display_df['transaction_count'] = display_df['transaction_count'].apply(lambda x: f"{int(x):,}")
            display_df['transaction_amount'] = display_df['transaction_amount'].apply(lambda x: f"₹{x:,.2f}")
            display_df['qoq_txn_growth'] = display_df['qoq_txn_growth'].apply(lambda x: f"{x:.2f}%")
            display_df['qoq_amount_growth'] = display_df['qoq_amount_growth'].apply(lambda x: f"{x:.2f}%")
            display_df['yoy_txn_growth'] = display_df['yoy_txn_growth'].apply(lambda x: f"{x:.2f}%")
            display_df['yoy_amount_growth'] = display_df['yoy_amount_growth'].apply(lambda x: f"{x:.2f}%")
            
            st.dataframe(display_df, use_container_width=True)

    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: #666; font-size: 14px;'>
        📱 PhonePe Transaction Insights Dashboard | 
        Built with Streamlit & Python | 
        Data Analytics Project 2025
        </div>
        """, 
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()