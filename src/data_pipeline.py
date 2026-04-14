import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
import joblib
import os

class DataPipeline:
    def __init__(self, raw_data_path):
        self.raw_data_path = raw_data_path
        self.encoder = LabelEncoder()
        self.df = None
        self.processed_df = None

    def load_data(self):
        """Loads and cleans the initial dataset."""
        if not os.path.exists(self.raw_data_path):
            raise FileNotFoundError(f"Dataset not found at {self.raw_data_path}")
        
        self.df = pd.read_csv(self.raw_data_path)
        
        # Rename columns for easier access (removing units and spaces)
        self.df.columns = [
            'UDI', 'Product_ID', 'Type', 'Air_Temp', 'Process_Temp', 
            'Rotational_Speed', 'Torque', 'Tool_Wear', 'Machine_Failure',
            'TWF', 'HDF', 'PWF', 'OSF', 'RNF'
        ]
        return self.df

    def preprocess(self):
        """Step 1: Encoding and basic cleaning."""
        if self.df is None:
            self.load_data()
            
        # Encode 'Type' (L=0, M=1, H=2 or similar)
        self.df['Type_Encoded'] = self.encoder.fit_transform(self.df['Type'])
        
        # Drop identifiers that won't contribute to modeling
        self.processed_df = self.df.drop(['UDI', 'Product_ID', 'Type'], axis=1)
        
        # Note: Specific failure modes (TWF, HDF, etc.) are labels, 
        # but we focus on 'Machine_Failure'. We'll drop specific failure modes 
        # from features to avoid target leakage.
        self.processed_df = self.processed_df.drop(['TWF', 'HDF', 'PWF', 'OSF', 'RNF'], axis=1)
        
        return self.processed_df

    def feature_engineering(self):
        """Step 3: Advanced feature creation."""
        if self.processed_df is None:
            self.preprocess()
            
        # 1. Physical interactions (Torque * Speed = Power proxy)
        self.processed_df['Power'] = self.processed_df['Torque'] * self.processed_df['Rotational_Speed']
        
        # 2. Temperature difference
        self.processed_df['Temp_Diff'] = self.processed_df['Process_Temp'] - self.processed_df['Air_Temp']
        
        # 3. Rolling features (using UDI as an implicit time-step)
        # We calculate rolling stats for critical sensors
        sensors = ['Air_Temp', 'Process_Temp', 'Rotational_Speed', 'Torque', 'Tool_Wear']
        
        for sensor in sensors:
            self.processed_df[f'{sensor}_Rolling_Mean_5'] = self.processed_df[sensor].rolling(window=5).mean()
            self.processed_df[f'{sensor}_Rolling_Std_5'] = self.processed_df[sensor].rolling(window=5).std()
            
        # Fill NaNs from rolling windows (first 4 rows)
        self.processed_df = self.processed_df.bfill()
        
        return self.processed_df

    def save_pipeline(self, path='models/data_pipeline.joblib'):
        """Saves the fitted encoder and state."""
        joblib.dump(self.encoder, path)
        print(f"Pipeline saved to {path}")

if __name__ == "__main__":
    # Test the pipeline
    DATA_PATH = r'c:\Users\shahi\OneDrive\Desktop\Iot intern\AI4I 2020 Predictivee  maintence datasets\ai4i2020.csv'
    pipeline = DataPipeline(DATA_PATH)
    data = pipeline.feature_engineering()
    print("Features created successfully. Shape:", data.shape)
    print(data.head())
