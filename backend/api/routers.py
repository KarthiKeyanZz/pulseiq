from fastapi import APIRouter
from api.endpoints import events
from api.endpoints import stream
from api.endpoints import alerts

api_router = APIRouter()
api_router.include_router(events.router, prefix="/events", tags=["events"])
api_router.include_router(stream.router, prefix="/stream", tags=["stream"])
api_router.include_router(alerts.router, prefix="/alerts", tags=["alerts"])
