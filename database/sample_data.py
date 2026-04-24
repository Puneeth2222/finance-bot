from sqlalchemy.orm import Session
from database.models import SessionLocal, Transaction, Account, Investment, create_tables
from datetime import datetime, timedelta
import random

def create_sample_data():
    """Create sample financial data for testing"""
    # First create tables if they don't exist
    create_tables()
    
    db = SessionLocal()
    
    try:
        # Check if data already exists
        existing_accounts = db.query(Account).count()
        if existing_accounts > 0:
            print("Sample data already exists!")
            return
        
        # Sample accounts
        accounts = [
            Account(
                user_id="user123",
                account_type="checking",
                balance=2500.00,
                account_number="CHK001234"
            ),
            Account(
                user_id="user123",
                account_type="savings",
                balance=10000.00,
                account_number="SAV001234"
            ),
            Account(
                user_id="user123",
                account_type="investment",
                balance=15000.00,
                account_number="INV001234"
            )
        ]
        
        for account in accounts:
            db.add(account)
        
        # Sample transactions
        categories = ["Food", "Transportation", "Entertainment", "Utilities", "Shopping", "Healthcare"]
        transaction_types = ["debit", "credit"]
        
        for i in range(50):
            transaction = Transaction(
                user_id="user123",
                amount=random.uniform(10, 500),
                transaction_type=random.choice(transaction_types),
                category=random.choice(categories),
                description=f"Sample transaction {i+1}",
                date=datetime.now() - timedelta(days=random.randint(1, 90))
            )
            db.add(transaction)
        
        # Sample investments
        investments = [
            Investment(
                user_id="user123",
                symbol="AAPL",
                quantity=10,
                purchase_price=150.00,
                current_price=175.00,
                purchase_date=datetime.now() - timedelta(days=30)
            ),
            Investment(
                user_id="user123",
                symbol="GOOGL",
                quantity=5,
                purchase_price=2500.00,
                current_price=2600.00,
                purchase_date=datetime.now() - timedelta(days=45)
            ),
            Investment(
                user_id="user123",
                symbol="MSFT",
                quantity=15,
                purchase_price=300.00,
                current_price=320.00,
                purchase_date=datetime.now() - timedelta(days=60)
            ),
            Investment(
                user_id="user123",
                symbol="TSLA",
                quantity=8,
                purchase_price=200.00,
                current_price=180.00,
                purchase_date=datetime.now() - timedelta(days=20)
            )
        ]
        
        for investment in investments:
            db.add(investment)
        
        db.commit()
        print("Sample data created successfully!")
        
    except Exception as e:
        db.rollback()
        print(f"Error creating sample data: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    create_sample_data()