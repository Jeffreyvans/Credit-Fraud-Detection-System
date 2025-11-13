"""
Quick Database Setup Script
Helps you set up the PostgreSQL database for the Fraud Detection System.
"""

import os
import sys
import subprocess

def check_postgresql_running():
    """Check if PostgreSQL is running."""
    try:
        # Try to connect to PostgreSQL
        import psycopg2
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            user="postgres",
            database="postgres"
        )
        conn.close()
        return True
    except Exception as e:
        return False

def create_database():
    """Create the database."""
    print("\n" + "="*60)
    print("Database Setup for Fraud Detection System")
    print("="*60)
    print()
    
    print("Step 1: Checking PostgreSQL connection...")
    if not check_postgresql_running():
        print("✗ PostgreSQL is not running or cannot be connected.")
        print("\nPlease ensure:")
        print("  1. PostgreSQL is installed")
        print("  2. PostgreSQL service is running")
        print("  3. You have the correct password")
        return False
    else:
        print("✓ PostgreSQL is running")
    
    print("\nStep 2: Getting database credentials...")
    db_user = input("PostgreSQL username (default: postgres): ").strip() or "postgres"
    db_password = input("PostgreSQL password: ").strip()
    
    if not db_password:
        print("✗ Password is required")
        return False
    
    print("\nStep 3: Creating database...")
    try:
        import psycopg2
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            user=db_user,
            password=db_password,
            database="postgres"
        )
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Check if database exists
        cursor.execute("SELECT 1 FROM pg_database WHERE datname = 'fraud_detector_db'")
        exists = cursor.fetchone()
        
        if exists:
            print("✓ Database 'fraud_detector_db' already exists")
        else:
            cursor.execute("CREATE DATABASE fraud_detector_db")
            print("✓ Database 'fraud_detector_db' created successfully")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"✗ Error creating database: {str(e)}")
        return False
    
    print("\nStep 4: Creating .env file...")
    env_content = f"""# PostgreSQL Database Configuration
DB_USER={db_user}
DB_PASSWORD={db_password}
DB_HOST=localhost
DB_PORT=5432
DB_NAME=fraud_detector_db

# Flask Secret Key
SECRET_KEY=your-secret-key-change-in-production-zw-2024
"""
    
    try:
        with open('.env', 'w') as f:
            f.write(env_content)
        print("✓ .env file created successfully")
        print("  (Make sure .env is in .gitignore and never commit it!)")
    except Exception as e:
        print(f"✗ Error creating .env file: {str(e)}")
        return False
    
    print("\nStep 5: Initializing database tables...")
    try:
        # Set environment variables
        os.environ['DB_USER'] = db_user
        os.environ['DB_PASSWORD'] = db_password
        os.environ['DB_HOST'] = 'localhost'
        os.environ['DB_PORT'] = '5432'
        os.environ['DB_NAME'] = 'fraud_detector_db'
        
        from app import app, db, init_db
        if init_db():
            print("✓ Database tables created successfully")
            print("\n" + "="*60)
            print("✓ Database setup complete!")
            print("="*60)
            print("\nYou can now run the Flask application:")
            print("  python app.py")
            print("\nOr initialize the database manually:")
            print("  python init_database.py")
            return True
        else:
            return False
    except Exception as e:
        print(f"✗ Error initializing tables: {str(e)}")
        print("\nYou can try running manually:")
        print("  python init_database.py")
        return False

if __name__ == '__main__':
    try:
        create_database()
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Error during setup: {str(e)}")
        sys.exit(1)

