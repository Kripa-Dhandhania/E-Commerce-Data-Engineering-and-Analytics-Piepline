import os
from datetime import datetime

def generate_report(all_metrics: dict, job_name: str):
    """
    Generates a textual quality report based on the validation metrics.
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    report_dir = os.path.join(base_dir, 'data', 'logs')
    os.makedirs(report_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_file = os.path.join(report_dir, f"{job_name}_quality_report_{timestamp}.txt")
    
    with open(report_file, 'w') as f:
        f.write("====================================================\n")
        f.write(f"           DATA QUALITY REPORT: {job_name}          \n")
        f.write("====================================================\n")
        f.write(f"Generated at: {datetime.now().isoformat()}\n\n")
        
        total_records = 0
        total_valid = 0
        total_invalid = 0
        
        for entity, metrics in all_metrics.items():
            total_records += metrics['total_records']
            total_valid += metrics['valid_records']
            total_invalid += metrics['invalid_records']
            
            f.write(f"--- Entity: {entity} ---\n")
            f.write(f"  Total records: {metrics['total_records']}\n")
            f.write(f"  Valid records: {metrics['valid_records']}\n")
            f.write(f"  Invalid records: {metrics['invalid_records']}\n")
            f.write(f"  Missing values: {metrics['missing_values']}\n")
            f.write(f"  Duplicate records: {metrics['duplicate_records']}\n")
            f.write(f"  Invalid numerical values: {metrics['invalid_numerical_values']}\n\n")
            
        f.write("====================================================\n")
        f.write(f"GRAND TOTAL RECORDS: {total_records}\n")
        f.write(f"GRAND TOTAL VALID:   {total_valid}\n")
        f.write(f"GRAND TOTAL INVALID: {total_invalid}\n")
        f.write("====================================================\n")
        
    return report_file
