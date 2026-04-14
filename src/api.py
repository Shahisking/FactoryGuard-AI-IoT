from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import pandas as pd
import numpy as np
import time
import os

# Create Flask app
app = Flask(__name__)
CORS(app) # Enable CORS for all routes

# Configurations
DATA_PATH = r'c:\Users\shahi\OneDrive\Desktop\Iot intern\AI4I 2020 Predictivee  maintence datasets\ai4i2020.csv'
MODEL_PATH = 'models/xgboost_model.joblib'
ENCODER_PATH = 'models/data_pipeline.joblib'

model = None
encoder = None

def load_assets():
    global model, encoder
    if os.path.exists(MODEL_PATH):
        model = joblib.load(MODEL_PATH)
        print("Model loaded.")
    if os.path.exists(ENCODER_PATH):
        encoder = joblib.load(ENCODER_PATH)
        print("Encoder loaded.")

@app.route('/', methods=['GET'])
def index():
    return jsonify({
        "message": "FactoryGuard AI API is running.",
        "health": "/health",
        "history": "/history",
        "dashboard_info": "Visit http://localhost:5173 for the web dashboard."
    })

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy", "model_loaded": model is not None})

@app.route('/history', methods=['GET'])
def history():
    """Returns a sample of historical data for the dashboard charts."""
    try:
        if not os.path.exists(DATA_PATH):
            return jsonify({"error": "Dataset not found"}), 404
            
        df = pd.read_csv(DATA_PATH)
        # Sample the last 30 rows for the 'live' feel
        sample = df.tail(30).copy()
        
        # Mapping columns to cleaner names
        mapping = {
            'Air temperature [K]': 'air_temp',
            'Process temperature [K]': 'process_temp',
            'Rotational speed [rpm]': 'rotational_speed',
            'Torque [Nm]': 'torque',
            'Tool wear [min]': 'tool_wear',
            'Machine failure': 'failure'
        }
        sample = sample.rename(columns=mapping)
        
        # Select only necessary columns
        cols_to_keep = list(mapping.values()) + ['Type']
        data = sample[cols_to_keep].to_dict(orient='records')
        
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/predict', methods=['POST'])
def predict():
    start_time = time.time()
    
    if model is None:
        return jsonify({"error": "Model not loaded"}), 500
        
    try:
        data = request.json
        # Convert to DataFrame
        # Handle both standard and dash-friendly keys
        key_map = {
            'air_temp': 'Air_Temp',
            'process_temp': 'Process_Temp',
            'rotational_speed': 'Rotational_Speed',
            'torque': 'Torque',
            'tool_wear': 'Tool_Wear'
        }
        clean_data = {}
        for k, v in data.items():
            if k in key_map:
                clean_data[key_map[k]] = v
            else:
                clean_data[k] = v
        
        df_input = pd.DataFrame([clean_data])
        
        # 1. Preprocessing (Encoding Type)
        df_input['Type_Encoded'] = encoder.transform(df_input['Type'])
        
        # 2. Feature Engineering
        df_input['Power'] = df_input['Torque'] * df_input['Rotational_Speed']
        df_input['Temp_Diff'] = df_input['Process_Temp'] - df_input['Air_Temp']
        
        # 3. Rolling Features Fallback
        sensors = ['Air_Temp', 'Process_Temp', 'Rotational_Speed', 'Torque', 'Tool_Wear']
        for sensor in sensors:
            df_input[f'{sensor}_Rolling_Mean_5'] = df_input[sensor]
            df_input[f'{sensor}_Rolling_Std_5'] = 0.0
            
        # Reorder to match training set columns
        expected_cols = model.get_booster().feature_names
        features = df_input[expected_cols]
        
        # Prediction
        prediction = int(model.predict(features)[0])
        probability = float(model.predict_proba(features)[0][1])
        
        latency = (time.time() - start_time) * 1000 # ms
        
        return jsonify({
            "failure_prediction": prediction,
            "failure_probability": f"{probability:.4f}",
            "latency_ms": f"{latency:.2f}"
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 400

if __name__ == '__main__':
    load_assets()
    app.run(host='0.0.0.0', port=5000, debug=False)
