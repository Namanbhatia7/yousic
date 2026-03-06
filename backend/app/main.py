from __future__ import annotations

import os

from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.deps import get_playback_use_cases
from app.infrastructure.firebase.auth import FirebaseAuthVerifier
from app.transport.http.routers.playback import router as playback_router
from app.transport.http.routers.dev_seed import router as dev_seed_router
from app.transport.http.routers.rooms import router as rooms_router
from app.transport.http.routers.tracks import router as tracks_router
from app.transport.websocket.rooms_ws import RoomConnectionManager, room_websocket_endpoint
from app.application.sync_service import SyncService


def _configure_firebase_emulators() -> None:
    if not settings.firebase_use_emulators:
        return
    host = settings.firebase_emulator_host
    os.environ.setdefault("FIRESTORE_EMULATOR_HOST", f"{host}:{settings.firebase_firestore_emulator_port}")
    # This is the var used by Firebase client SDKs; Admin SDK respects it for some operations.
    os.environ.setdefault("FIREBASE_AUTH_EMULATOR_HOST", f"{host}:{settings.firebase_auth_emulator_port}")
    # Storage emulator env var varies; we set both common ones.
    os.environ.setdefault("FIREBASE_STORAGE_EMULATOR_HOST", f"{host}:{settings.firebase_storage_emulator_port}")
    os.environ.setdefault("STORAGE_EMULATOR_HOST", f"http://{host}:{settings.firebase_storage_emulator_port}")


_configure_firebase_emulators()

app = FastAPI(title="Yousic API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",") if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(rooms_router)
app.include_router(tracks_router)
app.include_router(playback_router)
app.include_router(dev_seed_router)

_ws_manager = RoomConnectionManager()
_auth = FirebaseAuthVerifier()
_sync = SyncService()


@app.get("/health")
def health():
    return {"ok": True}


@app.websocket("/ws/rooms/{room_id}")
async def ws_room(ws: WebSocket, room_id: str):
    await room_websocket_endpoint(
        ws=ws,
        room_id=room_id,
        auth=_auth,
        playback_uc=get_playback_use_cases(),
        sync=_sync,
        manager=_ws_manager,
    )

