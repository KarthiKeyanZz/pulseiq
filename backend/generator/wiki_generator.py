import asyncio
import httpx
import json
import logging
import os
import datetime

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("WikiStreamer")

API_URL = os.environ.get("API_URL", "http://localhost:8000/api/events/ingest/batch")
WIKI_STREAM_URL = "https://stream.wikimedia.org/v2/stream/recentchange"
BATCH_SIZE = 25
BATCH_INTERVAL = 1.0 # seconds

def parse_wiki_event(wiki_data: dict) -> dict:
    """Transforms Wikimedia stream shape into PulseIQ Event shape."""
    
    # 1. Event Type
    event_type = wiki_data.get("type", "unknown")
    
    # 2. Amount (Map text length delta to "Amount" vector)
    amount = 0.0
    # Capture absolute size of the edit
    length_info = wiki_data.get("length", {})
    if length_info and "new" in length_info and "old" in length_info:
        amount = float(abs(length_info.get("new", 0) - length_info.get("old", 0)))
        
    # 3. User Id
    user = wiki_data.get("user", "anonymous")
    
    # 4. Region (Extract language from domain en.wikipedia.org -> EN)
    domain = wiki_data.get("meta", {}).get("domain", "")
    region = domain.split(".")[0].upper() if domain else "GLOBAL"
    
    # 5. Device (Categorize bots vs humans for advanced business metrics)
    is_bot = wiki_data.get("bot", False)
    device = "server_bot" if is_bot else "desktop"  # Assume humans use desktop for wikipedia editing mostly

    # 6. Timestamp
    dt = wiki_data.get("meta", {}).get("dt")
    if not dt:
        dt = datetime.datetime.utcnow().isoformat()
        
    return {
        "timestamp": dt,
        "event_type": f"wiki_{event_type}",
        "user_id": user,
        "amount": amount,
        "region": region,
        "device": device
    }

async def stream_wikipedia():
    """Consumes Wikimedia SSE stream and batches to API."""
    logger.info(f"Connecting to Wikimedia real-time stream at {WIKI_STREAM_URL}...")
    
    batch = []
    last_batch_time = datetime.datetime.utcnow()
    
    async with httpx.AsyncClient(headers={"User-Agent": "PulseIQBot/1.0 (https://github.com/karthiz/pulseiq) httpx/0.24"}) as client:
        # We use a long-lived stream connection for SSE
        async with client.stream("GET", WIKI_STREAM_URL, timeout=None) as response:
            async for line in response.aiter_lines():
                if not line.startswith("data: "):
                    continue
                    
                data_str = line[6:] # Strip "data: " prefix
                try:
                    wiki_data = json.loads(data_str)
                    pulse_event = parse_wiki_event(wiki_data)
                    batch.append(pulse_event)
                except json.JSONDecodeError:
                    continue
                
                # Batch send logic based on size or time
                now = datetime.datetime.utcnow()
                if len(batch) >= BATCH_SIZE or (now - last_batch_time).total_seconds() > BATCH_INTERVAL:
                    if batch:
                        try:
                            # Send payload locally to our API
                            res = await client.post(API_URL, json=batch, timeout=10.0)
                            if res.status_code == 201:
                                logger.info(f"Batched {len(batch)} Wiki events into PulseIQ.")
                            else:
                                logger.error(f"Failed to push batch: {res.text}")
                        except Exception as e:
                            logger.error(f"Error posting batch: {e}")
                        
                        batch = [] # Reset
                        last_batch_time = now

if __name__ == "__main__":
    try:
        asyncio.run(stream_wikipedia())
    except KeyboardInterrupt:
        logger.info("Wiki Streaming stopped.")
