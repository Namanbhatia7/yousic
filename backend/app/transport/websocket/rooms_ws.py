from __future__ import annotations

import asyncio
from collections import defaultdict

from fastapi import WebSocket, WebSocketDisconnect

from app.application.sync_service import SyncService
from app.application.use_cases import PlaybackUseCases
from app.infrastructure.firebase.auth import FirebaseAuthVerifier


class RoomConnectionManager:
    def __init__(self) -> None:
        self._room_sockets: dict[str, set[WebSocket]] = defaultdict(set)
        self._lock = asyncio.Lock()

    async def connect(self, room_id: str, ws: WebSocket) -> None:
        await ws.accept()
        async with self._lock:
            self._room_sockets[room_id].add(ws)

    async def disconnect(self, room_id: str, ws: WebSocket) -> None:
        async with self._lock:
            self._room_sockets[room_id].discard(ws)
            if not self._room_sockets[room_id]:
                self._room_sockets.pop(room_id, None)

    async def broadcast(self, room_id: str, message: dict) -> None:
        async with self._lock:
            sockets = list(self._room_sockets.get(room_id, set()))
        if not sockets:
            return
        payload = message
        for ws in sockets:
            try:
                await ws.send_json(payload)
            except Exception:
                # Best effort; drop failures on next disconnect.
                pass


async def room_websocket_endpoint(
    *,
    ws: WebSocket,
    room_id: str,
    auth: FirebaseAuthVerifier,
    playback_uc: PlaybackUseCases,
    sync: SyncService,
    manager: RoomConnectionManager,
) -> None:
    # For browsers, token is easiest via query param. We also try Authorization header.
    token = ws.query_params.get("token")
    if not token:
        authz = ws.headers.get("authorization") or ws.headers.get("Authorization")
        if authz and authz.lower().startswith("bearer "):
            token = authz.split(" ", 1)[1].strip()

    if not token:
        await ws.close(code=4401)
        return

    try:
        user = auth.verify_token(token)
    except Exception:
        await ws.close(code=4401)
        return

    await manager.connect(room_id, ws)

    async def send_snapshot() -> None:
        try:
            state = playback_uc.get_state(room_id=room_id, user_uid=user.uid)
        except Exception:
            await ws.send_json({"type": "error", "message": "not_in_room"})
            return
        await ws.send_json(sync.snapshot_for_client(state))

    heartbeat_task: asyncio.Task | None = None
    try:
        await send_snapshot()

        async def heartbeat_loop() -> None:
            while True:
                await asyncio.sleep(3)
                await send_snapshot()

        heartbeat_task = asyncio.create_task(heartbeat_loop())

        while True:
            msg = await ws.receive_json()
            mtype = msg.get("type")
            if mtype == "ping":
                await ws.send_json({"type": "pong", "serverTimestampMs": sync.now_ms()})
                continue

            # Playback commands are host-only (enforced in use-cases).
            try:
                if mtype == "play":
                    state = playback_uc.play(room_id=room_id, user_uid=user.uid)
                elif mtype == "pause":
                    state = playback_uc.pause(room_id=room_id, user_uid=user.uid)
                elif mtype == "seek":
                    state = playback_uc.seek(room_id=room_id, user_uid=user.uid, position_ms=int(msg.get("positionMs") or 0))
                elif mtype == "set_track":
                    state = playback_uc.set_track(room_id=room_id, user_uid=user.uid, track_id=str(msg.get("trackId") or ""))
                else:
                    await ws.send_json({"type": "error", "message": "unknown_message"})
                    continue
            except PermissionError as e:
                await ws.send_json({"type": "error", "message": str(e)})
                continue
            except ValueError as e:
                await ws.send_json({"type": "error", "message": str(e)})
                continue

            snapshot = sync.snapshot_for_client(state)
            await manager.broadcast(room_id, snapshot)

    except WebSocketDisconnect:
        pass
    finally:
        if heartbeat_task:
            heartbeat_task.cancel()
        await manager.disconnect(room_id, ws)

