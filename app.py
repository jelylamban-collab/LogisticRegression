import json
from pathlib import Path
from flask import Flask, request, jsonify
import joblib
import pandas as pd

app = Flask(__name__)
MODEL_PATH = Path("model.pkl")

# Load model bundle
loaded = joblib.load(MODEL_PATH)
model = loaded['model']
scaler = loaded.get('scaler')
features = loaded['features']
feature_encodings = loaded['feature_encodings']

print("✓ Model loaded successfully!")
print(f"Features: {features}\n")

def normalize_category(value):
    return str(value).strip().lower()


def parse_int_field(data, key, label, min_value=None, max_value=None):
    raw = data.get(key, None)
    if raw is None or str(raw).strip() == '':
        raise ValueError(f"{label} is required.")

    cleaned = str(raw).strip().replace(',', '')
    if cleaned.startswith('₱'):
        cleaned = cleaned[1:].strip()

    try:
        value = int(float(cleaned))
    except ValueError:
        raise ValueError(f"{label} must be a valid number.")

    if min_value is not None and value < min_value:
        raise ValueError(f"{label} must be at least {min_value}.")
    if max_value is not None and value > max_value:
        raise ValueError(f"{label} must be at most {max_value}.")

    return value


def parse_float_field(data, key, label, min_value=None, max_value=None):
    raw = data.get(key, None)
    if raw is None or str(raw).strip() == '':
        raise ValueError(f"{label} is required.")

    cleaned = str(raw).strip().replace(',', '')
    if cleaned.startswith('₱'):
        cleaned = cleaned[1:].strip()

    try:
        value = float(cleaned)
    except ValueError:
        raise ValueError(f"{label} must be a valid amount.")

    if min_value is not None and value < min_value:
        raise ValueError(f"{label} must be at least {min_value}.")
    if max_value is not None and value > max_value:
        raise ValueError(f"{label} must be at most {max_value}.")

    return value

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.json or {}

        # Parse and validate input
        age = parse_int_field(data, 'age', 'Age', 18, 70)
        monthly_income = parse_float_field(data, 'monthly_income', 'Monthly Income', 1000)
        years_at_company = parse_int_field(data, 'years_at_company', 'Years at Company', 0, 50)
        work_life_balance = parse_int_field(data, 'work_life_balance', 'Work-Life Balance', 1, 4)
        job_satisfaction = parse_int_field(data, 'job_satisfaction', 'Job Satisfaction', 1, 4)
        job_involvement = parse_int_field(data, 'job_involvement', 'Job Involvement', 1, 4)
        environment_satisfaction = parse_int_field(data, 'environment_satisfaction', 'Environment Satisfaction', 1, 4)
        job_role = str(data.get('job_role', '')).strip()
        if not job_role:
            raise ValueError("Job Role is required.")
        overtime = str(data.get('overtime', '')).strip()
        if overtime not in ['Yes', 'No']:
            raise ValueError("Overtime is required and must be Yes or No.")
        distance_from_home = parse_int_field(data, 'distance_from_home', 'Distance From Home', 0, 100)
        years_since_last_promotion = parse_int_field(data, 'years_since_last_promotion', 'Years Since Last Promotion', 0, 50)
        
        # Encode categorical variables
        overtime_encoded = feature_encodings['OverTime'].get(overtime, 0)
        job_role_mapping = feature_encodings.get('JobRole', {})
        job_role_encoded = job_role_mapping.get(job_role)
        if job_role_encoded is None:
            raise ValueError("Job Role is not recognized by the trained model. Please retrain the model or select a valid role.")
        
        # Build feature vector
        input_data = pd.DataFrame([[
            age,
            monthly_income,
            years_at_company,
            work_life_balance,
            job_satisfaction,
            job_involvement,
            environment_satisfaction,
            overtime_encoded,
            distance_from_home,
            years_since_last_promotion,
            job_role_encoded
        ]], columns=features)
        
        # Make prediction
        if scaler is not None:
            input_for_model = scaler.transform(input_data)
        else:
            input_for_model = input_data

        prediction = model.predict(input_for_model)[0]
        probability = model.predict_proba(input_for_model)[0]
        
        prediction_label = (
            "High Attrition Risk (Probably Will Leave)"
            if prediction == 1
            else "Low Attrition Risk (Probably Will Not Leave)"
        )
        recommendation = (
            "This employee shows elevated attrition indicators. Consider a retention discussion, workload review, and targeted engagement plan."
            if prediction == 1
            else "This employee currently shows stable retention indicators. Continue regular engagement and career development support."
        )
        
        return jsonify({
            "prediction": prediction_label,
            "probability_stay": float(probability[0]),
            "probability_leave": float(probability[1]),
            "recommendation": recommendation
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "Model API is running"}), 200

if __name__ == '__main__':
    app.run(debug=True, port=5000)
