# How to Fix the Feature Mismatch Error

## Problem
The error "X has 5 features, but StandardScaler is expecting 6 features" occurs because:
- The model was trained with 6 features (including `credit_score`)
- The current data.csv has 5 features (without `credit_score`)
- The prediction code sends 5 features, but the model expects 6

## Solution
**You need to retrain the model with the current data structure.**

### Steps to Retrain:

1. **Start the Flask application:**
   ```bash
   python app.py
   ```

2. **Login to your account:**
   - Go to `http://localhost:5000/login`
   - Login with your credentials

3. **Go to the Train Model page:**
   - Navigate to `http://localhost:5000/train`
   - Or click "Train Model" in the navigation menu

4. **Retrain the model:**
   - Click the "Train/Retrain Model" button
   - Wait for the training to complete (it will show accuracy metrics)

5. **Verify the model:**
   - After training, try making a prediction again
   - The model should now work correctly with 5 features

## What Happens During Retraining?

The training process will:
1. Load data from `data.csv` (5 features)
2. Exclude `id_number` (used for validation only, not ML)
3. Train a new model with the correct feature count
4. Save the updated model, scaler, and feature names
5. Replace the old model files

## Feature Order

The features are used in this order:
1. `client_income`
2. `loan_amount`
3. `previous_loans`
4. `repayment_history`
5. `loan_duration`

This matches the order in `data.csv` (excluding `id_number` and `fraudulent`).

## After Retraining

Once the model is retrained:
- Predictions will work correctly
- The dashboard will show feature importance for the correct features
- All future predictions will use the new 5-feature model

## Notes

- The old model files will be replaced automatically
- No data loss will occur
- The database will continue to store predictions normally
- You can retrain the model anytime to update it with new data

