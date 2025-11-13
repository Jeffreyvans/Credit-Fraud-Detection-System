-- PostgreSQL Database Setup Script
-- Run this script to create the database for the Fraud Detection System

-- Create database (run as PostgreSQL superuser)
CREATE DATABASE fraud_detector_db;

-- Connect to the database
\c fraud_detector_db;

-- Note: Tables will be created automatically by SQLAlchemy
-- You can run the init_database.py script to create tables

-- Optional: Create a dedicated user for the application
-- CREATE USER fraud_detector_user WITH PASSWORD 'your_password_here';
-- GRANT ALL PRIVILEGES ON DATABASE fraud_detector_db TO fraud_detector_user;

-- Grant privileges on all tables in the public schema
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO fraud_detector_user;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO fraud_detector_user;

