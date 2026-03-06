from __future__ import annotations

from dataclasses import dataclass

from app.application.sync_service import SyncService
from app.domain.entities import PlaybackState, Room, RoomMember, RoomRole
from app.domain.ports import PlaybackRepository, RoomsRepository, TracksRepository


@dataclass(frozen=True)
class CreateRoomResult:
    room: Room
    owner_membership: RoomMember
    playback_state: PlaybackState


class RoomsUseCases:
    def __init__(self, rooms_repo: RoomsRepository, playback_repo: PlaybackRepository, sync: SyncService) -> None:
        self._rooms = rooms_repo
        self._playback = playback_repo
        self._sync = sync

    def create_room(self, *, owner_uid: str, name: str) -> CreateRoomResult:
        room = self._rooms.create_room(owner_uid=owner_uid, name=name)
        membership = self._rooms.add_member(room_id=room.id, user_uid=owner_uid, role="host")
        state = PlaybackState(
            room_id=room.id,
            current_track_id=None,
            position_ms=0,
            is_playing=False,
            last_update_ts_ms=self._sync.now_ms(),
            queue_ids=[],
            queue_index=0,
        )
        self._playback.upsert_state(state)
        return CreateRoomResult(room=room, owner_membership=membership, playback_state=state)

    def join_room(self, *, room_code: str, user_uid: str, role: RoomRole = "listener") -> Room:
        room = self._rooms.get_room_by_code(room_code)
        if room is None:
            raise ValueError("room_not_found")

        existing = self._rooms.get_member(room_id=room.id, user_uid=user_uid)
        if existing is None:
            self._rooms.add_member(room_id=room.id, user_uid=user_uid, role=role)
        return room


class PlaybackUseCases:
    def __init__(
        self,
        rooms_repo: RoomsRepository,
        playback_repo: PlaybackRepository,
        tracks_repo: TracksRepository,
        sync: SyncService,
    ) -> None:
        self._rooms = rooms_repo
        self._playback = playback_repo
        self._tracks = tracks_repo
        self._sync = sync

    def _require_host(self, *, room_id: str, user_uid: str) -> None:
        member = self._rooms.get_member(room_id=room_id, user_uid=user_uid)
        if member is None:
            raise PermissionError("not_in_room")
        if member.role != "host":
            raise PermissionError("not_host")

    def get_state(self, *, room_id: str, user_uid: str) -> PlaybackState:
        member = self._rooms.get_member(room_id=room_id, user_uid=user_uid)
        if member is None:
            raise PermissionError("not_in_room")
        state = self._playback.get_state(room_id)
        if state is None:
            state = PlaybackState(
                room_id=room_id,
                current_track_id=None,
                position_ms=0,
                is_playing=False,
                last_update_ts_ms=self._sync.now_ms(),
                queue_ids=[],
                queue_index=0,
            )
            self._playback.upsert_state(state)
        return state

    def play(self, *, room_id: str, user_uid: str) -> PlaybackState:
        self._require_host(room_id=room_id, user_uid=user_uid)
        state = self.get_state(room_id=room_id, user_uid=user_uid)
        now = self._sync.now_ms()
        frozen_position = self._sync.compute_expected_position_ms(state, at_ts_ms=now)
        new_state = PlaybackState(
            room_id=state.room_id,
            current_track_id=state.current_track_id,
            position_ms=frozen_position,
            is_playing=True,
            last_update_ts_ms=now,
            queue_ids=state.queue_ids,
            queue_index=state.queue_index,
        )
        return self._playback.upsert_state(new_state)

    def pause(self, *, room_id: str, user_uid: str) -> PlaybackState:
        self._require_host(room_id=room_id, user_uid=user_uid)
        state = self.get_state(room_id=room_id, user_uid=user_uid)
        now = self._sync.now_ms()
        frozen_position = self._sync.compute_expected_position_ms(state, at_ts_ms=now)
        new_state = PlaybackState(
            room_id=state.room_id,
            current_track_id=state.current_track_id,
            position_ms=frozen_position,
            is_playing=False,
            last_update_ts_ms=now,
            queue_ids=state.queue_ids,
            queue_index=state.queue_index,
        )
        return self._playback.upsert_state(new_state)

    def seek(self, *, room_id: str, user_uid: str, position_ms: int) -> PlaybackState:
        self._require_host(room_id=room_id, user_uid=user_uid)
        state = self.get_state(room_id=room_id, user_uid=user_uid)
        now = self._sync.now_ms()
        new_state = PlaybackState(
            room_id=state.room_id,
            current_track_id=state.current_track_id,
            position_ms=max(0, int(position_ms)),
            is_playing=state.is_playing,
            last_update_ts_ms=now,
            queue_ids=state.queue_ids,
            queue_index=state.queue_index,
        )
        return self._playback.upsert_state(new_state)

    def set_track(self, *, room_id: str, user_uid: str, track_id: str) -> PlaybackState:
        self._require_host(room_id=room_id, user_uid=user_uid)
        if self._tracks.get_track(track_id) is None:
            raise ValueError("track_not_found")
        state = self.get_state(room_id=room_id, user_uid=user_uid)
        now = self._sync.now_ms()
        new_state = PlaybackState(
            room_id=state.room_id,
            current_track_id=track_id,
            position_ms=0,
            is_playing=False,
            last_update_ts_ms=now,
            queue_ids=state.queue_ids,
            queue_index=state.queue_index,
        )
        return self._playback.upsert_state(new_state)

