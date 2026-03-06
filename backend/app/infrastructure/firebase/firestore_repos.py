from __future__ import annotations

import random
import string
from dataclasses import asdict

from firebase_admin import firestore

from app.domain.entities import PlaybackState, Room, RoomMember, RoomRole, Track
from app.domain.ports import PlaybackRepository, RoomsRepository, TracksRepository
from app.infrastructure.firebase.app import get_firebase_app


def _rand_code(length: int = 6) -> str:
    alphabet = string.ascii_uppercase + string.digits
    return "".join(random.choice(alphabet) for _ in range(length))


class FirestoreClient:
    def __init__(self) -> None:
        get_firebase_app()
        self._db = firestore.client()

    @property
    def db(self):
        return self._db


class FirestoreRoomsRepository(RoomsRepository):
    def __init__(self, client: FirestoreClient) -> None:
        self._db = client.db

    def create_room(self, *, owner_uid: str, name: str) -> Room:
        # Ensure unique-ish code (best effort).
        for _ in range(5):
            code = _rand_code()
            existing = self._db.collection("rooms").where("code", "==", code).limit(1).get()
            if not existing:
                break
        else:
            code = _rand_code(8)

        doc_ref = self._db.collection("rooms").document()
        room = Room(id=doc_ref.id, code=code, owner_uid=owner_uid, name=name, is_active=True)
        doc_ref.set(
            {
                "code": room.code,
                "ownerUid": room.owner_uid,
                "name": room.name,
                "isActive": room.is_active,
                "createdAt": firestore.SERVER_TIMESTAMP,
            }
        )
        return room

    def get_room_by_id(self, room_id: str) -> Room | None:
        snap = self._db.collection("rooms").document(room_id).get()
        if not snap.exists:
            return None
        data = snap.to_dict() or {}
        return Room(
            id=snap.id,
            code=str(data.get("code") or ""),
            owner_uid=str(data.get("ownerUid") or ""),
            name=str(data.get("name") or ""),
            is_active=bool(data.get("isActive", True)),
        )

    def get_room_by_code(self, code: str) -> Room | None:
        snaps = self._db.collection("rooms").where("code", "==", code).limit(1).get()
        if not snaps:
            return None
        snap = snaps[0]
        data = snap.to_dict() or {}
        return Room(
            id=snap.id,
            code=str(data.get("code") or ""),
            owner_uid=str(data.get("ownerUid") or ""),
            name=str(data.get("name") or ""),
            is_active=bool(data.get("isActive", True)),
        )

    def add_member(self, *, room_id: str, user_uid: str, role: RoomRole) -> RoomMember:
        doc_ref = self._db.collection("rooms").document(room_id).collection("members").document(user_uid)
        doc_ref.set(
            {
                "userUid": user_uid,
                "role": role,
                "joinedAt": firestore.SERVER_TIMESTAMP,
            },
            merge=True,
        )
        return RoomMember(room_id=room_id, user_uid=user_uid, role=role)

    def get_member(self, *, room_id: str, user_uid: str) -> RoomMember | None:
        snap = self._db.collection("rooms").document(room_id).collection("members").document(user_uid).get()
        if not snap.exists:
            return None
        data = snap.to_dict() or {}
        role = data.get("role")
        if role not in ("host", "listener"):
            role = "listener"
        return RoomMember(room_id=room_id, user_uid=user_uid, role=role)

    def list_members(self, room_id: str) -> list[RoomMember]:
        snaps = self._db.collection("rooms").document(room_id).collection("members").get()
        out: list[RoomMember] = []
        for s in snaps:
            d = s.to_dict() or {}
            role = d.get("role")
            if role not in ("host", "listener"):
                role = "listener"
            out.append(RoomMember(room_id=room_id, user_uid=s.id, role=role))
        return out


class FirestorePlaybackRepository(PlaybackRepository):
    def __init__(self, client: FirestoreClient) -> None:
        self._db = client.db

    def _doc(self, room_id: str):
        return self._db.collection("rooms").document(room_id).collection("playback").document("state")

    def get_state(self, room_id: str) -> PlaybackState | None:
        snap = self._doc(room_id).get()
        if not snap.exists:
            return None
        d = snap.to_dict() or {}
        return PlaybackState(
            room_id=room_id,
            current_track_id=d.get("currentTrackId"),
            position_ms=int(d.get("positionMs") or 0),
            is_playing=bool(d.get("isPlaying") or False),
            last_update_ts_ms=int(d.get("lastUpdateTsMs") or 0),
            queue_ids=list(d.get("queueIds") or []),
            queue_index=int(d.get("queueIndex") or 0),
        )

    def upsert_state(self, state: PlaybackState) -> PlaybackState:
        self._doc(state.room_id).set(
            {
                "roomId": state.room_id,
                "currentTrackId": state.current_track_id,
                "positionMs": int(state.position_ms),
                "isPlaying": bool(state.is_playing),
                "lastUpdateTsMs": int(state.last_update_ts_ms),
                "queueIds": list(state.queue_ids),
                "queueIndex": int(state.queue_index),
                "updatedAt": firestore.SERVER_TIMESTAMP,
            },
            merge=True,
        )
        return state


class FirestoreTracksRepository(TracksRepository):
    def __init__(self, client: FirestoreClient) -> None:
        self._db = client.db

    def list_tracks(self, *, limit: int = 50) -> list[Track]:
        snaps = self._db.collection("tracks").limit(limit).get()
        out: list[Track] = []
        for s in snaps:
            d = s.to_dict() or {}
            out.append(
                Track(
                    id=s.id,
                    title=str(d.get("title") or ""),
                    artist=str(d.get("artist") or ""),
                    duration_ms=int(d.get("durationMs") or 0),
                    audio_url=d.get("audioUrl"),
                    storage_path=d.get("storagePath"),
                    cover_url=d.get("coverUrl"),
                )
            )
        return out

    def get_track(self, track_id: str) -> Track | None:
        snap = self._db.collection("tracks").document(track_id).get()
        if not snap.exists:
            return None
        d = snap.to_dict() or {}
        return Track(
            id=snap.id,
            title=str(d.get("title") or ""),
            artist=str(d.get("artist") or ""),
            duration_ms=int(d.get("durationMs") or 0),
            audio_url=d.get("audioUrl"),
            storage_path=d.get("storagePath"),
            cover_url=d.get("coverUrl"),
        )

