from __future__ import annotations

from fastapi import APIRouter, HTTPException
from firebase_admin import firestore

from app.config import settings
from app.infrastructure.firebase.firestore_repos import FirestoreClient


router = APIRouter(prefix="/api/dev", tags=["dev"])


@router.post("/seed")
def seed_tracks():
    if settings.environment not in ("dev", "local"):
        raise HTTPException(status_code=404, detail="not_found")

    db = FirestoreClient().db
    tracks_ref = db.collection("tracks")
    existing = tracks_ref.limit(1).get()
    if existing:
        return {"ok": True, "message": "tracks_already_exist"}

    # You can replace this URL with any royalty-free MP3 URL you prefer,
    # or switch to Firebase Storage by storing storagePath and generating signed URLs.
    doc = tracks_ref.document()
    doc.set(
        {
            "title": "Sample Track",
            "artist": "Public catalog",
            "durationMs": 120_000,
            "audioUrl": "https://file-examples.com/storage/fe9d3f3d2cbabef2e0600f7/2017/11/file_example_MP3_700KB.mp3",
            "createdAt": firestore.SERVER_TIMESTAMP,
        }
    )
    return {"ok": True, "trackId": doc.id}

