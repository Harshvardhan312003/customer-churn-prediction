import pandas as pd
import numpy as np
import pickle
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# --- Define ALL 19 features in the EXACT order the model expects ---
# You MUST verify this list and the order from your X.columns output!
FULL_FEATURE_NAMES = [
    'gender', 'SeniorCitizen', 'Partner', 'Dependents', 'tenure', 
    'PhoneService', 'MultipleLines', 'InternetService', 'OnlineSecurity', 
    'OnlineBackup', 'DeviceProtection', 'TechSupport', 'StreamingTV', 
    'StreamingMovies', 'Contract', 'PaperlessBilling', 'PaymentMethod', 
    'MonthlyCharges', 'TotalCharges'
]

# --- Define Default/Mean values for features NOT taken from the user ---
# Replace these with the actual mean/mode of your training      `data
DEFAULT_VALUES = {
    'gender': 0.5, 'SeniorCitizen': 0.16, 'Partner': 0.48, 'Dependents': 0.30, 
    'PhoneService': 0.90, 'MultipleLines': 0.42, 'OnlineBackup': 0.40, 
    'DeviceProtection': 0.40, 'TechSupport': 0.30, 'StreamingTV': 0.38, 
    'StreamingMovies': 0.39, 'PaperlessBilling': 0.59, 
    'PaymentMethod': 1.63, 'TotalCharges': 2283.3 # Example Mean
}

# --- Load Model and Scaler (same as before) ---
try:
    with open('churn_model.pkl', 'rb') as model_file:
        model = pickle.load(model_file)
    with open('scaler.pkl', 'rb') as scaler_file:
        scaler = pickle.load(scaler_file)
    print("✅ Models loaded successfully!")
except Exception as e:
    # ... (Error handling) ...
    pass  # <--- ADD THIS LINE
@app.route('/predict', methods=['POST'])
def predict_churn():
    data = request.get_json(force=True)
    
    # User input contains only 5 features
    USER_INPUT_FEATURES = {
        'Contract': data.get('Contract'),
        'OnlineSecurity': data.get('OnlineSecurity'),
        'tenure': data.get('tenure'),
        'InternetService': data.get('InternetService'),
        'MonthlyCharges': data.get('MonthlyCharges')
    }
    
    # 1. Reconstruct the full 19-feature input dictionary
    full_input = DEFAULT_VALUES.copy()
    
    for feature, value in USER_INPUT_FEATURES.items():
        if value is not None:
            # Ensure numerical type conversion for user input
            full_input[feature] = float(value)
    
    # 2. Create DataFrame ensuring the correct order
    input_list = [full_input[feature] for feature in FULL_FEATURE_NAMES]
    input_array = np.array(input_list).reshape(1, -1)

    # 3. Scale and Predict
    try:
        scaled_input = scaler.transform(input_array)
        prediction_proba = model.predict_proba(scaled_input)[0][1]
        prediction = 1 if prediction_proba >= 0.5 else 0

        result = {
            'prediction': int(prediction),
            'probability_churn': float(f'{prediction_proba:.4f}'),
            'message': 'Customer likely to churn' if prediction == 1 else 'Customer will stay'
        }
        return jsonify(result)

    except Exception as e:
        return jsonify({"error": f"Prediction failed: {e}"}), 400

if __name__ == '__main__':
    app.run(debug=True)