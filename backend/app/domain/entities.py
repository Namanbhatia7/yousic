from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal


RoomRole = Literal["host", "listener"]


@dataclass(frozen=True)
class Room:
    id: str
    code: str
    owner_uid: str
    name: str
    is_active: bool = True


@dataclass(frozen=True)
class RoomMember:
    room_id: str
    user_uid: str
    role: RoomRole


@dataclass(frozen=True)
class Track:
    id: str
    title: str
    artist: str
    duration_ms: int
    audio_url: str | None = None
    storage_path: str | None = None
    cover_url: str | None = None


@dataclass(frozen=True)
class PlaybackState:
    room_id: str
    current_track_id: str | None
    position_ms: int
    is_playing: bool
    last_update_ts_ms: int
    queue_ids: list[str] = field(default_factory=list)
    queue_index: int = 0

