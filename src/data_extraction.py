"""
Data extraction module for PhonePe pulse data
Clones GitHub repository and processes JSON files
"""
import os
import json
import pandas as pd
import requests
import subprocess
from pathlib import Path
from typing import Dict, List, Tuple
import logging
from config import GITHUB_REPO_URL, DATA_DIR

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PhonePeDataExtractor:
    """Extract and process PhonePe pulse data from GitHub repository"""
    
    def __init__(self, repo_url: str = GITHUB_REPO_URL, data_dir: str = DATA_DIR):
        self.repo_url = repo_url
        self.data_dir = Path(data_dir)
        self.repo_dir = self.data_dir / "pulse"
        
    def clone_repository(self) -> None:
        """Clone PhonePe pulse repository"""
        try:
            if self.repo_dir.exists():
                logger.info("Repository already exists. Pulling latest changes...")
                subprocess.run(['git', 'pull'], cwd=self.repo_dir, check=True)
            else:
                logger.info(f"Cloning repository from {self.repo_url}")
                subprocess.run(['git', 'clone', self.repo_url, str(self.repo_dir)], check=True)
            logger.info("Repository cloned/updated successfully")
        except subprocess.CalledProcessError as e:
            logger.error(f"Error cloning repository: {e}")
            raise
            
    def extract_aggregated_data(self) -> Dict[str, pd.DataFrame]:
        """Extract aggregated transaction, user, and insurance data"""
        aggregated_data = {}
        
        # Define data paths
        data_paths = {
            'transaction': self.repo_dir / 'data' / 'aggregated' / 'transaction' / 'country' / 'india',
            'user': self.repo_dir / 'data' / 'aggregated' / 'user' / 'country' / 'india',
            'insurance': self.repo_dir / 'data' / 'aggregated' / 'insurance' / 'country' / 'india'
        }
        
        for data_type, path in data_paths.items():
            if path.exists():
                logger.info(f"Extracting {data_type} aggregated data")
                df = self._process_aggregated_json_files(path, data_type)
                aggregated_data[f'aggregated_{data_type}'] = df
            else:
                logger.warning(f"Path not found: {path}")
                
        return aggregated_data
    
    def extract_map_data(self) -> Dict[str, pd.DataFrame]:
        """Extract map data for transactions, users, and insurance"""
        map_data = {}
        
        # Define data paths
        data_paths = {
            'transaction': self.repo_dir / 'data' / 'map' / 'transaction' / 'hover' / 'country' / 'india',
            'user': self.repo_dir / 'data' / 'map' / 'user' / 'hover' / 'country' / 'india',
            'insurance': self.repo_dir / 'data' / 'map' / 'insurance' / 'hover' / 'country' / 'india'
        }
        
        for data_type, path in data_paths.items():
            if path.exists():
                logger.info(f"Extracting {data_type} map data")
                df = self._process_map_json_files(path, data_type)
                map_data[f'map_{data_type}'] = df
            else:
                logger.warning(f"Path not found: {path}")
                
        return map_data
    
    def extract_top_data(self) -> Dict[str, pd.DataFrame]:
        """Extract top performing data for transactions, users, and insurance"""
        top_data = {}
        
        # Define data paths
        data_paths = {
            'transaction': self.repo_dir / 'data' / 'top' / 'transaction' / 'country' / 'india',
            'user': self.repo_dir / 'data' / 'top' / 'user' / 'country' / 'india',
            'insurance': self.repo_dir / 'data' / 'top' / 'insurance' / 'country' / 'india'
        }
        
        for data_type, path in data_paths.items():
            if path.exists():
                logger.info(f"Extracting {data_type} top data")
                df = self._process_top_json_files(path, data_type)
                top_data[f'top_{data_type}'] = df
            else:
                logger.warning(f"Path not found: {path}")
                
        return top_data
    
    def _process_aggregated_json_files(self, path: Path, data_type: str) -> pd.DataFrame:
        """Process JSON files in aggregated data structure"""
        data_list = []
        
        # Walk through year/quarter structure
        for year_dir in path.iterdir():
            if year_dir.is_dir():
                for quarter_file in year_dir.iterdir():
                    if quarter_file.suffix == '.json':
                        try:
                            with open(quarter_file, 'r') as f:
                                json_data = json.load(f)
                                
                            # Extract data based on structure
                            if data_type == 'transaction':
                                data_list.extend(self._extract_transaction_aggregated(json_data, year_dir.name, quarter_file.stem))
                            elif data_type == 'user':
                                data_list.extend(self._extract_user_aggregated(json_data, year_dir.name, quarter_file.stem))
                            elif data_type == 'insurance':
                                data_list.extend(self._extract_insurance_aggregated(json_data, year_dir.name, quarter_file.stem))
                                
                        except Exception as e:
                            logger.error(f"Error processing {quarter_file}: {e}")
                            
        return pd.DataFrame(data_list)
    
    def _process_map_json_files(self, path: Path, data_type: str) -> pd.DataFrame:
        """Process JSON files in map data structure"""
        data_list = []
        
        # Walk through year/quarter/state structure
        for year_dir in path.iterdir():
            if year_dir.is_dir():
                for quarter_dir in year_dir.iterdir():
                    if quarter_dir.is_dir():
                        for state_file in quarter_dir.iterdir():
                            if state_file.suffix == '.json':
                                try:
                                    with open(state_file, 'r') as f:
                                        json_data = json.load(f)
                                        
                                    # Extract data based on structure
                                    if data_type == 'transaction':
                                        data_list.extend(self._extract_transaction_map(json_data, year_dir.name, quarter_dir.name, state_file.stem))
                                    elif data_type == 'user':
                                        data_list.extend(self._extract_user_map(json_data, year_dir.name, quarter_dir.name, state_file.stem))
                                    elif data_type == 'insurance':
                                        data_list.extend(self._extract_insurance_map(json_data, year_dir.name, quarter_dir.name, state_file.stem))
                                        
                                except Exception as e:
                                    logger.error(f"Error processing {state_file}: {e}")
                                    
        return pd.DataFrame(data_list)
    
    def _process_top_json_files(self, path: Path, data_type: str) -> pd.DataFrame:
        """Process JSON files in top data structure"""
        data_list = []
        
        # Walk through year/quarter structure
        for year_dir in path.iterdir():
            if year_dir.is_dir():
                for quarter_dir in year_dir.iterdir():
                    if quarter_dir.is_dir():
                        for json_file in quarter_dir.iterdir():
                            if json_file.suffix == '.json':
                                try:
                                    with open(json_file, 'r') as f:
                                        json_data = json.load(f)
                                        
                                    # Extract data based on structure
                                    if data_type == 'transaction':
                                        data_list.extend(self._extract_transaction_top(json_data, year_dir.name, quarter_dir.name))
                                    elif data_type == 'user':
                                        data_list.extend(self._extract_user_top(json_data, year_dir.name, quarter_dir.name))
                                    elif data_type == 'insurance':
                                        data_list.extend(self._extract_insurance_top(json_data, year_dir.name, quarter_dir.name))
                                        
                                except Exception as e:
                                    logger.error(f"Error processing {json_file}: {e}")
                                    
        return pd.DataFrame(data_list)
    
    def _extract_transaction_aggregated(self, json_data: dict, year: str, quarter: str) -> List[dict]:
        """Extract aggregated transaction data"""
        data_list = []
        
        try:
            transaction_data = json_data.get('data', {}).get('transactionData', [])
            for item in transaction_data:
                data_list.append({
                    'year': int(year),
                    'quarter': int(quarter),
                    'transaction_type': item.get('name'),
                    'payment_instruments': item.get('paymentInstruments', [{}])[0].get('count', 0),
                    'transaction_count': item.get('paymentInstruments', [{}])[0].get('amount', 0),
                    'transaction_amount': item.get('paymentInstruments', [{}])[0].get('amount', 0)
                })
        except Exception as e:
            logger.error(f"Error extracting transaction aggregated data: {e}")
            
        return data_list
    
    def _extract_user_aggregated(self, json_data: dict, year: str, quarter: str) -> List[dict]:
        """Extract aggregated user data"""
        data_list = []
        
        try:
            user_data = json_data.get('data', {})
            data_list.append({
                'year': int(year),
                'quarter': int(quarter),
                'registered_users': user_data.get('registeredUsers', 0),
                'app_opens': user_data.get('appOpens', 0)
            })
        except Exception as e:
            logger.error(f"Error extracting user aggregated data: {e}")
            
        return data_list
    
    def _extract_insurance_aggregated(self, json_data: dict, year: str, quarter: str) -> List[dict]:
        """Extract aggregated insurance data"""
        data_list = []
        
        try:
            insurance_data = json_data.get('data', {}).get('transactionData', [])
            for item in insurance_data:
                data_list.append({
                    'year': int(year),
                    'quarter': int(quarter),
                    'insurance_type': item.get('name'),
                    'premium_count': item.get('paymentInstruments', [{}])[0].get('count', 0),
                    'premium_amount': item.get('paymentInstruments', [{}])[0].get('amount', 0)
                })
        except Exception as e:
            logger.error(f"Error extracting insurance aggregated data: {e}")
            
        return data_list
    
    def _extract_transaction_map(self, json_data: dict, year: str, quarter: str, state: str) -> List[dict]:
        """Extract transaction map data"""
        data_list = []
        
        try:
            hover_data = json_data.get('data', {}).get('hoverDataList', [])
            for item in hover_data:
                data_list.append({
                    'year': int(year),
                    'quarter': int(quarter),
                    'state': state.replace('-', ' ').title(),
                    'district': item.get('name'),
                    'transaction_count': item.get('metric', [{}])[0].get('count', 0),
                    'transaction_amount': item.get('metric', [{}])[0].get('amount', 0)
                })
        except Exception as e:
            logger.error(f"Error extracting transaction map data: {e}")
            
        return data_list
    
    def _extract_user_map(self, json_data: dict, year: str, quarter: str, state: str) -> List[dict]:
        """Extract user map data"""
        data_list = []
        
        try:
            hover_data = json_data.get('data', {}).get('hoverData', {})
            for district, metrics in hover_data.items():
                data_list.append({
                    'year': int(year),
                    'quarter': int(quarter),
                    'state': state.replace('-', ' ').title(),
                    'district': district,
                    'registered_users': metrics.get('registeredUsers', 0),
                    'app_opens': metrics.get('appOpens', 0)
                })
        except Exception as e:
            logger.error(f"Error extracting user map data: {e}")
            
        return data_list
    
    def _extract_insurance_map(self, json_data: dict, year: str, quarter: str, state: str) -> List[dict]:
        """Extract insurance map data"""
        data_list = []
        
        try:
            hover_data = json_data.get('data', {}).get('hoverDataList', [])
            for item in hover_data:
                data_list.append({
                    'year': int(year),
                    'quarter': int(quarter),
                    'state': state.replace('-', ' ').title(),
                    'district': item.get('name'),
                    'premium_count': item.get('metric', [{}])[0].get('count', 0),
                    'premium_amount': item.get('metric', [{}])[0].get('amount', 0)
                })
        except Exception as e:
            logger.error(f"Error extracting insurance map data: {e}")
            
        return data_list
    
    def _extract_transaction_top(self, json_data: dict, year: str, quarter: str) -> List[dict]:
        """Extract top transaction data"""
        data_list = []
        
        try:
            # Extract states data
            states_data = json_data.get('data', {}).get('states', [])
            for item in states_data:
                data_list.append({
                    'year': int(year),
                    'quarter': int(quarter),
                    'category': 'state',
                    'name': item.get('entityName'),
                    'transaction_count': item.get('metric', {}).get('count', 0),
                    'transaction_amount': item.get('metric', {}).get('amount', 0)
                })
            
            # Extract districts data
            districts_data = json_data.get('data', {}).get('districts', [])
            for item in districts_data:
                data_list.append({
                    'year': int(year),
                    'quarter': int(quarter),
                    'category': 'district',
                    'name': item.get('entityName'),
                    'transaction_count': item.get('metric', {}).get('count', 0),
                    'transaction_amount': item.get('metric', {}).get('amount', 0)
                })
            
            # Extract pincodes data
            pincodes_data = json_data.get('data', {}).get('pincodes', [])
            for item in pincodes_data:
                data_list.append({
                    'year': int(year),
                    'quarter': int(quarter),
                    'category': 'pincode',
                    'name': item.get('entityName'),
                    'transaction_count': item.get('metric', {}).get('count', 0),
                    'transaction_amount': item.get('metric', {}).get('amount', 0)
                })
                
        except Exception as e:
            logger.error(f"Error extracting transaction top data: {e}")
            
        return data_list
    
    def _extract_user_top(self, json_data: dict, year: str, quarter: str) -> List[dict]:
        """Extract top user data"""
        data_list = []
        
        try:
            # Extract states data
            states_data = json_data.get('data', {}).get('states', [])
            for item in states_data:
                data_list.append({
                    'year': int(year),
                    'quarter': int(quarter),
                    'category': 'state',
                    'name': item.get('name'),
                    'registered_users': item.get('registeredUsers', 0)
                })
            
            # Extract districts data
            districts_data = json_data.get('data', {}).get('districts', [])
            for item in districts_data:
                data_list.append({
                    'year': int(year),
                    'quarter': int(quarter),
                    'category': 'district',
                    'name': item.get('name'),
                    'registered_users': item.get('registeredUsers', 0)
                })
            
            # Extract pincodes data
            pincodes_data = json_data.get('data', {}).get('pincodes', [])
            for item in pincodes_data:
                data_list.append({
                    'year': int(year),
                    'quarter': int(quarter),
                    'category': 'pincode',
                    'name': item.get('name'),
                    'registered_users': item.get('registeredUsers', 0)
                })
                
        except Exception as e:
            logger.error(f"Error extracting user top data: {e}")
            
        return data_list
    
    def _extract_insurance_top(self, json_data: dict, year: str, quarter: str) -> List[dict]:
        """Extract top insurance data"""
        data_list = []
        
        try:
            # Extract states data
            states_data = json_data.get('data', {}).get('states', [])
            for item in states_data:
                data_list.append({
                    'year': int(year),
                    'quarter': int(quarter),
                    'category': 'state',
                    'name': item.get('entityName'),
                    'premium_count': item.get('metric', {}).get('count', 0),
                    'premium_amount': item.get('metric', {}).get('amount', 0)
                })
            
            # Extract districts data
            districts_data = json_data.get('data', {}).get('districts', [])
            for item in districts_data:
                data_list.append({
                    'year': int(year),
                    'quarter': int(quarter),
                    'category': 'district',
                    'name': item.get('entityName'),
                    'premium_count': item.get('metric', {}).get('count', 0),
                    'premium_amount': item.get('metric', {}).get('amount', 0)
                })
                
        except Exception as e:
            logger.error(f"Error extracting insurance top data: {e}")
            
        return data_list
    
    def save_dataframes_to_csv(self, dataframes: Dict[str, pd.DataFrame]) -> None:
        """Save extracted dataframes to CSV files"""
        os.makedirs(self.data_dir, exist_ok=True)
        
        for name, df in dataframes.items():
            if not df.empty:
                file_path = self.data_dir / f"{name}.csv"
                df.to_csv(file_path, index=False)
                logger.info(f"Saved {name} data to {file_path} ({len(df)} records)")
    
    def extract_all_data(self) -> Dict[str, pd.DataFrame]:
        """Extract all PhonePe pulse data"""
        logger.info("Starting PhonePe data extraction")
        
        # Clone repository
        self.clone_repository()
        
        # Extract all data types
        all_data = {}
        all_data.update(self.extract_aggregated_data())
        all_data.update(self.extract_map_data())
        all_data.update(self.extract_top_data())
        
        # Save to CSV files
        self.save_dataframes_to_csv(all_data)
        
        logger.info("Data extraction completed successfully")
        return all_data

def main():
    """Main function to run data extraction"""
    extractor = PhonePeDataExtractor()
    try:
        data = extractor.extract_all_data()
        print(f"Successfully extracted {len(data)} datasets:")
        for name, df in data.items():
            print(f"- {name}: {len(df)} records")
    except Exception as e:
        logger.error(f"Data extraction failed: {e}")
        raise

if __name__ == "__main__":
    main()