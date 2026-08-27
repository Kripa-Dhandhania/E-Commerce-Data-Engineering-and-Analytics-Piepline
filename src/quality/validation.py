import pandas as pd
import logging
import os

logger = logging.getLogger('validation')

class DataValidator:
    def __init__(self, df: pd.DataFrame, rules: dict):
        self.df = df
        self.rules = rules
        self.errors_mask = pd.Series(False, index=df.index)
        self.metrics = {
            'total_records': len(df),
            'valid_records': 0,
            'invalid_records': 0,
            'missing_values': 0,
            'duplicate_records': 0,
            'invalid_numerical_values': 0
        }

    def validate(self):
        df_len = len(self.df)
        if df_len == 0:
            return self.df, pd.DataFrame(), self.metrics
            
        # 1. Not Null checks
        if 'not_null' in self.rules:
            for col in self.rules['not_null']:
                if col in self.df.columns:
                    null_mask = self.df[col].isnull()
                    self.errors_mask = self.errors_mask | null_mask
                    self.metrics['missing_values'] += null_mask.sum()

        # 2. Unique checks
        if 'unique' in self.rules:
            for col in self.rules['unique']:
                if col in self.df.columns:
                    dup_mask = self.df.duplicated(subset=[col], keep=False)
                    self.errors_mask = self.errors_mask | dup_mask
                    self.metrics['duplicate_records'] += dup_mask.sum()

        # 3. Greater than zero
        if 'greater_than_zero' in self.rules:
            for col in self.rules['greater_than_zero']:
                if col in self.df.columns:
                    # Coerce to numeric just in case
                    num_col = pd.to_numeric(self.df[col], errors='coerce')
                    invalid_mask = num_col <= 0
                    self.errors_mask = self.errors_mask | invalid_mask
                    self.metrics['invalid_numerical_values'] += invalid_mask.sum()

        # 4. Greater than or equal to zero
        if 'greater_than_or_equal_zero' in self.rules:
            for col in self.rules['greater_than_or_equal_zero']:
                if col in self.df.columns:
                    num_col = pd.to_numeric(self.df[col], errors='coerce')
                    invalid_mask = num_col < 0
                    self.errors_mask = self.errors_mask | invalid_mask
                    self.metrics['invalid_numerical_values'] += invalid_mask.sum()

        # 5. Allowed values
        if 'allowed_values' in self.rules:
            for col, allowed in self.rules['allowed_values'].items():
                if col in self.df.columns:
                    invalid_mask = ~self.df[col].isin(allowed)
                    self.errors_mask = self.errors_mask | invalid_mask

        # 6. Foreign Keys
        if 'foreign_keys' in self.rules:
            for col, ref_list in self.rules['foreign_keys'].items():
                if col in self.df.columns:
                    invalid_mask = ~self.df[col].isin(ref_list)
                    self.errors_mask = self.errors_mask | invalid_mask
                    
        valid_df = self.df[~self.errors_mask]
        invalid_df = self.df[self.errors_mask]

        self.metrics['valid_records'] = len(valid_df)
        self.metrics['invalid_records'] = len(invalid_df)

        return valid_df, invalid_df, self.metrics
