import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, DateTime, Index
from sqlalchemy.dialects.postgresql import UUID

from db.session import Base

class Event(Base):
    __tablename__ = "events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    timestamp = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    event_type = Column(String, index=True, nullable=False)
    user_id = Column(String, index=True) # Making string to accommodate generic IDs
    amount = Column(Float, nullable=True)
    region = Column(String, nullable=True)
    device = Column(String, nullable=True)

    # Added index on timestamp for time-series querying efficiency
    __table_args__ = (
        Index("ix_events_timestamp", "timestamp"),
    )
