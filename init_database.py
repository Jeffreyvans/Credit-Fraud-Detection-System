"""
Database Initialization Script
Creates the database and tables for the Fraud Detection System.
"""

import os
import sys

# Fix encoding for Windows console
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

from app import app, db, User, Prediction

def create_database():
    """Create database tables."""
    with app.app_context():
        try:
            # Test database connection first
            db.engine.connect()
            print("[OK] Database connection successful!")
            
            # Create all tables
            db.create_all()
            print("[OK] Database tables created successfully!")
            
            # Verify tables were created
            print("\nDatabase Tables:")
            print(f"  - {User.__tablename__}")
            print(f"  - {Prediction.__tablename__}")
            
            # Test database connection
            try:
                user_count = User.query.count()
                prediction_count = Prediction.query.count()
                
                print(f"\nCurrent Database Statistics:")
                print(f"  - Users: {user_count}")
                print(f"  - Predictions: {prediction_count}")
            except Exception as e:
                print(f"\nNote: Could not query database statistics: {str(e)}")
            
            print("\n[OK] Database initialization complete!")
            return True
            
        except Exception as e:
            error_msg = str(e)
            print(f"[ERROR] Error creating database tables: {error_msg}")
            print("\nPlease ensure:")
            print("  1. PostgreSQL is running")
            print(f"  2. Database '{app.config['SQLALCHEMY_DATABASE_URI'].split('/')[-1]}' exists")
            print("  3. Database credentials are correct")
            print(f"\nDatabase URI: {app.config['SQLALCHEMY_DATABASE_URI']}")
            print("\nTo create the database, run:")
            print(f"  psql -U postgres -c \"CREATE DATABASE {app.config['SQLALCHEMY_DATABASE_URI'].split('/')[-1]};\"")
            return False

if __name__ == '__main__':
    print("=" * 60)
    print("Fraud Detection System - Database Initialization")
    print("=" * 60)
    print()
    
    success = create_database()
    sys.exit(0 if success else 1)

