from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from db.session import get_db
from models.event import Event
from schemas.event import EventCreate, EventResponse
from engine.stream import event_queue

router = APIRouter()

@router.post("/ingest", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
async def ingest_event(event_in: EventCreate, db: AsyncSession = Depends(get_db)):
    db_event = Event(**event_in.model_dump())
    db.add(db_event)
    await db.commit()
    await db.refresh(db_event)
    
    # Push event to real-time processor queue
    await event_queue.put(event_in.model_dump())
    
    return db_event

@router.post("/ingest/batch", response_model=int, status_code=status.HTTP_201_CREATED)
async def ingest_events_batch(events_in: List[EventCreate], db: AsyncSession = Depends(get_db)):
    """
    Ingest multiple events in a single transaction efficiently.
    Returns the number of events inserted.
    """
    event_dicts = [event.model_dump() for event in events_in]
    db_events = [Event(**event_dict) for event_dict in event_dicts]
    db.add_all(db_events)
    await db.commit()
    
    # Push batch directly to the streaming engine queue
    for event_dict in event_dicts:
        await event_queue.put(event_dict)
        
    return len(db_events)
