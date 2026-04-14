import pandas as pd
import numpy as np
from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, precision_recall_curve, auc
import joblib
import os

class ModelPipeline:
    def __init__(self, data=None):
        self.data = data
        self.model = None
        if data is not None:
            self.X = data.drop('Machine_Failure', axis=1)
            self.y = data['Machine_Failure']

    def split_data(self):
        """Step 4: Stratified Train-Test Split."""
        X_train, X_test, y_train, y_test = train_test_split(
            self.X, self.y, test_size=0.2, stratify=self.y, random_state=42
        )
        return X_train, X_test, y_train, y_test

    def train(self, X_train, y_train):
        """Step 5: Train XGBoost with imbalance handling."""
        pos_count = np.sum(y_train == 1)
        neg_count = np.sum(y_train == 0)
        scale_pos_weight = neg_count / pos_count
        
        print(f"Calculated scale_pos_weight: {scale_pos_weight:.2f}")

        # Production settings: balancing depth and estimators to prevent overfitting
        self.model = XGBClassifier(
            n_estimators=300,
            learning_rate=0.03,
            max_depth=5,
            scale_pos_weight=scale_pos_weight,
            random_state=42,
            use_label_encoder=False,
            eval_metric='logloss',
            subsample=0.8,
            colsample_bytree=0.8
        )
        
        self.model.fit(X_train, y_train)
        print("Model training complete.")
        return self.model

    def evaluate(self, X_test, y_test):
        """Step 6: Comprehensive Evaluation."""
        if self.model is None:
            raise ValueError("Model must be trained or loaded before evaluation.")
            
        y_pred = self.model.predict(X_test)
        y_probs = self.model.predict_proba(X_test)[:, 1]
        
        # PR-AUC Calculation (Critical for imbalanced data)
        precision, recall, _ = precision_recall_curve(y_test, y_probs)
        pr_auc = auc(recall, precision)
        
        evaluation = {
            "classification_report": classification_report(y_test, y_pred, output_dict=True),
            "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
            "pr_auc": pr_auc
        }
        
        print(f"\nPrecision-Recall AUC: {pr_auc:.4f}")
        return evaluation

    def save_model(self, model_path='models/xgboost_model.joblib'):
        """Step 8: Save model."""
        if not os.path.exists('models/'):
            os.makedirs('models/')
        joblib.dump(self.model, model_path)
        print(f"Model saved to {model_path}")

    def load_model(self, model_path='models/xgboost_model.joblib'):
        """Load a previously saved model."""
        self.model = joblib.load(model_path)
        return self.model
