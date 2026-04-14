import pandas as pd
import numpy as np
from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, precision_recall_curve, auc
import joblib
import os

class ModelPipeline:
    def __init__(self, data):
        self.data = data
        self.X = data.drop('Machine_Failure', axis=1)
        self.y = data['Machine_Failure']
        self.model = None

    def split_data(self):
        """Step 4: Stratified Train-Test Split."""
        X_train, X_test, y_train, y_test = train_test_split(
            self.X, self.y, test_size=0.2, stratify=self.y, random_state=42
        )
        return X_train, X_test, y_train, y_test

    def train(self, X_train, y_train):
        """Step 5: Train XGBoost with imbalance handling."""
        # Calculate scale_pos_weight: count(negative) / count(positive)
        pos_count = np.sum(y_train == 1)
        neg_count = np.sum(y_train == 0)
        scale_pos_weight = neg_count / pos_count
        
        print(f"Calculated scale_pos_weight: {scale_pos_weight:.2f}")

        self.model = XGBClassifier(
            n_estimators=200,
            learning_rate=0.05,
            max_depth=6,
            scale_pos_weight=scale_pos_weight,
            random_state=42,
            use_label_encoder=False,
            eval_metric='logloss'
        )
        
        self.model.fit(X_train, y_train)
        print("Model training complete.")
        return self.model

    def evaluate(self, X_test, y_test):
        """Step 6: Comprehensive Evaluation."""
        if self.model is None:
            raise ValueError("Model must be trained before evaluation.")
            
        y_pred = self.model.predict(X_test)
        y_probs = self.model.predict_proba(X_test)[:, 1]
        
        # Classification Report
        print("\n--- Classification Report ---")
        print(classification_report(y_test, y_pred))
        
        # Confusion Matrix
        print("\n--- Confusion Matrix ---")
        print(confusion_matrix(y_test, y_pred))
        
        # PR-AUC Calculation
        precision, recall, thresholds = precision_recall_curve(y_test, y_probs)
        pr_auc = auc(recall, precision)
        print(f"\nPrecision-Recall AUC: {pr_auc:.4f}")
        
        return pr_auc

    def save_model(self, model_path='models/xgboost_model.joblib'):
        """Step 8: Save model."""
        joblib.dump(self.model, model_path)
        print(f"Model saved to {model_path}")

if __name__ == "__main__":
    from data_pipeline import DataPipeline
    
    DATA_PATH = r'c:\Users\shahi\OneDrive\Desktop\Iot intern\AI4I 2020 Predictivee  maintence datasets\ai4i2020.csv'
    dp = DataPipeline(DATA_PATH)
    processed_data = dp.feature_engineering()
    
    mp = ModelPipeline(processed_data)
    X_train, X_test, y_train, y_test = mp.split_data()
    mp.train(X_train, y_train)
    mp.evaluate(X_test, y_test)
    mp.save_model()
