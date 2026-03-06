from __future__ import annotations

from fastapi import APIRouter, Depends

from app.deps import get_current_user, get_tracks_repo
from app.infrastructure.firebase.auth import CurrentUser
from app.transport.http.schemas import TrackResponse


router = APIRouter(prefix="/api/tracks", tags=["tracks"])


@router.get("", response_model=list[TrackResponse])
def list_tracks(
    user: CurrentUser = Depends(get_current_user),
    repo=Depends(get_tracks_repo),
):
    tracks = repo.list_tracks(limit=50)
    return [
        TrackResponse(
            id=t.id,
            title=t.title,
            artist=t.artist,
            durationMs=t.duration_ms,
            audioUrl=t.audio_url,
            storagePath=t.storage_path,
            coverUrl=t.cover_url,
        )
        for t in tracks
    ]

