"""
Data analysis module for PhonePe Transaction Insights
Performs comprehensive analysis using pandas, matplotlib, and seaborn
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
from typing import Dict, List, Tuple
import logging
from database_setup import DatabaseManager, BusinessQueryExecutor
from config import PLOT_COLORS, TRANSACTION_CATEGORIES

# Setup
warnings.filterwarnings('ignore')
plt.style.use('seaborn-v0_8')
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PhonePeAnalyzer:
    """Comprehensive analysis of PhonePe transaction data"""
    
    def __init__(self, db_manager: DatabaseManager = None):
        self.db = db_manager or DatabaseManager()
        self.query_executor = BusinessQueryExecutor(self.db)
        self.colors = PLOT_COLORS
        
        # Ensure database connection
        if not self.db.engine:
            self.db.connect()
    
    def load_all_data(self) -> Dict[str, pd.DataFrame]:
        """Load all data from database tables"""
        tables = self.db.get_all_tables()
        data = {}
        
        for table in tables:
            try:
                df = self.db.execute_query(f"SELECT * FROM {table}")
                data[table] = df
                logger.info(f"Loaded {len(df)} records from {table}")
            except Exception as e:
                logger.error(f"Error loading {table}: {e}")
        
        return data
    
    def generate_executive_summary(self) -> Dict:
        """Generate executive summary statistics"""
        try:
            # Overall transaction metrics
            total_transactions = self.db.execute_query("""
                SELECT SUM(transaction_count) as total_transactions,
                       SUM(transaction_amount) as total_amount,
                       COUNT(DISTINCT year) as years_active,
                       COUNT(DISTINCT transaction_type) as transaction_types
                FROM aggregated_transaction
            """)
            
            # User metrics
            user_metrics = self.db.execute_query("""
                SELECT SUM(registered_users) as total_users,
                       SUM(app_opens) as total_app_opens,
                       MAX(year) as latest_year,
                       MAX(quarter) as latest_quarter
                FROM aggregated_user
            """)
            
            # Insurance metrics
            insurance_metrics = self.db.execute_query("""
                SELECT SUM(premium_count) as total_policies,
                       SUM(premium_amount) as total_premium,
                       COUNT(DISTINCT insurance_type) as insurance_types
                FROM aggregated_insurance
            """)
            
            # Geographic coverage
            geo_coverage = self.db.execute_query("""
                SELECT COUNT(DISTINCT state) as total_states,
                       COUNT(DISTINCT district) as total_districts
                FROM map_transaction
                WHERE district IS NOT NULL
            """)
            
            summary = {
                'total_transactions': int(total_transactions['total_transactions'].iloc[0] or 0),
                'total_amount': float(total_transactions['total_amount'].iloc[0] or 0),
                'total_users': int(user_metrics['total_users'].iloc[0] or 0),
                'total_app_opens': int(user_metrics['total_app_opens'].iloc[0] or 0),
                'total_policies': int(insurance_metrics['total_policies'].iloc[0] or 0),
                'total_premium': float(insurance_metrics['total_premium'].iloc[0] or 0),
                'years_active': int(total_transactions['years_active'].iloc[0] or 0),
                'transaction_types': int(total_transactions['transaction_types'].iloc[0] or 0),
                'insurance_types': int(insurance_metrics['insurance_types'].iloc[0] or 0),
                'states_covered': int(geo_coverage['total_states'].iloc[0] or 0),
                'districts_covered': int(geo_coverage['total_districts'].iloc[0] or 0),
                'latest_period': f"Q{user_metrics['latest_quarter'].iloc[0]}-{user_metrics['latest_year'].iloc[0]}"
            }
            
            return summary
            
        except Exception as e:
            logger.error(f"Error generating executive summary: {e}")
            return {}
    
    def analyze_transaction_trends(self) -> Tuple[pd.DataFrame, plt.Figure]:
        """Analyze transaction trends over time"""
        # Get quarterly transaction trends
        trends_df = self.query_executor.get_transaction_trends()
        
        if trends_df.empty:
            return trends_df, plt.figure()
        
        # Create visualizations
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('PhonePe Transaction Trends Analysis', fontsize=16, fontweight='bold')
        
        # 1. Total transactions over time
        quarterly_totals = trends_df.groupby(['year', 'quarter']).agg({
            'total_transactions': 'sum',
            'total_amount': 'sum'
        }).reset_index()
        quarterly_totals['period'] = quarterly_totals['year'].astype(str) + '-Q' + quarterly_totals['quarter'].astype(str)
        
        axes[0, 0].plot(range(len(quarterly_totals)), quarterly_totals['total_transactions'], 
                       marker='o', linewidth=2, color=self.colors['primary'])
        axes[0, 0].set_title('Total Transactions by Quarter')
        axes[0, 0].set_xlabel('Quarter')
        axes[0, 0].set_ylabel('Transaction Count')
        axes[0, 0].tick_params(axis='x', rotation=45)
        
        # 2. Total amount over time
        axes[0, 1].plot(range(len(quarterly_totals)), quarterly_totals['total_amount'], 
                       marker='s', linewidth=2, color=self.colors['secondary'])
        axes[0, 1].set_title('Total Transaction Amount by Quarter')
        axes[0, 1].set_xlabel('Quarter')
        axes[0, 1].set_ylabel('Amount (₹)')
        axes[0, 1].tick_params(axis='x', rotation=45)
        
        # 3. Transaction type distribution
        type_totals = trends_df.groupby('transaction_type')['total_amount'].sum().sort_values(ascending=False)
        axes[1, 0].pie(type_totals.values, labels=type_totals.index, autopct='%1.1f%%', 
                      colors=plt.cm.Set3(np.linspace(0, 1, len(type_totals))))
        axes[1, 0].set_title('Transaction Amount by Type')
        
        # 4. Growth rates
        quarterly_totals['amount_growth'] = quarterly_totals['total_amount'].pct_change() * 100
        quarterly_totals['trans_growth'] = quarterly_totals['total_transactions'].pct_change() * 100
        
        x_pos = range(1, len(quarterly_totals))
        axes[1, 1].bar([x - 0.2 for x in x_pos], quarterly_totals['amount_growth'][1:], 
                      width=0.4, label='Amount Growth %', alpha=0.7, color=self.colors['accent'])
        axes[1, 1].bar([x + 0.2 for x in x_pos], quarterly_totals['trans_growth'][1:], 
                      width=0.4, label='Transaction Growth %', alpha=0.7, color=self.colors['info'])
        axes[1, 1].set_title('Quarter-over-Quarter Growth Rates')
        axes[1, 1].set_xlabel('Quarter')
        axes[1, 1].set_ylabel('Growth Rate (%)')
        axes[1, 1].legend()
        axes[1, 1].axhline(y=0, color='black', linestyle='--', alpha=0.3)
        
        plt.tight_layout()
        return trends_df, fig
    
    def analyze_geographical_distribution(self) -> Tuple[pd.DataFrame, plt.Figure]:
        """Analyze geographical distribution of transactions"""
        # Get state-wise performance
        state_performance = self.query_executor.get_state_wise_user_penetration()
        
        if state_performance.empty:
            return state_performance, plt.figure()
        
        # Get top states by transaction volume
        top_states = self.query_executor.get_top_states_by_transactions(15)
        
        fig, axes = plt.subplots(2, 2, figsize=(18, 14))
        fig.suptitle('Geographical Distribution Analysis', fontsize=16, fontweight='bold')
        
        # 1. Top states by transaction amount
        axes[0, 0].barh(range(len(top_states)), top_states['total_amount'], 
                       color=self.colors['primary'], alpha=0.8)
        axes[0, 0].set_yticks(range(len(top_states)))
        axes[0, 0].set_yticklabels(top_states['state_name'])
        axes[0, 0].set_title('Top States by Transaction Amount')
        axes[0, 0].set_xlabel('Total Amount (₹)')
        
        # 2. User penetration by state
        state_performance_top = state_performance.head(15)
        axes[0, 1].scatter(state_performance_top['total_users'], 
                          state_performance_top['engagement_ratio'],
                          s=100, alpha=0.7, color=self.colors['secondary'])
        axes[0, 1].set_title('User Engagement vs User Base')
        axes[0, 1].set_xlabel('Total Registered Users')
        axes[0, 1].set_ylabel('Engagement Ratio')
        
        # Add state labels for top points
        for i, row in state_performance_top.head(10).iterrows():
            axes[0, 1].annotate(row['state'][:3], 
                               (row['total_users'], row['engagement_ratio']),
                               fontsize=8, alpha=0.8)
        
        # 3. Transaction volume distribution
        axes[1, 0].hist(top_states['total_transactions'], bins=10, 
                       color=self.colors['accent'], alpha=0.7, edgecolor='black')
        axes[1, 0].set_title('Distribution of Transaction Volumes Across States')
        axes[1, 0].set_xlabel('Transaction Count')
        axes[1, 0].set_ylabel('Number of States')
        
        # 4. Amount vs Volume correlation
        axes[1, 1].scatter(top_states['total_transactions'], top_states['total_amount'],
                          s=100, alpha=0.7, color=self.colors['success'])
        axes[1, 1].set_title('Transaction Volume vs Amount Correlation')
        axes[1, 1].set_xlabel('Total Transactions')
        axes[1, 1].set_ylabel('Total Amount (₹)')
        
        # Add correlation coefficient
        correlation = np.corrcoef(top_states['total_transactions'], top_states['total_amount'])[0,1]
        axes[1, 1].text(0.05, 0.95, f'Correlation: {correlation:.3f}', 
                       transform=axes[1, 1].transAxes, fontsize=12,
                       bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.8))
        
        plt.tight_layout()
        return state_performance, fig
    
    def analyze_user_engagement(self) -> Tuple[pd.DataFrame, plt.Figure]:
        """Analyze user engagement patterns"""
        user_trends = self.query_executor.get_user_growth_trends()
        
        if user_trends.empty:
            return user_trends, plt.figure()
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('User Engagement Analysis', fontsize=16, fontweight='bold')
        
        # Calculate engagement metrics
        user_trends['period'] = user_trends['year'].astype(str) + '-Q' + user_trends['quarter'].astype(str)
        user_trends['engagement_ratio'] = user_trends['total_app_opens'] / user_trends['total_registered_users']
        user_trends['user_growth'] = user_trends['total_registered_users'].pct_change() * 100
        
        # 1. User growth over time
        axes[0, 0].plot(range(len(user_trends)), user_trends['total_registered_users'], 
                       marker='o', linewidth=3, color=self.colors['primary'])
        axes[0, 0].fill_between(range(len(user_trends)), user_trends['total_registered_users'], 
                               alpha=0.3, color=self.colors['primary'])
        axes[0, 0].set_title('Registered Users Growth')
        axes[0, 0].set_xlabel('Quarter')
        axes[0, 0].set_ylabel('Registered Users')
        
        # 2. App opens trend
        axes[0, 1].plot(range(len(user_trends)), user_trends['total_app_opens'], 
                       marker='s', linewidth=3, color=self.colors['secondary'])
        axes[0, 1].set_title('App Opens Trend')
        axes[0, 1].set_xlabel('Quarter')
        axes[0, 1].set_ylabel('App Opens')
        
        # 3. Engagement ratio over time
        axes[1, 0].plot(range(len(user_trends)), user_trends['engagement_ratio'], 
                       marker='^', linewidth=3, color=self.colors['accent'])
        axes[1, 0].set_title('User Engagement Ratio Trend')
        axes[1, 0].set_xlabel('Quarter')
        axes[1, 0].set_ylabel('Engagement Ratio (Opens/Users)')
        axes[1, 0].axhline(y=user_trends['engagement_ratio'].mean(), 
                          color='red', linestyle='--', alpha=0.7, label='Average')
        axes[1, 0].legend()
        
        # 4. User growth rate
        axes[1, 1].bar(range(1, len(user_trends)), user_trends['user_growth'][1:], 
                      color=self.colors['info'], alpha=0.8)
        axes[1, 1].set_title('Quarter-over-Quarter User Growth Rate')
        axes[1, 1].set_xlabel('Quarter')
        axes[1, 1].set_ylabel('Growth Rate (%)')
        axes[1, 1].axhline(y=0, color='black', linestyle='-', alpha=0.3)
        
        plt.tight_layout()
        return user_trends, fig
    
    def analyze_insurance_business(self) -> Tuple[pd.DataFrame, plt.Figure]:
        """Analyze insurance business trends"""
        insurance_trends = self.query_executor.get_insurance_trends()
        
        if insurance_trends.empty:
            return insurance_trends, plt.figure()
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Insurance Business Analysis', fontsize=16, fontweight='bold')
        
        # 1. Insurance type distribution
        type_summary = insurance_trends.groupby('insurance_type').agg({
            'total_policies': 'sum',
            'total_premium_amount': 'sum'
        }).reset_index()
        
        axes[0, 0].pie(type_summary['total_premium_amount'], 
                      labels=type_summary['insurance_type'],
                      autopct='%1.1f%%', startangle=90,
                      colors=plt.cm.Pastel1(np.linspace(0, 1, len(type_summary))))
        axes[0, 0].set_title('Insurance Premium Distribution by Type')
        
        # 2. Insurance growth over time
        quarterly_insurance = insurance_trends.groupby(['year', 'quarter']).agg({
            'total_policies': 'sum',
            'total_premium_amount': 'sum'
        }).reset_index()
        quarterly_insurance['period'] = quarterly_insurance['year'].astype(str) + '-Q' + quarterly_insurance['quarter'].astype(str)
        
        axes[0, 1].plot(range(len(quarterly_insurance)), quarterly_insurance['total_premium_amount'], 
                       marker='o', linewidth=2, color=self.colors['primary'])
        axes[0, 1].set_title('Insurance Premium Growth Over Time')
        axes[0, 1].set_xlabel('Quarter')
        axes[0, 1].set_ylabel('Total Premium (₹)')
        
        # 3. Policies vs Premium correlation
        axes[1, 0].scatter(type_summary['total_policies'], type_summary['total_premium_amount'],
                          s=150, alpha=0.7, color=self.colors['secondary'])
        for i, row in type_summary.iterrows():
            axes[1, 0].annotate(row['insurance_type'][:10], 
                               (row['total_policies'], row['total_premium_amount']),
                               fontsize=9, alpha=0.8)
        axes[1, 0].set_title('Policies Count vs Premium Amount')
        axes[1, 0].set_xlabel('Total Policies')
        axes[1, 0].set_ylabel('Total Premium (₹)')
        
        # 4. Average premium per policy by type
        type_summary['avg_premium_per_policy'] = type_summary['total_premium_amount'] / type_summary['total_policies']
        axes[1, 1].bar(range(len(type_summary)), type_summary['avg_premium_per_policy'],
                      color=self.colors['accent'], alpha=0.8)
        axes[1, 1].set_xticks(range(len(type_summary)))
        axes[1, 1].set_xticklabels(type_summary['insurance_type'], rotation=45, ha='right')
        axes[1, 1].set_title('Average Premium per Policy by Type')
        axes[1, 1].set_ylabel('Average Premium (₹)')
        
        plt.tight_layout()
        return insurance_trends, fig
    
    def create_interactive_dashboard_data(self) -> Dict[str, pd.DataFrame]:
        """Prepare data for interactive Streamlit dashboard"""
        try:
            dashboard_data = {}
            
            # Executive summary metrics
            dashboard_data['summary'] = pd.DataFrame([self.generate_executive_summary()])
            
            # Transaction trends
            dashboard_data['transaction_trends'] = self.query_executor.get_transaction_trends()
            
            # Geographic performance
            dashboard_data['state_performance'] = self.query_executor.get_state_wise_user_penetration()
            dashboard_data['top_states'] = self.query_executor.get_top_states_by_transactions(20)
            
            # User engagement
            dashboard_data['user_trends'] = self.query_executor.get_user_growth_trends()
            
            # Insurance business
            dashboard_data['insurance_trends'] = self.query_executor.get_insurance_trends()
            
            # Growth analysis
            dashboard_data['growth_analysis'] = self.query_executor.get_quarterly_growth_rates()
            
            # Save processed data for dashboard
            for name, df in dashboard_data.items():
                if not df.empty:
                    df.to_csv(f'data/processed_{name}.csv', index=False)
                    logger.info(f"Saved processed data: {name} ({len(df)} records)")
            
            return dashboard_data
            
        except Exception as e:
            logger.error(f"Error creating dashboard data: {e}")
            return {}
    
    def generate_insights_report(self) -> Dict[str, str]:
        """Generate actionable business insights"""
        insights = {}
        
        try:
            # Transaction insights
            transaction_trends = self.query_executor.get_transaction_trends()
            if not transaction_trends.empty:
                latest_growth = self.query_executor.get_quarterly_growth_rates()
                if not latest_growth.empty:
                    latest_rate = latest_growth.iloc[-1]['amount_growth_rate']
                    insights['transaction_growth'] = f"Latest quarter shows {latest_rate:.1f}% growth in transaction amount"
            
            # Geographic insights
            top_states = self.query_executor.get_top_states_by_transactions(5)
            if not top_states.empty:
                top_state = top_states.iloc[0]['state_name']
                top_state_share = (top_states.iloc[0]['total_amount'] / top_states['total_amount'].sum()) * 100
                insights['geographic_concentration'] = f"{top_state} leads with {top_state_share:.1f}% of total transaction value"
            
            # User engagement insights
            user_trends = self.query_executor.get_user_growth_trends()
            if not user_trends.empty:
                latest_engagement = user_trends.iloc[-1]['total_app_opens'] / user_trends.iloc[-1]['total_registered_users']
                avg_engagement = (user_trends['total_app_opens'] / user_trends['total_registered_users']).mean()
                if latest_engagement > avg_engagement:
                    insights['user_engagement'] = f"User engagement is {((latest_engagement/avg_engagement-1)*100):.1f}% above average"
                else:
                    insights['user_engagement'] = f"User engagement needs attention - {((1-latest_engagement/avg_engagement)*100):.1f}% below average"
            
            # Insurance business insights
            insurance_trends = self.query_executor.get_insurance_trends()
            if not insurance_trends.empty:
                total_premium = insurance_trends['total_premium_amount'].sum()
                insights['insurance_market'] = f"Insurance business generated ₹{total_premium/1e9:.1f}B in total premiums"
            
        except Exception as e:
            logger.error(f"Error generating insights: {e}")
        
        return insights
    
    def run_complete_analysis(self) -> Dict:
        """Run complete analysis and return all results"""
        logger.info("Starting comprehensive PhonePe data analysis")
        
        results = {}
        
        try:
            # Executive summary
            results['executive_summary'] = self.generate_executive_summary()
            
            # Transaction analysis
            results['transaction_trends'], results['transaction_plots'] = self.analyze_transaction_trends()
            
            # Geographic analysis
            results['geographic_data'], results['geographic_plots'] = self.analyze_geographical_distribution()
            
            # User engagement analysis
            results['user_engagement'], results['user_plots'] = self.analyze_user_engagement()
            
            # Insurance analysis
            results['insurance_data'], results['insurance_plots'] = self.analyze_insurance_business()
            
            # Dashboard data
            results['dashboard_data'] = self.create_interactive_dashboard_data()
            
            # Business insights
            results['insights'] = self.generate_insights_report()
            
            logger.info("Analysis completed successfully")
            
        except Exception as e:
            logger.error(f"Analysis failed: {e}")
            raise
        
        return results

def main():
    """Main function to run analysis"""
    # Initialize database connection
    db_manager = DatabaseManager()
    
    try:
        # Initialize analyzer
        analyzer = PhonePeAnalyzer(db_manager)
        
        # Run complete analysis
        results = analyzer.run_complete_analysis()
        
        # Display executive summary
        print("\n" + "="*50)
        print("PHONEPE TRANSACTION INSIGHTS - EXECUTIVE SUMMARY")
        print("="*50)
        
        summary = results.get('executive_summary', {})
        if summary:
            print(f"Total Transactions: {summary.get('total_transactions', 0):,}")
            print(f"Total Amount: ₹{summary.get('total_amount', 0)/1e9:.2f}B")
            print(f"Total Users: {summary.get('total_users', 0):,}")
            print(f"States Covered: {summary.get('states_covered', 0)}")
            print(f"Districts Covered: {summary.get('districts_covered', 0)}")
            print(f"Latest Period: {summary.get('latest_period', 'N/A')}")
        
        # Display insights
        print("\n" + "="*50)
        print("KEY BUSINESS INSIGHTS")
        print("="*50)
        
        insights = results.get('insights', {})
        for key, insight in insights.items():
            print(f"• {insight}")
        
        print(f"\nAnalysis completed! Check generated visualizations and data files.")
        
    except Exception as e:
        logger.error(f"Analysis execution failed: {e}")
        raise
    finally:
        db_manager.close()

if __name__ == "__main__":
    main()