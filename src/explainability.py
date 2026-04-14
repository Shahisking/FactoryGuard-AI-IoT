import shap
import matplotlib.pyplot as plt
import joblib
import os

class ExplainabilityManager:
    def __init__(self, model_path, data_sample):
        self.model = joblib.load(model_path)
        self.data_sample = data_sample
        self.explainer = None

    def generate_explanations(self, output_dir='plots/'):
        """Step 7: SHAP Explainability."""
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        print("Generating SHAP values (this may take a moment)...")
        # Use TreeExplainer for XGBoost
        self.explainer = shap.TreeExplainer(self.model)
        shap_values = self.explainer.shap_values(self.data_sample)
        
        # Summary Plot
        plt.figure(figsize=(10, 6))
        shap.summary_plot(shap_values, self.data_sample, show=False)
        plt.title("SHAP Feature Importance (Failure Prediction)")
        plt.tight_layout()
        
        plot_path = os.path.join(output_dir, 'shap_summary.png')
        plt.savefig(plot_path)
        plt.close()
        
        print(f"SHAP summary plot saved to {plot_path}")
        return plot_path

if __name__ == "__main__":
    import pandas as pd
    from src.data_pipeline import DataPipeline
    
    # Quick test if data and model exist
    DATA_PATH = r'c:\Users\shahi\OneDrive\Desktop\Iot intern\AI4I 2020 Predictivee  maintence datasets\ai4i2020.csv'
    MODEL_PATH = 'models/xgboost_model.joblib'
    
    if os.path.exists(MODEL_PATH):
        dp = DataPipeline(DATA_PATH)
        data = dp.feature_engineering().drop('Machine_Failure', axis=1)
        
        # Take a sample for SHAP (speed up)
        sample = data.sample(200, random_state=42)
        
        exp = ExplainabilityManager(MODEL_PATH, sample)
        exp.generate_explanations()
    else:
        print("Model not found. Run model training first.")
