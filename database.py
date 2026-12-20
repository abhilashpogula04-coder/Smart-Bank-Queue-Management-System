from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "bank_queue.db"
engine = create_engine(f"sqlite:///{DB_PATH}", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class QueueTicket(Base):
    __tablename__ = "queue_tickets"
    id = Column(Integer, primary_key=True, index=True)
    token_number = Column(String(20), unique=True, nullable=False)
    customer_name = Column(String(100), nullable=False)
    service = Column(String(80), nullable=False)
    priority = Column(String(40), default="Normal")
    position = Column(Integer, default=1)
    status = Column(String(20), default="Waiting")
    created_at = Column(DateTime, default=datetime.now)
    called_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_session():
    return SessionLocal()
