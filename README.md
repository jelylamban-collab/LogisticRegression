# Employee Attrition Prediction System (Logistic Regression)

This project predicts employee attrition risk and provides decision-support recommendations through a PHP web interface connected to a Flask API.

## Problem Relevance

Employee attrition has direct cost and productivity impact. This system uses Logistic Regression because:

- The target is binary (Attrition vs No Attrition).
- The model outputs probabilities, which are useful for risk scoring.
- Coefficients are interpretable for HR decision support.

## Dataset and Preparation

Data file: `employee.csv`

Preparation steps in `train_model.py`:

- Remove duplicate rows.
- Drop non-predictive identifier (`Employee_ID`).
- Normalize text labels (trim + lowercase).
- Keep raw categorical values and let the sklearn pipeline one-hot encode them.
- Convert numeric columns safely (`to_numeric` with coercion).
- Add engineered features that make salary and ratings matter more clearly:
  - Compensation_Level_Ratio
  - Recognition_Index
  - Stability_Index
  - Commute_Load
- Drop invalid target rows.

## Model Development

Model: Logistic Regression inside a pipeline:

- `ColumnTransformer` with numeric scaling and categorical one-hot encoding
- `SimpleImputer` for missing values
- `LogisticRegression(max_iter=4000, random_state=42)`

Split strategy:

- Train: 60%
- Validation: 20%
- Test: 20%

Also includes 5-fold stratified cross-validation on training data.

## Evaluation and Analysis

Metrics computed for train/validation/test:

- Accuracy
- Precision
- Recall
- F1-score
- ROC AUC
- Confusion Matrix
- Classification report

Saved artifacts:

- `model.pkl`: model bundle + metadata
- `model_metrics.json`: full evaluation report for transparency

## System Functionality

Architecture:

- Frontend: `index.php` + `style.css`
- Prediction API: `app.py` (Flask)
- Training pipeline: `train_model.py`

Flow:

1. User inputs employee details in web form.
2. PHP sends JSON request to Flask `/predict`.
3. Flask validates, preprocesses, predicts, and returns probabilities + recommendation.
4. PHP shows prediction, risk level, probabilities, and decision-support note.

## UI Input/Output Design

- Clear form fields with validation constraints.
- Modal output for prediction results.
- Probability display in percentage format.
- Test-set metrics panel shown in UI using `/model-metrics` endpoint.

## Prediction Interpretation and Decision Support

- Returns both class prediction and attrition probability.
- Assigns risk level (Low/Moderate/High) from probability.
- Provides recommendation text for each risk tier.
- Provides decision-support note to reinforce responsible use.
- The updated pipeline uses a calibrated decision-support score so high salary and strong performance ratings push risk downward unless other factors are strong enough to offset them.
- The warning threshold is set slightly below 0.50 so obvious attrition patterns are easier to flag early.

## Code Quality and Documentation

- Modular helper functions in Flask and training scripts.
- Error handling for invalid input and API connection issues.
- Persistent model/evaluation artifacts for reproducibility.
- This README maps implementation to grading criteria.

## How to Run

1. Train model:
   - `c:/xampp/htdocs/Lamban_PHP_Python_KNN_Activity/.venv/Scripts/python.exe train_model.py`
2. Run Flask API:
   - `c:/xampp/htdocs/Lamban_PHP_Python_KNN_Activity/.venv/Scripts/python.exe app.py`
3. Open PHP page from XAMPP:
   - `http://localhost/Lamban_PHP_Python_KNN_Activity/index.php`

Make sure Flask is running before submitting prediction requests from the PHP page.
