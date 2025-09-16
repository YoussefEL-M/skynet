import asyncio
import json
import os
from typing import Dict, Set

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from skynet.logs import get_logger
from skynet.modules.stt.streaming_whisper.connection_manager import ConnectionManager

log = get_logger(__name__)

app = FastAPI(
    title="Streaming Whisper",
    description="Real-time speech transcription service"
)

# One shared manager for all rooms
manager = ConnectionManager()

class BroadcastBody(BaseModel):
    room: str = Field(..., description="Room name")
    text: str = Field(..., description="Caption text")
    participant: str = Field("Skynet", description="Speaker name")

@app.get("/")
async def root():
    """Serve the streaming whisper demo page"""
    demo_path = os.path.join(os.path.dirname(__file__), "../../../demos/streaming-whisper/index.html")
    return FileResponse(demo_path)

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "streaming_whisper"}

@app.websocket("/ws/{room_name}")
async def websocket_endpoint(websocket: WebSocket, room_name: str):
    # Connect and authenticate
    await manager.connect(websocket, room_name, auth_token=None)

    try:
        while True:
            msg = await websocket.receive()
            if msg["type"] == "websocket.receive" and msg.get("bytes") is not None:
                # Process incoming PCM audio chunk
                pcm_data = msg["bytes"]
                # Use ConnectionManager to process and send transcription results
                await manager.process(room_name, pcm_data, int(asyncio.get_event_loop().time() * 1000))
            elif msg["type"] == "websocket.disconnect":
                raise WebSocketDisconnect
    except WebSocketDisconnect:
        log.info(f"WebSocket disconnected for room: {room_name}")
    finally:
        # Clean up on disconnect
        manager.disconnect(room_name)

@app.post("/broadcast")
async def broadcast(body: BroadcastBody):
    """Broadcast a caption to all WebSocket clients in a room."""
    room_name = body.room
    if room_name not in manager.connections or not manager.connections[room_name].ws.client_state == "CONNECTED":
        raise HTTPException(404, f"No active WebSocket connections for room {room_name}")

    message = {
        "text": body.text,
        "participant": body.participant,
        "timestamp": int(asyncio.get_event_loop().time() * 1000)
    }

    log.info(f"Broadcasting to room {room_name}: {body.text}")
    # Use the same manager send logic
    await manager.send(room_name, [message])
    return {"broadcasted": True, "room": room_name, "text": body.text}

