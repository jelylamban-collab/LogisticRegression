import pandas as pd
import joblib
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, recall_score, f1_score, confusion_matrix, precision_score
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder

# Load dataset
data = pd.read_csv('employee.csv')


# Convert categorical to numeric
# Handle both 'Yes'/'No' format and 0/1 format reliably
attrition_values = set(data['Attrition'].dropna().astype(str).str.strip().unique())
if attrition_values.issubset({'No', 'Yes', '0', '1'}):
    data['Attrition'] = (
        data['Attrition']
        .astype(str)
        .str.strip()
        .replace({'No': '0', 'Yes': '1'})
        .astype(int)
    )
else:
    # Fallback for already numeric columns
    data['Attrition'] = pd.to_numeric(data['Attrition'], errors='coerce').fillna(0).astype(int)

if data['OverTime'].dtype == 'object':
    data['OverTime'] = data['OverTime'].map({'No': 0, 'Yes': 1})
else:
    # Already numeric
    pass

# Ensure all numeric columns are properly typed
data['OverTime'] = pd.to_numeric(data['OverTime'], errors='coerce').fillna(0).astype(int)

# Encode JobRole
le = LabelEncoder()
data['JobRole_Encoded'] = le.fit_transform(data['JobRole'])



# Feature extraction
features = ['Age', 'MonthlyIncome', 'YearsAtCompany', 'WorkLifeBalance', 
            'JobSatisfaction', 'JobInvolvement', 'EnvironmentSatisfaction', 
            'OverTime', 'DistanceFromHome', 'YearsSinceLastPromotion', 'JobRole_Encoded']
X = data[features]
y = data['Attrition']



# Split dataset with stratification
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
print(f"\nTrain set: {X_train.shape[0]}, Test set: {X_test.shape[0]}")

# Define evaluation function
def evaluateModel(name, y_true, y_pred):
    print(f"\n{'='*50}")
    print(f"{name} Results:")
    print(f"{'='*50}")
    print("Accuracy: ", f"{accuracy_score(y_true, y_pred):.4f}")
    print("Precision:", f"{precision_score(y_true, y_pred, zero_division=0):.4f}")
    print("Recall:   ", f"{recall_score(y_true, y_pred, zero_division=0):.4f}")
    print("F1 Score: ", f"{f1_score(y_true, y_pred, zero_division=0):.4f}")
    print("\nConfusion Matrix:")
    print(confusion_matrix(y_true, y_pred))
    print()

# Model training
print("\nTraining Logistic Regression model...")
model = LogisticRegression(
    max_iter=5000,
    random_state=42,
    class_weight='balanced'
)
model.fit(X_train, y_train)

# Predictions
y_pred_train = model.predict(X_train)
y_pred_test = model.predict(X_test)

# Evaluation
evaluateModel("Logistic Regression (Multiclass)", y_test, y_pred_test)

# Save model

model_bundle = {
    'model': model,
    'features': features,
    'feature_encodings': {
        'OverTime': {'No': 0, 'Yes': 1},
        'JobRole': {role: idx for idx, role in enumerate(le.classes_)}
    }
}
joblib.dump(model_bundle, 'model.pkl')

