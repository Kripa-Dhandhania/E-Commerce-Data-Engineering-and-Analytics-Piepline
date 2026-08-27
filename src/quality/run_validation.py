import os
import glob
import pandas as pd
import sys

# Add src to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from src.config.logging_config import setup_logging
from src.quality.validation import DataValidator
from src.quality.quality_report import generate_report

logger = setup_logging('run_validation')

def get_latest_parquet(directory):
    files = glob.glob(os.path.join(directory, "*.parquet"))
    if not files:
        return None
    return max(files, key=os.path.getctime)

def run_all_validations():
    logger.info("Starting Data Validation process...")
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    bronze_dir = os.path.join(base_dir, 'data', 'bronze')
    errors_dir = os.path.join(base_dir, 'data', 'errors')
    os.makedirs(errors_dir, exist_ok=True)
    
    # Pre-load entities to get keys for foreign key checks
    # Customers
    cust_file = get_latest_parquet(os.path.join(bronze_dir, 'customers'))
    df_cust = pd.read_parquet(cust_file) if cust_file else pd.DataFrame()
    valid_customer_ids = df_cust['customer_id'].tolist() if not df_cust.empty else []
    
    # Products
    prod_file = get_latest_parquet(os.path.join(bronze_dir, 'products'))
    df_prod = pd.read_parquet(prod_file) if prod_file else pd.DataFrame()
    valid_product_ids = df_prod['product_id'].tolist() if not df_prod.empty else []
    
    # Stores
    store_file = get_latest_parquet(os.path.join(bronze_dir, 'stores'))
    df_store = pd.read_parquet(store_file) if store_file else pd.DataFrame()
    valid_store_ids = df_store['store_id'].tolist() if not df_store.empty else []
    
    # Orders
    orders_file = get_latest_parquet(os.path.join(bronze_dir, 'orders'))
    df_orders = pd.read_parquet(orders_file) if orders_file else pd.DataFrame()
    valid_order_ids = df_orders['order_id'].tolist() if not df_orders.empty else []

    rules_map = {
        'customers': {
            'not_null': ['customer_id', 'email'],
            'unique': ['customer_id']
        },
        'products': {
            'not_null': ['product_id', 'category'],
            'greater_than_or_equal_zero': ['price']
        },
        'stores': {
            'not_null': ['store_id', 'store_name']
        },
        'orders': {
            'not_null': ['order_id', 'order_date'],
            'unique': ['order_id'],
            'allowed_values': {'order_status': ['Completed', 'Pending', 'Cancelled']},
            'foreign_keys': {'customer_id': valid_customer_ids, 'store_id': valid_store_ids}
        },
        'order_items': {
            'unique': ['order_item_id'],
            'greater_than_zero': ['quantity'],
            'greater_than_or_equal_zero': ['unit_price'],
            'foreign_keys': {'order_id': valid_order_ids, 'product_id': valid_product_ids}
        }
    }
    
    all_metrics = {}
    
    for entity, rules in rules_map.items():
        file_path = get_latest_parquet(os.path.join(bronze_dir, entity))
        if not file_path:
            logger.warning(f"No parquet file found for {entity} in bronze. Skipping.")
            continue
            
        logger.info(f"Validating {entity}...")
        df = pd.read_parquet(file_path)
        
        validator = DataValidator(df, rules)
        valid_df, invalid_df, metrics = validator.validate()
        
        all_metrics[entity] = metrics
        
        # Save invalid to errors
        if not invalid_df.empty:
            entity_error_dir = os.path.join(errors_dir, entity)
            os.makedirs(entity_error_dir, exist_ok=True)
            error_file = os.path.join(entity_error_dir, os.path.basename(file_path))
            invalid_df.to_parquet(error_file, index=False)
            logger.info(f"Saved {len(invalid_df)} invalid records to {error_file}")
            
        # Overwrite valid back to bronze
        valid_df.to_parquet(file_path, index=False)
        logger.info(f"Overwrote bronze file {file_path} with {len(valid_df)} valid records")

    # Generate Report
    report_file = generate_report(all_metrics, 'run_validation')
    logger.info(f"Validation complete. Report generated at {report_file}")

if __name__ == "__main__":
    run_all_validations()
