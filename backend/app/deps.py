from __future__ import annotations

from functools import lru_cache

from fastapi import Depends, Request

from app.application.sync_service import SyncService
from app.application.use_cases import PlaybackUseCases, RoomsUseCases
from app.infrastructure.firebase.auth import CurrentUser, FirebaseAuthVerifier
from app.infrastructure.firebase.firestore_repos import (
    FirestoreClient,
    FirestorePlaybackRepository,
    FirestoreRoomsRepository,
    FirestoreTracksRepository,
)


@lru_cache(maxsize=1)
def _firestore_client() -> FirestoreClient:
    return FirestoreClient()


@lru_cache(maxsize=1)
def _sync_service() -> SyncService:
    return SyncService()


def get_sync_service() -> SyncService:
    return _sync_service()


@lru_cache(maxsize=1)
def _auth_verifier() -> FirebaseAuthVerifier:
    return FirebaseAuthVerifier()


def get_current_user(request: Request) -> CurrentUser:
    return _auth_verifier().verify_request(request)


def get_rooms_use_cases() -> RoomsUseCases:
    client = _firestore_client()
    return RoomsUseCases(FirestoreRoomsRepository(client), FirestorePlaybackRepository(client), _sync_service())


def get_playback_use_cases() -> PlaybackUseCases:
    client = _firestore_client()
    return PlaybackUseCases(
        FirestoreRoomsRepository(client),
        FirestorePlaybackRepository(client),
        FirestoreTracksRepository(client),
        _sync_service(),
    )


def get_tracks_repo() -> FirestoreTracksRepository:
    return FirestoreTracksRepository(_firestore_client())

