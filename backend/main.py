from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio

from core.config import settings
from db.session import engine, Base, AsyncSessionLocal
from api.routers import api_router
from engine.processor import process_events
from models.alert import AlertRule
from sqlalchemy import select

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables on startup if they don't exist
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        # Hot-patch the database schema in case the old Volume is still persisting with the wrong Timezone setting
        try:
            await conn.execute(text("ALTER TABLE events ALTER COLUMN timestamp TYPE TIMESTAMP WITH TIME ZONE;"))
        except Exception:
            pass
        
    # Inject Default Rule if not exists
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(AlertRule).limit(1))
        exists = result.scalars().first()
        if not exists:
            # Create a "High Traffic Spike" alert rule
            rule1 = AlertRule(name="Critical Traffic Spike", metric_tracked="events_per_second", operator="gt", threshold=15.0)
            # Create a "Zero Revenue Drop" alert rule
            rule2 = AlertRule(name="Critical Revenue Warning", metric_tracked="revenue_last_minute", operator="lt", threshold=10.0)
            session.add_all([rule1, rule2])
            await session.commit()
        
    # Start the real-time background processor task
    processor_task = asyncio.create_task(process_events())
    
    yield
    
    # Cleanup task on exit
    processor_task.cancel()

app = FastAPI(title=settings.PROJECT_NAME, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": f"Welcome to {settings.PROJECT_NAME} API"}

app.include_router(api_router, prefix="/api")
