# MicroFinance Fraud Detector

A Flask web application for detecting fraudulent loan applications using Machine Learning (Random Forest Classifier).

## Features

- 🎯 **Fraud Detection**: Predict whether a loan application is fraudulent or legitimate
- 🤖 **Machine Learning**: Uses Random Forest Classifier for predictions
- 🎨 **Modern UI**: Bootstrap 5 responsive design
- 🔄 **Model Training**: Train/retrain the model using CSV data
- 🚀 **Deployment Ready**: Includes Procfile for Render/Heroku deployment

## Project Structure

```
FRAUD DETECTION SYSTEM/
│
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── Procfile              # Deployment configuration
├── data.csv              # Training dataset
├── README.md             # Project documentation
│
├── templates/            # HTML templates
│   ├── index.html        # Homepage with form
│   ├── result.html       # Prediction result page
│   └── train.html        # Model training page
│
├── static/               # Static files
│   └── css/
│       └── style.css     # Custom CSS styles
│
└── model/                # Trained model storage
    ├── fraud_detector_model.pkl
    └── scaler.pkl
```

## Installation

1. **Clone the repository** (or download the project files)

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Train the model** (first time):
   - Run the Flask app: `python app.py`
   - Navigate to `http://localhost:5000/train`
   - Click "Train/Retrain Model" to train the model using `data.csv`

2. **Make predictions**:
   - Go to `http://localhost:5000`
   - Fill in the loan application form:
     - Client Income (annual income)
     - Loan Amount (requested loan amount)
     - Credit Score (0-850)
     - Previous Loans Count
     - Repayment History Score (0-100)
     - Loan Duration (months)
   - Click "Check for Fraud" to get the prediction

## Data Format

The `data.csv` file should have the following columns:
- `client_income`: Annual income of the client
- `loan_amount`: Amount requested for the loan
- `credit_score`: Credit score (0-850)
- `previous_loans`: Number of previous loans
- `repayment_history`: Repayment history score (0-100)
- `loan_duration`: Duration of the loan in months
- `fraudulent`: Target variable (0 = legitimate, 1 = fraudulent)

## API Routes

- `GET /` - Homepage with loan application form
- `POST /predict` - Make fraud prediction
- `GET /train` - Show training page
- `POST /train` - Train/retrain the model

## Deployment

### Render/Heroku Deployment

1. **Push your code** to a Git repository (GitHub, GitLab, etc.)

2. **Create a new app** on Render/Heroku

3. **Configure the app**:
   - Set build command: `pip install -r requirements.txt`
   - Set start command: `gunicorn app:app`
   - The Procfile is already configured

4. **Deploy**: The app will automatically deploy when you push to the repository

### Local Deployment

Run the Flask development server:
```bash
python app.py
```

The app will be available at `http://localhost:5000`

## Technologies Used

- **Flask**: Web framework
- **scikit-learn**: Machine learning library
- **pandas**: Data manipulation
- **joblib**: Model serialization
- **numpy**: Numerical computing
- **Bootstrap 5**: Frontend framework
- **gunicorn**: WSGI HTTP server for production

## Model Details

- **Algorithm**: Random Forest Classifier
- **Parameters**:
  - n_estimators: 100
  - max_depth: 10
  - random_state: 42
- **Preprocessing**: StandardScaler for feature scaling
- **Train/Test Split**: 80/20 with stratification

## Notes

- The model needs to be trained before making predictions
- Ensure `data.csv` exists in the project root before training
- The model and scaler are saved in the `model/` directory
- The application includes error handling for missing data and invalid inputs

## License

This project is open source and available for educational purposes.

## Author

MicroFinance Fraud Detector - Built with Flask and Machine Learning

