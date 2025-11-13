# Quick Start Guide - MicroFinance Fraud Detector

## Local Development Setup

1. **Install Python** (3.8 or higher recommended)

2. **Create a virtual environment** (optional but recommended):
   ```bash
   python -m venv venv
   # Activate it:
   # Windows:
   venv\Scripts\activate
   # Linux/Mac:
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Train the model** (first time only):
   - Run the app: `python app.py`
   - Open browser: `http://localhost:5000/train`
   - Click "Train/Retrain Model"
   - Wait for training to complete (you'll see a success message)

5. **Use the application**:
   - Go to `http://localhost:5000`
   - Fill in the loan application form
   - Click "Check for Fraud"
   - View the prediction result

## Deployment to Render/Heroku

1. **Push your code** to a Git repository (GitHub, GitLab, etc.)

2. **Create a new app** on Render or Heroku

3. **Configure the app**:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app`
   - Python Version: 3.8 or higher

4. **Deploy**: The app will automatically deploy when you push to the repository

5. **Train the model** after deployment:
   - Go to `https://your-app-url/train`
   - Click "Train/Retrain Model"

## Notes

- The `data.csv` file must exist in the project root
- The model files will be created in the `model/` directory after training
- Make sure to train the model before making predictions
- The app uses a Random Forest Classifier with 100 estimators

## Troubleshooting

- **Error: Model not found**: Train the model first at `/train`
- **Error: Data file not found**: Ensure `data.csv` exists in the project root
- **Error: Invalid input**: Check that all form fields are filled correctly
- **Port already in use**: Change the port in `app.py` (line 274)

