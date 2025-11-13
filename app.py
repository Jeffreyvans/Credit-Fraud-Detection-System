"""
MicroFinance Fraud Detector
A Flask web application for detecting fraudulent loan applications using Machine Learning.
"""

import os
import re
from datetime import datetime
import pandas as pd
import numpy as np
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import joblib
import warnings
warnings.filterwarnings('ignore')

# Load environment variables from .env file if it exists
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv not installed, use environment variables or defaults

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production-zw-2024')

# PostgreSQL Database Configuration
# Update these values according to your PostgreSQL setup or set in .env file
DB_USER = os.getenv('DB_USER', 'postgres')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'JEFFVANHS')
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PORT = os.getenv('DB_PORT', '5432')
DB_NAME = os.getenv('DB_NAME', 'CREDIT')

# Database URI for PostgreSQL
app.config['SQLALCHEMY_DATABASE_URI'] = f'postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize SQLAlchemy
db = SQLAlchemy(app)

# Database Models
class User(db.Model):
    """User model for authentication."""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship with predictions
    predictions = db.relationship('Prediction', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set password."""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if password matches hash."""
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'


class Prediction(db.Model):
    """Prediction model for storing fraud detection predictions."""
    __tablename__ = 'predictions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    id_number = db.Column(db.String(20), nullable=False, index=True)
    client_income = db.Column(db.Float, nullable=False)
    loan_amount = db.Column(db.Float, nullable=False)
    previous_loans = db.Column(db.Float, nullable=False)
    repayment_history = db.Column(db.Float, nullable=False)
    loan_duration = db.Column(db.Float, nullable=False)
    is_fraud = db.Column(db.Boolean, nullable=False)
    fraud_probability = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f'<Prediction {self.id} - Fraud: {self.is_fraud}>'

# Directory for storing the trained model
MODEL_DIR = 'model'
MODEL_PATH = os.path.join(MODEL_DIR, 'fraud_detector_model.pkl')
SCALER_PATH = os.path.join(MODEL_DIR, 'scaler.pkl')
DATA_PATH = 'data.csv'

# Create model directory if it doesn't exist
os.makedirs(MODEL_DIR, exist_ok=True)

# Global variables for model and scaler
model = None
scaler = None
feature_names = None  # Store feature names for dashboard

# Database initialization
def init_db():
    """Initialize database tables."""
    with app.app_context():
        try:
            # Test database connection first
            db.engine.connect()
            print("[OK] Database connection successful!")
            
            # Create all tables
            db.create_all()
            print("[OK] Database tables created successfully!")
            
        except Exception as e:
            error_msg = str(e)
            print(f"\n[ERROR] Error connecting to database: {error_msg}")
            print("\n" + "="*60)
            print("DATABASE SETUP REQUIRED")
            print("="*60)
            print("\nPlease follow these steps:")
            print("1. Ensure PostgreSQL is installed and running")
            print("2. Create the database:")
            print(f"   psql -U postgres -c \"CREATE DATABASE {DB_NAME};\"")
            print("3. Verify database credentials in app.py:")
            print(f"   DB_USER={DB_USER}")
            print(f"   DB_PASSWORD={DB_PASSWORD[:3]}... (hidden)")
            print(f"   DB_HOST={DB_HOST}")
            print(f"   DB_PORT={DB_PORT}")
            print(f"   DB_NAME={DB_NAME}")
            print(f"\nCurrent Database URI: postgresql://{DB_USER}:***@{DB_HOST}:{DB_PORT}/{DB_NAME}")
            print("\nSee DATABASE_SETUP.md for detailed instructions.")
            print("="*60 + "\n")
            return False
    return True

# Validate Zimbabwean ID number format: 9 digits + 1 letter + 2 digits (e.g., 632419004M21)
def validate_zimbabwean_id(id_number):
    """
    Validate Zimbabwean ID number format.
    Format: 9 digits + 1 uppercase letter + 2 digits (e.g., 632419004M21)
    """
    if not id_number:
        return False, "ID number is required"
    
    # Remove spaces and convert to uppercase
    id_number = id_number.replace(' ', '').replace('-', '').upper()
    
    # Check length (should be 12 characters)
    if len(id_number) != 12:
        return False, f"ID number must be 12 characters (got {len(id_number)})"
    
    # Check format: 9 digits + 1 letter + 2 digits
    pattern = r'^\d{9}[A-Z]\d{2}$'
    if not re.match(pattern, id_number):
        return False, "ID number format invalid. Expected format: 9 digits + 1 letter + 2 digits (e.g., 632419004M21)"
    
    return True, id_number


def load_model():
    """
    Load the trained model and scaler from disk if they exist.
    This function is called at application startup and before predictions.
    """
    global model, scaler, feature_names
    
    if os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH):
        try:
            model = joblib.load(MODEL_PATH)
            scaler = joblib.load(SCALER_PATH)
            # Load feature names if available
            feature_names_path = os.path.join(MODEL_DIR, 'feature_names.pkl')
            if os.path.exists(feature_names_path):
                feature_names = joblib.load(feature_names_path)
            print("Model and scaler loaded successfully")
            return True
        except Exception as e:
            print(f"Error loading model: {str(e)}")
            return False
    else:
        print("Model files not found. Please train the model first.")
        return False

def get_feature_importance():
    """
    Get feature importance from the trained model for dashboard visualization.
    """
    global model, feature_names
    
    if model is None or feature_names is None:
        if not load_model():
            return None
    
    if model is None:
        return None
    
    # Get feature importances
    importances = model.feature_importances_
    
    # Create dictionary of feature names and importances
    feature_importance_dict = dict(zip(feature_names, importances))
    
    # Sort by importance (descending)
    sorted_features = sorted(feature_importance_dict.items(), key=lambda x: x[1], reverse=True)
    
    return sorted_features


def train_model():
    """
    Train a Random Forest classifier on the data.csv file.
    Preprocesses the data, splits into train/test, trains the model, and saves it.
    """
    global model, scaler, feature_names
    
    try:
        # Check if data file exists
        if not os.path.exists(DATA_PATH):
            raise FileNotFoundError(f"Data file {DATA_PATH} not found. Please ensure data.csv exists.")
        
        # Load the dataset
        print(f"Loading data from {DATA_PATH}...")
        df = pd.read_csv(DATA_PATH)
        
        # Display basic info about the dataset
        print(f"Dataset shape: {df.shape}")
        print(f"Columns: {df.columns.tolist()}")
        
        # Assume the last column is the target variable (fraudulent: 1, legitimate: 0)
        # Exclude id_number from features (it's for validation only, not ML)
        target_column = df.columns[-1]
        
        # Separate features and target (exclude id_number if present)
        columns_to_drop = [target_column]
        if 'id_number' in df.columns:
            columns_to_drop.append('id_number')
        
        X = df.drop(columns=columns_to_drop)
        y = df[target_column]
        
        # Store feature names for dashboard (update global variable)
        globals()['feature_names'] = X.columns.tolist()
        
        # Handle missing values
        X = X.fillna(X.mean())
        
        # Split the data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Scale the features (using global scaler variable)
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Train the Random Forest model (using global model variable)
        print("Training Random Forest model...")
        model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        model.fit(X_train_scaled, y_train)
        
        # Calculate accuracy
        train_accuracy = model.score(X_train_scaled, y_train)
        test_accuracy = model.score(X_test_scaled, y_test)
        
        print(f"Training accuracy: {train_accuracy:.4f}")
        print(f"Test accuracy: {test_accuracy:.4f}")
        
        # Save the model, scaler, and feature names
        joblib.dump(model, MODEL_PATH)
        joblib.dump(scaler, SCALER_PATH)
        joblib.dump(feature_names, os.path.join(MODEL_DIR, 'feature_names.pkl'))
        
        print(f"Model saved to {MODEL_PATH}")
        print(f"Scaler saved to {SCALER_PATH}")
        print(f"Feature names: {feature_names}")
        
        return True, train_accuracy, test_accuracy
        
    except Exception as e:
        print(f"Error training model: {str(e)}")
        return False, None, None


def predict_fraud(features):
    """
    Predict whether a loan application is fraudulent or legitimate.
    
    Args:
        features: List or array of feature values in the correct order
                  Expected order: [client_income, loan_amount, previous_loans, repayment_history, loan_duration]
        
    Returns:
        tuple: (prediction (0 or 1), probability of fraud)
    """
    global model, scaler, feature_names
    
    if model is None or scaler is None:
        # Try to load the model
        if not load_model():
            raise ValueError("Model not loaded. Please train the model first.")
    
    try:
        # Convert features to numpy array and reshape for single prediction
        features_array = np.array(features).reshape(1, -1)
        num_features = features_array.shape[1]
        
        # Check if the number of features matches the model
        # Get expected number of features from scaler
        expected_features = scaler.n_features_in_ if hasattr(scaler, 'n_features_in_') else None
        
        if expected_features and num_features != expected_features:
            # Load feature names if available
            feature_names_path = os.path.join(MODEL_DIR, 'feature_names.pkl')
            if os.path.exists(feature_names_path):
                try:
                    saved_feature_names = joblib.load(feature_names_path)
                    raise ValueError(
                        f"Feature count mismatch! Model expects {expected_features} features ({', '.join(saved_feature_names)}), "
                        f"but received {num_features} features. "
                        f"Please retrain the model with the current data structure by going to /train page."
                    )
                except:
                    pass
            
            raise ValueError(
                f"Feature count mismatch! Model expects {expected_features} features, but received {num_features} features. "
                f"Please retrain the model with the current data structure by going to /train page."
            )
        
        # Scale the features
        features_scaled = scaler.transform(features_array)
        
        # Make prediction
        prediction = model.predict(features_scaled)[0]
        
        # Get probability of fraud (class 1)
        probability = model.predict_proba(features_scaled)[0][1]
        
        return int(prediction), float(probability)
        
    except ValueError as e:
        # Re-raise ValueError with original message
        raise e
    except Exception as e:
        error_msg = str(e)
        if "expecting" in error_msg.lower() and "features" in error_msg.lower():
            raise ValueError(
                f"Model feature mismatch! The trained model expects a different number of features than provided. "
                f"Please retrain the model with the current data structure. Go to /train page and click 'Train/Retrain Model'. "
                f"Original error: {error_msg}"
            )
        raise ValueError(f"Error making prediction: {error_msg}")


@app.route('/')
def index():
    """Homepage - redirect to login if not authenticated, otherwise to application form."""
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('index.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    """User registration page."""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()
        email = request.form.get('email', '').strip()
        
        # Validation
        if not username or not password:
            flash('Username and password are required', 'danger')
            return render_template('signup.html')
        
        if password != confirm_password:
            flash('Passwords do not match', 'danger')
            return render_template('signup.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long', 'danger')
            return render_template('signup.html')
        
        try:
            # Check if username already exists
            existing_user = User.query.filter_by(username=username).first()
            if existing_user:
                flash('Username already exists. Please choose another one.', 'danger')
                return render_template('signup.html')
            
            # Check if email already exists (if provided)
            if email:
                existing_email = User.query.filter_by(email=email).first()
                if existing_email:
                    flash('Email already registered. Please use a different email.', 'danger')
                    return render_template('signup.html')
            
            # Create new user
            new_user = User(username=username, email=email if email else None)
            new_user.set_password(password)
            
            # Save to database
            db.session.add(new_user)
            db.session.commit()
            
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
            
        except Exception as e:
            db.session.rollback()
            error_msg = str(e)
            
            # Provide user-friendly error messages
            if "password authentication failed" in error_msg.lower():
                flash('Database authentication failed. Please check database configuration. See DATABASE_SETUP.md for help.', 'danger')
            elif "could not connect" in error_msg.lower() or "connection refused" in error_msg.lower():
                flash('Cannot connect to database. Please ensure PostgreSQL is running. See DATABASE_SETUP.md for help.', 'danger')
            elif "does not exist" in error_msg.lower():
                flash('Database does not exist. Please create the database. See DATABASE_SETUP.md for help.', 'danger')
            else:
                flash(f'Error during registration: {error_msg}', 'danger')
            
            print(f"Registration error: {error_msg}")
            return render_template('signup.html')
    
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login page."""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        try:
            # Find user in database
            user = User.query.filter_by(username=username).first()
            
            # Check credentials
            if user and user.check_password(password):
                session['username'] = username
                session['user_id'] = user.id
                flash(f'Welcome back, {username}!', 'success')
                return redirect(url_for('index'))
            else:
                flash('Invalid username or password', 'danger')
        except Exception as e:
            error_msg = str(e)
            
            # Provide user-friendly error messages
            if "password authentication failed" in error_msg.lower():
                flash('Database authentication failed. Please check database configuration. See DATABASE_SETUP.md for help.', 'danger')
            elif "could not connect" in error_msg.lower() or "connection refused" in error_msg.lower():
                flash('Cannot connect to database. Please ensure PostgreSQL is running. See DATABASE_SETUP.md for help.', 'danger')
            else:
                flash(f'Error during login: {error_msg}', 'danger')
            
            print(f"Login error: {error_msg}")
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """User logout."""
    session.pop('username', None)
    session.pop('user_id', None)
    flash('You have been logged out successfully', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    """Dashboard showing feature importance and model statistics."""
    if 'username' not in session:
        flash('Please login to access the dashboard', 'warning')
        return redirect(url_for('login'))
    
    # Get feature importance
    feature_importance = get_feature_importance()
    
    # Get model statistics
    model_exists = os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH)
    
    # Prepare data for charts
    chart_data = None
    formatted_importance = None
    if feature_importance:
        # Prepare data for Chart.js
        labels = [feat[0].replace('_', ' ').title() for feat in feature_importance]
        values = [float(feat[1]) * 100 for feat in feature_importance]  # Convert to percentage
        
        # Format importance for display (tuple: (feature_name, importance, formatted_percentage))
        formatted_importance = [
            (feat[0], feat[1], f"{feat[1] * 100:.2f}") 
            for feat in feature_importance
        ]
        
        chart_data = {
            'labels': labels,
            'values': values
        }
    
    return render_template('dashboard.html', 
                         feature_importance=formatted_importance,
                         chart_data=chart_data,
                         model_exists=model_exists)


@app.route('/predict', methods=['POST'])
def predict():
    """
    Handle form submission and make fraud prediction.
    Extracts form data, validates it, makes prediction, and displays result.
    """
    if 'username' not in session:
        flash('Please login to make predictions', 'warning')
        return redirect(url_for('login'))
    
    try:
        # Extract form data
        id_number = request.form.get('id_number', '').strip()
        client_income = float(request.form.get('client_income', 0))
        loan_amount = float(request.form.get('loan_amount', 0))
        previous_loans = float(request.form.get('previous_loans', 0))
        repayment_history = float(request.form.get('repayment_history', 0))
        loan_duration = float(request.form.get('loan_duration', 0))
        
        # Validate ID number first (Zimbabwean format)
        is_valid_id, id_result = validate_zimbabwean_id(id_number)
        if not is_valid_id:
            flash(f'ID Validation Error: {id_result}', 'danger')
            return redirect(url_for('index'))
        
        # Basic validation
        if loan_amount <= 0:
            flash('Loan amount must be greater than 0', 'danger')
            return redirect(url_for('index'))
        
        if client_income < 0:
            flash('Client income cannot be negative', 'danger')
            return redirect(url_for('index'))
        
        if repayment_history < 0 or repayment_history > 100:
            flash('Repayment history score must be between 0 and 100', 'danger')
            return redirect(url_for('index'))
        
        if loan_duration <= 0:
            flash('Loan duration must be greater than 0', 'danger')
            return redirect(url_for('index'))
        
        # Prepare features for prediction (without credit_score, with ID validation)
        # Note: ID number is validated but not used in ML model (it's for identity verification)
        # The order of features must match the training data (data.csv columns order after dropping id_number and target)
        # Expected order: [client_income, loan_amount, previous_loans, repayment_history, loan_duration]
        features = [
            client_income,
            loan_amount,
            previous_loans,
            repayment_history,
            loan_duration
        ]
        
        # Validate feature count (should be 5)
        if len(features) != 5:
            flash(f'Internal error: Invalid number of features ({len(features)}). Expected 5.', 'danger')
            return redirect(url_for('index'))
        
        # Make prediction
        prediction, probability = predict_fraud(features)
        
        # Get user ID from session
        user_id = session.get('user_id')
        if not user_id:
            flash('Session expired. Please login again.', 'warning')
            return redirect(url_for('login'))
        
        # Save prediction to database
        try:
            new_prediction = Prediction(
                user_id=user_id,
                id_number=id_result,
                client_income=client_income,
                loan_amount=loan_amount,
                previous_loans=previous_loans,
                repayment_history=repayment_history,
                loan_duration=loan_duration,
                is_fraud=bool(prediction),
                fraud_probability=probability * 100
            )
            db.session.add(new_prediction)
            db.session.commit()
            print(f"✓ Prediction saved to database (ID: {new_prediction.id})")
        except Exception as e:
            db.session.rollback()
            error_msg = str(e)
            
            # Only show warning if it's a database error, not a prediction error
            if "password authentication failed" in error_msg.lower() or "could not connect" in error_msg.lower():
                flash(f'Warning: Prediction made but could not be saved to database. Please check database configuration. See DATABASE_SETUP.md for help.', 'warning')
            else:
                flash(f'Warning: Prediction made but could not be saved to database: {error_msg}', 'warning')
            
            print(f"Error saving prediction: {error_msg}")
        
        # Prepare result data with formatted values for display
        result = {
            'is_fraud': bool(prediction),
            'probability': probability * 100,  # Convert to percentage
            'probability_formatted': f"{probability * 100:.2f}",  # Formatted as string
            'id_number': id_result,  # Validated and formatted ID
            'client_income': client_income,
            'client_income_formatted': f"{client_income:,.2f}",  # Formatted with commas
            'loan_amount': loan_amount,
            'loan_amount_formatted': f"{loan_amount:,.2f}",  # Formatted with commas
            'previous_loans': previous_loans,
            'previous_loans_formatted': f"{previous_loans:.0f}",  # Formatted as integer
            'repayment_history': repayment_history,
            'repayment_history_formatted': f"{repayment_history:.1f}",  # Formatted with 1 decimal
            'loan_duration': loan_duration,
            'loan_duration_formatted': f"{loan_duration:.0f}"  # Formatted as integer
        }
        
        return render_template('result.html', result=result)
        
    except ValueError as e:
        error_msg = str(e)
        # Check if it's a feature mismatch error
        if "feature" in error_msg.lower() and ("mismatch" in error_msg.lower() or "expecting" in error_msg.lower()):
            flash(
                f'Model needs retraining: {error_msg}. Please go to the Train Model page and retrain the model.',
                'warning'
            )
            # Redirect to train page with a message
            return redirect(url_for('train'))
        else:
            flash(f'Invalid input: {error_msg}', 'danger')
        return redirect(url_for('index'))
    except Exception as e:
        error_msg = str(e)
        # Check if it's a feature mismatch error
        if "feature" in error_msg.lower() and ("mismatch" in error_msg.lower() or "expecting" in error_msg.lower()):
            flash(
                f'Model needs retraining: {error_msg}. Please go to the Train Model page and retrain the model.',
                'warning'
            )
            return redirect(url_for('train'))
        else:
            flash(f'An error occurred: {error_msg}', 'danger')
        return redirect(url_for('index'))


@app.route('/train', methods=['GET', 'POST'])
def train():
    """
    Train or retrain the fraud detection model.
    Can be accessed via GET to show training page, or POST to initiate training.
    """
    if 'username' not in session:
        flash('Please login to train the model', 'warning')
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        try:
            success, train_acc, test_acc = train_model()
            
            if success:
                flash(
                    f'Model trained successfully! Training Accuracy: {train_acc:.2%}, Test Accuracy: {test_acc:.2%}',
                    'success'
                )
            else:
                flash('Error training model. Please check the data file and try again.', 'danger')
                
        except Exception as e:
            flash(f'Error: {str(e)}', 'danger')
    
    # Check if model exists
    model_exists = os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH)
    
    return render_template('train.html', model_exists=model_exists)


# Load model when application starts (compatible with all Flask versions)
_model_loaded = False

@app.before_request
def load_model_if_needed():
    """Load the model before the first request (compatible with Flask 2.2+)."""
    global _model_loaded
    if not _model_loaded:
        load_model()
        _model_loaded = True


if __name__ == '__main__':
    # Initialize database tables
    print("Initializing database...")
    init_db()
    
    # Load model on startup
    load_model()
    
    # Run the Flask application
    app.run(debug=True, host='0.0.0.0', port=5000)

