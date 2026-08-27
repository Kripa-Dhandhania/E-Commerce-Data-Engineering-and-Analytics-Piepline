import pandas as pd
import os
import requests
from datetime import datetime
import sys
import time

# Add src to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from src.config.logging_config import setup_logging

logger = setup_logging('api_ingestion')

API_BASE_URL = "http://127.0.0.1:8000/api"

def ingest_api_data(entity: str, ids: list):
    """
    Ingests data from REST API for a list of IDs.
    Saves to bronze directory as Parquet.
    """
    logger.info(f"Starting API ingestion for {entity}")
    
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    bronze_dir = os.path.join(base_dir, 'data', 'bronze', f"api_{entity}")
    os.makedirs(bronze_dir, exist_ok=True)
    
    records = []
    success_count = 0
    fail_count = 0
    
    for item_id in ids:
        try:
            url = f"{API_BASE_URL}/{entity}/{item_id}"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                records.append(data)
                success_count += 1
            else:
                logger.warning(f"Failed to fetch {entity} {item_id}: HTTP {response.status_code}")
                fail_count += 1
        except Exception as e:
            logger.error(f"Error fetching {entity} {item_id}: {str(e)}")
            fail_count += 1
            
        # Add small sleep to not overwhelm the local server
        time.sleep(0.01)

    logger.info(f"API Ingestion complete. Success: {success_count}, Failed: {fail_count}")
    
    if records:
        df = pd.DataFrame(records)
        df['ingestion_timestamp'] = datetime.now().isoformat()
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = os.path.join(bronze_dir, f"api_{entity}_{timestamp}.parquet")
        df.to_parquet(output_file, index=False)
        logger.info(f"Successfully wrote {len(df)} records to {output_file}")
        return output_file
    else:
        logger.warning(f"No records to write for API {entity}")
        return None

if __name__ == "__main__":
    # Simulate pulling product details for products 1-100
    product_ids = list(range(1, 101))
    ingest_api_data('products', product_ids)
    
    # Simulate pulling customer details for customers 1-200
    customer_ids = list(range(1, 201))
    ingest_api_data('customers', customer_ids)
