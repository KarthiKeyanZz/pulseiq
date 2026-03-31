import httpx
import logging
import json
import asyncio

logger = logging.getLogger("AI_Analyst")

OLLAMA_URL = "http://ollama:11434"
MODEL_NAME = "qwen2.5:0.5b" # Ultra-fast 300MB model so CPU execution doesn't freeze user

async def ensure_model_pulled():
    """Contacts Ollama endpoint to verify the LLM is pulled locally, reducing first-boot errors."""
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(f"{OLLAMA_URL}/api/tags", timeout=5.0)
            if resp.status_code == 200:
                models = [m.get("name") for m in resp.json().get("models", [])]
                if MODEL_NAME not in models:
                    logger.info(f"Downloading free AI Engine ({MODEL_NAME}) on first boot...")
                    await client.post(f"{OLLAMA_URL}/api/pull", json={"name": MODEL_NAME}, timeout=300.0)
                    logger.info("Model pulled successfully!")
    except Exception as e:
        logger.error(f"Failed to connect to Local Ollama: {e}")

async def generate_insight(anomaly_name: str, metrics: dict) -> str:
    """Asynchronously streams telemetry context to Local LLM for a human-readable diagnosis."""
    
    # Prompt Engineering
    system_prompt = (
        "You are PulseIQ, an elite Senior Data Analyst AI monitoring real-time server and business metrics. "
        "Your responses must be exactly 2 short sentences. The first sentence should state a logical hypothesis for the anomaly. "
        "The second sentence should declare an urgent, pragmatic business action to investigate or solve it. "
        "Be highly professional, analytical, and do not use greetings or fluff."
    )
    
    eps = metrics.get('events_per_second', 0)
    aov = metrics.get('aov_1m', 0)
    mobile = metrics.get('mobile_users', 0)
    errors = metrics.get('error_rate_5m', 0)
    
    user_prompt = f"We just triggered an anomaly alarm named: '{anomaly_name}'. Current context: Velocity is {eps} events/sec. Average Order Value is ${aov}. Mobile users: {mobile}. System Error Rate is {errors}%."

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "stream": False,
        "options": {
            "temperature": 0.4 # Keep it analytical
        }
    }
    
    try:
        async with httpx.AsyncClient() as client:
            # We enforce a strict timeout so UI isn't blocked endlessly if LLM acts slowly on CPU
            resp = await client.post(f"{OLLAMA_URL}/api/chat", json=payload, timeout=12.0)
            
            if resp.status_code == 200:
                data = resp.json()
                insight = data.get("message", {}).get("content", "AI inference payload empty.")
                return insight.strip()
            else:
                return f"LLM Inference Error: {resp.status_code}"
                
    except asyncio.TimeoutError:
        return "AI analysis timed out. CPU execution might be overloaded."
    except Exception as e:
        logger.error(f"AI Analytst failure: {e}")
        return "AI Module offline. No connection to Local Ollama."
