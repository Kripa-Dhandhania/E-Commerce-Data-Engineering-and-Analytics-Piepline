import pandas as pd
import os
from datetime import datetime
import sys

# Add src to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from src.config.logging_config import setup_logging

logger = setup_logging('csv_ingestion')

def ingest_csv(entity_name: str):
    """
    Ingests CSV data from raw directory, adds ingestion timestamp, 
    and saves it to bronze directory as Parquet or CSV.
    """
    logger.info(f"Starting CSV ingestion for {entity_name}")
    
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    raw_file = os.path.join(base_dir, 'data', 'raw', f"{entity_name}.csv")
    bronze_dir = os.path.join(base_dir, 'data', 'bronze', entity_name)
    os.makedirs(bronze_dir, exist_ok=True)
    
    if not os.path.exists(raw_file):
        logger.error(f"Raw CSV file not found: {raw_file}")
        raise FileNotFoundError(f"Raw CSV file not found: {raw_file}")
        
    try:
        df = pd.read_csv(raw_file)
        logger.info(f"Successfully read {len(df)} records from {raw_file}")
        
        # Add ingestion timestamp
        df['ingestion_timestamp'] = datetime.now().isoformat()
        
        # Save to bronze
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = os.path.join(bronze_dir, f"{entity_name}_{timestamp}.parquet")
        df.to_parquet(output_file, index=False)
        
        logger.info(f"Successfully wrote data to {output_file}")
        return output_file
    except Exception as e:
        logger.error(f"Failed to ingest CSV {entity_name}: {str(e)}")
        raise

if __name__ == "__main__":
    entities = ['customers', 'products', 'orders', 'order_items', 'stores']
    for entity in entities:
        ingest_csv(entity)
