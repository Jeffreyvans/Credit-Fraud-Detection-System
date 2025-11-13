# PostgreSQL Database Setup Guide

## Prerequisites
- PostgreSQL installed and running on localhost
- PostgreSQL service running on port 5432 (default)

## Step 1: Install PostgreSQL (if not installed)

### Windows:
1. Download PostgreSQL from https://www.postgresql.org/download/windows/
2. Install PostgreSQL (remember the password you set for the `postgres` user)
3. Make sure PostgreSQL service is running

### Linux:
```bash
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

### Mac:
```bash
brew install postgresql
brew services start postgresql
```

## Step 2: Create Database and User

### Option A: Using PostgreSQL Command Line (psql)

1. Open PostgreSQL command line (as PostgreSQL superuser):
   ```bash
   psql -U postgres
   ```

2. Create the database:
   ```sql
   CREATE DATABASE fraud_detector_db;
   ```

3. (Optional) Create a dedicated user:
   ```sql
   CREATE USER fraud_detector_user WITH PASSWORD 'your_password_here';
   GRANT ALL PRIVILEGES ON DATABASE fraud_detector_db TO fraud_detector_user;
   ```

4. Exit psql:
   ```sql
   \q
   ```

### Option B: Using the provided SQL script

1. Run the SQL script:
   ```bash
   psql -U postgres -f database_setup.sql
   ```

## Step 3: Configure Database Credentials

### Option A: Using Environment Variables

Create a `.env` file in the project root:

```env
# PostgreSQL Database Configuration
DB_USER=postgres
DB_PASSWORD=your_postgres_password_here
DB_HOST=localhost
DB_PORT=5432
DB_NAME=fraud_detector_db

# Flask Secret Key
SECRET_KEY=your-secret-key-change-in-production-zw-2024
```

**Important:** Replace `your_postgres_password_here` with your actual PostgreSQL password.

### Option B: Modify app.py directly

Edit `app.py` and update the database configuration:

```python
DB_USER = 'postgres'
DB_PASSWORD = 'your_postgres_password_here'  # Change this
DB_HOST = 'localhost'
DB_PORT = '5432'
DB_NAME = 'fraud_detector_db'
```

## Step 4: Initialize Database Tables

Run the database initialization script:

```bash
python init_database.py
```

Or the tables will be created automatically when you run the Flask app for the first time.

## Step 5: Verify Database Connection

Test the connection:

```bash
python -c "from app import app, db; app.app_context().push(); db.create_all(); print('Database connected successfully!')"
```

## Troubleshooting

### Error: "password authentication failed"
- **Solution:** Check your PostgreSQL password in the `.env` file or `app.py`
- Verify the password by logging into PostgreSQL:
  ```bash
  psql -U postgres
  ```

### Error: "database does not exist"
- **Solution:** Create the database:
  ```sql
  CREATE DATABASE fraud_detector_db;
  ```

### Error: "could not connect to server"
- **Solution:** Make sure PostgreSQL service is running:
  - Windows: Check Services (services.msc) for "postgresql-x64"
  - Linux: `sudo systemctl status postgresql`
  - Mac: `brew services list`

### Error: "permission denied"
- **Solution:** Make sure the database user has proper permissions:
  ```sql
  GRANT ALL PRIVILEGES ON DATABASE fraud_detector_db TO postgres;
  ```

## Quick Setup (Default Configuration)

If you're using the default PostgreSQL installation:

1. Set PostgreSQL password (if not already set)
2. Create `.env` file`:
   ```env
   DB_USER=postgres
   DB_PASSWORD=postgres
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=fraud_detector_db
   ```

3. Create database:
   ```bash
   psql -U postgres -c "CREATE DATABASE fraud_detector_db;"
   ```

4. Initialize tables:
   ```bash
   python init_database.py
   ```

5. Run the app:
   ```bash
   python app.py
   ```

## Database Schema

The application creates two main tables:

1. **users** - Stores user accounts
   - id (Primary Key)
   - username (Unique)
   - email (Unique, Optional)
   - password_hash
   - created_at
   - updated_at

2. **predictions** - Stores fraud detection predictions
   - id (Primary Key)
   - user_id (Foreign Key to users)
   - id_number
   - client_income
   - loan_amount
   - previous_loans
   - repayment_history
   - loan_duration
   - is_fraud
   - fraud_probability
   - created_at

## Notes

- Never commit the `.env` file to version control (it's already in `.gitignore`)
- In production, use strong passwords and secure database configurations
- The database connection will be established automatically when the app starts
- Tables are created automatically on first run if they don't exist

