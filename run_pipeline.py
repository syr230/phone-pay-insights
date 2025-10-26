"""
PhonePe Transaction Insights - Complete Pipeline Runner
Executes the full data pipeline from extraction to dashboard
"""
import sys
import os
import subprocess
import time
from pathlib import Path

def print_header(text):
    """Print formatted header"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60)

def print_step(step_num, description):
    """Print formatted step"""
    print(f"\n🔄 Step {step_num}: {description}")
    print("-" * 40)

def run_command(command, description, check_success=True):
    """Run a command and handle errors"""
    print(f"Running: {command}")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        if result.stdout:
            print("Output:", result.stdout[:500] + "..." if len(result.stdout) > 500 else result.stdout)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        if e.stderr:
            print(f"Error: {e.stderr}")
        if check_success:
            return False
        return True

def check_environment():
    """Check if environment is properly set up"""
    print_step(0, "Environment Validation")
    
    # Check Python version
    version = sys.version_info
    if version.major != 3 or version.minor < 8:
        print(f"❌ Python 3.8+ required. Current: {version.major}.{version.minor}")
        return False
    print(f"✅ Python version: {version.major}.{version.minor}.{version.micro}")
    
    # Check if virtual environment exists
    venv_path = Path("venv")
    if not venv_path.exists():
        print("❌ Virtual environment not found. Run setup.py first.")
        return False
    print("✅ Virtual environment found")
    
    # Check if .env file exists
    env_file = Path(".env")
    if not env_file.exists():
        print("❌ .env file not found. Copy .env.example to .env and configure.")
        return False
    print("✅ Environment configuration found")
    
    return True

def run_data_extraction():
    """Execute data extraction step"""
    print_step(1, "Data Extraction from GitHub")
    
    # Check if we're in virtual environment
    if os.name == 'nt':  # Windows
        python_cmd = "venv\\Scripts\\python"
    else:  # Unix/Linux/MacOS
        python_cmd = "venv/bin/python"
    
    command = f"{python_cmd} src/data_extraction.py"
    return run_command(command, "Data extraction")

def run_database_setup():
    """Execute database setup step"""
    print_step(2, "Database Schema Creation & Data Loading")
    
    if os.name == 'nt':
        python_cmd = "venv\\Scripts\\python"
    else:
        python_cmd = "venv/bin/python"
    
    command = f"{python_cmd} src/database_setup.py"
    return run_command(command, "Database setup")

def run_data_analysis():
    """Execute data analysis step"""
    print_step(3, "Comprehensive Data Analysis")
    
    if os.name == 'nt':
        python_cmd = "venv\\Scripts\\python"
    else:
        python_cmd = "venv/bin/python"
    
    command = f"{python_cmd} src/data_analysis.py"
    return run_command(command, "Data analysis")

def launch_dashboard():
    """Launch Streamlit dashboard"""
    print_step(4, "Launching Interactive Dashboard")
    
    if os.name == 'nt':
        streamlit_cmd = "venv\\Scripts\\streamlit"
    else:
        streamlit_cmd = "venv/bin/streamlit"
    
    print(f"🚀 Starting Streamlit dashboard...")
    print(f"📱 Dashboard will be available at: http://localhost:8501")
    print(f"⏹️  Press Ctrl+C to stop the dashboard")
    
    # Launch dashboard (this will block until user stops it)
    command = f"{streamlit_cmd} run streamlit_app/main.py"
    try:
        subprocess.run(command, shell=True, check=True)
    except KeyboardInterrupt:
        print("\n🛑 Dashboard stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"❌ Dashboard failed to start: {e}")

def main():
    """Main pipeline execution"""
    print_header("PhonePe Transaction Insights - Complete Pipeline")
    print("🚀 This script will run the complete data pipeline:")
    print("   1. Extract data from PhonePe GitHub repository")
    print("   2. Create database schema and load data") 
    print("   3. Perform comprehensive analysis")
    print("   4. Launch interactive Streamlit dashboard")
    
    # Get user confirmation
    response = input("\n🤔 Do you want to continue? (y/n): ").lower().strip()
    if response not in ['y', 'yes']:
        print("👋 Pipeline execution cancelled")
        return
    
    start_time = time.time()
    
    # Step 0: Environment validation
    if not check_environment():
        print("\n❌ Environment validation failed. Please run setup.py first.")
        return
    
    # Step 1: Data extraction
    if not run_data_extraction():
        print("\n❌ Pipeline failed at data extraction step")
        return
    
    # Step 2: Database setup
    if not run_database_setup():
        print("\n❌ Pipeline failed at database setup step")
        return
    
    # Step 3: Data analysis
    if not run_data_analysis():
        print("\n❌ Pipeline failed at data analysis step")
        return
    
    # Calculate execution time
    execution_time = time.time() - start_time
    
    print_header("Pipeline Execution Summary")
    print(f"✅ All pipeline steps completed successfully!")
    print(f"⏱️  Total execution time: {execution_time:.2f} seconds")
    print(f"📊 Data processing complete - ready for dashboard")
    
    # Ask if user wants to launch dashboard
    launch_response = input("\n🚀 Launch interactive dashboard now? (y/n): ").lower().strip()
    if launch_response in ['y', 'yes']:
        launch_dashboard()
    else:
        print("\n📱 You can launch the dashboard later with:")
        print("   streamlit run streamlit_app/main.py")
    
    print("\n🎉 PhonePe Transaction Insights pipeline completed!")
    print("📚 Check the docs/ folder for detailed documentation")
    print("📓 Explore notebooks/ for analysis examples")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n🛑 Pipeline interrupted by user")
    except Exception as e:
        print(f"\n❌ Pipeline failed with error: {e}")
        print("🔍 Check logs and documentation for troubleshooting")