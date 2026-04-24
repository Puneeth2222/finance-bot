from sqlalchemy import create_engine, inspect
from config import config

def inspect_database():
    """Inspect the existing database structure"""
    engine = create_engine(config.DB_URI)
    inspector = inspect(engine)
    
    print("Database Tables:")
    tables = inspector.get_table_names()
    
    for table_name in tables:
        print(f"\nTable: {table_name}")
        columns = inspector.get_columns(table_name)
        for column in columns:
            print(f"  - {column['name']}: {column['type']}")
    
    return tables

if __name__ == "__main__":
    inspect_database()