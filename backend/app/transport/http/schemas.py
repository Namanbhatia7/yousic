from __future__ import annotations

from pydantic import BaseModel, Field


class RoomCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=80)


class RoomResponse(BaseModel):
    id: str
    code: str
    ownerUid: str
    name: str
    isActive: bool


class RoomJoinRequest(BaseModel):
    code: str = Field(min_length=4, max_length=12)


class TrackResponse(BaseModel):
    id: str
    title: str
    artist: str
    durationMs: int
    audioUrl: str | None = None
    storagePath: str | None = None
    coverUrl: str | None = None


class PlaybackStateResponse(BaseModel):
    roomId: str
    currentTrackId: str | None
    isPlaying: bool
    positionMs: int
    lastUpdateTsMs: int
    serverTimestampMs: int
    queueIds: list[str]
    queueIndex: int


class PlaybackSeekRequest(BaseModel):
    positionMs: int = Field(ge=0)


class PlaybackSetTrackRequest(BaseModel):
    trackId: str = Field(min_length=1)

