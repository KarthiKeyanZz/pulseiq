import asyncio
import json
from typing import List, Any
from fastapi import WebSocket

# Global in-memory queue replacing Kafka for Phase 2
event_queue = asyncio.Queue()

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        # Convert dictionary to JSON string before sending
        json_message = json.dumps(message)
        dead_connections = []
        for connection in self.active_connections:
            try:
                await connection.send_text(json_message)
            except Exception:
                # If a client disconnects unexpectedly
                dead_connections.append(connection)
        
        # Clean up dead connections
        for dead in dead_connections:
            self.active_connections.remove(dead)

# Global connection manager instance
manager = ConnectionManager()
