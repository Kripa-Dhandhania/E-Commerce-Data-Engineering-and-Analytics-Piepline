import pandas as pd
import os
from datetime import datetime
import sys
from sqlalchemy import create_engine

# Add src to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from src.config.logging_config import setup_logging

logger = setup_logging('database_ingestion')

# Hardcoding for simplicity in this module, but in a real scenario we use .env
DB_URL = "postgresql://ecommerce_user:ecommerce_password@localhost:5432/ecommerce_db"

def ingest_table(table_name: str):
    """
    Ingests data from PostgreSQL, adds ingestion timestamp, 
    and saves it to bronze directory as Parquet.
    """
    logger.info(f"Starting database ingestion for table {table_name}")
    
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    bronze_dir = os.path.join(base_dir, 'data', 'bronze', table_name)
    os.makedirs(bronze_dir, exist_ok=True)
    
    try:
        engine = create_engine(DB_URL)
        df = pd.read_sql_table(table_name, con=engine)
        logger.info(f"Successfully read {len(df)} records from {table_name}")
        
        # Add ingestion timestamp
        df['ingestion_timestamp'] = datetime.now().isoformat()
        
        # Save to bronze
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = os.path.join(bronze_dir, f"{table_name}_{timestamp}.parquet")
        df.to_parquet(output_file, index=False)
        
        logger.info(f"Successfully wrote data to {output_file}")
        return output_file
    except Exception as e:
        logger.error(f"Failed to ingest table {table_name}: {str(e)}")
        raise

if __name__ == "__main__":
    tables = ['payments', 'shipments']
    for table in tables:
        ingest_table(table)
