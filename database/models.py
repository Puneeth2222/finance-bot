from sqlalchemy import Column, String, Float, Date, ARRAY, create_engine
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from config import config

Base = declarative_base()

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(UUID(as_uuid=True), primary_key=True, index=True)
    user_id = Column(String, index=True)
    account_id = Column(String, index=True)
    date = Column(Date)
    amount = Column(Float)
    currency = Column(String)
    type = Column(String)        # debit, credit
    merchant = Column(String)
    category = Column(String)
    payment_method = Column(String)
    notes = Column(String)
    tags = Column(JSONB, default=list)

# Database setup
engine = create_engine(config.DB_URI)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def create_tables():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
