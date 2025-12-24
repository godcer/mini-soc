from sqlalchemy import create_engine, Column, String, DateTime, JSON, ForeignKey, Integer, Enum as SQLEnum
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from datetime import datetime
import uuid
from src.models import Severity, AlertStatus

Base = declarative_base()

class DBEvent(Base):
    __tablename__ = 'events'
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    timestamp = Column(DateTime, default=datetime.utcnow)
    source_ip = Column(String, nullable=True)
    destination_ip = Column(String, nullable=True)
    user = Column(String, nullable=True)
    event_type = Column(String)
    raw_content = Column(String)
    metadata_field = Column(JSON, default={}) # 'metadata' is reserved in Base

class DBAlert(Base):
    __tablename__ = 'alerts'

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    timestamp = Column(DateTime, default=datetime.utcnow)
    rule_id = Column(String)
    rule_name = Column(String)
    severity = Column(SQLEnum(Severity))
    confidence_score = Column(Integer, default=50)
    description = Column(String)
    source_ip = Column(String, nullable=True, index=True)
    status = Column(SQLEnum(AlertStatus), default=AlertStatus.OPEN, index=True)
    deduplication_token = Column(String, nullable=True, index=True)
    
    # Simple JSON list storage for related event IDs for this mini-soc
    related_events = Column(JSON, default=[])
    metadata_field = Column(JSON, default={})

class AlertHistory(Base):
    __tablename__ = 'alert_history'
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    alert_id = Column(String, ForeignKey('alerts.id'), index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    previous_status = Column(String, nullable=True)
    new_status = Column(String, nullable=True)
    changed_by = Column(String, default="System")
    details = Column(String, nullable=True)

class AnalystNote(Base):
    __tablename__ = 'notes'
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    alert_id = Column(String, ForeignKey('alerts.id'))
    timestamp = Column(DateTime, default=datetime.utcnow)
    content = Column(String)
    author = Column(String, default="Analyst")

# Setup
DATABASE_URL = "sqlite:///./soc.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)
