#!/usr/bin/env python3
"""
Database setup script
"""

import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import sys

def create_database():
    """Create the transactionsdb database if it doesn't exist"""
    try:
        # Connect to PostgreSQL server (not to a specific database)
        conn = psycopg2.connect(
            host="127.0.0.1",
            user="postgres",
            password="root",
            port=5432
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        
        cursor = conn.cursor()
        
        # Check if database exists
        cursor.execute("SELECT 1 FROM pg_catalog.pg_database WHERE datname = 'TransactionsDB'")
        exists = cursor.fetchone()
        
        if not exists:
            print("Creating database 'TransactionsDB'...")
            cursor.execute("CREATE DATABASE \"TransactionsDB\"")
            print("✅ Database 'TransactionsDB' created successfully!")
        else:
            print("✅ Database 'TransactionsDB' already exists!")
        
        cursor.close()
        conn.close()
        return True
        
    except psycopg2.Error as e:
        print(f"❌ Error creating database: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def create_tables():
    """Create the application tables"""
    try:
        from database.models import create_tables
        print("Creating application tables...")
        create_tables()
        print("✅ Application tables created successfully!")
        return True
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        return False

def main():
    print("🏗️  Database Setup")
    print("=" * 30)
    
    # Step 1: Create database
    if not create_database():
        print("Failed to create database. Please check your PostgreSQL connection.")
        sys.exit(1)
    
    # Step 2: Create tables
    if not create_tables():
        print("Failed to create tables. Please check your database connection.")
        sys.exit(1)
    
    print("\n🎉 Database setup completed successfully!")
    print("You can now run: python database/sample_data.py")

if __name__ == "__main__":
    main()