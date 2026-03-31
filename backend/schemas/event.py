from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict
from uuid import UUID

class EventCreate(BaseModel):
    timestamp: datetime
    event_type: str
    user_id: Optional[str] = None
    amount: Optional[float] = None
    region: Optional[str] = None
    device: Optional[str] = None

class EventResponse(EventCreate):
    id: UUID

    model_config = ConfigDict(from_attributes=True)
