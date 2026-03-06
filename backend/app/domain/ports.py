from __future__ import annotations

from abc import ABC, abstractmethod

from app.domain.entities import PlaybackState, Room, RoomMember, RoomRole, Track


class RoomsRepository(ABC):
    @abstractmethod
    def create_room(self, *, owner_uid: str, name: str) -> Room: ...

    @abstractmethod
    def get_room_by_id(self, room_id: str) -> Room | None: ...

    @abstractmethod
    def get_room_by_code(self, code: str) -> Room | None: ...

    @abstractmethod
    def add_member(self, *, room_id: str, user_uid: str, role: RoomRole) -> RoomMember: ...

    @abstractmethod
    def get_member(self, *, room_id: str, user_uid: str) -> RoomMember | None: ...

    @abstractmethod
    def list_members(self, room_id: str) -> list[RoomMember]: ...


class PlaybackRepository(ABC):
    @abstractmethod
    def get_state(self, room_id: str) -> PlaybackState | None: ...

    @abstractmethod
    def upsert_state(self, state: PlaybackState) -> PlaybackState: ...


class TracksRepository(ABC):
    @abstractmethod
    def list_tracks(self, *, limit: int = 50) -> list[Track]: ...

    @abstractmethod
    def get_track(self, track_id: str) -> Track | None: ...

