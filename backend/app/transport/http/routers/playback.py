from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.application.sync_service import SyncService
from app.application.use_cases import PlaybackUseCases
from app.deps import get_current_user, get_playback_use_cases, get_sync_service
from app.infrastructure.firebase.auth import CurrentUser
from app.transport.http.schemas import (
    PlaybackSeekRequest,
    PlaybackSetTrackRequest,
    PlaybackStateResponse,
)


router = APIRouter(prefix="/api/rooms/{room_id}/playback", tags=["playback"])


def _to_response(sync: SyncService, state) -> PlaybackStateResponse:
    snap = sync.snapshot_for_client(state)
    return PlaybackStateResponse(**snap)


@router.get("", response_model=PlaybackStateResponse)
def get_playback_state(
    room_id: str,
    user: CurrentUser = Depends(get_current_user),
    uc: PlaybackUseCases = Depends(get_playback_use_cases),
):
    try:
        state = uc.get_state(room_id=room_id, user_uid=user.uid)
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    return _to_response(get_sync_service(), state)


@router.post("/play", response_model=PlaybackStateResponse)
def play(
    room_id: str,
    user: CurrentUser = Depends(get_current_user),
    uc: PlaybackUseCases = Depends(get_playback_use_cases),
):
    try:
        state = uc.play(room_id=room_id, user_uid=user.uid)
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    return _to_response(get_sync_service(), state)


@router.post("/pause", response_model=PlaybackStateResponse)
def pause(
    room_id: str,
    user: CurrentUser = Depends(get_current_user),
    uc: PlaybackUseCases = Depends(get_playback_use_cases),
):
    try:
        state = uc.pause(room_id=room_id, user_uid=user.uid)
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    return _to_response(get_sync_service(), state)


@router.post("/seek", response_model=PlaybackStateResponse)
def seek(
    room_id: str,
    body: PlaybackSeekRequest,
    user: CurrentUser = Depends(get_current_user),
    uc: PlaybackUseCases = Depends(get_playback_use_cases),
):
    try:
        state = uc.seek(room_id=room_id, user_uid=user.uid, position_ms=body.positionMs)
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    return _to_response(get_sync_service(), state)


@router.post("/track", response_model=PlaybackStateResponse)
def set_track(
    room_id: str,
    body: PlaybackSetTrackRequest,
    user: CurrentUser = Depends(get_current_user),
    uc: PlaybackUseCases = Depends(get_playback_use_cases),
):
    try:
        state = uc.set_track(room_id=room_id, user_uid=user.uid, track_id=body.trackId)
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        if str(e) == "track_not_found":
            raise HTTPException(status_code=404, detail="track_not_found")
        raise
    return _to_response(get_sync_service(), state)

