import os
import pandas as pd
from src.data_pipeline import DataPipeline
from src.model_pipeline import ModelPipeline
from src.explainability import ExplainabilityManager

# Configurations
DATA_PATH = r'c:\Users\shahi\OneDrive\Desktop\Iot intern\AI4I 2020 Predictivee  maintence datasets\ai4i2020.csv'
MODEL_PATH = 'models/xgboost_model.joblib'
PIPELINE_PATH = 'models/data_pipeline.joblib'

def run_full_pipeline():
    print("=== [STEP 1-3] Data Pipeline ===")
    dp = DataPipeline(DATA_PATH)
    processed_data = dp.feature_engineering()
    dp.save_pipeline(PIPELINE_PATH)
    print(f"Data processed. Shape: {processed_data.shape}")

    print("\n=== [STEP 4-6] Model Pipeline ===")
    mp = ModelPipeline(processed_data)
    X_train, X_test, y_train, y_test = mp.split_data()
    
    print("Training production model...")
    mp.train(X_train, y_train)
    
    print("Evaluating model...")
    results = mp.evaluate(X_test, y_test)
    
    print("\n=== [STEP 7-8] Explainability & Persistence ===")
    mp.save_model(MODEL_PATH)
    
    # Generate SHAP explanations
    sample = X_test.sample(200, random_state=42)
    exp = ExplainabilityManager(MODEL_PATH, sample)
    exp.generate_explanations()
    
    print("\n=== Pipeline Execution Successful ===")
    print(f"Final model ready at {MODEL_PATH}")
    print("Run 'python src/api.py' to start the deployment server.")

if __name__ == "__main__":
    if not os.path.exists(DATA_PATH):
        print(f"Error: Dataset not found at {DATA_PATH}")
    else:
        run_full_pipeline()
