import asyncio
import httpx
import random
import uuid
import datetime
import logging
from typing import Dict, Any

import os

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("DataGenerator")

API_URL = os.environ.get("API_URL", "http://localhost:8000/api/events/ingest")

EVENT_TYPES = ["page_view", "click", "add_to_cart", "purchase", "login", "signup", "error"]
REGIONS = ["North America", "Europe", "Asia", "South America", "Australia", "Africa"]
DEVICES = ["desktop", "mobile", "tablet"]

def generate_random_event() -> Dict[str, Any]:
    """Generates a random simulated business event."""
    event_type = random.choices(
        EVENT_TYPES, 
        weights=[0.4, 0.2, 0.1, 0.05, 0.1, 0.05, 0.1], 
        k=1
    )[0]
    
    event = {
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "event_type": event_type,
        "user_id": str(uuid.uuid4()) if random.random() > 0.3 else None,  # 30% anonymous
        "region": random.choice(REGIONS),
        "device": random.choice(DEVICES),
        "amount": round(random.uniform(5.0, 500.0), 2) if event_type == "purchase" else None,
    }
    return event

async def send_event(client: httpx.AsyncClient, event: Dict[str, Any]):
    try:
        response = await client.post(API_URL, json=event, timeout=5.0)
        if response.status_code == 201:
            logger.debug(f"Event sent: {event['event_type']}")
        else:
            logger.error(f"Failed to send event: {response.status_code} - {response.text}")
    except Exception as e:
        logger.error(f"Error sending event: {e}")

async def run_generator(events_per_second: int = 10, batch_mode: bool = False):
    """
    Simulates real-time traffic generation.
    """
    logger.info(f"Starting data generator. Target EPS: {events_per_second}")
    
    async with httpx.AsyncClient() as client:
        while True:
            # Generate a batch of events
            events_to_send = [generate_random_event() for _ in range(events_per_second)]
            
            if batch_mode:
                # Send all events in a single batch request
                try:
                    res = await client.post(f"{API_URL}/batch", json=events_to_send, timeout=10.0)
                    if res.status_code == 201:
                        logger.info(f"Batch inserted {res.json()} events.")
                    else:
                        logger.error(f"Batch failed: {res.status_code} - {res.text}")
                except Exception as e:
                    logger.error(f"Batch error: {e}")
            else:
                # Send events concurrently
                tasks = [send_event(client, event) for event in events_to_send]
                await asyncio.gather(*tasks)
                logger.info(f"Sent {events_per_second} events.")
                
            # Sleep for exactly 1 second to maintain EPS rate (roughly)
            await asyncio.sleep(1)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="PulseIQ Data Generator")
    parser.add_argument("--eps", type=int, default=10, help="Events per second")
    parser.add_argument("--batch", action="store_true", help="Send events in batches")
    
    args = parser.parse_args()
    
    try:
        asyncio.run(run_generator(args.eps, args.batch))
    except KeyboardInterrupt:
        logger.info("Data generator stopped.")
