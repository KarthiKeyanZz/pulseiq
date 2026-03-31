from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from engine.stream import manager

router = APIRouter()

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # We don't strictly need to receive data from clients, but we keep the connection open
            data = await websocket.receive_text()
            # Handle incoming client messages if necessary
    except WebSocketDisconnect:
        manager.disconnect(websocket)
