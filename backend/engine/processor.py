import asyncio
import time
from collections import deque
from engine.stream import event_queue, manager
from sqlalchemy import select
from db.session import AsyncSessionLocal
from models.alert import AlertRule
from engine.alerts import evaluate_alerts

# Sliding windows stored in-memory
# Each deque will store tuples of (timestamp, amount) or just (timestamp) depending on the logic
window_10s = deque()
window_1m = deque()
window_5m = deque()

async def process_events():
    """
    Background worker that continuously drains the queue and calculates real-time metrics.
    """
    print("Background event processor started.")
    
    # Run the broadcast loop concurrently but independently from the ingestion loop
    asyncio.create_task(broadcast_metrics_loop())

    while True:
        try:
            # Block until an event is available in the queue
            event_data = await event_queue.get()
            
            current_time = time.time()
            amount = float(event_data.get("amount") or 0.0)
            event_type = event_data.get("event_type", "unknown")
            device = event_data.get("device", "unknown")
            
            # Store event in windows
            event_record = {"ts": current_time, "amount": amount, "type": event_type, "device": device}
            
            window_10s.append(event_record)
            window_1m.append(event_record)
            window_5m.append(event_record)
            
            event_queue.task_done()
        except asyncio.CancelledError:
            print("Event processor stopped.")
            break
        except Exception as e:
            print(f"Error processing event: {e}")

async def broadcast_metrics_loop():
    """
    Calculates sliding window metrics every 1 second and broadcasts to WebSockets.
    """
    while True:
        try:
            await asyncio.sleep(1)
            current_time = time.time()
            
            # 1. Clean up old events from sliding windows
            clean_window(window_10s, current_time, 10)
            clean_window(window_1m, current_time, 60)
            clean_window(window_5m, current_time, 300)
            
            # 2. Compute metrics
            purchases_1m = [e for e in window_1m if e["type"] == "purchase"]
            errors_5m = [e for e in window_5m if e["type"] == "error"]
            mobile_users = len([e for e in window_5m if e["device"] == "mobile"])
            desktop_users = len([e for e in window_5m if e["device"] == "desktop"])
            
            revenue = round(sum(e["amount"] for e in window_1m), 2)
            aov = round(revenue / len(purchases_1m), 2) if purchases_1m else 0
            error_rate = round((len(errors_5m) / len(window_5m)) * 100, 2) if window_5m else 0
            
            metrics = {
                "events_per_second": len(window_10s) / 10 if window_10s else 0,
                "revenue_last_minute": revenue,
                "total_events_5m": len(window_5m),
                "aov_1m": aov,
                "error_rate_5m": error_rate,
                "mobile_users": mobile_users,
                "desktop_users": desktop_users,
                "timestamp": current_time
            }
            
            # 2.5 Evaluate Alerts globally
            # Fetch active alert rules from DB for current interval
            active_rules = []
            async with AsyncSessionLocal() as session:
                stmt = select(AlertRule).where(AlertRule.is_active == True)
                result = await session.execute(stmt)
                active_rules = result.scalars().all()
                
            triggered_alerts = evaluate_alerts(metrics, active_rules)
            metrics["alerts"] = triggered_alerts
            
            # 3. Broadcast to UI
            await manager.broadcast({"type": "metrics_update", "data": metrics})
        except asyncio.CancelledError:
            break
        except Exception as e:
            print(f"Error in broadcast loop: {e}")

def clean_window(window: deque, current_time: float, max_age: int):
    """
    Removes events older than max_age from the left side of the deque.
    """
    while window and current_time - window[0]["ts"] > max_age:
        window.popleft()
